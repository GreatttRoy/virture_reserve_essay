# 环网下数据中心承载力评估模型


### 数学模型

考虑一个包含$n$个节点的环网系统，时间周期为$t = 1, 2, \dots, T$。模型的目标是最大化数据中心的总负荷承载能力，同时满足电网的安全运行约束。数学模型表述如下：

#### 目标函数

$$
\min \quad -hc \tag{1}
$$

#### 约束条件

$T_{\text{set}} = \{0,1,2,\dots,T-1\}$，$D_{\text{set}} = \{0,1,2,\dots,D\}$。

$$
hc \leq \sum_{i \in IDC} P_{IDC, i, t}, \quad \forall t \in T_{\text{set}} \tag{2}
$$

$$
P_{G, i, t} - P_{L, i, t} - P_{IDC, i, t} - U_{i, t} G_{ii} - \sum_{\substack{j=1 \\ j \neq i}}^{n} \left( T_{ij, t} G_{ij} + Z_{ij, t} B_{ij} \right) = 0, \quad \forall i \in N, \forall t \in T_{\text{set}} \tag{3}
$$

$$
Q_{G, i, t} - Q_{L, i, t} - 0 + U_{i, t} B_{ii} - \sum_{\substack{j=1 \\ j \neq i}}^{n} \left( Z_{ij, t} G_{ij} - T_{ij, t} B_{ij} \right) = 0, \quad \forall i \in N, \forall t \in T_{\text{set}} \tag{4}
$$

$$
\left\| 2T_{ij, t}; 2Z_{ij, t}; U_{i, t} - U_{j, t} \right\|_2 - \left( U_{i, t} + U_{j, t} \right) \leq 0, \quad \forall (i,j) \in B, \forall t \in T_{\text{set}} \tag{5}
$$

$$
T_{ij, t} - T_{ji, t} = 0, \quad Z_{ij, t} + Z_{ji, t} = 0, \quad \forall (i,j) \in B, \forall t \in T_{\text{set}} \tag{6}
$$

$$
\sum_{(i,j) \in \Omega_{B_k}} \left[ \tan^{-1} \left( Z_{ij, t}^{0} / T_{ij, t}^{0} \right) + \frac{ \left( T_{ij, t}^{0} Z_{ij, t} - Z_{ij, t}^{0} T_{ij, t} \right) }{ \left( T_{ij, t}^{0} \right)^2 + \left( Z_{ij, t}^{0} \right)^2 } \right] = 0, \quad \forall k, \forall t \in T_{\text{set}} \tag{7}
$$

$$
T_{ii, t} = U_{i, t}, \quad \forall i \in N, \forall t \in T_{\text{set}} \tag{8}
$$

$$
Z_{ii, t} = 0, \quad \forall i \in N, \forall t \in T_{\text{set}} \tag{9}
$$

$$
U_{i, \min} \leq U_{i, t} \leq U_{i, \max}, \quad \forall i \in N, \forall t \in T_{\text{set}} \tag{10}
$$

$$
P_{Gi, \min} \leq P_{G, i, t} \leq P_{Gi, \max}, \quad \forall i \in N, \forall t \in T_{\text{set}} \tag{11}
$$

$$
Q_{Gi, \min} \leq Q_{G, i, t} \leq Q_{Gi, \max}, \quad \forall i \in N, \forall t \in T_{\text{set}} \tag{12}
$$

$$
U_{0,t} = 1.1 , \quad \forall t \in T_{\text{set}} \tag{13}
$$

$$
T_{ij, t} = V_{i, t} V_{j, t} \cos \theta_{ij, t}, \quad Z_{ij, t} = V_{i, t} V_{j, t} \sin \theta_{ij, t}, \quad U_{i, t} = (V_{i, t})^2, \quad \forall (i,j) \in B, \forall t \in T_{\text{set}} \tag{14}
$$

$$
0 \leq T_{ij, t} \leq U_{i,max}, \quad \forall (i,j) \in B, \forall t \in T_{\text{set}} \tag{15}
$$

$$
-U_{i,max} \leq Z_{ij, t} \leq U_{i,max}, \quad \forall (i,j) \in B, \forall t \in T_{\text{set}} \tag{16}
$$

$$
\lambda_{t,u} = \lambda_{t,u}^{\text{shape}} \cdot scale, \quad \forall t \in T_{\text{set}}, \forall u \in \mathcal{U} \tag{17}
$$

$$
q^{(0)}_{t,u} = \lambda_{t,u} + \sum_{v:(v,u)\in\mathcal{E}} y^{(0)}_{t, v\rightarrow u}, \forall u \in \mathcal{U},\; t \in T_{\text{set}} \tag{18}
$$

$$
q^{(d)}_{t,u} = r^{(d-1)}_{t-1,u} + \sum_{v:(v,u)\in\mathcal{E}} y^{(d)}_{t, v\rightarrow u}, \forall u \in \mathcal{U},\; d=1,\dots,D,\; t=1,\dots,T-1 \tag{19}
$$

$$
q^{(d)}_{0,u}=0, \forall u \in \mathcal{U},\; d=1,\dots,D \tag{20}
$$

$$
r^{(d)}_{t,u} = q^{(d)}_{t,u} - p^{(d)}_{t,u} - \sum_{v:(u,v)\in\mathcal{E}} y^{(d)}_{t, u\rightarrow v}, \quad \forall u,\; d=0,1,\dots,D,\; t \in T_{\text{set}} \tag{21}
$$

$$
r^{(d)}_{t,u}\ge 0, \quad \forall u,\; d,\; t \tag{22}
$$

$$
r^{(D)}_{t,u}=0, \forall u \in \mathcal{U},\; t \in T_{\text{set}} \tag{23}
$$

$$
s\sum_{d=0}^{D} y^{(d)}_{t, u\rightarrow v} \le \bar B_{t,uv}, \quad \forall (u,v)\in\mathcal{E},\; t \in T_{\text{set}} \tag{24}
$$

$$
p^{(d)}_{t,u}\ge 0,\; y^{(d)}_{t, u\rightarrow v}\ge 0, \quad \forall u,(u,v),t,d \tag{25}
$$

$$
\lambda_{t,u} \ge 0, \forall u \in \mathcal{U},\; t \in T_{\text{set}} \tag{26}
$$

$$
\sum_{d=0}^{D} p^{(d)}_{t,u} \le \mu_{\max,u}, \quad \forall u \in \mathcal{U}, \forall t \in T_{\text{set}} \tag{27}
$$

$$
P_{IDC, i, t} = \alpha_{u, t} \sum_{u \in U_i}\sum_{d=0}^{D} p^{(d)}_{t,u} + \beta_{u, t}, \quad \forall i \in IDC, \forall t \in T_{\text{set}} \tag{28}
$$

#### 变量及约束解释

##### 1.2.3.1 变量解释

**决策变量：** $T_{ij,t}$, $Z_{ij,t}$, $U_{i,t}$, $P_{G,i,t}$, $Q_{G,i,t}$, $P_{IDC,i,t}$, $P_{ij,t}$, $Q_{ij,t}$, $\lambda_{t,u}$, $q^{(d)}_{t,u}$, $r^{(d)}_{t,u}$, $p^{(d)}_{t,u}$, $y^{(d)}_{t, u\rightarrow v}$, $scale$, $hc$

**已知量（参数）：** $\lambda_{t,u}^{\text{shape}}$, $\bar{B}_{t,uv}$, $s$, $\mu_{\max,u}$, $\alpha_{u,t}$, $\beta_{u,t}$, $G_{ij}$, $B_{ij}$, $G_{ii}$, $B_{ii}$, $U_{i,\min}$, $U_{i,\max}$, $P_{Gi,\min}$, $P_{Gi,\max}$, $Q_{Gi,\min}$, $Q_{Gi,\max}$, $P_{L,i,t}$, $Q_{L,i,t}$, $T_{ij,t}^{0}$, $Z_{ij,t}^{0}$

**集合定义：**

- $T_{\text{set}} = \{0,1,2,\dots,T-1\}$：连续时间潮流优化的时间集合，其中$T$为时间周期总数
- $D_{\text{set}} = \{0,1,2,\dots,D\}$：可延迟计算任务的延迟时间集合，其中$D$为最大延迟级别
- $N$：电网节点集合，包含$n$个节点
- $B$：电网线路集合
- $\mathcal{U}$：数据中心编号集合（算力节点集合）
- $U_i$：节点$i$（电力节点）下数据中心编号集合
- $\mathcal{E}$：数据中心之间的通信连接集合（算力链路集合）
- $k$：环网索引，用于标识电网中的不同环路
- $\Omega_{B_k}$：第$k$个环的支路集合，用于相角参考约束，其中支路$(i,j) \in \Omega_{B_k}$按正方向（不包括反向）构成一个环
- $IDC$：数据中心的电力节点集合

**环网潮流二阶锥松弛变量：**
式(2)-(16)为环网潮流二阶锥松弛模型。交流潮流方程是非凸的，难以直接求解。通过引入辅助变量$T_{ij,t}$、$Z_{ij,t}$和$U_{i,t}$，将原非凸问题松弛为二阶锥规划问题：

- $V_{i,t}$：节点$i$在时刻$t$的电压幅值 (p.u.)
- $\theta_{ij,t}$：支路$(i,j)$在时刻$t$的相角差 (rad)
- $T_{ij,t} = V_{i,t} V_{j,t}\cos\theta_{ij,t}$：与节点电压幅值和相角余弦相关的辅助变量
- $Z_{ij,t} = V_{i,t} V_{j,t}\sin\theta_{ij,t}$：与节点电压幅值和相角正弦相关的辅助变量
- $U_{i,t} = (V_{i,t})^2$：节点$i$电压幅值的平方
- $P_{G,i,t}$、$Q_{G,i,t}$：节点$i$在时刻$t$的有功和无功发电功率
- $P_{L,i,t}$、$Q_{L,i,t}$：节点$i$在时刻$t$的有功和无功负荷
- $P_{IDC,i,t}$：节点$i$在时刻$t$的数据中心功耗
- $P_{ij,t}$、$Q_{ij,t}$：支路$(i,j)$在时刻$t$的有功和无功功率流
- $T_{ij,t}^{0}$、$Z_{ij,t}^{0}$：辅助变量的初始值或参考值，用于相角参考约束的线性化

**数据中心任务调度变量：**
式(17)-(29)为数据中心任务调度模型，描述数据中心间的任务分配和处理过程：

- $\lambda_{t,u}$：时段$t$在算力节点$u$的任务到达量（决策变量，job/period）
- $q^{(d)}_{t,u}$：时段$t$内算力节点$u$的第$d$级缓存（队列）任务量 (job)
- $r^{(d)}_{t,u}$：时段$t$结束后算力节点$u$的第$d$级缓存剩余任务量 (job)
- $p^{(d)}_{t,u}$：时段$t$内算力节点$u$对第$d$级缓存任务的本地处理量 (job)
- $y^{(d)}_{t, u\rightarrow v}$：时段$t$开始时从算力节点$u$向$v$迁移的第$d$级缓存任务量 (job)
- $scale$：任务分布的全局缩放因子（决策变量），用于等比例缩放所有算力节点的任务到达量
- $hc$：全局承载力下界（优化目标变量），代表配网最小可承载总功率 (kW)

**数据中心任务调度参数：**

- $\lambda_{t,u}^{\text{shape}}$：算力节点$u$在时段$t$的基础任务分布参数，用于限制真实到达量$\lambda_{t,u}$的时空比例
- $\bar{B}_{t,uv}$：时段$t$算力链路$(u,v)$的带宽上限 (job/period)
- $s$：单位任务的数据量系数 (Band/job)，用于将任务迁移量换算为带宽占用
- $\mu_{\max,u}$：算力节点$u$的单时段最大处理能力 (job/period)
- $\alpha_{u,t}$、$\beta_{u,t}$：算力节点$u$的任务处理量到IDC用电功率的线性映射系数（用于构造$P^{IDC}$），包含制冷负荷映射

**电网相关参数：**

- $G_{ij}$、$B_{ij}$：支路$(i,j)$的电导和电纳（导纳参数）
- $G_{ii}$、$B_{ii}$：节点$i$的自导纳（对地导纳），包括并联电容、电抗等
- $U_{i,\min}$、$U_{i,\max}$：节点$i$电压平方的上下限，对应电压幅值范围$(V_{i,\min})^2 \le U_{i,t} \le (V_{i,\max})^2$
- $P_{Gi,\min}$、$P_{Gi,\max}$：节点$i$发电机有功出力的上下限
- $Q_{Gi,\min}$、$Q_{Gi,\max}$：节点$i$发电机无功出力的上下限
- 通过下面的pypower 函数生成节点导纳矩阵。
```python
ppc["bus"][:,0] = ppc["bus"][:,0]-1 # 适配 pypower makeYbus 索引（从零开始）
ppc["branch"][:,0] = ppc["branch"][:,0]-1 # 适配 pypower makeYbus 索引（从零开始）
ppc["branch"][:,1] = ppc["branch"][:,1]-1 # 适配 pypower makeYbus 索引（从零开始）
baseMVA, bus, branch = ppc["baseMVA"], ppc["bus"], ppc["branch"]
# 生成节点导纳矩阵
Ybus, Yf, Yt = makeYbus(baseMVA, bus, branch)
```

##### 1.2.3.2 约束解释

**目标函数相关约束：**

- 式(1)：定义优化目标为最大化全局承载力下界$hc$，等价于最小化$-hc$
- 式(2)：$hc$不超过所有节点数据中心在任意时刻的总功耗

**环网潮流约束：**

- 式(3)-(4)：节点有功和无功功率平衡方程，确保发电、负荷和网损之和为零
- 式(5)：二阶锥松弛约束，将非凸的电压相角关系转化为凸约束
- 式(6)：辅助变量对称性约束，$T_{ij,t}$对称，$Z_{ij,t}$反对称
- 式(7)：相角参考约束，对第$k$个环中所有支路的相角求和为0，消除潮流方程的旋转不变性。每个环的支路按正方向求和（不包括反向支路）
- 式(8)-(9)：对角线元素定义，$T_{ii,t}=U_{i,t}$，$Z_{ii,t}=0$
- 式(10)-(12)：运行安全约束，包括电压幅值、有功发电和无功发电的上下限
- 式(13)：参考节点电压设定为标幺值1
- 式(14)：辅助变量与物理量关系定义
- 式(15)-(16)：支路有功和无功功率流方程

**数据中心任务调度约束：**

- 式(17)：任务到达量定义，通过缩放因子scale对基础任务分布进行缩放
- 式(18)：第0级缓存任务量，等于新到达任务量加上从其他节点迁移来的任务量
- 式(19)：第$d$级缓存任务量状态更新方程（$d \geq 1$），等于上一时段剩余任务加上迁移来的任务
- 式(20)：初始条件，0时刻除第0级外的其他级缓存为空
- 式(21)：缓存剩余任务量更新方程，等于缓存任务量减去处理量和迁移出量
- 式(22)：缓存剩余任务量非负约束
- 式(23)：最高级缓存必须清空约束，确保所有任务最终都被处理
- 式(24)：带宽约束，所有级别任务的总迁移量不超过带宽上限
- 式(25)：任务处理量和迁移量非负约束
- 式(26)：任务到达量非负约束
- 式(27)：单时段处理能力约束，所有级别任务的总处理量不超过最大处理能力
- 式(28)：数据中心功耗模型，功耗与处理的任务量成线性关系

该模型通过二阶锥松弛将非凸的交流潮流问题转化为可高效求解的凸优化问题，同时考虑了数据中心任务调度的时空特性，实现了电网运行与数据中心负载的协同优化。

### 算法设计

#### 优化求解模块

##### Gurobi 建模的约束分类

在使用 Python 调用 Gurobi 求解器构建上述 SOCP 模型时，需对各约束和变量进行工程化处理。以下从三个维度说明约束的处理方式。

**1. 应纳入 Gurobi 模型的约束（作为显式约束添加）**

以下约束不能通过变量界来表达，必须作为独立约束写入模型：

- **式(2)**：承载力下界约束 $hc \leq \sum_{i \in IDC} P_{IDC,i,t}$，对所有 $t$ 逐条添加线性约束
- **式(3)(4)**：节点功率平衡等式约束，对所有节点 $i$、时段 $t$ 添加等式线性约束
- **式(5)**：二阶锥松弛约束，使用 Gurobi 的 `addQConstr` 或 `addGenConstrNorm` 添加二次约束 $\|(2T_{ij,t},\; 2Z_{ij,t},\; U_{i,t}-U_{j,t})\|_2 \leq U_{i,t}+U_{j,t}$
- **式(6)**：辅助变量对称/反对称等式约束 $T_{ij,t}=T_{ji,t}$，$Z_{ij,t}=-Z_{ji,t}$，逐支路添加
- **式(7)**：相角参考约束（线性等式），对每个环 $k$、每个时段 $t$ 添加
- **式(8)(9)**：对角元素定义等式 $T_{ii,t}=U_{i,t}$，$Z_{ii,t}=0$，逐节点添加
- **式(17)**：任务到达量定义等式 $\lambda_{t,u}=\lambda_{t,u}^{\text{shape}} \cdot scale$，逐节点逐时段添加线性等式约束
- **式(18)(19)**：队列状态转移等式约束，逐节点逐时段逐延迟级添加
- **式(20)**：初始条件等式约束 $q^{(d)}_{0,u}=0$（$d\geq1$），逐节点逐级添加
- **式(21)**：缓存剩余量等式约束，逐节点逐时段逐延迟级添加
- **式(23)**：最高级缓存清空约束 $r^{(D)}_{t,u}=0$，逐节点逐时段添加等式约束
- **式(24)**：带宽约束（线性不等式），逐链路逐时段添加
- **式(29)**：数据中心功耗等式约束，逐节点逐时段添加线性等式约束

**2. 冗余约束（不应单独添加，已被其他约束或变量界隐含）**

以下约束在 Gurobi 模型中**无需单独添加**：

- **式(14)**（变量关系定义）：$T_{ij,t}=V_{i,t}V_{j,t}\cos\theta_{ij,t}$ 等是辅助变量的物理含义说明，在 SOCP 松弛框架下 $T_{ij,t}$、$Z_{ij,t}$、$U_{i,t}$ 已作为独立决策变量处理，该等式关系由式(5)的二阶锥约束松弛替代，不再显式添加（添加会引入非线性，破坏 SOCP 结构）
- **式(22)**（$r^{(d)}_{t,u}\geq 0$）：通过在变量声明时设置下界 $lb=0$ 即可隐含此约束，无需单独添加不等式约束
- **式(25)**（$p^{(d)}_{t,u}\geq 0$，$y^{(d)}_{t,u\to v}\geq 0$）：同上，通过变量下界 $lb=0$ 实现
- **式(26)**（$\lambda_{t,u}\geq 0$）：通过变量下界 $lb=0$ 实现

**3. 应在变量声明时通过上下界规定的范围**

以下量直接在 `model.addVar` 或 `model.addVars` 时设置 `lb`/`ub`，避免生成多余约束行：

| 变量 | 下界 `lb` | 上界 `ub` | 对应数学约束 |
|------|-----------|-----------|-------------|
| $U_{i,t}$ | $U_{i,\min}$ | $U_{i,\max}$ | 式(10) |
| $P_{G,i,t}$ | $P_{Gi,\min}$ | $P_{Gi,\max}$ | 式(11) |
| $Q_{G,i,t}$ | $Q_{Gi,\min}$ | $Q_{Gi,\max}$ | 式(12) |
| $r^{(d)}_{t,u}$ | $0$ | $+\infty$ | 式(22) |
| $p^{(d)}_{t,u}$ | $0$ | $\mu_{\max,u}$（可选） | 式(25) |
| $y^{(d)}_{t,u\to v}$ | $0$ | $+\infty$ | 式(25) |
| $\lambda_{t,u}$ | $0$ | $+\infty$ | 式(26) |
| $scale$ | $0$ | $+\infty$ | — |
| $hc$ | $0$ | $+\infty$ | — |

特别说明：式(13) $U_{0,t}=1.1$ 可通过将参考节点 $U_{0,t}$ 声明为 $lb=ub=1.1$ 的固定变量（或直接代入参数）实现，无需添加为约束。式(27) $\sum_d p^{(d)}_{t,u} \leq \mu_{\max,u}$ 为多变量线性不等式，不能仅通过单变量界实现，须作为显式约束添加。

---

#### 结果保存、读取与可视化模块

优化求解完成后，结果处理分为三个独立子模块：

**结果保存模块 `save_results(model, scenario_id, output_dir)`**

从 Gurobi 模型对象中提取所有决策变量的最优值，以结构化格式持久化存储：

- 提取变量值：遍历所有决策变量，调用 `.X` 属性获取最优值，整理为 `dict` 或 `numpy` 数组
- 存储格式：以场景编号 `scenario_id` 为键，将结果保存至 `output_dir/scenario_{id}/results.npz`（推荐 `numpy.savez_compressed`，兼顾读写速度与压缩比）；同时将标量结果（$hc$、$scale$、求解时间、目标值）追加写入汇总文件 `output_dir/summary.csv`
- 线程安全：汇总 CSV 的写入需加文件锁（`filelock` 或 `threading.Lock`），避免并行场景同时写入时发生竞态

**结果读取模块 `load_results(scenario_id, output_dir)`**

从磁盘加载指定场景的结果：

- 从 `results.npz` 中反序列化各变量数组，重建为与求解阶段一致的索引结构（节点、时段、延迟级）
- 从 `summary.csv` 中读取标量汇总信息
- 返回统一的 `ScenarioResult` 数据类，供分析和可视化模块调用

**可视化模块 `visualize_results(result, scenario_id, fig_dir)`**

对单场景结果生成标准图表并保存：

- 承载力时序曲线：$hc$ 与各 IDC 节点 $P_{IDC,i,t}$ 的时序对比折线图
- 节点电压分布：各节点 $V_{i,t}=\sqrt{U_{i,t}}$ 的时序热力图或折线图，标注上下限
- 任务调度甘特图/堆叠图：各算力节点 $p^{(d)}_{t,u}$、$r^{(d)}_{t,u}$ 的时序堆叠柱状图
- 支路潮流：由辅助变量后处理计算 $P_{ij,t}$、$Q_{ij,t}$，绘制线路负载率时序图(依据下式计算)
  $$
P_{ij, t} = -U_{i, t} G_{ij, t} + \left( T_{ij, t} G_{ij, t} + Z_{ij, t} B_{ij, t} \right), \quad \forall (i,j) \in B, \forall t \in T_{\text{set}} \tag{29}
$$

$$
Q_{ij, t} = U_{i, t} B_{ij, t} + \left( -T_{ij, t} B_{ij, t} + Z_{ij, t} G_{ij, t} \right), \quad \forall (i,j) \in B, \forall t \in T_{\text{set}} \tag{30}
$$
- 图片保存：使用 `matplotlib` 的非交互后端（`Agg`），调用 `fig.savefig(path, dpi=150, bbox_inches='tight')` 后立即 `plt.close(fig)`，避免内存泄漏；所有图片保存至 `fig_dir/scenario_{id}/`

---

#### 场景遍历求解流程

本模块采用最基本的场景遍历法，通过对场景集合的逐一迭代完成全量求解，并在所有场景结束后进行跨场景汇总分析。

**单场景求解流水线 `run_single_scenario(scenario_id, scenario_data, config)`**

每次调用执行完整的"数据输入—优化求解—结果保存—可视化"流水线：

```
输入场景数据 scenario_data
    ↓
build_model(scenario_data, config)      # 构建 Gurobi 模型
    ↓
model.optimize()                         # 调用求解器
    ↓
[求解成功] → save_results(...)           # 结果持久化（含加锁写 CSV）
    ↓
[后台线程] → visualize_results(...)      # 异步可视化（不阻塞下一场景）
    ↓
返回 (scenario_id, hc, status)
```

可视化任务提交给独立的线程池（`concurrent.futures.ThreadPoolExecutor`），与求解主线程解耦，避免画图 I/O 阻塞下一场景的启动。

**场景遍历主流程**

```
初始化场景列表 scenarios = [s_0, s_1, ..., s_{N-1}]
初始化进程池 ProcessPoolExecutor(max_workers=W)   # W ≤ CPU核数，兼顾内存占用
初始化线程池 ThreadPoolExecutor(max_workers=V)    # 用于异步可视化

for batch in chunk(scenarios, batch_size):         # 分批提交，控制内存峰值
    futures = [pool.submit(run_single_scenario, s) for s in batch]
    for f in as_completed(futures):
        result = f.result()
        log_progress(result)                        # 主进程记录进度

等待所有可视化线程完成
关闭线程池和进程池

↓

跨场景汇总分析 analyze_all_scenarios(output_dir)
```

**并发策略说明：**

- 优化求解（CPU 密集）使用**进程池**（`ProcessPoolExecutor`），绕过 GIL，每个进程独立持有一个 Gurobi 模型实例，Gurobi 自身的多线程参数（`Threads`）建议设为 `max(1, total_cores // W)` 以避免超额订阅
- 可视化与文件 I/O（I/O 密集）使用**线程池**（`ThreadPoolExecutor`），在求解结果保存后立即以 `fire-and-forget` 方式提交，不等待完成即可启动下一场景求解
- 汇总 CSV 写入需加锁（进程间锁使用 `filelock.FileLock`），防止多进程同时写入损坏文件
- 各场景的 `.npz` 结果文件路径唯一（含 `scenario_id`），无写入冲突，无需加锁

---

#### 跨场景汇总分析模块

所有场景求解完毕后，执行 `analyze_all_scenarios(output_dir)`，流程如下：

```
读取 summary.csv                          # 加载所有场景标量汇总
    ↓
for scenario_id in all_scenarios:
    result = load_results(scenario_id)    # 逐场景读取完整结果
    提取关键指标（hc, 电压越限率, 线路负载率峰值等）
    ↓
汇总统计
    - hc 的均值、标准差、分位数分布
    - 各节点电压越限频次热力图
    - 各线路潮流负载率箱线图
    - scale 与 hc 的散点图（验证线性关系）
    ↓
保存汇总图表至 output_dir/analysis/
输出汇总报告 output_dir/analysis/report.csv
```

汇总分析阶段为串行执行（已无求解压力），重点保证结果的完整性和图表的可读性。各分析图表同样使用 `Agg` 后端非交互渲染后立即关闭，防止内存累积。
