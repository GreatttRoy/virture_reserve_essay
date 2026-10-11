# experiment_spec.md（仿真设计与结果产物规范）

## 1. 目标
把仿真设计从“口头说明”升级为“可复现、可落盘、可回写正文”的实验协议。

## 2. 仿真输出目录
- `outputs/results/`：csv 与统计结果。
- `outputs/figures/`：图像文件与图表清单。
- `outputs/results/summary.md`：结果总览。
- `outputs/figures/figure_manifest.md`：图表来源与正文映射。

## 3. 推荐输出的结构化结果（按模型与研究问题选取）

> 本节给出常见结构化结果模板，S4/S6 应根据 `03_model_design.md` 的模型结构与研究问题选取、增删或扩展字段。不是固定模板。

| 文件 | 粒度 | 建议字段 | 用途 |
|---|---|---|---|
| `scenario_params.csv` | 场景级 | `scenario_id, seed, scale, disturbance_type, parameter_name, parameter_value` | 固化实验条件 |
| `method_metrics.csv` | 方法-场景级 | `scenario_id, method, objective_value, cost, runtime, feasibility, gap` | 汇总主指标 |
| `trajectory.csv` | 时序级 | `scenario_id, method, t, command, response, state_1, state_2` | 绘制轨迹与状态图 |
| `constraint_violation.csv` | 时序级 | `scenario_id, method, t, constraint_name, violation_value` | 说明可行性与边界行为 |
| `ablation.csv` | 消融级 | `scenario_id, method, removed_component, metric_name, metric_value` | 支撑创新点边际贡献 |
| `sensitivity.csv` | 参数扫描级 | `scenario_id, method, parameter_name, parameter_value, metric_name, metric_value` | 支撑敏感性分析 |
| `runtime.csv` | 求解级 | `scenario_id, method, solve_time, iterations, status` | 支撑复杂度与可扩展性分析 |

## 4. 场景设计建议
- 场景由 `03_model_design.md` 的模型目标与约束驱动设计；通常可包含基准场景、变化/扰动场景、规模或参数变化场景。
- 是否使用多随机种子、是否报告均值/标准差，按研究问题与求解方法决定。
- 所有 baseline 使用可比输入条件；若某方法需要差异化参数，需显式说明。
- 若存在不可行或超时，单独记录状态，不得并入成功样本。
- 结果写作时优先报告主性能，再报告离散性、边界行为与异常情况。

## 5. 推荐输出的图（按研究问题选取）

> 图表类型与数量由模型和场景决定，以下为常见参考，不是固定清单。

| 图号 | 图表类型 | 推荐来源 csv | 说明 |
|---|---|---|---|
| Fig.1 | 研究框架图 | 无，手工绘制 | 说明研究对象与流程 |
| Fig.2 | 算法流程图 | 无，手工绘制 | 说明求解链路与阶段 |
| Fig.3 | 主指标对比图 | `method_metrics.csv` | 说明本文方法相对 baseline 的表现 |
| Fig.4 | 时序轨迹图 | `trajectory.csv` | 说明状态演化或运行过程 |
| Fig.5 | 约束/可行性图 | `constraint_violation.csv` | 说明边界条件与可行性 |
| Fig.6 | 消融对比图 | `ablation.csv` | 说明创新点贡献 |
| Fig.7 | 敏感性或规模扩展图 | `sensitivity.csv`、`runtime.csv` | 说明鲁棒性与扩展性 |

## 6. 仿真设计的最小组合（可按问题裁剪）
- 建议至少包含一个基准场景。
- 根据模型特点补充变化/扰动场景、敏感性分析、规模扩展或求解效率实验中的一种或多种。
- 若研究问题不涉及某类实验，需在 S4 设计文档中说明不适用原因。

## 7. 结果回写约束
- 所有图必须由 csv 直接生成，不允许手工改数字后再作图。
- 论文正文中的关键数值必须能够在 csv 中追溯到对应行。
- 每个图都必须能回答一个明确问题，不能只是“展示结果”。
- 每个结论段落必须注明它来自哪张图或哪份 csv。
- 若某个指标没有明显优势，必须写成权衡或局限，而不是硬写成优点。

## 8. 推荐的正文对应关系
- `scenario_params.csv` -> 实验场景设置。
- `method_metrics.csv` -> 经济性、准确性、可行性主结果。
- `trajectory.csv` -> 指令跟踪与状态演化分析。
- `constraint_violation.csv` -> 约束满足情况与边界行为。
- `ablation.csv` -> 创新点拆解与贡献说明。
- `sensitivity.csv` -> 参数敏感性分析。
- `runtime.csv` -> 可扩展性与求解效率分析。

## 9. 适用范围
本规范用于 S4-S7，尤其用于 S6 的仿真落盘与 S7 的结果写作。