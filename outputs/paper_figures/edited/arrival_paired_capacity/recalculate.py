import json,copy
from pathlib import Path
import numpy as np,pandas as pd
from src.arrival_sensitivity import _state,_deadline_cap
from src.ch2_simulation import compute_max_reserve
from src.ch3_simulation import solve_admission
root=Path('outputs/ch6_congestion_1103/arrival');f=json.loads((root/'fixed_inputs.json').read_text());p=f['parameters'];cfg=json.loads((root/'scan_config.json').read_text()); p['bandwidth_gb_h']=cfg['bandwidth_gb_h']
a=np.load('outputs/ch6_congestion_1103/ch3/arrival_samples.npz');forecast=a['forecast']*100;samples=a['samples']*100
old=pd.read_csv(root/'metrics.csv');d=[]
for x in [.25,.30,.35,.40,.45,.50,.75,1.,1.25]:
 fc=forecast*np.array([x,1.])[:,None];sm=samples*np.array([x,1.])[None,:,None]
 for cap in range(10,101,10):
  pp=copy.deepcopy(p);pp['generator_reserve_mw']=float(cap)
  prior=solve_admission({**pp,'service_hour':0},fc,np.zeros(pp['arrival_hours']),'queued');assert prior['rho'] is not None
  pp['pre_service_target_admission']=prior['rho'];base=solve_admission(pp,fc,np.zeros(pp['arrival_hours']),'queued');assert base['rho'] is not None
  snap,_=_state(pp,fc);physical=compute_max_reserve(pp,snap,'queued')['max_reserve_mw'];common=min(_state(pp,v)[1] for v in sm)
  upper=min(physical,common,50.,cfg['bid_cap_mw']);val=_deadline_cap(pp,fc,'queued',upper,base['rho'],cfg)
  if cap==50:
   ref=old.query('mode=="queued" and source_scale==@x and target_scale==1')
   if len(ref):assert abs(val-ref.iloc[0].available_capacity_mw)<1e-5
  d.append(dict(source_scale=x,target_scale=1.,paired_capacity_mw=cap,available_capacity_mw=val,physical_capacity_mw=physical,sample_source_limit_mw=common,pre_service_target_admission=prior['rho'],bandwidth_gb_h=5000.,bid_cap_mw=50.,node_reducible_mw=50.))
 print('source',x,flush=True)
out=Path('outputs/paper_figures/edited/arrival_paired_capacity');out.mkdir(parents=True,exist_ok=True);pd.DataFrame(d).to_csv(out/'capacity_metrics.csv',index=False)
