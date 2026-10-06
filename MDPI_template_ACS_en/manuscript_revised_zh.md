# 基于数据中心空间可转移负荷的虚拟备用服务设计（修订稿中文版）

**作者：**左婧、卢嘉铭、冯浩洋、王清玲、王一波、杜文娇、曾镇扬、杨平

**作者单位：**（1）广东电网有限责任公司管理科学研究院，广东广州 510220；（2）华南理工大学，广东广州 510641。

**通讯作者：**卢嘉铭（202511083602@mail.scut.edu.cn）；杨平（eppyang@scut.edu.cn）。

**摘要：**本文研究由可中断智算任务空间迁移提供虚拟负荷备用的问题。模型以任务数据量为基础，统一任务速率、带宽和调度周期的量纲，并纳入队列、传播时延、传输时长、迁移完成时间和共同截止时间。进一步以截止时未完成任务数为损失，建立样本条件风险价值（CVaR）模型，并映射为显式货币风险成本。跨区域虚拟备用联合体（CRVRC）由数据中心运营商和发电运营商分别申报量价信息，市场联合选择迁移与目的端机组配套正备用，按边际出清价结算并依据双方中选成本分摊收入。文中保留的三个算例仍是原确定性报价算法的基线结果，尚未验证修订后的准入、出清与结算机制及新增的时延和风险模型。

**关键词：**虚拟备用服务；智算中心；任务空间迁移；截止时间；带宽；条件风险价值；联合定价

**中图分类号：**TM73；F123.9　**文献标志码：**A

# 1 引言

随着可再生能源大规模并网，电力系统备用容量需求显著增加，跨区域备用资源优化配置成为保障系统安全经济运行的重要问题。现有研究主要围绕备用需求评估、区域备用共享及多能协同调度展开。相关研究（Dong 等，2017；Holttinen 等，2012；Li 等，2025；Cai 等，2023a；Cai 等，2023b）分别从动态备用配置和区域联合优化等角度提升了备用资源配置效率，但研究对象主要集中于供给侧灵活资源，尚未充分挖掘需求侧可调节负荷的跨区域备用潜力。

相比传统可调节负荷，数据中心负荷具有高功率密度、时空可转移性强等特点，可通过算力任务迁移改变区域间电力需求分布，形成跨区域虚拟备用资源，为缓解输电阻塞、提高备用资源利用效率提供了新的途径。因此，数据中心被认为是新型电力系统的重要需求侧灵活资源，其参与备用优化与市场出清亟需建立能够反映时空迁移特性的负荷模型及协同调度机制。

本文考虑的参与者是以智算任务为主营业务的计算中心，主要执行模型训练、可中断批量推理、基因检测、动画渲染等可暂停、可检查点保存并可恢复的任务。任务输入或检查点数据可用 GB、TB 等数据量描述。虚拟备用的主要物理基础是任务的空间迁移灵活性，受任务可迁移性、源端与目的端处理能力以及中心间链路带宽共同制约。截止时间、排队、传播时延和迁移完成时间用于保证备用能力估计完整，不改变备用产品以空间迁移为核心的定义。

针对数据中心负荷建模问题，相关研究（Zhang 等，2024；Yang 等，2021；Lindberg 等，2022）分别从负载分配优化、跨区域迁移、碳导向调节等方面开展研究，验证了数据中心参与电网优化运行的可行性。Han 等（2026）将任务数据量、分配带宽、传输时间和离散调度时段联系起来；Zhu 等（2023）以 Gbps 表示光链路带宽，并指出带宽和目的端处理能力可能成为空间迁移能力的限制因素。

在调度优化与市场机制方面，相关研究（Wu 等，2023；Yang 等，2024；Wan 等，2023）进一步研究了数据中心参与电网运行的激励分配、算电协同及碳导向需求响应等机制。然而，现有研究主要聚焦需求响应、能耗优化及碳减排，对数据中心空间可转移负荷参与跨区域备用服务的联合建模、联合报量报价及市场出清机制研究仍显不足，尤其缺乏数据中心与备用机组联合形成虚拟备用资源的申报与交易框架。

本文针对上述问题，提出基于智算任务空间迁移的虚拟负荷备用服务设计。主要贡献包括：1）建立统一任务数据量、处理能力、带宽、传播与传输时间、队列、迁移完成时间和共同截止时间的迁移模型；2）建立样本 CVaR 模型，将截止违约映射为货币风险成本；3）设计多个智算中心与火电机组联合参与的虚拟负荷备用产品、准入条件、报量报价、边际出清结算及内部收益分摊机制。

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
&=\sum_{u\in U_i}\left[\alpha_{u,t}p_{u,t}+P_{\mathrm{mig},u,t}\right]+\beta_{i,t},\\
P_{\mathrm{mig},u,t}
&=\frac{\displaystyle\sum_{v:(u,v)\in\mathcal E}E_{\mathrm{send},uv,t}
+\displaystyle\sum_{v:(v,u)\in\mathcal E}E_{\mathrm{recv},vu,t}}{1000\Delta t}.
\end{aligned}\right.\qquad (2)
$$

式（2）采用数据中心设施侧口径：$\alpha_{u,t}p_{u,t}$ 与 $\beta_{i,t}$ 分别表示正常任务执行及基础运行功率，包含日常通信开销；$P_{\mathrm{mig},u,t}$ 仅表示跨中心迁移新增的检查点保存、打包、发送、接收和恢复功率。$E_{\mathrm{send}}$、$E_{\mathrm{recv}}$ 为各时段实际发生的设施侧额外能耗（kWh），不包含正常计算及已计入基础模型的日常通信能耗。$\Delta t$ 为小时，除以 $1000\Delta t$ 后功率单位为 MW。设施辅助用电已包含在能耗系数中，因此不再显式乘 PUE。

$$
p_{u,t}=\sum_{d=0}^{D}p_{u,t}^{(d)},\qquad y_{u\to v,t}=\sum_{d=0}^{D}y_{u\to v,t}^{(d)}\qquad (3)
$$

数据中心持续接收不同批次的任务，各批次到达时间不同；同一批次内的任务同时到达，并具有共同截止时间。参照 Zhang（2021）的离散队列结构，以下以一个给定批次为对象描述队列递推及截止风险，其到达时段和截止时段分别记为 $t_0$ 和 $t_D$，以 $t_D$ 时段结束为该批次的完成截止时刻。式（4）中 $t>t_0$ 时到达速率为零仅针对该批次，不表示数据中心停止接收其他批次；不同批次各有对应的到达时段和截止时段。$d$ 表示任务自释放以来的累计经过时段数，迁移不重置该批次的释放时段或截止时间；对给定批次，时段 $t$ 对应 $d=t-t_0$ 的队列层。下述队列量和截止损失均按该批次统计，多个批次并行运行时，处理能力上限须由各批次共同满足。

$$
d=t-t_0,\qquad D=t_D-t_0,\qquad a_{u,t}(\xi)=0\quad(t>t_0).\qquad (4)
$$

仅任务外部到达速率存在不确定性。$\widehat a_{u,t}$ 为预测到达速率，$\xi_{u,t}$ 为随机预测误差，单位均为任务/小时。外部到达仅指用户新提交的任务，中心间迁入任务不重复计入。$e$ 是误差样本 $\xi_e$ 的编号，不是另一项不确定性；样本须满足到达速率非负。

$$
a_{u,t}(\xi)=\widehat a_{u,t}+\xi_{u,t}\ge0,\qquad a_{u,t,e}=a_{u,t}(\xi_e),\quad e=1,\ldots,L.\qquad (5)
$$

其中，$P_{IDC,i,t}$ 为节点 $i$ 的数据中心在时段 $t$ 的功耗，单位为 MW；$IDC$ 为含数据中心的节点集合，$U_i$ 为节点（区域）$i$ 的数据中心集合，$U$ 为全部参与建模的数据中心集合。$\alpha_{u,t}$ 和 $\beta_{i,t}$ 为功耗模型系数，后者表示节点 $i$ 的固定功率。$\overline p_{u,t}$ 为数据中心 $u$ 在时段 $t$ 的确定性处理速率上限。$y_{v\to u,t}$、$y_{u\to v,t}$ 分别为迁入、迁出任务速率，单位为任务/小时；$\overline B_{uv}$ 为链路带宽上限，$B_{\mathrm{IDC}}^{ij}$ 为区域 $i$ 和 $j$ 之间存在通信连接的数据中心对集合。$q_{u,t}^{(d)}$ 在模型中表示包含等待任务和已到达迁移任务的第 $d$ 层可用队列量；用户新提交任务的外部到达速率单独记为 $a_{u,t}$，以区分到达与队列状态。

队列层按任务自释放以来的累计经过时段数划分，第 $k$ 层任务迁出表示其迁出时已累计经过 $k$ 个时段。对给定批次，$k=h-t_0$。

$\mathcal M_{u,t,d,e}$ 定义为样本 $e$ 下，恰好在时段 $t$ 到达中心 $u$ 并进入第 $d$ 层的所有迁移记录 $(v,h,k)$ 的集合。其中，$v$ 为源中心，$h$ 为迁出时段，$k$ 为迁出时的队列层编号；$\mathcal E$ 为可用迁移链路集合，$n_{vu,h,e}$ 为迁移到达所需的时段偏移，见式 (11)。集合中的两项等式分别限定到达时段和到达时的累计经过时段数。该集合是用于筛选迁入项的索引集合，不是新增决策变量；没有符合条件的迁移时，对应求和为零。

$$
\mathcal M_{u,t,d,e}=\left\{\begin{aligned}
(v,h,k):\ &(v,u)\in\mathcal E,\quad t_0\le h\le t,\quad 0\le k\le D,\\
&h+n_{vu,h,e}=t,\quad k+n_{vu,h,e}=d
\end{aligned}\right\}.\qquad (6)
$$

式 (7) 第一条表示：当前层可用任务 = 本时段新释放的任务 + 上一时段未完成且留在本中心的任务 + 本时段恰好迁移到达的任务。指示函数用于把前两种来源放入正确的层：新释放任务仅进入 $d=0$ 层，所以乘以 $\mathbf 1_{\{d=0\}}$；上一时段第 $d-1$ 层的剩余任务经过一个时段后进入第 $d$ 层，所以仅在 $d\ge1$ 时加入。迁入任务按式 (6) 归入到达时的层，迁移期间经过的时段也计入 $d$。指示函数仅用于统一书写各层递推，不表示额外的概率或调度决策。

队列递推及任务守恒关系为：

$$
\left\{\begin{aligned}
q_{u,t,e}^{(d)}
&=\mathbf 1_{\{d=0\}}a_{u,t,e}
+\mathbf 1_{\{d\ge1\}}r_{u,t-1,e}^{(d-1)}
+\sum_{(v,h,k)\in\mathcal M_{u,t,d,e}}y_{v\to u,h,e}^{(k)},\\
r_{u,t,e}^{(d)}
&=q_{u,t,e}^{(d)}-p_{u,t,e}^{(d)}
-\sum_{v:(u,v)\in\mathcal E}y_{u\to v,t,e}^{(d)}\ge0,\\
p_{u,t,e}^{(d)}&\ge0,\qquad y_{u\to v,t,e}^{(d)}\ge0,
\qquad d=0,\ldots,D.
\end{aligned}\right.\qquad (7)
$$

其中，$q_{u,t,e}^{(d)}$ 为可用队列量，$p_{u,t,e}^{(d)}$ 为实际完成任务速率，$y_{u\to v,t,e}^{(d)}$ 为迁出速率，$r_{u,t,e}^{(d)}$ 为时段结束后的队列剩余量。以上均采用任务/小时表达，乘以 $\Delta t$ 后得到任务数。因此，$r_{u,t_D,e}^{(d)}\Delta t$ 为截止时第 $d$ 层的未完成任务数。$t_0$ 前的剩余量和迁移量均为零，第零层不存在上一层，故其前一层剩余项取零（定义 $r_{u,t,e}^{(-1)}=0$），但第零层本时段处理后的剩余量 $r_{u,t,e}^{(0)}$ 可以大于零，并在下一时段转入第一层。指示函数 $\mathbf 1_{\{A\}}$ 在条件 $A$ 成立时为 1，否则为 0；总迁移速率为 $y_{u\to v,t,e}=\sum_{d=0}^{D}y_{u\to v,t,e}^{(d)}$。任务到达前不得处理，不得重复处理。已迁移一次的任务不得再次计入迁出量，符合单次迁移假设。截止后才到达的任务保留为在途未完成任务，不能从任务守恒中删除。

名义样本记为 $e=0$、$\xi_0=0$。名义计划是在预测到达量下制定的调度计划，必须满足任务提交者或服务协议规定的截止要求：

$$
H_0(x)=H(x,\xi_0)=H(x,0)=0,\qquad \xi_0=0.\qquad (8)
$$

$H$ 为截止时未完成任务数，同时包含中心内剩余任务和在途未完成任务。因此，名义截止要求针对全部任务，而不是只清零某一队列层。不确定样本保留截止剩余量，不再强制剩余量或 $H_e$ 为零。

每个中心、每个时段的处理能力上限为给定的确定参数：

$$
0\le p_{u,t,e}=\sum_{d=0}^{D}p_{u,t,e}^{(d)}\le\overline p_{u,t},\quad u\in U,\ t\in T,\ e=0,\ldots,L.\qquad (9)
$$

不引入处理能力、故障或带宽的不确定性。备用报量提交前确定迁移路径、迁移总量和带宽，各任务到达样本采用同一迁移计划；样本实现后只调整连续任务处理量。式（1）的确定链路上限适用于该共同计划。按队列层分配的迁出量可随已观察到的队列状态变化，但其总量必须等于预先承诺的迁移量；若某样本下可用任务量不足，该迁移计划不可行。下文未标样本编号的迁移量和带宽表示共同计划；其他未标样本编号的处理量与功率表示名义计划。

一次迁移批次的数据量、传输时间和传播时延为：

$$
S_{uv,t,e}=s\,y_{u\to v,t,e}\Delta t,\qquad
\tau_{\mathrm{tx},uv,t,e}=\frac{S_{uv,t,e}}{B_{uv,t,e}},\qquad
\tau_{\mathrm{prop},uv}=\frac{d_{uv}}{3600\,c_f}.\qquad (10)
$$

其中，$s$ 的单位为 GB/任务，$B$ 为 GB/小时，$\Delta t$ 为小时，$d_{uv}$ 为路由距离（km），$c_f$ 为光纤中的有效传播速度，取 $c_f\approx2\times10^5$ km/s（约 $0.67c$，$c$ 为真空光速）。$d_{uv}/c_f$ 得到秒，除以 3600 后转换为小时；因此式 (10) 中的传播时延与传输时间、调度周期均以小时计。纯传输占用时段数和含传播时延的到达偏移为：

$$
\left\{\begin{aligned}
n_{\mathrm{tx},uv,t,e}
&=\left\lceil\frac{\tau_{\mathrm{tx},uv,t,e}}{\Delta t}\right\rceil,\\
n_{uv,t,e}
&=\left\lceil\frac{\tau_{\mathrm{tx},uv,t,e}+\tau_{\mathrm{prop},uv}}{\Delta t}\right\rceil.
\end{aligned}\right.\qquad (11)
$$

$\lceil z\rceil$ 表示不小于 $z$ 的最小整数，例如 1.2 个周期向上取整为 2 个周期。数据于 $t+n_{uv,t,e}$ 时段到达，到达前不得处理。正迁移量须分配正带宽；无迁移时传输时间和时段偏移取零，不计算 $0/0$。名义备用迁移须满足式（25）的响应窗口与截止条件，并同时满足队列和处理约束；截止前到达本身不保证截止前完成。

链路带宽换算为：

$$
B[\mathrm{GB/h}]=450\,B[\mathrm{Gbps}].\qquad (12)
$$

固定迁移计划在各误差样本下采用相同的传输数据量、带宽及到达偏移：

$$
y_{u\to v,t,e}=y_{u\to v,t},\qquad
B_{uv,t,e}=B_{uv,t},\qquad
S_{uv,t,e}=S_{uv,t},\qquad
n_{uv,t,e}=n_{uv,t},\quad e=0,\ldots,L.\qquad (13)
$$

式（13）不允许样本实现后改变迁移路径或离散到达时段；式（7）仍须逐样本核查迁出时的可用队列量。共同的名义计划以 $e=0$ 表示，其截止未完成量满足式（8）。

$\alpha_{u,t}$ 为单位任务功耗系数，单位为 MW/(任务/小时)，等价于 MWh/任务；$\beta_{i,t}$ 为固定功率（MW）。不同中心的系数不同，相同迁移速率在源端减少计算功率 $\alpha_{u,t}y_{u\to v,t}$ MW，在目的端增加 $\alpha_{v,t+n_{uv,t}}y_{u\to v,t}$ MW，两者通常不相等，净备用还须计入式（2）的迁移功率。目的端备用约束采用目的中心自身系数。迁移改变处理位置及可处理时刻，需要兑现的备用报量限制可执行负荷，两者影响实际完成量；单纯的报价价格不直接改变处理量。本文用离散队列描述该批可暂停任务，CVaR 计算方法参考 Han 等（2026），不对同一批任务另加其式（9）的短时间尺度排队时延近似。后续可再生能源盒式不确定集须在建立电网联合模型时明确衔接，本节不加入电网不确定性模型。

基于上述约束，定义跨区域数据中心迁移能力。考虑区域$i$和区域$j$，其中区域$i$数据中心集合为${U_i}$，区域$j$数据中心集合为${V_j}$。两个数据中心之间及区域间总迁移能力为：

$$
M_{u \to v}^{i \to j}\left( t \right) = {y_{u \to v,t}} \cdot {\alpha _u},u \in {U_i},v \in {V_j}\qquad (14)
$$

$$
M_{{\mathrm{total}}}^{i \to j}\left( t \right) = \sum_{\left( {u,v} \right) \in B_{{\mathrm{IDC}}}^{ij}} {y_{u \to v,t}} \cdot {\alpha _u}\qquad (15)
$$

其中，$M_{u \to v}^{i \to j}\left( t \right)$为时刻$t$从区域$i$的数据中心$u$迁移至区域$j$的数据中心$v$的可迁移负荷容量，${\alpha _u}$为数据中心$u$的功率转换系数,
$M_{{\mathrm{total}}}^{i \to j}\left( t \right)$为时刻$t$从区域$i$迁移至区域$j$的总迁移负荷容量。

## 2.2 跨区域机组---数据中心联合备用容量建模

本文提出的虚拟备用服务通过将区域 $i$ 中可中断智算任务迁移至区域 $j$，降低区域 $i$ 的用电负荷，并由区域 $j$ 的发电备用机组支持迁入后的新增负荷。令 $T_{\mathrm{res},t}$ 为备用响应窗口，只有数据可在该窗口内到达且能在共同截止时间前完成的迁移路径，才计入可兑现备用：

$$
\mathcal E_{\mathrm{res},t}=\{(u,v)\in\mathcal E:\tau_{\mathrm{tx},uv,t}+\tau_{\mathrm{prop},uv}\le T_{\mathrm{res},t},\ t+n_{uv,t}\le t_D\}.\qquad (16)
$$

因此，源端释放负荷只在迁移完成后纳入备用容量。源端系数与目的端系数不同会导致释放功率与新增功率不同；发电备用必须覆盖目的端新增功率，而不能直接按源端削减量代替。

为按目的端实际到达周期归集迁移任务，定义到达集合
$\mathcal A_{v,t'}=\{(u,t):(u,v)\in\mathcal E_{\mathrm{res},t},\ t+n_{uv,t}=t'\}$。

备用容量以相对于无迁移运行计划的净功率变化计量。源端计算负荷削减扣除响应时段仍存在的额外迁移功率；目的端配套正备用需求包含计算负荷增量及该时段实际发生的额外迁移功率。接收和恢复功率按实际发生时段计入，即使该时段没有新的计算任务到达。

$$
R_{\mathrm{release}}^{i,u}(t)=\alpha_{u,t}\sum_{v:(u,v)\in\mathcal E_{\mathrm{res},t}}y_{u\to v,t}-P_{\mathrm{mig},u,t}\ge0\qquad (17)
$$

$$
R_{\mathrm{release}}^i(t)=\sum_{u\in U_i}R_{\mathrm{release}}^{i,u}(t)\qquad (18)
$$

$$
R_{\mathrm{consume}}^{j,v}(t\prime)=\alpha_{v,t\prime}\sum_{(u,t)\in\mathcal A_{v,t\prime}}y_{u\to v,t}+P_{\mathrm{mig},v,t\prime}\qquad (19)
$$

$$
R_{\mathrm{consume}}^j(t\prime)=\sum_{v\in V_j}R_{\mathrm{consume}}^{j,v}(t\prime)\qquad (20)
$$

式（19）—（20）按迁入任务在到达时段开始处理给出名义新增负荷；若任务因队列而延后处理，联合电网模型应按实际处理时段的数据中心功率差校验目的端机组配套正备用容量。

$$
R_{\mathrm{consume}}^j(t\prime)\le\sum_{g\in G_j}R_{\mathrm{gen},g,t\prime}\qquad (21)
$$

$$
s y_{u\to v,t}\Delta t\le B_{uv,t}\Delta t,\quad (u,v)\in\mathcal E_{\mathrm{res},t}\qquad (22)
$$

目的端配套正备用容量 $R_{\mathrm{gen},g,t}$ 从区域 $j$ 的现有机组购买，不表示专门设置的机组。同一机组直接出售的备用与联合体购买的配套正备用容量共同占用物理裕度，其费用分别在直接备用报价和联合体报价中计入一次。源端负荷削减须满足 $\mathcal E_{\mathrm{res},t}$ 中的迁移完成条件方可兑现为备用；备用响应窗口和截止时间共同筛除无法及时兑现的迁移。

综合考虑上述约束，构建跨区域虚拟备用服务的最大备用容量优化模型：

$$
\max_x R_{\mathrm{virtual}}^{i\leftarrow j}(t)=R_{\mathrm{release}}^i(t)\qquad (23)
$$

约束条件：

$$
s y_{u\to v,t}\Delta t\le B_{uv,t}\Delta t,\quad 0\le B_{uv,t}\le\overline B_{uv}\qquad (24)
$$

$$
\sum_{u:(u,v)\in\mathcal E_{\mathrm{res},t}}y_{u\to v,t}
\le \overline{p}_v-p_{\mathrm{base},v,t},\quad \forall v\in V_j
\qquad (25)
$$

$$
\sum_{v\in V_j}\left[\alpha_{v,t\prime}\sum_{(u,h)\in\mathcal A_{v,t\prime}}y_{u\to v,h}+P_{\mathrm{mig},v,t\prime}\right]\le\sum_{g\in G_j}R_{\mathrm{gen},g,t\prime},\quad\forall t\prime\qquad (26)
$$

$$
\sum_{v:(u,v)\in\mathcal E_{\mathrm{res},t}}y_{u\to v,t}
\le\sum_{d=0}^{D}q_{u,t}^{(d)},\quad \forall u\in U_i
\qquad (27)
$$

$$
y_{u\to v,t}\ge0,\quad (u,v)\in\mathcal E_{\mathrm{res},t},\qquad
y_{u\to v,t}=0,\quad (u,v)\notin\mathcal E_{\mathrm{res},t}\qquad (28)
$$

其中，$R_{\mathrm{virtual}}^{i\leftarrow j}(t)$ 为区域 $i$ 从区域 $j$ 获得的虚拟备用容量；$p_{\mathrm{base},v,t}$ 为目的数据中心迁移前的基线处理速率。

式（4）—（12）及共同截止时间约束同时作用于上述优化。因而，在其他输入固定时，增加队列、迁移完成时间和截止时间约束只会缩小或保持可行域，计算得到的虚拟备用容量不会增加；若备用响应窗口相对迁移时间足够宽，最优容量可能不变；窗口过短时，部分链路无法提供即时备用。

# 3 基于数据中心空间可转移负荷的虚拟备用服务设计

本章在第2章负荷迁移与可兑现备用容量模型的基础上，依次定义虚拟负荷备用产品及市场准入条件、说明交易申报与联合出清方式，并给出边际出清价格下的结算和联合体内部收益分摊规则。本文仅设计满足常规负荷备用需求的正向虚拟备用，不将其用于事故备用；后者对即时性和确定性的要求更适合由常规机组承担。

## 3.1 虚拟负荷备用产品定义与市场准入

本文定义的正向虚拟负荷备用，是数据中心运营商按照调度指令暂停并将可中断智算任务从源端（任务迁出侧，区域 $i$）迁往目的端（任务迁入侧，区域 $j$），使源端在规定时间内形成可核验的净负荷下降，并由目的端火电机组预留配套正备用容量覆盖迁入后的新增负荷。中标资源必须在规定激活时间内开始响应，按约定速率和持续时间交付，调用后完成恢复并接受基线核验。可申报容量由第2章式（17）—（23）的净功率差和迁移可行域给出，而非服务器的名义额定功率。该产品与常规正备用共同满足第4章式（57）的负荷备用需求：第4.3节检验其在可再生能源波动下的调用，第4.4节检验输电阻塞时的负荷备用调整及潜在成本优势。

准入审查分别针对 DCO 的迁移路径和 GO 的目的端机组，统一覆盖激活时间、响应速度、持续时间、恢复过程和基线验证五项。以下数值是本文的研究设计参数，并非所有地区市场的统一强制标准。区域备用市场以响应时间和持续交付能力区分产品：张乔榆等（2020）的南方备用市场研究讨论了 10 min 与 30 min 产品，IESO（2024）对 10 min、30 min 备用要求在相应时间内提供能量并可持续至 1 h；《电力辅助服务市场基本规则》（2025）和《华东电网备用辅助服务市场运营规则（试行）》（2023）要求由具体市场规则开展主体资格、能力校验和结算管理。本文据此选择 30 min 激活窗口与 1 h 最小交付时间，并为任务迁移补充响应、恢复和偏差阈值；实际应用时应以所在市场发布的参数替换。

**表：虚拟负荷备用产品的准入与交付条件（本文研究设计）**

| 条件     | DCO 源端与迁移路径                                       | GO 目的端机组                                     | 本文采用的门槛                                   |
| -------- | -------------------------------------------------------- | ------------------------------------------------- | ------------------------------------------------ |
| 激活时间 | 指令到源端净负荷下降；迁移另满足式（16）的到达与截止条件 | 机组在同一窗口达到配套正备用容量                  | 不超过 30 min                                    |
| 响应速度 | 按可兑现净备用量核验平均 MW/min                          | 以上爬坡率$RU_g$、式（36）和式（41）核验        | DCO 不低于 0.50 MW/min；其他上下限由市场事前公布 |
| 持续时间 | 受剩余截止时间及可中断任务存量约束                       | 保持机组状态、燃料和可用裕度                      | 均不少于 1 h                                     |
| 恢复过程 | 回传、重启、基线复位；恢复前路径不得重复申报             | 按下爬坡率$RD_g$ 返回基态，恢复前不重复占用裕度 | 不超过 90 min                                    |
| 基线验证 | 登记历史处理速率及功率基线，按关口计量核定交付           | 登记基态出力并计量实际出力增量                    | 源端交付统一允许偏差 10%，只用于调用后考核       |

**激活时间。** 激活时间是调度指令下达到源端净负荷开始下降的时间，包含指令传达、检查点保存和迁移启动；目的端到达时间还须计入式（5）的传输与传播时延。令 $t^{\mathrm{exec}}$ 为指令执行时间，$u^{\mathrm{cmd}}_{uv}$ 为通信时延，则

$$
n^{\mathrm{act}}_{uv,t}=\left\lceil\frac{t^{\mathrm{exec}}+u^{\mathrm{cmd}}_{uv}}{\Delta t}\right\rceil,\qquad
T^{\mathrm{act}}_{uv,t}=n^{\mathrm{act}}_{uv,t}\Delta t\le T^{\mathrm{act},\max}=0.5\ \mathrm h.\tag{28a}
$$

合格路径还须属于第2章式（16）的 $\mathcal E_{\mathrm{res},t}$，即完整迁移能够赶上备用响应窗口及共同截止时间。GO 的机组须在同一 30 min 产品窗口内达到配套正备用容量；本产品核验式（41）时取 $\tau_{\mathrm{resp}}=T^{\mathrm{act},\max}$，其可兑现量同时受机组上调裕度约束。激活时间超限或迁移无法及时完成的路径及机组不得申报该产品。

**响应速度。** 对路径 $(u,v)$，以其经式（17）扣除额外迁移功率后的可兑现净备用申报量 $\overline d_{m,(u,v),t}$ 除以激活时间，定义平均响应速度：

$$
\rho_{uv,t}=\frac{\overline d_{m,(u,v),t}}{60\max\{T^{\mathrm{act}}_{uv,t},\Delta t\}}\quad[\mathrm{MW/min}],\qquad
\rho^{\min}\le\rho_{uv,t}\le\rho^{\max},\qquad
\sum_{(u,v)\in\mathcal E_{\mathrm{res},t}}\rho_{uv,t}\le\rho^{\max}_{\mathrm{agg}}.\tag{28b}
$$

市场事前设置 $\rho^{\min}=0.50\,\mathrm{MW/min}$；该研究门槛来自原算例最小 15 MW 备用增量除以 30 min 窗口（$15/30=0.50$），不随某次中标量事后改变。申报总量还须满足 $R_{\mathrm{virtual}}(t)\le60\rho^{\max}T^{\mathrm{act},\max}$。GO 机组以 $RU_g$ 核验上调速度，并满足 $R_{\mathrm{gen},g,t}\le RU_g\tau_{\mathrm{resp}}$；其报价容量不得超过式（36）的可用上调裕度。上述准入速度是事前能力约束，不能由事后中标量反推。

**持续时间。** 令 $Q_{u,t}=\Delta t\sum_{d=0}^{D}q_{u,t}^{(d)}$ 为源端该批可中断任务存量（任务），$y_{u\to v,t}$ 为迁移速率（任务/h），$T_j^{\mathrm{gen}}$ 为目的端机组可保持配套正备用的时间。路径可持续交付时间取任务剩余期限、机组可持续时间与任务存量可支撑时间的最小值：

$$
T^{\mathrm{dur}}_{uv,t}=\min\left\{(t_D-t-n_{uv,t})\Delta t,\ T_j^{\mathrm{gen}},\ \frac{Q_{u,t}}{y_{u\to v,t}}\right\},\quad y_{u\to v,t}>0;\qquad
T^{\mathrm{dur}}_{uv,t}\ge T^{\mathrm{dur},\min}=1\ \mathrm h.\tag{28c}
$$

相应最小交付能量为 $E_{\mathrm{virtual}}(t)=R_{\mathrm{virtual}}(t)T^{\mathrm{dur},\min}$（MWh）。GO 机组也须有不少于 1 h 的可用燃料、运行裕度和机组状态，并保持式（36）、（41）的容量及爬坡可行性。容量与持续时间均受源端可中断任务存量限制，不能脱离任务存量单独申报。

**恢复过程。** 调用结束后，迁移任务需回传、恢复运行并回到登记的基线状态。令 $t^{\mathrm{restore}}$ 为恢复启动时间，$u^{\mathrm{cmd}}_{vu}$ 为回传指令时延，$\tau^{\mathrm{tx,back}}_{uv,t}$ 为回传时间，则

$$
n^{\mathrm{rec}}_{uv,t}=\left\lceil\frac{t^{\mathrm{restore}}+u^{\mathrm{cmd}}_{vu}+\tau^{\mathrm{prop}}_{uv}+\tau^{\mathrm{tx,back}}_{uv,t}}{\Delta t}\right\rceil,\qquad
T^{\mathrm{rec}}_{uv,t}=n^{\mathrm{rec}}_{uv,t}\Delta t\le T^{\mathrm{rec},\max}=1.5\ \mathrm h.\tag{28d}
$$

恢复期间的净备用变化率满足 $|\mathrm dR/\mathrm dt|\le\rho^{\mathrm{rec}}$。若二元量 $w_{uv,t}$ 表示路径在时段 $t$ 被安排一次激活—交付—恢复周期，$\mathcal I_{uv,t}$ 为该周期占用的全部时段，则恢复前不得重复申报：

$$
y_{u\to v,t}\le\overline y_{uv}w_{uv,t},\qquad
w_{uv,t}+w_{uv,t'}\le1,\quad t'\ne t,\quad
\mathcal I_{uv,t}\cap\mathcal I_{uv,t'}\ne\varnothing.\tag{28e}
$$

90 min 上限由 1 h 交付窗口和 30 min 回传、重启及基线复位裕度组成，是本文针对任务迁移的保守工程参数。GO 机组须具备 $RD_g>0$ 的下爬坡能力，在调用结束后恢复基态，并满足 $R_{\mathrm{gen},g,t}/RD_g\le T^{\mathrm{rec},\max}$；在配套正备用容量恢复前不能重复申报同一物理裕度。由中标容量和假设恢复轨迹折算的平均恢复速率不作为事前准入门槛。

**基线验证。** DCO 入市前登记最近 $N_{\mathrm{ref}}$ 个相似日的同一时段处理速率基线，并用第2章式（2）的功率系数换算源端功率基线：

$$
p_{\mathrm{base},u,t}=\frac{1}{N_{\mathrm{ref}}}\sum_{d=1}^{N_{\mathrm{ref}}}p_{u,t-d\Delta_{\mathrm{day}}},\qquad
P^{\mathrm{base}}_{m,t}=\sum_{u\in\mathcal U_m^{\mathrm{src}}}P_{\mathrm{DC},u,t,0}(x^0).\tag{28f}
$$

式（28f）的单中心功率采用第2章式（2）的正常处理功率和固定功率口径，并按式（59）的单中心基态功率汇总，每个中心的固定功率只计入一次。调用后由关口实测功率核定联合体源端交付量和相对偏差；仅对中标容量 $r_{m,t}>0$ 计算偏差率：

$$
R^{\mathrm{meas}}_{m,t}=P^{\mathrm{base}}_{m,t}-P^{\mathrm{meas}}_{m,t},\qquad
\delta_{m,t}=\frac{|R^{\mathrm{meas}}_{m,t}-r_{m,t}|}{r_{m,t}}.\tag{28g}
$$

GO 机组同样在入市前登记基态出力 $P_{g,t}$、关口计量、可用上调裕度、$RU_g$ 与 $RD_g$，调用后以实测出力相对 $P_{g,t}$ 的增量核验其目的端机组配套正备用交付。基线登记与资格审查在出清前完成；基线偏差核验用于调用后结算，不按未来的偏差样本事后淘汰入市主体。

为避免申报量超过当日可中断负荷，设 $\eta_m\in[0,1]$ 为联合体源端可中断负荷比例、$\gamma_{m,t}$ 为执行因子，$P^{\mathrm{true}}_{m,t}$ 为未调用时的真实功率基线，$e^{\mathrm{meter}}_{m,t}$ 为关口表计误差。计划量、实际交付量、交付不足及计量功率满足

$$
\begin{aligned}
0&\le R^{\mathrm{plan}}_{m,t}\le\eta_mP^{\mathrm{base}}_{m,t},\\
R^{\mathrm{del}}_{m,t}&=\min\{R^{\mathrm{plan}}_{m,t}\gamma_{m,t},\eta_mP^{\mathrm{true}}_{m,t}\},\\
R^{\mathrm{short}}_{m,t}&=\max\{0,R^{\mathrm{plan}}_{m,t}\gamma_{m,t}-R^{\mathrm{del}}_{m,t}\},\\
P^{\mathrm{post}}_{m,t}&=P^{\mathrm{true}}_{m,t}-R^{\mathrm{del}}_{m,t}\ge0,\\
P^{\mathrm{meas}}_{m,t}&=\max\{0,P^{\mathrm{post}}_{m,t}+e^{\mathrm{meter}}_{m,t}\}.
\end{aligned}\tag{28h}
$$

$R^{\mathrm{short}}_{m,t}$ 进入交付不足考核，不允许用负的实际功率虚增交付量。市场在出清与调用前统一公布允许偏差比例 $\epsilon_{\mathrm{market}}=\epsilon^{\mathrm{rule}}\in[0,1]$；本文研究设计取 10%，与原算例设想的基线和执行因子误差量级相匹配，但尚未经现有仿真验证，实际应用时应替换为运营机构公布的值。若多个联合体共用同一数据中心，登记基线和实际交付量须按式（59）分配并核对全区域总量，不能重复计量。对交付偏差 $\delta_{m,t}$，结算系数、结算容量及按边际出清价格计算的扣减额为

$$
\phi^{\mathrm{perf}}_{m,t}=\begin{cases}1,&\delta_{m,t}\le\epsilon_{\mathrm{market}},\\[2pt]
\epsilon_{\mathrm{market}}/\delta_{m,t},&\delta_{m,t}>\epsilon_{\mathrm{market}},\end{cases}\qquad
r^{\mathrm{settle}}_{m,t}=\phi^{\mathrm{perf}}_{m,t}r_{m,t},\qquad
C^{\mathrm{pen}}_{m,t}=\lambda_{\mathrm{clear}}(t)(r_{m,t}-r^{\mathrm{settle}}_{m,t})\Delta t.\tag{28i}
$$

当偏差为零时 $\phi^{\mathrm{perf}}_{m,t}=1$。未超门槛者获得全额容量结算，超门槛者按比例扣减；扣减仅用于事后结算，不能用于反推本周期的准入门槛。原确定性算例并未记录上述激活、持续、恢复和计量数据，因此其数值不能证明已通过本节新增准入及交付考核。

## 3.2 联合体组织与交易申报

本文提出一种跨区域虚拟备用联合体（Cross---Regional Virtual Reserve
Consortium, CRVRC）商业模式，通过联合报量报价机制参与备用市场。

CRVRC由数据中心运营商（DCO）和区域$j$备用机组运营商（GO---j）组成，数据中心运营商在区域$i$和区域$j$均拥有数据中心设施。联合体内部通过合约明确各方权责：

1）DCO：

在区域$i$数据中心集合${U_i}$，在区域$j$数据中心集合${V_j}$，提供可迁移任务速率$\sum_{u \in {U_i}} \sum_{v \in {V_j}} {y_{u \to v,t}}$；在区域$j$数据中心接收来自区域$i$的迁移任务；提供带宽资源${\overline{B}_{uv}}$；负责数据迁移技术实施和服务质量保障；分享备用服务收益，承担迁移成本和运营成本。

2）GO---j：

预留目的端机组配套正备用容量 $\sum_{g\in G_j}R_{\mathrm{gen},g,t}$，覆盖迁入任务形成的目的端新增负荷；保障电网安全运行，并按联合体内部分摊规则获得备用服务收入。

CRVRC以统一主体身份参与区域 $i$ 的负荷备用市场。DCO 与 GO---$j$ 分别提交各自资源的量价信息；市场出清时联合选择任务迁移与目的端机组配套正备用。双方不预先对全部路径或机组档位排序，也不预先合并容量断点。

一、联合报量约束：

联合体申报备用容量$R_{{\mathrm{bid}}}^{i \leftarrow j}\left( t \right)$需满足公式（23）的求解结果：

$$
R_{{\mathrm{bid}}}^{i \leftarrow j}\left( t \right) \le R_{{\mathrm{virtual}}}^{i \leftarrow j{\mathrm{*}}}\left( t \right)\qquad (29)
$$

其中，$R_{{\mathrm{virtual}}}^{i \leftarrow j{\mathrm{*}}}\left( t \right)$为式（23）在式（24）—（28）及第2章时延、队列和截止时间约束下的最优值。

二、独立量价申报与联合调用：

DCO 按可执行迁移路径 $p\in\mathcal P_m$ 提交源端净备用申报上限 $\overline d_{m,p,t}$（MW）及单位备用报价 $\lambda_{\mathrm{DCO},m,p,t}$（元/MWh），其中报价包含迁移、机会及风险成本。GO---$j$ 按机组 $g$ 的原有报价档位 $n\in\mathcal N_g$ 提交目的端机组配套正备用申报上限 $\overline z_{g,n,t}$（MW）及单位备用报价 $\lambda_{\mathrm{GO},g,n,t}$（元/MWh）。各主体仅给出自身的量价信息：

$$
\begin{aligned}
\mathcal B_{\mathrm{DCO},m,t}&=\{(\overline d_{m,p,t},\lambda_{\mathrm{DCO},m,p,t}):p\in\mathcal P_m\},\\
\mathcal B_{\mathrm{GO},m,t}&=\{(\overline z_{g,n,t},\lambda_{\mathrm{GO},g,n,t}):g\in G_j,\ n\in\mathcal N_g\}.
\end{aligned}\tag{30}
$$

![图 1：DCO 与 GO 分别申报量价、市场联合出清及联合体调用费用的形成](Figures/revised/figure-1.png)

如图1所示，调度机构依据迁移可行性、源端净负荷削减和目的端新增负荷约束，同时选择 DCO 路径与 GO 机组配套正备用。设 $d_{m,p,t}$、$z_{m,g,n,t}$ 分别为中标的源端净备用量和目的端机组配套正备用量，$r_{m,t}=\sum_p d_{m,p,t}$ 为联合体兑现的源端备用量。目的端机组配套正备用量由实际新增负荷决定，通常不等于 $r_{m,t}$；因此备用采购费用按双方各自中标容量计算，再加按源端备用量计的联合体利润加成 $\lambda_{\mathrm{profit},m,t}$。联合体申报费用为

$$
\begin{aligned}
C_{m,t}^{\mathrm{bid}}
  &=\Delta t\left[\sum_{p\in\mathcal P_m}\lambda_{\mathrm{DCO},m,p,t}d_{m,p,t}
  +\sum_{g\in G_j}\sum_{n\in\mathcal N_g}\lambda_{\mathrm{GO},g,n,t}z_{m,g,n,t}
  +\lambda_{\mathrm{profit},m,t}r_{m,t}\right].
\end{aligned}
\tag{31}
$$

式（31）中的三项分别对应 DCO 报价、GO 配套正备用报价及联合体利润加成；它们共同构成联合体资源中标时的申报费用。若以每单位源端备用表示联合体价格，GO 的报价须按实际配套正备用量与源端备用量之比折算，不能默认两侧容量相等。

## 3.3 边际出清结算与联合体收益分摊

区域 $i$ 的正向负荷备用按中标资源的边际报价形成统一出清价格 $\lambda_{\mathrm{clear}}(t)$（元/MWh）。联合体 $m$ 的中标容量为 $r_{m,t}$，调用后的考核系数和结算容量分别由式（28i）的 $\phi^{\mathrm{perf}}_{m,t}$ 与 $r^{\mathrm{settle}}_{m,t}$ 给出；未发生调用或无交付偏差时取 $r^{\mathrm{settle}}_{m,t}=r_{m,t}$。沿用原文式（24）的边际出清价结算口径，联合体的实际备用收入为

$$
R_{\mathrm{revenue},m,t}=\lambda_{\mathrm{clear}}(t)r^{\mathrm{settle}}_{m,t}\Delta t.\tag{31a}
$$

式（31a）是收入结算，不是式（31）、（33）的市场备用采购费用；式（28i）的 $C^{\mathrm{pen}}_{m,t}$ 已通过结算容量减少体现，不得再次从 $R_{\mathrm{revenue},m,t}$ 扣减。设 DCO 和 GO 中标资源各自对应的申报成本贡献为

$$
\begin{aligned}
C_{\mathrm{DCO},m,t}&=\Delta t\sum_{p\in\mathcal P_m}\lambda_{\mathrm{DCO},m,p,t}d_{m,p,t},\\
C_{\mathrm{GO},m,t}&=\Delta t\sum_{g\in G_j}\sum_{n\in\mathcal N_g}\lambda_{\mathrm{GO},g,n,t}z_{m,g,n,t}.
\end{aligned}\tag{31b}
$$

按原文式（25）—（26）的成本贡献比例分配边际出清收入，令

$$
\phi_{\mathrm{DCO},m,t}=\frac{C_{\mathrm{DCO},m,t}}{C_{\mathrm{DCO},m,t}+C_{\mathrm{GO},m,t}},\qquad
\phi_{\mathrm{GO},m,t}=\frac{C_{\mathrm{GO},m,t}}{C_{\mathrm{DCO},m,t}+C_{\mathrm{GO},m,t}},\qquad
\phi_{\mathrm{DCO},m,t}+\phi_{\mathrm{GO},m,t}=1.\tag{31c}
$$

当双方申报成本贡献均为零时，按 $\phi_{\mathrm{DCO},m,t}=\phi_{\mathrm{GO},m,t}=1/2$ 处理。式（31）的利润加成保留在联合体申报费用中；依原文的分摊规则，出清收入整体按双方基础成本比例分配，不另列一笔重复支付的利润。各方收入及守恒关系为

$$
\begin{aligned}
R_{\mathrm{revenue,DCO}}^{m}(t)&=\phi_{\mathrm{DCO},m,t}R_{\mathrm{revenue},m,t},\\
R_{\mathrm{revenue,GO}-j}^{m}(t)&=\phi_{\mathrm{GO},m,t}R_{\mathrm{revenue},m,t},\\
R_{\mathrm{revenue,DCO}}^{m}(t)+R_{\mathrm{revenue,GO}-j}^{m}(t)&=R_{\mathrm{revenue},m,t}.
\end{aligned}\tag{31d}
$$

式（31a）—（31d）分别对应原 LaTeX 文稿式（24）—（27）的边际价格结算、双方收入、成本占比及总收入，但不依赖预先合并的联合体报价档位。结算所用的 GO 配套正备用成本已在式（31b）计算一次；机组另行出售的常规正备用按其独立中标量结算，不与联合体采购的物理裕度或费用重复。

# 4 电能量和备用联合优化模型

数据中心的跨区域任务迁移会同时改变迁出、迁入节点的用电功率，进而影响线路潮流和备用调用效果。为此，在第2章数据中心负荷模型和第3章联合体报量报价机制的基础上，参考[蔡帜等（2023）](#ref-cai2023)的电能量与备用联合优化方法，将数据中心虚拟备用纳入网络约束出清模型。

## 4.1 电能量和备用联合优化基本模型

设 $\mathcal N$、$\mathcal G$、$\mathcal L$ 和 $\mathcal A$ 分别为节点、常规机组、受监视线路及区域的集合；$\mathcal G_n$ 和 $\mathcal U_n$ 分别为接入节点 $n$ 的机组和数据中心。根据第2章式（2），数据中心功率由任务处理功率、迁移附加功率和基础功率组成。节点 $n$ 的总负荷表示为

$$
D_{n,t}(x)=D_{\mathrm{other},n,t}
+\sum_{u\in\mathcal U_n}\left[\alpha_{u,t}p_{u,t}(x)+P_{\mathrm{mig},u,t}(x)\right]
+\beta_{n,t},\qquad n\in\mathcal N.\tag{32}
$$

节点负荷由其他负荷、任务处理功率、迁移附加功率和数据中心基础功率组成。无数据中心的节点令 $\beta_{n,t}=0$；若基础功率已按节点统计，则不再按中心重复计入。

设 $x^0$ 为未调用跨中心迁移的运行计划，$x^c$ 为联合体中标后预先确定的迁移调用计划。基态电能量出清采用 $x^0$；虚拟备用容量由 $x^0$ 与 $x^c$ 的功率差确定。考虑机组电能量费用、启动费用及各类备用采购费用，联合优化目标为

$$
\min\ C_{\mathrm{market}}=\sum_{t\in\mathcal T}\left\{
\sum_{g\in\mathcal G}\left[F_g(P_{g,t})+SU_{g,t}
+\left(\lambda_{g,t}^{+}r_{g,t}^{+}+\lambda_{g,t}^{-}r_{g,t}^{-}\right)\Delta t\right]
+\sum_{m\in\mathcal M}C_{m,t}^{\mathrm{bid}}\right\}.\tag{33}
$$

联合体调用费用 $C_{m,t}^{\mathrm{bid}}$ 由式（31）给出，已计入目的端机组配套正备用成本；$R_{\mathrm{gen},g,t}$ 不再作为直接出售的机组备用重复计费。各容量与报价乘以 $\Delta t$ 后形成以元计的备用采购费用。

在新能源预测功率 $\widehat W_{n,t}$ 下，系统功率平衡及机组容量约束分别为

$$
\sum_{g\in\mathcal G}P_{g,t}+\sum_{n\in\mathcal N}\widehat W_{n,t}
=\sum_{n\in\mathcal N}D_{n,t}(x^0),\tag{34}
$$

机组运行与基态网络约束依次为

$$
v_{g,t}P_g^{\min}\le P_{g,t}\le v_{g,t}P_g^{\max}.\tag{35}
$$

$$
P_{g,t}+r_{g,t}^{+}+R_{\mathrm{gen},g,t}\le v_{g,t}P_g^{\max}.\tag{36}
$$

$$
P_{g,t}-r_{g,t}^{-}\ge v_{g,t}P_g^{\min}.\tag{37}
$$

$$
0\le r_{g,t}^{+}\le\overline R_{g,t}^{+}.\tag{38}
$$

$$
0\le r_{g,t}^{-}\le\overline R_{g,t}^{-}.\tag{39}
$$

$$
R_{\mathrm{gen},g,t}\ge0.\tag{40}
$$

$$
r_{g,t}^{+}+R_{\mathrm{gen},g,t}\le RU_g\tau_{\mathrm{resp}}.\tag{41}
$$

$$
r_{g,t}^{-}\le RD_g\tau_{\mathrm{resp}}.\tag{42}
$$

$$
v_{g,t}-v_{g,t-1}=s_{g,t}^{\mathrm{on}}-s_{g,t}^{\mathrm{off}}.\tag{43}
$$

$$
s_{g,t}^{\mathrm{on}}+s_{g,t}^{\mathrm{off}}\le1.\tag{44}
$$

$$
v_{g,t},\ s_{g,t}^{\mathrm{on}},\ s_{g,t}^{\mathrm{off}}\in\{0,1\}.\tag{45}
$$

$$
\begin{aligned}P_{g,t}-P_{g,t-1}\le{}&v_{g,t-1}RU_g\Delta t\\&+(v_{g,t}-v_{g,t-1})P_g^{\min}+(1-v_{g,t})P_g^{\max}.\end{aligned}\tag{46}
$$

$$
\begin{aligned}P_{g,t-1}-P_{g,t}\le{}&v_{g,t}RD_g\Delta t\\&-(v_{g,t}-v_{g,t-1})P_g^{\min}+(1-v_{g,t-1})P_g^{\max}.\end{aligned}\tag{47}
$$

$$
\sum_{\tau=\max\{t_0,t-T_g^{\mathrm{on}}+1\}}^{t}s_{g,\tau}^{\mathrm{on}}\le v_{g,t}.\tag{48}
$$

$$
\sum_{\tau=\max\{t_0,t-T_g^{\mathrm{off}}+1\}}^{t}s_{g,\tau}^{\mathrm{off}}\le1-v_{g,t}.\tag{49}
$$

$$
SU_{g,t}=c_g^{\mathrm{on}}s_{g,t}^{\mathrm{on}}.\tag{50}
$$

$$
d_g^{\mathrm{init}}=\max\!\left\{v_{g,t_0-1}T_g^{\mathrm{on}}+(1-v_{g,t_0-1})T_g^{\mathrm{off}}-L_g^{\mathrm{init}},\ 0\right\}.\tag{51}
$$

$$
v_{g,t}=v_{g,t_0-1},\qquad t\in\mathcal T,\quad t_0\le t<t_0+d_g^{\mathrm{init}}.\tag{52}
$$

$$
I_{n,t}^{0}=\sum_{g\in\mathcal G_n}P_{g,t}
+\widehat W_{n,t}-D_{n,t}(x^0).\tag{53}
$$

$$
\underline F_l\le\sum_{n\in\mathcal N}G_{l,n}I_{n,t}^{0}
\le\overline F_l,\qquad l\in\mathcal L.\tag{54}
$$

$$
F_{\mathrm{sch},j,t}
=\sum_{n\in\mathcal N}G_{\mathrm{tie},j,n}I_{n,t}^{0},
\qquad j\in\mathcal J_{\mathrm{sch}}.\tag{55}
$$

$$
\underline F_{\mathrm{tie},j}\le F_{\mathrm{sch},j,t}
\le\overline F_{\mathrm{tie},j},
\qquad j\in\mathcal J_{\mathrm{sch}}.\tag{56}
$$

式（35）给出机组基态出力范围。式（36）限制直接出售的正备用与目的端机组配套正备用共同占用的上调裕度。式（37）限制负备用的下调裕度。式（38）限制正备用的申报容量。式（39）限制负备用的申报容量。式（40）规定目的端配套正备用容量非负。式（41）限制正备用在响应时间内可达到的功率变化。式（42）限制负备用在响应时间内可达到的功率变化。式（43）描述机组启动与停机时的状态转换。式（44）禁止同一时段同时启动和停机。式（45）限定状态变量为二元变量。式（46）约束基态上爬坡。式（47）约束基态下爬坡。式（48）规定最短开机时间。式（49）规定最短停机时间。式（50）计算启动费用。式（51）计算调度开始时尚需保持初始状态的时段数。式（52）固定这些时段的状态。例如最短开机为 4 个时段、已连续开机 2 个时段时，机组还需保持开机 2 个时段。式（53）为节点净注入定义，式（54）为线路安全约束，式（55）为联络线潮流定义，式（56）为联络线安全约束。

初始状态 $v_{g,t_0-1}$ 和初始出力 $P_{g,t_0-1}$ 为已知参数；若最短开停机时间以小时给出，则除以 $\Delta t$ 并向上取整。线路与联络线的潮流限额均以 MW 计。式（34）保证节点净注入之和为零。

## 4.2 分区负荷备用约束

设 $D_{a,t}^{+}$ 和 $D_{a,t}^{-}$ 分别为区域 $a$ 的正、负负荷备用需求。数据中心下调负荷可提供正备用；本文所考虑的单向任务迁移不提供负备用。区域备用需求约束为

$$
\sum_{g\in\mathcal G_a}r_{g,t}^{+}
+\sum_{m\in\mathcal M_a}r_{m,t}
\ge D_{a,t}^{+},\qquad
\sum_{g\in\mathcal G_a}r_{g,t}^{-}\ge D_{a,t}^{-}.\tag{57}
$$

式中：$\mathcal M_a$ 为向区域 $a$ 提供虚拟备用的联合体集合。一个联合体由数据中心运营商与参与服务的火电机组运营商组成；同一数据中心运营商可拥有多个迁出和迁入中心，机组运营商可提供一台或多台机组。联合体中标容量由迁移完成时间、链路带宽、队列、任务截止时间、源端净负荷削减及目的端机组配套正备用共同决定。市场直接选择各主体申报的资源量，约束为

$$
\left\{\begin{aligned}
r_{m,t}&=\sum_{p\in\mathcal P_m}d_{m,p,t},\qquad
0\le d_{m,p,t}\le\overline d_{m,p,t},\\
0&\le\sum_{m:g\in G_j(m)}z_{m,g,n,t}\le\overline z_{g,n,t},\qquad
R_{\mathrm{gen},g,t}=\sum_{m:g\in G_j(m)}\sum_{n\in\mathcal N_g}z_{m,g,n,t},\\
r_{m,t}&\le R_{\mathrm{bid},m,t}^{i\leftarrow j}.
\end{aligned}\right.\tag{58}
$$

式中：$\mathcal P_m$ 是联合体 $m$ 的可执行迁移路径集合；$G_j(m)$ 是联合体 $m$ 可使用的目的端机组集合；$d_{m,p,t}$ 是路径 $p$ 中选的源端净备用量，$z_{m,g,n,t}$ 是机组 $g$ 原有档位 $n$ 中选的目的端配套正备用量，$R_{\mathrm{bid},m,t}^{i\leftarrow j}$ 是式（29）申报容量对联合体 $m$ 的记法。式（58）限制各自申报容量，并将同一机组服务所有联合体的配套正备用量合计，不规定联合体统一档位或排序；目的端所需配套正备用量由式（60）的实际功率差约束。式（36）保证同一机组直接出售的备用与联合体配套正备用不重复占用物理裕度。为避免任务到达偏差导致备用容量不足，对任一任务样本 $e=0,\ldots,L$，有

$$
\begin{aligned}
r_{m,t}&\le\sum_{u\in\mathcal U_m^{\mathrm{src}}}\left[
P_{\mathrm{DC},u,t,e}(x^0)-P_{\mathrm{DC},u,t,e}(x^c)\right],\quad m\in\mathcal M_a,\ e=0,\ldots,L,\\
\sum_{m\in\mathcal M_a}r_{m,t}&\le\sum_{u\in\mathcal U_a}\left[
P_{\mathrm{DC},u,t,e}(x^0)-P_{\mathrm{DC},u,t,e}(x^c)\right],\quad e=0,\ldots,L.
\end{aligned}\tag{59}
$$

式中：$\mathcal U_m^{\mathrm{src}}$ 为联合体 $m$ 的迁出中心集合，$\mathcal U_a$ 为区域 $a$ 提供虚拟备用的数据中心集合，每个物理中心在后者中仅计入一次；$P_{\mathrm{DC},u,t,e}(x^0)$ 和 $P_{\mathrm{DC},u,t,e}(x^c)$ 分别为同一样本下中心 $u$ 在无迁移和迁移调用计划中的功率。式（59）同时限制各联合体及全区域中标量，防止共享数据中心的负荷削减被多个联合体重复计入。无迁移功率采用既定基线，预定迁移量在各样本下均受可用任务量约束。

迁移任务到达目的端区域后，其处理及接收恢复增加当地负荷。队列可能使迁入任务晚于到达时段处理，因此以各样本的实际功率差确定配套正备用需求。记该功率差为 $\Delta D_{j,t,e}^{\mathrm{dest}}$，则

$$
\left\{\begin{aligned}
\Delta D_{j,t,e}^{\mathrm{dest}}
&=\sum_{v\in V_j}\left[P_{\mathrm{DC},v,t,e}(x^c)-P_{\mathrm{DC},v,t,e}(x^0)\right],\\
R_{\mathrm{consume},e}^{j}(t)&\ge0,\qquad
R_{\mathrm{consume},e}^{j}(t)\ge\Delta D_{j,t,e}^{\mathrm{dest}},\\
R_{\mathrm{consume},e}^{j}(t)&\le\sum_{g\in G_j}R_{\mathrm{gen},g,t},\qquad e=0,\ldots,L.
\end{aligned}\right.\tag{60}
$$

$R_{\mathrm{consume},e}^{j}(t)$ 是目的端区域所需机组配套正备用容量的非负辅助量。该组线性约束使联合体购买的容量至少覆盖目的端的正向负荷增量；当取最小可行值时，$R_{\mathrm{consume},e}^{j}(t)=[\Delta D_{j,t,e}^{\mathrm{dest}}]_+$。名义样本 $e=0$ 对应式（20）的 $R_{\mathrm{consume}}^{j}(t)$。机组容量仍由式（36）及式（41）统一限制，$R_{\mathrm{gen},g,t}$ 的费用已进入式（31）的 GO 调用项，直接出售的 $r_{g,t}^{+}$ 按机组报价计费。不能在响应窗口内完成的迁移不计入即时备用。

## 4.3 应对新能源波动的负荷备用调整场景

设 $\omega_{n,t}$ 为节点 $n$ 的新能源预测误差，$\Omega_{a,t}$ 为区域 $a$ 的误差总量。参考蔡帜等（2023）的仿射调整方法，机组 $g$ 以系数 $\mu_{g,t}$ 分担所在区域的功率偏差，且满足

$$
\Omega_{a,t}=\sum_{n\in\mathcal N_a}\omega_{n,t},\qquad
\sum_{g\in\mathcal G_a}\mu_{g,t}=1,\qquad
0\le\mu_{g,t}\le v_{g,t}.\tag{61}
$$

对任务到达样本 $e$，令 $s=0$ 表示无迁移基线，$s=c$ 表示迁移调用状态，$a(g)$ 为机组 $g$ 所属区域。两状态使用相同的基态出力 $P_{g,t}$、新能源分担系数 $\mu_{g,t}$ 和新能源误差 $\omega$。无迁移状态只能调用直接购入的正备用；迁移调用状态还可使用联合体购买的目的端配套正备用容量。机组实际出力、调用限值和跨时段爬坡约束合写为

$$
\left\{\begin{aligned}
P_{g,t,e}^{s}(\omega)
&=P_{g,t}+\delta_{g,t,e}^{s,\xi}-\mu_{g,t}\Omega_{a(g),t},\\
-r_{g,t}^{-}&\le\delta_{g,t,e}^{s,\xi}-\mu_{g,t}\Omega_{a(g),t}
\le r_{g,t}^{+}+\mathbf 1_{\{s=c\}}R_{\mathrm{gen},g,t},\\
v_{g,t}P_g^{\min}&\le P_{g,t,e}^{s}(\omega)\le v_{g,t}P_g^{\max},\\
P_{g,t,e}^{s}(\omega)-P_{g,t-1,e}^{s}(\omega)
&\le v_{g,t-1}RU_g\Delta t+(v_{g,t}-v_{g,t-1})P_g^{\min}
+(1-v_{g,t})P_g^{\max},\\
P_{g,t-1,e}^{s}(\omega)-P_{g,t,e}^{s}(\omega)
&\le v_{g,t}RD_g\Delta t-(v_{g,t}-v_{g,t-1})P_g^{\min}
+(1-v_{g,t-1})P_g^{\max}.
\end{aligned}\right.\quad s\in\{0,c\},\quad\boldsymbol\omega\in\mathcal W.\tag{62}
$$

式（62）同时限制新能源波动和迁移调用下的机组出力；开停机转换沿用式（43）—（45）的状态变量。两状态的功率平衡及线路安全约束为

$$
\sum_{g\in\mathcal G}P_{g,t,e}^{s}(\omega)
+\sum_{n\in\mathcal N}(\widehat W_{n,t}+\omega_{n,t})
=\sum_{n\in\mathcal N}D_{n,t,e}(x^{s}),\quad s\in\{0,c\}.\tag{63}
$$

$$
\underline F_l\le
\sum_{n\in\mathcal N}G_{l,n}\left[
\sum_{g\in\mathcal G_n}P_{g,t,e}^{s}(\omega)
+\widehat W_{n,t}+\omega_{n,t}-D_{n,t,e}(x^{s})
\right]\le\overline F_l,
\quad l\in\mathcal L,\ s\in\{0,c\}.\tag{64}
$$

$$
F_{\mathrm{tie},j,t,e}^{s}(\omega)
=\sum_{n\in\mathcal N}G_{\mathrm{tie},j,n}\left[
\sum_{g\in\mathcal G_n}P_{g,t,e}^{s}(\omega)
+\widehat W_{n,t}+\omega_{n,t}-D_{n,t,e}(x^s)
\right],\quad j\in\mathcal J_{\mathrm{sch}},\ s\in\{0,c\}.\tag{65}
$$

$$
\underline F_{\mathrm{tie},j}
\le F_{\mathrm{tie},j,t,e}^{s}(\omega)
\le\overline F_{\mathrm{tie},j},
\quad j\in\mathcal J_{\mathrm{sch}},\ s\in\{0,c\},\ e=0,\ldots,L,
\ \boldsymbol\omega\in\mathcal W.\tag{66}
$$

式中，$D_{n,t,e}(x^{s})$ 包括样本 $e$ 下的任务处理功率和迁移额外功率。式（63）为两状态功率平衡约束，式（64）为调用后线路安全约束，式（65）为联络线实际潮流定义，式（66）为联络线安全约束；两种安全约束均对每个任务样本及允许的新能源误差成立。机组可根据新能源误差调整出力；跨中心任务迁移须提前完成，不作为即时自动发电控制资源。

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
\end{aligned}\right.\tag{67}
$$

迁出节点的注入增量由任务处理负荷下降及发送设备附加功率共同决定；迁入节点还需计入处理和接收恢复功率。第二个等号要求两状态采用相同的 $P_{g,t}$、$\mu_{g,t}$ 和 $\omega$。两组 $\delta$ 均由式（62）—（64）及相应任务约束决定。对忽略网损的直流潮流模型，调用增量平衡及线路限额为

$$
\sum_{n\in\mathcal N}\left[
\Delta I_{\mathrm{DC},n,t,e}
+\sum_{g\in\mathcal G_n}\Delta P_{g,t,e}^{c}
\right]=0.\tag{68}
$$

$$
\underline F_l\le F_{l,t,e}^{0}(\omega)
+\sum_{n\in\mathcal N}G_{l,n}\left[
\Delta I_{\mathrm{DC},n,t,e}
+\sum_{g\in\mathcal G_n}\Delta P_{g,t,e}^{c}
\right]\le\overline F_l.\tag{69}
$$

式中，$F_{l,t,e}^{0}(\omega)$ 为同一任务样本与新能源误差下的无迁移参考潮流。式（68）由两状态的式（63）相减得到，不表示任务迁移与新能源波动分时发生。联络线在无迁移及迁移调用状态下均满足式（66）。无迁移参考须为预调度后的可行状态；迁移调用还须满足式（11）和式（17）的到达时段及名义截止约束。若计及网损，式（68）的右端应改为两状态网损之差，线路模型也需相应扩展。

# 5 鲁棒方法转化与求解流程

## 5.1 新能源不确定集与任务样本

采用箱式集合表示新能源出力预测误差：

$$
W_{\mathrm{actual},n,t}=\widehat W_{n,t}+\omega_{n,t},\qquad
\boldsymbol\omega_t\in\mathcal W_t
=\prod_{n\in\mathcal N_{\mathrm{RE}}}
[\underline\omega_{n,t},\overline\omega_{n,t}],\qquad
\mathcal W=\prod_{t\in\mathcal T}\mathcal W_t.\tag{70}
$$

式中，$\mathcal N_{\mathrm{RE}}$ 为新能源接入节点集合，$\omega$ 及其上下界的单位均为 MW。任务到达误差另以样本 $\xi_e$ 表示，$e=1,\ldots,L$；其截止未完成量 $H_e(x)$ 以任务为单位，并按截止损失的 CVaR 模型计算。对每个任务样本，电网约束均须在新能源箱式集合内成立，无须设定两类误差的联合概率分布。

## 5.2 备用调用与网络约束的鲁棒对应式

记区域新能源误差的上下界为 $\underline\Omega_{a,t}=\sum_{n\in\mathcal N_a\cap\mathcal N_{\mathrm{RE}}}\underline\omega_{n,t}$ 和 $\overline\Omega_{a,t}=\sum_{n\in\mathcal N_a\cap\mathcal N_{\mathrm{RE}}}\overline\omega_{n,t}$。由于 $\mu_{g,t}\ge0$，式（62）的备用调用和跨时段爬坡约束对式（70）的箱式集合内所有误差成立，当且仅当

$$
\left\{\begin{aligned}
\delta_{g,t,e}^{s,\xi}-\mu_{g,t}\underline\Omega_{a(g),t}
&\le r_{g,t}^{+}+\mathbf 1_{\{s=c\}}R_{\mathrm{gen},g,t},\\
\delta_{g,t,e}^{s,\xi}-\mu_{g,t}\overline\Omega_{a(g),t}
&\ge-r_{g,t}^{-},\\
P_{g,t}-P_{g,t-1}+\delta_{g,t,e}^{s,\xi}-\delta_{g,t-1,e}^{s,\xi}
-\mu_{g,t}\underline\Omega_{a(g),t}
+\mu_{g,t-1}\overline\Omega_{a(g),t-1}
&\le v_{g,t-1}RU_g\Delta t+(v_{g,t}-v_{g,t-1})P_g^{\min}
+(1-v_{g,t})P_g^{\max},\\
P_{g,t-1}-P_{g,t}+\delta_{g,t-1,e}^{s,\xi}-\delta_{g,t,e}^{s,\xi}
-\mu_{g,t-1}\underline\Omega_{a(g),t-1}
+\mu_{g,t}\overline\Omega_{a(g),t}
&\le v_{g,t}RD_g\Delta t-(v_{g,t}-v_{g,t-1})P_g^{\min}
+(1-v_{g,t-1})P_g^{\max}.
\end{aligned}\right.\quad s\in\{0,c\}.\tag{71}
$$

式（71）前两行以区域误差端点检验备用调用量，后两行按相邻时段误差的最不利组合检验机组爬坡。初始时段以前的出力为已知值，并约定相应 $\delta$ 和 $\Omega$ 为零。由于式（61）规定各区域的参与系数之和为 1，式（63）中的新能源误差与机组仿射调整在功率平衡中相互抵消，因而其确定性部分只需在零误差处校验。令 $n(g)$ 为机组 $g$ 的接入节点，$a(n)$ 为节点 $n$ 所属区域。线路灵敏度、无预测误差时的参考潮流及实际潮流合写为

$$
\left\{\begin{aligned}
A_{l,n,t}
&=G_{l,n}-\sum_{g\in\mathcal G_{a(n)}}G_{l,n(g)}\mu_{g,t},
\qquad n\in\mathcal N_{\mathrm{RE}},\\
F_{l,t,e}^{\xi,s}
&=\sum_{n\in\mathcal N}G_{l,n}\left[
\sum_{g\in\mathcal G_n}(P_{g,t}+\delta_{g,t,e}^{s,\xi})
+\widehat W_{n,t}-D_{n,t,e}(x^s)\right],\\
F_{l,t,e}^{s}(\omega)
&=F_{l,t,e}^{\xi,s}
+\sum_{n\in\mathcal N_{\mathrm{RE}}}A_{l,n,t}\omega_{n,t}.
\end{aligned}\right.\quad l\in\mathcal L,\ s\in\{0,c\}.\tag{72}
$$

式中，$A_{l,n,t}$ 的第一项表示新能源在节点 $n$ 增加 1 MW 注入的直接潮流影响，第二项表示同一区域机组按参与系数降低出力的影响。式（64）对所有 $\boldsymbol\omega_t\in\mathcal W_t$ 成立的线路上、下限条件分别为

$$
F_{l,t,e}^{\xi,s}
+\sum_{n\in\mathcal N_{\mathrm{RE}}}\max\{A_{l,n,t}\underline\omega_{n,t},
A_{l,n,t}\overline\omega_{n,t}\}
\le\overline F_l,\quad s\in\{0,c\},\tag{73}
$$

$$
F_{l,t,e}^{\xi,s}
+\sum_{n\in\mathcal N_{\mathrm{RE}}}\min\{A_{l,n,t}\underline\omega_{n,t},
A_{l,n,t}\overline\omega_{n,t}\}
\ge\underline F_l,\quad s\in\{0,c\}.\tag{74}
$$

联络线的净潮流灵敏度、零误差参考潮流和实际潮流定义为

$$
\left\{\begin{aligned}
A_{\mathrm{tie},j,n,t}
&=G_{\mathrm{tie},j,n}
-\sum_{g\in\mathcal G_{a(n)}}G_{\mathrm{tie},j,n(g)}\mu_{g,t},
\quad n\in\mathcal N_{\mathrm{RE}},\\
F_{\mathrm{tie},j,t,e}^{\xi,s}
&=\sum_{n\in\mathcal N}G_{\mathrm{tie},j,n}
\left[\sum_{g\in\mathcal G_n}(P_{g,t}+\delta_{g,t,e}^{s,\xi})
+\widehat W_{n,t}-D_{n,t,e}(x^s)\right],\\
F_{\mathrm{tie},j,t,e}^{s}(\omega)
&=F_{\mathrm{tie},j,t,e}^{\xi,s}
+\sum_{n\in\mathcal N_{\mathrm{RE}}}A_{\mathrm{tie},j,n,t}\omega_{n,t}.
\end{aligned}\right.\quad j\in\mathcal J_{\mathrm{sch}},\ s\in\{0,c\},\ e=0,\ldots,L.\tag{75}
$$

箱式误差下，联络线潮流的上限与下限约束分别为

$$
F_{\mathrm{tie},j,t,e}^{\xi,s}
+\sum_{n\in\mathcal N_{\mathrm{RE}}}
\max\{A_{\mathrm{tie},j,n,t}\underline\omega_{n,t},
A_{\mathrm{tie},j,n,t}\overline\omega_{n,t}\}
\le\overline F_{\mathrm{tie},j},\quad j\in\mathcal J_{\mathrm{sch}},\ s\in\{0,c\},\ e=0,\ldots,L.\tag{76}
$$

$$
F_{\mathrm{tie},j,t,e}^{\xi,s}
+\sum_{n\in\mathcal N_{\mathrm{RE}}}
\min\{A_{\mathrm{tie},j,n,t}\underline\omega_{n,t},
A_{\mathrm{tie},j,n,t}\overline\omega_{n,t}\}
\ge\underline F_{\mathrm{tie},j},\quad j\in\mathcal J_{\mathrm{sch}},\ s\in\{0,c\},\ e=0,\ldots,L.\tag{77}
$$

式（75）定义联络线的净潮流灵敏度、参考潮流和实际潮流，式（76）—（77）对两个任务运行状态分别检验联络线安全约束。实施时对各项最大值、最小值引入线性辅助变量；若 $\mu_{g,t}$ 为决策变量，$A_{l,n,t}$ 与 $A_{\mathrm{tie},j,n,t}$ 对它保持仿射关系。式（69）的调用态增量潮流与式（73）—（74）、（76）—（77）使用同一个任务样本、同一个新能源误差及相同的网络参数。

## 5.3 多割 Benders 联合求解

在备用报量提交前确定迁移路径、迁移量、带宽和到达时段，并在全部任务样本下使用同一计划。令 $h_t(e)$ 表示样本 $e$ 截至时段 $t$ 已观察到的任务到达历史；时段 $t$ 开始处理前，当前到达量可被观察，未来时段的到达量尚不可知。主问题的共同决策 $X$ 包括机组启停、基态出力、备用中标容量、参与系数、迁移方案，以及按历史 $h$ 索引的处理量 $\bar p_{u,t,h}^{c}$。当 $h_t(e)=h_t(e')$ 时，样本 $e$ 与 $e'$ 共用同一个 $\bar p_{u,t,h}^{c}$；实际到达量不同后，后续处理量可以不同。迁移量在每个样本下均不得超过当时可用的任务量。

设 $q_e$ 为样本 $e$ 的截止损失下界，$\eta$ 为 VaR 分位阈值，$z_e$ 为非负超额损失。令 $\mathcal C_{\mathrm{opt},e}$、$\mathcal C_{\mathrm{fea},e}$ 分别为已生成的最优性割与可行性割集合。主问题写为

$$
\begin{aligned}
(\mathrm{MP})\quad\min_{X,\eta,\boldsymbol z,\boldsymbol q}\quad
&C_{\mathrm{market}}(X)\quad\text{见式（33）}\\
\mathrm{s.t.}\quad
&X\text{ 满足式（1）、（11）、（13）、（16）、（29）、（34）—（58）、（61）的共同决策约束},\\
&z_e\ge q_e-\eta,\quad z_e\ge0,\quad q_e\ge0,\quad e=1,\ldots,L,\\
&\eta+\frac{1}{(1-\theta)L}\sum_{e=1}^{L}z_e\le\psi,\\
&q_e\ge\pi_{e,j}^{\mathsf T}(b_e-T_eX),\quad j\in\mathcal C_{\mathrm{opt},e},\\
&\rho_{e,j}^{\mathsf T}(b_e-T_eX)\le0,\quad j\in\mathcal C_{\mathrm{fea},e}.
\end{aligned}\tag{78}
$$

式（59）中的逐样本可兑现容量由子问题校验。主问题固定迁移方案，并为每一种已观察到的历史确定相应处理量；同一历史下不因样本编号不同而改变处理量。$q_e$ 经迭代生成的割形成样本损失 $H_e$ 的下界。全部必要的割生成后，$q_e\ge H_e$，且不改变可行性时可取 $q_e=H_e$。$\psi$ 的单位为任务。

给定 $X$，样本 $e$ 的子问题覆盖全部调度时段，以截止未完成任务量为目标：

$$
\begin{aligned}
(\mathrm{SP}_e)\quad Q_e(X)=\min_{Y_e}\quad
&H_e=\Delta t\sum_{u\in U}\sum_{\tau=t_0}^{t_D}
\left[a_{u,\tau}(\xi_e)-p_{u,\tau,e}^{c}\right]\\
\mathrm{s.t.}\quad
&\text{式（6）—（7）、（9）的任务守恒与处理上限约束},\\
&\text{式（11）、（13）、（16）、（23）—（28）的迁移到达与可兑现约束},\\
&\text{式（59）—（60）、（62）—（69）的两状态负荷、出力、平衡及网络约束},\\
&\text{式（71）、（73）—（74）、（76）—（77）的新能源鲁棒对应式},\\
&p_{u,t,e}^{0}=\bar p_{u,t,h_t(e)}^{0},\qquad
p_{u,t,e}^{c}=\bar p_{u,t,h_t(e)}^{c},\\
&H_0=0\quad\text{仅当 }e=0\text{ 为名义样本时，见式（8）}.
\end{aligned}\tag{79}
$$

$Y_e$ 包含各样本的连续处理量副本、队列余量、机组调整量及损失变量 $H_e$。无迁移处理量 $\bar p_{u,t,h}^{0}$ 由既定、仅使用已观察信息的基线规则确定，不作为提高备用容量的自由决策。迁移调用处理量在主问题中按历史索引选定，子问题中的处理量副本须等于对应的 $\bar p_{u,t,h}^{c}$。无迁移状态的迁移量为零，调用状态使用固定迁移方案；两状态都执行式（7）的任务守恒。名义样本 $e=0$ 单独满足式（8），不计入 $e=1,\ldots,L$ 的 CVaR 等权样本。风险损失与网络节点负荷由同一样本的处理安排计算。

固定 $X$ 后，子问题最小化截止未完成任务量，用以检验该共同计划在样本 $e$ 下的队列与网络可行性；由于处理量已由主问题确定，子问题不独立重选处理量。为构造 Benders 割，可将式（79）的线性子问题写为

$$
\begin{aligned}
Q_e(X)=\min_{Y_e}\quad &c_e^{\mathsf T}Y_e\\
\mathrm{s.t.}\quad &W_eY_e\ge b_e-T_eX,\\
&Y_e\ge0.
\end{aligned}
$$

其中，$W_e$ 和 $T_e$ 分别为连续变量 $Y_e$ 和共同决策 $X$ 的约束系数矩阵，$b_e$ 为包含样本实际任务到达量的已知右端数据向量，$W_eY_e\ge b_e-T_eX$ 是式（79）全部线性约束的合写形式，其中等式用两个方向相反的不等式表示。

求解子问题后，利用其对偶最优解 $\pi_{e,j}$ 生成损失下界约束；若子问题不可行，则利用对偶极射线 $\rho_{e,j}$ 生成可行性约束：

$$
q_e\ge\pi_{e,j}^{\mathsf T}(b_e-T_eX),\qquad
\rho_{e,j}^{\mathsf T}(b_e-T_eX)\le0.\tag{80}
$$

交替求解主问题与各样本子问题，直至采购目标的上下界之差达到设定容差。该多割 Benders 方法参考 [Laporte 与 Louveaux（1993）](#ref-laporte1993) 及 [Noyan（2012）](#ref-noyan2012)，并结合跨时段队列和 CVaR 约束进行调整。

# 6. 仿真分析

## 6.1 仿真场景设置

以下场景、图表和数值结论均保留为原确定性模型及原“主体排序—断点合并—联合体曲线”报价算法的基线结果。它们尚未用于验证第3章修订后的产品准入、独立申报、联合出清及边际价结算与分摊机制，也未验证新增的队列、迁移完成时间、截止时间和 CVaR 约束。新增约束可能降低可行备用容量并提高报价，但具体变化幅度须在补充任务数据量、距离、带宽、截止时间、计量数据、不确定性样本、$\theta$ 和 $\kappa_t$ 后重新计算。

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

# 7 结论与展望

本文提出由主要执行可检查点训练、批量推理、基因检测、渲染等任务的智算中心提供跨区域虚拟备用服务。扩展模型将任务速率及 GB 级数据量与处理能力、物理带宽、调度周期、队列状态、迁移完成时间和共同截止时间相联系，并通过样本 CVaR 将截止时未完成任务映射为货币风险成本。

在其他条件固定时，队列、传输和截止约束只会缩小空间迁移可行域，因此不会提高可用备用容量。当链路和响应窗口充足时，容量可能不受影响；窗口过短时，部分链路无法及时提供备用。加入 CVaR 风险成本可能提高报价。本文进一步给出仅参与负荷备用的产品准入条件、边际出清结算与成本占比分摊规则，并在第4章建立新能源波动及输电阻塞下的调用约束。现有仿真仍只说明原确定性基线模型的经济性，尚不能验证新增准入和结算机制，也不能量化扩展模型对容量和价格的影响；这需要补齐通信、截止时间、计量和不确定性参数后重新运行算例。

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

以下符号按模型用途分类。组合行中各符号的单位按出现顺序对应；“—”表示无量纲或不适用。

## 集合与索引

| 符号                                                                                   | 含义                                                                  | 单位 |
| -------------------------------------------------------------------------------------- | --------------------------------------------------------------------- | ---- |
| $t,\tau,t_0,t_D$                                                                     | 调度时段、求和时段、任务批次释放与截止时段                            | —   |
| $u,v$； $i,j,a,n,g,m,k$                                                            | 数据中心；迁出/迁入区域、一般区域、节点、机组、联合体及报价档位的索引 | —   |
| $d,D,e,L,l$                                                                          | 累计经过时段数及其上限、任务误差样本及样本数、线路索引                | —   |
| $s\in\{0,c\}$                                                                        | 无迁移与迁移调用运行状态                                              | —   |
| $U,U_i,V_j,G_j$                                                                      | 全部数据中心、源端中心、目的端中心及目的端配套正备用机组集合          | —   |
| $\mathcal E,\mathcal E_{\mathrm{res},t},\mathcal A_{v,t\prime},\mathcal M_{u,t,d,e}$ | 可迁移路径、可兑现路径、迁入批次及队列层迁入记录集合                  | —   |
| $\mathcal T,\mathcal N,\mathcal G,\mathcal L,\mathcal A$                             | 调度时段、节点、机组、受监视线路和区域集合                            | —   |
| $\mathcal G_n,\mathcal U_n,\mathcal G_a,\mathcal N_a,\mathcal M_a$                   | 节点机组、节点数据中心、区域机组、区域节点及区域服务联合体集合        | —   |
| $\mathcal J_{\mathrm{sch}},\mathcal N_{\mathrm{RE}}$                                 | 受监视联络线及新能源接入节点集合                                      | —   |
| $\mathcal W,\mathcal W_t$                                                            | 全部时段及单时段的新能源误差箱式集合                                  | —   |
| $\mathcal C_{\mathrm{opt},e},\mathcal C_{\mathrm{fea},e}$                            | 样本最优性割与可行性割的索引集合                                      | —   |

## 数据中心任务与迁移

| 符号                                                                     | 含义                                               | 单位           |
| ------------------------------------------------------------------------ | -------------------------------------------------- | -------------- |
| $\Delta t,s$                                                           | 调度周期时长；单任务平均数据量                     | h; GB/task     |
| $a_{u,t}(\xi),\widehat a_{u,t},\xi_{u,t},a_{u,t,e}$                    | 外部任务到达速率、预测速率、预测误差及样本到达速率 | tasks/h        |
| $p_{u,t,e}^{(d)},q_{u,t,e}^{(d)},r_{u,t,e}^{(d)},y_{u\to v,t,e}^{(d)}$ | 分层处理、可用队列、期末剩余及迁出速率             | tasks/h        |
| $p_{u,t,e},y_{u\to v,t,e},\overline p_{u,t}$                           | 总处理速率、总迁移速率及确定的处理能力上限         | tasks/h        |
| $B_{uv,t},\overline B_{uv},S_{uv,t,e}$                                 | 分配带宽、链路带宽上限和周期迁移数据量             | GB/h; GB/h; GB |
| $d_{uv},c_f$                                                           | 路由距离及光纤有效传播速度                         | km; km/s       |
| $\tau_{\mathrm{tx},uv,t,e},\tau_{\mathrm{prop},uv}$                    | 传输时间及传播时延                                 | h              |
| $n_{\mathrm{tx},uv,t,e},n_{uv,t,e}$                                    | 传输占用时段数及包含传播时延的到达偏移             | —             |
| $T_{\mathrm{res},t},p_{\mathrm{base},u,t}$                             | 备用响应窗口及无迁移基线处理速率                   | h; tasks/h     |
| $\alpha_{u,t},\beta_{i,t}$                                             | 单位任务处理速率对应的设施功率系数及固定功率       | MWh/task; MW   |
| $E_{\mathrm{send},uv,t},E_{\mathrm{recv},uv,t},P_{\mathrm{mig},u,t}$   | 迁移发送、接收额外能耗及对应设施功率               | kWh; kWh; MW   |
| $P_{\mathrm{IDC},i,t},P_{\mathrm{DC},u,t,e}(x^s)$                      | 区域数据中心总功率及单中心样本状态功率             | MW             |
| $M_{u\to v}^{i\to j}(t),M_{\mathrm{total}}^{i\to j}(t)$                | 路径及区域间可迁移负荷容量                         | MW             |
| $R_{\mathrm{release}}^{i,u}(t),R_{\mathrm{release}}^i(t)$              | 单中心及源端区域净释放功率                         | MW             |
| $R_{\mathrm{consume}}^{j,v}(t),R_{\mathrm{consume},e}^{j}(t)$          | 目的端中心新增功率及样本所需机组配套正备用容量     | MW             |
| $\Delta D_{j,t,e}^{\mathrm{dest}},\Delta I_{\mathrm{DC},n,t,e}$        | 目的端区域负荷增量及数据中心节点净注入变化         | MW             |

## 电网与备用

| 符号                                                                                                             | 含义                                                           | 单位               |
| ---------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------- | ------------------ |
| $D_{n,t}(x),D_{\mathrm{other},n,t},\beta_{n,t}$                                                                | 节点总负荷、其他负荷及数据中心固定功率                         | MW                 |
| $P_{g,t},P_g^{\min},P_g^{\max},v_{g,t}$                                                                        | 机组基态出力、出力上下限及开机状态                             | MW; MW; MW; —     |
| $r_{g,t}^{+},r_{g,t}^{-},R_{\mathrm{gen},g,t}$                                                                 | 机组直接出售的正、负备用及联合体购买的目的端机组配套正备用容量 | MW                 |
| $\overline R_{g,t}^{+},\overline R_{g,t}^{-},RU_g,RD_g$                                                        | 正负备用申报上限及上、下爬坡率                                 | MW; MW; MW/h; MW/h |
| $s_{g,t}^{\mathrm{on}},s_{g,t}^{\mathrm{off}},T_g^{\mathrm{on}},T_g^{\mathrm{off}}$                            | 启动与停机指示、最短开机与停机时段数                           | —                 |
| $L_g^{\mathrm{init}},d_g^{\mathrm{init}},\tau_{\mathrm{resp}}$                                                 | 初始状态已持续时段数、仍须持续时段数及备用响应时间             | —; —; h          |
| $\widehat W_{n,t},\omega_{n,t},\Omega_{a,t}$                                                                   | 新能源预测出力、节点预测误差及区域误差总量                     | MW                 |
| $\mu_{g,t},\delta_{g,t,e}^{s,\xi},P_{g,t,e}^{s}(\omega)$                                                       | 机组仿射分担系数、任务样本下调整量及实际出力                   | —; MW; MW         |
| $I_{n,t}^{0},\Delta P_{g,t,e}^{c}$                                                                             | 基态节点净注入及迁移调用造成的机组出力增量                     | MW                 |
| $G_{l,n},G_{\mathrm{tie},j,n}$                                                                                 | 节点对线路及联络线的功率转移分布因子                           | —                 |
| $F_{l,t,e}^{s}(\omega),F_{\mathrm{tie},j,t,e}^{s}(\omega)$                                                     | 样本与状态下的线路及联络线实际潮流                             | MW                 |
| $F_{\mathrm{sch},j,t},\underline F_l,\overline F_l,\underline F_{\mathrm{tie},j},\overline F_{\mathrm{tie},j}$ | 基态联络线计划潮流及线路、联络线潮流限额                       | MW                 |
| $A_{l,n,t},A_{\mathrm{tie},j,n,t}$                                                                             | 线路及联络线对节点新能源误差的净潮流灵敏度                     | —                 |
| $D_{a,t}^{+},D_{a,t}^{-}$                                                                                      | 区域正、负负荷备用需求                                         | MW                 |

## 市场交易与成本

| 符号                                                                                             | 含义                                                               | 单位                                  |
| ------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------ | ------------------------------------- |
| $R_{\mathrm{virtual}}^{i\leftarrow j}(t),R_{\mathrm{bid}}^{i\leftarrow j}(t)$                  | 区域间虚拟备用可用容量及联合体申报容量                             | MW                                    |
| $\mathcal P_m,G_j(m),\mathcal N_g$                                                             | 联合体可用迁移路径、目的端机组及机组原有报价档位集合               | —                                    |
| $\overline d_{m,p,t},d_{m,p,t},r_{m,t}$                                                        | DCO 路径申报上限、中选源端净备用量及联合体中标量                   | MW                                    |
| $\overline z_{g,n,t},z_{m,g,n,t}$                                                              | GO 机组档位配套正备用申报上限及为联合体中标的容量                  | MW                                    |
| $\lambda_{\mathrm{DCO},m,p,t},\lambda_{\mathrm{GO},g,n,t},\lambda_{\mathrm{profit},m,t}$       | DCO、GO 单位报价及单位源端备用利润加成                             | CNY/MWh                               |
| $\lambda_{g,t}^{+},\lambda_{g,t}^{-}$                                                          | 机组直接出售的正、负备用报价                                       | CNY/MWh                               |
| $C_{m,t}^{\mathrm{bid}}$                                                                       | 联合体调用费用，包含双方中选资源报价和利润                         | CNY                                   |
| $T^{\mathrm{act}}_{uv,t},T^{\mathrm{dur}}_{uv,t},T^{\mathrm{rec}}_{uv,t}$                      | 路径激活、持续交付及恢复时间                                       | h                                     |
| $T_j^{\mathrm{gen}},T^{\mathrm{act},\max},T^{\mathrm{dur},\min},T^{\mathrm{rec},\max}$         | 目的端机组可持续时间及产品激活、交付、恢复时限                     | h                                     |
| $\rho_{uv,t},\rho^{\min},Q_{u,t}$                                                              | 路径平均响应速度、最低准入速度及可中断任务存量                     | MW/min; MW/min; tasks                 |
| $N_{\mathrm{ref}},\eta_m,\gamma_{m,t},e^{\mathrm{meter}}_{m,t}$                                | 基线相似日数、可中断比例、执行因子及表计误差                       | —; —; —; MW                        |
| $w_{uv,t},\mathcal I_{uv,t}$                                                                   | 路径占用指示及一次激活—交付—恢复周期占用时段集合                 | —                                    |
| $p_{\mathrm{base},u,t},P^{\mathrm{base}}_{m,t},R^{\mathrm{meas}}_{m,t}$                        | 基线处理速率、联合体源端基线功率及实测交付量                       | tasks/h; MW; MW                       |
| $\delta_{m,t},\epsilon_{\mathrm{market}},\phi^{\mathrm{perf}}_{m,t},r^{\mathrm{settle}}_{m,t}$ | 交付偏差率、市场允许偏差、结算系数及结算容量                       | —; —; —; MW                        |
| $\lambda_{\mathrm{clear}}(t),R_{\mathrm{revenue},m,t},C^{\mathrm{pen}}_{m,t}$                  | 边际出清价、联合体结算收入及交付考核扣减额                         | CNY/MWh; CNY; CNY                     |
| $C_{\mathrm{DCO},m,t},C_{\mathrm{GO},m,t},\phi_{\mathrm{DCO},m,t},\phi_{\mathrm{GO},m,t}$      | 双方中选报价成本贡献及收入分摊比例                                 | CNY; CNY; —; —                      |
| $R_{\mathrm{revenue,DCO}}^{m}(t),R_{\mathrm{revenue,GO}-j}^{m}(t)$                             | DCO 与 GO 分配所得的结算收入                                       | CNY                                   |
| $C_{\mathrm{market}},F_g(P_{g,t}),SU_{g,t},c_g^{\mathrm{on}}$                                  | 市场采购费用、机组电能量费用、启动费用及单次启动费用               | CNY                                   |
| $\bar y_{u\to v},C_{\mathrm{mig}}^{u,v},C_{\mathrm{opp}}^{u,v},C_{\mathrm{risk},legacy}^{u,v}$ | 算例路径迁移速率上限及原算例采用的单位任务迁移、机会和经验风险费用 | tasks/h; CNY/task; CNY/task; CNY/task |

## 不确定性与求解算法

| 符号                                                                                          | 含义                                                                 | 单位                           |
| --------------------------------------------------------------------------------------------- | -------------------------------------------------------------------- | ------------------------------ |
| $\xi_e,e,L$                                                                                 | 任务到达误差样本、样本编号及风险样本数                               | tasks/h; —; —                |
| $\underline\omega_{n,t},\overline\omega_{n,t},\underline\Omega_{a,t},\overline\Omega_{a,t}$ | 节点及区域新能源误差的箱式边界                                       | MW                             |
| $H_e(x),\eta,z_e,\psi,\theta$                                                               | 样本截止损失、VaR 分位阈值、尾部超额损失、CVaR 上限及置信水平        | tasks; tasks; tasks; tasks; — |
| $x^0,x^c,X,h_t(e),\bar p_{u,t,h}^{s}$                                                       | 无迁移与迁移计划、主问题决策、已观察任务到达历史及按历史确定的处理量 | —; —; —; —; tasks/h        |
| $Y_e,Q_e(X),q_e$                                                                            | 样本子问题连续变量、最小截止损失及其主问题下界                       | 各分量单位；tasks；tasks       |
| $W_e,T_e,b_e,c_e$                                                                           | 子问题约束系数矩阵、右端向量及目标系数向量                           | 由对应约束确定                 |
| $\pi_{e,j},\rho_{e,j}$                                                                      | 样本最优性割对偶解及可行性割极射线                                   | 由对应约束确定                 |

## 缩写

| 符号           | 含义                                       | 单位 |
| -------------- | ------------------------------------------ | ---- |
| $CRVRC$      | 跨区域虚拟备用联合体                       | —   |
| $CVaR,VaR$   | 条件风险价值；风险价值                     | —   |
| $DCO,GO,IDC$ | 数据中心运营商；发电运营商；互联网数据中心 | —   |
| $MP,SP,PTDF$ | 主问题；子问题；功率转移分布因子           | —   |

# 参考文献

- 张乔榆、张兰、肖云鹏、戴晓娟、赖晓文. 2020. “南方（以广东起步）电力备用市场设计.” *中国电力* 53 (9): 27–36.
- Independent Electricity System Operator (IESO). 2024. “Operating Reserve Markets.” https://www.ieso.ca/en/sector-participants/market-operations/markets-and-related-programs/operating-reserve-markets.
- 国家发展改革委、国家能源局. 2025. 《电力辅助服务市场基本规则》. https://www.nea.gov.cn/20250429/df8e465e859245039b24fbbe21f04c5f/1590532f26ed4320ab7f6c86757f5c42.pdf.
- 国家能源局华东监管局. 2023. 《华东电网备用辅助服务市场运营规则（试行）》. https://hdj.nea.gov.cn/CMSSITES/hddjwucm/news/newsFile/2023/12/1.0/QAJF0MFRKNZOU4P508XGV96IBNG4JTMZ.pdf.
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
- Yang, Ping, Shiyang Yu, and Feng Ren. 2024. "Collaborative Innovation Framework of Computing Power and Electric Power." *Control Theory & Applications* 41 (15): 1181--86.
- Yang, Ting et al. 2021. "Carbon Management of Multi-Datacenter Based on Spatio-Temporal Task Migration." *IEEE Transactions on Cloud Computing* 11 (1): 1078--90.
- Zhang, Peng. 2021. "Optimization Operation Method of Virtual Data Center Clusters Considering Demand Response." PhD thesis, North China Electric Power University.
- Zhu, Lei, Shutan Wu, Haoyu Liu, Qi Wang, and Yi Tang. 2023. "Spatio-Temporal Load Migration Potential of Data Centers: Evaluation and Application." *Frontiers in Energy Research* 11: 1289275. https://doi.org/10.3389/fenrg.2023.1289275.
- Zhang, Wenhan, Hailang Zhou, Peipei You, et al. 2024. "Research on Optimal Load Allocation Model of Data Center Workflow Considering Bandwidth and Electricity Cost." *Power Demand Side Management* 26 (3): 48--54.
- Zou, Peng, Xiaorui Cui, Xiran He, et al. 2024. "Design and Practice of Ancillary Service Market Mechanism for Power Reserve in Shanxi Province." *Power System Technology* 48 (14): 2490--501.

<a id="ref-demaio2016"></a>

- De Maio, Vincenzo, Radu Prodan, Shajulin Benedict, and Gabor Kecskemeti. 2016. "Modelling Energy Consumption of Network Transfers and Virtual Machine Migration." *Future Generation Computer Systems* 56: 388–406. https://doi.org/10.1016/j.future.2015.07.007.
