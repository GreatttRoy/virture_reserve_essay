"""独立核对备用身份、逐点恢复及配套替换；可在项目根目录运行。"""
import copy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from src.ch4_integration import select_reserve_sets
from src.generator_availability import case_inputs


def main():
    thermal=['G1','G2','G3','G6','G8','G9']
    area=dict(G1=1,G2=1,G3=1,G6=2,G8=1,G9=2,V2=1,V10=2)
    settings=dict(offer_mode='queued',paired_go_curve=[[10,150],[10,160],[10,180]],
        reserve_resource_sets=dict(
            S1=dict(ordinary_thermal=thermal[:],paired_thermal=[],virtual=[]),
            S2=dict(ordinary_thermal=[g for g in thermal if g!='G2'],paired_thermal=['G2'],virtual=['V10'])))
    ns=dict(CH4_CONFIG=settings,THERMAL=thermal,VIRTUAL=['V2','V10'],AREA=area,
        RESERVE_PRICE=dict(G1=[220,240,280],G2=[160,180,200],G3=[170,190,210],G6=[320,340,380],G8=[230,250,280],G9=[330,350,390]))
    offer=pd.DataFrame([dict(mode='queued',lower_gb=k*10,upper_gb=(k+1)*10,lower_mw=k*10,upper_mw=(k+1)*10,
        increment_mw=10,lambda_dco=20,lambda_go=price,lambda_profit=19,lambda_joint=price+39) for k,price in enumerate([150,160,180])])
    costs=pd.DataFrame([dict(mode='queued',migration_gb=k*10,reserve_mw=k*10,dco_cost=k*200,generator_cost=0,total_cost=k*200) for k in range(4)])
    chapter=dict(parameters=dict(generator_curve=settings['paired_go_curve'],alpha=[1,1],dt=1,
        tolerance=1e-7,offer_migration_gb=[0,10,20,30],lambda_profit=19),offers=offer,costs=costs)
    frozen=copy.deepcopy(settings)
    for scheme in ('S1','S2'):
        old=select_reserve_sets(settings,scheme,thermal,ns['VIRTUAL'],area)
        assert 'energy_only_thermal' not in old  # 老接口返回形状兼容
        for removed in thermal:
            _,chosen,new_offer,_,replacement=case_inputs(ns,chapter,dict(receiving_area=1),scheme,removed)
            assert chosen['energy_only_thermal']==[removed] and removed not in chosen['eligible']
            if scheme=='S2' and removed=='G2':
                assert replacement=='G3' and chosen['paired_thermal']==['G3'] and 'G3' not in chosen['eligible']
                np.testing.assert_allclose(new_offer.lambda_go,[170,190,210])
                np.testing.assert_allclose(new_offer.lambda_dco,offer.lambda_dco)
            elif scheme=='S2':
                assert chosen['paired_thermal']==['G2']
                pd.testing.assert_frame_equal(new_offer,offer)
        _,restored,_,_,_=case_inputs(ns,chapter,dict(receiving_area=1),scheme,'')
        assert restored['energy_only_thermal']==[] and restored['eligible']==old['eligible']
    assert settings==frozen
    broken=copy.deepcopy(settings)
    broken['reserve_resource_sets']['S2']['energy_only_thermal']=['G2']
    try:
        select_reserve_sets(broken,'S2',thermal,ns['VIRTUAL'],area)
    except ValueError:
        pass
    else:
        raise AssertionError('重叠身份未拒绝')
    print('备用身份兼容、单台退出与恢复、配套替换报价、输入不变及重叠拒绝：通过')


if __name__=='__main__':
    main()
