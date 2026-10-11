"""Human-review index assembled from persisted run status and CSV results."""
import json
from pathlib import Path
import pandas as pd
from .common import RESULTS,FIGURES,Progress,write_csv


def main():
    progress=Progress(3,'第六章审阅索引')
    params=[];metrics=[]
    base=json.loads((RESULTS/'baseline_calibration_status.json').read_text())
    dr=json.loads((RESULTS/'DR_network_status.json').read_text())
    for tag,stat,scope in [('S0_calibration',base,'fixed-load network calibration'),('S1_DR_network_check',dr,'independently optimized DR trajectory network check; external DR compensation not in objective')]:
        metrics.append(dict(run_id=tag,scope=scope,solver_status=stat['gurobi_status'],exports_complete='',SCUC_runtime_s=stat['runtime_s'],SCED_runtime_s=stat.get('SCED_runtime_s',''),objective_CNY=stat['objective_CNY'],virtual_reserve_MWh=0,source_status_file='baseline_calibration_status.json' if tag.startswith('S0') else 'DR_network_status.json',interpretation='calibration_only'))
    for tag,scope in [('S2','formal narrow-bandwidth baseline'),('S3','formal wide-bandwidth baseline'),('diag_demand2','double demand diagnostic, former communication tolerance'),('diag_demand2p5','intermediate demand diagnostic, former communication tolerance'),('diag_demand3','triple demand diagnostic, former communication tolerance'),('diag_demand4','infeasible demand boundary, former communication tolerance'),('diag_demand1_fixed','corrected communication demand baseline'),('diag_demand2_fixed','corrected communication double demand'),('diag_demand2p5_fixed','corrected communication intermediate demand'),('diag_demand3_bw0p02_fixed','corrected communication narrowest bandwidth'),('diag_demand3_bw0p1_fixed','corrected communication narrow bandwidth'),('diag_demand3_bw1_fixed','corrected communication wide bandwidth'),('diag_demand4_fixed','corrected communication infeasible boundary')]:
        status_path=RESULTS/f'{tag}_status.json'
        if not status_path.exists():
            continue
        stat=json.loads(status_path.read_text())
        if 'solver_status' not in stat or (stat['solver_status']==2 and not stat.get('exports_complete')):
            continue
        demand=35*float(stat.get('sensitivity_changes',{}).get('reserve_demand_factor',1))
        params.append(dict(run_id=tag,source_region_up_reserve_MW=demand,bandwidth_factor=stat.get('bandwidth_factor'),other_inputs='same S3 physical inputs except stated factor',status_file=f'{tag}_status.json'))
        if stat.get('exports_complete'):
            reserve=pd.read_csv(RESULTS/f'{tag}_reserve.csv')
            volume=float(reserve.quantity_MW.sum()*.25)
        else:volume=''
        metrics.append(dict(run_id=tag,scope=scope,solver_status=stat['solver_status'],exports_complete=stat.get('exports_complete',False),SCUC_runtime_s=stat['SCUC_runtime_s'],SCED_runtime_s=stat.get('SCED_runtime_s',''),objective_CNY=stat.get('SCED_objective_CNY',''),virtual_reserve_MWh=volume,source_status_file=f'{tag}_status.json',interpretation='infeasible_no_cost_point' if stat['solver_status']==3 else 'completed_run'))
    write_csv(RESULTS/'scenario_params.csv',params)
    write_csv(RESULTS/'method_metrics.csv',metrics)
    for name in ['scenario_params.csv','method_metrics.csv']:
        p=RESULTS/name;p.write_bytes(p.read_bytes().replace(b'\r\n',b'\n'))
    progress.step('场景参数与求解状态CSV')
    root=RESULTS.parents[2]
    text='''# 第六章图表与正文对应

本清单只登记已生成且经视觉审查的新版图。四倍备用需求不可行点无成本柱或价格曲线；完整九维敏感性尚无正式图。

| 图 | 回答的问题 | CSV来源 | 稿件位置 | 人工校核 |
| --- | --- | --- | --- | --- |
| [图2](ch6/baseline_bandwidth_fixed_outcome.png) | 基准需求下放宽带宽后是否中标、成本差是否超出求解精度、源区服务价与报价如何对应 | `../results/ch6/baseline_bandwidth_fixed_plot_metrics.csv`、`diag_baseline_bw0p1_fixed`与`diag_demand1_fixed`的`reserve.csv`、`prices.csv`、`awards.csv`、`status.json` | 6.3.1 | 核查三个联合体均零中标、成本差小于gap金额 |
| [图3](ch6/diag_demand3_bw1_fixed_market_diagnostic.png) | 三倍源区备用需求下谁中标、何时交付、价差如何 | `../results/ch6/diag_demand3_bw1_fixed_awards.csv`、`reserve.csv`、`prices.csv` | 6.3.2 | 核查10 MWh仅属于CRVRC-1；DCO报价不等于联合体总价 |
| [图4](ch6/diag_demand3_bw1_fixed_member_comparison.png) | 虚拟备用给DCO带来的收益是否高于DR、GO收入是否覆盖报价成本代理 | `../results/ch6/diag_demand3_bw1_fixed_member_economics.csv`、`diag_demand3_bw1_fixed_member_plot_metrics.csv` | 6.3.2 | 核查DCO差额、GO约9.89元报价代理利润及真实成本未知 |
| [图5](ch6/demand_scan.png) | 已计算备用需求点何时出现中标及何处不可行 | `../results/ch6/demand_scan_metrics.csv`、各点`status.json`与`reserve.csv` | 6.3.2 | 核查各点未连线、140 MW未填零 |
| [图6](ch6/bandwidth_scan.png) | 固定105 MW备用需求时，带宽如何影响中标量、成员构成与采购目标 | `../results/ch6/bandwidth_scan_metrics.csv`、各点`status.json`与`reserve.csv` | 6.3.2 | 核查同版到达约束、三点均通过独立审计，目标差额非真实资源成本 |

数据表：`../results/ch6/scenario_params.csv`、`method_metrics.csv`。图的逐文件来源哈希在 `ch6/baseline_bandwidth_fixed_figure_manifest.csv`、`ch6/demand_scan_manifest.csv` 和 `ch6/bandwidth_scan_manifest.csv` 等文件。准备阶段图和旧确定性图不列入新版论文证据。
'''
    (root/'outputs/Figures/figure_manifest.md').write_text(text,encoding='utf-8')
    progress.step('图与正文映射、人工核对提示')
    print('S0与S1标为校准；正式S2/S3与同口径复算分别标识；诊断需求与带宽点不混入基准',flush=True)
    progress.step('状态口径说明')


if __name__=='__main__':main()
