
# 基于数据中心空间可转移负荷虚拟备用服务论文返修意见对应修改方向及参考文献

---

# 1. 缺少潮流、线路容量和阻塞约束，无法验证跨区域输电阻塞缓解作用

## 专家意见

论文以缓解跨区域输电阻塞为核心动机，但当前模型仅描述了区域间负荷迁移和备用容量变化，没有建立：

- 电网节点模型；
- 潮流约束；
- 联络线容量约束；
- 阻塞条件。

因此无法证明数据中心空间迁移真正缓解了输电阻塞。

---

## 当前论文不足

当前模型：

数据中心区域i迁移任务至区域j：

$$
P_i^{load}\downarrow
$$

$$
P_j^{load}\uparrow
$$

但是缺少：

$$
P_{ij}\leq F_{ij}^{max}
$$

无法描述：

区域i备用不足，但区域j备用富余，却由于输电瓶颈无法共享的问题。

---

## 建议修改方向

引入网络约束备用市场模型：

节点：

- 火电机组节点；
- 数据中心节点；
- 负荷节点。

建立：

## DC潮流模型

$$
P_{ij,t}=B_{ij}(\theta_i-\theta_j)
$$

线路容量：

$$
-F_{ij}^{max}
\leq
P_{ij,t}
\leq
F_{ij}^{max}
$$

备用调用后：

$$
-F_{ij}^{max}
\leq
P_{ij,t}+\Delta P_{ij,t}
\leq
F_{ij}^{max}
$$

形成：

“备用资源存在，但由于线路阻塞无法传输”

与

“通过数据中心任务迁移释放跨区域备用能力”

的对比。

---

## 推荐参考论文

### [1] Cai Zhi, Dai Sai, Cui Hui, et al.

**Provincial reserve capacity retention scheme for regional power grid (I): mechanism design**

IEEE / 中国电机工程学报, 2023

### 参考价值

该论文研究：

- 区域备用共享；
- 分区备用责任；
- 区域间备用约束。

可借鉴：

区域备用需求约束和跨区域备用协调机制。

---

### [2] Wang et al.

**Security-Constrained Unit Commitment With Transmission-Constrained Reserve**

IEEE Transactions on Power Systems

### 参考价值

典型：

SCUC + Reserve + Transmission constraint。

可用于构建：

安全约束备用出清模型。

---

# 2. 虚拟备用未考虑任务迁移时延、持续时间、失败概率和负荷回弹

## 专家意见

当前论文认为：

数据中心可以迁移任务，因此可以提供备用。

但是备用服务不仅要求：

“理论容量”

还要求：

- 响应速度；
- 持续时间；
- 可恢复能力；
- 可靠性。

---

## 当前论文不足

当前模型主要考虑：

任务迁移量：

$$
y_{u\rightarrow v}
$$

带宽：

$$
B_{uv}
$$

功率：

$$
P_{DC}
$$

但没有：

响应时间：

$$
T_{mig}
$$

持续时间：

$$
\tau
$$

失败概率：

$$
p_f
$$

恢复阶段：

$$
P_{rebound}
$$

---

## 建议修改方向

建立数据中心备用可靠性模型：

备用有效容量：

$$
R^{eff}
=
R^{max}
(1-p_f)
$$

响应约束：

$$
T_{response}
=
T_{communication}
+
T_{migration}
\leq T_{reserve}
$$

持续备用：

$$
R_t
\leq
R_{duration}
$$

增加：

任务迁移后负荷恢复过程：

$$
P_t^{rebound}
$$

---

## 推荐参考论文

### [3] Wu Zhaoyuan et al.

**Incentivizing the spatiotemporal flexibility of data centers toward power system coordination**

IEEE Transactions on Network Science and Engineering, 2023

### 参考价值

该论文重点研究：

- 数据中心空间灵活性；
- 时间迁移能力；
- 电力系统协调。

可用于补充：

数据中心灵活性的时间维度。

---

### [4] Wan Tong et al.

**Internet data centers participating in electricity network transition considering carbon-oriented demand response**

Applied Energy, 329, 2023

### 参考价值

关注：

数据中心参与电网服务时：

- 需求响应；
- 运行约束；
- 服务可靠性。

---

# 3. 仿真通过增加低报价供应商导致价格下降，无法证明任务迁移机制贡献

## 专家意见

目前：

场景1：

传统备用

场景2：

增加CRVRC

价格下降。

但是：

价格下降可能只是因为：

供应商数量增加。

无法证明：

“数据中心空间迁移”本身创造价值。

---

## 建议修改方向

增加控制变量实验。

至少设置：

## Case 1

传统备用市场

## Case 2

增加普通备用供应商

（容量与CRVRC一致）

## Case 3

增加数据中心虚拟备用

比较：

$$
\Delta C_{DC}
=
C_{Case2}-C_{Case3}
$$

证明：

下降来自：

任务迁移能力。

---

## 推荐参考论文

### [5] Müller et al.

**Aggregation and Disaggregation of Energetic Flexibility from Distributed Energy Resources**

2017

### 参考价值

研究：

不同柔性资源聚合后：

如何形成市场价值。

可用于设计：

数据中心柔性资源贡献验证。

---

# 4. 市场假设完全竞争和成本报价，没有考虑策略报价和收益分配

## 专家意见

当前论文假设：

完全竞争市场。

报价：

$$
\lambda=C
$$

但实际：

- 数据中心运营商；
- 火电机组；
- 联合体；

均可能策略报价。

---

## 建议修改方向

将报价模型改为：

主体利润最大化：

$$
\max \Pi_i
$$

其中：

$$
\Pi_i
=
Revenue
-
Cost
$$

考虑：

- 市场价格；
- 机会成本；
- 迁移成本；
- 违约风险。

---

## 推荐参考论文

### [6] Nair & Annaswamy

**A game-theoretic, market-based approach to extract flexibility from distributed energy resources**

2024

### 参考价值

建立：

DER参与市场的博弈模型。

包括：

- 市场运营商；
- 灵活资源；
- 策略报价。

可借鉴：

数据中心联合体报价机制。

---

# 5. 备用容量和价格量纲错误

## 专家意见

当前：

备用容量：

MW

价格：

元/MWh

但是收益：

直接：

$$
Revenue=\lambda R
$$

存在单位错误。

---

## 问题分析

备用服务通常包括：

## 容量费用

$$
C_{cap}
=
\lambda_{cap}
(MW)
$$

单位：

元/MW

## 能量费用

备用调用后：

$$
C_{energy}
=
\lambda_{energy}
(MWh)
$$

单位：

元/MWh

二者不能混合。

---

## 建议修改

收益：

$$
R=
C_{cap}
+
C_{energy}
-
C_{mig}
$$

其中：

容量收益：

$$
R_{cap}
=
\lambda_{cap}Q
$$

调用收益：

$$
R_{energy}
=
\lambda_{energy}E
$$

---

## 推荐参考论文

### [7] Zou Peng et al.

**Design and practice of ancillary service market mechanism for power reserve in Shanxi Province**

电网技术, 2024

### 参考价值

详细描述：

备用辅助服务市场：

- 容量补偿；
- 电量补偿；
- 结算机制。

---

# 6. 参数不足、数据来源缺失、无法复现

## 专家意见

当前：

表2只给参数范围。

例如：

数据中心：

任务量范围；

功耗系数范围。

但是：

没有：

- 来源；
- 具体参数；
- 敏感性分析。

---

## 建议修改方向

增加：

## 参数来源表

例如：

| 参数         | 来源             |
| ------------ | ---------------- |
| 服务器功耗   | SPEC Power       |
| 任务迁移时间 | 数据中心调度文献 |
| 通信带宽     | IDC实际参数      |
| 备用价格     | 市场数据         |

---

增加敏感性：

## 1. 带宽敏感性

$$
B_{max}
$$

## 2. 迁移成本敏感性

$$
C_{mig}
$$

## 3. 数据中心规模

$$
N_{DC}
$$

## 4. 输电容量

$$
F_{line}
$$

---

## 推荐参考论文

### [8] Dai et al.

**A Distributionally Robust Chance-Constrained Offering Strategy for Distributed Energy Resources in Joint Energy and Frequency Regulation Markets**

Electric Power Systems Research, 2025

### 参考价值

研究：

聚合灵活资源参与辅助服务市场。

重点：

- 灵活容量评估；
- 市场报价；
- 不确定性。

---

# 7. （建议新增创新方向）将传统(P,Q)报价升级为多面体报价

## 为什么需要多面体？

传统备用资源：

一个主体：

$$
(P,\lambda)
$$

即可。

但是数据中心联合体：

包含：

DC1:

任务增加

DC2:

任务减少

DC3:

迁移受限。

因此：

备用能力不是一个标量。

而是：

$$
\Omega
=
\{x|Ax\leq b\}
$$

即：

可行域。

---

# 推荐参考论文

## [9]

**Aggregation Method and Bidding Strategy for Virtual Power Plants in Energy and Frequency Regulation Markets Using Zonotopes**

Energy, 2025

### 核心思想

将多个柔性资源：

聚合形成：

凸多面体可行域。

提出：

$$
\Omega
=
\{P|MP\leq N\}
$$

然后用于：

市场报价。

与你提出：

“每个价格对应一个多面体”

高度相关。

---

## [10]

**Integrating High-DER-Penetrated Distribution Systems into Energy Market with Feasible Region and Accompanying Strategic Bidding**

### 核心思想

传统市场：

$$
(P,\lambda)
$$

不足。

提出：

资源提交：

Feasible Region。

市场根据：

可行域进行出清。

与你的新版模型方向高度一致。

---

# 推荐新版论文核心贡献定位

建议将论文重新定位为：

## 面向网络约束备用市场的数据中心算力-电力协同柔性资源多面体报价与出清机制

核心创新：

1. 建立考虑电网潮流约束的数据中心虚拟备用模型；
2. 建立考虑迁移时延、持续时间和可靠性的备用能力评估模型；
3. 提出数据中心-火电联合体的多维柔性可行域报价机制；
4. 建立基于多面体报价的备用市场出清模型。

---

# 最优先阅读顺序

1. Feasible region bidding / polyhedral bidding

   - [9]
   - [10]
2. Network constrained reserve market

   - [1]
   - [2]
3. Data center flexibility

   - [3]
   - [4]
4. Market bidding/game

   - [6]
5. Ancillary service settlement

   - [7]
