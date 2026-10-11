"""Generate externally fixed incremental offers from feasible pool plans."""
import argparse,json,time,itertools,math,re
import pandas as pd
import gurobipy as gp
from gurobipy import GRB
from .common import ROOT,RESULTS,Progress,Budget,write_csv,write_json,sha256,config
from .communication import Link,add_communication,audit_arrivals
from .task_queue import add_task_queues
from .attribution import add_attribution
from .scaling import Scales
from .task_load_case import task_samples_for_factor
from .deadline_case import task_samples_for_deadline
from .risk_case import risk_limits_for_fraction


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--run-id',help='Separate offer prefix for a sensitivity run')
    parser.add_argument('--migration-energy-factor',type=float,default=1.)
    parser.add_argument('--task-load-factor',type=float,help='Use an audited task-load sample and its revalued DR outside option')
    parser.add_argument('--deadline-period',type=int,help='Use an audited deadline sample and its revalued DR outside option')
    parser.add_argument('--risk-limit-fraction',type=float,help='Use an audited absolute CVaR task-loss budget and revalued DR option')
    parser.add_argument('--validate-only',action='store_true',help='Check input provenance without starting offer solves')
    args=parser.parse_args()
    if args.run_id and not re.fullmatch(r'[A-Za-z0-9_-]+',args.run_id):parser.error('Invalid run id')
    if not math.isfinite(args.migration_energy_factor) or args.migration_energy_factor<0:
        parser.error('Migration energy factor must be finite and nonnegative')
    if args.migration_energy_factor!=1. and not args.run_id:
        parser.error('A changed migration-energy factor requires --run-id')
    if args.task_load_factor is not None and not args.run_id:
        parser.error('A task-load case requires --run-id')
    if args.deadline_period is not None and not args.run_id:
        parser.error('A deadline case requires --run-id')
    if args.risk_limit_fraction is not None and not args.run_id:
        parser.error('A CVaR risk-limit case requires --run-id')
    if sum(v is not None for v in (args.task_load_factor,args.deadline_period,args.risk_limit_fraction))>1:
        parser.error('Combined task-load, deadline and CVaR changes need a separately prepared joint case')
    task_path=(task_samples_for_factor(args.task_load_factor) if args.task_load_factor is not None
               else task_samples_for_deadline(args.deadline_period) if args.deadline_period is not None
               else RESULTS/'task_samples.csv')
    deadline=args.deadline_period if args.deadline_period is not None else 95
    global_risk_limit,pool_risk_limits=(risk_limits_for_fraction(args.risk_limit_fraction)
        if args.risk_limit_fraction is not None else (None,None))
    risk_manifest_sha256=(sha256(RESULTS/'risk_limit_cases.csv')
        if args.risk_limit_fraction is not None else None)
    dr_path=RESULTS/(f'{args.run_id}_DR_pool_metrics.csv' if any(v is not None for v in (args.task_load_factor,args.deadline_period,args.risk_limit_fraction))
                     else 'DR_pool_metrics.csv')
    if any(v is not None for v in (args.task_load_factor,args.deadline_period,args.risk_limit_fraction)):
        dr_status_path=RESULTS/f'{args.run_id}_DR_pool_status.json'
        if not dr_status_path.is_file() or not dr_path.is_file():
            parser.error('Run this task-load case DR outside option before DCO offer valuation')
        dr_status=json.loads(dr_status_path.read_text(encoding='utf-8'))
        if (dr_status.get('status')!='COMPLETE'
                or dr_status.get('task_load_factor')!=args.task_load_factor
                or dr_status.get('deadline_period')!=args.deadline_period
                or dr_status.get('risk_limit_fraction')!=args.risk_limit_fraction
                or dr_status.get('global_CVaR_limit_tasks')!=global_risk_limit
                or dr_status.get('risk_manifest_sha256')!=risk_manifest_sha256
                or dr_status.get('task_samples_sha256')!=sha256(task_path)
                or dr_status.get('metrics_sha256')!=sha256(dr_path)
                or dr_status.get('centers_sha256')!=sha256(RESULTS/'centers.csv')):
            parser.error('Task-load DR outside option or its source inputs changed')
    if args.validate_only:
        print(f'VALIDATED: task={task_path.name}, DR={dr_path.name}, deadline={deadline}, load={args.task_load_factor or 1:g}, CVaR limit={global_risk_limit}, energy={args.migration_energy_factor:g}',flush=True)
        return
    offer_path=RESULTS/(f'{args.run_id}_DCO_offer_candidates.csv' if args.run_id else 'DCO_offer_candidates.csv')
    attempts_path=RESULTS/(f'{args.run_id}_DCO_offer_attempts.csv' if args.run_id else 'DCO_offer_attempts.csv')
    if args.run_id:
        write_json(RESULTS/f'{args.run_id}_offer_generation_status.json',dict(
            run_id=args.run_id,status='RUNNING',migration_energy_factor=args.migration_energy_factor,
            task_load_factor=args.task_load_factor,deadline_period=args.deadline_period,
            risk_limit_fraction=args.risk_limit_fraction,global_CVaR_limit_tasks=global_risk_limit,
            risk_manifest_sha256=risk_manifest_sha256,
            task_samples_file=str(task_path.relative_to(RESULTS)),
            dr_metrics_file=str(dr_path.relative_to(RESULTS))))
    cfg=config();s=Scales();cs=pd.read_csv(RESULTS/'centers.csv');sp=pd.read_csv(task_path)
    dr=pd.read_csv(dr_path).set_index('consortium')
    periods=list(range(40,48));E=sorted(sp['sample'].unique());out=[];attempts=[];times=[];budget=Budget()
    total_candidates=sum(3*len(group[group.role=='source'])*len(group[group.role=='destination'])*len(periods)
                         for _,group in cs.groupby('consortium',sort=True))
    progress=Progress(total_candidates,f'{args.run_id or "基准"}DCO可行报价')
    # Legacy task-based migration cost is only a synthetic calibration anchor.
    # At 0.6 CNY/kWh and 1 GB/task, 0.0015 CNY/task => 0.00125 kWh/GB per end.
    for consortium,centers in cs.groupby('consortium',sort=True):
        sources=centers[centers.role=='source'].center.tolist();dest=centers[centers.role=='destination'].center.tolist()
        paths=list(itertools.product(sources,dest));names=set(centers.center);sample=sp[sp.center.isin(names)]
        candidates=[(u,v,t) for tier in range(3) for u,v in paths for t in periods]
        with gp.Env(params={'OutputFlag':0}) as env,gp.Model(f'offers_{consortium}',env=env) as m:
            m.Params.TimeLimit=cfg['single_solve_seconds'];m.Params.Threads=cfg['threads'];m.Params.MIPGap=1e-6
            energy=.00125*args.migration_energy_factor
            links=[Link(u,v,80000.,1.,1000.,energy,energy) for u,v in paths]
            com=add_communication(m,links,[38,39],s)
            center_data={r.center:dict(alpha_MWh_per_task=r.alpha_MWh_per_task,fixed_power_MW=r.fixed_power_MW) for _,r in centers.iterrows()}
            pool_risk_limit=(pool_risk_limits[consortium] if pool_risk_limits is not None else 0.)
            tasks=add_task_queues(m,center_data,96,E,
                {(r.center,int(r['sample'])):r.batch_tasks/s.tasks for _,r in sample[sample.t==0].iterrows()},
                {(r.center,t):s.service(r.max_rate_tasks_per_h) for _,r in centers.iterrows() for t in range(96)},
                com['migration'],s,deadline,migration_power=com['power'],confidence=.9,
                risk_limit=pool_risk_limit/s.tasks)
            base={(r.center,int(r.t),int(r['sample'])):s.service(r.baseline_rate_tasks_per_h) for _,r in sample.iterrows()}
            allocations,_=add_attribution(m,com['migration'],{u:periods for u in sources},E,com['migration'],base,tasks['service'],arrival_period={b:b[3] for b in com['migration']})
            target=m.addVars([(u,v,t) for u,v in paths for t in periods],lb=0,ub=0,name='fixed_offer_target')
            for u,v in paths:
                for t in periods:
                    for e in E:
                        amount=gp.quicksum(x for b,x in allocations.items() if b[0]==u and b[1]==v and b[-2:]==(t,e))
                        m.addConstr(target[u,v,t]<=s.power_from_service(amount,center_data[u]['alpha_MWh_per_task']))
            for u in sources:
                for t in periods:
                    for e in E:
                        basepower=s.power_from_service(base[u,t,e],center_data[u]['alpha_MWh_per_task'])+center_data[u]['fixed_power_MW']/s.power_MW
                        m.addConstr(gp.quicksum(target[u,v,t] for v in dest)<=basepower-tasks['power'][u,t,e])
            migration_cost=gp.quicksum(com['power'].values())*s.power_MW*s.dt_h*1000*.6
            risk_cost=tasks['cvar']*s.tasks*.00005
            m.setObjective((migration_cost+risk_cost)/s.money_CNY)
            previous_cost=0.;accepted=[]
            for index,key in enumerate(candidates):
                budget.check(total_candidates-len(attempts),times)
                started=time.monotonic();var=target[key];m.update();old=var.LB
                var.LB=var.UB=old+2/s.power_MW;m.optimize()
                duration=time.monotonic()-started;times.append(duration)
                status=m.Status
                if status==GRB.OPTIMAL:
                    audit_arrivals(com)
                    cost=migration_cost.getValue()+risk_cost.getValue()
                    accepted.append(dict(consortium=consortium,source=key[0],destination=key[1],t=key[2],
                        capacity_MW=2.,increment_cost_CNY=cost-previous_cost,cumulative_cost_CNY=cost,
                        runtime_s=duration,sequence=len(accepted)+1))
                    previous_cost=cost
                elif status==GRB.INFEASIBLE:
                    var.LB=var.UB=old
                else:raise RuntimeError(f'Offer solve interrupted/status {status}; do not treat as infeasible')
                attempts.append(dict(consortium=consortium,attempt=index+1,source=key[0],destination=key[1],t=key[2],status=status,runtime_s=duration))
                progress.step(f'{consortium} {key}, 状态 {status}，本组已接受 {len(accepted)} 档')
            volume=sum(r['capacity_MW']*s.dt_h for r in accepted)
            maximum=0.
            for row in accepted:
                weight=row['capacity_MW']*s.dt_h/volume
                opportunity=weight*dr.loc[consortium].income_nominal_CNY
                raw=(row['increment_cost_CNY']+opportunity)/(row['capacity_MW']*s.dt_h)
                maximum=max(maximum,raw,0.)
                row.update(opportunity_weight=weight,opportunity_CNY=opportunity,raw_price_CNY_MWh=raw,
                           price=maximum,parameter_basis=f'research: bandwidth 80000 GB/h, 1 GB/task, 1000 km, {energy:g} kWh/GB/end, 0.6 CNY/kWh, kappa 0.00005 CNY/task, pool CVaR limit {pool_risk_limit:g} tasks, task load factor {args.task_load_factor or 1:g}, deadline {deadline}')
            out.extend(accepted)
            write_csv(offer_path,out);write_csv(attempts_path,attempts)
    if args.run_id:
        write_json(RESULTS/f'{args.run_id}_offer_generation_status.json',dict(
            run_id=args.run_id,status='COMPLETE',migration_energy_factor=args.migration_energy_factor,
            offers=len(out),attempts=len(attempts),offer_sha256=sha256(offer_path),
            task_load_factor=args.task_load_factor,deadline_period=args.deadline_period,
            risk_limit_fraction=args.risk_limit_fraction,global_CVaR_limit_tasks=global_risk_limit,
            risk_manifest_sha256=risk_manifest_sha256,
            task_samples_file=str(task_path.relative_to(RESULTS)),task_samples_sha256=sha256(task_path),
            centers_sha256=sha256(RESULTS/'centers.csv'),
            dr_metrics_file=str(dr_path.relative_to(RESULTS)),dr_metrics_sha256=sha256(dr_path)))


if __name__=='__main__':main()
