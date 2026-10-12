"""Explain the fixed-baseline 63-period deadline network infeasibility."""
import json

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .common import FIGURES, RESULTS, Progress, sha256, write_csv


def total_center_power(path, centers):
    data = pd.read_csv(path)
    nominal = data[data["sample"] == 0].merge(
        centers[["center", "alpha_MWh_per_task", "fixed_power_MW"]],
        on="center", validate="many_to_one")
    nominal["power_MW"] = (nominal.baseline_rate_tasks_per_h * nominal.alpha_MWh_per_task
                            + nominal.fixed_power_MW)
    return nominal.groupby("t").power_MW.sum().sort_index()


def main():
    progress = Progress(3, "截止时段可行性诊断图")
    centers_path = RESULTS / "centers.csv"
    base_path = RESULTS / "task_samples.csv"
    early_path = RESULTS / "deadline_inputs/task_samples_deadline_63.csv"
    early_diag_path = RESULTS / "deadline63_network_d1_diagnostic.json"
    base_diag_path = RESULTS / "baseline_network_d1_diagnostic.json"
    joint_certificate_path = RESULTS / "deadline_63_joint_ramp_certificate.json"
    centers = pd.read_csv(centers_path)
    baseline = total_center_power(base_path, centers)
    early = total_center_power(early_path, centers)
    early_diag = json.loads(early_diag_path.read_text(encoding="utf-8"))
    base_diag = json.loads(base_diag_path.read_text(encoding="utf-8"))
    joint_certificate = json.loads(joint_certificate_path.read_text(encoding="utf-8"))
    if not early_diag["fixed_baseline_transition_ruled_out"] or base_diag["fixed_baseline_transition_ruled_out"]:
        raise ValueError("Expected fixed-baseline transition diagnosis changed")
    if abs(early.loc[63] - early.loc[64] - (early_diag["load_t63_MW"] - early_diag["load_t64_MW"])) > 1e-6:
        raise ValueError("Center-power cliff differs from total-load difference")
    if (joint_certificate["status"] != "PASS"
            or abs(joint_certificate["required_generation_drop_MW"]
                   - early_diag["required_generation_drop_MW"]) > 1e-8):
        raise ValueError("Current joint-model transition certificate changed")
    progress.step("校核两档中心功率与降出力必要条件")

    plt.rcParams["font.sans-serif"] = ["Arial Unicode MS", "PingFang SC", "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False
    fig, axes = plt.subplots(1, 2, figsize=(10.8, 4.4), gridspec_kw={"width_ratios": [1.55, 1]})
    times = np.arange(56, 73) / 4
    axes[0].plot(times, baseline.loc[56:72], color="#19647e", lw=2.1, label="原95时段截止")
    axes[0].plot(times, early.loc[56:72], color="#d98731", lw=2.1, label="提前至63时段")
    axes[0].axvline(16, ls="--", color="#8b6c54", lw=1)
    axes[0].annotate(f"{early.loc[63]:.1f} → {early.loc[64]:.1f} MW",
                     (15.75, early.loc[63]), xytext=(-18, 14),
                     textcoords="offset points", fontsize=9, color="#a35c24")
    axes[0].set(xlabel="时刻 / h", ylabel="数据中心名义功率 / MW",
                title="提前截止造成15分钟负荷断崖", xlim=(14, 18), ylim=(0, 610))
    axes[0].legend(frameon=False, loc="upper right")

    values = [early_diag["required_generation_drop_MW"],
              early_diag["generous_downward_transition_bound_MW"]]
    bars = axes[1].bar([0, 1], values, color=["#d98731", "#19647e"], width=.58)
    for bar, value in zip(bars, values):
        axes[1].text(bar.get_x() + bar.get_width()/2, value + 8, f"{value:.1f}",
                     ha="center", fontsize=10)
    axes[1].set(xticks=[0, 1], xticklabels=["所需降出力", "宽松物理上界"],
                ylabel="63→64时段机组降出力 / MW", ylim=(0, 570),
                title="固定基线已违反跨时段必要条件")
    for ax in axes:
        ax.grid(axis="y", color="#e1e7eb", linewidth=.8)
        ax.set_axisbelow(True)
        ax.spines[["top", "right"]].set_visible(False)
    fig.text(.5, .015, "当前联合模型的正常状态固定采用此基线，144.57 MW的必要降坡缺口证明63档不可行；不外推至可重排正常状态的其他模型。",
             ha="center", fontsize=9, color="#536271")
    fig.tight_layout(rect=[0, .055, 1, 1])
    FIGURES.mkdir(parents=True, exist_ok=True)
    png = FIGURES / "deadline63_fixed_baseline_cliff.png"
    pdf = FIGURES / "deadline63_fixed_baseline_cliff.pdf"
    fig.savefig(png, dpi=180, bbox_inches="tight")
    fig.savefig(pdf, bbox_inches="tight")
    plt.close(fig)
    progress.step("保存显示负荷断崖和物理降幅的 PNG/PDF")
    manifest = FIGURES / "deadline63_fixed_baseline_cliff_manifest.csv"
    write_csv(manifest, [dict(file=str(path.relative_to(RESULTS.parent.parent)), sha256=sha256(path))
                         for path in [centers_path, base_path, early_path,
                                      early_diag_path, base_diag_path,
                                      joint_certificate_path, png, pdf]])
    manifest.write_bytes(manifest.read_bytes().replace(b"\r\n", b"\n"))
    progress.step("保存图表来源哈希")


if __name__ == "__main__":
    main()
