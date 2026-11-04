"""Draw the five additional sensitivities from their saved scan results."""
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import patheffects
from matplotlib.ticker import FuncFormatter, MaxNLocator

from src.paper_figure_style import STYLE, cm


def plot_heatmaps(data, source, target, cost, axis_labels, path, *, annotate=False, baseline=None, font_size=8):
    style = {**STYLE, "axes.labelsize": font_size, "axes.titlesize": font_size,
             "xtick.labelsize": font_size, "ytick.labelsize": font_size}
    with plt.rc_context(style):
        fig, axes = plt.subplots(1, 2, figsize=cm(18 if annotate else 14, 6), sharey=True, layout="constrained")
        panels = [(cost, "(a) System clearing cost", "Cost (CNY)"),
                  ("dco_profit_yuan", "(b) Data center net profit", "Net profit (CNY)")]
        for ax, (field, title, unit) in zip(axes, panels):
            table = data.pivot(index=target, columns=source, values=field).sort_index().sort_index(axis=1)
            values = table.to_numpy(dtype=float)
            finite = values[np.isfinite(values)]
            constant = finite.size > 0 and np.ptp(finite) < .01
            limits = {}
            if constant:
                center = finite.mean()
                limits = {"vmin": center - 1, "vmax": center + 1}
            cmap = plt.get_cmap("viridis").with_extremes(bad="#d9d9d9")
            image = ax.imshow(values, origin="lower", aspect="auto", interpolation="nearest", cmap=cmap, **limits)
            ax.set_title(title, loc="left")
            ax.set_xlabel(axis_labels[0])
            for labels, setter in [(table.columns, ax.set_xticks), (table.index, ax.set_yticks)]:
                ticks = np.arange(len(labels)) if len(labels) <= 5 else [0, 2, 5, len(labels) - 1]
                setter(ticks, [f"{labels[i]:g}" for i in ticks])
            if annotate:
                for (row, col), value in np.ndenumerate(values):
                    available = np.isfinite(value)
                    ax.text(col, row, f"{value:,.0f}" if available else "N/A",
                            ha="center", va="center",
                            color="white" if available and image.norm(value) < .55 else "black")
            if baseline in table.columns:
                line = ax.axvline(table.columns.get_loc(baseline), color="white", ls="--", lw=1)
                line.set_path_effects([patheffects.Stroke(linewidth=1.8, foreground="black", alpha=.65),
                                       patheffects.Normal()])
            bar = fig.colorbar(image, ax=ax, shrink=.9, pad=.025, label=unit)
            bar.ax.ticklabel_format(style="plain", useOffset=False)
            if constant:
                bar.set_ticks([center], labels=[f"{center:,.2f}"])
            else:
                bar.locator = MaxNLocator(nbins=4)
                bar.update_ticks()
        axes[0].set_ylabel(axis_labels[1])
        fig.savefig(path, dpi=300)
        plt.show()


def plot_cost_profit(data, cost, labels, xlabel, path, *, annotate=True):
    with plt.rc_context(STYLE):
        fig, left = plt.subplots(figsize=cm(14, 6), layout="constrained")
        right = left.twinx()
        positions = np.arange(len(data))
        width = .34
        handles = []
        for ax, field, offset, color, label in [
            (left, cost, -width / 2, "#4477AA", "System clearing cost"),
            (right, "dco_profit_yuan", width / 2, "#228833", "Data center net profit"),
        ]:
            values = data[field]
            bars = ax.bar(positions + offset, values, width, color=color, label=label)
            handles.append(bars)
            ax.set_ylabel(f"{label} (CNY)", color=color)
            ax.tick_params(axis="y", colors=color)
            ax.set_ylim(min(0, values.min() * 1.2), max(1, values.max() * 1.25))
            ax.yaxis.set_major_locator(MaxNLocator(nbins=4))
            ax.spines["top"].set_visible(False)
            if annotate:
                labels_in_bar = [f"{value / 1000:.1f}" if ax is left else f"{value:.0f}"
                                 for value in values]
                ax.bar_label(bars, labels=labels_in_bar, padding=3)
        left.yaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value / 1000:g}"))
        left.set_ylabel("System clearing cost (10³ CNY)", color="#4477AA")
        left.set_xticks(positions, labels)
        left.set_xlabel(xlabel)
        left.set_axisbelow(True)
        left.grid(axis="y", color="#DFE3E6", linewidth=.6)
        left.legend(handles=handles, loc="lower left", bbox_to_anchor=(0, 1.02, 1, 0),
                    mode="expand", ncol=2, borderaxespad=0, fancybox=False, edgecolor="#555555")
        fig.savefig(path, dpi=300)
        plt.show()
