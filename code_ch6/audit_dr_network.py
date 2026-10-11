"""Independently check fixed DR trajectories and their S0/S1 network provenance."""
import json

import numpy as np
import pandas as pd

from .common import RESULTS, Progress, sha256, write_json


def main():
    progress = Progress(4, "S0/S1固定DR轨迹独立复核")
    statuses = {}
    for stem, count in (("baseline_calibration", 7), ("DR_network", 9)):
        status = json.loads((RESULTS / f"{stem}_status.json").read_text(encoding="utf-8"))
        if status.get("gurobi_status") != 2 or status.get("task_samples") != 21:
            raise AssertionError(f"{stem}: no optimal 21-sample network result")
        sources = status.get("input_sha256", {})
        if len(sources) != count or any(sha256(RESULTS / name) != digest for name, digest in sources.items()):
            raise AssertionError(f"{stem}: current input hashes differ from solved case")
        statuses[stem] = status
    progress.step("S0与固定DR网络校核的输入哈希及最优状态一致")

    centers = pd.read_csv(RESULTS / "centers.csv")
    samples = pd.read_csv(RESULTS / "task_samples.csv")
    trajectory = pd.read_csv(RESULTS / "DR_pool_trajectory.csv")
    metrics = pd.read_csv(RESULTS / "DR_pool_metrics.csv").set_index("consortium")
    settings = json.loads((RESULTS / "DR_pool_settings.json").read_text(encoding="utf-8"))
    if len(trajectory) != 12 * 96 * 21 or trajectory.duplicated(["center", "t", "sample"]).any():
        raise AssertionError("DR trajectory has missing or duplicated center-period-sample rows")
    data = trajectory.merge(samples[["center", "t", "sample", "batch_tasks", "baseline_rate_tasks_per_h"]],
                            on=["center", "t", "sample"], validate="one_to_one")
    data = data.merge(centers[["center", "consortium", "alpha_MWh_per_task", "fixed_power_MW",
                               "max_rate_tasks_per_h"]], on="center", validate="many_to_one",
                      suffixes=("", "_input"))
    if len(data) != len(trajectory) or not (data.consortium == data.consortium_input).all():
        raise AssertionError("DR center membership or sample mapping changed")
    data["base_MW"] = data.baseline_rate_tasks_per_h * data.alpha_MWh_per_task + data.fixed_power_MW
    data["service_tasks_h"] = (data.power_MW - data.fixed_power_MW) / data.alpha_MWh_per_task
    power_error = float((data.DR_down_MW - data.DR_up_MW - data.base_MW + data.power_MW).abs().max())
    upper_violation = float(np.maximum(data.service_tasks_h - data.max_rate_tasks_per_h, 0).max())
    lower_violation = float(np.maximum(-data.service_tasks_h, 0).max())
    completed = data.groupby(["center", "sample"])["service_tasks_h"].sum() * .25
    batches = data.groupby(["center", "sample"])["batch_tasks"].first()
    completion_error = float((completed - batches).abs().max())
    simultaneous = int(((data.DR_down_MW > 1e-7) & (data.DR_up_MW > 1e-7)).sum())
    if power_error > 1e-7 or upper_violation > 1e-7 or lower_violation > 1e-7 or completion_error > 1e-5 or simultaneous:
        raise AssertionError("DR task or power trajectory failed independent checks")
    progress.step("24,192条轨迹逐项满足任务守恒、处理上限和调节方向")

    pool = data.groupby(["consortium", "t", "sample"])[["DR_down_MW", "DR_up_MW"]].sum()
    cap = pool.join(metrics[["pool_cap_MW"]], on="consortium")
    cap_violation = float(np.maximum(cap[["DR_down_MW", "DR_up_MW"]].max(axis=1) - cap.pool_cap_MW, 0).max())
    paid = data[(data["sample"] == 0) & data.t.isin(settings["DR_paid_periods"])]
    income = paid.groupby("consortium").DR_down_MW.sum() * .25 * settings["DR_down_price_CNY_MWh"]
    income_error = float((income - metrics.income_nominal_CNY).abs().max())
    nominal = data[data["sample"] == 0]
    net_energy = float(abs((nominal.DR_down_MW - nominal.DR_up_MW).sum() * .25))
    if cap_violation > 1e-7 or income_error > 1e-6 or net_energy > 1e-6:
        raise AssertionError("DR pool capacity, revenue or nominal rebound failed")
    progress.step("资源池容量、名义补偿收入与等量回补一致")

    write_json(RESULTS / "S0_S1_DR_independent_audit.json", dict(
        status="PASS", scope="Independent CSV-level DR task, payment and input-hash checks; "
                             "network/robust constraints are supported by solver status, not independently rebuilt here",
        trajectory_rows=len(data), network_input_hashes_S0=7, network_input_hashes_DR=9,
        max_power_identity_error_MW=power_error, max_service_upper_violation_tasks_h=upper_violation,
        max_service_lower_violation_tasks_h=lower_violation,
        max_task_completion_error_tasks=completion_error,
        simultaneous_up_down_rows=simultaneous, max_pool_cap_violation_MW=cap_violation,
        max_nominal_income_error_CNY=income_error, nominal_net_adjustment_MWh=net_energy,
        network_objective_S0_CNY=statuses["baseline_calibration"]["objective_CNY"],
        network_objective_fixed_DR_CNY=statuses["DR_network"]["objective_CNY"],
        input_sha256={name:sha256(RESULTS / name) for name in
                      ("centers.csv", "task_samples.csv", "DR_pool_trajectory.csv",
                       "DR_pool_metrics.csv", "DR_pool_settings.json")},
    ))
    progress.step("保存独立复核记录及来源哈希")


if __name__ == "__main__":
    main()
