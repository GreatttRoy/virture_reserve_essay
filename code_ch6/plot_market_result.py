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
    colors=['#19778b','#c77b39','#6d8a50'];progress=Progress(3,'单场景结果诊断图')
    plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False,
                         'font.sans-serif':['Arial Unicode MS','PingFang SC','DejaVu Sans'],
                         'axes.unicode_minus':False})
    fig,axes=plt.subplots(1,2,figsize=(10.8,4.9))
    consortium_names=list(pool.index);y=np.arange(len(consortium_names))
    bars=axes[0].barh(y,pool.quantity_MW,color=colors[:len(consortium_names)],height=.52)
    for bar,value in zip(bars,pool.quantity_MW):
        axes[0].text(max(value,.15)+.18,bar.get_y()+bar.get_height()/2,
                     f'{value:.2f} MWh',va='center',fontsize=10)
    axes[0].set(yticks=y,yticklabels=consortium_names,xlim=(0,max(12,pool.quantity_MW.max()*1.2)),
                xlabel='联合体虚拟备用中标电量 / MWh',title='只有CRVRC-1中标')
    axes[0].invert_yaxis()
    axes[0].grid(axis='x',color='#dce3e8')
    delivered=reserve[reserve.quantity_MW>1e-7]
    if not delivered.empty:
        constant=delivered.quantity_MW.nunique()==1
        if constant:
            axes[0].text(.02,.06,f'交付：{delivered.quantity_MW.iloc[0]:g} MW × '
                         f'{len(delivered)}个15分钟时段',transform=axes[0].transAxes,
                         fontsize=10,color='#405762')
    zero=bool((reserve.quantity_MW.abs()<1e-6).all())
    source=prices[(prices.region==3)&(prices.direction=='up')&prices.t.between(40,47)].sort_values('t')
    event_bids=awards[awards.t.between(40,47)]
    low,high=event_bids.price.min(),event_bids.price.max()
    axes[1].axhspan(low,high,color='#c77b39',alpha=.25,label=f'DCO报价分量 {low:.1f}–{high:.1f}')
    axes[1].step(source.t*.25,source.price_CNY_MWh,where='post',color='#19778b',lw=2.3,
                 label='区域3出清价')
    axes[1].set(xlim=(10,12),ylim=(60,max(270,source.price_CNY_MWh.max()+15)),
                xticks=[10,10.5,11,11.5,12],xlabel='服务时段 / 小时',
                ylabel='区域3正备用价格 / 元·MWh⁻¹',title='出清价与DCO报价分量')
    axes[1].grid(axis='y',color='#dce3e8')
    axes[1].legend(frameon=False,loc='center right',fontsize=9)
    demand=35*float(status.get('sensitivity_changes',{}).get('reserve_demand_factor',1))
    fig.suptitle(f'区域3正备用需求 {demand:g} MW：'+('联合体未中标' if zero else 'CRVRC-1中标、其余未中标'),fontsize=14,y=.96)
    fig.subplots_adjust(left=.13,right=.98,top=.80,bottom=.23,wspace=.35)
    fig.text(.5,.035,'DCO报价仅为联合体费用分量；完整中标还受GO配套、任务、电网及跨时段约束共同影响。',
             ha='center',fontsize=9,color='#536271')
    metrics=[dict(consortium=name,submitted_capacity_duration_MWh=row.capacity_MW,awarded_capacity_duration_MWh=row.quantity_MW) for name,row in pool.iterrows()]
    write_csv(a.results/f'{tag}_plot_metrics.csv',metrics)
    metric_path=a.results/f'{tag}_plot_metrics.csv'
    metric_path.write_bytes(metric_path.read_bytes().replace(b'\r\n',b'\n'))
    progress.step('CSV交叉核验与图表指标')
    for ext in ['png','pdf']:fig.savefig(a.figures/f'{tag}_market_diagnostic.{ext}',dpi=180)
    plt.close(fig);progress.step('PNG/PDF输出')
    manifest_path=a.figures/f'{tag}_market_diagnostic_manifest.csv'
    sources=[f'{tag}_status.json',*names,metric_path.name]
    write_csv(manifest_path,[dict(figure=f'{tag}_market_diagnostic.png',source_csv=n,sha256=sha256(a.results/n),question='Which consortium cleared, how much was delivered, and what price context accompanies the result?',scope='diagnostic_not_causal_evidence') for n in sources])
    manifest_path.write_bytes(manifest_path.read_bytes().replace(b'\r\n',b'\n'))
    progress.step('来源清单完成')


if __name__=='__main__':main()
