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
             ('diag_demand2p5_fixed', 2.5), ('diag_demand3_bw1_fixed', 3),
             ('diag_demand3p5_fixed', 3.5), ('diag_demand3p55_fixed', 3.55),
             ('diag_demand3p625_fixed', 3.625), ('diag_demand3p75_fixed', 3.75),
             ('diag_demand4_fixed', 4)]
    if (RESULTS/'server_demand_3p25_status.json').exists():
        cases.insert(4,('server_demand_3p25',3.25))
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
    progress.step(f'{len(cases)}个已计算点与可行性核对')
    output = RESULTS / 'demand_scan_metrics.csv'
    write_csv(output, rows)
    output.write_bytes(output.read_bytes().replace(b'\r\n', b'\n'))
    progress.step('逐点指标CSV')
    plt.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'PingFang SC', 'DejaVu Sans']
    plt.rcParams['axes.unicode_minus'] = False
    fig, axes = plt.subplots(1, 2, figsize=(11.2, 5.0),
                            gridspec_kw={'width_ratios':[1.1,1]})
    ax, zoom = axes
    for row in rows:
        x = row['source_up_reserve_MW']
        if row['state'] == 'feasible':
            y = row['virtual_reserve_MWh']
            for panel in axes:
                panel.scatter(x, y, s=100, color='#177e89' if y else '#606c76', zorder=3)
            if x < 122:
                ax.annotate(f'{y:g}', (x,y), xytext=(0,9),textcoords='offset points',ha='center',fontsize=9)
            if x>=105:
                zoom.annotate(f'{y:g}',(x,y),xytext=(0,9),textcoords='offset points',ha='center',fontsize=9)
        else:
            for panel in axes:
                panel.axvline(x,color='#be5a38',linestyle=':',linewidth=1.1,alpha=.6)
                panel.scatter(x, 0, marker='x', s=65, color='#be5a38',zorder=4)
    top=max(62,max((row['virtual_reserve_MWh']*1.25 for row in rows if row['state']=='feasible'),default=0))
    ax.set(xlim=(27,148),ylim=(-5,top),title='全部离散点',ylabel='联合体虚拟备用中标量 / MWh')
    ax.set_xticks([35,70,87.5,105,122.5,140])
    zoom.set(xlim=(100,143),ylim=(-5,top),title='高需求区局部放大')
    zoom.set_xticks([105,122.5,126.875,140])
    zoom.tick_params(axis='x',labelrotation=35)
    for panel in axes:
        panel.set_xlabel('区域3正备用需求 / MW')
        panel.grid(axis='y',color='#dbe3e9')
        panel.spines[['top','right']].set_visible(False)
    fig.text(.07,.012,'× 表示模型判定不可行，非零中标；不连接离散点，不推断其间变化。',fontsize=9,color='#465765')
    fig.tight_layout(rect=(0,.06,1,1))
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
