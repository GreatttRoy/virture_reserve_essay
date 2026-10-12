"""CSV-driven, status-aware scientific figures for server sensitivity scans."""
import argparse
import csv
import hashlib

import matplotlib.pyplot as plt
import numpy as np

from .collect_scan_metrics import collect,save_metrics
from .common import FIGURES, Progress, RESULTS, write_csv
from .run_scan_batch import cases


AXES = {
    'bandwidth': ('bandwidth_factor','迁移带宽系数','带宽变化能否增加可交付备用？',105),
    'availability': ('destination_reserve_factor','联合体机组配套申报上限系数','配套备用申报量如何影响虚拟备用？',105),
    'markup': ('markup_factor','统一外生报价加成系数','外生加成对中标与成员激励有何影响？',122.5),
}
COLORS = ['#19647e','#d98731','#755c9d']


def setup_font():
    plt.rcParams['font.sans-serif'] = ['Arial Unicode MS','PingFang SC','DejaVu Sans']
    plt.rcParams['axes.unicode_minus'] = False


def require_complete(rows, allow_partial):
    conflicts = [row['run_id'] for row in rows if row['state'] == 'conflict']
    if conflicts:
        raise RuntimeError(f'Input/offer provenance conflict, refusing even a partial figure: {conflicts}')
    incomplete = [row for row in rows if row['state'] not in ('complete','infeasible')]
    if incomplete and not allow_partial:
        raise RuntimeError(f'{len(incomplete)} cases have no audited outcome; use --allow-partial only for diagnostics')
    return bool(incomplete)


def record_sources(group, rows, name):
    metric_path=save_metrics(group,rows)
    sources=[metric_path]
    for case in cases(group):
        tag=case['run_id']
        status=RESULTS/f'{tag}_status.json'
        if status.exists():sources.append(status)
        if any(row['run_id']==tag and row['state']=='complete' for row in rows):
            sources.extend(RESULTS/f'{tag}_{suffix}' for suffix in
                           ['reserve.csv','awards.csv','prices.csv','member_economics.csv','independent_audit.json'])
    if group=='joint':
        bounded='joint_b0p02_a0p02_warmstart_v2'
        for suffix in ('status.json','reserve.csv','independent_audit.json','robust_box_audit.json'):
            path=RESULTS/f'{bounded}_{suffix}'
            if path.exists():sources.append(path)
        certificate=RESULTS/'joint_bandwidth_availability_corner_bounds.csv'
        if certificate.exists():sources.append(certificate)
    manifest=[dict(path=str(path.relative_to(RESULTS.parents[2])),
                   sha256_lf=hashlib.sha256(path.read_bytes().replace(b'\r\n',b'\n')).hexdigest())
              for path in sources]
    manifest_path=FIGURES/f'{name}_manifest.csv'
    write_csv(manifest_path,manifest)
    manifest_path.write_bytes(manifest_path.read_bytes().replace(b'\r\n',b'\n'))


def plot_axis(group, allow_partial):
    field,label,question,demand = AXES[group]
    rows = sorted(collect(group),key=lambda row:row[field])
    partial = require_complete(rows,allow_partial)
    anchors = [row for row in rows if row[field] == 1 and row['state'] == 'complete']
    if len(anchors) != 1:
        raise RuntimeError(f'{group}: audited factor-one anchor required')
    anchor = anchors[0]['SCED_objective_CNY']
    setup_font()
    if group == 'markup':
        fig,grid = plt.subplots(2,2,figsize=(11,8.4))
        axes = grid.ravel()
    else:
        fig,axes = plt.subplots(1,2,figsize=(11,4.8),gridspec_kw={'width_ratios':[1.1,1]})
    x = np.arange(len(rows))
    bottom = np.zeros(len(rows))
    for i in (1,2,3):
        values = np.array([row.get(f'CRVRC_{i}_MWh',0.) if row['state']=='complete' else 0.
                           for row in rows])
        axes[0].bar(x,values,bottom=bottom,color=COLORS[i-1],label=f'CRVRC-{i}')
        bottom += values
    for j,row in enumerate(rows):
        if row['state'] == 'complete':
            axes[0].annotate(f'{bottom[j]:.2f}',(j,bottom[j]),xytext=(0,4),
                             textcoords='offset points',ha='center',fontsize=9)
        else:
            marker = '×' if row['state']=='infeasible' else '…'
            axes[0].text(j,.03,marker,ha='center',va='bottom',fontsize=17,color='#a84a34')
    axes[0].set(title='虚拟备用中标量与成员构成',ylabel='中标能量 / MWh',
                ylim=(0,max(1,max(bottom)*1.22)))
    if group == 'markup':
        handles,labels=axes[0].get_legend_handles_labels()
        fig.legend(handles,labels,loc='upper left',bbox_to_anchor=(.07,.91),
                   ncol=3,frameon=False,fontsize=9)
    else:
        axes[0].legend(loc='upper left',frameon=False,fontsize=9)
    deltas = [row.get('SCED_objective_CNY',np.nan)-anchor for row in rows]
    for j,(row,value) in enumerate(zip(rows,deltas)):
        if row['state'] == 'complete':
            axes[1].scatter(j,value,s=75,color='#19647e',zorder=3)
            shown = 0. if abs(value) < .05 else value
            axes[1].annotate(f'{shown:+.1f}',(j,value),xytext=(0,8),
                             textcoords='offset points',ha='center',fontsize=9)
        else:
            marker = '不可行' if row['state']=='infeasible' else '待求解'
            axes[1].text(j,0,marker,ha='center',va='bottom',rotation=45,fontsize=8,color='#a84a34')
    axes[1].axhline(0,color='#6c7880',lw=1)
    finite = np.array([v for v in deltas if np.isfinite(v)])
    scale=max(1.,float(np.max(abs(finite))))
    low = -0.08*scale if np.min(finite) >= -1e-4 else -1.2*scale
    axes[1].set(ylim=(low,1.2*scale),title='相对1倍系数的采购目标差额',
                ylabel='SCED目标差额 / 元')
    if group == 'markup':
        for i in (1,2):
            active = [row['state']=='complete' and row.get(f'CRVRC_{i}_MWh',0)>1e-6 for row in rows]
            for ax,metric_field in ((axes[2],f'CRVRC_{i}_DCO_increment_over_DR_CNY'),
                                    (axes[3],f'CRVRC_{i}_GO_profit_bid_proxy_CNY')):
                values = [row.get(metric_field,np.nan) if yes else np.nan for row,yes in zip(rows,active)]
                ax.plot(x,values,marker='o',lw=1.8,color=COLORS[i-1],label=f'CRVRC-{i}')
        axes[2].set(title='数据中心相对DR的收益差额',ylabel='DCO净收益减DR外部收益 / 元')
        axes[3].set(title='配套机组报价成本代理利润',ylabel='GO分配收入减报价成本 / 元')
        for ax in axes[2:]:
            ax.axhline(0,color='#6c7880',lw=1)
            ax.legend(frameon=False,fontsize=9)
        fig.text(.5,.055,'CRVRC-3在五点均未中标；GO利润仅以报价成本为代理。',
                 ha='center',fontsize=9,color='#465765')
    for ax in axes:
        ax.set_xticks(x,[f'{row[field]:g}' for row in rows])
        ax.set_xlabel(label)
        ax.grid(axis='y',color='#dbe3e9',zorder=0)
        ax.set_axisbelow(True)
        ax.spines[['top','right']].set_visible(False)
    fig.suptitle(f'{question}  区域3正备用需求固定{demand:g} MW'+('（部分结果）' if partial else ''),fontsize=13)
    fig.text(.06,.012,'仅比较离散工况；×为不可行，…为未核验；差额是采购目标而非真实资源成本。',
             fontsize=9,color='#465765')
    fig.tight_layout(rect=(0,.08 if group=='markup' else .06,1,.93))
    FIGURES.mkdir(parents=True,exist_ok=True)
    name=f'server_scan_{group}'+('_partial' if partial else '')
    fig.savefig(FIGURES/f'{name}.png',dpi=180)
    fig.savefig(FIGURES/f'{name}.pdf')
    plt.close(fig)
    record_sources(group,rows,name)
    return name,len(rows),sum(row['state']=='complete' for row in rows),sum(row['state']=='infeasible' for row in rows)


def plot_joint(allow_partial):
    rows=collect('joint')
    partial=require_complete(rows,allow_partial)
    setup_font()
    bs=sorted(set(row['bandwidth_factor'] for row in rows))
    av=sorted(set(row['destination_reserve_factor'] for row in rows))
    matrix=np.full((len(av),len(bs)),np.nan)
    states={}
    for row in rows:
        i=av.index(row['destination_reserve_factor']);j=bs.index(row['bandwidth_factor'])
        states[i,j]=row['state']
        if row['state']=='complete':matrix[i,j]=row['virtual_reserve_MWh']
    bounded_label=None
    certificate=RESULTS/'joint_bandwidth_availability_corner_bounds.csv'
    if certificate.exists():
        with certificate.open(encoding='utf-8-sig',newline='') as handle:
            bounded=list(csv.DictReader(handle))
        if len(bounded)!=1 or bounded[0]['joint_award_optimality']!='UNPROVEN':
            raise RuntimeError('Joint-corner certificate is malformed')
        bounded_label=f"限时可行解 {float(bounded[0]['joint_exported_award_MWh']):.2f} MWh\n最优中标量未证"
    fig,ax=plt.subplots(figsize=(6.6,5.5))
    cmap=plt.cm.YlGnBu.copy();cmap.set_bad('#e7ebef')
    image=ax.imshow(np.ma.masked_invalid(matrix),cmap=cmap,vmin=0,
                    vmax=max(1.,float(np.nanmax(matrix))))
    for (i,j),state in states.items():
        if state=='complete': label=f'{matrix[i,j]:.2f} MWh'
        elif state=='infeasible':label='不可行'
        elif bounded_label and av[i]==.02 and bs[j]==.02:label=bounded_label
        else:label='待求解'
        color='white' if np.isfinite(matrix[i,j]) and matrix[i,j]>.55*np.nanmax(matrix) else '#263b47'
        ax.text(j,i,label,ha='center',va='center',fontsize=10,color=color)
    ax.set_xticks(range(len(bs)),[f'{x:g}' for x in bs])
    ax.set_yticks(range(len(av)),[f'{x:g}' for x in av])
    ax.set(xlabel='迁移带宽系数',ylabel='联合体机组配套申报上限系数',
           title='带宽与配套申报量共同作用'+('（部分结果）' if partial else ''))
    fig.colorbar(image,ax=ax,label='联合体虚拟备用中标量 / MWh')
    fig.text(.08,.015,'区域3正备用需求固定105 MW；灰色单元仅有有界可行解，不用于最优中标量比较。',fontsize=9,color='#465765')
    fig.tight_layout(rect=(0,.05,1,1))
    FIGURES.mkdir(parents=True,exist_ok=True)
    name='server_scan_joint'+('_partial' if partial else '')
    fig.savefig(FIGURES/f'{name}.png',dpi=180)
    fig.savefig(FIGURES/f'{name}.pdf')
    plt.close(fig)
    record_sources('joint',rows,name)
    return name,len(rows),sum(row['state']=='complete' for row in rows),sum(row['state']=='infeasible' for row in rows)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--group',choices=[*AXES,'joint','all'],default='all')
    parser.add_argument('--allow-partial',action='store_true')
    args=parser.parse_args()
    groups=[*AXES,'joint'] if args.group=='all' else [args.group]
    progress=Progress(len(groups),'服务器敏感性图表')
    records=[]
    for group in groups:
        name,total,complete,infeasible=(plot_joint(args.allow_partial) if group=='joint'
                                        else plot_axis(group,args.allow_partial))
        records.append(dict(group=group,figure=name,total=total,audited_complete=complete,
                            infeasible=infeasible,partial=name.endswith('_partial')))
        progress.step(f'{group}: {complete}/{total} 已审计可行、{infeasible} 不可行，图 {name}')
    index=RESULTS/'server_scan_figure_index.csv'
    if index.exists():
        with index.open(newline='',encoding='utf-8-sig') as handle:
            previous=list(csv.DictReader(handle))
        updated={record['group'] for record in records}
        records=[record for record in previous if record['group'] not in updated]+records
    write_csv(index,records)
    index.write_bytes(index.read_bytes().replace(b'\r\n',b'\n'))


if __name__=='__main__':
    main()
