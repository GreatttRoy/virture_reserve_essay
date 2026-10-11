"""CSV-level independent audit for an endogenous, event-only S1 DR run."""
import argparse
import hashlib
import json
import subprocess

import numpy as np
import pandas as pd

from .common import RESULTS, ROOT, Progress, sha256, write_json


def historical_source_revision(name, digest):
    path = f'code_ch6/{name}'
    history = subprocess.run(['git', 'rev-list', '--all', '--', path], cwd=ROOT,
                             capture_output=True, text=True, check=True).stdout.splitlines()
    for revision in history[:30]:
        source = subprocess.run(['git', 'show', f'{revision}:{path}'], cwd=ROOT,
                                capture_output=True, check=True).stdout
        if hashlib.sha256(source).hexdigest() == digest:
            return revision
    raise AssertionError(f'Model source hash has no matching current or committed version: {name}')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--run-id', default='S1_eventonly_120s')
    args = parser.parse_args()
    tag = args.run_id
    progress = Progress(5, f'{tag} CSV独立复核')
    status_path = RESULTS / f'{tag}_status.json'
    status = json.loads(status_path.read_text(encoding='utf-8'))
    if (status.get('formal_S1_eligible') is False or status.get('SCED_status') != 2
            or not status.get('exports_complete') or status.get('SCUC_gap', 1) > .001):
        raise AssertionError('S1 SCUC/SCED status is not eligible for a formal audit')
    for name, digest in status['input_sha256'].items():
        source = ROOT / 'code_ch6' / name if name == 'market_research_settings.json' else RESULTS / name
        if sha256(source) != digest:
            raise AssertionError(f'Input changed after solve: {name}')
    historical_sources = {}
    for name, digest in status['model_source_sha256'].items():
        if sha256(ROOT / 'code_ch6' / name) != digest:
            historical_sources[name] = historical_source_revision(name, digest)
    for stem, digest in status['export_sha256'].items():
        if sha256(RESULTS / f'{tag}_{stem}.csv') != digest:
            raise AssertionError(f'Export changed after solve: {stem}')
    progress.step('求解状态、输入、模型源码与导出文件哈希一致')

    trajectory = pd.read_csv(RESULTS / f'{tag}_DR_trajectory.csv')
    centers = pd.read_csv(RESULTS / 'centers.csv')
    samples = pd.read_csv(RESULTS / 'task_samples.csv')
    settings = json.loads((ROOT / 'code_ch6/market_research_settings.json').read_text(encoding='utf-8'))
    if len(trajectory) != len(samples) or trajectory.duplicated(['center', 't', 'sample']).any():
        raise AssertionError('Missing or duplicated DR center-period-sample records')
    data = trajectory.merge(samples[['center', 't', 'sample', 'batch_tasks', 'baseline_rate_tasks_per_h']],
                            on=['center', 't', 'sample'], validate='one_to_one')
    data = data.merge(centers[['center', 'consortium', 'alpha_MWh_per_task', 'fixed_power_MW',
                               'max_rate_tasks_per_h']], on='center', validate='many_to_one',
                      suffixes=('', '_input'))
    if len(data) != len(trajectory) or not data.consortium.eq(data.consortium_input).all():
        raise AssertionError('S1 trajectory membership or sample mapping mismatch')
    data['base_MW'] = data.baseline_rate_tasks_per_h * data.alpha_MWh_per_task + data.fixed_power_MW
    data['power_rebuilt_MW'] = data.processed_tasks / .25 * data.alpha_MWh_per_task + data.fixed_power_MW
    power_error = float((data.power_MW - data.power_rebuilt_MW).abs().max())
    dr_identity_error = float((data.DR_down_MW - data.DR_up_MW - data.base_MW + data.power_MW).abs().max())
    capacity_violation = float(np.maximum(data.processed_tasks / .25 - data.max_rate_tasks_per_h, 0).max())
    service_lower_violation = float(np.maximum(-data.processed_tasks, 0).max())
    completed = data.groupby(['center', 'sample']).processed_tasks.sum()
    released = data.groupby(['center', 'sample']).batch_tasks.first()
    completion_error = float((completed - released).abs().max())
    progress.step(f'{len(data)}条轨迹的功率恒等式、处理上限与任务守恒')

    paid_periods = set(settings['DR_paid_periods'])
    outside_down = float(data.loc[~data.t.isin(paid_periods), 'DR_down_MW'].clip(lower=0).sum() * .25)
    simultaneous = int(((data.DR_down_MW > 1e-7) & (data.DR_up_MW > 1e-7)).sum())
    pool = data.groupby(['consortium', 't', 'sample'])[['DR_down_MW', 'DR_up_MW']].sum().reset_index()
    nominal = samples[samples['sample'].eq(0)].merge(
        centers[['center', 'consortium', 'alpha_MWh_per_task', 'fixed_power_MW']],
        on='center', validate='many_to_one')
    nominal['baseline_MW'] = (nominal.baseline_rate_tasks_per_h * nominal.alpha_MWh_per_task
                              + nominal.fixed_power_MW)
    # Grouping by consortium first and then averaging over 96 periods reproduces
    # the physical aggregate baseline, independent of solver variables.
    caps = nominal.groupby(['consortium', 't']).baseline_MW.sum().groupby('consortium').mean()
    caps *= settings['DR_pool_cap_fraction_of_mean_baseline']
    pool = pool.join(caps.rename('cap_MW'), on='consortium')
    cap_violation = float(np.maximum(pool[['DR_down_MW', 'DR_up_MW']].max(axis=1) - pool.cap_MW, 0).max())
    paid = data[data['sample'].eq(0) & data.t.isin(paid_periods)]
    down_MWh = float(paid.DR_down_MW.sum() * .25)
    compensation = down_MWh * settings['DR_down_price_CNY_MWh']
    nominal_all = data[data['sample'].eq(0)]
    rebound_error = float(abs((nominal_all.DR_down_MW - nominal_all.DR_up_MW).sum() * .25))
    progress.step('仅事件窗口下调、资源池容量、补偿与等量回补')

    prices = pd.read_csv(RESULTS / f'{tag}_prices.csv')
    dispatch = pd.read_csv(RESULTS / f'{tag}_dispatch.csv')
    if len(prices) != 3 * 96 * 2 or prices.price_CNY_MWh.isna().any():
        raise AssertionError('Incomplete reserve price export')
    if dispatch.duplicated(['generator', 't']).any() or dispatch.t.nunique() != 96:
        raise AssertionError('Incomplete generator dispatch export')
    if (dispatch[['power_MW', 'up_MW', 'down_MW']] < -1e-7).any().any():
        raise AssertionError('Negative dispatched power or reserve')
    progress.step('固定整数SCED价格和发电机出力导出完整')

    tolerances = dict(power_error_MW=1e-7, DR_identity_error_MW=1e-7,
                      capacity_violation_tasks_h=1e-7, service_lower_violation_tasks=1e-7,
                      completion_error_tasks=1e-5, outside_event_down_MWh=1e-7,
                      cap_violation_MW=1e-7, compensation_error_CNY=1e-5,
                      paid_reduction_error_MWh=1e-7, nominal_rebound_error_MWh=1e-5)
    observed = dict(power_error_MW=power_error, DR_identity_error_MW=dr_identity_error,
                    capacity_violation_tasks_h=capacity_violation,
                    service_lower_violation_tasks=service_lower_violation,
                    completion_error_tasks=completion_error,
                    outside_event_down_MWh=outside_down, cap_violation_MW=cap_violation,
                    compensation_error_CNY=abs(compensation - status['DR_compensation_CNY']),
                    paid_reduction_error_MWh=abs(down_MWh - status['DR_paid_reduction_MWh']),
                    nominal_rebound_error_MWh=rebound_error)
    if simultaneous or any(observed[key] > limit for key, limit in tolerances.items()):
        raise AssertionError(f'S1 CSV audit failed: {observed}; simultaneous={simultaneous}')
    reserve_factor = float(status.get('reserve_demand_factor', 1.))
    result = dict(
        status='PASS', scope='CSV-level task, DR, event and payment audit; robust DC network is not independently rebuilt',
        reserve_demand_factor=reserve_factor,
        trajectory_rows=len(data), prices_rows=len(prices), dispatch_rows=len(dispatch),
        simultaneous_up_down_rows=simultaneous, observed=observed,
        historical_source_revisions=historical_sources,
        paid_DR_down_MWh=down_MWh, compensation_CNY=compensation,
        joint_objective_CNY=status['SCED_objective_CNY'],
        input_sha256={name:sha256(path) for name,path in {
            'centers.csv':RESULTS/'centers.csv','task_samples.csv':RESULTS/'task_samples.csv',
            f'{tag}_DR_trajectory.csv':RESULTS/f'{tag}_DR_trajectory.csv',
            f'{tag}_status.json':RESULTS/f'{tag}_status.json',
            'market_research_settings.json':ROOT/'code_ch6/market_research_settings.json'}.items()})
    if reserve_factor == 1.:
        baseline = json.loads((RESULTS / 'baseline_calibration_status.json').read_text(encoding='utf-8'))
        if baseline['gurobi_status'] != 2:
            raise AssertionError('S0 reference not optimal')
        result['S0_objective_CNY'] = baseline['SCED_objective_CNY']
        result['S0_minus_S1_joint_objective_CNY'] = (baseline['SCED_objective_CNY']
                                                     - status['SCED_objective_CNY'])
    write_json(RESULTS / f'{tag}_independent_audit.json', result)
    progress.step('保存审计状态、误差、成本差及来源哈希')


if __name__ == '__main__':
    main()
