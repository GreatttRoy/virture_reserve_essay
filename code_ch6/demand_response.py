"""No-migration DR outside option, manuscript (41)-(43)."""
import gurobipy as gp
from gurobipy import GRB
from .task_queue import add_task_queues


def build_dr(model, data, scales, prefix='DR', set_objective=True):
    """One member resource pool, nominal settlement and shared direction choices.

    The paper's deterministic revenue (41) is evaluated on sample 0. Empirical
    sample deliveries/incomes are retained separately, NOT asserted equal or
    substituted into the nominal objective. Sample queues and risk limit remain.
    Prices are explicit input; this function cannot reduce them to favor VR.
    """
    T=data['periods'];E=data['samples'];C=data['centers'];S=scales.power_MW
    tasks=add_task_queues(model,C,T,E,
        {k:v/scales.tasks for k,v in data['batch_tasks'].items()},
        {k:scales.service(v) for k,v in data['capacity_tasks_h'].items()},
        {},scales,data['deadline'],confidence=data['confidence'],
        risk_limit=data['risk_limit_tasks']/scales.tasks,prefix=f'{prefix}_tasks')
    if any(rate>1e-8 for (u,t,e),rate in data['baseline_rate_tasks_h'].items() if t>data['deadline']):
        raise ValueError('DR baseline must use the same deadline and workload')
    direction=model.addVars(T,vtype=GRB.BINARY,name=f'{prefix}_direction_down')
    keys=[(u,t,e) for u in C for t in range(T) for e in E]
    down=model.addVars(keys,lb=0,name=f'{prefix}_down_normalized')
    up=model.addVars(keys,lb=0,name=f'{prefix}_up_normalized')
    revenue={e:gp.LinExpr() for e in E}
    for t in range(T):
        for e in E:
            model.addConstr(gp.quicksum(down[u,t,e] for u in C)<=data['down_cap_MW'][t]/S*direction[t])
            model.addConstr(gp.quicksum(up[u,t,e] for u in C)<=data['up_cap_MW'][t]/S*(1-direction[t]))
            for u in C:
                base=scales.power_from_service(scales.service(data['baseline_rate_tasks_h'][u,t,e]),C[u]['alpha_MWh_per_task'])+C[u]['fixed_power_MW']/S
                model.addConstr(down[u,t,e]-up[u,t,e]==base-tasks['power'][u,t,e])
                revenue[e]+=scales.power_cost(down[u,t,e],data['down_price'][u,t])+scales.power_cost(up[u,t,e],data['up_price'][u,t])
    if set_objective:
        model.setObjective(-revenue[0])
    return dict(tasks=tasks,direction=direction,down=down,up=up,revenue=revenue)
