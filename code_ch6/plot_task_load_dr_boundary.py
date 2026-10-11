"""Visualize workload DR outside options and no-migration capacity boundary.

This is a preparation/DR diagnostic, not a consortium market sensitivity plot.
"""
import json

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .common import FIGURES, RESULTS, Progress, sha256, write_csv


FEASIBLE = [(0.5, 'task_load_0p5'), (1.0, 'task_load_1p0'),
            (1.5, 'task_load_1p5'), (2.0, 'task_load_2p0')]
COLORS = {'CRVRC-1': '#19647e', 'CRVRC-2': '#d98731', 'CRVRC-3': '#755c9d'}


def main():
    progress = Progress(len(FEASIBLE) + 2, '任务负载DR边界诊断图')
    rows = []
    sources = [RESULTS/'task_load_input_scan_metrics.csv',
               RESULTS/'task_load_input_scan_provenance.json',
               RESULTS/'task_load_dr_capacity_bounds.csv']
    for factor, tag in FEASIBLE:
        status_path = RESULTS/f'{tag}_DR_pool_status.json'
        status = json.loads(status_path.read_text(encoding='utf-8'))
        metrics_path = RESULTS/f'{tag}_DR_pool_metrics.csv'
        trajectory_path = RESULTS/f'{tag}_DR_pool_trajectory.csv'
        if (status.get('status') != 'COMPLETE' or status.get('task_load_factor') != factor
                or sha256(metrics_path) != status.get('metrics_sha256')
                or sha256(trajectory_path) != status.get('trajectory_sha256')
                or sha256(RESULTS/status['task_samples_file']) != status.get('task_samples_sha256')):
            raise RuntimeError(f'{tag}: DR optimum/provenance not complete')
        m = pd.read_csv(metrics_path)
        if set(m.consortium) != set(COLORS) or not (m.status == 'POOL_OPTIMUM_NETWORK_NOT_YET_CHECKED').all():
            raise RuntimeError(f'{tag}: unexpected DR pool metric scope')
        for item in m.itertuples():
            rows.append(dict(factor=factor, consortium=item.consortium,
                             DR_income_CNY=float(item.income_nominal_CNY),
                             DR_pool_cap_MW=float(item.pool_cap_MW),
                             state='DR_POOL_OPTIMUM_NETWORK_NOT_YET_CHECKED'))
        sources.extend([status_path, metrics_path, trajectory_path,
                        RESULTS/status['task_samples_file']])
        progress.step(f'{factor:g}倍：三个DR资源池最优结果和哈希通过')
    bound = pd.read_csv(RESULTS/'task_load_dr_capacity_bounds.csv')
    count = bound.groupby(['factor','consortium']).zero_loss_DR_ruled_out_by_capacity.sum()
    if int(count.loc[3.0].sum()) != 24 or int(count.loc[4.0].sum()) != 61:
        raise RuntimeError('Overload sample counts changed; review scan before plotting')
    for factor in sorted(bound.factor.unique()):
        for consortium in COLORS:
            rows.append(dict(factor=factor, consortium=consortium, DR_income_CNY=np.nan,
                             DR_pool_cap_MW=np.nan,
                             overloaded_samples=int(count.loc[factor,consortium]),
                             state='CAPACITY_BOUND_ONLY'))
    metrics = RESULTS/'task_load_dr_boundary_metrics.csv'
    write_csv(metrics, rows, fields=['factor','consortium','DR_income_CNY','DR_pool_cap_MW',
                                     'overloaded_samples','state'])
    metrics.write_bytes(metrics.read_bytes().replace(b'\r\n', b'\n'))
    progress.step('汇总四档DR最优收益和六档处理能力下界')
    plt.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'PingFang SC', 'DejaVu Sans']
    plt.rcParams['axes.unicode_minus'] = False
    fig, axes = plt.subplots(1, 2, figsize=(11.4, 4.8))
    x = np.array([f for f, _ in FEASIBLE])
    for consortium, color in COLORS.items():
        y = [next(r['DR_income_CNY'] for r in rows if r['state'].startswith('DR_POOL')
                  and r['factor'] == f and r['consortium'] == consortium) for f in x]
        axes[0].plot(x, y, marker='o', lw=2, color=color, label=consortium)
        axes[0].annotate(f'{y[-1]:.0f}', (x[-1],y[-1]), xytext=(5,0),
                         textcoords='offset points', va='center', fontsize=9)
    axes[0].set(xlim=(.4,2.23), xticks=x, xlabel='任务量 / 基准任务量',
                ylabel='DR名义收入 / 元', title='负载增加时，常规DR外部收益如何变化？')
    axes[0].legend(frameon=False, loc='upper left')
    factors = np.array(sorted(bound.factor.unique()))
    bottoms = np.zeros(len(factors))
    for consortium, color in COLORS.items():
        values = np.array([count.loc[f,consortium] for f in factors])
        axes[1].bar(factors, values, bottom=bottoms, width=.34, color=color, label=consortium)
        bottoms += values
    for f, total in zip(factors,bottoms):
        if total > 0:
            axes[1].annotate(f'{int(total)}', (f,total), xytext=(0,3),
                             textcoords='offset points', ha='center', fontsize=9)
    axes[1].set(xlim=(.25,4.35), xticks=factors, xlabel='任务量 / 基准任务量',
                ylabel='超过本中心全天处理上限的资源池·样本数',
                title='无迁移DR在何处触及零损失边界？', ylim=(0,68))
    axes[1].legend(frameon=False, loc='upper left')
    axes[1].text(3,48,'3倍DR求解：不可行',ha='center',fontsize=9,color='#a44b36')
    for ax in axes:
        ax.grid(axis='y', color='#dce3e8', linewidth=.8)
        ax.set_axisbelow(True)
        ax.spines[['top','right']].set_visible(False)
    fig.text(.5,.025,'左：资源池独立DR最优，尚未网络校核；右：无迁移处理能力的必要条件。3/4倍不能据此判定联合体不可行。',
             ha='center',fontsize=9,color='#536271')
    fig.tight_layout(rect=[0,.06,1,1])
    FIGURES.mkdir(parents=True,exist_ok=True)
    name='task_load_dr_boundary'
    png=FIGURES/f'{name}.png';pdf=FIGURES/f'{name}.pdf'
    fig.savefig(png,dpi=180,bbox_inches='tight');fig.savefig(pdf,bbox_inches='tight')
    plt.close(fig)
    manifest=FIGURES/f'{name}_manifest.csv'
    write_csv(manifest,[dict(file=str(p.relative_to(RESULTS.parent.parent)),sha256=sha256(p))
                        for p in [*sources,metrics,png,pdf]])
    manifest.write_bytes(manifest.read_bytes().replace(b'\r\n',b'\n'))
    progress.step('保存图像、PDF及输入来源哈希')


if __name__ == '__main__':
    main()
