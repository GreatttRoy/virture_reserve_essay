"""Assembly of normalized UC, tasks, communication, reserve and robust network.

Inputs are explicit experiment data. Offers must come from separately evaluated
feasible plans; this builder does not manufacture prices to obtain desired profit.
"""
import gurobipy as gp
from .unit_commitment import add_unit_commitment
from .communication import add_communication
from .task_queue import add_task_queues
from .attribution import add_attribution
from .robust_network import add_robust_network


def build_joint(model, data, scales):
    """Physical MW/task inputs are converted at module boundaries.

    DC offers list {consortium, source, destination, t, capacity_MW, price}.
    GO offers list {generator,t,capacity_MW,price}; each generator is assigned
    to at most one consortium. `delivery_windows[m]` contains contiguous service
    blocks, with constant reserve across each block. Current builder handles
    the virtual-reserve market; DR baseline must be optimized separately.
    """
    S=scales.power_MW;Q=scales.tasks;T=data['periods'];E=data['samples']
    gens=data['generators'];centers=data['centers'];cons=data['consortia']
    owner={}
    for m,members in cons.items():
        for u in members['source']+members['destination']:
            if u in owner:raise ValueError('A center belongs to multiple consortia')
            owner[u]=m
    for link in data['links']:
        if owner.get(link.source)!=owner.get(link.destination) or link.source not in cons[owner[link.source]]['source'] or link.destination not in cons[owner[link.source]]['destination']:
            raise ValueError('Unregistered migration link')
    uc,cost,_=add_unit_commitment(model,gens,T,scales)
    com=add_communication(model,data['links'],data['departures'],scales)
    task=add_task_queues(model,centers,T,E,
        {k:v/Q for k,v in data['batch_tasks'].items()},
        {k:scales.service(v) for k,v in data['capacity_tasks_h'].items()},
        com['migration'],scales,data['deadline'],migration_power=com['power'],
        confidence=data['confidence'],risk_limit=data['risk_limit_tasks']/Q)
    if any(rate>1e-8 for (u,t,e),rate in data['baseline_rate_tasks_h'].items() if t>data['deadline']):
        raise ValueError('Rebuild the same-workload baseline for the shorter deadline before solving')
    base_service={k:scales.service(v) for k,v in data['baseline_rate_tasks_h'].items()}
    base_power={k:scales.power_from_service(v,centers[k[0]]['alpha_MWh_per_task'])+centers[k[0]]['fixed_power_MW']/S for k,v in base_service.items()}
    # Non-member centers retain their sampled no-migration service, so they do
    # not contribute unpriced temporal flexibility in a membership ablation.
    for u in data.get('fixed_centers',()):
        if u not in centers:raise ValueError(f'Unknown fixed center: {u}')
        for t in range(T):
            for e in E:
                model.addConstr(task['service'][u,t,e]==base_service[u,t,e],
                                name=f'fixed_nonmember_service_{u}_{t}_{e}')
    delivery={u:sorted({t for block in data['delivery_windows'][m] for t in block}) for m,members in cons.items() for u in members['source']}
    alloc,_=add_attribution(model,com['migration'],delivery,E,com['migration'],base_service,
                           task['service'],arrival_period={b:b[3] for b in com['migration']})
    awards={};r={};paired_tiers={}
    for j,offer in enumerate(data['dc_offers']):
        m=offer['consortium'];u=offer['source'];v=offer['destination'];t=offer['t']
        if u not in cons[m]['source'] or v not in cons[m]['destination'] or t not in delivery[u]:raise ValueError('Invalid registered offer')
        d=model.addVar(lb=0,ub=offer['capacity_MW']/S,name=f'dco_award_{j}')
        awards[j]=d
        cost+=scales.power_cost(d,offer['price']+data['markup'][m])
    path_keys={(o['consortium'],o['source'],o['destination'],o['t']) for o in data['dc_offers']}
    for m,u,v,t in path_keys:
        total=gp.quicksum(awards[j] for j,o in enumerate(data['dc_offers']) if (o['consortium'],o['source'],o['destination'],o['t'])==(m,u,v,t))
        for e in E:
            assigned=gp.quicksum(x for b,x in alloc.items() if b[0]==u and b[1]==v and b[-2:]==(t,e))
            model.addConstr(total<=scales.power_from_service(assigned,centers[u]['alpha_MWh_per_task']))
    for m,members in cons.items():
        for t in range(T):
            r[m,t]=gp.quicksum(awards[j] for j,o in enumerate(data['dc_offers']) if o['consortium']==m and o['t']==t)
            for e in E:
                reductions=[base_power[u,t,e]-task['power'][u,t,e] for u in members['source']]
                if any(t in delivery[u] for u in members['source']):
                    for reduction in reductions:model.addConstr(reduction>=0)
                    model.addConstr(r[m,t]<=gp.quicksum(reductions))
                increment=gp.quicksum(task['power'][u,t,e]-base_power[u,t,e] for u in members['destination'])
                model.addConstr(increment<=gp.quicksum(uc['paired'][g.name,t] for g in gens if g.consortium==m))
        for block in data['delivery_windows'][m]:
            for t in block[1:]:model.addConstr(r[m,t]==r[m,block[0]])
    for j,o in enumerate(data['go_offers']):
        z=model.addVar(lb=0,ub=o['capacity_MW']/S,name=f'go_award_{j}')
        paired_tiers[j]=z;cost+=scales.power_cost(z,o['price'])
    for g in gens:
        for t in range(T):
            model.addConstr(uc['paired'][g.name,t]==gp.quicksum(paired_tiers[j] for j,o in enumerate(data['go_offers']) if o['generator']==g.name and o['t']==t))
    reserve_rows={}
    for a in set(data['regions'].values()):
        for t in range(T):
            supply=gp.quicksum(uc['up'][g.name,t] for g in gens if g.region==a)+gp.quicksum(r[m,t] for m,v in cons.items() if v['source_region']==a)
            reserve_rows[a,t,'up']=model.addConstr(supply>=data['reserve_up_MW'][a,t]/S,name=f'reserve_up_{a}_{t}')
            reserve_rows[a,t,'down']=model.addConstr(gp.quicksum(uc['down'][g.name,t] for g in gens if g.region==a)>=data['reserve_down_MW'][a,t]/S,name=f'reserve_down_{a}_{t}')
    buses=list(data['regions']);forecast={k:v/S for k,v in data['forecast_MW'].items()}
    loads={}
    for n in buses:
        for t in range(T):
            for e in E:
                for state in ['0','c']:
                    dp=base_power if state=='0' else task['power']
                    loads[n,t,e,state]=data['other_load_MW'][n,t]/S+gp.quicksum(dp[u,t,e] for u in centers if centers[u]['bus']==n)
    for t in range(T):
        injection={n:gp.quicksum(uc['power'][g.name,t] for g in gens if g.bus==n)+forecast.get((n,t),0)-loads[n,t,0,'0'] for n in buses}
        model.addConstr(gp.quicksum(injection.values())==0)
        for l,(lo,hi) in data['line_limits_MW'].items():
            flow=gp.quicksum(data['ptdf'][l,n]*injection[n] for n in buses)
            model.addConstr(flow>=lo/S);model.addConstr(flow<=hi/S)
    net=add_robust_network(model,gens,uc,T,E,['0','c'],buses,data['regions'],data['ptdf'],
        {l:(lo/S,hi/S) for l,(lo,hi) in data['line_limits_MW'].items()},forecast,
        {k:(lo/S,hi/S) for k,(lo,hi) in data['wind_errors_MW'].items()},loads,scales)
    model.setObjective(cost)
    return dict(uc=uc,communication=com,tasks=task,network=net,awards=awards,
                reserve=r,reserve_rows=reserve_rows,paired_tiers=paired_tiers,
                baseline_power=base_power,attribution=alloc)
