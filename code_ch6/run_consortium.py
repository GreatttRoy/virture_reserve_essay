"""One budgeted full consortium SCUC/SCED run with transparent diagnostics."""
import argparse,time,json,re,math
from pathlib import Path
import gurobipy as gp
from gurobipy import GRB
from .experiment_inputs import consortium_inputs
from .joint_model import build_joint
from .scan_inputs import transform_inputs
from .communication import audit_arrivals
from .scaling import Scales,fixed_integer_dispatch
from .common import RESULTS,LOGS,Progress,write_csv,write_json,config,sha256
from .task_load_case import task_samples_for_factor
from .deadline_case import task_samples_for_deadline
from .risk_case import risk_limits_for_fraction
from .membership import select_active_consortia


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--scenario',choices=['S2','S3'],required=True)
    parser.add_argument('--changes-json',help='JSON object of supported sensitivity factors relative to chosen scenario')
    parser.add_argument('--run-id',help='Separate result prefix, required for sensitivity cases')
    parser.add_argument('--input-case-id',help='Reuse a validated task/DR/offer input case under a distinct output run id')
    parser.add_argument('--threads',type=int,help='Gurobi threads for this run; useful for parallel server batches')
    parser.add_argument('--time-limit',type=float,help='Bound this local SCUC attempt in seconds')
    parser.add_argument('--mip-focus',type=int,choices=range(4),default=0,
                        help='Gurobi MIPFocus: 0 balanced, 1 feasible solutions, 2 optimality proof, 3 bound')
    parser.add_argument('--mip-start',type=Path,help='Existing Gurobi .sol file used only as a candidate MIP start')
    parser.add_argument('--export-time-limited-incumbent',action='store_true',
                        help='If time expires with a feasible MIP solution, export fixed-integer SCED with the MIP gap clearly recorded')
    parser.add_argument('--bound-only',action='store_true',
                        help='Save the SCUC incumbent and bound without repeating fixed-integer SCED; diagnostic only')
    parser.add_argument('--skip-iis',action='store_true',help='Skip the time-consuming IIS attempt after a proven-infeasible diagnostic run')
    parser.add_argument('--validate-only',action='store_true',help='Check case-specific task/DR/offer provenance without solving')
    args=parser.parse_args();tag=args.run_id or args.scenario
    case_id=args.input_case_id or tag
    if args.threads is not None and args.threads<1:parser.error('--threads must be positive')
    if args.time_limit is not None and (not math.isfinite(args.time_limit) or args.time_limit<=0):
        parser.error('--time-limit must be finite and positive')
    if args.mip_start is not None and (not args.mip_start.is_file() or args.mip_start.suffix!='.sol'):
        parser.error('--mip-start must be an existing .sol file')
    if args.mip_start is not None and args.mip_start.resolve()==(LOGS/f'{tag}_incumbent.sol').resolve():
        parser.error('--mip-start cannot be the same path as this run\'s incumbent output')
    if not re.fullmatch(r'[A-Za-z0-9_-]+',tag):parser.error('Invalid run id')
    if not re.fullmatch(r'[A-Za-z0-9_-]+',case_id):parser.error('Invalid input case id')
    if args.changes_json and (not args.run_id or tag in ['S0','S1','S2','S3']):parser.error('Sensitivity cases need a distinct --run-id')
    changes=json.loads(args.changes_json) if args.changes_json else {}
    if not isinstance(changes,dict):parser.error('Changes must be a JSON object')
    active_members=changes.get('active_consortia')
    inactive_policy=changes.get('inactive_center_policy','baseline')
    if inactive_policy not in {'baseline','flexible'}:
        parser.error('inactive_center_policy must be baseline or flexible')
    if 'inactive_center_policy' in changes and active_members is None:
        parser.error('inactive_center_policy requires active_consortia')
    if active_members is not None and (not isinstance(active_members,list) or
            any(not isinstance(x,str) for x in active_members)):
        parser.error('active_consortia must be a list of consortium names')
    if active_members is not None:
        changes['active_consortia']=sorted(active_members)
        active_members=changes['active_consortia']
    if sum(k in changes for k in ('task_load_factor','deadline_period','risk_limit_fraction'))>1:
        parser.error('Combined task-load, deadline and CVaR changes need a separately prepared joint case')
    if 'risk_limit_fraction' in changes and changes.get('reserve_demand_factor')!=3.5:
        parser.error('Chapter 6 CVaR sensitivity holds reserve_demand_factor fixed at 3.5')
    if any(k in changes for k in ('migration_energy_factor','task_load_factor','deadline_period','risk_limit_fraction')) and args.scenario!='S3':
        parser.error('Case-specific DCO revaluation is currently prepared for S3 only')
    if args.input_case_id and not any(k in changes for k in ('migration_energy_factor','task_load_factor','deadline_period','risk_limit_fraction')):
        parser.error('--input-case-id requires a case-specific revalued input axis')
    task_path=(task_samples_for_factor(changes['task_load_factor']) if 'task_load_factor' in changes
               else task_samples_for_deadline(changes['deadline_period']) if 'deadline_period' in changes
               else RESULTS/'task_samples.csv')
    deadline=int(changes.get('deadline_period',95))
    global_risk_limit,_=(risk_limits_for_fraction(changes['risk_limit_fraction'])
        if 'risk_limit_fraction' in changes else (None,None))
    risk_manifest_sha256=(sha256(RESULTS/'risk_limit_cases.csv')
        if 'risk_limit_fraction' in changes else None)
    dr_path=RESULTS/(f'{case_id}_DR_pool_metrics.csv' if any(k in changes for k in ('task_load_factor','deadline_period','risk_limit_fraction'))
                    else 'DR_pool_metrics.csv')
    if any(k in changes for k in ('task_load_factor','deadline_period','risk_limit_fraction')):
        dr_status_path=RESULTS/f'{case_id}_DR_pool_status.json'
        if not dr_status_path.is_file() or not dr_path.is_file():
            parser.error('Complete this task-load case DR outside option before market clearing')
        dr_status=json.loads(dr_status_path.read_text(encoding='utf-8'))
        if (dr_status.get('status')!='COMPLETE'
                or dr_status.get('task_load_factor')!=(float(changes['task_load_factor']) if 'task_load_factor' in changes else None)
                or dr_status.get('deadline_period')!=(deadline if 'deadline_period' in changes else None)
                or dr_status.get('risk_limit_fraction')!=(float(changes['risk_limit_fraction']) if 'risk_limit_fraction' in changes else None)
                or dr_status.get('global_CVaR_limit_tasks')!=global_risk_limit
                or dr_status.get('risk_manifest_sha256')!=risk_manifest_sha256
                or dr_status.get('task_samples_sha256')!=sha256(task_path)
                or dr_status.get('metrics_sha256')!=sha256(dr_path)):
            parser.error('Task-load DR outside option or its source inputs changed')
    offer_path=RESULTS/(f'{case_id}_DCO_offer_candidates.csv' if any(k in changes for k in ('migration_energy_factor','task_load_factor','deadline_period','risk_limit_fraction'))
                        else 'DCO_offer_candidates.csv')
    if any(k in changes for k in ('migration_energy_factor','task_load_factor','deadline_period','risk_limit_fraction')):
        prepared=RESULTS/f'{case_id}_offer_generation_status.json'
        if not offer_path.exists() or not prepared.exists():
            parser.error('Regenerate this case\'s DCO offers before the market solve')
        provenance=json.loads(prepared.read_text(encoding='utf-8'))
        if (provenance.get('status')!='COMPLETE'
                or provenance.get('migration_energy_factor')!=float(changes.get('migration_energy_factor',1.))
                or provenance.get('task_load_factor')!=(float(changes['task_load_factor']) if 'task_load_factor' in changes else None)
                or provenance.get('deadline_period')!=(deadline if 'deadline_period' in changes else None)
                or provenance.get('risk_limit_fraction')!=(float(changes['risk_limit_fraction']) if 'risk_limit_fraction' in changes else None)
                or provenance.get('global_CVaR_limit_tasks')!=global_risk_limit
                or provenance.get('risk_manifest_sha256')!=risk_manifest_sha256
                or provenance.get('offer_sha256')!=sha256(offer_path)
                or provenance.get('task_samples_file','task_samples.csv')!=str(task_path.relative_to(RESULTS))
                or provenance.get('task_samples_sha256')!=sha256(task_path)
                or provenance.get('centers_sha256')!=sha256(RESULTS/'centers.csv')
                or provenance.get('dr_metrics_file','DR_pool_metrics.csv')!=str(dr_path.relative_to(RESULTS))
                or not dr_path.is_file()
                or provenance.get('dr_metrics_sha256')!=sha256(dr_path)):
            parser.error('Case offers or their task/DR provenance changed; regenerate offers')
    cfg=config();s=Scales();factor=.1 if args.scenario=='S2' else 1.
    data=transform_inputs(consortium_inputs(factor,offer_path=offer_path,
        task_samples_path=task_path,deadline=deadline),
        {k:v for k,v in changes.items() if k not in {'task_load_factor','deadline_period','risk_limit_fraction','active_consortia','inactive_center_policy'}})
    if global_risk_limit is not None:
        data['risk_limit_tasks']=global_risk_limit
    if active_members is not None:
        data=select_active_consortia(data,active_members,inactive_center_policy=inactive_policy)
    if args.validate_only:
        print(f'VALIDATED: scenario={args.scenario}, active={sorted(data["consortia"])}, task={task_path.name}, DR={dr_path.name}, offer={offer_path.name}',flush=True)
        return
    LOGS.mkdir(parents=True,exist_ok=True)
    write_json(RESULTS/f'{tag}_status.json',dict(scenario=args.scenario,stage='RUNNING',exports_complete=False))
    progress=Progress(4,tag)
    effective_bandwidth=factor*float(changes.get('bandwidth_factor',1.))
    progress.step(f'共同输入已读取，实际带宽系数 {effective_bandwidth:g}')
    # Native solver output also covers presolve, root relaxation and SCED,
    # where a MIP-only callback cannot provide a continuous visible status.
    with gp.Env(params={'OutputFlag':1}) as env,gp.Model(tag,env=env) as m:
        m.Params.TimeLimit=args.time_limit or cfg['single_solve_seconds'];m.Params.Threads=args.threads or cfg['threads'];m.Params.MIPGap=cfg['mip_relative_gap']
        m.Params.MIPFocus=args.mip_focus
        m.Params.FeasibilityTol=1e-9
        m.Params.LogFile=str(LOGS/f'{tag}.log')
        result=build_joint(m,data,s);m.update()
        progress.step(f'{m.NumVars} 变量，{m.NumConstrs} 约束')
        if args.mip_start is not None:
            m.read(str(args.mip_start))
            print(f'[{tag}] 已加载候选 MIP start {args.mip_start.name}，SHA256 {sha256(args.mip_start)}；求解器将独立检验其可行性',flush=True)
        last=[time.monotonic()]
        def callback(model,where):
            if where==GRB.Callback.MIP and time.monotonic()-last[0]>15:
                print(f'[{tag}] 用时 {model.cbGet(GRB.Callback.RUNTIME):.1f}s，界 {model.cbGet(GRB.Callback.MIP_OBJBND):.7g}，目标 {model.cbGet(GRB.Callback.MIP_OBJBST):.7g}',flush=True);last[0]=time.monotonic()
        m.optimize(callback)
        status=dict(scenario=args.scenario,run_id=tag,input_case_id=case_id,sensitivity_changes=changes,
                    active_consortia=data.get('active_consortia',sorted(data['consortia'])),
                    inactive_center_policy=inactive_policy,
                    bandwidth_factor=effective_bandwidth,solver_status=m.Status,sol_count=m.SolCount,
                    time_limit_s=m.Params.TimeLimit,
                    mip_focus=args.mip_focus,
                    SCUC_runtime_s=m.Runtime,variables=m.NumVars,constraints=m.NumConstrs,
                    offer_file=offer_path.name,offer_sha256=sha256(offer_path),
                    task_samples_file=str(task_path.relative_to(RESULTS)),task_samples_sha256=sha256(task_path),
                    dr_metrics_file=str(dr_path.relative_to(RESULTS)),dr_metrics_sha256=sha256(dr_path),
                    calibrated_generators_sha256=sha256(RESULTS/'calibrated_generator_candidates.json'),
                    global_CVaR_limit_tasks=global_risk_limit,
                    risk_manifest_sha256=risk_manifest_sha256,
                    mip_start_file=str(args.mip_start) if args.mip_start else None,
                    mip_start_sha256=sha256(args.mip_start) if args.mip_start else None,
                    exports_complete=False)
        write_json(RESULTS/f'{tag}_status.json',status)
        progress.step(f'SCUC 状态 {m.Status}，可行解数 {m.SolCount}')
        if not m.SolCount:
            status['next_action']='DIAGNOSE_INFEASIBILITY' if m.Status==GRB.INFEASIBLE else 'REVIEW_SOLVE_LIMIT_BEFORE_RETRY'
            write_json(RESULTS/f'{tag}_status.json',status)
            if m.Status==GRB.INFEASIBLE and not args.skip_iis:
                m.Params.TimeLimit=60;m.computeIIS();m.write(str(LOGS/f'{tag}.ilp'))
            elif m.Status==GRB.INFEASIBLE:
                status['iis_skipped']=True
                write_json(RESULTS/f'{tag}_status.json',status)
            return
        status.update(objective_CNY=m.ObjVal*s.money_CNY,best_bound_CNY=m.ObjBound*s.money_CNY,gap=m.MIPGap)
        # Persist the solver certificate before any arrival audit or lengthy
        # fixed-integer SCED so an interrupted diagnostic retains its bound.
        write_json(RESULTS/f'{tag}_status.json',status)
        if args.bound_only:
            m.write(str(LOGS/f'{tag}_incumbent.sol'))
            status.update(result_quality='BOUND_ONLY_DIAGNOSTIC',
                          next_action='COMPARE_SCED_FROM_AN_EARLIER_AUDITED_RUN',
                          exports_complete=False)
            write_json(RESULTS/f'{tag}_status.json',status)
            progress.step(f'仅保存SCUC界与整数可行解，gap={m.MIPGap:.4%}；不重算SCED')
            return
        try:
            migration_rows=audit_arrivals(result['communication'])
        except ValueError as exc:
            status.update(validation_error=str(exc),next_action='REPAIR_ARRIVAL_DISJUNCTION',exports_complete=False)
            write_json(RESULTS/f'{tag}_status.json',status)
            raise
        write_csv(RESULTS/f'{tag}_migration.csv',migration_rows)
        m.write(str(LOGS/f'{tag}_incumbent.sol'))
        bounded=(m.Status==GRB.TIME_LIMIT and args.export_time_limited_incumbent)
        if m.Status!=GRB.OPTIMAL and not bounded:
            status['next_action']='REVIEW_SOLVE_LIMIT_BEFORE_RETRY'
            write_json(RESULTS/f'{tag}_status.json',status);return
        status['result_quality']='BOUNDED_FEASIBLE' if bounded else 'MIP_GAP_TARGET_MET'
        try:
            lp=fixed_integer_dispatch(m,time_limit=cfg['single_solve_seconds'])
        except RuntimeError as exc:
            status.update(SCED_error=str(exc),next_action='REVIEW_SOLVE_LIMIT_BEFORE_RETRY')
            write_json(RESULTS/f'{tag}_status.json',status)
            raise
        objective_difference_CNY=(lp.ObjVal-m.ObjVal)*s.money_CNY
        status['SCUC_SCED_objective_difference_CNY']=objective_difference_CNY
        tolerance_CNY=max(1.0,1e-6*abs(m.ObjVal*s.money_CNY))
        sced_objective_CNY=lp.ObjVal*s.money_CNY
        best_bound_CNY=m.ObjBound*s.money_CNY
        # A fixed-integer LP can improve a time-limited MIP incumbent by
        # reoptimizing its continuous variables. It remains a feasible upper
        # bound if it is no worse than the incumbent and no lower than the
        # original MIP lower bound (up to numerical tolerance).
        if (objective_difference_CNY>tolerance_CNY or
                sced_objective_CNY<best_bound_CNY-tolerance_CNY):
            status.update(result_quality='QUARANTINED_OBJECTIVE_MISMATCH',exports_complete=False,
                          next_action='INVESTIGATE_FIXED_INTEGER_OBJECTIVE_MISMATCH')
            write_json(RESULTS/f'{tag}_status.json',status)
            lp.dispose()
            raise RuntimeError(f'{tag}: fixed-integer SCED objective {sced_objective_CNY:.2f} CNY '
                               f'is outside the SCUC bounds [{best_bound_CNY:.2f}, '
                               f'{m.ObjVal*s.money_CNY:.2f}] CNY; no priced result is released')
        status.update(SCED_runtime_s=lp.Runtime,SCED_objective_CNY=sced_objective_CNY,
                      SCED_improvement_over_SCUC_incumbent_CNY=max(0.,-objective_difference_CNY),
                      SCED_gap_from_SCUC_bound=max(0.,sced_objective_CNY-best_bound_CNY)/max(abs(sced_objective_CNY),1.),
                      SCED_status=lp.Status,SCED_constraint_violation=lp.ConstrVio,
                      SCED_bound_violation=lp.BoundVio)
        lp.write(str(LOGS/f'{tag}_SCED.sol'))
        # Report priced LP quantities; original MIP continuous solution may differ.
        def value(expr):
            if isinstance(expr,(float,int)):return expr
            if isinstance(expr,gp.Var):return lp.getVarByName(expr.VarName).X
            return expr.getConstant()+sum(expr.getCoeff(i)*lp.getVarByName(expr.getVar(i).VarName).X for i in range(expr.size()))
        export=Progress(9,f'{tag} SCED结果写入')
        write_csv(RESULTS/f'{tag}_migration.csv',audit_arrivals(result['communication'],variable_value=value))
        export.step('SCED迁移到达区间独立复核')
        write_csv(RESULTS/f'{tag}_reserve.csv',[dict(consortium=mname,t=t,quantity_MW=value(expr)*s.power_MW) for (mname,t),expr in result['reserve'].items()],
                  fields=['consortium','t','quantity_MW'])
        export.step('联合体备用中标量')
        write_csv(RESULTS/f'{tag}_prices.csv',[dict(region=a,t=t,direction=direction,price_CNY_MWh=s.marginal_price(lp.getConstrByName(f'reserve_{direction}_{a}_{t}').Pi)) for a in [1,2,3] for t in range(96) for direction in ['up','down']])
        export.step('恢复单位后的备用价格')
        write_csv(RESULTS/f'{tag}_awards.csv',[dict(offer=j,**data['dc_offers'][j],quantity_MW=lp.getVarByName(v.VarName).X*s.power_MW) for j,v in result['awards'].items()],
                  fields=['offer','consortium','source','destination','t','capacity_MW','price','quantity_MW'])
        export.step('逐档中标及报价')
        write_csv(RESULTS/f'{tag}_dispatch.csv',[dict(generator=g.name,t=t,**{k:lp.getVarByName(result['uc'][k][g.name,t].VarName).X*s.power_MW for k in ['power','up','down','paired']}) for g in data['generators'] for t in range(96)])
        export.step('机组出力和直接/配套备用')
        write_csv(RESULTS/f'{tag}_task_trajectory.csv',[dict(center=u,t=t,sample=e,
            power_MW=value(result['tasks']['power'][u,t,e])*s.power_MW,
            baseline_power_MW=value(result['baseline_power'][u,t,e])*s.power_MW,
            processed_tasks=value(result['tasks']['service'][u,t,e])*s.tasks,
            remaining_N_tasks=value(result['tasks']['rN'][u,t,e])*s.tasks,
            remaining_M_tasks=value(result['tasks']['rM'][u,t,e])*s.tasks,
            inflight_tasks=value(result['tasks']['inflight'][u,t,e])*s.tasks)
            for u in data['centers'] for t in range(96) for e in data['samples']])
        export.step('全部任务样本的处理、存量及功率')
        write_csv(RESULTS/f'{tag}_deadline_losses.csv',[dict(center=u,sample=e,loss_tasks=value(expr)*s.tasks) for (u,e),expr in result['tasks']['loss'].items()])
        export.step('实际截止损失，供独立复算CVaR')
        write_csv(RESULTS/f'{tag}_recourse.csv',[dict(generator=g,t=t,sample=e,state=state,
            delta_MW=value(expr)*s.power_MW,
            wind_participation=value(result['network']['mu'][g,t]),
            base_power_MW=value(result['uc']['power'][g,t])*s.power_MW,
            on=value(result['uc']['on'][g,t]))
            for (g,t,e,state),expr in result['network']['delta'].items()])
        export.step('全样本两状态机组调整与风电分担，供物理及真实成本复核')
        write_csv(RESULTS/f'{tag}_attribution.csv',[dict(source=key[0],destination=key[1],
            departure=key[2],arrival=key[3],service_period=key[-2],sample=key[-1],
            assigned_tasks=value(expr)*s.tasks) for key,expr in result['attribution'].items()],
            fields=['source','destination','departure','arrival','service_period','sample','assigned_tasks'])
        export.step('迁移任务与源端服务时段容量归属')
        status['export_sha256']={suffix:sha256(RESULTS/f'{tag}_{suffix}.csv') for suffix in
            ['migration','reserve','prices','awards','dispatch','task_trajectory','deadline_losses','recourse','attribution']}
        status['exports_complete']=True
        write_json(RESULTS/f'{tag}_status.json',status);lp.dispose()
        progress.step('保存 SCED 价格和连续出清量；成员真实成本仍需复算')


if __name__=='__main__':main()
