# SCOP_HC_SA.py 与 sensitivity_BD.py 架构文档

## 1. 整体架构图

```mermaid
flowchart TB
    subgraph SA["SCOP_HC_SA.py - 单场景求解器"]
        SA1["load_network_data()
提取网络参数"] --> SA2["build_and_solve()
构建并求解SOCP模型"]
        SA2 --> SA3["返回结果字典
hc/scale/U/PIDC/λ/p/q/r"]
    end

    subgraph BD["sensitivity_BD.py - 敏感性分析主控"]
        BD1["配置参数扫描范围
Bmax_values / tau_max_values"] --> BD2["run_sweep()
双层循环扫描"]
        BD2 --> BD3["solve_one()
单次求解包装"]
        BD3 --> BD4["结果保存
CSV追加写入"]
        BD4 --> BD5["plot_results()
可视化分析"]
        BD5 --> BD6["print_summary()
控制台汇总"]
    end

    subgraph SOLVE_ONE["solve_one() 内部流程"]
        SO1["组装场景参数
dc0/dc1/load18/load25"] --> SO2["case33_mainnet()
生成ppc结构"]
        SO2 --> SO3["深拷贝并覆盖
DC_data参数"] --> SO4["build_and_solve()
调用求解器"]
        SO4 --> SO5["结果后处理
单位转换/时序提取"]
    end

    subgraph VIZ["可视化输出"]
        V1["承载力热力图
heatmap_hc.png"] --> V1_csv["heatmap_hc.csv"]
        V2["求解时间热力图
heatmap_solve_time.png"]
        V3["B0D0承载力时序
b0d0_capacity_timeseries.png"] --> V3_csv["b0d0_capacity.csv"]
        V4["B0D0任务处理量
b0d0_task_processing.png"] --> V4_csv["b0d0_task_processing.csv"]
    end

    BD3 --> SOLVE_ONE
    SA --> BD3
    BD5 --> VIZ
```

---

## 2. SCOP_HC_SA.py 架构

### 2.1 模块职责

| 函数 | 职责 | 输入 | 输出 |
|------|------|------|------|
| `load_network_data(ppc)` | 从case39_mainnet.py提取网络拓扑 | ppc字典 | |
| `build_and_solve(ppc, DC_data_override)` | 构建SOCP模型并求解 | ppc, 可选DC覆盖 | (model, results_dict或None) |

### 2.2 DC_data_override 机制

```python
# 允许外部覆盖DC参数（用于敏感性分析）
if DC_data_override is not None:
    DC_data = DC_data_override
    DC_data['bus_0idx'] = [int(b-1) for b in DC_data['bus']]
    DC_data['K'] = list(range(len(DC_data['bus_0idx'])))
    DC_data['D'] = int(np.max(DC_data['tau_max']))
```

此机制是敏感性分析的核心——通过深拷贝并修改 `Bmax` 和 `tau_max` 参数，实现同一网络不同参数的批量求解。

### 2.3 结果字典结构

| 字段 | 类型 | 说明 |
|------|------|------|
| `hc` | float | 承载力下界（标幺值） |
| `scale` | float | 最优缩放因子 |
| `T` | int | 时段数 |
| `N` | list | 节点索引列表 |
| `K` | list | 数据中心索引列表 |
| `IDC_nodes` | list | 数据中心所在节点编号（0索引） |
| `baseMVA` | float | 功率基准值 |
| `status` | int | Gurobi求解状态码 |
| `U` | ndarray(N,T) | 节点电压平方值 |
| `PIDC` | ndarray(K,T) | 数据中心有功功率（标幺值） |
| `lambda` | ndarray(K,T) | 任务到达率 |
| `p` | ndarray(K,T,D+1) | 任务处理量 |
| `q` | ndarray(K,T,D+1) | 队列到达量 |
| `r` | ndarray(K,T,D+1) | 队列剩余量 |

---

## 3. sensitivity_BD.py 架构

### 3.1 参数扫描配置

```python
# 扫描参数范围
Bmax_values     = [0,50,100,150,200,300,400,500,600,700,800,900,1000,1200,1500,2000]  # 16个值
tau_max_values = [0,1,2,3,4,5,6,7,8,9,10]  # 11个值

# 总扫描点数: 16 × 11 = 176 组
```

### 3.2 输出目录结构

```
pic/                    # 图片输出
├── 承载力.png          # hc热力图
├── heatmap_solve_time.png   # 求解时间热力图
├── b0d0_capacity_timeseries.png   # B0D0承载力时序
└── b0d0_task_processing.png       # B0D0任务处理量堆叠图

results/                # 数据输出
├── sensitivity_results.csv    # 全部176组扫描结果
├── b0d0_timeseries.csv        # B=0,D=0时序数据
├── heatmap_hc.csv             # 热力图数据（hc）
├── heatmap_total_cap.csv      # 热力图数据（总容量）
├── b0d0_capacity.csv          # B0D0承载力CSV
└── b0d0_task_processing.csv   # B0D0任务处理量CSV
```

### 3.3 核心流程说明

#### run_sweep() - 参数扫描主循环

```
for tau_val in tau_max_values:          # 外层: D从0到10
    for bmax_val in Bmax_values:        # 内层: B从0到2000
        result = solve_one(...)

        # B=0,D=0时保存时序数据
        if bmax_val == 0 and tau_val == 0:
            保存 b0d0_timeseries.csv

        # 追加写入汇总CSV（mode='a'）
        写入 sensitivity_results.csv
```

#### solve_one() - 单次求解包装

| 步骤 | 操作 |
|------|------|
| 1 | 组装场景参数（dc0, dc1, load18, load25） |
| 2 | 调用 `case33_mainnet()` 生成ppc |
| 3 | `deepcopy(DC_data)` 并覆盖Bmax/tau_max |
| 4 | 调用 `build_and_solve()` 求解 |
| 5 | 单位转换：标幺值 → kW |
| 6 | 构造时序数据记录 |
| 7 | 返回结果字典（含内部字段 `_timeseries`） |

### 3.4 可视化输出说明

| 图表 | 文件名 | 内容描述 |
|------|--------|----------|
| **承载力热力图** | `承载力.png` | B×D网格，格内标注hc数值(kW)，YlOrRd色阶 |
| **求解时间热力图** | `heatmap_solve_time.png` | B×D网格，显示各参数组合求解耗时 |
| **B0D0承载力时序** | `b0d0_capacity_timeseries.png` | 上下子图：总承载力+hc红线 / 各DC功率分解 |
| **B0D0任务处理量** | `b0d0_task_processing.png` | 堆叠柱状图，按延迟级d展示各DC处理量 |

### 3.5 汇总统计输出

控制台输出示例：
```
======================================================================
敏感性分析汇总
======================================================================

  可行解: 176/176 组
  不可行: 0 组

  最大 hc: 15234.56 kW  (Bmax=2000, D=10)
  最小 hc: 8234.12 kW (Bmax=0, D=0)

  基线（B=0, D=0）: hc = 8234.12 kW
  最大提升: +85.02%

  总求解时间: 523s  (8.7 min)
  平均每次: 3.0s
======================================================================
```

---

## 4. 数据流图

```mermaid
flowchart LR
    A[场景参数
典型日曲线] --> B[solve_one]
    B --> C[ppc结构]
    C --> D[深拷贝DC_data
覆盖Bmax/tau_max]
    D --> E[build_and_solve]
    E --> F[结果字典
标幺值]
    F --> G[数据保存]
    G --> H[hc_kW]
    G --> I[时序数据
_timeseries]

    H --> J[CSV追加
sensitivity_results.csv]
    I --> K[B0D0时序
b0d0_timeseries.csv]

    J --> L[plot_results]
    K --> L
    L --> M[热力图PNG]
    L --> N[时序图PNG]
    L --> O[数据CSV]
```

---

## 5. 关键设计特点

### 5.1 参数覆盖机制
- 使用 `copy.deepcopy()` 避免修改原始ppc
- 通过 `DC_data_override` 参数注入修改后的配置
- 支持在不重新加载网络的情况下快速变参

### 5.2 增量式结果保存
- 每组求解后立即追加写入CSV（`mode='a'`）
- 避免176组结果全部驻留内存
- 支持中断后从断点继续（虽然当前实现是重新运行）

### 5.3 B0D0特殊处理
- 当 `Bmax=0` 且 `tau_max=0` 时，额外保存完整时序数据
- 用于绘制详细的时序分析图
- 其他参数组合仅保存汇总指标

### 5.4 可视化与数据分离
- 每张PNG图表对应一个CSV数据文件
- 便于后续用其他工具（Excel/R）重新绘图
- 热力图数据以pivot_table格式存储，方便查阅
