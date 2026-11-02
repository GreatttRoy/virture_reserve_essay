"""共享计算核回归与服务区域分档结算边界。"""
import json
from pathlib import Path
from copy import deepcopy
import types
import numpy as np
import pandas as pd
from src import congestion_clearing as market
from src.ch4_congestion_integration import settle_virtual,settle_resources

out=Path('outputs/ch4_congestion_1101');checks=[]
def check(name,condition,detail):
 checks.append(dict(check=name,passed=bool(condition),detail=str(detail)))
 if not condition:raise AssertionError(checks[-1])
old=types.ModuleType('before_market');old.__file__=str(out/'baselines/congestion_clearing.py')
exec(compile(Path(old.__file__).read_text(),old.__file__,'exec'),old.__dict__)
pure=json.loads(Path('outputs/results/congestion_1101/simulation_parameters.json').read_text())
for s in ['S1','S2']:
 a=old.solve(old.prepare(pure),s);b=market.solve(market.prepare(pure),s)
 check(s+'_四机组目标不变',abs(a['objective']-b['objective'])<1e-6,(a['objective'],b['objective']))
 check(s+'_节点电价不变',np.max(abs(a['energy_price']-b['energy_price']))<1e-6,0)
 check(s+'_容量分配不变',all(abs(a['allocation'][k]-v)<1e-6 for k,v in b['allocation'].items()),0)
 a['model'].dispose();b['model'].dispose()
# 不同服务价格、非等中标档位和部分中标，避免只验证均价退化情况。
data={'config':{'dt_hours':2},'area':{'V10':2}}
r=dict(scheme='S2',r={('V10','up'):30.},q={('V10','up',0):5.,('V10','up',1):10.,('V10','up',2):15.},
 allocation={('V10',1,'up'):10.,('V10',2,'up'):20.},reserve_price={(1,'up'):100.,(2,'up'):200.})
offer=pd.DataFrame(dict(increment_mw=[10,10,20],lambda_dco=[10,20,30],lambda_go=[90,80,70],lambda_profit=[0,0,0],lambda_joint=[100,100,100]))
a,detail=settle_virtual(data,r,offer);payments=settle_resources(data,r)
check('两服务区域总收入',abs(a.consortium_revenue.sum()-10000)<1e-7,a.consortium_revenue.sum())
check('按实际中标容量比例分档',np.allclose(a.consortium_revenue,[10000/6,10000/3,5000]),a.consortium_revenue.tolist())
check('DCO和GO分成守恒',np.allclose(a.dco_revenue+a.go_revenue,a.consortium_revenue),0)
check('服务分档交叉表守恒',abs(detail.payment.sum()-payments.payment.sum())<1e-7,detail.payment.sum())
r0=deepcopy(r);r0['r'][('V10','up')]=0;r0['q']={k:0 for k in r0['q']};r0['allocation']={k:0 for k in r0['allocation']}
a,_=settle_virtual(data,r0,offer);check('零中标零收入零成本',a[['consortium_revenue','dco_revenue','go_revenue','dco_bid_cost']].abs().to_numpy().max()==0,0)
pd.DataFrame(checks).to_csv(out/'regression_checks.csv',index=False);print(pd.DataFrame(checks).to_string(index=False))
