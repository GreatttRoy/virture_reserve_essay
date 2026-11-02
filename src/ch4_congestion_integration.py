"""六机组总仿真：真实任务报价→共享备用出清→服务区域结算→DCO利润。"""
from copy import deepcopy
from pathlib import Path
import hashlib
import json
import re
import sys
import numpy as np
import pandas as pd
from . import congestion_clearing as market
from .ch4_integration import solve_dr,simulate_dr
from .ch3_simulation import compute_offer_curve,build_offers


def attach_offer(config,chapter3):
    c=deepcopy(config)
    mode=c.pop('offer_mode','queued')
    offer=chapter3['offers'][chapter3['offers']['mode']==mode].copy()
    offer=offer.reset_index(drop=True)
    if len(offer)!=3 or not np.allclose(offer.increment_mw,c['reserve_segment_mw']):raise ValueError('本算例保留三档各10MW报价')
    c['reserve_prices']['V10']=offer.lambda_joint.astype(float).tolist()
    return c,offer


def settle_resources(data,result):
    """服务区域价格乘服务容量；与资源所在地报价成本分开。"""
    rows=[];dt=data['config']['dt_hours']
    for (g,a,d),amount in result['allocation'].items():
        price=result['reserve_price'][a,d]
        rows.append(dict(scheme=result['scheme'],resource=g,source_area=data['area'][g],service_area=a,direction=d,
                         reserve_mw=amount,price=price,hours=dt,payment=amount*price*dt))
    return pd.DataFrame(rows)


def settle_virtual(data,result,offer):
    """式39/39a/44/46/97：先区域结算，再按实际中标容量分档。"""
    dt=data['config']['dt_hours'];award=result['r'].get(('V10','up'),0.)
    by_area=[(a,result['allocation'].get(('V10',a,'up'),0.),result['reserve_price'][a,'up']) for a in (1,2)]
    income=sum(amount*price*dt for _,amount,price in by_area)
    rows=[];details=[]
    for k,row in enumerate(offer.itertuples()):
        q=result['q'].get(('V10','up',k),0.);weight=q/award if award>1e-8 else 0.
        revenue=income*weight;phi=row.lambda_dco/(row.lambda_dco+row.lambda_go)
        rows.append(dict(segment=k+1,increment_mw=row.increment_mw,awarded_mw=q,income_weight=weight,
            lambda_dco=row.lambda_dco,lambda_go=row.lambda_go,lambda_profit=row.lambda_profit,lambda_joint=row.lambda_joint,
            effective_clearing_price=income/(award*dt) if award>1e-8 else 0.,phi_dco=phi,
            consortium_revenue=revenue,dco_revenue=phi*revenue,go_revenue=(1-phi)*revenue,dco_bid_cost=q*row.lambda_dco*dt))
        for a,amount,price in by_area:
            details.append(dict(segment=k+1,service_area=a,allocated_mw=amount*weight,price=price,payment=amount*weight*price*dt))
    return pd.DataFrame(rows),pd.DataFrame(details)


def target_table(data,results,frames,finance,config):
    rows=[];tol=config['validation_tolerance'];prices=data['config'];s1,s2=results['S1'],results['S2']
    def add(name,passed,actual,threshold):rows.append(dict(target=name,passed=bool(passed),actual=float(actual),threshold=float(threshold)))
    t=frames['congestion_table'];t1=t.query('scheme=="S1" and is_tie');t2=t.query('scheme=="S2"')
    count=int(t1.economic_congestion.sum());add('S1至少两条联络线经济阻塞',count>=2,count,2)
    # 全部场景下上下限都留余量；不把零影子价格的紧约束当成已释放余量。
    margin=float(t2.headroom_mw.min());add('S2全部线路至少1MW余量',margin>=config['min_headroom_mw']-tol,margin,config['min_headroom_mw'])
    dual=max(abs(row['upper_pi'])+abs(row['lower_pi']) for row in s2['network_duals']);add('S2网络影子价格为零',dual<=config['dual_tolerance'],dual,config['dual_tolerance'])
    scenarios=frames['scenarios'].query('scheme=="S2"');lo,hi=prices['section_bounds_mw']
    secmargin=min(float(scenarios.actual_tie_mw.min()-lo),float(hi-scenarios.actual_tie_mw.max()));add('S2断面至少1MW余量',secmargin>=config['min_headroom_mw']-tol,secmargin,config['min_headroom_mw'])
    internal=float(t.query('scheme=="S1" and not is_tie').headroom_mw.min());add('S1内部线路不阻塞',internal>tol,internal,tol)
    saving=(s1['objective']-s2['objective'])/s1['objective'];add('系统调度成本节省超过1%',saving>config['min_saving_fraction'],saving,config['min_saving_fraction'])
    c=frames['regional_costs'].query('scheme=="S1"').set_index('area');ratio=float(c.loc[2,'total_cost']/c.loc[1,'total_cost'])
    add('S1区域2报价成本至少高10%',ratio>=config['min_region_cost_ratio'],ratio,config['min_region_cost_ratio'])
    f=finance.set_index('scheme');p1=float(f.loc['S1','net_income']);p2=float(f.loc['S2','net_income'])
    add('S2利润为正',p2>0,p2,0)
    gap=p2-p1;needed=config['min_profit_improvement']*max(abs(p1),1.)
    add('S2利润至少比S1高10%',gap>=needed,gap,needed)
    base=float(frames['transfer_comparison'].query('scheme=="S1"').base_tie_mw.iloc[0]);add('S1区域1向区域2送电',base>tol,base,0)
    add('S2虚拟备用中标',s2['r'].get(('V10','up'),0.)>tol,s2['r'].get(('V10','up'),0.),0)
    return pd.DataFrame(rows)


def formula_mapping(notebook):
    def extract(path):
        n=json.loads(Path(path).read_text())
        text='\n'.join(''.join(c['source']) for c in n['cells'] if c['cell_type']=='markdown')
        result={}
        for b in re.findall(r'\$\$(.*?)\$\$',text,re.S):
            match=re.search(r'\\tag\{([^}]+)\}',b) or re.search(r'\((\d+[a-z]?)\)\s*$',b.strip())
            if match:result[match.group(1)]=b.strip()
        return result
    current=extract(notebook)
    baseline=extract(Path('outputs/ch4_congestion_1101/baselines/before.ipynb'))
    rows=[]
    for number,relation in current.items():
        base=int(re.match(r'\d+',number).group())
        if base not in (39,97) and not 48<=base<=92:continue
        if base==39 or base==97:
            code='ch4_congestion_integration.settle_resources / settle_virtual / run_integration'
            verify='服务区域支付、分档比例、DCO/GO守恒、零中标及式97回算'
        elif base<=55:
            code='congestion_clearing.prepare / add_energy'
            verify='报价成本、基准平衡、出力及爬坡独立复核'
        elif base<=66:
            code='congestion_clearing.add_recourse / solve / price_audit'
            verify='九顶点响应与网络、相角/PTDF、价格双向微扰'
        elif base<=88:
            code='congestion_clearing.benders'
            verify='完整LP目标比较、上下界、最优性割和Farkas可行性割验证'
        else:
            code='congestion_clearing.add_recourse'
            verify='参与集合、配套GO、虚拟备用偏差方向及容量覆盖'
        old=baseline.get(number,'')
        rows.append(dict(formula_id=number,baseline_relation=old,original_relation=relation,
            execution_relation=relation,change_type='新增' if not old else ('保持' if old==relation else '修订'),
            implementation=code,verification=verify,authority='用户确认同步及按中标容量比例分摊'))
    return pd.DataFrame(rows)


def run_clearing(config,chapter3,notebook):
    c,offer=attach_offer(config,chapter3);data=market.prepare(c);out=Path(c['output_dir']);out.mkdir(parents=True,exist_ok=True)
    results={s:market.solve(data,s) for s in c['reserve_resource_sets']}
    if any(r['status']!=2 for r in results.values()):raise RuntimeError('主场景出清不可行，不能继续结算')
    benders={s:market.benders(data,s) for s in results};frames=market.collect(data,results,benders)
    frames['price_audit']=market.price_audit(data,results);frames['formula_audit']=formula_mapping(notebook)
    if not frames['price_audit'].passed.all():raise AssertionError('价格微扰核验失败')
    if not frames['acceptance'].passed.all():raise AssertionError(frames['acceptance'].query('not passed').to_string(index=False))
    frames['resource_settlement']=pd.concat([settle_resources(data,r) for r in results.values()],ignore_index=True)
    settlement,detail=settle_virtual(data,results['S2'],offer)
    frames['dco_settlement']=settlement;frames['dco_service_segment_settlement']=detail;frames['input_offer']=offer
    for name,frame in frames.items():frame.to_csv(out/f'{name}.csv',index=False)
    for s,r in results.items():
        r['model'].write(str(out/f'{s}_full.lp'));(out/f'{s}_benders_cuts.json').write_text(json.dumps(benders[s]['cuts'],ensure_ascii=False,indent=2)+'\n')
    (out/'simulation_parameters.json').write_text(json.dumps(c,ensure_ascii=False,indent=2)+'\n')
    return dict(data=data,results=results,benders=benders,frames=frames,offer=offer,out=out,config=c)


def actual_award_cost(p,forecast,samples,mode,awarded,out=None):
    point=awarded*p['dt']/p['alpha'][0]*p['task_size_gb']
    pc={**p,'migration_scan_gb':sorted(set([0.,point]))}
    actual=compute_offer_curve(pc,forecast,samples,mode)
    if out is not None:
        out=Path(out);out.mkdir(parents=True,exist_ok=True);actual['costs'].to_csv(out/'actual_award_costs.csv',index=False)
        for field in ('summary','layers','audit'):actual['runs'][point][field].to_csv(out/f'actual_award_{field}.csv.gz',index=False,compression='gzip')
    return actual


def run_integration(grid,chapter3,config):
    out=Path(config['output_dir']);out.mkdir(parents=True,exist_ok=True)
    p=deepcopy(chapter3['parameters']);p['dr_optimality_tolerance']=config['dr_optimality_tolerance']
    samples=chapter3['samples'];forecast=chapter3['forecast'];mode=config['offer_mode'];offer=grid['offer']
    rho=float(chapter3['admissions'].query('mode==@mode and migration_gb==0').iloc[0].baseline_rho)
    dr=solve_dr(p,samples,rho,config['dr_price'],config['dr_cap_mw']);settlement=grid['frames']['dco_settlement']
    actual=actual_award_cost(p,forecast,samples,mode,float(settlement.awarded_mw.sum()),out)
    bid=float(settlement.dco_bid_cost.sum());income=float(settlement.dco_revenue.sum());dco_actual=float(actual['costs'].iloc[-1].dco_cost)
    finance=pd.DataFrame([dict(scheme='S1',gross_income=dr['gross_revenue'],incremental_cost=dr['risk_cost'],net_income=dr['net_revenue'],
        risk_cost=dr['risk_cost'],bid_price_cost=np.nan,simulated_incremental_cost=dr['risk_cost'],main_bar_income=dr['net_revenue']),
        dict(scheme='S2',gross_income=income,incremental_cost=bid,net_income=income-bid,
        risk_cost=float(actual['costs'].iloc[-1].risk_cost),bid_price_cost=bid,simulated_incremental_cost=dco_actual,main_bar_income=income-bid)])
    finance.to_csv(out/'dc_income_comparison.csv',index=False)
    for field in ('hourly','layers','risk'):dr[field].to_csv(out/f'dr_{field}.csv.gz',index=False,compression='gzip')
    summary={k:v for k,v in dr.items() if k not in ('hourly','layers','risk')};(out/'dr_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
    comparison=[]
    for s,r in grid['results'].items():
        comparison.append(dict(scheme=s,total_cost=r['objective'],energy_cost=r['energy_cost'],reserve_cost=r['reserve_cost'],
            comparison_cost=r['objective']-(dr['net_revenue'] if s=='S1' else 0.)))
    comparison=pd.DataFrame(comparison);comparison.to_csv(out/'scheme_comparison.csv',index=False)
    if config.get('parameter_only_targets',False):
        from .congestion_parameter_search import target_checks
        targets=target_checks(grid['config'],grid['results'],grid['offer'])
    else:
        targets=target_table(grid['data'],grid['results'],grid['frames'],finance,config)
    targets.to_csv(out/'main_targets.csv',index=False)
    checks=[]
    def check(name,passed,detail):checks.append(dict(check=name,passed=bool(passed),detail=str(detail)))
    payments=grid['frames']['resource_settlement'];dt=grid['config']['dt_hours'];r=grid['results']['S2']
    payer_rows=[]
    for scheme,result in grid['results'].items():
        for a in (1,2):
            for direction in ('up','down'):
                capacity=sum(q for (g,area,d),q in result['allocation'].items() if area==a and d==direction)
                paid=capacity*result['reserve_price'][a,direction]*dt
                received=payments.query('scheme==@scheme and service_area==@a and direction==@direction').payment.sum()
                payer_rows.append(dict(scheme=scheme,service_area=a,direction=direction,allocated_mw=capacity,payment=paid,resource_income=received,residual=paid-received))
    payer=pd.DataFrame(payer_rows);payer.to_csv(out/'service_region_payments.csv',index=False)
    check('服务区域支付等于全部资源收入',payer.residual.abs().max()<1e-7,payer.residual.abs().max())
    total=payments.query('scheme=="S2" and resource=="V10" and direction=="up"').payment.sum()
    check('联合体分档收入之和等于服务区域支付',abs(total-settlement.consortium_revenue.sum())<1e-7,total)
    check('各档DCO与GO分成之和等于联合体收入',np.max(abs(settlement.dco_revenue+settlement.go_revenue-settlement.consortium_revenue))<1e-7,total)
    check('分档服务区域支付之和等于联合体收入',abs(grid['frames']['dco_service_segment_settlement'].payment.sum()-total)<1e-7,total)
    check('式97利润回算',abs(income-bid-float(finance.query('scheme=="S2"').net_income.iloc[0]))<1e-7,income-bid)
    check('固定机会利润/报价加价/风险',p['opportunity_profit_per_task']==5 and p['lambda_profit']==19 and p['risk_base']==20,(p['opportunity_profit_per_task'],p['lambda_profit'],p['risk_base']))
    check('固定DR价格与容量',config['dr_price']==35 and np.allclose(config['dr_cap_mw'],[6.6,6.6]),config['dr_cap_mw'])
    check('真实第三章报价接入',np.allclose(grid['config']['reserve_prices']['V10'],offer.lambda_joint),offer.lambda_joint.tolist())
    check('DR因果实现达到LP上界',dr['optimality_verified'],dr['causal_implementation_gap'])
    check('DR任务守恒',dr['max_residual']<config['validation_tolerance'],dr['max_residual'])
    final_size=max(actual['runs']);task_run=actual['runs'][final_size];task_audit=task_run['audit']
    check('主场景任务中标量可交付',task_run['max_total_balance']<config['validation_tolerance'] and
          task_audit.max_processing_excess.max()<config['validation_tolerance'] and task_audit.min_remaining.min()>=-config['validation_tolerance'],
          dict(award=float(settlement.awarded_mw.sum()),max_balance=task_run['max_total_balance']))
    check('任务成本CVaR独立复核',actual['costs'].cvar_independent_error.max()<config['validation_tolerance'],actual['costs'].cvar_independent_error.max())
    paired_support=float(settlement.awarded_mw.sum())*p['alpha'][1]/p['alpha'][0]
    check('配套容量不重复承诺',paired_support<=sum(v[0] for v in p['generator_curve'])+config['validation_tolerance'] and
          r['r'].get(('G2','up'),0.)==0.,paired_support)
    # 只复制结算数值，Gurobi模型句柄不可deepcopy，也不需要进入零中标检查。
    zero={key:deepcopy(r[key]) for key in ('scheme','r','q','allocation','reserve_price')}
    for k in zero['r']:
        if k[0]=='V10':zero['r'][k]=0.
    for k in zero['q']:
        if k[0]=='V10':zero['q'][k]=0.
    for k in zero['allocation']:
        if k[0]=='V10':zero['allocation'][k]=0.
    zs,zd=settle_virtual(grid['data'],zero,offer);check('零中标收入和成本为零',abs(zs.consortium_revenue.sum())+abs(zs.dco_bid_cost.sum())<1e-8,0)
    for field in ['consortium_revenue','dco_revenue','go_revenue']:
        check(field+'非负',bool((settlement[field]>=-1e-7).all()),settlement[field].sum())
    baseline=simulate_dr(p,samples,rho,dr['reduction_mw'],details=True)
    future=samples.copy();future[:,:,config['nonanticipation_hour']+1:]*=config['future_arrival_factor']
    future_run=simulate_dr(p,future,rho,dr['reduction_mw'],details=True)
    past=baseline['hourly'][baseline['hourly'].hour<=config['nonanticipation_hour']]
    fut=future_run['hourly'][future_run['hourly'].hour<=config['nonanticipation_hour']]
    check('DR信息非预见性',np.allclose(past.processed,fut.processed),config['nonanticipation_hour'])
    if config.get('run_sensitivities',True):
        economy,network_cases,network_frames=run_sensitivities(grid,chapter3,config,p,rho)
    else:
        economy,network_cases,network_frames=pd.DataFrame(),pd.DataFrame(),pd.DataFrame()
    checks=pd.DataFrame(checks);checks.to_csv(out/'integration_checks.csv',index=False)
    if not checks.passed.all():raise AssertionError(checks.query('not passed').to_string(index=False))
    manifest=dict(python=sys.executable,gurobi=list(market.gp.gurobi.version()),all_calculation_checks_passed=True,
        all_main_targets_passed=bool(targets.passed.all()),total_cost={s:r['objective'] for s,r in grid['results'].items()},
        total_profit=finance.set_index('scheme').net_income.to_dict(),configuration_sha256=hashlib.sha256(json.dumps(grid['config'],sort_keys=True).encode()).hexdigest(),
        sensitivity_enabled=bool(config.get('run_sensitivities',True)),
        economic_parameters=dict(dr_price=config['dr_price'],dr_caps=config['dr_cap_mw'],g=p['opportunity_profit_per_task'],profit=p['lambda_profit'],risk=p['risk_base']))
    (out/'run_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    return dict(grid=grid,finance=finance,dr=dr,comparison=comparison,targets=targets,checks=checks,economy=economy,
        network_cases=network_cases,network=network_frames,parameters=p,config=config,out=out)


def run_sensitivities(grid,chapter3,config,p,rho):
    out=Path(config['output_dir']);mode=config['offer_mode'];samples=chapter3['samples'];forecast=chapter3['forecast'];economy=[]
    for risk in config['risk_bases']:
        pr={**p,'risk_base':risk}
        if risk==p['risk_base']:offer=grid['offer'];results=grid['results'];data=grid['data'];dispose=False
        else:
            curve=compute_offer_curve(pr,forecast,samples,mode);offer=build_offers(pr,curve['costs']).query('mode==@mode').reset_index(drop=True)
            c=deepcopy(grid['config']);c['reserve_prices']['V10']=offer.lambda_joint.tolist();data=market.prepare(c)
            results={s:market.solve(data,s) for s in ('S1','S2')};dispose=True
        if any(r['status']!=2 for r in results.values()):raise RuntimeError('风险敏感性报价工况不可行')
        settlement,_=settle_virtual(data,results['S2'],offer);profit=float(settlement.dco_revenue.sum()-settlement.dco_bid_cost.sum())
        offer.assign(risk_base=risk).to_csv(out/f'risk_{risk:g}_offers.csv',index=False)
        cases=[(price,cap) for price in sorted(set(config['dr_prices'])|{config['dr_price']}) for cap in config['dr_total_caps']] if risk==p['risk_base'] else [(config['dr_price'],sum(config['dr_cap_mw']))]
        for price,cap in cases:
            dr=solve_dr(pr,samples,rho,price,[cap/2]*2)
            economy.append(dict(risk_base=risk,dr_price=price,dr_total_cap=cap,dr_net=dr['net_revenue'],dr_gross=dr['gross_revenue'],dr_risk=dr['risk_cost'],
                dco_bid_profit=profit,income_advantage=profit-dr['net_revenue'],net_cost_saving=results['S1']['objective']-dr['net_revenue']-results['S2']['objective'],
                dr_optimality_verified=dr['optimality_verified']))
            print(f'经济情景 risk={risk:g}, DR={price:g}, cap={cap:g}: 净收益差 {profit-dr["net_revenue"]:.2f}',flush=True)
        if dispose:
            for r in results.values():r['model'].dispose()
    economy=pd.DataFrame(economy);economy.to_csv(out/'economic_sensitivity.csv',index=False)
    ref=grid['frames']['scenario_lines'].groupby('line').flow_mw.agg(lambda x:float(abs(x).max()))
    rows=[];details=[]
    for label,reference in ref.items():
        for factor in config['line_factors']:
            c=deepcopy(grid['config']);bound=max(reference*factor,config['min_scan_line_limit_mw']);c['line_bounds_mw'][label]=[-bound,bound]
            data=market.prepare(c)
            for s in ('S1','S2'):
                r=market.solve(data,s);row=dict(line=label,factor=factor,scheme=s,feasible=r['status']==2,status=r['status'],limit_mw=bound,
                    limits_sha256=hashlib.sha256(json.dumps(c['line_bounds_mw'],sort_keys=True).encode()).hexdigest())
                if r['status']==2:
                    sc,lines,_=market.scenarios(r);row.update(cost=r['objective'],min_headroom_mw=float(lines.headroom_mw.min()),max_violation_mw=max(0.,float(-lines.headroom_mw.min())))
                    details.append(lines.assign(changed_line=label,factor=factor));r['model'].dispose()
                rows.append(row)
    cases=pd.DataFrame(rows);cases.to_csv(out/'network_sensitivity.csv',index=False)
    network=pd.concat(details,ignore_index=True) if details else pd.DataFrame();network.to_csv(out/'network_sensitivity_flows.csv.gz',index=False,compression='gzip')
    if cases.groupby(['line','factor']).limits_sha256.nunique().max()!=1:raise AssertionError('两方案敏感性网络不一致')
    if len(network) and network.headroom_mw.min() < -config['validation_tolerance']:raise AssertionError('敏感性可行解线路越限')
    print('逐线路敏感性完成',len(cases),'个模型',flush=True)
    return economy,cases,network
