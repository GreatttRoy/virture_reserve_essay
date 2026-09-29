# 基于数据中心空间可转移负荷的虚拟备用服务设计（修订稿中文版）

**作者：**左婧、卢嘉铭、冯浩洋、王清玲、王一波、杜文娇、曾镇扬、杨平

**作者单位：**（1）广东电网有限责任公司管理科学研究院，广东广州 510220；（2）华南理工大学，广东广州 510641。

**通讯作者：**卢嘉铭（202511083602@mail.scut.edu.cn）；杨平（eppyang@scut.edu.cn）。

**摘要：**本文研究由可中断智算任务空间迁移提供虚拟备用的问题。模型以任务数据量为基础，统一任务速率、带宽和调度周期的量纲，并纳入队列、传播时延、传输时长、迁移完成时间和共同截止时间。进一步以截止时未完成任务数为损失，建立样本条件风险价值（CVaR）模型，并映射为显式货币风险成本。跨区域虚拟备用联合体（CRVRC）通过联合报量报价与阶梯定价协调数据中心运营商和发电运营商。文中保留的三个算例仍是原确定性模型的基线结果，尚未用于验证新增的时延和风险模型。

**关键词：**虚拟备用服务；智算中心；任务空间迁移；截止时间；带宽；条件风险价值；联合定价

**中图分类号：**TM73；F123.9　**文献标志码：**A

# 1 引言

随着可再生能源大规模并网，电力系统备用容量需求显著增加，跨区域备用资源优化配置成为保障系统安全经济运行的重要问题。现有研究主要围绕备用需求评估、区域备用共享及多能协同调度展开。相关研究（Dong 等，2017；Holttinen 等，2012；Li 等，2025；Cai 等，2023a；Cai 等，2023b）分别从动态备用配置和区域联合优化等角度提升了备用资源配置效率，但研究对象主要集中于供给侧灵活资源，尚未充分挖掘需求侧可调节负荷的跨区域备用潜力。

相比传统可调节负荷，数据中心负荷具有高功率密度、时空可转移性强等特点，可通过算力任务迁移改变区域间电力需求分布，形成跨区域虚拟备用资源，为缓解输电阻塞、提高备用资源利用效率提供了新的途径。因此，数据中心被认为是新型电力系统的重要需求侧灵活资源，其参与备用优化与市场出清亟需建立能够反映时空迁移特性的负荷模型及协同调度机制。

本文考虑的参与者是以智算任务为主营业务的计算中心，主要执行模型训练、可中断批量推理、基因检测、动画渲染等可暂停、可检查点保存并可恢复的任务。任务输入或检查点数据可用 GB、TB 等数据量描述。虚拟备用的主要物理基础是任务的空间迁移灵活性，受任务可迁移性、源端与目的端处理能力以及中心间链路带宽共同制约。截止时间、排队、传播时延和迁移完成时间用于保证备用能力估计完整，不改变备用产品以空间迁移为核心的定义。

针对数据中心负荷建模问题，相关研究（Zhang 等，2024；Yang 等，2021；Lindberg 等，2022）分别从负载分配优化、跨区域迁移、碳导向调节等方面开展研究，验证了数据中心参与电网优化运行的可行性。Han 等（2026）将任务数据量、分配带宽、传输时间和离散调度时段联系起来；Zhu 等（2023）以 Gbps 表示光链路带宽，并指出带宽和目的端处理能力可能成为空间迁移能力的限制因素。

在调度优化与市场机制方面，相关研究（Wu 等，2023；Yang 等，2024；Wan 等，2023）进一步研究了数据中心参与电网运行的激励分配、算电协同及碳导向需求响应等机制。然而，现有研究主要聚焦需求响应、能耗优化及碳减排，对数据中心空间可转移负荷参与跨区域备用服务的联合建模、联合报量报价及市场出清机制研究仍显不足，尤其缺乏数据中心与备用机组联合形成虚拟备用资源的申报与交易框架。

本文针对上述问题，提出基于智算任务空间迁移的虚拟备用服务设计。主要贡献包括：1）建立统一任务数据量、处理能力、带宽、传播与传输时间、队列、迁移完成时间和共同截止时间的迁移模型；2）建立样本 CVaR 模型，将截止违约映射为货币风险成本；3）设计多个智算中心与火电机组联合参与的虚拟备用服务及报量报价机制。

# 2 适配虚拟备用服务的数据中心负荷建模

## 2.1 迁移能力与约束建模

数据中心负荷的时空转移特性是虚拟备用服务的基础,根据时间延迟敏感性，可将负荷划分为在线负载与离线负载两类。在线负载时间弹性低，参与虚拟备用的潜力有限；离线负载具有较强时间灵活性，其中计算密集型任务迁移成本较低、时空弹性较高，是虚拟备用的主要资源。

本文以可空间迁移的计算密集型任务为研究对象，将任务迁移量建模为决策变量，并以单位服务器处理能力表征任务处理能力。设调度周期为 $\Delta t$ 小时，任务到达、处理和迁移速率的单位均为任务/小时；$s$ 为单个任务的平均数据量，单位为 GB/任务；$B_{uv,t}$ 为链路带宽，单位为 GB/小时。因此，在一个调度周期内，迁移数据量和可用链路容量均以 GB 计：

$$
s y_{u\to v,t}\Delta t \le B_{uv,t}\Delta t,\quad 0\le B_{uv,t}\le\overline B_{uv},\quad (u,v)\in\mathcal E\qquad (1)
$$

$$
\left\{\begin{aligned}
P_{IDC,i,t}
&=\sum_{u\in U_i}\left[\alpha_{u,t}p_{u,t}+P_{u,t}^{\mathrm{mig}}\right]+\beta_{i,t},\\
P_{u,t}^{\mathrm{mig}}
&=\frac{\displaystyle\sum_{v:(u,v)\in\mathcal E}E_{uv,t}^{\mathrm{send}}
+\displaystyle\sum_{v:(v,u)\in\mathcal E}E_{vu,t}^{\mathrm{recv}}}{1000\Delta t}.
\end{aligned}\right.\qquad (2)
$$

式（2）采用数据中心设施侧口径：$\alpha_{u,t}p_{u,t}$ 与 $\beta_{i,t}$ 分别表示正常任务执行及基础运行功率，包含日常通信开销；$P_{u,t}^{\mathrm{mig}}$ 仅表示跨中心迁移新增的检查点保存、打包、发送、接收和恢复功率。$E^{\mathrm{send}}$、$E^{\mathrm{recv}}$ 为各时段实际发生的设施侧额外能耗（kWh），不包含正常计算及已计入基础模型的日常通信能耗。$\Delta t$ 为小时，除以 $1000\Delta t$ 后功率单位为 MW。设施辅助用电已包含在能耗系数中，因此不再显式乘 PUE。

$$
 p_{u,t}=\sum_{d=0}^{D}p_{u,t}^{(d)},\qquad y_{u\to v,t}=\sum_{d=0}^{D}y_{u\to v,t}^{(d)}\qquad (3)
$$

数据中心持续接收不同批次的任务，各批次到达时间不同；同一批次内的任务同时到达，并具有共同截止时间。参照 Zhang（2021）的离散队列结构，以下以一个给定批次为对象描述队列递推及截止风险，其到达时段和截止时段分别记为 $t_0$ 和 $t_D$，以 $t_D$ 时段结束为该批次的完成截止时刻。式（3a）中 $t>t_0$ 时到达速率为零仅针对该批次，不表示数据中心停止接收其他批次；不同批次各有对应的到达时段和截止时段。$d$ 表示任务自释放以来的累计经过时段数，迁移不重置该批次的释放时段或截止时间；对给定批次，时段 $t$ 对应 $d=t-t_0$ 的队列层。下述队列量和截止损失均按该批次统计，多个批次并行运行时，处理能力上限须由各批次共同满足。

$$
d=t-t_0,\qquad D=t_D-t_0,\qquad a_{u,t}(\xi)=0\quad(t>t_0).\qquad (3a)
$$

仅任务外部到达速率存在不确定性。$\widehat a_{u,t}$ 为预测到达速率，$\xi_{u,t}$ 为随机预测误差，单位均为任务/小时。外部到达仅指用户新提交的任务，中心间迁入任务不重复计入。$\ell$ 是误差样本 $\xi_\ell$ 的编号，不是另一项不确定性；样本须满足到达速率非负。

$$
a_{u,t}(\xi)=\widehat a_{u,t}+\xi_{u,t}\ge0,\qquad a_{u,t,\ell}=a_{u,t}(\xi_\ell),\quad \ell=1,\ldots,L.\qquad (3b)
$$

其中，$P_{IDC,i,t}$ 为节点 $i$ 的数据中心在时段 $t$ 的功耗，单位为 MW；$IDC$ 为含数据中心的节点集合，$U_i$ 为节点（区域）$i$ 的数据中心集合，$U$ 为全部参与建模的数据中心集合。$\alpha_{u,t}$ 和 $\beta_{i,t}$ 为功耗模型系数，后者表示节点 $i$ 的固定功率。$\overline p_{u,t}$ 为数据中心 $u$ 在时段 $t$ 的确定性处理速率上限。$y_{v\to u,t}$、$y_{u\to v,t}$ 分别为迁入、迁出任务速率，单位为任务/小时；$\overline B_{uv}$ 为链路带宽上限，$B_{\mathrm{IDC}}^{ij}$ 为区域 $i$ 和 $j$ 之间存在通信连接的数据中心对集合。$q_{u,t}^{(d)}$ 在模型中表示包含等待任务和已到达迁移任务的第 $d$ 层可用队列量；用户新提交任务的外部到达速率单独记为 $a_{u,t}$，以区分到达与队列状态。

队列层按任务自释放以来的累计经过时段数划分，第 $k$ 层任务迁出表示其迁出时已累计经过 $k$ 个时段。对给定批次，$k=h-t_0$。

$\mathcal M_{u,t,d,\ell}$ 定义为样本 $\ell$ 下，恰好在时段 $t$ 到达中心 $u$ 并进入第 $d$ 层的所有迁移记录 $(v,h,k)$ 的集合。其中，$v$ 为源中心，$h$ 为迁出时段，$k$ 为迁出时的队列层编号；$\mathcal E$ 为可用迁移链路集合，$n_{vu,h,\ell}$ 为迁移到达所需的时段偏移，见式 (5a)。集合中的两项等式分别限定到达时段和到达时的累计经过时段数。该集合是用于筛选迁入项的索引集合，不是新增决策变量；没有符合条件的迁移时，对应求和为零。

$$
\mathcal M_{u,t,d,\ell}=\left\{\begin{aligned}
(v,h,k):\ &(v,u)\in\mathcal E,\quad t_0\le h\le t,\quad 0\le k\le D,\\
&h+n_{vu,h,\ell}=t,\quad k+n_{vu,h,\ell}=d
\end{aligned}\right\}.\qquad (3c)
$$

式 (3d) 第一条表示：当前层可用任务 = 本时段新释放的任务 + 上一时段未完成且留在本中心的任务 + 本时段恰好迁移到达的任务。指示函数用于把前两种来源放入正确的层：新释放任务仅进入 $d=0$ 层，所以乘以 $\mathbf 1_{\{d=0\}}$；上一时段第 $d-1$ 层的剩余任务经过一个时段后进入第 $d$ 层，所以仅在 $d\ge1$ 时加入。迁入任务按式 (3c) 归入到达时的层，迁移期间经过的时段也计入 $d$。指示函数仅用于统一书写各层递推，不表示额外的概率或调度决策。

队列递推及任务守恒关系为：

$$
\left\{\begin{aligned}
q_{u,t,\ell}^{(d)}
&=\mathbf 1_{\{d=0\}}a_{u,t,\ell}
+\mathbf 1_{\{d\ge1\}}r_{u,t-1,\ell}^{(d-1)}
+\sum_{(v,h,k)\in\mathcal M_{u,t,d,\ell}}y_{v\to u,h,\ell}^{(k)},\\
r_{u,t,\ell}^{(d)}
&=q_{u,t,\ell}^{(d)}-p_{u,t,\ell}^{(d)}
-\sum_{v:(u,v)\in\mathcal E}y_{u\to v,t,\ell}^{(d)}\ge0,\\
p_{u,t,\ell}^{(d)}&\ge0,\qquad y_{u\to v,t,\ell}^{(d)}\ge0,
\qquad d=0,\ldots,D.
\end{aligned}\right.\qquad (3d)
$$

其中，$q_{u,t,\ell}^{(d)}$ 为可用队列量，$p_{u,t,\ell}^{(d)}$ 为实际完成任务速率，$y_{u\to v,t,\ell}^{(d)}$ 为迁出速率，$r_{u,t,\ell}^{(d)}$ 为时段结束后的队列剩余量。以上均采用任务/小时表达，乘以 $\Delta t$ 后得到任务数。因此，$r_{u,t_D,\ell}^{(d)}\Delta t$ 为截止时第 $d$ 层的未完成任务数。$t_0$ 前的剩余量和迁移量均为零，第零层不存在上一层，故其前一层剩余项取零（定义 $r_{u,t,\ell}^{(-1)}=0$），但第零层本时段处理后的剩余量 $r_{u,t,\ell}^{(0)}$ 可以大于零，并在下一时段转入第一层。指示函数 $\mathbf 1_{\{A\}}$ 在条件 $A$ 成立时为 1，否则为 0；总迁移速率为 $y_{u\to v,t,\ell}=\sum_{d=0}^{D}y_{u\to v,t,\ell}^{(d)}$。任务到达前不得处理，不得重复处理。已迁移一次的任务不得再次计入迁出量，符合单次迁移假设。截止后才到达的任务保留为在途未完成任务，不能从任务守恒中删除。

名义计划是在预测到达量（$\xi=0$）下制定的调度计划，必须满足任务提交者或服务协议规定的截止要求：

$$
H(x,0)=0.\qquad (3e)
$$

$H$ 在式（22a）定义，同时包含中心内剩余任务和在途未完成任务。因此，名义截止要求针对全部任务，而不是只清零某一队列层。不确定样本保留截止剩余量，不再强制剩余量或 $H_\ell$ 为零。

每个中心、每个时段的处理能力上限为给定的确定参数：

$$
0\le p_{u,t,\ell}=\sum_{d=0}^{D}p_{u,t,\ell}^{(d)}\le\overline p_{u,t},\quad u\in U,\ t\in T,\ \ell=1,\ldots,L.\qquad (4)
$$

不引入处理能力、故障或带宽的不确定性。不同样本的带宽分配是调度决策，均受式（1）中相同的确定链路上限限制；式（1）逐样本成立。全文其他位置未标样本下标的调度变量表示名义量。

一次迁移批次的数据量、传输时间和传播时延为：

$$
S_{uv,t,\ell}=s\,y_{u\to v,t,\ell}\Delta t,\qquad
\tau_{uv,t,\ell}^{\mathrm{tx}}=\frac{S_{uv,t,\ell}}{B_{uv,t,\ell}},\qquad
\tau_{uv}^{\mathrm{prop}}=\frac{d_{uv}}{3600\,c_f}.\qquad (5)
$$

其中，$s$ 的单位为 GB/任务，$B$ 为 GB/小时，$\Delta t$ 为小时，$d_{uv}$ 为路由距离（km），$c_f$ 为光纤中的有效传播速度，取 $c_f\approx2\times10^5$ km/s（约 $0.67c$，$c$ 为真空光速）。$d_{uv}/c_f$ 得到秒，除以 3600 后转换为小时；因此式 (5) 中的传播时延与传输时间、调度周期均以小时计。纯传输占用时段数和含传播时延的到达偏移为：

$$
\left\{\begin{aligned}
n_{uv,t,\ell}^{\mathrm{tx}}
&=\left\lceil\frac{\tau_{uv,t,\ell}^{\mathrm{tx}}}{\Delta t}\right\rceil,\\
n_{uv,t,\ell}
&=\left\lceil\frac{\tau_{uv,t,\ell}^{\mathrm{tx}}+\tau_{uv}^{\mathrm{prop}}}{\Delta t}\right\rceil.
\end{aligned}\right.\qquad (5a)
$$

$\lceil z\rceil$ 表示不小于 $z$ 的最小整数，例如 1.2 个周期向上取整为 2 个周期。数据于 $t+n_{uv,t,\ell}$ 时段到达，到达前不得处理。正迁移量须分配正带宽；无迁移时传输时间和时段偏移取零，不计算 $0/0$。名义备用迁移须满足式（7a）的响应窗口与截止条件，并同时满足队列和处理约束；截止前到达本身不保证截止前完成。

链路带宽换算为：

$$
B[\mathrm{GB/h}]=450\,B[\mathrm{Gbps}].\qquad (5b)
$$

$\alpha_{u,t}$ 为单位任务功耗系数，单位为 MW/(任务/小时)，等价于 MWh/任务；$\beta_{i,t}$ 为固定功率（MW）。不同中心的系数不同，相同迁移速率在源端减少计算功率 $\alpha_{u,t}y_{u\to v,t}$ MW，在目的端增加 $\alpha_{v,t+n_{uv,t}}y_{u\to v,t}$ MW，两者通常不相等，净备用还须计入式（2）的迁移功率。目的端备用约束采用目的中心自身系数。迁移改变处理位置及可处理时刻，需要兑现的备用报量限制可执行负荷，两者影响实际完成量；单纯的报价价格不直接改变处理量。本文用离散队列描述该批可暂停任务，CVaR 计算方法参考 Han 等（2026），不对同一批任务另加其式（9）的短时间尺度排队时延近似。后续可再生能源盒式不确定集须在建立电网联合模型时明确衔接，本节不加入电网不确定性模型。

基于上述约束，定义跨区域数据中心迁移能力。考虑区域$i$和区域$j$，其中区域$i$数据中心集合为${U_i}$，区域$j$数据中心集合为${V_j}$。两个数据中心之间及区域间总迁移能力为：

$$
M_{u \to v}^{i \to j}\left( t \right) = {y_{u \to v,t}} \cdot {\alpha _u},u \in {U_i},v \in {V_j}\qquad (6)
$$

$$
M_{{\mathrm{total}}}^{i \to j}\left( t \right) = \sum_{\left( {u,v} \right) \in B_{{\mathrm{IDC}}}^{ij}} {y_{u \to v,t}} \cdot {\alpha _u}\qquad (7)
$$

其中，$M_{u \to v}^{i \to j}\left( t \right)$为时刻$t$从区域$i$的数据中心$u$迁移至区域$j$的数据中心$v$的可迁移负荷容量，${\alpha _u}$为数据中心$u$的功率转换系数,
$M_{{\mathrm{total}}}^{i \to j}\left( t \right)$为时刻$t$从区域$i$迁移至区域$j$的总迁移负荷容量。

## 2.2 跨区域机组---数据中心联合备用容量建模

本文提出的虚拟备用服务通过将区域 $i$ 中可中断智算任务迁移至区域 $j$，降低区域 $i$ 的用电负荷，并由区域 $j$ 的发电备用机组支持迁入后的新增负荷。令 $T_t^{\mathrm{res}}$ 为备用响应窗口，只有数据可在该窗口内到达且能在共同截止时间前完成的迁移路径，才计入可兑现备用：

$$
\mathcal E_t^{\mathrm{res}}=\{(u,v)\in\mathcal E:\tau_{uv,t}^{\mathrm{tx}}+\tau_{uv}^{\mathrm{prop}}\le T_t^{\mathrm{res}},\ t+n_{uv,t}\le t_D\}.\qquad (7a)
$$

因此，源端释放负荷只在迁移完成后纳入备用容量。源端系数与目的端系数不同会导致释放功率与新增功率不同；发电备用必须覆盖目的端新增功率，而不能直接按源端削减量代替。

为按目的端实际到达周期归集迁移任务，定义到达集合
$\mathcal A_{v,t'}=\{(u,t):(u,v)\in\mathcal E_t^{\mathrm{res}},\ t+n_{uv,t}=t'\}$。

备用容量以相对于无迁移运行计划的净功率变化计量。源端计算负荷削减扣除响应时段仍存在的额外迁移功率；目的端支撑需求包含计算负荷增量及该时段实际发生的额外迁移功率。接收和恢复功率按实际发生时段计入，即使该时段没有新的计算任务到达。

$$
R_{\mathrm{release}}^{i,u}(t)=\alpha_{u,t}\sum_{v:(u,v)\in\mathcal E_t^{\mathrm{res}}}y_{u\to v,t}-P_{u,t}^{\mathrm{mig}}\ge0\qquad (8)
$$

$$
R_{\mathrm{release}}^i(t)=\sum_{u\in U_i}R_{\mathrm{release}}^{i,u}(t)\qquad (9)
$$

$$
R_{\mathrm{consume}}^{j,v}(t\prime)=\alpha_{v,t\prime}\sum_{(u,t)\in\mathcal A_{v,t\prime}}y_{u\to v,t}+P_{v,t\prime}^{\mathrm{mig}}\qquad (10)
$$

$$
R_{\mathrm{consume}}^j(t\prime)=\sum_{v\in V_j}R_{\mathrm{consume}}^{j,v}(t\prime)\qquad (11)
$$

$$
R_{\mathrm{consume}}^j(t\prime)\le\sum_{g\in G_j}R_{g,t\prime}^{\mathrm{gen}}\qquad (12)
$$

$$
s y_{u\to v,t}\Delta t\le B_{uv,t}\Delta t,\quad (u,v)\in\mathcal E_t^{\mathrm{res}}\qquad (13)
$$

其中，$R_{\mathrm{release}}^{i,u}(t)$、$R_{\mathrm{release}}^i(t)$ 分别为区域 $i$ 中迁出数据中心 $u$ 及全部数据中心在时段 $t$ 可释放的功率；$R_{\mathrm{consume}}^{j,v}(t)$、$R_{\mathrm{consume}}^j(t)$ 分别为区域 $j$ 中迁入数据中心 $v$ 及全部数据中心因接收迁移任务而增加的功率，按任务实际到达时段计入。$\alpha_{v,t}$ 为数据中心 $v$ 的单位任务量功耗系数，单位为 MW/(任务/小时)；$G_j$ 为区域 $j$ 的备用机组集合，$R_{g,t}^{\mathrm{gen}}$ 为机组 $g$ 的可用备用容量，单位为 MW；$\overline B_{uv}$ 为数据中心 $u$ 与 $v$ 之间的带宽上限，单位为 GB/小时。源端负荷削减须满足 $\mathcal E_t^{\mathrm{res}}$ 中的迁移完成条件方可兑现为备用；备用响应窗口和截止时间共同筛除无法及时兑现的迁移。

综合考虑上述约束，构建跨区域虚拟备用服务的最大备用容量优化模型：

$$
\max_x R_{\mathrm{virtual}}^{i\leftarrow j}(t)=R_{\mathrm{release}}^i(t)\qquad (14)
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
\sum_{v\in V_j}\left[\alpha_{v,t\prime}\sum_{(u,h)\in\mathcal A_{v,t\prime}}y_{u\to v,h}+P_{v,t\prime}^{\mathrm{mig}}\right]\le\sum_{g\in G_j}R_{g,t\prime}^{\mathrm{gen}},\quad\forall t\prime\qquad (17)
$$

$$
\sum_{v:(u,v)\in\mathcal E_t^{\mathrm{res}}}y_{u\to v,t}
\le\sum_{d=0}^{D}q_{u,t}^{(d)},\quad \forall u\in U_i
\qquad (18)
$$

$$
y_{u\to v,t}\ge0,\quad (u,v)\in\mathcal E_t^{\mathrm{res}},\qquad
y_{u\to v,t}=0,\quad (u,v)\notin\mathcal E_t^{\mathrm{res}}\qquad (19)
$$

其中，$R_{\mathrm{virtual}}^{i\leftarrow j}(t)$ 为区域 $i$ 从区域 $j$ 获得的虚拟备用容量；$p_{v,t}^{\mathrm{base}}$ 为目的数据中心迁移前的基线处理速率。

式（3a）—（5b）及共同截止时间约束同时作用于上述优化。因而，在其他输入固定时，增加队列、迁移完成时间和截止时间约束只会缩小或保持可行域，计算得到的虚拟备用容量不会增加；若备用响应窗口相对迁移时间足够宽，最优容量可能不变；窗口过短时，部分链路无法提供即时备用。

# 3 基于数据中心空间可转移负荷的虚拟备用服务设计

## 3.1 产品设计

本文提出一种跨区域虚拟备用联合体（Cross---Regional Virtual Reserve
Consortium, CRVRC）商业模式，通过联合报量报价机制参与备用市场。

### 3.1.1 跨区域虚拟备用联合体组织架构

CRVRC由数据中心运营商（DCO）和区域$j$备用机组运营商（GO---j）组成，数据中心运营商在区域$i$和区域$j$均拥有数据中心设施。联合体内部通过合约明确各方权责：

1）DCO：

在区域$i$数据中心集合${U_i}$，在区域$j$数据中心集合${V_j}$，提供可迁移任务速率$\sum_{u \in {U_i}} \sum_{v \in {V_j}} {y_{u \to v,t}}$；在区域$j$数据中心接收来自区域$i$的迁移任务；提供带宽资源${\overline{B}_{uv}}$；负责数据迁移技术实施和服务质量保障；分享备用服务收益，承担迁移成本和运营成本。

2）GO---j：

提供发电备用容量$\sum_{g \in {G_j}} R_{g,t}^{{\mathrm{gen}}}$，支撑区域$j$增加电力负荷；保障电网安全运行；享备用服务收益，获得备用容量费。

### 3.1.2 联合报量报价机制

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

# 4 基于数据中心空间可转移负荷的虚拟备用服务定价方法

## 4.1 虚拟备用服务综合成本分析

跨区域虚拟备用服务总成本由数据中心迁移成本、机会成本、风险成本和备用机组成本组成。以包含迁移安排、备用报量及相应处理安排的调度决策 $x$ 为自变量，批次调度区间内的总成本为：

$$
C_{\mathrm{total}}(x)
=\sum_{\tau=t_0}^{t_D}\left[C_{\mathrm{mig}}(\tau,x)+C_{\mathrm{gen}}(\tau,x)\right]
+C_{\mathrm{opp}}^{\mathcal T}+C_{\mathrm{risk}}(x).
\qquad (22)
$$

其中，$C_{\mathrm{mig}}(\tau,x)$ 为迁出与迁入数据中心因迁移操作产生的额外用电成本；$C_{\mathrm{opp}}^{\mathcal T}$ 为选择参与虚拟备用而放弃的最优常规需求响应收益，在整个调度区间内计入一次；$C_{\mathrm{risk}}(x)$ 为任务未能在截止时间前完成所产生的风险成本，由截止未完成任务数的 CVaR 映射得到，同一批任务计入一次；$C_{\mathrm{gen}}(\tau,x)$ 为备用机组成本，为 CRVRC 向备用机组购买备用服务需要支付的成本。各项成本单位均为元。以下分别说明机会成本和风险成本的计算方法。

本文计算已选择参与虚拟备用的单一数据中心资源池，常规需求响应收益作为机会成本基准另行计算，不组合两种服务，也不组合相反方向的调节行为。因此，选择虚拟备用所产生的机会成本，是放弃不进行跨区域迁移、仅参与常规需求响应时可获得的最优收益。令 $\boldsymbol{\gamma}$ 表示常规需求响应调度决策，其在调度区间内的收益为

$$
\Pi_{\mathrm{DR}}(\boldsymbol{\gamma})
=\sum_{\tau\in\mathcal T}\sum_{w\in U_i\cup V_j}
\left[\lambda_{w,\tau}^{\downarrow}R_{w,\tau}^{\downarrow}(\boldsymbol{\gamma})
+\lambda_{w,\tau}^{\uparrow}R_{w,\tau}^{\uparrow}(\boldsymbol{\gamma})\right]\Delta t.\qquad (22f)
$$

其中，$R^{\downarrow}$ 和 $R^{\uparrow}$ 分别为符合需求响应结算条件的下调、上调功率，单位为 MW；$\lambda^{\downarrow}$ 和 $\lambda^{\uparrow}$ 为相应的电量补偿价格，单位为元/MWh。需求响应收益的单位为元。响应量须满足相应项目的基线、任务和处理能力约束。需求响应可行集合通过以下约束保证资源池每个响应时段只选择一个调节方向：

$$
\sum_{w\in U_i\cup V_j}R_{w,\tau}^{\downarrow}
\le \overline R_{\tau}^{\downarrow}b_{\tau},\qquad
\sum_{w\in U_i\cup V_j}R_{w,\tau}^{\uparrow}
\le \overline R_{\tau}^{\uparrow}(1-b_{\tau}),\qquad
b_{\tau}\in\{0,1\}.\qquad (22g)
$$

其中，$b_{\tau}=1$ 表示选择下调，$b_{\tau}=0$ 表示选择上调；$\overline R_{\tau}^{\downarrow}$ 和 $\overline R_{\tau}^{\uparrow}$ 分别为资源池可提供的下调、上调功率上限。常规需求响应基准方案在同一时段不组合相反方向的调节行为。

相同数据中心不进行跨区域迁移时的最优常规需求响应收益，也是选择虚拟备用所放弃的收益：

$$
C_{\mathrm{opp}}^{\mathcal T}=V_{\mathrm{DR}}^{0}=\max_{\boldsymbol{\gamma}\in\mathcal Z_0}\Pi_{\mathrm{DR}}(\boldsymbol{\gamma}).\qquad (22h)
$$

其中，$\mathcal Z_0$ 是相同数据中心和任务在不进行跨区域迁移、仅参与常规需求响应时的可行集合，保留任务到达、处理能力上限、队列和截止时间约束，并允许不参加需求响应。

本文资源池已选择参与虚拟备用，因此，$C_{\mathrm{opp}}^{\mathcal T}$ 是资源池在整个调度区间内的一次性机会成本，单位为元；不按迁移任务量、传输路径或调度时段重复计费。计算该放弃收益时，不再将相应的常规需求响应收益计入虚拟备用方案。

基准调度变量 $\boldsymbol{\gamma}$ 单独优化以获得 $V_{\mathrm{DR}}^{0}$，不与虚拟备用调度变量 $x$ 同时执行。


截止风险成本对同一批任务只计入一次。对于包含迁移安排、备用报量及相应处理安排的 $x$，定义截止违约损失为
$$
H(x,\xi)=\Delta t\sum_{u\in U}\sum_{\tau=t_0}^{t_D}
\left[a_{u,\tau}(\xi)-p_{u,\tau}(x,\xi)\right]\ge0,
\qquad H_\ell(x)=H(x,\xi_\ell).\qquad (22a)
$$

$\xi$ 表示外部任务到达速率的随机预测误差，$\xi_\ell$ 为第 $\ell$ 个误差样本。样本下实际处理速率须遵守同一套任务守恒调度约束及调度可获得的信息，不能独立任意选择以降低损失。同一批次同时到达的假设下，该批任务量在到达时可观察；这不意味着提前知道其他未来不确定因素。处理能力上限始终为确定参数。

$H(x,\xi)$ 是面向全部参与建模的数据中心、针对共同截止时段 $t_D$ 结束时的任务截止违约损失函数，表示累计外部到达任务数减去累计实际完成任务数，单位为任务。它不是单个中心、单个时段的响应时延裕度。$H>0$ 表示存在未按时完成的任务；$H=0$ 表示该批任务全部按时完成。该批任务在 $t_0$ 前没有初始积压，两项求和仅统计同一批任务；内部迁移不重复计为新提交，任务不得重复完成。截止时仍在队列、尚未完成执行或处于迁移途中的任务均未完成，已包含在累计差额中，无需增加独立在途决策变量。可用队列剩余量和在途库存核查这一任务守恒关系。

名义计划满足式（3e）。不确定样本不强制截止清零，而保留非负未完成量，通过风险容忍约束和货币罚价限制它。参考 Han 等（2026）的样本 CVaR 线性化，在等权样本和置信水平 $\theta\in(0,1)$ 下：

$$
\operatorname{CVaR}_{\theta}(H)=\min_{\eta,\boldsymbol z}
\left\{\eta+\frac{1}{(1-\theta)L}\sum_{\ell=1}^{L}z_\ell
\;\middle|\;
\begin{aligned}
z_\ell&\ge H_\ell(x)-\eta,\\
z_\ell&\ge0,\quad \ell=1,\ldots,L
\end{aligned}\right\}.\qquad (22b)
$$

正式加入风险容忍约束：

$$
\operatorname{CVaR}_{\theta}(H)\le\psi.
$$

其等价样本可行性约束组为：

$$
\left\{\begin{aligned}
\eta+\frac{1}{(1-\theta)L}\sum_{\ell=1}^{L}z_\ell&\le\psi,\\
z_\ell&\ge H_\ell(x)-\eta,\quad \ell=1,\ldots,L,\\
z_\ell&\ge0,\quad \ell=1,\ldots,L.
\end{aligned}\right.\qquad (22c)
$$

其中，$\eta$ 为截止未完成任务损失的分位阈值决策变量；式（22b）取得最小值时，可取为置信水平 $\theta$ 下的 VaR，即损失分布的 $\theta$ 分位点。$z_\ell$ 为样本 $\ell$ 的非负超额损失，$\psi\ge0$ 为允许的最大尾部平均未完成任务数，三者单位均为任务。该约束限制既定截止时刻的损失，不改变截止时间，不保证每个样本均有 $H_\ell\le\psi$，也不限制逾期时长。例如，$\theta=0.95$ 时限制最差 5% 尾部的平均未完成量，样本分位点边界按需要采用分数权重。

将截止任务损失映射为货币风险成本：

$$
C_{\mathrm{risk}}(x)=\kappa\,\operatorname{CVaR}_{\theta}(H(x)),\qquad \kappa\ [\mathrm{CNY/task}].\qquad (22d)
$$

其中，$H(x)$ 表示由固定损失样本 $\{H_\ell(x)\}_{\ell=1}^{L}$ 构成的损失分布。CVaR 已汇总各误差样本下的损失，因此风险成本只以调度决策 $x$ 为自变量，单位为元。正罚价 $\kappa$ 表示每个逾期任务的合同赔偿或业务损失。在成本最小化目标中以正系数计入该风险项后，CVaR 辅助表达式取到样本 CVaR 值。同一批任务的截止损失只计费一次。提高罚价会增加给定损失的成本，优化后的容量或价格变化方向和幅度仍须重算。

## 4.2 数据中心---备用机组联合定价模型

迁移成本仅计入迁出与迁入数据中心因迁移操作增加的用电费用。中间网络费用已包含在固定通信套餐中，并假设本次迁移不会产生额外套餐收费；不单独计入中间网络能耗费用或迁移动作收费。

$$
C_{\mathrm{mig}}(\tau,x)
=\sum_{(u,v)\in\mathcal E}\left[
\pi_{u,\tau}E_{uv,\tau}^{\mathrm{send}}(x)
+\pi_{v,\tau}E_{uv,\tau}^{\mathrm{recv}}(x)\right].
\qquad (22i)
$$

其中，$\pi_{u,\tau}$ 和 $\pi_{v,\tau}$ 为两中心在时段 $\tau$ 的电价（元/kWh），能耗采用式（2）的设施侧口径，成本单位为元。正常任务计算的能耗不重复计入该项，任务逾期损失由风险成本表示。

参照 [De Maio 等（2016）](#ref-demaio2016)对发送端、接收端迁移能耗的建模思路，本文采用单位传输数据量的简化关系：

$$
\left\{\begin{aligned}
\sum_{\tau\in\mathcal T}E_{uv,\tau}^{\mathrm{send}}(x)
&=\varepsilon_{uv}^{\mathrm{send}}\sum_{t\in\mathcal T}S_{uv,t}(x),\\
\sum_{\tau\in\mathcal T}E_{uv,\tau}^{\mathrm{recv}}(x)
&=\varepsilon_{uv}^{\mathrm{recv}}\sum_{t\in\mathcal T}S_{uv,t}(x).
\end{aligned}\right.\qquad (22j)
$$

其中，$\mathcal T=\{t_0,\ldots,t_D\}$ 为批次调度区间，$S_{uv,t}$ 为式（5）定义的实际传输数据量（GB），$\varepsilon_{uv}^{\mathrm{send}}$、$\varepsilon_{uv}^{\mathrm{recv}}$ 为设施侧额外能耗系数（kWh/GB），包含设施辅助用电。该线性关系为本文的简化假设，系数须按具体设备与迁移流程标定。能耗非负，仅按检查点保存、发送、接收及恢复实际发生的时段分配；能耗时段分配由迁移流程确定，不作为可以任意移至低电价时段的自由决策。无迁移时额外能耗为零，同一次迁移的总能耗不重复计入各时段。任务正常执行能耗不包含在这两个系数中。

考虑到虚拟备用服务的可靠性随容量增加而下降，各运营商采用阶梯定价策略。

联合体的机会成本仅计入首个出清档位一次，不在不同数据中心、路径或档位重复收取。DCO 第 $k$ 档的边际报价由迁移成本、一次性机会成本分摊和增量 CVaR 风险成本构成：

$$
\left\{\begin{aligned}
\lambda_{\mathrm{DCO}}^{k}(t)
&=\frac{\Delta C_{\mathrm{mig}}^{k}(t)+\Delta C_{\mathrm{opp}}^{k}+\Delta C_{\mathrm{risk}}^{k}(t)}
{\Delta R_{\mathrm{DCO}}^{k}(t)\Delta t},\\
\Delta C_{\mathrm{opp}}^{k}&=\mathbf 1_{\{k=k_0\}}V_{\mathrm{DR}}^{0},\\
\Delta C_{\mathrm{risk}}^{k}(t)
&=\kappa\left[\operatorname{CVaR}_{\theta}(H(x^{k}))
-\operatorname{CVaR}_{\theta}(H(x^{k-1}))\right].
\end{aligned}\right.\qquad (22e)
$$

$$
\Delta C_{\mathrm{mig}}^k(t)
=\sum_{\tau\in\mathcal T}\left[C_{\mathrm{mig}}(\tau,x^k)-C_{\mathrm{mig}}(\tau,x^{k-1})\right],\qquad
\Delta R_{\mathrm{DCO}}^k(t)
=R_{\mathrm{release}}^i(t;x^k)-R_{\mathrm{release}}^i(t;x^{k-1}).
$$

新增第 $k$ 档的迁移成本增量覆盖整个调度区间内该档引起的发送、接收能耗变化；其备用容量增量采用式（8）—（9）的净功率削减。只有 $\Delta R_{\mathrm{DCO}}^k(t)>0$ 的档位形成有效报价。

其中，$k_0$ 表示联合体范围内首个出清档位，故全部机会成本仅在该档计入，其他档位的 $\Delta C_{\mathrm{opp}}^{k}=0$。该报价分摊与式（22）中的机会成本表示同一项费用，计算总成本时不得再次叠加。$x^{k-1}$ 和 $x^k$ 是时段 $t$ 增加第 $k$ 档报量前后的完整调度区间计划，其他时段报量保持固定，并使用相同误差样本。重新评估一次区间风险，不把整批风险成本重复加到每一档。报价单位为元/MWh，因此分母为 $\Delta R\Delta t$；不预先假定风险成本增量一定为正。

一、DCO的阶梯定价：

需要注意同一个数据中心$u$可能出现在多条传输途径中，因此，阶梯构建需要考虑数据中心累计占用情况。

![图 1：DCO 阶梯报价流程图](Figures/figure-1.png)

如图 1 所示，$N$ 为可传输路径数。用名义可用队列量与处理裕度初步构建档位：

$$
\overline y_{u_k}^{\mathrm{out},k}(t)
=\sum_{d=0}^{D}q_{u_k,t}^{(d)}
-\sum_{n=1}^{k-1}y_{u_n\to v_n,t}^{n}\mathbf 1_{\{u_n=u_k\}}.
$$

$$
\overline y_{v_k}^{\mathrm{in},k}(t)
=\overline p_{v_k,t}-p_{v_k,t}^{\mathrm{base}}
-\sum_{n=1}^{k-1}y_{u_n\to v_n,t}^{n}\mathbf 1_{\{v_n=v_k\}}.
$$

其中，$\overline y_{u_k}^{\mathrm{out},k}(t)$ 为数据中心 $u_k$ 在第 $k$ 档的剩余迁出能力，$\overline y_{v_k}^{\mathrm{in},k}(t)$ 为数据中心 $v_k$ 在第 $k$ 档的剩余接收能力，单位均为任务/小时；$p_{v_k,t}^{\mathrm{base}}$ 为加入上述档位前的名义处理速率；路径速率上限 $\overline y_{u_k\to v_k}$ 由单任务数据量与物理带宽确定。初步裕度不能替代延迟到达约束：各档完整调度计划还须满足实际到达时段的目的端处理上限、队列守恒、响应窗口及名义截止要求。指示函数在对应条件成立时为 1，否则为 0。

二、GO---j的阶梯定价：

每台机组$g \in {G_j}$根据运行成本和容量约束，将自身备用容量划分为多个档位，形成机组级的阶梯报价曲线：

$$
{\mathrm{Curv}}{{\mathrm{e}}_g}\left( t \right) = \left\{ {\left( {\Delta R_g^n\left( t \right),\lambda _g^n\left( t \right)} \right)|n = 1,2, \ldots ,{N_g}} \right\}\qquad (23)
$$

其中，$\Delta R_g^n\left( t \right)$为机组$g$第$n$档增量备用容量，$\lambda _g^n\left( t \right) = {C_{{\mathrm{gen}}}}\left( t \right)$为第$n$档单位备用成本，$\lambda _g^1\left( t \right) \le \lambda _g^2\left( t \right) \le  \cdots  \le \lambda _g^{{N_g}}\left( t \right)$，阶梯价格满足递增性。

![图 2：GO—j 阶梯报价流程图](Figures/figure-2.png)

如图
2所示，其中，${K_{{\mathrm{GO - j}}}} = \sum_{g \in {G_j}} {N_g}$为总档位数，${\tau _k} = \left( {{g_k},{n_k},\Delta {R_k},{\lambda _k}} \right)$表示第$k$档对应的机组、机组内档位编号、增量容量和单位成本。

三、跨区域虚拟备用联合体的阶梯定价：

由于DCO和GO---j的量价曲线容量分档并非一一对应，需要通过曲线合并算法构建联合体统一量价曲线。

![图 3：联合体阶梯报价流程图](Figures/figure-3.png)

如图 3所示，其中，
${K_m} \le {K_{{\mathrm{DCO}}}} + {K_{{\mathrm{GO - j}}}} + 1$为去重后总断点数；${\lambda _{{\mathrm{DCO}}}}\left( {{b_k},t} \right) = \lambda _{{\mathrm{DCO}}}^i\left( t \right)$、${\lambda _{{\mathrm{GO - j}}}}\left( {{b_k},t} \right) = \lambda _{{\mathrm{GO - j}}}^j\left( t \right)$分别为DCO、
GO---j在容量${b_k}$处边际成本，分别满足$R_{{\mathrm{DCO}}}^{i - 1}\left( t \right) < {b_k} \le R_{{\mathrm{DCO}}}^i\left( t \right)$，、$R_{{\mathrm{GO - j}}}^{j - 1}\left( t \right) < {b_k} \le R_{{\mathrm{GO - j}}}^j\left( t \right)$，；$\lambda _{{\mathrm{profit}}}^k\left( t \right)$为第$k$档联合体利润空间；$R_m^k\left( t \right) = {b_k}$为第$k$档累计备用容量，${K_m}{\mathrm{'}}$为满足容量约束有效档位数。$\lambda _m^1\left( t \right) \le \lambda _m^2\left( t \right) \le  \cdots  \le \lambda _m^{{K_m}{\mathrm{'}}}\left( t \right)$，阶梯报价满足单调递增性。

联合体在第$k$档中标容量$r_m^k\left( t \right)$，该档收益为：

$$
R_{{\mathrm{revenue}}}^{m,k}\left( t \right) = {\lambda _{{\mathrm{clear}}}}\left( t \right) \cdot r_m^k\left( t \right)\Delta t\qquad (24)
$$

其中，${\lambda _{{\mathrm{clear}}}}\left( t \right)$为市场统一出清价格（元/MWh），中标容量（MW）乘以 $\Delta t$（小时）得到计费备用量（MWh）。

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

# 5 仿真分析

## 5.1 仿真模型设计

为验证跨区域虚拟备用服务的经济性，构建两区域虚拟备用仿真模型（Gao 等，2025；Zou 等，2024）。

假设$M$个跨区域虚拟备用联合体$\mathcal{M} = \left\{ {1,2, \ldots ,M} \right\}$和$N$个区域$i$传统备用机组$G_{{\mathrm{trad}}}^i = \left\{ {1,2, \ldots ,N} \right\}$参与市场竞价，仅考虑区域$j$向区域$i$提供虚拟备用服务。各主体提交阶梯报价曲线后，以最小化区域$i$的总成本为目标进行优化（Zhang，2021）。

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

其中，$D_i^{{\mathrm{res}}}\left( t \right)$为区域$i$在时刻$t$备用需求，$R_m^k\left( t \right)$为联合体$m$第$k$档的累计备用容量，$R_m^{{\mathrm{max}}}\left( t \right) = {\mathrm{min}}\left\{ {R_{{\mathrm{DCO,m}}}^{{K_{{\mathrm{DCO,m}}}}}\left( t \right),R_{{\mathrm{GO - j}}}^{{K_{{\mathrm{GO - j}}}}}\left( t \right)} \right\}$为联合体最大可用备用容量，$\Delta R_g^n\left( t \right)$为传统备用机组$g$第n档在时刻$t$最大可用备用容量。

出清价格为：

$$
{\lambda _{{\mathrm{clear}}}}\left( t \right) = \max \{ \mathop {{\mathrm{max}}}\limits_{m,k:r_m^k > 0} \lambda _m^k\left( t \right),\mathop {{\mathrm{max}}}\limits_{g,n{\mathrm{: }}r_g^n > 0} \lambda _g^n\left( t \right)\}\qquad (34)
$$

中标联合体$m$在第$k$档获得的收益为：

$$
R_{{\mathrm{revenue}}}^{m,k}\left( t \right) = {\lambda _{{\mathrm{clear}}}}\left( t \right) \cdot r_m^k\left( t \right)\qquad (35)
$$

## 5.2 仿真场景设置

以下场景、图表和数值结论均保留为原确定性模型的基线结果。它们尚未用于验证新增的队列、迁移完成时间、截止时间和 CVaR 约束。新增约束可能降低可行备用容量并提高报价，但具体变化幅度须在补充任务数据量、端点能耗系数、电价、距离、带宽、截止时间、不确定性样本、$\theta$、$\psi$ 和 $\kappa$ 后重新计算。

场景设置见表 1，主要参数范围见表 2，具体参数设置见附录 A。备用需求统一设为 100 MW，$\lambda_{\mathrm{profit}}^k(t)$ 统一取 0.5。

**表 1. 场景设置**

| 场景 | 设置 |
|---|---|
| 场景1（基准场景） | 传统供应商 S1、S2 参与 |
| 场景2 | CRVRC—1 和传统供应商 S1 参与 |
| 场景3 | CRVRC—1、CRVRC—2、CRVRC—3 和传统供应商 S1 参与；CRVRC—1 与场景2相同 |

**表 2. 主要参数范围**

| 参数 | 范围 |
|---|---:|
| 传统备用机组单档容量 $\Delta R_g^n$（MW） | 15–22 |
| 传统备用机组单档报价 $\lambda_g^n$（元/MWh） | 24–80 |
| 数据中心最大处理速率 $\overline p_u$（任务/小时） | 60,000–200,000 |
| 单位任务功耗系数 $\alpha_u$（MW/(任务/小时)） | 0.00040–0.00050 |
| 数据中心基线处理速率 $p_{u,t}^{\mathrm{base}}$（任务/小时） | 40,000–60,000 |
| 迁移任务速率上限 $\overline y_{u\to v}$（任务/小时） | 50,000–80,000 |
| 迁移成本 $C_{\mathrm{mig}}^{u,v}$（元/任务，仅用于算例基线） | 0.0015–0.0022 |
| 原模型机会成本参数 $C_{\mathrm{opp}}^{u,v}$（元/任务，仅用于复现基线） | 0.0047–0.0050 |
| 原模型风险成本系数（元/任务） | 0.00005 |

## 5.3 仿真分析

### 5.3.1 场景1：基准场景市场出清结果

![图 4：传统备用供应曲线](Figures/figure-4.png)

![图 5：场景1市场出清结果](Figures/figure-5.png)

![图 6：场景1成本与收益分析](Figures/figure-6.png)

如图4---图6，出清价格为68元/MWh，S1的G1---1、G1---2分别中标40MW和35MW（合计75%），S2的G2---1中标25MW（合计25%），供应商收益总和为6800元，
S1收益为5100元，S2收益为1700元，供应商总成本为5640元（这里及后续成本都是指成本报价），S1成本为4060元（合计72.8%），S2成本为1580元（合计27.2%）。该场景作为基准，用于对比引入虚拟备用服务后效果。

### 5.3.2 场景2：单个联合体虚拟备用服务市场出清结果

![图 7：场景2市场总供应曲线](Figures/figure-7.png)

![图 8：场景2市场出清结果](Figures/figure-8.png)

如图7
所示，备用需求100MW时，出清价格58.00元/MWh，CRVRC-1全部中标44.20MW，S1中标55.80MW，形成出CRVRC-1优先出清、S1补足剩余需求的情况。

如图8所示，
服务总成本为4661.60元，CRVRC-1与S1分别承担1745.2元与2916.4元，CRVRC-1的收益为2563.6元，S1的收益为3236.4元。

### 5.3.3 场景3：多联合体虚拟备用服务市场出清结果

![图 9：场景3市场总供应曲线](Figures/figure-9.png)

![图 10：场景3市场出清结果](Figures/figure-10.png)

如图9所示，当备用需求为100MW时，出清价为43.01元/MWh，其中CRVRC-1全额中标44.20MW，CRVRC-2中标35.80MW，CRVRC-3中标20.00MW，S1未中标。与场景二的出清价58元/MWh相比，多联合体竞争使出清价下降14.99元/MWh，降幅为25.8%。

如图10所示，CRVRC-1的成本、收益分别为1745.2元、1901.07元，CRVRC-2成本、收益分别为1503.51、1539.78元，CRVRC-3的成本、收益分别为845.51元、860.21元，系统总成本为4094.23元，较场景二降低12.2%。然而，三联合体边际利润依次递减，CRVRC-2与CRVRC-3接近零利润，表明联合体间竞争已显著压缩利润空间，而S1报价过高被完全挤出市场，传统备用在虚拟备用充分供给下面临淘汰风险。

# 6 结论与展望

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

## 数据中心模型符号

| 符号 | 定义 | 单位 |
|---|---|---|
| $t_0,t_D$ | 给定批次的到达、截止时段 | 时段索引 |
| $d$ | 任务自释放以来的累计经过时段数 | 无量纲 |
| $\xi,\xi_\ell$ | 到达速率预测误差及第 $\ell$ 个样本 | 任务/小时 |
| $\overline p_{u,t}$ | 给定的确定处理能力上限 | 任务/小时 |
| $r_{u,t,\ell}^{(d)}$ | 时段结束后的队列剩余量 | 任务/小时 |
| $H,H_\ell$ | 整批任务的截止未完成任务数 | 任务 |
| $\eta,z_\ell,\psi$ | VaR 阈值、尾部超额量、风险容忍上限 | 任务 |
| $P_{u,t}^{\mathrm{mig}}$ | 设施侧额外迁移功率 | MW |
| $E^{\mathrm{send}},E^{\mathrm{recv}}$ | 设施侧额外发送、接收能耗 | kWh |
| $\varepsilon^{\mathrm{send}},\varepsilon^{\mathrm{recv}}$ | 单位传输数据量的设施侧额外能耗 | kWh/GB |
| $\pi_{u,t}$ | 数据中心电价 | 元/kWh |
| $\kappa$ | 单个逾期任务罚价 | 元/任务 |

## 缩略语

| 缩略语 | 含义 |
|---|---|
| CRVRC | 跨区域虚拟备用联合体 |
| CVaR | 条件风险价值 |
| DCO | 数据中心运营商 |
| GO | 发电运营商 |
| IDC | 互联网数据中心 |

# 附录 A：仿真参数
**表 A1：场景1中供应商S1的参数。**
| 机组 | 档位 | $\boldsymbol{\Delta R_g^n}$ (MW) | $\boldsymbol{\lambda_g^n}$ (元/MWh) |
|---|---|---|---|
| G1--1 | 1 | 15 | 48 |
| G1--1 | 2 | 15 | 52 |
| G1--1 | 3 | 10 | 58 |
| G1--2 | 1 | 20 | 54 |
| G1--2 | 2 | 15 | 60 |

**表 A2：场景1中供应商S2的参数。**
| 机组 | 档位 | $\boldsymbol{\Delta R_g^n}$ (MW) | $\boldsymbol{\lambda_g^n}$ (元/MWh) |
|---|---|---|---|
| G2--1 | 1 | 20 | 62 |
| G2--1 | 2 | 20 | 68 |
| G2--1 | 3 | 15 | 75 |
| G2--2 | 1 | 15 | 72 |
| G2--2 | 2 | 20 | 80 |

**表 A3：场景2中数据中心运营商DCO—1的参数。**
| 数据中心 | 区域 | $\boldsymbol{\bar{p}_u}$（任务/小时） | $\boldsymbol{\alpha_u}$（MW/(任务/小时)） | $\boldsymbol{p_{u,t}^{\mathrm{base}}}$（任务/小时） |
|---|---|---|---|---|
| $u_1$ | $i$ | 200000 | 0.00050 | 50000 |
| $u_2$ | $i$ | 150000 | 0.00048 | 40000 |
| $v_1$ | $j$ | 180000 | 0.00040 | 60000 |
| $v_2$ | $j$ | 200000 | 0.00045 | 50000 |

**表 A4：场景2中DCO—1的传输路径参数。**
| 路径 | $\boldsymbol{\bar{y}_{u\to v}}$ (任务/小时) | $\boldsymbol{C_{\mathrm{mig}}^{u,v}}$ (元/任务) | $\boldsymbol{C_{\mathrm{opp,legacy}}^{u,v}}$ (元/任务) | $\boldsymbol{C_{\mathrm{risk},legacy}^{u,v}}$ (元/任务) |
|---|---|---|---|---|
| $(u_1,v_1)$ | 80000 | 0.0015 | 0.0050 | 0.00005 |
| $(u_1,v_2)$ | 60000 | 0.0018 | 0.0050 | 0.00005 |
| $(u_2,v_1)$ | 70000 | 0.0016 | 0.0048 | 0.00005 |
| $(u_2,v_2)$ | 50000 | 0.0020 | 0.0048 | 0.00005 |

**表 A5：场景2中备用机组运营商GO—j—1的参数。**
| 机组 | 档位 | $\boldsymbol{\Delta R_g^n}$ (MW) | $\boldsymbol{\lambda_g^n}$ (元/MWh) |
|---|---|---|---|
| $g_1$ | 1 | 15 | 24 |
| $g_1$ | 2 | 15 | 28 |
| $g_1$ | 3 | 10 | 32 |
| $g_2$ | 1 | 20 | 26 |
| $g_2$ | 2 | 15 | 30 |

**表 A6：场景2中供应商S1的参数。**
| 机组 | 档位 | $\boldsymbol{\Delta R_g^n}$ (MW) | $\boldsymbol{\lambda_g^n}$ (元/MWh) |
|---|---|---|---|
| G1--1 | 1 | 15 | 48 |
| G1--1 | 2 | 15 | 52 |
| G1--1 | 3 | 10 | 58 |
| G1--2 | 1 | 20 | 54 |
| G1--2 | 2 | 15 | 60 |

**表 A7：场景3中数据中心运营商DCO—2的参数。**
| 数据中心 | 区域 | $\boldsymbol{\bar{p}_u}$ (任务/小时) | $\boldsymbol{\alpha_u}$ (MW/(任务/小时)) | $\boldsymbol{p_{u,t}^{\mathrm{base}}}$ (任务/小时) |
|---|---|---|---|---|
| $u_3$ | $i$ | 180000 | 0.00047 | 45000 |
| $u_4$ | $i$ | 160000 | 0.00050 | 50000 |
| $v_3$ | $j$ | 200000 | 0.00042 | 55000 |
| $v_4$ | $j$ | 190000 | 0.00048 | 60000 |

**表 A8：场景3中DCO—2的传输路径参数。**
| 路径 | $\boldsymbol{\bar{y}_{u\to v}}$ (任务/小时) | $\boldsymbol{C_{\mathrm{mig}}^{u,v}}$ (元/任务) | $\boldsymbol{C_{\mathrm{opp,legacy}}^{u,v}}$ (元/任务) | $\boldsymbol{C_{\mathrm{risk},legacy}^{u,v}}$ (元/任务) |
|---|---|---|---|---|
| $(u_3,v_3)$ | 75000 | 0.0016 | 0.0047 | 0.00005 |
| $(u_3,v_4)$ | 65000 | 0.0019 | 0.0047 | 0.00005 |
| $(u_4,v_3)$ | 70000 | 0.0017 | 0.0050 | 0.00005 |
| $(u_4,v_4)$ | 60000 | 0.0021 | 0.0050 | 0.00005 |

**表 A9：场景3中GO—j—2的参数。**
| 机组 | 档位 | $\boldsymbol{\Delta R_g^n}$ (MW) | $\boldsymbol{\lambda_g^n}$ (元/MWh) |
|---|---|---|---|
| $g_3$ | 1 | 18 | 27 |
| $g_3$ | 2 | 18 | 31 |
| $g_3$ | 3 | 14 | 36 |
| $g_4$ | 1 | 22 | 29 |
| $g_4$ | 2 | 18 | 34 |

**表 A10：场景3中数据中心运营商DCO—3的参数。**
| 数据中心 | 区域 | $\boldsymbol{\bar{p}_u}$ (任务/小时) | $\boldsymbol{\alpha_u}$ (MW/(任务/小时)) | $\boldsymbol{p_{u,t}^{\mathrm{base}}}$ (任务/小时) |
|---|---|---|---|---|
| $u_5$ | $i$ | 190000 | 0.00046 | 48000 |
| $u_6$ | $i$ | 170000 | 0.00049 | 42000 |
| $v_5$ | $j$ | 185000 | 0.00046 | 58000 |
| $v_6$ | $j$ | 195000 | 0.00044 | 52000 |

**表 A11：场景3中DCO—3的传输路径参数。**
| 路径 | $\boldsymbol{\bar{y}_{u\to v}}$ (任务/小时) | $\boldsymbol{C_{\mathrm{mig}}^{u,v}}$ (元/任务) | $\boldsymbol{C_{\mathrm{opp,legacy}}^{u,v}}$ (元/任务) | $\boldsymbol{C_{\mathrm{risk},legacy}^{u,v}}$ (元/任务) |
|---|---|---|---|---|
| $(u_5,v_5)$ | 78000 | 0.0017 | 0.0046 | 0.00005 |
| $(u_5,v_6)$ | 68000 | 0.0020 | 0.0046 | 0.00005 |
| $(u_6,v_5)$ | 72000 | 0.0018 | 0.0049 | 0.00005 |
| $(u_6,v_6)$ | 62000 | 0.0022 | 0.0049 | 0.00005 |

**表 A12：场景3中GO—j—3的参数。**
| 机组 | 档位 | $\boldsymbol{\Delta R_g^n}$ (MW) | $\boldsymbol{\lambda_g^n}$ (元/MWh) |
|---|---|---|---|
| $g_5$ | 1 | 20 | 28 |
| $g_5$ | 2 | 18 | 33 |
| $g_6$ | 1 | 16 | 30 |
| $g_6$ | 2 | 16 | 35 |
| $g_6$ | 3 | 12 | 40 |
| $g_7$ | 1 | 22 | 32 |
| $g_7$ | 2 | 20 | 38 |

**表 A13：场景3中传统备用供应商S1的参数。**
| 机组 | 档位 | $\boldsymbol{\Delta R_g^n}$ (MW) | $\boldsymbol{\lambda_g^n}$ (元/MWh) |
|---|---|---|---|
| G1--1 | 1 | 15 | 48 |
| G1--1 | 2 | 15 | 52 |
| G1--1 | 3 | 10 | 58 |
| G1--2 | 1 | 20 | 54 |
| G1--2 | 2 | 15 | 60 |
| G1--3 | 1 | 18 | 62 |
| G1--3 | 2 | 17 | 68 |
| G1--3 | 3 | 15 | 75 |


# 参考文献

- Cai, Zhi, Sai Dai, Hui Cui, et al. 2023. "Provincial Reserve Capacity Retention Scheme for Regional Power Grid (I): Mechanism Design." *Proceedings of the CSEE* 43 (1): 61--69.

- Cai, Zhi, Qiang Ding, Hui Cui, et al. 2023. "Provincial Reserve Capacity Retention Scheme for Regional Power Grid (II): Optimization Model." *Proceedings of the CSEE* 43 (3): 1037--47.

- Dong, Zhenbin, Yirong Li, and Haisi Li. 2017. "Reserve Capacity Allocation Considering Uncertainties of Wind Power Output and Demand Response." *Power Demand Side Management* 19 (1): 29--34, 44.

- Gao, Delin, Song Yang, Xin Tian, et al. 2025. "Collaborative Optimal Scheduling of Port Logistics-Energy Flow Considering Reserve Services in Electricity Market." *Port Operation*.

- Holttinen, Hannele et al. 2012. "Methodologies to Determine Operating Reserves Due to Increased Wind Power." *IEEE Transactions on Sustainable Energy* 3 (4): 713--23.

- Li, Qunshan, Yang Wang, Mutao Huang, et al. 2025. "Research on Multi-Energy Joint Optimal Peak-Shaving Dispatching of Large Power Grid Considering Reserve Optimization." *Water Resources and Power* 43 (10): 222--26.

- Han, Jianpei, Ershun Du, Bojun Du, Yaowang Li, Jingrong Guo, Ning Zhang, and Chongqing Kang. 2026. "Evaluating the Dispatchable Capacity of Cross-Regional Data Center Clusters Toward Power System Operation." *IEEE Transactions on Smart Grid*. https://doi.org/10.1109/TSG.2025.3623107.

- Lindberg, Julia, Bernard C. Lesieutre, and Line A. Roald. 2022. "Using Geographic Load Shifting to Reduce Carbon Emissions." *Electric Power Systems Research* 212: 108586.

- Wan, Tong et al. 2023. "Internet Data Centers Participating in Electricity Network Transition Considering Carbon-Oriented Demand Response." *Applied Energy* 329: 120305.

- Wu, Zhaoyuan et al. 2023. "Incentivizing the Spatiotemporal Flexibility of Data Centers Toward Power System Coordination." *IEEE Transactions on Network Science and Engineering* 10 (3): 1766--78.

- Yang, Ping, Shiyang Yu, and Feng Ren. 2024. "Collaborative Innovation Framework of Computing Power and Electric Power." *Control Theory & Applications* 41 (7): 1181--86.

- Yang, Ting et al. 2021. "Carbon Management of Multi-Datacenter Based on Spatio-Temporal Task Migration." *IEEE Transactions on Cloud Computing* 11 (1): 1078--90.

- Zhang, Peng. 2021. "Optimization Operation Method of Virtual Data Center Clusters Considering Demand Response." PhD thesis, North China Electric Power University.

- Zhu, Lei, Shutan Wu, Haoyu Liu, Qi Wang, and Yi Tang. 2023. "Spatio-Temporal Load Migration Potential of Data Centers: Evaluation and Application." *Frontiers in Energy Research* 11: 1289275. https://doi.org/10.3389/fenrg.2023.1289275.

- Zhang, Wenhan, Hailang Zhou, Peipei You, et al. 2024. "Research on Optimal Load Allocation Model of Data Center Workflow Considering Bandwidth and Electricity Cost." *Power Demand Side Management* 26 (3): 48--54.

- Zou, Peng, Xiaorui Cui, Xiran He, et al. 2024. "Design and Practice of Ancillary Service Market Mechanism for Power Reserve in Shanxi Province." *Power System Technology* 48 (6): 2490--501.

<a id="ref-demaio2016"></a>

- De Maio, Vincenzo, Radu Prodan, Shajulin Benedict, and Gabor Kecskemeti. 2016. "Modelling Energy Consumption of Network Transfers and Virtual Machine Migration." *Future Generation Computer Systems* 56: 388–406. https://doi.org/10.1016/j.future.2015.07.007.
