"""Certify deadline-71 joint infeasibility via a looser nominal no-call UC.

The diagnostic uses the same fixed sample-0 load and network, but only 35 MW
region-3 direct up reserve and no paired-reserve headroom. Every joint solution
would map to its feasible solution if the maximum virtual award is below 87.5 MW.
"""
import json
from pathlib import Path

import pandas as pd

from .common import RESULTS, Progress, sha256, write_json


def main():
    progress = Progress(4, '截止71档松弛模型不可行证书')
    tag = 'deadline_71'
    status_path = RESULTS / f'{tag}_status.json'
    diagnostic_path = RESULTS / 'deadline71_network_d1_diagnostic.json'
    offer_path = RESULTS / 'deadline_71_DCO_offer_candidates.csv'
    generator_path = RESULTS / 'calibrated_generator_candidates.json'
    status = json.loads(status_path.read_text())
    diagnostic = json.loads(diagnostic_path.read_text())
    if (status.get('scenario') != 'S3' or status.get('sensitivity_changes') !=
            {'deadline_period': 71, 'reserve_demand_factor': 3.5} or
            diagnostic.get('deadline_period') != 71 or
            diagnostic.get('reserve_demand_factor') != 1. or
            sha256(RESULTS / status['task_samples_file']) != status['task_samples_sha256'] or
            diagnostic.get('task_samples_sha256') != status['task_samples_sha256'] or
            sha256(generator_path) != diagnostic.get('calibrated_generators_sha256') or
            sha256(offer_path) != status.get('offer_sha256')):
        raise AssertionError('Deadline-71 case and relaxed UC inputs disagree')
    progress.step('核对任务、机组、报价及两次运行的输入来源')
    stages = diagnostic.get('stages', [])
    if (len(stages) != 1 or stages[0].get('stage') != 'nominal_96period_UC' or
            stages[0].get('solver_status') != 3 or stages[0].get('solutions') != 0):
        raise AssertionError('The weaker nominal UC has not been proved infeasible')
    progress.step('核对96时段名义网络UC求解器不可行状态')
    offers = pd.read_csv(offer_path)
    if offers.empty or offers.capacity_MW.isna().any() or (offers.capacity_MW < 0).any():
        raise AssertionError('Invalid offer capacities')
    offered_by_t = offers.groupby('t').capacity_MW.sum()
    if not set(offered_by_t.index).issubset(set(range(96))):
        raise AssertionError('Offer period outside the horizon')
    max_virtual = float(offered_by_t.max())
    joint_requirement = 35. * 3.5
    relaxed_direct = 35.
    direct_min = joint_requirement - max_virtual
    if direct_min < relaxed_direct - 1e-8:
        raise AssertionError('Virtual offers too large for relaxation inclusion proof')
    progress.step(f'核对每时段虚拟报价上限{max_virtual:g} MW；直接备用至少{direct_min:g} MW')
    sources = [status_path, diagnostic_path, offer_path, generator_path,
               RESULTS / status['task_samples_file'], RESULTS / 'centers.csv',
               RESULTS / 'network_buses.csv', RESULTS / 'network_branches.csv',
               RESULTS / 'network_ptdf.csv', RESULTS / 'wind_box.csv',
               Path(__file__), Path(__file__).with_name('diagnose_deadline_network.py'),
               Path(__file__).with_name('joint_model.py'),
               Path(__file__).with_name('unit_commitment.py')]
    write_json(RESULTS / 'deadline_71_relaxation_certificate.json', dict(
        status='PASS', conclusion='JOINT_INFEASIBLE_BY_NOMINAL_UC_RELAXATION',
        full_joint_solver_status=status.get('solver_status'),
        relaxed_nominal_UC_solver_status=stages[0]['solver_status'],
        region3_joint_up_requirement_MW=joint_requirement,
        max_total_virtual_offer_MW_per_period=max_virtual,
        min_direct_up_requirement_MW_per_period=direct_min,
        relaxed_direct_up_requirement_MW=relaxed_direct,
        margin_MW=direct_min-relaxed_direct,
        model_inclusion='Sample-0 normal-state task load, UC, line limits and wind forecast are shared; relaxed UC removes paired headroom and robust/call-state restrictions. Any full-joint solution would satisfy this relaxed UC after setting paired reserve to zero.',
        scope='Current fixed normal-state baseline and prepared offers; not a claim about a model with endogenous normal-state task rescheduling',
        source_sha256={str(path.relative_to(RESULTS.parents[2])): sha256(path)
                       for path in sources}))
    progress.step('保存松弛模型包含关系及逐文件来源哈希')


if __name__ == '__main__':
    main()
