# 第六章图表与正文对应

本清单只登记已生成且经视觉审查的新版图。四倍备用需求不可行点无成本柱或价格曲线；完整九维敏感性尚无正式图。

| 图 | 回答的问题 | CSV来源 | 稿件位置 | 人工校核 |
| --- | --- | --- | --- | --- |
| [图2](ch6/S2_S3_outcome.png) | 放宽带宽后是否中标、成本差是否超出求解精度、源区服务价与报价如何对应 | `../results/ch6/S2_S3_plot_metrics.csv`、S2/S3 `reserve.csv`、`prices.csv`、`awards.csv`、`status.json` | 6.3.1 | 核查三个联合体均零中标、成本差小于gap金额 |
| [图3](ch6/diag_demand3_market_diagnostic.png) | 三倍源区备用需求下谁中标、何时交付、价差如何 | `../results/ch6/diag_demand3_awards.csv`、`reserve.csv`、`prices.csv` | 6.3.2 | 核查10 MWh仅属于CRVRC-1；DCO报价不等于联合体总价 |
| [图4](ch6/diag_demand3_member_comparison.png) | 虚拟备用给DCO带来的收益是否高于DR、GO收入是否覆盖报价成本代理 | `../results/ch6/diag_demand3_member_economics.csv`、`diag_demand3_member_plot_metrics.csv` | 6.3.2 | 核查DCO差额、GO负利润及成本代理口径 |
| [图5](ch6/demand_scan.png) | 已计算备用需求点何时出现中标及何处不可行 | `../results/ch6/demand_scan_metrics.csv`、各点`status.json`与`reserve.csv` | 6.3.2 | 核查各点未连线、140 MW未填零 |

数据表：`../results/ch6/scenario_params.csv`、`method_metrics.csv`。图的逐文件来源哈希在 `ch6/S2_S3_figure_manifest.csv` 与 `ch6/diag_demand3_market_diagnostic_manifest.csv`。准备阶段图和旧确定性图不列入新版论文证据。
