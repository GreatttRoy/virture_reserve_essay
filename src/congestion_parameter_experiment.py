"""独立参数候选的任务链、对照表和报告；复用原有数学计算函数。"""
from copy import deepcopy
from pathlib import Path
import hashlib
import json
import numpy as np
import pandas as pd
from . import ch2_simulation as task2
from . import ch3_simulation as task3
from . import congestion_clearing as market
from .congestion_parameter_search import ROOT, reserve_derivatives, summarize


def run_task_chain(parameters, chapter3_parameters, root):
    """重新计算相同主任务输入与报价，跳过能力/风险的候选扫描和压力敏感性。"""
    root=Path(root);p2=deepcopy(parameters)
    arrivals,caps,inputs=task2.load_inputs(p2,root)
    p2['processing_limits']=caps.tolist()
    p2['generator_reserve_mw']=float(caps[1]*p2['alpha'][1]*p2['generator_limit_factor'])
    out2=root/p2['output_dir'];out2.mkdir(parents=True,exist_ok=True)
    base=task2.simulate(p2,arrivals,migration=False)
    inputs.to_csv(out2/'input_conversion.csv',index=False)
    for field,name in [('summary','baseline_hourly'),('layers','baseline_age_layers')]:base[field].to_csv(out2/f'{name}.csv.gz',index=False,compression='gzip')
    p,forecast=task3.load_parameters(chapter3_parameters,p2,root)
    samples,sigma,retries=task3.sample_arrivals(p,forecast)
    modes={mode:task3.compute_offer_curve(p,forecast,samples,mode) for mode in task3.MODES}
    costs=pd.concat([r['costs'] for r in modes.values()],ignore_index=True)
    offers=task3.build_offers(p,costs)
    admissions=pd.concat([r['admissions'] for r in modes.values()],ignore_index=True)
    out=root/p['output_dir'];out.mkdir(parents=True,exist_ok=True)
    checks=[]
    def check(name,ok,detail):checks.append(dict(check=name,passed=bool(ok),detail=str(detail)))
    tol=1e-5
    check('第二章输入功率逆映射',np.max(abs(inputs.power_mw-inputs.reconstructed_power_mw))<tol,inputs.shape)
    check('第二章基准逐层守恒',base['layers'][['queue_residual','formula13_residual']].abs().max().max()<tol,base['max_total_balance'] if 'max_total_balance' in base else base['final_hour'])
    for k,center in enumerate(task2.CENTERS):
        f=base['summary'].query('center==@center').sort_values('hour')
        residual=f.external_arrivals.to_numpy()+np.r_[0.,f.remaining.to_numpy()[:-1]]-f.processed.to_numpy()-f.remaining.to_numpy()
        check('第二章_'+center+'_独立逐时守恒',abs(residual).max()<tol,abs(residual).max())
        check('第二章_'+center+'_能力非负及尾部清空',f.processing_rate.max()<=caps[k]+tol and f.remaining.min()>=-tol and f.iloc[-1].remaining<tol,f.iloc[-1].remaining)
    repeated,_,_=task3.sample_arrivals(p,forecast)
    check('同一随机种子和样本重现',np.array_equal(samples,repeated),p['seed'])
    old_samples=np.load(root/ROOT/'baseline/arrival_samples.npz')
    check('相对旧主场景样本不变',np.array_equal(samples,old_samples['samples']) and np.array_equal(forecast,old_samples['forecast']),samples.shape)
    baseline_offer=pd.read_csv(ROOT/'baseline/input_offer.csv')
    queued=offers.query('mode=="queued"').reset_index(drop=True)
    check('第三章真实报价与旧主场景一致',np.allclose(queued[['lambda_dco','lambda_go','lambda_joint']],baseline_offer[['lambda_dco','lambda_go','lambda_joint']],atol=1e-8),queued.lambda_joint.tolist())
    frames={field:[] for field in ('summary','layers','audit')}
    for mode,result in modes.items():
        z=result['costs'];o=offers.query('mode==@mode')
        check(mode+'_零迁移增量为零',z.iloc[0][['opportunity_cost','risk_cost','migration_cost','generator_cost']].astype(float).abs().max()<tol,'同一基线')
        check(mode+'_CVaR独立排序复核',z.cvar_independent_error.max()<tol,z.cvar_independent_error.max())
        check(mode+'_DCO相邻增量成本回算',abs((o.lambda_dco*o.increment_mw*p['dt']).sum()-z.iloc[-1].dco_cost)<tol,z.iloc[-1].dco_cost)
        check(mode+'_GO相邻增量成本回算',abs((o.lambda_go*o.increment_mw*p['dt']).sum()-z.iloc[-1].generator_cost)<tol,z.iloc[-1].generator_cost)
        check(mode+'_联合报价逐档相加',np.allclose(o.lambda_joint,o.lambda_dco+o.lambda_go+p['lambda_profit']),o.lambda_joint.tolist())
        for size,run in result['runs'].items():
            t=run['summary'];l=run['layers'];audit=run['audit'];nominal=result['nominal_runs'][size]
            check(f'{mode}_{size:g}_任务守恒',run['max_total_balance']<tol and l[['queue_residual','formula13_residual']].abs().max().max()<tol,run['max_total_balance'])
            check(f'{mode}_{size:g}_处理带宽容量',audit.max_processing_excess.max()<tol and audit.min_remaining.min()>=-tol and t.migrated_out.max()<=p['bandwidth_gb_h']*p['dt']/p['task_size_gb']+tol,audit.max_processing_excess.max())
            check(f'{mode}_{size:g}_迁移收支及尾部清空',abs(t.migrated_out.sum()-t.migrated_in.sum())<tol and t[t.hour==run['final_hour']].remaining.max()<tol,run['final_hour'])
            check(f'{mode}_{size:g}_名义样本截止保障',nominal['exposure'].sum()<tol,nominal['exposure'].sum())
            for field in frames:frames[field].append(run[field].assign(mode=mode,migration_gb=size))
        for col in ('opportunity_cost','risk_cost','migration_cost'):
            check(f'{mode}_{col}_如实非递减',bool((np.diff(z[col])>=-tol).all()),z[col].tolist())
    # 仅为独立正确性检查：固定接收量后改变未来到达，不做收益敏感性。
    rho=float(admissions.query('mode=="queued" and migration_gb==0').baseline_rho.iloc[0])
    altered=samples[:1].copy();hour=p['nonanticipation_test_hour'];altered[:,:,hour:]*=p['nonanticipation_test_future_factor']
    before=task3.simulate_policy(p,samples[:1],rho,mode='queued',details=True)['summary']
    after=task3.simulate_policy(p,altered,rho,mode='queued',details=True)['summary']
    cols=['accepted','processed','remaining','overdue_backlog']
    check('任务信息非预见性',np.allclose(before[before.hour<hour][cols],after[after.hour<hour][cols]),hour)
    checks=pd.DataFrame(checks);checks['category']='calculation';checks.to_csv(out/'acceptance.csv',index=False)
    if not checks.passed.all():raise AssertionError(checks.query('not passed').to_string(index=False))
    for name,frame in [('cost_scan',costs),('offer_curve',offers),('admission',admissions)]:frame.to_csv(out/f'{name}.csv',index=False)
    for field,items in frames.items():pd.concat(items,ignore_index=True).to_csv(out/f'task_{field}.csv.gz',index=False,compression='gzip')
    for field in ('risk','auxiliary','exposures'):
        pd.concat([r[field] for r in modes.values()],ignore_index=True).to_csv(out/f'{field}.csv.gz',index=False,compression='gzip')
    np.savez_compressed(out/'arrival_samples.npz',forecast=forecast,samples=samples,sigma=sigma)
    (out/'parameters.json').write_text(json.dumps(p,ensure_ascii=False,indent=2)+'\n')
    (out/'task_manifest.json').write_text(json.dumps(dict(sensitivity_enabled=False,seed=p['seed'],checks_passed=bool(checks.passed.all()),negative_resamples=retries),ensure_ascii=False,indent=2)+'\n')
    checks2=checks[checks['check'].str.startswith('第二章')].copy();checks2.to_csv(out2/'acceptance.csv',index=False)
    return dict(parameters=p2,inputs=inputs,baseline=base,checks=checks2,output_dir=out2),dict(parameters=p,forecast=forecast,samples=samples,sigma=sigma,costs=costs,offers=offers,admissions=admissions,modes=modes,checks=checks,output_dir=out)


def parameter_comparison(config, out):
    base=json.loads((ROOT/'baseline/simulation_parameters.json').read_text());rows=[]
    def visit(before,after,path=''):
        if isinstance(before,dict) and isinstance(after,dict):
            for key in before:
                if key in after:visit(before[key],after[key],path+'.'+key if path else key)
        elif before!=after:rows.append(dict(parameter=path,baseline=json.dumps(before,ensure_ascii=False),candidate=json.dumps(after,ensure_ascii=False)))
    visit(base,config);frame=pd.DataFrame(rows);frame.to_csv(Path(out)/'parameter_changes.csv',index=False)
    units=[]
    for g in config['thermal']:
        units.append(dict(resource=g,area=1 if g in ('G1','G2','G3','G8') else 2,bus=config['resource_bus'][g],initial_power_mw=config['initial_power_mw'][g],
            minimum_power_mw=0,maximum_power_mw=config['thermal_max_mw'],ramp_per_period_mw=config['ramp_mw'],
            energy_prices=json.dumps(config['energy_prices'][g]),reserve_prices=json.dumps(config['reserve_prices'][g]),energy_segments='5×100 MW',reserve_segments='3×10 MW'))
    pd.DataFrame(units).to_csv(Path(out)/'unit_parameters.csv',index=False)
    # 同一物理经济配置用于S1/S2，仅参与集合不同。
    schemes=[]
    for scheme,sets in config['reserve_resource_sets'].items():
        for a in (1,2):
            schemes.append(dict(scheme=scheme,area=a,wind_mw=config['wind_forecast_mw'][str(a)],error_min_mw=config['wind_error_bounds_mw'][str(a)][0],error_max_mw=config['wind_error_bounds_mw'][str(a)][1],
                up_requirement_mw=config['wind_forecast_mw'][str(a)]*config['reserve_requirement_fraction'][str(a)]['up'],down_requirement_mw=config['wind_forecast_mw'][str(a)]*config['reserve_requirement_fraction'][str(a)]['down'],
                ordinary=','.join(g for g in sets['ordinary_thermal'] if (g in ('G1','G2','G3','G8'))==(a==1)),virtual=','.join(sets['virtual']) if a==2 else ''))
    pd.DataFrame(schemes).to_csv(Path(out)/'scheme_input_comparison.csv',index=False)
    return frame


def finish_candidate(integrated, notebook, candidate_id):
    grid=integrated['grid'];out=integrated['out'];c=grid['config'];changes=parameter_comparison(c,out)
    multistep=reserve_derivatives(c);multistep.to_csv(out/'reserve_price_multistep_audit.csv',index=False)
    individual=multistep.query('kind=="individual"')
    if not individual.passed.all():raise AssertionError('备用多步长价格微扰未通过')
    cut_rows=[]
    for scheme in ('S1','S2'):
        for sample,generator in enumerate(('G1','G3','G9')):
            alternative=deepcopy(c)
            alternative['energy_prices'][generator]=[x*(.7 if sample%2==0 else 1.3) for x in c['energy_prices'][generator]]
            other=market.solve(market.prepare(alternative),scheme)
            if other['status']!=2:raise AssertionError('割独立可行点生成失败')
            # 仅改变生成验证点的报价；原物理可行集相同，费用按原报价回算。
            reserve_cost=c['dt_hours']*sum(c['reserve_prices'][g][k]*q for (g,d,k),q in other['q'].items())
            for i,cut in enumerate(grid['benders'][scheme]['cuts']):
                if cut['kind']=='feasibility':
                    violation=cut['proof']-sum(cut['ray'][g]*(other['p'][g]-cut['point'][g]) for g in other['p'])
                else:
                    violation=cut['value']+sum(cut['gradient'][g]*(other['p'][g]-cut['point'][g]) for g in other['p'])-reserve_cost
                cut_rows.append(dict(scheme=scheme,sample=sample,cut=i,kind=cut['kind'],violation=max(0.,violation),passed=violation<1e-5))
            other['model'].dispose()
    cut_checks=pd.DataFrame(cut_rows);cut_checks.to_csv(out/'benders_cut_independent_points.csv',index=False)
    if not cut_checks.passed.all():raise AssertionError('Benders割在独立可行点失效')
    # 不更改价格，仅对展示目标的稳定性给出额外诊断。
    derivatives=individual.query('scheme=="S1" and direction=="up"').pivot(index='step_mw',columns='area',values='right')
    robust_gap=bool((derivatives[2]>=derivatives[1]*1.05).all())
    up=individual.query('direction=="up" and area==2')
    bounds=up.groupby('scheme').agg(minimum_left=('left','min'),maximum_right=('right','max'))
    robust_drop=bool(bounds.loc['S2','maximum_right']<=.95*bounds.loc['S1','minimum_left']+.01)
    targets=integrated['targets']
    targets.loc[targets.target.str.contains('S1区域2正备用价格至少比区域1高'),'passed']=robust_gap
    targets.loc[targets.target.str.contains('S2区域2正备用价格降低至少5%'),'passed']=robust_drop
    targets.to_csv(out/'main_targets.csv',index=False)
    (out/'price_stability.json').write_text(json.dumps(dict(stable_area_price_gap=robust_gap,stable_area2_price_drop=robust_drop,
        max_right_derivative_gap=float(abs(derivatives[2]-derivatives[1]).max()),all_individual_audits_passed=True,
        price_intervals=bounds.to_dict('index')),indent=2)+'\n')
    rc=grid['frames']['regional_costs'];system=rc.groupby('scheme')[['energy_cost','up_reserve_cost','down_reserve_cost','total_cost']].sum()
    system['reserve_cost']=system.up_reserve_cost+system.down_reserve_cost;system.to_csv(out/'system_cost_breakdown.csv')
    payments=pd.read_csv(out/'service_region_payments.csv')
    finance=integrated['finance'];metrics=summarize(c,grid['results'],grid['offer'])
    comparable=[]
    for file,cols in [('scheme_comparison.csv',['total_cost','energy_cost','reserve_cost']),('dc_income_comparison.csv',['net_income']),('service_region_payments.csv',['payment'])]:
        old=pd.read_csv(ROOT/'baseline'/file);new=pd.read_csv(out/file)
        keys=['scheme']+(['service_area','direction'] if 'payments' in file else [])
        merged=old[keys+cols].merge(new[keys+cols],on=keys,suffixes=('_baseline','_candidate'))
        for row in merged.to_dict('records'):
            for col in cols:comparable.append(dict(**{k:row[k] for k in keys},metric=col,baseline=row[col+'_baseline'],candidate=row[col+'_candidate']))
    pd.DataFrame(comparable).to_csv(out/'baseline_result_comparison.csv',index=False)
    report=f'''# 只调参数候选 {candidate_id}：参数与验收

本候选入口：`{notebook}`。现有主场景未覆盖；两方案采用相同物理经济输入，仅保留原备用参与集合差异。未修改出清、响应、节点价格和服务区域结算公式。

## 结果

系统成本节省 **{100*metrics['saving_fraction']:.3f}%**；S2数据中心净利润 **{metrics['profit2']:.2f}元**，为DR净收益231元的 **{metrics['profit2']/231:.3f}倍**。S1有 **{metrics['congested']}条**经济阻塞联络线；S2最小线路余量 **{metrics['margin2']:.3f}MW**。

{integrated['targets'].to_markdown(index=False)}

## 调度报价成本（按资源所在地归集）

{rc.to_markdown(index=False)}

全系统分项：

{system.reset_index().to_markdown(index=False)}

## 服务区域备用结算支出

{payments.to_markdown(index=False)}

结算支出是服务区域价格乘服务中标容量；与上述申报成本不同。虚拟备用仍按服务区域总收入、实际中标档位比例及原DCO/GO比例分成。

## 参数变化

{changes.to_markdown(index=False)}

G2报价、档位容量、第三章样本与真实报价、DR价格/容量及分成规则保持。候选仅改变允许调整的输入参数；参数为算例设计值，不声称实测。

## 结构限制与验证

备用需求覆盖误差幅度时，当前容量分配关系使采购余量可跨服务区域调整，稳定分区备用价格不能通过参数单独制造。详见上级目录`结构性分价核对.md`。本候选S1右导数最大区域差 **{abs(derivatives[2]-derivatives[1]).max():.6g}元/MWh**，不能将数值误差视为分价。

完整LP/Benders、九场景平衡、响应容量与网络、PTDF/相角一致性、单步及多步双向价格微扰、任务守恒/CVaR/非预见性、支付与收入及分档分成守恒均独立验算。对应CSV保留原始值；展示失败项不改写。

{finance.to_markdown(index=False)}

只保留图1—7和成本口径补充图8，子图序号及标题位于上方；不运行DR/风险/线路敏感性，也不进行第三章压力工况和经济标定搜索。迁移量网格用于构建真实报价，不属于额外敏感性实验。

调用后的电能量费用支付仅保存为后续备忘，本轮未实现、未试验。
'''
    (out/'参数与验收说明.md').write_text(report)
    manifest=dict(candidate_id=candidate_id,notebook=str(notebook),sensitivity_enabled=False,all_physical_checks_passed=True,
        all_display_targets_passed=bool(integrated['targets'].query('category=="展示目标"').passed.all()),
        source_hashes={str(p):hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in ['src/congestion_clearing.py','src/ch4_congestion_integration.py','src/congestion_parameter_search.py','src/congestion_parameter_experiment.py']})
    (out/'candidate_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    return out/'参数与验收说明.md'
