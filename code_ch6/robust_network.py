"""Normalized affine reserve deployment and exact box-robust DC network."""
import gurobipy as gp
import math
from gurobipy import GRB


def box_support(model, coefficients, bounds, prefix):
    """Epigraph of max sum a[k]*w[k]. Bounds and products are normalized.

    Auxiliary variables are signed: an interval can lie on one side of zero.
    Each w coordinate is independent; coefficients may be affine decisions.
    """
    terms=[]
    for k,a in coefficients.items():
        lo,hi=bounds[k]
        if lo>hi:raise ValueError('Reversed uncertainty interval')
        z=model.addVar(lb=-GRB.INFINITY,name=f'{prefix}_{k}')
        model.addConstr(z>=a*lo,name=f'{prefix}_{k}_lo')
        model.addConstr(z>=a*hi,name=f'{prefix}_{k}_hi')
        terms.append(z)
    return gp.quicksum(terms)


def add_robust_network(model, generators, uc, periods, samples, states,
                       buses, regions, ptdf, line_limits, forecast, errors,
                       loads, scales, history=None):
    """All powers/limits/loads/errors in this API are MW / scales.power_MW.

    ptdf[(line,bus)], forecast[(bus,t)], errors[(windbus,t)]=(lo,hi),
    loads[(bus,t,sample,state)] include other load and all DC power.
    `history[(sample,t)]` identifies identical observed task histories; default
    assumes distinct samples observed at t0, appropriate only for the single
    initial-batch experiment. Both states share the same mu and UC decisions.
    """
    gens=list(generators);samples=list(samples);states=list(states);buses=list(buses)
    T=range(periods);S=scales.power_MW;dt=scales.dt_h
    if set(states)-{'0','c'}:raise ValueError('States must be 0 or c')
    if any(not math.isfinite(lo) or not math.isfinite(hi) or lo>=hi for lo,hi in line_limits.values()):raise ValueError('Finite nonzero line limits required')
    wind_buses=sorted({n for n,t in errors})
    mu=model.addVars([(g.name,t) for g in gens for t in T],lb=0,ub=1,name='wind_participation')
    regional_bounds={}
    for a in set(regions.values()):
        local=[g for g in gens if g.region==a]
        if not local:raise ValueError(f'No regional balancing generator in region {a}')
        for t in T:
            model.addConstr(gp.quicksum(mu[g.name,t] for g in local)==1,name=f'mu_sum_{a}_{t}')
            regional_bounds[a,t]=tuple(sum(errors.get((n,t),(0,0))[j] for n in wind_buses if regions[n]==a) for j in (0,1))
    for g in gens:
        for t in T:model.addConstr(mu[g.name,t]<=uc['on'][g.name,t])
    delta={};shared={}
    for g in gens:
        for t in T:
            for e in samples:
                hist=e if history is None else history[e,t]
                for state in states:
                    key=(g.name,t,hist,state)
                    if key not in shared:shared[key]=model.addVar(lb=-GRB.INFINITY,name=f'delta_{g.name}_{t}_{hist}_{state}')
                    delta[g.name,t,e,state]=shared[key]
    # The uncertainty flow coefficients depend only on line/time and shared mu;
    # support functions can therefore be reused across all samples and states.
    support={}
    for l in line_limits:
        for t in T:
            coefs={n:ptdf[l,n]-gp.quicksum(ptdf[l,g.bus]*mu[g.name,t] for g in gens if g.region==regions[n]) for n in wind_buses}
            bounds={n:errors.get((n,t),(0,0)) for n in wind_buses}
            support[l,t,'upper']=box_support(model,coefs,bounds,f'flow_hi_{l}_{t}')
            support[l,t,'lower']=box_support(model,{n:-a for n,a in coefs.items()},bounds,f'flow_lo_{l}_{t}')
    constraints={}
    for e in samples:
        for state in states:
            for t in T:
                actual={}
                for g in gens:
                    k=(g.name,t);on=uc['on'][k];part=mu[k]
                    lo,hi=regional_bounds[g.region,t]
                    d=delta[g.name,t,e,state];base=uc['power'][k]+d
                    actual[g.name]=base
                    incmax=d-part*lo;incmin=d-part*hi
                    model.addConstr(incmax<=uc['up'][k]+(uc['paired'][k] if state=='c' else 0))
                    model.addConstr(incmin>=-uc['down'][k])
                    pmax=base-part*lo;pmin=base-part*hi
                    model.addConstr(pmax<=on*g.pmax/S)
                    model.addConstr(pmin>=on*g.pmin/S)
                    if t==0:
                        prevmax=prevmin=g.initial_power_MW/S;prevon=g.initial_on
                    else:
                        plo,phi=regional_bounds[g.region,t-1]
                        prevbase=uc['power'][g.name,t-1]+delta[g.name,t-1,e,state]
                        prevmax=prevbase-mu[g.name,t-1]*plo
                        prevmin=prevbase-mu[g.name,t-1]*phi
                        prevon=uc['on'][g.name,t-1]
                    model.addConstr(pmax-prevmin<=prevon*g.ramp_up_MW_h*dt/S+(on-prevon)*g.pmin/S+(1-on)*g.pmax/S)
                    model.addConstr(prevmax-pmin<=on*g.ramp_down_MW_h*dt/S-(on-prevon)*g.pmin/S+(1-prevon)*g.pmax/S)
                injection={n:gp.quicksum(actual[g.name] for g in gens if g.bus==n)+forecast.get((n,t),0)-loads[n,t,e,state] for n in buses}
                constraints['balance',t,e,state]=model.addConstr(gp.quicksum(injection.values())==0,name=f'robust_balance_{t}_{e}_{state}')
                for l,(lower,upper) in line_limits.items():
                    f=gp.quicksum(ptdf[l,n]*injection[n] for n in buses)
                    constraints['line_hi',l,t,e,state]=model.addConstr(f+support[l,t,'upper']<=upper,name=f'line_hi_{l}_{t}_{e}_{state}')
                    constraints['line_lo',l,t,e,state]=model.addConstr(-f+support[l,t,'lower']<=-lower,name=f'line_lo_{l}_{t}_{e}_{state}')
    return dict(mu=mu,delta=delta,support=support,constraints=constraints)
