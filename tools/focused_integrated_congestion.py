"""从S2可行最优潮流包络设计共同线路限额，再独立重求两方案。"""
from pathlib import Path
from copy import deepcopy
import json
import numpy as np
import pandas as pd
from src.congestion_clearing import prepare,solve,scenarios
from src.ch4_congestion_integration import settle_virtual
out=Path('outputs/ch4_congestion_1101/parameter_trials');table=pd.read_csv(out/'candidates.csv');pool=table[(table.status1==2)&(table.status2==2)&(table.dco_profit>254)&(table.area2_ratio>1.1)]
offer=pd.read_csv('outputs/ch4_1030/ch3/offer_curve.csv').query('mode=="queued"').reset_index(drop=True);rng=np.random.default_rng(11022029);rows=[];best=-1
for k in range(1600):
 original=pool.iloc[k%len(pool)];c=json.loads(original.config);c['full_solver_options']=dict(Method=2,Crossover=0,BarConvTol=1e-11)
 c['wind_forecast_mw']={'1':float(rng.choice([40,60,80,100])),'2':200.}
 u1=float(rng.choice([6,8,10,12,15]));u2=float(rng.choice([125,130,135,140,145]))
 if u1+u2<140:u2=140-u1
 c['reserve_requirement_fraction']={'1':{'up':u1/c['wind_forecast_mw']['1'],'down':6/c['wind_forecast_mw']['1']},'2':{'up':u2/200,'down':.05}}
 c['wind_error_bounds_mw']={'1':[-u1+.1,4.8],'2':[-u2+.1,8.]}
 raw=np.array([0,21.7,94.2,47.8,7.6,11.2,0,0,29.5,9,3.5,6.1,13.5,14.9])
 scale1=rng.uniform(1.,2.4);scale2=rng.uniform(6.,10.)
 c['node_load_mw']={str(i):float(raw[i-1]*(scale1 if i in [1,2,3,4,5,7,8] else scale2)) for i in range(1,15)};c['node_load_mw']['10']=60.
 c['initial_power_mw']={g:float(rng.choice([0,25,50,75]) if g in ['G1','G2','G3','G8'] else rng.choice([100,150,200,250])) for g in c['thermal']}
 for line in ['5-6','7-9','4-9']:c['line_bounds_mw'][line]=[-2000,2000]
 wide=solve(prepare(c),'S2')
 if wide['status']!=2:continue
 _,lines,_=scenarios(wide);wide['model'].dispose()
 for line in ['5-6','7-9','4-9']:
  t=lines[lines.line==line];margin=rng.uniform(1.05,2.5)
  c['line_bounds_mw'][line]=[min(-5.,float(t.flow_mw.min())-margin),max(5.,float(t.flow_mw.max())+margin)]
 d=prepare(c);rs=[solve(d,s) for s in ['S1','S2']];row=dict(candidate=k,parent=int(original.candidate),config=json.dumps(c),status1=rs[0]['status'],status2=rs[1]['status'])
 if all(r['status']==2 for r in rs):
  a,l,_=scenarios(rs[0]);b,lb,_=scenarios(rs[1]);margin=float(lb.headroom_mw.min());count=sum(rs[0]['line_dual'][d['labels'].index(line)]>1e-4 for line in ['5-6','7-9','4-9'])
  saving=(rs[0]['objective']-rs[1]['objective'])/rs[0]['objective']
  def cost(r,area):return sum(c['energy_prices'][g][k]*v for (g,k),v in r['e'].items() if d['area'][g]==area)+sum(c['reserve_prices'][g][k]*v for (g,dr,k),v in r['q'].items() if d['area'][g]==area)
  ratio=cost(rs[0],2)/cost(rs[0],1);settlement,_=settle_virtual(d,rs[1],offer);profit=float((settlement.dco_revenue-settlement.dco_bid_cost).sum());shadow=float(rs[1]['line_dual'].max())
  flags=[count>=2,margin>=1,shadow<1e-5,saving>.01,ratio>=1.1,profit>=254.1,a.base_tie_mw.iloc[0]>0]
  score=sum(flags)*100+count+max(0,min(saving,.1))*10
  row.update(congested=count,minmargin2=margin,saving_fraction=saving,area2_ratio=ratio,dco_profit=profit,shadow2=shadow,flags=str(flags),score=score)
  if score>best:
   best=score;(out/'focused_best.json').write_text(json.dumps(c,indent=2));print('FOCUSED BEST',k,{key:v for key,v in row.items() if key!='config'},flush=True)
  if all(flags):
   (out/'accepted_candidate.json').write_text(json.dumps(c,indent=2));rows.append(row)
   for r in rs:r['model'].dispose()
   break
 for r in rs:
  if r['status']==2:r['model'].dispose()
 rows.append(row)
 if k%50==0:pd.DataFrame(rows).to_csv(out/'focused_candidates.csv',index=False)
pd.DataFrame(rows).to_csv(out/'focused_candidates.csv',index=False);print('FOCUSED DONE',len(rows),best)
