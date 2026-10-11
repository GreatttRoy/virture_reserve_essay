"""Single-release task queues in normalized task amounts (not task/h).

Migration input is disaggregated by physical arrival slot. A communication
formulation must link each candidate amount to its valid bandwidth/latency
interval; this module does not silently assume instantaneous arrivals.
"""
import gurobipy as gp
from gurobipy import GRB


def add_task_queues(model, centers, periods, samples, batches, capacities,
                    migration, scales, deadline,
                    migration_power=None, confidence=.9, risk_limit=None,
                    history=None, prefix='tasks'):
    """batches[u,e], capacities[u,t], migration[u,v,h,a] in tasks/task_scale.

    centers[u] has alpha_MWh_per_task and fixed_power_MW. `batches` is released
    entirely at t0=0. Nominal sample 0 must finish; samples 1..L are equal-weight.
    Migration amounts are common across samples and drawn only from N queues.
    migration_power[u,t] is MW/power_scale and covers actual energy timing.
    """
    centers=dict(centers);samples=list(samples)
    if 0 not in samples or not 0<confidence<1:raise ValueError('Nominal sample and valid CVaR confidence required')
    if deadline<0 or deadline>=periods:raise ValueError('Deadline outside horizon')
    T=range(deadline+1);keys=[(u,t,e) for u in centers for t in T for e in samples]
    for u,v,h,a in migration:
        if u not in centers or v not in centers or not 0<=h<=deadline or a<=h:
            raise ValueError('Invalid migration path/departure/arrival')
    v={k:model.addVars(keys,lb=0,name=f'{prefix}_{k}') for k in ['pN','pM','rN','rM']}
    service={};power={};loss={};inflight={};rows={}
    for u in centers:
        for e in samples:
            for t in T:
                key=(u,t,e)
                outgoing=gp.quicksum(y for (src,dest,h,a),y in migration.items() if src==u and h==t)
                arriving=gp.quicksum(y for (src,dest,h,a),y in migration.items() if dest==u and a==t)
                qN=batches[u,e] if t==0 else v['rN'][u,t-1,e]
                qM=arriving+(0 if t==0 else v['rM'][u,t-1,e])
                rows[('N',*key)]=model.addConstr(v['rN'][key]==qN-v['pN'][key]-outgoing)
                rows[('M',*key)]=model.addConstr(v['rM'][key]==qM-v['pM'][key])
                service[key]=v['pN'][key]+v['pM'][key]
                model.addConstr(service[key]<=capacities[u,t])
                inflight[key]=gp.quicksum(y for (src,dest,h,a),y in migration.items() if src==u and h<=t<a)
                power[key]=scales.power_from_service(service[key],centers[u]['alpha_MWh_per_task'])+centers[u]['fixed_power_MW']/scales.power_MW
                if migration_power is not None:power[key]+=migration_power.get((u,t),0)
            loss[u,e]=v['rN'][u,deadline,e]+v['rM'][u,deadline,e]+inflight[u,deadline,e]
            if e==0:model.addConstr(loss[u,e]==0,name=f'{prefix}_nominal_deadline_{u}')
    if history is not None:
        for t in T:
            first={}
            for e in samples:
                h=history[e,t]
                if h in first:
                    for u in centers:
                        for kind in ['pN','pM']:
                            model.addConstr(v[kind][u,t,e]==v[kind][u,t,first[h]])
                else:first[h]=e
    # Explicit aggregate conservation rows aid IIS interpretation and provenance.
    for e in samples:
        for t in T:
            rows['conservation',t,e]=model.addConstr(
                sum(batches[u,e] for u in centers)==gp.quicksum(service[u,h,e] for u in centers for h in range(t+1))
                +gp.quicksum(v['rN'][u,t,e]+v['rM'][u,t,e]+inflight[u,t,e] for u in centers))
    empirical=[e for e in samples if e!=0]
    if not empirical:raise ValueError('At least one empirical risk sample required')
    eta=model.addVar(lb=0,name=f'{prefix}_eta')
    excess=model.addVars(empirical,lb=0,name=f'{prefix}_excess')
    for e in empirical:model.addConstr(excess[e]>=gp.quicksum(loss[u,e] for u in centers)-eta)
    cvar=eta+excess.sum()/((1-confidence)*len(empirical))
    if risk_limit is not None:model.addConstr(cvar<=risk_limit,name=f'{prefix}_risk_limit')
    # Expired single-batch work is not silently completed after its deadline.
    # Keep the electricity horizon intact: only fixed facility power remains.
    for u in centers:
        for t in range(deadline+1,periods):
            for e in samples:
                key=(u,t,e)
                service[key]=0.
                power[key]=centers[u]['fixed_power_MW']/scales.power_MW
                if migration_power is not None:power[key]+=migration_power.get((u,t),0)
                for kind in ['pN','pM','rN','rM']:v[kind][key]=0.
                inflight[key]=0.
    return dict(**v,service=service,power=power,loss=loss,inflight=inflight,
                cvar=cvar,eta=eta,excess=excess,constraints=rows)
