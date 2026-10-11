"""Endogenous no-migration S1: DR, normalized SCUC and robust network clear together."""
import argparse
import json
import re
import time
from pathlib import Path

import gurobipy as gp
import pandas as pd
from gurobipy import GRB

from .calibrate_baseline import inputs
from .common import LOGS, RESULTS, ROOT, Progress, sha256, write_csv, write_json
from .demand_response import build_dr
from .robust_network import add_robust_network
from .scaling import fixed_integer_dispatch
from .unit_commitment import Generator, add_unit_commitment


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--time-limit',type=float,default=180)
    parser.add_argument('--threads',type=int,default=4)
    parser.add_argument('--lp-method',type=int,choices=(-1,0,1,2,3),default=-1,
                        help='Gurobi root LP Method; 1 is dual simplex')
    parser.add_argument('--reserve-demand-factor',type=float,default=1.,
                        help='Scale only region-3 upward reserve demand; baseline is 35 MW')
    parser.add_argument('--sced-method',type=int,choices=(-1,0,1,2,3),default=-1)
    parser.add_argument('--sced-time-limit',type=float,default=180.)
    parser.add_argument('--run-id',default='S1_joint_DR')
    args=parser.parse_args()
    if (args.time_limit<=0 or args.sced_time_limit<=0 or args.threads<1
            or args.reserve_demand_factor<=0):
        parser.error('Positive time limits, thread count and reserve factor required')
    if not re.fullmatch(r'S1_[A-Za-z0-9_-]+',args.run_id):
        parser.error('run-id must start with S1_ and contain only letters, digits, _ or -')
    tag=args.run_id
    reserved=[RESULTS/f'{tag}_{suffix}' for suffix in
              ('status.json','DR_trajectory.csv','prices.csv','dispatch.csv',
               'robust_recourse.csv')]
    reserved.append(LOGS/f'{tag}.log')
    existing=[str(path) for path in reserved if path.exists()]
    if existing:
        parser.error(f'run-id already has outputs; choose a new --run-id: {existing}')
    progress=Progress(6,tag)
    settings_path=ROOT/'code_ch6/market_research_settings.json'
    settings=json.loads(settings_path.read_text(encoding='utf-8'))
    centers_path=RESULTS/'centers.csv';samples_path=RESULTS/'task_samples.csv'
    generator_path=RESULTS/'calibrated_generator_candidates.json'
    bus_path=RESULTS/'network_buses.csv'
    start_path=RESULTS/'baseline_calibration_dispatch.csv'
    centers=pd.read_csv(centers_path);samples=pd.read_csv(samples_path)
    bus=pd.read_csv(bus_path)
    s,_,regions,ptdf,limits,_,forecast,errors,E=inputs(samples_path)
    gens=[Generator(**{**g,'energy_segments':tuple(tuple(v) for v in g['energy_segments'])})
          for g in json.loads(generator_path.read_text(encoding='utf-8'))]
    input_files=[centers_path,samples_path,generator_path,bus_path,
                 RESULTS/'network_branches.csv',RESULTS/'network_ptdf.csv',
                 RESULTS/'wind_box.csv',settings_path,start_path]
    provenance={p.name:sha256(p) for p in input_files}
    model_sources=[Path(__file__),ROOT/'code_ch6/demand_response.py',
                   ROOT/'code_ch6/task_queue.py',ROOT/'code_ch6/unit_commitment.py',
                   ROOT/'code_ch6/robust_network.py',ROOT/'code_ch6/scaling.py']
    source_provenance={p.name:sha256(p) for p in model_sources}
    progress.step('读取三资源池、校准机组、21个任务样本与风电盒')
    LOGS.mkdir(parents=True,exist_ok=True)
    with gp.Env(params={'OutputFlag':1}) as env,gp.Model(tag,env=env) as m:
        m.Params.TimeLimit=args.time_limit;m.Params.Threads=args.threads;m.Params.MIPGap=.001
        m.Params.Method=args.lp_method
        m.Params.FeasibilityTol=1e-9;m.Params.LogFile=str(LOGS/f'{tag}.log')
        uc,uc_cost,_=add_unit_commitment(m,gens,96,s)
        for g in gens:
            for t in range(96):
                uc['paired'][g.name,t].UB=0
        dr_models={};owner={}
        for consortium,group in centers.groupby('consortium',sort=True):
            names=set(group.center)
            sp=samples[samples.center.isin(names)]
            nominal=sp[sp['sample']==0].merge(
                group[['center','alpha_MWh_per_task','fixed_power_MW']],
                on='center',validate='many_to_one')
            mean=(nominal.fixed_power_MW+nominal.alpha_MWh_per_task*
                  nominal.baseline_rate_tasks_per_h).sum()/96
            cap=settings['DR_pool_cap_fraction_of_mean_baseline']*mean
            data=dict(periods=96,samples=E,
                centers={r.center:dict(alpha_MWh_per_task=r.alpha_MWh_per_task,
                                       fixed_power_MW=r.fixed_power_MW) for _,r in group.iterrows()},
                batch_tasks={(r.center,int(r['sample'])):r.batch_tasks
                             for _,r in sp[sp.t==0].iterrows()},
                capacity_tasks_h={(r.center,t):r.max_rate_tasks_per_h
                                  for _,r in group.iterrows() for t in range(96)},
                baseline_rate_tasks_h={(r.center,int(r.t),int(r['sample'])):r.baseline_rate_tasks_per_h
                                       for _,r in sp.iterrows()},
                deadline=95,confidence=.9,risk_limit_tasks=settings['risk_limit_tasks'],
                # Only the declared DR event can earn/produce downward response.
                # Unpaid hours may carry rebound, but cannot provide free cuts.
                down_cap_MW={t:(cap if t in settings['DR_paid_periods'] else 0.)
                             for t in range(96)},
                up_cap_MW={t:cap for t in range(96)},
                down_price={(u,t):(settings['DR_down_price_CNY_MWh']
                              if t in settings['DR_paid_periods'] else 0.)
                            for u in names for t in range(96)},
                up_price={(u,t):settings['DR_up_price_CNY_MWh']
                          for u in names for t in range(96)})
            dr_models[consortium]=(build_dr(m,data,s,prefix=f'S1_{consortium}',set_objective=False),data)
            for u in names:owner[u]=consortium
        progress.step('三资源池DR队列、容量与零截止风险共同入模')
        other={(int(r.bus),t):r.original_other_load_MW/s.power_MW
               for _,r in bus.iterrows() for t in range(96)}
        loads={}
        for n in regions:
            attached=centers[centers.bus==n].center.tolist()
            for t in range(96):
                for e in E:
                    loads[n,t,e,'0']=other[n,t]+gp.quicksum(
                        dr_models[owner[u]][0]['tasks']['power'][u,t,e] for u in attached)
        for t in range(96):
            injection={n:gp.quicksum(uc['power'][g.name,t] for g in gens if g.bus==n)
                       +forecast.get((n,t),0)-loads[n,t,0,'0'] for n in regions}
            m.addConstr(gp.quicksum(injection.values())==0,name=f'S1_nominal_balance_{t}')
            for a in (1,2,3):
                m.addConstr(gp.quicksum(uc['up'][g.name,t] for g in gens if g.region==a)
                            >=(35*args.reserve_demand_factor if a==3 else 5)/s.power_MW,
                            name=f'reserve_up_{a}_{t}')
                m.addConstr(gp.quicksum(uc['down'][g.name,t] for g in gens if g.region==a)
                            >=5/s.power_MW,name=f'reserve_down_{a}_{t}')
            for line,(lo,hi) in limits.items():
                flow=gp.quicksum(ptdf[line,n]*injection[n] for n in regions)
                m.addConstr(flow>=lo/s.power_MW)
                m.addConstr(flow<=hi/s.power_MW)
        robust=add_robust_network(m,gens,uc,96,E,['0'],list(regions),regions,ptdf,
                           {line:(lo/s.power_MW,hi/s.power_MW)
                            for line,(lo,hi) in limits.items()},forecast,errors,loads,s)
        m.setObjective(uc_cost+gp.quicksum(dr['revenue'][0] for dr,_ in dr_models.values()))
        m.update()
        base_dispatch=pd.read_csv(start_path).set_index(['generator','t'])
        for g in gens:
            previous=g.initial_on
            for t in range(96):
                on=int(base_dispatch.loc[(g.name,t),'on'])
                uc['on'][g.name,t].Start=on
                uc['start'][g.name,t].Start=max(0,on-previous)
                uc['stop'][g.name,t].Start=max(0,previous-on)
                previous=on
        for dr,_ in dr_models.values():
            for t in range(96):
                dr['direction'][t].Start=0
        progress.step(f'网络联合采购模型：{m.NumVars}变量、{m.NumConstrs}约束')
        last=[time.monotonic()]
        def callback(model,where):
            if where==GRB.Callback.MIP and time.monotonic()-last[0]>15:
                print(f'[{tag}] 用时{model.cbGet(GRB.Callback.RUNTIME):.1f}s，界'
                      f'{model.cbGet(GRB.Callback.MIP_OBJBND):.6g}，可行目标'
                      f'{model.cbGet(GRB.Callback.MIP_OBJBST):.6g}',flush=True)
                last[0]=time.monotonic()
        m.optimize(callback)
        status=dict(scenario='S1',run_id=tag,scope='Endogenous network-coupled DR procurement',
                    reserve_demand_factor=args.reserve_demand_factor,
                    region3_up_demand_MW=35*args.reserve_demand_factor,
                    sced_method=(args.sced_method if args.sced_method!=-1 else args.lp_method),
                    sced_time_limit_s=args.sced_time_limit,
                    solver_status=m.Status,sol_count=m.SolCount,SCUC_runtime_s=m.Runtime,
                    time_limit_s=args.time_limit,threads=args.threads,lp_method=args.lp_method,
                    variables=m.NumVars,constraints=m.NumConstrs,
                    input_sha256=provenance,model_source_sha256=source_provenance,
                    exports_complete=False)
        if m.SolCount:
            status.update(SCUC_gap=m.MIPGap,SCUC_objective_CNY=m.ObjVal*s.money_CNY,
                          SCUC_best_bound_CNY=m.ObjBound*s.money_CNY,
                          incumbent_DR_compensation_CNY=sum(
                              dr['revenue'][0].getValue() for dr,_ in dr_models.values())*s.money_CNY,
                          incumbent_DR_paid_reduction_MWh=sum(
                              dr['down'][u,t,0].X*s.power_MW*s.dt_h
                              for dr,data in dr_models.values() for u in data['centers']
                              for t in settings['DR_paid_periods']))
        write_json(RESULTS/f'{tag}_status.json',status)
        progress.step(f'SCUC状态{m.Status}、整数可行解{m.SolCount}')
        if not m.SolCount or m.Status!=GRB.OPTIMAL or m.MIPGap>.001+1e-10:
            status['next_action']='REVIEW_SOLVE_LIMIT_OR_MODEL'
            write_json(RESULTS/f'{tag}_status.json',status)
            progress.step('未达到正式S1精度；只保存状态和日志')
            return
        try:
            if args.sced_method != -1:
                m.Params.Method=args.sced_method
            dispatch=fixed_integer_dispatch(m,time_limit=args.sced_time_limit)
        except RuntimeError as exc:
            status['next_action']='SCED_DID_NOT_REACH_LP_OPTIMALITY'
            status['SCED_error']=str(exc)
            write_json(RESULTS/f'{tag}_status.json',status)
            progress.step(f'固定整数SCED未达最优；保存状态：{exc}')
            return
        status.update(SCED_status=dispatch.Status,SCED_runtime_s=dispatch.Runtime,
                      SCED_objective_CNY=dispatch.ObjVal*s.money_CNY)
        prices=[dict(region=a,t=t,direction=direction,
                     price_CNY_MWh=s.marginal_price(
                         dispatch.getConstrByName(f'reserve_{direction}_{a}_{t}').Pi))
                for a in (1,2,3) for t in range(96) for direction in ('up','down')]
        dr_rows=[]
        for consortium,(dr,data) in dr_models.items():
            for u in data['centers']:
                for t in range(96):
                    for e in E:
                        down=dispatch.getVarByName(dr['down'][u,t,e].VarName).X*s.power_MW
                        up=dispatch.getVarByName(dr['up'][u,t,e].VarName).X*s.power_MW
                        service=(dispatch.getVarByName(dr['tasks']['pN'][u,t,e].VarName).X*s.tasks+
                                 dispatch.getVarByName(dr['tasks']['pM'][u,t,e].VarName).X*s.tasks)
                        power=(data['centers'][u]['fixed_power_MW']+
                               service/s.dt_h*data['centers'][u]['alpha_MWh_per_task'])
                        dr_rows.append(dict(consortium=consortium,center=u,t=t,sample=e,
                                            processed_tasks=service,power_MW=power,
                                            DR_down_MW=down,DR_up_MW=up))
        dr_frame=pd.DataFrame(dr_rows)
        paid=dr_frame[(dr_frame['sample']==0)&
                      dr_frame.t.isin(settings['DR_paid_periods'])]
        compensation=float(paid.DR_down_MW.sum()*s.dt_h*settings['DR_down_price_CNY_MWh'])
        status.update(DR_compensation_CNY=compensation,
                      energy_and_reserve_objective_CNY=status['SCED_objective_CNY']-compensation,
                      DR_paid_reduction_MWh=float(paid.DR_down_MW.sum()*s.dt_h))
        write_csv(RESULTS/f'{tag}_DR_trajectory.csv',dr_rows)
        write_csv(RESULTS/f'{tag}_prices.csv',prices)
        write_csv(RESULTS/f'{tag}_dispatch.csv',[
            dict(generator=g.name,t=t,power_MW=dispatch.getVarByName(uc['power'][g.name,t].VarName).X*s.power_MW,
                 up_MW=dispatch.getVarByName(uc['up'][g.name,t].VarName).X*s.power_MW,
                 down_MW=dispatch.getVarByName(uc['down'][g.name,t].VarName).X*s.power_MW,
                 on=round(dispatch.getVarByName(uc['on'][g.name,t].VarName).X))
            for g in gens for t in range(96)])
        progress.step(f'SCED最优；DR补偿{compensation:.2f}元，保存任务、价格与机组调度')
        robust_rows=[dict(generator=g.name,t=t,sample=e,
                          wind_participation=dispatch.getVarByName(
                              robust['mu'][g.name,t].VarName).X,
                          delta_MW=dispatch.getVarByName(
                              robust['delta'][g.name,t,e,'0'].VarName).X*s.power_MW)
                     for g in gens for t in range(96) for e in E]
        write_csv(RESULTS/f'{tag}_robust_recourse.csv',robust_rows)
        status['robust_recourse_rows']=len(robust_rows)
        status['exports_complete']=True
        status['export_sha256']={key:sha256(RESULTS/f'{tag}_{key}.csv')
                                 for key in ('DR_trajectory','prices','dispatch','robust_recourse')}
        write_json(RESULTS/f'{tag}_status.json',status)
        dispatch.dispose()
        progress.step(f'保存{len(robust_rows)}条风电分担与样本再调度记录及哈希')


if __name__=='__main__':
    main()
