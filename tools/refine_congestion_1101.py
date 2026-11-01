from copy import deepcopy
import json
from pathlib import Path
import numpy as np,pandas as pd
from src.congestion_clearing import *
p=Path('outputs/results/congestion_1101/local_candidate_selected.json')
c=json.loads(Path('outputs/results/congestion_1101/local_search_base.json').read_text())
rng=np.random.default_rng(c['search_options']['refinement_seed']);best=-1;rows=[]
for k in range(c['search_options']['refinement_max_candidates']):
 t=deepcopy(c);scale=rng.uniform(*c['search_options']['refinement_load2_scale_range'])
 for i in [6,9,11,12,13,14]:t['node_load_mw'][str(i)]=round(c['node_load_mw'][str(i)]*scale,1)
 for line in ['5-6','7-9','4-9']:
  fac=rng.uniform(*c['search_options']['refinement_tie_scale_range']);t['line_bounds_mw'][line]=[round(v*fac,2) for v in c['line_bounds_mw'][line]]
 d=prepare(t);rs=[solve(d,s) for s in ['S1','S2']];row=dict(candidate=k,config=json.dumps(t));flags=False
 if all(r['status']==2 for r in rs):
  sc1,l1,_=scenarios(rs[0]);sc2,l2,_=scenarios(rs[1]);tt1=l1[l1.is_tie];tt2=l2[l2.is_tie]
  frac=float((tt2.headroom_mw/np.maximum(abs(tt2.lower_mw),abs(tt2.upper_mw))).min())
  congested=sum(rs[0]['line_dual'][d['labels'].index(s)]>1e-5 for s in ['5-6','7-9','4-9']);saving=rs[0]['objective']-rs[1]['objective']
  a=sc1[(sc1.error1_mw==0)&(sc1.error2_mw==-60)].iloc[0];b=sc2[(sc2.error1_mw==0)&(sc2.error2_mw==-60)].iloc[0]
  flags=congested>0 and saving>1 and rs[1]['energy_price'].ptp()<1e-4 and a.remote_up_mw>b.remote_up_mw+1e-4 and rs[1]['r']['V10','up']>1
  score=(100 if flags else 0)+min(frac,1)
  row.update(headroom_fraction=frac,saving=saving,congested=congested,core=bool(flags))
  if score>best:
   best=score;p.write_text(json.dumps(t,ensure_ascii=False,indent=2));print('BEST',k,'fraction',frac,'saving',saving,'congested',congested,'p6',rs[0]['p']['G6'],flush=True)
 for r in rs:
  if r['status']==2:r['model'].dispose()
 rows.append(row)
 if flags and frac>=c['search_options']['refinement_stop_fraction']:break
table=pd.DataFrame(rows)
table.to_csv('outputs/results/congestion_1101/local_network_candidates.csv',index=False)
eligible=table[(table.core==True)&(table.headroom_fraction>=c['headroom_fraction_target'])]
if len(eligible):
 selected=eligible.sort_values('saving',ascending=False).iloc[0]
 p.write_text(json.dumps(json.loads(selected.config),ensure_ascii=False,indent=2))
 print('最终候选',int(selected.candidate),'节省',selected.saving,'最小余量比例',selected.headroom_fraction)
