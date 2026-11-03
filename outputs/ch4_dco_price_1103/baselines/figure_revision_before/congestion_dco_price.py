"""6.2.5：1102固定物理工况下DCO报价与联合体利润项扫描。

计算函数只返回数值、模型和验算；编排负责写盘与模型释放。
"""
from copy import deepcopy
from pathlib import Path
import hashlib
import json
import sys
import numpy as np
import pandas as pd
from . import congestion_clearing as market
from .ch4_congestion_integration import attach_offer, settle_resources, settle_virtual

COLORS = {'G1':'#173A63','G2':'#57335C','G3':'#66501F','G8':'#285943',
          'G6':'#F5A623','G9':'#F2776A','V10':'#00A6A6'}


def make_offer(base, dco_scale, profit_scale):
    # 式38：报价情景，不重新改变任务调度或物理成本。
    offer = base.copy(deep=True)
    offer['lambda_dco'] = base.lambda_dco*dco_scale
    offer['lambda_profit'] = base.lambda_profit*profit_scale
    offer['lambda_joint'] = offer.lambda_dco+offer.lambda_go+offer.lambda_profit
    return offer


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


def compute_price_case(baseline, base_offer, dco_scale, profit_scale, config):
    """计算层无写盘/绘图；返回原始表、验算和由调用方释放的模型。"""
    offer = make_offer(base_offer, dco_scale, profit_scale)
    c = deepcopy(baseline)
    c["reserve_prices"]["V10"] = offer.lambda_joint.tolist()
    scheme = "S2"
    data = market.prepare(c)
    r = market.solve(data, scheme)
    metric = dict(scheme=scheme, dco_scale=float(dco_scale), profit_scale=float(profit_scale),
        lambda_profit=float(offer.lambda_profit.iloc[0]),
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
            raise RuntimeError(f'{scheme} DCO={dco_scale}, markup={profit_scale}: status={r["status"]}')
        return dict(metrics=metric, model=_infeasible_model(data, scheme), config=c, offer=offer, tables={}, checks=[])
    model = r['model']
    dt = c['dt_hours']
    settlement, services = settle_virtual(data, r, offer)
    payments = settle_resources(data, r)
    revenue = float(settlement.dco_revenue.sum())
    bid = float(settlement.dco_bid_cost.sum())
    profit = revenue-bid
    metric['consortium_revenue_yuan'] = float(settlement.consortium_revenue.sum())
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
        # 不增加1102原工况未包含的配套机组约束。
    # 单项需求微扰固定当前误差，不能把共同放缩路径的斜率当区域采购边际价。
    # 微扰只改变一行需求；用同一单纯形算法的精确基点避免障碍法
    # 小目标误差被1e-4 MW差商放大。主扫描仍使用1102原求解配置。
    audit_config = deepcopy(c)
    audit_config.pop('full_solver_options', None)
    audit_config['solver_options']['Method'] = 1
    exact = market.solve(market.prepare(audit_config), scheme)
    if exact['status'] != 2:
        raise RuntimeError('价格验算基点未得到最优解')
    audit_objective = exact['objective']
    exact['model'].dispose()
    check('价格验算基点目标一致', abs(audit_objective-r['objective']))
    audits = []
    for (a, direction), dual in r['reserve_price'].items():
        derivatives = []
        statuses = []
        for sign in (-1, 1):
            altered = market.prepare(audit_config)
            altered['requirements'][a, direction] += sign*config['price_epsilon_mw']
            z = market.solve(altered, scheme)
            statuses.append(z['status'])
            derivative = np.nan
            if z['status'] == 2:
                derivative = (z['objective']-audit_objective)/(sign*config['price_epsilon_mw']*dt)
                z['model'].dispose()
            elif z['status'] not in (3, 4):
                raise RuntimeError('价格微扰求解异常')
            derivatives.append(derivative)
        left, right = derivatives
        # 容量上边界的右扰动不可行时，保留状态并仅检查可用的左侧。
        gap = max([0.]+([left-dual] if np.isfinite(left) else [])+
                  ([dual-right] if np.isfinite(right) else []))
        check(f'区域{a}_{direction}对偶包络', gap, config['price_tolerance'])
        audits.append(dict(area=a, direction=direction, dual_price=dual, audit_method=1,
            audit_base_objective=audit_objective, scan_objective=r['objective'], left_price=left, right_price=right,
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
    return dict(metrics=metric, model=model, config=c, offer=offer, tables=tables, checks=checks)



def select_representatives(metrics, tolerance):
    """按预先规定的轴向机制选点；缺失现象明确记录，禁止补造结果。"""
    valid = metrics.query("status == 'optimal'").sort_values(['dco_scale','profit_scale'])
    selected = []
    def add(candidates, role, fallback):
        used = {(r['dco_scale'],r['profit_scale']) for r in selected}
        candidates = candidates[[tuple(x) not in used for x in candidates[['dco_scale','profit_scale']].to_numpy()]]
        observed = len(candidates)>0
        if not observed:
            candidates = fallback[[tuple(x) not in used for x in fallback[['dco_scale','profit_scale']].to_numpy()]]
        if candidates.empty:
            candidates = valid.assign(change=abs(valid.dco_profit_yuan-valid.iloc[0].dco_profit_yuan)).sort_values(
                ['change','dco_scale','profit_scale'], ascending=[False,True,True])
            candidates = candidates[[tuple(x) not in used for x in candidates[['dco_scale','profit_scale']].to_numpy()]]
        if candidates.empty:
            raise RuntimeError('可行不同情景不足六个')
        row = candidates.iloc[0].drop(labels=['change'],errors='ignore').to_dict()
        row.update(role=role, phenomenon_observed=observed, figure=26+len(selected))
        selected.append(row)
    base = valid.query('dco_scale == 1 and profit_scale == 1')
    if len(base)!=1:raise RuntimeError('缺少基准点')
    add(base,'基准',base)
    axis = valid.query('profit_scale == 1').sort_values('dco_scale')
    peak = axis[abs(axis.dco_profit_yuan-axis.dco_profit_yuan.max())<=tolerance]
    add(peak,'固定利润项：DCO轴利润最高点',axis.sort_values('dco_scale',ascending=False))
    peak_a = selected[-1]['dco_scale']
    later = axis[axis.dco_scale>peak_a]
    low = later[abs(later.dco_profit_yuan-later.dco_profit_yuan.min())<=tolerance]
    add(low,'固定利润项：峰值后利润最低点',axis.sort_values('dco_scale',ascending=False))
    axis_b = valid.query('dco_scale == 1').sort_values('profit_scale')
    add(axis_b[(axis_b.profit_scale>1)&(abs(axis_b.dco_profit_yuan-base.iloc[0].dco_profit_yuan)<=tolerance)],
        'DCO为1：提高利润项而利润保持基准',axis_b.sort_values('profit_scale',ascending=False))
    decreasing = axis_b[axis_b.dco_profit_yuan.diff() < -tolerance]
    add(decreasing,'DCO为1：首次相邻利润下降',axis_b.sort_values('profit_scale',ascending=False))
    stable = []
    for a, group in valid[valid.dco_scale>1].groupby('dco_scale',sort=True):
        group=group.sort_values('profit_scale')
        for left,right in zip(group.iloc[:-1].itertuples(),group.iloc[1:].itertuples()):
            if abs(right.dco_profit_yuan-left.dco_profit_yuan)<=tolerance:
                stable.append(dict(right._asdict(),comparison_dco_scale=a,comparison_profit_scale=left.profit_scale))
    stable = pd.DataFrame(stable) if stable else valid.iloc[:0]
    add(stable,'DCO提高后：相邻利润项变化但利润稳定',valid[valid.dco_scale>1].sort_values(
        ['dco_scale','profit_scale'],ascending=[True,False]))
    return pd.DataFrame(selected)


def run_price_sensitivity(clearing, chapter3, config, root, baseline_grid):
    out=Path(root)/config['output_dir'];out.mkdir(parents=True,exist_ok=True)
    baseline,base=attach_offer(clearing,chapter3)
    original=deepcopy(clearing);base_hash=hashlib.sha256(base.to_csv(index=False).encode()).hexdigest()
    (out/'baseline_parameters.json').write_text(json.dumps(baseline,ensure_ascii=False,indent=2)+'\n')
    (out/'scan_config.json').write_text(json.dumps(config,ensure_ascii=False,indent=2)+'\n')
    base.to_csv(out/'baseline_offer.csv',index=False)
    cases={};rows=[];checks=[]
    tol=config['tolerance']
    def check(name,residual,tolerance=tol):
        checks.append(dict(check=name,residual=float(residual),tolerance=tolerance,passed=bool(residual<=tolerance)))
    s1=baseline_grid['results']['S1']['objective']
    for a in config['dco_scales']:
        for b in config['profit_scales']:
            case=compute_price_case(baseline,base,a,b,config)
            directory=out/'cases'/f'dco_{a:g}_profit_{b:g}';directory.mkdir(parents=True,exist_ok=True)
            try:
                c=case['config'];offer=case['offer'];m=case['metrics']
                m.update(s1_system_cost_yuan=s1,system_saving_yuan=s1-m['system_cost_yuan'])
                (directory/'parameters.json').write_text(json.dumps(c,ensure_ascii=False,indent=2)+'\n')
                offer.to_csv(directory/'offer.csv',index=False)
                if m['status']!='optimal':
                    case['model'].write(str(directory/'iis.ilp'))
                else:
                    for name,table in case['tables'].items():table.to_csv(directory/f'{name}.csv',index=False)
                    for r in case['tables']['prices'].itertuples():m[f'area{r.area}_{r.direction}_price']=r.price
                    for ch in case['checks']:checks.append(dict(ch,check=f'{a:g}_{b:g}_'+ch['check']))
                    check(f'{a}_{b}_联合报价',abs(offer.lambda_joint-(a*base.lambda_dco+base.lambda_go+b*base.lambda_profit)).max())
                    check(f'{a}_{b}_容量固定',abs(offer.increment_mw-base.increment_mw).max())
                    check(f'{a}_{b}_GO报价固定',abs(offer.lambda_go-base.lambda_go).max())
                    fixed=deepcopy(c);fixed['reserve_prices']['V10']=baseline['reserve_prices']['V10']
                    check(f'{a}_{b}_其余输入固定',float(fixed!=baseline),0.)
                # 大扫描不持有Gurobi模型，只保留结构化数值。
                cases[a,b]=dict(metrics=m,tables=case['tables'],offer=offer)
                rows.append(m)
            finally:case['model'].dispose()
        print(f'6.2.5 DCO×{a:g}：{len(config["profit_scales"])}个利润项格点完成',flush=True)
    metrics=pd.DataFrame(rows);valid=metrics.query("status == 'optimal'")
    metrics.to_csv(out/'metrics.csv',index=False)
    if valid.empty:raise RuntimeError('全部扫描点不可行；已保存IIS')
    old=baseline_grid['results']['S2'];basecase=cases[1.,1.];bm=basecase['metrics']
    check('基准目标复现',abs(bm['system_cost_yuan']-old['objective']))
    check('基准V10中标复现',abs(bm['virtual_award_mw']-old['r']['V10','up']))
    oldset,_=settle_virtual(baseline_grid['data'],old,base)
    check('基准利润复现',abs(bm['dco_profit_yuan']-(oldset.dco_revenue-oldset.dco_bid_cost).sum()))
    for r in basecase['tables']['prices'].itertuples():
        check(f'基准区域{r.area}_{r.direction}价格复现',abs(r.price-old['reserve_price'][r.area,r.direction]),config['price_tolerance'])
    check('源配置未修改',float(original!=clearing),0.)
    check('源报价未修改',float(base_hash!=hashlib.sha256(base.to_csv(index=False).encode()).hexdigest()),0.)
    transitions=[]
    for axis,other in [('dco_scale','profit_scale'),('profit_scale','dco_scale')]:
        for fixed,group in valid.groupby(other,sort=True):
            records=list(group.sort_values(axis).itertuples())
            for left,right in zip(records[:-1],records[1:]):
                sl=cases[left.dco_scale,left.profit_scale]['tables']['settlement']
                sr=cases[right.dco_scale,right.profit_scale]['tables']['settlement']
                pl,pr=float(sl.effective_clearing_price.iloc[0]),float(sr.effective_clearing_price.iloc[0])
                wl,wr=float((sl.phi_dco*sl.awarded_mw).sum()),float((sr.phi_dco*sr.awarded_mw).sum())
                pe=(pr-pl)*wl*baseline['dt_hours'];mix=pr*(wr-wl)*baseline['dt_hours']
                cost=left.dco_bid_cost_yuan-right.dco_bid_cost_yuan
                delta=right.dco_profit_yuan-left.dco_profit_yuan
                price_delta=max(abs(getattr(right,f'area{a}_{d}_price')-getattr(left,f'area{a}_{d}_price')) for a in (1,2) for d in ('up','down'))
                transitions.append(dict(axis=axis,fixed_scale=fixed,left_scale=getattr(left,axis),right_scale=getattr(right,axis),
                    left_dco=left.dco_scale,left_profit=left.profit_scale,right_dco=right.dco_scale,right_profit=right.profit_scale,
                    system_change=right.system_cost_yuan-left.system_cost_yuan,reserve_change=right.reserve_cost_yuan-left.reserve_cost_yuan,
                    profit_change=delta,price_effect=pe,award_share_effect=mix,cost_effect=cost,
                    effective_price_left=pl,effective_price_right=pr,regional_price_change=price_delta,
                    award_change=right.virtual_award_mw-left.virtual_award_mw))
                check(f'利润分解_{axis}_{fixed}_{getattr(right,axis)}',abs(pe+mix+cost-delta))
    transitions=pd.DataFrame(transitions)
    reps=select_representatives(metrics,tol)
    extrema=[]
    for kind,value in [('minimum',valid.dco_profit_yuan.min()),('maximum',valid.dco_profit_yuan.max())]:
        extrema.append(valid[abs(valid.dco_profit_yuan-value)<=tol].assign(extremum=kind))
    extrema=pd.concat(extrema,ignore_index=True)
    targets=[]
    for axis,other in [('dco_scale','profit_scale'),('profit_scale','dco_scale')]:
        t=transitions[transitions.axis==axis]
        for metric in ['system','reserve']:
            # 平台仅指扫描末端相邻点保持不变，不外推无穷区间。
            tails=t.sort_values('right_scale').groupby('fixed_scale').tail(1)
            targets.append(dict(target=f'{axis}_{metric}成本全轴非递减',passed=bool((t[metric+'_change']>=-tol).all())))
            targets.append(dict(target=f'{axis}_{metric}成本所有切片末端平台',passed=bool((abs(tails[metric+'_change'])<=tol).all())))
    targets.extend([dict(target='DCO为1提高利润项不增加利润',passed=bool((valid.query('dco_scale == 1').dco_profit_yuan<=bm['dco_profit_yuan']+tol).all())),
        dict(target='DCO轴先升后降',passed=bool(((transitions.axis=='dco_scale')&(transitions.fixed_scale==1)&(transitions.profit_change>tol)).any()
            and ((transitions.axis=='dco_scale')&(transitions.fixed_scale==1)&(transitions.profit_change < -tol)).any()))])
    checks=pd.DataFrame(checks);targets=pd.DataFrame(targets)
    for name,table in [('acceptance',checks),('transitions',transitions),('representatives',reps),('profit_extrema',extrema),('experiment_targets',targets)]:table.to_csv(out/f'{name}.csv',index=False)
    audits=pd.concat([case['tables']['price_audit'].assign(dco_scale=a,profit_scale=b) for (a,b),case in cases.items() if case['metrics']['status']=='optimal'],ignore_index=True)
    audits.to_csv(out/'price_audit.csv',index=False)
    pd.DataFrame([
        dict(formula='38',relation='joint=a*DCO0+GO0+b*profit0',implementation='make_offer',verification='全部格点报价与固定输入检查'),
        dict(formula='39/39a/44/46',relation='服务区域价格×分配容量×时长；按中标档容量比例分摊，再按DCO/(DCO+GO)分成',implementation='settle_virtual',verification='区域支付及DCO/GO守恒'),
        dict(formula='97',relation='DCO分成收入-中标容量×DCO报价×时长',implementation='compute_price_case',verification='独立重构及相邻利润分解'),
        dict(formula='第四章',relation='与1102相同的基准、误差响应、共享备用及鲁棒网络约束',implementation='congestion_clearing',verification='九场景相角独立复核与需求双向微扰'),
    ]).to_csv(out/'formula_audit.csv',index=False)
    codepaths=['src/congestion_dco_price.py','src/congestion_clearing.py','src/ch4_congestion_integration.py','src/congestion_parameter_experiment.py']
    manifest=dict(config=config,grid_points=len(metrics),feasible_points=len(valid),baseline_offer_sha256=base_hash,
        task_seed=chapter3['parameters']['seed'],task_samples_sha256=hashlib.sha256(chapter3['samples'].tobytes()).hexdigest(),
        baseline_profit_yuan=bm['dco_profit_yuan'],s1_system_cost_yuan=s1,
        python=sys.executable,gurobi=list(__import__('gurobipy').gurobi.version()),
        all_checks_passed=bool(checks.passed.all()),code_sha256={p:hashlib.sha256((Path(root)/p).read_bytes()).hexdigest() for p in codepaths})
    (out/'run_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    if not checks.passed.all():raise AssertionError(checks.query('not passed').to_string(index=False))
    return dict(output_dir=out,config=config,metrics=metrics,cases=cases,checks=checks,transitions=transitions,
        representatives=reps,extrema=extrema,targets=targets,baseline_parameters=baseline)


def plot_price_sensitivity(result, first_figure=23, style=None):
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    from matplotlib.colors import Normalize
    cfg=dict(fonts=['Arial Unicode MS','Heiti SC','SimHei','DejaVu Sans'],dpi=160,
        formats=['png','pdf'],heat_size=(12,10),curve_size=(18,7),bar_size=(17,7),cmap='viridis')
    cfg.update(style or {})
    fonts={f.name for f in font_manager.fontManager.ttflist}
    plt.rcParams.update({'font.family':next((f for f in cfg['fonts'] if f in fonts),'sans-serif'),
        'font.size':10,'axes.unicode_minus':False})
    out=result['output_dir'];manifest=[];tol=result['config']['tolerance']
    def save(fig,name,caption):
        number=first_figure+len(manifest);fig.supxlabel(f'图{number}  {caption}',fontsize=11)
        files=[]
        for ext in cfg['formats']:
            path=out/f'figure_{number}_{name}.{ext}'
            fig.savefig(path,dpi=cfg['dpi'],bbox_inches='tight');files.append(str(path))
        plt.close(fig);manifest.append(dict(figure=number,name=name,caption=caption,files=files))
    def heat(field,title):
        table=result['metrics'].pivot(index='profit_scale',columns='dco_scale',values=field).sort_index().sort_index(axis=1)
        table.to_csv(out/f'{field}_matrix.csv')
        fig,ax=plt.subplots(figsize=cfg['heat_size'],layout='constrained')
        values=table.to_numpy();lo=np.nanmin(values);hi=np.nanmax(values)
        norm=Normalize(lo,hi if hi>lo else lo+1)
        cmap=plt.get_cmap(cfg['cmap']).copy();cmap.set_bad('#cccccc')
        im=ax.imshow(np.ma.masked_invalid(values),origin='lower',aspect='auto',cmap=cmap,norm=norm)
        for i in range(len(table)):
            for j in range(len(table.columns)):
                v=values[i,j]
                ax.text(j,i,'不可行' if not np.isfinite(v) else f'{v:,.1f}',ha='center',va='center',fontsize=7,
                    color='black' if not np.isfinite(v) or norm(v)>.5 else 'white')
        if field=='dco_profit_yuan':
            ys,xs=np.where(np.isclose(values,np.nanmax(values),atol=tol,rtol=0))
            ax.scatter(xs,ys,s=270,facecolors='none',edgecolors='red',linewidths=1.3)
        ax.set_xticks(range(len(table.columns)),[f'{x:g}' for x in table.columns])
        ax.set_yticks(range(len(table.index)),[f'{x:g}' for x in table.index])
        ax.set(xlabel='数据中心成本报价倍率 a',ylabel='联合体利润项倍率 b（λprofit = 19b）',title=title+'；离散格点排列')
        fig.colorbar(im,ax=ax,label='元');save(fig,field+'_heatmap',title)
    for field,title in [('system_cost_yuan','系统出清报价总成本'),('reserve_cost_yuan','正负备用报价成本合计'),('dco_profit_yuan','数据中心净利润')]:heat(field,title)
    # 共享备用同时服务两区域：报价不按资源所在地拆成两个独立市场。
    baseline=result['cases'][1.,1.]
    for rep in result['representatives'].itertuples():
        case=result['cases'][rep.dco_scale,rep.profit_scale];m=case['metrics'];t=case['tables']
        fig,(ax,alloc)=plt.subplots(1,2,figsize=cfg['curve_size'],layout='constrained',gridspec_kw={'width_ratios':[1.65,1.]})
        def steps(c,reference=False):
            segments=c['tables']['segments'].query("direction == 'up'").sort_values(['price','resource','segment'])
            x=0.;last=None
            for row in segments.itertuples():
                w=row.available_mw
                if w<=tol:continue
                color='#999999' if reference else COLORS[row.resource]
                if last is not None:ax.vlines(x,last,row.price,color=color,lw=.8,linestyle='--' if reference else '-')
                ax.hlines(row.price,x,x+w,color=color,lw=1 if reference else 2.7,linestyle='--' if reference else '-')
                if not reference:
                    ax.text(x+w/2,row.price+3,f'{row.resource}-{row.segment}',ha='center',fontsize=7,rotation=30)
                    if row.awarded_mw>tol:ax.hlines(row.price,x,x+min(w,row.awarded_mw),color=color,lw=9,alpha=.3)
                x+=w;last=row.price
        steps(baseline,True);steps(case)
        prices=t['prices'].query("direction == 'up'")
        for p,linestyle,color in zip(prices.itertuples(),['--',':'],['#245B83','#D66B35']):
            ax.axhline(p.price,color=color,ls=linestyle,label=f'区域{p.area}需求边际价 {p.price:.2f}')
        demand=prices.demand_mw.sum();ax.axvline(demand,color='#AA3333',ls='-.',label=f'总需求 {demand:g} MW')
        ax.plot([],[],color='#999999',ls='--',label='基准可用报价阶梯')
        ax.plot([],[],color='grey',lw=9,alpha=.3,label='实际中标段')
        ax.set(xlabel='全系统累计可用正备用容量 / MW',ylabel='元/(MW·h)',
            title=f'DCO×{rep.dco_scale:g}，利润项×{rep.profit_scale:g}；净利润 {m["dco_profit_yuan"]:.2f} 元')
        ax.margins(y=.2);ax.legend(fontsize=8,loc='upper left')
        a=t['allocations'].query("direction == 'up'").pivot(index='resource',columns='service_area',values='reserve_mw').fillna(0.)
        resources=[g for g in result['baseline_parameters']['thermal']+['V10'] if g in a.index]
        a=a.reindex(resources);x=np.arange(len(a));bottom=np.zeros(len(a))
        for area,color in [(1,'#245B83'),(2,'#D66B35')]:
            values=a[area].to_numpy();alloc.bar(x,values,bottom=bottom,label=f'服务区域{area}',color=color);bottom+=values
        alloc.set_xticks(x,resources,rotation=30);alloc.set(ylabel='实际分配正备用 / MW',title='资源向服务区域分配的中标容量')
        alloc.legend(fontsize=9)
        note=f'{rep.role}\n联合体收入 {m["consortium_revenue_yuan"]:.2f} 元；DCO收入 {m["dco_revenue_yuan"]:.2f} 元\nDCO报价成本 {m["dco_bid_cost_yuan"]:.2f} 元；V10中标 {m["virtual_award_mw"]:.2f} MW'
        if not rep.phenomenon_observed:note+='\n未观察到指定现象，本图使用替代点。'
        alloc.text(.02,.97,note,transform=alloc.transAxes,va='top',fontsize=9,bbox=dict(facecolor='white',alpha=.85,edgecolor='#dddddd'))
        alloc.set_ylim(0,max(45.,bottom.max()*1.8))
        save(fig,f'steps_dco_{rep.dco_scale:g}_profit_{rep.profit_scale:g}','共享正备用报价、中标及服务区域分配')
    heat('consortium_revenue_yuan','联合体备用结算收入')
    reps=result['representatives'];x=np.arange(len(reps))
    labels=[f'图{int(r.figure)}\nDCO×{r.dco_scale:g}\n利润项×{r.profit_scale:g}' for r in reps.itertuples()]
    for count,name,title in [(4,'income_profit','六个场景联合体收入与DCO收支'),(3,'dco_profit','六个场景DCO收入、报价成本和净利润')]:
        fig,ax=plt.subplots(figsize=cfg['bar_size'],layout='constrained')
        fields=[('consortium_revenue_yuan','联合体收入','#758494'),('dco_revenue_yuan','DCO分成收入','#3977a8'),('dco_bid_cost_yuan','DCO报价成本','#d89538'),('dco_profit_yuan','DCO净利润','#39946b')][-count:]
        width=.8/count
        for i,(field,label,color) in enumerate(fields):
            bars=ax.bar(x+(i-(count-1)/2)*width,reps[field],width,label=label,color=color)
            ax.bar_label(bars,fmt='%.1f',fontsize=7,padding=3,rotation=45)
        ax.set_xticks(x,labels);ax.set(ylabel='元',title=title);ax.legend(ncol=count);ax.margins(y=.2)
        save(fig,name,title)
    (out/'figure_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    return manifest


def write_price_report(result):
    out=result['output_dir'];tol=result['config']['tolerance'];valid=result['metrics'].query("status == 'optimal'")
    base=result['cases'][1.,1.]['metrics'];c=result['baseline_parameters']
    minimum=valid.dco_profit_yuan.min();maximum=valid.dco_profit_yuan.max()
    lines=['# 6.2.5 利润项与数据中心报价：修改记录与仿真验算','',
        '## 同步口径与公式变化','',
        '由1102成本优选本同步第二至四章理论单元、完整精度参数和阻塞出清。6.2.1&2的降低需求/误差工况不进入本实验。任务链和基准出清重新执行，其他敏感性关闭。',
        '联合报价为 a×DCO基准报价 + 固定GO报价 + b×基准利润项。报价倍率不改变任务调度或底层物理成本。收入先按资源服务区域的边际价格结算，再按实际中标容量比例分档，并按DCO/(DCO+GO)分成。净利润为分成收入减中标档位DCO报价成本（式97）。',
        '网络使用预测基准、实际误差与方向响应、区域共享采购及鲁棒网络限额；不将全量采购备用注入潮流。电能量及备用报价成本与容量结算支付分开记录。逐项对应见formula_audit.csv及baseline/formula_audit.csv。','',
        '## 扫描范围与利润改善','',
        f'DCO报价倍率：{result["config"]["dco_scales"]}；利润项倍率：{result["config"]["profit_scales"]}。共{len(result["metrics"])}格点，其中{len(valid)}个最优可行点。',
        f'图25净利润变化范围为 **{minimum:.2f}～{maximum:.2f}元**；基准净利润 **{base["dco_profit_yuan"]:.2f}元**；相对基准的最大利润改善空间 **{max(0.,maximum-base["dco_profit_yuan"]):.2f}元**。这些值限于已测离散格点，不是连续全局最优。',
        '全部并列极值见profit_extrema.csv；红圈标记扫描最大利润。','',
        '## 趋势、平台与固定工况限制','',
        '原工况正备用需求166 MW，S2五台普通备用最多150 MW，故虚拟备用至少16 MW；高报价时V10未必能退出，成本未必形成平台。未通过趋势目标不等于计算错误。',
        result['targets'].to_markdown(index=False),'']
    for axis,other in [('dco_scale','profit_scale'),('profit_scale','dco_scale')]:
        lines += [f'### 沿{axis}变化（固定{other}）','']
        records=[]
        for fixed,g in valid.groupby(other,sort=True):
            g=g.sort_values(axis);row={'固定倍率':fixed}
            for field,label in [('system_cost_yuan','系统成本'),('reserve_cost_yuan','备用成本'),('dco_profit_yuan','净利润')]:
                diff=g[field].diff().dropna();up=bool((diff>tol).any());down=bool((diff < -tol).any())
                trend='有升有降' if up and down else '非递减' if up else '非递增' if down else '保持不变'
                row[label]=f'{g.iloc[0][field]:.2f}→{g.iloc[-1][field]:.2f}；{trend}'
            t=result['transitions'];t=t[(t.axis==axis)&(t.fixed_scale==fixed)]
            tail=t.sort_values('right_scale').iloc[-1]
            row['末端系统成本平台']=bool(abs(tail.system_change)<=tol)
            records.append(row)
        lines += [pd.DataFrame(records).to_markdown(index=False),'']
    lines += ['## 六个代表场景','',result['representatives'][['figure','role','phenomenon_observed','dco_scale','profit_scale','dco_profit_yuan','virtual_award_mw','area1_up_price','area2_up_price']].to_markdown(index=False,floatfmt='.3f'),'']
    diagnostic=[]
    for rep in result['representatives'].itertuples():
        case=result['cases'][rep.dco_scale,rep.profit_scale];t=case['tables'];m=case['metrics'];o=case['offer']
        third=float(o.iloc[-1].lambda_joint)
        crossed=[g for g in c['reserve_resource_sets']['S2']['ordinary_thermal'] if third>c['reserve_prices'][g][0]+tol]
        diagnostic.append(dict(figure=rep.figure,dco_scale=rep.dco_scale,profit_scale=rep.profit_scale,
            third_joint_price=third,crossed_first_segments=','.join(crossed),
            min_network_headroom_mw=m['min_network_headroom_mw'],max_network_dual=m['max_network_dual']))
        lines += [f'### 图{rep.figure}：DCO×{rep.dco_scale:g}，利润项×{rep.profit_scale:g}','',
            f'联合体收入{m["consortium_revenue_yuan"]:.2f}元，DCO分成收入{m["dco_revenue_yuan"]:.2f}元、报价成本{m["dco_bid_cost_yuan"]:.2f}元，净利润{m["dco_profit_yuan"]:.2f}元。V10中标{m["virtual_award_mw"]:.3f} MW。',
            f'联合体第三档报价{third:.3f}元/(MW·h)，超过以下普通资源第一档：{", ".join(crossed) or "无"}。区域1/2正备用边际价分别为{m["area1_up_price"]:.3f}/{m["area2_up_price"]:.3f}元/(MW·h)。最小网络余量{m["min_network_headroom_mw"]:.4f} MW、最大网络影子价格绝对值和{m["max_network_dual"]:.4f}。',
            '报价交叉不单独证明V10成为边际资源；价格的边际含义由price_audit.csv的左右需求微扰检验。阶梯按当前基准出力裁剪可用容量，不保证与需求处的联合边际价格相交。',
            '逐档中标与DCO结算：',t['settlement'].to_markdown(index=False,floatfmt='.3f'),
            'V10服务区域容量与支付：',t['resource_settlement'].query("resource == 'V10'").to_markdown(index=False,floatfmt='.3f'),'']
        reference = (1.,1.)
        if np.isfinite(getattr(rep,'comparison_profit_scale',np.nan)):
            reference = (float(rep.comparison_dco_scale),float(rep.comparison_profit_scale))
        elif rep.dco_scale == 1 and rep.profit_scale > 1:
            previous=valid[(valid.dco_scale==1)&(valid.profit_scale<rep.profit_scale)].sort_values('profit_scale')
            if len(previous):reference=(1.,float(previous.iloc[-1].profit_scale))
        elif rep.profit_scale == 1 and rep.dco_scale > 1:
            previous=valid[(valid.profit_scale==1)&(valid.dco_scale<rep.dco_scale)].sort_values('dco_scale')
            if len(previous):reference=(float(previous.iloc[-1].dco_scale),1.)
        before=result['cases'][reference];sl=before['tables']['settlement'];sr=t['settlement']
        pl,pr=float(sl.effective_clearing_price.iloc[0]),float(sr.effective_clearing_price.iloc[0])
        wl,wr=float((sl.phi_dco*sl.awarded_mw).sum()),float((sr.phi_dco*sr.awarded_mw).sum())
        pe=(pr-pl)*wl*c['dt_hours'];mix=pr*(wr-wl)*c['dt_hours']
        ce=before['metrics']['dco_bid_cost_yuan']-m['dco_bid_cost_yuan']
        price_changed=any(abs(m[f'area{a}_up_price']-before['metrics'][f'area{a}_up_price'])>tol for a in (1,2))
        award_changed=bool(np.max(abs(sr.awarded_mw-sl.awarded_mw))>tol)
        allocation_change=float((t['allocations'].set_index(['resource','service_area','direction']).reserve_mw-
            before['tables']['allocations'].set_index(['resource','service_area','direction']).reserve_mw).abs().max())
        lines += [f'与DCO×{reference[0]:g}、利润项×{reference[1]:g}比较，净利润变化{m["dco_profit_yuan"]-before["metrics"]["dco_profit_yuan"]:+.3f}元：有效结算价格效应{pe:+.3f}元，中标与分成组合效应{mix:+.3f}元，报价成本效应{ce:+.3f}元。',
            f'区域正备用价格{"发生变化" if price_changed else "保持不变"}，V10逐档中标{"发生变化" if award_changed else "保持不变"}；全部资源服务区域分配的最大变化{allocation_change:.3f} MW。有效结算价{pl:.3f}→{pr:.3f}元/(MW·h)。利润是否稳定由上述金额与分配共同判断。','']
        if not rep.phenomenon_observed:lines += ['该指定现象未观察到，按预定替代规则选点。','']
    pd.DataFrame(diagnostic).to_csv(out/'representative_diagnostics.csv',index=False)
    lines += ['## 相邻点利润变化分解','',
        '采用有效结算价（服务区域支付/总中标量/时长），先变化价格，再变化中标及分成组合，最后变化报价成本；零中标时有效价记零。三项之和逐对复现净利润差，不把有效价当作统一市场报价。完整分解见transitions.csv。','']
    t=result['transitions'].copy();largest=t.reindex(t.profit_change.abs().sort_values(ascending=False).index).head(10)
    lines += [largest.to_markdown(index=False,floatfmt='.3f'),'','## 验收与证据','',
        f'内部计算验收{int(result["checks"].passed.sum())}/{len(result["checks"])}。所有格点四项备用需求均保存左右微扰及退化标记。独立验算见independent_verification.json；执行记录见notebook_execution.json。',
        '每格点cases/dco_倍率_profit_倍率中保留完整参数、报价、逐档中标、资源分配、服务区域结算、参与系数、九场景潮流、网络对偶及节点价格。输出图23—34的PNG/PDF与编号见figure_manifest.json。',
        '图表和文字来自同一结果对象。未发现某种机制时保留原始结果，不外推未测阈值、不强制单调。报价成本不是重新模拟的实际任务成本；模型仍为单时段有功DC网络。','']
    path=out/'修改记录与仿真验算.md';path.write_text('\n'.join(lines));return path
