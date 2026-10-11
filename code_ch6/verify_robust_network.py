"""Integrate UC and robust deployment; independently evaluate all wind vertices."""
import gurobipy as gp
from gurobipy import GRB
from .unit_commitment import Generator,add_unit_commitment
from .robust_network import add_robust_network
from .scaling import Scales,fixed_integer_dispatch
from .common import RESULTS,Progress,write_json


def main():
    s=Scales();T=96;progress=Progress(3,'UC与鲁棒网络集成核验')
    gens=[Generator('A',1,1,10,100,100,100,1,1,1,40,2,100,((100,80),),
                     reserve_up_MW=30,reserve_down_MW=30,reserve_up_price=10,
                     reserve_down_price=5,consortium='fixture'),
          Generator('B',2,1,10,100,100,100,1,1,1,35,2,100,((100,100),),
                     reserve_up_MW=30,reserve_down_MW=30,reserve_up_price=10,
                     reserve_down_price=5)]
    with gp.Env(params={'OutputFlag':0}) as env,gp.Model('robust_network_fixture',env=env) as m:
        m.Params.TimeLimit=60;m.Params.Threads=4;m.Params.MIPGap=1e-8
        uc,cost,_=add_unit_commitment(m,gens,T,s)
        forecast={(2,t):.05 for t in range(T)}
        errors={(2,t):(-.01,.02) for t in range(T)}
        loads={(n,t,e,state):(0 if n==1 else (.8+.01*e+(.02 if state=='c' else 0)))
               for n in [1,2] for t in range(T) for e in [0,1] for state in ['0','c']}
        for t in range(T):
            m.addConstr(sum(uc['power'][g.name,t] for g in gens)==.75)
            m.addConstr(uc['paired']['A',t]==.02)
            m.addConstr(sum(uc['up'][g.name,t] for g in gens)>=.05)
            m.addConstr(sum(uc['down'][g.name,t] for g in gens)>=.05)
        net=add_robust_network(m,gens,uc,T,[0,1],['0','c'],[1,2],{1:1,2:1},
             {(0,1):0.,(0,2):-1.},{0:(-.6,.6)},forecast,errors,loads,s)
        m.setObjective(cost);m.optimize()
        assert m.Status==GRB.OPTIMAL,m.Status
        progress.step('96 时段、2 样本、2 状态求解')
        violation=0.;checked=0
        for t in range(T):
            for e in [0,1]:
                for state in ['0','c']:
                    for w in errors[2,t]:
                        power={g.name:uc['power'][g.name,t].X+net['delta'][g.name,t,e,state].X-net['mu'][g.name,t].X*w for g in gens}
                        violation=max(violation,abs(sum(power.values())+.05+w-loads[2,t,e,state]))
                        flow=loads[2,t,e,state]-power['B']-.05-w
                        violation=max(violation,abs(flow)-.6)
                        for g in gens:
                            p=power[g.name];on=uc['on'][g.name,t].X
                            inc=p-uc['power'][g.name,t].X
                            upper=uc['up'][g.name,t].X+(uc['paired'][g.name,t].X if state=='c' else 0)
                            violation=max(violation,p-g.pmax/s.power_MW*on,g.pmin/s.power_MW*on-p,
                                          inc-upper,-uc['down'][g.name,t].X-inc)
                            prevs=[g.initial_power_MW/s.power_MW] if t==0 else [uc['power'][g.name,t-1].X+net['delta'][g.name,t-1,e,state].X-net['mu'][g.name,t-1].X*prevw for prevw in errors[2,t-1]]
                            prevon=g.initial_on if t==0 else uc['on'][g.name,t-1].X
                            ru=prevon*g.ramp_up_MW_h*s.dt_h/s.power_MW+(on-prevon)*g.pmin/s.power_MW+(1-on)*g.pmax/s.power_MW
                            rd=on*g.ramp_down_MW_h*s.dt_h/s.power_MW-(on-prevon)*g.pmin/s.power_MW+(1-prevon)*g.pmax/s.power_MW
                            for prev in prevs:violation=max(violation,p-prev-ru,prev-p-rd)
                        checked+=1
        assert violation<1e-7,violation
        progress.step(f'{checked} 个状态顶点及相邻时段组合核验')
        lp=fixed_integer_dispatch(m,time_limit=60)
        assert abs(lp.ObjVal-m.ObjVal)<1e-6
        write_json(RESULTS/'robust_network_validation.json',dict(status='MODULE_INTEGRATION_PASS',periods=T,
            checked_state_vertices=checked,max_physical_violation_MW=violation*s.power_MW,
            SCUC_runtime_s=m.Runtime,SCED_runtime_s=lp.Runtime,
            scope='Synthetic two-bus UC/network fixture. Not the IEEE14/task/consortium experiment.'))
        lp.dispose();progress.step('固定整数 SCED 一致性与记录保存')


if __name__=='__main__':main()
