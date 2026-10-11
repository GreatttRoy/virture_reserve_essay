"""Independently evaluate every exported S1 sample against the wind-box rows."""
import argparse
import json

import numpy as np
import pandas as pd

from .common import RESULTS, Progress, sha256, write_json


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--run-id', required=True)
    args = parser.parse_args()
    tag = args.run_id
    progress = Progress(6, f'{tag}风电盒独立复核')
    status_path = RESULTS/f'{tag}_status.json'
    status = json.loads(status_path.read_text(encoding='utf-8'))
    if (status.get('SCED_status') != 2 or not status.get('exports_complete')
            or status.get('SCUC_gap',1) > .001 or 'robust_recourse' not in status.get('export_sha256',{})):
        raise AssertionError('Complete accurate S1 dispatch with robust recourse export required')
    inputs = ['network_buses.csv','network_branches.csv','network_ptdf.csv',
              'wind_box.csv','centers.csv','calibrated_generator_candidates.json',
              'task_samples.csv']
    for name in inputs:
        if sha256(RESULTS/name) != status['input_sha256'][name]:
            raise AssertionError(f'Physical input changed after solve: {name}')
    paths = {stem:RESULTS/f'{tag}_{stem}.csv' for stem in
             ('dispatch','DR_trajectory','robust_recourse')}
    for stem,path in paths.items():
        if sha256(path) != status['export_sha256'][stem]:
            raise AssertionError(f'S1 export changed after solve: {stem}')
    progress.step('状态、SCED精度、物理输入及三份调度CSV哈希一致')

    buses = pd.read_csv(RESULTS/'network_buses.csv')
    branches = pd.read_csv(RESULTS/'network_branches.csv')
    ptdf = pd.read_csv(RESULTS/'network_ptdf.csv')
    wind = pd.read_csv(RESULTS/'wind_box.csv')
    centers = pd.read_csv(RESULTS/'centers.csv')
    dispatch = pd.read_csv(paths['dispatch'])
    trajectory = pd.read_csv(paths['DR_trajectory'])
    recourse = pd.read_csv(paths['robust_recourse'])
    generators = {g['name']:g for g in json.loads(
        (RESULTS/'calibrated_generator_candidates.json').read_text(encoding='utf-8'))}
    samples = sorted(trajectory['sample'].unique().tolist())
    expected = len(generators)*96*len(samples)
    if (len(recourse)!=expected or recourse.duplicated(['generator','t','sample']).any()
            or set(recourse.generator)!=set(generators)
            or sorted(recourse['sample'].unique().tolist())!=samples
            or recourse.t.nunique()!=96):
        raise AssertionError('Robust recourse generator-period-sample coverage mismatch')
    if len(wind)!=96*wind.bus.nunique() or wind.duplicated(['bus','t']).any():
        raise AssertionError('Incomplete wind box')
    bus_ids = sorted(int(n) for n in buses.bus)
    region_by_bus = dict(zip(buses.bus,buses.region))
    wind_rows = {(int(r.bus),int(r.t)):r for r in wind.itertuples(index=False)}
    wind_buses = sorted(int(n) for n in wind.bus.unique())
    ptdf_map = {(int(r.line),int(r.bus)):float(r.ptdf) for r in ptdf.itertuples(index=False)}
    limits = {int(r.line):(30. if r.is_region3_cut else 150.)
              for r in branches.itertuples(index=False)}
    other = {int(r.bus):float(r.original_other_load_MW) for r in buses.itertuples(index=False)}
    dc = trajectory.merge(centers[['center','bus']],on='center',validate='many_to_one')
    dc_load = dc.groupby(['bus','t','sample']).power_MW.sum().to_dict()
    generation = {(r.generator,int(r.t)):(float(r.power_MW),float(r.up_MW),
                                             float(r.down_MW),int(round(r.on)))
                  for r in dispatch.itertuples(index=False)}
    delta = {(r.generator,int(r.t),int(r.sample)):float(r.delta_MW)
             for r in recourse.itertuples(index=False)}
    mu = {}
    mu_sample_error = 0.
    for (name,t),group in recourse.groupby(['generator','t']):
        values = group.wind_participation.to_numpy()
        mu[name,int(t)] = float(values[0])
        mu_sample_error = max(mu_sample_error,float(np.max(np.abs(values-values[0]))))
    progress.step(f'{len(samples)}样本×96时段×{len(generators)}机组再调度覆盖完整')

    participation_sum_error = 0.;participation_bound_violation = 0.
    regional_box = {}
    support = {}
    for t in range(96):
        for region in sorted(set(region_by_bus.values())):
            names = [name for name,g in generators.items() if g['region']==region]
            total = sum(mu[name,t] for name in names)
            participation_sum_error = max(participation_sum_error,abs(total-1.))
            for name in names:
                on = generation[name,t][3]
                participation_bound_violation = max(participation_bound_violation,
                                                    -mu[name,t],mu[name,t]-on)
            local = [n for n in wind_buses if region_by_bus[n]==region]
            regional_box[region,t] = (
                sum(float(wind_rows[n,t].error_lower_MW) for n in local),
                sum(float(wind_rows[n,t].error_upper_MW) for n in local))
        for line in limits:
            hi_support=0.;lo_support=0.
            for n in wind_buses:
                local = [name for name,g in generators.items()
                         if g['region']==region_by_bus[n]]
                coef = ptdf_map[line,n]-sum(ptdf_map[line,generators[name]['bus']]*mu[name,t]
                                            for name in local)
                box = wind_rows[n,t]
                low=float(box.error_lower_MW);high=float(box.error_upper_MW)
                hi_support += max(coef*low,coef*high)
                lo_support += max(-coef*low,-coef*high)
            support[line,t] = (hi_support,lo_support)
    progress.step('重建三区域风电误差区间及线路盒式支撑函数')

    balance_error=0.;line_violation=0.;reserve_deployment_violation=0.
    generator_limit_violation=0.;ramp_violation=0.
    max_support_MW=max((max(v) for v in support.values()),default=0.)
    for e in samples:
        for t in range(96):
            injection = {}
            for n in bus_ids:
                generation_MW=sum(generation[name,t][0]+delta[name,t,e]
                                  for name,g in generators.items() if g['bus']==n)
                forecast_MW=float(wind_rows[n,t].forecast_MW) if (n,t) in wind_rows else 0.
                injection[n]=generation_MW+forecast_MW-other[n]-dc_load.get((n,t,e),0.)
            balance_error=max(balance_error,abs(sum(injection.values())))
            for line,limit in limits.items():
                flow=sum(ptdf_map[line,n]*injection[n] for n in bus_ids)
                sup_hi,sup_lo=support[line,t]
                line_violation=max(line_violation,flow+sup_hi-limit,
                                   -flow+sup_lo-limit)
            for name,g in generators.items():
                p,up,down,on=generation[name,t]
                d=delta[name,t,e];part=mu[name,t]
                low,high=regional_box[g['region'],t]
                actual_hi=p+d-part*low
                actual_lo=p+d-part*high
                reserve_deployment_violation=max(reserve_deployment_violation,
                    d-part*low-up,-down-(d-part*high))
                generator_limit_violation=max(generator_limit_violation,
                    actual_hi-g['pmax']*on,g['pmin']*on-actual_lo)
                if t==0:
                    prev_hi=prev_lo=g['initial_power_MW'];prev_on=g['initial_on']
                else:
                    prev_p=generation[name,t-1][0]
                    prev_d=delta[name,t-1,e]
                    prev_part=mu[name,t-1]
                    prev_low,prev_high=regional_box[g['region'],t-1]
                    prev_hi=prev_p+prev_d-prev_part*prev_low
                    prev_lo=prev_p+prev_d-prev_part*prev_high
                    prev_on=generation[name,t-1][3]
                ramp_up=(prev_on*g['ramp_up_MW_h']*.25
                         +(on-prev_on)*g['pmin']+(1-on)*g['pmax'])
                ramp_down=(on*g['ramp_down_MW_h']*.25
                           -(on-prev_on)*g['pmin']+(1-prev_on)*g['pmax'])
                ramp_violation=max(ramp_violation,actual_hi-prev_lo-ramp_up,
                                   prev_hi-actual_lo-ramp_down)
    progress.step('逐样本复算功率平衡、盒式最坏线路潮流与机组响应/爬坡')

    observed=dict(participation_sum_error=participation_sum_error,
                  participation_bound_violation=max(0.,participation_bound_violation),
                  participation_sample_error=mu_sample_error,
                  sample_balance_error_MW=balance_error,
                  max_box_support_MW=max_support_MW,
                  worst_line_violation_MW=max(0.,line_violation),
                  reserve_deployment_violation_MW=max(0.,reserve_deployment_violation),
                  generator_limit_violation_MW=max(0.,generator_limit_violation),
                  ramp_violation_MW=max(0.,ramp_violation))
    if (participation_sum_error>1e-7 or participation_bound_violation>1e-7
            or mu_sample_error>1e-7 or balance_error>1e-6
            or line_violation>1e-6 or reserve_deployment_violation>1e-6
            or generator_limit_violation>1e-6 or ramp_violation>1e-6):
        raise AssertionError(f'Robust box audit failed: {observed}')
    progress.step('所有样本及盒式误差极点的线性最坏值均在容差内')
    write_json(RESULTS/f'{tag}_robust_box_audit.json',dict(
        status='PASS',run_id=tag,scope='Independent CSV evaluation of the exact affine wind-box constraints for S1 state 0; no contingency state exists in S1',
        periods=96,samples=len(samples),wind_buses=len(wind_buses),
        lines=len(limits),generators=len(generators),observed=observed,
        input_sha256={name:sha256(RESULTS/name) for name in inputs},
        export_sha256={path.name:sha256(path) for path in [*paths.values(),status_path]}))
    progress.step('保存盒式鲁棒网络独立复核与来源哈希')


if __name__=='__main__':
    main()
