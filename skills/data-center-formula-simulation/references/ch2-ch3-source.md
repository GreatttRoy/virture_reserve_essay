# 原始公式与文字快照

来源：`【1029】数据中心建模和虚拟备用报量报价.ipynb`。本文件仅导出Markdown，未修订原式。附图链接沿用原文，若需渲染应同时提供源项目附件；执行勘误与补充假设须另文记录。

<!-- Original Markdown cell 0 -->

# 2. 适配虚拟备用服务的数据中心负荷建模

## 2.1. 迁移能力与约束建模

数据中心负荷的时空转移特性是虚拟备用服务的基础,根据时间延迟敏感性，可将负荷划分为在线负载与离线负载两类。在线负载时间弹性低，参与虚拟备用的潜力有限；离线负载具有较强时间灵活性，其中计算密集型任务迁移成本较低、时空弹性较高，是虚拟备用的主要资源。本文考虑具有任务级可分割性、允许跨数据中心重新调度、满足截止时间约束的非实时计算任务，例如，离线批处理、独立科学计算、数据处理和部分AI训练实验。本文采用任务级跨数据中心动态调度机制，任务的数据传输与计算执行可以并行进行，目标数据中心无需等待全部任务迁移完成即可逐步承接计算负荷。

本文将任务迁移量建模为决策变量，并以单位服务器处理能力表征任务处理能力，构建任务迁移与数据中心功耗模型。考虑任务迁出区域$i$和任务迁入区域$j$，其中区域$i$数据中心$u$的集合为$U_{i}$，区域$j$数据中心$v$的集合为$V_{j}$, $\mathcal{E}$为区域$i$和区域$j$之间存在通信连接的数据中心对$(u,v)$的集合，$\omega \in U_{i} \cup V_{j}$泛指所有的两个区域的数据中心。在考虑调度周期$t = 1,2,\ldots,T$，数据中心负荷迁移受到以下主要约束：

$$
s \cdot y_{u \rightarrow v,t} \leq {\overset{-}{B}}_{uv},y_{u \rightarrow v,t} \geq 0,\forall(u,v) \in \mathcal{E}
\tag{1}
$$

$$
s \cdot y_{u \rightarrow v,t}\mathrm{\Delta}t = S_{u \rightarrow v,t},\forall(u,v) \in \mathcal{E}
\tag{2}
$$

$$
P_{send,u,t} = \varepsilon_{send,u}y_{u \rightarrow v,t}，\forall(u,v) \in \mathcal{E}
\tag{3}
$$

$$
P_{recv,v,t} = \varepsilon_{recv,v}y_{u \rightarrow v,t}，\forall(u,v) \in \mathcal{E}(4)
$$

$$
\tau_{tx,uv,t} = S_{uv,t}/{\bar{B}}_{uv}，\forall(u,v) \in \mathcal{E}(5)
$$

$$
\tau_{prop,uv} = d_{uv}/\left( 0.69c \right)，\forall(u,v) \in \mathcal{E}(6)
$$

$$
\begin{array}{c}
P_{\omega,t} = \alpha_{\omega,t}p_{\omega,t} + \beta_{\omega,t},\forall\omega \in U_{i} \cup V_{j}, (7)
\end{array}
$$

$$
\begin{array}{c}
{a_{\omega,t} = a}_{\omega,t}^{acc} + a_{\omega,t}^{rej},\forall\omega \in U_{i} \cup V_{j} 
\end{array}(8)
$$

$$
\begin{array}{c}
q_{u,t}^{(0)} = a_{u,t}^{acc} - \sum_{u,v:(u,v) \in \mathcal{E}}y_{u \rightarrow v,t}^{(0)}\ \mathrm{\Delta}t (9)
\end{array}
$$

$$
q_{v,t}^{(0)} = a_{v,t}^{acc} + \sum_{u,v:(u,v) \in \mathcal{E}}y_{u \rightarrow v,t}^{(0)}\mathrm{\Delta}t(10)
$$

$$
\begin{array}{c}
q_{u,t}^{(d)}\  = r_{u,t - 1}^{(d - 1)} - \sum_{u,v:(u,v) \in \mathcal{E}}y_{u \rightarrow v,t}^{(d)}\ \mathrm{\Delta}t,\   d = 1,2,...(11)
\end{array}
$$

$$
\begin{array}{c}
q_{v,t}^{(d)}\  = r_{v,t - 1}^{(d - 1)} + \sum_{u,v:(u,v) \in \mathcal{E}}y_{u \rightarrow v,t}^{(d)}\ \mathrm{\Delta}t,\   d = 1,2,...(12)
\end{array}
$$

$$
r_{\omega,t}^{(d)} = q_{\omega,t}^{(d)} - p_{\omega,t}^{(d)}\Delta t,
\qquad r_{\omega,t}^{(d)} \geq 0,
\qquad \forall d
\tag{13}
$$

$$
\begin{array}{c}
y_{u \rightarrow v,t} = \sum_{d = 0}^{D}y_{v \rightarrow u,t}^{(d)}, \ \forall d 
\end{array}(14)
$$

$$
\begin{array}{c}
p_{\omega,t} = \sum_{d = 1}^{D}{p_{\omega,t}^{(d)}{,p}_{\omega,t} \geq 0,}p_{\omega,t} \leq {\overset{-}{p}}_{\omega} \forall\omega \in U_{i} \cup V_{j},t \in T(15)
\end{array}
$$

其中，$a_{\omega,t}$、$q_{\omega,t}^{(d)}$、$r_{\omega,t}^{(d)}$分别为数据中心$\omega$在$t$时段处到达的任务量、等候处理的延迟层数为$d$级的任务量和经处理剩余的任务量，$p_{\omega,t}$和$\overline{p}_{\omega}$分别为数据中心$u$在$t$时段处的任务处理速率和最大任务处理速率，$y_{u \rightarrow v,t}$为在时段t时段处从数据中心$u$至数据中心$v$的任务迁移速率。本文假设任务只能从迁出侧数据中心迁移一次到迁入侧数据中心，后续不再进行迁移。

式（1）为数据中心的任务传输带宽约束，其中，$s$为单位任务量占用的带宽，单位为GB/任务，${\overset{-}{B}}_{uv}$为数据中心$u$和$v$之间的带宽上限，单位为 GB/h。

式（2）为时段传输总任务量的计算方式。式（3）和式（4）任务迁出和迁入的额外功耗，包括跨中心检查点保存、打包、发送、接收和恢复的能耗，但不重复计入正常任务执行及日常通信。式（5）和式（6）分别为任务的传输时延$\tau_{tx,uv,t}$和传播时延$\tau_{prop,uv}$，其中$c$为光速，0.69 倍为光速在光纤里的传播速度。$\varepsilon_{send,u}$和$\varepsilon_{recv,v}$分别是发送端和接收端的任务迁移速率到任务迁移功耗的映射。由于本文假设一个任务储存大小为1GB，任务的数据传输与计算执行可以并行进行，单个任务的传输时延和传播时延均为ms级别，任务的处理和排队不受传输时延和传播时延影响。

式（7）为任务处理速率到功耗的映射公式，$P_{\omega,t}$为数据中心$\omega$在时刻$t$的功耗， $\alpha_{\omega,t}$和$\beta_{\omega,t}$为功耗系数。式（8）表示任务到达可以拆分为进入任务队列处理的$a_{\omega,t}^{acc}$和可拒绝的任务量$a_{\omega,t}^{rej}$。式（9）（10）分别表示迁入侧任务刚到达时的队列任务量$q_{u,t}^{(0)}$组成和迁出侧任务刚到达时的队列任务量$q_{u,t}^{(0)}$组成。式（11）（12）分别表示任务刚到达时推迟层级d的队列迁入侧数据中心任务量$q_{u,t}^{(d)}$组成和迁出侧数据中心任务量$q_{v,t}^{(d)}$组成。式（13）表示剩余任务量为队列任务量减去处理任务量，式（14）表示数据中心的任务传输速率组成，式（15）表示数据中心的任务处理速率上限。

基于上述约束，定义跨区域数据中心迁移能力。两个数据中心之间及区域间总迁移能力为：

$$
M_{u \rightarrow v}^{i \rightarrow j}(t) = y_{u \rightarrow v,t} \cdot \alpha_{u,t},u \in U_{i},v \in V_{j}
\tag{16}
$$

$$
M_{total}^{i \rightarrow j}(t) = \sum_{u,v:(u,v) \in \mathcal{E}}y_{u \rightarrow v,t} \cdot \alpha_{u,t}
\tag{17}
$$

其中，$M_{u \rightarrow v}^{i \rightarrow j}(t)$为时刻$t$从区域$i$的数据中心$u$迁移至区域$j$的数据中心$v$的可迁移负荷容量, $M_{total}^{i \rightarrow j}(t)$为时刻$t$从区域$i$迁移至区域$j$的总迁移负荷容量。


<!-- Original Markdown cell 1 -->

## 2.2. 跨区域机组---数据中心联合备用容量建模

联合体运营商集合$为M$，运营商$m$，本文提出的虚拟备用服务是通过将区域$i$的数据中心负荷迁移至区域$j$，以减少区域$i$的负荷，同时利用区域$j$的发电备用机组为迁入区域$j$的负荷提供备用，从而实现对区域$i$提供跨区域虚拟备用支撑，而上述过程中区域$i$可释放的负荷即为区域$i$获得的虚拟备用容量，建立以下约束：

$$
R_{release}^{i,u}(t) = \alpha_{u,t} \cdot y_{u \rightarrow v,t}
\tag{18}
$$

$$
R_{release}^{i}(t) = \sum_{u,v:(u,v) \in \mathcal{E}}\alpha_{u,t} \cdot y_{u \rightarrow v,t}
\tag{19}
$$

$$
R_{consume}^{j,v}(t) = \alpha_{v,t} \cdot \sum_{u,v:(u,v) \in \mathcal{E}}^{}y_{u \rightarrow v,t}
\tag{20}
$$

$$
R_{consume}^{j}(t) = \sum_{v \in V_{j}}\alpha_{v,t} \cdot \sum_{u,v:(u,v) \in \mathcal{E}}^{}y_{u \rightarrow v,t}
\tag{21}
$$

$$
R_{consume}^{j}(t) \leq \sum_{g \in G_{j}}R_{g,t}^{gen}
\tag{22}
$$

其中，$R_{release}^{i,u}(t)$、$R_{release}^{i}(t)$分别为区域$i$数据中心$u$、全部数据中心在时刻$t$可释放负荷， $R_{consume}^{j,v}(t)$、$R_{consume}^{j}(t)$分别为区域$j$数据中心$v$、全部数据中心在时刻$t$因接收迁移任务而增加的电力消耗，$\alpha_{v,t}$为数据中心$v$单位任务量功耗系数，区域$j$备用机组集合为$G_{j}$，$R_{g,t}^{gen}$为机组$g$可用备用容量。

对于单个联合体运营商$m$而言，数据中心的通路定义为$\mathcal{E}_{m}$，在参与虚拟备用服务之前需要评估旗下的数据中心最大可提供的容量，综合考虑上述约束，构建跨区域虚拟备用服务的最大备用容量优化模型：

$$
\max_{\substack{u \rightarrow v,t \\ (u,v) \in \mathcal{E}_{m}}}
R_{virtual}^{i \leftarrow j}(t)
= \sum_{u,v:(u,v) \in \mathcal{E}_{m}} \alpha_{u,t} \cdot y_{u \rightarrow v,t,e}
\tag{24}
$$

约束条件：(1)-(23)

其中，$R_{virtual}^{i \leftarrow j}(t)$为区域$i$从区域$j$获得的虚拟备用容量；$q_{v,t}$为数据中心$u$在$t$时段处到达的任务量。


<!-- Original Markdown cell 7 -->

# 3. 基于数据中心空间可转移负荷的虚拟备用服务设计

## 3.1. 产品设计

本文提出一种跨区域虚拟备用联合体（Cross---Regional Virtual Reserve Consortium, CRVRC）商业模式，通过联合报量报价机制参与备用市场。

### 3.1.1. 跨区域虚拟备用联合体组织架构

CRVRC由数据中心运营商（DCO）和区域$j$备用机组运营商（GO---j）组成，数据中心运营商在区域$i$和区域$j$均拥有数据中心设施。联合体内部通过合约明确各方权责：正向虚拟负荷备用是数据中心运营商（DCO）按调度指令暂停并迁移可中断智算任务，使源端（任务迁出侧，区域$i$ ）在规定时间内形成可核验的净负荷下降，同时由目的端（任务迁入侧，区域 $j$）火电机组预留配套正备用容量，覆盖迁入后的新增负荷。CRVRC可以同时与多个数据中心和多台机组签约。

1）DCO：

在区域$i$数据中心集合$U_{i}$，在区域$j$数据中心集合$V_{j}$，提供可迁移任务量$\sum_{u,v:(v,u) \in \mathcal{E}}y_{v \rightarrow u,t}$；在区域$j$数据中心接收来自区域$i$的迁移任务；提供带宽资源${\overset{-}{B}}_{uv}$；负责数据迁移技术实施和服务质量保障；分享备用服务收益，承担迁移成本和运营成本。

2）GO---j：

提供发电备用容量![](【1029】虚拟备用建模部分公式_附件/media/image1.wmf)，支撑区域$j$增加电力负荷；保障电网安全运行；享备用服务收益，获得备用容量费。备用机组参与虚拟备用的时候，不能参加该区域的备用服务。

### 联合报量报价机制

CRVRC以统一主体身份参与区域$i$备用市场，报量报价遵循以下原则：

一、联合报量约束：

联合体申报备用容量$R_{bid}^{i \leftarrow j}(t)$需满足公式（14）的求解结果：

$$
R_{bid}^{i \leftarrow j}(t) \leq R_{virtual}^{i \leftarrow j \ast}(t)
\tag{25}
$$

其中，$R_{virtual}^{i \leftarrow j \ast}(t)$为公式（23）的最优解。

二、阶梯分级报量报价约束：

联合体在参与备用市场时，作为任务迁出侧区域$i$的备用机组，向调度机构申报$t$时段备用容量---价格曲线（Capacity---Price Curve），用于市场出清：

$$
Curve_{m}(t) = \{\left( R_{m}^{k}(t),\lambda_{m}^{k}(t) \right) \mid k = 1,2,\ldots,K_{m}\}
\tag{26}
$$

其中，$R_{m}^{k}(t)$为联合体$m$第$k$档累计备用容量，$\lambda_{m}^{k}(t)$为对应的报价。

# 3.2. 基于数据中心空间可转移负荷的虚拟备用服务定价方法

## 3.2.1 虚拟备用服务综合成本分析

跨区域虚拟备用服务总成本由数据中心迁移成本、机会成本、风险成本和备用机组成本组成：

$$
C_{total,t}\left( x^{c};x^{base} \right) = C_{mig,t}\left( x^{c};x^{base} \right) + C_{opp,t}\left( x^{c};x^{base} \right) + C_{risk,t}\left( x^{c};x^{base} \right) + C_{gen,t}\left( x^{c};x^{base} \right)
\tag{27}
$$

其中，$x^{c}$、$x^{base}$分别表示存在和不存在任务迁移情况下的数据中心调度量$\{p,q,r,y\}$，$C_{mig,t}\left(x^{c};x^{base}\right)$为迁移成本，包括迁移能耗成本；$C_{opp,t}\left(x^{c};x^{base}\right)$为机会成本，定义为区域$j$的数据中心的迁入任务导致拒绝了其他到达计算任务的利润；$C_{risk,t}\left(x^{c};x^{base}\right)$为风险成本，定义为导致任务截止时间前未完成产生的服务质量降级的成本；$C_{gen,t}\left(x^{c};x^{base}\right)$为备用机组成本，为CRVRC向备用机组购买备用服务需要支付的成本。

$C_{mig,t}\left( x^{c};x^{base} \right)$计算方法为迁移能耗乘以数据中心所处节点的电能量价格，在报量的时候取定值。

$$
\begin{array}{c}
C_{mig,t}\left( x^{c};x^{base} \right) = \sum_{(u,v) \in \mathcal{E}_{m}}^{}\left\lbrack \pi_{u,t}P_{send,u,t}(x^{c})\mathrm{\Delta}t + \pi_{v,t}P_{recv,v,t}(x^{c})\mathrm{\Delta}t \right\rbrack.  （28）
\end{array}
$$

$C_{opp}^{}(t)$计算方法为任务迁入侧拒绝任务量的增量与盈利率的乘积。

$$
\begin{array}{c}
\Delta a_{v}^{rej} = a_{v}^{rej,c} - a_{v,t_{0}}^{rej,base} \geq 0.  （29）
\end{array}
$$

$$
\begin{array}{c}
C_{opp,t}\left( x^{c};x^{base} \right) = {\sum_{v \in V_{j}}^{}{\overline{g}\Delta a}_{v,}^{rej}}_{}.  （30）
\end{array}
$$

分析风险成本时，需要考虑任务到达曲线的不确定性，任务的到达量可以分为预测值${\widetilde{a}}_{u,t}$和预测误测$\xi_{u,t,e}$来代表。本文对$\xi_{u,t,e}$采用正态分布，定义$a_{u,t,e}$采样的样本编号$e \in S\{ 0,1,2,...,L\}$，对应的概率为$\pi_{e}$；e=0为名义样本。

$$
a_{u,t,e} = {\widetilde{a}}_{u,t} + \xi_{u,t,e}
\tag{31}
$$

设用户设定的任务截止时间为$D$，任务逾期数据中心需要向用户提交一笔罚款，对于单个数据中心任务到达情景e，数据中心运营商的逾期未完成任务量：

$$
\begin{array}{c}
H_{m,t,e}^{(d)}\left( x^{c} \right) = \sum_{v \in V_{m}}^{}r_{t,e}^{(d)}\left( x^{c} \right),\quad d \geq D，e = 1,2,...,L. (31)
\end{array}
$$

未完成处理的任务量的增量CVAR计算方法：

$$
\begin{array}{c}
\mathcal{R}_{m}^{(d)}\left( x^{c} \right) = \min_{\eta_{m},\zeta_{m,e}}\left\{ \eta_{m} + \frac{1}{(1 - \theta)L}\sum_{e = 1}^{L}{\pi_{e}\zeta}_{m,e}\left| \zeta_{m,e} \geq H_{m,t,e}^{(d)}\left( x^{c} \right) - \eta_{m},\zeta_{m,e} \geq 0 \right.\  \right\} \\
,e = 1,2,...,L,d \geq D (32)
\end{array}
$$

其中，$\zeta_{m,e}$为方便运输的辅助变量，$\theta$为置信度，$\eta_{m}$为未完成处理的任务量的阈值。

$C_{risk,t}\left( x^{c};x^{base} \right)$计算方法为，风险成本系数与逾期未完成处理的任务量的CVAR(条件风险价值)的增量的乘积。

$$
\begin{array}{c}
C_{risk,t}\left( x^{c};x^{base} \right) = {\sum_{d}^{}{{\kappa_{m}^{(d)}}_{}max\{\left\lbrack \mathcal{R}_{m}^{(d)}\left( x^{c} \right) - \mathcal{R}_{m}\left( x^{base} \right) \right\rbrack},0\}},\forall d \geq D (33)
\end{array}
$$

其中，$\kappa_{m}^{(d)}$为随着推迟等级d增大的风险成本系数。


<!-- Original Markdown cell 10 -->

## 3.3 数据中心---备用机组联合定价模型

考虑到虚拟备用服务的可靠性随容量增加而下降，各运营商采用阶梯定价策略。

### 3.3.1 数据中心运营商（DCO）的阶梯定价：

为了数据中心运营商按照单位边际成本由低到高对传输途径进行排序，形成阶梯型的备用迁移---成本曲线。

每档的价格形成方法：

$$
\begin{array}{c}
C_{DCO,m,t}\left( x^{c};x^{base} \right) = \\
C_{mig,m,t}\left( x^{c};x^{base} \right) + C_{opp,m,t}\left( x^{c};x^{base} \right) + C_{risk,m,t}\left( x^{c};x^{base} \right) (34)
\end{array}
$$

$$
\begin{array}{c}
\lambda_{DCO,m,\tau}^{(k)} = \frac{\Delta C_{DCO,,m,\tau}^{(k)}}{\Delta R_{bid,m,\tau}^{(k)}\Delta t},\quad\Delta R_{bid,m,\tau}^{(k)} > 0. (35)
\end{array}
$$

其中，$\tau$为报量报价的时段。显然的，随着报量值的增加，联合主体中数据中心的任务迁移量$y_{u \rightarrow v,t,e}\Delta t$也会增加，进而抬升风险成本$C_{risk,t}$和机会成本$C_{risk,t}$，进而抬高$\lambda_{bid,m,\tau}^{(k)}$。所以DCO的报量报价曲线为

$$
\begin{array}{c}
{Curve}_{DCO,m}(\tau) = \left\{ \left( \Delta R_{bid,m,\tau}^{(k)}(\tau),\lambda_{DCO,m,\tau}^{(k)}(\tau) \right) \mid k = 1,2,\ldots,K \right\} (36)
\end{array}
$$

曲线满足非递减性。为了统一，数据中心的报量档位$\lambda_{DCO}^{1}(t) < \lambda_{DCO}^{2}(\tau) < \ldots < \lambda_{DCO}^{K}(\tau)$与备用机组的同宽均为$\Delta R_{bid,m,\tau}^{(k)}(\tau)$，共用档位序号变量$n$。

### 3.3.2 备用机组运营商（GO---j）的阶梯定价

区域$j$的备用机组运营商采用阶梯报价机制。每台机组$g \in G_{j}$根据其运行成本和容量约束，将自身的备用容量划分为多个档位，形成机组级的阶梯报价曲线：

$$
{Curve}_{GO - j}(\tau) = \left\{ \left( \Delta R_{bid,m,\tau}^{(k)}(\tau),\lambda_{GO - j}^{(k)}(\tau) \right) \mid k = 1,2,\ldots,K \right\}
\tag{37}
$$

其中，$\Delta R_{bid,m,\tau}^{(k)}$为机组$g$第$n$档增量备用容量，$\lambda_{GO - j}^{(k)}(\tau)$为第![](【1029】虚拟备用建模部分公式_附件/media/image2.wmf)档单位备用成本，$\lambda_{GO - j}^{1}(t) < \lambda_{GO - j}^{2}(\tau) < \ldots < \lambda_{GO - j}^{K}(\tau)$，阶梯价格满足递增性。

### 3.3.3 跨区域虚拟备用联合体（CRVRC）的阶梯定价

通过曲线合并构建联合体的统一量价曲线。

对于第![](【1029】虚拟备用建模部分公式_附件/media/image3.wmf)个容量区间，联合体的备用服务报价为：

$$
\begin{array}{c}
\lambda_{m}^{(k)}(\tau) = \lambda_{DCO,m,\tau}^{(k)} + \lambda_{GO - j,m,\tau}^{(k)} + \lambda_{profit,m,\tau}^{(k)} (38)
\end{array}
$$

联合体在第$k$档中标容量$r_{m}^{k}(t)$，该档收益为：

$$
\begin{array}{c}
R_{revenue}^{m,k}(\tau) = \lambda_{clear}(\tau) \cdot r_{m}^{k}(\tau) (39)
\end{array}
$$

其中，$\lambda_{clear}(t)$为市场统一备用出清价格。

市场各方报价基于成本，DCO和GO---j第$k$档收益按成本贡献比例分配：

$$
\begin{array}{c}
R_{revenue}^{GO - j,m,k}(\tau) = \phi_{2}^{m,k} \cdot R_{revenue}^{m,k}(\tau) (40)
\end{array}
$$

$$
\begin{array}{c}
R_{revenue}^{DCO,m,k}(\tau) = \phi_{1}^{m,k} \cdot R_{revenue}^{m,k}(\tau) (41)
\end{array}
$$

其中，$\phi_{1}^{m,k} + \phi_{2}^{m,k} = 1$。

第$k$档的分配系数为：

$$
\begin{array}{c}
R_{revenue}^{GO - j,m,k}(\tau) = \phi_{2}^{m,k} \cdot R_{revenue}^{m,k}(\tau) (42)
\end{array}
$$

$$
\begin{array}{c}
R_{revenue}^{GO - j,m,k}(\tau) = \phi_{2}^{m,k} \cdot R_{revenue}^{m,k}(\tau) (43)
\end{array}
$$

$$
\begin{array}{c}
\phi_{1}^{m,k} = \frac{\lambda_{DCO,m,\tau}^{(k)}}{\lambda_{DCO,m,\tau}^{(k)} + \lambda_{GO - j}^{(k)}(\tau)} (44)
\end{array}
$$

$$
\begin{array}{c}
\phi_{2}^{m,k} = \frac{\lambda_{GO}^{(k)}(\tau)}{\lambda_{DCO,m,\tau}^{(k)}\  + \lambda_{GO - j}^{(k)}(\tau)} (45)
\end{array}
$$

联合体各方总收益为：

$$
\begin{array}{c}
R_{revenue}^{DCO,m}(\tau) = \overset{K_{m}}{\sum_{k = 1}}R_{revenue}^{DCO,m,k}(\tau) (46)
\end{array}
$$

$$
\begin{array}{c}
R_{revenue}^{GO - j,m}(\tau) = \overset{K_{m}}{\sum_{k = 1}}R_{revenue}^{GO - j,m,k}(\tau) (47)
\end{array}
$$
