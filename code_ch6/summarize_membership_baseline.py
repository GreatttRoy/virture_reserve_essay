"""Audited zero-versus-one consortium baseline diagnostic with MIP-gap limits."""
import json
import itertools

import pandas as pd

from .common import RESULTS, Progress, exported_csv_matches, sha256, write_csv


CASES=(('members_none',0),('members_C1',1))


def main():
    progress=Progress(len(CASES)+1,'零/单联合体基准对照')
    rows=[];sources=[];anchor=None
    for tag,count in CASES:
        status_path=RESULTS/f'{tag}_status.json';audit_path=RESULTS/f'{tag}_independent_audit.json'
        status=json.loads(status_path.read_text(encoding='utf-8'))
        audit=json.loads(audit_path.read_text(encoding='utf-8'))
        if (status.get('solver_status')!=2 or status.get('SCED_status')!=2
                or not status.get('exports_complete') or audit.get('status')!='PASS'
                or status.get('scenario')!='S3' or len(status.get('active_consortia',[]))!=count
                or status.get('sensitivity_changes',{}).get('active_consortia')!=status['active_consortia']
                or status.get('bandwidth_factor')!=1.):
            raise RuntimeError(f'{tag}: not a completed audited membership baseline')
        if status.get('offer_sha256')!=sha256(RESULTS/status['offer_file']):
            raise RuntimeError(f'{tag}: offer input changed')
        for suffix in ('reserve','awards'):
            if not exported_csv_matches(RESULTS/f'{tag}_{suffix}.csv',status['export_sha256'][suffix]):
                raise RuntimeError(f'{tag}: {suffix} export changed')
        reserve=pd.read_csv(RESULTS/f'{tag}_reserve.csv')
        award=pd.read_csv(RESULTS/f'{tag}_awards.csv')
        energy=float(reserve.quantity_MW.sum()*.25)
        awarded=float(award.quantity_MW.sum()*.25)
        if abs(energy-awarded)>1e-7:
            raise RuntimeError(f'{tag}: virtual reserve/award mismatch')
        error=float(status['objective_CNY']*status['gap'])
        row=dict(run_id=tag,active_count=count,active_consortia=';'.join(status['active_consortia']),
                 SCUC_objective_CNY=float(status['objective_CNY']),
                 SCED_objective_CNY=float(status['SCED_objective_CNY']),
                 MIP_gap=float(status['gap']),MIP_gap_amount_CNY=error,
                 virtual_reserve_MWh=energy,
                 inactive_service_max_error_tasks=float(audit['max_inactive_center_service_error_tasks']),
                 status='AUDITED_OPTIMUM_BASELINE')
        if anchor is None:anchor=row
        delta=row['SCED_objective_CNY']-anchor['SCED_objective_CNY']
        lower=0. if count==0 else delta-error
        upper=0. if count==0 else delta+anchor['MIP_gap_amount_CNY']
        row.update(delta_from_no_consortium_CNY=delta,
                   delta_lower_bound_CNY=lower,
                   delta_upper_bound_CNY=upper,
                   meaningful_cost_direction=int(not (lower<=0<=upper)))
        rows.append(row)
        sources.extend([status_path,audit_path,RESULTS/f'{tag}_reserve.csv',RESULTS/f'{tag}_awards.csv'])
        progress.step(f'{tag}：中标 {energy:.2f} MWh，采购目标 {row["SCED_objective_CNY"]:.2f} 元')
    if rows[1]['meaningful_cost_direction'] or any(r['virtual_reserve_MWh']>1e-7 for r in rows):
        raise RuntimeError('Baseline membership interpretation changed; revise manuscript')
    metrics=RESULTS/'membership_baseline_metrics.csv'
    write_csv(metrics,rows);metrics.write_bytes(metrics.read_bytes().replace(b'\r\n',b'\n'))
    members=('CRVRC-1','CRVRC-2','CRVRC-3')
    completed={(): 'members_none',('CRVRC-1',): 'members_C1'}
    index=[]
    for count in range(len(members)+1):
        for subset in itertools.combinations(members,count):
            tag=completed.get(subset,'')
            index.append(dict(active_count=count,active_consortia=';'.join(subset),
                              run_id=tag,status='AUDITED_COMPLETE' if tag else 'PLANNED_NOT_EXECUTED',
                              use_same_physical_inputs=1))
    index_path=RESULTS/'membership_run_index.csv'
    write_csv(index_path,index);index_path.write_bytes(index_path.read_bytes().replace(b'\r\n',b'\n'))
    manifest=RESULTS/'membership_baseline_manifest.csv'
    write_csv(manifest,[dict(file=p.name,sha256=sha256(p)) for p in [*sources,metrics,index_path]])
    manifest.write_bytes(manifest.read_bytes().replace(b'\r\n',b'\n'))
    progress.step('保存求解间隙覆盖的目标差额与来源哈希；未完成全部成员组合')


if __name__=='__main__':main()
