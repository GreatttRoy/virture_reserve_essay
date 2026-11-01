"""校验第一次画图修改的数据口径及不重复分配。"""
from pathlib import Path
import json
import numpy as np
import pandas as pd

out=Path('outputs/results/congestion_1101')
c=json.loads((out/'simulation_parameters.json').read_text())
segments=pd.read_csv(out/'segments.csv');prices=pd.read_csv(out/'prices.csv')
alloc=pd.read_csv(out/'allocations.csv');awards=pd.read_csv(out/'reserve_awards.csv')
energy=pd.read_csv(out/'figure_3_energy_segments.csv');reserve=pd.read_csv(out/'figure_4_reserve_segments.csv')
demands=pd.read_csv(out/'figure_3_energy_demands.csv');r_demand=pd.read_csv(out/'figure_4_reserve_demands_prices.csv')
nodes=pd.read_csv(out/'figure_2_node_prices.csv');components=pd.read_csv(out/'energy_price_components.csv')
checks=[]
def equivalent(left,right):
    try:
        pd.testing.assert_frame_equal(left,right,check_dtype=False,rtol=1e-10,atol=1e-10)
        return True
    except AssertionError:
        return False
def check(name,condition,detail):
    checks.append(dict(check=name,passed=bool(condition),detail=str(detail)))
    if not condition:raise AssertionError(checks[-1])

# 完整原始报价和中标，不遗漏未中标资源，不对区域服务分配伪造档位。
for kind,shown in [('energy',energy),('reserve',reserve)]:
    actual=segments.query('kind==@kind').reset_index(drop=True)
    check(kind+'_原始全部报价中标逐行一致',equivalent(shown,actual),len(shown))
    check(kind+'_唯一分档',not shown.duplicated(['scheme','resource','direction','segment']).any(),len(shown))

area_buses={1:{1,2,3,4,5,7,8},2:{6,9,10,11,12,13,14}}
for a,buses in area_buses.items():
    expected=sum(c['node_load_mw'][str(i)] for i in buses)
    actual=demands.query('kind=="area_gross_load" and area==@a').demand_mw.iloc[0]
    check(f'区域{a}负荷',abs(actual-expected)<1e-8,(actual,expected))
load=sum(c['node_load_mw'].values());wind=sum(c['wind_forecast_mw'].values())
check('全系统负荷',abs(demands.query('kind=="system_gross_load"').demand_mw.iloc[0]-load)<1e-8,load)
check('全系统火电需求扣除风电',abs(demands.query('kind=="system_thermal_requirement"').demand_mw.iloc[0]-(load-wind))<1e-8,load-wind)
for scheme in ['S1','S2']:
    for direction in ['up','down']:
        tab=r_demand.query('scheme==@scheme and direction==@direction').set_index('area')
        expected=sum(c['wind_forecast_mw'][str(a)]*c['reserve_requirement_fraction'][str(a)][direction] for a in (1,2))
        check(f'{scheme}_{direction}_区域需求之和',abs(tab.loc[0,'demand_mw']-expected)<1e-8,expected)
        got=alloc.query('scheme==@scheme and direction==@direction').groupby('resource').reserve_mw.sum()
        actual=awards.query('scheme==@scheme and direction==@direction').set_index('resource').reserve_mw
        diff=(got.reindex(actual.index,fill_value=0)-actual).abs().max()
        check(f'{scheme}_{direction}_资源分配不重复',diff<1e-7,diff)
expected=prices.query('kind=="energy" and bus in [5,6,7,9,4]').sort_values(['scheme','bus']).reset_index(drop=True)
actual=nodes.sort_values(['scheme','bus']).reset_index(drop=True)
check('五节点电价数据一致',equivalent(actual,expected),len(nodes))
check('节点电价分项求和',np.max(abs(components.reconstructed_price-components.nodal_price))<1e-6,
      np.max(abs(components.reconstructed_price-components.nodal_price)))
pd.DataFrame(checks).to_csv(out/'figure_revision_checks.csv',index=False)
print(pd.DataFrame(checks).to_string(index=False))
