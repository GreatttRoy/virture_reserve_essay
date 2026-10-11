"""Small normalized counterexample to zero-migration spatial attribution.

This tests a mathematical implication, not a fitted IEEE14 result. The source
queue, nonnegative processing, common deadline and delivery constraints alone
admit pure temporal shifting. All quantities are scaled before optimization.
"""
import gurobipy as gp
from gurobipy import GRB
from .common import RESULTS, LOGS, config, write_csv, write_json


def main():
    cfg=config(); dt=.25; T=8; alpha=.0005; Q=100000.; PS=100.
    baseline_rate=40000.; batch=baseline_rate*dt*T; cap=80000.
    with gp.Env(params={"OutputFlag":0}) as env, gp.Model("zero_migration_boundary",env=env) as model:
        model.Params.TimeLimit=min(60,cfg["single_solve_seconds"])
        p=model.addVars(T,lb=0,ub=cap*dt/Q,name="processing_tasks_normalized")
        q=model.addVars(T,lb=0,ub=batch/Q,name="remaining_tasks_normalized")
        r=model.addVar(lb=0,ub=baseline_rate*alpha/PS,name="reserve_power_normalized")
        for t in range(T):
            model.addConstr(q[t]==(batch/Q if t==0 else q[t-1])-p[t],name=f"queue_{t}")
            if 1<=t<=4:
                model.addConstr(r <= (baseline_rate*alpha-alpha*p[t]*Q/dt)/PS,name=f"delivery_{t}")
        model.addConstr(q[T-1]==0,name="nominal_deadline")
        model.setObjective(-r);model.optimize()
        if model.Status!=GRB.OPTIMAL:raise RuntimeError("Counterexample solve failed")
        award=r.X*PS
        rows=[dict(t=t,hour=t*dt,baseline_rate_tasks_per_h=baseline_rate,
                   call_rate_tasks_per_h=p[t].X*Q/dt,remaining_tasks=q[t].X*Q,
                   migration_tasks=0,source_net_reduction_MW=alpha*(baseline_rate-p[t].X*Q/dt),
                   contracted_window=int(1<=t<=4),awarded_MW=award if 1<=t<=4 else 0.) for t in range(T)]
        write_csv(RESULTS/"zero_migration_counterexample.csv",rows)
        LOGS.mkdir(parents=True,exist_ok=True)
        model.write(str(LOGS/"zero_migration_counterexample.lp"))
        result=dict(status="MODEL_ATTRIBUTION_GAP" if award>1e-6 else "PASS",
                    migration_tasks=0,feasible_positive_reserve_MW=award,
                    source_deadline_loss_tasks=q[T-1].X*Q,
                    claim="Queue and delivery equations permit positive reserve by temporal shifting with zero migration.",
                    equations="(15)-(23),(27),(33)-(37),(84)-(85); network can be nonbinding",
                    scope="Necessary local implication check, not a complete IEEE14 scenario or market result",
                    required_resolution="Define how migrated tasks are allocated to delivered source reductions; preserve ordinary DR baseline.")
        write_json(RESULTS/"model_boundary_gate.json",result)
        print(result,flush=True)


if __name__=="__main__":main()
