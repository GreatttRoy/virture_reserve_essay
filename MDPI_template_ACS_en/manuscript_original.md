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
procurement costs. This paper proposes a virtual reserve service framework
based on spatially transferable loads in data centers. First, a data center
migration capability assessment model and a cross-regional generator--data
center joint reserve capacity optimization model are established to
characterize the multi-constraint mechanism of virtual reserve provision.
Second, a cross-regional virtual reserve consortium (CRVRC) mechanism is
designed, incorporating joint quantity--price bidding and tiered pricing.
Curve aggregation and tier-based allocation are used to coordinate reserve
procurement between data center operators and generation operators. Finally,
three representative case studies are constructed. The results show that the
proposed method can integrate geographically distributed low-cost reserve
resources, reduce reserve procurement costs, and support high-cost regions by
coordinating data center task migration.

**Keywords:** virtual reserve service; data center; spatially transferable
load; joint pricing mechanism; computing-power--electricity coordination;
market clearing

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

Compared with conventional adjustable loads, data center loads have high
power density and strong spatial-temporal transferability. By migrating
computing tasks, data centers can reshape the distribution of
electricity demand across regions and form cross-regional virtual
reserve resources. This provides a new path for alleviating transmission
congestion and improving reserve resource utilization. Data centers are
therefore important demand-side flexible resources in new power systems,
and their participation in reserve optimization and market clearing
requires load models and coordination mechanisms that capture
spatial-temporal migration characteristics.

For data center load modeling, references ([Zhang et al.]{.nocase} 2024;
[Yang et al.]{.nocase} 2021; Lindberg et al. 2022) study workload
allocation optimization, cross-regional migration, and carbon-oriented
regulation, respectively, demonstrating the feasibility of data centers
participating in optimized grid operation.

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

To address these gaps, this paper proposes a virtual reserve service
design based on spatially transferable loads in data centers. The main
contributions are as follows: (1) a migration capability and constraint
model is constructed for data centers; and (2) a thermal generator--data
center joint virtual reserve service is designed, together with a joint
bidding model for multiple data centers and thermal generating units.

# 2 Data Center Load Modeling for Virtual Reserve Services

## 2.1 Migration Capability and Constraint Modeling

The spatial-temporal transferability of data center loads is the basis
of virtual reserve services. According to delay sensitivity, data center
loads can be divided into online and offline loads. Online loads have
limited temporal elasticity and therefore limited virtual reserve
potential. Offline loads have stronger temporal flexibility; among them,
compute-intensive tasks have relatively low migration costs and high
spatial-temporal elasticity, making them the main resources for virtual
reserve services.

This paper focuses on spatially migratable compute-intensive tasks. The
task migration volume is modeled as a decision variable, and the unit
server processing capability is used to characterize task processing
capability. Under scheduling periods $t = 1,2,\ldots,T$, data center
load migration is subject to the following constraints:

$$
s \cdot {y_{u \to v,t}} \le {\overline{B}_{uv}},\forall \left( {u,v} \right) \in B_{{\mathrm{IDC}}}^{ij}\qquad (1)
$$

$$
{P_{IDC,i,t}} = \mathop \sum \limits_{u \in {U_i}} {\alpha _{u,t}}{q_{u,t}} + {\beta _{u,t}},\forall i \in IDC\qquad (2)
$$

$$
{p_{u,t}} = {q_{u,t}} + \mathop \sum \limits_{v:{\mathrm{ }}\left( {v,u} \right) \in \mathcal{E}} {y_{v \to u,t}} - \mathop \sum \limits_{v:{\mathrm{ }}\left( {u,v} \right) \in \mathcal{E}} {y_{u \to v,t}}\qquad (3)
$$

$$
{p_{u,t}} \le {\overline{p}_u},\forall u \in U,t \in T\qquad (4)
$$

$$
{p_{u,t}} \ge 0,\forall u \in {U_{}},t \in T\qquad (5)
$$

where $s$ is the bandwidth occupied by a unit task volume;
${\overline{B}_{uv}}$ is the bandwidth limit between data centers $u$
and $v$; $B_{{\mathrm{IDC}}}^{ij}$ is the set of connected data center pairs
between regions $i$ and $j$; ${P_{IDC,i,t}}$ is the power consumption of
data centers at node $i$ in period $t$; ${\alpha _{u,t}}$ and
${\beta _{u,t}}$ are power consumption coefficients; ${U_i}$ is the set
of data centers at node $i$; ${q_{u,t}}$ and ${p_{u,t}}$ are the task
arrival and processing volumes of data center $u$ in period $t$,
respectively; ${\overline{p}_u}$ is the maximum task processing volume
of data center $u$; ${y_{v \to u,t}}$ is the task volume migrated from
data center $v$ to data center $u$; and ${y_{u \to v,t}}$ is the task
volume migrated from data center $u$ to data center $v$.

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
$j$ at time $t$; ${\alpha _u}$ is the power conversion coefficient of
data center $u$; and $M_{{\mathrm{total}}}^{i \to j}\left( t \right)$ is the
total migratable load capacity from region $i$ to region $j$ at time
$t$.

## 2.2 Cross-Regional Generator--Data Center Joint Reserve Capacity Modeling

The virtual reserve service proposed in this paper migrates data center
loads from region $i$ to region $j$, thereby reducing the load in region
$i$. Meanwhile, reserve generating units in region $j$ support the
additional migrated load in region $j$. This process provides
cross-regional virtual reserve support for region $i$, and the released
load in region $i$ is the virtual reserve capacity obtained by region
$i$. The following constraints are established:

$$
R_{{\mathrm{release}}}^{i,u}\left( t \right) = {\alpha _{u,t}} \cdot {y_{u \to v,t}}\qquad (8)
$$

$$
R_{{\mathrm{release}}}^i\left( t \right) = \mathop \sum \limits_{\left( {u,v} \right) \in B_{{\mathrm{IDC}}}^{ij}} {\alpha _{u,t}} \cdot {y_{u \to v,t}}\qquad (9)
$$

$$
R_{\mathrm{consume}}^{j,v}(t)
= \alpha_{v,t} \sum_{\substack{u \in U_i\\(u,v) \in B_{\mathrm{IDC}}^{ij}}} y_{u \to v,t}
\qquad (10)
$$

$$
R_{\mathrm{consume}}^j(t)
= \sum_{v \in V_j} \alpha_{v,t}
  \sum_{\substack{u \in U_i\\(u,v) \in B_{\mathrm{IDC}}^{ij}}} y_{u \to v,t}
\qquad (11)
$$

$$
R_{{\mathrm{consume}}}^j\left( t \right) \le \mathop \sum \limits_{g \in {G_j}} R_{g,t}^{{\mathrm{gen}}}\qquad (12)
$$

$$
s \cdot {y_{u \to v,t}} \le {\overline{B}_{uv}},\forall \left( {u,v} \right) \in B_{{\mathrm{IDC}}}^{ij}\qquad (13)
$$

where $R_{{\mathrm{release}}}^{i,u}\left( t \right)$ and
$R_{{\mathrm{release}}}^i\left( t \right)$ are the releasable load of data
center $u$ and all data centers in region $i$ at time $t$, respectively;
$R_{{\mathrm{consume}}}^{j,v}\left( t \right)$ and
$R_{{\mathrm{consume}}}^j\left( t \right)$ are the additional power
consumption caused by migrated tasks at data center $v$ and all data
centers in region $j$, respectively; ${\alpha _{v,t}}$ is the unit task
power consumption coefficient of data center $v$; ${G_j}$ is the set of
reserve generating units in region $j$; $R_{g,t}^{{\mathrm{gen}}}$ is the
available reserve capacity of unit $g$; and ${\overline{B}_{uv}}$ is the
bandwidth limit between data centers $u$ and $v$.

Considering these constraints, the maximum reserve capacity optimization
model for cross-regional virtual reserve services is:

$$
\mathop {{\mathrm{max}}}\limits_{{y_{u \to v,t}}} R_{{\mathrm{virtual}}}^{i \leftarrow j}\left( t \right) = \mathop \sum \limits_{\left( {u,v} \right) \in B_{{\mathrm{IDC}}}^{ij}} {\alpha _{u,t}} \cdot {y_{u \to v,t}}\qquad (14)
$$

subject to:

$$
s \cdot {y_{u \to v,t}} \le {\overline{B}_{uv}},\forall \left( {u,v} \right) \in B_{{\mathrm{IDC}}}^{ij}\qquad (15)
$$

$$
\sum_{\substack{u \in U_i\\(u,v) \in B_{\mathrm{IDC}}^{ij}}} y_{u \to v,t}
\le \overline{p}_v - q_{v,t}, \quad \forall v \in V_j
\qquad (16)
$$

$$
\mathop \sum \limits_{\left( {u,v} \right) \in B_{{\mathrm{IDC}}}^{ij}} {\alpha _{v,t}} \cdot {y_{u \to v,t}} \le \mathop \sum \limits_{g \in {G_j}} R_{g,t}^{{\mathrm{gen}}}\qquad (17)
$$

$$
\sum_{\substack{v \in V_j\\(u,v) \in B_{\mathrm{IDC}}^{ij}}} y_{u \to v,t}
\le q_{u,t}, \quad \forall u \in U_i
\qquad (18)
$$

$$
{y_{u \to v,t}} \ge 0,\forall \left( {u,v} \right) \in B_{{\mathrm{IDC}}}^{ij}\qquad (19)
$$

where $R_{{\mathrm{virtual}}}^{i \leftarrow j}\left( t \right)$ is the
virtual reserve capacity obtained by region $i$ from region $j$; and
${q_{v,t}}$ is the task arrival volume of data center $v$ in period $t$.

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

The DCO provides the transferable task volume
$\mathop \sum \limits_{u \in {U_i}} \mathop \sum \limits_{v \in {V_j}} {y_{u \to v,t}}$
from the data center set ${U_i}$ in region $i$ to the data center set
${V_j}$ in region $j$. It receives migrated tasks in region $j$,
provides bandwidth resources ${\overline{B}_{uv}}$, implements data
migration, guarantees service quality, shares reserve service revenue,
and bears migration and operating costs.

GO--$j$ provides generation reserve capacity
$\mathop \sum \limits_{g \in {G_j}} R_{g,t}^{{\mathrm{gen}}}$ to support the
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

## 4.2 Joint Pricing Model for Data Centers and Reserve Generators

Because the reliability of virtual reserve services decreases as
capacity increases, operators adopt tiered pricing strategies.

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
$\overline{y}_{{u_k}}^{{\mathrm{out}},k}\left( t \right) = {q_{{u_k},t}} - \mathop \sum \limits_{n = 1}^{k - 1} y_{{u_n} \to {v_n},t}^n \cdot \mathbf{1}_{\{{u_n} = {u_k}\}}$
is the remaining outbound capability of data center ${u_k}$ in tier $k$;
$\overline{y}_{{v_k}}^{{\mathrm{in}},k}\left( t \right) = {\overline{p}_{{v_k}}} - {q_{{v_k},t}} - \mathop \sum \limits_{n = 1}^{k - 1} y_{{u_n} \to {v_n},t}^n \cdot \mathbf{1}_{\{{v_n} = {v_k}\}}$
is the remaining receiving capability of data center ${v_k}$ in tier
$k$; ${\overline{y}_{{u_k} \to {v_k}}}$ is the bandwidth capacity limit
of path $\left( {{u_k},{v_k}} \right)$; and $\mathbf{1}_{\{\cdot\}}$ is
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
{\mathrm{min}}\mathop \sum \limits_{m \in \mathcal{M}} \mathop \sum \limits_{k = 1}^{{K_m}} \lambda _m^k\left( t \right) \cdot r_m^k\left( t \right) + \mathop \sum \limits_{g \in G_{{\mathrm{trad}}}^i} \mathop \sum \limits_{n = 1}^{{N_g}} \lambda _g^n\left( t \right) \cdot r_g^n\left( t \right)\qquad (28)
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
\mathop \sum \limits_{m \in \mathcal{M}} \mathop \sum \limits_{k = 1}^{{K_m}} r_m^k\left( t \right) + \mathop \sum \limits_{g \in G_{{\mathrm{trad}}}^i} \mathop \sum \limits_{n = 1}^{{N_g}} r_g^n\left( t \right) \ge D_i^{{\mathrm{res}}}\left( t \right)\qquad (29)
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
  ${\alpha _u}$ of data centers (MW/task)                  0.00040--0.00050
  ${q_{u,t}}$ of data centers (tasks/h)                    40,000--60,000
  ${\overline{y}_{u \to v}}$ of data centers (tasks/h)     50,000--80,000
  $C_{{\mathrm{mig}}}^{u,v}$ of data centers (CNY/task)        0.0015--0.0022
  $C_{{\mathrm{opp}}}^{u,v}$ of data centers (CNY/task)        0.0047--0.0050
  $C_{{\mathrm{risk}}}^{u,v}$ of data centers (CNY/task)       0.00005

  : Ranges of key parameters.
:::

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

This paper proposes a cross-regional virtual reserve service method
based on spatially transferable loads in data centers. A data center
migration model considering bandwidth, power, and task processing
constraints is constructed to quantitatively characterize cross-regional
migratable loads. Based on this model, a CRVRC market mechanism
integrating data centers and reserve generators is designed. Joint
quantity--price bidding and tiered pricing are used to enable unified
reserve resource clearing.

The simulation results show that the proposed method can effectively
reduce system reserve costs and improve market clearing efficiency in a
multi-participant competitive environment while maintaining the basic
revenue of participating entities.

Future work will focus on incorporating power flow and transmission
congestion constraints, as well as modeling data center reserve
reliability and task uncertainty, to further improve the engineering
applicability and robustness of the proposed model.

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
**(tasks/h)** & $\boldsymbol{\alpha_u}$ **(MW/task)** &
$\boldsymbol{q_{u,t}}$ **(tasks/h)**\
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
$\boldsymbol{C_{\mathrm{risk}}^{u,v}}$ **(CNY/task)**\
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
**(tasks/h)** & $\boldsymbol{\alpha_u}$ **(MW/task)** &
$\boldsymbol{q_{u,t}}$ **(tasks/h)**\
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
$\boldsymbol{C_{\mathrm{risk}}^{u,v}}$ **(CNY/task)**\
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
**(tasks/h)** & $\boldsymbol{\alpha_u}$ **(MW/task)** &
$\boldsymbol{q_{u,t}}$ **(tasks/h)**\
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
$\boldsymbol{C_{\mathrm{risk}}^{u,v}}$ **(CNY/task)**\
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

::: adjustwidth
-0cm
:::

::::::::::::::::: {#refs .references .csl-bib-body .hanging-indent}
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
