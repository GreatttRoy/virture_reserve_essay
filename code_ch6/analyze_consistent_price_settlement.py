"""Reprice fixed S3 awards with complete, attained full-LP dual vectors."""
import json
from pathlib import Path

import pandas as pd

from .common import RESULTS, ROOT, Progress, exported_csv_matches, sha256, write_csv
from .economics import allocate_revenue


TAG='diag_demand3p5_fixed'


def main():
    tag=TAG
    status=json.loads((RESULTS/f'{tag}_status.json').read_text(encoding='utf-8'))
    if status.get('SCED_status')!=2 or not status.get('exports_complete'):
        raise ValueError('Complete SCED result required')
    if not exported_csv_matches(RESULTS/f'{tag}_reserve.csv',status['export_sha256']['reserve']):
        raise ValueError('Reserve result hash mismatch')
    for kind in ('independent_audit','robust_box_audit'):
        if json.loads((RESULTS/f'{tag}_{kind}.json').read_text(encoding='utf-8')).get('status')!='PASS':
            raise ValueError(f'{kind} not PASS')
    manifest=pd.read_csv(RESULTS/f'{tag}_consistent_price_vectors_manifest.csv')
    for row in manifest.itertuples():
        if sha256(ROOT/row.path)!=row.sha256:raise ValueError(f'Source changed: {row.path}')
    vectors=pd.read_csv(RESULTS/f'{tag}_consistent_price_vectors.csv')
    periods=pd.read_csv(RESULTS/f'{tag}_period_settlement.csv')
    members=pd.read_csv(RESULTS/f'{tag}_member_economics.csv').set_index('consortium')
    if (set(vectors.t)!=set(range(40,48)) or
            (vectors.max_constraint_violation>1e-5).any() or
            ((vectors.base_objective_CNY-vectors.restored_objective_CNY).abs()>1e-3).any()):
        raise ValueError('Candidate vector is not validated for restored base LP')
    lookup={}
    for label,group in vectors.groupby('vector'):
        if len(group)!=8:raise ValueError(f'{label}: incomplete service window')
        lookup[label]=group.set_index('t').price_CNY_MWh.to_dict()
    lookup['original_export']=vectors[vectors.vector=='rebuilt_base'].set_index('t').original_export_price_CNY_MWh.to_dict()
    progress=Progress(2+len(lookup)*len(members),'一致价格向量成员结算')
    progress.step(f'{len(lookup)}组完整价格向量、{len(members)}个联合体来源核验通过')
    output=[]
    for label,prices in lookup.items():
        for name,m in members.iterrows():
            rows=periods[periods.consortium==name]
            if len(rows)!=96:raise ValueError(f'{name}: expected 96 periods')
            revenue=dco=go=0.
            for row in rows.itertuples():
                if row.quantity_MW<=1e-8:continue
                if row.t not in prices:raise ValueError('Award outside service window')
                if abs(row.revenue_CNY-row.quantity_MW*.25*row.clearing_price_CNY_MWh)>1e-5:
                    raise ValueError('Original period revenue mismatch')
                amount=row.quantity_MW*.25*prices[row.t]
                d,g=allocate_revenue(amount,row.DCO_bid_cost_CNY,row.GO_bid_cost_CNY)
                revenue+=amount;dco+=d;go+=g
            dco_cost=m.DCO_income-m.DCO_net_before_opportunity
            go_bid_proxy=m.GO_income-m.GO_profit_using_bid_cost_proxy
            output.append(dict(run_id=tag,price_vector=label,consortium=name,
                               award_MWh=rows.quantity_MW.sum()*.25,
                               consortium_revenue_CNY=revenue,
                               DCO_income_CNY=dco,GO_income_CNY=go,
                               DCO_increment_over_DR_CNY=dco-dco_cost-m.DR_outside_option_CNY,
                               GO_profit_bid_cost_proxy_CNY=go-go_bid_proxy,
                               bilateral_proxy_space_CNY=revenue-dco_cost-m.DR_outside_option_CNY-go_bid_proxy,
                               scope='固定出清与分账权重；完整LP对偶向量；GO成本为报价代理'))
            progress.step(f'{label}/{name}：DCO相对DR {dco-dco_cost-m.DR_outside_option_CNY:.2f}元')
    result=RESULTS/f'{tag}_consistent_price_member_settlement.csv'
    write_csv(result,output);result.write_bytes(result.read_bytes().replace(b'\r\n',b'\n'))
    base=pd.DataFrame(output).query("price_vector=='original_export'").set_index('consortium')
    for name,m in members.iterrows():
        if abs(base.loc[name,'consortium_revenue_CNY']-m.consortium_revenue)>1e-5 or abs(base.loc[name,'DCO_increment_over_DR_CNY']-m.DCO_increment_over_DR)>1e-5:
            raise ValueError(f'{name}: original export reproduction mismatch')
    sources=[RESULTS/f'{tag}_{s}' for s in ('status.json','reserve.csv','period_settlement.csv',
             'member_economics.csv','independent_audit.json','robust_box_audit.json',
             'consistent_price_vectors.csv','consistent_price_vectors_manifest.csv')]
    sources += [Path(__file__),Path(__file__).with_name('economics.py'),result]
    out=RESULTS/f'{tag}_consistent_price_member_settlement_manifest.csv'
    write_csv(out,[dict(path=str(p.resolve().relative_to(ROOT.resolve())),sha256=sha256(p)) for p in sources])
    out.write_bytes(out.read_bytes().replace(b'\r\n',b'\n'))
    progress.step('成员结算表与来源清单完成')


if __name__=='__main__':main()
