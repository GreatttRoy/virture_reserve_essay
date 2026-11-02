"""围绕高节省候选放宽联络线并调整采购比例，不改变报价和经济参数。"""
from pathlib import Path
from copy import deepcopy
import json
import numpy as np
import pandas as pd
from src.congestion_clearing import prepare,solve,scenarios
from src.ch4_congestion_integration import settle_virtual
out=Path('outputs/ch4_congestion_1101/parameter_trials');table=pd.read_csv(out/'candidates.csv')
pool=table[(table.area2_ratio>1.1)&(table.saving_fraction>.007)].sort_values('saving_fraction',ascending=False).head(35)
offer=pd.read_csv('outputs/ch4_1030/ch3/offer_curve.csv').query('mode=="queued"').reset_index(drop=True)
rng=np.random.default_rng(11022027);rows=[];best=-1
for k in range(1500):
 original=pool.iloc[k%len(pool)];c=json.loads(original.config)
 factor=rng.uniform(1.01,1.5)
 for line in ['5-6','7-9','4-9']:
  fac=factor*rng.uniform(.98,1.02);c['line_bounds_mw'][line]=[v*fac for v in c['line_bounds_mw'][line]]
 # 高备用需求使S2真实边际结算价格足以覆盖DCO成本；报价本身不变。
 total=sum(c['wind_forecast_mw'][a]*c['reserve_requirement_fraction'][a]['up'] for a in ['1','2'])
 extra=rng.uniform(0, min(18,174-total)) if total<174 else 0.
 c['reserve_requirement_fraction']['2']['up']+=extra/c['wind_forecast_mw']['2']
 d=prepare(c);rs=[solve(d,s) for s in ['S1','S2']];row=dict(candidate=k,parent=int(original.candidate),config=json.dumps(c),status1=rs[0]['status'],status2=rs[1]['status'])
 if all(r['status']==2 for r in rs):
  a,l,_=scenarios(rs[0]);b,lb,_=scenarios(rs[1]);margin=float(lb.headroom_mw.min());count=sum(rs[0]['line_dual'][d['labels'].index(line)]>1e-5 for line in ['5-6','7-9','4-9'])
  saving=(rs[0]['objective']-rs[1]['objective'])/rs[0]['objective']
  def cost(r,area):return sum(c['energy_prices'][g][k]*v for (g,k),v in r['e'].items() if d['area'][g]==area)+sum(c['reserve_prices'][g][k]*v for (g,dr,k),v in r['q'].items() if d['area'][g]==area)
  ratio=cost(rs[0],2)/cost(rs[0],1);settlement,_=settle_virtual(d,rs[1],offer);profit=float((settlement.dco_revenue-settlement.dco_bid_cost).sum())
  shadow=float(rs[1]['line_dual'].max());flags=[count>=2,margin>=1,shadow<1e-5,saving>.01,ratio>=1.1,profit>=254.1,a.base_tie_mw.iloc[0]>0]
  score=sum(flags)*100+count+max(0,min(saving,.1))*10
  row.update(congested=count,minmargin2=margin,saving_fraction=saving,area2_ratio=ratio,dco_profit=profit,shadow2=shadow,flags=str(flags),score=score)
  if score>best:
   best=score;(out/'refined_best.json').write_text(json.dumps(c,indent=2));print('REFINE BEST',k,{key:v for key,v in row.items() if key!='config'},flush=True)
  if all(flags):
   (out/'accepted_candidate.json').write_text(json.dumps(c,indent=2));rows.append(row)
   for r in rs:r['model'].dispose()
   break
 for r in rs:
  if r['status']==2:r['model'].dispose()
 rows.append(row)
 if k%50==0:pd.DataFrame(rows).to_csv(out/'refinement_candidates.csv',index=False)
pd.DataFrame(rows).to_csv(out/'refinement_candidates.csv',index=False);print('REFINE DONE',len(rows),best)
