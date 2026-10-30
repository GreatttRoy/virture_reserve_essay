"""固定消融方案S2身份和GO容量，连接带宽、物理容量、报价和电力出清。"""
import copy
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from gurobipy import GRB

from src.ch2_simulation import compute_max_reserve
from src.ch3_simulation import nominal_state, compute_offer_curve, build_offers
from src.ch4_integration import settle_dco, network_diagnostics


def compute_bandwidth_case(ns, chapter3, config, bandwidth, bid_cap_mw=None):
    """计算层不改notebook全局参数、不写盘；返回原始优化及独立验算数据。"""
    p = copy.deepcopy(chapter3['parameters'])
    p['bandwidth_gb_h'] = float(bandwidth)
    if bid_cap_mw is not None:
        remaining = float(bid_cap_mw)
        curve = []
        for width, price in config['paired_go_curve']:
            take = min(remaining, width)
            if take > config['tolerance']:
                curve.append([float(take), float(price)])
            remaining -= take
        if remaining > config['tolerance']:
            raise ValueError('报量上限超过首代码块配置的GO配套报价曲线')
        p['generator_curve'] = curve
        p['generator_curve_override'] = copy.deepcopy(curve)
    forecast, samples = chapter3['forecast'], chapter3['samples']
    tol, mode = config['tolerance'], config['mode']
    # 对应（1）、（18）—（24）：按当前格点G2配套报价总量，复用图7的容量LP。
    p['generator_reserve_mw'] = sum(w for w, _ in p['generator_curve'])
    queue, planned = nominal_state(p, forecast)
    hour = p['service_hour']
    # 第三章以到达批次存储；容量LP以年龄存储。只开放尚未逾期的原计划任务。
    eligible = planned.copy()
    eligible[0, :max(0, hour-p['deadline'])] = 0.
    snapshot = dict(pre=queue[:, :hour+1][:, ::-1],
                    baseline_processed=eligible[:, :hour+1][:, ::-1],
                    arrivals=forecast[:, hour])
    capacity = compute_max_reserve(p, snapshot, mode)
    physical_mw = float(capacity['max_reserve_mw'])
    reducible = ns['LOAD'][ns['BUS']['V10']-1] - p['beta'][0]
    available = min(physical_mw, float(reducible), float(bid_cap_mw) if bid_cap_mw is not None else physical_mw)
    if available <= tol:
        raise ValueError('当前实验要求正带宽且存在正的可交付容量')
    # 固定10MW档宽，末档允许不足10MW；不能把小档最高价扩展为整档价。
    boundaries = np.r_[np.arange(0., available, config['offer_step_mw']), available]
    migration_gb = boundaries / p['alpha'][0] * p['dt'] * p['task_size_gb']
    p['migration_scan_gb'] = migration_gb.tolist()
    p['offer_migration_gb'] = migration_gb.tolist()
    curve = compute_offer_curve(p, forecast, samples, mode)
    offer = build_offers(p, curve['costs']).reset_index(drop=True)
    # 保留原消融LP物理结构；双参数实验使用V10动态档宽与相邻成本差报价。
    # 无bid_cap参数时保留旧单参数接口，仍限于原配套三档。
    if bid_cap_mw is None and len(offer) > len(ns['RESERVE_PRICE']['V10']):
        raise ValueError('报价超过现有LP档数；本实验保持原配套容量及10MW档宽')
    model = ns['new_model'](f'S2_bandwidth_{bandwidth:g}')
    power, energy, energy_cost = ns['add_energy'](model)
    rec = (ns['add_recourse'](model, power, 1, virtual_offer=offer) if bid_cap_mw is not None
           else ns['add_recourse'](model, power, 1))
    reserve_cost = rec['cost'].copy()
    for k, old_price in enumerate(rec.get('segment_prices', ns['RESERVE_PRICE'])['V10']):
        width = float(offer.iloc[k].increment_mw) if k < len(offer) else 0.
        price = float(offer.iloc[k].lambda_joint) if k < len(offer) else old_price
        rec['q']['V10', 'up', k].UB = width
        reserve_cost += ns['DT'] * (price-old_price) * rec['q']['V10', 'up', k]
    rec['r']['V10', 'up'].UB = available
    # 对应（20）—（22）：配套GO的中标支撑须能由同一G2出力余量交付。
    ratio = p['alpha'][1]/p['alpha'][0]
    model.addConstr(power['G2'] + ratio*rec['r']['V10', 'up'] <= 500,
                    name='bandwidth_paired_G2_headroom')
    model.setObjective(energy_cost + reserve_cost, GRB.MINIMIZE)
    model.optimize()
    if model.Status != GRB.OPTIMAL:
        status = model.Status
        model.dispose()
        raise RuntimeError(f'带宽{bandwidth:g}出清失败，status={status}')
    result = dict(model=model, p=power, e=energy, energy_cost=energy_cost, **rec)
    settlement = settle_dco(offer, result, ns['AREA']['V10'], p['dt'])
    award = float(settlement.awarded_mw.sum())
    revenue = float(settlement.dco_revenue.sum())
    bid_cost = float(settlement.dco_bid_cost.sum())
    network = network_diagnostics(ns, {'S2': result})
    dispatch = pd.DataFrame([dict(resource=g, energy_mw=power[g].X if g in power else 0.,
        up_mw=rec['r'][g,'up'].X, down_mw=rec['r'][g,'down'].X,
        deficit_share=rec['tau'][g,'-'].X, surplus_share=rec['tau'][g,'+'].X)
        for g in ns['RESOURCES']])
    checks = []
    def check(name, passed, value):
        checks.append(dict(check=name, passed=bool(passed), value=str(value)))
    check('容量LP最优', capacity['optimal'], capacity['status'])
    check('电力LP最优且线性', model.Status == GRB.OPTIMAL and model.NumIntVars == 0, model.Status)
    check('带宽约束', award*p['task_size_gb']/p['alpha'][0] <= bandwidth+tol, award)
    check('中标不超过可用容量', award <= available+tol, available)
    check('配套容量保持不变', ratio*award <= p['generator_reserve_mw']+tol, p['generator_reserve_mw'])
    check('配套G2出力余量', power['G2'].X+ratio*award <= 500+tol, power['G2'].X)
    check('G2普通备用和响应为零', dispatch.query("resource == 'G2'")[[
        'up_mw','down_mw','deficit_share','surplus_share']].abs().to_numpy().max() <= tol, '固定S2身份')
    check('九场景线路安全', network.headroom_mw.min() >= -tol, network.headroom_mw.min())
    # 容量LP层守恒、随机运行独立守恒、CVaR及相邻报价成本回算。
    check('容量逐层队列守恒', capacity['layers'][['queue_residual','formula13_residual']].abs().to_numpy().max() <= tol, '式9—13')
    for size, run in curve['runs'].items():
        check(f'迁移{size:g}GB总体守恒', run['max_total_balance'] <= tol, run['max_total_balance'])
        layers = run['layers']
        residuals = [x for x in layers if 'residual' in x]
        check(f'迁移{size:g}GB分层守恒', layers[residuals].abs().to_numpy().max() <= tol, residuals)
        check(f'迁移{size:g}GB尾部清空', run['summary'].loc[run['summary'].hour == run['final_hour'], 'remaining'].max() <= tol, run['final_hour'])
    check('CVaR独立排序复核', curve['costs'].cvar_independent_error.max() <= tol,
          curve['costs'].cvar_independent_error.max())
    check('相邻报价回算DCO总成本', abs(float((offer.increment_mw*offer.lambda_dco*p['dt']).sum())
        -float(curve['costs'].iloc[-1].dco_cost-curve['costs'].iloc[0].dco_cost)) <= tol, '式34—35')
    check('分成收入守恒', np.max(abs(settlement.dco_revenue+settlement.go_revenue-settlement.consortium_revenue)) <= tol, '式46')
    check('中标备用成本回算优化目标', abs(model.ObjVal-energy_cost.getValue()-sum(
        ns['DT']*(float(offer.iloc[k].lambda_joint) if g == 'V10' and k < len(offer)
                  else ns['RESERVE_PRICE'][g][k])*rec['q'][g,d,k].X
        for g in ns['reserve_sets'](1)['eligible'] for d in ['up','down']
        for k in range(len(rec.get('segment_prices', ns['RESERVE_PRICE'])[g])))) <= tol, model.ObjVal)
    metrics = dict(bandwidth_gb_h=float(bandwidth), physical_capacity_mw=physical_mw,
        available_capacity_mw=available, offered_segments=len(offer),
        awarded_segments=int((settlement.awarded_mw > tol).sum()), awarded_mw=award,
        system_cost_yuan=float(model.ObjVal), dco_gross_revenue_yuan=revenue,
        dco_bid_cost_yuan=bid_cost, dco_profit_yuan=revenue-bid_cost,
        clearing_price=float(settlement.clearing_price.iloc[0]),
        fixed_go_capacity_mw=p['generator_reserve_mw'],
        area2_reserve_requirement_mw=ns['DEMAND'][ns['AREA']['V10']],
        maximum_offer_mw=float(offer.upper_mw.max()),
        bandwidth_slack_gb_h=float(capacity['bandwidth_slack_gb_h']),
        generator_slack_mw=float(capacity['generator_slack_mw']),
        source_service_slack=float(capacity['source_service_slack']),
        target_processing_slack=float(capacity['target_processing_slack']))
    metrics.update(bid_cap_mw=float(bid_cap_mw) if bid_cap_mw is not None else p['generator_reserve_mw'],
        solver_status=int(model.Status), node_reducible_mw=float(reducible),
        unawarded_available_mw=available-award,
        awarded_bandwidth_slack_gb_h=bandwidth-award*p['task_size_gb']/p['alpha'][0],
        awarded_go_slack_mw=p['generator_reserve_mw']-ratio*award,
        paired_energy_headroom_mw=500-power['G2'].X-ratio*award,
        min_network_headroom_mw=float(network.headroom_mw.min()),
        ideal_task_transfer_seconds=p['task_size_gb']/bandwidth*p['seconds_per_hour'],
        ideal_transfer_fraction_of_period=p['task_size_gb']/bandwidth/p['dt'])
    return dict(metrics=metrics, parameters=p, capacity=capacity, curve=curve, offer=offer,
                settlement=settlement, dispatch=dispatch, network=network,
                checks=pd.DataFrame(checks), model=model)


def run_bandwidth_sensitivity(ns, chapter3, config):
    """编排显式配置点，保存原始结果；展示目标未通过时保留结果。"""
    out = Path(ns['ROOT'])/config['output_dir']
    out.mkdir(parents=True, exist_ok=True)
    points = np.asarray(config['bandwidth_gb_h'], float)
    if len(points) < 2 or np.any(~np.isfinite(points)) or np.any(points <= 0) or np.any(np.diff(points) <= 0):
        raise ValueError('带宽须为至少两个递增正数；不对结果重新排序或抹平')
    rows, checks, offers = [], [], []
    fixed = dict(thermal=ns['THERMAL'], resource_sets=ns['reserve_sets'](1), demand=ns['DEMAND'],
                 load=ns['LOAD'].tolist(), paired_go=chapter3['parameters']['generator_curve'],
                 seed=chapter3['parameters']['seed'], sample_count=len(chapter3['samples']),
                 forecast_sha256=hashlib.sha256(chapter3['forecast'].tobytes()).hexdigest(),
                 samples_sha256=hashlib.sha256(chapter3['samples'].tobytes()).hexdigest(),
                 clearing_input_sha256=ns['INPUT_HASH'])
    (out/'fixed_inputs.json').write_text(json.dumps(fixed, ensure_ascii=False, indent=2)+'\n')
    (out/'scan_config.json').write_text(json.dumps(config, ensure_ascii=False, indent=2)+'\n')
    for bandwidth in points:
        case = compute_bandwidth_case(ns, chapter3, config, bandwidth)
        directory = out/f'bandwidth_{bandwidth:g}'
        directory.mkdir(exist_ok=True)
        try:
            case['model'].write(str(directory/'S2_full.lp'))
            for name in ('offer','settlement','dispatch','network','checks'):
                case[name].to_csv(directory/f'{name}.csv', index=False)
            for name in ('costs','admissions','risk'):
                case['curve'][name].to_csv(directory/f'{name}.csv', index=False)
            case['capacity']['layers'].to_csv(directory/'capacity_layers.csv', index=False)
            for size, run in case['curve']['runs'].items():
                for name in ('summary','layers','audit'):
                    run[name].to_csv(directory/f'migration_{size:g}_{name}.csv.gz', index=False, compression='gzip')
            (directory/'parameters.json').write_text(json.dumps(case['parameters'],ensure_ascii=False,indent=2)+'\n')
            rows.append(case['metrics'])
            checks.append(case['checks'].assign(bandwidth_gb_h=bandwidth))
            offers.append(case['offer'].assign(bandwidth_gb_h=bandwidth))
            print(f"B={bandwidth:g} GB/h: 容量={case['metrics']['available_capacity_mw']:g} MW，"
                  f"档数={len(case['offer'])}，中标={case['metrics']['awarded_mw']:g} MW，"
                  f"系统成本={case['metrics']['system_cost_yuan']:.2f}元，"
                  f"DCO净收益={case['metrics']['dco_profit_yuan']:.2f}元", flush=True)
        finally:
            case['model'].dispose()
    metrics = pd.DataFrame(rows)
    checks = pd.concat(checks, ignore_index=True)
    offers = pd.concat(offers, ignore_index=True)
    tol = config['tolerance']
    # 覆盖原完整报价容量的端点应还原消融S2，检验新接口未改变原算例。
    baseline_offer = chapter3['offers'][chapter3['offers']['mode'] == config['mode']]
    for bandwidth, group in offers.groupby('bandwidth_gb_h', sort=False):
        if len(group) == len(baseline_offer) and np.allclose(
                group[['increment_mw','lambda_joint']], baseline_offer[['increment_mw','lambda_joint']], atol=tol, rtol=0):
            row = metrics.loc[metrics.bandwidth_gb_h == bandwidth].iloc[0]
            baseline_settlement = settle_dco(baseline_offer, ns['FULL']['S2'], ns['AREA']['V10'], chapter3['parameters']['dt'])
            profit = float((baseline_settlement.dco_revenue-baseline_settlement.dco_bid_cost).sum())
            extra = pd.DataFrame([
                dict(check='完整档位端点还原原S2调度成本', passed=abs(row.system_cost_yuan-ns['FULL']['S2']['model'].ObjVal) <= tol,
                     value=str(row.system_cost_yuan), bandwidth_gb_h=bandwidth),
                dict(check='完整档位端点还原原S2净收益', passed=abs(row.dco_profit_yuan-profit) <= tol,
                     value=str(profit), bandwidth_gb_h=bandwidth)])
            checks = pd.concat([checks, extra], ignore_index=True)
    targets = pd.DataFrame([
        dict(target='容量随带宽非递减', passed=bool((metrics.available_capacity_mw.diff().dropna() >= -tol).all())),
        dict(target='系统成本随带宽非递增', passed=bool((metrics.system_cost_yuan.diff().dropna() <= tol).all())),
        dict(target='DCO净收益随带宽非递减', passed=bool((metrics.dco_profit_yuan.diff().dropna() >= -tol).all())),
        dict(target='可申报档位数增加', passed=bool(metrics.offered_segments.iloc[-1]>metrics.offered_segments.iloc[0])),
        dict(target='备用需求捕捉到全部可用档位', passed=bool(np.allclose(metrics.awarded_mw,metrics.available_capacity_mw,atol=tol,rtol=0))),
        dict(target='最高三个带宽点三项指标稳定', passed=bool(len(metrics)>=3 and
            all(np.ptp(metrics[key].iloc[-3:].to_numpy()) <= tol for key in
                ('available_capacity_mw','system_cost_yuan','dco_profit_yuan')))),
    ])
    for name, frame in [('metrics',metrics),('acceptance',checks),('offers',offers),('experiment_targets',targets)]:
        frame.to_csv(out/f'{name}.csv', index=False)
    (out/'run_manifest.json').write_text(json.dumps(dict(
        python=__import__('sys').executable, calculation_passed=bool(checks.passed.all()),
        experiment_targets_passed=bool(targets.passed.all()),
        code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()),ensure_ascii=False,indent=2)+'\n')
    if not checks.passed.all():
        raise AssertionError(checks.loc[~checks.passed].to_string(index=False))
    return dict(output_dir=out, metrics=metrics, checks=checks, targets=targets, offers=offers)


def write_bandwidth_report(result):
    """独立说明及公式映射均由本次原始数值生成。"""
    out, metrics = result['output_dir'], result['metrics']
    mapping = [
        ('1—2','sΣy≤B；S=sΣyΔt','GB/h、GB','compute_max_reserve；simulate_policy','带宽上限与逐层守恒'),
        ('9—15','迁移保留批次/年龄；源侧仅迁出原计划处理且未逾期任务','等效任务、任务/h','nominal_state；migration_layers；simulate_policy','独立逐层残差与尾部清空'),
        ('18—24','R=α_uΣy；α_vΣy≤固定G2配套30MW','MW','compute_max_reserve','容量LP最优、配套容量与G2出力余量'),
        ('28—33','机会成本+迁移附加能耗+联合风险正增量','元','compute_offer_curve','同预测/同样本、CVaR独立排序复核'),
        ('34—38','相邻累计成本差/(增量MW×Δt)，加配套GO边际成本与固定利润','元/(MW·h)','build_offers','逐档积分还原DCO总成本；末档按真实宽度'),
        ('46、97','成本贡献比例分成收入−Σ中标容量×DCO报价×Δt','元','settle_dco','收入守恒与完整档位端点还原原S2'),
        ('第四章联合目标','电能量成本+正负备用中标档位报价成本','元','add_energy；add_recourse；compute_bandwidth_case','报价成本回算、最优状态、九场景网络安全'),
    ]
    pd.DataFrame(mapping,columns=['formula_id','execution_relation','units','implementation','verification']).to_csv(out/'formula_audit.csv',index=False)
    columns = ['bandwidth_gb_h','available_capacity_mw','offered_segments','awarded_segments',
               'awarded_mw','system_cost_yuan','dco_profit_yuan','clearing_price']
    first, last = metrics.iloc[0], metrics.iloc[-1]
    tol = json.loads((out/'scan_config.json').read_text())['tolerance']
    series = metrics[['available_capacity_mw','system_cost_yuan','dco_profit_yuan']].to_numpy()
    stable_start = next((i for i in range(len(series)-1)
                         if np.all(np.abs(series[i:]-series[-1]) <= tol)), None)
    stable_text = (f"在已测试点中，从{metrics.iloc[stable_start].bandwidth_gb_h:g} GB/h起三项指标保持不变。"
                   if stable_start is not None else '已测试点尚未显示三项指标共同稳定。')
    manifest = json.loads((out/'figure_manifest.json').read_text())
    numbers = '、'.join(str(item['figure']) for item in manifest)
    example = metrics.iloc[len(metrics)//2]
    case_dir = out/f'bandwidth_{example.bandwidth_gb_h:g}'
    example_costs = pd.read_csv(case_dir/'costs.csv')
    example_offer = pd.read_csv(case_dir/'offer.csv').iloc[-1]
    left = example_costs.iloc[-2].dco_cost
    right = example_costs.iloc[-1].dco_cost
    report = f'''# 2.1 任务传输带宽：仿真说明与验算

固定消融S2：六台火电机组，普通备用集合G1/G3/G6/G8/G9，配套机组仅G2，虚拟资源仅V10。G2配套报价三档各10MW，150/160/180元/(MW·h)，总量30MW。只改变带宽，其他物理和经济配置、100条到达样本完全相同；见fixed_inputs.json及逐点parameters.json。全部计算配置在notebook首代码块。

新增三图为图{numbers}（实际编号以figure_manifest.json为准），各一条曲线、{len(metrics)}个原始点。横轴为对数刻度，以便同时观察低带宽区间与高带宽平台。容量模型复用【1029】图7的compute_max_reserve接口，采用当前S2的queued方式和第三章目标处理上限140等效任务/h，因此不是直接复制第二章原算力情景的曲线。源侧容量仅取原计划当小时处理且未逾期任务。容量LP使用年龄坐标，第三章运行使用到达批次坐标，接口以年龄=14−批次完成转换。

报价以10MW为增量宽度，末档不足10MW时按真实区间相邻成本差计价。保留原消融LP，V10原三档中未开放档位宽度置零，并替换其报价系数；不修改普通火电报价、备用需求、风电、负荷、网络或机组数量。增加配套G2出力余量约束以核验可交付性；完整30MW报价端点的系统成本和DCO净收益逐点与原消融核对。

{metrics[columns].to_markdown(index=False, floatfmt='.4f')}

带宽从{first.bandwidth_gb_h:g}增加到{last.bandwidth_gb_h:g}GB/h，可用容量从{first.available_capacity_mw:g}增至{last.available_capacity_mw:g}MW，全系统调度成本降低{first.system_cost_yuan-last.system_cost_yuan:,.2f}元（{100*(first.system_cost_yuan-last.system_cost_yuan)/first.system_cost_yuan:.4f}%），数据中心净收益增加{last.dco_profit_yuan-first.dco_profit_yuan:.2f}元。区域2正备用需求保持{last.area2_reserve_requirement_mw:g}MW，全部新增档位均实际中标，申报档数依次为{metrics.offered_segments.tolist()}。出清价从{first.clearing_price:g}降至{last.clearing_price:g}元/(MW·h)，本次容量增长仍足以带来DCO净收益增长；不能据此假设任意带宽范围内净收益都严格单调。

{stable_text} 最大带宽点容量LP的带宽剩余为{last.bandwidth_slack_gb_h:.2f} GB/h，G2配套备用剩余为{last.generator_slack_mw:.2f} MW；源侧原计划处理容量剩余为{last.source_service_slack:.2f} 等效任务/h。以上为容量LP约束余量，说明带宽放宽后应结合其他约束识别瓶颈。`queued`允许迁入任务留队，其物理容量不是独立的期限保障证明。

系统成本是单时段电能量与备用报价采购成本，不包含跨期恢复潮流或带宽建设投资；DCO净收益严格沿用式（97）按中标档位报价扣成本。

计算验收：{int(result['checks'].passed.sum())}/{len(result['checks'])}通过。展示目标：{int(result['targets'].passed.sum())}/{len(result['targets'])}通过。全部真实结果保存，不做排序、平滑或累积最大值处理。

独立抽验{example.bandwidth_gb_h:g}GB/h点：式（34）最后一档DCO报价=({right:.10f}−{left:.10f})/({example_offer.increment_mw:g}×Δt)={example_offer.lambda_dco:.10f}元/(MW·h)；式（97）净收益={example.dco_gross_revenue_yuan:.10f}−{example.dco_bid_cost_yuan:.10f}={example.dco_profit_yuan:.10f}元，分别对应{case_dir.name}/costs.csv和settlement.csv。本次Δt=1h。

原有Markdown逐单元保持，新增敏感性分析文字追加于末尾，快照见../baselines/original_markdown.json。主消融仍执行，默认关闭DR价格/响应上限与风险候选扩展扫描；RUN_EXTENDED_ABLATION_SCANS=True可恢复。原±500MW网络基准没有经济拥堵，仍按未达到该展示目标记录，不影响本次带宽三项趋势结论。原图件、输入和结论保留在独立输出目录，未被本次结果覆盖。

复现：在项目根目录用ch3_gurobi内核从头运行【1030】总仿真至敏感性分析.ipynb；execution.json记录本次完整运行状态，metrics.csv为三图共同数据源，offers.csv及各bandwidth_*目录保留报价、结算、调度、队列、风险与LP。formula_audit.csv列公式、单位、函数和验算对应。
'''
    path = out/'仿真说明与验算.md'
    path.write_text(report, encoding='utf-8')
    return path


def plot_bandwidth_sensitivity(result, first_figure):
    """绘图层：三图各一条曲线、全部原始点，导出PNG/PDF及统一清单。"""
    import matplotlib.pyplot as plt
    style = dict(figsize=(8,4.8), color='#0099AA', marker='o', linewidth=2, markersize=7, dpi=180)
    specs = [
        ('available_capacity_mw','虚拟备用可用容量 / MW','带宽对虚拟备用可用容量的影响','bandwidth_capacity'),
        ('system_cost_yuan','全系统调度成本 / 元','带宽对全系统调度成本的影响','bandwidth_system_cost'),
        ('dco_profit_yuan','数据中心净收益 / 元','带宽对数据中心净收益的影响','bandwidth_dco_profit'),
    ]
    table, out, manifest = result['metrics'], result['output_dir'], []
    for offset, (column,ylabel,title,filename) in enumerate(specs):
        number = first_figure+offset
        fig, ax = plt.subplots(figsize=style['figsize'], layout='constrained')
        ax.plot(table.bandwidth_gb_h, table[column], color=style['color'], marker=style['marker'],
                linewidth=style['linewidth'], markersize=style['markersize'], label='消融方案2')
        values=table[column].to_numpy()
        threshold=next((i for i in range(len(values)-1) if np.allclose(values[i:],values[-1],rtol=0,atol=1e-5)),len(values)-1)
        for i in sorted({0, threshold, len(values)-1}):
            ax.annotate(f'{values[i]:,.2f}',(table.bandwidth_gb_h.iloc[i],values[i]),xytext=(0,10),textcoords='offset points',ha='center',fontsize=10)
        ax.set_xscale('log')
        ticks=[x for x in [5,10,30,100,500,2000] if table.bandwidth_gb_h.min()<=x<=table.bandwidth_gb_h.max()]
        ax.set(xlabel='任务传输带宽 / (GB/h，对数刻度)',ylabel=ylabel,title=title,xticks=ticks)
        ax.set_xticklabels([f'{x:g}' for x in ticks])
        ax.ticklabel_format(axis='y', style='plain',useOffset=False)
        ax.margins(x=.12,y=.20)
        ax.grid(alpha=.25)
        ax.legend()
        fig.text(.5,-.025,f'图 {number}',ha='center',va='top')
        files=[]
        for suffix in ('png','pdf'):
            path=out/f'{filename}.{suffix}'
            fig.savefig(path,dpi=style['dpi'],bbox_inches='tight')
            files.append(str(path))
        plt.close(fig)
        manifest.append(dict(figure=number,name=filename,caption=title,files=files))
    (out/'figure_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    return manifest


def verify_task_unit_scaling(chapter3, config):
    """同一MW服务：反向还原alpha=1，独立重求调度和报价，不改原结果。"""
    p = copy.deepcopy(chapter3['parameters'])
    scale = config['reference_alpha']/p['alpha'][0]
    if not np.isclose(p['alpha'][0],p['alpha'][1]):
        raise ValueError('统一标定回归需要两侧alpha相同')
    ref = copy.deepcopy(p)
    ref['alpha'] = (np.asarray(p['alpha'])*scale).tolist()
    ref['processing_limits'] = (np.asarray(p['processing_limits'])/scale).tolist()
    ref['bandwidth_gb_h'] /= scale
    ref['epsilon_send_recv'] = (np.asarray(p['epsilon_send_recv'])*scale).tolist()
    for key in ('risk_base','opportunity_profit_per_task'):
        ref[key] *= scale
    for key in ('migration_scan_gb','offer_migration_gb'):
        ref[key] = (np.asarray(p[key])/scale).tolist()
    original = compute_offer_curve(ref,chapter3['forecast']/scale,chapter3['samples']/scale,config['mode'])
    current = chapter3['modes'][config['mode']]
    old_offers = build_offers(ref,original['costs'])
    new_offers = build_offers(p,current['costs'])
    rows=[]
    def check(name,error):
        rows.append(dict(check=name,passed=bool(error <= config['tolerance']),absolute_error=float(error)))
    def error(a,b):return float(np.max(np.abs(np.asarray(a)-np.asarray(b))))
    for key in ('reserve_mw','admission_ratio','opportunity_cost','risk_cost','migration_cost','dco_cost','generator_cost'):
        check('同MW标定:'+key,error(original['costs'][key],current['costs'][key]))
    for key in ('increment_mw','lambda_dco','lambda_go','lambda_joint'):
        check('同MW报价:'+key,error(old_offers[key],new_offers[key]))
    check('GB传输需求按任务数比例变化',error(original['costs'].migration_gb*scale,current['costs'].migration_gb))
    for old_size,new_size in zip(ref['migration_scan_gb'],p['migration_scan_gb']):
        check(f'{original["costs"].loc[original["costs"].migration_gb == old_size,"reserve_mw"].iloc[0]:g}MW逐时电力曲线',
              error(original['runs'][old_size]['summary'].power_mw,current['runs'][new_size]['summary'].power_mw))
    table=pd.DataFrame(rows)
    out=Path(config['output_dir'])
    out.mkdir(parents=True,exist_ok=True)
    table.to_csv(out/'unit_scaling_acceptance.csv',index=False)
    original['costs'].to_csv(out/'reference_alpha1_costs.csv',index=False)
    old_offers.to_csv(out/'reference_alpha1_offers.csv',index=False)
    if not table.passed.all():raise AssertionError(table.loc[~table.passed].to_string(index=False))
    return table


def run_bandwidth_bidcap_heatmap(ns, chapter3, config):
    """双参数实验编排：每个格点保留同一随机样本和其他市场输入。"""
    out=Path(ns['ROOT'])/config['output_dir'];out.mkdir(parents=True,exist_ok=True)
    bands=np.asarray(config['bandwidth_gb_h'],float)
    caps=np.asarray(config['bid_caps_mw'],float)
    for name,values in [('带宽',bands),('报量上限',caps)]:
        if values.ndim != 1 or len(values)<2 or not np.isfinite(values).all() or (values<=0).any() or (np.diff(values)<=0).any():
            raise ValueError(name+'须为至少两个递增正数')
    if np.any(caps>sum(w for w,_ in config['paired_go_curve'])):
        raise ValueError('报量上限超出配套报价曲线')
    (out/'scan_config.json').write_text(json.dumps(config,ensure_ascii=False,indent=2)+'\n')
    fixed=dict(thermal=ns['THERMAL'],resource_sets=ns['reserve_sets'](1),demand=ns['DEMAND'],
        load_mw=ns['LOAD'].tolist(),seed=chapter3['parameters']['seed'],
        samples_sha256=hashlib.sha256(chapter3['samples'].tobytes()).hexdigest(),
        forecast_sha256=hashlib.sha256(chapter3['forecast'].tobytes()).hexdigest(),
        base_clearing_input_sha256=ns['INPUT_HASH'])
    (out/'fixed_inputs.json').write_text(json.dumps(fixed,ensure_ascii=False,indent=2)+'\n')
    rows=[];check_rows=[];offers=[]
    for cap in caps:
        for bandwidth in bands:
            case=compute_bandwidth_case(ns,chapter3,config,float(bandwidth),float(cap))
            directory=out/f'cap_{cap:g}'/f'bandwidth_{bandwidth:g}';directory.mkdir(parents=True,exist_ok=True)
            try:
                case['model'].write(str(directory/'S2_full.lp'))
                for name in ('offer','settlement','dispatch','network','checks'):
                    case[name].to_csv(directory/f'{name}.csv',index=False)
                for name in ('costs','admissions','risk'):
                    case['curve'][name].to_csv(directory/f'{name}.csv',index=False)
                case['capacity']['layers'].to_csv(directory/'capacity_layers.csv',index=False)
                for size,run in case['curve']['runs'].items():
                    for name in ('summary','audit','layers'):
                        if name=='layers' and not config['save_full_task_layers']:continue
                        run[name].to_csv(directory/f'migration_{size:g}_{name}.csv.gz',index=False,compression='gzip')
                (directory/'parameters.json').write_text(json.dumps(case['parameters'],ensure_ascii=False,indent=2)+'\n')
                rows.append(case['metrics'])
                check_rows.append(case['checks'].assign(bandwidth_gb_h=bandwidth,bid_cap_mw=cap))
                offers.append(case['offer'].assign(bandwidth_gb_h=bandwidth,bid_cap_mw=cap))
                print(f'上限={cap:g} MW, B={bandwidth:g} GB/h: 可申报={case["metrics"]["available_capacity_mw"]:g} MW, '
                      f'中标={case["metrics"]["awarded_mw"]:g} MW, 净收益={case["metrics"]["dco_profit_yuan"]:.2f}元',flush=True)
            finally:case['model'].dispose()
    metrics=pd.DataFrame(rows);checks=pd.concat(check_rows,ignore_index=True);offer_table=pd.concat(offers,ignore_index=True)
    tol=config['tolerance']
    # 展示性质独立记录，绝不将收益不单调认定为求解失败。
    targets=[]
    for cap,group in metrics.groupby('bid_cap_mw',sort=False):
        for key,label,sign in [('available_capacity_mw','可申报容量非递减',1),('system_cost_yuan','系统成本非递增',-1),('dco_profit_yuan','DCO净收益非递减',1)]:
            targets.append(dict(bid_cap_mw=cap,target=label,passed=bool((sign*group[key].diff().dropna()>=-tol).all())))
        for key in ('available_capacity_mw','system_cost_yuan','dco_profit_yuan'):
            targets.append(dict(bid_cap_mw=cap,target=key+'高带宽平台',passed=bool(np.ptp(group[key].iloc[-2:].to_numpy())<=tol)))
    targets=pd.DataFrame(targets)
    # 30MW、完整带宽下应还原本轮原消融结果。
    baseline=metrics[(metrics.bid_cap_mw==sum(w for w,_ in chapter3['parameters']['generator_curve'])) &
                     np.isclose(metrics.awarded_mw,ns['FULL']['S2']['r']['V10','up'].X,atol=tol)]
    if len(baseline):
        allocated=settle_dco(chapter3['offers'][chapter3['offers']['mode']==config['mode']],ns['FULL']['S2'],ns['AREA']['V10'],chapter3['parameters']['dt'])
        base_profit=float((allocated.dco_revenue-allocated.dco_bid_cost).sum())
        for row in baseline.itertuples():
            check_rows_extra=[dict(check='30MW完整报价还原主消融成本',passed=abs(row.system_cost_yuan-ns['FULL']['S2']['model'].ObjVal)<=tol,value=str(row.system_cost_yuan),bandwidth_gb_h=row.bandwidth_gb_h,bid_cap_mw=row.bid_cap_mw),
                              dict(check='30MW完整报价还原主消融收益',passed=abs(row.dco_profit_yuan-base_profit)<=tol,value=str(row.dco_profit_yuan),bandwidth_gb_h=row.bandwidth_gb_h,bid_cap_mw=row.bid_cap_mw)]
            checks=pd.concat([checks,pd.DataFrame(check_rows_extra)],ignore_index=True)
    for name,frame in [('metrics',metrics),('acceptance',checks),('offers',offer_table),('experiment_targets',targets)]:
        frame.to_csv(out/f'{name}.csv',index=False)
    (out/'run_manifest.json').write_text(json.dumps(dict(python=__import__('sys').executable,
        cells=len(metrics),calculation_passed=bool(checks.passed.all()),
        code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()),ensure_ascii=False,indent=2)+'\n')
    if not checks.passed.all():raise AssertionError(checks.loc[~checks.passed].to_string(index=False))
    return dict(output_dir=out,metrics=metrics,checks=checks,targets=targets,offers=offer_table,config=config)


def plot_bandwidth_bidcap_heatmap(result,first_figure):
    """离散参数格点等宽显示，标签标明实际取值，不插值。"""
    import matplotlib.pyplot as plt
    style=dict(figsize=(14,5.5),dpi=180,cmap='viridis',fontsize=10)
    specs=[('available_capacity_mw','可申报虚拟备用容量 / MW','容量','bandwidth_capacity'),
           ('system_cost_yuan','全系统调度成本 / 元','系统调度成本','bandwidth_system_cost'),
           ('dco_profit_yuan','数据中心净收益 / 元','数据中心净收益','bandwidth_dco_profit')]
    manifest=[];out=result['output_dir']
    for offset,(key,label,title,name) in enumerate(specs):
        table=result['metrics'].pivot(index='bid_cap_mw',columns='bandwidth_gb_h',values=key)
        fig,ax=plt.subplots(figsize=style['figsize'],layout='constrained')
        im=ax.imshow(table.to_numpy(),origin='lower',aspect='auto',cmap=style['cmap'],interpolation='nearest')
        norm=im.norm
        for i in range(len(table)):
            for j in range(len(table.columns)):
                value=table.iloc[i,j]
                text=f'{value:.1f}' if key!='system_cost_yuan' else f'{value:,.0f}'
                ax.text(j,i,text,ha='center',va='center',fontsize=style['fontsize'],color='white' if norm(value)<.5 else 'black')
        ax.set_xticks(range(len(table.columns)),[f'{v:g}' for v in table.columns])
        ax.set_yticks(range(len(table.index)),[f'{v:g}' for v in table.index])
        ax.set(xlabel='任务传输带宽 / (GB/h)',ylabel='报量及G2配套容量上限 / MW',title=f'带宽与报量上限对{title}的影响')
        fig.colorbar(im,ax=ax,label=label)
        number=first_figure+offset;fig.text(.5,-.025,f'图 {number}',ha='center',va='top')
        paths=[]
        for suffix in ('png','pdf'):
            path=out/f'{name}.{suffix}';fig.savefig(path,dpi=style['dpi'],bbox_inches='tight');paths.append(str(path))
        plt.close(fig)
        manifest.append(dict(figure=number,name=name,caption=label,files=paths))
        table.to_csv(out/f'{name}_matrix.csv')
    (out/'figure_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    return manifest


def _heatmap_conclusions(metrics, out, config):
    """依据格点、约束余量、逐档结算和机组调度生成可复核的结论。"""
    tol=config['tolerance']
    capacity=metrics.pivot(index='bid_cap_mw',columns='bandwidth_gb_h',values='available_capacity_mw').sort_index().sort_index(axis=1)
    horizontal=np.diff(capacity.to_numpy(),axis=1)
    vertical=np.diff(capacity.to_numpy(),axis=0)
    def describe(dif):
        if np.all(dif >= -tol):
            return '非递减：部分区间增长，其余区间保持不变' if np.any(dif > tol) else '保持不变'
        if np.all(dif <= tol):
            return '非递增：部分区间下降，其余区间保持不变' if np.any(dif < -tol) else '保持不变'
        return '既有上升也有下降，不能概括为单调变化'
    first=metrics.iloc[0]
    p=json.loads((out/f'cap_{first.bid_cap_mw:g}'/f'bandwidth_{first.bandwidth_gb_h:g}'/'parameters.json').read_text())
    au,av=map(float,p['alpha']);size=float(p['task_size_gb'])
    source_limit=au*(first.source_service_slack+first.physical_capacity_mw/au)
    cap_min,cap_max=capacity.index.min(),capacity.index.max()
    band_min,band_max=capacity.columns.min(),capacity.columns.max()
    lines=['## 敏感性分析结论','','### 可申报容量的变化方向与瓶颈','',
        f'在本次{len(capacity.index)}个报量上限、{len(capacity.columns)}个带宽点中，固定报量上限时，可申报容量随带宽增大呈**{describe(horizontal)}**；固定带宽时，容量随报量及配套备用上限增大呈**{describe(vertical)}**。例如，上限为{cap_max:g} MW时，带宽从{band_min:g}增至{band_max:g} GB/h，容量由{capacity.loc[cap_max,band_min]:.2f}增至{capacity.loc[cap_max,band_max]:.2f} MW；带宽为{band_max:g} GB/h时，上限从{cap_min:g}增至{cap_max:g} MW，容量由{capacity.loc[cap_min,band_max]:.2f}增至{capacity.loc[cap_max,band_max]:.2f} MW。', '',
        f'当前queued单时点模型中，容量由带宽对应的释放功率、配套机组可支撑功率、源侧原计划可迁处理功率、节点可削减负荷和报量上限共同约束。当前α_u={au:g}、α_v={av:g} MW/(任务/h)，s={size:g} GB/任务，故带宽约束对应 {au/size:g}×带宽 MW、配套约束对应 {au/av:g}×配套上限 MW；源侧当时原计划未逾期可迁处理功率约{source_limit:.2f} MW，节点10可削减负荷为{first.node_reducible_mw:g} MW。', '']
    row_high=metrics.loc[metrics.bandwidth_gb_h==band_max].sort_values('bid_cap_mw')
    examples=[]
    for cap,g in metrics.groupby('bid_cap_mw',sort=False):
        g=g.sort_values('bandwidth_gb_h');v=g.available_capacity_mw.to_numpy()
        idx=next((i for i in range(len(v)-1) if np.all(np.abs(v[i:]-v[-1])<=tol)),None)
        if idx is not None:
            at=g.iloc[idx];later=g.iloc[-1]
            examples.append(dict(报量及配套上限_MW=cap,已测容量平台起点_GB每小时=at.bandwidth_gb_h,
                平台容量_MW=at.available_capacity_mw,最高带宽时带宽余量_GB每小时=later.bandwidth_slack_gb_h,
                最高带宽时配套余量_MW=later.generator_slack_mw,
                节点可削减余量_MW=later.node_reducible_mw-later.available_capacity_mw))
    if examples:
        lines += ['各行从低带宽起逐渐增长，达到下表所列已测平台后继续增加带宽不再改变容量。平台起点指扫描中的首个稳定点；余量为容量LP的约束余量，不代表实际中标量。','',pd.DataFrame(examples).to_markdown(index=False,floatfmt='.2f'),'']
        exhausted=row_high[row_high.generator_slack_mw.abs()<=tol]
        if len(exhausted):
            lines += [f'在{band_max:g} GB/h的高带宽点，配套备用余量为零的报量上限包括{exhausted.bid_cap_mw.astype(float).tolist()} MW；这些点的带宽余量和节点余量如上表。带宽和配套余量同时为零时，二者同时达到约束边界；配套余量为零且带宽仍有余量时，继续增大带宽不能扩大容量。','']
        node_ties=row_high[(row_high.node_reducible_mw-row_high.available_capacity_mw).abs()<=tol]
        if len(node_ties):
            lines += [f'报量上限为{node_ties.bid_cap_mw.astype(float).tolist()} MW的高带宽格点同时达到节点可削减负荷边界；这些边界与配套容量可以同时紧约束，不能仅凭一个零余量断定唯一瓶颈。','']
    cost_pivot=metrics.pivot(index='bid_cap_mw',columns='bandwidth_gb_h',values='system_cost_yuan').sort_index().sort_index(axis=1)
    profit_pivot=metrics.pivot(index='bid_cap_mw',columns='bandwidth_gb_h',values='dco_profit_yuan').sort_index().sort_index(axis=1)
    lines += ['### 系统调度成本与数据中心净收益','',
        f'固定报量上限时，系统调度成本随带宽的变化为**{describe(np.diff(cost_pivot.to_numpy(),axis=1))}**；固定带宽时，随报量及配套上限的变化为**{describe(np.diff(cost_pivot.to_numpy(),axis=0))}**。净收益对应两方向分别为**{describe(np.diff(profit_pivot.to_numpy(),axis=1))}**和**{describe(np.diff(profit_pivot.to_numpy(),axis=0))}**。这是本次结果的逐格比较，不推定所有参数范围都如此；利润受到中标量、出清价格和分成比例共同影响。','']
    comparisons=[]
    for cap,g in metrics.groupby('bid_cap_mw',sort=False):
        g=g.sort_values('bandwidth_gb_h').reset_index(drop=True)
        for i in range(1,len(g)):
            delta=float(g.loc[i,'dco_profit_yuan']-g.loc[i-1,'dco_profit_yuan'])
            if delta < -tol:comparisons.append((delta,cap,g.iloc[i-1],g.iloc[i]))
    if not comparisons:
        lines += ['本次扫描未观察到随带宽增加而下降的相邻净收益点。','']
        return lines
    worst,cap,before,after=min(comparisons,key=lambda item:item[0])
    same=[c for delta,c,b,a in comparisons if abs(delta-worst)<=tol and
          abs(b.bandwidth_gb_h-before.bandwidth_gb_h)<=tol and abs(a.bandwidth_gb_h-after.bandwidth_gb_h)<=tol and c!=cap]
    d0=out/f'cap_{cap:g}'/f'bandwidth_{before.bandwidth_gb_h:g}'
    d1=out/f'cap_{cap:g}'/f'bandwidth_{after.bandwidth_gb_h:g}'
    s0=pd.read_csv(d0/'settlement.csv');s1=pd.read_csv(d1/'settlement.csv')
    q0=float(s0.awarded_mw.sum());q1=float(s1.awarded_mw.sum())
    price0=float(s0.clearing_price.iloc[0]);price1=float(s1.clearing_price.iloc[0]);dt=float(p['dt'])
    weight0=float((s0.awarded_mw*s0.phi_dco).sum());weight1=float((s1.awarded_mw*s1.phi_dco).sum())
    price_effect=(price1-price0)*weight0*dt
    quantity_mix_effect=price1*(weight1-weight0)*dt
    cost_effect=-float(s1.dco_bid_cost.sum()-s0.dco_bid_cost.sum())
    total_effect=price_effect+quantity_mix_effect+cost_effect
    actual=float(after.dco_profit_yuan-before.dco_profit_yuan)
    if abs(total_effect-actual)>tol:
        raise AssertionError('收益变化价格、容量与成本分解不能回算')
    pairs=pd.DataFrame([dict(带宽_GB每小时=r.bandwidth_gb_h,可申报容量_MW=r.available_capacity_mw,
        实际中标_MW=r.awarded_mw,出清价_元每MW小时=r.clearing_price,
        DCO分成收入_元=r.dco_gross_revenue_yuan,DCO报价成本_元=r.dco_bid_cost_yuan,
        DCO净收益_元=r.dco_profit_yuan,系统调度成本_元=r.system_cost_yuan) for r in (before,after)])
    lines += ['### 特殊情况：容量增加但数据中心净收益下降','',
        f'固定报量及配套上限为{cap:g} MW，在相邻已测带宽点{before.bandwidth_gb_h:g}→{after.bandwidth_gb_h:g} GB/h，出现本次最大净收益降幅。'+
        (f'相同降幅也出现在{[float(x) for x in same]} MW上限。' if same else '')+
        '该变化是否出现取决于报量上限能否开放新增档位及市场出清结果。','',pairs.to_markdown(index=False,floatfmt='.2f'),'']
    d_before=pd.read_csv(d0/'dispatch.csv').set_index('resource');d_after=pd.read_csv(d1/'dispatch.csv').set_index('resource')
    displaced=[]
    for resource in d_before.index.intersection(d_after.index):
        diff=float(d_after.loc[resource,'up_mw']-d_before.loc[resource,'up_mw'])
        if resource!='V10' and diff < -tol:displaced.append(f'{resource}的正备用减少{-diff:.2f} MW')
    if displaced:
        lines += [f'逐机组出清显示，V10中标由{q0:.2f}增加至{q1:.2f} MW，'+ '、'.join(displaced)+f'。相邻格点虚拟资源所在区域的正备用需求均为{after.area2_reserve_requirement_mw:.2f} MW，机组身份不变，新增虚拟备用替代了这些普通备用。','']
    last=s1[s1.awarded_mw>tol].iloc[-1]
    if abs(last.lambda_joint-price1)<=tol:
        lines += [f'后一格的第{int(last.segment)}档中标{last.awarded_mw:.2f} MW，其联合报价为{last.lambda_joint:.2f}元/(MW·h)，与求解器返回的区域备用需求约束对偶价格{price1:.2f}元/(MW·h)相等；前一格价格为{price0:.2f}元/(MW·h)。出清价为联合优化的边际值，退化时对偶可能不唯一，因此这是本次求解结果，不将其当作所有参数下唯一的价格规律。','']
    lines += [f'将DCO分成收入写为出清价×Σ(各档中标量×DCO分成比例)×时长，按“先改变价格、再改变各档中标量及分成组合”的次序分解：原中标组合的**价格效应为{price_effect:+.2f}元**，中标量及分成组合变化的**收入效应为{quantity_mix_effect:+.2f}元**，DCO报价成本变化对净收益的**影响为{cost_effect:+.2f}元**，合计{total_effect:+.2f}元，与净收益实际变化{actual:+.2f}元一致。该顺序是分解约定；分成比例也随档位变化，不能简单将总中标量乘同一个分成比例。','',
        f'本次仅计算离散带宽点，因此收益下降发生在{before.bandwidth_gb_h:g}与{after.bandwidth_gb_h:g} GB/h两个已测点之间；不能据此声称突变精确发生在3000 GB/h之后的某个未测数值。区域需求、资源报价、结算规则或价格对偶选择改变时，收益走势可能不同。逐点证据分别见 `{d0.relative_to(out)}/settlement.csv`、`{d1.relative_to(out)}/settlement.csv` 和同目录 `dispatch.csv`。','']
    return lines


def write_heatmap_report(result):
    out=result['output_dir'];metrics=result['metrics'];tol=result['config']['tolerance']
    lines=['# 2.1 带宽×报量上限：仿真说明与验算','',
        'alpha=0.01，s=1GB；同功率下任务数和处理率扩大100倍，每任务机会成本、风险和迁移能耗系数缩小100倍。相同MW服务的调度/报价等价性见unit_scaling_acceptance.csv。每任务1GB保持，故所需通信数据量扩大100倍，这是新通信情景假设。',
        '', '固定六台火电及S2身份，配套机组只有G2。报量上限及G2配套容量同步扫描10/20/30/40/50MW，GO每10MW报价150/160/180/200/220元/(MW·h)。11个带宽点×5个上限共55格；同一GO累计成本曲线按上限截断。',
        '', '物理容量由第二章容量LP计算；可申报容量再受报量上限及节点10可削减负荷约束，实际中标量由电能量和正负备用联合优化决定。V10支持动态档数。G2保留电能量、普通备用和偏差参与均为零，预留出力余量覆盖实际中标配套量。',
        '', '系统成本是电能量和正负备用报价采购成本；DCO净收益按式（97）从式（46）分成收入扣除实际中标DCO报价成本。价格为联合LP对备用需求约束的对偶，受需求、资源竞争和能量机会成本影响，收益不保证随容量上限单调。', '',
        '热力图使用离散格点等宽排列，标签为真实参数值；不意味着横轴等间隔。不插值、不平滑、不重新排序数值。']
    lines+=['']+_heatmap_conclusions(metrics,out,result['config'])
    summary=[]
    for cap,g in metrics.groupby('bid_cap_mw',sort=False):
        row=g.iloc[-1]
        keys=['available_capacity_mw','system_cost_yuan','dco_profit_yuan']
        stable=next((i for i in range(len(g)-1) if np.all(np.abs(g[keys].iloc[i:].to_numpy()-g[keys].iloc[-1].to_numpy())<=tol)),None)
        metric_plateaus={}
        for key in keys:
            index=next((i for i in range(len(g)-1) if np.all(np.abs(g[key].iloc[i:].to_numpy()-g[key].iloc[-1])<=tol)),None)
            metric_plateaus[key+'_plateau_gb_h']=g.iloc[index].bandwidth_gb_h if index is not None else np.nan
        summary.append(dict(bid_cap_mw=cap,plateau_from_tested_bandwidth_gb_h=g.iloc[stable].bandwidth_gb_h if stable is not None else np.nan,
            available_mw=row.available_capacity_mw,awarded_mw=row.awarded_mw,system_cost_yuan=row.system_cost_yuan,dco_profit_yuan=row.dco_profit_yuan,
            unawarded_available_mw=row.unawarded_available_mw,**metric_plateaus))
    summary=pd.DataFrame(summary);summary.to_csv(out/'plateau_summary.csv',index=False)
    shown=summary[['bid_cap_mw','available_capacity_mw_plateau_gb_h','system_cost_yuan_plateau_gb_h',
                   'dco_profit_yuan_plateau_gb_h','awarded_mw','system_cost_yuan','dco_profit_yuan']].rename(columns={
        'bid_cap_mw':'报量上限_MW','available_capacity_mw_plateau_gb_h':'容量平台_GB每小时',
        'system_cost_yuan_plateau_gb_h':'成本平台_GB每小时','dco_profit_yuan_plateau_gb_h':'收益平台_GB每小时',
        'awarded_mw':'最高带宽中标_MW','system_cost_yuan':'最高带宽成本_元','dco_profit_yuan':'最高带宽净收益_元'})
    lines+=['','## 高带宽结果与平台','',shown.to_markdown(index=False,floatfmt='.2f'),'',
        '平台仅指已测试点，检查各容量上限下的真实结果。metrics.csv记录物理容量、可申报容量、中标量、未中标容量、GO及带宽余量、机组出力和线路余量，不能把所有经济平台都归因于带宽或报量上限。', '',
        f'单任务理想传输时间范围为{metrics.ideal_task_transfer_seconds.min():.2f}～{metrics.ideal_task_transfer_seconds.max():.2f}秒，占1小时周期的{100*metrics.ideal_transfer_fraction_of_period.min():.4f}%～{100*metrics.ideal_transfer_fraction_of_period.max():.4f}%。这是任务独享所配置有效带宽时的估计，不含共享竞争、协议开销、排队和整批传输；流水迁移与计算并行仍是实验假设，不能仅由该数值证明忽略时延总是成立。', '',
        f'计算验收 {int(result["checks"].passed.sum())}/{len(result["checks"])}。展示性质 {int(result["targets"].passed.sum())}/{len(result["targets"])}，失败只保留真实结果，不强制单调。', '',
        '第二章：带宽非递减仍为计算检查，扫描内增长/平台归入experiment_targets.csv。机组10MW边界使用独立充足带宽例，不依赖主工况。原公式Markdown保持，新增文字为实验参数和执行说明。', '',
        'queued容量允许任务留队，不能单独作为未来截止保障容量。任务随机运行保留实际批次和年龄并验算守恒、处理能力及尾部清空；每格costs/admissions/risk、逐层运行、报价、结算、调度、九场景线路和LP均独立保存。部分档中标时，式（97）成本为报价成本，不等同于按实际中标量再次模拟的非线性增量成本。', '',
        '复现：在项目根目录使用ch3_gurobi内核完整运行【1030】总仿真至敏感性分析.ipynb。所有参数在首代码块，execution.json记录完整执行，figure_manifest.json给出图号。历史实验目录不覆盖。']
    high=metrics.loc[metrics.bandwidth_gb_h==metrics.bandwidth_gb_h.max()]
    high=high[['bid_cap_mw','available_capacity_mw','awarded_mw','clearing_price','dco_gross_revenue_yuan','dco_bid_cost_yuan','dco_profit_yuan']].rename(columns={
        'bid_cap_mw':'报量上限_MW','available_capacity_mw':'可申报_MW','awarded_mw':'中标_MW',
        'clearing_price':'出清价_元每MW小时','dco_gross_revenue_yuan':'DCO分成收入_元',
        'dco_bid_cost_yuan':'DCO报价成本_元','dco_profit_yuan':'DCO净收益_元'})
    lines+=['','## 实际中标与价格变化','',high.to_markdown(index=False,floatfmt='.2f'),'',
        '当虚拟备用供给足以覆盖区域需求时，边际资源和出清价会改变。因而即使可申报容量继续增大、系统成本继续下降，DCO按统一出清价取得的净收益也可能下降。上表和逐格settlement.csv用于区分数量效应、价格效应及成本变化，不能把容量增长直接等同于收益增长。']
    mapping=[('1—2','sΣy≤B；S=sΣyΔt','compute_max_reserve；simulate_policy','GB/h，GB'),
             ('7、9—15','功率逆映射和逐批次队列守恒；统一任务标定','load_inputs；simulate_policy','MW，任务，任务/h'),
             ('18—24','物理容量；G2配套容量随纵轴上限变化','compute_max_reserve','MW'),
             ('28—38','机会/风险/迁移成本，相邻累计成本差形成增量报价','compute_offer_curve；build_offers','元，元/(MW·h)'),
             ('46、97','按成本贡献分成；按实际中标档扣DCO报价成本','settle_dco','元'),
             ('第四章目标与容量约束','动态V10档数和上限；电能量/正负备用联合优化','add_recourse；compute_bandwidth_case','MW，元')]
    pd.DataFrame(mapping,columns=['formula_id','execution_relation','implementation','units']).to_csv(out/'formula_audit.csv',index=False)
    path=out/'仿真说明与验算.md';path.write_text('\n'.join(lines)+'\n',encoding='utf-8');return path
