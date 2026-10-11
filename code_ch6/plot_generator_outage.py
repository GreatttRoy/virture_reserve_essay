"""Audited comparison of destination-area physical generator outages."""
import json

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .common import FIGURES, RESULTS, Progress, sha256, write_csv


CASES=(('无停运','diag_demand3p5_fixed',None),
       ('A5停运','outage_A5_d3p5','A5'),
       ('A1停运','outage_A1_d3p5','A1'),
       ('A2停运','outage_A2_d3p5','A2'))


def main():
    progress=Progress(len(CASES)+2,'目的端机组物理停运对照图')
    sources=[];rows=[];base_provenance=None
    for label,run_id,outage in CASES:
        status_path=RESULTS/f'{run_id}_status.json'
        audit_path=RESULTS/f'{run_id}_independent_audit.json'
        status=json.loads(status_path.read_text(encoding='utf-8'))
        audit=json.loads(audit_path.read_text(encoding='utf-8'))
        changes=status.get('sensitivity_changes',{})
        expected_changes={'reserve_demand_factor'}|({'generator_outage'} if outage else set())
        provenance=(status.get('offer_sha256'),
                    status.get('task_samples_sha256') or sha256(RESULTS/status.get('task_samples_file','task_samples.csv')),
                    status.get('dr_metrics_sha256') or sha256(RESULTS/status.get('dr_metrics_file','DR_pool_metrics.csv')))
        if base_provenance is None:
            base_provenance=provenance
        if (status.get('scenario')!='S3' or set(changes)!=expected_changes
                or provenance!=base_provenance
                or status.get('solver_status')!=2 or status.get('gap',1)>.001+1e-10
                or status.get('SCED_status')!=2 or not status.get('exports_complete')
                or audit.get('status')!='PASS'
                or changes.get('reserve_demand_factor')!=3.5
                or changes.get('generator_outage')!=outage):
            raise RuntimeError(f'{run_id}: not a comparable audited outage case')
        paths={key:RESULTS/f'{run_id}_{key}.csv' for key in
               ('reserve','member_economics','dispatch','deadline_losses')}
        dispatch=pd.read_csv(paths['dispatch'])
        if outage and outage in set(dispatch.generator):
            raise RuntimeError(f'{run_id}: outage generator appears in dispatch')
        reserve=pd.read_csv(paths['reserve']).groupby('consortium').quantity_MW.sum()*.25
        members=pd.read_csv(paths['member_economics']).set_index('consortium')
        losses=pd.read_csv(paths['deadline_losses'])
        if losses.loss_tasks.max()>1e-5:
            raise RuntimeError(f'{run_id}: task completion quality differs')
        row=dict(label=label,run_id=run_id,outage_generator=outage,
                 SCUC_gap=status['gap'],objective_CNY=status['SCED_objective_CNY'],
                 total_reserve_MWh=float(reserve.sum()),
                 C1_reserve_MWh=float(reserve.get('CRVRC-1',0)),
                 C2_reserve_MWh=float(reserve.get('CRVRC-2',0)),
                 C3_reserve_MWh=float(reserve.get('CRVRC-3',0)),
                 C1_DCO_over_DR_CNY=float(members.loc['CRVRC-1','DCO_increment_over_DR']),
                 C2_DCO_over_DR_CNY=float(members.loc['CRVRC-2','DCO_increment_over_DR']),
                 C1_GO_bid_proxy_profit_CNY=float(members.loc['CRVRC-1','GO_profit_using_bid_cost_proxy']),
                 C2_GO_bid_proxy_profit_CNY=float(members.loc['CRVRC-2','GO_profit_using_bid_cost_proxy']))
        rows.append(row)
        sources.extend([status_path,audit_path,*paths.values()])
        progress.step(f'{label}：备用{row["total_reserve_MWh"]:.2f}MWh，SCUC间隙{row["SCUC_gap"]:.4%}')
    baseline=rows[0]['objective_CNY']
    for row in rows:
        row['objective_increase_vs_base_CNY']=row['objective_CNY']-baseline
    table=RESULTS/'generator_outage_market_metrics.csv'
    write_csv(table,rows)
    table.write_bytes(table.read_bytes().replace(b'\r\n',b'\n'))
    progress.step('保存四工况审计数据表')

    plt.rcParams['font.sans-serif']=['Arial Unicode MS','PingFang SC','DejaVu Sans']
    plt.rcParams['axes.unicode_minus']=False
    fig,axes=plt.subplots(1,3,figsize=(14,4.7),gridspec_kw={'width_ratios':[1.05,1,1.13]})
    x=np.arange(len(rows));labels=[r['label'] for r in rows]
    c1=np.array([r['C1_reserve_MWh'] for r in rows]);c2=np.array([r['C2_reserve_MWh'] for r in rows])
    axes[0].bar(x,c1,color='#19647e',label='CRVRC-1')
    axes[0].bar(x,c2,bottom=c1,color='#d98731',label='CRVRC-2')
    for i,row in enumerate(rows):
        axes[0].text(i,row['total_reserve_MWh']+1,f'{row["total_reserve_MWh"]:.2f}',ha='center',fontsize=9)
    axes[0].set(ylim=(0,53),ylabel='联合体中标备用 / MWh',title='谁还能提供备用？')
    axes[0].legend(frameon=False,loc='upper right',fontsize=8)
    delta=np.array([r['objective_increase_vs_base_CNY']/10000 for r in rows])
    axes[1].bar(x,delta,color=['#9eacb7','#6b7f4b','#b26555','#b26555'])
    for i,value in enumerate(delta):
        axes[1].text(i,value+0.45,f'{value:.2f}',ha='center',fontsize=9)
    axes[1].set(ylim=(0,32),ylabel='采购目标较无停运增加 / 万元',title='系统采购目标变化')
    width=.34
    axes[2].bar(x-width/2,[r['C1_DCO_over_DR_CNY'] for r in rows],width,
                color='#19647e',label='CRVRC-1数据中心')
    axes[2].bar(x+width/2,[r['C2_DCO_over_DR_CNY'] for r in rows],width,
                color='#d98731',label='CRVRC-2数据中心')
    axes[2].axhline(0,color='#82919b',lw=1)
    axes[2].set(ylabel='DCO净收益减独立DR / 元',title='成员是否跨过外部选择？')
    axes[2].legend(frameon=False,loc='lower right',fontsize=8)
    for ax in axes:
        ax.set_xticks(x,labels)
        ax.grid(axis='y',color='#dce3e8',lw=.8)
        ax.set_axisbelow(True)
        ax.spines[['top','right']].set_visible(False)
    fig.text(.5,.015,'固定3.5倍备用需求、相同任务与网络；物理停运同时改变电能量和备用，采购目标差额不能全归因于虚拟备用。CRVRC-3各点均未中标。',
             ha='center',fontsize=9,color='#536271')
    fig.tight_layout(rect=(0,.07,1,1))
    FIGURES.mkdir(parents=True,exist_ok=True)
    png=FIGURES/'generator_outage_market.png';pdf=FIGURES/'generator_outage_market.pdf'
    fig.savefig(png,dpi=190,bbox_inches='tight')
    fig.savefig(pdf,bbox_inches='tight')
    plt.close(fig)
    manifest=FIGURES/'generator_outage_market_manifest.csv'
    write_csv(manifest,[dict(file=str(p.relative_to(RESULTS.parent.parent)),sha256=sha256(p))
                        for p in [*sources,table,png,pdf]])
    manifest.write_bytes(manifest.read_bytes().replace(b'\r\n',b'\n'))
    progress.step('保存PNG、PDF及来源哈希')


if __name__=='__main__':
    main()
