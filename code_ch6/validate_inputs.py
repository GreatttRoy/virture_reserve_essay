"""Independent conservation and unit checks against exported experiment CSVs."""
import json
import numpy as np
import pandas as pd
from .common import RESULTS, Progress, config, write_json


def main():
    c = config()
    dt = c['dt_h']
    report = {}
    progress = Progress(6, '输入核验')
    curves = pd.read_csv(RESULTS / 'dc_curve_reconstruction.csv')
    curves['source_hour'] = curves.t // 4
    grouped = curves.groupby(['source_file', 'source_hour'])
    error = (grouped.power_MW.sum() * dt - grouped.source_hour_energy_MWh.first()).abs().max()
    assert error < 1e-9, error
    report['hourly_energy_max_error_MWh'] = float(error)
    progress.step('4 条曲线 × 24 小时电量守恒')

    centers = pd.read_csv(RESULTS / 'centers.csv').set_index('center')
    profiles = pd.read_csv(RESULTS / 'dc_profiles.csv')
    error = (profiles.baseline_power_MW - profiles.fixed_power_MW
             - profiles.baseline_rate_tasks_per_h * profiles.alpha_MWh_per_task).abs().max()
    assert error < 1e-9
    assert profiles.groupby('center').size().eq(96).all()
    report['power_task_identity_max_error_MW'] = float(error)
    progress.step('12 中心 × 96 时段功率—任务量纲')

    samples = pd.read_csv(RESULTS / 'task_samples.csv')
    assert samples.loc[samples.t != 0, 'arrival_rate_tasks_per_h'].eq(0).all()
    grouped = samples.groupby(['center', 'sample'])
    arrival = grouped.arrival_rate_tasks_per_h.sum() * dt
    batch = grouped.batch_tasks.first()
    err = float((arrival - batch).abs().max())
    assert err < 1e-7
    report['batch_arrival_max_error_tasks'] = err
    progress.step('252 个中心样本仅在 t0 到达')

    service = grouped.baseline_rate_tasks_per_h.sum() * dt
    loss = grouped.baseline_deadline_loss_tasks.first()
    err = float((batch - service - loss).abs().max())
    assert err < 1e-7
    assert loss.loc[(slice(None), 0)].max() < 1e-7
    capacity = samples.center.map(centers.max_rate_tasks_per_h)
    assert (samples.baseline_rate_tasks_per_h <= capacity + 1e-8).all()
    assert (samples.baseline_rate_tasks_per_h >= 0).all()
    # With one batch known at t0, no later unobserved arrivals may be borrowed.
    processed = samples.groupby(['center', 'sample']).baseline_rate_tasks_per_h.cumsum() * dt
    assert (processed <= samples.batch_tasks + 1e-7).all()
    probabilities = grouped.probability.first()
    assert probabilities.loc[(slice(None), 0)].eq(0).all()
    assert np.allclose(probabilities.groupby(level=0).sum(), 1)
    report['service_and_terminal_loss_max_error_tasks'] = err
    progress.step('样本服务守恒、上限及经验分布权重')

    wind = pd.read_csv(RESULTS / 'wind_box.csv')
    assert len(wind) == 96
    assert (wind.error_lower_MW <= 0).all() and (wind.error_upper_MW >= 0).all()
    assert (wind.actual_lower_MW >= -1e-9).all()
    assert (wind.actual_upper_MW <= c['wind_capacity_MW'] + 1e-9).all()
    assert np.allclose(wind.forecast_MW + wind.error_lower_MW, wind.actual_lower_MW)
    assert np.allclose(wind.forecast_MW + wind.error_upper_MW, wind.actual_upper_MW)
    report['wind_box_physical_bounds_pass'] = True
    progress.step('96 时段风电盒式边界及物理出力范围')

    network = json.loads((RESULTS / 'network_verification.json').read_text())
    assert network['ptdf_error_MW'] < 1e-9 and network['nodal_error_MW'] < 1e-9
    report['network_algebra_pass'] = True
    report['status'] = 'INPUT_ALGEBRA_PASS_NOT_FORMAL_MODEL_VALIDATION'
    report['remaining_limits'] = [
        'Wind holdout coverage must be reported; calibration target is not a guarantee.',
        'Task units, sample uncertainty and repeated templates are synthetic assumptions.',
        'Network ratings and generation parameters remain to be calibrated.',
        'Spatial-attribution model decision is pending; no formal SCUC/SCED results exist.'
    ]
    progress.step('IEEE14 PTDF/节点平衡诊断记录')
    write_json(RESULTS / 'input_validation.json', report)


if __name__ == '__main__':
    main()
