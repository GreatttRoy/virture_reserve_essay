"""Bandwidth/arrival disjunction with retained SCED interval constraints."""
import math
from dataclasses import dataclass
import gurobipy as gp
from gurobipy import GRB


@dataclass(frozen=True)
class Link:
    source: str
    destination: str
    bandwidth_GB_h: float
    GB_per_task: float
    distance_km: float
    send_kWh_GB: float
    receive_kWh_GB: float


def add_communication(model, links, departures, scales, max_response_h=.5,
                      interval_margin_periods=1e-4):
    """Each batch selects at most one positive arrival offset.

    Strict ceil lower endpoints need a declared numerical margin. Values within
    margin of either interval endpoint are conservatively excluded. This
    protects physical arrival classification against LP feasibility tolerance,
    especially on narrow links. This is a numerical approximation, not
    claimed exact real-arithmetic ceil encoding. Audit every accepted solution.
    Zero-bandwidth paths have no variables and no division by bandwidth.
    All continuous variables are task amounts/task_scale. Energy timing here
    places sending at departure and reception at arrival, once each.
    """
    migration={};selected={};power={};records=[]
    for link in links:
        if min(link.bandwidth_GB_h,link.distance_km,link.send_kWh_GB,link.receive_kWh_GB)<0 or link.GB_per_task<=0:
            raise ValueError('Invalid communication parameter')
        if link.bandwidth_GB_h==0:continue
        prop=link.distance_km/(3600*2e5)
        qmax=link.bandwidth_GB_h*scales.dt_h/(link.GB_per_task*scales.tasks)
        # Total elapsed time / dt = factor * normalized task amount + delay.
        factor=link.GB_per_task*scales.tasks/(link.bandwidth_GB_h*scales.dt_h)
        delay=prop/scales.dt_h
        nmax=math.ceil(min(scales.dt_h+prop,max_response_h)/scales.dt_h)
        for h in departures:
            choices=[]
            for n in range(1,nmax+1):
                low=max(0.,(n-1+interval_margin_periods-delay)/factor)
                high=min(qmax,(n-delay-interval_margin_periods)/factor,
                         (max_response_h/scales.dt_h-delay)/factor)
                if high<=0 or low>high:continue
                key=(link.source,link.destination,h,h+n)
                if key in migration:raise ValueError('Duplicate link/departure')
                z=model.addVar(vtype=GRB.BINARY,name=f'arrive_choice_{link.source}_{link.destination}_{h}_{n}')
                q=model.addVar(lb=0,ub=high,name=f'migrated_tasks_{link.source}_{link.destination}_{h}_{n}')
                model.addConstr(q<=high*z)
                model.addConstr(q>=low*z)
                migration[key]=q;selected[key]=z;choices.append(z)
                for u,t,energy in [(link.source,h,link.send_kWh_GB),(link.destination,h+n,link.receive_kWh_GB)]:
                    power[u,t]=power.get((u,t),0)+q*scales.tasks*link.GB_per_task*energy/(1000*scales.dt_h*scales.power_MW)
                records.append(dict(key=key,offset=n,factor=factor,delay=delay,
                                    lower_normalized=low,upper_normalized=high))
            model.addConstr(gp.quicksum(choices)<=1,name=f'one_arrival_{link.source}_{link.destination}_{h}')
    return dict(migration=migration,selected=selected,power=power,records=records,
                interval_margin_periods=interval_margin_periods)


def audit_arrivals(communication, task_tolerance=1e-8, variable_value=None):
    """Reject numerically inconsistent positive migration before using results."""
    results=[]
    for record in communication['records']:
        key=record['key'];variable=communication['migration'][key]
        q=variable.X if variable_value is None else variable_value(variable)
        if q<=task_tolerance:continue
        elapsed=record['factor']*q+record['delay']
        # Tiny roundoff at an integer upper endpoint is rounded, not promoted.
        exact=math.ceil(elapsed-1e-10)
        if exact!=record['offset']:
            raise ValueError(f'Arrival mismatch {key}: selected {record["offset"]}, physical {exact}')
        results.append(dict(source=key[0],destination=key[1],departure=key[2],
                            arrival=key[3],elapsed_periods=elapsed,normalized_tasks=q))
    return results
