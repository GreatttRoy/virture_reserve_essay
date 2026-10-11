# 第六章人工审阅清单

本页按“先看结论，再核对证据”的顺序排列。当前文件区含准备阶段、正式场景和诊断工况；标签不同，不可混合统计。所有价格单位为元/MWh，功率 MW，容量时长 MWh。旧确定性章节已移至 `ch6_legacy_results_archive.md`，不作为新版出清证据。

**通信约束版本说明：**一次105 MW、0.1倍带宽初算在到达时段审计失败，见`diag_demand3_bw0p1_invalid_status.json`，不能作为结果。`*_fixed`工况统一使用双端保守数值裕度与更严格的可行性容差；图2—图6均引用该版本；图5所示九个需求点已按此口径计算。

**敏感性图：**`server_scan_availability.png`、`server_scan_markup.png`及`migration_energy_scan.png`是已完成的正式图；其余`server_scan_*_partial.png`仍仅是绘图程序检查图，灰色或“待求解”表示缺少经过核验的工况，不能据此解释单调性或写入正文。带宽×配套上限联合对照收敛为2×2，低带宽×低配套上限点 `server_joint_b0p02_a0p02` 在本机运行约6分钟仍无整数可行解，主动中断，状态11、可行解0；不能将该点标零或不可行。`*_manifest.csv`列出图表来源文件SHA256。`server_scan_figure_index.csv`分别记录可行、不可行和待补的工况数量；迁移能耗图另有`migration_energy_scan_manifest.csv`。

**高需求成员消融图：**先看 `outputs/Figures/ch6/membership_high_demand_contrast.png`，再核对 `membership_high_demand_metrics.csv`、`membership_high_demand_cost_interval.csv` 和 `membership_high_demand_manifest.csv`。需求为基准的3.5倍；全部八种成员集合均有固定整数SCED、输入哈希和独立CSV审计。图中斜线柱 `C2+C3*` 为90秒限时有解、MIP间隙0.1912%，其他七组达到0.1%阈值；人工须核对它未被标为达阈值的最优结果。八组中标量依次为0、45、36、0、45、45、36、45 MWh。零成员对三成员采购目标差额4,841.66元，保守降幅下界899.66元；其余成员组相对零成员的差额均未超出保守界，核对误差线是否跨零。再看 `membership_scheduling_control.csv` 与 `members_none_flex_d3p5_independent_audit.json`：放开无成员中心本地处理时序后，标称采购目标未变，但间隙区间仍跨零。人工还应核对各组 `*_member_economics.csv`：仅CRVRC-1时DCO相对DR为+512.85元，加入CRVRC-2后为−253.41元，三成员时为−438.74元。GO成本仅为报价代理；采购目标下降尚不能直接称为社会效率提高。暖启动文件哈希见各状态JSON；同一路径暖启动与输出覆盖已由程序禁止。

**采购目标与资源成本代理分解：**看 `outputs/Figures/ch6/membership_cost_decomposition.png`，逐项核对 `membership_cost_decomposition.csv` 和同名manifest。八组均须由 `dispatch.csv` 的出力、直接/配套备用与机组参数重建SCED目标，对账误差小于$10^{-4}$元。三成员相对零成员的模型燃料+启机费用低2,784.67元，直接备用报价项低12,619.76元，配套机组和数据中心报价项合计高10,562.77元，采购目标净低4,841.66元。人工应特别核对：迁移电耗已进入数据中心负荷及机组发电成本，成员表的迁移电费只用于私人收益核算，不能在系统资源成本中重复相加；报价项不是经测量的真实机会成本，不能把此图写成社会福利已提高的证明。

## 先核对论文中已写的三组观察

0. **S0 与固定 DR 轨迹的 S1 网络校核。** 看 `outputs/Figures/ch6/S0_S1_DR_network_check.png` 和同名 PDF；核对 `outputs/results/ch6/S0_S1_DR_network_metrics.csv` 与 `baseline_calibration_status.json`、`DR_network_status.json`、`DR_pool_metrics.csv`、`DR_pool_trajectory.csv`。两组均为 96 时段、21 样本的最优状态；名义样本下调与回补各 56.14 MWh，DR 补偿合计 11,227.56 元，网络采购目标比 S0 高 7,317.41 元。该图将两种费用分别展示；不能相加为社会净成本，亦不能把固定外部 DR 轨迹的网络校核写成统一市场内生 S1。图表来源及 SHA256 见 `outputs/Figures/ch6/S0_S1_DR_network_check_manifest.csv`。新增 `S0_S1_DR_independent_audit.json` 应为 PASS：24,192 条轨迹的任务守恒、中心处理上限、资源池容量、名义补偿和等量回补误差均接近零；两份网络状态文件各列出 7/9 个当前匹配的输入哈希。审计没有独立重建鲁棒网络约束，人工仍须核对两组 Gurobi 最优状态、96 时段和 21 样本，以及图注中的固定轨迹限定。
   **内生 S1 的限时诊断另行核对。** `outputs/results/ch6/S1_joint_DR_status.json` 与 `outputs/logs/ch6/S1_joint_DR.log` 记录三资源池 DR 与归一化 SCUC、风电盒电网络的联合模型。180 s 时有 2 个整数可行解，最好可行目标 3,468,992.53 元、下界 3,434,000.45 元、间隙 1.0087%，未达 0.1% 阈值；未导出固定整数 SCED、DR 轨迹和价格。日志哈希已写入状态文件。人工应核对 `exports_complete=false`，不得将这组限时可行目标视为正式 S1，亦不得把它与固定轨迹图的 11,227.56 元补偿相加。
1. **S2 与 S3 为零中标。** 看 `outputs/Figures/ch6/baseline_bandwidth_fixed_outcome.png`；再看 `outputs/results/ch6/diag_baseline_bw0p1_fixed_reserve.csv` 与 `diag_demand1_fixed_reserve.csv` 中三个联合体的逐时中标量是否全为零。核对 `diag_baseline_bw0p1_fixed_status.json`、`diag_demand1_fixed_status.json` 的SCUC/SCED状态、gap和目标值。论文只写“此参数下带宽变化未使联合体中标”，不写带宽没有价值。
2. **区域3正备用需求离散诊断。** 先看 `outputs/Figures/ch6/demand_scan.png`：35、70、87.5 MW为零中标，105 MW为10 MWh，122.5/124.25 MW分别为45/48.5 MWh；126.875、131.25、140 MW不可行。点之间未求解，不可插值。逐点见对应`status.json`、`reserve.csv`和`independent_audit.json`。三倍需求看 `outputs/Figures/ch6/diag_demand3_bw1_fixed_market_diagnostic.png`，然后核对`diag_demand3_bw1_fixed_member_economics.csv`：DCO净收入1034.69元，低于对应DR外部选择3624.37元；GO报价成本代理利润约9.89元。3.5倍点CRVRC-2首次取得9 MWh，3.55倍点为12.5 MWh；两点DCO收益仍低于DR，3.55倍点CRVRC-2 GO报价成本代理利润为负。不能称该代理数为实际利润。
3. **高需求不可行。** 看 `diag_demand3p625_fixed_status.json`、`diag_demand3p75_fixed_status.json`和`diag_demand4_fixed_status.json`：SCUC状态3、零可行解。本机IIS诊断文件较大，未随本次结果提交；物理原因尚未独立确认。将其标为不可行工况；禁止在成本曲线中填零。
4. **固定105 MW需求的带宽对照。** 看 `outputs/Figures/ch6/bandwidth_scan.png` 与 `bandwidth_scan_metrics.csv`：0.02倍、0.1倍、1倍带宽分别中标2.35、10、10 MWh；相对1倍的采购目标差额为579.74、188.02、0元。三点均使用修正后通信约束并通过各自的`independent_audit.json`。该差额不是社会真实资源成本。
5. **双方参与边界。** 看`outputs/results/ch6/incentive_feasibility_bounds.csv`，并对照三组`member_economics.csv`与`period_settlement.csv`。3.5倍需求点CRVRC-1在固定总收入、GO报价成本代理下尚有约363.01元分配空间，CRVRC-2缺约3022.69元；3.55倍点分别为正483.80元和负2634.91元。正值只表示另一种分配可能存在，不表示现行分配已满足DCO的DR外部选择；负值表示仅重分配固定收入不能使双边代理条件同时成立。GO真实成本尚待复算。
6. **配套申报上限五点扫描。** 看`outputs/Figures/ch6/server_scan_availability.png`及`outputs/results/ch6/server_scan_availability_metrics.csv`。系数0、0.005、0.02、0.05、1的总中标量分别为0、10、10、10、10 MWh，相对1倍采购目标分别高679.56、260.76、93.02、约0、0元；中间两点成员构成不同。五点均有对应的`independent_audit.json`。该维度仅缩放联合体机组的配套申报上限，不改变区域常规备用上限，更不是物理机组停运。早期 `server_availability_0p02` 将整个接收区的常规备用同步缩小，引致区域1的5 MW备用需求不可满足；该不可行结果不纳入本图。
7. **外生加成五点扫描。** 看`outputs/Figures/ch6/server_scan_markup.png`及`outputs/results/ch6/server_scan_markup_metrics.csv`。系数0、0.5、1、1.5、2下，CRVRC-1/2均分别中标36/9 MWh，CRVRC-3均未中标；相对1倍采购目标差额为−450、−225、0、+225、+450元。右下角GO利润仅以报价成本为代理，CRVRC-2曲线有正有负，不能当成真实增发利润。左下角DCO相对DR差额五点均小于零。核对各点`member_economics.csv`、`reserve.csv`及`independent_audit.json`。
8. **迁移能耗费用三点扫描。** 看`outputs/Figures/ch6/migration_energy_scan.png`及`outputs/results/ch6/migration_energy_scan_metrics.csv`。0.5、1、2倍双端传输能耗分别使用独立重算的DCO报价；核对`migration_energy_0p5_offer_generation_status.json`、`migration_energy_2_offer_generation_status.json`的样本、DR和报价哈希，及对应`independent_audit.json`的迁移费用误差。三个点CRVRC-1/2均中标36/9 MWh，采购目标差额依次为−91.50、0、+182.99元；成本上升尚未压缩中标容量。右下角DCO相对DR差额均为负且非单调。该维度只改变模型中的双端传输电耗费用，不等于同时改变截止风险或机会成本。

**任务负载输入与市场边界。** `outputs/results/ch6/task_load_input_scan_metrics.csv` 和 `task_load_input_scan_provenance.json` 对应 `task_load_inputs/` 六组候选样本；已验证放缩初始任务量、重排无迁移基线后的任务守恒及处理上限。0.5 倍档 288 次候选报价产生 183 条可行报价；1.5、2 倍档各 288 次报价均可行。基准与 1.5 倍的联合市场、固定整数 SCED 和独立审计已完成；比较 `task_load_market_status_metrics.csv`、两档 `*_status.json` 和 `*_independent_audit.json`。0.5 倍累计两次 120 秒及一次 180 秒联合求解均无整数可行解，第三次运行 ID 为 `task_load_0p5_from1p5`；其输入来源仍是 `task_load_0p5`，见状态文件的 `input_case_id`。该档是限时未解，不可绘制为零容量或断言不可行。2 倍 `task_load_2p0_status.json` 的联合模型状态 3、可行解 0，属于已证明不可行；单独的固定无迁移名义网络也不可行，但尚未完成联合模型 IIS 归因。`task_load_dr_capacity_bounds.csv` 给出无迁移处理能力下界；3 倍 CRVRC-1 DR 实际求解不可行，4 倍无迁移参考轨迹有 5,808,000 个名义任务未在截止前完成。这些高负载 DR 边界不能单独证明允许跨中心迁移的联合模型不可行。报价段数不是中标量或系统成本。

**任务负载的 DR 诊断图。** 看 `outputs/Figures/ch6/task_load_dr_boundary.png` 和同名 PDF，再核对 `task_load_dr_boundary_metrics.csv`、四档 `task_load_*_DR_pool_status.json` 与 `task_load_dr_capacity_bounds.csv`。左侧为 0.5、1、1.5、2 倍的独立资源池 DR 最优收入，尚未网络校核；右侧为各档处理上限的必要条件。图中 3 倍“不可行”仅指已实际求解的 CRVRC-1 常规 DR；其余池由容量下界判定零风险 DR 不可能完成全部样本。来源哈希见 `task_load_dr_boundary_manifest.csv`。

**任务负载的联合市场图。** `outputs/Figures/ch6/task_load_market_status.png` 及 PDF 只连接基准和 1.5 倍两个经审计点，分别为 45.00 与 40.95 MWh；灰区标出 0.5 倍限时未解、2 倍联合不可行。右图是中标数据中心的 DCO 净收益减同样本独立 DR 收益，两个档位的 CRVRC-1、CRVRC-2 均为负。数值与来源哈希见 `task_load_market_status_metrics.csv`、`task_load_market_status_manifest.csv`。不同任务总量的系统目标不能直接相减解释市场效率；两个市场点也不足以支撑单调趋势。

**2 倍任务量的不可行诊断。** 复核 `taskload2p0_network_d1_diagnostic.json`、`taskload2p0_network_d3p5_diagnostic.json` 中的 `peak_nominal_net_load_MW`、`total_regional_up_requirement_MW`、`total_generator_pmax_MW`。固定无迁移轨迹在时段 41 的聚合装机余量缺口分别为 1.92 和 89.42 MW，能证明该固定轨迹不可行，不能单独证明可迁移任务的联合模型不可行。独立复算的 `task_load_2p0_iis_status.json` 再次报告联合模型状态 3；`outputs/logs/ch6/task_load_2p0_iis.log` 的 60 秒 IIS 搜索仅得到非最小冲突集，不应据此宣称已定位具体成因。22 MB 的非最小 `.ilp` 保留在本机诊断区，不作为论文图表或归因依据。

**市场效率三种口径。** 运行 `python -m code_ch6.analyze_resource_cost_proxy` 后，核对 `membership_cost_decomposition.csv` 的八组采购目标对账、机组燃料启机成本代理、常规备用结算、联合体结算及相对零成员的差额。价格来自各组 `*_prices.csv`，常规备用容量来自 `*_dispatch.csv`，联合体结算逐时与 `*_reserve.csv` 和 `*_period_settlement.csv` 对账；来源哈希见 `membership_cost_decomposition_manifest.csv`。`market_efficiency_three_metrics.png` 及 PDF 仅展示三成员相对零成员的三个不同降幅：4,841.66、11,197.48、2,784.67 元。人工应特别检查联合体支付未与目的端机组配套报价重复计入，迁移电费未在物理运行费用中重复叠加；结算支付是转移，不可据其下降单独声称社会效率提高。图表哈希见 `market_efficiency_three_metrics_manifest.csv`。

**市场效率文献核对。** `refs/ch6_experiments/market_efficiency_note.md` 对应中文稿参考文献[53]、[54]及本地两篇全文。投稿前核对虚拟链文献的出版版本与本地作者预印本差异，并确认“社会福利”“参与激励”的引述只用于定义和机制说明；两篇文献的市场产品与本文备用联合体不完全相同，不能代替本算例的真实成本与服务质量检验。

**目的端机组物理停运。** 核对 `baseline_outageA1_network_d3p5_diagnostic.json`、`baseline_outageA2_network_d3p5_diagnostic.json`、`baseline_outageA5_network_d3p5_diagnostic.json` 中固定无迁移轨迹的名义及风电盒网络状态；这些文件只是预筛查。正式市场点为 `outage_A1_d3p5`、`outage_A2_d3p5`、`outage_A5_d3p5`，对照 `diag_demand3p5_fixed`。四组须检查 `*_status.json`、`*_independent_audit.json`、`*_dispatch.csv`、`*_reserve.csv`、`*_member_economics.csv`：停运机组不得出现在调度表，A1停运使CRVRC-1退出中标，A2停运使CRVRC-2退出中标，A5停运不改变45 MWh总中标量。`generator_outage_market_metrics.csv` 和 `generator_outage_market.png`/PDF 汇总容量、采购目标和DCO相对DR的收入；来源哈希见 `generator_outage_market_manifest.csv`。采购目标增加同时受电能量容量消失影响，不能全部写成备用价值损失。GO净收益目前仍以报价成本代理。

**截止时间的 DR 诊断图。** 看 `outputs/Figures/ch6/deadline_dr_diagnostic.png` 和同名 PDF；核对 `deadline_input_scan_metrics.csv`、`deadline_dr_capacity_bounds.csv`、五档 `deadline_*_DR_pool_status.json` 与 `deadline_dr_diagnostic_metrics.csv`。所有档位保持同一批任务量，基线处理在截止后为零；五档独立资源池 DR 收入相同，不能据此判断联合体虚拟备用对截止时间不敏感。图表来源哈希见 `deadline_dr_diagnostic_manifest.csv`。截止时段 63 档已完成 288 次候选报价求解，288 条均可行，三组各 96 条；核对 `deadline_63_DCO_offer_attempts.csv`、`deadline_63_DCO_offer_candidates.csv` 与 `deadline_63_offer_generation_status.json` 的计数和哈希。该档联合出清输入校验通过；在3.5倍备用需求下，联合SCUC和零联合体对照均被证明不可行；零联合体、基准备用需求对照也不可行。`deadline63_network_d1_diagnostic.json` 与 `baseline_network_d1_diagnostic.json` 将冲突定位到63时段固定无迁移轨迹的跨时段负荷断崖：63→64时段机组所需降出力494.57 MW，超过按每台机组下爬坡或停机最小出力取得的宽松上界350 MW；原95时段样本在相同分层诊断下可行。先看 `deadline63_fixed_baseline_cliff.png`（同名PDF），再核对三份 `deadline_63*_status.json` 与两份分层诊断JSON。该必要条件只证明固定基线不可行，不能单独解释允许重新调度的联合体工况；后者仍依赖求解器状态，IIS为非最小且不可用于单条物理归因。71 时段也已重估 288 档报价且全部可行，核对 `deadline_71_DCO_offer_attempts.csv`、`deadline_71_DCO_offer_candidates.csv` 和对应状态 JSON；3.5 倍备用需求下的 `deadline_71_status.json` 记录 180 秒限时、SCUC 状态 9、整数解数 0。该档只能归为未解，不能判为不可行。`deadline71_network_d1_diagnostic.json` 表明固定无迁移基线的 71→72 时段所需降出力 325.59 MW，低于 350 MW 宽松上界，然而基准需求名义网络 UC 仍不可行；必要条件不能充当充分条件，固定基线也不能直接证明联合体模型不可行。79 档的 288 条报价亦全部可行；`deadline_79_status.json` 记录联合 SCUC 在 180 秒内完成根节点松弛、但整数解数为 0。`deadline79_network_d1_diagnostic.json` 记录固定无迁移基线的基准需求名义网络 UC 可行；其风电盒及样本网络阶段仅限时无解。最后核对 `deadline_fixed_baseline_network_summary.csv` 及来源哈希：87 档固定基线名义网络 UC 可行、风电盒样本网络 30 秒限时无解；95 档两阶段均可行。诊断只针对固定无迁移基线，不可当作联合体市场结果。五档报价均已重估；人工先看 `deadline_offer_diagnostic.png`（同名PDF）与 `deadline_offer_diagnostic_metrics.csv`，再核对五档 `*_offer_generation_status.json`、`*_DCO_offer_attempts.csv`、`*_DCO_offer_candidates.csv` 及图表哈希。95档只有284条可行，四个不可行键值见 `deadline_offer_infeasible_attempts.csv`。95档 `deadline_95_status.json` 记录SCUC在0.1%间隙内结束、SCED最优；`deadline_95_independent_audit.json` 应为PASS。核对其 `reserve.csv` 共45 MWh、`member_economics.csv` 中DCO相对DR增量，以及 `awards.csv`、`prices.csv` 的结算来源。87档 `deadline_87_status.json` 记录180秒、SCUC状态9、零整数可行解；95档完整MIP起点被拒绝，详见 `deadline_87.log`。此档属于限时未解，不能标成不可行。可行报价段数量不能替代中标量、价格或风险损失。

**CVaR 绝对限额与 DR 外部选择。** 看 `outputs/results/ch6/risk_limit_cases.csv` 与 `risk_limit_cases_provenance.json`：总体 0、36,600、73,200、146,400、292,800 个任务的限额来自固定 14,640,000 个名义任务，池限额按任务量比例分配；CVaR 置信水平为 0.9。先看 `risk_dr_outside_option_summary.csv`，再核对五档 `risk_*_DR_pool_status.json` 和 `risk_*_DR_pool_metrics.csv` 的状态、输入哈希与每池实际限额。五档 DR 收入在数值精度内相同，这不是联合体风险敏感性结果。2% 档已完成 288 次候选报价求解，其中 284 条可行、4 条不可行，三组可行条数为 96、96、92；核对 `risk_0p02_DCO_offer_attempts.csv`、`risk_0p02_DCO_offer_candidates.csv`、`risk_0p02_offer_generation_status.json` 与零风险基准报价。两档可行报价键值集合一致，逐条价格最大绝对差约 9.2×10⁻¹² 元/MWh；这一发现仅限于事前报价。固定 3.5 倍备用需求的 2% 档已完成限时 SCUC（180 秒、gap 0.1362%）、最优固定整数 SCED、成员结算和 `risk_0p02_independent_audit.json` 独立核验。人工先看 `risk_0p02_vs_zero_diagnostic.csv/json`，再查两档 `*_status.json`、`*_reserve.csv`、`*_deadline_losses.csv` 与 `*_member_economics.csv`：已导出调度的采购目标同为 3,947,647.55 元、备用同为 45 MWh；2% 档 Gurobi 求解下界为 3,942,272.75 元，故最多 5,374.79 元的潜在降幅仍未排除。经验 CVaR 从 0 到 292,800 个任务（2% 档恰达限额）。联合市场目标未直接惩罚出清后的样本截止损失，故同成本可有不同风险轨迹；此处不可把单次 SCED 的损失或成员收入变化写成唯一、稳定的因果效果。另三个非零档0.25%、0.5%、1%现亦完成逐档报价、联合出清、SCED及PASS独立审计。人工先看新图 `risk_five_case_market.png`（同名PDF）及 `risk_five_case_market_metrics.csv`，逐档核对 `*_status.json`、`*_independent_audit.json`、`*_deadline_losses.csv`、`*_reserve.csv` 与 `*_member_economics.csv`；图表来源哈希在 `risk_five_case_market_manifest.csv`。0.25%档gap为0.0994%，0.5%和1%档均为0.1362%；非零gap档的严格下界必须从求解日志读取，不能把导出采购目标误当下界。五档经验CVaR均触及自身预算，但这只是已导出的一份调度，不是唯一风险轨迹。附图 `outputs/Figures/ch6/risk_equal_cost_diagnostic.png`（同名 PDF）把“成本和备用量相同、样本 CVaR 相差很大”的结论并排呈现；`risk_equal_cost_diagnostic_manifest.csv` 列出图与诊断表的哈希，人工应检查 2% 档下界、限时 gap 注释和“非唯一”说明是否保留，勿把相同的可行目标值标作两档最优成本相同。

**零/单联合体同口径基准。** 先看 `outputs/results/ch6/membership_baseline_metrics.csv`：`members_none` 和 `members_C1` 均为最优 SCUC/SCED，中标量均为零；采购目标名义差 2.38 元，合成求解间隙覆盖零。再查两组 `*_status.json`、`*_independent_audit.json`、`*_reserve.csv`、`*_awards.csv`；审计中的 `max_inactive_center_service_error_tasks` 应接近零，核对停用中心未凭自由时间转移影响对照。`membership_baseline_manifest.csv` 列出两组来源哈希。此处仅完成零与 CRVRC-1 单成员两点，不能代替全部八种成员组合。

## 审阅输入与模型的关键文件

| 审阅问题 | 人工应打开的文件 | 应核对的内容 |
| --- | --- | --- |
| 小时电量是否保留 | `outputs/results/ch6/dc_curve_reconstruction.csv`、`input_validation.json`、`data_preparation.json` | 每小时4个点积分与原小时电量一致；α是条件校准 |
| 风电盒是否有经验覆盖证据 | `wind_box.csv`、`wind_validation.csv`、`wind_calibration.json` | 校准目标与留出集实际覆盖率分别写，不能混同 |
| 网络参数是否被误写成IEEE标准参数 | `network_branches.csv`、`calibrated_generator_candidates.json`、`generator_parameter_provenance.json` | 30/150 MW线限和2.5倍爬坡标为研究设定 |
| 未迁移任务是否贡献备用 | `MDPI_template_ACS_en/manuscript_revised_zh.md` 式(30a)/(30b)、`code_ch6/attribution.py`、`diag_demand3_bw1_fixed_attribution.csv` | 仅已到达迁移批次支撑源端削减；样本内不可重复 |
| 目的端延期执行是否有配套 | `diag_demand3_bw1_fixed_dispatch.csv`、`diag_demand3_bw1_fixed_task_trajectory.csv`、`diag_demand3_bw1_fixed_recourse.csv` | 按实际新增负荷时段检查配套容量，并区分接收恢复能耗 |
| 收益结算是否被重复扣成本 | `code_ch6/economics.py`、`diag_demand3_bw1_fixed_member_economics.csv`、`diag_demand3_bw1_fixed_period_settlement.csv`、`DR_pool_metrics.csv` | 收入预算平衡；迁移/风险/GO成本及DR外部选择各扣一次 |
| 图片能否追溯 | `outputs/Figures/ch6/baseline_bandwidth_fixed_figure_manifest.csv`、`diag_demand3_bw1_fixed_market_diagnostic_manifest.csv`、`bandwidth_scan_manifest.csv`、`outputs/results/ch6/baseline_bandwidth_fixed_plot_metrics.csv`、`bandwidth_scan_metrics.csv` | 图题回答研究问题、输入CSV哈希与可见数值一致 |

## 当前仍须完成后才能交稿

九维逐项证据与剩余工作见 `outputs/ch6_experiment_coverage.md`，对应CSV为 `outputs/results/ch6/chapter6_nine_dimension_coverage.csv`；生成脚本按状态、SCED和独立审计核验，来源哈希见同名前缀 manifest JSON。此表只汇总代表性离散点，不替代每张图的人工视觉检查。

- 高备用需求下八种联合体成员集合已完成同口径出清及审计；仍需补齐基准需求下全部成员集合的对照，以及S1统一市场内生结算。内生 S1 已建模但本机 180 s 只得到 1.0087% 间隙的可行解，没有 SCED；当前 S0/S1 正式证据仍是网络校准与独立 DR 资源池收益，不能据此称四场景全部闭环。
- 尚未完成的敏感性维度、2×2联合对照的最后一个点及物理机组停运；`sensitivity_run_manifest.csv` 是原计划，不是结果。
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

诊断工况的CSV独立交叉核验结果现见 `diag_demand2_fixed_independent_audit.json`、`diag_demand2p5_fixed_independent_audit.json`、`diag_demand3_bw1_fixed_independent_audit.json` 和 `diag_demand1_fixed_independent_audit.json`：任务批次归属、源端交付、目的端逐时配套及收入预算平衡均通过，最大对应数值误差约在1e-9任务、1e-11 MW量级。该脚本不独立证明全网鲁棒潮流可行性，不能把局部通过写成完整模型已验证。
