"""Record the bounded deadline-79 UC-only warm-start attempt without overclaiming."""
import json
import re
from pathlib import Path

from .common import LOGS, RESULTS, Progress, sha256, write_json


def main():
    progress = Progress(3, '截止79档候选起点试跑记录')
    relaxed_path = RESULTS / 'deadline79_network_d1p44286_diagnostic.json'
    start_manifest_path = RESULTS / 'deadline79_network_d1p44286_joint_integer_start_manifest.json'
    status_path = RESULTS / 'deadline_79_uconly_trial_status.json'
    log_path = LOGS / 'deadline_79_uconly_trial.log'
    original_status_path = RESULTS / 'deadline_79_status.json'
    relaxed = json.loads(relaxed_path.read_text())
    start_manifest = json.loads(start_manifest_path.read_text())
    status = json.loads(status_path.read_text())
    original_status = json.loads(original_status_path.read_text())
    start_path = Path(start_manifest['start_file'])
    if (relaxed.get('deadline_period') != 79 or
            abs(relaxed.get('reserve_demand_factor', 0) - 50.5/35.) > 1e-8 or
            relaxed.get('stages', [])[-1].get('solver_status') != 2 or
            relaxed['stages'][-1].get('solutions', 0) < 1 or
            start_manifest.get('binary_entries') != 2304 or
            start_manifest.get('uc_only_start') is not True or
            sha256(start_path) != start_manifest.get('start_sha256') or
            status.get('mip_start_sha256') != sha256(start_path)):
        raise AssertionError('Relaxed solution and UC-only start provenance disagree')
    progress.step('核对50.5 MW正常状态诊断与2304项机组整数起点')
    if (status.get('scenario') != 'S3' or status.get('input_case_id') != 'deadline_79' or
            status.get('sensitivity_changes') != {'deadline_period': 79, 'reserve_demand_factor': 3.5} or
            status.get('solver_status') != 9 or status.get('sol_count') != 0 or
            status.get('exports_complete') is not False or
            original_status.get('task_samples_sha256') != status.get('task_samples_sha256') or
            original_status.get('offer_sha256') != status.get('offer_sha256')):
        raise AssertionError('Formal trial state or case inputs differ')
    log = log_path.read_text()
    matches = re.findall(r'Best objective -, best bound ([0-9.e+-]+), gap -', log)
    if ('User MIP start did not produce a new incumbent solution' not in log or
            'Solution count 0' not in log or not matches):
        raise AssertionError('Solver log does not confirm no incumbent at time limit')
    progress.step('核对120秒限时状态、零整数解和求解器最终下界')
    sources = [relaxed_path, start_manifest_path, start_path, status_path,
               original_status_path, log_path,
               RESULTS / 'deadline_79_DCO_offer_candidates.csv',
               RESULTS / 'deadline_inputs/task_samples_deadline_79.csv',
               Path(__file__), Path(__file__).with_name('diagnose_deadline_network.py'),
               Path(__file__).with_name('run_consortium.py')]
    write_json(RESULTS / 'deadline_79_uconly_trial_review.json', dict(
        status='UNRESOLVED', run_id='deadline_79_uconly_trial',
        relaxed_normal_state_direct_up_MW=50.5,
        relaxed_robust_network_solution_count=relaxed['stages'][-1]['solutions'],
        partial_UC_binary_entries=start_manifest['binary_entries'],
        full_joint_time_limit_s=status.get('time_limit_s'),
        full_joint_runtime_s=status.get('SCUC_runtime_s'),
        full_joint_solver_status=status['solver_status'],
        full_joint_integer_solutions=status['sol_count'],
        final_solver_lower_bound_CNY=float(matches[-1]) * 10000.,
        interpretation='Relaxed normal-state feasibility and a rejected partial MIP start neither prove full-joint feasibility nor infeasibility; no market outcome is exported',
        source_sha256={str(path.relative_to(RESULTS.parents[2])): sha256(path)
                       for path in sources}))
    progress.step('保存未解状态及全部输入、起点、日志哈希')


if __name__ == '__main__':
    main()
