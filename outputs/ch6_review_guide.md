# 第六章人工审阅清单

本页按“先看结论，再核对证据”的顺序排列。当前文件区含准备阶段、正式场景和诊断工况；标签不同，不可混合统计。所有价格单位为元/MWh，功率 MW，容量时长 MWh。旧确定性章节已移至 `ch6_legacy_results_archive.md`，不作为新版出清证据。

## 先核对论文中已写的三组观察

1. **S2 与 S3 为零中标。** 看 `outputs/Figures/ch6/S2_S3_outcome.png`；再看 `outputs/results/ch6/S2_reserve.csv` 与 `S3_reserve.csv` 中三个联合体的逐时中标量是否全为零。核对 `S2_status.json`、`S3_status.json` 的SCUC/SCED状态、gap和目标值。论文只写“此参数下带宽变化未使联合体中标”，不写带宽没有价值。
2. **区域3正备用需求离散诊断。** 先看 `outputs/Figures/ch6/demand_scan.png`：35、70、87.5 MW为零中标，105 MW为10 MWh，140 MW不可行；点之间未求解，不可插值。两倍及2.5倍需求见各自的`status.json`、`reserve.csv`和`independent_audit.json`。三倍需求看 `outputs/Figures/ch6/diag_demand3_market_diagnostic.png`，然后核对 `diag_demand3_status.json` 的 `reserve_demand_factor=3`，`diag_demand3_reserve.csv` 的 CRVRC-1 中标量时长10 MWh、`diag_demand3_migration.csv` 的正迁移路径、`diag_demand3_prices.csv` 的服务时段价格。核对 `diag_demand3_member_economics.csv`：DCO净收入1149.91元，低于对应DR外部选择3624.37元；GO利润仅使用报价成本代理，不能称实测利润。
3. **四倍备用需求不可行。** 看 `diag_demand4_status.json`：SCUC状态3、零可行解，并查 `outputs/logs/ch6/diag_demand4.ilp`。将其标为不可行工况；禁止在成本曲线中填零。正式物理解释仍需检查具体冲突行。

## 审阅输入与模型的关键文件

| 审阅问题 | 人工应打开的文件 | 应核对的内容 |
| --- | --- | --- |
| 小时电量是否保留 | `outputs/results/ch6/dc_curve_reconstruction.csv`、`input_validation.json`、`data_preparation.json` | 每小时4个点积分与原小时电量一致；α是条件校准 |
| 风电盒是否有经验覆盖证据 | `wind_box.csv`、`wind_validation.csv`、`wind_calibration.json` | 校准目标与留出集实际覆盖率分别写，不能混同 |
| 网络参数是否被误写成IEEE标准参数 | `network_branches.csv`、`calibrated_generator_candidates.json`、`generator_parameter_provenance.json` | 30/150 MW线限和2.5倍爬坡标为研究设定 |
| 未迁移任务是否贡献备用 | `MDPI_template_ACS_en/manuscript_revised_zh.md` 式(30a)/(30b)、`code_ch6/attribution.py`、`diag_demand3_attribution.csv` | 仅已到达迁移批次支撑源端削减；样本内不可重复 |
| 目的端延期执行是否有配套 | `diag_demand3_dispatch.csv`、`diag_demand3_task_trajectory.csv`、`diag_demand3_recourse.csv` | 按实际新增负荷时段检查配套容量，并区分接收恢复能耗 |
| 收益结算是否被重复扣成本 | `code_ch6/economics.py`、`diag_demand3_member_economics.csv`、`diag_demand3_period_settlement.csv`、`DR_pool_metrics.csv` | 收入预算平衡；迁移/风险/GO成本及DR外部选择各扣一次 |
| 图片能否追溯 | `outputs/Figures/ch6/S2_S3_figure_manifest.csv`、`diag_demand3_market_diagnostic_manifest.csv`、`outputs/results/ch6/S2_S3_plot_metrics.csv` | 图题回答研究问题、输入CSV哈希与可见数值一致 |

## 当前仍须完成后才能交稿

- 新版单联合体与无联合体的同口径出清、S1统一结算口径；目前S0/S1有网络校准与DR资源池收益，但不等于四场景已经全部闭环。
- 九维敏感性、3×3联合扫描及物理机组停运；`sensitivity_run_manifest.csv` 是计划，不是结果。
- 四倍需求不可行冲突解释；完整 SCED 对偶价有限差分校核。两倍和三倍需求点已通过导出CSV的逐样本迁移归属、目的端逐时配套与预算平衡独立交叉检查，但仍需独立复算全网鲁棒潮流。
- GO真实增发成本与市场效率按相同服务质量和资源成本口径复算。当前GO利润为报价成本代理。
- 全部正式图的人工视觉检查；已删除的服务器旧五图口径错误，不能恢复后用于正文。
- 中文稿第六章现为结果支持下的框架草稿。交稿前应检查图号、表号、全文引文、正文其他章节对旧确定性算例的叙述，并使结论与最终扫描一致。

## 目录约定

- `outputs/results/ch6/`：输入重构、各场景原始CSV、状态与求解后评价；每个大规模工况用独立run-id。
- `outputs/Figures/ch6/`：CSV直接生成的PNG/PDF及图表来源清单（当前仓库该目录实际大写为`Figures`，大小写敏感服务器应照此路径）。
- `outputs/logs/ch6/`：求解器原生日志、可见终端日志、不可行子系统。
- `refs/ch6_experiments/`：全文PDF、来源表、政策范围说明。
- `code_ch6/`：数据准备、归一化模型、求解、收益与绘图脚本。`code/`是旧版参考。

**全文一致性特别检查：**中文稿第5.3节现将多割Benders标为待验证的扩展形式；当前正式S2/S3及诊断工况采用Gurobi直接求解归一化MIP，再固定整数求SCED。交稿前核查其余章节、图注和英文稿均未把直接求解时间归因于Benders效率。

诊断工况的CSV独立交叉核验结果现见 `diag_demand2_independent_audit.json`、`diag_demand2p5_independent_audit.json`、`diag_demand3_independent_audit.json` 和 `S3_independent_audit.json`：任务批次归属、源端交付、目的端逐时配套及收入预算平衡均通过，最大对应数值误差约在1e-9任务、1e-11 MW量级。该脚本不独立证明全网鲁棒潮流可行性，不能把局部通过写成完整模型已验证。
