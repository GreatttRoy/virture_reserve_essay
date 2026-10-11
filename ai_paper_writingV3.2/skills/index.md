# skills/index.md（技能索引与使用边界）

## 目标
定义闭环运行中“何时用哪个 skill”，使流程自动化、可追溯、可阻断。

## 必需 skills
1. `loop`
   - 用途：周期执行闭环推进。
   - 触发：需要持续巡航执行时。
2. `update-config`
   - 用途：配置 settings/hooks（门禁阻断、日志校验、停止条件）。
   - 触发：初始化与规则变更时。

## 建议 skills
3. `simplify`
   - 用途：S6 后代码整理与复核。
4. `claude-api`（可选）
   - 用途：把闭环做成外部服务时使用。

## 使用原则
- skill 负责“执行能力”；md 负责“状态与规则”。
- 阶段执行细则以 `S1~S8步骤.md` 为主执行指引；门禁状态以 `stage_gates.md` + `state.md` + `decision_log.md` 为准。
- S5.5 与 S6 的硬门禁不可绕过。
