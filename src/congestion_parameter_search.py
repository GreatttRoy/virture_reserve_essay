"""只改变输入参数的候选搜索；不修改出清关系、价格或结算规则。"""
from copy import deepcopy
from pathlib import Path
import hashlib
import json
import numpy as np
import pandas as pd
from . import congestion_clearing as market
from .ch4_congestion_integration import settle_virtual


ROOT = Path('outputs/ch4_congestion_parameter_only_1102')
TIES = ['5-6', '7-9', '4-9']
SETTINGS = dict(seed=2026110201, quote_candidates=350, physical_candidates=2600,
    local_candidates=900, energy_factor_area1=[.40,1.10], energy_factor_area2=[.65,1.45],
    reserve_factor_area1=[.60,1.25], reserve_factor_area2=[.90,2.10],
    load_factor_area1=[.65,1.50], load_factor_area2=[.72,1.60],
    wind1=[40,60,80,100], wind2=[140,160,180,200],
    up1=[6,10,15,20,25], up2=[100,115,125,135,145,155,160],
    down1=[5,6,8], down2=[8,10,12], error_fraction=[.88,.999],
    initial_area1=[0,25,50,75,100], initial_area2=[100,125,150,175,200,225],
    tie_margin_mw=[1.2,5.0], finite_difference_steps=[.0001,.001,.01],
    dr_profit_reference=231., min_profit_ratio=1.8, min_cost_saving=.03,
    preferred_cost_saving=.05, min_price_gap=.05, min_price_drop=.05,
    min_payment_drop=.10, max_area1_payment_change=.10)


def load_base():
    return json.loads((ROOT/'baseline/simulation_parameters.json').read_text())


def load_offer():
    return pd.read_csv(ROOT/'baseline/input_offer.csv')


def costs(data, result):
    c=data['config'];dt=c['dt_hours'];rows=[]
    for a in (1,2):
        energy=dt*sum(c['energy_prices'][g][k]*q for (g,k),q in result['e'].items() if data['area'][g]==a)
        up=dt*sum(c['reserve_prices'][g][k]*q for (g,d,k),q in result['q'].items() if data['area'][g]==a and d=='up')
        down=dt*sum(c['reserve_prices'][g][k]*q for (g,d,k),q in result['q'].items() if data['area'][g]==a and d=='down')
        rows.append(dict(area=a,energy_cost=energy,up_reserve_cost=up,down_reserve_cost=down,total_cost=energy+up+down))
    return pd.DataFrame(rows).set_index('area')


def summarize(config, results, offer=None):
    """全部指标由解及场景重构得到；不生成或调整价格。"""
    offer=load_offer() if offer is None else offer
    data=results['S1']['data'];r1,r2=results['S1'],results['S2']
    scenes={};flows={}
    for s,r in results.items():scenes[s],flows[s],_=market.scenarios(r)
    b={s:float(scenes[s].base_tie_mw.iloc[0]) for s in results}
    # 与主图相同场景：区域1零偏差、区域2最大负偏差。
    common={s:scenes[s].query('error1_mw==0 and error2_mw<0').iloc[0] for s in results}
    p1,p2=r1['reserve_price'][2,'up'],r2['reserve_price'][2,'up']
    payment=lambda r,a:r['reserve_price'][a,'up']*sum(q for (g,area,d),q in r['allocation'].items() if area==a and d=='up')*config['dt_hours']
    pay11,pay12=payment(r1,1),payment(r1,2);pay21,pay22=payment(r2,1),payment(r2,2)
    count=sum(r1['line_dual'][data['labels'].index(l)]>config['dual_tolerance'] and
              flows['S1'].query('line==@l').headroom_mw.min()<1e-5 for l in TIES)
    internal=float(flows['S1'].query('not is_tie').headroom_mw.min())
    margin=float(flows['S2'].headroom_mw.min())
    dual=max(abs(v['upper_pi'])+abs(v['lower_pi']) for v in r2['network_duals'])
    sec_lo,sec_hi=config['section_bounds_mw']
    secmargin=min(float(scenes['S2'].actual_tie_mw.min()-sec_lo),float(sec_hi-scenes['S2'].actual_tie_mw.max()))
    saving=(r1['objective']-r2['objective'])/r1['objective']
    settlement,_=settle_virtual(data,r2,offer);profit=float((settlement.dco_revenue-settlement.dco_bid_cost).sum())
    cost1=costs(data,r1);ratio=float(cost1.loc[2,'total_cost']/cost1.loc[1,'total_cost'])
    gap=p1/r1['reserve_price'][1,'up']-1 if r1['reserve_price'][1,'up']>1e-8 else np.nan
    drop=1-p2/p1 if p1>1e-8 else np.nan
    paydrop=1-pay22/pay12 if pay12>1e-8 else np.nan
    area1change=pay21/pay11-1 if pay11>1e-8 else np.nan
    transfer_drop=float(common['S1'].reserve_increment_mw-common['S2'].reserve_increment_mw)
    flags=dict(congestion=count>=2,internal_clear=internal>1e-5,network_clear=margin>=1-1e-5 and secmargin>=1-1e-5 and dual<1e-5,
        energy_export=b['S1']>1e-5 and b['S2']>b['S1']+1e-5,
        remote_response_drop=transfer_drop>1e-5,regional_cost=ratio>=1.1,
        profit=profit>=231*1.8-1e-5,cost_saving=saving>.03,
        price_gap=bool(gap>=.05),price_drop=bool(drop>=.05),payment_drop=bool(paydrop>=.10-1e-7),area1_payment=bool(abs(area1change)<=.10+1e-7))
    preserved=all(flags[k] for k in ('congestion','internal_clear','network_clear','energy_export','remote_response_drop','regional_cost','profit'))
    return dict(cost1=r1['objective'],cost2=r2['objective'],saving_fraction=saving,profit2=profit,
        price11=r1['reserve_price'][1,'up'],price12=p1,price21=r2['reserve_price'][1,'up'],price22=p2,
        price_gap_fraction=gap,price_drop_fraction=drop,payment11=pay11,payment12=pay12,payment21=pay21,payment22=pay22,
        payment_drop_fraction=paydrop,area1_payment_change=area1change,congested=count,internal_margin=internal,
        margin2=margin,section_margin2=secmargin,shadow2=dual,base_export1=b['S1'],base_export2=b['S2'],
        response1=float(common['S1'].reserve_increment_mw),response2=float(common['S2'].reserve_increment_mw),
        region_cost_ratio=ratio,virtual_award=r2['r'].get(('V10','up'),0.),preserved=preserved,
        passed_count=sum(flags.values()),all_targets=all(flags.values()),flags=flags)


def reserve_derivatives(config, steps=(.0001,.001,.01)):
    """固定误差、风电和报价，仅微扰采购需求；不把这些验算当敏感性实验。"""
    data=market.prepare(config);rows=[]
    for scheme in ('S1','S2'):
        base=market.solve(data,scheme)
        if base['status']!=2:raise RuntimeError('价格验证基准不可行')
        for direction in ('up','down'):
            for eps in steps:
                derivatives={}
                for a in (1,2):
                    sides=[]
                    for sign in (-1,1):
                        changed=deepcopy(data);changed['requirements'][a,direction]+=sign*eps
                        r=market.solve(changed,scheme)
                        price=(r['objective']-base['objective'])/(sign*eps*config['dt_hours']) if r['status']==2 else np.nan
                        sides.append(price)
                        if r['status']==2:r['model'].dispose()
                    left,right=sides;dual=base['reserve_price'][a,direction]
                    derivatives[a]=(left,right)
                    rows.append(dict(scheme=scheme,direction=direction,area=a,step_mw=eps,dual=dual,left=left,right=right,
                        nondifferentiable=abs(right-left)>.01,passed=bool(left-.01<=dual<=right+.01),kind='individual'))
                # 等量增减两个区域需求：不改变全系统采购总量。
                for sign in (-1,1):
                    changed=deepcopy(data);changed['requirements'][1,direction]+=sign*eps;changed['requirements'][2,direction]-=sign*eps
                    r=market.solve(changed,scheme);diff=r['objective']-base['objective'] if r['status']==2 else np.nan
                    rows.append(dict(scheme=scheme,direction=direction,area=0,step_mw=sign*eps,dual=np.nan,left=np.nan,right=np.nan,
                        nondifferentiable=False,passed=abs(diff)<1e-5,kind='constant_total_transfer',objective_change=diff))
                    if r['status']==2:r['model'].dispose()
        base['model'].dispose()
    return pd.DataFrame(rows)


def target_checks(config,results,offer):
    m=summarize(config,results,offer);rows=[]
    specs=[('S1至少两条联络线经济阻塞','congestion','congested',2),
        ('S1内部不阻塞','internal_clear','internal_margin',0),
        ('S2全部线路及断面至少1MW余量且影子价格为零','network_clear','margin2',1),
        ('S2向区域2净输送能量增加','energy_export','base_export2',m['base_export1']),
        ('S2跨区正备用实际支援下降','remote_response_drop','response2',m['response1']),
        ('S1区域2资源报价成本至少高10%','regional_cost','region_cost_ratio',1.1),
        ('S2净利润至少为S1的1.8倍','profit','profit2',231*1.8),
        ('系统报价成本节省超过3%','cost_saving','saving_fraction',.03),
        ('S1区域2正备用价格至少比区域1高5%','price_gap','price_gap_fraction',.05),
        ('S2区域2正备用价格降低至少5%','price_drop','price_drop_fraction',.05),
        ('S2区域2正备用结算支出降低至少10%','payment_drop','payment_drop_fraction',.10),
        ('区域1正备用结算支出变化不超过10%','area1_payment','area1_payment_change',.10)]
    for name,key,metric,threshold in specs:
        rows.append(dict(target=name,passed=bool(m['flags'][key]),actual=float(m[metric]),threshold=float(threshold),category='展示目标'))
    rows.append(dict(target='系统报价成本节省达到5%（优选）',passed=m['saving_fraction']>=.05,actual=m['saving_fraction'],threshold=.05,category='优选目标'))
    return pd.DataFrame(rows)


def structural_audit():
    ROOT.mkdir(parents=True,exist_ok=True);base=load_base()
    table=reserve_derivatives(base);table.to_csv(ROOT/'baseline_price_multistep_audit.csv',index=False)
    text=r'''# 只调参数时，区域备用分价的结构性限制

记区域a的最大负风电偏差幅值为E_a，正备用需求为R_a。本轮要求R_a≥E_a。固定正备用响应系数χ_ga后，代码要求r_ga≥E_aχ_ga，且Σ_gχ_ga=1。

令x_ga=r_ga−E_aχ_ga≥0，则各区域最少分配E_a，剩余需求为R_a−E_a。每个资源剩余可分配容量为r_g−Σ_aE_aχ_ga，且没有资源—服务区域的额外交易成本或容量归属限制。因此这些剩余容量可任意分给两个区域；其可行条件仅取决于Σ_aR_a，而非剩余需求的区域分布。负备用同理，将E_a换成正偏差幅值。

所以在R_a>E_a的内部点，固定误差区间后，最优值对两个区域同方向采购需求的边际导数相同。即便实际调用网络发生阻塞，这种结构也不改变。R_a=E_a边界处可能出现不唯一的对偶值；同价的右导数、不同的左右导数或微扰后消失的价差，不算稳定分区价格。

主场景正备用需求10/155 MW、偏差幅值9.9/154.9 MW；两区域各有0.1 MW采购余量。baseline_price_multistep_audit.csv分别测试0.0001/0.001/0.01 MW的双向需求扰动和总量不变的区域间需求转移。

本轮不改变上述约束，不把R_a设置成低于误差幅值来制造分价，不择取退化乘子。故“方案1区域2价格高至少5%”无法作为本机制下稳定可达的参数目标；记录实际失败，继续优化成本、输送、利润和降价。

另一个联动：在正备用需求两方案相同且需求约束取等号时，同价意味着两区域正备用结算支出下降比例相同。“区域2下降≥10%”和“区域1变化≤10%”只能在恰好下降10%的边界同时成立，不能把区域成本按资源所在地归集来替代结算支出。
'''
    (ROOT/'结构性分价核对.md').write_text(text)
    return table


def dispose(results):
    for r in results.values():
        if r['status']==2:r['model'].dispose()


def evaluate(c):
    data=market.prepare(c);rs={s:market.solve(data,s) for s in ('S1','S2')}
    status={s:r['status'] for s,r in rs.items()}
    try:return summarize(c,rs) if all(v==2 for v in status.values()) else {},status
    finally:dispose(rs)


def quote_change(c, base, rng):
    for g in ('G1','G3','G8','G6','G9'):
        a=1 if g in ('G1','G3','G8') else 2
        ef=rng.uniform(*SETTINGS[f'energy_factor_area{a}'])
        rf=rng.uniform(*SETTINGS[f'reserve_factor_area{a}'])
        # 统一缩放各资源的阶梯，保留每条曲线递增关系，不调整G2或V10。
        c['energy_prices'][g]=np.round(np.array(base['energy_prices'][g])*ef,2).tolist()
        c['reserve_prices'][g]=np.round(np.array(base['reserve_prices'][g])*rf,2).tolist()


def search():
    ROOT.mkdir(parents=True,exist_ok=True);trials=ROOT/'parameter_trials';trials.mkdir(exist_ok=True)
    (trials/'search_settings.json').write_text(json.dumps(SETTINGS,ensure_ascii=False,indent=2)+'\n')
    rng=np.random.default_rng(SETTINGS['seed']);base=load_base();rows=[];best={};counter=0
    def record(c,stage,parent=None):
        nonlocal counter
        m,status=evaluate(c);m=json.loads(json.dumps(m,default=lambda x:x.item()));row=dict(candidate=counter,stage=stage,parent=parent,status1=status['S1'],status2=status['S2'],**m)
        digest=hashlib.sha256(json.dumps(c,sort_keys=True).encode()).hexdigest();row['config_sha256']=digest
        with (trials/'candidate_parameters.jsonl').open('a') as f:f.write(json.dumps(dict(candidate=counter,parameters=c),ensure_ascii=False)+'\n')
        rows.append(row);counter+=1
        if m:
            # 先保存原有物理/利润效果，再按成本或价格目标选择不同代表候选。
            for label,score in [('cost',m['saving_fraction']),('price',m['price_drop_fraction']),('balanced',m['passed_count']+m['saving_fraction'])]:
                if m['preserved'] and (label not in best or score>best[label]['score']):
                    best[label]=dict(score=score,candidate=row['candidate'],parameters=deepcopy(c),metrics=m)
                    (trials/f'best_{label}.json').write_text(json.dumps(best[label],ensure_ascii=False,indent=2)+'\n')
                    print('BEST',label,row['candidate'],{k:m[k] for k in ('saving_fraction','profit2','price12','price22','margin2','congested','passed_count')},flush=True)
        if counter%50==0:
            pd.DataFrame(rows).to_csv(trials/'candidates.csv',index=False);print('SEARCH',counter,'feasible',sum(r['status1']==r['status2']==2 for r in rows),flush=True)
        return m
    record(base,'baseline')
    for _ in range(SETTINGS['quote_candidates']):
        c=deepcopy(base);quote_change(c,base,rng);record(c,'quotes')
    for _ in range(SETTINGS['physical_candidates']):
        c=deepcopy(base);quote_change(c,base,rng)
        c['wind_forecast_mw']={'1':float(rng.choice(SETTINGS['wind1'])),'2':float(rng.choice(SETTINGS['wind2']))}
        up1=float(rng.choice(SETTINGS['up1']));up2=float(rng.choice(SETTINGS['up2']))
        if up1+up2>178:up2=178-up1
        down1=float(rng.choice(SETTINGS['down1']));down2=float(rng.choice(SETTINGS['down2']))
        for a,u,d in [(1,up1,down1),(2,up2,down2)]:
            w=c['wind_forecast_mw'][str(a)]
            c['reserve_requirement_fraction'][str(a)]={'up':u/w,'down':d/w}
            c['wind_error_bounds_mw'][str(a)]=[-min(w*.95,u*rng.uniform(*SETTINGS['error_fraction'])),d*rng.uniform(.6,.95)]
        scale1=rng.uniform(*SETTINGS['load_factor_area1']);scale2=rng.uniform(*SETTINGS['load_factor_area2'])
        for node,v in base['node_load_mw'].items():
            if node!='10':c['node_load_mw'][node]=v*(scale1 if int(node) in (1,2,3,4,5,7,8) else scale2)
        for g in c['thermal']:c['initial_power_mw'][g]=float(rng.choice(SETTINGS['initial_area1'] if g in ('G1','G2','G3','G8') else SETTINGS['initial_area2']))
        for l in TIES:c['line_bounds_mw'][l]=[-2000.,2000.]
        wide=market.solve(market.prepare(c),'S2')
        if wide['status']!=2:
            record(c,'wide_infeasible');continue
        _,flow,_=market.scenarios(wide);wide['model'].dispose()
        for l in TIES:
            limit=max(5.,float(flow.query('line==@l').flow_mw.abs().max())+rng.uniform(*SETTINGS['tie_margin_mw']))
            c['line_bounds_mw'][l]=[-limit,limit]
        record(c,'physical')
    # 在非支配代表点附近细化，仍是参数搜索，不是另一个机制实验。
    for k in range(SETTINGS['local_candidates']):
        label=('cost','price','balanced')[k%3]
        if label not in best:continue
        c=deepcopy(best[label]['parameters']);parent=best[label]['candidate']
        g=str(rng.choice(['G1','G3','G8','G6','G9']));field=str(rng.choice(['energy_prices','reserve_prices']))
        c[field][g]=np.round(np.array(c[field][g])*rng.uniform(.86,1.14),2).tolist()
        if k%3==0:
            for l in TIES:
                limit=c['line_bounds_mw'][l][1]*rng.uniform(.97,1.04);c['line_bounds_mw'][l]=[-limit,limit]
        record(c,'local',parent)
    pd.DataFrame(rows).to_csv(trials/'candidates.csv',index=False)
    (trials/'selection.json').write_text(json.dumps(best,ensure_ascii=False,indent=2)+'\n')
    print('DONE',len(rows),{k:v['candidate'] for k,v in best.items()},flush=True)
    return rows,best


if __name__=='__main__':
    structural_audit();search()
