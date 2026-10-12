"""Prove the current joint model's deadline-63 no-call ramp contradiction."""
import json
from pathlib import Path

import pandas as pd

from .common import RESULTS, Progress, sha256, write_json


def main():
    progress = Progress(5, "截止63时段联合模型爬坡必要条件")
    status_path = RESULTS / "deadline_63_status.json"
    diagnostic_path = RESULTS / "deadline63_network_d1_diagnostic.json"
    status = json.loads(status_path.read_text(encoding="utf-8"))
    diagnostic = json.loads(diagnostic_path.read_text(encoding="utf-8"))
    if (status.get("scenario") != "S3" or status.get("solver_status") != 3
            or status.get("sol_count") != 0
            or status.get("sensitivity_changes", {}).get("deadline_period") != 63):
        raise AssertionError("Expected proven-infeasible deadline-63 joint case")
    task_path = RESULTS / status["task_samples_file"]
    generator_path = RESULTS / "calibrated_generator_candidates.json"
    if (sha256(task_path) != status["task_samples_sha256"]
            or sha256(task_path) != diagnostic["task_samples_sha256"]
            or sha256(generator_path) != diagnostic["calibrated_generators_sha256"]):
        raise AssertionError("Task or generator provenance differs from saved runs")
    progress.step("核对联合求解与独立基线诊断共用任务、机组输入")

    centers = pd.read_csv(RESULTS / "centers.csv")
    tasks = pd.read_csv(task_path)
    wind = pd.read_csv(RESULTS / "wind_box.csv")
    other = pd.read_csv(RESULTS / "network_buses.csv")
    gens = json.loads(generator_path.read_text(encoding="utf-8"))
    nom = tasks[(tasks["sample"] == 0) & tasks["t"].isin((63, 64))]
    if len(nom) != 2 * len(centers) or nom.duplicated(["center", "t"]).any():
        raise AssertionError("Incomplete nominal fixed baseline at 63→64")
    nom = nom.merge(centers[["center", "alpha_MWh_per_task", "fixed_power_MW"]],
                    on="center", validate="many_to_one")
    nom["power_MW"] = (nom["baseline_rate_tasks_per_h"]
                       * nom["alpha_MWh_per_task"] + nom["fixed_power_MW"])
    fixed_other = float(other.original_other_load_MW.sum())
    wind_t = wind.groupby("t").forecast_MW.sum()
    net = {t: float(nom[nom["t"] == t].power_MW.sum()) + fixed_other
           - float(wind_t[t]) for t in (63, 64)}
    required_drop = net[63] - net[64]
    progress.step(f"重建正常状态净负荷：63→64需降发电{required_drop:.3f} MW")

    dt_h = .25
    per_unit = {g["name"]: max(g["ramp_down_MW_h"] * dt_h, g["pmin"])
                for g in gens}
    upper = sum(per_unit.values())
    if required_drop <= upper + 1e-7:
        raise AssertionError("Transition bound does not prove infeasibility")
    if (abs(required_drop - diagnostic["required_generation_drop_MW"]) > 1e-8
            or abs(upper - diagnostic["generous_downward_transition_bound_MW"]) > 1e-8):
        raise AssertionError("Independent reconstruction differs from saved diagnostic")
    progress.step(f"逐机组取15分钟降坡或停机最小出力的宽松上界：{upper:.3f} MW")

    sources = [status_path, diagnostic_path, task_path, generator_path,
               RESULTS / "centers.csv", RESULTS / "wind_box.csv",
               RESULTS / "network_buses.csv", Path(__file__),
               Path(__file__).with_name("joint_model.py"),
               Path(__file__).with_name("unit_commitment.py")]
    write_json(RESULTS / "deadline_63_joint_ramp_certificate.json", dict(
        status="PASS", model_scope="Current joint model fixes the no-call state 0 to the sampled no-migration baseline; calling-state task migration cannot change this necessary bound",
        period_before=63, period_after=64,
        normal_state_net_load_before_MW=net[63],
        normal_state_net_load_after_MW=net[64],
        required_generation_drop_MW=required_drop,
        per_generator_generous_drop_bound_MW=per_unit,
        aggregate_generous_drop_bound_MW=upper,
        necessary_transition_deficit_MW=required_drop-upper,
        source_sha256={str(p.relative_to(RESULTS.parents[2])):sha256(p)
                       for p in sources}))
    progress.step("保存联合模型状态0的独立爬坡矛盾与来源哈希")
    progress.step("说明：此证明不外推至允许正常状态重新排程的其他模型")


if __name__ == "__main__":
    main()
