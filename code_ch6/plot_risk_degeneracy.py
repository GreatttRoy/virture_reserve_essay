"""Show equal procurement cost beside non-unique empirical risk outcomes."""
import matplotlib.pyplot as plt
import pandas as pd

from .common import FIGURES, RESULTS, Progress, sha256, write_csv


def main():
    progress = Progress(3, "CVaR同成本结果诊断图")
    metrics_path = RESULTS / "risk_0p02_vs_zero_diagnostic.csv"
    data = pd.read_csv(metrics_path).set_index("run_id")
    names = ["diag_demand3p5_fixed", "risk_0p02"]
    if set(names) != set(data.index):
        raise ValueError("Unexpected risk comparison rows")
    base, relaxed = [data.loc[name] for name in names]
    if abs(base.SCED_objective_CNY - relaxed.SCED_objective_CNY) > 1e-4:
        raise ValueError("Procurement objectives no longer match")
    if relaxed.SCUC_best_bound_CNY >= relaxed.SCED_objective_CNY:
        raise ValueError("Expected a strict lower bound for the time-limited risk case")
    progress.step("核对两档已导出目标及限时最优下界")

    plt.rcParams["font.sans-serif"] = ["Arial Unicode MS", "PingFang SC", "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 4.7), gridspec_kw={"width_ratios": [1, 1.35]})
    labels = ["零风险限额", "2% 风险限额"]
    colors = ["#19647e", "#d98731"]
    y = [1, 0]
    for i, row in enumerate([base, relaxed]):
        axes[0].scatter([row.SCED_objective_CNY / 1e6], [y[i]], s=165,
                        color=colors[i], zorder=3)
        axes[0].annotate(f"{row.SCED_objective_CNY:,.2f} 元",
                         (row.SCED_objective_CNY / 1e6, y[i]), xytext=(0, 11),
                         textcoords="offset points", ha="center", fontsize=9)
    lower = relaxed.SCUC_best_bound_CNY / 1e6
    upper = relaxed.SCED_objective_CNY / 1e6
    axes[0].hlines(y[1], lower, upper, color=colors[1], lw=5, alpha=.45, zorder=2)
    axes[0].plot([lower], [y[1]], marker="|", markersize=18, color=colors[1], zorder=3)
    axes[0].text(lower, y[1]-.24, f"求解下界 {relaxed.SCUC_best_bound_CNY:,.0f} 元",
                 ha="left", fontsize=8.5, color="#9a5541")
    axes[0].set(xlim=(3.935, 3.96), ylim=(-.5, 1.5), yticks=y, yticklabels=labels,
                xlabel="固定整数 SCED 采购目标 / 百万元",
                title="已导出目标相同，最优界未合拢")
    axes[0].text(.5, .08, "两档联合体备用均为 45 MWh", transform=axes[0].transAxes,
                 ha="center", fontsize=10, color="#334c5e")

    vals = [base.empirical_CVaR90_loss_tasks, relaxed.empirical_CVaR90_loss_tasks]
    axes[1].barh(y, vals, color=colors, height=.42)
    for i, value in enumerate(vals):
        axes[1].annotate(f"{value:,.0f} 个任务", (value, y[i]),
                         xytext=(5, 0), textcoords="offset points", va="center", fontsize=10)
    axes[1].axvline(292800, ls="--", lw=1.1, color="#9a5541")
    axes[1].set(xlim=(0, 380000), ylim=(-.5, 1.5), yticks=y, yticklabels=labels,
                xlabel="经验样本 CVaR（90%）/ 个任务",
                title="样本截止损失相差很大")
    axes[1].text(.98, .12, "虚线：2% 档上限", transform=axes[1].transAxes,
                 ha="right", fontsize=9, color="#9a5541")
    for ax in axes:
        ax.grid(axis="x", color="#e3e8ec", linewidth=.8)
        ax.set_axisbelow(True)
        ax.spines[["top", "right"]].set_visible(False)
    saving = base.SCED_objective_CNY - relaxed.SCUC_best_bound_CNY
    fig.text(.5, .025, f"2% 档 SCUC 限时可行（gap {relaxed.SCUC_gap:.4%}），仍可能再降最多 {saving:,.0f} 元；图中风险轨迹也非唯一。",
             ha="center", fontsize=9, color="#536271")
    fig.tight_layout(rect=[0, .075, 1, 1])
    FIGURES.mkdir(parents=True, exist_ok=True)
    png = FIGURES / "risk_equal_cost_diagnostic.png"
    pdf = FIGURES / "risk_equal_cost_diagnostic.pdf"
    fig.savefig(png, dpi=180, bbox_inches="tight")
    fig.savefig(pdf, bbox_inches="tight")
    plt.close(fig)
    progress.step("保存清晰标注的 PNG 与 PDF")
    manifest = FIGURES / "risk_equal_cost_diagnostic_manifest.csv"
    write_csv(manifest, [dict(file=str(p.relative_to(RESULTS.parent.parent)), sha256=sha256(p))
                         for p in [metrics_path, RESULTS / "risk_0p02_vs_zero_diagnostic.json", png, pdf]])
    manifest.write_bytes(manifest.read_bytes().replace(b"\r\n", b"\n"))
    progress.step("保存图表来源哈希")


if __name__ == "__main__":
    main()
