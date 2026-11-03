"""第二章图件及独立说明；绘图参数集中在本文件入口附近。"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib import font_manager
from .subplot_labels import label_subplots


def plot_results(result, label_panels=False):
    # 所有绘图参数集中于此；不参与优化和任务计算。
    style = dict(font_candidates=["PingFang HK", "Arial Unicode MS", "Heiti TC", "DejaVu Sans"],
        font_size=11, dpi=180, source_color="#ED9828", target_color="#25476B",
        age_colors=["#F9D976", "#F4A261", "#E76F51", "#58B4AE", "#6278BC", "#7C356A"],
        flow_colors={"external_arrivals":"#3879B5", "processed":"#53A16B", "migrated_out":"#E89136",
                     "migrated_in":"#9871AF", "remaining":"#89949C", "overdue_backlog":"#CC4F4F"},
        bar_width=.36, baseline_size=(15,8), line_width=2.0, marker_size=4,
        flow_size=(16,8), flow_window_radius=3, overload_flow_hours=(13,19),
        stack_size=(17,8), scan_size=(10,5), heat_size=(10,8),
        cmap="YlOrRd", formats=("png","pdf"), tick_step=1)
    fonts = {f.name for f in font_manager.fontManager.ttflist}
    plt.rcParams.update({"font.family":next(f for f in style["font_candidates"] if f in fonts),
                         "font.size":style["font_size"], "axes.unicode_minus":False})
    out = result["output_dir"]
    generated = []
    def save(fig, stem):
        # 规范4.8：按笔记本自上而下的实际输出顺序连续编号。
        number = len(generated) // len(style["formats"]) + 1
        if label_panels:label_subplots(fig)
        fig.tight_layout(rect=(0, 0.035, 1, 1))
        fig.text(0.5, 0.008, f"图 {number}", ha="center", va="bottom", fontsize=style["font_size"])
        for ext in style["formats"]:
            path = out/f"{stem}.{ext}"
            fig.savefig(path,dpi=style["dpi"],bbox_inches="tight")
            generated.append(path)
        plt.close(fig)
    labels = {"source":"迁出侧·肇庆", "target":"迁入侧·欧珀"}
    modes = {"immediate":"当小时处理容量", "queued":"允许排队的公式容量"}
    # 输入电量按式（7）反推到达任务量；功率为原始小时电量除以Δt。
    # 此处展示输入基线，实际调度功率可能因处理、排队和迁移而不同。
    fig, axes = plt.subplots(2,1,figsize=style["baseline_size"],sharex=True)
    hours = np.arange(result["parameters"]["arrival_hours"])
    for center,color,linestyle in [("source",style["source_color"],"-"),
                                   ("target",style["target_color"],"--")]:
        f = result["inputs"].query("center == @center").set_index("hour").reindex(hours)
        if f[["arrivals","power_mw"]].isna().any().any():
            raise ValueError("输入基线缺少小时数据")
        for ax,column in zip(axes,("arrivals","power_mw")):
            ax.plot(hours,f[column],label={"source":"数据中心 2", "target":"数据中心 1"}[center],color=color,linestyle=linestyle,
                    marker="o",linewidth=style["line_width"],markersize=style["marker_size"])
    axes[0].set_ylabel("到达任务量\n（等效任务/时段）")
    axes[1].set_ylabel("输入基线功率（MW）")
    axes[1].set_xlabel("小时（0～23）")
    axes[1].set_xticks(hours)
    for ax in axes:
        ax.grid(alpha=.25)
        ax.legend(ncol=2)
    fig.suptitle("两个数据中心的24小时任务到达与功率基线",y=1.005)
    save(fig,"input_baseline_curves")
    for name, run in result["runs"].items():
        title = "基础组" if name == "baseline" else f"超载组（两侧到达量均×{run['scales'][0]:g}）"
        s, l = run["summary"], run["layers"]
        # 基础组围绕扫描时点展示；超载组展示13～19时以包含首次逾期。
        middle = result["parameters"]["scan_hour"]
        radius = style["flow_window_radius"]
        if name == "overload":
            start, end = style["overload_flow_hours"]
            hours = np.arange(start,end+1)
        else:
            hours = np.arange(middle-radius,middle+radius+1)
        if hours[0] < 0 or hours[-1] >= result["parameters"]["arrival_hours"]:
            raise ValueError("任务收支图的七小时窗口必须落在到达周期内")
        fig, axes = plt.subplots(2,3,figsize=style["flow_size"],sharex=True)
        for row, center in enumerate(labels):
            f = s[s.center==center].set_index("hour").reindex(hours)
            if f.external_arrivals.isna().any():
                raise ValueError("任务收支图时间窗口缺少数据")
            migration = ("migrated_out","迁出量") if center=="source" else ("migrated_in","迁入量")
            groups = [[("external_arrivals","外部到达量"),("processed","处理量")],
                      [migration],[("remaining","时段末剩余量"),("overdue_backlog","逾期积压量")]]
            for col, (group, group_title) in enumerate(zip(groups,["到达与处理","任务迁移","剩余与逾期"])):
                ax = axes[row,col]
                for k,(metric,label) in enumerate(group):
                    offset = (k-(len(group)-1)/2)*style["bar_width"]
                    bars = ax.bar(hours+offset,f[metric],style["bar_width"],label=label,color=style["flow_colors"][metric])
                    if name == "overload" and metric == "overdue_backlog":
                        ax.bar_label(bars,labels=[f"{v:.1f}" if v>result["parameters"]["tolerance"] else "" for v in f[metric]],
                                     padding=3,fontsize=9,color=style["flow_colors"][metric])
                ax.set_title(f"{labels[center]} · {group_title}")
                ax.set_ylabel("等效任务量")
                ax.set_xticks(hours)
                ax.grid(axis="y",alpha=.22)
                ax.legend(fontsize=9)
                if row==1:
                    ax.set_xlabel("小时")
        fig.suptitle(f"{title} · 任务收支（{hours[0]}～{hours[-1]}时；逾期积压包含于剩余量）",y=1.005)
        save(fig,f"{name}_day_flows")
        # 年龄层图仍按原实验展示全天与清空尾部。
        phases = [("day",s[s.phase=="day"],False)]
        if (s.phase=="drain").any():
            phases.append(("drain",s[s.phase=="drain"],True))
        for phase, data, tail in phases:
            hours = sorted(data.hour.unique())
            fig, axes = plt.subplots(2,1,figsize=style["stack_size"],sharex=True)
            for ax,center in zip(axes,labels):
                f = l[(l.center==center)&l.hour.isin(hours)]
                bottom = np.zeros(len(hours))
                for d,color in enumerate(style["age_colors"]):
                    selected = f[f.age==d] if d<5 else f[f.age>=5]
                    values = selected.groupby("hour").remaining.sum().reindex(hours,fill_value=0).to_numpy()
                    ax.bar(hours,values,bottom=bottom,color=color,label=f"d={d}" if d<5 else "d≥5（逾期继续留队）")
                    bottom += values
                ax.set_ylabel(labels[center]+"\n剩余量（等效任务）")
                ax.grid(axis="y",alpha=.22)
                ax.set_ylim(0,max(1.,bottom.max())*1.15)
                if bottom.max() <= result["parameters"]["tolerance"]:
                    ax.text(.5,.5,"所有任务当小时完成，时段末剩余量为0",ha="center",transform=ax.transAxes)
            axes[0].legend(ncol=3,fontsize=9)
            axes[-1].set_xticks(hours[::style["tick_step"]])
            axes[-1].set_xlabel("小时")
            fig.suptitle(title+(" · 尾部年龄队列" if tail else " · 剩余任务年龄堆叠"),y=1.005)
            save(fig,f"{name}_{phase}_queues")
    # 两种热力图共用色标，便于直接比较。
    vmax = result["capacity"]["heatmap"].max_reserve_mw.max()
    for mode,label in modes.items():
        b = result["capacity"]["bandwidth"].query("mode == @mode")
        fig,ax = plt.subplots(figsize=style["scan_size"])
        x = np.arange(len(b))
        bars = ax.bar(x,b.max_reserve_mw,color=style["source_color"] if mode=="immediate" else style["target_color"])
        ax.bar_label(bars,fmt="%.1f",padding=3,fontsize=9)
        ax.set_xticks(x,[f"{v:g}" for v in b.bandwidth_gb_h])
        ax.set(xlabel="传输带宽（GB/h）",ylabel="最大虚拟备用容量（MW）",
               title=f"仅{result['parameters']['scan_hour']}时 · {label}")
        ax.set_ylim(0,max(1,b.max_reserve_mw.max())*1.15)
        ax.grid(axis="y",alpha=.22)
        save(fig,f"capacity_{mode}_bandwidth")
        h = result["capacity"]["heatmap"].query("mode == @mode").pivot(index="target_scale",columns="source_scale",values="max_reserve_mw").sort_index().sort_index(axis=1)
        fig,ax = plt.subplots(figsize=style["heat_size"])
        im = ax.imshow(h.to_numpy(),origin="lower",cmap=style["cmap"],vmin=0,vmax=vmax,aspect="auto")
        for iy in range(len(h)):
            for ix in range(len(h.columns)):
                v = h.iloc[iy,ix]
                ax.text(ix,iy,f"{v:.1f}",ha="center",va="center",fontsize=9,color="white" if v>.65*vmax else "black")
        ax.set_xticks(range(len(h.columns)),[f"{x:g}" for x in h.columns])
        ax.set_yticks(range(len(h.index)),[f"{x:g}" for x in h.index])
        ax.set(xlabel="任务源侧到达曲线倍率",ylabel="任务目标侧到达曲线倍率",
               title=f"仅{result['parameters']['scan_hour']}时 · {label} · B={result['parameters']['heatmap_bandwidth_gb_h']:g} GB/h")
        fig.colorbar(im,ax=ax,label="最大虚拟备用容量（MW）")
        save(fig,f"capacity_{mode}_heatmap")
        if mode == "immediate":
            h50 = result["capacity"]["comparison_heatmap"].pivot(index="target_scale",columns="source_scale",values="max_reserve_mw").sort_index().sort_index(axis=1)
            fig,ax = plt.subplots(figsize=style["heat_size"])
            im = ax.imshow(h50.to_numpy(),origin="lower",cmap=style["cmap"],vmin=0,vmax=vmax,aspect="auto")
            for iy in range(len(h50)):
                for ix in range(len(h50.columns)):
                    v = h50.iloc[iy,ix]
                    ax.text(ix,iy,f"{v:.1f}",ha="center",va="center",fontsize=9,color="white" if v>.65*vmax else "black")
            ax.set_xticks(range(len(h50.columns)),[f"{x:g}" for x in h50.columns])
            ax.set_yticks(range(len(h50.index)),[f"{x:g}" for x in h50.index])
            ax.set(xlabel="任务源侧到达曲线倍率",ylabel="任务目标侧到达曲线倍率",
                   title=f"仅{result['parameters']['scan_hour']}时 · {label} · B={result['parameters']['comparison_bandwidth_gb_h']:g} GB/h")
            fig.colorbar(im,ax=ax,label="最大虚拟备用容量（MW）")
            save(fig,"capacity_immediate_comparison_heatmap")
    # 截止保障热力图：所有新迁入任务须在各自d=4时段末完成。
    h = result["capacity"]["deadline_heatmap"].pivot(index="target_scale",columns="source_scale",values="max_reserve_mw").sort_index().sort_index(axis=1)
    fig,ax = plt.subplots(figsize=style["heat_size"])
    im = ax.imshow(h.to_numpy(),origin="lower",cmap=style["cmap"],vmin=0,vmax=vmax,aspect="auto")
    for iy in range(len(h)):
        for ix in range(len(h.columns)):
            v = h.iloc[iy,ix]
            ax.text(ix,iy,f"{v:.1f}",ha="center",va="center",fontsize=9,color="white" if v>.65*vmax else "black")
    ax.set_xticks(range(len(h.columns)),[f"{x:g}" for x in h.columns])
    ax.set_yticks(range(len(h.index)),[f"{x:g}" for x in h.index])
    ax.set(xlabel="任务源侧到达曲线倍率",ylabel="任务目标侧到达曲线倍率",
           title=f"仅{result['parameters']['scan_hour']}时申报 · 迁入任务处理年龄 d≤{result['parameters']['deadline']} · B={result['parameters']['heatmap_bandwidth_gb_h']:g} GB/h")
    fig.colorbar(im,ax=ax,label="最大虚拟备用容量（MW）")
    save(fig,"capacity_deadline_heatmap")
    return generated


def write_report(result, figure_paths):
    p, runs = result["parameters"], result["runs"]
    png_paths = [path for path in figure_paths if path.suffix == ".png"]
    deadline_figure = next(i for i,path in enumerate(png_paths,1) if path.name == "capacity_deadline_heatmap.png")
    layers = runs["overload"]["layers"]
    # 选一个存在迁移且有历史积压的时点，给出两侧同年龄的可复核数字。
    candidates = layers[(layers.center=="source")&(layers.age>0)&(layers.migrated_out>p["tolerance"])]
    if candidates.empty:
        candidates = layers[(layers.center=="source")&(layers.age>0)&(layers.pre>p["tolerance"])]
    example = candidates.iloc[0]
    paired = layers[(layers.hour==example.hour)&(layers.age==example.age)]
    u = paired[paired.center=="source"].iloc[0]
    v = paired[paired.center=="target"].iloc[0]
    fmt = lambda x:f"{x:.9f}"
    s = runs["overload"]["summary"]
    caps = result["capacity"]
    report = f"""# 第二章 2.1、2.2 仿真说明与验算

仅使用原笔记本第二章（1）—（22）、（24）；第三章原文与代码格未修改。本说明与原始公式 Markdown 分离。

## 运行和输入

在项目根目录打开原笔记本，运行第三章之前新增的代码格。所有运算参数在第一个代码格；参数实际值见 `parameters.json`。独立计算函数为 `src/ch2_simulation.py` 中 `compute_max_reserve(parameters, snapshot, mode)`，不写文件，返回容量、分层调度、约束裕度和求解状态。绘图设置集中在 `src/ch2_figures.py` 的 `plot_results` 起始处。

原始输入是小时电量 MWh，不是任务数。先除以 Δt={p['dt']}小时得到 MW，再用 a=(P−β)Δt/α 得到等效任务量。α={p['alpha']} MW/(任务/h)，β={p['beta']} MW，保留原曲线形状。无迁移且任务当小时处理时，式（7）精确重构原功率。实际调度的排队、迁移会改变两侧功率，不能要求其仍逐点等于原曲线。

图1按0～23时展示两个数据中心的原始输入功率基线和反推的等效任务到达基线；任务量不是实测任务数，输入功率也不等同于发生排队或迁移后的实际调度功率。

源侧处理上限={p['processing_limits'][0]:.6f}任务/h，为原任务峰值的97%；目标侧上限={p['processing_limits'][1]:.6f}任务/h，原峰值占上限60%。s={p['task_size_gb']}GB/任务，队列实验B={p['bandwidth_gb_h']}GB/h，目标机组备用={p['generator_reserve_mw']:.6f}MW。

## 公式解释及修正记录

- （14）分层求和统一为 u→v；（15）处理量包含 d=0；（24）去除本节未定义的样本下标 e。原文未修改。
- 原文不存在（23），因此不创建该约束；2.2按实际存在的（1）—（22）和（24）执行。
- （8）固定 a_acc=a，a_rej=0。非负与处理上限结合（9）—（15）执行。
- 当小时是d=0，最多允许在d=4时段内处理。d=4末的剩余首次逾期；d≥4末剩余为逾期积压。后续仍按（11）—（13）递推，图中d≥5聚合显示，CSV完整保留实际年龄。这里不采用第三章的罚款、CVAR或风险公式。
- EDF、源侧优先本地处理及目标侧空闲承接，是明确选择的实验调度规则，不声称是论文给定的额外目标函数。源侧只迁移本地处理后的剩余；迁入任务当小时执行，无二次迁移。
- （3）（4）的迁移额外功率单独输出。式（7）的处理功率、（18）（24）的备用容量按原定义计算，不能将后者误称为扣除迁移能耗后的净备用。
- （5）计算的是一个小时全部传输量/B，不一定是毫秒；（6）按光纤距离计算传播时延。未利用“全部任务毫秒传完”的假设扩大带宽，时延仅按原文并行假设作为诊断输出。

## 2.1 队列实验结果

基础组首次逾期总量={runs['baseline']['summary'].newly_overdue.sum():.9f}。由于目标侧空闲且带宽足够，基础组本地处理加当小时迁移可以消化全部任务，时段末剩余为零；堆叠图的零柱是实际计算结果，不人为制造积压。超载组用于检验非零年龄队列。

同时放大两侧到达曲线，自动选择的首个产生逾期的倍率={runs['overload']['scales'][0]:g}，首次逾期总量={s.newly_overdue.sum():.6f}任务。倍率选择记录见 `overload_calibration.csv`。首次逾期总量不对持续积压反复计数，逾期积压则包含仍未完成的老任务。任务在{runs['overload']['final_hour']}时段末全部清空；24时以后外部到达为零，尾部另图显示。

基础组任务收支图显示{p['scan_hour']-3}～{p['scan_hour']+3}时，超载组显示13～19时，以包含首次逾期的19时；各图均为7小时，按两数据中心分行、按到达与处理、迁移、剩余与逾期分列。逾期积压属于剩余量的子集，两者并列显示，不能相加。完整时段与尾部的数字仍保存在CSV，年龄层堆叠图继续显示全天及清空尾部。

### 手工验算（11）（12）（13）

取超载组 t={int(u.hour)}时、d={int(u.age)}。`overload_age_layers.csv` 可按这两个字段筛选，两中心各有一行：

- （11）源侧 q = 上小时d−1层剩余 − 本小时d层迁出 = {fmt(u.previous_remaining)} − {fmt(u.migrated_out)} = {fmt(u.q)}。
- （12）目标侧 q = 上小时d−1层剩余 + 本小时d层迁入 = {fmt(v.previous_remaining)} + {fmt(v.migrated_in)} = {fmt(v.q)}。
- （13）源侧 r = q − pΔt = {fmt(u.q)} − {fmt(u.processed)} = {fmt(u.remaining)}。
- （13）目标侧 r = q − pΔt = {fmt(v.q)} − {fmt(v.processed)} = {fmt(v.remaining)}。

全中心每小时也可验算：上时段剩余+外部到达+迁入−迁出−处理=本时段剩余。取 `*_hourly.csv` 的对应字段即可；第一小时的上时段剩余为零。柱图可估读，精确验算应使用CSV。堆叠图每个小时各层柱高之和应等于汇总表 `remaining`。

## 2.2 单时点容量的两种口径

所有扫描只取{p['scan_hour']}时；倍率作用于0～23时整条输入曲线，以便先递推得到14时真实基线状态，再单独测算该小时容量，不做全天容量加总。每个扫描点的初始状态来自其自身无迁移EDF基线，固定原有外部任务服务，不拒绝任务。

LP以各年龄层迁移速率y为变量，最大化α_uΣy（24）。源侧每层迁移量不超过该层基线处理量，保证迁出对应源侧当小时实际少处理的负荷。其余q、p、r用（9）—（13）解析消元，并用（15）限制处理能力、（1）限制带宽、（22）限制配套机组备用。

- **当小时处理**：目标侧不挤占原计划服务，迁入任务全部当小时执行。容量=min(源侧基线处理率, B/s, 目标侧剩余处理率, R_gen/α_v)×α_u。
- **允许排队**：目标侧只处理空闲算力能处理的迁入任务，其余进入剩余队列。容量=min(源侧基线处理率, B/s, R_gen/α_v)×α_u。缺少硬截止及积压上限时，目标侧倍率不会限制本小时公式容量。这是现有公式在该口径下的结果，不能解释成所有迁入任务均可当小时执行。
- **迁入任务截止保障（图{deadline_figure}）**：只在14时申报并迁移，允许该批任务之后排队，但每一份都必须在其原有年龄达到d=4的时段内处理完成；不允许年龄已经超过4的任务计入迁移量。按照（9）—（15）保留任务原年龄并检查未来空闲处理能力。目标侧及源侧的原有任务仍按各自无迁移基线处理，本次迁移不挤占基线处理量。该截止保障是本次新增实验条件，不是原文已经写出的独立约束。

图{deadline_figure}使用14时到18时已知的原始到达曲线推算目标侧各小时基线空闲能力，不是五个时点容量求和；初始年龄d越大，允许等待的小时数越少。该保障只适用于本次迁入的任务，不保证基线中已逾期或其他外部任务全部按时完成。不同源侧、目标侧倍率下各自重新计算基线；迁入任务在不同时刻的实际处理和对应年龄见 `capacity_deadline_schedule.csv`，14时两侧任务收支见 `capacity_deadline_centers.csv`。式（20）与（22）仍按14时全部迁移量配置备用，后续新增处理并未另建机组备用时序约束。

两种都按（20）计α_vΣy并按（22）占用配套机组备用；排队口径下该数值可能大于当小时实际新增处理功率。输出同时给出 `capacity_consumed_mw` 与 `actual_target_increase_mw`，保留这个可供检验的模型差异。

带宽扫描容量先增长再饱和，不能要求越过算力或任务上限后仍严格增长。两种口径热力图共用色标；当小时处理口径在目标侧高负荷区域容量下降，允许排队口径可能沿目标侧轴完全不变。

主热力图固定B={p['heatmap_bandwidth_gb_h']:g}GB/h，以免队列实验的50GB/h带宽先饱和、掩盖源侧可迁任务和目标侧算力的影响。当小时处理热力图后紧接着给出B={p['comparison_bandwidth_gb_h']:g}GB/h的对比图，两个图使用相同色标、相同倍率和同一求解口径，仅带宽不同。带宽柱状扫描仍固定两侧原始倍率为1。

逐小时容量表是**每小时独立反事实测算**，不是连续调度，不能把相邻行的剩余量相互递推。表中 `max_reserve_mw` 是该中心提供的释放容量（目标侧为0），`pair_max_reserve_mw` 是这一对中心的共同最优容量。实际连续队列递推请使用基础/超载组的 `*_hourly.csv`。

## 文件和验收

- `input_conversion.csv`、`parameters.json`：输入与实际参数。
- `baseline_hourly.csv`、`overload_hourly.csv`：连续队列实验所有小时，包括清空尾部。
- `*_age_layers.csv`：各年龄层的历史剩余、队列、处理、迁移和残差。
- `capacity_hourly.csv`、`capacity_layers.csv`：两组、两口径逐时独立容量及调度。
- `capacity_bandwidth.csv`、`capacity_heatmap.csv`：只取14时的扫描值和约束裕度。
- `capacity_comparison_heatmap.csv`、`capacity_comparison_centers.csv`、`capacity_comparison_layers.csv`：低带宽对比图的14时数值、两中心调度与分层任务量。
- `capacity_deadline_heatmap.csv`、`capacity_deadline_centers.csv`、`capacity_deadline_schedule.csv`：14时有截止保障的容量、两中心任务收支和后续分年龄完成计划。
- `formula_residuals.csv`：逐层队列公式与（13）残差；`formula_audit.csv`：全部已实现公式的数值核查。
- `acceptance.csv`：守恒、逾期、清空、容量趋势及零带宽/零备用/无空闲算力等边界测试。

验收通过 {int(result['checks'].passed.sum())}/{len(result['checks'])} 项，数值容差={p['tolerance']}。图件同时保存PNG、PDF。笔记本输出打印逐时汇总和全部扫描结果，逐层明细保存在CSV。

**图件规范4.8：** 图件按笔记本从上到下的实际展示顺序连续编号。当前图号与文件对应如下：

{chr(10).join(f'- 图 {i}：`{path.name}`' for i,path in enumerate((x for x in figure_paths if x.suffix == '.png'),1))}
"""
    path = result["output_dir"]/"仿真说明与验算.md"
    path.write_text(report,encoding="utf-8")
    return path
