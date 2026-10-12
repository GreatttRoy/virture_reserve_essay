"""Certify a joint-scan objective bound from a nested one-axis optimum.

No optimization is run. The certificate is specific to the 105 MW case and
the current joint builder, where GO offer capacity enters only as an upper
bound on the paired-award variable.
"""
import json

import numpy as np
import pandas as pd

from .common import RESULTS, ROOT, Progress, exported_csv_matches, sha256, write_csv
from .experiment_inputs import consortium_inputs
from .scan_inputs import transform_inputs


ANCHOR='diag_demand3_bw0p02_fixed'
JOINT='joint_b0p02_a0p02_warmstart_v2'


def read_run(tag):
    status_path=RESULTS/f'{tag}_status.json'
    status=json.loads(status_path.read_text(encoding='utf-8'))
    for suffix in ('independent_audit','robust_box_audit'):
        path=RESULTS/f'{tag}_{suffix}.json'
        if json.loads(path.read_text(encoding='utf-8')).get('status')!='PASS':
            raise ValueError(f'{tag}: {suffix} not PASS')
    if not status.get('exports_complete') or status.get('SCED_status')!=2:
        raise ValueError(f'{tag}: complete fixed-integer SCED required')
    reserve=RESULTS/f'{tag}_reserve.csv'
    if not exported_csv_matches(reserve,status['export_sha256']['reserve']):
        raise ValueError(f'{tag}: reserve hash mismatch')
    return status,float(pd.read_csv(reserve).quantity_MW.sum()*.25)


def main():
    progress=Progress(5,'联合敏感性角点目标界证书')
    anchor,anchor_mwh=read_run(ANCHOR)
    joint,joint_mwh=read_run(JOINT)
    if (anchor.get('scenario')!='S3' or joint.get('scenario')!='S3' or
            anchor.get('sensitivity_changes')!={'reserve_demand_factor':3,'bandwidth_factor':0.02} or
            joint.get('sensitivity_changes')!={'reserve_demand_factor':3,'bandwidth_factor':0.02,
                                               'destination_reserve_factor':0.02} or
            anchor.get('solver_status')!=2 or anchor.get('gap',1)>1e-8 or
            joint.get('solver_status')!=9 or joint.get('result_quality')!='BOUNDED_FEASIBLE'):
        raise ValueError('Run states do not match the certified four-corner design')
    if anchor.get('offer_sha256')!=joint.get('offer_sha256'):
        raise ValueError('DCO offer source changed')
    for field,filename in (('task_samples_sha256','task_samples.csv'),
                           ('dr_metrics_sha256','DR_pool_metrics.csv')):
        if joint.get(field)!=sha256(RESULTS/filename):
            raise ValueError(f'Joint source hash mismatch: {filename}')
        if anchor.get(field) is not None and anchor[field]!=joint[field]:
            raise ValueError(f'Anchor source hash mismatch: {filename}')
    anchor_physical=json.loads((RESULTS/f'{ANCHOR}_robust_box_audit.json').read_text())['input_sha256']
    joint_physical=json.loads((RESULTS/f'{JOINT}_robust_box_audit.json').read_text())['input_sha256']
    if anchor_physical!=joint_physical:
        raise ValueError('Physical input hashes differ')
    progress.step('两个出清状态、来源及审计通过')

    # Older anchor statuses did not persist task-sample hashes. Compare the
    # exported baseline trajectory and initial batch identity directly.
    a_task=pd.read_csv(RESULTS/f'{ANCHOR}_task_trajectory.csv')
    j_task=pd.read_csv(RESULTS/f'{JOINT}_task_trajectory.csv')
    merged=a_task.merge(j_task,on=['center','t','sample'],suffixes=('_a','_j'),validate='one_to_one')
    if len(merged)!=len(a_task) or len(merged)!=len(j_task):
        raise ValueError('Task trajectory keys differ')
    baseline_error=float(np.max(np.abs(merged.baseline_power_MW_a-merged.baseline_power_MW_j)))
    initial=merged[merged.t==0]
    def initial_batch(suffix):
        return sum(initial[f'{field}_{suffix}'] for field in
                   ('remaining_N_tasks','remaining_M_tasks','processed_tasks','inflight_tasks'))
    batch_error=float(np.max(np.abs(initial_batch('a')-initial_batch('j'))))
    if baseline_error>1e-8 or batch_error>1e-5:
        raise ValueError('Task sample or no-migration baseline differs')
    progress.step('24,192条基线功率与初始任务批次一致')

    base=consortium_inputs(1.)
    low_bandwidth=transform_inputs(base,anchor['sensitivity_changes'])
    joint_inputs=transform_inputs(base,joint['sensitivity_changes'])
    if low_bandwidth.keys()!=joint_inputs.keys():
        raise ValueError('Input keys differ')
    for key in low_bandwidth:
        if key!='go_offers' and low_bandwidth[key]!=joint_inputs[key]:
            raise ValueError(f'Non-GO input changed: {key}')
    a_offers=low_bandwidth['go_offers'];j_offers=joint_inputs['go_offers']
    if len(a_offers)!=len(j_offers) or not a_offers:
        raise ValueError('GO offer set changed')
    for original,tight in zip(a_offers,j_offers):
        if ({k:v for k,v in original.items() if k!='capacity_MW'}!=
                {k:v for k,v in tight.items() if k!='capacity_MW'} or
                tight['capacity_MW']>original['capacity_MW']+1e-9):
            raise ValueError('GO offer metadata or capacity nesting failed')
    progress.step(f'{len(j_offers)}个GO报价段仅收紧容量，其他输入相同')

    anchor_opt=float(anchor['SCED_objective_CNY'])
    if abs(anchor_opt-float(anchor['objective_CNY']))>1.:
        raise ValueError('Anchor SCUC/SCED objective disagreement')
    solver_lower=float(joint['best_bound_CNY'])
    upper=float(joint['SCED_objective_CNY'])
    if solver_lower>upper+1. or anchor_opt>upper+1.:
        raise ValueError('Nested lower bound exceeds joint feasible objective')
    lower=max(solver_lower,anchor_opt)
    row=dict(anchor_run=ANCHOR,joint_run=JOINT,
             anchor_optimal_objective_CNY=anchor_opt,
             joint_solver_lower_bound_CNY=solver_lower,
             joint_nested_lower_bound_CNY=anchor_opt,
             certified_joint_lower_bound_CNY=lower,
             joint_SCED_feasible_upper_bound_CNY=upper,
             certified_objective_width_CNY=upper-lower,
             certified_objective_relative_gap=(upper-lower)/max(abs(upper),1.),
             joint_solver_reported_gap=float(joint['gap']),
             joint_SCED_vs_solver_bound_gap=float(joint['SCED_gap_from_SCUC_bound']),
             anchor_exported_award_MWh=anchor_mwh,
             joint_exported_award_MWh=joint_mwh,
             max_baseline_power_difference_MW=baseline_error,
             max_initial_batch_difference_tasks=batch_error,
             joint_award_optimality='UNPROVEN',
             scope='GO容量上限收紧的采购目标界；不证明零中标最优或带宽与配套的交互效应')
    output=RESULTS/'joint_bandwidth_availability_corner_bounds.csv'
    write_csv(output,[row]);output.write_bytes(output.read_bytes().replace(b'\r\n',b'\n'))
    progress.step(f'目标区间 [{lower:.2f}, {upper:.2f}] 元')
    sources=[RESULTS/f'{tag}_{suffix}' for tag in (ANCHOR,JOINT)
             for suffix in ('status.json','reserve.csv','independent_audit.json',
                            'robust_box_audit.json','task_trajectory.csv')]
    sources += [RESULTS/'DCO_offer_candidates.csv',RESULTS/'task_samples.csv',
                RESULTS/'DR_pool_metrics.csv',output]
    from pathlib import Path
    sources += [Path(__file__),Path(__file__).with_name('scan_inputs.py'),
                Path(__file__).with_name('joint_model.py')]
    manifest=RESULTS/'joint_bandwidth_availability_corner_bounds_manifest.csv'
    write_csv(manifest,[dict(path=str(path.resolve().relative_to(ROOT.resolve())),sha256=sha256(path))
                        for path in sources])
    manifest.write_bytes(manifest.read_bytes().replace(b'\r\n',b'\n'))
    progress.step('输入、结果与模型源码哈希清单完成')


if __name__=='__main__':main()
