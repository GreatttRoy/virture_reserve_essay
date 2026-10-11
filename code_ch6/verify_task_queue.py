"""Queue tests with known CVaR and delayed arrivals, independent mass accounting."""
import gurobipy as gp
from gurobipy import GRB
from .task_queue import add_task_queues
from .scaling import Scales
from .common import RESULTS,Progress,write_csv


def main():
    s=Scales(tasks=100.);progress=Progress(2,'任务队列核验');rows=[]
    for migrated in [0.,20.]:
        with gp.Env(params={'OutputFlag':0}) as env,gp.Model('queue_check',env=env) as m:
            centers={u:dict(alpha_MWh_per_task=.01,fixed_power_MW=1.) for u in ['u','v']}
            batches={(u,e):(100+20*e if u=='u' else 0)/s.tasks for u in centers for e in [0,1,2]}
            cap={(u,t):25/s.tasks for u in centers for t in range(4)}
            migration={('u','v',0,2):migrated/s.tasks}
            q=add_task_queues(m,centers,4,[0,1,2],batches,cap,migration,s,3,confidence=.5)
            m.setObjective(q['cvar']);m.optimize()
            assert m.Status==GRB.OPTIMAL
            expected=40-migrated
            assert abs(q['cvar'].getValue()*s.tasks-expected)<1e-7
            for e in [0,1,2]:
                processed=0
                for t in range(4):
                    processed+=sum(q['service'][u,t,e].getValue() for u in centers)
                    remaining=sum(q['rN'][u,t,e].X+q['rM'][u,t,e].X for u in centers)
                    transit=migrated/s.tasks if t<2 else 0
                    assert abs(processed+remaining+transit-sum(batches[u,e] for u in centers))<1e-8
                    if t<2:assert q['service']['v',t,e].getValue()<1e-8
            rows.append(dict(migrated_tasks=migrated,arrival_period=2,
                             cvar_tasks=q['cvar'].getValue()*s.tasks,
                             expected_cvar_tasks=expected,status='PASS'))
        progress.step(f'迁移 {migrated:g} 任务：守恒、延迟到达、CVaR')
    write_csv(RESULTS/'task_queue_checks.csv',rows)


if __name__=='__main__':main()
