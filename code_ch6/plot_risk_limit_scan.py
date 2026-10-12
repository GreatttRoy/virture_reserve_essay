"""Audit and plot the five absolute CVaR budgets with explicit SCUC bounds."""
import json

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .analyze_risk_degeneracy import metrics
from .common import FIGURES, RESULTS, Progress, sha256, write_csv


CASES = ((0., "diag_demand3p5_fixed"), (.0025, "risk_0p0025"),
         (.005, "risk_0p005"), (.01, "risk_0p01"), (.02, "risk_0p02"))


def main():
    progress = Progress(len(CASES) + 2, "五档CVaR市场敏感性核对图")
    case_path = RESULTS / "risk_limit_cases.csv"
    cases = pd.read_csv(case_path)
    rows, sources = [], [case_path, RESULTS / "risk_limit_cases_provenance.json"]
    base_obj = None
    for fraction, run_id in CASES:
        limit_rows = cases[np.isclose(cases.limit_fraction_of_nominal_batch, fraction)]
        if len(limit_rows) != 3:
            raise ValueError(f"{fraction}: expected three pool shares")
        limit = float(limit_rows.global_CVaR_limit_tasks.iloc[0])
        if not np.allclose(limit_rows.global_CVaR_limit_tasks, limit):
            raise ValueError(f"{fraction}: inconsistent global limit")
        d = metrics(run_id)
        bound_run_id = "risk_0p005_focus2_d3p5" if fraction == .005 else run_id
        bound_metrics = metrics(bound_run_id) if bound_run_id != run_id else d
        if bound_run_id != run_id:
            bound_status = json.loads((RESULTS / f"{bound_run_id}_status.json").read_text(encoding="utf-8"))
            row_audit = json.loads((RESULTS / f"{bound_run_id}_solver_solution_audit.json").read_text(encoding="utf-8"))
            if (bound_status.get("input_case_id") != run_id
                    or bound_status.get("sensitivity_changes") != {"risk_limit_fraction": fraction,
                                                                     "reserve_demand_factor": 3.5}
                    or abs(bound_metrics["SCED_objective_CNY"] - d["SCED_objective_CNY"]) > 1e-4
                    or abs(bound_metrics["reserve_MWh"] - d["reserve_MWh"]) > 1e-6
                    or row_audit.get("run_id") != bound_run_id
                    or row_audit.get("max_integer_choice_difference") != 0
                    or any(solution["max_row_violation_normalized"] > 1e-6
                           or solution["max_bound_violation_normalized"] > 1e-6
                           or solution["max_integer_violation"] > 1e-6
                           for solution in row_audit.get("solutions", []))
                    or len(row_audit.get("solutions", [])) != 2):
                raise ValueError("Refined CVaR bound has incompatible case or export")
            from .common import LOGS
            sources.extend([RESULTS / f"{bound_run_id}_status.json",
                            RESULTS / f"{bound_run_id}_solver_solution_audit.json",
                            LOGS / f"{bound_run_id}.log"])
        status_path = RESULTS / f"{run_id}_status.json"
        audit_path = RESULTS / f"{run_id}_independent_audit.json"
        audit = json.loads(audit_path.read_text(encoding="utf-8"))
        if audit.get("status") != "PASS":
            raise ValueError(f"{run_id}: independent audit is not PASS")
        status = json.loads(status_path.read_text(encoding="utf-8"))
        if status.get("SCED_status") != 2 or not status.get("exports_complete"):
            raise ValueError(f"{run_id}: no optimal fixed-integer SCED export")
        if fraction:
            offer_status_path = RESULTS / f"{run_id}_offer_generation_status.json"
            offer_status = json.loads(offer_status_path.read_text(encoding="utf-8"))
            offer_path = RESULTS / f"{run_id}_DCO_offer_candidates.csv"
            if (offer_status.get("status") != "COMPLETE"
                    or not np.isclose(offer_status.get("risk_limit_fraction", -1), fraction)
                    or offer_status.get("attempts") != 288 or offer_status.get("offers") != 284
                    or offer_status.get("offer_sha256") != sha256(offer_path)):
                raise ValueError(f"{run_id}: offer provenance or count mismatch")
            sources.extend([offer_status_path, offer_path])
        if d["empirical_CVaR90_loss_tasks"] > limit + 1e-4:
            raise ValueError(f"{run_id}: exported sample CVaR exceeds limit")
        if base_obj is None:
            base_obj = d["SCED_objective_CNY"]
        rows.append(dict(
            fraction=fraction, risk_limit_tasks=limit, run_id=run_id,
            bound_run_id=bound_run_id,
            SCUC_status=bound_metrics["SCUC_status"], SCUC_gap=bound_metrics["SCUC_gap"],
            SCUC_best_bound_CNY=bound_metrics["SCUC_best_bound_CNY"],
            SCED_objective_CNY=d["SCED_objective_CNY"],
            exported_saving_vs_zero_CNY=base_obj - d["SCED_objective_CNY"],
            maximum_unproved_saving_vs_zero_CNY=max(0., base_obj - bound_metrics["SCUC_best_bound_CNY"]),
            reserve_MWh=d["reserve_MWh"],
            empirical_CVaR90_loss_tasks=d["empirical_CVaR90_loss_tasks"],
            empirical_mean_loss_tasks=d["empirical_mean_loss_tasks"],
            DCO_income_CNY=d["DCO_income_CNY"], GO_income_CNY=d["GO_income_CNY"],
            status_sha256=d["status_sha256"], audit_sha256=sha256(audit_path),
            bound_status_sha256=bound_metrics["status_sha256"],
            losses_sha256=d["losses_sha256"], solver_log_sha256=d["solver_log_sha256"],
            scope="EXPORTED_SCED_AND_SCUC_BOUND_NOT_UNIQUE_RISK_RESPONSE",
        ))
        sources.extend([status_path, audit_path, RESULTS / f"{run_id}_deadline_losses.csv",
                        RESULTS / f"{run_id}_reserve.csv",
                        RESULTS / f"{run_id}_member_economics.csv"])
        if d["solver_log_sha256"]:
            from .common import LOGS
            sources.append(LOGS / f"{run_id}.log")
        progress.step(f'{fraction:.2%}：CVaR={d["empirical_CVaR90_loss_tasks"]:.0f}/{limit:.0f}，'
                      f'gap={bound_metrics["SCUC_gap"]:.4%}')
    path = RESULTS / "risk_five_case_market_metrics.csv"
    write_csv(path, rows)
    path.write_bytes(path.read_bytes().replace(b"\r\n", b"\n"))
    progress.step("保存五档市场指标、下界及审计哈希")

    plt.rcParams["font.sans-serif"] = ["Arial Unicode MS", "PingFang SC", "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False
    fig, axes = plt.subplots(1, 2, figsize=(11.2, 4.6))
    xs = np.arange(len(rows))
    labels = ["0", "0.25%", "0.5%", "1%", "2%"]
    limit_thousands = np.array([r["risk_limit_tasks"] for r in rows]) / 1000
    actual_thousands = np.array([r["empirical_CVaR90_loss_tasks"] for r in rows]) / 1000
    axes[0].plot(xs, limit_thousands, color="#718596", lw=1.8, ls="--", marker="s",
                 label="容许上限")
    axes[0].scatter(xs, actual_thousands, color="#19647e", s=65, zorder=3,
                    label="导出调度的样本CVaR")
    axes[0].set(xticks=xs, xticklabels=labels, ylim=(-12, 330),
                xlabel="CVaR容许上限 / 名义任务量", ylabel="样本CVaR / 千任务",
                title="导出调度的风险是否触及限额？")
    axes[0].legend(frameon=False, loc="upper left", fontsize=9)
    max_saving = [r["maximum_unproved_saving_vs_zero_CNY"] for r in rows]
    observed = [r["exported_saving_vs_zero_CNY"] for r in rows]
    for x, lo, hi in zip(xs, observed, max_saving):
        axes[1].plot([x, x], [lo, hi], color="#b3c1cb", lw=8, solid_capstyle="round")
    axes[1].scatter(xs, observed, color="#19647e", s=65, zorder=3, label="已导出调度的节约")
    axes[1].scatter(xs, max_saving, color="#d98731", marker="v", s=65, zorder=3,
                    label="仍未排除的最大节约")
    axes[1].set(xticks=xs, xticklabels=labels, ylim=(-400, 6500),
                xlabel="CVaR容许上限 / 名义任务量", ylabel="相对零限额的采购成本节约 / 元",
                title="相同可行成本，最优成本是否也相同？")
    axes[1].legend(frameon=False, loc="upper left", fontsize=9)
    for ax in axes:
        ax.grid(axis="y", color="#dce3e8", lw=.8)
        ax.set_axisbelow(True)
        ax.spines[["top", "right"]].set_visible(False)
    fig.text(.5, .025, "0.25%档在0.1%间隙内结束；0.5%、1%、2%档限时有界。相同导出成本不证明最优成本或风险轨迹唯一。",
             ha="center", fontsize=9, color="#536271")
    fig.tight_layout(rect=[0, .07, 1, 1])
    FIGURES.mkdir(parents=True, exist_ok=True)
    png = FIGURES / "risk_five_case_market.png"
    pdf = FIGURES / "risk_five_case_market.pdf"
    fig.savefig(png, dpi=180, bbox_inches="tight")
    fig.savefig(pdf, bbox_inches="tight")
    plt.close(fig)
    manifest = FIGURES / "risk_five_case_market_manifest.csv"
    write_csv(manifest, [dict(file=str(src.relative_to(RESULTS.parent.parent)), sha256=sha256(src))
                         for src in [*sources, path, png, pdf]])
    manifest.write_bytes(manifest.read_bytes().replace(b"\r\n", b"\n"))
    progress.step("保存PNG、PDF及CSV来源哈希")


if __name__ == "__main__":
    main()
