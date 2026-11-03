"""6.2.5: independent DCO-cost-quote / consortium-markup sensitivity, unchanged physical LP."""
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from gurobipy import GRB

from src.ch4_integration import settle_dco
from src.reserve_demand_sensitivity import compute_demand_case, COLORS


def make_offer(base, dco_scale, profit_scale):
    """Formula (38): scale DCO quote, retain GO quote and all quantity boundaries."""
    offer = base.copy(deep=True)
    offer['lambda_dco'] = base.lambda_dco * dco_scale
    offer['lambda_profit'] = base.lambda_profit * profit_scale
    offer['lambda_joint'] = offer.lambda_dco + offer.lambda_go + offer.lambda_profit
    return offer


def compute_price_case(ns, base_offer, dco_scale, profit_scale, config):
    """Pure calculation; bind the dynamic offer without modifying notebook globals."""
    offer = make_offer(base_offer, dco_scale, profit_scale)
    context = dict(ns)
    original = ns['add_recourse']
    context['add_recourse'] = lambda model, power, switch, demand_shift=None: original(
        model, power, switch, demand_shift, virtual_offer=offer)
    case = compute_demand_case(context, offer, 'S2', 1., config)
    case['offer'] = offer
    case['metrics'].update(dco_scale=float(dco_scale), profit_scale=float(profit_scale),
                           lambda_profit=float(offer.lambda_profit.iloc[0]))
    return case


def audit_price(ns, offer, case, config):
    """Single-constraint left/right derivatives bracket a potentially nonunique LP dual."""
    model = ns['new_model']('price_sensitivity_dual_audit')
    rows = []
    try:
        power, _, energy = ns['add_energy'](model)
        rec = ns['add_recourse'](model, power, 1, virtual_offer=offer)
        model.setObjective(energy + rec['cost'], GRB.MINIMIZE)
        model.optimize()
        objective = model.ObjVal
        for row in case['prices'].itertuples():
            constraint = rec['requirements'][row.area, row.direction]
            rhs = constraint.RHS
            derivatives = []
            for sign in (-1, 1):
                delta = sign * config['price_epsilon_mw']
                constraint.RHS = rhs + delta
                model.optimize()
                if model.Status != GRB.OPTIMAL:
                    raise RuntimeError('价格微扰未得到最优解')
                derivatives.append((model.ObjVal-objective)/(delta*ns['DT']))
            constraint.RHS = rhs
            model.optimize()
            left, right = derivatives
            rows.append(dict(area=row.area, direction=row.direction, dual_price=row.price,
                left_derivative=left, right_derivative=right,
                nonunique=right-left > config['price_tolerance'],
                passed=left-config['price_tolerance'] <= row.price <= right+config['price_tolerance']))
    finally:
        model.dispose()
    return pd.DataFrame(rows)


def run_price_sensitivity(ns, chapter3, config):
    out = Path(ns['ROOT']) / config['output_dir']
    out.mkdir(parents=True, exist_ok=True)
    mode = config["mode"]
    base = chapter3["offers"].query("mode == @mode").reset_index(drop=True)
    # Copying and selecting the existing offer preserves the common task realizations.
    original_hash = hashlib.sha256(base.to_csv(index=False).encode()).hexdigest()
    physical_inputs = json.loads((Path(ns['OUT'])/'simulation_parameters.json').read_text())
    (out/'simulation_parameters.json').write_text(json.dumps(physical_inputs,ensure_ascii=False,indent=2)+'\n')
    cases, checks = {}, []
    tol = config['tolerance']
    def check(name, passed, detail):
        checks.append(dict(check=name, passed=bool(passed), detail=str(detail)))
    s1 = float(ns['FULL']['S1']['model'].ObjVal)
    for a in config['dco_scales']:
        for b in config['profit_scales']:
            case = compute_price_case(ns, base, a, b, config)
            cases[a,b] = case
            m, offer = case['metrics'], case['offer']
            m['s1_system_cost_yuan'] = s1
            m['system_saving_yuan'] = s1-m['system_cost_yuan']
            prefix = f'{a:g}_{b:g}'
            check(prefix+'_联合报价', np.allclose(offer.lambda_joint,
                  a*base.lambda_dco+base.lambda_go+b*base.lambda_profit, atol=tol, rtol=0), offer.lambda_joint.tolist())
            check(prefix+'_容量与GO不变', np.allclose(offer.increment_mw,base.increment_mw,atol=tol,rtol=0)
                  and np.allclose(offer.lambda_go,base.lambda_go,atol=tol,rtol=0) and np.allclose(offer.lambda_dco,a*base.lambda_dco,atol=tol,rtol=0), '档宽和GO报价固定，DCO报价按倍率变化')
            directory = out / f'dco_{a:g}_profit_{b:g}'
            directory.mkdir(exist_ok=True)
            offer.to_csv(directory/'offer.csv', index=False)
            if m['status'] != 'optimal':
                (directory/'iis.json').write_text(json.dumps(case['iis'],ensure_ascii=False,indent=2))
                continue
            for price_row in case['prices'].itertuples():
                m[f'area{price_row.area}_{price_row.direction}_price'] = float(price_row.price)
            settlement = case['settlement']
            check(prefix+'_LP残差', case['max_residual'] <= tol, case['max_residual'])
            check(prefix+'_成本还原', abs(m['system_cost_yuan']-m['energy_cost_yuan']-m['reserve_cost_yuan'])<=tol, m['system_cost_yuan'])
            check(prefix+'_需求', (case['prices'].cleared_mw+tol>=case['prices'].demand_mw).all(), '四项区域需求')
            check(prefix+'_九场景网络', case['network'].headroom_mw.min()>=-tol,case['network'].headroom_mw.min())
            dispatch=case['dispatch'].set_index('resource')
            check(prefix+'_能量平衡', abs(dispatch.power_mw.sum()+ns['WIND'].sum()-ns['LOAD'].sum())<=tol,dispatch.power_mw.sum())
            check(prefix+'_火电物理容量', all(r.power_mw+r.up_mw<=500+tol and r.power_mw-r.down_mw>=-tol
                  and abs(r.power_mw-ns['P0'][g])<=100+tol for g,r in dispatch.loc[ns['THERMAL']].iterrows()),'出力、上下备用和爬坡')
            check(prefix+'_利润还原', abs(m['dco_profit_yuan']-m['dco_revenue_yuan']+m['dco_bid_cost_yuan'])<=tol
                  and np.allclose(settlement.profit_yuan,settlement.profit_markup_yuan+settlement.profit_spread_yuan,atol=tol,rtol=0), m['dco_profit_yuan'])
            check(prefix+'_分成更新',np.allclose(settlement.phi_dco,offer.lambda_dco/(offer.lambda_dco+offer.lambda_go),atol=tol,rtol=0),'式39/41/46')
            for key in ('prices','dispatch','segments','settlement','network','capacities'):
                case[key].to_csv(directory/f'{key}.csv',index=False)
        print(f'6.2.5 DCO×{a:g}: {len(config["profit_scales"])}个加价格点完成',flush=True)
    # Representative figures may include points between heatmap grid values.
    # Solve them separately; do not add them to the heatmap matrix.
    metrics = pd.DataFrame([c['metrics'] for c in cases.values()])
    for a, b in config['representatives']:
        if (a, b) not in cases:
            case = compute_price_case(ns, base, a, b, config)
            if case['metrics']['status'] != 'optimal':
                raise RuntimeError(f'代表点 {a}, {b} 不可行')
            cases[a, b] = case
            check(f'代表点_{a}_{b}_LP残差', case['max_residual'] <= tol, case['max_residual'])
            check(f'代表点_{a}_{b}_联合报价', np.allclose(case['offer'].lambda_joint,
                  a * base.lambda_dco + base.lambda_go + b * base.lambda_profit, atol=tol, rtol=0), '逐档报价')
    valid = metrics[metrics.status=='optimal']
    if valid.empty:
        metrics.to_csv(out/'metrics.csv',index=False)
        raise RuntimeError('价格扫描没有可行点')
    baseline = cases[1.,1.]
    old = ns['FULL']['S2']
    check('基准目标复现', abs(baseline['metrics']['system_cost_yuan']-old['model'].ObjVal)<=tol,old['model'].ObjVal)
    check('基准区域价格复现',all(abs(r.price-old['requirements'][r.area,r.direction].Pi/ns['DT'])<=config['price_tolerance'] for r in baseline['prices'].itertuples()),'四项区域需求对偶')
    check('基准V10复现',abs(baseline['metrics']['virtual_award_mw']-old['r']['V10','up'].X)<=tol,old['r']['V10','up'].X)
    old_settlement = settle_dco(base,old,ns['AREA']['V10'],ns['DT'])
    check('基准利润复现',abs(baseline['metrics']['dco_profit_yuan']-(old_settlement.dco_revenue-old_settlement.dco_bid_cost).sum())<=tol,'原S2逐档结算')
    check('原报价未被修改',original_hash==hashlib.sha256(base.to_csv(index=False).encode()).hexdigest(),original_hash)
    transitions=[]
    audit_points={tuple(pair) for pair in config['representatives']}
    for axis, other in [('dco_scale','profit_scale'),('profit_scale','dco_scale')]:
        for fixed, group in valid.groupby(other):
            records=list(group.sort_values(axis).itertuples())
            for left,right in zip(records[:-1],records[1:]):
                ca,cb=cases[left.dco_scale,left.profit_scale],cases[right.dco_scale,right.profit_scale]
                price_jump=not np.allclose(ca['prices'].price,cb['prices'].price,atol=config['price_tolerance'],rtol=0)
                # Exact ordered accounting: change price, then awarded-share mix, then DCO cost.
                sl,sr=ca['settlement'],cb['settlement']
                pl,pr=float(sl.clearing_price.iloc[0]),float(sr.clearing_price.iloc[0])
                wl,wr=float((sl.phi_dco*sl.awarded_mw).sum()),float((sr.phi_dco*sr.awarded_mw).sum())
                pe=(pr-pl)*wl*ns['DT']; me=pr*(wr-wl)*ns['DT']; ce=left.dco_bid_cost_yuan-right.dco_bid_cost_yuan
                row=dict(axis=axis,fixed_axis=other,fixed_scale=fixed,left_scale=getattr(left,axis),right_scale=getattr(right,axis),
                    left_go=left.dco_scale,right_go=right.dco_scale,left_profit_scale=left.profit_scale,right_profit_scale=right.profit_scale,
                    reserve_change=right.reserve_cost_yuan-left.reserve_cost_yuan,system_change=right.system_cost_yuan-left.system_cost_yuan,
                    profit_change=right.dco_profit_yuan-left.dco_profit_yuan,award_change=right.virtual_award_mw-left.virtual_award_mw,
                    price_jump=price_jump,price_effect=pe,award_share_effect=me,cost_effect=ce,
                    platform_profit_increase=abs(right.reserve_cost_yuan-left.reserve_cost_yuan)<=tol and right.dco_profit_yuan>left.dco_profit_yuan+tol)
                transitions.append(row)
                check(f'收益变化分解_{axis}_{fixed}_{getattr(right,axis)}',abs(pe+me+ce-row['profit_change'])<=tol,row['profit_change'])
                if price_jump:
                    audit_points.update([(left.dco_scale,left.profit_scale),(right.dco_scale,right.profit_scale)])
    transitions=pd.DataFrame(transitions)
    audits=[]
    for a,b in sorted(audit_points):
        case=cases[a,b]
        if case['metrics']['status']!='optimal': continue
        audit=audit_price(ns,case['offer'],case,config)
        audit['dco_scale']=a; audit['profit_scale']=b
        audits.append(audit)
        check(f'需求双向微扰_{a}_{b}',audit.passed.all(),audit.to_dict('records'))
    price_audit=pd.concat(audits,ignore_index=True)
    extrema=[]
    for kind, fn in [('minimum','min'),('maximum','max')]:
        value=getattr(valid.dco_profit_yuan,fn)()
        selected=valid[np.isclose(valid.dco_profit_yuan,value,atol=tol,rtol=0)].copy()
        selected['extremum']=kind;extrema.append(selected)
    extrema=pd.concat(extrema,ignore_index=True)
    targets=pd.DataFrame([
        dict(target='存在备用成本平台内利润增加',passed=bool(transitions.platform_profit_increase.any()),detail=f'{int(transitions.platform_profit_increase.sum())}组相邻点'),
        dict(target='所有相邻点系统成本非递减',passed=bool((transitions.system_change>=-tol).all()),detail='提高非负报价的LP目标单调性'),
        dict(target='存在备用成本上升区间',passed=bool((transitions.reserve_change>tol).any()),detail='真实报价成本'),
    ])
    check_table=pd.DataFrame(checks)
    for name,table in [('metrics',metrics),('acceptance',check_table),('transitions',transitions),('price_audit',price_audit),('profit_extrema',extrema),('experiment_targets',targets)]:
        table.to_csv(out/f'{name}.csv',index=False)
    pd.DataFrame([
        dict(formula='38',relation='joint = a * DCO + fixed GO + b * markup',implementation='make_offer',verification='逐档报价及基准复现'),
        dict(formula='39/41/46/97',relation='profit = sum(clear * award * DCO/(DCO+GO) - award * DCO) * dt',implementation='settle_dco',verification='逐档利润及相邻点分解'),
        dict(formula='实验定义',relation='saving = fixed S1 LP objective - S2 LP objective',implementation='run_price_sensitivity',verification='不扣DR收益'),
    ]).to_csv(out/'formula_audit.csv',index=False)
    sources=[Path(ns['ROOT'])/'src/dco_price_sensitivity.py',Path(ns['ROOT'])/'src/reserve_demand_sensitivity.py']
    manifest=dict(config=config,baseline_offer_sha256=original_hash,s1_system_cost_yuan=s1,
        python=__import__('sys').executable,gurobi=list(__import__('gurobipy').gurobi.version()),
        grid_points=len(metrics),feasible_points=len(valid),all_checks_passed=bool(check_table.passed.all()),
        source_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
        common_clearing_input_sha256=ns['INPUT_HASH'],task_seed=chapter3['parameters']['seed'])
    (out/'run_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    if not check_table.passed.all():
        raise AssertionError(check_table[~check_table.passed].to_string(index=False))
    return dict(output_dir=out,config=config,metrics=metrics,cases=cases,checks=check_table,
                transitions=transitions,price_audit=price_audit,extrema=extrema,targets=targets)


def plot_price_sensitivity(result, first_figure):
    import matplotlib.pyplot as plt
    from matplotlib.colors import Normalize
    out=result['output_dir'];manifest=[];cfg=result['config']
    style=dict(heat_size=(11,10),curve_size=(15,6),dpi=180,cmap='viridis')
    def save(fig,name,caption):
        number=first_figure+len(manifest)
        fig.supxlabel(f'图 {number}  {caption}',fontsize=10)
        paths=[]
        for ext in ('png','pdf'):
            path=out/f'{name}.{ext}';fig.savefig(path,dpi=style['dpi'],bbox_inches='tight');paths.append(str(path))
        plt.close(fig);manifest.append(dict(figure=number,name=name,caption=caption,files=paths))
    # 联合体收入为逐档统一出清结算收入之和。
    plot_metrics = result['metrics'].copy()
    def consortium_revenue(row):
        case = result['cases'][row.dco_scale, row.profit_scale]
        if row.status != 'optimal':
            return np.nan
        settlement = case['settlement']
        return float(settlement.consortium_revenue.sum())
    plot_metrics['consortium_revenue_yuan'] = plot_metrics.apply(consortium_revenue, axis=1)
    for field,title in [('system_cost_yuan','实际中标电能量与备用的报价总成本'),('reserve_cost_yuan','实际中标正负备用报价成本'),('dco_profit_yuan','数据中心利润'),('consortium_revenue_yuan','联合体收入')]:
        table=plot_metrics.pivot(index='profit_scale',columns='dco_scale',values=field).sort_index().sort_index(axis=1)
        table.to_csv(out/f'{field}_matrix.csv')
        fig,ax=plt.subplots(figsize=style['heat_size'],layout='constrained')
        cmap=plt.get_cmap(style['cmap']).copy();cmap.set_bad('#cccccc')
        values=table.to_numpy();norm=Normalize(np.nanmin(values),np.nanmax(values) if np.nanmax(values)>np.nanmin(values) else np.nanmin(values)+1)
        im=ax.imshow(np.ma.masked_invalid(values),origin='lower',aspect='auto',cmap=cmap,norm=norm,interpolation='nearest')
        for i in range(len(table)):
            for j in range(len(table.columns)):
                v=values[i,j]
                ax.text(j,i,'不可行' if not np.isfinite(v) else (f'{v:.1f}' if field=='dco_profit_yuan' else f'{v:,.0f}'),
                    ha='center',va='center',fontsize=7,color='black' if not np.isfinite(v) or norm(v)>.5 else 'white')
        if field=='dco_profit_yuan':
            best=np.nanmax(values);ys,xs=np.where(np.isclose(values,best,atol=cfg['tolerance'],rtol=0))
            ax.scatter(xs,ys,s=260,facecolors='none',edgecolors='#FF3333',linewidths=1.5,label='扫描最大利润')
            ax.legend(loc='upper left',bbox_to_anchor=(0,1.09),fontsize=9)
        ax.set_xticks(range(len(table.columns)),[f'{v:g}' for v in table.columns])
        ax.set_yticks(range(len(table.index)),[f'{v:g}' for v in table.index])
        ax.set(xlabel='数据中心成本报价倍率 a',ylabel='利润加价倍率 b（λprofit = 19b）',title=f'方案2：{title}（元）；倍率按离散格点排列')
        fig.colorbar(im,ax=ax,label=title+' / 元')
        save(fig,field+'_heatmap',title+'价格敏感性')
    baseline=result['cases'][1.,1.]
    for a,b in cfg['representatives']:
        case=result['cases'][a,b]
        fig,axes=plt.subplots(1,2,figsize=style['curve_size'],layout='constrained')
        for area,ax in enumerate(axes,1):
            def curve(c, reference=False):
                seg=c['segments']
                seg=seg[(seg.area==area)&(seg.direction=='up')].sort_values(['price','resource','segment'])
                x=0.;previous=None
                for row in seg.itertuples():
                    w=row.available_mw
                    if w<=cfg['tolerance']:continue
                    if previous is not None:
                        ax.vlines(x,previous,row.price,color='#777777' if reference else COLORS[row.resource],linestyle='--' if reference else '-',linewidth=.9,alpha=.7)
                    ax.hlines(row.price,x,x+w,color='#777777' if reference else COLORS[row.resource],
                              linestyle='--' if reference else '-',linewidth=1.4 if reference else 3)
                    if not reference:
                        ax.text(x+w/2,row.price+2,row.resource,ha='center',va='bottom',fontsize=8)
                        if row.awarded_mw>cfg['tolerance']:
                            ax.hlines(row.price,x,x+min(w,row.awarded_mw),color=COLORS[row.resource],linewidth=8,alpha=.35)
                    x+=w;previous=row.price
            curve(baseline,True);curve(case)
            price=case['prices'].query('area == @area and direction == "up"').iloc[0]
            bp=baseline['prices'].query('area == @area and direction == "up"').iloc[0]
            ax.axhline(bp.price,color='#777777',linestyle=':',label=f'基准区域价 {bp.price:.2f}')
            ax.axhline(price.price,color='black',linestyle='--',label=f'本情景区域价 {price.price:.2f}')
            ax.axvline(price.demand_mw,color='#AA3333',linestyle='-.',label=f'需求 {price.demand_mw:g} MW')
            ax.plot([],[],color='#777777',linestyle='--',label='基准可用报价阶梯')
            if area==2:
                ax.plot([],[],color=COLORS['V10'],linewidth=3,label='V10 联合报价')
            ax.plot([],[],color='grey',linewidth=8,alpha=.35,label='实际中标段')
            ax.set(xlabel='累计可用正备用容量 / MW',ylabel='价格 / [元/(MW·h)]',title=f'区域{area}正备用；DCO×{a:g}，加价×{b:g}')
            ax.margins(y=.2);ax.legend(fontsize=8,loc='upper left')
        save(fig,f'steps_dco_{a:g}_profit_{b:g}',f'方案2量价阶梯对照：DCO×{a:g}、加价×{b:g}')
    (out/'figure_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    return manifest


def write_price_report(result):
    m=result['metrics'];v=m[m.status=='optimal'];t=result['transitions'];cfg=result['config'];tol=cfg['tolerance']
    lines=['# 6.2.5 价格敏感性分析','',
        '固定S2排队模式、随机任务样本、机组身份、全部容量与需求及其他机组报价。横轴仅放大数据中心DCO成本报价，纵轴仅放大利润加价；不是外生指定区域出清价。每点重新联合优化电能量与备用。',
        f'DCO倍率：{cfg["dco_scales"]}；加价倍率：{cfg["profit_scales"]}。基准GO三档150/160/180，λprofit=19元/(MW·h)，三档各10 MW。',
        f'共{len(m)}个格点，{len(v)}个最优解；计算验收{int(result["checks"].passed.sum())}/{len(result["checks"])}。',
        '系统成本是LP报价成本，备用成本是正负备用报价成本合计，不是统一出清价下的支付。利润空间指本次有限扫描内DCO利润变化范围；系统节约额为固定S1原始LP目标减S2目标，不扣DR收益。','',
        '## 基准与轴向变化','']
    fields=['dco_scale','profit_scale','lambda_profit','system_cost_yuan','reserve_cost_yuan','dco_profit_yuan','virtual_award_mw','area1_up_price','area2_up_price','system_saving_yuan']
    selected=v[((v.profit_scale==1)&v.dco_scale.isin([1,1.2,1.5,2]))|((v.dco_scale==1)&v.profit_scale.isin([1,2,5,10,20]))]
    lines.append(selected[fields].to_markdown(index=False,floatfmt='.4f'))
    quoted=[]
    for a in [1.,1.2,1.5,2.]:
        if (a,1.) in result['cases']:
            offer=result['cases'][a,1.]['offer'].copy()
            offer['dco_scale']=a
            offer['segment']=np.arange(1,len(offer)+1)
            quoted.append(offer[['dco_scale','segment','increment_mw','lambda_dco','lambda_go','lambda_profit','lambda_joint']])
    lines+=['各DCO倍率在加价倍率1时的实际逐档报价：',pd.concat(quoted,ignore_index=True).to_markdown(index=False,floatfmt='.4f')] 
    for axis,other in [('dco_scale','profit_scale'),('profit_scale','dco_scale')]:
        group=v[v[other]==1].sort_values(axis);lo,hi=group.iloc[0],group.iloc[-1]
        lines.append(f'固定{other}=1，{axis}从{lo[axis]:g}到{hi[axis]:g}：系统成本{lo.system_cost_yuan:.4f}→{hi.system_cost_yuan:.4f}元，备用成本{lo.reserve_cost_yuan:.4f}→{hi.reserve_cost_yuan:.4f}元，DCO利润{lo.dco_profit_yuan:.4f}→{hi.dco_profit_yuan:.4f}元，中标{lo.virtual_award_mw:.4f}→{hi.virtual_award_mw:.4f}MW。')
        path=t[(t.axis==axis)&(t.fixed_scale==1)]
        rises=path[path.reserve_change>tol]
        lost=path[path.award_change < -tol]
        lines.append('首次已测V10中标减少区间：'+(f'{lost.iloc[0].left_scale:g}～{lost.iloc[0].right_scale:g}倍。' if len(lost) else '本路径未观察到。'))
        lines.append('首个已测备用成本上升区间：'+(f'{rises.iloc[0].left_scale:g}～{rises.iloc[0].right_scale:g}倍。' if len(rises) else '本扫描未观察到。'))
    lines+=['','## 利润空间与系统节约额','', '下表各列一个极值代表点，全部并列点保存在profit_extrema.csv。', f'扫描内DCO利润范围：{v.dco_profit_yuan.min():.4f}～{v.dco_profit_yuan.max():.4f}元；跨度{v.dco_profit_yuan.max()-v.dco_profit_yuan.min():.4f}元。最大值只针对已测格点，不代表连续参数全局最优。',
        result['extrema'].groupby('extremum',sort=False).head(1)[['extremum']+fields].to_markdown(index=False,floatfmt='.4f'),
        f'系统节约额范围{v.system_saving_yuan.min():.4f}～{v.system_saving_yuan.max():.4f}元；负值表示S2比S1成本高。','',
        'V10退出后S2仍保持原配套身份集合，G2不会自动恢复S1中的普通备用资格，因此S2高价平台成本不必等于S1；系统节约额可能转负。',
        '## 平台、替代及目标检查','',result['targets'].to_markdown(index=False)]
    if v.energy_cost_yuan.max()-v.energy_cost_yuan.min()<=tol:
        lines.append(f'本扫描电能量成本均为{v.energy_cost_yuan.iloc[0]:.4f}元，因此系统成本变化全部来自备用报价成本。实际表现为备用成本先增加、V10退出后平台，未得到预设的先平台后增加。')
    platforms=t[t.platform_profit_increase]
    if platforms.empty:
        lines+=['未观察到“备用报价成本保持不变而DCO利润增加”的相邻格点，不能将该目标写成实验结论。提高已中标V10的报价通常直接增加备用报价成本；未中标时加价不产生DCO收入。价格跳变和资源替代须结合调度解释。']
    else:
        lines+=['下表列出备用成本平台内利润增加的已测相邻点（全部点见transitions.csv）：',platforms.head(12)[['axis','fixed_scale','left_scale','right_scale','reserve_change','profit_change','price_effect','award_share_effect','cost_effect']].to_markdown(index=False,floatfmt='.4f')]
    for axis in ['dco_scale','profit_scale']:
        rows=t[t.axis==axis]
        lines.append(f'{axis}方向：备用成本下降相邻点{int((rows.reserve_change < -tol).sum())}组，利润增加{int((rows.profit_change>tol).sum())}组、减少{int((rows.profit_change < -tol).sum())}组，区域价格变化{int(rows.price_jump.sum())}组。')
    changes=t[(t.award_change.abs()>tol)|t.price_jump]
    lines+=['价格/中标变化示例（完整边界见transitions.csv）：',changes.groupby('axis',sort=False).head(6)[['axis','fixed_scale','left_scale','right_scale','award_change','price_effect','award_share_effect','cost_effect','profit_change']].to_markdown(index=False,floatfmt='.4f'),'',
        '## 机制与验算证据','',
        '逐档分成φ=λDCO/(λDCO+λGO)，利润Π=Σφ·r·Δt·[λprofit+(λclear−λjoint)]。DCO报价倍率变化会改变DCO分成比例；加价提高会改变中标和边际资源，利润不必单调上升。',
        '相邻点利润变化精确分为：旧中标分成组合的价格效应、新价格下中标与分成组合效应、DCO报价成本效应，三者之和独立核对利润差。transitions.csv保存该分解。',
        f'代表点与价格跳变两侧共完成{len(result["price_audit"])//4}组需求双向微扰。price_audit.csv记录左/右导数和对偶价格；非唯一边际区间{int(result["price_audit"].nonunique.sum())}项。断点价格不宣称唯一，未测区间不作精确阈值推断。',
        '阶梯图按当前基准出力裁剪可用容量、按报价排序展示，粗透明线为中标段。区域联合出清价含电能量、网络和备用耦合的边际价值，不要求落在固定出力的报价阶梯上；两个区域不合并为一个价格。',
        '各格点目录保存offer、segments、dispatch、prices、settlement、network、capacities。metrics.csv提供系统节约额及成本分项；acceptance.csv区分计算正确性，experiment_targets.csv保留未达到的展示目标。','']
    path=result['output_dir']/'仿真说明与验算.md';path.write_text('\n\n'.join(lines),encoding='utf-8');return path
