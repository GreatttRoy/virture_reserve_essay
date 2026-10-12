"""Finite-difference check of selected full-size fixed-integer SCED prices.

Rebuilds the 96-period normalized LP from an audited saved SCED solution.
This does not solve the integer SCUC or claim uniqueness of degenerate duals.
"""
import argparse
import json
from pathlib import Path

import gurobipy as gp
from gurobipy import GRB
import pandas as pd

from .common import LOGS, RESULTS, Progress, exported_csv_matches, sha256, write_csv
from .experiment_inputs import consortium_inputs
from .joint_model import build_joint
from .scan_inputs import transform_inputs
from .scaling import Scales


def read_solution(path):
    values={}
    for line in path.read_text(encoding='utf-8').splitlines():
        if not line or line.startswith('#'):
            continue
        name,value=line.rsplit(maxsplit=1)
        if name in values:
            raise ValueError(f'Duplicate variable in saved solution: {name}')
        values[name]=float(value)
    return values


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run-id',default='diag_demand3p5_fixed')
    parser.add_argument('--time-limit',type=float,default=180.)
    parser.add_argument('--epsilon-MW',type=float,default=.01)
    parser.add_argument('--service-window',action='store_true',
                        help='Audit every t=40..47 and write a separate service-window CSV')
    args=parser.parse_args()
    if args.run_id!='diag_demand3p5_fixed':
        parser.error('This source-checked audit currently supports diag_demand3p5_fixed only')
    if args.time_limit<=0 or args.epsilon_MW<=0:
        parser.error('Time limit and perturbation must be positive')
    tag=args.run_id
    status_path=RESULTS/f'{tag}_status.json'
    price_path=RESULTS/f'{tag}_prices.csv'
    solution_path=LOGS/f'{tag}_SCED.sol'
    status=json.loads(status_path.read_text(encoding='utf-8'))
    if (status.get('scenario')!='S3' or
            status.get('sensitivity_changes')!={'reserve_demand_factor':3.5} or
            status.get('solver_status')!=2 or status.get('SCED_status')!=2 or
            not status.get('exports_complete') or
            not exported_csv_matches(price_path,status['export_sha256']['prices'])):
        raise ValueError('Audited complete S3 result and price hash required')
    prices=pd.read_csv(price_path).set_index(['region','t','direction'])
    samples=[(3,t,'up') for t in (range(40,48) if args.service_window else (40,42,47))]
    saved=read_solution(solution_path)
    progress=Progress(3+len(samples),'完整SCED备用价格有限差分')
    progress.step(f'载入{len(saved)}个变量值与{len(samples)}个价格检查点')
    scales=Scales()
    data=transform_inputs(consortium_inputs(1.),status['sensitivity_changes'])
    rows=[]
    with gp.Env(params={'OutputFlag':1}) as env,gp.Model(f'{tag}_pricing_audit',env=env) as model:
        model.Params.Threads=4
        model.Params.TimeLimit=args.time_limit
        model.Params.FeasibilityTol=1e-9
        build_joint(model,data,scales)
        model.update()
        if model.NumVars!=status['variables'] or model.NumConstrs!=status['constraints']:
            raise ValueError('Rebuilt model size differs from original')
        integer_count=0
        for variable in model.getVars():
            if variable.VType not in (GRB.BINARY,GRB.INTEGER):
                continue
            if variable.VarName not in saved:
                raise ValueError(f'Missing saved integer: {variable.VarName}')
            value=saved[variable.VarName]
            if abs(value-round(value))>1e-6:
                raise ValueError(f'Nonintegral saved choice: {variable.VarName}={value}')
            variable.LB=variable.UB=round(value)
            variable.VType=GRB.CONTINUOUS
            integer_count+=1
        model.update()
        progress.step(f'固定{integer_count}个整数选择；{model.NumVars}变量、{model.NumConstrs}约束')
        model.optimize()
        if model.Status!=GRB.OPTIMAL:
            raise RuntimeError(f'Fixed-integer base LP status {model.Status}; no price audit released')
        base=model.ObjVal*scales.money_CNY
        if abs(base-status['SCED_objective_CNY'])>max(1.,1e-6*abs(base)):
            raise ValueError(f'Rebuilt objective {base:.6f} differs from exported SCED')
        progress.step(f'基准SCED目标{base:.2f}元，与已导出值对账')
        model.Params.OutputFlag=0
        for region,t,direction in samples:
            constraint=model.getConstrByName(f'reserve_{direction}_{region}_{t}')
            if constraint is None:
                raise ValueError('Missing reserve requirement row')
            dual_price=scales.marginal_price(constraint.Pi)
            exported_price=float(prices.loc[(region,t,direction),'price_CNY_MWh'])
            rhs=constraint.RHS
            constraint.RHS=rhs+args.epsilon_MW/scales.power_MW
            model.optimize()
            if model.Status!=GRB.OPTIMAL:
                raise RuntimeError(f'Perturbed LP status {model.Status} at {region}/{t}/{direction}')
            forward_objective=model.ObjVal*scales.money_CNY
            forward_price=(forward_objective-base)/(args.epsilon_MW*scales.dt_h)
            constraint.RHS=rhs
            model.optimize()
            if model.Status!=GRB.OPTIMAL or abs(model.ObjVal*scales.money_CNY-base)>1e-3:
                raise RuntimeError('Base objective was not recovered after restoring RHS')
            constraint.RHS=rhs-args.epsilon_MW/scales.power_MW
            model.optimize()
            if model.Status!=GRB.OPTIMAL:
                raise RuntimeError(f'Negative perturbation LP status {model.Status}')
            backward_objective=model.ObjVal*scales.money_CNY
            backward_price=(base-backward_objective)/(args.epsilon_MW*scales.dt_h)
            constraint.RHS=rhs
            model.optimize()
            if model.Status!=GRB.OPTIMAL or abs(model.ObjVal*scales.money_CNY-base)>1e-3:
                raise RuntimeError('Base objective was not recovered after restoring negative RHS')
            lo=min(forward_price,backward_price);hi=max(forward_price,backward_price)
            exported_inside=lo-.5<=exported_price<=hi+.5
            rebuilt_inside=lo-.5<=dual_price<=hi+.5
            rows.append(dict(run_id=tag,region=region,t=t,direction=direction,
                             perturbation_MW=args.epsilon_MW,
                             exported_price_CNY_MWh=exported_price,
                             rebuilt_dual_price_CNY_MWh=dual_price,
                             backward_difference_CNY_MWh=backward_price,
                             forward_difference_CNY_MWh=forward_price,
                             dual_difference_CNY_MWh=dual_price-exported_price,
                             base_objective_CNY=base,
                             backward_objective_CNY=backward_objective,
                             forward_objective_CNY=forward_objective,
                             exported_within_difference_interval=exported_inside,
                             rebuilt_within_difference_interval=rebuilt_inside,
                             classification=('DEGENERATE_OR_KINK' if hi-lo>.5 else 'LOCALLY_STABLE')
                             if exported_inside and rebuilt_inside else 'NEEDS_REVIEW'))
            progress.step(f'区域{region}时段{t}：双向差分[{backward_price:.2f}, {forward_price:.2f}]，'
                          f'导出对偶{exported_price:.2f}元/MWh')
    stem=(f'{tag}_full_SCED_price_service_window' if args.service_window
          else f'{tag}_full_SCED_price_finite_difference')
    result_path=RESULTS/f'{stem}.csv'
    write_csv(result_path,rows)
    result_path.write_bytes(result_path.read_bytes().replace(b'\r\n',b'\n'))
    manifest=RESULTS/f'{stem}_manifest.csv'
    from .common import ROOT
    sources=[status_path,price_path,solution_path,RESULTS/'DCO_offer_candidates.csv',
             RESULTS/'task_samples.csv',RESULTS/'calibrated_generator_candidates.json',
             Path(__file__),Path(__file__).with_name('joint_model.py'),result_path]
    write_csv(manifest,[dict(path=str(path.resolve().relative_to(ROOT.resolve())),sha256=sha256(path))
                        for path in sources])
    manifest.write_bytes(manifest.read_bytes().replace(b'\r\n',b'\n'))
    print(f'[价格校核] {len(rows)}个检查点；局部稳定数 '
          f'{sum(r["classification"]=="LOCALLY_STABLE" for r in rows)}；'
          f'需复核数 {sum(r["classification"]=="NEEDS_REVIEW" for r in rows)}',flush=True)


if __name__=='__main__':main()
