"""Independent generator outages using the existing S2 case LPs."""
from pathlib import Path
import pandas as pd
import gurobipy as gp
from gurobipy import GRB


def run_full_exit(result):
    root=Path(result['output_dir']); out=root/'full_exit'; out.mkdir(parents=True,exist_ok=True)
    baseline=result['metrics']; base=baseline[(baseline.scheme=='S2') & (baseline.removed.fillna('')=='')].iloc[0]
    rows=[dict(removed='', status='最优', system_cost_yuan=base.system_cost_yuan, dco_profit_yuan=base.dco_profit_yuan, area2_up_price=base.area2_up_price, v10_award_mw=base.awarded_mw)]
    for g in ('G3','G1','G8'):
        directory=root/g/'S2'; model=gp.read(str(directory/'model.lp')); model.Params.OutputFlag=0
        # Forced unavailability is assumed to have occurred before this interval;
        # the previous output and normal shutdown ramp do not constrain the outage.
        p=model.getVarByName(f'p[{g}]'); p.UB=0
        model.remove(model.getConstrByName(f'eq8_ramp_down_{g}'))
        model.optimize(); caseout=out/g;caseout.mkdir(exist_ok=True)
        model.write(str(caseout/'model.lp'))
        row=dict(removed=g,status='不可行',system_cost_yuan=float('nan'),dco_profit_yuan=float('nan'),area2_up_price=float('nan'),v10_award_mw=float('nan'))
        if model.Status==GRB.OPTIMAL:
            offer=pd.read_csv(directory/'offer.csv'); price=model.getConstrByName('eq1112_requirement_2_up').Pi
            records=[]
            for k,offer_row in enumerate(offer.itertuples()):
                q=model.getVarByName(f'reserve_segment[V10,up,{k}]').X
                phi=offer_row.lambda_dco/(offer_row.lambda_dco+offer_row.lambda_go)
                records.append(dict(segment=k+1,awarded_mw=q,clearing_price=price,lambda_dco=offer_row.lambda_dco,lambda_go=offer_row.lambda_go,dco_revenue=price*q*phi,dco_bid_cost=q*offer_row.lambda_dco))
            settlement=pd.DataFrame(records);settlement.to_csv(caseout/'settlement.csv',index=False)
            dispatch=[]
            for resource in ('G1','G2','G3','G6','G8','G9'):
                dispatch.append(dict(resource=resource,energy_mw=model.getVarByName(f'p[{resource}]').X,up_mw=model.getVarByName(f'r[{resource},up]').X,down_mw=model.getVarByName(f'r[{resource},down]').X))
            pd.DataFrame(dispatch).to_csv(caseout/'dispatch.csv',index=False)
            assert abs(p.X)<1e-6 and abs(model.getVarByName(f'r[{g},up]').X)<1e-6 and abs(model.getVarByName(f'r[{g},down]').X)<1e-6
            row.update(status='最优',system_cost_yuan=model.ObjVal,dco_profit_yuan=(settlement.dco_revenue-settlement.dco_bid_cost).sum(),area2_up_price=price,v10_award_mw=settlement.awarded_mw.sum())
        elif model.Status in (GRB.INFEASIBLE,GRB.INF_OR_UNBD):
            model.Params.DualReductions=0;model.optimize()
            if model.Status!=GRB.INFEASIBLE: raise RuntimeError(f'{g}: status {model.Status}')
            model.computeIIS();model.write(str(caseout/'iis.ilp'))
        else: raise RuntimeError(f'{g}: status {model.Status}')
        rows.append(row);model.dispose()
    table=pd.DataFrame(rows);table.to_csv(out/'metrics.csv',index=False,encoding='utf-8-sig');return table
