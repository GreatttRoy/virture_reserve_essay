"""Physical arrival and fixed-integer reoptimization interval check."""
import gurobipy as gp
from gurobipy import GRB
from .communication import Link,add_communication,audit_arrivals
from .scaling import Scales,fixed_integer_dispatch
from .common import RESULTS,Progress,write_csv


def main():
    s=Scales(tasks=100.);rows=[];progress=Progress(3,'通信到达区间核验')
    for bandwidth,forced_offset in [(0.,None),(400.,1),(400.,2)]:
        with gp.Env(params={'OutputFlag':0}) as env,gp.Model('communication_check',env=env) as m:
            # Artificial long propagation for well-separated numerical test intervals.
            link=Link('u','v',bandwidth,1.,36000000.,.01,.02)
            com=add_communication(m,[link],[0],s)
            if forced_offset is not None:
                for key,z in com['selected'].items():m.addConstr(z==int(key[3]==forced_offset))
            m.setObjective(-gp.quicksum(com['migration'].values()));m.optimize()
            assert m.Status==GRB.OPTIMAL
            audit=audit_arrivals(com)
            amount=sum(v.X for v in com['migration'].values())*s.tasks
            expected=0 if bandwidth==0 else 79.99 if forced_offset==1 else 100
            assert abs(amount-expected)<1e-6,(amount,expected)
            # Reprice with a different continuous objective: minimize migration.
            # Fixed arrival interval must still enforce its lower bound.
            lp=fixed_integer_dispatch(m,time_limit=30)
            lp.setObjective(gp.quicksum(lp.getVarByName(v.VarName) for v in com['migration'].values()))
            lp.optimize();assert lp.Status==GRB.OPTIMAL
            minimum=sum(lp.getVarByName(v.VarName).X for v in com['migration'].values())*s.tasks
            if forced_offset==2:assert minimum>=80-1e-6
            rows.append(dict(bandwidth_GB_h=bandwidth,selected_offset=forced_offset,
                             maximum_tasks=amount,SCED_minimum_tasks=minimum,status='PASS'))
            lp.dispose()
        progress.step(f'带宽 {bandwidth:g}，到达偏移 {forced_offset}')
    write_csv(RESULTS/'communication_interval_checks.csv',rows)


if __name__=='__main__':main()
