"""Audit and summarize CVaR-limit DR outside options without implying market results."""
import json
import pandas as pd

from .common import RESULTS, Progress, sha256, write_csv
from .risk_case import risk_limits_for_fraction


CASES=((0.,'risk_0'),(.0025,'risk_0p0025'),(.005,'risk_0p005'),
       (.01,'risk_0p01'),(.02,'risk_0p02'))


def main():
    progress=Progress(len(CASES)+1,'CVaR限额DR结果汇总')
    rows=[]
    for fraction,tag in CASES:
        global_limit,pool=risk_limits_for_fraction(fraction)
        status=json.loads((RESULTS/f'{tag}_DR_pool_status.json').read_text(encoding='utf-8'))
        metrics_path=RESULTS/f'{tag}_DR_pool_metrics.csv'
        trajectory_path=RESULTS/f'{tag}_DR_pool_trajectory.csv'
        if (status.get('status')!='COMPLETE' or status.get('risk_limit_fraction')!=fraction
                or status.get('global_CVaR_limit_tasks')!=global_limit
                or status.get('risk_manifest_sha256')!=sha256(RESULTS/'risk_limit_cases.csv')
                or status.get('task_samples_sha256')!=sha256(RESULTS/'task_samples.csv')
                or status.get('metrics_sha256')!=sha256(metrics_path)
                or status.get('trajectory_sha256')!=sha256(trajectory_path)):
            raise RuntimeError(f'{tag}: DR result/provenance mismatch')
        metrics=pd.read_csv(metrics_path)
        if set(metrics.consortium)!=set(pool) or not (metrics.status=='POOL_OPTIMUM_NETWORK_NOT_YET_CHECKED').all():
            raise RuntimeError(f'{tag}: unexpected DR pool scope')
        for r in metrics.itertuples():
            if abs(r.risk_limit_tasks-pool[r.consortium])>1e-6:
                raise RuntimeError(f'{tag}: pool risk limit mismatch')
            rows.append(dict(risk_limit_fraction=fraction,global_CVaR_limit_tasks=global_limit,
                             consortium=r.consortium,pool_CVaR_limit_tasks=r.risk_limit_tasks,
                             DR_income_CNY=r.income_nominal_CNY,
                             status='DR_POOL_OPTIMUM_NETWORK_NOT_YET_CHECKED'))
        progress.step(f'{fraction:.2%}：三池DR状态、绝对限额及来源哈希通过')
    baseline={r['consortium']:r['DR_income_CNY'] for r in rows if r['risk_limit_fraction']==0}
    for r in rows:r['income_delta_from_zero_CNY']=r['DR_income_CNY']-baseline[r['consortium']]
    if max(abs(r['income_delta_from_zero_CNY']) for r in rows)>1e-4:
        raise RuntimeError('DR income varies; update manuscript interpretation')
    path=RESULTS/'risk_dr_outside_option_summary.csv'
    write_csv(path,rows);path.write_bytes(path.read_bytes().replace(b'\r\n',b'\n'))
    progress.step('保存五档逐池DR对照表；未执行联合体报价与市场出清')


if __name__=='__main__':main()
