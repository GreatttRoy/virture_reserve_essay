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

# 1. Introduction

## 1.1. Background and Problem Statement

The large-scale integration of renewable energy sources, such as wind and solar power, has increased the need for reserve services to address predefined contingencies and forecast errors in renewable generation and electricity demand [1,2]. Expanding local reserve supply entails additional capacity investment and operating costs, while cross-regional deployment of generation reserves is constrained by interconnection transfer capability. Transmission expansion is also subject to long development periods, substantial investment requirements, and limited rights of way. These constraints motivate the development of additional reserve options and more effective coordination of flexible resources across regions.

Meanwhile, the gradual opening of ancillary-service markets to distributed energy resources has created opportunities for demand-side flexibility to supplement conventional generation-side regulation [3]. Data centers can transfer selected computing tasks to other regions, thereby releasing electricity demand in a source region while computing and generation resources in a destination region accommodate the additional demand. By changing the spatial distribution of electricity consumption, task migration offers a new means of supplying reserves to regions constrained by transmission capacity. Its implementation depends not only on whether tasks can be migrated in time, but also on the coordination of source-side load reduction with destination-side generation support and on transaction and revenue-allocation arrangements for cross-regional resources. This paper therefore investigates the capacity relationships, transaction mechanism, and participation conditions for cross-regional virtual reserves jointly provided by data centers and generation resources.

## 1.2. Related Research

### 1.2.1. Data-Center Task Scheduling and Flexibility Assessment

Data centers can participate in power-system regulation by scheduling computing tasks and adjusting the operation of energy-consuming equipment. Aikema et al. [4] investigated the feasibility of data centers providing ancillary services, Wang et al. [5] used computational-load flexibility to provide frequency regulation, and Fu et al. [6] further assessed the frequency-regulation capability of data centers. Senga et al. [7] analyzed the effects of data-center load flexibility on power-system operating costs and carbon emissions.

Related research has expanded to the spatiotemporal scheduling of computing tasks. Yang et al. [8], Lindberg et al. [9], and Zhu et al. [10] examined carbon management, geographic load shifting, and migration potential under spatiotemporal task migration, respectively. Hogade et al. [11] incorporated energy and communication-network conditions into workload management, while Wang et al. [12] and Li et al. [13] incorporated computing-load shifting and flexible workload scheduling into integrated-energy scheduling and intraday optimal power flow, respectively. Han et al. [14] further considered data-transmission constraints and workload uncertainty to evaluate the dispatchable capacity of cross-regional data-center clusters.

Regarding the use of spatiotemporal task scheduling to adjust regional electricity demand, Wan et al. [15] incorporated the cross-data-center allocation of interactive workloads and the temporal scheduling of batch workloads into demand response and analyzed their effects on power-network transition and transmission-expansion planning. Both their study and this paper use the spatial flexibility of data centers to adjust loads across regions. Their spatial adjustment, however, is implemented mainly through the cross-center allocation of interactive requests, whereas this paper considers virtual reserves provided by migrating interruptible computing tasks that have already arrived. The latter requires explicit representations of transmission, queueing, and deadline completion to determine whether the required load reduction can be established and sustained within the reserve-response window.

In summary, previous studies have incorporated spatiotemporal task scheduling, communication constraints, and processing capability into data-center flexibility assessment and have considered how workload uncertainty affects dispatchable capacity. To address a regional reserve shortfall caused by a contingency or forecast error, task migration must establish a sustained load reduction within the specified response window; migratable task volume alone is therefore insufficient to determine available reserve capacity. Transmission, in-transit, queueing, and processing processes must be linked to deadline requirements, additional migration power consumption must be accounted for, and the relationship between migrated tasks and delivered capacity must be defined. These elements prevent deferred execution of unmigrated tasks or duplicate counting of the same task from being included in spatial virtual reserves and provide a basis for evaluating deliverable capacity.

### 1.2.2. Coordinated Regulation by Data Centers and Generation Resources

Coordinated regulation by data centers involves both task allocation among different centers and coordination with external parties. Acun et al. [16] proposed a framework for multiple data centers to participate collaboratively in demand response, and Zhang et al. [17] studied coordination between data centers and load aggregators. At the grid-operation level, Tsiligkaridis et al. [18] incorporated data-center flexibility into distributed economic dispatch, while Liu et al. [19] used bilevel coordination between data centers and the power grid to support critical-load restoration. These studies combine task and load adjustments at data centers with the operating decisions of other entities, thereby broadening the applications of data-center flexibility.

In summary, previous studies have combined data-center load adjustment with the operation of generation resources through multi-center cooperation and system-level coordinated dispatch. When local reserve is insufficient and cross-regional transmission capability is constrained, virtual reserves based on task migration require further clarification of the relationships among source-side load reduction, destination-side load increase, and supporting generator capacity. Available reserve capacity should be determined by considering generator headroom, ramping capability, and network constraints rather than solely from source-side load reduction.

### 1.2.3. Data-Center Market Participation, Strategic Behavior, and Revenue Allocation

Coordination among resources requires market transactions and revenue allocation to create incentives for participation, while the economic returns of data centers also depend on the interaction between their load decisions and electricity prices. Brenner et al. [20] studied the effects of strategic load shifting by large data centers on electricity-market efficiency. They showed that, under certain conditions, task transfer can alter generation dispatch and locational prices, reducing the data center's electricity expenditure while increasing total generation cost. Their findings demonstrate that data centers may use spatial flexibility to influence market prices.

When data centers and generation resources participate jointly in a market, joint bidding is needed to coordinate their different costs and capacity constraints. Mei et al. [21] incorporated dynamic demand-response prices and user satisfaction into joint bidding in energy and ancillary-service markets. Wang et al. [22] studied the coordinated scheduling of energy and reserve services by a multi-energy virtual power plant, and Li et al. [23] proposed a robust bidding method that considers uncertainty. These studies characterize market participation by different resources in terms of costs, risks, and capacity constraints.

Joint bidding determines how resources participate in a market, while revenue allocation shapes the economic incentives for cooperation. Wu et al. [24] incorporated temporal and spatial scheduling of data-center workloads into power-system optimization and used profit sharing between the power-system operator and the cloud-service provider to incentivize data-center participation. Their study coordinates workload transfer with generation dispatch, but the two are linked mainly through system power balance and centralized dispatch; the correspondence among source-side load release, destination-side additional electricity consumption, and local generation support is not formulated as a separate capacity-matching problem. When data centers and destination-region generators jointly provide virtual reserves, their capacity matching must also be linked to joint bidding and revenue allocation.

In summary, previous studies have analyzed the market participation of data centers and other flexible resources in terms of costs, risks, capacity constraints, and revenue sharing, and have identified the possibility that strategic load shifting by large data centers may affect electricity prices and create a divergence between private benefits and efficient system operation. An economic assessment of data-center participation in virtual reserves should therefore consider both system procurement costs and participant revenues. When data centers and destination-region generators jointly provide reserves, their available capacities are coupled and their cost structures differ; capacity matching must be linked to joint bidding, and revenue allocation must define the return to each party. A connected declaration, clearing, and allocation mechanism is therefore needed to analyze reserve procurement costs and member revenues under different market-participation structures and to assess the economics of virtual reserves jointly provided by data centers and generating units.

## 1.3. Research Scope and Main Contributions

Based on the above research, this paper proposes a virtual reserve service design based on spatially transferable data-center loads. The main contributions are as follows:

1. A task-migration model is established that jointly accounts for task data volume, processing capability, bandwidth, transmission and propagation times, task queues, migration completion time, and a common deadline.

2. A cross-regional virtual reserve service jointly provided by data centers and thermal generating units is designed, and the capacity relationship among source-region load reduction, destination-region additional electricity consumption, and destination-region generation reserves is established.

3. A joint quantity declaration, bidding, and revenue-allocation method is developed that comprehensively considers task-migration costs, opportunity costs, the risk of task-deadline violations, and generator reserve costs.

4. Region-specific reserve-activation scenarios considering renewable-energy uncertainty and power shortfalls are constructed. A robust joint optimization model for energy and reserves is proposed, and its effectiveness is verified using a multi-region test system based on a modified IEEE 14-bus system.

# Data Center Load Modeling for Virtual Reserve Services

## Migration Capability and Constraint Modeling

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

The power model uses the executed-task rate, as required by the correction to
the original Equation (2):

$$
P_{IDC,i,t}=\sum_{u\in U_i}\alpha_{u,t}p_{u,t}+\beta_{i,t},\quad i\in IDC\qquad (2)
$$

Here $p_{u,t}$ is the total processing rate, not the arrival rate. Following
the original terminology, $\alpha_{u,t}$ is the **unit task power consumption
coefficient** of computing center $u$ in period $t$. It can differ across
centers because their servers, cooling systems, and operating states differ.
Consequently, migrating the same task rate $y_{u\to v,t}$ releases
$\alpha_{u,t}y_{u\to v,t}$ MW at the source but adds
$\alpha_{v,t+n_{uv,t}}y_{u\to v,t}$ MW at the destination; these two power
changes are generally unequal. The model therefore does not assume that task
migration conserves electricity consumption across locations, and the
destination-side generator-reserve constraint is evaluated using the actual
destination coefficient.

$$
p_{u,t}=\sum_{d=0}^{D}p_{u,t}^{(d)},\qquad
y_{u\to v,t}=\sum_{d=0}^{D}y_{u\to v,t}^{(d)}\qquad (3)
$$

Following the discrete multi-level queue in Zhang [25], $d$ denotes task
age. All modeled tasks share release period $t_0$ and deadline $t_D$; hence
$D=t_D-t_0$ is their common maximum number of waiting periods. Newly released
and migrated tasks enter the age-zero queue, while unprocessed tasks advance
one level per period:

$$
q_{u,t}^{(0)}=a_{u,t}+\sum_{v:(v,u)\in\mathcal E}
y_{v\to u,t-n_{vu,t}}^{(0)},\qquad (3a)
$$

$$
q_{u,t}^{(d)}=r_{u,t-1}^{(d-1)}+\sum_{v:(v,u)\in\mathcal E}
y_{v\to u,t-n_{vu,t}}^{(d)},\quad d=1,\ldots,D,\qquad (3b)
$$

$$
r_{u,t}^{(d)}=q_{u,t}^{(d)}-p_{u,t}^{(d)}
-\sum_{v:(u,v)\in\mathcal E}y_{u\to v,t}^{(d)},\quad d=0,\ldots,D,\qquad (3c)
$$

$$
r_{u,t}^{(D)}=0,\quad u\in U,\ t\le t_D.\qquad (3d)
$$

The last relation is the nominal hard-deadline constraint. Migration arrivals
in (3a)--(3b) are shifted by the integer completion time $n_{uv,t}$, so a task
cannot be processed at the destination before its data arrive.

$$
0\le p_{u,t}\le\overline p_u,\quad u\in U,t\in T\qquad (4)
$$

For a migration batch with data volume
$S_{uv,t}=s y_{u\to v,t}\Delta t$ GB and allocated bandwidth $B_{uv,t}$ GB/h,
the transmission and propagation times are

$$
\tau_{uv,t}^{\mathrm{tx}}=\frac{S_{uv,t}}{B_{uv,t}},\qquad
\tau_{uv}^{\mathrm{prop}}=\frac{d_{uv}}{c_f},\qquad (5)
$$

where $d_{uv}$ is route length in km and $c_f$ is the effective propagation
speed in optical fiber in km/h. Following Han et al. [14], the pure
transmission occupation is
$n_{uv,t}^{\mathrm{tx}}=\lceil\tau_{uv,t}^{\mathrm{tx}}/\Delta t\rceil$. Including
propagation, the destination arrival offset is

$$
n_{uv,t}=\left\lceil\frac{\tau_{uv,t}^{\mathrm{tx}}+
\tau_{uv}^{\mathrm{prop}}}{\Delta t}\right\rceil,\qquad
0\le n_{uv,t}\le D.\qquad (5a)
$$

Thus task rate (tasks/h), data size (GB/task), bandwidth (GB/h), and period
duration (h) are dimensionally consistent. The coefficient $\alpha_{u,t}$ has
units MW/(task/h), equivalently MWh/task, and $\beta_{i,t}$ is the fixed power
in MW. The queue model represents waiting explicitly; no separate M/M/1
approximation is imposed on these interruptible batch jobs.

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

## Cross-Regional Generator--Data Center Joint Reserve Capacity Modeling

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

$$
R_{{\mathrm{release}}}^{i,u}(t)=\alpha_{u,t}
\sum_{v:(u,v)\in\mathcal E_t^{\mathrm{res}}}y_{u\to v,t}\qquad (8)
$$

$$
R_{{\mathrm{release}}}^i(t)=\sum_{(u,v)\in\mathcal E_t^{\mathrm{res}}}
\alpha_{u,t}y_{u\to v,t}\qquad (9)
$$

$$
R_{{\mathrm{consume}}}^{j,v}(t+n_{uv,t})=\alpha_{v,t+n_{uv,t}}
\sum_{u:(u,v)\in\mathcal E_t^{\mathrm{res}}}y_{u\to v,t}\qquad (10)
$$

$$
R_{{\mathrm{consume}}}^j(t)=\sum_{(u,v)\in\mathcal E_t^{\mathrm{res}}}
\alpha_{v,t+n_{uv,t}}y_{u\to v,t}\qquad (11)
$$

Equations (8)--(11) distinguish the source-side released power from the
destination-side additional consumption. For the same migrated task rate,
they are equal only in the special case
$\alpha_{u,t}=\alpha_{v,t+n_{uv,t}}$; the generator in region $j$ must cover
the latter quantity rather than the source-side reduction.

$$
R_{{\mathrm{consume}}}^j(t)\le\sum_{g\in G_j}R_{g,t}^{\mathrm{gen}}\qquad (12)
$$

$$
s y_{u\to v,t}\Delta t\le B_{uv,t}\Delta t,quad
(u,v)\in\mathcal E_t^{\mathrm{res}}\qquad (13)
$$

The source-side reduction is available to the reserve product only after the
migration completion condition in $\mathcal E_t^{\mathrm{res}}$ has been met.
$R_{g,t}^{\mathrm{gen}}$ is the available reserve of generator $g$, and the
destination increase is charged to the period in which the migrated data
arrive.

Considering these constraints, the maximum reserve capacity optimization
model for cross-regional virtual reserve services is:

$$
\max_{y_{u\to v,t}}R_{\mathrm{virtual}}^{i\leftarrow j}(t)
=\sum_{(u,v)\in\mathcal E_t^{\mathrm{res}}}\alpha_{u,t}y_{u\to v,t}\qquad (14)
$$

subject to:

$$
s y_{u\to v,t}\Delta t\le B_{uv,t}\Delta t,quad
0\le B_{uv,t}\le\overline B_{uv}\qquad (15)
$$

$$
\sum_{u:(u,v)\in\mathcal E_t^{\mathrm{res}}}y_{u\to v,t}
\le\overline p_v-p_{v,t}^{\mathrm{base}},\quad v\in V_j\qquad (16)
$$

$$
\sum_{(u,v)\in\mathcal E_t^{\mathrm{res}}}\alpha_{v,t+n_{uv,t}}
y_{u\to v,t}\le\sum_{g\in G_j}R_{g,t}^{\mathrm{gen}}\qquad (17)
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
Equations (3a)--(5a) and the common deadline also apply to this optimization.
Consequently, adding queue, completion, and deadline constraints can only
shrink or preserve the feasible set: the calculated virtual reserve capacity
cannot increase when all other inputs are fixed. If the response window is
long relative to migration time, the optimum may be unchanged; if it is too
short, some paths cannot provide immediate reserve at all.

# Virtual Reserve Service Design Based on Spatially Transferable Data Center Loads

## Product Design

This paper proposes a cross-regional virtual reserve consortium (CRVRC)
business model that participates in the reserve market through a joint
quantity--price bidding mechanism.

### Organizational Structure of the CRVRC

The CRVRC consists of a data center operator (DCO) and a reserve
generation operator in region $j$ (GO--$j$). The DCO owns data center
facilities in both regions $i$ and $j$. Contracts within the consortium
define the rights and responsibilities of each participant.

The DCO provides the transferable task volume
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

### Joint Quantity--Price Bidding Mechanism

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

# Pricing Method for Virtual Reserve Services

## Comprehensive Cost Analysis of Virtual Reserve Services

The total cost of cross-regional virtual reserve services consists of
data center migration cost, opportunity cost, risk cost, and reserve
generation cost:

$$
{C_{{\mathrm{total}}}}\left( t \right) = {C_{{\mathrm{mig}}}}\left( t \right) + {C_{{\mathrm{opp}}}}\left( t \right) + {C_{{\mathrm{risk}}}}\left( t \right) + {C_{{\mathrm{gen}}}}\left( t \right)\qquad (22)
$$

where ${C_{{\mathrm{mig}}}}\left( t \right)$ is the migration cost,
including migration action cost and energy cost;
$C_{{\mathrm{opp}}}\left( t \right)$ is the opportunity cost of
participating in electricity ancillary services;
${C_{{\mathrm{risk}}}}\left( t \right)$ is the risk cost caused by potential
service quality degradation during migration; and
${C_{{\mathrm{gen}}}}\left( t \right)$ is the reserve generation cost paid
by the CRVRC to generation operators.

The risk term is derived rather than assigned as a fixed ad hoc coefficient.
Equation (3d) is enforced for the nominal schedule. In uncertainty samples,
its terminal residual is retained as a nonnegative violation variable rather
than forced to zero, so the tail consequence can be measured and priced.
Let $\ell=1,\ldots,L$ index samples of uncertain task arrivals and processing
requirements. For the decision $x$ comprising processing and migration rates,
the number of tasks left unfinished at the common deadline is

$$
H_\ell(x)=\sum_{u\in U}\sum_{d=0}^{D}r_{u,t_D,\ell}^{(d)}\ge0
\quad[\mathrm{tasks}].\qquad (22a)
$$

At confidence level $\theta\in(0,1)$, the sample approximation of the upper
tail loss follows the CVaR reformulation of Han et al. [14]:

$$
\operatorname{CVaR}_{\theta}(H)=
\min_{\eta,z_\ell}\left\{\eta+
\frac{1}{(1-\theta)L}\sum_{\ell=1}^{L}z_\ell\right\},\qquad (22b)
$$

$$
z_\ell\ge H_\ell(x)-\eta,\qquad z_\ell\ge0,
\quad \ell=1,\ldots,L.\qquad (22c)
$$

Here $\eta$ is the optimized value-at-risk threshold in tasks and $z_\ell$
is the nonnegative tail excess in sample $\ell$. A risk tolerance may be
enforced as $\operatorname{CVaR}_{\theta}(H)\le\psi_t$, where $\psi_t$ is the
maximum acceptable tail-average number of unfinished tasks. The monetary
mapping requested for pricing is

$$
C_{\mathrm{risk}}(t)=\kappa_t\operatorname{CVaR}_{\theta}(H_t),
\qquad \kappa_t\ [\mathrm{CNY/task}],\qquad (22d)
$$

so $C_{\mathrm{risk}}(t)$ is in CNY. The penalty $\kappa_t$ represents contractual
compensation, service-level penalties, and lost business per unfinished task.
Larger $\theta$, smaller $\psi_t$, or larger $\kappa_t$ makes the offer more
conservative or more expensive.

## Joint Pricing Model for Data Centers and Reserve Generators

Because the reliability of virtual reserve services decreases as capacity
increases, operators adopt tiered pricing. For each DCO tier $k$, its marginal
bid component includes migration and opportunity costs plus the incremental
CVaR risk cost:

$$
\lambda_{\mathrm{DCO}}^{k}(t)=
\frac{\Delta C_{\mathrm{mig}}^{k}(t)+\Delta C_{\mathrm{opp}}^{k}(t)
+\Delta C_{\mathrm{risk}}^{k}(t)}{\Delta R_{\mathrm{DCO}}^{k}(t)},
\qquad
\Delta C_{\mathrm{risk}}^{k}=\kappa_t\Delta\operatorname{CVaR}_{\theta}^{k}.\qquad (22e)
$$

For DCO tiered pricing, the same data center $u$ may appear in multiple
transmission paths. The construction of tiers must therefore consider
the cumulative occupation of each data center.

<figure id="fig:1" data-latex-placement="H">
<img src="Figures/figure-1.png" style="width:9.2cm" />
<figcaption>Flowchart of the tiered pricing mechanism for DCO
services.<span id="fig:1" data-label="fig:1"></span></figcaption>
</figure>

As shown in Figure [1](#fig:1){reference-type="ref" reference="fig:1"},
$N$ is the number of transmission paths.
$\overline{y}_{{u_k}}^{{\mathrm{out}},k}(t)=\sum_d q_{u_k,t}^{(d)}-
\sum_{n=1}^{k-1}y_{u_n\to v_n,t}^{n}\mathbf{1}_{\{u_n=u_k\}}$
is the remaining outbound capability of data center ${u_k}$ in tier $k$;
$\overline{y}_{{v_k}}^{{\mathrm{in}},k}(t)=\overline p_{v_k}-p_{v_k,t}^{\mathrm{base}}-
\sum_{n=1}^{k-1}y_{u_n\to v_n,t}^{n}\mathbf{1}_{\{v_n=v_k\}}$
is the remaining receiving capability of data center ${v_k}$ in tier
$k$; ${\overline{y}_{{u_k} \to {v_k}}}$ is the task-rate limit implied by
the physical bandwidth constraint on path $({u_k},{v_k})$; and $\mathbf{1}_{\{\cdot\}}$ is
an indicator function, which equals one when the condition is satisfied
and zero otherwise.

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
= \lambda_{\mathrm{clear}}(t)\, r_m^k(t)
\qquad (24)
$$

where ${\lambda _{{\mathrm{clear}}}}\left( t \right)$ is the uniform market
clearing price.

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

# Simulation Analysis

## Simulation Model Design

To verify the economics of cross-regional virtual reserve services, a
two-region virtual reserve simulation model is constructed [26,27].

Assume that $M$ cross-regional virtual reserve consortia
$\mathcal{M} = \left\{ {1,2, \ldots ,M} \right\}$ and $N$ traditional
reserve generating units in region $i$,
$G_{{\mathrm{trad}}}^i = \left\{ {1,2, \ldots ,N} \right\}$, participate in
market bidding. Only virtual reserve services from region $j$ to region
$i$ are considered. After all participants submit tiered bidding curves,
market clearing is optimized by minimizing the total cost in region $i$
[25].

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

## Simulation Scenario Settings

The following scenarios, figures, tables, and numerical conclusions are
retained as baseline results from the original deterministic model. The
simulation code has not been changed and these values do not validate the new
queue, migration-completion, deadline, or CVaR equations. Those additions can
reduce feasible reserve capacity and increase bid prices, but their numerical
magnitude must be established by a future recalculation with task-size,
distance, bandwidth, deadline, uncertainty-sample, $\theta$, and $\kappa_t$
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
  ----------------------- ---------------------------------------------------------------------------------------------------------------
  Scenario 1 (baseline)   Traditional suppliers S1 and S2 participate.
  Scenario 2              CRVRC--1 and traditional supplier S1 participate.
  Scenario 3              CRVRC--1, CRVRC--2, CRVRC--3, and traditional supplier S1 participate; CRVRC--1 is the same as in Scenario 2.

  : Scenario settings.
:::

::: {#tab:parameter-ranges}
  **Parameter**                                            **Range**
  -------------------------------------------------------- ------------------
  $\Delta R_g^n$ of traditional supplier units (MW)        15--22
  $\lambda _g^n$ of traditional supplier units (CNY/MWh)   24--80
  ${\overline{p}_u}$ of data centers (tasks/h)             60,000--200,000
  ${\alpha _u}$ of data centers (MW/(task/h))              0.00040--0.00050
  ${p_{u,t}^{\mathrm{base}}}$ of data centers (tasks/h)         40,000--60,000
  ${\overline{y}_{u \to v}}$ of data centers (tasks/h)     50,000--80,000
  $C_{{\mathrm{mig}}}^{u,v}$ of data centers (CNY/task)        0.0015--0.0022
  $C_{{\mathrm{opp}}}^{u,v}$ of data centers (CNY/task)        0.0047--0.0050
  Legacy $C_{{\mathrm{risk}}}^{u,v}$ (CNY/task)                0.00005

  : Ranges of key parameters.
:::

The legacy risk coefficient in Table 2 is reported solely to reproduce the
baseline curves. In the extended formulation it is replaced by the CVaR
mapping in Equation (22d), and the path-rate limits $\overline y_{u\to v}$
must be obtained from task size and physical link bandwidth through Equation
(1).

## Simulation Results

### Scenario 1: Market Clearing Results in the Baseline Scenario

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

### Scenario 2: Market Clearing Results with a Single CRVRC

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

### Scenario 3: Market Clearing Results with Multiple CRVRCs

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

# Conclusions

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

## Abbreviations

| Abbreviation | Meaning |
|---|---|
| CRVRC | Cross-regional virtual reserve consortium |
| CVaR | Conditional value-at-risk |
| DCO | Data center operator |
| GO | Generation operator |
| IDC | Internet data center |

# Appendix A. Simulation Parameters {#app:parameters}

**Table A1. Parameters of Supplier S1 in Scenario 1.**

::: tabularx
lCCC **Unit** & **Tier** & $\boldsymbol{\Delta R_g^n}$ **(MW)** &
$\boldsymbol{\lambda_g^n}$ **(CNY/MWh)**\
G1--1 & 1 & 15 & 48\
G1--1 & 2 & 15 & 52\
G1--1 & 3 & 10 & 58\
G1--2 & 1 & 20 & 54\
G1--2 & 2 & 15 & 60\
:::

**Table A2. Parameters of Supplier S2 in Scenario 1.**

::: tabularx
lCCC **Unit** & **Tier** & $\boldsymbol{\Delta R_g^n}$ **(MW)** &
$\boldsymbol{\lambda_g^n}$ **(CNY/MWh)**\
G2--1 & 1 & 20 & 62\
G2--1 & 2 & 20 & 68\
G2--1 & 3 & 15 & 75\
G2--2 & 1 & 15 & 72\
G2--2 & 2 & 20 & 80\
:::

**Table A3. Parameters of Data Center DCO--1 in Scenario 2.**

::: tabularx
lCCCC **Data Center** & **Region** & $\boldsymbol{\bar{p}_u}$
**(tasks/h)** & $\boldsymbol{\alpha_u}$ **(MW/(task/h))** &
$\boldsymbol{p_{u,t}^{\mathrm{base}}}$ **(tasks/h)**\
$u_1$ & $i$ & 200000 & 0.00050 & 50000\
$u_2$ & $i$ & 150000 & 0.00048 & 40000\
$v_1$ & $j$ & 180000 & 0.00040 & 60000\
$v_2$ & $j$ & 200000 & 0.00045 & 50000\
:::

**Table A4. Transmission path parameters of DCO--1 in Scenario 2.**

::: tabularx
lCCCC **Path** & $\boldsymbol{\bar{y}_{u\to v}}$ **(tasks/h)** &
$\boldsymbol{C_{\mathrm{mig}}^{u,v}}$ **(CNY/task)** &
$\boldsymbol{C_{\mathrm{opp}}^{u,v}}$ **(CNY/task)** &
$\boldsymbol{C_{\mathrm{risk},legacy}^{u,v}}$ **(CNY/task)**\
$(u_1,v_1)$ & 80000 & 0.0015 & 0.0050 & 0.00005\
$(u_1,v_2)$ & 60000 & 0.0018 & 0.0050 & 0.00005\
$(u_2,v_1)$ & 70000 & 0.0016 & 0.0048 & 0.00005\
$(u_2,v_2)$ & 50000 & 0.0020 & 0.0048 & 0.00005\
:::

**Table A5. Parameters of GO--j--1 in Scenario 2.**

::: tabularx
lCCC **Unit** & **Tier** & $\boldsymbol{\Delta R_g^n}$ **(MW)** &
$\boldsymbol{\lambda_g^n}$ **(CNY/MWh)**\
$g_1$ & 1 & 15 & 24\
$g_1$ & 2 & 15 & 28\
$g_1$ & 3 & 10 & 32\
$g_2$ & 1 & 20 & 26\
$g_2$ & 2 & 15 & 30\
:::

**Table A6. Parameters of Supplier S1 in Scenario 2.**

::: tabularx
lCCC **Unit** & **Tier** & $\boldsymbol{\Delta R_g^n}$ **(MW)** &
$\boldsymbol{\lambda_g^n}$ **(CNY/MWh)**\
G1--1 & 1 & 15 & 48\
G1--1 & 2 & 15 & 52\
G1--1 & 3 & 10 & 58\
G1--2 & 1 & 20 & 54\
G1--2 & 2 & 15 & 60\
:::

**Table A7. Parameters of Data Center DCO--2 in Scenario 3.**

::: tabularx
lCCCC **Data Center** & **Region** & $\boldsymbol{\bar{p}_u}$
**(tasks/h)** & $\boldsymbol{\alpha_u}$ **(MW/(task/h))** &
$\boldsymbol{p_{u,t}^{\mathrm{base}}}$ **(tasks/h)**\
$u_3$ & $i$ & 180000 & 0.00047 & 45000\
$u_4$ & $i$ & 160000 & 0.00050 & 50000\
$v_3$ & $j$ & 200000 & 0.00042 & 55000\
$v_4$ & $j$ & 190000 & 0.00048 & 60000\
:::

**Table A8. Transmission path parameters of DCO--2 in Scenario 3.**

::: tabularx
lCCCC **Path** & $\boldsymbol{\bar{y}_{u\to v}}$ **(tasks/h)** &
$\boldsymbol{C_{\mathrm{mig}}^{u,v}}$ **(CNY/task)** &
$\boldsymbol{C_{\mathrm{opp}}^{u,v}}$ **(CNY/task)** &
$\boldsymbol{C_{\mathrm{risk},legacy}^{u,v}}$ **(CNY/task)**\
$(u_3,v_3)$ & 75000 & 0.0016 & 0.0047 & 0.00005\
$(u_3,v_4)$ & 65000 & 0.0019 & 0.0047 & 0.00005\
$(u_4,v_3)$ & 70000 & 0.0017 & 0.0050 & 0.00005\
$(u_4,v_4)$ & 60000 & 0.0021 & 0.0050 & 0.00005\
:::

**Table A9. Parameters of GO--j--2 in Scenario 3.**

::: tabularx
lCCC **Unit** & **Tier** & $\boldsymbol{\Delta R_g^n}$ **(MW)** &
$\boldsymbol{\lambda_g^n}$ **(CNY/MWh)**\
$g_3$ & 1 & 18 & 27\
$g_3$ & 2 & 18 & 31\
$g_3$ & 3 & 14 & 36\
$g_4$ & 1 & 22 & 29\
$g_4$ & 2 & 18 & 34\
:::

**Table A10. Parameters of Data Center DCO--3 in Scenario 3.**

::: tabularx
lCCCC **Data Center** & **Region** & $\boldsymbol{\bar{p}_u}$
**(tasks/h)** & $\boldsymbol{\alpha_u}$ **(MW/(task/h))** &
$\boldsymbol{p_{u,t}^{\mathrm{base}}}$ **(tasks/h)**\
$u_5$ & $i$ & 190000 & 0.00046 & 48000\
$u_6$ & $i$ & 170000 & 0.00049 & 42000\
$v_5$ & $j$ & 185000 & 0.00046 & 58000\
$v_6$ & $j$ & 195000 & 0.00044 & 52000\
:::

**Table A11. Transmission path parameters of DCO--3 in Scenario 3.**

::: tabularx
lCCCC **Path** & $\boldsymbol{\bar{y}_{u\to v}}$ **(tasks/h)** &
$\boldsymbol{C_{\mathrm{mig}}^{u,v}}$ **(CNY/task)** &
$\boldsymbol{C_{\mathrm{opp}}^{u,v}}$ **(CNY/task)** &
$\boldsymbol{C_{\mathrm{risk},legacy}^{u,v}}$ **(CNY/task)**\
$(u_5,v_5)$ & 78000 & 0.0017 & 0.0046 & 0.00005\
$(u_5,v_6)$ & 68000 & 0.0020 & 0.0046 & 0.00005\
$(u_6,v_5)$ & 72000 & 0.0018 & 0.0049 & 0.00005\
$(u_6,v_6)$ & 62000 & 0.0022 & 0.0049 & 0.00005\
:::

**Table A12. Parameters of GO--j--3 in Scenario 3.**

::: tabularx
lCCC **Unit** & **Tier** & $\boldsymbol{\Delta R_g^n}$ **(MW)** &
$\boldsymbol{\lambda_g^n}$ **(CNY/MWh)**\
$g_5$ & 1 & 20 & 28\
$g_5$ & 2 & 18 & 33\
$g_6$ & 1 & 16 & 30\
$g_6$ & 2 & 16 & 35\
$g_6$ & 3 & 12 & 40\
$g_7$ & 1 & 22 & 32\
$g_7$ & 2 & 20 & 38\
:::

**Table A13. Parameters of traditional reserve Supplier S1 in Scenario 3.**

::: tabularx
lCCC **Unit** & **Tier** & $\boldsymbol{\Delta R_g^n}$ **(MW)** &
$\boldsymbol{\lambda_g^n}$ **(CNY/MWh)**\
G1--1 & 1 & 15 & 48\
G1--1 & 2 & 15 & 52\
G1--1 & 3 & 10 & 58\
G1--2 & 1 & 20 & 54\
G1--2 & 2 & 15 & 60\
G1--3 & 1 & 18 & 62\
G1--3 & 2 & 17 & 68\
G1--3 & 3 & 15 & 75\
:::

# References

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
