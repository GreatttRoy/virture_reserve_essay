"""Independent nominal IEEE14 and objective check from exported S1 CSV files."""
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
    progress = Progress(5, f'{tag}名义电网独立复核')
    status_path = RESULTS / f'{tag}_status.json'
    audit_path = RESULTS / f'{tag}_independent_audit.json'
    status = json.loads(status_path.read_text(encoding='utf-8'))
    audit = json.loads(audit_path.read_text(encoding='utf-8'))
    if (status.get('SCED_status') != 2 or not status.get('exports_complete')
            or audit.get('status') != 'PASS'):
        raise AssertionError('Complete SCED and task-level S1 audit are required')
    inputs = ['network_buses.csv','network_branches.csv','network_ptdf.csv',
              'wind_box.csv','centers.csv','calibrated_generator_candidates.json']
    for name in inputs:
        if sha256(RESULTS/name) != status['input_sha256'][name]:
            raise AssertionError(f'Physical input changed after S1 solve: {name}')
    dispatch_path = RESULTS/f'{tag}_dispatch.csv'
    trajectory_path = RESULTS/f'{tag}_DR_trajectory.csv'
    for stem,path in [('dispatch',dispatch_path),('DR_trajectory',trajectory_path)]:
        if sha256(path) != status['export_sha256'][stem]:
            raise AssertionError(f'Export changed after S1 solve: {stem}')
    progress.step('SCED状态、任务审计和物理输入哈希一致')

    buses = pd.read_csv(RESULTS/'network_buses.csv')
    branches = pd.read_csv(RESULTS/'network_branches.csv')
    ptdf = pd.read_csv(RESULTS/'network_ptdf.csv')
    wind = pd.read_csv(RESULTS/'wind_box.csv')
    centers = pd.read_csv(RESULTS/'centers.csv')
    dispatch = pd.read_csv(dispatch_path)
    trajectory = pd.read_csv(trajectory_path)
    generators = {g['name']:g for g in json.loads(
        (RESULTS/'calibrated_generator_candidates.json').read_text(encoding='utf-8'))}
    if (len(dispatch) != len(generators)*96 or dispatch.duplicated(['generator','t']).any()
            or set(dispatch.generator) != set(generators)):
        raise AssertionError('Incomplete generator-period export')
    nominal = trajectory[trajectory['sample'].eq(0)].merge(
        centers[['center','bus']],on='center',validate='many_to_one')
    if len(nominal) != len(centers)*96 or nominal.duplicated(['center','t']).any():
        raise AssertionError('Incomplete nominal center power export')
    wind_by_bus = wind.groupby(['bus','t']).forecast_MW.sum().to_dict()
    dc_by_bus = nominal.groupby(['bus','t']).power_MW.sum().to_dict()
    p_by_bus = dispatch.assign(bus=dispatch.generator.map(
        {name:g['bus'] for name,g in generators.items()})).groupby(['bus','t']).power_MW.sum().to_dict()
    ptdf_by_line = {(int(r.line),int(r.bus)):float(r.ptdf) for _,r in ptdf.iterrows()}
    region_by_bus = dict(zip(buses.bus,buses.region))
    bus_ids = [int(n) for n in buses.bus]
    line_limits = {int(r.line):(30. if r.is_region3_cut else 150.)
                   for _,r in branches.iterrows()}
    line_max = 0.;balance_max = 0.;line_abs_max = 0.
    for t in range(96):
        injection = {int(r.bus):(p_by_bus.get((int(r.bus),t),0.)
                                 + wind_by_bus.get((int(r.bus),t),0.)
                                 - float(r.original_other_load_MW)
                                 - dc_by_bus.get((int(r.bus),t),0.))
                     for _,r in buses.iterrows()}
        balance_max = max(balance_max,abs(sum(injection.values())))
        for line,limit in line_limits.items():
            flow = sum(ptdf_by_line[line,n]*injection[n] for n in bus_ids)
            line_abs_max = max(line_abs_max,abs(flow))
            line_max = max(line_max,abs(flow)-limit)
    progress.step('96时段的名义功率平衡及有限线路潮流')

    capacity_max = 0.;reserve_individual_max = 0.;ramp_max = 0.
    energy_CNY = 0.;startup_CNY = 0.;no_load_CNY = 0.;reserve_CNY = 0.
    for name,g in generators.items():
        frame = dispatch[dispatch.generator.eq(name)].sort_values('t')
        prev_on = int(g['initial_on']);prev_power = float(g['initial_power_MW'])
        for r in frame.itertuples(index=False):
            on = int(round(r.on));power = float(r.power_MW)
            up = float(r.up_MW);down = float(r.down_MW)
            capacity_max = max(capacity_max,g['pmin']*on-power,
                               power+up-g['pmax']*on,g['pmin']*on-(power-down))
            reserve_individual_max = max(reserve_individual_max,
                                         up-g['reserve_up_MW'],down-g['reserve_down_MW'],
                                         up-g['ramp_up_MW_h']*.5,
                                         down-g['ramp_down_MW_h']*.5)
            ramp_up = (prev_on*g['ramp_up_MW_h']*.25
                       +(on-prev_on)*g['pmin']+(1-on)*g['pmax'])
            ramp_down = (on*g['ramp_down_MW_h']*.25
                         -(on-prev_on)*g['pmin']+(1-prev_on)*g['pmax'])
            ramp_max = max(ramp_max,power-prev_power-ramp_up,
                           prev_power-power-ramp_down)
            remaining = power
            for width,price in g['energy_segments']:
                amount = min(max(remaining,0.),width)
                energy_CNY += amount*price*.25
                remaining -= amount
            if remaining > 1e-5:
                raise AssertionError(f'Energy segment capacity exceeded: {name}, t={r.t}')
            startup_CNY += max(0,on-prev_on)*g['startup_CNY']
            no_load_CNY += on*g['no_load_CNY_h']*.25
            reserve_CNY += (up*g['reserve_up_price']+down*g['reserve_down_price'])*.25
            prev_on=on;prev_power=power
    reserve_region = dispatch.assign(region=dispatch.generator.map(
        {name:g['region'] for name,g in generators.items()})).groupby(['region','t'])[['up_MW','down_MW']].sum()
    reserve_demand_max = 0.
    for (region,t),r in reserve_region.iterrows():
        required_up = 35*status.get('reserve_demand_factor',1.) if region==3 else 5.
        reserve_demand_max = max(reserve_demand_max,required_up-r.up_MW,5.-r.down_MW)
    progress.step('机组出力、爬坡、响应上限和三区域备用需求')

    dr_CNY = float(audit['compensation_CNY'])
    rebuilt = energy_CNY+startup_CNY+no_load_CNY+reserve_CNY+dr_CNY
    objective_error = abs(rebuilt-status['SCED_objective_CNY'])
    observed = dict(balance_error_MW=balance_max,
                    max_nominal_line_flow_MW=line_abs_max,
                    line_limit_violation_MW=max(0.,line_max),
                    capacity_violation_MW=max(0.,capacity_max),
                    individual_reserve_violation_MW=max(0.,reserve_individual_max),
                    nominal_ramp_violation_MW=max(0.,ramp_max),
                    regional_reserve_shortfall_MW=max(0.,reserve_demand_max),
                    objective_rebuild_error_CNY=objective_error)
    if (balance_max>1e-6 or line_max>1e-6 or capacity_max>1e-6
            or reserve_individual_max>1e-6 or ramp_max>1e-6
            or reserve_demand_max>1e-6 or objective_error>1e-3):
        raise AssertionError(f'Nominal network/objective audit failed: {observed}')
    progress.step('分段电能量、启机、备用和DR补偿重建采购目标')
    write_json(RESULTS/f'{tag}_nominal_network_audit.json',dict(
        status='PASS',scope='Independent nominal power balance, PTDF line limits, generator reserve/ramp and objective; does not prove all wind-box recourse vertices',
        run_id=tag,periods=96,buses=len(bus_ids),lines=len(line_limits),
        generators=len(generators),reserve_demand_factor=status.get('reserve_demand_factor',1.),
        observed=observed,objective_components_CNY=dict(energy=energy_CNY,
            startup=startup_CNY,no_load=no_load_CNY,reserve=reserve_CNY,
            DR_compensation=dr_CNY,total_rebuilt=rebuilt),
        input_sha256={name:sha256(RESULTS/name) for name in inputs},
        export_sha256={path.name:sha256(path) for path in
                       [dispatch_path,trajectory_path,status_path,audit_path]}))
    progress.step('保存名义网络与采购目标独立复核记录')


if __name__=='__main__':
    main()
