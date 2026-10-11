# skills/s6_solver_loop.md（S6 求解-修复闭环）

## 输入
- `outputs/05_math_models_reviewed.md`

## 输出
- `code/params.py`
- `code/config.yaml`
- `code/run_all.py`
- `code/methods/*.py`
- `logs/s6_fix_iterations.md`
- `logs/s6_stop_or_done_summary.md`

## 执行规则
1. 求解器固定：Gurobi。
2. 首次运行失败：导出 `.ilp` 到 `code/ilp/`。
3. 读取 `.ilp` + 报错，做针对性代码/参数修改。
4. 每次修改后重跑，并记录日志。
5. 最大 50 次；超限停止并总结。

## 每轮日志必填
- iter 编号
- 报错摘要
- `.ilp` 文件
- 代码变更
- 模型映射变更
- 参数变更
- 重跑结果

## 终态
- 成功：写 done 总结
- 失败：写 stop 总结