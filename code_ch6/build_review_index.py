"""Build current four-scenario reviewer tables and the manuscript figure index."""
import json

import pandas as pd

from .build_figure_manifest import main as build_figure_manifest
from .common import RESULTS, Progress, config, write_csv


CASES=(
    ('S0','members_none_d3p5',False,1.,0),
    ('S1','S1_d3p5_robust_export',True,None,0),
    ('S2','S2_d3p5',False,.1,3),
    ('S3','diag_demand3p5_fixed',False,1.,3),
)


def main():
    progress=Progress(len(CASES)+2,'第六章主场景审阅索引')
    summary=pd.read_csv(RESULTS/'S1_S2_S3_high_demand_bounds.csv').set_index('run_id')
    cfg=config()
    params=[];metrics=[]
    for method,tag,dr_enabled,bandwidth,members in CASES:
        status=json.loads((RESULTS/f'{tag}_status.json').read_text(encoding='utf-8'))
        audit=json.loads((RESULTS/f'{tag}_independent_audit.json').read_text(encoding='utf-8'))
        robust=json.loads((RESULTS/f'{tag}_robust_box_audit.json').read_text(encoding='utf-8'))
        if (tag not in summary.index or status.get('SCED_status')!=2
                or not status.get('exports_complete')
                or audit.get('status')!='PASS' or robust.get('status')!='PASS'):
            raise RuntimeError(f'{tag}: no longer a complete audited market case')
        row=summary.loc[tag]
        objective=float(row.feasible_objective_CNY)
        lower=float(row.lower_bound_CNY)
        gap=float(row.SCUC_gap)
        if abs(float(status['SCED_objective_CNY'])-objective)>1e-5:
            raise RuntimeError(f'{tag}: summary objective changed')
        params.append(dict(scenario_id='region3_up_3p5',method=method,run_id=tag,
                           seed=cfg['seed'],scale=cfg['periods'],
                           disturbance_type='region3_positive_reserve_demand',
                           parameter_name='reserve_demand_factor',parameter_value=3.5,
                           region3_up_reserve_MW=122.5,
                           bandwidth_factor='' if bandwidth is None else bandwidth,
                           active_consortia_count=members,DR_enabled=dr_enabled,
                           status_file=f'{tag}_status.json'))
        metrics.append(dict(scenario_id='region3_up_3p5',method=method,run_id=tag,
                            objective_value=objective,cost=objective,
                            runtime=float(status['SCUC_runtime_s'])+
                                    float(status['SCED_runtime_s']),
                            feasibility='AUDITED_SCED_AND_ROBUST_BOX',gap=gap,
                            SCUC_lower_bound_CNY=lower,
                            virtual_reserve_MWh=float(row.virtual_reserve_MWh),
                            paid_DR_down_MWh=float(row.paid_DR_down_MWh),
                            objective_scope='modeled_procurement_CNY_including_DR_payment_if_S1',
                            source_status_file=f'{tag}_status.json'))
        progress.step(f'{method}：SCED与双状态审计通过，目标 {objective:,.2f} 元')
    for name,rows in (('scenario_params.csv',params),('method_metrics.csv',metrics)):
        path=RESULTS/name
        write_csv(path,rows)
        path.write_bytes(path.read_bytes().replace(b'\r\n',b'\n'))
    progress.step('保存同口径四场景参数与主指标CSV')
    build_figure_manifest()
    progress.step('核对并保存正文27张图片索引')


if __name__=='__main__':
    main()
