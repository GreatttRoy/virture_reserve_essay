"""Traceable member settlement from priced SCED output CSVs."""
import argparse,json,re
import pandas as pd
from .common import RESULTS,Progress,write_csv,sha256,exported_csv_matches
from .economics import empirical_cvar,evaluate_members,allocate_revenue


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--scenario',choices=['S2','S3'],required=True)
    parser.add_argument('--run-id',help='Result prefix for a completed supported sensitivity run')
    args=parser.parse_args();tag=args.run_id or args.scenario
    if not re.fullmatch(r'[A-Za-z0-9_-]+',tag):parser.error('Invalid run id')
    status=json.loads((RESULTS/f'{tag}_status.json').read_text())
    if status.get('scenario')!=args.scenario or status.get('run_id',tag)!=tag:
        raise RuntimeError('Requested scenario and run-id do not match result provenance')
    unsupported=set(status.get('sensitivity_changes',{}))-{'bandwidth_factor','destination_reserve_factor','reserve_demand_factor','service_window_reserve_extra_MW','markup_factor','migration_energy_factor','task_load_factor','deadline_period','risk_limit_fraction','active_consortia','inactive_center_policy','generator_outage'}
    if unsupported:raise RuntimeError(f'Sensitivity requires separate economic recalibration: {sorted(unsupported)}')
    if not status.get('exports_complete') or status.get('SCED_status')!=2:
        raise RuntimeError('Completed optimal SCED exports are required before economic evaluation')
    for suffix in ['migration','reserve','prices','awards','dispatch','task_trajectory','deadline_losses']:
        if not exported_csv_matches(RESULTS/f'{tag}_{suffix}.csv',status.get('export_sha256',{}).get(suffix)):
            raise RuntimeError(f'Stale or modified SCED export: {suffix}')
    offer_file=status.get('offer_file','DCO_offer_candidates.csv')
    input_case=status.get('input_case_id',tag)
    if offer_file not in {'DCO_offer_candidates.csv',f'{input_case}_DCO_offer_candidates.csv'}:
        raise RuntimeError('Unexpected offer file in result provenance')
    if sha256(RESULTS/offer_file)!=status.get('offer_sha256'):
        raise RuntimeError('Offer inputs changed after this run')
    reserve=pd.read_csv(RESULTS/f'{tag}_reserve.csv');prices=pd.read_csv(RESULTS/f'{tag}_prices.csv')
    awards=pd.read_csv(RESULTS/f'{tag}_awards.csv');dispatch=pd.read_csv(RESULTS/f'{tag}_dispatch.csv')
    loss=pd.read_csv(RESULTS/f'{tag}_deadline_losses.csv');cs=pd.read_csv(RESULTS/'centers.csv')
    task_file=status.get('task_samples_file','task_samples.csv')
    dr_file=status.get('dr_metrics_file','DR_pool_metrics.csv')
    if (task_file.startswith('/') or '..' in task_file.split('/')
            or dr_file.startswith('/') or '..' in dr_file.split('/')):
        raise RuntimeError('Unexpected case input provenance path')
    if status.get('task_samples_sha256') and sha256(RESULTS/task_file)!=status['task_samples_sha256']:
        raise RuntimeError('Task-sample input changed after market run')
    if status.get('dr_metrics_sha256') and sha256(RESULTS/dr_file)!=status['dr_metrics_sha256']:
        raise RuntimeError('DR outside option changed after market run')
    baseline=pd.read_csv(RESULTS/task_file);baseline=baseline[baseline.t==0]
    dr=pd.read_csv(RESULTS/dr_file).set_index('consortium')
    gens=json.loads((RESULTS/'calibrated_generator_candidates.json').read_text())
    if (status.get('calibrated_generators_sha256') and
            sha256(RESULTS/'calibrated_generator_candidates.json')!=status['calibrated_generators_sha256']):
        raise RuntimeError('Generator input changed after market run')
    outage=status.get('sensitivity_changes',{}).get('generator_outage')
    if outage:
        if outage not in {g['name'] for g in gens} or outage in set(dispatch.generator):
            raise RuntimeError('Physical outage is inconsistent with generator dispatch')
        gens=[g for g in gens if g['name']!=outage]
    try:migration=pd.read_csv(RESULTS/f'{tag}_migration.csv')
    except pd.errors.EmptyDataError:migration=pd.DataFrame(columns=['source','normalized_tasks'])
    active=set(status.get('active_consortia',cs.consortium.unique()))
    if not active<=set(cs.consortium):raise RuntimeError('Unknown active consortium in result status')
    members=[];periods=[];progress=Progress(len(active),f'{tag}成员经济核算')
    for consortium,group in cs[cs.consortium.isin(active)].groupby('consortium'):
        names=set(group.center);gids=[g['name'] for g in gens if g['consortium']==consortium]
        actual=loss[(loss.center.isin(names)) & (loss['sample']!=0)].groupby('sample').loss_tasks.sum()
        base=baseline[(baseline.center.isin(names)) & (baseline['sample']!=0)].groupby('sample').baseline_deadline_loss_tasks.sum()
        risk=.00005*(empirical_cvar(actual)-empirical_cvar(base))
        migrated=migration[migration.source.isin(names)].normalized_tasks.sum()*100000.
        migration_cost=migrated*.0015*float(status.get('sensitivity_changes',{}).get('migration_energy_factor',1.))
        rows=[]
        for t in range(96):
            quantity=reserve[(reserve.consortium==consortium)&(reserve.t==t)].quantity_MW.sum()
            price=prices[(prices.region==3)&(prices.t==t)&(prices.direction=='up')].price_CNY_MWh.iloc[0]
            revenue=quantity*price*.25
            selected=awards[(awards.consortium==consortium)&(awards.t==t)]
            dco=(selected.quantity_MW*selected.price*.25).sum()
            go=sum(dispatch[(dispatch.generator==g['name'])&(dispatch.t==t)].paired.sum()*g['reserve_up_price']*.25 for g in gens if g['name'] in gids)
            dco_income,go_income=allocate_revenue(revenue,dco,go)
            rows.append((revenue,dco,go))
            periods.append(dict(scenario=tag,consortium=consortium,t=t,quantity_MW=quantity,
                clearing_price_CNY_MWh=price,revenue_CNY=revenue,DCO_bid_cost_CNY=dco,GO_bid_cost_CNY=go,
                DCO_income_CNY=dco_income,GO_income_CNY=go_income))
        result=evaluate_members(rows,migration_cost,risk,dr.loc[consortium].income_nominal_CNY)
        if abs(result['DCO_income']+result['GO_income']-result['consortium_revenue'])>1e-5:raise AssertionError('Revenue allocation does not conserve income')
        members.append(dict(scenario=tag,consortium=consortium,**result,migration_cost_CNY=migration_cost,
            incremental_risk_cost_CNY=risk,DR_outside_option_CNY=dr.loc[consortium].income_nominal_CNY,
            caveat='Planned full performance; GO cost uses bid proxy; not observed realized profit'))
        progress.step(consortium)
    member_fields=['scenario','consortium','consortium_revenue','DCO_income','GO_income',
                   'DCO_net_before_opportunity','DCO_increment_over_DR',
                   'GO_profit_using_bid_cost_proxy','combined_profit_before_DR',
                   'migration_cost_CNY','incremental_risk_cost_CNY','DR_outside_option_CNY','caveat']
    period_fields=['scenario','consortium','t','quantity_MW','clearing_price_CNY_MWh',
                   'revenue_CNY','DCO_bid_cost_CNY','GO_bid_cost_CNY','DCO_income_CNY','GO_income_CNY']
    write_csv(RESULTS/f'{tag}_member_economics.csv',members,fields=member_fields)
    write_csv(RESULTS/f'{tag}_period_settlement.csv',periods,fields=period_fields)


if __name__=='__main__':main()
