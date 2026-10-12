"""Check exported Gurobi solutions against every row of the original joint MILP."""
import argparse
import json
from pathlib import Path

import gurobipy as gp
import numpy as np
from gurobipy import GRB

from .common import LOGS, RESULTS, Progress, write_json
from .experiment_inputs import consortium_inputs
from .joint_model import build_joint
from .risk_case import risk_limits_for_fraction
from .scan_inputs import transform_inputs
from .scaling import Scales


def read_solution(path):
    values={}
    with path.open(encoding='utf-8') as handle:
        for line in handle:
            if line.startswith('#') or not line.strip():
                continue
            name, number=line.rsplit(maxsplit=1)
            if name in values:
                raise ValueError(f'Duplicate solution variable: {name}')
            values[name]=float(number)
    return values


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--run-id',required=True)
    args=parser.parse_args()
    tag=args.run_id
    status=json.loads((RESULTS/f'{tag}_status.json').read_text(encoding='utf-8'))
    changes=status['sensitivity_changes']
    if status['scenario']!='S3' or 'risk_limit_fraction' not in changes:
        parser.error('This first exact-row audit supports S3 CVaR cases only')
    risk=changes['risk_limit_fraction']
    limit,_=risk_limits_for_fraction(risk)
    data=consortium_inputs(1.,offer_path=RESULTS/status['offer_file'],
                           task_samples_path=RESULTS/status['task_samples_file'])
    data=transform_inputs(data,{k:v for k,v in changes.items() if k!='risk_limit_fraction'})
    data['risk_limit_tasks']=limit
    progress=Progress(5,f'{tag} 原模型全行复核')
    progress.step('已读取同一档报价、任务和风险限额')
    with gp.Env(params={'OutputFlag':0}) as env,gp.Model(tag+'_audit',env=env) as model:
        build_joint(model,data,Scales())
        model.update()
        progress.step(f'已重建 {model.NumVars} 变量、{model.NumConstrs} 约束')
        variables=model.getVars()
        names=[v.VarName for v in variables]
        if len(set(names))!=len(names):
            raise AssertionError('Duplicate model variable names prevent solution mapping')
        rows=model.getConstrs()
        rhs=np.array(model.getAttr(GRB.Attr.RHS,rows))
        senses=np.array(model.getAttr(GRB.Attr.Sense,rows))
        lower=np.array(model.getAttr(GRB.Attr.LB,variables))
        upper=np.array(model.getAttr(GRB.Attr.UB,variables))
        types=np.array(model.getAttr(GRB.Attr.VType,variables))
        costs=np.array(model.getAttr(GRB.Attr.Obj,variables))
        matrix=model.getA()
        progress.step(f'已提取 {matrix.nnz} 个原模型矩阵系数')
        reports=[]
        vectors={}
        for kind in ('incumbent','SCED'):
            values=read_solution(LOGS/f'{tag}_{kind}.sol')
            if set(values)!=set(names):
                raise AssertionError(f'{kind}: missing or extra variables')
            vector=np.array([values[name] for name in names])
            vectors[kind]=vector
            lhs=matrix @ vector
            row_error=np.where(senses=='<',np.maximum(lhs-rhs,0),
                               np.where(senses=='>',np.maximum(rhs-lhs,0),np.abs(lhs-rhs)))
            bound_error=np.maximum(np.maximum(lower-vector,vector-upper),0)
            integer_error=np.where(types!='C',np.abs(vector-np.round(vector)),0)
            worst=int(np.argmax(row_error))
            reports.append(dict(kind=kind,model_objective_normalized=float(costs@vector+model.ObjCon),
                                max_row_violation_normalized=float(row_error[worst]),
                                max_row_name=rows[worst].ConstrName,
                                rows_above_1e_6=int(np.count_nonzero(row_error>1e-6)),
                                max_bound_violation_normalized=float(np.max(bound_error)),
                                max_integer_violation=float(np.max(integer_error))))
            progress.step(f'{kind}: 最大行残差 {row_error[worst]:.3g}')
        integer_mask=types!='C'
        integer_difference=float(np.max(np.abs(vectors['incumbent'][integer_mask]-vectors['SCED'][integer_mask])))
        output=dict(run_id=tag,model_fingerprint=int(model.Fingerprint),
                    variables=len(variables),rows=len(rows),nonzeros=int(matrix.nnz),
                    max_integer_choice_difference=integer_difference,solutions=reports)
        write_json(RESULTS/f'{tag}_solver_solution_audit.json',output)
        print(json.dumps(output,ensure_ascii=False,indent=2),flush=True)


if __name__=='__main__':
    main()
