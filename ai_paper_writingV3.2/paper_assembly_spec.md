# paper_assembly_spec.md（论文组装规范）

## 1. 目标
定义如何把前面各阶段的 md、csv 和图表组装成一篇结构完整、篇幅充足、结果可追溯的论文。

## 2. 输入工件
- `thesis.tex`
- `src/`（用于参考现有文档骨架、章节组织、引用与 bibliography 接入方式）
- `outputs/01_outline.tex`
- `outputs/02_section_plan.md`
- `outputs/03_draft.tex`
- `outputs/03_model_design.md`
- `outputs/03_retrieval_log.md`
- `outputs/03_draft_reviewed.tex`
- `outputs/03_model_design_reviewed.md`
- `outputs/03_review_notes.md`
- `outputs/04_method_compare_and_experiments.md`
- `outputs/results/*.csv`
- `outputs/figures/*.png`
- `outputs/figures/figure_manifest.md`
- `result_narrative_spec.md`
- `writing_style_spec.md`

## 3. 推荐组装顺序
1. 摘要
2. 引言
3. 相关工作
4. 系统架构与问题定义
5. 优化模型与求解方法
6. 仿真设计
7. 结果分析与讨论
8. 结论与展望
9. 附录与参数表

## 4. 章节来源映射

| 论文章节 | 主要来源 | 写作重点 |
|---|---|---|
| 摘要 | `outputs/03_draft.tex`、`outputs/03_model_design.md` | 用最少文字概括问题、方法、结果 |
| 引言 | `outputs/02_section_plan.md`、`outputs/03_retrieval_log.md` | 问题背景、研究缺口、本文贡献 |
| 相关工作 | `outputs/03_retrieval_log.md` | 分类综述 + 与本文差异 |
| 模型与方法 | `outputs/03_model_design_reviewed.md` | 变量、目标、约束、推导、求解 |
| 仿真设计 | `outputs/04_method_compare_and_experiments.md`、`experiment_spec.md` | 场景、baseline、指标、落盘格式 |
| 结果分析 | `outputs/results/*.csv`、`outputs/figures/*.png`、`result_narrative_spec.md` | 定量对比、解释、敏感性、消融 |
| 结论 | `outputs/04_method_compare_and_experiments.md`、结果 csv | 回扣贡献、局限与未来工作 |
| 附录 | 参数表、额外图表、补充说明 | 提供复现实验细节 |

## 5. S7 组装要求
- 先读 csv 再写结果段，不允许反过来。
- 先写图表说明，再写综合结论。
- 结果章节必须引用至少一张主对比图、一个表和一个补充分析图。
- 论文中每个关键结论都应能追溯到某个 csv 字段或某张图。
- 若结果不充分，必须在正文中写局限性，而不是省略结果段。

## 6. 完整性检查
- 结构是否覆盖摘要、引言、方法、实验、结果、结论。
- 每个章节是否有足够展开，而不是只有提纲。
- 图表是否与正文一一对应。
- 数值是否都可追溯到 csv。
- 结论是否真正由结果推出。

## 7. 适用范围
本规范是 S7 的总装配规则，也可作为未来论文模板复用。