"""Independent CSV-level physical and settlement checks for a completed run."""
import argparse,json,re
from pathlib import Path
import pandas as pd
from .common import RESULTS,Progress,write_json,exported_csv_matches,sha256


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--run-id',required=True);args=parser.parse_args();tag=args.run_id
    if not re.fullmatch(r'[A-Za-z0-9_-]+',tag):parser.error('Invalid run id')
    status=json.loads((RESULTS/f'{tag}_status.json').read_text())
    offer_file=status.get('offer_file','DCO_offer_candidates.csv')
    input_case=status.get('input_case_id',tag)
    if offer_file not in {'DCO_offer_candidates.csv',f'{input_case}_DCO_offer_candidates.csv'}:
        raise RuntimeError('Unexpected offer provenance path')
    if sha256(RESULTS/offer_file)!=status.get('offer_sha256'):
        raise RuntimeError('Offer input hash mismatch')
    admissible_mip=(status.get('solver_status')==2 or
                    (status.get('solver_status')==9 and status.get('result_quality')=='BOUNDED_FEASIBLE'
                     and status.get('sol_count',0)>0 and status.get('gap',float('inf'))>=0))
    if not admissible_mip or status.get('SCED_status')!=2 or not status.get('exports_complete'):
        raise RuntimeError('Completed SCUC and SCED exports are required')
    required=['reserve','awards','dispatch','task_trajectory','attribution','migration','prices']
    for name in required:
        p=RESULTS/f'{tag}_{name}.csv'
        if not exported_csv_matches(p,status['export_sha256'][name]):raise RuntimeError(f'Export hash mismatch: {name}')
    progress=Progress(7,f'{tag}独立结果核验')
    r=pd.read_csv(RESULTS/f'{tag}_reserve.csv');a=pd.read_csv(RESULTS/f'{tag}_awards.csv')
    d=pd.read_csv(RESULTS/f'{tag}_dispatch.csv');q=pd.read_csv(RESULTS/f'{tag}_task_trajectory.csv')
    x=pd.read_csv(RESULTS/f'{tag}_attribution.csv');cs=pd.read_csv(RESULTS/'centers.csv')
    outage=status.get('sensitivity_changes',{}).get('generator_outage')
    generator_file=RESULTS/'calibrated_generator_candidates.json'
    if (status.get('calibrated_generators_sha256') and
            sha256(generator_file)!=status['calibrated_generators_sha256']):
        raise AssertionError('Generator input hash mismatch')
    generator_names={g['name'] for g in json.loads(generator_file.read_text())}
    expected_generators=generator_names-{outage} if outage else generator_names
    if outage and outage not in generator_names:
        raise AssertionError('Unknown physical outage')
    if set(d.generator)!=expected_generators or len(d)!=96*len(expected_generators):
        raise AssertionError('Dispatch does not match the physical generator set')
    task_file=status.get('task_samples_file','task_samples.csv')
    task_path=RESULTS/task_file
    if task_file.startswith('/') or '..' in Path(task_file).parts:
        raise RuntimeError('Unexpected task-sample provenance path')
    if status.get('task_samples_sha256') and sha256(task_path)!=status['task_samples_sha256']:
        raise RuntimeError('Task-sample input hash mismatch')
    samples=pd.read_csv(task_path)
    try:m=pd.read_csv(RESULTS/f'{tag}_migration.csv')
    except pd.errors.EmptyDataError:m=pd.DataFrame(columns=['source','destination','departure','arrival','normalized_tasks'])
    tol=1e-4
    assert not r.duplicated(['consortium','t']).any() and not a.duplicated('offer').any()
    aa=a.groupby(['consortium','t']).quantity_MW.sum()
    award_err=max((abs(row.quantity_MW-aa.get((row.consortium,row.t),0)) for row in r.itertuples()),default=0.)
    if award_err>tol:raise AssertionError(f'Award/reserve mismatch {award_err}')
    progress.step('逐档中标与联合体备用量一致')
    batch=m.set_index(['source','destination','departure','arrival']).normalized_tasks.mul(100000) if not m.empty else pd.Series(dtype=float)
    by_batch=x.groupby(['source','destination','departure','arrival','sample']).assigned_tasks.sum()
    batch_err=max((val-batch.get(key[:4],0) for key,val in by_batch.items()),default=0)
    if batch_err>tol:raise AssertionError(f'Task batch reused {batch_err}')
    if any(row.service_period<row.arrival and row.assigned_tasks>tol for row in x.itertuples()):raise AssertionError('Pre-arrival task attribution')
    progress.step('迁移任务不重复、不到达前不归属')
    base=samples[['center','sample','t','baseline_rate_tasks_per_h']].copy()
    j=q.merge(base,on=['center','sample','t'],validate='one_to_one')
    if len(j)!=len(q):raise AssertionError('Missing baseline service rows')
    j['source_shift_tasks']=j.baseline_rate_tasks_per_h*.25-j.processed_tasks
    active=set(status.get('active_consortia',cs.consortium.unique()))
    inactive=set(cs.consortium)-active
    fixed_centers=(set(cs[cs.consortium.isin(inactive)].center)
                   if status.get('inactive_center_policy','baseline')=='baseline' else set())
    fixed=j[j.center.isin(fixed_centers)]
    nonmember_service_err=(float((fixed.baseline_rate_tasks_per_h*.25-fixed.processed_tasks).abs().max())
                           if len(fixed) else 0.)
    nonmember_power_err=(float((fixed.baseline_power_MW-fixed.power_MW).abs().max())
                         if len(fixed) else 0.)
    if max(nonmember_service_err,nonmember_power_err)>tol:
        raise AssertionError('Inactive center deviated from fixed no-migration baseline')
    attr=x.groupby(['source','service_period','sample']).assigned_tasks.sum()
    src=cs[(cs.role=='source')&cs.consortium.isin(active)]
    support_err=max((row.source_shift_tasks-attr.get((row.center,row.t,row.sample),0) for row in j[j.center.isin(src.center)&j.t.between(40,47)].itertuples()),default=0)
    if support_err>tol:raise AssertionError(f'Unsupported source service shift {support_err}')
    progress.step('源端削减任务由空间迁移归属支撑')
    center_owner=cs.set_index('center').consortium.to_dict()
    j['consortium']=j.center.map(center_owner)
    source=j[j.center.isin(src.center)].copy();source['net_reduction_MW']=source.baseline_power_MW-source.power_MW
    s=source.groupby(['consortium','t','sample']).net_reduction_MW.sum()
    service_err=max((row.quantity_MW-s.get((row.consortium,row.t,e),0) for row in r[r.t.between(40,47)].itertuples() for e in q['sample'].unique()),default=0)
    if service_err>tol:raise AssertionError(f'Source delivery deficit {service_err}')
    progress.step('全样本源端净削减覆盖中标量')
    dest=j[j.center.isin(cs[(cs.role=='destination')&cs.consortium.isin(active)].center)].copy();dest['increment_MW']=dest.power_MW-dest.baseline_power_MW
    inc=dest.groupby(['consortium','t','sample']).increment_MW.sum()
    gens=json.loads((RESULTS/'calibrated_generator_candidates.json').read_text())
    if outage:gens=[g for g in gens if g['name']!=outage]
    go_owner={g['name']:g['consortium'] for g in gens if g['consortium']}
    d['consortium']=d.generator.map(go_owner)
    paired=d[d.consortium.notna()].groupby(['consortium','t']).paired.sum()
    pair_err=max((value-paired.get((owner,t),0) for (owner,t,e),value in inc.items()),default=0)
    if pair_err>tol:raise AssertionError(f'Destination pairing deficit {pair_err}')
    progress.step('全样本目的端新增负荷由逐时配套覆盖')
    settlement=RESULTS/f'{tag}_period_settlement.csv';balance_err=None
    if settlement.exists():
        f=pd.read_csv(settlement)
        balance_err=(float((f.revenue_CNY-f.DCO_income_CNY-f.GO_income_CNY).abs().max())
                     if len(f) else 0.)
        if balance_err>1e-5:raise AssertionError(f'Settlement imbalance {balance_err}')
    migration_cost_err=None
    member_path=RESULTS/f'{tag}_member_economics.csv'
    if member_path.exists():
        members=pd.read_csv(member_path).set_index('consortium')
        owners=cs.set_index('center').consortium.to_dict()
        factor=float(status.get('sensitivity_changes',{}).get('migration_energy_factor',1.))
        totals=(m.assign(consortium=m.source.map(owners)).groupby('consortium').normalized_tasks.sum()
                if not m.empty else pd.Series(dtype=float))
        migration_cost_err=max((abs(row.migration_cost_CNY-totals.get(name,0.)*100000.*.0015*factor)
                                for name,row in members.iterrows()),default=0.)
        if migration_cost_err>1e-5:raise AssertionError(f'Migration cost factor mismatch {migration_cost_err}')
    progress.step('报价来源哈希及迁移成本因子一致')
    out=dict(status='PASS',run_id=tag,scope='CSV-level checks of task attribution, source delivery, destination pairing and settlement; not a full independent network-robustness proof',
             max_award_error_MW=float(award_err),max_batch_reuse_tasks=float(batch_err),max_unsupported_source_shift_tasks=float(support_err),
             max_inactive_center_service_error_tasks=float(nonmember_service_err),
             max_inactive_center_power_error_MW=float(nonmember_power_err),
             max_source_delivery_deficit_MW=float(service_err),max_destination_pairing_deficit_MW=float(pair_err),max_settlement_imbalance_CNY=balance_err,
             max_migration_cost_error_CNY=migration_cost_err)
    write_json(RESULTS/f'{tag}_independent_audit.json',out)
    progress.step('预算平衡与独立核验记录')


if __name__=='__main__':main()
