# 基于数据中心空间可转移负荷的虚拟备用服务设计（修订稿中文版）

**作者：**左婧、卢嘉铭、冯浩洋、王清玲、王一波、杜文娇、曾镇扬、杨平

**作者单位：**（1）广东电网有限责任公司管理科学研究院，广东广州 510220；（2）华南理工大学，广东广州 510641。

**通讯作者：**卢嘉铭（202511083602@mail.scut.edu.cn）；杨平（eppyang@scut.edu.cn）。

**摘要：**本文研究由可中断智算任务空间迁移提供虚拟负荷备用的问题。模型以任务数据量为基础，统一任务速率、带宽和调度周期的量纲，并纳入队列、传播时延、传输时长、迁移完成时间和共同截止时间。进一步以截止时未完成任务数为损失，建立样本条件风险价值（CVaR）模型，并映射为显式货币风险成本。跨区域虚拟备用联合体（CRVRC）由数据中心运营商和发电运营商分别申报量价信息，市场联合选择迁移与目的端机组配套正备用，按边际出清价结算并依据双方中选成本分摊收入。文中保留的三个算例仍是原确定性报价算法的基线结果，尚未验证修订后的准入、出清与结算机制及新增的时延和风险模型。

**关键词：**虚拟备用服务；智算中心；任务空间迁移；截止时间；带宽；条件风险价值；联合定价

**中图分类号：**TM73；F123.9　**文献标志码：**A

# 1. 引言

## 1.1. 研究背景与动机（Background and Motivation）

在全球能源低碳转型和新型电力系统建设背景下，风电、光伏等可再生能源的大规模接入增加了电力系统净负荷的波动性与不确定性，对运行备用和多时间尺度调节能力提出更高要求（Holttinen 等，2012；Lechl 等，2023）。随着辅助服务市场逐步向分布式资源开放，挖掘需求侧灵活性已成为拓展系统备用资源的重要途径（Gulotta 等，2023）。

数据中心具有用电规模大、计算任务可调度等特点，可通过任务延迟处理或跨中心迁移参与电力系统调节。其中，跨区域任务迁移能够降低源区域计算负荷，为区域间备用资源协调提供新的实现方式。然而，任务可迁移性并不等同于备用容量可用性，实际调用还需满足迁移时延、任务截止时间、目的端处理能力及备用响应要求，同时考虑迁入任务产生的新增用电及其支撑能力。因此，有必要研究数据中心与发电侧资源协同提供虚拟备用服务的实现机制。

## 1.2. 文献综述（Literature Review）

### 1.2.1. 数据中心灵活性与任务迁移（Data Center Flexibility and Task Migration）

数据中心参与电力系统调节已受到广泛关注。Aikema 等（2013）研究了数据中心提供辅助服务的可行性，Wang 等（2019）和 Fu 等（2020）进一步分析了计算负荷灵活性及设备协调控制在频率调节中的应用。Coskun 等（2024）讨论了数据中心需求响应的实际部署条件，Senga 等（2026）则分析了负荷灵活性对系统运行成本与碳排放的影响。

任务时空调度是实现数据中心负荷调节的重要途径。Yang 等（2023）、Lindberg 等（2022）和 Zhu 等（2023）分别从碳排放管理、地理负荷转移及迁移潜力等方面开展研究。Wan 等（2023）进一步将数据中心时空需求响应纳入电力网络转型与输电扩展规划，分析其长期规划价值。

针对任务迁移的实现条件，Hogade 等（2022）研究了兼顾能源与网络条件的工作负荷管理，Wang 等（2023）和 Ruiz Duarte 和 Fan（2023）分别分析了计算负荷转移下的综合能源调度及数据中心运行优化，Li 等（2023）将灵活任务调度纳入日内最优潮流。Han 等（2026）进一步考虑数据传输约束、工作负荷不确定性及集群时空灵活性，评估跨区域数据中心的可调度容量。

### 1.2.2. 虚拟备用容量与资源协同（Virtual Reserve Capacity and Resource Coordination）

数据中心灵活性研究已逐步拓展至多主体协调运行。Dvorkin（2025）提出数据中心灵活性协调方法，Tsiligkaridis 等（2025）研究了考虑数据中心灵活性的分布式经济调度。Zeng 等（2024）和 Ruan 等（2024）分别从电—碳市场协同规划及隐私保护角度研究数据中心需求响应，Zhang 等（2024）则提出数据中心与负荷聚合商的协调机制。

在多资源协同方面，Acun 等（2024）研究了多数据中心协同需求响应框架，Liu 等（2023）将数据中心与电网协调运行应用于关键负荷恢复。Wu 等（2023）综合考虑数据中心时空及综合能源灵活性，建立电—热协调运行与双层交互模型，并通过激励及利润分享促进系统调节。

对于跨区域虚拟备用服务，任务迁移在释放源区域计算负荷的同时，也会增加目的区域用电。因此，可用备用容量不仅取决于源端负荷释放能力，还受到目的端任务处理能力和当地发电备用资源的共同约束。

### 1.2.3. 市场参与与竞价策略（Market Participation and Bidding Strategies）

在市场参与方面，Wang 等（2024）研究了数据中心需求响应中的负荷不确定性与风险规避问题，Wu 等（2026）通过博弈模型分析地理分布式数据中心与电力系统参与者的策略互动。Sun 等（2020）进一步将云服务商视为价格制定者，研究任务转移对节点边际电价和市场出清的影响。

Brenner 等（2025）在两区域电能量市场模型中指出，大型数据中心的策略性负荷迁移可能改变边际机组与节点电价，使运营商电费下降而系统发电成本上升；在其特定条件下，运营商的响应还可能抵消输电扩容的边际效益。这一结论提示空间灵活负荷可能具有市场力，但不能直接视为本文虚拟备用市场已发生价格操纵的证据。本文进一步讨论该风险在虚拟备用量价申报、市场出清及联合体收益分配中的表现与适用边界。

针对多类型资源联合参与市场，Yang 等（2023）研究了可再生能源虚拟电厂日前竞价策略，Mei 等（2023）考虑动态需求响应价格和用户满意度，建立电能量与辅助服务联合竞价模型。Wang 等（2023）研究了多能源虚拟电厂的电能量—备用协同自调度，Li 等（2023）则提出考虑不确定性的鲁棒报价策略。这些成果为灵活资源的联合竞价、风险管理及市场参与提供了方法基础。

## 1.3. 研究缺口与主要贡献（Research Gap and Contributions）

综上，现有研究已从任务时空迁移、电力系统协调运行及市场参与等方面分析数据中心灵活性，但面向跨区域虚拟备用服务，仍存在以下需要进一步研究的问题。

首先，任务可迁移规模与实际可兑现备用容量之间的关系仍需完善。Wan 等（2023）侧重数据中心时空需求响应的长期规划价值，Han 等（2026）进一步评估了考虑传输约束与不确定性的集群可调度能力。对于实际备用调用，还需统一考虑任务数据量、带宽、传输与传播时延、任务排队和截止时间，明确任务在规定响应窗口内的可交付条件。

其次，跨区域任务迁移与发电备用资源之间的容量耦合关系有待进一步刻画。Wu 等（2023）主要研究数据中心时空灵活性参与电—热协调运行的激励机制，而跨区域虚拟备用还需同时考虑源端负荷释放、目的端新增用电及发电备用支撑，不能仅根据源区域负荷削减量确定联合主体的可申报容量。

最后，现有市场参与方法尚需进一步适配数据中心与目的区域备用机组的联合服务关系。除迁移成本和机会成本外，联合报价还需反映任务截止违约风险及机组备用成本，并协调不同主体的容量分档、边际报价与收益分配。大型运营商还可能通过改变申报价格或容量影响出清结果，因此需要明确价格接受者假设的适用边界。

针对上述问题，本文提出基于数据中心空间可转移负荷的虚拟备用服务设计，主要贡献如下：

1. 建立统一任务数据量、处理能力、带宽、传输与传播时间、队列、迁移完成时间和共同截止时间的迁移模型；
2. 设计火电—数据中心联合虚拟备用服务，构建考虑机会成本、风险成本和迁移成本的独立量价申报与联合出清机制，并分析大型数据中心策略性申报可能产生的市场力风险；
3. 构建了考虑可再生能源不确定性和和功率缺失等方面整体考虑分省别用的调用场景，提出电能量和备用鲁棒联合优化模型；
4. 通过改进 IEEE 14 节点算例形成的多区域算例，展示原确定性算法的基线结果；修订机制及策略性行为的数值验证留待重算。

# 2 适配虚拟备用服务的数据中心负荷建模

## 2.1 迁移能力与约束建模

本文以可暂停、可空间迁移的计算密集型离线任务为研究对象，调度周期与电能量交易一致，取 $\Delta t=0.25$ h。$U$ 为参与调度的数据中心集合，$U_i$ 为节点（区域）$i$ 的中心集合，$IDC$ 为含数据中心的节点集合。$\alpha_{u,t}$ 为实际任务处理速率到计算功率的映射系数，各中心按自身能耗特性取值；$\beta_{i,t}$ 为固定运行功率，二者均包含相应设施辅助用电。节点功率由任务处理、迁移额外功率和固定功率构成：

$$
P_{\mathrm{IDC},i,t}=\sum_{u\in U_i}\left(\alpha_{u,t}p_{u,t}+P_{\mathrm{mig},u,t}\right)+\beta_{i,t}.\tag{1}
$$

迁移额外能耗仅包括跨中心检查点保存、打包、发送、接收和恢复，不重复计入正常任务执行及日常通信能耗。

$$
E_{\mathrm{mig},u,t}=\sum_{v:(u,v)\in\mathcal E}E_{\mathrm{send},uv,t}+\sum_{v:(v,u)\in\mathcal E}E_{\mathrm{recv},vu,t}.\tag{2}
$$

$$
P_{\mathrm{proc},u,t}=\alpha_{u,t}p_{u,t}.\tag{3}
$$

$$
P_{\mathrm{mig},u,t}=\frac{E_{\mathrm{mig},u,t}}{1000\Delta t}.\tag{4}
$$

其中，$p_{u,t}$ 为实际处理速率，$E_{\mathrm{send}}$、$E_{\mathrm{recv}}$ 为各时段实际发生的发送侧和接收侧额外能耗。以下迁移量为各到达误差样本共用的计划，未标样本编号的处理量与功率表示名义状态。

$$
sy_{u\to v,t}\le\overline B_{uv},\quad (u,v)\in\mathcal E.\tag{5}
$$

其中，$\mathcal E$ 为可用迁移链路集合，$s$ 为单任务平均数据量，$y_{u\to v,t}$ 为迁移速率，$\overline B_{uv}$ 为链路可供任务迁移使用的带宽上限。迁移批次的数据量、传输时间和传播时延分别为：

$$
S_{uv,t}=sy_{u\to v,t}\Delta t.\tag{6}
$$

$$
\tau_{\mathrm{tx},uv,t}=\frac{S_{uv,t}}{\overline B_{uv}}.\tag{7}
$$

$$
\tau_{\mathrm{prop},uv}=\frac{d_{uv}}{3600c_f}.\tag{8}
$$

其中，$d_{uv}$ 为路由距离，$c_f$ 为光纤有效传播速度，取 $2\times10^5$ km/s；系数3600将传播时间由秒换算为小时。迁入时段偏移定义为：

$$
n_{uv,t}=\left\lceil\frac{\tau_{\mathrm{tx},uv,t}+\tau_{\mathrm{prop},uv}}{\Delta t}\right\rceil.\tag{9}
$$

任务在 $t+n_{uv,t}$ 时段开始时可供目的中心处理。仅带宽上限为正的链路允许迁移；无迁移时传输时间和到达偏移取零，不计算零带宽链路的传输时间。

参照 Zhang（2021）的离散队列结构，以释放时段为 $t_0$、共同截止时段为 $t_D$ 的一组任务建模，截止时刻为 $t_D$ 时段结束。队列层表示自释放以来累计经过的时段数，迁移期间经过的时段计入队列层编号，截止时间保持不变：

$$
d=t-t_0.\tag{10}
$$

$$
D=t_D-t_0.\tag{11}
$$

该组任务仅在 $t_0$ 释放，其他时段外部到达量为零。外部到达速率由预测值与预测误差组成：

$$
a_{u,t}(\xi)=\widehat a_{u,t}+\xi_{u,t}\ge0.\tag{12}
$$

$$
a_{u,t,e}=a_{u,t}(\xi_e),\quad e=0,\ldots,L.\tag{13}
$$

其中，$\xi_e=(\xi_{u,t,e})_{u,t}$ 为一组任务到达预测误差的联合实现，$e=1,\ldots,L$ 为用于风险评估的样本编号；$e=0$ 为名义样本，$\xi_0=0$。到达量仅计用户提交的任务，不含中心间迁入任务。

$$
\mathcal M_{u,t,d}=\{(v,h,k):(v,u)\in\mathcal E,\ t_0\le h<t,\ k=h-t_0,\ h+n_{vu,h}=t,\ k+n_{vu,h}=d\}.\tag{14}
$$

$\mathcal M_{u,t,d}$ 筛选恰在时段 $t$ 到达中心 $u$ 的第 $d$ 层迁移记录，$h$ 和 $k$ 分别为迁出时段及迁出层。为限制每项任务至多迁移一次，以 $N$、$M$ 分别标记尚未迁移和已迁移的任务；对 $z\in\{q,p,r\}$，总量满足 $z_{u,t,e}^{(d)}=z_{u,t,e}^{N,(d)}+z_{u,t,e}^{M,(d)}$，非当前队列层取零。

$$
q_{u,t,e}^{N,(d)}=\begin{cases}a_{u,t_0,e},&t=t_0,\\ r_{u,t-1,e}^{N,(d-1)},&t_0<t\le t_D.\end{cases}\tag{15}
$$

$$
q_{u,t,e}^{M,(d)}=\begin{cases}0,&t=t_0,\\ r_{u,t-1,e}^{M,(d-1)}+\displaystyle\sum_{(v,h,k)\in\mathcal M_{u,t,d}}y_{v\to u,h,e}^{(k)},&t_0<t\le t_D.\end{cases}\tag{16}
$$

当前可用任务由新释放任务、上时段剩余任务及恰好到达的迁入任务构成。处理和迁出后，两类剩余量分别为：

$$
r_{u,t,e}^{N,(d)}=q_{u,t,e}^{N,(d)}-p_{u,t,e}^{N,(d)}-\sum_{v:(u,v)\in\mathcal E}y_{u\to v,t,e}^{(d)}\ge0.\tag{17}
$$

$$
r_{u,t,e}^{M,(d)}=q_{u,t,e}^{M,(d)}-p_{u,t,e}^{M,(d)}\ge0.\tag{18}
$$

处理量与迁移量均非负，迁出仅从 $N$ 类队列扣除；$p_{u,t,e}=\sum_{d=0}^{D}p_{u,t,e}^{(d)}$，各样本的分层迁出量之和等于共同计划 $y_{u\to v,t}$。处理安排仅依据已观察到的到达信息调整，迁移计划须在每个样本下满足可用队列约束。

任务迁出后，须经过传输与传播时延才能进入目的中心队列。因此，任务守恒还需计入已迁出但尚未到达目的中心的任务，其数量为：

$$
I_{u,t,e}=\Delta t\sum_{v:(u,v)\in\mathcal E}\ \sum_{\substack{t_0\le h\le t\\ h+n_{uv,h}>t}}\ \sum_{k=0}^{D}y_{u\to v,h,e}^{(k)}.\tag{19}
$$

其中，$I_{u,t,e}$ 为时段 $t$ 结束时由中心 $u$ 迁出但尚未到达目的中心的任务数；任务到达后仅计入目的中心队列。该组任务在所有中心的守恒关系为：

$$
\Delta t\sum_{u\in U}a_{u,t_0,e}=\Delta t\sum_{u\in U}\sum_{h=t_0}^{t}\sum_{d=0}^{D}\left(p_{u,h,e}^{N,(d)}+p_{u,h,e}^{M,(d)}\right)+\Delta t\sum_{u\in U}\sum_{d=0}^{D}\left(r_{u,t,e}^{N,(d)}+r_{u,t,e}^{M,(d)}\right)+\sum_{u\in U}I_{u,t,e}.\tag{20}
$$

$$
H_{u,t_D,e}=\Delta t\sum_{d=0}^{D}\left(r_{u,t_D,e}^{N,(d)}+r_{u,t_D,e}^{M,(d)}\right)+I_{u,t_D,e}.\tag{21}
$$

式（21）定义中心 $u$ 在共同截止时刻未按期完成的任务数，QoS要求为任务按期完成。损失包括中心内两类剩余任务及由该中心迁出但尚未到达的任务，仅在截止时刻确认，不跨时段重复累计。目的中心原有任务和迁入任务共享处理能力，其未完成量均计入该中心损失。名义计划须满足：

$$
H_{u,t_D,0}=0,\quad u\in U.\tag{22}
$$

误差样本的截止损失纳入后续风险成本，不另行强制为零。各中心两类任务的总处理速率受确定的处理能力限制：

$$
0\le\sum_{d=0}^{D}\left(p_{u,t,e}^{N,(d)}+p_{u,t,e}^{M,(d)}\right)\le\overline p_{u,t},\quad u\in U,\ e=0,\ldots,L.\tag{23}
$$

处理功率上限由处理速率上限与能耗系数共同确定。

据此，定义迁移任务对应的等效计算负荷及区域间汇总量：

$$
M_{u\to v}^{i\to j}(t)=\alpha_{u,t}y_{u\to v,t},\quad u\in U_i,\ v\in V_j.\tag{24}
$$

$$
M_{\mathrm{total}}^{i\to j}(t)=\sum_{(u,v)\in B_{\mathrm{IDC}}^{ij}}\alpha_{u,t}y_{u\to v,t}.\tag{25}
$$

其中，$V_j$ 为目的区域中心集合，$B_{\mathrm{IDC}}^{ij}$ 为区域间可用中心对集合。上述映射表征迁出任务的等效计算负荷。迁移通过改变实际处理速率影响两端功率；不同中心的映射系数可以不同，相同处理速率变化对应的计算功率变化不必相等。源端在迁移完成后，须在承诺服务时段内维持相对无迁移基线的处理功率削减，扣除额外迁移功率后才能兑现备用。接收端可在截止前排队处理，新增功率按实际处理时段及目的中心系数计算，因而不必与源端释放功率同步或相等。

## 2.2 跨区域机组---数据中心联合备用容量建模

本文通过将区域 $i$ 的可中断智算任务迁移至区域 $j$，形成源端负荷削减，并由目的端机组提供配套正备用，覆盖迁移引起的新增负荷。令 $T_{\mathrm{res},t}$ 为备用响应窗口，可计入备用的迁移路径须满足响应期限及共同截止时间要求：

$$
\mathcal E_{\mathrm{res},t}=\{(u,v)\in\mathcal E:\tau_{\mathrm{tx},uv,t}+\tau_{\mathrm{prop},uv}\le T_{\mathrm{res},t},\ t+n_{uv,t}\le t_D\}.\tag{26}
$$

为按目的端实际到达周期归集迁移任务，定义到达集合
$\mathcal A_{v,t'}=\{(u,t):(u,v)\in\mathcal E_{\mathrm{res},t},\ t+n_{uv,t}=t'\}$。

备用容量按相对于无迁移基线的净功率变化计量：源端计算功率削减扣除自身迁移功耗，目的端计算功率增量计入自身迁移功耗。

$$
R_{\mathrm{release}}^{i,u}(t)=\alpha_{u,t}\left(p_{\mathrm{base},u,t}-p_{u,t}^{c}\right)-P_{\mathrm{mig},u,t}\ge0\tag{27}
$$

$$
R_{\mathrm{release}}^i(t)=\sum_{u\in U_i}R_{\mathrm{release}}^{i,u}(t)\tag{28}
$$

$$
R_{\mathrm{consume}}^{j,v}(t\prime)=\alpha_{v,t\prime}\left(p_{v,t\prime}^{c}-p_{\mathrm{base},v,t\prime}\right)+P_{\mathrm{mig},v,t\prime}\tag{29}
$$

$$
R_{\mathrm{consume}}^j(t\prime)=\sum_{v\in V_j}R_{\mathrm{consume}}^{j,v}(t\prime)\tag{30}
$$

其中，$p^c$ 与 $p_{\mathrm{base}}$ 分别为迁移调用状态和同一到达条件下既定无迁移基线的实际处理速率。$P_{\mathrm{mig},u,t}$、$P_{\mathrm{mig},v,t\prime}$ 分别按式（2）、（4）归集两中心自身的额外迁移功耗；对于迁移 $u\to v$，检查点保存、打包及发送能耗归源端，接收及恢复能耗归目的端，各按实际发生时段计入，不要求两端功耗相等。接收、恢复与任务处理不同时发生时，目的端仍须计入当期迁移功耗。

式（27）在迁移完成后的承诺服务时段逐时成立，源端须维持净负荷削减，防止队列补位抵消交付量；处理速率削减等于迁移速率时，计算功率削减等于式（24）的等效迁移负荷。目的端允许在截止前延后处理，其配套备用按各时段实际净负荷增量配置。两端处理安排与能耗系数的差异，使源端释放功率和目的端新增功率不必同步或相等。

$$
R_{\mathrm{consume}}^j(t\prime)\le\sum_{g\in G_j}R_{\mathrm{gen},g,t\prime}\tag{31}
$$

其中，$R_{\mathrm{gen},g,t\prime}$ 为目的区域机组 $g$ 在时段 $t\prime$ 提供的配套正备用容量。该容量非负，式（31）保证其覆盖区域净负荷增量的正部。

综合考虑上述约束，构建跨区域虚拟备用服务的最大备用容量优化模型：

$$
\max_x R_{\mathrm{virtual}}^{i\leftarrow j}(t)=R_{\mathrm{release}}^i(t)\tag{32}
$$

约束条件：

$$
0\le p_{v,t\prime}^{c}\le\overline p_{v,t\prime},\quad v\in V_j,\ \forall t\prime
\tag{33}
$$

$$
\sum_{v\in V_j}\left[\alpha_{v,t\prime}(p_{v,t\prime}^{c}-p_{\mathrm{base},v,t\prime})+P_{\mathrm{mig},v,t\prime}\right]\le\sum_{g\in G_j}R_{\mathrm{gen},g,t\prime},\quad\forall t\prime\tag{34}
$$

$$
\sum_{v:(u,v)\in\mathcal E_{\mathrm{res},t}}y_{u\to v,t}
\le\sum_{d=0}^{D}q_{u,t}^{N,(d)},\quad \forall u\in U_i
\tag{35}
$$

$$
y_{u\to v,t}\ge0,\quad (u,v)\in\mathcal E_{\mathrm{res},t},\qquad
y_{u\to v,t}=0,\quad (u,v)\notin\mathcal E_{\mathrm{res},t}\tag{36}
$$

其中，$R_{\mathrm{virtual}}^{i\leftarrow j}(t)$ 为区域 $i$ 从区域 $j$ 获得的虚拟备用容量。

上述优化同时满足式（5）—（23）的通信、队列、任务守恒与截止约束，虚拟备用按迁移完成后承诺服务时段内的源端净负荷削减计量。

# 3 基于数据中心空间可转移负荷的虚拟备用服务设计

基于第2章的负荷迁移与可兑现备用容量模型，本章依次讨论正向虚拟负荷备用的产品定义与市场准入、交易申报、结算与收益分摊，并分析策略性申报的激励风险。产品范围限于常规负荷备用，事故备用不在本文设计范围内。

## 3.1 虚拟负荷备用产品定义与市场准入

正向虚拟负荷备用是数据中心运营商（DCO）按调度指令暂停并迁移可中断智算任务，使源端（任务迁出侧，区域 $i$）在规定时间内形成可核验的净负荷下降，同时由目的端（任务迁入侧，区域 $j$）火电机组预留配套正备用容量，覆盖迁入后的新增负荷。可申报容量取决于第2章给出的净负荷下调能力与迁移可行域；交易颗粒度与电能量交易一致，本文暂设为 15 min，即 $\Delta t=0.25$ h。该产品与常规正备用共同满足负荷波动及新能源出力偏差引起的正向负荷备用需求，并参与输电阻塞条件下的备用资源调整，具体联合出清与调用设计见第四章。

DCO 应具备可中断任务的检查点保存、异地加载和继续执行能力，并登记可用带宽、任务数据量、处理能力及截止时间；GO 应登记机组出力上下限和经测试的上下爬坡率。下表将产品要求落实为可校核的技术条件，其中申报容量均指本次拟承诺容量；时间、速率和计量门槛为本文研究设定，须通过对应容量下的联合性能测试后方可申报。

**表：虚拟负荷备用产品的准入与交付条件（本文研究设计）**

| 条件     | DCO 源端、目的端与迁移路径的技术条件                                                                                                                                                                                                                                                                                                                                                                                     | GO 目的端机组的技术条件                                                                                                                                      | 研究门槛与核验依据                                                                                                    |
| -------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------- |
| 激活时间 | 从指令下达到源端形成申报净削减量的实测时间不超过 30 min；迁移批次满足$S_{uv,t}/\overline B_{uv}+\tau_{\mathrm{prop},uv}+\tau_{\mathrm{aux},uv,t}\le0.5$ h，且目的端已具备加载所需的算力、内存和存储，其中 $\tau_{\mathrm{aux}}$ 为指令处理、检查点保存及加载等非传输环节的实测总耗时                                                                                                                                 | 提供服务时处于并网运行状态；指令延迟与达到配套申报容量的实测调节时间之和不超过 30 min，且配套增发不晚于对应迁入负荷的增加                                    | $\tau_{\mathrm{resp}}=0.5$ h；时间等级参考 IESO，检查点与异地恢复能力参考 NVIDIA 技术文件[34,47]                    |
| 响应速度 | 从指令下达到全量交付的平均净削减速率不低于 0.50 MW/min，且申报容量不超过该实测速率乘以 30 min；以关口净功率下降核验，不能用 GPU 利用率下降代替                                                                                                                                                                                                                                                                           | 按经测试的$RU_g$ 核验 $r_{g,t}^{+}+R_{\mathrm{gen},g,t}\le\min\{RU_g\tau_{\mathrm{resp}},P_g^{\max}-P_{g,t}\}$；不同联合体占用同一机组时合并计量配套容量 | DCO 的 0.50 MW/min 为研究筛选值；GO 按申报容量、实测爬坡率及剩余裕度共同核定[48]                                      |
| 持续时间 | 全量交付后连续 4 个交易时段的源端净削减量均不低于承诺容量；目的端各时段处理量不超过$\overline p_{v,t}$，任务存量、到达时段及共同截止时间支持该计划，名义样本满足 $H_{u,t_D,0}=0$                                                                                                     | 连续 4 个交易时段均满足$P_{g,t}+r_{g,t}^{+}+R_{\mathrm{gen},g,t}\le P_g^{\max}$，并具有维持该出力的燃料、供热及环保运行条件 | 连续交付不少于 1 h；参考 IESO 的持续交付要求，按各时段功率逐点核验，不能仅核对累计电量[48]                                                                   |                                                                                                                       |
| 恢复过程 | 迁移任务在目的端完成；源端用后续真实任务恢复处理负荷，实测回补峰值不超过登记的供电容量、回补速率不超过事前核定的恢复上限；恢复后的可用净削减容量不低于下一次申报量                                                                                                                                                                                                                                                       | 按调度基点恢复出力，实际下调速率不超过$RD_g$，全过程不低于 $P_g^{\min}$；再次申报前重新核验上调裕度及爬坡能力                                            | 从调用解除到具备再次申报能力暂取不超过 90 min，须运营测试确认；恢复过程与回补风险参考 PJM、LBNL[37,38]                |
| 基线验证 | 源端、目的端均具备关口功率及 IT、配套设施分项计量；保存同步时间戳的指令、功率与任务日志，计量器具检定或校准有效；源端按登记基线与实测功率之差核定交付                                                                                                                                                                                                                                                                    | 记录同期调度基点、实测有功出力和指令时间，以出力增量核验配套容量，并区分直接备用与联合体配套容量                                                             | 本文拟取功率记录间隔不超过 1 min，汇总至 15 min 结算时段；源端 10% 交付偏差仅用于事后考核，不是计量精度要求[35,50,51] |

激活时间是从指令下达到承诺容量可交付的时间，虚拟备用还需校验任务异地恢复与机组增发的时序；表中迁移时间按各环节串行计取保守上界，带宽沿用第2章的 GB/h 单位。NVIDIA 检查点技术文件支持保存和恢复训练状态，但未给出通用完成时限，因此本文参考 IESO 选取 30 min 窗口，并以实际任务配置测试；该时间等级不改变本文仅参与负荷备用的用途[34,47]。

响应速度表示单位时间可形成的净调节功率，虚拟备用应同时校核源端净削减速度和目的端机组上爬坡能力。参考 IESO 对申报爬坡率可兑现性的要求，表中以实测速率限定可申报容量；0.50 MW/min 仅为本文筛选值，并非数据中心通用技术标准，较大容量还须满足完整激活窗口的校验[48]。

持续时间是达到承诺容量后能够连续交付的时长，虚拟备用须在此期间保持源端净削减，并由目的端计算资源和机组共同承接迁入任务。本文参考 IESO 取 1 h；山西2023年试行细则采用 15 min 响应、至少 2 h 持续，表中参数属于研究产品的选取，不代表已满足该市场准入要求[48,49]。

恢复时间是从调用解除到资源重新具备申报能力的间隔，虚拟备用中源端以真实任务恢复负荷，目的端完成迁入任务，机组按调度基点恢复出力。参考 PJM 的调度恢复处理和 LBNL 对负荷回补的分析，表中同时限制回补峰值、恢复速率和再次申报能力；90 min 为待测试的研究门槛，不作为优化约束或上述文献已验证的性能，同一物理能力经复核后方可再次出售[37,38]。

基线是无调用条件下的参考功率，虚拟备用据此核定源端净削减，并以目的端机组调度基点核验配套增发。数据中心计量配置与数据管理参考 JJF 1356.1—2023 的实施审查要求及 GB/T 32127—2024 的需求响应监测框架；本文另设 1 min 功率记录间隔以辨识响应过程，10% 容许偏差仍仅衔接第3.3节的事后结算考核，不作为上述标准规定值[50,51]。

## 3.2 联合体组织与交易申报

跨区域虚拟备用联合体（Cross-Regional Virtual Reserve Consortium, CRVRC）由 DCO 与目的端区域 $j$ 的机组运营商 GO--$j$ 组成，以统一主体身份参与源端区域 $i$ 的负荷备用市场。DCO 拥有两侧数据中心，提供从 $U_i$ 到 $V_j$ 的可迁移任务速率 $\sum_{u\in U_i}\sum_{v\in V_j}y_{u\to v,t}$ 与带宽资源 $\overline B_{uv}$，负责迁移实施和服务质量，承担迁移及运营成本；GO--$j$ 预留配套正备用容量 $\sum_{g\in G_j}R_{\mathrm{gen},g,t}$，覆盖目的端新增负荷。双方通过合约明确权责，并按内部分摊规则获得备用服务收入。

DCO 与 GO 分别提交自身量价信息，市场联合选择迁移路径和机组配套正备用。联合体申报容量不得超过第2章模型计算的可兑现备用容量：

$$
R_{{\mathrm{bid}}}^{i \leftarrow j}\left( t \right) \le R_{{\mathrm{virtual}}}^{i \leftarrow j{\mathrm{*}}}\left( t \right)\tag{37}
$$

其中，$R_{{\mathrm{virtual}}}^{i \leftarrow j{\mathrm{*}}}\left( t \right)$为式（32）在式（5）—（23）、（26）—（31）及（33）—（36）约束下的最优值。

联合体申报价格以提供服务所增加的资源成本为基础，并通过非递减申报规则形成容量档位报价。令 $\mathcal T=\{t_0,\ldots,t_D\}$ 为任务调度区间，$x^0$ 与 $x^c$ 分别为无迁移基线和虚拟备用调用计划，联合体的成本基准为

$$
C_{\mathrm{total},m}(x^c;x^0)=\sum_{\tau\in\mathcal T}\left[C_{\mathrm{mig},m,\tau}(x^c)+C_{\mathrm{gen},m,\tau}(x^c)\right]+C_{\mathrm{opp},m}^{\mathcal T}+C_{\mathrm{risk},m}^{\mathrm{inc}}(x^c;x^0).\tag{38}
$$

其中，$C_{\mathrm{mig},m,\tau}$、$C_{\mathrm{gen},m,\tau}$、$C_{\mathrm{opp},m}^{\mathcal T}$ 和 $C_{\mathrm{risk},m}^{\mathrm{inc}}$ 分别为迁移成本、目的端机组配套正备用采购费用、机会成本和增量截止风险成本，均以元计量。迁移成本包含检查点保存、打包、发送、接收和恢复所增加的设施侧用电费用，按实际发生时段的电价核算；机组配套正备用采购费用与机组直接出售的常规备用费用分别核算。机会成本采用同一数据中心资源池放弃的常规需求响应收益，与增量截止风险成本均在整个任务调度区间内计入一次；负的增量截止风险成本表示迁移改善任务完成情况所产生的成本抵减。

迁移成本按两侧数据中心的额外能耗计算：

$$
C_{\mathrm{mig},m,\tau}(x)
=\sum_{(u,v)\in\mathcal E_m}\left[
\pi_{u,\tau}E_{\mathrm{send},m,uv,\tau}(x)
+\pi_{v,\tau}E_{\mathrm{recv},m,uv,\tau}(x)\right].\tag{39}
$$

其中，$\mathcal E_m\subseteq\mathcal E$ 为联合体 $m$ 使用的迁移链路集合，$\pi_{u,\tau}$ 为数据中心 $u$ 在时段 $\tau$ 的购电价格（元/kWh）。额外能耗沿用式（2）的设施侧口径，能耗按登记任务归属联合体，物理链路总能耗为各联合体能耗之和；正常任务处理及日常通信能耗不重复计入。本文假设中间网络费用包含在固定通信套餐内，迁移不产生额外套餐收费，因此不另计中间网络能耗费用或迁移动作收费。

参考 De Maio 等对网络传输与虚拟机迁移能耗的建模思路[52]，本文以单位传输数据量表征两侧额外能耗，采用以下简化关系：

$$
\begin{aligned}
\sum_{\tau\in\mathcal T}E_{\mathrm{send},m,uv,\tau}(x)
&=\varepsilon_{\mathrm{send},uv}\sum_{t\in\mathcal T}S_{m,uv,t}(x),\\
\sum_{\tau\in\mathcal T}E_{\mathrm{recv},m,uv,\tau}(x)
&=\varepsilon_{\mathrm{recv},uv}\sum_{t\in\mathcal T}S_{m,uv,t}(x).
\end{aligned}\tag{40}
$$

其中，$S_{m,uv,t}$ 为按式（6）计算、归属联合体 $m$ 的迁移数据量（GB），其迁移速率记为 $y_{m,u\to v,t}$；$\varepsilon_{\mathrm{send},uv}$、$\varepsilon_{\mathrm{recv},uv}$ 为源端与目的端的设施侧额外能耗系数（kWh/GB），分别覆盖检查点保存、打包和发送，以及接收和恢复，均包含相应设施辅助用电，须按具体设备与迁移流程标定。该线性关系为本文的简化假设，不包含正常任务执行能耗。能耗非负，按迁移流程实际发生的时段分配，不作为可自由移至低电价时段的决策；无迁移时额外能耗为零，同一次迁移的总能耗只计一次。式（39）直接以电价乘能耗计算费用，不再乘设施能效系数或 $\Delta t$；式（4）仅用于将该能耗换算为迁移功率。

机会成本的计算方法如下。令 $\mathcal U_m=\mathcal U_m^{\mathrm{src}}\cup\mathcal U_m^{\mathrm{dest}}$，$\boldsymbol\gamma$ 为无跨区域迁移时的需求响应安排，其收益及方向互斥条件为

$$
\Pi_{\mathrm{DR},m}(\boldsymbol\gamma)=\sum_{\tau\in\mathcal T}\sum_{u\in\mathcal U_m}\left[\lambda_{\mathrm{DR},u,\tau}^{\downarrow}R_{\mathrm{DR},u,\tau}^{\downarrow}(\boldsymbol\gamma)+\lambda_{\mathrm{DR},u,\tau}^{\uparrow}R_{\mathrm{DR},u,\tau}^{\uparrow}(\boldsymbol\gamma)\right]\Delta t.\tag{41}
$$

$$
\sum_{u\in\mathcal U_m}R_{\mathrm{DR},u,\tau}^{\downarrow}\le\overline R_{\mathrm{DR},m,\tau}^{\downarrow}b_{m,\tau},\qquad
\sum_{u\in\mathcal U_m}R_{\mathrm{DR},u,\tau}^{\uparrow}\le\overline R_{\mathrm{DR},m,\tau}^{\uparrow}(1-b_{m,\tau}),\qquad b_{m,\tau}\in\{0,1\}.\tag{42}
$$

这里，上、下调指数据中心用电负荷的调节方向；$R_{\mathrm{DR}}$ 及其上限以 MW 计量，$\lambda_{\mathrm{DR}}$ 为对应补偿价格（元/MWh）。$b_{m,\tau}=1$ 表示选择负荷下调，$b_{m,\tau}=0$ 表示选择负荷上调；同一资源池在同一时段只选择一个方向。两种方向仅用于评估被放弃的需求响应收益，虚拟备用产品仍为正向负荷备用。

$$
C_{\mathrm{opp},m}^{\mathcal T}=V_{\mathrm{DR},m}^{0}=\max_{\boldsymbol\gamma\in\mathcal Z_{0,m}}\Pi_{\mathrm{DR},m}(\boldsymbol\gamma).\tag{43}
$$

$\mathcal Z_{0,m}$ 保留同一任务与资源池的到达、队列、处理能力和截止约束，禁止跨区域迁移，并允许不参加需求响应。该基准单独优化；本文将资源池选择虚拟备用所放弃的最优需求响应收益作为区间机会成本，不同时执行该基准方案，也不再计入其需求响应收入。

截止风险沿用式（21）的单中心损失，在同一任务样本下汇总两侧中心。以下以运行状态索引 $\sigma\in\{0,c\}$ 区分无迁移基线与虚拟备用调用，$x^\sigma$ 分别表示相应状态的计划 $x^0$ 与 $x^c$：

$$
H_{m,e}^{\sigma}=\sum_{u\in\mathcal U_m}H_{m,u,t_D,e}(x^\sigma),\qquad \sigma\in\{0,c\},\quad e=1,\ldots,L.\tag{44}
$$

$H_{m,u,t_D,e}$ 为按式（21）计算、归属联合体 $m$ 的截止损失；共享中心的任务在申报前登记归属，每项任务仅计入一个联合体或背景任务，物理中心损失为全部归属损失之和。集合 $\mathcal U_m$ 中每个中心仅计一次，归属该联合体的目的端原有任务与迁入任务均纳入核算；在途任务按式（21）归属源端，到达后由目的端统计。两种计划采用相同任务样本、截止时间、资源条件和可获得信息，基线遵循既定处理规则。对任一计划 $x$，令 $\mathcal R_m(x)$ 为两侧截止损失的样本 CVaR：

$$
\mathcal R_m(x)=\min_{\eta_m,\boldsymbol\zeta_m}\left\{\eta_m+\frac{1}{(1-\theta)L}\sum_{e=1}^{L}\zeta_{m,e}\ \middle|\ \zeta_{m,e}\ge H_{m,e}(x)-\eta_m,\ \zeta_{m,e}\ge0\right\}.\tag{45}
$$

$\theta\in(0,1)$ 为置信水平，$\eta_m$ 和 $\zeta_{m,e}$ 分别为分位阈值与样本超额损失，均以任务计量；名义样本 $e=0$ 不参与风险样本平均。第三章据此计算参与虚拟备用的增量截止风险成本：

$$
C_{\mathrm{risk},m}^{\mathrm{inc}}(x^c;x^0)=\kappa_m\left[\mathcal R_m(x^c)-\mathcal R_m(x^0)\right],\qquad \kappa_m\ge0\quad(\text{元/任务}).\tag{46}
$$

$\kappa_m$ 表示任务逾期的合同赔偿或业务损失单价。该式比较两种计划各自的尾部风险，允许迁移降低风险时形成负的成本增量；两种计划的 CVaR 分别按式（45）求得最小值，不能以未最小化的辅助表达式作差。第五章以全部建模中心的总体损失 $H_e=\sum_{u\in U}H_{u,t_D,e}(x^c)$ 施加 $\operatorname{CVaR}_{\theta}(H)\le\psi$，其等价样本约束用于限制调用计划的总体任务风险；第三章的费用核算与第五章的风险可行性检验分别以元和任务计量。

DCO 按自身容量递增的可行计划序列 $x^{(0)},\ldots,x^{(K_m)}$ 评估报价，$x^{(0)}=x^0$。每个新增档位 $k\in\mathcal K_m=\{1,\ldots,K_m\}$ 登记其物理迁移路径 $(u_{m,k},v_{m,k})$ 和服务时段 $t_k$，其源端净备用增量 $\Delta d_{m,k}>0$ 以 MW 计量；其他申报量保持固定，完整区间计划仍满足任务与迁移约束。由成本增量形成单位成本，再映射为非递减申报价：

$$
\begin{aligned}
\Delta C_{\mathrm{mig},m,k}&=\sum_{\tau\in\mathcal T}\left[C_{\mathrm{mig},m,\tau}(x^{(k)})-C_{\mathrm{mig},m,\tau}(x^{(k-1)})\right],\\
\Delta C_{\mathrm{risk},m,k}&=\kappa_m\left[\mathcal R_m(x^{(k)})-\mathcal R_m(x^{(k-1)})\right],\\
\widetilde\lambda_{\mathrm{DCO},m,k}&=\frac{\Delta C_{\mathrm{mig},m,k}+w_{m,k}C_{\mathrm{opp},m}^{\mathcal T}+\Delta C_{\mathrm{risk},m,k}}{\Delta d_{m,k}\Delta t},\\
\lambda_{\mathrm{DCO},m,k}&=\max\{0,\widetilde\lambda_{\mathrm{DCO},m,1},\ldots,\widetilde\lambda_{\mathrm{DCO},m,k}\},\qquad w_{m,k}\ge0,\quad\sum_{k=1}^{K_m}w_{m,k}=1.
\end{aligned}\tag{47}
$$

机会成本在申报前按各档备用电量分摊，取 $w_{m,k}=\Delta d_{m,k}\Delta t/\sum_{\ell=1}^{K_m}\Delta d_{m,\ell}\Delta t$，避免将一次性费用全部压入首档而扭曲后续档位价格。全序列的增量截止风险成本望远镜求和等于式（46），机会成本分摊之和等于式（43）；这些区间费用不再逐时段或逐路径重复叠加。将第 $k$ 档映射为 $\overline d_{m,k,t_k}=\Delta d_{m,k}$、$\lambda_{\mathrm{DCO},m,k,t_k}=\lambda_{\mathrm{DCO},m,k}$；序列及其成本评价在申报前固定，不以市场中标后的组合反向改写报价。

累计最大值映射是本文采用的申报规则，得到覆盖原始单位成本的最小非负、非递减价格序列。负的增量截止风险成本先抵减原始单位成本，申报价再按该规则形成；实际申报收入与成本增量之间的差额须分别核算。部分档位中标时，仅回收其所分摊的机会成本；中选组合的真实增量截止风险成本须按完整执行计划重新评价，不能将构造报价序列时的增量截止风险成本视为任意组合下的可加真实成本。该序列用于形成外生申报价，双方档位在联合出清中按容量耦合约束匹配。分档申报以有限容量区间及其单位报价表示供给意愿，便于记录各档容量上限并参与联合优化；本文将其作为申报表达方式，不预设其经济效果优于连续报价函数。

DCO 按报价档位 $k\in\mathcal K_m$ 提交源端净备用申报上限 $\overline d_{m,k,t}$（MW）及单位备用报价 $\lambda_{\mathrm{DCO},m,k,t}$（元/MWh），由式（47）形成各档申报价；同一物理路径的不同档位采用不同的 $k$，仅在登记的服务时段 $t_k$ 提交相应增量容量，其他时段的申报上限取零。GO--$j$ 按机组 $g$ 的原有报价档位 $\nu\in\mathcal N_g$ 提交目的端机组配套正备用申报上限 $\overline z_{g,\nu,t}$（MW）及单位备用报价 $\lambda_{\mathrm{GO},g,\nu,t}$（元/MWh）。各主体仅给出自身的量价信息：

$$
\begin{aligned}
\mathcal B_{\mathrm{DCO},m,t}&=\{(\overline d_{m,k,t},\lambda_{\mathrm{DCO},m,k,t}):k\in\mathcal K_m\},\\
\mathcal B_{\mathrm{GO},m,t}&=\{(\overline z_{g,\nu,t},\lambda_{\mathrm{GO},g,\nu,t}):g\in G_j(m),\ \nu\in\mathcal N_g\}.
\end{aligned}\tag{48}
$$

GO 的档位报价按容量增加保持非递减，即 $0\le\lambda_{\mathrm{GO},g,1,t}\le\cdots\le\lambda_{\mathrm{GO},g,N_g,t}$；原始单位成本未满足该规则时，可采用式（47）的累计最大值映射。联合体提交的量价信息为

$$
\mathcal B_{m,t}=\left(\mathcal B_{\mathrm{DCO},m,t},\mathcal B_{\mathrm{GO},m,t},\lambda_{\mathrm{profit},m,t}\right),\qquad \lambda_{\mathrm{profit},m,t}\ge0.\tag{49}
$$

各档容量均为增量容量，累计申报容量不得超过各自可用能力及式（37）的联合体容量上限。双方按各自容量定义申报，调度机构在联合出清中确定迁移路径和配套机组容量。$\lambda_{\mathrm{profit},m,t}$ 为事前给定、按源端备用量计取的报价加成；实际利润取决于中标量、结算价格及成本，不由该加成保证。

![图 1：DCO 与 GO 分别申报量价、市场联合出清及联合体调用费用的形成](Figures/revised/figure-1.png)

如图1所示，调度机构依据迁移可行性、源端净负荷削减和目的端新增负荷约束，同时选择 DCO 路径与 GO 机组配套正备用。设 $d_{m,k,t}$、$z_{m,g,\nu,t}$ 分别为中标的源端净备用量和目的端机组配套正备用量，$r_{m,t}=\sum_{k\in\mathcal K_m} d_{m,k,t}$ 为联合体兑现的源端备用量。目的端机组配套正备用量由实际新增负荷决定，通常不等于 $r_{m,t}$；因此备用采购费用按双方各自中标容量计算，再加按源端备用量计的联合体利润加成 $\lambda_{\mathrm{profit},m,t}$。联合体申报费用为

$$
\begin{aligned}
C_{m,t}^{\mathrm{bid}}
  &=\Delta t\left[\sum_{k\in\mathcal K_m}\lambda_{\mathrm{DCO},m,k,t}d_{m,k,t}
  +\sum_{g\in G_j(m)}\sum_{\nu\in\mathcal N_g}\lambda_{\mathrm{GO},g,\nu,t}z_{m,g,\nu,t}
  +\lambda_{\mathrm{profit},m,t}r_{m,t}\right].
\end{aligned}
\tag{50}
$$

式（50）按双方各自中标容量计入备用采购费用。联合体的量价关系由双方分档报价及容量耦合约束共同确定，联合出清通过选择满足源端备用交付和目的端负荷承接要求的资源组合，确定相应申报费用。因此，该关系由式（50）与耦合约束隐式表达，并随系统条件确定可行的资源组合。给定报价后，式（50）的联合体申报费用对各档中标容量呈线性关系，并纳入电能量与备用联合优化；该线性性质仅针对申报费用项。

## 3.3 边际出清结算与联合体收益分摊

电能量与备用采用联合优化方式出清。确定机组组合等离散决策后，固定其取值，在原新能源不确定集和安全约束下求解电能量与备用联合安全约束经济调度（SCED）模型，根据分区备用需求约束的影子价格确定备用出清价格。同一区域、同一备用产品按统一价格结算。该价格反映给定申报、机组组合及安全约束下增加备用需求的边际采购成本，其与真实边际资源成本的一致性还取决于报价及成本模型。具体价格定义与定价步骤见第四、第五章。

联合体任务、基线和设施功率按事前登记的归属口径核算，共享中心的基线不能在联合体之间重复登记。区域 $a$ 的正向负荷备用价格记为 $\lambda_{\mathrm{clear},a}^{+}(t)$（元/MWh）。联合体 $m\in\mathcal M_a$ 按其提供源端正向备用服务的区域 $a$ 结算，中标容量为 $r_{m,t}$，目的端 GO 的收入按联合体内部分摊规则确定。DCO 事前登记源端功率基线 $P^{\mathrm{base}}_{m,t}=\sum_{u\in\mathcal U_m^{\mathrm{src}}}P_{\mathrm{DC},m,u,t,0}(x^0)$，其中 $\mathcal U_m^{\mathrm{src}}$ 为联合体源端中心集合，$x^0$ 为无迁移基线计划；调用后按关口实测功率 $P^{\mathrm{meas}}_{m,t}$ 核定交付量，仅在 $r_{m,t}>0$ 且发生调用时计算偏差：

$$
R^{\mathrm{meas}}_{m,t}=P^{\mathrm{base}}_{m,t}-P^{\mathrm{meas}}_{m,t},\qquad
\delta_{m,t}=\frac{|R^{\mathrm{meas}}_{m,t}-r_{m,t}|}{r_{m,t}}.\tag{51}
$$

拟议的事后考核暂取容许偏差 $\epsilon_{\mathrm{market}}=0.10$，定义考核系数、结算容量及相对于全额结算的扣减额：

$$
\phi^{\mathrm{perf}}_{m,t}=\begin{cases}1,&\delta_{m,t}\le\epsilon_{\mathrm{market}},\\[2pt]
\epsilon_{\mathrm{market}}/\delta_{m,t},&\delta_{m,t}>\epsilon_{\mathrm{market}},\end{cases}\qquad
r^{\mathrm{settle}}_{m,t}=\phi^{\mathrm{perf}}_{m,t}r_{m,t},\qquad
C^{\mathrm{pen}}_{m,t}=\lambda_{\mathrm{clear},a}^{+}(t)(r_{m,t}-r^{\mathrm{settle}}_{m,t})\Delta t,\qquad m\in\mathcal M_a.\tag{52}
$$

未发生调用或偏差未超容许值时，$r^{\mathrm{settle}}_{m,t}=r_{m,t}$；GO 按实测出力相对于登记基态出力 $P_{g,t}$ 的增量核验交付，共享中心的基线与交付量不得重复计量。该考核处理样本外任务变化、设备故障或计量误差造成的实际偏差，独立于第四章的事前容量约束与第五章的鲁棒可行性检验，不纳入其优化模型。联合体结算收入为

$$
R_{\mathrm{revenue},m,t}=\lambda_{\mathrm{clear},a}^{+}(t)r^{\mathrm{settle}}_{m,t}\Delta t,\qquad m\in\mathcal M_a.\tag{53}
$$

交付扣减已由结算容量体现，$C^{\mathrm{pen}}_{m,t}$ 不再另行扣除；边际价结算收入与申报采购费用分别核算。

上述结算收入由 DCO 与 GO 共同提供资源获得，需在双方之间分配。Aumann--Shapley（A--S）是共同成本分摊的一种代表性方法，沿各资源数量从零同比例增长至给定数量的路径，对边际成本积分以分摊共同成本，适用于连续可微的非线性成本函数（Aumann 和 Shapley，1974）。

本文采用离散路径和机组档位申报；固定中选组合及报价后，双方成本关于各自中选容量的线性可分离延拓构成 A--S 的简化特例。令 $C_{\mathrm{DCO},m,t}$ 与 $C_{\mathrm{GO},m,t}$ 为双方中选资源的申报成本贡献，$\phi_{\mathrm{DCO},m,t}$ 为 DCO 的分配权重，在该成本结构下，A--S 分摊额分别等于双方成本贡献，记为 $C^{\mathrm{AS}}_{\mathrm{DCO},m,t}$ 与 $C^{\mathrm{AS}}_{\mathrm{GO},m,t}$（元），其归一化比例满足

$$
C^{\mathrm{AS}}_{\mathrm{DCO},m,t}=C_{\mathrm{DCO},m,t},\qquad
C^{\mathrm{AS}}_{\mathrm{GO},m,t}=C_{\mathrm{GO},m,t},\qquad
\frac{C^{\mathrm{AS}}_{\mathrm{DCO},m,t}}{C^{\mathrm{AS}}_{\mathrm{DCO},m,t}+C^{\mathrm{AS}}_{\mathrm{GO},m,t}}=\phi_{\mathrm{DCO},m,t}.\tag{54}
$$

该关系适用于双方总成本为正的情形，允许源端备用量与目的端配套容量不同；将这些权重用于全部结算收入是本文选取的分配规则。因此，本文建模条件下的收益分配权重与归一化 A--S 成本分摊值一致，体现其指导思想，而非由 A--S 理论唯一确定总收益分配。

Ju 和 Zhang（2006）将 A--S 用于电能量与备用的共同成本和收益归因，并据此形成备用定价，为备用产品采用该理论提供了实例。其分摊对象是电能量与备用两类产品，本文则在 DCO 与 GO 两类主体之间分配收入，二者均以成本贡献归因为基础，但应用对象与结算用途不同。

基于上述成本归因思想，本文按双方中选资源的申报成本贡献占比分配联合体结算收入。具体先计算双方成本贡献，再确定分配权重及各方收入：

$$
\begin{aligned}
C_{\mathrm{DCO},m,t}&=\Delta t\sum_{k\in\mathcal K_m}\lambda_{\mathrm{DCO},m,k,t}d_{m,k,t},\\
C_{\mathrm{GO},m,t}&=\Delta t\sum_{g\in G_j(m)}\sum_{\nu\in\mathcal N_g}\lambda_{\mathrm{GO},g,\nu,t}z_{m,g,\nu,t}.
\end{aligned}\tag{55}
$$

联合体按双方申报成本贡献占比分配收入：

$$
\phi_{\mathrm{DCO},m,t}=\frac{C_{\mathrm{DCO},m,t}}{C_{\mathrm{DCO},m,t}+C_{\mathrm{GO},m,t}},\qquad
\phi_{\mathrm{GO},m,t}=\frac{C_{\mathrm{GO},m,t}}{C_{\mathrm{DCO},m,t}+C_{\mathrm{GO},m,t}},\qquad
\phi_{\mathrm{DCO},m,t}+\phi_{\mathrm{GO},m,t}=1.\tag{56}
$$

双方成本均为零时约定各分配 $1/2$；联合体利润加成保留在申报费用中，结算收入整体按上述权重分配。各方收入为

$$
\begin{aligned}
R_{\mathrm{revenue,DCO}}^{m}(t)&=\phi_{\mathrm{DCO},m,t}R_{\mathrm{revenue},m,t},\\
R_{\mathrm{revenue,GO}-j}^{m}(t)&=\phi_{\mathrm{GO},m,t}R_{\mathrm{revenue},m,t},\\
R_{\mathrm{revenue,DCO}}^{m}(t)+R_{\mathrm{revenue,GO}-j}^{m}(t)&=R_{\mathrm{revenue},m,t}.
\end{aligned}\tag{57}
$$

分配满足预算平衡；若申报成本代表真实成本且结算收入不低于双方成本之和，则双方均满足个体理性。GO 配套容量的成本仅在双方成本贡献中计入一次，机组直接出售的常规备用按独立中标量结算，物理裕度与费用均不得重复使用。

## 3.4 策略性申报与市场力边界

现有联合出清采用外生申报与统一边际结算，利润加成作为给定报价参数进入采购目标。该出清安排不要求所有主体按真实成本报价，也不构成完全竞争均衡或最优策略报价的证明。当大型 DCO 控制较多可迁移任务或关键路径，且源端缺乏替代备用供应时，其报价与容量申报可能改变中标组合及备用出清价格。在 GO 申报成本为正、中标量和联合体总收入固定的条件下，提高 DCO 申报成本还会增加其收入分配比例；实际净收益取决于重新出清后的结算收入与真实成本。

**表：DCO 策略性申报的作用渠道与拟议措施**

| 申报行为         | 作用渠道                                 | 可能影响                                       | 对应措施                                                 |
| ---------------- | ---------------------------------------- | ---------------------------------------------- | -------------------------------------------------------- |
| 提高路径报价     | 提高路径进入联合出清的申报成本           | 改变中标组合及边际价格，也可能失去中标机会     | 对具有市场力的报价开展可核验成本审核                     |
| 保留可申报容量   | 少报已核验的实际可用能力，减少市场供应   | 替代供应紧张时可能提高价格，同时减少自身中标量 | 登记可用任务与容量，披露关联主体并核查容量保留           |
| 选择性申报路径   | 改变市场可选择的迁移组合及目的端配套资源 | 缩小替代空间，改变配套机组选择与采购费用       | 披露可行路径和容量，核查未申报路径的运营原因             |
| 提高申报成本占比 | 通过较高 DCO 中选报价提高内部分配权重    | 在总收入与中标量固定时增加 DCO 分配比例        | 考虑核验成本或事前合同权重，并另行检验参与激励与收入守恒 |

事前固定并独立核验基线可限制虚报交付，联合出清和容量匹配可保证建模条件下的物理可行性，但均不能保证诚实报价。实际迁移还可能通过两侧负荷变化影响电能量价格，其购电收益取决于调用时序、购电合同及电能量结算规则，不能直接由备用收益推得。表中措施为市场实施建议，其效果有待第六章拟议算例检验。

# 4 电能量和备用联合优化模型

数据中心的跨区域任务迁移会同时改变迁出、迁入节点的用电功率，进而影响线路潮流和备用调用效果。为此，在第2章数据中心负荷模型和第3章联合体报量报价机制的基础上，参考[蔡帜等（2023）](#ref-cai2023)的电能量与备用联合优化方法，将数据中心虚拟备用纳入网络约束出清模型。

## 4.1 电能量和备用联合优化基本模型

设 $\mathcal N$、$\mathcal G$、$\mathcal L$ 和 $\mathcal A$ 分别为节点、常规机组、受监视线路及区域的集合；$\mathcal G_n$ 和 $\mathcal U_n$ 分别为接入节点 $n$ 的机组和数据中心。根据第2章式（1），数据中心功率由任务处理功率、迁移附加功率和基础功率组成。节点 $n$ 的总负荷表示为

$$
D_{n,t}(x)=D_{\mathrm{other},n,t}
+\sum_{u\in\mathcal U_n}\left[\alpha_{u,t}p_{u,t}(x)+P_{\mathrm{mig},u,t}(x)\right]
+\beta_{n,t},\qquad n\in\mathcal N.\tag{58}
$$

为与第2章的设施侧口径一致，样本 $e$、运行状态 $\sigma$ 下的单中心功率定义为

$$
P_{\mathrm{DC},u,t,e}(x^\sigma)
=\alpha_{u,t}p_{u,t,e}^{\sigma}+P_{\mathrm{mig},u,t}(x^\sigma)+\beta_{\mathrm{DC},u,t},
\qquad \sigma\in\{0,c\}.\tag{59}
$$

其中，$\beta_{\mathrm{DC},u,t}$ 为按既定计量边界分解的单中心固定功率（MW），$\beta_{n,t}=\sum_{u\in\mathcal U_n}\beta_{\mathrm{DC},u,t}$；第2章的 $\beta_{i,t}$ 按相同口径由区域内中心归集。两状态采用相同固定功率，因此功率差中该项抵消。逐样本节点负荷 $D_{n,t,e}(x^\sigma)$ 按式（58）将处理速率替换为 $p_{u,t,e}^{\sigma}$、迁移功率取相应状态 $P_{\mathrm{mig},u,t}(x^\sigma)$ 得到；未标样本索引的节点负荷为名义样本 $e=0$ 的负荷。$\mathcal U_n$ 与 $\mathcal G_n$ 按接入节点划分物理资源，$\mathcal N_a$ 为区域节点集合，$\mathcal G_a=\bigcup_{n\in\mathcal N_a}\mathcal G_n$；源端 $U_i$ 与目的端 $V_j$ 是相应区域的数据中心子集。

节点负荷由其他负荷、任务处理功率、迁移附加功率和数据中心基础功率组成。无数据中心的节点令 $\beta_{n,t}=0$；若基础功率已按节点统计，则不再按中心重复计入。

设 $x^0$ 为按既定基线规则确定的无跨中心迁移运行计划，$x^c$ 为联合出清选择的迁移调用计划。$P_{g,t}$ 为新能源预测出力和名义无迁移负荷下的机组计划出力，作为两种运行状态的共同基态；基态电能量出清采用 $x^0$；虚拟备用容量由 $x^0$ 与 $x^c$ 的功率差确定。考虑机组电能量费用、启动费用及各类备用采购费用，联合优化目标为

$$
\min\ C_{\mathrm{market}}=\sum_{t\in\mathcal T}\left\{
\sum_{g\in\mathcal G}\left[F_g(P_{g,t})+SU_{g,t}
+\left(\lambda_{g,t}^{+}r_{g,t}^{+}+\lambda_{g,t}^{-}r_{g,t}^{-}\right)\Delta t\right]
+\sum_{m\in\mathcal M}C_{m,t}^{\mathrm{bid}}\right\}.\tag{60}
$$

联合体调用费用 $C_{m,t}^{\mathrm{bid}}$ 由式（50）给出，已计入目的端机组配套正备用成本；$R_{\mathrm{gen},g,t}$ 不再作为直接出售的机组备用重复计费。各容量与报价乘以 $\Delta t$ 后形成以元计的备用采购费用。

$F_g(P_{g,t})$ 表示机组在时段 $t$ 内的电能量费用（元），采用凸二次函数或凸分段线性函数；若原始成本函数以元/h计，应先乘以 $\Delta t$ 后代入，式（60）不再重复乘以时段长度。启动费用 $SU_{g,t}$ 按每次启动计入。

在新能源预测功率 $\widehat W_{n,t}$ 下，系统功率平衡及机组容量约束分别为

$$
\sum_{g\in\mathcal G}P_{g,t}+\sum_{n\in\mathcal N}\widehat W_{n,t}
=\sum_{n\in\mathcal N}D_{n,t}(x^0),\tag{61}
$$

机组运行与基态网络约束依次为

$$
v_{g,t}P_g^{\min}\le P_{g,t}\le v_{g,t}P_g^{\max}.\tag{62}
$$

$$
P_{g,t}+r_{g,t}^{+}+R_{\mathrm{gen},g,t}\le v_{g,t}P_g^{\max}.\tag{63}
$$

$$
P_{g,t}-r_{g,t}^{-}\ge v_{g,t}P_g^{\min}.\tag{64}
$$

$$
0\le r_{g,t}^{+}\le\overline R_{g,t}^{+}.\tag{65}
$$

$$
0\le r_{g,t}^{-}\le\overline R_{g,t}^{-}.\tag{66}
$$

$$
R_{\mathrm{gen},g,t}\ge0.\tag{67}
$$

$$
r_{g,t}^{+}+R_{\mathrm{gen},g,t}\le RU_g\tau_{\mathrm{resp}}.\tag{68}
$$

$$
r_{g,t}^{-}\le RD_g\tau_{\mathrm{resp}}.\tag{69}
$$

$$
v_{g,t}-v_{g,t-1}=s_{g,t}^{\mathrm{on}}-s_{g,t}^{\mathrm{off}}.\tag{70}
$$

$$
s_{g,t}^{\mathrm{on}}+s_{g,t}^{\mathrm{off}}\le1.\tag{71}
$$

$$
v_{g,t},\ s_{g,t}^{\mathrm{on}},\ s_{g,t}^{\mathrm{off}}\in\{0,1\}.\tag{72}
$$

$$
\begin{aligned}P_{g,t}-P_{g,t-1}\le{}&v_{g,t-1}RU_g\Delta t\\&+(v_{g,t}-v_{g,t-1})P_g^{\min}+(1-v_{g,t})P_g^{\max}.\end{aligned}\tag{73}
$$

$$
\begin{aligned}P_{g,t-1}-P_{g,t}\le{}&v_{g,t}RD_g\Delta t\\&-(v_{g,t}-v_{g,t-1})P_g^{\min}+(1-v_{g,t-1})P_g^{\max}.\end{aligned}\tag{74}
$$

$$
\sum_{\tau=\max\{t_0,t-T_g^{\mathrm{on}}+1\}}^{t}s_{g,\tau}^{\mathrm{on}}\le v_{g,t}.\tag{75}
$$

$$
\sum_{\tau=\max\{t_0,t-T_g^{\mathrm{off}}+1\}}^{t}s_{g,\tau}^{\mathrm{off}}\le1-v_{g,t}.\tag{76}
$$

$$
SU_{g,t}=c_g^{\mathrm{on}}s_{g,t}^{\mathrm{on}}.\tag{77}
$$

$$
d_g^{\mathrm{init}}=\max\!\left\{v_{g,t_0-1}T_g^{\mathrm{on}}+(1-v_{g,t_0-1})T_g^{\mathrm{off}}-L_g^{\mathrm{init}},\ 0\right\}.\tag{78}
$$

$$
v_{g,t}=v_{g,t_0-1},\qquad t\in\mathcal T,\quad t_0\le t<t_0+d_g^{\mathrm{init}}.\tag{79}
$$

$$
I_{n,t}^{0}=\sum_{g\in\mathcal G_n}P_{g,t}
+\widehat W_{n,t}-D_{n,t}(x^0).\tag{80}
$$

$$
\underline F_l\le\sum_{n\in\mathcal N}G_{l,n}I_{n,t}^{0}
\le\overline F_l,\qquad l\in\mathcal L.\tag{81}
$$

$$
F_{\mathrm{sch},j_{\mathrm{tie}},t}
=\sum_{n\in\mathcal N}G_{\mathrm{tie},j_{\mathrm{tie}},n}I_{n,t}^{0},
\qquad j_{\mathrm{tie}}\in\mathcal J_{\mathrm{sch}}.\tag{82}
$$

$$
\underline F_{\mathrm{tie},j_{\mathrm{tie}}}\le F_{\mathrm{sch},j_{\mathrm{tie}},t}
\le\overline F_{\mathrm{tie},j_{\mathrm{tie}}},
\qquad j_{\mathrm{tie}}\in\mathcal J_{\mathrm{sch}}.\tag{83}
$$

式（62）给出机组基态出力范围。式（63）限制直接出售的正备用与目的端机组配套正备用共同占用的上调裕度。式（64）限制负备用的下调裕度。式（65）限制正备用的申报容量。式（66）限制负备用的申报容量。式（67）规定目的端配套正备用容量非负。式（68）限制正备用在响应时间内可达到的功率变化。式（69）限制负备用在响应时间内可达到的功率变化。式（70）描述机组启动与停机时的状态转换。式（71）禁止同一时段同时启动和停机。式（72）限定状态变量为二元变量。式（73）约束基态上爬坡。式（74）约束基态下爬坡。式（75）规定最短开机时间。式（76）规定最短停机时间。式（77）计算启动费用。式（78）计算调度开始时尚需保持初始状态的时段数。式（79）固定这些时段的状态。例如最短开机为 4 个时段、已连续开机 2 个时段时，机组还需保持开机 2 个时段。式（80）为节点净注入定义，式（81）为线路安全约束，式（82）为联络线潮流定义，式（83）为联络线安全约束。

初始状态 $v_{g,t_0-1}$ 和初始出力 $P_{g,t_0-1}$ 为已知参数；若最短开停机时间以小时给出，则除以 $\Delta t$ 并向上取整。线路与联络线的潮流限额均以 MW 计。式（61）保证节点净注入之和为零。

## 4.2 分区负荷备用约束

设 $D_{a,t}^{+}$ 和 $D_{a,t}^{-}$ 分别为区域 $a$ 的正、负负荷备用需求。数据中心下调负荷可提供正备用；本文所考虑的单向任务迁移不提供负备用。区域备用需求约束为

$$
\sum_{g\in\mathcal G_a}r_{g,t}^{+}
+\sum_{m\in\mathcal M_a}r_{m,t}
\ge D_{a,t}^{+},\qquad
\sum_{g\in\mathcal G_a}r_{g,t}^{-}\ge D_{a,t}^{-}.\tag{84}
$$

在第五章固定离散决策后的连续定价模型中，将式（84）分别写为 $D_{a,t}^{+}-\sum_{g\in\mathcal G_a}r_{g,t}^{+}-\sum_{m\in\mathcal M_a}r_{m,t}\le0$ 和 $D_{a,t}^{-}-\sum_{g\in\mathcal G_a}r_{g,t}^{-}\le0$，对应的非负拉格朗日乘子记为 $\rho_{a,t}^{+}$、$\rho_{a,t}^{-}$。分区正、负负荷备用出清价格定义为

$$
\lambda_{\mathrm{clear},a}^{+}(t)=\frac{\rho_{a,t}^{+}}{\Delta t},\qquad
\lambda_{\mathrm{clear},a}^{-}(t)=\frac{\rho_{a,t}^{-}}{\Delta t},\qquad
\rho_{a,t}^{+},\rho_{a,t}^{-}\ge0.\tag{85}
$$

市场采购目标以元计、需求以 MW 计，因此 $\rho_{a,t}^{\pm}$ 的单位为元/MW；除以 $\Delta t=0.25$ h 后，价格单位为元/MWh。该价格反映既定机组组合、新能源不确定集及安全要求下增加单位分区备用需求的边际采购成本。负备用价格仅用于常规机组负备用结算，虚拟备用仍仅参与正向负荷备用。不同区域的备用价格可因资源与网络约束而不同。

式中：$\mathcal M_a$ 为向区域 $a$ 提供虚拟备用的联合体集合。一个联合体由数据中心运营商与参与服务的火电机组运营商组成；同一数据中心运营商可拥有多个迁出和迁入中心，机组运营商可提供一台或多台机组。联合体中标容量由迁移完成时间、链路带宽、队列、任务截止时间、源端净负荷削减及目的端机组配套正备用共同决定。市场直接选择各主体申报的资源量，约束为

$$
\left\{\begin{aligned}
r_{m,t}&=\sum_{k\in\mathcal K_m}d_{m,k,t},\qquad
0\le d_{m,k,t}\le\overline d_{m,k,t},\\
0&\le\sum_{m:g\in G_j(m)}z_{m,g,\nu,t}\le\overline z_{g,\nu,t},\qquad
R_{\mathrm{gen},g,t}=\sum_{m:g\in G_j(m)}\sum_{\nu\in\mathcal N_g}z_{m,g,\nu,t},\\
r_{m,t}&\le R_{\mathrm{bid},m,t}^{i\leftarrow j}.
\end{aligned}\right.\tag{86}
$$

式中：$\mathcal K_m$ 是联合体 $m$ 的 DCO 报价档位集合，档位 $k$ 对应登记的物理路径 $(u_{m,k},v_{m,k})$ 与服务时段 $t_k$；$G_j(m)$ 是联合体 $m$ 可使用的目的端机组集合；$d_{m,k,t}$ 是第 $k$ 档中选的源端净备用量，$z_{m,g,\nu,t}$ 是机组 $g$ 原有档位 $\nu$ 中选的目的端配套正备用量，$R_{\mathrm{bid},m,t}^{i\leftarrow j}$ 是式（37）申报容量对联合体 $m$ 的记法。式（86）限制各自申报容量，并将同一机组服务所有联合体的配套正备用量合计，不规定联合体统一档位或排序；每个联合体所需配套正备用量由式（91）的自身新增负荷约束，并保留式（90）的区域总量检验。式（63）保证同一机组直接出售的备用与联合体配套正备用不重复占用物理裕度。

共享中心按事前登记的任务、基线和处理能力归属核算，以 $m=0$ 表示背景任务，$\mathcal M_0=\mathcal M\cup\{0\}$。各归属量之和须恢复物理总量，登记的处理能力合计不得超过中心上限：

$$
\begin{aligned}
p_{u,t,e}^{\sigma}&=\sum_{m\in\mathcal M_0}p_{m,u,t,e}^{\sigma},\qquad
0\le p_{m,u,t,e}^{\sigma}\le\overline p_{m,u,t},\qquad
\sum_{m\in\mathcal M_0}\overline p_{m,u,t}\le\overline p_{u,t},\\
\sum_{m\in\mathcal M_0}\beta_{m,u,t}&=\beta_{\mathrm{DC},u,t},\qquad
\sum_{m\in\mathcal M_0}P_{\mathrm{DC},m,u,t,e}(x^\sigma)
=P_{\mathrm{DC},u,t,e}(x^\sigma),\\
y_{u\to v,t}&=\sum_{m\in\mathcal M}y_{m,u\to v,t}.
\end{aligned}\tag{87}
$$

其中，$\overline p_{m,u,t}$、$\beta_{m,u,t}$ 为事前登记的处理能力和固定功率份额；各归属设施功率按式（59）、迁移数据量按式（6）采用相同关系计算，故归属数据量之和等于物理链路总数据量。处理量仅服务对应登记任务及迁入任务。背景任务不跨中心迁移，缺少对应资源的项取零。迁移额外能耗及截止损失的归属满足

$$
\begin{aligned}
E_{\mathrm{send},uv,t}&=\sum_{m\in\mathcal M}E_{\mathrm{send},m,uv,t},\qquad
E_{\mathrm{recv},uv,t}=\sum_{m\in\mathcal M}E_{\mathrm{recv},m,uv,t},\\
H_{u,t_D,e}(x^\sigma)&=\sum_{m\in\mathcal M_0}H_{m,u,t_D,e}(x^\sigma).
\end{aligned}\tag{88}
$$

各联合体归属迁移功率 $P_{\mathrm{mig},m,u,t}(x^\sigma)$ 按式（2）、（4）由其发送和接收额外能耗换算；式（5）及（40）约束物理链路总量和相应归属量。源端、目的端中心集合分别记为 $\mathcal U_m^{\mathrm{src}}\subseteq U_{i(m)}$、$\mathcal U_m^{\mathrm{dest}}\subseteq V_{j(m)}$，$i(m)$、$j(m)$ 为联合体服务的源端和目的端区域，$G_j(m)\subseteq G_{j(m)}$；集合可以共享中心或机组，但任务归属和能力不得重复。

为避免任务到达偏差导致备用容量不足，对任一任务样本 $e=0,\ldots,L$，有

$$
\begin{aligned}
r_{m,t}&\le\sum_{u\in\mathcal U_m^{\mathrm{src}}}\left[
P_{\mathrm{DC},m,u,t,e}(x^0)-P_{\mathrm{DC},m,u,t,e}(x^c)\right],\quad m\in\mathcal M_a,\ e=0,\ldots,L,\\
\sum_{m\in\mathcal M_a}r_{m,t}&\le\sum_{u\in\mathcal U_a}\left[
P_{\mathrm{DC},u,t,e}(x^0)-P_{\mathrm{DC},u,t,e}(x^c)\right],\quad e=0,\ldots,L.
\end{aligned}\tag{89}
$$

式中：$\mathcal U_m^{\mathrm{src}}$ 为联合体 $m$ 的迁出中心集合，$\mathcal U_a$ 为区域 $a$ 提供虚拟备用的数据中心集合，每个物理中心在后者中仅计入一次；$P_{\mathrm{DC},u,t,e}(x^0)$ 和 $P_{\mathrm{DC},u,t,e}(x^c)$ 分别为同一样本下中心 $u$ 的物理总功率；联合体自身交付按式（87）的归属功率差计量。式（89）同时限制各联合体及全区域中标量，防止共享数据中心的负荷削减被多个联合体重复计入。无迁移功率采用既定基线，预定迁移量在各样本下均受可用任务量约束。

迁移任务到达目的端区域后，其处理及接收恢复增加当地负荷。队列可能使迁入任务晚于到达时段处理，因此以各样本的实际功率差确定配套正备用需求。记该功率差为 $\Delta D_{j,t,e}^{\mathrm{dest}}$，则

$$
\left\{\begin{aligned}
\Delta D_{j,t,e}^{\mathrm{dest}}
&=\sum_{v\in V_j}\left[P_{\mathrm{DC},v,t,e}(x^c)-P_{\mathrm{DC},v,t,e}(x^0)\right],\\
R_{\mathrm{consume},e}^{j}(t)&\ge0,\qquad
R_{\mathrm{consume},e}^{j}(t)\ge\Delta D_{j,t,e}^{\mathrm{dest}},\\
R_{\mathrm{consume},e}^{j}(t)&\le\sum_{g\in G_j}R_{\mathrm{gen},g,t},\qquad e=0,\ldots,L.
\end{aligned}\right.\tag{90}
$$

$R_{\mathrm{consume},e}^{j}(t)$ 是目的端区域所需机组配套正备用容量的非负辅助量。该组线性约束使目的区域各联合体购买容量的合计至少覆盖区域正向负荷增量；当取最小可行值时，$R_{\mathrm{consume},e}^{j}(t)=[\Delta D_{j,t,e}^{\mathrm{dest}}]_+$。名义样本 $e=0$ 以式（90）的两状态区域功率差确定配套需求；式（30）是第二章的名义对应量。机组容量仍由式（63）及式（68）统一限制，$R_{\mathrm{gen},g,t}$ 的费用已进入式（50）的 GO 调用项，直接出售的 $r_{g,t}^{+}$ 按机组报价计费。不能在响应窗口内完成的迁移不计入即时备用。

各联合体分别购买目的端配套正备用，以覆盖自身任务安排引起的净负荷增量：

$$
\begin{aligned}
\Delta D_{m,t,e}^{\mathrm{dest}}
&=\sum_{v\in\mathcal U_m^{\mathrm{dest}}}
\left[P_{\mathrm{DC},m,v,t,e}(x^c)-P_{\mathrm{DC},m,v,t,e}(x^0)\right],\\
R_{\mathrm{consume},m,t,e}&\ge0,\qquad
R_{\mathrm{consume},m,t,e}\ge\Delta D_{m,t,e}^{\mathrm{dest}},\\
R_{\mathrm{consume},m,t,e}
&\le\sum_{g\in G_j(m)}\sum_{\nu\in\mathcal N_g}z_{m,g,\nu,t},
\qquad e=0,\ldots,L.
\end{aligned}\tag{91}
$$

式（91）按联合体分别匹配配套容量，负荷增量由调用计划与其既定无迁移基线比较得到。共享目的端中心的变化按已登记任务归属计算，式（90）仍检验区域物理净负荷增量；同一机组服务多个联合体的容量按式（86）合计。各联合体的配套采购费用与第3章 GO 成本贡献采用相同的 $z_{m,g,\nu,t}$，不以区域总采购量替代自身购买量。

## 4.3 应对新能源波动的负荷备用调整场景

设 $\omega_{n,t}$ 为节点 $n$ 的新能源预测误差，$\Omega_{a,t}$ 为区域 $a$ 的误差总量。参考蔡帜等（2023）的仿射调整方法，机组 $g$ 以系数 $\mu_{g,t}$ 分担所在区域的功率偏差，且满足

$$
\Omega_{a,t}=\sum_{n\in\mathcal N_a}\omega_{n,t},\qquad
\sum_{g\in\mathcal G_a}\mu_{g,t}=1,\qquad
0\le\mu_{g,t}\le v_{g,t}.\tag{92}
$$

本文采用可分离的仿射调整策略，同时表征任务到达偏差、迁移调用和新能源出力偏差对机组出力的影响。$\delta_{g,t,e}^{\sigma,\xi}$ 为给定任务样本和运行状态下、零新能源误差时相对于基态出力的调整量（MW），允许为正或负；$-\mu_{g,t}\Omega_{a(g),t}$ 为新能源预测误差引起的仿射响应。两项共同确定实际出力，适用于两类偏差同时出现的情形，不要求其按特定顺序实现。优化时调整基准与参与系数共同满足新能源鲁棒约束；方案确定后，新能源误差的变化通过仿射响应项体现。

对任务到达样本 $e$，令 $\sigma=0$ 表示无迁移基线，$\sigma=c$ 表示迁移调用状态，$a(g)$ 为机组 $g$ 所属区域。两状态使用相同的基态出力 $P_{g,t}$、新能源分担系数 $\mu_{g,t}$ 和新能源误差 $\omega$。运行状态标记 $\sigma$ 用于区分两个反事实计划，不表示不确定性揭示的先后阶段。无迁移状态只能调用直接购入的正备用；迁移调用状态还可使用联合体购买的目的端配套正备用容量。机组实际出力、调用限值和跨时段爬坡约束合写为

$$
\left\{\begin{aligned}
P_{g,t,e}^{\sigma}(\omega)
&=P_{g,t}+\delta_{g,t,e}^{\sigma,\xi}-\mu_{g,t}\Omega_{a(g),t},\\
-r_{g,t}^{-}&\le\delta_{g,t,e}^{\sigma,\xi}-\mu_{g,t}\Omega_{a(g),t}
\le r_{g,t}^{+}+\mathbf 1_{\{\sigma=c\}}R_{\mathrm{gen},g,t},\\
v_{g,t}P_g^{\min}&\le P_{g,t,e}^{\sigma}(\omega)\le v_{g,t}P_g^{\max},\\
P_{g,t,e}^{\sigma}(\omega)-P_{g,t-1,e}^{\sigma}(\omega)
&\le v_{g,t-1}RU_g\Delta t+(v_{g,t}-v_{g,t-1})P_g^{\min}
+(1-v_{g,t})P_g^{\max},\\
P_{g,t-1,e}^{\sigma}(\omega)-P_{g,t,e}^{\sigma}(\omega)
&\le v_{g,t}RD_g\Delta t-(v_{g,t}-v_{g,t-1})P_g^{\min}
+(1-v_{g,t-1})P_g^{\max}.
\end{aligned}\right.\quad \sigma\in\{0,c\},\quad\boldsymbol\omega\in\mathcal W.\tag{93}
$$

式（93）同时限制新能源波动和迁移调用下的机组出力；开停机转换沿用式（70）—（72）的状态变量。两状态的功率平衡及线路安全约束为

$$
\sum_{g\in\mathcal G}P_{g,t,e}^{\sigma}(\omega)
+\sum_{n\in\mathcal N}(\widehat W_{n,t}+\omega_{n,t})
=\sum_{n\in\mathcal N}D_{n,t,e}(x^{\sigma}),\quad \sigma\in\{0,c\}.\tag{94}
$$

$$
\underline F_l\le
\sum_{n\in\mathcal N}G_{l,n}\left[
\sum_{g\in\mathcal G_n}P_{g,t,e}^{\sigma}(\omega)
+\widehat W_{n,t}+\omega_{n,t}-D_{n,t,e}(x^{\sigma})
\right]\le\overline F_l,
\quad l\in\mathcal L,\ \sigma\in\{0,c\}.\tag{95}
$$

$$
F_{\mathrm{tie},j_{\mathrm{tie}},t,e}^{\sigma}(\omega)
=\sum_{n\in\mathcal N}G_{\mathrm{tie},j_{\mathrm{tie}},n}\left[
\sum_{g\in\mathcal G_n}P_{g,t,e}^{\sigma}(\omega)
+\widehat W_{n,t}+\omega_{n,t}-D_{n,t,e}(x^\sigma)
\right],\quad j_{\mathrm{tie}}\in\mathcal J_{\mathrm{sch}},\ \sigma\in\{0,c\}.\tag{96}
$$

$$
\underline F_{\mathrm{tie},j_{\mathrm{tie}}}
\le F_{\mathrm{tie},j_{\mathrm{tie}},t,e}^{\sigma}(\omega)
\le\overline F_{\mathrm{tie},j_{\mathrm{tie}}},
\quad j_{\mathrm{tie}}\in\mathcal J_{\mathrm{sch}},\ \sigma\in\{0,c\},\ e=0,\ldots,L,
\ \boldsymbol\omega\in\mathcal W.\tag{97}
$$

式中，$D_{n,t,e}(x^{\sigma})$ 包括样本 $e$ 下的任务处理功率和迁移额外功率。式（94）为两状态功率平衡约束，式（95）为调用后线路安全约束，式（96）为联络线实际潮流定义，式（97）为联络线安全约束；两种安全约束均对每个任务样本及允许的新能源误差成立。机组可根据新能源误差调整出力；跨中心任务迁移须提前完成，不作为即时自动发电控制资源。

## 4.4 应对输电阻塞的负荷备用调整场景

输电阻塞不改变网络拓扑，因此基态与调用态采用相同的功率转移分布因子。对于同一任务到达样本，以 $x^0$ 表示无跨中心迁移的可行运行计划，以 $x^c$ 表示调用已准备的任务迁移及目的端机组配套正备用的运行计划。节点净注入和机组出力在两状态之间的变化为

$$
\left\{\begin{aligned}
\Delta I_{\mathrm{DC},n,t,e}
&=-\sum_{u\in\mathcal U_n}\left[P_{\mathrm{DC},u,t,e}(x^c)
-P_{\mathrm{DC},u,t,e}(x^0)\right],\\
\Delta P_{g,t,e}^{c}
&=P_{g,t,e}^{c}(\omega)-P_{g,t,e}^{0}(\omega)
=\delta_{g,t,e}^{c,\xi}-\delta_{g,t,e}^{0,\xi}.
\end{aligned}\right.\tag{98}
$$

迁出节点的注入增量由任务处理负荷下降及发送设备附加功率共同决定；迁入节点还需计入处理和接收恢复功率。第二个等号要求两状态采用相同的 $P_{g,t}$、$\mu_{g,t}$ 和 $\omega$。两组 $\delta$ 均由式（93）—（95）及相应任务约束决定。对忽略网损的直流潮流模型，调用增量平衡及线路限额为

$$
\sum_{n\in\mathcal N}\left[
\Delta I_{\mathrm{DC},n,t,e}
+\sum_{g\in\mathcal G_n}\Delta P_{g,t,e}^{c}
\right]=0.\tag{99}
$$

$$
\underline F_l\le F_{l,t,e}^{0}(\omega)
+\sum_{n\in\mathcal N}G_{l,n}\left[
\Delta I_{\mathrm{DC},n,t,e}
+\sum_{g\in\mathcal G_n}\Delta P_{g,t,e}^{c}
\right]\le\overline F_l.\tag{100}
$$

式中，$F_{l,t,e}^{0}(\omega)$ 为同一任务样本与新能源误差下的无迁移参考潮流。式（99）由两状态的式（94）相减得到，不表示任务迁移与新能源波动分时发生。联络线在无迁移及迁移调用状态下均满足式（97）。无迁移参考须为预调度后的可行状态；迁移调用还须满足式（9）和式（22）的到达时段及名义截止约束。若计及网损，式（99）的右端应改为两状态网损之差，线路模型也需相应扩展。

# 5 鲁棒方法转化与求解流程

## 5.1 新能源不确定集与任务样本

采用箱式集合表示新能源出力预测误差：

$$
W_{\mathrm{actual},n,t}=\widehat W_{n,t}+\omega_{n,t},\qquad
\boldsymbol\omega_t\in\mathcal W_t
=\prod_{n\in\mathcal N_{\mathrm{RE}}}
[\underline\omega_{n,t},\overline\omega_{n,t}],\qquad
\mathcal W=\prod_{t\in\mathcal T}\mathcal W_t.\tag{101}
$$

截止损失的 CVaR 建模参考 Han 等（2026），损失量由式（21）确定。

式中，$\mathcal N_{\mathrm{RE}}$ 为新能源接入节点集合；非新能源节点的 $\widehat W_{n,t}$、$\omega_{n,t}$ 及误差上下界均取零。$\omega$ 及其上下界的单位均为 MW。任务到达误差另以样本 $\xi_e$ 表示，$e=1,\ldots,L$；一个任务样本 $\xi_e=(\xi_{u,t,e})_{u,t}$ 是覆盖各中心和调度时段的一组可能到达误差轨迹，样本编号不代表实际发生顺序。样本用于近似任务损失分布，运行时只能观察已经到达的任务信息。整体截止未完成量记为 $H_e=\sum_{u\in U}H_{u,t_D,e}(x^c)$，以任务为单位，并按截止损失的 CVaR 模型计算，调用与无迁移状态的损失不相加。对每个任务样本，电网约束均须在新能源箱式集合内成立，无须设定两类误差的联合概率分布。

## 5.2 备用调用与网络约束的鲁棒对应式

记区域新能源误差的上下界为 $\underline\Omega_{a,t}=\sum_{n\in\mathcal N_a\cap\mathcal N_{\mathrm{RE}}}\underline\omega_{n,t}$ 和 $\overline\Omega_{a,t}=\sum_{n\in\mathcal N_a\cap\mathcal N_{\mathrm{RE}}}\overline\omega_{n,t}$。由于 $\mu_{g,t}\ge0$，式（93）的备用调用和跨时段爬坡约束对式（101）的箱式集合内所有误差成立，当且仅当

$$
\left\{\begin{aligned}
\delta_{g,t,e}^{\sigma,\xi}-\mu_{g,t}\underline\Omega_{a(g),t}
&\le r_{g,t}^{+}+\mathbf 1_{\{\sigma=c\}}R_{\mathrm{gen},g,t},\\
\delta_{g,t,e}^{\sigma,\xi}-\mu_{g,t}\overline\Omega_{a(g),t}
&\ge-r_{g,t}^{-},\\
P_{g,t}-P_{g,t-1}+\delta_{g,t,e}^{\sigma,\xi}-\delta_{g,t-1,e}^{\sigma,\xi}
-\mu_{g,t}\underline\Omega_{a(g),t}
+\mu_{g,t-1}\overline\Omega_{a(g),t-1}
&\le v_{g,t-1}RU_g\Delta t+(v_{g,t}-v_{g,t-1})P_g^{\min}
+(1-v_{g,t})P_g^{\max},\\
P_{g,t-1}-P_{g,t}+\delta_{g,t-1,e}^{\sigma,\xi}-\delta_{g,t,e}^{\sigma,\xi}
-\mu_{g,t-1}\underline\Omega_{a(g),t-1}
+\mu_{g,t}\overline\Omega_{a(g),t}
&\le v_{g,t}RD_g\Delta t-(v_{g,t}-v_{g,t-1})P_g^{\min}
+(1-v_{g,t-1})P_g^{\max}.
\end{aligned}\right.\quad \sigma\in\{0,c\}.\tag{102}
$$

式（102）前两行以区域误差端点检验备用调用量，后两行按相邻时段误差的最不利组合检验机组爬坡。初始时段以前的出力为已知值，并约定相应 $\delta$ 和 $\Omega$ 为零。由于式（92）规定各区域的参与系数之和为 1，式（94）中的新能源误差与机组仿射调整在功率平衡中相互抵消，因而其确定性部分只需在零误差处校验。令 $n(g)$ 为机组 $g$ 的接入节点，$a(n)$ 为节点 $n$ 所属区域。线路灵敏度、无预测误差时的参考潮流及实际潮流合写为

$$
\left\{\begin{aligned}
A_{l,n,t}
&=G_{l,n}-\sum_{g\in\mathcal G_{a(n)}}G_{l,n(g)}\mu_{g,t},
\qquad n\in\mathcal N_{\mathrm{RE}},\\
F_{l,t,e}^{\xi,\sigma}
&=\sum_{n\in\mathcal N}G_{l,n}\left[
\sum_{g\in\mathcal G_n}(P_{g,t}+\delta_{g,t,e}^{\sigma,\xi})
+\widehat W_{n,t}-D_{n,t,e}(x^\sigma)\right],\\
F_{l,t,e}^{\sigma}(\omega)
&=F_{l,t,e}^{\xi,\sigma}
+\sum_{n\in\mathcal N_{\mathrm{RE}}}A_{l,n,t}\omega_{n,t}.
\end{aligned}\right.\quad l\in\mathcal L,\ \sigma\in\{0,c\}.\tag{103}
$$

式中，$A_{l,n,t}$ 的第一项表示新能源在节点 $n$ 增加 1 MW 注入的直接潮流影响，第二项表示同一区域机组按参与系数降低出力的影响。式（95）对所有 $\boldsymbol\omega_t\in\mathcal W_t$ 成立的线路上、下限条件分别为

$$
F_{l,t,e}^{\xi,\sigma}
+\sum_{n\in\mathcal N_{\mathrm{RE}}}\max\{A_{l,n,t}\underline\omega_{n,t},
A_{l,n,t}\overline\omega_{n,t}\}
\le\overline F_l,\quad \sigma\in\{0,c\},\tag{104}
$$

$$
F_{l,t,e}^{\xi,\sigma}
+\sum_{n\in\mathcal N_{\mathrm{RE}}}\min\{A_{l,n,t}\underline\omega_{n,t},
A_{l,n,t}\overline\omega_{n,t}\}
\ge\underline F_l,\quad \sigma\in\{0,c\}.\tag{105}
$$

联络线的净潮流灵敏度、零误差参考潮流和实际潮流定义为

$$
\left\{\begin{aligned}
A_{\mathrm{tie},j_{\mathrm{tie}},n,t}
&=G_{\mathrm{tie},j_{\mathrm{tie}},n}
-\sum_{g\in\mathcal G_{a(n)}}G_{\mathrm{tie},j_{\mathrm{tie}},n(g)}\mu_{g,t},
\quad n\in\mathcal N_{\mathrm{RE}},\\
F_{\mathrm{tie},j_{\mathrm{tie}},t,e}^{\xi,\sigma}
&=\sum_{n\in\mathcal N}G_{\mathrm{tie},j_{\mathrm{tie}},n}
\left[\sum_{g\in\mathcal G_n}(P_{g,t}+\delta_{g,t,e}^{\sigma,\xi})
+\widehat W_{n,t}-D_{n,t,e}(x^\sigma)\right],\\
F_{\mathrm{tie},j_{\mathrm{tie}},t,e}^{\sigma}(\omega)
&=F_{\mathrm{tie},j_{\mathrm{tie}},t,e}^{\xi,\sigma}
+\sum_{n\in\mathcal N_{\mathrm{RE}}}A_{\mathrm{tie},j_{\mathrm{tie}},n,t}\omega_{n,t}.
\end{aligned}\right.\quad j_{\mathrm{tie}}\in\mathcal J_{\mathrm{sch}},\ \sigma\in\{0,c\},\ e=0,\ldots,L.\tag{106}
$$

箱式误差下，联络线潮流的上限与下限约束分别为

$$
F_{\mathrm{tie},j_{\mathrm{tie}},t,e}^{\xi,\sigma}
+\sum_{n\in\mathcal N_{\mathrm{RE}}}
\max\{A_{\mathrm{tie},j_{\mathrm{tie}},n,t}\underline\omega_{n,t},
A_{\mathrm{tie},j_{\mathrm{tie}},n,t}\overline\omega_{n,t}\}
\le\overline F_{\mathrm{tie},j_{\mathrm{tie}}},\quad j_{\mathrm{tie}}\in\mathcal J_{\mathrm{sch}},\ \sigma\in\{0,c\},\ e=0,\ldots,L.\tag{107}
$$

$$
F_{\mathrm{tie},j_{\mathrm{tie}},t,e}^{\xi,\sigma}
+\sum_{n\in\mathcal N_{\mathrm{RE}}}
\min\{A_{\mathrm{tie},j_{\mathrm{tie}},n,t}\underline\omega_{n,t},
A_{\mathrm{tie},j_{\mathrm{tie}},n,t}\overline\omega_{n,t}\}
\ge\underline F_{\mathrm{tie},j_{\mathrm{tie}}},\quad j_{\mathrm{tie}}\in\mathcal J_{\mathrm{sch}},\ \sigma\in\{0,c\},\ e=0,\ldots,L.\tag{108}
$$

式（106）定义联络线的净潮流灵敏度、参考潮流和实际潮流，式（107）—（108）对两个任务运行状态分别检验联络线安全约束。实施时对各项最大值、最小值引入线性辅助变量；若 $\mu_{g,t}$ 为决策变量，$A_{l,n,t}$ 与 $A_{\mathrm{tie},j_{\mathrm{tie}},n,t}$ 对它保持仿射关系。式（100）的调用态增量潮流与式（104）—（105）、（107）—（108）使用同一个任务样本、同一个新能源误差及相同的网络参数。

## 5.3 多割 Benders 联合求解

申报前以第3章的可行计划序列评价成本，固定各档报价、容量上限及其对应路径和服务时段；联合出清再选择实际中标档位、迁移量和到达时段。实际迁移计划是各任务样本共用的事前决策，处理安排与机组调整按已观察到的信息执行。令 $h_t(e)$ 表示样本 $e$ 截至时段 $t$ 已观察到的任务到达历史；时段 $t$ 开始处理前，当前到达量可被观察，未来时段的到达量尚不可知。主问题的共同决策 $X$ 包括机组启停、基态出力、备用中标容量、参与系数、迁移方案，以及按历史 $h$ 索引的处理量 $\bar p_{u,t,h}^{c}$ 和机组调整基准 $\bar\delta_{g,t,h}^{\sigma,\xi}$。当 $h_t(e)=h_t(e')$ 时，样本 $e$ 与 $e'$ 共用同一个 $\bar p_{u,t,h}^{c}$；实际到达量不同后，后续处理量可以不同。机组调整基准同样满足非预见性：

$$
\delta_{g,t,e}^{\sigma,\xi}
=\bar\delta_{g,t,h_t(e)}^{\sigma,\xi},
\qquad
h_t(e)=h_t(e')
\ \Longrightarrow\
\delta_{g,t,e}^{\sigma,\xi}=\delta_{g,t,e'}^{\sigma,\xi}.
\tag{109}
$$

其中，$\bar\delta$ 允许为负，新能源误差仍由式（93）的仿射项响应。迁移量在每个样本下均不得超过当时可用的任务量。

设 $q_e$ 为样本 $e$ 的截止损失下界，$\eta$ 为 VaR 分位阈值，$z_e$ 为非负超额损失。令 $\mathcal C_{\mathrm{opt},e}$、$\mathcal C_{\mathrm{fea},e}$ 分别为已生成的最优性割与可行性割集合。主问题写为

$$
\begin{aligned}
(\mathrm{MP})\quad\min_{X,\eta,\boldsymbol z,\boldsymbol q}\quad
&C_{\mathrm{market}}(X)\quad\text{见式（60）}\\
\mathrm{s.t.}\quad
&X\text{ 满足式（5）、（9）、（26）、（37）、（61）—（86）、（87）—（88）、（92）、（109）的共同决策约束},\\
&z_e\ge q_e-\eta,\quad z_e\ge0,\quad q_e\ge0,\quad e=1,\ldots,L,\\
&\eta+\frac{1}{(1-\theta)L}\sum_{e=1}^{L}z_e\le\psi,\\
&q_e\ge\pi_{e,j_{\mathrm{cut}}}^{\mathsf T}(b_e-T_eX),\quad j_{\mathrm{cut}}\in\mathcal C_{\mathrm{opt},e},\\
&\rho_{e,j_{\mathrm{cut}}}^{\mathsf T}(b_e-T_eX)\le0,\quad j_{\mathrm{cut}}\in\mathcal C_{\mathrm{fea},e}.
\end{aligned}\tag{110}
$$

式（89）中的逐样本可兑现容量由子问题校验。主问题固定迁移方案，并为每一种已观察到的历史确定相应处理量；同一历史下不因样本编号不同而改变处理量。$q_e$ 经迭代生成的割形成样本损失 $H_e$ 的下界。全部必要的割生成后，$q_e\ge H_e$，且不改变可行性时可取 $q_e=H_e$。$\psi$ 的单位为任务。

给定 $X$，样本 $e$ 的子问题覆盖全部调度时段，以截止未完成任务量为目标：

$$
\begin{aligned}
(\mathrm{SP}_e)\quad Q_e(X)=\min_{Y_e}\quad
&H_e=\sum_{u\in U}H_{u,t_D,e}(x^c)\\
\mathrm{s.t.}\quad
&\text{式（12）—（23）的队列、任务守恒与处理上限约束},\\
&\text{式（9）、（26）、（33）—（36）及（40）的迁移、处理与能耗约束},\\
&\text{式（59）、（87）—（88）、（89）—（90）、（91）、（93）—（100）的两状态负荷与网络约束},\\
&\text{式（102）、（104）—（105）、（107）—（108）的新能源鲁棒对应式},\\
&p_{u,t,e}^{0}=\bar p_{u,t,h_t(e)}^{0},\qquad
p_{u,t,e}^{c}=\bar p_{u,t,h_t(e)}^{c},\\
&\delta_{g,t,e}^{\sigma,\xi}=\bar\delta_{g,t,h_t(e)}^{\sigma,\xi},\qquad\sigma\in\{0,c\},\\
&\text{对给定样本 }e\text{ 检验相应的两状态队列与网络可行性}.
\end{aligned}\tag{111}
$$

$Y_e$ 包含各样本的连续处理量副本、队列余量、机组调整量及损失变量 $H_e$。无迁移处理量 $\bar p_{u,t,h}^{0}$ 由既定、仅使用已观察信息的基线规则确定，不作为提高备用容量的自由决策。迁移调用处理量在主问题中按历史索引选定，子问题中的处理量副本须等于对应的 $\bar p_{u,t,h}^{c}$。机组调整量副本等于主问题按历史确定的调整基准。无迁移状态的迁移量为零，调用状态使用主问题给定的迁移方案；两状态分别维护队列、在途量和截止损失，并执行式（20）的任务守恒。第五章的总体风险仅使用调用状态损失 $H_e$，不叠加无迁移状态损失。名义样本 $e=0$ 单独按式（22）检验两状态的截止要求，不计入 $e=1,\ldots,L$ 的 CVaR 等权样本。风险损失与网络节点负荷由同一样本的处理安排计算。

固定 $X$ 后，子问题检验共同计划在样本 $e$ 下的队列与网络可行性，并计算调用计划的截止未完成任务量；处理量和机组调整基准均由主问题按历史确定，子问题不独立重选。为构造 Benders 割，将允许为负的调整量表示为两个非负变量之差：

$$
\delta_{g,t,e}^{\sigma,\xi}
=\delta_{g,t,e}^{\sigma,\xi,+}-\delta_{g,t,e}^{\sigma,\xi,-},
\qquad \delta_{g,t,e}^{\sigma,\xi,+},\delta_{g,t,e}^{\sigma,\xi,-}\ge0.
\tag{112}
$$

所有物理关系与副本等式均使用两部分之差，不施加互斥或互补约束。其他有符号的子问题分量采用相同转换，得到非负变量向量 $\widetilde Y_e$，标准形式为

$$
\begin{aligned}
Q_e(X)=\min_{\widetilde Y_e}\quad &\widetilde c_e^{\mathsf T}\widetilde Y_e\\
\mathrm{s.t.}\quad &\widetilde W_e\widetilde Y_e\ge b_e-T_eX,\\
&\widetilde Y_e\ge0.
\end{aligned}\tag{113}
$$

其中，$\widetilde W_e$、$T_e$ 分别为转换后连续变量与共同决策的约束系数矩阵，$b_e$ 为包含样本任务到达量的已知右端向量，等式以两个相反方向的不等式表示。原自由变量的系数列 $w_\delta$ 和目标系数 $c_\delta$ 分别转换为 $w_\delta,-w_\delta$ 与 $c_\delta,-c_\delta$，因此净调整量与子问题最优值保持等价。截止损失目标中机组调整量的直接系数为零。

转换后的对偶可行域为 $\pi\ge0$、$\widetilde W_e^{\mathsf T}\pi\le\widetilde c_e$。正、负两列对应的不等式合为 $w_\delta^{\mathsf T}\pi=c_\delta$，恢复原自由变量对应的对偶等式。

求解子问题后，利用式（113）的对偶最优解 $\pi_{e,j_{\mathrm{cut}}}$ 生成损失下界约束；若式（113）不可行，则利用其对偶极射线 $\rho_{e,j_{\mathrm{cut}}}$ 生成可行性约束：

$$
q_e\ge\pi_{e,j_{\mathrm{cut}}}^{\mathsf T}(b_e-T_eX),\qquad
\rho_{e,j_{\mathrm{cut}}}^{\mathsf T}(b_e-T_eX)\le0.\tag{114}
$$

交替求解主问题与各样本子问题，直至采购目标的上下界之差达到设定容差。该多割 Benders 方法参考 [Laporte 与 Louveaux（1993）](#ref-laporte1993) 及 [Noyan（2012）](#ref-noyan2012)，并结合跨时段队列和 CVaR 约束进行调整。

**联合 SCED 定价。** 联合优化收敛后，固定机组启停、迁移到达时段及其他离散选择，组成向量 $\boldsymbol b^{*}$；将其余连续决策记为 $\boldsymbol y$。定价沿用原申报信息、无迁移基线、任务样本和新能源不确定集，在相同安全要求下重新优化连续调度变量：

$$
\begin{aligned}
(\mathrm{SCED})\quad V(\boldsymbol D;\boldsymbol b^{*})
=\min_{\boldsymbol y}\quad&C_{\mathrm{market}}(\boldsymbol y;\boldsymbol b^{*})\\
\mathrm{s.t.}\quad&(\boldsymbol y,\boldsymbol b^{*})\in\mathcal F_{\mathrm{joint}}(\boldsymbol D).
\end{aligned}\tag{115}
$$

式中，$\boldsymbol D$ 为各区域、各时段正负备用需求的集合，$V$ 为固定离散决策后的最优采购费用（元）；$\mathcal F_{\mathrm{joint}}$ 表示原联合模型的完整可行域，包括机组容量与跨时段约束、分区备用需求、源端净负荷削减与目的端配套容量匹配、通信与迁移能耗、任务队列、联合体资源归属、处理量与机组调整的非预见性、调用状态的 CVaR 约束，以及新能源备用调用和网络约束的鲁棒对应式。$\boldsymbol y$ 包含连续出力、备用中标容量、迁移量、任务处理量、参与系数、按历史确定的机组调整基准及相关辅助变量，不将原解中的连续中标量一并固定。迁移量重新优化时仍须满足既定到达时段所对应的传输时间区间，不能因固定时段而放松通信约束。

定价模型中的机组调整量保留其有符号变量域；若求解器采用非负标准形式，可按式（112）等价转换，不改变固定可行域下的最优费用及有效备用需求对偶价格集合。固定全部离散选择后，队列及功率关系为线性关系；新能源箱式集合的端点为给定参数，鲁棒约束中的最大值、最小值采用第五章的线性辅助变量表示，CVaR 采用线性形式。结合凸电能量费用与给定量价档位，式（115）构成连续凸定价模型。启动费用在该阶段为常数，不影响边际价格。定价保留原新能源鲁棒约束，以保证重新配置的出力、备用和迁移计划仍满足原安全要求；该环节用于联合出清定价，不引入基于最新新能源实测出力的实时再调度。

求解式（115）后，从分区备用需求约束提取最优乘子，并按式（85）形成结算价格。实施时可在固定离散决策后求解包含全部任务样本和鲁棒对应式的完整连续模型；原混合整数主问题的松弛对偶值，以及式（114）中用于生成任务损失割的 $\pi_{e,j_{\mathrm{cut}}}$、$\rho_{e,j_{\mathrm{cut}}}$，均不直接作为备用价格。若原联合模型已达到全局最优，定价模型的最优费用应与其一致，但存在多重最优解时连续资源配置可不同。

在单区域、可分割报价档位且无其他耦合约束的情形下，价格可与边际中标档位报价一致；容量、爬坡、网络或跨时段约束生效时，不能仅按最高中标报价确定价格。后续数值实现应在其他输入和离散决策固定时，小幅增加 $D_{a,t}^{+}$，检验最优费用增量是否在局部可微区间内近似等于 $\rho_{a,t}^{+}\Delta D_{a,t}^{+}$；档位交界或退化点可能存在多个有效对偶价格，应报告所采用的取值。所得价格反映既定组合下的边际采购成本，不保证启动费用及其他固定费用全部回收。

# 6. 仿真分析

## 6.1 仿真场景设置

本章既有价格采用原确定性档位出清口径，尚未通过新增的联合 SCED 定价模型重新计算。后续算例须在保留新能源鲁棒约束的条件下，固定联合优化获得的离散决策，重新计算分区备用价格及相应结算收入。

以下场景、图表和数值结论均保留为原确定性模型及原“主体排序—断点合并—联合体曲线”报价算法的基线结果。它们尚未用于验证第3章修订后的产品准入、独立申报、联合出清及边际价结算与分摊机制，也未验证新增的队列、迁移完成时间、截止时间和 CVaR 约束。原算例的成本、收益数值按原计算口径保留，不因本文明确采用 15 min 交易时段而直接乘以 $\Delta t=0.25$ h 或重解释为新机制下的结算结果。式（89）及第5章鲁棒约束只检验建模样本和新能源误差范围内的可行性；本节未模拟样本外交付偏差、实际计量、负荷恢复或第3.3节拟议的事后扣减。新增约束可能降低可行备用容量并提高报价，但具体变化幅度须在补充任务数据量、距离、带宽、截止时间、计量数据、不确定性样本、$\theta$ 和 $\kappa_t$ 后重新计算。

为便于比较不同市场参与结构对出清结果的影响，三个仿真场景的配置差异汇总于表1。其中，场景1仅考虑传统备用资源；场景2引入一个跨区域虚拟备用联合体CRVRC-1；场景3在保持CRVRC-1配置不变的基础上，进一步引入CRVRC-2和CRVRC-3，并扩展传统备用供应商S1的报价容量。三个场景的备用需求均设为100 MW，涉及虚拟备用联合体的场景中，利润系数$\lambda_{\mathrm{profit}}^k(t)$均取0.5。各场景的逐项参数见表2—表14。

**表 1. 三个仿真场景的配置对比**

| 对比项目                                         | 场景1：传统备用基准场景                                  | 场景2：单联合体场景                                                                                                                   | 场景3：多联合体场景                                             |
| ------------------------------------------------ | -------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------- |
| 场景目的                                         | 建立仅由传统备用资源参与的基准场景                       | 评估引入单个虚拟备用联合体后的市场影响                                                                                                | 评估多个虚拟备用联合体竞争产生的市场影响                        |
| 市场参与者                                       | 传统供应商S1、S2                                         | CRVRC-1、传统供应商S1                                                                                                                 | CRVRC-1、CRVRC-2、CRVRC-3、传统供应商S1                         |
| CRVRC数量                                        | 0                                                        | 1                                                                                                                                     | 3                                                               |
| 数据中心运营商配置                               | 无                                                       | DCO-1：4个数据中心节点、4条任务迁移路径                                                                                               | DCO-1、DCO-2、DCO-3：共12个数据中心节点、12条任务迁移路径       |
| 发电运营商配置                                   | 无                                                       | GO-$j$-1：2台机组、5档报价，机组备用容量合计75 MW | GO-$j$-1、GO-$j$-2、GO-$j$-3：共7台机组、17档报价，机组备用容量合计289 MW |                                                                 |
| 传统备用配置                                     | S1：2台机组、5档报价、75 MW；S2：2台机组、5档报价、90 MW | S1：2台机组、5档报价、75 MW                                                                                                           | S1：3台机组、8档报价、125 MW                                    |
| 传统备用报价范围                                 | S1：48–60元/MWh；S2：62–80元/MWh                       | S1：48–60元/MWh                                                                                                                      | S1：48–75元/MWh                                                |
| 备用需求                                         | 100 MW                                                   | 100 MW                                                                                                                                | 100 MW                                                          |
| 联合体利润系数$\lambda_{\mathrm{profit}}^k(t)$ | 不适用                                                   | 0.5                                                                                                                                   | 0.5                                                             |
| 相对前一场景的主要变化                           | 基准场景                                                 | 移除S2，引入CRVRC-1；S1配置与场景1相同                                                                                                | 保持CRVRC-1不变，新增CRVRC-2和CRVRC-3；S1由2台机组扩展至3台机组 |

## 6.2 仿真分析

### 6.2.1 场景1：基准场景市场出清结果

**表 2. 场景1中供应商S1的参数**

| 机组  | 档位 | $\boldsymbol{\Delta R_g^n}$（MW） | $\boldsymbol{\lambda_g^n}$（$\mathrm{CNY/MWh}$） |
| ----- | ---- | ----------------------------------- | ---------------------------------------------------- |
| G1--1 | 1    | 15                                  | 48                                                   |
| G1--1 | 2    | 15                                  | 52                                                   |
| G1--1 | 3    | 10                                  | 58                                                   |
| G1--2 | 1    | 20                                  | 54                                                   |
| G1--2 | 2    | 15                                  | 60                                                   |

**表 3. 场景1中供应商S2的参数**

| 机组  | 档位 | $\boldsymbol{\Delta R_g^n}$（MW） | $\boldsymbol{\lambda_g^n}$（$\mathrm{CNY/MWh}$） |
| ----- | ---- | ----------------------------------- | ---------------------------------------------------- |
| G2--1 | 1    | 20                                  | 62                                                   |
| G2--1 | 2    | 20                                  | 68                                                   |
| G2--1 | 3    | 15                                  | 75                                                   |
| G2--2 | 1    | 15                                  | 72                                                   |
| G2--2 | 2    | 20                                  | 80                                                   |

![图 2：传统备用供应曲线](Figures/revised/figure-2.png)

![图 3：场景1市场出清结果：（a）各供应商的中标备用容量；（b）各供应商的成本与收益](Figures/revised/figure-3.png)

![图 4：场景1成本与收益分析：（a）供应商成本构成；（b）系统总成本与总收益](Figures/revised/figure-4.png)

如图2所示，场景1的备用需求为100 MW，市场出清价格为68元/MWh。如图3（a）所示，供应商S1的机组G1---1和G1---2分别中标40 MW和35 MW，S1合计中标75 MW，占总备用需求的75%；供应商S2的机组G2---1中标25 MW，占总备用需求的25%。如图3（b）所示，S1和S2的成本分别为4060元和1580元，收益分别为5100元和1700元。如图4（a）所示，S1和S2的成本分别占供应商总成本的72.0%和28.0%。如图4（b）所示，系统总成本为5640元，按统一出清价格计算的供应商总收益为6800元。本文此处及后续所述成本均指成本报价。该场景作为基准场景，用于比较引入虚拟备用服务后的市场出清结果和经济效益。

### 6.2.2 场景2：单个联合体虚拟备用服务市场出清结果

**表 4. 场景2中数据中心运营商DCO-1的参数**

| 数据中心 | 区域  | $\boldsymbol{\bar{p}_u}$（$\mathrm{task/h}$） | $\boldsymbol{\alpha_u}$（$\mathrm{MWh/task}$） | $\boldsymbol{p_{u,t}^{\mathrm{base}}}$（$\mathrm{task/h}$） |
| -------- | ----- | ------------------------------------------------- | -------------------------------------------------- | --------------------------------------------------------------- |
| $u_1$  | $i$ | 200000                                            | 0.00050                                            | 50000                                                           |
| $u_2$  | $i$ | 150000                                            | 0.00048                                            | 40000                                                           |
| $v_1$  | $j$ | 180000                                            | 0.00040                                            | 60000                                                           |
| $v_2$  | $j$ | 200000                                            | 0.00045                                            | 50000                                                           |

**表 5. 场景2中DCO-1的传输路径参数**

| 路径          | $\boldsymbol{\bar{y}_{u\to v}}$（$\mathrm{task/h}$） | $\boldsymbol{C_{\mathrm{mig}}^{u,v}}$（$\mathrm{CNY/task}$） | $\boldsymbol{C_{\mathrm{opp}}^{u,v}}$（$\mathrm{CNY/task}$） | $\boldsymbol{C_{\mathrm{risk},legacy}^{u,v}}$（$\mathrm{CNY/task}$） |
| ------------- | -------------------------------------------------------- | ---------------------------------------------------------------- | ---------------------------------------------------------------- | ------------------------------------------------------------------------ |
| $(u_1,v_1)$ | 80000                                                    | 0.0015                                                           | 0.0050                                                           | 0.00005                                                                  |
| $(u_1,v_2)$ | 60000                                                    | 0.0018                                                           | 0.0050                                                           | 0.00005                                                                  |
| $(u_2,v_1)$ | 70000                                                    | 0.0016                                                           | 0.0048                                                           | 0.00005                                                                  |
| $(u_2,v_2)$ | 50000                                                    | 0.0020                                                           | 0.0048                                                           | 0.00005                                                                  |

**表 6. 场景2中备用机组运营商GO-$j$-1的参数**

| 机组    | 档位 | $\boldsymbol{\Delta R_g^n}$（MW） | $\boldsymbol{\lambda_g^n}$（$\mathrm{CNY/MWh}$） |
| ------- | ---- | ----------------------------------- | ---------------------------------------------------- |
| $g_1$ | 1    | 15                                  | 24                                                   |
| $g_1$ | 2    | 15                                  | 28                                                   |
| $g_1$ | 3    | 10                                  | 32                                                   |
| $g_2$ | 1    | 20                                  | 26                                                   |
| $g_2$ | 2    | 15                                  | 30                                                   |

**表 7. 场景2中传统备用供应商S1的参数**

| 机组  | 档位 | $\boldsymbol{\Delta R_g^n}$（MW） | $\boldsymbol{\lambda_g^n}$（$\mathrm{CNY/MWh}$） |
| ----- | ---- | ----------------------------------- | ---------------------------------------------------- |
| G1--1 | 1    | 15                                  | 48                                                   |
| G1--1 | 2    | 15                                  | 52                                                   |
| G1--1 | 3    | 10                                  | 58                                                   |
| G1--2 | 1    | 20                                  | 54                                                   |
| G1--2 | 2    | 15                                  | 60                                                   |

![图 5：场景2市场总供应曲线](Figures/revised/figure-5.png)

![图 6：场景2市场出清结果：（a）各市场主体的中标备用容量；（b）各市场主体的成本与收益](Figures/revised/figure-6.png)

如图5所示，当备用需求为100 MW时，场景2的市场出清价格为58.00元/MWh。由于CRVRC-1的报价低于传统备用供应商S1，CRVRC-1优先出清，S1补足剩余备用需求。如图6（a）所示，CRVRC-1的44.20 MW可用备用容量全部中标，S1中标55.80 MW，二者共同满足100 MW的备用需求。如图6（b）所示，CRVRC-1与S1的成本分别为1745.20元和2916.40元，收益分别为2563.60元和3236.40元，系统总成本为4661.60元。与场景1相比，引入CRVRC-1后，市场出清价格由68.00元/MWh下降至58.00元/MWh，系统总成本由5640.00元下降至4661.60元，表明虚拟备用服务能够以较低报价参与市场，并降低备用服务采购成本。

### 6.2.3 场景3：多联合体虚拟备用服务市场出清结果

场景3中的CRVRC-1沿用场景2中CRVRC-1的全部配置，即DCO-1、传输路径和GO-$j$-1的参数分别与表4—表6相同。场景3新增的CRVRC-2、CRVRC-3及扩展后的传统备用供应商S1参数如下。

**表 8. 场景3中数据中心运营商DCO-2的参数**

| 数据中心 | 区域  | $\boldsymbol{\bar{p}_u}$（$\mathrm{task/h}$） | $\boldsymbol{\alpha_u}$（$\mathrm{MWh/task}$） | $\boldsymbol{p_{u,t}^{\mathrm{base}}}$（$\mathrm{task/h}$） |
| -------- | ----- | ------------------------------------------------- | -------------------------------------------------- | --------------------------------------------------------------- |
| $u_3$  | $i$ | 180000                                            | 0.00047                                            | 45000                                                           |
| $u_4$  | $i$ | 160000                                            | 0.00050                                            | 50000                                                           |
| $v_3$  | $j$ | 200000                                            | 0.00042                                            | 55000                                                           |
| $v_4$  | $j$ | 190000                                            | 0.00048                                            | 60000                                                           |

**表 9. 场景3中DCO-2的传输路径参数**

| 路径          | $\boldsymbol{\bar{y}_{u\to v}}$（$\mathrm{task/h}$） | $\boldsymbol{C_{\mathrm{mig}}^{u,v}}$（$\mathrm{CNY/task}$） | $\boldsymbol{C_{\mathrm{opp}}^{u,v}}$（$\mathrm{CNY/task}$） | $\boldsymbol{C_{\mathrm{risk},legacy}^{u,v}}$（$\mathrm{CNY/task}$） |
| ------------- | -------------------------------------------------------- | ---------------------------------------------------------------- | ---------------------------------------------------------------- | ------------------------------------------------------------------------ |
| $(u_3,v_3)$ | 75000                                                    | 0.0016                                                           | 0.0047                                                           | 0.00005                                                                  |
| $(u_3,v_4)$ | 65000                                                    | 0.0019                                                           | 0.0047                                                           | 0.00005                                                                  |
| $(u_4,v_3)$ | 70000                                                    | 0.0017                                                           | 0.0050                                                           | 0.00005                                                                  |
| $(u_4,v_4)$ | 60000                                                    | 0.0021                                                           | 0.0050                                                           | 0.00005                                                                  |

**表 10. 场景3中备用机组运营商GO-$j$-2的参数**

| 机组    | 档位 | $\boldsymbol{\Delta R_g^n}$（MW） | $\boldsymbol{\lambda_g^n}$（$\mathrm{CNY/MWh}$） |
| ------- | ---- | ----------------------------------- | ---------------------------------------------------- |
| $g_3$ | 1    | 18                                  | 27                                                   |
| $g_3$ | 2    | 18                                  | 31                                                   |
| $g_3$ | 3    | 14                                  | 36                                                   |
| $g_4$ | 1    | 22                                  | 29                                                   |
| $g_4$ | 2    | 18                                  | 34                                                   |

**表 11. 场景3中数据中心运营商DCO-3的参数**

| 数据中心 | 区域  | $\boldsymbol{\bar{p}_u}$（$\mathrm{task/h}$） | $\boldsymbol{\alpha_u}$（$\mathrm{MWh/task}$） | $\boldsymbol{p_{u,t}^{\mathrm{base}}}$（$\mathrm{task/h}$） |
| -------- | ----- | ------------------------------------------------- | -------------------------------------------------- | --------------------------------------------------------------- |
| $u_5$  | $i$ | 190000                                            | 0.00046                                            | 48000                                                           |
| $u_6$  | $i$ | 170000                                            | 0.00049                                            | 42000                                                           |
| $v_5$  | $j$ | 185000                                            | 0.00046                                            | 58000                                                           |
| $v_6$  | $j$ | 195000                                            | 0.00044                                            | 52000                                                           |

**表 12. 场景3中DCO-3的传输路径参数**

| 路径          | $\boldsymbol{\bar{y}_{u\to v}}$（$\mathrm{task/h}$） | $\boldsymbol{C_{\mathrm{mig}}^{u,v}}$（$\mathrm{CNY/task}$） | $\boldsymbol{C_{\mathrm{opp}}^{u,v}}$（$\mathrm{CNY/task}$） | $\boldsymbol{C_{\mathrm{risk},legacy}^{u,v}}$（$\mathrm{CNY/task}$） |
| ------------- | -------------------------------------------------------- | ---------------------------------------------------------------- | ---------------------------------------------------------------- | ------------------------------------------------------------------------ |
| $(u_5,v_5)$ | 78000                                                    | 0.0017                                                           | 0.0046                                                           | 0.00005                                                                  |
| $(u_5,v_6)$ | 68000                                                    | 0.0020                                                           | 0.0046                                                           | 0.00005                                                                  |
| $(u_6,v_5)$ | 72000                                                    | 0.0018                                                           | 0.0049                                                           | 0.00005                                                                  |
| $(u_6,v_6)$ | 62000                                                    | 0.0022                                                           | 0.0049                                                           | 0.00005                                                                  |

**表 13. 场景3中备用机组运营商GO-$j$-3的参数**

| 机组    | 档位 | $\boldsymbol{\Delta R_g^n}$（MW） | $\boldsymbol{\lambda_g^n}$（$\mathrm{CNY/MWh}$） |
| ------- | ---- | ----------------------------------- | ---------------------------------------------------- |
| $g_5$ | 1    | 20                                  | 28                                                   |
| $g_5$ | 2    | 18                                  | 33                                                   |
| $g_6$ | 1    | 16                                  | 30                                                   |
| $g_6$ | 2    | 16                                  | 35                                                   |
| $g_6$ | 3    | 12                                  | 40                                                   |
| $g_7$ | 1    | 22                                  | 32                                                   |
| $g_7$ | 2    | 20                                  | 38                                                   |

**表 14. 场景3中传统备用供应商S1的参数**

| 机组  | 档位 | $\boldsymbol{\Delta R_g^n}$（MW） | $\boldsymbol{\lambda_g^n}$（$\mathrm{CNY/MWh}$） |
| ----- | ---- | ----------------------------------- | ---------------------------------------------------- |
| G1--1 | 1    | 15                                  | 48                                                   |
| G1--1 | 2    | 15                                  | 52                                                   |
| G1--1 | 3    | 10                                  | 58                                                   |
| G1--2 | 1    | 20                                  | 54                                                   |
| G1--2 | 2    | 15                                  | 60                                                   |
| G1--3 | 1    | 18                                  | 62                                                   |
| G1--3 | 2    | 17                                  | 68                                                   |
| G1--3 | 3    | 15                                  | 75                                                   |

![图 7：场景3市场总供应曲线](Figures/revised/figure-7.png)

![图 8：场景3市场出清结果：（a）各市场主体的中标备用容量；（b）各市场主体的成本与收益](Figures/revised/figure-8.png)

如图7所示，当备用需求为100 MW时，场景3的市场出清价格为43.01元/MWh。多联合体参与竞争后，低报价的虚拟备用资源优先出清，传统备用供应商S1因报价较高而未中标。与场景2的58.00元/MWh相比，场景3的出清价格下降14.99元/MWh，降幅为25.8%。

如图8（a）所示，CRVRC-1的44.20 MW可用备用容量全部中标，CRVRC-2和CRVRC-3分别中标35.80 MW和20.00 MW，三者共同满足100 MW的备用需求，而S1的中标容量为0。如图8（b）所示，CRVRC-1、CRVRC-2和CRVRC-3的成本分别为1745.20元、1503.51元和845.51元，收益分别为1901.07元、1539.78元和860.21元，系统总成本为4094.23元，较场景2降低567.37元，降幅约为12.2%。三个联合体的利润分别为155.87元、36.27元和14.70元，呈依次下降趋势，且CRVRC-2和CRVRC-3的利润空间较小。这表明，多联合体竞争能够进一步降低市场出清价格和系统备用采购成本，但也会压缩虚拟备用服务提供者的利润空间。同时，S1因报价较高而未能中标，说明当虚拟备用供给充分且价格更具竞争力时，传统备用供应商将面临更强的市场竞争压力。

## 6.3 策略性申报算例设计（待实施）

为检验第 3.4 节指出的市场力风险，后续拟在第 4、5 章的独立申报和联合出清模型下重算算例，以场景 2 的单联合体结构与场景 3 的多联合体结构分别代表较弱和较强的替代竞争，并在相同资源条件下设置无阻塞与输电阻塞两种网络状态。现有场景 1—3 的图表由旧确定性排序合并算法生成，仅作为原算法基线；其价格、成本和收益不作为本节策略申报或新联合出清机制的计算结果。

每一对照组固定任务需求、物理迁移能力、GO 与其他供应商的申报以及真实资源成本，仅允许目标大型 DCO 在已核验的可行路径集合内选择路径单位报价加成和申报容量比例。比较三类申报：基准申报；在预先限定的报价加成与容量比例组合中，预见市场重新出清并使该 DCO 净收益最大的申报；在相同策略集合中施加基于核验成本的报价审核后，使 DCO 净收益最大的允许申报及其重新出清结果。审核只约束 DCO 可接受的报价，不自动改变式（56）的分配权重；若要检验合同权重分摊，须另列机制对照。该设计仅寻找限定策略集合内的单方最优响应，不将其称为多主体博弈均衡。

拟逐组报告目标 DCO 的中标容量、按式（57）获得的结算收入及扣除其真实迁移、机会和风险成本后的净收益，并报告 GO 的分配比例、备用边际出清价格、市场实际结算支付及按同一真实资源成本口径计算的系统成本。采购目标中的申报费用、按边际价形成的结算支付和真实资源成本须分别列示；依据结算支付变化判断市场支付影响，依据真实资源成本变化判断效率影响，避免把报价抬升直接等同于系统资源耗费增加。若计入实际调用后的电能量电价与购电收益，还须先补充运营商购电合同、调用时序和电能量结算规则，本节不据此预报节省额。策略主体的价格预测误差敏感性亦留待后续分析；第 2、5 章现有任务样本、CVaR 和新能源鲁棒约束不能代替该行为检验。

# 7 结论与展望

本文提出由主要执行可检查点训练、批量推理、基因检测、渲染等任务的智算中心提供跨区域虚拟备用服务。扩展模型将任务速率及 GB 级数据量与处理能力、物理带宽、调度周期、队列状态、迁移完成时间和共同截止时间相联系，并通过样本 CVaR 将截止时未完成任务映射为货币风险成本。

在其他条件固定时，队列、传输和截止约束只会缩小空间迁移可行域，因此不会提高可用备用容量。当链路和响应窗口充足时，容量可能不受影响；窗口过短时，部分链路无法及时提供备用。加入 CVaR 风险成本可能提高报价。本文进一步给出仅参与负荷备用的产品准入条件、边际出清结算与成本占比分摊规则，并在第4章建立新能源波动及输电阻塞下的调用约束。第 3.4 节指出大型 DCO 可能通过报价、容量申报及申报成本占比影响备用市场结果，第 6.3 节给出检验该风险及报价审核措施的算例设计。现有仿真仍只说明原确定性基线模型的经济性，尚不能验证新增准入、结算或策略行为机制，也不能量化扩展模型对容量和价格的影响；这需要补齐通信、截止时间、计量和不确定性参数后重新运行算例。现有任务样本、CVaR 与新能源鲁棒约束分别处理任务和出力不确定性，尚未分析策略主体的价格预测误差及其对申报选择的影响。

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

# 符号、参数、集合与缩写

符号分为集合与索引、参数、变量及缩写；参数与变量内部按模型用途分类。变量包括决策变量、辅助变量及状态或计算量。组合行的单位按符号顺序对应；“—”表示无量纲或不适用。

## 集合与索引

| 符号                                                                                                                                                                                                                                                                 | 含义                                                           | 单位 |
| -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------- | ---- |
| $t,\tau,t_0,t_D$                                                                                                                                                                                                                                                   | 调度时段、求和时段、任务批次释放与截止时段                     | —   |
| $u,v$                                                                                                                                                                                                                                                              | 数据中心索引                                                   | —   |
| $i,j,a$                                                                                                                                                                                                                                                            | 源端、目的端及一般区域索引                                     | —   |
| $n,g,m$                                                                                                                                                                                                                                                            | 节点、机组及联合体索引                                         | —   |
| $k,\nu$                                                                                                                                                                                                                                                            | DCO 与 GO 的报价档位索引                                       | —   |
| $j_{\mathrm{tie}},j_{\mathrm{cut}}$                                                                                                                                                                                                                                | 联络线与 Benders 割索引                                        | —   |
| $d,D,e,L,l$                                                                                                                                                                                                                                                        | 累计经过时段数及其上限、任务误差样本及样本数、线路索引         | —   |
| $\sigma\in\{0,c\}$                                                                                                                                                                                                                                                 | 无迁移基线与迁移调用运行状态                                   | —   |
| $U,U_i,V_j,G_j$                                                                                                                                                                                                                                                    | 全部数据中心、源端中心、目的端中心及目的端配套正备用机组集合   | —   |
| $\mathcal E,\mathcal E_{\mathrm{res},t},\mathcal A_{v,t\prime},\mathcal M_{u,t,d}$                                                                                                                                                                                 | 可迁移路径、可兑现路径、迁入批次及队列层迁入记录集合           | —   |
| $\mathcal T,\mathcal N,\mathcal G,\mathcal L,\mathcal A$                                                                                                                                                                                                           | 调度时段、节点、机组、受监视线路和区域集合                     | —   |
| $\mathcal G_n,\mathcal U_n,\mathcal G_a,\mathcal N_a,\mathcal M_a$                                                                                                                                                                                                 | 节点机组、节点数据中心、区域机组、区域节点及区域服务联合体集合 | —   |
| $\mathcal J_{\mathrm{sch}},\mathcal N_{\mathrm{RE}}$                                                                                                                                                                                                               | 受监视联络线及新能源接入节点集合                               | —   |
| $\mathcal W,\mathcal W_t$                                                                                                                                                                                                                                          | 全部时段及单时段的新能源误差箱式集合                           | —   |
| $\mathcal C_{\mathrm{opt},e},\mathcal C_{\mathrm{fea},e}$                                                                                                                                                                                                          | 样本最优性割与可行性割的索引集合                               | —   |
| $IDC,B_{\mathrm{IDC}}^{ij}$                                                                                                                                                                                                                                        | 含数据中心的节点集合及区域间可用中心对集合                     | —   |
| $\mathcal K_m,\mathcal N_g$                                                                                                                                                                                                                                        | DCO 与 GO 报价档位集合                                         | —   |
| $G_j(m)$                                                                                                                                                                                                                                                           | 联合体可用的目的端机组集合                                     | —   |
| $N,M$                                                                                                                                                                                                                                                              | 尚未迁移与已迁移的任务类别标记                                 | —   |
| $u_{m,k},v_{m,k},t_k,K_m$                                                                                                                                                                                                                                          | DCO 第 k 档的源端、目的端中心、服务时段及档位数                | —   |
| $h,h_t(e),h_t(e')$                                                                                                                                                         | 迁出时段或已观察历史的索引（依所在公式）；样本$e$、$e'$ 截至时段 $t$ 的到达历史 | —                                                             |      |
| $\mathcal E_m,\mathcal U_m,\mathcal U_m^{\mathrm{src}},\mathcal U_m^{\mathrm{dest}}$                                                                                                                                                                               | 联合体迁移链路、两侧数据中心及源端、目的端数据中心集合         | —   |
| $\mathcal M,\mathcal Z_{0,m}$                                                                                                                                                                                                                                      | 全部联合体集合、无跨区域迁移的需求响应可行安排集合             | —   |
| $\mathcal M_0,\mathcal U_a$                                                                                                                                                                                                                                        | 包含背景任务的归属集合、区域内提供虚拟备用的源端中心集合       | —   |
| $i(m),j(m)$                                                                                                                                                                                                                                                        | 联合体服务的源端与目的端区域映射                               | —   |
| $a(n),a(g),n(g)$                                                                                                                                                           | 节点$n$ 所属区域、机组 $g$ 所属区域及其接入节点的映射                             | —                                                             |      |
| $\mathcal F_{\mathrm{joint}}(\boldsymbol D)$                                                                                                                                                                                                                       | 给定分区备用需求下的原联合模型完整可行域                       | —   |

## 参数

### 数据中心任务与迁移

| 符号                                                              | 含义                                                   | 单位                   |
| ----------------------------------------------------------------- | ------------------------------------------------------ | ---------------------- |
| $\Delta t,s$                                                    | 调度周期时长；单任务平均数据量                         | h; GB/task             |
| $\widehat a_{u,t},\overline p_{u,t},\overline B_{uv}$           | 任务到达预测速率、确定性处理能力上限及迁移链路带宽上限 | tasks/h; tasks/h; GB/h |
| $d_{uv},c_f,\tau_{\mathrm{prop},uv}$                            | 路由距离、光纤有效传播速度及由距离计算的传播时延       | km; km/s; h            |
| $T_{\mathrm{res},t},p_{\mathrm{base},u,t}$                      | 备用响应窗口及既定无迁移基线处理速率                   | h; tasks/h             |
| $\alpha_{u,t},\beta_{i,t},\beta_{n,t}$                          | 单位处理速率的设施功率系数、区域及节点固定功率         | MWh/task; MW; MW       |
| $\varepsilon_{\mathrm{send},uv},\varepsilon_{\mathrm{recv},uv}$ | 源端与目的端单位数据量的设施侧额外能耗系数（待标定）   | kWh/GB                 |
| $\tau_{\mathrm{aux},uv,t}$                                      | 准入测试中指令处理、检查点保存及加载等非传输环节总耗时 | h                      |
| $\beta_{\mathrm{DC},u,t},\beta_{m,u,t}$                         | 单中心及联合体归属的固定功率                           | MW                     |
| $\overline p_{m,u,t}$                                           | 联合体归属的处理能力份额                               | tasks/h                |

### 电网与备用

| 符号                                                                                                                      | 含义                                               | 单位          |
| ------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------- | ------------- |
| $D_{\mathrm{other},n,t},\widehat W_{n,t},D_{a,t}^{+},D_{a,t}^{-}$                                                       | 其他节点负荷、新能源预测出力及区域正负负荷备用需求 | MW            |
| $P_g^{\min},P_g^{\max},\overline R_{g,t}^{+},\overline R_{g,t}^{-}$                                                     | 机组出力上下限及正负备用申报上限                   | MW            |
| $RU_g,RD_g,\tau_{\mathrm{resp}}$                                                                                        | 机组上下爬坡率及备用响应时间                       | MW/h; MW/h; h |
| $T_g^{\mathrm{on}},T_g^{\mathrm{off}},L_g^{\mathrm{init}},d_g^{\mathrm{init}}$                                          | 最短开停机时段数、初始状态已持续及仍须持续的时段数 | —            |
| $G_{l,n},G_{\mathrm{tie},j_{\mathrm{tie}},n}$                                                                           | 节点对线路及联络线的功率转移分布因子               | —            |
| $\underline F_l,\overline F_l,\underline F_{\mathrm{tie},j_{\mathrm{tie}}},\overline F_{\mathrm{tie},j_{\mathrm{tie}}}$ | 线路及联络线潮流上下限                             | MW            |

### 市场交易与成本

| 符号                                                                                                                                                                                                  | 含义                                                   | 单位             |
| ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------ | ---------------- |
| $\overline d_{m,k,t},\overline z_{g,\nu,t}$                                                                                                                                                         | DCO 与 GO 相应档位的备用申报上限                       | MW               |
| $\lambda_{\mathrm{DCO},m,k,t},\lambda_{\mathrm{GO},g,\nu,t},\lambda_{\mathrm{profit},m,t},\lambda_{g,t}^{+},\lambda_{g,t}^{-}$                                                                      | 给定的 DCO、GO 报价、联合体利润加成及机组正负备用报价  | CNY/MWh          |
| $P^{\mathrm{base}}_{m,t},P^{\mathrm{meas}}_{m,t},\epsilon_{\mathrm{market}}$                                                                                                                        | 登记的源端基线功率、调用后关口实测功率及市场允许偏差   | MW; MW; —       |
| $c_g^{\mathrm{on}},\bar y_{u\to v}$                                                                                                                                                                 | 单次启动费用及算例路径迁移速率上限                     | CNY; tasks/h     |
| $C_{\mathrm{mig}}^{u,v},C_{\mathrm{opp}}^{u,v},C_{\mathrm{risk},legacy}^{u,v}$                                                                                                                      | 算例给定的单位任务迁移、机会及经验风险费用             | CNY/task         |
| $\kappa_m,w_{m,k},\Delta d_{m,k}$                                                                                                                                                                   | 截止损失货币单价、机会成本事前分摊权重及档位净备用增量 | CNY/task; —; MW |
| $\pi_{u,\tau}$                                                                                                               | 数据中心购电价格（区别于子问题对偶变量$\pi_{e,j_{\mathrm{cut}}}$） | CNY/kWh                                                |                  |
| $\lambda_{\mathrm{DR},u,\tau}^{\downarrow},\lambda_{\mathrm{DR},u,\tau}^{\uparrow}$                                                                                                                 | 常规需求响应负荷下调、上调补偿价格                     | CNY/MWh          |
| $\overline R_{\mathrm{DR},m,\tau}^{\downarrow},\overline R_{\mathrm{DR},m,\tau}^{\uparrow}$                                                                                                         | 同一数据中心资源池的需求响应负荷下调、上调能力上限     | MW               |
| $\Delta R_g^n,\lambda_g^n$                                                                                                   | 确定性基线算例机组第$n$ 档的增量容量及报价                         | MW; CNY/MWh                                            |                  |

### 不确定性与求解算法

| 符号                                                                                          | 含义                                                         | 单位           |
| --------------------------------------------------------------------------------------------- | ------------------------------------------------------------ | -------------- |
| $\xi_{u,t},\xi_e,a_{u,t}(\xi),a_{u,t,e}$                                                    | 任务到达随机预测误差、误差样本及相应外部到达速率（非决策量） | tasks/h        |
| $\omega_{n,t},\Omega_{a,t}$                                                                 | 节点新能源随机预测误差及其区域总量（不确定输入）             | MW             |
| $\underline\omega_{n,t},\overline\omega_{n,t},\underline\Omega_{a,t},\overline\Omega_{a,t}$ | 节点与区域新能源误差箱式边界                                 | MW             |
| $\psi,\theta$                                                                               | 总体任务损失 CVaR 容许上限及置信水平                         | tasks; —      |
| $\widetilde W_e,T_e,b_e,\widetilde c_e$                                                     | 非负标准形式的子问题系数矩阵、右端向量及目标系数             | 由对应约束确定 |

## 变量

### 数据中心任务与迁移

| 符号                                                                                                              | 含义                                                                   | 单位      |
| ----------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------- | --------- |
| $p_{u,t,e}^{(d)},p_{u,t,e},p_{u,t}^{c},y_{u\to v,t,e}^{(d)},y_{u\to v,t,e}$                                     | 分层及总处理速率、名义调用态处理速率与迁移速率（决策变量）             | tasks/h   |
| $q_{u,t,e}^{(d)},r_{u,t,e}^{(d)}$                                                                               | 可用与期末剩余队列量（状态量）                                         | tasks/h   |
| $q^{N,(d)},q^{M,(d)},p^{N,(d)},p^{M,(d)},r^{N,(d)},r^{M,(d)}$                                                   | 两类任务的队列状态及处理决策（省略中心、时段与样本下标）               | tasks/h   |
| $S_{uv,t},\tau_{\mathrm{tx},uv,t},n_{uv,t}$                                                                     | 周期迁移数据量、传输时间及到达偏移（计算量）                           | GB; h; — |
| $E_{\mathrm{send},uv,t},E_{\mathrm{recv},uv,t},E_{\mathrm{mig},u,t}$                                            | 发送、接收及总迁移额外能耗（计算量）                                   | kWh       |
| $P_{\mathrm{mig},u,t},P_{\mathrm{proc},u,t},P_{\mathrm{IDC},i,t},P_{\mathrm{DC},u,t,e}(x^\sigma)$               | 迁移、处理、区域总功率及单中心状态功率（计算量）                       | MW        |
| $M_{u\to v}^{i\to j}(t),M_{\mathrm{total}}^{i\to j}(t),R_{\mathrm{release}}^{i,u}(t),R_{\mathrm{release}}^i(t)$ | 路径与区域等效迁移负荷及中心与源端净释放功率（计算量）                 | MW        |
| $R_{\mathrm{consume}}^{j,v}(t),R_{\mathrm{consume}}^j(t),R_{\mathrm{consume},e}^{j}(t)$                         | 目的端单中心与区域净负荷增量、逐样本配套正备用需求非负辅助量           | MW        |
| $\Delta D_{j,t,e}^{\mathrm{dest}},\Delta I_{\mathrm{DC},n,t,e}$                                                 | 调用相对于无迁移基线的目的端区域负荷增量、数据中心节点注入增量         | MW        |
| $I_{u,t,e}$                                                                                                     | 已迁出但尚未到达的任务数（状态量）                                     | tasks     |
| $y_{u\to v,t},p_{u,t}^{0},p_{u,t,e}^{\sigma}$                                                                   | 各任务样本共用的计划迁移速率、名义无迁移处理速率及样本运行状态处理速率 | tasks/h   |
| $p_{m,u,t,e}^{\sigma},y_{m,u\to v,t}$                                                                           | 联合体归属的处理速率和迁移速率                                         | tasks/h   |
| $S_{m,uv,t}$                                                                                                    | 联合体归属迁移数据量                                                   | GB        |
| $P_{\mathrm{DC},m,u,t,e}(x^\sigma),P_{\mathrm{mig},m,u,t}(x^\sigma)$                                            | 联合体归属设施功率及迁移功率                                           | MW        |
| $E_{\mathrm{send},m,uv,t},E_{\mathrm{recv},m,uv,t}$                                                             | 联合体归属的迁移额外能耗                                               | kWh       |

### 电网与备用

| 符号                                                                                                                      | 含义                                                                 | 单位 |
| ------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------- | ---- |
| $P_{g,t},r_{g,t}^{+},r_{g,t}^{-},R_{\mathrm{gen},g,t}$                                                                  | 机组基态出力、直接正负备用及目的端配套正备用容量（决策变量）         | MW   |
| $v_{g,t},s_{g,t}^{\mathrm{on}},s_{g,t}^{\mathrm{off}}$                                                                  | 开机、启动及停机二元决策变量                                         | —   |
| $\mu_{g,t}$                                                                                                             | 新能源误差的机组仿射分担系数                                         | —   |
| $\delta_{g,t,e}^{\sigma,\xi}$                                                                                           | 零新能源误差时相对于基态的机组调整量                                 | MW   |
| $\bar\delta_{g,t,h}^{\sigma,\xi}$                                                                                       | 按已观察任务到达历史确定的调整基准                                   | MW   |
| $\delta_{g,t,e}^{\sigma,\xi,+},\delta_{g,t,e}^{\sigma,\xi,-}$                                                           | 标准形式中的调整量正、负部分                                         | MW   |
| $D_{n,t}(x),P_{g,t,e}^{\sigma}(\omega),I_{n,t}^{0},\Delta P_{g,t,e}^{c}$                                                | 节点总负荷、机组实际出力、基态净注入及调用出力增量（计算量）         | MW   |
| $F_{l,t,e}^{\sigma}(\omega),F_{\mathrm{tie},j_{\mathrm{tie}},t,e}^{\sigma}(\omega),F_{\mathrm{sch},j_{\mathrm{tie}},t}$ | 线路与联络线实际潮流及基态计划潮流（计算量）                         | MW   |
| $A_{l,n,t},A_{\mathrm{tie},j_{\mathrm{tie}},n,t}$                                                                       | 新能源误差净潮流灵敏度（由分担系数计算）                             | —   |
| $D_{n,t,e}(x^\sigma),F_{l,t,e}^{\xi,\sigma},F_{\mathrm{tie},j_{\mathrm{tie}},t,e}^{\xi,\sigma}$                         | 给定任务样本与运行状态的节点负荷、零新能源误差时线路及联络线参考潮流 | MW   |

### 市场交易与成本

| 符号                                                                                                                                                                                                   | 含义                                                                 | 单位                   |
| ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | -------------------------------------------------------------------- | ---------------------- |
| $R_{\mathrm{virtual}}^{i\leftarrow j}(t),R_{\mathrm{bid}}^{i\leftarrow j}(t),d_{m,k,t},z_{m,g,\nu,t},r_{m,t}$                                                                                        | 虚拟备用容量、申报容量、双方中标容量及联合体中标容量                 | MW                     |
| $R^{\mathrm{meas}}_{m,t},\delta_{m,t},\phi^{\mathrm{perf}}_{m,t},r^{\mathrm{settle}}_{m,t}$                                                                                                          | 实测交付量、偏差率、考核系数及结算容量（计算量）                     | MW; —; —; MW         |
| $\lambda_{\mathrm{clear},a}^{\pm}(t),C_{m,t}^{\mathrm{bid}},R_{\mathrm{revenue},m,t},C^{\mathrm{pen}}_{m,t}$                                                                                         | 分区正负备用出清价格、联合体调用费用、结算收入及考核扣减额（计算量） | CNY/MWh; CNY; CNY; CNY |
| $\rho_{a,t}^{+},\rho_{a,t}^{-}$                                                                                                                                                                      | 连续定价模型的分区正负备用需求约束乘子                               | CNY/MW                 |
| $C_{\mathrm{DCO},m,t},C_{\mathrm{GO},m,t},\phi_{\mathrm{DCO},m,t},\phi_{\mathrm{GO},m,t}$                                                                                                            | 双方中选报价成本贡献及收入分摊比例（计算量）                         | CNY; CNY; —; —       |
| $C^{\mathrm{AS}}_{\mathrm{DCO},m,t},C^{\mathrm{AS}}_{\mathrm{GO},m,t},R_{\mathrm{revenue,DCO}}^{m}(t),R_{\mathrm{revenue,GO}-j}^{m}(t)$                                                              | 双方 A–S 成本分摊额及分配结算收入（计算量）                         | CNY                    |
| $C_{\mathrm{market}},F_g(P_{g,t}),SU_{g,t}$                                                                                                                                                          | 市场采购、电能量与启动费用（计算量）                                 | CNY                    |
| $\boldsymbol\gamma,b_{m,\tau},R_{\mathrm{DR},u,\tau}^{\downarrow},R_{\mathrm{DR},u,\tau}^{\uparrow}$                                                                                                 | 无迁移需求响应安排、调节方向二元变量及负荷下调、上调容量             | 各分量单位; —; MW; MW |
| $\Pi_{\mathrm{DR},m}(\boldsymbol\gamma),V_{\mathrm{DR},m}^{0},C_{\mathrm{opp},m}^{\mathcal T}$                                                                                                       | 需求响应收益、无迁移最优需求响应收益及区间机会成本                   | CNY                    |
| $C_{\mathrm{total},m},C_{\mathrm{mig},m,\tau},C_{\mathrm{gen},m,\tau},C_{\mathrm{risk},m}^{\mathrm{inc}}$                                                                                            | 区间成本基准、时段迁移成本、机组配套正备用采购费用及增量截止风险成本 | CNY                    |
| $\Delta C_{\mathrm{mig},m,k},\Delta C_{\mathrm{risk},m,k}$                                                                                                                                           | 相邻可行申报计划间的迁移成本与截止风险成本增量                       | CNY                    |
| $\widetilde\lambda_{\mathrm{DCO},m,k},\lambda_{\mathrm{DCO},m,k}$                                                                                                                                    | 原始单位增量成本与映射后的非递减申报价（申报前计算并固定）           | CNY/MWh                |
| $\mathcal B_{\mathrm{DCO},m,t},\mathcal B_{\mathrm{GO},m,t},\mathcal B_{m,t}$                                                                                                                        | DCO、GO 量价信息及联合体申报信息（包含利润加成）                     | 容量 MW；价格 CNY/MWh  |
| $R_{\mathrm{virtual}}^{i\leftarrow j*}(t)$                                                                                                                                                           | 最大备用容量模型求得的可兑现虚拟备用容量                             | MW                     |
| $R_{\mathrm{bid},m,t}^{i\leftarrow j}$                                                                                                  | 联合体$m$ 的虚拟备用申报容量（第四章的带联合体索引记法） | MW                                                                   |                        |
| $\Delta D_{m,t,e}^{\mathrm{dest}},R_{\mathrm{consume},m,t,e}$                                                                                                                                        | 联合体目的端新增负荷及配套备用辅助量                                 | MW                     |

### 风险度量与求解算法

| 符号                                                                                                         | 含义                                                                      | 单位           |
| ------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------- | -------------- |
| $H_{u,t_D,e},H_e,Q_e(X)$                                                                                   | 中心截止损失、整体样本损失及子问题最小损失（计算量）                      | tasks          |
| $H_{m,u,t_D,e}$                                                                                            | 联合体归属的截止任务损失                                                  | tasks          |
| $H_{m,e}^{\sigma},H_{m,e}(x),\mathcal R_m(x),\eta_m,\zeta_{m,e}$                                           | 联合体两侧样本截止损失、给定计划的样本损失、样本 CVaR、分位阈值及超额损失 | tasks          |
| $x,x^{(k)}$                                                 | 完整调度计划及构造第$k$ 档申报价的可行计划 | 各分量单位                                                                |                |
| $\eta,z_e,q_e$                                                                                             | VaR 分位阈值、尾部超额损失及 Benders 损失下界（辅助变量）                 | tasks          |
| $x^0,x^c,X,Y_e,\widetilde Y_e$                                                                             | 无迁移与调用计划、共同决策、原子问题变量及转换后非负变量                  | 各分量单位     |
| $\bar p_{u,t,h}^{\sigma}$                                                                                  | 按已观察任务到达历史确定的处理速率                                        | tasks/h        |
| $\pi_{e,j_{\mathrm{cut}}},\rho_{e,j_{\mathrm{cut}}}$                                                       | 最优性割对偶解及可行性割极射线                                            | 由对应约束确定 |
| $\boldsymbol b^{*},\boldsymbol y$                                                                          | 定价阶段固定的离散决策及待优化连续决策                                    | 各分量单位     |
| $\boldsymbol D,V(\boldsymbol D;\boldsymbol b^{*})$                                                         | 分区正负备用需求集合及固定离散决策后的最优采购费用                        | MW; CNY        |

## 缩写

| 符号                | 含义                                       | 单位 |
| ------------------- | ------------------------------------------ | ---- |
| $CRVRC$           | 跨区域虚拟备用联合体                       | —   |
| $CVaR,VaR$        | 条件风险价值；风险价值                     | —   |
| $DCO,GO,IDC$      | 数据中心运营商；发电运营商；互联网数据中心 | —   |
| $MP,SP,PTDF$      | 主问题；子问题；功率转移分布因子           | —   |
| $SCED$            | 安全约束经济调度                           | —   |
| $SCUC$            | 安全约束机组组合                           | —   |
| $A\text{--}S,QoS$ | Aumann–Shapley 成本分摊；服务质量         | —   |

# 参考文献

[1] Holttinen, Hannele, Michael Milligan, Erik Ela, et al. 2012. "Methodologies to Determine Operating Reserves Due to Increased Wind Power." *IEEE Transactions on Sustainable Energy* 3 (4): 713--723. https://doi.org/10.1109/TSTE.2012.2208207.

[2] Lechl, Michael, Tim Fürmann, Hermann de Meer, and Anke Weidlich. 2023. "A Review of Models for Energy System Flexibility Requirements and Potentials Using the New FLEXBLOX Taxonomy." *Renewable and Sustainable Energy Reviews* 184: 113570. https://doi.org/10.1016/j.rser.2023.113570.

[3] Gulotta, Francesco, Edoardo Daccò, Alessandro Bosisio, and Davide Falabretti. 2023. "Opening of Ancillary Service Markets to Distributed Energy Resources: A Review." *Energies* 16 (6): 2814. https://doi.org/10.3390/en16062814.

[4] Aikema, David, Rob Simmonds, and Hamidreza Zareipour. 2013. "Delivering Ancillary Services with Data Centres." *Sustainable Computing: Informatics and Systems* 3 (3): 172--182. https://doi.org/10.1016/j.suscom.2013.01.012.

[5] Wang, Wei, Amirali Abdolrashidi, Nanpeng Yu, and Daniel Wong. 2019. "Frequency Regulation Service Provision in Data Center with Computational Flexibility." *Applied Energy* 251: 113304. https://doi.org/10.1016/j.apenergy.2019.05.107.

[6] Fu, Yangyang, Xu Han, Kyri Baker, and Wangda Zuo. 2020. "Assessments of Data Centers for Provision of Frequency Regulation." *Applied Energy* 277: 115621. https://doi.org/10.1016/j.apenergy.2020.115621.

[7] Coskun, Ayse K., Fatih Acun, Quentin Clark, Can Hankendi, and Daniel C. Wilson. 2024. "Data Center Demand Response for Sustainable Computing: Myth or Opportunity?" In *2024 Design, Automation & Test in Europe Conference & Exhibition (DATE)*, 1--2. https://doi.org/10.23919/DATE58400.2024.10546839.

[8] Senga, Juan Ramon L., Shen Wang, and Christopher R. Knittel. 2026. "Flexible Data Centers Reduce Power System Costs but Can Increase Emissions." *iScience* 29 (7): 116497. https://doi.org/10.1016/j.isci.2026.116497.

[9] Yang, Ting, Han Jiang, Yucheng Hou, and Yinan Geng. 2023. "Carbon Management of Multi-Datacenter Based on Spatio-Temporal Task Migration." *IEEE Transactions on Cloud Computing* 11 (1): 1078--1090. https://doi.org/10.1109/TCC.2021.3130644.

[10] Lindberg, Julia, Bernard C. Lesieutre, and Line A. Roald. 2022. "Using Geographic Load Shifting to Reduce Carbon Emissions." *Electric Power Systems Research* 212: 108586. https://doi.org/10.1016/j.epsr.2022.108586.

[11] Zhu, Lei, Shutan Wu, Haoyu Liu, Qi Wang, and Yi Tang. 2023. "Spatio-Temporal Load Migration Potential of Data Centers: Evaluation and Application." *Frontiers in Energy Research* 11: 1289275. https://doi.org/10.3389/fenrg.2023.1289275.

[12] Hogade, Ninad, Sudeep Pasricha, and Howard Jay Siegel. 2022. "Energy and Network Aware Workload Management for Geographically Distributed Data Centers." *IEEE Transactions on Sustainable Computing* 7 (2): 400--413. https://doi.org/10.1109/TSUSC.2021.3086087.

[13] Wang, Jiangjiang, Hongda Deng, Yi Liu, Zeqing Guo, and Yongzhen Wang. 2023. "Coordinated Optimal Scheduling of Integrated Energy System for Data Center Based on Computing Load Shifting." *Energy* 267: 126585. https://doi.org/10.1016/j.energy.2022.126585.

[14] Ruiz Duarte, José Luis, and Neng Fan. 2023. "Operations of Data Centers with Onsite Renewables Considering Greenhouse Gas Emissions." *Sustainable Computing: Informatics and Systems* 40: 100903. https://doi.org/10.1016/j.suscom.2023.100903.

[15] Li, Chuyi, Kedi Zheng, Hongye Guo, Yuanji Cai, and Qixin Chen. 2023. "Intra-Day Optimal Power Flow Considering Flexible Workload Scheduling of IDCs." *Energy Reports* 9: 1149--1159. https://doi.org/10.1016/j.egyr.2023.04.139.

[16] Han, Jianpei, Ershun Du, Bojun Du, Yaowang Li, Jingrong Guo, Ning Zhang, and Chongqing Kang. 2026. "Evaluating the Dispatchable Capacity of Cross-Regional Data Center Clusters Toward Power System Operation." *IEEE Transactions on Smart Grid* 17 (2): 1180--1193. https://doi.org/10.1109/TSG.2025.3623107.

[17] Wan, Tong, Yuechuan Tao, Jing Qiu, and Shuying Lai. 2023. "Internet Data Centers Participating in Electricity Network Transition Considering Carbon-Oriented Demand Response." *Applied Energy* 329: 120305. https://doi.org/10.1016/j.apenergy.2022.120305.

[18] Dvorkin, Vladimir. 2025. "Agent Coordination via Contextual Regression (AgentCONCUR) for Data Center Flexibility." *IEEE Transactions on Power Systems* 40 (2): 1832--1842. https://doi.org/10.1109/TPWRS.2024.3442954.

[19] Tsiligkaridis, Athanasios, Panagiotis Andrianesis, Ayse K. Coskun, Michael C. Caramanis, and Ioannis Ch. Paschalidis. 2025. "Distributed Economic Dispatch in Power Networks Incorporating Data Center Flexibility." *IEEE Transactions on Sustainable Computing* 10 (4): 768--783. https://doi.org/10.1109/TSUSC.2025.3538817.

[20] Zeng, Bo, Yinyu Zhou, Xinzhu Xu, and Danting Cai. 2024. "Bi-Level Planning Approach for Incorporating the Demand-Side Flexibility of Cloud Data Centers under Electricity-Carbon Markets." *Applied Energy* 357: 122406. https://doi.org/10.1016/j.apenergy.2023.122406.

[21] Ruan, Jiaqi, Yifan Zhu, Yuji Cao, et al. 2024. "Privacy-Preserving Bi-Level Optimization of Internet Data Centers for Electricity-Carbon Collaborative Demand Response." *IEEE Internet of Things Journal* 11 (14): 24948--24959. https://doi.org/10.1109/JIOT.2024.3391762.

[22] Zhang, Yijia, Athanasios Tsiligkaridis, Ioannis Ch. Paschalidis, and Ayse K. Coskun. 2024. "Data Center and Load Aggregator Coordination towards Electricity Demand Response." *Sustainable Computing: Informatics and Systems* 42: 100957. https://doi.org/10.1016/j.suscom.2024.100957.

[23] Acun, Fatih, Ioannis Ch. Paschalidis, and Ayse K. Coskun. 2024. "Conductor: A Collaboration Framework for Multi-Data-Center Demand Response." In *2024 IEEE 15th International Green and Sustainable Computing Conference (IGSC)*, 22--28. https://doi.org/10.1109/IGSC64514.2024.00013.

[24] Liu, Yang, Yu Weng, Rufan Yang, Quoc-Tuan Tran, and Hung D. Nguyen. 2023. "Gaussian Process-Based Bilevel Optimization with Critical Load Restoration for System Resilience Improvement through Data Centers-to-Grid Scheme." *Sustainable Energy, Grids and Networks* 34: 101007. https://doi.org/10.1016/j.segan.2023.101007.

[25] Wang, Zhuo, Jun Zhang, Jiantao Liu, et al. 2024. "Data Association Load Uncertainty and Risk Aversion in Electricity Markets with Data Center Participation in the Demand Response." *Energy Reports* 11: 483--497. https://doi.org/10.1016/j.egyr.2023.12.012.

[26] Wu, Jia-Kai, Zhi-Wei Liu, Yong Zhao, Wenqu Li, and Yuanzheng Li. 2026. "Game-Based Optimization Method for Geo-Distributed Data Centers Under Customer Directrix Load Demand Response Mechanism." *IEEE Transactions on Smart Grid* 17 (1): 283--296. https://doi.org/10.1109/TSG.2025.3612048.

[27] Sun, Jun, Minghua Chen, Haoyang Liu, Qinmin Yang, and Zaiyue Yang. 2020. "Workload Transfer Strategy of Urban Neighboring Data Centers With Market Power in Local Electricity Market." *IEEE Transactions on Smart Grid* 11 (4): 3083--3094. https://doi.org/10.1109/TSG.2020.2967803.

[28] Yang, Chen, Xiao Du, Dan Xu, et al. 2023. "Optimal Bidding Strategy of Renewable-Based Virtual Power Plant in the Day-Ahead Market." *International Journal of Electrical Power & Energy Systems* 144: 108557. https://doi.org/10.1016/j.ijepes.2022.108557.

[29] Mei, Shufan, Qinliang Tan, Yuan Liu, Anupam Trivedi, and Dipti Srinivasan. 2023. "Optimal Bidding Strategy for Virtual Power Plant Participating in Combined Electricity and Ancillary Services Market Considering Dynamic Demand Response Price and Integrated Consumption Satisfaction." *Energy* 284: 128592. https://doi.org/10.1016/j.energy.2023.128592.

[30] Wang, Jian, Valentin Ilea, Cristian Bovo, Ning Xie, and Yong Wang. 2023. "Optimal Self-Scheduling for a Multi-Energy Virtual Power Plant Providing Energy and Reserve Services under a Holistic Market Framework." *Energy* 278: 127903. https://doi.org/10.1016/j.energy.2023.127903.

[31] Li, Yong, Youyue Deng, Yahui Wang, Lin Jiang, and Mohammad Shahidehpour. 2023. "Robust Bidding Strategy for Multi-Energy Virtual Power Plant in Peak-Regulation Ancillary Service Market Considering Uncertainties." *International Journal of Electrical Power & Energy Systems* 151: 109101. https://doi.org/10.1016/j.ijepes.2023.109101.

[32] Wu, Zhaoyuan, Lin Chen, Jianxiao Wang, Ming Zhou, Gengyin Li, and Qing Xia. 2023. "Incentivizing the Spatiotemporal Flexibility of Data Centers Toward Power System Coordination." *IEEE Transactions on Network Science and Engineering* 10 (3): 1766--1778. https://doi.org/10.1109/TNSE.2023.3234445.

[33] 张乔榆、张兰、肖云鹏、戴晓娟、赖晓文. 2020. “南方（以广东起步）电力备用市场设计.” *中国电力* 53 (9): 27–36.

[34] Independent Electricity System Operator (IESO). 2024. “Operating Reserve Markets.” https://www.ieso.ca/en/sector-participants/market-operations/markets-and-related-programs/operating-reserve-markets.

[35] 国家发展改革委、国家能源局. 2025. 《电力辅助服务市场基本规则》. https://www.nea.gov.cn/20250429/df8e465e859245039b24fbbe21f04c5f/1590532f26ed4320ab7f6c86757f5c42.pdf.

[36] 国家能源局华东监管局. 2023. 《华东电网备用辅助服务市场运营规则（试行）》. https://hdj.nea.gov.cn/CMSSITES/hddjwucm/news/newsFile/2023/12/1.0/QAJF0MFRKNZOU4P508XGV96IBNG4JTMZ.pdf.

[37] PJM Interconnection. 2024. *Manual 12: Balancing Operations*, Revision 52, Section 4. https://www.pjm.com/-/media/DotCom/committees-groups/task-forces/rcstf/2024/20240717/20240717-item-02---rcstf-manual-12-revisions---clean.pdf.

[38] Lawrence Berkeley National Laboratory. 2010. *Demand Response and Open Automated Demand Response Opportunities for Data Centers*, LBNL-3047E. https://eta-publications.lbl.gov/sites/default/files/demand_response_and_open_automated_demand_response_opportunities_for_data_centers_lbnl-3047e.pdf.

[39] Zhang, Peng. 2021. "Optimization Operation Method of Virtual Data Center Clusters Considering Demand Response." PhD thesis, North China Electric Power University.

[40] Aumann, Robert J., and Lloyd S. Shapley. 1974. *Values of Non-Atomic Games*. Princeton, NJ: Princeton University Press.

[41] Ju, Ge, and Lizi Zhang. 2006. "A Study of Reserve Aumann-Shapley Pricing Mechanism in a Competitive Electricity Market." In *2006 International Conference on Power System Technology*, 1--4. IEEE. https://doi.org/10.1109/ICPST.2006.321498.

[42] Cai, Zhi, Sai Dai, Hui Cui, et al. 2023. "Provincial Reserve Capacity Retention Scheme for Regional Power Grid (I): Mechanism Design." *Proceedings of the CSEE* 43 (1): 61--69.

<a id="ref-cai2023"></a>

[43] Cai, Zhi, Qiang Ding, Hui Cui, et al. 2023. "Provincial Reserve Capacity Retention Scheme for Regional Power Grid (II): Optimization Model." *Proceedings of the CSEE* 43 (3): 1037--47.

<a id="ref-laporte1993"></a>

[44] Laporte, Gilbert, and François V. Louveaux. 1993. "The Integer L-Shaped Method for Stochastic Integer Programs." *Operations Research Letters* 13 (3): 133--142. https://doi.org/10.1016/0167-6377(93)90002-X.

<a id="ref-noyan2012"></a>

[45] Noyan, Nilay. 2012. "Risk-Averse Two-Stage Stochastic Programming with an Application to Disaster Management." *Computers & Operations Research* 39 (3): 541--559. https://doi.org/10.1016/j.cor.2011.03.017.

[46] Brenner, Aron, Line Roald, and Saurabh Amin. 2025. "Strategic Data Center Load Shifting: Implications for Market Efficiency and Transmission Value." arXiv:2510.20805, revised 2026. https://doi.org/10.48550/arXiv.2510.20805.

[47] NVIDIA. 2025. *NeMo Distributed Checkpoint User Guide*. NeMo Framework 25.04. https://docs.nvidia.com/nemo-framework/user-guide/25.04/nemotoolkit/checkpoints/dist_ckpt.html.

[48] Independent Electricity System Operator (IESO). 2024. *Renewed Market Rules for the Ontario Electricity Market*, Chapter 0.5, Appendix 5.1, Sections 1.2.4–1.2.6, Issue 1.0, November 11. https://www.ieso.ca/-/media/Files/IESO/Document-Library/Renewed-Market-Rules-and-Manuals/market-rules/ieso-consolidated-renewed-market-rules.pdf.

[49] 国家能源局山西监管办公室. 2023. 《山西正备用辅助服务市场交易实施细则（试行）》, 第四条、第七条. https://sxb.nea.gov.cn/xxgk/zcjd/202401/P020240119400749251760.pdf.

[50] 湖南省市场监督管理局. 2024. 《关于开展2024年重点用能高校和数据中心能源计量审查工作的通知》, 第二、三部分（依据 JJF 1356.1—2023 开展审查）. https://amr.hunan.gov.cn/amr/zwx/xxgkmlx/ywx/jlx/202404/t20240428_33288306.html.

[51] 国家市场监督管理总局、国家标准化管理委员会. 2024. 《电力需求响应监测与评价导则》, GB/T 32127—2024. 全国标准信息公共服务平台. https://std.samr.gov.cn/gb/search/gbDetailed?id=E4c4xKKjp8g%3D&mode=p.

[52] De Maio, Vincenzo, Radu Prodan, Shajulin Benedict, and Gabor Kecskemeti. 2016. "Modelling Energy Consumption of Network Transfers and Virtual Machine Migration." *Future Generation Computer Systems* 56: 388–406. https://doi.org/10.1016/j.future.2015.07.007.
