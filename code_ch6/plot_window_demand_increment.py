"""Audited service-window demand contrast with explicit procurement bounds."""
import json

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .common import FIGURES, RESULTS, Progress, sha256, write_csv


RUNS=(("diag_demand3p5_fixed",0.),("demand_window_plus5_fixedstart",5.))


def main():
    progress=Progress(5,"服务时窗备用需求对照图")
    records=[];sources=[]
    generator_regions={g['name']:g['region'] for g in
                       json.loads((RESULTS/"calibrated_generator_candidates.json").read_text(encoding="utf-8"))}
    sources.append(RESULTS/"calibrated_generator_candidates.json")
    for tag,extra in RUNS:
        status_path=RESULTS/f"{tag}_status.json"
        status=json.loads(status_path.read_text(encoding="utf-8"))
        audit_path=RESULTS/f"{tag}_independent_audit.json"
        robust_path=RESULTS/f"{tag}_robust_box_audit.json"
        if (not status.get("exports_complete") or status.get("SCED_status")!=2
                or json.loads(audit_path.read_text(encoding="utf-8")).get("status")!="PASS"
                or json.loads(robust_path.read_text(encoding="utf-8")).get("status")!="PASS"):
            raise ValueError(f"{tag}: incomplete audited market")
        if status.get("sensitivity_changes",{}).get("reserve_demand_factor")!=3.5:
            raise ValueError("The baseline demand factor differs")
        if status.get("sensitivity_changes",{}).get("service_window_reserve_extra_MW",0)!=extra:
            raise ValueError("The service-window demand change differs")
        reserve_path=RESULTS/f"{tag}_reserve.csv"
        dispatch_path=RESULTS/f"{tag}_dispatch.csv"
        member_path=RESULTS/f"{tag}_member_economics.csv"
        reserve_rows=pd.read_csv(reserve_path)
        reserve=reserve_rows.groupby("consortium").quantity_MW.sum()*.25
        dispatch=pd.read_csv(dispatch_path)
        direct=dispatch[dispatch.generator.map(generator_regions)==3].groupby("t").up.sum()
        virtual=reserve_rows.groupby("t").quantity_MW.sum()
        expected=122.5+extra
        max_service_balance=max(abs(float(direct.loc[t]+virtual.loc[t])-expected) for t in range(40,48))
        if max_service_balance>1e-5:
            raise ValueError(f"{tag}: service-window source reserve balance differs by {max_service_balance}")
        members=pd.read_csv(member_path).set_index("consortium")
        for pool in ("CRVRC-1","CRVRC-2","CRVRC-3"):
            records.append(dict(run_id=tag,service_window_extra_MW=extra,consortium=pool,
                                virtual_reserve_MWh=float(reserve.loc[pool]),
                                DCO_increment_over_DR_CNY=float(members.loc[pool,"DCO_increment_over_DR"]),
                                GO_profit_bid_proxy_CNY=float(members.loc[pool,"GO_profit_using_bid_cost_proxy"]),
                                service_window_region3_requirement_MW=expected,
                                max_service_window_reserve_balance_error_MW=max_service_balance,
                                SCED_objective_CNY=float(status["SCED_objective_CNY"]),
                                SCUC_best_bound_CNY=float(status.get("best_bound_CNY") or status["SCED_objective_CNY"]),
                                SCUC_gap=float(status["gap"])))
        sources += [status_path,audit_path,robust_path,reserve_path,dispatch_path,member_path]
        progress.step(f"额外需求 {extra:g} MW：核对三联合体备用、成员激励与求解界")
    path=RESULTS/"service_window_demand_increment_metrics.csv"
    write_csv(path,records)
    path.write_bytes(path.read_bytes().replace(b"\r\n",b"\n"))
    progress.step("保存CSV对照指标")
    plt.rcParams["font.sans-serif"]=["Arial Unicode MS","PingFang SC","DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"]=False
    fig,axes=plt.subplots(1,3,figsize=(12.5,4.2),gridspec_kw={"width_ratios":[1,1.15,1]})
    pools=["CRVRC-1","CRVRC-2","CRVRC-3"]
    colors=["#19647e","#d98731"]
    labels=["原需求","服务时窗+5 MW"]
    x=np.arange(3);width=.34
    table=pd.DataFrame(records)
    for i,(tag,_) in enumerate(RUNS):
        frame=table[table.run_id==tag].set_index("consortium").loc[pools]
        for ax,column in zip(axes[:2],["virtual_reserve_MWh","DCO_increment_over_DR_CNY"]):
            vals=frame[column].to_numpy()
            bars=ax.bar(x+(i-.5)*width,vals,width,color=colors[i],label=labels[i])
            for bar,val in zip(bars,vals):
                ax.annotate(f"{val:g}" if column=="virtual_reserve_MWh" else f"{val:+,.0f}",
                            (bar.get_x()+bar.get_width()/2,val),
                            xytext=(0,4 if val>=0 else -4),textcoords="offset points",
                            ha="center",va="bottom" if val>=0 else "top",fontsize=8)
    axes[0].set(xticks=x,xticklabels=pools,title="联合体中标备用",ylabel="MWh",ylim=(0,45))
    axes[1].axhline(0,color="#657681",lw=.9)
    axes[1].set(xticks=x,xticklabels=pools,title="数据中心净收益减独立DR",ylabel="元",ylim=(-4200,1100))
    axes[0].legend(frameon=False,fontsize=8,loc="upper right")
    ax=axes[2]
    for i,(tag,_) in enumerate(RUNS):
        frame=table[table.run_id==tag].iloc[0]
        lo=frame.SCUC_best_bound_CNY/1e6;hi=frame.SCED_objective_CNY/1e6
        ax.plot([lo,hi],[i,i],lw=9,color=colors[i],alpha=.45,solid_capstyle="round")
        ax.scatter([hi],[i],color=colors[i],s=65,zorder=3)
        ax.text(hi,i+.13,f"{hi:.4f}",ha="right",fontsize=8)
    ax.set(xlim=(3.943,3.952),ylim=(-.5,1.55),yticks=[0,1],yticklabels=labels,
           xlabel="采购目标 / 百万元",title="已证明的最优性区间")
    for axis in axes:
        axis.grid(axis="y",color="#e0e6eb",linewidth=.7)
        axis.set_axisbelow(True)
        axis.spines[["top","right"]].set_visible(False)
    fig.text(.5,.02,"仅时段40—47增加区域3正备用需求；+5 MW工况间隙0.1436%，成本区间重叠，不判定最优成本方向。",
             ha="center",fontsize=9,color="#536271")
    fig.tight_layout(rect=[0,.07,1,1])
    FIGURES.mkdir(parents=True,exist_ok=True)
    png=FIGURES/"service_window_demand_increment.png"
    pdf=FIGURES/"service_window_demand_increment.pdf"
    fig.savefig(png,dpi=180,bbox_inches="tight")
    fig.savefig(pdf,bbox_inches="tight")
    plt.close(fig)
    progress.step("保存明确展示中标、激励及最优界的PNG/PDF")
    manifest=FIGURES/"service_window_demand_increment_manifest.csv"
    write_csv(manifest,[dict(file=str(src.relative_to(RESULTS.parent.parent)),sha256=sha256(src))
                        for src in [*sources,path,png,pdf]])
    manifest.write_bytes(manifest.read_bytes().replace(b"\r\n",b"\n"))
    progress.step("保存全部来源哈希")


if __name__=="__main__":main()
