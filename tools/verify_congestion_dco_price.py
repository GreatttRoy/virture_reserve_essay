"""6.2.5独立落盘验算：不调用报价计算或优化函数。"""
import ast
import hashlib
import json
from itertools import product
from pathlib import Path
import re
import numpy as np
import pandas as pd
from pypower.case14 import case14
from pypower.ext2int import ext2int
from pypower.makeBdc import makeBdc
from scipy.sparse.linalg import spsolve


def verify(root, out):
    checks=[];tol=1e-5
    def check(name,residual,tolerance=tol):
        checks.append(dict(check=name,residual=float(residual),tolerance=tolerance,passed=bool(residual<=tolerance)))
    source=json.loads((out/'baselines/source_1102.ipynb').read_text())
    fixed=json.loads((out/'baseline_parameters.json').read_text())
    config=json.loads((out/'scan_config.json').read_text())
    for c in source['cells']:
        if c['cell_type']!='code':continue
        for node in ast.parse(''.join(c['source'])).body:
            if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='CLEARING_CONFIG' for t in node.targets):
                original=ast.literal_eval(node.value)
    for key,value in original.items():
        if key == 'reserve_prices':
            for resource,prices in value.items():
                check('1102报价_'+resource,np.max(np.abs(np.asarray(prices)-fixed[key][resource])))
        elif key not in ('output_dir','offer_mode'):
            check('1102完整物理参数_'+key,float(value!=fixed[key]),0.)
    notebook=root/'【1103加入阻塞】总仿真至敏感性分析 6.2.5.ipynb'
    target=json.loads(notebook.read_text())
    check('源1102笔记本未修改',float(hashlib.sha256((root/'【1102 仅调参数】总仿真_成本优选.ipynb').read_bytes()).hexdigest()!=hashlib.sha256((out/'baselines/source_1102.ipynb').read_bytes()).hexdigest()),0.)
    def formulas(n):return [b for c in n['cells'] if c['cell_type']=='markdown' for b in re.findall(r'\$\$(.*?)\$\$',''.join(c['source']),re.S)]
    check('1102原理论公式逐块同步',float(formulas(source)!=formulas(target)),0.)
    code=[c for c in target['cells'] if c['cell_type']=='code']
    check('全部代码已执行',float(any(c.get('execution_count') is None for c in code)),0.)
    check('无错误输出',float(any(o.get('output_type')=='error' for c in code for o in c.get('outputs',[]))),0.)
    metrics=pd.read_csv(out/'metrics.csv');base=pd.read_csv(out/'baseline_offer.csv')
    check('扫描笛卡尔积',float(set(zip(metrics.dco_scale,metrics.profit_scale))!=set(product(config['dco_scales'],config['profit_scales']))),0.)
    check('扫描无重复点',float(metrics.duplicated(['dco_scale','profit_scale']).any()),0.)
    reference_cost=pd.read_csv(out/'baselines/source_scheme_comparison.csv').set_index('scheme')
    reference_finance=pd.read_csv(out/'baselines/source_dc_income_comparison.csv').set_index('scheme')
    benchmark=metrics.query('dco_scale == 1 and profit_scale == 1').iloc[0]
    check('1102原落盘S1目标复现',abs(benchmark.s1_system_cost_yuan-reference_cost.loc['S1','total_cost']))
    check('1102原落盘S2目标复现',abs(benchmark.system_cost_yuan-reference_cost.loc['S2','total_cost']))
    check('1102原落盘DCO利润复现',abs(benchmark.dco_profit_yuan-reference_finance.loc['S2','net_income']))

    case14_data = ext2int(case14())
    bb, bf, pbi, pfi = makeBdc(case14_data['baseMVA'], case14_data['bus'], case14_data['branch'])
    labels = [f'{int(b[0])+1}-{int(b[1])+1}' for b in case14_data['branch']]
    region1 = {1, 2, 3, 4, 5, 7, 8}
    tie = np.array([int(b[0]+1 in region1)-int(b[1]+1 in region1) for b in case14_data['branch']])
    for row in metrics.itertuples():
        tag = f'{row.dco_scale:g}_{row.profit_scale:g}'
        directory = out/'cases'/f'dco_{row.dco_scale:g}_profit_{row.profit_scale:g}'
        c = json.loads((directory/'parameters.json').read_text())
        if row.status != 'optimal':
            check(tag+'_不可行IIS', float(not (directory/'iis.ilp').is_file()), 0.)
            continue
        dispatch = pd.read_csv(directory/'dispatch.csv').set_index('resource')
        segments = pd.read_csv(directory/'segments.csv')
        allocations = pd.read_csv(directory/'allocations.csv')
        scenarios = pd.read_csv(directory/'scenarios.csv')
        participation = pd.read_csv(directory/'participation.csv')
        saved_lines = pd.read_csv(directory/'scenario_lines.csv')
        prices = pd.read_csv(directory/'prices.csv')
        settlement = pd.read_csv(directory/'settlement.csv')
        services = pd.read_csv(directory/'service_settlement.csv')
        base_injection = -np.array([c['node_load_mw'][str(i)] for i in range(1, 15)])
        for a in ('1', '2'):
            base_injection[c['wind_bus'][a]-1] += c['wind_forecast_mw'][a]
        for g in c['thermal']:
            base_injection[c['resource_bus'][g]-1] += dispatch.loc[g, 'power_mw']
        check(tag+'_基准平衡', abs(base_injection.sum()))
        max_flow_error = max_balance = max_capacity = max_violation = 0.
        expected_errors = list(product(*[[c['wind_error_bounds_mw'][a][0], 0., c['wind_error_bounds_mw'][a][1]] for a in ('1', '2')]))
        check(tag+'_端点覆盖', np.max(np.abs(scenarios[['error1_mw','error2_mw']].to_numpy()-expected_errors)))
        for scenario in scenarios.itertuples():
            injection = base_injection.copy()
            delta = np.zeros(14)
            for a, error in enumerate((scenario.error1_mw, scenario.error2_mw), 1):
                injection[c['wind_bus'][str(a)]-1] += error
                sign = '-' if error < 0 else '+'
                chi = participation[(participation.service_area == a)&(participation.error_sign == sign)]
                for response in chi.itertuples():
                    delta[c['resource_bus'][response.resource]-1] -= error*response.coefficient
            injection += delta
            theta = np.zeros(14)
            theta[1:] = spsolve(bb[1:,1:], injection[1:]/case14_data['baseMVA']-np.asarray(pbi).ravel()[1:])
            flows = np.asarray(bf@theta+np.asarray(pfi).ravel()).ravel()*case14_data['baseMVA']
            saved = saved_lines[saved_lines.scenario == scenario.scenario].set_index('line').loc[labels]
            max_flow_error = max(max_flow_error, np.max(np.abs(flows-saved.flow_mw.to_numpy())), abs(tie@flows-scenario.actual_tie_mw))
            max_balance = max(max_balance, abs(injection.sum()))
            for i, label in enumerate(labels):
                lo, hi = c['line_bounds_mw'][label]
                max_violation = max(max_violation, lo-flows[i], flows[i]-hi)
            lo, hi = c['section_bounds_mw']
            max_violation = max(max_violation, lo-tie@flows, tie@flows-hi)
            for resource in participation.resource.unique():
                bus = c['resource_bus'][resource]-1
                max_capacity = max(max_capacity, delta[bus]-dispatch.loc[resource,'up_mw'],
                                   -delta[bus]-dispatch.loc[resource,'down_mw'])
        check(tag+'_相角独立重构九场景潮流', max_flow_error)
        check(tag+'_九场景平衡', max_balance)
        check(tag+'_实际响应容量', max_capacity)
        check(tag+'_线路与断面限额', max_violation)
        energy_cost = 0.
        for g in c['thermal']:
            remaining = dispatch.loc[g, 'power_mw']
            for price in c['energy_prices'][g]:
                award = min(c['energy_segment_mw'], max(0., remaining))
                energy_cost += award*price*c['dt_hours']
                remaining -= award
        check(tag+'_能量独立阶梯成本', abs(energy_cost-row.energy_cost_yuan))
        reserve_cost = float((segments.price*segments.awarded_mw).sum()*c['dt_hours'])
        check(tag+'_目标独立回算', abs(energy_cost+reserve_cost-row.system_cost_yuan))
        paid = 0.
        for p in prices.itertuples():
            allocated = allocations[(allocations.service_area == p.area)&(allocations.direction == p.direction)].reserve_mw.sum()
            check(tag+f'_区域{p.area}_{p.direction}需求', max(0., p.demand_mw-allocated))
            paid += allocated*p.price*c['dt_hours']
        check(tag+'_支付回算', abs(paid-row.reserve_payment_yuan))
        income = 0.
        for p in prices.itertuples():
            if p.direction == 'up':
                v = allocations[(allocations.resource == 'V10')&(allocations.service_area == p.area)&(allocations.direction == 'up')].reserve_mw.sum()
                income += v*p.price*c['dt_hours']
        award = settlement.awarded_mw.sum()
        share = settlement.awarded_mw.to_numpy()/award if award > 1e-8 else np.zeros(len(settlement))
        phi = settlement.lambda_dco/(settlement.lambda_dco+settlement.lambda_go)
        revenue = income*share*phi
        cost = settlement.awarded_mw*settlement.lambda_dco*c['dt_hours']
        check(tag+'_服务区域支付复现', abs(income-services.payment.sum()))
        check(tag+'_联合体收入', abs(income-row.consortium_revenue_yuan))
        check(tag+'_逐档分成回算', np.max(np.abs(revenue-settlement.dco_revenue)))
        profit = float((revenue-cost).sum())
        check(tag+'_利润独立回算', abs(profit-row.dco_profit_yuan))
        check(tag+'_DCO报价成本回算', abs(cost.sum()-row.dco_bid_cost_yuan))
        check(tag+'_分成收入回算', abs(revenue.sum()-row.dco_revenue_yuan))
        check(tag+'_正负备用成本合计', abs(row.up_reserve_cost_yuan+row.down_reserve_cost_yuan-row.reserve_cost_yuan))
        offer=pd.read_csv(directory/'offer.csv')
        check(tag+'_联合报价定义',abs(offer.lambda_joint-(row.dco_scale*base.lambda_dco+base.lambda_go+row.profit_scale*base.lambda_profit)).max())
        check(tag+'_成本倍率',abs(offer.lambda_dco-row.dco_scale*base.lambda_dco).max())
        check(tag+'_利润项倍率',abs(offer.lambda_profit-row.profit_scale*base.lambda_profit).max())
        check(tag+'_GO固定',abs(offer.lambda_go-base.lambda_go).max())
        check(tag+'_档宽固定',abs(offer.increment_mw-base.increment_mw).max())
        same=json.loads(json.dumps(c));same['reserve_prices']['V10']=fixed['reserve_prices']['V10']
        check(tag+'_其他物理参数固定',float(same!=fixed),0.)
        check(tag+'_逐档中标容量', max(0.,-segments.awarded_mw.min(),(segments.awarded_mw-segments.offered_mw).max()))
        for g in c['thermal']:
            d=dispatch.loc[g];p0=c['initial_power_mw'][g]
            check(tag+'_'+g+'_容量爬坡',max(0.,-d.power_mw,d.power_mw+d.up_mw-c['thermal_max_mw'],d.down_mw-d.power_mw,abs(d.power_mw-p0)-c['ramp_mw']))
        check(tag+'_虚拟最低必需量',max(0.,16.-award))
    reps=pd.read_csv(out/'representatives.csv')
    check('六个不同代表点',float(len(reps)!=6 or reps.duplicated(['dco_scale','profit_scale']).any()),0.)
    check('代表基准图26',float(tuple(reps.iloc[0][['figure','dco_scale','profit_scale']])!=(26,1,1)),0.)
    extrema=pd.read_csv(out/'profit_extrema.csv');valid=metrics.query("status == 'optimal'")
    axis=valid.query('profit_scale == 1').sort_values('dco_scale')
    selected=reps.iloc[1]
    if selected.phenomenon_observed:
        check('图27轴向最高利润',abs(selected.dco_profit_yuan-axis.dco_profit_yuan.max()))
    selected=reps.iloc[2];later=axis[axis.dco_scale>reps.iloc[1].dco_scale]
    if selected.phenomenon_observed:
        check('图28峰值后最低利润',abs(selected.dco_profit_yuan-later.dco_profit_yuan.min()))
    selected=reps.iloc[3]
    if selected.phenomenon_observed:
        check('图29利润保持基准',abs(selected.dco_profit_yuan-reps.iloc[0].dco_profit_yuan))
    selected=reps.iloc[4];axis_b=valid.query('dco_scale == 1').sort_values('profit_scale')
    decreasing=axis_b[axis_b.dco_profit_yuan.diff() < -tol]
    if selected.phenomenon_observed:
        check('图30首次利润下降',abs(selected.profit_scale-decreasing.iloc[0].profit_scale))
    selected=reps.iloc[5]
    if selected.phenomenon_observed:
        comparison=valid[(valid.dco_scale==selected.comparison_dco_scale)&(valid.profit_scale==selected.comparison_profit_scale)].iloc[0]
        check('图31比较点利润稳定',abs(selected.dco_profit_yuan-comparison.dco_profit_yuan))

    for kind,value in [('minimum',valid.dco_profit_yuan.min()),('maximum',valid.dco_profit_yuan.max())]:
        expected=valid[abs(valid.dco_profit_yuan-value)<=tol]
        actual=extrema[extrema.extremum==kind]
        check('全部并列极值_'+kind,float(set(zip(expected.dco_scale,expected.profit_scale))!=set(zip(actual.dco_scale,actual.profit_scale))),0.)
    transitions=pd.read_csv(out/'transitions.csv')
    check('利润分解恒等式',abs(transitions.price_effect+transitions.award_share_effect+transitions.cost_effect-transitions.profit_change).max())
    audits=pd.read_csv(out/'price_audit.csv')
    check('全部格点价格审计',float(len(audits)!=4*len(valid)),0.)
    check('左导数包络',max(0.,(audits.left_price-audits.dual_price).max()),config['price_tolerance'])
    check('右导数包络',max(0.,(audits.dual_price-audits.right_price).max()),config['price_tolerance'])
    figures=json.loads((out/'figure_manifest.json').read_text())
    check('图号23至34',float([x['figure'] for x in figures]!=list(range(23,35))),0.)
    for item in figures:
        check('图格式_'+str(item['figure']),float({Path(p).suffix for p in item['files']}!={'.png','.pdf'}),0.)
        for p in item['files']:check('图件存在_'+Path(p).name,float(not Path(p).exists() or Path(p).stat().st_size<1000),0.)
    run=json.loads((out/'notebook_execution.json').read_text())
    check('完整执行且Markdown不变',float(not (run['completed'] and run['markdown_unchanged'])),0.)
    manifest=json.loads((out/'run_manifest.json').read_text())
    for path,digest in manifest['code_sha256'].items():check('代码哈希_'+path,float(hashlib.sha256((root/path).read_bytes()).hexdigest()!=digest),0.)
    frame=pd.DataFrame(checks);frame.to_csv(out/'independent_verification.csv',index=False)
    summary=dict(passed=int(frame.passed.sum()),total=len(frame),all_passed=bool(frame.passed.all()),
        max_flow_error=float(frame[frame['check'].str.contains('相角独立')].residual.max()))
    (out/'independent_verification.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
    summary['verifier_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    (out/'independent_verification.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
    if summary['all_passed']:
        report=out/'修改记录与仿真验算.md'
        text=report.read_text().split('<!-- independent-verification -->')[0].rstrip()
        maximum=valid.dco_profit_yuan.max();minimum=valid.dco_profit_yuan.min()
        best=valid[abs(valid.dco_profit_yuan-maximum)<=tol].sort_values(['dco_scale','profit_scale']).iloc[0]
        peak_rep=reps.iloc[1];low_rep=reps.iloc[2];stable_rep=reps.iloc[5]
        stable_limit=1.
        for point in axis_b.itertuples():
            if abs(point.dco_profit_yuan-benchmark.dco_profit_yuan)>tol:break
            stable_limit=point.profit_scale
        first_drop=decreasing.iloc[0] if len(decreasing) else None
        drop_text='未观察到DCO为1时沿利润项轴的相邻利润下降。'
        if first_drop is not None:
            drop_text=f'利润项{first_drop.profit_scale:g}倍时首次相邻下降至{first_drop.dco_profit_yuan:.2f}元。'
            after=axis_b[axis_b.profit_scale>first_drop.profit_scale]
            if len(after):
                next_point=after.iloc[0]
                drop_text+=f'继续到{next_point.profit_scale:g}倍时为{next_point.dco_profit_yuan:.2f}元。'
        stable_text=f'图31采用DCO报价{stable_rep.dco_scale:g}倍、利润项{stable_rep.profit_scale:g}倍，净利润{stable_rep.dco_profit_yuan:.2f}元。'
        if stable_rep.phenomenon_observed:
            stable_text+=f'与同DCO倍率、利润项{stable_rep.comparison_profit_scale:g}倍比较，利润保持不变。'
        else:stable_text+='未观察到指定的稳定现象，使用替代点。'
        section=f"""

<!-- independent-verification -->
## 独立验算完成情况与正文结果说明

独立验算 **{summary['passed']}/{summary['total']}** 通过，九场景相角重构潮流最大误差 **{summary['max_flow_error']:.3e} MW**。源1102笔记本与快照一致，原落盘S1/S2目标及DCO利润复现。完整执行和原始计算验收分别见notebook_execution.json、acceptance.csv。图件版面复核见visual_review.png与visual_review.json。

图23—25表明，在本次扫描中，系统出清报价总成本与正负备用报价成本沿两个报价倍率均非递减，但尚未出现成本平台。DCO净利润为 **{minimum:.2f}～{maximum:.2f}元**，相对基准 **{benchmark.dco_profit_yuan:.2f}元** 的最大改善额为 **{maximum-benchmark.dco_profit_yuan:.2f}元**；扫描最高利润点为DCO报价 **{best.dco_scale:g}倍**、利润项 **{best.profit_scale:g}倍**。

图26为基准场景。固定利润项1倍时，图27采用DCO报价{peak_rep.dco_scale:g}倍，净利润为{peak_rep.dco_profit_yuan:.2f}元；图28采用DCO报价{low_rep.dco_scale:g}倍，利润为{low_rep.dco_profit_yuan:.2f}元。固定DCO报价1倍时，利润项从1倍提高至{stable_limit:g}倍，DCO利润保持{benchmark.dco_profit_yuan:.2f}元。{drop_text}因此只能将“提高利润项不改变利润”用于已观察到的稳定区间，不能推广到整个扫描范围。{stable_text}各场景报价交叉、中标替代、区域价格及利润变化分解见前文和representative_diagnostics.csv，不以报价交叉单独断言边际资源身份。
"""
        report.write_text(text+section)
    print(json.dumps(summary,ensure_ascii=False,indent=2))
    if not frame.passed.all():raise AssertionError(frame.query('not passed').to_string(index=False))


if __name__=='__main__':
    root=Path.cwd();verify(root,root/'outputs/ch4_dco_price_1103')
