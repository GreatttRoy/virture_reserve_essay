"""Reoptimize continuous variables under a source run's integer choices."""
import argparse
import json
import math
from pathlib import Path

import gurobipy as gp
from gurobipy import GRB

from .common import LOGS, RESULTS, Progress, sha256, write_json
from .experiment_inputs import consortium_inputs
from .joint_model import build_joint
from .scaling import Scales
from .scan_inputs import transform_inputs


def read_solution(path):
    values={}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line or line.startswith("#"):
            continue
        name,value=line.rsplit(maxsplit=1)
        if name in values:
            raise ValueError(f"Duplicate source solution variable {name}")
        values[name]=float(value)
    return values


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--source-run-id",required=True)
    parser.add_argument("--target-run-id",required=True)
    parser.add_argument("--changes-json",required=True)
    parser.add_argument("--time-limit",type=float,default=90.)
    args=parser.parse_args()
    if not math.isfinite(args.time_limit) or args.time_limit<=0:
        parser.error("--time-limit must be finite and positive")
    changes=json.loads(args.changes_json)
    if not isinstance(changes,dict):
        parser.error("--changes-json must be a JSON object")
    source_status_path=RESULTS/f"{args.source_run_id}_status.json"
    target_status_path=RESULTS/f"{args.target_run_id}_status.json"
    source_status=json.loads(source_status_path.read_text(encoding="utf-8"))
    target_status=json.loads(target_status_path.read_text(encoding="utf-8"))
    if (source_status.get("scenario")!="S3" or target_status.get("scenario")!="S3"
            or not source_status.get("exports_complete") or source_status.get("SCED_status")!=2
            or target_status.get("sensitivity_changes")!=changes
            or target_status.get("offer_sha256")!=source_status.get("offer_sha256")
            or source_status.get("task_samples_sha256") not in
               (None,target_status.get("task_samples_sha256"))):
        raise ValueError("Source/target are not the same S3 input case with only controlled transformations")
    source_sol=LOGS/f"{args.source_run_id}_incumbent.sol"
    output_sol=LOGS/f"{args.target_run_id}_fixed_integer_start.sol"
    output_status=RESULTS/f"{args.target_run_id}_fixed_integer_start_status.json"
    if output_sol.resolve()==source_sol.resolve():
        raise ValueError("Source and target solution paths coincide")
    original=read_solution(source_sol)
    data=transform_inputs(consortium_inputs(1.),changes)
    progress=Progress(4,f"{args.target_run_id} 固定整数起点")
    progress.step("已核对源解和目标工况输入")
    LOGS.mkdir(parents=True,exist_ok=True)
    with gp.Env(params={"OutputFlag":1}) as env,gp.Model(args.target_run_id+"_fixed",env=env) as model:
        model.Params.TimeLimit=args.time_limit
        model.Params.Threads=4
        model.Params.FeasibilityTol=1e-9
        model.Params.LogFile=str(LOGS/f"{args.target_run_id}_fixed_integer_start.log")
        build_joint(model,data,Scales())
        model.update()
        integer=0
        for variable in model.getVars():
            if variable.VType in (GRB.BINARY,GRB.INTEGER):
                value=original.get(variable.VarName)
                if value is None or abs(value-round(value))>1e-6:
                    raise ValueError(f"Missing integral source choice: {variable.VarName}")
                variable.LB=round(value);variable.UB=round(value)
                variable.VType=GRB.CONTINUOUS
                integer+=1
        model.update()
        progress.step(f"已固定 {integer} 个整数选择，重优化连续变量")
        model.optimize()
        result=dict(source_run_id=args.source_run_id,target_run_id=args.target_run_id,
                    sensitivity_changes=changes,source_solution_sha256=sha256(source_sol),
                    source_status_sha256=sha256(source_status_path),
                    legacy_source_task_hash_missing=source_status.get("task_samples_sha256") is None,
                    target_status_sha256=sha256(target_status_path),
                    solver_status=model.Status,runtime_s=model.Runtime,
                    fixed_integer_variables=integer,variable_count=model.NumVars,
                    constraint_count=model.NumConstrs,time_limit_s=args.time_limit,
                    result_quality="FIXED_INTEGER_LP_OPTIMAL" if model.Status==GRB.OPTIMAL else
                                   "FIXED_INTEGER_LP_INFEASIBLE" if model.Status==GRB.INFEASIBLE else
                                   "UNRESOLVED")
        progress.step(f"连续模型状态 {model.Status}")
        if model.Status==GRB.OPTIMAL:
            model.write(str(output_sol))
            result.update(objective_CNY=model.ObjVal*Scales().money_CNY,
                          solution_file=str(output_sol.relative_to(LOGS.parent.parent)),
                          solution_sha256=sha256(output_sol))
        write_json(output_status,result)
        progress.step("保存起点或诊断状态与来源哈希")


if __name__=="__main__":
    main()
