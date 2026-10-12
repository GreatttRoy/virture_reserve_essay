"""Build, but do not solve, the full joint model and inventory variable scales."""
from collections import defaultdict
import json
from pathlib import Path

import gurobipy as gp
from gurobipy import GRB

from .common import LOGS, RESULTS, Progress, sha256, write_csv, write_json
from .experiment_inputs import consortium_inputs
from .joint_model import build_joint
from .scaling import Scales
from .scan_inputs import transform_inputs


POWER = {'power', 'up', 'down', 'paired', 'energy_segment', 'dco_award',
         'go_award', 'delta', 'flow_support'}
TASK = {'migrated_tasks', 'tasks_pN', 'tasks_pM', 'tasks_rN', 'tasks_rM',
        'tasks_eta', 'tasks_excess', 'attribution'}
BINARY = {'on', 'start', 'stop', 'arrive_choice'}
FRACTION = {'wind_participation'}


def family(name):
    for prefix, label in [('energy_segment_', 'energy_segment'),
                          ('flow_hi_', 'flow_support'), ('flow_lo_', 'flow_support'),
                          ('attribution_x_', 'attribution'), ('delta_', 'delta'),
                          ('dco_award_', 'dco_award'), ('go_award_', 'go_award'),
                          ('migrated_tasks_', 'migrated_tasks'),
                          ('arrive_choice_', 'arrive_choice')]:
        if name.startswith(prefix):
            return label
    return name.split('[', 1)[0]


def main():
    progress = Progress(4, '完整联合模型变量归一化审计')
    scales = Scales()
    data = transform_inputs(consortium_inputs(1.), {'reserve_demand_factor': 3.5})
    progress.step('读取S3同需求任务、机组、风电盒及报价输入')
    with gp.Env(params={'OutputFlag': 0}) as env, gp.Model('normalized_inventory', env=env) as model:
        build_joint(model, data, scales)
        model.update()
        progress.step(f'构建{model.NumVars}个变量、{model.NumConstrs}条约束；不启动优化')
        groups = defaultdict(list)
        for variable in model.getVars():
            groups[family(variable.VarName)].append(variable)
        expected = POWER | TASK | BINARY | FRACTION
        if set(groups) != expected:
            raise AssertionError(f'Unclassified or missing variable families: {sorted(set(groups)^expected)}')
        rows = []
        for name in sorted(groups):
            variables = groups[name]
            if name in BINARY:
                kind, factor = 'dimensionless_binary', 1.
                if any(v.VType != GRB.BINARY for v in variables):
                    raise AssertionError(f'{name}: nonbinary variable')
            elif name in FRACTION:
                kind, factor = 'dimensionless_fraction', 1.
                if any(v.VType != GRB.CONTINUOUS or v.LB < -1e-12 or v.UB > 1+1e-12
                       for v in variables):
                    raise AssertionError(f'{name}: fraction outside [0,1]')
            elif name in POWER:
                kind, factor = 'physical_MW_divided_by_power_scale', scales.power_MW
            else:
                kind, factor = 'physical_tasks_divided_by_task_scale', scales.tasks
            if name not in BINARY | FRACTION and any(v.VType != GRB.CONTINUOUS for v in variables):
                raise AssertionError(f'{name}: unexpected variable type')
            rows.append(dict(family=name, normalized_unit=kind,
                             physical_units_per_model_unit=factor, count=len(variables),
                             example_variable=variables[0].VarName,
                             min_lower_bound=min(v.LB for v in variables),
                             max_upper_bound=max(v.UB for v in variables)))
        if sum(row['count'] for row in rows) != model.NumVars:
            raise AssertionError('Variable inventory does not cover the model')
        status_path = RESULTS / 'diag_demand3p5_fixed_status.json'
        solution_path = LOGS / 'diag_demand3p5_fixed_incumbent.sol'
        status = json.loads(status_path.read_text())
        with solution_path.open() as handle:
            next(handle)
            objective_line = next(handle).strip()
        if not objective_line.startswith('# Objective value = '):
            raise AssertionError('Saved solution objective header is absent')
        saved_normalized_objective = float(objective_line.split('=', 1)[1])
        if (status.get('variables') != model.NumVars or
                status.get('constraints') != model.NumConstrs or
                status.get('solver_status') != 2 or status.get('SCED_status') != 2 or
                abs(saved_normalized_objective * scales.money_CNY -
                    status['objective_CNY']) > 1e-5):
            raise AssertionError('Built model or monetary objective scale differs from audited S3')
        progress.step(f'核对{len(rows)}类变量、二进制域和已导出目标的1万元尺度')
        path = RESULTS / 'normalized_variable_inventory.csv'
        write_csv(path, rows)
        path.write_bytes(path.read_bytes().replace(b'\r\n', b'\n'))
        input_files = ['calibrated_generator_candidates.json', 'task_samples.csv',
                       'centers.csv', 'DCO_offer_candidates.csv', 'wind_box.csv',
                       'network_buses.csv', 'network_branches.csv', 'network_ptdf.csv']
        code_files = ['scaling.py', 'joint_model.py', 'unit_commitment.py',
                      'task_queue.py', 'communication.py', 'attribution.py',
                      'robust_network.py', 'audit_normalized_variables.py']
        sources = [RESULTS / name for name in input_files]
        sources.extend([status_path, solution_path])
        sources += [Path(__file__).with_name(name) for name in code_files]
        write_json(RESULTS / 'normalized_variable_inventory_audit.json', dict(
            status='PASS', scenario='S3', reserve_demand_factor=3.5,
            variables=model.NumVars, constraints=model.NumConstrs,
            families=len(rows), power_scale_MW=scales.power_MW,
            task_scale_tasks=scales.tasks, objective_scale_CNY=scales.money_CNY,
            time_step_h=scales.dt_h,
            saved_normalized_objective=saved_normalized_objective,
            saved_physical_objective_CNY=status['objective_CNY'],
            scope='Variable-family and declared-scale inventory of the built SCUC; no optimization and not a coefficient-by-coefficient dimensional proof',
            inventory_sha256=sha256(path),
            source_sha256={str(src.relative_to(RESULTS.parents[2])): sha256(src)
                           for src in sources}))
        progress.step('保存逐类清单、模型规模和输入/源码哈希')


if __name__ == '__main__':
    main()
