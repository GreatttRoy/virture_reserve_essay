"""6.2.2：保持曲线形状的双侧任务到达放缩，分别连接两种执行方式与S2出清。"""
import copy
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from gurobipy import GRB

from src.ch2_simulation import compute_max_reserve
from src.ch3_simulation import nominal_state, migration_layers, solve_admission, compute_offer_curve, build_offers
from src.ch4_integration import settle_dco, network_diagnostics

MODE_LABELS={'immediate':'当小时执行','queued':'允许排队'}


def _state(p, forecast):
    queue, planned=nominal_state(p,forecast)
    eligible=planned.copy()
    h=p['service_hour']
    eligible[0,:max(0,h-p['deadline'])]=0.
    snapshot=dict(pre=queue[:,:h+1][:,::-1],baseline_processed=eligible[:,:h+1][:,::-1],arrivals=forecast[:,h])
    return snapshot,eligible[0].sum()*p['alpha'][0]/p['dt']


def _deadline_cap(p,forecast,mode,upper,rho,config):
    """既有预测接收LP的可行边界；仅在物理上限不可行时二分，不按展示效果择优。"""
    if upper <= config['tolerance']:return 0.
    _,planned=nominal_state(p,forecast)
    def feasible(mw):
        moved=migration_layers(p,planned[0],mw*p['dt']/p['alpha'][0])
        return solve_admission(p,forecast,moved,mode,rho)['rho'] is not None
    if feasible(upper):return upper
    left,right=0.,upper
    for _ in range(config['capacity_search_iterations']):
        if right-left<=config['capacity_search_tolerance_mw']:break
        middle=(left+right)/2
        if feasible(middle):left=middle
        else:right=middle
    return left


def _market(ns,p,offer):
    """复用原S2完整鲁棒LP；不修改电网负荷、机组身份、报价模板或全局状态。"""
    if 'CLEARING_CONFIG' in ns:
        from .congestion_sensitivity import clear_case
        return clear_case(ns,p,offer)
    model=ns['new_model']('arrival_S2')
    power,energy,energy_cost=ns['add_energy'](model)
    rec=ns['add_recourse'](model,power,1,virtual_offer=offer)
    ratio=p['alpha'][1]/p['alpha'][0]
    model.addConstr(power['G2']+ratio*rec['r']['V10','up']<=500,name='arrival_G2_paired_headroom')
    model.setObjective(energy_cost+rec['cost'],GRB.MINIMIZE)
    model.optimize()
    if model.Status!=GRB.OPTIMAL:
        status=model.Status;model.dispose();raise RuntimeError(f'任务可行格点S2出清失败，status={status}')
    result=dict(model=model,p=power,e=energy,energy_cost=energy_cost,**rec)
    settlement=settle_dco(offer,result,ns['AREA']['V10'],p['dt'])
    network=network_diagnostics(ns,{'S2':result})
    dispatch=pd.DataFrame([dict(resource=g,area=ns['AREA'][g],energy_mw=power[g].X if g in power else 0.,
        up_mw=rec['r'][g,'up'].X,down_mw=rec['r'][g,'down'].X,
        deficit_share=rec['tau'][g,'-'].X,surplus_share=rec['tau'][g,'+'].X) for g in ns['RESOURCES']])
    segments=[]
    for g in ns['reserve_sets'](1)['eligible']:
        for direction in ('up','down'):
            room=(max(0.,min(100.,500-power[g].X if direction=='up' else power[g].X))
                  if g in ns['THERMAL'] else (float(offer.increment_mw.sum()) if direction=='up' else 0.))
            for k,width in enumerate(rec['segment_widths'][g]):
                available=min(width,room);room-=available
                segments.append(dict(resource=g,area=ns['AREA'][g],direction=direction,segment=k+1,
                    offered_mw=width,available_mw=available,awarded_mw=rec['q'][g,direction,k].X,
                    price=rec['segment_prices'][g][k]))
    segments=pd.DataFrame(segments)
    prices=pd.DataFrame([dict(area=a,direction=d,demand_mw=ns['DEMAND'][a],
        clearing_price=rec['requirements'][a,d].Pi/p['dt'],
        cleared_mw=sum(rec['r'][g,d].X for g in ns['reserve_sets'](1)['members'][a]))
        for a in (1,2) for d in ('up','down')])
    costs={d:float((segments.loc[segments.direction==d,'awarded_mw']*
                        segments.loc[segments.direction==d,'price']).sum()*p['dt']) for d in ('up','down')}
    return dict(model=model,settlement=settlement,network=network,dispatch=dispatch,segments=segments,
        prices=prices,energy_cost_yuan=float(energy_cost.getValue()),up_reserve_cost_yuan=costs['up'],
        down_reserve_cost_yuan=costs['down'],system_cost_yuan=float(model.ObjVal))


def compute_arrival_case(ns,chapter3,config,mode,source_scale,target_scale):
    """计算层：返回状态、容量、任务调度、量价曲线和出清；不写文件、不画图。"""
    p=copy.deepcopy(chapter3['parameters'])
    p['bandwidth_gb_h']=config['bandwidth_gb_h']
    p['generator_curve']=copy.deepcopy(config['paired_go_curve'])
    p['generator_curve_override']=copy.deepcopy(p['generator_curve'])
    p['generator_reserve_mw']=sum(w for w,_ in p['generator_curve'])
    scales=np.asarray([source_scale,target_scale])
    forecast=chapter3['forecast']*scales[:,None]
    samples=chapter3['samples']*scales[None,:,None]
    if config.get('pre_admit_target',False):
        # 实验补充：在日初用名义预测确定目标侧统一接收比例，避免历史超额承诺。
        prior={**p,'service_hour':0}
        admission=solve_admission(prior,forecast,np.zeros(p['arrival_hours']),'queued')
        if admission['rho'] is None:raise RuntimeError('日初目标接收计划不可行')
        p['pre_service_target_admission']=admission['rho']
    base=solve_admission(p,forecast,np.zeros(p['arrival_hours']),'queued')
    snapshot,source_nominal=_state(p,forecast)
    layers=[]
    for k,center in enumerate(('source','target')):
        for age in range(snapshot['pre'].shape[1]):
            layers.append(dict(center=center,age=age,queue=snapshot['pre'][k,age],planned=snapshot['baseline_processed'][k,age]))
    baseline_state=pd.DataFrame(layers)
    metrics=dict(mode=mode,source_scale=source_scale,target_scale=target_scale,
        bandwidth_gb_h=p['bandwidth_gb_h'],bid_cap_mw=config['bid_cap_mw'],
        source_processing_limit=p['processing_limits'][0],target_processing_limit=p['processing_limits'][1],
        feasible=False,status='baseline_deadline_infeasible',reason='',baseline_admission_ratio=base['rho'],
        physical_capacity_mw=np.nan,available_capacity_mw=np.nan,sample_source_limit_mw=np.nan,
        deadline_feasible_capacity_mw=np.nan,offered_segments=np.nan,awarded_mw=np.nan,
        system_cost_yuan=np.nan,energy_cost_yuan=np.nan,up_reserve_cost_yuan=np.nan,down_reserve_cost_yuan=np.nan,
        dco_profit_yuan=np.nan,dco_gross_revenue_yuan=np.nan,dco_bid_cost_yuan=np.nan,clearing_price=np.nan,
        source_nominal_limit_mw=source_nominal,solver_status=np.nan)
    if base['rho'] is None:
        metrics['reason']=f"目标既有承诺无法满足预测截止约束：{base['status']}；保留状态，不计算伪造成本"
        return dict(metrics=metrics,parameters=p,baseline_state=baseline_state,baseline_admission=base)
    physical=compute_max_reserve(p,snapshot,mode)
    sample_limits=pd.DataFrame([dict(sample=e,source_deliverable_mw=_state(p,a)[1]) for e,a in enumerate(samples)])
    common_source=float(sample_limits.source_deliverable_mw.min())
    node_cap=float(ns['LOAD'][ns['BUS']['V10']-1]-p['beta'][0])
    upper=min(physical['max_reserve_mw'],common_source,node_cap,config['bid_cap_mw'])
    available=_deadline_cap(p,forecast,mode,upper,base['rho'],config)
    if available<=config['tolerance']:available=0.
    boundaries=np.r_[np.arange(0.,available,config['offer_step_mw']),available] if available else np.array([0.])
    sizes=boundaries/p['alpha'][0]*p['dt']*p['task_size_gb']
    p['migration_scan_gb']=sizes.tolist();p['offer_migration_gb']=sizes.tolist()
    curve=compute_offer_curve(p,forecast,samples,mode)
    offer=(build_offers(p,curve['costs']).reset_index(drop=True) if available else chapter3['offers'].iloc[:0].copy())
    market=_market(ns,p,offer)
    settlement=market['settlement'];award=float(settlement.awarded_mw.sum())
    income=float(settlement.dco_revenue.sum());bid_cost=float(settlement.dco_bid_cost.sum())
    checks=[]
    def check(name,value,evidence):checks.append(dict(check=name,passed=bool(value),evidence=str(evidence)))
    tol=config['tolerance']
    check('到达曲线和全部样本等比例放缩',np.array_equal(forecast,chapter3['forecast']*scales[:,None]) and
        np.array_equal(samples,chapter3['samples']*scales[None,:,None]),scales.tolist())
    check('处理能力固定',np.array_equal(p['processing_limits'],chapter3['parameters']['processing_limits']),p['processing_limits'])
    check('预测基线截止可行',base['rho'] is not None,base)
    check('容量LP约束满足',physical['max_constraint_violation']<=tol,physical['max_constraint_violation'])
    check('共同承诺不超过全部样本源侧可交付任务',available<=common_source+tol,common_source)
    check('容量不超过带宽与报量和节点限制',available<=min(p['alpha'][0]*p['bandwidth_gb_h']/p['task_size_gb'],config['bid_cap_mw'],node_cap)+tol,available)
    check('零容量和空报价对应',bool(available==0)==offer.empty,len(offer))
    check('电能量与正负备用分项还原系统目标',abs(market['system_cost_yuan']-market['energy_cost_yuan']-market['up_reserve_cost_yuan']-market['down_reserve_cost_yuan'])<=tol,market['system_cost_yuan'])
    check('网络九场景安全',market['network'].headroom_mw.min()>=-tol,market['network'].headroom_mw.min())
    g2=market['dispatch'].set_index('resource').loc['G2']
    check('G2保留能量且退出普通备用',g2.energy_mw>=-tol and 'G2' in ns['THERMAL'] and max(abs(g2[k]) for k in ('up_mw','down_mw','deficit_share','surplus_share'))<=tol,g2.to_dict())
    check('实际中标G2配套容量及出力余量',award*p['alpha'][1]/p['alpha'][0]<=p['generator_reserve_mw']+tol and
        g2.energy_mw+award*p['alpha'][1]/p['alpha'][0]<=500+tol,award)
    check('中标不超过申报容量',award<=available+tol,award)
    check('DCO报价积分回算累计成本',abs(float((offer.increment_mw*offer.lambda_dco*p['dt']).sum())-float(curve['costs'].iloc[-1].dco_cost))<=tol,'相邻成本差')
    check('CVaR独立排序复核',curve['costs'].cvar_independent_error.max()<=tol,curve['costs'].cvar_independent_error.max())
    check('分成收入守恒',float((settlement.dco_revenue+settlement.go_revenue-settlement.consortium_revenue).abs().max())<=tol if len(settlement) else True,'DCO+GO=联合体')
    for size,run in curve['runs'].items():
        check(f'{size:g}GB任务守恒',run['max_total_balance']<=tol,run['max_total_balance'])
        check(f'{size:g}GB逐层守恒',run['layers'][['queue_residual','formula13_residual']].abs().to_numpy().max()<=tol,'独立批次残差')
        check(f'{size:g}GB处理能力及非负',run['audit'].max_processing_excess.max()<=tol and run['audit'].min_remaining.min()>=-tol,'逐小时审计')
        check(f'{size:g}GB尾部清空',run['summary'].loc[run['summary'].hour==run['final_hour'],'remaining'].max()<=tol,run['final_hour'])
        nominal=curve['nominal_runs'][size]
        check(f'{size:g}GB目标名义预测截止',nominal['exposure'][:,1].sum()<=tol,nominal['exposure'][:,1].sum())
    price=market['prices'].query("direction == 'up'").set_index('area').loc[ns['AREA']['V10'],'clearing_price']
    if 'CLEARING_CONFIG' in ns and award>tol:
        # 共享备用按实际服务区域收入加权；不能用资源所在区价格代替。
        price=float(settlement.consortium_revenue.sum())/(award*p['dt'])
    metrics.update(feasible=True,status='optimal',reason='',physical_capacity_mw=float(physical['max_reserve_mw']),
        available_capacity_mw=available,sample_source_limit_mw=common_source,deadline_feasible_capacity_mw=available,
        offered_segments=len(offer),awarded_mw=award,dco_profit_yuan=income-bid_cost,
        dco_gross_revenue_yuan=income,dco_bid_cost_yuan=bid_cost,clearing_price=float(price),
        pre_service_target_admission=p.get('pre_service_target_admission',1.),
        pre_service_rejected_tasks=float(forecast[1,:p['service_hour']].sum()*(1-p.get('pre_service_target_admission',1.))),
        solver_status=int(market['model'].Status),unawarded_available_mw=available-award,
        nominal_target_spare_mw=float(p['alpha'][1]*(p['processing_limits'][1]-snapshot['baseline_processed'][1].sum()/p['dt'])),
        bandwidth_slack_gb_h=p['bandwidth_gb_h']-available/p['alpha'][0]*p['task_size_gb'],
        paired_capacity_slack_mw=p['generator_reserve_mw']-available*p['alpha'][1]/p['alpha'][0],
        node_reducible_mw=node_cap,**{key:market[key] for key in ('system_cost_yuan','energy_cost_yuan','up_reserve_cost_yuan','down_reserve_cost_yuan')})
    return dict(metrics=metrics,parameters=p,baseline_state=baseline_state,baseline_admission=base,
        sample_limits=sample_limits,physical=physical,curve=curve,offer=offer,checks=pd.DataFrame(checks),**market)


def _case_directory(out,mode,source,target):
    return out/mode/f'source_{source:g}_target_{target:g}'


def run_arrival_sensitivity(ns,chapter3,config):
    out=Path(ns['ROOT'])/config['output_dir'];out.mkdir(parents=True,exist_ok=True)
    values=np.asarray(config['scale_values'],float)
    if not np.isfinite(values).all() or (values<=0).any() or (np.diff(values)<=0).any():raise ValueError('倍率须递增且为正')
    if not np.isclose(sum(w for w,_ in config['paired_go_curve']),config['bid_cap_mw']):raise ValueError('本实验配套容量须与报量上限一致')
    fixed=dict(parameters=chapter3['parameters'],grid_load_mw=ns['LOAD'].tolist(),demand=ns['DEMAND'],
        reserve_sets=ns['reserve_sets'](1),input_hash=ns['INPUT_HASH'],samples_sha256=hashlib.sha256(chapter3['samples'].tobytes()).hexdigest())
    if 'CLEARING_CONFIG' in ns:fixed['clearing_config']=ns['CLEARING_CONFIG']
    (out/'fixed_inputs.json').write_text(json.dumps(fixed,ensure_ascii=False,indent=2)+'\n')
    (out/'scan_config.json').write_text(json.dumps(config,ensure_ascii=False,indent=2)+'\n')
    rows=[];checks=[]
    for mode in config['modes']:
        for source in values:
            for target in values:
                case=compute_arrival_case(ns,chapter3,config,mode,float(source),float(target))
                directory=_case_directory(out,mode,source,target);directory.mkdir(parents=True,exist_ok=True)
                try:
                    case['baseline_state'].to_csv(directory/'baseline_state.csv',index=False)
                    (directory/'parameters_and_status.json').write_text(json.dumps(dict(parameters=case['parameters'],metrics=case['metrics'],baseline_admission=case['baseline_admission']),ensure_ascii=False,indent=2)+'\n')
                    if case['metrics']['feasible']:
                        for field in ('offer','settlement','dispatch','network','segments','prices','sample_limits','checks'):
                            case[field].to_csv(directory/f'{field}.csv',index=False)
                        if 'services' in case:case['services'].to_csv(directory/'service_allocations.csv',index=False)
                        for field in ('costs','admissions','risk'):
                            case['curve'][field].to_csv(directory/f'{field}.csv',index=False)
                        case['physical']['layers'].to_csv(directory/'physical_capacity_layers.csv',index=False)
                        for size,run in case['curve']['runs'].items():
                            for name in ('summary','layers','audit'):
                                run[name].to_csv(directory/f'migration_{size:g}_{name}.csv.gz',index=False,compression='gzip')
                        case['model'].write(str(directory/'S2_full.lp'))
                        checks.append(case['checks'].assign(mode=mode,source_scale=source,target_scale=target))
                    rows.append(case['metrics'])
                    print(f'{MODE_LABELS[mode]} 源{source:g} 目标{target:g}: '+
                        (f'申报{case["metrics"]["available_capacity_mw"]:.3f}MW, 中标{case["metrics"]["awarded_mw"]:.3f}MW, 成本{case["metrics"]["system_cost_yuan"]:.2f}元'
                         if case['metrics']['feasible'] else case['metrics']['status']),flush=True)
                finally:
                    if 'model' in case:case['model'].dispose()
    metrics=pd.DataFrame(rows);checks=pd.concat(checks,ignore_index=True)
    invalid=metrics.loc[~metrics.feasible]
    extra=[dict(check='截止不可行格点不填造成本收益',passed=bool(invalid[['system_cost_yuan','up_reserve_cost_yuan','dco_profit_yuan']].isna().all().all()),evidence=len(invalid)),
           dict(check='格点数量完整',passed=len(metrics)==len(config['modes'])*len(values)**2,evidence=len(metrics)),
           dict(check='电网基线负荷未修改',passed=np.array_equal(ns['LOAD'],fixed['grid_load_mw']),evidence='固定电网负荷')]
    checks=pd.concat([checks,pd.DataFrame(extra)],ignore_index=True)
    metrics.to_csv(out/'metrics.csv',index=False);checks.to_csv(out/'acceptance.csv',index=False)
    extrema=[];representatives=[];tol=config['tolerance']
    for mode in config['modes']:
        valid=metrics[(metrics['mode']==mode)&metrics.feasible]
        if valid.empty:raise RuntimeError(mode+'无可行格点可绘制极值')
        for name,function in [('maximum',max),('minimum',min)]:
            value=function(valid.system_cost_yuan)
            ties=valid[np.isclose(valid.system_cost_yuan,value,rtol=0,atol=tol)].sort_values(['source_scale','target_scale'])
            for rank,row in enumerate(ties.to_dict('records')):
                extrema.append(dict(**row,extremum=name,representative=rank==0))
                if rank==0:representatives.append(dict(**row,extremum=name))
    pd.DataFrame(extrema).to_csv(out/'extrema_all_ties.csv',index=False)
    representative=pd.DataFrame(representatives);representative.to_csv(out/'extrema_representatives.csv',index=False)
    (out/'run_manifest.json').write_text(json.dumps(dict(cells=len(metrics),feasible=int(metrics.feasible.sum()),
        calculation_checks=len(checks),all_calculation_passed=bool(checks.passed.all()),
        code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()),ensure_ascii=False,indent=2)+'\n')
    if not checks.passed.all():raise AssertionError(checks.loc[~checks.passed].to_string(index=False))
    return dict(output_dir=out,metrics=metrics,checks=checks,extrema=representative,config=config,
        colors=ns['COLORS'],labels=ns['LABELS'])


def plot_arrival_sensitivity(result,first_figure):
    import matplotlib.pyplot as plt
    from matplotlib.colors import Normalize
    out=result['output_dir'];m=result['metrics'];manifest=[]
    style=dict(heat_size=(10.5,7),curve_size=(19,10),dpi=180,cmap='viridis',bad_color='#d5d5d5',empty_offer_ylim=(0,250))
    specs=[('available_capacity_mw','可申报虚拟备用容量 / MW','可申报容量'),
           ('system_cost_yuan','全系统调度成本 / 元','系统调度成本'),
           ('up_reserve_cost_yuan','全系统正备用出清成本 / 元','正备用出清成本'),
           ('dco_profit_yuan','数据中心利润 / 元','数据中心利润')]
    def save(fig,name,caption):
        number=first_figure+len(manifest)
        fig.text(.5,-.02,f'图 {number}',ha='center',va='top')
        paths=[]
        for suffix in ('png','pdf'):
            path=out/f'{name}.{suffix}';fig.savefig(path,dpi=style['dpi'],bbox_inches='tight');paths.append(str(path))
        plt.close(fig);manifest.append(dict(figure=number,name=name,caption=caption,files=paths))
    norms={key:Normalize(float(m[key].min()),float(m[key].max()) if m[key].max()>m[key].min() else float(m[key].min())+1) for key,_,_ in specs}
    for mode in result['config']['modes']:
        for key,label,title in specs:
            table=m[m['mode']==mode].pivot(index='target_scale',columns='source_scale',values=key).sort_index().sort_index(axis=1)
            fig,ax=plt.subplots(figsize=style['heat_size'],layout='constrained')
            cmap=plt.get_cmap(style['cmap']).copy();cmap.set_bad(style['bad_color'])
            im=ax.imshow(np.ma.masked_invalid(table.to_numpy()),origin='lower',aspect='auto',cmap=cmap,norm=norms[key],interpolation='nearest')
            for i in range(len(table)):
                for j in range(len(table.columns)):
                    v=table.iloc[i,j]
                    text='截止不可行' if not np.isfinite(v) else (f'{v:,.0f}' if key!='dco_profit_yuan' else f'{v:.1f}')
                    ax.text(j,i,text,ha='center',va='center',fontsize=9,color='black' if not np.isfinite(v) or norms[key](v)>.5 else 'white')
            ax.set_xticks(range(len(table.columns)),[f'{v:g}' for v in table.columns])
            ax.set_yticks(range(len(table.index)),[f'{v:g}' for v in table.index])
            ax.set(xlabel='任务源侧到达曲线倍率',ylabel='任务目标侧到达曲线倍率',title=f'{MODE_LABELS[mode]}：{title}')
            fig.colorbar(im,ax=ax,label=label)
            save(fig,f'{mode}_{key}',f'{MODE_LABELS[mode]}：{title}随到达倍率变化。')
            table.to_csv(out/f'{mode}_{key}_matrix.csv')
    for mode in result['config']['modes']:
        fig,axes=plt.subplots(2,3,figsize=style['curve_size'],layout='constrained')
        for row_index,extreme in enumerate(('maximum','minimum')):
            selected=result['extrema'][(result['extrema']['mode']==mode)&(result['extrema'].extremum==extreme)].iloc[0]
            directory=_case_directory(out,mode,selected.source_scale,selected.target_scale)
            offer=pd.read_csv(directory/'offer.csv');settlement=pd.read_csv(directory/'settlement.csv')
            segments=pd.read_csv(directory/'segments.csv');prices=pd.read_csv(directory/'prices.csv')
            name='最大成本' if extreme=='maximum' else '最小成本'
            prefix=f'{name}：源×{selected.source_scale:g}，目标×{selected.target_scale:g}'
            ax=axes[row_index,0]
            if offer.empty:
                ax.text(.5,.5,'可申报容量为0 MW\n无虚拟备用报价档位',ha='center',va='center',transform=ax.transAxes)
                ax.set_xlim(0,result['config']['bid_cap_mw'])
                ax.set_ylim(*style['empty_offer_ylim'])
            else:
                for column,color,label in [('lambda_dco','#4477AA','DCO'),('lambda_go','#EE7733','配套GO'),('lambda_joint','#0099AA','联合报价')]:
                    for k,r in enumerate(offer.itertuples()):
                        ax.plot([r.lower_mw,r.upper_mw],[getattr(r,column)]*2,color=color,lw=2.5,label=label if k==0 else None)
                        if k:
                            prev=offer.iloc[k-1][column]
                            ax.plot([r.lower_mw]*2,[prev,getattr(r,column)],color=color,ls=':',lw=1)
                for k,r in enumerate(offer.itertuples()):
                    awarded=settlement.iloc[k].awarded_mw
                    if awarded>0:ax.plot([r.lower_mw,r.lower_mw+awarded],[r.lambda_joint]*2,color='#0099AA',lw=7,alpha=.25)
                ax.set_xlim(0,max(result['config']['bid_cap_mw'],offer.upper_mw.max())*1.05)
                ax.legend(fontsize=8)
            ax.set(title=prefix+'\nV10完整报量报价',xlabel='累计虚拟备用申报容量 / MW',ylabel='报价 / 元/(MW·h)')
            ax.grid(alpha=.2)
            for col,area in enumerate((1,2),start=1):
                ax=axes[row_index,col]
                shared=result['config'].get('shared_reserve',False)
                table=segments[(segments.direction=='up') & (True if shared else segments.area==area)].sort_values(['price','resource','segment'])
                previous_full=previous_available=0.;seen=set()
                for r in table.itertuples():
                    color=result['colors'][r.resource]
                    label=result['labels'][r.resource] if r.resource not in seen else None
                    ax.plot([previous_full,previous_full+r.offered_mw],[r.price]*2,color=color,ls='--',lw=1,alpha=.6)
                    if r.available_mw>0:
                        ax.plot([previous_available,previous_available+r.available_mw],[r.price]*2,color=color,lw=2.7,label=label)
                        if r.awarded_mw>0:ax.plot([previous_available,previous_available+r.awarded_mw],[r.price]*2,color=color,lw=8,alpha=.3)
                    previous_full+=r.offered_mw;previous_available+=r.available_mw;seen.add(r.resource)
                pr=prices[(prices.area==area)&(prices.direction=='up')].iloc[0]
                ax.axvline(pr.demand_mw,color='#CC3311',ls='--',label=f'需求 {pr.demand_mw:g} MW')
                ax.axhline(pr.clearing_price,color='#333333',ls=':',label=f'出清价 {pr.clearing_price:.2f}')
                ax.set(title=prefix+f'\n区域{area}正备用',xlabel='累计申报/可用容量 / MW',ylabel='报价 / 元/(MW·h)',xlim=(0,max(previous_full,previous_available)+3))
                ax.text(.98,.04,('全系统共享：粗线为总中标\n区域分配另存service_allocations.csv' if shared else '虚线：全部申报；实线：当前可用\n粗线：实际中标'),ha='right',va='bottom',transform=ax.transAxes,fontsize=8)
                ax.legend(fontsize=8,ncol=2);ax.grid(alpha=.2)
        fig.suptitle(f'{MODE_LABELS[mode]}：系统成本极值对应的报价与两区域正备用出清',fontsize=14)
        save(fig,f'{mode}_extrema_curves',f'{MODE_LABELS[mode]}：成本极值对应的量价曲线。')
    (out/'figure_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    return manifest


def _direction(pivot,axis,tol):
    a=pivot.to_numpy();before=np.take(a,range(a.shape[axis]-1),axis=axis);after=np.take(a,range(1,a.shape[axis]),axis=axis)
    d=(after-before)[np.isfinite(before)&np.isfinite(after)]
    if not len(d):return '无相邻可行格点可比较'
    if np.all(np.abs(d)<=tol):return '保持不变'
    if np.all(d>=-tol):return '非递减，存在增长及可能的平台'
    if np.all(d<=tol):return '非递增，存在下降及可能的平台'
    return '有增有减，不能概括为单调变化'


def write_arrival_report(result):
    out=result['output_dir'];m=result['metrics'];tol=result['config']['tolerance']
    fixed=json.loads((out/'fixed_inputs.json').read_text());p=fixed['parameters']
    lines=['# 6.2.2 任务到达曲线敏感性分析：仿真说明与验算','',
        f'两侧倍率均为0.25～2、步长0.25，共64组，分别计算当小时执行和允许排队，共{len(m)}个模式格点。每个格点按倍率放缩整条名义到达及同一组随机样本；不放缩处理能力、电网负荷、备用需求和机组报价。alpha={p["alpha"]}，任务大小{p["task_size_gb"]:g}GB；源/目标处理能力分别为{p["processing_limits"][0]:.2f}/{p["processing_limits"][1]:.2f}任务/h。', '',
        f'固定带宽{result["config"]["bandwidth_gb_h"]:g}GB/h，G2配套及报量上限{result["config"]["bid_cap_mw"]:g}MW，三档各10MW、150/160/180元/(MW·h)。S2身份不变：G2保留电能量，退出普通备用及偏差响应。固定电网基线使本实验的成本变化主要来自任务迁移容量及报价变化，不能解释为任务规模变化引起的全系统用电量变化。','',
        '当小时容量受目标名义空闲处理能力约束；允许排队容量不受当时空闲能力直接限制，但仍须在第三章预测接收模型中满足目标任务截止。原始物理容量、100样本共同源侧交付上限、截止可行申报容量、中标量均分列保存。样本共同交付上限不是样本外鲁棒保证；随机运行仍按当前已揭示到达执行，不能用其未来信息调度。','',
        '原第三章immediate策略在随机运行时优先处理迁入任务，可能使部分本地任务延后，其影响仍计入恢复期风险成本；第二章物理容量的“目标空闲能力”来自名义基线。','',
        '## 计算状态与可比范围','',m.groupby(['mode','status'],dropna=False).size().rename('格点数').reset_index().to_markdown(index=False),'',
        '目标倍率过大时，14时以前已接受的本地任务在现有14000任务/h能力下无法满足预测截止，基线预测接收LP不可行。不能通过拒绝未来新任务或降低报量撤销过去承诺，故此类格点的成本/利润保持NaN并在图中标灰。其他已接受源侧任务允许逾期后继续处理，按既有源侧模型和联合风险基线计算，不声称所有放大工况均满足源侧截止。','']
    for mode in result['config']['modes']:
        subset=m[m['mode']==mode];valid=subset[subset.feasible]
        lines+=['## '+MODE_LABELS[mode]+'：趋势与瓶颈','']
        for key,label in [('available_capacity_mw','可申报容量'),('system_cost_yuan','系统调度成本'),('up_reserve_cost_yuan','正备用成本'),('dco_profit_yuan','数据中心利润')]:
            table=subset.pivot(index='target_scale',columns='source_scale',values=key).sort_index().sort_index(axis=1)
            lines.append(f'- {label}：固定目标倍率、增大源倍率时{_direction(table,1,tol)}；固定源倍率、增大目标倍率时{_direction(table,0,tol)}。比较仅限相邻可行格点。')
        lines+=['',f'本模式可行{len(valid)}格，其中零容量{int((valid.available_capacity_mw<=tol).sum())}格；申报容量范围{valid.available_capacity_mw.min():.3f}～{valid.available_capacity_mw.max():.3f}MW，利润范围{valid.dco_profit_yuan.min():.2f}～{valid.dco_profit_yuan.max():.2f}元。', '',
            '源侧放缩提高了可迁移任务，但固定30MW配套及申报上限使增长较早进入平台；当前源侧0.25倍名义可迁功率约29.71MW，已经接近该上限，实际申报另受100个样本的最低源侧可交付量限制。不能把容量平台误解为源侧任务没有增加。','']
        lines += [f'实际申报档数取值为{sorted(valid.offered_segments.astype(int).unique().tolist())}。固定30MW上限及10MW档宽意味着至多三档；源侧0.25倍已接近三档容量，继续放大源侧可能只补足末档宽度或改变报价，不保证出现更多档位。','']
        if mode=='immediate':
            lines+=['当目标名义服务占满当小时处理能力时，物理迁入容量为零，即使未来可能有空闲时间也不能在本模式中等待。零容量格点仍可正常求解无虚拟备用的S2，且因G2已退出普通备用，其成本不必等于S1；无中标时DCO利润为零。','']
        else:
            lines+=['允许排队时，降低目标到达不一定提高原式单时点物理容量；它首先可能改善预测接收比例、机会和风险成本，再改变报价、中标及结算价格。因此不能把第二章当小时容量的目标倍率单调规律直接套到排队方式。','']
            example=valid[np.isclose(valid.source_scale,1.)].sort_values('target_scale')
            if len(example)>1:
                low,high=example.iloc[0],example.iloc[-1]
                if np.isclose(low.awarded_mw,high.awarded_mw,atol=tol) and np.isclose(low.clearing_price,high.clearing_price,atol=tol):
                    lines += [f'另一个分配机制效应：固定源侧倍率1，目标倍率{low.target_scale:g}→{high.target_scale:g}时，中标均为{low.awarded_mw:.2f}MW，出清价均为{low.clearing_price:.2f}元/(MW·h)，但DCO报价成本{low.dco_bid_cost_yuan:.2f}→{high.dco_bid_cost_yuan:.2f}元、分成收入{low.dco_gross_revenue_yuan:.2f}→{high.dco_gross_revenue_yuan:.2f}元，利润{low.dco_profit_yuan:.2f}→{high.dco_profit_yuan:.2f}元。分成比例按DCO与GO成本贡献计算，DCO成本降低也可能降低其分成份额；因此低成本不保证DCO净利润更高，不能将利润上升等同于系统经济性改善。','']
        shown=valid[['source_scale','target_scale','physical_capacity_mw','sample_source_limit_mw','available_capacity_mw','awarded_mw','offered_segments','system_cost_yuan','up_reserve_cost_yuan','dco_profit_yuan','clearing_price']]
        lines+=['### 系统成本极值','',result['extrema'][result['extrema']['mode']==mode][['extremum','source_scale','target_scale','system_cost_yuan','up_reserve_cost_yuan','dco_profit_yuan','available_capacity_mw','awarded_mw']].to_markdown(index=False,floatfmt='.4f'),'']
        # 从相邻带宽实验扩展为相邻到达倍率比较，主动寻找收益反转。
        declines=[]
        for axis,group_key,sort_key in [('源倍率','target_scale','source_scale'),('目标倍率','source_scale','target_scale')]:
            for _,group in valid.groupby(group_key):
                group=group.sort_values(sort_key).reset_index(drop=True)
                for i in range(1,len(group)):
                    if not np.isclose(group.loc[i,sort_key]-group.loc[i-1,sort_key],result['config']['scale_step']):continue
                    delta=group.loc[i,'dco_profit_yuan']-group.loc[i-1,'dco_profit_yuan']
                    if delta < -tol:declines.append((delta,axis,group.iloc[i-1],group.iloc[i]))
        if declines:
            _,axis,before,after=min(declines,key=lambda x:x[0])
            s0=pd.read_csv(_case_directory(out,mode,before.source_scale,before.target_scale)/'settlement.csv')
            s1=pd.read_csv(_case_directory(out,mode,after.source_scale,after.target_scale)/'settlement.csv')
            weight0=float((s0.phi_dco*s0.awarded_mw).sum());weight1=float((s1.phi_dco*s1.awarded_mw).sum())
            price_effect=(after.clearing_price-before.clearing_price)*weight0*p['dt']
            mix_effect=after.clearing_price*(weight1-weight0)*p['dt']
            cost_effect=-(after.dco_bid_cost_yuan-before.dco_bid_cost_yuan)
            if abs(price_effect+mix_effect+cost_effect-(after.dco_profit_yuan-before.dco_profit_yuan))>tol:raise AssertionError('到达敏感性收益分解不一致')
            lines+=['### 特殊情况与收益分解','',
                f'增大{axis}时的最大相邻利润下降：源/目标倍率从({before.source_scale:g},{before.target_scale:g})变为({after.source_scale:g},{after.target_scale:g})；申报容量{before.available_capacity_mw:.3f}→{after.available_capacity_mw:.3f}MW，中标{before.awarded_mw:.3f}→{after.awarded_mw:.3f}MW，出清价{before.clearing_price:.2f}→{after.clearing_price:.2f}元/(MW·h)，利润{before.dco_profit_yuan:.2f}→{after.dco_profit_yuan:.2f}元。按先价格后中标与分成组合分解：价格效应{price_effect:+.2f}元，中标与分成组合效应{mix_effect:+.2f}元，报价成本效应{cost_effect:+.2f}元。','']
            directory0=_case_directory(out,mode,before.source_scale,before.target_scale)
            directory1=_case_directory(out,mode,after.source_scale,after.target_scale)
            c0=pd.read_csv(directory0/'costs.csv').iloc[-1];c1=pd.read_csv(directory1/'costs.csv').iloc[-1]
            lines += [f'相邻格点的成本分项为：机会成本{c0.opportunity_cost:.2f}→{c1.opportunity_cost:.2f}元，增量风险成本{c0.risk_cost:.2f}→{c1.risk_cost:.2f}元，迁移成本{c0.migration_cost:.2f}→{c1.migration_cost:.2f}元。对照这两目录的costs.csv、settlement.csv和risk.csv可区分成本变化与价格变化。','']
            if after.available_capacity_mw<=tol:
                lines += ['这里利润归零的直接原因是目标当小时服务已占满，申报与中标量归零，而非出清价格降低。','']
            elif np.isclose(before.awarded_mw,after.awarded_mw,atol=tol) and np.isclose(before.clearing_price,after.clearing_price,atol=tol):
                lines += ['这里中标量与出清价未变，净收益下降主要反映报价成本及按成本贡献确定的分成比例变化；不是新增容量压低市场价格的情形。','']
            r0=pd.read_csv(directory0/'risk.csv');r1=pd.read_csv(directory1/'risk.csv')
            r0=r0[r0.migration_gb==r0.migration_gb.max()];r1=r1[r1.migration_gb==r1.migration_gb.max()]
            risk_pair=r0.merge(r1,on='age',suffixes=('_before','_after'))
            if len(risk_pair) and abs(c1.risk_cost-c0.risk_cost)>tol:
                index=(risk_pair.risk_cost_after-risk_pair.risk_cost_before).abs().idxmax();row=risk_pair.loc[index]
                lines += [f'贡献变化最大的年龄层为d={int(row.age)}：无迁移基线联合逾期暴露CVaR为{row.baseline_cvar_before:.2f}→{row.baseline_cvar_after:.2f}，迁移后为{row.migrated_cvar_before:.2f}→{row.migrated_cvar_after:.2f}；取正增量为{row.positive_increment_before:.2f}→{row.positive_increment_after:.2f}。本模型收费依据“同一格点迁移相对无迁移的联合CVaR正增量”，基线风险随到达倍率变化，增量风险可以下降；不能据此声称总逾期暴露下降。','']
        else:lines+=['本模式未观察到相邻可行倍率增大时利润下降的格点，不能由此推定其他参数范围没有反转。','']
        shown.to_csv(out/f'{mode}_summary.csv',index=False)
    lines+=['## 极值曲线与验收','',
        '最大/最小值仅从各模式系统成本热力图的可行原始格点选取；extrema_all_ties.csv保留全部并列点，代表点按源倍率、目标倍率升序选择。两区域备用不合并为统一价格；曲线显示全部申报、当前基准出力下可用容量、实际中标、区域需求和本区域联合边际价。虚拟资源零容量时明确没有报价档位。','',
        f'计算验收{int(result["checks"].passed.sum())}/{len(result["checks"])}通过。成本由电能量、正备用与负备用报价成本之和回算；利润采用式（97），部分档中标的报价成本不等于实际中标量另行仿真的非线性成本。','',
        '格点目录保存baseline_state、parameters_and_status、sample_limits、物理容量分层、costs/admissions/risk、逐层随机运行、offer、settlement、dispatch、segments、prices、network及完整S2 LP。metrics.csv包含所有128个模式格点和不可行原因，六张热力图与极值曲线共用这些结果。','',
        '本实验保留原电网基线、需求、30MW上限及既有预测接收策略，不为展示目标调整这些边界。传输仍为原流水迁移与处理并行口径；单时点queued物理容量不单独代表未来截止保障，实际报价量另通过预测接收截止可行边界限制。']
    mapping=[('7—15','到达及样本同比放缩、处理能力固定；逐批次队列守恒','nominal_state；simulate_policy'),
             ('1、18—24','带宽/源任务/目标即刻空闲/配套和节点容量上限','compute_max_reserve'),
             ('第三章预测接收LP','截止可行基线与最大可申报边界；100样本共同源侧上限','solve_admission；_deadline_cap'),
             ('28—38','同格点无迁移基线增量成本和相邻成本差报价','compute_offer_curve；build_offers'),
             ('46、97','逐档实际中标分成收入减DCO报价成本','settle_dco'),
             ('第四章联合目标','固定电网负荷下S2电能量和正负备用联合优化','add_energy；add_recourse')]
    pd.DataFrame(mapping,columns=['formula_id','execution_relation','implementation']).to_csv(out/'formula_audit.csv',index=False)
    path=out/'仿真说明与验算.md';path.write_text('\n'.join(lines)+'\n',encoding='utf-8');return path
