# 基于数据中心空间可转移负荷的虚拟备用服务设计（修订稿中文版）

**作者：**左婧、卢嘉铭、冯浩洋、王清玲、王一波、杜文娇、曾镇扬、杨平

**作者单位：**（1）广东电网有限责任公司管理科学研究院，广东广州 510220；（2）华南理工大学，广东广州 510641。

**通讯作者：**卢嘉铭（202511083602@mail.scut.edu.cn）；杨平（eppyang@scut.edu.cn）。

**摘要：**本文研究由可中断智算任务空间迁移提供虚拟备用的问题。模型以任务数据量为基础，统一任务速率、带宽和调度周期的量纲，并纳入队列、传播时延、传输时长、迁移完成时间和共同截止时间。进一步以截止时未完成任务数为损失，建立样本条件风险价值（CVaR）模型，并映射为显式货币风险成本。跨区域虚拟备用联合体（CRVRC）通过联合报量报价与阶梯定价协调数据中心运营商和发电运营商。通过三个市场场景分析联合体参与备用市场的出清结果、成本和收益。

**关键词：**虚拟备用服务；智算中心；任务空间迁移；截止时间；带宽；条件风险价值；联合定价

**中图分类号：**TM73；F123.9　**文献标志码：**A

# 引言

随着可再生能源大规模并网，电力系统备用容量需求显著增加，跨区域备用资源优化配置成为保障系统安全经济运行的重要问题。现有研究主要围绕备用需求评估、区域备用共享及多能协同调度展开。相关研究（Dong 等，2017；Holttinen 等，2012；Li 等，2025；Cai 等，2023a；Cai 等，2023b）分别从动态备用配置和区域联合优化等角度提升了备用资源配置效率，但研究对象主要集中于供给侧灵活资源，尚未充分挖掘需求侧可调节负荷的跨区域备用潜力。

相比传统可调节负荷，数据中心负荷具有高功率密度、时空可转移性强等特点，可通过算力任务迁移改变区域间电力需求分布，形成跨区域虚拟备用资源，为缓解输电阻塞、提高备用资源利用效率提供了新的途径。因此，数据中心被认为是新型电力系统的重要需求侧灵活资源，其参与备用优化与市场出清亟需建立能够反映时空迁移特性的负荷模型及协同调度机制。

本文考虑的参与者是以智算任务为主营业务的计算中心，主要执行模型训练、可中断批量推理、基因检测、动画渲染等可暂停、可检查点保存并可恢复的任务。任务输入或检查点数据可用 GB、TB 等数据量描述。虚拟备用的主要物理基础是任务的空间迁移灵活性，受任务可迁移性、源端与目的端处理能力以及中心间链路带宽共同制约。截止时间、排队、传播时延和迁移完成时间用于保证备用能力估计完整，不改变备用产品以空间迁移为核心的定义。

针对数据中心负荷建模问题，相关研究（Zhang 等，2024；Yang 等，2021；Lindberg 等，2022）分别从负载分配优化、跨区域迁移、碳导向调节等方面开展研究，验证了数据中心参与电网优化运行的可行性。Han 等（2026）将任务数据量、分配带宽、传输时间和离散调度时段联系起来；Zhu 等（2023）以 Gbps 表示光链路带宽，并指出带宽和目的端处理能力可能成为空间迁移能力的限制因素。

在调度优化与市场机制方面，相关研究（Wu 等，2023；Yang 等，2024；Wan 等，2023）进一步研究了数据中心参与电网运行的激励分配、算电协同及碳导向需求响应等机制。然而，现有研究主要聚焦需求响应、能耗优化及碳减排，对数据中心空间可转移负荷参与跨区域备用服务的联合建模、联合报量报价及市场出清机制研究仍显不足，尤其缺乏数据中心与备用机组联合形成虚拟备用资源的申报与交易框架。

本文针对上述问题，提出基于智算任务空间迁移的虚拟备用服务设计。主要贡献包括：1）建立统一任务数据量、处理能力、带宽、传播与传输时间、队列、迁移完成时间和共同截止时间的迁移模型，并在算例中采用事前通过激活时间、响应速度、持续时间和恢复过程资格审查的虚拟备用产品参与市场出清；2）建立样本 CVaR 模型，将截止违约映射为货币风险成本；3）设计多个智算中心与火电机组联合参与的虚拟备用服务及报量报价机制。

# 适配虚拟备用服务的数据中心负荷建模

## 迁移能力与约束建模

数据中心负荷的时空转移特性是虚拟备用服务的基础,根据时间延迟敏感性，可将负荷划分为在线负载与离线负载两类。在线负载时间弹性低，参与虚拟备用的潜力有限；离线负载具有较强时间灵活性，其中计算密集型任务迁移成本较低、时空弹性较高，是虚拟备用的主要资源。

本文以可空间迁移的计算密集型任务为研究对象，将任务迁移量建模为决策变量，并以单位服务器处理能力表征任务处理能力。设调度周期为 $\Delta t$ 小时，任务到达、处理和迁移速率的单位均为任务/小时；$s$ 为单个任务的平均数据量，单位为 GB/任务；$B_{uv,t}$ 为链路带宽，单位为 GB/小时。因此，在一个调度周期内，迁移数据量和可用链路容量均以 GB 计：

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

其中，$d_{uv}$ 为路由距离（km），$c_f$ 为光纤中的有效传播速度（km/h）。链路以 Gbps 给出时，按 $B[\mathrm{GB/h}]=450B[\mathrm{Gbps}]$ 换算。$\alpha_{u,t}$ 沿用原文称谓“单位任务功耗系数”，单位为 MW/(任务/小时)，不同中心因服务器、制冷和运行状态不同而取值不同。相同迁移速率在源端释放 $\alpha_{u,t}y_{u\to v,t}$ MW，在目的端增加 $\alpha_{v,t+n_{uv,t}}y_{u\to v,t}$ MW，两者通常不相等；目的端备用约束采用目的中心自身系数。$\beta_{i,t}$ 为固定功率（MW）。

参照 Zhang（2021）的离散多级队列，$d$ 表示任务等待年龄。假设任务具有共同释放时段 $t_0$ 和共同截止时段 $t_D$，令 $D=t_D-t_0$。新到达和迁移到达的任务进入年龄为零的队列，未处理任务每周期推进一个年龄层：

$$
q_{u,t}^{(0)}=a_{u,t}+\sum_{v:(v,u)\in\mathcal E}y_{v\to u,t-n_{vu,t}}^{(0)},\qquad (3a)
$$

$$
q_{u,t}^{(d)}=r_{u,t-1}^{(d-1)}+\sum_{v:(v,u)\in\mathcal E}y_{v\to u,t-n_{vu,t}}^{(d)},\quad d=1,\ldots,D,\qquad (3b)
$$

$$
r_{u,t}^{(d)}=q_{u,t}^{(d)}-p_{u,t}^{(d)}-\sum_{v:(u,v)\in\mathcal E}y_{u\to v,t}^{(d)},\quad d=0,\ldots,D,\qquad (3c)
$$

$$
r_{u,t}^{(D)}=0,\quad u\in U,\ t\le t_D.\qquad (3d)
$$

末式为名义计划下的硬截止约束。不确定场景中的截止未完成量保留为非负违约变量，用于后续风险计量。迁移数据到达前，目的中心不得处理相应任务。对一次迁移批次，纯传输占用的离散时段数为 $n_{uv,t}^{\mathrm{tx}}=\lceil\tau_{uv,t}^{\mathrm{tx}}/\Delta t\rceil$；其中，$t^{\mathrm{exec}}$ 为指令执行时间，$u_{uv}^{\mathrm{cmd}}$ 为指令通信时延。含指令执行、传输和传播时延的到达时段偏移为：

$$
n_{uv,t}=\left\lceil\frac{t^{\mathrm{exec}}+u_{uv}^{\mathrm{cmd}}+\tau_{uv,t}^{\mathrm{tx}}+\tau_{uv}^{\mathrm{prop}}}{\Delta t}\right\rceil,\quad 0\le n_{uv,t}\le D.\qquad (5a)
$$

因此，任务速率（任务/小时）、数据量（GB）、带宽（GB/小时）和调度周期（小时）量纲一致。队列显式表示等待过程，不另对可中断批处理任务套用 M/M/1 近似。

基于上述约束，定义跨区域数据中心迁移能力。考虑区域$i$和区域$j$，其中区域$i$数据中心集合为${U_i}$，区域$j$数据中心集合为${V_j}$。两个数据中心之间及区域间总迁移能力为：

$$
M_{u \to v}^{i \to j}\left( t \right) = {y_{u \to v,t}} \cdot {\alpha _u},u \in {U_i},v \in {V_j}\qquad (6)
$$

$$
M_{{\mathrm{total}}}^{i \to j}\left( t \right) = \sum_{\left( {u,v} \right) \in B_{{\mathrm{IDC}}}^{ij}} {y_{u \to v,t}} \cdot {\alpha _u}\qquad (7)
$$

其中，$M_{u \to v}^{i \to j}\left( t \right)$为时刻$t$从区域$i$的数据中心$u$迁移至区域$j$的数据中心$v$的可迁移负荷容量，${\alpha _u}$为数据中心$u$的功率转换系数,
$M_{{\mathrm{total}}}^{i \to j}\left( t \right)$为时刻$t$从区域$i$迁移至区域$j$的总迁移负荷容量。

## 虚拟备用产品的市场准入条件

本文提出的虚拟备用服务由负荷侧可中断智算任务提供。区域 $i$ 为备用调用时的源区域，区域 $j$ 为任务迁入后的目的区域；源区域负荷下降在电气上等效为向上备用。参照区域备用市场对二级备用的响应时间要求，本文将激活时间上限设置为 $T^{\mathrm{act},\max}=0.5$ h（30 min）。只有满足激活时间和共同截止时间要求的迁移路径，才进入可兑现备用集合：

$$
\mathcal E_t^{\mathrm{res}}=\left\{(u,v)\in\mathcal E:\ T^{\mathrm{act}}_{uv,t}\le T^{\mathrm{act},\max},\ t+n_{uv,t}\le t_D\right\}.\qquad (7a)
$$

**（一）激活时间。** 激活时间是调度指令下达到源端负荷开始下降的时间，由指令执行和通信时延决定：

$$
n^{\mathrm{act}}_{uv,t}=\left\lceil\frac{t^{\mathrm{exec}}+u^{\mathrm{cmd}}_{uv}}{\Delta t}\right\rceil,\qquad T^{\mathrm{act}}_{uv,t}=n^{\mathrm{act}}_{uv,t}\Delta t.\qquad (7b)
$$

其中，$t^{\mathrm{exec}}$ 包括指令接收、检查点保存和迁移启动时间。式（5a）中的 $n_{uv,t}$ 还包括迁移传输和传播时延，因此源端负荷可以先于任务在目的端到达而下降。

**（二）响应速度。** 以单位时间内可兑现的备用容量表示响应速度：

$$
R^{\mathrm{plan}}_{uv,t}=\alpha_{u,t}y_{u\to v,t},\qquad
\rho_{uv,t}=\frac{R^{\mathrm{plan}}_{uv,t}}{60T^{\mathrm{act}}_{uv,t}}
\quad[\mathrm{MW/min}].\qquad (7c)
$$

市场预先设定最低平均响应速度为 $\rho^{\min}=0.50\,\mathrm{MW/min}$，该门槛与具体中标容量无关。准入时满足：

$$
\rho^{\min}\le\rho_{uv,t}\le\rho^{\max},\qquad
\sum_{(u,v)\in\mathcal E_t^{\mathrm{res}}}\rho_{uv,t}\le\rho^{\max}_{\mathrm{agg}},\qquad
R_{\mathrm{virtual}}(t)\le60\rho^{\max}T^{\mathrm{act},\max}.\qquad (7d)
$$

**（三）持续时间。** 可持续交付时间取剩余任务期限、目的区域机组备用持续时间和源端可支撑传输时间的最小值：

$$
T^{\mathrm{dur}}_{uv,t}=\min\left\{(t_D-t-n_{uv,t})\Delta t,\ T^{\mathrm{gen}}_j,\ \frac{s q_{u,t}}{B_{uv,t}}\right\}.\qquad (7e)
$$

$$
T^{\mathrm{dur}}_{uv,t}\ge T^{\mathrm{dur},\min},\qquad
E_{\mathrm{virtual}}(t)=R_{\mathrm{virtual}}(t)T^{\mathrm{dur},\min}.\qquad (7f)
$$

本文取 $T^{\mathrm{dur},\min}=1$ h。需求侧备用的容量和持续时间由可迁移任务量共同决定，不能脱离任务存量单独申报。

**（四）恢复过程。** 调用结束后，任务经回传和恢复运行返回基线状态：

$$
n^{\mathrm{rec}}_{uv,t}=\left\lceil\frac{t^{\mathrm{restore}}+u^{\mathrm{cmd}}_{vu}+\tau^{\mathrm{prop}}_{uv}+\tau^{\mathrm{tx,back}}_{uv,t}}{\Delta t}\right\rceil.\qquad (7g)
$$

恢复时间定义为 $T^{\mathrm{rec}}_{uv,t}=n^{\mathrm{rec}}_{uv,t}\Delta t$，并满足 $T^{\mathrm{rec}}_{uv,t}\le T^{\mathrm{rec},\max}=90$ min。

恢复期间满足 $|\mathrm dR/\mathrm dt|\le\rho^{\mathrm{rec}}$，并且同一路径在激活、交付和恢复完成前不能重复申报：

$$
y_{u\to v,t}\le\overline y_{uv}w_{uv,t},\qquad
w_{uv,t}+w_{uv,t'}\le1,\quad \forall t'<t\le t'+n^{\mathrm{act}}_{uv,t'}+n^{\mathrm{rec}}_{uv,t'}.\qquad (7h)
$$

恢复资格按 90 min 的时间上限和恢复完成前不得重复申报的规则审查，不使用由中标容量和算例恢复轨迹折算的平均恢复速率作为事前门槛。

**准入参数设定。** 《南方区域电力市场运营规则（试行）（征求意见稿）》第十四条将电力辅助服务定义为“发电侧并网主体、新型储能和能够响应电力调度指令的可调节负荷等通过市场化方式开展的系统有功平衡服务、无功平衡服务和事故应急恢复服务等交易活动”，第八十六条规定“备用辅助服务交易通过市场主体报量报价、边际出清的方式形成交易结果”。张乔榆等对南方备用市场的设计进一步区分了 10 min 和 30 min 备用产品，并在爬升约束中规定：10 min 备用满足 $R_{10,i,t}\le R_{10,i,t}^{\max}/T_{10,i,t}$，10 min 与 30 min 备用合计满足 $R_{10,i,t}+R_{30,i,t}\le R_{30,i,t}^{\max}/T_{30,i,t}$；文中对 PJM Tier2 资源的原文表述为“PJM 会核查机组提交的 Tier2 投标是否大于等于其 90% 的爬坡率（包括最大经济爬坡率在内）乘以 10 min 的数值”，PJM 市场手册也以可在规定时间内兑现的爬坡能力核定备用报价（PJM，2019）。IESO 的官方备用市场说明将产品划分为 10 min 和 30 min 两类，并要求资源能够在相应时间内提供能量；其市场手册进一步明确备用应能够持续提供 1 h（IESO，2024a；IESO，2024b）。华东电网备用辅助服务市场规则明确了市场主体资格、备用能力出清前校验和交易结算流程（华东能源监管局，2023）。这些规则表明，备用准入的共同结构是“响应时间—持续交付—事前能力校验”，但并未对可迁移智算任务给出统一的 MW/min、恢复时间或偏差比例。国家层面的《电力辅助服务市场基本规则》同样将技术要求、交易组织和考核细则交由具体市场规则事前发布（国家发展改革委和国家能源局，2025）。

上述规则及其对备用准入参数的规定整理如下：

| 规则名称                                                         | 激活时间                                                     | 响应速度                                                                                                                                                 | 持续时间                 | 恢复过程 | 其他参数或规定                                                                                                                                                                                                                                                   |
| ---------------------------------------------------------------- | ------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------ | -------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 《南方区域电力市场运营规则（试行）（征求意见稿）》               | —                                                           | —                                                                                                                                                       | —                       | —       | 第十四条将电力辅助服务定义为“发电侧并网主体、新型储能和能够响应电力调度指令的可调节负荷等通过市场化方式开展的系统有功平衡服务、无功平衡服务和事故应急恢复服务等交易活动”；第八十六条规定“备用辅助服务交易通过市场主体报量报价、边际出清的方式形成交易结果”。 |
| 张乔榆等对南方备用市场的设计                                     | 区分 10 min 和 30 min 备用产品。                             | 10 min 备用满足$R_{10,i,t}\le R_{10,i,t}^{\max}/T_{10,i,t}$；10 min 与 30 min 备用合计满足 $R_{10,i,t}+R_{30,i,t}\le R_{30,i,t}^{\max}/T_{30,i,t}$。 | —                       | —       | 文中对 PJM Tier2 资源的原文表述为“PJM 会核查机组提交的 Tier2 投标是否大于等于其 90% 的爬坡率（包括最大经济爬坡率在内）乘以 10 min 的数值”。                                                                                                                    |
| PJM 市场手册（PJM，2019）                                        | 在规定时间内兑现备用。                                       | 以可兑现的爬坡能力核定备用报价。                                                                                                                         | —                       | —       | —                                                                                                                                                                                                                                                               |
| IESO 官方备用市场说明及市场手册（IESO，2024a；IESO，2024b）      | 产品分为 10 min 和 30 min 两类，资源须在相应时间内提供能量。 | —                                                                                                                                                       | 备用应能够持续提供 1 h。 | —       | —                                                                                                                                                                                                                                                               |
| 华东电网备用辅助服务市场规则（华东能源监管局，2023）             | —                                                           | —                                                                                                                                                       | —                       | —       | 明确市场主体资格、备用能力出清前校验和交易结算流程。                                                                                                                                                                                                             |
| 《电力辅助服务市场基本规则》（国家发展改革委和国家能源局，2025） | —                                                           | —                                                                                                                                                       | —                       | —       | 技术要求、交易组织和考核细则交由具体市场规则事前发布。                                                                                                                                                                                                           |

这些规则表明，备用准入的共同结构是“响应时间—持续交付—事前能力校验”，但并未对可迁移智算任务给出统一的 MW/min、恢复时间或偏差比例。

因此，本文将下列数值明确为“有外部规则约束的研究设计参数”，而不是声称其为所有市场的强制值。激活时间上限取 30 min，对应 30 min 备用产品；最低平均响应速度取 $\rho^{\min}=0.50\,\mathrm{MW/min}$，其数值由本文算例的最小 15 MW 备用增量除以 30 min 响应窗口得到（$15/30=0.50$），并与上述市场采用爬升率约束的做法一致。最小持续交付时间取 $T^{\mathrm{dur},\min}=1$ h，直接对应 IESO 备用产品的 1 h 持续要求；最大恢复时间取 90 min，定义为 1 h 交付窗口外加 30 min 的回传、重启和基线复位裕度，用于防止同一路径在尚未恢复时被重复计入备用，属于针对任务迁移过程的保守工程参数。统一允许偏差比例由市场在出清和调用前明确，本文取 $\epsilon_{\mathrm{market}}=10\%$；该值与本文基线和执行因子误差量级相匹配，作为统一的事前交付考核带宽，实际市场应用时可直接替换为运营机构发布的考核值。算例中的产品在出清前均按上述门槛完成资格审查。

本文准入参数及其依据整理如下：

| 激活时间                              | 响应速度                                                                                                                             | 持续时间                                          | 恢复过程                                                                                                           | 其他参数                                                                                                                                                                                                                                                | 参考来源                                                                                                                                                                                                              |
| ------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 上限取 30 min，对应 30 min 备用产品。 | 最低平均响应速度取$\rho^{\min}=0.50\,\mathrm{MW/min}$，由本文算例的最小 15 MW 备用增量除以 30 min 响应窗口得到（$15/30=0.50$）。 | 最小持续交付时间取$T^{\mathrm{dur},\min}=1$ h。 | 最大恢复时间取 90 min，定义为 1 h 交付窗口外加 30 min 的回传、重启和基线复位裕度；恢复前同一路径不得重复计入备用。 | 统一允许偏差比例由市场在出清和调用前明确，本文取$\epsilon_{\mathrm{market}}=10\%$；该值与本文基线和执行因子误差量级相匹配，作为统一的事前交付考核带宽，实际市场应用时可直接替换为运营机构发布的考核值。算例中的产品在出清前均按上述门槛完成资格审查。 | 激活时间对应上述 30 min 备用产品；响应速度与上述市场采用爬升率约束的做法一致；持续时间直接对应 IESO 备用产品的 1 h 持续要求；恢复时间属于针对任务迁移过程的保守工程参数，用于防止同一路径在尚未恢复时被重复计入备用。 |

**（五）基线验证。** 基线处理速率由最近 $N_{\mathrm{ref}}$ 个相似日的同时段数据估计：

$$
p^{\mathrm{base}}_{i,t}=\frac{1}{N_{\mathrm{ref}}}\sum_{d=1}^{N_{\mathrm{ref}}}p_{i,t-d\Delta_{\mathrm{day}}}.\qquad (7i)
$$

功率基线由处理速率转换得到：

$$
P^{\mathrm{base}}_{i,t}=\sum_{u\in U_i}\alpha_{u,t}p^{\mathrm{base}}_{u,t}+\beta_{i,t}.\qquad (7j)
$$

调用后的实际交付量和偏差率为：

$$
R^{\mathrm{meas}}_{i,t}=P^{\mathrm{base}}_{i,t}-P^{\mathrm{meas}}_{i,t},\qquad
\delta_{i,t}=\frac{|R^{\mathrm{meas}}_{i,t}-\overline R(t)|}{\overline R(t)}.\qquad (7k)
$$

参与主体在进入市场前应完成基线登记和资格审查；基线验证模块用于调用后的交付核定，不用于出清前淘汰联合体。统一偏差比例 $\epsilon_{\mathrm{market}}$ 由市场规则预先规定，并在出清和调用前发布，作为统一的交付考核门槛。

为避免交付量超过当日可中断负荷，定义 $\eta_i\in[0,1]$ 为可中断负荷比例，计划交付量满足：

$$
0\le R^{\mathrm{plan}}_{i,t}\le\eta_iP^{\mathrm{base}}_{i,t}.\qquad (7l)
$$

令 $\gamma_{i,t}$ 为执行因子，$P^{\mathrm{true}}_{i,t}$ 为当日未调用备用时的真实基线功率，则：

$$
\begin{aligned}
R^{\mathrm{del}}_{i,t}&=\min\left\{R^{\mathrm{plan}}_{i,t}\gamma_{i,t},\ \eta_iP^{\mathrm{true}}_{i,t}\right\},\\
R^{\mathrm{short}}_{i,t}&=\max\left\{0,\ R^{\mathrm{plan}}_{i,t}\gamma_{i,t}-R^{\mathrm{del}}_{i,t}\right\},\\
P^{\mathrm{post}}_{i,t}&=P^{\mathrm{true}}_{i,t}-R^{\mathrm{del}}_{i,t}\ge0.
\end{aligned}
\qquad (7m)
$$

其中，$R^{\mathrm{short}}_{i,t}$ 作为交付不足进入偏差考核，不再使实际功率变成负值。考虑表计误差 $e^{\mathrm{meter}}_{i,t}$ 后，关口实测功率为：

$$
P^{\mathrm{meas}}_{i,t}=\max\left\{0,\ P^{\mathrm{post}}_{i,t}+e^{\mathrm{meter}}_{i,t}\right\}.\qquad (7n)
$$

统一允许偏差比例由市场规则在考核周期开始前预先给定：

$$
\epsilon_{\mathrm{market}}=\epsilon^{\mathrm{rule}},\qquad 0\le\epsilon^{\mathrm{rule}}\le1.\qquad (7o)
$$

其中，$\epsilon^{\mathrm{rule}}$ 是市场运营机构发布的统一考核门槛，所有参与联合体在同一考核周期内采用相同数值。偏差样本用于检验实际兑现率和计算结算扣减，不用于事后反推本周期的市场门槛。

对于超过允许偏差比例的尾部样本，本文在事后结算阶段采用比例扣减规则。定义结算系数：

$$
\phi_{m,t,r}=\begin{cases}
1, & \delta_{m,t,r}\le\epsilon_{\mathrm{market}},\\[2pt]
\displaystyle\frac{\epsilon_{\mathrm{market}}}{\delta_{m,t,r}},
& \delta_{m,t,r}>\epsilon_{\mathrm{market}}.
\end{cases}
\qquad (7p)
$$

其中，偏差率为零时取 $\phi_{m,t,r}=1$。申报容量为 $\overline R_{m,t,r}$、出清价格为 $\lambda_{\mathrm{clear}}(t)$ 时，结算容量和考核扣减金额分别为：

$$
R^{\mathrm{settle}}_{m,t,r}=\phi_{m,t,r}\overline R_{m,t,r},qquad
C^{\mathrm{pen}}_{m,t,r}=\lambda_{\mathrm{clear}}(t)\left(\overline R_{m,t,r}-R^{\mathrm{settle}}_{m,t,r}\right).
\qquad (7q)
$$

因此，未超过 $\epsilon_{\mathrm{market}}$ 的样本获得全额容量费；超过 $\epsilon_{\mathrm{market}}$ 的样本按 $\epsilon_{\mathrm{market}}/\delta_{m,t,r}$ 折算结算容量，差额作为考核扣减。该规则在事后结算阶段执行，具体参数可依据目标备用市场的考核细则确定。

## 跨区域机组---数据中心联合备用容量建模

本文提出的虚拟备用服务通过将区域 $i$ 中可中断智算任务迁移至区域 $j$，降低区域 $i$ 的用电负荷，并由区域 $j$ 的发电备用机组支持迁入后的新增负荷。可兑现迁移路径由式（7a）确定。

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
\sum_{v:(u,v)\in\mathcal E_t^{\mathrm{res}}}y_{u\to v,t}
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

在区域$i$数据中心集合${U_i}$，在区域$j$数据中心集合${V_j}$，提供可迁移任务量$\sum_{u \in {U_i}} \sum_{v \in {V_j}} {y_{u \to v,t}}$；在区域$j$数据中心接收来自区域$i$的迁移任务；提供带宽资源${\overline{B}_{uv}}$；负责数据迁移技术实施和服务质量保障；分享备用服务收益，承担迁移成本和运营成本。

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

为使市场申报容量不超过源端实际可中断负荷，设置源端柔性比例约束：

$$
R_{{\mathrm{DCO}},m}^{\max}(t)\le
\sum_{u\in U_i}\eta_u\alpha_{u,t}p_{u,t}^{\mathrm{base}},
\qquad 0\le\eta_u\le1.\qquad (20a)
$$

式（20a）在构建 DCO 供应曲线和市场出清之前执行，$\eta_u$ 根据数据中心的可中断负荷比例确定。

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
\quad \kappa_t\ [\mathrm{元/任务}]\qquad (22d)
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

如图
1所示，其中，N为可传输路径数；$\overline{y}_{{u_k}}^{{\mathrm{out}},k}\left( t \right) = {q_{{u_k},t}} - \sum_{n = 1}^{k - 1} y_{{u_n} \to {v_n},t}^n \cdot \mathbb{I}\left( {{u_n} = {u_k}} \right)$为数据中心${u_k}$在第$k$档剩余迁出能力；

$\overline{y}_{{v_k}}^{{\mathrm{in}},k}\left( t \right) = {\overline{p}_{{v_k}}} - {q_{{v_k},t}} - \sum_{n = 1}^{k - 1} y_{{u_n} \to {v_n},t}^n \cdot \mathbb{I}\left( {{v_n} = {v_k}} \right)$为数据中心${v_k}$在第$k$档剩余接收能力；

${\overline{y}_{{u_k} \to {v_k}}}$为传输途径$\left( {{u_k},{v_k}} \right)$带宽容量上限；$\mathbb{I}\left(  \cdot  \right)$为指示函数，满足条件时（第n档的迁入/迁出和第k档数据中心一致时候）为1，否则为0；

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

DCO与GO---j按式（26）确定的成本贡献比例$\phi _1^{m,k}$与$\phi _2^{m,k}$分摊第$k$档收益，即按各自边际成本贡献比例分配。该规则具有明确的合作博弈与电力市场经济学依据，并非任意约定。

首先，从成本分摊的合作博弈视角看，联合体内部可视为一个两人成本分摊博弈。任一成员单独参与区域$i$备用市场时只能按自身边际成本${\lambda _{{\mathrm{DCO}}}}\left( {{b_k},t} \right)$或${\lambda _{{\mathrm{GO - j}}}}\left( {{b_k},t} \right)$获得收益，只有联合投标才能形成被市场接纳的容量---价格曲线；因此第$k$档收益$R_{{\mathrm{revenue}}}^{m,k}\left( t \right)$是两方资源共同贡献的结果，需要在两方之间分摊。当联合体的联合成本函数对各成员贡献可分离、且关于容量规模一次齐次时，Aumann---Shapley（A---S）分摊值是在有效性（收益恰好分配完毕）、可加性、对称性与规模不变性等公理下唯一确定的成本分摊程序，其分摊结果为各成员按其边际成本贡献${\lambda _{{\mathrm{DCO}}}}\left( {{b_k},t} \right)r_m^k\left( t \right)$与${\lambda _{{\mathrm{GO - j}}}}\left( {{b_k},t} \right)r_m^k\left( t \right)$承担联合成本（Aumann 和 Shapley，1974；Billera 和 Heath，1982）。在此基础上，出清价格高于联合边际成本所形成的合作剩余$\left[ {{\lambda _{{\mathrm{clear}}}}\left( t \right) - {\lambda _{{\mathrm{DCO}}}}\left( {{b_k},t} \right) - {\lambda _{{\mathrm{GO - j}}}}\left( {{b_k},t} \right)} \right]r_m^k\left( t \right)$按同一权重分摊，等价于将总收益按成本贡献比例分配。Moulin（1987）对合作剩余分配进行了公理化分析，指出按各方贡献（权利要求）比例分配是满足对称性、尺度不变性与一致性等公理的自然比例规则。

其次，从博弈稳定性看，由于$\phi _1^{m,k},\phi _2^{m,k} \in \left[ {0,1} \right]$且$\phi _1^{m,k} + \phi _2^{m,k} = 1$，式（27）的分配满足整体理性（预算平衡）；只要出清价格不低于联合边际成本，各成员所得均不低于其自身成本贡献，满足个体理性，分配结果落入该合作博弈的核心，从而保证DCO与GO---j均有动机维持联合体。

最后，从电力市场定价实践看，按边际成本贡献比例分摊是成本归因（cost-causation）原则的直接体现，与边际定价下盈余/亏损的Aumann---Shapley再分摊方法一致，已被用于备用等辅助服务的成本分摊与定价（Ju 和 Zhang，2006）。与平均分配、按容量均分或按报价高低分配等其他机制相比，成本贡献比例分配将各方收益与其实际承担的成本责任直接挂钩，避免了成员间的交叉补贴，在成员成本差异较大时仍能保持个体理性与联盟稳定。综上，式（25）---（26）可视为Aumann---Shapley分摊值在联合体线性成本结构下的具体实现，其分配比例由各成员的边际成本贡献内生决定。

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

## 仿真场景设置

本节通过三个市场场景分析传统备用供应商与虚拟备用联合体的出清结果、成本和收益，并对调用后的交付偏差进行核定。

场景设置见表 1，主要参数范围见表 2，具体参数设置见附录 A。备用需求统一设为 100 MW，$\lambda_{\mathrm{profit}}^k(t)$ 统一取 0.5。算例中的虚拟备用产品事前已通过激活时间、响应速度、持续时间和恢复过程的资格审查，满足准入条件后参与市场出清。基线验证用于备用调用后的实际交付核定和偏差结算。

**表 1. 场景设置**

| 场景              | 设置                                                                    |
| ----------------- | ----------------------------------------------------------------------- |
| 场景1（基准场景） | 传统供应商 S1、S2 参与                                                  |
| 场景2             | CRVRC—1 和传统供应商 S1 参与                                           |
| 场景3             | CRVRC—1、CRVRC—2、CRVRC—3 和传统供应商 S1 参与；CRVRC—1 与场景2相同 |

**表 2. 主要参数范围**

| 参数                                                         |             范围 |
| ------------------------------------------------------------ | ---------------: |
| 传统备用机组单档容量$\Delta R_g^n$（MW）                   |           15–22 |
| 传统备用机组单档报价$\lambda_g^n$（元/MWh）                |           24–80 |
| 数据中心最大处理速率$\overline p_u$（任务/小时）           |  60,000–200,000 |
| 单位任务功耗系数$\alpha_u$（MW/(任务/小时)）               | 0.00040–0.00050 |
| 数据中心基线处理速率$p_{u,t}^{\mathrm{base}}$（任务/小时） |   40,000–60,000 |
| 可中断负荷比例$\eta_u$                                     |              1.0 |
| 迁移任务速率上限$\overline y_{u\to v}$（任务/小时）        |   50,000–80,000 |
| 迁移成本$C_{\mathrm{mig}}^{u,v}$（元/任务）                |   0.0015–0.0022 |
| 机会成本$C_{\mathrm{opp}}^{u,v}$（元/任务）                |   0.0047–0.0050 |
| 原模型风险成本系数（元/任务）                                |          0.00005 |

## 仿真分析

### 准入与交付考核结果

本文依次开展市场准入审查、市场出清和调用后交付核定。准入审查依据式（7a）—（7h）检验激活时间、响应速度、持续交付时间、恢复时间和不可重复申报约束；通过审查的资源进入市场出清，出清结果进一步用于调用后的交付考核。统一允许偏差比例 $\epsilon_{\mathrm{market}}=10\%$ 作为调用后的交付评价标准。

为刻画基线估计、任务到达、执行过程和计量环节的不确定性，本文对调用后的交付过程采用参数化蒙特卡洛方法。核定对象包括场景 2 的 CRVRC—1 以及场景 3 的 CRVRC—1、CRVRC—2 和 CRVRC—3；每个对象包含 24 个时段和 200 次独立重复，共得到 $4\times24\times200=19{,}200$ 条核定样本。在每次重复中，首先以归一化的 24 小时日内负荷曲线为共同形状，生成 12 个参考日序列，并根据工作日、气温和任务到达量筛选相似日，以筛选结果的同时段均值计算基线；随后生成当日未调用备用时的反事实功率、执行因子和表计误差。由此获得各联合体实际交付偏差的经验分布，并计算合格率、结算比例、扣减金额及相关风险统计量。每个对象平均保留 8.6 个相似日，200 次重复分别使用独立随机数种子。

准入门槛与算例诊断值分开处理。市场事前设定的最低平均响应速度为 0.50 MW/min，最小持续交付时间为 1 h，最大恢复时间为 90 min；这些门槛在出清前用于资格审查。根据各联合体的中标容量和 30 min 响应窗口折算，场景 2 的 CRVRC—1 以及场景 3 的 CRVRC—1、CRVRC—2 和 CRVRC—3 的平均响应速率分别为 1.473、1.473、1.193 和 0.667 MW/min。若假定中标备用容量在调用结束后沿线性轨迹于 60 min 内恢复至基线，则四个对象对应的平均恢复功率变化率分别为 0.737、0.737、0.597 和 0.333 MW/min（对应中标容量 44.20、44.20、35.80 和 20.00 MW 除以 60 min）。该计算用于描述算例的恢复过程，不作为事前准入指标；准入审查仅检验恢复时间不超过 90 min 以及恢复完成前同一路径不得重复申报。

| 随机量         | 参数化分布或变换                                                        | 算例参数                        |
| -------------- | ----------------------------------------------------------------------- | ------------------------------- |
| 参考日整体偏差 | $z_d^{\mathrm{day}}\sim\mathcal N(0,\sigma_{\mathrm{day}}^2)$         | $\sigma_{\mathrm{day}}=3\%$   |
| 参考日时段扰动 | $z_{d,t}\sim\mathcal N(0,\sigma_{\mathrm{noise}}^2)$                  | $\sigma_{\mathrm{noise}}=2\%$ |
| 当日整体偏差   | $z^{\mathrm{today}}\sim\mathcal N(0,\sigma_{\mathrm{today}}^2)$       | $\sigma_{\mathrm{today}}=3\%$ |
| 当日时段扰动   | $z_t^{\mathrm{today}}\sim\mathcal N(0,\sigma_{\mathrm{noise}}^2)$     | $\sigma_{\mathrm{noise}}=2\%$ |
| 执行因子       | $g_t=\operatorname{clip}[\mathcal N(0.98,0.03^2),0.85,1.05]$          | 均值 0.98，标准差 0.03          |
| 关口表计误差   | $e_t^{\mathrm{meter}}\sim\mathcal N(0,(0.002P_t^{\mathrm{shape}})^2)$ | 量程的 0.2\%                    |

本文按照市场事前发布的考核口径，将统一允许偏差比例设为 $\epsilon_{\mathrm{market}}=10\%$，并在本考核周期内保持不变。各蒙特卡洛样本按照该统一门槛进行交付合格性判定：

$$
I_{m,t,r}=\mathbb{I}\left(\delta_{m,t,r}\le\epsilon_{\mathrm{market}}\right),\qquad
\widehat{\pi}_{m}=\frac{1}{N_m}\sum_{t,r}I_{m,t,r},
$$

其中 $I_{m,t,r}$ 表示样本是否合格，$\widehat{\pi}_{m}$ 为联合体 $m$ 的样本合格率。95% 分位数用于描述交付偏差的分布特征和不同联合体的交付稳定性。四个核定对象的 95% 偏差分位数分别为 10.61%、10.05%、11.79% 和 17.57%，对应的样本合格率分别为 93.5%、94.8%、90.6% 和 72.9%。

计划交付量超过当日可中断负荷的部分计为交付短缺，共有 3,045 条样本出现短缺，最大短缺量为 7.51 MW。按式（7p）—（7q）计算的预期日扣减金额，场景 2 的 CRVRC—1 为 599.15 元，场景 3 的 CRVRC—1、CRVRC—2 和 CRVRC—3 分别为 358.88 元、651.35 元和 1525.32 元。

市场出清收益按 1 h 结算间隔计，因而将上述预期日扣减金额除以 24，得到单个结算时段的扣减额。该扣减额在场景 2 和场景 3 的联合体收益中予以扣除。

### 场景1：基准场景市场出清结果

![图 4：传统备用供应曲线](Figures/figure-4.png)

![图 5：场景1市场出清结果](Figures/figure-5.png)

![图 6：场景1成本与收益分析](Figures/figure-6.png)

如图4---图6，出清价格为68元/MWh，S1的G1---1、G1---2分别中标40MW和35MW（合计75%），S2的G2---1中标25MW（合计25%），供应商收益总和为6800元，
S1收益为5100元，S2收益为1700元，供应商总成本为5640元（这里及后续成本都是指成本报价），S1成本为4060元（合计72.8%），S2成本为1580元（合计27.2%）。该场景作为基准，用于对比引入虚拟备用服务后效果。

### 场景2：单个联合体虚拟备用服务市场出清结果

![图 7：场景2市场总供应曲线](Figures/figure-7.png)

![图 8：场景2市场出清结果](Figures/figure-8.png)

如图7
所示，备用需求100MW时，出清价格58.00元/MWh，CRVRC-1全部中标44.20MW，S1中标55.80MW，形成出CRVRC-1优先出清、S1补足剩余需求的情况。

如图8所示，服务总成本为4661.60元，CRVRC-1与S1分别承担1745.2元与2916.4元。CRVRC-1的市场毛收益为2563.60元，扣除基线偏差结算折算到单个结算时段的24.96元后，净收益为2538.64元；按原成本贡献比例分配，DCO和GO的净收益分别为863.69元和1674.95元。S1不涉及虚拟备用交付考核，收益仍为3236.40元。

### 场景3：多联合体虚拟备用服务市场出清结果

![图 9：场景3市场总供应曲线](Figures/figure-9.png)

![图 10：场景3市场出清结果](Figures/figure-10.png)

如图9所示，当备用需求为100MW时，出清价为43.01元/MWh，其中CRVRC-1全额中标44.20MW，CRVRC-2中标35.80MW，CRVRC-3中标20.00MW，S1未中标。与场景二的出清价58元/MWh相比，多联合体竞争使出清价下降14.99元/MWh，降幅为25.8%。

如图10所示，CRVRC-1、CRVRC-2 和 CRVRC-3 的市场毛收益分别为1901.07元、1539.78元和860.21元。扣除基线偏差结算折算到单个结算时段的14.95元、27.14元和63.56元后，净收益分别为1886.12元、1512.64元和796.66元；按原成本贡献比例分配，三者的DCO/GO净收益分别为641.69/1244.43元、492.49/1020.15元和262.70/533.96元。系统总成本为4094.23元，较场景二降低12.2%。扣除偏差结算后，CRVRC-1、CRVRC-2和CRVRC-3的净利润分别为140.92元、8.13元和-54.96元，联合体竞争对边际利润的压缩更加明显，而S1报价过高仍未中标。

# 结论与展望

本文提出由主要执行可检查点训练、批量推理、基因检测、渲染等任务的智算中心提供跨区域虚拟备用服务。扩展模型将任务速率及 GB 级数据量与处理能力、物理带宽、调度周期、队列状态、迁移完成时间和共同截止时间相联系，并通过样本 CVaR 将截止时未完成任务映射为货币风险成本。

在其他条件固定时，队列、传输和截止约束会缩小空间迁移可行域；当链路和响应窗口充足时，容量影响较小，窗口过短时则可能减少可用备用容量。CVaR 风险成本会反映任务截止违约风险并影响联合体报价。后续研究还应进一步纳入潮流、输电阻塞以及更丰富的通信和运行不确定性参数。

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

## 缩略语

| 缩略语 | 含义                 |
| ------ | -------------------- |
| CRVRC  | 跨区域虚拟备用联合体 |
| CVaR   | 条件风险价值         |
| DCO    | 数据中心运营商       |
| GO     | 发电运营商           |
| IDC    | 互联网数据中心       |

# 附录 A：仿真参数

**表 A1：场景1中供应商S1的参数。**

| 机组  | 档位 | $\boldsymbol{\Delta R_g^n}$ (MW) | $\boldsymbol{\lambda_g^n}$ (元/MWh) |
| ----- | ---- | ---------------------------------- | ------------------------------------- |
| G1--1 | 1    | 15                                 | 48                                    |
| G1--1 | 2    | 15                                 | 52                                    |
| G1--1 | 3    | 10                                 | 58                                    |
| G1--2 | 1    | 20                                 | 54                                    |
| G1--2 | 2    | 15                                 | 60                                    |

**表 A2：场景1中供应商S2的参数。**

| 机组  | 档位 | $\boldsymbol{\Delta R_g^n}$ (MW) | $\boldsymbol{\lambda_g^n}$ (元/MWh) |
| ----- | ---- | ---------------------------------- | ------------------------------------- |
| G2--1 | 1    | 20                                 | 62                                    |
| G2--1 | 2    | 20                                 | 68                                    |
| G2--1 | 3    | 15                                 | 75                                    |
| G2--2 | 1    | 15                                 | 72                                    |
| G2--2 | 2    | 20                                 | 80                                    |

**表 A3：场景2中数据中心运营商DCO—1的参数。**

| 数据中心 | 区域  | $\boldsymbol{\bar{p}_u}$（任务/小时） | $\boldsymbol{\alpha_u}$（MW/(任务/小时)） | $\boldsymbol{p_{u,t}^{\mathrm{base}}}$（任务/小时） |
| -------- | ----- | --------------------------------------- | ------------------------------------------- | ----------------------------------------------------- |
| $u_1$  | $i$ | 200000                                  | 0.00050                                     | 50000                                                 |
| $u_2$  | $i$ | 150000                                  | 0.00048                                     | 40000                                                 |
| $v_1$  | $j$ | 180000                                  | 0.00040                                     | 60000                                                 |
| $v_2$  | $j$ | 200000                                  | 0.00045                                     | 50000                                                 |

**表 A4：场景2中DCO—1的传输路径参数。**

| 路径          | $\boldsymbol{\bar{y}_{u\to v}}$ (任务/小时) | $\boldsymbol{C_{\mathrm{mig}}^{u,v}}$ (元/任务) | $\boldsymbol{C_{\mathrm{opp}}^{u,v}}$ (元/任务) | $\boldsymbol{C_{\mathrm{risk},legacy}^{u,v}}$ (元/任务) |
| ------------- | --------------------------------------------- | ------------------------------------------------- | ------------------------------------------------- | --------------------------------------------------------- |
| $(u_1,v_1)$ | 80000                                         | 0.0015                                            | 0.0050                                            | 0.00005                                                   |
| $(u_1,v_2)$ | 60000                                         | 0.0018                                            | 0.0050                                            | 0.00005                                                   |
| $(u_2,v_1)$ | 70000                                         | 0.0016                                            | 0.0048                                            | 0.00005                                                   |
| $(u_2,v_2)$ | 50000                                         | 0.0020                                            | 0.0048                                            | 0.00005                                                   |

**表 A5：场景2中备用机组运营商GO—j—1的参数。**

| 机组    | 档位 | $\boldsymbol{\Delta R_g^n}$ (MW) | $\boldsymbol{\lambda_g^n}$ (元/MWh) |
| ------- | ---- | ---------------------------------- | ------------------------------------- |
| $g_1$ | 1    | 15                                 | 24                                    |
| $g_1$ | 2    | 15                                 | 28                                    |
| $g_1$ | 3    | 10                                 | 32                                    |
| $g_2$ | 1    | 20                                 | 26                                    |
| $g_2$ | 2    | 15                                 | 30                                    |

**表 A6：场景2中供应商S1的参数。**

| 机组  | 档位 | $\boldsymbol{\Delta R_g^n}$ (MW) | $\boldsymbol{\lambda_g^n}$ (元/MWh) |
| ----- | ---- | ---------------------------------- | ------------------------------------- |
| G1--1 | 1    | 15                                 | 48                                    |
| G1--1 | 2    | 15                                 | 52                                    |
| G1--1 | 3    | 10                                 | 58                                    |
| G1--2 | 1    | 20                                 | 54                                    |
| G1--2 | 2    | 15                                 | 60                                    |

**表 A7：场景3中数据中心运营商DCO—2的参数。**

| 数据中心 | 区域  | $\boldsymbol{\bar{p}_u}$ (任务/小时) | $\boldsymbol{\alpha_u}$ (MW/(任务/小时)) | $\boldsymbol{p_{u,t}^{\mathrm{base}}}$ (任务/小时) |
| -------- | ----- | -------------------------------------- | ------------------------------------------ | ---------------------------------------------------- |
| $u_3$  | $i$ | 180000                                 | 0.00047                                    | 45000                                                |
| $u_4$  | $i$ | 160000                                 | 0.00050                                    | 50000                                                |
| $v_3$  | $j$ | 200000                                 | 0.00042                                    | 55000                                                |
| $v_4$  | $j$ | 190000                                 | 0.00048                                    | 60000                                                |

**表 A8：场景3中DCO—2的传输路径参数。**

| 路径          | $\boldsymbol{\bar{y}_{u\to v}}$ (任务/小时) | $\boldsymbol{C_{\mathrm{mig}}^{u,v}}$ (元/任务) | $\boldsymbol{C_{\mathrm{opp}}^{u,v}}$ (元/任务) | $\boldsymbol{C_{\mathrm{risk},legacy}^{u,v}}$ (元/任务) |
| ------------- | --------------------------------------------- | ------------------------------------------------- | ------------------------------------------------- | --------------------------------------------------------- |
| $(u_3,v_3)$ | 75000                                         | 0.0016                                            | 0.0047                                            | 0.00005                                                   |
| $(u_3,v_4)$ | 65000                                         | 0.0019                                            | 0.0047                                            | 0.00005                                                   |
| $(u_4,v_3)$ | 70000                                         | 0.0017                                            | 0.0050                                            | 0.00005                                                   |
| $(u_4,v_4)$ | 60000                                         | 0.0021                                            | 0.0050                                            | 0.00005                                                   |

**表 A9：场景3中GO—j—2的参数。**

| 机组    | 档位 | $\boldsymbol{\Delta R_g^n}$ (MW) | $\boldsymbol{\lambda_g^n}$ (元/MWh) |
| ------- | ---- | ---------------------------------- | ------------------------------------- |
| $g_3$ | 1    | 18                                 | 27                                    |
| $g_3$ | 2    | 18                                 | 31                                    |
| $g_3$ | 3    | 14                                 | 36                                    |
| $g_4$ | 1    | 22                                 | 29                                    |
| $g_4$ | 2    | 18                                 | 34                                    |

**表 A10：场景3中数据中心运营商DCO—3的参数。**

| 数据中心 | 区域  | $\boldsymbol{\bar{p}_u}$ (任务/小时) | $\boldsymbol{\alpha_u}$ (MW/(任务/小时)) | $\boldsymbol{p_{u,t}^{\mathrm{base}}}$ (任务/小时) |
| -------- | ----- | -------------------------------------- | ------------------------------------------ | ---------------------------------------------------- |
| $u_5$  | $i$ | 190000                                 | 0.00046                                    | 48000                                                |
| $u_6$  | $i$ | 170000                                 | 0.00049                                    | 42000                                                |
| $v_5$  | $j$ | 185000                                 | 0.00046                                    | 58000                                                |
| $v_6$  | $j$ | 195000                                 | 0.00044                                    | 52000                                                |

**表 A11：场景3中DCO—3的传输路径参数。**

| 路径          | $\boldsymbol{\bar{y}_{u\to v}}$ (任务/小时) | $\boldsymbol{C_{\mathrm{mig}}^{u,v}}$ (元/任务) | $\boldsymbol{C_{\mathrm{opp}}^{u,v}}$ (元/任务) | $\boldsymbol{C_{\mathrm{risk},legacy}^{u,v}}$ (元/任务) |
| ------------- | --------------------------------------------- | ------------------------------------------------- | ------------------------------------------------- | --------------------------------------------------------- |
| $(u_5,v_5)$ | 78000                                         | 0.0017                                            | 0.0046                                            | 0.00005                                                   |
| $(u_5,v_6)$ | 68000                                         | 0.0020                                            | 0.0046                                            | 0.00005                                                   |
| $(u_6,v_5)$ | 72000                                         | 0.0018                                            | 0.0049                                            | 0.00005                                                   |
| $(u_6,v_6)$ | 62000                                         | 0.0022                                            | 0.0049                                            | 0.00005                                                   |

**表 A12：场景3中GO—j—3的参数。**

| 机组    | 档位 | $\boldsymbol{\Delta R_g^n}$ (MW) | $\boldsymbol{\lambda_g^n}$ (元/MWh) |
| ------- | ---- | ---------------------------------- | ------------------------------------- |
| $g_5$ | 1    | 20                                 | 28                                    |
| $g_5$ | 2    | 18                                 | 33                                    |
| $g_6$ | 1    | 16                                 | 30                                    |
| $g_6$ | 2    | 16                                 | 35                                    |
| $g_6$ | 3    | 12                                 | 40                                    |
| $g_7$ | 1    | 22                                 | 32                                    |
| $g_7$ | 2    | 20                                 | 38                                    |

**表 A13：场景3中传统备用供应商S1的参数。**

| 机组  | 档位 | $\boldsymbol{\Delta R_g^n}$ (MW) | $\boldsymbol{\lambda_g^n}$ (元/MWh) |
| ----- | ---- | ---------------------------------- | ------------------------------------- |
| G1--1 | 1    | 15                                 | 48                                    |
| G1--1 | 2    | 15                                 | 52                                    |
| G1--1 | 3    | 10                                 | 58                                    |
| G1--2 | 1    | 20                                 | 54                                    |
| G1--2 | 2    | 15                                 | 60                                    |
| G1--3 | 1    | 18                                 | 62                                    |
| G1--3 | 2    | 17                                 | 68                                    |
| G1--3 | 3    | 15                                 | 75                                    |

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
- 张乔榆、张兰、肖云鹏、戴晓娟、赖晓文. 2020. “南方（以广东起步）电力备用市场设计.” *中国电力* 53 (9): 27--36.
- 刘起兴. 2023. 《南方区域电力市场运营规则（试行）（征求意见稿）》.
- Independent Electricity System Operator (IESO). 2024a. “Operating Reserve Markets.” https://www.ieso.ca/en/sector-participants/market-operations/markets-and-related-programs/operating-reserve-markets (accessed September 30, 2026).
- Independent Electricity System Operator (IESO). 2024b. *Market Manual 4: Market Operations, Part 4.2: Submission of Dispatch Data in the Real-Time Energy Market*. https://ieso.ca/-/media/Files/IESO/Document-Library/Market-Rules-and-Manuals-Library/market-manuals/market-operations/mo-dispatchdatartm.ashx (accessed September 30, 2026).
- PJM Interconnection. 2019. *PJM Manual 11: Energy & Ancillary Services Market Operations*, Revision 101. https://learn.pjm.com/-/media/DotCom/documents/manuals/archive/m11/m11v101-energy-and-ancillary-services-market-operations-01-09-2019.ashx (accessed September 30, 2026).
- 国家能源局华东监管局. 2023. 《华东电网备用辅助服务市场运营规则（试行）》. https://hdj.nea.gov.cn/CMSSITES/hddjwucm/news/newsFile/2023/12/1.0/QAJF0MFRKNZOU4P508XGV96IBNG4JTMZ.pdf (accessed September 30, 2026).
- 国家发展改革委、国家能源局. 2025. 《电力辅助服务市场基本规则》. https://www.gov.cn/gongbao/2025/issue_12046/202505/content_7023967.html (accessed September 30, 2026).
- Aumann, Robert J., and Lloyd S. Shapley. 1974. *Values of Non-Atomic Games*. Princeton, NJ: Princeton University Press.
- Billera, Louis J., and David C. Heath. 1982. "Allocation of Shared Costs: A Set of Axioms Yielding a Unique Procedure." *Mathematics of Operations Research* 7 (1): 32--39.
- Moulin, Hervé. 1987. "Equal or Proportional Division of a Surplus, and Other Methods." *International Journal of Game Theory* 16 (3): 161--86.
- Ju, Ge, and Lizi Zhang. 2006. "A Study of Reserve Aumann-Shapley Pricing Mechanism in a Competitive Electricity Market." In *2006 International Conference on Power System Technology*, 1--4. IEEE.
