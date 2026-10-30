"""6.2.4：固定供给、区域正负备用需求同比放缩及式（97）利润归因。"""
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from gurobipy import GRB

from src.ch4_integration import network_diagnostics, settle_dco

COLORS = {'G1':'#4477AA','G2':'#228833','G3':'#117755','G6':'#EE7733',
          'G8':'#AA3377','G9':'#CC6677','V10':'#0099AA'}


def compute_demand_case(ns, offer, scheme, multiplier, config, compact=False):
    """计算层不写盘、不修改输入；通过原需求平移接口复用同一鲁棒LP。"""
    switch = 0 if scheme == 'S1' else 1
    chosen = ns['reserve_sets'](switch)
    model = ns['new_model'](f'demand_{scheme}_{multiplier:g}')
    model.Params.DualReductions = 0
    try:
        power, energy, energy_cost = ns['add_energy'](model)
        shift = {(a,d):(multiplier-1)*ns['DEMAND'][a] for a in (1,2) for d in ('up','down')}
        rec = ns['add_recourse'](model, power, switch, shift)
        model.setObjective(energy_cost+rec['cost'], GRB.MINIMIZE)
        model.optimize()
        status = model.Status
        metric = dict(scheme=scheme, multiplier=multiplier,
                      status='optimal' if status == GRB.OPTIMAL else 'infeasible' if status == GRB.INFEASIBLE else f'error_{status}',
                      solver_status=status, system_cost_yuan=np.nan, energy_cost_yuan=np.nan,
                      up_reserve_cost_yuan=np.nan, down_reserve_cost_yuan=np.nan,
                      reserve_cost_yuan=np.nan, reserve_payment_yuan=np.nan,
                      dco_revenue_yuan=np.nan, dco_bid_cost_yuan=np.nan, dco_profit_yuan=np.nan,
                      profit_markup_yuan=np.nan, profit_spread_yuan=np.nan, virtual_award_mw=np.nan)
        if status != GRB.OPTIMAL:
            if status != GRB.INFEASIBLE:
                raise RuntimeError(f'{scheme} {multiplier}: 求解状态{status}')
            model.computeIIS()
            return dict(metrics=metric, prices=pd.DataFrame([dict(scheme=scheme,multiplier=multiplier,area=a,direction=d,
                    demand_mw=multiplier*ns['DEMAND'][a],cleared_mw=np.nan,price=np.nan,status=metric['status'])
                    for a in (1,2) for d in ('up','down')]), iis=dict(constraints=[c.ConstrName for c in model.getConstrs() if c.IISConstr],
                    lower_bounds=[dict(variable=v.VarName,value=v.LB) for v in model.getVars() if v.IISLB],
                    upper_bounds=[dict(variable=v.VarName,value=v.UB) for v in model.getVars() if v.IISUB]))
        prices = [dict(scheme=scheme,multiplier=multiplier,area=a,direction=d,
                    demand_mw=multiplier*ns['DEMAND'][a],
                    cleared_mw=sum(rec['r'][g,d].X for g in chosen['members'][a]),status='optimal',
                    price=rec['requirements'][a,d].Pi/ns['DT']) for a in (1,2) for d in ('up','down')]
        metric['system_cost_yuan'] = float(model.ObjVal)
        if compact:
            return dict(metrics=metric, prices=pd.DataFrame(prices))
        dispatch = pd.DataFrame([dict(scheme=scheme,multiplier=multiplier,resource=g,area=ns['AREA'][g],
                    power_mw=power[g].X if g in power else 0.,up_mw=rec['r'][g,'up'].X,
                    down_mw=rec['r'][g,'down'].X,negative_share=rec['tau'][g,'-'].X,
                    positive_share=rec['tau'][g,'+'].X) for g in ns['RESOURCES']])
        segments = []
        for g in chosen['eligible']:
            for d in ('up','down'):
                room = max(0.,min(100.,500-power[g].X if d=='up' else power[g].X)) if g in power else (30. if d=='up' else 0.)
                for k,width in enumerate(rec['segment_widths'][g]):
                    available = min(width,room); room -= available
                    segments.append(dict(scheme=scheme,multiplier=multiplier,resource=g,area=ns['AREA'][g],
                        direction=d,segment=k+1,offered_mw=width,available_mw=available,
                        awarded_mw=rec['q'][g,d,k].X,price=rec['segment_prices'][g][k]))
        segments = pd.DataFrame(segments)
        result = dict(model=model,p=power,e=energy,energy_cost=energy_cost,**rec)
        net = network_diagnostics(ns,{scheme:result}); net['multiplier'] = multiplier
        metric.update(energy_cost_yuan=float(energy_cost.getValue()),
            virtual_award_mw=float(rec['r']['V10','up'].X),
            reserve_payment_yuan=sum(row['price']*row['cleared_mw']*ns['DT'] for row in prices))
        for d in ('up','down'):
            b = segments[segments.direction==d]
            metric[f'{d}_reserve_cost_yuan'] = float((b.awarded_mw*b.price).sum()*ns['DT'])
        metric['reserve_cost_yuan'] = metric['up_reserve_cost_yuan']+metric['down_reserve_cost_yuan']
        settlement = pd.DataFrame()
        if scheme=='S2':
            settlement = settle_dco(offer,result,ns['AREA']['V10'],ns['DT'])
            settlement['scheme']=scheme; settlement['multiplier']=multiplier
            settlement['profit_markup_yuan']=settlement.phi_dco*settlement.lambda_profit*settlement.awarded_mw*ns['DT']
            settlement['profit_spread_yuan']=settlement.phi_dco*(settlement.clearing_price-settlement.lambda_joint)*settlement.awarded_mw*ns['DT']
            settlement['profit_yuan']=settlement.dco_revenue-settlement.dco_bid_cost
            for target,source in [('dco_revenue_yuan','dco_revenue'),('dco_bid_cost_yuan','dco_bid_cost'),
                    ('dco_profit_yuan','profit_yuan'),('profit_markup_yuan','profit_markup_yuan'),('profit_spread_yuan','profit_spread_yuan')]:
                metric[target]=float(settlement[source].sum())
        capacities=[]
        for a in (1,2):
            for d in ('up','down'):
                b=segments[(segments.area==a)&(segments.direction==d)]
                capacities.append(dict(scheme=scheme,multiplier=multiplier,area=a,direction=d,
                    demand_mw=multiplier*ns['DEMAND'][a],offered_mw=b.offered_mw.sum(),
                    available_mw=b.available_mw.sum(),awarded_mw=b.awarded_mw.sum()))
        # 原LP所有约束和变量边界残差；另独立复算电量、容量与9场景网络。
        residual = max([(max(0.,-c.Slack) if c.Sense=='<' else max(0.,c.Slack)) if c.Sense!='=' else abs(c.Slack) for c in model.getConstrs()]
                       + [max(0.,v.LB-v.X,v.X-v.UB) for v in model.getVars()])
        return dict(metrics=metric,prices=pd.DataFrame(prices),dispatch=dispatch,segments=segments,
                    settlement=settlement,network=net,capacities=pd.DataFrame(capacities),max_residual=residual)
    finally:
        model.dispose()


def run_reserve_demand_sensitivity(ns, chapter3, config):
    """实验编排：完整情景、边际价格曲线、局部微扰及可复核的原始表。"""
    out=Path(ns['ROOT'])/config['output_dir']; out.mkdir(parents=True,exist_ok=True)
    mode=config['mode']
    offer=chapter3['offers'].query('mode == @mode').copy().reset_index(drop=True)
    cases=[]; checks=[]; iis={}; perturb=[]
    tol=config['tolerance']; dt=ns['DT']
    def check(name,passed,detail):
        checks.append(dict(check=name,passed=bool(passed),detail=str(detail)))
    for scheme in ('S1','S2'):
        for multiplier in config['multipliers']:
            case=compute_demand_case(ns,offer,scheme,multiplier,config)
            cases.append(case); m=case['metrics']
            print(f"备用需求 {scheme} ×{multiplier:g}: {m['status']}, 成本={m['system_cost_yuan']:.3f}",flush=True)
            if m['status']!='optimal':
                iis[f'{scheme}_{multiplier:g}']=case['iis']; continue
            check(f'{scheme}_{multiplier}_LP残差',case['max_residual']<tol,case['max_residual'])
            check(f'{scheme}_{multiplier}_成本加总',abs(m['system_cost_yuan']-m['energy_cost_yuan']-m['reserve_cost_yuan'])<tol,m)
            check(f'{scheme}_{multiplier}_区域需求',all(case['prices'].cleared_mw+tol>=case['prices'].demand_mw),'逐区域正负备用')
            check(f'{scheme}_{multiplier}_场景网络',case['network'].headroom_mw.min()>=-tol,case['network'].headroom_mw.min())
            dispatch=case['dispatch'].set_index('resource')
            check(f'{scheme}_{multiplier}_能量平衡',abs(dispatch.power_mw.sum()+ns['WIND'].sum()-ns['LOAD'].sum())<tol,dispatch.power_mw.sum())
            for g in ns['THERMAL']:
                r=dispatch.loc[g]
                check(f'{scheme}_{multiplier}_{g}_容量',r.power_mw+r.up_mw<=500+tol and r.power_mw-r.down_mw>=-tol and abs(r.power_mw-ns['P0'][g])<=100+tol,r.to_dict())
            if scheme=='S2':
                s=case['settlement']
                check(f'{scheme}_{multiplier}_逐档利润分解',np.allclose(s.profit_yuan,s.profit_markup_yuan+s.profit_spread_yuan,atol=tol,rtol=0),m['dco_profit_yuan'])
            if multiplier==1:
                base=ns['FULL'][scheme]
                check(f'{scheme}_1倍目标复现',abs(m['system_cost_yuan']-base['model'].ObjVal)<tol,m['system_cost_yuan'])
                check(f'{scheme}_1倍V10复现',abs(m['virtual_award_mw']-base['r']['V10','up'].X)<tol,m['virtual_award_mw'])
                check(f'{scheme}_1倍区域价格复现',all(abs(row.price-base['requirements'][row.area,row.direction].Pi/dt)<tol for row in case['prices'].itertuples()),'四项区域价格')
            # 微扰单项区域需求；不把同比放缩的总导数误作区域备用价。
            model=ns['new_model']('demand_price_audit')
            try:
                power,_,energy_cost=ns['add_energy'](model)
                rec=ns['add_recourse'](model,power,0 if scheme=='S1' else 1,
                    {(a,d):(multiplier-1)*ns['DEMAND'][a] for a in (1,2) for d in ('up','down')})
                model.setObjective(energy_cost+rec['cost'],GRB.MINIMIZE)
                model.update()
                for row in case['prices'].itertuples():
                    c=rec['requirements'][row.area,row.direction]; rhs=c.RHS
                    deriv=[]
                    for sign in (-1,1):
                        delta=sign*config['price_epsilon_mw']; c.RHS=rhs+delta; model.optimize()
                        if model.Status!=GRB.OPTIMAL: raise RuntimeError('可行点微扰失败')
                        deriv.append((model.ObjVal-m['system_cost_yuan'])/(delta*dt))
                    c.RHS=rhs
                    perturb.append(dict(scheme=scheme,multiplier=multiplier,area=row.area,direction=row.direction,
                        kind='main_point',dual_price=row.price,left_derivative=deriv[0],right_derivative=deriv[1]))
                    check(f'{scheme}_{multiplier}_{row.area}_{row.direction}_对偶核验',
                        deriv[0]-config['price_tolerance']<=row.price<=deriv[1]+config['price_tolerance'],deriv)
            finally: model.dispose()
    metrics=pd.DataFrame([c['metrics'] for c in cases])
    tables={key:pd.concat([c[key] for c in cases if key in c and not c[key].empty],ignore_index=True)
            for key in ('prices','dispatch','segments','settlement','network','capacities')}
    # 不可行点也保留需求及申报容量；IIS同时记录约束和变量边界。
    limits=[]
    for c in cases:
        m=c['metrics']; chosen=ns['reserve_sets'](0 if m['scheme']=='S1' else 1)
        for a in (1,2):
            for d in ('up','down'):
                supply=sum(30. for g in chosen['members'][a] if g in ns['THERMAL'] or d=='up')
                demand=m['multiplier']*ns['DEMAND'][a]
                limits.append(dict(scheme=m['scheme'],multiplier=m['multiplier'],area=a,direction=d,
                    demand_mw=demand,offered_capacity_mw=supply,offer_shortfall_mw=max(0.,demand-supply),status=m['status']))
    # 沿同比需求路径定位价格阶梯；细分仅由实际价格变化触发，不平滑或强制单调。
    cache={}
    def curve_at(x):
        x=float(x)
        if x not in cache:
            r=compute_demand_case(ns,offer,'S2',x,config,compact=True)
            if r['metrics']['status']!='optimal': raise RuntimeError(f'曲线区间出现不可行点{x}')
            cache[x]=r
        return cache[x]
    def refine(left,right,depth=0):
        a=curve_at(left); b=curve_at(right)
        if right-left<=config['curve_multiplier_tolerance'] or depth>=config['curve_max_depth']: return
        if np.max(np.abs(a['prices'].price.to_numpy()-b['prices'].price.to_numpy()))<=config['price_tolerance']: return
        mid=(left+right)/2; curve_at(mid); refine(left,mid,depth+1); refine(mid,right,depth+1)
    grid=np.linspace(min(config['plot_multipliers']),max(config['plot_multipliers']),config['curve_initial_points'])
    for left,right in zip(grid[:-1],grid[1:]): refine(float(left),float(right))
    curve=pd.concat([cache[x]['prices'] for x in sorted(cache)],ignore_index=True)
    # 对已定位价格跳变区间的中点做单项需求左右扰动；断点区间保留原始端点。
    curve_points = sorted(cache)
    for left,right in zip(curve_points[:-1],curve_points[1:]):
        if np.max(np.abs(cache[left]['prices'].price.to_numpy()-cache[right]['prices'].price.to_numpy()))<=config['price_tolerance']:
            continue
        factor=(left+right)/2
        model=ns['new_model']('demand_breakpoint_audit')
        try:
            power,_,energy_cost=ns['add_energy'](model)
            rec=ns['add_recourse'](model,power,1,{(a,d):(factor-1)*ns['DEMAND'][a] for a in (1,2) for d in ('up','down')})
            model.setObjective(energy_cost+rec['cost'],GRB.MINIMIZE); model.optimize()
            if model.Status!=GRB.OPTIMAL: raise RuntimeError('断点区间微扰基点不可行')
            objective=model.ObjVal
            base_rows=[(a,d,c.RHS,c.Pi/dt) for (a,d),c in rec['requirements'].items()]
            for a,d,rhs,dual in base_rows:
                constraint=rec['requirements'][a,d]; slopes=[]
                for sign in (-1,1):
                    delta=sign*max(config['price_epsilon_mw'],2*config['curve_multiplier_tolerance']*max(ns['DEMAND'].values())); constraint.RHS=rhs+delta; model.optimize()
                    if model.Status!=GRB.OPTIMAL: raise RuntimeError('断点微扰不可行')
                    slopes.append((model.ObjVal-objective)/(delta*dt))
                constraint.RHS=rhs
                perturb.append(dict(scheme='S2',multiplier=factor,area=a,direction=d,kind='breakpoint_interval',
                    interval_left=left,interval_right=right,dual_price=dual,left_derivative=slopes[0],right_derivative=slopes[1]))
                check(f'S2_断点{factor:.8f}_{a}_{d}_左右导数',slopes[0]-config['price_tolerance']<=dual<=slopes[1]+config['price_tolerance'],slopes)
        finally: model.dispose()
    check('全部主图情景可行',len(metrics[metrics.multiplier.isin(config['plot_multipliers'])].query("status == 'optimal'"))==2*len(config['plot_multipliers']),'S1和S2四个需求点')
    targets=[]
    for scheme in ('S1','S2'):
        rows=metrics.query('scheme == @scheme and status == "optimal"').sort_values('multiplier')
        for field in ('system_cost_yuan','reserve_cost_yuan') + (('dco_profit_yuan',) if scheme=='S2' else ()):
            targets.append(dict(scheme=scheme,metric=field,nondecreasing=bool(np.all(np.diff(rows[field])>=-tol)),
                first_value=float(rows[field].iloc[0]),last_value=float(rows[field].iloc[-1])))
        for (a,d),rows in tables['prices'].query('scheme == @scheme and status == "optimal"').groupby(['area','direction']):
            rows=rows.sort_values('multiplier')
            targets.append(dict(scheme=scheme,metric=f'area{a}_{d}_price',nondecreasing=bool(np.all(np.diff(rows.price)>=-tol)),
                first_value=float(rows.price.iloc[0]),last_value=float(rows.price.iloc[-1])))
    pd.DataFrame(targets).to_csv(out/'experiment_targets.csv',index=False)
    checks=pd.DataFrame(checks)
    for name,table in dict(metrics=metrics,**tables,capacity_limits=pd.DataFrame(limits),price_audit=pd.DataFrame(perturb),price_curve=curve,acceptance=checks).items():
        table.to_csv(out/f'{name}.csv',index=False)
    pd.DataFrame([
        dict(formula='(11)-(12)',execution='R[a,d] = multiplier * baseline_requirement[a]',authority='用户授权需求敏感性',implementation='compute_demand_case/add_recourse',verification='需求满足及微扰对偶核验'),
        dict(formula='联合目标',execution='energy_cost + up_reserve_bid_cost + down_reserve_bid_cost',authority='原消融LP',implementation='compute_demand_case',verification='逐段费用回算'),
        dict(formula='(46),(97)',execution='sum(phi_k * clearing_price * award_k * dt - lambda_dco_k * award_k * dt)',authority='原分成与利润公式',implementation='settle_dco',verification='独立逐档利润回算'),
        dict(formula='(97)代数分解',execution='profit = phi * award * dt * (lambda_profit + clearing_price - lambda_joint)',authority='原公式代数恒等式',implementation='compute_demand_case',verification='逐档分解之和等于净收益'),
    ]).to_csv(out/'formula_audit.csv',index=False)
    (out/'infeasibility_iis.json').write_text(json.dumps(iis,ensure_ascii=False,indent=2),encoding='utf-8')
    manifest=dict(config=config,base_demand_mw=ns['DEMAND'],dt_hours=dt,python=__import__('sys').executable,
        scope='两区域正负备用需求同比放缩；风电误差及其他输入固定',
        offer_sha256=hashlib.sha256(offer.to_csv(index=False).encode()).hexdigest(),
        code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        common_input_sha256=ns.get('INPUT_HASH'),gurobi_version=list(__import__('gurobipy').gurobi.version()),
        all_passed=bool(checks.passed.all()))
    (out/'run_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    result=dict(output_dir=out,config=config,metrics=metrics,checks=checks,curve=curve,offer=offer,**tables)
    if not checks.passed.all(): raise AssertionError(checks[~checks.passed].to_string(index=False))
    return result


def plot_reserve_demand_sensitivity(result, first_figure):
    import matplotlib.pyplot as plt
    out=result['output_dir']; selected=result['config']['plot_multipliers']; figures=[]
    def save(fig,name,caption):
        number=first_figure+len(figures); fig.suptitle(f'图{number}  {caption}',fontsize=14)
        files=[]
        for suffix in ('png','pdf'):
            p=out/f'{name}.{suffix}'; fig.savefig(p,dpi=180,bbox_inches='tight'); files.append(str(p))
        plt.close(fig); figures.append(dict(figure=number,name=name,caption=caption,files=files))
    fig,axes=plt.subplots(1,2,figsize=(15,6),layout='constrained')
    demand_colors=['#4477AA','#228833','#CC6677','#AA3377']
    for a,ax in zip((1,2),axes):
        blocks=result['segments'].query("scheme == 'S2' and multiplier == 1 and area == @a and direction == 'up'").sort_values(['price','resource','segment'])
        boundary=0.; seen=set()
        for row in blocks.itertuples():
            end=boundary+row.available_mw
            if end>boundary:
                ax.plot([boundary,end],[row.price,row.price],color=COLORS[row.resource],lw=3,alpha=.55,
                    label=f'{row.resource}报价（1倍出力）' if row.resource not in seen else None)
                seen.add(row.resource)
            boundary=end
        c=result['curve'].query("area == @a and direction == 'up'").sort_values('demand_mw')
        # 极窄变化区间用两次LP定位；不跨区间插值价格。
        ax.step(c.demand_mw,c.price,where='post',color='#222222',lw=1.8,label='联合出清边际价（同比需求路径）')
        for i,(mult,color) in enumerate(zip(selected,demand_colors)):
            row=result['prices'].query("scheme == 'S2' and multiplier == @mult and area == @a and direction == 'up'").iloc[0]
            ax.axvline(row.demand_mw,color=color,ls='--',lw=1.2,label=f'{mult:g}倍需求 {row.demand_mw:g} MW')
            ax.scatter([row.demand_mw],[row.price],color=color,zorder=5)
            ax.annotate(f'{row.price:.2f}',(row.demand_mw,row.price),xytext=(5,10+12*(i%2)),textcoords='offset points',fontsize=9,color=color)
        ax.set(title=f'区域{a}正备用',xlabel='区域备用需求量 / MW',ylabel='价格 / [元/(MW·h)]')
        ax.grid(alpha=.2); ax.legend(fontsize=8,loc='lower right')
    save(fig,'s2_quantity_price_steps','方案2备用量价阶梯与四档需求')
    main=result['metrics'][result['metrics'].multiplier.isin(selected)]
    ymax=float(main.system_cost_yuan.max())*1.12
    for scheme in ('S1','S2'):
        fig,ax=plt.subplots(figsize=(9,6),layout='constrained')
        data=main[main.scheme==scheme].set_index('multiplier').loc[selected]
        bottom=np.zeros(len(data)); x=np.arange(len(data))
        for field,label,color in [('energy_cost_yuan','电能量报价成本','#4477AA'),('up_reserve_cost_yuan','正备用报价成本','#EE7733'),('down_reserve_cost_yuan','负备用报价成本','#228833')]:
            values=data[field].to_numpy(); ax.bar(x,values,bottom=bottom,label=label,color=color,width=.6); bottom+=values
        for xx,total in zip(x,bottom): ax.text(xx,total+ymax*.012,f'{total:,.2f}',ha='center',fontsize=10)
        ax.set_xticks(x,[f'{v:g}倍' for v in selected]); ax.set(xlabel='备用需求倍率',ylabel='系统联合调度成本 / 元',ylim=(0,ymax))
        ax.legend(loc='upper left'); ax.grid(axis='y',alpha=.2)
        save(fig,f'{scheme.lower()}_system_cost',f'方案{1 if scheme=="S1" else 2}系统调度成本')
    (out/'figure_manifest.json').write_text(json.dumps(figures,ensure_ascii=False,indent=2),encoding='utf-8')
    return figures


def write_reserve_demand_report(result):
    m=result['metrics']; p=result['prices']; cfg=result['config']
    lines=['# 6.2.4 备用需求敏感性分析','',
        '两区域正、负备用需求相对于20.8、35.2 MW同比放缩；固定机组身份、容量、报价、风电误差、任务样本、网络与结算时长（1 h）。每个点独立重求电能量与备用联合LP。',
        '系统成本为电能量及正负备用的中标报价成本之和；备用统一价支付单独列示，不与优化目标混用。', '',
        '|方案|倍数|状态|系统成本/元|备用报价成本/元|备用统一价支付/元|DCO利润/元|固定加价分成/元|价差收益/元|',
        '|---|---:|---|---:|---:|---:|---:|---:|---:|']
    for r in m.itertuples():
        nums=[getattr(r,k) for k in ('system_cost_yuan','reserve_cost_yuan','reserve_payment_yuan','dco_profit_yuan','profit_markup_yuan','profit_spread_yuan')]
        lines.append(f'|{r.scheme}|{r.multiplier:g}|{r.status}|'+ '|'.join('—' if pd.isna(v) else f'{v:,.2f}' for v in nums)+'|')
    lines+=['','## 价格、成本及收益的实际变化','']
    for scheme in ('S1','S2'):
        rows=m[(m.scheme==scheme)&(m.status=='optimal')].sort_values('multiplier'); lo=rows.iloc[0]; hi=rows.iloc[-1]
        direction='非递减' if np.all(np.diff(rows.system_cost_yuan)>=-cfg['tolerance']) else '存在非单调变化'
        reserve_direction='非递减' if np.all(np.diff(rows.reserve_cost_yuan)>=-cfg['tolerance']) else '存在非单调变化'
        lines.append(f'{scheme}在已测可行点{lo.multiplier:g}～{hi.multiplier:g}倍，系统成本{direction}，由{lo.system_cost_yuan:,.2f}元变为{hi.system_cost_yuan:,.2f}元；备用报价成本{reserve_direction}，由{lo.reserve_cost_yuan:,.2f}元变为{hi.reserve_cost_yuan:,.2f}元。')
    for a in (1,2):
        rows=p.query("scheme == 'S2' and area == @a and direction == 'up' and status == 'optimal'").sort_values('multiplier')
        lines.append(f'S2区域{a}正备用价格：'+ '；'.join(f'{r.multiplier:g}倍为{r.price:.4f}元/(MW·h)' for r in rows.itertuples())+'。')
    rows=m.query("scheme == 'S2' and status == 'optimal'").sort_values('multiplier')
    lines.append('S2数据中心利润：'+'；'.join(f'{r.multiplier:g}倍为{r.dco_profit_yuan:.4f}元（中标{r.virtual_award_mw:g} MW）' for r in rows.itertuples())+'。')
    for previous,current in zip(list(rows.itertuples())[:-1],list(rows.itertuples())[1:]):
        if abs(current.virtual_award_mw-previous.virtual_award_mw)<=cfg['tolerance']:
            lines.append(f'{previous.multiplier:g}倍至{current.multiplier:g}倍，V10中标量均为{current.virtual_award_mw:g} MW；固定加价分成由{previous.profit_markup_yuan:.4f}元变为{current.profit_markup_yuan:.4f}元，价差收益增加{current.profit_spread_yuan-previous.profit_spread_yuan:.4f}元，净收益增加{current.dco_profit_yuan-previous.dco_profit_yuan:.4f}元。')
    first=rows.iloc[0]
    first_multiplier=float(first.multiplier)
    active=result['settlement'].query('multiplier == @first_multiplier and awarded_mw > 0').sort_values('segment')
    marginal=active.iloc[-1]
    if abs(marginal.clearing_price-marginal.lambda_joint)<=cfg['price_tolerance']:
        lines.append(f'最低已测{first.multiplier:g}倍需求的边际档为虚拟备用第{int(marginal.segment)}档，边际档价差收益为{marginal.profit_spread_yuan:.4f}元；全部已中标档合计价差收益仍为{first.profit_spread_yuan:.4f}元，说明前序低价档已有盈利空间。')
    lines+=['','逐档利润恒等式为：Π_DCO,k = φ_k r_k Δt × [λ_profit,k + (λ_clear − λ_joint,k)]，其中φ_k=λ_DCO,k/(λ_DCO,k+λ_GO,k)。',
        '当某个边际虚拟备用档的出清价等于其联合报价时，该档价差收益为零，仅有固定加价的分成；较早中标的低报价档仍可能获得正价差。出清价超过所有已中标虚拟档报价时，各档均可能获得价差收益，不能把边际档结论直接推广到全部档位。',
        '部分中标按实际容量计费；V10容量饱和后，收益还会随区域价格变化。逐档数据见settlement.csv。', '',
        '## 不可行与图表解释','',
        '本轮两方案从已测2倍起均不可行，无有效出清价、成本或利润。区域2普通备用机组为G6和G9，正负方向各合计60 MW（G8位于区域1）。2倍需求70.4 MW已超过该供给上限。S2区域2正备用虽有V10补充至90 MW，负备用仍仅60 MW，因而正负需求同比增长时仍不可行。infeasibility_iis.json记录每个失败点的一组不可行约束及变量上下界，capacity_limits.csv给出各区域方向的申报缺额；IIS不是唯一瓶颈证明。',
        '主图为两个区域各自的正备用价格，不存在把两区域合并后仍有效的单一系统价格。彩色线为1倍情景基准出力下的可用报价阶梯；黑线沿全部四项需求同比放缩路径重新联合优化，断点用实际求解细分至倍率容差'+str(cfg['curve_multiplier_tolerance'])+'。彩色阶梯仅为参照，黑线无需与其相交；不将区域价格解释为同比路径系统总成本的完整导数。',
        '在精确断点处对偶价格可能不唯一；price_audit.csv用单项需求左右微扰核对对偶边际价格。未测的可行性阈值不作精确推断。', '',
        f'计算验收：{int(result["checks"].passed.sum())}/{len(result["checks"])}通过。图、表和本说明均读取同一结果对象；不修改结果以强制单调。']
    prior_path=result['output_dir']/'prior_sections/ablation/acceptance.csv'
    if prior_path.exists():
        prior=pd.read_csv(prior_path); failed=prior[~prior.passed]
        if len(failed):
            lines += ['', '前文验收记录：'+str(len(failed))+'项历史源文件哈希与旧存档不一致（详见prior_sections/ablation/acceptance.csv）；保留既有工作区改动和历史对照，不刷新旧哈希来掩盖差异。本节独立核对当前源文件哈希及原有Markdown完整性。']
    path=result['output_dir']/'仿真说明与验算.md'; path.write_text('\n'.join(lines)+'\n',encoding='utf-8'); return path
