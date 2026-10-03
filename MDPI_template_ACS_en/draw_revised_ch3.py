"""Draw the revised, language-neutral Chapter 3 bidding workflow."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch


def box(ax, xy, width, height, title, detail, color):
    x, y = xy
    ax.add_patch(
        FancyBboxPatch(
            (x, y), width, height,
            boxstyle="round,pad=0.02,rounding_size=0.06",
            facecolor=color, edgecolor="#344054", linewidth=1.5,
        )
    )
    ax.text(x + width / 2, y + height * 0.68, title,
            ha="center", va="center", fontsize=15, weight="bold")
    ax.text(x + width / 2, y + height * 0.31, detail,
            ha="center", va="center", fontsize=12, linespacing=1.5)


def arrow(ax, start, end):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>",
                                 mutation_scale=19, linewidth=1.7,
                                 color="#3666a4"))


def main():
    output = Path(__file__).parent / "Figures" / "revised"
    output.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.family": "DejaVu Sans", "mathtext.fontset": "dejavusans"})
    fig, ax = plt.subplots(figsize=(12.4, 6.7))
    ax.set(xlim=(0, 12.4), ylim=(0, 6.7))
    ax.axis("off")

    box(ax, (0.35, 4.5), 5.25, 1.65, "DCO offer",
        "Feasible migration paths; source-side\nreserve limits and unit prices", "#e8f1fb")
    box(ax, (6.8, 4.5), 5.25, 1.65, "GO offer",
        "Generator support blocks; destination-side\ncapacity limits and unit prices", "#eaf5e8")
    box(ax, (2.25, 2.15), 7.9, 1.45, "Joint market clearing",
        "Select migration and generator support together\nsubject to deliverability and physical headroom", "#fff3d9")
    box(ax, (2.25, 0.25), 7.9, 1.2, "Consortium activation offer cost",
        "DCO offer cost  +  GO support cost  +  consortium margin",
        "#f2ebf9")
    arrow(ax, (2.98, 4.48), (4.7, 3.62))
    arrow(ax, (9.42, 4.48), (7.7, 3.62))
    arrow(ax, (6.2, 2.13), (6.2, 1.47))
    for extension in ("png", "pdf"):
        fig.savefig(output / f"figure-1.{extension}", dpi=300,
                    bbox_inches="tight", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()
