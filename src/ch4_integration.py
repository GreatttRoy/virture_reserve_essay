"""1030集成：保持原出清函数，通过独立接口接入报价、DR及结算。"""
from __future__ import annotations
import ast
import copy
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd
import gurobipy as gp
from gurobipy import GRB
from src.ch3_simulation import take_edf, empirical_cvar, new_model


def select_reserve_sets(config, scheme, thermal, virtual, area):
    """普通、配套、仅电能量身份互斥；energy_only_thermal缺省为空。"""
    chosen=copy.deepcopy(config['reserve_resource_sets'][scheme])
    ordinary=chosen['ordinary_thermal'];paired=chosen['paired_thermal'];active_virtual=chosen['virtual']
    energy_only=chosen.get('energy_only_thermal', [])
    identities=ordinary+paired+energy_only
    if len(set(identities))!=len(identities) or set(identities)!=set(thermal):
        raise ValueError('普通、配套与仅电能量火电须互斥并覆盖全部火电机组')
    if not set(active_virtual)<=set(virtual):raise ValueError('虚拟备用集合包含未知资源')
    eligible=ordinary+active_virtual
    return dict(**chosen,eligible=eligible,members={a:[g for g in eligible if area[g]==a] for a in (1,2)})


def load_source_config(root):
    """只读取1029首代码块的配置，不执行源笔记本、也不写其输出目录。"""
    nb=json.loads((Path(root)/'【1029】数据中心建模和虚拟备用报量报价.ipynb').read_text())
    code=next(''.join(c['source']) for c in nb['cells'] if c['cell_type']=='code')
    env={'np':np}
    for node in ast.parse(code).body:
        if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id in ('PARAMETERS','CH3_PARAMETERS') for t in node.targets):
            exec(compile(ast.Module(body=[node],type_ignores=[]),'<source-config>','exec'),env)
    return copy.deepcopy(env['PARAMETERS']),copy.deepcopy(env['CH3_PARAMETERS'])


def simulate_dr(p, samples, rho, reduction_mw, details=False):
    """零迁移EDF；14时只推迟原计划处理量，后续按当前可见队列处理。"""
    a=np.asarray(samples,float)
    if a.ndim==2:a=a[None]
    L,K,T=a.shape
    dt=p['dt'];h0=p['service_hour'];D=p['deadline'];tol=p['tolerance']
    cap=np.asarray(p['processing_limits'])*dt
    reduction=np.asarray(reduction_mw)*dt/np.asarray(p['alpha'])
    if np.any(reduction<0):raise ValueError('DR不能负削减')
    limit=T+int(np.ceil(a.sum(axis=(1,2)).max()/cap.min()))+D+2
    q=np.zeros_like(a);exp=np.zeros((L,K,limit));processed_total=np.zeros((L,K));accepted_total=np.zeros((L,K))
    rows=[];layers=[];states={};plans={};max_residual=0.;min_q=0.;past_exposure=None
    for h in range(limit):
        previous=q.copy()
        accepted=(a[:,:,h].copy() if h<T else np.zeros((L,K)))
        if h>=h0:accepted[:,1]*=rho
        if h<T:q[:,:,h]+=accepted
        if h==h0:
            states[h]=q.copy()
            past_exposure=exp.copy()
        planned=take_edf(q,cap)
        if h==h0:
            plans[h]=planned.copy()
            budget=planned.sum(axis=2)-reduction
            if budget.min() < -tol:raise ValueError('某样本14时基线处理量不足以交付DR')
            done=take_edf(q,np.maximum(budget,0))
        else:done=planned
        q-=done
        q[np.abs(q)<tol]=0
        residual=q-previous+done
        if h<T:residual[:,:,h]-=accepted
        max_residual=max(max_residual,float(np.abs(residual).max()));min_q=min(min_q,float(q.min()))
        accepted_total+=accepted;processed_total+=done.sum(axis=2)
        ages=h-np.arange(T)
        for b in np.flatnonzero(ages>=D):exp[:,:,ages[b]]+=q[:,:,b]
        if details:
            for k in range(K):
                rows.append(pd.DataFrame({'sample':np.arange(L),'center':('source','target')[k],
                    'hour':h,'accepted':accepted[:,k],'processed':done[:,k].sum(axis=1),
                    'remaining':q[:,k].sum(axis=1),'power_mw':p['alpha'][k]*done[:,k].sum(axis=1)/dt+p['beta'][k],
                    'migrated_out':0.,'migrated_in':0.,'balance_residual':np.max(np.abs(residual[:,k]),axis=1)}))
                if h>=h0:
                    for b in range(min(h+1,T)):
                        layers.append(pd.DataFrame({'sample':np.arange(L),'center':('source','target')[k],
                          'hour':h,'batch':b,'age':h-b,'previous_remaining':previous[:,k,b],
                          'accepted':accepted[:,k] if b==h else 0.,'processed':done[:,k,b],
                          'remaining':q[:,k,b],'queue_residual':residual[:,k,b]}))
        if h>=T-1 and q.max()<=tol:break
    else:raise RuntimeError('DR尾部没有清空')
    max_residual=max(max_residual,float(np.abs(accepted_total-processed_total).max()))
    if max_residual>tol*p['audit_tolerance_multiplier'] or min_q < -tol:raise AssertionError('DR任务守恒或非负性失败')
    result=dict(exposure=exp[:,:,:h+1],past_exposure=past_exposure,final_hour=h,states=states,plans=plans,max_residual=max_residual)
    if details:result.update(hourly=pd.concat(rows,ignore_index=True),layers=pd.concat(layers,ignore_index=True))
    return result


def dr_risk(p, exposure, baseline):
    n=max(exposure.shape[-1],baseline.shape[-1])
    ec=np.pad(exposure.sum(axis=1),((0,0),(0,n-exposure.shape[-1])))
    eb=np.pad(baseline.sum(axis=1),((0,0),(0,n-baseline.shape[-1])))
    c=empirical_cvar(ec,p['theta']);b=empirical_cvar(eb,p['theta']);d=np.arange(n)
    k=np.where(d>=p['deadline'],p['risk_base']*(1+p['risk_age_growth']*(d-p['deadline'])),0)
    table=pd.DataFrame(dict(age=d,kappa=k,baseline_cvar=b,response_cvar=c,positive_increment=np.maximum(c-b,0)))
    table['cost']=table.kappa*table.positive_increment
    return float(table.cost.sum()),table


def solve_dr(p,samples,rho,price,cap_mw):
    """5.7风险目标的随机LP上界；用因果EDF实现并核对界。两者相等才认定最优。

    LP允许各情景在14时后自由排程，故其收益是上界。实际执行只使用当前队列；
    若两者不等则明确失败，禁止把具有未来信息的排程当可执行策略。
    """
    a=np.asarray(samples);L,K,T=a.shape;dt=p['dt'];h0=p['service_hour'];D=p['deadline']
    baseline=simulate_dr(p,a,rho,[0.,0.])
    caps=np.asarray(cap_mw,float)
    if caps.shape!=(2,) or (caps<0).any():raise ValueError('DR上限必须是两个非负MW')
    caps=np.minimum(caps,baseline['plans'][h0].sum(axis=2).min(axis=0)*np.asarray(p['alpha'])/dt)
    worst=simulate_dr(p,a,rho,caps)
    end=max(worst['final_hour'],baseline['final_hour'])+1
    bcv=np.pad(empirical_cvar(baseline['exposure'].sum(axis=1),p['theta']),
               (0,max(0,end-baseline['exposure'].shape[-1])))
    m=new_model(p,'dr_no_migration_eq93_96')
    delta=m.addVars(range(K),lb=0,ub={k:float(caps[k]) for k in range(K)},name='delta_mw')
    remaining={};exposure={};capacity=np.asarray(p['processing_limits'])*dt
    for e in range(L):
        for k in range(K):
            by_hour={h:[] for h in range(h0,end)}
            for b in range(T):
                initial=baseline['states'][h0][e,k,b] if b<=h0 else a[e,k,b]*(rho if k==1 else 1.)
                if initial<=p['tolerance']:continue
                prior=float(initial)
                for h in range(max(h0,b),end):
                    x=m.addVar(lb=0,ub=float(initial),name=f'p_{e}_{k}_{b}_{h}')
                    r=m.addVar(lb=0,ub=float(initial),name=f'r_{e}_{k}_{b}_{h}')
                    m.addConstr(r+x==prior,name=f'queue_{e}_{k}_{b}_{h}')
                    by_hour[h].append(x);remaining[e,k,b,h]=r;prior=r
                    if h-b>=D:exposure.setdefault((e,h-b),[]).append(r)
                m.addConstr(prior==0,name=f'tail_{e}_{k}_{b}')
            for h,xs in by_hour.items():
                total=gp.quicksum(xs)
                if h==h0:
                    m.addConstr(total==float(baseline['plans'][h0][e,k].sum())-delta[k]*dt/p['alpha'][k],
                                name=f'dr_baseline_{e}_{k}')
                else:m.addConstr(total<=float(capacity[k]),name=f'capacity_{e}_{k}_{h}')
    riskterms=[]
    for d in range(D,end):
        eta=m.addVar(lb=0,name=f'eta_{d}');zs=[]
        for e in range(L):
            z=m.addVar(lb=0,name=f'zeta_{e}_{d}')
            historical=float(baseline['past_exposure'][e,:,d].sum())
            m.addConstr(z>=historical+gp.quicksum(exposure.get((e,d),[]))-eta,name=f'cvar_{e}_{d}');zs.append(z)
        inc=m.addVar(lb=0,name=f'positive_risk_{d}')
        m.addConstr(inc>=eta+gp.quicksum(zs)/((1-p['theta'])*L)-float(bcv[d]))
        riskterms.append(p['risk_base']*(1+p['risk_age_growth']*(d-D))*inc)
    m.setObjective(price*dt*gp.quicksum(delta.values())-gp.quicksum(riskterms),GRB.MAXIMIZE)
    m.optimize()
    if m.Status!=GRB.OPTIMAL:raise RuntimeError(f'DR LP status={m.Status}')
    reduction=np.array([delta[k].X for k in range(K)])
    upper=m.ObjVal
    actual=simulate_dr(p,a,rho,reduction,details=True)
    risk,table=dr_risk(p,actual['exposure'],baseline['exposure'])
    gross=float(price*dt*reduction.sum());net=gross-risk
    gap=upper-net
    result=dict(reduction_mw=reduction.tolist(),price=price,cap_mw=caps.tolist(),gross_revenue=gross,
        risk_cost=risk,net_revenue=net,lp_upper_bound=upper,causal_implementation_gap=gap,
        optimality_verified=bool(abs(gap)<=p.get('dr_optimality_tolerance',1e-4)),max_residual=actual['max_residual'],
        final_hour=actual['final_hour'],hourly=actual['hourly'],layers=actual['layers'],risk=table)
    m.dispose()
    return result


def settle_dco(offer,result,area,dt):
    """1029公式39、41、44、46：按实际中标段及成本贡献比例分成。"""
    price=float(result['requirements'][area,'up'].Pi/dt)
    rows=[]
    for k,row in enumerate(offer.itertuples()):
        award=float(result['q']['V10','up',k].X)
        phi=row.lambda_dco/(row.lambda_dco+row.lambda_go)
        revenue=price*award*dt
        rows.append(dict(segment=k+1,increment_mw=row.increment_mw,lambda_dco=row.lambda_dco,
            lambda_go=row.lambda_go,lambda_profit=row.lambda_profit,lambda_joint=row.lambda_joint,
            awarded_mw=award,clearing_price=price,phi_dco=phi,consortium_revenue=revenue,
            dco_revenue=phi*revenue,go_revenue=(1-phi)*revenue,dco_bid_cost=award*row.lambda_dco*dt))
    return pd.DataFrame(rows,columns=['segment','increment_mw','lambda_dco','lambda_go','lambda_profit',
        'lambda_joint','awarded_mw','clearing_price','phi_dco','consortium_revenue',
        'dco_revenue','go_revenue','dco_bid_cost'])


def network_diagnostics(ns,full=None):
    """对9点逐线重算潮流，保留所有样本；拥堵由限值/对偶判断。"""
    full=ns['FULL'] if full is None else full
    rows=[]
    for scheme,result in full.items():
        chosen=result['reserve_sets'] if 'reserve_sets' in result else ns['reserve_sets'](0 if scheme=='S1' else 1)
        base=ns['WIND']-ns['LOAD'];base=base.copy()
        for g,v in result['p'].items():base[ns['BUS'][g]-1]+=v.X
        for idx,ws in enumerate(ns['SCENARIOS']):
            injection=base.copy()
            for a,w in zip((1,2),ws):
                wb=int(ns['wind_table'].loc[ns['wind_table'].area==a,'bus'].iloc[0])
                injection[wb-1]+=w
                for g in chosen['members'][a]:injection[ns['BUS'][g]-1]-=result['tau'][g,'-' if w<=0 else '+'].X*w
            flows=ns['H']@injection+ns['FLOW_OFFSET']
            for l,f in enumerate(flows):
                lim=ns['LINE_LIMIT'][l]
                rows.append(dict(scheme=scheme,scenario=idx,line=l+1,
                    from_bus=int(ns['case']['branch'][l,0])+1,to_bus=int(ns['case']['branch'][l,1])+1,
                    flow_mw=f,limit_mw=lim,utilization=abs(f)/lim,headroom_mw=lim-abs(f)))
    return pd.DataFrame(rows)


def line_duals(ns,result):
    """原鲁棒线路约束的上下限对偶绝对值和；不将零对偶的紧约束称为经济拥堵。"""
    values=np.zeros(len(ns['H']))
    for c in result['model'].getConstrs():
        name=c.ConstrName
        if name.startswith(('eq9_upper_','eq9_lower_','eq29_robust_upper_','eq32_robust_lower_')):
            values[int(name.rsplit('_',1)[1])]+=abs(c.Pi)
    return values


def run_integration(ns,chapter3,config):
    """实验编排。原LP/Benders函数由notebook传入，所有试验后恢复主参数。"""
    from src.ch3_simulation import compute_offer_curve,build_offers
    root=Path(ns['ROOT']);out=root/config['output_dir'];out.mkdir(parents=True,exist_ok=True)
    p=copy.deepcopy(chapter3['parameters']);samples=chapter3['samples'];forecast=chapter3['forecast']
    p['dr_optimality_tolerance']=config['dr_optimality_tolerance']
    mode=config['offer_mode'];offer=chapter3['offers'].query('mode == @mode').copy().reset_index(drop=True)
    rho=float(chapter3['admissions'].query('mode == @mode and migration_gb == 0').iloc[0].baseline_rho)
    if not np.allclose(offer[['increment_mw','lambda_joint']],ns['B_total']):raise AssertionError('报价接口不一致')
    if not (len(offer)==3 and np.allclose(offer.increment_mw,10)):raise ValueError('保留原算法时须为三段各10MW')
    offer.to_csv(out/'input_offer.csv',index=False)
    main_dr=solve_dr(p,samples,rho,config['dr_price'],config['dr_cap_mw'])
    settlement=settle_dco(offer,ns['FULL']['S2'],ns['AREA']['V10'],p['dt'])
    settlement.to_csv(out/'dco_settlement.csv',index=False)
    net=network_diagnostics(ns);net.to_csv(out/'network_scenarios.csv',index=False)
    dual_rows=[]
    membership=[];set_definitions={}
    for name,res in ns['FULL'].items():
        dual_rows.extend(dict(scheme=name,line=i+1,absolute_dual_yuan_per_mw=v) for i,v in enumerate(line_duals(ns,res)))
        selected=ns['reserve_sets'](0 if name=='S1' else 1);set_definitions[name]=selected
        for g in ns['RESOURCES']:
            membership.append(dict(scheme=name,resource=g,bus=ns['BUS'][g],
                energy_participant=g in ns['THERMAL'],ordinary_thermal=g in selected['ordinary_thermal'],
                paired_thermal=g in selected['paired_thermal'],virtual=g in selected['virtual'],
                reserve_participant=g in selected['eligible'],
                ordinary_up_mw=res['r'][g,'up'].X,ordinary_down_mw=res['r'][g,'down'].X,
                deficit_participation=res['tau'][g,'-'].X,surplus_participation=res['tau'][g,'+'].X))
    (out/'reserve_resource_sets.json').write_text(json.dumps(set_definitions,ensure_ascii=False,indent=2)+'\n')
    pd.DataFrame(membership).to_csv(out/'reserve_eligibility.csv',index=False)
    pd.DataFrame(dual_rows).to_csv(out/'line_duals.csv',index=False)
    ds={k:v for k,v in main_dr.items() if k not in ('hourly','layers','risk')}
    (out/'dr_summary.json').write_text(json.dumps(ds,ensure_ascii=False,indent=2)+'\n')
    for field in ('hourly','layers','risk'):main_dr[field].to_csv(out/f'dr_{field}.csv.gz',index=False,compression='gzip')
    baseline_dr=simulate_dr(p,samples,rho,[0.,0.],details=True)
    baseline_dr['hourly'].to_csv(out/'dr_baseline_hourly.csv.gz',index=False,compression='gzip')
    # 实际中标量的任务迁移成本，作为独立物理成本诊断；图6按式（97）报价成本。
    awarded=float(settlement.awarded_mw.sum())
    pc={**p,'migration_scan_gb':sorted(set([0.,awarded*p['dt']/p['alpha'][0]*p['task_size_gb']]))}
    actual=compute_offer_curve(pc,forecast,samples,mode)
    actual['costs'].to_csv(out/'actual_award_costs.csv',index=False)
    for field in ('summary','layers','audit'):
        actual['runs'][pc['migration_scan_gb'][-1]][field].to_csv(out/f'actual_award_{field}.csv.gz',index=False,compression='gzip')
    dco_actual_cost=float(actual['costs'].iloc[-1].dco_cost)
    dco_bid_cost=float(sum(row.awarded_mw*row.lambda_dco*p['dt'] for row in settlement.itertuples()))
    dco_revenue=float(settlement.dco_revenue.sum())
    dco_bid_profit=dco_revenue-dco_bid_cost
    finance=pd.DataFrame([
        dict(scheme='S1',gross_income=main_dr['gross_revenue'],risk_cost=main_dr['risk_cost'],
             opportunity_cost=0.,migration_cost=0.,incremental_cost=main_dr['risk_cost'],
             bid_price_cost=np.nan,simulated_incremental_cost=main_dr['risk_cost'],
             net_income=main_dr['net_revenue'],net_income_by_simulated_cost=main_dr['net_revenue'],
             main_bar_income=main_dr['net_revenue']),
        dict(scheme='S2',gross_income=dco_revenue,
             risk_cost=float(actual['costs'].iloc[-1].risk_cost),
             opportunity_cost=float(actual['costs'].iloc[-1].opportunity_cost),
             migration_cost=float(actual['costs'].iloc[-1].migration_cost),
             incremental_cost=dco_bid_cost,bid_price_cost=dco_bid_cost,
             simulated_incremental_cost=dco_actual_cost,
             net_income=dco_bid_profit,net_income_by_simulated_cost=dco_revenue-dco_actual_cost,
             main_bar_income=dco_bid_profit)])
    finance.to_csv(out/'dc_income_comparison.csv',index=False)
    comparison=ns['summary'].copy()
    comparison['dr_net_income']=[main_dr['net_revenue'] if s=='S1' else 0. for s in comparison.scheme]
    comparison['comparison_cost']=comparison.total_cost-comparison.dr_net_income
    comparison['reserve_cost']=comparison.up_reserve_cost+comparison.down_reserve_cost
    comparison.to_csv(out/'scheme_comparison.csv',index=False)
    s=comparison.set_index('scheme');ratios=[]
    for key,label in [('total_cost','电力出清成本'),('comparison_cost','扣除DR净收益的比较成本'),
                      ('up_reserve_cost','正备用成本'),('reserve_cost','正负备用合计成本')]:
        v1=float(s.loc['S1',key]);v2=float(s.loc['S2',key])
        ratios.append(dict(metric=key,label=label,S1=v1,S2=v2,saving=v1-v2,saving_fraction=(v1-v2)/v1))
    ratios=pd.DataFrame(ratios);ratios.to_csv(out/'saving_ratios.csv',index=False)
    # 主基准与独立经济情景，参数只由首代码块指定，无自动择优覆盖。
    econ=[];risk_offers=[];dr_cases={}
    for risk_base in config['risk_bases']:
        pr={**p,'risk_base':risk_base}
        if risk_base==p['risk_base']:
            current_offer=offer;full=ns['FULL'];dispose=False
        else:
            curve=compute_offer_curve(pr,forecast,samples,mode)
            curve['costs'].to_csv(out/f'risk_{risk_base:g}_cost_scan.csv',index=False)
            current_offer=build_offers(pr,curve['costs']).query('mode == @mode').reset_index(drop=True)
            old_prices=copy.deepcopy(ns['RESERVE_PRICE']);old_out=ns['OUT']
            try:
                ns['RESERVE_PRICE']['V10']=current_offer.lambda_joint.tolist()
                ns['OUT']=out/f'risk_{risk_base:g}';ns['OUT'].mkdir(exist_ok=True)
                full={f'S{i+1}':ns['solve_full'](i) for i in (0,1)}
            finally:ns['RESERVE_PRICE']=old_prices;ns['OUT']=old_out
            dispose=True
        risk_offers.append(current_offer.assign(risk_base=risk_base))
        allocation=settle_dco(current_offer,full['S2'],ns['AREA']['V10'],p['dt'])
        allocation.to_csv(out/f'risk_{risk_base:g}_settlement.csv',index=False)
        dr_price_cases=sorted(set(config['dr_prices']) | {config['dr_price']})
        cases=([(x,total) for x in dr_price_cases for total in config['dr_total_caps']]
               if risk_base==p['risk_base'] else [(config['dr_price'],sum(config['dr_cap_mw']))])
        for price,total in cases:
            key=(risk_base,price,total)
            dr=(main_dr if key==(p['risk_base'],config['dr_price'],sum(config['dr_cap_mw']))
                else solve_dr(pr,samples,rho,price,[total/2]*2))
            case_dir=out/'economic_cases'/f'risk{risk_base:g}_price{price:g}_cap{total:g}';case_dir.mkdir(parents=True,exist_ok=True)
            for field in ('hourly','layers','risk'):dr[field].to_csv(case_dir/f'{field}.csv.gz',index=False,compression='gzip')
            meta={k:v for k,v in dr.items() if k not in ('hourly','layers','risk')}
            (case_dir/'parameters_and_results.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
            dr_cases[key]=meta
            v1=full['S1']['model'].ObjVal-dr['net_revenue'];v2=full['S2']['model'].ObjVal
            income=float(allocation.dco_revenue.sum())
            bid_cost=float((allocation.awarded_mw*allocation.lambda_dco*p['dt']).sum())
            profit=income-bid_cost
            econ.append(dict(risk_base=risk_base,g=p['opportunity_profit_per_task'],dr_price=price,dr_total_cap=total,
                 dr_delivered_mw=sum(dr['reduction_mw']),dr_gross=dr['gross_revenue'],dr_risk=dr['risk_cost'],
                 dr_net=dr['net_revenue'],dco_income=income,dco_bid_cost=bid_cost,dco_bid_profit=profit,
                 S1_comparison_cost=v1,S2_comparison_cost=v2,
                 net_cost_saving=v1-v2,income_advantage=profit-dr['net_revenue'],
                 cost_target_passed=v2<v1,income_target_passed=profit>dr['net_revenue'],
                 dr_optimality_verified=dr['optimality_verified'],dr_implementation_gap=dr['causal_implementation_gap']))
            print(f'经济扫描 risk={risk_base:g}, DR价格={price:g}, 上限={total:g}: 净收益差={profit-dr["net_revenue"]:.2f}',flush=True)
        if dispose:
            for res in full.values():res['model'].dispose()
    economy=pd.DataFrame(econ);economy.to_csv(out/'economic_sensitivity.csv',index=False)
    pd.concat(risk_offers,ignore_index=True).to_csv(out/'risk_sensitivity_offers.csv',index=False)
    # 逐条线路修改，基准最坏潮流取两方案/9场景的共同最大值。
    network_cases=[];network_details=[];network_dir=out/'network_sensitivity';network_dir.mkdir(exist_ok=True)
    old_limit=ns['LINE_LIMIT'].copy();old_out=ns['OUT'];old_full=ns['FULL']
    envelope=net.groupby('line').flow_mw.agg(lambda x:abs(x).max())
    try:
        for line,worst in envelope.items():
            for factor in config['line_factors']:
                ns['LINE_LIMIT']=old_limit.copy();ns['LINE_LIMIT'][int(line)-1]=float(worst*factor)
                ns['OUT']=network_dir/f'line{int(line):02d}_factor{factor:g}';ns['OUT'].mkdir(exist_ok=True)
                limits_hash=hashlib.sha256(ns['LINE_LIMIT'].tobytes()).hexdigest()
                for switch in (0,1):
                    # 与solve_full相同建模函数；保留不可行状态而不中断整个扫描。
                    model=ns['new_model'](f'line{line}_f{factor}_S{switch+1}')
                    power,energy,ec=ns['add_energy'](model)
                    rec=ns['add_recourse'](model,power,switch)
                    model.setObjective(ec+rec['cost'],GRB.MINIMIZE);model.optimize()
                    row=dict(line=int(line),factor=factor,limit_mw=float(worst*factor),scheme=f'S{switch+1}',
                        status=int(model.Status),feasible=model.Status==GRB.OPTIMAL,limits_sha256=limits_hash,
                        cost=np.nan,selected_line_utilization=np.nan,min_headroom_mw=np.nan,
                        selected_line_dual=np.nan,congested_lines=0,max_violation_mw=np.nan,inactive_resource_max=np.nan)
                    if model.Status==GRB.OPTIMAL:
                        res=dict(model=model,p=power,e=energy,energy_cost=ec,**rec)
                        diag=network_diagnostics(ns,{row['scheme']:res})
                        dv=line_duals(ns,res)
                        row.update(cost=model.ObjVal,selected_line_utilization=float(diag.query('line == @line').utilization.max()),
                            min_headroom_mw=float(diag.headroom_mw.min()),selected_line_dual=float(dv[int(line)-1]),
                            congested_lines=int((dv>config['dual_tolerance']).sum()),
                            max_violation_mw=max(0.,float(-diag.headroom_mw.min())),
                            inactive_resource_max=max([abs(rec['r'][g,d].X) for g in ns['RESOURCES'] if g not in ns['reserve_sets'](switch)['eligible'] for d in ['up','down']]+
                                [abs(rec['tau'][g,sigma].X) for g in ns['RESOURCES'] if g not in ns['reserve_sets'](switch)['eligible'] for sigma in ['-','+']]+[0.]))
                        diag['changed_line']=line;diag['factor']=factor;network_details.append(diag)
                        pd.DataFrame([dict(resource=g,power_mw=v.X) for g,v in power.items()]).to_csv(ns['OUT']/f'S{switch+1}_dispatch.csv',index=False)
                    elif model.Status==GRB.INFEASIBLE:
                        model.computeIIS();model.write(str(ns['OUT']/f'S{switch+1}_iis.ilp'))
                    else:raise RuntimeError(f'线路扫描非预期求解状态{model.Status}')
                    network_cases.append(row);model.dispose()
        print('逐线路敏感性完成：',len(network_cases),'个模型',flush=True)
    finally:ns['LINE_LIMIT']=old_limit;ns['OUT']=old_out;ns['FULL']=old_full
    network_cases=pd.DataFrame(network_cases);network_cases.to_csv(out/'network_sensitivity.csv',index=False)
    pair_rows=[]
    for (line,factor),group in network_cases.groupby(['line','factor']):
        pair=group.set_index('scheme');a,b=pair.loc['S1'],pair.loc['S2']
        pair_rows.append(dict(line=line,factor=factor,limit_mw=a.limit_mw,S1_feasible=bool(a.feasible),S2_feasible=bool(b.feasible),
            S1_dual=a.selected_line_dual,S2_dual=b.selected_line_dual,
            S1_utilization=a.selected_line_utilization,S2_utilization=b.selected_line_utilization,
            S1_headroom_mw=a.limit_mw*(1-a.selected_line_utilization),S2_headroom_mw=b.limit_mw*(1-b.selected_line_utilization)))
    network_pairs=pd.DataFrame(pair_rows);network_pairs.to_csv(out/'network_pair_comparison.csv',index=False)
    if network_details:pd.concat(network_details,ignore_index=True).to_csv(out/'network_sensitivity_flows.csv.gz',index=False,compression='gzip')
    checks=[]
    def check(name,value,detail):checks.append(dict(check=name,passed=bool(value),detail=str(detail)))
    check('原LP与Benders等既有验证',ns['report']['all_passed'],len(ns['AUDITS']))
    check('报价逐档直接接入',np.allclose(offer.lambda_joint,ns['RESERVE_PRICE']['V10']),offer.lambda_joint.tolist())
    check('主实验机会利润保持显式配置',p['opportunity_profit_per_task']==config['expected_g'],p['opportunity_profit_per_task'])
    check('普通与配套火电申报前互斥',all(not(set(z['ordinary_thermal'])&set(z['paired_thermal'])) for z in set_definitions.values()),set_definitions)
    check('S1普通包含G2且配套空集','G2' in set_definitions['S1']['ordinary_thermal'] and not set_definitions['S1']['paired_thermal'],set_definitions['S1'])
    check('S2普通剔除G2且配套包含G2','G2' not in set_definitions['S2']['ordinary_thermal'] and 'G2' in set_definitions['S2']['paired_thermal'],set_definitions['S2'])
    s2=ns['FULL']['S2']
    check('S2的G2普通正负备用及参与系数均零',max(abs(s2['r']['G2',d].X) for d in ['up','down'])<config['validation_tolerance'] and max(abs(s2['tau']['G2',sigma].X) for sigma in ['-','+'])<config['validation_tolerance'],'r+、r-、chi-、chi+')
    check('S2的G2保留电能量出清','G2' in s2['p'] and s2['p']['G2'].X>config['validation_tolerance'],s2['p']['G2'].X)
    leaked=[]
    for c in s2['model'].getConstrs():
        if c.ConstrName.startswith(('eq1112_requirement_','eq17_participation_','eq3031_split_')):
            row=s2['model'].getRow(c)
            if any(row.getVar(i).VarName.startswith(('tau[G2,','r[G2,')) for i in range(row.size())):leaked.append(c.ConstrName)
    check('区域需求与鲁棒响应约束不含退出机组',not leaked,leaked)
    check('身份非出清变量且保持线性规划',all(z['model'].NumIntVars==0 and z['model'].NumQConstrs==0 and z['model'].NumQNZs==0 for z in ns['FULL'].values()),'外生集合；无二元、二次变量或约束')
    check('配套GO与普通报价保持各自原值',np.allclose(ns['B_GO'],config['ordinary_go_curve']) and np.allclose(p['generator_curve'],config['paired_go_curve']),p['generator_curve'])
    check('公式46与分段求和一致',abs(finance.iloc[1].gross_income-settlement.dco_revenue.sum())<1e-7,finance.iloc[1].gross_income)
    check('公式97按中标档位计算DCO利润',abs(finance.iloc[1].main_bar_income-(dco_revenue-sum(row.awarded_mw*row.lambda_dco*p['dt'] for row in settlement.itertuples())))<1e-7,
          dict(revenue=dco_revenue,bid_cost=dco_bid_cost,profit=dco_bid_profit))
    check('式97报价成本与分段成本回算一致',abs(dco_bid_cost-settlement.dco_bid_cost.sum())<1e-7,dco_bid_cost)
    check('分成收入守恒',np.max(abs(settlement.dco_revenue+settlement.go_revenue-settlement.consortium_revenue))<1e-7,'DCO+GO=联合体')
    check('DR只扣一次联合风险',abs(main_dr['gross_revenue']-main_dr['risk_cost']-main_dr['net_revenue'])<1e-7,ds)
    check('DR零迁移',main_dr['hourly'][['migrated_out','migrated_in']].abs().to_numpy().max()==0,'两个方向均为零')
    check('DR逐层守恒',main_dr['max_residual']<config['validation_tolerance'],main_dr['max_residual'])
    check('DR因果执行达到优化上界',main_dr['optimality_verified'],main_dr['causal_implementation_gap'])
    check('DR处理能力',all(main_dr['hourly'].query('center == @c').processed.max()<=p['processing_limits'][k]*p['dt']+config['validation_tolerance'] for k,c in enumerate(('source','target'))),'源/目标逐时上限')
    final_hour=main_dr['final_hour'];service_hour=p['service_hour'];cutoff=config['nonanticipation_hour']
    check('DR尾部清空',main_dr['hourly'].query('hour == @final_hour').remaining.max()<config['validation_tolerance'],final_hour)
    base_at_h=baseline_dr['hourly'].query('hour == @service_hour').pivot(index='sample',columns='center',values='power_mw')
    dr_at_h=main_dr['hourly'].query('hour == @service_hour').pivot(index='sample',columns='center',values='power_mw')
    check('DR各样本实际削减与承诺一致',np.allclose((base_at_h-dr_at_h)[['source','target']],np.asarray(main_dr['reduction_mw'])[None,:]),main_dr['reduction_mw'])
    # 固定策略与削减承诺后，只扰动未来到达；更早运行必须完全相同。
    future=samples.copy();future[:,:,config['nonanticipation_hour']+1:]*=config['future_arrival_factor']
    pert=simulate_dr(p,future,rho,main_dr['reduction_mw'],details=True)
    before=['accepted','processed','remaining']
    check('DR执行非预见性',np.allclose(main_dr['hourly'].query('hour <= @cutoff')[before],pert['hourly'].query('hour <= @cutoff')[before]),'固定提前决策，不使用未来实际到达')
    zero=solve_dr(p,samples,rho,config['dr_price'],[0.,0.])
    check('零DR成本收益边界',abs(zero['net_revenue'])<config['validation_tolerance'] and zero['optimality_verified'],zero['net_revenue'])
    # 配套机组不能对同一可用容量重复承诺：实际中标另作物理核对，不新增模型约束。
    support=awarded*p['alpha'][1]/p['alpha'][0]
    ordinary=ns['FULL']['S2']['r']['G2','up'].X
    check('实际中标配套容量无重复超售',ordinary+support<=sum(x[0] for x in p['generator_curve'])+config['validation_tolerance'],dict(ordinary=ordinary,virtual_support=support))
    paired_energy=ns['FULL']['S2']['p']['G2'].X
    check('配套机组实际中标量满足火电出力上限',paired_energy+support<=500+config['validation_tolerance'],dict(energy_mw=paired_energy,support_mw=support,maximum_mw=500))
    check('实际中标不超过节点可削减计算负荷',awarded<=ns['LOAD'][ns['BUS']['V10']-1]-p['beta'][0]+config['validation_tolerance'],awarded)
    check('敏感性两方案相同线路参数',network_cases.groupby(['line','factor']).limits_sha256.nunique().max()==1,'共同线路限值哈希')
    check('敏感性可行解逐场景线路安全',network_cases.query('feasible').max_violation_mw.max()<config['validation_tolerance'],network_cases.max_violation_mw.max())
    check('线路敏感性未申报资源响应均为零',network_cases.query('feasible').inactive_resource_max.max()<config['validation_tolerance'],network_cases.inactive_resource_max.max())
    # 源文件完整性，而非只核对Markdown。
    hashes=json.loads((out/'baselines/source_hashes.json').read_text())
    for file,h in hashes.items():check('源文件未修改:'+file,hashlib.sha256((root/file).read_bytes()).hexdigest()==h,h)
    checks=pd.DataFrame(checks);checks.to_csv(out/'acceptance.csv',index=False)
    targets=pd.DataFrame([
        dict(target='扣DR后方案2成本更低',passed=bool(s.loc['S2','comparison_cost']<s.loc['S1','comparison_cost'])),
        dict(target='公式97利润高于DR净收益',passed=bool(finance.iloc[1].main_bar_income>finance.iloc[0].main_bar_income)),
        dict(target='基准存在经济拥堵',passed=bool(pd.DataFrame(dual_rows).absolute_dual_yuan_per_mw.max()>config['dual_tolerance']))])
    targets.to_csv(out/'experiment_targets.csv',index=False)
    (out/'parameters.json').write_text(json.dumps(dict(integration=config,chapter3=p,baseline_admission_ratio=rho),ensure_ascii=False,indent=2)+'\n')
    result=dict(output_dir=out,dr=ds,finance=finance,comparison=comparison,ratios=ratios,settlement=settlement,
        economy=economy,network=net,network_cases=network_cases,network_pairs=network_pairs,checks=checks,targets=targets,parameters=p,config=config)
    (out/'run_manifest.json').write_text(json.dumps(dict(python=__import__('sys').executable,gurobi=list(gp.gurobi.version()),
        calculation_passed=bool(checks.passed.all()),experiment_targets_passed=bool(targets.passed.all()),
        common_input_sha256=ns['INPUT_HASH'],source_hashes=hashes,
        code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()),ensure_ascii=False,indent=2)+'\n')
    # 基线文件可能由用户自行修改；保留哈希差异，但不将其误判为数学验算失败。
    failed=checks[(~checks.passed) & (~checks.check.str.startswith('源文件未修改:'))]
    if not failed.empty:raise AssertionError(failed.to_string(index=False))
    return result
