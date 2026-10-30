"""独立读取6.2.4产物，回算成本/利润并用节点相角法核对全部场景潮流。"""
import argparse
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
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir',type=Path,default=Path('outputs/ch4_reserve_demand_1030'))
    parser.add_argument('--notebook',type=Path,default=Path('【1030】总仿真至敏感性分析6.2.4.ipynb'))
    args=parser.parse_args(); out=args.output_dir; tol=1e-5; checks=[]
    def check(name,condition):
        checks.append(dict(check=name,passed=bool(condition)))
    metrics=pd.read_csv(out/'metrics.csv'); dispatch=pd.read_csv(out/'dispatch.csv')
    segments=pd.read_csv(out/'segments.csv'); prices=pd.read_csv(out/'prices.csv')
    settlement=pd.read_csv(out/'settlement.csv'); network=pd.read_csv(out/'network.csv')
    inputs=json.loads((out/'prior_sections/ablation/clearing/simulation_parameters.json').read_text())
    frozen=json.loads((out/'baselines/current_source_hashes.json').read_text())
    for file,digest in frozen.items():
        check('当前源文件未被本轮修改_'+file,hashlib.sha256(Path(file).read_bytes()).hexdigest()==digest)
    check('18个方案情景全部保留',len(metrics)==18)
    bad=metrics[metrics.status=='infeasible']
    check('不可行保留空值',bad[['system_cost_yuan','reserve_cost_yuan','reserve_payment_yuan','dco_profit_yuan']].isna().all().all())
    check('原有Markdown逐单元完整',
        json.loads((out/'baselines/original_markdown.json').read_text())==
        [c.source for c in nbformat.read(args.notebook,as_version=4).cells if c.cell_type=='markdown'][:-1])
    case=ext2int(case14()); Bbus,Bf,Pbusinj,Pfinj=makeBdc(case['baseMVA'],case['bus'],case['branch'])
    buses={'G1':1,'G2':2,'G3':3,'G6':6,'G8':8,'G9':9,'V2':2,'V10':10}
    area1={1,2,3,4,5,7,8}
    tie=np.array([1 if int(f)+1 in area1 and int(t)+1 not in area1 else -1 if int(t)+1 in area1 and int(f)+1 not in area1 else 0
                  for f,t in case['branch'][:,:2]])
    for row in metrics[metrics.status=='optimal'].itertuples():
        scheme=row.scheme; mult=row.multiplier
        d=dispatch[(dispatch.scheme==scheme)&(dispatch.multiplier==mult)].set_index('resource')
        seg=segments[(segments.scheme==scheme)&(segments.multiplier==mult)]
        price=prices[(prices.scheme==scheme)&(prices.multiplier==mult)]
        energy=0.
        for g,tariff in inputs['energy_prices'].items():
            power=d.loc[g,'power_mw']
            for k,bid in enumerate(tariff): energy+=min(100,max(0,power-100*k))*bid*inputs['dt_hours']
        check(f'{scheme}_{mult}_独立能量费用',abs(energy-row.energy_cost_yuan)<tol)
        for direction in ('up','down'):
            ss=seg[seg.direction==direction]
            check(f'{scheme}_{mult}_{direction}_独立备用费用',abs((ss.awarded_mw*ss.price).sum()*inputs['dt_hours']-getattr(row,f'{direction}_reserve_cost_yuan'))<tol)
            for resource,group in ss.groupby('resource'):
                check(f'{scheme}_{mult}_{direction}_{resource}_逐段容量',
                    (group.awarded_mw>=-tol).all() and (group.awarded_mw<=group.offered_mw+tol).all()
                    and abs(group.awarded_mw.sum()-d.loc[resource,f'{direction}_mw'])<tol)
        check(f'{scheme}_{mult}_统一价支付',abs((price.price*price.cleared_mw).sum()*inputs['dt_hours']-row.reserve_payment_yuan)<tol)
        base=np.array(inputs['wind_mw'])-np.array(inputs['load_mw'])
        for g in inputs['energy_prices']:base[buses[g]-1]+=d.loc[g,'power_mw']
        for idx,ws in enumerate(itertools.product(*[[-inputs['uncertainty_mw'][str(a)],0,inputs['uncertainty_mw'][str(a)]] for a in (1,2)])):
            injection=base.copy()
            for a,w,windbus in zip((1,2),ws,(4,13)):
                injection[windbus-1]+=w
                for g in d.index:
                    if (buses[g] in area1)==(a==1):
                        injection[buses[g]-1]-=d.loc[g,'negative_share' if w<=0 else 'positive_share']*w
            check(f'{scheme}_{mult}_{idx}_响应能量平衡',abs(injection.sum())<tol)
            theta=np.zeros(14); rhs=injection/case['baseMVA']-Pbusinj
            theta[1:]=spsolve(Bbus[1:,1:],rhs[1:])
            flow=(Bf@theta+Pfinj)*case['baseMVA']
            stored=network[(network.scheme==scheme)&(network.multiplier==mult)&(network.scenario==idx)].sort_values('line')
            check(f'{scheme}_{mult}_{idx}_节点相角潮流',np.allclose(flow,stored.flow_mw,atol=tol,rtol=0))
            check(f'{scheme}_{mult}_{idx}_线路安全',np.all(np.abs(flow)<=np.array(inputs['line_limits_mw'])+tol))
            if idx==4:check(f'{scheme}_{mult}_基准联络计划',abs(tie@flow-inputs['tie_schedule_mw'])<tol)
        if scheme=='S2':
            s=settlement[settlement.multiplier==mult]
            phi=s.lambda_dco/(s.lambda_dco+s.lambda_go)
            profit=(phi*s.clearing_price-s.lambda_dco)*s.awarded_mw*inputs['dt_hours']
            check(f'S2_{mult}_独立利润',abs(profit.sum()-row.dco_profit_yuan)<tol)
            check(f'S2_{mult}_逐档利润恒等式',np.allclose(profit,s.profit_markup_yuan+s.profit_spread_yuan,atol=tol,rtol=0))
    figures=json.loads((out/'all_figure_manifest.json').read_text())
    numbers=[f['figure'] for f in figures]
    check('全部图号连续',numbers==list(range(1,len(numbers)+1)))
    for item in json.loads((out/'figure_manifest.json').read_text()):
        for file in item['files']:check(f'图件非空_{Path(file).name}',Path(file).is_file() and Path(file).stat().st_size>1000)
    execution=json.loads((out/'execution_report.json').read_text())
    check('执行完整',execution['completed'] and execution['markdown_unchanged'])
    notebook=nbformat.read(args.notebook,as_version=4)
    code=[c for c in notebook.cells if c.cell_type=='code']
    check('全部代码单元有执行记录',all(c.execution_count is not None for c in code))
    check('笔记本无错误输出',not any(o.output_type=='error' for c in code for o in c.outputs))
    check('6.2.4展示三幅图',sum('image/png' in o.get('data',{}) for o in code[-1].outputs)==3)
    manifest=json.loads((out/'run_manifest.json').read_text())
    check('计算代码与执行清单一致',manifest['code_sha256']==hashlib.sha256(Path('src/reserve_demand_sensitivity.py').read_bytes()).hexdigest())
    failed=[c for c in checks if not c['passed']]
    report=dict(all_passed=not failed,checks=checks,failed=failed,
        notebook_sha256=hashlib.sha256(args.notebook.read_bytes()).hexdigest(),
        source_code_sha256=hashlib.sha256(Path('src/reserve_demand_sensitivity.py').read_bytes()).hexdigest())
    (out/'verification_summary.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(f'独立验算：{len(checks)-len(failed)}/{len(checks)}通过')
    if failed:raise AssertionError(failed)


if __name__=='__main__':
    main()
