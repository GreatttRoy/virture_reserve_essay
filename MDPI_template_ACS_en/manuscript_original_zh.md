# 基于数据中心空间可转移负荷的虚拟备用服务设计（原稿中文版）

**作者：**左婧、卢嘉铭、冯浩洋、王清玲、王一波、杜文娇、曾镇扬、杨平

**作者单位：**（1）广东电网有限责任公司管理科学研究院，广东广州 510220；（2）华南理工大学，广东广州 510641。

**通讯作者：**卢嘉铭（202511083602@mail.scut.edu.cn）；杨平（eppyang@scut.edu.cn）。

**摘要：**随着可再生能源渗透率不断提高，跨区域备用共享面临输电阻塞和备用采购成本较高等问题。本文提出一种基于数据中心空间可转移负荷的虚拟备用服务框架。首先，建立数据中心迁移能力评估模型和跨区域机组—数据中心联合备用容量优化模型，以刻画虚拟备用供给中的多重约束机理。其次，设计跨区域虚拟备用联合体（CRVRC）机制，采用联合报量报价和阶梯定价，并通过曲线合并与按档分配协调数据中心运营商和发电运营商的备用采购。最后，构建三个代表性算例。结果表明，所提方法可整合地理位置分散的低成本备用资源，降低备用采购成本，并通过协调数据中心任务迁移为高成本区域提供支持。

**关键词：**虚拟备用服务；数据中心；空间可转移负荷；联合定价机制；算力—电力协同；市场出清

**中图分类号：**TM73；F123.9　**文献标志码：**A

# 1 引言

随着可再生能源大规模并网，电力系统备用容量需求显著增加，跨区域备用资源优化配置成为保障系统安全经济运行的重要问题。现有研究主要围绕备用需求评估、区域备用共享及多能协同调度展开。相关研究（Dong 等，2017；Holttinen 等，2012；Li 等，2025；Cai 等，2023a；Cai 等，2023b）分别从动态备用配置和区域联合优化等角度提升了备用资源配置效率，但研究对象主要集中于供给侧灵活资源，尚未充分挖掘需求侧可调节负荷的跨区域备用潜力。

相比传统可调节负荷，数据中心负荷具有高功率密度、时空可转移性强等特点，可通过算力任务迁移改变区域间电力需求分布，形成跨区域虚拟备用资源，为缓解输电阻塞、提高备用资源利用效率提供了新的途径。因此，数据中心被认为是新型电力系统的重要需求侧灵活资源，其参与备用优化与市场出清亟需建立能够反映时空迁移特性的负荷模型及协同调度机制。

针对数据中心负荷建模问题，相关研究（Zhang 等，2024；Yang 等，2021；Lindberg 等，2022）分别从负载分配优化、跨区域迁移、碳导向调节等方面开展研究，验证了数据中心参与电网优化运行的可行性。

在调度优化与市场机制方面，相关研究（Wu 等，2023；Yang 等，2024；Wan 等，2023）进一步研究了数据中心参与电网运行的激励分配、算电协同及碳导向需求响应等机制。然而，现有研究主要聚焦需求响应、能耗优化及碳减排，对数据中心空间可转移负荷参与跨区域备用服务的联合建模、联合报量报价及市场出清机制研究仍显不足，尤其缺乏数据中心与备用机组联合形成虚拟备用资源的申报与交易框架。

本文针对上述问题，提出基于数据中心空间可转移负荷的虚拟备用服务设计。主要贡献包括：1)数据中心迁移能力与约束模型构建；2)
火电-数据中心联合虚拟备用服务设计，
构建考虑多数据中心-火电机组联合报价模型。

# 2 适配虚拟备用服务的数据中心负荷建模

## 2.1 迁移能力与约束建模

数据中心负荷的时空转移特性是虚拟备用服务的基础,根据时间延迟敏感性，可将负荷划分为在线负载与离线负载两类。在线负载时间弹性低，参与虚拟备用的潜力有限；离线负载具有较强时间灵活性，其中计算密集型任务迁移成本较低、时空弹性较高，是虚拟备用的主要资源。

本文以可空间迁移的计算密集型任务为研究对象，将任务迁移量建模为决策变量，并以单位服务器处理能力表征任务处理能力，构建任务迁移与数据中心功耗模型。在考虑调度周期$t = 1,2, \ldots ,T$，数据中心负荷迁移受到以下主要约束：

$$
s \cdot {y_{u \to v,t}} \le {\overline{B}_{uv}},\forall \left( {u,v} \right) \in B_{{\mathrm{IDC}}}^{ij}\qquad (1)
$$

$$
{P_{IDC,i,t}} = \sum_{u \in {U_i}} {\alpha _{u,t}}{q_{u,t}} + {\beta _{u,t}},\forall i \in IDC\qquad (2)
$$

$$
{p_{u,t}} = {q_{u,t}} + \sum_{v:{\mathrm{ }}\left( {v,u} \right) \in \mathcal{E}} {y_{v \to u,t}} - \sum_{v:{\mathrm{ }}\left( {u,v} \right) \in \mathcal{E}} {y_{u \to v,t}}\qquad (3)
$$

$$
{p_{u,t}} \le {\overline{p}_u},\forall u \in U,t \in T\qquad (4)
$$

$$
{p_{u,t}} \ge 0,\forall u \in {U_{}},t \in T\qquad (5)
$$

其中，为单位任务量占用的带宽，${\overline{B}_{uv}}$为数据中心和之间的带宽上限，
$B_{{\mathrm{IDC}}}^{ij}$为区域$i$和区域$j$之间存在通信连接的数据中心对集合，${P_{IDC,i,t}}$为节点$i$的数据中心在时刻$t$的功耗，
${\alpha _{u,t}}$和${\beta _{u,t}}$为功耗系数，${U_i}$为节点$i$下的数据中心集合，${q_{u,t}}$、${p_{u,t}}$分别为数据中心$u$在$t$时段处到达、处理的任务量，${\overline{p}_u}$为数据中心$u$的最大处理任务量，
${y_{v \to u,t}}$为数据中心$v$迁移至数据中心$u$的任务量，
${y_{u \to v,t}}$表示数据中心$u$迁移至数据中心$v$的任务量。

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

本文提出的虚拟备用服务是通过将区域$i$的数据中心负荷迁移至区域$j$，以减少区域$i$的负荷，同时利用区域$j$的发电备用机组为迁入区域$j$的负荷提供备用，从而实现对区域$i$提供跨区域虚拟备用支撑，而上述过程中区域$i$可释放的负荷即为区域$i$获得的虚拟备用容量，建立以下约束：

$$
R_{{\mathrm{release}}}^{i,u}\left( t \right) = {\alpha _{u,t}} \cdot {y_{u \to v,t}}\qquad (8)
$$

$$
R_{{\mathrm{release}}}^i\left( t \right) = \sum_{\left( {u,v} \right) \in B_{{\mathrm{IDC}}}^{ij}} {\alpha _{u,t}} \cdot {y_{u \to v,t}}\qquad (9)
$$

$$
R_{\mathrm{consume}}^{j,v}(t)
= \alpha_{v,t}\sum_{\substack{u\in U_i\\(u,v)\in B_{\mathrm{IDC}}^{ij}}}y_{u\to v,t}
\qquad (10)
$$

$$
R_{\mathrm{consume}}^j(t)
= \sum_{v\in V_j}\alpha_{v,t}
  \sum_{\substack{u\in U_i\\(u,v)\in B_{\mathrm{IDC}}^{ij}}}y_{u\to v,t}
\qquad (11)
$$

$$
R_{{\mathrm{consume}}}^j\left( t \right) \le \sum_{g \in {G_j}} R_{g,t}^{{\mathrm{gen}}}\qquad (12)
$$

$$
s \cdot {y_{u \to v,t}} \le {\overline{B}_{uv}},\forall \left( {u,v} \right) \in B_{{\mathrm{IDC}}}^{ij}\qquad (13)
$$

其中，$R_{{\mathrm{release}}}^{i,u}\left( t \right)$、$R_{{\mathrm{release}}}^i\left( t \right)$分别为区域$i$数据中心$u$、全部数据中心在时刻$t$可释放负荷，
$R_{{\mathrm{consume}}}^{j,v}\left( t \right)$、$R_{{\mathrm{consume}}}^j\left( t \right)$分别为区域$j$数据中心$v$、全部数据中心在时刻$t$因接收迁移任务而增加的电力消耗，${\alpha _{v,t}}$为数据中心$v$单位任务量功耗系数，区域$j$备用机组集合为${G_j}$，$R_{g,t}^{{\mathrm{gen}}}$为机组$g$可用备用容量，${\overline{B}_{uv}}$为数据中心和之间带宽上限

综合考虑上述约束，构建跨区域虚拟备用服务的最大备用容量优化模型：

$$
\mathop {{\mathrm{max}}}\limits_{{y_{u \to v,t}}} R_{{\mathrm{virtual}}}^{i \leftarrow j}\left( t \right) = \sum_{\left( {u,v} \right) \in B_{{\mathrm{IDC}}}^{ij}} {\alpha _{u,t}} \cdot {y_{u \to v,t}}\qquad (14)
$$

约束条件：

$$
s \cdot {y_{u \to v,t}} \le {\overline{B}_{uv}},\forall \left( {u,v} \right) \in B_{{\mathrm{IDC}}}^{ij}\qquad (15)
$$

$$
\sum_{\substack{u\in U_i\\(u,v)\in B_{\mathrm{IDC}}^{ij}}}y_{u\to v,t}
\le \overline{p}_v-q_{v,t},\quad \forall v\in V_j
\qquad (16)
$$

$$
\sum_{\left( {u,v} \right) \in B_{{\mathrm{IDC}}}^{ij}} {\alpha _{v,t}} \cdot {y_{u \to v,t}} \le \sum_{g \in {G_j}} R_{g,t}^{{\mathrm{gen}}}\qquad (17)
$$

$$
\sum_{\substack{v\in V_j\\(u,v)\in B_{\mathrm{IDC}}^{ij}}}y_{u\to v,t}
\le q_{u,t},\quad \forall u\in U_i
\qquad (18)
$$

$$
{y_{u \to v,t}} \ge 0,\forall \left( {u,v} \right) \in B_{{\mathrm{IDC}}}^{ij}\qquad (19)
$$

其中，$R_{{\mathrm{virtual}}}^{i \leftarrow j}\left( t \right)$为区域$i$从区域$j$获得的虚拟备用容量；${q_{v,t}}$为数据中心$u$在$t$时段处到达的任务量。

# 3 基于数据中心空间可转移负荷的虚拟备用服务设计

## 3.1 产品设计

本文提出一种跨区域虚拟备用联合体（Cross---Regional Virtual Reserve
Consortium, CRVRC）商业模式，通过联合报量报价机制参与备用市场。

### 3.1.1 跨区域虚拟备用联合体组织架构

CRVRC由数据中心运营商（DCO）和区域$j$备用机组运营商（GO---j）组成，数据中心运营商在区域$i$和区域$j$均拥有数据中心设施。联合体内部通过合约明确各方权责：

1）DCO：

在区域$i$数据中心集合${U_i}$，在区域$j$数据中心集合${V_j}$，提供可迁移任务量$\sum_{u \in {U_i}} \sum_{v \in {V_j}} {y_{u \to v,t}}$；在区域$j$数据中心接收来自区域$i$的迁移任务；提供带宽资源${\overline{B}_{uv}}$；负责数据迁移技术实施和服务质量保障；分享备用服务收益，承担迁移成本和运营成本。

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

跨区域虚拟备用服务总成本由数据中心迁移成本、机会成本、风险成本和备用机组成本组成：

$$
{C_{{\mathrm{total}}}}\left( t \right) = {C_{{\mathrm{mig}}}}\left( t \right) + {C_{{\mathrm{opp}}}}\left( t \right) + {C_{{\mathrm{risk}}}}\left( t \right) + {C_{{\mathrm{gen}}}}\left( t \right)\qquad (22)
$$

其中,
${C_{{\mathrm{mig}}}}\left( t \right)$为迁移成本，包括迁移动作成本和能源成本；$C_{{\mathrm{opp}}}^{}\left( t \right)$为机会成本，为参与电力辅助服务的机会成本；${C_{{\mathrm{risk}}}}\left( t \right)$为风险成本，为迁移可能产生服务质量降级成本；${C_{{\mathrm{gen}}}}\left( t \right)$为备用机组成本，为CRVRC向备用机组购买备用服务需要支付的成本。

## 4.2 数据中心---备用机组联合定价模型

考虑到虚拟备用服务的可靠性随容量增加而下降，各运营商采用阶梯定价策略。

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

场景设置见表 1，主要参数范围见表
2，具体参数设置见附录1，备用需求统一设置为100MW，$\lambda _{{\mathrm{profit}}}^k\left( t \right)$统一取0.5。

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
| 单位任务功耗系数 $\alpha_u$（MW/任务） | 0.00040–0.00050 |
| 数据中心任务到达速率 $q_{u,t}$（任务/小时） | 40,000–60,000 |
| 迁移任务速率上限 $\overline y_{u\to v}$（任务/小时） | 50,000–80,000 |
| 迁移成本 $C_{\mathrm{mig}}^{u,v}$（元/任务） | 0.0015–0.0022 |
| 机会成本 $C_{\mathrm{opp}}^{u,v}$（元/任务） | 0.0047–0.0050 |
| 原模型风险成本系数 $C_{\mathrm{risk}}^{u,v}$（元/任务） | 0.00005 |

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

本文提出了一种基于数据中心空间可转移负荷的跨区域虚拟备用服务方法，构建了考虑带宽、功率及任务处理约束的数据中心迁移模型，实现了跨区域可迁移负荷的定量刻画，并在此基础上设计了数据中心与备用机组协同的虚拟备用联合体（CRVRC）市场机制，通过联合报量报价与阶梯定价实现备用资源的统一出清。

仿真结果表明，该方法能够有效降低系统备用成本，并在多主体竞争环境下提升市场出清效率，同时保障参与主体的基本收益。

未来工作将重点考虑电网潮流与输电阻塞约束的引入，以及数据中心备用可靠性与任务不确定性的建模，以进一步提升模型的工程适用性与鲁棒性。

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
| 数据中心 | 区域 | $\boldsymbol{\bar{p}_u}$ (任务/小时) | $\boldsymbol{\alpha_u}$ (MW/任务) | $\boldsymbol{q_{u,t}}$ (任务/小时) |
|---|---|---|---|---|
| $u_1$ | $i$ | 200000 | 0.00050 | 50000 |
| $u_2$ | $i$ | 150000 | 0.00048 | 40000 |
| $v_1$ | $j$ | 180000 | 0.00040 | 60000 |
| $v_2$ | $j$ | 200000 | 0.00045 | 50000 |

**表 A4：场景2中DCO—1的传输路径参数。**
| 路径 | $\boldsymbol{\bar{y}_{u\to v}}$ (任务/小时) | $\boldsymbol{C_{\mathrm{mig}}^{u,v}}$ (元/任务) | $\boldsymbol{C_{\mathrm{opp}}^{u,v}}$ (元/任务) | $\boldsymbol{C_{\mathrm{risk}}^{u,v}}$ (元/任务) |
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
| 数据中心 | 区域 | $\boldsymbol{\bar{p}_u}$ (任务/小时) | $\boldsymbol{\alpha_u}$ (MW/任务) | $\boldsymbol{q_{u,t}}$ (任务/小时) |
|---|---|---|---|---|
| $u_3$ | $i$ | 180000 | 0.00047 | 45000 |
| $u_4$ | $i$ | 160000 | 0.00050 | 50000 |
| $v_3$ | $j$ | 200000 | 0.00042 | 55000 |
| $v_4$ | $j$ | 190000 | 0.00048 | 60000 |

**表 A8：场景3中DCO—2的传输路径参数。**
| 路径 | $\boldsymbol{\bar{y}_{u\to v}}$ (任务/小时) | $\boldsymbol{C_{\mathrm{mig}}^{u,v}}$ (元/任务) | $\boldsymbol{C_{\mathrm{opp}}^{u,v}}$ (元/任务) | $\boldsymbol{C_{\mathrm{risk}}^{u,v}}$ (元/任务) |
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
| 数据中心 | 区域 | $\boldsymbol{\bar{p}_u}$ (任务/小时) | $\boldsymbol{\alpha_u}$ (MW/任务) | $\boldsymbol{q_{u,t}}$ (任务/小时) |
|---|---|---|---|---|
| $u_5$ | $i$ | 190000 | 0.00046 | 48000 |
| $u_6$ | $i$ | 170000 | 0.00049 | 42000 |
| $v_5$ | $j$ | 185000 | 0.00046 | 58000 |
| $v_6$ | $j$ | 195000 | 0.00044 | 52000 |

**表 A11：场景3中DCO—3的传输路径参数。**
| 路径 | $\boldsymbol{\bar{y}_{u\to v}}$ (任务/小时) | $\boldsymbol{C_{\mathrm{mig}}^{u,v}}$ (元/任务) | $\boldsymbol{C_{\mathrm{opp}}^{u,v}}$ (元/任务) | $\boldsymbol{C_{\mathrm{risk}}^{u,v}}$ (元/任务) |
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

- Lindberg, Julia, Bernard C. Lesieutre, and Line A. Roald. 2022. "Using Geographic Load Shifting to Reduce Carbon Emissions." *Electric Power Systems Research* 212: 108586.

- Wan, Tong et al. 2023. "Internet Data Centers Participating in Electricity Network Transition Considering Carbon-Oriented Demand Response." *Applied Energy* 329: 120305.

- Wu, Zhaoyuan et al. 2023. "Incentivizing the Spatiotemporal Flexibility of Data Centers Toward Power System Coordination." *IEEE Transactions on Network Science and Engineering* 10 (3): 1766--78.

- Yang, Ping, Shiyang Yu, and Feng Ren. 2024. "Collaborative Innovation Framework of Computing Power and Electric Power." *Control Theory & Applications* 41 (7): 1181--86.

- Yang, Ting et al. 2021. "Carbon Management of Multi-Datacenter Based on Spatio-Temporal Task Migration." *IEEE Transactions on Cloud Computing* 11 (1): 1078--90.

- Zhang, Peng. 2021. "Optimization Operation Method of Virtual Data Center Clusters Considering Demand Response." PhD thesis, North China Electric Power University.

- Zhang, Wenhan, Hailang Zhou, Peipei You, et al. 2024. "Research on Optimal Load Allocation Model of Data Center Workflow Considering Bandwidth and Electricity Cost." *Power Demand Side Management* 26 (3): 48--54.

- Zou, Peng, Xiaorui Cui, Xiran He, et al. 2024. "Design and Practice of Ancillary Service Market Mechanism for Power Reserve in Shanxi Province." *Power System Technology* 48 (6): 2490--501.
