"""Find joint 8-period prices from single full-SCED dual solutions after RHS probes.

Only the eight service-period prices from restored, optimal base-LP duals are saved.
This demonstrates solver price selection under degeneracy; it does not define
a market tie-break rule or establish all possible dual vectors.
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
    p.add_argument('--epsilon-MW',type=float,default=.01)
    args=p.parse_args()
    if args.time_limit<=0 or args.epsilon_MW<=0:
        p.error('Positive time limit and perturbation required')
    tag=TAG
    status_path=RESULTS/f'{tag}_status.json'
    price_path=RESULTS/f'{tag}_prices.csv'
    saved_path=LOGS/f'{tag}_SCED.sol'
    status=json.loads(status_path.read_text(encoding='utf-8'))
    if (status.get('scenario')!='S3' or
            status.get('sensitivity_changes')!={'reserve_demand_factor':3.5} or
            status.get('SCED_status')!=2 or not status.get('exports_complete') or
            not exported_csv_matches(price_path,status['export_sha256']['prices'])):
        raise ValueError('Complete and source-checked S3 result required')
    original=pd.read_csv(price_path).set_index(['region','t','direction'])
    saved=read_solution(saved_path)
    progress=Progress(7,'一致对偶价格向量核验')
    progress.step(f'载入{len(saved)}个已保存SCED变量值')
    scales=Scales()
    data=transform_inputs(consortium_inputs(1.),status['sensitivity_changes'])
    output=[]
    with gp.Env(params={'OutputFlag':1}) as env,gp.Model(f'{tag}_consistent_prices',env=env) as model:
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
                raise ValueError(f'Missing or nonintegral saved choice {var.VarName}')
            var.LB=var.UB=round(value)
            var.VType=GRB.CONTINUOUS
            fixed+=1
        model.update()
        progress.step(f'固定{fixed}个整数选择；{model.NumVars}变量、{model.NumConstrs}约束')
        rows={t:model.getConstrByName(f'reserve_up_3_{t}') for t in range(40,48)}
        if any(row is None for row in rows.values()):
            raise ValueError('Missing regional reserve row')
        original_rhs={t:row.RHS for t,row in rows.items()}
        model.optimize()
        if model.Status!=GRB.OPTIMAL:
            raise RuntimeError(f'Base LP status {model.Status}')
        base=model.ObjVal*scales.money_CNY
        if abs(base-status['SCED_objective_CNY'])>1.:
            raise ValueError('Rebuilt objective differs from exported SCED')
        progress.step(f'基准目标{base:.2f}元，与原SCED一致')
        model.Params.OutputFlag=0

        def record(label,probe_objective=None):
            if model.Status!=GRB.OPTIMAL or abs(model.ObjVal*scales.money_CNY-base)>1e-3:
                raise RuntimeError(f'{label}: base LP not restored to optimum')
            if model.ConstrVio>1e-5 or model.BoundVio>1e-5:
                raise RuntimeError(f'{label}: restored LP violates primal constraints')
            for t,row in rows.items():
                price=scales.marginal_price(row.Pi)
                if not math.isfinite(price):raise ValueError('Nonfinite dual price')
                output.append(dict(run_id=tag,vector=label,t=t,region=3,direction='up',
                                   price_CNY_MWh=price,
                                   original_export_price_CNY_MWh=float(original.loc[(3,t,'up'),'price_CNY_MWh']),
                                   base_objective_CNY=base,
                                   probe_objective_CNY=probe_objective,
                                   restored_objective_CNY=model.ObjVal*scales.money_CNY,
                                   max_constraint_violation=model.ConstrVio,
                                   max_bound_violation=model.BoundVio))

        record('rebuilt_base')
        for index,(label,sign) in enumerate((('all_up_restored',1),('all_down_restored',-1))):
            for t,row in rows.items():row.RHS=original_rhs[t]+sign*args.epsilon_MW/scales.power_MW
            model.optimize()
            if model.Status!=GRB.OPTIMAL:
                raise RuntimeError(f'{label}: perturbed LP status {model.Status}')
            probe_objective=model.ObjVal*scales.money_CNY
            for t,row in rows.items():row.RHS=original_rhs[t]
            model.optimize()
            record(label,probe_objective)
            progress.step(f'{label}：原问题目标恢复，8时段对偶均已保存')
    result=RESULTS/f'{tag}_consistent_price_vectors.csv'
    write_csv(result,output);result.write_bytes(result.read_bytes().replace(b'\r\n',b'\n'))
    progress.step('三组一致对偶价格向量CSV完成')
    sources=[status_path,price_path,saved_path,RESULTS/'DCO_offer_candidates.csv',
             RESULTS/'task_samples.csv',RESULTS/'calibrated_generator_candidates.json',
             Path(__file__),Path(__file__).with_name('joint_model.py'),result]
    manifest=RESULTS/f'{tag}_consistent_price_vectors_manifest.csv'
    write_csv(manifest,[dict(path=str(path.resolve().relative_to(ROOT.resolve())),sha256=sha256(path))
                        for path in sources])
    manifest.write_bytes(manifest.read_bytes().replace(b'\r\n',b'\n'))
    progress.step('来源哈希清单完成')


if __name__=='__main__':main()
