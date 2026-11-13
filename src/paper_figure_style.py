"""Physical sizing and framed legends for the manuscript figures."""
from matplotlib.ticker import MaxNLocator

STYLE = {
    "font.family": "DejaVu Sans",
    "font.size": 6,
    "axes.labelsize": 8,
    "axes.titlesize": 8,
    "xtick.labelsize": 8,
    "ytick.labelsize": 8,
    "legend.fontsize": 6,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "savefig.facecolor": "white",
}


def cm(width, height):
    return width / 2.54, height / 2.54


def top_legend(ax, *, ncol=1, data_top=None, **kwargs):
    """Reserve a band above the data for an in-axes legend."""
    legend = ax.legend(
        loc="upper center", ncol=ncol, frameon=True, framealpha=1,
        fancybox=False, edgecolor="#555555", handlelength=1.25,
        handletextpad=.35, columnspacing=.6, borderpad=.25,
        labelspacing=.15, borderaxespad=.25, **kwargs,
    )
    fig = ax.figure
    fig.canvas.draw()
    height = legend.get_window_extent().height
    gap = fig.dpi * 7 / 72
    fraction = (height + gap) / ax.bbox.height
    low, high = ax.get_ylim()
    data_top = high if data_top is None else data_top
    ax.set_ylim(low, max(high, low + (data_top - low) / (1 - fraction)))
    legend.get_frame().set_linewidth(.6)
    return legend


def compact_y_ticks(ax):
    ax.yaxis.set_major_locator(MaxNLocator(nbins=3))


def finish_figure(fig, *, shared_legend=False):
    """Label the end of continuous axes and place shared legends above panels."""
    import numpy as np
    from matplotlib.ticker import AutoLocator, ScalarFormatter

    for ax in fig.axes:
        for axis in (ax.xaxis, ax.yaxis):
            if not isinstance(axis.get_major_locator(), (AutoLocator, MaxNLocator)):
                continue
            if not isinstance(axis.get_major_formatter(), ScalarFormatter):
                continue
            low, high = sorted(axis.get_view_interval())
            ticks = np.asarray(axis.get_majorticklocs())
            if len(ticks) < 2:
                continue
            step = np.median(np.diff(ticks))
            visible = ticks[(ticks >= low) & (ticks <= high)]
            if not np.any(np.isclose(visible, high, rtol=0, atol=step * 1e-7)):
                visible = visible[visible < high - .55 * step]
                axis.set_ticks([*visible, high])

    if shared_legend:
        handles = {}
        for ax in fig.axes:
            legend = ax.get_legend()
            if legend is None:
                continue
            for label, handle in zip(legend.get_texts(), legend.legend_handles):
                handles.setdefault(label.get_text(), handle)
            legend.remove()
        if handles:
            legend = fig.legend(handles.values(), handles.keys(), loc="upper center",
                                ncol=min(6, len(handles)), fontsize=6, frameon=True,
                                fancybox=False, edgecolor="#555555")
            fig.canvas.draw()
            margin = (legend.get_window_extent().height + fig.dpi * 8 / 72) / fig.bbox.height
            fig.get_layout_engine().set(rect=(0, 0, 1, 1 - margin))


def normalize_figure_text(fig):
    """Use 8 pt for axes and panel titles, and 6 pt for labels inside plots."""
    from matplotlib.text import Text

    for text in fig.findobj(Text):
        text.set_fontsize(6)
    for ax in fig.axes:
        for title in (ax.title, ax._left_title, ax._right_title):
            title.set_fontsize(8)
        ax.xaxis.label.set_fontsize(8)
        ax.yaxis.label.set_fontsize(8)
        ax.tick_params(axis="both", which="both", labelsize=8)
        ax.xaxis.get_offset_text().set_fontsize(8)
        ax.yaxis.get_offset_text().set_fontsize(8)
