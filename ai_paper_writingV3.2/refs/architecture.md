# 39_SOCP_Mainnet_Solver_real_parallel_with_windpower.py 代码架构

## 整体架构图

```mermaid
flowchart TB
    subgraph MAIN["主程序入口 (MAIN)"]
        M1["generate_scenario_combinations()
生成场景组合"]
        M2["read_scenario_data()
读取场景数据"]
        M3["run_all_scenarios()
并行求解主流程"]
        M4["analyze_all_scenarios()
跨场景汇总分析"]
    end

    subgraph SCENE_GEN["场景生成模块"]
        S1["场景组合生成
(4个维度: 2个负荷×2个新能源)"]
        S2["典型日曲线读取
(CSV文件)"]
        S3["场景数据组装
{name, dc0_lambda, dc1_lambda,
loadlist18, loadlist25}"]
    end

    subgraph PARALLEL["并行求解引擎 (run_all_scenarios)"]
        P1["进程池 ProcessPoolExecutor
max_workers=CPU//2"]
        P2["_worker() 工作函数"]
        P3["线程池 ThreadPoolExecutor
viz_workers=4"]
        P4["tqdm 进度条监控"]
    end

    subgraph SOLVER["单场景求解器 (build_and_solve_single)"]
        SOL1["case39_mainnet()
加载网络参数"]
        SOL2["load_network_data()
构建导纳矩阵"]
        SOL3["Gurobi 模型构建"]
        SOL4["模型求解"]
        SOL5["结果提取
{U, PG, QG, PIDC, lambda, q/r/p, socp_gap}"]
        SOL6["SOCP松弛间隙计算"]
    end

    subgraph SAVE["数据暂存模块 (save_results)"]
        SA1["创建场景目录
output/scenario_{name}/"]
        SA2["np.savez_compressed()
保存变量数组"]
        SA3["gap_report.txt
松弛度报告"]
        SA4["FileLock 文件锁
保护 summary.csv"]
        SA5["CSV 追加写入
汇总表 {scenario_id, hc_kW, scale, status, solve_time}"]
    end

    subgraph VIZ["可视化模块 (visualize_results)"]
        V1["图1: 节点电压时序
voltage.png"]
        V2["图2: IDC承载力时序
capacity.png"]
        V3["图3: 任务到达量
lambda.png"]
        V4["图4: 任务处理堆叠图
task_dc{k}.png"]
        V5["图5: SOCP松弛间隙热力图
socp_gap.png"]
    end

    subgraph ANALYSIS["跨场景分析 (analyze_all_scenarios)"]
        A1["读取 summary.csv"]
        A2["hc分布直方图
hc_distribution.png"]
        A3["各场景hc柱状图
hc_per_scenario.png"]
        A4["scale与hc散点图
scale_vs_hc.png"]
        A5["电压越限频次
voltage_violation.png"]
        A6["统计报告
report.csv"]
    end

    M1 --> M2 --> M3 --> M4
    M2 --> SCENE_GEN
    M3 --> PARALLEL
    P1 --> P2 --> SOLVER
    SOLVER --> SAVE
    SAVE --> P3 --> VIZ
    M4 --> ANALYSIS
    ANALYSIS --> A1
```

## 核心流程说明

### 1. 场景生成流程
```
主程序
  ├── generate_scenario_combinations()  # 生成625种组合
  │     └── 2个负荷线路 × 2个新能源场站 × 时序组合
  │
  └── read_scenario_data()              # 读取CSV典型日曲线
        └── 返回: dc0_lambda, dc1_lambda, load18, load25

场景数据结构:
{
    'name': '场景字符串标识',
    'dc0_lambda': 数据中心0任务到达曲线 (T,),
    'dc1_lambda': 数据中心1任务到达曲线 (T,),
    'loadlist18': 风电功率曲线 (负值表示发电),
    'loadlist25': 光伏功率曲线 (负值表示发电)
}
```

### 2. 并行求解架构
```
run_all_scenarios(all_scenarios, output_dir, max_workers, viz_workers)
│
├── 进程池 (CPU密集型)
│   └── ProcessPoolExecutor(max_workers=CPU//2)
│       └── _worker(args)  →  build_and_solve_single()
│           └── 返回: (scenario_id, hc_val, scale_val, status, solve_time, result_arrays, result_meta)
│
├── 同步保存结果 (主进程)
│   └── save_results()  →  NPZ + CSV(文件锁保护)
│
└── 线程池 (I/O密集型)
    └── ThreadPoolExecutor(max_workers=4)
        └── visualize_results()  →  5张PNG图表
```

### 3. 数据暂存机制

| 数据类型 | 存储格式 | 路径 | 说明 |
|---------|---------|------|------|
| 变量数组 | NPZ (压缩) | `output/scenario_{name}/results.npz` | U, PG, QG, PIDC, lambda, q, r, p, socp_gap |
| 松弛报告 | TXT | `output/scenario_{name}/socp_gap_report.txt` | 最大/平均间隙、超阈值支路 |
| 汇总表 | CSV | `output/summary.csv` | 所有场景的hc、scale、status、time |
| 单场景图表 | PNG | `output/scenario_{name}/figures/` | 5类可视化图 |
| 跨场景分析 | PNG/CSV | `output/analysis/` | 分布图、散点图、统计报告 |

### 4. 串行 vs 并行逻辑

```mermaid
sequenceDiagram
    participant Main as 主进程
    participant ProcPool as 进程池
    participant ThreadPool as 线程池
    participant Disk as 磁盘

    Main->>Main: 生成所有场景列表
    Main->>ProcPool: submit(_worker, args)

    loop 每个完成的工作进程
        ProcPool-->>Main: 返回求解结果
        Main->>Main: save_results() 同步保存
        Main->>ThreadPool: submit(visualize_results) 异步可视化
    end

    Main->>ThreadPool: 等待所有可视化完成
    ThreadPool-->>Disk: 保存PNG图表

    Main->>Main: analyze_all_scenarios() 串行分析
    Main->>Disk: 保存跨场景分析结果
```

### 5. 关键模块职责

| 模块 | 函数 | 职责 |
|-----|------|------|
| 网络参数 | `load_network_data()` | 从ppc提取T, N, E, G_gen, DC_data, loops, Ybus_diag |
| 单场景求解 | `build_and_solve_single()` | 构建Gurobi模型 → 求解 → 提取结果 → 计算SOCP间隙 |
| 结果保存 | `save_results()` | NPZ压缩存储 + CSV汇总(带文件锁) + TXT松弛报告 |
| 结果加载 | `load_results()` | 从NPZ恢复数组和元数据 |
| 可视化 | `visualize_results()` | 生成5类图表(电压、承载力、任务量、堆叠图、间隙热力图) |
| 汇总分析 | `analyze_all_scenarios()` | 读取所有场景结果，生成跨场景统计图表 |

### 6. 数据流图

```mermaid
flowchart LR
    A[场景数据<br/>dict] --> B[build_and_solve_single]
    B --> C[result_arrays<br/>numpy数组]
    B --> D[result_meta<br/>标量字典]

    C --> E[save_results]
    D --> E

    E --> F[results.npz<br/>压缩数组]
    E --> G[socp_gap_report.txt<br/>文本报告]
    E --> H[summary.csv<br/>追加写入]

    C --> I[visualize_results]
    D --> I
    I --> J[*.png<br/>5类图表]

    F --> K[load_results]
    K --> L[analyze_all_scenarios]
    H --> L
    L --> M[analysis/<br/>跨场景图表]
```

---

## 数据保存详细说明

### 单场景结果保存 (save_results)

每个场景求解完成后，在 `output/scenario_{name}/` 目录下保存以下文件：

#### 1. results.npz - 变量数组（NumPy压缩格式）

| 变量名 | 维度 | 说明 |
|--------|------|------|
| `U` | (N, T) | 节点电压平方值 U_{i,t} = V_{i,t}^2 |
| `PG` | (n_gen, T) | 发电机有功出力（标幺值） |
| `PG_buses` | (n_gen,) | 发电机所在节点编号 |
| `QG` | (n_gen, T) | 发电机无功出力（标幺值） |
| `PIDC` | (K, T) | 数据中心有功功率（标幺值） |
| `lambda` | (K, T) | 任务到达率 λ_{k,t} |
| `q` | (K, T, D+1) | 队列状态 q_{k,t,d}（到达量） |
| `r` | (K, T, D+1) | 剩余量 r_{k,t,d} |
| `p` | (K, T, D+1) | 处理量 p_{k,t,d} |
| `socp_gap` | (n_branch, T) | SOCP松弛间隙 δ |
| `branch_labels` | (n_branch, 2) | 支路起止节点编号 |
| `meta_keys` | list | 元数据键名 |
| `meta_vals` | list | 元数据值（字符串形式） |

#### 2. socp_gap_report.txt - 松弛度文本报告

包含内容：
- 最大松弛间隙（全支路全时段）
- 平均松弛间隙
- 超过阈值的支路数量
- 结论判断（严格紧/近似紧/偏松）
- 超阈值支路详情（支路编号、起止节点、最大间隙、最差时段）

#### 3. summary.csv - 全场景汇总表（追加写入）

| 字段 | 说明 |
|------|------|
| `scenario_id` | 场景编号 |
| `scenario_name` | 场景名称字符串 |
| `hc_kW` | 承载力下界（kW） |
| `scale` | 最优缩放因子 |
| `status` | Gurobi求解状态码 |
| `solve_time_s` | 求解耗时（秒） |

---

## 绘图输出详细说明

### 跨场景汇总分析 (analyze_all_scenarios)

在 `output/analysis/` 目录下生成4类图表：

#### 图1: hc_distribution.png - 承载力分布直方图
- **内容**: 所有有效场景的hc_kW分布
- **横轴**: 承载力 hc (kW)
- **纵轴**: 场景数
- **参考线**: hc均值（红色虚线）
- **用途**: 了解承载力的整体分布特征

#### 图2: hc_per_scenario.png - 各场景承载力柱状图
- **内容**: 每个场景的hc值排序展示
- **横轴**: 场景编号
- **纵轴**: hc (kW)
- **用途**: 对比不同场景的承载力差异

#### 图3: scale_vs_hc.png - 缩放因子与承载力散点图
- **内容**: scale与hc的散点关系
- **横轴**: scale
- **纵轴**: hc (kW)
- **用途**: 验证scale与hc的线性关系

#### 图4: voltage_violation.png - 电压越限频次统计
- **内容**: 各节点低电压越限率
- **横轴**: 节点编号
- **纵轴**: 电压越限率 (%)
- **计算**: 统计所有场景中各节点电压低于0.9的频次
- **用途**: 识别薄弱节点

#### 报告: report.csv - 统计摘要
- 由 `solved.describe()` 生成
- 包含hc_kW、scale等字段的统计信息（count/mean/std/min/25%/50%/75%/max）

---
