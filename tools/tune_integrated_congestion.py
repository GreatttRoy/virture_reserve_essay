"""六机组主场景候选搜索；只写候选目录，不改笔记本显式配置。"""
from pathlib import Path
from copy import deepcopy
import json
import numpy as np
import pandas as pd
from pypower.case14 import case14
from pypower.ext2int import ext2int
from src.congestion_clearing import prepare,solve,scenarios

OUT=Path('outputs/ch4_congestion_1101');TRIAL=OUT/'parameter_trials';TRIAL.mkdir(parents=True,exist_ok=True)
base=json.loads(Path('outputs/results/congestion_1101/simulation_parameters.json').read_text())
base.update(output_dir=str(OUT),thermal=['G1','G2','G3','G6','G8','G9'],
    resource_bus={'G1':1,'G2':2,'G3':3,'G6':6,'G8':8,'G9':9,'V10':10},
    wind_bus={'1':4,'2':13},virtual_baseline_mw=60.,virtual_fixed_load_mw=10.,section_bounds_mw=[-2000.,2000.])
base['energy_prices']['G3']=[191,231,281,341,411];base['energy_prices']['G9']=[324,364,384,404,424]
base['reserve_prices']['G3']=[170,190,210];base['reserve_prices']['G9']=[330,350,390]
base['reserve_resource_sets']={
 'S1':dict(ordinary_thermal=base['thermal'].copy(),paired_thermal=[],virtual=[]),
 'S2':dict(ordinary_thermal=['G1','G3','G6','G8','G9'],paired_thermal=['G2'],virtual=['V10'])}
offers=pd.read_csv('outputs/ch4_1030/ch3/offer_curve.csv').query('mode=="queued"').reset_index(drop=True)
base['reserve_prices']['V10']=offers.lambda_joint.tolist()
settings=dict(seed=11022026,max_candidates=2200,load1_scale_range=[1.6,3.8],load2_scale_range=[7.,14.],
 wind1_candidates=[40,60,80,100,120,160],wind2_candidates=[120,160,180,200],
 initial_area1_candidates=[0,25,50,75,100,125,150],initial_area2_candidates=[200,250,300,350],
 up1_candidates=[6,10,15,20],up2_candidates=[90,100,110,120,130,140],
 error_cover_ratio_range=[.70,.98],tie_limit_factors=[.68,1.03],
 main_dr_net_reference=231.,profit_target_factor=1.1,min_saving_fraction=.01,min_area2_cost_ratio=1.1,
 min_headroom_mw=1.,dual_tolerance=1e-5)
(OUT/'search_settings.json').write_text(json.dumps(settings,indent=2))
raw=case14()['bus'][:,2];branches=ext2int(case14())['branch'];labels=[f'{int(b[0])+1}-{int(b[1])+1}' for b in branches]
area1={1,2,3,4,5,7,8};ties=['5-6','7-9','4-9'];rng=np.random.default_rng(settings['seed']);rows=[];best=-1
for k in range(settings['max_candidates']):
 c=deepcopy(base);w1=float(rng.choice(settings['wind1_candidates']));w2=float(rng.choice(settings['wind2_candidates']))
 ru1=float(rng.choice(settings['up1_candidates']));ru2=float(rng.choice(settings['up2_candidates']))
 if ru1+ru2>175:continue
 delta1=min(.95*w1,ru1*rng.uniform(*settings['error_cover_ratio_range']));delta2=min(.95*w2,ru2*rng.uniform(*settings['error_cover_ratio_range']))
 down1=float(rng.choice([5,8,10]));down2=float(rng.choice([8,10,15,20]))
 c.update(wind_forecast_mw={'1':w1,'2':w2},wind_error_bounds_mw={'1':[-delta1,down1*.8],'2':[-delta2,down2*.8]},
  reserve_requirement_fraction={'1':{'up':ru1/w1,'down':down1/w1},'2':{'up':ru2/w2,'down':down2/w2}})
 a1=rng.uniform(*settings['load1_scale_range']);a2=rng.uniform(*settings['load2_scale_range'])
 c['node_load_mw']={str(i):round(float(raw[i-1]*(a1 if i in area1 else a2)),2) for i in range(1,15)};c['node_load_mw']['10']=60.
 c['initial_power_mw']={g:float(rng.choice(settings['initial_area1_candidates'] if g in ['G1','G2','G3','G8'] else settings['initial_area2_candidates'])) for g in c['thermal']}
 c['line_bounds_mw']={line:[-2000.,2000.] for line in labels}
 d=prepare(c);un=solve(d,'S1')
 if un['status']!=2:
  rows.append(dict(candidate=k,status='unconstrained_infeasible',config=json.dumps(c)));continue
 _,ln,_=scenarios(un);un['model'].dispose()
 for line in ties:
  tab=ln[ln.line==line];hi=max(5.,tab.flow_mw.max()*rng.uniform(*settings['tie_limit_factors']));lo=-max(hi,abs(tab.flow_mw.min()))*1.2
  c['line_bounds_mw'][line]=[round(lo,3),round(hi,3)]
 d=prepare(c);s1=solve(d,'S1');s2=solve(d,'S2');row=dict(candidate=k,status1=s1['status'],status2=s2['status'],config=json.dumps(c))
 if s1['status']==s2['status']==2:
  sc1,l1,_=scenarios(s1);sc2,l2,_=scenarios(s2)
  counts=sum(s1['line_dual'][labels.index(line)]>settings['dual_tolerance'] for line in ties)
  minmargin=float(l2.headroom_mw.min());internal=float(l1[~l1.is_tie].headroom_mw.min());saving=(s1['objective']-s2['objective'])/s1['objective']
  def costarea(r,a):
   return sum(c['energy_prices'][g][seg]*v for (g,seg),v in r['e'].items() if d['area'][g]==a)+sum(c['reserve_prices'][g][seg]*v for (g,dr,seg),v in r['q'].items() if d['area'][g]==a)
  ratio=costarea(s1,2)/costarea(s1,1)
  income=sum(s2['reserve_price'][a,'up']*s2['allocation']['V10',a,'up'] for a in (1,2));award=s2['r']['V10','up']
  profit=sum((income*v/award if award>1e-8 else 0.)*float(offers.iloc[seg].lambda_dco/(offers.iloc[seg].lambda_dco+offers.iloc[seg].lambda_go))-v*float(offers.iloc[seg].lambda_dco) for (g,dr,seg),v in s2['q'].items() if g=='V10' and dr=='up')
  shadow2=float(s2['line_dual'].max());baseflow=float(sc1.base_tie_mw.iloc[0])
  flags=[counts>=2,minmargin>=1.,shadow2<1e-5,internal>1.,saving>.01,ratio>=1.1,profit>=254.1,award>0,baseflow>0]
  score=sum(flags)*100+min(max(saving,0),.1)*10+counts
  row.update(congested=counts,minmargin2=minmargin,internal_margin1=internal,saving_fraction=saving,area2_ratio=ratio,
   dco_profit=profit,virtual_award=award,shadow2=shadow2,base_tie1=baseflow,flags=str(flags),score=score)
  if score>best:
   best=score;(TRIAL/'best_candidate.json').write_text(json.dumps(c,ensure_ascii=False,indent=2));print('BEST',k,{key:val for key,val in row.items() if key not in ('config',)},flush=True)
  if all(flags):
   (TRIAL/'accepted_candidate.json').write_text(json.dumps(c,ensure_ascii=False,indent=2));rows.append(row)
   s1['model'].dispose();s2['model'].dispose();break
 for r in [s1,s2]:
  if r['status']==2:r['model'].dispose()
 rows.append(row)
 if k%50==0:pd.DataFrame(rows).to_csv(TRIAL/'candidates.csv',index=False)
pd.DataFrame(rows).to_csv(TRIAL/'candidates.csv',index=False);print('DONE',len(rows),'best',best,flush=True)
