# 基于数据中心空间可转移负荷的虚拟备用服务设计（修订稿中文版）

**作者：**左婧、卢嘉铭、冯浩洋、王清玲、王一波、杜文娇、曾镇扬、杨平

**作者单位：**（1）广东电网有限责任公司管理科学研究院，广东广州 510220；（2）华南理工大学，广东广州 510641。

**通讯作者：**卢嘉铭（202511083602@mail.scut.edu.cn）；杨平（eppyang@scut.edu.cn）。

**摘要：**本文研究由可中断智算任务空间迁移提供虚拟备用的问题。模型以任务数据量为基础，统一任务速率、带宽和调度周期的量纲，并纳入队列、传播时延、传输时长、迁移完成时间和共同截止时间。进一步以截止时未完成任务数为损失，建立样本条件风险价值（CVaR）模型，并映射为显式货币风险成本。跨区域虚拟备用联合体（CRVRC）通过联合报量报价与阶梯定价协调数据中心运营商和发电运营商。文中保留的三个算例仍是原确定性模型的基线结果，尚未用于验证新增的时延和风险模型。

**关键词：**虚拟备用服务；智算中心；任务空间迁移；截止时间；带宽；条件风险价值；联合定价

**中图分类号：**TM73；F123.9　**文献标志码：**A

# 1. 引言

## 1.1. 研究背景与问题提出

随着风电、光伏等可再生能源的大规模接入，电力系统对备用服务的需求不断增加，以应对预设故障场景以及新能源出力和负荷预测偏差 [1,2]。增加本地备用供给需要承担相应的容量建设和运行成本，跨区域调用发电备用则受到联络线输送能力的限制，且输电线路扩容还面临建设周期、投资和通道资源等约束。因此，有必要拓展备用供给方式，提高区域间灵活资源的协同利用能力。

与此同时，辅助服务市场逐步向分布式资源开放，为利用需求侧灵活性补充传统发电侧调节能力提供了条件 [3]。数据中心可将部分计算任务转移至其他区域处理，在源区域释放用电负荷，并由目的区域的计算与发电资源承接新增需求，从而为源区域提供备用服务。这种方式利用任务迁移调整负荷的空间分布，为受输电能力限制的区域补充备用提供了新的途径。其实现不仅取决于任务能否及时迁移，还需要协调源端负荷削减与目的端发电支撑，并明确跨区域资源的交易和收益分配方式。为此，本文研究数据中心与发电侧资源协同提供跨区域虚拟备用的容量关系、交易机制和参与条件。

## 1.2. 相关研究进展

### 1.2.1. 数据中心任务调度与灵活性评估

数据中心可通过计算任务调度及用能设备运行调整参与电力系统调节。Aikema 等 [4] 研究了数据中心提供辅助服务的可行性，Wang 等 [5] 利用计算负荷灵活性提供频率调节，Fu 等 [6] 进一步评估了数据中心提供调频服务的能力。Senga 等 [7] 分析了数据中心负荷灵活性对系统运行成本和碳排放的影响。

相关研究进一步扩展至计算任务的时空调度。Yang 等 [8]、Lindberg 等 [9] 和 Zhu 等 [10] 分别研究了任务时空迁移下的碳排放管理、地理负荷转移及迁移潜力。Hogade 等 [11] 将能源与通信网络条件纳入工作负荷管理，Wang 等 [12] 和 Li 等 [13] 分别将计算负荷转移与灵活任务调度纳入综合能源调度和日内最优潮流。Han 等 [14] 进一步考虑数据传输约束和工作负荷不确定性，评估跨区域数据中心集群的可调度容量。

在利用任务时空调度调整区域用电需求方面，Wan 等 [15] 将交互型工作负荷的跨数据中心分配和批处理任务的时间调度纳入需求响应，分析其对电网转型与输电扩展规划的影响。该研究与本文均利用数据中心的空间灵活性实现跨区域负荷调整，但其空间调节主要通过交互型请求的跨中心分配实现，本文则关注已到达的可中断计算任务通过迁移提供虚拟备用，需要进一步刻画传输、排队及截止完成情况，以确定源区域能否在备用响应窗口内形成并维持所需的负荷削减。

综上，已有研究已将任务时空调度、通信约束和处理能力纳入数据中心灵活性分析，并考虑工作负荷不确定性对可调度容量的影响。面向故障或预测偏差造成的区域备用缺额，任务迁移需要在规定的响应窗口内形成可持续的负荷削减，因此仅评估可迁移规模尚不足以确定可用备用。为此，需要将传输、在途、排队和处理过程与截止要求相结合，计及迁移额外功耗，并明确迁移任务与交付量的对应关系，避免将未迁移任务的延迟执行或同一任务的重复计量纳入空间虚拟备用，为可交付容量的评估提供依据。

### 1.2.2. 数据中心与发电资源的协同调节

数据中心的协同调节既涉及不同中心之间的任务安排，也涉及与外部主体的协调。Acun 等 [16] 提出多数据中心协同参与需求响应的框架，Zhang 等 [17] 研究数据中心与负荷聚合商之间的协调。在电网运行层面，Tsiligkaridis 等 [18] 将数据中心灵活性纳入分布式经济调度，Liu 等 [19] 通过数据中心与电网的双层协调支持关键负荷恢复。这些研究将数据中心的任务和负荷调整与其他主体的运行决策相结合，拓展了其灵活性的利用方式。

综上，已有研究通过多中心协作和系统联合调度，将数据中心负荷调整与发电资源运行相结合。在本地备用不足、跨区输电能力受限的情况下，利用任务迁移形成虚拟备用，需要进一步明确源端削减、目的端增载与机组配套容量之间的关系，并结合机组出力裕度、爬坡能力和网络约束确定可用备用，避免仅依据源端削减量评估跨区域服务能力。

### 1.2.3. 数据中心市场参与、策略性行为与收益分配

资源之间的协调需要通过市场交易和收益分配形成参与动力，但数据中心的经济收益还取决于其负荷决策与市场价格之间的相互作用。Brenner 等 [20] 研究了大型数据中心策略性负荷转移对电力市场效率的影响，指出数据中心在一定条件下可通过任务转移改变发电调度与节点电价，使自身电费下降而系统发电成本上升。该研究揭示了数据中心利用空间灵活性影响市场价格的可能性。

当数据中心与发电资源联合参与市场时，需要通过联合报价协调不同资源的成本和容量约束。Mei 等 [21] 将动态需求响应价格与用户满意度纳入电能量和辅助服务联合竞价，Wang 等 [22] 研究了多能源虚拟电厂提供电能量与备用服务的协同调度，Li 等 [23] 提出了考虑不确定性的鲁棒报价方法。这些研究从成本、风险和容量约束等方面描述了不同资源的市场参与行为。

联合报价决定资源参与市场的方式，而收益分配关系到各方参与合作的经济激励。Wu 等 [24] 将数据中心工作负荷的时间与空间调度纳入电力系统优化，并通过电力系统运营机构与云服务企业之间的利润分享激励数据中心参与。该研究已考虑任务转移与发电调度的协同，但两者主要通过系统功率平衡和统一调度相联系，未将源端负荷释放、目的端新增用电与当地发电支撑之间的对应关系作为独立的容量匹配问题加以刻画。对于数据中心与目的区域机组联合提供虚拟备用的情形，还需将双方的容量匹配与联合报价、收入分配相衔接。

综上，已有研究从成本、风险、容量约束和收益分享等方面分析了数据中心及其他灵活资源的市场参与，并揭示了大型数据中心通过策略性负荷转移影响电价、使自身利益与系统经济运行产生偏差的可能性。因此，评估数据中心参与虚拟备用的经济性，需要同时关注系统采购成本与参与者收益。对于数据中心与目的区域机组联合提供备用的情形，双方的可用容量相互制约，承担的成本也存在差异，需将容量匹配与联合报价相衔接，并通过收益分配明确各自的经济回报。在此基础上，有必要建立相互衔接的申报、出清与分配机制，分析不同市场参与结构下的备用采购成本和成员收益，评价数据中心与发电机组协同提供虚拟备用的经济性。

## 1.3. 本文研究内容与主要贡献

基于上述研究，本文提出基于数据中心空间可转移负荷的虚拟备用服务设计，主要贡献如下：

1. 建立统一考虑任务数据量、处理能力、带宽、传输与传播时间、任务队列、迁移完成时间和共同截止时间的任务迁移模型。

2. 设计数据中心与火电机组联合提供的跨区域虚拟备用服务，建立源区域负荷削减、目的区域新增用电与目的区域发电备用之间的容量关系。

3. 构建综合考虑任务迁移成本、机会成本、任务截止时间违约风险和发电机组备用成本的联合报量报价与收益分配方法。

4. 构建考虑可再生能源不确定性和功率缺额的分区域备用调用场景，提出电能量与备用鲁棒联合优化模型，并通过改进的 IEEE 14 节点多区域算例验证所提方法的有效性。

# 适配虚拟备用服务的数据中心负荷建模

## 迁移能力与约束建模

数据中心负荷的时空转移特性是虚拟备用服务的基础,根据时间延迟敏感性，可将负荷划分为在线负载与离线负载两类。在线负载时间弹性低，参与虚拟备用的潜力有限；离线负载具有较强时间灵活性，其中计算密集型任务迁移成本较低、时空弹性较高，是虚拟备用的主要资源。

本文以可空间迁移的计算密集型任务为研究对象，将任务迁移速率建模为决策变量，并以单位服务器处理能力表征任务处理能力。设调度周期为 $\Delta t$ 小时；$a_{u,t}$、$q_{u,t}^{(d)}$和$r_{u,t}^{(d)}$分别表示新到达、待处理和期末未完成的任务数量，单位为$\mathrm{task}$；$p_{u,t}^{(d)}$和$y_{u\to v,t}^{(d)}$分别表示任务处理速率和迁移速率，单位为$\mathrm{task/h}$。$s$为单个任务的平均数据量，单位为$\mathrm{GB/task}$；$B_{uv,t}$为链路带宽，单位为$\mathrm{GB/h}$。因此，在一个调度周期内，迁移数据量和可用链路容量均以$\mathrm{GB}$计：

$$
s y_{u\to v,t}\Delta t \le B_{uv,t}\Delta t,\quad 0\le B_{uv,t}\le\overline B_{uv},\quad (u,v)\in\mathcal E\qquad (1)
$$

$$
P_{IDC,i,t}=\sum_{u\in U_i}\alpha_{u,t}p_{u,t}+\beta_{i,t},\quad i\in IDC\qquad (2)
$$

$$
 p_{u,t}=\sum_{d=0}^{D}p_{u,t}^{(d)},\qquad y_{u\to v,t}=\sum_{d=0}^{D}y_{u\to v,t}^{(d)}\qquad (3)
$$

$$
0\le p_{u,t}\le\overline p_u,\quad u\in U,t\in T\qquad (4)
$$

$$
S_{uv,t}=s y_{u\to v,t}\Delta t\quad[\mathrm{GB}],\qquad
\tau_{uv,t}^{\mathrm{tx}}=\frac{S_{uv,t}}{B_{uv,t}},\qquad
\tau_{uv}^{\mathrm{prop}}=\frac{d_{uv}}{c_f}\qquad (5)
$$

其中，$d_{uv}$为路由距离，单位为$\mathrm{km}$；$c_f$为光纤中的有效传播速度，单位为$\mathrm{km/h}$。链路带宽以$\mathrm{Gbps}$给出时，按$B[\mathrm{GB/h}]=450B[\mathrm{Gbps}]$换算。$\alpha_{u,t}$沿用原文称谓“单位任务功耗系数”，单位为$\mathrm{MWh/task}$，不同中心因服务器、制冷和运行状态不同而取值不同。相同迁移速率在源端释放$\alpha_{u,t}y_{u\to v,t}~\mathrm{MW}$，在目的端增加$\alpha_{v,t+n_{uv,t}}y_{u\to v,t}~\mathrm{MW}$，两者通常不相等；目的端备用约束采用目的中心自身系数。$\beta_{i,t}$为固定功率，单位为$\mathrm{MW}$。

参照 Zhang [25] 的离散多级队列，$d$表示任务等待年龄。假设任务具有共同释放时段$t_0$和共同截止时段$t_D$，令$D=t_D-t_0$。新到达和迁移到达的任务进入年龄为零的队列，未处理任务每周期推进一个年龄层。由于$p$和$y$为速率变量，进入队列平衡式时均乘以调度周期$\Delta t$转换为任务数量：

$$
q_{u,t}^{(0)}=a_{u,t}+\sum_{v:(v,u)\in\mathcal E}y_{v\to u,t-n_{vu,t}}^{(0)}\Delta t,\qquad (3a)
$$

$$
q_{u,t}^{(d)}=r_{u,t-1}^{(d-1)}+\sum_{v:(v,u)\in\mathcal E}y_{v\to u,t-n_{vu,t}}^{(d)}\Delta t,\quad d=1,\ldots,D,\qquad (3b)
$$

$$
r_{u,t}^{(d)}=q_{u,t}^{(d)}-p_{u,t}^{(d)}\Delta t-\sum_{v:(u,v)\in\mathcal E}y_{u\to v,t}^{(d)}\Delta t,\quad d=0,\ldots,D,\qquad (3c)
$$

$$
r_{u,t}^{(D)}=0,\quad u\in U,\ t\le t_D.\qquad (3d)
$$

末式为名义计划下的硬截止约束。不确定场景中的截止未完成量保留为非负违约变量，用于后续风险计量。迁移数据到达前，目的中心不得处理相应任务。对一次迁移批次，纯传输占用的离散时段数为 $n_{uv,t}^{\mathrm{tx}}=\lceil\tau_{uv,t}^{\mathrm{tx}}/\Delta t\rceil$；含传播时延的到达时段偏移为：

$$
n_{uv,t}=\left\lceil\frac{\tau_{uv,t}^{\mathrm{tx}}+\tau_{uv}^{\mathrm{prop}}}{\Delta t}\right\rceil,\quad 0\le n_{uv,t}\le D.\qquad (5a)
$$

因此，任务速率、任务数量、数据量、带宽和调度周期之间的量纲保持一致。队列显式表示等待过程，不另对可中断批处理任务套用M/M/1近似。

基于上述约束，定义跨区域数据中心迁移能力。考虑区域$i$和区域$j$，其中区域$i$数据中心集合为${U_i}$，区域$j$数据中心集合为${V_j}$，$B_{\mathrm{IDC}}^{ij}$为两个区域之间允许任务迁移的路径集合。两个数据中心之间及区域间总迁移能力为：

$$
M_{u \to v}^{i \to j}\left( t \right) = {y_{u \to v,t}} \cdot {\alpha _u},u \in {U_i},v \in {V_j}\qquad (6)
$$

$$
M_{{\mathrm{total}}}^{i \to j}\left( t \right) = \sum_{\left( {u,v} \right) \in B_{\mathrm{IDC}}^{ij}} {y_{u \to v,t}} \cdot {\alpha _u}\qquad (7)
$$

其中，$M_{u \to v}^{i \to j}\left( t \right)$为时刻$t$从区域$i$的数据中心$u$迁移至区域$j$的数据中心$v$的可迁移负荷容量，${\alpha _u}$为数据中心$u$的功率转换系数,
$M_{{\mathrm{total}}}^{i \to j}\left( t \right)$为时刻$t$从区域$i$迁移至区域$j$的总迁移负荷容量。

## 跨区域机组---数据中心联合备用容量建模

本文提出的虚拟备用服务通过将区域 $i$ 中可中断智算任务迁移至区域 $j$，降低区域 $i$ 的用电负荷，并由区域 $j$ 的发电备用机组支持迁入后的新增负荷。令 $T_t^{\mathrm{res}}$ 为备用响应窗口，只有数据可在该窗口内到达且能在共同截止时间前完成的迁移路径，才计入可兑现备用：

$$
\mathcal E_t^{\mathrm{res}}=\{(u,v)\in\mathcal E:\tau_{uv,t}^{\mathrm{tx}}+\tau_{uv}^{\mathrm{prop}}\le T_t^{\mathrm{res}},\ t+n_{uv,t}\le t_D\}.\qquad (7a)
$$

因此，源端释放负荷只在迁移完成后纳入备用容量。源端系数与目的端系数不同会导致释放功率与新增功率不同；发电备用必须覆盖目的端新增功率，而不能直接按源端削减量代替。

为按目的端实际到达周期归集迁移任务，定义到达集合
$\mathcal A_{v,t'}=\{(u,t):(u,v)\in\mathcal E_t^{\mathrm{res}},\ t+n_{uv,t}=t'\}$。

$$
R_{\mathrm{release}}^{i,u}(t)=\alpha_{u,t}\sum_{v:(u,v)\in\mathcal E_t^{\mathrm{res}}}y_{u\to v,t}\qquad (8)
$$

$$
R_{\mathrm{release}}^i(t)=\sum_{(u,v)\in\mathcal E_t^{\mathrm{res}}}\alpha_{u,t}y_{u\to v,t}\qquad (9)
$$

$$
R_{\mathrm{consume}}^{j,v}(t')
= \alpha_{v,t'}\sum_{(u,t)\in\mathcal A_{v,t'}}y_{u\to v,t}
\qquad (10)
$$

$$
R_{\mathrm{consume}}^j(t')=\sum_{v\in V_j}\alpha_{v,t'}
\sum_{(u,t)\in\mathcal A_{v,t'}}y_{u\to v,t}
\qquad (11)
$$

$$
R_{\mathrm{consume}}^j(t')\le\sum_{g\in G_j}R_{g,t'}^{\mathrm{gen}}\qquad (12)
$$

$$
s y_{u\to v,t}\Delta t\le B_{uv,t}\Delta t,\quad (u,v)\in\mathcal E_t^{\mathrm{res}}\qquad (13)
$$

其中，$R_{\mathrm{release}}$ 为源端可释放功率，$R_{\mathrm{consume}}$ 为目的端新增功率；$R_{g,t}^{\mathrm{gen}}$ 为机组 $g$ 的可用备用容量。备用响应窗口和截止时间共同筛除无法及时兑现的迁移。

综合考虑上述约束，构建跨区域虚拟备用服务的最大备用容量优化模型：

$$
\max_{y_{u\to v,t}}R_{\mathrm{virtual}}^{i\leftarrow j}(t)=\sum_{(u,v)\in\mathcal E_t^{\mathrm{res}}}\alpha_{u,t}y_{u\to v,t}\qquad (14)
$$

约束条件：

$$
s y_{u\to v,t}\Delta t\le B_{uv,t}\Delta t,\quad 0\le B_{uv,t}\le\overline B_{uv}\qquad (15)
$$

$$
\sum_{u:(u,v)\in\mathcal E_t^{\mathrm{res}}}y_{u\to v,t}
\le \overline{p}_v-p_{v,t}^{\mathrm{base}},\quad \forall v\in V_j
\qquad (16)
$$

$$
\sum_{v\in V_j}\alpha_{v,t'}\sum_{(u,t)\in\mathcal A_{v,t'}}y_{u\to v,t}\le\sum_{g\in G_j}R_{g,t'}^{\mathrm{gen}},\quad \forall t'\qquad (17)
$$

$$
\sum_{v:(u,v)\in\mathcal E_t^{\mathrm{res}}}y_{u\to v,t}\Delta t
\le\sum_{d=0}^{D}q_{u,t}^{(d)},\quad \forall u\in U_i
\qquad (18)
$$

$$
y_{u\to v,t}\ge0,\quad (u,v)\in\mathcal E_t^{\mathrm{res}},\qquad
y_{u\to v,t}=0,\quad (u,v)\notin\mathcal E_t^{\mathrm{res}}\qquad (19)
$$

其中，$R_{\mathrm{virtual}}^{i\leftarrow j}(t)$ 为区域 $i$ 从区域 $j$ 获得的虚拟备用容量；$p_{v,t}^{\mathrm{base}}$ 为目的数据中心迁移前的基线处理速率。

式（3a）—（5a）及共同截止时间约束同时作用于上述优化。因而，在其他输入固定时，增加队列、迁移完成时间和截止时间约束只会缩小或保持可行域，计算得到的虚拟备用容量不会增加；若备用响应窗口相对迁移时间足够宽，最优容量可能不变；窗口过短时，部分链路无法提供即时备用。

# 基于数据中心空间可转移负荷的虚拟备用服务设计

## 产品设计

本文提出一种跨区域虚拟备用联合体（Cross---Regional Virtual Reserve
Consortium, CRVRC）商业模式，通过联合报量报价机制参与备用市场。

### 跨区域虚拟备用联合体组织架构

CRVRC由数据中心运营商（DCO）和区域$j$备用机组运营商（GO---j）组成，数据中心运营商在区域$i$和区域$j$均拥有数据中心设施。联合体内部通过合约明确各方权责：

1）DCO：

在区域$i$数据中心集合${U_i}$，在区域$j$数据中心集合${V_j}$，提供可迁移任务速率$\sum_{u \in {U_i}} \sum_{v \in {V_j}} {y_{u \to v,t}}$；在区域$j$数据中心接收来自区域$i$的迁移任务；提供带宽资源${\overline{B}_{uv}}$；负责数据迁移技术实施和服务质量保障；分享备用服务收益，承担迁移成本和运营成本。

2）GO---j：

提供发电备用容量$\sum_{g \in {G_j}} R_{g,t}^{{\mathrm{gen}}}$，支撑区域$j$增加电力负荷；保障电网安全运行；享备用服务收益，获得备用容量费。

### 联合报量报价机制

CRVRC以统一主体身份参与区域$i$备用市场，报量报价遵循以下原则：

一、联合报量约束：

联合体申报备用容量$R_{{\mathrm{bid}}}^{i \leftarrow j}\left( t \right)$需满足公式（14）的求解结果：

$$
R_{{\mathrm{bid}}}^{i \leftarrow j}\left( t \right) \le R_{{\mathrm{virtual}}}^{i \leftarrow j{\mathrm{*}}}\left( t \right)\qquad (20)
$$

其中，$R_{{\mathrm{virtual}}}^{i \leftarrow j{\mathrm{*}}}\left( t \right)$为公式（14）满足公式（15）---（20）的最优解。

二、阶梯分级报量报价约束：

联合体在参与备用市场时，向调度机构申报$t$时段备用容量---价格曲线（Capacity---Price
Curve），用于市场出清：

$$
{\mathrm{Curv}}{{\mathrm{e}}_m}\left( t \right) = \{ \left( {R_m^k\left( t \right),\lambda _m^k\left( t \right)} \right)\mid k = 1,2, \ldots ,{K_m}\}\qquad (21)
$$

其中，$R_m^k\left( t \right)$为联合体$m$第$k$档累计备用容量，$\lambda _m^k\left( t \right)$为对应的报价。

# 基于数据中心空间可转移负荷的虚拟备用服务定价方法

## 虚拟备用服务综合成本分析

跨区域虚拟备用服务总成本由数据中心迁移成本、机会成本、风险成本和备用机组成本组成：

$$
{C_{{\mathrm{total}}}}\left( t \right) = {C_{{\mathrm{mig}}}}\left( t \right) + {C_{{\mathrm{opp}}}}\left( t \right) + {C_{{\mathrm{risk}}}}\left( t \right) + {C_{{\mathrm{gen}}}}\left( t \right)\qquad (22)
$$

其中，$C_{\mathrm{mig}}(t)$ 为迁移成本，$C_{\mathrm{opp}}(t)$ 为机会成本，$C_{\mathrm{risk}}(t)$ 为服务质量风险成本，$C_{\mathrm{gen}}(t)$ 为向发电运营商购买备用的成本。风险项按下述 CVaR 模型计算，不再仅采用固定经验系数。

名义调度强制满足式（3d）；不确定样本中则保留截止时的未完成量，并作为非负违约变量进行风险计量。令 $\ell=1,\ldots,L$ 表示任务到达和处理需求的不确定样本，决策 $x$ 包含处理速率和迁移速率。共同截止时刻 $t_D$ 未完成的任务数为：

$$
H_\ell(x)=\sum_{u\in U}\sum_{d=0}^{D}r_{u,t_D,\ell}^{(d)}\ge0,
\quad [\mathrm{任务}]\qquad (22a)
$$

置信水平 $\theta\in(0,1)$ 下，样本条件风险价值（CVaR）按 Han 等 [14] 的线性化形式计算：

$$
\operatorname{CVaR}_{\theta}(H)=\min_{\eta,z_\ell}
\left\{\eta+\frac{1}{(1-\theta)L}\sum_{\ell=1}^{L}z_\ell\right\}
\qquad (22b)
$$

$$
z_\ell\ge H_\ell(x)-\eta,\quad z_\ell\ge0,
\quad \ell=1,\ldots,L\qquad (22c)
$$

其中，$\eta$ 为 VaR 阈值，单位为任务；$z_\ell$ 为样本 $\ell$ 的非负尾部超额损失。可加入风险容忍约束 $\operatorname{CVaR}_{\theta}(H)\le\psi_t$，其中 $\psi_t$ 是允许的尾部平均未完成任务数。将任务数损失映射为货币成本：

$$
C_{\mathrm{risk}}(t)=\kappa_t\operatorname{CVaR}_{\theta}(H_t),
\quad \kappa_t\ [\mathrm{CNY/task}]\qquad (22d)
$$

因此风险成本单位为元。$\kappa_t$ 表示每个逾期任务对应的合同补偿、服务等级罚款和业务损失；$\theta$ 越高、$\psi_t$ 越小或 $\kappa_t$ 越大，报价越保守或越高。

## 数据中心---备用机组联合定价模型

考虑到虚拟备用服务的可靠性随容量增加而下降，各运营商采用阶梯定价策略。

DCO 第 $k$ 档的边际报价由迁移成本、机会成本和增量 CVaR 风险成本构成：

$$
\lambda_{\mathrm{DCO}}^k(t)=
\frac{\Delta C_{\mathrm{mig}}^k(t)+\Delta C_{\mathrm{opp}}^k(t)
+\Delta C_{\mathrm{risk}}^k(t)}{\Delta R_{\mathrm{DCO}}^k(t)},\qquad
\Delta C_{\mathrm{risk}}^k=\kappa_t\Delta\operatorname{CVaR}_{\theta}^k\qquad (22e)
$$

一、DCO的阶梯定价：

需要注意同一个数据中心$u$可能出现在多条传输途径中，因此，阶梯构建需要考虑数据中心累计占用情况。

![图 1：DCO 阶梯报价流程图](Figures/figure-1.png)

如图1所示，其中，$N_{\mathrm{path}}$为可传输路径数，$q_{u,t}=\sum_{d=0}^{D}q_{u,t}^{(d)}$为数据中心$u$在时段$t$的待处理任务总量；$\overline{y}_{{u_k}}^{{\mathrm{out}},k}\left( t \right) = {q_{{u_k},t}}/{\Delta t} - \sum_{n = 1}^{k - 1} y_{{u_n} \to {v_n},t}^n \cdot \mathbb{I}\left( {{u_n} = {u_k}} \right)$为数据中心${u_k}$在第$k$档剩余迁出能力；

$\overline{y}_{{v_k}}^{{\mathrm{in}},k}\left( t \right) = {\overline{p}_{{v_k}}} - p_{{v_k},t}^{\mathrm{base}} - \sum_{n = 1}^{k - 1} y_{{u_n} \to {v_n},t}^n \cdot \mathbb{I}\left( {{v_n} = {v_k}} \right)$为数据中心${v_k}$在第$k$档剩余接收能力；

${\overline{y}_{{u_k} \to {v_k}}}$为传输途径$\left( {{u_k},{v_k}} \right)$带宽容量上限；$\mathbb{I}\left(  \cdot  \right)$为指示函数，满足条件时（第n档的迁入/迁出和第k档数据中心一致时候）为1，否则为0；

二、GO---j的阶梯定价：

每台机组$g \in {G_j}$根据运行成本和容量约束，将自身备用容量划分为多个档位，形成机组级的阶梯报价曲线：

$$
{\mathrm{Curv}}{{\mathrm{e}}_g}\left( t \right) = \left\{ {\left( {\Delta R_g^n\left( t \right),\lambda _g^n\left( t \right)} \right)|n = 1,2, \ldots ,{N_g}} \right\}\qquad (23)
$$

其中，$\Delta R_g^n\left( t \right)$为机组$g$第$n$档增量备用容量，$\lambda _g^n\left( t \right)$为第$n$档单位备用成本，$\lambda _g^1\left( t \right) \le \lambda _g^2\left( t \right) \le  \cdots  \le \lambda _g^{{N_g}}\left( t \right)$，阶梯价格满足递增性。

![图 2：GO—j 阶梯报价流程图](Figures/figure-2.png)

如图
2所示，其中，${K_{{\mathrm{GO - j}}}} = \sum_{g \in {G_j}} {N_g}$为总档位数，${\tau _k} = \left( {{g_k},{n_k},\Delta {R_k},{\lambda _k}} \right)$表示第$k$档对应的机组、机组内档位编号、增量容量和单位成本。

三、跨区域虚拟备用联合体的阶梯定价：

由于DCO和GO---j的量价曲线容量分档并非一一对应，需要通过曲线合并算法构建联合体统一量价曲线。

![图 3：联合体阶梯报价流程图](Figures/figure-3.png)

如图3所示，其中，${K_m} \le {K_{{\mathrm{DCO}}}} + {K_{{\mathrm{GO - j}}}} + 1$为去重后的总断点数。对任一容量断点${b_k}$，${\lambda _{{\mathrm{DCO}}}}\left( {{b_k},t} \right)$与${\lambda _{{\mathrm{GO - j}}}}\left( {{b_k},t} \right)$分别取覆盖该断点的DCO和GO---j边际档位报价，即分别取满足$R_{{\mathrm{DCO}}}^{k_{\mathrm D}-1}\left( t \right) < {b_k} \le R_{{\mathrm{DCO}}}^{k_{\mathrm D}}\left( t \right)$和$R_{{\mathrm{GO - j}}}^{k_{\mathrm G}-1}\left( t \right) < {b_k} \le R_{{\mathrm{GO - j}}}^{k_{\mathrm G}}\left( t \right)$的$\lambda _{{\mathrm{DCO}}}^{k_{\mathrm D}}\left( t \right)$与$\lambda _{{\mathrm{GO - j}}}^{k_{\mathrm G}}\left( t \right)$；$\lambda _{{\mathrm{profit}}}^k\left( t \right)$为第$k$档联合体利润空间；$R_m^k\left( t \right) = {b_k}$为第$k$档累计备用容量，${K_m}{\mathrm{'}}$为满足容量约束的有效档位数。$\lambda _m^1\left( t \right) \le \lambda _m^2\left( t \right) \le  \cdots  \le \lambda _m^{{K_m}{\mathrm{'}}}\left( t \right)$，阶梯报价满足单调递增性。

联合体在第$k$档中标容量$r_m^k\left( t \right)$，该档收益为：

$$
R_{{\mathrm{revenue}}}^{m,k}\left( t \right) = {\lambda _{{\mathrm{clear}}}}\left( t \right) \cdot r_m^k\left( t \right)\qquad (24)
$$

其中，${\lambda _{{\mathrm{clear}}}}\left( t \right)$为市场统一出清价格。

假设市场为完全竞争市场，各方报价基于成本，DCO和GO---j第$k$档收益按成本贡献比例分配：

$$
\begin{aligned}
R_{\mathrm{revenue}}^{\mathrm{DCO},m,k}(t)
  &= \phi_1^{m,k}R_{\mathrm{revenue}}^{m,k}(t),\\
R_{\mathrm{revenue}}^{\mathrm{GO}-j,m,k}(t)
  &= \phi_2^{m,k}R_{\mathrm{revenue}}^{m,k}(t).
\end{aligned}
\qquad (25)
$$

其中，$\phi _1^{m,k} + \phi _2^{m,k} = 1$。

第$k$档的分配系数为：

$$
\begin{aligned}
\phi_1^{m,k}
  &= \frac{\lambda_{\mathrm{DCO}}(b_k,t)}
          {\lambda_{\mathrm{DCO}}(b_k,t)+\lambda_{\mathrm{GO}-j}(b_k,t)},\\
\phi_2^{m,k}
  &= \frac{\lambda_{\mathrm{GO}-j}(b_k,t)}
          {\lambda_{\mathrm{DCO}}(b_k,t)+\lambda_{\mathrm{GO}-j}(b_k,t)}.
\end{aligned}
\qquad (26)
$$

联合体各方总收益为：

$$
\begin{aligned}
R_{\mathrm{revenue}}^{\mathrm{DCO},m}(t)
  &= \sum_{k=1}^{K'_m}R_{\mathrm{revenue}}^{\mathrm{DCO},m,k}(t),\\
R_{\mathrm{revenue}}^{\mathrm{GO}-j,m}(t)
  &= \sum_{k=1}^{K'_m}R_{\mathrm{revenue}}^{\mathrm{GO}-j,m,k}(t).
\end{aligned}
\qquad (27)
$$

# 仿真分析

## 仿真模型设计

为验证跨区域虚拟备用服务的经济性，构建两区域虚拟备用仿真模型 [26,27]。

假设$M$个跨区域虚拟备用联合体$\mathcal{M} = \left\{ {1,2, \ldots ,M} \right\}$和$N_{\mathrm{trad}}$个区域$i$传统备用机组$G_{{\mathrm{trad}}}^i = \left\{ {1,2, \ldots ,N_{\mathrm{trad}}} \right\}$参与市场竞价，仅考虑区域$j$向区域$i$提供虚拟备用服务。各主体提交阶梯报价曲线后，以最小化区域$i$的总成本为目标进行优化 [25]。

仿真模型目标函数为：

$$
{\mathrm{min}}\sum_{m \in \mathcal{M}} \sum_{k = 1}^{{K_m}} \lambda _m^k\left( t \right) \cdot r_m^k\left( t \right) + \sum_{g \in G_{{\mathrm{trad}}}^i} \sum_{n = 1}^{{N_g}} \lambda _g^n\left( t \right) \cdot r_g^n\left( t \right)\qquad (28)
$$

其中，$\mathcal{M}$为所有跨区域虚拟备用联合体集合；$r_m^k\left( t \right)$、$\lambda _m^k\left( t \right)$分别为联合体$m$第$k$档中标备用容量、报价；$G_{{\mathrm{trad}}}^i$为区域$i$的传统备用机组集合；$\lambda _g^n\left( t \right)$、$r_g^n\left( t \right)$分别为传统备用机组$g$单位备用成本、备用容量。

约束条件为：

$$
\sum_{m \in \mathcal{M}} \sum_{k = 1}^{{K_m}} r_m^k\left( t \right) + \sum_{g \in G_{{\mathrm{trad}}}^i} \sum_{n = 1}^{{N_g}} r_g^n\left( t \right) \ge D_i^{{\mathrm{res}}}\left( t \right)\qquad (29)
$$

$$
r_m^k\left( t \right) \ge 0\qquad r_g^n\left( t \right) \ge 0\qquad (30)
$$

$$
r_m^k\left( t \right) \le R_m^k\left( t \right) - R_m^{k - 1}\left( t \right),\forall m,k,(R_m^0 = 0)\qquad (31)
$$

$$
\sum\limits_k {r_m^k\left( t \right) \le R_m^{{\mathrm{max}}}\left( t \right)} ,\forall m \in \mathcal{M}\qquad (32)
$$

$$
r_g^n\left( t \right) \le \Delta R_g^n\left( t \right),\forall g \in G_{{\mathrm{trad}}}^i,\forall n = 1,..,N_g^{}\qquad (33)
$$

其中，$D_i^{{\mathrm{res}}}\left( t \right)$为区域$i$在时刻$t$备用需求，$R_m^k\left( t \right)$为联合体$m$第$k$档的累计备用容量，$R_m^{{\mathrm{max}}}\left( t \right) = {\mathrm{min}}\left\{ {R_{{\mathrm{DCO}}}^{{K_{{\mathrm{DCO}}}}}\left( t \right),R_{{\mathrm{GO - j}}}^{{K_{{\mathrm{GO - j}}}}}\left( t \right)} \right\}$为联合体最大可用备用容量，$\Delta R_g^n\left( t \right)$为传统备用机组$g$第$n$档在时刻$t$最大可用备用容量。

出清价格为：

$$
{\lambda _{{\mathrm{clear}}}}\left( t \right) = \max \{ \mathop {{\mathrm{max}}}\limits_{m,k:r_m^k > 0} \lambda _m^k\left( t \right),\mathop {{\mathrm{max}}}\limits_{g,n{\mathrm{: }}r_g^n > 0} \lambda _g^n\left( t \right)\}\qquad (34)
$$

中标联合体$m$在第$k$档获得的收益为：

$$
R_{{\mathrm{revenue}}}^{m,k}\left( t \right) = {\lambda _{{\mathrm{clear}}}}\left( t \right) \cdot r_m^k\left( t \right)\qquad (35)
$$

## 仿真场景设置

以下场景、图表和数值结论均保留为原确定性模型的基线结果。它们尚未用于验证新增的队列、迁移完成时间、截止时间和 CVaR 约束。新增约束可能降低可行备用容量并提高报价，但具体变化幅度须在补充任务数据量、距离、带宽、截止时间、不确定性样本、$\theta$ 和 $\kappa_t$ 后重新计算。

为便于比较不同市场参与结构对出清结果的影响，三个仿真场景的配置差异汇总于表1。其中，场景1仅考虑传统备用资源；场景2引入一个跨区域虚拟备用联合体CRVRC-1；场景3在保持CRVRC-1配置不变的基础上，进一步引入CRVRC-2和CRVRC-3，并扩展传统备用供应商S1的报价容量。三个场景的备用需求均设为100 MW，涉及虚拟备用联合体的场景中，利润系数$\lambda_{\mathrm{profit}}^k(t)$均取0.5。各场景的逐项参数见表2—表14。

**表 1. 三个仿真场景的配置对比**

| 对比项目 | 场景1：传统备用基准场景 | 场景2：单联合体场景 | 场景3：多联合体场景 |
|---|---|---|---|
| 场景目的 | 建立仅由传统备用资源参与的基准场景 | 评估引入单个虚拟备用联合体后的市场影响 | 评估多个虚拟备用联合体竞争产生的市场影响 |
| 市场参与者 | 传统供应商S1、S2 | CRVRC-1、传统供应商S1 | CRVRC-1、CRVRC-2、CRVRC-3、传统供应商S1 |
| CRVRC数量 | 0 | 1 | 3 |
| 数据中心运营商配置 | 无 | DCO-1：4个数据中心节点、4条任务迁移路径 | DCO-1、DCO-2、DCO-3：共12个数据中心节点、12条任务迁移路径 |
| 发电运营商配置 | 无 | GO-$j$-1：2台机组、5档报价，机组备用容量合计75 MW | GO-$j$-1、GO-$j$-2、GO-$j$-3：共7台机组、17档报价，机组备用容量合计289 MW |
| 传统备用配置 | S1：2台机组、5档报价、75 MW；S2：2台机组、5档报价、90 MW | S1：2台机组、5档报价、75 MW | S1：3台机组、8档报价、125 MW |
| 传统备用报价范围 | S1：48–60元/MWh；S2：62–80元/MWh | S1：48–60元/MWh | S1：48–75元/MWh |
| 备用需求 | 100 MW | 100 MW | 100 MW |
| 联合体利润系数$\lambda_{\mathrm{profit}}^k(t)$ | 不适用 | 0.5 | 0.5 |
| 相对前一场景的主要变化 | 基准场景 | 移除S2，引入CRVRC-1；S1配置与场景1相同 | 保持CRVRC-1不变，新增CRVRC-2和CRVRC-3；S1由2台机组扩展至3台机组 |

## 仿真分析

### 场景1：基准场景市场出清结果

**表 2. 场景1中供应商S1的参数**

| 机组 | 档位 | $\boldsymbol{\Delta R_g^n}$（MW） | $\boldsymbol{\lambda_g^n}$（$\mathrm{CNY/MWh}$） |
|---|---|---|---|
| G1--1 | 1 | 15 | 48 |
| G1--1 | 2 | 15 | 52 |
| G1--1 | 3 | 10 | 58 |
| G1--2 | 1 | 20 | 54 |
| G1--2 | 2 | 15 | 60 |

**表 3. 场景1中供应商S2的参数**

| 机组 | 档位 | $\boldsymbol{\Delta R_g^n}$（MW） | $\boldsymbol{\lambda_g^n}$（$\mathrm{CNY/MWh}$） |
|---|---|---|---|
| G2--1 | 1 | 20 | 62 |
| G2--1 | 2 | 20 | 68 |
| G2--1 | 3 | 15 | 75 |
| G2--2 | 1 | 15 | 72 |
| G2--2 | 2 | 20 | 80 |

![图 4：传统备用供应曲线](Figures/figure-4.png)

![图 5：场景1市场出清结果：（a）各供应商的中标备用容量；（b）各供应商的成本与收益](Figures/figure-5.png)

![图 6：场景1成本与收益分析：（a）供应商成本构成；（b）系统总成本与总收益](Figures/figure-6.png)

如图4所示，场景1的备用需求为100 MW，市场出清价格为68元/MWh。如图5（a）所示，供应商S1的机组G1---1和G1---2分别中标40 MW和35 MW，S1合计中标75 MW，占总备用需求的75%；供应商S2的机组G2---1中标25 MW，占总备用需求的25%。如图5（b）所示，S1和S2的成本分别为4060元和1580元，收益分别为5100元和1700元。如图6（a）所示，S1和S2的成本分别占供应商总成本的72.0%和28.0%。如图6（b）所示，系统总成本为5640元，按统一出清价格计算的供应商总收益为6800元。本文此处及后续所述成本均指成本报价。该场景作为基准场景，用于比较引入虚拟备用服务后的市场出清结果和经济效益。

### 场景2：单个联合体虚拟备用服务市场出清结果

**表 4. 场景2中数据中心运营商DCO-1的参数**

| 数据中心 | 区域 | $\boldsymbol{\bar{p}_u}$（$\mathrm{task/h}$） | $\boldsymbol{\alpha_u}$（$\mathrm{MWh/task}$） | $\boldsymbol{p_{u,t}^{\mathrm{base}}}$（$\mathrm{task/h}$） |
|---|---|---|---|---|
| $u_1$ | $i$ | 200000 | 0.00050 | 50000 |
| $u_2$ | $i$ | 150000 | 0.00048 | 40000 |
| $v_1$ | $j$ | 180000 | 0.00040 | 60000 |
| $v_2$ | $j$ | 200000 | 0.00045 | 50000 |

**表 5. 场景2中DCO-1的传输路径参数**

| 路径 | $\boldsymbol{\bar{y}_{u\to v}}$（$\mathrm{task/h}$） | $\boldsymbol{C_{\mathrm{mig}}^{u,v}}$（$\mathrm{CNY/task}$） | $\boldsymbol{C_{\mathrm{opp}}^{u,v}}$（$\mathrm{CNY/task}$） | $\boldsymbol{C_{\mathrm{risk},legacy}^{u,v}}$（$\mathrm{CNY/task}$） |
|---|---|---|---|---|
| $(u_1,v_1)$ | 80000 | 0.0015 | 0.0050 | 0.00005 |
| $(u_1,v_2)$ | 60000 | 0.0018 | 0.0050 | 0.00005 |
| $(u_2,v_1)$ | 70000 | 0.0016 | 0.0048 | 0.00005 |
| $(u_2,v_2)$ | 50000 | 0.0020 | 0.0048 | 0.00005 |

**表 6. 场景2中备用机组运营商GO-$j$-1的参数**

| 机组 | 档位 | $\boldsymbol{\Delta R_g^n}$（MW） | $\boldsymbol{\lambda_g^n}$（$\mathrm{CNY/MWh}$） |
|---|---|---|---|
| $g_1$ | 1 | 15 | 24 |
| $g_1$ | 2 | 15 | 28 |
| $g_1$ | 3 | 10 | 32 |
| $g_2$ | 1 | 20 | 26 |
| $g_2$ | 2 | 15 | 30 |

**表 7. 场景2中传统备用供应商S1的参数**

| 机组 | 档位 | $\boldsymbol{\Delta R_g^n}$（MW） | $\boldsymbol{\lambda_g^n}$（$\mathrm{CNY/MWh}$） |
|---|---|---|---|
| G1--1 | 1 | 15 | 48 |
| G1--1 | 2 | 15 | 52 |
| G1--1 | 3 | 10 | 58 |
| G1--2 | 1 | 20 | 54 |
| G1--2 | 2 | 15 | 60 |

![图 7：场景2市场总供应曲线](Figures/figure-7.png)

![图 8：场景2市场出清结果：（a）各市场主体的中标备用容量；（b）各市场主体的成本与收益](Figures/figure-8.png)

如图7所示，当备用需求为100 MW时，场景2的市场出清价格为58.00元/MWh。由于CRVRC-1的报价低于传统备用供应商S1，CRVRC-1优先出清，S1补足剩余备用需求。如图8（a）所示，CRVRC-1的44.20 MW可用备用容量全部中标，S1中标55.80 MW，二者共同满足100 MW的备用需求。如图8（b）所示，CRVRC-1与S1的成本分别为1745.20元和2916.40元，收益分别为2563.60元和3236.40元，系统总成本为4661.60元。与场景1相比，引入CRVRC-1后，市场出清价格由68.00元/MWh下降至58.00元/MWh，系统总成本由5640.00元下降至4661.60元，表明虚拟备用服务能够以较低报价参与市场，并降低备用服务采购成本。

### 场景3：多联合体虚拟备用服务市场出清结果

场景3中的CRVRC-1沿用场景2中CRVRC-1的全部配置，即DCO-1、传输路径和GO-$j$-1的参数分别与表4—表6相同。场景3新增的CRVRC-2、CRVRC-3及扩展后的传统备用供应商S1参数如下。

**表 8. 场景3中数据中心运营商DCO-2的参数**

| 数据中心 | 区域 | $\boldsymbol{\bar{p}_u}$（$\mathrm{task/h}$） | $\boldsymbol{\alpha_u}$（$\mathrm{MWh/task}$） | $\boldsymbol{p_{u,t}^{\mathrm{base}}}$（$\mathrm{task/h}$） |
|---|---|---|---|---|
| $u_3$ | $i$ | 180000 | 0.00047 | 45000 |
| $u_4$ | $i$ | 160000 | 0.00050 | 50000 |
| $v_3$ | $j$ | 200000 | 0.00042 | 55000 |
| $v_4$ | $j$ | 190000 | 0.00048 | 60000 |

**表 9. 场景3中DCO-2的传输路径参数**

| 路径 | $\boldsymbol{\bar{y}_{u\to v}}$（$\mathrm{task/h}$） | $\boldsymbol{C_{\mathrm{mig}}^{u,v}}$（$\mathrm{CNY/task}$） | $\boldsymbol{C_{\mathrm{opp}}^{u,v}}$（$\mathrm{CNY/task}$） | $\boldsymbol{C_{\mathrm{risk},legacy}^{u,v}}$（$\mathrm{CNY/task}$） |
|---|---|---|---|---|
| $(u_3,v_3)$ | 75000 | 0.0016 | 0.0047 | 0.00005 |
| $(u_3,v_4)$ | 65000 | 0.0019 | 0.0047 | 0.00005 |
| $(u_4,v_3)$ | 70000 | 0.0017 | 0.0050 | 0.00005 |
| $(u_4,v_4)$ | 60000 | 0.0021 | 0.0050 | 0.00005 |

**表 10. 场景3中备用机组运营商GO-$j$-2的参数**

| 机组 | 档位 | $\boldsymbol{\Delta R_g^n}$（MW） | $\boldsymbol{\lambda_g^n}$（$\mathrm{CNY/MWh}$） |
|---|---|---|---|
| $g_3$ | 1 | 18 | 27 |
| $g_3$ | 2 | 18 | 31 |
| $g_3$ | 3 | 14 | 36 |
| $g_4$ | 1 | 22 | 29 |
| $g_4$ | 2 | 18 | 34 |

**表 11. 场景3中数据中心运营商DCO-3的参数**

| 数据中心 | 区域 | $\boldsymbol{\bar{p}_u}$（$\mathrm{task/h}$） | $\boldsymbol{\alpha_u}$（$\mathrm{MWh/task}$） | $\boldsymbol{p_{u,t}^{\mathrm{base}}}$（$\mathrm{task/h}$） |
|---|---|---|---|---|
| $u_5$ | $i$ | 190000 | 0.00046 | 48000 |
| $u_6$ | $i$ | 170000 | 0.00049 | 42000 |
| $v_5$ | $j$ | 185000 | 0.00046 | 58000 |
| $v_6$ | $j$ | 195000 | 0.00044 | 52000 |

**表 12. 场景3中DCO-3的传输路径参数**

| 路径 | $\boldsymbol{\bar{y}_{u\to v}}$（$\mathrm{task/h}$） | $\boldsymbol{C_{\mathrm{mig}}^{u,v}}$（$\mathrm{CNY/task}$） | $\boldsymbol{C_{\mathrm{opp}}^{u,v}}$（$\mathrm{CNY/task}$） | $\boldsymbol{C_{\mathrm{risk},legacy}^{u,v}}$（$\mathrm{CNY/task}$） |
|---|---|---|---|---|
| $(u_5,v_5)$ | 78000 | 0.0017 | 0.0046 | 0.00005 |
| $(u_5,v_6)$ | 68000 | 0.0020 | 0.0046 | 0.00005 |
| $(u_6,v_5)$ | 72000 | 0.0018 | 0.0049 | 0.00005 |
| $(u_6,v_6)$ | 62000 | 0.0022 | 0.0049 | 0.00005 |

**表 13. 场景3中备用机组运营商GO-$j$-3的参数**

| 机组 | 档位 | $\boldsymbol{\Delta R_g^n}$（MW） | $\boldsymbol{\lambda_g^n}$（$\mathrm{CNY/MWh}$） |
|---|---|---|---|
| $g_5$ | 1 | 20 | 28 |
| $g_5$ | 2 | 18 | 33 |
| $g_6$ | 1 | 16 | 30 |
| $g_6$ | 2 | 16 | 35 |
| $g_6$ | 3 | 12 | 40 |
| $g_7$ | 1 | 22 | 32 |
| $g_7$ | 2 | 20 | 38 |

**表 14. 场景3中传统备用供应商S1的参数**

| 机组 | 档位 | $\boldsymbol{\Delta R_g^n}$（MW） | $\boldsymbol{\lambda_g^n}$（$\mathrm{CNY/MWh}$） |
|---|---|---|---|
| G1--1 | 1 | 15 | 48 |
| G1--1 | 2 | 15 | 52 |
| G1--1 | 3 | 10 | 58 |
| G1--2 | 1 | 20 | 54 |
| G1--2 | 2 | 15 | 60 |
| G1--3 | 1 | 18 | 62 |
| G1--3 | 2 | 17 | 68 |
| G1--3 | 3 | 15 | 75 |

![图 9：场景3市场总供应曲线](Figures/figure-9.png)

![图 10：场景3市场出清结果：（a）各市场主体的中标备用容量；（b）各市场主体的成本与收益](Figures/figure-10.png)

如图9所示，当备用需求为100 MW时，场景3的市场出清价格为43.01元/MWh。多联合体参与竞争后，低报价的虚拟备用资源优先出清，传统备用供应商S1因报价较高而未中标。与场景2的58.00元/MWh相比，场景3的出清价格下降14.99元/MWh，降幅为25.8%。

如图10（a）所示，CRVRC-1的44.20 MW可用备用容量全部中标，CRVRC-2和CRVRC-3分别中标35.80 MW和20.00 MW，三者共同满足100 MW的备用需求，而S1的中标容量为0。如图10（b）所示，CRVRC-1、CRVRC-2和CRVRC-3的成本分别为1745.20元、1503.51元和845.51元，收益分别为1901.07元、1539.78元和860.21元，系统总成本为4094.23元，较场景2降低567.37元，降幅约为12.2%。三个联合体的利润分别为155.87元、36.27元和14.70元，呈依次下降趋势，且CRVRC-2和CRVRC-3的利润空间较小。这表明，多联合体竞争能够进一步降低市场出清价格和系统备用采购成本，但也会压缩虚拟备用服务提供者的利润空间。同时，S1因报价较高而未能中标，说明当虚拟备用供给充分且价格更具竞争力时，传统备用供应商将面临更强的市场竞争压力。

# 结论与展望

本文提出由主要执行可检查点训练、批量推理、基因检测、渲染等任务的智算中心提供跨区域虚拟备用服务。扩展模型将任务速率及 GB 级数据量与处理能力、物理带宽、调度周期、队列状态、迁移完成时间和共同截止时间相联系，并通过样本 CVaR 将截止时未完成任务映射为货币风险成本。

在其他条件固定时，队列、传输和截止约束只会缩小空间迁移可行域，因此不会提高可用备用容量。当链路和响应窗口充足时，容量可能不受影响；窗口过短时，部分链路无法及时提供备用。加入 CVaR 风险成本可能提高报价。现有仿真仍只说明原确定性基线模型的经济性，尚不能量化扩展模型对容量和价格的影响；这需要补齐通信、截止时间和不确定性参数后重新运行算例。后续工作还应纳入潮流与输电阻塞约束。

## 作者贡献

概念构思：J.Z.、W.D. 和 P.Y.；方法：J.L. 和 Z.Z.；软件：J.L.、Y.W. 和 Z.Z.；验证：J.L.、H.F.、Q.W.、Y.W. 和 Z.Z.；正式分析：J.L. 和 Z.Z.；调查：J.L. 和 Z.Z.；资源：H.F.、Q.W. 和 P.Y.；数据整理：J.L.、H.F.、Q.W. 和 Y.W.；初稿撰写：J.L. 和 Z.Z.；审阅与编辑：J.Z.、J.L.、H.F.、Q.W.、Y.W.、W.D.、Z.Z. 和 P.Y.；可视化：J.L.、Y.W. 和 Z.Z.；监督：J.Z.、W.D. 和 P.Y.；项目管理：J.Z. 和 P.Y.；经费获取：J.Z.。所有作者均已阅读并同意稿件内容。

## 基金项目

本研究获广东电网有限责任公司科技项目资助（编号：GDKJXM20250212（038100KC25020001））。

## 伦理审查声明

不适用。

## 知情同意声明

不适用。

## 数据可得性声明

本研究未生成或分析新数据，因此不适用数据共享声明。

## 致谢

不适用。

## 利益冲突

作者声明不存在利益冲突。资助方未参与研究设计、数据收集、分析或解释、论文撰写及发表决定。

## 符号、参数、集合与缩写

为便于查阅，本文使用的集合、索引、变量、参数和缩写汇总如下。变量和参数的单位采用标准单位符号；集合与索引以及缩写不设置单位列。

### 集合与索引

| 符号 | 含义 |
|---|---|
| $i,j$ | 电力系统区域索引；$i$为备用需求区域，$j$为任务迁入及发电备用支持区域 |
| $u,v$ | 数据中心索引；$u$表示任务迁出中心，$v$表示任务迁入中心 |
| $g$ | 备用机组索引 |
| $m$ | 跨区域虚拟备用联合体索引 |
| $k$ | 联合体、DCO或合并报价曲线的档位索引 |
| $k_{\mathrm D},k_{\mathrm G}$ | 容量断点处对应的DCO和GO边际档位索引 |
| $n$ | 备用机组内部报价档位索引 |
| $d$ | 任务等待年龄索引 |
| $t,t'$ | 调度时段索引；$t'$通常表示迁移任务到达时段 |
| $\ell$ | 不确定性样本索引 |
| $U$ | 全部数据中心集合 |
| $U_i$ | 区域$i$内承担任务迁出的数据中心集合 |
| $V_j$ | 区域$j$内承担任务迁入的数据中心集合 |
| $T$ | 调度时段集合 |
| $\mathcal E$ | 允许任务迁移的数据中心路径集合 |
| $B_{\mathrm{IDC}}^{ij}$ | 区域$i$与区域$j$之间允许任务迁移的路径集合 |
| $\mathcal E_t^{\mathrm{res}}$ | 时段$t$内满足响应窗口和截止时间要求的备用迁移路径集合 |
| $\mathcal A_{v,t'}$ | 在时段$t'$到达数据中心$v$的迁移任务批次集合 |
| $\mathcal P$ | 按单位成本升序排列的迁移路径序列 |
| $\mathcal B_m$ | 联合体$m$合并DCO与GO报价曲线形成的容量断点集合 |
| $\mathcal B_{\mathrm{sorted}}$ | 按容量升序排列的断点序列 |
| $\mathcal T_{\mathrm{GO}-j}$ | 区域$j$发电运营商全部机组报价档位的四元组集合 |
| $\mathcal T_{\mathrm{sorted}}$ | 按单位备用成本升序排列的GO-$j$报价档位序列 |
| $G_j$ | 区域$j$内支持迁入负荷的发电备用机组集合 |
| $G_{\mathrm{trad}}^i$ | 区域$i$内参与市场竞价的传统备用机组集合 |
| $\mathcal M$ | 参与市场竞价的跨区域虚拟备用联合体集合 |
| $M$ | 跨区域虚拟备用联合体数量 |
| $N_{\mathrm{path}}$ | 可传输路径数量 |
| $N_{\mathrm{trad}}$ | 参与竞价的传统备用机组数量 |
| $L$ | 不确定性样本数量 |
| $D$ | 最大任务等待年龄对应的离散时段数 |
| $K_m$ | 联合体$m$的阶梯报价档位数 |
| $K_m'$ | 联合体$m$满足容量约束的有效报价档位数 |
| $N_g$ | 备用机组$g$的报价档位数 |
| $K_{\mathrm{DCO}}$ | DCO阶梯报价的档位数 |
| $K_{\mathrm{GO}-j}$ | 区域$j$发电运营商阶梯报价的总档位数 |

### 变量与函数

| 符号 | 含义 | 单位 |
|---|---|---|
| $p_{u,t}$ | 数据中心$u$在时段$t$的任务处理速率 | $\mathrm{task/h}$ |
| $p_{u,t}^{(d)}$ | 数据中心$u$在时段$t$处理的年龄为$d$的任务速率 | $\mathrm{task/h}$ |
| $y_{u\to v,t}$ | 时段$t$从数据中心$u$迁移至$v$的任务速率 | $\mathrm{task/h}$ |
| $y_{u\to v,t}^{(d)}$ | 时段$t$从$u$迁移至$v$的年龄为$d$的任务速率 | $\mathrm{task/h}$ |
| $q_{u,t}^{(d)}$ | 数据中心$u$在时段$t$年龄为$d$的待处理任务数量 | $\mathrm{task}$ |
| $q_{u,t}$ | 数据中心$u$在时段$t$的待处理任务总量 | $\mathrm{task}$ |
| $r_{u,t}^{(d)}$ | 数据中心$u$在时段$t$年龄为$d$的期末未完成任务数量 | $\mathrm{task}$ |
| $B_{uv,t}$ | 时段$t$分配给路径$(u,v)$的链路带宽 | $\mathrm{GB/h}$ |
| $S_{uv,t}$ | 一个调度周期内路径$(u,v)$上的迁移数据量 | $\mathrm{GB}$ |
| $\tau_{uv,t}^{\mathrm{tx}}$ | 路径$(u,v)$上的纯传输时长 | $\mathrm{h}$ |
| $n_{uv,t}^{\mathrm{tx}}$ | 纯传输过程占用的离散调度时段数 | — |
| $n_{uv,t}$ | 包含传输和传播时延的到达时段偏移 | — |
| $P_{\mathrm{IDC},i,t}$ | 区域$i$内数据中心在时段$t$的总功率 | $\mathrm{MW}$ |
| $M_{u\to v}^{i\to j}(t)$ | 时段$t$由数据中心$u$迁移至$v$形成的迁移负荷容量 | $\mathrm{MW}$ |
| $M_{\mathrm{total}}^{i\to j}(t)$ | 时段$t$从区域$i$迁移至区域$j$的总迁移负荷容量 | $\mathrm{MW}$ |
| $R_{\mathrm{release}}^{i,u}(t)$ | 数据中心$u$在区域$i$释放的功率 | $\mathrm{MW}$ |
| $R_{\mathrm{release}}^i(t)$ | 区域$i$因任务迁出释放的总功率 | $\mathrm{MW}$ |
| $R_{\mathrm{consume}}^{j,v}(t')$ | 数据中心$v$在时段$t'$因任务迁入增加的功率 | $\mathrm{MW}$ |
| $R_{\mathrm{consume}}^j(t')$ | 区域$j$在时段$t'$因任务迁入增加的总功率 | $\mathrm{MW}$ |
| $R_{\mathrm{virtual}}^{i\leftarrow j}(t)$ | 区域$j$向区域$i$提供的虚拟备用容量 | $\mathrm{MW}$ |
| $R_{\mathrm{virtual}}^{i\leftarrow j*}(t)$ | 最大备用容量优化模型得到的最优虚拟备用容量 | $\mathrm{MW}$ |
| $R_{\mathrm{bid}}^{i\leftarrow j}(t)$ | 联合体向区域$i$市场申报的备用容量 | $\mathrm{MW}$ |
| $R_{g,t}^{\mathrm{gen}}$ | 备用机组$g$在时段$t$的可用发电备用容量 | $\mathrm{MW}$ |
| $R_m^k(t)$ | 联合体$m$第$k$档的累计申报备用容量 | $\mathrm{MW}$ |
| $R_m^{\max}(t)$ | 联合体$m$的最大可用备用容量 | $\mathrm{MW}$ |
| $\Delta R_g^n(t)$ | 备用机组$g$第$n$档的增量备用容量 | $\mathrm{MW}$ |
| $r_m^k(t)$ | 联合体$m$第$k$档的中标备用容量 | $\mathrm{MW}$ |
| $r_g^n(t)$ | 传统备用机组$g$第$n$档的中标备用容量 | $\mathrm{MW}$ |
| $\overline y_{u_k}^{\mathrm{out},k}(t)$ | 数据中心$u_k$在第$k$档的剩余迁出能力 | $\mathrm{task/h}$ |
| $\overline y_{v_k}^{\mathrm{in},k}(t)$ | 数据中心$v_k$在第$k$档的剩余接收能力 | $\mathrm{task/h}$ |
| $c_{uv}^{\mathrm{unit}}(t)$ | 路径$(u,v)$的单位备用成本 | $\mathrm{CNY/MWh}$ |
| $C_{\mathrm{mig}}^{u,v}(t)$ | 时段$t$路径$(u,v)$的单位任务迁移成本 | $\mathrm{CNY/task}$ |
| $C_{\mathrm{opp}}^{u,v}(t)$ | 时段$t$路径$(u,v)$的单位任务机会成本 | $\mathrm{CNY/task}$ |
| $C_{\mathrm{risk}}^{u,v}(t)$ | 时段$t$路径$(u,v)$的单位任务风险成本 | $\mathrm{CNY/task}$ |
| $y_{u_k\to v_k,t}^{k,*}$ | 第$k$档路径的最优迁移速率 | $\mathrm{task/h}$ |
| $\Delta R_{\mathrm{DCO}}^k(t)$ | DCO第$k$档的增量备用容量 | $\mathrm{MW}$ |
| $R_{\mathrm{DCO}}^k(t)$ | DCO截至第$k$档的累计备用容量 | $\mathrm{MW}$ |
| $\Delta C_{\mathrm{mig}}^k(t)$ | DCO第$k$档相对于前一档增加的迁移成本 | $\mathrm{CNY}$ |
| $\Delta C_{\mathrm{opp}}^k(t)$ | DCO第$k$档相对于前一档增加的机会成本 | $\mathrm{CNY}$ |
| $\Delta C_{\mathrm{risk}}^k(t)$ | DCO第$k$档相对于前一档增加的风险成本 | $\mathrm{CNY}$ |
| $\Delta\operatorname{CVaR}_{\theta}^k$ | DCO第$k$档相对于前一档增加的尾部未完成任务风险 | $\mathrm{task}$ |
| $\Delta R_{\mathrm{GO}-j}^k(t)$ | GO-$j$第$k$档的增量备用容量 | $\mathrm{MW}$ |
| $R_{\mathrm{GO}-j}^k(t)$ | GO-$j$截至第$k$档的累计备用容量 | $\mathrm{MW}$ |
| $\lambda_{\mathrm{GO}-j}^k(t)$ | GO-$j$第$k$档的单位备用报价 | $\mathrm{CNY/MWh}$ |
| $\Delta R_k$ | 排序后GO-$j$第$k$档的增量备用容量 | $\mathrm{MW}$ |
| $\lambda_k$ | 排序后GO-$j$第$k$档的单位备用成本 | $\mathrm{CNY/MWh}$ |
| $\lambda(\tau_k)$ | GO-$j$报价四元组$\tau_k$中的单位备用成本 | $\mathrm{CNY/MWh}$ |
| $H_\ell(x)$ | 样本$\ell$下共同截止时刻的未完成任务量 | $\mathrm{task}$ |
| $\eta$ | CVaR线性化中的VaR阈值 | $\mathrm{task}$ |
| $z_\ell$ | 样本$\ell$的非负尾部超额损失 | $\mathrm{task}$ |
| $\operatorname{CVaR}_\theta(H)$ | 置信水平$\theta$下未完成任务量的条件风险价值 | $\mathrm{task}$ |
| $C_{\mathrm{total}}(t)$ | 跨区域虚拟备用服务总成本 | $\mathrm{CNY}$ |
| $C_{\mathrm{mig}}(t)$ | 数据中心任务迁移成本 | $\mathrm{CNY}$ |
| $C_{\mathrm{opp}}(t)$ | 数据中心机会成本 | $\mathrm{CNY}$ |
| $C_{\mathrm{risk}}(t)$ | 截止时间违约风险对应的货币成本 | $\mathrm{CNY}$ |
| $C_{\mathrm{gen}}(t)$ | 向发电运营商购买备用的总成本 | $\mathrm{CNY}$ |
| $\lambda_{\mathrm{DCO}}^k(t)$ | DCO第$k$档的单位备用报价 | $\mathrm{CNY/MWh}$ |
| $\lambda_{\mathrm{DCO}}(b_k,t)$ | 容量断点$b_k$处DCO的边际档位报价 | $\mathrm{CNY/MWh}$ |
| $\lambda_{\mathrm{GO}-j}(b_k,t)$ | 容量断点$b_k$处GO-$j$的边际档位报价 | $\mathrm{CNY/MWh}$ |
| $\lambda_g^n(t)$ | 备用机组$g$第$n$档的单位备用报价 | $\mathrm{CNY/MWh}$ |
| $\lambda_m^k(t)$ | 联合体$m$第$k$档的统一报价 | $\mathrm{CNY/MWh}$ |
| $\lambda_{\mathrm{clear}}(t)$ | 备用市场统一出清价格 | $\mathrm{CNY/MWh}$ |
| $\operatorname{Curve}_m(t)$ | 联合体$m$的容量—价格阶梯报价曲线 | — |
| $\operatorname{Curve}_g(t)$ | 备用机组$g$的容量—价格阶梯报价曲线 | — |
| $R_{\mathrm{revenue}}^{m,k}(t)$ | 联合体$m$第$k$档的市场收益 | $\mathrm{CNY}$ |
| $R_{\mathrm{revenue}}^{\mathrm{DCO},m,k}(t)$ | DCO从联合体$m$第$k$档获得的收益 | $\mathrm{CNY}$ |
| $R_{\mathrm{revenue}}^{\mathrm{GO}-j,m,k}(t)$ | 区域$j$发电运营商从联合体$m$第$k$档获得的收益 | $\mathrm{CNY}$ |
| $R_{\mathrm{revenue}}^{\mathrm{DCO},m}(t)$ | DCO从联合体$m$获得的总收益 | $\mathrm{CNY}$ |
| $R_{\mathrm{revenue}}^{\mathrm{GO}-j,m}(t)$ | 区域$j$发电运营商从联合体$m$获得的总收益 | $\mathrm{CNY}$ |
| $\phi_1^{m,k},\phi_2^{m,k}$ | DCO和GO的收益分配比例 | — |
| $b_k$ | 合并DCO和GO报价曲线后的第$k$个容量断点 | $\mathrm{MW}$ |
| $\mathbb I(\cdot)$ | 指示函数 | — |
| $x$ | CVaR模型中的决策向量 | — |

### 参数

| 符号 | 含义 | 单位 |
|---|---|---|
| $\Delta t$ | 单个调度周期的持续时间 | $\mathrm{h}$ |
| $s$ | 单个任务的平均数据量 | $\mathrm{GB/task}$ |
| $a_{u,t}$ | 数据中心$u$在时段$t$的新到达任务数量 | $\mathrm{task}$ |
| $\overline B_{uv}$ | 路径$(u,v)$的物理带宽上限 | $\mathrm{GB/h}$ |
| $\overline p_u$ | 数据中心$u$的最大任务处理速率 | $\mathrm{task/h}$ |
| $p_{u,t}^{\mathrm{base}}$ | 数据中心$u$在时段$t$的基线任务处理速率 | $\mathrm{task/h}$ |
| $\alpha_{u,t}$（仿真中简写为$\alpha_u$） | 数据中心$u$在时段$t$的单位任务功耗系数 | $\mathrm{MWh/task}$ |
| $\beta_{i,t}$ | 区域$i$内数据中心在时段$t$的固定功率 | $\mathrm{MW}$ |
| $d_{uv}$ | 路径$(u,v)$的路由距离 | $\mathrm{km}$ |
| $c_f$ | 光纤中的有效传播速度 | $\mathrm{km/h}$ |
| $\tau_{uv}^{\mathrm{prop}}$ | 路径$(u,v)$的传播时延 | $\mathrm{h}$ |
| $t_0$ | 任务共同释放时段 | — |
| $t_D$ | 任务共同截止时段 | — |
| $T_t^{\mathrm{res}}$ | 时段$t$的备用响应窗口 | $\mathrm{h}$ |
| $\overline y_{u\to v}$ | 路径$(u,v)$的最大任务迁移速率 | $\mathrm{task/h}$ |
| $C_{\mathrm{mig}}^{u,v}$ | 路径$(u,v)$的单位任务迁移成本 | $\mathrm{CNY/task}$ |
| $C_{\mathrm{opp}}^{u,v}$ | 路径$(u,v)$的单位任务机会成本 | $\mathrm{CNY/task}$ |
| $C_{\mathrm{risk,legacy}}^{u,v}$ | 原确定性基线仿真的单位任务经验风险成本系数 | $\mathrm{CNY/task}$ |
| $\theta$ | CVaR模型的置信水平 | — |
| $\psi_t$ | 允许的尾部平均未完成任务量 | $\mathrm{task}$ |
| $\kappa_t$ | 每个逾期任务对应的合同补偿、罚款和业务损失 | $\mathrm{CNY/task}$ |
| $\lambda_{\mathrm{profit}}^k(t)$ | 联合体第$k$档报价中的利润项 | $\mathrm{CNY/MWh}$ |
| $D_i^{\mathrm{res}}(t)$ | 区域$i$在时段$t$的备用需求 | $\mathrm{MW}$ |
| $\tau_k$ | GO报价合并时第$k$档对应的机组、机组内档位、增量容量和报价四元组 | — |

### 缩写

| 缩写 | 英文全称 |
|---|---|
| CRVRC | Cross-Regional Virtual Reserve Consortium |
| CVaR | Conditional Value-at-Risk |
| DCO | Data Center Operator |
| GO | Generation Operator |
| IDC | Internet Data Center |
| VaR | Value-at-Risk |

# 参考文献

[1] Holttinen, H.; Milligan, M.; Ela, E.; Menemenlis, N.; Dobschinski, J.; Rawn, B.; Bessa, R.J.; Flynn, D.; Gómez-Lázaro, E.; Detlefsen, N. Methodologies to Determine Operating Reserves Due to Increased Wind Power. *IEEE Trans. Sustain. Energy* **2012**, *3*, 713–723. https://doi.org/10.1109/TSTE.2012.2208207.

[2] Lechl, M.; Fürmann, T.; de Meer, H.; Weidlich, A. A Review of Models for Energy System Flexibility Requirements and Potentials Using the New FLEXBLOX Taxonomy. *Renew. Sustain. Energy Rev.* **2023**, *184*, 113570. https://doi.org/10.1016/j.rser.2023.113570.

[3] Gulotta, F.; Daccò, E.; Bosisio, A.; Falabretti, D. Opening of Ancillary Service Markets to Distributed Energy Resources: A Review. *Energies* **2023**, *16*, 2814. https://doi.org/10.3390/en16062814.

[4] Aikema, D.; Simmonds, R.; Zareipour, H. Delivering Ancillary Services with Data Centres. *Sustain. Comput. Inform. Syst.* **2013**, *3*, 172–182. https://doi.org/10.1016/j.suscom.2013.01.012.

[5] Wang, W.; Abdolrashidi, A.; Yu, N.; Wong, D. Frequency Regulation Service Provision in Data Center with Computational Flexibility. *Appl. Energy* **2019**, *251*, 113304. https://doi.org/10.1016/j.apenergy.2019.05.107.

[6] Fu, Y.; Han, X.; Baker, K.; Zuo, W. Assessments of Data Centers for Provision of Frequency Regulation. *Appl. Energy* **2020**, *277*, 115621. https://doi.org/10.1016/j.apenergy.2020.115621.

[7] Senga, J.R.L.; Wang, S.; Knittel, C.R. Flexible Data Centers Reduce Power System Costs but Can Increase Emissions. *iScience* **2026**, *29*, 116497. https://doi.org/10.1016/j.isci.2026.116497.

[8] Yang, T.; Jiang, H.; Hou, Y.; Geng, Y. Carbon Management of Multi-Datacenter Based on Spatio-Temporal Task Migration. *IEEE Trans. Cloud Comput.* **2023**, *11*, 1078–1090. https://doi.org/10.1109/TCC.2021.3130644.

[9] Lindberg, J.; Lesieutre, B.C.; Roald, L.A. Using Geographic Load Shifting to Reduce Carbon Emissions. *Electr. Power Syst. Res.* **2022**, *212*, 108586. https://doi.org/10.1016/j.epsr.2022.108586.

[10] Zhu, L.; Wu, S.; Liu, H.; Wang, Q.; Tang, Y. Spatio-Temporal Load Migration Potential of Data Centers: Evaluation and Application. *Front. Energy Res.* **2023**, *11*, 1289275. https://doi.org/10.3389/fenrg.2023.1289275.

[11] Hogade, N.; Pasricha, S.; Siegel, H.J. Energy and Network Aware Workload Management for Geographically Distributed Data Centers. *IEEE Trans. Sustain. Comput.* **2022**, *7*, 400–413. https://doi.org/10.1109/TSUSC.2021.3086087.

[12] Wang, J.; Deng, H.; Liu, Y.; Guo, Z.; Wang, Y. Coordinated Optimal Scheduling of Integrated Energy System for Data Center Based on Computing Load Shifting. *Energy* **2023**, *267*, 126585. https://doi.org/10.1016/j.energy.2022.126585.

[13] Li, C.; Zheng, K.; Guo, H.; Cai, Y.; Chen, Q. Intra-Day Optimal Power Flow Considering Flexible Workload Scheduling of IDCs. *Energy Rep.* **2023**, *9*, 1149–1159. https://doi.org/10.1016/j.egyr.2023.04.139.

[14] Han, J.; Du, E.; Du, B.; Li, Y.; Guo, J.; Zhang, N.; Kang, C. Evaluating the Dispatchable Capacity of Cross-Regional Data Center Clusters Toward Power System Operation. *IEEE Trans. Smart Grid* **2026**, *17*, 1180–1193. https://doi.org/10.1109/TSG.2025.3623107.

[15] Wan, T.; Tao, Y.; Qiu, J.; Lai, S. Internet Data Centers Participating in Electricity Network Transition Considering Carbon-Oriented Demand Response. *Appl. Energy* **2023**, *329*, 120305. https://doi.org/10.1016/j.apenergy.2022.120305.

[16] Acun, F.; Paschalidis, I.C.; Coskun, A.K. Conductor: A Collaboration Framework for Multi-Data-Center Demand Response. In Proceedings of the 2024 IEEE 15th International Green and Sustainable Computing Conference (IGSC), Austin, TX, USA, 2–3 November 2024; pp. 22–28. https://doi.org/10.1109/IGSC64514.2024.00013.

[17] Zhang, Y.; Tsiligkaridis, A.; Paschalidis, I.C.; Coskun, A.K. Data Center and Load Aggregator Coordination towards Electricity Demand Response. *Sustain. Comput. Inform. Syst.* **2024**, *42*, 100957. https://doi.org/10.1016/j.suscom.2024.100957.

[18] Tsiligkaridis, A.; Andrianesis, P.; Coskun, A.K.; Caramanis, M.C.; Paschalidis, I.C. Distributed Economic Dispatch in Power Networks Incorporating Data Center Flexibility. *IEEE Trans. Sustain. Comput.* **2025**, *10*, 768–783. https://doi.org/10.1109/TSUSC.2025.3538817.

[19] Liu, Y.; Weng, Y.; Yang, R.; Tran, Q.-T.; Nguyen, H.D. Gaussian Process-Based Bilevel Optimization with Critical Load Restoration for System Resilience Improvement through Data Centers-to-Grid Scheme. *Sustain. Energy Grids Netw.* **2023**, *34*, 101007. https://doi.org/10.1016/j.segan.2023.101007.

[20] Brenner, A.; Roald, L.; Amin, S. Strategic Data Center Load Shifting: Implications for Market Efficiency and Transmission Value. In Proceedings of the 2026 IEEE Power & Energy Society General Meeting (PESGM), Montreal, QC, Canada, 19–23 July 2026; pp. 1–5. https://doi.org/10.1109/PESGM58988.2026.11693176.

[21] Mei, S.; Tan, Q.; Liu, Y.; Trivedi, A.; Srinivasan, D. Optimal Bidding Strategy for Virtual Power Plant Participating in Combined Electricity and Ancillary Services Market Considering Dynamic Demand Response Price and Integrated Consumption Satisfaction. *Energy* **2023**, *284*, 128592. https://doi.org/10.1016/j.energy.2023.128592.

[22] Wang, J.; Ilea, V.; Bovo, C.; Xie, N.; Wang, Y. Optimal Self-Scheduling for a Multi-Energy Virtual Power Plant Providing Energy and Reserve Services under a Holistic Market Framework. *Energy* **2023**, *278*, 127903. https://doi.org/10.1016/j.energy.2023.127903.

[23] Li, Y.; Deng, Y.; Wang, Y.; Jiang, L.; Shahidehpour, M. Robust Bidding Strategy for Multi-Energy Virtual Power Plant in Peak-Regulation Ancillary Service Market Considering Uncertainties. *Int. J. Electr. Power Energy Syst.* **2023**, *151*, 109101. https://doi.org/10.1016/j.ijepes.2023.109101.

[24] Wu, Z.; Chen, L.; Wang, J.; Zhou, M.; Li, G.; Xia, Q. Incentivizing the Spatiotemporal Flexibility of Data Centers Toward Power System Coordination. *IEEE Trans. Netw. Sci. Eng.* **2023**, *10*, 1766–1778. https://doi.org/10.1109/TNSE.2023.3234445.

[25] Zhang, P. *Research on Optimal Operation Method of Virtual Data Center Cluster Considering Demand Response*. Master's Thesis, North China Electric Power University, Beijing, China, June 2021. (In Chinese)

[26] Gao, D.; Yang, S.; Tian, X.; Zhang, J.; Wang, X. Collaborative Optimal Scheduling of Port Logistics-Energy Flow Considering Reserve Services in Electricity Market. *Port Oper.* **2025**, No. 3. (In Chinese)

[27] Zou, P.; Cui, X.; He, X.; Jing, Z.; Zhang, C.; Cheng, X.; Sun, T.; Ye, W. Design and Practice of Power Reserve Ancillary Service Market Mechanism of Shanxi in China. *Power Syst. Technol.* **2024**, *48*, 2490–2501. https://doi.org/10.13335/j.1000-3673.pst.2023.2284. (In Chinese)
