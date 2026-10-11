"""Compare zero and relaxed risk-limit clearings without overstating degeneracy."""
import json
import re

import numpy as np
import pandas as pd

from .common import LOGS, RESULTS, sha256, write_csv, write_json
from .scaling import Scales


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
    best_bound = float(status["objective_CNY"])
    log_hash = None
    if float(status.get("gap", 0)) > 1e-10:
        log_path = LOGS / f"{stem}.log"
        matches = re.findall(r"Best objective ([0-9.eE+-]+), best bound ([0-9.eE+-]+), gap ([0-9.]+)%",
                             log_path.read_text(encoding="utf-8"))
        if not matches:
            raise ValueError(f"{stem}: no final Gurobi incumbent/bound line")
        incumbent_normalized, bound_normalized, _ = map(float, matches[-1])
        scale = Scales().money_CNY
        if abs(incumbent_normalized * scale - status["objective_CNY"]) > 1e-3:
            raise AssertionError(f"{stem}: status and solver log objective differ")
        best_bound = bound_normalized * scale
        log_hash = sha256(log_path)
    return dict(
        run_id=stem,
        SCUC_status=int(status["solver_status"]),
        SCUC_gap=float(status["gap"]),
        SCED_objective_CNY=float(status["SCED_objective_CNY"]),
        SCUC_best_bound_CNY=best_bound,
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
        solver_log_sha256=log_hash,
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
    max_unproved_saving = base["SCED_objective_CNY"] - relaxed["SCUC_best_bound_CNY"]
    if max_unproved_saving < -1e-4:
        raise AssertionError("Relaxed lower bound exceeds the baseline optimum")
    write_csv(RESULTS / "risk_0p02_vs_zero_diagnostic.csv", rows)
    write_json(RESULTS / "risk_0p02_vs_zero_diagnostic.json", dict(
        status="PASS", comparison="fixed-integer SCED exports; relaxed SCUC is time-limited feasible",
        equal_objective_tolerance_CNY=1e-4,
        same_reserve_tolerance_MWh=1e-6,
        relaxed_optimum_interval_CNY=[relaxed["SCUC_best_bound_CNY"], relaxed["SCED_objective_CNY"]],
        maximum_unproved_procurement_saving_CNY=max_unproved_saving,
        conclusion="The exported dispatches have equal procurement objective and reserve energy but distinct empirical deadline losses. The relaxed SCUC gap still permits a lower optimum, so neither zero savings nor a unique risk response is proved.",
        cases=rows,
    ))
    for row in rows:
        print(f"{row['run_id']}: objective={row['SCED_objective_CNY']:.2f} CNY, "
              f"reserve={row['reserve_MWh']:.2f} MWh, "
              f"empirical CVaR90={row['empirical_CVaR90_loss_tasks']:.2f} tasks, "
              f"SCUC bound={row['SCUC_best_bound_CNY']:.2f} CNY, "
              f"gap={row['SCUC_gap']:.4%}", flush=True)


if __name__ == "__main__":
    main()
