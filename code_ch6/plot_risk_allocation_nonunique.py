"""Show that equal-cost bounded CVaR schedules can split member revenue differently."""
import json

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .analyze_risk_degeneracy import metrics
from .common import FIGURES, RESULTS, Progress, sha256, write_csv


RUNS = ("risk_0p005", "risk_0p005_focus2_d3p5")
LABELS = ("原始可行调度", "同口径重求解调度")


def main():
    progress=Progress(4,"CVaR同成本分账诊断图")
    status=[]
    for run in RUNS:
        path=RESULTS/f"{run}_status.json"
        item=json.loads(path.read_text(encoding="utf-8"))
        audit=json.loads((RESULTS/f"{run}_robust_box_audit.json").read_text(encoding="utf-8"))
        if (not item.get("exports_complete") or item.get("SCED_status")!=2
                or item.get("sensitivity_changes")!={"risk_limit_fraction":.005,"reserve_demand_factor":3.5}
                or audit.get("status")!="PASS"):
            raise ValueError(f"{run}: incomplete or incomparable audited market run")
        status.append(item)
    if any(status[0][key]!=status[1][key] for key in ("offer_sha256","task_samples_sha256","risk_manifest_sha256")):
        raise ValueError("Compared cases have different input provenance")
    measures=[metrics(run) for run in RUNS]
    for key,tol in (("SCED_objective_CNY",1e-4),("reserve_MWh",1e-6),
                    ("empirical_CVaR90_loss_tasks",1e-4)):
        if abs(measures[0][key]-measures[1][key])>tol:
            raise ValueError(f"Compared schedules differ in {key}")
    progress.step("同一任务、报价、风险与备用需求；成本/备用/CVaR相同")
    rows=[]
    for run,label in zip(RUNS,LABELS):
        table=pd.read_csv(RESULTS/f"{run}_member_economics.csv")
        if set(table.consortium)!={"CRVRC-1","CRVRC-2","CRVRC-3"}:
            raise ValueError(f"{run}: incomplete member economics")
        for row in table.itertuples():
            rows.append(dict(run_id=run,solution_label=label,consortium=row.consortium,
                             DCO_income_CNY=row.DCO_income,
                             DCO_increment_over_DR_CNY=row.DCO_increment_over_DR,
                             GO_income_CNY=row.GO_income,
                             GO_profit_bid_proxy_CNY=row.GO_profit_using_bid_cost_proxy,
                             combined_profit_before_DR_CNY=row.combined_profit_before_DR))
    path=RESULTS/"risk_0p005_equal_cost_member_allocation.csv"
    write_csv(path,rows)
    path.write_bytes(path.read_bytes().replace(b"\r\n",b"\n"))
    progress.step("保存两份调度的三家成员分账")

    plt.rcParams["font.sans-serif"]=["Arial Unicode MS","PingFang SC","DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"]=False
    fig,axes=plt.subplots(1,2,figsize=(10.5,4.5))
    centers=["CRVRC-1","CRVRC-2"]
    x=np.arange(len(centers)); width=.34
    colors=["#19647e","#d98731"]
    columns=["DCO_increment_over_DR_CNY","GO_profit_bid_proxy_CNY"]
    titles=["数据中心：联合备用净收益减独立DR收益","配套机组：按报价代理成本计算的利润"]
    for ax,col,title in zip(axes,columns,titles):
        for j,(run,label) in enumerate(zip(RUNS,LABELS)):
            frame=pd.DataFrame(rows).query("run_id == @run").set_index("consortium")
            vals=frame.loc[centers,col].to_numpy(dtype=float)
            bars=ax.bar(x+(j-.5)*width,vals,width,color=colors[j],label=label)
            for bar,val in zip(bars,vals):
                if abs(val)>1:
                    ax.annotate(f"{val:+,.0f}",(bar.get_x()+bar.get_width()/2,val),
                                xytext=(0,4 if val>=0 else -4),textcoords="offset points",
                                ha="center",va="bottom" if val>=0 else "top",fontsize=8)
        ax.axhline(0,color="#657681",linewidth=.9)
        ax.set(xticks=x,xticklabels=centers,title=title,ylabel="元")
        ax.grid(axis="y",color="#e0e6eb",linewidth=.7)
        ax.set_axisbelow(True)
        ax.spines[["top","right"]].set_visible(False)
    axes[0].legend(frameon=False,fontsize=8,loc="lower left")
    fig.text(.5,.025,"两次调度采购目标均为394.76万元、备用均为45 MWh、经验CVaR均为7.32万任务；CRVRC-3未中标，两次SCUC均未证明全局最优。",
             ha="center",fontsize=9,color="#536271")
    fig.tight_layout(rect=[0,.07,1,1])
    FIGURES.mkdir(parents=True,exist_ok=True)
    png=FIGURES/"risk_0p005_member_allocation_nonunique.png"
    pdf=FIGURES/"risk_0p005_member_allocation_nonunique.pdf"
    fig.savefig(png,dpi=180,bbox_inches="tight")
    fig.savefig(pdf,bbox_inches="tight")
    plt.close(fig)
    progress.step("保存带符号和数值标注的PNG/PDF")
    manifest=FIGURES/"risk_0p005_member_allocation_nonunique_manifest.csv"
    sources=[path,png,pdf]
    for run in RUNS:
        sources += [RESULTS/f"{run}_{suffix}" for suffix in
                    ("status.json","member_economics.csv","robust_box_audit.json")]
    write_csv(manifest,[dict(file=str(p.relative_to(RESULTS.parent.parent)),sha256=sha256(p)) for p in sources])
    manifest.write_bytes(manifest.read_bytes().replace(b"\r\n",b"\n"))
    progress.step("保存图表与来源哈希")


if __name__=="__main__":
    main()
