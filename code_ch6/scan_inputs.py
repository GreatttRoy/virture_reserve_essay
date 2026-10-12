"""Controlled transformations that do not require a new task/DR offer valuation.

Load, deadline, risk and membership changes require additional preparation.
Migration-energy changes require a separately regenerated DCO offer file.
"""
from copy import deepcopy
from dataclasses import replace
import math


SUPPORTED = {'bandwidth_factor', 'destination_reserve_factor',
             'reserve_demand_factor', 'markup_factor', 'migration_energy_factor',
             'generator_outage', 'service_window_reserve_extra_MW'}


def transform_inputs(base, changes):
    unknown = set(changes) - SUPPORTED
    if unknown:
        raise ValueError(f'Case needs separate physical/offer preparation: {sorted(unknown)}')
    factors = {key: float(value) for key, value in changes.items() if key != 'generator_outage'}
    if any(not math.isfinite(v) or v < 0 for v in factors.values()):
        raise ValueError('Sensitivity factors must be finite and nonnegative')
    data = deepcopy(base)
    if 'generator_outage' in changes:
        name=changes['generator_outage']
        matches=[g for g in data['generators'] if g.name==name]
        if len(matches)!=1 or matches[0].region!=1 or not matches[0].consortium:
            raise ValueError('generator_outage must name one destination-area consortium generator')
        data['generators']=[g for g in data['generators'] if g.name!=name]
        data['go_offers']=[offer for offer in data['go_offers'] if offer['generator']!=name]
        data['generator_outage']=name
    if 'bandwidth_factor' in factors:
        f = factors['bandwidth_factor']
        data['links'] = [replace(link, bandwidth_GB_h=link.bandwidth_GB_h*f)
                         for link in data['links']]
    if 'migration_energy_factor' in factors:
        f = factors['migration_energy_factor']
        data['links'] = [replace(link, send_kWh_GB=link.send_kWh_GB*f,
                               receive_kWh_GB=link.receive_kWh_GB*f)
                         for link in data['links']]
    if 'destination_reserve_factor' in factors:
        f = factors['destination_reserve_factor']
        # Scale consortium generator offer availability only. Scaling every
        # generator's direct-up limit in the receiving area makes the area
        # reserve requirement infeasible before the consortium is tested.
        capacities = {g.name: g.pmax for g in data['generators']}
        for offer in data['go_offers']:
            offer['capacity_MW'] = min(capacities[offer['generator']], offer['capacity_MW']*f)
        # Direct reserve, energy capacity, ramping and common headroom remain unchanged.
    if 'reserve_demand_factor' in factors:
        f = factors['reserve_demand_factor']
        # Vary the source area's upward product only; wind box is held fixed.
        source_regions = {m['source_region'] for m in data['consortia'].values()}
        data['reserve_up_MW'] = {k: v*f if k[0] in source_regions else v
                                 for k, v in data['reserve_up_MW'].items()}
    if 'service_window_reserve_extra_MW' in factors:
        extra=factors['service_window_reserve_extra_MW']
        source_regions={m['source_region'] for m in data['consortia'].values()}
        windows={t for member_windows in data['delivery_windows'].values()
                 for window in member_windows for t in window}
        data['reserve_up_MW']={key: value+extra if key[0] in source_regions and key[1] in windows else value
                               for key,value in data['reserve_up_MW'].items()}
        data['service_window_reserve_extra_MW']=extra
    if 'markup_factor' in factors:
        data['markup'] = {m: value*factors['markup_factor'] for m, value in data['markup'].items()}
    return data
