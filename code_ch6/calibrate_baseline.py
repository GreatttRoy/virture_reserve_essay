"""IEEE14 no-migration calibration using actual prepared inputs; not S1 DR."""
import time,json,argparse
from dataclasses import replace,asdict
import pandas as pd
import gurobipy as gp
from gurobipy import GRB
from .common import RESULTS,LOGS,Progress,write_csv,write_json,config,sha256
from .unit_commitment import Generator,add_unit_commitment
from .robust_network import add_robust_network
from .scaling import Scales,fixed_integer_dispatch


def inputs(task_samples_path=None):
    cfg=config();s=Scales();T=96
    df=pd.read_csv(RESULTS/'generator_candidates.csv').fillna('')
    gens=[]
    for _,r in df.iterrows():
        gens.append(Generator(r.generator,int(r.bus),int(r.region),r.pmin_MW,r.pmax_MW,
            2.5*r.ramp_up_MW_h,2.5*r.ramp_down_MW_h,r.min_up_h,r.min_down_h,
            1,r.pmin_MW,max(r.min_up_h,r.min_down_h),r.startup_CNY,
            tuple((r.pmax_MW/5,r[f'energy_price_{i}_CNY_MWh']) for i in range(1,6)),
            reserve_up_MW=.5*r.pmax_MW,reserve_down_MW=.5*r.pmax_MW,
            reserve_up_price=r.load_reserve_price_CNY_MWh,
            reserve_down_price=.25*r.load_reserve_price_CNY_MWh,consortium=r.consortium))
    bus=pd.read_csv(RESULTS/'network_buses.csv');branches=pd.read_csv(RESULTS/'network_branches.csv')
    ptdf={(int(r.line),int(r.bus)):r.ptdf for _,r in pd.read_csv(RESULTS/'network_ptdf.csv').iterrows()}
    regions={int(r.bus):int(r.region) for _,r in bus.iterrows()}
    # Explicit finite research ratings: three region-3 cut branches at 30 MW;
    # other branches at 150 MW. Do not overwrite the raw case14 placeholders.
    limits={int(r.line):(-30.,30.) if r.is_region3_cut else (-150.,150.) for _,r in branches.iterrows()}
    centers=pd.read_csv(RESULTS/'centers.csv').set_index('center')
    samples=pd.read_csv(task_samples_path or RESULTS/'task_samples.csv');E=sorted(samples['sample'].unique())
    loads={(int(r.bus),t,e,'0'):r.original_other_load_MW/s.power_MW for _,r in bus.iterrows() for t in range(T) for e in E}
    for _,r in samples.iterrows():
        c=centers.loc[r.center]
        loads[int(c.bus),int(r.t),int(r['sample']),'0']+=(r.baseline_rate_tasks_per_h*c.alpha_MWh_per_task+c.fixed_power_MW)/s.power_MW
    wind=pd.read_csv(RESULTS/'wind_box.csv')
    forecast={(int(r.bus),int(r.t)):r.forecast_MW/s.power_MW for _,r in wind.iterrows()}
    errors={(int(r.bus),int(r.t)):(r.error_lower_MW/s.power_MW,r.error_upper_MW/s.power_MW) for _,r in wind.iterrows()}
    return s,gens,regions,ptdf,limits,loads,forecast,errors,E


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--dr',action='store_true');args=parser.parse_args()
    prefix='DR_network' if args.dr else 'baseline_calibration'
    cfg=config();progress=Progress(4,'IEEE14 DR网络核验' if args.dr else 'IEEE14基线校准');s,gens,regions,ptdf,limits,loads,forecast,errors,E=inputs()
    input_files=['generator_candidates.csv','network_buses.csv','network_branches.csv',
                 'network_ptdf.csv','centers.csv','task_samples.csv','wind_box.csv']
    if args.dr:
        input_files.extend(['calibrated_generator_candidates.json','DR_pool_trajectory.csv'])
    input_sha256={name:sha256(RESULTS/name) for name in input_files}
    original_initial=None
    if args.dr:
        original_initial=json.loads((RESULTS/'calibrated_generator_candidates.json').read_text())
        gens=[Generator(**{**g,'energy_segments':tuple(tuple(x) for x in g['energy_segments'])}) for g in original_initial]
        centers=pd.read_csv(RESULTS/'centers.csv').set_index('center')
        source=pd.read_csv(RESULTS/'task_samples.csv').set_index(['center','t','sample'])
        dr=pd.read_csv(RESULTS/'DR_pool_trajectory.csv')
        for _,r in dr.iterrows():
            c=centers.loc[r.center];base=source.loc[(r.center,r.t,r['sample'])].baseline_rate_tasks_per_h*c.alpha_MWh_per_task+c.fixed_power_MW
            loads[int(c.bus),int(r.t),int(r['sample']),'0']+=(r.power_MW-base)/s.power_MW
    LOGS.mkdir(parents=True,exist_ok=True)
    with gp.Env(params={'OutputFlag':0}) as env:
        # Initial dispatch is a new research boundary condition, not the original
        # 3x39-system initial output. Preserve capacities/minimum up/down times.
        with gp.Model('initial_dispatch',env=env) as initial:
            p={g.name:initial.addVar(lb=g.pmin/s.power_MW,ub=g.pmax/s.power_MW) for g in gens}
            initial.addConstr(gp.quicksum(p.values())+sum(forecast.get((n,0),0) for n in regions)==sum(loads[n,0,0,'0'] for n in regions))
            for l,(lo,hi) in limits.items():
                flow=gp.quicksum(ptdf[l,n]*(gp.quicksum(p[g.name] for g in gens if g.bus==n)+forecast.get((n,0),0)-loads[n,0,0,'0']) for n in regions)
                initial.addConstr(flow>=lo/s.power_MW);initial.addConstr(flow<=hi/s.power_MW)
            # Keep symmetric headroom to initialize robust dispatch, minimize
            # squared distance via an LP absolute-distance proxy to mid capacity.
            deviation=initial.addVars(len(gens),lb=0)
            for j,g in enumerate(gens):
                midpoint=(g.pmin+g.pmax)/2/s.power_MW
                initial.addConstr(deviation[j]>=p[g.name]-midpoint)
                initial.addConstr(deviation[j]>=midpoint-p[g.name])
            initial.setObjective(deviation.sum());initial.Params.TimeLimit=60;initial.optimize()
            if initial.Status!=GRB.OPTIMAL:
                write_json(RESULTS/'baseline_calibration_status.json',dict(status='INITIAL_DISPATCH_FAILED',gurobi_status=initial.Status));return
            if not args.dr:gens=[replace(g,initial_power_MW=p[g.name].X*s.power_MW) for g in gens]
        progress.step('使用与S0一致的初始状态' if args.dr else '初始出力与有限线路容量匹配')
        with gp.Model('IEEE14_no_migration_calibration',env=env) as m:
            m.Params.TimeLimit=cfg['single_solve_seconds'];m.Params.Threads=cfg['threads'];m.Params.MIPGap=cfg['mip_relative_gap']
            m.Params.LogFile=str(LOGS/f'{prefix}.log')
            uc,cost,_=add_unit_commitment(m,gens,96,s)
            for g in gens:
                for t in range(96):uc['paired'][g.name,t].UB=0
            for t in range(96):
                model_load=sum(loads[n,t,0,'0'] for n in regions)
                m.addConstr(gp.quicksum(uc['power'][g.name,t] for g in gens)+sum(forecast.get((n,t),0) for n in regions)==model_load)
                for a in [1,2,3]:
                    m.addConstr(gp.quicksum(uc['up'][g.name,t] for g in gens if g.region==a)>=(35 if a==3 else 5)/s.power_MW,name=f'reserve_up_{a}_{t}')
                    m.addConstr(gp.quicksum(uc['down'][g.name,t] for g in gens if g.region==a)>=5/s.power_MW,name=f'reserve_down_{a}_{t}')
                for l,(lo,hi) in limits.items():
                    flow=gp.quicksum(ptdf[l,n]*(gp.quicksum(uc['power'][g.name,t] for g in gens if g.bus==n)+forecast.get((n,t),0)-loads[n,t,0,'0']) for n in regions)
                    m.addConstr(flow>=lo/s.power_MW);m.addConstr(flow<=hi/s.power_MW)
            add_robust_network(m,gens,uc,96,E,['0'],list(regions),regions,ptdf,
                               {l:(lo/s.power_MW,hi/s.power_MW) for l,(lo,hi) in limits.items()},forecast,errors,loads,s)
            m.setObjective(cost);m.update()
            progress.step(f'已组装 {m.NumVars} 变量、{m.NumConstrs} 约束，21 个任务样本')
            last=[time.monotonic()]
            def callback(model,where):
                if where==GRB.Callback.MIP and time.monotonic()-last[0]>15:
                    print(f'[求解 1/1] 用时 {model.cbGet(GRB.Callback.RUNTIME):.1f}s，当前界 {model.cbGet(GRB.Callback.MIP_OBJBND):.6g}，可行目标 {model.cbGet(GRB.Callback.MIP_OBJBST):.6g}',flush=True);last[0]=time.monotonic()
            m.optimize(callback)
            info=dict(status='CALIBRATION_FEASIBLE' if m.SolCount else 'CALIBRATION_NO_SOLUTION',gurobi_status=m.Status,
                solutions=m.SolCount,runtime_s=m.Runtime,variables=m.NumVars,constraints=m.NumConstrs,
                task_samples=len(E),periods=96,ramp_multiplier=2.5,line_cut_limit_MW=30,other_line_limit_MW=150,
                input_sha256=input_sha256,
                scope='Network check of independently optimal DR pool trajectories' if args.dr else 'No-migration fixed baseline; not DR S1 or virtual-reserve result')
            progress.step(f'求解状态 {m.Status}，可行解 {m.SolCount}，用时 {m.Runtime:.2f}s')
            if m.SolCount:
                info.update(objective_CNY=m.ObjVal*s.money_CNY,gap=m.MIPGap)
                write_csv(RESULTS/f'{prefix}_dispatch.csv',[dict(generator=g.name,t=t,power_MW=uc['power'][g.name,t].X*s.power_MW,up_MW=uc['up'][g.name,t].X*s.power_MW,down_MW=uc['down'][g.name,t].X*s.power_MW,on=round(uc['on'][g.name,t].X)) for g in gens for t in range(96)])
                if not args.dr:write_json(RESULTS/'calibrated_generator_candidates.json',[asdict(g) for g in gens])
                dispatch=fixed_integer_dispatch(m,time_limit=cfg['single_solve_seconds'])
                write_csv(RESULTS/f'{prefix}_prices.csv',[dict(region=a,t=t,direction=direction,price_CNY_MWh=s.marginal_price(dispatch.getConstrByName(f'reserve_{direction}_{a}_{t}').Pi)) for a in [1,2,3] for t in range(96) for direction in ['up','down']])
                info['SCED_runtime_s']=dispatch.Runtime;info['SCED_objective_CNY']=dispatch.ObjVal*s.money_CNY
                dispatch.dispose()
            elif m.Status==GRB.INFEASIBLE:
                m.Params.TimeLimit=60;m.computeIIS();m.write(str(LOGS/f'{prefix}.ilp'))
            write_json(RESULTS/f'{prefix}_status.json',info)
            progress.step('保存校准结果或不可行诊断，不启动正式对照组')


if __name__=='__main__':main()
