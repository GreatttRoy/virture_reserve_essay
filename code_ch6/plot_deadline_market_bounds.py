"""CSV-driven deadline market evidence with explicit SCUC optimality bounds."""
import json
import re

import matplotlib.pyplot as plt
import pandas as pd

from .common import FIGURES, LOGS, RESULTS, Progress, sha256, write_csv


CASES = ((63, "deadline_63", "PROVEN_INFEASIBLE"),
         (71, "deadline_71", "PROVEN_RELAXATION_INFEASIBLE"),
         (79, "deadline_79", "UNRESOLVED"),
         (87, "deadline_87_fixedstart", "BOUNDED_MARKET"),
         (95, "deadline_95", "VERIFIED_MARKET"))


def bound_from_log(path, status):
    matches = re.findall(r"Best objective ([0-9.e+-]+), best bound ([0-9.e+-]+), gap", path.read_text())
    if not matches:
        raise AssertionError(f"Missing final Gurobi optimality bound: {path}")
    objective, lower = map(float, matches[-1])
    objective *= 10000.
    lower *= 10000.
    if (abs(objective - status["SCED_objective_CNY"]) > 1e-5
            or abs(lower - objective * (1. - status["gap"])) > 1e-5):
        raise AssertionError("Solver log, SCED objective and stored MIP gap disagree")
    return lower


def main():
    progress = Progress(len(CASES) + 2, "截止时间市场界与中标图")
    rows, sources = [], []
    for deadline, tag, expected in CASES:
        status_path = RESULTS / f"{tag}_status.json"
        status = json.loads(status_path.read_text(encoding="utf-8"))
        if (status.get("sensitivity_changes", {}).get("deadline_period") != deadline
                or status.get("sensitivity_changes", {}).get("reserve_demand_factor") != 3.5):
            raise AssertionError(f"Unexpected deadline or reserve demand: {tag}")
        sources.append(status_path)
        state = expected
        row = dict(deadline_period=deadline, run_id=tag, state=state,
                   SCUC_gap=status.get("gap"), lower_bound_CNY=None,
                   feasible_objective_CNY=None, total_virtual_reserve_MWh=None,
                   reserve_is_optimal=False)
        if state == "PROVEN_INFEASIBLE":
            if status.get("solver_status") != 3 or status.get("sol_count") != 0:
                raise AssertionError(f"Infeasibility not proved: {tag}")
            cert = RESULTS / "deadline_63_joint_ramp_certificate.json"
            if json.loads(cert.read_text())["status"] != "PASS":
                raise AssertionError("Deadline-63 independent certificate absent")
            sources.append(cert)
        elif state == "PROVEN_RELAXATION_INFEASIBLE":
            if status.get("solver_status") != 9 or status.get("sol_count") != 0:
                raise AssertionError(f"Full-model time-limit record changed: {tag}")
            cert = RESULTS / "deadline_71_relaxation_certificate.json"
            details = json.loads(cert.read_text())
            if (details.get("status") != "PASS" or
                    details.get("conclusion") != "JOINT_INFEASIBLE_BY_NOMINAL_UC_RELAXATION" or
                    not all((RESULTS.parents[2] / rel).is_file() and
                            sha256(RESULTS.parents[2] / rel) == digest
                            for rel, digest in details.get("source_sha256", {}).items())):
                raise AssertionError("Deadline-71 relaxation certificate absent")
            sources.append(cert)
        elif state == "UNRESOLVED":
            if status.get("solver_status") != 9 or status.get("sol_count") != 0:
                raise AssertionError(f"Unresolved state changed: {tag}")
        else:
            if (status.get("SCED_status") != 2 or not status.get("exports_complete")
                    or (state == "VERIFIED_MARKET" and
                        (status.get("solver_status") != 2 or status.get("gap", 1.) > .001))
                    or (state == "BOUNDED_MARKET" and
                        (status.get("solver_status") != 9 or status.get("gap", 0.) <= .001))):
                raise AssertionError(f"Market bound classification changed: {tag}")
            audit = RESULTS / f"{tag}_independent_audit.json"
            robust = RESULTS / f"{tag}_robust_box_audit.json"
            if any(json.loads(p.read_text())["status"] != "PASS" for p in (audit, robust)):
                raise AssertionError(f"Independent audit not PASS: {tag}")
            log = LOGS / f"{tag}.log"
            reserve = RESULTS / f"{tag}_reserve.csv"
            row.update(lower_bound_CNY=bound_from_log(log, status),
                       feasible_objective_CNY=status["SCED_objective_CNY"],
                       total_virtual_reserve_MWh=float(pd.read_csv(reserve).quantity_MW.sum() * .25),
                       reserve_is_optimal=state == "VERIFIED_MARKET")
            sources.extend((audit, robust, log, reserve))
        rows.append(row)
        progress.step(f"截止{deadline}：{state}" +
                      (f"，已导出备用{row['total_virtual_reserve_MWh']:.2f} MWh"
                       if row["total_virtual_reserve_MWh"] is not None else ""))
    csv_path = RESULTS / "deadline_market_bounds_metrics.csv"
    write_csv(csv_path, rows)
    csv_path.write_bytes(csv_path.read_bytes().replace(b"\r\n", b"\n"))
    by_deadline = {row["deadline_period"]: row for row in rows}
    strict_difference = (by_deadline[87]["lower_bound_CNY"]
                         - by_deadline[95]["feasible_objective_CNY"])
    if strict_difference <= 0:
        raise AssertionError("Deadline 87 vs 95 objective intervals overlap")
    pairwise_path = RESULTS / "deadline_87_95_strict_cost_difference.csv"
    write_csv(pairwise_path, [dict(deadline_87_lower_bound_CNY=by_deadline[87]["lower_bound_CNY"],
                                   deadline_95_feasible_objective_CNY=by_deadline[95]["feasible_objective_CNY"],
                                   strict_difference_lower_bound_CNY=strict_difference,
                                   interpretation="Same-model procurement objective; not measured social resource cost")])
    pairwise_path.write_bytes(pairwise_path.read_bytes().replace(b"\r\n", b"\n"))
    progress.step("保存五档状态、目标上下界和可行解中标量")

    plt.rcParams["font.sans-serif"] = ["Arial Unicode MS", "PingFang SC", "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.5))
    colors = {87: "#d98731", 95: "#19647e"}
    for row in rows:
        t = row["deadline_period"]
        if row["lower_bound_CNY"] is not None:
            lo = row["lower_bound_CNY"] / 1e6
            hi = row["feasible_objective_CNY"] / 1e6
            axes[0].plot([t, t], [lo, hi], color=colors[t], lw=8,
                         solid_capstyle="round")
            axes[0].scatter([t, t], [lo, hi], color=colors[t], s=45, zorder=3)
            axes[0].annotate(f"[{lo:.3f}, {hi:.3f}]", (t, hi),
                             xytext=(0, 8), textcoords="offset points",
                             ha="center", fontsize=8)
            marker = "o" if t == 95 else "s"
            axes[1].scatter(t, row["total_virtual_reserve_MWh"],
                            marker=marker, color=colors[t], s=95, zorder=3)
            axes[1].annotate(f"{row['total_virtual_reserve_MWh']:.0f}",
                             (t, row["total_virtual_reserve_MWh"]),
                             xytext=(0, 9), textcoords="offset points",
                             ha="center", fontsize=9)
    for ax in axes:
        for t, label in ((63, "不可行"), (71, "松弛证明\n不可行"), (79, "未解")):
            ax.axvspan(t-1.4, t+1.4, color="#f0f1f2", alpha=.85)
            ax.text(t, .94, label, transform=ax.get_xaxis_transform(),
                    ha="center", va="top", fontsize=8, color="#5b6871")
        ax.set(xlim=(60.5, 97.5), xticks=[63, 71, 79, 87, 95],
               xlabel="任务截止时段")
        ax.grid(axis="y", color="#dce3e8", lw=.8)
        ax.set_axisbelow(True)
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set(ylim=(3.925, 4.015), ylabel="采购目标区间 / 百万元",
                title="缩短截止时间，采购目标的界如何变化？")
    axes[1].set(ylim=(-5, 55), ylabel="已导出联合体备用 / MWh",
                title="当前可行解中，虚拟备用是否中标？")
    fig.text(.5, .015, "87档为0.688%间隙的可行解：零中标不代表全局最优；95档达到0.1%阈值。区间端点来自求解界。",
             ha="center", fontsize=9, color="#536271")
    fig.tight_layout(rect=[0, .06, 1, 1])
    png = FIGURES / "deadline_market_bounds.png"
    pdf = FIGURES / "deadline_market_bounds.pdf"
    fig.savefig(png, dpi=180, bbox_inches="tight")
    fig.savefig(pdf, bbox_inches="tight")
    plt.close(fig)
    manifest = FIGURES / "deadline_market_bounds_manifest.csv"
    write_csv(manifest, [dict(file=str(p.relative_to(RESULTS.parent.parent)), sha256=sha256(p))
                         for p in [*sources, csv_path, pairwise_path, png, pdf]])
    manifest.write_bytes(manifest.read_bytes().replace(b"\r\n", b"\n"))
    progress.step("保存PNG、PDF及逐文件来源哈希")


if __name__ == "__main__":
    main()
