"""Pairwise procurement-objective interval checks for audited CVaR cases."""
import hashlib
import itertools

import pandas as pd

from .common import RESULTS, Progress, sha256, write_csv


def main():
    source = RESULTS / 'risk_five_case_market_metrics.csv'
    frame = pd.read_csv(source).sort_values('fraction')
    if len(frame) != 5 or frame.fraction.tolist() != [0., .0025, .005, .01, .02]:
        raise ValueError('Expected five ordered CVaR cases')
    progress = Progress(11, 'CVaR五档目标区间逐对核验')
    inputs = [source]
    for row in frame.itertuples():
        status_path = RESULTS / f'{row.run_id}_status.json'
        bound_path = RESULTS / f'{row.bound_run_id}_status.json'
        if (sha256(status_path) != row.status_sha256 or
                sha256(bound_path) != row.bound_status_sha256 or
                row.SCUC_best_bound_CNY > row.SCED_objective_CNY + 1e-5):
            raise ValueError(f'{row.run_id}: stale status or reversed objective bounds')
        inputs.extend([status_path, bound_path])
    output = []
    for a, b in itertools.combinations(frame.itertuples(), 2):
        lo = b.SCUC_best_bound_CNY - a.SCED_objective_CNY
        hi = b.SCED_objective_CNY - a.SCUC_best_bound_CNY
        if lo > 1e-5:
            state = 'STRICT_INCREASE'
        elif hi < -1e-5:
            state = 'STRICT_DECREASE'
        else:
            state = 'OVERLAPPING_OPTIMALITY_INTERVALS'
        output.append(dict(lower_fraction=a.fraction, higher_fraction=b.fraction,
                           lower_run_id=a.run_id, higher_run_id=b.run_id,
                           higher_minus_lower_min_CNY=lo,
                           higher_minus_lower_max_CNY=hi,
                           direction_state=state,
                           caveat='Different CVaR case offers were revalued; comparison concerns each market procurement objective, not a fixed-offer pure-risk effect'))
        progress.step(f'{a.fraction:.2%}→{b.fraction:.2%}: {state}')
    path = RESULTS / 'risk_pairwise_objective_bounds.csv'
    write_csv(path, output)
    path.write_bytes(path.read_bytes().replace(b'\r\n', b'\n'))
    manifest = RESULTS / 'risk_pairwise_objective_bounds_sources.csv'
    write_csv(manifest, [dict(path=str(p.relative_to(RESULTS.parents[2])),
                              sha256_lf=hashlib.sha256(p.read_bytes().replace(b'\r\n', b'\n')).hexdigest())
                         for p in sorted(set(inputs))])
    manifest.write_bytes(manifest.read_bytes().replace(b'\r\n', b'\n'))
    progress.step(f'保存{len(output)}组方向判别及来源哈希')


if __name__ == '__main__':
    main()
