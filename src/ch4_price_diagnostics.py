"""备用容量与联合出清边际价诊断：只读取出清结果，不改变主模型。"""
from __future__ import annotations
import numpy as np
import pandas as pd
from gurobipy import GRB


def diagnose(ns, out, epsilon, segments):
    """固定基准与重新联合优化分别扰动区域2负备用，保存状态与成本分项。"""
    rows=[]
    for switch in (0,1):
        name=f'S{switch+1}';base=ns['FULL'][name]
        base_power={g:v.X for g,v in base['p'].items()}
        base_reserve={(g,d):v.X for (g,d),v in base['r'].items()}
        energy_base=base['energy_cost'].getValue();reserve_base=base['cost'].getValue()
        dual=base['requirements'][2,'down'].Pi/ns['DT']
        for direction in (-1,1):
            shift=direction*epsilon
            trial=ns['solve_full'](switch,{(2,'down'):shift})
            energy_change=trial['energy_cost'].getValue()-energy_base
            reserve_change=trial['cost'].getValue()-reserve_base
            obj_change=trial['model'].ObjVal-base['model'].ObjVal
            per_shift=shift*ns['DT']
            joint=dict(scheme=name,kind='联合优化',demand_shift_mw=shift,status='optimal',
                objective_change_yuan=obj_change,objective_marginal_yuan_per_mwh=obj_change/per_shift,
                energy_marginal_yuan_per_mwh=energy_change/per_shift,
                reserve_marginal_yuan_per_mwh=reserve_change/per_shift,base_dual_yuan_per_mwh=dual,
                g6_power_change_mw=trial['p']['G6'].X-base_power['G6'],
                g9_power_change_mw=trial['p']['G9'].X-base_power['G9'],
                g6_down_change_mw=trial['r']['G6','down'].X-base_reserve['G6','down'],
                g9_down_change_mw=trial['r']['G9','down'].X-base_reserve['G9','down'])
            rows.append(joint)
            trial['model'].dispose()
            fixed=ns['new_model'](f'{name}_fixed_energy_{direction}')
            p,e,energy_cost=ns['add_energy'](fixed)
            rec=ns['add_recourse'](fixed,p,switch,{(2,'down'):shift})
            for g in ns['THERMAL']:fixed.addConstr(p[g]==base_power[g],name=f'fixed_baseline_{g}')
            fixed.setObjective(energy_cost+rec['cost'],GRB.MINIMIZE);fixed.optimize()
            if fixed.Status not in (GRB.OPTIMAL,GRB.INFEASIBLE):
                raise RuntimeError(f'{name} 固定基准功率扰动求解状态 {fixed.Status}')
            delta=fixed.ObjVal-base['model'].ObjVal if fixed.Status==GRB.OPTIMAL else None
            rows.append(dict(scheme=name,kind='固定基准出力',demand_shift_mw=shift,
                status='optimal' if fixed.Status==GRB.OPTIMAL else 'infeasible',
                objective_change_yuan=delta,
                objective_marginal_yuan_per_mwh=delta/per_shift if delta is not None else None,
                energy_marginal_yuan_per_mwh=0. if delta is not None else None,
                reserve_marginal_yuan_per_mwh=delta/per_shift if delta is not None else None,
                base_dual_yuan_per_mwh=dual))
            fixed.dispose()
    capacity=[]
    for scheme, group in segments[segments.resource.isin(ns['THERMAL'])].groupby(['scheme','resource','direction']):
        name,g,d=scheme
        power=float(ns['FULL'][name]['p'][g].X)
        offered=float(group.offered_mw.sum())
        headroom=max(0.,500.-power) if d=='up' else max(0.,power)
        capacity.append(dict(scheme=name,resource=g,direction=d,power_mw=power,
            minimum_mw=0.,maximum_mw=500.,offered_mw=offered,physical_headroom_mw=headroom,
            effective_mw=float(group.network_deliverable_mw.sum()),awarded_mw=float(group.awarded_mw.sum())))
    pd.DataFrame(capacity).to_csv(out/'thermal_reserve_capacity_audit.csv',index=False)
    result=pd.DataFrame(rows)
    for scheme, group in result.query("kind == '联合优化'").groupby('scheme'):
        left=float(group.loc[group.demand_shift_mw < 0,'objective_marginal_yuan_per_mwh'].iloc[0])
        right=float(group.loc[group.demand_shift_mw > 0,'objective_marginal_yuan_per_mwh'].iloc[0])
        dual=float(group.base_dual_yuan_per_mwh.iloc[0])
        if not left-1e-3<=dual<=right+1e-3:
            raise AssertionError(f'{scheme} 对偶价不在联合目标左右方向导数之间')
    result.to_csv(out/'fixed_vs_joint_price_audit.csv',index=False)
    return result


def participation_range(ns, out):
    """固定方案2的基准出力及全部中标档位，计算V10负偏差参与系数可行区间。"""
    base=ns['FULL']['S2'];model=ns['new_model']('S2_virtual_participation_range')
    p,e,energy_cost=ns['add_energy'](model);rec=ns['add_recourse'](model,p,1)
    for g in ns['THERMAL']:
        model.addConstr(p[g]==base['p'][g].X,name=f'fix_base_{g}')
    for g in ns['RESOURCES']:
        for d in ('up','down'):
            for k in range(3):
                model.addConstr(rec['q'][g,d,k]==base['q'][g,d,k].X,name=f'fix_award_{g}_{d}_{k}')
    vals=[]
    for sense in (GRB.MINIMIZE,GRB.MAXIMIZE):
        model.setObjective(rec['tau']['V10','-'],sense);model.optimize()
        if model.Status!=GRB.OPTIMAL:
            raise RuntimeError(f'固定出力及中标档位的参与系数范围求解失败: {model.Status}')
        vals.append(float(rec['tau']['V10','-'].X))
    chosen=float(base['tau']['V10','-'].X)
    if not vals[0]-1e-6<=chosen<=vals[1]+1e-6:raise AssertionError('原参与系数不在可行区间')
    result=pd.DataFrame([dict(scheme='S2',resource='V10',award_mw=base['r']['V10','up'].X,
        chosen_negative_deviation=chosen,min_negative_deviation=vals[0],max_negative_deviation=vals[1],
        comparison='固定全部机组基准出力及每个资源中标档位，仅优化偏差参与系数；不改变主方案出清结果')])
    result.to_csv(out/'virtual_participation_range.csv',index=False)
    model.dispose()
    return result
