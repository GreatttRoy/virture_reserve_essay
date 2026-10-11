# state.md（闭环状态机）

## Global State
- status: idle
- current_stage: S1
- cycle_id: 1
- last_update: 2026-05-10

## Allowed status
- idle
- running
- blocked
- stop
- done

## Transition Rules
1. 进入阶段前：检查 `stage_gates.md` 的输入是否满足。
2. 阶段完成后：确认输出文件存在且门禁通过，再推进下一阶段。
3. 若门禁失败：
   - status = blocked
   - 写入阻塞原因与修复动作
4. 若 S6 失败修复达到 50 次：
   - status = stop
   - current_stage = S6
5. 若 S8 完成：
   - status = done

## Runtime Checkpoints（每轮更新）
- start_time: TBD
- end_time: TBD
- completed_actions: none
- pending_actions: Execute S1 and generate outputs/01_outline.tex.
- blocker: none

## Human Approval Checkpoint
- S5.5 是否通过：
  - approved_for_s6: false
  - approved_by: TBD
  - approved_at: TBD
