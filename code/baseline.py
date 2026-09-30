"""
基线验证核定模块（纯函数，无 I/O）

对应论文 2.2 节（五）基线验证：由相似日序列估计基线，与独立量测的交付期间关口
功率对比，核定实际交付量；统一考核门槛 ε 由市场事前设定。

三条误差链相互独立：
  基线估计误差  相似日估计的"本来会用多少"与当日真实反事实之差
  执行偏差      实际迁出的任务量与中标申报量之差
  计量误差      关口表计准确度等级引入的读数偏差
"""

import numpy as np


def build_day_shape(n_periods, shape_base, shape_peaks):
    """日形状曲线：基准值叠加若干高斯峰，归一化到均值为 1"""
    t = np.arange(n_periods, dtype=float)
    s = np.full(n_periods, float(shape_base))
    for center, width, amp in shape_peaks:
        s = s + amp * np.exp(-((t - center) / width) ** 2)
    return s / s.mean()


def generate_candidate_days(cfg, rng, shape):
    """
    生成历史候选日。按构造含 1 个非工作日、2 个气温或任务量偏差超限日，
    用于检验相似日筛选确实在起作用。

    每个候选日含：
      series      各时段处理速率（相对量，均值约 1）
      is_workday  工作日属性
      temp        气温（℃）
      arrival     任务到达量因子（1 为常年同期水平）
      factor      该日型整体偏差（仅用于生成，不参与核定）
    """
    sigma_day = cfg["sigma_day"]
    sigma_noise = cfg["sigma_noise"]
    today_temp = cfg["today_temp"]
    days = []
    for d in range(cfg["n_candidates"]):
        factor = rng.normal(0.0, sigma_day)
        is_workday = True
        temp = today_temp + rng.normal(0.0, 0.8)
        arrival = 1.0 + factor
        if d == 0:
            is_workday = False
        elif d == 1:
            temp = today_temp + 6.0
        elif d == 2:
            arrival = 1.15
        noise = rng.normal(0.0, sigma_noise, size=shape.size)
        days.append({
            "series": shape * (1.0 + factor) * (1.0 + noise),
            "is_workday": is_workday,
            "temp": temp,
            "arrival": arrival,
            "factor": factor,
        })
    return days


def select_similar_days(candidates, cfg):
    """
    相似日筛选：工作日属性一致、气温偏差不超限、任务到达量偏差不超限。
    不设回退分支，保留多少天就用多少天，实际保留天数由调用方记录。
    """
    kept = []
    for day in candidates:
        if day["is_workday"] != cfg["today_is_workday"]:
            continue
        if abs(day["temp"] - cfg["today_temp"]) > cfg["temp_tol"]:
            continue
        if abs(day["arrival"] - 1.0) > cfg["arrival_tol"]:
            continue
        kept.append(day)
    return kept


def compute_baseline(similar_days):
    """
    基线处理速率：相似日同时段处理速率的均值，即论文式(7i)。
    同时返回相似日之间的离散度，用于标定基线估计误差。
    """
    series = np.vstack([day["series"] for day in similar_days])
    mean = series.mean(axis=0)
    std = series.std(axis=0, ddof=1) if series.shape[0] > 1 else np.zeros_like(mean)
    return mean, std


def generate_today(cfg, rng, shape):
    """
    当日真实反事实：若不调用备用，本时段本来会有的处理速率。
    使用与参考日序列独立的随机数，保持基线估计误差项的统计独立性。
    """
    factor = rng.normal(0.0, cfg["sigma_today"])
    noise = rng.normal(0.0, cfg["sigma_noise"], size=shape.size)
    return shape * (1.0 + factor) * (1.0 + noise)


def simulate_delivery(level_mw, shape, today_rel, baseline_rel, declared_mw, cfg, rng,
                      use_baseline_error=True, use_exec_error=True, use_meas_error=True):
    """
    生成交付期间功率与实交付量（全部为 MW）。

    level_mw     该单元源区域按基线负荷折算的功率水平（形状均值为 1 时的量级）
    today_rel    当日真实反事实（相对形状）
    baseline_rel 基线估计（相对形状）
    declared_mw  申报备用容量序列

    use_* 三个开关用于误差贡献分解：关掉某项即令该项误差为零。
    注意关掉基线估计误差时，当日真值取基线估计本身。
    """
    power = level_mw * shape
    baseline_est = level_mw * baseline_rel
    today_true = level_mw * today_rel if use_baseline_error else baseline_est.copy()

    exec_factor = np.ones_like(declared_mw)
    if use_exec_error:
        lo, hi = cfg["exec_clip"]
        exec_factor = np.clip(
            rng.normal(cfg["exec_mean"], cfg["exec_sigma"], size=declared_mw.size), lo, hi)

    planned_delivery = declared_mw * exec_factor

    # 交付量不能超过当日真实可中断负荷。此前直接用
    # ``today_true - delivered``，当申报容量接近基线功率且当日负荷
    # 随机下降时，会生成物理上不可能的负负荷。这里把超出部分保留为
    # 交付短缺，交由偏差率考核，不再允许它穿透到实际功率中。
    flex_share = float(cfg.get("flex_share", 1.0))
    if not 0.0 <= flex_share <= 1.0:
        raise ValueError("flex_share 必须位于 [0, 1] 区间")
    available_flex = np.maximum(today_true, 0.0) * flex_share
    delivered = np.minimum(np.maximum(planned_delivery, 0.0), available_flex)
    delivery_shortfall = np.maximum(planned_delivery - delivered, 0.0)
    actual_true = today_true - delivered

    if use_meas_error:
        # 表计准确度等级按关口功率量程计，调用前读数与交付期间读数各自独立
        meter_during = rng.normal(0.0, cfg["sigma_meas"] * power)
        meter_pre = rng.normal(0.0, cfg["sigma_meas"] * power)
    else:
        meter_during = np.zeros_like(power)
        meter_pre = np.zeros_like(power)

    # 关口功率是物理量，表计噪声不能使导出的功率小于零。
    actual_measured = np.maximum(actual_true + meter_during, 0.0)
    pre_measured = np.maximum(today_true + meter_pre, 0.0)
    measured_reserve = baseline_est - actual_measured

    return {
        "baseline_est": baseline_est,
        "pre_measured": pre_measured,
        "today_true": today_true,
        "declared": declared_mw,
        "planned_delivery": planned_delivery,
        "delivered": delivered,
        "delivery_shortfall": delivery_shortfall,
        "actual_true": actual_true,
        "actual_measured": actual_measured,
        "measured_reserve": measured_reserve,
        "exec_factor": exec_factor,
    }


def compute_deviation(measured_reserve, declared_mw):
    """偏差率：实交付量与申报容量之差，相对申报容量"""
    return np.abs(measured_reserve - declared_mw) / declared_mw



def sweep_epsilon(deviations, grid):
    """ε 扫描：各取值下的合格率与平均结算容量比例"""
    dev = np.asarray(deviations, dtype=float)[:, None]
    eps = np.asarray(grid, dtype=float)[None, :]
    ok = dev <= eps
    ratio = np.where(ok, 1.0, eps / np.maximum(dev, 1e-12))
    return ok.mean(axis=0), ratio.mean(axis=0)


def settle(deviation, eps, declared, clearing_price):
    """
    单档考核：偏差率不超过 ε 全额结算容量费；
    超出时结算容量按 ε 与偏差率之比折算，扣减金额为差额部分对应的容量费。
    """
    dev = np.asarray(deviation, dtype=float)
    ratio = np.where(dev <= eps, 1.0, eps / np.maximum(dev, 1e-12))
    settled = declared * ratio
    deduction = (declared - settled) * clearing_price
    return settled, deduction
