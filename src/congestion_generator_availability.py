"""1103机组完整退出：复用区域共享备用LP，按服务区域结算。"""
from copy import deepcopy
from pathlib import Path
import hashlib
import json
import numpy as np
import pandas as pd
from . import congestion_clearing as market
from .ch4_congestion_integration import attach_offer, settle_virtual


def outage_config(config, removed):
    """退出在时段前发生：删除该机组的能量、备用、响应及正常爬坡约束。"""
    c = deepcopy(config)
    if removed:
        c['thermal'].remove(removed)
        paired = removed in c['reserve_resource_sets']['S2']['paired_thermal']
        for identities in c['reserve_resource_sets'].values():
            for key in ('ordinary_thermal', 'paired_thermal'):
                identities[key] = [g for g in identities[key] if g != removed]
        if paired:
            # 实验可交付规则：不更换配套机组，原联合体无法申报。
            c['reserve_resource_sets']['S2']['virtual'] = []
            c.pop('paired_support_ratio', None)
    return c


def compute_case(config, offer, removed, tolerance, price_step):
    """独立计算；只返回模型、原始表和验算，不写盘或画图。"""
    c = outage_config(config, removed)
    data = market.prepare(c)
    r = market.solve(data, 'S2')
    row = dict(removed=removed, solver_status=r['status'], feasible=r['status'] == 2,
               system_cost_yuan=np.nan, dco_profit_yuan=np.nan,
               dco_revenue_yuan=np.nan, dco_bid_cost_yuan=np.nan,
               v10_award_mw=np.nan, area2_up_price=np.nan,
               up_bid_capacity_mw=3*c['reserve_segment_mw']*len(c['reserve_resource_sets']['S2']['ordinary_thermal'])
               + (offer.increment_mw.sum() if c['reserve_resource_sets']['S2']['virtual'] else 0),
               up_requirement_mw=sum(data['requirements'][a, 'up'] for a in (1, 2)))
    if r['status'] != 2:
        if r['status'] not in (3, 4):
            raise RuntimeError(f'{removed}: unexpected solver status {r["status"]}')
        # 重建不可行模型以保留IIS证据；不把不可行收益填成零。
        model = market.new_model(data, 'outage_iis')
        energy = market.add_energy(model, data)
        rec = market.add_recourse(model, data, energy['p'], 'S2')
        if 'paired_support_ratio' in c:
            model.addConstr(energy['p']['G2']+c['paired_support_ratio']*rec['r']['V10', 'up']
                            <= c['thermal_max_mw'], name='supplement_paired_G2_headroom')
        model.Params.DualReductions = 0
        model.optimize()
        if model.Status != 3:
            model.dispose()
            raise RuntimeError('IIS重建未确认不可行')
        model.computeIIS()
        evidence = [dict(removed=removed, check='不可行状态及IIS证据', residual=0.,
                         passed=bool(model.Status == 3 and model.IISMinimal))]
        return dict(metrics=row, model=model, config=c, tables={}, checks=evidence)
    model = r['model']
    settlement, services = settle_virtual(data, r, offer)
    dispatch = pd.DataFrame([dict(resource=g, area=data['area'][g], energy_mw=r['p'].get(g, 0.),
        up_mw=r['r'].get((g, 'up'), 0.), down_mw=r['r'].get((g, 'down'), 0.))
        for g in config['thermal']+['V10']])
    segments = pd.DataFrame([dict(resource=g, direction=d, segment=k+1,
        price=c['reserve_prices'][g][k], awarded_mw=value)
        for (g, d, k), value in r['q'].items()])
    energy_segments = pd.DataFrame([dict(resource=g, segment=k+1,
        price=c['energy_prices'][g][k], awarded_mw=value) for (g,k),value in r['e'].items()])
    allocations = pd.DataFrame([dict(resource=g, service_area=a, direction=d, awarded_mw=v)
        for (g, a, d), v in r['allocation'].items()])
    scenarios, network, responses = market.scenarios(r)
    row.update(system_cost_yuan=r['objective'], energy_cost_yuan=r['energy_cost'],
        reserve_cost_yuan=r['reserve_cost'], dco_profit_yuan=float((settlement.dco_revenue-settlement.dco_bid_cost).sum()),
        dco_revenue_yuan=float(settlement.dco_revenue.sum()), dco_bid_cost_yuan=float(settlement.dco_bid_cost.sum()),
        v10_award_mw=r['r'].get(('V10', 'up'), 0.), area2_up_price=r['reserve_price'][2, 'up'])
    checks = []
    def check(name, residual):
        checks.append(dict(removed=removed, check=name, residual=float(residual), passed=bool(residual <= tolerance)))
    dt = c['dt_hours']
    check('连续LP最优', 0. if model.Status == 2 and model.NumIntVars == 0 else 1.)
    energy_cost = dt*sum(c['energy_prices'][g][k]*v for (g, k), v in r['e'].items())
    reserve_cost = dt*sum(c['reserve_prices'][g][k]*v for (g, d, k), v in r['q'].items())
    check('逐档成本回算', abs(energy_cost+reserve_cost-r['objective']))
    for key in ('balance_residual_mw', 'area_balance_residual_mw', 'angle_residual_mw',
                'capacity_violation_mw', 'generator_violation_mw'):
        check(key, scenarios[key].abs().max())
    check('九场景线路限额', max(0., -network.headroom_mw.min()))
    check('九场景断面限额', max(0., scenarios.actual_tie_mw.max()-c['section_bounds_mw'][1],
                                 c['section_bounds_mw'][0]-scenarios.actual_tie_mw.min()))
    check('九场景完整性', abs(scenarios.scenario.nunique()-9))
    for (a, d), demand in data['requirements'].items():
        check(f'区域{a}_{d}需求', max(0., demand-sum(v for (g, b, s), v in r['allocation'].items() if b == a and s == d)))
    for g in c['thermal']:
        check(g+'_爬坡', max(0., abs(r['p'][g]-c['initial_power_mw'][g])-c['ramp_mw']))
    for (g, d), amount in r['r'].items():
        check(f'{g}_{d}_分配守恒', abs(sum(r['allocation'][g, a, d] for a in (1, 2))-amount))
    if removed:
        check('退出机组全部交易与响应为零', max(abs(r['p'].get(removed, 0.)),
            max([abs(v) for (g, a, s), v in r['chi'].items() if g == removed]+[0.]),
            max([abs(v) for (g, d), v in r['r'].items() if g == removed]+[0.])))
        check('退出机组变量及正常爬坡约束已移除', 0. if
              model.getVarByName(f'P[{removed}]') is None and
              model.getConstrByName(f'eq9_ramp_down_{removed}') is None else 1.)
    if removed == 'G2':
        check('配套退出同步关闭V10', abs(row['v10_award_mw']))
    if 'paired_support_ratio' in c:
        check('配套机组可用空间', max(0., r['p']['G2']+c['paired_support_ratio']*row['v10_award_mw']-c['thermal_max_mw']))
    check('分成收入守恒', abs(settlement.dco_revenue.sum()+settlement.go_revenue.sum()-services.payment.sum()))
    check('DCO利润回算', abs(row['dco_profit_yuan']-(row['dco_revenue_yuan']-row['dco_bid_cost_yuan'])))
    # 双向微扰确认容量饱和与价格退化；不可行右扰动保留为NaN。
    audits = []
    for a in (1, 2):
        for direction, sign in (('left', -1), ('right', 1)):
            alt = deepcopy(c)
            alt['reserve_requirement_fraction'][str(a)]['up'] += sign*price_step/c['wind_forecast_mw'][str(a)]
            z = market.solve(market.prepare(alt), 'S2')
            if z['status'] not in (2, 3, 4):
                raise RuntimeError(f'价格微扰异常状态：{z["status"]}')
            derivative = (z['objective']-r['objective'])/(sign*price_step*dt) if z['status'] == 2 else np.nan
            audits.append(dict(area=a, side=direction, status=z['status'], derivative=derivative, dual=r['reserve_price'][a, 'up']))
            if z['status'] == 2:
                # 凸值函数：左导数 <= 对偶 <= 右导数。
                gap = derivative-r['reserve_price'][a, 'up'] if sign < 0 else r['reserve_price'][a, 'up']-derivative
                check(f'区域{a}_{direction}_对偶次梯度', max(0., gap))
                z['model'].dispose()
    return dict(metrics=row, model=model, config=c, checks=checks,
        tables=dict(dispatch=dispatch, reserve_segments=segments, allocations=allocations,
            energy_segments=energy_segments,
            settlement=settlement, service_settlement=services, scenarios=scenarios,
            network=network, responses=responses, price_audit=pd.DataFrame(audits)))


def run_availability(clearing, chapter3, config, root):
    out = Path(root)/config['output_dir']; out.mkdir(parents=True, exist_ok=True)
    c, offer = attach_offer(clearing, chapter3)
    c['paired_support_ratio'] = chapter3['parameters']['alpha'][1]/chapter3['parameters']['alpha'][0]
    # 使用相同单纯形算法选取可重复的LP对偶；不更改目标或约束。
    c['full_solver_options'] = {}
    c['solver_options']['Method'] = 1
    ordinary = c['reserve_resource_sets']['S2']['ordinary_thermal']
    region1 = [g for g in ordinary if c['resource_bus'][g] in (1, 2, 3, 4, 5, 7, 8)]
    order = sorted(region1, key=lambda g: (c['reserve_prices'][g], int(g[1:])))
    rows=[]; checks=[]
    scopes = ['confirmed_parameters']
    for scope in scopes:
        fixed = deepcopy(c)
        for removed in ['']+order+config['diagnostic_generators']:
            case = compute_case(fixed, offer, removed, config['tolerance'], config['price_step_mw'])
            directory = out/scope/(removed or 'baseline'); directory.mkdir(parents=True, exist_ok=True)
            try:
                (directory/'parameters.json').write_text(json.dumps(case['config'], ensure_ascii=False, indent=2)+'\n')
                case['model'].write(str(directory/'model.lp'))
                if not case['metrics']['feasible']:
                    case['model'].write(str(directory/'iis.ilp'))
                for name, table in case['tables'].items(): table.to_csv(directory/f'{name}.csv', index=False)
                rows.append(dict(scope=scope, **case['metrics']))
                checks.extend(dict(scope=scope, **item) for item in case['checks'])
                print(scope, removed or '未剔除', case['metrics']['solver_status'],
                      case['metrics']['system_cost_yuan'], case['metrics']['dco_profit_yuan'], flush=True)
            finally:
                case['model'].dispose()
    metrics = pd.DataFrame(rows); checks = pd.DataFrame(checks)
    metrics.to_csv(out/'metrics.csv', index=False); checks.to_csv(out/'acceptance.csv', index=False)
    offer.to_csv(out/'input_offer.csv', index=False)
    (out/'scan_config.json').write_text(json.dumps(config, ensure_ascii=False, indent=2)+'\n')
    (out/'run_manifest.json').write_text(json.dumps(dict(code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        config_sha256=hashlib.sha256(json.dumps(c, sort_keys=True).encode()).hexdigest(),
        solver_version=market.gp.gurobi.version(),
        all_calculation_passed=bool(checks.passed.all()), independent_outages=True), indent=2)+'\n')
    if not checks.passed.all(): raise AssertionError(checks.query('not passed').to_string(index=False))
    return dict(output_dir=out, metrics=metrics, checks=checks, order=order, config=config)


def plot_availability(result, scope='confirmed_parameters'):
    import matplotlib.pyplot as plt
    plt.rcParams['font.sans-serif']=['Arial Unicode MS', 'DejaVu Sans']
    plt.rcParams['axes.unicode_minus']=False
    m=result['metrics']; order=['']+result['order']
    table=m[m.scope==scope].set_index('removed').loc[order].reset_index()
    fig, left=plt.subplots(figsize=(10, 5.6)); right=left.twinx()
    x=np.arange(len(table)); lines=[]
    for axis, field, label, color, marker in [(left,'system_cost_yuan','系统出清成本','#245B83','o-'),
            (right,'dco_profit_yuan','数据中心净收益','#CC6633','s--')]:
        values=table[field]
        lines+=axis.plot(x,values,marker,color=color,linewidth=2,label=label)
        axis.set_ylabel(label+' / 元',color=color)
        axis.ticklabel_format(axis='y',style='plain',useOffset=False)
        if values.notna().any():
            low,high=values.min(),values.max(); pad=max((high-low)*.25,abs(high)*.03,1.)
            axis.set_ylim(low-pad,high+pad)
        for i,value in enumerate(values):
            if pd.notna(value):axis.annotate(f'{value:,.2f}',(i,value),xytext=(0,12 if axis is left else -20),
                textcoords='offset points',ha='center',color=color,fontsize=10)
    left.set_xticks(x,['未剔除']+[g for g in result['order']])
    left.set_xlabel('任务迁入区域1的备用机组编号（按备用报价由低到高，分别独立退出）')
    for i,ok in enumerate(table.feasible):
        if not ok:left.text(i,.45,'不可行',ha='center',transform=left.get_xaxis_transform(),color='#A33333')
    left.grid(axis='y',alpha=.25)
    left.set_title('图15  方案2：区域1机组退出电能量与备用交易',pad=38)
    left.legend(lines,[line.get_label() for line in lines],loc='lower center',bbox_to_anchor=(.5,1.02),ncol=2,frameon=False)
    fig.text(.5,.015,'各点相对同一S2基准单独退出；G2配套机组及区域2退出另存诊断。',ha='center',fontsize=10)
    fig.tight_layout(rect=(0,.045,1,1))
    files=[]
    for suffix in ('png','pdf'):
        path=result['output_dir']/f'figure_15_generator_availability.{suffix}'
        fig.savefig(path,dpi=180,bbox_inches='tight');files.append(str(path))
    plt.close(fig)
    table.to_csv(result['output_dir']/'figure_15_data.csv',index=False)
    manifest=[dict(number=15,scope=scope,files=files,independent_outages=True)]
    (result['output_dir']/'figure_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    return manifest


def write_report(result, clearing):
    """所有数值、趋势和结论由本次原始表生成，下次运行可完整复现。"""
    out=result['output_dir']; m=result['metrics'].set_index('removed'); b=m.loc['']
    selected=m.loc[['']+result['order']].copy()
    selected['cost_change_yuan']=selected.system_cost_yuan-b.system_cost_yuan
    selected['profit_change_yuan']=selected.dco_profit_yuan-b.dco_profit_yuan
    selected.index=['未剔除']+result['order']
    selected[['system_cost_yuan','dco_profit_yuan','cost_change_yuan','profit_change_yuan']].to_csv(out/'comparison.csv')
    targets=pd.DataFrame([
        dict(target='区域1各退出情景成本高于基准',passed=bool((selected.cost_change_yuan.iloc[1:]>0).all())),
        dict(target='区域1各退出情景DCO收益低于基准（原预期）',passed=bool((selected.profit_change_yuan.iloc[1:]<0).all())),
        dict(target='按报价从低到高分别退出时成本非递减（原预期）',passed=bool((selected.system_cost_yuan.iloc[1:].diff().dropna()>=-result['config']['tolerance']).all())),
        dict(target='G2退出后虚拟备用不可申报',passed=bool(m.loc['G2','v10_award_mw']==0)),
        dict(target='区域2两台机组分别退出不可行',passed=bool((~m.loc[['G6','G9'],'feasible']).all())),
    ])
    targets.to_csv(out/'experiment_targets.csv',index=False)
    parameters=[]
    for a in (1,2):
        lo,hi=clearing['wind_error_bounds_mw'][str(a)]
        f=clearing['wind_forecast_mw'][str(a)]
        parameters.append(dict(area=a,error_lower_mw=lo,error_upper_mw=hi,
            up_requirement_mw=f*clearing['reserve_requirement_fraction'][str(a)]['up'],
            down_requirement_mw=f*clearing['reserve_requirement_fraction'][str(a)]['down']))
    pd.DataFrame(parameters).to_csv(out/'area_parameters.csv',index=False)
    mapping=pd.DataFrame([
        ('48、分段报价','成本为能量与正负备用中标段量×报价×时长，不是结算支付','market.add_energy/add_recourse','逐档成本回算'),
        ('49、56、63—79','基准风电取预测值；调用潮流用误差及实际响应，含区域和偏差方向索引','market.add_energy/add_recourse/scenarios','九个误差端点独立平衡、相角及线路残差'),
        ('58—62及执行适配','区域采购允许资源跨服务区域分配，分配和等于资源容量；按需求行Pi/时长定价','market.add_recourse','需求、分配守恒及双向价格微扰'),
        ('50—55及退出调度规则','时段前退出机组从能量、备用、响应集合移除；其他机组仍受容量及爬坡约束','outage_config/market.prepare','退出变量及下爬坡约束消失'),
        ('配套可交付补充规则','G2出力与配套支撑共享容量；G2退出则关闭V10，不自动换配套','outage_config/market.solve','配套空间及G2退出V10中标为零'),
        ('39、44、46、97结算','按服务区域结算收入，按实际中标档位和DCO/GO成本贡献分成，再扣DCO报价成本','settle_virtual','分成收入守恒、利润回算'),
        ('80—90','沿用已同步的Benders理论说明，本实验逐点直接解完整LP，关闭重复Benders迭代','market.solve','连续LP最优及九场景验算'),
    ],columns=['formula','execution_relation','implementation','verification'])
    mapping.to_csv(out/'formula_audit.csv',index=False)
    base_dir=out/'confirmed_parameters'/'baseline'
    dispatch=pd.read_csv(base_dir/'dispatch.csv')
    settlements={g:pd.read_csv(out/'confirmed_parameters'/(g or 'baseline')/'settlement.csv') for g in ['']+result['order']}
    decompositions=[]
    s0=settlements[''];w0=float((s0.phi_dco*s0.awarded_mw).sum());dt=clearing['dt_hours']
    p0=float(s0.effective_clearing_price.iloc[0])
    for g in result['order']:
        s1=settlements[g];w1=float((s1.phi_dco*s1.awarded_mw).sum());p1=float(s1.effective_clearing_price.iloc[0])
        price_effect=(p1-p0)*w0*dt
        mix_effect=p1*(w1-w0)*dt
        cost_effect=-(s1.dco_bid_cost.sum()-s0.dco_bid_cost.sum())
        delta=float(m.loc[g,'dco_profit_yuan']-b.dco_profit_yuan)
        if abs(price_effect+mix_effect+cost_effect-delta)>result['config']['tolerance']:
            raise AssertionError('收益分解未闭合')
        decompositions.append(dict(removed=g,old_effective_price=p0,new_effective_price=p1,
            price_effect_yuan=price_effect,mix_effect_yuan=mix_effect,cost_effect_yuan=cost_effect,
            profit_change_yuan=delta))
    decomposition=pd.DataFrame(decompositions);decomposition.to_csv(out/'profit_decomposition.csv',index=False)
    change=pd.DataFrame([dict(area=a,kind=kind,source=before,confirmed=after)
        for a in (1,2) for kind,before,after in [
            ('error_lower_mw',result['config']['source_error_bounds'][str(a)][0],clearing['wind_error_bounds_mw'][str(a)][0]),
            ('error_upper_mw',result['config']['source_error_bounds'][str(a)][1],clearing['wind_error_bounds_mw'][str(a)][1]),
            ('up_requirement_mw',result['config']['source_requirement_mw'][str(a)]['up'],parameters[a-1]['up_requirement_mw']),
            ('down_requirement_mw',result['config']['source_requirement_mw'][str(a)]['down'],parameters[a-1]['down_requirement_mw'])]])
    change.to_csv(out/'parameter_changes.csv',index=False)
    lines=['# 机组可用性：修改记录与仿真验算','',
        '入口：`【1103加入阻塞】总仿真至敏感性分析6.2.3.ipynb`。模型、任务链和第三章真实queued报价同步自1102成本优选本；参数采用用户确认表。只输出图15。',
        '', '## 固定参数与口径','',pd.DataFrame(parameters).to_markdown(index=False,floatfmt='.4f'),'',
        '单位为MW，结算时长1小时。两区正备用需求合计150 MW、负备用合计14.4578 MW。其余负荷、风电预测、报价、档宽、初始出力、爬坡和网络限额保持1102值；主消融源本与6.2.1&2参考本未修改。',
        '',change.to_markdown(index=False,floatfmt='.6f'),'',
        'G3、G1、G8按各档备用报价由低到高排列，分别单独退出，横轴不是累计剔除。退出在时段前发生，能量、备用、参与系数均移除，不再施加其正常下爬坡；其他机组约束保留。G2配套身份不自动转移。',
        '', '## 图15与实际结果','',
        selected[['system_cost_yuan','dco_profit_yuan','cost_change_yuan','profit_change_yuan']].to_markdown(floatfmt='.2f'),'',
        f'三种区域1退出情景相对基准的成本增量分别为'+ '、'.join(f'{g}：{selected.loc[g,"cost_change_yuan"]:.2f}元' for g in result['order'])+'。因此成本均高于未剔除基准，但横轴依次剔除更高报价机组时成本并非递增，低报价G3退出的影响最大。',
        '', '基准逐资源中标与出力：','',dispatch.to_markdown(index=False,floatfmt='.4f'),'',
        '基准G1、G3、G8均中标正备用；G2作为配套火电不参加普通备用。不能将G1/G8描述为未中标备用，不能将三点独立退出解释为先后累计退出。G3退出同时损失低价能量和负备用能力，需结合dispatch.csv及reserve_segments.csv解读替代。',
        '', '## 收益变化与价格边界','',decomposition.to_markdown(index=False,floatfmt='.4f'),'',
        '按“先改变价格、再改变中标及分成组合、最后改变成本”的约定分解，三项严格还原收益差。V10各情景仍中标30 MW，其DCO报价成本及分成组合不变，收益增加来自所选对偶结算价格上升。不能据此声称资源退出必然降低数据中心收益。',
        '', '所有情景统一使用Method=1单纯形、相同容差与单线程，关闭1102主本的无交叉barrier选项。退化LP的对偶不保证唯一，本图收益为该固定求解口径的结果。基准左右增量成本也可能不同；普通机组退出后总正备用能力等于需求150 MW，右向增加0.001 MW需求不可行，不将其写成零导数或有限边际成本。逐区域、逐方向原始状态见price_audit.csv；图中收益不能解释为所有合法对偶下的唯一支付。',
        '', '## 配套机组及区域2诊断','',
        m.loc[['G2','G6','G9'],['solver_status','feasible','system_cost_yuan','dco_profit_yuan','v10_award_mw']].to_markdown(floatfmt='.2f'),'',
        'G2退出后V10无法申报、收益归零，但系统仍可行。因此“配套机组不能退出”准确含义是：维持原联合体服务需要该配套机组可用，不能扩展为整个系统必然不可行。G6/G9分别退出不可行；保留模型及iis.ilp作证据，不将不可行成本和收益填零，不在图15展示。G6的IIS涉及能量平衡、响应容量覆盖及5—6调用后线路约束；G9的IIS包含三条联络线的基准潮流限额。不可行与网络输送和响应可交付性有关，不能仅归为该区本地备用不足。',
        '', '## 公式适配与旧代码变化','',mapping.to_markdown(index=False),'',
        '第四章理论Markdown同步1102源本，原式中基准/实际风电、区域共享采购及潮流的执行适配以本表和新版公共计算模块为准。无固定断面交换计划，采用逐线路双向限额和独立断面上下限；调用潮流加入实际误差和响应，不加入全量备用。',
        '', '旧版内嵌LP、读取旧模型文件的退出流程、带宽/任务到达/风险扫描以及主实验图1—14已停止执行。保留任务链构造真实报价及守恒、CVaR和非预见性检查。公共出清和结算模块未修改，只有本实验入口启用完整退出。',
        '', '## 验收与文件','',
        f'市场计算验收通过{int(result["checks"].passed.sum())}/{len(result["checks"])}，见acceptance.csv；任务链验算在ch3/acceptance.csv。下表为展示目标，失败项与计算验收分开保留：','',
        targets.to_markdown(index=False),'',
        '图15：figure_15_generator_availability.png/pdf；数值：figure_15_data.csv、metrics.csv、comparison.csv；固定参数：scan_config.json、area_parameters.csv、各情景parameters.json；来源与代码哈希：sync_provenance.json、run_manifest.json；原始调度、能量及备用分档、服务区域分配、响应、九场景与价格微扰均在confirmed_parameters/<情景>/目录。独立落盘验算见independent_acceptance.csv及verification.json，可用 tools/verify_congestion_generator_availability.py 复核。',
        '', '本实验为单时段DC电网出清，任务与恢复成本通过第三章报价接入，不推断多时段恢复、交流安全或退出后的其他结算机制。']
    path=out/'修改记录与仿真验算.md';path.write_text('\n'.join(lines)+'\n')
    return path
