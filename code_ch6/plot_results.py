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
    display={tags[0]:'S2 窄带宽',tags[1]:'S3 宽带宽'}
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
        lower=objective*(1.-float(status['gap']))
        rows.append(dict(scenario=tag,bandwidth_factor=status['bandwidth_factor'],
                         system_objective_CNY=objective,delta_from_fixed_baseline_CNY=objective-base,
                         SCUC_lower_bound_CNY=lower,SCUC_gap=status['gap'],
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
    plt.rcParams.update({'font.sans-serif':['Arial Unicode MS','PingFang SC','DejaVu Sans'],
                         'axes.unicode_minus':False,'font.size':11})
    fig,axes=plt.subplots(1,2,figsize=(10.8,4.9))
    colors=['#c27a3b','#15778a'];ys=[1,0]
    for y,row,color in zip(ys,rows,colors):
        axes[0].hlines(y,row['DCO_bid_min_CNY_MWh'],row['DCO_bid_max_CNY_MWh'],
                       color=color,lw=9,capstyle='round')
        axes[0].text(row['DCO_bid_max_CNY_MWh']+2,y,
                     f"{row['DCO_bid_min_CNY_MWh']:.1f}–{row['DCO_bid_max_CNY_MWh']:.1f}",
                     va='center',color=color,fontsize=10)
    source_price=rows[0]['source_event_price_min_CNY_MWh']
    if any(abs(row['source_event_price_min_CNY_MWh']-source_price)>1e-6 or
           abs(row['source_event_price_max_CNY_MWh']-source_price)>1e-6 for row in rows):
        raise ValueError('Baseline source-area service prices changed; update price panel')
    axes[0].axvline(source_price,color='#46515a',ls='--',lw=1.6)
    axes[0].text(source_price+1,1.35,f'源区出清价 {source_price:g}',color='#46515a',fontsize=10)
    axes[0].set(yticks=ys,yticklabels=[display[t] for t in tags],xlim=(0,115),ylim=(-.55,1.6),
                xlabel='服务时段正备用价格 / 元·MWh⁻¹',title='源区价格与DCO报价分量')
    axes[0].grid(axis='x',color='#dce3e8')
    for y,row,color in zip(ys,rows,colors):
        lo=row['SCUC_lower_bound_CNY']-base
        hi=row['delta_from_fixed_baseline_CNY']
        axes[1].plot([lo,hi],[y,y],color=color,lw=8,solid_capstyle='round')
        axes[1].scatter([hi],[y],color=color,s=75,zorder=3)
        axes[1].text(hi+.2,y+.12,f'{hi:+.2f} 元',color=color,fontsize=10)
    axes[1].axvline(0,color='#46515a',ls='--',lw=1.6,label='S0可行目标')
    axes[1].set(yticks=ys,yticklabels=[display[t] for t in tags],ylim=(-.55,1.6),
                xlim=(min(r['SCUC_lower_bound_CNY']-base for r in rows)-1.5,2),
                xlabel='相对S0可行目标的采购目标差额 / 元',title='求解区间重叠，不能判定降本')
    axes[1].grid(axis='x',color='#dce3e8')
    for ax in axes:ax.set_axisbelow(True)
    fig.suptitle('基准备用需求下，S2与S3均未中标虚拟备用（0 MWh）',fontsize=14,y=.96)
    fig.subplots_adjust(left=.13,right=.98,top=.80,bottom=.23,wspace=.38)
    fig.text(.5,.035,'DCO报价尚不含目的端机组配套费和加成；右侧粗线为SCUC下界至固定整数SCED可行目标。',
             ha='center',fontsize=9,color='#536271')
    for ext in ['png','pdf']:fig.savefig(a.figures/f'{a.prefix}_outcome.{ext}',dpi=180)
    plt.close(fig);progress.step('PNG/PDF结果图')
    manifest.extend([dict(figure=f'{a.prefix}_outcome.png',source_file='baseline_calibration_status.json',
                          sha256=sha256(a.results/'baseline_calibration_status.json'),
                          question='Are zero awards and model-cost intervals visible at baseline demand?'),
                     dict(figure=f'{a.prefix}_outcome.png',source_file=f'{a.prefix}_plot_metrics.csv',
                          sha256=sha256(metric_path),
                          question='Are zero awards and model-cost intervals visible at baseline demand?')])
    write_csv(a.figures/f'{a.prefix}_figure_manifest.csv',manifest)
    manifest_path=a.figures/f'{a.prefix}_figure_manifest.csv'
    manifest_path.write_bytes(manifest_path.read_bytes().replace(b'\r\n',b'\n'))
    progress.step('CSV来源与哈希清单')


if __name__=='__main__':main()
