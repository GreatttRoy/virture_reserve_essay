"""Independent artifact-based validation of the 6.2.5 price sensitivity experiment."""
import hashlib
import itertools
import json
from pathlib import Path

import nbformat
import numpy as np
import pandas as pd
from pypower.case14 import case14
from pypower.ext2int import ext2int
from pypower.makeBdc import makeBdc
from scipy.sparse.linalg import spsolve


def main():
    out=Path('outputs/ch4_price_1030'); tol=1e-5;checks=[]
    def check(name,passed):checks.append(dict(check=name,passed=bool(passed)))
    manifest=json.loads((out/'run_manifest.json').read_text())
    config=manifest['config'];metrics=pd.read_csv(out/'metrics.csv')
    notebook=nbformat.read('【1030】总仿真至敏感性分析 6.2.5.ipynb',as_version=4)
    before=nbformat.read(out/'baselines/before_price.ipynb',as_version=4)
    check('原Markdown完整保留',[c.source for c in before.cells if c.cell_type=='markdown']==[c.source for c in notebook.cells if c.cell_type=='markdown'][:-1])
    code=[c for c in notebook.cells if c.cell_type=='code']
    check('所有代码完整执行',all(c.execution_count is not None for c in code))
    check('笔记本没有错误',not any(o.output_type=='error' for c in code for o in c.outputs))
    check('价格实验显示六幅图',sum('image/png' in o.get('data',{}) for o in code[-1].outputs)==6)
    check('完整笛卡尔积',len(metrics)==len(config['go_scales'])*len(config['profit_scales']) and not metrics.duplicated(['go_scale','profit_scale']).any())
    inputs=json.loads((out/'simulation_parameters.json').read_text())
    base_offer=pd.read_csv(out/'go_1_profit_1/offer.csv');dt=inputs['dt_hours']
    network_case=ext2int(case14());Bbus,Bf,Pbusinj,Pfinj=makeBdc(network_case['baseMVA'],network_case['bus'],network_case['branch'])
    buses={'G1':1,'G2':2,'G3':3,'G6':6,'G8':8,'G9':9,'V2':2,'V10':10};area1={1,2,3,4,5,7,8}
    for row in metrics.itertuples():
        name=f'{row.go_scale:g}_{row.profit_scale:g}';directory=out/f'go_{row.go_scale:g}_profit_{row.profit_scale:g}'
        if row.status!='optimal':
            check(name+'_失败空值',np.isnan(row.system_cost_yuan) and np.isnan(row.dco_profit_yuan));continue
        offer=pd.read_csv(directory/'offer.csv');s=pd.read_csv(directory/'settlement.csv')
        seg=pd.read_csv(directory/'segments.csv');d=pd.read_csv(directory/'dispatch.csv').set_index('resource')
        net=pd.read_csv(directory/'network.csv');prices=pd.read_csv(directory/'prices.csv')
        check(name+'_报价',np.allclose(offer.lambda_joint,base_offer.lambda_dco+row.go_scale*base_offer.lambda_go+row.profit_scale*base_offer.lambda_profit,atol=tol,rtol=0))
        check(name+'_固定容量及DCO',np.allclose(offer.increment_mw,base_offer.increment_mw,atol=tol,rtol=0) and np.allclose(offer.lambda_dco,base_offer.lambda_dco,atol=tol,rtol=0))
        energy=0.
        for g,tariff in inputs['energy_prices'].items():
            energy+=sum(min(100.,max(0.,d.loc[g,'power_mw']-100*k))*bid*dt for k,bid in enumerate(tariff))
        reserve=(seg.awarded_mw*seg.price).sum()*dt
        profit=((s.lambda_dco/(s.lambda_dco+s.lambda_go))*s.clearing_price-s.lambda_dco)*s.awarded_mw*dt
        check(name+'_独立成本',abs(energy-row.energy_cost_yuan)<=tol and abs(reserve-row.reserve_cost_yuan)<=tol and abs(energy+reserve-row.system_cost_yuan)<=tol)
        check(name+'_独立利润',abs(profit.sum()-row.dco_profit_yuan)<=tol)
        check(name+'_系统节约额',abs(manifest['s1_system_cost_yuan']-row.system_cost_yuan-row.system_saving_yuan)<=tol)
        check(name+'_逐档容量',(seg.awarded_mw>=-tol).all() and (seg.awarded_mw<=seg.offered_mw+tol).all())
        check(name+'_需求',(prices.cleared_mw+tol>=prices.demand_mw).all())
        base=np.array(inputs['wind_mw'])-np.array(inputs['load_mw'])
        for g in inputs['energy_prices']:base[buses[g]-1]+=d.loc[g,'power_mw']
        good=True
        for idx,ws in enumerate(itertools.product(*[[-inputs['uncertainty_mw'][str(a)],0,inputs['uncertainty_mw'][str(a)]] for a in (1,2)])):
            injection=base.copy()
            for a,w,windbus in zip((1,2),ws,(4,13)):
                injection[windbus-1]+=w
                for g in d.index:
                    if (buses[g] in area1)==(a==1):
                        injection[buses[g]-1]-=d.loc[g,'negative_share' if w<=0 else 'positive_share']*w
            theta=np.zeros(14);rhs=injection/network_case['baseMVA']-Pbusinj
            theta[1:]=spsolve(Bbus[1:,1:],rhs[1:])
            flow=(Bf@theta+Pfinj)*network_case['baseMVA']
            stored=net[net.scenario==idx].sort_values('line')
            good=good and abs(injection.sum())<=tol and np.allclose(flow,stored.flow_mw,atol=tol,rtol=0) and (np.abs(flow)<=np.array(inputs['line_limits_mw'])+tol).all()
        check(name+'_九场景节点相角独立核验',good)
    figures=json.loads((out/'all_figure_manifest.json').read_text())
    check('全部图号连续',[f['figure'] for f in figures]==list(range(1,len(figures)+1)))
    own=json.loads((out/'figure_manifest.json').read_text())
    check('六张图及两种格式',len(own)==6 and all(len(f['files'])==2 and all(Path(p).stat().st_size>1000 for p in f['files']) for f in own))
    audit=pd.read_csv(out/'price_audit.csv');check('左右导数包络',((audit.left_derivative-config['price_tolerance']<=audit.dual_price)&(audit.dual_price<=audit.right_derivative+config['price_tolerance'])).all())
    run=json.loads((out/'notebook_execution.json').read_text());check('完整执行记录',run['completed'] and run['markdown_unchanged'])
    for p,digest in manifest['source_sha256'].items():check('代码哈希_'+p,hashlib.sha256((Path('src')/p).read_bytes()).hexdigest()==digest)
    failed=[c for c in checks if not c['passed']]
    (out/'verification_summary.json').write_text(json.dumps(dict(all_passed=not failed,check_count=len(checks),failed=failed),ensure_ascii=False,indent=2)+'\n')
    print(f'独立验算 {len(checks)-len(failed)}/{len(checks)} 通过')
    if failed:raise AssertionError(failed)


if __name__=='__main__':main()
