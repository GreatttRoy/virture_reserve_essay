# 第六章实验进展与证据入口

当前阶段：归一化联合模型已组装，S2 已完成 SCUC/SCED，尚待独立物理与收益核验；固定负荷基线与 DR 轨迹的网络校准已完成。S0—S3 正式对照、九维敏感性、新版成员收益及中文稿结果回写尚未完成。不得将旧模型审计或局部测试作为新版实验结论。

|已完成项目|证据|范围|
|---|---|---|
|24 点电量重构 96 点功率|`ch6/dc_curve_reconstruction.csv`|四条模板，逐小时守恒|
|12 中心及单批任务样本|`ch6/centers.csv`、`ch6/task_samples.csv`|条件校准与合成扰动，并非实测任务|
|风电盒式集合|`ch6/wind_box.csv`、`ch6/wind_validation.csv`|实际出力构造研究预测；留出覆盖率不能以校准目标代替|
|输入守恒与边界核验|`ch6/input_validation.json`|六项代数核验通过，不等于全模型验证|
|IEEE14 PTDF|`ch6/network_verification.json`|拓扑、电抗和变比；区域3联络线30 MW、其他150 MW为研究设定|
|旧利润重算|`ch6/legacy_profit_audit.csv`、`ch6/legacy_tier_audit.csv`|旧时段结算口径|
|零迁移反例|`ch6/model_boundary_gate.json`、`ch6/zero_migration_counterexample.csv`|局部反例，未声称为完整网络算例|
|六篇参考全文|`../../refs/ch6_experiments/download_manifest.tsv`|已核验 PDF 文件头、页数及提取文本|
|三组诊断图|`../figures/ch6/diagnostic_manifest.csv`|CSV 驱动，含源文件 SHA256；PNG/PDF 已生成并检查 PNG|

用户已批准空间容量归属约束并要求禁止未迁移任务通过时间转移贡献备用。中文稿已加入式（30a）—（30b）。`ch6/attribution_boundary_checks.csv` 记录四项归一化局部核验；完整模型已集成约束，正式出清结果仍待核验。目的端允许延后执行，其配套机组容量覆盖实际新增负荷时段；逐时收入分配可能使延后承担成本的 GO 获得负利润，不以区间补偿规则擅自替换现有分配。

新增求解证据：

- `ch6/baseline_calibration_status.json`：固定负荷基线 SCUC 25.11 s，目标 3,468,992.53 元，尚无该次 SCED 价格。
- `ch6/DR_network_status.json`：独立最优 DR 轨迹通过网络校准，SCUC 29.34 s、SCED 7.39 s，目标 3,476,309.93 元。该目标不包含外部 DR 补偿，且高于固定负荷基线；不能据此声称 DR 降低系统成本。
- `ch6/DCO_offer_accounting_audit.json`：三联合体共 288 个候选，284 档可行；各池机会成本分摊守恒、增量成本累计及报价单调性通过。
- S2 模型规模为 151,349 变量、468,435 约束。SCUC 581.38 s、SCED 105.05 s，目标3,468,992.19元；三个联合体备用中标量均为0。须优先诊断未中标原因，不能据此声称虚拟备用已有收益优势。该次使用旧版导出器，见交接文档的版本兼容说明。

执行协议见 `../ch6_experiment_protocol.md`，参数与效率口径见 `../ch6_market_efficiency_and_sources.md`。单次求解上限 900 s、整批估时上限 7200 s。`ch6/sensitivity_budget_assessment.json` 按当前串行实现估计，20 个报价重估工况仅报价子问题即需约 11,924 s，尚不含 SCUC/SCED，故不启动完整本地扫描。服务器快照见 `../server_migration/README.md`；目前仅支持 S2/S3 主场景重跑，敏感性批处理执行器尚待完成。

## 服务器S3结果与图表核查（提交8f39a4f同步后）

S3 SCUC 358.71 s、SCED 73.77 s，SCED目标3,468,992.19元；三个联合体逐时中标量均为0，与S2相同。S2/S3相对固定负荷校准基线约低0.334元，差值小于各自MIP gap对应金额，不能证明降本。服务时段源区域出清价30元/MWh，DCO分量报价78.609—85.558元/MWh，配套机组报价尚需另计。服务器旧五图存在数据口径错误，已移出正式图表；新 `figures/ch6/S2_S3_outcome.png` 显示零中标、成本差证据边界与价格线索。详见 `../ch6_visualization_audit.md`。新版图尚不代表九维敏感性完成。
