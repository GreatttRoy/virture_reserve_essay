"""Plot audited S2/S3 bilateral participation margins at equal reserve demand."""
import hashlib

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .common import FIGURES, RESULTS, Progress, write_csv


TAGS = ['S2_d3p5', 'diag_demand3p5_fixed']
NAMES = ['CRVRC-1', 'CRVRC-2']


def main():
    progress = Progress(3, 'S2/S3双边参与对照图')
    source = RESULTS / 'incentive_S2_S3_same_demand.csv'
    frame = pd.read_csv(source)
    expected = {(tag, name) for tag in TAGS for name in NAMES}
    if set(zip(frame.run_id, frame.consortium)) < expected:
        raise ValueError('S2/S3 member rows are missing')
    selected = frame[frame.run_id.isin(TAGS) & frame.consortium.isin(NAMES)]
    if not all(selected.participation.eq('awarded')):
        raise ValueError('Comparison requires all four members to be awarded')
    factors = selected.groupby('run_id').reserve_demand_factor.unique()
    if any(len(values) != 1 or abs(values[0] - 3.5) > 1e-9 for values in factors):
        raise ValueError('Comparison requires equal 3.5x reserve demand')
    progress.step('核对同需求、四个中标成员及参与边界')

    plt.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'PingFang SC', 'DejaVu Sans']
    plt.rcParams['axes.unicode_minus'] = False
    fig, ax = plt.subplots(figsize=(8.3, 4.8))
    x = np.arange(2)
    width = .31
    colors = {'S2_d3p5': '#c77737', 'diag_demand3p5_fixed': '#167789'}
    for offset, tag, label in [(-width/2, TAGS[0], 'S2：通信带宽受限'),
                               (width/2, TAGS[1], 'S3：通信带宽放宽')]:
        vals = [float(selected[(selected.run_id == tag) &
                               (selected.consortium == name)].iloc[0]
                      .simultaneous_surplus_bid_proxy_CNY) for name in NAMES]
        bars = ax.bar(x + offset, vals, width, label=label, color=colors[tag])
        for bar, val in zip(bars, vals):
            ax.annotate(f'{val:+,.0f}', (bar.get_x()+bar.get_width()/2, val),
                        xytext=(0, 5 if val >= 0 else -15), textcoords='offset points',
                        ha='center', va='bottom' if val >= 0 else 'top', fontsize=10)
    ax.axhline(0, color='#4a5861', lw=1)
    ax.set_xticks(x, NAMES)
    ax.set_ylabel('联合体总收入 − DCO最低要求 − GO报价成本代理 / 元')
    ax.set_title('相同备用需求下，带宽放宽后的双边参与空间')
    ax.grid(axis='y', color='#dce5e9')
    ax.set_axisbelow(True)
    ax.spines[['top', 'right']].set_visible(False)
    ax.legend(frameon=False, ncol=2, loc='upper left')
    ax.set_ylim(-4100, 1100)
    fig.text(.08, .018, '正值仅表示固定收入下存在另一种可行分配；GO按备用报价代理成本，非真实成本。',
             fontsize=9, color='#425560')
    fig.tight_layout(rect=(0, .055, 1, 1))
    FIGURES.mkdir(parents=True, exist_ok=True)
    base = FIGURES / 'S2_S3_bilateral_incentive_same_demand'
    fig.savefig(base.with_suffix('.png'), dpi=180)
    fig.savefig(base.with_suffix('.pdf'))
    plt.close(fig)
    progress.step('保存PNG/PDF')

    paths = [source]
    for tag in TAGS:
        paths.extend(RESULTS / f'{tag}_{suffix}' for suffix in
                     ['status.json', 'independent_audit.json', 'member_economics.csv',
                      'period_settlement.csv'])
    manifest = base.with_name(base.name + '_manifest.csv')
    write_csv(manifest, [dict(path=str(path.relative_to(RESULTS.parents[2])),
                              sha256_lf=hashlib.sha256(path.read_bytes().replace(b'\r\n', b'\n')).hexdigest())
                         for path in paths])
    manifest.write_bytes(manifest.read_bytes().replace(b'\r\n', b'\n'))
    progress.step('保存输入文件哈希清单')


if __name__ == '__main__':
    main()
