# 第六章仿真工作区

从这里按研究流程阅读第六章文件。各分区中的目录/文件是**相对软链接**，指向仓库内原文件；没有复制约 1 GB 的结果与日志，也没有改动现有运行路径。运行脚本仍从仓库根目录使用 `python -m code_ch6.<模块>`。

| 分区 | 内容 | 首先查看 |
|---|---|---|
| [01_source_data](01_source_data/) | 原始24点数据中心曲线、96点风电历史和其他原始文件 | [原始测量数据](01_source_data/raw_measurements)；处理后输入见 `03_solver_outputs/results/{task_samples,wind_box,centers,network_buses,calibrated_generator_candidates}.*` |
| [02_model_code](02_model_code/) | 归一化模型、任务队列、通信、市场出清、校验、绘图代码 | [118个模块功能索引](02_model_code/module_index.md)、[code_ch6说明](02_model_code/code_ch6/README.md)；主入口 `run_consortium.py` |
| [03_solver_outputs](03_solver_outputs/) | 各运行ID的状态、出清CSV、成员收益、审计JSON、日志和解 | 先看 `<run_id>_status.json`，再看对应CSV和审计 |
| [04_figures](04_figures/) | CSV驱动PNG/PDF、逐图来源清单和正文索引 | [33张正文图索引](04_figures/figure_manifest.md) |
| [05_manuscript](05_manuscript/) | 中文稿第六章及全文 | [中文稿](05_manuscript/manuscript_revised_zh.md) |
| [06_references](06_references/) | 参数与市场效率文献的全文PDF、元数据 | [文献说明](06_references/ch6_experiments/README.md) |
| [07_review](07_review/) | 人工校核顺序及九维敏感性完成状态 | [审阅清单](07_review/review_guide.md)、[覆盖表](07_review/experiment_coverage.md) |
| [08_catalog](08_catalog/) | 文件到输出的详细对照、逐文件CSV和状态索引 | [详细对照表](08_catalog/experiment_file_map.md) |

`08_catalog/artifact_inventory.csv` 覆盖当前实际存在的代码、原始数据、结果、日志、图和文献文件。其 `run_id_inferred` 仅凭文件名前缀关联，不能代替状态JSON和来源manifest的哈希证明。`run_status_index.csv` 包含历史诊断与失败试跑；不能把其中所有行都当作论文有效实验点。正式结论以[九维覆盖表](07_review/experiment_coverage.md)、独立审计和正文图表来源为准。

更新目录：在仓库根目录执行 `python -m code_ch6.build_file_catalog`。该命令只扫描文件名和状态JSON，不运行大规模优化，也不移动文件。运行结果与中文稿变化后，再执行 `python -m code_ch6.build_figure_manifest` 更新正文图索引。
