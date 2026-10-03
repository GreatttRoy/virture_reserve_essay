"""English plotting utilities for the MDPI manuscript figures."""
import os

import matplotlib
# Rendering is performed non-interactively when figures are regenerated.
# Selecting Agg before importing pyplot avoids a macOS GUI-backend crash.
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


DEFAULT_LABEL_SIZE = 18
DEFAULT_LEGEND_SIZE = 16
DEFAULT_TEXT_SIZE = 16
DEFAULT_TICK_SIZE = 16
DEFAULT_PIE_TEXT_SIZE = 16


def setup_chinese_fonts():
    """Keep the original public API while configuring English manuscript fonts."""
    matplotlib.rcParams["font.family"] = "DejaVu Serif"
    matplotlib.rcParams["mathtext.fontset"] = "dejavuserif"
    matplotlib.rcParams["axes.unicode_minus"] = False
    matplotlib.rcParams["font.size"] = DEFAULT_TEXT_SIZE
    matplotlib.rcParams["axes.labelsize"] = DEFAULT_LABEL_SIZE
    matplotlib.rcParams["xtick.labelsize"] = DEFAULT_TICK_SIZE
    matplotlib.rcParams["ytick.labelsize"] = DEFAULT_TICK_SIZE
    matplotlib.rcParams["legend.fontsize"] = DEFAULT_LEGEND_SIZE


def save_figure(fig, filename, output_dir, dpi=300):
    os.makedirs(output_dir, exist_ok=True)
    for fmt in ("png", "pdf"):
        path = os.path.join(output_dir, f"{filename}.{fmt}")
        fig.savefig(path, dpi=dpi if fmt == "png" else None, bbox_inches="tight")
    plt.close(fig)
    print(f"  Saved: {filename}.png/pdf")


def _draw_step_curve(ax, cum_cap, prices, color, label, lw=2.5, alpha=1.0):
    for i in range(len(cum_cap) - 1):
        ax.plot(
            [cum_cap[i], cum_cap[i + 1]],
            [prices[i + 1], prices[i + 1]],
            color=color,
            linewidth=lw,
            label=label if i == 0 else "",
            alpha=alpha,
        )
        if i < len(cum_cap) - 2:
            ax.plot(
                [cum_cap[i + 1], cum_cap[i + 1]],
                [prices[i + 1], prices[i + 2]],
                color=color,
                linestyle="--",
                linewidth=lw * 0.6,
                alpha=alpha * 0.5,
            )


_FLOWCHART_HEADER_SIZE = 16
_FLOWCHART_BODY_SIZE = 14
_FLOWCHART_PAD_X = 0.35
_FLOWCHART_PAD_TOP = 0.35
_FLOWCHART_PAD_BOTTOM = 0.30
_FLOWCHART_GAP = 0.85
_FLOWCHART_UPI = 0.7
_FLOWCHART_X_LEFT = 0.4
_FLOWCHART_X_LIM = (0, 10)
_FLOWCHART_TOP_MARGIN = 0.35
_FLOWCHART_BOTTOM_MARGIN = 0.3


def _measure_text(fig, ax, text, fontsize, linespacing=1.45, fontweight="normal"):
    """Return text width/height in data coordinates for the current axes scale."""
    artist = ax.text(
        0, 0, text, fontsize=fontsize, linespacing=linespacing, fontweight=fontweight
    )
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    bbox = artist.get_window_extent(renderer=renderer)
    inv = ax.transData.inverted()
    (x0, y0), (x1, y1) = inv.transform([(bbox.x0, bbox.y0), (bbox.x1, bbox.y1)])
    artist.remove()
    return x1 - x0, y1 - y0


def _draw_flowchart(fig_width_in, boxes, filename, output_dir):
    """Lay out auto-sized boxes vertically, draw arrows, and save."""
    fig, ax = plt.subplots(figsize=(fig_width_in, 10 * _FLOWCHART_UPI))
    ax.set_xlim(*_FLOWCHART_X_LIM)
    ax.set_ylim(0, 10)
    ax.axis("off")
    fig.canvas.draw()

    layout = []
    for header, body, facecolor in boxes:
        header_w, header_h = _measure_text(
            fig, ax, header, _FLOWCHART_HEADER_SIZE, fontweight="bold"
        )
        body_w, body_h = _measure_text(fig, ax, body, _FLOWCHART_BODY_SIZE)
        h = header_h + body_h + _FLOWCHART_PAD_TOP + _FLOWCHART_PAD_BOTTOM
        layout.append((max(header_w, body_w), h, header, body, facecolor, header_h))

    box_width = max(item[0] for item in layout) + 2 * _FLOWCHART_PAD_X

    total_h = (
        _FLOWCHART_TOP_MARGIN
        + sum(item[1] for item in layout)
        + _FLOWCHART_GAP * (len(layout) - 1)
        + _FLOWCHART_BOTTOM_MARGIN
    )
    fig.set_size_inches(fig_width_in, total_h * _FLOWCHART_UPI)
    ax.set_ylim(0, total_h)
    fig.canvas.draw()

    y_top = total_h - _FLOWCHART_TOP_MARGIN
    for i, (content_w, h, header, body, facecolor, header_h) in enumerate(layout):
        x = _FLOWCHART_X_LEFT
        y = y_top - h
        ax.add_patch(
            plt.Rectangle(
                (x, y), box_width, h, facecolor=facecolor, edgecolor="black", linewidth=1.2
            )
        )
        ax.text(
            x + _FLOWCHART_PAD_X,
            y + h - _FLOWCHART_PAD_TOP,
            header,
            ha="left",
            va="top",
            fontsize=_FLOWCHART_HEADER_SIZE,
            fontweight="bold",
        )
        ax.text(
            x + _FLOWCHART_PAD_X,
            y + h - _FLOWCHART_PAD_TOP - header_h - 0.08,
            body,
            ha="left",
            va="top",
            fontsize=_FLOWCHART_BODY_SIZE,
            linespacing=1.45,
        )
        if i < len(layout) - 1:
            arrow_x = x + box_width / 2
            ax.annotate(
                "",
                xy=(arrow_x, y - _FLOWCHART_GAP),
                xytext=(arrow_x, y),
                arrowprops=dict(
                    arrowstyle="simple",
                    facecolor="#4d7fc4",
                    edgecolor="#2e5d9f",
                    mutation_scale=24,
                ),
            )
        y_top = y - _FLOWCHART_GAP

    save_figure(fig, filename, output_dir)


def generate_flowchart_figures(output_dir):
    """Generate Figures 1--3 as English flowcharts without in-image titles."""
    setup_chinese_fonts()

    figure_1 = [
        (
            "Calculate unit cost",
            r"$c_{uv}^{\rm unit}(t)=\frac{1}{\alpha_u}(C_{\rm mig}^{u,v}(t)+C_{\rm opp}^{u,v}(t)+C_{\rm risk}^{u,v}(t))$",
            "#dceaf6",
        ),
        (
            r"Sort paths $(u,v)\in B_{\rm IDC}^{ij}$",
            "Sort by unit cost in ascending order:\n"
            r"$c_{u_1v_1}^{\rm unit}(t)\leq c_{u_2v_2}^{\rm unit}(t)\leq\cdots\leq c_{u_{N_{\rm path}}v_{N_{\rm path}}}^{\rm unit}(t)$"
            "\n"
            r"$\mathcal{P}=\{(u_1,v_1),(u_2,v_2),\ldots,(u_{N_{\rm path}},v_{N_{\rm path}})\}$",
            "#fff2cc",
        ),
        (
            "Build quantity--price curve",
            r"Binding path capacity:"
            "\n"
            r"$y_{u_k\to v_k,t}^{k,*}=\min\{\bar{y}_{u_k}^{\rm out,k}(t),"
            r"\bar{y}_{v_k}^{\rm in,k}(t),\bar{y}_{u_k\to v_k}\}$"
            "\n"
            r"Tier-$k$ reserve capacity: $\Delta R_{\rm DCO}^{k}(t)=y_{u_k\to v_k,t}^{k,*}\alpha_{u_k}$"
            "\n"
            r"Cumulative capacity: $R_{\rm DCO}^{k}(t)=\sum_{n=1}^{k}\Delta R_{\rm DCO}^{n}(t)$"
            "\n"
            r"Tier bid:"
            "\n"
            r"$\lambda_{\rm DCO}^{k}(t)=c_{u_kv_k}^{\rm unit}(t),\quad k=1,2,\ldots,K_{\rm DCO}$",
            "#e2f0d9",
        ),
    ]

    figure_2 = [
        (
            "Form tier set",
            r"$\mathcal{T}_{\rm GO-j}=\{(g,n,\Delta R_g^n(t),\lambda_g^n(t))\mid g\in G_j,"
            r" n=1,\ldots,N_g\}$",
            "#dceaf6",
        ),
        (
            "Sort all tiers by unit cost",
            r"$\mathcal{T}_{\rm sorted}=\{\tau_1,\tau_2,\ldots,\tau_{K_{\rm GO-j}}\}$"
            "\n"
            r"$\lambda(\tau_1)\leq\lambda(\tau_2)\leq\cdots\leq\lambda(\tau_{K_{\rm GO-j}})$",
            "#fff2cc",
        ),
        (
            "Build generator reserve\nquantity--price curve",
            r"Incremental capacity and price in tier $k$:"
            "\n"
            r"$\Delta R_{\rm GO-j}^{k}(t)=\Delta R_k,\quad \lambda_{\rm GO-j}^{k}(t)=\lambda_k$"
            "\n"
            r"Cumulative capacity:"
            "\n"
            r"$R_{\rm GO-j}^{k}(t)=\sum_{m=1}^{k}\Delta R_{\rm GO-j}^{m}(t)$"
            "\n"
            r"$\lambda_{\rm GO-j}^{1}(t)\leq\lambda_{\rm GO-j}^{2}(t)\leq\cdots\leq"
            r"\lambda_{\rm GO-j}^{K_{\rm GO-j}}(t)$",
            "#e2f0d9",
        ),
    ]

    figure_3 = [
        (
            "Form breakpoint set",
            "Extract all capacity breakpoints of the\nDCO and GO--j curves:\n"
            r"$\mathcal{B}_{m}=\{0\}$"
            "\n"
            r"$\cup\{R_{\rm DCO}^{k}(t)\mid k=1,\ldots,K_{\rm DCO}\}$"
            "\n"
            r"$\cup\{R_{\rm GO-j}^{k}(t)\mid k=1,\ldots,K_{\rm GO-j}\}$",
            "#dceaf6",
        ),
        (
            "Sort breakpoints",
            r"$\mathcal{B}_{\rm sorted}=\{b_1,b_2,\ldots,b_{K_m}\},\quad "
            r"0=b_1<b_2<\cdots<b_{K_m}$",
            "#fff2cc",
        ),
        (
            "Build consortium\nquantity--price curve",
            r"Maximum available reserve capacity:"
            "\n"
            r"$R_m^{\max}(t)=\min\{R_{\rm DCO}^{K_{\rm DCO}}(t),R_{\rm GO-j}^{K_{\rm GO-j}}(t)\}$"
            "\n"
            r"Bid price in capacity interval $k$:"
            "\n"
            r"$\lambda_m^{k}(t)=\lambda_{\rm DCO}(b_k,t)+\lambda_{\rm GO-j}(b_k,t)+\lambda_{\rm profit}^{k}(t)$"
            "\n"
            r"Submitted curve:"
            "\n"
            r"${\rm Curve}_m(t)=\{(R_m^k(t),\lambda_m^k(t))\mid k=1,\ldots,K_m^{\prime}\}$"
            "\n"
            r"with $R_m^k(t)\leq R_m^{\max}(t)$",
            "#e2f0d9",
        ),
    ]

    _draw_flowchart(6.6, figure_1, "figure-1", output_dir)
    _draw_flowchart(8.0, figure_2, "figure-2", output_dir)
    _draw_flowchart(8.0, figure_3, "figure-3", output_dir)


def plot_supply_curve(curve, reserve_demand, clearing_price, title, output_dir, filename):
    fig, ax = plt.subplots(figsize=(12, 7))
    _draw_step_curve(ax, curve["cumulative_capacity"], curve["prices"], "blue", "Traditional reserve")
    ax.axvline(reserve_demand, color="r", linestyle="--", lw=2.5, label=f"Reserve demand ({reserve_demand} MW)")
    ax.axhline(clearing_price, color="g", linestyle=":", lw=2.5, label=f"Clearing price ({clearing_price:.1f} CNY/MWh)")
    ax.plot(reserve_demand, clearing_price, "ro", markersize=10, label="Clearing point")
    ax.set_xlabel("Reserve Capacity (MW)", fontsize=DEFAULT_LABEL_SIZE, fontweight="bold")
    ax.set_ylabel("Price (CNY/MWh)", fontsize=DEFAULT_LABEL_SIZE, fontweight="bold")
    ax.legend(fontsize=DEFAULT_LEGEND_SIZE, loc="upper left")
    ax.grid(True, alpha=0.3)
    save_figure(fig, filename, output_dir)


def plot_individual_curves(curves_dict, title, output_dir, filename):
    n = min(len(curves_dict), 4)
    rows = 2 if n > 2 else 1
    cols = 2
    fig, axes = plt.subplots(rows, cols, figsize=(14, 5 * rows))
    if n <= 2:
        axes = [axes] if n == 1 else list(axes)
    else:
        axes = axes.flatten()
    colors = ["blue", "green", "red", "orange", "purple", "brown"]
    for idx, (name, curve) in enumerate(curves_dict.items()):
        if idx >= 4:
            break
        ax = axes[idx]
        _draw_step_curve(ax, curve["cumulative_capacity"], curve["prices"], colors[idx % len(colors)], name)
        ax.set_xlabel("Reserve Capacity (MW)", fontsize=DEFAULT_LABEL_SIZE, fontweight="bold")
        ax.set_ylabel("Price (CNY/MWh)", fontsize=DEFAULT_LABEL_SIZE, fontweight="bold")
        ax.legend(fontsize=DEFAULT_LEGEND_SIZE)
        ax.grid(True, alpha=0.3)
    plt.tight_layout()
    save_figure(fig, filename, output_dir)


def plot_market_supply_curve(individual_curves, total_curve, reserve_demand,
                             clearing_price, title, output_dir, filename,
                             y_max=None):
    fig, ax = plt.subplots(figsize=(14, 8))
    colors = {"CRVRC-1": "red", "CRVRC-2": "green", "CRVRC-3": "purple", "S1": "blue", "S2": "orange"}
    for name, curve in individual_curves.items():
        c = colors.get(name, "gray")
        _draw_step_curve(ax, curve["cumulative_capacity"], curve["prices"], c, name, lw=4.5, alpha=0.25)
    _draw_step_curve(ax, total_curve["cumulative_capacity"], total_curve["prices"], "black", "Total supply curve", lw=1.8, alpha=0.95)
    ax.axvline(reserve_demand, color="orange", linestyle="--", lw=2.5, label=f"Reserve demand ({reserve_demand} MW)")
    ax.axhline(clearing_price, color="brown", linestyle=":", lw=2.5, label=f"Clearing price ({clearing_price:.1f} CNY/MWh)")
    ax.plot(reserve_demand, clearing_price, "ko", markersize=12, label="Clearing point", zorder=5)
    ax.set_xlabel("Reserve Capacity (MW)", fontsize=DEFAULT_LABEL_SIZE, fontweight="bold")
    ax.set_ylabel("Price (CNY/MWh)", fontsize=DEFAULT_LABEL_SIZE, fontweight="bold")
    if y_max is not None:
        ax.set_ylim(0, y_max)
    ax.legend(fontsize=DEFAULT_LEGEND_SIZE, loc="upper left", ncol=2)
    ax.grid(True, alpha=0.3)
    save_figure(fig, filename, output_dir)


def plot_clearing_result(allocations, clearing_price, total_cost, title, output_dir, filename,
                         panel_labels=False):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    names = list(allocations.keys())
    capacities = [allocations[n]["capacity"] for n in names]
    colors = ["red", "green", "purple", "blue", "orange"][:len(names)]

    bars = ax1.bar(names, capacities, color=colors, edgecolor="black", lw=1.5, width=0.6)
    for bar, cap in zip(bars, capacities):
        if cap > 0.1:
            ax1.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1,
                     f"{cap:.1f} MW", ha="center", va="bottom", fontsize=DEFAULT_TEXT_SIZE, fontweight="bold")
    max_cap = max(capacities) if capacities else 0
    upper_limit = (int(np.ceil(max_cap / 10.0)) + 1) * 10 if max_cap > 0 else 10
    ax1.set_ylim(0, upper_limit)
    ax1.set_ylabel("Cleared Reserve Capacity (MW)", fontsize=DEFAULT_LABEL_SIZE, fontweight="bold")
    ax1.grid(axis="y", alpha=0.3)

    x = np.arange(len(names))
    width = 0.35
    costs = [allocations[n]["cost"] for n in names]
    revenues = [allocations[n]["capacity"] * clearing_price for n in names]
    ax2.bar(x - width / 2, costs, width, label="Cost", color="#ff9999", edgecolor="black", lw=1.5)
    ax2.bar(x + width / 2, revenues, width, label="Revenue", color="#66b3ff", edgecolor="black", lw=1.5)
    ax2.set_ylabel("Amount (CNY)", fontsize=DEFAULT_LABEL_SIZE, fontweight="bold")
    ax2.set_xticks(x)
    ax2.set_xticklabels(names, fontsize=DEFAULT_TICK_SIZE)
    ax2.legend(fontsize=DEFAULT_LEGEND_SIZE)
    ax2.grid(axis="y", alpha=0.3)

    # MDPI-style panel identifiers are placed below each panel, rather than
    # inside a plot, so that they remain visually distinct from chart content.
    plt.tight_layout(rect=(0, 0.07, 1, 1))
    if panel_labels:
        fig.text(0.25, 0.018, "(a)", ha="center", va="bottom",
                 fontsize=DEFAULT_LABEL_SIZE, fontweight="bold")
        fig.text(0.75, 0.018, "(b)", ha="center", va="bottom",
                 fontsize=DEFAULT_LABEL_SIZE, fontweight="bold")
    save_figure(fig, filename, output_dir)


def plot_cost_analysis(allocations, clearing_price, total_cost, reserve_demand,
                       title, output_dir, filename, y_max=None):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

    names = [n for n in allocations if allocations[n]["cost"] > 0]
    costs = [allocations[n]["cost"] for n in names]
    ax1.pie(costs, labels=names, autopct="%1.1f%%", startangle=90,
            textprops={"fontsize": DEFAULT_PIE_TEXT_SIZE})

    total_revenue = reserve_demand * clearing_price
    bars = ax2.bar(["Total cost", "Total revenue\n(uniform clearing price)"], [total_cost, total_revenue],
                   color=["#ff9999", "#66b3ff"], edgecolor="black", lw=1.5, width=0.5)
    for bar, val in zip(bars, [total_cost, total_revenue]):
        ax2.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 50,
                 f"{val:.2f} CNY", ha="center", va="bottom", fontsize=DEFAULT_TEXT_SIZE, fontweight="bold")
    if y_max is not None:
        ax2.set_ylim(0, y_max)
    ax2.set_ylabel("Amount (CNY)", fontsize=DEFAULT_LABEL_SIZE, fontweight="bold")
    ax2.grid(axis="y", alpha=0.3)

    # Keep the two panel identifiers below the figure panels, matching the
    # journal template's subfigure convention.
    plt.tight_layout(rect=(0, 0.07, 1, 1))
    fig.text(0.25, 0.018, "(a)", ha="center", va="bottom",
             fontsize=DEFAULT_LABEL_SIZE, fontweight="bold")
    fig.text(0.75, 0.018, "(b)", ha="center", va="bottom",
             fontsize=DEFAULT_LABEL_SIZE, fontweight="bold")
    save_figure(fig, filename, output_dir)
