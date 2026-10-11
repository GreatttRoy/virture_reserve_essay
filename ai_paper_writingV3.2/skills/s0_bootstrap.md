# skills/s0_bootstrap.md（S0 初始化）

## 目标
在首次运行前完成闭环基础配置。

## 步骤
1. 使用 `update-config` 配置 hooks（建议）：
   - 阶段门禁检查
   - S5.5 人工批准检查
   - S6 迭代次数上限检查
   - 日志完整性检查
2. 确认核心 md 存在：
   - `program.md`
   - `stage_gates.md`
   - `state.md`
   - `decision_log.md`
   - `tasks.md`
3. 将 `state.md` 初始化为：
   - status: running
   - current_stage: S1

## 通过条件
- 配置完成且状态可进入 S1。
