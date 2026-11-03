"""第三章（25）—（38）及明确标注的恢复期扩展；Gurobi预测接收与CVaR。"""
from __future__ import annotations
import ast
import hashlib
import json
import platform
from pathlib import Path
import numpy as np
import pandas as pd
import gurobipy as gp
from gurobipy import GRB
from src.ch2_simulation import load_inputs

CENTERS = ('source', 'target')
MODES = ('immediate', 'queued')


def new_model(p, name):
    model = gp.Model(name)
    for key, value in p['solver_options'].items():
        model.setParam(key, value)
    return model


def read_generator_curve(path):
    """仅静态解析用户指定笔记本B_GO常量，绝不执行其出清代码。"""
    notebook = json.loads(Path(path).read_text())
    for cell in notebook['cells']:
        if cell['cell_type'] != 'code':
            continue
        for node in ast.walk(ast.parse(''.join(cell['source']))):
            if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'B_GO' for t in node.targets):
                return np.asarray(ast.literal_eval(node.value.args[0]), float)
    raise ValueError('指定笔记本未找到可静态读取的B_GO')


def sample_arrivals(p, forecast):
    """公式（31）：以24点总体标准差标定零均值独立误差，等概率抽样。"""
    rng = np.random.default_rng(p['seed'])
    sigma = np.std(forecast, axis=1, ddof=0) * p['sigma_std_factor']
    sampled = rng.normal(forecast, sigma[:, None], (p['sample_count'], *forecast.shape))
    retries = 0
    while np.any(sampled < 0):
        bad = sampled < 0
        retries += int(bad.sum())
        replacement = rng.normal(forecast, sigma[:, None], sampled.shape)
        sampled[bad] = replacement[bad]
    return sampled, sigma, retries


def take_edf(queue, amount):
    """队列按原始到达批次排列；较早批次优先，不访问未来实际到达。"""
    amount = np.broadcast_to(np.asarray(amount, float), queue.shape[:-1])
    before = np.cumsum(queue, axis=-1) - queue
    return np.minimum(queue, np.maximum(amount[..., None] - before, 0))


def nominal_state(p, forecast):
    forecast = np.array(forecast, copy=True)
    # 可选预测事前接收：与simulate_policy使用完全相同的历史接收量。
    forecast[1, :p['service_hour']] *= p.get('pre_service_target_admission', 1.0)
    q = np.zeros((2, p['arrival_hours']))
    for h in range(p['service_hour']):
        q[:, h] += forecast[:, h]
        q -= take_edf(q, np.asarray(p['processing_limits']) * p['dt'])
    q[:, p['service_hour']] += forecast[:, p['service_hour']]
    baseline_processing = take_edf(q, np.asarray(p['processing_limits']) * p['dt'])
    return q, baseline_processing


def migration_layers(p, planned_source, amount):
    eligible = np.array(planned_source, copy=True)
    # （9）—（15）+可交付口径：仅迁出原计划本小时处理且尚未过截止的任务。
    eligible[..., :max(0, p['service_hour'] - p['deadline'])] = 0
    moved = take_edf(eligible, np.broadcast_to(amount, eligible.shape[:-1]))
    if np.any(np.abs(moved.sum(axis=-1) - amount) > p['tolerance']):
        raise ValueError('指定迁移量不能由本小时原计划处理的未逾期任务交付')
    return moved


def solve_admission(p, forecast, moved, mode, upper=1.0):
    """预测LP最大化14—23时统一接收比例；截止约束为已授权实验假设。"""
    q, _ = nominal_state(p, forecast)
    h0, D, T = p['service_hour'], p['deadline'], p['arrival_hours']
    cap = p['processing_limits'][1] * p['dt']
    model = new_model(p, 'ch3_forecast_admission')
    rho = model.addVar(lb=0, ub=upper, name='admission_ratio')
    jobs = []
    for b in range(T):
        if b < h0:
            if q[1, b] > p['tolerance']:
                jobs.append(('local', b, q[1, b], False))
        else:
            jobs.append(('local', b, forecast[1, b], True))
        if moved[b] > p['tolerance']:
            jobs.append(('migrated', b, moved[b], False))
    variables, hour_vars = {}, {}
    for j, (kind, b, quantity, flexible) in enumerate(jobs):
        start, end = max(h0, b), b + D
        if kind == 'migrated' and mode == 'immediate':
            start = end = h0
        if end < start:
            model.dispose()
            return dict(status='nominal_deadline_infeasible', rho=None)
        for h in range(start, end + 1):
            variables[j, h] = model.addVar(lb=0, name=f'p_{kind}_{b}_{h}')
            hour_vars.setdefault(h, []).append(variables[j, h])
        # 对应（9）—（13）：队列流量消元后，批次处理总量=接收量/承诺量。
        # 实验补充：所有预测下已接收任务都在原截止时间前完成。
        model.addConstr(gp.quicksum(variables[j, h] for h in range(start, end + 1))
                        == quantity * (rho if flexible else 1), name=f'eq9_13_batch_{j}')
    for h, values in hour_vars.items():
        # 对应公式（15）：本地和迁入任务共享处理能力。
        model.addConstr(gp.quicksum(values) <= cap, name=f'eq15_capacity_{h}')
    # 实验接收策略：最大化统一接收比例，不利用实际未来随机到达。
    model.setObjective(rho, GRB.MAXIMIZE)
    model.optimize()
    if model.Status != GRB.OPTIMAL:
        result = dict(status=str(model.Status), rho=None)
    else:
        result = dict(status='optimal', rho=float(rho.X), objective=float(model.ObjVal),
                      max_constraint_violation=float(model.ConstrVio))
    model.dispose()
    return result


def simulate_policy(p, arrivals, rho, amount=0., mode='queued', details=False):
    """给定提前接收比例，逐小时揭示到达；向量化情景，不用完全预知调度。"""
    if mode not in MODES or not 0 <= rho <= 1 or amount < 0:
        raise ValueError('调度模式、接收比例或迁移量非法')
    if amount > p['bandwidth_gb_h']*p['dt']/p['task_size_gb']+p['tolerance']:
        raise ValueError('违反公式（1）带宽上限')
    if amount*p['alpha'][1]/p['dt'] > sum(x[0] for x in p['generator_curve'])+p['tolerance']:
        raise ValueError('违反公式（22）机组配套容量')
    a = np.asarray(arrivals, float)
    if a.ndim == 2:
        a = a[None]
    L, _, T = a.shape
    caps = np.asarray(p['processing_limits']) * p['dt']
    h0, D, tol = p['service_hour'], p['deadline'], p['tolerance']
    # 守恒推导的清空上界；不通过截断尾部删除任务。
    max_h = T + int(np.ceil(a.sum(axis=(1, 2)).max() / caps.min())) + D + 2
    q = np.zeros((L, 2, T))
    migrant = np.zeros((L, T))
    exposure = np.zeros((L, 2, max_h))
    summary, layers, audits = [], [], []
    previous = np.zeros((L, 2))
    previous_layers = np.zeros((L, 2, T))
    accepted_total = np.zeros((L, 2))
    processed_total = np.zeros((L, 2))
    all_moved = np.zeros((L, T))
    peak_migrant = 0.
    for h in range(max_h):
        external = a[:, :, h] if h < T else np.zeros((L, 2))
        accepted = external.copy()
        if h >= h0:
            accepted[:, 1] *= rho
        else:
            accepted[:, 1] *= p.get('pre_service_target_admission', 1.0)
        if h < T:
            q[:, :, h] += accepted
        accepted_total += accepted
        moved = np.zeros((L, T))
        source_planned = take_edf(q[:, 0], caps[0])
        if h == h0 and amount > 0:
            moved = migration_layers(p, source_planned, amount)
            q[:, 0] -= moved
            migrant += moved
            all_moved = moved.copy()
        # 对应（9）—（15），实验交付规则：14时迁出后不补处理其他源侧任务。
        ps = source_planned - moved
        q[:, 0] -= ps
        pm = np.zeros_like(migrant)
        if mode == 'immediate' and h == h0:
            pm = migrant.copy()
            if np.any(pm.sum(axis=1) > caps[1] + tol):
                raise ValueError('迁入任务超过当小时处理能力')
            pt = take_edf(q[:, 1], caps[1] - pm.sum(axis=1))
        else:
            # 实验EDF：相同截止批次内迁入任务优先，仅用于确定性平局消解。
            joint = np.stack((migrant, q[:, 1]), axis=-1).reshape(L, -1)
            selected = take_edf(joint, caps[1]).reshape(L, T, 2)
            pm, pt = selected[:, :, 0], selected[:, :, 1]
        q[:, 1] -= pt
        migrant -= pm
        q[np.abs(q) < tol] = 0
        migrant[np.abs(migrant) < tol] = 0
        processing = np.stack((ps, pt + pm), axis=1)
        remaining = q.copy()
        remaining[:, 1] += migrant
        processed_total += processing.sum(axis=2)
        batch_age = h - np.arange(T)
        for b in np.flatnonzero(batch_age >= D):
            # 恢复期扩展（31）—（33）：先逐小时累加年龄层暴露，再整体CVaR。
            exposure[:, :, batch_age[b]] += remaining[:, :, b]
        totals = remaining.sum(axis=2)
        inc = np.column_stack((-moved.sum(axis=1), moved.sum(axis=1)))
        balance = previous + accepted + inc - processing.sum(axis=2) - totals
        assert np.max(np.abs(balance)) < tol * p['audit_tolerance_multiplier']
        assert remaining.min() > -tol and (processing.sum(axis=2) <= caps + tol).all()
        peak_migrant = max(peak_migrant, float(pm.sum(axis=1).max() / p['dt']))
        if details:
            ages = batch_age[None, None, :]
            overdue = (remaining * (ages >= D)).sum(axis=2)
            newly = (remaining * (ages == D)).sum(axis=2)
            for k, center in enumerate(CENTERS):
                summary.append(pd.DataFrame(dict(sample=np.arange(L), center=center, hour=h,
                    external_arrivals=external[:, k], accepted=accepted[:, k], rejected=external[:, k]-accepted[:, k],
                    processed=processing[:, k].sum(axis=1), migrated_out=moved.sum(axis=1) if k == 0 else 0.,
                    migrated_in=moved.sum(axis=1) if k == 1 else 0., remaining=totals[:, k],
                    newly_overdue=newly[:, k], overdue_backlog=overdue[:, k],
                    migrated_processed=pm.sum(axis=1) if k == 1 else 0.,
                    migrated_remaining=migrant.sum(axis=1) if k == 1 else 0.,
                    power_mw=p['alpha'][k] * processing[:, k].sum(axis=1) / p['dt'] + p['beta'][k],
                    migration_power_mw=p['epsilon_send_recv'][k]*moved.sum(axis=1)/p['dt'],
                    total_power_mw=p['alpha'][k]*processing[:,k].sum(axis=1)/p['dt']+p['beta'][k]+p['epsilon_send_recv'][k]*moved.sum(axis=1)/p['dt'],
                    balance_residual=balance[:, k])))
                visible = (remaining[:, k] + processing[:, k] + moved + (q[:, k] if k == 0 else migrant)) > tol
                if h < T:
                    visible[:, h] = True
                e, b = np.nonzero(visible & (batch_age >= 0))
                outflow = moved[e, b] if k == 0 else np.zeros(len(e))
                inflow = moved[e, b] if k == 1 else np.zeros(len(e))
                r = remaining[e, k, b]
                proc = processing[e, k, b]
                # 对应（9）—（13）：逐层记录q=p*dt+r，反推上一小时剩余。
                queue = r + proc
                ext = accepted[e, k] * (b == h)
                prior = previous_layers[e, k, b]
                layers.append(pd.DataFrame(dict(sample=e, center=center, hour=h, arrival_batch=b, age=batch_age[b],
                    previous_remaining=prior, accepted=ext, migrated_out=outflow, migrated_in=inflow,
                    q=queue, processed=proc, remaining=r,
                    migrated_processed=pm[e, b] if k == 1 else 0.,
                    migrated_remaining=migrant[e, b] if k == 1 else 0.,
                    queue_formula=np.where(b == h, '9' if k == 0 else '10', '11' if k == 0 else '12'),
                    queue_residual=queue-prior-ext-inflow+outflow,
                    formula13_residual=r-queue+proc)))
            audits.append(dict(hour=h, max_balance_residual=float(abs(balance).max()),
                max_processing_excess=float(np.maximum(processing.sum(axis=2)-caps, 0).max()),
                min_remaining=float(remaining.min()), moved=float(moved.sum(axis=1).max()),
                max_migrant_processing=float(pm.sum(axis=1).max())))
        previous = totals
        previous_layers = remaining.copy()
        if h >= T - 1 and np.max(totals) <= tol:
            break
    else:
        raise AssertionError('推导上界内未清空，禁止截断')
    if np.max(abs(accepted_total.sum(axis=1) - processed_total.sum(axis=1))) > tol * p['audit_tolerance_multiplier']:
        raise AssertionError('总任务守恒失败')
    result = dict(exposure=exposure[:, :, :h+1], final_hour=h, rho=rho,
                  migrated=all_moved, peak_migrant_rate=peak_migrant,
                  max_total_balance=float(abs(accepted_total.sum(axis=1)-processed_total.sum(axis=1)).max()))
    if details:
        result.update(summary=pd.concat(summary, ignore_index=True), layers=pd.concat(layers, ignore_index=True),
                      audit=pd.DataFrame(audits))
    return result


def empirical_cvar(values, theta):
    """独立精确分数尾部均值，避免把CVaR当作分位数。"""
    x = np.sort(np.asarray(values), axis=0)[::-1]
    mass = (1-theta)*len(x)
    weights = np.clip(mass - np.arange(len(x)), 0, 1) / mass
    return np.tensordot(weights, x, axes=(0, 0))


def compute_cvar(p, exposure):
    """等概率公式（32），Gurobi epigraph；返回所有年龄层η、ζ、残差。"""
    H = np.asarray(exposure)
    L, n = H.shape
    active = np.flatnonzero(H.max(axis=0) > p['tolerance'])
    model = new_model(p, 'ch3_equal_probability_cvar')
    eta = model.addVars(active.tolist(), lb=0, name='eta_eq32')
    zeta = model.addVars(range(L), active.tolist(), lb=0, name='zeta_eq32')
    for d in active:
        for e in range(L):
            # 对应公式（32）：ζ_e >= H_e - η；不再额外乘π_e。
            model.addConstr(zeta[e, int(d)] >= H[e, d] - eta[int(d)], name=f'eq32_{e}_{d}')
    values = {int(d): eta[int(d)] + gp.quicksum(zeta[e, int(d)] for e in range(L)) / ((1-p['theta'])*L)
              for d in active}
    model.setObjective(gp.quicksum(values.values()), GRB.MINIMIZE)
    model.optimize()
    if model.Status != GRB.OPTIMAL:
        raise RuntimeError(f'CVaR求解状态{model.Status}')
    cv, thresholds = np.zeros(n), np.zeros(n)
    rows = []
    for d in active:
        cv[d], thresholds[d] = values[int(d)].getValue(), eta[int(d)].X
        for e in range(L):
            rows.append(dict(sample=e, age=d, H=H[e,d], eta=thresholds[d], zeta=zeta[e,int(d)].X,
                             epigraph_slack=zeta[e,int(d)].X-H[e,d]+thresholds[d]))
    error = float(np.max(abs(cv - empirical_cvar(H, p['theta']))))
    if error > p['tolerance'] * p['audit_tolerance_multiplier']:
        raise AssertionError(f'CVaR独立尾部均值不一致{error}')
    model.dispose()
    return dict(values=cv, auxiliary=pd.DataFrame(rows), independent_error=error)


def generator_cost(p, capacity):
    # 对应（22）、（27）、（37）：增量档位依次采购，报价不是累计平均价格。
    remaining, total = capacity, 0.
    for width, price in p['generator_curve']:
        take = min(max(remaining, 0), width)
        total += take * price * p['dt']
        remaining -= take
    if remaining > p['tolerance']:
        raise ValueError('超过机组配套备用上限')
    return total


def evaluate_cost(p, forecast, amount, mode, rho, baseline_rho, exposure, baseline_exposure, gurobi=True):
    n = max(exposure.shape[-1], baseline_exposure.shape[-1])
    H = np.pad(exposure.sum(axis=1), ((0,0),(0,n-exposure.shape[-1])))
    Hb = np.pad(baseline_exposure.sum(axis=1), ((0,0),(0,n-baseline_exposure.shape[-1])))
    c = compute_cvar(p, H) if gurobi else dict(values=empirical_cvar(H, p['theta']))
    b = compute_cvar(p, Hb) if gurobi else dict(values=empirical_cvar(Hb, p['theta']))
    d = np.arange(n)
    kappa = np.where(d >= p['deadline'], p['risk_base']*(1+p['risk_age_growth']*(d-p['deadline'])), 0)
    # 恢复期扩展（33）：先合并中心CVaR，再逐年龄取正增量。
    increment = np.maximum(c['values']-b['values'], 0)
    risk = float(kappa @ increment)
    # 恢复期扩展（29）（30）：14—23时预测新增拒绝量，源侧机会成本=0。
    rejected = max(0., baseline_rho-rho) * forecast[1, p['service_hour']:].sum()
    opp = p['opportunity_profit_per_task'] * rejected
    # 对应（3）（4）（28）：仅迁移附加能耗，正常任务计算能耗不重复收费。
    migration_cost = np.asarray(p['electricity_prices']) * np.asarray(p['epsilon_send_recv']) * amount
    release = p['alpha'][0] * amount / p['dt']  # 对应（18）（19）（25）。
    go = generator_cost(p, p['alpha'][1]*amount/p['dt'])
    row = dict(mode=mode, migration_tasks=amount, migration_gb=amount*p['task_size_gb'], reserve_mw=release,
        admission_ratio=rho, baseline_admission_ratio=baseline_rho, additional_rejected=rejected,
        opportunity_source=0., opportunity_target=opp, opportunity_cost=opp,
        migration_source=migration_cost[0], migration_target=migration_cost[1], migration_cost=migration_cost.sum(),
        risk_cost=risk, dco_cost=opp+risk+migration_cost.sum(), generator_cost=go,
        total_cost=opp+risk+migration_cost.sum()+go)
    risk_rows = pd.DataFrame(dict(age=d, kappa=kappa, baseline_cvar=b['values'], migrated_cvar=c['values'],
                                 positive_increment=increment, risk_cost=kappa*increment))
    diagnostics = []
    for k, center in enumerate(CENTERS):
        ec = np.pad(exposure[:,k], ((0,0),(0,n-exposure.shape[-1])))
        eb = np.pad(baseline_exposure[:,k], ((0,0),(0,n-baseline_exposure.shape[-1])))
        diff = empirical_cvar(ec,p['theta'])-empirical_cvar(eb,p['theta'])
        diagnostics.append(dict(center=center, standalone_signed_risk_change=float(kappa@diff)))
    return row, risk_rows, diagnostics, c, b


def build_offers(p, costs):
    rows=[]
    for mode in MODES:
        f=costs[(costs['mode']==mode) & costs.migration_gb.isin(p['offer_migration_gb'])].sort_values('migration_gb')
        for left,right in zip(f.iloc[:-1].to_dict('records'),f.iloc[1:].to_dict('records')):
            width=right['reserve_mw']-left['reserve_mw']
            # 公式（34）（35）：相邻总成本差 / 增量容量 / 服务时长。
            dco=(right['dco_cost']-left['dco_cost'])/(width*p['dt'])
            go=(right['generator_cost']-left['generator_cost'])/(width*p['dt'])
            rows.append(dict(mode=mode, lower_gb=left['migration_gb'], upper_gb=right['migration_gb'],
                lower_mw=left['reserve_mw'], upper_mw=right['reserve_mw'], increment_mw=width,
                lambda_dco=dco, lambda_go=go, lambda_profit=p['lambda_profit'],
                lambda_joint=dco+go+p['lambda_profit']))  # 公式（38）。
    return pd.DataFrame(rows)


def load_parameters(user, chapter2, root):
    p = {**chapter2, **user}
    # 实际运算值来自首代码块；候选扫描不覆盖用户设置。
    p['processing_limits'] = [chapter2['processing_limits'][0], user['target_processing_limit']]
    p['generator_curve_original'] = read_generator_curve(Path(root)/p['generator_notebook']).tolist()
    override = user.get('generator_curve_override')
    curve = np.asarray(p['generator_curve_original'] if override is None else override, float)
    if (curve.ndim != 2 or curve.shape[1] != 2 or not np.isfinite(curve).all()
            or np.any(curve[:, 0] <= 0) or np.any(curve[:, 1] < 0) or np.any(np.diff(curve[:, 1]) < 0)):
        raise ValueError('GO曲线须为正增量容量和非负、非递减价格的二列表')
    p['generator_curve'] = curve.tolist()
    if p['risk_base'] <= 0 or p['opportunity_profit_per_task'] < 0 or p['lambda_profit'] < 0:
        raise ValueError('风险基值须为正，机会利润和固定利润加价须非负')
    forecast, _, _ = load_inputs(chapter2, root)
    return p, forecast


def calibration(p, forecast, samples):
    """只作候选诊断，返回首个通过组合供参考，不覆盖实际参数。"""
    records, raw_results, selected = [], {}, None
    for cap in p['target_capacity_candidates']:
        pc = {**p, 'processing_limits':[p['processing_limits'][0], cap]}
        _, planned = nominal_state(pc, forecast)
        baseline = solve_admission(pc, forecast, np.zeros(p['arrival_hours']), 'queued')
        if baseline['rho'] is None:
            records.append(dict(target_capacity=cap, risk_base=np.nan, passed=False,
                                reason='已有承诺任务无法在预测截止时间前完成，不能靠拒绝未来任务补救'))
            continue
        base_run = simulate_policy(pc, samples, baseline['rho'])
        rows, statuses = [], []
        feasible = True
        for mode in MODES:
            for size in p['migration_scan_gb']:
                amount = size / p['task_size_gb']
                if amount > min(p['bandwidth_gb_h']*p['dt']/p['task_size_gb'],
                                sum(x[0] for x in p['generator_curve'])*p['dt']/p['alpha'][1])+p['tolerance']:
                    feasible = False
                    break
                try:
                    moved = migration_layers(pc, planned[0], amount)
                except ValueError:
                    feasible = False
                    break
                adm = solve_admission(pc, forecast, moved, mode, baseline['rho'])
                if adm['rho'] is None:
                    feasible = False
                    break
                r = simulate_policy(pc, samples, adm['rho'], amount, mode)
                nominal = simulate_policy(pc, forecast, adm['rho'], amount, mode)
                if nominal['exposure'].sum() > p['tolerance']*p['audit_tolerance_multiplier']:
                    raise AssertionError('预测LP与EDF截止可行性不一致')
                row, *_ = evaluate_cost(pc, forecast, amount, mode, adm['rho'], baseline['rho'],
                                        r['exposure'], base_run['exposure'], gurobi=False)
                rows.append(row)
                statuses.append(dict(mode=mode,migration_gb=size,**adm))
            if not feasible:
                break
        if not feasible:
            records.append(dict(target_capacity=cap,risk_base=np.nan,passed=False,reason='扫描点不可交付或预测截止不可行'))
            continue
        raw = pd.DataFrame(rows)
        raw_results[cap] = dict(costs=raw, admissions=pd.DataFrame(statuses), baseline_rho=baseline['rho'])
        for risk in p['risk_base_candidates']:
            f = raw.copy()
            f['risk_cost'] *= risk/p['risk_base']
            f['dco_cost'] = f.opportunity_cost + f.migration_cost + f.risk_cost
            offers = build_offers(pc, f)
            flags, reasons = [], []
            for mode in MODES:
                z, v = f[f['mode']==mode], offers[offers['mode']==mode]
                dif = np.diff(v.lambda_dco)
                good = ((np.diff(z.opportunity_cost)>=-p['trend_tolerance']).all() and z.opportunity_cost.max()>p['tolerance']
                        and (np.diff(z.risk_cost)>=-p['trend_tolerance']).all() and z.risk_cost.max()>p['tolerance']
                        and (dif>=-p['trend_tolerance']).all()
                        and (dif>p['quote_increase_tolerance']).sum()>=p['minimum_quote_increases']
                        and v.lambda_dco.iloc[-1] >= v.lambda_dco.iloc[0]*(1+p['minimum_quote_relative_rise'])-p['trend_tolerance']
                        and v.lambda_joint.between(*p['joint_quote_bounds']).all())
                flags.append(bool(good))
                reasons.append(f'{mode}:机会成本最大{z.opportunity_cost.max():.3f},风险最大{z.risk_cost.max():.3f},报价升幅{v.lambda_dco.max()-v.lambda_dco.min():.3f}')
            passed=all(flags)
            records.append(dict(target_capacity=cap,risk_base=risk,passed=passed,reason='; '.join(reasons)))
            if passed and selected is None:
                selected=(cap,risk)
    if selected is None:
        return None,pd.DataFrame(records),raw_results
    return selected,pd.DataFrame(records),raw_results


def compute_offer_curve(parameters, forecast, scenarios, mode):
    """可复用独立接口：参数→成本/量价曲线；不写文件、不画图、不自动改参数。"""
    p = parameters
    _, planned = nominal_state(p, forecast)
    ba = solve_admission(p, forecast, np.zeros(p['arrival_hours']), 'queued')
    if ba['rho'] is None:
        raise ValueError('基线预测接收模型不可行')
    baseline = simulate_policy(p, scenarios, ba['rho'])
    costs, runs, nominal_runs, risks, diagnostics, auxiliary, exposures, admissions = [], {}, {}, [], [], [], [], []
    for size in p['migration_scan_gb']:
        amount=size/p['task_size_gb']
        moved=migration_layers(p,planned[0],amount)
        adm=solve_admission(p,forecast,moved,mode,ba['rho'])
        if adm['rho'] is None:
            raise ValueError(f'{mode}/{size}预测接收模型不可行')
        run=simulate_policy(p,scenarios,adm['rho'],amount,mode,details=True)
        nominal=simulate_policy(p,forecast,adm['rho'],amount,mode,details=True)
        row,risk,diag,c,b=evaluate_cost(p,forecast,amount,mode,adm['rho'],ba['rho'],run['exposure'],baseline['exposure'])
        row['final_hour']=run['final_hour']
        row['max_total_balance']=run['max_total_balance']
        row['cvar_independent_error']=max(c['independent_error'],b['independent_error'])
        row['peak_generator_diagnostic_mw']=run['peak_migrant_rate']*p['alpha'][1]
        costs.append(row)
        runs[size], nominal_runs[size]=run, nominal
        risks.append(risk.assign(mode=mode,migration_gb=size))
        diagnostics.extend({**d,'mode':mode,'migration_gb':size} for d in diag)
        auxiliary.extend([c['auxiliary'].assign(mode=mode,migration_gb=size,case='migration'),
                          b['auxiliary'].assign(mode=mode,migration_gb=size,case='baseline')])
        for case,exp in [('migration',run['exposure']),('baseline',baseline['exposure'])]:
            e,k,d=np.nonzero(exp>p['tolerance'])
            exposures.append(pd.DataFrame(dict(mode=mode,migration_gb=size,case=case,sample=e,
                center=np.asarray(CENTERS)[k],age=d,exposure=exp[e,k,d])))
        admissions.append(dict(mode=mode,migration_gb=size,baseline_rho=ba['rho'],**adm))
    return dict(costs=pd.DataFrame(costs),runs=runs,nominal_runs=nominal_runs,risk=pd.concat(risks,ignore_index=True),
                diagnostics=pd.DataFrame(diagnostics),auxiliary=pd.concat(auxiliary,ignore_index=True),
                exposures=pd.concat(exposures,ignore_index=True),admissions=pd.DataFrame(admissions))


def save_parameter_sources(p, root, out):
    """公开原始值与工程标定严格分开；保留页面快照和可复用简洁来源语句。"""
    import requests
    source_dir=out/'sources'
    source_dir.mkdir(exist_ok=True)
    sources=[
        ('aliyun_fc','阿里云函数计算按量付费','https://help.aliyun.com/zh/functioncompute/pay-as-you-go-billing-methods',
         'GPU算力收入依据阿里云函数计算公开标准价0.00011元/CU和ampere.1活跃资源1.8 CU/(GB显存·秒)标定，未使用活动折扣。'),
        ('nvidia_a10','NVIDIA A10 GPU','https://www.nvidia.com/en-us/data-center/products/a10-gpu/',
         '参考计算单元采用NVIDIA A10的24 GB显存和150 W板卡功耗；不将板卡功耗等同于整机功耗。'),
        ('volc_sla','火山引擎高性能计算GPU服务等级协议','https://docs.volcengine.com/docs/ecs/high-performance-compute-gpu-service-level-agreement?lang=zh',
         '递增逾期罚款参考GPU云服务随服务降级提高赔偿强度的SLA设计思路；本文逐小时κ数值为工程假设，并非该协议原始费率。')]
    rows=[]
    for ident,title,url,sentence in sources:
        path=source_dir/f'{ident}.html'
        if not path.exists():
            response=requests.get(url,timeout=p['source_request_timeout_seconds'])
            response.raise_for_status()
            path.write_text(response.text,encoding='utf-8')
        rows.append(dict(source_id=ident,title=title,url=url,access_date=p['source_access_date'],
                         sentence=sentence,snapshot_file=str(path.relative_to(root)),
                         snapshot_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                         snapshot_note='原始HTML快照；动态站点可能只有页面壳，关键事实另存verified_source_facts.csv'))
    pd.DataFrame(rows).to_csv(out/'source_catalog.csv',index=False)
    facts=pd.DataFrame([
        dict(source_id='aliyun_fc',parameter='standard_price_yuan_CU',value=p['economic_reference']['yuan_per_cu'],unit='元/CU',kind='公开标准价格'),
        dict(source_id='aliyun_fc',parameter='ampere_active_CU',value=p['economic_reference']['cu_per_gb_second'],unit='CU/(GB显存·秒)',kind='公开计费系数'),
        dict(source_id='nvidia_a10',parameter='memory',value=p['economic_reference']['memory_gb'],unit='GB显存',kind='厂商规格'),
        dict(source_id='nvidia_a10',parameter='board_power',value=p['economic_reference']['board_w'],unit='W',kind='厂商规格'),
        dict(source_id='volc_sla',parameter='compensation_multipliers',value='2 / 5 / 10',unit='超出可用性标准的不可用时长倍数',kind='官方检索可核实；仅支撑递增结构，不等价于任务逾期费率')])
    facts.to_csv(out/'verified_source_facts.csv',index=False)
    ref=p['economic_reference']
    hourly=ref['yuan_per_cu']*ref['cu_per_gb_second']*ref['memory_gb']*p['seconds_per_hour']
    power=(ref['board_w']+ref['ancillary_w'])*ref['pue']/1e6
    economics=pd.DataFrame([
        dict(parameter='ancillary_w',value=ref['ancillary_w'],unit='W',kind='工程假设'),
        dict(parameter='PUE',value=ref['pue'],unit='无量纲',kind='工程假设'),
        dict(parameter='profit_margin',value=ref['profit_margin'],unit='比例',kind='工程假设，非实测毛利率'),
        dict(parameter='gpu_hour_revenue',value=hourly,unit='元/GPU小时',kind='仅GPU资源费用参考，不含CPU等附加资源收入'),
        dict(parameter='facility_power',value=power,unit='MW',kind='板卡+附属设备，再乘PUE'),
        dict(parameter='profit_per_mwh',value=hourly/power*ref['profit_margin'],unit='元/MWh',kind='收入×假设利润率/计算能耗'),
        dict(parameter='unrounded_profit_per_equivalent_task',value=hourly/power*ref['profit_margin']*p['alpha'][1],unit='元/等效任务',kind='结合α的聚合等效标定'),
        dict(parameter='adopted_profit_per_task',value=p['opportunity_profit_per_task'],unit='元/等效任务',kind='低报价经济情景参数，不是公开参考值取整或实测任务利润'),
        dict(parameter='risk_base',value=p['risk_base'],unit='元/(等效任务·逾期小时)',kind='实验标定，非实际合同'),
        dict(parameter='migration_epsilon_each',value=p['epsilon_send_recv'][0],unit='MWh/等效任务',kind='沿用第二章工程假设；不声称是实测GB传输能耗')])
    economics.to_csv(out/'economic_calibration.csv',index=False)
    return rows,economics


def run_experiments(user_parameters, chapter2_parameters, root):
    root=Path(root)
    p,forecast=load_parameters(user_parameters,chapter2_parameters,root)
    out=root/p['output_dir'];out.mkdir(parents=True,exist_ok=True)
    samples,sigma,retries=sample_arrivals(p,forecast)
    selected,calibration_table,raw=calibration(p,forecast,samples)
    calibration_table.to_csv(out/'calibration_candidates.csv',index=False)
    for cap,result in raw.items():
        result['costs'].assign(target_capacity=cap).to_csv(out/f'calibration_capacity_{cap:g}_costs.csv',index=False)
    # 没有候选达到展示目标也继续计算显式配置工况，保留失败诊断。
    modes={mode:compute_offer_curve(p,forecast,samples,mode) for mode in MODES}
    costs=pd.concat([x['costs'] for x in modes.values()],ignore_index=True)
    offers=build_offers(p,costs)
    reference_cost=float(np.median(offers.lambda_dco+offers.lambda_go))
    profit_reference=dict(configured=p['lambda_profit'],reference_cost_median=reference_cost,
        actual_fraction=p['lambda_profit']/reference_cost if reference_cost else None,
        reference_fraction=p['profit_reference_fraction'],
        reference_value=float(np.rint(p['profit_reference_fraction']*reference_cost)))
    admissions=pd.concat([x['admissions'] for x in modes.values()],ignore_index=True)
    all_risk=pd.concat([x['risk'] for x in modes.values()],ignore_index=True)
    diagnostics=pd.concat([x['diagnostics'] for x in modes.values()],ignore_index=True)
    aux=pd.concat([x['auxiliary'] for x in modes.values()],ignore_index=True)
    exposures=pd.concat([x['exposures'] for x in modes.values()],ignore_index=True)
    frames={key:[] for key in ('hourly','age_layers','nominal_hourly','formula_residuals')}
    for mode,result in modes.items():
        for size,run in result['runs'].items():
            for key,field in [('hourly','summary'),('age_layers','layers'),('formula_residuals','audit')]:
                frames[key].append(run[field].assign(mode=mode,migration_gb=size))
            frames['nominal_hourly'].append(result['nominal_runs'][size]['summary'].assign(mode=mode,migration_gb=size))
    frames={k:pd.concat(v,ignore_index=True) for k,v in frames.items()}
    for name,frame in dict(cost_scan=costs,offer_curve=offers,admission=admissions,risk_by_age=all_risk,
                            center_risk_diagnostics=diagnostics,cvar_auxiliary=aux,recovery_exposure=exposures,**frames).items():
        frame.to_csv(out/f'{name}.csv',index=False)
    # 输入/情景记录：sample=-1为名义预测，e=0..L-1为等概率随机样本。
    e,k,h=np.indices(samples.shape)
    sample_table=pd.DataFrame(dict(sample=e.ravel(),center=np.asarray(CENTERS)[k.ravel()],hour=h.ravel(),
        forecast=forecast[k,h].ravel(),arrival=samples.ravel(),sigma=sigma[k.ravel()],probability=1/p['sample_count']))
    sample_table.to_csv(out/'arrival_samples.csv',index=False)
    np.savez_compressed(out/'arrival_samples.npz',forecast=forecast,samples=samples,sigma=sigma)
    # 补充压力对比：保持经济系数和预测不变，只改变目标可用能力。
    sensitivity=[];sensitivity_runs={}
    if p['comparison_target_capacity'] in raw:
        pc={**p,'processing_limits':[p['processing_limits'][0],p['comparison_target_capacity']]}
        rr=raw[p['comparison_target_capacity']]
        for mode in MODES:
            for record in rr['costs'].query('mode == @mode').to_dict('records'):
                record['risk_cost']*=p['risk_base']/user_parameters['risk_base']
                record['dco_cost']=record['opportunity_cost']+record['migration_cost']+record['risk_cost']
                sensitivity.append(record)
            s=max(p['migration_scan_gb'])
            row=rr['costs'].query('mode == @mode and migration_gb == @s').iloc[0]
            sensitivity_runs[mode]=simulate_policy(pc,samples,row.admission_ratio,s/p['task_size_gb'],mode,details=True)
        sensitivity=pd.DataFrame(sensitivity)
        sensitivity_offers=build_offers(pc,sensitivity)
        sensitivity.to_csv(out/'comparison_pressure_costs.csv',index=False)
        sensitivity_offers.to_csv(out/'comparison_pressure_offers.csv',index=False)
        pd.concat([r['summary'].assign(mode=m) for m,r in sensitivity_runs.items()],ignore_index=True).to_csv(out/'comparison_pressure_hourly.csv',index=False)
    else:
        raise ValueError('补充对比压力工况不可行')
    sources,economics=save_parameter_sources(p,root,out)
    pd.DataFrame(p['generator_curve'],columns=['increment_mw','price_yuan_mw_h']).to_csv(out/'generator_curve.csv',index=False)
    curve_rows=[]
    for case,curve in [('1028_original',p['generator_curve_original']),('ch3_applied',p['generator_curve'])]:
        for k,(width,price) in enumerate(curve):
            curve_rows.append(dict(case=case,segment=k+1,increment_mw=width,price_yuan_mw_h=price,
                source='1028笔记本B_GO' if case=='1028_original' else
                       '用户指定算例覆盖' if p.get('generator_curve_override') is not None else '1028笔记本B_GO'))
    pd.DataFrame(curve_rows).to_csv(out/'generator_curve_comparison.csv',index=False)
    pd.DataFrame([profit_reference]).to_csv(out/'profit_reference.csv',index=False)
    # 机组诊断是迁入批次实际处理需求，不声称统一14时计费覆盖真实跨时段采购成本。
    frames['hourly'].query("center == 'target'").groupby(['mode','migration_gb','hour']).migrated_processed.agg(['mean','max']).reset_index().rename(
        columns={'mean':'mean_migrated_tasks','max':'max_migrated_tasks'}).to_csv(out/'generator_execution_diagnostic.csv',index=False)
    result=dict(parameters=p,forecast=forecast,samples=samples,sigma=sigma,resampled_negative_count=retries,
        costs=costs,offers=offers,admissions=admissions,risk=all_risk,diagnostics=diagnostics,modes=modes,
        calibration=calibration_table,output_dir=out,frames=frames,sources=sources,economics=economics,
        sensitivity=sensitivity,sensitivity_offers=sensitivity_offers,sensitivity_runs=sensitivity_runs,
        profit_reference=profit_reference,calibration_recommendation=selected)
    result['checks']=validate_results(result)
    result['checks'].to_csv(out/'acceptance.csv',index=False)
    result['checks'].query("category == 'experiment'").to_csv(out/'experiment_targets.csv',index=False)
    (out/'parameters.json').write_text(json.dumps(p,ensure_ascii=False,indent=2)+'\n')
    manifest=dict(python=__import__('sys').executable,python_version=platform.python_version(),gurobi=list(gp.gurobi.version()),
        seed=p['seed'],sample_count=p['sample_count'],negative_resamples=retries,
        applied_capacity=p['processing_limits'][1],applied_risk_base=p['risk_base'],
        calibration_recommendation=selected,profit_reference=profit_reference,
        all_passed=bool(result['checks'].passed.all()),
        calculation_passed=bool(result['checks'].query("category == 'calculation'").passed.all()),
        experiment_targets_passed=bool(result['checks'].query("category == 'experiment'").passed.all()),
        input_hashes={str(path):hashlib.sha256((root/path).read_bytes()).hexdigest() for path in
                      [*p['input_files'].values(),p['generator_notebook'],'src/ch3_simulation.py']})
    (out/'run_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    failed=result['checks'].query("category == 'calculation' and not passed")
    if not failed.empty:
        raise AssertionError(failed.to_string(index=False))
    return result


def validate_results(result):
    p=result['parameters'];checks=[]
    tol=p['trend_tolerance']
    def check(name,passed,detail,category='calculation'):
        checks.append(dict(check=name,passed=bool(passed),detail=str(detail),category=category))
    def target(name,passed,detail):
        check(name,passed,detail,category='experiment')
    check('等概率正态非负采样',np.isfinite(result['samples']).all() and result['samples'].min()>=0,result['samples'].shape)
    repeated,_,_=sample_arrivals(p,result['forecast'])
    check('固定种子可重现',np.array_equal(repeated,result['samples']),p['seed'])
    check('标准差口径',np.allclose(result['sigma'],result['forecast'].std(axis=1)*p['sigma_std_factor']),result['sigma'])
    for mode,r in result['modes'].items():
        z=r['costs'];o=result['offers'].query('mode == @mode')
        for metric in ('opportunity_cost','risk_cost','migration_cost'):
            target(f'{mode}_{metric}_非递减',(np.diff(z[metric])>=-tol).all(),np.diff(z[metric]).min())
        target(f'{mode}_机会风险可观察',z.opportunity_cost.max()>tol and z.risk_cost.max()>tol,z[['opportunity_cost','risk_cost']].max().to_dict())
        for metric in ('lambda_dco','lambda_joint'):
            target(f'{mode}_{metric}_非递减',(np.diff(o[metric])>=-tol).all(),o[metric].tolist())
        relative=o.lambda_dco.iloc[-1]/o.lambda_dco.iloc[0]-1 if o.lambda_dco.iloc[0]>0 else np.inf
        target(f'{mode}_DCO明显上升',(np.diff(o.lambda_dco)>p['quote_increase_tolerance']).sum()>=p['minimum_quote_increases']
              and relative>=p['minimum_quote_relative_rise']-tol,
              dict(relative_rise=relative,jumps=np.diff(o.lambda_dco).tolist()))
        target(f'{mode}_联合体180至230区间',o.lambda_joint.between(*p['joint_quote_bounds']).all(),
               [float(o.lambda_joint.min()),float(o.lambda_joint.max())])
        check(f'{mode}_零迁移增量为零',np.abs(z.iloc[0][['opportunity_cost','risk_cost','migration_cost','generator_cost']].astype(float)).max()<tol,'相同基线')
        check(f'{mode}_CVaR尾部均值复核',z.cvar_independent_error.max()<tol,z.cvar_independent_error.max())
        expected_go=[(generator_cost(p,row.upper_mw*p['alpha'][1]/p['alpha'][0])-
                      generator_cost(p,row.lower_mw*p['alpha'][1]/p['alpha'][0]))/(row.increment_mw*p['dt'])
                     for row in o.itertuples()]
        check(f'{mode}_采用GO曲线',np.allclose(o.lambda_go,expected_go),o.lambda_go.tolist())
        check(f'{mode}_式38',np.allclose(o.lambda_joint,o.lambda_dco+o.lambda_go+p['lambda_profit']),'逐档相加')
        check(f'{mode}_式35成本回算',abs((o.lambda_dco*o.increment_mw*p['dt']).sum()-z.iloc[-1].dco_cost)<tol,'相邻增量累计恢复总DCO成本')
        check(f'{mode}_逐小时机组容量诊断',z.peak_generator_diagnostic_mw.max()<=sum(x[0] for x in p['generator_curve'])+tol,z.peak_generator_diagnostic_mw.max())
        check(f'{mode}_预测接收比例不增加',(z.admission_ratio<=z.baseline_admission_ratio+tol).all(),z.admission_ratio.tolist())
        for size,run in r['runs'].items():
            s=run['summary'];l=run['layers'];n=r['nominal_runs'][size]
            check(f'{mode}_{size:g}_任务守恒',run['max_total_balance']<tol,run['max_total_balance'])
            check(f'{mode}_{size:g}_公式9至13',l[['queue_residual','formula13_residual']].abs().max().max()<tol,l[['queue_residual','formula13_residual']].abs().max().to_dict())
            check(f'{mode}_{size:g}_处理带宽迁移守恒',
                  s.migrated_out.max()<=p['bandwidth_gb_h']*p['dt']/p['task_size_gb']+tol
                  and abs(s.migrated_out.sum()-s.migrated_in.sum())<tol,'处理上限已逐小时断言')
            check(f'{mode}_{size:g}_清空且不丢逾期任务',s[s.hour==run['final_hour']].remaining.max()<tol,run['final_hour'])
            check(f'{mode}_{size:g}_预测截止保障',n['exposure'].sum()<tol,n['exposure'].sum())
        zero=r['runs'][0.]['summary'].loc[lambda df: (df.center=='source') & (df.hour==p['service_hour'])]
        delivered=r['runs'][max(p['migration_scan_gb'])]['summary'].loc[lambda df: (df.center=='source') & (df.hour==p['service_hour'])]
        expected=max(p['migration_scan_gb'])/p['task_size_gb']/p['dt']
        check(f'{mode}_源侧实际卸载',np.allclose(zero.power_mw.to_numpy()-delivered.power_mw.to_numpy(),expected*p['alpha'][0]),expected)
        check(f'{mode}_源侧含迁移能耗净卸载',np.allclose(zero.total_power_mw.to_numpy()-delivered.total_power_mw.to_numpy(),expected*(p['alpha'][0]-p['epsilon_send_recv'][0])),expected*(p['alpha'][0]-p['epsilon_send_recv'][0]))
        check(f'{mode}_完整覆盖到达日',z.final_hour.min()>=p['arrival_hours']-1,'最后小时'+str(z.final_hour.max()))
    main=result['costs'].pivot(index='migration_gb',columns='mode',values='risk_cost')
    target('主实验两方式风险如实相同',np.allclose(main.immediate,main.queued),'当前140任务/h工况；一般工况不强制两模式相同')
    stress=result['sensitivity'].pivot(index='migration_gb',columns='mode',values='risk_cost')
    target('补充压力工况排队降低风险',stress.immediate.iloc[-1]>stress.queued.iloc[-1]+tol,stress.iloc[-1].to_dict())
    for mode in MODES:
        o=result['sensitivity_offers'].query('mode == @mode')
        target(f'补充_{mode}_联合体180至230区间',o.lambda_joint.between(*p['joint_quote_bounds']).all(),
               [float(o.lambda_joint.min()),float(o.lambda_joint.max())])
        target(f'补充_{mode}_DCO与联合体非递减',
               (np.diff(o.lambda_dco)>=-tol).all() and (np.diff(o.lambda_joint)>=-tol).all(),
               o[['lambda_dco','lambda_joint']].to_dict('list'))
        rr=result['sensitivity_runs'][mode]['summary'];target_frame=rr.query("center == 'target'")
        later=target_frame[(target_frame.hour>p['service_hour'])].migrated_processed.sum()
        if mode=='immediate':
            check(f'补充_{mode}_处理时间口径',abs(later)<tol,later)
        else:
            target(f'补充_{mode}_实际发生等待',later>tol,later)
    # 边界试验：这些检查针对真实调度/约束，不镜像公式赋值。
    forecast=result['forecast'];_,plan=nominal_state(p,forecast)
    try:
        simulate_policy({**p,'bandwidth_gb_h':0.},forecast,1.,1.,'queued')
        zero_bandwidth=False
    except ValueError:
        zero_bandwidth=True
    check('零带宽拒绝正迁移',zero_bandwidth,'式1约束边界')
    try:
        generator_cost({**p,'generator_curve':[[0.,160.]]},1.)
        zero_gen=False
    except ValueError:
        zero_gen=True
    check('零机组拒绝正迁移',zero_gen,'generator_cost不可行分支')
    ample={**p,'processing_limits':[p['processing_limits'][0],p['boundary_ample_capacity']]}
    sa=solve_admission(ample,forecast,migration_layers(ample,plan[0],p['boundary_migration_tasks']),'immediate')
    check('充足算力全部接收',sa['status']=='optimal' and abs(sa['rho']-1)<tol,sa)
    zero_noise=simulate_policy(p,forecast,result['admissions'].iloc[0].rho,details=True)
    check('无随机误差预测无逾期',zero_noise['exposure'].sum()<tol,zero_noise['exposure'].sum())
    tail_p={**p,'processing_limits':[p['processing_limits'][0],p['boundary_tail_capacity']]}
    tail=simulate_policy(tail_p,forecast,1.,details=True)
    tail_summary=tail['summary']
    check('跨日逾期继续处理并清空',tail['final_hour']>=p['arrival_hours'] and tail_summary[tail_summary.hour>=p['arrival_hours']].overdue_backlog.max()>tol
          and tail_summary[tail_summary.hour==tail['final_hour']].remaining.max()<tol,tail['final_hour'])
    future=result['samples'][:1].copy()
    altered=future.copy();altered[:,:,p['nonanticipation_test_hour']:]*=p['nonanticipation_test_future_factor']
    fixed_rho=float(result['admissions'].iloc[0].rho)
    before=simulate_policy(p,future,fixed_rho,details=True)['summary']
    after=simulate_policy(p,altered,fixed_rho,details=True)['summary']
    cols=['accepted','processed','remaining','overdue_backlog']
    check('未来扰动不改变此前调度',np.allclose(before[before.hour<p['nonanticipation_test_hour']][cols],
          after[after.hour<p['nonanticipation_test_hour']][cols]),'固定接收比例后，只揭示当前到达')
    check('源侧机会成本为零',result['costs'].opportunity_source.abs().max()<tol,'公式30只含目标侧')
    check('利润项严格使用配置常数',np.allclose(result['offers'].lambda_profit,p['lambda_profit']),p['lambda_profit'])
    shifted=build_offers({**p,'lambda_profit':p['lambda_profit']+p['profit_shift_test_delta']},result['costs'])
    unchanged=['lambda_dco','lambda_go','increment_mw','lower_mw','upper_mw']
    check('修改利润仅平移联合报价',
          np.allclose(shifted[unchanged],result['offers'][unchanged]) and
          np.allclose(shifted.lambda_joint-result['offers'].lambda_joint,p['profit_shift_test_delta']),
          '以同一调度成本重建报价，源侧容量与DCO/GO成本不变')
    return pd.DataFrame(checks)
