"""Show why procurement savings cannot be equated with social-cost savings."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .common import FIGURES, RESULTS, Progress, sha256, write_csv


def main():
    source=RESULTS/'membership_cost_decomposition.csv'
    upstream=RESULTS/'membership_cost_decomposition_manifest.csv'
    manifest=pd.read_csv(upstream).set_index('file').sha256.to_dict()
    if manifest.get(source.name)!=sha256(source):
        raise RuntimeError('Cost decomposition changed after source audit')
    rows=pd.read_csv(source).set_index('run_id')
    base=rows.loc['members_none_d3p5'];full=rows.loc['members_all_d3p5']
    components=[('Fuel + startup cost proxy','production_proxy_CNY','#19647e'),
                ('Direct reserve bid term','direct_reserve_bid_CNY','#d58735'),
                ('Paired generator bid term','paired_GO_bid_CNY','#d58735'),
                ('Data-center base bid term','DCO_base_bid_CNY','#d58735'),
                ('Data-center markup','DCO_markup_CNY','#d58735')]
    values=[float(full[k]-base[k]) for _,k,_ in components]
    total=float(full.SCED_objective_CNY-base.SCED_objective_CNY)
    if abs(sum(values)-total)>1e-4:
        raise RuntimeError('Component change does not reconcile to SCED change')
    progress=Progress(3,'成员消融费用分解绘图')
    progress.step('逐项差额与SCED目标复核')
    FIGURES.mkdir(parents=True,exist_ok=True)
    fig,ax=plt.subplots(figsize=(9.8,5.0))
    y=np.arange(len(components)+1)
    labels=[x[0] for x in components]+['Total procurement objective']
    color=[x[2] for x in components]+['#34444f']
    series=values+[total]
    ax.barh(y,series,color=color,height=.62,zorder=3)
    ax.axvline(0,color='#61717c',lw=1)
    for j,v in enumerate(series):
        ax.annotate(f'{v:+,.0f}',(v,j),xytext=(5 if v>=0 else -5,0),
                    textcoords='offset points',va='center',ha='left' if v>=0 else 'right',fontsize=9)
    ax.set_yticks(y,labels)
    ax.invert_yaxis()
    ax.set_xlim(min(series)*1.23,max(series)*1.34)
    ax.set_xlabel('Three consortia minus no consortium / CNY')
    ax.set_title('Procurement savings mix resource-cost proxy and bid terms',fontsize=12)
    ax.grid(axis='x',color='#e1e7eb',zorder=0)
    ax.spines[['top','right','left']].set_visible(False)
    fig.text(.12,.025,'The fuel/startup component is modeled, not a measured social cost. '
             'Migration electricity is already included in system load.',fontsize=8.5,color='#51616c')
    fig.tight_layout(rect=(0,.065,1,1))
    name='membership_cost_decomposition'
    png=FIGURES/f'{name}.png';pdf=FIGURES/f'{name}.pdf'
    fig.savefig(png,dpi=190);fig.savefig(pdf);plt.close(fig)
    progress.step('保存PNG和PDF')
    out=FIGURES/f'{name}_manifest.csv'
    write_csv(out,[dict(file=p.name,sha256=sha256(p)) for p in (source,upstream,png,pdf)])
    progress.step('记录图表及上游哈希')


if __name__=='__main__':main()
