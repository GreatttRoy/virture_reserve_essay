# 代码重构说明

原代码（`scenario1_baseline.py`、`scenario2_single_consortium.py`、`scenario3_multiple_consortia.py`）已被重构为模块化架构。

## 已修复的问题

| 问题 | 修复方式 |
|------|---------|
| 迁出侧用 `max_capacity` 而非 `base_load` | `models.py::build_dco_curve` 使用 `base_load` |
| 场景3累计占用单位混用 | 全程以任务/h跟踪，最后乘 alpha |
| 收益分配未实现 | 新增 `revenue_distribution()` |
| `alpha=6.95` 越界 | 统一使用合理值 |
| 保存路径不一致 | 统一通过 `params.OUTPUT_DIR` |
| `lambda_profit=0` | 设为 0.5 元/MWh |

## 新代码结构

- `params.py`：所有参数
- `models.py`：核心逻辑
- `plots.py`：绘图
- `scenario1/2/3.py`：场景调度
- `main.py`：入口

## 注意事项

正确模型下（迁出侧约束为 `base_load`），DCO 容量显著小于旧代码结果。场景3备用需求已统一为 100 MW。
