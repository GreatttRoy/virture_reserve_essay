"""Conditional full-activation energy-bid cost for awarded paired GO reserve.

This is an energy-cost diagnostic, not a realized activation, opportunity cost,
or counterfactual consortium profit.
"""
import argparse
import hashlib
import json

import pandas as pd

from .common import RESULTS, Progress, exported_csv_matches, sha256, write_csv


def integral(segments, power):
    remaining = max(0., float(power))
    cost = 0.
    for width, price in segments:
        used = min(remaining, width)
        cost += used * price
        remaining -= used
    if remaining > 1e-6:
        raise ValueError('Power exceeds energy-segment capacity')
    return cost


def analyze(tag):
    status = json.loads((RESULTS / f'{tag}_status.json').read_text())
    audit = json.loads((RESULTS / f'{tag}_independent_audit.json').read_text())
    if status.get('solver_status') != 2 or status.get('SCED_status') != 2 or audit.get('status') != 'PASS':
        raise ValueError(f'{tag}: completed audited SCUC/SCED required')
    dispatch_path = RESULTS / f'{tag}_dispatch.csv'
    if not exported_csv_matches(dispatch_path, status.get('export_sha256', {}).get('dispatch')):
        raise ValueError(f'{tag}: dispatch export hash mismatch')
    generator_path = RESULTS / 'calibrated_generator_candidates.json'
    robust = json.loads((RESULTS / f'{tag}_robust_box_audit.json').read_text())
    if robust.get('status') != 'PASS':
        raise ValueError(f'{tag}: robust-box audit required')
    expected_generator_hash = (status.get('calibrated_generators_sha256')
                               or robust.get('input_sha256', {}).get('calibrated_generator_candidates.json'))
    if sha256(generator_path) != expected_generator_hash:
        raise ValueError(f'{tag}: generator input hash mismatch')
    gens = {g['name']: g for g in json.loads(generator_path.read_text())}
    dispatch = pd.read_csv(dispatch_path)
    members = pd.read_csv(RESULTS / f'{tag}_member_economics.csv').set_index('consortium')
    rows = []
    for row in dispatch.itertuples():
        if row.paired <= 1e-8:
            continue
        g = gens[row.generator]
        if not g['consortium'] or row.power + row.paired > g['pmax'] + 1e-5:
            raise ValueError(f'{tag}/{row.generator}/{row.t}: invalid paired headroom')
        energy_bid = .25 * (integral(g['energy_segments'], row.power + row.paired)
                      - integral(g['energy_segments'], row.power))
        rows.append(dict(run_id=tag, consortium=g['consortium'], generator=row.generator,
                         t=int(row.t), paired_MW=row.paired,
                         conditional_full_activation_MWh=.25 * row.paired,
                         conditional_incremental_energy_bid_CNY=energy_bid))
    by_member = pd.DataFrame(rows).groupby('consortium', as_index=False).agg({
        'conditional_full_activation_MWh': 'sum', 'conditional_incremental_energy_bid_CNY': 'sum'})
    summary = []
    for member in by_member.itertuples():
        m = members.loc[member.consortium]
        summary.append(dict(run_id=tag, consortium=member.consortium,
                            conditional_full_activation_MWh=member.conditional_full_activation_MWh,
                            conditional_incremental_energy_bid_CNY=member.conditional_incremental_energy_bid_CNY,
                            GO_reserve_income_CNY=m.GO_income,
                            GO_income_minus_conditional_energy_bid_CNY=m.GO_income-member.conditional_incremental_energy_bid_CNY,
                            GO_bid_cost_proxy_CNY=m.GO_income-m.GO_profit_using_bid_cost_proxy,
                            caveat='Full activation at scheduled power; excludes opportunity, startup, redispatch, network response and activation settlement; not realized GO profit'))
    return rows, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run-id', action='append', dest='runs')
    args = parser.parse_args()
    runs = args.runs or ['S2_d3p5', 'diag_demand3p5_fixed']
    progress = Progress(len(runs), '机组条件性全额调用能量报价成本')
    detail, summary = [], []
    for tag in runs:
        d, s = analyze(tag)
        detail.extend(d)
        summary.extend(s)
        progress.step(f'{tag}：{len(d)}个有配套备用的机组时段，{len(s)}家联合体')
    write_csv(RESULTS / 'GO_conditional_activation_periods.csv', detail)
    write_csv(RESULTS / 'GO_conditional_activation_summary.csv', summary)
    sources = [RESULTS / 'calibrated_generator_candidates.json']
    for tag in runs:
        sources.extend(RESULTS / f'{tag}_{suffix}' for suffix in
                       ['status.json', 'independent_audit.json', 'robust_box_audit.json',
                        'dispatch.csv', 'member_economics.csv'])
    write_csv(RESULTS / 'GO_conditional_activation_sources.csv',
              [dict(path=str(path.relative_to(RESULTS.parents[2])),
                    sha256_lf=hashlib.sha256(path.read_bytes().replace(b'\r\n', b'\n')).hexdigest())
               for path in sources])
    for name in ['GO_conditional_activation_periods.csv', 'GO_conditional_activation_summary.csv',
                 'GO_conditional_activation_sources.csv']:
        path = RESULTS / name
        path.write_bytes(path.read_bytes().replace(b'\r\n', b'\n'))
    print(pd.DataFrame(summary).to_string(index=False), flush=True)


if __name__ == '__main__':
    main()
