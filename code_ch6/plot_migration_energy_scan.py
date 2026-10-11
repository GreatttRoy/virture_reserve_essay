"""Audited three-point migration-energy sensitivity and source manifest."""
import argparse
import hashlib
import json

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .common import FIGURES, RESULTS, Progress, exported_csv_matches, sha256, write_csv


CASES = [(.5, 'migration_energy_0p5'), (1., 'diag_demand3p5_fixed'),
         (2., 'migration_energy_2')]
COLORS = {'CRVRC-1':'#19647e','CRVRC-2':'#d98731','CRVRC-3':'#755c9d'}


def collect(allow_partial=False):
    rows=[];sources=[];progress=Progress(len(CASES),'迁移能耗敏感性结果收集')
    for factor,tag in CASES:
        status_path=RESULTS/f'{tag}_status.json'
        if not status_path.exists():
            if not allow_partial:raise RuntimeError(f'{tag}: missing solve status')
            rows.append(dict(factor=factor,run_id=tag,state='pending'))
            progress.step(f'{tag}: pending')
            continue
        status=json.loads(status_path.read_text(encoding='utf-8'))
        audit_path=RESULTS/f'{tag}_independent_audit.json'
        complete=(status.get('solver_status')==2 and status.get('SCED_status')==2
                  and status.get('exports_complete') and audit_path.exists()
                  and json.loads(audit_path.read_text(encoding='utf-8')).get('status')=='PASS')
        if not complete:
            if not allow_partial:raise RuntimeError(f'{tag}: no audited optimum')
            rows.append(dict(factor=factor,run_id=tag,state='pending'))
            sources.append(status_path);progress.step(f'{tag}: pending')
            continue
        recorded=status.get('sensitivity_changes',{}).get('migration_energy_factor',1.)
        if float(recorded)!=factor:raise RuntimeError(f'{tag}: factor provenance mismatch')
        offer_path=RESULTS/status.get('offer_file','DCO_offer_candidates.csv')
        if sha256(offer_path)!=status.get('offer_sha256'):
            raise RuntimeError(f'{tag}: offer hash mismatch')
        for suffix in ('reserve','awards','prices'):
            if not exported_csv_matches(RESULTS/f'{tag}_{suffix}.csv',status['export_sha256'][suffix]):
                raise RuntimeError(f'{tag}: {suffix} hash mismatch')
        reserve=pd.read_csv(RESULTS/f'{tag}_reserve.csv')
        members=pd.read_csv(RESULTS/f'{tag}_member_economics.csv').set_index('consortium')
        grouped=reserve.groupby('consortium').quantity_MW.sum()*.25
        row=dict(factor=factor,run_id=tag,state='complete',
                 SCED_objective_CNY=status['SCED_objective_CNY'],
                 virtual_reserve_MWh=float(grouped.sum()))
        for name in COLORS:
            key=name.replace('-','_')
            row[f'{key}_MWh']=float(grouped.get(name,0.))
            row[f'{key}_migration_cost_CNY']=float(members.loc[name,'migration_cost_CNY'])
            row[f'{key}_DCO_increment_over_DR_CNY']=float(members.loc[name,'DCO_increment_over_DR'])
            row[f'{key}_GO_profit_bid_proxy_CNY']=float(members.loc[name,'GO_profit_using_bid_cost_proxy'])
        rows.append(row)
        sources.extend([status_path,audit_path,offer_path,
                        RESULTS/f'{tag}_reserve.csv',RESULTS/f'{tag}_member_economics.csv'])
        if factor!=1.:
            sources.append(RESULTS/f'{tag}_offer_generation_status.json')
            sources.append(RESULTS/f'{tag}_DCO_offer_attempts.csv')
        progress.step(f'{tag}: complete')
    return rows,sources


def plot(rows,sources,allow_partial=False):
    anchor=next((row for row in rows if row['factor']==1. and row['state']=='complete'),None)
    if anchor is None:raise RuntimeError('Audited factor-one anchor required')
    partial=any(row['state']!='complete' for row in rows)
    if partial and not allow_partial:raise RuntimeError('Incomplete scan')
    FIGURES.mkdir(parents=True,exist_ok=True)
    figure_name='migration_energy_scan'+('_partial' if partial else '')
    metrics=RESULTS/f'{figure_name}_metrics.csv'
    write_csv(metrics,rows)
    metrics.write_bytes(metrics.read_bytes().replace(b'\r\n',b'\n'))
    plt.rcParams['font.sans-serif']=['Arial Unicode MS','PingFang SC','DejaVu Sans']
    plt.rcParams['axes.unicode_minus']=False
    fig,axs=plt.subplots(2,2,figsize=(11,8.2))
    axes=axs.ravel();x=np.arange(len(rows));bottom=np.zeros(len(rows))
    for name,color in COLORS.items():
        key=name.replace('-','_')
        values=np.array([row.get(f'{key}_MWh',0.) for row in rows])
        axes[0].bar(x,values,bottom=bottom,color=color,label=name)
        bottom+=values
    for j,row in enumerate(rows):
        if row['state']=='complete':
            axes[0].annotate(f'{bottom[j]:.2f}',(j,bottom[j]),xytext=(0,4),
                             textcoords='offset points',ha='center',fontsize=9)
        else:axes[0].text(j,.2,'待求解',ha='center',fontsize=9)
    axes[0].set(title='虚拟备用中标量与成员构成',ylabel='中标能量 / MWh',
                ylim=(0,max(1.,float(max(bottom))*1.22)))
    handles,labels=axes[0].get_legend_handles_labels()
    fig.legend(handles,labels,loc='upper left',bbox_to_anchor=(.07,.91),ncol=3,frameon=False)
    objective=np.array([row.get('SCED_objective_CNY',np.nan)-anchor['SCED_objective_CNY'] for row in rows])
    axes[1].scatter(x,objective,s=70,color='#19647e')
    for j,value in enumerate(objective):
        if np.isfinite(value):axes[1].annotate(f'{value:+.1f}',(j,value),xytext=(0,8),
                                                textcoords='offset points',ha='center',fontsize=9)
    axes[1].axhline(0,color='#6c7880',lw=1)
    axes[1].set(title='相对基准的采购目标差额',ylabel='SCED目标差额 / 元')
    for name in ('CRVRC-1','CRVRC-2'):
        key=name.replace('-','_')
        for ax,field in ((axes[2],f'{key}_migration_cost_CNY'),
                         (axes[3],f'{key}_DCO_increment_over_DR_CNY')):
            values=[row.get(field,np.nan) for row in rows]
            ax.plot(x,values,marker='o',lw=1.8,color=COLORS[name],label=name)
    axes[2].set(title='实际迁移能耗费用',ylabel='迁移费用 / 元')
    axes[3].set(title='数据中心相对DR的收益差额',ylabel='DCO净收益减DR外部收益 / 元')
    axes[3].axhline(0,color='#6c7880',lw=1)
    for ax in axes[2:]:ax.legend(frameon=False)
    for ax in axes:
        ax.set_xticks(x,[f'{row["factor"]:g}' for row in rows]);ax.set_xlabel('两端迁移能耗系数')
        ax.grid(axis='y',color='#dbe3e9');ax.set_axisbelow(True)
        ax.spines[['top','right']].set_visible(False)
    fig.suptitle('迁移能耗变化对备用采购与成员激励有何影响？  区域3正备用需求固定122.5 MW'
                 +('（部分结果）' if partial else ''),fontsize=13)
    fig.text(.06,.012,'报价随能耗重算；差额是采购目标，GO真实成本与全部迁移开销尚需分别核验。',
             fontsize=9,color='#465765')
    fig.tight_layout(rect=(0,.055,1,.93))
    fig.savefig(FIGURES/f'{figure_name}.png',dpi=180)
    fig.savefig(FIGURES/f'{figure_name}.pdf')
    plt.close(fig)
    manifest=[]
    for path in [metrics,*sources]:
        raw=path.read_bytes().replace(b'\r\n',b'\n')
        manifest.append(dict(path=str(path.relative_to(RESULTS.parents[2])),
                             sha256_lf=hashlib.sha256(raw).hexdigest()))
    path=FIGURES/f'{figure_name}_manifest.csv'
    write_csv(path,manifest)
    path.write_bytes(path.read_bytes().replace(b'\r\n',b'\n'))
    return figure_name


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--allow-partial',action='store_true')
    args=parser.parse_args()
    rows,sources=collect(args.allow_partial)
    print(f'[迁移能耗敏感性图] {plot(rows,sources,args.allow_partial)}',flush=True)


if __name__=='__main__':main()
