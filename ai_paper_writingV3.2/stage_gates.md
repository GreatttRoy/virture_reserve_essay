# stage_gates.md（阶段门禁规范）

> 说明：这是通用门禁规范，适配不同优化问题。每阶段必须满足“输入已就绪 + 输出已生成 + 门禁通过”。

## S1 创新点 -> 题目与大纲（TeX）
- 写作样式：问题驱动 + 贡献引出 + 论文骨架式。
- TeX 格式约束：以 `thesis.tex` 与 `src/` 相关文件为格式参照（文档骨架、章节组织、引用与 bibliography 接入方式一致）。
- TeX 编译约束（适用于所有含 TeX 产出的阶段）：必须编译并在 `outputs/out/` 生成 PDF；若报错，迭代修复并重编译，最多 10 次，超限则停止并标记失败。
- 建议篇幅：1-2页 TeX；输出为小论文大纲本体（单一题目 + 一级/二级/三级大纲节点）。
- 结构表达约束：采用 `\section/\subsection/\subsubsection` 层级直接给出大纲节点，不写“第1章/1.1”等编号字样，不写大段说明性描述文本，不写题目候选池/摘要草稿/创新点说明等说明性块。
- 依赖一致性约束：`outputs/01_outline.tex` 与 `src/Before.tex` 必须配套可编译；若存在模板冲突需同步修改。
- 输入：研究问题描述、创新想法。
- 输出：`outputs/01_outline.tex`。
- 门禁：题目与创新点强相关；大纲覆盖“模型/实验/结论”。

## S2 大纲拆解为小节关键词与思路
- 写作样式：章节映射式 + 写作蓝图式。
- 建议篇幅：2-4页 md；每个小节都要有写作样式、建议篇幅、必含内容。
- 输入：`outputs/01_outline.tex`。
- 输出：`outputs/02_section_plan.md`。
- 门禁：所有小节覆盖；每小节含关键词、内容、思路、写作样式、建议篇幅、必含证据/图表。

## S3 数据库检索与正文/模型初稿
- 写作样式：综述式 + 模型推导式 + 证据驱动写作。
- 建议篇幅：`outputs/03_draft.tex` 为可直接扩写的正文草稿，不能只是提纲；`outputs/03_model_design.md` 至少要写到公式解释、约束意义、可解性说明。
- 输入：`outputs/02_section_plan.md` + `db/` + `refs/`（可选，允许为空）。
- 输出：
  - `outputs/03_draft.tex`
  - `outputs/03_model_design.md`
  - `outputs/03_retrieval_log.md`
- 门禁：关键论断可追溯；模型描述与问题定义一致；正文草稿必须形成完整段落链路，而非只有标题。

## S3.5 人工校核（强制）
- 写作样式：人工审稿清单 + 决议记录。
- 建议篇幅：1页以内；重点检查 S3 草稿、模型设计、检索日志和引用库是否可支撑后续实验设计。
- 输入：`outputs/03_draft.tex` + `outputs/03_model_design.md` + `outputs/03_retrieval_log.md` + `outputs/thesis-ref.bib`。
- 输出：
  - `outputs/03_draft_reviewed.tex`
  - `outputs/03_model_design_reviewed.md`
  - `outputs/03_review_notes.md`
- 门禁：人工明确写入“通过进入S4”（`APPROVED_FOR_S4: YES`）；并确认后续 S4/S5 的输入接口完整。

## S4 对比方法与实验设计（含数学模型）
- 写作样式：实验设计书 + 机制分析说明。
- 建议篇幅：3-6页 md；围绕模型写出 baseline、场景、指标、图表与结构化结果产物规划。
- 输入：`outputs/03_model_design_reviewed.md` + `db/`。
- 输出：`outputs/04_method_compare_and_experiments.md`。
- 门禁：对比方法有代表性；实验设计可复现；需给出与模型匹配的结果落盘方案（csv/表格）、图表清单和场景设计（含约束/扰动或参数变化验证）。

## S5 数学模型单独沉淀
- 写作样式：纯数学模型沉淀。
- 建议篇幅：1-2页 md；只保留目标函数、约束、变量定义、符号表。
- 输入：`outputs/04_method_compare_and_experiments.md`。
- 输出：`outputs/05_math_models_only.md`。
- 门禁：仅包含目标函数/约束/变量定义/符号表，且符号一致；禁止叙述性扩写。

## S5.5 人工校核（强制）
- 写作样式：人工审稿清单 + 决议记录。
- 建议篇幅：1页以内；重点检查模型正确性、章节深度接口与后续结果回写接口。
- 输入：`outputs/05_math_models_only.md`。
- 输出：
  - `outputs/05_math_models_reviewed.md`
  - `outputs/05_review_notes.md`
- 门禁：人工明确写入“通过进入S6”；并确认模型不是孤立骨架，后续实验与结果写作路径已预留。

## S6 从模型到参数与仿真代码（含对比）
- 写作样式：实验实现 + 结果落盘 + 求解修复日志。
- 建议篇幅：以代码、csv、图表和日志为主；至少形成可供 S7 回写的结果工件集。
- 输入：`outputs/05_math_models_reviewed.md` + `data/`（若存在则先读 `data/readme.md` 获取仿真数据路径；若 `data/` 为空或路径/参数不完整，允许按研究问题选取合理参数补齐）。
- 输出：
  - `code/params.py`
  - `code/config.yaml`
  - `code/run_all.py`
  - `code/methods/*.py`
  - `outputs/results/*.csv`
  - `outputs/figures/*.png`
  - `outputs/figures/figure_manifest.md`
  - `outputs/results/summary.md`
  - `logs/s6_fix_iterations.md`
  - `logs/s6_stop_or_done_summary.md`
- 门禁：
  - 统一 Gurobi；
  - 失败导出 `.ilp` 到 `code/ilp/`；
  - 自动修复 <= 50 次；
  - 每轮修改日志完整；
  - 仿真结果必须先落 csv，再由 csv 生成图表，再生成结果摘要；
  - 结果工件必须可供 S7 回写正文。

## S7 基于结果完成论文写作
- 写作样式：结果驱动的完整论文组装。
- 建议篇幅：完整论文正文；结果章节必须至少包含主对比图、结果表、消融或敏感性分析中的至少一种深度展开。
- 输入：S6 输出结果 + `outputs/03_draft_reviewed.tex`。
- 输出：`outputs/06_full_paper.tex`。
- 门禁：结论必须由 csv 与图表支撑；先读 csv/figure_manifest，再按 `result_narrative_spec.md` 写结果分析，最后按 `paper_assembly_spec.md` 组装全文。

## S8 总结
- 写作样式：总结收束式。
- 建议篇幅：1-2页 md；必须能单独说明贡献、局限、后续工作与复现实验入口。
- 输入：`outputs/06_full_paper.tex`。
- 输出：`outputs/07_summary.md`。
- 门禁：贡献、局限、后续工作、复现实验入口齐全。
