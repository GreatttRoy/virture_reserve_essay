# 基于数据中心空间可转移负荷的虚拟备用服务设计（修订稿中文版）

**作者：**左婧、卢嘉铭、冯浩洋、王清玲、王一波、杜文娇、曾镇扬、杨平

**作者单位：**（1）广东电网有限责任公司管理科学研究院，广东广州 510220；（2）华南理工大学，广东广州 510641。

**通讯作者：**卢嘉铭（202511083602@mail.scut.edu.cn）；杨平（eppyang@scut.edu.cn）。

**摘要：**本文研究由可中断智算任务空间迁移提供虚拟备用的问题。模型以任务数据量为基础，统一任务速率、带宽和调度周期的量纲，并纳入队列、传播时延、传输时长、迁移完成时间和共同截止时间。进一步以截止时未完成任务数为损失，建立样本条件风险价值（CVaR）模型，并映射为显式货币风险成本。跨区域虚拟备用联合体（CRVRC）通过联合报量报价与阶梯定价协调数据中心运营商和发电运营商。文中保留的三个算例仍是原确定性模型的基线结果，尚未用于验证新增的时延和风险模型。

**关键词：**虚拟备用服务；智算中心；任务空间迁移；截止时间；带宽；条件风险价值；联合定价

**中图分类号：**TM73；F123.9　**文献标志码：**A

# 引言

在全球能源低碳转型和新型电力系统建设背景下，风电、光伏等可再生能源大量接入电网，其出力的不确定性和波动性增加了电力系统的负荷变化，也对运行备用和多时间尺度调节能力提出了更高要求（Holttinen 等，2012；Lechl 等，2023）。传统备用主要由发电侧资源提供，但随着需求侧数字化设备和可控负荷快速增长，需求侧资源也开始成为系统灵活性的重要来源。

数据中心具有负荷规模大、任务可调度和用电功率可调等特点，因而具备参与电力系统调节的潜力。早期研究已验证数据中心提供调频和备用服务的可行性（Aikema 等，2013），后续研究进一步考虑了调频竞价、价格不确定性以及信息技术设备与制冷系统的协调控制（Wang 等，2019；Fu 等，2020）。近年来，相关研究开始关注数据中心需求响应的实际部署条件，以及负荷灵活性对系统成本和碳排放的影响（Coskun 等，2024；Senga 等，2026）。与此同时，辅助服务对响应速度、持续时间、容量规模和可用性验证具有明确要求，需求侧资源还需满足相应的市场准入条件（Gulotta 等，2023）。因此，数据中心能否提供备用服务，不仅取决于可参与调度的计算任务规模，还取决于这些任务能否通过延迟处理或跨数据中心迁移，在规定响应时间内形成可兑现的负荷调整。

数据中心的负荷调节能力主要来源于计算任务在时间和空间上的可调度性。在线交互任务对响应时间较为敏感，调节空间有限；具有期限容忍性的离线任务则可以通过延迟处理或跨中心迁移，改变不同时段和区域的用电需求。已有研究利用区域间电价、可再生能源和碳排放差异开展任务调度，以改善数据中心的运行经济性和环境效益（Yang 等，2023；Lindberg 等，2022；Zhu 等，2023）。在此基础上，Wan 等（2023）将数据中心的时空需求响应纳入电力系统转型与输电扩展规划，并综合考虑碳价格、碳排放流和服务器扩展。该研究主要关注数据中心需求响应对电力网络扩展和碳排放的长期影响，并未进一步考虑备用调用发生后，计算任务能否在规定的响应时间内，满足链路带宽、传输时延和任务截止时间等约束并完成跨区域迁移。因此，规划层面得到的可转移负荷规模难以直接作为运行阶段可按时调用和兑现的备用容量。为进一步判断可转移负荷能否在运行阶段转化为可兑现的备用容量，现有研究从网络传输成本、异构处理能力、任务排队和截止时间等方面描述了任务迁移和处理过程（Hogade 等，2022；Wang 等，2023；Ruiz Duarte 和 Fan，2023；Li 等，2023）。Han 等（2026）进一步将数据传输约束、工作负荷不确定性和时空灵活性纳入数据中心集群的调度能力评估。上述研究表明，可转移任务形成的负荷调节容量受到任务数据量、链路带宽、目的数据中心处理能力和时间要求的共同约束；若仅根据可迁出任务量或源端可能下降的负荷估计调节容量，可能将无法在规定时间内完成迁移和处理的任务计入可用资源，从而高估实际可兑现的备用容量。

上述约束决定了任务迁移在规定时间内能够释放的负荷规模，但是这不能直接作为电力系统可调用的备用容量。任务从数据中心迁出后，源端计算负荷随之下降；任务到达目的数据中心后，目的端则会因任务处理而增加用电。因此，源端释放的功率并不能直接全部视为系统备用，其可用规模还受到目的端处理能力、任务到达时间和新增用电支撑能力的限制。现有研究已从实时任务分配、输电约束和服务质量等方面分析数据中心的灵活调节能力（Dvorkin，2025；Tsiligkaridis 等，2025），并提出面向电—碳市场、隐私保护和负荷聚合商的协调方法（Zeng 等，2024；Ruan 等，2024；Zhang 等，2024）。相关研究还讨论了不依赖跨中心迁移的多数据中心协同需求响应，以及利用任务迁移辅助关键负荷恢复等应用（Acun 等，2024；Liu 等，2023）。其中，Wu 等（2023）考虑地理分散数据中心的时间、空间及综合能源灵活性，建立了电—热协调运行与双层交互模型，并通过激励和利润分享机制促进数据中心参与系统调节。该研究主要关注数据中心时空灵活性参与电—热协调及其经济激励，尚未针对跨区域备用服务同时描述任务迁移造成的源端负荷下降、目的端新增用电及其发电备用支撑关系。若仅依据源端释放功率确定可用容量，可能将目的端新增用电无法获得相应支撑的部分计入申报容量，因而难以保证备用服务的完整履约条件。

数据中心参与备用辅助服务市场还需进一步确定申报量及相应的申报价格，现有研究已经考虑数据中心参与需求响应市场时的负荷不确定性、分段报价和风险约束（Wang 等，2024），Wu 等（2026）采用博弈模型刻画地理分布式数据中心与电力系统参与者之间的策略互动，为分析数据中心在市场环境下的策略性申报提供了方法基础。同时随着数据中心用电规模扩大，其可能具备影响市场价格的能力，Sun 等（2020）将运营多个数据中心的云服务商视为价格制定者，分析了任务转移对节点边际电价和市场出清结果的影响。而对于多类灵活资源的联合市场参与，Yang 等（2023）和 Mei 等（2023）分别研究了虚拟电厂参与能量、备用和调频市场的联合竞价，以及动态需求响应价格和用户满意度对报价决策的影响；Wang 等（2023）进一步考虑了能量—备用自调度、备用质量和未交付惩罚，Li 等（2023）则研究了不确定性和偏差惩罚下的鲁棒报价。总体来看，现有研究已从报价风险、策略互动、市场力、联合竞价和履约约束等方面为灵活资源参与市场提供了方法基础。

然而，现有研究尚缺乏面向数据中心与目的区域备用机组联合参与备用市场的量价申报方法，此类虚拟备用服务不同于单一灵活资源独立提供的备用服务，其可用容量由任务迁移释放的源端功率和目的区域机组支撑新增用电的备用能力共同决定，申报价格也需综合反映任务迁移成本、截止违约风险成本和机组备用成本。基于这一耦合关系，需要将数据中心与目的区域备用机组组织为联合主体，并建立相应的报量报价机制，将物理可用容量、履约风险和服务成本映射为备用申报量及其价格。

因此，本文提出基于数据中心空间可转移负荷的虚拟备用服务设计。主要贡献包括：

1. 建立统一任务数据量、处理能力、带宽、传输与传播时间、队列、迁移完成时间和共同截止时间的迁移模型；
2. 设计火电-数据中心联合虚拟备用服务，构建考虑机会成本、风险成本、迁移成本和博弈因素的数据中心报量报价报价策略；
3. 构建了考虑可再生能源不确定性和功率缺失等方面的整体考虑分省别用的调用场景，提出电能量和备用鲁棒联合优化模型；
4. 通过改进IEEE14 算例形成的多区域算例，验证了所提方法的有效性。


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

参照 Zhang（2021）的离散多级队列，$d$表示任务等待年龄。假设任务具有共同释放时段$t_0$和共同截止时段$t_D$，令$D=t_D-t_0$。新到达和迁移到达的任务进入年龄为零的队列，未处理任务每周期推进一个年龄层。由于$p$和$y$为速率变量，进入队列平衡式时均乘以调度周期$\Delta t$转换为任务数量：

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

置信水平 $\theta\in(0,1)$ 下，样本条件风险价值（CVaR）按 Han 等（2026）的线性化形式计算：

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

为验证跨区域虚拟备用服务的经济性，构建两区域虚拟备用仿真模型（Gao 等，2025；Zou 等，2024）。

假设$M$个跨区域虚拟备用联合体$\mathcal{M} = \left\{ {1,2, \ldots ,M} \right\}$和$N_{\mathrm{trad}}$个区域$i$传统备用机组$G_{{\mathrm{trad}}}^i = \left\{ {1,2, \ldots ,N_{\mathrm{trad}}} \right\}$参与市场竞价，仅考虑区域$j$向区域$i$提供虚拟备用服务。各主体提交阶梯报价曲线后，以最小化区域$i$的总成本为目标进行优化（Zhang，2021）。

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

[33] Gao, Delin, Song Yang, Xin Tian, et al. 2025. "Collaborative Optimal Scheduling of Port Logistics-Energy Flow Considering Reserve Services in Electricity Market." *Port Operation*.

[34] Zhang, Peng. 2021. "Optimization Operation Method of Virtual Data Center Clusters Considering Demand Response." PhD thesis, North China Electric Power University.

[35] Zou, Peng, Xiaorui Cui, Xiran He, et al. 2024. "Design and Practice of Ancillary Service Market Mechanism for Power Reserve in Shanxi Province." *Power System Technology* 48 (6): 2490--2501.
