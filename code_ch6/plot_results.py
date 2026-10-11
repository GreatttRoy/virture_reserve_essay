"""CSV-driven Chapter 6 comparison; reports zero effects when observed."""
import argparse,json,os
from pathlib import Path
from .common import RESULTS,FIGURES,Progress,sha256,write_csv,exported_csv_matches


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--results',type=Path,default=RESULTS);parser.add_argument('--figures',type=Path,default=FIGURES)
    parser.add_argument('--narrow-tag',default='S2');parser.add_argument('--wide-tag',default='S3');parser.add_argument('--prefix',default='S2_S3')
    a=parser.parse_args();a.figures.mkdir(parents=True,exist_ok=True)
    os.environ.setdefault('MPLCONFIGDIR',str(a.figures/'.mplconfig'))
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import pandas as pd
    import numpy as np
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
    tags=[a.narrow_tag,a.wide_tag]
    display={tags[0]:'S2 (0.1×)',tags[1]:'S3 (1×)'}
    progress=Progress(3,f'{a.prefix}结果核验与绘图')
    rows=[];manifest=[];series={}
    baseline=json.loads((a.results/'baseline_calibration_status.json').read_text())
    base=float(baseline['objective_CNY'])
    for tag in tags:
        status=json.loads((a.results/f'{tag}_status.json').read_text())
        if status.get('solver_status')!=2 or 'SCED_objective_CNY' not in status:raise ValueError(f'{tag}: no completed SCUC/SCED')
        inputs=[f'{tag}_status.json',f'{tag}_reserve.csv',f'{tag}_awards.csv',f'{tag}_prices.csv']
        for name in inputs[1:]:
            suffix=name[len(tag)+1:-4]
            if suffix in status.get('export_sha256',{}):
                if not exported_csv_matches(a.results/name,status['export_sha256'][suffix]):raise ValueError(f'{tag}: export hash mismatch {name}')
        reserve,awards,prices=[pd.read_csv(a.results/name) for name in inputs[1:]]
        if reserve.duplicated(['consortium','t']).any() or awards.duplicated('offer').any():raise ValueError(f'{tag}: duplicate result keys')
        if not np.isfinite(reserve.quantity_MW).all():raise ValueError(f'{tag}: invalid reserve')
        by_award=awards.groupby(['consortium','t']).quantity_MW.sum()
        if any(abs(r.quantity_MW-by_award.get((r.consortium,r.t),0))>1e-6 for r in reserve.itertuples()):raise ValueError(f'{tag}: award/reserve mismatch')
        event=prices[(prices.region==3)&(prices.direction=='up')&prices.t.between(40,47)]
        bids=awards[awards.t.between(40,47)]
        if len(event)!=8 or bids.empty:raise ValueError(f'{tag}: missing event prices or bids')
        volume=float(reserve.quantity_MW.sum()*.25)
        objective=float(status['SCED_objective_CNY'])
        rows.append(dict(scenario=tag,bandwidth_factor=status['bandwidth_factor'],
                         system_objective_CNY=objective,delta_from_fixed_baseline_CNY=objective-base,
                         virtual_reserve_MWh=volume,source_event_price_min_CNY_MWh=event.price_CNY_MWh.min(),
                         source_event_price_max_CNY_MWh=event.price_CNY_MWh.max(),
                         DCO_bid_min_CNY_MWh=bids.price.min(),DCO_bid_max_CNY_MWh=bids.price.max(),
                         caveat='DCO bid excludes GO pairing and markup; objective is procurement model, not verified social cost'))
        series[tag]=dict(reserve=reserve,awards=awards,prices=prices)
        manifest.extend(dict(figure=f'{a.prefix}_outcome.png',source_file=name,sha256=sha256(a.results/name),question='Does wider bandwidth yield virtual reserve or change the modeled procurement objective?') for name in inputs)
    write_csv(a.results/f'{a.prefix}_plot_metrics.csv',rows)
    metric_path=a.results/f'{a.prefix}_plot_metrics.csv'
    metric_path.write_bytes(metric_path.read_bytes().replace(b'\r\n',b'\n'))
    progress.step('输入完整性、容量守恒及图表指标')
    fig,axes=plt.subplots(1,3,figsize=(14,4.3),layout='constrained')
    colors=['#397d99','#d08139'];x=np.arange(2)
    volumes=[r['virtual_reserve_MWh'] for r in rows]
    bars=axes[0].bar(x,volumes,color=colors,width=.55)
    axes[0].bar_label(bars,fmt='%.2f',padding=4)
    axes[0].set(xticks=x,xticklabels=['0.1× bandwidth','1× bandwidth'],ylabel='Awarded virtual reserve (MWh)',title='(a) Did bandwidth increase awards?')
    if max(volumes)<1e-8:axes[0].set_ylim(0,1)
    delta=[r['delta_from_fixed_baseline_CNY'] for r in rows]
    axes[1].axis('off')
    axes[1].set_title('(b) Is the cost difference resolved?')
    axes[1].text(.02,.82,f'S0 fixed-load calibration: {base:,.2f} CNY',transform=axes[1].transAxes)
    for i,tag in enumerate(tags):
        gap=float(json.loads((a.results/f'{tag}_status.json').read_text())['gap'])
        axes[1].text(.02,.65-i*.18,f'{display[tag]}: {delta[i]:+.3f} CNY vs S0',transform=axes[1].transAxes,color=colors[i])
        axes[1].text(.02,.57-i*.18,f'MIP gap bound ≈ {gap*rows[i]["system_objective_CNY"]:.1f} CNY',transform=axes[1].transAxes,fontsize=9)
    axes[1].text(.02,.12,'Differences are smaller than solve gaps.\nNo defensible cost reduction claim.',transform=axes[1].transAxes,fontsize=10,weight='bold')
    for tag,color in zip(tags,colors):
        p=series[tag]['prices'];p=p[(p.region==3)&(p.direction=='up')&p.t.between(40,47)].sort_values('t')
        axes[2].plot(p.t*.25,p.price_CNY_MWh,label=display[tag]+' clearing',color=color,lw=2)
        bids=series[tag]['awards'];bids=bids[bids.t.between(40,47)]
        axes[2].hlines([bids.price.min(),bids.price.max()],10,11.75,colors=color,linestyles=':',lw=1)
    axes[2].set(xlabel='Hour',ylabel='CNY/MWh',title='(c) Service-hour clearing vs DCO bids')
    axes[2].legend(fontsize=8)
    axes[2].text(.02,.95,'Dotted: DCO bid range; excludes GO and markup',transform=axes[2].transAxes,va='top',fontsize=8)
    fig.suptitle('Baseline demand: bandwidth change did not clear virtual reserve',fontsize=13)
    for ext in ['png','pdf']:fig.savefig(a.figures/f'{a.prefix}_outcome.{ext}',dpi=180)
    plt.close(fig);progress.step('PNG/PDF结果图')
    write_csv(a.figures/f'{a.prefix}_figure_manifest.csv',manifest)
    manifest_path=a.figures/f'{a.prefix}_figure_manifest.csv'
    manifest_path.write_bytes(manifest_path.read_bytes().replace(b'\r\n',b'\n'))
    progress.step('CSV来源与哈希清单')


if __name__=='__main__':main()
