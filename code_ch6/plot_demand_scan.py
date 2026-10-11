"""Plot the actually solved source-reserve demand points without interpolation."""
import hashlib
import json
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from .common import RESULTS, FIGURES, Progress, write_csv


def main():
    progress = Progress(4, '备用需求离散诊断图')
    cases = [('diag_demand1_fixed', 1), ('diag_demand2_fixed', 2),
             ('diag_demand2p5_fixed', 2.5),
             ('diag_demand3_bw1_fixed', 3), ('diag_demand4_fixed', 4)]
    rows = []
    sources = []
    for tag, factor in cases:
        status_path = RESULTS / f'{tag}_status.json'
        status = json.loads(status_path.read_text())
        sources.append(status_path)
        assert float(status.get('sensitivity_changes', {}).get('reserve_demand_factor', 1)) == factor
        if status.get('exports_complete'):
            audit_path = RESULTS / f'{tag}_independent_audit.json'
            assert json.loads(audit_path.read_text())['status'] == 'PASS'
            reserve_path = RESULTS / f'{tag}_reserve.csv'
            reserve = pd.read_csv(reserve_path)
            sources.extend([reserve_path, audit_path])
            award = float(reserve.quantity_MW.sum() / 4)
            state = 'feasible'
        else:
            assert status['solver_status'] == 3
            award = float('nan')
            state = 'infeasible'
        rows.append({'run_id': tag, 'demand_factor': factor,
                     'source_up_reserve_MW': 35 * factor,
                     'virtual_reserve_MWh': award, 'state': state})
    progress.step('五个已计算点与可行性核对')
    output = RESULTS / 'demand_scan_metrics.csv'
    write_csv(output, rows)
    output.write_bytes(output.read_bytes().replace(b'\r\n', b'\n'))
    progress.step('逐点指标CSV')
    plt.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'PingFang SC', 'DejaVu Sans']
    plt.rcParams['axes.unicode_minus'] = False
    fig, ax = plt.subplots(figsize=(9.0, 4.8))
    for row in rows:
        x = row['source_up_reserve_MW']
        if row['state'] == 'feasible':
            y = row['virtual_reserve_MWh']
            ax.scatter(x, y, s=130, color='#177e89' if y else '#606c76', zorder=3)
            ax.annotate(f'{y:g} MWh', (x, y), xytext=(0, 11),
                        textcoords='offset points', ha='center', fontsize=10)
        else:
            ax.axvline(x, color='#be5a38', linestyle=':', linewidth=1.2, alpha=.55)
            ax.annotate('不可行\n无中标量', (x, 6), ha='center', va='center',
                        fontsize=10, color='#a1472c')
    ax.set(xlim=(27, 148), ylim=(-1.8, 13.4),
           xlabel='区域3正备用需求 / MW', ylabel='联合体虚拟备用中标量 / MWh',
           title='已求解需求点：3倍需求点出现虚拟备用中标')
    ax.set_xticks([35, 70, 87.5, 105, 140])
    ax.grid(axis='y', color='#dbe3e9')
    ax.spines[['top', 'right']].set_visible(False)
    fig.text(.12, .02, '各点仅改变区域3正备用需求；未连线表示两点之间未求解。140 MW为不可行工况。',
             fontsize=9, color='#465765')
    fig.tight_layout(rect=(0, .05, 1, 1))
    FIGURES.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURES / 'demand_scan.png', dpi=180)
    fig.savefig(FIGURES / 'demand_scan.pdf')
    plt.close(fig)
    progress.step('PNG/PDF图像')
    manifest = pd.DataFrame([{'path': str(p.relative_to(RESULTS.parents[2])),
                              'sha256': hashlib.sha256(p.read_bytes()).hexdigest()}
                             for p in [*sources, output]])
    manifest_path = FIGURES / 'demand_scan_manifest.csv'
    write_csv(manifest_path, manifest.to_dict('records'))
    manifest_path.write_bytes(manifest_path.read_bytes().replace(b'\r\n', b'\n'))
    progress.step('输入哈希清单')


if __name__ == '__main__':
    main()
