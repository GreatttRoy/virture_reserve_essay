"""第四章结果展示；仅消费数值，不修改实验配置。"""
import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

PLOT={'dpi':180,'colors':['#888888','#0099AA'],'formats':('png','pdf'),'width':.55}


def plot_results(result,first_figure=1):
    out=result['output_dir'];manifest=[]
    def save(fig,name,caption):
        number=first_figure+len(manifest)
        fig.text(.5,-.015,f'图 {number}',ha='center',va='top',fontsize=11)
        paths=[]
        for suffix in PLOT['formats']:
            path=out/f'{name}.{suffix}';fig.savefig(path,dpi=PLOT['dpi'],bbox_inches='tight');paths.append(str(path))
        manifest.append(dict(figure=number,name=name,caption=caption,files=paths))
        plt.close(fig)
    def bars(ax,values,title,ylabel):
        ax.bar(['方案 1','方案 2'],values,color=PLOT['colors'],width=PLOT['width'])
        for i,v in enumerate(values):ax.annotate(f'{v:,.2f}',(i,v),xytext=(0,6 if v>=0 else -15),textcoords='offset points',ha='center',fontsize=10)
        ax.set(title=title,ylabel=ylabel);ax.grid(axis='y',alpha=.2);ax.margins(y=.22)
    f=result['finance'];fig,ax=plt.subplots(figsize=(7.5,5),layout='constrained')
    bars(ax,f.main_bar_income,f"数据中心利润对比（g={result['parameters']['opportunity_profit_per_task']:g}元/等效任务）",'数据中心利润 / 元')
    ax.set_xticks([0,1],['方案 1\n需求响应：补偿 − 风险','方案 2\n虚拟备用：分成收入 − DCO报价成本'])
    save(fig,'dc_income_comparison','S1为需求响应净收益；S2为公式（97）分成收入减逐档中标DCO报价成本。')
    fig,axes=plt.subplots(1,3,figsize=(14,4.5),layout='constrained')
    for ax,key,title in zip(axes,['gross_income','incremental_cost','net_income'],['毛收入','增量成本','净收益']):
        bars(ax,f[key],title,'金额 / 元')
    save(fig,'dc_gross_cost_net','方案2增量成本为各中标档位DCO报价成本；实际中标量的独立模拟成本另列于结果表。')
    s=result['comparison'];fig,axes=plt.subplots(1,3,figsize=(15,4.7),layout='constrained')
    for ax,key,title in zip(axes,['total_cost','comparison_cost','reserve_cost'],['电力出清成本','方案比较成本（S1扣DR净收益）','正负备用合计成本']):
        bars(ax,s[key],title,'成本 / 元')
    save(fig,'cost_comparison','电力采购成本与扣除需求响应收益的比较成本分开报告。')
    e=result['economy'];base=e[e.risk_base==result['parameters']['risk_base']]
    table=base.pivot(index='dr_total_cap',columns='dr_price',values='income_advantage')
    fig,ax=plt.subplots(figsize=(10,4.6),layout='constrained')
    values=table.to_numpy();mx=max(abs(values.min()),abs(values.max()))
    im=ax.imshow(values,cmap='RdBu',vmin=-mx,vmax=mx,aspect='auto')
    for i in range(len(table.index)):
        for j in range(len(table.columns)):
            ax.text(j,i,f'{values[i,j]:,.0f}',ha='center',va='center',color='white' if abs(values[i,j])>.55*mx else 'black')
    ax.set_xticks(range(len(table.columns)),[f'{x:g}' for x in table.columns]);ax.set_yticks(range(len(table.index)),[f'{x:g}' for x in table.index])
    ax.set(title='原风险基值：虚拟备用利润 − DR净收益',xlabel='需求响应价格 / 元/MWh',ylabel='DR合计容量上限 / MW')
    fig.colorbar(im,ax=ax,label='净收益差 / 元；正值为虚拟备用更高')
    save(fig,'dr_sensitivity','同时展示未达标情景，不裁去不利结果。')
    risk=e[(e.dr_price==result['config']['dr_price']) & np.isclose(e.dr_total_cap,sum(result['config']['dr_cap_mw']))]
    fig,axes=plt.subplots(1,2,figsize=(12,4.6),layout='constrained');x=np.arange(len(risk))
    axes[0].bar(x-.18,risk.dr_net,width=.36,label='方案1 DR净收益',color=PLOT['colors'][0])
    axes[0].bar(x+.18,risk.dco_bid_profit,width=.36,label='方案2 公式97利润',color=PLOT['colors'][1])
    axes[0].set(ylabel='金额 / 元',title='独立风险情景的收益对比');axes[0].legend()
    axes[1].bar(x,risk.net_cost_saving,color=PLOT['colors'][1]);axes[1].axhline(0,color='black',lw=.8)
    axes[1].set(ylabel='方案1比较成本 − 方案2成本 / 元',title='扣DR后的成本节省')
    for ax in axes:ax.set_xticks(x,[f'{v:g}' for v in risk.risk_base]);ax.set_xlabel('风险基值 / 元/(等效任务·逾期小时)');ax.grid(axis='y',alpha=.2)
    save(fig,'risk_sensitivity','第四章风险情景沿用显式机会利润配置，不替换原章节风险参数。')
    n=result['network'];util=n.groupby(['line','scheme']).utilization.max().unstack()
    fig,axes=plt.subplots(1,2,figsize=(14,4.5),layout='constrained')
    for scheme,color in zip(['S1','S2'],PLOT['colors']):axes[0].plot(util.index,util[scheme]*100,'o-',label=scheme,color=color)
    axes[0].axhline(100,color='#CC3311',ls='--',label='线路限值')
    axes[0].set(title='原±500 MW基准：九场景最坏利用率',xlabel='线路编号',ylabel='利用率 / %',ylim=(0,108));axes[0].legend()
    cases=result['network_cases'];counts=cases.groupby(['factor','scheme']).feasible.sum().unstack().sort_index()
    xx=np.arange(len(counts))
    for j,scheme in enumerate(['S1','S2']):axes[1].bar(xx+(j-.5)*.36,counts[scheme],width=.36,label=scheme,color=PLOT['colors'][j])
    axes[1].set_xticks(xx,[f'{f:.0%}' for f in counts.index]);axes[1].set(title='逐线收紧后的可行算例数（每档20条线路）',xlabel='限值 / 基准最坏潮流',ylabel='可行算例数',ylim=(0,22));axes[1].legend()
    save(fig,'network_congestion_audit','基准不预设拥堵；收紧试验同时保留两方案不可行状态。')
    (out/'figure_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    return manifest


def write_report(r):
    out=r['output_dir'];s=r['ratios'].set_index('metric');f=r['finance'].set_index('scheme')
    clearing=json.loads((out/'clearing/simulation_parameters.json').read_text())
    source_load=clearing['load_mw'][9]
    fixed_load=r['parameters']['beta'][0]
    passing=r['economy'].query('cost_target_passed and income_target_passed and dr_optimality_verified')
    network=r['network_cases'];pairs=network.pivot(index=['line','factor'],columns='scheme',values='feasible')
    rescued=int(((~pairs.S1)&pairs.S2).sum())
    text=f'''# 1030 总仿真实验说明与验收

主实验参数以本次配置为准。验收：{int(r['checks'].passed.sum())}/{len(r['checks'])}；源文件与原始基线的哈希差异单独保留在验收表中。

## 两方案与收益口径

方案1关闭虚拟备用，电力出清与DR分别优化；比较成本扣除DR净收益。方案2接入第三章queued联合报价，不另领DR收益。DR不回写节点负荷，故比较成本为用户指定的会计指标，不是包含支付方的社会福利成本。

DR时段14:00—15:00，价格为 {r['config']['dr_price']:g} 元/MWh，两中心上限分别为 {r['config']['dr_cap_mw'][0]:g}、{r['config']['dr_cap_mw'][1]:g} MW，按用户现场notebook参数运行。DR容量是独立实验假设，并非区域备用需求。两家风险先合并再按式（33）逐年龄取CVaR正增量，只扣一次。主图将S1需求响应净收益与S2式（97）的报价口径利润比较：S2分成收入减去各档中标容量乘DCO报价及时间。

{'当前价格低于所存广东历史规则的70元/MWh报价下限，应标注为敏感性算例，而非该规则下已发生的成交价格。' if r['config']['dr_price'] < 70 else '该价格为算例假设，不能直接视作实际成交价。'}

| 项目 | 方案1 / 元 | 方案2 / 元 |
|---|---:|---:|
| 数据中心毛收入 | {f.loc['S1','gross_income']:.2f} | {f.loc['S2','gross_income']:.2f} |
| 数据中心增量成本 | {f.loc['S1','incremental_cost']:.2f} | {f.loc['S2','incremental_cost']:.2f} |
| 数据中心净收益 | {f.loc['S1','net_income']:.2f} | {f.loc['S2','net_income']:.2f} |

DR的因果执行与LP收益上界差为 {r['dr']['causal_implementation_gap']:.3g} 元；实际任务运行只访问当小时已揭示的到达，预测接收比例与削减承诺提前固定。LP允许未来排程，仅用作上界证明，不把其排程直接当执行结果。式（97）按各档报价估算中标量的DCO成本；另以同一任务样本重新计算实际中标量的模拟增量成本 {f.loc['S2','simulated_incremental_cost']:.2f} 元，二者在部分中标等情况不必相等，详见 dc_income_comparison.csv。

## 成本节省

| 指标 | 方案1 / 元 | 方案2 / 元 | 节省 / 元 | 占方案1比例 |
|---|---:|---:|---:|---:|
'''
    for row in r['ratios'].itertuples():text+=f'| {row.label} | {row.S1:.2f} | {row.S2:.2f} | {row.saving:.2f} | {100*row.saving_fraction:.4f}% |\n'
    text+='''
## 结果判断与局限

主实验保留原始结果，不为展示目标自动调参。源出清模型的段容量均为增量容量；DCO分成比例不包含固定利润加价，但统一出清收入包含该市场支付，严格沿用式（39）—（46）。公式（39）原文省略时长，当前固定Δt=1h，因此数值一致。

第三章迁出侧映射到节点10、迁入侧映射到节点2；IEEE14负荷为独立缩放算例，不宣称原始两中心功率曲线逐点等于网络节点负荷。电网出清仍为单时段鲁棒模型，并未加入跨时段网络恢复约束。申报前固定参与集合：S1普通火电为G1/G2/G3/G6/G8/G9、配套集合为空；S2普通火电为G1/G3/G6/G8/G9、配套机组为G2、虚拟资源为V10。G2在S2保留电能量出力，但普通正负备用和两个偏差方向的参与系数均为零。区域备用需求、参与系数归一化与鲁棒潮流使用同一备用资源集合。

按本次要求，节点9火电G9各档电能量和正、负备用报价在节点6机组对应档位上各加50元/(MW·h)。区域1风电由节点3移至节点4，原始预测数据与误差幅值不变；节点3新增G3火电，电能量、备用报价、初始出力及物理上限均复制节点2机组，且在两方案均参加普通备用。G9的初始出力50 MW仍为实验假设，出力范围0—500 MW、单时段爬坡100 MW沿用现有机组的算例参数。区域正、负备用需求分别为风电预测出力的0.8倍；风电误差区间仍为预测值的±10%，并非同步扩大至±80%。

节点10基线功率{source_load:g} MW中含迁出侧固定功耗β={fixed_load:g} MW；按第二章功耗映射，可由任务暂停削减的上限为{source_load-fixed_load:g} MW。完整LP及Benders均施加此上限。节点负荷与原始数据中心功率曲线存在尺度映射的局限，主实验报价容量与物理可削减容量分别检查。

`clearing/reserve_segments.csv` 同时保留 `offered_mw` 原始报价档宽与 `network_deliverable_mw` 在当前基准出力下受机组上下限约束后的档宽；区域备用供给曲线按后者绘制。它是固定基准出力的容量诊断，不是重新联合优化后的边际成本曲线。V10第三档因节点可削减上限不计入当前可交付供给；原始完整报价曲线仍单独展示。

G6负备用的可用容量受到基准出力与下限之间的距离约束，即使其原始备用报价有三档共30 MW，也不一定全部可交付。逐机组容量见 `clearing/thermal_reserve_capacity_audit.csv`；固定所有机组基准出力与重新联合优化的对照见 `clearing/fixed_vs_joint_price_audit.csv`。

图中联合出清价为电能量与备用联合优化中备用需求约束的对偶边际值。将需求小幅增加并重新求解时，优化器可能在出清阶段重新安排基准出力，因此该边际值可包含备用成本和基准电能量安排的机会成本。本模型没有据此额外计算备用实际调用的电量结算；其数学含义不同于固定出力下按备用报价阶梯直接取交点。若研究希望采用固定电能量出力或另一种备用定价规则，需要另行调整模型与价格定义，不能仅将图上的价格改成报价。

按用户确认，原出清文件公式（44）中迁出、迁入符号写反；合并稿式（91）以申报前固定的联合体和虚拟资源集合表达容量限制，其中u为迁出侧节点10、v为迁入侧节点2，未申报的虚拟资源固定为零。`switch` 仅用于建模前选择方案，不是求解器变量。上述集合调整改变了方案2的普通备用供给，相关出清结果已重新求解。原始基线和当前文件的差异见哈希验收；公式关系见 `formula_audit.csv`。

配套GO曲线采用第三章150/160/180，节点2普通备用报价160/180/200仅在S1使用，未修改机组报价。联合报价包含配套GO成本；本算例配套容量和电能量出力是否满足物理余量仍须核验，不能将单时段出清解释为包含多时段配套调度的完整联立模型。

参与系数上标 $-$、$+$ 表示风电预测偏差方向，而非备用方向：$\chi^-$ 对应风电不足，调用正备用；$\chi^+$ 对应风电过剩，调用负备用。V10只提供正备用，因此其 $\chi^+$ 为零、$\chi^-$ 可为正。资源结果表的 `wind_deviation` 列标注参与系数所对应的风电偏差方向。

第三章送受附加能耗计入DCO报价成本，原网络响应仍沿用其等效削减定义，不宣称完成了逐节点迁移能耗与恢复潮流的多时段联合优化。第二、三章原有勘误与恢复期CVaR执行关系继续沿用其独立说明。

'''
    capacity=pd.read_csv(out/'clearing/thermal_reserve_capacity_audit.csv')
    price_audit=pd.read_csv(out/'clearing/fixed_vs_joint_price_audit.csv')
    shown=capacity[(capacity.resource.isin(['G6','G9'])) & (capacity.direction=='down')]
    text+='本次区域2主要火电负备用容量核对：\n\n'+shown[['scheme','resource','power_mw','offered_mw','physical_headroom_mw','effective_mw','awarded_mw']].to_markdown(index=False)+'\n\n'
    shown=price_audit[price_audit.demand_shift_mw>0]
    text+='本次正向小扰动对照（固定基准出力的不可行状态也保留）：\n\n'+shown[['scheme','kind','demand_shift_mw','status','objective_marginal_yuan_per_mwh','energy_marginal_yuan_per_mwh','reserve_marginal_yuan_per_mwh']].to_markdown(index=False)+'\n\n'
    pr=pd.read_csv(out/'clearing/virtual_participation_range.csv').iloc[0]
    text+=f"方案2 V10中标正备用 {pr.award_mw:.3f} MW，当前负偏差参与系数 {pr.chosen_negative_deviation:.6f}；固定所有基准出力及各档中标量后，其可行范围为 [{pr.min_negative_deviation:.6f}, {pr.max_negative_deviation:.6f}]。"
    if pr.max_negative_deviation-pr.min_negative_deviation>1e-6:
        text+='该系数不是唯一值，当前值是求解器返回的一个可行最优分配，不能仅据此认定资源不可调用。'
    text+='见 `clearing/virtual_participation_range.csv`；额外区间试验不修改主方案的出清结果。\n\n'
    text+=f"基准最大线路利用率为 {100*r['network'].utilization.max():.3f}%，最小线路裕量 {r['network'].headroom_mw.min():.3f} MW，不能据此声称已有拥堵被缓解。逐线收紧共 {len(network)} 个模型，其中 {int((~network.feasible).sum())} 个不可行，S1不可行而S2可行的配对数为 {rescued}。紧约束和经济拥堵分别看原始裕量及对偶绝对值。所有结果见 network_sensitivity.csv，不挑选删除失败情景。\n\n"
    pair=r['network_pairs']
    relaxed=pair[(pair.S1_feasible)&(pair.S2_feasible)&(pair.S1_dual>r['config']['dual_tolerance'])&(pair.S2_headroom_mw>r['config']['validation_tolerance'])]
    text+='线路配对核对见 `network_pair_comparison.csv`。本次S1有非零线路对偶、S2转为有正裕量的边界情景如下；它们是刻意收紧限值的敏感性，不能替代原基准拥堵结论：\n\n'
    if len(relaxed):text+=relaxed[['line','factor','limit_mw','S1_headroom_mw','S2_headroom_mw','S1_dual','S2_dual']].to_markdown(index=False)+'\n\n'
    else:text+='无。\n\n'
    text+='对偶值在退化边界可能不唯一，本表只作为与原始裕量共同阅读的诊断，不把任一单个对偶变化解释为稳定的拥堵价格改善。\n\n'
    text+=f'经济扫描中同时满足成本、主图利润及DR因果最优验算的情景 {len(passing)} 个，见下表（空表表示无）：\n\n'
    if len(passing):text+=passing[['risk_base','dr_price','dr_total_cap','net_cost_saving','income_advantage']].to_markdown(index=False)+'\n'
    else:text+='无。\n'
    text+='''
风险基值是工程情景，不是公开SLA的实测罚率；来源只支持风险随服务降级提高的结构。云服务单价不是任务利润，本轮未根据云价修改g。独立风险情景不覆盖第二、三章主参数，也不沿用其180—230元/(MW·h)展示阈值。

目标侧可否在不增加截止风险时独立削减负荷，须结合本次DR运行与风险表判断。不能通过强迫DR满额响应来制造虚拟备用收入优势。原有机组报价与g保持原值；新增G9报价采用用户指定的相对加价。各风险基值的实际收入和是否达到目标以本次 economic_sensitivity.csv 与 experiment_targets.csv 为准。

## 文件与复现

- `acceptance.csv` 为计算检查；`experiment_targets.csv` 为主实验展示目标，后者失败不等于计算错误。
- `dr_hourly.csv.gz`、`dr_layers.csv.gz`、`dr_risk.csv.gz` 保存无迁移运行、逐层队列和合并风险；`economic_cases/` 保存各经济情景同类原始结果。
- `dco_settlement.csv` 保存逐档中标与分成；`actual_award_costs.csv` 保存实际中标量下的DCO成本。
- `saving_ratios.csv`、`scheme_comparison.csv`、`economic_sensitivity.csv` 和 `network_sensitivity.csv` 为图表数值源。
- `sources/source_catalog.csv` 记录URL、访问日期、支持事实、快照哈希及下载状态。`formula_audit.csv` 对照原式和合并编号。
- 两份源文件哈希及原始总 notebook 备份在 `baselines/`。`add_recourse` 按申报前固定集合修改；完整LP和Benders主子问题结构保留。新增G9后，Farkas可行性割的证明标量改用原子问题的约束系数及变量上下界独立重算，避免直接采用与原模型界不一致的证书标量产生过强割。完整模型与Benders结果、最优割及Farkas证书重新验算。集合调整前的结果在 `before_exclusive_sets/`。
- `reserve_resource_sets.json` 和 `reserve_eligibility.csv` 保存两方案的资源身份及实际中标和参与系数。
- 新增G9之前的现场notebook及当时磁盘结果快照保存在 `before_g9_08/`；快照notebook已包含用户输入的0.8，旧结果文件尚未按该输入重算。
- 本轮节点3/4/9调整前的notebook和结果保存在 `before_g3_g9_wind4/`。

从项目根目录使用 ch3_gurobi 内核依次运行【1030】总仿真.ipynb。首代码块可开启第二、三章图表；默认仅运行其计算和打印简短验收。主实验和参数扫描从同一次计算结果生成图表及CSV。

来源存档限制：广东政策及宣贯PDF的直连下载遭遇TLS连接错误，已保存原URL、网络检索核验事实和失败记录，未将失败响应冒充PDF。阿里云闲时实例页面HTML已保存；其动态价格只用作背景参考。第三章既有来源快照与参数换算另存于 `ch3/sources/` 及该章来源表。
'''
    path=out/'仿真说明与验收.md';path.write_text(text,encoding='utf-8');return path
