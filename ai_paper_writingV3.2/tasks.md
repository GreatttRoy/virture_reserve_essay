# tasks.md（闭环执行任务清单）

> 用于"逐个完成"与过程追踪。每轮 /loop 开始前先读取本文件。

## 全局规则
- 一次只允许一个阶段任务处于 `in_progress`。
- 未满足门禁不得推进。
- 每完成一项，更新 `state.md` 与 `decision_log.md`。
- 写作深度、实验落盘、csv 回写三类要求必须同时满足。

## 阶段任务

- [ ] S1 产出 `outputs/01_outline.tex`
- [ ] S2 产出 `outputs/02_section_plan.md`
- [ ] S3 产出 `outputs/03_draft.tex` + `outputs/03_model_design.md` + `outputs/03_retrieval_log.md`
- [ ] S3.5 完成人工校核并产出 `outputs/03_draft_reviewed.tex` + `outputs/03_model_design_reviewed.md` + `outputs/03_review_notes.md`
- [ ] S4 产出 `outputs/04_method_compare_and_experiments.md`
- [ ] S5 产出 `outputs/05_math_models_only.md`
- [ ] S5.5 完成人工校核并产出 `outputs/05_math_models_reviewed.md` + `outputs/05_review_notes.md`
- [ ] S6 产出 `code/*`、`outputs/results/*.csv`、`outputs/figures/*.png`，并维护 `outputs/figures/figure_manifest.md`、`outputs/results/summary.md`、`logs/s6_fix_iterations.md`、`logs/s6_stop_or_done_summary.md`
- [ ] S7 基于 csv 与图表产出 `outputs/06_full_paper.tex`
- [ ] S8 产出 `outputs/07_summary.md`

## 写作与回写检查
- [ ] `writing_style_spec.md` 已在对应阶段生效
- [ ] `experiment_spec.md` 已在 S4/S6 生效
- [ ] `result_narrative_spec.md` 已在 S7 生效
- [ ] `paper_assembly_spec.md` 已在 S7 生效
- [ ] 结果分析已由 csv 回写正文
- [ ] 图表已由 csv 自动生成

## S6 专项检查
- [ ] 求解器已统一 Gurobi
- [ ] 失败时导出 `.ilp` 到 `code/ilp/`
- [ ] 自动修复迭代 <= 50
- [ ] 每轮修改日志完整
- [ ] 完成/停止总结已写
- [ ] 仿真结果已落盘为 csv
- [ ] 图表清单与结果摘要已写
