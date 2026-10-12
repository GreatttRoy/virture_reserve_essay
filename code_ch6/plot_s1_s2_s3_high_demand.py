"""Audited same-demand S0/S1/S2/S3 comparison with honest MIP bounds."""
import json

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .common import FIGURES, RESULTS, ROOT, Progress, sha256, write_csv


CASES = (
    ('仅常规备用', 'members_none_d3p5'),
    ('内生DR（S1）', 'S1_d3p5_robust_export'),
    ('窄带宽联合体（S2）', 'S2_d3p5'),
    ('宽带宽联合体（S3）', 'diag_demand3p5_fixed'),
)


def main():
    progress=Progress(7,'同需求四场景区间图')
    task_sha=sha256(RESULTS/'task_samples.csv')
    rows=[];sources=[RESULTS/'task_samples.csv']
    offer_sha=None;physical_sha=None
    for label,tag in CASES:
        status_path=RESULTS/f'{tag}_status.json'
        audit_path=RESULTS/f'{tag}_independent_audit.json'
        robust_path=RESULTS/f'{tag}_robust_box_audit.json'
        status=json.loads(status_path.read_text(encoding='utf-8'))
        audit=json.loads(audit_path.read_text(encoding='utf-8'))
        robust=json.loads(robust_path.read_text(encoding='utf-8'))
        if (status.get('SCED_status')!=2 or not status.get('exports_complete')
                or audit.get('status')!='PASS' or robust.get('status')!='PASS'):
            raise RuntimeError(f'{tag}: audited fixed-integer SCED or robust check missing')
        physical={k:v for k,v in robust['input_sha256'].items() if k!='task_samples.csv'}
        if physical_sha is None:
            physical_sha=physical
        elif physical!=physical_sha:
            raise RuntimeError(f'{tag}: network, center, wind or generator source differs')
        if tag.startswith('S1_'):
            if (status.get('reserve_demand_factor')!=3.5
                    or status.get('region3_up_demand_MW')!=122.5
                    or status['input_sha256']['task_samples.csv']!=task_sha):
                raise RuntimeError('S1 demand or task samples differ')
            lower=float(status['SCUC_best_bound_CNY'])
            upper=float(status['SCED_objective_CNY'])
            gap=float(status['SCUC_gap'])
            dr=float(audit['paid_DR_down_MWh'])
            virtual=0.
        else:
            if (status.get('sensitivity_changes',{}).get('reserve_demand_factor')!=3.5
                    or status.get('task_samples_sha256',task_sha)!=task_sha):
                raise RuntimeError(f'{tag}: demand or task samples differ')
            if offer_sha is None:
                offer_sha=status['offer_sha256']
            elif status['offer_sha256']!=offer_sha:
                raise RuntimeError(f'{tag}: offer source differs')
            upper=float(status['SCED_objective_CNY'])
            gap=float(status['gap'])
            lower=float(status.get('best_bound_CNY',upper*(1-gap)))
            reserve_path=RESULTS/f'{tag}_reserve.csv'
            reserve=pd.read_csv(reserve_path)
            virtual=float(reserve.quantity_MW.sum()*.25)
            dr=0.
            sources.append(reserve_path)
        if lower>upper+1e-4 or gap>0.001+1e-9:
            raise RuntimeError(f'{tag}: lower bound or MIP gap invalid')
        rows.append(dict(label=label,run_id=tag,lower_bound_CNY=lower,
                         feasible_objective_CNY=upper,SCUC_gap=gap,
                         paid_DR_down_MWh=dr,virtual_reserve_MWh=virtual,
                         bandwidth_factor=status.get('bandwidth_factor','')))
        sources.extend([status_path,audit_path,robust_path])
        progress.step(f'{label}：可行目标 {upper:,.2f} 元，下界 {lower:,.2f} 元')
    reference=rows[-1]['feasible_objective_CNY']
    for row in rows:
        row['lower_minus_S3_CNY']=row['lower_bound_CNY']-reference
        row['feasible_minus_S3_CNY']=row['feasible_objective_CNY']-reference
    if not rows[0]['lower_bound_CNY']>reference:
        raise RuntimeError('No-member comparison no longer proves lower procurement objective')
    if not rows[2]['lower_bound_CNY']<reference<rows[2]['feasible_objective_CNY']:
        raise RuntimeError('S2/S3 interval relationship changed; revise interpretation')
    metrics=RESULTS/'S1_S2_S3_high_demand_bounds.csv'
    write_csv(metrics,rows)
    progress.step('保存四场景同口径数值和严格结论边界')

    plt.rcParams['font.sans-serif']=['Arial Unicode MS','PingFang SC','DejaVu Sans']
    plt.rcParams['axes.unicode_minus']=False
    fig,(ax,bx)=plt.subplots(1,2,figsize=(12.4,5.2),gridspec_kw={'width_ratios':[1.5,1]})
    colors=['#798d98','#dc9345','#ad78a4','#19647e']
    x=np.arange(len(rows))
    for i,(row,color) in enumerate(zip(rows,colors)):
        lo=row['lower_minus_S3_CNY']/1000
        hi=row['feasible_minus_S3_CNY']/1000
        ax.plot([lo,hi],[i,i],color=color,lw=8,solid_capstyle='round',alpha=.82)
        ax.plot(lo,i,marker='|',markersize=16,color='#253846',markeredgewidth=1.8)
        ax.plot(hi,i,marker='o',markersize=7,color=color,markeredgecolor='#253846')
        ax.annotate(f'[{lo:+.2f}, {hi:+.2f}]',xy=(hi,i),xytext=(8,0),
                    textcoords='offset points',va='center',fontsize=9)
    ax.axvline(0,color='#19647e',lw=1,ls='--')
    ax.set_yticks(x,[r['label'] for r in rows])
    ax.set_ylim(3.5,-.5)
    ax.set_xlim(-2.2,7.6)
    ax.set_xlabel('采购目标相对S3 / 千元（越低越好）')
    ax.set_title('点估计下降，但S1/S2与S3区间重叠')
    ax.grid(axis='x',color='#e1e7eb')
    bx.barh(x,[r['virtual_reserve_MWh'] for r in rows],color=colors,height=.55)
    for i,row in enumerate(rows):
        bx.text(row['virtual_reserve_MWh']+.8,i,f"{row['virtual_reserve_MWh']:.2f} MWh",
                va='center',fontsize=9)
    bx.set_yticks(x,['']*len(rows))
    bx.set_ylim(3.5,-.5)
    bx.set_xlim(0,55)
    bx.set_xlabel('虚拟备用中标电量 / MWh')
    bx.set_title('带宽放宽时交付量增加')
    bx.grid(axis='x',color='#e1e7eb')
    for panel in (ax,bx):
        panel.set_axisbelow(True)
        panel.spines[['top','right']].set_visible(False)
    fig.suptitle('区域3正备用需求122.5 MW的四场景对照',fontsize=14)
    fig.text(.5,.035,'区间端点分别为SCUC严格下界与已导出可行目标；三组联合体使用同一报价、任务和机组输入。'
             'S1付费DR为0 MWh。',ha='center',fontsize=8.5,color='#4b5b68')
    fig.tight_layout(rect=(0,.075,1,.95))
    FIGURES.mkdir(parents=True,exist_ok=True)
    png=FIGURES/'S1_S2_S3_high_demand_bounds.png'
    pdf=FIGURES/'S1_S2_S3_high_demand_bounds.pdf'
    fig.savefig(png,dpi=180);fig.savefig(pdf);plt.close(fig)
    progress.step('保存PNG/PDF并核对标签与误差区间')
    manifest=FIGURES/'S1_S2_S3_high_demand_bounds_manifest.csv'
    write_csv(manifest,[dict(path=str(path.relative_to(ROOT)),sha256=sha256(path))
                        for path in [*sources,metrics,png,pdf]])
    progress.step('保存输入与成图哈希')


if __name__=='__main__':
    main()
