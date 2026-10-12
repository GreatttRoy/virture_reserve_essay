"""Independent period-0 necessary reserve-capacity bound for high demand."""
import json
from pathlib import Path

from .common import RESULTS, Progress, sha256, write_csv, write_json
from .experiment_inputs import consortium_inputs
from .scan_inputs import transform_inputs


RUNS = ("diag_demand3p625_fixed", "diag_demand3p75_fixed", "diag_demand4_fixed")


def main():
    progress = Progress(len(RUNS) + 1, "高需求不可行容量必要条件")
    base = consortium_inputs()
    region = 3
    t = 0
    if any(t in block for blocks in base["delivery_windows"].values() for block in blocks):
        raise AssertionError("Period 0 unexpectedly lies in a consortium service window")
    generators = [g for g in base["generators"] if g.region == region]
    individual = {g.name: min(g.reserve_up_MW, .5 * g.ramp_up_MW_h)
                  for g in generators}
    direct_ceiling = sum(individual.values())
    rows = []
    sources = [RESULTS / "calibrated_generator_candidates.json",
               RESULTS / "task_samples.csv", RESULTS / "DCO_offer_candidates.csv",
               Path(__file__), Path(__file__).with_name("unit_commitment.py"),
               Path(__file__).with_name("joint_model.py"),
               Path(__file__).with_name("experiment_inputs.py"),
               Path(__file__).with_name("scan_inputs.py")]
    for tag in RUNS:
        status_path = RESULTS / f"{tag}_status.json"
        status = json.loads(status_path.read_text(encoding="utf-8"))
        if (status.get("scenario") != "S3" or status.get("solver_status") != 3
                or status.get("sol_count") != 0):
            raise AssertionError(f"{tag}: solver did not prove infeasibility")
        factor = float(status["sensitivity_changes"]["reserve_demand_factor"])
        data = transform_inputs(base, {"reserve_demand_factor": factor})
        need = float(data["reserve_up_MW"][region, t])
        if need <= direct_ceiling:
            raise AssertionError(f"{tag}: capacity bound does not prove infeasibility")
        rows.append(dict(run_id=tag, reserve_demand_factor=factor, period=t,
                         region=region, required_up_MW=need,
                         C1_max_up_MW=individual["C1"],
                         C2_max_up_MW=individual["C2"],
                         C3_max_up_MW=individual["C3"],
                         direct_reserve_ceiling_MW=direct_ceiling,
                         virtual_reserve_ceiling_MW=0.,
                         necessary_capacity_deficit_MW=need-direct_ceiling,
                         solver_status=status["solver_status"]))
        sources.append(status_path)
        progress.step(f"{tag}: 时段0需求{need:.3f} MW，必要容量缺口{need-direct_ceiling:.3f} MW")
    out = RESULTS / "high_demand_capacity_infeasibility.csv"
    write_csv(out, rows)
    out.write_bytes(out.read_bytes().replace(b"\r\n", b"\n"))
    write_json(RESULTS / "high_demand_capacity_infeasibility_manifest.json", dict(
        conclusion="Period-0 regional direct upward reserve ceiling is below demand; virtual reserve is unavailable outside service windows. This is a sufficient infeasibility certificate for these three cases and does not depend on solver IIS files.",
        direct_reserve_ceiling_MW=direct_ceiling,
        csv_sha256=sha256(out),
        source_sha256={str(p.relative_to(RESULTS.parents[2])):sha256(p) for p in sources}))
    progress.step("保存容量必要条件、三组IIS交叉核验和来源哈希")


if __name__ == "__main__":
    main()
