# 基于数据中心空间可转移负荷的虚拟备用服务设计（修订稿中文版）

**作者：**左婧、卢嘉铭、冯浩洋、王清玲、王一波、杜文娇、曾镇扬、杨平

**作者单位：**（1）广东电网有限责任公司管理科学研究院，广东广州 510220；（2）华南理工大学，广东广州 510641。

**通讯作者：**卢嘉铭（202511083602@mail.scut.edu.cn）；杨平（eppyang@scut.edu.cn）。

**摘要：**本文研究由可中断智算任务空间迁移提供虚拟负荷备用的问题。模型以任务数据量为基础，统一任务速率、带宽和调度周期的量纲，并纳入队列、传播时延、传输时长、迁移完成时间和共同截止时间。进一步以截止时未完成任务数为损失，建立样本条件风险价值（CVaR）模型，并映射为显式货币风险成本。跨区域虚拟备用联合体（CRVRC）由数据中心运营商和发电运营商分别申报量价信息，市场联合选择迁移与目的端机组配套正备用，按边际出清价结算并依据双方中选成本分摊收入。改进 IEEE 14 节点算例显示，在基准备用需求下放宽通信带宽并未使联合体中标；将任务迁出区域的正备用需求提高至基准的三倍后，一个联合体中标 10 MWh，但其数据中心收益仍低于需求响应外部选择。该结果表明，虚拟备用的实际价值受供需条件和成员收益分配共同制约。

**关键词：**虚拟备用服务；智算中心；任务空间迁移；截止时间；带宽；条件风险价值；联合定价

**中图分类号：**TM73；F123.9　**文献标志码：**A

# 1. 引言

## 1.1. 研究背景与动机（Background and Motivation）

在全球能源低碳转型和新型电力系统建设背景下，风电、光伏等可再生能源的大规模接入增加了电力系统净负荷的波动性与不确定性，对运行备用和多时间尺度调节能力提出更高要求（Holttinen 等，2012[@@REF1@@]；Lechl 等，2023[@@REF2@@]）。随着辅助服务市场逐步向分布式资源开放，挖掘需求侧灵活性已成为拓展系统备用资源的重要途径（Gulotta 等，2023[@@REF3@@]）。

数据中心具有用电规模大、计算任务可调度等特点，可通过任务延迟处理或跨中心迁移参与电力系统调节。其中，跨区域任务迁移能够降低源区域计算负荷，为区域间备用资源协调提供新的实现方式。然而，任务可迁移性并不等同于备用容量可用性，实际调用还需满足迁移时延、任务截止时间、目的端处理能力及备用响应要求，同时考虑迁入任务产生的新增用电及其支撑能力。因此，有必要研究数据中心与发电侧资源协同提供虚拟备用服务的实现机制。

## 1.2. 文献综述（Literature Review）

### 1.2.1. 数据中心灵活性与任务迁移（Data Center Flexibility and Task Migration）

数据中心参与电力系统调节已受到广泛关注。Aikema 等（2013）[@@REF4@@]研究了数据中心提供辅助服务的可行性，Wang 等（2019）[@@REF5@@]和 Fu 等（2020）[@@REF6@@]进一步分析了计算负荷灵活性及设备协调控制在频率调节中的应用。Coskun 等（2024）[@@REF7@@]讨论了数据中心需求响应的实际部署条件，Senga 等（2026）[@@REF8@@]则分析了负荷灵活性对系统运行成本与碳排放的影响。

任务时空调度是实现数据中心负荷调节的重要途径。Yang 等（2023）[@@REF9@@]、Lindberg 等（2022）[@@REF10@@]和 Zhu 等（2023）[@@REF11@@]分别从碳排放管理、地理负荷转移及迁移潜力等方面开展研究。Wan 等（2023）[@@REF17@@]进一步将数据中心时空需求响应纳入电力网络转型与输电扩展规划，分析其长期规划价值。

针对任务迁移的实现条件，Hogade 等（2022）[@@REF12@@]研究了兼顾能源与网络条件的工作负荷管理，Wang 等（2023）[@@REF13@@]和 Ruiz Duarte 和 Fan（2023）[@@REF14@@]分别分析了计算负荷转移下的综合能源调度及数据中心运行优化，Li 等（2023）[@@REF15@@]将灵活任务调度纳入日内最优潮流。Han 等（2026）[@@REF16@@]进一步考虑数据传输约束、工作负荷不确定性及集群时空灵活性，评估跨区域数据中心的可调度容量。

### 1.2.2. 虚拟备用容量与资源协同（Virtual Reserve Capacity and Resource Coordination）

数据中心灵活性研究已逐步拓展至多主体协调运行。Dvorkin（2025）[@@REF18@@]提出数据中心灵活性协调方法，Tsiligkaridis 等（2025）[@@REF19@@]研究了考虑数据中心灵活性的分布式经济调度。Zeng 等（2024）[@@REF20@@]和 Ruan 等（2024）[@@REF21@@]分别从电—碳市场协同规划及隐私保护角度研究数据中心需求响应，Zhang 等（2024）[@@REF22@@]则提出数据中心与负荷聚合商的协调机制。

在多资源协同方面，Acun 等（2024）[@@REF23@@]研究了多数据中心协同需求响应框架，Liu 等（2023）[@@REF24@@]将数据中心与电网协调运行应用于关键负荷恢复。Wu 等（2023）[@@REF32@@]综合考虑数据中心时空及综合能源灵活性，建立电—热协调运行与双层交互模型，并通过激励及利润分享促进系统调节。

对于跨区域虚拟备用服务，任务迁移在释放源区域计算负荷的同时，也会增加目的区域用电。因此，可用备用容量不仅取决于源端负荷释放能力，还受到目的端任务处理能力和当地发电备用资源的共同约束。

### 1.2.3. 市场参与与竞价策略（Market Participation and Bidding Strategies）

在市场参与方面，Wang 等（2024）[@@REF25@@]研究了数据中心需求响应中的负荷不确定性与风险规避问题，Wu 等（2026）[@@REF26@@]通过博弈模型分析地理分布式数据中心与电力系统参与者的策略互动。Sun 等（2020）[@@REF27@@]进一步将云服务商视为价格制定者，研究任务转移对节点边际电价和市场出清的影响。

Brenner 等（2025）[@@REF46@@]在两区域电能量市场模型中指出，大型数据中心的策略性负荷迁移可能改变边际机组与节点电价，使运营商电费下降而系统发电成本上升；在其特定条件下，运营商的响应还可能抵消输电扩容的边际效益。这一结论提示空间灵活负荷可能具有市场力，但不能直接视为本文虚拟备用市场已发生价格操纵的证据。本文进一步讨论该风险在虚拟备用量价申报、市场出清及联合体收益分配中的表现与适用边界。

针对多类型资源联合参与市场，Yang 等（2023）[@@REF28@@]研究了可再生能源虚拟电厂日前竞价策略，Mei 等（2023）[@@REF29@@]考虑动态需求响应价格和用户满意度，建立电能量与辅助服务联合竞价模型。Wang 等（2023）[@@REF30@@]研究了多能源虚拟电厂的电能量—备用协同自调度，Li 等（2023）[@@REF31@@]则提出考虑不确定性的鲁棒报价策略。这些成果为灵活资源的联合竞价、风险管理及市场参与提供了方法基础。

## 1.3. 研究缺口与主要贡献（Research Gap and Contributions）

综上，现有研究已从任务时空迁移、电力系统协调运行及市场参与等方面分析数据中心灵活性，但面向跨区域虚拟备用服务，仍存在以下需要进一步研究的问题。

首先，任务可迁移规模与实际可兑现备用容量之间的关系仍需完善。Wan 等（2023）[@@REF17@@]侧重数据中心时空需求响应的长期规划价值，Han 等（2026）[@@REF16@@]进一步评估了考虑传输约束与不确定性的集群可调度能力。对于实际备用调用，还需统一考虑任务数据量、带宽、传输与传播时延、任务排队和截止时间，明确任务在规定响应窗口内的可交付条件。

其次，跨区域任务迁移与发电备用资源之间的容量耦合关系有待进一步刻画。Wu 等（2023）[@@REF32@@]主要研究数据中心时空灵活性参与电—热协调运行的激励机制，而跨区域虚拟备用还需同时考虑源端负荷释放、目的端新增用电及发电备用支撑，不能仅根据源区域负荷削减量确定联合主体的可申报容量。

最后，现有市场参与方法尚需进一步适配数据中心与目的区域备用机组的联合服务关系。除迁移成本和机会成本外，联合报价还需反映任务截止违约风险及机组备用成本，并协调不同主体的容量分档、边际报价与收益分配。大型运营商还可能通过改变申报价格或容量影响出清结果，因此需要明确价格接受者假设的适用边界。

针对上述问题，本文提出基于数据中心空间可转移负荷的虚拟备用服务设计，主要贡献如下：

1. 建立统一任务数据量、处理能力、带宽、传输与传播时间、队列、迁移完成时间和共同截止时间的迁移模型；
2. 设计火电—数据中心联合虚拟备用服务，构建考虑机会成本、风险成本和迁移成本的独立量价申报与联合出清机制，并分析大型数据中心策略性申报可能产生的市场力风险；
3. 针对新能源波动及输电阻塞下的负荷备用调整，构建电能量和备用鲁棒联合优化模型；
4. 在改进 IEEE 14 节点三分区算例中对照带宽与备用需求条件，核验联合体中标、数据中心需求响应外部收益和目的端机组配套成本，并识别现阶段算例的适用边界；策略报价行为不纳入本轮数值实验。

# 2 适配虚拟备用服务的数据中心负荷建模

## 2.1 迁移能力与约束建模

本文考虑具有任务级可分割性、允许跨数据中心重新调度、满足截止时间约束的非实时计算任务，例如，离线批处理、独立科学计算、数据处理和部分AI训练实验。本文采用任务级跨数据中心动态调度机制，不同任务的数据传输与计算执行可以并行进行，目标数据中心无需等待全部任务迁移完成即可逐步承接计算负荷。调度周期与电能量交易一致，取 $\Delta t=0.25$ h。$U$ 为参与调度的数据中心集合，$U_i$、$V_j$ 分别为源端区域 $i$、目的端区域 $j$ 的数据中心集合，$IDC$ 为含数据中心的节点集合。$\alpha_{u,t}$ 为实际任务处理速率到计算功率的映射系数，各中心按自身能耗特性取值；$\beta_{i,t}$ 为区域内数据中心的固定运行功率之和，二者均包含相应设施辅助用电。区域内数据中心的聚合功率由任务处理、迁移额外功率和固定功率构成：

$$
P_{\mathrm{IDC},i,t}=\sum_{u\in U_i}\left(\alpha_{u,t}p_{u,t}+P_{\mathrm{mig},u,t}\right)+\beta_{i,t}.\qquad\text{(1)}
$$

迁移额外能耗仅包括跨中心检查点保存、打包、发送、接收和恢复，不重复计入正常任务执行及日常通信能耗。

$$
E_{\mathrm{mig},u,t}=\sum_{v:(u,v)\in\mathcal E}E_{\mathrm{send},uv,t}+\sum_{v:(v,u)\in\mathcal E}E_{\mathrm{recv},vu,t}.\qquad\text{(2)}
$$

$$
P_{\mathrm{proc},u,t}=\alpha_{u,t}p_{u,t}.\qquad\text{(3)}
$$

$$
P_{\mathrm{mig},u,t}=\frac{E_{\mathrm{mig},u,t}}{1000\Delta t}.\qquad\text{(4)}
$$

其中，$p_{u,t}$ 为实际处理速率，$E_{\mathrm{send}}$、$E_{\mathrm{recv}}$ 为各时段实际发生的发送侧和接收侧额外能耗。以下迁移量为各到达误差样本共用的计划，未标样本编号的处理量与功率表示名义状态。

$$
sy_{u\to v,t}\le\overline B_{uv},\quad (u,v)\in\mathcal E.\qquad\text{(5)}
$$

其中，$\mathcal E$ 为可用迁移链路集合，$s$ 为单任务平均数据量，$y_{u\to v,t}$ 为迁移速率，$\overline B_{uv}$ 为链路可供任务迁移使用的带宽上限。迁移批次的数据量、传输时间和传播时延分别为：

$$
S_{uv,t}=sy_{u\to v,t}\Delta t.\qquad\text{(6)}
$$

$$
\tau_{\mathrm{tx},uv,t}=\frac{S_{uv,t}}{\overline B_{uv}}.\qquad\text{(7)}
$$

$$
\tau_{\mathrm{prop},uv}=\frac{d_{uv}}{3600c_f}.\qquad\text{(8)}
$$

其中，$d_{uv}$ 为路由距离，$c_f$ 为光纤有效传播速度，取 $2\times10^5$ km/s；系数3600将传播时间由秒换算为小时。迁入时段偏移定义为：

$$
n_{uv,t}=\left\lceil\frac{\tau_{\mathrm{tx},uv,t}+\tau_{\mathrm{prop},uv}}{\Delta t}\right\rceil.\qquad\text{(9)}
$$

理论上任务在 $t+n_{uv,t}$ 时段开始时可供目的中心处理，本文视为传出瞬间即可处理，也就是数据中心迁出任务的时刻和数据中心迁入任务的时刻视为同一个。仅带宽上限为正的链路允许迁移；无迁移时传输时间和到达偏移取零，不计算零带宽链路的传输时间。

参照 Zhang（2021）[@@REF39@@]的离散队列结构，以释放时段为 $t_0$、共同截止时段为 $t_D$ 的一组任务建模，截止时刻为 $t_D$ 时段结束。队列层表示自释放以来累计经过的时段数，迁移期间经过的时段计入队列层编号，截止时间保持不变：

$$
d=t-t_0.\qquad\text{(10)}
$$

$$
D=t_D-t_0.\qquad\text{(11)}
$$

该组任务仅在 $t_0$ 释放，其他时段外部到达量为零。外部到达速率由预测值与预测误差组成：

$$
a_{u,t}(\xi)=\widehat a_{u,t}+\xi_{u,t}\ge0.\qquad\text{(12)}
$$

$$
a_{u,t,e}=a_{u,t}(\xi_e),\quad e=0,\ldots,L.\qquad\text{(13)}
$$

其中，$\xi_e=(\xi_{u,t,e})_{u,t}$ 为一组任务到达预测误差的联合实现，$e=1,\ldots,L$ 为用于风险评估的样本编号；$e=0$ 为名义样本，$\xi_0=0$。到达量仅计用户提交的任务，不含中心间迁入任务。

$$
\mathcal M_{u,t,d}=\{(v,h,k):(v,u)\in\mathcal E, t_0\le h<t, k=h-t_0, h+n_{vu,h}=t, k+n_{vu,h}=d\}.\qquad\text{(14)}
$$

$\mathcal M_{u,t,d}$ 筛选恰在时段 $t$ 到达中心 $u$ 的第 $d$ 层迁移记录，$h$ 和 $k$ 分别为迁出时段及迁出层。为限制每项任务至多迁移一次，以 $N$、$M$ 分别标记尚未迁移和已迁移的任务；对 $z\in\{q,p,r\}$，总量满足 $z_{u,t,e}^{(d)}=z_{u,t,e}^{N,(d)}+z_{u,t,e}^{M,(d)}$，非当前队列层取零。

$$
q_{u,t,e}^{N,(d)}=\begin{cases}a_{u,t_0,e},&t=t_0,\\ r_{u,t-1,e}^{N,(d-1)},&t_0<t\le t_D.\end{cases}\qquad\text{(15)}
$$

$$
q_{u,t,e}^{M,(d)}=\begin{cases}0,&t=t_0,\\ r_{u,t-1,e}^{M,(d-1)}+\displaystyle\sum_{(v,h,k)\in\mathcal M_{u,t,d}}y_{v\to u,h,e}^{(k)},&t_0<t\le t_D.\end{cases}\qquad\text{(16)}
$$

当前可用任务由新释放任务、上时段剩余任务及恰好到达的迁入任务构成。处理和迁出后，两类剩余量分别为：

$$
r_{u,t,e}^{N,(d)}=q_{u,t,e}^{N,(d)}-p_{u,t,e}^{N,(d)}-\sum_{v:(u,v)\in\mathcal E}y_{u\to v,t,e}^{(d)}\ge0.\qquad\text{(17)}
$$

$$
r_{u,t,e}^{M,(d)}=q_{u,t,e}^{M,(d)}-p_{u,t,e}^{M,(d)}\ge0.\qquad\text{(18)}
$$

处理量与迁移量均非负，迁出仅从 $N$ 类队列扣除；$p_{u,t,e}=\sum_{d=0}^{D}p_{u,t,e}^{(d)}$，各样本的分层迁出量之和等于共同计划 $y_{u\to v,t}$。处理安排仅依据已观察到的到达信息调整，迁移计划须在每个样本下满足可用队列约束。

任务迁出后，须经过传输与传播时延才能进入目的中心队列。因此，任务守恒还需计入已迁出但尚未到达目的中心的任务，其数量为：

$$
I_{u,t,e}=\Delta t\sum_{v:(u,v)\in\mathcal E} \sum_{\substack{t_0\le h\le t\\ h+n_{uv,h}>t}} \sum_{k=0}^{D}y_{u\to v,h,e}^{(k)}.\qquad\text{(19)}
$$

其中，$I_{u,t,e}$ 为时段 $t$ 结束时由中心 $u$ 迁出但尚未到达目的中心的任务数；任务到达后仅计入目的中心队列。该组任务在所有中心的守恒关系为：

$$
\Delta t\sum_{u\in U}a_{u,t_0,e}=\Delta t\sum_{u\in U}\sum_{h=t_0}^{t}\sum_{d=0}^{D}\left(p_{u,h,e}^{N,(d)}+p_{u,h,e}^{M,(d)}\right)+\Delta t\sum_{u\in U}\sum_{d=0}^{D}\left(r_{u,t,e}^{N,(d)}+r_{u,t,e}^{M,(d)}\right)+\sum_{u\in U}I_{u,t,e}.\qquad\text{(20)}
$$

$$
H_{u,t_D,e}=\Delta t\sum_{d=0}^{D}\left(r_{u,t_D,e}^{N,(d)}+r_{u,t_D,e}^{M,(d)}\right)+I_{u,t_D,e}.\qquad\text{(21)}
$$

式（21）定义中心 $u$ 在共同截止时刻未按期完成的任务数，QoS要求为任务按期完成。损失包括中心内两类剩余任务及由该中心迁出但尚未到达的任务，仅在截止时刻确认，不跨时段重复累计。目的中心原有任务和迁入任务共享处理能力，其未完成量均计入该中心损失。名义计划须满足：

$$
H_{u,t_D,0}=0,\quad u\in U.\qquad\text{(22)}
$$

误差样本的截止损失纳入后续风险成本，不另行强制为零。各中心两类任务的总处理速率受确定的处理能力限制：

$$
0\le\sum_{d=0}^{D}\left(p_{u,t,e}^{N,(d)}+p_{u,t,e}^{M,(d)}\right)\le\overline p_{u,t},\quad u\in U, e=0,\ldots,L.\qquad\text{(23)}
$$

处理功率上限由处理速率上限与能耗系数共同确定。

据此，定义迁移任务对应的等效计算负荷及区域间汇总量：

$$
M_{u\to v}^{i\to j}(t)=\alpha_{u,t}y_{u\to v,t},\quad u\in U_i, v\in V_j.\qquad\text{(24)}
$$

$$
M_{\mathrm{total}}^{i\to j}(t)=\sum_{(u,v)\in B_{\mathrm{IDC}}^{ij}}\alpha_{u,t}y_{u\to v,t}.\qquad\text{(25)}
$$

其中，$B_{\mathrm{IDC}}^{ij}$ 为区域间可用中心对集合。上述映射表征迁出任务的等效计算负荷。迁移通过改变实际处理速率影响两端功率；不同中心的映射系数可以不同，相同处理速率变化对应的计算功率变化不必相等。源端在迁移完成后，须在承诺服务时段内维持相对无迁移基线的处理功率削减，扣除额外迁移功率后才能兑现备用。目的端可在截止前排队处理，新增功率按实际处理时段及目的中心系数计算，因而不必与源端释放功率同步或相等。

## 2.2 跨区域机组---数据中心联合备用容量建模

本文通过将区域 $i$ 的可中断智算任务迁移至区域 $j$，形成源端负荷削减，并由目的端机组提供配套正备用，覆盖迁移引起的新增负荷。令 $T_{\mathrm{res},t}$ 为备用响应窗口，可计入备用的迁移路径须满足响应期限及共同截止时间要求：

$$
\mathcal E_{\mathrm{res},t}=\{(u,v)\in\mathcal E:\tau_{\mathrm{tx},uv,t}+\tau_{\mathrm{prop},uv}\le T_{\mathrm{res},t}, t+n_{uv,t}\le t_D\}.\qquad\text{(26)}
$$

为按目的端实际到达周期归集迁移任务，定义到达集合
$\mathcal A_{v,t'}=\{(u,t):(u,v)\in\mathcal E_{\mathrm{res},t},\ t+n_{uv,t}=t'\}$。

备用容量按相对于无迁移基线的净功率变化计量：源端计算功率削减扣除自身迁移功耗，目的端计算功率增量计入自身迁移功耗。

$$
R_{\mathrm{release}}^{i,u}(t)=\alpha_{u,t}\left(p_{\mathrm{base},u,t}-p_{u,t}^{c}\right)-P_{\mathrm{mig},u,t}\ge0\qquad\text{(27)}
$$

$$
R_{\mathrm{release}}^i(t)=\sum_{u\in U_i}R_{\mathrm{release}}^{i,u}(t)\qquad\text{(28)}
$$

$$
R_{\mathrm{consume}}^{j,v}(t\prime)=\alpha_{v,t\prime}\left(p_{v,t\prime}^{c}-p_{\mathrm{base},v,t\prime}\right)+P_{\mathrm{mig},v,t\prime}\qquad\text{(29)}
$$

$$
R_{\mathrm{consume}}^j(t\prime)=\sum_{v\in V_j}R_{\mathrm{consume}}^{j,v}(t\prime)\qquad\text{(30)}
$$

其中，$p^c$ 与 $p_{\mathrm{base}}$ 分别为迁移调用状态和同一到达条件下既定无迁移基线的实际处理速率。$P_{\mathrm{mig},u,t}$、$P_{\mathrm{mig},v,t\prime}$ 分别按式（2）、（4）归集两中心自身的额外迁移功耗；对于迁移 $u\to v$，检查点保存、打包及发送能耗归源端，接收及恢复能耗归目的端，各按实际发生时段计入，不要求两端功耗相等。接收、恢复与任务处理不同时发生时，目的端仍须计入当期迁移功耗。

式（27）在迁移完成后的承诺服务时段逐时成立，源端须维持净负荷削减，防止队列补位抵消交付量；处理速率削减等于迁移速率时，计算功率削减等于式（24）的等效迁移负荷。目的端允许在截止前延后处理，其配套备用按各时段实际净负荷增量配置。两端处理安排与能耗系数的差异，使源端释放功率和目的端新增功率不必同步或相等。

为排除未迁移任务通过时间转移贡献虚拟备用，对源端削减量增加迁移任务归属约束。令 $\mathcal T_u^{\mathrm{del}}$ 为源端 $u$ 的承诺交付时段集合，$a_{uv,h}=h+n_{uv,h}$ 为迁移批次的到达时段。非负变量 $x_{uv,h,t,e}$ 表示样本 $e$ 下该批迁移任务用于支撑源端 $t$ 时段处理削减的任务数量，仅对 $t\in\mathcal T_u^{\mathrm{del}}$ 且 $t\ge a_{uv,h}$ 定义。对包括名义样本在内的每个样本，要求

$$
\sum_{\substack{t\in\mathcal T_u^{\mathrm{del}}\\t\ge a_{uv,h}}}x_{uv,h,t,e}
\le y_{u\to v,h}\Delta t,\qquad\forall u,v,h,e.\qquad\text{(30a)}
$$

$$
\Delta t\left(p_{\mathrm{base},u,t,e}-p^c_{u,t,e}\right)
\le\sum_{\substack{v,h\\a_{uv,h}\le t}}x_{uv,h,t,e},
\qquad\forall u,t\in\mathcal T_u^{\mathrm{del}},e.\qquad\text{(30b)}
$$

式（30a）使同一迁移任务在同一样本内至多归属一次，不能在多个交付时段重复支撑削减；各样本为互斥实现，分别核验。式（30b）将计入虚拟备用的处理削减限定为已迁移任务所支撑的部分。与式（27）及其样本对应约束共同作用，零迁移时不能形成正的虚拟备用容量。未迁移任务可以在既有队列和截止约束下调整处理安排，但其时间转移不得计入本产品的备用贡献；常规需求响应仍按式（41）—（42）单独评价。

$$
R_{\mathrm{consume}}^j(t\prime)\le\sum_{g\in G_j}R_{\mathrm{gen},g,t\prime}\qquad\text{(31)}
$$

其中，$R_{\mathrm{gen},g,t\prime}$ 为目的区域机组 $g$ 在时段 $t\prime$ 提供的配套正备用容量。该容量非负，式（31）保证其覆盖区域净负荷增量的正部。

综合考虑上述约束，构建跨区域虚拟备用服务的最大备用容量优化模型：

$$
\max_x R_{\mathrm{virtual}}^{i\leftarrow j}(t)=R_{\mathrm{release}}^i(t)\qquad\text{(32)}
$$

约束条件：

$$
0\le p_{v,t\prime}^{c}\le\overline p_{v,t\prime},\quad v\in V_j, \forall t\prime
\qquad\text{(33)}
$$

$$
\sum_{v\in V_j}\left[\alpha_{v,t\prime}(p_{v,t\prime}^{c}-p_{\mathrm{base},v,t\prime})+P_{\mathrm{mig},v,t\prime}\right]\le\sum_{g\in G_j}R_{\mathrm{gen},g,t\prime},\quad\forall t\prime\qquad\text{(34)}
$$

$$
\sum_{v:(u,v)\in\mathcal E_{\mathrm{res},t}}y_{u\to v,t}
\le\sum_{d=0}^{D}q_{u,t}^{N,(d)},\quad \forall u\in U_i
\qquad\text{(35)}
$$

$$
y_{u\to v,t}\ge0,\quad (u,v)\in\mathcal E_{\mathrm{res},t},\qquad
y_{u\to v,t}=0,\quad (u,v)\notin\mathcal E_{\mathrm{res},t}\qquad\text{(36)}
$$

其中，$R_{\mathrm{virtual}}^{i\leftarrow j}(t)$ 为区域 $i$ 从区域 $j$ 获得的虚拟备用容量。

上述优化同时满足式（5）—（23）的通信、队列、任务守恒与截止约束，虚拟备用按迁移完成后承诺服务时段内的源端净负荷削减计量。

# 3 基于数据中心空间可转移负荷的虚拟备用服务设计

基于第2章的负荷迁移与可兑现备用容量模型，本章依次讨论正向虚拟负荷备用的产品定义与市场准入、交易申报、结算与收益分摊，并分析策略性申报的激励风险。产品范围限于常规负荷备用，事故备用不在本文设计范围内。

## 3.1 虚拟负荷备用产品定义与市场准入

正向虚拟负荷备用是数据中心运营商（DCO）按调度指令暂停并迁移可中断智算任务，使源端（任务迁出侧，区域 $i$）在规定时间内形成可核验的净负荷下降，同时由目的端（任务迁入侧，区域 $j$）火电机组预留配套正备用容量，覆盖迁入后的新增负荷。可申报容量取决于第2章给出的净负荷下调能力与迁移可行域；交易颗粒度与电能量交易一致，本文暂设为 15 min，即 $\Delta t=0.25$ h。该产品与常规正备用共同满足负荷波动及新能源出力偏差引起的正向负荷备用需求，并参与输电阻塞条件下的备用资源调整，具体联合出清与调用设计见第四章。

DCO 与 GO 分别按拟申报容量提交数据中心迁移能力和机组运行能力，申报前须经联合性能测试核定。五类准入与交付指标见下表；具体数值为本文研究设定，机组爬坡能力按实测值核定。

**表：虚拟负荷备用产品的准入与交付条件（本文研究设计）**

| 准入项目 | 数据中心技术指标                                            | 火电机组技术指标                                                                |
| -------- | ----------------------------------------------------------- | ------------------------------------------------------------------------------- |
| 激活时间 | 源端净削减量达到申报容量：≤30 min                          | 机组配套正备用达到申报容量：≤30 min                                            |
| 响应速度 | 实测净削减速率：≥0.50 MW/min；申报容量：≤实测速率×30 min | 机组实测上爬坡率：$RU_g$；可用正备用容量：≤30 min 内可爬坡容量及剩余出力裕度 |
| 持续时间 | 源端净削减连续交付：≥1 h（4 个交易时段）                   | 机组配套正备用连续交付：≥1 h（4 个交易时段）                                   |
| 恢复过程 | 数据中心再次具备申报能力：≤90 min（待运营测试）            | 机组再次具备申报能力：≤90 min（待运营测试）                                    |
| 基线验证 | 数据中心功率记录间隔：≤1 min；结算时段：15 min             | 机组有功功率记录间隔：≤1 min；结算时段：15 min                                 |

激活时间从指令下达起算，源端须完成检查点保存、任务传输和目的端加载，目的端还须具备相应算力、内存与存储。迁移耗时按 $S_{uv,t}/\overline B_{uv}+T_{\mathrm{prop},uv}+T_{\mathrm{aux},uv,t}$ 校核；$T_{\mathrm{prop},uv}$ 与 $T_{\mathrm{aux},uv,t}$ 分别为第二章传播时延及本章辅助环节耗时；并网机组的配套增发应先于或同步于迁入负荷增加。激活窗口参考 IESO 的时间等级，任务保存与异地恢复能力参考 NVIDIA 技术文件，具体性能以联合测试为准[@@REF34@@,@@REF47@@]。

响应速度按实际功率变化核定：源端以关口净功率下降计量，不以 GPU 利用率代替；机组配套容量与其直接出售的常规正备用共同占用实测上爬坡能力及出力裕度，即 $r_{g,t}^{+}+R_{\mathrm{gen},g,t}\le\min\{RU_gT_{\mathrm{resp}},P_g^{\max}-P_{g,t}\}$，其中 $T_{\mathrm{resp}}$ 为备用响应时间。表中的数据中心速率是本文筛选值，申报容量还须满足整个激活窗口的交付测试；机组爬坡核定参考 IESO 规则[@@REF48@@]。

持续时间从全量交付时起算，逐时段核验源端净削减及机组配套容量，不能仅核对累计电量。目的端处理量不得超过 $\overline p_{v,t}$，任务存量、到达时段与截止时间须支持持续迁移，名义样本满足 $H_{u,t_D,0}=0$；机组还须具备维持出力的燃料、供热和环保运行条件。交付时长参考 IESO；山西试行细则要求至少 2 h，本文的研究产品不据此认定符合山西市场准入[@@REF48@@,@@REF49@@]。

恢复时间从调用解除到重新具备申报能力止。迁移任务在目的端完成，源端以新到达的真实任务逐步恢复负荷，并核验供电容量、回补峰值和速率；机组按调度基点下调出力，遵守 $RD_g$ 和 $P_g^{\min}$。恢复处理与负荷回补风险分别参考 PJM、LBNL；表中的时间门槛尚待运营测试确认，双方能力复核后方可再次申报[@@REF37@@,@@REF38@@]。

基线为无调用时的参考功率，源端按登记基线与关口实测功率之差核定交付，机组按调度基点与实测有功出力之差核验配套容量。两侧保存带同步时间戳的指令、功率及任务日志，数据中心配置关口和分项计量并保持计量器具检定或校准有效；计量配置与监测方法参考 JJF 1356.1—2023、GB/T 32127—2024[@@REF50@@,@@REF51@@]。表中记录间隔为本文设定，10% 交付容许偏差仅用于第3.3节的事后结算考核[@@REF35@@]。

## 3.2 联合体组织与交易申报

跨区域虚拟备用联合体（Cross-Regional Virtual Reserve Consortium, CRVRC）由 DCO 与目的端区域 $j$ 的机组运营商 GO--$j$ 组成，以统一主体身份参与源端区域 $i$ 的负荷备用市场。DCO 拥有两侧数据中心，提供从 $U_i$ 到 $V_j$ 的可迁移任务速率 $\sum_{u\in U_i}\sum_{v\in V_j}y_{u\to v,t}$ 与带宽资源 $\overline B_{uv}$，负责迁移实施和服务质量，承担迁移及运营成本；GO--$j$ 预留配套正备用容量 $\sum_{g\in G_j}R_{\mathrm{gen},g,t}$，覆盖目的端新增负荷。双方通过合约明确权责，并按内部分摊规则获得备用服务收入。

本文假设每个数据中心和备用机组在整个调度区间内至多属于一个联合体，成员归属在申报前确定，中心作为源端或目的端时均遵守该规则。联合体 $m$ 的源端、目的端中心集合分别为 $\mathcal U_m^{\mathrm{src}}\subseteq U_{i(m)}$、$\mathcal U_m^{\mathrm{dest}}\subseteq V_{j(m)}$，全体成员中心记为 $\mathcal U_m=\mathcal U_m^{\mathrm{src}}\cup\mathcal U_m^{\mathrm{dest}}$；$i(m)$、$j(m)$ 为其源端、目的端区域，$G_j(m)\subseteq G_{j(m)}$ 为其目的端成员机组集合。一个联合体可包含多个中心和多台机组，迁移链路仅连接本联合体登记的两侧中心。不同联合体不共享中心或机组；机组仍可利用未被配套备用占用的容量提供常规备用。

联合体中标容量不得超过源端可兑现的净负荷削减量，其购买的配套正备用须覆盖目的端新增负荷。中心原有任务与迁入任务共同占用物理处理能力，链路带宽及机组出力、爬坡能力统一约束；相关优化约束在第四章给出。

DCO 与 GO 分别提交自身量价信息，市场联合选择迁移路径和机组配套正备用。联合体申报容量不得超过第2章模型计算的可兑现备用容量：

$$
R_{{\mathrm{bid}}}^{i \leftarrow j}\left( t \right) \le R_{{\mathrm{virtual}}}^{i \leftarrow j{\mathrm{*}}}\left( t \right)\qquad\text{(37)}
$$

其中，$R_{{\mathrm{virtual}}}^{i \leftarrow j{\mathrm{*}}}\left( t \right)$为式（32）在式（5）—（23）、（26）—（31）及（33）—（36）约束下的最优值。

联合体申报价格以提供服务所增加的资源成本为基础，并通过非递减申报规则形成容量档位报价。令 $\mathcal T=\{t_0,\ldots,t_D\}$ 为任务调度区间，$x=(q,p,y)$ 表示由任务队列量 $q$、处理速率 $p$ 和迁移速率 $y$ 组成的调度计划，各分量均沿用第二章的中心、任务层级与时段索引。$x^{\mathrm{base}}=(q^{\mathrm{base}},p^{\mathrm{base}},0)$ 为第二章定义的无迁移 FIFO 基线计划；$x^c=(q^c,p^c,y^c)$ 为虚拟备用调用计划，联合体的成本基准为

$$
C_{\mathrm{total},m}(x^c;x^{\mathrm{base}})=\sum_{t\in\mathcal T}\left[C_{\mathrm{mig},m,t}(x^c)+C_{\mathrm{gen},m,t}(x^c)\right]+C_{\mathrm{opp},m}^{\mathcal T}+C_{\mathrm{risk},m}^{\mathrm{inc}}(x^c;x^{\mathrm{base}}).\qquad\text{(38)}
$$

其中，$C_{\mathrm{mig},m,t}$、$C_{\mathrm{gen},m,t}$、$C_{\mathrm{opp},m}^{\mathcal T}$ 和 $C_{\mathrm{risk},m}^{\mathrm{inc}}$ 分别为迁移成本、目的端机组配套正备用采购费用、机会成本和增量截止风险成本，均以元计量。迁移成本包含检查点保存、打包、发送、接收和恢复所增加的设施侧用电费用，按实际发生时段的电价核算；机组配套正备用采购费用与机组直接出售的常规备用费用分别核算。机会成本采用同一数据中心资源池放弃的常规需求响应收益，与增量截止风险成本均在整个任务调度区间内计入一次；负的增量截止风险成本表示迁移改善任务完成情况所产生的成本抵减。

迁移成本按两侧数据中心的额外能耗计算：

$$
C_{\mathrm{mig},m,t}(x)
=\sum_{(u,v)\in\mathcal E_m}\left[
\pi_{u,t}E_{\mathrm{send},uv,t}(x)
+\pi_{v,t}E_{\mathrm{recv},uv,t}(x)\right].\qquad\text{(39)}
$$

其中，$\mathcal E_m\subseteq\mathcal E$ 为联合体 $m$ 使用的迁移链路集合，$\pi_{u,t}$ 为数据中心 $u$ 在时段 $t$ 的购电价格（元/kWh）。迁移链路属于唯一联合体，额外能耗按物理链路核算；正常任务处理及日常通信能耗不重复计入。本文假设中间网络费用包含在固定通信套餐内，迁移不产生额外套餐收费，因此不另计中间网络能耗费用或迁移动作收费。

参考 De Maio 等对网络传输与虚拟机迁移能耗的建模思路[@@REF52@@]，本文以单位传输数据量表征两侧额外能耗，采用以下简化关系：

$$
\begin{aligned}
\sum_{t\in\mathcal T}E_{\mathrm{send},uv,t}(x)
 =\varepsilon_{\mathrm{send},uv}\sum_{t\in\mathcal T}S_{uv,t}(x),\\
\sum_{t\in\mathcal T}E_{\mathrm{recv},uv,t}(x)
 =\varepsilon_{\mathrm{recv},uv}\sum_{t\in\mathcal T}S_{uv,t}(x).
\end{aligned}\qquad\text{(40)}
$$

上述关系适用于 $(u,v)\in\mathcal E_m$，迁移数据量 $S_{uv,t}$ 采用第二章的物理链路定义；$\varepsilon_{\mathrm{send},uv}$、$\varepsilon_{\mathrm{recv},uv}$ 为源端与目的端的设施侧额外能耗系数（kWh/GB），分别覆盖检查点保存、打包和发送，以及接收和恢复，均包含相应设施辅助用电，须按具体设备与迁移流程标定。该线性关系为本文的简化假设，不包含正常任务执行能耗。能耗非负，按迁移流程实际发生的时段分配，不作为可自由移至低电价时段的决策；无迁移时额外能耗为零，同一次迁移的总能耗只计一次。式（39）直接以电价乘能耗计算费用，不再乘设施能效系数或 $\Delta t$；式（4）仅用于将该能耗换算为迁移功率。

机会成本按同一成员中心集合的最优需求响应收益计算。以 $\boldsymbol\gamma$ 表示无跨区域迁移时的需求响应安排，其收益及方向互斥条件为

$$
\Pi_{\mathrm{DR},m}(\boldsymbol\gamma)=\sum_{t\in\mathcal T}\sum_{u\in\mathcal U_m}\left[\lambda_{\mathrm{DR},u,t}^{\downarrow}R_{\mathrm{DR},u,t}^{\downarrow}(\boldsymbol\gamma)+\lambda_{\mathrm{DR},u,t}^{\uparrow}R_{\mathrm{DR},u,t}^{\uparrow}(\boldsymbol\gamma)\right]\Delta t.\qquad\text{(41)}
$$

$$
\sum_{u\in\mathcal U_m}R_{\mathrm{DR},u,t}^{\downarrow}\le\overline R_{\mathrm{DR},m,t}^{\downarrow}b_{m,t},\qquad
\sum_{u\in\mathcal U_m}R_{\mathrm{DR},u,t}^{\uparrow}\le\overline R_{\mathrm{DR},m,t}^{\uparrow}(1-b_{m,t}),\qquad b_{m,t}\in\{0,1\}.\qquad\text{(42)}
$$

这里，上、下调指数据中心用电负荷的调节方向；$R_{\mathrm{DR}}$ 及其上限以 MW 计量，$\lambda_{\mathrm{DR}}$ 为对应补偿价格（元/MWh）。$b_{m,t}=1$ 表示选择负荷下调，$b_{m,t}=0$ 表示选择负荷上调；同一资源池在同一时段只选择一个方向。两种方向仅用于评估被放弃的需求响应收益，虚拟备用产品仍为正向负荷备用。

$$
C_{\mathrm{opp},m}^{\mathcal T}=V_{\mathrm{DR},m}^{\mathrm{base}}=\max_{\boldsymbol\gamma\in\mathcal Z_{0,m}}\Pi_{\mathrm{DR},m}(\boldsymbol\gamma).\qquad\text{(43)}
$$

$\mathcal Z_{0,m}$ 保留同一任务与资源池的到达、队列、处理能力和截止约束，禁止跨区域迁移，并允许不参加需求响应。该基准单独优化；本文将资源池选择虚拟备用所放弃的最优需求响应收益作为区间机会成本，不同时执行该基准方案，也不再计入其需求响应收入。

截止风险沿用式（21）的单中心损失，在同一任务样本下汇总两侧中心。以下以运行状态索引 $\sigma\in\{\mathrm{base},c\}$ 区分无迁移基线与虚拟备用调用，$x^\sigma$ 分别表示相应状态的计划 $x^{\mathrm{base}}$ 与 $x^c$：

$$
H_{m,e}^{\sigma}=\sum_{u\in\mathcal U_m}H_{u,t_D,e}(x^\sigma),\qquad \sigma\in\{\mathrm{base},c\},\quad e=1,\ldots,L.\qquad\text{(44)}
$$

成员中心的原有任务与迁入任务均纳入截止损失核算，每个中心仅计一次；在途任务归属源端，到达后由目的端统计。两种计划采用相同任务样本、截止时间、资源条件和可获得信息，基线遵循既定处理规则。对任一计划 $x$，令 $\mathcal R_m(x)$ 为两侧截止损失的样本 CVaR：

$$
\mathcal R_m(x)=\min_{\eta_m,\boldsymbol\zeta_m}\left\{\eta_m+\frac{1}{(1-\theta)L}\sum_{e=1}^{L}\zeta_{m,e} \middle| \zeta_{m,e}\ge H_{m,e}(x)-\eta_m, \zeta_{m,e}\ge0\right\}.\qquad\text{(45)}
$$

$\theta\in(0,1)$ 为置信水平，$\eta_m$ 和 $\zeta_{m,e}$ 分别为分位阈值与样本超额损失，均以任务计量；名义样本 $e=0$ 不参与风险样本平均。第三章据此计算参与虚拟备用的增量截止风险成本：

$$
C_{\mathrm{risk},m}^{\mathrm{inc}}(x^c;x^{\mathrm{base}})=\kappa_m\left[\mathcal R_m(x^c)-\mathcal R_m(x^{\mathrm{base}})\right],\qquad \kappa_m\ge0\quad(\text{元/任务}).\qquad\text{(46)}
$$

$\kappa_m$ 表示任务逾期的合同赔偿或业务损失单价。数据中心参与需求响应时，任务延迟可能触发服务协议惩罚，已有研究以惩罚系数建模[@@REF56@@]；但其响应时间惩罚与本文按未完成任务样本 CVaR 计价的口径不同，不能直接移用数值。本算例取 $\theta=0.9$、$\kappa_m=0.00005$ 元/未完成任务，属于待合同与业务日志标定的研究设定。该式比较两种计划各自的尾部风险，允许迁移降低风险时形成负的成本增量；两种计划的 CVaR 分别按式（45）求得最小值，不能以未最小化的辅助表达式作差。增量截止风险成本以元计量；第五章对全部建模中心的调用计划施加总体任务风险约束，以任务计量。

DCO 按自身容量递增的可行计划序列 $x^{(0)},\ldots,x^{(K_m)}$ 评估报价，$x^{(0)}=x^{\mathrm{base}}$。每个新增档位 $k\in\mathcal K_m=\{1,\ldots,K_m\}$ 登记其物理迁移路径 $(u_{m,k},v_{m,k})$ 和服务时段 $t_k$，其源端净备用增量 $\Delta d_{m,k}>0$ 以 MW 计量；其他申报量保持固定，完整区间计划仍满足任务与迁移约束。由成本增量形成单位成本，再映射为非递减申报价：

$$
\begin{aligned}
\Delta C_{\mathrm{mig},m,k} =\sum_{t\in\mathcal T}\left[C_{\mathrm{mig},m,t}(x^{(k)})-C_{\mathrm{mig},m,t}(x^{(k-1)})\right],\\
\Delta C_{\mathrm{risk},m,k} =\kappa_m\left[\mathcal R_m(x^{(k)})-\mathcal R_m(x^{(k-1)})\right],\\
\widetilde\lambda_{\mathrm{DCO},m,k} =\frac{\Delta C_{\mathrm{mig},m,k}+w_{m,k}C_{\mathrm{opp},m}^{\mathcal T}+\Delta C_{\mathrm{risk},m,k}}{\Delta d_{m,k}\Delta t},\\
\lambda_{\mathrm{DCO},m,k} =\max\{0,\widetilde\lambda_{\mathrm{DCO},m,1},\ldots,\widetilde\lambda_{\mathrm{DCO},m,k}\},\qquad w_{m,k}\ge0,\quad\sum_{k=1}^{K_m}w_{m,k}=1.
\end{aligned}\qquad\text{(47)}
$$

机会成本在申报前按各档备用电量分摊，取 $w_{m,k}=\Delta d_{m,k}\Delta t/\sum_{\ell=1}^{K_m}\Delta d_{m,\ell}\Delta t$，避免将一次性费用全部压入首档而扭曲后续档位价格。全序列的增量截止风险成本望远镜求和等于式（46），机会成本分摊之和等于式（43）；这些区间费用不再逐时段或逐路径重复叠加。将第 $k$ 档映射为 $\overline d_{m,k,t_k}=\Delta d_{m,k}$、$\lambda_{\mathrm{DCO},m,k,t_k}=\lambda_{\mathrm{DCO},m,k}$；序列及其成本评价在申报前固定，不以市场中标后的组合反向改写报价。

累计最大值映射是本文采用的申报规则，得到覆盖原始单位成本的最小非负、非递减价格序列。负的增量截止风险成本先抵减原始单位成本，申报价再按该规则形成；实际申报收入与成本增量之间的差额须分别核算。部分档位中标时，仅回收其所分摊的机会成本；中选组合的真实增量截止风险成本须按完整执行计划重新评价，不能将构造报价序列时的增量截止风险成本视为任意组合下的可加真实成本。该序列用于形成外生申报价，双方档位在联合出清中按容量耦合约束匹配。分档申报以有限容量区间及其单位报价表示供给意愿，便于记录各档容量上限并参与联合优化；本文将其作为申报表达方式，不预设其经济效果优于连续报价函数。

DCO 按报价档位 $k\in\mathcal K_m$ 提交源端净备用申报上限 $\overline d_{m,k,t}$（MW）及单位备用报价 $\lambda_{\mathrm{DCO},m,k,t}$（元/MWh），由式（47）形成各档申报价；同一物理路径的不同档位采用不同的 $k$，仅在登记的服务时段 $t_k$ 提交相应增量容量，其他时段的申报上限取零。GO--$j$ 按机组 $g$ 的原有报价档位 $\nu\in\mathcal N_g$ 提交目的端机组配套正备用申报上限 $\overline z_{g,\nu,t}$（MW）及单位备用报价 $\lambda_{\mathrm{GO},g,\nu,t}$（元/MWh）。各主体仅给出自身的量价信息：

$$
\begin{aligned}
\mathcal B_{\mathrm{DCO},m,t} =\{(\overline d_{m,k,t},\lambda_{\mathrm{DCO},m,k,t}):k\in\mathcal K_m\},\\
\mathcal B_{\mathrm{GO},m,t} =\{(\overline z_{g,\nu,t},\lambda_{\mathrm{GO},g,\nu,t}):g\in G_j(m), \nu\in\mathcal N_g\}.
\end{aligned}\qquad\text{(48)}
$$

GO 的档位报价按容量增加保持非递减，即 $0\le\lambda_{\mathrm{GO},g,1,t}\le\cdots\le\lambda_{\mathrm{GO},g,N_g,t}$；原始单位成本未满足该规则时，可采用式（47）的累计最大值映射。联合体提交的量价信息为

$$
\mathcal B_{m,t}=\left(\mathcal B_{\mathrm{DCO},m,t},\mathcal B_{\mathrm{GO},m,t},\lambda_{\mathrm{profit},m,t}\right),\qquad \lambda_{\mathrm{profit},m,t}\ge0.\qquad\text{(49)}
$$

各档容量均为增量容量，累计申报容量不得超过各自可用能力及式（37）的联合体容量上限。双方按各自容量定义申报，调度机构在联合出清中确定迁移路径和配套机组容量。$\lambda_{\mathrm{profit},m,t}$ 为事前给定、按源端备用量计取的报价加成；实际利润取决于中标量、结算价格及成本，不由该加成保证。

![图 1：DCO 与 GO 分别申报量价、市场联合出清及联合体调用费用的形成](Figures/revised/figure-1.png)

如图1所示，调度机构依据迁移可行性、源端净负荷削减和目的端新增负荷约束，同时选择 DCO 路径与 GO 机组配套正备用。设 $d_{m,k,t}$、$z_{m,g,\nu,t}$ 分别为中标的源端净备用量和目的端机组配套正备用量，$r_{m,t}=\sum_{k\in\mathcal K_m} d_{m,k,t}$ 为联合体兑现的源端备用量。目的端机组配套正备用量由实际新增负荷决定，通常不等于 $r_{m,t}$；因此备用采购费用按双方各自中标容量计算，再加按源端备用量计的联合体利润加成 $\lambda_{\mathrm{profit},m,t}$。联合体申报费用为

$$
\begin{aligned}
C_{m,t}^{\mathrm{bid}}
   =\Delta t\left[\sum_{k\in\mathcal K_m}\lambda_{\mathrm{DCO},m,k,t}d_{m,k,t}
  +\sum_{g\in G_j(m)}\sum_{\nu\in\mathcal N_g}\lambda_{\mathrm{GO},g,\nu,t}z_{m,g,\nu,t}
  +\lambda_{\mathrm{profit},m,t}r_{m,t}\right].
\end{aligned}
\qquad\text{(50)}
$$

式（50）按双方各自中标容量计入备用采购费用。联合体的量价关系由双方分档报价及容量耦合约束共同确定，联合出清通过选择满足源端备用交付和目的端负荷承接要求的资源组合，确定相应申报费用。因此，该关系由式（50）与耦合约束隐式表达，并随系统条件确定可行的资源组合。给定报价后，式（50）的联合体申报费用对各档中标容量呈线性关系，并纳入电能量与备用联合优化；该线性性质仅针对申报费用项。

## 3.3 边际出清结算与联合体收益分摊

电能量与备用采用联合优化方式出清。确定机组组合等离散决策后，固定其取值，在原新能源不确定集和安全约束下求解电能量与备用联合安全约束经济调度（SCED）模型，根据分区备用需求约束的影子价格确定备用出清价格。同一区域、同一备用产品按统一价格结算。该价格反映给定申报、机组组合及安全约束下增加备用需求的边际采购成本，其与真实边际资源成本的一致性还取决于报价及成本模型。价格形成模型见第四章，求解方法见第五章。

联合体按登记成员中心的基线与实测负荷核算交付量。区域 $a$ 的正向负荷备用价格记为 $\lambda_{\mathrm{clear},a}^{+}(t)$（元/MWh）。联合体 $m\in\mathcal M_a$ 按其提供源端正向备用服务的区域 $a$ 结算，中标容量为 $r_{m,t}$，目的端 GO 的收入按联合体内部分摊规则确定。DCO 事前登记源端功率基线 $P^{\mathrm{base}}_{m,t}=\sum_{u\in\mathcal U_m^{\mathrm{src}}}P_{\mathrm{IDC},u,t,0}(x^{\mathrm{base}})$；调用后按关口实测功率 $P^{\mathrm{meas}}_{m,t}$ 核定交付量，仅在 $r_{m,t}>0$ 且发生调用时计算偏差：

$$
R^{\mathrm{meas}}_{m,t}=P^{\mathrm{base}}_{m,t}-P^{\mathrm{meas}}_{m,t},\qquad
\delta_{m,t}=\frac{|R^{\mathrm{meas}}_{m,t}-r_{m,t}|}{r_{m,t}}.\qquad\text{(51)}
$$

拟议的事后考核暂取容许偏差 $\epsilon_{\mathrm{market}}=0.10$，定义考核系数、结算容量及相对于全额结算的扣减额：

$$
\phi^{\mathrm{perf}}_{m,t}=\begin{cases}1,&\delta_{m,t}\le\epsilon_{\mathrm{market}},\\[2pt]
\epsilon_{\mathrm{market}}/\delta_{m,t},&\delta_{m,t}>\epsilon_{\mathrm{market}},\end{cases}\qquad
r^{\mathrm{settle}}_{m,t}=\phi^{\mathrm{perf}}_{m,t}r_{m,t},\qquad
C^{\mathrm{pen}}_{m,t}=\lambda_{\mathrm{clear},a}^{+}(t)(r_{m,t}-r^{\mathrm{settle}}_{m,t})\Delta t,\qquad m\in\mathcal M_a.\qquad\text{(52)}
$$

未发生调用或偏差未超容许值时，$r^{\mathrm{settle}}_{m,t}=r_{m,t}$；GO 按实测出力相对于登记基态出力 $P_{g,t}$ 的增量核验交付，成员中心的基线与交付量按唯一所属联合体计量。该考核处理样本外任务变化、设备故障或计量误差造成的实际偏差，独立于第四章的事前容量约束与第五章的鲁棒可行性检验，不纳入其优化模型。联合体结算收入为

$$
R_{\mathrm{revenue},m,t}=\lambda_{\mathrm{clear},a}^{+}(t)r^{\mathrm{settle}}_{m,t}\Delta t,\qquad m\in\mathcal M_a.\qquad\text{(53)}
$$

交付扣减已由结算容量体现，$C^{\mathrm{pen}}_{m,t}$ 不再另行扣除；边际价结算收入与申报采购费用分别核算。

上述结算收入由 DCO 与 GO 共同提供资源获得，需在双方之间分配。Aumann--Shapley（A--S）是共同成本分摊的一种代表性方法，沿各资源数量从零同比例增长至给定数量的路径，对边际成本积分以分摊共同成本，适用于连续可微的非线性成本函数（Aumann 和 Shapley，1974[@@REF40@@]）。

本文采用离散路径和机组档位申报；固定中选组合及报价后，双方成本关于各自中选容量的线性可分离延拓构成 A--S 的简化特例。令 $C_{\mathrm{DCO},m,t}$ 与 $C_{\mathrm{GO},m,t}$ 为双方中选资源的申报成本贡献，$\phi_{\mathrm{DCO},m,t}$ 为 DCO 的分配权重，在该成本结构下，A--S 分摊额分别等于双方成本贡献，记为 $C^{\mathrm{AS}}_{\mathrm{DCO},m,t}$ 与 $C^{\mathrm{AS}}_{\mathrm{GO},m,t}$（元），其归一化比例满足

$$
C^{\mathrm{AS}}_{\mathrm{DCO},m,t}=C_{\mathrm{DCO},m,t},\qquad
C^{\mathrm{AS}}_{\mathrm{GO},m,t}=C_{\mathrm{GO},m,t},\qquad
\frac{C^{\mathrm{AS}}_{\mathrm{DCO},m,t}}{C^{\mathrm{AS}}_{\mathrm{DCO},m,t}+C^{\mathrm{AS}}_{\mathrm{GO},m,t}}=\phi_{\mathrm{DCO},m,t}.\qquad\text{(54)}
$$

该关系适用于双方总成本为正的情形，允许源端备用量与目的端配套容量不同；将这些权重用于全部结算收入是本文选取的分配规则。因此，本文建模条件下的收益分配权重与归一化 A--S 成本分摊值一致，体现其指导思想，而非由 A--S 理论唯一确定总收益分配。

Ju 和 Zhang（2006）[@@REF41@@]将 A--S 用于电能量与备用的共同成本和收益归因，并据此形成备用定价，为备用产品采用该理论提供了实例。其分摊对象是电能量与备用两类产品，本文则在 DCO 与 GO 两类主体之间分配收入，二者均以成本贡献归因为基础，但应用对象与结算用途不同。

基于上述成本归因思想，本文按双方中选资源的申报成本贡献占比分配联合体结算收入。具体先计算双方成本贡献，再确定分配权重及各方收入：

$$
\begin{aligned}
C_{\mathrm{DCO},m,t} =\Delta t\sum_{k\in\mathcal K_m}\lambda_{\mathrm{DCO},m,k,t}d_{m,k,t},\\
C_{\mathrm{GO},m,t} =\Delta t\sum_{g\in G_j(m)}\sum_{\nu\in\mathcal N_g}\lambda_{\mathrm{GO},g,\nu,t}z_{m,g,\nu,t}.
\end{aligned}\qquad\text{(55)}
$$

联合体按双方申报成本贡献占比分配收入：

$$
\phi_{\mathrm{DCO},m,t}=\frac{C_{\mathrm{DCO},m,t}}{C_{\mathrm{DCO},m,t}+C_{\mathrm{GO},m,t}},\qquad
\phi_{\mathrm{GO},m,t}=\frac{C_{\mathrm{GO},m,t}}{C_{\mathrm{DCO},m,t}+C_{\mathrm{GO},m,t}},\qquad
\phi_{\mathrm{DCO},m,t}+\phi_{\mathrm{GO},m,t}=1.\qquad\text{(56)}
$$

双方成本均为零时约定各分配 $1/2$；联合体利润加成保留在申报费用中，结算收入整体按上述权重分配。各方收入为

$$
\begin{aligned}
R_{\mathrm{revenue,DCO}}^{m}(t) =\phi_{\mathrm{DCO},m,t}R_{\mathrm{revenue},m,t},\\
R_{\mathrm{revenue,GO}-j}^{m}(t) =\phi_{\mathrm{GO},m,t}R_{\mathrm{revenue},m,t},\\
R_{\mathrm{revenue,DCO}}^{m}(t)+R_{\mathrm{revenue,GO}-j}^{m}(t) =R_{\mathrm{revenue},m,t}.
\end{aligned}\qquad\text{(57)}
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

事前固定并独立核验基线可限制虚报交付，联合出清和容量匹配可保证建模条件下的物理可行性，但均不能保证诚实报价。实际迁移还可能通过两侧负荷变化影响电能量价格，其购电收益取决于调用时序、购电合同及电能量结算规则，不能直接由备用收益推得。表中措施为市场实施建议，本文第六章不对策略申报进行数值检验。

# 4 电能量和备用联合优化模型

数据中心的跨区域任务迁移会同时改变迁出、迁入节点的用电功率，进而影响线路潮流和备用调用效果。为此，在第2章数据中心负荷模型和第3章联合体报量报价机制的基础上，参考蔡帜等（2023）[@@REF43@@]的电能量与备用联合优化方法，将数据中心虚拟备用纳入网络约束出清模型。

## 4.1 电能量和备用联合优化基本模型

设 $\mathcal N$、$\mathcal G$、$\mathcal L$ 和 $\mathcal A$ 分别为节点、常规机组、受监视线路及区域的集合；$\mathcal G_n$ 和 $\mathcal U_n$ 分别为接入节点 $n$ 的机组和数据中心。节点 $n$ 的总负荷表示为

$$
D_{n,t}(x)=D_{\mathrm{other},n,t}
+\sum_{u\in\mathcal U_n}\left[\alpha_{u,t}p_{u,t}(x)+P_{\mathrm{mig},u,t}(x)\right]
+\beta_{n,t},\qquad n\in\mathcal N.\qquad\text{(58)}
$$

单中心功率 $P_{\mathrm{IDC},u,t,e}(x^\sigma)$ 取式（1）中中心 $u$ 的任务处理、迁移额外功率与单中心固定功率之和，处理速率采用 $p_{u,t,e}^{\sigma}$，迁移功率采用对应计划 $x^\sigma$。单中心固定功率记为 $\beta_{\mathrm{IDC},u,t}$，按节点及区域汇总分别得到 $\beta_{n,t}$、$\beta_{i,t}$；两运行状态采用相同固定功率，其功率差中该项抵消。逐样本节点负荷 $D_{n,t,e}(x^\sigma)$ 采用相同处理速率和迁移功率计算，未标样本索引的节点负荷取名义样本值。

$\mathcal N_a$ 为区域 $a$ 的节点集合，$\mathcal G_a=\bigcup_{n\in\mathcal N_a}\mathcal G_n$；$\mathcal U_n$ 仅按接入节点划分中心，与按区域划分的 $U_i$、$V_j$ 区分。无数据中心的节点固定功率取零。$\mathcal L$ 同时包含受监视的常规线路和联络线路，统一采用 $l$、$G_{l,n}$ 及潮流限额表示；若监视对象为多回联络线的合计潮流，其分布因子按指定方向求和，限额采用该合计潮流的限额。

联合出清保持既定无迁移基线，并选择迁移调用计划。$P_{g,t}$ 为新能源预测出力和名义无迁移负荷下的机组计划出力，作为两种运行状态的共同基态；基态电能量出清采用 $x^{\mathrm{base}}$；虚拟备用容量由 $x^{\mathrm{base}}$ 与 $x^c$ 的功率差确定。考虑机组电能量费用、启动费用及各类备用采购费用，联合优化目标为

$$
\min C_{\mathrm{market}}=\sum_{t\in\mathcal T}\left\{
\sum_{g\in\mathcal G}\left[F_g(P_{g,t})+SU_{g,t}
+\left(\lambda_{g,t}^{+}r_{g,t}^{+}+\lambda_{g,t}^{-}r_{g,t}^{-}\right)\Delta t\right]
+\sum_{m\in\mathcal M}C_{m,t}^{\mathrm{bid}}\right\}.\qquad\text{(59)}
$$

式中，$F_g(P_{g,t})$ 为时段电能量费用，采用凸二次函数或凸分段线性函数；$SU_{g,t}$ 为每次机组启动产生的费用。$\lambda_{g,t}^{+}r_{g,t}^{+}\Delta t$、$\lambda_{g,t}^{-}r_{g,t}^{-}\Delta t$ 分别为常规正、负备用采购费用，$C_{m,t}^{\mathrm{bid}}$ 为联合体申报费用，已包含目的端机组配套正备用采购费用。机组配套容量不再按常规备用重复计费。

各费用均以元计量。备用报价与容量相乘后乘以 $\Delta t$；若电能量成本函数以元/h计，则先换算为时段费用，目标函数不再重复乘以时段长度。

在新能源预测功率 $\widehat W_{n,t}$ 下，系统功率平衡及机组容量约束分别为

$$
\sum_{g\in\mathcal G}P_{g,t}+\sum_{n\in\mathcal N}\widehat W_{n,t}
=\sum_{n\in\mathcal N}D_{n,t}(x^{\mathrm{base}}),\qquad\text{(60)}
$$

机组运行与基态网络约束依次为

$$
v_{g,t}P_g^{\min}\le P_{g,t}\le v_{g,t}P_g^{\max}.\qquad\text{(61)}
$$

$$
P_{g,t}+r_{g,t}^{+}+R_{\mathrm{gen},g,t}\le v_{g,t}P_g^{\max}.\qquad\text{(62)}
$$

$$
P_{g,t}-r_{g,t}^{-}\ge v_{g,t}P_g^{\min}.\qquad\text{(63)}
$$

$$
0\le r_{g,t}^{+}\le\overline R_{g,t}^{+}.\qquad\text{(64)}
$$

$$
0\le r_{g,t}^{-}\le\overline R_{g,t}^{-}.\qquad\text{(65)}
$$

$$
R_{\mathrm{gen},g,t}\ge0.\qquad\text{(66)}
$$

$$
r_{g,t}^{+}+R_{\mathrm{gen},g,t}\le RU_g\tau_{\mathrm{resp}}.\qquad\text{(67)}
$$

$$
r_{g,t}^{-}\le RD_g\tau_{\mathrm{resp}}.\qquad\text{(68)}
$$

$$
v_{g,t}-v_{g,t-1}=s_{g,t}^{\mathrm{on}}-s_{g,t}^{\mathrm{off}}.\qquad\text{(69)}
$$

$$
s_{g,t}^{\mathrm{on}}+s_{g,t}^{\mathrm{off}}\le1.\qquad\text{(70)}
$$

$$
v_{g,t}, s_{g,t}^{\mathrm{on}}, s_{g,t}^{\mathrm{off}}\in\{0,1\}.\qquad\text{(71)}
$$

$$
\begin{aligned}P_{g,t}-P_{g,t-1}\le{} v_{g,t-1}RU_g\Delta t\\ +(v_{g,t}-v_{g,t-1})P_g^{\min}+(1-v_{g,t})P_g^{\max}.\end{aligned}\qquad\text{(72)}
$$

$$
\begin{aligned}P_{g,t-1}-P_{g,t}\le{} v_{g,t}RD_g\Delta t\\ -(v_{g,t}-v_{g,t-1})P_g^{\min}+(1-v_{g,t-1})P_g^{\max}.\end{aligned}\qquad\text{(73)}
$$

$$
\sum_{\tau=\max\{t_0,t-T_g^{\mathrm{on}}+1\}}^{t}s_{g,\tau}^{\mathrm{on}}\le v_{g,t}.\qquad\text{(74)}
$$

$$
\sum_{\tau=\max\{t_0,t-T_g^{\mathrm{off}}+1\}}^{t}s_{g,\tau}^{\mathrm{off}}\le1-v_{g,t}.\qquad\text{(75)}
$$

$$
SU_{g,t}=c_g^{\mathrm{on}}s_{g,t}^{\mathrm{on}}.\qquad\text{(76)}
$$

$$
d_g^{\mathrm{init}}=\max\!\left\{v_{g,t_0-1}T_g^{\mathrm{on}}+(1-v_{g,t_0-1})T_g^{\mathrm{off}}-L_g^{\mathrm{init}}, 0\right\}.\qquad\text{(77)}
$$

$$
v_{g,t}=v_{g,t_0-1},\qquad t\in\mathcal T,\quad t_0\le t<t_0+d_g^{\mathrm{init}}.\qquad\text{(78)}
$$

$$
I_{n,t}^{0}=\sum_{g\in\mathcal G_n}P_{g,t}
+\widehat W_{n,t}-D_{n,t}(x^{\mathrm{base}}).\qquad\text{(79)}
$$

$$
\underline F_l\le\sum_{n\in\mathcal N}G_{l,n}I_{n,t}^{0}
\le\overline F_l,\qquad l\in\mathcal L.\qquad\text{(80)}
$$

上述约束依次规定机组出力与备用裕度、响应能力、启停状态、跨时段爬坡和最短开停机时间，并限制基态线路潮流。常规正备用与目的端配套正备用共用上调裕度和爬坡能力。

初始状态 $v_{g,t_0-1}$ 和初始出力 $P_{g,t_0-1}$ 为已知参数，$L_g^{\mathrm{init}}$ 表示已连续保持初始状态的时段数，$d_g^{\mathrm{init}}$ 为尚需保持该状态的时段数。最短开停机时间以时段数计；以小时给出的参数除以 $\Delta t$ 并向上取整。$I_{n,t}^{0}$ 为基态节点净注入，线路潮流及限额均以 MW 计。

## 4.2 分区负荷备用约束

设 $D_{a,t}^{+}$ 和 $D_{a,t}^{-}$ 分别为区域 $a$ 的正、负负荷备用需求。数据中心下调负荷可提供正备用；本文所考虑的单向任务迁移不提供负备用。区域备用需求约束为

$$
\sum_{g\in\mathcal G_a}r_{g,t}^{+}
+\sum_{m\in\mathcal M_a}r_{m,t}
\ge D_{a,t}^{+},\qquad
\sum_{g\in\mathcal G_a}r_{g,t}^{-}\ge D_{a,t}^{-}.\qquad\text{(81)}
$$

在固定离散决策后的连续定价模型中，将式（81）分别写为 $D_{a,t}^{+}-\sum_{g\in\mathcal G_a}r_{g,t}^{+}-\sum_{m\in\mathcal M_a}r_{m,t}\le0$ 和 $D_{a,t}^{-}-\sum_{g\in\mathcal G_a}r_{g,t}^{-}\le0$，对应的非负拉格朗日乘子记为 $\rho_{a,t}^{+}$、$\rho_{a,t}^{-}$。分区正、负负荷备用出清价格定义为

$$
\lambda_{\mathrm{clear},a}^{+}(t)=\frac{\rho_{a,t}^{+}}{\Delta t},\qquad
\lambda_{\mathrm{clear},a}^{-}(t)=\frac{\rho_{a,t}^{-}}{\Delta t},\qquad
\rho_{a,t}^{+},\rho_{a,t}^{-}\ge0.\qquad\text{(82)}
$$

市场采购目标以元计、需求以 MW 计，因此 $\rho_{a,t}^{\pm}$ 的单位为元/MW；除以 $\Delta t=0.25$ h 后，价格单位为元/MWh。该价格反映既定机组组合、新能源不确定集及安全要求下增加单位分区备用需求的边际采购成本。负备用价格仅用于常规机组负备用结算，虚拟备用仍仅参与正向负荷备用。不同区域的备用价格可因资源与网络约束而不同。

$\mathcal M_a$ 为向区域 $a$ 提供虚拟备用的联合体集合。市场选择各主体申报的容量，满足

$$
\left\{\begin{aligned}
r_{m,t} =\sum_{k\in\mathcal K_m}d_{m,k,t},\qquad
0\le d_{m,k,t}\le\overline d_{m,k,t},\\
0 \le z_{m,g,\nu,t}\le\overline z_{g,\nu,t},\qquad g\in G_j(m),\\
R_{\mathrm{gen},g,t} =\sum_{\nu\in\mathcal N_g}z_{m,g,\nu,t},\qquad g\in G_j(m),\\
r_{m,t} \le R_{\mathrm{bid},m,t}^{i\leftarrow j}.
\end{aligned}\right.\qquad\text{(83)}
$$

$R_{\mathrm{bid},m,t}^{i\leftarrow j}$ 为联合体 $m$ 的申报容量。机组仅向所属联合体提供配套容量；未参与联合体的机组取 $R_{\mathrm{gen},g,t}=0$。中标量受各档申报上限限制，实际迁移与处理安排由联合优化确定。

源端中标容量须在每个任务样本下均可兑现：

$$
r_{m,t}\le\sum_{u\in\mathcal U_m^{\mathrm{src}}}
\left[P_{\mathrm{IDC},u,t,e}(x^{\mathrm{base}})-P_{\mathrm{IDC},u,t,e}(x^c)\right],
\qquad m\in\mathcal M,\quad e=0,\ldots,L.\qquad\text{(84)}
$$

该约束按同一样本下的既定基线与调用功率差核验源端净削减量。成员中心互不重叠，区域中标总量由各联合体中标量汇总，无须另设共享中心的容量分摊。

目的端处理及接收恢复引起的新增负荷，由本联合体购买的机组配套正备用覆盖：

$$
\begin{aligned}
\Delta D_{m,t,e}^{\mathrm{dest}}
 =\sum_{v\in\mathcal U_m^{\mathrm{dest}}}
\left[P_{\mathrm{IDC},v,t,e}(x^c)-P_{\mathrm{IDC},v,t,e}(x^{\mathrm{base}})\right],\\
R_{\mathrm{consume},m,t,e} \ge0,\qquad
R_{\mathrm{consume},m,t,e}\ge\Delta D_{m,t,e}^{\mathrm{dest}},\\
R_{\mathrm{consume},m,t,e}
 \le\sum_{g\in G_j(m)}\sum_{\nu\in\mathcal N_g}z_{m,g,\nu,t},
\qquad m\in\mathcal M,\quad e=0,\ldots,L.
\end{aligned}\qquad\text{(85)}
$$

$\Delta D_{m,t,e}^{\mathrm{dest}}$ 为目的端成员中心的净负荷增量，$R_{\mathrm{consume},m,t,e}$ 为所需配套正备用容量的非负辅助量。队列可能使任务晚于迁入时段处理，因而按各时段实际处理功率核验需求；取最小可行值时，该辅助量等于净负荷增量的正部。各联合体分别覆盖自身需求，不以其他联合体的负荷下降抵扣配套采购量。未能在响应窗口内完成的迁移不计入即时备用。

## 4.3 应对新能源波动的负荷备用调整场景

设 $\omega_{n,t}$ 为节点 $n$ 的新能源预测误差，$\Omega_{a,t}$ 为区域 $a$ 的误差总量。参考蔡帜等（2023）[@@REF43@@]的仿射调整方法，机组 $g$ 以系数 $\mu_{g,t}$ 分担所在区域的功率偏差，且满足

$$
\Omega_{a,t}=\sum_{n\in\mathcal N_a}\omega_{n,t},\qquad
\sum_{g\in\mathcal G_a}\mu_{g,t}=1,\qquad
0\le\mu_{g,t}\le v_{g,t}.\qquad\text{(86)}
$$

本文采用可分离的仿射调整策略，同时表征任务到达偏差、迁移调用和新能源出力偏差对机组出力的影响。$\delta_{g,t,e}^{\sigma,\xi}$ 为给定任务样本和运行状态下、零新能源误差时相对于基态出力的调整量（MW），允许为正或负；$-\mu_{g,t}\Omega_{a(g),t}$ 为新能源预测误差引起的仿射响应。两项共同确定实际出力，适用于两类偏差同时出现的情形，不要求其按特定顺序实现。优化时调整基准与参与系数共同满足新能源鲁棒约束；方案确定后，新能源误差的变化通过仿射响应项体现。

以 $a(g)$ 表示机组所属区域。两状态使用相同的基态出力 $P_{g,t}$、新能源分担系数 $\mu_{g,t}$ 和新能源误差 $\omega$。运行状态标记 $\sigma$ 用于区分两个反事实计划，不表示不确定性揭示的先后阶段。无迁移状态只能调用直接购入的正备用；迁移调用状态还可使用联合体购买的目的端配套正备用容量。机组实际出力、调用限值和跨时段爬坡约束合写为

$$
\left\{\begin{aligned}
P_{g,t,e}^{\sigma}(\omega)
 =P_{g,t}+\delta_{g,t,e}^{\sigma,\xi}-\mu_{g,t}\Omega_{a(g),t},\\
-r_{g,t}^{-} \le\delta_{g,t,e}^{\sigma,\xi}-\mu_{g,t}\Omega_{a(g),t}
\le r_{g,t}^{+}+\mathbf 1_{\{\sigma=c\}}R_{\mathrm{gen},g,t},\\
v_{g,t}P_g^{\min} \le P_{g,t,e}^{\sigma}(\omega)\le v_{g,t}P_g^{\max},\\
P_{g,t,e}^{\sigma}(\omega)-P_{g,t-1,e}^{\sigma}(\omega)
 \le v_{g,t-1}RU_g\Delta t+(v_{g,t}-v_{g,t-1})P_g^{\min}
+(1-v_{g,t})P_g^{\max},\\
P_{g,t-1,e}^{\sigma}(\omega)-P_{g,t,e}^{\sigma}(\omega)
 \le v_{g,t}RD_g\Delta t-(v_{g,t}-v_{g,t-1})P_g^{\min}
+(1-v_{g,t-1})P_g^{\max}.
\end{aligned}\right.\quad \sigma\in\{0,c\},\quad\boldsymbol\omega\in\mathcal W.\qquad\text{(87)}
$$

式（87）同时限制新能源波动和迁移调用下的机组出力；开停机转换沿用式（69）—（71）的状态变量。两状态的功率平衡及线路安全约束为

$$
\sum_{g\in\mathcal G}P_{g,t,e}^{\sigma}(\omega)
+\sum_{n\in\mathcal N}(\widehat W_{n,t}+\omega_{n,t})
=\sum_{n\in\mathcal N}D_{n,t,e}(x^{\sigma}),\quad \sigma\in\{0,c\}.\qquad\text{(88)}
$$

$$
\begin{aligned}
F_{l,t,e}^{\sigma}(\omega)
 =\sum_{n\in\mathcal N}G_{l,n}\left[
\sum_{g\in\mathcal G_n}P_{g,t,e}^{\sigma}(\omega)
+\widehat W_{n,t}+\omega_{n,t}-D_{n,t,e}(x^\sigma)\right],\\
\underline F_l \le F_{l,t,e}^{\sigma}(\omega)\le\overline F_l,
\qquad l\in\mathcal L,\quad \sigma\in\{0,c\},\quad e=0,\ldots,L,\quad\boldsymbol\omega\in\mathcal W.
\end{aligned}\qquad\text{(89)}
$$

两状态均须满足系统功率平衡及常规线路、联络线路的潮流限额，约束对每个任务样本和允许的新能源误差成立。机组可根据新能源误差调整出力；跨中心任务迁移须提前完成，不作为即时自动发电控制资源。

## 4.4 应对输电阻塞的负荷备用调整场景

输电阻塞不改变网络拓扑，因此基态与调用态采用相同的功率转移分布因子。在同一任务样本与新能源误差下，比较既定无迁移基线与迁移调用计划。节点净注入和机组出力在两状态之间的变化为

$$
\left\{\begin{aligned}
\Delta I_{\mathrm{IDC},n,t,e}
 =-\sum_{u\in\mathcal U_n}\left[P_{\mathrm{IDC},u,t,e}(x^c)
-P_{\mathrm{IDC},u,t,e}(x^{\mathrm{base}})\right],\\
\Delta P_{g,t,e}^{c}
 =P_{g,t,e}^{c}(\omega)-P_{g,t,e}^{0}(\omega)
=\delta_{g,t,e}^{c,\xi}-\delta_{g,t,e}^{0,\xi}.
\end{aligned}\right.\qquad\text{(90)}
$$

迁出节点的注入增量由任务处理负荷下降及发送设备附加功率共同决定；迁入节点还需计入处理和接收恢复功率。第二个等号要求两状态采用相同的 $P_{g,t}$、$\mu_{g,t}$ 和 $\omega$。两状态的机组调整均须满足任务和电网运行约束。对忽略网损的直流潮流模型，调用增量平衡及线路限额为

$$
\sum_{n\in\mathcal N}\left[
\Delta I_{\mathrm{IDC},n,t,e}
+\sum_{g\in\mathcal G_n}\Delta P_{g,t,e}^{c}
\right]=0.\qquad\text{(91)}
$$

$$
\underline F_l\le F_{l,t,e}^{0}(\omega)
+\sum_{n\in\mathcal N}G_{l,n}\left[
\Delta I_{\mathrm{IDC},n,t,e}
+\sum_{g\in\mathcal G_n}\Delta P_{g,t,e}^{c}
\right]\le\overline F_l.\qquad\text{(92)}
$$

式中，$F_{l,t,e}^{0}(\omega)$ 为同一任务样本与新能源误差下的无迁移参考潮流。式（91）由两状态的式（88）相减得到，不表示任务迁移与新能源波动分时发生。无迁移参考须为预调度后的可行状态；迁移调用还须满足到达时段及名义截止约束。若计及网损，式（91）的右端应改为两状态网损之差，线路模型也需相应扩展。

## 4.5 联合 SCED 定价

联合优化确定机组组合后，固定机组启停、迁移到达时段及其他离散选择，组成向量 $\boldsymbol b^{*}$；将其余连续决策记为 $\boldsymbol y$。定价沿用原申报信息、无迁移基线、任务样本和新能源不确定集，在相同安全要求下重新优化连续调度变量：

$$
\begin{aligned}
(\mathrm{SCED})\quad V(\boldsymbol D;\boldsymbol b^{*})
=\min_{\boldsymbol y}\quad C_{\mathrm{market}}(\boldsymbol y;\boldsymbol b^{*})\\
\mathrm{s.t.}\quad (\boldsymbol y,\boldsymbol b^{*})\in\mathcal F_{\mathrm{joint}}(\boldsymbol D).
\end{aligned}\qquad\text{(93)}
$$

式中，$\boldsymbol D$ 为各区域、各时段正负备用需求的集合，$V$ 为固定离散决策后的最优采购费用（元），$\mathcal F_{\mathrm{joint}}$ 表示原联合模型的完整可行域。火电机组侧包括出力与备用容量、跨时段运行、联合体成员排他归属以及机组调整非预见性约束；数据中心侧包括任务队列与处理能力、通信与迁移能耗、成员中心排他归属、任务处理非预见性及调用状态 CVaR 约束；系统耦合与安全约束包括分区备用需求、源端净负荷削减与目的端机组配套正备用容量匹配、新能源备用调用和网络约束。任务风险与鲁棒对应式在第五章展开。

$\boldsymbol y$ 包含连续出力、备用中标容量、迁移量、任务处理量、参与系数、按历史确定的机组调整基准及相关辅助变量，不将原解中的连续中标量一并固定。迁移量重新优化时仍须满足既定到达时段所对应的传输时间区间，不能因固定时段而放松通信约束。

定价模型从分区备用需求约束提取最优乘子，形成相应区域的备用结算价格。该环节固定全部离散选择，保留连续出力、备用、迁移和处理安排的重新优化，并沿用原新能源不确定集及安全要求；其用途是联合出清后的定价，不涉及最新实测出力下的实时调度。所得价格反映既定机组组合下的边际采购成本，不保证全部固定费用得到回收。

# 5 鲁棒方法转化与求解流程

## 5.1 新能源不确定集与任务样本

采用箱式集合表示新能源出力预测误差：

$$
W_{\mathrm{actual},n,t}=\widehat W_{n,t}+\omega_{n,t},\qquad
\boldsymbol\omega_t\in\mathcal W_t
=\prod_{n\in\mathcal N_{\mathrm{RE}}}
[\underline\omega_{n,t},\overline\omega_{n,t}],\qquad
\mathcal W=\prod_{t\in\mathcal T}\mathcal W_t.\qquad\text{(94)}
$$

截止损失的 CVaR 建模参考 Han 等（2026）[@@REF16@@]，损失量由式（21）确定。

式中，$\mathcal N_{\mathrm{RE}}$ 为新能源接入节点集合；非新能源节点的 $\widehat W_{n,t}$、$\omega_{n,t}$ 及误差上下界均取零。$\omega$ 及其上下界的单位均为 MW。每个任务样本表示覆盖各中心和调度时段的一条可能到达误差轨迹，样本编号不代表实际发生顺序。样本用于近似任务损失分布，运行时只能观察已经到达的任务信息。整体截止未完成量记为 $H_e=\sum_{u\in U}H_{u,t_D,e}(x^c)$，以任务为单位，并按截止损失的 CVaR 模型计算，调用与无迁移状态的损失不相加。对每个任务样本，电网约束均须在新能源箱式集合内成立，无须设定两类误差的联合概率分布。

## 5.2 备用调用与网络约束的鲁棒对应式

区域新能源误差上下界为

$$
\underline\Omega_{a,t}=\sum_{n\in\mathcal N_a\cap\mathcal N_{\mathrm{RE}}}\underline\omega_{n,t},\qquad
\overline\Omega_{a,t}=\sum_{n\in\mathcal N_a\cap\mathcal N_{\mathrm{RE}}}\overline\omega_{n,t}.\qquad\text{(95)}
$$

由于 $\mu_{g,t}\ge0$，式（87）的备用调用和跨时段爬坡约束对式（94）的箱式集合内所有误差成立，当且仅当

$$
\left\{\begin{aligned}
\delta_{g,t,e}^{\sigma,\xi}-\mu_{g,t}\underline\Omega_{a(g),t}
 \le r_{g,t}^{+}+\mathbf 1_{\{\sigma=c\}}R_{\mathrm{gen},g,t},\\
\delta_{g,t,e}^{\sigma,\xi}-\mu_{g,t}\overline\Omega_{a(g),t}
 \ge-r_{g,t}^{-},\\
P_{g,t}-P_{g,t-1}+\delta_{g,t,e}^{\sigma,\xi}-\delta_{g,t-1,e}^{\sigma,\xi}
-\mu_{g,t}\underline\Omega_{a(g),t}
+\mu_{g,t-1}\overline\Omega_{a(g),t-1}
\\  \le v_{g,t-1}RU_g\Delta t+(v_{g,t}-v_{g,t-1})P_g^{\min}
+(1-v_{g,t})P_g^{\max},\\
P_{g,t-1}-P_{g,t}+\delta_{g,t-1,e}^{\sigma,\xi}-\delta_{g,t,e}^{\sigma,\xi}
-\mu_{g,t-1}\underline\Omega_{a(g),t-1}
+\mu_{g,t}\overline\Omega_{a(g),t}
\\  \le v_{g,t}RD_g\Delta t-(v_{g,t}-v_{g,t-1})P_g^{\min}
+(1-v_{g,t-1})P_g^{\max}.
\end{aligned}\right.\quad \sigma\in\{0,c\}.
$$

EQNUM96

式（96）前两行以区域误差端点检验备用调用量，后两行按相邻时段误差的最不利组合检验机组爬坡。初始时段以前的出力为已知值，并约定相应 $\delta$ 和 $\Omega$ 为零。由于式（86）规定各区域的参与系数之和为 1，式（88）中的新能源误差与机组仿射调整在功率平衡中相互抵消，因而其确定性部分只需在零误差处校验。令 $n(g)$ 为机组 $g$ 的接入节点，$a(n)$ 为节点 $n$ 所属区域。线路灵敏度、无预测误差时的参考潮流及实际潮流合写为

$$
\left\{\begin{aligned}
A_{l,n,t}
 =G_{l,n}-\sum_{g\in\mathcal G_{a(n)}}G_{l,n(g)}\mu_{g,t},
\qquad n\in\mathcal N_{\mathrm{RE}},\\
F_{l,t,e}^{\xi,\sigma}
 =\sum_{n\in\mathcal N}G_{l,n}\left[
\sum_{g\in\mathcal G_n}(P_{g,t}+\delta_{g,t,e}^{\sigma,\xi})
+\widehat W_{n,t}-D_{n,t,e}(x^\sigma)\right],\\
F_{l,t,e}^{\sigma}(\omega)
 =F_{l,t,e}^{\xi,\sigma}
+\sum_{n\in\mathcal N_{\mathrm{RE}}}A_{l,n,t}\omega_{n,t}.
\end{aligned}\right.\quad l\in\mathcal L, \sigma\in\{0,c\}.\qquad\text{(97)}
$$

式中，$A_{l,n,t}$ 的第一项表示新能源在节点 $n$ 增加 1 MW 注入的直接潮流影响，第二项表示同一区域机组按参与系数降低出力的影响。式（89）对所有 $\boldsymbol\omega_t\in\mathcal W_t$ 成立的线路上、下限条件分别为

$$
F_{l,t,e}^{\xi,\sigma}
+\sum_{n\in\mathcal N_{\mathrm{RE}}}\max\{A_{l,n,t}\underline\omega_{n,t},
A_{l,n,t}\overline\omega_{n,t}\}
\le\overline F_l,\quad \sigma\in\{0,c\},\qquad\text{(98)}
$$

$$
F_{l,t,e}^{\xi,\sigma}
+\sum_{n\in\mathcal N_{\mathrm{RE}}}\min\{A_{l,n,t}\underline\omega_{n,t},
A_{l,n,t}\overline\omega_{n,t}\}
\ge\underline F_l,\quad \sigma\in\{0,c\}.\qquad\text{(99)}
$$

常规线路与联络线路均采用上述鲁棒对应式。实施时对最大值、最小值引入线性辅助变量；参与系数为决策变量时，$A_{l,n,t}$ 对其保持仿射关系。调用增量潮流与两状态网络约束采用同一任务样本、新能源误差和网络参数。

## 5.3 多割 Benders 分解的扩展形式

以下给出适用于进一步扩大任务样本规模的分解表述。第 6 章现有数值结果由归一化混合整数模型直接求解获得，并在固定整数决策后求连续 SCED；本文尚无多割 Benders 程序的计算结果，因此不以本节推导声称分解算法已获速度或收敛优势。

申报前以第3章的可行计划序列评价成本，固定各档报价、容量上限及其对应路径和服务时段；联合出清再选择实际中标档位、迁移量和到达时段。实际迁移计划是各任务样本共用的事前决策，处理安排与机组调整按已观察到的信息执行。令 $h_t(e)$ 表示样本 $e$ 截至时段 $t$ 已观察到的任务到达历史；时段 $t$ 开始处理前，当前到达量可被观察，未来时段的到达量尚不可知。主问题的共同决策 $X$ 包括机组启停、基态出力、备用中标容量、参与系数、迁移方案，以及按历史 $h$ 索引的处理量 $\bar p_{u,t,h}^{c}$ 和机组调整基准 $\bar\delta_{g,t,h}^{\sigma,\xi}$。当 $h_t(e)=h_t(e')$ 时，样本 $e$ 与 $e'$ 共用同一个 $\bar p_{u,t,h}^{c}$；实际到达量不同后，后续处理量可以不同。机组调整基准同样满足非预见性：

$$
\delta_{g,t,e}^{\sigma,\xi}
=\bar\delta_{g,t,h_t(e)}^{\sigma,\xi},
\qquad
h_t(e)=h_t(e')
 \Longrightarrow\
\delta_{g,t,e}^{\sigma,\xi}=\delta_{g,t,e'}^{\sigma,\xi}.
\qquad\text{(100)}
$$

其中，$\bar\delta$ 允许为负，新能源误差仍由式（87）的仿射项响应。迁移量在每个样本下均不得超过当时可用的任务量。

设 $q_e$ 为样本 $e$ 的截止损失下界，$\eta$ 为 VaR 分位阈值，$z_e$ 为非负超额损失。令 $\mathcal C_{\mathrm{opt},e}$、$\mathcal C_{\mathrm{fea},e}$ 分别为已生成的最优性割与可行性割集合。主问题写为

$$
\begin{gathered}
(\mathrm{MP})\quad\min_{X,\eta,\boldsymbol z,\boldsymbol q}\quad
 C_{\mathrm{market}}(X)\quad
\end{gathered}
$$

见式（59）

s.t. 
 X 满足式（5）、（9）、（26）、（37）、（60）—（81）、（83）、（86）、（100）的共同决策约束,

$$
\begin{gathered}
 z_e\ge q_e-\eta,\quad z_e\ge0,\quad q_e\ge0,\quad e=1,\ldots,L,\\ \eta+\frac{1}{(1-\theta)L}\sum_{e=1}^{L}z_e\le\psi,\\ q_e\ge\pi_{e,j_{\mathrm{cut}}}^{\mathsf T}(b_e-T_eX),\quad j_{\mathrm{cut}}\in\mathcal C_{\mathrm{opt},e},\\ \rho_{e,j_{\mathrm{cut}}}^{\mathsf T}(b_e-T_eX)\le0,\quad j_{\mathrm{cut}}\in\mathcal C_{\mathrm{fea},e}.
\end{gathered}
$$

EQNUM101

式（84）中的逐样本可兑现容量由子问题校验。主问题固定迁移方案，并为每一种已观察到的历史确定相应处理量；同一历史下不因样本编号不同而改变处理量。$q_e$ 经迭代生成的割形成样本损失 $H_e$ 的下界。全部必要的割生成后，$q_e\ge Q_e(X)$；以子问题最优损失作为 $H_e$ 时，可取 $q_e=H_e$。$\psi$ 的单位为任务。

给定 $X$，样本 $e$ 的子问题覆盖全部调度时段，以截止未完成任务量为目标：

$$
\begin{gathered}
(\mathrm{SP}_e)\quad Q_e(X)=\min_{Y_e}\quad
 H_e=\sum_{u\in U}H_{u,t_D,e}(x^c)
\end{gathered}
$$

s.t. 
 式（12）—（23）的队列、任务守恒与处理上限约束,

式（1）—（4）、（9）、（26）、（33）—（36）、（40）及（58）的功率、迁移与能耗关系,

式（84）、（85）、（87）—（92）的两状态负荷与网络约束,

式（96）、（98）—（99）的新能源鲁棒对应式,

$$
\begin{gathered}
 p_{u,t,e}^{0}=\bar p_{u,t,h_t(e)}^{0},\qquad
p_{u,t,e}^{c}=\bar p_{u,t,h_t(e)}^{c},\\ \delta_{g,t,e}^{\sigma,\xi}=\bar\delta_{g,t,h_t(e)}^{\sigma,\xi},\qquad\sigma\in\{0,c\},
\end{gathered}
$$

对给定样本 e 检验相应的两状态队列与网络可行性.

EQNUM102

$Y_e$ 包含各样本的连续处理量副本、队列余量、机组调整量及损失变量 $H_e$。无迁移处理量 $\bar p_{u,t,h}^{0}$ 由既定、仅使用已观察信息的基线规则确定，不作为提高备用容量的自由决策。迁移调用处理量在主问题中按历史索引选定，子问题中的处理量副本须等于对应的 $\bar p_{u,t,h}^{c}$。机组调整量副本等于主问题按历史确定的调整基准。无迁移状态的迁移量为零，调用状态使用主问题给定的迁移方案；两状态分别维护队列、在途量和截止损失，并执行式（20）的任务守恒。第五章的总体风险仅使用调用状态损失 $H_e$，不叠加无迁移状态损失。名义样本 $e=0$ 单独按式（22）检验两状态的截止要求，不计入 $e=1,\ldots,L$ 的 CVaR 等权样本。风险损失与网络节点负荷由同一样本的处理安排计算。

固定 $X$ 后，子问题检验共同计划在样本 $e$ 下的队列与网络可行性，并计算调用计划的截止未完成任务量；处理量和机组调整基准均由主问题按历史确定，子问题不独立重选。为构造 Benders 割，将允许为负的调整量表示为两个非负变量之差：

$$
\delta_{g,t,e}^{\sigma,\xi}
=\delta_{g,t,e}^{\sigma,\xi,+}-\delta_{g,t,e}^{\sigma,\xi,-},
\qquad \delta_{g,t,e}^{\sigma,\xi,+},\delta_{g,t,e}^{\sigma,\xi,-}\ge0.
\qquad\text{(103)}
$$

所有物理关系与副本等式均使用两部分之差，不施加互斥或互补约束。其他有符号的子问题分量采用相同转换，得到非负变量向量 $\widetilde Y_e$，标准形式为

$$
\begin{aligned}
Q_e(X)=\min_{\widetilde Y_e}\quad  \widetilde c_e^{\mathsf T}\widetilde Y_e\\
\mathrm{s.t.}\quad  \widetilde W_e\widetilde Y_e\ge b_e-T_eX,\\
 \widetilde Y_e\ge0.
\end{aligned}\qquad\text{(104)}
$$

其中，$\widetilde W_e$、$T_e$ 分别为转换后连续变量与共同决策的约束系数矩阵，$b_e$ 为包含样本任务到达量的已知右端向量，等式以两个相反方向的不等式表示。原自由变量的系数列 $w_\delta$ 和目标系数 $c_\delta$ 分别转换为 $w_\delta,-w_\delta$ 与 $c_\delta,-c_\delta$，因此净调整量与子问题最优值保持等价。截止损失目标中机组调整量的直接系数为零。

转换后的对偶可行域为 $\pi\ge0$、$\widetilde W_e^{\mathsf T}\pi\le\widetilde c_e$。正、负两列对应的不等式合为 $w_\delta^{\mathsf T}\pi=c_\delta$，恢复原自由变量对应的对偶等式。

求解子问题后，利用式（104）的对偶最优解 $\pi_{e,j_{\mathrm{cut}}}$ 生成损失下界约束；若式（104）不可行，则利用其对偶极射线 $\rho_{e,j_{\mathrm{cut}}}$ 生成可行性约束：

$$
q_e\ge\pi_{e,j_{\mathrm{cut}}}^{\mathsf T}(b_e-T_eX),\qquad
\rho_{e,j_{\mathrm{cut}}}^{\mathsf T}(b_e-T_eX)\le0.\qquad\text{(105)}
$$

若实现该分解方法，应交替求解主问题与各样本子问题，直至采购目标的上下界之差达到设定容差。其构造参考 Laporte 与 Louveaux（1993）[@@REF44@@] 及 Noyan（2012）[@@REF45@@]，并结合跨时段队列和 CVaR 约束进行调整；与直接求解结果的一致性及计算性能仍需另行验证。

## 5.4 SCED 求解与价格校验

定价模型中的机组调整量保留其有符号变量域；若求解器采用非负标准形式，可按式（103）等价转换，不改变固定可行域下的最优费用及有效备用需求对偶价格集合。固定全部离散选择后，队列及功率关系为线性关系；新能源箱式集合的端点为给定参数，鲁棒约束中的最大值、最小值采用第五章的线性辅助变量表示，CVaR 采用线性形式。结合凸电能量费用与给定量价档位，式（93）构成连续凸定价模型。启动费用在该阶段为常数，不影响边际价格。

求解式（93）后，从分区备用需求约束提取最优乘子，并按式（82）形成结算价格。实施时可在固定离散决策后求解包含全部任务样本和鲁棒对应式的完整连续模型；原混合整数主问题的松弛对偶值，以及式（105）中用于生成任务损失割的 $\pi_{e,j_{\mathrm{cut}}}$、$\rho_{e,j_{\mathrm{cut}}}$，均不直接作为备用价格。若原联合模型已达到全局最优，定价模型的最优费用应与其一致，但存在多重最优解时连续资源配置可不同。

在单区域、可分割报价档位且无其他耦合约束的情形下，价格可与边际中标档位报价一致；容量、爬坡、网络或跨时段约束生效时，不能仅按最高中标报价确定价格。后续数值实现应在其他输入和离散决策固定时，小幅增加 $D_{a,t}^{+}$，检验最优费用增量是否在局部可微区间内近似等于 $\rho_{a,t}^{+}\Delta D_{a,t}^{+}$；档位交界或退化点可能存在多个有效对偶价格，应报告所采用的取值。

# 6 仿真分析

本章以改进的 IEEE 14 节点系统为算例，检验跨区域任务迁移形成虚拟备用的可兑现性与经济性。首先固定电网、机组、任务及新能源输入，比较常规备用、数据中心需求响应以及跨区域联合体的出清结果；随后改变通信和接收侧资源条件，分析虚拟备用产生的边界；最后考察任务与市场参数变化，并核算联合体成员收益。除特别说明外，交易周期为 15 min，考察时段为 96 个。

既有确定性量价撮合算例与本章网络约束联合出清的参数、目标及结算口径不同，其历史结果单独归档，不参与新版数值比较。本章所有数值均应由同一组 CSV 结果复核；尚未完成的工况不以预期趋势填充。

## 6.1 算例系统与数据来源

### 6.1.1 电网、机组与备用需求

在 IEEE 14 节点拓扑上划分三个区域：节点 1、2、5 属于区域 1，节点 3、4 属于区域 2，节点 6—14 属于区域 3。区域 3 是任务迁出与备用需求所在区域，区域 1 是任务接收区域。机组容量、分段电能量报价及备用报价以蔡帜等（2023）[@@REF43@@]所附参数为起点，按算例规模缩放；机组爬坡与线路限额另作研究性标定，须在表 1 中注明，不能视为 IEEE 标准算例的原始额定值。所有场景共用相同的电网、机组初始状态、风电盒式不确定集和任务样本。直流潮流与机组出力、备用裕度及跨时段爬坡约束同时进入 SCUC；固定整数决策后求解连续 SCED，以区域备用需求约束的对偶量计算备用价格。

数值实现中，功率、备用和网络响应变量以100 MW为尺度，任务处理量、迁移量及CVaR辅助变量以10万个任务为尺度，采购目标以1万元为尺度；二元选择和风电参与比例保持无量纲。SCED复制同一线性模型并固定整数变量，价格和成本输出再恢复到MW、任务和元。完整S3联合模型的22类变量清单及已导出目标的尺度核对见 `normalized_variable_inventory.csv`；该清单检查变量类别和换算，不代替逐式量纲审阅。

**表 1 改进 IEEE 14 节点算例的主要设置**

| 项目                    | 设置                               | 参数性质                   |
| ----------------------- | ---------------------------------- | -------------------------- |
| 调度周期与时段数        | 0.25 h，96 时段                    | 模型设定                   |
| 区域 3 与外部联络线限额 | 每线 30 MW                         | 研究性线路限额             |
| 其他线路限额            | 每线 150 MW                        | 研究性线路限额             |
| 基准正备用需求          | 区域 1、2 各 5 MW；区域 3 为 35 MW | 对照组固定输入             |
| 基准负备用需求          | 三区域各 5 MW                      | 对照组固定输入             |
| 风电接入                | 节点 3，算例容量 40 MW             | 原始功率曲线缩放           |
| 机组爬坡                | 缩放后的文献参数乘以 2.5           | 风电盒可行性校准，非原始值 |

### 6.1.2 数据中心任务与风电不确定性

选取多条 24 点数据中心**逐小时电量**曲线作为模板，线性重构为 96 点功率，并在每个整点小时内校正，使四个 15 min 电量之和与原小时电量一致。12 个中心分属三个联合体，每个联合体含两个迁出中心和两个接收中心。中心固定功率按曲线最小功率的一定比例设定；任务处理速率与功率的映射系数 $\alpha_u$ 依旧版任务单位条件校准。仅由总用电曲线不能唯一辨识任务量或 $\alpha_u$，故任务样本和映射参数均属于条件重构，不称为实测任务日志。

所有任务在初始时段作为同一批次到达，共享截止时间；20 个等权扰动样本用于考察任务量变化，名义样本单独用于申报与计划。未迁移任务可以在截止约束内调整执行时间，但其时间转移不计入空间虚拟备用。已迁移任务须在到达目的端后才能支撑源端交付，同一任务在同一样本内不能重复支撑多个交付时段；目的端实际处理和接收恢复导致的新增负荷，由联合体在相应时段购买的机组配套正备用覆盖。通信到达区间的两端各留 $10^{-4}$ 个时段的保守数值裕度，求解可行性容差设为 $10^{-9}$；每个正式出清解均按实际传输时长复核到达时段，未通过复核的解不作实验结果。

风电盒式不确定集由 1,059 个有效单日 96 点出力序列构造。以此前 28 个有效日的同一时段均值形成研究预测，再由校准集预测残差的分位数给出各时段上下界，并限制在物理出力范围内。训练、校准和留出检验分别使用 635、211、213 个有效日。90% 是边际区间的校准目标；留出集边际覆盖率约为 83.46%，整日联合覆盖率约为 19.72%，因此不能将该盒式集合解释为具有 90% 的整日联合覆盖保证。

### 6.1.3 成本与可追溯性

迁移附加用电按实际发送及接收时段计费，任务截止风险由样本 CVaR 映射为货币成本。迁移能耗采用 De Maio 等[@@REF52@@]关于传输与迁移流程的建模思路，但单位数据量能耗并未由该文献直接确定为本算例所用数值。算例发送端与接收端各取0.00125 kWh/GB，合计0.0025 kWh/GB，系由初始合成任务费用反推的研究设定，并非[@@REF52@@]的实测系数。跨区域数据中心迁移研究[@@REF55@@]报告2021年平均700 km骨干网传输电耗强度估计值0.001 kWh/GB，并基于专线网络设备模型估计新建线路可达0.00003 kWh/GB；其骨干网或专线口径与本文包含检查点、发送、接收及恢复的双端设施口径不同，不能以这两个数字直接标定本文两端系数。任务样本扰动、需求响应补偿和风险系数同样属于明确披露的研究设定；文献和政策资料分别用于机制与适用边界核对，不将特定设备试验值或政策上限直接当作普遍市场参数。各输入的原始文件、转换关系和校准状态应随结果 CSV 一并保存。

## 6.2 对照场景与评价指标

### 6.2.1 场景构成

表 2 给出各对照组。S0 用于固定无迁移负荷的网络基准核验；S1 使数据中心在不迁移条件下参与常规需求响应；S2 和 S3 均引入三个跨区域联合体，唯一预设差别为通信链路带宽。各联合体申报同一套事前可行报价档位，出清时由任务、机组和网络约束共同决定可兑现容量。为了考察联合体数量的作用，后续在相同物理资源和任务条件下另设单联合体及成员集合消融；不以旧确定性模型的场景 2 代替新版单联合体结果。

**表 2 对照组与受控变化**

| 场景 | 数据中心参与方式     | 联合体 | 带宽系数 | 比较目的               |
| ---- | -------------------- | ------ | -------: | ---------------------- |
| S0   | 固定无迁移负荷       | 0      |   不适用 | 电网与机组基准核验     |
| S1   | 不迁移，常规需求响应 | 0      |   不适用 | 数据中心外部收益选择   |
| S2   | 空间迁移与联合备用   | 3      |      0.1 | 带宽较窄时的中标与交付 |
| S3   | 空间迁移与联合备用   | 3      |      1.0 | 仅放宽带宽后的变化     |

S1 的需求响应收益按独立优化的需求响应资源池计算，随后检查该功率轨迹在同一电网与风电盒条件下的可行性。研究性需求响应事件设于 10:00—12:00，负荷下调补偿为 200 元/MWh，每个资源池的调节上限取平均基线功率的 10%，并允许任务在事件前提前处理、事件后回补。上述价格和容量限制是为形成可比外部选择而设定的算例参数，不代表通行市场均价。它与联合体联合出清的目标函数及外部补偿支付口径应分别报告；当前网络可行性检查不能自动视为完整的统一市场 S1 结果。

为补齐统一市场对照，另建立三资源池 DR 调节、样本任务队列与归一化 SCUC、电网络及风电盒的联合模型；该模型禁止空间迁移，仅允许在 10:00—12:00 付费时窗下调负荷，并将名义 DR 补偿计入采购目标。该内生 S1 与先优化资源池、再固定轨迹校核电网的算例口径不同。

### 6.2.2 指标与比较口径

逐场景报告系统联合采购目标值、常规与虚拟备用中标容量、区域备用价格、数据中心处理与迁移量、目的端新增负荷及配套备用、截止损失、求解时间与最优性间隙。跨场景成本比较只在备用需求、任务、机组和网络输入一致时进行。联合体总收入按源区域中标备用容量与该区域结算价格计算；DCO 净收益应扣除实际迁移与风险成本，并与同一资源池的需求响应收益比较。GO 收入按论文分摊规则核算，其真实利润还须以核实的发电成本评价；仅用备用报价扣除所得结果标为“报价成本代理”。逐时收入分摊可能使 GO 在源端收入结束后继续承担配套成本，此类负收益须如实列出。

市场效率需区分采购目标值、市场实际结算支付与真实资源成本。边际价支付是主体间转移，不能直接当作社会资源消耗。若成本差小于 SCUC 的求解间隙所对应的金额，不据此判断降本。图表以保存的 CSV 为唯一数值来源，每张图的图题和正文均对应一个明确的研究问题。

## 6.3 已完成工况的结果与边界

### 6.3.1 固定负荷、需求响应与基准带宽

当前固定负荷网络校准 S0 的目标值为 3,468,992.53 元；三个数据中心资源池独立优化的需求响应收入分别为 3,624.37 元、3,918.08 元与 3,685.11 元。把对应需求响应轨迹代入网络模型后，机组与线路约束均可行，采购目标值为 3,476,309.93 元。两项目标值未包含相同口径的外部需求响应补偿，故不能简单以两者相减评价需求响应的社会净收益。

附图 S1 将这一对照分解为负荷轨迹、资源池能量、外部收入和采购目标变化。名义样本中，三个资源池在付费时窗合计下调 56.14 MWh，其中事件前提前处理 11.89 MWh、事件后回补 44.25 MWh；按 200 元/MWh 计算的名义补偿合计为 11,227.56 元。固定该 DR 轨迹后的网络采购目标比 S0 高 7,317.41 元。前者是数据中心获得的外部补偿，后者是网络模型的采购目标差额，两者口径不同；该比较仅证明所设轨迹在同一网络算例中可执行并展示其成本与收益分布，不能视为统一市场内生优化的 S1 或社会净收益结论。两组网络算例已用当前输入重跑并取得最优解，输入哈希逐项匹配；独立 CSV 复核覆盖 24,192 条任务轨迹的守恒、处理上限、功率调节恒等式、资源池容量、名义补偿和等量回补。该复核未独立重建电网鲁棒约束。

统一市场内生 S1 采用同一组机组、任务样本和电网输入重新优化。经修正事件外免费下调的建模漏洞后，双单纯形求解的 SCUC 达到 0.1% 精度，固定整数 SCED 取得最优解；含 DR 补偿的联合采购目标为 3,461,096.18 元，比 S0 低 7,896.35 元。其中，电能量与备用采购项较 S0 低 9,315.60 元，名义 DR 补偿为 1,419.25 元，二者相抵得到上述差额。付费时窗名义下调 7.10 MWh，全部发生在规定时窗内；事件前提前处理 6.25 MWh，事件后回补 0.85 MWh。三个资源池的内生 DR 补偿依次为 982.82、262.12、174.31 元，低于各自独立优化的 DR 收入。这表明独立资源池的最大收入不能直接代替统一市场内生结算。逐样本任务、调节方向、池容量、名义补偿和等量电量已通过 CSV 独立复核；另外，96 时段的名义功率平衡、PTDF 线路潮流、机组爬坡和区域备用也由导出 CSV 独立复算，分段电能量、启机、备用及 DR 补偿重建的 SCED 目标误差小于 10⁻⁷ 元。另以相同输入重新导出 21 个样本、96 时段、8 台机组的 16,128 条风电分担与再调度记录，独立重建盒式误差支撑值、最坏线路潮流、机组出力及爬坡约束；该无联合体 S1 状态的最大线路超限量仅约 3.2×10⁻¹⁴ MW，数值精度内通过。此项核验限于 S1；S2/S3 的代表性联合体工况另按正常与调用双状态独立复核，见下文。此处的 7,896.35 元是同输入、含补偿的模型采购目标差，不等于社会资源成本或市场实际结算支付的改善。

![附图 S1：固定 DR 轨迹的网络校核与费用口径](../outputs/Figures/ch6/S0_S1_DR_network_check.png)

![附图 S1a：统一市场内生 S1 的任务调节、采购目标分解与资源池收入](../outputs/Figures/ch6/S1_eventonly_120s_market_result.png)

S2 与 S3 的三个联合体均未中标虚拟备用。将带宽从基准链路的 0.1 倍放宽至 1 倍，在该备用需求及报价条件下没有改变出清结果。S2 与 S3 的固定整数 SCED 目标值分别为 3,468,992.53 元和约 3,468,992.19 元；后者与 S0 约 0.334 元的差额小于求解间隙对应的金额，不足以说明系统成本下降。与含补偿的内生 S1 相比，两者的模型采购目标分别高约 7,896.35 元和 7,896.02 元。因此，基准备用需求下并无证据表明虚拟备用优于常规 DR；后文提高备用需求的工况须另按相同条件评价。基准 S2/S3 均已针对正常与调用双状态完成独立风电盒网络审计，数值精度内通过。服务时段源区域正备用价格为 30 元/MWh，而 DCO 分量报价约 78.61—85.56 元/MWh，且尚需考虑目的端机组配套费用与报价加成。该价差提示联合体在当前市场条件下缺乏报价竞争力，但网络、任务与跨时段约束亦可能影响中标，单凭价差不能判定唯一原因。图 2 同时给出中标量、求解精度范围及价格对照。

![图 2：S2与S3虚拟备用中标量、成本判断边界及源区服务时段价格](../outputs/Figures/ch6/baseline_bandwidth_fixed_outcome.png)

### 6.3.2 备用需求提高的诊断工况

在 S3 的其余输入保持不变时，先将区域 3 正备用需求由 35 MW 提高至 70 MW 与 87.5 MW。三个联合体仍均未中标，联合体收入为零，说明这些已计算需求点尚不足以改变当前中标结果。继续将需求提高至 105 MW，CRVRC-1 中标 10 MWh，CRVRC-2、CRVRC-3 仍未中标；服务时段源区价格升至 230—247.19 元/MWh，出现两条正迁移记录。CRVRC-1 的备用结算收入为 2,342.98 元，DCO 按现有逐时分配规则取得 1,065.70 元，扣除迁移成本后约 1,034.69 元，比同资源池的需求响应收益低约 2,589.68 元。GO 按报价成本代理估算的利润约为 9.89 元；该数值很小，且不代表核实后的实际利润。故“提高备用需求可使虚拟备用中标”仅在 3 倍需求这一点得到支持，不能推出成员收益均高于外部选择。不同需求工况的系统目标值不直接比较降本幅度。

图 3 展示该诊断点三家联合体的中标电量、CRVRC-1 的连续交付时段及源区价格与 DCO 报价分量。CRVRC-1 虽已交付，另外两个联合体仍为零；图中 DCO 报价仅为联合体申报费用的一部分，不等于计入目的端配套后的完整边际成本。

![图 3：三倍源区正备用需求下的联合体中标与价格诊断](../outputs/Figures/ch6/diag_demand3_bw1_fixed_market_diagnostic.png)

独立读取该工况的出清、任务归属与处理轨迹后，逐档中标量与联合体容量、迁移任务的单次归属、各样本源端净削减与目的端逐时配套以及收入分摊均在数值容差内一致。这是对导出结果的交叉核验；该 105 MW 工况的 21 样本、96 时段、正常与调用双状态已另从导出 CSV 独立复算风电盒支撑、网络潮流和机组约束，数值精度内通过；真实发电成本仍需单独核实。

图 4 将 DCO 净收益与同一资源池的需求响应收益并列，同时列示 GO 获得的分配收入及其备用报价成本代理。CRVRC-1 虽已中标，DCO 净收益仍低于需求响应；GO 分配收入仅比报价代理成本高约 9.89 元。CRVRC-2、CRVRC-3 未中标，其 DCO 虚拟备用收入为零。该结果说明仅提高系统备用需求尚不足以保证成员参与激励，亦提示逐时分配规则和目的端配套费用需要进一步检查。

![图 4：三倍备用需求下联合体成员收益与需求响应外部选择](../outputs/Figures/ch6/diag_demand3_bw1_fixed_member_comparison.png)

继续提高需求至基准的 3.5 倍（122.5 MW）和 3.55 倍（124.25 MW），联合体总中标量分别为 45 和 48.5 MWh，CRVRC-2 分别取得 9 和 12.5 MWh，CRVRC-3 仍未中标。前一点的 CRVRC-1、CRVRC-2 数据中心净收益分别约为 3185.19 和 814.10 元，均低于相应需求响应外部选择；GO 按报价成本代理的利润分别约为 802.19 和 81.29 元。后一需求点的两家数据中心净收益仍低于需求响应，且 CRVRC-2 的 GO 报价成本代理利润约为负 635.90 元，说明中标量增加并不保证各成员获得足够收益。3.625 倍、3.75 倍及 4 倍需求的求解状态均为不可行。图 5 只显示已求解离散点，不对中间需求作插值；不可行点不填零，也不能外推为带宽或联合体机制失效。三个不可行点可由时段0的区域3正备用容量必要条件直接解释：C1、C2 的半小时响应上限各为50 MW，C3受申报上限约束为26 MW，直接备用最多126 MW；联合体仅在时段40—47服务，时段0虚拟备用为零。3.625、3.75、4倍需求在时段0分别要求126.875、131.25、140 MW，超过该上限0.875、5.25、14 MW。该计算与三个求解状态及IIS中的时段0约束一致；IIS本身为非最小集合，不能用于进一步归因。

为与常规 DR 作同需求对照，将 S1 的区域 3 正备用需求也设为 122.5 MW，其他任务、机组及网络输入保持不变。该内生 S1 在已导出调度中没有付费 DR 下调，固定整数 SCED 最优；SCUC 在 0.0993% 间隙停止，可行目标为 3,950,112.64 元、最优下界为 3,946,190.04 元。补算相同需求下的窄带宽 S2 后，其虚拟备用中标10.18 MWh，SCUC间隙0.0981%，可行采购目标3,949,587.91元、最优下界3,945,712.27元；宽带宽 S3 中标45 MWh、采购目标3,947,647.55元。三组已导出调度的目标值依次下降，但 S1、S2 的最优性区间均跨过 S3 目标，不能据此判定前两组与 S3 的严格采购成本差额。S2 与 S3 仅改变带宽，放宽带宽不会缩小数学可行域；当前数据可确认同一算例的已导出虚拟备用量增加，尚不能证明最优采购目标严格下降。零联合体对照的最优下界为 3,948,547.21 元，高于 S3 目标约 899.66 元；在这一模型采购口径下，三成员相对零成员的降幅具有求解界支持。附图 S1b 用区间和中标量并列比较四种参与方式。高需求 S1 的任务守恒、事件时窗、资源池容量、导出价格和名义网络条件已通过 CSV 审计；采购目标从分段电能量、启机、备用及 DR 补偿独立重建，误差小于 10⁻⁷ 元。相同高需求 S1 的全部样本再调度及 S2、S3 的正常与调用双状态均通过独立风电盒网络审计；三组任务与结算 CSV 审计亦通过。审计范围限于已导出工况，不等于真实社会福利比较。

![附图 S1b：相同高备用需求下常规备用、内生DR、窄带宽及宽带宽联合体的采购目标区间与中标量](../outputs/Figures/ch6/S1_S2_S3_high_demand_bounds.png)

窄带宽 S2 中，CRVRC-1/2 的数据中心净收益分别比独立 DR 低2364.20/3212.63元，两家配套机组按备用报价成本代理计算的利润分别为−205.51/−262.74元；宽带宽 S3 对应的数据中心差额为−439.18/−3103.98元，机组报价代理利润为+802.19/+81.29元。带宽放宽后的这份调度改善了两家配套机组的代理收入覆盖，并显著缩小 CRVRC-1 数据中心相对 DR 的缺口，但仍未使任一数据中心跨过独立 DR 收益门槛。上述是不同可行调度的成员结算，不保证成员收益随带宽连续变化，也不代表机组真实利润。

为说明外部 DR 补偿对参与激励的影响，固定上述两份联合体出清与收入分配，仅将独立 DR 名义收入表示为补偿价与事件下调电量的乘积。CRVRC-1/2 的独立 DR 下调电量分别为18.12/19.59 MWh，逐池与200元/MWh基准收入对账。由“已导出 DCO 净收益÷该池 DR 下调电量”得到数据中心盈亏平衡补偿价：S2分别为69.54/36.01元/MWh，S3分别为175.77/41.56元/MWh。基准200元/MWh高于四个阈值，因此两份已导出调度中的数据中心均不优于独立 DR；CRVRC-3未中标，没有正备用参与临界价。S2的两家配套机组还存在报价成本代理亏损，降低 DR 补偿也不能单独保证双方自愿参与。附图S1d是**固定出清的事后财务边界**；若改变 DR 补偿会影响事前报价和市场选择，须重新求解，不能把图中的阈值当作新市场均衡结果。

![附图 S1d：固定联合体出清下数据中心收益与独立DR相等的补偿临界价及机组代理盈亏](../outputs/Figures/ch6/DR_price_break_even_fixed_market.png)

在总备用收入不变的条件下，还可检验联合体内部重新分配收入是否足以同时满足双方参与约束：DCO 分得收入至少覆盖其 DR 外部选择、迁移和增量风险成本，GO 分得收入至少覆盖其备用报价成本代理。两端可分配收入区间的宽度即双方同时满足该代理条件的剩余空间。3.5 倍需求时，CRVRC-1 的剩余空间约为 363.01 元，说明现有分配规则虽未使 DCO 优于 DR，但在该代理口径下存在另一种可行分配；CRVRC-2 则缺口约 3022.69 元，即使调整内部分配也不足以同时满足双方。3.55 倍需求时，两者分别约为正 483.80 元和负 2634.91 元。这些数值见 `incentive_feasibility_bounds.csv`，仍以 GO 报价而非真实增发成本为基准，不能推断实际合同已满足参与约束。

将该条件应用于相同3.5倍备用需求的S2和S3，可排除需求水平差异：窄带宽S2中CRVRC-1/2的双边参与缺口分别为2569.71/3475.36元；放宽带宽后的S3分别为正363.01元和缺口3022.69元（附图S1e）。因此，该组可行调度中带宽放宽使CRVRC-1首次具备通过收入重分配同时覆盖双方外部选择的代理空间，但现行分配下该中心仍低于独立DR收益；CRVRC-2即使重分配也仍有缺口，CRVRC-3未中标。上述空间是固定出清收入及GO报价成本代理下的必要条件，不是实际机组利润或带宽变化的连续响应。

为明确GO成本口径，再按各中标时段的计划出力与五段能量报价，计算“配套备用全部调用、其余调度不变”时从计划出力增加至计划出力加配套容量的增量能量报价成本。S2中CRVRC-1/2分别约为2013.39/1065.67元，S3分别约为9725.84/3049.92元，逐时结果见 `GO_conditional_activation_periods.csv`。该假设并未执行市场再出清，可能需要其他机组、电网和任务调度随之调整；备用容量收入也不包含实际调用后的能量结算。因此这些金额仅为全额调用压力情景下的局部报价代理值，并非经实测的燃料费用、已发生的成本或GO真实机会成本，亦不能作为利润下界。GO参与条件仍须结合调用概率、能量结算、被挤出的其他市场收益及反事实调度进一步核算。

结算价格另受固定整数SCED的对偶退化影响。对3.5倍备用需求工况，固定已保存的2328个整数选择后重建完整归一化LP，所得采购目标与原导出值一致；区域3时段40、42、47的正备用需求分别上、下扰动0.01 MW，三个时段的局部右侧目标斜率均为302元/MWh，左侧均为230元/MWh。原导出对偶价依次为230、302、302元/MWh；同一目标值的重建LP在时段47给出263.06元/MWh，落在双向差分区间内。这表明当前逐时结算采用的是一组有效对偶价，但对偶价在这些拐点并不唯一。上述成员收益数字须理解为按已导出价格实现的结算结果；若无明确的退化价格选取规则，不宜将其视为对求解器基选择稳定的利润结论。逐时差分、目标复算及来源哈希见 `diag_demand3p5_fixed_full_SCED_price_finite_difference.csv` 与同名前缀清单。

![附图 S1f：固定整数SCED三个服务时段的局部边际费用区间与两次对偶价](../outputs/Figures/ch6/full_SCED_price_degeneracy.png)

将双向价格差分扩展到全部8个服务时段后，各时段的局部左、右斜率仍分别约为230和302元/MWh。保持中标量、迁移与风险费用、逐时成本分配权重不变，将各时段价格区间独立代入结算，可得到成员收益的保守外包络（附图S1g）：CRVRC-1数据中心净收益减独立DR收益位于−779.22至148.78元，区间跨零；CRVRC-2为−3188.16至−2948.92元，始终低于DR。CRVRC-1机组按备用报价成本代理计算的利润区间为196.72至1860.73元，CRVRC-2为−70.90至337.86元。在每一价格情景下，若允许双方重新分配该情景的联合体收入，CRVRC-1的双边代理剩余空间为−582.50至2009.50元，CRVRC-2为−3259.06至−2611.06元。因此，按原导出价格得到的CRVRC-1正剩余空间不是对价格选择稳健的结论；CRVRC-2的双边缺口在该包络下仍为负。此处逐时端点独立求和，未证明各端点能作为同一组对偶价格同时实现；GO费用仍仅为报价代理，且没有重新出清或重新安排任务。

进一步固定原整数选择，重建完整96时段SCED线性规划，并对40—47时段的区域3备用需求同时施加±0.01 MW扰动，再恢复原需求求解；基准及两次恢复后的目标值均与原SCED一致，三次求解获得相同的8时段联合价格向量。该向量与原导出向量在部分时段的价格分配不同，但两者对应的CRVRC-1、CRVRC-2联合体总收入分别均为9225.51、2306.38元。在固定中标量及逐时分账权重下，重建向量对应的CRVRC-1数据中心相对独立DR差额为−435.67元、机组报价成本代理利润为798.68元，原导出向量对应值分别为−439.18、802.19元；CRVRC-2对应差额由−3103.98变为−3097.02元，机组代理利润由81.29变为74.34元。两组实际取得的8时段联合价格向量均未使数据中心收益高于DR；CRVRC-1双边代理剩余空间为363.01元，CRVRC-2为−3022.69元。这个检验展示了退化最优解的逐时价格选择会改变成员分账，却不能将未穷尽的两组向量当成全部可能结算价格，也未确立市场价格择优规则。

为检验外包络的跨零是否来自逐时价格端点的任意拼接，以固定中标量乘逐时数据中心分账比例构造8时段联合扰动方向。完整固定整数SCED线性规划的目标函数对备用需求右端项为凸的分段线性函数，因此该方向的后向割线不高于任一基准最优对偶解的加权价格收入，前向割线不低于它。以0.01倍方向步长求解后，CRVRC-1数据中心相对独立DR收益的保守界为−453.09至−426.65元，CRVRC-2为−3106.99至−3094.41元。两家上界均小于零，故先前逐时独立外包络中CRVRC-1的正端点并不能由同一固定整数LP的最优对偶价格共同实现。这只证明**固定当前中标、分账及整数选择**时数据中心收益符号为负；若更换最优整数调度、重报价格或改变市场结算规则，须重新核算。方向差分及来源见 `diag_demand3p5_fixed_joint_price_income_bounds.csv` 和同名manifest。

![附图 S1g：服务时段价格局部外包络下的数据中心与机组参与收益](../outputs/Figures/ch6/price_envelope_member_incentives.png)

![附图 S1h：同一出清方案下两组实际取得的服务时段价格与成员收益](../outputs/Figures/ch6/consistent_price_vector_contrast.png)

![附图 S1e：相同备用需求下窄带宽与宽带宽工况的双边参与空间](../outputs/Figures/ch6/S2_S3_bilateral_incentive_same_demand.png)

![图 5：区域3正备用需求离散诊断点的联合体中标量与不可行状态](../outputs/Figures/ch6/demand_scan.png)

为避免全日同比例提高备用需求触及时段0的126 MW容量上限，再增加一组服务时窗局部需求对照：保留3.5倍需求工况其余参数，仅在时段40—47将区域3正备用需求由122.5 MW提高至127.5 MW。原工况整数解不能直接满足新增需求；120秒SCUC试跑未获得整数解，但将原工况离散选择固定、重新优化连续调度后得到可行解。以此为起点的正式联合SCUC在120秒内取得可行解，固定整数SCED最优，任务与结算、双状态风电盒网络审计通过。各服务时段的区域3直接备用与虚拟备用之和均为127.5 MW。

该可行调度下，CRVRC-1中标仍为36 MWh，CRVRC-2由9增至12 MWh，CRVRC-3仍为零；CRVRC-1数据中心净收益减独立DR收益由−439.18元转为+170.84元，CRVRC-2虽由−3103.98元改善至−2085.76元，仍未跨越外部选择，其GO按报价成本代理的利润为−89.63元。新增的区域备用需求共10 MWh，虚拟备用只增加3 MWh。局部加需求工况的采购目标可行值为3,950,530.34元，下界为3,944,858.88元，SCUC间隙0.1436%；原工况3,947,647.55元落在该区间内，不能判断最优采购成本方向。附图S1c同时给出中标、成员收益及成本界；这些数值是一个离散扰动和一份限时可行调度，不证明成员收益对需求连续单调。

![附图 S1c：服务时窗局部增加5 MW备用需求的中标、数据中心激励及采购目标区间](../outputs/Figures/ch6/service_window_demand_increment.png)

为检验带宽本身的作用，另将区域 3 正备用需求固定为 105 MW，并以同版通信到达约束分别求解 0.02、0.1 和 1 倍链路带宽。图 6 显示，带宽为 0.02 倍时联合体总中标量仅 2.35 MWh；增加至 0.1 倍后为 10 MWh，再放宽至 1 倍后总量维持 10 MWh，但中标由两个联合体分担转为 CRVRC-1 独得。相对于 1 倍带宽，前两点的联合采购目标值分别高 579.74 元和 188.02 元。因备用需求、任务样本、机组及报价均相同，差额可归因于该算例的带宽放宽及其引起的调度变化；它是模型采购目标差额，尚非独立复算的真实资源成本节约。各点的迁移归属、源端交付和目的端配套均通过导出结果交叉核验。带宽系数 0.02、0.1、1 是离散诊断点，图中未对中间区间作单调性推断。

![图 6：相同备用需求下带宽对联合体中标容量、成员构成与采购目标的影响](../outputs/Figures/ch6/bandwidth_scan.png)

图 7 将前述三倍、3.5 倍与 3.55 倍需求工况的双边参与边界及现行 DCO 相对 DR 的收益并列，便于区分“可以通过重分配达到代理参与条件”和“现行分配已经达到条件”。

![图 7：已中标联合体的双边参与边界与现行DCO收益](../outputs/Figures/ch6/incentive_feasibility_bounds.png)

## 6.4 消融与敏感性分析设计

以 S2、S3 为受控对照，分别改变带宽和目的端联合体机组的配套备用申报上限，并以联合扫描检查二者是否形成互补。带宽变化不同时改变机组数量、任务量和报价；配套申报上限变化不同时改变链路容量或区域常规机组的直接备用申报上限。机组**配套备用可申报量**变化不等于机组**物理停运**；后者须同步撤销该机组的电能量与备用能力，另行设立工况。

在区域3正备用需求固定为105 MW、带宽保持基准值时，图8将配套申报上限设为基准的0、0.005、0.02、0.05和1倍；五点均通过导出结果审计。联合体总中标量在零配套时为零，其余四点均为10 MWh，但成员构成不同：0.005倍点CRVRC-1/CRVRC-2分别中标8.92/1.08 MWh，0.02倍点分别中标5.74/4.26 MWh，0.05倍和1倍点均由CRVRC-1独得10 MWh。相对于1倍点，前四点的固定整数SCED采购目标分别高679.56、260.76、93.02和约0元。可见在本算例中，配套申报量首先决定虚拟备用能否提供，随后改变成员构成和采购目标；0.05倍以后该上限在这些离散点不再紧约束。不能将采购目标差额等同于真实资源成本节约，也不能据离散点推断未求解区间的变化。

![图8：目的端联合体机组配套申报上限对虚拟备用中标构成与采购目标的影响](../outputs/Figures/ch6/server_scan_availability.png)

为进一步检验机组**物理可用性**，在相同任务样本、网络和3.5倍区域3正备用需求下，分别令目的端A5、A1或A2机组在日前计划开始前全日停运，同步撤销其电能量、常规备用和联合体配套备用能力。无停运及三种单机停运工况均取得满足0.1%间隙阈值的SCUC、最优固定整数SCED和独立导出审计，全部样本的任务截止损失为零。图8a显示，无停运时CRVRC-1/2分别中标36/9 MWh；A5停运后中标构成不变，但采购目标上升2,171.49元，说明未中标联合体所属机组仍可能通过电能量调度影响系统费用。A1停运后CRVRC-1失去配套机组并退出中标，CRVRC-2增至24 MWh，联合体总量降至24 MWh；A2停运后CRVRC-2退出，CRVRC-1中标35.25 MWh。两工况的采购目标分别较无停运增加265,693.91元和284,325.62元。这些较大的差额同时包含失去机组电能量容量的影响，不能全部归因于虚拟备用。A2停运时CRVRC-1数据中心净收益比同资源池独立DR高370.72元，但CRVRC-2和其他工况的成员参与边界并未同时改善。该对照表明目的端机组物理可用性会改变联合体的可交付组合及替代关系，并与图8的配套备用申报上限扫描形成不同层次的证据。

![图8a：目的端A5、A1、A2机组分别停运时的联合体备用、采购目标及数据中心参与边界](../outputs/Figures/ch6/generator_outage_market.png)

为检验统一外生报价加成对成员激励的影响，保持区域3正备用需求122.5 MW、任务样本和物理约束不变，将基准加成乘以0、0.5、1、1.5和2。图9所示五点均通过出清结果审计，CRVRC-1和CRVRC-2分别持续中标36和9 MWh，CRVRC-3均未中标。相对于1倍点，采购目标依次变化−450、−225、0、+225和+450元，反映了该组中标量未改变时申报费用随外生加成的变化，不能直接视作真实资源耗费。CRVRC-1的数据中心净收益在五点均低于其DR外部选择，差额由−571.41元收窄至−290.05元；CRVRC-2的差额始终为负，约在−3103.98至−2768.81元之间波动。CRVRC-2的GO按报价成本计算的利润代理亦有正有负。可见在这些离散工况中，提高统一加成没有改善联合体中标量，也未使两家数据中心达到DR参与门槛；GO真实成本与内部收入再分配仍需另行核算。本扫描仅改变预设的共同参数，不涉及策略报价行为。

![图9：统一外生报价加成对联合体中标、采购目标及成员参与激励的影响](../outputs/Figures/ch6/server_scan_markup.png)

迁移费用敏感性仅改变链路发送与接收两端的单位数据传输能耗，并对每一档DCO可行报价重新求解；任务样本、DR外部选择、机组和备用需求保持不变。图10比较两端能耗为基准的0.5、1和2倍三个离散点，三点均通过报价来源、源端交付、目的端配套、迁移费用和结算预算平衡审计。CRVRC-1/2持续中标36/9 MWh，CRVRC-3仍未中标；相对基准的SCED采购目标差额分别为−91.50、0和+182.99元。CRVRC-1的实际迁移能耗费用分别为59.63、119.26和238.53元，CRVRC-2分别为17.17、34.34和68.68元。可见在本组参数范围内，提高迁移能耗及相应报价增加采购目标，但尚未减少中标量；这不支持“迁移成本上升必然使虚拟备用容量下降”的普遍结论。两家DCO的净收益在三点均低于DR外部选择，且差额并不单调，不能把迁移费用变化直接等同于结算后利润变化。该扫描只覆盖模型中的双端传输电耗费用，不把任务截止风险和放弃DR的机会成本混入同一系数。

![图10：迁移双端能耗系数对虚拟备用采购、实际费用与DCO参与激励的影响](../outputs/Figures/ch6/migration_energy_scan.png)

在此基础上考察区域正备用需求、任务负载、迁移附加成本、任务截止时间、CVaR 风险限额、联合体数量与成员集合、统一外生报价加成，共同构成九个敏感性维度。任务负载、截止时间和风险限额变化后，须对相同总任务量或明确变更后的样本重建无迁移基线、需求响应外部收益与联合体可行报价；不能简单复用当前报价。CVaR 基准限额为零，故非零档位采用后文披露的绝对任务损失尺度，而非零限额的倍数。联合体数量消融保持未参与机组的常规备用资格；未加入联合体的数据中心在联合出清中保持同样本无迁移处理轨迹，其独立需求响应收益仍作为外部选择单列。

任务负载维度已完成六档输入重建，其中四档完成独立 DR 资源池求解；0.5 倍档另完成 288 次候选报价求解，得到 183 条可行报价；1.5 倍与 2 倍档各自的 288 次候选报价求解均可行。报价段数量不能代替实际市场中标容量。在固定 3.5 倍备用需求、按任务量重建报价与外部选择的条件下，0.5、基准与 1.5 倍档均取得经任务归属、成员结算及双状态风电盒网络独立审计的联合 SCUC/SCED 市场点，联合体中标备用分别为 45.00、45.00 和 40.95 MWh；0.5倍档由CRVRC-1/2分别供应40/5 MWh，基准档分别为36/9 MWh；采购目标依次为 3,121,100.79、3,947,647.55 和 4,938,096.21 元。三个档位处理的任务总量不同，不能直接用目标值差额衡量市场效率。CRVRC-1 数据中心在三个档位的联合备用净收益减独立 DR 收益分别为 +607.94、−439.18 和 −1,083.39 元；CRVRC-2 分别为 −1,315.04、−3,103.98 和 −3,755.02 元。因而只在0.5倍档观察到CRVRC-1跨过DR外部选择，不能据此推断其他成员同样获益。0.5 倍档此前累计两次 120 秒及一次 180 秒求解无整数可行解；从同任务量固定基线鲁棒网络解构造零迁移整数起点后，联合 SCUC 在约117秒达到0.0232%间隙，固定整数SCED最优并通过三类独立审计。2 倍档联合模型在预处理阶段被证明不可行。单独的无迁移固定基线网络诊断显示，0.5 与 1.5 倍档可求得名义及鲁棒解。独立核算当前联合模型的正常状态可得更强的容量必要条件：正常状态的网络负荷固定为同一任务样本的无迁移基线，调用状态虽可迁移任务，不能改变该正常状态负荷。2 倍档在时段 35 的正常状态净负荷为 942.23 MW，三区正备用需求合计 132.50 MW；该时段不在虚拟备用服务窗口，故净负荷加常规正备用至少为 1074.73 MW，超过八台机组总装机上限 998.80 MW 达 75.93 MW。即使在时段 41 按全部 72 MW 数据中心报价容量宽松计入虚拟备用，净负荷 955.72 MW 加至少 60.50 MW 常规正备用仍超上限 17.42 MW。96 时段中有 36 个时段违反这一必要条件，因此在当前固定正常状态基线的联合模型中，2 倍档不可行有独立于非最小 IIS 的容量证明；这不代表允许正常状态重新排程的另一模型也不可行。求解器 60 秒 IIS 含 274,927 条约束，为非最小集合，不用它作单条物理归因。附图 S2a 连接三个有效市场点，单列2倍档不可行状态；0.5与1倍中标量相同、1.5倍下降，不能外推为连续任务量上的单调规律。各档 DR 调节上限仍按该档平均基线负荷的 10% 设置，外部收益亦随可调负荷规模变化。附图 S2 左侧显示任务量由基准的 0.5 倍增至 2 倍时，三个资源池的名义 DR 收入均上升：CRVRC-1 为 2,100.11—6,672.90 元，CRVRC-2 为 2,263.09—7,228.06 元，CRVRC-3 为 2,126.38—6,802.57 元。附图右侧给出无迁移处理能力的必要条件：3 倍与 4 倍时分别有 24 和 61 个“资源池—样本”组合出现中心任务量超过本中心全天处理上限；3 倍的 CRVRC-1 常规 DR 在零风险阈值下求解不可行。这些无迁移 DR 边界不证明允许跨中心迁移的联合体模型不可行。

![附图 S2：任务负载下的 DR 外部收益与无迁移处理能力边界](../outputs/Figures/ch6/task_load_dr_boundary.png)

![附图 S2a：任务负载下经审计的市场点与未解、不可行状态](../outputs/Figures/ch6/task_load_market_status.png)

截止时间维度保持同一批任务量、处理上限和 DR 补偿参数，将任务截止时段设为 63、71、79、87、95（16、18、20、22、24 小时），逐档重建无迁移轨迹。附图 S3 显示，截止时间越早，基线任务处理越向前集中；五档独立 DR 资源池的名义收入在数值精度内不变，三家分别为 3,624.37、3,918.08 和 3,685.11 元。这说明当前 10:00—12:00 的 DR 时窗仍可在最短 16 小时截止前回补，不能据此推断联合备用不受截止时间影响。

五档各完成 288 次候选报价求解。前四档均有 288 条可行报价；95 档有 284 条，缺少的四条均为 CRVRC-3 中 u5→v6、时段 44—47 的报价。附图 S3b 将可行数量和报价均价分开显示：CRVRC-1、CRVRC-2 的报价均价基本不变，CRVRC-3 从前四档的约 81.05 元/MWh 升至 95 档的约 84.38 元/MWh。均价只在各档可行报价中计算，不能代替中标量或结算价。该变化的机制仍需结合任务调度与报价成本分解核对，不能单凭五个离散点作单调性判断。

联合市场结果按最优性界分层报告。在 3.5 倍备用需求下，63 档联合模型不可行；71档完整SCUC虽在180秒内未得整数解，但下述较宽松名义网络UC已被证明不可行，故当前模型下亦不可行；79档180秒内仍无整数可行解，维持未解状态。87 档原先用95档完整解作起点失败；改由同档固定基线鲁棒网络解构造零迁移整数起点后，120秒内得到可行SCUC，固定整数SCED最优，任务归属、成员结算和双状态风电盒网络审计均通过。不过其SCUC间隙为0.688%，采购目标只能表述为396.22万—398.96万元的最优性区间；当前可行解中联合体备用中标为0，不代表全局最优中标量。95档达到0.1%间隙阈值，固定整数SCED最优，联合体中标45 MWh，其中CRVRC-1为36 MWh、CRVRC-2为9 MWh，采购目标的最优性区间为394.37万—394.76万元。87档目标下界高于95档可行目标约1.45万元，因此在同一模型采购口径、逐档重估报价的条件下，87档比95档的采购目标更高有求解界支持；这一结论不涉及71、79档，也不能直接称为社会资源成本差额。附图S3c同时展示状态、中标可行解及目标区间，不对未求解档位连线。

固定无迁移基线的分层诊断有助于解释实验边界，但不代替联合市场。63 档在时段 63→64 的机组所需降出力为 494.57 MW，超过按各机组下爬坡或停机最小出力求得的宽松合计上界 350 MW，故该固定基线必然违反跨时段约束。由于当前联合模型的正常状态同样固定采用这一基线负荷，调用状态的任务迁移无法改变正常状态在63→64时段的发电下调需求；独立重建任务功率、风电和各机组15分钟下爬坡/停机界后，仍得到144.57 MW的必要过渡缺口。这为63档联合模型的不可行提供了独立于求解器状态的证明，但不外推至允许正常状态重新排程的另一模型。71 档所需降出力 325.59 MW，虽未违反该单步必要条件，但相同样本0负荷、机组初态及线路限额下的96时段名义网络UC，在区域3直接正备用要求仅35 MW时已被求解器证明不可行。正式工况需求为122.5 MW，而该档所有虚拟报价每时段最多72 MW，故直接备用仍至少需50.5 MW；配套备用还会占用机组裕量。任一正式联合模型可行解均会给出该35 MW松弛模型的可行解，产生矛盾。因此71档在**当前固定正常状态、当前报价上限的模型内**亦不可行；证书见 `deadline_71_relaxation_certificate.json`。79、87 档在基准备用需求下的固定基线名义网络模型可行，风电盒样本网络阶段30秒内未解；按3.5倍备用需求和90秒上限复算后，79档固定基线鲁棒模型被证明不可行，但不能由此判定允许调用状态迁移的联合模型不可行；87档约40秒求得鲁棒固定基线解并生成联合模型起点。另将79档区域3直接备用放宽至正式需求减全部虚拟报价上限的50.5 MW后，固定正常状态鲁棒网络取得可行解；用其2304项机组开停选择、保留迁移选择开放作部分起点，正式联合模型再试120秒仍无整数可行解。该结果既不证明79档可行，也不证明不可行，故仍标未解；来源见 `deadline_79_uconly_trial_review.json`。95档两阶段均可行。逐档状态与哈希见 `deadline_fixed_baseline_network_summary.csv` 及清单。

![附图 S3：截止时间改变任务处理时序但当前 DR 外部收入保持不变](../outputs/Figures/ch6/deadline_dr_diagnostic.png)

![附图 S3a：63 时段正常状态基线的负荷断崖与机组降出力必要条件](../outputs/Figures/ch6/deadline63_fixed_baseline_cliff.png)

![附图 S3b：五档截止时间下的事前可行报价数量与均价；并非市场中标或结算结果](../outputs/Figures/ch6/deadline_offer_diagnostic.png)

![附图 S3c：截止时间五档的市场状态、采购目标最优性界与已导出虚拟备用中标量](../outputs/Figures/ch6/deadline_market_bounds.png)

风险限额维度采用绝对任务数，避免对零基准限额乘系数。固定名义总任务量为 14,640,000 个，将总体样本损失 CVaR 容许上限依次设为其 0、0.25%、0.5%、1%、2%，即 0、36,600、73,200、146,400、292,800 个任务；置信水平为 0.9。事前 DR 与联合体报价按各池名义任务量比例分配同档限额；这种研究性分配不意味着各池 CVaR 的和等于联合出清的总体 CVaR。五档 DR 与各 288 次候选报价均已重算：每档有 284 条可行报价，CRVRC-1、2、3 分别为 96、96、92 条。

在固定 3.5 倍备用需求下，五档均取得可行 SCUC 和最优固定整数 SCED，并通过独立结果审计。零限额档达到严格最优；0.25% 档在 0.1% 目标间隙内结束，实际间隙为 0.0994%；0.5%、1%、2% 档原各运行 180 秒后仍有 0.1362% 间隙；其中 0.5% 档再以同档可行解为起点、侧重最优性界限时运行 120 秒，间隙收紧至 0.1305%，三档仍属限时有界结果。五份已导出调度的采购目标均为 3,947,647.55 元，联合体备用均为 45 MWh；对应经验样本 CVaR 分别为 0、36,600、73,200、146,400、292,800 个任务，均触及各自限额。附图 S4 左侧仅展示这些已导出调度的风险轨迹，不表示放宽限额必然导致相同的实际损失。

相同的可行采购目标不等于五档严格最优成本相同。0.25% 档的 SCUC 下界为 3,943,723.19 元，仍不能排除相对零限额最优值至多约 3,924.36 元的成本降幅；补充求解后，0.5% 档的下界提高至 3,942,497.33 元，尚未排除的最大降幅约 5,150.22 元；1%、2% 档的下界仍为 3,942,272.75 元，最大未排除降幅约 5,374.79 元。附图 S4 的 0.5% 档成本界采用补充求解值，而风险轨迹与成员结算沿用原有可行调度，两者来源在指标表中分别标明。附图 S4 右侧用纵向区间同时标明已导出节约与该上界。联合市场目标未直接惩罚出清后的样本截止损失，同成本解可能具有不同损失和成员分账；因此此处不能声称风险放宽已降低最优系统成本，也不能将这些单次调度的 CVaR 或收益变化视为唯一、稳定的因果响应。

按各档SCUC下界与固定整数SCED可行目标逐对计算，五档共10组采购目标差额区间均跨越零，尚无任一对可严格判定最优目标上升或下降；逐对结果见 `risk_pairwise_objective_bounds.csv`。各档DCO报价随风险限额重估，故即使日后收紧求解间隙，这种跨档采购目标比较仍是完整市场输入变化的结果，不能单独解释为固定报价下的纯风险约束效应。

![附图 S4：五档CVaR容许上限下已导出调度的经验风险与尚未排除的最优成本节约](../outputs/Figures/ch6/risk_five_case_market.png)

![附图 S4a：零限额与2%限额的两份已导出调度成本相同，但风险轨迹不同](../outputs/Figures/ch6/risk_equal_cost_diagnostic.png)

在同一 0.5% 风险限额、3.5 倍备用需求、任务样本和报价条件下，两次限时求解均取得采购目标 3,947,647.55 元、虚拟备用 45 MWh 和经验样本 CVaR 73,200 个任务，但成员分账不同。原可行调度中，CRVRC-1 数据中心的联合备用净收益高于独立 DR 538.14 元；补充求解调度中则低于独立 DR 393.47 元，配套机组按报价代理成本计算的利润由 −177.92 元变为 +753.89 元。两次 SCUC 均未达到 0.1% 间隙，也没有按成员收益设定二级选择规则。因此，不能由某一份可行调度判断该成员在此风险限额下具有稳定的自愿参与激励；图 S4b 展示的是求解退化性诊断，不是风险限额变化的因果效应。

逐键比较表明，两次调度在三家联合体的96时段备用中标量完全相同，但284条报价档位中有16条的中标量不同，768条机组时段记录中有36条的有功出力不同。区域3正备用边际价格在时段41、42、43、46、47不同，最大价差为72元/MWh；成员收益差异由中标档位、机组安排与定价结果共同形成，不能简单归因于单一价格变化。两份调度的20个扰动样本平均截止损失分别为66,818.88和69,540.00个任务，虽具有相同经验CVaR，完整服务质量轨迹仍不同。逐项差异和五个变价时段见 `risk_0p005_equal_cost_dispatch_difference.csv` 与 `risk_0p005_equal_cost_price_changes.csv`。

![附图 S4b：0.5%风险限额下两份同成本可行调度的成员收益分配差异](../outputs/Figures/ch6/risk_0p005_member_allocation_nonunique.png)

联合体成员集合的零成员及仅 CRVRC-1 两组已在同一网络、任务、机组和基准备用需求下完成归一化 SCUC 与固定整数 SCED，并通过逐样本输入和导出结果审计。两组均未中标虚拟备用，采购目标分别为 3,468,994.91 元和 3,468,992.53 元；后者较前者低 2.38 元，但该差额落在两次 MIP 最优性间隙合成的范围内，不能据此判断成本改善。停用中心的逐样本处理量固定在无迁移基线，其机组仍可提供常规备用；该受控对照避免把未加入联合体中心的自由时间转移误计为成员优势。

在区域3正备用需求提高至基准的3.5倍（122.5 MW）后，保持其余物理输入及报价不变，已求解三家联合体的全部八种成员集合。零成员、仅CRVRC-1、仅CRVRC-2、仅CRVRC-3、CRVRC-1+2、CRVRC-1+3、CRVRC-2+3及三成员的虚拟备用中标量依次为0、45、36、0、45、45、36和45 MWh。八组均完成固定整数SCED及独立CSV审计；其中CRVRC-2+3组在90 s限时内取得可行解，但0.1912%的MIP间隙未达到预设0.1%阈值，故只作为有界可行结果。其余七组达到该阈值。相对零成员，各单、双成员组的采购目标差额均落在两组求解间隙的保守范围内，不能判断成本方向；三成员组的采购目标由3,952,489.21元降至3,947,647.55元，降幅4,841.66元，其保守下界仍为899.66元。该工况中新增成员没有使总中标量超过仅CRVRC-1组，但三成员组的采购目标最低；不能只凭中标量推断采购费用。

仅CRVRC-1组的DCO净收益比独立DR外部选择高512.85元，显示该高需求单成员工况具有数据中心参与激励；仅CRVRC-2组则低483.05元。CRVRC-1+2组中，CRVRC-1的上述差额降至−253.41元；加入CRVRC-3而不加入CRVRC-2时，该差额仍为+514.63元；三成员组则为−438.74元。这表明CRVRC-2的加入与CRVRC-1利润空间收窄相关，但CRVRC-3单独加入并未产生同样效果。未中标的CRVRC-3在三成员组改变了本地任务处理时序；为排除这一差异造成的简单混淆，额外求解了“零成员但允许各中心本地调度”对照。它没有迁移和虚拟备用中标，固定整数采购目标与零成员固定基线组在数值精度内相同；两者的最优性间隙仍不足以证明本地调度的真实最优收益为零。故三成员组的费用降幅不能简单归为本地时序变化，但也不能从报价目标直接推断真实社会资源成本或一般竞争规律。

CRVRC-3 未中标不能仅以数据中心报价解释。其可行报价的中位数约84.38元/MWh，低于CRVRC-2的约85.56元/MWh；但配套机组A5的正备用报价为314元/MWh，A1和A2分别为200和181元/MWh，这三项报价直接取自机组参数来源表。在三成员已出清工况的服务时段，区域3正备用价格为230—302元/MWh，A5报价高于该区间上限12元/MWh。附图S5并列展示报价和实际中标量，表明A5在已观察价格下缺乏报价竞争力；但价格会随资源组合变化，且网络、处理能力和机组容量同时作用，故不能据此断言降低A5报价后CRVRC-3必然中标，也不能把报价等同真实机会成本。CRVRC-2虽中标9 MWh，现行分账下数据中心仍未跨越独立DR收益。

![附图 S5：三家联合体配套机组报价与已观察区域备用价格及中标量](../outputs/Figures/ch6/member_entry_quote_price_diagnostic.png)

![图11：高备用需求下八种联合体成员集合的采购目标降幅与虚拟备用中标量；斜线柱为限时可行解，误差线为整数求解间隙给出的保守范围](../outputs/Figures/ch6/membership_high_demand_contrast.png)

各工况至少报告可行性、求解状态、虚拟备用容量、系统目标值、结算价格、迁移量与两侧成员收益。对不可行或限时未获得有效结果的点单列状态；曲线未呈单调变化时，结合任务处理上限、截止损失、目的端配套能力和常规机组边际报价解释，不将预期趋势写成计算结论。配套申报上限、三种单机物理停运、统一外生加成及双端迁移能耗扫描已完成。

带宽与配套申报上限的2×2对照中，0.02倍带宽与0.02倍配套上限的联合角点经限时求解取得零虚拟备用的可行调度，固定整数SCED目标为3,825,649.21元；任务/收益及双状态风电盒网络审计均通过。其SCUC原始间隙为0.9943%，不能据此断言零中标最优。与0.02倍带宽、1倍配套上限的已求最优工况相比，联合角点的288个GO报价段只收紧容量上限，其余任务、报价及网络输入一致，故前者的3,823,144.97元目标可作联合角点的有效下界。联合角点最优采购目标因而位于[3,823,144.97，3,825,649.21]元，区间宽2,504.24元，占可行上界的0.0655%；这只收紧采购目标，不证明最优虚拟备用中标量或两因素交互效应的方向。附图S6将该角点标为有界可行解。

![附图 S6：带宽与机组配套申报上限的2×2对照；灰色角点仅为有界可行解](../outputs/Figures/ch6/server_scan_joint_partial.png)

九维中，区域正备用需求、带宽、目的端机组配套备用申报上限与物理可用性、双端迁移能耗、成员集合和统一外生加成已有离散市场结果；CVaR五档均有经审计的离散市场结果，其中0.5%、1%、2%档最优界未合拢且风险轨迹不唯一；任务负载已有0.5、1、1.5倍三个经审计的联合市场点，2倍档有容量不可行证明，仍不足以外推连续趋势；截止时间95档达到0.1%间隙阈值，87档有经审计的有界可行结果，63档有爬坡不可行证明，71档有松弛模型不可行证明，79档仍未解。其他未求解离散工况及真实机组机会成本仍待完成。

## 6.5 市场效率与结果讨论

本文将市场配置效率理解为：在相同备用交付、电网安全和任务服务质量下，以真实资源耗费较少的可行安排满足需求。数据中心虚拟链的协同出清研究用社会福利分析空间迁移所增加的可选择路径，并在其算例中观察到社会福利改善[@@REF53@@]；空间耦合数据中心需求响应研究将社会福利写为电力消费价值减发电和需求响应成本，同时指出系统福利与数据中心个体净收益的激励可能不一致[@@REF54@@]。两项研究的产品、成本和服务约束与本文并不完全相同，不能直接移植其数值结论。对本文固定的任务与备用服务而言，当联合体的可核验迁移能力形成新供给，且其真实迁移、截止风险和目的端增发成本低于被替代资源时，联合出清**可能**减少真实资源耗费。若仅备用结算价格下降，可能改变市场支付与成员收入，但不能据此单独判定市场效率提高。分析时应在相同备用服务、任务截止质量及电网安全条件下，分别对照采购目标、市场支付和真实资源成本。基准需求下的零中标结果不能支持效率提升命题；3.5倍备用需求下的受控对照已显示三成员相对零成员的采购目标下降和虚拟备用中标，但该目标含报价与外部机会收益，尚不能等同于真实社会资源成本。仅CRVRC-1组的DCO净收益高于独立DR外部收益，而三成员组中的该中心则低于外部收益；GO成本也仅以报价代理，故市场效率和成员自愿参与激励仍需分别检验。

为区分物理运行费用与报价项，进一步按机组凸分段发电费用、启机费用、直接备用报价、配套机组报价及数据中心报价逐项重建八组SCED目标，最大对账误差低于$10^{-4}$元。图12给出三成员减零成员的费用差额：模型内燃料与启机费用降低2,784.67元，直接备用报价项降低12,619.76元；配套机组报价项增加6,495.51元，数据中心原始报价及统一加成分别增加3,617.26元和450元，合计得到采购目标降低4,841.66元。迁移双端电耗已纳入数据中心负荷及发电费用，不能将成员结算中按电价估计的迁移电费再次叠加到系统资源成本。燃料与启机费用仅是标定模型的运行成本代理；直接备用及配套报价未被证明等于实际机会成本，任务服务质量和支付转移亦未完成同口径货币评价。因此，本算例支持“高需求点的采购目标下降”和“给定出清方案的燃料启机费用下降”，仍不足以严格证明社会配置效率提高。

按固定整数 SCED 的分区正、负备用边际价格，逐机组计算常规备用支付；按源区域正备用价格计算联合体支付，并与逐时成员结算表核对。图13显示，在相同任务、需求和网络输入下，三成员组相对零成员组的备用结算支付由930,925.94元降至919,728.45元，下降11,197.48元；其中三成员组常规备用支付为908,196.57元，联合体支付为11,531.88元。采购目标、备用结算支付和燃料启机费用代理的降幅依次为4,841.66、11,197.48和2,784.67元。这里的支付金额采用各工况原导出的一组SCED对偶价；附图S1f—S1g已表明至少在三成员工况，服务时段的价格选择会影响联合体收入，故11,197.48元并非已证明唯一的结算支付差额。结算支付是市场主体之间的转移，三个降幅既不可相加，也不代表同一项资源节约；燃料启机代理还未覆盖全部可核实的迁移机会成本和任务质量损失。由此可报告本算例在所选价格下的采购成本与支付变化，但市场效率提高仍只能作为有条件的机制解释。

![图12：高备用需求下三成员相对零成员的采购目标分解；区分发电运行成本代理与市场报价项](../outputs/Figures/ch6/membership_cost_decomposition.png)

![图13：高备用需求下采购目标、备用结算支付与燃料启机成本代理的三种降幅](../outputs/Figures/ch6/market_efficiency_three_metrics.png)

本章算例采用合成任务扰动、研究性线路与爬坡设置，以及按报价代理的 GO 成本；风电盒式集合的留出检验覆盖率低于名义校准目标。因此，本章对备用服务的适用范围、外推到实测数据中心或特定现货市场的结论应受到这些输入边界约束。正式结论将在完成全套对照、独立物理核验、九维敏感性和成员真实成本复算后给出。

# 7 结论与展望

本文构建了由数据中心和目的端机组共同提供的跨区域虚拟备用模型。任务队列、迁移时延、接收侧处理能力、截止风险和机组配套备用共同限定可兑现容量；新增的任务归属约束使未迁移任务不能通过单纯延迟执行计入空间虚拟备用。电能量与备用联合出清同时考虑网络约束和新能源波动，并在固定整数决策后以连续 SCED 计算区域备用价格。

当前改进 IEEE 14 节点算例表明，虚拟备用的中标取决于供需条件。基准、两倍和 2.5 倍备用需求下三个联合体均未中标；基准需求下单独放宽带宽亦未产生可辨别的成本变化。将源区域正备用需求提高至基准的三倍时，CRVRC-1 中标 10 MWh；提高至 3.5 倍和 3.55 倍时，CRVRC-1 与 CRVRC-2 合计分别中标 45 和 48.5 MWh，CRVRC-3 仍未中标。成员收益并非随中标而自动提高：3.5倍全日需求下，CRVRC-1、CRVRC-2的数据中心净收益仍低于独立需求响应；仅CRVRC-1成员组、0.5倍任务负载以及服务时窗局部增加5 MW需求的已导出调度中，CRVRC-1跨越该外部收益门槛。CRVRC-2、CRVRC-3尚无稳定满足双边参与条件的证据；3.55倍点和局部加需求点的CRVRC-2机组按报价成本代理的利润为负。3.625、3.75、4倍全日需求工况均因时段0区域3正备用需求超过126 MW直接容量上限而不可行。在三倍需求且其余输入相同时，带宽由0.02倍增至0.1倍使联合体总中标量由2.35 MWh增至10 MWh，继续放宽至1倍时总量不再增加，但采购目标较0.1倍低188.02元。因此，现有结果支持带宽和供需条件共同影响虚拟备用的可交付性与调度成本，尚不能证明联合体及其成员普遍获益或市场效率提高。

后续需完成同口径的单联合体消融、九维敏感性、真实增发成本与逐时结算复核，并以实测任务日志、迁移能耗和市场价格校准研究性参数。若需讨论策略报价，应另行建立可核验的申报行为与市场反馈实验；本文本轮仿真不涉及策略报价。

## 作者贡献

概念构思：J.Z.、W.D. 和 P.Y.；方法：J.L. 和 Z.Z.；软件：J.L.、Y.W. 和 Z.Z.；验证：J.L.、H.F.、Q.W.、Y.W. 和 Z.Z.；正式分析：J.L. 和 Z.Z.；调查：J.L. 和 Z.Z.；资源：H.F.、Q.W. 和 P.Y.；数据整理：J.L.、H.F.、Q.W. 和 Y.W.；初稿撰写：J.L. 和 Z.Z.；审阅与编辑：J.Z.、J.L.、H.F.、Q.W.、Y.W.、W.D.、Z.Z. 和 P.Y.；可视化：J.L.、Y.W. 和 Z.Z.；监督：J.Z.、W.D. 和 P.Y.；项目管理：J.Z. 和 P.Y.；经费获取：J.Z.。所有作者均已阅读并同意稿件内容。

## 基金项目

本研究获广东电网有限责任公司科技项目资助（编号：GDKJXM20250212（038100KC25020001））。

## 伦理审查声明

不适用。

## 知情同意声明

不适用。

## 数据可得性声明

本研究使用公开算例参数与外部数据曲线，并生成经重构的数据中心功率、合成任务样本、风电不确定集和出清结果。原始数据来源、处理脚本与结构化结果见本研究的仿真文件区；涉及第三方许可的原始数据按其使用条件提供。

## 致谢

不适用。

## 利益冲突

作者声明不存在利益冲突。资助方未参与研究设计、数据收集、分析或解释、论文撰写及发表决定。

# 符号、参数、集合与缩写

符号分为集合与索引、参数、变量及缩写；参数与变量内部按模型用途分类。变量包括决策变量、辅助变量及状态或计算量。组合行的单位按符号顺序对应；“—”表示无量纲或不适用。

## 集合与索引

| 符号                                                                                   | 含义                                                                                  | 单位 |
| -------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------- | ---- |
| $t,\tau,t_0,t_D$                                                                     | 调度时段、求和时段、任务批次释放与截止时段                                            | —   |
| $u,v$                                                                                | 数据中心索引                                                                          | —   |
| $i,j,a$                                                                              | 源端、目的端及一般区域索引                                                            | —   |
| $n,g,m$                                                                              | 节点、机组及联合体索引                                                                | —   |
| $k,\nu$                                                                              | DCO 与 GO 的报价档位索引                                                              | —   |
| $j_{\mathrm{cut}}$                                                                   | Benders 割索引                                                                        | —   |
| $d,D,e,L,l$                                                                          | 累计经过时段数及其上限、任务误差样本及样本数、线路索引                                | —   |
| $\sigma\in\{0,c\}$                                                                   | 无迁移基线与迁移调用运行状态                                                          | —   |
| $U,U_i,V_j,G_j$                                                                      | 全部数据中心、源端区域中心、目的端区域中心及目的端区域配套机组集合                    | —   |
| $\mathcal E,\mathcal E_{\mathrm{res},t},\mathcal A_{v,t\prime},\mathcal M_{u,t,d}$   | 可迁移路径、可兑现路径、迁入批次及队列层迁入记录集合                                  | —   |
| $\mathcal T,\mathcal N,\mathcal G,\mathcal L,\mathcal A$                             | 调度时段、节点、机组、受监视线路和区域集合                                            | —   |
| $\mathcal G_n,\mathcal U_n,\mathcal G_a,\mathcal N_a,\mathcal M_a$                   | 节点机组、节点数据中心、区域机组、区域节点及区域服务联合体集合                        | —   |
| $\mathcal N_{\mathrm{RE}}$                                                           | 新能源接入节点集合                                                                    | —   |
| $\mathcal W,\mathcal W_t$                                                            | 全部时段及单时段的新能源误差箱式集合                                                  | —   |
| $\mathcal C_{\mathrm{opt},e},\mathcal C_{\mathrm{fea},e}$                            | 样本最优性割与可行性割的索引集合                                                      | —   |
| $IDC,B_{\mathrm{IDC}}^{ij}$                                                          | 含数据中心的节点集合及区域间可用中心对集合                                            | —   |
| $\mathcal K_m,\mathcal N_g$                                                          | DCO 与 GO 报价档位集合                                                                | —   |
| $G_j(m)$                                                                             | 联合体可用的目的端机组集合                                                            | —   |
| $N,M$                                                                                | 尚未迁移与已迁移的任务类别标记                                                        | —   |
| $u_{m,k},v_{m,k},t_k,K_m$                                                            | DCO 第 k 档的源端、目的端中心、服务时段及档位数                                       | —   |
| $h,h_t(e),h_t(e')$                                                                   | 迁出时段或已观察历史的索引（依所在公式）；样本$e$、$e'$ 截至时段 $t$ 的到达历史 | —   |
| $\mathcal E_m,\mathcal U_m,\mathcal U_m^{\mathrm{src}},\mathcal U_m^{\mathrm{dest}}$ | 联合体迁移链路、两侧数据中心及源端、目的端数据中心集合                                | —   |
| $\mathcal M,\mathcal Z_{0,m}$                                                        | 全部联合体集合、无跨区域迁移的需求响应可行安排集合                                    | —   |
| $i(m),j(m)$                                                                          | 联合体服务的源端与目的端区域映射                                                      | —   |
| $a(n),a(g),n(g)$                                                                     | 节点$n$ 所属区域、机组 $g$ 所属区域及其接入节点的映射                             | —   |
| $\mathcal F_{\mathrm{joint}}(\boldsymbol D)$                                         | 给定分区备用需求下的原联合模型完整可行域                                              | —   |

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
| $\beta_{\mathrm{IDC},u,t}$ | 单中心固定运行功率 | MW |

### 电网与备用

| 符号                                                                             | 含义                                                         | 单位          |
| -------------------------------------------------------------------------------- | ------------------------------------------------------------ | ------------- |
| $D_{\mathrm{other},n,t},\widehat W_{n,t},D_{a,t}^{+},D_{a,t}^{-}$              | 其他节点负荷、新能源预测出力及区域正负负荷备用需求           | MW            |
| $P_g^{\min},P_g^{\max},\overline R_{g,t}^{+},\overline R_{g,t}^{-}$            | 机组出力上下限及正负备用申报上限                             | MW            |
| $RU_g,RD_g,\tau_{\mathrm{resp}}$                                               | 机组上下爬坡率及备用响应时间                                 | MW/h; MW/h; h |
| $T_g^{\mathrm{on}},T_g^{\mathrm{off}},L_g^{\mathrm{init}},d_g^{\mathrm{init}}$ | 最短开停机时段数、初始状态已持续及仍须持续的时段数           | —            |
| $G_{l,n}$                                                                      | 节点对受监视线路的功率转移分布因子；联络断面采用有向合计因子 | —            |
| $\underline F_l,\overline F_l$                                                 | 受监视线路或联络断面潮流下限、上限                           | MW            |

### 市场交易与成本

| 符号                                                                                                                             | 含义                                                                 | 单位             |
| -------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------- | ---------------- |
| $\overline d_{m,k,t},\overline z_{g,\nu,t}$                                                                                    | DCO 与 GO 相应档位的备用申报上限                                     | MW               |
| $\lambda_{\mathrm{DCO},m,k,t},\lambda_{\mathrm{GO},g,\nu,t},\lambda_{\mathrm{profit},m,t},\lambda_{g,t}^{+},\lambda_{g,t}^{-}$ | 给定的 DCO、GO 报价、联合体利润加成及机组正负备用报价                | CNY/MWh          |
| $P^{\mathrm{base}}_{m,t},P^{\mathrm{meas}}_{m,t},\epsilon_{\mathrm{market}}$                                                   | 登记的源端基线功率、调用后关口实测功率及市场允许偏差                 | MW; MW; —       |
| $c_g^{\mathrm{on}},\bar y_{u\to v}$                                                                                            | 单次启动费用及算例路径迁移速率上限                                   | CNY; tasks/h     |
| $C_{\mathrm{mig}}^{u,v},C_{\mathrm{opp}}^{u,v},C_{\mathrm{risk},legacy}^{u,v}$                                                 | 算例给定的单位任务迁移、机会及经验风险费用                           | CNY/task         |
| $\kappa_m,w_{m,k},\Delta d_{m,k}$                                                                                              | 截止损失货币单价、机会成本事前分摊权重及档位净备用增量               | CNY/task; —; MW |
| $\pi_{u,\tau}$                                                                                                                 | 数据中心购电价格（区别于子问题对偶变量$\pi_{e,j_{\mathrm{cut}}}$） | CNY/kWh          |
| $\lambda_{\mathrm{DR},u,\tau}^{\downarrow},\lambda_{\mathrm{DR},u,\tau}^{\uparrow}$                                            | 常规需求响应负荷下调、上调补偿价格                                   | CNY/MWh          |
| $\overline R_{\mathrm{DR},m,\tau}^{\downarrow},\overline R_{\mathrm{DR},m,\tau}^{\uparrow}$                                    | 同一数据中心资源池的需求响应负荷下调、上调能力上限                   | MW               |
| $\Delta R_g^n,\lambda_g^n$                                                                                                     | 确定性基线算例机组第$n$ 档的增量容量及报价                         | MW; CNY/MWh      |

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
| $P_{\mathrm{mig},u,t},P_{\mathrm{proc},u,t},P_{\mathrm{IDC},i,t},P_{\mathrm{IDC},u,t,e}(x^\sigma)$              | 迁移、处理、区域总功率及单中心状态功率（计算量）                       | MW        |
| $M_{u\to v}^{i\to j}(t),M_{\mathrm{total}}^{i\to j}(t),R_{\mathrm{release}}^{i,u}(t),R_{\mathrm{release}}^i(t)$ | 路径与区域等效迁移负荷及中心与源端净释放功率（计算量）                 | MW        |
| $R_{\mathrm{consume}}^{j,v}(t),R_{\mathrm{consume}}^j(t)$                                                       | 名义计划下目的端单中心及区域净负荷增量                                 | MW        |
| $\Delta I_{\mathrm{IDC},n,t,e}$                                                                                 | 调用相对于无迁移基线的数据中心节点净注入增量                           | MW        |
| $I_{u,t,e}$                                                                                                     | 已迁出但尚未到达的任务数（状态量）                                     | tasks     |
| $y_{u\to v,t},p_{u,t}^{0},p_{u,t,e}^{\sigma}$                                                                   | 各任务样本共用的计划迁移速率、名义无迁移处理速率及样本运行状态处理速率 | tasks/h   |

### 电网与备用

| 符号                                                                       | 含义                                                         | 单位 |
| -------------------------------------------------------------------------- | ------------------------------------------------------------ | ---- |
| $P_{g,t},r_{g,t}^{+},r_{g,t}^{-},R_{\mathrm{gen},g,t}$                   | 机组基态出力、直接正负备用及目的端配套正备用容量（决策变量） | MW   |
| $v_{g,t},s_{g,t}^{\mathrm{on}},s_{g,t}^{\mathrm{off}}$                   | 开机、启动及停机二元决策变量                                 | —   |
| $\mu_{g,t}$                                                              | 新能源误差的机组仿射分担系数                                 | —   |
| $\delta_{g,t,e}^{\sigma,\xi}$                                            | 零新能源误差时相对于基态的机组调整量                         | MW   |
| $\bar\delta_{g,t,h}^{\sigma,\xi}$                                        | 按已观察任务到达历史确定的调整基准                           | MW   |
| $\delta_{g,t,e}^{\sigma,\xi,+},\delta_{g,t,e}^{\sigma,\xi,-}$            | 标准形式中的调整量正、负部分                                 | MW   |
| $D_{n,t}(x),P_{g,t,e}^{\sigma}(\omega),I_{n,t}^{0},\Delta P_{g,t,e}^{c}$ | 节点总负荷、机组实际出力、基态净注入及调用出力增量（计算量） | MW   |
| $F_{l,t,e}^{\sigma}(\omega)$                                             | 给定任务样本与运行状态的线路潮流                             | MW   |
| $A_{l,n,t}$                                                              | 计及机组仿射响应的新能源误差净潮流灵敏度                     | —   |
| $D_{n,t,e}(x^\sigma),F_{l,t,e}^{\xi,\sigma}$                             | 逐样本节点负荷及零新能源误差时的线路参考潮流                 | MW   |

### 市场交易与成本

| 符号                                                                                                                                      | 含义                                                                 | 单位                   |
| ----------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------- | ---------------------- |
| $R_{\mathrm{virtual}}^{i\leftarrow j}(t),R_{\mathrm{bid}}^{i\leftarrow j}(t),d_{m,k,t},z_{m,g,\nu,t},r_{m,t}$                           | 虚拟备用容量、申报容量、双方中标容量及联合体中标容量                 | MW                     |
| $R^{\mathrm{meas}}_{m,t},\delta_{m,t},\phi^{\mathrm{perf}}_{m,t},r^{\mathrm{settle}}_{m,t}$                                             | 实测交付量、偏差率、考核系数及结算容量（计算量）                     | MW; —; —; MW         |
| $\lambda_{\mathrm{clear},a}^{\pm}(t),C_{m,t}^{\mathrm{bid}},R_{\mathrm{revenue},m,t},C^{\mathrm{pen}}_{m,t}$                            | 分区正负备用出清价格、联合体调用费用、结算收入及考核扣减额（计算量） | CNY/MWh; CNY; CNY; CNY |
| $\rho_{a,t}^{+},\rho_{a,t}^{-}$                                                                                                         | 连续定价模型的分区正负备用需求约束乘子                               | CNY/MW                 |
| $C_{\mathrm{DCO},m,t},C_{\mathrm{GO},m,t},\phi_{\mathrm{DCO},m,t},\phi_{\mathrm{GO},m,t}$                                               | 双方中选报价成本贡献及收入分摊比例（计算量）                         | CNY; CNY; —; —       |
| $C^{\mathrm{AS}}_{\mathrm{DCO},m,t},C^{\mathrm{AS}}_{\mathrm{GO},m,t},R_{\mathrm{revenue,DCO}}^{m}(t),R_{\mathrm{revenue,GO}-j}^{m}(t)$ | 双方 A–S 成本分摊额及分配结算收入（计算量）                         | CNY                    |
| $C_{\mathrm{market}},F_g(P_{g,t}),SU_{g,t}$                                                                                             | 市场采购、电能量与启动费用（计算量）                                 | CNY                    |
| $\boldsymbol\gamma,b_{m,\tau},R_{\mathrm{DR},u,\tau}^{\downarrow},R_{\mathrm{DR},u,\tau}^{\uparrow}$                                    | 无迁移需求响应安排、调节方向二元变量及负荷下调、上调容量             | 各分量单位; —; MW; MW |
| $\Pi_{\mathrm{DR},m}(\boldsymbol\gamma),V_{\mathrm{DR},m}^{0},C_{\mathrm{opp},m}^{\mathcal T}$                                          | 需求响应收益、无迁移最优需求响应收益及区间机会成本                   | CNY                    |
| $C_{\mathrm{total},m},C_{\mathrm{mig},m,\tau},C_{\mathrm{gen},m,\tau},C_{\mathrm{risk},m}^{\mathrm{inc}}$                               | 区间成本基准、时段迁移成本、机组配套正备用采购费用及增量截止风险成本 | CNY                    |
| $\Delta C_{\mathrm{mig},m,k},\Delta C_{\mathrm{risk},m,k}$                                                                              | 相邻可行申报计划间的迁移成本与截止风险成本增量                       | CNY                    |
| $\widetilde\lambda_{\mathrm{DCO},m,k},\lambda_{\mathrm{DCO},m,k}$                                                                       | 原始单位增量成本与映射后的非递减申报价（申报前计算并固定）           | CNY/MWh                |
| $\mathcal B_{\mathrm{DCO},m,t},\mathcal B_{\mathrm{GO},m,t},\mathcal B_{m,t}$                                                           | DCO、GO 量价信息及联合体申报信息（包含利润加成）                     | 容量 MW；价格 CNY/MWh  |
| $R_{\mathrm{virtual}}^{i\leftarrow j*}(t)$                                                                                              | 最大备用容量模型求得的可兑现虚拟备用容量                             | MW                     |
| $R_{\mathrm{bid},m,t}^{i\leftarrow j}$                                                                                                  | 联合体$m$ 的虚拟备用申报容量（第四章的带联合体索引记法）           | MW                     |
| $\Delta D_{m,t,e}^{\mathrm{dest}},R_{\mathrm{consume},m,t,e}$                                                                           | 联合体目的端新增负荷及配套备用辅助量                                 | MW                     |

### 风险度量与求解算法

| 符号                                                               | 含义                                                                      | 单位           |
| ------------------------------------------------------------------ | ------------------------------------------------------------------------- | -------------- |
| $H_{u,t_D,e},H_e,Q_e(X)$                                         | 中心截止损失、整体样本损失及子问题最小损失（计算量）                      | tasks          |
| $H_{m,e}^{\sigma},H_{m,e}(x),\mathcal R_m(x),\eta_m,\zeta_{m,e}$ | 联合体两侧样本截止损失、给定计划的样本损失、样本 CVaR、分位阈值及超额损失 | tasks          |
| $x,x^{(k)}$                                                      | 完整调度计划及构造第$k$ 档申报价的可行计划                              | 各分量单位     |
| $\eta,z_e,q_e$                                                   | VaR 分位阈值、尾部超额损失及 Benders 损失下界（辅助变量）                 | tasks          |
| $x^{\mathrm{base}},x^c,X,Y_e,\widetilde Y_e$                     | 无迁移与调用计划、共同决策、原子问题变量及转换后非负变量                  | 各分量单位     |
| $\bar p_{u,t,h}^{\sigma}$                                        | 按已观察任务到达历史确定的处理速率                                        | tasks/h        |
| $\pi_{e,j_{\mathrm{cut}}},\rho_{e,j_{\mathrm{cut}}}$             | 最优性割对偶解及可行性割极射线                                            | 由对应约束确定 |
| $\boldsymbol b^{*},\boldsymbol y$                                | 定价阶段固定的离散决策及待优化连续决策                                    | 各分量单位     |
| $\boldsymbol D,V(\boldsymbol D;\boldsymbol b^{*})$               | 分区正负备用需求集合及固定离散决策后的最优采购费用                        | MW; CNY        |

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


[@@BIB1@@] Holttinen, Hannele, Michael Milligan, Erik Ela, et al. 2012. "Methodologies to Determine Operating Reserves Due to Increased Wind Power." *IEEE Transactions on Sustainable Energy* 3 (4): 713--723. https://doi.org/10.1109/TSTE.2012.2208207.

[@@BIB2@@] Lechl, Michael, Tim Fürmann, Hermann de Meer, and Anke Weidlich. 2023. "A Review of Models for Energy System Flexibility Requirements and Potentials Using the New FLEXBLOX Taxonomy." *Renewable and Sustainable Energy Reviews* 184: 113570. https://doi.org/10.1016/j.rser.2023.113570.

[@@BIB3@@] Gulotta, Francesco, Edoardo Daccò, Alessandro Bosisio, and Davide Falabretti. 2023. "Opening of Ancillary Service Markets to Distributed Energy Resources: A Review." *Energies* 16 (6): 2814. https://doi.org/10.3390/en16062814.

[@@BIB4@@] Aikema, David, Rob Simmonds, and Hamidreza Zareipour. 2013. "Delivering Ancillary Services with Data Centres." *Sustainable Computing: Informatics and Systems* 3 (3): 172--182. https://doi.org/10.1016/j.suscom.2013.01.012.

[@@BIB5@@] Wang, Wei, Amirali Abdolrashidi, Nanpeng Yu, and Daniel Wong. 2019. "Frequency Regulation Service Provision in Data Center with Computational Flexibility." *Applied Energy* 251: 113304. https://doi.org/10.1016/j.apenergy.2019.05.107.

[@@BIB6@@] Fu, Yangyang, Xu Han, Kyri Baker, and Wangda Zuo. 2020. "Assessments of Data Centers for Provision of Frequency Regulation." *Applied Energy* 277: 115621. https://doi.org/10.1016/j.apenergy.2020.115621.

[@@BIB7@@] Coskun, Ayse K., Fatih Acun, Quentin Clark, Can Hankendi, and Daniel C. Wilson. 2024. "Data Center Demand Response for Sustainable Computing: Myth or Opportunity?" In *2024 Design, Automation & Test in Europe Conference & Exhibition (DATE)*, 1--2. https://doi.org/10.23919/DATE58400.2024.10546839.

[@@BIB8@@] Senga, Juan Ramon L., Shen Wang, and Christopher R. Knittel. 2026. "Flexible Data Centers Reduce Power System Costs but Can Increase Emissions." *iScience* 29 (7): 116497. https://doi.org/10.1016/j.isci.2026.116497.

[@@BIB9@@] Yang, Ting, Han Jiang, Yucheng Hou, and Yinan Geng. 2023. "Carbon Management of Multi-Datacenter Based on Spatio-Temporal Task Migration." *IEEE Transactions on Cloud Computing* 11 (1): 1078--1090. https://doi.org/10.1109/TCC.2021.3130644.

[@@BIB10@@] Lindberg, Julia, Bernard C. Lesieutre, and Line A. Roald. 2022. "Using Geographic Load Shifting to Reduce Carbon Emissions." *Electric Power Systems Research* 212: 108586. https://doi.org/10.1016/j.epsr.2022.108586.

[@@BIB11@@] Zhu, Lei, Shutan Wu, Haoyu Liu, Qi Wang, and Yi Tang. 2023. "Spatio-Temporal Load Migration Potential of Data Centers: Evaluation and Application." *Frontiers in Energy Research* 11: 1289275. https://doi.org/10.3389/fenrg.2023.1289275.

[@@BIB12@@] Hogade, Ninad, Sudeep Pasricha, and Howard Jay Siegel. 2022. "Energy and Network Aware Workload Management for Geographically Distributed Data Centers." *IEEE Transactions on Sustainable Computing* 7 (2): 400--413. https://doi.org/10.1109/TSUSC.2021.3086087.

[@@BIB13@@] Wang, Jiangjiang, Hongda Deng, Yi Liu, Zeqing Guo, and Yongzhen Wang. 2023. "Coordinated Optimal Scheduling of Integrated Energy System for Data Center Based on Computing Load Shifting." *Energy* 267: 126585. https://doi.org/10.1016/j.energy.2022.126585.

[@@BIB14@@] Ruiz Duarte, José Luis, and Neng Fan. 2023. "Operations of Data Centers with Onsite Renewables Considering Greenhouse Gas Emissions." *Sustainable Computing: Informatics and Systems* 40: 100903. https://doi.org/10.1016/j.suscom.2023.100903.

[@@BIB15@@] Li, Chuyi, Kedi Zheng, Hongye Guo, Yuanji Cai, and Qixin Chen. 2023. "Intra-Day Optimal Power Flow Considering Flexible Workload Scheduling of IDCs." *Energy Reports* 9: 1149--1159. https://doi.org/10.1016/j.egyr.2023.04.139.

[@@BIB16@@] Han, Jianpei, Ershun Du, Bojun Du, Yaowang Li, Jingrong Guo, Ning Zhang, and Chongqing Kang. 2026. "Evaluating the Dispatchable Capacity of Cross-Regional Data Center Clusters Toward Power System Operation." *IEEE Transactions on Smart Grid* 17 (2): 1180--1193. https://doi.org/10.1109/TSG.2025.3623107.

[@@BIB17@@] Wan, Tong, Yuechuan Tao, Jing Qiu, and Shuying Lai. 2023. "Internet Data Centers Participating in Electricity Network Transition Considering Carbon-Oriented Demand Response." *Applied Energy* 329: 120305. https://doi.org/10.1016/j.apenergy.2022.120305.

[@@BIB18@@] Dvorkin, Vladimir. 2025. "Agent Coordination via Contextual Regression (AgentCONCUR) for Data Center Flexibility." *IEEE Transactions on Power Systems* 40 (2): 1832--1842. https://doi.org/10.1109/TPWRS.2024.3442954.

[@@BIB19@@] Tsiligkaridis, Athanasios, Panagiotis Andrianesis, Ayse K. Coskun, Michael C. Caramanis, and Ioannis Ch. Paschalidis. 2025. "Distributed Economic Dispatch in Power Networks Incorporating Data Center Flexibility." *IEEE Transactions on Sustainable Computing* 10 (4): 768--783. https://doi.org/10.1109/TSUSC.2025.3538817.

[@@BIB20@@] Zeng, Bo, Yinyu Zhou, Xinzhu Xu, and Danting Cai. 2024. "Bi-Level Planning Approach for Incorporating the Demand-Side Flexibility of Cloud Data Centers under Electricity-Carbon Markets." *Applied Energy* 357: 122406. https://doi.org/10.1016/j.apenergy.2023.122406.

[@@BIB21@@] Ruan, Jiaqi, Yifan Zhu, Yuji Cao, et al. 2024. "Privacy-Preserving Bi-Level Optimization of Internet Data Centers for Electricity-Carbon Collaborative Demand Response." *IEEE Internet of Things Journal* 11 (14): 24948--24959. https://doi.org/10.1109/JIOT.2024.3391762.

[@@BIB22@@] Zhang, Yijia, Athanasios Tsiligkaridis, Ioannis Ch. Paschalidis, and Ayse K. Coskun. 2024. "Data Center and Load Aggregator Coordination towards Electricity Demand Response." *Sustainable Computing: Informatics and Systems* 42: 100957. https://doi.org/10.1016/j.suscom.2024.100957.

[@@BIB23@@] Acun, Fatih, Ioannis Ch. Paschalidis, and Ayse K. Coskun. 2024. "Conductor: A Collaboration Framework for Multi-Data-Center Demand Response." In *2024 IEEE 15th International Green and Sustainable Computing Conference (IGSC)*, 22--28. https://doi.org/10.1109/IGSC64514.2024.00013.

[@@BIB24@@] Liu, Yang, Yu Weng, Rufan Yang, Quoc-Tuan Tran, and Hung D. Nguyen. 2023. "Gaussian Process-Based Bilevel Optimization with Critical Load Restoration for System Resilience Improvement through Data Centers-to-Grid Scheme." *Sustainable Energy, Grids and Networks* 34: 101007. https://doi.org/10.1016/j.segan.2023.101007.

[@@BIB25@@] Wang, Zhuo, Jun Zhang, Jiantao Liu, et al. 2024. "Data Association Load Uncertainty and Risk Aversion in Electricity Markets with Data Center Participation in the Demand Response." *Energy Reports* 11: 483--497. https://doi.org/10.1016/j.egyr.2023.12.012.

[@@BIB26@@] Wu, Jia-Kai, Zhi-Wei Liu, Yong Zhao, Wenqu Li, and Yuanzheng Li. 2026. "Game-Based Optimization Method for Geo-Distributed Data Centers Under Customer Directrix Load Demand Response Mechanism." *IEEE Transactions on Smart Grid* 17 (1): 283--296. https://doi.org/10.1109/TSG.2025.3612048.

[@@BIB27@@] Sun, Jun, Minghua Chen, Haoyang Liu, Qinmin Yang, and Zaiyue Yang. 2020. "Workload Transfer Strategy of Urban Neighboring Data Centers With Market Power in Local Electricity Market." *IEEE Transactions on Smart Grid* 11 (4): 3083--3094. https://doi.org/10.1109/TSG.2020.2967803.

[@@BIB28@@] Yang, Chen, Xiao Du, Dan Xu, et al. 2023. "Optimal Bidding Strategy of Renewable-Based Virtual Power Plant in the Day-Ahead Market." *International Journal of Electrical Power & Energy Systems* 144: 108557. https://doi.org/10.1016/j.ijepes.2022.108557.

[@@BIB29@@] Mei, Shufan, Qinliang Tan, Yuan Liu, Anupam Trivedi, and Dipti Srinivasan. 2023. "Optimal Bidding Strategy for Virtual Power Plant Participating in Combined Electricity and Ancillary Services Market Considering Dynamic Demand Response Price and Integrated Consumption Satisfaction." *Energy* 284: 128592. https://doi.org/10.1016/j.energy.2023.128592.

[@@BIB30@@] Wang, Jian, Valentin Ilea, Cristian Bovo, Ning Xie, and Yong Wang. 2023. "Optimal Self-Scheduling for a Multi-Energy Virtual Power Plant Providing Energy and Reserve Services under a Holistic Market Framework." *Energy* 278: 127903. https://doi.org/10.1016/j.energy.2023.127903.

[@@BIB31@@] Li, Yong, Youyue Deng, Yahui Wang, Lin Jiang, and Mohammad Shahidehpour. 2023. "Robust Bidding Strategy for Multi-Energy Virtual Power Plant in Peak-Regulation Ancillary Service Market Considering Uncertainties." *International Journal of Electrical Power & Energy Systems* 151: 109101. https://doi.org/10.1016/j.ijepes.2023.109101.

[@@BIB32@@] Wu, Zhaoyuan, Lin Chen, Jianxiao Wang, Ming Zhou, Gengyin Li, and Qing Xia. 2023. "Incentivizing the Spatiotemporal Flexibility of Data Centers Toward Power System Coordination." *IEEE Transactions on Network Science and Engineering* 10 (3): 1766--1778. https://doi.org/10.1109/TNSE.2023.3234445.

[@@BIB33@@] 张乔榆、张兰、肖云鹏、戴晓娟、赖晓文. 2020. “南方（以广东起步）电力备用市场设计.” *中国电力* 53 (9): 27–36.

[@@BIB34@@] Independent Electricity System Operator (IESO). 2024. “Operating Reserve Markets.” https://www.ieso.ca/en/sector-participants/market-operations/markets-and-related-programs/operating-reserve-markets.

[@@BIB35@@] 国家发展改革委、国家能源局. 2025. 《电力辅助服务市场基本规则》. https://www.nea.gov.cn/20250429/df8e465e859245039b24fbbe21f04c5f/1590532f26ed4320ab7f6c86757f5c42.pdf.

[@@BIB36@@] 国家能源局华东监管局. 2023. 《华东电网备用辅助服务市场运营规则（试行）》. https://hdj.nea.gov.cn/CMSSITES/hddjwucm/news/newsFile/2023/12/1.0/QAJF0MFRKNZOU4P508XGV96IBNG4JTMZ.pdf.

[@@BIB37@@] PJM Interconnection. 2024. *Manual 12: Balancing Operations*, Revision 52, Section 4. https://www.pjm.com/-/media/DotCom/committees-groups/task-forces/rcstf/2024/20240717/20240717-item-02---rcstf-manual-12-revisions---clean.pdf.

[@@BIB38@@] Lawrence Berkeley National Laboratory. 2010. *Demand Response and Open Automated Demand Response Opportunities for Data Centers*, LBNL-3047E. https://eta-publications.lbl.gov/sites/default/files/demand_response_and_open_automated_demand_response_opportunities_for_data_centers_lbnl-3047e.pdf.

[@@BIB39@@] Zhang, Peng. 2021. "Optimization Operation Method of Virtual Data Center Clusters Considering Demand Response." PhD thesis, North China Electric Power University.

[@@BIB40@@] Aumann, Robert J., and Lloyd S. Shapley. 1974. *Values of Non-Atomic Games*. Princeton, NJ: Princeton University Press.

[@@BIB41@@] Ju, Ge, and Lizi Zhang. 2006. "A Study of Reserve Aumann-Shapley Pricing Mechanism in a Competitive Electricity Market." In *2006 International Conference on Power System Technology*, 1--4. IEEE. https://doi.org/10.1109/ICPST.2006.321498.

[@@BIB42@@] Cai, Zhi, Sai Dai, Hui Cui, et al. 2023. "Provincial Reserve Capacity Retention Scheme for Regional Power Grid (I): Mechanism Design." *Proceedings of the CSEE* 43 (1): 61--69.

[@@BIB43@@] Cai, Zhi, Qiang Ding, Hui Cui, et al. 2023. "Provincial Reserve Capacity Retention Scheme for Regional Power Grid (II): Optimization Model." *Proceedings of the CSEE* 43 (3): 1037--47.

[@@BIB44@@] Laporte, Gilbert, and François V. Louveaux. 1993. "The Integer L-Shaped Method for Stochastic Integer Programs." *Operations Research Letters* 13 (3): 133--142. https://doi.org/10.1016/0167-6377(93)90002-X.

[@@BIB45@@] Noyan, Nilay. 2012. "Risk-Averse Two-Stage Stochastic Programming with an Application to Disaster Management." *Computers & Operations Research* 39 (3): 541--559. https://doi.org/10.1016/j.cor.2011.03.017.

[@@BIB46@@] Brenner, Aron, Line Roald, and Saurabh Amin. 2025. "Strategic Data Center Load Shifting: Implications for Market Efficiency and Transmission Value." arXiv:2510.20805, revised 2026. https://doi.org/10.48550/arXiv.2510.20805.

[@@BIB47@@] NVIDIA. 2025. *NeMo Distributed Checkpoint User Guide*. NeMo Framework 25.04. https://docs.nvidia.com/nemo-framework/user-guide/25.04/nemotoolkit/checkpoints/dist_ckpt.html.

[@@BIB48@@] Independent Electricity System Operator (IESO). 2024. *Renewed Market Rules for the Ontario Electricity Market*, Chapter 0.5, Appendix 5.1, Sections 1.2.4–1.2.6, Issue 1.0, November 11. https://www.ieso.ca/-/media/Files/IESO/Document-Library/Renewed-Market-Rules-and-Manuals/market-rules/ieso-consolidated-renewed-market-rules.pdf.

[@@BIB49@@] 国家能源局山西监管办公室. 2023. 《山西正备用辅助服务市场交易实施细则（试行）》, 第四条、第七条. https://sxb.nea.gov.cn/xxgk/zcjd/202401/P020240119400749251760.pdf.

[@@BIB50@@] 湖南省市场监督管理局. 2024. 《关于开展2024年重点用能高校和数据中心能源计量审查工作的通知》, 第二、三部分（依据 JJF 1356.1—2023 开展审查）. https://amr.hunan.gov.cn/amr/zwx/xxgkmlx/ywx/jlx/202404/t20240428_33288306.html.

[@@BIB51@@] 国家市场监督管理总局、国家标准化管理委员会. 2024. 《电力需求响应监测与评价导则》, GB/T 32127—2024. 全国标准信息公共服务平台. https://std.samr.gov.cn/gb/search/gbDetailed?id=E4c4xKKjp8g%3D&mode=p.

[@@BIB52@@] De Maio, Vincenzo, Radu Prodan, Shajulin Benedict, and Gabor Kecskemeti. 2016. "Modelling Energy Consumption of Network Transfers and Virtual Machine Migration." *Future Generation Computer Systems* 56: 388–406. https://doi.org/10.1016/j.future.2015.07.007.

[@@BIB53@@] Zhang, Weiqi, Line A. Roald, Andrew A. Chien, John R. Birge, and Victor M. Zavala. 2020. “Flexibility from Networks of Data Centers: A Market Clearing Formulation with Virtual Links.” *Electric Power Systems Research* 189: 106723. https://doi.org/10.1016/j.epsr.2020.106723. 本地全文为2019年作者预印本。

[@@BIB54@@] Chen, Min, Ciwei Gao, Mohammad Shahidehpour, and Zuyi Li. 2021. “Incentive-Compatible Demand Response for Spatially Coupled Internet Data Centers in Electricity Markets.” *IEEE Transactions on Smart Grid* 12 (4): 3056–3069. https://doi.org/10.1109/TSG.2021.3053433.

[@@BIB55@@] Zhang, Yingbo, Hangxin Li, and Shengwei Wang. 2025. “Decarbonizing Data Centers through Regional Bits Migration: A Comprehensive Assessment of China's ‘Eastern Data, Western Computing’ Initiative and Its Global Implications.” *Applied Energy* 392: 126020. https://doi.org/10.1016/j.apenergy.2025.126020. 开放正式版及本地全文见第六章文献清单。

[@@BIB56@@] Zhao, Mengmeng, and Xiaoying Wang. 2021. “A Synthetic Approach for Datacenter Power Consumption Regulation towards Specific Targets in Smart Grid Environment.” *Energies* 14 (9): 2602. https://doi.org/10.3390/en14092602. 开放全文见第六章文献清单；本文不直接采用其惩罚系数数值。
