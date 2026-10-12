"""Show audited task-load market points and unresolved/infeasible boundaries."""
import json

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .common import FIGURES, RESULTS, Progress, sha256, write_csv


CASES = ((.5, "task_load_0p5_fixedstart"), (1., "diag_demand3p5_fixed"),
         (1.5, "task_load_1p5"), (2., "task_load_2p0"))


def main():
    progress = Progress(len(CASES) + 2, "任务负载市场点与边界状态图")
    rows, sources = [], []
    for factor, run_id in CASES:
        status_path = RESULTS / f"{run_id}_status.json"
        status = json.loads(status_path.read_text(encoding="utf-8"))
        changes = status.get("sensitivity_changes", {})
        actual_factor = changes.get("task_load_factor", 1.)
        if (not np.isclose(actual_factor, factor)
                or not np.isclose(changes.get("reserve_demand_factor", 3.5), 3.5)):
            raise ValueError(f"{run_id}: task load or reserve demand changed")
        sources.append(status_path)
        if status.get("solver_status") == 3 and status.get("sol_count") == 0:
            state = "PROVEN_INFEASIBLE"
        elif status.get("solver_status") == 9 and status.get("sol_count") == 0:
            state = "TIME_LIMIT_NO_INCUMBENT"
        elif (status.get("exports_complete") and status.get("SCED_status") == 2
              and status.get("solver_status") == 2 and status.get("gap", 1.) <= .001 + 1e-10):
            audit_path = RESULTS / f"{run_id}_independent_audit.json"
            if json.loads(audit_path.read_text(encoding="utf-8")).get("status") != "PASS":
                raise ValueError(f"{run_id}: independent audit not PASS")
            robust_path = RESULTS / f"{run_id}_robust_box_audit.json"
            if json.loads(robust_path.read_text(encoding="utf-8")).get("status") != "PASS":
                raise ValueError(f"{run_id}: two-state robust network audit not PASS")
            state = "VERIFIED_MARKET"
            sources.extend([audit_path, robust_path])
        else:
            raise ValueError(f"{run_id}: unexpected market status")
        base = dict(task_load_factor=factor, run_id=run_id, market_state=state,
                    solver_status=status["solver_status"], SCUC_gap=status.get("gap"),
                    objective_CNY=status.get("SCED_objective_CNY") if state == "VERIFIED_MARKET" else None,
                    total_reserve_MWh=None, CRVRC1_reserve_MWh=None, CRVRC2_reserve_MWh=None,
                    CRVRC1_DCO_over_DR_CNY=None, CRVRC2_DCO_over_DR_CNY=None)
        if state == "VERIFIED_MARKET":
            reserve_path = RESULTS / f"{run_id}_reserve.csv"
            members_path = RESULTS / f"{run_id}_member_economics.csv"
            reserve = pd.read_csv(reserve_path).groupby("consortium").quantity_MW.sum() * .25
            members = pd.read_csv(members_path).set_index("consortium")
            if not {"CRVRC-1", "CRVRC-2"} <= set(reserve.index) or not {"CRVRC-1", "CRVRC-2"} <= set(members.index):
                raise ValueError(f"{run_id}: missing consortium result")
            base.update(total_reserve_MWh=float(reserve.sum()),
                        CRVRC1_reserve_MWh=float(reserve["CRVRC-1"]),
                        CRVRC2_reserve_MWh=float(reserve["CRVRC-2"]),
                        CRVRC1_DCO_over_DR_CNY=float(members.loc["CRVRC-1", "DCO_increment_over_DR"]),
                        CRVRC2_DCO_over_DR_CNY=float(members.loc["CRVRC-2", "DCO_increment_over_DR"]))
            sources.extend([reserve_path, members_path])
        rows.append(base)
        progress.step(f"{factor:g}倍：{state}" +
                      (f'，备用{base["total_reserve_MWh"]:.2f}MWh' if state == "VERIFIED_MARKET" else ""))
    table = RESULTS / "task_load_market_status_metrics.csv"
    write_csv(table, rows)
    table.write_bytes(table.read_bytes().replace(b"\r\n", b"\n"))
    progress.step("保存经审计的市场点与边界状态CSV")

    plt.rcParams["font.sans-serif"] = ["Arial Unicode MS", "PingFang SC", "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6))
    market = [r for r in rows if r["market_state"] == "VERIFIED_MARKET"]
    xs = [r["task_load_factor"] for r in market]
    axes[0].plot(xs, [r["total_reserve_MWh"] for r in market], color="#19647e",
                 marker="o", lw=2, markersize=8)
    for r in market:
        axes[0].annotate(f'{r["total_reserve_MWh"]:.2f}',
                         (r["task_load_factor"], r["total_reserve_MWh"]),
                         xytext=(0, 9), textcoords="offset points", ha="center", fontsize=9)
    axes[0].set(xlim=(.38, 2.12), ylim=(30, 50), xticks=[.5, 1, 1.5, 2],
                xlabel="任务量 / 基准倍数", ylabel="联合体中标备用 / MWh",
                title="任务量变化后，实际中标容量是多少？")
    axes[1].plot(xs, [r["CRVRC1_DCO_over_DR_CNY"] for r in market],
                 color="#19647e", marker="o", lw=2, label="CRVRC-1数据中心")
    axes[1].plot(xs, [r["CRVRC2_DCO_over_DR_CNY"] for r in market],
                 color="#d98731", marker="o", lw=2, label="CRVRC-2数据中心")
    axes[1].axhline(0, color="#9eacb7", lw=1)
    axes[1].set(xlim=(.38, 2.12), ylim=(-4400, 900), xticks=[.5, 1, 1.5, 2],
                xlabel="任务量 / 基准倍数", ylabel="DCO净收益减独立DR收益 / 元",
                title="中标数据中心是否跨过DR外部选择？")
    axes[1].legend(frameon=False, loc="lower left", fontsize=9)
    for ax in axes:
        ax.axvspan(1.95, 2.05, color="#f0f1f2", alpha=.8)
        ax.text(2., .96, "不可行", transform=ax.get_xaxis_transform(),
                ha="center", va="top", fontsize=8, color="#5b6871")
        ax.grid(axis="y", color="#dce3e8", lw=.8)
        ax.set_axisbelow(True)
        ax.spines[["top", "right"]].set_visible(False)
    fig.text(.5, .02, "连接经审计的0.5、1、1.5倍市场点；2倍档有独立容量不可行证书。不同任务量的采购目标不可直接比较效率。",
             ha="center", fontsize=9, color="#536271")
    fig.tight_layout(rect=[0, .07, 1, 1])
    FIGURES.mkdir(parents=True, exist_ok=True)
    png = FIGURES / "task_load_market_status.png"
    pdf = FIGURES / "task_load_market_status.pdf"
    fig.savefig(png, dpi=180, bbox_inches="tight")
    fig.savefig(pdf, bbox_inches="tight")
    plt.close(fig)
    manifest = FIGURES / "task_load_market_status_manifest.csv"
    write_csv(manifest, [dict(file=str(p.relative_to(RESULTS.parent.parent)), sha256=sha256(p))
                         for p in [*sources, table, png, pdf]])
    manifest.write_bytes(manifest.read_bytes().replace(b"\r\n", b"\n"))
    progress.step("保存PNG、PDF及来源哈希")


if __name__ == "__main__":
    main()
