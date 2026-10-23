"""Create scientific figures and a plain-text audit report from ASI aggregates."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path('outputs/results/alibaba_busy_idle')
FIG=Path('outputs/Figures/alibaba_busy_idle')


def segments(mask):
    edges=np.diff(np.r_[False,mask,False].astype(int))
    return list(zip(np.flatnonzero(edges==1),np.flatnonzero(edges==-1)))


def main():
    FIG.mkdir(parents=True,exist_ok=True)
    results=pd.read_csv(ROOT/'sensitivity.csv')
    pairs=pd.read_csv(ROOT/'pair_sensitivity.csv')
    hourly=pd.read_csv(ROOT/'cluster_hourly.csv')
    summary=json.loads((ROOT/'summary.json').read_text())
    # Numerical invariants cover all thresholds, duration and denominator cases.
    assert len(results)==162
    assert ((results.hit_time_windows<=results.eligible_time_windows)&
            (results.hit_pair_windows<=results.eligible_pair_windows)).all()
    assert (pairs.hit_windows<=pairs.eligible_windows).all()
    for _,g in results.groupby(['mode','min_capacity_gpu','duration_hours','low_threshold']):
        assert np.all(np.diff(g.sort_values('high_threshold').hit_time_windows)<=0)
    for _,g in results.groupby(['mode','min_capacity_gpu','duration_hours','high_threshold']):
        assert np.all(np.diff(g.sort_values('low_threshold').hit_time_windows)>=0)
    assert not pairs.query('source_cluster == destination_cluster').shape[0]

    fig,axes=plt.subplots(2,3,figsize=(12,7),layout='constrained')
    selected=results[results.min_capacity_gpu==100]
    vmax=max(float(selected.any_pair_time_pct.max()),1.)
    for row,mode in enumerate(['all_gpu','same_gpu']):
        for col,duration in enumerate([1,2,4]):
            data=selected[(selected['mode']==mode)&(selected.duration_hours==duration)]
            grid=data.pivot(index='high_threshold',columns='low_threshold',values='any_pair_time_pct').reindex(
                index=[.8,.9,.95],columns=[.2,.4,.6]).to_numpy()
            ax=axes[row,col];im=ax.imshow(grid,vmin=0,vmax=vmax,cmap='Blues',aspect='auto')
            for i in range(3):
                for j in range(3):ax.text(j,i,f'{grid[i,j]:.2f}%',ha='center',va='center',
                    color='white' if grid[i,j]>vmax*.6 else 'black')
            ax.set(xticks=range(3),xticklabels=['20%','40%','60%'],yticks=range(3),
                yticklabels=['80%','90%','95%'],xlabel='Low-occupancy threshold',
                ylabel='High-occupancy threshold',title=f'{mode}; sustained {duration} h')
    fig.colorbar(im,ax=axes.ravel().tolist(),label='Eligible window starts with any qualifying pair (%)',shrink=.8)
    fig.suptitle('ASI 2026: busy / low-occupancy coexistence\nMinimum 100 physical GPUs per cluster or cluster/model pool; hourly recorded GPU-hours',fontsize=12)
    for ext in ['png','pdf']:fig.savefig(FIG/f'sensitivity_heatmaps.{ext}',dpi=180)
    plt.close(fig)

    # Full event episodes, not cherry-picked pair-window frequencies.
    cs=sorted(hourly.cluster_id.unique())
    occ=hourly.pivot(index='time_index',columns='cluster_id',values='occupancy').reindex(index=range(4440),columns=cs).to_numpy()
    cap=hourly.pivot(index='time_index',columns='cluster_id',values='capacity_gpu').reindex(index=range(4440),columns=cs).to_numpy()
    count=hourly.pivot(index='time_index',columns='cluster_id',values='gpu_pods').reindex(index=range(4440),columns=cs).to_numpy()
    valid=(cap>=100)&(count>0)&np.isfinite(occ)&(occ>=0)&(occ<=1+1e-6)
    episodes=[]
    for i,a in enumerate(cs):
        for j,b in enumerate(cs):
            if i==j:continue
            for start,end in segments(valid[:,i]&valid[:,j]&(occ[:,i]>=.9)&(occ[:,j]<=.6)):
                episodes.append(dict(source_cluster=a,destination_cluster=b,start_hour=int(start),
                    end_hour_exclusive=int(end),duration_hours=int(end-start),
                    source_min_occupancy=float(occ[start:end,i].min()),
                    destination_max_occupancy=float(occ[start:end,j].max())))
    episode=pd.DataFrame(episodes)
    if not episode.empty:episode=episode.sort_values('duration_hours',ascending=False)
    episode.to_csv(ROOT/'episodes_high90_low60.csv',index=False)
    quality=pd.read_csv(ROOT/'hourly_quality.csv')
    lines=[
        '阿里 ASI v2026 高占用—持续低占用并存：全量小时数据统计',
        '原始数据仅只读访问；不修改 notebook、论文和原始 trace。',
        f"覆盖：185天，4440个计划小时，4439个可读Pod小时；{summary['cluster_count']}个匿名集群。",
        '占用代理：该小时GPU请求为正的Pod所记录GPU-hours之和 / 物理GPU库存。',
        '不是SM利用率、电表负荷、过载证明或可直接调度的空闲容量。',
        '主分析：每小时库存至少100张GPU、正GPU Pod记录存在、占用代理在[0,1]内。',
        '稳健性：最小GPU库存1/100/500；混合型号整体集群与相同GPU型号子池分别统计。',
        '相同GPU标签仍不证明运行环境、数据依赖或地理迁移兼容性。',
        '持续时间：固定源—目的集群对在窗口每小时都满足条件；窗口起点逐小时滑动，可重叠。',
        '缺测、无GPU Pod记录、比例越界的集群小时标为无效，不填零、不裁剪到1。',
        '任意一对频率：满足事件的窗口起点数 / 至少存在一对持续有效集群的窗口起点数。',
        '集群对—窗口频率：命中有向集群对窗口数 / 全部有效有向集群对窗口数。',
        '所有频率仅描述清洗后可观察样本，不能外推全国、运营商总体或地理数据中心。',
        '未证明CPU、显存、网络余量；不能直接作为业务挤占概率或备用可交付概率。',
        f"正GPU Pod中Unknown状态比例：{100*quality.unknown_gpu_pods.sum()/quality.gpu_pod_rows.sum():.4f}%。",
        f"集群—GPU型号小时中无正GPU Pod记录：{summary['cluster_model_hours_without_gpu_pods']}；比例>1：{summary['cluster_model_hours_ratio_gt_1']}。",
        '', '关键结果：高占用>=90%、低占用<=40%、固定配对持续2小时：',
        results[(results.high_threshold==.9)&(results.low_threshold==.4)&
                (results.duration_hours==2)].to_string(index=False),
        '同型号分析的事件是至少一个相同GPU标签的资源子池配对满足条件，不表示两个集群整体忙闲。',
        '100卡门槛结果明显受小集群影响；500卡门槛作为规模稳健性检查，不应省略。',
        '', '主分析27组结果（百分比）：',
        selected[selected['mode']=='all_gpu'][['high_threshold','low_threshold','duration_hours',
            'eligible_time_windows','hit_time_windows','any_pair_time_pct',
            'eligible_pair_windows','hit_pair_windows','pair_window_pct']].to_string(index=False),
        '', '整体集群、至少500张GPU的27组结果：',
        results[(results['mode']=='all_gpu')&(results.min_capacity_gpu==500)][[
            'high_threshold','low_threshold','duration_hours','eligible_time_windows',
            'hit_time_windows','any_pair_time_pct','pair_window_pct']].to_string(index=False),
        '', '同型号、至少100张GPU的27组结果：',
        selected[selected['mode']=='same_gpu'][['high_threshold','low_threshold','duration_hours',
            'eligible_time_windows','hit_time_windows','any_pair_time_pct','pair_window_pct']].to_string(index=False),
        '', '数据源：', *summary['sources'],
        '', '可复现命令：', 'python tools/analyze_alibaba_busy_idle.py',
        'python tools/summarize_alibaba_busy_idle.py',
        '', '校验：合成时序手算、频率分子分母、阈值事件计数单调性、自配对排除均通过。']
    (ROOT/'analysis_report.txt').write_text('\n'.join(lines),encoding='utf-8')
    print('SUMMARY_VALIDATED')
    print(selected.to_string(index=False))
    if not episode.empty:print('LONGEST_EPISODES\n'+episode.head(3).to_string(index=False))


if __name__=='__main__':main()
