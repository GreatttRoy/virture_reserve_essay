"""Bound DCO income over one full-SCED optimal dual face by joint RHS probes.

For a minimization LP, the value function in reserve RHS is convex. A backward
secant lower-bounds every optimal dual's directional price dot product; a
forward secant upper-bounds it. The direction is awarded MW times the fixed
DCO settlement share in each 15-minute service period. These are conservative
finite-step bounds, not a market price-selection rule.
"""
import argparse
import json
import math
from pathlib import Path

import gurobipy as gp
from gurobipy import GRB
import pandas as pd

from .audit_full_sced_prices import read_solution
from .common import LOGS, RESULTS, ROOT, Progress, exported_csv_matches, sha256, write_csv
from .experiment_inputs import consortium_inputs
from .joint_model import build_joint
from .scan_inputs import transform_inputs
from .scaling import Scales


TAG='diag_demand3p5_fixed'


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--time-limit',type=float,default=120.)
    p.add_argument('--epsilon',type=float,default=.01,
                   help='dimensionless joint-direction step; each RHS change is epsilon*weighted awarded MW')
    args=p.parse_args()
    if args.time_limit<=0 or args.epsilon<=0:p.error('positive limits required')
    status_path=RESULTS/f'{TAG}_status.json'
    status=json.loads(status_path.read_text(encoding='utf-8'))
    if status.get('SCED_status')!=2 or not status.get('exports_complete'):
        raise ValueError('Complete SCED export required')
    for kind in ('independent_audit','robust_box_audit'):
        if json.loads((RESULTS/f'{TAG}_{kind}.json').read_text(encoding='utf-8')).get('status')!='PASS':
            raise ValueError(f'{kind} audit not PASS')
    period_path=RESULTS/f'{TAG}_period_settlement.csv'
    member_path=RESULTS/f'{TAG}_member_economics.csv'
    saved_path=LOGS/f'{TAG}_SCED.sol'
    periods=pd.read_csv(period_path)
    members=pd.read_csv(member_path).set_index('consortium')
    reserve_path=RESULTS/f'{TAG}_reserve.csv'
    if not exported_csv_matches(reserve_path,status['export_sha256']['reserve']):
        raise ValueError('Reserve source hash mismatch')
    names=['CRVRC-1','CRVRC-2']
    directions={}
    for name in names:
        rows=periods[(periods.consortium==name)&(periods.quantity_MW>1e-8)].sort_values('t')
        if rows.t.tolist()!=list(range(40,48)):
            raise ValueError(f'{name}: unexpected award window')
        if not all(math.isclose(r.revenue_CNY,r.quantity_MW*.25*r.clearing_price_CNY_MWh,abs_tol=1e-5)
                   for r in rows.itertuples()):
            raise ValueError('Original settlement does not reconcile')
        directions[name]={int(r.t):r.quantity_MW*r.DCO_bid_cost_CNY/
                          (r.DCO_bid_cost_CNY+r.GO_bid_cost_CNY) for r in rows.itertuples()}
    progress=Progress(10,'联合价格方向差分')
    saved=read_solution(saved_path)
    progress.step(f'载入{len(saved)}个已保存SCED变量及两家DCO分账方向')
    data=transform_inputs(consortium_inputs(1.),status['sensitivity_changes'])
    scales=Scales();result=[]
    with gp.Env(params={'OutputFlag':1}) as env,gp.Model('joint_price_income_bounds',env=env) as model:
        model.Params.Threads=4
        model.Params.TimeLimit=args.time_limit
        model.Params.FeasibilityTol=1e-9
        build_joint(model,data,scales)
        model.update()
        if model.NumVars!=status['variables'] or model.NumConstrs!=status['constraints']:
            raise ValueError('Rebuilt model size differs')
        fixed=0
        for var in model.getVars():
            if var.VType not in (GRB.BINARY,GRB.INTEGER):continue
            value=saved.get(var.VarName)
            if value is None or abs(value-round(value))>1e-6:
                raise ValueError(f'Missing/nonintegral saved choice {var.VarName}')
            var.LB=var.UB=round(value);var.VType=GRB.CONTINUOUS;fixed+=1
        model.update()
        progress.step(f'固定{fixed}个整数选择；{model.NumVars}变量、{model.NumConstrs}约束')
        constraints={t:model.getConstrByName(f'reserve_up_3_{t}') for t in range(40,48)}
        if any(x is None for x in constraints.values()):raise ValueError('Missing reserve row')
        rhs={t:c.RHS for t,c in constraints.items()}
        model.optimize()
        if model.Status!=GRB.OPTIMAL:raise RuntimeError(f'Base LP status {model.Status}')
        base=model.ObjVal*scales.money_CNY
        if abs(base-status['SCED_objective_CNY'])>1.:
            raise ValueError('Rebuilt objective differs from source')
        progress.step(f'基准目标{base:.2f}元，与原SCED一致')
        model.Params.OutputFlag=0
        for name in names:
            slopes={}
            for sign,label in ((-1,'backward'),(1,'forward')):
                for t,c in constraints.items():
                    c.RHS=rhs[t]+sign*args.epsilon*directions[name][t]/scales.power_MW
                model.optimize()
                if model.Status!=GRB.OPTIMAL:
                    raise RuntimeError(f'{name}/{label}: LP status {model.Status}')
                value=model.ObjVal*scales.money_CNY
                if model.ConstrVio>1e-5 or model.BoundVio>1e-5:
                    raise RuntimeError(f'{name}/{label}: primal violation')
                slopes[label]=sign*(value-base)/args.epsilon
                progress.step(f'{name}/{label}：方向差分{slopes[label]:.2f}元')
                for t,c in constraints.items():c.RHS=rhs[t]
            if slopes['backward']>slopes['forward']+1e-3:
                raise ValueError('LP convexity check failed')
            m=members.loc[name]
            old_income=float(m.DCO_income)
            if not slopes['backward']-1e-2<=old_income<=slopes['forward']+1e-2:
                raise ValueError(f'{name}: original valid dual outside direction bounds')
            dco_cost=old_income-float(m.DCO_net_before_opportunity)
            outside=float(m.DR_outside_option_CNY)
            result.append(dict(run_id=TAG,consortium=name,epsilon=args.epsilon,
                               base_objective_CNY=base,
                               original_DCO_income_CNY=old_income,
                               lower_DCO_income_CNY=slopes['backward'],
                               upper_DCO_income_CNY=slopes['forward'],
                               DCO_non_income_cost_CNY=dco_cost,DR_outside_option_CNY=outside,
                               original_DCO_increment_over_DR_CNY=old_income-dco_cost-outside,
                               lower_DCO_increment_over_DR_CNY=slopes['backward']-dco_cost-outside,
                               upper_DCO_increment_over_DR_CNY=slopes['forward']-dco_cost-outside,
                               scope='All base-LP optimal duals; conservative finite-step directional bounds; fixed integer choices, award and settlement weights'))
        model.optimize()
        if model.Status!=GRB.OPTIMAL or abs(model.ObjVal*scales.money_CNY-base)>1e-3:
            raise RuntimeError('Base LP failed to restore')
        progress.step('原问题恢复、目标和最优状态核验完成')
    out=RESULTS/f'{TAG}_joint_price_income_bounds.csv'
    write_csv(out,result);out.write_bytes(out.read_bytes().replace(b'\r\n',b'\n'))
    progress.step('两家DCO加权收益上下界保存')
    sources=[status_path,reserve_path,period_path,member_path,saved_path,
             RESULTS/f'{TAG}_independent_audit.json',RESULTS/f'{TAG}_robust_box_audit.json',
             RESULTS/'DCO_offer_candidates.csv',RESULTS/'task_samples.csv',
             RESULTS/'calibrated_generator_candidates.json',Path(__file__),
             Path(__file__).with_name('joint_model.py'),out]
    manifest=RESULTS/f'{TAG}_joint_price_income_bounds_manifest.csv'
    write_csv(manifest,[dict(path=str(x.resolve().relative_to(ROOT.resolve())),sha256=sha256(x)) for x in sources])
    manifest.write_bytes(manifest.read_bytes().replace(b'\r\n',b'\n'))
    progress.step('来源哈希清单完成')


if __name__=='__main__':main()
