"""6.2.4：固定区域/方向比例，同步放大预测误差和备用采购需求。"""
from copy import deepcopy
from pathlib import Path
import hashlib
import json
import sys

import numpy as np
import pandas as pd

from . import congestion_clearing as market
from .ch4_congestion_integration import attach_offer, settle_resources, settle_virtual
from .ch4_integration import solve_dr


COLORS = {'G1': '#173A63', 'G2': '#57335C', 'G3': '#66501F',
          'G8': '#285943', 'G6': '#F5A623', 'G9': '#F2776A', 'V10': '#00A6A6'}
SCHEME_COLORS = {'S1': '#245B83', 'S2': '#D66B35'}


def scaled_config(baseline, total_up_mw):
    """只修改误差边界和四项需求；从完整精度基准独立生成每个点。"""
    c = deepcopy(baseline)
    base_up = sum(c['wind_forecast_mw'][a]*c['reserve_requirement_fraction'][a]['up']
                  for a in ('1', '2'))
    if total_up_mw <= 0:
        raise ValueError('本节需求扫描必须为正数')
    k = total_up_mw/base_up
    for a in ('1', '2'):
        c['wind_error_bounds_mw'][a] = [x*k for x in baseline['wind_error_bounds_mw'][a]]
        for direction in ('up', 'down'):
            c['reserve_requirement_fraction'][a][direction] = baseline['reserve_requirement_fraction'][a][direction]*k
    return c, k


def _network_tables(data, r):
    scenarios, lines, responses = market.scenarios(r)
    network = lines.groupby(['line', 'is_tie'], sort=False).agg(
        base_flow_mw=('base_flow_mw', 'first'), min_flow_mw=('flow_mw', 'min'),
        max_flow_mw=('flow_mw', 'max'), lower_mw=('lower_mw', 'first'),
        upper_mw=('upper_mw', 'first'), headroom_mw=('headroom_mw', 'min'),
        absolute_dual=('absolute_dual', 'max')).reset_index()
    network['kind'] = 'line'
    section_dual = sum(abs(x['upper_pi'])+abs(x['lower_pi']) for x in r['network_duals']
                       if x['name'].startswith('supplement_'))
    lo, hi = data['config']['section_bounds_mw']
    section = pd.DataFrame([dict(line='section', is_tie=False, kind='section',
        base_flow_mw=scenarios.base_tie_mw.iloc[0], min_flow_mw=scenarios.actual_tie_mw.min(),
        max_flow_mw=scenarios.actual_tie_mw.max(), lower_mw=lo, upper_mw=hi,
        headroom_mw=min(scenarios.actual_tie_mw.min()-lo, hi-scenarios.actual_tie_mw.max()),
        absolute_dual=section_dual)])
    network = pd.concat([network, section], ignore_index=True)
    c = data['config']
    network['active'] = network.headroom_mw <= c['feasibility_tolerance']
    network['economic_congestion'] = network.absolute_dual > c['dual_tolerance']
    return scenarios, lines, responses, network


def _infeasible_model(data, scheme):
    model = market.new_model(data, 'demand_iis_'+scheme)
    energy = market.add_energy(model, data)
    rec = market.add_recourse(model, data, energy['p'], scheme)
    c = data['config']
    if scheme == 'S2' and 'paired_support_ratio' in c:
        model.addConstr(energy['p']['G2']+c['paired_support_ratio']*rec['r']['V10', 'up']
                        <= c['thermal_max_mw'], name='supplement_paired_G2_headroom')
    model.Params.DualReductions = 0
    model.setObjective(energy['energy_cost']+rec['reserve_cost'])
    model.optimize()
    if model.Status != 3:
        model.dispose()
        raise RuntimeError('未确认不可行，不能输出IIS')
    model.computeIIS()
    return model


def compute_demand_case(baseline, offer, scheme, total_up_mw, dr, config):
    """计算层无写盘/绘图；返回原始表、验算和由调用方释放的模型。"""
    c, k = scaled_config(baseline, total_up_mw)
    data = market.prepare(c)
    r = market.solve(data, scheme)
    metric = dict(scheme=scheme, total_up_mw=float(total_up_mw), multiplier=k,
        total_down_mw=sum(data['requirements'][a, 'down'] for a in (1, 2)),
        total_negative_error_mw=-sum(x[0] for x in data['intervals'].values()),
        total_positive_error_mw=sum(x[1] for x in data['intervals'].values()),
        solver_status=r['status'], status='optimal' if r['status'] == 2 else 'infeasible')
    for field in ('system_cost_yuan', 'energy_cost_yuan', 'up_reserve_cost_yuan',
                  'down_reserve_cost_yuan', 'reserve_cost_yuan', 'reserve_payment_yuan',
                  'dco_revenue_yuan', 'dco_bid_cost_yuan', 'dco_profit_yuan',
                  'profit_markup_yuan', 'profit_spread_yuan', 'virtual_award_mw',
                  'min_network_headroom_mw', 'max_network_dual', 'economic_congestion_count'):
        metric[field] = np.nan
    if r['status'] != 2:
        if r['status'] not in (3, 4):
            raise RuntimeError(f'{scheme} {total_up_mw}: status={r["status"]}')
        return dict(metrics=metric, model=_infeasible_model(data, scheme), config=c, tables={}, checks=[])
    model = r['model']
    dt = c['dt_hours']
    settlement, services = settle_virtual(data, r, offer)
    payments = settle_resources(data, r)
    if scheme == 'S1':
        # V10未参加S1，避免将零虚拟结算误认作S1的DR收入。
        revenue, bid, profit = dr['gross_revenue'], dr['risk_cost'], dr['net_revenue']
    else:
        revenue = float(settlement.dco_revenue.sum())
        bid = float(settlement.dco_bid_cost.sum())
        profit = revenue-bid
    settlement['profit_markup_yuan'] = settlement.phi_dco*settlement.awarded_mw*settlement.lambda_profit*dt
    settlement['profit_spread_yuan'] = settlement.phi_dco*settlement.awarded_mw*(
        settlement.effective_clearing_price-settlement.lambda_joint)*dt
    scenarios, lines, responses, network = _network_tables(data, r)
    dispatch = pd.DataFrame([dict(resource=g, area=data['area'][g],
        power_mw=r['p'].get(g, 0.), up_mw=r['r'].get((g, 'up'), 0.),
        down_mw=r['r'].get((g, 'down'), 0.)) for g in c['thermal']+['V10']])
    segments = []
    for (g, direction, segment), amount in r['q'].items():
        width = c['reserve_segment_mw']
        if g == 'V10':
            available = width if direction == 'up' else 0.
        else:
            room = min(c['ramp_mw'], c['thermal_max_mw']-r['p'][g] if direction == 'up' else r['p'][g])
            available = max(0., min(width, room-segment*width))
        segments.append(dict(resource=g, area=data['area'][g], direction=direction,
            segment=segment+1, price=c['reserve_prices'][g][segment], offered_mw=width,
            available_mw=available, awarded_mw=amount))
    segments = pd.DataFrame(segments)
    prices = pd.DataFrame([dict(area=a, direction=d, demand_mw=data['requirements'][a, d],
        cleared_mw=sum(v for (g, b, s), v in r['allocation'].items() if b == a and s == d),
        price=value) for (a, d), value in r['reserve_price'].items()])
    costs = {d:dt*sum(c['reserve_prices'][g][i]*v for (g, direction, i), v in r['q'].items()
                     if direction == d) for d in ('up', 'down')}
    metric.update(system_cost_yuan=r['objective'], energy_cost_yuan=r['energy_cost'],
        up_reserve_cost_yuan=costs['up'], down_reserve_cost_yuan=costs['down'],
        reserve_cost_yuan=costs['up']+costs['down'], reserve_payment_yuan=float(payments.payment.sum()),
        dco_revenue_yuan=revenue, dco_bid_cost_yuan=bid, dco_profit_yuan=profit,
        profit_markup_yuan=float(settlement.profit_markup_yuan.sum()) if scheme == 'S2' else np.nan,
        profit_spread_yuan=float(settlement.profit_spread_yuan.sum()) if scheme == 'S2' else np.nan,
        virtual_award_mw=r['r'].get(('V10', 'up'), 0.),
        min_network_headroom_mw=float(network.headroom_mw.min()),
        max_network_dual=float(network.absolute_dual.max()),
        economic_congestion_count=int(network.economic_congestion.sum()))
    checks = []
    def check(name, value, tolerance=config['tolerance']):
        checks.append(dict(check=name, residual=float(value), tolerance=tolerance, passed=bool(value <= tolerance)))
    residuals = [abs(x.Slack) if x.Sense == '=' else max(0., -x.Slack) if x.Sense == '<'
                 else max(0., x.Slack) for x in model.getConstrs()]
    residuals += [max(0., x.LB-x.X, x.X-x.UB) for x in model.getVars()]
    check('LP全部约束与变量界', max(residuals))
    reconstructed_energy = dt*sum(c['energy_prices'][g][i]*v for (g, i), v in r['e'].items())
    check('能量逐档成本回算', abs(reconstructed_energy-r['energy_cost']))
    check('系统成本回算', abs(reconstructed_energy+sum(costs.values())-r['objective']))
    for field in ('balance_residual_mw', 'area_balance_residual_mw', 'angle_residual_mw',
                  'capacity_violation_mw', 'generator_violation_mw'):
        check(field, scenarios[field].abs().max())
    check('九场景完整', abs(scenarios.scenario.nunique()-9))
    check('全部线路与断面限额', max(0., -network.headroom_mw.min()))
    for row in prices.itertuples():
        check(f'区域{row.area}_{row.direction}需求', max(0., row.demand_mw-row.cleared_mw))
    for (g, d), value in r['r'].items():
        check(f'{g}_{d}分配不重复', abs(sum(r['allocation'][g, a, d] for a in (1, 2))-value))
    check('DCO利润回算', abs(profit-(revenue-bid)))
    check('联合体分成支付守恒', abs(settlement.dco_revenue.sum()+settlement.go_revenue.sum()-services.payment.sum()))
    virtual_payment = payments.query("resource == 'V10'").payment.sum()
    check('联合体收入服务区域回算', abs(virtual_payment-settlement.consortium_revenue.sum()))
    check('式97逐档利润分解', abs((settlement.profit_markup_yuan+settlement.profit_spread_yuan).sum()
                                         -(settlement.dco_revenue-settlement.dco_bid_cost).sum()))
    if scheme == 'S2':
        check('虚拟备用任务报价容量', max(0., metric['virtual_award_mw']-offer.increment_mw.sum()))
        check('配套机组可用空间', max(0., r['p']['G2']+c['paired_support_ratio']*metric['virtual_award_mw']-c['thermal_max_mw']))
    # 单项需求微扰固定当前误差，不能把共同放缩路径的斜率当区域采购边际价。
    audits = []
    for (a, direction), dual in r['reserve_price'].items():
        derivatives = []
        statuses = []
        for sign in (-1, 1):
            altered = market.prepare(c)
            altered['requirements'][a, direction] += sign*config['price_epsilon_mw']
            z = market.solve(altered, scheme)
            statuses.append(z['status'])
            derivative = np.nan
            if z['status'] == 2:
                derivative = (z['objective']-r['objective'])/(sign*config['price_epsilon_mw']*dt)
                z['model'].dispose()
            elif z['status'] not in (3, 4):
                raise RuntimeError('价格微扰求解异常')
            derivatives.append(derivative)
        left, right = derivatives
        # 容量上边界的右扰动不可行时，保留状态并仅检查可用的左侧。
        gap = max([0.]+([left-dual] if np.isfinite(left) else [])+
                  ([dual-right] if np.isfinite(right) else []))
        check(f'区域{a}_{direction}对偶包络', gap, config['price_tolerance'])
        audits.append(dict(area=a, direction=direction, dual_price=dual, left_price=left, right_price=right,
            left_status=statuses[0], right_status=statuses[1],
            nondifferentiable=not np.isfinite(right) or not np.isfinite(left) or abs(right-left)>config['price_tolerance'],
            passed=gap <= config['price_tolerance']))
    allocations = pd.DataFrame([dict(resource=g, service_area=a, direction=d, reserve_mw=v)
                               for (g, a, d), v in r['allocation'].items()])
    participation = pd.DataFrame([dict(resource=g, service_area=a, error_sign=s, coefficient=v)
                                 for (g, a, s), v in r['chi'].items()])
    tables = dict(prices=prices, dispatch=dispatch, segments=segments, settlement=settlement,
        service_settlement=services, resource_settlement=payments, allocations=allocations,
        participation=participation, scenarios=scenarios, scenario_lines=lines, responses=responses,
        network=network, network_duals=pd.DataFrame(r['network_duals']), price_audit=pd.DataFrame(audits),
        nodal_prices=pd.DataFrame({'bus':range(1, 15), 'price':r['energy_price']}))
    return dict(metrics=metric, model=model, config=c, tables=tables, checks=checks)


def _representatives(metrics, config):
    rows = []
    tol = config['tolerance']
    dual_tol = config['dual_tolerance']
    for demand, group in metrics.groupby('total_up_mw', sort=True):
        pair = group.set_index('scheme')
        feasible = len(pair) == 2 and (pair.status == 'optimal').all()
        row = dict(total_up_mw=demand, feasible=bool(feasible), eligible=False)
        if feasible:
            s1, s2 = pair.loc['S1'], pair.loc['S2']
            row.update(s1_economic_congestion=bool(s1.economic_congestion_count > 0),
                s2_no_congestion=bool(s2.min_network_headroom_mw > tol and s2.max_network_dual <= dual_tol),
                s1_cost_yuan=float(s1.system_cost_yuan), s2_cost_yuan=float(s2.system_cost_yuan),
                cost_saving_yuan=float(s1.system_cost_yuan-s2.system_cost_yuan),
                s1_profit_yuan=float(s1.dco_profit_yuan), s2_profit_yuan=float(s2.dco_profit_yuan),
                profit_increase_yuan=float(s2.dco_profit_yuan-s1.dco_profit_yuan),
                s2_min_headroom_mw=float(s2.min_network_headroom_mw), s2_max_network_dual=float(s2.max_network_dual))
            row['eligible'] = bool(row['s1_economic_congestion'] and row['s2_no_congestion']
                                   and row['cost_saving_yuan'] > tol and row['profit_increase_yuan'] > tol)
        rows.append(row)
    candidates = pd.DataFrame(rows)
    good = candidates[candidates.eligible]
    selected = good.iloc[0].to_dict() if len(good) else None
    return candidates, selected


def run_reserve_demand_sensitivity(clearing, chapter3, config, root, integration_config):
    """编排任务DR基线、独立需求点、原始结果写盘与代表场景筛选。"""
    out = Path(root)/config['output_dir']
    out.mkdir(parents=True, exist_ok=True)
    c, offer = attach_offer(clearing, chapter3)
    c['paired_support_ratio'] = chapter3['parameters']['alpha'][1]/chapter3['parameters']['alpha'][0]
    # 固定单纯形算法以重复选取对偶，物理/经济模型不变；源基准参数另存。
    source_config = deepcopy(c)
    c['full_solver_options'] = {}
    c['solver_options']['Method'] = 1
    p = deepcopy(chapter3['parameters'])
    p['dr_optimality_tolerance'] = integration_config['dr_optimality_tolerance']
    mode = config['mode']
    rho = float(chapter3['admissions'].query('mode == @mode and migration_gb == 0').baseline_rho.iloc[0])
    print('计算固定S1需求响应收益基线（与电网需求扫描独立）', flush=True)
    dr = solve_dr(p, chapter3['samples'], rho, integration_config['dr_price'], integration_config['dr_cap_mw'])
    dr_summary = {key:value for key, value in dr.items() if not isinstance(value, pd.DataFrame)}
    (out/'dr_summary.json').write_text(json.dumps(dr_summary, ensure_ascii=False, indent=2)+'\n')
    for name in ('hourly', 'layers', 'risk'):
        dr[name].to_csv(out/f'dr_{name}.csv.gz', index=False, compression='gzip')
    rows, checks, inputs, all_tables = [], [], [], {}
    def check(name, value, tolerance=config['tolerance']):
        checks.append(dict(scheme='shared', total_up_mw=np.nan, check=name,
            residual=float(value), tolerance=tolerance, passed=bool(value <= tolerance)))
    check('DR守恒', dr['max_residual'])
    check('DR因果实现达到LP上界', abs(dr['causal_implementation_gap']), p['dr_optimality_tolerance'])
    check('DR只扣一次风险', abs(dr['gross_revenue']-dr['risk_cost']-dr['net_revenue']))
    baseline_up = sum(c['wind_forecast_mw'][a]*c['reserve_requirement_fraction'][a]['up'] for a in ('1', '2'))
    restored, _ = scaled_config(c, baseline_up)
    check('k等于1恢复基准输入', float(restored != c), 0.)
    for demand in config['total_up_mw']:
        cc, k = scaled_config(c, demand)
        d = market.prepare(cc)
        unchanged = {key:value for key, value in cc.items() if key not in ('wind_error_bounds_mw', 'reserve_requirement_fraction')}
        original = {key:value for key, value in c.items() if key not in ('wind_error_bounds_mw', 'reserve_requirement_fraction')}
        check(f'{demand:g}MW仅变动误差和需求', float(unchanged != original), 0.)
        for a in (1, 2):
            item = dict(total_up_mw=demand, multiplier=k, area=a,
                negative_error_mw=d['intervals'][a][0], positive_error_mw=d['intervals'][a][1],
                up_requirement_mw=d['requirements'][a, 'up'], down_requirement_mw=d['requirements'][a, 'down'])
            inputs.append(item)
            base_errors = c['wind_error_bounds_mw'][str(a)]
            base_req = c['reserve_requirement_fraction'][str(a)]
            base_wind = c['wind_forecast_mw'][str(a)]
            ratios = [item['negative_error_mw']/base_errors[0], item['positive_error_mw']/base_errors[1],
                      item['up_requirement_mw']/(base_wind*base_req['up']),
                      item['down_requirement_mw']/(base_wind*base_req['down'])]
            check(f'{demand:g}MW区域{a}统一倍率及所有比例', max(abs(x-k) for x in ratios))
            print(f'正备用合计{demand:g}MW，k={k:.6f}，区域{a}：误差[{item["negative_error_mw"]:.6f}, '
                  f'{item["positive_error_mw"]:.6f}]MW；正/负需求={item["up_requirement_mw"]:.6f}/'
                  f'{item["down_requirement_mw"]:.6f}MW', flush=True)
        hashes = []
        for scheme in ('S1', 'S2'):
            case = compute_demand_case(c, offer, scheme, demand, dr, config)
            directory = out/'cases'/f'up_{demand:g}'/scheme
            directory.mkdir(parents=True, exist_ok=True)
            try:
                case['model'].write(str(directory/'model.lp'))
                if case['metrics']['status'] != 'optimal':
                    case['model'].write(str(directory/'iis.ilp'))
                (directory/'parameters.json').write_text(json.dumps(case['config'], ensure_ascii=False, indent=2)+'\n')
                hashes.append(hashlib.sha256(json.dumps(case['config'], sort_keys=True).encode()).hexdigest())
                rows.append(case['metrics'])
                checks.extend(dict(scheme=scheme, total_up_mw=demand, **x) for x in case['checks'])
                pd.DataFrame(case['checks']).to_csv(directory/'acceptance.csv', index=False)
                for name, table in case['tables'].items():
                    table.to_csv(directory/f'{name}.csv', index=False)
                    all_tables.setdefault(name, []).append(table.assign(scheme=scheme, total_up_mw=demand, multiplier=k))
                print(f'{scheme} {demand:g}MW：{case["metrics"]["status"]}，系统成本='
                      f'{case["metrics"]["system_cost_yuan"]:.2f}，DCO利润={case["metrics"]["dco_profit_yuan"]:.2f}', flush=True)
            finally:
                case['model'].dispose()
        check(f'{demand:g}MW两方案公共物理输入一致', float(hashes[0] != hashes[1]), 0.)
    metrics = pd.DataFrame(rows)
    checks = pd.DataFrame(checks)
    inputs = pd.DataFrame(inputs)
    tables = {name:pd.concat(items, ignore_index=True) for name, items in all_tables.items()}
    candidates, selected = _representatives(metrics, config)
    for name, table in dict(metrics=metrics, acceptance=checks, scenario_inputs=inputs,
                            representative_candidates=candidates, input_offer=offer, **tables).items():
        table.to_csv(out/f'{name}.csv', index=False)
    (out/'representative_scenario.json').write_text(json.dumps(selected, ensure_ascii=False, indent=2)+'\n')
    if selected is not None:
        demand = selected['total_up_mw']
        representative = out/'representative'
        representative.mkdir(exist_ok=True)
        for name, table in tables.items():
            table[table.total_up_mw == demand].to_csv(representative/f'{name}.csv', index=False)
    (out/'scan_config.json').write_text(json.dumps(config, ensure_ascii=False, indent=2)+'\n')
    (out/'baseline_parameters.json').write_text(json.dumps(source_config, ensure_ascii=False, indent=2)+'\n')
    fixed = dict(clearing_config=c, task_parameters=p,
        samples_sha256=hashlib.sha256(chapter3['samples'].tobytes()).hexdigest(),
        forecast_sha256=hashlib.sha256(chapter3['forecast'].tobytes()).hexdigest())
    (out/'fixed_inputs.json').write_text(json.dumps(fixed, ensure_ascii=False, indent=2)+'\n')
    manifest = dict(python=sys.executable, gurobi=list(market.gp.gurobi.version()),
        code_sha256={str(path):hashlib.sha256(path.read_bytes()).hexdigest() for path in
            [Path(__file__), Path(market.__file__), Path(__file__).with_name('ch4_congestion_integration.py')]},
        all_calculation_passed=bool(checks.passed.all()), calculation_checks=len(checks),
        feasible_cases=int((metrics.status == 'optimal').sum()), case_count=len(metrics),
        representative_found=selected is not None, fixed_proportions=True,
        numerical_solver='dual simplex; same objective and constraints as 1102')
    (out/'run_manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2)+'\n')
    result = dict(output_dir=out, metrics=metrics, checks=checks, inputs=inputs, offer=offer,
        candidates=candidates, representative=selected, config=config, **tables)
    if not checks.passed.all():
        raise AssertionError(checks.query('not passed').to_string(index=False))
    return result


def plot_reserve_demand_sensitivity(result, first_figure=23, style=None):
    """只消费保存的数值；图号23—28固定，不依赖是否运行前章。"""
    import matplotlib.pyplot as plt
    style = style or {}
    plt.rcParams['font.sans-serif'] = style.get('fonts', ['Arial Unicode MS', 'DejaVu Sans'])
    plt.rcParams['axes.unicode_minus'] = False
    plt.rcParams['font.size'] = style.get('font_size', 10)
    out = result['output_dir']
    manifest = []
    metrics = result['metrics']
    selected = result['config']['highlight_up_mw']
    def save(fig, name, caption):
        number = first_figure+len(manifest)
        fig.suptitle(f'图{number}  {caption}', fontsize=14)
        files = []
        for suffix in style.get('formats', ['png', 'pdf']):
            path = out/f'figure_{number}_{name}.{suffix}'
            fig.savefig(path, dpi=style.get('dpi', 180), bbox_inches='tight')
            files.append(str(path))
        plt.close(fig)
        manifest.append(dict(figure=number, number=number, name=name, caption=caption, files=files))
    def axes_style(ax, ylabel, xlabel='全系统正备用需求 / MW'):
        ax.set(xlabel=xlabel, ylabel=ylabel)
        ax.grid(axis='y', alpha=.22)
        ax.ticklabel_format(axis='y', style='plain', useOffset=False)
    # 区域共享采购：全部资源报价只是参考，不误画成区域内独立供给曲线。
    fig, axes = plt.subplots(1, 2, figsize=(16, 6.5), layout='constrained')
    blocks = result['segments'].query("scheme == 'S2' and total_up_mw == 166 and direction == 'up'")
    blocks = blocks.sort_values(['price', 'resource', 'segment'])
    for area, ax in zip((1, 2), axes):
        boundary, seen = 0., set()
        for row in blocks.itertuples():
            end = boundary+row.available_mw
            if end > boundary:
                ax.plot([boundary, end], [row.price]*2, color=COLORS[row.resource], lw=2.5, alpha=.65,
                        label=row.resource+'报价' if row.resource not in seen else None)
                seen.add(row.resource)
            boundary = end
        prices = result['prices'].query("scheme == 'S2' and area == @area and direction == 'up'").sort_values('total_up_mw')
        ax.plot(prices.total_up_mw, prices.price, 'o-', color='#222222', lw=1.4, ms=3,
                label=f'区域{area}真实边际价（采样点连线）')
        for j, demand in enumerate(selected):
            point = prices[prices.total_up_mw == demand]
            if point.empty:
                continue
            price = float(point.price.iloc[0])
            color = plt.get_cmap('tab10')(j)
            ax.axvline(demand, ls='--', lw=.8, alpha=.6, color=color)
            ax.scatter(demand, price, s=45, color=color, zorder=5)
            ax.annotate(f'{demand:g} MW\n{price:.2f}', (demand, price),
                        xytext=(-3 if demand >= 160 else 4, 14+12*(j % 2)),
                        textcoords='offset points', ha='right' if demand >= 160 else 'left', fontsize=9, color=color)
        ax.set_title(f'S2区域{area}服务价格 / 全网共享供给')
        axes_style(ax, '正备用价格 / [元/(MW·h)]')
        ax.legend(fontsize=8, loc='upper left', ncol=2)
        ax.margins(y=.25)
    fig.supxlabel('彩色阶梯为166 MW基准出力下的全网可用报价；价格由各点联合优化得到，连线不代表精确断点。', fontsize=9)
    save(fig, 's2_quantity_price_steps', '方案2正备用量价阶梯与需求变化')
    main = metrics[metrics.total_up_mw.isin(selected)]
    ymax = main.system_cost_yuan.max()*1.2
    for scheme in ('S1', 'S2'):
        fig, ax = plt.subplots(figsize=(10, 6), layout='constrained')
        data = main[main.scheme == scheme].set_index('total_up_mw').reindex(selected)
        x = np.arange(len(data))
        bottom = np.zeros(len(data))
        for field, label, color in [('energy_cost_yuan', '电能量报价成本', '#4477AA'),
                ('up_reserve_cost_yuan', '正备用报价成本', '#EE7733'),
                ('down_reserve_cost_yuan', '负备用报价成本', '#228833')]:
            values = data[field].to_numpy()
            ax.bar(x, values, bottom=bottom, width=.6, color=color, label=label)
            bottom += values
        for xx, total in zip(x, bottom):
            if np.isfinite(total):
                ax.text(xx, total+ymax*.012, f'{total:,.2f}', ha='center', fontsize=10)
            else:
                ax.text(xx, ymax*.1, '不可行', ha='center')
        ax.set_xticks(x, [f'{d:g}' for d in selected])
        axes_style(ax, '系统联合调度报价成本 / 元')
        ax.set_ylim(0, ymax)
        ax.legend(loc='upper left', ncol=3, fontsize=9)
        save(fig, scheme.lower()+'_system_cost', f'方案{scheme[-1]}系统调度成本')
    # 每行一个网络对象，每列一个方案；每个扫描点都保留九场景极值。
    fig, axes = plt.subplots(4, 2, figsize=(15, 16), layout='constrained')
    for i, line in enumerate(['4-9', '5-6', '7-9', 'section']):
        for j, scheme in enumerate(('S1', 'S2')):
            ax = axes[i, j]
            data = result['network'].query('scheme == @scheme and line == @line').sort_values('total_up_mw')
            x = data.total_up_mw.to_numpy()
            color = SCHEME_COLORS[scheme]
            ax.fill_between(x, data.min_flow_mw.to_numpy(), data.max_flow_mw.to_numpy(),
                            alpha=.22, color=color, label='九场景潮流范围')
            ax.plot(x, data.base_flow_mw, 'o-', color=color, ms=3, label='基准潮流')
            ax.plot(x, data.min_flow_mw, ':', color=color, lw=.8)
            ax.plot(x, data.max_flow_mw, ':', color=color, lw=.8)
            ax.axhline(data.upper_mw.iloc[0], color='#A33333', ls='--', lw=1, label='上下限')
            ax.axhline(data.lower_mw.iloc[0], color='#A33333', ls='--', lw=1)
            active = data[data.economic_congestion]
            binding_flow = np.where(abs(active.min_flow_mw-active.lower_mw) <=
                                    abs(active.max_flow_mw-active.upper_mw),
                                    active.min_flow_mw, active.max_flow_mw)
            ax.scatter(active.total_up_mw, binding_flow, color='#B22222', marker='x', s=55,
                       label='经济阻塞', zorder=6)
            ax.set_title(scheme+'：'+('区域1→区域2有向断面' if line == 'section' else '联络线'+line))
            axes_style(ax, '有向潮流 / MW')
            if line == 'section':
                inset = ax.inset_axes([.19, .12, .62, .28])
                inset.fill_between(x, data.min_flow_mw.to_numpy(), data.max_flow_mw.to_numpy(), color=color, alpha=.25)
                inset.plot(x, data.base_flow_mw, color=color, lw=1)
                inset.set_title('实际潮流局部放大', fontsize=8)
                inset.tick_params(labelsize=7)
            if i == 0:
                ax.legend(loc='lower left', fontsize=8, ncol=2)
    save(fig, 'network_flow', '各备用需求下的线路、断面潮流与阻塞')
    demands = sorted(metrics.total_up_mw.unique())
    x = np.arange(len(demands))
    width = .38
    def grouped_bars(ax, field):
        for i, scheme in enumerate(('S1', 'S2')):
            data = metrics[metrics.scheme == scheme].set_index('total_up_mw').reindex(demands)
            ax.bar(x + (i-.5)*width, data[field].to_numpy(), width=width,
                   color=SCHEME_COLORS[scheme], label=scheme)
            for pos, status in zip(x + (i-.5)*width, data.status):
                if status != 'optimal':
                    ax.annotate('不可行', (pos, 0), xytext=(0, 4), textcoords='offset points',
                                rotation=90, ha='center', va='bottom', fontsize=8)
        ax.set_xticks(x, [f'{value:g}' for value in demands], rotation=45, ha='right')
    fig, ax = plt.subplots(figsize=(15, 6), layout='constrained')
    grouped_bars(ax, 'up_reserve_cost_yuan')
    axes_style(ax, '正备用中标报价成本 / 元')
    ax.legend()
    save(fig, 'up_reserve_cost', '不同需求下的正备用出清成本')
    fig, axes = plt.subplots(1, 3, figsize=(21, 6.5), layout='constrained')
    for ax, field, title in zip(axes,
            ['dco_revenue_yuan', 'dco_bid_cost_yuan', 'dco_profit_yuan'],
            ['毛收入', '扣除成本', '净利润']):
        grouped_bars(ax, field)
        axes_style(ax, title+' / 元')
        ax.set_ylim(0, 900)
        ax.set_yticks(np.arange(0, 901, 200))
        ax.set_title(title)
        ax.legend()
        ax.axhline(0, color='black', lw=.6)
    fig.supxlabel('S1：需求响应收入减一次联合风险成本；S2：虚拟备用分成收入减DCO中标报价成本。', fontsize=10)
    save(fig, 'dco_finance', '不同需求下的数据中心收入、成本与利润')
    (out/'figure_manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2)+'\n')
    return manifest


def write_reserve_demand_report(result):
    """报告由原始格点、逐档结算和网络证据动态生成。"""
    out = result['output_dir']
    metrics = result['metrics']
    tol = result['config']['tolerance']
    lines = ['# 6.2.4 同步修改与仿真验算', '',
        '## 实验口径与公式适配', '',
        '以1102成本优选为基线，k=D⁺/166。两个区域全部预测误差上下界、正负备用需求均乘同一k；'
        '负备用总需求为16k MW。扫描20～180 MW、步长10 MW，补入166 MW。'
        '固定预测风电、负荷、网络、机组身份与报价、任务样本和结算时长。'
        '这是误差范围与采购需求共同增长的实验，不能解释为固定误差下单独采购需求变化。', '',
        '复用congestion_clearing：预测值进入基准平衡；实际误差加chi响应进入调用潮流；'
        '容量按服务区域分配且不重复；四个符号区间的鲁棒约束由九个独立端点复核。'
        '备用价格为单项需求约束Pi/时长，节点电价汇总基准、鲁棒线路和断面乘子。'
        '保留理论公式；执行说明与本节实验描述已更新。', '',
        '复用第三章真实queued三档报价与服务区域结算。联合体收入按实际中标容量分档，再按DCO/GO成本贡献分成。'
        'S1沿用固定DR收入扣一次联合风险成本；S2为分成收入扣DCO中标报价成本。'
        '系统调度报价成本为能量加正负备用成本，不扣DR利润、不加容量支付。'
        '为可复现地选取LP对偶，本节统一使用对偶单纯形，目标与约束保持1102口径。', '',
        '## 各点区域输入', '', result['inputs'].to_markdown(index=False, floatfmt='.6f'), '',
        '## 系统成本与利润', '',
        metrics[['scheme', 'total_up_mw', 'status', 'system_cost_yuan', 'up_reserve_cost_yuan',
                 'down_reserve_cost_yuan', 'reserve_payment_yuan', 'virtual_award_mw',
                 'dco_profit_yuan', 'min_network_headroom_mw']].to_markdown(index=False, floatfmt='.4f'), '',
        '## 代表场景', '']
    chosen = result['representative']
    if chosen is None:
        lines.append('当前扫描没有同时满足四项条件的点。未自动调整其他参数；所有候选及失败条件保留于representative_candidates.csv。')
    else:
        demand = chosen['total_up_mw']
        lines += [f'选择满足全部条件的最低需求点 **{demand:g} MW**（k={demand/166:.6f}）。', '',
            f'- S1存在经济阻塞；S2全部线路及断面最小余量为{chosen["s2_min_headroom_mw"]:.6f} MW，'
            f'最大网络影子价格绝对值汇总为{chosen["s2_max_network_dual"]:.6g}。',
            f'- 系统成本S1/S2为{chosen["s1_cost_yuan"]:,.2f}/{chosen["s2_cost_yuan"]:,.2f}元，'
            f'降低{chosen["cost_saving_yuan"]:,.2f}元。',
            f'- 数据中心净利润S1/S2为{chosen["s1_profit_yuan"]:,.2f}/{chosen["s2_profit_yuan"]:,.2f}元，'
            f'增加{chosen["profit_increase_yuan"]:,.2f}元。', '',
            '代表点两方案全部原始表见representative/；模型和完整参数见cases/up_'+f'{demand:g}/。', '',
            result['network'].query('total_up_mw == @demand and (is_tie or kind == "section")')
                [['scheme','line','min_flow_mw','max_flow_mw','lower_mw','upper_mw','headroom_mw','economic_congestion']]
                .to_markdown(index=False, floatfmt='.6f')]
    lines += ['', '## 趋势、换档与异常归因', '']
    pair_cost = metrics.pivot(index='total_up_mw', columns='scheme', values='system_cost_yuan')
    higher = pair_cost[pair_cost.S2 > pair_cost.S1+tol]
    if len(higher):
        lines.append('低需求下S2并非总能降本：'+ '；'.join(
            f'{demand:g} MW时S2高{row.S2-row.S1:.4f}元' for demand, row in higher.iterrows())+
            '。S2的G2退出普通备用，V10的实际中标尚小；两方案参与资源集合不同，'
            '不能将虚拟资源加入直接解释为可行集单向扩大。具体中标替代见segments.csv。')
    for scheme in ('S1', 'S2'):
        data = metrics.query('scheme == @scheme and status == "optimal"').sort_values('total_up_mw')
        if data.empty:
            continue
        first, last = data.iloc[0], data.iloc[-1]
        trend = '非递减' if np.all(np.diff(data.system_cost_yuan) >= -tol) else '存在非单调变化'
        lines.append(f'{scheme}系统成本在已测{first.total_up_mw:g}～{last.total_up_mw:g} MW间{trend}，'
                     f'由{first.system_cost_yuan:,.2f}变为{last.system_cost_yuan:,.2f}元。')
        for area in (1, 2):
            p = result['prices'].query('scheme == @scheme and area == @area and direction == "up"').sort_values('total_up_mw')
            if p.empty:
                continue
            lines.append(f'{scheme}区域{area}正备用价格：'+'；'.join(
                f'{x.total_up_mw:g} MW→{x.price:.4f}' for x in p.itertuples())+' 元/(MW·h)。')
            for before, after in zip(list(p.itertuples())[:-1], list(p.itertuples())[1:]):
                if abs(after.price-before.price) <= result['config']['price_tolerance']:
                    continue
                b = result['segments'].query('scheme == @scheme and total_up_mw == @before.total_up_mw and direction == "up"')
                a = result['segments'].query('scheme == @scheme and total_up_mw == @after.total_up_mw and direction == "up"')
                def awards(table):
                    return ', '.join(f'{x.resource}档{x.segment}:{x.awarded_mw:.2f}' for x in table.itertuples() if x.awarded_mw > tol)
                if area == 1:
                    lines.append(f'- {scheme} {before.total_up_mw:g}→{after.total_up_mw:g} MW，'
                        f'区域1价格{before.price:.4f}→{after.price:.4f}；全网正备用中标：[{awards(b)}]→[{awards(a)}]。')
    s2 = metrics.query('scheme == "S2" and status == "optimal"').sort_values('total_up_mw')
    capacity = float(result['offer'].increment_mw.sum())
    saturated = s2[s2.virtual_award_mw >= capacity-tol]
    if len(saturated):
        lines.append(f'V10在已测{float(saturated.iloc[0].total_up_mw):g} MW首次中标满{capacity:g} MW。'
            '三档任务报价与配套GO申报总量均为该容量；节点10可削减负荷上限为50 MW，'
            '因此这里不能把50 MW节点负荷边界说成当前中标平台的原因。实际配套出力空间另由逐点约束核验。')
    for before, after in zip(list(s2.itertuples())[:-1], list(s2.itertuples())[1:]):
        if abs(after.dco_profit_yuan-before.dco_profit_yuan) <= tol:
            lines.append(f'S2已测相邻{before.total_up_mw:g}～{after.total_up_mw:g} MW利润保持'
                f'{before.dco_profit_yuan:.4f}元，中标{before.virtual_award_mw:.4f}→{after.virtual_award_mw:.4f} MW；'
                '只对这两个已测点认定平台，不推断未测区间精确阈值。')
    tight = metrics.query('scheme == "S2" and status == "optimal" and economic_congestion_count == 0 and min_network_headroom_mw <= @tol')
    if len(tight):
        lines.append('S2在'+ '、'.join(f'{x:g}' for x in tight.total_up_mw)+
            ' MW无非零网络对偶，但仍有线路触及限额；不满足本节代表场景要求的严格正余量。'
            '经济阻塞与零价格紧约束分别记录。')
    for before, after in zip(list(s2.itertuples())[:-1], list(s2.itertuples())[1:]):
        if abs(after.dco_profit_yuan-before.dco_profit_yuan) <= tol:
            continue
        b = result['settlement'].query('scheme == "S2" and total_up_mw == @before.total_up_mw')
        a = result['settlement'].query('scheme == "S2" and total_up_mw == @after.total_up_mw')
        w0, w1 = (float((x.phi_dco*x.awarded_mw).sum()) for x in (b, a))
        price0, price1 = float(b.effective_clearing_price.iloc[0]), float(a.effective_clearing_price.iloc[0])
        dt = float(json.loads((out/'fixed_inputs.json').read_text())['clearing_config']['dt_hours'])
        price_effect = (price1-price0)*w0*dt
        mix_effect = price1*(w1-w0)*dt
        cost_effect = -(after.dco_bid_cost_yuan-before.dco_bid_cost_yuan)
        delta = after.dco_profit_yuan-before.dco_profit_yuan
        if abs(price_effect+mix_effect+cost_effect-delta) > tol:
            raise AssertionError('相邻点利润分解不守恒')
        lines.append(f'S2 {before.total_up_mw:g}→{after.total_up_mw:g} MW利润变化{delta:+.4f}元：'
            f'价格效应{price_effect:+.4f}、中标与分成组合效应{mix_effect:+.4f}、成本效应{cost_effect:+.4f}元；'
            f'V10中标{before.virtual_award_mw:.4f}→{after.virtual_award_mw:.4f} MW。')
    lines += ['', '采购需求和误差范围同步变化会改变网络与能量调度，价格不保证随需求单调，'
        '也不保证等于某个原始报价档位。图23的报价阶梯仅为166 MW基准参考，黑线连接真实采样价格，'
        '未把采样间区间宣称为精确阶梯断点。逐档中标、网络余量与乘子见segments.csv、network.csv和network_duals.csv。', '',
        '不可行点保留求解状态和IIS，成本、价格、利润留空。价格微扰固定当前误差，'
        '左右导数包络检验对偶；不可行的单侧微扰保留其状态，不声称边界价格唯一。', '',
        '## 验收与图件', '',
        f'计算验收 **{int(result["checks"].passed.sum())}/{len(result["checks"])}**；'
        f'扫描{len(metrics)}个方案情景，其中{int((metrics.status == "optimal").sum())}个最优可行。', '',
        '图23为S2量价阶梯，图24/25为S1/S2成本；图26为全需求线路/断面潮流，'
        '图27为独立正备用报价成本，图28为数据中心收入、成本和利润。图、表和本说明共用当前结果。', '',
        '代码/参数哈希及运行环境见run_manifest.json、fixed_inputs.json；'
        '修改前目标本与1102源本见baselines/；逐点模型、参数、验收与结算见cases/。']
    independent_path = out/'independent_verification.json'
    if independent_path.is_file():
        independent = json.loads(independent_path.read_text())
        lines += ['', f'独立落盘复核 **{independent["passed"]}/{independent["total"]}**，'
            f'由配置、调度和参与系数以节点相角法重建九场景，最大潮流差{independent["max_flow_error"]:.3g} MW。'
            '明细见independent_verification.csv；公式—代码对应见formula_mapping.csv。']
    path = out/'修改记录与仿真验算.md'
    path.write_text('\n'.join(lines)+'\n', encoding='utf-8')
    return path
