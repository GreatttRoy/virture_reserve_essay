"""
绘图工具
"""
import os
import matplotlib.pyplot as plt
import matplotlib
import numpy as np


DEFAULT_TITLE_SIZE = 21
DEFAULT_LABEL_SIZE = 21
DEFAULT_LEGEND_SIZE = 21
DEFAULT_TEXT_SIZE = 21
DEFAULT_TICK_SIZE = 21
DEFAULT_PIE_TEXT_SIZE = 21


def setup_chinese_fonts():

    matplotlib.rcParams["font.sans-serif"] = ["SimHei", "Arial Unicode MS"]
    matplotlib.rcParams["axes.unicode_minus"] = False
    matplotlib.rcParams["font.size"] = DEFAULT_TEXT_SIZE
    matplotlib.rcParams["axes.titlesize"] = DEFAULT_TITLE_SIZE
    matplotlib.rcParams["axes.labelsize"] = DEFAULT_LABEL_SIZE
    matplotlib.rcParams["xtick.labelsize"] = DEFAULT_TICK_SIZE
    matplotlib.rcParams["ytick.labelsize"] = DEFAULT_TICK_SIZE
    matplotlib.rcParams["legend.fontsize"] = DEFAULT_LEGEND_SIZE
    matplotlib.rcParams["figure.titlesize"] = DEFAULT_TITLE_SIZE


def save_figure(fig, filename, output_dir, dpi=150):
    os.makedirs(output_dir, exist_ok=True)
    for fmt in ("png", "pdf"):
        path = os.path.join(output_dir, f"{filename}.{fmt}")
        fig.savefig(path, dpi=dpi if fmt == "png" else None, bbox_inches="tight")
    plt.close(fig)
    print(f"  已保存: {filename}.png/pdf")


def _draw_step_curve(ax, cum_cap, prices, color, label, lw=2.5, alpha=1.0):
    """绘制阶梯曲线"""
    for i in range(len(cum_cap) - 1):
        ax.plot([cum_cap[i], cum_cap[i + 1]], [prices[i + 1], prices[i + 1]],
                color=color, linewidth=lw, label=label if i == 0 else "", alpha=alpha)
        if i < len(cum_cap) - 2:
            ax.plot([cum_cap[i + 1], cum_cap[i + 1]], [prices[i + 1], prices[i + 2]],
                    color=color, linestyle="--", linewidth=lw * 0.6, alpha=alpha * 0.5)


def plot_supply_curve(curve, reserve_demand, clearing_price, title, output_dir, filename):
    """场景1：单一供应曲线 + 需求线 + 出清价格"""
    fig, ax = plt.subplots(figsize=(12, 7))
    _draw_step_curve(ax, curve["cumulative_capacity"], curve["prices"], "blue", "传统备用")
    ax.axvline(reserve_demand, color="r", linestyle="--", lw=2.5,
               label=f"备用需求 ({reserve_demand} MW)")
    ax.axhline(clearing_price, color="g", linestyle=":", lw=2.5,
               label=f"出清价格 ({clearing_price:.1f} 元/MWh)")
    ax.plot(reserve_demand, clearing_price, "ro", markersize=10, label="出清点")
    ax.set_xlabel("备用容量 (MW)", fontsize=DEFAULT_LABEL_SIZE, fontweight="bold")
    ax.set_ylabel("价格 (元/MWh)", fontsize=DEFAULT_LABEL_SIZE, fontweight="bold")
    ax.set_title(title, fontsize=DEFAULT_TITLE_SIZE, fontweight="bold")
    ax.legend(fontsize=DEFAULT_LEGEND_SIZE, loc="upper left")
    ax.grid(True, alpha=0.3)
    save_figure(fig, filename, output_dir)


def plot_individual_curves(curves_dict, title, output_dir, filename):
    """2x2 子图展示各组件量价曲线"""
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
        _draw_step_curve(ax, curve["cumulative_capacity"], curve["prices"],
                         colors[idx % len(colors)], name)
        ax.set_xlabel("备用容量 (MW)", fontsize=DEFAULT_LABEL_SIZE, fontweight="bold")
        ax.set_ylabel("价格 (元/MWh)", fontsize=DEFAULT_LABEL_SIZE, fontweight="bold")
        ax.set_title(f"{name} 量价曲线", fontsize=DEFAULT_LABEL_SIZE, fontweight="bold")
        ax.legend(fontsize=DEFAULT_LEGEND_SIZE)
        ax.grid(True, alpha=0.3)
    plt.tight_layout()
    save_figure(fig, filename, output_dir)


def plot_market_supply_curve(individual_curves, total_curve, reserve_demand,
                             clearing_price, title, output_dir, filename,
                             y_max=None):
    """叠加各方曲线（浅色）+ 总供应曲线（黑色）+ 出清标注"""
    fig, ax = plt.subplots(figsize=(14, 8))
    colors = {"CRVRC-1": "red", "CRVRC-2": "green", "CRVRC-3": "purple", "S1": "blue", "S2": "orange"}
    # 各方曲线（浅色背景）
    for name, curve in individual_curves.items():
        c = colors.get(name, "gray")
        _draw_step_curve(ax, curve["cumulative_capacity"], curve["prices"],
                         c, name, lw=4.5, alpha=0.25)
    # 总供应曲线
    _draw_step_curve(ax, total_curve["cumulative_capacity"], total_curve["prices"],
                     "black", "总供应曲线", lw=1.8, alpha=0.95)
    ax.axvline(reserve_demand, color="orange", linestyle="--", lw=2.5,
               label=f"备用需求 ({reserve_demand} MW)")
    ax.axhline(clearing_price, color="brown", linestyle=":", lw=2.5,
               label=f"出清价格 ({clearing_price:.1f} 元/MWh)")
    ax.plot(reserve_demand, clearing_price, "ko", markersize=12, label="出清点", zorder=5)
    ax.set_xlabel("备用容量 (MW)", fontsize=DEFAULT_LABEL_SIZE, fontweight="bold")
    ax.set_ylabel("价格 (元/MWh)", fontsize=DEFAULT_LABEL_SIZE, fontweight="bold")
    ax.set_title(title, fontsize=DEFAULT_TITLE_SIZE, fontweight="bold")
    if y_max is not None:
        ax.set_ylim(0, y_max)
    ax.legend(fontsize=DEFAULT_LEGEND_SIZE, loc="upper left", ncol=2)
    ax.grid(True, alpha=0.3)
    save_figure(fig, filename, output_dir)


def plot_clearing_result(allocations, clearing_price, total_cost, title, output_dir,
                         filename, revenue_overrides=None):
    """中标容量柱状图 + 成本/收益对比"""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    names = list(allocations.keys())
    capacities = [allocations[n]["capacity"] for n in names]
    colors = ["red", "green", "purple", "blue", "orange"][:len(names)]

    # 左图：中标容量
    bars = ax1.bar(names, capacities, color=colors, edgecolor="black", lw=1.5, width=0.6)
    for bar, cap in zip(bars, capacities):
        if cap > 0.1:
            ax1.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1,
                     f"{cap:.1f} MW", ha="center", va="bottom", fontsize=DEFAULT_TEXT_SIZE, fontweight="bold")
    max_cap = max(capacities) if capacities else 0
    upper_limit = (int(np.ceil(max_cap / 10.0)) + 1) * 10 if max_cap > 0 else 10
    ax1.set_ylim(0, upper_limit)
    ax1.set_ylabel("中标备用容量 (MW)", fontsize=DEFAULT_LABEL_SIZE, fontweight="bold")
    ax1.set_title("各供应商中标容量", fontsize=DEFAULT_TITLE_SIZE, fontweight="bold")
    ax1.grid(axis="y", alpha=0.3)

    # 右图：成本/收益对比
    x = np.arange(len(names))
    width = 0.35
    costs = [allocations[n]["cost"] for n in names]
    gross_revenues = [allocations[n]["capacity"] * clearing_price for n in names]
    if revenue_overrides is None:
        revenues = gross_revenues
    else:
        revenues = [revenue_overrides.get(n, gross_revenues[i]) for i, n in enumerate(names)]
    ax2.bar(x - width / 2, costs, width, label="成本", color="#ff9999", edgecolor="black", lw=1.5)
    ax2.bar(x + width / 2, revenues, width, label="收益", color="#66b3ff", edgecolor="black", lw=1.5)
    ax2.set_ylabel("金额 (元)", fontsize=DEFAULT_LABEL_SIZE, fontweight="bold")
    ax2.set_title(f"成本与收益对比\n总成本: {total_cost:.2f} 元", fontsize=DEFAULT_LABEL_SIZE, fontweight="bold")
    ax2.set_xticks(x)
    ax2.set_xticklabels(names, fontsize=DEFAULT_TICK_SIZE)
    ax2.legend(fontsize=DEFAULT_LEGEND_SIZE)
    ax2.grid(axis="y", alpha=0.3)

    plt.tight_layout()
    save_figure(fig, filename, output_dir)


def plot_cost_analysis(allocations, clearing_price, total_cost, reserve_demand,
                       title, output_dir, filename, y_max=None):
    """成本占比饼图 + 成本/收益柱状图（场景1专用）"""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

    # 左图：成本占比饼图
    names = [n for n in allocations if allocations[n]["cost"] > 0]
    costs = [allocations[n]["cost"] for n in names]
    ax1.pie(costs, labels=names, autopct="%1.1f%%", startangle=90,
            textprops={"fontsize": DEFAULT_PIE_TEXT_SIZE})
    ax1.set_title(f"各供应商成本占比\n总成本: {total_cost:.2f} 元", fontsize=DEFAULT_LABEL_SIZE, fontweight="bold")

    # 右图：总成本 vs 总收益
    total_revenue = reserve_demand * clearing_price
    bars = ax2.bar(["总成本", "总收益\n(统一出清价)"], [total_cost, total_revenue],
                   color=["#ff9999", "#66b3ff"], edgecolor="black", lw=1.5, width=0.5)
    for bar, val in zip(bars, [total_cost, total_revenue]):
        ax2.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 50,
                 f"{val:.2f} 元", ha="center", va="bottom", fontsize=DEFAULT_TEXT_SIZE, fontweight="bold")
    # 如果传入 y_max，则设置右图的纵轴上限（仅场景需要时传入）
    if y_max is not None:
        ax2.set_ylim(0, y_max)
    ax2.set_ylabel("金额 (元)", fontsize=DEFAULT_LABEL_SIZE, fontweight="bold")
    ax2.set_title(f"成本与收益对比\n出清价格: {clearing_price:.1f} 元/MWh",
                  fontsize=DEFAULT_LABEL_SIZE, fontweight="bold")
    ax2.grid(axis="y", alpha=0.3)

    plt.tight_layout()
    save_figure(fig, filename, output_dir)


def plot_baseline_verification(unit_label, periods, curves, dev_profile, dev_p95,
                               eps_star, output_dir, filename):
    """基线验证示意图：左图四条功率曲线，右图偏差率剖面与市场考核门槛"""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6.5))
    styles = {"基线估计": ("black", "--"), "调用前实测": ("green", "-"),
              "交付期间实测": ("red", "-"), "申报容量": ("blue", ":")}
    for name, values in curves.items():
        color, style = styles.get(name, ("gray", "-"))
        ax1.plot(periods, values, style, color=color, lw=2.5, label=name)
    ax1.set_xlabel("时段 (h)", fontsize=DEFAULT_LABEL_SIZE, fontweight="bold")
    ax1.set_ylabel("关口功率 (MW)", fontsize=DEFAULT_LABEL_SIZE, fontweight="bold")
    ax1.set_title(f"{unit_label}：基线、实测与申报容量",
                  fontsize=DEFAULT_LABEL_SIZE, fontweight="bold")
    ax1.legend(fontsize=DEFAULT_LEGEND_SIZE, loc="upper right")
    ax1.grid(True, alpha=0.3)

    ax2.bar(periods, dev_profile, color="#ff9999", edgecolor="black", lw=1.0,
            label="平均偏差率")
    ax2.plot(periods, dev_p95, "o-", color="darkred", lw=2.0, label="偏差率 95% 分位")
    ax2.axhline(eps_star, color="blue", linestyle="--", lw=2.5,
                label=f"市场预设 ε = {eps_star:.2%}")
    ax2.set_xlabel("时段 (h)", fontsize=DEFAULT_LABEL_SIZE, fontweight="bold")
    ax2.set_ylabel("偏差率", fontsize=DEFAULT_LABEL_SIZE, fontweight="bold")
    ax2.set_title("偏差率剖面与考核门槛", fontsize=DEFAULT_LABEL_SIZE, fontweight="bold")
    ax2.legend(fontsize=DEFAULT_LEGEND_SIZE)
    ax2.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    save_figure(fig, filename, output_dir)


def plot_epsilon_curve(grid, pass_rate, settle_ratio, eps_star, output_dir, filename):
    """合格率与平均结算比例随允许偏差比例变化，并标出市场预设门槛"""
    fig, ax = plt.subplots(figsize=(12, 7))
    ax.plot(grid, pass_rate, "-", color="red", lw=2.5, label="合格率")
    ax.plot(grid, settle_ratio, "-", color="blue", lw=2.5, label="平均结算容量比例")
    ax.axvline(eps_star, color="black", linestyle="--", lw=2.5,
               label=f"市场预设 ε = {eps_star:.2%}")
    ax.set_xlabel("允许偏差比例 ε", fontsize=DEFAULT_LABEL_SIZE, fontweight="bold")
    ax.set_ylabel("比例", fontsize=DEFAULT_LABEL_SIZE, fontweight="bold")
    ax.set_title("ε 与合格率、结算比例的关系", fontsize=DEFAULT_TITLE_SIZE, fontweight="bold")
    ax.set_ylim(0, 1.05)
    ax.legend(fontsize=DEFAULT_LEGEND_SIZE, loc="lower right")
    ax.grid(True, alpha=0.3)
    save_figure(fig, filename, output_dir)
