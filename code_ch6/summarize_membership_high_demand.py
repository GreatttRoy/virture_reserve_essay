"""Audited 3.5x reserve-demand membership contrast with solver-gap bounds."""
import json
from pathlib import Path

import pandas as pd

from .common import RESULTS, Progress, exported_csv_matches, sha256, write_csv


CASES=(('members_none_d3p5',0),('members_C1_d3p5',1),('members_all_d3p5',3))


def main():
    progress=Progress(len(CASES)+1,'高需求成员消融审计')
    rows=[];sources=[]
    for tag,count in CASES:
        status_path=RESULTS/f'{tag}_status.json'
        status=json.loads(status_path.read_text(encoding='utf-8'))
        changes=status['sensitivity_changes']
        if (status['scenario']!='S3' or changes.get('reserve_demand_factor')!=3.5
                or changes.get('active_consortia')!=status['active_consortia']
                or len(status['active_consortia'])!=count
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
            if (status['solver_status']!=2 or status['SCED_status']!=2
                    or audit['status']!='PASS'):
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
            row.update(outcome='AUDITED_OPTIMUM',SCED_objective_CNY=status['SCED_objective_CNY'],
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
    zero,one,all_members=rows
    if (zero['virtual_reserve_MWh']!=0 or one['outcome']!='AUDITED_OPTIMUM'
            or one['virtual_reserve_MWh']<=0 or all_members['virtual_reserve_MWh']<=0):
        raise RuntimeError('High-demand interpretation changed')
    z=json.loads((RESULTS/f'{zero["run_id"]}_status.json').read_text(encoding='utf-8'))
    intervals=[]
    for row in (one,all_members):
        a=json.loads((RESULTS/f'{row["run_id"]}_status.json').read_text(encoding='utf-8'))
        reduction=z['SCED_objective_CNY']-a['SCED_objective_CNY']
        # Minimization: each true optimum lies between incumbent*(1-gap) and incumbent.
        lower=z['objective_CNY']*(1-z['gap'])-a['objective_CNY']
        upper=z['objective_CNY']-a['objective_CNY']*(1-a['gap'])
        intervals.append(dict(contrast=f'none_minus_{row["active_count"]}',run_id=row['run_id'],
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
    manifest=RESULTS/'membership_high_demand_manifest.csv'
    write_csv(manifest,[dict(file=p.name,sha256=sha256(p)) for p in [*sources,metrics,interval]])
    progress.step(f'零成员对三成员采购目标降低 {intervals[-1]["SCED_cost_reduction_CNY"]:.2f} 元，保守下界 {intervals[-1]["conservative_lower_CNY"]:.2f} 元')


if __name__=='__main__':main()
