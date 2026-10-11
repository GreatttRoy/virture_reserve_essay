"""Plot the five deadline-dependent ex-ante offers; no market awards are inferred."""
import json

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .common import FIGURES, RESULTS, Progress, sha256, write_csv
from .deadline_case import task_samples_for_deadline


DEADLINES = (63, 71, 79, 87, 95)
CONSORTIA = ("CRVRC-1", "CRVRC-2", "CRVRC-3")
COLORS = ("#19647e", "#d98731", "#755c9d")


def main():
    progress = Progress(len(DEADLINES) + 2, "截止时间事前报价诊断图")
    rows, failures, sources = [], [], []
    for deadline in DEADLINES:
        tag = f"deadline_{deadline}"
        status_path = RESULTS / f"{tag}_offer_generation_status.json"
        attempts_path = RESULTS / f"{tag}_DCO_offer_attempts.csv"
        offers_path = RESULTS / f"{tag}_DCO_offer_candidates.csv"
        dr_path = RESULTS / f"{tag}_DR_pool_metrics.csv"
        task_path = task_samples_for_deadline(deadline)
        status = json.loads(status_path.read_text(encoding="utf-8"))
        attempts = pd.read_csv(attempts_path)
        offers = pd.read_csv(offers_path)
        if (status.get("status") != "COMPLETE" or status.get("deadline_period") != deadline
                or status.get("attempts") != 288 or status.get("offers") != len(offers)
                or status.get("offer_sha256") != sha256(offers_path)
                or status.get("task_samples_sha256") != sha256(task_path)
                or status.get("dr_metrics_sha256") != sha256(dr_path)):
            raise RuntimeError(f"{tag}: incomplete or mismatched offer provenance")
        if (len(attempts) != 288 or (attempts.groupby("consortium").size() != 96).any()
                or set(attempts.consortium) != set(CONSORTIA)):
            raise RuntimeError(f"{tag}: unexpected attempt keys")
        for consortium in CONSORTIA:
            offered = offers[offers.consortium == consortium]
            tried = attempts[attempts.consortium == consortium]
            feasible = int((tried.status == 2).sum())
            if len(offered) != feasible:
                raise RuntimeError(f"{tag}/{consortium}: accepted offer count mismatch")
            rows.append(dict(
                deadline_period=deadline, deadline_hour=(deadline + 1) * .25,
                consortium=consortium, attempts=len(tried), feasible_offers=feasible,
                infeasible_attempts=len(tried) - feasible,
                mean_offer_price_CNY_MWh=float(offered.price.mean()),
                min_offer_price_CNY_MWh=float(offered.price.min()),
                max_offer_price_CNY_MWh=float(offered.price.max()),
                scope="EX_ANTE_OFFERS_NOT_MARKET_AWARDS",
            ))
            failures.extend(tried.loc[tried.status != 2, ["consortium", "attempt", "source",
                                                        "destination", "t", "status"]].assign(
                                                            deadline_period=deadline).to_dict("records"))
        sources.extend([status_path, attempts_path, offers_path, dr_path, task_path])
        progress.step(f"{deadline}档：{len(offers)}/288条报价可行，溯源通过")
    metrics = RESULTS / "deadline_offer_diagnostic_metrics.csv"
    exceptions = RESULTS / "deadline_offer_infeasible_attempts.csv"
    write_csv(metrics, rows)
    write_csv(exceptions, failures, fields=["deadline_period", "consortium", "attempt",
                                               "source", "destination", "t", "status"])
    for path in (metrics, exceptions):
        path.write_bytes(path.read_bytes().replace(b"\r\n", b"\n"))
    progress.step("保存三家联合体五档报价指标及不可行键值")

    plt.rcParams["font.sans-serif"] = ["Arial Unicode MS", "PingFang SC", "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6))
    hours = [(d + 1) * .25 for d in DEADLINES]
    x = np.arange(len(DEADLINES))
    matrix = np.array([[next(r["feasible_offers"] for r in rows
                              if r["deadline_period"] == d and r["consortium"] == c)
                        for d in DEADLINES] for c in CONSORTIA])
    axes[0].imshow(matrix, vmin=88, vmax=96, cmap="Blues", aspect="auto")
    for i in range(len(CONSORTIA)):
        for j in range(len(DEADLINES)):
            axes[0].text(j, i, str(matrix[i, j]), ha="center", va="center",
                         color="white" if matrix[i, j] == 96 else "#192f42",
                         fontweight="bold", fontsize=14)
    for i, (consortium, color) in enumerate(zip(CONSORTIA, COLORS)):
        vals = [next(r for r in rows if r["deadline_period"] == d and r["consortium"] == consortium)
                for d in DEADLINES]
        axes[1].plot(hours, [r["mean_offer_price_CNY_MWh"] for r in vals],
                     color=color, marker="o", linewidth=2, label=consortium)
    axes[0].set(xticks=x, xticklabels=[str(h) for h in hours],
                yticks=np.arange(len(CONSORTIA)), yticklabels=CONSORTIA,
                xlabel="任务截止时间 / h",
                title="每家96次候选报价，有多少次可行？")
    axes[1].set(xlim=(15.5, 24.5), xticks=hours, ylim=(77.5, 87),
                xlabel="任务截止时间 / h", ylabel="可行报价均值 / (元/MWh)",
                title="可行报价的均价如何变化？")
    axes[1].annotate("CRVRC-3：81.05 → 84.38", (24, 84.384), xytext=(-145, -30),
                     textcoords="offset points", arrowprops={"arrowstyle": "->", "color": COLORS[2]},
                     fontsize=9, color=COLORS[2])
    for ax in axes:
        ax.grid(axis="y", color="#dce3e8", linewidth=.8)
        ax.set_axisbelow(True)
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].grid(False)
    fig.text(.5, .02, "事前报价诊断：均价仅在各档可行报价内计算；报价数与报价均值不能代替中标量或结算价格。",
             ha="center", fontsize=9, color="#536271")
    fig.tight_layout(rect=[0, .07, 1, 1])
    FIGURES.mkdir(parents=True, exist_ok=True)
    png = FIGURES / "deadline_offer_diagnostic.png"
    pdf = FIGURES / "deadline_offer_diagnostic.pdf"
    fig.savefig(png, dpi=180, bbox_inches="tight")
    fig.savefig(pdf, bbox_inches="tight")
    plt.close(fig)
    manifest = FIGURES / "deadline_offer_diagnostic_manifest.csv"
    write_csv(manifest, [dict(file=str(path.relative_to(RESULTS.parent.parent)), sha256=sha256(path))
                         for path in [*sources, metrics, exceptions, png, pdf]])
    manifest.write_bytes(manifest.read_bytes().replace(b"\r\n", b"\n"))
    progress.step("保存PNG、PDF及来源哈希清单")


if __name__ == "__main__":
    main()
