"""第二章（1）—（22）、（24）：队列实验与单时点容量；不使用第三章模型。"""
from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import linprog


CENTERS = ("source", "target")
MODES = ("immediate", "queued")


def load_inputs(parameters, root):
    """式（7）的逆映射；小时电量 / 小时数 = 平均 MW。"""
    frames, arrivals, capacities = [], [], []
    for k, center in enumerate(CENTERS):
        frame = pd.read_csv(Path(root) / parameters["input_files"][center])
        hours = frame["小时"].to_numpy()
        energy = frame["电量(MWh)"].to_numpy(float)
        if not np.array_equal(hours, np.arange(parameters["arrival_hours"])):
            raise ValueError(f"{center}: 小时必须连续且恰为0～23")
        if not np.isfinite(energy).all():
            raise ValueError("输入电量含非有限值")
        power = energy / parameters["dt"]
        # 对应公式（7）：a = (P - beta) / alpha * dt。
        tasks = (power - parameters["beta"][k]) / parameters["alpha"][k] * parameters["dt"]
        if (tasks < 0).any():
            raise ValueError("beta 不得高于原始最小功率")
        capacity = tasks.max() / parameters["dt"] * parameters["capacity_peak_factors"][k]
        arrivals.append(tasks)
        capacities.append(capacity)
        frames.append(pd.DataFrame(dict(center=center, hour=hours, energy_mwh=energy,
            power_mw=power, arrivals=tasks, alpha=parameters["alpha"][k],
            beta_mw=parameters["beta"][k], processing_limit=capacity,
            reconstructed_power_mw=parameters["alpha"][k] * tasks / parameters["dt"] + parameters["beta"][k])))
    return np.array(arrivals), np.array(capacities), pd.concat(frames, ignore_index=True)


def edf(queue, amount):
    """实验调度规则：年龄越大越先处理；不是论文额外数学约束。"""
    result = np.zeros_like(queue)
    for d in range(len(queue) - 1, -1, -1):
        result[d] = min(queue[d], max(0., amount))
        amount -= result[d]
    return result


def make_snapshot(previous, arrival):
    # 对应公式（9）—（12）：尚未迁移的本时段队列，d=0为新到达。
    return np.column_stack((arrival, previous))


def simulate(parameters, arrivals, scales=(1., 1.), migration=True, scenario="baseline"):
    """完整日 + 清空尾部；迁移任务当小时执行，不再次迁移。"""
    dt, tol = parameters["dt"], parameters["tolerance"]
    caps = np.asarray(parameters["processing_limits"])
    a = np.asarray(arrivals) * np.asarray(scales)[:, None]
    previous = np.zeros((2, 0))
    summary, layers, snapshots = [], [], {}
    # 推导的安全清空上界，不用固定尾部长度删除尚未完成任务。
    max_hours = parameters["arrival_hours"] + int(np.ceil(a.sum() / (caps.min() * dt))) + parameters["deadline"] + 2
    for hour in range(max_hours):
        arrival = a[:, hour] if hour < a.shape[1] else np.zeros(2)
        pre = make_snapshot(previous, arrival)
        local = np.array([edf(pre[k], caps[k] * dt) for k in range(2)])
        snapshots[hour] = dict(hour=hour, pre=pre.copy(), baseline_processed=local.copy(),
                               arrivals=arrival.copy(), previous=previous.copy())
        # 对应公式（1）、（14）：聚合分层迁移量受 s*y <= B 约束。
        free = max(0., caps[1] * dt - local[1].sum())
        migration_limit = min(parameters["bandwidth_gb_h"] / parameters["task_size_gb"] * dt, free)
        moved = edf(pre[0] - local[0], migration_limit) if migration else np.zeros(pre.shape[1])
        # 对应公式（9）—（12）：迁移保留任务原来的年龄。
        q = pre.copy()
        q[0] -= moved
        q[1] += moved
        processed = local.copy()
        processed[1] += moved
        # 对应公式（13）：r = q - p*dt；processed 是任务量。
        remaining = q - processed
        if remaining.min() < -tol:
            raise AssertionError("负剩余队列")
        remaining[np.abs(remaining) < tol] = 0.
        for k, center in enumerate(CENTERS):
            out = moved if k == 0 else np.zeros_like(moved)
            inc = moved if k == 1 else np.zeros_like(moved)
            D = parameters["deadline"]
            summary.append(dict(scenario=scenario, hour=hour, center=center,
                phase="day" if hour < a.shape[1] else "drain", external_arrivals=arrival[k],
                accepted=arrival[k], rejected=0., processed=processed[k].sum(),
                processing_rate=processed[k].sum()/dt, migrated_out=out.sum(), migrated_in=inc.sum(),
                remaining=remaining[k].sum(), newly_overdue=remaining[k, D] if D < pre.shape[1] else 0.,
                overdue_backlog=remaining[k, D:].sum(), queue_before_migration=pre[k].sum(),
                power_mw=parameters["alpha"][k]*processed[k].sum()/dt+parameters["beta"][k],
                migration_power_mw=parameters["epsilon_send_recv"][k]*moved.sum()/dt))
            for d in range(pre.shape[1]):
                prev = previous[k, d-1] if d else 0.
                expected_q = (arrival[k] if d == 0 else prev) + inc[d] - out[d]
                layers.append(dict(scenario=scenario, hour=hour, center=center, age=d,
                    previous_remaining=prev, external_arrivals=arrival[k] if d == 0 else 0.,
                    pre=pre[k,d], migrated_out=out[d], migrated_in=inc[d], q=q[k,d],
                    processed=processed[k,d], processing_rate=processed[k,d]/dt, remaining=remaining[k,d],
                    queue_formula="9" if k == 0 and d == 0 else "10" if d == 0 else "11" if k == 0 else "12",
                    queue_residual=q[k,d]-expected_q,
                    formula13_residual=remaining[k,d]-q[k,d]+processed[k,d]))
        previous = remaining
        if hour >= a.shape[1]-1 and remaining.sum() <= tol:
            break
    else:
        raise AssertionError("安全上界内未清空任务，不能截断仿真")
    return dict(summary=pd.DataFrame(summary), layers=pd.DataFrame(layers), snapshots=snapshots,
                scales=list(scales), final_hour=hour)


def compute_max_reserve(parameters, snapshot, mode="immediate"):
    """输入参数和独立基线快照，返回式（24）单时点最优容量与完整分层调度。

    LP仅显式保留每个年龄层的y；其余变量由（9）—（13）解析消元。
    新增实验口径：y[d]*dt <= 基线源侧该层处理量，确保实际卸载。
    immediate: 不挤占目标基线服务，迁入即处理；queued: 允许迁入剩余留队。
    本函数不写文件，便于后续章节直接调用。
    """
    if mode not in MODES:
        raise ValueError(f"mode 必须属于 {MODES}")
    dt, tol = parameters["dt"], parameters["tolerance"]
    alpha = np.asarray(parameters["alpha"], float)
    caps = np.asarray(parameters["processing_limits"], float)
    if dt <= 0 or np.any(alpha <= 0) or np.any(caps <= 0) or parameters["task_size_gb"] <= 0:
        raise ValueError("时长、alpha、处理能力和单任务数据量必须为正")
    pre = np.asarray(snapshot["pre"], float)
    base = np.asarray(snapshot["baseline_processed"], float)
    if pre.shape != base.shape or pre.shape[0] != 2 or pre.shape[1] == 0:
        raise ValueError("快照必须为两个中心的等长分层队列")
    if (pre < -tol).any() or (base < -tol).any() or (base > pre+tol).any():
        raise ValueError("快照队列或基线处理量非法")
    if (base.sum(axis=1) > caps*dt+tol).any():
        raise ValueError("基线处理量超过处理能力")
    if parameters["bandwidth_gb_h"] < 0 or parameters["generator_reserve_mw"] < 0:
        raise ValueError("带宽与机组备用不得为负")
    n = pre.shape[1]
    # 对应公式（1）、（14）：s * sum_d(y[d]) <= B。
    rows = [np.ones(n)*parameters["task_size_gb"]]
    limits = [parameters["bandwidth_gb_h"]]
    # 对应公式（20）—（22）：alpha_v * sum_d(y[d]) <= R_gen。
    rows.append(np.ones(n)*alpha[1])
    limits.append(parameters["generator_reserve_mw"])
    headroom = max(0., caps[1] - base[1].sum()/dt)
    if mode == "immediate":
        # 对应公式（15）+ 实验口径：目标处理率=基线处理率+sum(y)。
        rows.append(np.ones(n))
        limits.append(headroom)
    # 对应公式（9）、（11）、（13）与源侧可交付口径：
    # p_u[d] = p_u_base[d] - y[d] >= 0，q_u[d]=pre_u[d]-y[d]*dt。
    bounds = [(0., max(0., value/dt)) for value in base[0]]
    # 对应公式（16）—（19）、（24）：max alpha_u * sum_d y[d]。
    solution = linprog(-alpha[0]*np.ones(n), A_ub=np.array(rows), b_ub=np.array(limits),
                       bounds=bounds, method="highs")
    if not solution.success:
        raise RuntimeError(f"容量优化失败：{solution.message}")
    moved = np.maximum(0., solution.x)*dt
    q = pre.copy()
    # 对应公式（9）—（12）：分层迁出减、迁入加。
    q[0] -= moved
    q[1] += moved
    processed = base.copy()
    processed[0] -= moved
    # 对应公式（13）、（15）；queued用空闲能力处理一部分，余量留队。
    executed_in = moved.copy() if mode == "immediate" else edf(moved, headroom*dt)
    processed[1] += executed_in
    remaining = q-processed
    rate = moved.sum()/dt
    reserve = alpha[0]*rate
    # 对应公式（2）—（6）：量纲分别为GB、MW、h、h。
    volume = parameters["task_size_gb"]*rate*dt
    bandwidth = parameters["bandwidth_gb_h"]
    tx_delay = volume/bandwidth if bandwidth else 0.
    prop_delay = parameters["distance_km"]/(parameters["fiber_speed_factor"]*parameters["light_speed_km_s"])/parameters["seconds_per_hour"]
    details = []
    for k, center in enumerate(CENTERS):
        for d in range(n):
            details.append(dict(center=center, age=d, pre=pre[k,d], q=q[k,d],
                baseline_processed=base[k,d], processed=processed[k,d], remaining=remaining[k,d],
                migrated_out=moved[d] if k == 0 else 0., migrated_in=moved[d] if k == 1 else 0.,
                queue_residual=q[k,d]-pre[k,d]+(moved[d] if k == 0 else -moved[d]),
                formula13_residual=remaining[k,d]-q[k,d]+processed[k,d]))
    per_center = []
    D = parameters["deadline"]
    for k, center in enumerate(CENTERS):
        per_center.append(dict(center=center, max_reserve_mw=reserve if k == 0 else 0.,
            pair_max_reserve_mw=reserve, external_arrivals=float(snapshot["arrivals"][k]),
            processed=processed[k].sum(), migrated_out=moved.sum() if k == 0 else 0.,
            migrated_in=moved.sum() if k == 1 else 0., remaining=remaining[k].sum(),
            newly_overdue=remaining[k,D] if D < n else 0., overdue_backlog=remaining[k,D:].sum(),
            power_mw=alpha[k]*processed[k].sum()/dt+parameters["beta"][k],
            migration_power_mw=parameters["epsilon_send_recv"][k]*rate))
    return dict(max_reserve_mw=reserve, migration_rate=rate, status=solution.message,
        optimal=solution.success, layers=pd.DataFrame(details), centers=pd.DataFrame(per_center),
        bandwidth_slack_gb_h=bandwidth-parameters["task_size_gb"]*rate,
        generator_slack_mw=parameters["generator_reserve_mw"]-alpha[1]*rate,
        source_service_slack=base[0].sum()/dt-rate,
        target_processing_slack=caps[1]-processed[1].sum()/dt,
        capacity_consumed_mw=alpha[1]*rate, actual_target_increase_mw=alpha[1]*executed_in.sum()/dt,
        source_actual_release_mw=alpha[0]*(base[0].sum()-processed[0].sum())/dt,
        transfer_volume_gb=volume, transmission_delay_h=tx_delay, propagation_delay_h=prop_delay,
        max_constraint_violation=max(0., float(-remaining.min()),
            float((processed.sum(axis=1)/dt-caps).max()),
            float((np.array(rows)@solution.x-np.array(limits)).max())))


def select_overload(parameters, arrivals):
    trials = []
    selected = None
    for factor in parameters["overload_candidates"]:
        run = simulate(parameters, arrivals, (factor, factor), scenario="overload")
        late = run["summary"].newly_overdue.sum()
        trials.append(dict(factor=factor, newly_overdue=late,
                           peak_backlog=run["summary"].overdue_backlog.max(), final_hour=run["final_hour"]))
        if late > parameters["tolerance"]:
            selected = run
            break
    if selected is None:
        raise AssertionError(f"扫描未产生逾期；需调整实验参数，已扫描：{trials}")
    return selected, pd.DataFrame(trials)


def compute_deadline_reserve(parameters, snapshots):
    """14时迁入任务可排队，但须在年龄d=4的时段末前执行。

    本实验新增的截止条件只针对本次迁入任务；冻结两侧无迁移基线服务。
    x[d,k]为到达时年龄d的迁入任务，在k小时后由目标侧完成的任务量。
    k只允许0..D-d，因此每一份迁入任务均在截止前处理完，不丢弃。
    """
    dt, D, hour = parameters["dt"], parameters["deadline"], parameters["scan_hour"]
    alpha = parameters["alpha"]
    current = snapshots[hour]
    base = np.asarray(current["baseline_processed"])
    pre = np.asarray(current["pre"])
    # 对应公式（9）—（13）：迁出可替代当小时本地处理，保留原有年龄。
    # 新增实验条件：已经超过截止年龄的任务不得计入有截止保障的迁移量。
    ages = range(min(D+1,pre.shape[1]))
    indices = [(d,k) for d in ages for k in range(D-d+1)]
    future_spare = []
    for k in range(D+1):
        # 若基线已在该时段前清空，后续无外部到达、处理量为0。
        snap = snapshots.get(hour+k)
        baseline_target = snap["baseline_processed"][1].sum() if snap else 0.
        future_spare.append(max(0.,parameters["processing_limits"][1]*dt-baseline_target))
    rows, limits = [], []
    # 对应公式（1）（14）：各层14时迁出总任务量受带宽上限约束。
    rows.append(np.ones(len(indices))*parameters["task_size_gb"])
    limits.append(parameters["bandwidth_gb_h"]*dt)
    # 对应公式（20）—（22）：按14时全部迁移速率配置机组备用。
    rows.append(np.ones(len(indices))*alpha[1])
    limits.append(parameters["generator_reserve_mw"]*dt)
    # 对应公式（9）（11）（13）：每层迁移不能超过该层基线处理量。
    for d in ages:
        rows.append(np.array([float(age==d) for age,k in indices]))
        limits.append(base[0,d])
    # 对应公式（13）（15）：未来各时段新增处理不超过目标侧空闲算力。
    for k in range(D+1):
        rows.append(np.array([float(offset==k) for d,offset in indices]))
        limits.append(future_spare[k])
    # 对应公式（24）：最大化14时源侧释放的备用容量。
    sol = linprog(-np.ones(len(indices))*alpha[0]/dt, A_ub=np.array(rows),b_ub=np.array(limits),
                  bounds=(0,None),method="highs")
    if not sol.success:
        raise RuntimeError(f"截止时间容量优化失败：{sol.message}")
    x = np.maximum(sol.x,0.)
    migrated = np.zeros(pre.shape[1])
    now_processed = np.zeros(pre.shape[1])
    for value,(d,k) in zip(x,indices):
        migrated[d] += value
        if k==0:
            now_processed[d] += value
    q = pre.copy()
    q[0] -= migrated
    q[1] += migrated
    processed = base.copy()
    processed[0] -= migrated
    processed[1] += now_processed
    remaining = q-processed
    schedule = []
    for d in ages:
        for k in range(D-d+1):
            selected = sum(x[j] for j,(age,offset) in enumerate(indices) if age==d and offset==k)
            schedule.append(dict(initial_age=d, processing_hour=hour+k, processing_age=d+k,
                                 processed=selected, deadline=D, target_baseline_spare=future_spare[k]))
    centers = []
    reserve = alpha[0]*migrated.sum()/dt
    for k,center in enumerate(CENTERS):
        centers.append(dict(center=center, max_reserve_mw=reserve if k==0 else 0.,
            pair_max_reserve_mw=reserve, external_arrivals=current["arrivals"][k],
            processed=processed[k].sum(), migrated_out=migrated.sum() if k==0 else 0.,
            migrated_in=migrated.sum() if k==1 else 0., remaining=remaining[k].sum(),
            newly_overdue=remaining[k,D] if D < pre.shape[1] else 0.,
            overdue_backlog=remaining[k,D:].sum()))
    return dict(max_reserve_mw=reserve, migrated=migrated, schedule=pd.DataFrame(schedule),
                centers=pd.DataFrame(centers), target_spare=future_spare,
                processing_now=now_processed.sum(), processing_later=migrated.sum()-now_processed.sum(),
                target_baseline_processed=base[1].sum(), source_baseline_processed=base[0].sum(),
                max_constraint_violation=max(0.,float((np.array(rows)@x-np.array(limits)).max()),float(-remaining.min())),
                status=sol.message)


def run_capacity_experiments(parameters, arrivals, scenarios):
    """每小时独立反事实，禁止把多个时点最大容量拼成一条实际调度轨迹。"""
    hourly, detailed, bandwidth_rows, heat_rows, comparison_rows = [], [], [], [], []
    comparison_centers, comparison_layers = [], []
    deadline_rows, deadline_schedule, deadline_centers = [], [], []
    for scenario, scales in scenarios.items():
        baseline = simulate(parameters, arrivals, scales, migration=False, scenario=scenario)
        for hour in range(parameters["arrival_hours"]):
            for mode in MODES:
                result = compute_max_reserve(parameters, baseline["snapshots"][hour], mode)
                for row in result["centers"].to_dict("records"):
                    hourly.append(dict(scenario=scenario, hour=hour, mode=mode, **row,
                        bandwidth_slack_gb_h=result["bandwidth_slack_gb_h"],
                        generator_slack_mw=result["generator_slack_mw"],
                        actual_target_increase_mw=result["actual_target_increase_mw"],
                        capacity_consumed_mw=result["capacity_consumed_mw"],
                        transfer_volume_gb=result["transfer_volume_gb"],
                        transmission_delay_h=result["transmission_delay_h"],
                        propagation_delay_h=result["propagation_delay_h"],
                        max_constraint_violation=result["max_constraint_violation"]))
                for row in result["layers"].to_dict("records"):
                    detailed.append(dict(scenario=scenario, hour=hour, mode=mode, **row))
    base = simulate(parameters, arrivals, migration=False)
    snap = base["snapshots"][parameters["scan_hour"]]
    result_keys = ["max_reserve_mw", "migration_rate", "bandwidth_slack_gb_h", "generator_slack_mw",
                   "target_processing_slack", "source_service_slack", "max_constraint_violation",
                   "capacity_consumed_mw", "actual_target_increase_mw", "source_actual_release_mw",
                   "transfer_volume_gb", "transmission_delay_h", "propagation_delay_h"]
    for mode in MODES:
        for bandwidth in parameters["bandwidth_scan"]:
            result = compute_max_reserve({**parameters, "bandwidth_gb_h":bandwidth}, snap, mode)
            bandwidth_rows.append(dict(mode=mode, hour=parameters["scan_hour"], bandwidth_gb_h=bandwidth,
                **{k:result[k] for k in result_keys}))
    for source_scale in parameters["scale_scan"]:
        for target_scale in parameters["scale_scan"]:
            baseline = simulate(parameters, arrivals, (source_scale, target_scale), migration=False)
            snap = baseline["snapshots"][parameters["scan_hour"]]
            for mode in MODES:
                # 实验设计：热力图单独固定较宽带宽，避免50GB/h掩盖算力差异。
                result = compute_max_reserve({**parameters,"bandwidth_gb_h":parameters["heatmap_bandwidth_gb_h"]}, snap, mode)
                heat_rows.append(dict(mode=mode, hour=parameters["scan_hour"], source_scale=source_scale,
                    target_scale=target_scale, bandwidth_gb_h=parameters["heatmap_bandwidth_gb_h"],
                    source_baseline_processed=snap["baseline_processed"][0].sum(),
                    target_baseline_processed=snap["baseline_processed"][1].sum(),
                    **{k:result[k] for k in result_keys}))
            # 与图8仅更改式（1）的带宽，其余快照和式（9）—（24）口径一致。
            comparison = compute_max_reserve({**parameters,"bandwidth_gb_h":parameters["comparison_bandwidth_gb_h"]},snap,"immediate")
            comparison_rows.append(dict(mode="immediate",hour=parameters["scan_hour"],source_scale=source_scale,
                target_scale=target_scale,bandwidth_gb_h=parameters["comparison_bandwidth_gb_h"],
                source_baseline_processed=snap["baseline_processed"][0].sum(),
                target_baseline_processed=snap["baseline_processed"][1].sum(),
                **{k:comparison[k] for k in result_keys}))
            comparison_key = dict(mode="immediate",hour=parameters["scan_hour"],source_scale=source_scale,
                                  target_scale=target_scale,bandwidth_gb_h=parameters["comparison_bandwidth_gb_h"])
            comparison_centers.extend(dict(**comparison_key,**row) for row in comparison["centers"].to_dict("records"))
            comparison_layers.extend(dict(**comparison_key,**row) for row in comparison["layers"].to_dict("records"))
            deadline = compute_deadline_reserve({**parameters,"bandwidth_gb_h":parameters["heatmap_bandwidth_gb_h"]},baseline["snapshots"])
            key = dict(hour=parameters["scan_hour"],source_scale=source_scale,target_scale=target_scale,
                       bandwidth_gb_h=parameters["heatmap_bandwidth_gb_h"])
            deadline_rows.append(dict(**key,max_reserve_mw=deadline["max_reserve_mw"],
                source_baseline_processed=deadline["source_baseline_processed"],
                target_baseline_processed=deadline["target_baseline_processed"],
                processing_now=deadline["processing_now"],processing_later=deadline["processing_later"],
                max_constraint_violation=deadline["max_constraint_violation"],status=deadline["status"]))
            deadline_schedule.extend([dict(**key,**row) for row in deadline["schedule"].to_dict("records")])
            deadline_centers.extend([dict(**key,**row) for row in deadline["centers"].to_dict("records")])
    return dict(hourly=pd.DataFrame(hourly), layers=pd.DataFrame(detailed),
                bandwidth=pd.DataFrame(bandwidth_rows), heatmap=pd.DataFrame(heat_rows),
                comparison_heatmap=pd.DataFrame(comparison_rows),
                comparison_centers=pd.DataFrame(comparison_centers),comparison_layers=pd.DataFrame(comparison_layers),
                deadline_heatmap=pd.DataFrame(deadline_rows), deadline_schedule=pd.DataFrame(deadline_schedule),
                deadline_centers=pd.DataFrame(deadline_centers))


def verify_experiments(parameters, arrivals, inputs, runs, capacity):
    """有物理意义的边界及守恒验收；任一失败即停止交付。"""
    tol = parameters["tolerance"]
    checks = []
    def check(name, passed, evidence, category='calculation'):
        checks.append(dict(check=name, passed=bool(passed), evidence=str(evidence), category=category))
    check("公式7输入逆映射", np.max(abs(inputs.power_mw-inputs.reconstructed_power_mw)) <= tol,
          np.max(abs(inputs.power_mw-inputs.reconstructed_power_mw)))
    for name, run in runs.items():
        s, l = run["summary"], run["layers"]
        check(f"{name}:公式9—13逐层残差", max(l.queue_residual.abs().max(),l.formula13_residual.abs().max()) <= tol,
              max(l.queue_residual.abs().max(),l.formula13_residual.abs().max()))
        for k, center in enumerate(CENTERS):
            f = s[s.center == center].sort_values("hour")
            residual = f.external_arrivals.to_numpy()+np.r_[0.,f.remaining.to_numpy()[:-1]]+f.migrated_in.to_numpy()-f.migrated_out.to_numpy()-f.processed.to_numpy()-f.remaining.to_numpy()
            check(f"{name}:{center}:逐小时守恒", abs(residual).max() <= tol, abs(residual).max())
            check(f"{name}:{center}:公式15", f.processing_rate.max() <= parameters["processing_limits"][k]+tol, f.processing_rate.max())
            check(f"{name}:{center}:队列非负", l[l.center==center].remaining.min() >= -tol, l[l.center==center].remaining.min())
        by_hour = s.groupby("hour").sum(numeric_only=True)
        check(f"{name}:迁移收支及带宽", (by_hour.migrated_in-by_hour.migrated_out).abs().max() <= tol and by_hour.migrated_out.max()/parameters["dt"]*parameters["task_size_gb"] <= parameters["bandwidth_gb_h"]+tol, by_hour.migrated_out.max())
        check(f"{name}:最终清空且总到达等于总完成", s[s.hour==s.hour.max()].remaining.sum() <= tol and abs(s.external_arrivals.sum()-s.processed.sum()) <= tol, s.external_arrivals.sum()-s.processed.sum())
        check(f"{name}:迁入任务当小时处理且不再迁移", np.all(l[l.center=="target"].processed+tol >= l[l.center=="target"].migrated_in) and (s[s.center=="target"].migrated_out==0).all(), "迁入当小时执行、目标无迁出")
    check("基础组无逾期", runs["baseline"]["summary"].newly_overdue.sum() <= tol, runs["baseline"]["summary"].newly_overdue.sum())
    over = runs["overload"]["summary"]
    check("超载组真实逾期", over.newly_overdue.sum() > tol, over.newly_overdue.sum())
    check("逾期继续留队", runs["overload"]["layers"].loc[lambda f:f.age>parameters["deadline"],"processed"].sum()>tol, "d>4存在实际完成量")
    check("跨日任务清空", over.hour.max() >= parameters["arrival_hours"], over.hour.max())
    for mode in MODES:
        b = capacity["bandwidth"].query("mode == @mode").sort_values("bandwidth_gb_h")
        diff = np.diff(b.max_reserve_mw)
        check(f"{mode}:带宽容量非递减", (diff>=-tol).all(), b.max_reserve_mw.tolist())
        check(f"{mode}:扫描范围内有增长和平台", (diff>tol).any() and (abs(diff)<=tol).any(), b.max_reserve_mw.tolist(), 'experiment')
        h = capacity["heatmap"].query("mode == @mode").pivot(index="target_scale", columns="source_scale", values="max_reserve_mw").sort_index().sort_index(axis=1)
        check(f"{mode}:源侧倍率非递减", (np.diff(h.to_numpy(),axis=1)>=-tol).all(), np.diff(h.to_numpy(),axis=1).min())
        if mode == "immediate":
            check("当小时处理:目标倍率非递增", (np.diff(h.to_numpy(),axis=0)<=tol).all(), "平台允许存在")
            check("当小时处理:目标倍率变化可观察", (np.diff(h.to_numpy(),axis=0)<-tol).any(), "带宽过小时可无变化", 'experiment')
        else:
            check("允许排队:目标倍率不改变公式容量", np.max(np.ptp(h.to_numpy(),axis=0)) <= tol, np.max(np.ptp(h.to_numpy(),axis=0)))
    check("逐小时LP约束满足", capacity["hourly"].max_constraint_violation.max() <= tol, capacity["hourly"].max_constraint_violation.max())
    check("容量分层公式9—13残差", max(capacity["layers"].queue_residual.abs().max(),capacity["layers"].formula13_residual.abs().max()) <= tol, "逐时逐层检查")
    small = capacity["comparison_heatmap"]
    big = capacity["heatmap"].query("mode == 'immediate'")
    comparison = small.merge(big,on=["source_scale","target_scale"],suffixes=("_small","_big"))
    check("带宽对比:约束满足且较小带宽容量不超过较大带宽", small.max_constraint_violation.max()<=tol and
          (comparison.max_reserve_mw_small <= comparison.max_reserve_mw_big+tol).all(),
          f"小带宽最优容量范围 {small.max_reserve_mw.min():.3f}～{small.max_reserve_mw.max():.3f} MW")
    dh, ds = capacity["deadline_heatmap"], capacity["deadline_schedule"]
    check("截止口径:迁入任务处理年龄不超过4", (ds.loc[ds.processed>tol,"processing_age"]<=parameters["deadline"]).all(),
          ds.loc[ds.processed>tol,"processing_age"].max())
    sched = ds.groupby(["source_scale","target_scale","processing_hour"],as_index=False).agg(processed=("processed","sum"),spare=("target_baseline_spare","first"))
    check("截止口径:每小时目标处理不超空闲能力", (sched.processed<=sched.spare+tol).all(), (sched.processed-sched.spare).max())
    total = ds.groupby(["source_scale","target_scale"],as_index=False).processed.sum()
    merged = dh.merge(total,on=["source_scale","target_scale"])
    check("截止口径:迁入任务全部按时完成", (abs(merged.processed*parameters["alpha"][0]/parameters["dt"]-merged.max_reserve_mw)<=tol).all(),
          (merged.processed*parameters["alpha"][0]/parameters["dt"]-merged.max_reserve_mw).abs().max())
    check("截止口径:规划约束满足", dh.max_constraint_violation.max()<=tol, dh.max_constraint_violation.max())
    queued = capacity["heatmap"].query("mode == 'queued'")[["source_scale","target_scale","max_reserve_mw"]]
    compare = dh.merge(queued,on=["source_scale","target_scale"],suffixes=("_deadline","_queued"))
    check("截止口径:容量不超过无期限排队口径", (compare.max_reserve_mw_deadline<=compare.max_reserve_mw_queued+tol).all(),
          (compare.max_reserve_mw_deadline-compare.max_reserve_mw_queued).max())
    # 边界例：目标当时满载、下一小时空闲；d=4不能等待，d=0可以等待。
    toy_pre = np.zeros((2,parameters["deadline"]+1))
    toy_pre[0,parameters["deadline"]] = 1.
    toy_pre[1,0] = parameters["processing_limits"][1]*parameters["dt"]
    toy_snapshot = dict(pre=toy_pre.copy(),baseline_processed=toy_pre.copy(),arrivals=np.zeros(2))
    toy_future = dict(pre=np.zeros_like(toy_pre),baseline_processed=np.zeros_like(toy_pre),arrivals=np.zeros(2))
    toy_times = {parameters["scan_hour"]:toy_snapshot,parameters["scan_hour"]+1:toy_future}
    old_task = compute_deadline_reserve(parameters,toy_times)
    young_pre = toy_pre.copy()
    young_pre[0,parameters["deadline"]] = 0.
    young_pre[0,0] = 1.
    young_times = {**toy_times,parameters["scan_hour"]:dict(pre=young_pre,baseline_processed=young_pre.copy(),arrivals=np.zeros(2))}
    young_task = compute_deadline_reserve(parameters,young_times)
    check("截止边界:d=4必须当时完成而d=0可以等待", old_task["max_reserve_mw"]<=tol and abs(young_task["processing_later"]-1.)<=tol,
          [old_task["max_reserve_mw"],young_task["processing_later"]])
    base = simulate(parameters, arrivals, migration=False)
    snapshot = base["snapshots"][parameters["scan_hour"]]
    for mode in MODES:
        zero_b = compute_max_reserve({**parameters,"bandwidth_gb_h":0.}, snapshot, mode)
        zero_g = compute_max_reserve({**parameters,"generator_reserve_mw":0.}, snapshot, mode)
        check(f"{mode}:零带宽", abs(zero_b["max_reserve_mw"])<=tol, zero_b["max_reserve_mw"])
        check(f"{mode}:零机组备用", abs(zero_g["max_reserve_mw"])<=tol, zero_g["max_reserve_mw"])
    full = dict(snapshot)
    full["pre"] = snapshot["pre"].copy()
    full["baseline_processed"] = snapshot["baseline_processed"].copy()
    extra = parameters["processing_limits"][1]*parameters["dt"]-full["baseline_processed"][1].sum()
    full["pre"][1,0] += extra
    full["baseline_processed"][1,0] += extra
    immediate = compute_max_reserve(parameters, full,"immediate")
    queued = compute_max_reserve(parameters, full,"queued")
    check("目标无空闲:当小时容量为零、排队口径可正", abs(immediate["max_reserve_mw"])<=tol and queued["max_reserve_mw"]>tol,
          [immediate["max_reserve_mw"],queued["max_reserve_mw"]])
    empty = {**snapshot,"pre":snapshot["pre"].copy(),"baseline_processed":snapshot["baseline_processed"].copy()}
    empty["pre"][0] = 0.
    empty["baseline_processed"][0] = 0.
    check("源侧无任务则零迁移", all(compute_max_reserve(parameters,empty,m)["max_reserve_mw"]<=tol for m in MODES), "两口径均为0")
    # 独立边界例：为10MW配套备用提供充足源侧任务、处理能力及带宽。
    # 不依赖主工况带宽是否足够；alpha变化不能使边界测试误判为物理失败。
    rate = 20./parameters['alpha'][1]
    toy_base = np.array([[rate*parameters['dt']], [0.]])
    toy_parameters = {**parameters, 'generator_reserve_mw':10.,
                      'bandwidth_gb_h':rate*parameters['task_size_gb'],
                      'processing_limits':[max(parameters['processing_limits'][0],rate), parameters['processing_limits'][1]]}
    limited = compute_max_reserve(toy_parameters,dict(pre=toy_base.copy(),baseline_processed=toy_base.copy(),arrivals=np.zeros(2)),"queued")
    check("正机组备用成为有效瓶颈", abs(limited["capacity_consumed_mw"]-10.)<=tol,limited["capacity_consumed_mw"])
    # 独立小例：源侧首小时6任务、能力1任务/h，第4年龄末余1逾期，第5年龄完成。
    toy = np.zeros((2,6))
    toy[0,0] = 6.
    tiny = simulate({**parameters,"arrival_hours":6,"processing_limits":[1.,1.],"dt":1.,"deadline":4},toy,migration=False)
    ts = tiny["summary"]
    check("截止边界和首次逾期不重复计量", abs(ts.newly_overdue.sum()-1.)<=tol and tiny["layers"].loc[lambda f:f.age==5,"processed"].sum()==1.,
          "d=4末剩1首次逾期，d=5完成1，不丢弃、不重复计数")
    return pd.DataFrame(checks)


def audit_formulas(parameters, runs, capacity):
    """每个已使用公式的数值审计；不将缺失的（23）混入模型。"""
    rows = []
    def add(experiment, scenario, mode, hour, formula, lhs, rhs, kind="equality", center="pair", age=-1):
        residual = float(lhs-rhs)
        violation = abs(residual) if kind=="equality" else max(0.,residual)
        rows.append(dict(experiment=experiment,scenario=scenario,mode=mode,hour=hour,
                         center=center,age=age,formula=formula,kind=kind,lhs=lhs,rhs=rhs,
                         residual=residual,violation=violation))
    dt, alpha, beta = parameters["dt"], parameters["alpha"], parameters["beta"]
    for scenario, run in runs.items():
        for row in run["layers"].to_dict("records"):
            args = ("queue",scenario,"edf",row["hour"])
            add(*args,row["queue_formula"],row["q"],row["pre"]-row["migrated_out"]+row["migrated_in"],center=row["center"],age=row["age"])
            add(*args,"13",row["remaining"],row["q"]-row["processed"],center=row["center"],age=row["age"])
        for row in run["summary"].to_dict("records"):
            k = CENTERS.index(row["center"])
            args = ("queue",scenario,"edf",row["hour"])
            add(*args,"7",row["power_mw"],alpha[k]*row["processing_rate"]+beta[k],center=row["center"])
            add(*args,"8",row["external_arrivals"],row["accepted"]+row["rejected"],center=row["center"])
            add(*args,"15",row["processing_rate"],parameters["processing_limits"][k],"upper_bound",center=row["center"])
        for hour, f in run["summary"].groupby("hour"):
            add("queue",scenario,"edf",hour,"1",parameters["task_size_gb"]*f.migrated_out.sum()/dt,parameters["bandwidth_gb_h"],"upper_bound")
    for row in capacity["layers"].to_dict("records"):
        args = ("capacity",row["scenario"],row["mode"],row["hour"])
        formula = "9" if row["age"]==0 and row["center"]=="source" else "10" if row["age"]==0 else "11" if row["center"]=="source" else "12"
        add(*args,formula,row["q"],row["pre"]-row["migrated_out"]+row["migrated_in"],center=row["center"],age=row["age"])
        add(*args,"13",row["remaining"],row["q"]-row["processed"],center=row["center"],age=row["age"])
    for keys, f in capacity["hourly"].groupby(["scenario","mode","hour"]):
        scenario,mode,hour = keys
        u, v = f[f.center=="source"].iloc[0], f[f.center=="target"].iloc[0]
        args = ("capacity",scenario,mode,hour)
        rate = u.migrated_out/dt
        volume = u.transfer_volume_gb
        add(*args,"1",parameters["task_size_gb"]*rate,parameters["bandwidth_gb_h"],"upper_bound")
        add(*args,"2",volume,parameters["task_size_gb"]*rate*dt)
        add(*args,"3",u.migration_power_mw,parameters["epsilon_send_recv"][0]*rate)
        add(*args,"4",v.migration_power_mw,parameters["epsilon_send_recv"][1]*rate)
        add(*args,"5",u.transmission_delay_h*parameters["bandwidth_gb_h"],volume)
        add(*args,"6",u.propagation_delay_h,parameters["distance_km"]/(parameters["fiber_speed_factor"]*parameters["light_speed_km_s"]*parameters["seconds_per_hour"]))
        for k,row in enumerate((u,v)):
            add(*args,"7",row.power_mw,alpha[k]*row.processed/dt+beta[k],center=CENTERS[k])
            add(*args,"8",row.external_arrivals,row.external_arrivals+0.,center=CENTERS[k])
            add(*args,"15",row.processed/dt,parameters["processing_limits"][k],"upper_bound",center=CENTERS[k])
        sliced = capacity["layers"]
        sliced = sliced[(sliced.scenario==scenario)&(sliced["mode"]==mode)&(sliced.hour==hour)]
        add(*args,"14",rate,sliced[sliced.center=="source"].migrated_out.sum()/dt)
        for formula in ("16","17","18","19","24"):
            add(*args,formula,u.pair_max_reserve_mw,alpha[0]*rate)
        for formula in ("20","21"):
            add(*args,formula,u.capacity_consumed_mw,alpha[1]*v.migrated_in/dt)
        add(*args,"22",u.capacity_consumed_mw,parameters["generator_reserve_mw"],"upper_bound")
    return pd.DataFrame(rows)


def save_csv(frame, path):
    frame.to_csv(path, index=False, encoding="utf-8-sig", float_format="%.12g")


def run_experiments(parameters, root):
    """统一入口：运算参数由笔记本首代码块传入。"""
    parameters = json.loads(json.dumps(parameters))
    arrivals, caps, inputs = load_inputs(parameters, root)
    parameters["processing_limits"] = caps.tolist()
    parameters["generator_reserve_mw"] = caps[1]*parameters["alpha"][1]*parameters["generator_limit_factor"]
    out = Path(root)/parameters["output_dir"]
    out.mkdir(parents=True, exist_ok=True)
    baseline = simulate(parameters, arrivals)
    overload, trials = select_overload(parameters, arrivals)
    runs = dict(baseline=baseline, overload=overload)
    capacity = run_capacity_experiments(parameters, arrivals, {name:r["scales"] for name,r in runs.items()})
    checks = verify_experiments(parameters, arrivals, inputs, runs, capacity)
    audit = audit_formulas(parameters,runs,capacity)
    checks.loc[len(checks)] = ["全部已使用公式数值审计",bool(audit.violation.max()<=parameters["tolerance"]),str(audit.violation.max()),'calculation']
    targets = checks.query("category == 'experiment'").copy()
    checks = checks.query("category == 'calculation'").copy()
    (out/"parameters.json").write_text(json.dumps({**parameters,"selected_overload_factor":overload["scales"][0]},ensure_ascii=False,indent=2))
    save_csv(inputs,out/"input_conversion.csv")
    save_csv(trials,out/"overload_calibration.csv")
    for name, run in runs.items():
        save_csv(run["summary"],out/f"{name}_hourly.csv")
        save_csv(run["layers"],out/f"{name}_age_layers.csv")
    for name, frame in capacity.items():
        save_csv(frame,out/f"capacity_{name}.csv")
    residuals = pd.concat([r["layers"].assign(experiment="queue") for r in runs.values()] + [capacity["layers"].assign(experiment="capacity")],ignore_index=True)
    save_csv(residuals[["experiment","scenario","hour","center","age","queue_residual","formula13_residual"]],out/"formula_residuals.csv")
    save_csv(checks,out/"acceptance.csv")
    save_csv(targets,out/"experiment_targets.csv")
    save_csv(audit,out/"formula_audit.csv")
    if not checks.passed.all():
        raise AssertionError(checks.loc[~checks.passed].to_string(index=False))
    return dict(parameters=parameters, inputs=inputs, arrivals=arrivals, runs=runs,
                capacity=capacity, calibration=trials, checks=checks, targets=targets, output_dir=out)
