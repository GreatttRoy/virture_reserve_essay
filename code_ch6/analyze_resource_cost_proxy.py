"""Decompose audited high-demand SCED objectives and a limited operating-cost proxy.

Fuel and startup are modeled physical operating-cost proxies. Reserve and DCO
quotes are procurement terms. Migration electricity is already in data-center
load and therefore in generation fuel cost; its separate electricity charge is
reported for member accounting only, never added to system resource cost here.
"""
import json

import pandas as pd

from .common import RESULTS, Progress, exported_csv_matches, sha256, write_csv


TAGS=('members_none_d3p5','members_C1_d3p5','members_C2_d3p5',
      'members_C3_d3p5','members_C1C2_d3p5','members_C1C3_d3p5',
      'members_C2C3_d3p5','members_all_d3p5')
DT=.25


def segment_cost(power,segments):
    rest=float(power);cost=0.
    for width,price in segments:
        block=min(rest,float(width));cost+=block*float(price)*DT;rest-=block
    if abs(rest)>1e-6:
        raise RuntimeError(f'Power {power} exceeds convex segment widths')
    return cost


def main():
    source=RESULTS/'calibrated_generator_candidates.json'
    generators={g['name']:g for g in json.loads(source.read_text(encoding='utf-8'))}
    centers_path=RESULTS/'centers.csv'
    centers=pd.read_csv(centers_path)
    source_region={name:int(group.region.iloc[0]) for name,group in
                   centers[centers.role=='source'].groupby('consortium')}
    if any(group.region.nunique()!=1 for _,group in centers[centers.role=='source'].groupby('consortium')):
        raise RuntimeError('Consortium sources span multiple pricing regions')
    if any(g['pmin']<=0 for g in generators.values()):
        raise RuntimeError('Positive Pmin is required to reconstruct commitment from dispatch')
    progress=Progress(len(TAGS)+1,'高需求采购费用与资源代理核算')
    rows=[];sources=[source,centers_path]
    for tag in TAGS:
        status_path=RESULTS/f'{tag}_status.json';audit_path=RESULTS/f'{tag}_independent_audit.json'
        status=json.loads(status_path.read_text(encoding='utf-8'))
        audit=json.loads(audit_path.read_text(encoding='utf-8'))
        if (not status.get('exports_complete') or status.get('SCED_status')!=2
                or audit.get('status')!='PASS'
                or status.get('sensitivity_changes',{}).get('reserve_demand_factor')!=3.5):
            raise RuntimeError(f'{tag}: not an audited high-demand export')
        paths={name:RESULTS/f'{tag}_{name}.csv' for name in
               ('dispatch','awards','reserve','deadline_losses','member_economics','prices','period_settlement')}
        for name in ('dispatch','awards','reserve','deadline_losses','prices'):
            if not exported_csv_matches(paths[name],status['export_sha256'][name]):
                raise RuntimeError(f'{tag}: {name} export changed')
        dispatch=pd.read_csv(paths['dispatch'])
        awards=pd.read_csv(paths['awards'])
        reserve=pd.read_csv(paths['reserve'])
        losses=pd.read_csv(paths['deadline_losses'])
        members=pd.read_csv(paths['member_economics'])
        prices=pd.read_csv(paths['prices'])
        settlement=pd.read_csv(paths['period_settlement'])
        if losses.loss_tasks.max()>1e-5:
            raise RuntimeError(f'{tag}: completion quality differs')
        expected={(name,t) for name in generators for t in range(96)}
        actual=set(zip(dispatch.generator,dispatch.t))
        if actual!=expected or len(dispatch)!=len(expected):
            raise RuntimeError(f'{tag}: incomplete generator dispatch')
        expected_prices={(region,t,direction) for region in (1,2,3)
                         for t in range(96) for direction in ('up','down')}
        actual_prices=set(zip(prices.region,prices.t,prices.direction))
        if actual_prices!=expected_prices or len(prices)!=len(expected_prices):
            raise RuntimeError(f'{tag}: incomplete reserve prices')
        price_lookup=prices.set_index(['region','t','direction']).price_CNY_MWh
        direct_settlement=0.
        for item in dispatch.itertuples():
            region=generators[item.generator]['region']
            direct_settlement+=(item.up*price_lookup.loc[region,item.t,'up']+
                                item.down*price_lookup.loc[region,item.t,'down'])*DT
        expected_settlement={(name,t) for name in status['active_consortia'] for t in range(96)}
        if (set(zip(settlement.consortium,settlement.t))!=expected_settlement
                or len(settlement)!=len(expected_settlement)):
            raise RuntimeError(f'{tag}: incomplete consortium settlement')
        reserve_lookup=reserve.set_index(['consortium','t']).quantity_MW
        if len(reserve_lookup)!=len(expected_settlement) or set(reserve_lookup.index)!=expected_settlement:
            raise RuntimeError(f'{tag}: incomplete virtual-reserve award')
        virtual_settlement=0.
        for item in settlement.itertuples():
            source_price=price_lookup.loc[source_region[item.consortium],item.t,'up']
            quantity=reserve_lookup.loc[item.consortium,item.t]
            if (abs(item.quantity_MW-quantity)>1e-6 or
                    abs(item.clearing_price_CNY_MWh-source_price)>1e-6 or
                    abs(item.revenue_CNY-quantity*source_price*DT)>1e-5):
                raise RuntimeError(f'{tag}: settlement does not reconcile to quantity and price')
            virtual_settlement+=item.revenue_CNY
        fuel=startup=noload=direct=paired=0.
        for name,g in generators.items():
            previous=int(g['initial_on'])
            for row in dispatch[dispatch.generator==name].sort_values('t').itertuples():
                power=float(row.power)
                on=int(power>1e-6)
                if on and power+1e-6<g['pmin'] or not on and abs(power)>1e-6:
                    raise RuntimeError(f'{tag}: cannot reconstruct {name} on/off state')
                fuel+=segment_cost(power,g['energy_segments'])
                startup+=max(0,on-previous)*float(g['startup_CNY'])
                noload+=on*float(g.get('no_load_CNY_h',0.))*DT
                direct+=(row.up*g['reserve_up_price']+row.down*g['reserve_down_price'])*DT
                paired+=row.paired*g['reserve_up_price']*DT
                previous=on
        # This experiment fixes the external markup at 10 CNY/MWh; verify the
        # unchanged baseline offer source before applying that price component.
        if (status['offer_file']!='DCO_offer_candidates.csv'
                or sha256(RESULTS/status['offer_file'])!=status['offer_sha256']):
            raise RuntimeError(f'{tag}: unexpected offer/markup provenance')
        dco_base=float((awards.quantity_MW*awards.price).sum()*DT)
        dco_markup=float(awards.quantity_MW.sum()*DT*10.)
        reconstructed=fuel+startup+noload+direct+paired+dco_base+dco_markup
        objective=float(status['SCED_objective_CNY'])
        error=reconstructed-objective
        if abs(error)>1e-4:
            raise RuntimeError(f'{tag}: procurement objective does not reconcile: {error}')
        row=dict(run_id=tag,active_count=len(status['active_consortia']),
                 solver_status=status['solver_status'],MIP_gap=status['gap'],
                 fuel_CNY=fuel,startup_CNY=startup,no_load_CNY=noload,
                 production_proxy_CNY=fuel+startup+noload,
                 direct_reserve_bid_CNY=direct,paired_GO_bid_CNY=paired,
                 DCO_base_bid_CNY=dco_base,DCO_markup_CNY=dco_markup,
                 conventional_reserve_settlement_CNY=direct_settlement,
                 virtual_reserve_settlement_CNY=virtual_settlement,
                 total_reserve_settlement_CNY=direct_settlement+virtual_settlement,
                 reconstructed_procurement_CNY=reconstructed,
                 SCED_objective_CNY=objective,reconciliation_error_CNY=error,
                 virtual_reserve_MWh=float(reserve.quantity_MW.sum()*DT),
                 reported_migration_electricity_charge_CNY=float(members.migration_cost_CNY.sum()),
                 max_deadline_loss_tasks=float(losses.loss_tasks.max()))
        rows.append(row)
        sources.extend([status_path,audit_path,*paths.values()])
        progress.step(f'{tag}：目标误差 {error:+.2e} 元，燃料+启机 {row["production_proxy_CNY"]:.2f} 元')
    baseline=rows[0]
    for row in rows:
        row['procurement_saving_vs_none_CNY']=baseline['SCED_objective_CNY']-row['SCED_objective_CNY']
        row['production_proxy_saving_vs_none_CNY']=baseline['production_proxy_CNY']-row['production_proxy_CNY']
        row['reserve_settlement_saving_vs_none_CNY']=(baseline['total_reserve_settlement_CNY']-
                                                      row['total_reserve_settlement_CNY'])
    table=RESULTS/'membership_cost_decomposition.csv'
    write_csv(table,rows)
    manifest=RESULTS/'membership_cost_decomposition_manifest.csv'
    write_csv(manifest,[dict(file=p.name,sha256=sha256(p)) for p in [*sources,table]])
    progress.step('保存分项成本、目标对账及全部来源哈希')


if __name__=='__main__':main()
