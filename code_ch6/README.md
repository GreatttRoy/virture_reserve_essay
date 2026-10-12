# 第六章实验实现

`python -m code_ch6.build_review_index` 从现有审计结果生成同需求S0—S3的 `outputs/results/ch6/scenario_params.csv`、`method_metrics.csv`，并从中文稿第六章图片引用重建 `outputs/Figures/figure_manifest.md`。该索引检查正文全部正文图片的PNG、同名PDF与来源清单是否存在；检查内容是否清晰仍需人工完成。早期通信容差诊断保留原始状态及Git历史，但不再进入这两张主表。

`python -m code_ch6.analyze_dr_break_even` 不启动求解；从已审计S2/S3成员结算、基准独立DR名义下调轨迹与200元/MWh补偿，计算固定出清下的DCO/DR盈亏平衡补偿价，并导出CSV、PNG、PDF和来源哈希。该分析不能替代改变DR价格后的重新报价及联合市场出清，GO参与条件只采用报价成本代理。

同需求S2/S3双边参与图无需重新求解：先运行 `python -m code_ch6.analyze_incentives --run-id S2_d3p5 --run-id diag_demand3p5_fixed --output incentive_S2_S3_same_demand.csv`，再运行 `python -m code_ch6.plot_s2_s3_bilateral_incentive`。正值只表示固定联合体收入下存在可同时覆盖DCO独立DR选择及GO报价成本代理的内部再分配；不是现行分配已满足，也不是GO真实利润。

`python -m code_ch6.analyze_go_activation_cost` 仅后处理S2/S3已审计出力及机组五段能量报价，给出每个配套机组时段在“全额调用且其余出力固定”下的条件性增量能量报价成本。输出 `GO_conditional_activation_periods.csv`、`GO_conditional_activation_summary.csv` 和来源哈希清单。此值不含启停、网络再调度、机会成本、调用概率或调用能量结算，也不是经实测的燃料成本；不可拿备用容量收入减去它宣称真实利润。

`python -m code_ch6.analyze_risk_pairwise_bounds` 仅读取五档CVaR已审计市场指标和各自状态哈希，对10组采购目标最优性区间逐对作方向检验，输出 `risk_pairwise_objective_bounds.csv` 及来源清单。当前10组区间均跨零；报价随风险档重估，不能把跨档差额当成固定报价下风险约束的单独效应。

`/opt/anaconda3/envs/env_gurobi/bin/python -u -m code_ch6.certify_joint_corner` 不启动求解，检查105 MW、0.02倍带宽的单因素最优工况与0.02倍配套申报上限联合角点：报价、物理输入、24,192条基线功率和初始任务批次相同，288个GO报价段仅收紧容量。程序据可行域包含关系把单因素最优目标作为联合角点下界，与固定整数SCED可行上界组成 `joint_bandwidth_availability_corner_bounds.csv`，另保存状态、审计及源码哈希。该证书只收紧采购目标界，不证明限时导出的0 MWh就是最优中标量。`python -m code_ch6.plot_scan_metrics --group joint --allow-partial` 将该角点标为灰色有界可行解。

限时SCUC的整数解经固定整数SCED连续重优化后，目标可能严格下降。`run_consortium.py` 记录原SCUC目标、原下界、SCED改善额和更新后的相对界差；仅当SCED目标高于原可行目标或低于原下界（超过数值容差）时隔离结果。原求解器间隙仍保留，不能以SCED改善额自动宣称中标结构最优。

`/opt/anaconda3/envs/env_gurobi/bin/python -u -m code_ch6.audit_normalized_variables` 构建完整3.5倍需求S3模型但不调用优化器，核对147,521个变量分属22类：功率/备用/网络量除以100 MW，任务和CVaR量除以10万个任务，选择与参与比例无量纲；已导出SCUC目标与1万元尺度对账。生成 `normalized_variable_inventory.csv` 和输入/源码哈希JSON。这是变量家族与尺度声明的审计，逐式系数的量纲仍需人工检查。

`/opt/anaconda3/envs/env_gurobi/bin/python -u -m code_ch6.audit_full_sced_prices --time-limit 90` 固定 `diag_demand3p5_fixed_SCED.sol` 中的整数变量，重建完整96时段连续SCED并核对目标与导出对偶价，再对区域3的40、42、47时段各作±0.01 MW备用需求扰动。三点左、右差分分别为230和302元/MWh；47时段的重建对偶价263.06元/MWh不同于原导出302元/MWh但处于区间内。该脚本生成CSV和来源清单，说明这些点存在对偶退化或价格拐点；成员结算依赖选定的对偶价。它不重新求SCUC，也不证明其他时段价格唯一。
`python -m code_ch6.plot_full_sced_price_audit` 仅读取上述CSV，绘制局部价格区间、原导出对偶价和重建LP对偶价，生成PNG/PDF及图表来源清单。
`/opt/anaconda3/envs/env_gurobi/bin/python -u -m code_ch6.audit_full_sced_prices --service-window --time-limit 120` 将有限差分覆盖40—47全部8个服务时段，结果另存 `diag_demand3p5_fixed_full_SCED_price_service_window.csv`。`python -m code_ch6.analyze_price_envelope` 读取该表和原成员逐时结算，保持中标量、成本、分配权重不变，计算独立逐时价格区间求和形成的保守成员收益包络；`python -m code_ch6.plot_price_envelope` 生成相应图。区间端点未证可同时成为一组对偶价，该核算不重新求解市场，也不证明实际GO成本或唯一结算价格。

使用 `/opt/anaconda3/envs/env_gurobi/bin/python`。旧 `code/` 仅用于历史结果审计及任务单位参考。

```sh
/opt/anaconda3/envs/env_gurobi/bin/python -u -m code_ch6.prepare_data
/opt/anaconda3/envs/env_gurobi/bin/python -u -m code_ch6.audit_legacy
/opt/anaconda3/envs/env_gurobi/bin/python -u -m code_ch6.verify_model_boundary
/opt/anaconda3/envs/env_gurobi/bin/python -u -m code_ch6.collect_references
/opt/anaconda3/envs/env_gurobi/bin/python -u -m code_ch6.prepare_network
/opt/anaconda3/envs/env_gurobi/bin/python -u -m code_ch6.validate_inputs
/opt/anaconda3/envs/env_gurobi/bin/python -u -m code_ch6.plot_diagnostics
```

`config.json` 固化研究设定。数据输出保留原始来源、哈希、单位、样本身份及转换关系。单次和整批预算为 900 s、7200 s。

协议及目前的模型核验问题见 `outputs/ch6_experiment_protocol.md`。正式实验需通过模型门槛；`verify_model_boundary` 当前是反例诊断，不是完整模型的通过测试。

归属及定价核验：

```sh
/opt/anaconda3/envs/env_gurobi/bin/python -u -m code_ch6.verify_attribution
/opt/anaconda3/envs/env_gurobi/bin/python -u -m code_ch6.verify_pricing
```

`attribution.py` 接收归一化任务数量，处理固定或内生到达的容量归属。`scaling.py` 提供量纲恢复和完整线性模型的固定整数 SCED 重求解；不会删除不支持的非线性或指示约束来获得价格。模块核验不代表完整 96 时段模型已实现。

`unit_commitment.py` 实现式（61）—（78），包括凸分段线性电能量成本。核验命令：`/opt/anaconda3/envs/env_gurobi/bin/python -u -m code_ch6.verify_unit_commitment`。96 时段核验使用合成机组，不是论文算例；结果见 `uc_module_validation.json`。尚需连接实际网络、任务和鲁棒调用约束。

`robust_network.py` 实现共同仿射分担、两状态调用、跨时段鲁棒爬坡及盒式鲁棒线路约束。核验命令：`python -m code_ch6.verify_box_support` 和 `python -m code_ch6.verify_robust_network`（均使用 env_gurobi）。96 时段两节点核验枚举 768 个状态顶点；不是完整 IEEE14 实验。

`task_queue.py` 以归一化任务数量实现单批 N/M 队列、在途量、名义截止及经验 CVaR。`python -m code_ch6.verify_task_queue` 检查零迁移与延迟迁移的任务守恒和已知 CVaR。通信模块必须另行提供合法到达时段及传输区间约束；当前队列核验不代表该通信联接已经完成。

`communication.py` 以迁移任务数量分解到达时段，保留固定整数后的传输区间，两端能耗各计一次。`python -m code_ch6.verify_communication` 核验零带宽、两种到达偏移及 SCED 下界。通信上下边界均留 1e-4 时段保守数值裕度，求解可行性容差收紧至 1e-9；正式解必须通过 `audit_arrivals`，否则不导出有效结果。该裕度会排除靠近整数时段分界的极少量任务，不是物理传播参数。通信核验中的长传播距离仅用于测试，不是实验参数。

`joint_model.py` 连接机组、通信、任务、归属及鲁棒网络，接收外部可行计划生成的 DCO/GO 报价。`python -m code_ch6.verify_joint` 完成 8 时段两节点端到端核验：零带宽虚拟备用为 0，开放带宽为 10 MW。核验报价是合成输入；IEEE14 参数标定、可行报价生成和 DR 基线尚待实现。

`demand_response.py` 实现式（41）—（43）的无迁移 DR 机会收益优化。同一资源池每时段方向互斥，名义样本收入用于目标，误差样本收入分别保留，不宣称等于名义收益。`python -m code_ch6.verify_dr` 验证零补偿、已知最优收入、反弹电量守恒和方向互斥。实际实验补偿及调用窗口尚待明确来源或标注研究设定。

`python -m code_ch6.prepare_generators` 从本地蔡帜等论文附表 A1/A2 提取 23 台机组原始参数，另存 8 台 IEEE14 候选机组与 0.4 缩放记录。候选参数尚需出版 PDF 数值核验、初始出力及线路限额标定，不是最终实验参数。

391 个 A1/A2 原始数值已与出版 PDF 提取文本逐项核验。`python -m code_ch6.audit_ramp_box` 检查盒式误差跨时段爬坡必要条件；原 0.4 容量/爬坡同时缩放的候选失败，所需爬坡倍率至少约 2.109。后续测试 2.5 倍候选作为显式快速爬坡研究设定，不能归称为原文参数。

`python -m code_ch6.calibrate_baseline` 使用实际重构负荷、21 个样本（含名义）和风电盒求 IEEE14 无迁移校准基线。快速爬坡倍率 2.5、区域3割集支路限额30 MW、其他支路150 MW均为明确研究设定。当前实例获得最优解，约25 s；不是 S1 最优 DR，也不代表联合体模型已完成。参数和状态分别保存在 calibrated_generator_candidates.json、baseline_calibration_status.json。

`python -m code_ch6.run_dr_baselines` 在实际任务样本上计算三个资源池 DR 最优机会收益，参数见 market_research_settings.json。按词典序先最大名义收入、再最小化无必要调节；结果与全样本功率轨迹已保存。当前是资源池最优解，尚未核验电网可行性，不得直接当作正式 S1。

`python -m code_ch6.calibrate_baseline --dr` 固定三个资源池的最优DR轨迹，以S0相同初始出力、风电盒、线路和备用需求进行网络校核。当前通过，并保存固定整数SCED价格。系统采购目标不包括外部DR补偿，比较系统成本和支付时必须单列DR补偿，不能混用。

`python -m code_ch6.run_s1_joint_dr --run-id S1_eventonly_120s --time-limit 120 --threads 4 --lp-method 1` 实现无迁移的统一市场内生 S1：三资源池任务队列、零截止风险、付费时窗下调、事件前提前处理与事件后回补、机组及风电盒网络共同优化；目标为归一化机组电能量与备用采购费用加名义 DR 补偿。程序拒绝覆盖已有运行 ID，重试须另取 `S1_...` 名称。当前 `S1_eventonly_120s` 已达到 SCUC 0.1% 阈值、固定整数 SCED 最优；用 `python -m code_ch6.audit_s1_joint_dr --run-id S1_eventonly_120s` 复核 24,192 条轨迹及输入/源码哈希，再用 `python -m code_ch6.plot_s1_joint_dr --run-id S1_eventonly_120s` 从 CSV 绘制正式 S1 图。结果为事件下调 7.09624 MWh、名义补偿 1,419.25 元，含补偿采购目标比 S0 低 7,896.35 元。此前 `S1_joint_DR` 为 180 秒限时未达阈值的诊断；`S1_dualsimplex_90s` 因允许事件外免费下调而只作为缺陷诊断，不得用于正式结论。原始 S1 导出未包含风电再调度量；下述同输入新运行补齐了这项审计。

在 3.5 倍区域3正备用需求下的同条件 S1 使用 `python -m code_ch6.run_s1_joint_dr --run-id S1_d3p5_barrier --reserve-demand-factor 3.5 --time-limit 90 --threads 4 --lp-method 1 --sced-method 2 --sced-time-limit 90`。该工况已达SCUC 0.1%阈值，屏障法固定整数SCED最优；`audit_s1_joint_dr --run-id S1_d3p5_barrier` 的独立审计为PASS。`python -m code_ch6.plot_s1_s3_high_demand` 从三组状态、审计和最优性界生成同需求比较图；S1最优性区间跨过S3目标，不能判定DR与联合体孰优。前一次双单纯形SCED限时未解的 `S1_d3p5_eventonly` 仅保留状态及日志。审计脚本若发现当前源码哈希与旧运行不一致，会从Git历史检索与状态所载SHA256完全相同的版本；这是历史来源核验，不修改原始求解状态。

`python -m code_ch6.audit_s1_network_nominal --run-id S1_eventonly_120s` 与 `--run-id S1_d3p5_barrier` 进一步从导出的 CSV 独立重建 96 时段名义功率平衡、PTDF 线路潮流、机组爬坡和区域备用，并按分段成本、启机、备用、DR 补偿重算 SCED 目标。两档均为 PASS，目标误差小于 10⁻⁷ 元。该脚本只核对名义状态；完整 S1 风电盒核验见下一段。

新增 `S1_base_robust_export` 和 `S1_d3p5_robust_export` 两次同输入重算，分别沿用基准与3.5倍备用需求。`run_s1_joint_dr` 现在在 SCED 最优后额外导出 `*_robust_recourse.csv`，记录 21 样本×96 时段×8 机组的风电分担系数及再调度量。分别运行 `python -m code_ch6.audit_s1_robust_box --run-id S1_base_robust_export` 与 `--run-id S1_d3p5_robust_export`，独立重建盒式误差支撑函数，逐样本复算风电不确定性下的功率平衡、线路最坏潮流、机组出力、备用响应和爬坡；两档均为 PASS。新运行的任务审计及名义网络目标重建也均通过，采购目标和DR电量与旧运行一致。该审计只覆盖无联合体 S1 的状态0，不覆盖S2/S3的联合体事故状态。高需求区间图已改用 `S1_d3p5_robust_export` 状态及其风电盒审计。

`python -m code_ch6.diagnose_high_demand_capacity` 不启动求解，从机组正备用申报上限、半小时响应上限、服务时窗和三组求解状态构造时段0容量必要条件。区域3直接正备用最多126 MW，虚拟备用此时为0；3.625、3.75、4倍需求点分别缺0.875、5.25、14 MW，故有独立于非最小IIS的不可行证明。结果及源哈希见 `high_demand_capacity_infeasibility.csv` 和同名 manifest。

`python -m code_ch6.audit_joint_robust_box --run-id diag_demand3p5_fixed` 从已导出的 `dispatch.csv`、`recourse.csv` 和 `task_trajectory.csv` 独立重建风电盒精确支撑函数，复核 21 样本×96 时段下正常状态0与联合体调用状态c的功率平衡、线路限额、机组响应、容量和爬坡。S2基准 `diag_baseline_bw0p1_fixed`、S3基准 `diag_demand1_fixed`、105 MW `diag_demand3_bw1_fixed` 及122.5 MW `diag_demand3p5_fixed` 均为 PASS，各自保存 `*_robust_box_audit.json`。导出 CSV 在 Git 中由 CRLF 转为 LF；审计仅在重新构造 CRLF 后 SHA256 与求解状态完全一致时接受，并记录这一来源变换。物理输入按当前文件复核并记录哈希；另 35 组需求、带宽、配套上限、报价加成、迁移能耗、成员消融、风险限额、任务负载、截止时间及机组停运档位也已通过；逐组残差见 `outputs/results/ch6/joint_robust_box_audit_summary.csv`。脚本按状态文件核验任务样本相对路径与哈希，机组停运按状态文件排除相应机组；另有 7 组早期或已被替代的工况仅在 `joint_robust_box_historical_diagnostics.csv` 中保留网络数值复核，不纳入正式图表证据。未列入正式汇总表的其他档位仍未获得此项独立审计。

`python -m code_ch6.plot_dr_network_check` 从已保存的 S0、固定 DR 网络校核及资源池结果生成 `outputs/Figures/ch6/S0_S1_DR_network_check.png`、PDF、来源哈希清单和 `outputs/results/ch6/S0_S1_DR_network_metrics.csv`。只复绘与复核已有 CSV，不重新求解。图中的采购目标差额与 DR 外部补偿为不同口径，不能合计为社会净成本。`python -m code_ch6.audit_dr_network` 对 24,192 条中心—时段—样本轨迹独立复算任务守恒、处理上限、功率恒等式、容量和名义补偿，并核对 S0/固定 DR 网络校核的 7/9 个输入哈希；结果为 `S0_S1_DR_independent_audit.json`。该审计没有独立重建电网鲁棒约束，网络可行性仍由最优求解状态支持。

`python -m code_ch6.diagnose_task_load_capacity` 对2倍任务量、3.5倍备用需求的现有不可行工况重建正常状态96时段净负荷，并以全部报价容量作为虚拟备用的宽松上界。36个时段满足“净负荷+常规备用下界>总装机上限”，最大缺口在时段35为75.925 MW；该时段不在虚拟备用服务窗口。证书CSV及来源manifest在 `outputs/results/ch6/task_load_2p0_aggregate_capacity_certificate*`。这是当前正常状态固定无迁移基线模型的必要条件证明，不表示另一种允许正常状态重新排程的模型必然不可行。

`python -m code_ch6.prepare_task_load_scan` 在保持任务单位电耗、处理上限和 96 时段截止不变的条件下，按 0.5、1、1.5、2、3、4 倍重建各中心的单批任务样本及无迁移基线，逐中心检查任务守恒与处理上限。`outputs/results/ch6/task_load_inputs/` 为输入候选文件，`task_load_input_scan_metrics.csv` 记录截止损失和哈希，`task_load_dr_capacity_bounds.csv` 给出各资源池、样本的无迁移处理能力下界。3、4 倍下部分样本超过无迁移处理上限，因此零风险阈值下的 DR 外部选择不可行；这不能单独推断联合体模型不可行。每个档位须分别重新优化 DR 外部选择与 DCO 报价，不能复用基准报价出清。

任务负载档位逐档运行：`python -m code_ch6.run_dr_baselines --run-id task_load_0p5 --task-load-factor 0.5` 先求同样本的 DR 外部收益；`python -m code_ch6.generate_dco_offers --run-id task_load_0p5 --task-load-factor 0.5 --validate-only` 可只检查报价输入，去掉 `--validate-only` 才启动约 288 次候选报价求解；随后 `python -m code_ch6.run_consortium --scenario S3 --run-id task_load_0p5 --changes-json '{"task_load_factor":0.5,"reserve_demand_factor":3.5}' --validate-only` 核验报价与输入哈希。当前已完成 0.5、1、1.5、2 倍的三资源池 DR 求解；0.5 倍有 183 条可行报价，1.5 与 2 倍各有 288 条可行报价。复现0.5倍档的起点与完整市场：先运行 `python -m code_ch6.diagnose_deadline_network --task-load-factor 0.5 --deadline-period 95 --reserve-demand-factor 3.5 --time-limit 60 --export-joint-mip-start`，再用 `python -m code_ch6.run_consortium --scenario S3 --run-id <新运行ID> --input-case-id task_load_0p5 --changes-json '{"task_load_factor":0.5,"reserve_demand_factor":3.5}' --mip-start outputs/logs/ch6/taskload0p5_network_d3p5_joint_integer_start.sol --time-limit 120 --threads 4 --export-time-limited-incumbent --skip-iis`；使用新运行ID以免覆盖已审计结果。随后依次运行 `evaluate_consortium`、`audit_scenario`、`audit_joint_robust_box`。 0.5、基准与1.5倍联合市场结果均达到0.1% SCUC间隙、固定整数SCED最优，并通过任务/成员和双状态网络独立审计；0.5倍通过固定基线鲁棒网络的零迁移整数起点 `taskload0p5_network_d3p5_joint_integer_start.sol` 取得，原三次限时无解保留为历史诊断。2倍联合模型在预处理阶段被证明不可行。0.5 倍的第三次运行 ID 为 `task_load_0p5_from1p5`，其 `input_case_id` 指向 `task_load_0p5` 的已重估报价；评价与审计程序按此字段核验报价文件。运行 `python -m code_ch6.plot_task_load_dr_boundary` 可重建 DR 诊断图；运行 `python -m code_ch6.plot_task_load_market` 可重建三个市场点与不可行边界图、`task_load_market_status_metrics.csv` 和来源清单。旧0.5倍限时无解属于被新结果覆盖的历史诊断；不能按不同任务总量的系统目标差额判定效率。

`python -m code_ch6.diagnose_deadline_network --task-load-factor 2 --deadline-period 95 --reserve-demand-factor 3.5 --time-limit 60` 可重建固定无迁移基线的名义网络诊断。输出的聚合必要条件是时段 41 净负荷 955.72 MW 加常规上备用 132.50 MW，超过机组总上限 998.80 MW 达 89.42 MW；基准需求下也超出 1.92 MW。这只排除固定无迁移轨迹，不证明允许任务迁移的联合模型不可行。联合模型另用 `task_load_2p0_iis` 独立复算，预处理返回不可行；60 秒 IIS 搜索只产生 274,927 条约束、116,325 个变量边界的非最小冲突集，未定位最小冲突。具体输出见 `taskload2p0_network_d3p5_diagnostic.json`、`task_load_2p0_iis_status.json` 及对应日志。

市场效率三口径复核：`python -m code_ch6.analyze_resource_cost_proxy` 对八个高需求成员集合的固定整数SCED目标逐项对账，并按分区备用边际价格、机组直接备用及联合体中标容量重建逐时结算支付；`python -m code_ch6.plot_market_efficiency_metrics` 生成采购目标、备用结算支付与燃料启机成本代理三项降幅对照图。三成员相对零成员分别下降 4,841.66、11,197.48、2,784.67 元。三项不可相加，结算支付是主体间转移，燃料启机只是模型代理；不得把其中任何一项单独解释为已证明的社会效率增益。

目的端机组物理可用性对照与配套申报上限扫描不同。`python -m code_ch6.diagnose_deadline_network --baseline-task --deadline-period 95 --outage-generator A1 --reserve-demand-factor 3.5 --time-limit 60` 可先筛查移除机组后的固定基线；A1、A2、A5三个单机停运的名义及风电盒网络诊断均可行。联合出清用 `python -m code_ch6.run_consortium --scenario S3 --run-id outage_A1_d3p5 --changes-json '{"reserve_demand_factor":3.5,"generator_outage":"A1"}' --threads 4 --time-limit 120 --export-time-limited-incumbent --skip-iis`；A2、A5替换相应机组名及运行ID。`generator_outage` 将该机组从电能量、常规备用与联合体配套报价中一并移除，表示日前计划开始前的全日停运，保持其他输入和报价不变。三个市场工况均达到0.1% SCUC间隙阈值、固定整数SCED最优，并通过成员收益和独立CSV审计。`python -m code_ch6.plot_generator_outage` 输出四工况CSV、PNG/PDF和哈希清单。A1、A2停运使总虚拟备用分别从45 MWh降至24和35.25 MWh；A5停运总量仍为45 MWh。系统采购目标变化还包含机组电能量容量的影响，不可全归因于虚拟备用。

`python -m code_ch6.diagnose_deadline_joint_bound` 不启动求解，对63档联合模型的正常状态固定基线独立重算63→64时段净负荷降幅及机组可实现的宽松下降界。所需下降494.57 MW，大于逐台15分钟下坡或停机最小出力上界之和350 MW，必要缺口144.57 MW；证书及来源哈希见 `deadline_63_joint_ramp_certificate.json`。此证明只适用于当前正常状态固定基线的模型。

87档可复现起点：`python -m code_ch6.diagnose_deadline_network --deadline-period 87 --reserve-demand-factor 3.5 --time-limit 90 --export-joint-mip-start`，再以 `--run-id <新ID> --input-case-id deadline_87 --changes-json '{"deadline_period":87,"reserve_demand_factor":3.5}' --mip-start outputs/logs/ch6/deadline87_network_d3p5_joint_integer_start.sol --time-limit 120 --export-time-limited-incumbent` 运行 `run_consortium --scenario S3`。现有 `deadline_87_fixedstart` 为0.688%间隙有界结果，SCED最优且独立审计通过；运行 `python -m code_ch6.plot_deadline_market_bounds` 可绘制87/95目标区间与63/71不可行、79未解状态，并导出87档目标下界减95档可行目标的严格正差额CSV。79档同法诊断在3.5倍需求下固定基线鲁棒网络不可行，未生成零迁移起点，联合模型仍未解。

79档又按逐时虚拟报价上限72 MW把固定正常状态区域3直接备用放宽至50.5 MW，得到鲁棒网络可行解；`diagnose_deadline_network --deadline-period 79 --reserve-demand-factor 1.442857142857143 --time-limit 50 --export-joint-mip-start --uc-only-start` 导出2304项机组开停候选起点，不固定通信迁移选择。以此在正式联合模型中设 `--mip-focus 1 --time-limit 120` 重试，求解器拒绝该起点，限时后仍为状态9、整数解0。运行 `python -m code_ch6.summarize_deadline79_trial` 可核对日志、起点、模型输入和输出哈希；该试跑不证明可行或不可行，不再在本机延长同类全模型求解。

`python -m code_ch6.prepare_deadline_scan` 保持同一批任务量，按截止时段 63、71、79、87、95 重排无迁移基线并核验任务守恒及处理能力。`python -m code_ch6.run_dr_baselines --run-id deadline_63 --deadline-period 63` 使用对应样本和真实截止时段求独立 DR 外部选择；五档均已完成，收入在数值精度内相同。`python -m code_ch6.plot_deadline_dr_diagnostic` 生成任务时序与 DR 收入诊断图。`python -m code_ch6.generate_dco_offers --run-id deadline_71 --deadline-period 71 --validate-only` 只检查报价输入；去掉校验选项后逐档重算报价，再用 `python -m code_ch6.run_consortium --scenario S3 --run-id deadline_71 --changes-json '{"deadline_period":71,"reserve_demand_factor":3.5}' --validate-only` 核验出清输入。五个截止档位均已完成各288次候选报价求解；63、71、79、87档各288条可行，95档284条可行（CRVRC-3的u5→v6、时段44—47四条不可行），对应CSV、状态JSON和输入哈希可复核。运行 `python -m code_ch6.plot_deadline_offers` 生成事前报价数量及均价的CSV驱动诊断图；不能将其当作联合市场结果。95档用原基线可行解作MIP起点，SCUC达到0.1%间隙阈值，SCED最优并通过独立审计；63档联合模型不可行，71、79和87档经各180秒限时均无整数解；71档后续由更宽松的35 MW名义网络UC不可行及逐时虚拟报价上限72 MW补得联合模型不可行证书。87档使用95档完整MIP起点，但变量集合不匹配且违反新的截止约束，求解器拒绝；其状态为未解而非不可行。运行 `python -m code_ch6.summarize_deadline_network` 可生成五档固定无迁移基线的名义UC及风电盒网络状态表；87档名义可行、鲁棒阶段30秒限时无解，95档两阶段均可行。63档在3.5倍备用需求下，联合SCUC与零成员对照均返回不可行；基准备用需求的零成员对照也不可行。`python -m code_ch6.diagnose_deadline_network --deadline-period 63 --reserve-demand-factor 1` 与 `--baseline-task` 对照显示固定无迁移轨迹的63→64时段所需降出力494.57 MW，超过逐台宽松上界350 MW，原95时段轨迹可行。`python -m code_ch6.plot_deadline_feasibility` 输出该断崖的PNG/PDF及哈希清单。71档联合SCUC使用3.5倍备用需求、4线程、180秒和部分整数MIP start，根节点线性松弛耗尽限时，无整数可行解；单独看限时状态仍属未解；运行 `python -m code_ch6.certify_deadline71_relaxation` 核对当前报价总上限72 MW，使正式直接备用至少50.5 MW，严格高于已证明不可行的35 MW名义网络UC松弛模型。该证书只适用于当前固定正常状态模型。`python -m code_ch6.diagnose_deadline_network --deadline-period 71 --reserve-demand-factor 1` 显示固定基线71→72时段所需降出力325.59 MW，低于350 MW宽松上界，但名义96时段网络UC仍返回不可行；必要上界未被违反不能推断可行，但结合正常状态固定基线、逐时虚拟报价上限与更低的35 MW直接备用松弛模型，可证明当前联合模型不可行。79档固定基线名义网络UC状态2、有4个可行解；加入风电盒及样本网络后的30秒限时诊断无解，不能判为不可行。其3.5倍需求联合SCUC在180秒内完成根节点松弛与部分割平面，但没有整数可行解，状态9。`--input-case-id` 可在不同输出run-id下复用同一已校验的DR和报价输入；`--skip-iis` 供已知非最小IIS无信息量的诊断工况使用。

`python -m code_ch6.prepare_risk_scan` 从固定名义任务总量构造 0、0.25%、0.5%、1%、2% 五档**绝对**CVaR任务损失限额，并按各资源池任务量比例分配事前报价/DR 限额。`python -m code_ch6.run_dr_baselines --run-id risk_0p01 --risk-limit-fraction 0.01` 已用于逐档 DR 重估；五档均完成，名义收入未变。`python -m code_ch6.generate_dco_offers --run-id risk_0p01 --risk-limit-fraction 0.01 --validate-only` 检查报价输入，去掉校验选项后才逐档求约288个候选报价；随后 `python -m code_ch6.run_consortium --scenario S3 --run-id risk_0p01 --changes-json '{"risk_limit_fraction":0.01}' --validate-only` 检查出清输入，去掉校验选项后才启动归一化 SCUC/SCED。联合模型使用全局绝对限额，事前资源池使用分摊限额；两者不能混同为同一个 CVaR 值。0.25%、0.5%、1%、2%四个非零 CVaR 限额档均完成各288次候选报价求解，每档284条可行、4条不可行，三组分别为96、96、92条；各档均有单独的报价、DR输入及来源哈希。固定3.5倍备用需求的四个非零档均用零限额基准整数解作起点，获得可行SCUC、最优固定整数SCED、成员结算和PASS独立审计；0.25%档达到0.1%间隙阈值，0.5%、1%、2%档各180秒限时，gap 0.1362%。运行 `python -m code_ch6.plot_risk_limit_scan` 可生成五档CSV驱动图、严格下界和来源哈希。五档已导出调度的采购目标同为3,947,647.55元、备用同为45 MWh，经验CVaR依次为0、36,600、73,200、146,400、292,800个任务；除零限额外，仍不能由相同可行成本推断相同最优成本或唯一风险轨迹。`python -m code_ch6.analyze_risk_degeneracy` 保留零与2%档的详细双点复核；它从求解日志提取非零gap的严格下界，避免把容差内最优的可行目标误当下界。

`python -m code_ch6.summarize_risk_dr` 从五档已保存的 DR 状态、CSV 和限额清单核验哈希及限额，再生成 `outputs/results/ch6/risk_dr_outside_option_summary.csv` 供人工逐池复核；不启动求解。

`python -m code_ch6.verify_membership_inputs` 检查三个联合体的八种成员集合：未入选中心保留且固定无迁移样本基线，未入选机组保留常规电能量与直接备用资格，虚拟报价和迁移链路按成员删去。已用 `python -m code_ch6.run_consortium --scenario S3 --run-id members_none --changes-json '{"active_consortia":[]}' --time-limit 90` 与 `--run-id members_C1 --changes-json '{"active_consortia":["CRVRC-1"]}'` 完成零/单成员同口径基准；两组均通过成员结算与独立CSV审计。`python -m code_ch6.summarize_membership_baseline` 输出 `membership_baseline_metrics.csv` 及哈希清单。两组虚拟备用均未中标，2.38元采购目标差额在求解间隙内；其他成员组合仍待完成。

高需求成员消融采用同一S3输入、3.5倍备用需求。零成员、三个单成员、三个双成员及三成员共八组均通过固定整数SCED和独立审计。三个单成员组从 `members_none_d3p5_incumbent.sol` 暖启动，双成员组分别从其成员的单组解暖启动，三成员组从 `diag_demand3p5_fixed_incumbent.sol` 暖启动；Gurobi在当前模型中重新检验候选起点。`members_C2C3_d3p5` 使用 `--export-time-limited-incumbent` 保存90秒限时可行解，MIP间隙0.1912%，其余七组达到0.1%阈值。程序禁止暖启动文件与当前输出文件同路径，以防哈希被覆盖。运行 `python -m code_ch6.summarize_membership_high_demand` 再运行 `python -m code_ch6.plot_membership_high_demand` 可重建八组差额界限与图11；对应输入和图表哈希由manifest记录。零成员对三成员采购目标下降4,841.66元，保守下界899.66元；其他组相对零成员的方向未超出误差界。仅CRVRC-1组DCO净收益比独立DR高512.85元，加入CRVRC-2后变为−253.41元。另用 `{"active_consortia":[],"inactive_center_policy":"flexible","reserve_demand_factor":3.5}` 完成无成员但允许本地调度控制组，禁止迁移和虚拟备用；其标称采购目标与固定基线组相同，但误差界不允许断言调度价值严格为零。真实资源成本效率仍待核定。

`python -m code_ch6.analyze_resource_cost_proxy` 从八组SCED出力及逐档报价CSV独立重建分段燃料、启机、直接备用、配套GO、DCO基础报价和加成；全部对账误差小于$10^{-4}$元。`python -m code_ch6.plot_membership_cost_decomposition` 绘制图12。三成员相对零成员的燃料+启机费用低2,784.67元，但该值仍是标定模型的运行成本代理，不涵盖真实备用机会成本及未计价的服务质量变化。迁移能耗已经进入数据中心负荷和发电费用，不能将成员结算中的迁移电费再次加到系统成本。完整的社会配置效率论证仍待真实资源成本证据。

迁移能耗费用敏感性须逐点重算DCO可行报价，不能沿用基准报价。以下示例为0.5倍双端传输能耗；2倍点将`0p5`和`0.5`替换为`2`。每次报价生成显示三组各96个候选的进度，随后单工况SCUC/SCED有900秒上限和求解日志。DR没有迁移，外部收益输入保持不变。

```sh
/opt/anaconda3/envs/env_gurobi/bin/python -u -m code_ch6.generate_dco_offers --run-id migration_energy_0p5 --migration-energy-factor 0.5
/opt/anaconda3/envs/env_gurobi/bin/python -u -m code_ch6.run_consortium --scenario S3 --run-id migration_energy_0p5 --changes-json '{"reserve_demand_factor":3.5,"migration_energy_factor":0.5}' --threads 4
/opt/anaconda3/envs/env_gurobi/bin/python -u -m code_ch6.evaluate_consortium --scenario S3 --run-id migration_energy_0p5
/opt/anaconda3/envs/env_gurobi/bin/python -u -m code_ch6.audit_scenario --run-id migration_energy_0p5
/opt/anaconda3/envs/env_gurobi/bin/python -m code_ch6.plot_migration_energy_scan
```

每个敏感性点的`*_offer_generation_status.json`记录报价、任务样本、中心和DR输入哈希。出清器要求这些哈希匹配，结算器按同一能耗系数重新核算实际迁移费用；CSV审计再次检查费用因子。`migration_energy_scan_manifest.csv`列出图所依据的全部输入。该扫描只改变模型中的双端传输电耗，不包含机会成本或截止风险的同步缩放。

`python -m code_ch6.build_experiment_coverage` 根据现存的SCUC状态、固定整数SCED、独立CSV审计和代表图，生成 `outputs/ch6_experiment_coverage.md`、`outputs/results/ch6/chapter6_nine_dimension_coverage.csv` 及来源哈希清单。这里九维中的“迁移成本”以双端传输能耗系数作已执行的操作化扫描；`sensitivity_run_manifest.csv` 另列的通用 `migration_cost_factor` 仍只是计划项，不能算作第十个已完成维度。覆盖表只列代表性离散点，不替代完整计划或交稿前的人工审图。

同一122.5 MW区域3正备用需求下的窄带宽S2补算使用 `python -m code_ch6.run_consortium --scenario S2 --run-id S2_d3p5 --changes-json '{"reserve_demand_factor":3.5}' --time-limit 120 --threads 4 --mip-focus 1 --mip-start outputs/logs/ch6/diag_demand3_bw0p1_fixed_incumbent.sol --export-time-limited-incumbent --skip-iis`。该运行SCUC达到0.1%间隙阈值，固定整数SCED最优，成员结算、独立任务审计和双状态风电盒网络审计均通过。运行 `python -m code_ch6.plot_s1_s2_s3_high_demand` 可由现有CSV重建常规备用、内生DR、窄带宽S2及宽带宽S3的同需求区间图；图内保留S1/S2目标区间与S3重叠的未判定边界。S2中标10.18 MWh，S3中标45 MWh；不能把两组可行目标的差额当作已证实的最优降本量。

若只需收紧现有市场点的SCUC最优下界，可用新的 `--bound-only` 诊断模式，配合独立 `--run-id` 与原有可行解 `--mip-start`；它在SCUC结束后立即保存目标、下界、间隙和整数可行解，不重复运行约40秒的固定整数SCED，也不导出定价结果。正式图仍须引用已经通过SCED及独立审计的运行。此前一次未启用该模式的120秒 `MIPFocus=3` 试跑未改善S2下界，进入重复SCED后被中断；日志、状态和可复算摘要分别见 `S2_d3p5_boundfocus.log`、`S2_d3p5_boundfocus_status.json`、`S2_d3p5_boundfocus_interruption.json`，不得作为正式市场结果。

`/opt/anaconda3/envs/env_gurobi/bin/python -u -m code_ch6.audit_consistent_price_vectors --time-limit 120 --epsilon-MW .01` 在完整96时段固定整数SCED LP中同步扰动40—47时段备用需求并恢复原问题，保存实际取得的同一最优解的8时段价格向量。`python -m code_ch6.analyze_consistent_price_settlement` 将各组8时段联合价格向量代入原中标量和逐时分账权重，输出成员收益及来源manifest。该检验并未穷尽全部最优对偶向量，也不定义市场价格择优规则。
`python -m code_ch6.plot_consistent_price_vectors` 从上述审计CSV生成价格向量与成员收益对照PNG/PDF，核验来源哈希及三次恢复后的8时段价格一致。

`python -u -m code_ch6.audit_joint_price_income_bounds --time-limit 120 --epsilon .01` 固定原整数选择，按逐时“中标MW×DCO分账权重”联合扰动8个区域3正备用需求右端项，计算完整SCED目标的前后方向差分。凸LP值函数保证这两个有限步长割线分别为固定调度下全部基准最优对偶解的DCO收入保守下/上界；结果在 `diag_demand3p5_fixed_joint_price_income_bounds.csv` 与来源manifest。C1、C2相对DR收益上界均为负；此结论不覆盖不同最优整数调度。`plot_price_envelope.py` 将该界叠加到逐时独立外包络图。
