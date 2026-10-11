"""Separate procurement savings, settlement transfers, and operating-cost proxy."""
import matplotlib.pyplot as plt
import pandas as pd

from .common import FIGURES, RESULTS, Progress, sha256, write_csv


def main():
    progress=Progress(3,'市场效率三种口径对照图')
    source=RESULTS/'membership_cost_decomposition.csv'
    upstream=RESULTS/'membership_cost_decomposition_manifest.csv'
    manifest=pd.read_csv(upstream).set_index('file').sha256.to_dict()
    if manifest.get(source.name)!=sha256(source):
        raise RuntimeError('Upstream cost and settlement analysis changed')
    rows=pd.read_csv(source).set_index('run_id')
    if not {'members_none_d3p5','members_all_d3p5'}<=set(rows.index):
        raise RuntimeError('Missing controlled member comparison')
    full=rows.loc['members_all_d3p5']
    measures=[
        ('采购目标降幅','procurement_saving_vs_none_CNY','#19647e'),
        ('备用结算支付降幅','reserve_settlement_saving_vs_none_CNY','#d98731'),
        ('燃料与启机成本代理降幅','production_proxy_saving_vs_none_CNY','#6b7f4b'),
    ]
    values=[float(full[key]) for _,key,_ in measures]
    if any(value<=0 for value in values):
        raise RuntimeError('Figure assumes positive observed changes; revise visualization')
    progress.step('核对零成员与三成员的三种独立口径')
    plt.rcParams['font.sans-serif']=['Arial Unicode MS','PingFang SC','DejaVu Sans']
    plt.rcParams['axes.unicode_minus']=False
    fig,ax=plt.subplots(figsize=(9.2,4.6))
    y=range(len(measures))
    ax.barh(y,values,color=[color for _,_,color in measures],height=.56,zorder=3)
    ax.set_yticks(list(y),[label for label,_,_ in measures])
    ax.invert_yaxis()
    ax.set_xlim(0,max(values)*1.27)
    ax.set_xlabel('零成员减三成员 / 元')
    ax.set_title('联合体加入后，哪些金额实际下降？',fontsize=13)
    for i,value in enumerate(values):
        ax.text(value+max(values)*.022,i,f'{value:,.2f}',va='center',fontsize=10)
    ax.grid(axis='x',color='#dce3e8',lw=.8,zorder=0)
    ax.spines[['top','right','left']].set_visible(False)
    fig.text(.5,.02,'结算支付是市场转移；燃料与启机只是模型内运行成本代理。三项口径不可相加，也不能单独证明社会效率。',
             ha='center',fontsize=9,color='#536271')
    fig.tight_layout(rect=(0,.07,1,1))
    FIGURES.mkdir(parents=True,exist_ok=True)
    png=FIGURES/'market_efficiency_three_metrics.png'
    pdf=FIGURES/'market_efficiency_three_metrics.pdf'
    fig.savefig(png,dpi=190,bbox_inches='tight')
    fig.savefig(pdf,bbox_inches='tight')
    plt.close(fig)
    progress.step('保存PNG和PDF')
    out=FIGURES/'market_efficiency_three_metrics_manifest.csv'
    write_csv(out,[dict(file=p.name,sha256=sha256(p)) for p in (source,upstream,png,pdf)])
    progress.step('保存图表来源哈希')


if __name__=='__main__':
    main()
