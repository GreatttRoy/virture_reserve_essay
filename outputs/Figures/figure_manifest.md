# 第六章图表与正文对应

本清单只登记已生成且经视觉审查的新版图。高需求不可行点无成本柱或价格曲线；完整九维敏感性尚无正式图。

| 图 | 回答的问题 | CSV来源 | 稿件位置 | 人工校核 |
| --- | --- | --- | --- | --- |
| [图2](ch6/baseline_bandwidth_fixed_outcome.png) | 基准需求下放宽带宽后是否中标、成本差是否超出求解精度、源区服务价与报价如何对应 | `../results/ch6/baseline_bandwidth_fixed_plot_metrics.csv`、`diag_baseline_bw0p1_fixed`与`diag_demand1_fixed`的`reserve.csv`、`prices.csv`、`awards.csv`、`status.json` | 6.3.1 | 核查三个联合体均零中标、成本差小于gap金额 |
| [图3](ch6/diag_demand3_bw1_fixed_market_diagnostic.png) | 三倍源区备用需求下谁中标、何时交付、价差如何 | `../results/ch6/diag_demand3_bw1_fixed_awards.csv`、`reserve.csv`、`prices.csv` | 6.3.2 | 核查10 MWh仅属于CRVRC-1；DCO报价不等于联合体总价 |
| [图4](ch6/diag_demand3_bw1_fixed_member_comparison.png) | 虚拟备用给DCO带来的收益是否高于DR、GO收入是否覆盖报价成本代理 | `../results/ch6/diag_demand3_bw1_fixed_member_economics.csv`、`diag_demand3_bw1_fixed_member_plot_metrics.csv` | 6.3.2 | 核查DCO差额、GO约9.89元报价代理利润及真实成本未知 |
| [图5](ch6/demand_scan.png) | 已计算备用需求点何时出现中标及何处不可行 | `../results/ch6/demand_scan_metrics.csv`、各点`status.json`与`reserve.csv` | 6.3.2 | 核查九个点未连线；122.5/124.25 MW为45/48.5 MWh；126.875 MW及以上三个已计算点不可行，均未填零 |
| [图6](ch6/bandwidth_scan.png) | 固定105 MW备用需求时，带宽如何影响中标量、成员构成与采购目标 | `../results/ch6/bandwidth_scan_metrics.csv`、各点`status.json`与`reserve.csv` | 6.3.2 | 核查同版到达约束、三点均通过独立审计，目标差额非真实资源成本 |
| [图7](ch6/incentive_feasibility_bounds.png) | 已中标联合体能否在固定总收入下同时满足DCO的DR外部选择和GO报价成本代理 | `../results/ch6/incentive_feasibility_bounds.csv`、三组`member_economics.csv`及`period_settlement.csv` | 6.3.2 | 核查3.5倍需求点CRVRC-1可重分配空间约363.01元、CRVRC-2缺口约3022.69元；GO报价成本不是实测真实成本 |

数据表：`../results/ch6/scenario_params.csv`、`method_metrics.csv`。图的逐文件来源哈希在 `ch6/baseline_bandwidth_fixed_figure_manifest.csv`、`ch6/demand_scan_manifest.csv` 和 `ch6/bandwidth_scan_manifest.csv` 等文件。准备阶段图和旧确定性图不列入新版论文证据。
