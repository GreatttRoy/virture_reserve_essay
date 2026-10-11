"""CSV-driven figure for audited endogenous S1 DR against fixed-load S0."""
import argparse
import json

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .common import FIGURES, RESULTS, ROOT, Progress, sha256, write_csv


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--run-id', default='S1_eventonly_120s')
    args = parser.parse_args()
    tag = args.run_id
    progress = Progress(4, f'{tag}内生DR对照图')
    audit_path = RESULTS / f'{tag}_independent_audit.json'
    status_path = RESULTS / f'{tag}_status.json'
    trajectory_path = RESULTS / f'{tag}_DR_trajectory.csv'
    s0_path = RESULTS / 'baseline_calibration_status.json'
    pool_path = RESULTS / 'DR_pool_metrics.csv'
    settings_path = ROOT / 'code_ch6/market_research_settings.json'
    audit = json.loads(audit_path.read_text(encoding='utf-8'))
    status = json.loads(status_path.read_text(encoding='utf-8'))
    s0 = json.loads(s0_path.read_text(encoding='utf-8'))
    if audit['status'] != 'PASS' or not status['exports_complete'] or status['SCED_status'] != 2:
        raise RuntimeError('Audited and complete SCUC/SCED required for S1 figure')
    settings = json.loads(settings_path.read_text(encoding='utf-8'))
    trajectory = pd.read_csv(trajectory_path)
    independent = pd.read_csv(pool_path).set_index('consortium')
    progress.step('读取通过审计的S1轨迹、结算与S0同输入基线')
    nominal = trajectory[trajectory['sample'].eq(0)]
    period = nominal.groupby('t')[['DR_down_MW', 'DR_up_MW']].sum().reindex(range(96)).fillna(0)
    names = sorted(nominal.consortium.unique())
    by_pool = nominal[nominal.t.isin(settings['DR_paid_periods'])].groupby('consortium').DR_down_MW.sum() * .25
    paid = by_pool * settings['DR_down_price_CNY_MWh']
    s0_cost = s0['SCED_objective_CNY']
    s1_system = status['energy_and_reserve_objective_CNY']
    s1_dr = status['DR_compensation_CNY']
    s1_joint = status['SCED_objective_CNY']
    if abs(s1_system+s1_dr-s1_joint) > 1e-5 or abs(sum(paid)-s1_dr) > 1e-5:
        raise RuntimeError('S1 objective or DR compensation does not reconcile')
    rows = [dict(kind='system',name='S0_fixed_load',value_CNY=s0_cost,unit='CNY'),
            dict(kind='system',name='S1_energy_reserve',value_CNY=s1_system,unit='CNY'),
            dict(kind='system',name='S1_DR_compensation',value_CNY=s1_dr,unit='CNY'),
            dict(kind='system',name='S1_joint_total',value_CNY=s1_joint,unit='CNY'),
            dict(kind='difference',name='S0_minus_S1_joint',value_CNY=s0_cost-s1_joint,unit='CNY')]
    for name in names:
        rows.extend([dict(kind='pool',name=f'{name}_endogenous_S1_DR',value_CNY=float(paid[name]),unit='CNY'),
                     dict(kind='pool',name=f'{name}_independent_DR_outside_option',
                          value_CNY=float(independent.loc[name,'income_nominal_CNY']),unit='CNY')])
    table = RESULTS / f'{tag}_figure_metrics.csv'
    write_csv(table, rows)
    progress.step(f'逐项对账：S0减S1联合目标{s0_cost-s1_joint:.2f}元')

    plt.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'PingFang SC', 'DejaVu Sans']
    plt.rcParams['axes.unicode_minus'] = False
    fig, axes = plt.subplots(1, 3, figsize=(14.7, 4.9), gridspec_kw={'width_ratios':[1.2,1,1.05]})
    hours = period.index.to_numpy()*.25
    axes[0].bar(hours, period.DR_down_MW, width=.23, color='#19647e', label='下调')
    axes[0].bar(hours, -period.DR_up_MW, width=.23, color='#d98731', label='任务前移/后置')
    axes[0].axvspan(10, 12, color='#f6d9a8', alpha=.4, label='付费DR时窗')
    axes[0].axhline(0, color='#8997a3', lw=.8)
    axes[0].set(xlim=(0,24), xlabel='时间 / h', ylabel='名义样本功率 / MW',
                title='下调仅发生在付费时窗')
    axes[0].legend(frameon=False, fontsize=8, loc='upper right')
    axes[0].text(.02,.04,f'事件下调 {audit["paid_DR_down_MWh"]:.2f} MWh\n全时段电量平衡',
                 transform=axes[0].transAxes, fontsize=9, color='#344654')
    delta_energy=(s1_system-s0_cost)/1000
    delta_dr=s1_dr/1000
    delta_total=(s1_joint-s0_cost)/1000
    bars=axes[1].bar(['电能量+备用','DR补偿','合计'],[delta_energy,delta_dr,delta_total],
                     color=['#19647e','#d98731','#516a7a'])
    axes[1].axhline(0,color='#8997a3',lw=.8)
    for bar in bars:
        height=bar.get_height()
        axes[1].annotate(f'{height:+.2f}',(bar.get_x()+bar.get_width()/2,height),
                         xytext=(0,3),textcoords='offset points',
                         ha='center',fontsize=9)
    axes[1].set(ylabel='S1 相对 S0 的目标差 / 千元',title='为何联合采购目标下降？')
    axes[1].tick_params(axis='x',labelsize=8)
    x=np.arange(len(names));width=.35
    axes[2].bar(x-width/2,[paid[n] for n in names],width,color='#19647e',label='内生S1实际补偿')
    axes[2].bar(x+width/2,[independent.loc[n,'income_nominal_CNY'] for n in names],width,
                color='#b9c2c9',label='独立DR资源池外部选择')
    axes[2].set_xticks(x,names)
    axes[2].set(ylabel='名义DR收入 / 元',title='各数据中心资源池收入')
    axes[2].legend(frameon=False,fontsize=8,loc='upper right')
    axes[2].tick_params(axis='x',labelsize=8)
    for ax in axes:
        ax.grid(axis='y',color='#dbe3e9',lw=.8)
        ax.set_axisbelow(True)
        ax.spines[['top','right']].set_visible(False)
    fig.suptitle('统一市场内生S1：数据中心需求响应如何影响采购目标？',fontsize=13)
    fig.text(.5,.017,'96个15 min时段、21个任务样本；S1目标含DR补偿。独立DR资源池收入是另一种优化口径，不与S1系统目标直接相加。',
             ha='center',fontsize=8.5,color='#465765')
    fig.tight_layout(rect=(0,.055,1,.94))
    FIGURES.mkdir(parents=True,exist_ok=True)
    name=f'{tag}_market_result'
    fig.savefig(FIGURES/f'{name}.png',dpi=180)
    fig.savefig(FIGURES/f'{name}.pdf')
    plt.close(fig)
    progress.step('保存三面板PNG/PDF；差额与外部选择分别标注')
    sources=[status_path,audit_path,trajectory_path,s0_path,pool_path,settings_path,table]
    manifest=FIGURES/f'{name}_manifest.csv'
    write_csv(manifest,[dict(path=str(path.relative_to(ROOT)),sha256=sha256(path)) for path in sources])
    progress.step('保存图表来源SHA256清单')


if __name__=='__main__':
    main()
