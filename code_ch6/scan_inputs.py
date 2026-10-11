"""Controlled transformations that do not require a new task/DR offer valuation.

Load, deadline, migration cost, risk and membership changes require additional
preparation and are deliberately rejected rather than silently reusing bids.
"""
from copy import deepcopy
from dataclasses import replace
import math


SUPPORTED = {'bandwidth_factor', 'destination_reserve_factor',
             'reserve_demand_factor', 'markup_factor'}


def transform_inputs(base, changes):
    unknown = set(changes) - SUPPORTED
    if unknown:
        raise ValueError(f'Case needs separate physical/offer preparation: {sorted(unknown)}')
    factors = {key: float(value) for key, value in changes.items()}
    if any(not math.isfinite(v) or v < 0 for v in factors.values()):
        raise ValueError('Sensitivity factors must be finite and nonnegative')
    data = deepcopy(base)
    if 'bandwidth_factor' in factors:
        f = factors['bandwidth_factor']
        data['links'] = [replace(link, bandwidth_GB_h=link.bandwidth_GB_h*f)
                         for link in data['links']]
    if 'destination_reserve_factor' in factors:
        f = factors['destination_reserve_factor']
        destination_regions = {data['regions'][data['centers'][u]['bus']]
                               for m in data['consortia'].values() for u in m['destination']}
        data['generators'] = [replace(g, reserve_up_MW=min(g.pmax, g.reserve_up_MW*f))
                              if g.region in destination_regions else g
                              for g in data['generators']]
        capacities = {g.name: g.pmax for g in data['generators']}
        for offer in data['go_offers']:
            offer['capacity_MW'] = min(capacities[offer['generator']], offer['capacity_MW']*f)
        # Physical energy capacity, ramping and common headroom remain unchanged.
        # This is reserve-offer availability, not a physical generator outage.
    if 'reserve_demand_factor' in factors:
        f = factors['reserve_demand_factor']
        # Vary the source area's upward product only; wind box is held fixed.
        source_regions = {m['source_region'] for m in data['consortia'].values()}
        data['reserve_up_MW'] = {k: v*f if k[0] in source_regions else v
                                 for k, v in data['reserve_up_MW'].items()}
    if 'markup_factor' in factors:
        data['markup'] = {m: value*factors['markup_factor'] for m, value in data['markup'].items()}
    return data
