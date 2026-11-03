"""同一鲁棒联合出清结果的九个偏差代表点与场景说明。"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch


def plot_positive_upper_transfer(data,frames,out,style):
    """保持图1原柱状图样式，两个方案统一采用区域1正偏差上限、区域2负偏差下限。"""
    out=Path(out);ties=['5-6','7-9','4-9'];rows=[];line_rows=[]
    for scheme in ('S1','S2'):
        sc=frames['scenarios'];matches=sc[(sc.scheme==scheme)
            & np.isclose(sc.error1_mw,data['intervals'][1][1])
            & np.isclose(sc.error2_mw,data['intervals'][2][0])]
        if len(matches)!=1:raise ValueError(f'{scheme}没有唯一的区域1正偏差上限、区域2负偏差下限场景')
        row=matches.iloc[0];rows.append(row)
        table=frames['scenario_lines'].query('scheme==@scheme and scenario==@row.scenario and line in @ties')
        if len(table)!=3:raise ValueError('所选偏差场景缺少联络线潮流')
        line_rows.append(table)
    section=pd.DataFrame(rows).set_index('scheme');lines=pd.concat(line_rows,ignore_index=True)
    if not np.allclose(section.base_tie_mw+section.reserve_increment_mw,section.actual_tie_mw,atol=1e-6):
        raise AssertionError('所选偏差场景断面分解不平衡')
    section.reset_index().to_csv(out/'figure_1_selected_scenario_section.csv',index=False)
    lines.to_csv(out/'figure_1_selected_scenario_ties.csv',index=False)
    fig,axes=plt.subplots(1,2,figsize=style['transfer_size'],layout='constrained')
    x=np.arange(3);w=.18
    for j,(s,col) in enumerate([('S1',style['dark']),('S2',style['bright'])]):
        t=lines.query('scheme==@s').set_index('line').loc[ties]
        axes[0].bar(x+(2*j-1.5)*w,t.base_flow_mw,width=w,color=col,alpha=.45,label=f'{s}基准能量')
        axes[0].bar(x+(2*j-.5)*w,t.flow_mw,width=w,color=col,label=f'{s}偏差调用后')
    for i,label in enumerate(ties):
        lo,hi=data['config']['line_bounds_mw'][label]
        axes[0].hlines([lo,hi],i-.45,i+.45,colors='#CC3311',linestyles='--',label='容量上下限' if i==0 else None)
    axes[0].set(xticks=x,xticklabels=ties,xlabel='联络线（区域1→区域2）',ylabel='有功潮流 / MW',
                title='区域1正偏差上限，区域2负偏差下限')
    axes[0].legend(fontsize=8,ncol=2);axes[0].grid(axis='y',alpha=.2)
    actual_values=[]
    for i,(s,col) in enumerate([('S1',style['dark']),('S2',style['bright'])]):
        row=section.loc[s];base=float(row.base_tie_mw);inc=float(row.reserve_increment_mw);actual=float(row.actual_tie_mw)
        axes[1].bar(i,base,color=col,width=.55,alpha=.45,label='基准能量' if i==0 else None)
        axes[1].bar(i,inc,bottom=base,color=col,width=.55,hatch='///',label='备用响应净增量' if i==0 else None)
        axes[1].scatter(i,actual,color='black',s=22,zorder=4,label='调用后净输送' if i==0 else None)
        axes[1].annotate(f'{base:.2f} − {abs(inc):.2f} = {actual:.2f}' if inc<0 else f'{base:.2f} + {inc:.2f} = {actual:.2f}',
                         (i,max(base,actual)),xytext=(0,8),textcoords='offset points',ha='center',fontsize=9)
        actual_values.extend([base,actual,0.])
    lower=min(actual_values);upper=max(actual_values);pad=max(3.,(upper-lower)*.3)
    axes[1].set(xticks=[0,1],xticklabels=['方案1','方案2'],ylabel='断面净输送 / MW',
                title='断面传输功率分解图',ylim=(min(0.,lower-pad*.2),upper+pad))
    axes[1].axhline(0,color='#777777',lw=.7);axes[1].legend(fontsize=8);axes[1].grid(axis='y',alpha=.2)
    return fig


def plot_transfer_all_scenarios(data,frames,out,style):
    """展示同一解的九个偏差点；每个断面增量均与同一场景相加。"""
    out=Path(out);ties=['5-6','7-9','4-9'];sc=frames['scenarios'].copy()
    lines=frames['scenario_lines'].query('line in @ties').copy()
    sc=sc.sort_values(['scheme','scenario']);lines=lines.sort_values(['scheme','line','scenario'])
    if len(sc)!=18 or len(lines)!=54 or sc.groupby('scheme').scenario.nunique().to_dict()!={'S1':9,'S2':9}:
        raise ValueError('图1需要两个方案各9个偏差代表点和三条联络线')
    if not np.allclose(sc.base_tie_mw+sc.reserve_increment_mw,sc.actual_tie_mw,atol=1e-6):
        raise AssertionError('同场景的基准与响应增量不能重构断面潮流')
    lines=lines.merge(sc[['scheme','scenario','error1_mw','error2_mw']],on=['scheme','scenario'],validate='many_to_one')
    lines['at_lower']=(lines.flow_mw-lines.lower_mw).abs()<=data['config']['feasibility_tolerance']
    lines['at_upper']=(lines.flow_mw-lines.upper_mw).abs()<=data['config']['feasibility_tolerance']
    lines.to_csv(out/'figure_1_tie_scenarios.csv',index=False)
    sc.to_csv(out/'figure_1_section_scenarios.csv',index=False)
    fig,axes=plt.subplots(1,2,figsize=style.get('all_scenarios_transfer_size',(19,6.8)),layout='constrained')
    colors={'S1':style['dark'],'S2':style['bright']};markers={'S1':'o','S2':'s'}
    x=np.arange(3)
    for j,scheme in enumerate(('S1','S2')):
        for i,line in enumerate(ties):
            t=lines.query('scheme==@scheme and line==@line').sort_values('scenario')
            offsets=np.linspace(-.105,.105,len(t));positions=x[i]+(-.18 if j==0 else .18)+offsets
            axes[0].scatter(positions,t.flow_mw,c=colors[scheme],marker=markers[scheme],s=42,alpha=.8,zorder=3)
            active=t.at_lower|t.at_upper
            if active.any():
                axes[0].scatter(positions[active],t.loc[active,'flow_mw'],facecolors='none',edgecolors='#CC3311',s=115,linewidths=1.5,zorder=4)
                for pos,row in zip(positions[active],t.loc[active].itertuples()):
                    sign=lambda v:'−' if v < -1e-8 else ('+' if v > 1e-8 else '0')
                    axes[0].annotate(f'{sign(row.error1_mw)}/{sign(row.error2_mw)}',(pos,row.flow_mw),
                        xytext=(7,-14 if row.flow_mw<0 else 7),textcoords='offset points',fontsize=8,color='#B52D17')
            axes[0].scatter(x[i]+(-.18 if j==0 else .18),t.base_flow_mw.iloc[0],marker='D',s=48,
                            color=colors[scheme],edgecolor='black',linewidth=.7,zorder=5)
    for i,line in enumerate(ties):
        lo,hi=data['config']['line_bounds_mw'][line]
        axes[0].hlines([lo,hi],i-.46,i+.46,color='#CC3311',linestyles='--',linewidth=1.4)
    axes[0].axhline(0,color='#777777',lw=.7);axes[0].grid(axis='y',alpha=.2)
    axes[0].set(xticks=x,xticklabels=ties,xlabel='联络线（区域1→区域2）；标注为区域1/区域2偏差符号',ylabel='有功潮流 / MW',title='同一联合出清：九偏差组合的线路潮流')
    legend=[Line2D([0],[0],marker=markers[s],color='none',markerfacecolor=colors[s],markeredgecolor=colors[s],label=f'{s}调用后') for s in ('S1','S2')]
    legend += [Line2D([0],[0],marker='D',color='none',markerfacecolor='#bbbbbb',markeredgecolor='black',label='基准潮流'),
               Line2D([0],[0],marker='o',color='none',markerfacecolor='none',markeredgecolor='#CC3311',markersize=9,label='场景潮流达到限额'),
               Line2D([0],[0],color='#CC3311',linestyle='--',label='线路上下限')]
    axes[0].legend(handles=legend,fontsize=8,ncol=2,loc='best')
    # 逐个场景比较两个方案：不同场景的极值绝不混加。
    center=np.arange(9);barw=.34
    for j,scheme in enumerate(('S1','S2')):
        tab=sc.query('scheme==@scheme').set_index('scenario').loc[range(9)]
        pos=center+(j-.5)*barw;base=tab.base_tie_mw.to_numpy();inc=tab.reserve_increment_mw.to_numpy()
        axes[1].bar(pos,base,width=barw,color=colors[scheme],alpha=.34,edgecolor=colors[scheme],linewidth=.6)
        axes[1].bar(pos,inc,width=barw,bottom=base,color=colors[scheme],alpha=.9,hatch='///',edgecolor=colors[scheme],linewidth=.4)
        axes[1].scatter(pos,tab.actual_tie_mw.to_numpy(),color='black',s=12,zorder=4)
    def symbol(v):return '−' if v < -1e-8 else ('+' if v > 1e-8 else '0')
    labels=[f'{symbol(row.error1_mw)}/{symbol(row.error2_mw)}' for row in sc.query('scheme=="S1"').itertuples()]
    axes[1].set(xticks=center,xticklabels=labels,xlabel='区域1偏差 / 区域2偏差（−下限，0零偏差，+上限）',
                ylabel='断面净输送 / MW',title='九偏差组合：基准功率与响应增量')
    axes[1].axhline(0,color='#777777',lw=.7);axes[1].grid(axis='y',alpha=.2)
    handles=[Patch(facecolor=colors[s],label=s) for s in ('S1','S2')]+[
        Patch(facecolor='#999999',alpha=.34,label='基准净输送'),Patch(facecolor='#999999',hatch='///',label='调用潮流增量'),
        Line2D([0],[0],marker='o',color='black',linestyle='',label='调用后净输送')]
    axes[1].legend(handles=handles,fontsize=8,ncol=2,loc='upper right')
    return fig


def write_scenario_guide(data,frames,out):
    out=Path(out);sc=frames['scenarios'].query('scheme=="S1"').sort_values('scenario')
    labels=[]
    for row in sc.itertuples():
        labels.append(dict(场景=int(row.scenario),区域1偏差_MW=float(row.error1_mw),区域2偏差_MW=float(row.error2_mw)))
    tab=pd.DataFrame(labels);tab.to_csv(out/'figure_scenario_values.csv',index=False)
    rows=[
        ('图1(a)','同一鲁棒联合出清结果；S1/S2均采用区域1风电正偏差上限、区域2风电负偏差下限（场景6），对比基准与调用后的线路潮流。'),
        ('图1(b)','同一区域1正偏差上限、区域2负偏差下限场景下，对比S1/S2的基准断面净输送、备用响应导致的潮流增量和调用后净输送。'),
        ('补充图（九场景）','同一鲁棒联合出清结果；九个偏差代表点的线路潮流与断面分解，红圈表示该具体场景潮流达到限额。'),
        ('图2(a)/(b)','分别为S1/S2同一联合出清得到的五节点能量边际价格；价格同时包含全部适用的基准、鲁棒线路及断面约束对偶贡献，不是九个场景分别计算的价格。'),
        ('图3(a)/(b)','分别为S1/S2同一联合出清中的原始火电报价、基准出力中标、预测风电和负荷及节点价格。'),
        ('图4(a)—(h)','分别展示S1/S2正负备用报价、容量中标、服务区域分配与需求对偶价格；是对全部偏差区间可行的事前容量采购，不是某个场景的实际调用量。'),
        ('图5(a)—(c)','同一联合出清的区域（按资源所在地）和全系统调度报价成本，含基准电能量及中标备用容量成本。'),
        ('图6(a)/(b)','分别为同一S1/S2鲁棒出清问题的Benders上下界迭代，并非某个风电偏差场景单独求解。'),
        ('图7(a)—(c)','S1为需求响应任务模型；S2为同一鲁棒出清结果的虚拟备用容量结算、DCO分成与成本。任务不确定性使用第二、三章的100个任务到达样本；不是某个风电偏差点的调用能量结算。'),
        ('图8(a)—(c)','同一S1/S2联合出清报价成本与S1扣除DR净收益的对照；不是单一风电偏差点的实际调用成本。')]
    table=pd.DataFrame(rows,columns=['图件','场景及口径']);table.to_csv(out/'figure_scenario_guide.csv',index=False)
    text='''# 图件场景与口径说明

图1—6及图8均来自同一组事前鲁棒联合出清结果，优化覆盖配置的连续风电偏差区间。主图1统一展示“区域1正偏差上限、区域2负偏差下限”的场景6；九个代表点保留为独立补充图。图2价格是该联合问题的边际价格，不是场景6或九个场景分别出清得到的价格。图1(b)的基准及响应增量来自同一个场景，未将不同点的线路极值相加。

各场景风电偏差（MW）：

'''+tab.to_markdown(index=False,floatfmt='.4f')+'\n\n'+table.to_markdown(index=False)+'''

九场景补充图中的红圈只表示该具体场景潮流达到线路限额；经济阻塞应结合约束影子价格判断，不能只凭到达边界判定。主图1(b)斜线为断面实际潮流相对基准的变化，并不等同于跨区采购的备用容量；正值为沿区域1→区域2方向增加，负值为减少。该混合偏差场景同时涉及正、负备用响应。
'''
    (out/'图件场景说明.md').write_text(text)
    return text
