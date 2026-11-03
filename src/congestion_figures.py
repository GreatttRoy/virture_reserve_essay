"""只读取出清结果绘图；报价排序不改变求解输入或结果。"""
import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib import font_manager
from .subplot_labels import label_subplots

AREA_COLORS={1:'#2864A0',2:'#DD7B25'}


def plot_results(data,frames,out,style):
    out=Path(out);fonts={f.name for f in font_manager.fontManager.ttflist}
    plt.rcParams.update({'font.family':next((f for f in style['fonts'] if f in fonts),'sans-serif'),
                         'font.size':style['font_size'],'axes.unicode_minus':False})
    manifest=[]
    def save(fig,name,title):
        if style.get('label_subplots',False):label_subplots(fig)
        number=len(manifest)+1
        fig.suptitle(f'图 {number}  {title}',fontsize=style['title_size'])
        files=[]
        for suffix in style['formats']:
            p=out/f'figure_{number}_{name}.{suffix}';fig.savefig(p,dpi=style['dpi'],bbox_inches='tight');files.append(str(p))
        manifest.append(dict(number=number,title=title,files=files));plt.close(fig)
    if style.get('main_transfer_scenario')=='both_positive_upper':
        from .congestion_scenario_figures import plot_positive_upper_transfer,plot_transfer_all_scenarios
        fig=plot_positive_upper_transfer(data,frames,out,style)
        save(fig,'transfer','联络线潮流与跨区输送')
        if style.get('show_all_deviation_scenarios',False):
            supplement=plot_transfer_all_scenarios(data,frames,out,style)
            if style.get('label_subplots',False):label_subplots(supplement)
            supplement.suptitle('补充图  联络线九偏差场景',fontsize=style['title_size'])
            files=[]
            for suffix in style['formats']:
                p=out/f'supplement_all_scenarios.{suffix}';supplement.savefig(p,dpi=style['dpi'],bbox_inches='tight');files.append(str(p))
            (out/'supplement_figure_manifest.json').write_text(json.dumps([dict(title='九偏差场景',files=files)],ensure_ascii=False,indent=2)+'\n')
            plt.close(supplement)
    elif style.get('show_all_deviation_scenarios',False):
        from .congestion_scenario_figures import plot_transfer_all_scenarios
        fig=plot_transfer_all_scenarios(data,frames,out,style)
        save(fig,'transfer','联络线潮流与跨区输送')
    else:
        # 图1：公共调用场景，不使用各方案各自挑选的不同极值。
        fig,axes=plt.subplots(1,2,figsize=style['transfer_size'],layout='constrained')
        ties=['5-6','7-9','4-9'];x=np.arange(3);w=.18
        compare=frames['transfer_comparison'].set_index('scheme')
        for j,(s,col) in enumerate([('S1',style['dark']),('S2',style['bright'])]):
            sid=int(compare.loc[s,'scenario']);t=frames['scenario_lines'].query('scheme==@s and scenario==@sid').set_index('line').loc[ties]
            axes[0].bar(x+(2*j-1.5)*w,t.base_flow_mw,width=w,color=col,alpha=.45,label=f'{s}基准能量')
            axes[0].bar(x+(2*j-.5)*w,t.flow_mw,width=w,color=col,label=f'{s}偏差调用后')
        for i,label in enumerate(ties):
            lower,upper=data['config']['line_bounds_mw'][label]
            limits=[lower,upper] if style.get('show_lower_flow_limit',True) else [upper]
            limit_label='容量上下限' if style.get('show_lower_flow_limit',True) else '正向容量上限'
            axes[0].hlines(limits,i-.45,i+.45,colors='#CC3311',linestyles='--',label=limit_label if i==0 else None)
        axes[0].set(xticks=x,xticklabels=ties,xlabel='联络线（区域1→区域2）',ylabel='有功潮流 / MW',title='区域1零偏差，区域2最大负偏差')
        axes[0].legend(fontsize=8,ncol=2);axes[0].grid(axis='y',alpha=.2)
        for i,(s,col) in enumerate([('S1',style['dark']),('S2',style['bright'])]):
            row=compare.loc[s];base=row.base_tie_mw;inc=row.reserve_increment_mw
            axes[1].bar(i,base,color=col,width=.55,alpha=.5,label='基准能量' if i==0 else None)
            axes[1].bar(i,inc,bottom=base,color=col,width=.55,hatch='///',label='调用增量' if i==0 else None)
            alloc=frames['allocations'];remote=alloc.query('scheme==@s and source_area==1 and service_area==2 and direction=="up"').reserve_mw.sum()
            axes[1].annotate(f'{base:.2f} + {inc:.2f} = {base+inc:.2f}\n跨区采购正备用 {remote:.2f} MW',
                             (i,base+inc),xytext=(0,8),textcoords='offset points',ha='center',fontsize=9)
        axes[1].set(xticks=[0,1],xticklabels=['方案1','方案2'],ylabel='断面净输送 / MW',title='断面传输功率分解图')
        axes[1].set_ylim(0,compare.actual_tie_mw.max()*1.38);axes[1].legend(fontsize=9);axes[1].grid(axis='y',alpha=.2)
        save(fig,'transfer','联络线潮流与跨区输送')
    # 图2：五个指定节点的真实电能量价格。
    selected_nodes=[5,6,7,9,4]
    node_prices=frames['prices'].query('kind=="energy" and bus in @selected_nodes').copy()
    node_prices.to_csv(out/'figure_2_node_prices.csv',index=False)
    fig,axes=plt.subplots(1,2,figsize=style['benders_size'],layout='constrained',sharey=True)
    for ax,s in zip(axes,['S1','S2']):
        tab=node_prices.query('scheme==@s').set_index('bus').loc[selected_nodes]
        for i,(bus,row) in enumerate(tab.iterrows()):
            ax.scatter(i,row.price,color=AREA_COLORS[int(row.area)],s=75,zorder=3)
            ax.annotate(f'{row.price:.2f}',(i,row.price),xytext=(0,8),textcoords='offset points',ha='center',fontsize=9)
        ax.plot([],[],marker='o',ls='',color=AREA_COLORS[1],label='区域1节点')
        ax.plot([],[],marker='o',ls='',color=AREA_COLORS[2],label='区域2节点')
        ax.set(title=f'{s} 节点电能量价格（全部偏差联合出清）' if style.get('main_transfer_scenario')=='both_positive_upper' else f'{s} 节点电能量价格',xlabel='节点编号',ylabel='出清电价 / 元/(MW·h)',
               xticks=range(len(selected_nodes)),xticklabels=selected_nodes)
        ax.legend(fontsize=9);ax.grid(axis='y',alpha=.2)
    axes[0].set_ylim(min(0.,float(node_prices.price.min())*.9),float(node_prices.price.max())*1.18)
    save(fig,'node_prices','联络线相关节点电能量价格')

    def staircase(ax,blocks,resource_colors=None):
        """完整原始报价；区分资源所在地，不推断逐档服务区域。"""
        boundary=0.;prev=None
        for _,row in blocks.sort_values(['price','resource','segment']).iterrows():
            capacity=float(row.offered_mw);award=float(row.awarded_mw)
            if capacity<1e-8:continue
            end=boundary+capacity
            color=resource_colors[row.resource] if resource_colors is not None else AREA_COLORS[int(row.area)]
            ax.plot([boundary,end],[row.price]*2,color=color,lw=2.2)
            if prev is not None:ax.plot([boundary]*2,[prev,row.price],color='#999999',lw=.65,ls=':')
            if award>1e-8:ax.plot([boundary,boundary+award],[row.price]*2,color=color,lw=7,alpha=.5)
            ax.annotate(f'{row.resource}/{int(row.segment)}',((boundary+end)/2,row.price),
                        xytext=(0,5),textcoords='offset points',ha='center',fontsize=7)
            boundary=end;prev=row.price
        if resource_colors is None:
            ax.plot([],[],color=AREA_COLORS[1],lw=2,label='区域1资源申报')
            ax.plot([],[],color=AREA_COLORS[2],lw=2,label='区域2资源申报')
        else:
            for resource in blocks.loc[blocks.offered_mw>1e-8,'resource'].drop_duplicates():
                area=data['area'][resource]
                label=f'{resource}（区域{area}'+('虚拟备用）' if resource.startswith('V') else '）')
                ax.plot([],[],color=resource_colors[resource],lw=3,label=label)
        ax.plot([],[],color='#555555',lw=7,alpha=.5,label='粗线：实际中标')
        ax.set_xlim(0,max(1,boundary)*1.05);ax.grid(alpha=.2)

    def area_price_line(ax,area,value,label):
        # 使用交错圆点/三角标记，在两个数值相同时仍能看出两条线。
        x=np.linspace(0.,1.,21)
        marker,linestyle,offset=('o','--',1) if area==1 else ('^',':',3)
        ax.plot(x,np.full_like(x,value),transform=ax.get_yaxis_transform(),
                color=AREA_COLORS[area],linestyle=linestyle,linewidth=1.6,
                marker=marker,markevery=(offset,4),markersize=5,
                markeredgecolor='white',markeredgewidth=.6,label=label,
                zorder=4,scalex=False,scaley=False)

    # 图3：负荷总量与扣除固定预测新能源后的火电需求分开标记。
    energy_blocks=frames['segments'].query('kind=="energy"').copy()
    energy_blocks.to_csv(out/'figure_3_energy_segments.csv',index=False)
    area_load={a:float(data['load'][[i-1 for i in nodes]].sum()) for a,nodes in data['areas'].items()}
    system_load=sum(area_load.values());system_thermal=system_load-float(data['wind'].sum())
    demand_rows=[dict(kind='area_gross_load',area=a,demand_mw=v) for a,v in area_load.items()]
    demand_rows += [dict(kind='system_gross_load',area=0,demand_mw=system_load),
                    dict(kind='system_thermal_requirement',area=0,demand_mw=system_thermal)]
    pd.DataFrame(demand_rows).to_csv(out/'figure_3_energy_demands.csv',index=False)
    fig,axes=plt.subplots(2,1,figsize=style['energy_size'],layout='constrained')
    for ax,s in zip(axes,['S1','S2']):
        blocks=energy_blocks.query('scheme==@s');staircase(ax,blocks)
        for a in (1,2):
            ax.axvline(area_load[a],color=AREA_COLORS[a],ls='--',lw=1.5,label=f'区域{a}总负荷 {area_load[a]:.2f} MW')
        ax.axvline(system_load,color='#222222',ls='--',lw=1.7,label=f'全系统总负荷 {system_load:.2f} MW')
        ax.axvline(system_thermal,color='#9A3C80',ls=':',lw=2,label=f'扣风电后火电需求 {system_thermal:.2f} MW')
        prices=frames['prices'].query('scheme==@s and kind=="energy"')
        for a in (1,2):
            vals=prices.query('area==@a').price
            area_price_line(ax,a,vals.mean(),
                            f'区域{a}节点均价 {vals.mean():.2f}（范围 {vals.min():.2f}—{vals.max():.2f}）')
        ax.set(title=f'{s} 全系统电能量申报',xlabel='累计火电申报容量 / MW',ylabel='价格 / 元/(MW·h)',
               ylim=(0,max(float(blocks.price.max()),float(prices.price.max()))*1.28))
        ax.text(.99,.03,'总负荷包含预测风电；火电阶梯对应的是扣除风电后的需求。\n区域需求线各自从零起计，不是累计相加；价格与报价交点不必落在阶梯上。',
                transform=ax.transAxes,ha='right',va='bottom',fontsize=8)
        ax.legend(fontsize=8,ncol=2,loc='upper left')
    save(fig,'energy_steps','全系统电能量报价、中标与需求')

    # 图4：每个方案的正/负备用显示全系统阶梯，服务区域分配独立作图。
    reserve_blocks=frames['segments'].query('kind=="reserve"').copy()
    reserve_blocks.to_csv(out/'figure_4_reserve_segments.csv',index=False)
    frames['allocations'].to_csv(out/'figure_4_service_allocation.csv',index=False)
    fig,axes=plt.subplots(4,2,figsize=style['reserve_size'],layout='constrained',gridspec_kw={'width_ratios':[2.1,1.]})
    demand_rows=[]
    for i,(s,d) in enumerate([('S1','up'),('S1','down'),('S2','up'),('S2','down')]):
        ax,bar=axes[i];blocks=reserve_blocks.query('scheme==@s and direction==@d')
        colors=style['reserve_resource_colors']
        staircase(ax,blocks,resource_colors=colors)
        price_rows=frames['prices'].query('scheme==@s and kind=="reserve" and direction==@d').set_index('area')
        for a in (1,2):
            v=float(price_rows.loc[a,'demand_mw']);price=float(price_rows.loc[a,'price'])
            demand_rows.append(dict(scheme=s,direction=d,area=a,demand_mw=v,price=price))
            ax.axvline(v,color=AREA_COLORS[a],ls='--',lw=1.5,label=f'区域{a}需求 {v:.2f} MW')
            area_price_line(ax,a,price,f'区域{a}边际价 {price:.2f}')
        total=float(price_rows.demand_mw.sum())
        demand_rows.append(dict(scheme=s,direction=d,area=0,demand_mw=total,price=np.nan))
        ax.axvline(total,color='#222222',ls='--',lw=1.7,label=f'全系统需求 {total:.2f} MW')
        direction='正备用' if d=='up' else '负备用'
        ax.set(title=f'{s} · {direction}全系统报价',xlabel='累计备用申报容量 / MW',ylabel='价格 / 元/(MW·h)',
               ylim=(0,max(float(blocks.price.max()),float(price_rows.price.max()))*1.3))
        ax.text(.99,.03,'区域需求线各自从零起计；边际价格不必落在原始报价阶梯上。',
                transform=ax.transAxes,ha='right',va='bottom',fontsize=8)
        ax.legend(fontsize=7,ncol=3,loc='upper left')
        alloc=frames['allocations'].query('scheme==@s and direction==@d')
        resources=blocks.resource.drop_duplicates().tolist();positions=np.arange(len(resources));left=np.zeros(len(resources))
        for a in (1,2):
            vals=alloc.query('service_area==@a').set_index('resource').reserve_mw.reindex(resources,fill_value=0.).to_numpy()
            bar.barh(positions,vals,left=left,color=AREA_COLORS[a],label=f'服务区域{a}');left+=vals
        for pos,total_award in zip(positions,left):
            bar.annotate(f'{total_award:.2f}',(total_award,pos),xytext=(4,0),textcoords='offset points',va='center',fontsize=8)
        bar.set(title=f'{s} · {direction}实际中标的服务区域分配',xlabel='实际分配 / MW',
                yticks=positions,yticklabels=[f'{g}（区{data["area"][g]}）' for g in resources])
        bar.set_xlim(0,max(1.,float(left.max()))*1.25);bar.legend(fontsize=8);bar.grid(axis='x',alpha=.2)
    pd.DataFrame(demand_rows).to_csv(out/'figure_4_reserve_demands_prices.csv',index=False)
    save(fig,'reserve_steps','全系统正负备用报价、需求及服务分配')
    fig,axes=plt.subplots(1,3,figsize=style['cost_size'],layout='constrained')
    for a,ax in zip((1,2),axes[:2]):
        t=frames['regional_costs'].query('area==@a').set_index('scheme').loc[['S1','S2']];bottom=np.zeros(2)
        for field,label,col in [('energy_cost','电能量','#4477AA'),('up_reserve_cost','正备用','#EE7733'),('down_reserve_cost','负备用','#228833')]:
            values=t[field].to_numpy();ax.bar(['S1','S2'],values,bottom=bottom,label=label,color=col,width=.55);bottom+=values
        for x,y in enumerate(bottom):ax.annotate(f'{y:,.2f}',(x,y),xytext=(0,5),textcoords='offset points',ha='center',fontsize=9)
        ax.set(title=f'区域{a}（按资源所在地归集）',ylabel='报价成本 / 元',ylim=(0,max(bottom)*1.18));ax.legend(fontsize=8);ax.grid(axis='y',alpha=.2)
    totals=frames['regional_costs'].groupby('scheme').total_cost.sum().loc[['S1','S2']]
    axes[2].bar(['S1','S2'],totals,color=[style['dark'],style['bright']],width=.55)
    for x,y in enumerate(totals):axes[2].annotate(f'{y:,.2f}',(x,y),xytext=(0,5),textcoords='offset points',ha='center',fontsize=9)
    axes[2].set(title=f'全系统：节省 {totals.iloc[0]-totals.iloc[1]:,.2f} 元',ylabel='报价成本 / 元',ylim=(0,totals.max()*1.18));axes[2].grid(axis='y',alpha=.2)
    save(fig,'cost','区域与全系统联合调度成本')
    fig,axes=plt.subplots(1,2,figsize=style['benders_size'],layout='constrained')
    for ax,s in zip(axes,['S1','S2']):
        h=frames['benders_history'].query('scheme==@s');ax.plot(h.iteration,h.lower_bound,'o-',label='主问题下界')
        ax.plot(h.iteration,h.upper_bound.replace([np.inf,-np.inf],np.nan),'s--',label='可行解上界')
        ax.set(title=s,xlabel='迭代次数',ylabel='费用 / 元');ax.legend();ax.grid(alpha=.2)
    save(fig,'benders','两方案Benders收敛')
    (out/'figure_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    return manifest


def write_report(experiment,notebook):
    """按本次真实表格生成解释，不手填历史结果。"""
    import hashlib
    e=experiment;c=e['data']['config'];f=e['frames'];r=e['results'];out=e['out']
    costs=f['regional_costs'].groupby('scheme').total_cost.sum();saving=costs['S1']-costs['S2']
    transfer=f['transfer_comparison'].set_index('scheme')
    prices=f['prices'].query('kind=="energy"').groupby(['scheme','area']).price.agg(['min','mean','max'])
    selected={k:c[k] for k in ['wind_forecast_mw','wind_error_bounds_mw','reserve_requirement_fraction','section_bounds_mw','virtual_baseline_mw','virtual_fixed_load_mw']}
    text=f'''# 新版出清模型：修改记录与仿真验算

## 本次结果

入口为 `{notebook}`；使用Gurobi单时段DC模型，两方案共用负荷、风电、误差、报价模板和网络限额，参与集合按用户既定方案改变。S2的G2仍参与电能量，退出普通备用；V10加入正备用。

S1联合报价成本 **{costs['S1']:,.2f}元**，S2 **{costs['S2']:,.2f}元**，节省 **{saving:,.2f}元（{saving/costs['S1']*100:.3f}%）**。S2虚拟正备用中标 **{r['S2']['r']['V10','up']:.2f} MW**。

公共展示场景为区域1零偏差、区域2最大负偏差。S1/S2的区域1向区域2实际正备用支援分别为 **{transfer.loc['S1','remote_up_mw']:.3f}/{transfer.loc['S2','remote_up_mw']:.3f} MW**。采购分配与实际响应分别保存，不混加。

{f['congestion_table'].query('is_tie').to_markdown(index=False)}

节点电能量价格如下。区域均价仅用于描述，不作为区域统一结算价。

{prices.to_markdown()}

{f['prices'].query('kind=="reserve"')[['scheme','area','direction','demand_mw','price']].to_markdown(index=False)}

## 参数与来源

IEEE14原始拓扑、阻抗和变压器变比来自项目现有PYPOWER case14；电能量价格沿用原笔记本模板。新能源规模、误差、备用需求比例、节点负荷、机组物理边界及线路限额为设计算例，不声称为实测数据或真实市场结果。原笔记本风电CSV不再直接决定本轮规模；区域1节点3、区域2节点13的预测值由首代码块显式配置。

```json
{json.dumps(selected,ensure_ascii=False,indent=2)}
```

需求分别为 R_a^+=预测出力×正备用需求比例、R_a^-=预测出力×负备用需求比例；与误差上下界分别配置。本次需求略高于相应误差幅度，避免需求恰等于响应覆盖条件时的冗余约束造成对偶价格不唯一。额外采购容量不被解释为已经注入网络或满额可交付。

四台火电各方向最大30 MW；S2仅三台提供普通负备用，合计最多90 MW。虚拟备用最多30 MW且受显式基线及固定负荷限制。这里固定不可削减负荷配置为{c['virtual_fixed_load_mw']:g} MW，沿用本纯出清算例；没有自动引入参考总仿真本的10 MW固定功耗。后续接入任务模型时须传入真实可削减容量。

参数搜索记录见 parameter_candidates.csv、demand_margin_candidates.csv、local_network_candidates.csv。candidate_selected.json是首轮候选，不是主实验默认值；最终显式配置以笔记本首单元及simulation_parameters.json为准。主实验运行不自动重启搜索。

## 公式适配与旧代码变化

本次只替换代码，所有既有Markdown单元逐字保留；旧版公式、旧参数叙述与DR草稿继续保留作历史输入，实际执行以首代码块和本说明为准。DR草稿不进入本次求解。逐条原式及编号对应见formula_audit.csv，共43条。

1. 新版式(2)、(10)在基准状态取W=0，w^w为预测值；调用场景使用预测值加实际误差，避免把不确定实际风电直接放入固定出力基准平衡。
2. 新版式(15)—(20)参照《【1030】总仿真至消融实验.ipynb》增加误差方向索引，再扩展为chi[g,a,sigma]。负偏差调用正备用，正偏差调用负备用；V10的正偏差响应系数固定为零。虚拟响应是降负荷形成的等效注入，其基准发电为零。
3. 通过端点幅度×参与系数≤服务区域分配容量连接区域采购和响应。所有服务区域分配之和等于资源总容量，因此独立区域误差同时发生也不重复使用备用。
4. 潮流为H×(基准净注入+新能源误差+实际响应)，不增加全量r。区域偏差只聚合本区风电节点；线路/资源下标混用在执行映射中统一，不回写原式。
5. 新版式(26)—(32)按四个误差符号区间构造鲁棒约束，辅助变量采用参考本的yplus+yminus=A、yplus≥0、yminus≤0执行形式。各区上下界可不对称；九个不同端点场景独立验算，不使用辅助变量倒推出潮流。
6. 联络线5-6、7-9、4-9各有独立双向限额；断面是有向和，另设独立上下限。没有固定交换计划，也没有求解器参与身份变量。原来的统一线路限额与共同需求比例已替换为逐项配置。
7. 新版式(11)的电能量价格由最终LP全部负荷相关行计算：平衡行Pi + Σ(网络上限行Pi+下限行Pi)×PTDF，再除以时长；网络行包括基准、鲁棒及独立断面。原式中旧的正负备用乘子记号按此汇总解释，lambda不额外施加非负限制。式(21)使用原始备用需求行Pi/Δt。负荷微扰固定误差、备用需求和虚拟基线，备用微扰固定其余物理输入。
   基准线路上下限乘子对应式(10)；鲁棒线路上、下限乘子分别对应式(29)、(32)，即对式(19)的调用后潮流约束作鲁棒转换；独立断面上下限是实验补充约束。各节点的平衡、基准线路、鲁棒线路和断面价格贡献分列于 `energy_price_components.csv`，以及各条实际约束的Pi值见 `network_duals.csv`。Gurobi将最小化问题的上限行Pi记为非正、下限行Pi记为非负，不能直接把两个Pi都当作非负拉格朗日乘子。
8. 新版式(33)—(43)保留Benders；参考1030本从原始行系数与实际变量界重构Farkas证书。调试发现直接采用求解器返回的FarkasProof会漏计还原后的部分有限界贡献，错误排除完整LP最优点；当前实现与验收明确检查每条割在完整LP最优点上的有效性。
9. 首代码块配置计算参数；src/congestion_clearing.py负责计算，src/congestion_figures.py只消费数值绘图。旧文件名检查已移除，主入口检查目标笔记本实际存在。

## 价格与图的解释边界

- 区域内部无线路阻塞，不保证网状网络内各节点同价。S1跨区阻塞引起不同节点PTDF价值差，故展示节点范围；S2是否同价由实际结果决定。
- 本模型的R需求与误差范围独立。多采购1 MW并不自动增加该区域的误差场景；超出响应覆盖量的容量可以重新分配，因此两区采购需求边际价可以相同，即使网络存在阻塞。要研究严格的区域备用可交付边际价格，需要另行建立需求增量对应的压力场景；本轮没有擅自改变这一数学含义。
- 图1的基准+调用增量严格等于同场景调用后断面潮流；采购容量另注。不同方向采购量不相加解释为一股线路潮流。
- 图2展示节点5、6、7、9、4的真实节点电价；图3画全系统火电原始报价阶梯、实际中标和两区与全系统总负荷。全系统总负荷扣除预测风电后，才是火电出力需求；区域需求线各从零起计，不是累计量。区域节点均价只作标识，不是统一结算价。
- 图4的备用阶梯按机组配色：区域1机组采用不同暗色，区域2常规机组采用亮色，V10虚拟备用采用亮青色。原始申报宽度和各档实际中标量保留，右侧按资源分别展示中标总量服务两个区域的分配。模型没有逐档服务区域分配变量，不将总分配比例推成逐档实际分配。区域需求线各自从零起计，全系统需求等于两区需求之和。联合优化的边际价格不保证落在原始报价阶梯上。
- 图5是报价成本而非统一价格结算支付；不含另建的数据中心任务恢复、反弹、DR或交流网络成本。S2的配套G2可用空间单独核对，任务迁入增量用电及恢复过程仍需后续任务模型提供。

## 验收

计算检查通过 **{int(f['acceptance'].passed.sum())}/{len(f['acceptance'])}**；价格核验通过 **{int(f['price_audit'].passed.sum())}/{len(f['price_audit'])}**，保留左右导数和退化标记。完整LP与Benders迭代分别为 {len(e['benders']['S1']['history'])}/{len(e['benders']['S2']['history'])} 次。

{f['experiment_targets'].to_markdown(index=False)}

展示目标未通过项保留原始数值，不视为程序运行失败，也不通过改写价格或潮流修饰。原始节点调度、服务区域容量分配、参与系数、九场景响应、线路余量、全部网络对偶与割均随本轮结果输出。
余量比例按每条线路的最小场景余量除以max(|下限|,|上限|)计算。图件视觉检查及原Markdown快照比较与计算验收分别执行。

## 后续敏感性复用

- 带宽、任务到达及联合体报价：先由任务模型生成可交付虚拟容量和增量报价，再传入reserve_prices、reserve_segment_mw及virtual_baseline_mw；需要非等宽报价时应扩展输入接口，不能只改价格轴标签。
- 发电机可用性：同步改变能量、普通备用和配套身份及可用边界；当前四机组集合不是故障情景开关。
- 备用需求：修改各区域正负需求比例；若同时改变误差范围，需要分别标注是采购需求扫描还是物理压力扫描。
- 需求低于误差幅度时，程序不强制把需求调高，也不禁止求解；响应覆盖约束可能迫使实际采购量超过需求下限，应据此解释价格与中标量。
- 网络与负荷：直接修改逐节点负荷、逐线路和断面双向限额；每个扫描点独立保存状态、价格、余量与成本，不继承旧点调度。
- 本轮仅预留上述参数入口，不实施完整五类敏感性实验。
'''
    (out/'修改记录与仿真验算.md').write_text(text)
    return out/'修改记录与仿真验算.md'
