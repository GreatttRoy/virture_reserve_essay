"""Compare robust support LP with exhaustive vertices, including signed bounds."""
import itertools
import gurobipy as gp
from gurobipy import GRB
from .robust_network import box_support
from .common import RESULTS,Progress,write_csv


def main():
    cases=[([.4,-.7],[(-.2,.1),(-.1,.3)]),
           ([-2.,.3],[(.1,.5),(-.4,-.2)]),
           ([0.,1.],[(-.5,.5),(0.,0.)])]
    rows=[];progress=Progress(len(cases),'盒式最坏值核验')
    for i,(a,intervals) in enumerate(cases):
        exact=max(sum(x*y for x,y in zip(a,w)) for w in itertools.product(*intervals))
        with gp.Env(params={'OutputFlag':0}) as env,gp.Model('box_support',env=env) as m:
            value=box_support(m,dict(enumerate(a)),dict(enumerate(intervals)),'support')
            m.setObjective(value);m.optimize()
            assert m.Status==GRB.OPTIMAL and abs(m.ObjVal-exact)<1e-9
            rows.append(dict(case=i,LP_support=m.ObjVal,vertex_maximum=exact,status='PASS'))
        progress.step(f'区间组合 {i+1}')
    write_csv(RESULTS/'box_support_checks.csv',rows)


if __name__=='__main__':main()
