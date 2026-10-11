"""Define nonzero absolute CVaR task-loss budgets from the fixed nominal batch."""
import pandas as pd

from .common import RESULTS, Progress, sha256, write_csv, write_json


FRACTIONS=(0.,.0025,.005,.01,.02)


def main():
    sample_path=RESULTS/'task_samples.csv';center_path=RESULTS/'centers.csv'
    samples=pd.read_csv(sample_path);centers=pd.read_csv(center_path)
    nominal=samples[(samples.t==0)&(samples['sample']==0)][['center','batch_tasks']]
    nominal=nominal.merge(centers[['center','consortium']],on='center',validate='one_to_one')
    if len(nominal)!=len(centers) or nominal.batch_tasks.le(0).any():
        raise ValueError('Unexpected nominal task batch')
    pools=nominal.groupby('consortium').batch_tasks.sum()
    total=float(pools.sum())
    if len(pools)!=3 or abs(total-14_640_000)>1e-5:
        raise ValueError('Recheck nominal workload before setting risk budgets')
    progress=Progress(len(FRACTIONS)+1,'CVaR任务损失限额设计')
    rows=[]
    for fraction in FRACTIONS:
        global_limit=total*fraction
        pool_limits=(pools*fraction).to_dict()
        if abs(sum(pool_limits.values())-global_limit)>1e-6:
            raise AssertionError('Risk budget allocation does not sum to global limit')
        for consortium,amount in sorted(pool_limits.items()):
            rows.append(dict(limit_fraction_of_nominal_batch=fraction,
                global_CVaR_limit_tasks=global_limit,consortium=consortium,
                pool_nominal_batch_tasks=float(pools[consortium]),
                pool_CVaR_limit_tasks=float(amount),
                interpretation='Absolute expected-tail task-loss limit; pool prevaluation receives proportional share'))
        progress.step(f'{fraction:.2%}：全局 {global_limit:.0f} 任务，三池分摊合计一致')
    path=RESULTS/'risk_limit_cases.csv'
    write_csv(path,rows);path.write_bytes(path.read_bytes().replace(b'\r\n',b'\n'))
    write_json(RESULTS/'risk_limit_cases_provenance.json',dict(
        task_samples_sha256=sha256(sample_path),centers_sha256=sha256(center_path),
        nominal_total_tasks=total,fractions=list(FRACTIONS),confidence=.9,
        basis='Research design: each absolute CVaR task-loss budget equals fraction times nominal initial batch; pool shares are proportional to pool nominal task totals.',
        limitation='Pool CVaR budgets are preparation constraints, not algebraically equal to the joint CVaR of aggregate loss. Revalue DR and DCO offers for every case.'))
    progress.step('保存绝对限额、分摊和输入哈希；未执行敏感性出清')


if __name__=='__main__':main()
