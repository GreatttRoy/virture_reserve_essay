"""Physical sizing and framed legends for the manuscript figures."""
from matplotlib.ticker import MaxNLocator

STYLE = {
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "axes.labelsize": 10,
    "axes.titlesize": 10,
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
    "legend.fontsize": 10,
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
