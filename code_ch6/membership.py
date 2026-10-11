"""Remove virtual-reserve membership while preserving ordinary system resources."""
from copy import deepcopy
from dataclasses import replace


def select_active_consortia(base, active, inactive_center_policy='baseline'):
    if not isinstance(active,list) or any(not isinstance(x,str) for x in active):
        raise ValueError('active_consortia must be a list of consortium names')
    if len(active)!=len(set(active)):
        raise ValueError('Duplicate active consortium')
    known=set(base['consortia'])
    if not set(active)<=known:
        raise ValueError(f'Unknown consortium: {sorted(set(active)-known)}')
    if inactive_center_policy not in {'baseline','flexible'}:
        raise ValueError('inactive_center_policy must be baseline or flexible')
    selected=set(active)
    data=deepcopy(base)
    inactive=known-selected
    fixed_centers=({u for m in inactive for u in base['consortia'][m]['source']+base['consortia'][m]['destination']}
                   if inactive_center_policy=='baseline' else set())
    data['consortia']={m:v for m,v in data['consortia'].items() if m in selected}
    data['links']=[x for x in data['links'] if any(x.source in v['source'] and x.destination in v['destination']
                                                   for v in data['consortia'].values())]
    data['dc_offers']=[x for x in data['dc_offers'] if x['consortium'] in selected]
    data['generators']=[replace(g,consortium='' if g.consortium in inactive else g.consortium)
                        for g in data['generators']]
    active_go={g.name for g in data['generators'] if g.consortium in selected}
    data['go_offers']=[x for x in data['go_offers'] if x['generator'] in active_go]
    data['delivery_windows']={m:v for m,v in data['delivery_windows'].items() if m in selected}
    data['markup']={m:v for m,v in data['markup'].items() if m in selected}
    data['fixed_centers']=fixed_centers
    data['inactive_center_policy']=inactive_center_policy
    data['active_consortia']=sorted(selected)
    if set(data['centers'])!=set(base['centers']) or len(data['generators'])!=len(base['generators']):
        raise AssertionError('Membership change must retain all centers and generators')
    if any(x['consortium'] not in selected for x in data['dc_offers']):
        raise AssertionError('Inactive DCO offer remains')
    return data
