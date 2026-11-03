"""从落盘配置、调度和结算独立重构6.2.4，不重新优化或改写结果。"""
import argparse
import ast
import hashlib
from itertools import product
import json
from pathlib import Path
import re

import numpy as np
import pandas as pd
from pypower.case14 import case14
from pypower.ext2int import ext2int
from pypower.makeBdc import makeBdc
from scipy.sparse.linalg import spsolve


def verify(root, out):
    rows = []
    tol = 1e-5
    def check(name, residual, tolerance=tol):
        rows.append(dict(check=name, residual=float(residual), tolerance=tolerance,
                         passed=bool(residual <= tolerance)))
    source = json.loads((out/'baselines/source_1102.ipynb').read_text())
    source_config = None
    for cell in source['cells']:
        if cell['cell_type'] != 'code':
            continue
        for node in ast.parse(''.join(cell['source'])).body:
            if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'CLEARING_CONFIG' for t in node.targets):
                source_config = ast.literal_eval(node.value)
    fixed = json.loads((out/'baseline_parameters.json').read_text())
    for key, value in source_config.items():
        if key == 'offer_mode':
            check('1102报价模式', float(value != json.loads((out/'scan_config.json').read_text())['mode']), 0.)
        elif key != 'output_dir':
            if key == 'reserve_prices':
                for resource, prices in value.items():
                    check('1102报价_'+resource, np.max(np.abs(np.asarray(fixed[key][resource])-prices)))
            else:
                check('1102基准_'+key, float(value != fixed[key]), 0.)
    source_formulas = [b for c in source['cells'] if c['cell_type'] == 'markdown'
                       for b in re.findall(r'\$\$(.*?)\$\$', ''.join(c['source']), re.S)]
    target = json.loads((root/'【1103加入阻塞】总仿真至敏感性分析6.2.4.ipynb').read_text())
    target_formulas = [b for c in target['cells'][:len(source['cells'])] if c['cell_type'] == 'markdown'
                       for b in re.findall(r'\$\$(.*?)\$\$', ''.join(c['source']), re.S)]
    check('1102理论公式逐块保留', float(source_formulas != target_formulas), 0.)
    metrics = pd.read_csv(out/'metrics.csv')
    inputs = pd.read_csv(out/'scenario_inputs.csv')
    expected = sorted(set(list(range(20, 181, 10))+[166]))
    check('完整需求网格', float(sorted(metrics.total_up_mw.unique()) != expected), 0.)
    check('每个需求两方案', float(not (metrics.groupby('total_up_mw').scheme.nunique() == 2).all()), 0.)
    input_values = inputs[['negative_error_mw','positive_error_mw','up_requirement_mw','down_requirement_mw']].to_numpy()
    reconstructed = []
    for r in inputs.itertuples():
        a = str(r.area)
        k = r.total_up_mw/166
        lo, hi = fixed['wind_error_bounds_mw'][a]
        wind = fixed['wind_forecast_mw'][a]
        reconstructed.append([lo*k, hi*k, wind*fixed['reserve_requirement_fraction'][a]['up']*k,
                              wind*fixed['reserve_requirement_fraction'][a]['down']*k])
    check('全部区域方向完整精度比例', np.max(np.abs(input_values-np.asarray(reconstructed))))
    case14_data = ext2int(case14())
    bb, bf, pbi, pfi = makeBdc(case14_data['baseMVA'], case14_data['bus'], case14_data['branch'])
    labels = [f'{int(b[0])+1}-{int(b[1])+1}' for b in case14_data['branch']]
    region1 = {1, 2, 3, 4, 5, 7, 8}
    tie = np.array([int(b[0]+1 in region1)-int(b[1]+1 in region1) for b in case14_data['branch']])
    dr = json.loads((out/'dr_summary.json').read_text())
    for row in metrics.itertuples():
        tag = f'{row.scheme}_{row.total_up_mw:g}'
        directory = out/'cases'/f'up_{row.total_up_mw:g}'/row.scheme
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
        if row.scheme == 'S1':
            profit = dr['gross_revenue']-dr['risk_cost']
        else:
            income = services.payment.sum()
            award = settlement.awarded_mw.sum()
            share = settlement.awarded_mw.to_numpy()/award if award > 1e-8 else np.zeros(len(settlement))
            phi = settlement.lambda_dco/(settlement.lambda_dco+settlement.lambda_go)
            revenue = income*share*phi
            cost = settlement.awarded_mw*settlement.lambda_dco*c['dt_hours']
            check(tag+'_逐档分成回算', np.max(np.abs(revenue-settlement.dco_revenue)))
            profit = float((revenue-cost).sum())
        check(tag+'_利润独立回算', abs(profit-row.dco_profit_yuan))
    selected = json.loads((out/'representative_scenario.json').read_text())
    candidates = pd.read_csv(out/'representative_candidates.csv')
    good = candidates[candidates.eligible]
    if len(good):
        check('代表点是最低合格需求', abs(selected['total_up_mw']-good.total_up_mw.min()))
        check('代表点四条件', float(not (selected['s1_economic_congestion'] and selected['s2_no_congestion']
            and selected['cost_saving_yuan'] > tol and selected['profit_increase_yuan'] > tol)), 0.)
    else:
        check('无代表点如实报告', float(selected is not None), 0.)
    figures = json.loads((out/'figure_manifest.json').read_text())
    check('图号23至28', float([x['figure'] for x in figures] != list(range(23,29))), 0.)
    for item in figures:
        for file in item['files']:
            check('图件存在_'+Path(file).name, float(not Path(file).is_file()), 0.)
    manifest = json.loads((out/'run_manifest.json').read_text())
    for path, expected_hash in manifest['code_sha256'].items():
        check('代码哈希_'+Path(path).name,
              float(hashlib.sha256(Path(path).read_bytes()).hexdigest() != expected_hash), 0.)
    checks = pd.DataFrame(rows)
    checks.to_csv(out/'independent_verification.csv', index=False)
    summary = dict(passed=int(checks.passed.sum()), total=len(checks), all_passed=bool(checks.passed.all()),
                   max_flow_error=float(checks[checks['check'].str.contains('相角独立')].residual.max()))
    (out/'independent_verification.json').write_text(json.dumps(summary, indent=2)+'\n')
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    if not checks.passed.all():
        raise AssertionError(checks.query('not passed').to_string(index=False))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path.cwd())
    parser.add_argument('--output', type=Path, default=Path('outputs/ch4_reserve_demand_1103'))
    args = parser.parse_args()
    verify(args.root.resolve(), (args.root/args.output).resolve())
