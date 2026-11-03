"""从保存的输入、逐档出清和场景响应独立复核机组可用性结果。"""
import ast
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd
from pypower.case14 import case14
from pypower.ext2int import ext2int
from pypower.makeBdc import makeBdc
from scipy.sparse.linalg import spsolve


def main():
    root=Path(__file__).resolve().parents[1]
    out=root/'outputs/ch4_generator_availability_1103'
    checks=[]
    def check(name,residual,tolerance=1e-5):
        checks.append(dict(check=name,residual=float(residual),tolerance=tolerance,
                           passed=bool(residual<=tolerance)))
    provenance=json.loads((out/'sync_provenance.json').read_text())
    for prefix in ('source','reference'):
        path=root/provenance[prefix+'_notebook']
        check(prefix+'_源本未改动',float(hashlib.sha256(path.read_bytes()).hexdigest()!=provenance[prefix+'_sha256']),0.)
    source=json.loads((root/provenance['source_notebook']).read_text())
    target=json.loads((root/'【1103加入阻塞】总仿真至敏感性分析6.2.3.ipynb').read_text())
    source_config=next(ast.literal_eval(node.value) for node in ast.parse(''.join(source['cells'][4]['source'])).body
        if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='CLEARING_CONFIG' for t in node.targets))
    for index in provenance['markdown_source_cells']:
        check(f'理论Markdown_{index}_完整同步',float(source['cells'][index]['source']!=target['cells'][index-1]['source']),0.)
    images=sum('image/png' in output.get('data',{}) for cell in target['cells'] if cell['cell_type']=='code' for output in cell['outputs'])
    check('笔记本仅显示一张图',abs(images-1),0.)
    check('笔记本无执行错误',sum(o.get('output_type')=='error' for c in target['cells'] if c['cell_type']=='code' for o in c['outputs']),0.)
    manifest=json.loads((out/'figure_manifest.json').read_text())
    check('唯一图号15',float(len(manifest)!=1 or manifest[0]['number']!=15),0.)
    metrics=pd.read_csv(out/'metrics.csv').fillna({'removed':''})
    check('七个独立情景',float(metrics.removed.tolist()!=['','G3','G1','G8','G2','G6','G9']),0.)
    baseline=json.loads((out/'confirmed_parameters/baseline/parameters.json').read_text())
    for key,value in source_config.items():
        if key not in ('output_dir','wind_error_bounds_mw','reserve_requirement_fraction','full_solver_options','offer_mode'):
            check('1102参数保持_'+key,float(value!=baseline[key]),0.)
    check('第三章报价模式保持',float(not (pd.read_csv(out/'input_offer.csv')['mode']==source_config['offer_mode']).all()),0.)
    expected={'1':(-4.8465,4.7798,5.4217,5.4217),'2':(-143.9196,6.0010,144.5783,9.0361)}
    for a,(lo,hi,up,down) in expected.items():
        actual=baseline['wind_error_bounds_mw'][a]+[baseline['wind_forecast_mw'][a]*baseline['reserve_requirement_fraction'][a][d] for d in ('up','down')]
        check('用户参数区域'+a,np.max(np.abs(np.asarray(actual)-[lo,hi,up,down])),1e-10)
    case=ext2int(case14());bb,bf,pbi,pfi=makeBdc(case['baseMVA'],case['bus'],case['branch'])
    for row in metrics.itertuples():
        tag=row.removed or 'baseline';directory=out/'confirmed_parameters'/tag
        c=json.loads((directory/'parameters.json').read_text())
        expected_thermal=[g for g in baseline['thermal'] if g!=row.removed]
        check(tag+'_完整退出集合',float(c['thermal']!=expected_thermal),0.)
        if not row.feasible:
            check(tag+'_IIS存在',float(not (directory/'iis.ilp').is_file()),0.)
            check(tag+'_不可行值未填零',float(not np.isnan(row.system_cost_yuan) or not np.isnan(row.dco_profit_yuan)),0.)
            continue
        dispatch=pd.read_csv(directory/'dispatch.csv').set_index('resource')
        energy=pd.read_csv(directory/'energy_segments.csv');reserve=pd.read_csv(directory/'reserve_segments.csv')
        allocations=pd.read_csv(directory/'allocations.csv')
        scenario=pd.read_csv(directory/'scenarios.csv');network=pd.read_csv(directory/'network.csv')
        response=pd.read_csv(directory/'responses.csv')
        ec=0.;rc=0.
        for g in c['thermal']:
            unit=energy[energy.resource==g]
            ec+=sum(c['energy_prices'][g][int(v.segment)-1]*v.awarded_mw*c['dt_hours'] for v in unit.itertuples())
            check(tag+'_'+g+'_能量段量',abs(unit.awarded_mw.sum()-dispatch.loc[g,'energy_mw']))
            check(tag+'_'+g+'_保留机组爬坡',max(0.,abs(dispatch.loc[g,'energy_mw']-c['initial_power_mw'][g])-c['ramp_mw']))
        for v in reserve.itertuples():rc+=c['reserve_prices'][v.resource][int(v.segment)-1]*v.awarded_mw*c['dt_hours']
        check(tag+'_全部报价成本回算',abs(ec+rc-row.system_cost_yuan))
        for (g,d),group in reserve.groupby(['resource','direction']):
            check(tag+'_'+g+'_'+d+'_中标分配',abs(group.awarded_mw.sum()-allocations[(allocations.resource==g)&(allocations.direction==d)].awarded_mw.sum()))
        if row.removed:
            check(tag+'_能量及正负备用归零',np.abs(dispatch.loc[row.removed,['energy_mw','up_mw','down_mw']]).max())
            check(tag+'_无响应记录',int((response.resource==row.removed).sum()),0.)
        base=-np.array([c['node_load_mw'][str(i)] for i in range(1,15)])
        for a in ('1','2'):base[c['wind_bus'][a]-1]+=c['wind_forecast_mw'][a]
        for g in c['thermal']:base[c['resource_bus'][g]-1]+=dispatch.loc[g,'energy_mw']
        check(tag+'_基准能量平衡',abs(base.sum()))
        for v in scenario.itertuples():
            inj=base.copy()
            for a,w in zip(('1','2'),(v.error1_mw,v.error2_mw)):inj[c['wind_bus'][a]-1]+=w
            for g,amount in response[response.scenario==v.scenario].groupby('resource').response_mw.sum().items():inj[c['resource_bus'][g]-1]+=amount
            check(f'{tag}_场景{v.scenario}_平衡',abs(inj.sum()))
            theta=np.zeros(14);theta[1:]=spsolve(bb[1:,1:],inj[1:]/case['baseMVA']-np.asarray(pbi).ravel()[1:])
            angleflow=(bf@theta+np.asarray(pfi).ravel())*case['baseMVA']
            saved=network[network.scenario==v.scenario]
            check(f'{tag}_场景{v.scenario}_相角潮流回算',np.max(np.abs(angleflow-saved.flow_mw.to_numpy())))
            check(f'{tag}_场景{v.scenario}_限额',max(0.,np.max(angleflow-saved.upper_mw),np.max(saved.lower_mw-angleflow)))
        settlement=pd.read_csv(directory/'settlement.csv');services=pd.read_csv(directory/'service_settlement.csv')
        income=services.payment.sum();award=settlement.awarded_mw.sum()
        weights=settlement.awarded_mw/award if award>1e-8 else settlement.awarded_mw*0
        phi=settlement.lambda_dco/(settlement.lambda_dco+settlement.lambda_go)
        profit=(income*weights*phi-settlement.awarded_mw*settlement.lambda_dco*c['dt_hours']).sum()
        check(tag+'_独立分成与收益回算',abs(profit-row.dco_profit_yuan))
    table=pd.DataFrame(checks);table.to_csv(out/'independent_acceptance.csv',index=False)
    summary=dict(passed=int(table.passed.sum()),total=len(table),all_passed=bool(table.passed.all()))
    (out/'verification.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
    if not table.passed.all():raise AssertionError(table[~table.passed].to_string(index=False))
    print(json.dumps(summary))


if __name__=='__main__':
    main()
