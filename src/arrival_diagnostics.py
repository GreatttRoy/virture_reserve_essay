"""Arrival diagnostics with separate resource potential and counterfactual market clearing."""
import copy
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd
from .arrival_sensitivity import _state, _deadline_cap, compute_arrival_case
from .ch2_simulation import compute_max_reserve
from .ch3_simulation import solve_admission
from .congestion_sensitivity import namespace

DEFAULT_CONFIG = dict(source_scales=[.25,.30,.35,.40,.45,.50,.75,1.,1.25,1.5,1.75,2.],
    target_scales=[.25,.50,.75,.80,.85,.90,.95,1.,1.05,1.10,1.15,1.20,1.25,1.5,1.75,2.],
    relaxed_bandwidth_gb_h=20000., relaxed_cap_mw=200., relaxed_node_load_mw=210., relaxed_go_tail_price=220., fixed_source=1.,
    representative_sources=[.25,1.], representative_targets=[.5,.75,1.,1.25,2.],
    output_dir='outputs/ch6_congestion_1103/arrival_diagnostics', first_figure=22)


def capacity_case(chapter, cfg, source, target, bandwidth, go_cap, bid_cap, node_cap):
    p=copy.deepcopy(chapter['parameters']); p.update(bandwidth_gb_h=bandwidth,generator_reserve_mw=go_cap)
    fc=chapter['forecast']*np.array([source,target])[:,None]
    samples=chapter['samples']*np.array([source,target])[None,:,None]
    prior=solve_admission({**p,'service_hour':0},fc,np.zeros(p['arrival_hours']),'queued')
    if prior['rho'] is None:return dict(status='initial_admission_infeasible',capacity_mw=np.nan,bottlenecks='Infeasible')
    p['pre_service_target_admission']=prior['rho']
    base=solve_admission(p,fc,np.zeros(p['arrival_hours']),'queued')
    if base['rho'] is None:return dict(status='baseline_deadline_infeasible',capacity_mw=np.nan,bottlenecks='Infeasible')
    snap,nominal=_state(p,fc)
    common=min(_state(p,a)[1] for a in samples)
    physical=compute_max_reserve(p,snap,'queued')
    limits=dict(S=min(nominal,common),B=bandwidth*p['alpha'][0]/p['task_size_gb'],
                G=go_cap*p['alpha'][0]/p['alpha'][1],O=bid_cap,N=node_cap)
    upper=min(physical['max_reserve_mw'],*limits.values())
    cap=_deadline_cap(p,fc,'queued',upper,base['rho'],cfg)
    # Independently test deadline feasibility at the source-only upper boundary.
    deadline=_deadline_cap(p,fc,'queued',limits['S'],base['rho'],cfg)
    limits['D']=deadline
    active=[k for k,v in limits.items() if abs(v-cap)<=2*cfg['capacity_search_tolerance_mw']]
    # At source boundary, a feasible deadline is not evidence that deadline limits capacity.
    if deadline>=limits['S']-2*cfg['capacity_search_tolerance_mw'] and 'D' in active:active.remove('D')
    return dict(status='optimal',capacity_mw=cap,bottlenecks='+'.join(active),
        nominal_source_mw=nominal,common_source_mw=common,physical_capacity_mw=physical['max_reserve_mw'],
        baseline_admission_ratio=base['rho'],pre_service_admission_ratio=prior['rho'],
        deadline_boundary_censored=deadline>=limits['S']-2*cfg['capacity_search_tolerance_mw'],
        physical_violation=physical['max_constraint_violation'],
        **{f'{k}_limit_mw':v for k,v in limits.items()},**{f'{k}_slack_mw':v-cap for k,v in limits.items()})


def run(root, config=None):
    root=Path(root); config=copy.deepcopy(config or DEFAULT_CONFIG)
    origin=root/'outputs/ch6_congestion_1103/arrival';out=root/config['output_dir'];out.mkdir(parents=True,exist_ok=True)
    fixed=json.loads((origin/'fixed_inputs.json').read_text());cfg=json.loads((origin/'scan_config.json').read_text())
    data=np.load(root/'outputs/ch6_congestion_1103/ch3/arrival_samples.npz')
    chapter=dict(parameters=fixed['parameters'],forecast=data['forecast']*100,samples=data['samples']*100,
                 offers=pd.read_csv(origin/'queued/source_1_target_1/offer.csv'))
    assert hashlib.sha256(chapter['samples'].tobytes()).hexdigest()==fixed['samples_sha256'],'Sample scaling/hash mismatch'
    ns=namespace(fixed['clearing_config'],root)
    node=float(ns['LOAD'][ns['BUS']['V10']-1]-chapter['parameters']['beta'][0])
    (out/'config.json').write_text(json.dumps(dict(experiment=config,original=cfg,input_hash=fixed['input_hash'],
        samples_sha256=fixed['samples_sha256'],parameters=chapter['parameters'],relaxed_capacity_is_resource_potential=True,relaxed_profit_uses_counterfactual_market=True),indent=2,ensure_ascii=False))
    rows=[];checks=[]
    for group in ['original','relaxed']:
        band=cfg['bandwidth_gb_h'] if group=='original' else config['relaxed_bandwidth_gb_h']
        go=sum(w for w,_ in cfg['paired_go_curve']) if group=='original' else config['relaxed_cap_mw']
        bid=cfg['bid_cap_mw'] if group=='original' else config['relaxed_cap_mw']
        nc=node if group=='original' else config['relaxed_cap_mw']
        for s in config['source_scales']:
            for t in config['target_scales']:
                row=capacity_case(chapter,cfg,s,t,band,go,bid,nc)
                rows.append(dict(group=group,source_scale=s,target_scale=t,**row))
            print(f'capacity {group} source={s:g}',flush=True)
    grid=pd.DataFrame(rows);grid.to_csv(out/'capacity_grid.csv',index=False)
    old=pd.read_csv(origin/'metrics.csv').query("mode == 'queued'")
    matched=grid.query("group == 'original'").merge(old,on=['source_scale','target_scale'])
    checks.append(dict(check='Original capacities reproduce stored cases',passed=bool(np.allclose(matched.capacity_mw,matched.available_capacity_mw,atol=1e-5)),error=float(abs(matched.capacity_mw-matched.available_capacity_mw).max())))
    paired=grid.pivot(index=['source_scale','target_scale'],columns='group',values='capacity_mw')
    checks.append(dict(check='Relaxed capacity >= original',passed=bool((paired.relaxed>=paired.original-1e-5).all())))
    checks.append(dict(check='Capacity <= common source and all limits',passed=bool((grid[[f'{k}_slack_mw' for k in 'SBGOND']]>=-2e-5).all().all())))
    checks.append(dict(check='Physical LP constraints',passed=bool((grid.physical_violation<=1e-5).all())))
    points={(config['fixed_source'],t) for t in config['target_scales']}
    points.update((s,t) for s in config['representative_sources'] for t in config['representative_targets'])
    economics=[]
    for s,t in sorted(points):
        case=compute_arrival_case(ns,chapter,cfg,'queued',s,t)
        directory=out/f'cases/source_{s:g}_target_{t:g}';directory.mkdir(parents=True,exist_ok=True)
        try:
            row=case['metrics'].copy()
            if row['feasible']:
                for key in ['offer','settlement','dispatch','prices','segments','network','checks','sample_limits']:
                    case[key].to_csv(directory/f'{key}.csv',index=False)
                for key in ['costs','admissions','risk']:
                    case['curve'][key].to_csv(directory/f'{key}.csv',index=False)
                for size,run_case in case['curve']['runs'].items():
                    for key in ['summary','layers','audit']:
                        run_case[key].to_csv(directory/f'migration_{size:g}_{key}.csv.gz',index=False,compression='gzip')
                end=case['curve']['costs'].iloc[-1]
                for key in ['admission_ratio','additional_rejected','opportunity_cost','risk_cost','migration_cost']:
                    row['full_activation_'+key]=float(end[key])
                checks.extend(case['checks'].assign(source_scale=s,target_scale=t).to_dict('records'))
                ref=old[np.isclose(old.source_scale,s)&np.isclose(old.target_scale,t)]
                if len(ref):
                    for key in ['available_capacity_mw','awarded_mw','dco_profit_yuan']:
                        checks.append(dict(check='Reproduce '+key,source_scale=s,target_scale=t,passed=abs(row[key]-ref.iloc[0][key])<1e-4))
            economics.append(row)
            print(f'market source={s:g} target={t:g}: profit={row["dco_profit_yuan"]:.2f}',flush=True)
        finally:
            if 'model' in case:case['model'].dispose()
    econ=pd.DataFrame(economics).merge(grid.query("group=='original'")[['source_scale','target_scale','bottlenecks']],on=['source_scale','target_scale'])
    econ.to_csv(out/'economic_scan.csv',index=False)
    reps=econ[econ.source_scale.isin(config['representative_sources'])&econ.target_scale.isin(config['representative_targets'])]
    columns=['source_scale','target_scale','available_capacity_mw','awarded_mw','bottlenecks','pre_service_target_admission','baseline_admission_ratio','full_activation_admission_ratio','full_activation_additional_rejected','full_activation_opportunity_cost','full_activation_risk_cost','dco_profit_yuan']
    reps[columns].to_csv(out/'representative_cases.csv',index=False)
    pd.DataFrame(checks).to_csv(out/'checks.csv',index=False)
    assert all(r['passed'] for r in checks),'See checks.csv for failed validation'
    return dict(grid=grid,economics=econ,profit=profit_grid(root,config),relaxed_profit=relaxed_profit_grid(root,config),representatives=reps[columns],checks=pd.DataFrame(checks),output_dir=out,config=config)


def plot(result):
    import matplotlib.pyplot as plt
    from matplotlib.colors import ListedColormap
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.labelsize':9,'axes.titlesize':10,'axes.linewidth':.7})
    grid=result['grid'];cfg=result['config'];out=result['output_dir'];paths=[]
    xs=cfg['source_scales'];ys=cfg['target_scales']
    def axes_labels(ax):
        ax.set_xticks(range(len(xs)),[f'{v:g}' for v in xs],rotation=45)
        ax.set_yticks(range(len(ys)),[f'{v:g}' for v in ys]);ax.set_xlabel('Source arrival multiplier');ax.set_ylabel('Target arrival multiplier')
    fig,axs=plt.subplots(1,2,figsize=(10,6),layout='constrained')
    for ax,g,title in zip(axs,['original','relaxed'],['(a) Original: offerable capacity','(b) Relaxed: resource potential']):
        a=grid.query('group == @g').pivot(index='target_scale',columns='source_scale',values='capacity_mw').reindex(index=ys,columns=xs)
        cm=plt.get_cmap('viridis').copy();cm.set_bad('#dddddd')
        im=ax.imshow(a,origin='lower',aspect='auto',vmin=0,vmax=grid.capacity_mw.max(),cmap=cm)
        axes_labels(ax);ax.set_title(title)
    fig.colorbar(im,ax=axs,label='Capacity (MW)',shrink=.8)
    path=out/f'figure_{cfg["first_figure"]}_capacity.png';fig.savefig(path,dpi=200);plt.close(fig);paths.append(path)
    profit=result['profit'];relaxed=result['relaxed_profit']
    all_values=pd.concat([profit.dco_profit_yuan,relaxed.dco_profit_yuan]).dropna()
    vmin,vmax=all_values.min(),all_values.max()
    fig,axs=plt.subplots(1,2,figsize=(10,6),layout='constrained')
    for ax,frame,title in zip(axs,[profit,relaxed],['(a) Original limits','(b) Relaxed limits']):
        a=frame.pivot(index='target_scale',columns='source_scale',values='dco_profit_yuan').reindex(index=ys,columns=xs)
        cm=plt.get_cmap('viridis').copy();cm.set_bad('#dddddd')
        im=ax.imshow(a,origin='lower',aspect='auto',cmap=cm,vmin=vmin,vmax=vmax)
        axes_labels(ax);ax.set_title(title)
    fig.colorbar(im,ax=axs,label='DCO net profit (CNY)',shrink=.8)
    path=out/f'figure_{cfg["first_figure"]+1}_profit.png';fig.savefig(path,dpi=200);plt.close(fig);paths.append(path)
    labels=sorted(grid.bottlenecks.unique());palette=plt.get_cmap('tab10')(np.linspace(0,1,max(len(labels),2)))
    fig,axs=plt.subplots(1,2,figsize=(10,6.5),layout='constrained')
    for ax,g,title in zip(axs,['original','relaxed'],['(a) Original limits','(b) Relaxed limits']):
        a=grid.query('group == @g').pivot(index='target_scale',columns='source_scale',values='bottlenecks').reindex(index=ys,columns=xs)
        ax.imshow(a.map(lambda v:labels.index(v)),origin='lower',aspect='auto',cmap=ListedColormap(palette),vmin=-.5,vmax=len(labels)-.5)
        for i in range(len(ys)):
            for j in range(len(xs)):ax.text(j,i,a.iloc[i,j].replace('B+G+O+N','B+G\nO+N'),ha='center',va='center',fontsize=6)
        axes_labels(ax);ax.set_title(title)
    fig.supxlabel('S: source tasks   B: bandwidth   G: paired unit   O: offer cap   N: node cap\nD: forecast deadline (only when below the source boundary)',fontsize=8)
    path=out/f'figure_{cfg["first_figure"]+2}_bottlenecks.png';fig.savefig(path,dpi=200);plt.close(fig);paths.append(path)
    e=result['economics'][np.isclose(result['economics'].source_scale,cfg["fixed_source"])].sort_values('target_scale')
    fig,axs=plt.subplots(1,3,figsize=(10,3.05),sharex=True,layout='constrained')
    axs[0].plot(e.target_scale,e.available_capacity_mw,'-o',label='Offerable',color='#173A63',ms=3,lw=1.4)
    axs[0].plot(e.target_scale,e.awarded_mw,'--x',label='Awarded',color='#F5A623',ms=4,lw=1.4)
    axs[0].set_ylabel('Capacity (MW)');axs[0].set_ylim(0,max(e.available_capacity_mw)*1.4);axs[0].legend(loc='lower right',frameon=True,fontsize=7)
    axs[1].plot(e.target_scale,e.dco_profit_yuan,'-o',color='#285943',ms=3,lw=1.4);axs[1].set_ylabel('DCO net profit (CNY)')
    axs[2].plot(e.target_scale,e.full_activation_additional_rejected,'-o',color='#e32222',ms=3,lw=1.4);axs[2].set_ylabel('Additional rejected\nlocal tasks')
    for ax,title in zip(axs,['(a) Capacity','(b) Net profit','(c) Rejected local tasks']):
        ax.set_title(title,loc='left');ax.grid(alpha=.2);ax.set_xlabel('Target arrival multiplier');ax.tick_params(labelsize=8)
        ax.set_xticks([.25,.75,1.,1.5,2.])
    path=out/f'figure_{cfg["first_figure"]+3}_target_load.png';fig.savefig(path,dpi=200);plt.close(fig);paths.append(path)
    (out/'figure_manifest.json').write_text(json.dumps([dict(number=cfg['first_figure']+i,path=str(p)) for i,p in enumerate(paths)],indent=2))
    return paths


def load(root, config=None):
    """Load this experiment's persisted tables for inexpensive notebook redraws."""
    config=copy.deepcopy(config or DEFAULT_CONFIG);out=Path(root)/config['output_dir']
    saved=json.loads((out/'config.json').read_text())
    if saved['experiment']!=config:raise ValueError('Configuration changed; set RECOMPUTE_ARRIVAL_DIAGNOSTICS=True')
    return dict(grid=pd.read_csv(out/'capacity_grid.csv'),economics=pd.read_csv(out/'economic_scan.csv'),profit=pd.read_csv(out/'profit_grid.csv'),relaxed_profit=pd.read_csv(out/'profit_grid_relaxed.csv'),
        representatives=pd.read_csv(out/'representative_cases.csv'),checks=pd.read_csv(out/'checks.csv'),output_dir=out,config=config)


def describe(result):
    grid=result['grid'];e=result['economics'];source=result['config']['fixed_source']
    subset=e[np.isclose(e.source_scale,source)].set_index('target_scale')
    a,b=subset.loc[.75],subset.loc[1.]
    text=(f'本次共计算 {len(grid)} 个容量工况和 {len(e)} 个原电网出清工况。原约束下，源侧倍率从 0.25 增至 0.45 时，可申报容量由 '
          f'{grid.query("group == \'original\' and source_scale == .25").capacity_mw.min():.2f} MW 增至 50 MW，随后带宽、配套、报量及节点上限共同约束。'
          f'放宽后，最大资源侧潜力为 {grid.query("group == \'relaxed\'").capacity_mw.max():.2f} MW；本扫描范围仍未出现目标预测截止限制先于源侧限制生效的工况。\n\n'
          f'固定源侧倍率 {source:g}，目标倍率由 0.75 增至 1 时，申报容量均为 {a.available_capacity_mw:.2f} MW，'
          f'净利润由 {a.dco_profit_yuan:.2f} 元变为 {b.dco_profit_yuan:.2f} 元；全容量调用的新增本地拒绝任务由 '
          f'{a.full_activation_additional_rejected:.2f} 增至 {b.full_activation_additional_rejected:.2f}，机会成本由 '
          f'{a.full_activation_opportunity_cost:.2f} 增至 {b.full_activation_opportunity_cost:.2f} 元。'
          '因此容量保持不等于任务代价不变；利润还受按成本贡献分配收入的机制影响，不能只用利润判断接收代价。\n\n'
          'S 为名义与共同样本源侧可交付上限的较小值；B/G/O/N 分别为带宽、配套、申报与节点上限。'
          'D 仅在截止可行边界严格小于源侧边界时标注；到达源侧边界仍可行时仅记录为截止边界未观测到，不宣称无截止约束。'
          '图22的放宽组仅作资源侧潜力诊断；图23的放宽组提高节点10基准负荷并延伸配套报价后单独重新出清，因此收益变化同时受到系统负荷和报价假设的影响。'
          '接收比例由既有预测模型内生优化，处理能力、截止、样本及成本系数保持固定。新增拒绝以同倍率无迁移工况为基线。'
          '表中 full_activation 字段对应全申报容量调用，利润对应实际中标；任务数为仿真等效任务。')
    (result['output_dir']/'analysis.md').write_text(text,encoding='utf-8')
    return text


def profit_grid(root, config=None):
    """Full original-constraint S2 profit grid, reusing verified existing market cases."""
    root=Path(root);config=copy.deepcopy(config or DEFAULT_CONFIG)
    origin=root/'outputs/ch6_congestion_1103/arrival';out=root/config['output_dir']
    fixed=json.loads((origin/'fixed_inputs.json').read_text());cfg=json.loads((origin/'scan_config.json').read_text())
    data=np.load(root/'outputs/ch6_congestion_1103/ch3/arrival_samples.npz')
    chapter=dict(parameters=fixed['parameters'],forecast=data['forecast']*100,samples=data['samples']*100,
                 offers=pd.read_csv(origin/'queued/source_1_target_1/offer.csv'))
    assert hashlib.sha256(chapter['samples'].tobytes()).hexdigest()==fixed['samples_sha256']
    ns=namespace(fixed['clearing_config'],root)
    existing=pd.read_csv(out/'economic_scan.csv');old=pd.read_csv(origin/'metrics.csv').query("mode == 'queued'")
    path=out/'profit_grid.csv'
    cached=pd.read_csv(path) if path.exists() else pd.DataFrame()
    records=[]
    for s in config['source_scales']:
        for t in config['target_scales']:
            found=None
            for frame,label in [(existing,'diagnostic market scan'),(old,'original market scan'),(cached,'new market scan')]:
                if frame.empty:continue
                match=frame[np.isclose(frame.source_scale,s)&np.isclose(frame.target_scale,t)]
                if len(match):
                    r=match.iloc[0];found=dict(source_scale=s,target_scale=t,feasible=bool(r.feasible),status=r.status,
                        available_capacity_mw=r.available_capacity_mw,awarded_mw=r.awarded_mw,
                        dco_profit_yuan=r.dco_profit_yuan,source=label);break
            if found is None:
                case=compute_arrival_case(ns,chapter,cfg,'queued',s,t)
                try:
                    r=case['metrics'];found={k:r[k] for k in ['source_scale','target_scale','feasible','status','available_capacity_mw','awarded_mw','dco_profit_yuan']}
                    found['source']='new market scan'
                    if r['feasible'] and not case['checks'].passed.all():raise AssertionError(f'Failed checks: {s}, {t}')
                finally:
                    if 'model' in case:case['model'].dispose()
            records.append(found)
        pd.DataFrame(records).to_csv(path,index=False)
        print(f'profit grid source={s:g}: {len(records)}/{len(config["source_scales"])*len(config["target_scales"])}',flush=True)
    profit=pd.DataFrame(records)
    grid=pd.read_csv(out/'capacity_grid.csv').query("group == 'original'")
    audit=profit.merge(grid,on=['source_scale','target_scale'])
    assert len(audit)==len(config['source_scales'])*len(config['target_scales'])
    assert np.allclose(audit.loc[audit.feasible,'available_capacity_mw'],audit.loc[audit.feasible,'capacity_mw'],atol=1e-5)
    return profit


def relaxed_profit_grid(root, config=None):
    """Counterfactual market clearing with user-approved node load and GO price assumptions."""
    root=Path(root); config=copy.deepcopy(config or DEFAULT_CONFIG)
    origin=root/'outputs/ch6_congestion_1103/arrival'; out=root/config['output_dir'];out.mkdir(parents=True,exist_ok=True)
    fixed=json.loads((origin/'fixed_inputs.json').read_text());cfg=json.loads((origin/'scan_config.json').read_text())
    data=np.load(root/'outputs/ch6_congestion_1103/ch3/arrival_samples.npz')
    chapter=dict(parameters=fixed['parameters'],forecast=data['forecast']*100,samples=data['samples']*100,
                 offers=pd.read_csv(origin/'queued/source_1_target_1/offer.csv'))
    assert hashlib.sha256(chapter['samples'].tobytes()).hexdigest()==fixed['samples_sha256']
    market=copy.deepcopy(fixed['clearing_config'])
    market['node_load_mw']['10']=config['relaxed_node_load_mw']
    market['virtual_baseline_mw']=config['relaxed_node_load_mw']
    ns=namespace(market,root)
    extra=config['relaxed_cap_mw']-sum(w for w,_ in cfg['paired_go_curve'])
    assert extra>=0 and extra%10==0
    cfg.update(bandwidth_gb_h=config['relaxed_bandwidth_gb_h'],bid_cap_mw=config['relaxed_cap_mw'],
        paired_go_curve=cfg['paired_go_curve']+[[10.,config['relaxed_go_tail_price']]]*int(extra/10))
    meta=dict(task_config=cfg,clearing_config=market,samples_sha256=fixed['samples_sha256'],
              note='Hypothetical changed grid load; GO price beyond 50 MW is an assumption; existing ramp/network constraints apply.')
    meta_path=out/'relaxed_profit_config.json';path=out/'profit_grid_relaxed.csv'
    if path.exists() and meta_path.exists() and json.loads(meta_path.read_text())==meta:
        old=pd.read_csv(path);cached={(round(r.source_scale,8),round(r.target_scale,8)):r._asdict() for r in old.itertuples(index=False)}
    else:cached={}
    meta_path.write_text(json.dumps(meta,ensure_ascii=False,indent=2))
    records=[]; total=len(config['source_scales'])*len(config['target_scales'])
    for s in config['source_scales']:
        for t in config['target_scales']:
            key=(round(s,8),round(t,8))
            if key in cached: records.append(cached[key]);continue
            case=None
            try:
                case=compute_arrival_case(ns,chapter,cfg,'queued',s,t)
                row=case['metrics'].copy()
                if row['feasible']:
                    if not case['checks'].passed.all():raise AssertionError(case['checks'].query('not passed').to_string())
                    row['checks_passed']=len(case['checks'])
                    directory=out/f'relaxed_profit_cases/source_{s:g}_target_{t:g}'
                    directory.mkdir(parents=True,exist_ok=True)
                    for name in ['offer','settlement','dispatch','network','segments','prices','checks']:
                        case[name].to_csv(directory/f'{name}.csv',index=False)
                    case['curve']['costs'].to_csv(directory/'costs.csv',index=False)
                records.append(row)
            except RuntimeError as exc:
                records.append(dict(source_scale=s,target_scale=t,feasible=False,status='market_or_admission_failure',reason=str(exc),dco_profit_yuan=np.nan,available_capacity_mw=np.nan,awarded_mw=np.nan))
            finally:
                if case is not None and 'model' in case:case['model'].dispose()
            pd.DataFrame(records).to_csv(path,index=False)
        print(f'relaxed profit source={s:g}: {len(records)}/{total}',flush=True)
    result=pd.DataFrame(records)
    assert len(result)==total
    grid=pd.read_csv(out/'capacity_grid.csv').query("group == 'relaxed'")
    audit=result.merge(grid,on=['source_scale','target_scale'])
    assert np.allclose(audit.loc[audit.feasible,'available_capacity_mw'],audit.loc[audit.feasible,'capacity_mw'],atol=1e-5)
    return result


def plot_combined_preview(result):
    """Compare capacity and realized profit using the existing grids; no re-simulation."""
    import matplotlib.pyplot as plt
    import matplotlib.colors as colors
    cfg=result['config']; xs=cfg['source_scales'];ys=cfg['target_scales']; grid=result['grid']
    frames=[grid.query("group == 'original'"),grid.query("group == 'relaxed'"),result['profit'],result['relaxed_profit']]
    fields=['capacity_mw','capacity_mw','dco_profit_yuan','dco_profit_yuan']
    titles=['(a) Capacity · original','(b) Capacity · relaxed','(c) Profit · original','(d) Profit · relaxed']
    cm=plt.get_cmap('viridis').copy();cm.set_bad('#dddddd')
    all_capacity=np.concatenate([f.capacity_mw.to_numpy(float) for f in frames[:2]])
    all_profit=np.concatenate([f.dco_profit_yuan.to_numpy(float) for f in frames[2:]])
    norms=[colors.Normalize(0,np.nanmax(all_capacity)),colors.Normalize(np.nanmin(all_profit),np.nanmax(all_profit))]
    fig,axs=plt.subplots(2,2,figsize=(7.1,6.5),layout='constrained',sharex=True,sharey=True)
    xticks=[i for i,v in enumerate(xs) if v in (.25,.5,1.,1.5,2.)]
    yticks=[i for i,v in enumerate(ys) if v in (.25,.75,1.,1.5,2.)]
    for idx,(ax,frame,field,title) in enumerate(zip(axs.flat,frames,fields,titles)):
        a=frame.pivot(index='target_scale',columns='source_scale',values=field).reindex(index=ys,columns=xs)
        im=ax.imshow(a,origin='lower',aspect='auto',cmap=cm,norm=norms[idx//2])
        ax.set_title(title,fontsize=9,loc='left')
        ax.set_xticks(xticks,[f'{xs[i]:g}' for i in xticks]);ax.set_yticks(yticks,[f'{ys[i]:g}' for i in yticks])
        ax.tick_params(labelsize=8,length=3)
        # Highlight the same sampled source multiplier across all four panels.
        x=xs.index(1.);ax.axvline(x,color='white',ls=(0,(3,2)),lw=1.1)
        if idx%2==0: ax.set_ylabel('Target arrival multiplier',fontsize=8)
        if idx//2==1: ax.set_xlabel('Source arrival multiplier',fontsize=8)
        if idx in (1,3):
            cb=fig.colorbar(im,ax=axs[idx//2,:],shrink=.86,pad=.025)
            cb.set_label('Capacity (MW)' if idx==1 else 'DCO net profit (CNY)',fontsize=8)
            cb.ax.tick_params(labelsize=8)
    path=result['output_dir']/'preview_combined_capacity_profit.png'
    fig.savefig(path,dpi=200);plt.close(fig)
    return path
