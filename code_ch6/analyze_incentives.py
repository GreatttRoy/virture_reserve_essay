"""Settlement feasibility bound for DCO-vs-DR and GO bid-cost coverage.

This is a necessary condition under fixed total reserve revenue, not a claim
about realized generator cost or a new strategic bidding experiment.
"""
import argparse
import json
from pathlib import Path

import pandas as pd

from .common import RESULTS, Progress, write_csv


DEFAULT_RUNS = ['diag_demand3_bw1_fixed','diag_demand3p5_fixed','diag_demand3p55_fixed']


def analyze(tag):
    status=json.loads((RESULTS/f'{tag}_status.json').read_text(encoding='utf-8'))
    audit=json.loads((RESULTS/f'{tag}_independent_audit.json').read_text(encoding='utf-8'))
    if status.get('solver_status')!=2 or status.get('SCED_status')!=2 or audit.get('status')!='PASS':
        raise ValueError(f'{tag}: completed audited SCUC/SCED required')
    members=pd.read_csv(RESULTS/f'{tag}_member_economics.csv')
    settlement=pd.read_csv(RESULTS/f'{tag}_period_settlement.csv')
    costs=settlement.groupby('consortium').GO_bid_cost_CNY.sum()
    rows=[]
    for m in members.itertuples():
        go_bid=float(costs.get(m.consortium,0.))
        if abs((m.GO_income-go_bid)-m.GO_profit_using_bid_cost_proxy)>1e-5:
            raise AssertionError(f'{tag}/{m.consortium}: GO bid-cost identity')
        awarded=m.consortium_revenue>1e-6
        dco_min_income=m.DR_outside_option_CNY+m.migration_cost_CNY+m.incremental_risk_cost_CNY
        dco_max_income=m.consortium_revenue-go_bid
        joint_surplus=dco_max_income-dco_min_income
        rows.append(dict(run_id=tag,consortium=m.consortium,
                         reserve_demand_factor=status.get('sensitivity_changes',{}).get('reserve_demand_factor',1.),
                         participation='awarded' if awarded else 'not_awarded',
                         consortium_revenue_CNY=m.consortium_revenue,
                         DCO_DR_outside_CNY=m.DR_outside_option_CNY,
                         DCO_migration_plus_risk_CNY=m.migration_cost_CNY+m.incremental_risk_cost_CNY,
                         GO_bid_cost_proxy_CNY=go_bid,
                         DCO_income_min_to_beat_DR_CNY=dco_min_income,
                         DCO_income_max_if_GO_covers_bid_CNY=dco_max_income,
                         simultaneous_surplus_bid_proxy_CNY=joint_surplus if awarded else None,
                         both_can_exceed_outside_proxy=int(joint_surplus>1e-6) if awarded else None,
                         caveat='Necessary fixed-revenue feasibility using GO bid cost, not independently verified realized generator cost'))
    return rows


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run-id',action='append',dest='runs',help='Repeat for multiple audited runs')
    parser.add_argument('--output',default='incentive_feasibility_bounds.csv',
                        help='Output CSV filename inside results/ch6')
    args=parser.parse_args()
    if args.output != Path(args.output).name or not args.output.endswith('.csv'):
        parser.error('--output must be a CSV filename, not a path')
    runs=args.runs or DEFAULT_RUNS
    progress=Progress(len(runs),'联合体双边参与边界')
    rows=[]
    for tag in runs:
        result=analyze(tag)
        rows.extend(result)
        active=[r for r in result if r['participation']=='awarded']
        progress.step(f'{tag}：中标成员 {len(active)}，双边代理条件可满足 {sum(r["both_can_exceed_outside_proxy"] for r in active)}')
    path=RESULTS/args.output
    write_csv(path,rows)
    path.write_bytes(path.read_bytes().replace(b'\r\n',b'\n'))
    print(f'[参与边界] {path}',flush=True)


if __name__=='__main__':main()
