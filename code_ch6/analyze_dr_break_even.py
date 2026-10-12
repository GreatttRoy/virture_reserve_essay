"""Ex-post DCO/DR compensation break-even prices for audited market dispatches."""
import json

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .common import FIGURES, RESULTS, ROOT, Progress, sha256, write_csv


CASES=('S2_d3p5','diag_demand3p5_fixed')
DT=.25


def main():
    progress=Progress(6,'固定出清下的DR补偿临界价')
    dr_path=RESULTS/'DR_pool_metrics.csv'
    trajectory_path=RESULTS/'DR_pool_trajectory.csv'
    settings_path=ROOT/'code_ch6/market_research_settings.json'
    settings=json.loads(settings_path.read_text(encoding='utf-8'))
    price=float(settings['DR_down_price_CNY_MWh'])
    if price<=0 or settings['DR_up_price_CNY_MWh']!=0:
        raise RuntimeError('Single positive down-price scaling assumption is not met')
    paid=set(settings['DR_paid_periods'])
    dr=pd.read_csv(dr_path).set_index('consortium')
    trajectory=pd.read_csv(trajectory_path)
    nominal=trajectory[(trajectory['sample']==0)&trajectory.t.isin(paid)]
    energy=(nominal.groupby('consortium').DR_down_MW.sum()*DT).to_dict()
    for member,value in energy.items():
        if (abs(value*price-float(dr.loc[member,'income_nominal_CNY']))>1e-5
                or float(dr.loc[member,'compensation_CNY_MWh'])!=price):
            raise RuntimeError(f'{member}: DR income does not match nominal event energy')
    progress.step('独立DR名义下调电量与200元/MWh收入逐池对账')
    rows=[];sources=[dr_path,trajectory_path,settings_path]
    for tag in CASES:
        status_path=RESULTS/f'{tag}_status.json'
        audit_path=RESULTS/f'{tag}_independent_audit.json'
        robust_path=RESULTS/f'{tag}_robust_box_audit.json'
        economy_path=RESULTS/f'{tag}_member_economics.csv'
        reserve_path=RESULTS/f'{tag}_reserve.csv'
        status=json.loads(status_path.read_text(encoding='utf-8'))
        audit=json.loads(audit_path.read_text(encoding='utf-8'))
        robust=json.loads(robust_path.read_text(encoding='utf-8'))
        if (status.get('SCED_status')!=2 or not status.get('exports_complete')
                or audit.get('status')!='PASS' or robust.get('status')!='PASS'
                or status.get('sensitivity_changes',{}).get('reserve_demand_factor')!=3.5
                or status.get('dr_metrics_sha256')!=sha256(dr_path)):
            # Historical S3 status predates the explicit DR input hash; its
            # economics CSV and independently audited task inputs are checked below.
            if not (tag=='diag_demand3p5_fixed' and status.get('SCED_status')==2
                    and audit.get('status')=='PASS' and robust.get('status')=='PASS'
                    and status.get('sensitivity_changes',{}).get('reserve_demand_factor')==3.5):
                raise RuntimeError(f'{tag}: source audit or DR input mismatch')
        econ=pd.read_csv(economy_path).set_index('consortium')
        reserve=pd.read_csv(reserve_path)
        awards=(reserve.groupby('consortium').quantity_MW.sum()*DT).to_dict()
        for member,item in econ.iterrows():
            outside=float(dr.loc[member,'income_nominal_CNY'])
            dco=float(item.DCO_net_before_opportunity)
            if (abs(float(item.DR_outside_option_CNY)-outside)>1e-5
                    or abs(dco-outside-float(item.DCO_increment_over_DR))>1e-5):
                raise RuntimeError(f'{tag}/{member}: member and DR settlement disagree')
            awarded=float(awards.get(member,0.))
            threshold=(dco/energy[member] if awarded>1e-6 and energy[member]>0 else float('nan'))
            rows.append(dict(run_id=tag,consortium=member,virtual_reserve_MWh=awarded,
                             DR_event_down_MWh=energy[member],base_DR_price_CNY_MWh=price,
                             base_DR_income_CNY=outside,DCO_net_CNY=dco,
                             GO_bid_proxy_profit_CNY=float(item.GO_profit_using_bid_cost_proxy),
                             break_even_DR_price_CNY_MWh=threshold,
                             interpretation=('NO_VIRTUAL_AWARD' if awarded<=1e-6 else
                                             'FIXED_MARKET_EX_POST_ONLY')))
        sources.extend([status_path,audit_path,robust_path,economy_path,reserve_path])
        progress.step(f'{tag}：三家成员收益和备用中标量已对账')
    out=RESULTS/'DR_price_break_even_fixed_market.csv'
    write_csv(out,rows)
    progress.step('保存逐成员临界价与双边参与条件CSV')

    plot=pd.DataFrame(rows)
    plot=plot[plot.virtual_reserve_MWh>1e-6]
    plt.rcParams['font.sans-serif']=['Arial Unicode MS','PingFang SC','DejaVu Sans']
    plt.rcParams['axes.unicode_minus']=False
    fig,ax=plt.subplots(figsize=(9.2,4.7))
    members=['CRVRC-1','CRVRC-2']
    y=np.arange(len(members));width=.32
    colors={'S2_d3p5':'#9e77a4','diag_demand3p5_fixed':'#19647e'}
    for j,tag in enumerate(CASES):
        subset=plot[plot.run_id==tag].set_index('consortium').loc[members]
        ys=y+(-width/2 if j==0 else width/2)
        ax.barh(ys,subset.break_even_DR_price_CNY_MWh,width,
                label='窄带宽S2' if j==0 else '宽带宽S3',
                color=colors[tag],hatch='///' if j==0 else None,zorder=3)
        for yy,row in zip(ys,subset.itertuples()):
            ax.text(row.break_even_DR_price_CNY_MWh+3,yy,
                    f'{row.break_even_DR_price_CNY_MWh:.1f}  '
                    +('机组代理亏损' if row.GO_bid_proxy_profit_CNY<0 else '机组代理盈余'),
                    va='center',fontsize=9)
    ax.axvline(price,color='#c77932',lw=1.5,ls='--',label='基准DR补偿200元/MWh')
    ax.set_yticks(y,members)
    ax.invert_yaxis()
    ax.set_xlim(0,280)
    ax.set_xlabel('固定出清下数据中心与独立DR收益相等的补偿价 / 元/MWh')
    ax.set_title('DR补偿低于临界价时，数据中心才可能偏好该份虚拟备用调度')
    ax.grid(axis='x',color='#e1e7eb',zorder=0)
    ax.legend(loc='lower right',fontsize=9)
    ax.spines[['top','right']].set_visible(False)
    fig.text(.5,.035,'临界价=已导出DCO净收益÷独立DR名义下调电量；若改变DR补偿，须重算报价与市场出清。'
             'S2配套机组在报价成本代理下仍亏损。',ha='center',fontsize=8.7,color='#536270')
    fig.tight_layout(rect=(0,.08,1,1))
    FIGURES.mkdir(parents=True,exist_ok=True)
    png=FIGURES/'DR_price_break_even_fixed_market.png'
    pdf=FIGURES/'DR_price_break_even_fixed_market.pdf'
    fig.savefig(png,dpi=190);fig.savefig(pdf);plt.close(fig)
    progress.step('保存临界价PNG/PDF并标出机组代理亏损')
    manifest=FIGURES/'DR_price_break_even_fixed_market_manifest.csv'
    write_csv(manifest,[dict(path=str(path.relative_to(ROOT)),sha256=sha256(path))
                        for path in [*sources,out,png,pdf]])
    progress.step('保存全部输入及图表哈希')


if __name__=='__main__':
    main()
