"""Energy/reserve co-optimization checks scaling, integer fixing and dual signs."""
import gurobipy as gp
from gurobipy import GRB
from .scaling import Scales, fixed_integer_dispatch
from .common import RESULTS, Progress, write_csv


def main():
    rows=[]
    progress=Progress(4, '归一化定价核验')
    for power_scale, money_scale in [(100.,10000.), (10.,1000.)]:
        for sense in ['positive_rhs','negative_rhs']:
            s=Scales(power_MW=power_scale, money_CNY=money_scale)
            with gp.Env(params={'OutputFlag':0}) as env, gp.Model('pricing_check',env=env) as m:
                on=m.addVars(2,vtype=GRB.BINARY)
                p=m.addVars(2,lb=0)
                r=m.addVars(2,lb=0)
                for g,cap in enumerate([60.,100.]):
                    m.addConstr(p[g]+r[g] <= cap/s.power_MW*on[g])
                m.addConstr(p.sum()==80/s.power_MW,name='energy')
                if sense=='positive_rhs':
                    m.addConstr(r.sum()>=10/s.power_MW,name='reserve')
                    direction=1
                else:
                    m.addConstr(-r.sum()<=-10/s.power_MW,name='reserve')
                    direction=-1
                m.setObjective(sum(s.power_cost(p[g], [100,200][g])
                                   +s.power_cost(r[g],[5,30][g])
                                   +10/s.money_CNY*on[g] for g in range(2)))
                m.optimize()
                assert m.Status==GRB.OPTIMAL
                lp=fixed_integer_dispatch(m,time_limit=30)
                assert lp.IsMIP==0
                row=lp.getConstrByName('reserve')
                price=s.marginal_price(row.Pi,rhs_direction=direction)
                before=lp.ObjVal*s.money_CNY
                epsilon=.001
                row.RHS += direction*epsilon/s.power_MW
                lp.optimize()
                assert lp.Status==GRB.OPTIMAL
                fd=(lp.ObjVal*s.money_CNY-before)/(epsilon*s.dt_h)
                assert abs(price-fd)<1e-6 and abs(price-30)<1e-6
                rows.append(dict(power_scale_MW=power_scale,money_scale_CNY=money_scale,
                                 row_form=sense,price_CNY_MWh=price,finite_difference_CNY_MWh=fd,
                                 rhs_perturbation_MW=epsilon,status='PASS'))
                lp.dispose()
            progress.step(f'{power_scale}/{money_scale}, {sense}')
    write_csv(RESULTS/'pricing_scaling_checks.csv', rows)


if __name__=='__main__':main()
