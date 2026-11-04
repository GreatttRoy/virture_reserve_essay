"""Combined arrival baselines and risk samples for the manuscript."""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from src.paper_figure_style import STYLE, cm


def plot_arrivals_combined(root, path):
    data = pd.read_csv(root / "outputs/paper_figures/edited/figure_01_data.csv")
    samples_data = np.load(root / "outputs/paper_figures/edited/figure_02_data.npz")
    forecast, samples, sigma = (samples_data[k] for k in ("forecast", "samples", "sigma"))
    with plt.rc_context(STYLE):
        fig, axes = plt.subplots(2, 2, figsize=cm(16.6, 7), layout="constrained", sharex=True)
        for ax, column, title, ylabel in zip(axes[:, 0], ["arrivals", "power_mw"],
                ["(a) Task arrivals", "(b) Baseline power"],
                ["Tasks/period", "Baseline power (MW)"]):
            for center, label, color, linestyle in [
                    ("target", "Data center 1", "#25476B", "--"),
                    ("source", "Data center 2", "#ED9828", "-")]:
                frame = data[data.center == center].sort_values("hour")
                ax.plot(frame.hour, frame[column], label=label, color=color,
                        linestyle=linestyle, marker="o", markersize=3, linewidth=1.3)
            ax.set_title(title, loc="left", pad=5)
            ax.set_ylabel(ylabel)
        for ax, k, panel in zip(axes[:, 1], [1, 0], ["(c)", "(d)"]):
            for j in range(10):
                ax.plot(range(24), samples[j, k], color="#25476B", alpha=.3, linewidth=.9,
                        label="10 of 100 samples" if j == 0 else None)
            lo, hi = np.quantile(samples[:, k], [.05, .95], axis=0)
            ax.fill_between(range(24), lo, hi, color="#25476B", alpha=.12, label="5th–95th percentile")
            ax.plot(range(24), forecast[k], color="#ED9828", linewidth=1.3, label="Forecast")
            ax.set_title(f"{panel} Data center {2-k} (σ = {sigma[k]:.3f})", loc="left", pad=5)
            ax.set_ylabel("Tasks/period")
        for ax in axes.flat:
            ax.set_xlim(0, 23)
            ax.set_xticks([0, 6, 12, 18, 23])
            ax.grid(alpha=.2)
            ax.set_axisbelow(True)
            ax.spines[["top", "right"]].set_visible(False)
        for ax in axes[1]:
            ax.set_xlabel("Hour")
        for ax in axes[0]:
            handles, labels = ax.get_legend_handles_labels()
            ax.legend(handles, labels, loc="lower left", bbox_to_anchor=(0, 1.4, 1, 0),
                      mode="expand", ncol=len(handles), borderaxespad=0, frameon=True,
                      fancybox=False, edgecolor="#555555")
        fig.savefig(path, dpi=300)
        plt.show()
