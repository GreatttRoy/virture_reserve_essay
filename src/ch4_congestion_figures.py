"""总仿真利润、敏感性及验收报告；前六幅图复用纯出清图件。"""
import json
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from .subplot_labels import label_subplots


def plot_integration(result,first_figure=7,style=None):
    style=style or {};out=result['out'];manifest=[];colors=['#4C566A','#00A6A6']
    def save(fig,name,title):
        if style.get('label_subplots',False):label_subplots(fig)
        number=first_figure+len(manifest);fig.suptitle(f'图 {number}  {title}',fontsize=14);files=[]
        for suffix in ('png','pdf'):
            path=out/f'figure_{number}_{name}.{suffix}';fig.savefig(path,dpi=180,bbox_inches='tight');files.append(str(path))
        manifest.append(dict(number=number,title=title,files=files));plt.close(fig)
    def bars(ax,values,title):
        ax.bar(['方案1','方案2'],values,color=colors,width=.55)
        for x,y in enumerate(values):ax.annotate(f'{y:,.2f}',(x,y),xytext=(0,5 if y>=0 else -14),textcoords='offset points',ha='center')
        ax.set(title=title,ylabel='金额 / 元');ax.grid(axis='y',alpha=.2);ax.margins(y=.22)
    f=result['finance'].set_index('scheme').loc[['S1','S2']]
    fig,axes=plt.subplots(1,3,figsize=(15,5),layout='constrained')
    for ax,col,title in zip(axes,['gross_income','incremental_cost','net_income'],['毛收入','扣除成本','净利润']):bars(ax,f[col].to_numpy(),title)
    axes[0].set_xlabel('S1：需求响应补偿；S2：服务区域结算后的DCO分成',fontsize=9)
    axes[1].set_xlabel('S1：一次联合风险；S2：实际中标DCO报价成本',fontsize=9)
    save(fig,'dc_profit','数据中心收入、成本与利润对比')
    c=result['comparison'].set_index('scheme').loc[['S1','S2']]
    fig,axes=plt.subplots(1,3,figsize=(15,5),layout='constrained')
    for ax,col,title in zip(axes,['total_cost','comparison_cost','reserve_cost'],['联合调度报价成本','S1扣除DR净收益后的比较成本','正负备用报价成本']):bars(ax,c[col].to_numpy(),title)
    save(fig,'comparison_costs','成本口径对照')
    if not result['config'].get('run_sensitivities',True):return manifest
    economy=result['economy'];config=result['config'];p=result['parameters'];base=economy[economy.risk_base==p['risk_base']]
    tab=base.pivot(index='dr_total_cap',columns='dr_price',values='income_advantage')
    fig,ax=plt.subplots(figsize=(11,5),layout='constrained');values=tab.to_numpy();mx=max(1.,float(abs(values).max()))
    im=ax.imshow(values,cmap='RdBu',vmin=-mx,vmax=mx,aspect='auto')
    for i in range(len(tab.index)):
        for j in range(len(tab.columns)):ax.text(j,i,f'{values[i,j]:,.0f}',ha='center',va='center',color='white' if abs(values[i,j])>.55*mx else 'black')
    ax.set(xticks=range(len(tab.columns)),xticklabels=[f'{v:g}' for v in tab.columns],yticks=range(len(tab.index)),yticklabels=[f'{v:g}' for v in tab.index],xlabel='DR价格 / 元/MWh',ylabel='DR合计容量上限 / MW')
    fig.colorbar(im,ax=ax,label='S2利润 − S1净收益 / 元');save(fig,'dr_sensitivity','DR经济情景：全部结果保留')
    risk=economy[(economy.dr_price==config['dr_price'])&np.isclose(economy.dr_total_cap,sum(config['dr_cap_mw']))]
    fig,axes=plt.subplots(1,2,figsize=(13,5),layout='constrained');x=np.arange(len(risk))
    axes[0].bar(x-.18,risk.dr_net,width=.36,color=colors[0],label='S1 DR净收益');axes[0].bar(x+.18,risk.dco_bid_profit,width=.36,color=colors[1],label='S2 DCO利润')
    axes[1].bar(x,risk.net_cost_saving,color=colors[1]);axes[1].axhline(0,color='black',lw=.8)
    for ax in axes:ax.set(xticks=x,xticklabels=[f'{v:g}' for v in risk.risk_base],xlabel='风险基值',ylabel='金额 / 元');ax.grid(axis='y',alpha=.2)
    axes[0].legend();axes[1].set_title('扣DR后的成本节省');save(fig,'risk_sensitivity','风险情景的利润与成本')
    fig,axes=plt.subplots(1,2,figsize=(14,5),layout='constrained');main=result['grid']['frames']['scenario_lines'];labels=result['grid']['data']['labels']
    for s,col in zip(['S1','S2'],colors):
        t=main[main.scheme==s].copy();t['utilization']=np.where(t.flow_mw>=0,t.flow_mw/t.upper_mw,t.flow_mw/t.lower_mw)
        maximum=t.groupby('line').utilization.max().reindex(labels)
        axes[0].plot(range(1,len(labels)+1),100*maximum,'o-',color=col,label=s)
    axes[0].axhline(100,color='#CC3311',ls='--');axes[0].set(xlabel='线路编号（对应scenario_lines.csv）',ylabel='最大利用率 / %',title='主场景九顶点最坏线路利用率');axes[0].legend()
    counts=result['network_cases'].groupby(['factor','scheme']).feasible.sum().unstack().sort_index();x=np.arange(len(counts))
    for j,(s,col) in enumerate(zip(['S1','S2'],colors)):axes[1].bar(x+(j-.5)*.36,counts[s],width=.36,color=col,label=s)
    axes[1].set(xticks=x,xticklabels=[f'{v:.0%}' for v in counts.index],xlabel='单线路限额 / 主场景最坏潮流',ylabel='可行算例数',title='逐线路收紧试验');axes[1].legend()
    save(fig,'network_sensitivity','主场景及独立线路敏感性')
    return manifest


def write_report(result,notebook):
    r=result;g=r['grid'];out=r['out'];p=r['parameters'];f=r['finance'];c=g['config'];costs=g['frames']['regional_costs'];objectives=r['comparison'].set_index('scheme').total_cost
    saving=(objectives['S1']-objectives['S2'])/objectives['S1']
    text=f'''# 1101阻塞总仿真：同步修改与验收

## 主场景结果

入口：`{notebook}`。保留G1/G2/G3/G6/G8/G9六台火电，电能量五段各100 MW，备用三段各10 MW。第二、三章按原任务数据、100个同样本场景、原随机种子重新计算；第三章queued报价直接接入本次市场，不使用手工虚拟备用报价。

系统S1/S2联合调度报价成本为 **{objectives['S1']:,.2f}/{objectives['S2']:,.2f}元**，节省 **{100*saving:.4f}%**。

{costs.to_markdown(index=False)}

{f.to_markdown(index=False)}

{r['targets'].to_markdown(index=False)}

## 服务区域结算与分档分成

普通机组及V10均按服务区域价格乘服务容量乘时长获得备用容量收入，支付方按服务区域归集；调度成本按资源所在地归集，仍与优化目标相加一致。容量收入不是被调用后的电能量收入，未另建实时调用能量结算。

虚拟联合体先获得服务区域支付之和，再按各档实际中标容量占比拆分收入，每档沿用原DCO/GO成本贡献分成比例。中标为零时收入和报价成本都为零。分档拆分仅是结算规则，不增加优化变量，也不改变报价档宽。

{g['frames']['dco_settlement'].to_markdown(index=False)}

服务区域支付：`resource_settlement.csv`；分档与区域交叉明细：`dco_service_segment_settlement.csv`。实际中标量的任务运行成本另保存于`actual_award_costs.csv`，部分中标时不强制等于线性报价成本。

## 公式与代码同步

- 基准平衡为预测风电和基准火电出力；调用后潮流包含实际误差与参与系数响应，不叠加全量备用。
- 资源—服务区域容量分配求和等于资源总备用；chi按服务区域和误差正负方向归一，虚拟资源只响应负偏差。独立区域同时偏差不会重复使用备用容量。
- 基准线路/断面设双向限额，取消固定交换量；响应后网络由四个符号区间的有符号辅助变量构建鲁棒上下限，九顶点以节点相角法独立复核。
- 节点价格包含基准、鲁棒和独立断面所有负荷相关约束的对偶贡献。`energy_price_components.csv`列出各项；`price_audit.csv`保留左右需求扰动导数。
- 完整LP采用屏障法且不交叉，以在等价最优解中保留内部响应解；Benders采用单纯形法。未增加目标项或改变报价，目标一致性及价格微扰均独立验算。
- 完整LP与Benders独立计算。Farkas证书从原始行和实际变量界重构，避免直接取预处理证明值错误排除可行最优点。
- 第四章保留48—92主编号，新增容量分配、节点价格、方向限制采用附加编号；第三章39及39a/39b同步服务区域收入规则，44—47分成与97利润结构保持。
- 首代码块集中计算配置，绘图单元集中图形配置。计算函数返回结构化数据；编排模块负责写盘与敏感性。纯出清原四机组默认配置不改变。

## 固定经济参数与场景参数

机会利润={p['opportunity_profit_per_task']:g}，利润加价={p['lambda_profit']:g}，风险基值={p['risk_base']:g}；DR价格={r['config']['dr_price']:g}，两中心容量上限={r['config']['dr_cap_mw']}。主实验未用降低DR价格或改变分成来制造利润差异。独立敏感性保留原DR价格/容量及风险候选，不覆盖主参数。

现有初始出力与100 MW爬坡曾导致区域1能量报价成本下界高于区域2总报价成本上界。因此调试了机组初始出力、区域负荷、风电预测及偏差和逐线路限额；六台机组数量、报价档数与报价不变。全部为仿真设计参数，IEEE14拓扑/阻抗/变比保留，不声称新增参数来自实测。

```json
{json.dumps({k:c[k] for k in ['initial_power_mw','wind_forecast_mw','wind_error_bounds_mw','reserve_requirement_fraction','line_bounds_mw']},ensure_ascii=False,indent=2)}
```

参数候选保存在`parameter_trials/`，主配置由首代码块显式给出，主运行不自动选择候选。第三章数据中心负荷与电网节点基线采用目标本已有的独立尺度，虚拟中标同时受报价、可削减节点基线、任务模型与配套GO容量约束；没有扩展为多时段电网任务联合优化。

## 验收与图件

出清计算检查 **{int(g['frames']['acceptance'].passed.sum())}/{len(g['frames']['acceptance'])}**，价格微扰 **{int(g['frames']['price_audit'].passed.sum())}/{len(g['frames']['price_audit'])}**，集成检查 **{int(r['checks'].passed.sum())}/{len(r['checks'])}**。第二、三章任务、风险与信息非预见性检查由各章原入口执行。

图1潮流、图2五节点电价、图3全系统能量阶梯、图4全系统正负备用与服务分配、图5调度成本、图6Benders、图7DCO收入/成本/利润；其后为成本口径、DR、风险、线路敏感性。阶梯不按服务区域比例缩放；区域价格用不同线型和交错标记；节点均价不等同于区域统一结算价。

`main_targets.csv`区分展示目标，`acceptance.csv`和`integration_checks.csv`记录计算检查。未达标目标、不可行敏感性、非光滑价格均保留真实结果，不改写数值。
'''
    path=out/'修改记录与仿真验算.md';path.write_text(text);return path
