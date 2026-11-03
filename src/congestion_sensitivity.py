"""1103敏感性：共用新版区域共享备用/阻塞模型，保留任务链原始结果。"""
from copy import deepcopy
from pathlib import Path
import json
import hashlib
import numpy as np
import pandas as pd
from . import congestion_clearing as market
from .ch4_congestion_integration import settle_virtual


def clear_case(ns, p, offer):
    """动态档位仅改变V10，普通机组、区域分配和九场景约束均复用主模型。"""
    c=deepcopy(ns['CLEARING_CONFIG'])
    c['reserve_prices']['V10']=offer.lambda_joint.tolist()
    c['virtual_segment_widths_mw']=offer.increment_mw.tolist()
    c['paired_support_ratio']=p['alpha'][1]/p['alpha'][0]
    data=market.prepare(c);r=market.solve(data,'S2')
    if r['status']!=2:raise RuntimeError(f'新版S2不可行，status={r["status"]}，容量={offer.increment_mw.sum()}')
    settlement,services=settle_virtual(data,r,offer)
    # 空报价仍保留字段，以便零容量情况下验算/存档。
    if settlement.empty:
        settlement=pd.DataFrame(columns=['segment','awarded_mw','phi_dco','dco_revenue','go_revenue','consortium_revenue','dco_bid_cost','effective_clearing_price'])
    settlement['clearing_price']=settlement.effective_clearing_price
    flow,network,_=market.scenarios(r)
    flow=pd.DataFrame(flow);network=pd.DataFrame(network)
    dispatch=pd.DataFrame([dict(resource=g,area=data['area'][g],energy_mw=r['p'].get(g,0.),
        up_mw=r['r'].get((g,'up'),0.),down_mw=r['r'].get((g,'down'),0.),
        deficit_share=sum(r['chi'].get((g,a,'-'),0.) for a in (1,2)),
        surplus_share=sum(r['chi'].get((g,a,'+'),0.) for a in (1,2))) for g in data['bus']])
    rows=[]
    for (g,d,k),amount in r['q'].items():
        width=c['virtual_segment_widths_mw'][k] if g=='V10' else c['reserve_segment_mw']
        if g=='V10':
            available=width if d=='up' else 0.
        else:
            room=min(c['ramp_mw'],c['thermal_max_mw']-r['p'][g] if d=='up' else r['p'][g])
            available=max(0.,min(width,room-k*c['reserve_segment_mw']))
        rows.append(dict(resource=g,area=data['area'][g],direction=d,segment=k+1,offered_mw=width,
            available_mw=available,awarded_mw=amount,price=c['reserve_prices'][g][k]))
    segments=pd.DataFrame(rows)
    prices=pd.DataFrame([dict(area=a,direction=d,demand_mw=data['requirements'][a,d],
        clearing_price=value,cleared_mw=sum(r['allocation'][g,a,d] for g in c['reserve_resource_sets']['S2']['ordinary_thermal']+['V10']))
        for (a,d),value in r['reserve_price'].items()])
    costs={d:sum(row['awarded_mw']*row['price']*p['dt'] for row in rows if row['direction']==d) for d in ('up','down')}
    # 独立九个端点的响应/平衡/线路验算，不用鲁棒辅助变量倒算。
    assert flow[['balance_residual_mw','area_balance_residual_mw','angle_residual_mw',
                 'capacity_violation_mw','generator_violation_mw']].abs().to_numpy().max()<1e-5
    return dict(model=r['model'],settlement=settlement,services=services,network=network,dispatch=dispatch,segments=segments,
        prices=prices,energy_cost_yuan=r['energy_cost'],up_reserve_cost_yuan=costs['up'],
        down_reserve_cost_yuan=costs['down'],system_cost_yuan=r['objective'])


def namespace(config,root):
    data=market.prepare(config)
    return dict(ROOT=Path(root),CLEARING_CONFIG=config,LOAD=data['load'],BUS=data['bus'],AREA=data['area'],
        DEMAND={a:data['requirements'][a,'up'] for a in (1,2)},THERMAL=config['thermal'],
        INPUT_HASH=hashlib.sha256(json.dumps(config,sort_keys=True).encode()).hexdigest(),
        reserve_sets=lambda switch: config['reserve_resource_sets']['S2' if switch else 'S1'],
        COLORS={'G1':'#173A63','G2':'#57335C','G3':'#66501F','G8':'#285943','G6':'#F5A623','G9':'#F2776A','V10':'#00A6A6'},
        LABELS={g:g for g in data['bus']})


def run_bandwidth(ns,chapter3,config):
    from .arrival_sensitivity import compute_arrival_case
    out=Path(ns['ROOT'])/config['output_dir'];out.mkdir(parents=True,exist_ok=True)
    rows=[];checks=[];offers=[]
    for cap in config['bid_caps_mw']:
        for band in config['bandwidth_gb_h']:
            remaining=cap;curve=[]
            for width,price in config['paired_go_curve']:
                take=min(remaining,width)
                if take>0:curve.append([take,price])
                remaining-=take
            if remaining>1e-8:raise ValueError('配套曲线未覆盖报量上限')
            cfg={**config,'bandwidth_gb_h':band,'bid_cap_mw':cap,'paired_go_curve':curve,
                'pre_admit_target':False,'capacity_search_iterations':40,'capacity_search_tolerance_mw':1e-5}
            case=compute_arrival_case(ns,chapter3,cfg,config['mode'],1.,1.)
            if not case['metrics']['feasible']:raise RuntimeError(case['metrics'])
            directory=out/f'cap_{cap:g}'/f'bandwidth_{band:g}';directory.mkdir(parents=True,exist_ok=True)
            try:
                for name in ('offer','settlement','services','dispatch','network','segments','prices','checks'):
                    case[name].to_csv(directory/f'{name}.csv',index=False)
                for name in ('costs','admissions','risk'):case['curve'][name].to_csv(directory/f'{name}.csv',index=False)
                (directory/'parameters.json').write_text(json.dumps(case['parameters'],ensure_ascii=False,indent=2))
                case['physical']['layers'].to_csv(directory/'capacity_layers.csv',index=False)
                case['model'].write(str(directory/'S2_full.lp'))
                row=case['metrics'];row['fixed_go_capacity_mw']=sum(w for w,_ in curve)
                rows.append(row);offers.append(case['offer'].assign(bandwidth_gb_h=band,bid_cap_mw=cap))
                checks.append(case['checks'].assign(bandwidth_gb_h=band,bid_cap_mw=cap))
                print(f'上限{cap:g}MW，带宽{band:g}：容量{row["available_capacity_mw"]:.3f}，成本{row["system_cost_yuan"]:.2f}，利润{row["dco_profit_yuan"]:.2f}',flush=True)
            finally:case['model'].dispose()
    metrics=pd.DataFrame(rows);checks=pd.concat(checks,ignore_index=True);offers=pd.concat(offers,ignore_index=True)
    targets=[]
    for cap,g in metrics.groupby('bid_cap_mw'):
        for key,sign in [('available_capacity_mw',1),('system_cost_yuan',-1),('dco_profit_yuan',1)]:
            targets.append(dict(bid_cap_mw=cap,target=key,passed=bool((sign*g[key].diff().dropna()>=-config['tolerance']).all())))
    targets=pd.DataFrame(targets)
    for name,table in [('metrics',metrics),('acceptance',checks),('offers',offers),('experiment_targets',targets)]:table.to_csv(out/f'{name}.csv',index=False)
    (out/'scan_config.json').write_text(json.dumps(config,indent=2))
    (out/'fixed_inputs.json').write_text(json.dumps(dict(clearing_config=ns['CLEARING_CONFIG'],
        parameters=chapter3['parameters'],samples_sha256=hashlib.sha256(chapter3['samples'].tobytes()).hexdigest()),
        ensure_ascii=False,indent=2))
    (out/'run_manifest.json').write_text(json.dumps(dict(cells=len(metrics),
        calculation_checks=len(checks),all_calculation_passed=bool(checks.passed.all()),
        code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()),indent=2))
    if not checks.passed.all():raise AssertionError(checks.query('not passed').to_string())
    return dict(output_dir=out,metrics=metrics,checks=checks,offers=offers,targets=targets,config=config)


def show_figures(figures):
    from IPython.display import display, Image, Markdown
    for item in figures:
        display(Image(filename=item['files'][0]))
        caption=item['caption']
        assert len(caption)<=30,caption
        display(Markdown(caption))


def plot_bandwidth_comparison(result,ns,number):
    import matplotlib.pyplot as plt
    out=result['output_dir'];fig,axes=plt.subplots(2,1,figsize=(15,9),layout='constrained')
    for ax,band in zip(axes,(3000,4000)):
        directory=out/'cap_40'/f'bandwidth_{band}'
        segments=pd.read_csv(directory/'segments.csv').query("direction=='up'").sort_values(['price','resource','segment'])
        prices=pd.read_csv(directory/'prices.csv').query("direction=='up'")
        x=0.;seen=set()
        for r in segments.itertuples():
            color=ns['COLORS'][r.resource]
            ax.plot([x,x+r.offered_mw],[r.price]*2,color=color,lw=2,label=r.resource if r.resource not in seen else None)
            if r.awarded_mw>1e-8:ax.plot([x,x+r.awarded_mw],[r.price]*2,color=color,lw=8,alpha=.4)
            x+=r.offered_mw;seen.add(r.resource)
        ax.axvline(prices.demand_mw.sum(),ls='--',color='red',label='全系统正备用需求')
        for r in prices.itertuples():ax.axhline(r.clearing_price,ls=':',label=f'区域{r.area}价格 {r.clearing_price:.2f}')
        ax.set(title=f'带宽{band} GB/h，报量上限40 MW',xlabel='全系统累计申报容量 / MW',ylabel='元/(MW·h)');ax.legend(ncol=4);ax.grid(alpha=.2)
    paths=[];fig.text(.5,-.02,f'图 {number}',ha='center')
    for ext in ('png','pdf'):
        path=out/f'bandwidth_clearing_comparison.{ext}';fig.savefig(path,dpi=180,bbox_inches='tight');paths.append(str(path))
    plt.close(fig)
    return [dict(figure=number,name='bandwidth_clearing_comparison',caption='区域共享备用下的实际中标与价格。',files=paths)]


def write_diagnostics(band,arrival,out):
    """详细归因独立存档，图后文字保持一句；所有数字读取当前结果。"""
    out=Path(out);b=band['metrics'];a=arrival['metrics'];tol=1e-5
    lines=['# 1103 同步与验算','',
        '主消融使用1102成本优选参数；敏感性复用同一新版阻塞LP。V10支持非等宽动态档，普通机组仍为三档。备用可分配到两个服务区域，逐档收益以服务区域收入合计后分成计算。', '',
        '公式对应：式(2)(10)基准使用预测风电；式(15)—(25)按误差方向和服务区域连接采购与实际响应；式(26)—(32)四个符号区间鲁棒潮流，九个端点用原始注入复核；式(34)—(38)相邻累计成本差报价；式(46)(97)服务区域收入按逐档中标量分成扣DCO报价成本。', '',
        '## 不可行原因及修复','',
        '旧到达扫描在服务前全收目标任务，仅14时起限流，高到达时已有任务过期，降报量不能撤回承诺。本次增加显式事前接收设置：日初基于名义预测求解全日统一最大接收比例，服务前按此比例接收，服务后沿用原接收优化。无迁移/迁移和随机/名义均使用同一历史接收规则，不删除已接受任务；拒收量另存metrics。该补充改变接收策略，不能将高倍率视为全部到达均已接受。源侧仍沿用原接受/逾期策略。', '',
        '主消融正备用需求合计166MW，而S2普通备用上限仅150MW，零虚拟容量存在结构性缺口。6.2共同工况显式设区域2正备用需求144MW、最大负偏差130MW，区域1需求仍6MW、误差不变。该共同工况在全部扫描点固定，主消融参数未变；不能将新旧工况的成本作单变量对比。', '',
        '6.2.2配套上限从30扩至50 MW，仍只有G2一台配套机组；节点可削减负荷仍为50 MW。用更宽范围观察容量变化，未改变普通备用数量、需求、网络、机组报价或收益分成。', '',
        '## 带宽与上限','',b[['bid_cap_mw','bandwidth_gb_h','available_capacity_mw','offered_segments','awarded_mw','system_cost_yuan','dco_profit_yuan','clearing_price']].to_markdown(index=False,floatfmt='.3f'),'']
    for cap,g in b.groupby('bid_cap_mw'):
        g=g.sort_values('bandwidth_gb_h');stable=[]
        for key in ('available_capacity_mw','system_cost_yuan'):
            vals=g[key].to_numpy();i=next((i for i in range(len(vals)) if np.ptp(vals[i:])<=tol),len(vals)-1)
            stable.append(f'{key}已测平台从{g.iloc[i].bandwidth_gb_h:g}GB/h起，值{vals[i]:.3f}')
        lines.append(f'- 上限{cap:g}MW：'+'；'.join(stable)+'。')
    lines+=['','## 到达扫描','',a.groupby(['mode','status']).size().rename('格点数').reset_index().to_markdown(index=False),'']
    from .arrival_sensitivity import _direction
    for mode,g in a.groupby('mode'):
        lines+=['### '+mode,'']
        for key in ('available_capacity_mw','system_cost_yuan','up_reserve_cost_yuan','dco_profit_yuan'):
            table=g.pivot(index='target_scale',columns='source_scale',values=key).sort_index().sort_index(axis=1)
            lines.append(f'- {key}：增大源倍率{_direction(table,1,tol)}；增大目标倍率{_direction(table,0,tol)}。')
        lines+=['',g[['source_scale','target_scale','pre_service_target_admission','available_capacity_mw','system_cost_yuan','up_reserve_cost_yuan','dco_profit_yuan']].to_markdown(index=False,floatfmt='.3f'),'']
    lines+=['## 收益反转分解','']
    for label,table,groups,axis in [('带宽',b,['bid_cap_mw'],'bandwidth_gb_h'),('到达',a,['mode','target_scale'],'source_scale')]:
        candidates=[]
        for _,g in table.groupby(groups):
            g=g.sort_values(axis)
            for i in range(1,len(g)):
                before,after=g.iloc[i-1],g.iloc[i]
                if after.dco_profit_yuan<before.dco_profit_yuan-tol:candidates.append((after.dco_profit_yuan-before.dco_profit_yuan,before,after))
        if not candidates:continue
        delta,v,w=min(candidates,key=lambda item:item[0])
        def directory(row):
            return (band['output_dir']/f'cap_{row.bid_cap_mw:g}'/f'bandwidth_{row.bandwidth_gb_h:g}' if label=='带宽' else
                    arrival['output_dir']/row['mode']/f'source_{row.source_scale:g}_target_{row.target_scale:g}')
        s0=pd.read_csv(directory(v)/'settlement.csv');s1=pd.read_csv(directory(w)/'settlement.csv')
        weight0=(s0.phi_dco*s0.awarded_mw).sum();weight1=(s1.phi_dco*s1.awarded_mw).sum()
        price=(w.clearing_price-v.clearing_price)*weight0
        mix=w.clearing_price*(weight1-weight0);cost=-(w.dco_bid_cost_yuan-v.dco_bid_cost_yuan)
        assert abs(price+mix+cost-delta)<tol
        lines += [f'{label}最大相邻利润下降{delta:.3f}元：容量{v.available_capacity_mw:.3f}→{w.available_capacity_mw:.3f}MW，中标{v.awarded_mw:.3f}→{w.awarded_mw:.3f}MW，有效结算价{v.clearing_price:.3f}→{w.clearing_price:.3f}；价格效应{price:+.3f}、中标与分成组合效应{mix:+.3f}、成本效应{cost:+.3f}元。目录：{directory(v)}、{directory(w)}。','']
    lines += ['容量较大并不保证DCO利润较高；服务区域价格、中标和按成本贡献的分成均会变化。源侧长期过载时，尚未逾期且原计划当小时处理的任务可能减少，故不能要求整个倍率范围容量单调。正备用报价成本也受联合能量调度与网络约束影响。', '',
              f'带宽验算{int(band["checks"].passed.sum())}/{len(band["checks"])}；到达验算{int(arrival["checks"].passed.sum())}/{len(arrival["checks"])}。趋势目标与物理正确性分开记录。']
    path=out/'同步与验算.md';path.write_text('\n'.join(lines)+'\n');return path


def concise_arrival_captions(result,figures):
    """直接按原始格点概括两个方向，每图一句且不超过30字。"""
    names={'available_capacity_mw':'容量','system_cost_yuan':'系统成本',
           'up_reserve_cost_yuan':'正备用成本','dco_profit_yuan':'利润'}
    tol=result['config']['tolerance']
    def direction(delta):
        if np.all(abs(delta)<=tol):return '不变'
        if np.all(delta>=-tol):return '非递减'
        if np.all(delta<=tol):return '非递增'
        return '非单调'
    for item in figures:
        for mode in result['config']['modes']:
            for key,label in names.items():
                if item['name']!=mode+'_'+key:continue
                grid=result['metrics'].query('mode==@mode').pivot(index='target_scale',columns='source_scale',values=key).sort_index().sort_index(axis=1).to_numpy()
                item['caption']=f'增迁出、减迁入：{label}分别{direction(np.diff(grid,axis=1))}、{direction(-np.diff(grid,axis=0))}。'
                assert len(item['caption'])<=30
    return figures
