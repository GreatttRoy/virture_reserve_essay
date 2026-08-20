"""
核心模型逻辑（纯函数，无 I/O）
严格对应 model_reference.md §5.1-§5.4, §6
"""
import numpy as np
from scipy.optimize import linprog


def build_dco_curve(datacenters, paths):
    """
    构建 DCO 阶梯量价曲线（§5.1）

    迁出侧约束：sum y_{u->v} <= q_{u,t}（base_load）
    接收侧约束：sum y_{u->v} <= p_bar_v - q_{v,t}（max_capacity - base_load）
    """
    # 步骤1：计算每条路径单位成本
    path_info = []
    for p in paths:
        u, v = p["from"], p["to"]
        total_cost = p["cost_mig"] + p["cost_opp"] + p["cost_risk"]
        alpha_u = datacenters[u]["alpha"]
        bandwidth = p["bandwidth"]
        # c_uv = cost_per_task / alpha_u（params 中成本为元/任务，y_bar 约掉）
        unit_cost = total_cost / alpha_u
        path_info.append({
            "from": u, "to": v,
            "unit_cost": unit_cost,
            "bandwidth": bandwidth,
            "cost_mig": p["cost_mig"],
            "cost_opp": p["cost_opp"],
            "cost_risk": p["cost_risk"],
        })

    # 步骤2：按单位成本排序
    path_info.sort(key=lambda x: x["unit_cost"])

    # 步骤3：逐档构建（全程任务/h 单位）
    used_from = {}  # 源DC已迁出量（任务/h）
    used_to = {}    # 目标DC已接收量（任务/h）
    cumulative_capacity = [0.0]
    prices = [0.0]
    tier_details = []

    for info in path_info:
        u, v = info["from"], info["to"]
        # 迁出侧剩余 = base_load[u] - 已迁出量
        out_remaining = datacenters[u]["base_load"] - used_from.get(u, 0)
        # 接收侧剩余 = max_capacity[v] - base_load[v] - 已接收量
        in_remaining = (datacenters[v]["max_capacity"] -
                        datacenters[v]["base_load"] - used_to.get(v, 0))
        # 路径带宽
        bw = info["bandwidth"]
        # 实际可迁移量
        y_k = min(out_remaining, in_remaining, bw)

        if y_k > 0.01:
            alpha_u = datacenters[u]["alpha"]
            delta_r = y_k * alpha_u  # 步骤4：转为MW
            cumulative_capacity.append(cumulative_capacity[-1] + delta_r)
            prices.append(info["unit_cost"])
            tier_details.append({
                "path": (u, v), "tasks": y_k, "capacity_mw": delta_r,
                "unit_cost": info["unit_cost"],
            })
            # 更新累计占用
            used_from[u] = used_from.get(u, 0) + y_k
            used_to[v] = used_to.get(v, 0) + y_k

    return {
        "cumulative_capacity": cumulative_capacity,
        "prices": prices,
        "tier_details": tier_details,
    }


def solve_theoretical_max_capacity(datacenters, paths, go_capacity_mw):
    """按第3.2节优化模型求理论最大虚拟备用容量（MW）"""
    # 没有迁移路径，或 GO 侧无可用备用容量时，理论最大容量为 0
    if not paths or go_capacity_mw <= 0:
        return 0.0

    # 线性规划目标系数、变量边界，以及源/宿节点收集
    c = []
    bounds = []
    source_nodes = []
    target_nodes = []
    for p in paths:
        u, v = p["from"], p["to"]
        # 最大化 sum(alpha_u * y_uv) 等价于最小化 sum(-alpha_u * y_uv)
        c.append(-datacenters[u]["alpha"])
        # 每条路径迁移量非负，且不超过路径带宽上限
        bounds.append((0, p["bandwidth"]))
        source_nodes.append(u)
        target_nodes.append(v)

    # 统一构造 A_ub x <= b_ub 形式的不等式约束
    A_ub = []
    b_ub = []

    # 迁出侧约束：每个源数据中心总迁出量不超过其基础负载
    for u in sorted(set(source_nodes)):
        row = [1.0 if p["from"] == u else 0.0 for p in paths]
        A_ub.append(row)
        b_ub.append(datacenters[u]["base_load"])

    # 接收侧约束：每个目标数据中心总迁入量不超过其剩余处理能力
    for v in sorted(set(target_nodes)):
        row = [1.0 if p["to"] == v else 0.0 for p in paths]
        A_ub.append(row)
        b_ub.append(datacenters[v]["max_capacity"] - datacenters[v]["base_load"])

    # GO 侧约束：接收侧消耗的备用容量总和不超过 GO 可用容量
    go_row = [datacenters[p["to"]]["alpha"] for p in paths]
    A_ub.append(go_row)
    b_ub.append(go_capacity_mw)

    # 调用线性规划求解器
    result = linprog(
        c=np.array(c, dtype=float),
        A_ub=np.array(A_ub, dtype=float),
        b_ub=np.array(b_ub, dtype=float),
        bounds=bounds,
        method="highs",
    )

    if not result.success:
        raise ValueError(f"理论最大虚拟备用容量求解失败: {result.message}")

    # 前面目标函数取了负号，这里乘回 -1 得到最大虚拟备用容量
    return float(-result.fun)


def build_go_curve(go_units):
    """
    构建 GO-j 阶梯量价曲线（§5.2）
    展平所有机组档位，按成本排序，累计容量。
    """
    tiers = []
    for unit_name, unit_tiers in go_units.items():
        for t in unit_tiers:
            tiers.append({"unit": unit_name, "capacity": t["capacity"], "cost": t["cost"]})
    tiers.sort(key=lambda x: x["cost"])

    cumulative_capacity = [0.0]
    prices = [0.0]
    for t in tiers:
        cumulative_capacity.append(cumulative_capacity[-1] + t["capacity"])
        prices.append(t["cost"])

    return {"cumulative_capacity": cumulative_capacity, "prices": prices, "tiers": tiers}


def build_traditional_curve(supplier_units):
    """
    构建传统备用量价曲线（逻辑同 GO）
    supplier_units: {"G1-1": [{capacity, cost}, ...], "G1-2": [...]}
    """
    tiers = []
    for unit_name, unit_tiers in supplier_units.items():
        for t in unit_tiers:
            tiers.append({"unit": unit_name, "capacity": t["capacity"], "cost": t["cost"]})
    tiers.sort(key=lambda x: x["cost"])

    cumulative_capacity = [0.0]
    prices = [0.0]
    for t in tiers:
        cumulative_capacity.append(cumulative_capacity[-1] + t["capacity"])
        prices.append(t["cost"])

    return {"cumulative_capacity": cumulative_capacity, "prices": prices, "tiers": tiers}


def _lookup_price(cumulative_capacity, prices, point):
    """在阶梯曲线中查找 point 处的价格（左开右闭）"""
    for i in range(len(cumulative_capacity) - 1):
        if cumulative_capacity[i] < point <= cumulative_capacity[i + 1]:
            return prices[i + 1]
    # point 超出曲线范围
    if point <= 0:
        return prices[1] if len(prices) > 1 else 0
    return prices[-1] if len(prices) > 1 else 0


def merge_crvrc_curve(dco_curve, go_curve, lambda_profit, theory_max_cap=None):
    """
    合并 DCO + GO-j 生成联合体曲线（§5.3）
    price = DCO_price(b_k) + GO_price(b_k) + lambda_profit
    theory_max_cap 给定时，max_capacity = min(DCO_max, GO_max, theory_max_cap)
    """
    # 步骤1：提取断点
    breakpoints = sorted(set([0.0] +
                             dco_curve["cumulative_capacity"] +
                             go_curve["cumulative_capacity"]))

    # 步骤2：短板约束 + 理论上限
    caps = [
        dco_curve["cumulative_capacity"][-1],
        go_curve["cumulative_capacity"][-1],
    ]
    if theory_max_cap is not None:
        caps.append(theory_max_cap)
    max_cap = min(caps)

    # 步骤3：每个断点处计算价格
    cumulative_capacity = [0.0]
    prices = [0.0]

    for bp in breakpoints:
        if bp <= 0 or bp > max_cap:
            continue
        dco_p = _lookup_price(dco_curve["cumulative_capacity"], dco_curve["prices"], bp)
        go_p = _lookup_price(go_curve["cumulative_capacity"], go_curve["prices"], bp)
        consortium_price = dco_p + go_p + lambda_profit

        # 避免重复价格的连续断点
        if abs(consortium_price - prices[-1]) > 1e-6 or len(cumulative_capacity) == 1:
            cumulative_capacity.append(bp)
            prices.append(consortium_price)
        else:
            # 同价格则扩展最后一档的容量
            cumulative_capacity[-1] = bp

    return {
        "cumulative_capacity": cumulative_capacity,
        "prices": prices,
        "max_capacity": max_cap,
        "dco_curve": dco_curve,
        "go_curve": go_curve,
    }


def market_clearing(curves, reserve_demand):
    """
    市场出清模型（§6）
    curves: [{"name": str, "cumulative_capacity": [...], "prices": [...], ...}]
    返回：allocations, clearing_price, total_cost, tier_allocations
    """
    # 提取所有档位
    all_tiers = []
    for curve in curves:
        cap = curve["cumulative_capacity"]
        price = curve["prices"]
        for i in range(1, len(cap)):
            all_tiers.append({
                "name": curve["name"],
                "capacity": cap[i] - cap[i - 1],
                "cost": price[i],
                "tier_idx": i - 1,
            })

    n = len(all_tiers)

    # 总供应上限
    total_supply = sum(t["capacity"] for t in all_tiers)
    effective_demand = min(reserve_demand, total_supply)

    c = [t["cost"] for t in all_tiers]

    # 约束：r_k <= tier_capacity
    A_ub = np.eye(n)
    b_ub = [t["capacity"] for t in all_tiers]

    # 需求约束：sum r_k >= effective_demand → -sum r_k <= -effective_demand
    A_ub_demand = -np.ones((1, n))
    b_ub_demand = [-effective_demand]

    A_ub_full = np.vstack([A_ub, A_ub_demand])
    b_ub_full = b_ub + b_ub_demand

    result = linprog(c, A_ub=A_ub_full, b_ub=b_ub_full,
                     bounds=[(0, None)] * n, method="highs")

    if not result.success:
        raise ValueError(f"市场出清失败: {result.message}")

    # 整理结果
    allocations = {}
    tier_allocations = []
    for i, tier in enumerate(all_tiers):
        alloc = result.x[i]
        name = tier["name"]
        if name not in allocations:
            allocations[name] = {"capacity": 0.0, "cost": 0.0}
        allocations[name]["capacity"] += alloc
        allocations[name]["cost"] += alloc * tier["cost"]
        if alloc > 0.01:
            tier_allocations.append({
                "name": name, "capacity": alloc,
                "cost": tier["cost"], "tier_idx": tier["tier_idx"],
            })

    # 出清价格 = 所有中标档位中报价最高者
    clearing_price = max(t["cost"] for t in tier_allocations) if tier_allocations else 0

    return {
        "allocations": allocations,
        "clearing_price": clearing_price,
        "total_cost": result.fun,
        "tier_allocations": tier_allocations,
    }


def revenue_distribution(clearing_price, tier_allocations, consortia_curves):
    """
    收益分配（§5.4）
    对联合体按 DCO/GO-j 成本比例分配收益。
    """
    result = {}
    for name, curve in consortia_curves.items():
        dco_curve = curve["dco_curve"]
        go_curve = curve["go_curve"]
        dco_revenue = 0.0
        go_revenue = 0.0
        total_capacity = 0.0

        # 找到该联合体的中标档位
        cum_cap = 0.0
        for ta in tier_allocations:
            if ta["name"] != name:
                continue
            # 当前中标档位结束时的累计容量右端点
            cum_cap += ta["capacity"]
            cap_point = cum_cap

            dco_p = _lookup_price(dco_curve["cumulative_capacity"], dco_curve["prices"], cap_point)
            go_p = _lookup_price(go_curve["cumulative_capacity"], go_curve["prices"], cap_point)

            total_p = dco_p + go_p
            if total_p > 0:
                phi_1 = dco_p / total_p
            else:
                phi_1 = 0.5

            tier_revenue = clearing_price * ta["capacity"]
            dco_revenue += phi_1 * tier_revenue
            go_revenue += (1 - phi_1) * tier_revenue
            total_capacity += ta["capacity"]

        result[name] = {
            "dco_revenue": dco_revenue,
            "go_revenue": go_revenue,
            "total_revenue": dco_revenue + go_revenue,
            "total_capacity": total_capacity,
        }

    return result
