"""CSV-driven S0 baseline versus fixed-plan S1 DR network check."""
import hashlib
import json

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .common import FIGURES, RESULTS, Progress, write_csv


def main():
    progress=Progress(5,'S0与固定DR轨迹网络对照图')
    s0_path=RESULTS/'baseline_calibration_status.json'
    s1_path=RESULTS/'DR_network_status.json'
    s0=json.loads(s0_path.read_text(encoding='utf-8'))
    s1=json.loads(s1_path.read_text(encoding='utf-8'))
    for name,status in [('S0',s0),('S1 fixed DR',s1)]:
        if status.get('gurobi_status')!=2 or status.get('status')!='CALIBRATION_FEASIBLE':
            raise RuntimeError(f'{name}: network solve is not optimal')
        if status.get('periods')!=96 or status.get('task_samples')!=21:
            raise RuntimeError(f'{name}: horizon/sample mismatch')
    for key in ('ramp_multiplier','line_cut_limit_MW','other_line_limit_MW'):
        if s0[key]!=s1[key]:raise RuntimeError(f'S0/S1 network input mismatch: {key}')
    progress.step('两组求解状态、96时段、21样本及线路/爬坡参数一致')
    sources=[s0_path,s1_path,RESULTS/'DR_pool_metrics.csv',RESULTS/'DR_pool_trajectory.csv',
             RESULTS/'task_samples.csv',RESULTS/'centers.csv',
             RESULTS/'baseline_calibration_dispatch.csv',RESULTS/'DR_network_dispatch.csv']
    pools=pd.read_csv(RESULTS/'DR_pool_metrics.csv').sort_values('consortium')
    dr=pd.read_csv(RESULTS/'DR_pool_trajectory.csv')
    tasks=pd.read_csv(RESULTS/'task_samples.csv')
    center_meta=pd.read_csv(RESULTS/'centers.csv')
    centers=center_meta[['center','alpha_MWh_per_task','fixed_power_MW']]
    if len(pools)!=3 or set(pools.consortium)!=set(center_meta.consortium):
        raise RuntimeError('DR pool count mismatch')
    nominal=dr[dr['sample']==0].copy()
    nominal=nominal.merge(tasks[tasks['sample']==0][['center','t','baseline_rate_tasks_per_h']],
                          on=['center','t'],validate='one_to_one')
    nominal=nominal.merge(centers,on='center',validate='many_to_one')
    nominal['baseline_power_MW']=nominal.baseline_rate_tasks_per_h*nominal.alpha_MWh_per_task+nominal.fixed_power_MW
    if len(nominal)!=len(centers)*96:raise RuntimeError('Missing nominal DR trajectory rows')
    total=nominal.groupby('t')[['baseline_power_MW','power_MW']].sum()
    down=nominal.groupby('consortium').DR_down_MW.sum()*.25
    up=nominal.groupby('consortium').DR_up_MW.sum()*.25
    if max(abs(down-up))>1e-5:raise RuntimeError('DR down/rebound energy mismatch')
    income=pools.set_index('consortium').income_nominal_CNY
    if abs(float(income.sum())-float(down.sum()*pools.compensation_CNY_MWh.iloc[0]))>1e-4:
        raise RuntimeError('DR pool income does not match paid down energy')
    progress.step('名义样本削减与回补能量平衡，补偿金额复算一致')
    procurement_delta=s1['objective_CNY']-s0['objective_CNY']
    data=[]
    for name in pools.consortium:
        data.append(dict(row_type='DR_pool',name=name,down_MWh=float(down[name]),up_MWh=float(up[name]),
                         income_CNY=float(income[name]),network_procurement_delta_CNY=np.nan,
                         caveat='Pool optimum fixed before network check'))
    data.append(dict(row_type='network_comparison',name='S1_fixed_DR_minus_S0',down_MWh=float(down.sum()),
                     up_MWh=float(up.sum()),income_CNY=float(income.sum()),
                     network_procurement_delta_CNY=float(procurement_delta),
                     caveat='S0 and S1 MIP procurement objectives; external DR payment is separate'))
    metrics=RESULTS/'S0_S1_DR_network_metrics.csv'
    write_csv(metrics,data)
    metrics.write_bytes(metrics.read_bytes().replace(b'\r\n',b'\n'))
    progress.step(f'采购目标差额 {procurement_delta:.2f} 元，外部DR补偿 {income.sum():.2f} 元分别记录')
    plt.rcParams['font.sans-serif']=['Arial Unicode MS','PingFang SC','DejaVu Sans']
    plt.rcParams['axes.unicode_minus']=False
    fig,axs=plt.subplots(2,2,figsize=(11,8.2))
    axes=axs.ravel();window=total.loc[32:63]
    hour=window.index.to_numpy()*.25
    axes[0].plot(hour,window.baseline_power_MW,color='#6c7880',lw=1.7,label='S0固定负荷')
    axes[0].plot(hour,window.power_MW,color='#19647e',lw=1.8,label='S1固定DR轨迹')
    axes[0].axvspan(10,12,color='#f6d9a8',alpha=.5,label='付费DR时窗')
    axes[0].set(title='调节时窗及回补的总数据中心负荷',xlabel='时间 / h',ylabel='功率 / MW')
    axes[0].legend(frameon=False,fontsize=8)
    names=pools.consortium.tolist();x=np.arange(len(names));w=.36
    axes[1].bar(x-w/2,[down[n] for n in names],width=w,color='#19647e',label='下调')
    axes[1].bar(x+w/2,[up[n] for n in names],width=w,color='#d98731',label='前移/回补')
    axes[1].set(title='各资源池下调与时移电量',ylabel='电量 / MWh')
    axes[1].set_xticks(x,names)
    axes[1].legend(loc='upper center',bbox_to_anchor=(.5,-.12),ncol=2,frameon=False)
    bars=axes[2].bar(names,[income[n] for n in names],color='#19647e')
    for bar in bars:
        axes[2].annotate(f'{bar.get_height():.0f}',(bar.get_x()+bar.get_width()/2,bar.get_height()),
                         xytext=(0,4),textcoords='offset points',ha='center',fontsize=9)
    axes[2].set(title='数据中心资源池的名义DR补偿',ylabel='收入 / 元',ylim=(0,max(income)*1.2))
    bars=axes[3].bar(['采购目标变化','外部DR补偿'],[procurement_delta,income.sum()],
                     color=['#19647e','#d98731'])
    for bar in bars:
        axes[3].annotate(f'{bar.get_height():.0f}',(bar.get_x()+bar.get_width()/2,bar.get_height()),
                         xytext=(0,4),textcoords='offset points',ha='center',fontsize=9)
    axes[3].set(title='两个不同的费用口径',ylabel='元',ylim=(0,max(procurement_delta,income.sum())*1.2))
    for ax in axes:
        ax.grid(axis='y',color='#dbe3e9');ax.set_axisbelow(True)
        ax.spines[['top','right']].set_visible(False)
    fig.suptitle('固定DR轨迹接入电网后，负荷和费用发生什么变化？',fontsize=13)
    fig.text(.05,.01,'S1是先独立优化DR资源池、再固定轨迹进行网络校核；采购目标与外部补偿分列，不能直接解释为社会净成本。',
             fontsize=9,color='#465765')
    fig.tight_layout(rect=(0,.05,1,.94))
    FIGURES.mkdir(parents=True,exist_ok=True)
    name='S0_S1_DR_network_check'
    fig.savefig(FIGURES/f'{name}.png',dpi=180)
    fig.savefig(FIGURES/f'{name}.pdf')
    plt.close(fig)
    progress.step('保存四面板图和PDF')
    manifest=[]
    for path in [metrics,*sources]:
        raw=path.read_bytes().replace(b'\r\n',b'\n')
        manifest.append(dict(path=str(path.relative_to(RESULTS.parents[2])),
                             sha256_lf=hashlib.sha256(raw).hexdigest()))
    path=FIGURES/f'{name}_manifest.csv'
    write_csv(path,manifest)
    path.write_bytes(path.read_bytes().replace(b'\r\n',b'\n'))
    progress.step('核对图表来源并保存SHA256清单')


if __name__=='__main__':main()
