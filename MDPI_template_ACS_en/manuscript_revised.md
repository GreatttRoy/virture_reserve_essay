# Design of Virtual Reserve Services Based on Spatially Transferable Loads in Data Centers

**Authors:** Jing Zuo, Jiaming Lu, Haoyang Feng, Qingling Wang, Yibo Wang, Wenjiao Du, Zhenyang Zeng, and Ping Yang

**Affiliations:** (1) Management Science Research Institute of Guangdong Power Grid Co., Ltd., Guangzhou 510220, China; (2) South China University of Technology, Guangzhou 510641, China.

**Correspondence:** Jiaming Lu (202511083602@mail.scut.edu.cn); Ping Yang (eppyang@scut.edu.cn).

**Abstract:** This paper investigates virtual load-following reserve provision through the spatial migration of interruptible AI computing tasks. The model uses task data size to establish consistent units for task rates, bandwidth, and scheduling-period duration, and incorporates task queues, propagation delay, transmission duration, migration completion time, and a common deadline. A sample-based conditional value-at-risk (CVaR) model is then formulated using the number of unfinished tasks at the deadline as the loss, which is mapped to an explicit monetary risk cost. A cross-regional virtual reserve consortium (CRVRC) has data center and generation operators submit separate quantity--price offers; the market jointly selects migration and complementary upward destination-generation reserve, settles at the marginal clearing price, and allocates income by accepted cost contributions. The three retained case studies are baseline results of the original deterministic bidding algorithm and do not yet validate the revised admission, clearing, or settlement mechanisms or the additional delay and risk models.

**Keywords:** virtual reserve service; AI computing center; spatial task migration; deadline; bandwidth; conditional value-at-risk; joint pricing

**Chinese Library Classification:** TM73; F123.9. **Document Code:** A

# 1 Introduction

The large-scale integration of renewable energy has substantially increased reserve capacity requirements in power systems. Cross-regional allocation of reserve resources has therefore become an important issue for secure and economic system operation. Existing studies mainly address reserve requirement assessment, regional reserve sharing, and coordinated multi-energy dispatch. Dong et al. (2017), Holttinen et al. (2012), Li et al. (2025), and Cai et al. (2023a, 2023b) improve reserve allocation efficiency through dynamic reserve allocation and regional joint optimization. However, these studies primarily focus on supply-side flexible resources, leaving the cross-regional reserve potential of adjustable demand-side loads insufficiently explored.

Compared with conventional adjustable loads, Internet data center (IDC) loads have high power density and substantial spatiotemporal flexibility. Task migration can redistribute electricity demand across regions and create cross-regional virtual reserve resources, offering a means to alleviate transmission congestion and improve reserve resource utilization. IDCs are therefore important demand-side flexible resources in renewable-rich power systems. Their participation in reserve optimization and market clearing requires load models and coordinated dispatch mechanisms that represent spatial and temporal task migration.

The participants considered in this paper are AI computing centers primarily performing model training, interruptible batch inference, genetic testing, animation rendering, and similar tasks that can be paused, checkpointed, and resumed. Task inputs or checkpoint data can be measured in GB or TB. Spatial task migration provides the principal physical basis for virtual reserve provision, subject to task migratability, source and destination processing capacity, and inter-center communication bandwidth. Deadline, queueing, propagation delay, and migration completion constraints ensure a complete assessment of reserve capability while preserving spatial migration as the defining feature of the product.

For IDC load modeling, Zhang et al. (2024), Yang et al. (2021), and Lindberg et al. (2022) investigate workload allocation, cross-regional migration, and carbon-oriented load adjustment, respectively, demonstrating the feasibility of IDC participation in power system operation. Han et al. (2026) relate task data size, allocated bandwidth, transmission time, and discrete scheduling periods. Zhu et al. (2023) express optical-link bandwidth in Gbps and identify bandwidth and destination processing capacity as potential limits on spatial migration capability.

For dispatch optimization and market mechanisms, Wu et al. (2023), Yang et al. (2024), and Wan et al. (2023) investigate incentive allocation, coordination of computing and electric power, and carbon-oriented demand response for IDCs. Nevertheless, existing research mainly focuses on demand response, energy optimization, and carbon reduction. Joint modeling, joint quantity--price bidding, and market clearing for cross-regional reserve services provided by spatially transferable IDC loads remain insufficiently studied. In particular, a bidding and trading framework is needed for IDCs and reserve generating units to jointly provide virtual reserve resources.

Brenner et al. (2025) show in a two-zone energy-market model that strategic load shifting by a large data-center operator can change marginal generators and locational prices, reducing its electricity bill while increasing system generation costs. Under the specific conditions of their model, the same response can offset the marginal benefit of transmission expansion. Their result motivates an examination of market power in virtual-reserve offers and revenue allocation; it is not evidence that price manipulation has occurred in the reserve mechanism proposed here.

To address these issues, this paper proposes virtual load-following reserve services based on the spatial migration of AI computing tasks. The main contributions are: (1) a migration model with consistent units for task data size, processing capacity, bandwidth, propagation and transmission time, task queues, migration completion time, and a common deadline; (2) a sample-based CVaR model that maps deadline violations to monetary risk costs; and (3) a virtual load-following reserve product with admission, separate quantity--price offers, marginal-price settlement, and internal income allocation for multiple AI computing centers and thermal generating units. The market-design discussion also identifies how a large DCO's strategic offers could affect clearing and revenue shares and specifies a prospective test; it does not claim to validate a strategic equilibrium.

# 2 IDC Load Modeling for Virtual Reserve Services

## 2.1 Migration Capability and Constraint Modeling

The spatiotemporal flexibility of IDC loads is the basis of virtual reserve provision. According to their sensitivity to delay, workloads can be classified as online and offline workloads. Online workloads have limited temporal flexibility and thus limited potential for virtual reserve provision. Offline workloads are more flexible in time; compute-intensive tasks, with relatively low migration costs and substantial spatiotemporal flexibility, are the principal resources considered for virtual reserve provision.

This paper considers spatially migratable compute-intensive tasks, treats task migration volume as a decision variable, and characterizes processing capacity using per-server processing capability. Let the scheduling-period duration be $\Delta t$ hours; this study uses the same 15-minute interval as energy trading, so $\Delta t=0.25$ h. Task arrival, processing, and migration rates are measured in tasks/h; $s$ is the average data size per task, in GB/task; and $B_{uv,t}$ is link bandwidth, in GB/h. The migrated data volume and available link capacity within a scheduling period are therefore both measured in GB:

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

Equation (2) uses facility-level power and energy quantities. The terms $\alpha_{u,t}p_{u,t}$ and $\beta_{i,t}$ represent normal task processing and baseline operating power, respectively, including routine communication overhead. The term $P_{\mathrm{mig},u,t}$ represents only the additional power required for checkpointing, packaging, sending, receiving, and restoring tasks during cross-center migration. The quantities $E_{\mathrm{send}}$ and $E_{\mathrm{recv}}$ are the additional facility-level energy consumption occurring in each period, in kWh, excluding normal computing and routine communication already included in the baseline model. Since $\Delta t$ is measured in hours, division by $1000\Delta t$ converts energy to power in MW. Facility auxiliary consumption is included in the energy coefficients, so no explicit PUE multiplier is applied.

$$
p_{u,t}=\sum_{d=0}^{D}p_{u,t}^{(d)},\qquad y_{u\to v,t}=\sum_{d=0}^{D}y_{u\to v,t}^{(d)}\qquad (3)
$$

An IDC continuously receives different task batches with different arrival times. Tasks within the same batch arrive simultaneously and share a common deadline. Following the discrete task queue structure of Zhang (2021), queue evolution and deadline risk are described for a given batch. Its arrival and deadline periods are denoted by $t_0$ and $t_D$, respectively, and its completion deadline is the end of period $t_D$. The zero arrival rate for $t>t_0$ in (4) applies only to this batch and does not imply that the IDC stops receiving other batches. Each batch has its own arrival period and deadline. The index $d$ denotes the cumulative number of periods elapsed since task release; migration does not reset the batch release time or deadline. For a given batch, period $t$ corresponds to queue layer $d=t-t_0$. The queue quantities and deadline loss below are evaluated for that batch. When multiple batches run concurrently, their combined processing rates must satisfy the processing capacity upper bound.

$$
d=t-t_0,\qquad D=t_D-t_0,\qquad a_{u,t}(\xi)=0\quad(t>t_0).\qquad (4)
$$

Only the external task arrival rate is uncertain. The forecast arrival rate $\widehat a_{u,t}$ and random forecast error $\xi_{u,t}$ are both measured in tasks/h. External arrivals refer only to tasks newly submitted by users; migrated tasks are not counted again as external arrivals. The index $e$ identifies the error sample $\xi_e$ rather than another source of uncertainty. All samples must yield nonnegative arrival rates.

$$
a_{u,t}(\xi)=\widehat a_{u,t}+\xi_{u,t}\ge0,\qquad a_{u,t,e}=a_{u,t}(\xi_e),\quad e=1,\ldots,L.\qquad (5)
$$

Here, $P_{IDC,i,t}$ is the IDC power consumption at bus $i$ in period $t$, in MW; $IDC$ is the set of buses with IDCs; $U_i$ is the set of IDCs at bus (region) $i$; and $U$ is the set of all modeled IDCs. The quantities $\alpha_{u,t}$ and $\beta_{i,t}$ are power consumption model coefficients, with the latter representing the fixed power at bus $i$. The parameter $\overline p_{u,t}$ is the deterministic processing rate upper bound of IDC $u$ in period $t$. The variables $y_{v\to u,t}$ and $y_{u\to v,t}$ are incoming and outgoing task migration rates, respectively, in tasks/h; $\overline B_{uv}$ is the link bandwidth upper bound; and $B_{\mathrm{IDC}}^{ij}$ is the set of communication-connected IDC pairs between regions $i$ and $j$. The quantity $q_{u,t}^{(d)}$ represents the available queue in layer $d$, including waiting tasks and migrated tasks that have arrived. Newly submitted external tasks are represented separately by the arrival rate $a_{u,t}$ to distinguish task arrivals from queue states.

Queue layers are indexed by the cumulative number of periods elapsed since task release. A task migrating from layer $k$ has already spent $k$ periods in the system at departure. For a given batch, $k=h-t_0$.

The set $\mathcal M_{u,t,d,e}$ contains all migration records $(v,h,k)$ for sample $e$ that arrive at IDC $u$ in period $t$ and enter queue layer $d$. Here, $v$ is the source IDC, $h$ is the departure period, and $k$ is the queue layer at departure; $\mathcal E$ is the set of available migration links; and $n_{vu,h,e}$ is the arrival-period offset defined in (20). The two equalities in the set specify the arrival period and the cumulative number of elapsed periods at arrival, respectively. This is an index set for selecting incoming migration terms, rather than an additional decision variable. The corresponding sum is zero when no migration record satisfies these conditions.

$$
\mathcal M_{u,t,d,e}=\left\{\begin{aligned}
(v,h,k):\ &(v,u)\in\mathcal E,\quad t_0\le h\le t,\quad 0\le k\le D,\\
&h+n_{vu,h,e}=t,\quad k+n_{vu,h,e}=d
\end{aligned}\right\}.\qquad (6)
$$

The first equation in (7) states that the available tasks in the current layer equal newly released tasks in the current period, unfinished tasks remaining at the same IDC from the preceding period, and migrated tasks arriving in the current period. Indicator functions assign the first two sources to the appropriate layers. Newly released tasks enter only layer $d=0$, hence the multiplier $\mathbf 1_{\{d=0\}}$. The remaining tasks in layer $d-1$ of the preceding period move to layer $d$ after one period and are included only when $d\ge1$. Incoming migrated tasks are assigned to their arrival layers according to (6), with migration time included in $d$. The indicator functions provide a unified expression for queue evolution and do not represent additional probabilities or scheduling decisions.

Queue evolution and task conservation are expressed as follows:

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

Here, $q_{u,t,e}^{(d)}$ is the available queue quantity, $p_{u,t,e}^{(d)}$ is the actual task completion rate, $y_{u\to v,t,e}^{(d)}$ is the outgoing migration rate, and $r_{u,t,e}^{(d)}$ is the queue remaining at the end of the period. These quantities are expressed in tasks/h and become task counts when multiplied by $\Delta t$. Thus, $r_{u,t_D,e}^{(d)}\Delta t$ is the number of unfinished tasks in layer $d$ at the deadline. Queue remainders and migration quantities before $t_0$ are zero. Layer zero has no preceding layer, so its preceding-layer remainder is set to zero by defining $r_{u,t,e}^{(-1)}=0$. However, its own remainder after processing, $r_{u,t,e}^{(0)}$, may be positive and moves to layer one in the next period. The indicator $\mathbf 1_{\{A\}}$ equals 1 when condition $A$ holds and 0 otherwise. The total migration rate is $y_{u\to v,t,e}=\sum_{d=0}^{D}y_{u\to v,t,e}^{(d)}$. Tasks cannot be processed before arrival or processed more than once. A task that has already been migrated cannot be included again in outgoing migration, consistent with the single-migration assumption. Tasks arriving after the deadline remain unfinished tasks in transit and cannot be removed from task conservation.

The nominal sample is denoted by $e=0$ and $\xi_0=0$. The nominal plan is scheduled using forecast task arrivals and must satisfy the deadline specified by the task submitter or service agreement:

$$
H_0(x)=H(x,\xi_0)=H(x,0)=0,\qquad \xi_0=0.\qquad (8)
$$

The loss $H$ is the number of unfinished tasks at the deadline, including both tasks remaining within IDCs and unfinished tasks in transit. The nominal deadline requirement therefore applies to all tasks rather than only one queue layer. Uncertain samples retain their unfinished tasks at the deadline; neither their queue remainders nor $H_e$ are forced to zero.

The processing capacity upper bound of each IDC in each period is a given deterministic parameter:

$$
0\le p_{u,t,e}=\sum_{d=0}^{D}p_{u,t,e}^{(d)}\le\overline p_{u,t},\quad u\in U,\ t\in T,\ e=0,\ldots,L.\qquad (9)
$$

Processing capacity, failures, and bandwidth are not modeled as uncertain. Migration routes, total migration quantities, and bandwidth are determined before reserve bids are submitted, and the same migration plan is used for all task arrival samples. Only continuous task processing rates are adjusted after actual arrivals are observed. The deterministic link capacity bounds in (1) apply to this common plan. Outgoing migration rates assigned to individual queue layers may vary with observed queue states, but their sum must equal the precommitted migration rate. A migration plan is infeasible if a sample has insufficient available tasks. Below, migration and bandwidth variables without a sample index denote the common plan, whereas other processing and power variables without a sample index denote the nominal plan.

The data volume, transmission time, and propagation delay of a migration batch are given by

$$
S_{uv,t,e}=s\,y_{u\to v,t,e}\Delta t,\qquad
\tau_{\mathrm{tx},uv,t,e}=\frac{S_{uv,t,e}}{B_{uv,t,e}},\qquad
\tau_{\mathrm{prop},uv}=\frac{d_{uv}}{3600\,c_f}.\qquad (10)
$$

Here, $s$ is measured in GB/task, $B$ in GB/h, and $\Delta t$ in hours; $d_{uv}$ is the route distance in km; and $c_f$ is the effective propagation speed in optical fiber, approximately $c_f\approx2\times10^5$ km/s (about $0.67c$, where $c$ is the speed of light in vacuum). The ratio $d_{uv}/c_f$ gives seconds, which are converted to hours by division by 3600. Thus, propagation delay, transmission time, and scheduling-period duration in (10) are all expressed in hours. The number of periods occupied by transmission alone and the arrival offset including propagation delay are

$$
\left\{\begin{aligned}
n_{\mathrm{tx},uv,t,e}
&=\left\lceil\frac{\tau_{\mathrm{tx},uv,t,e}}{\Delta t}\right\rceil,\\
n_{uv,t,e}
&=\left\lceil\frac{\tau_{\mathrm{tx},uv,t,e}+\tau_{\mathrm{prop},uv}}{\Delta t}\right\rceil.
\end{aligned}\right.\qquad (11)
$$

The operator $\lceil z\rceil$ returns the smallest integer not less than $z$; for example, 1.2 periods are rounded up to 2 periods. Data arrive in period $t+n_{uv,t,e}$ and cannot be processed earlier. A positive migration quantity requires positive allocated bandwidth. With no migration, transmission time and the period offset are zero, avoiding evaluation of $0/0$. Nominal reserve-related migration must satisfy the response-window and deadline conditions in (16), together with queue and processing constraints. Arrival before the deadline alone does not ensure completion by the deadline.

Link bandwidth is converted as follows:

$$
B[\mathrm{GB/h}]=450\,B[\mathrm{Gbps}].\qquad (12)
$$

The fixed migration plan uses the same transmitted data volume, bandwidth, and arrival offset across all forecast error samples:

$$
y_{u\to v,t,e}=y_{u\to v,t},\qquad
B_{uv,t,e}=B_{uv,t},\qquad
S_{uv,t,e}=S_{uv,t},\qquad
n_{uv,t,e}=n_{uv,t},\quad e=0,\ldots,L.\qquad (13)
$$

Equation (13) prevents migration routes or discrete arrival periods from changing after actual task arrivals are observed. Equation (7) must still be checked in each sample to ensure that tasks are available at departure. The common nominal plan corresponds to $e=0$ and satisfies the unfinished-task requirement in (8).

The unit task power coefficient $\alpha_{u,t}$ is measured in MW/(tasks/h), equivalently MWh/task, and $\beta_{i,t}$ is fixed power in MW. Because the coefficients differ among IDCs, the same migration rate reduces source computing power by $\alpha_{u,t}y_{u\to v,t}$ MW and increases destination computing power by $\alpha_{v,t+n_{uv,t}}y_{u\to v,t}$ MW; these changes are generally unequal. Net reserve provision must also account for the migration power in (2). Destination reserve constraints use the destination IDC's own coefficient. Migration changes the processing location and the time at which tasks can be processed, while committed reserve quantities restrict the executable load; both affect task completion. Bid prices alone do not directly change processing rates. A discrete queue represents the interruptible task batch considered here. The CVaR calculation follows Han et al. (2026), without additionally applying their short-timescale queueing-delay approximation in (9) to the same batch. The renewable energy box uncertainty set is linked to this model when the joint power system model is formulated; power system uncertainty is not introduced in this subsection.

Cross-regional IDC migration capability is defined under the preceding constraints. Consider regions $i$ and $j$, with IDC sets ${U_i}$ and ${V_j}$, respectively. The migration capability between two IDCs and the total capability between the regions are

$$
M_{u \to v}^{i \to j}\left( t \right) = {y_{u \to v,t}} \cdot {\alpha _u},u \in {U_i},v \in {V_j}\qquad (14)
$$

$$
M_{{\mathrm{total}}}^{i \to j}\left( t \right) = \sum_{\left( {u,v} \right) \in B_{{\mathrm{IDC}}}^{ij}} {y_{u \to v,t}} \cdot {\alpha _u}\qquad (15)
$$

Here, $M_{u \to v}^{i \to j}\left( t \right)$ is the transferable load capacity from IDC $u$ in region $i$ to IDC $v$ in region $j$ at time $t$; ${\alpha _u}$ is the power conversion coefficient of IDC $u$; and $M_{{\mathrm{total}}}^{i \to j}\left( t \right)$ is the total transferable load capacity from region $i$ to region $j$ at time $t$.

## 2.2 Cross-Regional Generator--IDC Joint Reserve Capacity Modeling

The proposed service reduces electricity demand in region $i$ by migrating interruptible AI computing tasks to region $j$, where reserve generating units support the resulting load increase. Let $T_{\mathrm{res},t}$ denote the reserve response window. Only migration paths whose data can arrive within this window and whose tasks can be completed by the common deadline are considered for deliverable reserve provision:

$$
\mathcal E_{\mathrm{res},t}=\{(u,v)\in\mathcal E:\tau_{\mathrm{tx},uv,t}+\tau_{\mathrm{prop},uv}\le T_{\mathrm{res},t},\ t+n_{uv,t}\le t_D\}.\qquad (16)
$$

Source load reductions are therefore counted as reserve capacity only after migration completion. Different source and destination coefficients can produce unequal load reductions and increases. Generation reserve must cover the destination load increase rather than simply match the source reduction.

To aggregate migrated tasks by their actual destination arrival periods, define the arrival set $\mathcal A_{v,t'}=\{(u,t):(u,v)\in\mathcal E_{\mathrm{res},t},\ t+n_{uv,t}=t'\}$.

Reserve capacity is measured as the net power change relative to the no-migration operating plan. Source computing load reductions are reduced by additional migration power still present during the response period. Destination support requirements include the computing load increase and the additional migration power actually incurred in that period. Receiving and restoration power are assigned to the periods in which they occur, even if no new computing tasks arrive during those periods.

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

Equations (19)--(20) give the nominal load increase when migrated tasks start processing in their arrival periods. If queueing delays processing, the joint power system model must verify destination complementary upward generation reserve capacity using the IDC power difference in the actual processing periods.

$$
R_{\mathrm{consume}}^j(t\prime)\le\sum_{g\in G_j}R_{\mathrm{gen},g,t\prime}\qquad (21)
$$

$$
s y_{u\to v,t}\Delta t\le B_{uv,t}\Delta t,\quad (u,v)\in\mathcal E_{\mathrm{res},t}\qquad (22)
$$

Destination complementary upward generation reserve capacity $R_{\mathrm{gen},g,t}$ is purchased from existing generators in region $j$; it does not denote a dedicated generator. Directly sold reserve and consortium-purchased complementary capacity share the same unit's physical headroom, while their costs are included once in the direct reserve bid and consortium bid, respectively. Source load reductions are deliverable as reserve only when the migration completion conditions in $\mathcal E_{\mathrm{res},t}$ are satisfied. The response window and task deadline jointly exclude migrations that cannot be delivered in time.

The maximum cross-regional virtual reserve capacity is determined by the following optimization model:

$$
\max_x R_{\mathrm{virtual}}^{i\leftarrow j}(t)=R_{\mathrm{release}}^i(t)\qquad (23)
$$

subject to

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

Here, $R_{\mathrm{virtual}}^{i\leftarrow j}(t)$ is the virtual reserve capacity provided to region $i$ by region $j$, and $p_{\mathrm{base},v,t}$ is the destination IDC's baseline processing rate before migration.

Equations (4)--(12) and the common deadline constraints also apply to this optimization. With other inputs fixed, adding queue, migration completion, and deadline constraints can only reduce or preserve the feasible region, so the resulting virtual reserve capacity cannot increase. If the response window is sufficiently long relative to migration time, the optimal capacity may remain unchanged. An excessively short window prevents some links from providing immediate reserve.

# 3 Virtual Reserve Service Design Based on Spatially Transferable IDC Loads

Building on the migration and deliverable-capacity models in Section 2, this section defines the virtual load-following reserve product and its admission criteria, describes market offers and joint clearing, and specifies settlement at the marginal clearing price and allocation of consortium revenue. The product provides upward load-following reserve only; it does not cover contingency reserve, for which the immediacy and certainty of conventional generating units are more appropriate.

## 3.1 Virtual Load-Following Reserve Product and Market Admission

The proposed upward virtual load-following reserve is provided when a data center operator (DCO), following a dispatch instruction, interrupts and migrates eligible computing tasks from the source side (region $i$) to the destination side (region $j$). A verifiable net source-load reduction is delivered within the product response window, while destination thermal generating units reserve complementary upward capacity for the additional destination load. Virtual reserve uses the same trading granularity as energy, tentatively 15 minutes in this study, with $\Delta t=0.25$ h per interval. This trading interval differs from the maximum 30-minute activation time and minimum one-hour delivery duration (four trading intervals). An awarded resource must activate and deliver as required, recover its ability to offer again after activation, and pass baseline verification. The offerable quantity is determined by the net power reduction and feasible migration set in (17)--(23), not by nominal server capacity. This product meets the same load-following requirement as conventional upward reserve in (57): Section 4.3 considers renewable-output fluctuations, and Section 4.4 considers load-following adjustment during transmission congestion and its potential cost advantage.

Admission is checked for both DCO migration paths and destination generators against five criteria: activation time, response rate, duration, recovery, and baseline verification. The numerical thresholds below are study design parameters, not universal mandatory market values. Reserve markets distinguish products by response and sustained delivery: Zhang et al. (2020) discuss 10-minute and 30-minute products in the Southern China reserve market; IESO (2024) requires its 10-minute and 30-minute reserves to provide energy within the corresponding interval and sustain it for up to one hour. China's *Basic Rules for the Electricity Ancillary Services Market* (2025) and the East China reserve rules (2023) provide for market-specific qualification, capability checks, and settlement. We therefore use a 30-minute activation window and one-hour minimum delivery and add task-specific response, recovery, and deviation criteria. In application, the relevant market's published parameters replace these study values.

**Table: Admission and delivery criteria for the proposed virtual load-following reserve product (study design).**

| Criterion | DCO source side and migration path | GO destination generator | Study threshold |
| --- | --- | --- | --- |
| Activation time | Instruction to net source-load reduction; migration also meets arrival and deadline in (16) | Unit reaches complementary upward capacity in the same window | At most 30 min |
| Response rate | Average MW/min from deliverable net reserve | Verified by $RU_g$, (36), and (41) | DCO at least 0.50 MW/min; other bounds published ex ante |
| Duration | Limited by remaining deadline and interruptible task stock | Maintains commitment, fuel, and headroom | At least 1 h for both |
| Recovery | Migrated tasks finish at the destination; the source gradually restores load and reserve capability with real subsequent tasks | Follows dispatch basepoint and downward ramp $RD_g$; no repeated use of headroom | Tentatively at most 90 min; requires operational testing and is not an optimization constraint |
| Baseline verification | Historical processing and power baselines; metered delivery | Registered base output and measured output increment | Uniform 10% source-delivery tolerance for post-activation assessment only |

The five criteria qualify executable DCO migration paths and destination GO units before clearing; they do not create separate market offer blocks. Net source-load reduction must begin within 30 minutes, while completed migration must also satisfy the arrival and deadline conditions in (16). The generator must meet the headroom and upward-ramp constraints in (36) and (41) over the same response window. A DCO path's response rate is assessed using its deliverable net reserve after the additional migration power in (17). The study threshold of 0.50 MW/min comes from the smallest 15 MW block in the original case divided by 30 minutes; it must not be inferred ex post from the awarded quantity. Both parties must sustain delivery for at least one hour, or four trading intervals, subject to the Section 2 task stock, queue, and deadline constraints and generator commitment, fuel, and capacity. The stated 30-minute, one-hour, and response-rate values are study settings to be calibrated against applicable market rules and operational tests.

Once activation ends, migrated tasks remain at the destination and finish there; return transfer is not required. The source center restores normal processing load gradually using subsequent real tasks, while its load-rebound rate, available task stock, and deliverable net reduction are checked before another offer. The destination generator follows dispatch instructions and its downward-ramp capability $RD_g$ to return to a new normal output basepoint. Neither party may resell the same physical reserve headroom until capability has recovered and been reverified. The tentative 90-minute threshold in the table requires operational validation, excludes task return transfer, and is not a constraint in the optimization of Sections 4--5. Running a fixed idle program is not accepted as source-load recovery: higher metered consumption alone does not demonstrate genuine work or renewed reserve capability. Load rebound must also be managed to avoid a concentrated post-event peak. Conventional generation and demand response returning to normal dispatch or operations after reserve cancellation are described in the [PJM balancing manual](https://www.pjm.com/-/media/DotCom/committees-groups/task-forces/rcstf/2024/20240717/20240717-item-02---rcstf-manual-12-revisions---clean.pdf); data-center rebound concerns are described in the [LBNL report](https://eta-publications.lbl.gov/sites/default/files/demand_response_and_open_automated_demand_response_opportunities_for_data_centers_lbnl-3047e.pdf).

Before market entry, the DCO registers comparable historical processing-rate and source-power baselines, while the GO registers base output $P_{g,t}$, available headroom, and ramp capability. After activation, source net-load reduction and destination generator output increment are verified by meter readings. The study tentatively adopts a 10% source-delivery tolerance only for the proposed ex post settlement assessment in Section 3.3, not as a constraint in the optimization of Sections 4--5. Equation (59) limits awards in each modeled task sample, and renewable-error robust constraints test network and generator feasibility; neither substitutes for testing out-of-sample events or actual metered delivery. The retained Section 6 cases have no such metering data and cannot establish that the admission, recovery, or performance rules have been validated.
## 3.2 Consortium Organization and Market Offers

This paper proposes a cross-regional virtual reserve consortium (CRVRC) business model that participates in the reserve market through joint quantity--price bidding.

The CRVRC comprises a data center operator (DCO) and a generation operator in region $j$ (GO--$j$). The DCO owns IDC facilities in both regions $i$ and $j$. Contracts specify the participants' responsibilities and rights:

1. DCO

The DCO provides the transferable task rate $\sum_{u \in {U_i}} \sum_{v \in {V_j}} {y_{u \to v,t}}$ between IDC sets ${U_i}$ in region $i$ and ${V_j}$ in region $j$. It receives migrated tasks in region $j$, provides bandwidth resources ${\overline{B}_{uv}}$, implements data migration, ensures service quality, shares reserve service revenue, and bears migration and operating costs.

2. GO--$j$

GO--$j$ reserves destination complementary upward generation capacity $\sum_{g\in G_j}R_{\mathrm{gen},g,t}$ to cover the additional destination load from migrated tasks. It supports secure grid operation and receives reserve-service income under the consortium allocation rule.

The CRVRC participates in region $i$'s load-following reserve market as a single entity. The DCO and GO--$j$ submit separate resource quantities and prices; clearing jointly selects task migration and complementary upward destination-generation reserve. Neither all migration paths nor all generator blocks are ranked in advance, and their capacity breakpoints are not merged in advance.

**Joint quantity bidding constraint.**

The consortium's declared reserve capacity $R_{{\mathrm{bid}}}^{i \leftarrow j}\left( t \right)$ must satisfy the solution obtained from (23):

$$
R_{{\mathrm{bid}}}^{i \leftarrow j}\left( t \right) \le R_{{\mathrm{virtual}}}^{i \leftarrow j{\mathrm{*}}}\left( t \right)\qquad (29)
$$

Here, $R_{{\mathrm{virtual}}}^{i \leftarrow j{\mathrm{*}}}\left( t \right)$ is the optimal value of (23) subject to (24)--(28) and the delay, queue, and deadline constraints of Section 2.

**Separate quantity--price offers and joint activation.**

For each feasible migration path $p\in\mathcal P_m$, the DCO offers a deliverable source-side net reserve limit $\overline d_{m,p,t}$ (MW) and a unit reserve price $\lambda_{\mathrm{DCO},m,p,t}$ (CNY/MWh), including migration, opportunity, and risk costs. For each existing block $n\in\mathcal N_g$ of generator $g$, GO--$j$ offers a complementary upward destination-generation reserve limit $\overline z_{g,n,t}$ (MW) and unit reserve price $\lambda_{\mathrm{GO},g,n,t}$ (CNY/MWh). Each participant submits only its own quantity--price information:

$$
\begin{aligned}
\mathcal B_{\mathrm{DCO},m,t}&=\{(\overline d_{m,p,t},\lambda_{\mathrm{DCO},m,p,t}):p\in\mathcal P_m\},\\
\mathcal B_{\mathrm{GO},m,t}&=\{(\overline z_{g,n,t},\lambda_{\mathrm{GO},g,n,t}):g\in G_j,\ n\in\mathcal N_g\}.
\end{aligned}\tag{30}
$$

![Figure 1. Separate DCO and GO offers, joint market clearing, and formation of the consortium activation cost](Figures/revised/figure-1.png)

As shown in Figure 1, the dispatcher jointly selects DCO paths and complementary upward GO reserve subject to migration feasibility, net source load reduction, and destination load-increase constraints. Let $d_{m,p,t}$ and $z_{m,g,n,t}$ denote the accepted source net reserve and destination complementary generation reserve, respectively, and let $r_{m,t}=\sum_p d_{m,p,t}$ be the deliverable source reserve. Destination complementary reserve depends on the actual load increase and generally differs from $r_{m,t}$. Procurement cost is therefore calculated from each party's accepted quantity, with consortium margin $\lambda_{\mathrm{profit},m,t}$ applied per unit of source reserve. The consortium offer cost is

$$
\begin{aligned}
C_{m,t}^{\mathrm{bid}}
  &=\Delta t\left[\sum_{p\in\mathcal P_m}\lambda_{\mathrm{DCO},m,p,t}d_{m,p,t}
  +\sum_{g\in G_j}\sum_{n\in\mathcal N_g}\lambda_{\mathrm{GO},g,n,t}z_{m,g,n,t}
  +\lambda_{\mathrm{profit},m,t}r_{m,t}\right].
\end{aligned}
\tag{31}
$$

The three terms in (31) represent the DCO offer, complementary upward GO reserve offer, and consortium margin. If expressed as a unit price per MW of source reserve, the GO price must be weighted by the actual complementary-reserve-to-source-reserve ratio; equal quantities on the two sides cannot be assumed.

## 3.3 Marginal-Price Settlement and Consortium Revenue Allocation

Upward load-following reserve in region $i$ has a uniform marginal clearing price $\lambda_{\mathrm{clear}}(t)$ (CNY/MWh). Consortium $m$ receives an award $r_{m,t}$. To define a proposed ex post delivery assessment, the DCO registers a source-power baseline $P^{\mathrm{base}}_{m,t}=\sum_{u\in\mathcal U_m^{\mathrm{src}}}P_{\mathrm{DC},u,t,0}(x^0)$ before entry. After activation, source net-load reduction is verified from the meter reading $P^{\mathrm{meas}}_{m,t}$. Deviation is evaluated only when $r_{m,t}>0$ and the reserve has been activated:

$$
R^{\mathrm{meas}}_{m,t}=P^{\mathrm{base}}_{m,t}-P^{\mathrm{meas}}_{m,t},\qquad
\delta_{m,t}=\frac{|R^{\mathrm{meas}}_{m,t}-r_{m,t}|}{r_{m,t}}.
$$

This study tentatively sets the uniform tolerance $\epsilon_{\mathrm{market}}=0.10$. Under this proposed settlement rule, the performance factor, settled capacity, and deduction relative to full payment are

$$
\phi^{\mathrm{perf}}_{m,t}=\begin{cases}1,&\delta_{m,t}\le\epsilon_{\mathrm{market}},\\[2pt]
\epsilon_{\mathrm{market}}/\delta_{m,t},&\delta_{m,t}>\epsilon_{\mathrm{market}},\end{cases}\qquad
r^{\mathrm{settle}}_{m,t}=\phi^{\mathrm{perf}}_{m,t}r_{m,t},\qquad
C^{\mathrm{pen}}_{m,t}=\lambda_{\mathrm{clear}}(t)(r_{m,t}-r^{\mathrm{settle}}_{m,t})\Delta t.
$$

With no activation or deviation beyond the tolerance, $r^{\mathrm{settle}}_{m,t}=r_{m,t}$. The GO's measured output increment over registered base output $P_{g,t}$ verifies its delivery; shared-center baselines and metered deliveries must not be counted twice across consortia. Equation (59) ensures that net source-load reduction covers the award in every modeled task sample, while Section 5 robust constraints check generator and network feasibility under renewable error. These ex ante constraints do not generate actual meter deviations. Out-of-sample task variation, equipment failure, or metering error may still cause real delivery deviations, but the 10% tolerance and deduction function are not included in the optimization of Sections 4--5 and have not been validated by the Section 6 cases. Following the marginal-price settlement principle in (24) of the original LaTeX manuscript, actual reserve income is

$$
R_{\mathrm{revenue},m,t}=\lambda_{\mathrm{clear}}(t)r^{\mathrm{settle}}_{m,t}\Delta t.\tag{31a}
$$

Equation (31a) is a settlement receipt, distinct from the offer procurement costs in (31) and (33). The deduction $C^{\mathrm{pen}}_{m,t}$ is already reflected in reduced settled capacity and must not be subtracted again. The accepted DCO and GO offer-cost contributions are

$$
\begin{aligned}
C_{\mathrm{DCO},m,t}&=\Delta t\sum_{p\in\mathcal P_m}\lambda_{\mathrm{DCO},m,p,t}d_{m,p,t},\\
C_{\mathrm{GO},m,t}&=\Delta t\sum_{g\in G_j}\sum_{n\in\mathcal N_g}\lambda_{\mathrm{GO},g,n,t}z_{m,g,n,t}.
\end{aligned}\tag{31b}
$$

As in (25)--(26) of the original manuscript, the marginal-price receipt is allocated in proportion to these contributions:

$$
\phi_{\mathrm{DCO},m,t}=\frac{C_{\mathrm{DCO},m,t}}{C_{\mathrm{DCO},m,t}+C_{\mathrm{GO},m,t}},\qquad
\phi_{\mathrm{GO},m,t}=\frac{C_{\mathrm{GO},m,t}}{C_{\mathrm{DCO},m,t}+C_{\mathrm{GO},m,t}},\qquad
\phi_{\mathrm{DCO},m,t}+\phi_{\mathrm{GO},m,t}=1.\tag{31c}
$$

If both cost contributions are zero, set $\phi_{\mathrm{DCO},m,t}=\phi_{\mathrm{GO},m,t}=1/2$. The consortium margin remains in the offer cost (31). Under the original allocation rule, the entire clearing receipt is split by the two parties' underlying cost contributions; the margin is not paid a second time. Their revenues and the conservation identity are

$$
\begin{aligned}
R_{\mathrm{revenue,DCO}}^{m}(t)&=\phi_{\mathrm{DCO},m,t}R_{\mathrm{revenue},m,t},\\
R_{\mathrm{revenue,GO}-j}^{m}(t)&=\phi_{\mathrm{GO},m,t}R_{\mathrm{revenue},m,t},\\
R_{\mathrm{revenue,DCO}}^{m}(t)+R_{\mathrm{revenue,GO}-j}^{m}(t)&=R_{\mathrm{revenue},m,t}.
\end{aligned}\tag{31d}
$$

Equations (31a)--(31d) retain the settlement price, participant receipts, cost shares, and total income of (24)--(27) in the original LaTeX manuscript without requiring a premerged consortium bid curve. The GO complementary upward reserve cost appears once in (31b). Independently sold conventional upward generator reserve is settled by its own accepted quantity and does not reuse the same physical headroom or charge.

## 3.4 Strategic Offers and Market-Power Boundaries

The preceding clearing and allocation rules take participant offers as inputs. The objective in (33) does not model how a DCO or GO anticipates the price response to its own offer. When a large DCO controls substantial migratable workload, a small set of feasible paths, or capacity with few substitutes in the source region, it may raise the path offer prices in (30), offer only part of its available capacity, or selectively offer feasible paths. Joint clearing then changes the selected DCO paths and complementary GO upward reserve. These choices may alter the marginal reserve clearing price, but they can also cause the consortium to lose an award. Withholding means offering less than physically available; it does not change the feasible migration capability established in Section 2.

Equation (31a) determines consortium settlement revenue from the clearing price and settled capacity; (31b)--(31d) allocate that revenue according to the accepted parties' reported cost shares. If the GO's reported cost is positive, holding the award and total consortium revenue fixed, a higher reported DCO cost raises its allocation share. In actual clearing, however, the same offer change can alter awards, the marginal price, and GO complementary capacity. Its effect on DCO net income must therefore be evaluated against the resulting clearing outcome and actual costs. Budget-balanced revenue allocation does not establish truthful cost revelation or incentive compatibility. The baseline checks in Section 3.1 limit fictitious source-side load reduction, while joint clearing and capacity matching in Section 4 limit physically infeasible awards; neither alone rules out strategic offers by a price-making participant.

Such offers directly affect virtual-reserve procurement and reserve prices. If the awarded migration is activated, it also changes energy demand at source and destination buses and may affect locational energy prices. The DCO's resulting electricity-bill effect depends on activation timing, its supply contract, and energy settlement rules. This paper does not specify a price-responsive DCO electricity-bill model and does not transfer the energy-market cost or transmission-value result of Brenner et al. (2025) to its reserve market as a demonstrated outcome.

Possible market-design safeguards include registering and independently verifying the pre-offer load baseline, disclosing affiliated participants and available workload and path capacity, and reviewing offers against verifiable costs when substitute supply is limited. Using verified costs or contractually fixed weights instead of reported-cost weights in (31c) could also reduce the incentive to inflate a reported cost merely to increase one's internal revenue share. That alternative would change the present allocation rule and would require separate checks of participation incentives and revenue conservation. These are proposed safeguards; their effectiveness has not been established by the current model or simulations.

# 4 Joint Energy and Reserve Optimization Model

Cross-regional IDC task migration changes electricity demand at both source and destination buses, thereby affecting line flows and reserve activation. Building on the IDC load model in Section 2 and the consortium bidding mechanism in Section 3, the joint energy and reserve optimization method of [Cai et al. (2023b)](#ref-cai2023) is used to incorporate IDC virtual reserve into network-constrained market clearing.

## 4.1 Basic Joint Energy and Reserve Optimization Model

Let $\mathcal N$, $\mathcal G$, $\mathcal L$, and $\mathcal A$ denote the sets of buses, conventional generating units, monitored lines, and regions, respectively. The sets $\mathcal G_n$ and $\mathcal U_n$ contain the generating units and IDCs connected to bus $n$, respectively. According to (2) in Section 2, IDC power comprises task processing power, additional migration power, and baseline power. The total load at bus $n$ is expressed as

$$
D_{n,t}(x)=D_{\mathrm{other},n,t}
+\sum_{u\in\mathcal U_n}\left[\alpha_{u,t}p_{u,t}(x)+P_{\mathrm{mig},u,t}(x)\right]
+\beta_{n,t},\qquad n\in\mathcal N.\tag{32}
$$

Bus demand comprises other demand, task-processing power, additional migration power, and baseline IDC power. For a bus without IDCs, $\beta_{n,t}=0$; baseline power aggregated at bus level is not counted again for individual centers.

Let $x^0$ denote the operating plan without cross-center migration activation and $x^c$ the precommitted migration activation plan following acceptance of the consortium bid. Base-state energy clearing uses $x^0$, while virtual reserve capacity is determined by the power difference between $x^0$ and $x^c$. The joint optimization minimizes generation energy costs, startup costs, and reserve procurement costs:

$$
\min\ C_{\mathrm{market}}=\sum_{t\in\mathcal T}\left\{
\sum_{g\in\mathcal G}\left[F_g(P_{g,t})+SU_{g,t}
+\left(\lambda_{g,t}^{+}r_{g,t}^{+}+\lambda_{g,t}^{-}r_{g,t}^{-}\right)\Delta t\right]
+\sum_{m\in\mathcal M}C_{m,t}^{\mathrm{bid}}\right\}.\tag{33}
$$

The consortium activation cost $C_{m,t}^{\mathrm{bid}}$ is defined in (31) and includes destination generation support. Thus, $R_{\mathrm{gen},g,t}$ is not charged again as directly sold generation reserve. Multiplying each accepted quantity by its offer price and $\Delta t$ gives a procurement cost in CNY.

Under forecast renewable generation $\widehat W_{n,t}$, the system power balance and generating unit capacity constraints are given below.

$$
\sum_{g\in\mathcal G}P_{g,t}+\sum_{n\in\mathcal N}\widehat W_{n,t}
=\sum_{n\in\mathcal N}D_{n,t}(x^0),\tag{34}
$$

Generating unit operating constraints and base-state network constraints are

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

Equation (35) specifies the base-state generation output range. Equation (36) constrains the upward headroom jointly occupied by directly sold upward reserve and destination complementary upward reserve. Equation (37) constrains the downward headroom available for downward reserve. Equations (38) and (39) bound the offered upward and downward reserve capacities, respectively. Equation (40) requires nonnegative destination complementary upward reserve capacity. Equations (41) and (42) constrain the upward and downward power changes achievable within the reserve response time, respectively. Equation (43) describes unit status transitions during startup and shutdown. Equation (44) prohibits simultaneous startup and shutdown within a period, and (45) specifies binary status variables. Equations (46) and (47) are the base-state upward and downward ramping constraints, respectively. Equations (48) and (49) impose minimum up and down times, respectively. Equation (50) calculates startup costs. Equation (51) calculates the remaining number of periods for which the initial status must be maintained, and (52) fixes the unit status during those periods. For example, a unit with a minimum up time of four periods that has already been online for two periods must remain online for another two periods. Equation (53) defines bus net injection; (54) is the line security constraint; (55) defines tie-line flow; and (56) is the tie-line security constraint.

Initial status $v_{g,t_0-1}$ and output $P_{g,t_0-1}$ are known parameters. Minimum up and down times specified in hours are divided by $\Delta t$ and rounded up to period counts. Line and tie-line flow limits are in MW. Equation (34) ensures that bus net injections sum to zero.

## 4.2 Regional Load-Following Reserve Constraints

Let $D_{a,t}^{+}$ and $D_{a,t}^{-}$ denote the upward and downward load-following reserve requirements in region $a$, respectively. An IDC load reduction provides upward reserve; the unidirectional task migration considered here does not provide downward reserve. Regional reserve requirements are imposed as follows:

$$
\sum_{g\in\mathcal G_a}r_{g,t}^{+}
+\sum_{m\in\mathcal M_a}r_{m,t}
\ge D_{a,t}^{+},\qquad
\sum_{g\in\mathcal G_a}r_{g,t}^{-}\ge D_{a,t}^{-}.\tag{57}
$$

Here, $\mathcal M_a$ is the set of consortia providing virtual reserve to region $a$. Each consortium comprises a DCO and the operators of participating thermal generating units. A DCO may own multiple source and destination IDCs, and a generation operator may provide one or several units. Accepted consortium capacity is jointly determined by migration completion time, link bandwidth, queues, task deadlines, net source load reduction, and destination generation support. The market selects quantities from the participants' separate offers subject to

$$
\left\{\begin{aligned}
r_{m,t}&=\sum_{p\in\mathcal P_m}d_{m,p,t},\qquad
0\le d_{m,p,t}\le\overline d_{m,p,t},\\
0&\le\sum_{m:g\in G_j(m)}z_{m,g,n,t}\le\overline z_{g,n,t},\qquad
R_{\mathrm{gen},g,t}=\sum_{m:g\in G_j(m)}\sum_{n\in\mathcal N_g}z_{m,g,n,t},\\
r_{m,t}&\le R_{\mathrm{bid},m,t}^{i\leftarrow j}.
\end{aligned}\right.\tag{58}
$$

Here, $\mathcal P_m$ is the set of feasible migration paths of consortium $m$, $G_j(m)$ is its set of eligible destination generators, $d_{m,p,t}$ is the accepted source-side net reserve from path $p$, $z_{m,g,n,t}$ is the accepted destination support from generator $g$'s existing block $n$, and $R_{\mathrm{bid},m,t}^{i\leftarrow j}$ denotes the offer capacity in (29) for consortium $m$. Equation (58) bounds each offered quantity and aggregates support from the same generator across all consortia. It imposes no common consortium block order. The required destination support is constrained by actual power differences in (60). Equation (36) prevents direct generator reserve sales and consortium support from using the same physical headroom twice. To avoid a reserve shortfall due to task arrival errors, the following constraint holds for each task sample $e=0,\ldots,L$:

$$
\begin{aligned}
r_{m,t}&\le\sum_{u\in\mathcal U_m^{\mathrm{src}}}\left[
P_{\mathrm{DC},u,t,e}(x^0)-P_{\mathrm{DC},u,t,e}(x^c)\right],\quad m\in\mathcal M_a,\ e=0,\ldots,L,\\
\sum_{m\in\mathcal M_a}r_{m,t}&\le\sum_{u\in\mathcal U_a}\left[
P_{\mathrm{DC},u,t,e}(x^0)-P_{\mathrm{DC},u,t,e}(x^c)\right],\quad e=0,\ldots,L.
\end{aligned}\tag{59}
$$

Here, $\mathcal U_m^{\mathrm{src}}$ is the set of source IDCs of consortium $m$, and $\mathcal U_a$ is the set of IDCs providing virtual reserve in region $a$, with each physical center counted once in the latter. The quantities $P_{\mathrm{DC},u,t,e}(x^0)$ and $P_{\mathrm{DC},u,t,e}(x^c)$ are the powers of IDC $u$ under the no-migration and migration activation plans for the same sample, respectively. Equation (59) bounds both each consortium award and the regional total by deliverable net load reduction, preventing the same IDC reduction from being counted by several consortia. No-migration power follows the prescribed baseline, and precommitted migration quantities are constrained by task availability in every sample.

After migrated tasks arrive in the destination region, processing, receiving, and restoration increase local load. Queueing may delay processing beyond the arrival period. Support requirements are therefore determined from the actual power difference in each sample. Denote this difference by $\Delta D_{j,t,e}^{\mathrm{dest}}$:

$$
\left\{\begin{aligned}
\Delta D_{j,t,e}^{\mathrm{dest}}
&=\sum_{v\in V_j}\left[P_{\mathrm{DC},v,t,e}(x^c)-P_{\mathrm{DC},v,t,e}(x^0)\right],\\
R_{\mathrm{consume},e}^{j}(t)&\ge0,\qquad
R_{\mathrm{consume},e}^{j}(t)\ge\Delta D_{j,t,e}^{\mathrm{dest}},\\
R_{\mathrm{consume},e}^{j}(t)&\le\sum_{g\in G_j}R_{\mathrm{gen},g,t},\qquad e=0,\ldots,L.
\end{aligned}\right.\tag{60}
$$

The nonnegative auxiliary quantity $R_{\mathrm{consume},e}^{j}(t)$ represents the complementary upward generation reserve capacity required in the destination region. These linear constraints ensure that consortium-purchased capacity covers at least the positive destination load increment. At its minimum feasible value, $R_{\mathrm{consume},e}^{j}(t)=[\Delta D_{j,t,e}^{\mathrm{dest}}]_+$. The nominal sample $e=0$ corresponds to $R_{\mathrm{consume}}^{j}(t)$ in (20). Generation capacity remains subject to (36) and (41). The cost of $R_{\mathrm{gen},g,t}$ is included in the GO activation term of (31), while directly sold $r_{g,t}^{+}$ is charged at the generating unit's bid price. Migration that cannot be completed within the response window is excluded from immediate reserve provision.

## 4.3 Load-Following Reserve Adjustment under Renewable Generation Fluctuations

Let $\omega_{n,t}$ denote the renewable generation forecast error at bus $n$ and $\Omega_{a,t}$ the aggregate error in region $a$. Following the affine adjustment method of Cai et al. (2023b), generating unit $g$ shares its regional power deviation through participation coefficient $\mu_{g,t}$, subject to

$$
\Omega_{a,t}=\sum_{n\in\mathcal N_a}\omega_{n,t},\qquad
\sum_{g\in\mathcal G_a}\mu_{g,t}=1,\qquad
0\le\mu_{g,t}\le v_{g,t}.\tag{61}
$$

For task arrival sample $e$, let $s=0$ denote the no-migration baseline and $s=c$ the migration activation state, and let $a(g)$ denote the region containing unit $g$. Both states use the same base-state output $P_{g,t}$, renewable error participation coefficient $\mu_{g,t}$, and renewable error $\omega$. The no-migration state can activate only directly purchased upward reserve, whereas the migration activation state can additionally use the destination complementary upward reserve capacity purchased by the consortium. Actual generation output, reserve activation limits, and inter-period ramping constraints are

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

Equation (62) constrains generation output when renewable fluctuations and migration activation occur together. Startup and shutdown transitions use the status variables in (43)--(45). Power balance and line security constraints in the two states are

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

Here, $D_{n,t,e}(x^{s})$ includes task processing power and additional migration power in sample $e$. Equation (63) imposes power balance in both states; (64) is the post-activation line security constraint; (65) defines actual tie-line flow; and (66) is the tie-line security constraint. Both security constraints hold for every task sample and admissible renewable forecast error. Generating units adjust output in response to renewable errors. Cross-center task migration must be completed in advance and is not treated as an instantaneous automatic generation control resource.

## 4.4 Load-Following Reserve Adjustment under Transmission Congestion

Transmission congestion does not change network topology, so the base and activation states use the same power transfer distribution factors. For the same task arrival sample, $x^0$ denotes a feasible operating plan without cross-center migration, and $x^c$ denotes the plan that activates prepared task migration and destination support. The changes in bus net injection and generation output between the two states are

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

The injection increment at a source bus depends jointly on reduced task processing load and additional sending power. At a destination bus, processing, receiving, and restoration power must also be included. The second equality requires the same $P_{g,t}$, $\mu_{g,t}$, and $\omega$ in both states. Both sets of $\delta$ are determined by (62)--(64) and the corresponding task constraints. Under a lossless DC power flow model, incremental activation balance and line limits are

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

Here, $F_{l,t,e}^{0}(\omega)$ is the no-migration reference flow under the same task sample and renewable error. Equation (68) follows by subtracting (63) for the two states; it does not require migration and renewable fluctuations to occur at different times. Tie-lines satisfy (66) in both states. The no-migration reference must be feasible after preventive dispatch. Migration activation also satisfies the arrival-period and nominal deadline constraints in (20) and (17), respectively. If network losses are included, the right-hand side of (68) becomes the difference in losses between the states, and the line model must be extended accordingly.

# 5 Robust Reformulation and Solution Procedure

## 5.1 Renewable Energy Uncertainty Set and Task Samples

Renewable generation forecast errors are represented by a box uncertainty set:

$$
W_{\mathrm{actual},n,t}=\widehat W_{n,t}+\omega_{n,t},\qquad
\boldsymbol\omega_t\in\mathcal W_t
=\prod_{n\in\mathcal N_{\mathrm{RE}}}
[\underline\omega_{n,t},\overline\omega_{n,t}],\qquad
\mathcal W=\prod_{t\in\mathcal T}\mathcal W_t.\tag{70}
$$

Here, $\mathcal N_{\mathrm{RE}}$ is the set of buses with renewable generation, and $\omega$ and its bounds are measured in MW. Task arrival errors are represented separately by samples $\xi_e$, $e=1,\ldots,L$. Their deadline losses $H_e(x)$ are measured in tasks and evaluated using the CVaR model for deadline loss. For each task sample, power system constraints must hold throughout the renewable energy box uncertainty set, without specifying a joint probability distribution for the two types of error.

## 5.2 Robust Counterparts of Reserve Activation and Network Constraints

The regional renewable error bounds are $\underline\Omega_{a,t}=\sum_{n\in\mathcal N_a\cap\mathcal N_{\mathrm{RE}}}\underline\omega_{n,t}$ and $\overline\Omega_{a,t}=\sum_{n\in\mathcal N_a\cap\mathcal N_{\mathrm{RE}}}\overline\omega_{n,t}$. Since $\mu_{g,t}\ge0$, the reserve activation and inter-period ramping constraints in (62) hold for all errors in the box uncertainty set (70) if and only if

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

The first two rows of (71) check reserve activation against the regional error endpoints; the last two rows check ramping under the most adverse combination of errors in adjacent periods. Output before the initial period is known, and the corresponding $\delta$ and $\Omega$ are set to zero. Because regional participation coefficients sum to 1 in (61), renewable errors and affine generation adjustments cancel in the power balance (63). Its deterministic part can therefore be checked at zero error. Let $n(g)$ denote the bus to which unit $g$ is connected and $a(n)$ the region containing bus $n$. Line sensitivity, reference flow at zero forecast error, and actual flow are expressed as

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

The first term of $A_{l,n,t}$ represents the direct flow effect of a 1 MW increase in renewable injection at bus $n$, while the second represents the effect of generation reductions within the same region according to the participation coefficients. The upper and lower line flow conditions that ensure (64) for all $\boldsymbol\omega_t\in\mathcal W_t$ are, respectively,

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

The net tie-line flow sensitivity, zero-error reference flow, and actual flow are defined as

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

Under box uncertainty, the upper and lower tie-line flow constraints are, respectively,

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

Equation (75) defines net tie-line flow sensitivity, reference flow, and actual flow. Equations (76)--(77) verify tie-line security in both task operating states. Linear auxiliary variables represent the individual maximum and minimum terms in implementation. If $\mu_{g,t}$ is a decision variable, $A_{l,n,t}$ and $A_{\mathrm{tie},j,n,t}$ remain affine in it. The incremental activation flow in (69) and the constraints in (73)--(74) and (76)--(77) use the same task sample, renewable error, and network parameters.

## 5.3 Joint Solution Using Multi-Cut Benders Decomposition

Migration routes, quantities, bandwidth, and arrival periods are determined before reserve bids are submitted, and the same plan applies to all task samples. Let $h_t(e)$ denote the task arrival history observed up to period $t$ in sample $e$. Current arrivals are observed before processing begins in period $t$, whereas future arrivals remain unknown. The common master decisions $X$ include unit commitment, base-state generation output, accepted reserve capacity, participation coefficients, the migration plan, and processing rates $\bar p_{u,t,h}^{c}$ indexed by observed history $h$. When $h_t(e)=h_t(e')$, samples $e$ and $e'$ share the same $\bar p_{u,t,h}^{c}$. Subsequent processing rates may differ once actual arrivals diverge. Migration quantities cannot exceed available tasks in any sample.

Let $q_e$ be a lower bound on the deadline loss in sample $e$, $\eta$ the VaR quantile threshold, and $z_e$ the nonnegative excess loss. Let $\mathcal C_{\mathrm{opt},e}$ and $\mathcal C_{\mathrm{fea},e}$ denote the sets of generated optimality and feasibility cuts, respectively. The master problem is

$$
\begin{aligned}
(\mathrm{MP})\quad\min_{X,\eta,\boldsymbol z,\boldsymbol q}\quad
&C_{\mathrm{market}}(X)\quad\text{see (33)}\\
\mathrm{s.t.}\quad
&X\text{ satisfies the common-decision constraints (1), (20), (22), (16), (29), (34)--(58), and (61)},\\
&z_e\ge q_e-\eta,\quad z_e\ge0,\quad q_e\ge0,\quad e=1,\ldots,L,\\
&\eta+\frac{1}{(1-\theta)L}\sum_{e=1}^{L}z_e\le\psi,\\
&q_e\ge\pi_{e,j}^{\mathsf T}(b_e-T_eX),\quad j\in\mathcal C_{\mathrm{opt},e},\\
&\rho_{e,j}^{\mathsf T}(b_e-T_eX)\le0,\quad j\in\mathcal C_{\mathrm{fea},e}.
\end{aligned}\tag{78}
$$

The subproblems verify sample-specific deliverable capacity in (59). The master problem fixes the migration plan and determines processing rates for each observed history; sample indices alone do not change decisions under an identical history. Iteratively generated cuts make $q_e$ a lower bound on sample loss $H_e$. Once all necessary cuts have been generated, $q_e\ge H_e$, and $q_e=H_e$ can be chosen without changing feasibility. The risk limit $\psi$ is measured in tasks.

For a given $X$, the subproblem for sample $e$ spans the entire scheduling horizon and minimizes the number of unfinished tasks at the deadline:

$$
\begin{aligned}
(\mathrm{SP}_e)\quad Q_e(X)=\min_{Y_e}\quad
&H_e=\Delta t\sum_{u\in U}\sum_{\tau=t_0}^{t_D}
\left[a_{u,\tau}(\xi_e)-p_{u,\tau,e}^{c}\right]\\
\mathrm{s.t.}\quad
&\text{Task conservation and processing limits: (14)--(15), (18), and (22)},\\
&\text{Migration arrival and deliverability: (20), (16)--(22), and (24)--(28)},\\
&\text{Two-state load, output, balance, and network constraints: (59)--(60) and (62)--(69)},\\
&\text{Renewable uncertainty robust counterparts: (71), (73)--(74), and (76)--(77)},\\
&p_{u,t,e}^{0}=\bar p_{u,t,h_t(e)}^{0},\qquad
p_{u,t,e}^{c}=\bar p_{u,t,h_t(e)}^{c},\\
&H_0=0\quad\text{only when }e=0\text{ is the nominal sample; see (17)}.
\end{aligned}\tag{79}
$$

The vector $Y_e$ contains continuous sample-specific processing rate copies, queue remainders, generation adjustments, and the loss variable $H_e$. No-migration processing rates $\bar p_{u,t,h}^{0}$ follow a prescribed baseline rule using only observed information and are not free decisions for increasing reserve capacity. Migration-state processing rates are selected in the master problem by observed history, and their subproblem copies must equal the corresponding $\bar p_{u,t,h}^{c}$. Migration quantities are zero in the no-migration state, while the activation state uses the fixed migration plan. Both states satisfy task conservation (15). The nominal sample $e=0$ separately satisfies (17) and is excluded from the equally weighted CVaR samples $e=1,\ldots,L$. Risk loss and bus loads use the same sample-specific processing schedule.

With $X$ fixed, the subproblem minimizes unfinished tasks at the deadline to verify queue and network feasibility for the common plan in sample $e$. Processing rates have already been selected in the master problem and are not independently reselected in the subproblem. To construct Benders cuts, the linear subproblem (79) can be written as

$$
\begin{aligned}
Q_e(X)=\min_{Y_e}\quad &c_e^{\mathsf T}Y_e\\
\mathrm{s.t.}\quad &W_eY_e\ge b_e-T_eX,\\
&Y_e\ge0.
\end{aligned}
$$

Here, $W_e$ and $T_e$ are the constraint coefficient matrices of continuous variables $Y_e$ and common decisions $X$, respectively; $b_e$ is the known right-hand-side vector containing actual task arrivals in the sample. The inequality $W_eY_e\ge b_e-T_eX$ collects all linear constraints in (79), with each equality represented by two opposing inequalities.

After solving a subproblem, its optimal dual solution $\pi_{e,j}$ generates a loss lower-bound constraint. If the subproblem is infeasible, a dual extreme ray $\rho_{e,j}$ generates a feasibility constraint:

$$
q_e\ge\pi_{e,j}^{\mathsf T}(b_e-T_eX),\qquad
\rho_{e,j}^{\mathsf T}(b_e-T_eX)\le0.\tag{80}
$$

The master problem and all sample subproblems are solved alternately until the gap between the upper and lower bounds on the procurement objective reaches the prescribed tolerance. This multi-cut Benders method follows [Laporte and Louveaux (1993)](#ref-laporte1993) and [Noyan (2012)](#ref-noyan2012), with adjustments for inter-period queues and CVaR constraints.

# 6 Simulation Analysis

## 6.1 Simulation Scenario Settings

The following scenarios, figures, tables, and numerical results remain baseline results of the original deterministic model and its original participant-sorting, breakpoint-merging bidding algorithm. They do not validate the product admission, separate-offer, joint-clearing, marginal-price settlement, and allocation mechanisms revised in Section 3, nor the newly introduced queue, migration completion time, deadline, or CVaR constraints. The original case-study costs and receipts retain their original calculation basis; specifying a 15-minute trading interval here does not justify simply multiplying those values by $\Delta t=0.25$ h or presenting them as new-mechanism settlement results. Equation (59) and Section 5 robust constraints establish feasibility only within modeled task samples and renewable-error bounds; these cases do not simulate out-of-sample delivery deviations, actual metering, load recovery, or the proposed ex post deduction in Section 3.3. The new constraints may reduce feasible reserve capacity and increase bid prices. Quantifying these effects requires recalculation with task data sizes, distances, bandwidth, deadlines, metering data, uncertainty samples, $\theta$, and $\kappa_t$.

Table 1 compares the three market participation structures. Scenario 1 includes conventional reserve resources only. Scenario 2 introduces one cross-regional virtual reserve consortium, CRVRC-1. Scenario 3 retains CRVRC-1 and adds CRVRC-2 and CRVRC-3, while expanding the bid capacity of conventional reserve supplier S1. Reserve demand is 100 MW in all three scenarios. For scenarios involving virtual reserve, the profit coefficient $\lambda_{\mathrm{profit}}^k(t)$ is 0.5. Tables 2–14 give the scenario parameters.

**Table 1. Comparison of the three simulation scenarios.**

| Item | Scenario 1: conventional reserve baseline | Scenario 2: one CRVRC | Scenario 3: three CRVRCs |
|---|---|---|---|
| Purpose | Establish a conventional reserve baseline | Assess the effect of introducing one CRVRC | Assess competition among three CRVRCs |
| Market participants | Conventional suppliers S1 and S2 | CRVRC-1 and conventional supplier S1 | CRVRC-1, CRVRC-2, CRVRC-3, and conventional supplier S1 |
| Number of CRVRCs | 0 | 1 | 3 |
| DCO configuration | None | DCO-1: four data centers and four migration routes | DCO-1, DCO-2, and DCO-3: 12 data centers and 12 migration routes |
| GO configuration | None | GO-$j$-1: two units, five bid tiers, 75 MW total reserve capacity | GO-$j$-1, GO-$j$-2, and GO-$j$-3: seven units, 17 bid tiers, 289 MW total reserve capacity |
| Conventional reserve configuration | S1: two units, five tiers, 75 MW; S2: two units, five tiers, 90 MW | S1: two units, five tiers, 75 MW | S1: three units, eight tiers, 125 MW |
| Conventional reserve bid range | S1: 48–60 CNY/MWh; S2: 62–80 CNY/MWh | S1: 48–60 CNY/MWh | S1: 48–75 CNY/MWh |
| Reserve requirement | 100 MW | 100 MW | 100 MW |
| Consortium profit coefficient $\lambda_{\mathrm{profit}}^k(t)$ | Not applicable | 0.5 | 0.5 |
| Main change from preceding scenario | Baseline | Replace S2 with CRVRC-1; S1 unchanged | Retain CRVRC-1; add CRVRC-2 and CRVRC-3; expand S1 from two to three units |

## 6.2 Simulation Results

### 6.2.1 Scenario 1: Market Clearing Results in the Baseline Scenario

**Table 2. Parameters of conventional reserve supplier S1 in Scenario 1.**

| Unit  | Tier | $\boldsymbol{\Delta R_g^n}$ (MW) | $\boldsymbol{\lambda_g^n}$ ($\mathrm{CNY/MWh}$) |
| ----- | ---- | ----------------------------------- | ---------------------------------------------------- |
| G1--1 | 1    | 15                                  | 48                                                   |
| G1--1 | 2    | 15                                  | 52                                                   |
| G1--1 | 3    | 10                                  | 58                                                   |
| G1--2 | 1    | 20                                  | 54                                                   |
| G1--2 | 2    | 15                                  | 60                                                   |

**Table 3. Parameters of conventional reserve supplier S2 in Scenario 1.**

| Unit  | Tier | $\boldsymbol{\Delta R_g^n}$ (MW) | $\boldsymbol{\lambda_g^n}$ ($\mathrm{CNY/MWh}$) |
| ----- | ---- | ----------------------------------- | ---------------------------------------------------- |
| G2--1 | 1    | 20                                  | 62                                                   |
| G2--1 | 2    | 20                                  | 68                                                   |
| G2--1 | 3    | 15                                  | 75                                                   |
| G2--2 | 1    | 15                                  | 72                                                   |
| G2--2 | 2    | 20                                  | 80                                                   |

![Figure 2. Conventional reserve supply curve](Figures/revised/figure-2.png)

![Figure 3. Market clearing results in Scenario 1: (a) awarded reserve capacity by supplier; (b) supplier costs and revenues](Figures/revised/figure-3.png)

![Figure 4. Cost and revenue analysis in Scenario 1: (a) supplier cost breakdown; (b) total system cost and supplier revenue](Figures/revised/figure-4.png)

As shown in Figure 2, the reserve requirement in Scenario 1 is 100 MW and the market clearing price is 68 CNY/MWh. Figure 3(a) shows that units G1--1 and G1--2 of supplier S1 are awarded 40 MW and 35 MW, respectively. S1 thus supplies 75 MW, or 75% of the reserve requirement. Unit G2--1 of supplier S2 supplies the remaining 25 MW, or 25%. Figure 3(b) shows costs of 4060 CNY for S1 and 1580 CNY for S2, with corresponding revenues of 5100 CNY and 1700 CNY. In Figure 4(a), S1 and S2 account for 72.0% and 28.0% of total supplier costs, respectively. Figure 4(b) gives a total system cost of 5640 CNY and aggregate supplier revenue of 6800 CNY at the uniform clearing price. Here and below, costs refer to cost bids. This scenario provides the baseline for comparing market clearing and economic outcomes after virtual reserve is introduced.

### 6.2.2 Scenario 2: Market Clearing Results with One Virtual Reserve Consortium

**Table 4. Parameters of DCO-1 in Scenario 2.**

| Data center | Region  | $\boldsymbol{\bar{p}_u}$ ($\mathrm{task/h}$) | $\boldsymbol{\alpha_u}$ ($\mathrm{MWh/task}$) | $\boldsymbol{p_{u,t}^{\mathrm{base}}}$ ($\mathrm{task/h}$) |
| -------- | ----- | ------------------------------------------------- | -------------------------------------------------- | --------------------------------------------------------------- |
| $u_1$  | $i$ | 200000                                            | 0.00050                                            | 50000                                                           |
| $u_2$  | $i$ | 150000                                            | 0.00048                                            | 40000                                                           |
| $v_1$  | $j$ | 180000                                            | 0.00040                                            | 60000                                                           |
| $v_2$  | $j$ | 200000                                            | 0.00045                                            | 50000                                                           |

**Table 5. Migration route parameters of DCO-1 in Scenario 2.**

| Route          | $\boldsymbol{\bar{y}_{u\to v}}$ ($\mathrm{task/h}$) | $\boldsymbol{C_{\mathrm{mig}}^{u,v}}$ ($\mathrm{CNY/task}$) | $\boldsymbol{C_{\mathrm{opp}}^{u,v}}$ ($\mathrm{CNY/task}$) | $\boldsymbol{C_{\mathrm{risk},legacy}^{u,v}}$ ($\mathrm{CNY/task}$) |
| ------------- | -------------------------------------------------------- | ---------------------------------------------------------------- | ---------------------------------------------------------------- | ------------------------------------------------------------------------ |
| $(u_1,v_1)$ | 80000                                                    | 0.0015                                                           | 0.0050                                                           | 0.00005                                                                  |
| $(u_1,v_2)$ | 60000                                                    | 0.0018                                                           | 0.0050                                                           | 0.00005                                                                  |
| $(u_2,v_1)$ | 70000                                                    | 0.0016                                                           | 0.0048                                                           | 0.00005                                                                  |
| $(u_2,v_2)$ | 50000                                                    | 0.0020                                                           | 0.0048                                                           | 0.00005                                                                  |

**Table 6. Parameters of GO-$j$-1 in Scenario 2.**

| Unit    | Tier | $\boldsymbol{\Delta R_g^n}$ (MW) | $\boldsymbol{\lambda_g^n}$ ($\mathrm{CNY/MWh}$) |
| ------- | ---- | ----------------------------------- | ---------------------------------------------------- |
| $g_1$ | 1    | 15                                  | 24                                                   |
| $g_1$ | 2    | 15                                  | 28                                                   |
| $g_1$ | 3    | 10                                  | 32                                                   |
| $g_2$ | 1    | 20                                  | 26                                                   |
| $g_2$ | 2    | 15                                  | 30                                                   |

**Table 7. Parameters of conventional reserve supplier S1 in Scenario 2.**

| Unit  | Tier | $\boldsymbol{\Delta R_g^n}$ (MW) | $\boldsymbol{\lambda_g^n}$ ($\mathrm{CNY/MWh}$) |
| ----- | ---- | ----------------------------------- | ---------------------------------------------------- |
| G1--1 | 1    | 15                                  | 48                                                   |
| G1--1 | 2    | 15                                  | 52                                                   |
| G1--1 | 3    | 10                                  | 58                                                   |
| G1--2 | 1    | 20                                  | 54                                                   |
| G1--2 | 2    | 15                                  | 60                                                   |

![Figure 5. Aggregate market supply curve in Scenario 2](Figures/revised/figure-5.png)

![Figure 6. Market clearing results in Scenario 2: (a) awarded reserve capacity by market participant; (b) participant costs and revenues](Figures/revised/figure-6.png)

As shown in Figure 5, with a reserve requirement of 100 MW, the clearing price in Scenario 2 is 58.00 CNY/MWh. CRVRC-1 clears before conventional supplier S1 because its bid is lower; S1 meets the remaining requirement. Figure 6(a) shows that CRVRC-1 is awarded its entire available capacity of 44.20 MW and S1 is awarded 55.80 MW. Figure 6(b) gives costs of 1745.20 CNY for CRVRC-1 and 2916.40 CNY for S1, and revenues of 2563.60 CNY and 3236.40 CNY, respectively. Total system cost is 4661.60 CNY. Compared with Scenario 1, the clearing price falls from 68.00 to 58.00 CNY/MWh and total system cost falls from 5640.00 to 4661.60 CNY. In this baseline case, introducing virtual reserve therefore reduces the reserve procurement cost.

### 6.2.3 Scenario 3: Market Clearing Results with Multiple Virtual Reserve Consortia

CRVRC-1 retains its configuration from Scenario 2. The parameters of DCO-1, its migration routes, and GO-$j$-1 are therefore those in Tables 4–6. The following tables give the parameters of the additional CRVRC-2 and CRVRC-3 and the expanded conventional reserve supplier S1.

**Table 8. Parameters of DCO-2 in Scenario 3.**

| Data center | Region  | $\boldsymbol{\bar{p}_u}$ ($\mathrm{task/h}$) | $\boldsymbol{\alpha_u}$ ($\mathrm{MWh/task}$) | $\boldsymbol{p_{u,t}^{\mathrm{base}}}$ ($\mathrm{task/h}$) |
| -------- | ----- | ------------------------------------------------- | -------------------------------------------------- | --------------------------------------------------------------- |
| $u_3$  | $i$ | 180000                                            | 0.00047                                            | 45000                                                           |
| $u_4$  | $i$ | 160000                                            | 0.00050                                            | 50000                                                           |
| $v_3$  | $j$ | 200000                                            | 0.00042                                            | 55000                                                           |
| $v_4$  | $j$ | 190000                                            | 0.00048                                            | 60000                                                           |

**Table 9. Migration route parameters of DCO-2 in Scenario 3.**

| Route          | $\boldsymbol{\bar{y}_{u\to v}}$ ($\mathrm{task/h}$) | $\boldsymbol{C_{\mathrm{mig}}^{u,v}}$ ($\mathrm{CNY/task}$) | $\boldsymbol{C_{\mathrm{opp}}^{u,v}}$ ($\mathrm{CNY/task}$) | $\boldsymbol{C_{\mathrm{risk},legacy}^{u,v}}$ ($\mathrm{CNY/task}$) |
| ------------- | -------------------------------------------------------- | ---------------------------------------------------------------- | ---------------------------------------------------------------- | ------------------------------------------------------------------------ |
| $(u_3,v_3)$ | 75000                                                    | 0.0016                                                           | 0.0047                                                           | 0.00005                                                                  |
| $(u_3,v_4)$ | 65000                                                    | 0.0019                                                           | 0.0047                                                           | 0.00005                                                                  |
| $(u_4,v_3)$ | 70000                                                    | 0.0017                                                           | 0.0050                                                           | 0.00005                                                                  |
| $(u_4,v_4)$ | 60000                                                    | 0.0021                                                           | 0.0050                                                           | 0.00005                                                                  |

**Table 10. Parameters of GO-$j$-2 in Scenario 3.**

| Unit    | Tier | $\boldsymbol{\Delta R_g^n}$ (MW) | $\boldsymbol{\lambda_g^n}$ ($\mathrm{CNY/MWh}$) |
| ------- | ---- | ----------------------------------- | ---------------------------------------------------- |
| $g_3$ | 1    | 18                                  | 27                                                   |
| $g_3$ | 2    | 18                                  | 31                                                   |
| $g_3$ | 3    | 14                                  | 36                                                   |
| $g_4$ | 1    | 22                                  | 29                                                   |
| $g_4$ | 2    | 18                                  | 34                                                   |

**Table 11. Parameters of DCO-3 in Scenario 3.**

| Data center | Region  | $\boldsymbol{\bar{p}_u}$ ($\mathrm{task/h}$) | $\boldsymbol{\alpha_u}$ ($\mathrm{MWh/task}$) | $\boldsymbol{p_{u,t}^{\mathrm{base}}}$ ($\mathrm{task/h}$) |
| -------- | ----- | ------------------------------------------------- | -------------------------------------------------- | --------------------------------------------------------------- |
| $u_5$  | $i$ | 190000                                            | 0.00046                                            | 48000                                                           |
| $u_6$  | $i$ | 170000                                            | 0.00049                                            | 42000                                                           |
| $v_5$  | $j$ | 185000                                            | 0.00046                                            | 58000                                                           |
| $v_6$  | $j$ | 195000                                            | 0.00044                                            | 52000                                                           |

**Table 12. Migration route parameters of DCO-3 in Scenario 3.**

| Route          | $\boldsymbol{\bar{y}_{u\to v}}$ ($\mathrm{task/h}$) | $\boldsymbol{C_{\mathrm{mig}}^{u,v}}$ ($\mathrm{CNY/task}$) | $\boldsymbol{C_{\mathrm{opp}}^{u,v}}$ ($\mathrm{CNY/task}$) | $\boldsymbol{C_{\mathrm{risk},legacy}^{u,v}}$ ($\mathrm{CNY/task}$) |
| ------------- | -------------------------------------------------------- | ---------------------------------------------------------------- | ---------------------------------------------------------------- | ------------------------------------------------------------------------ |
| $(u_5,v_5)$ | 78000                                                    | 0.0017                                                           | 0.0046                                                           | 0.00005                                                                  |
| $(u_5,v_6)$ | 68000                                                    | 0.0020                                                           | 0.0046                                                           | 0.00005                                                                  |
| $(u_6,v_5)$ | 72000                                                    | 0.0018                                                           | 0.0049                                                           | 0.00005                                                                  |
| $(u_6,v_6)$ | 62000                                                    | 0.0022                                                           | 0.0049                                                           | 0.00005                                                                  |

**Table 13. Parameters of GO-$j$-3 in Scenario 3.**

| Unit    | Tier | $\boldsymbol{\Delta R_g^n}$ (MW) | $\boldsymbol{\lambda_g^n}$ ($\mathrm{CNY/MWh}$) |
| ------- | ---- | ----------------------------------- | ---------------------------------------------------- |
| $g_5$ | 1    | 20                                  | 28                                                   |
| $g_5$ | 2    | 18                                  | 33                                                   |
| $g_6$ | 1    | 16                                  | 30                                                   |
| $g_6$ | 2    | 16                                  | 35                                                   |
| $g_6$ | 3    | 12                                  | 40                                                   |
| $g_7$ | 1    | 22                                  | 32                                                   |
| $g_7$ | 2    | 20                                  | 38                                                   |

**Table 14. Parameters of conventional reserve supplier S1 in Scenario 3.**

| Unit  | Tier | $\boldsymbol{\Delta R_g^n}$ (MW) | $\boldsymbol{\lambda_g^n}$ ($\mathrm{CNY/MWh}$) |
| ----- | ---- | ----------------------------------- | ---------------------------------------------------- |
| G1--1 | 1    | 15                                  | 48                                                   |
| G1--1 | 2    | 15                                  | 52                                                   |
| G1--1 | 3    | 10                                  | 58                                                   |
| G1--2 | 1    | 20                                  | 54                                                   |
| G1--2 | 2    | 15                                  | 60                                                   |
| G1--3 | 1    | 18                                  | 62                                                   |
| G1--3 | 2    | 17                                  | 68                                                   |
| G1--3 | 3    | 15                                  | 75                                                   |

![Figure 7. Aggregate market supply curve in Scenario 3](Figures/revised/figure-7.png)

![Figure 8. Market clearing results in Scenario 3: (a) awarded reserve capacity by market participant; (b) participant costs and revenues](Figures/revised/figure-8.png)

Figure 7 shows a clearing price of 43.01 CNY/MWh for the 100 MW reserve requirement. With multiple consortia competing, the lower-priced virtual reserve resources clear first, while conventional supplier S1 receives no award. Relative to the 58.00 CNY/MWh price in Scenario 2, the price falls by 14.99 CNY/MWh, or 25.8%.

As shown in Figure 8(a), all 44.20 MW of CRVRC-1's available reserve capacity is awarded. CRVRC-2 and CRVRC-3 receive awards of 35.80 MW and 20.00 MW, respectively, jointly meeting the 100 MW requirement; S1 receives 0 MW. Figure 8(b) shows costs of 1745.20, 1503.51, and 845.51 CNY for CRVRC-1, CRVRC-2, and CRVRC-3, respectively, and corresponding revenues of 1901.07, 1539.78, and 860.21 CNY. Total system cost is 4094.23 CNY, which is 567.37 CNY, or approximately 12.2%, below that in Scenario 2. Consortium profits are 155.87, 36.27, and 14.70 CNY, respectively. Thus, competition among consortia reduces the clearing price and reserve procurement cost while narrowing their profit margins, particularly for CRVRC-2 and CRVRC-3. S1's lack of an award indicates stronger competitive pressure on conventional reserve suppliers when virtual reserve is abundant and priced more competitively.

## 6.3 Design of a Strategic-Offer Case Study (Not Yet Implemented)

To test the market-power risks identified in Section 3.4, a future study will rerun the cases using the separate-offer and joint-clearing model in Sections 4 and 5. The single-consortium structure of Scenario 2 and the multiple-consortium structure of Scenario 3 will represent weaker and stronger substitute competition, respectively; uncongested and congested network states will be compared under otherwise matched physical conditions. The existing Scenario 1--3 figures and values were generated by the original deterministic sorting-and-merging algorithm. They are baseline results of that algorithm, not strategic-offer or revised-clearing outcomes.

Within each comparison, task demand, physical migration capability, GO and other supplier offers, and actual resource costs will be fixed. A designated large DCO may choose path-specific offer markups and the share of verified feasible capacity it offers. The planned comparison includes its baseline offer; the offer maximizing its own net income within a prespecified finite set of markups and capacity shares after anticipating market reclearing; and the best permitted offer and its recleared outcome when a verified-cost-based review is imposed on the same strategy set. The review constrains acceptable DCO offers and does not automatically change the reported-cost allocation weights in (31c). Contract-based allocation weights would require a separate mechanism comparison. This is a restricted unilateral best-response design, not a claim of a multi-participant game equilibrium.

For each case, the planned metrics are the DCO's award, settlement receipt under (31d), and net income after actual migration, opportunity, and risk costs; the GO's allocation share; the marginal reserve clearing price; actual market settlement payments; and system cost assessed at the same underlying resource costs. Offer-based procurement costs in (33), marginal-price settlement payments, and actual resource costs will be reported separately so that payment effects are not confused with efficiency effects. Quantifying an electricity-bill effect after activation would first require the DCO supply contract, activation timing, and energy settlement rule. Price-forecast errors in strategic behavior also remain for future study: the existing task samples, CVaR term, and renewable uncertainty set do not substitute for that behavioral sensitivity analysis.

# 7 Conclusions and Outlook

This paper proposes cross-regional virtual reserve services provided by AI computing centers primarily performing checkpointable training, batch inference, genetic testing, and rendering tasks. The extended model links task rates and data sizes measured in GB to processing capacity, physical bandwidth, scheduling-period duration, queue states, migration completion time, and a common deadline. Sample-based CVaR maps unfinished tasks at the deadline to monetary risk costs.

With other conditions fixed, queue, transmission, and deadline constraints can only reduce the feasible region for spatial migration and cannot increase available reserve capacity. Capacity may remain unchanged when communication links and response windows are sufficient, while short windows prevent some links from providing reserve in time. Adding CVaR risk costs may increase bid prices. This paper also specifies admission to load-following reserve, marginal-price settlement, and allocation by accepted cost shares, with renewable-fluctuation and transmission-congestion activation constraints in Section 4. Section 3.4 identifies how a large DCO could affect reserve outcomes through its offers, available-capacity declarations, and reported-cost share; Section 6.3 sets out a case-study design to test that risk and an offer-review measure. The retained simulations demonstrate only the economics of the original deterministic baseline. They do not validate the new admission, settlement, or strategic-behavior mechanisms or quantify the extended model's effects on capacity and prices. Doing so requires communication, deadline, metering, and uncertainty parameters and rerunning the cases. Existing task samples, CVaR, and renewable robust constraints address task and generation uncertainty, but strategic participants' price-forecast errors have not been assessed.

## Author Contributions

Conceptualization, J.Z., W.D., and P.Y.; methodology, J.L. and Z.Z.; software, J.L., Y.W., and Z.Z.; validation, J.L., H.F., Q.W., Y.W., and Z.Z.; formal analysis, J.L. and Z.Z.; investigation, J.L. and Z.Z.; resources, H.F., Q.W., and P.Y.; data curation, J.L., H.F., Q.W., and Y.W.; writing--original draft preparation, J.L. and Z.Z.; writing--review and editing, J.Z., J.L., H.F., Q.W., Y.W., W.D., Z.Z., and P.Y.; visualization, J.L., Y.W., and Z.Z.; supervision, J.Z., W.D., and P.Y.; project administration, J.Z. and P.Y.; funding acquisition, J.Z. All authors have read and agreed to the manuscript.

## Funding

This research was funded by the Science and Technology Project of Guangdong Power Grid Co., Ltd., grant number GDKJXM20250212 (038100KC25020001).

## Institutional Review Board Statement

Not applicable.

## Informed Consent Statement

Not applicable.

## Data Availability Statement

No new data were generated or analyzed in this study. Data sharing is therefore not applicable.

## Acknowledgments

Not applicable.

## Conflicts of Interest

The authors declare no conflicts of interest. The funder had no role in study design; data collection, analysis, or interpretation; manuscript preparation; or the decision to publish.

# Nomenclature and Abbreviations

Symbols are grouped by model component. In combined entries, units follow the order of symbols; “—” denotes dimensionless or not applicable.

## Sets and indices

| Symbol | Meaning | Unit |
| --- | --- | --- |
| $t,\tau,t_0,t_D$ | Scheduling period, summation period, and batch release and deadline periods | — |
| $u,v$; $i,j,a,n,g,m,k$ | Indices of data centers; source/destination and general regions, buses, generators, consortia, and bid blocks | — |
| $d,D,e,L,l$ | Elapsed-period index and limit, task-arrival sample index and count, and line index | — |
| $s\in\{0,c\}$ | Operating state: no migration or migration activation | — |
| $U,U_i,V_j,G_j$ | All data centers, source centers, destination centers, and destination complementary upward-reserve generators | — |
| $\mathcal E,\mathcal E_{\mathrm{res},t},\mathcal A_{v,t\prime},\mathcal M_{u,t,d,e}$ | Migration paths, deliverable paths, arriving batches, and arrivals to a queue layer | — |
| $\mathcal T,\mathcal N,\mathcal G,\mathcal L,\mathcal A$ | Sets of periods, buses, generators, monitored lines, and regions | — |
| $\mathcal G_n,\mathcal U_n,\mathcal G_a,\mathcal N_a,\mathcal M_a$ | Generators and data centers at a bus, generators and buses in a region, and consortia serving a region | — |
| $\mathcal J_{\mathrm{sch}},\mathcal N_{\mathrm{RE}}$ | Sets of monitored tie lines and renewable-energy buses | — |
| $\mathcal W,\mathcal W_t$ | Renewable-error box sets for the full horizon and one period | — |
| $\mathcal C_{\mathrm{opt},e},\mathcal C_{\mathrm{fea},e}$ | Index sets of sample optimality and feasibility cuts | — |

## Data-center tasks and migration

| Symbol | Meaning | Unit |
| --- | --- | --- |
| $\Delta t,s$ | Scheduling-period duration; average data size per task | h; GB/task |
| $a_{u,t}(\xi),\widehat a_{u,t},\xi_{u,t},a_{u,t,e}$ | External task-arrival rate, forecast rate, forecast error, and sample arrival rate | tasks/h |
| $p_{u,t,e}^{(d)},q_{u,t,e}^{(d)},r_{u,t,e}^{(d)},y_{u\to v,t,e}^{(d)}$ | Processing, available queue, remaining queue, and outgoing migration rates by elapsed period | tasks/h |
| $p_{u,t,e},y_{u\to v,t,e},\overline p_{u,t}$ | Total processing and migration rates and deterministic processing limit | tasks/h |
| $B_{uv,t},\overline B_{uv},S_{uv,t,e}$ | Allocated bandwidth, physical bandwidth limit, and data migrated in a period | GB/h; GB/h; GB |
| $d_{uv},c_f$ | Route distance and effective propagation speed in fiber | km; km/s |
| $\tau_{\mathrm{tx},uv,t,e},\tau_{\mathrm{prop},uv}$ | Transmission time and propagation delay | h |
| $n_{\mathrm{tx},uv,t,e},n_{uv,t,e}$ | Transmission-period count and arrival-period offset including propagation | — |
| $T_{\mathrm{res},t},p_{\mathrm{base},u,t}$ | Reserve response window and no-migration baseline processing rate | h; tasks/h |
| $\alpha_{u,t},\beta_{i,t}$ | Facility-power coefficient per unit processing rate and fixed power | MWh/task; MW |
| $E_{\mathrm{send},uv,t},E_{\mathrm{recv},uv,t},P_{\mathrm{mig},u,t}$ | Additional sending and receiving energy and associated facility power | kWh; kWh; MW |
| $P_{\mathrm{IDC},i,t},P_{\mathrm{DC},u,t,e}(x^s)$ | Aggregate regional data-center power and a center’s sample-state power | MW |
| $M_{u\to v}^{i\to j}(t),M_{\mathrm{total}}^{i\to j}(t)$ | Transferable load capacity of a path and between regions | MW |
| $R_{\mathrm{release}}^{i,u}(t),R_{\mathrm{release}}^i(t)$ | Net released power of a center and source region | MW |
| $R_{\mathrm{consume}}^{j,v}(t),R_{\mathrm{consume},e}^{j}(t)$ | Additional destination-center power and sample-specific complementary generation-reserve requirement | MW |
| $\Delta D_{j,t,e}^{\mathrm{dest}},\Delta I_{\mathrm{DC},n,t,e}$ | Destination-region load increase and change in data-center bus injection | MW |

## Power system and reserves

| Symbol | Meaning | Unit |
| --- | --- | --- |
| $D_{n,t}(x),D_{\mathrm{other},n,t},\beta_{n,t}$ | Total bus demand, other demand, and fixed data-center power | MW |
| $P_{g,t},P_g^{\min},P_g^{\max},v_{g,t}$ | Base generator output, output limits, and commitment state | MW; MW; MW; — |
| $r_{g,t}^{+},r_{g,t}^{-},R_{\mathrm{gen},g,t}$ | Directly sold positive and negative reserves and consortium-purchased destination complementary upward reserve | MW |
| $\overline R_{g,t}^{+},\overline R_{g,t}^{-},RU_g,RD_g$ | Positive/negative reserve offer limits and upward/downward ramp rates | MW; MW; MW/h; MW/h |
| $s_{g,t}^{\mathrm{on}},s_{g,t}^{\mathrm{off}},T_g^{\mathrm{on}},T_g^{\mathrm{off}}$ | Start-up and shut-down indicators and minimum on/off period counts | — |
| $L_g^{\mathrm{init}},d_g^{\mathrm{init}},\tau_{\mathrm{resp}}$ | Elapsed and remaining initial-state periods and reserve response time | —; —; h |
| $\widehat W_{n,t},\omega_{n,t},\Omega_{a,t}$ | Forecast renewable output, bus forecast error, and regional aggregate error | MW |
| $\mu_{g,t},\delta_{g,t,e}^{s,\xi},P_{g,t,e}^{s}(\omega)$ | Generator affine participation factor, task-sample adjustment, and actual output | —; MW; MW |
| $I_{n,t}^{0},\Delta P_{g,t,e}^{c}$ | Base bus net injection and generator output change due to migration activation | MW |
| $G_{l,n},G_{\mathrm{tie},j,n}$ | Bus-to-line and bus-to-tie-line power-transfer distribution factors | — |
| $F_{l,t,e}^{s}(\omega),F_{\mathrm{tie},j,t,e}^{s}(\omega)$ | Actual line and tie-line flows under a sample and operating state | MW |
| $F_{\mathrm{sch},j,t},\underline F_l,\overline F_l,\underline F_{\mathrm{tie},j},\overline F_{\mathrm{tie},j}$ | Scheduled base tie-line flow and line/tie-line flow limits | MW |
| $A_{l,n,t},A_{\mathrm{tie},j,n,t}$ | Net line and tie-line flow sensitivities to renewable error at a bus | — |
| $D_{a,t}^{+},D_{a,t}^{-}$ | Regional positive and negative load-following reserve requirements | MW |

## Market transactions and costs

| Symbol | Meaning | Unit |
| --- | --- | --- |
| $R_{\mathrm{virtual}}^{i\leftarrow j}(t),R_{\mathrm{bid}}^{i\leftarrow j}(t)$ | Available interregional virtual reserve and consortium offer capacity | MW |
| $\mathcal P_m,G_j(m),\mathcal N_g$ | Feasible migration paths, destination generators, and existing generator offer blocks | — |
| $\overline d_{m,p,t},d_{m,p,t},r_{m,t}$ | DCO path offer limit, accepted source net reserve, and consortium award | MW |
| $\overline z_{g,n,t},z_{m,g,n,t}$ | GO generator-block complementary upward-reserve offer limit and capacity accepted for a consortium | MW |
| $\lambda_{\mathrm{DCO},m,p,t},\lambda_{\mathrm{GO},g,n,t},\lambda_{\mathrm{profit},m,t}$ | DCO and GO unit offers and margin per unit of source reserve | CNY/MWh |
| $\lambda_{g,t}^{+},\lambda_{g,t}^{-}$ | Direct generator positive and negative reserve offers | CNY/MWh |
| $C_{m,t}^{\mathrm{bid}}$ | Consortium activation cost including both participants' offers and margin | CNY |
| $p_{\mathrm{base},u,t},P^{\mathrm{base}}_{m,t},R^{\mathrm{meas}}_{m,t}$ | Baseline processing rate, consortium source baseline power, and metered delivery | tasks/h; MW; MW |
| $P^{\mathrm{meas}}_{m,t}$ | Consortium source-side metered power after activation | MW |
| $\delta_{m,t},\epsilon_{\mathrm{market}},\phi^{\mathrm{perf}}_{m,t},r^{\mathrm{settle}}_{m,t}$ | Delivery deviation, market tolerance, settlement factor, and settled capacity | —; —; —; MW |
| $\lambda_{\mathrm{clear}}(t),R_{\mathrm{revenue},m,t},C^{\mathrm{pen}}_{m,t}$ | Marginal clearing price, consortium settlement receipt, and delivery deduction | CNY/MWh; CNY; CNY |
| $C_{\mathrm{DCO},m,t},C_{\mathrm{GO},m,t},\phi_{\mathrm{DCO},m,t},\phi_{\mathrm{GO},m,t}$ | Accepted offer-cost contributions and revenue allocation shares | CNY; CNY; —; — |
| $R_{\mathrm{revenue,DCO}}^{m}(t),R_{\mathrm{revenue,GO}-j}^{m}(t)$ | Settlement income received by the DCO and GO | CNY |
| $C_{\mathrm{market}},F_g(P_{g,t}),SU_{g,t},c_g^{\mathrm{on}}$ | Market procurement cost, generator energy cost, start-up cost, and cost per start | CNY |
| $\bar y_{u\to v},C_{\mathrm{mig}}^{u,v},C_{\mathrm{opp}}^{u,v},C_{\mathrm{risk},legacy}^{u,v}$ | Case-study path migration-rate limit and per-task migration, opportunity, and empirical risk costs used in the baseline case | tasks/h; CNY/task; CNY/task; CNY/task |

## Uncertainty and solution method

| Symbol | Meaning | Unit |
| --- | --- | --- |
| $\xi_e,e,L$ | Task-arrival error sample, sample index, and risk-sample count | tasks/h; —; — |
| $\underline\omega_{n,t},\overline\omega_{n,t},\underline\Omega_{a,t},\overline\Omega_{a,t}$ | Box bounds on bus and regional renewable errors | MW |
| $H_e(x),\eta,z_e,\psi,\theta$ | Sample deadline loss, VaR quantile threshold, tail excess, CVaR limit, and confidence level | tasks; tasks; tasks; tasks; — |
| $x^0,x^c,X,h_t(e),\bar p_{u,t,h}^{s}$ | No-migration and migration plans, master decisions, observed arrival history, and history-indexed processing rate | —; —; —; —; tasks/h |
| $Y_e,Q_e(X),q_e$ | Continuous sample-subproblem variables, minimum deadline loss, and master-problem lower bound | component-specific; tasks; tasks |
| $W_e,T_e,b_e,c_e$ | Subproblem constraint matrices, right-hand-side vector, and objective coefficients | implied by the corresponding constraints |
| $\pi_{e,j},\rho_{e,j}$ | Dual solution for a sample optimality cut and extreme ray for a feasibility cut | implied by the corresponding constraints |

## Abbreviations

| Symbol | Meaning | Unit |
| --- | --- | --- |
| $CRVRC$ | Cross-Regional Virtual Reserve Consortium | — |
| $CVaR,VaR$ | Conditional Value-at-Risk; Value-at-Risk | — |
| $DCO,GO,IDC$ | Data Center Operator; Generation Operator; Internet Data Center | — |
| $MP,SP,PTDF$ | Master Problem; Subproblem; Power Transfer Distribution Factor | — |

# References

- Zhang, Qiaoyu, Lan Zhang, Yunpeng Xiao, Xiaojuan Dai, and Xiaowen Lai. 2020. “Design of the Southern (Starting with Guangdong) Power Reserve Market.” *Electric Power* 53 (9): 27–36.
- Independent Electricity System Operator (IESO). 2024. “Operating Reserve Markets.” https://www.ieso.ca/en/sector-participants/market-operations/markets-and-related-programs/operating-reserve-markets.
- PJM Interconnection. 2024. *Manual 12: Balancing Operations*, Revision 52, Section 4. https://www.pjm.com/-/media/DotCom/committees-groups/task-forces/rcstf/2024/20240717/20240717-item-02---rcstf-manual-12-revisions---clean.pdf.
- Lawrence Berkeley National Laboratory. 2010. *Demand Response and Open Automated Demand Response Opportunities for Data Centers*, LBNL-3047E. https://eta-publications.lbl.gov/sites/default/files/demand_response_and_open_automated_demand_response_opportunities_for_data_centers_lbnl-3047e.pdf.
- National Development and Reform Commission and National Energy Administration. 2025. *Basic Rules for the Electricity Ancillary Services Market*. https://www.nea.gov.cn/20250429/df8e465e859245039b24fbbe21f04c5f/1590532f26ed4320ab7f6c86757f5c42.pdf.
- East China Regional Office of the National Energy Administration. 2023. *Operating Rules for the East China Grid Reserve Ancillary Services Market (Trial)*. https://hdj.nea.gov.cn/CMSSITES/hddjwucm/news/newsFile/2023/12/1.0/QAJF0MFRKNZOU4P508XGV96IBNG4JTMZ.pdf.
- Cai, Zhi, Sai Dai, Hui Cui, et al. 2023. "Provincial Reserve Capacity Retention Scheme for Regional Power Grid (I): Mechanism Design." *Proceedings of the CSEE* 43 (1): 61--69.
  <a id="ref-cai2023"></a>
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

<a id="ref-laporte1993"></a>

- Laporte, Gilbert, and François V. Louveaux. 1993. “The Integer L-Shaped Method for Stochastic Integer Programs with Complete Recourse.” *Operations Research Letters* 13(3): 133–142. [DOI: 10.1016/0167-6377(93)90002-X](https://doi.org/10.1016/0167-6377(93)90002-X).

<a id="ref-noyan2012"></a>

- Noyan, Nilay. 2012. “Risk-Averse Two-Stage Stochastic Programming with an Application to Disaster Management.” *Computers & Operations Research* 39(3): 541–559. [DOI: 10.1016/j.cor.2011.03.017](https://doi.org/10.1016/j.cor.2011.03.017).

- Brenner, Aron, Line Roald, and Saurabh Amin. 2025. “Strategic Data Center Load Shifting: Implications for Market Efficiency and Transmission Value.” arXiv:2510.20805, revised 2026. https://doi.org/10.48550/arXiv.2510.20805.
