"""Plot matched 105 MW demand cases solved with the same arrival tolerance."""
import hashlib
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .common import RESULTS, FIGURES, Progress, write_csv


CASES = [('diag_demand3_bw0p02_fixed', .02),
         ('diag_demand3_bw0p1_fixed', .1),
         ('diag_demand3_bw1_fixed', 1.)]


def main():
    progress = Progress(4, '同口径带宽诊断图')
    rows = []
    sources = []
    for tag, bandwidth in CASES:
        status_path = RESULTS / f'{tag}_status.json'
        status = json.loads(status_path.read_text())
        if not status.get('exports_complete') or status['solver_status'] != 2:
            raise ValueError(f'Incomplete case: {tag}')
        assert abs(status['bandwidth_factor'] - bandwidth) < 1e-12
        assert status['sensitivity_changes']['reserve_demand_factor'] == 3
        audit_path = RESULTS / f'{tag}_independent_audit.json'
        assert json.loads(audit_path.read_text())['status'] == 'PASS'
        reserve_path = RESULTS / f'{tag}_reserve.csv'
        grouped = pd.read_csv(reserve_path).groupby('consortium').quantity_MW.sum() / 4
        rows.append(dict(run_id=tag, bandwidth_factor=bandwidth,
                         source_up_reserve_MW=105,
                         SCED_objective_CNY=status['SCED_objective_CNY'],
                         **{name.replace('-', '_')+'_MWh': float(grouped.get(name, 0))
                            for name in ['CRVRC-1', 'CRVRC-2', 'CRVRC-3']}))
        sources += [status_path, audit_path, reserve_path]
    progress.step('三点输入、状态与审计核对')
    wide_cost = rows[-1]['SCED_objective_CNY']
    for row in rows:
        row['incremental_objective_vs_wide_CNY'] = row['SCED_objective_CNY'] - wide_cost
    metric_path = RESULTS / 'bandwidth_scan_metrics.csv'
    write_csv(metric_path, rows)
    metric_path.write_bytes(metric_path.read_bytes().replace(b'\r\n', b'\n'))
    progress.step('比较指标CSV')
    plt.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'PingFang SC', 'DejaVu Sans']
    plt.rcParams['axes.unicode_minus'] = False
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.6), gridspec_kw={'width_ratios': [1.2, 1]})
    x = np.arange(len(rows))
    bottom = np.zeros(len(rows))
    colors = ['#177e89', '#f1a340', '#8a69a6']
    for i, name in enumerate(['CRVRC_1_MWh', 'CRVRC_2_MWh', 'CRVRC_3_MWh']):
        vals = np.array([row[name] for row in rows])
        axes[0].bar(x, vals, bottom=bottom, color=colors[i], label=name.replace('_', '-').replace('-MWh', ''))
        bottom += vals
    axes[0].set(ylabel='联合体备用中标量 / MWh', title='中标容量与成员构成', ylim=(0, max(bottom)*1.25+1))
    axes[0].legend(frameon=False, fontsize=9)
    for i, value in enumerate(bottom):
        axes[0].text(i, value+.25, f'{value:.2f}', ha='center', fontsize=10)
    delta = [row['incremental_objective_vs_wide_CNY'] for row in rows]
    axes[1].bar(x, delta, color='#6d8291')
    axes[1].set(ylabel='相对1倍带宽的采购目标差额 / 元', title='相同备用需求下的目标值差额')
    for i, value in enumerate(delta):
        axes[1].text(i, value+max(delta)*.025+1, f'{value:.2f}', ha='center', fontsize=10)
    axes[1].set_ylim(0, max(delta)*1.23+1)
    for ax in axes:
        ax.set_xticks(x, ['0.02倍', '0.1倍', '1倍'])
        ax.set_xlabel('迁移链路带宽系数')
        ax.spines[['top', 'right']].set_visible(False)
        ax.grid(axis='y', color='#dbe3e9', zorder=0)
        ax.set_axisbelow(True)
    fig.suptitle('区域3正备用需求固定为105 MW', fontsize=14)
    fig.text(.08, .015, '仅比较相同通信约束与求解容差的已求解点；差额为模型采购目标，不等于社会资源成本。',
             fontsize=9, color='#465765')
    fig.tight_layout(rect=(0, .05, 1, .95))
    FIGURES.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURES / 'bandwidth_scan.png', dpi=180)
    fig.savefig(FIGURES / 'bandwidth_scan.pdf')
    plt.close(fig)
    progress.step('PNG/PDF图像')
    manifest = [{'path': str(p.relative_to(RESULTS.parents[2])),
                 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()}
                for p in [*sources, metric_path]]
    manifest_path = FIGURES / 'bandwidth_scan_manifest.csv'
    write_csv(manifest_path, manifest)
    manifest_path.write_bytes(manifest_path.read_bytes().replace(b'\r\n', b'\n'))
    progress.step('输入哈希清单')


if __name__ == '__main__':
    main()
