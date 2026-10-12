"""Explain observed member entry with sourced GO quotes and cleared prices."""
import json

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .common import FIGURES, RESULTS, Progress, sha256, write_csv


def main():
    progress=Progress(4,"三联合体进入门槛诊断")
    tag="diag_demand3p5_fixed"
    status=json.loads((RESULTS/f"{tag}_status.json").read_text(encoding="utf-8"))
    audit=json.loads((RESULTS/f"{tag}_robust_box_audit.json").read_text(encoding="utf-8"))
    if not status.get("exports_complete") or status.get("SCED_status")!=2 or audit.get("status")!="PASS":
        raise ValueError("A completed, audited high-demand market is required")
    generators=json.loads((RESULTS/"calibrated_generator_candidates.json").read_text(encoding="utf-8"))
    sources=pd.read_csv(RESULTS/"generator_source_Cai_A1_A2.csv").set_index("source_generator")
    offers=pd.read_csv(RESULTS/"DCO_offer_candidates.csv")
    prices=pd.read_csv(RESULTS/f"{tag}_prices.csv")
    reserve=pd.read_csv(RESULTS/f"{tag}_reserve.csv")
    members=pd.read_csv(RESULTS/f"{tag}_member_economics.csv").set_index("consortium")
    active=prices[(prices.region==3)&(prices.direction=="up")&prices.t.between(40,47)]
    if len(active)!=8 or active.t.nunique()!=8:
        raise ValueError("Incomplete virtual-reserve service-window price")
    price_low=float(active.price_CNY_MWh.min());price_high=float(active.price_CNY_MWh.max())
    progress.step("核对区域3服务时窗逐时正备用价格")
    rows=[]
    for pool in ("CRVRC-1","CRVRC-2","CRVRC-3"):
        units=[g for g in generators if g['consortium']==pool]
        if len(units)!=1:
            raise ValueError(f"{pool}: expected one paired generator")
        unit=units[0];source=sources.loc[unit['name']]
        go_quote=float(unit['reserve_up_price'])
        if abs(go_quote-float(source.load_reserve_price_CNY_MWh))>1e-9:
            raise ValueError(f"{pool}: GO quote no longer matches the cited source table")
        group=offers[offers.consortium==pool]
        awarded=reserve[reserve.consortium==pool]
        rows.append(dict(consortium=pool,GO_generator=unit['name'],
                         GO_up_quote_CNY_MWh=go_quote,
                         observed_price_min_CNY_MWh=price_low,
                         observed_price_max_CNY_MWh=price_high,
                         GO_quote_above_observed_max_CNY_MWh=max(0.,go_quote-price_high),
                         DCO_offer_count=len(group),DCO_median_quote_CNY_MWh=float(group.price.median()),
                         GO_paired_offer_capacity_MW=.5*float(unit['pmax']),
                         virtual_reserve_award_MWh=float(awarded.quantity_MW.sum()*.25),
                         DCO_increment_over_DR_CNY=float(members.loc[pool,'DCO_increment_over_DR']),
                         GO_profit_bid_proxy_CNY=float(members.loc[pool,'GO_profit_using_bid_cost_proxy']),
                         interpretation="OBSERVED_MARKET_DIAGNOSTIC_NOT_COUNTERFACTUAL"))
    path=RESULTS/"member_entry_quote_price_diagnostic.csv"
    write_csv(path,rows)
    path.write_bytes(path.read_bytes().replace(b"\r\n",b"\n"))
    progress.step("按联合体保存来源报价、观察价与中标量")

    plt.rcParams["font.sans-serif"]=["Arial Unicode MS","PingFang SC","DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"]=False
    fig,axes=plt.subplots(1,2,figsize=(9.8,4.2),gridspec_kw={"width_ratios":[1.2,1]})
    x=np.arange(3);go=np.array([r["GO_up_quote_CNY_MWh"] for r in rows])
    axes[0].axhspan(price_low,price_high,color="#dce9ed",label=f"观察到的区域3价格 {price_low:.0f}—{price_high:.0f}")
    axes[0].bar(x,go,color=["#19647e","#398aa3","#d98731"],width=.55,zorder=3)
    for xx,value in zip(x,go):axes[0].text(xx,value+5,f"{value:.0f}",ha="center",fontsize=10)
    axes[0].set(xticks=x,xticklabels=[r["consortium"] for r in rows],ylim=(0,355),
                ylabel="正备用报价 / 元·MWh⁻¹",title="配套机组报价与已出清价格")
    axes[0].legend(frameon=False,loc="upper left",fontsize=8)
    awards=np.array([r["virtual_reserve_award_MWh"] for r in rows])
    axes[1].bar(x,awards,color=["#19647e","#398aa3","#d98731"],width=.55)
    for xx,value in zip(x,awards):axes[1].text(xx,value+1,f"{value:g}",ha="center",fontsize=10)
    axes[1].set(xticks=x,xticklabels=[r["consortium"] for r in rows],ylim=(0,45),
                ylabel="已中标虚拟备用 / MWh",title="同一工况的实际中标量")
    for ax in axes:
        ax.grid(axis="y",color="#e0e6eb",linewidth=.7)
        ax.set_axisbelow(True)
        ax.spines[["top","right"]].set_visible(False)
    fig.text(.5,.025,"报价来自原机组参数表；价格为既定三成员出清结果。A5高报价提示竞争劣势，不证明改参后的反事实中标。",
             ha="center",fontsize=9,color="#536271")
    fig.tight_layout(rect=[0,.07,1,1])
    FIGURES.mkdir(parents=True,exist_ok=True)
    png=FIGURES/"member_entry_quote_price_diagnostic.png"
    pdf=FIGURES/"member_entry_quote_price_diagnostic.pdf"
    fig.savefig(png,dpi=180,bbox_inches="tight")
    fig.savefig(pdf,bbox_inches="tight")
    plt.close(fig)
    progress.step("保存已观察出清与报价对照PNG/PDF")
    manifest=FIGURES/"member_entry_quote_price_diagnostic_manifest.csv"
    sources_to_hash=[path,png,pdf,RESULTS/"generator_source_Cai_A1_A2.csv",
                     RESULTS/"calibrated_generator_candidates.json",RESULTS/"DCO_offer_candidates.csv",
                     RESULTS/f"{tag}_status.json",RESULTS/f"{tag}_robust_box_audit.json",
                     RESULTS/f"{tag}_prices.csv",RESULTS/f"{tag}_reserve.csv",
                     RESULTS/f"{tag}_member_economics.csv"]
    write_csv(manifest,[dict(file=str(p.relative_to(RESULTS.parent.parent)),sha256=sha256(p)) for p in sources_to_hash])
    manifest.write_bytes(manifest.read_bytes().replace(b"\r\n",b"\n"))
    progress.step("保存图表来源哈希")


if __name__=="__main__":main()
