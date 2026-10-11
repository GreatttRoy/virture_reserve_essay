"""96-period integration fixture; synthetic parameters, not paper experiment."""
import time
import gurobipy as gp
from gurobipy import GRB
from .unit_commitment import Generator,add_unit_commitment
from .scaling import Scales,fixed_integer_dispatch
from .common import RESULTS,Progress,write_csv,write_json


def main():
    s=Scales();T=96;progress=Progress(3,'96时段机组模块核验');started=time.monotonic()
    gens=[Generator('A',1,1,20,100,80,80,1,1,1,60,2,100,((50,80),(50,120)),
                    reserve_up_MW=30,reserve_down_MW=20,reserve_up_price=10,
                    reserve_down_price=5,consortium='test'),
          Generator('B',2,1,20,80,80,80,1,1,0,0,.5,100,((80,40),),
                    reserve_up_MW=30,reserve_down_MW=20,reserve_up_price=15,
                    reserve_down_price=5)]
    with gp.Env(params={'OutputFlag':0}) as env,gp.Model('UC_96_fixture',env=env) as m:
        m.Params.TimeLimit=60;m.Params.MIPGap=1e-8;m.Params.Threads=4
        v,cost,_=add_unit_commitment(m,gens,T,s)
        for t in range(T):
            demand=60 if t<8 or t>=80 else 100
            m.addConstr(sum(v['power'][g.name,t] for g in gens)==demand/s.power_MW)
            m.addConstr(sum(v['up'][g.name,t] for g in gens)>=10/s.power_MW)
            m.addConstr(sum(v['down'][g.name,t] for g in gens)>=5/s.power_MW)
            m.addConstr(v['paired']['A',t]==5/s.power_MW)
        m.setObjective(cost);m.optimize()
        assert m.Status==GRB.OPTIMAL, m.Status
        progress.step('96 时段 SCUC 最优解')
        lp=fixed_integer_dispatch(m,time_limit=60)
        assert abs(lp.ObjVal-m.ObjVal)<1e-7
        assert m.ConstrVio<1e-7 and m.BoundVio<1e-7 and m.IntVio<1e-7
        rows=[]
        for g in gens:
            for t in range(T):
                values={k:v[k][g.name,t].X for k in ['on','start','stop','power','up','down','paired']}
                p,rp,rm,pair=[values[k]*s.power_MW for k in ['power','up','down','paired']]
                assert p+rp+pair<=g.pmax*values['on']+1e-6
                assert p-rm>=g.pmin*values['on']-1e-6
                if g.name=='B' and t<2:assert values['on']<1e-6
                if not g.consortium:assert pair<1e-6
                rows.append(dict(generator=g.name,t=t,on=round(values['on']),
                                 start=round(values['start']),stop=round(values['stop']),
                                 power_MW=p,up_MW=rp,down_MW=rm,paired_MW=pair))
        progress.step('固定整数 SCED 与容量、初始状态核验')
        write_csv(RESULTS/'uc_module_fixture.csv',rows)
        write_json(RESULTS/'uc_module_validation.json',dict(status='MODULE_PASS',periods=T,
            continuous_variables_normalized=True,objective_CNY=m.ObjVal*s.money_CNY,
            solve_status=m.Status,gap=m.MIPGap,runtime_s=time.monotonic()-started,
            scope='Synthetic UC fixture only; no network, task or wind constraints in this fixture',
            manuscript_equations='61-78',terminal_policy='Within-horizon minimum on/off constraints'))
        lp.dispose()
        progress.step('保存 192 行轨迹及核验范围')


if __name__=='__main__':main()
