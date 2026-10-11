"""Rebuild task samples for workload sensitivity; no market solve or offer reuse.

Run: python -m code_ch6.prepare_task_load_scan
The generated samples are inputs awaiting case-specific DR and DCO revaluation.
"""
from __future__ import annotations

import pandas as pd

from .common import RESULTS, Progress, sha256, write_csv, write_json
from .deadline_baseline import retime_batch


FACTORS = (0.5, 1.0, 1.5, 2.0, 3.0, 4.0)
DT_H = 0.25
DEADLINE = 95


def main():
    source = RESULTS / 'task_samples.csv'
    center_path = RESULTS / 'centers.csv'
    samples = pd.read_csv(source)
    centers = pd.read_csv(center_path).set_index('center')
    expected_t = list(range(DEADLINE + 1))
    outdir = RESULTS / 'task_load_inputs'
    outdir.mkdir(parents=True, exist_ok=True)
    progress = Progress(len(FACTORS) + 1, '任务负载输入重建')
    summary = []
    capacity_bounds = []
    for factor in FACTORS:
        rows = []
        nominal_losses = 0.0
        sample_losses = 0.0
        max_balance_error = 0.0
        max_capacity_error = 0.0
        nominal_peak_capacity_utilization = 0.0
        pool_sample_bounds = {}
        for (center, sample), group in samples.groupby(['center', 'sample'], sort=True):
            group = group.sort_values('t')
            if group.t.tolist() != expected_t:
                raise ValueError(f'{center}/{sample}: expected 96 distinct periods')
            if center not in centers.index:
                raise ValueError(f'{center}: center metadata missing')
            cap = float(centers.loc[center, 'max_rate_tasks_per_h'])
            source_batch = float(group.batch_tasks.iloc[0])
            if group.batch_tasks.nunique() != 1:
                raise ValueError(f'{center}/{sample}: inconsistent batch amount')
            batch = source_batch * factor
            consortium = str(centers.loc[center, 'consortium'])
            pool_sample_bounds[consortium, int(sample)] = (
                pool_sample_bounds.get((consortium, int(sample)), 0.0)
                + max(0.0, batch - cap * len(group) * DT_H))
            if factor == 1.0:
                rates = group.baseline_rate_tasks_per_h.to_numpy(float)
                loss = float(group.baseline_deadline_loss_tasks.iloc[0])
            else:
                rates, loss = retime_batch(group.baseline_rate_tasks_per_h.to_numpy(float),
                                           [cap] * len(group), batch, DEADLINE, DT_H)
            balance_error = abs(float(sum(rates) * DT_H + loss - batch))
            capacity_error = max(0.0, float(max(rates) - cap))
            max_balance_error = max(max_balance_error, balance_error)
            max_capacity_error = max(max_capacity_error, capacity_error)
            if balance_error > 1e-5 or capacity_error > 1e-8:
                raise AssertionError(f'{center}/{sample}: task balance/capacity failed')
            if int(sample) == 0:
                nominal_losses += loss
                nominal_peak_capacity_utilization = max(nominal_peak_capacity_utilization,
                                                        float(max(rates) / cap))
            else:
                sample_losses += loss
            for record, rate in zip(group.to_dict('records'), rates):
                record['arrival_rate_tasks_per_h'] = float(record['arrival_rate_tasks_per_h']) * factor
                record['batch_tasks'] = batch
                record['baseline_rate_tasks_per_h'] = float(rate)
                record['baseline_deadline_loss_tasks'] = loss
                rows.append(record)
        label = str(factor).replace('.', 'p')
        path = outdir / f'task_samples_load_{label}.csv'
        write_csv(path, rows, fields=samples.columns.tolist())
        # Preserve the recorded byte hash across Git checkouts on LF platforms.
        path.write_bytes(path.read_bytes().replace(b'\r\n', b'\n'))
        for (consortium, sample), lower_bound in sorted(pool_sample_bounds.items()):
            capacity_bounds.append(dict(factor=factor, consortium=consortium, sample=sample,
                no_migration_minimum_loss_tasks=lower_bound,
                zero_loss_DR_ruled_out_by_capacity=int(lower_bound > 1e-5)))
        summary.append(dict(factor=factor, file=str(path.relative_to(RESULTS)),
                            sha256=sha256(path), centers=len(centers), samples=samples['sample'].nunique(),
                            rows=len(rows), nominal_deadline_loss_tasks=nominal_losses,
                            nonnominal_deadline_loss_tasks_sum=sample_losses,
                            max_task_balance_error=max_balance_error,
                            max_capacity_error_tasks_h=max_capacity_error,
                            nominal_peak_capacity_utilization=nominal_peak_capacity_utilization,
                            positive_capacity_bound_pool_samples=sum(v>1e-5 for v in pool_sample_bounds.values()),
                            status=('NOMINAL_NO_MIGRATION_REFERENCE_OVERLOADED' if nominal_losses > 1e-5
                                    else 'INPUT_ONLY_REVALUE_DR_AND_DCO_BEFORE_MARKET')))
        progress.step(f'{factor:g} 倍；名义截止损失 {nominal_losses:.2f} 任务')
    write_csv(RESULTS / 'task_load_input_scan_metrics.csv', summary)
    metrics_path = RESULTS / 'task_load_input_scan_metrics.csv'
    metrics_path.write_bytes(metrics_path.read_bytes().replace(b'\r\n', b'\n'))
    bounds_path = RESULTS / 'task_load_dr_capacity_bounds.csv'
    write_csv(bounds_path, capacity_bounds)
    bounds_path.write_bytes(bounds_path.read_bytes().replace(b'\r\n', b'\n'))
    write_json(RESULTS / 'task_load_input_scan_provenance.json', dict(
        source_task_samples_sha256=sha256(source), centers_sha256=sha256(center_path),
        factors=list(FACTORS), deadline_period=DEADLINE, dt_h=DT_H,
        interpretation='Scale each center/sample initial batch, hold alpha and processing capacity fixed, retime no-migration baseline.',
        limitation='Input preparation only. Recompute DR outside options and DCO offers per factor before SCUC/SCED. A no-migration reference loss does not establish joint-model infeasibility; migration may relieve it.'))
    progress.step(f'保存{len(FACTORS)}点汇总与来源哈希；未执行出清')


if __name__ == '__main__':
    main()
