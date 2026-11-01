"""候选参数独立保存；不改写主实验配置。"""
from pathlib import Path
from copy import deepcopy
import json
import numpy as np
import pandas as pd
from pypower.case14 import case14
from src.congestion_clearing import prepare,solve,scenarios

OUT=Path('outputs/results/congestion_1101');OUT.mkdir(parents=True,exist_ok=True)
n=json.load(open(OUT/'baselines/before.ipynb'))
s=''.join(n['cells'][1]['source']);ns={'np':np};exec(s[s.index('CONFIG = dict('):s.index('# 对应公式')],ns)
c=ns['CONFIG'];c.pop('reserve_requirement_fraction');c.pop('uncertainty_fraction')
c.update(thermal=['G1','G2','G6','G8'],wind_bus={'1':3,'2':13},virtual_fixed_load_mw=0.,
    solver_options=dict(OutputFlag=0,FeasibilityTol=1e-8,OptimalityTol=1e-8,Method=1,Threads=1),
    energy_segment_mw=100.,reserve_segment_mw=10.,section_bounds_mw=[-500.,500.],
    reserve_prices={'G1':[220,240,280],'G2':[160,180,200],'G6':[320,340,380],'G8':[230,250,280],'V10':[180,200,230]})
raw=case14()['bus'][:,2];areas={1:{1,2,3,4,5,7,8},2:{6,9,10,11,12,13,14}}
from pypower.ext2int import ext2int
branches=ext2int(case14())['branch'];labels=[f'{int(b[0])+1}-{int(b[1])+1}' for b in branches]
settings=json.loads((OUT/'main_config.json').read_text())['search_options']
rng=np.random.default_rng(settings['seed']);rows=[];best=-1;best_config=None
for k in range(settings['max_candidates']):
    trial=deepcopy(c)
    w1=float(rng.choice(settings['wind1_candidates_mw']));w2=float(rng.choice(settings['wind2_candidates_mw']))
    up1=float(rng.choice(settings['up1_candidates_mw']));up2=float(rng.choice(settings['up2_candidates_mw']));down1,down2=settings['down_error_mw']
    trial.update(wind_forecast_mw={'1':w1,'2':w2},wind_error_bounds_mw={'1':[-up1,down1],'2':[-up2,down2]},
                 reserve_requirement_fraction={'1':{'up':up1/w1,'down':down1/w1},'2':{'up':up2/w2,'down':down2/w2}})
    scale1=float(rng.uniform(*settings['load1_scale_range']));scale2=float(rng.uniform(*settings['load2_scale_range']))
    trial['node_load_mw']={str(i):float(raw[i-1]*(scale1 if i in areas[1] else scale2)) for i in range(1,15)}
    trial['node_load_mw']['10']=30.
    trial['line_bounds_mw']={label:[-500.,500.] for label in labels}
    # 第一阶段：放宽网络检查容量与能量可行性。
    d=prepare(trial);un=solve(d,'S1')
    if un['status']!=2:
        rows.append(dict(candidate=k,stage='unconstrained',status1=un['status'],config=json.dumps(trial,ensure_ascii=False)));continue
    _,lines,_=scenarios(un);un['model'].dispose()
    # 第二阶段：从基准与偏差包络收紧三条联络线，保留不对称上下限。
    for label in ['5-6','7-9','4-9']:
        t=lines[lines.line==label];lim=max(settings['minimum_tie_limit_mw'],float(t.flow_mw.max())*float(rng.uniform(*settings['tie_upper_scale_range'])))
        trial['line_bounds_mw'][label]=[-lim*settings['tie_reverse_scale'],lim]
    d=prepare(trial);r1=solve(d,'S1');r2=solve(d,'S2')
    row=dict(candidate=k,stage='constrained',status1=r1['status'],status2=r2['status'],config=json.dumps(trial,ensure_ascii=False))
    if r1['status']==2 and r2['status']==2:
        a,al,_=scenarios(r1);b,bl,_=scenarios(r2)
        p1=r1['energy_price'];p2=r2['energy_price'];ix1=[i-1 for i in areas[1]];ix2=[i-1 for i in areas[2]]
        congestion=sum(r1['line_dual'][i]>1e-5 for i,label in enumerate(labels) if label in ['5-6','7-9','4-9'])
        internal=max(r1['line_dual'][i] for i,label in enumerate(labels) if label not in ['5-6','7-9','4-9'])
        saving=r1['objective']-r2['objective'];virtual=r2['r'].get(('V10','up'),0)
        # 公共场景：区域1零偏差，区域2最大负偏差。
        sa=a[(a.error1_mw==0)&(a.error2_mw==-up2)].iloc[0];sb=b[(b.error1_mw==0)&(b.error2_mw==-up2)].iloc[0]
        row.update(saving=saving,virtual=virtual,congested_ties=congestion,internal_dual=internal,
            energy_gap1=float(np.mean(p1[ix2])-np.mean(p1[ix1])),energy_spread2=float(np.ptp(p2)),
            reserve_gap1=r1['reserve_price'][2,'up']-r1['reserve_price'][1,'up'],
            remote_reduction=sa.remote_up_mw-sb.remote_up_mw,base_tie1=sa.base_tie_mw,
            min_tie_headroom2=float(bl[bl.is_tie].headroom_mw.min()))
        flags=[congestion>0,internal<1e-5,saving>1e-3,virtual>1e-3,row['energy_gap1']>1e-3,
               row['reserve_gap1']>1e-3,row['remote_reduction']>1e-3,row['energy_spread2']<1e-4,
               row['min_tie_headroom2']>1.,sa.base_tie_mw>0]
        score=sum(flags)*100+min(max(saving,0)/10000,9)+congestion
        row['score']=score;row['flags']=str(flags)
        if score>best:
            best=score;best_config=deepcopy(trial)
            (OUT/'candidate_selected.json').write_text(json.dumps(trial,ensure_ascii=False,indent=2))
            print('BEST',k,{a:b for a,b in row.items() if a not in ('config',)},flush=True)
    for r in [r1,r2]:
        if r['status']==2:r['model'].dispose()
    rows.append(row)
    if k%50==0: pd.DataFrame(rows).to_csv(OUT/'parameter_candidates.csv',index=False)
    if best>=1000:break
pd.DataFrame(rows).to_csv(OUT/'parameter_candidates.csv',index=False)
print('DONE',len(rows),best,flush=True)
