"""有意义的边界回归；不会改主实验参数或结果。"""
import json
from copy import deepcopy
from pathlib import Path
import numpy as np
from src.congestion_clearing import prepare,solve,scenarios,benders


def verify(config):
    checks=[]
    def record(name,passed,detail):
        checks.append(dict(check=name,passed=bool(passed),detail=str(detail)))
        if not passed:raise AssertionError(checks[-1])
    # 同一资源集合下，方案标签不能改变最优值。
    same=deepcopy(config);same['reserve_resource_sets']['S2']=deepcopy(same['reserve_resource_sets']['S1'])
    d=prepare(same);a=solve(d,'S1');b=solve(d,'S2')
    record('相同资源集合标签不影响结果',a['status']==b['status']==2 and abs(a['objective']-b['objective'])<1e-6,(a.get('objective'),b.get('objective')))
    a['model'].dispose();b['model'].dispose()
    # 零误差：场景潮流应还原基准，备用采购需求仍保持原值。
    zero=deepcopy(config);zero['wind_error_bounds_mw']={'1':[0.,0.],'2':[0.,0.]}
    r=solve(prepare(zero),'S2');s,l,_=scenarios(r)
    record('零偏差无实际备用调用',s.reserve_increment_mw.abs().max()<1e-6 and np.max(abs(l.flow_mw-l.base_flow_mw))<1e-6,s.reserve_increment_mw.abs().max())
    r['model'].dispose()
    # 需求下限不等于响应义务；降低采购需求仍必须覆盖既定物理偏差。
    low=deepcopy(config);low['reserve_requirement_fraction']['2']['up']=.05
    r=solve(prepare(low),'S2')
    total=sum(v for (g,d),v in r['r'].items() if d=='up')
    needed=sum(-v[0] for v in low['wind_error_bounds_mw'].values())
    record('低采购需求仍覆盖同时负偏差',total>=needed-1e-6,(total,needed));r['model'].dispose()
    # 完全放宽网络：不能仍出现由旧参数残留造成的能量价差。
    loose=deepcopy(config);loose['line_bounds_mw']={k:[-5000.,5000.] for k in loose['line_bounds_mw']};loose['section_bounds_mw']=[-5000.,5000.]
    r=solve(prepare(loose),'S1')
    record('放宽网络能量同价',r['energy_price'].ptp()<1e-5,r['energy_price'].ptp());r['model'].dispose()
    # 所有跨区线路封为零，区域2的负偏差超过本地30 MW正备用，必须不可行。
    tight=deepcopy(config)
    for line in ['5-6','7-9','4-9']:tight['line_bounds_mw'][line]=[-1e-7,1e-7]
    r=solve(prepare(tight),'S1');record('不足的本地容量与封锁网络判不可行',r['status']==3,r['status'])
    # Benders有限界证书回归：不得错误排除完整模型最优点。
    data=prepare(config)
    for scheme in ['S1','S2']:
        r=solve(data,scheme);bd=benders(data,scheme)
        record(scheme+'_Benders目标一致',abs(bd['upper']-r['objective'])<1e-5,(bd['upper'],r['objective']))
        for k,cut in enumerate(bd['cuts']):
            if cut['kind']=='feasibility':
                value=sum(cut['ray'][g]*(r['p'][g]-cut['point'][g]) for g in r['p'])-cut['proof']
                record(f'{scheme}_Farkas割{k}保留已知可行最优点',value>=-1e-6,value)
        r['model'].dispose()
    return checks

if __name__=='__main__':
    c=json.loads(Path('outputs/results/congestion_1101/main_config.json').read_text())
    checks=verify(c);print(json.dumps(checks,ensure_ascii=False,indent=2))
    Path(c['output_dir'],'boundary_checks.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2)+'\n')
