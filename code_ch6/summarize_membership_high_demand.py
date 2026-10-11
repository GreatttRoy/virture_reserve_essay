"""Audited 3.5x reserve-demand membership contrast with solver-gap bounds."""
import json
from pathlib import Path

import pandas as pd

from .common import RESULTS, Progress, exported_csv_matches, sha256, write_csv


CASES=(('members_none_d3p5',0),('members_C1_d3p5',1),('members_C2_d3p5',1),
       ('members_C3_d3p5',1),('members_C1C2_d3p5',2),('members_C1C3_d3p5',2),
       ('members_C2C3_d3p5',2),('members_all_d3p5',3))
FLEX_CONTROL='members_none_flex_d3p5'


def main():
    progress=Progress(len(CASES)+2,'高需求成员消融审计')
    rows=[];sources=[]
    for tag,count in CASES:
        status_path=RESULTS/f'{tag}_status.json'
        status=json.loads(status_path.read_text(encoding='utf-8'))
        changes=status['sensitivity_changes']
        if (status['scenario']!='S3' or changes.get('reserve_demand_factor')!=3.5
                or changes.get('active_consortia')!=status['active_consortia']
                or len(status['active_consortia'])!=count
                or status.get('inactive_center_policy','baseline')!='baseline'
                or status['bandwidth_factor']!=1.
                or sha256(RESULTS/status['offer_file'])!=status['offer_sha256']
                or sha256(RESULTS/status['task_samples_file'])!=status['task_samples_sha256']
                or sha256(RESULTS/status['dr_metrics_file'])!=status['dr_metrics_sha256']):
            raise RuntimeError(f'{tag}: input provenance differs')
        row=dict(run_id=tag,active_count=count,active_consortia=';'.join(status['active_consortia']),
                 solver_status=status['solver_status'],sol_count=status['sol_count'],
                 time_limit_s=status['time_limit_s'],SCUC_runtime_s=status['SCUC_runtime_s'],
                 outcome='TIME_LIMIT_NO_INCUMBENT',SCED_objective_CNY=None,
                 MIP_gap=None,virtual_reserve_MWh=None,DCO_increment_over_DR_CNY=None)
        sources.append(status_path)
        if status.get('mip_start_file'):
            start=Path(status['mip_start_file'])
            if sha256(start)!=status.get('mip_start_sha256'):
                raise RuntimeError(f'{tag}: MIP start changed')
            sources.append(start)
        if status['exports_complete']:
            audit_path=RESULTS/f'{tag}_independent_audit.json'
            audit=json.loads(audit_path.read_text(encoding='utf-8'))
            bounded=(status['solver_status']==9 and status.get('result_quality')=='BOUNDED_FEASIBLE'
                     and status['sol_count']>0)
            if (status['solver_status']!=2 and not bounded) or status['SCED_status']!=2 or audit['status']!='PASS':
                raise RuntimeError(f'{tag}: no audited optimum')
            for suffix in ('reserve','awards'):
                p=RESULTS/f'{tag}_{suffix}.csv'
                if not exported_csv_matches(p,status['export_sha256'][suffix]):
                    raise RuntimeError(f'{tag}: {suffix} CSV changed')
                sources.append(p)
            reserve=pd.read_csv(RESULTS/f'{tag}_reserve.csv')
            award=pd.read_csv(RESULTS/f'{tag}_awards.csv')
            energy=float(reserve.quantity_MW.sum()*.25)
            if abs(energy-float(award.quantity_MW.sum()*.25))>1e-7:
                raise RuntimeError(f'{tag}: reserve/award mismatch')
            row.update(outcome='AUDITED_BOUNDED_FEASIBLE' if bounded else 'AUDITED_GAP_TARGET_MET',
                       SCED_objective_CNY=status['SCED_objective_CNY'],
                       MIP_gap=status['gap'],virtual_reserve_MWh=energy)
            sources.append(audit_path)
            member_path=RESULTS/f'{tag}_member_economics.csv'
            member=pd.read_csv(member_path)
            if count==1:
                row['DCO_increment_over_DR_CNY']=float(member.iloc[0].DCO_increment_over_DR)
            sources.append(member_path)
        elif status['solver_status']!=9 or status['sol_count']!=0:
            raise RuntimeError(f'{tag}: unexpected incomplete solve')
        rows.append(row)
        progress.step(f'{tag}：{row["outcome"]}')
    zero,*others=rows
    if (zero['virtual_reserve_MWh']!=0 or any(not x['outcome'].startswith('AUDITED_') for x in others)
            or rows[1]['virtual_reserve_MWh']<=0 or rows[2]['virtual_reserve_MWh']<=0
            or rows[3]['virtual_reserve_MWh']!=0 or rows[-1]['virtual_reserve_MWh']<=0
            or rows[6]['outcome']!='AUDITED_BOUNDED_FEASIBLE'):
        raise RuntimeError('High-demand interpretation changed')
    z=json.loads((RESULTS/f'{zero["run_id"]}_status.json').read_text(encoding='utf-8'))
    intervals=[]
    for row in others:
        a=json.loads((RESULTS/f'{row["run_id"]}_status.json').read_text(encoding='utf-8'))
        reduction=z['SCED_objective_CNY']-a['SCED_objective_CNY']
        # Minimization: each true optimum lies between incumbent*(1-gap) and incumbent.
        lower=z['objective_CNY']*(1-z['gap'])-a['objective_CNY']
        upper=z['objective_CNY']-a['objective_CNY']*(1-a['gap'])
        intervals.append(dict(contrast=f'none_minus_{row["run_id"]}',run_id=row['run_id'],
                              reserve_demand_factor=3.5,SCED_cost_reduction_CNY=reduction,
                              conservative_lower_CNY=lower,conservative_upper_CNY=upper,
                              virtual_reserve_MWh=row['virtual_reserve_MWh'],
                              inference='COST_REDUCTION_EXCEEDS_GAP_BOUNDS' if lower>0 else 'DIRECTION_NOT_RESOLVED'))
    if intervals[-1]['conservative_lower_CNY']<=0:
        raise RuntimeError('Claimed three-member cost reduction is not separated from MIP gaps')
    metrics=RESULTS/'membership_high_demand_metrics.csv'
    write_csv(metrics,rows)
    interval=RESULTS/'membership_high_demand_cost_interval.csv'
    write_csv(interval,intervals)
    flex_path=RESULTS/f'{FLEX_CONTROL}_status.json'
    flex_audit=RESULTS/f'{FLEX_CONTROL}_independent_audit.json'
    flex=json.loads(flex_path.read_text(encoding='utf-8'))
    if (flex.get('inactive_center_policy')!='flexible' or flex.get('active_consortia')!=[]
            or flex.get('sensitivity_changes',{}).get('reserve_demand_factor')!=3.5
            or flex.get('solver_status')!=2 or flex.get('SCED_status')!=2
            or not flex.get('exports_complete')
            or json.loads(flex_audit.read_text(encoding='utf-8')).get('status')!='PASS'
            or flex.get('offer_sha256')!=z.get('offer_sha256')):
        raise RuntimeError('Flexible zero-member control was not independently audited')
    for suffix in ('reserve','awards'):
        if not exported_csv_matches(RESULTS/f'{FLEX_CONTROL}_{suffix}.csv',flex['export_sha256'][suffix]):
            raise RuntimeError(f'Flexible control {suffix} export changed')
    if pd.read_csv(RESULTS/f'{FLEX_CONTROL}_reserve.csv').quantity_MW.sum()!=0:
        raise RuntimeError('Flexible zero-member control acquired virtual reserve')
    control=RESULTS/'membership_scheduling_control.csv'
    flex_objective=float(flex['SCED_objective_CNY'])
    write_csv(control,[dict(fixed_run_id=zero['run_id'],flexible_run_id=FLEX_CONTROL,
                            fixed_Sced_CNY=z['SCED_objective_CNY'],flexible_Sced_CNY=flex_objective,
                            observed_fixed_minus_flexible_CNY=z['SCED_objective_CNY']-flex_objective,
                            conservative_lower_CNY=z['objective_CNY']*(1-z['gap'])-flex['objective_CNY'],
                            conservative_upper_CNY=z['objective_CNY']-flex['objective_CNY']*(1-flex['gap']),
                            flexible_virtual_reserve_MWh=0.,interpretation='SCHEDULING_CONTROL_ONLY')])
    manifest=RESULTS/'membership_high_demand_manifest.csv'
    write_csv(manifest,[dict(file=p.name,sha256=sha256(p)) for p in [*sources,flex_path,flex_audit,
                                                                    RESULTS/f'{FLEX_CONTROL}_reserve.csv',
                                                                    RESULTS/f'{FLEX_CONTROL}_awards.csv',
                                                                    metrics,interval,control]])
    progress.step('无成员可调度控制组核对，记录独立审计与成本区间')
    progress.step(f'零成员对三成员采购目标降低 {intervals[-1]["SCED_cost_reduction_CNY"]:.2f} 元，保守下界 {intervals[-1]["conservative_lower_CNY"]:.2f} 元')


if __name__=='__main__':main()
