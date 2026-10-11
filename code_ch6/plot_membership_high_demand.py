"""Plot audited high-demand membership results with conservative gap bounds."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .common import FIGURES, RESULTS, Progress, sha256, write_csv


def main():
    progress=Progress(3,'高需求成员对照绘图')
    metrics=RESULTS/'membership_high_demand_metrics.csv'
    interval=RESULTS/'membership_high_demand_cost_interval.csv'
    manifest=RESULTS/'membership_high_demand_manifest.csv'
    if not all(p.is_file() for p in (metrics,interval,manifest)):
        raise RuntimeError('Run summarize_membership_high_demand first')
    hashes=pd.read_csv(manifest).set_index('file').sha256.to_dict()
    if any(hashes.get(p.name)!=sha256(p) for p in (metrics,interval)):
        raise RuntimeError('High-demand summary changed after audit')
    rows=pd.read_csv(metrics).set_index('run_id')
    bounds=pd.read_csv(interval).set_index('run_id')
    tags=['members_none_d3p5','members_C1_d3p5','members_C2_d3p5',
          'members_C3_d3p5','members_C1C2_d3p5','members_C1C3_d3p5',
          'members_C2C3_d3p5','members_all_d3p5']
    if any(not rows.loc[tag,'outcome'].startswith('AUDITED_') for tag in tags):
        raise RuntimeError('Unexpected case states; do not plot a stale interpretation')
    progress.step('八组状态与来源哈希核对')
    FIGURES.mkdir(parents=True,exist_ok=True)
    fig,axes=plt.subplots(1,2,figsize=(15,5.0))
    labels=['None','C1','C2','C3','C1+C2','C1+C3','C2+C3*','All three']
    x=np.arange(len(tags))
    colors=['#596c78','#d58735','#8b62a6','#c5a969',
            '#d49d61','#a984b9','#baa984','#176b82']
    values=[0.]+[float(bounds.loc[tag,'SCED_cost_reduction_CNY']) for tag in tags[1:]]
    for j,v in enumerate(values):
        axes[0].bar(j,v,color=colors[j],width=.64,zorder=3,hatch='///' if j==6 else None)
        if j:
            bound=bounds.loc[tags[j]]
            low=float(bound.conservative_lower_CNY);high=float(bound.conservative_upper_CNY)
            axes[0].errorbar(j,v,yerr=np.array([[v-low],[high-v]]),
                             fmt='none',ecolor='#283f4c',capsize=5,lw=1.4,zorder=4)
            label='0' if abs(v)<.01 else f'{v:,.0f}'
            axes[0].annotate(label,(j,v),xytext=(0,7),textcoords='offset points',ha='center',fontsize=9)
    axes[0].axhline(0,color='#778994',lw=.8)
    axes[0].set(ylabel='Procurement cost reduction vs no consortium / CNY',
                title='Only the three-member saving clears MIP-gap bounds')
    energy=[float(rows.loc[tag,'virtual_reserve_MWh']) for tag in tags]
    for j,v in enumerate(energy):
        axes[1].bar(j,v,color=colors[j],width=.64,zorder=3,hatch='///' if j==6 else None)
        axes[1].annotate(f'{v:g} MWh',(j,v),xytext=(0,5),textcoords='offset points',ha='center')
    axes[1].set(ylabel='Virtual reserve awarded / MWh',title='Awarded virtual reserve')
    for ax in axes:
        ax.set_xticks(x,labels,rotation=20,ha='right')
        ax.grid(axis='y',color='#e1e7eb',zorder=0)
        ax.spines[['top','right']].set_visible(False)
    axes[0].set_ylim(min(-2200,float(bounds.conservative_lower_CNY.min())*1.12),
                     max(9800,float(bounds.conservative_upper_CNY.max())*1.18))
    axes[1].set_ylim(0,max(55,max(energy)*1.22))
    fig.suptitle('Membership ablation at 3.5x reserve demand: all eight combinations audited',fontsize=13)
    fig.text(.05,.015,'Same IEEE-14 network, task samples, generators and offers. '
             'Error bars bound true cost savings using both MIP gaps. *C2+C3 is a time-limited feasible solution (0.1912% gap).',
             fontsize=8.5,color='#53636e')
    fig.tight_layout(rect=(0,.055,1,.92))
    name='membership_high_demand_contrast'
    png=FIGURES/f'{name}.png';pdf=FIGURES/f'{name}.pdf'
    fig.savefig(png,dpi=190);fig.savefig(pdf);plt.close(fig)
    progress.step('保存 PNG 与 PDF')
    out=FIGURES/f'{name}_manifest.csv'
    write_csv(out,[dict(file=p.name,sha256=sha256(p)) for p in (metrics,interval,manifest,png,pdf)])
    progress.step('记录图表及上游输入哈希')


if __name__=='__main__':main()
