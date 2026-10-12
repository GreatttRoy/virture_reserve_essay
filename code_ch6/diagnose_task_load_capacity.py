"""Aggregate necessary bound for the 2x-task, 3.5x-reserve joint case."""
import json
from pathlib import Path

import pandas as pd

from .common import RESULTS, Progress, sha256, write_csv, write_json
from .experiment_inputs import consortium_inputs
from .scan_inputs import transform_inputs


RUN_ID = "task_load_2p0"


def main():
    progress = Progress(5, "2倍任务量正常状态容量必要条件")
    status_path = RESULTS / f"{RUN_ID}_status.json"
    status = json.loads(status_path.read_text(encoding="utf-8"))
    if (status.get("scenario") != "S3" or status.get("solver_status") != 3
            or status.get("sol_count") != 0):
        raise AssertionError("Expected proven-infeasible joint SCUC")
    task_path = RESULTS / status["task_samples_file"]
    offer_path = RESULTS / status["offer_file"]
    generator_path = RESULTS / "calibrated_generator_candidates.json"
    for path, expected in ((task_path, status["task_samples_sha256"]),
                           (offer_path, status["offer_sha256"])):
        if sha256(path) != expected:
            raise AssertionError(f"Case input changed: {path}")
    if (status.get("calibrated_generators_sha256")
            and sha256(generator_path) != status["calibrated_generators_sha256"]):
        raise AssertionError("Generator candidates changed")
    changes = status["sensitivity_changes"]
    if (float(changes["task_load_factor"]) != 2.
            or float(changes["reserve_demand_factor"]) != 3.5):
        raise AssertionError("Unexpected sensitivity parameters")
    progress.step("核对不可行状态及任务、报价输入SHA256；记录当前机组文件哈希")

    data = transform_inputs(consortium_inputs(task_samples_path=task_path,
                                               offer_path=offer_path),
                            {"reserve_demand_factor": 3.5})
    centers = pd.read_csv(RESULTS / "centers.csv")
    samples = pd.read_csv(task_path)
    wind = pd.read_csv(RESULTS / "wind_box.csv")
    buses = pd.read_csv(RESULTS / "network_buses.csv")
    offers = pd.read_csv(offer_path)
    nominal = samples.loc[samples["sample"] == 0]
    if (len(nominal) != len(centers) * 96
            or nominal.duplicated(["center", "t"]).any()):
        raise AssertionError("Incomplete nominal no-call baseline")
    nominal = nominal.merge(centers[["center", "alpha_MWh_per_task",
                                      "fixed_power_MW"]], on="center",
                            validate="many_to_one")
    nominal["baseline_power_MW"] = (
        nominal["baseline_rate_tasks_per_h"] * nominal["alpha_MWh_per_task"]
        + nominal["fixed_power_MW"])
    dc = nominal.groupby("t").baseline_power_MW.sum()
    wind_mw = wind.groupby("t").forecast_MW.sum()
    offer_cap = offers.groupby("t").capacity_MW.sum()
    if len(dc) != 96 or len(wind_mw) != 96:
        raise AssertionError("Incomplete power or wind coverage")
    progress.step("重建96时段正常状态数据中心负荷与风电出力")

    pmax = sum(g.pmax for g in data["generators"])
    other = float(buses.original_other_load_MW.sum())
    rows = []
    for t in range(96):
        total_reserve = sum(float(data["reserve_up_MW"][region, t])
                            for region in (1, 2, 3))
        virtual_upper = float(offer_cap.get(t, 0.))
        net_load = float(dc[t]) + other - float(wind_mw[t])
        direct_lower = max(0., total_reserve - virtual_upper)
        deficit = net_load + direct_lower - pmax
        rows.append(dict(t=t, nominal_DC_load_MW=float(dc[t]),
                         other_load_MW=other, forecast_wind_MW=float(wind_mw[t]),
                         nominal_net_load_MW=net_load,
                         total_up_reserve_requirement_MW=total_reserve,
                         virtual_offer_upper_MW=virtual_upper,
                         direct_up_reserve_lower_MW=direct_lower,
                         generator_pmax_total_MW=pmax,
                         necessary_capacity_deficit_MW=deficit,
                         violates_aggregate_bound=deficit > 1e-7))
    positive = [r for r in rows if r["violates_aggregate_bound"]]
    if not positive:
        raise AssertionError("No capacity contradiction found")
    worst = max(positive, key=lambda r: r["necessary_capacity_deficit_MW"])
    progress.step(f"逐时比较净负荷+常规备用下界与装机上限：{len(positive)}时段超限")

    csv_path = RESULTS / f"{RUN_ID}_aggregate_capacity_certificate.csv"
    write_csv(csv_path, rows)
    csv_path.write_bytes(csv_path.read_bytes().replace(b"\r\n", b"\n"))
    progress.step(f"最大必要缺口出现在时段{worst['t']}：{worst['necessary_capacity_deficit_MW']:.3f} MW")
    sources = [status_path, task_path, offer_path, generator_path,
               RESULTS / "centers.csv", RESULTS / "wind_box.csv",
               RESULTS / "network_buses.csv", Path(__file__),
               Path(__file__).with_name("joint_model.py"),
               Path(__file__).with_name("unit_commitment.py"),
               Path(__file__).with_name("experiment_inputs.py"),
               Path(__file__).with_name("scan_inputs.py")]
    write_json(RESULTS / f"{RUN_ID}_aggregate_capacity_certificate_manifest.json", dict(
        scope="Current model's fixed no-call baseline (state 0); not a general impossibility theorem for models allowing rescheduling in that state",
        generator_hash_recorded_in_solver_status=bool(status.get("calibrated_generators_sha256")),
        positive_periods=len(positive), worst_period=int(worst["t"]),
        worst_deficit_MW=worst["necessary_capacity_deficit_MW"],
        csv_sha256=sha256(csv_path),
        source_sha256={str(p.relative_to(RESULTS.parents[2])): sha256(p)
                       for p in sources}))
    progress.step("保存96时段容量证书和输入/源码哈希")


if __name__ == "__main__":
    main()
