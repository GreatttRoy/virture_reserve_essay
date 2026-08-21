# 数据中心空间可转移负荷虚拟备用论文返修意见对应高水平参考文献

---

# 1. 缺少潮流、线路容量和阻塞约束，无法验证跨区域输电阻塞缓解作用

## 专家意见

论文以缓解跨区域输电阻塞为核心动机，但目前模型仅考虑：

- 数据中心任务迁移；
- 区域负荷变化；
- 备用容量变化；

未建立：

- 电网节点；
- 潮流方程；
- 线路容量约束；
- 输电阻塞。

因此无法证明：

数据中心空间迁移是否真正缓解跨区域备用共享中的网络瓶颈。

---

# 修改方向

将原来的区域级模型升级为：

“网络约束下的数据中心虚拟备用市场模型”。

增加：

## DC潮流

$$
P_{ij,t}=B_{ij}(\theta_i-\theta_j)
$$

## 线路容量约束

$$
-F_{ij}^{max}
\leq
P_{ij,t}
\leq
F_{ij}^{max}
$$

## 备用响应后的安全约束

$$
-F_{ij}^{max}
\leq
P_{ij,t}+\Delta P_{ij,t}
\leq
F_{ij}^{max}
$$

证明：

没有数据中心迁移：

区域备用无法共享；

加入数据中心空间迁移：

降低阻塞风险。

---

# 推荐参考论文

## [1]

Cai Zhi, Dai Sai, Cui Hui, et al.

**Provincial reserve capacity retention scheme for regional power grid (II): optimization model**

中国电机工程学报, 2023

## 支撑内容

该系列论文研究：

- 区域备用容量配置；
- 分区备用责任；
- 区域间备用协调。

可借鉴：

备用需求与区域网络约束结合。

---

## [2]

Wang et al.

**Security-Constrained Unit Commitment With Transmission-Constrained Reserve**

IEEE Transactions on Power Systems

## 支撑内容

该论文建立：

- SCUC；
- 备用约束；
- 输电约束。

适合作为：

跨区域备用市场网络约束建模依据。

---

# 2. 虚拟备用未考虑任务迁移时延、持续时间、失败和负荷回弹

---

# 专家意见

当前论文把：

“可迁移任务量”

直接等价为：

“备用能力”。

但是实际备用服务需要考虑：

- 响应时间；
- 持续时间；
- 调节可靠性；
- 恢复过程。

---

# 修改方向

建立数据中心备用可靠性模型：

## 响应时间

$$
T_{resp}
=
T_{communication}
+
T_{migration}
$$

满足：

$$
T_{resp}
\leq
T_{reserve}
$$

---

## 有效备用容量

$$
R^{eff}
=
R^{max}(1-p_f)
$$

其中：

$p_f$

为迁移失败概率。

---

## 持续备用能力

$$
R_t
\leq
R_{duration}
$$

---

## 负荷恢复约束

考虑：

迁移结束后任务回流：

$$
P_{rebound}
$$

避免：

虚拟备用只是一瞬间释放。

---

# 推荐参考论文

## [3]

Wu Zhaoyuan, et al.

**Incentivizing the spatiotemporal flexibility of data centers toward power system coordination**

IEEE Transactions on Network Science and Engineering, 2023

## 支撑内容

重点：

- 数据中心空间灵活性；
- 时间迁移；
- 电力系统协调。

可用于：

建立数据中心备用能力评价模型。

---

## [4]

Wan Tong, et al.

**Internet data centers participating in electricity network transition considering carbon-oriented demand response**

Applied Energy, 329, 2023, 120305

## 支撑内容

研究：

数据中心参与电网服务：

- 需求响应；
- 运行约束；
- 用户侧收益。

适合补充：

备用服务可靠性。

---

# 3. 仿真中价格下降无法证明任务迁移机制贡献

---

# 专家意见

目前：

增加CRVRC供应商

↓

供应增加

↓

价格下降

无法区分：

到底是：

供应商数量增加导致下降；

还是：

数据中心空间迁移创造价值。

---

# 修改方向

增加控制变量实验。

设置：

## Case 1

传统备用供应商

## Case 2

增加同等容量普通备用资源

## Case 3

增加数据中心虚拟备用

比较：

$$
\Delta C
=
C_{Case2}
-
C_{Case3}
$$

证明：

成本降低来自：

空间迁移能力。

---

# 推荐参考论文

## [5]

Wang Siyuan, Wu Wenchuan, et al.

**Aggregate Flexibility of Virtual Power Plants With Temporal Coupling Constraints**

IEEE Transactions on Smart Grid, 2021, 12(6):5043-5051

## 支撑内容

研究：

VPP聚合柔性资源时：

- 时间耦合；
- 聚合能力；
- 灵活性边界。

可用于：

证明：

数据中心柔性本身带来的市场价值。

---

# 4. 完全竞争和成本报价假设不足

---

# 专家意见

当前：

$$
Price=Cost
$$

假设：

完全竞争。

但是实际：

- 数据中心运营商；
- 火电机组；
- 联合体；

均可能策略报价。

---

# 修改方向

将报价模型改为：

主体利润最大化：

$$
\max \Pi_i
$$

考虑：

$$
\Pi_i
=
Revenue
-
Cost
-
Risk
$$

建立：

策略报价。

---

# 推荐参考论文

## [6]

Baringo L., Conejo A.J.

**Offering strategy of a wind-power producer in the day-ahead market**

IEEE Transactions on Power Systems

## 支撑内容

研究：

新能源主体如何：

- 预测市场；
- 策略报价；
- 最大化收益。

可迁移到：

数据中心虚拟备用报价。

---

## [7]

Hobbs B.F.

**Linear complementarity models of Nash-Cournot competition in bilateral and poolco power markets**

IEEE Transactions on Power Systems

## 支撑内容

经典：

电力市场博弈模型。

用于：

分析：

联合体市场力。

---

# 5. 备用容量收益存在量纲错误

---

# 专家意见

目前：

容量：

MW

价格：

元/MWh

直接：

$$
Revenue=\lambda R
$$

量纲错误。

---

# 修改方向

区分：

## 容量市场收益

$$
R_{cap}
=
\lambda_{cap}
Q
$$

其中：

$$
\lambda_{cap}
:
元/MW
$$

---

## 调用能量收益

$$
R_{energy}
=
\lambda_{energy}E
$$

其中：

$$
\lambda_{energy}
:
元/MWh
$$

---

# 推荐参考论文

## [8]

Zou Peng, Cui Xiaorui, He Xiran, et al.

**Design and practice of ancillary service market mechanism for power reserve in Shanxi Province**

电网技术, 2024, 48(6):2490-2501

## 支撑内容

包含：

- 备用辅助服务机制；
- 容量补偿；
- 调用补偿；
- 市场结算。

---

# 6. 参数不足，缺少复现性和敏感性分析

---

# 专家意见

当前：

只有参数范围。

缺少：

- 数据来源；
- 实际参数；
- 敏感性。

---

# 修改方向

增加：

## 参数来源

| 参数         | 来源             |
| ------------ | ---------------- |
| 服务器功耗   | SPEC Power       |
| 任务迁移时间 | IDC调度文献      |
| 通信带宽     | IDC网络参数      |
| 备用价格     | 辅助服务市场数据 |

---

增加敏感性：

## 数据中心规模

$$
N_{DC}
$$

## 带宽

$$
B_{max}
$$

## 迁移成本

$$
C_{mig}
$$

## 输电容量

$$
F_{line}
$$

---

# 推荐参考论文

## [9]

Siyuan Wang, Wenchuan Wu.

**Aggregate Feasible Region of DERs: Exact Formulation and Approximate Models**

IEEE Transactions on Smart Grid, 2022

## 支撑内容

研究：

聚合灵活资源：

- 精确可行域；
- 近似模型；
- 参数影响。

适合作为：

敏感性和灵活性边界分析依据。

---

# 7. 核心创新方向：由(P,Q)报价升级为多面体报价

---

# 为什么需要多面体？

传统备用资源：

$$
(price,capacity)
$$

即可描述。

但是数据中心联合体：

包含：

DC1

DC2

DC3

任务迁移满足：

$$
Ax\leq b
$$

不同数据中心之间存在：

- 任务守恒；
- 带宽限制；
- SLA约束；
- 节点功率限制。

因此备用能力：

不是：

$$
0<P<P_{max}
$$

而是：

$$
\Omega
=
\{P|AP\leq b\}
$$

即：

柔性可行域。

---

# 推荐参考论文

## [10]

Wang Siyuan, Wu Wenchuan, et al.

**Aggregate Flexibility of Virtual Power Plants With Temporal Coupling Constraints**

IEEE Transactions on Smart Grid, 2021

## 支撑内容

提出：

VPP高维柔性区域。

核心：

利用：

high-dimensional polytope

描述：

聚合资源能力。

与你：

“联合体提交多面体”

高度一致。

---

## [11]

Lin Wei, Zhao Changhong.

**AC-Feasible Power Transfer Regions of Virtual Power Plants: Characterization and Application**

IEEE Transactions on Power Systems

## 支撑内容

研究：

VPP与电网交互时：

不是提交一个功率点，

而是：

提交可行传输区域。

可用于支撑：

数据中心虚拟备用多面体报价。

---

## [12]

Riaz Shariq, Mancarella Pierluigi.

**On Feasibility and Flexibility Operating Regions of Virtual Power Plants and TSO/DSO Interfaces**

IEEE Transactions on Smart Grid

## 支撑内容

提出：

VPP flexibility operating region。

强调：

VPP参与电网服务需要：

可行域描述。

---

# 最终推荐新版论文定位

## 面向网络约束备用市场的数据中心算力-电力协同柔性资源多面体报价与出清机制

核心贡献：

1. 建立考虑潮流约束的数据中心虚拟备用模型；
2. 建立考虑迁移动态过程的备用可靠性模型；
3. 将数据中心-火电联合体备用能力表示为多面体柔性区域；
4. 提出基于多面体报价的备用市场出清方法。

---

# 推荐优先阅读顺序

IEEE TSG 2021
Aggregate Flexibility of Virtual Power Plants With Temporal Coupling Constraints

（支撑多面体）

↓

IEEE TPS
AC-Feasible Power Transfer Regions of VPPs

（支撑网络约束）

↓

Applied Energy 2023
Internet data centers participating in electricity network transition

（支撑数据中心参与电网）

↓

电网技术 2024
山西备用辅助服务市场机制

（支撑市场结算）

↓

IEEE TPS
Security-Constrained Unit Commitment With Transmission-Constrained Reserve

（支撑备用+阻塞）
