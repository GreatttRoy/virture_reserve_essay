"""Shared physical inputs for the two bandwidth-only consortium scenarios."""
import json,itertools
import pandas as pd
from .common import RESULTS
from .communication import Link
from .unit_commitment import Generator


def consortium_inputs(bandwidth_factor=1., offer_path=None, task_samples_path=None, deadline=95):
    cs=pd.read_csv(RESULTS/'centers.csv');sp=pd.read_csv(task_samples_path or RESULTS/'task_samples.csv')
    bus=pd.read_csv(RESULTS/'network_buses.csv');br=pd.read_csv(RESULTS/'network_branches.csv')
    wind=pd.read_csv(RESULTS/'wind_box.csv');offers=pd.read_csv(offer_path or RESULTS/'DCO_offer_candidates.csv')
    expected=set(cs.consortium)
    if set(offers.consortium)!=expected:raise ValueError('Offer generation is incomplete')
    gens=[Generator(**{**g,'energy_segments':tuple(tuple(x) for x in g['energy_segments'])}) for g in json.loads((RESULTS/'calibrated_generator_candidates.json').read_text())]
    cons={};links=[]
    for name,group in cs.groupby('consortium'):
        source=group[group.role=='source'].center.tolist();dest=group[group.role=='destination'].center.tolist()
        cons[name]=dict(source=source,destination=dest,source_region=3)
        links.extend(Link(u,v,80000.*bandwidth_factor,1.,1000.,.00125,.00125) for u,v in itertools.product(source,dest))
    return dict(periods=96,samples=sorted(sp['sample'].unique()),generators=gens,
        centers={r.center:dict(bus=int(r.bus),alpha_MWh_per_task=r.alpha_MWh_per_task,fixed_power_MW=r.fixed_power_MW) for _,r in cs.iterrows()},
        consortia=cons,links=links,departures=[38,39],
        batch_tasks={(r.center,int(r['sample'])):r.batch_tasks for _,r in sp[sp.t==0].iterrows()},
        capacity_tasks_h={(r.center,t):r.max_rate_tasks_per_h for _,r in cs.iterrows() for t in range(96)},
        baseline_rate_tasks_h={(r.center,int(r.t),int(r['sample'])):r.baseline_rate_tasks_per_h for _,r in sp.iterrows()},
        deadline=deadline,confidence=.9,risk_limit_tasks=0.,delivery_windows={m:[list(range(40,44)),list(range(44,48))] for m in cons},
        dc_offers=offers[['consortium','source','destination','t','capacity_MW','price']].to_dict('records'),
        go_offers=[dict(generator=g.name,t=t,capacity_MW=.5*g.pmax,price=g.reserve_up_price) for g in gens if g.consortium for t in range(96)],
        markup={m:10. for m in cons},regions={int(r.bus):int(r.region) for _,r in bus.iterrows()},
        ptdf={(int(r.line),int(r.bus)):r.ptdf for _,r in pd.read_csv(RESULTS/'network_ptdf.csv').iterrows()},
        line_limits_MW={int(r.line):(-30.,30.) if r.is_region3_cut else (-150.,150.) for _,r in br.iterrows()},
        forecast_MW={(int(r.bus),int(r.t)):r.forecast_MW for _,r in wind.iterrows()},
        wind_errors_MW={(int(r.bus),int(r.t)):(r.error_lower_MW,r.error_upper_MW) for _,r in wind.iterrows()},
        other_load_MW={(int(r.bus),t):r.original_other_load_MW for _,r in bus.iterrows() for t in range(96)},
        reserve_up_MW={(a,t):(35. if a==3 else 5.) for a in [1,2,3] for t in range(96)},
        reserve_down_MW={(a,t):5. for a in [1,2,3] for t in range(96)})
