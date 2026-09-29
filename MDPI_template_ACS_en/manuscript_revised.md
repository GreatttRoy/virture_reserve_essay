# Design of Virtual Reserve Services Based on Spatially Transferable Loads in Data Centers

**Authors:** Jing Zuo, Jiaming Lu, Haoyang Feng, Qingling Wang, Yibo Wang,
Wenjiao Du, Zhenyang Zeng, and Ping Yang

**Affiliations:** (1) Management Science Research Institute of Guangdong
Power Grid Co., Ltd., Guangzhou 510220, China; (2) South China University of
Technology, Guangzhou 510641, China.

**Correspondence:** 202511083602@mail.scut.edu.cn (J.L.);
eppyang@scut.edu.cn (P.Y.).

**Abstract.** With the increasing penetration of renewable energy,
cross-regional reserve sharing faces transmission congestion and high reserve
procurement costs. This paper proposes a virtual reserve service framework in
which computing centers provide reserve by spatially migrating interruptible
computing tasks. A dimensionally consistent task-flow model is established
with task size, bandwidth, scheduling-period duration, queue dynamics,
propagation and transmission delays, migration completion time, and a common
task deadline. A sample-based conditional value-at-risk (CVaR) model then maps
deadline violations into an explicit monetary risk cost. On this basis, a
cross-regional virtual reserve consortium (CRVRC) mechanism coordinates data
center operators and generation operators through joint quantity--price
bidding and tiered pricing. The original three case studies are retained as
baseline results for the deterministic model; numerical evaluation of the
extended delay- and risk-aware model is left for subsequent recalculation.

**Keywords:** virtual reserve service; computing center; spatial task
migration; deadline; bandwidth; conditional value-at-risk; joint pricing

# 1 Introduction

The large-scale integration of renewable energy has substantially
increased reserve capacity requirements in power systems. Cross-regional
reserve resource allocation has therefore become an important issue for
maintaining secure and economic system operation. Existing studies have
mainly focused on reserve demand assessment, regional reserve sharing,
and multi-energy coordinated dispatch. References (Dong et al. 2017;
[Holttinen et al.]{.nocase} 2012; [Li et al.]{.nocase} 2025; [Cai, Dai,
et al.]{.nocase} 2023; [Cai, Ding, et al.]{.nocase} 2023) improve
reserve allocation efficiency from perspectives such as dynamic reserve
configuration and regional joint optimization. However, these studies
primarily focus on supply-side flexible resources and have not fully
exploited the cross-regional reserve potential of demand-side adjustable
loads.

Compared with conventional adjustable loads, computing-center loads have high
power density and strong spatial-temporal transferability. The participants
considered here are computing centers whose primary business is model
training, interruptible batch inference, genetic testing, animation rendering,
and similar jobs that can be paused, checkpointed, and resumed at another
site. Such a job has a measurable input or checkpoint-data size, commonly in
GB or TB. Migrating these jobs reshapes electricity demand across regions and
forms a cross-regional virtual reserve resource. Its principal physical basis
is spatial migration flexibility, which is determined by whether a task is
migratable, the source and destination processing limits, and inter-center
bandwidth. Deadline, queueing, propagation, and migration-completion
constraints are included to prevent this flexibility from being overstated.

For data center load modeling, references ([Zhang et al.]{.nocase} 2024;
[Yang et al.]{.nocase} 2021; Lindberg et al. 2022) study workload allocation,
cross-regional migration, and carbon-oriented regulation. Han et al. (2026)
couple workload data size, allocated bandwidth, transmission time, and
discrete scheduling periods. Zhu et al. (2023) further model optical-link
bandwidth in Gbps and show that bandwidth and destination processing capacity
can become binding limits on spatial migration potential.

For scheduling optimization and market mechanisms, references ([Wu et
al.]{.nocase} 2023; Yang et al. 2024; [Wan et al.]{.nocase} 2023)
further investigate incentive allocation, computing-power--electricity
coordination, and carbon-oriented demand response mechanisms for data
centers participating in grid operation. Nevertheless, existing work
mainly focuses on demand response, energy consumption optimization, and
carbon emission reduction. Joint modeling, joint quantity--price
bidding, and market clearing for spatially transferable data center
loads participating in cross-regional reserve services remain
insufficiently studied. In particular, a declaration and trading
framework is still needed for data centers and reserve generators to
jointly form virtual reserve resources.

To address these gaps, this paper proposes a virtual reserve service design
based on spatially transferable computing loads. The contributions are: (1) a
dimensionally consistent migration and queue model that accounts for task
data size, processing limits, bandwidth, propagation and transmission time,
completion time, and a common deadline; (2) a sample-based CVaR model that
maps deadline violations into monetary risk cost; and (3) a thermal
generator--computing-center joint virtual reserve service with joint bidding
by multiple computing centers and generating units.

# 2 Data Center Load Modeling for Virtual Reserve Services

## 2.1 Migration Capability and Constraint Modeling

The spatial-temporal transferability of computing-center loads is the basis of
the proposed service. Online interactive traffic is excluded because its
strict real-time latency leaves little dependable reserve potential. The model
instead covers checkpointable compute-intensive jobs, including training,
batch inference, genetic testing, and rendering. Each task is described by a
data size and may be queued, processed locally, or migrated once to another
center.

Let each scheduling period have duration $\Delta t$ hours. Task arrival,
processing, and migration variables are rates in tasks/h; $s$ is the average
data size in GB/task; and $B_{uv,t}$ is link bandwidth in GB/h. The amount of
data sent and link capacity available during a period are therefore both in
GB, giving the dimensionally consistent constraint

$$
s\,y_{u\to v,t}\Delta t \le B_{uv,t}\Delta t,\quad
0\le B_{uv,t}\le \overline B_{uv},\quad (u,v)\in\mathcal E\qquad (1)
$$

Bandwidth reported in Gbps is converted before use according to
$B[\mathrm{GB/h}]=450\,B[\mathrm{Gbps}]$, because 1 byte equals 8 bits and 1 h
equals 3600 s. Equivalently, $B[\mathrm{Gbps}]=B[\mathrm{GB/h}]/450$.

The power model uses the executed-task rate:

$$
\left\{\begin{aligned}
P_{IDC,i,t}
&=\sum_{u\in U_i}\left[\alpha_{u,t}p_{u,t}+P_{u,t}^{\mathrm{mig}}\right]+\beta_{i,t},\\
P_{u,t}^{\mathrm{mig}}
&=\frac{\displaystyle\sum_{v:(u,v)\in\mathcal E}E_{uv,t}^{\mathrm{send}}
+\displaystyle\sum_{v:(v,u)\in\mathcal E}E_{vu,t}^{\mathrm{recv}}}{1000\Delta t}.
\end{aligned}\right.\qquad (2)
$$

Equation (2) uses facility-level quantities. The terms $\alpha_{u,t}p_{u,t}$ and $\beta_{i,t}$ represent normal task execution and baseline operation, including routine communication. The additional power $P_{u,t}^{\mathrm{mig}}$ covers only migration-induced checkpoint saving, packing, sending, receiving, and restoration. The nonnegative quantities $E^{\mathrm{send}}$ and $E^{\mathrm{recv}}$ are the additional facility-level energy actually consumed in each slot, in kWh; they exclude normal computation and routine communication already included in the baseline model. Since $\Delta t$ is in hours, division by $1000\Delta t$ gives MW. Facility overhead is included in the energy coefficients, so no explicit PUE multiplier is used.

Here $p_{u,t}$ is the total processing rate, not the arrival rate. Here $\alpha_{u,t}$ is the **unit task power consumption
coefficient** of computing center $u$ in period $t$. It can differ across
centers because their servers, cooling systems, and operating states differ.
Consequently, migrating the same task rate $y_{u\to v,t}$ reduces source computation power by
$\alpha_{u,t}y_{u\to v,t}$ MW and adds
$\alpha_{v,t+n_{uv,t}}y_{u\to v,t}$ MW at the destination; these two power
computation-power changes are generally unequal; net reserve also accounts for the migration power in Equation (2). The model therefore does not assume that task
migration conserves electricity consumption across locations, and the
destination-side generator-reserve constraint is evaluated using the actual
destination coefficient.

$$
p_{u,t}=\sum_{d=0}^{D}p_{u,t}^{(d)},\qquad
y_{u\to v,t}=\sum_{d=0}^{D}y_{u\to v,t}^{(d)}\qquad (3)
$$

Data centers continuously receive different task batches at different times; tasks within each batch arrive simultaneously and share a common deadline. Following the discrete queue structure in Zhang (2021), the equations below describe a given batch with arrival slot $t_0$ and deadline slot $t_D$, whose end is its completion deadline. The zero arrivals after $t_0$ in (3a) apply only to this batch and do not preclude arrivals of other batches. Each batch has its own arrival and deadline slots. The index $d$ denotes elapsed slots since task release; migration resets neither release nor deadline. For a given batch, the active layer at slot $t$ is $d=t-t_0$. Queue quantities and deadline losses below are batch-specific; concurrent batches must jointly satisfy the processing-capacity limits.

$$
d=t-t_0,\qquad D=t_D-t_0,\qquad a_{u,t}(\xi)=0\quad(t>t_0).\qquad (3a)
$$

Only external task arrivals are uncertain. Here $\widehat a_{u,t}$ is the predicted arrival rate and $\xi_{u,t}$ is its random prediction error, both in tasks/h. External arrivals are new submissions by users; transfers between centers are not counted as new arrivals. The index $\ell$ identifies a sample $\xi_\ell$, not a second uncertainty. Samples must satisfy nonnegative arrivals.

$$
a_{u,t}(\xi)=\widehat a_{u,t}+\xi_{u,t}\ge0,\qquad a_{u,t,\ell}=a_{u,t}(\xi_\ell),\quad \ell=1,\ldots,L.\qquad (3b)
$$

Here $P_{IDC,i,t}$ is the data-center power consumption at node $i$ in slot $t$, in MW; $IDC$ is the set of nodes hosting data centers, $U_i$ is the set of data centers at node (region) $i$, and $U$ is the set of all modeled data centers. The power-model coefficients are $\alpha_{u,t}$ and $\beta_{i,t}$, with the latter representing fixed power at node $i$. The deterministic processing-rate limit of center $u$ in slot $t$ is $\overline p_{u,t}$. Incoming and outgoing migration rates are $y_{v\to u,t}$ and $y_{u\to v,t}$, respectively, in tasks/h; $\overline B_{uv}$ is the link bandwidth limit, and $B_{\mathrm{IDC}}^{ij}$ is the set of connected center pairs between regions $i$ and $j$. In the model, $q_{u,t}^{(d)}$ is the available queue quantity in layer $d$, including waiting tasks and arrived transfers; external arrivals of newly submitted tasks are separately denoted by $a_{u,t}$ to distinguish arrivals from the queue state.

Queue layers classify tasks by elapsed slots since release; departure from layer $k$ means that $k$ slots have elapsed at departure. For a given batch, $k=h-t_0$.

The set $\mathcal M_{u,t,d,\ell}$ contains all transfer records $(v,h,k)$ that arrive at center $u$ in slot $t$ and enter layer $d$ under sample $\ell$. Here $v$ is the source center, $h$ the departure slot, and $k$ the departure layer; $\mathcal E$ is the available-link set and $n_{vu,h,\ell}$ is the arrival offset defined in (5a). The two equalities select the arrival slot and elapsed-slot layer. This is an indexing set, not an additional decision variable; summation over an empty set is zero:

$$
\mathcal M_{u,t,d,\ell}=\left\{\begin{aligned}
(v,h,k):\ &(v,u)\in\mathcal E,\quad t_0\le h\le t,\quad 0\le k\le D,\\
&h+n_{vu,h,\ell}=t,\quad k+n_{vu,h,\ell}=d
\end{aligned}\right\}.\qquad (3c)
$$

The first equation in (3d) adds newly released tasks, residual tasks retained locally from the preceding slot, and transfers arriving in the current slot. The indicator $\mathbf 1_{\{d=0\}}$ places new releases only in layer zero. The indicator $\mathbf 1_{\{d\ge1\}}$ moves residual tasks from layer $d-1$ to layer $d$ after one elapsed slot. Arriving transfers are assigned by (3c), including the slots spent in transit. These indicators merely write the layer transitions compactly; they are neither probabilities nor scheduling decisions.

The queue dynamics and task conservation are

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

Here $q_{u,t,\ell}^{(d)}$ is the available queue quantity, $p_{u,t,\ell}^{(d)}$ the actual completed-task rate, $y_{u\to v,t,\ell}^{(d)}$ the outgoing transfer rate, and $r_{u,t,\ell}^{(d)}$ the residual queue quantity after slot $t$. All are expressed in tasks/h; multiplication by $\Delta t$ gives task counts. In particular, $r_{u,t_D,\ell}^{(d)}\Delta t$ is the terminal residual count of layer $d$. Initial residuals and transfers before $t_0$ are zero, and layer zero has no predecessor (define $r_{u,t,\ell}^{(-1)}=0$). Its own residual $r_{u,t,\ell}^{(0)}$ can nevertheless be positive and advances to layer one in the next slot. The indicator $\mathbf 1_{\{A\}}$ equals one when condition $A$ holds and zero otherwise. The aggregate migration rate is $y_{u\to v,t,\ell}=\sum_{d=0}^{D}y_{u\to v,t,\ell}^{(d)}$. Tasks cannot be processed before arrival or processed twice. A task migrated once is excluded from further outgoing transfers, consistently with the one-migration assumption. A transfer arriving after $t_D$ remains unfinished in transit and is not discarded from task conservation.

The nominal schedule uses predicted arrivals ($\xi=0$) and must complete the batch by its deadline:

$$
H(x,0)=0.\qquad (3e)
$$

The function $H$, defined in Equation (22a), includes both residual queues and unfinished transfers. Nominal deadline feasibility therefore concerns the whole batch, rather than clearing only one queue layer. In uncertain samples terminal residuals are retained; no constraint sets them or $H_\ell$ to zero.

Processing-capacity limits are deterministic given parameters:

$$
0\le p_{u,t,\ell}=\sum_{d=0}^{D}p_{u,t,\ell}^{(d)}\le\overline p_{u,t},\quad u\in U,\ t\in T,\ \ell=1,\ldots,L.\qquad (4)
$$

No processing-capacity, failure, or bandwidth uncertainty is introduced. Sample-dependent bandwidth allocations are scheduling decisions bounded by the same deterministic link capacity in Equation (1); Equation (1) applies to each sample. Unsubscripted scheduling variables denote the nominal quantities elsewhere in the manuscript.

For a migration batch, transmission and propagation times are

$$
S_{uv,t,\ell}=s\,y_{u\to v,t,\ell}\Delta t,\qquad
\tau_{uv,t,\ell}^{\mathrm{tx}}=\frac{S_{uv,t,\ell}}{B_{uv,t,\ell}},\qquad
\tau_{uv}^{\mathrm{prop}}=\frac{d_{uv}}{3600\,c_f}.\qquad (5)
$$

Here $s$ is in GB/task, $B$ in GB/h, $\Delta t$ in h, $d_{uv}$ is the route distance in km, and $c_f$ is the effective propagation speed in optical fiber, taken as $c_f\approx2\times10^5$ km/s (approximately $0.67c$, where $c$ is the vacuum speed of light). The ratio $d_{uv}/c_f$ is in seconds and is divided by 3600 to obtain hours. Thus propagation time, transmission time, and the scheduling interval in (5) use hours consistently. The discrete transmission occupation and total arrival offset are

$$
\left\{\begin{aligned}
n_{uv,t,\ell}^{\mathrm{tx}}
&=\left\lceil\frac{\tau_{uv,t,\ell}^{\mathrm{tx}}}{\Delta t}\right\rceil,\\
n_{uv,t,\ell}
&=\left\lceil\frac{\tau_{uv,t,\ell}^{\mathrm{tx}}+\tau_{uv}^{\mathrm{prop}}}{\Delta t}\right\rceil.
\end{aligned}\right.\qquad (5a)
$$

The ceiling $\lceil z\rceil$ is the smallest integer not less than $z$; thus 1.2 slots occupy 2 slots. Data arrive in slot $t+n_{uv,t,\ell}$ and cannot be processed earlier. Positive transfers require positive allocated bandwidth. For zero transfer volume the transmission time and slot offset are set to zero without evaluating $0/0$. Nominal reserve transfers must meet the response-window and deadline conditions in Equation (7a), together with the queue and processing constraints. Arrival before the deadline alone does not guarantee completion.

Bandwidth conversion is

$$
B[\mathrm{GB/h}]=450\,B[\mathrm{Gbps}].\qquad (5b)
$$

The unit task power consumption coefficient $\alpha_{u,t}$ is in MW/(task/h), equivalently MWh/task, and $\beta_{i,t}$ is in MW. Migration changes processing location and availability time, while committed reserve quantities restrict executable load; both affect actual completion. A bid price alone does not change processing. The explicit discrete queue models this interruptible batch, while the CVaR calculation follows Han et al. (2026); their short-timescale queueing-delay formula (9) is not imposed as a second waiting-time model for the same batch. Future renewable-generation box uncertainty is outside this data-center formulation and requires explicit coupling when the grid model is added.

Based on these constraints, the cross-regional migration capability of
data centers is defined. Consider regions $i$ and $j$, where the data
center sets are ${U_i}$ and ${V_j}$, respectively. The migration
capability between two data centers and the total interregional
migration capability are:

$$
M_{u \to v}^{i \to j}\left( t \right) = {y_{u \to v,t}} \cdot {\alpha _u},u \in {U_i},v \in {V_j}\qquad (6)
$$

$$
M_{\mathrm{total}}^{i \to j}(t)
= \sum_{(u,v) \in B_{\mathrm{IDC}}^{ij}} \alpha_u y_{u \to v,t}
\qquad (7)
$$

where $M_{u \to v}^{i \to j}\left( t \right)$ is the migratable load
capacity from data center $u$ in region $i$ to data center $v$ in region
$j$ at time $t$; ${\alpha _u}$ is the unit task power consumption coefficient
of data center $u$; and $M_{{\mathrm{total}}}^{i \to j}\left( t \right)$ is the
total migratable load capacity from region $i$ to region $j$ at time
$t$.

## 2.2 Cross-Regional Generator--Data Center Joint Reserve Capacity Modeling

The service migrates interruptible computing jobs from region $i$ to region
$j$, thereby reducing power in region $i$. Generators in region $j$ support
the additional destination load. Let $T_t^{\mathrm{res}}$ be the reserve response
window. Only paths whose data arrive within that window and leave enough time
to finish before the common deadline are eligible:

$$
\mathcal E_t^{\mathrm{res}}=\{(u,v)\in\mathcal E:\
\tau_{uv,t}^{\mathrm{tx}}+\tau_{uv}^{\mathrm{prop}}\le T_t^{\mathrm{res}},\ 
t+n_{uv,t}\le t_D\}.\qquad (7a)
$$

The resulting released and additional loads are

Transfers arriving at destination $v$ in slot $t\prime$ are indexed by $\mathcal A_{v,t\prime}=\{(u,h):(u,v)\in\mathcal E_h^{\mathrm{res}},\ h+n_{uv,h}=t\prime\}$.

Reserve is measured as the net power change relative to the no-migration operating plan. The source-side computation reduction is reduced by any additional migration power remaining in the response slot. Destination support covers both additional computation power and migration power actually consumed in that slot. Receiving and restoration energy is assigned to its actual slot even when no new computational workload arrives in that slot.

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
s y_{u\to v,t}\Delta t\le B_{uv,t}\Delta t,\quad
(u,v)\in\mathcal E_t^{\mathrm{res}}\qquad (13)
$$

Here $R_{\mathrm{release}}^{i,u}(t)$ and $R_{\mathrm{release}}^i(t)$ are the releasable power of source data center $u$ and all data centers in region $i$ in slot $t$, respectively; $R_{\mathrm{consume}}^{j,v}(t)$ and $R_{\mathrm{consume}}^j(t)$ are the additional power consumption caused by migrated tasks at destination data center $v$ and all data centers in region $j$, respectively, charged to their actual arrival slots. The unit task power consumption coefficient $\alpha_{v,t}$ is in MW/(task/h); $G_j$ is the set of reserve generators in region $j$, and $R_{g,t}^{\mathrm{gen}}$ is the available reserve capacity of unit $g$ in MW; $\overline B_{uv}$ is the bandwidth limit between centers $u$ and $v$ in GB/h. The source-side reduction is available to the reserve product only after the migration completion condition in $\mathcal E_t^{\mathrm{res}}$ has been met. The response window and deadline exclude transfers that cannot deliver reserve in time.

Considering these constraints, the maximum reserve capacity optimization
model for cross-regional virtual reserve services is:

$$
\max_x R_{\mathrm{virtual}}^{i\leftarrow j}(t)=R_{\mathrm{release}}^i(t)\qquad (14)
$$

subject to:

$$
s y_{u\to v,t}\Delta t\le B_{uv,t}\Delta t,\quad
0\le B_{uv,t}\le\overline B_{uv}\qquad (15)
$$

$$
\sum_{u:(u,v)\in\mathcal E_t^{\mathrm{res}}}y_{u\to v,t}
\le\overline p_v-p_{v,t}^{\mathrm{base}},\quad v\in V_j\qquad (16)
$$

$$
\sum_{v\in V_j}\left[\alpha_{v,t\prime}\sum_{(u,h)\in\mathcal A_{v,t\prime}}y_{u\to v,h}+P_{v,t\prime}^{\mathrm{mig}}\right]\le\sum_{g\in G_j}R_{g,t\prime}^{\mathrm{gen}},\quad\forall t\prime\qquad (17)
$$

$$
\sum_{v:(u,v)\in\mathcal E_t^{\mathrm{res}}}y_{u\to v,t}
\le\sum_{d=0}^{D}q_{u,t}^{(d)},\quad u\in U_i\qquad (18)
$$

$$
y_{u\to v,t}\ge0,\quad (u,v)\in\mathcal E_t^{\mathrm{res}},
\qquad y_{u\to v,t}=0,\quad (u,v)\notin\mathcal E_t^{\mathrm{res}}\qquad (19)
$$

Here $p_{v,t}^{\mathrm{base}}$ is the destination's pre-migration processing rate.
Equations (3a)--(5b) and the common deadline also apply to this optimization.
Consequently, adding queue, completion, and deadline constraints can only
shrink or preserve the feasible set: the calculated virtual reserve capacity
cannot increase when all other inputs are fixed. If the response window is
long relative to migration time, the optimum may be unchanged; if it is too
short, some paths cannot provide immediate reserve at all.

# 3 Virtual Reserve Service Design Based on Spatially Transferable Data Center Loads

## 3.1 Product Design

This paper proposes a cross-regional virtual reserve consortium (CRVRC)
business model that participates in the reserve market through a joint
quantity--price bidding mechanism.

### 3.1.1 Organizational Structure of the CRVRC

The CRVRC consists of a data center operator (DCO) and a reserve
generation operator in region $j$ (GO--$j$). The DCO owns data center
facilities in both regions $i$ and $j$. Contracts within the consortium
define the rights and responsibilities of each participant.

The DCO provides the transferable task rate
$\sum_{u \in U_i}\sum_{v \in V_j} y_{u \to v,t}$
from the data center set ${U_i}$ in region $i$ to the data center set
${V_j}$ in region $j$. It receives migrated tasks in region $j$,
provides bandwidth resources ${\overline{B}_{uv}}$, implements data
migration, guarantees service quality, shares reserve service revenue,
and bears migration and operating costs.

GO--$j$ provides generation reserve capacity
$\sum_{g \in G_j} R_{g,t}^{\mathrm{gen}}$ to support the
increased power load in region $j$. It helps ensure secure grid
operation, shares reserve service revenue, and receives reserve capacity
payments.

### 3.1.2 Joint Quantity--Price Bidding Mechanism

The CRVRC participates in the reserve market of region $i$ as a unified
entity. Its quantity and price bids follow the principles below.

First, for the joint quantity constraint, the declared reserve capacity
$R_{{\mathrm{bid}}}^{i \leftarrow j}\left( t \right)$ of the consortium must
satisfy the solution of
Equation (14):

$$
R_{{\mathrm{bid}}}^{i \leftarrow j}\left( t \right) \le R_{{\mathrm{virtual}}}^{i \leftarrow j{\mathrm{*}}}\left( t \right)\qquad (20)
$$

where $R_{{\mathrm{virtual}}}^{i \leftarrow j{\mathrm{*}}}\left( t \right)$ is
the optimal solution of
Equation (14), subject to Equations (15)--(19).

Second, for tiered quantity--price bidding, the consortium submits a
reserve capacity--price curve for period $t$ to the dispatcher for
market clearing:

$$
{\mathrm{Curv}}{{\mathrm{e}}_m}\left( t \right) = \{ \left( {R_m^k\left( t \right),\lambda _m^k\left( t \right)} \right)\mid k = 1,2, \ldots ,{K_m}\}\qquad (21)
$$

where $R_m^k\left( t \right)$ is the cumulative reserve capacity of tier
$k$ of consortium $m$, and $\lambda _m^k\left( t \right)$ is the
corresponding bid price.

# 4 Pricing Method for Virtual Reserve Services

## 4.1 Comprehensive Cost Analysis of Virtual Reserve Services

The total cost of cross-regional virtual reserve services consists of data center migration cost, opportunity cost, risk cost, and reserve generation cost. For scheduling decisions $x$ comprising migration arrangements, committed reserve quantities, and their associated processing arrangements, the total cost over the batch scheduling horizon is:

$$
C_{\mathrm{total}}(x)
=\sum_{\tau=t_0}^{t_D}\left[C_{\mathrm{mig}}(\tau,x)+C_{\mathrm{gen}}(\tau,x)\right]
+C_{\mathrm{opp}}^{\mathcal T}+C_{\mathrm{risk}}(x).
\qquad (22)
$$

Here $C_{\mathrm{mig}}(\tau,x)$ is the additional electricity cost of migration operations at the source and destination data centers; $C_{\mathrm{opp}}^{\mathcal T}$ is the best conventional demand-response revenue forgone by choosing virtual reserve, charged once over the scheduling horizon; $C_{\mathrm{risk}}(x)$ is the risk cost of failing to complete tasks by their deadline, obtained by mapping the CVaR of the number of unfinished tasks to a monetary cost and charged once per batch; and $C_{\mathrm{gen}}(\tau,x)$ is the reserve generation cost paid by the CRVRC to generation operators for purchasing reserve services. All cost terms are in CNY. The opportunity-cost and risk-cost calculations are detailed below.

This paper evaluates a single data-center resource pool already committed to virtual reserve. Conventional demand-response revenue is calculated separately as the opportunity-cost reference. The model does not combine the two services or combine opposite-direction regulation actions. A reserve participant therefore forgoes the best revenue it could have earned by participating in conventional demand response without cross-regional migration. Let $\boldsymbol{\gamma}$ denote the conventional demand-response scheduling decisions. Its revenue over the scheduling horizon is

$$
\Pi_{\mathrm{DR}}(\boldsymbol{\gamma})
=\sum_{\tau\in\mathcal T}\sum_{w\in U_i\cup V_j}
\left[\lambda_{w,\tau}^{\downarrow}R_{w,\tau}^{\downarrow}(\boldsymbol{\gamma})
+\lambda_{w,\tau}^{\uparrow}R_{w,\tau}^{\uparrow}(\boldsymbol{\gamma})\right]\Delta t.\qquad (22f)
$$

Here $R^{\downarrow}$ and $R^{\uparrow}$ are the eligible downward and upward demand-response power, respectively, in MW; $\lambda^{\downarrow}$ and $\lambda^{\uparrow}$ are the corresponding energy-based compensation prices in CNY/MWh. The demand-response revenue is in CNY. The response quantities must satisfy the applicable program baseline, task, and capacity constraints. The feasible set enforces one response direction for the pool in each interval:

$$
\sum_{w\in U_i\cup V_j}R_{w,\tau}^{\downarrow}
\le \overline R_{\tau}^{\downarrow}b_{\tau},\qquad
\sum_{w\in U_i\cup V_j}R_{w,\tau}^{\uparrow}
\le \overline R_{\tau}^{\uparrow}(1-b_{\tau}),\qquad
b_{\tau}\in\{0,1\}.\qquad (22g)
$$

Here $b_{\tau}=1$ selects downward response and $b_{\tau}=0$ selects upward response; $\overline R_{\tau}^{\downarrow}$ and $\overline R_{\tau}^{\uparrow}$ are the pool's feasible response-power limits. The conventional demand-response reference does not combine opposite-direction actions in the same interval.

The best conventional demand-response revenue without cross-regional migration is the revenue forgone by choosing virtual reserve:

$$
C_{\mathrm{opp}}^{\mathcal T}=V_{\mathrm{DR}}^{0}=\max_{\boldsymbol{\gamma}\in\mathcal Z_0}\Pi_{\mathrm{DR}}(\boldsymbol{\gamma}).\qquad (22h)
$$

Here $\mathcal Z_0$ is the feasible set for the same centers and workload participating only in conventional demand response without cross-regional migration. It retains task-arrival, processing-capacity, queue, and deadline constraints and permits nonparticipation.

The resource pool is already committed to virtual reserve. Thus $C_{\mathrm{opp}}^{\mathcal T}$ is a horizon-level cost in CNY, charged once for the pool. It is not multiplied by migrated task volume, transmission path, or scheduling period. The conventional demand-response revenue used to calculate this forgone value is not also credited to the virtual-reserve schedule.

The reference decisions $\boldsymbol{\gamma}$ are optimized separately to obtain $V_{\mathrm{DR}}^{0}$; they are not executed alongside the virtual-reserve decisions $x$.


The deadline-risk term is charged once per batch. For $x$ comprising migration arrangements, committed reserve quantities, and their associated processing arrangements, define the deadline-violation loss as
$$
H(x,\xi)=\Delta t\sum_{u\in U}\sum_{\tau=t_0}^{t_D}
\left[a_{u,\tau}(\xi)-p_{u,\tau}(x,\xi)\right]\ge0,
\qquad H_\ell(x)=H(x,\xi_\ell).\qquad (22a)
$$

Here $\xi$ denotes random external-arrival prediction errors, and $\xi_\ell$ is sample $\ell$. The corresponding realized processing rates must follow the same task-conserving scheduling constraints and information available to the schedule; they are not independent unconstrained rates selected to reduce the loss. Under simultaneous arrivals within a batch, its task volume is observed at arrival; this does not assume advance knowledge of unrelated future uncertainties. Processing limits are deterministic.

$H(x,\xi)$ measures the number of unfinished tasks across all modeled centers at the end of deadline slot $t_D$, in tasks. It is cumulative external arrivals minus cumulative actual completions, not a single-center, single-slot response-time margin. When $H>0$ the batch deadline is violated; when $H=0$ all tasks have completed on time. The batch has no pre-release backlog. Both sums cover the same batch; internal transfers are never counted as new submissions, and a completed task is never counted twice. Tasks still queued, executing without completion, or in transit at the deadline are unfinished and included in the cumulative difference. No new in-transit decision variable is required. Queue and in-transit inventories provide a conservation check for this definition.

The nominal schedule satisfies Equation (3e). Uncertain samples need not satisfy terminal clearing: they retain nonnegative unfinished quantities and are controlled by risk tolerance and monetary penalties. Following the sample CVaR reformulation in Han et al. (2026), with equal-weight samples and confidence level $\theta\in(0,1)$,

$$
\operatorname{CVaR}_{\theta}(H)=\min_{\eta,\boldsymbol z}
\left\{\eta+\frac{1}{(1-\theta)L}\sum_{\ell=1}^{L}z_\ell
\;\middle|\;
\begin{aligned}
z_\ell&\ge H_\ell(x)-\eta,\\
z_\ell&\ge0,\quad \ell=1,\ldots,L
\end{aligned}\right\}.\qquad (22b)
$$

The risk tolerance is an explicit constraint:

$$
\operatorname{CVaR}_{\theta}(H)\le\psi.
$$

Its equivalent sample feasibility formulation is

$$
\left\{\begin{aligned}
\eta+\frac{1}{(1-\theta)L}\sum_{\ell=1}^{L}z_\ell&\le\psi,\\
z_\ell&\ge H_\ell(x)-\eta,\quad \ell=1,\ldots,L,\\
z_\ell&\ge0,\quad \ell=1,\ldots,L.
\end{aligned}\right.\qquad (22c)
$$

Here $\eta$ is a quantile-threshold decision variable for deadline-unfinished-task loss; at a minimum of Equation (22b), it can be chosen as the VaR at confidence level $\theta$, namely a $\theta$-quantile of the loss distribution. The variable $z_\ell$ is the nonnegative excess loss in sample $\ell$, and $\psi\ge0$ is the maximum acceptable tail-average unfinished-task count. All three are in tasks. This constraint limits loss at the already specified deadline; it neither changes the deadline nor bounds each individual sample by $\psi$, and it does not bound lateness duration. For example, at $\theta=0.95$, it limits the mean loss in the worst 5% tail, with the usual fractional weighting at empirical quantile boundaries.

The monetary mapping is

$$
C_{\mathrm{risk}}(x)=\kappa\,\operatorname{CVaR}_{\theta}(H(x)),\qquad \kappa\ [\mathrm{CNY/task}].\qquad (22d)
$$

Here $H(x)$ denotes the loss distribution represented by the fixed samples $\{H_\ell(x)\}_{\ell=1}^{L}$. CVaR aggregates these sample losses, so $C_{\mathrm{risk}}$ is written as a function of the scheduling decisions $x$ only and is in CNY. The positive penalty $\kappa$ represents contractual compensation or business loss per overdue task. With this positive risk term in a cost-minimization objective, the auxiliary CVaR expression is minimized to the sample CVaR value. Deadline loss is evaluated once per batch. Larger penalties increase the cost assigned to a given loss; the direction and magnitude of changes in optimized capacity or prices require recalculation.

## 4.2 Joint Pricing Model for Data Centers and Reserve Generators

Migration cost comprises only the additional electricity consumed by migration operations at the source and destination data centers. Intermediate-network charges are included in a fixed communication package, with no additional package charge assumed for the modeled transfers. No separate intermediate-network energy charge or migration-action fee is included.

$$
C_{\mathrm{mig}}(\tau,x)
=\sum_{(u,v)\in\mathcal E}\left[
\pi_{u,\tau}E_{uv,\tau}^{\mathrm{send}}(x)
+\pi_{v,\tau}E_{uv,\tau}^{\mathrm{recv}}(x)\right].
\qquad (22i)
$$

Here $\pi_{u,\tau}$ and $\pi_{v,\tau}$ are the endpoint electricity prices in CNY/kWh. Energy uses the facility-level convention in Equation (2), and cost is in CNY. Normal task-computation energy is not charged again in this term; deadline losses are represented by the risk cost.

Following the endpoint migration-energy modeling approach of [De Maio et al. (2016)](#ref-demaio2016), this paper adopts a simplified energy-per-data-volume relation:

$$
\left\{\begin{aligned}
\sum_{\tau\in\mathcal T}E_{uv,\tau}^{\mathrm{send}}(x)
&=\varepsilon_{uv}^{\mathrm{send}}\sum_{t\in\mathcal T}S_{uv,t}(x),\\
\sum_{\tau\in\mathcal T}E_{uv,\tau}^{\mathrm{recv}}(x)
&=\varepsilon_{uv}^{\mathrm{recv}}\sum_{t\in\mathcal T}S_{uv,t}(x).
\end{aligned}\right.\qquad (22j)
$$

Here $\mathcal T=\{t_0,\ldots,t_D\}$ is the batch scheduling horizon; $S_{uv,t}$ is the actual transferred data volume in GB defined in Equation (5). The coefficients $\varepsilon_{uv}^{\mathrm{send}}$ and $\varepsilon_{uv}^{\mathrm{recv}}$ are additional facility-level energy per transferred GB, in kWh/GB, including facility overhead. This linear relation is a modeling simplification; its coefficients require calibration for the equipment and migration procedure. Energy is nonnegative and assigned only to slots in which checkpoint saving, sending, receiving, or restoration actually occurs. The temporal allocation follows the migration procedure rather than being a free decision that can shift energy arbitrarily to low-price slots. Zero migration entails zero additional energy, and each transfer is charged once across its occupied slots. Neither coefficient includes normal task-computation energy.

Because the reliability of virtual reserve services decreases as capacity
increases, operators adopt tiered pricing. The consortium-level opportunity cost is charged once in its first accepted DCO tier; it is not repeated for each data center, path, or tier. For each tier $k$, the marginal bid includes migration cost, the one-time opportunity-cost allocation, and incremental CVaR risk cost:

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

The migration-cost increment covers all changes in sending and receiving energy over the scheduling horizon caused by tier $k$. Its reserve increment is the net power reduction in Equations (8)–(9). Only tiers with $\Delta R_{\mathrm{DCO}}^k(t)>0$ form valid bids.

Here $k_0$ is the first accepted tier across the consortium, so the entire opportunity cost is included once and $\Delta C_{\mathrm{opp}}^{k}=0$ for all other tiers. This bid allocation represents the same opportunity cost already included in Equation (22), not an additional cost to be counted again in the total-cost objective. For a tier comparison, $x^{k-1}$ and $x^k$ denote complete horizon schedules before and after adding tier $k$ in period $t$, with other periods' reserve quantities fixed and the same uncertainty samples used. Reevaluate the horizon risk once; do not add the full batch risk to every tier. Prices are in CNY/MWh, hence the denominator is $\Delta R\Delta t$. A marginal risk increment is not assumed to be positive. The given one-hour baseline results are retained without being used to validate the new model.

For DCO tiered pricing, the same data center $u$ may appear in multiple
transmission paths. The construction of tiers must therefore consider
the cumulative occupation of each data center.

<figure id="fig:1" data-latex-placement="H">
<img src="Figures/figure-1.png" style="width:9.2cm" />
<figcaption>Flowchart of the tiered pricing mechanism for DCO
services.<span id="fig:1" data-label="fig:1"></span></figcaption>
</figure>

As shown in Figure [1](#fig:1), $N$ is the number of transmission paths. Nominal available queue quantity and receiving headroom are used to construct preliminary tiers:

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

Here $\overline y_{u_k}^{\mathrm{out},k}(t)$ and $\overline y_{v_k}^{\mathrm{in},k}(t)$ are the remaining outbound capability of center $u_k$ and receiving capability of center $v_k$ in tier $k$, respectively, both in tasks/h. The nominal processing rate before adding these tiers is $p_{v_k,t}^{\mathrm{base}}$. The path-rate limit $\overline y_{u_k\to v_k}$ follows from task size and physical bandwidth. Preliminary headroom is not sufficient for delayed arrivals: the complete schedules for all tiers must also satisfy destination capacity in their actual arrival slots, queue conservation, the response window, and the nominal deadline. The indicator equals one when its condition holds and zero otherwise.

For GO--$j$ tiered pricing, each unit $g \in {G_j}$ divides its reserve
capacity into several tiers according to operating cost and capacity
constraints, forming a unit-level tiered bidding curve:

$$
{\mathrm{Curv}}{{\mathrm{e}}_g}\left( t \right) = \left\{ {\left( {\Delta R_g^n\left( t \right),\lambda _g^n\left( t \right)} \right)|n = 1,2, \ldots ,{N_g}} \right\}\qquad (23)
$$

where $\Delta R_g^n\left( t \right)$ is the incremental reserve capacity
of unit $g$ in tier $n$;
$\lambda _g^n\left( t \right) = {C_{{\mathrm{gen}}}}\left( t \right)$ is the
unit reserve cost of tier $n$; and
$\lambda _g^1\left( t \right) \le \lambda _g^2\left( t \right) \le  \cdots  \le \lambda _g^{{N_g}}\left( t \right)$,
meaning that tier prices are nondecreasing.

<figure id="fig:2" data-latex-placement="H">
<img src="Figures/figure-2.png" style="width:11cm" />
<figcaption>Flowchart of the tiered pricing mechanism for GO–$j$ services.</figcaption>
</figure>

As shown in Figure [2](#fig:2){reference-type="ref" reference="fig:2"},
$K_{\mathrm{GO}-j} = \sum_{g \in G_j} N_g$ is the total number of tiers, and
$\tau_k = (g_k, n_k, \Delta R_k, \lambda_k)$
denotes the unit, internal tier index, incremental capacity, and unit
cost corresponding to tier $k$.

For the CRVRC tiered pricing, the capacity tiers in the DCO and GO--$j$
quantity--price curves are not in one-to-one correspondence. A curve
aggregation algorithm is therefore required to build a unified
quantity--price curve for the consortium.

<figure id="fig:3" data-latex-placement="H">
<img src="Figures/figure-3.png" style="width:11cm" />
<figcaption>Flowchart of the tiered pricing mechanism for the
consortium.<span id="fig:3" data-label="fig:3"></span></figcaption>
</figure>

As shown in Figure [3](#fig:3){reference-type="ref" reference="fig:3"},
${K_m} \le {K_{{\mathrm{DCO}}}} + {K_{{\mathrm{GO - j}}}} + 1$ is the number of
distinct breakpoints after deduplication.
$\lambda _{{\mathrm{DCO}}}\left( {{b_k},t} \right) = \lambda _{{\mathrm{DCO}}}^i\left( t \right)$
and
$\lambda _{{\mathrm{GO - j}}}\left( {{b_k},t} \right) = \lambda _{{\mathrm{GO - j}}}^j\left( t \right)$
are the marginal costs of the DCO and GO--$j$ at capacity ${b_k}$,
respectively. They satisfy
$R_{{\mathrm{DCO}}}^{i - 1}\left( t \right) < {b_k} \le R_{{\mathrm{DCO}}}^i\left( t \right)$
and
$R_{{\mathrm{GO - j}}}^{j - 1}\left( t \right) < {b_k} \le R_{{\mathrm{GO - j}}}^j\left( t \right)$,
respectively. $\lambda _{{\mathrm{profit}}}^k\left( t \right)$ is the profit
margin of the consortium in tier $k$; $R_m^k\left( t \right) = {b_k}$ is
the cumulative reserve capacity in tier $k$; and ${K_m}{\mathrm{'}}$ is the
number of valid tiers satisfying the capacity constraint. The tiered
bids satisfy
$\lambda _m^1\left( t \right) \le \lambda _m^2\left( t \right) \le  \cdots  \le \lambda _m^{{K_m}{\mathrm{'}}}\left( t \right)$.

If consortium $m$ clears capacity $r_m^k\left( t \right)$ in tier $k$,
the revenue of that tier is:

$$
R_{\mathrm{revenue}}^{m,k}(t)
= \lambda_{\mathrm{clear}}(t)\, r_m^k(t)\Delta t
\qquad (24)
$$

where ${\lambda _{{\mathrm{clear}}}}\left( t \right)$ is the uniform market
clearing price in CNY/MWh; cleared MW multiplied by $\Delta t$ h gives the paid reserve quantity in MWh.

Assuming a perfectly competitive market, all parties bid based on cost.
The tier-$k$ revenue of the DCO and GO--$j$ is allocated according to
their cost contribution ratios:

$$
\begin{aligned}
R_{\mathrm{revenue}}^{\mathrm{DCO},m,k}(t)
  &= \phi_1^{m,k} R_{\mathrm{revenue}}^{m,k}(t), \\
R_{\mathrm{revenue}}^{\mathrm{GO}-j,m,k}(t)
  &= \phi_2^{m,k} R_{\mathrm{revenue}}^{m,k}(t).
\end{aligned}
\qquad (25)
$$

where $\phi _1^{m,k} + \phi _2^{m,k} = 1$.

The allocation coefficients of tier $k$ are:

$$
\begin{aligned}
\phi_1^{m,k}
  &= \frac{\lambda_{\mathrm{DCO}}(b_k,t)}
          {\lambda_{\mathrm{DCO}}(b_k,t)+\lambda_{\mathrm{GO}-j}(b_k,t)}, \\
\phi_2^{m,k}
  &= \frac{\lambda_{\mathrm{GO}-j}(b_k,t)}
          {\lambda_{\mathrm{DCO}}(b_k,t)+\lambda_{\mathrm{GO}-j}(b_k,t)}.
\end{aligned}
\qquad (26)
$$

The total revenue of each party in the consortium is:

$$
\begin{aligned}
R_{\mathrm{revenue}}^{\mathrm{DCO},m}(t)
  &= \sum_{k=1}^{K'_m} R_{\mathrm{revenue}}^{\mathrm{DCO},m,k}(t), \\
R_{\mathrm{revenue}}^{\mathrm{GO}-j,m}(t)
  &= \sum_{k=1}^{K'_m} R_{\mathrm{revenue}}^{\mathrm{GO}-j,m,k}(t).
\end{aligned}
\qquad (27)
$$

# 5 Simulation Analysis

## 5.1 Simulation Model Design

To verify the economics of cross-regional virtual reserve services, a
two-region virtual reserve simulation model is constructed ([Gao et
al.]{.nocase} 2025; [Zou et al.]{.nocase} 2024).

Assume that $M$ cross-regional virtual reserve consortia
$\mathcal{M} = \left\{ {1,2, \ldots ,M} \right\}$ and $N$ traditional
reserve generating units in region $i$,
$G_{{\mathrm{trad}}}^i = \left\{ {1,2, \ldots ,N} \right\}$, participate in
market bidding. Only virtual reserve services from region $j$ to region
$i$ are considered. After all participants submit tiered bidding curves,
market clearing is optimized by minimizing the total cost in region $i$
(Zhang 2021).

The objective function of the simulation model is:

$$
\min \left[
  \sum_{m \in \mathcal{M}} \sum_{k=1}^{K_m}
  \lambda_m^k(t) r_m^k(t)
  + \sum_{g \in G_{\mathrm{trad}}^i} \sum_{n=1}^{N_g}
  \lambda_g^n(t) r_g^n(t)
\right]
\qquad (28)
$$

where $\mathcal{M}$ is the set of all CRVRCs; $r_m^k\left( t \right)$
and $\lambda _m^k\left( t \right)$ are the cleared reserve capacity and
bid price of tier $k$ of consortium $m$, respectively;
$G_{{\mathrm{trad}}}^i$ is the set of traditional reserve generating units
in region $i$; and $\lambda _g^n\left( t \right)$ and
$r_g^n\left( t \right)$ are the unit reserve cost and reserve capacity
of tier $n$ of traditional reserve unit $g$, respectively.

The constraints are:

$$
\sum_{m \in \mathcal{M}} \sum_{k=1}^{K_m} r_m^k(t)
+ \sum_{g \in G_{\mathrm{trad}}^i} \sum_{n=1}^{N_g} r_g^n(t)
\ge D_i^{\mathrm{res}}(t)
\qquad (29)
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

where $D_i^{{\mathrm{res}}}\left( t \right)$ is the reserve demand of region
$i$ at time $t$; $R_m^k\left( t \right)$ is the cumulative reserve
capacity of tier $k$ of consortium $m$;
$R_m^{{\mathrm{max}}}\left( t \right) = {\mathrm{min}}\left\{ {R_{{\mathrm{DCO,m}}}^{{K_{{\mathrm{DCO,m}}}}}\left( t \right),R_{{\mathrm{GO - j}}}^{{K_{{\mathrm{GO - j}}}}}\left( t \right)} \right\}$
is the maximum available reserve capacity of the consortium; and
$\Delta R_g^n\left( t \right)$ is the maximum available reserve capacity
of tier $n$ of traditional reserve unit $g$ at time $t$.

The clearing price is:

$$
{\lambda _{{\mathrm{clear}}}}\left( t \right) = \max \{ \mathop {{\mathrm{max}}}\limits_{m,k:r_m^k > 0} \lambda _m^k\left( t \right),\mathop {{\mathrm{max}}}\limits_{g,n{\mathrm{: }}r_g^n > 0} \lambda _g^n\left( t \right)\}\qquad (34)
$$

The revenue obtained by winning consortium $m$ in tier $k$ is:

$$
R_{{\mathrm{revenue}}}^{m,k}\left( t \right) = {\lambda _{{\mathrm{clear}}}}\left( t \right) \cdot r_m^k\left( t \right)\qquad (35)
$$

## 5.2 Simulation Scenario Settings

The following scenarios, figures, tables, and numerical conclusions are
retained as baseline results from the original deterministic model. The
simulation code has not been changed and these values do not validate the new
queue, migration-completion, deadline, or CVaR equations. Those additions can
reduce feasible reserve capacity and increase bid prices, but their numerical
magnitude must be established by a future recalculation with task-size,
distance, bandwidth, deadline, uncertainty-sample, $\theta$, and $\kappa$
inputs.

The scenario settings are shown in
Table [1](#tab:scenario-settings){reference-type="ref"
reference="tab:scenario-settings"}, and the ranges of key parameters are
shown in Table [2](#tab:parameter-ranges){reference-type="ref"
reference="tab:parameter-ranges"}. Detailed parameter settings are
provided in Appendix [7](#app:parameters){reference-type="ref"
reference="app:parameters"}. The reserve demand is uniformly set to 100
MW, and $\lambda _{{\mathrm{profit}}}^k\left( t \right)$ is uniformly set to
0.5.

::: {#tab:scenario-settings}
  **Scenario**            **Setting**

---

  Scenario 1 (baseline)   Traditional suppliers S1 and S2 participate.
  Scenario 2              CRVRC--1 and traditional supplier S1 participate.
  Scenario 3              CRVRC--1, CRVRC--2, CRVRC--3, and traditional supplier S1 participate; CRVRC--1 is the same as in Scenario 2.

  : Scenario settings.
:::

::: {#tab:parameter-ranges}
  **Parameter**                                            **Range**

---

  $\Delta R_g^n$ of traditional supplier units (MW)        15--22
  $\lambda _g^n$ of traditional supplier units (CNY/MWh)   24--80
  ${\overline{p}_u}$ of data centers (tasks/h)             60,000--200,000
  ${\alpha _u}$ of data centers (MW/(task/h))              0.00040--0.00050
  ${p_{u,t}^{\mathrm{base}}}$ of data centers (tasks/h)         40,000--60,000
  ${\overline{y}_{u \to v}}$ of data centers (tasks/h)     50,000--80,000
  $C_{{\mathrm{mig}}}^{u,v}$ of data centers (CNY/task)        0.0015--0.0022
  Legacy $C_{{\mathrm{opp}}}^{u,v}$ of data centers (CNY/task)        0.0047--0.0050
  Legacy $C_{{\mathrm{risk}}}^{u,v}$ (CNY/task)                0.00005

  : Ranges of key parameters.
:::

The legacy risk coefficient in Table 2 is reported solely to reproduce the
baseline curves. In the extended formulation it is replaced by the CVaR
mapping in Equation (22d), and the path-rate limits $\overline y_{u\to v}$
must be obtained from task size and physical link bandwidth through Equation
(1).

## 5.3 Simulation Results

### 5.3.1 Scenario 1: Market Clearing Results in the Baseline Scenario

<figure id="fig:4" data-latex-placement="H">
<img src="Figures/figure-4.png" style="width:11.5cm" />
<figcaption>Traditional reserve supply curve.<span id="fig:4"
data-label="fig:4"></span></figcaption>
</figure>

<figure id="fig:5" data-latex-placement="H">
<img src="Figures/figure-5.png" style="width:11.5cm" />
<figcaption>Market clearing results in Scenario 1.<span id="fig:5"
data-label="fig:5"></span></figcaption>
</figure>

<figure id="fig:6" data-latex-placement="H">
<img src="Figures/figure-6.png" style="width:11.5cm" />
<figcaption>Cost and revenue analysis in Scenario 1.<span id="fig:6"
data-label="fig:6"></span></figcaption>
</figure>

As shown in Figures [4](#fig:4){reference-type="ref"
reference="fig:4"}--[6](#fig:6){reference-type="ref" reference="fig:6"},
the clearing price is 68 CNY/MWh. Units G1--1 and G1--2 of S1 clear 40
MW and 35 MW, respectively, accounting for 75% in total. Unit G2--1 of
S2 clears 25 MW, accounting for 25%. The total supplier revenue is CNY
6800, including CNY 5100 for S1 and CNY 1700 for S2. The total supplier
cost, here and below referring to cost bids, is CNY 5640, including CNY
4060 for S1 (72.8%) and CNY 1580 for S2 (27.2%). This scenario serves as
the baseline for comparing the effects of introducing virtual reserve
services.

### 5.3.2 Scenario 2: Market Clearing Results with a Single CRVRC

<figure id="fig:7" data-latex-placement="H">
<img src="Figures/figure-7.png" style="width:11.5cm" />
<figcaption>Total market supply curve in Scenario 2.<span id="fig:7"
data-label="fig:7"></span></figcaption>
</figure>

<figure id="fig:8" data-latex-placement="H">
<img src="Figures/figure-8.png" style="width:11.5cm" />
<figcaption>Market clearing results in Scenario 2.<span id="fig:8"
data-label="fig:8"></span></figcaption>
</figure>

As shown in Figure [7](#fig:7){reference-type="ref" reference="fig:7"},
when the reserve demand is 100 MW, the clearing price is 58.00 CNY/MWh.
CRVRC--1 clears its full capacity of 44.20 MW, and S1 clears 55.80 MW.
Thus, CRVRC--1 is cleared first, while S1 supplements the remaining
demand.

As shown in Figure [8](#fig:8){reference-type="ref" reference="fig:8"},
the total service cost is CNY 4661.60. CRVRC--1 and S1 bear costs of CNY
1745.2 and CNY 2916.4, respectively. The revenue of CRVRC--1 is CNY
2563.6, while the revenue of S1 is CNY 3236.4.

### 5.3.3 Scenario 3: Market Clearing Results with Multiple CRVRCs

<figure id="fig:9" data-latex-placement="H">
<img src="Figures/figure-9.png" style="width:11.5cm" />
<figcaption>Total market supply curve in Scenario 3.<span id="fig:9"
data-label="fig:9"></span></figcaption>
</figure>

<figure id="fig:10" data-latex-placement="H">
<img src="Figures/figure-10.png" style="width:11.5cm" />
<figcaption>Market clearing results in Scenario 3.<span id="fig:10"
data-label="fig:10"></span></figcaption>
</figure>

As shown in Figure [9](#fig:9){reference-type="ref" reference="fig:9"},
when the reserve demand is 100 MW, the clearing price is 43.01 CNY/MWh.
CRVRC--1 clears its full capacity of 44.20 MW, CRVRC--2 clears 35.80 MW,
CRVRC--3 clears 20.00 MW, and S1 does not clear. Compared with the
clearing price of 58 CNY/MWh in Scenario 2, competition among multiple
consortia reduces the clearing price by 14.99 CNY/MWh, corresponding to
a decrease of 25.8%.

As shown in Figure [10](#fig:10){reference-type="ref"
reference="fig:10"}, the costs and revenues of CRVRC--1 are CNY 1745.2
and CNY 1901.07, respectively; those of CRVRC--2 are CNY 1503.51 and CNY
1539.78, respectively; and those of CRVRC--3 are CNY 845.51 and CNY
860.21, respectively. The total system cost is CNY 4094.23, which is
12.2% lower than that in Scenario 2. However, marginal profits decline
across the three consortia, and CRVRC--2 and CRVRC--3 approach zero
profit. This indicates that competition among consortia significantly
compresses profit margins, while the high bid of S1 causes it to be
fully displaced from the market. Traditional reserves therefore face
displacement risk when virtual reserve supply is sufficient.

# 6 Conclusions

This paper proposes a cross-regional virtual reserve service supplied by
computing centers that primarily execute checkpointable training, batch
inference, genetic testing, rendering, and related tasks. The extended model
links task rates and GB-scale data volumes to processing capacity, physical
bandwidth, scheduling duration, queue state, migration completion, and a
common deadline. A sample CVaR formulation maps unfinished tasks at the
deadline into an explicit monetary risk cost for tiered bids.

The queue, transmission, and deadline constraints narrow the feasible set of
spatial migration. They therefore cannot increase virtual reserve capacity
with all other inputs fixed. They have little or no effect when links and the
reserve response window are ample, but can remove slow paths entirely when an
immediate response is required. CVaR pricing can also raise a consortium's
bid when additional migration exposes more deadline-sensitive tail loss.

The retained simulations demonstrate only the economics of the original
deterministic baseline. Quantifying the capacity and price changes caused by
the extended model requires rerunning the cases with physical communication,
deadline, and uncertainty parameters. Future work should perform that
recalculation and add power-flow and transmission-congestion constraints.

## Author Contributions

Conceptualization, J.Z., W.D. and P.Y.; methodology, J.L. and Z.Z.; software,
J.L., Y.W. and Z.Z.; validation, J.L., H.F., Q.W., Y.W. and Z.Z.; formal
analysis, J.L. and Z.Z.; investigation, J.L. and Z.Z.; resources, H.F., Q.W.
and P.Y.; data curation, J.L., H.F., Q.W. and Y.W.; writing---original draft
preparation, J.L. and Z.Z.; writing---review and editing, J.Z., J.L., H.F.,
Q.W., Y.W., W.D., Z.Z. and P.Y.; visualization, J.L., Y.W. and Z.Z.;
supervision, J.Z., W.D. and P.Y.; project administration, J.Z. and P.Y.;
funding acquisition, J.Z. All authors have read and agreed to the published
version of the manuscript.

## Funding

This research was funded by the Science and Technology Project of Guangdong
Power Grid Co., Ltd. (No. GDKJXM20250212 (038100KC25020001)).

## Institutional Review Board Statement

Not applicable.

## Informed Consent Statement

Not applicable.

## Data Availability Statement

No new data were created or analyzed in this study. Data sharing is not
applicable to this article.

## Acknowledgments

Not applicable.

## Conflicts of Interest

The authors declare no conflicts of interest. The funders had no role in the
design of the study; in the collection, analyses, or interpretation of data;
in the writing of the manuscript; or in the decision to publish the results.

## Data-Center Model Symbols

| Symbol | Definition | Unit |
|---|---|---|
| $t_0,t_D$ | Arrival and deadline slots of a given batch | slot index |
| $d$ | Elapsed slots since task release | dimensionless |
| $\xi,\xi_\ell$ | Arrival prediction error and sample $\ell$ | tasks/h |
| $\overline p_{u,t}$ | Given deterministic processing limit | tasks/h |
| $r_{u,t,\ell}^{(d)}$ | End-of-slot residual queue quantity | tasks/h |
| $H,H_\ell$ | Batch unfinished-task count at the deadline | tasks |
| $\eta,z_\ell,\psi$ | VaR threshold, tail excess, risk tolerance | tasks |
| $P_{u,t}^{\mathrm{mig}}$ | Additional facility-level migration power | MW |
| $E^{\mathrm{send}},E^{\mathrm{recv}}$ | Additional facility-level sending and receiving energy | kWh |
| $\varepsilon^{\mathrm{send}},\varepsilon^{\mathrm{recv}}$ | Additional facility-level energy per transferred data volume | kWh/GB |
| $\pi_{u,t}$ | Data-center electricity price | CNY/kWh |
| $\kappa$ | Penalty per overdue task | CNY/task |

## Abbreviations

| Abbreviation | Meaning                                   |
| ------------ | ----------------------------------------- |
| CRVRC        | Cross-regional virtual reserve consortium |
| CVaR         | Conditional value-at-risk                 |
| DCO          | Data center operator                      |
| GO           | Generation operator                       |
| IDC          | Internet data center                      |

# Appendix A. Simulation Parameters

**Table A1. Parameters of Supplier S1 in Scenario 1.**

::: tabularx
lCCC **Unit** & **Tier** & $\boldsymbol{\Delta R_g^n}$ **(MW)** &
$\boldsymbol{\lambda_g^n}$ **(CNY/MWh)**
G1--1 & 1 & 15 & 48
G1--1 & 2 & 15 & 52
G1--1 & 3 & 10 & 58
G1--2 & 1 & 20 & 54
G1--2 & 2 & 15 & 60
:::

**Table A2. Parameters of Supplier S2 in Scenario 1.**

::: tabularx
lCCC **Unit** & **Tier** & $\boldsymbol{\Delta R_g^n}$ **(MW)** &
$\boldsymbol{\lambda_g^n}$ **(CNY/MWh)**
G2--1 & 1 & 20 & 62
G2--1 & 2 & 20 & 68
G2--1 & 3 & 15 & 75
G2--2 & 1 & 15 & 72
G2--2 & 2 & 20 & 80
:::

**Table A3. Parameters of Data Center DCO--1 in Scenario 2.**

::: tabularx
lCCCC **Data Center** & **Region** & $\boldsymbol{\bar{p}_u}$
**(tasks/h)** & $\boldsymbol{\alpha_u}$ **(MW/(task/h))** &
$\boldsymbol{p_{u,t}^{\mathrm{base}}}$ **(tasks/h)**
$u_1$ & $i$ & 200000 & 0.00050 & 50000
$u_2$ & $i$ & 150000 & 0.00048 & 40000
$v_1$ & $j$ & 180000 & 0.00040 & 60000
$v_2$ & $j$ & 200000 & 0.00045 & 50000
:::

**Table A4. Transmission path parameters of DCO--1 in Scenario 2.**

::: tabularx
lCCCC **Path** & $\boldsymbol{\bar{y}_{u\to v}}$ **(tasks/h)** &
$\boldsymbol{C_{\mathrm{mig}}^{u,v}}$ **(CNY/task)** &
$\boldsymbol{C_{\mathrm{opp,legacy}}^{u,v}}$ **(CNY/task)** &
$\boldsymbol{C_{\mathrm{risk},legacy}^{u,v}}$ **(CNY/task)**
$(u_1,v_1)$ & 80000 & 0.0015 & 0.0050 & 0.00005
$(u_1,v_2)$ & 60000 & 0.0018 & 0.0050 & 0.00005
$(u_2,v_1)$ & 70000 & 0.0016 & 0.0048 & 0.00005
$(u_2,v_2)$ & 50000 & 0.0020 & 0.0048 & 0.00005
:::

**Table A5. Parameters of GO--j--1 in Scenario 2.**

::: tabularx
lCCC **Unit** & **Tier** & $\boldsymbol{\Delta R_g^n}$ **(MW)** &
$\boldsymbol{\lambda_g^n}$ **(CNY/MWh)**
$g_1$ & 1 & 15 & 24
$g_1$ & 2 & 15 & 28
$g_1$ & 3 & 10 & 32
$g_2$ & 1 & 20 & 26
$g_2$ & 2 & 15 & 30
:::

**Table A6. Parameters of Supplier S1 in Scenario 2.**

::: tabularx
lCCC **Unit** & **Tier** & $\boldsymbol{\Delta R_g^n}$ **(MW)** &
$\boldsymbol{\lambda_g^n}$ **(CNY/MWh)**
G1--1 & 1 & 15 & 48
G1--1 & 2 & 15 & 52
G1--1 & 3 & 10 & 58
G1--2 & 1 & 20 & 54
G1--2 & 2 & 15 & 60
:::

**Table A7. Parameters of Data Center DCO--2 in Scenario 3.**

::: tabularx
lCCCC **Data Center** & **Region** & $\boldsymbol{\bar{p}_u}$
**(tasks/h)** & $\boldsymbol{\alpha_u}$ **(MW/(task/h))** &
$\boldsymbol{p_{u,t}^{\mathrm{base}}}$ **(tasks/h)**
$u_3$ & $i$ & 180000 & 0.00047 & 45000
$u_4$ & $i$ & 160000 & 0.00050 & 50000
$v_3$ & $j$ & 200000 & 0.00042 & 55000
$v_4$ & $j$ & 190000 & 0.00048 & 60000
:::

**Table A8. Transmission path parameters of DCO--2 in Scenario 3.**

::: tabularx
lCCCC **Path** & $\boldsymbol{\bar{y}_{u\to v}}$ **(tasks/h)** &
$\boldsymbol{C_{\mathrm{mig}}^{u,v}}$ **(CNY/task)** &
$\boldsymbol{C_{\mathrm{opp,legacy}}^{u,v}}$ **(CNY/task)** &
$\boldsymbol{C_{\mathrm{risk},legacy}^{u,v}}$ **(CNY/task)**
$(u_3,v_3)$ & 75000 & 0.0016 & 0.0047 & 0.00005
$(u_3,v_4)$ & 65000 & 0.0019 & 0.0047 & 0.00005
$(u_4,v_3)$ & 70000 & 0.0017 & 0.0050 & 0.00005
$(u_4,v_4)$ & 60000 & 0.0021 & 0.0050 & 0.00005
:::

**Table A9. Parameters of GO--j--2 in Scenario 3.**

::: tabularx
lCCC **Unit** & **Tier** & $\boldsymbol{\Delta R_g^n}$ **(MW)** &
$\boldsymbol{\lambda_g^n}$ **(CNY/MWh)**
$g_3$ & 1 & 18 & 27
$g_3$ & 2 & 18 & 31
$g_3$ & 3 & 14 & 36
$g_4$ & 1 & 22 & 29
$g_4$ & 2 & 18 & 34
:::

**Table A10. Parameters of Data Center DCO--3 in Scenario 3.**

::: tabularx
lCCCC **Data Center** & **Region** & $\boldsymbol{\bar{p}_u}$
**(tasks/h)** & $\boldsymbol{\alpha_u}$ **(MW/(task/h))** &
$\boldsymbol{p_{u,t}^{\mathrm{base}}}$ **(tasks/h)**
$u_5$ & $i$ & 190000 & 0.00046 & 48000
$u_6$ & $i$ & 170000 & 0.00049 & 42000
$v_5$ & $j$ & 185000 & 0.00046 & 58000
$v_6$ & $j$ & 195000 & 0.00044 & 52000
:::

**Table A11. Transmission path parameters of DCO--3 in Scenario 3.**

::: tabularx
lCCCC **Path** & $\boldsymbol{\bar{y}_{u\to v}}$ **(tasks/h)** &
$\boldsymbol{C_{\mathrm{mig}}^{u,v}}$ **(CNY/task)** &
$\boldsymbol{C_{\mathrm{opp,legacy}}^{u,v}}$ **(CNY/task)** &
$\boldsymbol{C_{\mathrm{risk},legacy}^{u,v}}$ **(CNY/task)**
$(u_5,v_5)$ & 78000 & 0.0017 & 0.0046 & 0.00005
$(u_5,v_6)$ & 68000 & 0.0020 & 0.0046 & 0.00005
$(u_6,v_5)$ & 72000 & 0.0018 & 0.0049 & 0.00005
$(u_6,v_6)$ & 62000 & 0.0022 & 0.0049 & 0.00005
:::

**Table A12. Parameters of GO--j--3 in Scenario 3.**

::: tabularx
lCCC **Unit** & **Tier** & $\boldsymbol{\Delta R_g^n}$ **(MW)** &
$\boldsymbol{\lambda_g^n}$ **(CNY/MWh)**
$g_5$ & 1 & 20 & 28
$g_5$ & 2 & 18 & 33
$g_6$ & 1 & 16 & 30
$g_6$ & 2 & 16 & 35
$g_6$ & 3 & 12 & 40
$g_7$ & 1 & 22 & 32
$g_7$ & 2 & 20 & 38
:::

**Table A13. Parameters of traditional reserve Supplier S1 in Scenario 3.**

::: tabularx
lCCC **Unit** & **Tier** & $\boldsymbol{\Delta R_g^n}$ **(MW)** &
$\boldsymbol{\lambda_g^n}$ **(CNY/MWh)**
G1--1 & 1 & 15 & 48
G1--1 & 2 & 15 & 52
G1--1 & 3 & 10 & 58
G1--2 & 1 & 20 & 54
G1--2 & 2 & 15 & 60
G1--3 & 1 & 18 & 62
G1--3 & 2 & 17 & 68
G1--3 & 3 & 15 & 75
:::

# References

::: adjustwidth
-0cm
:::

::::::::::::::::: {#refs .references .csl-bib-body .hanging-indent}

<a id="ref-demaio2016"></a>

::: {#ref-demaio2016 .csl-entry}
De Maio, Vincenzo, Radu Prodan, Shajulin Benedict, and Gabor Kecskemeti. 2016.
"Modelling Energy Consumption of Network Transfers and Virtual Machine Migration."
*Future Generation Computer Systems* 56: 388–406.
https://doi.org/10.1016/j.future.2015.07.007.
:::

::: {#ref-ref4 .csl-entry}
[Cai, Zhi, Sai Dai, Hui Cui, et al.]{.nocase} 2023. "Provincial Reserve
Capacity Retention Scheme for Regional Power Grid (I): Mechanism
Design." *Proceedings of the CSEE* 43 (1): 61--69.
:::

::: {#ref-ref5 .csl-entry}
[Cai, Zhi, Qiang Ding, Hui Cui, et al.]{.nocase} 2023. "Provincial
Reserve Capacity Retention Scheme for Regional Power Grid (II):
Optimization Model." *Proceedings of the CSEE* 43 (3): 1037--47.
:::

::: {#ref-ref1 .csl-entry}
Dong, Zhenbin, Yirong Li, and Haisi Li. 2017. "Reserve Capacity
Allocation Considering Uncertainties of Wind Power Output and Demand
Response." *Power Demand Side Management* 19 (1): 29--34, 44.
:::

::: {#ref-ref12 .csl-entry}
[Gao, Delin, Song Yang, Xin Tian, et al.]{.nocase} 2025. "Collaborative
Optimal Scheduling of Port Logistics-Energy Flow Considering Reserve
Services in Electricity Market." *Port Operation*.
:::

::: {#ref-ref2 .csl-entry}
[Holttinen, Hannele et al.]{.nocase} 2012. "Methodologies to Determine
Operating Reserves Due to Increased Wind Power." *IEEE Transactions on
Sustainable Energy* 3 (4): 713--23.
:::

::: {#ref-ref3 .csl-entry}
[Li, Qunshan, Yang Wang, Mutao Huang, et al.]{.nocase} 2025. "Research
on Multi-Energy Joint Optimal Peak-Shaving Dispatching of Large Power
Grid Considering Reserve Optimization." *Water Resources and Power* 43
(10): 222--26.
:::

::: {#ref-han2026 .csl-entry}
Han, Jianpei, Ershun Du, Bojun Du, Yaowang Li, Jingrong Guo, Ning Zhang,
and Chongqing Kang. 2026. "Evaluating the Dispatchable Capacity of
Cross-Regional Data Center Clusters Toward Power System Operation."
*IEEE Transactions on Smart Grid*. https://doi.org/10.1109/TSG.2025.3623107.
:::

::: {#ref-ref8 .csl-entry}
Lindberg, Julia, Bernard C. Lesieutre, and Line A. Roald. 2022. "Using
Geographic Load Shifting to Reduce Carbon Emissions." *Electric Power
Systems Research* 212: 108586.
:::

::: {#ref-ref11 .csl-entry}
[Wan, Tong et al.]{.nocase} 2023. "Internet Data Centers Participating
in Electricity Network Transition Considering Carbon-Oriented Demand
Response." *Applied Energy* 329: 120305.
:::

::: {#ref-ref9 .csl-entry}
[Wu, Zhaoyuan et al.]{.nocase} 2023. "Incentivizing the Spatiotemporal
Flexibility of Data Centers Toward Power System Coordination." *IEEE
Transactions on Network Science and Engineering* 10 (3): 1766--78.
:::

::: {#ref-ref10 .csl-entry}
Yang, Ping, Shiyang Yu, and Feng Ren. 2024. "Collaborative Innovation
Framework of Computing Power and Electric Power." *Control Theory &
Applications* 41 (7): 1181--86.
:::

::: {#ref-ref7 .csl-entry}
[Yang, Ting et al.]{.nocase} 2021. "Carbon Management of
Multi-Datacenter Based on Spatio-Temporal Task Migration." *IEEE
Transactions on Cloud Computing* 11 (1): 1078--90.
:::

::: {#ref-ref14 .csl-entry}
Zhang, Peng. 2021. "Optimization Operation Method of Virtual Data Center
Clusters Considering Demand Response." PhD thesis, North China Electric
Power University.
:::

::: {#ref-zhu2023 .csl-entry}
Zhu, Lei, Shutan Wu, Haoyu Liu, Qi Wang, and Yi Tang. 2023.
"Spatio-Temporal Load Migration Potential of Data Centers: Evaluation and
Application." *Frontiers in Energy Research* 11: 1289275.
https://doi.org/10.3389/fenrg.2023.1289275.
:::

::: {#ref-ref6 .csl-entry}
[Zhang, Wenhan, Hailang Zhou, Peipei You, et al.]{.nocase} 2024.
"Research on Optimal Load Allocation Model of Data Center Workflow
Considering Bandwidth and Electricity Cost." *Power Demand Side
Management* 26 (3): 48--54.
:::

::: {#ref-ref13 .csl-entry}
[Zou, Peng, Xiaorui Cui, Xiran He, et al.]{.nocase} 2024. "Design and
Practice of Ancillary Service Market Mechanism for Power Reserve in
Shanxi Province." *Power System Technology* 48 (6): 2490--501.
:::
:::::::::::::::::
