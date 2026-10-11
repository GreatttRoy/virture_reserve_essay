"""Small end-to-end assembly fixture, with bandwidth ablation."""
import gurobipy as gp
from gurobipy import GRB
from .joint_model import build_joint
from .communication import Link,audit_arrivals
from .unit_commitment import Generator
from .scaling import Scales,fixed_integer_dispatch
from .common import RESULTS,Progress,write_csv


def main():
    T=8;E=[0,1];s=Scales();rows=[];progress=Progress(3,'联合模型集成核验')
    for bw,delayed in [(0.,False),(100000.,False),(100000.,True)]:
        gens=[Generator('A',1,1,0,150,400,400,0,0,1,70,2,0,((150,100),),reserve_up_MW=50,reserve_down_MW=50,reserve_up_price=100,reserve_down_price=5),
              Generator('B',2,2,0,150,400,400,0,0,1,55,2,0,((150,100),),reserve_up_MW=50,reserve_down_MW=50,reserve_up_price=10,reserve_down_price=5,consortium='m')]
        data=dict(periods=T,samples=E,generators=gens,
            centers={'u':dict(bus=1,alpha_MWh_per_task=.0005,fixed_power_MW=0),
                     'v':dict(bus=2,alpha_MWh_per_task=.0005,fixed_power_MW=0)},
            consortia={'m':dict(source=['u'],destination=['v'],source_region=1)},
            links=[Link('u','v',bw,1.,1000.,.001,.001)],departures=[0],
            batch_tasks={(u,e):(80000 if u=='u' else 20000) for u in ['u','v'] for e in E},
            capacity_tasks_h={(u,t):80000 for u in ['u','v'] for t in range(T)},
            baseline_rate_tasks_h={(u,t,e):(40000 if u=='u' else 10000) for u in ['u','v'] for t in range(T) for e in E},
            deadline=T-1,confidence=.9,risk_limit_tasks=0.,delivery_windows={'m':[[1,2,3,4]]},
            dc_offers=[dict(consortium='m',source='u',destination='v',t=t,capacity_MW=10,price=1) for t in [1,2,3,4]],
            go_offers=[dict(generator='B',t=t,capacity_MW=40,price=10) for t in range(T)],markup={'m':1},
            regions={1:1,2:2},ptdf={(0,1):0.,(0,2):-1.},line_limits_MW={0:(-50,50)},
            forecast_MW={(2,t):0 for t in range(T)},wind_errors_MW={(2,t):(0,0) for t in range(T)},
            other_load_MW={(n,t):50 for n in [1,2] for t in range(T)},
            reserve_up_MW={(a,t):(10 if a==1 and t in [1,2,3,4] else 0) for a in [1,2] for t in range(T)},
            reserve_down_MW={(a,t):0 for a in [1,2] for t in range(T)})
        with gp.Env(params={'OutputFlag':0}) as env,gp.Model('joint_fixture',env=env) as m:
            m.Params.TimeLimit=60;m.Params.Threads=4;m.Params.MIPGap=1e-7
            result=build_joint(m,data,s)
            if delayed:
                # Isolate migration execution after the source service window.
                # Keep destination's own tasks on their baseline, so reception
                # and late processing increments cannot be masked by own-task DR.
                for e in E:
                    for t in range(T):
                        m.addConstr(result['tasks']['pN']['v',t,e]==s.service(10000))
                        if t<6:m.addConstr(result['tasks']['pM']['v',t,e]==0)
            m.optimize()
            assert m.Status==GRB.OPTIMAL,m.Status
            audit_arrivals(result['communication'])
            reserve=result['reserve']['m',1].getValue()*s.power_MW
            assert (reserve<1e-7 if bw==0 else reserve>9.9),reserve
            lp=fixed_integer_dispatch(m,time_limit=60)
            assert abs(lp.ObjVal-m.ObjVal)<1e-5
            assert m.ConstrVio<1e-6
            late_pair=sum(result['uc']['paired']['B',t].X*s.power_MW*s.dt_h for t in [6,7])
            if delayed:
                assert late_pair>=reserve-1e-6
                assert result['uc']['paired']['B',1].X>0  # Reception energy at arrival.
            rows.append(dict(bandwidth_GB_h=bw,delayed_destination_execution=delayed,
                             reserve_MW=reserve,late_paired_reserve_MWh=late_pair,objective_CNY=m.ObjVal*s.money_CNY,
                             SCUC_runtime_s=m.Runtime,SCED_runtime_s=lp.Runtime,status='PASS',
                             scope='Two-bus 8-period fixture; synthetic offers, not paper result'))
            lp.dispose()
        progress.step(f'带宽 {bw:g}，目的端延迟={delayed}，虚拟备用 {reserve:.4f} MW')
    write_csv(RESULTS/'joint_fixture_checks.csv',rows)


if __name__=='__main__':main()
