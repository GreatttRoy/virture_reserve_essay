"""Known no-migration DR optimum with rebound and pool direction exclusion."""
import gurobipy as gp
from gurobipy import GRB
from .demand_response import build_dr
from .scaling import Scales
from .common import RESULTS,Progress,write_csv


def main():
    s=Scales(tasks=100.);rows=[];progress=Progress(2,'DR机会收益核验')
    for compensation in [0.,100.]:
        data=dict(periods=4,samples=[0,1],centers={'u':dict(alpha_MWh_per_task=.01,fixed_power_MW=1)},
            batch_tasks={('u',e):100 for e in [0,1]},capacity_tasks_h={('u',t):200 for t in range(4)},
            baseline_rate_tasks_h={('u',t,e):100 for t in range(4) for e in [0,1]},
            deadline=3,confidence=.9,risk_limit_tasks=0,
            down_cap_MW={t:1 for t in range(4)},up_cap_MW={t:1 for t in range(4)},
            down_price={('u',t):(compensation if t in [0,1] else 0) for t in range(4)},
            up_price={('u',t):0 for t in range(4)})
        with gp.Env(params={'OutputFlag':0}) as env,gp.Model('DR_fixture',env=env) as m:
            result=build_dr(m,data,s);m.Params.TimeLimit=30;m.optimize()
            assert m.Status==GRB.OPTIMAL
            income=result['revenue'][0].getValue()*s.money_CNY
            assert abs(income-.5*compensation)<1e-7
            down_energy=sum(result['down']['u',t,0].X for t in range(4))*s.power_MW*s.dt_h
            up_energy=sum(result['up']['u',t,0].X for t in range(4))*s.power_MW*s.dt_h
            assert abs(down_energy-up_energy)<1e-7
            for t in range(4):assert min(result['down']['u',t,0].X,result['up']['u',t,0].X)<1e-8
            rows.append(dict(compensation_CNY_MWh=compensation,income_CNY=income,
                             down_energy_MWh=down_energy,rebound_energy_MWh=up_energy,status='PASS'))
        progress.step(f'补偿 {compensation:g} 元/MWh，最优收入 {income:g} 元')
    write_csv(RESULTS/'DR_opportunity_checks.csv',rows)


if __name__=='__main__':main()
