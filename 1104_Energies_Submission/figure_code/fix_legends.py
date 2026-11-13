from pathlib import Path
import matplotlib
matplotlib.use("Agg")
ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parents[1] / "figures"
def figure_path(n): return OUT / f"figure_{n:02d}.pdf"

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# 源结果按资源所在地归集；报价成本与备用采购结算费用不同。
costs = pd.read_csv(ROOT / "outputs/paper_figures/edited/figure_03_cost_data/regional_costs.csv")
plt.rcParams.update({"font.family":"DejaVu Sans", "font.size":8, "axes.labelsize":8,
                     "xtick.labelsize":7, "ytick.labelsize":7, "axes.titlesize":9})
fig, axes = plt.subplots(1, 3, figsize=(18.46/2.54, 3.0), layout="constrained")
components = [("energy_cost", "Energy", "#4477AA"),
              ("up_reserve_cost", "Upward reserve", "#EE7733"),
              ("down_reserve_cost", "Downward reserve", "#228833")]
for ax, area in zip(axes[:2], (1, 2)):
    frame = costs[costs.area == area].set_index("scheme").loc[["S1", "S2"]]
    bottom = np.zeros(2)
    for col, label, color in components:
        values = frame[col].to_numpy()
        ax.bar(["S1", "S2"], values, bottom=bottom, color=color, label=label, width=.55)
        bottom += values
    if not np.allclose(bottom, frame.total_cost.to_numpy()):
        raise ValueError(f"Area {area} cost components do not sum to total")
    for x, val in enumerate(bottom):
        ax.annotate(f"{val:,.0f}", (x, val), xytext=(0, 4), textcoords="offset points", ha="center", fontsize=7)
    ax.set_title(f"({chr(96+area)}) Area {area}", loc="left")
    ax.set_ylim(0, max(bottom)*1.65)
    ax.set_ylabel("Joint clearing cost (CNY)")
    ax.legend(loc="upper center", fontsize=7, frameon=True, fancybox=False,
              framealpha=1, edgecolor="#555555")
    ax.grid(axis="y", alpha=.2); ax.set_axisbelow(True)
ax = axes[2]
totals = costs.groupby("scheme").total_cost.sum().loc[["S1", "S2"]]
for scheme, value, color in zip(["S1", "S2"], totals, ["#4C566A", "#00A6A6"]):
    ax.bar(scheme, value, color=color, width=.55, label=scheme)
for x, val in enumerate(totals):
    ax.annotate(f"{val:,.0f}", (x, val), xytext=(0, 4), textcoords="offset points", ha="center", fontsize=7)
ax.set_title("(c) Total system", loc="left")
ax.set_ylabel("Joint clearing cost (CNY)")
ax.set_ylim(0, totals.max()*1.65)
ax.legend(loc="upper center", ncol=2, fontsize=7, frameon=True, fancybox=False, framealpha=1, edgecolor="#555555")
ax.grid(axis="y", alpha=.2); ax.set_axisbelow(True)
fig.savefig(figure_path(4), dpi=300)
plt.show()
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# 源图的公共场景：区域 1 正偏差上限、区域 2 负偏差下限。
data_dir = ROOT / "outputs/paper_figures/edited/figure_05_data"
lines = pd.read_csv(data_dir / "figure_1_selected_scenario_ties.csv")
section = pd.read_csv(data_dir / "figure_1_selected_scenario_section.csv").set_index("scheme")
if not np.allclose(section.base_tie_mw + section.reserve_increment_mw, section.actual_tie_mw, atol=1e-6):
    raise ValueError("Section flow decomposition does not balance")
plt.rcParams.update({"font.family":"DejaVu Sans", "font.size":8, "axes.labelsize":8,
                     "xtick.labelsize":7, "ytick.labelsize":7, "axes.titlesize":9})
fig, axes = plt.subplots(2, 1, figsize=(13.86/2.54, 6.4), layout="constrained")
ties = ["5-6","7-9","4-9"]; x=np.arange(3); width=.18
scheme_colors = {"S1":"#4C566A", "S2":"#00A6A6"}
for j, scheme in enumerate(("S1","S2")):
    t=lines[lines.scheme==scheme].set_index("line").loc[ties]; col=scheme_colors[scheme]
    axes[0].bar(x+(2*j-1.5)*width,t.base_flow_mw,width=width,color=col,alpha=.45,label=f"{scheme}: baseline")
    axes[0].bar(x+(2*j-.5)*width,t.flow_mw,width=width,color=col,label=f"{scheme}: after response")
for i, line in enumerate(ties):
    r=lines[lines.line==line].iloc[0]
    axes[0].hlines([r.lower_mw,r.upper_mw],i-.45,i+.45,color="#CC3311",ls="--",lw=1,
                   label="Line limits" if i==0 else None)
axes[0].set(xticks=x,xticklabels=ties,xlabel="Tie line (Area 1 → Area 2)",ylabel="Active power flow (MW)",ylim=(-70,125))
axes[0].set_title("(a) Tie-line flows",loc="left")
axes[0].legend(loc="upper center",ncol=3,fontsize=6.5,frameon=True,fancybox=False,framealpha=1,edgecolor="#555555")
for i,scheme in enumerate(("S1","S2")):
    row=section.loc[scheme];base=float(row.base_tie_mw);inc=float(row.reserve_increment_mw);actual=float(row.actual_tie_mw)
    axes[1].bar(i,base,color=scheme_colors[scheme],width=.45,alpha=.45,label=f"{scheme}: baseline")
    axes[1].bar(i,inc,bottom=base,color=scheme_colors[scheme],width=.45,hatch="///",label=f"{scheme}: response increment")
    axes[1].scatter(i,actual,color="black",s=15,zorder=4,label="After response" if i==0 else None)
    axes[1].annotate(f"{base:.1f} + {inc:.1f} = {actual:.1f}",(i,max(base,actual)),xytext=(0,5),
                     textcoords="offset points",ha="center",fontsize=7)
axes[1].set(xticks=[0,1],xticklabels=["S1","S2"],ylabel="Net section transfer (MW)",ylim=(0,220))
axes[1].set_title("(b) Section transfer decomposition",loc="left")
axes[1].legend(loc="upper center",ncol=3,fontsize=6.5,frameon=True,fancybox=False,framealpha=1,edgecolor="#555555")
for ax in axes: ax.grid(axis="y",alpha=.2);ax.set_axisbelow(True)
fig.savefig(figure_path(9),dpi=300)
plt.show()