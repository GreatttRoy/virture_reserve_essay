# `code_ch6` 模块索引

按职责导航现有模块，不移动源码。正式运行仍从仓库根目录执行 `python -m code_ch6.<模块名>`；依赖与输出见[仿真文件对照表](../08_catalog/experiment_file_map.md)。

## 输入与标定（11）

| 模块 | 源文件首行说明 |
|---|---|
| [calibrate_baseline](code_ch6/calibrate_baseline.py) | IEEE14 no-migration calibration using actual prepared inputs; not S1 DR. |
| [collect_references](code_ch6/collect_references.py) | Download/copy legal full texts and validate headers and page counts. |
| [prepare_data](code_ch6/prepare_data.py) | Read raw curves, preserve energy, and construct auditable model inputs. |
| [prepare_deadline_scan](code_ch6/prepare_deadline_scan.py) | Retime one fixed task batch for each proposed deadline, without solving markets. |
| [prepare_generators](code_ch6/prepare_generators.py) | Extract local Cai appendix tables; keep source values separate from candidates. |
| [prepare_integer_mip_start](code_ch6/prepare_integer_mip_start.py) | Extract only binary decisions from an audited Gurobi .sol warm start. |
| [prepare_network](code_ch6/prepare_network.py) | Export IEEE14 PTDF and explicitly identified synthetic UC parameters. |
| [prepare_risk_scan](code_ch6/prepare_risk_scan.py) | Define nonzero absolute CVaR task-loss budgets from the fixed nominal batch. |
| [prepare_scan_manifest](code_ch6/prepare_scan_manifest.py) | Declare the full requested scan before estimating local/server work. |
| [prepare_task_load_scan](code_ch6/prepare_task_load_scan.py) | Rebuild task samples for workload sensitivity; no market solve or offer reuse. |
| [prepare_transformed_mip_start](code_ch6/prepare_transformed_mip_start.py) | Reoptimize continuous variables under a source run's integer choices. |

## 核心模型（13）

| 模块 | 源文件首行说明 |
|---|---|
| [attribution](code_ch6/attribution.py) | Reusable formulation of manuscript (30a)-(30b), in normalized task units. |
| [common](code_ch6/common.py) | Paths, provenance, progress, and explicit computation limits. |
| [communication](code_ch6/communication.py) | Bandwidth/arrival disjunction with retained SCED interval constraints. |
| [demand_response](code_ch6/demand_response.py) | No-migration DR outside option, manuscript (41)-(43). |
| [economics](code_ch6/economics.py) | Settlement and empirical risk evaluation, independent of LP auxiliaries. |
| [experiment_inputs](code_ch6/experiment_inputs.py) | Shared physical inputs for the two bandwidth-only consortium scenarios. |
| [joint_model](code_ch6/joint_model.py) | Assembly of normalized UC, tasks, communication, reserve and robust network. |
| [membership](code_ch6/membership.py) | Remove virtual-reserve membership while preserving ordinary system resources. |
| [robust_network](code_ch6/robust_network.py) | Normalized affine reserve deployment and exact box-robust DC network. |
| [scaling](code_ch6/scaling.py) | Explicit physical-to-normalized conversion and fixed-integer LP pricing. |
| [scan_inputs](code_ch6/scan_inputs.py) | Controlled transformations that do not require a new task/DR offer valuation. |
| [task_queue](code_ch6/task_queue.py) | Single-release task queues in normalized task amounts (not task/h). |
| [unit_commitment](code_ch6/unit_commitment.py) | Manuscript (61)-(78) with normalized continuous variables and PWL cost. |

## 运行入口（5）

| 模块 | 源文件首行说明 |
|---|---|
| [generate_dco_offers](code_ch6/generate_dco_offers.py) | Generate externally fixed incremental offers from feasible pool plans. |
| [run_consortium](code_ch6/run_consortium.py) | One budgeted full consortium SCUC/SCED run with transparent diagnostics. |
| [run_dr_baselines](code_ch6/run_dr_baselines.py) | Optimize three actual-input member-pool DR outside options, before network check. |
| [run_s1_joint_dr](code_ch6/run_s1_joint_dr.py) | Endogenous no-migration S1: DR, normalized SCUC and robust network clear together. |
| [run_scan_batch](code_ch6/run_scan_batch.py) | Resumable, bounded server batch for currently supported chapter 6 scans. |

## 核验与审计（25）

| 模块 | 源文件首行说明 |
|---|---|
| [audit_consistent_price_vectors](code_ch6/audit_consistent_price_vectors.py) | Find joint 8-period prices from single full-SCED dual solutions after RHS probes. |
| [audit_dr_network](code_ch6/audit_dr_network.py) | Independently check fixed DR trajectories and their S0/S1 network provenance. |
| [audit_full_sced_prices](code_ch6/audit_full_sced_prices.py) | Finite-difference check of selected full-size fixed-integer SCED prices. |
| [audit_joint_price_income_bounds](code_ch6/audit_joint_price_income_bounds.py) | Bound DCO income over one full-SCED optimal dual face by joint RHS probes. |
| [audit_joint_robust_box](code_ch6/audit_joint_robust_box.py) | CSV-only wind-box audit of joint-market base and contingency states. |
| [audit_legacy](code_ch6/audit_legacy.py) | Recompute legacy tables without importing the plotting/runner side effects. |
| [audit_normalized_variables](code_ch6/audit_normalized_variables.py) | Build, but do not solve, the full joint model and inventory variable scales. |
| [audit_ramp_box](code_ch6/audit_ramp_box.py) | Necessary regional ramp-width test for independent consecutive wind errors. |
| [audit_s1_joint_dr](code_ch6/audit_s1_joint_dr.py) | CSV-level independent audit for an endogenous, event-only S1 DR run. |
| [audit_s1_network_nominal](code_ch6/audit_s1_network_nominal.py) | Independent nominal IEEE14 and objective check from exported S1 CSV files. |
| [audit_s1_robust_box](code_ch6/audit_s1_robust_box.py) | Independently evaluate every exported S1 sample against the wind-box rows. |
| [audit_scenario](code_ch6/audit_scenario.py) | Independent CSV-level physical and settlement checks for a completed run. |
| [audit_solver_solution](code_ch6/audit_solver_solution.py) | Check exported Gurobi solutions against every row of the original joint MILP. |
| [validate_inputs](code_ch6/validate_inputs.py) | Independent conservation and unit checks against exported experiment CSVs. |
| [verify_attribution](code_ch6/verify_attribution.py) | Normalized LP boundary checks for the approved migration attribution rule. |
| [verify_box_support](code_ch6/verify_box_support.py) | Compare robust support LP with exhaustive vertices, including signed bounds. |
| [verify_communication](code_ch6/verify_communication.py) | Physical arrival and fixed-integer reoptimization interval check. |
| [verify_dr](code_ch6/verify_dr.py) | Known no-migration DR optimum with rebound and pool direction exclusion. |
| [verify_joint](code_ch6/verify_joint.py) | Small end-to-end assembly fixture, with bandwidth ablation. |
| [verify_membership_inputs](code_ch6/verify_membership_inputs.py) | Check all eight three-consortium membership input sets without SCUC solves. |
| [verify_model_boundary](code_ch6/verify_model_boundary.py) | Small normalized counterexample to zero-migration spatial attribution. |
| [verify_pricing](code_ch6/verify_pricing.py) | Energy/reserve co-optimization checks scaling, integer fixing and dual signs. |
| [verify_robust_network](code_ch6/verify_robust_network.py) | Integrate UC and robust deployment; independently evaluate all wind vertices. |
| [verify_task_queue](code_ch6/verify_task_queue.py) | Queue tests with known CVaR and delayed arrivals, independent mass accounting. |
| [verify_unit_commitment](code_ch6/verify_unit_commitment.py) | 96-period integration fixture; synthetic parameters, not paper experiment. |

## 分析与证书（25）

| 模块 | 源文件首行说明 |
|---|---|
| [analyze_consistent_price_settlement](code_ch6/analyze_consistent_price_settlement.py) | Reprice fixed S3 awards with complete, attained full-LP dual vectors. |
| [analyze_dr_break_even](code_ch6/analyze_dr_break_even.py) | Ex-post DCO/DR compensation break-even prices for audited market dispatches. |
| [analyze_go_activation_cost](code_ch6/analyze_go_activation_cost.py) | Conditional full-activation energy-bid cost for awarded paired GO reserve. |
| [analyze_incentives](code_ch6/analyze_incentives.py) | Settlement feasibility bound for DCO-vs-DR and GO bid-cost coverage. |
| [analyze_price_envelope](code_ch6/analyze_price_envelope.py) | Conservative member-settlement envelope from local SCED price intervals. |
| [analyze_resource_cost_proxy](code_ch6/analyze_resource_cost_proxy.py) | Decompose audited high-demand SCED objectives and a limited operating-cost proxy. |
| [analyze_risk_degeneracy](code_ch6/analyze_risk_degeneracy.py) | Compare zero and relaxed risk-limit clearings without overstating degeneracy. |
| [analyze_risk_pairwise_bounds](code_ch6/analyze_risk_pairwise_bounds.py) | Pairwise procurement-objective interval checks for audited CVaR cases. |
| [analyze_risk_settlement_degeneracy](code_ch6/analyze_risk_settlement_degeneracy.py) | Compare the two audited equal-cost CVaR schedules at price and dispatch level. |
| [build_experiment_coverage](code_ch6/build_experiment_coverage.py) | Build a reviewer-facing nine-dimension evidence matrix from current files. |
| [build_figure_manifest](code_ch6/build_figure_manifest.py) | Index every Chapter 6 manuscript figure from the manuscript itself. |
| [build_file_catalog](code_ch6/build_file_catalog.py) | Index Chapter 6's existing files without moving or copying solver artifacts. |
| [build_review_index](code_ch6/build_review_index.py) | Build current four-scenario reviewer tables and the manuscript figure index. |
| [certify_deadline71_relaxation](code_ch6/certify_deadline71_relaxation.py) | Certify deadline-71 joint infeasibility via a looser nominal no-call UC. |
| [certify_joint_corner](code_ch6/certify_joint_corner.py) | Certify a joint-scan objective bound from a nested one-axis optimum. |
| [collect_scan_metrics](code_ch6/collect_scan_metrics.py) | Collect audited server-scan outcomes without treating missing cases as zero. |
| [diagnose_deadline_joint_bound](code_ch6/diagnose_deadline_joint_bound.py) | Prove the current joint model's deadline-63 no-call ramp contradiction. |
| [diagnose_deadline_network](code_ch6/diagnose_deadline_network.py) | Locate fixed-baseline UC conflicts before full consortium coupling. |
| [diagnose_high_demand_capacity](code_ch6/diagnose_high_demand_capacity.py) | Independent period-0 necessary reserve-capacity bound for high demand. |
| [diagnose_task_load_capacity](code_ch6/diagnose_task_load_capacity.py) | Aggregate necessary bound for the 2x-task, 3.5x-reserve joint case. |
| [summarize_deadline79_trial](code_ch6/summarize_deadline79_trial.py) | Record the bounded deadline-79 UC-only warm-start attempt without overclaiming. |
| [summarize_deadline_network](code_ch6/summarize_deadline_network.py) | Summarize fixed-baseline deadline diagnostics without overstating time limits. |
| [summarize_membership_baseline](code_ch6/summarize_membership_baseline.py) | Audited zero-versus-one consortium baseline diagnostic with MIP-gap limits. |
| [summarize_membership_high_demand](code_ch6/summarize_membership_high_demand.py) | Audited 3.5x reserve-demand membership contrast with solver-gap bounds. |
| [summarize_risk_dr](code_ch6/summarize_risk_dr.py) | Audit and summarize CVaR-limit DR outside options without implying market results. |

## CSV绘图（32）

| 模块 | 源文件首行说明 |
|---|---|
| [plot_bandwidth_scan](code_ch6/plot_bandwidth_scan.py) | Plot matched 105 MW demand cases solved with the same arrival tolerance. |
| [plot_consistent_price_vectors](code_ch6/plot_consistent_price_vectors.py) | Show attained joint service-window price vectors and fixed-award member effects. |
| [plot_deadline_dr_diagnostic](code_ch6/plot_deadline_dr_diagnostic.py) | CSV-driven deadline input/DR diagnostic, not a consortium market result. |
| [plot_deadline_feasibility](code_ch6/plot_deadline_feasibility.py) | Explain the fixed-baseline 63-period deadline network infeasibility. |
| [plot_deadline_market_bounds](code_ch6/plot_deadline_market_bounds.py) | CSV-driven deadline market evidence with explicit SCUC optimality bounds. |
| [plot_deadline_offers](code_ch6/plot_deadline_offers.py) | Plot the five deadline-dependent ex-ante offers; no market awards are inferred. |
| [plot_demand_scan](code_ch6/plot_demand_scan.py) | Plot the actually solved source-reserve demand points without interpolation. |
| [plot_diagnostics](code_ch6/plot_diagnostics.py) | CSV-only preparation figures; never presented as formal market results. |
| [plot_dr_network_check](code_ch6/plot_dr_network_check.py) | CSV-driven S0 baseline versus fixed-plan S1 DR network check. |
| [plot_full_sced_price_audit](code_ch6/plot_full_sced_price_audit.py) | Plot the checked one-sided full-SCED reserve price slopes. |
| [plot_generator_outage](code_ch6/plot_generator_outage.py) | Audited comparison of destination-area physical generator outages. |
| [plot_incentive_bounds](code_ch6/plot_incentive_bounds.py) | Show whether audited joint revenue can support both member outside options. |
| [plot_market_efficiency_metrics](code_ch6/plot_market_efficiency_metrics.py) | Separate procurement savings, settlement transfers, and operating-cost proxy. |
| [plot_market_result](code_ch6/plot_market_result.py) | One CSV-driven market diagnostic; no solver and no automatic batch execution. |
| [plot_member_comparison](code_ch6/plot_member_comparison.py) | Compare consortium member returns against their explicit outside options. |
| [plot_member_entry_diagnostic](code_ch6/plot_member_entry_diagnostic.py) | Explain observed member entry with sourced GO quotes and cleared prices. |
| [plot_membership_cost_decomposition](code_ch6/plot_membership_cost_decomposition.py) | Show why procurement savings cannot be equated with social-cost savings. |
| [plot_membership_high_demand](code_ch6/plot_membership_high_demand.py) | Plot audited high-demand membership results with conservative gap bounds. |
| [plot_migration_energy_scan](code_ch6/plot_migration_energy_scan.py) | Audited three-point migration-energy sensitivity and source manifest. |
| [plot_price_envelope](code_ch6/plot_price_envelope.py) | Plot DCO and GO participation sensitivity to local SCED price selection. |
| [plot_results](code_ch6/plot_results.py) | CSV-driven Chapter 6 comparison; reports zero effects when observed. |
| [plot_risk_allocation_nonunique](code_ch6/plot_risk_allocation_nonunique.py) | Show that equal-cost bounded CVaR schedules can split member revenue differently. |
| [plot_risk_degeneracy](code_ch6/plot_risk_degeneracy.py) | Show equal procurement cost beside non-unique empirical risk outcomes. |
| [plot_risk_limit_scan](code_ch6/plot_risk_limit_scan.py) | Audit and plot the five absolute CVaR budgets with explicit SCUC bounds. |
| [plot_s1_joint_dr](code_ch6/plot_s1_joint_dr.py) | CSV-driven figure for audited endogenous S1 DR against fixed-load S0. |
| [plot_s1_s2_s3_high_demand](code_ch6/plot_s1_s2_s3_high_demand.py) | Audited same-demand S0/S1/S2/S3 comparison with honest MIP bounds. |
| [plot_s1_s3_high_demand](code_ch6/plot_s1_s3_high_demand.py) | Compare procurement objective bounds at identical 3.5x reserve demand. |
| [plot_s2_s3_bilateral_incentive](code_ch6/plot_s2_s3_bilateral_incentive.py) | Plot audited S2/S3 bilateral participation margins at equal reserve demand. |
| [plot_scan_metrics](code_ch6/plot_scan_metrics.py) | CSV-driven, status-aware scientific figures for server sensitivity scans. |
| [plot_task_load_dr_boundary](code_ch6/plot_task_load_dr_boundary.py) | Visualize workload DR outside options and no-migration capacity boundary. |
| [plot_task_load_market](code_ch6/plot_task_load_market.py) | Show audited task-load market points and unresolved/infeasible boundaries. |
| [plot_window_demand_increment](code_ch6/plot_window_demand_increment.py) | Audited service-window demand contrast with explicit procurement bounds. |

## 其他支持（7）

| 模块 | 源文件首行说明 |
|---|---|
| [__init__](code_ch6/__init__.py) | Reproducible Chapter 6 experiments; legacy code/ remains a reference. |
| [deadline_baseline](code_ch6/deadline_baseline.py) | Explicit no-migration reference retiming for a fixed initial task batch. |
| [deadline_case](code_ch6/deadline_case.py) | Resolve audited deadline-specific task samples without silent fallback. |
| [evaluate_consortium](code_ch6/evaluate_consortium.py) | Traceable member settlement from priced SCED output CSVs. |
| [package_server](code_ch6/package_server.py) | Package the currently runnable main scenarios without credentials or raw data. |
| [risk_case](code_ch6/risk_case.py) | Resolve one audited absolute CVaR task-loss budget and pool allocations. |
| [task_load_case](code_ch6/task_load_case.py) | Resolve audited workload-specific task samples without silent fallback. |
