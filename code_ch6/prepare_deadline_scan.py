"""Retime one fixed task batch for each proposed deadline, without solving markets."""
from __future__ import annotations

import pandas as pd

from .common import RESULTS, Progress, sha256, write_csv, write_json
from .deadline_baseline import retime_batch


DEADLINES = (63, 71, 79, 87, 95)
DT_H = 0.25


def main():
    source = RESULTS/'task_samples.csv'
    center_path = RESULTS/'centers.csv'
    samples = pd.read_csv(source)
    centers = pd.read_csv(center_path).set_index('center')
    outdir = RESULTS/'deadline_inputs'
    outdir.mkdir(parents=True,exist_ok=True)
    progress = Progress(len(DEADLINES)+1,'截止时间输入重建')
    metrics=[];bounds=[]
    for deadline in DEADLINES:
        rows=[];pool_sample_bounds={}
        nominal_loss=0.;sample_loss=0.;max_balance_error=0.;max_capacity_error=0.
        for (center,sample),group in samples.groupby(['center','sample'],sort=True):
            group=group.sort_values('t')
            if group.t.tolist()!=list(range(96)):
                raise ValueError(f'{center}/{sample}: expected 96 distinct periods')
            if center not in centers.index:
                raise ValueError(f'{center}: center metadata missing')
            batch=float(group.batch_tasks.iloc[0]);cap=float(centers.loc[center,'max_rate_tasks_per_h'])
            if group.batch_tasks.nunique()!=1:
                raise ValueError(f'{center}/{sample}: inconsistent batch amount')
            consortium=str(centers.loc[center,'consortium'])
            pool_sample_bounds[consortium,int(sample)]=(
                pool_sample_bounds.get((consortium,int(sample)),0.)
                +max(0.,batch-cap*(deadline+1)*DT_H))
            if deadline==95:
                rates=group.baseline_rate_tasks_per_h.to_numpy(float)
                loss=float(group.baseline_deadline_loss_tasks.iloc[0])
            else:
                rates,loss=retime_batch(group.baseline_rate_tasks_per_h.to_numpy(float),
                                        [cap]*96,batch,deadline,DT_H)
            balance_error=abs(float(sum(rates)*DT_H+loss-batch))
            capacity_error=max(0.,float(max(rates)-cap))
            max_balance_error=max(max_balance_error,balance_error)
            max_capacity_error=max(max_capacity_error,capacity_error)
            if balance_error>1e-5 or capacity_error>1e-8 or max(rates[deadline+1:],default=0.)>1e-10:
                raise AssertionError(f'{center}/{sample}: deadline conservation/capacity failed')
            if int(sample)==0:nominal_loss+=loss
            else:sample_loss+=loss
            for record,rate in zip(group.to_dict('records'),rates):
                record['baseline_rate_tasks_per_h']=float(rate)
                record['baseline_deadline_loss_tasks']=loss
                rows.append(record)
        path=outdir/f'task_samples_deadline_{deadline}.csv'
        write_csv(path,rows,fields=samples.columns.tolist())
        path.write_bytes(path.read_bytes().replace(b'\r\n',b'\n'))
        for (consortium,sample),minimum_loss in sorted(pool_sample_bounds.items()):
            bounds.append(dict(deadline_period=deadline,deadline_hour=(deadline+1)*DT_H,
                consortium=consortium,sample=sample,no_migration_minimum_loss_tasks=minimum_loss,
                zero_loss_DR_ruled_out_by_capacity=int(minimum_loss>1e-5)))
        metrics.append(dict(deadline_period=deadline,deadline_hour=(deadline+1)*DT_H,
            file=str(path.relative_to(RESULTS)),sha256=sha256(path),centers=len(centers),
            samples=samples['sample'].nunique(),rows=len(rows),
            nominal_deadline_loss_tasks=nominal_loss,nonnominal_deadline_loss_tasks_sum=sample_loss,
            positive_capacity_bound_pool_samples=sum(v>1e-5 for v in pool_sample_bounds.values()),
            max_task_balance_error=max_balance_error,max_capacity_error_tasks_h=max_capacity_error,
            status='INPUT_ONLY_REVALUE_DR_AND_DCO_BEFORE_MARKET'))
        progress.step(f'tD={deadline}，截止 {(deadline+1)*DT_H:g} h，名义无迁移损失 {nominal_loss:.2f} 任务')
    metrics_path=RESULTS/'deadline_input_scan_metrics.csv'
    bounds_path=RESULTS/'deadline_dr_capacity_bounds.csv'
    write_csv(metrics_path,metrics);write_csv(bounds_path,bounds)
    for path in (metrics_path,bounds_path):
        path.write_bytes(path.read_bytes().replace(b'\r\n',b'\n'))
    write_json(RESULTS/'deadline_input_scan_provenance.json',dict(
        source_task_samples_sha256=sha256(source),centers_sha256=sha256(center_path),
        deadlines=list(DEADLINES),dt_h=DT_H,
        interpretation='Hold the same batch tasks and task unit energy; retime only the no-migration baseline before each deadline.',
        limitation='Input and no-migration capacity bounds only. Revalue DR and DCO offers, then solve the joint model. A reference loss does not prove joint infeasibility.'))
    progress.step('保存五档任务输入、处理能力下界和来源哈希；未执行出清')


if __name__=='__main__':main()
