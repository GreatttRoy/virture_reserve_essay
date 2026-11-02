"""6.2.3：逐台独立退出备用；复用笔记本LP，不改变其全局参数。"""
import copy
import hashlib
import json
from pathlib import Path
from types import FunctionType

import numpy as np
import pandas as pd
from gurobipy import GRB

from src.ch3_simulation import build_offers, generator_cost
from src.ch4_integration import select_reserve_sets, settle_dco, network_diagnostics


def case_inputs(ns, chapter3, config, scheme, removed):
    settings = copy.deepcopy(ns['CH4_CONFIG'])
    identities = settings['reserve_resource_sets'][scheme]
    paired = identities['paired_thermal'][:]
    replacement = ''
    if removed in paired:
        reference = np.asarray(settings['paired_go_curve'])[:, 1]
        candidates = [g for g in ns['THERMAL'] if ns['AREA'][g] == config['receiving_area'] and g != removed]
        replacement = min(candidates, key=lambda g: (float(np.mean(np.abs(
            np.asarray(ns['RESERVE_PRICE'][g])-reference))), int(g[1:]))) if candidates else ''
        paired = [replacement] if replacement else []
    identities['paired_thermal'] = paired
    identities['energy_only_thermal'] = [removed] if removed else []
    identities['ordinary_thermal'] = [g for g in ns['THERMAL'] if g != removed and g not in paired]
    chosen = select_reserve_sets(settings, scheme, ns['THERMAL'], ns['VIRTUAL'], ns['AREA'])
    mode = settings['offer_mode']
    offer = chapter3['offers'].query('mode == @mode').copy().reset_index(drop=True)
    p = copy.deepcopy(chapter3['parameters'])
    if scheme == 'S2' and replacement:
        # 对应式(27)、(34)—(38)：仅GO曲线改变，DCO调度及成本不变。
        p['generator_curve'] = [[10., float(price)] for price in ns['RESERVE_PRICE'][replacement]]
        costs = chapter3['costs'].copy()
        costs['generator_cost'] = [generator_cost(p, r.reserve_mw*p['alpha'][1]/p['alpha'][0])
                                   for r in costs.itertuples()]
        costs['total_cost'] = costs.dco_cost + costs.generator_cost
        offer = build_offers(p, costs).query('mode == @mode').reset_index(drop=True)
    return settings, chosen, offer, p, replacement


def compute_case(ns, chapter3, config, scheme, removed=''):
    settings, chosen, offer, p, replacement = case_inputs(ns, chapter3, config, scheme, removed)
    # 函数使用独立globals副本，避免临时修改notebook配置或函数的共享globals。
    context = dict(ns)
    context['CH4_CONFIG'] = settings
    context['reserve_sets'] = lambda switch: select_reserve_sets(
        settings, f'S{switch+1}', ns['THERMAL'], ns['VIRTUAL'], ns['AREA'])
    for name in ('base_flows', 'add_energy', 'add_recourse'):
        original = ns[name]
        context[name] = FunctionType(original.__code__, context, name, original.__defaults__, original.__closure__)
    model = ns['new_model'](f'{scheme}_without_{removed or "none"}')
    try:
        power, energy, energy_cost = context['add_energy'](model)
        rec = context['add_recourse'](model, power, int(scheme[1:])-1, virtual_offer=offer)
        paired = chosen['paired_thermal']
        ratio = p['alpha'][1]/p['alpha'][0]
        if scheme == 'S2':
            if not paired:
                rec['r']['V10','up'].UB = 0
            else:
                # 实验可交付规则：配套支撑与基准发电共用同一出力上限。
                model.addConstr(power[paired[0]]+ratio*rec['r']['V10','up'] <= 500,
                                name=f'availability_paired_headroom_{paired[0]}')
                model.addConstr(ratio*rec['r']['V10','up'] <= sum(w for w,_ in p['generator_curve']),
                                name='availability_paired_capacity')
        model.setObjective(energy_cost+rec['cost'], GRB.MINIMIZE)
        model.optimize()
        metrics = dict(scheme=scheme, removed=removed, removed_area=ns['AREA'].get(removed,0),
                       paired=','.join(paired), replacement=replacement, solver_status=int(model.Status),
                       feasible=model.Status == GRB.OPTIMAL,
                       system_cost_yuan=np.nan, energy_cost_yuan=np.nan, up_reserve_cost_yuan=np.nan,
                       down_reserve_cost_yuan=np.nan, dco_profit_yuan=np.nan, dco_revenue_yuan=np.nan,
                       dco_bid_cost_yuan=np.nan, awarded_mw=np.nan, area2_up_price=np.nan,
                       balance_price_yuan_mwh=np.nan)
        metrics['area2_down_requirement_mw'] = ns['DEMAND'][2]
        metrics['area2_available_down_bid_mw'] = sum(
            sum(rec['segment_widths'][g]) for g in chosen['ordinary_thermal'] if ns['AREA'][g]==2)
        result = dict(model=model, p=power, e=energy, energy_cost=energy_cost,
                      reserve_sets=chosen, **rec)
        payload = dict(metrics=metrics, model=model, offer=offer, identities=chosen, parameters=p)
        if not metrics['feasible']:
            if model.Status not in (GRB.INFEASIBLE, GRB.INF_OR_UNBD):
                raise RuntimeError(f'{scheme}/{removed}: solver status {model.Status}')
            return payload
        tol = config['tolerance']
        dispatch = pd.DataFrame([dict(resource=g, energy_participant=g in ns['THERMAL'],
            energy_mw=power[g].X if g in power else 0., up_mw=rec['r'][g,'up'].X,
            down_mw=rec['r'][g,'down'].X, deficit_share=rec['tau'][g,'-'].X,
            surplus_share=rec['tau'][g,'+'].X) for g in ns['RESOURCES']])
        segments = pd.DataFrame([dict(resource=g,direction=d,segment=k+1,width_mw=rec['segment_widths'][g][k],
            price=rec['segment_prices'][g][k],award_mw=v.X) for (g,d,k),v in rec['q'].items()])
        segments['cost_yuan'] = segments.price*segments.award_mw*ns['DT']
        settlement = settle_dco(offer,result,ns['AREA']['V10'],p['dt'])
        prices = pd.DataFrame([dict(area=a,direction=d,price_yuan_mwh=c.Pi/ns['DT'],
            requirement_mw=ns['DEMAND'][a], slack_mw=-c.Slack) for (a,d),c in rec['requirements'].items()])
        network = network_diagnostics(ns,{scheme:result})
        revenue, bid_cost = settlement.dco_revenue.sum(), settlement.dco_bid_cost.sum()
        metrics.update(system_cost_yuan=model.ObjVal,energy_cost_yuan=energy_cost.getValue(),
            up_reserve_cost_yuan=segments.loc[segments.direction=='up','cost_yuan'].sum(),
            down_reserve_cost_yuan=segments.loc[segments.direction=='down','cost_yuan'].sum(),
            dco_profit_yuan=revenue-bid_cost if scheme=='S2' else config['s1_dr_net_yuan'],
            dco_revenue_yuan=revenue if scheme=='S2' else config['s1_dr_gross_yuan'],
            dco_bid_cost_yuan=bid_cost if scheme=='S2' else np.nan, awarded_mw=settlement.awarded_mw.sum(),
            area2_up_price=float(rec['requirements'][2,'up'].Pi/ns['DT']),
            balance_price_yuan_mwh=model.getConstrByName('eq2_balance').Pi/ns['DT'],
            paired_headroom_mw=500-power[paired[0]].X-ratio*settlement.awarded_mw.sum() if paired else np.nan,
            min_network_headroom_mw=network.headroom_mw.min())
        checks=[]
        def check(name, passed, value):
            checks.append(dict(check=name,passed=bool(passed),value=str(value),scheme=scheme,removed=removed))
        check('线性LP最优',model.Status==GRB.OPTIMAL and model.NumIntVars==0,model.Status)
        check('成本独立回算',abs(model.ObjVal-energy_cost.getValue()-segments.cost_yuan.sum())<=tol,model.ObjVal)
        independent_energy = ns['DT']*sum(ns['ENERGY_PRICE'][g][k]*v.X for (g,k),v in energy.items())
        check('电能量成本逐档回算',abs(independent_energy-metrics['energy_cost_yuan'])<=tol,independent_energy)
        check('基准电能量平衡',abs(sum(v.X for v in power.values())+ns['WIND'].sum()-ns['LOAD'].sum())<=tol,'式2')
        check('火电出力与爬坡',all(-tol<=v.X<=500+tol and abs(v.X-ns['P0'][g])<=100+tol
                               for g,v in power.items()),'全部火电仍受原约束')
        for a in (1,2):
            for sigma in ns['SIGNS']:
                total=sum(rec['tau'][g,sigma].X for g in chosen['members'][a])
                check(f'区域{a}方向{sigma}响应平衡',abs(total-1)<=tol,total)
        check('区域备用需求',prices.slack_mw.min()>=-tol,prices.slack_mw.min())
        check('九场景线路安全',network.headroom_mw.min()>=-tol,network.headroom_mw.min())
        check('九场景均覆盖',network.scenario.nunique()==len(ns['SCENARIOS']),network.scenario.nunique())
        check('联合报价回算',np.allclose(offer.lambda_joint,offer.lambda_dco+offer.lambda_go+offer.lambda_profit,atol=tol,rtol=0),'式38')
        check('分成收入守恒',np.allclose(settlement.dco_revenue+settlement.go_revenue,settlement.consortium_revenue,atol=tol,rtol=0),'式46')
        inactive = dispatch[~dispatch.resource.isin(chosen['eligible'])]
        check('退出与非普通身份备用响应为零',inactive[['up_mw','down_mw','deficit_share','surplus_share']].abs().to_numpy().max()<=tol,inactive.resource.tolist())
        check('全部火电保留电能量变量',set(power)==set(ns['THERMAL']),list(power))
        if removed:
            check('仅单台退出',chosen['energy_only_thermal']==[removed],chosen['energy_only_thermal'])
        if scheme=='S2' and paired:
            check('配套出力余量',metrics['paired_headroom_mw']>=-tol,metrics['paired_headroom_mw'])
            check('配套容量',ratio*metrics['awarded_mw']<=sum(w for w,_ in p['generator_curve'])+tol,metrics['awarded_mw'])
            check('GO使用当前配套报价',np.allclose(offer.lambda_go,np.asarray(p['generator_curve'])[:,1]*ratio,atol=tol,rtol=0),offer.lambda_go.tolist())
        return dict(**payload,dispatch=dispatch,segments=segments,settlement=settlement,
                    prices=prices,network=network,checks=pd.DataFrame(checks))
    except Exception:
        model.dispose()
        raise


def run_generator_availability(ns, chapter3, config):
    config=copy.deepcopy(config)
    finance=ns['CH4_RESULT']['finance'].set_index('scheme')
    config.update(s1_dr_net_yuan=float(finance.loc['S1','net_income']),
                  s1_dr_gross_yuan=float(finance.loc['S1','gross_income']))
    out=Path(ns['ROOT'])/config['output_dir'];out.mkdir(parents=True,exist_ok=True)
    orders={a:sorted([g for g in ns['THERMAL'] if ns['AREA'][g]==a],
                    key=lambda g:(float(np.mean(ns['RESERVE_PRICE'][g])),int(g[1:]))) for a in (1,2)}
    fixed=dict(config=config,orders=orders,grid_input_hash=ns['INPUT_HASH'],parameters=chapter3['parameters'],
               forecast_sha256=hashlib.sha256(chapter3['forecast'].tobytes()).hexdigest(),
               samples_sha256=hashlib.sha256(chapter3['samples'].tobytes()).hexdigest(),
               reserve_prices=ns['RESERVE_PRICE'],resource_sets=ns['CH4_CONFIG']['reserve_resource_sets'],
               code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (out/'fixed_inputs.json').write_text(json.dumps(fixed,ensure_ascii=False,indent=2)+'\n')
    pd.DataFrame([
        dict(formula_id='22 / 实验配套可交付规则',execution_relation='配套支撑容量不超申报；配套基准出力+支撑<=500MW',
             authority='原容量约束与用户确认的配套余量规则',implementation='compute_case',verification='配套容量与出力余量'),
        dict(formula_id='34—38',execution_relation='DCO相邻成本差不变；GO按替代机组自身曲线重建；联合价=DCO+GO+固定利润',
             authority='原式及用户确认的替换报价',implementation='case_inputs / build_offers',verification='联合报价与GO逐档回算'),
        dict(formula_id='46 / 97',execution_relation='按实际中标与成本贡献分成；净收益=分成收入-中标DCO报价成本',
             authority='原式',implementation='settle_dco / compute_case',verification='分成守恒与相邻收益归因'),
        dict(formula_id='实验身份规则',execution_relation='每点独立单台退出普通/配套备用，仍保留电能量；替代配套不参与普通备用',
             authority='用户确认',implementation='case_inputs / select_reserve_sets',verification='单台退出、输入不变与身份互斥'),
    ]).to_csv(out/'formula_audit.csv',index=False)
    rows=[];checks=[]
    for removed in config.get('case_removals', ['']+orders[1]+orders[2]):
        for scheme in ('S1','S2'):
            case=compute_case(ns,chapter3,config,scheme,removed)
            directory=out/(removed or 'baseline')/scheme;directory.mkdir(parents=True,exist_ok=True)
            model=case['model']
            try:
                model.write(str(directory/'model.lp'))
                (directory/'inputs.json').write_text(json.dumps(dict(identities=case['identities'],parameters=case['parameters']),ensure_ascii=False,indent=2)+'\n')
                case['offer'].to_csv(directory/'offer.csv',index=False)
                if case['metrics']['feasible']:
                    for field in ('dispatch','segments','settlement','prices','network','checks'):
                        case[field].to_csv(directory/f'{field}.csv',index=False)
                    checks.append(case['checks'])
                else:
                    model.Params.DualReductions=0;model.optimize()
                    case['metrics']['solver_status']=int(model.Status)
                    if model.Status==GRB.INFEASIBLE:
                        model.computeIIS();model.write(str(directory/'iis.ilp'))
                    else:
                        raise RuntimeError(f'{scheme}/{removed}未确认不可行，status={model.Status}')
                rows.append(case['metrics'])
                print(f'6.2.3 {scheme} 剔除{removed or "无"}: {case["metrics"]}',flush=True)
            finally:
                model.dispose()
    metrics=pd.DataFrame(rows)
    baseline=[]
    for scheme in ('S1','S2'):
        new=metrics[(metrics.removed=='')&(metrics.scheme==scheme)].iloc[0]
        old=ns['FULL'][scheme]['model'].ObjVal
        baseline.append(dict(scheme=scheme,old_system_cost=old,new_system_cost=new.system_cost_yuan,
            cost_difference=new.system_cost_yuan-old,old_profit=float(finance.loc[scheme,'net_income']),
            new_profit=new.dco_profit_yuan,profit_difference=new.dco_profit_yuan-float(finance.loc[scheme,'net_income'])))
    baseline=pd.DataFrame(baseline)
    checks=pd.concat(checks,ignore_index=True)
    metrics.to_csv(out/'metrics.csv',index=False);checks.to_csv(out/'acceptance.csv',index=False)
    baseline.to_csv(out/'baseline_comparison.csv',index=False)
    (out/'run_manifest.json').write_text(json.dumps(dict(
        python=__import__('sys').executable,gurobi=list(__import__('gurobipy').gurobi.version()),
        cases=len(metrics),feasible=int(metrics.feasible.sum()),calculation_checks=len(checks),
        all_calculation_passed=bool(checks.passed.all()),
        original_baseline_reproduced=bool((baseline.cost_difference.abs()<=config['tolerance']).all()
            and (baseline.profit_difference.abs()<=config['tolerance']).all())),ensure_ascii=False,indent=2)+'\n')
    if not checks.passed.all():raise AssertionError(checks.loc[~checks.passed].to_string(index=False))
    return dict(output_dir=out,metrics=metrics,checks=checks,baseline=baseline,orders=orders,config=config)


def plot_generator_availability(result,first_figure):
    import matplotlib.pyplot as plt
    out=result['output_dir'];metrics=result['metrics'];manifest=[]
    style=dict(figsize=(10,5.8),dpi=180,cost_color='#245B83',profit_color='#CC6633')
    for offset,area in enumerate((1,2)):
        names=['']+result['orders'][area]
        table=metrics[metrics.scheme=='S2'].set_index('removed').loc[names]
        x=np.arange(len(names));fig,left=plt.subplots(figsize=style['figsize']);right=left.twinx()
        l1=left.plot(x,table.system_cost_yuan,'o-',color=style['cost_color'],label='系统出清成本')
        l2=right.plot(x,table.dco_profit_yuan,'s--',color=style['profit_color'],label='数据中心净收益')
        left.set_ylabel('系统出清成本 / 元',color=style['cost_color']);right.set_ylabel('数据中心净收益 / 元',color=style['profit_color'])
        left.ticklabel_format(axis='y',style='plain',useOffset=False)
        right.ticklabel_format(axis='y',style='plain',useOffset=False)
        left.set_xticks(x,[g or '未剔除' for g in names]);left.set_xlabel(f'区域{area}退出备用的机组（按报价由低到高，逐台独立）')
        left.grid(axis='y',alpha=.25)
        for index,row in enumerate(table.itertuples()):
            if not row.feasible:
                left.plot(index,.08,'x',color='#777777',markersize=9,transform=left.get_xaxis_transform())
                left.text(index,.12,'不可行',ha='center',color='#666666',transform=left.get_xaxis_transform())
        if area==2 and not table.iloc[1:].feasible.any():
            capacity=table.iloc[1:].area2_available_down_bid_mw.max()
            demand=table.iloc[1:].area2_down_requirement_mw.iloc[0]
            left.text(.5,.6,f'剩余负备用容量{capacity:g} MW < 需求{demand:g} MW\n剔除点无可行出清成本与净收益',
                      ha='center',va='center',transform=left.transAxes,fontsize=11,
                      bbox=dict(facecolor='white',edgecolor='#cccccc',alpha=.9))
        if area==1:
            row=table.loc['G2']
            if np.isfinite(row.system_cost_yuan):
                left.annotate('G2退出，G3接替配套',xy=(names.index('G2'),row.system_cost_yuan),
                              xytext=(12,18),textcoords='offset points',fontsize=10)
        number=first_figure+offset
        caption=f'区域{area}机组备用可用性对系统成本与数据中心净收益的影响（方案2）'
        left.set_title(f'图{number}  '+caption,pad=35)
        left.legend(l1+l2,[line.get_label() for line in l1+l2],loc='lower center',bbox_to_anchor=(.5,1.01),ncol=2,frameon=False)
        fig.tight_layout();files=[]
        for suffix in ('png','pdf'):
            path=out/f'area{area}_generator_availability.{suffix}';fig.savefig(path,dpi=style['dpi'],bbox_inches='tight');files.append(str(path))
        plt.close(fig)
        manifest.append(dict(figure=number,caption=caption,files=files))
    (out/'figure_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    return manifest


def write_report(result):
    m=result['metrics'];base=m[(m.scheme=='S2')&(m.removed=='')].iloc[0];tol=result['config']['tolerance']
    lines=['# 6.2.3 发电机可用性：仿真说明与验算','',
        '每点只剔除一台火电的正负备用与偏差响应，随后恢复。全部火电保留电能量资格。两方案均求解，图只显示方案2。',
        '沿用主消融的queued模式、固定带宽与30MW配套容量、共同任务预测及100条随机样本。原配套G2报价150/160/180；G2退出后G3采用自身170/190/210报价。',
        'GO替换仅改变配套成本、联合报价及分成；DCO任务调度、风险和机会成本不变。配套出力与支撑容量合计不超过500MW。',
        '系统成本是电能量与正负备用中标报价成本之和；S2净收益按式（97），S1为固定需求响应补偿减风险成本。备用价格为区域需求约束对偶，电能量价格为系统平衡约束对偶，均不承诺退化LP价格唯一。',
        '网络仍沿用原模型的虚拟注入与区域偏差响应；九场景检查不代表额外验证了迁入任务的完整跨时段电网潮流。','',
        f'方案2未剔除：系统成本{base.system_cost_yuan:.4f}元，净收益{base.dco_profit_yuan:.4f}元，虚拟备用中标{base.awarded_mw:.4f}MW，区域2正备用价格{base.area2_up_price:.4f}元/(MW·h)。','',
        '## 基准复现','']
    for row in result['baseline'].itertuples():
        lines.append(f'- {row.scheme}：加入配套余量约束后成本差{row.cost_difference:.8f}元，净收益差{row.profit_difference:.8f}元。'+
                     ('基准复现。' if abs(row.cost_difference)<=tol and abs(row.profit_difference)<=tol else '基准发生变化，后续均与带同一余量约束的新基准比较。'))
    lines+=['','## 各机组退出的实际影响','']
    targets=[]
    for area in (1,2):
        for g in result['orders'][area]:
            row=m[(m.scheme=='S2')&(m.removed==g)].iloc[0]
            if not row.feasible:
                reason=(f'区域2剩余负备用申报上限{row.area2_available_down_bid_mw:g}MW，低于需求{row.area2_down_requirement_mw:g}MW；V10不提供负备用。'
                        if row.area2_available_down_bid_mw+tol<row.area2_down_requirement_mw else '')
                s1=m[(m.scheme=='S1')&(m.removed==g)].iloc[0]
                lines.append(f'- 区域{area} {g}：方案1{"可行" if s1.feasible else "不可行"}，方案2不可行。{reason}见该情景IIS；图中留空并标注。');continue
            old=pd.read_csv(result['output_dir']/'baseline'/'S2'/'settlement.csv')
            new=pd.read_csv(result['output_dir']/g/'S2'/'settlement.csv')
            w0=float((old.awarded_mw*old.phi_dco).sum());w1=float((new.awarded_mw*new.phi_dco).sum())
            dt=result['config']['dt_hours']
            price_effect=(row.area2_up_price-base.area2_up_price)*w0*dt
            mix_effect=row.area2_up_price*(w1-w0)*dt
            cost_effect=-(row.dco_bid_cost_yuan-base.dco_bid_cost_yuan)
            delta=row.dco_profit_yuan-base.dco_profit_yuan
            if abs(price_effect+mix_effect+cost_effect-delta)>tol:raise AssertionError('收益归因不守恒')
            lines.append(f'- 区域{area} {g}：成本{row.system_cost_yuan:.4f}元（较基准{row.system_cost_yuan-base.system_cost_yuan:+.4f}），净收益{row.dco_profit_yuan:.4f}元（{delta:+.4f}）；配套{row.paired}，中标{row.awarded_mw:.4f}MW，区域2正备用价{row.area2_up_price:.4f}，电能量平衡价{row.balance_price_yuan_mwh:.4f}元/(MW·h)。收益变化分解：价格{price_effect:+.4f}、中标量与分成组合{mix_effect:+.4f}、报价成本{cost_effect:+.4f}元。')
            expected = delta < -tol if g=='G2' else (abs(delta)<=tol if area==1 else delta>=-tol)
            targets.append(dict(area=area,removed=g,observation='配套退出收益下降' if g=='G2' else ('迁入非配套退出收益不变' if area==1 else '迁出机组退出收益不低于基准'),passed=expected,profit_change=delta))
        seq=m[(m.scheme=='S2')].set_index('removed').loc[result['orders'][area]]
        finite=seq.feasible.all()
        targets.append(dict(area=area,removed='报价顺序',observation='系统成本非递减',passed=bool(finite and (np.diff(seq.system_cost_yuan)>=-tol).all())))
        targets.append(dict(area=area,removed='报价顺序',observation='净收益非递增' if area==1 else '净收益非递减',passed=bool(finite and ((np.diff(seq.dco_profit_yuan)<=tol).all() if area==1 else (np.diff(seq.dco_profit_yuan)>=-tol).all()))))
    targets=pd.DataFrame(targets);targets.to_csv(result['output_dir']/'experiment_targets.csv',index=False)
    lines+=['','## 展示目标与证据','',targets.to_markdown(index=False),'',
        '逐台独立剔除不构成嵌套可行域，因此按报价排序不保证成本单调。区域2仅两台机组，两个剔除点不足以认定普遍的“先升后平台”规律。非配套退出也可能通过网络、基准出力或价格间接改变收益。',
        f'计算验收通过{int(result["checks"].passed.sum())}/{len(result["checks"])}项；展示目标单独记录，不据此篡改结果或判计算失败。',
        '证据：metrics.csv、baseline_comparison.csv、acceptance.csv、experiment_targets.csv；各情景目录保留LP、身份与参数、报价、逐档中标、结算、价格及九场景潮流。fixed_inputs.json保存输入与代码哈希。']
    path=result['output_dir']/'仿真说明与验算.md';path.write_text('\n'.join(lines)+'\n');return path
