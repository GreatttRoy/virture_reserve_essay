"""Manuscript (61)-(78) with normalized continuous variables and PWL cost."""
from dataclasses import dataclass
import math
import gurobipy as gp
from gurobipy import GRB


@dataclass(frozen=True)
class Generator:
    name: str
    bus: int
    region: int
    pmin: float
    pmax: float
    ramp_up_MW_h: float
    ramp_down_MW_h: float
    min_up_h: float
    min_down_h: float
    initial_on: int
    initial_power_MW: float
    initial_duration_h: float
    startup_CNY: float
    # Incremental width MW and nondecreasing marginal cost CNY/MWh.
    energy_segments: tuple
    no_load_CNY_h: float = 0.
    reserve_up_MW: float = 0.
    reserve_down_MW: float = 0.
    reserve_up_price: float = 0.
    reserve_down_price: float = 0.
    consortium: str = ''

    def validate(self):
        if not 0 <= self.pmin <= self.pmax or self.initial_on not in (0,1):
            raise ValueError(f'Invalid generator capacities/state: {self.name}')
        if not self.pmin*self.initial_on <= self.initial_power_MW <= self.pmax*self.initial_on:
            raise ValueError(f'Invalid initial power: {self.name}')
        if any(x<0 for x in [self.ramp_up_MW_h,self.ramp_down_MW_h,self.min_up_h,
                             self.min_down_h,self.initial_duration_h,self.reserve_up_MW,
                             self.reserve_down_MW,self.startup_CNY]):
            raise ValueError(f'Negative physical parameter: {self.name}')
        widths, prices = zip(*self.energy_segments)
        if any(w<=0 for w in widths) or abs(sum(widths)-self.pmax)>1e-7:
            raise ValueError('Energy segment widths must partition [0,Pmax]')
        if any(a>b for a,b in zip(prices,prices[1:])):
            raise ValueError('Energy cost must be convex')


def add_unit_commitment(model, generators, periods, scales, response_h=.5):
    """Returns vars, normalized objective, constraints; caller adds network/coupling.

    Paired reserve has no fee here: its GO tiers are charged once in consortium
    procurement. Horizon ends impose only within-horizon minimum-up/down rows,
    as in the manuscript; terminal obligations must be recorded by the caller.
    """
    gens=list(generators); T=range(periods); S=scales.power_MW; dt=scales.dt_h
    for g in gens:g.validate()
    if len({g.name for g in gens})!=len(gens):raise ValueError('Duplicate generator')
    keys=[(g.name,t) for g in gens for t in T]
    v={k:model.addVars(keys,vtype=GRB.BINARY,name=k) for k in ['on','start','stop']}
    v.update({k:model.addVars(keys,lb=0,name=k) for k in ['power','up','down','paired']})
    constraints={};cost=gp.LinExpr();segments={}
    def add(g,t,label,expr):
        constraints[g,t,label]=model.addConstr(expr,name=f'uc_{label}_{g}_{t}')
    for g in gens:
        up=max(1,math.ceil(g.min_up_h/dt));down=max(1,math.ceil(g.min_down_h/dt))
        residual=max(0,math.ceil(((g.min_up_h if g.initial_on else g.min_down_h)-g.initial_duration_h)/dt))
        for t in T:
            k=(g.name,t); on=v['on'][k];start=v['start'][k];stop=v['stop'][k]
            p=v['power'][k];rp=v['up'][k];rm=v['down'][k];pair=v['paired'][k]
            prev_on=g.initial_on if t==0 else v['on'][g.name,t-1]
            prev_p=g.initial_power_MW/S if t==0 else v['power'][g.name,t-1]
            add(g.name,t,'min',p>=g.pmin/S*on)
            add(g.name,t,'headroom',p+rp+pair<=g.pmax/S*on)
            add(g.name,t,'footroom',p-rm>=g.pmin/S*on)
            rp.UB=g.reserve_up_MW/S;rm.UB=g.reserve_down_MW/S
            if not g.consortium:pair.UB=0
            add(g.name,t,'response_up',rp+pair<=g.ramp_up_MW_h*response_h/S)
            add(g.name,t,'response_down',rm<=g.ramp_down_MW_h*response_h/S)
            add(g.name,t,'state',on-prev_on==start-stop)
            add(g.name,t,'exclusive',start+stop<=1)
            add(g.name,t,'ramp_up',p-prev_p<=prev_on*g.ramp_up_MW_h*dt/S+(on-prev_on)*g.pmin/S+(1-on)*g.pmax/S)
            add(g.name,t,'ramp_down',prev_p-p<=on*g.ramp_down_MW_h*dt/S-(on-prev_on)*g.pmin/S+(1-prev_on)*g.pmax/S)
            add(g.name,t,'min_up',gp.quicksum(v['start'][g.name,h] for h in range(max(0,t-up+1),t+1))<=on)
            add(g.name,t,'min_down',gp.quicksum(v['stop'][g.name,h] for h in range(max(0,t-down+1),t+1))<=1-on)
            if t<residual:add(g.name,t,'initial_obligation',on==g.initial_on)
            blocks=[]
            for j,(width,price) in enumerate(g.energy_segments):
                z=model.addVar(lb=0,ub=width/S,name=f'energy_segment_{g.name}_{t}_{j}')
                segments[g.name,t,j]=z;blocks.append(z)
                cost+=scales.power_cost(z,price)
            add(g.name,t,'energy_segments',p==gp.quicksum(blocks))
            cost+=(g.startup_CNY*start+g.no_load_CNY_h*dt*on)/scales.money_CNY
            cost+=scales.power_cost(rp,g.reserve_up_price)+scales.power_cost(rm,g.reserve_down_price)
    v['energy_segments']=segments
    return v,cost,constraints
