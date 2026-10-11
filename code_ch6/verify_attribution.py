"""Normalized LP boundary checks for the approved migration attribution rule.

These isolate attribution algebra; full network/queue validation is separate.
"""
import gurobipy as gp
from gurobipy import GRB
from .common import RESULTS, Progress, write_csv, write_json
from .attribution import add_attribution


def main():
    dt, alpha, task_scale, power_scale = .25, .0005, 100000., 100.
    cases = [('zero_migration', 0., 40000., 0.),
             ('zero_bandwidth', 40000., 0., 0.),
             ('one_batch_four_periods', 10000., 40000., 5.),
             ('fourfold_batch', 40000., 160000., 20.)]
    rows = []
    progress = Progress(len(cases), '归属约束边界核验')
    for name, tasks, bandwidth_tasks_h, expected in cases:
        with gp.Env(params={'OutputFlag': 0}) as env, gp.Model(name, env=env) as model:
            model.Params.TimeLimit = 30
            y = model.addVar(ub=min(tasks, bandwidth_tasks_h * dt) / task_scale)
            r = model.addVar(lb=0, ub=20 / power_scale)
            called = model.addVars(4, lb=0)
            baseline = 40000 * dt / task_scale
            batch = ('u', 'v', 0)
            x, _ = add_attribution(
                model, [batch], {'u': list(range(4))}, [0], {batch:y},
                {('u',t,0):baseline for t in range(4)},
                {('u',t,0):called[t] for t in range(4)},
                arrival_period={batch:0})
            for t in range(4):
                model.addConstr(r <= alpha * task_scale / (dt * power_scale) * (baseline-called[t]),
                                name=f'attributed_delivery_{t}')
            model.setObjective(-r)
            model.optimize()
            assert model.Status == GRB.OPTIMAL
            result = r.X * power_scale
            assert abs(result - expected) < 1e-7, (name, result, expected)
            rows.append(dict(case=name, migrated_task_limit=tasks,
                             bandwidth_tasks_per_h=bandwidth_tasks_h,
                             continuous_delivery_periods=4,
                             reserve_MW=result, expected_MW=expected,
                             attributed_tasks=sum(v.X for v in x.values()) * task_scale,
                             status='PASS'))
        progress.step(name)
    write_csv(RESULTS / 'attribution_boundary_checks.csv', rows)
    write_json(RESULTS / 'attribution_validation.json', dict(
        status='LOCAL_ATTRIBUTION_PASS', cases=len(rows),
        scope='Attribution algebra only; full SCUC/SCED integration not yet verified',
        approved_by_user=True, untransferred_temporal_reserve_prohibited=True))


if __name__ == '__main__':
    main()
