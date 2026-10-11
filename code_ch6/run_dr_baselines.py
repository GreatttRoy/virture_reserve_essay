"""Optimize three actual-input member-pool DR outside options, before network check."""
import argparse,json,time,re
import pandas as pd
import gurobipy as gp
from gurobipy import GRB
from .common import ROOT,RESULTS,LOGS,config,Progress,Budget,write_csv,write_json,sha256
from .task_load_case import task_samples_for_factor
from .deadline_case import task_samples_for_deadline
from .risk_case import risk_limits_for_fraction
from .demand_response import build_dr
from .scaling import Scales


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--run-id',help='Separate prefix for a sensitivity case')
    parser.add_argument('--task-load-factor',type=float)
    parser.add_argument('--deadline-period',type=int)
    parser.add_argument('--risk-limit-fraction',type=float,help='CVaR task-loss budget as fraction of nominal batch')
    args=parser.parse_args()
    axes=sum(v is not None for v in (args.task_load_factor,args.deadline_period,args.risk_limit_fraction))
    if (args.run_id is None and axes) or (args.run_id is not None and axes!=1):
        parser.error('Case --run-id requires exactly one sensitivity axis')
    if args.run_id and (not re.fullmatch(r'[A-Za-z0-9_-]+',args.run_id)
                        or args.run_id in {'S0','S1','S2','S3'}):
        parser.error('Invalid task-load run id')
    sample_path=(task_samples_for_factor(args.task_load_factor) if args.task_load_factor is not None
                 else task_samples_for_deadline(args.deadline_period) if args.deadline_period is not None
                 else RESULTS/'task_samples.csv')
    deadline=args.deadline_period if args.deadline_period is not None else 95
    global_risk_limit,pool_risk_limits=(risk_limits_for_fraction(args.risk_limit_fraction)
        if args.risk_limit_fraction is not None else (None,None))
    risk_manifest_sha256=(sha256(RESULTS/'risk_limit_cases.csv')
        if args.risk_limit_fraction is not None else None)
    prefix=f'{args.run_id}_' if args.run_id else ''
    cfg=config();s=Scales();settings=json.loads((ROOT/'code_ch6/market_research_settings.json').read_text())
    centers=pd.read_csv(RESULTS/'centers.csv')
    samples=pd.read_csv(sample_path);E=sorted(samples['sample'].unique())
    if args.run_id:
        write_json(RESULTS/f'{prefix}DR_pool_status.json',dict(run_id=args.run_id,status='RUNNING',
            task_load_factor=args.task_load_factor,deadline_period=args.deadline_period,
            risk_limit_fraction=args.risk_limit_fraction,global_CVaR_limit_tasks=global_risk_limit,
            risk_manifest_sha256=risk_manifest_sha256,
            task_samples_file=str(sample_path.relative_to(RESULTS)),
            task_samples_sha256=sha256(sample_path),centers_sha256=sha256(RESULTS/'centers.csv')))
    progress=Progress(3,'三联合体DR外部机会');budget=Budget(cfg['batch_seconds']);times=[];metrics=[];trajectory=[]
    for consortium,cs in centers.groupby('consortium',sort=True):
        budget.check(3-len(metrics),times);started=time.monotonic()
        names=set(cs.center);sp=samples[samples.center.isin(names)]
        nominal=sp[sp['sample']==0].merge(cs[['center','alpha_MWh_per_task','fixed_power_MW']],on='center',validate='many_to_one')
        mean=(nominal.fixed_power_MW+nominal.alpha_MWh_per_task*nominal.baseline_rate_tasks_per_h).sum()/96
        cap=settings['DR_pool_cap_fraction_of_mean_baseline']*mean
        risk_limit=(pool_risk_limits[consortium] if pool_risk_limits is not None
                    else settings['risk_limit_tasks'])
        data=dict(periods=96,samples=E,
            centers={r.center:dict(alpha_MWh_per_task=r.alpha_MWh_per_task,fixed_power_MW=r.fixed_power_MW) for _,r in cs.iterrows()},
            batch_tasks={(r.center,int(r['sample'])):r.batch_tasks for _,r in sp[sp.t==0].iterrows()},
            capacity_tasks_h={(r.center,t):r.max_rate_tasks_per_h for _,r in cs.iterrows() for t in range(96)},
            baseline_rate_tasks_h={(r.center,int(r.t),int(r['sample'])):r.baseline_rate_tasks_per_h for _,r in sp.iterrows()},
            deadline=deadline,confidence=cfg['cvar_confidence'],risk_limit_tasks=risk_limit,
            down_cap_MW={t:cap for t in range(96)},up_cap_MW={t:cap for t in range(96)},
            down_price={(u,t):(settings['DR_down_price_CNY_MWh'] if t in settings['DR_paid_periods'] else 0.) for u in names for t in range(96)},
            up_price={(u,t):settings['DR_up_price_CNY_MWh'] for u in names for t in range(96)})
        with gp.Env(params={'OutputFlag':0}) as env,gp.Model(f'DR_{consortium}',env=env) as m:
            m.Params.TimeLimit=cfg['single_solve_seconds'];m.Params.Threads=cfg['threads'];m.Params.MIPGap=cfg['mip_relative_gap']
            m.Params.LogFile=str(LOGS/f'{prefix}DR_{consortium}.log')
            result=build_dr(m,data,s)
            # Revenue first, then smallest physical adjustments among optimal plans.
            # No epsilon weight can trade off income against arbitrary smoothing.
            m.setObjectiveN(-result['revenue'][0],0,priority=2,abstol=1e-8,reltol=0)
            m.setObjectiveN(gp.quicksum(result['down'].values())+gp.quicksum(result['up'].values()),1,priority=1,abstol=1e-8,reltol=0)
            last=[time.monotonic()]
            def callback(model,where):
                if time.monotonic()-last[0]>15 and where==GRB.Callback.MIP:
                    print(f'[{consortium}] 求解中，用时 {model.cbGet(GRB.Callback.RUNTIME):.1f}s',flush=True);last[0]=time.monotonic()
            m.optimize(callback)
            if m.Status!=GRB.OPTIMAL:
                failure=dict(consortium=consortium,solver_status=m.Status,sol_count=m.SolCount,
                             task_samples_file=str(sample_path.relative_to(RESULTS)),
                             task_samples_sha256=sha256(sample_path))
                write_json(RESULTS/f'{prefix}DR_baseline_failure.json',failure)
                if args.run_id:
                    write_json(RESULTS/f'{prefix}DR_pool_status.json',dict(run_id=args.run_id,status='FAILED',
                        task_load_factor=args.task_load_factor,deadline_period=args.deadline_period,
                        risk_limit_fraction=args.risk_limit_fraction,global_CVaR_limit_tasks=global_risk_limit,
                        risk_manifest_sha256=risk_manifest_sha256,**failure))
                progress.step(f'{consortium} 求解失败，状态 {m.Status}，可行解 {m.SolCount}')
                raise RuntimeError('DR outside option not solved to required status')
            income=result['revenue'][0].getValue()*s.money_CNY
            metrics.append(dict(consortium=consortium,income_nominal_CNY=income,pool_cap_MW=cap,
                risk_limit_tasks=risk_limit,
                compensation_CNY_MWh=settings['DR_down_price_CNY_MWh'],event_duration_h=len(settings['DR_paid_periods'])*s.dt_h,
                runtime_s=m.Runtime,source='research_scenario',status='POOL_OPTIMUM_NETWORK_NOT_YET_CHECKED'))
            def value(expr):
                if isinstance(expr,(int,float)):return float(expr)
                if isinstance(expr,gp.Var):return expr.X
                return expr.getValue()
            for u in names:
                for t in range(96):
                    for e in E:
                        trajectory.append(dict(consortium=consortium,center=u,t=t,sample=e,
                            power_MW=value(result['tasks']['power'][u,t,e])*s.power_MW,
                            DR_down_MW=result['down'][u,t,e].X*s.power_MW,
                            DR_up_MW=result['up'][u,t,e].X*s.power_MW))
        times.append(time.monotonic()-started);progress.step(f'{consortium} 名义最优收益 {income:.2f} 元')
    metrics_path=RESULTS/f'{prefix}DR_pool_metrics.csv';trajectory_path=RESULTS/f'{prefix}DR_pool_trajectory.csv'
    write_csv(metrics_path,metrics);write_csv(trajectory_path,trajectory)
    if args.run_id:
        for path in (metrics_path,trajectory_path):
            path.write_bytes(path.read_bytes().replace(b'\r\n',b'\n'))
    write_json(RESULTS/f'{prefix}DR_pool_settings.json',settings)
    if args.run_id:
        write_json(RESULTS/f'{prefix}DR_pool_status.json',dict(run_id=args.run_id,status='COMPLETE',
            task_load_factor=args.task_load_factor,deadline_period=args.deadline_period,
            risk_limit_fraction=args.risk_limit_fraction,global_CVaR_limit_tasks=global_risk_limit,
            risk_manifest_sha256=risk_manifest_sha256,
            task_samples_file=str(sample_path.relative_to(RESULTS)),
            task_samples_sha256=sha256(sample_path),centers_sha256=sha256(RESULTS/'centers.csv'),
            metrics_sha256=sha256(metrics_path),trajectory_sha256=sha256(trajectory_path)))


if __name__=='__main__':main()
