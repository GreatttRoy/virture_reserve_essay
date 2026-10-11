# decision_log.md（关键决策与审批日志）

## 记录规则
- 每次阶段推进、回退、阻塞、人工审批都要记录。
- 推荐一条记录一个小节，按时间顺序追加。

---

## Entry Template
- time:
- stage:
- decision_type: (advance / rollback / block / approve / stop)
- summary:
- rationale:
- changed_artifacts:
- next_action:

---

## Manual Approval Template（S5.5）
- time:
- approver:
- decision: (pass / reject)
- comments:
- impacted_items:
- allows_enter_s6: (yes / no)

---

## Entry
- time: 2026-05-09
- stage: S1
- decision_type: advance
- summary: Completed S1 and generated `outputs/01_outline.tex` with title candidates, abstract draft, and three-level outline aligned to I1/I2/R1/C1-C7.
- rationale: `state.md` confirmed `current_stage: S1`; S1 gate requires strong title-innovation relevance and outline coverage of model/experiment/conclusion, all satisfied in the generated TeX artifact.
- changed_artifacts: outputs/01_outline.tex; state.md; decision_log.md; tasks.md
- next_action: Move to S2 and produce `outputs/02_section_plan.md`.

## Entry
- time: 2026-05-09
- stage: S2
- decision_type: advance
- summary: Completed S2 and generated `outputs/02_section_plan.md` with full section-wise writing blueprint mapped to I1/I2/R1/C1-C7.
- rationale: `state.md` confirmed `current_stage: S2`; S2 gate requires full outline coverage and each subsection to include keywords/content/approach/style/length/evidence-or-figure, all satisfied.
- changed_artifacts: outputs/02_section_plan.md; state.md; decision_log.md; tasks.md
- next_action: Move to S3 and produce `outputs/03_draft.tex`, `outputs/03_model_design.md`, `outputs/03_retrieval_log.md`.

## Entry
- time: 2026-05-09
- stage: S3
- decision_type: advance
- summary: Completed S3 with local-db/local-refs-driven retrieval and generated `outputs/03_draft.tex`, `outputs/03_model_design.md`, `outputs/03_retrieval_log.md`, and `outputs/thesis-ref.bib`.
- rationale: `state.md` confirmed `current_stage: S3`; S3 gate requires traceable key claims, model-problem consistency, and paragraph-level draft chain. Retrieval log fields, model mapping to I1/I2/R1/C1-C7, and citation-key consistency in draft vs bib are all satisfied.
- changed_artifacts: outputs/03_draft.tex; outputs/03_model_design.md; outputs/03_retrieval_log.md; outputs/thesis-ref.bib; state.md; decision_log.md; tasks.md
- next_action: Move to S3.5 and perform mandatory manual review with approval marker for S4.

## Entry
- time: 2026-05-09
- stage: S3
- decision_type: rollback
- summary: S3 output rejected by user. Three issues: (1) refs/ not used as primary modeling source; (2) C1-C7 symbols leaked into TeX output; (3) model depth ~9 equations vs required ~40+. Rolling back to S3 for re-execution with corrected rules.
- rationale: User review identified fundamental quality gaps. Rules in S1~S8步骤.md and runbook updated to enforce refs-first priority, output sanitization, and minimum model complexity.
- changed_artifacts: skills/s3_iteration_notes.md (new); S1~S8步骤.md (edited §4.8); skills/s1_s8_runbook.md (edited); state.md (rollback); decision_log.md; tasks.md
- next_action: Delete old S3 artifacts and re-execute S3 with full model inheritance from refs/.

## Entry
- time: 2026-05-10
- stage: S1
- decision_type: rollback
- summary: Full reset to S1. Fixed parameters contain errors: (1) cone cut strengthening (tjd ref) not needed and already deleted from refs/; (2) objective function should be feasibility region characterization via support functions, not single-point max hc; (3) missing distribution fitting modeling chain (discrete→KDE/GMM→probability region); (4) tex write strategy needs chunked approach; (5) tex compilation verification step missing. All S1-S3 outputs deleted. Awaiting corrected fixed parameters to restart.
- rationale: User identified that the fixed parameters (I1/I2/R1/C1-C7) themselves had specification issues that propagated errors through S1→S3. Rather than patching outputs, a clean restart with corrected parameters is more efficient.
- changed_artifacts: skills/迭代意见.md (renamed + appended 2nd rejection); skills/s1_s8_runbook.md (rewritten); S1~S8步骤.md §4.8 (expanded rules); outputs/* (all S1-S3 artifacts deleted); state.md (reset to S1 idle); tasks.md (all stages unchecked); decision_log.md
- next_action: Wait for user to provide corrected fixed parameters, then execute S1.

## Entry
- time: 2026-05-10
- stage: S1
- decision_type: advance
- summary: Completed S1 with corrected fixed inputs and generated `outputs/01_outline.tex` in IEEE-style TeX structure, including title candidates, abstract draft, innovation points, and 3-level outline with chapter objectives.
- rationale: `state.md` confirmed `current_stage: S1`; S1 gate requires strong title-innovation coupling and complete coverage of model/experiment/conclusion. The generated outline explicitly covers Chapters 2-4 (model/method), Chapter 5 (experiments), and Chapter 6 (conclusion).
- changed_artifacts: outputs/01_outline.tex; state.md; decision_log.md; tasks.md
- next_action: Move to S2 and produce `outputs/02_section_plan.md`.

## Entry
- time: 2026-05-10
- stage: S2
- decision_type: advance
- summary: Completed S2 and generated `outputs/02_section_plan.md` from the updated pure-outline S1 artifact, with full subsection-level keyword/content/approach/style/length/evidence blueprint.
- rationale: `state.md` confirmed `current_stage: S2`; S2 gate requires full subsection coverage and each subsection to include keywords, content points, expansion logic, writing style, suggested length, and required evidence/figures, all satisfied.
- changed_artifacts: outputs/02_section_plan.md; state.md; decision_log.md; tasks.md
- next_action: Move to S3 and produce `outputs/03_draft.tex`, `outputs/03_model_design.md`, `outputs/03_retrieval_log.md`, `outputs/thesis-ref.bib`.

## Entry
- time: 2026-05-10
- stage: S3
- decision_type: advance
- summary: Completed S3 with corrected rules. Generated 4 artifacts: `03_model_design.md` (39 constraints inheriting refs/ Eq1-28 + extending uncertainty/feasibility region models), `03_draft.tex` (5-page compiled PDF with 6 chapters), `03_retrieval_log.md` (14 evidence entries), `thesis-ref.bib` (15 entries). Compilation successful with no fatal errors.
- rationale: S3 gate requires traceable key claims, model-problem consistency, and paragraph-level draft. All satisfied: retrieval log binds evidence to claims; model inherits refs/ baseline (28 constraints) and extends to 39; draft forms complete paragraph chains per writing_style_spec; citation keys match bib; no C1-C7/I1/I2/R1 symbols in TeX output.
- changed_artifacts: outputs/03_draft.tex; outputs/03_model_design.md; outputs/03_retrieval_log.md; outputs/thesis-ref.bib; outputs/out/03_draft.pdf; state.md; decision_log.md; tasks.md
- next_action: Move to S3.5 and perform mandatory manual review with approval marker for S4.
