"""第三章绘图与独立说明；不更改论文原Markdown。"""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib import font_manager
from .subplot_labels import label_subplots


def plot_results(result, first_number, label_panels=False):
    # 规范4.4：绘图参数只在绘图入口集中设置，不混入运算参数。
    style=dict(font_candidates=['PingFang HK','Arial Unicode MS','Heiti TC','DejaVu Sans'],font_size=11,
        dpi=180,formats=('png','pdf'),source='#ED9828',target='#25476B',risk='#A44F78',
        modes={'immediate':'#E48D32','queued':'#25476B'},dco='#DF8F2D',go='#35846B',joint='#634C92',
        cost_size=(14,5),risk_size=(14,9),sample_size=(15,8),offer_size=(15,9),timing_size=(14,5),
        sample_line_count=10,sample_alpha=.30,band_alpha=.12,bar_width=1.8,quote_line_width=2.3,
        dco_zoom_padding_ratio=.15,dco_zoom_min_padding=.05,figure_footer=.012,quantiles=(.05,.95),timing_end_hour=20)
    fonts={f.name for f in font_manager.fontManager.ttflist}
    plt.rcParams.update({'font.family':next(f for f in style['font_candidates'] if f in fonts),
                         'font.size':style['font_size'],'axes.unicode_minus':False})
    p=result['parameters'];out=result['output_dir'];generated=[];manifest=[]
    labels={'immediate':'迁入任务当小时处理','queued':'迁入任务允许排队'}
    def finish(fig,stem,title):
        number=first_number+len(manifest)
        fig.suptitle(f'{title}\n目标侧处理上限 {p["processing_limits"][1]:g} 等效任务/h；14时一小时服务',fontsize=13)
        if label_panels:label_subplots(fig)
        fig.tight_layout(rect=(0,.04,1,.98))
        fig.text(.5,style['figure_footer'],f'图 {number}',ha='center')
        for ext in style['formats']:
            path=out/f'{stem}.{ext}';fig.savefig(path,dpi=style['dpi'],bbox_inches='tight');generated.append(path)
        manifest.append(dict(number=number,stem=stem,title=title));plt.close(fig)
    def cost_axes(axes):
        for ax in axes:
            ax.set(xlabel='累计任务迁移量（GB）',ylabel='成本（元）')
            ax.grid(axis='y',alpha=.22);ax.set_axisbelow(True)
    for stem,metric,title in [('opportunity_cost','opportunity','恢复期新增拒绝对应的机会成本'),
                               ('migration_cost','migration','发送与接收附加能耗成本')]:
        fig,axes=plt.subplots(1,2,figsize=style['cost_size'],sharey=True)
        for ax,mode in zip(axes,labels):
            f=result['costs'].query('mode == @mode')
            ax.bar(f.migration_gb,f[f'{metric}_source'],width=style['bar_width'],color=style['source'],label='迁出侧')
            ax.bar(f.migration_gb,f[f'{metric}_target'],bottom=f[f'{metric}_source'],width=style['bar_width'],color=style['target'],label='迁入侧')
            ax.set_title(labels[mode]);ax.legend()
            if metric=='opportunity':
                ax.text(.03,.95,'公式（30）：迁出侧机会成本 = 0',transform=ax.transAxes,va='top',fontsize=10)
        cost_axes(axes)
        # 风险图必须夹在机会和迁移图之间，故机会图后立即单独生成。
        finish(fig,stem,title)
        if metric=='opportunity':
            fig,axes=plt.subplots(2,2,figsize=style['risk_size'])
            for col,mode in enumerate(labels):
                f=result['costs'].query('mode == @mode')
                axes[0,col].bar(f.migration_gb,f.risk_cost,width=style['bar_width'],color=style['risk'])
                axes[0,col].set_title(labels[mode]+' · 联合体整体CVaR增量')
                for center,color,label in [('source',style['source'],'迁出侧'),('target',style['target'],'迁入侧')]:
                    d=result['diagnostics'].query('mode == @mode and center == @center')
                    axes[1,col].plot(d.migration_gb,d.standalone_signed_risk_change,marker='o',color=color,label=label)
                axes[1,col].axhline(0,color='#777777',lw=.8)
                axes[1,col].set_title('两中心独立风险变化诊断（不可相加替代上图）',fontsize=10)
                axes[1,col].legend()
            cost_axes(axes.ravel())
            finish(fig,'risk_cost','恢复全过程风险成本：联合体整体计算，中心诊断单列')
    # 公式（31）：两侧完整24时预测与随机样本；前13时同样随机，不利用未来信息。
    fig,axes=plt.subplots(2,1,figsize=style['sample_size'],sharex=True)
    h=np.arange(p['arrival_hours'])
    for k,(ax,name) in enumerate(zip(axes,['迁出侧·肇庆','迁入侧·欧珀'])):
        for e in range(style['sample_line_count']):
            ax.plot(h,result['samples'][e,k],color=style['target'],alpha=style['sample_alpha'],lw=.9,
                    label='固定选取的10条随机样本' if e==0 else None)
        lo,hi=np.quantile(result['samples'][:,k],style['quantiles'],axis=0)
        ax.fill_between(h,lo,hi,color=style['target'],alpha=style['band_alpha'],label='样本5%～95%分位带')
        ax.plot(h,result['forecast'][k],color=style['source'],lw=2.6,label='名义预测')
        ax.set(title=f'{name}：σ={result["sigma"][k]:.3f}',ylabel='到达量（等效任务/时段）')
        ax.grid(alpha=.2);ax.legend(fontsize=9,ncol=3)
    axes[-1].set(xlabel='小时',xticks=h)
    finish(fig,'arrival_samples','等概率正态误差采样与24小时预测曲线')
    # 两张图共享同一组公式（35）—（38）报价；横坐标分别采用GB和真实报量MW。
    def offer_price_figure(lower_column, upper_column, xlabel, stem, title):
        fig,axes=plt.subplots(2,2,figsize=style['offer_size'],sharex=True)
        for col,mode in enumerate(labels):
            f=result['offers'].query('mode == @mode').sort_values(lower_column)
            edges=np.r_[f[lower_column].iloc[0],f[upper_column]]
            for metric,color,label in [('lambda_dco',style['dco'],'DCO'),('lambda_go',style['go'],'GO'),('lambda_joint',style['joint'],'联合体')]:
                axes[0,col].stairs(f[metric],edges,baseline=None,color=color,lw=style['quote_line_width'],label=label)
            axes[0,col].set(title=labels[mode],ylabel='报价〔元/(MW·h)〕',ylim=(0,f.lambda_joint.max()*1.08));axes[0,col].legend()
            pad=max((f.lambda_dco.max()-f.lambda_dco.min())*style['dco_zoom_padding_ratio'],style['dco_zoom_min_padding'])
            axes[1,col].stairs(f.lambda_dco,edges,baseline=None,color=style['dco'],lw=style['quote_line_width'],label='DCO实际报价（局部放大）')
            axes[1,col].set(xlabel=xlabel,ylabel='DCO报价〔元/(MW·h)，局部放大〕',
                ylim=(f.lambda_dco.min()-pad,f.lambda_dco.max()+pad))
            axes[1,col].legend(fontsize=9)
        for ax in axes.ravel():ax.grid(alpha=.22)
        finish(fig,stem,title)
    offer_price_figure('lower_gb','upper_gb','累计任务迁移量（GB）','offer_curves',
        'DCO、GO与联合体阶梯报价（下排为DCO实际价格放大）')
    offer_price_figure('lower_mw','upper_mw','累计申报备用容量（MW）','offer_curves_by_capacity',
        '按累计申报备用容量展示阶梯报价（下排为DCO实际价格放大）')
    fig,ax=plt.subplots(figsize=(10,5))
    for mode,linestyle,lw in [('immediate','-',3.8),('queued','--',2.1)]:
        f=result['costs'].query('mode == @mode')
        ax.plot(f.migration_gb,f.reserve_mw,color=style['modes'][mode],ls=linestyle,lw=lw,label=labels[mode])
    ax.set(xlabel='累计任务迁移量（GB）',ylabel='联合体申报备用容量（MW）',title='两种方式均可交付；相同α使容量映射重合')
    ax.grid(alpha=.22);ax.legend()
    finish(fig,'migration_to_reserve','迁移量与源侧申报容量')
    fig,axes=plt.subplots(1,2,figsize=style['timing_size'])
    size=max(p['migration_scan_gb'])
    for ax,mode in zip(axes,labels):
        f=result['modes'][mode]['runs'][size]['summary'].query("center == 'target'")
        g=f.groupby('hour')[['migrated_processed','migrated_remaining']].mean()
        g=g[(g.index>=p['service_hour'])&(g.index<=style['timing_end_hour'])]
        ax.bar(g.index,g.migrated_processed,color=style['modes'][mode],label='迁入批次本小时处理量')
        ax.plot(g.index,g.migrated_remaining,'o--',color=style['risk'],label='迁入批次时段末剩余量')
        ax.set(title=labels[mode],xlabel='小时',ylabel='等效任务量（100条情景均值）',xticks=g.index)
        ax.grid(axis='y',alpha=.22);ax.legend(fontsize=9)
    finish(fig,'migration_execution_timing',f'{size:g} GB迁入批次的实际处理时序：总成本相同仍可有不同执行时刻')
    fig,axes=plt.subplots(1,3,figsize=(18,5))
    for mode in labels:
        f=result['sensitivity'].query('mode == @mode');c=style['modes'][mode]
        axes[0].plot(f.migration_gb,f.risk_cost,'o-',color=c,label=labels[mode])
        o=result['sensitivity_offers'].query('mode == @mode');edges=np.r_[o.lower_gb.iloc[0],o.upper_gb]
        axes[1].stairs(o.lambda_dco,edges,baseline=None,color=c,label=labels[mode])
        g=result['sensitivity_runs'][mode]['summary'].query("center == 'target'").groupby('hour').migrated_processed.mean()
        g=g[(g.index>=p['service_hour'])&(g.index<=style['timing_end_hour'])]
        axes[2].plot(g.index,g,'o-',color=c,label=labels[mode])
    axes[0].set(xlabel='累计任务迁移量（GB）',ylabel='联合体风险成本（元）',title='恢复期风险成本')
    axes[1].set(xlabel='累计任务迁移量（GB）',ylabel='DCO报价〔元/(MW·h)〕',title='原始阶梯报价')
    axes[2].set(xlabel='小时',ylabel='迁入任务处理量（情景均值）',title=f'{size:g} GB迁入批次执行时间')
    for ax in axes:ax.grid(alpha=.22);ax.legend(fontsize=9)
    # 补充工况使用单独标题，避免误标主实验140任务/h。
    number=first_number+len(manifest)
    fig.suptitle(f'补充压力对照：目标侧处理上限 {p["comparison_target_capacity"]:g} 等效任务/h；其他参数与主实验相同',fontsize=13)
    if label_panels:label_subplots(fig)
    fig.tight_layout(rect=(0,.04,1,.98));fig.text(.5,style['figure_footer'],f'图 {number}',ha='center')
    for ext in style['formats']:
        path=out/f'comparison_pressure.{ext}';fig.savefig(path,dpi=style['dpi'],bbox_inches='tight');generated.append(path)
    manifest.append(dict(number=number,stem='comparison_pressure',title='补充压力工况两种处理方式比较'));plt.close(fig)
    (out/'figure_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    return generated


def write_report(result, figures):
    p=result['parameters'];out=result['output_dir'];costs=result['costs'];offers=result['offers']
    manifest=json.loads((out/'figure_manifest.json').read_text())
    main=costs.query('migration_gb == migration_gb.max()')
    comp=result['sensitivity'];s=max(p['migration_scan_gb'])
    stress=comp[comp.migration_gb==s].set_index('mode')
    base=costs.iloc[0].baseline_admission_ratio;last=costs.query("mode == 'immediate'").iloc[-1]
    first_offer=offers.query("mode == 'immediate'").sort_values('lower_mw').iloc[0]
    first_costs=costs.query("mode == 'immediate'").set_index('migration_gb')
    first_left=first_costs.loc[first_offer.lower_gb]
    first_right=first_costs.loc[first_offer.upper_gb]
    first_energy=first_offer.increment_mw*p['dt']
    r0=result['risk'].query("mode == 'immediate' and migration_gb == @s")
    active=r0.query('risk_cost > 0')
    refs='\n'.join(f'- [{x["title"]}]({x["url"]})：{x["sentence"]}' for x in result['sources'])
    figlist='\n'.join(f'- 图 {x["number"]}：{x["title"]}（`{x["stem"]}.png/.pdf`）。' for x in manifest)
    applied_go='、'.join(f'{price:g}' for _,price in p['generator_curve'])
    original_go='、'.join(f'{price:g}' for _,price in p['generator_curve_original'])
    calc=result['checks'].query("category == 'calculation'")
    targets=result['checks'].query("category == 'experiment'")
    failed_targets=targets.query('not passed')
    regression_path=out/'parameter_tuning_regression.csv'
    regression_note=('独立参数调整回归结果（每行保存实际g、风险、能力和固定利润，不覆盖本次主实验）：\n\n'+
                     pd.read_csv(regression_path).to_markdown(index=False)) if regression_path.exists() else (
                     '参数调整回归可用 python -m tools.verify_ch3_parameter_tuning 运行，结果保存到主输出目录的parameter_tuning_regression.csv。')
    text=f'''# 第三章仿真说明与验算

本说明独立于论文原Markdown。第一章之外的原文不重写；第二章公式仅作为第三章队列与容量的物理基础。当前笔记本没有3.4标题，本次实现3.1—3.3中的成本与公式（38）报价；不模拟市场出清和收益分配。

## 1. 实验规则与两类成本的含义

1. 根据预测和已有队列确定目标侧14—23时的统一接收比例。无迁移和不同迁移量分别求解；后续小时也允许减少接收，机会成本对这些小时的新增拒绝求和。源侧外部任务全部接收。
2. 在每条随机情景中保持该比例：例如预测到达100个且接收比例90%，实际到达110个时接收99个、拒绝11个。只能使用当前已揭示的实际到达量，不能提前查看未来样本。样本0—13时也随机，因此已有承诺队列在不同情景中可以不同。
3. 已接收任务按最早截止优先EDF处理，逾期继续排队；24时以后停止新增到达并处理到全部清空。迁移不重置任务年龄、不允许二次迁移。14时只迁出源侧原计划当小时处理的任务，迁出后不补处理其他源侧任务，保证真实负荷下降。
4. 无迁移基线与迁移方案使用完全相同的随机样本，比较恢复全过程逾期暴露。

**机会成本**：为承接迁移任务，主动少接本地业务造成的利润损失。公式（30）只计目标侧，源侧机会成本为0。

**风险成本**：按预测接收任务后，实际到达出现波动，导致已接收任务逾期的额外损失。预测可行并不等于随机情景零违约。

两种执行方式：当小时方式强制迁入任务14时优先执行；排队方式把迁入任务与本地任务一起按EDF处理，同截止时间时迁入任务优先。这一平局规则是实验规则，不是新论文公式。两方式使用相同接收优化、经济参数、源侧迁出选择、情景及容量档位；各自计算最优接收比例。

## 2. 公式勘误与已授权的补充

- （25）的最大容量引用应指向第二章（24）；原文引用（14）和缺失（23）只作勘误记录，不补造（23）。
- （31）编号重复：到达采样和逾期暴露分别在代码注释中写明用途。
- （32）采用等概率形式：η+Σζ/((1−θ)L)，不再额外乘π。η、ζ按每个年龄层分别设置。名义情景不进入随机风险平均。
- （33）无迁移与迁移方案按相同年龄层相减，联合体先合并两中心的暴露，再计算CVaR，逐年龄取正增量；不能先对两中心取正再相加。
- 接收策略补充：预测LP最大化统一接收比例ρ；批次在到达后d=0～4期间完成、所有已承诺任务不可撤销；固定迁移量，而非经济成本最小化调度。它用于定义可复现的运营策略，不声称是论文缺失的最优利润模型。
- 机会成本扩展为 g×Σ_{{h=14}}^{{23}}(a_rej,c−a_rej,base)，按名义预测计算。情景中实际拒绝也完整保存，但不再作为第二笔机会成本计费。
- 恢复期风险：H_e^(d)=Σ_{{h=14}}^{{清空}}[r_source,h,e^(d)+r_target,h,e^(d)]。对H逐年龄计算CVaR，然后按（33）求成本；这是“先累加暴露、后CVaR”，不是把逐小时CVaR相加，也不是把货币损失先加总后算一次CVaR。
- κ^(d)={p['risk_base']:g}×[1+{p['risk_age_growth']:g}(d−4)]，d≥4；代表这一逾期小时新增罚款。同一个任务从d=4进入d=5会继续收费，但不会在同一年龄重复登记。该无限递增简化模型未套用云SLA月度赔偿上限，不是实际合同赔偿预测。
- （34）（35）使用恢复期DCO总增量成本，除以源侧14时一小时服务的增量MW·h；因恢复期成本计入，报价不是仅14时的即时运营费。
- GO按已确定的统一计费对照：两方式都按14时迁移量α_v×S/Δt购买一小时备用。各执行时段假设采用相同的{applied_go}报价，但**相同阶梯曲线不意味着分时采购总费用相同**。实际执行时刻逐小时需求另导出，不能据本次费用证明真实跨时段采购已完全覆盖；第二章（20）的迁移时刻用电映射在排队方式下只作合同量映射，不当作实际瞬时功率。
- 报价使用公式（38），未使用（39）—（47）生成出清或收益数据。

## 3. 参数与来源

两条预测曲线与第二章图1一致，不放大；σ=0.1×24点总体标准差，源侧{result['sigma'][0]:.6f}、目标侧{result['sigma'][1]:.6f}。跨中心和跨小时独立属于简化假设。随机样本{p['sample_count']}条、种子{p['seed']}；负到达拒绝重采样{result['resampled_negative_count']}次，保留为非负截断正态，不是把负值设0。两侧低负荷小时的截断会使样本均值略高于原预测，原始数据和分位带保留，不强行修正均值。

主实验目标侧处理上限{p['processing_limits'][1]:g}等效任务/h，源侧{p['processing_limits'][0]:.6f}，其他物理映射沿用第二章。此容量是目标侧对本服务开放的有效算力压力工况，不是肇庆或欧珀实测设备上限。低能力工况100、120在预测已承诺队列上不可行，不能通过忽略这些任务来强行验收。

{refs}

以24 GB、1.8 CU/(GB显存·秒)、0.00011元/CU得GPU资源收入17.1072元/GPU小时；加100 W附属设备并取PUE1.3，设施功率325 W，再以假设利润率10%换算约5263.75元/MWh。这是原始经济参考量级。当前为检验低报价服务情景，机会利润独立设为{p['opportunity_profit_per_task']:g}元/等效任务，风险基值独立设为{p['risk_base']:g}元/(等效任务·逾期小时)；这两个新值不是从公开参考量级取整得到，也不声称已被实际任务利润或合同费率验证。**聚合任务仍按1 GB计是沿用算例映射，不代表一个真实1 GB作业必然耗电1 MWh；不能把该利润写成实测任务利润。** 服务器附属功耗、PUE、利润率及风险系数为明确标定假设。

`economic_calibration.csv`保存精确换算；`source_catalog.csv`保存来源句子、URL和网页快照哈希；动态SLA网页可能只保存页面壳，其核实的事实另列`verified_source_facts.csv`。源端和目的端迁移能耗各0.002 MWh/等效任务沿用第二章假设，因此总迁移成本=400×(0.002+0.002)×S=1.6S元，不能当作实测网络单位GB能耗。

1028笔记本`B_GO`原始三档价格为{original_go}元/(MW·h)，本次第三章采用{applied_go}元/(MW·h)，每档容量保持10 MW。新曲线是用户指定的算例覆盖参数；1028笔记本不修改，原值和采用值见`generator_curve_comparison.csv`。读取时静态解析，不执行出清笔记本。利润加价固定为{p['lambda_profit']:g}元/(MW·h)，当前占DCO与GO报价中位数的{100*result['profit_reference']['actual_fraction']:.3f}%，仅供参考；不要求精确等于10%，也不会自动改写用户设置。

## 4. 结果与读图

{figlist}

主实验140任务/h下，两种方式的机会成本与风险成本重合，必须保留这个结果。其原因是两种调度都可以把时段内批次安排到相同截止前处理，总的恢复期逾期暴露相同；迁入任务执行时刻仍可不同，见实际时序图。队列方式不保证所有工况都有严格经济收益。

在最大迁移量{s:g} GB处，主实验新增拒绝{last.additional_rejected:.6f}等效任务、机会成本{last.opportunity_cost:.6f}元、整体风险成本{last.risk_cost:.6f}元、迁移成本{last.migration_cost:.6f}元。DCO报价从{offers.lambda_dco.min():.6f}升至{offers.lambda_dco.max():.6f}元/(MW·h)，增幅{offers.lambda_dco.max()-offers.lambda_dco.min():.6f}，约{100*(offers.lambda_dco.max()/offers.lambda_dco.min()-1):.3f}%。新的展示目标是DCO至少{p['minimum_quote_increases']}次跳升，每次超过{p['quote_increase_tolerance']:g}元/(MW·h)，总相对升幅至少{100*p['minimum_quote_relative_rise']:g}%；不再要求绝对增加20元。报价图上排展示完整价格，下排按实际价格范围局部放大DCO阶梯，没有改变原始报价数值。

首档报价的成本构成：在累计报量{first_offer.lower_mw:g}—{first_offer.upper_mw:g} MW、服务{p['dt']:g}小时内，机会成本增加{first_right.opportunity_cost-first_left.opportunity_cost:.6f}元，风险成本增加{first_right.risk_cost-first_left.risk_cost:.6f}元，迁移成本增加{first_right.migration_cost-first_left.migration_cost:.6f}元。三者之和除以{first_energy:g} MW·h得到DCO报价{first_offer.lambda_dco:.6f}元/(MW·h)；再加GO报价{first_offer.lambda_go:.6f}和固定利润{first_offer.lambda_profit:.6f}得到联合报价{first_offer.lambda_joint:.6f}元/(MW·h)。机会成本占首档DCO总成本的{100*(first_right.opportunity_cost-first_left.opportunity_cost)/(first_right.dco_cost-first_left.dco_cost):.2f}%。14—23时统一接收比例变化作用于多个小时，新增拒绝量可能大于当小时迁移量；每等效任务利润和该接收规则均是实验假设，不能据此断言实际市场报价或增长幅度是否合理。

按申报备用容量绘制的阶梯报价图读取`offer_curve.csv`中的`lower_mw`和`upper_mw`作为档位边界，价格与按迁移量绘制的图完全相同。当前s={p['task_size_gb']:g} GB/等效任务、α_u={p['alpha'][0]:g} MW/(等效任务/h)、Δt={p['dt']:g} h，GB与MW的数值恰好相同；该数值关系来自当前参数，并非一般规律。

补充压力工况仅把目标侧上限改为{p['comparison_target_capacity']:g}，保持主实验经济系数和情景不变：{s:g} GB时当小时风险{stress.loc['immediate','risk_cost']:.6f}元，排队风险{stress.loc['queued','risk_cost']:.6f}元，减少{stress.loc['immediate','risk_cost']-stress.loc['queued','risk_cost']:.6f}元。主实验和补充对照都使用首代码块明确设置的能力与成本系数，候选扫描只提供参考，不自动切换实际工况。没有为了拉开曲线修改样本结果。

## 5. 可直接代入的验算

1. 机会成本：无迁移接收比例{base:.9f}，{s:g} GB接收比例{last.admission_ratio:.9f}；比例差乘14—23时名义到达量，再乘{p['opportunity_profit_per_task']:g}，得到{last.opportunity_cost:.6f}元。精确输入见`admission.csv`和`arrival_samples.npz`的forecast。
2. 迁移成本：400×0.002×{s:g} +400×0.002×{s:g}={last.migration_cost:.6f}元。
3. GO成本：最大迁移量{s:g} GB处，按采用的GO曲线逐档采购得到{last.generator_cost:.6f}元。实际增量档位和原始曲线对照见`generator_curve_comparison.csv`，不能继续套用旧160/180/200参数。
4. 风险成本：读取`recovery_exposure.csv`，先按sample、age合并两中心；100条、θ=0.9时取最坏10条的平均，分别对迁移和基线做此操作，再按年龄取正差并乘κ，汇总得到{last.risk_cost:.6f}元。不能把CVaR直接当90%分位数。正成本年龄层如下：

{active[['age','kappa','baseline_cvar','migrated_cvar','positive_increment','risk_cost']].to_markdown(index=False)}

5. DCO各档使用`offer_curve.csv`的报量边界，在`cost_scan.csv`查找相邻边界的dco_cost差，除以该档实际容量差ΔR及服务时长Δt；GO同样计算差额；再加固定{p['lambda_profit']:g}。当前10 MW档由两个相邻5 MW成本增量合并，因此报价为两部分按容量加权的平均值，不直接选取最后一个5 MW小档的价格，也不是从零开始的累计平均成本。
6. 公式（11）—（13）逐层：在`age_layers.csv`中，对d>0检查q=previous_remaining−migrated_out（源侧）或q=previous_remaining+migrated_in（目标侧），以及remaining=q−processed。d=0以accepted替代上一时段剩余。`previous_remaining`来自实际上一小时队列，独立于本小时q反推。

## 6. 文件与复用

- `src/ch3_simulation.py`提供`solve_admission`、`simulate_policy`、`compute_cvar`、`compute_offer_curve`，独立于绘图和文件写入。
- `hourly.csv`、`age_layers.csv`：全部扫描量、模式、随机情景的逐中心逐小时及逐层调度；零层作稀疏省略，所有非零流量和本小时到达层均保存。
- `nominal_hourly.csv`为对应预测调度；`formula_residuals.csv`为小时守恒/能力诊断，逐层公式残差在`age_layers.csv`。
- `recovery_exposure.csv`、`cvar_auxiliary.csv`、`risk_by_age.csv`可重算整体风险；`center_risk_diagnostics.csv`不是可加总分摊表。
- `generator_execution_diagnostic.csv`为逐小时迁入批次实际执行的均值和最坏需求，任务/h乘α_v即MW；固定14时合同成本另在`cost_scan.csv`。
- `comparison_pressure_*.csv`保存补充压力工况；`calibration_candidates.csv`保存完整候选诊断，不覆盖配置工况。
- `profit_reference.csv`仅记录固定利润加价的实际占比和10%参考值；`experiment_targets.csv`单列展示目标。未达报价目标时仍保留完整CSV、图表与说明。
- `arrival_samples.csv/.npz`、`parameters.json`、`run_manifest.json`保存输入、环境、来源哈希和完整运算设置。

## 7. 验收

计算与物理检查{int(calc.passed.sum())}/{len(calc)}项通过；实验展示目标{int(targets.passed.sum())}/{len(targets)}项通过，详见`acceptance.csv`。物理不可行或求解错误仍停止运行；展示目标未通过时输出诊断，不抛出利润匹配异常。当前未通过的展示目标：

{failed_targets.to_markdown(index=False) if not failed_targets.empty else "无。"}

{regression_note}

原始Markdown完整性和第二章回归在完整笔记本执行结束后另存`notebook_validation.json`。主实验没有预先强制两种方式的优劣，风险计算保留总体CVaR，不将中心独立CVaR相加。
'''
    path=out/'仿真说明与验算.md';path.write_text(text,encoding='utf-8')
    audit=pd.DataFrame([
        ('1—15','队列、带宽、功率、处理能力','沿用第二章已确认勘误；EDF和预测截止为实验规则'),
        ('18—22、25','源侧卸载/合同配套容量','排队实际功耗时刻另诊断'),
        ('27、28','成本求和/迁移能耗','正常执行电费不重复计入迁移费'),
        ('29、30','目标侧新增拒绝利润','扩展14—23时求和，源侧0'),
        ('31','预测+正态误差/重复编号逾期定义','误差尺度按总体标准差；暴露恢复期累计'),
        ('32','等概率CVaR','去掉额外π，Gurobi求解+独立尾部均值'),
        ('33','整体逐年龄CVaR正增量','两中心先合并；κ为逐小时罚款'),
        ('34—36','DCO相邻增量报价','不得对算出的价格后处理排序'),
        ('37、38','GO档位与联合报价','使用B_GO原曲线；固定利润常数'),
        ('39—47','未实现','不属于本次要求的出清或收益实验')],columns=['formula','implementation','note'])
    audit.to_csv(out/'formula_audit.csv',index=False)
    return path
