"""Compare procurement objective bounds at identical 3.5x reserve demand."""
import json

import matplotlib.pyplot as plt
import numpy as np

from .common import FIGURES, RESULTS, ROOT, Progress, sha256, write_csv


def main():
    progress = Progress(5, '3.5倍备用需求下S1与联合体比较图')
    cases = [('仅常规备用', 'members_none_d3p5'),
             ('内生DR（S1）', 'S1_d3p5_robust_export'),
             ('三联合体（S3）', 'diag_demand3p5_fixed')]
    rows = []
    sources = []
    task_digest = sha256(RESULTS / 'task_samples.csv')
    for label, tag in cases:
        status_path = RESULTS / f'{tag}_status.json'
        audit_path = RESULTS / f'{tag}_independent_audit.json'
        status = json.loads(status_path.read_text(encoding='utf-8'))
        audit = json.loads(audit_path.read_text(encoding='utf-8'))
        if audit['status'] != 'PASS' or status['SCED_status'] != 2 or not status['exports_complete']:
            raise RuntimeError(f'{tag}: missing audited optimal fixed-integer SCED')
        if tag.startswith('S1_'):
            robust_path = RESULTS / f'{tag}_robust_box_audit.json'
            robust_audit = json.loads(robust_path.read_text(encoding='utf-8'))
            if robust_audit.get('status') != 'PASS':
                raise RuntimeError('S1 wind-box recourse must pass independent audit')
            sources.append(robust_path)
            if (status['reserve_demand_factor'] != 3.5 or status['region3_up_demand_MW'] != 122.5
                    or status['input_sha256']['task_samples.csv'] != task_digest
                    or audit['reserve_demand_factor'] != 3.5):
                raise RuntimeError('S1 demand, task or audit mismatch')
            upper = status['SCED_objective_CNY']
            lower = status['SCUC_best_bound_CNY']
            gap = status['SCUC_gap']
            dr_MWh = audit['paid_DR_down_MWh']
        else:
            if (status.get('sensitivity_changes',{}).get('reserve_demand_factor') != 3.5
                    or status.get('task_samples_sha256',task_digest) != task_digest):
                raise RuntimeError(f'{tag}: reserve or task condition mismatch')
            upper = status['SCED_objective_CNY']
            gap = status['gap']
            lower = upper*(1-gap)
            dr_MWh = 0.
        rows.append(dict(label=label,run_id=tag,lower_bound_CNY=lower,
                         incumbent_CNY=upper,SCUC_gap=gap,DR_down_MWh=dr_MWh))
        sources.extend([status_path,audit_path])
        progress.step(f'{label}：目标区间[{lower:.2f}, {upper:.2f}]元')
    s3 = rows[2]['incumbent_CNY']
    for row in rows:
        row['lower_vs_S3_CNY'] = row['lower_bound_CNY']-s3
        row['incumbent_vs_S3_CNY'] = row['incumbent_CNY']-s3
    if not rows[0]['lower_bound_CNY'] > s3:
        raise RuntimeError('No-member robust difference is not established')
    if not rows[1]['lower_bound_CNY'] <= s3 <= rows[1]['incumbent_CNY']:
        raise RuntimeError('S1/S3 bound relationship changed; revise interpretation')
    metrics = RESULTS / 'S1_S3_high_demand_bounds.csv'
    write_csv(metrics, rows)
    progress.step('保存最优性区间与不可判定的S1/S3比较')
    plt.rcParams['font.sans-serif'] = ['Arial Unicode MS','PingFang SC','DejaVu Sans']
    plt.rcParams['axes.unicode_minus'] = False
    fig, ax = plt.subplots(figsize=(9.6,4.9))
    colors=['#a2afb9','#d98731','#19647e']
    for i, (row,color) in enumerate(zip(rows,colors)):
        lo=row['lower_vs_S3_CNY']/1000; hi=row['incumbent_vs_S3_CNY']/1000
        ax.plot([lo,hi],[i,i],color=color,lw=9,solid_capstyle='round',alpha=.78)
        ax.plot(lo,i,marker='|',markersize=20,color='#243746',markeredgewidth=2)
        ax.plot(hi,i,marker='o',markersize=8,color=color,markeredgecolor='#243746')
        ax.annotate(f'[{lo:+.2f}, {hi:+.2f}]',xy=(hi,i),xytext=(8,0),
                    textcoords='offset points',va='center',fontsize=10)
    ax.axvline(0,color='#19647e',lw=1.1,ls='--')
    ax.set_yticks(range(len(rows)),[r['label'] for r in rows])
    ax.invert_yaxis()
    ax.set_xlim(-2.2,7.6)
    ax.set_ylim(2.5,-.6)
    ax.set_xlabel('联合采购目标相对 S3 / 千元（越低越好）')
    ax.set_title('3.5倍备用需求：S1 与 S3 的最优性区间是否分开？')
    ax.grid(axis='x',color='#dbe3e9')
    ax.set_axisbelow(True)
    ax.spines[['top','right']].set_visible(False)
    fig.text(.5,.105,'常规备用的下界高于S3目标，可确认联合体降低模型采购目标；S1区间跨过S3，不能判定DR与联合体孰优。',
             ha='center',fontsize=9,color='#344654')
    fig.text(.5,.035,'实心圆为已导出可行目标，竖线为求解下界；S1付费DR中标量为0 MWh，S3虚拟备用为45 MWh。'
             '目标差不是社会福利差。',ha='center',fontsize=8.2,color='#465765')
    fig.tight_layout(rect=(0,.17,1,.97))
    FIGURES.mkdir(parents=True,exist_ok=True)
    name='S1_S3_high_demand_bounds'
    fig.savefig(FIGURES/f'{name}.png',dpi=180)
    fig.savefig(FIGURES/f'{name}.pdf')
    plt.close(fig)
    manifest = FIGURES/f'{name}_manifest.csv'
    write_csv(manifest,[dict(path=str(path.relative_to(ROOT)),sha256=sha256(path))
                        for path in [*sources,metrics]])
    progress.step('保存区间图、PDF与输入哈希')


if __name__=='__main__':
    main()
