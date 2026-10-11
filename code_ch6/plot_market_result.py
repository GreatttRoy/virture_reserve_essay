"""One CSV-driven market diagnostic; no solver and no automatic batch execution."""
import argparse,json,os,re
from pathlib import Path
from .common import RESULTS,FIGURES,Progress,write_csv,sha256


def main():
    p=argparse.ArgumentParser();p.add_argument('--scenario',default='S2')
    p.add_argument('--results',type=Path,default=RESULTS);p.add_argument('--figures',type=Path,default=FIGURES)
    a=p.parse_args();tag=a.scenario
    if not re.fullmatch(r'[A-Za-z0-9_-]+',tag):p.error('Invalid scenario identifier')
    a.figures.mkdir(parents=True,exist_ok=True)
    os.environ.setdefault('MPLCONFIGDIR',str(a.figures/'.mplconfig'))
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import numpy as np
    import pandas as pd
    status=json.loads((a.results/f'{tag}_status.json').read_text())
    if 'SCED_objective_CNY' not in status or status.get('solver_status')!=2:
        raise ValueError('Completed SCUC/SCED required; partial runs are not plotted')
    names=[f'{tag}_awards.csv',f'{tag}_reserve.csv',f'{tag}_prices.csv']
    frames=[pd.read_csv(a.results/n) for n in names];awards,reserve,prices=frames
    for frame in frames:
        if not np.isfinite(frame.select_dtypes(include='number').to_numpy()).all():raise ValueError('Nonfinite values')
    if awards.duplicated('offer').any() or reserve.duplicated(['consortium','t']).any() or prices.duplicated(['region','t','direction']).any():raise ValueError('Duplicate result keys')
    if (awards.quantity_MW < -1e-6).any() or (awards.quantity_MW-awards.capacity_MW>1e-6).any():raise ValueError('Invalid award capacity')
    pool=awards.groupby('consortium')[['capacity_MW','quantity_MW']].sum()*.25
    award_t=awards.groupby(['consortium','t']).quantity_MW.sum()
    for row in reserve.itertuples():
        if abs(row.quantity_MW-award_t.get((row.consortium,row.t),0))>1e-5:raise ValueError('Award/reserve mismatch')
    colors=['#266a89','#d28431','#658548'];progress=Progress(3,'单场景结果诊断图')
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,
                         'font.sans-serif':['Arial Unicode MS','PingFang SC','DejaVu Sans'],
                         'axes.unicode_minus':False})
    fig,axes=plt.subplots(1,3,figsize=(14,4.4),layout='constrained')
    x=np.arange(len(pool));ax=axes[0]
    ax.bar(x-.18,pool.capacity_MW,.36,color='#d6dfe6',label='Submitted')
    bars=ax.bar(x+.18,pool.quantity_MW,.36,color=colors[:len(pool)],label='Awarded')
    ax.bar_label(bars,fmt='%.2f',padding=4)
    ax.set(xticks=x,xticklabels=pool.index,ylabel='Capacity × duration (MW h)',title='(a) Did offered capacity clear?');ax.legend()
    for (name,rows),color in zip(reserve.groupby('consortium'),colors):
        axes[1].plot(rows.t*.25,rows.quantity_MW,color=color,label=name,lw=2)
    zero=bool((reserve.quantity_MW.abs()<1e-6).all())
    if zero:
        axes[1].text(.5,.55,'All three awards are zero\n(curves overlap)',transform=axes[1].transAxes,ha='center',fontsize=12)
        axes[1].set_ylim(-.1,1)
    axes[1].axvspan(10,12,color='#e7c99d',alpha=.3,label='Service window')
    axes[1].set(xlabel='Hour',ylabel='Awarded reserve (MW)',title='(b) When was reserve delivered?');axes[1].legend(fontsize=8)
    source=prices[(prices.region==3)&(prices.direction=='up')].sort_values('t')
    axes[2].step(source.t*.25,source.price_CNY_MWh,where='post',color='#343c48',label='Source-area clearing price')
    for (name,g),color in zip(awards.groupby('consortium'),colors):
        series=g.groupby('t').price.agg(['min','max'])
        axes[2].plot(series.index*.25,series['min'],color=color,label=name+' DCO bid')
        axes[2].fill_between(series.index.to_numpy()*.25,series['min'].to_numpy(),series['max'].to_numpy(),color=color,alpha=.2)
    axes[2].set(xlabel='Hour',ylabel='Price (CNY/MWh)',title='(c) Price context (DCO component only)');axes[2].legend(fontsize=7)
    demand=35*float(status.get('sensitivity_changes',{}).get('reserve_demand_factor',1))
    fig.suptitle(f'区域3正备用需求 {demand:g} MW：'+('联合体未中标' if zero else '联合体中标、交付与价格'),fontsize=14)
    fig.supxlabel('DCO bids exclude GO pairing and markup. Submitted tiers are not jointly guaranteed deliverable capacity.',fontsize=9)
    metrics=[dict(consortium=name,submitted_capacity_duration_MWh=row.capacity_MW,awarded_capacity_duration_MWh=row.quantity_MW) for name,row in pool.iterrows()]
    write_csv(a.results/f'{tag}_plot_metrics.csv',metrics)
    metric_path=a.results/f'{tag}_plot_metrics.csv'
    metric_path.write_bytes(metric_path.read_bytes().replace(b'\r\n',b'\n'))
    progress.step('CSV交叉核验与图表指标')
    for ext in ['png','pdf']:fig.savefig(a.figures/f'{tag}_market_diagnostic.{ext}',dpi=180)
    plt.close(fig);progress.step('PNG/PDF输出')
    manifest_path=a.figures/f'{tag}_market_diagnostic_manifest.csv'
    write_csv(manifest_path,[dict(figure=f'{tag}_market_diagnostic.png',source_csv=n,sha256=sha256(a.results/n),question='Did virtual reserve clear, and what price context accompanies the result?',scope='diagnostic_not_causal_evidence') for n in names])
    manifest_path.write_bytes(manifest_path.read_bytes().replace(b'\r\n',b'\n'))
    progress.step('来源清单完成')


if __name__=='__main__':main()
