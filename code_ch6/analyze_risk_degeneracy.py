"""Compare zero and relaxed risk-limit clearings without overstating degeneracy."""
import json

import numpy as np
import pandas as pd

from .common import RESULTS, sha256, write_csv, write_json


CASES = ("diag_demand3p5_fixed", "risk_0p02")


def metrics(stem):
    status_path = RESULTS / f"{stem}_status.json"
    status = json.loads(status_path.read_text(encoding="utf-8"))
    if not status.get("exports_complete") or status.get("SCED_status") != 2:
        raise ValueError(f"{stem} has no optimal fixed-integer SCED export")
    losses_path = RESULTS / f"{stem}_deadline_losses.csv"
    reserve_path = RESULTS / f"{stem}_reserve.csv"
    members_path = RESULTS / f"{stem}_member_economics.csv"
    losses = pd.read_csv(losses_path).groupby("sample")["loss_tasks"].sum()
    empirical = np.sort(losses.loc[losses.index != 0].to_numpy(dtype=float))
    if len(empirical) != 20 or 0 not in losses.index:
        raise ValueError(f"{stem} must have one nominal and 20 empirical samples")
    reserve = pd.read_csv(reserve_path)
    members = pd.read_csv(members_path)
    return dict(
        run_id=stem,
        SCUC_status=int(status["solver_status"]),
        SCUC_gap=float(status["gap"]),
        SCED_objective_CNY=float(status["SCED_objective_CNY"]),
        reserve_MWh=float(reserve.quantity_MW.sum() * .25),
        nominal_loss_tasks=float(losses.loc[0]),
        empirical_mean_loss_tasks=float(empirical.mean()),
        empirical_CVaR90_loss_tasks=float(empirical[-2:].mean()),
        empirical_nonzero_samples=int(np.count_nonzero(empirical > 1e-5)),
        DCO_income_CNY=float(members.DCO_income.sum()),
        GO_income_CNY=float(members.GO_income.sum()),
        status_sha256=sha256(status_path),
        losses_sha256=sha256(losses_path),
        reserve_sha256=sha256(reserve_path),
        members_sha256=sha256(members_path),
    )


def main():
    rows = [metrics(stem) for stem in CASES]
    base, relaxed = rows
    if abs(base["SCED_objective_CNY"] - relaxed["SCED_objective_CNY"]) > 1e-4:
        raise AssertionError("Procurement objectives differ; revisit interpretation")
    if abs(base["reserve_MWh"] - relaxed["reserve_MWh"]) > 1e-6:
        raise AssertionError("Reserve quantities differ; revisit interpretation")
    if abs(base["empirical_CVaR90_loss_tasks"]) > 1e-5:
        raise AssertionError("Zero-risk baseline has nonzero empirical CVaR")
    if relaxed["empirical_CVaR90_loss_tasks"] > 292800.001:
        raise AssertionError("Relaxed result exceeds disclosed risk limit")
    write_csv(RESULTS / "risk_0p02_vs_zero_diagnostic.csv", rows)
    write_json(RESULTS / "risk_0p02_vs_zero_diagnostic.json", dict(
        status="PASS", comparison="fixed-integer SCED exports; relaxed SCUC is time-limited feasible",
        equal_objective_tolerance_CNY=1e-4,
        same_reserve_tolerance_MWh=1e-6,
        conclusion="Same procurement objective and reserve energy, but distinct empirical deadline losses; relaxed-case risk outcome is not unique evidence of a market cost effect.",
        cases=rows,
    ))
    for row in rows:
        print(f"{row['run_id']}: objective={row['SCED_objective_CNY']:.2f} CNY, "
              f"reserve={row['reserve_MWh']:.2f} MWh, "
              f"empirical CVaR90={row['empirical_CVaR90_loss_tasks']:.2f} tasks, "
              f"SCUC gap={row['SCUC_gap']:.4%}", flush=True)


if __name__ == "__main__":
    main()
