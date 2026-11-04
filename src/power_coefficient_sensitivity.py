"""Power-coefficient sensitivity using fixed task arrivals and the existing S2 model."""
from copy import deepcopy
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from .arrival_sensitivity import compute_arrival_case
from .congestion_sensitivity import namespace


def run_power_coefficient_scan(root, chapter3, clearing_config, config):
    out = Path(root) / config['output_dir']
    out.mkdir(parents=True, exist_ok=True)
    ns = namespace(clearing_config, root)
    rows, checks = [], []
    for target in config['target_values']:
        for source in config['source_values']:
            modified = dict(chapter3)
            modified['parameters'] = deepcopy(chapter3['parameters'])
            modified['parameters']['alpha'] = [float(source), float(target)]
            try:
                case = compute_arrival_case(ns, modified, config, 'queued', 1., 1.)
                row = dict(case['metrics'], source_alpha=source, target_alpha=target)
                if not row['feasible']:
                    raise RuntimeError(row['reason'])
                try:
                    case_dir = out / f'source_{source:.2f}_target_{target:.2f}'
                    case_dir.mkdir(exist_ok=True)
                    for name in ('offer', 'settlement', 'services', 'dispatch', 'segments', 'prices', 'network', 'checks'):
                        case[name].to_csv(case_dir / f'{name}.csv', index=False)
                    case['curve']['costs'].to_csv(case_dir / 'costs.csv', index=False)
                    check = case['checks'].assign(source_alpha=source, target_alpha=target)
                    checks.append(check)
                    if not check.passed.all():
                        raise RuntimeError(f'验收未通过: {check.loc[~check.passed, "check"].tolist()}')
                finally:
                    case['model'].dispose()
                print(f'α迁出={source:.2f}, α迁入={target:.2f}: 系统出清成本={row["system_cost_yuan"]:.2f}, 利润={row["dco_profit_yuan"]:.2f}', flush=True)
            except Exception as exc:
                row = dict(source_alpha=source, target_alpha=target, feasible=False,
                           status='failed', reason=f'{type(exc).__name__}: {exc}',
                           energy_cost_yuan=np.nan, dco_profit_yuan=np.nan)
                print(f'格点失败: {row}', flush=True)
            rows.append(row)
    metrics = pd.DataFrame(rows)
    metrics.to_csv(out / 'metrics.csv', index=False)
    if checks:
        pd.concat(checks, ignore_index=True).to_csv(out / 'acceptance.csv', index=False)
    (out / 'scan_config.json').write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding='utf-8')
    return metrics, out


def plot_power_coefficient_heatmaps(metrics, out, config):
    source = config['source_values']; target = config['target_values']
    with plt.rc_context({'font.family':'DejaVu Sans', 'font.size':9, 'axes.linewidth':0.7}):
        fig, axes = plt.subplots(1, 2, figsize=(10, 4), layout='constrained', sharex=True, sharey=True)
        for ax, field, title, label in zip(axes, ['system_cost_yuan', 'dco_profit_yuan'],
                                           ['(a) System clearing cost', '(b) Data center net profit'],
                                           ['System clearing cost (CNY)', 'Net profit (CNY)']):
            table = metrics.pivot(index='target_alpha', columns='source_alpha', values=field).reindex(index=target, columns=source)
            cmap = plt.get_cmap('viridis').copy(); cmap.set_bad('#d9d9d9')
            values = table.to_numpy(float)
            finite = values[np.isfinite(values)]
            # Do not amplify solver noise when all displayed values are effectively equal.
            norm_args = {}
            if finite.size and np.ptp(finite) < 0.01:
                midpoint = float(np.mean(finite))
                norm_args = {'vmin': midpoint - 1.0, 'vmax': midpoint + 1.0}
            im = ax.imshow(values, origin='lower', aspect='auto', interpolation='nearest', cmap=cmap, **norm_args)
            ax.set_title(title, loc='left'); ax.set_xlabel(r'Source power coefficient $\alpha_u$ (MW/(task/h))')
            ax.set_xticks(range(len(source)), [f'{x:.2f}' for x in source])
            ax.set_yticks(range(len(target)), [f'{x:.2f}' for x in target])
            ax.tick_params(length=3, width=.7)
            for y in range(len(target)):
                for x in range(len(source)):
                    val = table.iloc[y, x]
                    if np.isfinite(val):
                        ax.text(x, y, f'{val:,.0f}', ha='center', va='center', fontsize=7,
                                color='white' if im.norm(val) < .55 else 'black')
                    else:
                        ax.text(x, y, 'N/A', ha='center', va='center', fontsize=7)
            bar = fig.colorbar(im, ax=ax, shrink=.87, pad=.025)
            if norm_args:
                bar.set_ticks([midpoint]); bar.set_ticklabels([f'{midpoint:,.2f}'])
            bar.set_label(label)
        axes[0].set_ylabel(r'Target power coefficient $\alpha_v$ (MW/(task/h))')
        path = Path(out) / 'power_coefficient_heatmaps.png'
        fig.savefig(path, dpi=300, bbox_inches='tight'); plt.close(fig)
    return path
