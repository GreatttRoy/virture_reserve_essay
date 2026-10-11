"""CSV-driven deadline input/DR diagnostic, not a consortium market result."""
import json

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .common import FIGURES, RESULTS, Progress, sha256, write_csv
from .deadline_case import task_samples_for_deadline


DEADLINES = (63, 71, 79, 87, 95)
COLORS = {'CRVRC-1':'#19647e','CRVRC-2':'#d98731','CRVRC-3':'#755c9d'}


def main():
    progress=Progress(len(DEADLINES)+2,'截止时间DR诊断图')
    centers=pd.read_csv(RESULTS/'centers.csv')
    profiles={};rows=[]
    sources=[RESULTS/'centers.csv',RESULTS/'deadline_input_scan_metrics.csv',
             RESULTS/'deadline_input_scan_provenance.json',RESULTS/'deadline_dr_capacity_bounds.csv']
    for deadline in DEADLINES:
        tag=f'deadline_{deadline}'
        path=task_samples_for_deadline(deadline)
        status_path=RESULTS/f'{tag}_DR_pool_status.json'
        status=json.loads(status_path.read_text(encoding='utf-8'))
        metrics_path=RESULTS/f'{tag}_DR_pool_metrics.csv'
        trajectory_path=RESULTS/f'{tag}_DR_pool_trajectory.csv'
        if (status.get('status')!='COMPLETE' or status.get('deadline_period')!=deadline
                or status.get('task_samples_sha256')!=sha256(path)
                or status.get('metrics_sha256')!=sha256(metrics_path)
                or status.get('trajectory_sha256')!=sha256(trajectory_path)):
            raise RuntimeError(f'{tag}: DR result/provenance is incomplete')
        sample=pd.read_csv(path)
        nominal=sample[sample['sample']==0].merge(
            centers[['center','alpha_MWh_per_task']],on='center',validate='many_to_one')
        nominal['task_power_MW']=nominal.baseline_rate_tasks_per_h*nominal.alpha_MWh_per_task
        profiles[deadline]=nominal.groupby('t').task_power_MW.sum()
        dr=pd.read_csv(metrics_path)
        if set(dr.consortium)!=set(COLORS) or not (dr.status=='POOL_OPTIMUM_NETWORK_NOT_YET_CHECKED').all():
            raise RuntimeError(f'{tag}: unexpected DR pool scope')
        for item in dr.itertuples():
            rows.append(dict(deadline_period=deadline,deadline_hour=(deadline+1)*.25,
                             consortium=item.consortium,DR_income_CNY=float(item.income_nominal_CNY),
                             pool_cap_MW=float(item.pool_cap_MW),
                             status='DR_POOL_OPTIMUM_NETWORK_NOT_YET_CHECKED'))
        sources.extend([path,status_path,metrics_path,trajectory_path])
        progress.step(f'tD={deadline}：任务时序与DR收益来源校验通过')
    anchor={r['consortium']:r['DR_income_CNY'] for r in rows if r['deadline_period']==95}
    if max(abs(r['DR_income_CNY']-anchor[r['consortium']]) for r in rows)>1e-4:
        raise RuntimeError('DR income is no longer invariant; revise figure narrative')
    metrics=RESULTS/'deadline_dr_diagnostic_metrics.csv'
    write_csv(metrics,rows);metrics.write_bytes(metrics.read_bytes().replace(b'\r\n',b'\n'))
    progress.step('五档DR收入在数值精度内相同；保存作图指标')
    plt.rcParams['font.sans-serif']=['Arial Unicode MS','PingFang SC','DejaVu Sans']
    plt.rcParams['axes.unicode_minus']=False
    fig,axes=plt.subplots(1,2,figsize=(11.4,4.8))
    hours=np.arange(96)*.25
    for deadline,color,label in [(63,'#19647e','16 h 截止'),(79,'#d98731','20 h 截止'),(95,'#6c7880','24 h 截止')]:
        axes[0].plot(hours,profiles[deadline].to_numpy(),lw=1.8,color=color,label=label)
    axes[0].axvline(16,color='#19647e',lw=1,ls='--')
    axes[0].axvspan(10,12,color='#f2d9a8',alpha=.55,label='付费DR时窗')
    axes[0].set(xlim=(8,24),xlabel='时间 / h',ylabel='全部中心任务处理功率 / MW',
                title='同一批任务如何随截止时间重排？')
    axes[0].legend(frameon=False,loc='upper right')
    for consortium,color in COLORS.items():
        values=[next(r['DR_income_CNY'] for r in rows if r['deadline_period']==d and r['consortium']==consortium)
                for d in DEADLINES]
        axes[1].plot([(d+1)*.25 for d in DEADLINES],values,marker='o',lw=2,color=color,label=consortium)
        axes[1].annotate(f'{values[-1]:.0f}',(24,values[-1]),xytext=(4,0),
                         textcoords='offset points',va='center',fontsize=9)
    axes[1].set(xlim=(15.4,24.8),xticks=[16,18,20,22,24],xlabel='任务截止时间 / h',
                ylabel='DR名义收入 / 元',title='现有DR设置下，外部收益是否变化？')
    axes[1].legend(frameon=False,loc='center right')
    for ax in axes:
        ax.grid(axis='y',color='#dce3e8',lw=.8);ax.set_axisbelow(True)
        ax.spines[['top','right']].set_visible(False)
    fig.text(.5,.025,'五档无迁移DR收入相同；报价已逐档重算，只有95档得到经审计的联合市场结果，不能推断虚拟备用不受截止时间影响。',
             ha='center',fontsize=9,color='#536271')
    fig.tight_layout(rect=[0,.06,1,1])
    FIGURES.mkdir(parents=True,exist_ok=True)
    name='deadline_dr_diagnostic';png=FIGURES/f'{name}.png';pdf=FIGURES/f'{name}.pdf'
    fig.savefig(png,dpi=180,bbox_inches='tight');fig.savefig(pdf,bbox_inches='tight')
    plt.close(fig)
    manifest=FIGURES/f'{name}_manifest.csv'
    write_csv(manifest,[dict(file=str(p.relative_to(RESULTS.parent.parent)),sha256=sha256(p))
                        for p in [*sources,metrics,png,pdf]])
    manifest.write_bytes(manifest.read_bytes().replace(b'\r\n',b'\n'))
    progress.step('保存PNG、PDF及CSV来源哈希')


if __name__=='__main__':main()
