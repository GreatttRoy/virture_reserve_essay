# 第六章仿真文件 → 输出文件对照表

本表由当前工作区的实际文件生成。入口路径保持原位，以免破坏 `python -m code_ch6...` 命令、固定输出路径和已有来源哈希；`ch6_workspace` 的分区使用相对软链接作导航，不复制求解结果。

- 实际文件：1655 个；状态文件：113 个。
- [逐文件清单](artifact_inventory.csv)：逐一列出实际路径、阶段、关联运行ID（若可由文件名推断）、生产脚本提示和字节数。**文件名前缀关联不是来源证明**。
- [运行状态索引](run_status_index.csv)：逐个状态JSON的求解器状态、SCED状态和间隙；“限时无整数解”不能算不可行。
- [正文图片索引](../../outputs/Figures/figure_manifest.md)：中文稿实际引用的PNG、PDF、清单与人工检查点。

## 主链路：代码、输入与落盘结果

| 阶段 | 运行入口 / 核心代码 | 主要输入 | 直接输出（实际目录） | 审阅要点 |
|---|---|---|---|---|
| 24点电量及风电重构 | [prepare_data.py](../../code_ch6/prepare_data.py) | `data/数据中心 24 点电功率曲线/*.csv`、`data/风电 96 点电功率数据/wind_cleaned_matrix.csv` | `outputs/results/ch6/{dc_curve_reconstruction,dc_profiles,task_samples,wind_box,wind_validation}.csv`、`data_preparation.json` | 核对电量→15分钟功率、样本数、alpha、风电盒覆盖率 |
| IEEE14网络 | [prepare_network.py](../../code_ch6/prepare_network.py) | IEEE14源参数与区域研究设定 | `network_{buses,branches,ptdf}.csv`、`network_verification.json` | 核对母线区域、线路容量、PTDF、基准可行性 |
| 机组标定 | [prepare_generators.py](../../code_ch6/prepare_generators.py) | 蔡帜等附表A1/A2及显式缩放 | `generator_source_Cai_A1_A2.csv`、`generator_candidates.csv`、`calibrated_generator_candidates.json`、`generator_parameter_provenance.json` | 区分论文原值与本算例研究设定 |
| 独立DR外部选择 | [run_dr_baselines.py](../../code_ch6/run_dr_baselines.py) | `task_samples.csv`、`centers.csv`、DR参数 | 基准 `DR_pool_{metrics,trajectory,settings}`；变体 `<run_id>_DR_pool_*` | 不把资源池DR直接当成电网可行S1 |
| 数据中心报价 | [generate_dco_offers.py](../../code_ch6/generate_dco_offers.py) | 同档任务、中心、DR输入与风险限额 | 基准 `DCO_offer_{attempts,candidates}.csv`；变体 `<run_id>_DCO_offer_*.csv` 与 `*_offer_generation_status.json` | 查每一候选可行状态与输入哈希 |
| 归一化SCUC/SCED | [run_consortium.py](../../code_ch6/run_consortium.py)、[joint_model.py](../../code_ch6/joint_model.py) | 机组、网络、风电盒、任务、报价、场景变化 | `<run_id>_status.json`、9类原始市场CSV、`outputs/logs/ch6/<run_id>*.log/.sol` | 先看状态和求解界，再看出清；限时解不能冒充最优 |
| 成员逐时结算 | [evaluate_consortium.py](../../code_ch6/evaluate_consortium.py) | 同一run的备用量、价格、归属、DR外部收益 | `<run_id>_{period_settlement,member_economics}.csv` | 数据中心净收益与GO报价成本代理分开校核 |
| 独立可行性审计 | [audit_scenario.py](../../code_ch6/audit_scenario.py)、[audit_joint_robust_box.py](../../code_ch6/audit_joint_robust_box.py) | 原始CSV及状态记录的来源哈希 | `<run_id>_{independent_audit,robust_box_audit}.json` | 两项PASS含义不同，不能以一项代替另一项 |
| 汇总及论文图 | `code_ch6/analyze_*`、`plot_*`、`build_review_index.py` | 经审计市场CSV及来源清单 | `outputs/results/ch6/*metrics/*summary`、`outputs/Figures/ch6/*.png/.pdf/*manifest.csv` | 所有正文图由CSV驱动；详见下表与正文图片索引 |

### 场景与九维敏感性：运行文件到汇总图

下表的`<id>`表示实际运行ID前缀；只有对应状态、SCED和独立审计合格的文件才能成为正文证据。汇总图均从结果CSV生成。

| 研究问题 | 主要运行ID / 输入准备 | 结果表与诊断 | 正文图（PNG/PDF） |
|---|---|---|---|
| S0—S3同需求对照 | `members_none_d3p5`、`S1_eventonly_120s`、`S2_d3p5`、`diag_demand3p5_fixed`；`run_s1_joint_dr.py`、`run_consortium.py` | `scenario_params.csv`、`method_metrics.csv`、`S1_S2_S3_high_demand_bounds.csv` | `S0_S1_DR_network_check`、`S1_S2_S3_high_demand_bounds` |
| 备用需求 | `diag_demand{1,2,2p5,3,3p5,3p625,3p75,4}*`；`run_consortium.py` | `demand_scan_metrics.csv`、`high_demand_capacity_infeasibility.csv` | `demand_scan`、`service_window_demand_increment` |
| 通信带宽 | `diag_baseline_bw0p1_fixed`、`diag_demand3_bw*`及联合角点；`run_consortium.py` | `bandwidth_scan_metrics.csv`、`joint_bandwidth_availability_corner_bounds.csv` | `bandwidth_scan`、`server_scan_joint_partial` |
| 目的端机组可用性 | `server_availability_*`、`outage_A*`；`run_consortium.py` | `server_scan_availability_metrics.csv`、`generator_outage_market_metrics.csv` | `server_scan_availability`、`generator_outage_market` |
| 任务负载 | `task_load_*`；`prepare_task_load_scan.py`→`run_dr_baselines.py`→`generate_dco_offers.py`→`run_consortium.py` | `task_load_market_status_metrics.csv`、容量诊断及`*_DR_pool_*` | `task_load_dr_boundary`、`task_load_market_status` |
| 迁移双端电耗 | `migration_energy_*`；逐档重算报价后出清 | `migration_energy_scan_metrics.csv`、成员结算 | `migration_energy_scan` |
| 任务截止时段 | `deadline_{63,71,79,87,95}*`；`prepare_deadline_scan.py`→DR→报价→出清 | `deadline_fixed_baseline_network_summary.csv`、`deadline_market_bounds_metrics.csv`、不可行证书 | `deadline_dr_diagnostic`、`deadline_offer_diagnostic`、`deadline_market_bounds` |
| CVaR绝对限额 | `risk_{0,0p0025,0p005,0p01,0p02}*`；`prepare_risk_scan.py`→DR→报价→出清 | `risk_limit_cases.csv`、`risk_five_case_market_metrics.csv`、`risk_pairwise_objective_bounds.csv` | `risk_five_case_market`、`risk_equal_cost_diagnostic` |
| 联合体成员集合 | `members_{none,C1,C2,C3,C1C2,C1C3,C2C3,all}_d3p5` | `membership_high_demand_metrics.csv`、`membership_cost_decomposition.csv` | `membership_high_demand_contrast`、`membership_cost_decomposition` |
| 利润空间/外生加成 | `server_markup_*`、`diag_demand3p5_fixed`；逐时结算与价格审计 | `server_scan_markup_metrics.csv`、`*_member_economics.csv`、`diag_demand3p5_fixed_joint_price_income_bounds.csv` | `server_scan_markup`、`price_envelope_member_incentives`、`consistent_price_vector_contrast` |

### 单次市场运行的文件后缀

| 文件模式 | 内容 | 生产者 |
|---|---|---|
| `<run_id>_status.json` | 场景、输入哈希、SCUC/SCED状态、间隙、导出完整性 | `run_consortium`（S1特殊运行需看状态及源脚本） |
| `<run_id>_{migration,reserve,prices,awards,dispatch,task_trajectory,deadline_losses,recourse,attribution}.csv` | 通信、备用、价格、中标、机组、任务、损失、风电追补、容量归属 | `run_consortium` |
| `<run_id>_{period_settlement,member_economics}.csv` | 逐时结算及成员收益 | `evaluate_consortium` |
| `<run_id>_{independent_audit,robust_box_audit,solver_solution_audit}.json` | 守恒/分账、双状态盒式网络、原模型解复核 | 对应`audit_*`脚本 |
| `outputs/logs/ch6/<run_id>*.log/.sol/.ilp` | 求解日志、解及诊断冲突 | 求解器/运行入口 |

## 已存在的运行状态文件（逐项）

| 运行ID | 类型 | 场景 | 求解状态 | SCED | 间隙 | 状态文件 |
|---|---|---|---:|---:|---:|---|
| `DR_network` | market_or_diagnostic |  | CALIBRATION_FEASIBLE |  | 0.0003% | [打开](../../outputs/results/ch6/DR_network_status.json) |
| `S1_base_robust_export` | market_or_diagnostic | S1 | 2 | 2 |  | [打开](../../outputs/results/ch6/S1_base_robust_export_status.json) |
| `S1_d3p5_barrier` | market_or_diagnostic | S1 | 2 | 2 |  | [打开](../../outputs/results/ch6/S1_d3p5_barrier_status.json) |
| `S1_d3p5_eventonly` | market_or_diagnostic | S1 | 2 |  |  | [打开](../../outputs/results/ch6/S1_d3p5_eventonly_status.json) |
| `S1_d3p5_robust_export` | market_or_diagnostic | S1 | 2 | 2 |  | [打开](../../outputs/results/ch6/S1_d3p5_robust_export_status.json) |
| `S1_dualsimplex_90s` | market_or_diagnostic | S1 | 2 | 2 |  | [打开](../../outputs/results/ch6/S1_dualsimplex_90s_status.json) |
| `S1_eventonly_120s` | market_or_diagnostic | S1 | 2 | 2 |  | [打开](../../outputs/results/ch6/S1_eventonly_120s_status.json) |
| `S1_joint` | DR | S1 | 9 |  |  | [打开](../../outputs/results/ch6/S1_joint_DR_status.json) |
| `S2_d3p5_boundfocus` | market_or_diagnostic | S2 | 9 |  |  | [打开](../../outputs/results/ch6/S2_d3p5_boundfocus_status.json) |
| `S2_d3p5` | market_or_diagnostic | S2 | 2 | 2 | 0.0981% | [打开](../../outputs/results/ch6/S2_d3p5_status.json) |
| `S2` | market_or_diagnostic | S2 | 2 |  | 0.0002% | [打开](../../outputs/results/ch6/S2_status.json) |
| `S3` | market_or_diagnostic | S3 | 2 | 2 | 0.0003% | [打开](../../outputs/results/ch6/S3_status.json) |
| `baseline_calibration` | market_or_diagnostic |  | CALIBRATION_FEASIBLE |  | 0.0003% | [打开](../../outputs/results/ch6/baseline_calibration_status.json) |
| `deadline_63` | DR |  | COMPLETE |  |  | [打开](../../outputs/results/ch6/deadline_63_DR_pool_status.json) |
| `deadline_63_none_d1` | market_or_diagnostic | S3 | 3 |  |  | [打开](../../outputs/results/ch6/deadline_63_none_d1_status.json) |
| `deadline_63_none` | market_or_diagnostic | S3 | 3 |  |  | [打开](../../outputs/results/ch6/deadline_63_none_status.json) |
| `deadline_63` | offer |  | COMPLETE |  |  | [打开](../../outputs/results/ch6/deadline_63_offer_generation_status.json) |
| `deadline_63` | market_or_diagnostic | S3 | 3 |  |  | [打开](../../outputs/results/ch6/deadline_63_status.json) |
| `deadline_71` | DR |  | COMPLETE |  |  | [打开](../../outputs/results/ch6/deadline_71_DR_pool_status.json) |
| `deadline_71` | offer |  | COMPLETE |  |  | [打开](../../outputs/results/ch6/deadline_71_offer_generation_status.json) |
| `deadline_71` | market_or_diagnostic | S3 | 9 |  |  | [打开](../../outputs/results/ch6/deadline_71_status.json) |
| `deadline_79` | DR |  | COMPLETE |  |  | [打开](../../outputs/results/ch6/deadline_79_DR_pool_status.json) |
| `deadline_79` | offer |  | COMPLETE |  |  | [打开](../../outputs/results/ch6/deadline_79_offer_generation_status.json) |
| `deadline_79` | market_or_diagnostic | S3 | 9 |  |  | [打开](../../outputs/results/ch6/deadline_79_status.json) |
| `deadline_79_uconly_trial` | market_or_diagnostic | S3 | 9 |  |  | [打开](../../outputs/results/ch6/deadline_79_uconly_trial_status.json) |
| `deadline_87` | DR |  | COMPLETE |  |  | [打开](../../outputs/results/ch6/deadline_87_DR_pool_status.json) |
| `deadline_87_fixedstart` | market_or_diagnostic | S3 | 9 | 2 | 0.6880% | [打开](../../outputs/results/ch6/deadline_87_fixedstart_status.json) |
| `deadline_87` | offer |  | COMPLETE |  |  | [打开](../../outputs/results/ch6/deadline_87_offer_generation_status.json) |
| `deadline_87` | market_or_diagnostic | S3 | 9 |  |  | [打开](../../outputs/results/ch6/deadline_87_status.json) |
| `deadline_95` | DR |  | COMPLETE |  |  | [打开](../../outputs/results/ch6/deadline_95_DR_pool_status.json) |
| `deadline_95` | offer |  | COMPLETE |  |  | [打开](../../outputs/results/ch6/deadline_95_offer_generation_status.json) |
| `deadline_95` | market_or_diagnostic | S3 | 2 | 2 | 0.0998% | [打开](../../outputs/results/ch6/deadline_95_status.json) |
| `demand_window_plus5_fixed_integer_start` | market_or_diagnostic |  | 2 |  |  | [打开](../../outputs/results/ch6/demand_window_plus5_fixed_integer_start_status.json) |
| `demand_window_plus5_fixedstart` | market_or_diagnostic | S3 | 9 | 2 | 0.1436% | [打开](../../outputs/results/ch6/demand_window_plus5_fixedstart_status.json) |
| `demand_window_plus5` | market_or_diagnostic | S3 | 9 |  |  | [打开](../../outputs/results/ch6/demand_window_plus5_status.json) |
| `diag_baseline_bw0p1_fixed` | market_or_diagnostic | S2 | 2 | 2 | 0.0002% | [打开](../../outputs/results/ch6/diag_baseline_bw0p1_fixed_status.json) |
| `diag_demand1_fixed` | market_or_diagnostic | S3 | 2 | 2 | 0.0002% | [打开](../../outputs/results/ch6/diag_demand1_fixed_status.json) |
| `diag_demand2_fixed` | market_or_diagnostic | S3 | 2 | 2 | 0.0002% | [打开](../../outputs/results/ch6/diag_demand2_fixed_status.json) |
| `diag_demand2` | market_or_diagnostic | S3 | 2 | 2 | 0.0005% | [打开](../../outputs/results/ch6/diag_demand2_status.json) |
| `diag_demand2p5_fixed` | market_or_diagnostic | S3 | 2 | 2 | 0.0002% | [打开](../../outputs/results/ch6/diag_demand2p5_fixed_status.json) |
| `diag_demand2p5` | market_or_diagnostic | S3 | 2 | 2 | 0.0002% | [打开](../../outputs/results/ch6/diag_demand2p5_status.json) |
| `diag_demand3_bw0p02_fixed` | market_or_diagnostic | S3 | 2 | 2 | 0.0000% | [打开](../../outputs/results/ch6/diag_demand3_bw0p02_fixed_status.json) |
| `diag_demand3_bw0p1_fixed` | market_or_diagnostic | S3 | 2 | 2 | 0.0000% | [打开](../../outputs/results/ch6/diag_demand3_bw0p1_fixed_status.json) |
| `diag_demand3_bw0p1_invalid` | market_or_diagnostic | S3 | 2 |  |  | [打开](../../outputs/results/ch6/diag_demand3_bw0p1_invalid_status.json) |
| `diag_demand3_bw0p1` | market_or_diagnostic | S3 | 2 |  |  | [打开](../../outputs/results/ch6/diag_demand3_bw0p1_status.json) |
| `diag_demand3_bw1_fixed` | market_or_diagnostic | S3 | 2 | 2 | 0.0000% | [打开](../../outputs/results/ch6/diag_demand3_bw1_fixed_status.json) |
| `diag_demand3` | market_or_diagnostic | S3 | 2 | 2 | 0.0000% | [打开](../../outputs/results/ch6/diag_demand3_status.json) |
| `diag_demand3p55_fixed` | market_or_diagnostic | S3 | 2 | 2 | 0.0000% | [打开](../../outputs/results/ch6/diag_demand3p55_fixed_status.json) |
| `diag_demand3p5_fixed` | market_or_diagnostic | S3 | 2 | 2 | 0.0000% | [打开](../../outputs/results/ch6/diag_demand3p5_fixed_status.json) |
| `diag_demand3p625_fixed` | market_or_diagnostic | S3 | 3 |  |  | [打开](../../outputs/results/ch6/diag_demand3p625_fixed_status.json) |
| `diag_demand3p75_fixed` | market_or_diagnostic | S3 | 3 |  |  | [打开](../../outputs/results/ch6/diag_demand3p75_fixed_status.json) |
| `diag_demand4_fixed` | market_or_diagnostic | S3 | 3 |  |  | [打开](../../outputs/results/ch6/diag_demand4_fixed_status.json) |
| `diag_demand4` | market_or_diagnostic | S3 | 3 |  |  | [打开](../../outputs/results/ch6/diag_demand4_status.json) |
| `joint_b0p02_a0p02_warmstart` | market_or_diagnostic | S3 | 9 |  | 0.9943% | [打开](../../outputs/results/ch6/joint_b0p02_a0p02_warmstart_status.json) |
| `joint_b0p02_a0p02_warmstart_v2` | market_or_diagnostic | S3 | 9 | 2 | 0.9943% | [打开](../../outputs/results/ch6/joint_b0p02_a0p02_warmstart_v2_status.json) |
| `local_goavailability_0` | market_or_diagnostic | S3 | 2 | 2 | 0.0000% | [打开](../../outputs/results/ch6/local_goavailability_0_status.json) |
| `local_goavailability_0p02` | market_or_diagnostic | S3 | 2 | 2 | 0.0000% | [打开](../../outputs/results/ch6/local_goavailability_0p02_status.json) |
| `members_C1C2_d3p5` | market_or_diagnostic | S3 | 2 | 2 | 0.0996% | [打开](../../outputs/results/ch6/members_C1C2_d3p5_status.json) |
| `members_C1C3_d3p5` | market_or_diagnostic | S3 | 2 | 2 | 0.0983% | [打开](../../outputs/results/ch6/members_C1C3_d3p5_status.json) |
| `members_C1_d3p5` | market_or_diagnostic | S3 | 2 | 2 | 0.0988% | [打开](../../outputs/results/ch6/members_C1_d3p5_status.json) |
| `members_C1` | market_or_diagnostic | S3 | 2 | 2 | 0.0003% | [打开](../../outputs/results/ch6/members_C1_status.json) |
| `members_C2C3_d3p5` | market_or_diagnostic | S3 | 9 | 2 | 0.1912% | [打开](../../outputs/results/ch6/members_C2C3_d3p5_status.json) |
| `members_C2_d3p5` | market_or_diagnostic | S3 | 2 | 2 | 0.0996% | [打开](../../outputs/results/ch6/members_C2_d3p5_status.json) |
| `members_C3_d3p5` | market_or_diagnostic | S3 | 2 | 2 | 0.0988% | [打开](../../outputs/results/ch6/members_C3_d3p5_status.json) |
| `members_all_d3p5` | market_or_diagnostic | S3 | 2 | 2 | 0.0986% | [打开](../../outputs/results/ch6/members_all_d3p5_status.json) |
| `members_none_d3p5` | market_or_diagnostic | S3 | 2 | 2 | 0.0997% | [打开](../../outputs/results/ch6/members_none_d3p5_status.json) |
| `members_none_flex_d3p5` | market_or_diagnostic | S3 | 2 | 2 | 0.0999% | [打开](../../outputs/results/ch6/members_none_flex_d3p5_status.json) |
| `members_none` | market_or_diagnostic | S3 | 2 | 2 | 0.0003% | [打开](../../outputs/results/ch6/members_none_status.json) |
| `migration_energy_0p5` | offer |  | COMPLETE |  |  | [打开](../../outputs/results/ch6/migration_energy_0p5_offer_generation_status.json) |
| `migration_energy_0p5` | market_or_diagnostic | S3 | 2 | 2 | 0.0000% | [打开](../../outputs/results/ch6/migration_energy_0p5_status.json) |
| `migration_energy_2` | offer |  | COMPLETE |  |  | [打开](../../outputs/results/ch6/migration_energy_2_offer_generation_status.json) |
| `migration_energy_2` | market_or_diagnostic | S3 | 2 | 2 | 0.0000% | [打开](../../outputs/results/ch6/migration_energy_2_status.json) |
| `outage_A1_d3p5` | market_or_diagnostic | S3 | 2 | 2 | 0.0022% | [打开](../../outputs/results/ch6/outage_A1_d3p5_status.json) |
| `outage_A2_d3p5` | market_or_diagnostic | S3 | 2 | 2 | 0.0024% | [打开](../../outputs/results/ch6/outage_A2_d3p5_status.json) |
| `outage_A5_d3p5` | market_or_diagnostic | S3 | 2 | 2 | 0.0000% | [打开](../../outputs/results/ch6/outage_A5_d3p5_status.json) |
| `risk_0` | DR |  | COMPLETE |  |  | [打开](../../outputs/results/ch6/risk_0_DR_pool_status.json) |
| `risk_0p0025` | DR |  | COMPLETE |  |  | [打开](../../outputs/results/ch6/risk_0p0025_DR_pool_status.json) |
| `risk_0p0025` | offer |  | COMPLETE |  |  | [打开](../../outputs/results/ch6/risk_0p0025_offer_generation_status.json) |
| `risk_0p0025` | market_or_diagnostic | S3 | 2 | 2 | 0.0994% | [打开](../../outputs/results/ch6/risk_0p0025_status.json) |
| `risk_0p005` | DR |  | COMPLETE |  |  | [打开](../../outputs/results/ch6/risk_0p005_DR_pool_status.json) |
| `risk_0p005_focus2_d3p5` | market_or_diagnostic | S3 | 9 | 2 | 0.1305% | [打开](../../outputs/results/ch6/risk_0p005_focus2_d3p5_status.json) |
| `risk_0p005_focus2` | market_or_diagnostic | S3 | 9 | 2 | 10.1972% | [打开](../../outputs/results/ch6/risk_0p005_focus2_status.json) |
| `risk_0p005` | offer |  | COMPLETE |  |  | [打开](../../outputs/results/ch6/risk_0p005_offer_generation_status.json) |
| `risk_0p005` | market_or_diagnostic | S3 | 9 | 2 | 0.1362% | [打开](../../outputs/results/ch6/risk_0p005_status.json) |
| `risk_0p01` | DR |  | COMPLETE |  |  | [打开](../../outputs/results/ch6/risk_0p01_DR_pool_status.json) |
| `risk_0p01` | offer |  | COMPLETE |  |  | [打开](../../outputs/results/ch6/risk_0p01_offer_generation_status.json) |
| `risk_0p01` | market_or_diagnostic | S3 | 9 | 2 | 0.1362% | [打开](../../outputs/results/ch6/risk_0p01_status.json) |
| `risk_0p02` | DR |  | COMPLETE |  |  | [打开](../../outputs/results/ch6/risk_0p02_DR_pool_status.json) |
| `risk_0p02` | offer |  | COMPLETE |  |  | [打开](../../outputs/results/ch6/risk_0p02_offer_generation_status.json) |
| `risk_0p02` | market_or_diagnostic | S3 | 9 | 2 | 0.1362% | [打开](../../outputs/results/ch6/risk_0p02_status.json) |
| `server_availability_0p005` | market_or_diagnostic | S3 | 2 | 2 | 0.0000% | [打开](../../outputs/results/ch6/server_availability_0p005_status.json) |
| `server_availability_0p02` | market_or_diagnostic | S3 | 3 |  |  | [打开](../../outputs/results/ch6/server_availability_0p02_status.json) |
| `server_availability_0p05` | market_or_diagnostic | S3 | 2 | 2 | 0.0000% | [打开](../../outputs/results/ch6/server_availability_0p05_status.json) |
| `server_availability_0p5` | market_or_diagnostic | S3 | 2 | 2 | 0.0000% | [打开](../../outputs/results/ch6/server_availability_0p5_status.json) |
| `server_joint_b0p02_a0p02` | market_or_diagnostic | S3 | 11 |  |  | [打开](../../outputs/results/ch6/server_joint_b0p02_a0p02_status.json) |
| `server_markup_0` | market_or_diagnostic | S3 | 2 | 2 | 0.0000% | [打开](../../outputs/results/ch6/server_markup_0_status.json) |
| `server_markup_0p5` | market_or_diagnostic | S3 | 2 | 2 | 0.0000% | [打开](../../outputs/results/ch6/server_markup_0p5_status.json) |
| `server_markup_1p5` | market_or_diagnostic | S3 | 2 | 2 | 0.0000% | [打开](../../outputs/results/ch6/server_markup_1p5_status.json) |
| `server_markup_2` | market_or_diagnostic | S3 | 2 | 2 | 0.0000% | [打开](../../outputs/results/ch6/server_markup_2_status.json) |
| `task_load_0p5` | DR |  | COMPLETE |  |  | [打开](../../outputs/results/ch6/task_load_0p5_DR_pool_status.json) |
| `task_load_0p5_fixedstart` | market_or_diagnostic | S3 | 2 | 2 | 0.0232% | [打开](../../outputs/results/ch6/task_load_0p5_fixedstart_status.json) |
| `task_load_0p5_from1p5` | market_or_diagnostic | S3 | 9 |  |  | [打开](../../outputs/results/ch6/task_load_0p5_from1p5_status.json) |
| `task_load_0p5` | offer |  | COMPLETE |  |  | [打开](../../outputs/results/ch6/task_load_0p5_offer_generation_status.json) |
| `task_load_0p5` | market_or_diagnostic | S3 | 9 |  |  | [打开](../../outputs/results/ch6/task_load_0p5_status.json) |
| `task_load_1p0` | DR |  | COMPLETE |  |  | [打开](../../outputs/results/ch6/task_load_1p0_DR_pool_status.json) |
| `task_load_1p5` | DR |  | COMPLETE |  |  | [打开](../../outputs/results/ch6/task_load_1p5_DR_pool_status.json) |
| `task_load_1p5` | offer |  | COMPLETE |  |  | [打开](../../outputs/results/ch6/task_load_1p5_offer_generation_status.json) |
| `task_load_1p5` | market_or_diagnostic | S3 | 2 | 2 | 0.0422% | [打开](../../outputs/results/ch6/task_load_1p5_status.json) |
| `task_load_2p0` | DR |  | COMPLETE |  |  | [打开](../../outputs/results/ch6/task_load_2p0_DR_pool_status.json) |
| `task_load_2p0_iis` | market_or_diagnostic | S3 | 3 |  |  | [打开](../../outputs/results/ch6/task_load_2p0_iis_status.json) |
| `task_load_2p0` | offer |  | COMPLETE |  |  | [打开](../../outputs/results/ch6/task_load_2p0_offer_generation_status.json) |
| `task_load_2p0` | market_or_diagnostic | S3 | 3 |  |  | [打开](../../outputs/results/ch6/task_load_2p0_status.json) |
| `task_load_3p0` | DR |  | 3 |  |  | [打开](../../outputs/results/ch6/task_load_3p0_DR_pool_status.json) |

## 正文图片：图 → 绘图脚本 → 来源清单

| 正文PNG（同名PDF） | 绘图/分析脚本 | 来源清单 |
|---|---|---|
| [图](../../outputs/Figures/ch6/S0_S1_DR_network_check.png) | [plot_dr_network_check](../../code_ch6/plot_dr_network_check.py) | [CSV](../../outputs/Figures/ch6/S0_S1_DR_network_check_manifest.csv) |
| [图](../../outputs/Figures/ch6/S1_eventonly_120s_market_result.png) | [plot_market_result](../../code_ch6/plot_market_result.py) | [CSV](../../outputs/Figures/ch6/S1_eventonly_120s_market_result_manifest.csv) |
| [图](../../outputs/Figures/ch6/baseline_bandwidth_fixed_outcome.png) | [plot_results](../../code_ch6/plot_results.py) | [CSV](../../outputs/Figures/ch6/baseline_bandwidth_fixed_figure_manifest.csv) |
| [图](../../outputs/Figures/ch6/diag_demand3_bw1_fixed_market_diagnostic.png) | [plot_market_result](../../code_ch6/plot_market_result.py) | [CSV](../../outputs/Figures/ch6/diag_demand3_bw1_fixed_market_diagnostic_manifest.csv) |
| [图](../../outputs/Figures/ch6/diag_demand3_bw1_fixed_member_comparison.png) | [plot_member_comparison](../../code_ch6/plot_member_comparison.py) | [CSV](../../outputs/Figures/ch6/diag_demand3_bw1_fixed_member_comparison_manifest.csv) |
| [图](../../outputs/Figures/ch6/S1_S2_S3_high_demand_bounds.png) | [plot_s1_s2_s3_high_demand](../../code_ch6/plot_s1_s2_s3_high_demand.py) | [CSV](../../outputs/Figures/ch6/S1_S2_S3_high_demand_bounds_manifest.csv) |
| [图](../../outputs/Figures/ch6/DR_price_break_even_fixed_market.png) | [analyze_dr_break_even](../../code_ch6/analyze_dr_break_even.py) | [CSV](../../outputs/Figures/ch6/DR_price_break_even_fixed_market_manifest.csv) |
| [图](../../outputs/Figures/ch6/full_SCED_price_degeneracy.png) | [plot_full_sced_price_audit](../../code_ch6/plot_full_sced_price_audit.py) | [CSV](../../outputs/Figures/ch6/full_SCED_price_degeneracy_manifest.csv) |
| [图](../../outputs/Figures/ch6/price_envelope_member_incentives.png) | [plot_price_envelope](../../code_ch6/plot_price_envelope.py) | [CSV](../../outputs/Figures/ch6/price_envelope_member_incentives_manifest.csv) |
| [图](../../outputs/Figures/ch6/consistent_price_vector_contrast.png) | [plot_consistent_price_vectors](../../code_ch6/plot_consistent_price_vectors.py) | [CSV](../../outputs/Figures/ch6/consistent_price_vector_contrast_manifest.csv) |
| [图](../../outputs/Figures/ch6/S2_S3_bilateral_incentive_same_demand.png) | [plot_s2_s3_bilateral_incentive](../../code_ch6/plot_s2_s3_bilateral_incentive.py) | [CSV](../../outputs/Figures/ch6/S2_S3_bilateral_incentive_same_demand_manifest.csv) |
| [图](../../outputs/Figures/ch6/demand_scan.png) | [plot_demand_scan](../../code_ch6/plot_demand_scan.py) | [CSV](../../outputs/Figures/ch6/demand_scan_manifest.csv) |
| [图](../../outputs/Figures/ch6/service_window_demand_increment.png) | [plot_window_demand_increment](../../code_ch6/plot_window_demand_increment.py) | [CSV](../../outputs/Figures/ch6/service_window_demand_increment_manifest.csv) |
| [图](../../outputs/Figures/ch6/bandwidth_scan.png) | [plot_bandwidth_scan](../../code_ch6/plot_bandwidth_scan.py) | [CSV](../../outputs/Figures/ch6/bandwidth_scan_manifest.csv) |
| [图](../../outputs/Figures/ch6/incentive_feasibility_bounds.png) | [plot_incentive_bounds](../../code_ch6/plot_incentive_bounds.py) | [CSV](../../outputs/Figures/ch6/incentive_feasibility_bounds_manifest.csv) |
| [图](../../outputs/Figures/ch6/server_scan_availability.png) | [plot_scan_metrics](../../code_ch6/plot_scan_metrics.py) | [CSV](../../outputs/Figures/ch6/server_scan_availability_manifest.csv) |
| [图](../../outputs/Figures/ch6/generator_outage_market.png) | [plot_generator_outage](../../code_ch6/plot_generator_outage.py) | [CSV](../../outputs/Figures/ch6/generator_outage_market_manifest.csv) |
| [图](../../outputs/Figures/ch6/server_scan_markup.png) | [plot_scan_metrics](../../code_ch6/plot_scan_metrics.py) | [CSV](../../outputs/Figures/ch6/server_scan_markup_manifest.csv) |
| [图](../../outputs/Figures/ch6/migration_energy_scan.png) | [plot_migration_energy_scan](../../code_ch6/plot_migration_energy_scan.py) | [CSV](../../outputs/Figures/ch6/migration_energy_scan_manifest.csv) |
| [图](../../outputs/Figures/ch6/task_load_dr_boundary.png) | [plot_task_load_dr_boundary](../../code_ch6/plot_task_load_dr_boundary.py) | [CSV](../../outputs/Figures/ch6/task_load_dr_boundary_manifest.csv) |
| [图](../../outputs/Figures/ch6/task_load_market_status.png) | [plot_task_load_market](../../code_ch6/plot_task_load_market.py) | [CSV](../../outputs/Figures/ch6/task_load_market_status_manifest.csv) |
| [图](../../outputs/Figures/ch6/deadline_dr_diagnostic.png) | [plot_deadline_dr_diagnostic](../../code_ch6/plot_deadline_dr_diagnostic.py) | [CSV](../../outputs/Figures/ch6/deadline_dr_diagnostic_manifest.csv) |
| [图](../../outputs/Figures/ch6/deadline63_fixed_baseline_cliff.png) | [plot_deadline_feasibility](../../code_ch6/plot_deadline_feasibility.py) | [CSV](../../outputs/Figures/ch6/deadline63_fixed_baseline_cliff_manifest.csv) |
| [图](../../outputs/Figures/ch6/deadline_offer_diagnostic.png) | [plot_deadline_offers](../../code_ch6/plot_deadline_offers.py) | [CSV](../../outputs/Figures/ch6/deadline_offer_diagnostic_manifest.csv) |
| [图](../../outputs/Figures/ch6/deadline_market_bounds.png) | [plot_deadline_market_bounds](../../code_ch6/plot_deadline_market_bounds.py) | [CSV](../../outputs/Figures/ch6/deadline_market_bounds_manifest.csv) |
| [图](../../outputs/Figures/ch6/risk_five_case_market.png) | [plot_risk_limit_scan](../../code_ch6/plot_risk_limit_scan.py) | [CSV](../../outputs/Figures/ch6/risk_five_case_market_manifest.csv) |
| [图](../../outputs/Figures/ch6/risk_equal_cost_diagnostic.png) | [plot_risk_degeneracy](../../code_ch6/plot_risk_degeneracy.py) | [CSV](../../outputs/Figures/ch6/risk_equal_cost_diagnostic_manifest.csv) |
| [图](../../outputs/Figures/ch6/risk_0p005_member_allocation_nonunique.png) | [plot_risk_allocation_nonunique](../../code_ch6/plot_risk_allocation_nonunique.py) | [CSV](../../outputs/Figures/ch6/risk_0p005_member_allocation_nonunique_manifest.csv) |
| [图](../../outputs/Figures/ch6/member_entry_quote_price_diagnostic.png) | [plot_member_entry_diagnostic](../../code_ch6/plot_member_entry_diagnostic.py) | [CSV](../../outputs/Figures/ch6/member_entry_quote_price_diagnostic_manifest.csv) |
| [图](../../outputs/Figures/ch6/membership_high_demand_contrast.png) | [plot_membership_high_demand](../../code_ch6/plot_membership_high_demand.py) | [CSV](../../outputs/Figures/ch6/membership_high_demand_contrast_manifest.csv) |
| [图](../../outputs/Figures/ch6/server_scan_joint_partial.png) | [plot_scan_metrics](../../code_ch6/plot_scan_metrics.py) | [CSV](../../outputs/Figures/ch6/server_scan_joint_partial_manifest.csv) |
| [图](../../outputs/Figures/ch6/membership_cost_decomposition.png) | [plot_membership_cost_decomposition](../../code_ch6/plot_membership_cost_decomposition.py) | [CSV](../../outputs/Figures/ch6/membership_cost_decomposition_manifest.csv) |
| [图](../../outputs/Figures/ch6/market_efficiency_three_metrics.png) | [plot_market_efficiency_metrics](../../code_ch6/plot_market_efficiency_metrics.py) | [CSV](../../outputs/Figures/ch6/market_efficiency_three_metrics_manifest.csv) |

## 使用顺序

1. 先查上方运行状态表，确认同一输入、状态与最优界；再查看逐文件CSV筛选该`run_id_inferred`的结果。
2. 对照`*_independent_audit.json`和`*_robust_box_audit.json`；审计文件的PASS只覆盖其明示内容。
3. 从正文图片索引打开PNG/PDF，对照每图manifest的CSV哈希；回写中文稿时只引用已审计数值。
4. 未自动归属的文件在`artifact_inventory.csv`中仍保留；按源码/状态/manifest确认后再作正式结论。
