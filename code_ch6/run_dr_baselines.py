"""Optimize three actual-input member-pool DR outside options, before network check."""
import json,time
import pandas as pd
import gurobipy as gp
from gurobipy import GRB
from .common import ROOT,RESULTS,LOGS,config,Progress,Budget,write_csv,write_json
from .demand_response import build_dr
from .scaling import Scales


def main():
    cfg=config();s=Scales();settings=json.loads((ROOT/'code_ch6/market_research_settings.json').read_text())
    centers=pd.read_csv(RESULTS/'centers.csv');profiles=pd.read_csv(RESULTS/'dc_profiles.csv')
    samples=pd.read_csv(RESULTS/'task_samples.csv');E=sorted(samples['sample'].unique())
    progress=Progress(3,'三联合体DR外部机会');budget=Budget(cfg['batch_seconds']);times=[];metrics=[];trajectory=[]
    for consortium,cs in centers.groupby('consortium',sort=True):
        budget.check(3-len(metrics),times);started=time.monotonic()
        names=set(cs.center);sp=samples[samples.center.isin(names)]
        mean=profiles[profiles.center.isin(names)].groupby('t').baseline_power_MW.sum().mean()
        cap=settings['DR_pool_cap_fraction_of_mean_baseline']*mean
        data=dict(periods=96,samples=E,
            centers={r.center:dict(alpha_MWh_per_task=r.alpha_MWh_per_task,fixed_power_MW=r.fixed_power_MW) for _,r in cs.iterrows()},
            batch_tasks={(r.center,int(r['sample'])):r.batch_tasks for _,r in sp[sp.t==0].iterrows()},
            capacity_tasks_h={(r.center,t):r.max_rate_tasks_per_h for _,r in cs.iterrows() for t in range(96)},
            baseline_rate_tasks_h={(r.center,int(r.t),int(r['sample'])):r.baseline_rate_tasks_per_h for _,r in sp.iterrows()},
            deadline=95,confidence=cfg['cvar_confidence'],risk_limit_tasks=settings['risk_limit_tasks'],
            down_cap_MW={t:cap for t in range(96)},up_cap_MW={t:cap for t in range(96)},
            down_price={(u,t):(settings['DR_down_price_CNY_MWh'] if t in settings['DR_paid_periods'] else 0.) for u in names for t in range(96)},
            up_price={(u,t):settings['DR_up_price_CNY_MWh'] for u in names for t in range(96)})
        with gp.Env(params={'OutputFlag':0}) as env,gp.Model(f'DR_{consortium}',env=env) as m:
            m.Params.TimeLimit=cfg['single_solve_seconds'];m.Params.Threads=cfg['threads'];m.Params.MIPGap=cfg['mip_relative_gap']
            m.Params.LogFile=str(LOGS/f'DR_{consortium}.log')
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
                write_json(RESULTS/'DR_baseline_failure.json',dict(consortium=consortium,status=m.Status,sol_count=m.SolCount))
                raise RuntimeError('DR outside option not solved to required status')
            income=result['revenue'][0].getValue()*s.money_CNY
            metrics.append(dict(consortium=consortium,income_nominal_CNY=income,pool_cap_MW=cap,
                compensation_CNY_MWh=settings['DR_down_price_CNY_MWh'],event_duration_h=len(settings['DR_paid_periods'])*s.dt_h,
                runtime_s=m.Runtime,source='research_scenario',status='POOL_OPTIMUM_NETWORK_NOT_YET_CHECKED'))
            for u in names:
                for t in range(96):
                    for e in E:
                        trajectory.append(dict(consortium=consortium,center=u,t=t,sample=e,
                            power_MW=result['tasks']['power'][u,t,e].getValue()*s.power_MW,
                            DR_down_MW=result['down'][u,t,e].X*s.power_MW,
                            DR_up_MW=result['up'][u,t,e].X*s.power_MW))
        times.append(time.monotonic()-started);progress.step(f'{consortium} 名义最优收益 {income:.2f} 元')
    write_csv(RESULTS/'DR_pool_metrics.csv',metrics);write_csv(RESULTS/'DR_pool_trajectory.csv',trajectory)
    write_json(RESULTS/'DR_pool_settings.json',settings)


if __name__=='__main__':main()
