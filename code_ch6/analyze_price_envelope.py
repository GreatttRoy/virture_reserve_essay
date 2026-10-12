"""Conservative member-settlement envelope from local SCED price intervals.

The per-period extrema need not be jointly attainable dual vectors. This is
a stress test of a fixed dispatch and the manuscript's existing split rule,
not a replacement market clearing or an alternative pricing policy.
"""
import json
from pathlib import Path

import pandas as pd

from .common import RESULTS, ROOT, Progress, exported_csv_matches, sha256, write_csv
from .economics import allocate_revenue


TAG='diag_demand3p5_fixed'


def classify(lower,upper):
    if abs(lower)<=1e-6 and abs(upper)<=1e-6:return 'ZERO_FOR_ALL_LOCAL_BOUNDS'
    if lower>1e-6:return 'POSITIVE_FOR_ALL_LOCAL_BOUNDS'
    if upper<-1e-6:return 'NEGATIVE_FOR_ALL_LOCAL_BOUNDS'
    return 'SIGN_DEPENDS_ON_PRICE_SELECTION'


def main():
    tag=TAG
    status=json.loads((RESULTS/f'{tag}_status.json').read_text(encoding='utf-8'))
    if status.get('SCED_status')!=2 or not status.get('exports_complete'):
        raise ValueError('Complete SCED source required')
    for kind in ('independent_audit','robust_box_audit'):
        audit=json.loads((RESULTS/f'{tag}_{kind}.json').read_text(encoding='utf-8'))
        if audit.get('status')!='PASS':raise ValueError(f'{kind} not PASS')
    period_path=RESULTS/f'{tag}_period_settlement.csv'
    member_path=RESULTS/f'{tag}_member_economics.csv'
    price_path=RESULTS/f'{tag}_full_SCED_price_service_window.csv'
    periods=pd.read_csv(period_path)
    members=pd.read_csv(member_path).set_index('consortium')
    price_rows=pd.read_csv(price_path).set_index('t')
    if len(price_rows)!=8 or set(price_rows.index)!=set(range(40,48)):
        raise ValueError('All eight service-period price rows required')
    if not (price_rows.exported_within_difference_interval.all() and
            price_rows.rebuilt_within_difference_interval.all() and
            (price_rows.classification!='NEEDS_REVIEW').all()):
        raise ValueError('Unverified local price interval')
    reserve=RESULTS/f'{tag}_reserve.csv'
    if not exported_csv_matches(reserve,status['export_sha256']['reserve']):
        raise ValueError('Reserve result hash mismatch')
    progress=Progress(3+len(members),'逐时价格与成员收益包络')
    progress.step('8个差分区间、成员表及审计状态通过')
    detail=[];summary=[]
    for name,m in members.iterrows():
        member_periods=periods[periods.consortium==name].sort_values('t')
        if len(member_periods)!=96:
            raise ValueError(f'{name}: expected 96 settlement periods')
        low_revenue=high_revenue=low_dco=high_dco=low_go=high_go=0.
        for row in member_periods.itertuples():
            if row.quantity_MW<=1e-8:
                continue
            if row.t not in price_rows.index:
                raise ValueError('Award outside audited service window')
            p=price_rows.loc[row.t]
            if abs(row.clearing_price_CNY_MWh-p.exported_price_CNY_MWh)>1e-5:
                raise ValueError('Original period price differs from audited export')
            if abs(row.revenue_CNY-row.quantity_MW*.25*row.clearing_price_CNY_MWh)>1e-5:
                raise ValueError('Original revenue does not match quantity and price')
            old_dco,old_go=allocate_revenue(row.revenue_CNY,row.DCO_bid_cost_CNY,row.GO_bid_cost_CNY)
            if abs(old_dco-row.DCO_income_CNY)>1e-5 or abs(old_go-row.GO_income_CNY)>1e-5:
                raise ValueError('Original member split does not match cost weights')
            low=min(p.backward_difference_CNY_MWh,p.forward_difference_CNY_MWh)
            high=max(p.backward_difference_CNY_MWh,p.forward_difference_CNY_MWh)
            lr=row.quantity_MW*.25*low;hr=row.quantity_MW*.25*high
            ld,lg=allocate_revenue(lr,row.DCO_bid_cost_CNY,row.GO_bid_cost_CNY)
            hd,hg=allocate_revenue(hr,row.DCO_bid_cost_CNY,row.GO_bid_cost_CNY)
            low_revenue+=lr;high_revenue+=hr
            low_dco+=ld;high_dco+=hd;low_go+=lg;high_go+=hg
            detail.append(dict(run_id=tag,consortium=name,t=row.t,quantity_MW=row.quantity_MW,
                               original_price_CNY_MWh=row.clearing_price_CNY_MWh,
                               local_lower_price_CNY_MWh=low,local_upper_price_CNY_MWh=high,
                               original_revenue_CNY=row.revenue_CNY,
                               lower_revenue_CNY=lr,upper_revenue_CNY=hr,
                               original_DCO_income_CNY=row.DCO_income_CNY,
                               lower_DCO_income_CNY=ld,upper_DCO_income_CNY=hd,
                               original_GO_income_CNY=row.GO_income_CNY,
                               lower_GO_income_CNY=lg,upper_GO_income_CNY=hg))
        if abs(member_periods.DCO_income_CNY.sum()-m.DCO_income)>1e-5 or abs(member_periods.GO_income_CNY.sum()-m.GO_income)>1e-5:
            raise ValueError(f'{name}: period/member income mismatch')
        dco_other_cost=m.DCO_income-m.DCO_net_before_opportunity
        go_proxy_cost=m.GO_income-m.GO_profit_using_bid_cost_proxy
        low_dco_increment=low_dco-dco_other_cost-m.DR_outside_option_CNY
        high_dco_increment=high_dco-dco_other_cost-m.DR_outside_option_CNY
        low_go_profit=low_go-go_proxy_cost
        high_go_profit=high_go-go_proxy_cost
        low_joint_space=low_revenue-dco_other_cost-m.DR_outside_option_CNY-go_proxy_cost
        high_joint_space=high_revenue-dco_other_cost-m.DR_outside_option_CNY-go_proxy_cost
        summary.append(dict(run_id=tag,consortium=name,
                            original_award_MWh=float(member_periods.quantity_MW.sum()*.25),
                            original_revenue_CNY=m.consortium_revenue,
                            lower_revenue_CNY=low_revenue,upper_revenue_CNY=high_revenue,
                            original_DCO_increment_over_DR_CNY=m.DCO_increment_over_DR,
                            lower_DCO_increment_over_DR_CNY=low_dco_increment,
                            upper_DCO_increment_over_DR_CNY=high_dco_increment,
                            DCO_sign_class=classify(low_dco_increment,high_dco_increment),
                            original_GO_profit_bid_proxy_CNY=m.GO_profit_using_bid_cost_proxy,
                            lower_GO_profit_bid_proxy_CNY=low_go_profit,
                            upper_GO_profit_bid_proxy_CNY=high_go_profit,
                            GO_proxy_sign_class=classify(low_go_profit,high_go_profit),
                            lower_bilateral_proxy_space_CNY=low_joint_space,
                            upper_bilateral_proxy_space_CNY=high_joint_space,
                            bilateral_proxy_sign_class=classify(low_joint_space,high_joint_space),
                            scope='逐时局部价格区间的独立求和外包络；极端值未证可同时实现'))
        progress.step(f'{name}：DCO-DR [{low_dco_increment:.2f}, {high_dco_increment:.2f}]元')
    detail_path=RESULTS/f'{tag}_price_envelope_periods.csv'
    summary_path=RESULTS/f'{tag}_price_envelope_members.csv'
    for path,rows in ((detail_path,detail),(summary_path,summary)):
        write_csv(path,rows);path.write_bytes(path.read_bytes().replace(b'\r\n',b'\n'))
    progress.step('逐时与成员CSV写入完成')
    sources=[RESULTS/f'{tag}_{suffix}' for suffix in
             ('status.json','reserve.csv','period_settlement.csv','member_economics.csv',
              'independent_audit.json','robust_box_audit.json',
              'full_SCED_price_service_window.csv','full_SCED_price_service_window_manifest.csv')]
    sources += [Path(__file__),Path(__file__).with_name('economics.py'),detail_path,summary_path]
    manifest=RESULTS/f'{tag}_price_envelope_manifest.csv'
    write_csv(manifest,[dict(path=str(path.resolve().relative_to(ROOT.resolve())),sha256=sha256(path))
                        for path in sources])
    manifest.write_bytes(manifest.read_bytes().replace(b'\r\n',b'\n'))
    progress.step('来源哈希清单完成')


if __name__=='__main__':main()
