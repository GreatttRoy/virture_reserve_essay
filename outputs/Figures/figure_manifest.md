# 第六章图表清单

本清单登记本轮新建诊断图，不覆盖已有 figure-1.png 至 figure-10.png。以下图均为准备阶段材料，尚未分配正文正式图号，也未回写论文。

|文件（PNG 与同名 PDF）|CSV 来源（位于 ../results/ch6/）|回答的问题|正文状态|
|---|---|---|---|
|`ch6/diagnostic_inputs.png`|`dc_curve_reconstruction.csv`、`wind_box.csv`|重构输入形状与风电集合是什么？|待模型确认后的输入设置候选图|
|`ch6/diagnostic_legacy_profit.png`|`legacy_profit_audit.csv`，scenario=3、supplier=CRVRC-*|含加成报价成本与组成成本如何影响旧余额？|旧代码诊断，不作为新版成员利润|
|`ch6/diagnostic_zero_migration.png`|`zero_migration_counterexample.csv`|现有局部关系是否排除了零迁移正备用？|模型诊断，不作为正式网络结果|

生成命令：`/opt/anaconda3/envs/env_gurobi/bin/python -u -m code_ch6.plot_diagnostics`。所有数值读取 CSV，源文件哈希见 `ch6/diagnostic_manifest.csv`。三张 PNG 已逐张检查，坐标、图例与标题可读，无截断。图中英文标签仅为诊断输出，正文图最终语言及统一排版将在正式结果阶段处理。
