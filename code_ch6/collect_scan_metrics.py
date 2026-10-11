"""Collect audited server-scan outcomes without treating missing cases as zero."""
import argparse
import json
from collections import defaultdict

import pandas as pd

from .common import RESULTS, Progress, exported_csv_matches, write_csv
from .run_scan_batch import cases, existing_state


def one_case(case, dt_h):
    tag = case['run_id']
    state = existing_state(case)
    if state == 'conflict':
        raise ValueError(f'{tag}: status inputs or offer hash conflict with scan definition')
    row = dict(group=case['group'],run_id=tag,state=state,
               bandwidth_factor=case['changes'].get('bandwidth_factor',1.),
               destination_reserve_factor=case['changes'].get('destination_reserve_factor',1.),
               reserve_demand_factor=case['changes'].get('reserve_demand_factor',1.),
               markup_factor=case['changes'].get('markup_factor',1.),
               source_up_reserve_MW=35.*case['changes'].get('reserve_demand_factor',1.))
    if state != 'complete':
        return row
    status = json.loads((RESULTS/f'{tag}_status.json').read_text(encoding='utf-8'))
    for suffix in ['reserve','awards','prices']:
        if not exported_csv_matches(RESULTS/f'{tag}_{suffix}.csv',status['export_sha256'][suffix]):
            raise ValueError(f'{tag}: {suffix} export hash mismatch')
    reserve = pd.read_csv(RESULTS/f'{tag}_reserve.csv')
    members = pd.read_csv(RESULTS/f'{tag}_member_economics.csv')
    if set(reserve.consortium) != set(members.consortium):
        raise ValueError(f'{tag}: member/award consortium mismatch')
    grouped = reserve.groupby('consortium').quantity_MW.sum()*dt_h
    active_names={name for name,amount in grouped.items() if amount>1e-6}
    active_members=members[members.consortium.isin(active_names)]
    row.update(SCUC_objective_CNY=status['objective_CNY'],
               SCED_objective_CNY=status['SCED_objective_CNY'],
               SCUC_gap=status['gap'],
               virtual_reserve_MWh=float(grouped.sum()),
               awarded_consortia=len(active_names),
               active_DCO_net_CNY=float(active_members.DCO_net_before_opportunity.sum()),
               active_DCO_increment_over_DR_CNY=float(active_members.DCO_increment_over_DR.sum()),
               active_DR_outside_option_CNY=float(active_members.DR_outside_option_CNY.sum()),
               GO_profit_bid_proxy_CNY=float(members.GO_profit_using_bid_cost_proxy.sum()),
               consortium_revenue_CNY=float(members.consortium_revenue.sum()),
               migration_cost_CNY=float(members.migration_cost_CNY.sum()),
               incremental_risk_cost_CNY=float(members.incremental_risk_cost_CNY.sum()))
    for name in ['CRVRC-1','CRVRC-2','CRVRC-3']:
        key = name.replace('-','_')
        member = members.set_index('consortium').loc[name]
        row[f'{key}_MWh'] = float(grouped.get(name,0.))
        row[f'{key}_DCO_increment_over_DR_CNY'] = float(member.DCO_increment_over_DR)
        row[f'{key}_GO_profit_bid_proxy_CNY'] = float(member.GO_profit_using_bid_cost_proxy)
    if abs(row['virtual_reserve_MWh']-sum(row[f'CRVRC_{i}_MWh'] for i in (1,2,3)))>1e-6:
        raise AssertionError(f'{tag}: reserve aggregation mismatch')
    return row


def collect(group='all'):
    selected = cases(group)
    progress = Progress(len(selected),f'{group}敏感性结果收集')
    rows = []
    for case in selected:
        row = one_case(case,.25)
        rows.append(row)
        progress.step(f'{case["run_id"]}：{row["state"]}')
    return rows


def save_metrics(group, rows):
    path = RESULTS/f'server_scan_{group}_metrics.csv'
    fields = list(dict.fromkeys(key for row in rows for key in row))
    write_csv(path,rows,fields=fields)
    path.write_bytes(path.read_bytes().replace(b'\r\n',b'\n'))
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--group',choices=['all','bandwidth','availability','demand','markup','joint'],default='all')
    args = parser.parse_args()
    rows = collect(args.group)
    path = save_metrics(args.group,rows)
    counts = defaultdict(int)
    for row in rows: counts[row['state']] += 1
    print(f'[结果表] {path}；状态统计 {dict(counts)}',flush=True)


if __name__ == '__main__':
    main()
