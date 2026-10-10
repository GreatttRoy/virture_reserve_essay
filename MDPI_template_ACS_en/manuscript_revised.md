# Design of Virtual Reserve Services Based on Spatially Transferable Loads in Data Centers

**Authors:** Jing Zuo, Jiaming Lu, Haoyang Feng, Qingling Wang, Yibo Wang, Wenjiao Du, Zhenyang Zeng, and Ping Yang

**Affiliations:** (1) Management Science Research Institute of Guangdong Power Grid Co., Ltd., Guangzhou 510220, China; (2) South China University of Technology, Guangzhou 510641, China.

**Correspondence:** Jiaming Lu (202511083602@mail.scut.edu.cn); Ping Yang (eppyang@scut.edu.cn).

**Abstract:** This paper investigates virtual load-following reserve provision through the spatial migration of interruptible AI computing tasks. The model uses task data size to establish consistent units for task rates, bandwidth, and scheduling-period duration, and incorporates task queues, propagation delay, transmission duration, migration completion time, and a common deadline. A sample-based conditional value-at-risk (CVaR) model is then formulated using the number of unfinished tasks at the deadline as the loss, which is mapped to an explicit monetary risk cost. A cross-regional virtual reserve consortium (CRVRC) has data center and generation operators submit separate quantity--price offers; the market jointly selects migration and complementary upward destination-generation reserve, settles at the marginal clearing price, and allocates income by accepted cost contributions. The three retained case studies are baseline results of the original deterministic bidding algorithm and do not yet validate the revised admission, clearing, or settlement mechanisms or the additional delay and risk models.

**Keywords:** virtual reserve service; AI computing center; spatial task migration; deadline; bandwidth; conditional value-at-risk; joint pricing

**Chinese Library Classification:** TM73; F123.9. **Document Code:** A

# 1. Introduction

## 1.1. Background and Motivation

The global transition toward low-carbon energy and the development of new power systems have brought large amounts of wind and solar generation online. The resulting variability and uncertainty in net load increase the need for operating reserves and regulation across multiple time scales (Holttinen et al., 2012; Lechl et al., 2023). As ancillary-service markets open to distributed resources, demand-side flexibility offers another source of reserve capacity (Gulotta et al., 2023).

Data centers consume substantial electricity and can schedule their computing tasks. They can participate in power-system regulation by deferring tasks or migrating them between facilities. In particular, cross-regional migration can reduce computing load in the source region and support reserve coordination across regions. Migratable workload alone, however, does not establish deliverable reserve capacity. Actual activation must also satisfy transmission time, task deadlines, destination processing capacity, and reserve response requirements, while accounting for the additional load and generation support at the destination. These conditions motivate a virtual-reserve mechanism jointly provided by data centers and generation resources.

## 1.2. Literature Review

### 1.2.1. Data Center Flexibility and Task Migration

Data-center participation in power-system regulation has received considerable attention. Aikema et al. (2013) examine the feasibility of ancillary-service provision by data centers. Wang et al. (2019) and Fu et al. (2020) further study computational-load flexibility and coordinated equipment control for frequency regulation. Coskun et al. (2024) discuss practical deployment conditions for data-center demand response, while Senga et al. (2026) analyze its effects on system operating costs and carbon emissions.

Spatiotemporal task scheduling is an important means of adjusting data-center load. Yang et al. (2023), Lindberg et al. (2022), and Zhu et al. (2023) investigate carbon management, geographic load shifting, and migration potential, respectively. Wan et al. (2023) incorporate spatiotemporal data-center demand response into power-network transformation and transmission-expansion planning, thereby assessing its long-term planning value.

Regarding the conditions for task migration, Hogade et al. (2022) study workload management under energy and network constraints. Wang et al. (2023) and Ruiz Duarte and Fan (2023) examine integrated energy scheduling and data-center operation under computing-load shifting, respectively. Li et al. (2023) incorporate flexible task scheduling into intraday optimal power flow. Han et al. (2026) further evaluate the dispatchable capacity of cross-regional data-center clusters under data-transfer constraints, workload uncertainty, and spatiotemporal flexibility.

### 1.2.2. Virtual Reserve Capacity and Resource Coordination

Research on data-center flexibility has expanded to coordinated operation among multiple participants. Dvorkin (2025) proposes a coordination method for data-center flexibility, and Tsiligkaridis et al. (2025) study distributed economic dispatch incorporating that flexibility. Zeng et al. (2024) and Ruan et al. (2024) address data-center demand response from the perspectives of coordinated electricity–carbon-market planning and privacy protection, respectively. Zhang et al. (2024) propose coordination between data centers and load aggregators.

For coordination among different resources, Acun et al. (2024) develop a multi-data-center demand-response framework, and Liu et al. (2023) apply data-center and grid coordination to critical-load restoration. Wu et al. (2023) consider both the spatiotemporal and integrated-energy flexibility of data centers in an electricity–heat coordination and bilevel interaction model, using incentives and profit sharing to support system regulation.

In cross-regional virtual-reserve service, migration releases computing load in the source region but increases demand in the destination region. Deliverable capacity therefore depends on source-side load reduction, destination processing capacity, and local generation reserve together.

### 1.2.3. Market Participation and Bidding Strategies

Wang et al. (2024) study load uncertainty and risk aversion in data-center demand response. Wu et al. (2026) use a game model to analyze strategic interactions between geographically distributed data centers and power-system participants. Sun et al. (2020) treat a cloud-service provider as a price maker and examine the effects of task migration on locational marginal prices and market clearing.

Brenner et al. (2025) show in a two-region energy-market model that strategic load migration by a large data-center operator can change the marginal generator and nodal prices, reducing the operator's electricity bill while increasing system generation cost. Under their specific assumptions, the operator's response may also offset the marginal value of transmission expansion. This result indicates a possible market-power channel for spatially flexible loads; it does not establish price manipulation in the virtual-reserve market studied here. We therefore discuss the relevance and limits of that channel for virtual-reserve offers, clearing, and consortium revenue allocation.

For joint participation by heterogeneous resources, Yang et al. (2023) study day-ahead bidding by renewable virtual power plants. Mei et al. (2023) develop joint energy and ancillary-service bidding with dynamic demand-response prices and user satisfaction. Wang et al. (2023) examine coordinated energy–reserve self-scheduling for a multi-energy virtual power plant, and Li et al. (2023) propose a robust bidding strategy under uncertainty. These studies provide methods for joint bidding, risk management, and market participation by flexible resources.

## 1.3. Research Gap and Contributions

Prior studies examine data-center flexibility through spatiotemporal migration, coordinated power-system operation, and market participation. Three issues remain for cross-regional virtual-reserve services.

First, the connection between migratable workload and deliverable reserve capacity requires a more complete treatment. Wan et al. (2023) focus on the long-term planning value of spatiotemporal demand response, while Han et al. (2026) evaluate cluster dispatchability under transfer constraints and uncertainty. Reserve activation additionally requires a consistent representation of task data size, bandwidth, transmission and propagation times, queues, and deadlines, together with conditions for delivery within the response window.

Second, capacity coupling between cross-regional migration and generation reserve needs to be specified. Wu et al. (2023) focus on incentives for data-center flexibility in coordinated electricity–heat operation. Cross-regional virtual reserve additionally depends on source load reduction, destination load increase, and supporting generation; its offerable capacity cannot be inferred solely from the source reduction.

Third, market-participation methods must represent the joint service provided by a data-center operator and destination-region reserve generators. Consortium offers must reflect migration, opportunity, deadline-risk, and generation-reserve costs, while coordinating capacity blocks, marginal prices, and revenue allocation. Large operators may also affect clearing through their prices or offered capacity, so the scope of the price-taker assumption must be stated.

This paper makes four contributions:

1. It develops a migration model with consistent units for task data size, processing capacity, bandwidth, transmission and propagation times, queues, migration completion, and a common deadline.
2. It designs a thermal-generation–data-center virtual-reserve service with separate quantity–price offers and joint clearing that account for migration, opportunity, and risk costs, and discusses market-power risk from strategic offers by large data centers.
3. It formulates a robust joint energy and reserve optimization model for load-following reserve adjustment under renewable fluctuations and transmission congestion.
4. It presents baseline results of the original deterministic algorithm in a multi-region case derived from the modified IEEE 14-bus system. Numerical validation of the revised mechanism and strategic behavior requires a new computation.

# 2 Data Center Load Modeling for Virtual Reserve Services

## 2.1 Migration Capability and Constraint Modeling

We consider interruptible, spatially migratable, compute-intensive offline tasks. The scheduling interval matches energy trading, with $\Delta t=0.25$ h. Let $U$ be the set of participating data centers; $U_i$ and $V_j$ are the center sets in source region $i$ and destination region $j$, respectively; and $IDC$ is the set of buses containing data centers. The coefficient $\alpha_{u,t}$ maps the actual task-processing rate to computing power according to the energy characteristics of center $u$. The parameter $\beta_{i,t}$ is the sum of fixed operating power of the centers in region $i$. Both include the relevant facility auxiliary electricity use. Aggregate regional data-center power comprises task-processing power, additional migration power, and fixed power:

$$
P_{\mathrm{IDC},i,t}=\sum_{u\in U_i}\left(\alpha_{u,t}p_{u,t}+P_{\mathrm{mig},u,t}\right)+\beta_{i,t}.\tag{1}
$$

Additional migration energy covers only cross-center checkpoint saving, packaging, sending, receiving, and restoration. Normal task processing and routine communication are not counted again.

$$
E_{\mathrm{mig},u,t}=\sum_{v:(u,v)\in\mathcal E}E_{\mathrm{send},uv,t}+\sum_{v:(v,u)\in\mathcal E}E_{\mathrm{recv},vu,t}.\tag{2}
$$

$$
P_{\mathrm{proc},u,t}=\alpha_{u,t}p_{u,t}.\tag{3}
$$

$$
P_{\mathrm{mig},u,t}=\frac{E_{\mathrm{mig},u,t}}{1000\Delta t}.\tag{4}
$$

Here, $p_{u,t}$ is the actual processing rate, while $E_{\mathrm{send}}$ and $E_{\mathrm{recv}}$ are the additional sender- and receiver-side energy consumed in each period. Migration quantities below form a common plan across task-arrival-error samples; processing and power without a sample index refer to the nominal state.

$$
sy_{u\to v,t}\le\overline B_{uv},\quad (u,v)\in\mathcal E.\tag{5}
$$

The set $\mathcal E$ contains feasible migration links, $s$ is the mean data size of one task, $y_{u\to v,t}$ is the migration rate, and $\overline B_{uv}$ is the bandwidth available for task migration. The volume of a migration batch, its transmission time, and propagation delay are

$$
S_{uv,t}=sy_{u\to v,t}\Delta t.\tag{6}
$$

$$
\tau_{\mathrm{tx},uv,t}=\frac{S_{uv,t}}{\overline B_{uv}}.\tag{7}
$$

$$
\tau_{\mathrm{prop},uv}=\frac{d_{uv}}{3600c_f}.\tag{8}
$$

where $d_{uv}$ is route distance and $c_f=2\times10^5$ km/s is the effective propagation speed in fiber. The factor 3600 converts propagation time from seconds to hours. The destination-arrival period offset is

$$
n_{uv,t}=\left\lceil\frac{\tau_{\mathrm{tx},uv,t}+\tau_{\mathrm{prop},uv}}{\Delta t}\right\rceil.\tag{9}
$$

The migrated tasks become available for processing at the destination at the start of period $t+n_{uv,t}$. Migration is permitted only on links with a positive bandwidth limit. When no migration occurs, transmission time and the arrival offset are set to zero; transmission time is not evaluated for a zero-bandwidth link.

Following the discrete queue structure of Zhang (2021), we model a task batch released in period $t_0$ and sharing deadline period $t_D$; the deadline is the end of $t_D$. A queue layer records the number of periods elapsed since release, including time spent in migration. Migration does not reset the deadline:

$$
d=t-t_0.\tag{10}
$$

$$
D=t_D-t_0.\tag{11}
$$

This batch is released only in $t_0$; its external arrival rate in other periods is zero. External arrivals consist of the forecast rate and its forecast error:

$$
a_{u,t}(\xi)=\widehat a_{u,t}+\xi_{u,t}\ge0.\tag{12}
$$

$$
a_{u,t,e}=a_{u,t}(\xi_e),\quad e=0,\ldots,L.\tag{13}
$$

The vector $\xi_e=(\xi_{u,t,e})_{u,t}$ is one joint realization of task-arrival forecast errors. Samples $e=1,\ldots,L$ are used for risk assessment, while $e=0$ is the nominal sample with $\xi_0=0$. External arrivals count only tasks submitted by users; inter-center transfers do not create new external arrivals.

$$
\mathcal M_{u,t,d}=\{(v,h,k):(v,u)\in\mathcal E,\ t_0\le h<t,\ k=h-t_0,\ h+n_{vu,h}=t,\ k+n_{vu,h}=d\}.\tag{14}
$$

The set $\mathcal M_{u,t,d}$ selects migration records that arrive at center $u$ in period $t$ and enter layer $d$. Here $h$ and $k$ denote departure period and departure layer. To ensure that each task is migrated at most once, labels $N$ and $M$ distinguish tasks that have not yet been migrated from those already migrated. For $z\in\{q,p,r\}$, the total satisfies $z_{u,t,e}^{(d)}=z_{u,t,e}^{N,(d)}+z_{u,t,e}^{M,(d)}$; quantities outside the current queue layer are zero.

$$
q_{u,t,e}^{N,(d)}=\begin{cases}a_{u,t_0,e},&t=t_0,\\ r_{u,t-1,e}^{N,(d-1)},&t_0<t\le t_D.\end{cases}\tag{15}
$$

$$
q_{u,t,e}^{M,(d)}=\begin{cases}0,&t=t_0,\\ r_{u,t-1,e}^{M,(d-1)}+\displaystyle\sum_{(v,h,k)\in\mathcal M_{u,t,d}}y_{v\to u,h,e}^{(k)},&t_0<t\le t_D.\end{cases}\tag{16}
$$

The available tasks comprise newly released tasks, the preceding period's remainder, and migrated tasks arriving in the current period. After processing and departures, the two remainders are

$$
r_{u,t,e}^{N,(d)}=q_{u,t,e}^{N,(d)}-p_{u,t,e}^{N,(d)}-\sum_{v:(u,v)\in\mathcal E}y_{u\to v,t,e}^{(d)}\ge0.\tag{17}
$$

$$
r_{u,t,e}^{M,(d)}=q_{u,t,e}^{M,(d)}-p_{u,t,e}^{M,(d)}\ge0.\tag{18}
$$

Processing and migration quantities are nonnegative; departures are deducted only from the $N$ class. The total processing rate is $p_{u,t,e}=\sum_{d=0}^{D}p_{u,t,e}^{(d)}$, and the sum of layer-specific departures equals the common migration plan $y_{u\to v,t}$ in every sample. Processing uses only observed arrival information, and the migration plan must satisfy task availability in every sample.

After departure, a task cannot enter the destination queue until its transmission and propagation times have elapsed. Task conservation therefore includes tasks in transit:

$$
I_{u,t,e}=\Delta t\sum_{v:(u,v)\in\mathcal E}\ \sum_{\substack{t_0\le h\le t\\ h+n_{uv,h}>t}}\ \sum_{k=0}^{D}y_{u\to v,h,e}^{(k)}.\tag{19}
$$

The quantity $I_{u,t,e}$ counts tasks that have departed center $u$ but have not reached a destination by the end of period $t$. Once they arrive, they appear only in the destination queue. Conservation across all centers for the batch is

$$
\Delta t\sum_{u\in U}a_{u,t_0,e}=\Delta t\sum_{u\in U}\sum_{h=t_0}^{t}\sum_{d=0}^{D}\left(p_{u,h,e}^{N,(d)}+p_{u,h,e}^{M,(d)}\right)+\Delta t\sum_{u\in U}\sum_{d=0}^{D}\left(r_{u,t,e}^{N,(d)}+r_{u,t,e}^{M,(d)}\right)+\sum_{u\in U}I_{u,t,e}.\tag{20}
$$

$$
H_{u,t_D,e}=\Delta t\sum_{d=0}^{D}\left(r_{u,t_D,e}^{N,(d)}+r_{u,t_D,e}^{M,(d)}\right)+I_{u,t_D,e}.\tag{21}
$$

Equation (21) defines the tasks assigned to center $u$ that remain unfinished at the common deadline. The QoS requirement is completion by that deadline. Loss includes both queue classes and tasks still in transit from the center, and is recorded once at the deadline. Original and incoming tasks at a destination share its processing capacity; unfinished tasks of both types enter that center's loss. The nominal plan must satisfy

$$
H_{u,t_D,0}=0,\quad u\in U.\tag{22}
$$

Unfinished tasks in nonnominal error samples contribute to the subsequent risk cost and are not forced to zero. Total processing across both classes is bounded by the deterministic center capacity:

$$
0\le\sum_{d=0}^{D}\left(p_{u,t,e}^{N,(d)}+p_{u,t,e}^{M,(d)}\right)\le\overline p_{u,t},\quad u\in U,\ e=0,\ldots,L.\tag{23}
$$

The upper bound on processing power follows from the processing-rate limit and energy coefficient. The equivalent computing load associated with migrated tasks and its regional aggregate are

$$
M_{u\to v}^{i\to j}(t)=\alpha_{u,t}y_{u\to v,t},\quad u\in U_i,\ v\in V_j.\tag{24}
$$

$$
M_{\mathrm{total}}^{i\to j}(t)=\sum_{(u,v)\in B_{\mathrm{IDC}}^{ij}}\alpha_{u,t}y_{u\to v,t}.\tag{25}
$$

Here $B_{\mathrm{IDC}}^{ij}$ is the set of feasible center pairs between regions. These relations map transferred tasks to equivalent source-side computing load. Migration changes actual processing rates and therefore power at both ends. Centers may have different mapping coefficients, so equal changes in processing rate need not yield equal changes in computing power. After migration is completed, the source must maintain a processing-power reduction relative to the no-migration baseline throughout the committed service periods; additional migration power is deducted before reserve is delivered. Destination tasks may queue before the deadline. Their additional power is evaluated in the periods when they are actually processed, using the destination center's own coefficient, and need not coincide with or equal the source reduction.

## 2.2 Cross-Regional Generator–Data Center Joint Reserve Capacity Modeling

Migrating interruptible AI computing tasks from region $i$ to region $j$ reduces source-side load. Destination generators provide complementary upward reserve for the additional demand. Let $T_{\mathrm{res},t}$ denote the response window. A path may contribute reserve only if both the response and common-deadline conditions hold:

$$
\mathcal E_{\mathrm{res},t}=\{(u,v)\in\mathcal E:\tau_{\mathrm{tx},uv,t}+\tau_{\mathrm{prop},uv}\le T_{\mathrm{res},t},\ t+n_{uv,t}\le t_D\}.\tag{26}
$$

To group migrated tasks by actual destination arrival period, define $\mathcal A_{v,t'}=\{(u,t):(u,v)\in\mathcal E_{\mathrm{res},t},\ t+n_{uv,t}=t'\}$.

Reserve capacity is measured as the net power change against the no-migration baseline. The source computing-power reduction is reduced by its own migration power; the destination computing-power increment includes its migration power.

$$
R_{\mathrm{release}}^{i,u}(t)=\alpha_{u,t}\left(p_{\mathrm{base},u,t}-p_{u,t}^{c}\right)-P_{\mathrm{mig},u,t}\ge0\tag{27}
$$

$$
R_{\mathrm{release}}^i(t)=\sum_{u\in U_i}R_{\mathrm{release}}^{i,u}(t)\tag{28}
$$

$$
R_{\mathrm{consume}}^{j,v}(t\prime)=\alpha_{v,t\prime}\left(p_{v,t\prime}^{c}-p_{\mathrm{base},v,t\prime}\right)+P_{\mathrm{mig},v,t\prime}\tag{29}
$$

$$
R_{\mathrm{consume}}^j(t\prime)=\sum_{v\in V_j}R_{\mathrm{consume}}^{j,v}(t\prime)\tag{30}
$$

Here $p^c$ is the actual processing rate under migration activation, and $p_{\mathrm{base}}$ is the prescribed no-migration processing rate under the same arrivals. The powers $P_{\mathrm{mig},u,t}$ and $P_{\mathrm{mig},v,t'}$ are allocated to the two centers according to (2) and (4). Checkpoint saving, packaging, and sending are allocated to the source; receiving and restoration to the destination, each in the period when the energy is consumed. Their powers need not be equal. Destination migration power is included even when receipt or restoration does not coincide with task processing.

Equation (27) applies in every committed service period after migration completion. The source must maintain the net-load reduction so that replacement tasks in the queue do not erase delivery. If its processing-rate reduction equals the migration rate, the computing-power reduction equals the equivalent migrated load in (24). The destination may defer processing until before the deadline, and its complementary reserve is assigned to the periods of actual net-load increase. Different processing arrangements and energy coefficients at the two ends mean that released and additional power need not be simultaneous or equal.

$$
R_{\mathrm{consume}}^j(t\prime)\le\sum_{g\in G_j}R_{\mathrm{gen},g,t\prime}\tag{31}
$$

Here $R_{\mathrm{gen},g,t'}$ is the complementary upward reserve provided by generator $g$ in the destination region in period $t'$. The capacity is nonnegative; (31) ensures that it covers the positive part of the region's net-load increase.

The maximum cross-regional virtual-reserve capacity is obtained from

$$
\max_x R_{\mathrm{virtual}}^{i\leftarrow j}(t)=R_{\mathrm{release}}^i(t)\tag{32}
$$

subject to

$$
0\le p_{v,t\prime}^{c}\le\overline p_{v,t\prime},\quad v\in V_j,\ \forall t\prime
\tag{33}
$$

$$
\sum_{v\in V_j}\left[\alpha_{v,t\prime}(p_{v,t\prime}^{c}-p_{\mathrm{base},v,t\prime})+P_{\mathrm{mig},v,t\prime}\right]\le\sum_{g\in G_j}R_{\mathrm{gen},g,t\prime},\quad\forall t\prime\tag{34}
$$

$$
\sum_{v:(u,v)\in\mathcal E_{\mathrm{res},t}}y_{u\to v,t}
\le\sum_{d=0}^{D}q_{u,t}^{N,(d)},\quad \forall u\in U_i
\tag{35}
$$

$$
y_{u\to v,t}\ge0,\quad (u,v)\in\mathcal E_{\mathrm{res},t},\qquad
y_{u\to v,t}=0,\quad (u,v)\notin\mathcal E_{\mathrm{res},t}\tag{36}
$$

where $R_{\mathrm{virtual}}^{i\leftarrow j}(t)$ is the virtual-reserve capacity provided to region $i$ through the resources in region $j$. The optimization also satisfies the communication, queue, conservation, and deadline constraints (5)–(23). Virtual reserve is measured by the source's net-load reduction during committed service periods after migration completion.


# 3 Virtual Reserve Service Design Based on Spatially Transferable Data-Center Loads

Building on the migration and deliverable-capacity models in Section 2, this section defines the upward virtual load-following reserve product and its admission conditions, offers, settlement, and revenue allocation. It also examines the incentive for strategic offers. The product concerns ordinary load-following reserve rather than contingency reserve.

## 3.1 Virtual Load-Following Reserve Product and Market Admission

For upward virtual load-following reserve, the data center operator (DCO) pauses and migrates interruptible computing tasks after receiving a dispatch instruction. The source side (the exporting side, region $i$) must produce a verifiable net-load reduction within the required time. Thermal generators at the destination side (the importing side, region $j$) reserve complementary upward capacity for the additional load. Offerable capacity follows the net-load reduction and feasible migration set derived in Section 2. Trading uses the same 15-minute granularity as energy trading, so $\Delta t=0.25$ h. Together with conventional upward reserve, the product meets load-following requirements caused by load fluctuations and renewable-output deviations and supports reserve adjustment under transmission congestion. Section 4 formulates joint clearing and activation.

The DCO must be able to checkpoint interruptible tasks, load them at another site, and resume processing. It must register available bandwidth, task data size, processing capacity, and deadlines. The generation operator (GO) must register unit output limits and tested upward and downward ramp rates. The following table expresses these requirements as verifiable technical conditions. Offered capacity denotes the capacity committed in the current offer. The time, rate, and metering thresholds are study settings; capacity must pass a joint performance test before it is offered.

**Table: Admission and delivery conditions for the proposed virtual load-following reserve product (study design).**

| Criterion | Technical condition for the DCO source and destination centers and migration path | Technical condition for the destination GO unit | Study threshold and verification basis |
| --- | --- | --- | --- |
| Activation time | Measured time from the instruction to the offered net source reduction is at most 30 min; each batch satisfies $S_{uv,t}/\overline B_{uv}+\tau_{\mathrm{prop},uv}+\tau_{\mathrm{aux},uv,t}\le0.5$ h, and the destination has the computing, memory, and storage resources for loading. The term $\tau_{\mathrm{aux}}$ covers measured instruction handling, checkpointing, and loading time beyond transfer. | The unit is synchronized to the grid; instruction delay plus measured time to reach the offered complementary capacity is at most 30 min, and its increase in output occurs no later than the corresponding increase in imported load. | $\tau_{\mathrm{resp}}=0.5$ h; response class informed by IESO, and checkpoint and remote-restoration capability by NVIDIA technical documentation [34,47]. |
| Response rate | Average net-reduction rate from instruction to full delivery is at least 0.50 MW/min; offered capacity is no greater than that measured rate multiplied by 30 min. Verify from metered net power rather than GPU utilization. | Verify $r_{g,t}^{+}+R_{\mathrm{gen},g,t}\le\min\{RU_g\tau_{\mathrm{resp}},P_g^{\max}-P_{g,t}\}$ using the tested ramp rate and headroom. Aggregate complementary capacity allocated to different consortia on the same unit. | DCO rate of 0.50 MW/min is a study screening value; verify GO capacity against offered quantity, tested ramp rate, and remaining headroom [48]. |
| Sustained delivery | Maintain the committed net source reduction for four consecutive trading periods. Destination processing stays below $\overline p_{v,t}$, and task stock, arrival times, and common deadlines support the plan; the nominal sample satisfies $H_{u,t_D,0}=0$. | Output headroom satisfies $P_{g,t}+r_{g,t}^{+}+R_{\mathrm{gen},g,t}\le P_g^{\max}$ in all four periods, with adequate fuel, heating, and environmental operating capability. | Continuous delivery for at least 1 h, informed by IESO; check power in each period rather than cumulative energy alone [48]. |
| Recovery | Migrated tasks finish at the destination; the source restores load using actual subsequent tasks, with the peak below registered supply capacity and the rebound rate below a verified limit. Available net-reduction capacity after recovery supports the next offer. | Return output to the dispatch basepoint at a downward rate no greater than $RD_g$, remain above $P_g^{\min}$, and verify upward headroom and ramping again before a new offer. | Tentatively no more than 90 min from release to renewed eligibility, subject to operational tests; restoration and rebound considerations draw on PJM and LBNL [37,38]. |
| Baseline verification | Meter gateway power and separate IT and auxiliary loads at both centers; retain synchronized instructions, power, and task logs, with calibrated meters. Verify delivered capacity from the registered source baseline and measured power. | Record the dispatch basepoint, measured active output, and instruction time; verify complementary capacity from output increments and distinguish direct reserve from consortium capacity. | Proposed recording interval at most 1 min, aggregated to 15-minute settlement periods. A 10% source delivery deviation is used only for ex post assessment, not as a meter-accuracy requirement [35,50,51]. |

Activation time runs from the instruction until the committed capacity is deliverable. Virtual reserve also requires checking the timing of remote task restoration and generator output increases. The table conservatively adds the sequential migration steps, using the GB/h bandwidth convention in Section 2. NVIDIA checkpoint documentation supports saving and restoring training states but gives no universal completion time. This study therefore adopts a 30-minute window informed by IESO and requires tests using the actual task configuration [34,47].

Response rate measures net regulation power formed per unit time. The source net-reduction rate and destination generator ramp rate are both checked. The DCO threshold of 0.50 MW/min is a study screening value, not a general data-center standard. Larger offered blocks still have to pass the complete activation-window test [48].

Sustained delivery begins when the committed capacity is reached. Source load reduction must persist while destination computing resources and generators absorb the migrated work. This study uses 1 h informed by IESO. The 2023 Shanxi trial rules instead specify a 15-minute response and at least 2 h of delivery, so the present study settings do not themselves establish eligibility in that market [48,49].

Recovery time runs from release of activation to renewed eligibility to offer. The source resumes load using actual tasks, the destination completes the imported tasks, and generators return to their dispatch basepoints. The table limits rebound peaks, restoration rates, and renewed capability. The 90-minute value is a research threshold requiring testing [37,38].

Baseline verification records task, power, and operating-state data before and during service. Delivery is based on metered net source reduction, with destination generation output checked separately. Source delivery deviation of 10% is a proposed ex post settlement tolerance and does not alter physical feasibility or meter-accuracy requirements [35,50,51].

## 3.2 Consortium Organization and Market Offers

The cross-regional virtual reserve consortium (CRVRC) combines a DCO with GO--$j$, the generation operator in destination region $j$, and offers into the load-following reserve market of source region $i$ as one entity. The DCO owns centers at both ends, provides transferable task rate $\sum_{u\in U_i}\sum_{v\in V_j}y_{u\to v,t}$ and bandwidth $\overline B_{uv}$, implements migration, maintains service quality, and bears migration and operating costs. GO--$j$ reserves complementary upward capacity $\sum_{g\in G_j}R_{\mathrm{gen},g,t}$ for the destination load. Their contract assigns responsibilities and distributes reserve-service receipts.

Each physical data center and reserve generator belongs to at most one consortium over the scheduling horizon, with membership fixed before offers are submitted; the rule applies to both source and destination centers. Consortium $m$ has source centers $\mathcal U_m^{\mathrm{src}}\subseteq U_{i(m)}$ and destination centers $\mathcal U_m^{\mathrm{dest}}\subseteq V_{j(m)}$, with $\mathcal U_m=\mathcal U_m^{\mathrm{src}}\cup\mathcal U_m^{\mathrm{dest}}$. The mappings $i(m)$ and $j(m)$ identify its regions, and $G_j(m)\subseteq G_{j(m)}$ is its set of destination-member generators. One consortium may contain multiple centers and generators, but its migration links connect only its registered members. Consortia do not share centers or generators. A generator may still sell conventional reserve from capacity not committed to complementary support.

An award cannot exceed deliverable net source load reduction, and purchased complementary upward reserve must cover the destination load increase. Original and imported tasks share the destination's physical processing limit; bandwidth, generator output, and ramping are also jointly constrained in Section 4.

The DCO and GO submit their own quantity–price offers. Market clearing jointly selects migration routes and complementary generation reserve. Consortium offered capacity cannot exceed the deliverable capacity from Section 2:

$$
R_{{\mathrm{bid}}}^{i \leftarrow j}\left( t \right) \le R_{{\mathrm{virtual}}}^{i \leftarrow j{\mathrm{*}}}\left( t \right)\tag{37}
$$

The optimal value $R_{\mathrm{virtual}}^{i\leftarrow j*}(t)$ in (37) is obtained from (32) under constraints (5)–(23), (26)–(31), and (33)–(36).

The offer price reflects the additional resource costs of service, mapped into capacity blocks using a nondecreasing offer rule. Let $\mathcal T=\{t_0,\ldots,t_D\}$ be the task horizon and $x^0$ and $x^c$ the no-migration baseline and virtual-reserve activation plans. The consortium cost benchmark is

$$
C_{\mathrm{total},m}(x^c;x^0)=\sum_{\tau\in\mathcal T}\left[C_{\mathrm{mig},m,\tau}(x^c)+C_{\mathrm{gen},m,\tau}(x^c)\right]+C_{\mathrm{opp},m}^{\mathcal T}+C_{\mathrm{risk},m}^{\mathrm{inc}}(x^c;x^0).\tag{38}
$$

The terms $C_{\mathrm{mig},m,\tau}$, $C_{\mathrm{gen},m,\tau}$, $C_{\mathrm{opp},m}^{\mathcal T}$, and $C_{\mathrm{risk},m}^{\mathrm{inc}}$ are migration cost, destination complementary upward generation-reserve procurement cost, opportunity cost, and incremental deadline-risk cost, all in CNY. Migration cost covers extra facility electricity for checkpointing, packaging, sending, receiving, and restoration, valued at the prices in the periods of consumption. Complementary generation procurement and conventional reserve sold directly by a generator are accounted for separately. Opportunity cost is the forgone conventional demand-response revenue of the same center resource pool. It and incremental deadline-risk cost are each counted once over the entire task horizon. Negative incremental risk cost represents a reduction in deadline risk due to migration.

Migration cost is calculated from additional electricity consumption at the two data centers:

$$
C_{\mathrm{mig},m,\tau}(x)
=\sum_{(u,v)\in\mathcal E_m}\left[
\pi_{u,\tau}E_{\mathrm{send},uv,\tau}(x)
+\pi_{v,\tau}E_{\mathrm{recv},uv,\tau}(x)\right].\tag{39}
$$

The set $\mathcal E_m\subseteq\mathcal E$ contains the migration links used by consortium $m$, and $\pi_{u,\tau}$ is center $u$'s electricity price in CNY/kWh. Each link belongs to one consortium, and its extra energy is measured on the physical link. Normal processing and routine communications are not charged again. Intermediate-network charges are assumed to be included in the fixed communications contract, with no additional charge for migration; no intermediate-network energy fee or separate migration-action fee is added.

Following the modeling approach of De Maio et al. for network-transfer and virtual-machine-migration energy [52], the study uses a simplified proportional relation between migrated data volume and the additional energy at each endpoint:

$$
\begin{aligned}
\sum_{\tau\in\mathcal T}E_{\mathrm{send},uv,\tau}(x)
&=\varepsilon_{\mathrm{send},uv}\sum_{t\in\mathcal T}S_{uv,t}(x),\\
\sum_{\tau\in\mathcal T}E_{\mathrm{recv},uv,\tau}(x)
&=\varepsilon_{\mathrm{recv},uv}\sum_{t\in\mathcal T}S_{uv,t}(x).
\end{aligned}\tag{40}
$$

For $(u,v)\in\mathcal E_m$, $S_{uv,t}$ is the physically transmitted data volume defined in Section 2. The facility-side coefficients $\varepsilon_{\mathrm{send},uv}$ and $\varepsilon_{\mathrm{recv},uv}$ (kWh/GB) cover checkpoint saving, packaging, and sending at the source and receiving and restoration at the destination. They include related auxiliary consumption and require calibration to specific equipment and migration procedures. The proportionality is a modeling simplification and excludes normal task-processing energy. Extra energy is nonnegative and allocated to the periods in which migration occurs; it cannot be freely shifted to cheap-electricity periods. With no migration it is zero, and each migration is counted once. Equation (39) multiplies energy by electricity price without another facility-efficiency factor or $\Delta t$; (4) converts the energy to migration power.

Opportunity cost is based on the best conventional demand-response revenue achievable by the same member centers. Let $\boldsymbol\gamma$ denote their demand-response schedule without interregional migration. Its revenue and mutually exclusive regulation directions satisfy

$$
\Pi_{\mathrm{DR},m}(\boldsymbol\gamma)=\sum_{\tau\in\mathcal T}\sum_{u\in\mathcal U_m}\left[\lambda_{\mathrm{DR},u,\tau}^{\downarrow}R_{\mathrm{DR},u,\tau}^{\downarrow}(\boldsymbol\gamma)+\lambda_{\mathrm{DR},u,\tau}^{\uparrow}R_{\mathrm{DR},u,\tau}^{\uparrow}(\boldsymbol\gamma)\right]\Delta t.\tag{41}
$$

$$
\sum_{u\in\mathcal U_m}R_{\mathrm{DR},u,\tau}^{\downarrow}\le\overline R_{\mathrm{DR},m,\tau}^{\downarrow}b_{m,\tau},\qquad
\sum_{u\in\mathcal U_m}R_{\mathrm{DR},u,\tau}^{\uparrow}\le\overline R_{\mathrm{DR},m,\tau}^{\uparrow}(1-b_{m,\tau}),\qquad b_{m,\tau}\in\{0,1\}.\tag{42}
$$

Upward and downward regulation here refer to data-center electricity consumption. Demand-response quantities and limits are in MW and compensation prices in CNY/MWh. Setting $b_{m,\tau}=1$ selects load reduction; $b_{m,\tau}=0$ selects load increase. The single resource pool chooses only one direction in a period. Both directions are considered solely to value the forgone demand-response option; the virtual-reserve product provides upward load-following reserve.

$$
C_{\mathrm{opp},m}^{\mathcal T}=V_{\mathrm{DR},m}^{0}=\max_{\boldsymbol\gamma\in\mathcal Z_{0,m}}\Pi_{\mathrm{DR},m}(\boldsymbol\gamma).\tag{43}
$$

The feasible set $\mathcal Z_{0,m}$ retains arrivals, queues, processing limits, and deadlines for the same tasks and resource pool, disallows cross-regional migration, and permits no demand-response participation. This baseline is optimized separately. Its optimal demand-response revenue, forgone when the resource pool chooses virtual reserve, is counted once as the horizon opportunity cost; the baseline response and its revenue are not executed simultaneously.

Deadline risk aggregates the single-center loss from (21) across both sides under the same task sample. The state index $\sigma\in\{0,c\}$ distinguishes the no-migration baseline and reserve activation, represented by plans $x^0$ and $x^c$:

$$
H_{m,e}^{\sigma}=\sum_{u\in\mathcal U_m}H_{u,t_D,e}(x^\sigma),\qquad \sigma\in\{0,c\},\quad e=1,\ldots,L.\tag{44}
$$

Original and imported tasks at all member centers enter deadline-loss accounting, with each center counted once. Tasks in transit remain assigned to the source until arrival, then enter the destination count. Both plans use the same task sample, deadline, resource conditions, and available information; the baseline follows its prescribed processing rule. For either plan $x$, define $\mathcal R_m(x)$ as the sample CVaR of deadline loss on both sides:

$$
\mathcal R_m(x)=\min_{\eta_m,\boldsymbol\zeta_m}\left\{\eta_m+\frac{1}{(1-\theta)L}\sum_{e=1}^{L}\zeta_{m,e}\ \middle|\ \zeta_{m,e}\ge H_{m,e}(x)-\eta_m,\ \zeta_{m,e}\ge0\right\}.\tag{45}
$$

The confidence level is $\theta\in(0,1)$; $\eta_m$ is the loss quantile threshold and $\zeta_{m,e}$ is the sample excess, both in tasks. The nominal sample $e=0$ is excluded from the risk-sample mean. The incremental deadline-risk cost of virtual-reserve participation is

$$
C_{\mathrm{risk},m}^{\mathrm{inc}}(x^c;x^0)=\kappa_m\left[\mathcal R_m(x^c)-\mathcal R_m(x^0)\right],\qquad \kappa_m\ge0\quad(\mathrm{CNY/task}).\tag{46}
$$

Here $\kappa_m$ is the contractual compensation or business loss per overdue task. The two CVaRs are each minimized as in (45) before their difference is taken. Migration can reduce risk, yielding a negative incremental cost. The cost is in CNY. Section 5 separately constrains aggregate task risk for the activation plan across all modeled centers, in tasks.

The DCO evaluates offers through a sequence of feasible plans $x^{(0)},\ldots,x^{(K_m)}$ with increasing source capacity, where $x^{(0)}=x^0$. Each new block $k\in\mathcal K_m=\{1,\ldots,K_m\}$ registers a physical migration path $(u_{m,k},v_{m,k})$, service period $t_k$, and positive increment $\Delta d_{m,k}$ in source net reserve (MW). Other offers remain fixed, and each full-horizon plan satisfies the task and migration constraints. Incremental costs give raw unit costs, which are mapped to nondecreasing offer prices:

$$
\begin{aligned}
\Delta C_{\mathrm{mig},m,k}&=\sum_{\tau\in\mathcal T}\left[C_{\mathrm{mig},m,\tau}(x^{(k)})-C_{\mathrm{mig},m,\tau}(x^{(k-1)})\right],\\
\Delta C_{\mathrm{risk},m,k}&=\kappa_m\left[\mathcal R_m(x^{(k)})-\mathcal R_m(x^{(k-1)})\right],\\
\widetilde\lambda_{\mathrm{DCO},m,k}&=\frac{\Delta C_{\mathrm{mig},m,k}+w_{m,k}C_{\mathrm{opp},m}^{\mathcal T}+\Delta C_{\mathrm{risk},m,k}}{\Delta d_{m,k}\Delta t},\\
\lambda_{\mathrm{DCO},m,k}&=\max\{0,\widetilde\lambda_{\mathrm{DCO},m,1},\ldots,\widetilde\lambda_{\mathrm{DCO},m,k}\},\qquad w_{m,k}\ge0,\quad\sum_{k=1}^{K_m}w_{m,k}=1.
\end{aligned}\tag{47}
$$

Opportunity cost is distributed over offered reserve energy before bidding, with $w_{m,k}=\Delta d_{m,k}\Delta t/\sum_{\ell=1}^{K_m}\Delta d_{m,\ell}\Delta t$. This prevents a one-time cost from being assigned entirely to the first block. Over the full sequence, incremental risk costs telescope to (46), while the opportunity-cost allocations sum to (43); neither horizon cost is repeated across periods or paths. Block $k$ is offered as $\overline d_{m,k,t_k}=\Delta d_{m,k}$ at $\lambda_{\mathrm{DCO},m,k,t_k}=\lambda_{\mathrm{DCO},m,k}$. Plans and cost assessments are fixed before bidding rather than recalculated from the eventual award.

The cumulative-maximum rule produces the smallest nonnegative, nondecreasing sequence that covers the raw unit costs. Negative incremental risk cost first offsets the raw unit cost, then the rule determines the offer. Offer receipts and actual cost increments are accounted for separately. When only some blocks clear, only their allocated share of opportunity cost is recovered. Actual incremental deadline-risk cost for an awarded combination must be recalculated from its complete execution plan; increments used to construct the offer sequence need not be additive for an arbitrary combination. The sequence forms exogenous block offers, and joint clearing matches the DCO and GO blocks through capacity-coupling constraints. Block offers express supply willingness over finite capacity intervals; no claim is made that they are economically superior to a continuous offer curve.

For block $k\in\mathcal K_m$, the DCO submits source net-reserve limit $\overline d_{m,k,t}$ (MW) and unit price $\lambda_{\mathrm{DCO},m,k,t}$ (CNY/MWh), calculated using (47). Different blocks on the same physical route retain distinct $k$ values; each incremental capacity is offered only in its registered service period $t_k$ and has zero limit in other periods. GO--$j$ offers complementary upward capacity $\overline z_{g,\nu,t}$ (MW) and price $\lambda_{\mathrm{GO},g,\nu,t}$ for each existing generator block $\nu\in\mathcal N_g$. Each participant supplies only its own quantity and price:

$$
\begin{aligned}
\mathcal B_{\mathrm{DCO},m,t}&=\{(\overline d_{m,k,t},\lambda_{\mathrm{DCO},m,k,t}):k\in\mathcal K_m\},\\
\mathcal B_{\mathrm{GO},m,t}&=\{(\overline z_{g,\nu,t},\lambda_{\mathrm{GO},g,\nu,t}):g\in G_j(m),\ \nu\in\mathcal N_g\}.
\end{aligned}\tag{48}
$$

GO prices are nondecreasing across increasing blocks, $0\le\lambda_{\mathrm{GO},g,1,t}\le\cdots\le\lambda_{\mathrm{GO},g,N_g,t}$. If raw unit costs do not satisfy this rule, the cumulative-maximum mapping in (47) may be used. The consortium submits

$$
\mathcal B_{m,t}=\left(\mathcal B_{\mathrm{DCO},m,t},\mathcal B_{\mathrm{GO},m,t},\lambda_{\mathrm{profit},m,t}\right),\qquad \lambda_{\mathrm{profit},m,t}\ge0.\tag{49}
$$

All blocks are incremental. Their cumulative offered capacity cannot exceed their own available capability or the consortium bound in (37). The two parties define offers using their respective capacities, while the dispatcher determines paths and complementary generation in joint clearing. The margin $\lambda_{\mathrm{profit},m,t}$ is fixed before bidding and applied per unit of source reserve. Realized profit still depends on awards, settlement prices, and actual costs.

![Figure 1. Separate DCO and GO offers, joint clearing, and the formation of the consortium activation cost](Figures/revised/figure-1.png)

The dispatcher jointly selects DCO migration routes and complementary GO reserve subject to migration feasibility, source net-load reduction, and destination load-increase limits. Let $d_{m,k,t}$ and $z_{m,g,\nu,t}$ denote the accepted source net reserve and destination complementary generation reserve. Consortium source reserve is $r_{m,t}=\sum_{k\in\mathcal K_m}d_{m,k,t}$. Complementary destination capacity depends on actual load increase and generally differs from $r_{m,t}$. Procurement charges therefore use the parties' own accepted capacities, plus a margin applied to source reserve:

$$
\begin{aligned}
C_{m,t}^{\mathrm{bid}}
  &=\Delta t\left[\sum_{k\in\mathcal K_m}\lambda_{\mathrm{DCO},m,k,t}d_{m,k,t}
  +\sum_{g\in G_j(m)}\sum_{\nu\in\mathcal N_g}\lambda_{\mathrm{GO},g,\nu,t}z_{m,g,\nu,t}
  +\lambda_{\mathrm{profit},m,t}r_{m,t}\right].
\end{aligned}
\tag{50}
$$

Equation (50) accounts for each party's accepted capacity. Quantity–price relations arise jointly from the block offers and capacity-coupling constraints. Clearing selects a feasible source-delivery and destination-support combination and its corresponding offer cost. At fixed offers, the cost in (50) is linear in accepted block capacities; this linearity applies to the offer-cost component.

## 3.3 Marginal-Price Settlement and Consortium Revenue Allocation

Energy and reserve are cleared jointly. Once discrete unit-commitment decisions are fixed, the joint security-constrained economic dispatch (SCED) is resolved under the original renewable uncertainty set and security constraints. The shadow price on each regional reserve-demand constraint determines the reserve clearing price. A uniform price applies to a given reserve product in one region. It measures marginal procurement cost at fixed offers, commitment, and security constraints; its agreement with marginal resource cost depends on the offers and cost model. Section 4 defines price formation, and Section 5 the solution method.

The consortium's delivery is determined from registered member-center baselines and metered load. Let $\lambda_{\mathrm{clear},a}^{+}(t)$ (CNY/MWh) be the upward load-following reserve price in region $a$. Consortium $m\in\mathcal M_a$ is paid in the source region where it provides the service; destination GO receipts follow the internal sharing rule. The DCO registers $P^{\mathrm{base}}_{m,t}=\sum_{u\in\mathcal U_m^{\mathrm{src}}}P_{\mathrm{IDC},u,t,0}(x^0)$ before service. After activation, gateway power $P^{\mathrm{meas}}_{m,t}$ determines delivery. Deviation is evaluated only if $r_{m,t}>0$ and activation occurred:

$$
R^{\mathrm{meas}}_{m,t}=P^{\mathrm{base}}_{m,t}-P^{\mathrm{meas}}_{m,t},\qquad
\delta_{m,t}=\frac{|R^{\mathrm{meas}}_{m,t}-r_{m,t}|}{r_{m,t}}.\tag{51}
$$

For the proposed ex post assessment, the allowed deviation is tentatively $\epsilon_{\mathrm{market}}=0.10$. The performance factor, settled capacity, and reduction from full payment are

$$
\phi^{\mathrm{perf}}_{m,t}=\begin{cases}1,&\delta_{m,t}\le\epsilon_{\mathrm{market}},\\[2pt]
\epsilon_{\mathrm{market}}/\delta_{m,t},&\delta_{m,t}>\epsilon_{\mathrm{market}},\end{cases}\qquad
r^{\mathrm{settle}}_{m,t}=\phi^{\mathrm{perf}}_{m,t}r_{m,t},\qquad
C^{\mathrm{pen}}_{m,t}=\lambda_{\mathrm{clear},a}^{+}(t)(r_{m,t}-r^{\mathrm{settle}}_{m,t})\Delta t,\qquad m\in\mathcal M_a.\tag{52}
$$

Without activation or with deviation within tolerance, $r^{\mathrm{settle}}_{m,t}=r_{m,t}$. GO delivery is checked from measured output above the registered base output $P_{g,t}$; shared-center baselines and delivery belong to only one consortium. This assessment addresses out-of-sample task variation, equipment failures, or metering errors independently of ex ante capacity and robust-feasibility constraints, and does not enter their optimization. Consortium settlement receipts are

$$
R_{\mathrm{revenue},m,t}=\lambda_{\mathrm{clear},a}^{+}(t)r^{\mathrm{settle}}_{m,t}\Delta t,\qquad m\in\mathcal M_a.\tag{53}
$$

The deduction is already reflected in settled capacity, so $C^{\mathrm{pen}}_{m,t}$ is not subtracted again. Marginal-price settlement receipts and offered procurement costs are accounted for separately.

Joint resources from the DCO and GO produce these receipts, which must be allocated. The Aumann–Shapley (A–S) rule allocates a common cost by integrating marginal costs along a path where all resource quantities increase proportionally from zero to their final values. It applies to continuously differentiable nonlinear cost functions (Aumann and Shapley, 1974).

This study uses discrete route and generator-block offers. After the awarded combination and prices are fixed, a linearly separable extension of their costs over accepted capacities yields a simplified A–S case. Let $C_{\mathrm{DCO},m,t}$ and $C_{\mathrm{GO},m,t}$ be the accepted offer-cost contributions. The corresponding A–S cost allocations equal these contributions; their normalized DCO share satisfies

$$
C^{\mathrm{AS}}_{\mathrm{DCO},m,t}=C_{\mathrm{DCO},m,t},\qquad
C^{\mathrm{AS}}_{\mathrm{GO},m,t}=C_{\mathrm{GO},m,t},\qquad
\frac{C^{\mathrm{AS}}_{\mathrm{DCO},m,t}}{C^{\mathrm{AS}}_{\mathrm{DCO},m,t}+C^{\mathrm{AS}}_{\mathrm{GO},m,t}}=\phi_{\mathrm{DCO},m,t}.\tag{54}
$$

This relation assumes positive total cost and permits different source and destination reserve capacities. Applying these shares to all settlement receipts is the allocation rule chosen here. The revenue weights coincide with normalized A–S cost allocations under the stated cost model; the A–S theory does not uniquely determine how all revenue must be shared. Ju and Zhang (2006) apply A–S to joint energy and reserve cost and benefit attribution to form reserve prices. Their allocation concerns products, whereas this study allocates income between a DCO and GO.

Participant cost contributions are calculated before their shares and receipts:

$$
\begin{aligned}
C_{\mathrm{DCO},m,t}&=\Delta t\sum_{k\in\mathcal K_m}\lambda_{\mathrm{DCO},m,k,t}d_{m,k,t},\\
C_{\mathrm{GO},m,t}&=\Delta t\sum_{g\in G_j(m)}\sum_{\nu\in\mathcal N_g}\lambda_{\mathrm{GO},g,\nu,t}z_{m,g,\nu,t}.
\end{aligned}\tag{55}
$$

The allocation ratios are

$$
\phi_{\mathrm{DCO},m,t}=\frac{C_{\mathrm{DCO},m,t}}{C_{\mathrm{DCO},m,t}+C_{\mathrm{GO},m,t}},\qquad
\phi_{\mathrm{GO},m,t}=\frac{C_{\mathrm{GO},m,t}}{C_{\mathrm{DCO},m,t}+C_{\mathrm{GO},m,t}},\qquad
\phi_{\mathrm{DCO},m,t}+\phi_{\mathrm{GO},m,t}=1.\tag{56}
$$

If both costs are zero, each party receives one half. The consortium margin remains in its offer cost; the full settlement receipt is allocated by these ratios. Participant receipts are

$$
\begin{aligned}
R_{\mathrm{revenue,DCO}}^{m}(t)&=\phi_{\mathrm{DCO},m,t}R_{\mathrm{revenue},m,t},\\
R_{\mathrm{revenue,GO}-j}^{m}(t)&=\phi_{\mathrm{GO},m,t}R_{\mathrm{revenue},m,t},\\
R_{\mathrm{revenue,DCO}}^{m}(t)+R_{\mathrm{revenue,GO}-j}^{m}(t)&=R_{\mathrm{revenue},m,t}.
\end{aligned}\tag{57}
$$

The allocation is budget balanced. If offers represent actual costs and receipts cover the sum of the parties' costs, both parties meet individual rationality. Complementary GO capacity appears once in the parties' cost contributions. Conventional reserve sold directly by a generator is settled under its own award without reusing physical headroom or charges.

## 3.4 Strategic Offers and Market-Power Boundaries

Joint clearing treats quantity–price offers as exogenous inputs and settles at a uniform marginal price. The stated margin is a given offer parameter in the procurement objective. These assumptions do not require truthful cost offers or prove a perfectly competitive equilibrium or an optimal bidding strategy. If a large DCO controls substantial migratable workload or essential paths and the source region has few alternative reserve providers, its price or capacity offer may change both awards and the reserve clearing price. With a positive GO cost contribution and fixed awards and total consortium income, a higher accepted DCO price also raises the DCO's internal income share. Its actual net benefit depends on reclearing outcomes and real costs.

**Table: Channels for strategic DCO offers and proposed measures.**

| Offer behavior | Channel | Potential effect | Proposed measure |
| --- | --- | --- | --- |
| Increase route prices | Raises the offered route cost in joint clearing | Can change awards and marginal prices, or cause loss of an award | Audit verifiable costs for offers from participants with market power. |
| Withhold available capacity | Underreport verified feasible capability and reduce market supply | May raise prices when alternatives are scarce while reducing own awards | Register available tasks and capacity, disclose affiliates, and examine withheld capacity. |
| Selectively offer paths | Alter available migration combinations and destination support | May reduce alternatives and change generator choice and procurement cost | Disclose feasible routes and capacities and investigate operational reasons for omissions. |
| Raise reported cost share | Increase internal allocation weight through accepted DCO prices | Increase DCO income share at fixed awards and total income | Consider verified costs or agreed ex ante contract weights, and test incentives and revenue conservation separately. |

An independently verified baseline can restrict fictitious delivery, while joint clearing and capacity matching ensure physical feasibility under the model; neither guarantees truthful prices. Migration may also change energy prices through load changes at both ends. Electricity-bill effects depend on activation time, purchasing contracts, and energy-settlement rules and cannot be inferred directly from reserve receipts. The listed measures are implementation proposals requiring evaluation in the planned Section 6 case study.


# 4. Joint Energy and Reserve Optimization Model

Cross-regional task migration changes demand at both the sending and receiving buses, and thus changes line flows and reserve activation. Building on the data-center load model in Section 2 and the consortium bidding mechanism in Section 3, this section incorporates virtual reserve into network-constrained joint energy and reserve clearing, following Cai et al. (2023) [reference](#ref-cai2023).

## 4.1. Basic Joint Energy and Reserve Optimization Model

Let $\mathcal N$, $\mathcal G$, $\mathcal L$, and $\mathcal A$ denote the sets of buses, conventional generating units, monitored lines, and regions, respectively. The sets $\mathcal G_n$ and $\mathcal U_n$ contain the units and data centers connected to bus $n$. Total bus demand is

$$
D_{n,t}(x)=D_{\mathrm{other},n,t}
+\sum_{u\in\mathcal U_n}\left[\alpha_{u,t}p_{u,t}(x)+P_{\mathrm{mig},u,t}(x)\right]
+\beta_{n,t},\qquad n\in\mathcal N.\tag{58}
$$

The power $P_{\mathrm{IDC},u,t,e}(x^\sigma)$ of center $u$ is the sum of task-processing power, additional migration power, and its fixed power in (1), with processing rate $p_{u,t,e}^\sigma$ and migration plan $x^\sigma$. The fixed power of an individual center is $\beta_{\mathrm{IDC},u,t}$; its bus and regional aggregates are $\beta_{n,t}$ and $\beta_{i,t}$. Fixed power is identical in the two operating states and therefore cancels in their power difference. Sample-specific demand $D_{n,t,e}(x^\sigma)$ is calculated from the corresponding processing and migration powers. An omitted sample index denotes the nominal sample.

$\mathcal N_a$ is the set of buses in region $a$, and $\mathcal G_a=\bigcup_{n\in\mathcal N_a}\mathcal G_n$. The bus-based set $\mathcal U_n$ differs from the regional sets $U_i$ and $V_j$. A bus without a data center has zero fixed data-center power. The monitored set $\mathcal L$ includes both ordinary lines and tie-lines; both use index $l$, distribution factor $G_{l,n}$, and flow limits. For a monitored corridor comprising several tie-lines, the factors and limits refer to their directed aggregate flow.

Joint clearing retains the prescribed no-migration baseline and selects a migration activation plan. The unit output $P_{g,t}$ is scheduled against forecast renewable generation and nominal no-migration demand, and is common to both states. Base-state energy clearing uses $x^0$; virtual-reserve capacity follows from the power difference between $x^0$ and $x^c$. The objective includes generation energy and startup costs and the procurement costs of all reserve products:

$$
\min\ C_{\mathrm{market}}=\sum_{t\in\mathcal T}\left\{
\sum_{g\in\mathcal G}\left[F_g(P_{g,t})+SU_{g,t}
+\left(\lambda_{g,t}^{+}r_{g,t}^{+}+\lambda_{g,t}^{-}r_{g,t}^{-}\right)\Delta t\right]
+\sum_{m\in\mathcal M}C_{m,t}^{\mathrm{bid}}\right\}.\tag{59}
$$

Here, $F_g(P_{g,t})$ is period energy cost, represented by a convex quadratic or convex piecewise-linear function, and $SU_{g,t}$ is the startup cost. The terms $\lambda_{g,t}^{+}r_{g,t}^{+}\Delta t$ and $\lambda_{g,t}^{-}r_{g,t}^{-}\Delta t$ are conventional upward and downward reserve procurement costs. $C_{m,t}^{\mathrm{bid}}$ is the consortium bid cost and already contains its destination generation-support procurement cost; that support is not charged a second time as conventional reserve.

All objective terms are measured in CNY. A reserve bid price multiplied by capacity is further multiplied by $\Delta t$; if the generation cost function is quoted in CNY/h, it is first converted to period cost without multiplying the whole objective by $\Delta t$ again. Under forecast renewable output $\widehat W_{n,t}$, system power balance is

$$
\sum_{g\in\mathcal G}P_{g,t}+\sum_{n\in\mathcal N}\widehat W_{n,t}
=\sum_{n\in\mathcal N}D_{n,t}(x^0),\tag{60}
$$

Unit operation and base-state network constraints are

$$
v_{g,t}P_g^{\min}\le P_{g,t}\le v_{g,t}P_g^{\max}.\tag{61}
$$
$$
P_{g,t}+r_{g,t}^{+}+R_{\mathrm{gen},g,t}\le v_{g,t}P_g^{\max}.\tag{62}
$$
$$
P_{g,t}-r_{g,t}^{-}\ge v_{g,t}P_g^{\min}.\tag{63}
$$
$$
0\le r_{g,t}^{+}\le\overline R_{g,t}^{+}.\tag{64}
$$
$$
0\le r_{g,t}^{-}\le\overline R_{g,t}^{-}.\tag{65}
$$
$$
R_{\mathrm{gen},g,t}\ge0.\tag{66}
$$
$$
r_{g,t}^{+}+R_{\mathrm{gen},g,t}\le RU_g\tau_{\mathrm{resp}}.\tag{67}
$$
$$
r_{g,t}^{-}\le RD_g\tau_{\mathrm{resp}}.\tag{68}
$$
$$
v_{g,t}-v_{g,t-1}=s_{g,t}^{\mathrm{on}}-s_{g,t}^{\mathrm{off}}.\tag{69}
$$
$$
s_{g,t}^{\mathrm{on}}+s_{g,t}^{\mathrm{off}}\le1.\tag{70}
$$
$$
v_{g,t},\ s_{g,t}^{\mathrm{on}},\ s_{g,t}^{\mathrm{off}}\in\{0,1\}.\tag{71}
$$
$$
\begin{aligned}P_{g,t}-P_{g,t-1}\le{}&v_{g,t-1}RU_g\Delta t\\&+(v_{g,t}-v_{g,t-1})P_g^{\min}+(1-v_{g,t})P_g^{\max}.\end{aligned}\tag{72}
$$
$$
\begin{aligned}P_{g,t-1}-P_{g,t}\le{}&v_{g,t}RD_g\Delta t\\&-(v_{g,t}-v_{g,t-1})P_g^{\min}+(1-v_{g,t-1})P_g^{\max}.\end{aligned}\tag{73}
$$
$$
\sum_{\tau=\max\{t_0,t-T_g^{\mathrm{on}}+1\}}^{t}s_{g,\tau}^{\mathrm{on}}\le v_{g,t}.\tag{74}
$$
$$
\sum_{\tau=\max\{t_0,t-T_g^{\mathrm{off}}+1\}}^{t}s_{g,\tau}^{\mathrm{off}}\le1-v_{g,t}.\tag{75}
$$
$$
SU_{g,t}=c_g^{\mathrm{on}}s_{g,t}^{\mathrm{on}}.\tag{76}
$$
$$
d_g^{\mathrm{init}}=\max\!\left\{v_{g,t_0-1}T_g^{\mathrm{on}}+(1-v_{g,t_0-1})T_g^{\mathrm{off}}-L_g^{\mathrm{init}},\ 0\right\}.\tag{77}
$$
$$
v_{g,t}=v_{g,t_0-1},\qquad t\in\mathcal T,\quad t_0\le t<t_0+d_g^{\mathrm{init}}.\tag{78}
$$
$$
I_{n,t}^{0}=\sum_{g\in\mathcal G_n}P_{g,t}
+\widehat W_{n,t}-D_{n,t}(x^0).\tag{79}
$$
$$
\underline F_l\le\sum_{n\in\mathcal N}G_{l,n}I_{n,t}^{0}
\le\overline F_l,\qquad l\in\mathcal L.\tag{80}
$$

These constraints specify output and reserve headroom, response capability, startup and shutdown status, interperiod ramping, minimum up and down times, and base-state line-flow limits. Conventional upward reserve and destination support share the same upward headroom and ramping capability. Initial status $v_{g,t_0-1}$ and output $P_{g,t_0-1}$ are given; $L_g^{\mathrm{init}}$ is the number of periods already spent in the initial status, and $d_g^{\mathrm{init}}$ is the remaining required duration. Minimum up and down times are counted in periods; values specified in hours are divided by $\Delta t$ and rounded upward. $I_{n,t}^{0}$ is base-state bus net injection. Line flows and their limits are in MW.

## 4.2. Regional Load-Following Reserve Constraints

Let $D_{a,t}^{+}$ and $D_{a,t}^{-}$ denote the upward and downward load-following reserve requirements in region $a$. Data-center load reduction provides upward reserve; the one-way migration considered here provides no downward reserve. Regional requirements are

$$
\sum_{g\in\mathcal G_a}r_{g,t}^{+}
+\sum_{m\in\mathcal M_a}r_{m,t}
\ge D_{a,t}^{+},\qquad
\sum_{g\in\mathcal G_a}r_{g,t}^{-}\ge D_{a,t}^{-}.\tag{81}
$$

In the continuous pricing model with discrete decisions fixed, the two inequalities in (81) are expressed with their respective requirements minus procured capacity bounded above by zero. Their nonnegative Lagrange multipliers are $\rho_{a,t}^{+}$ and $\rho_{a,t}^{-}$. The regional clearing prices are

$$
\lambda_{\mathrm{clear},a}^{+}(t)=\frac{\rho_{a,t}^{+}}{\Delta t},\qquad
\lambda_{\mathrm{clear},a}^{-}(t)=\frac{\rho_{a,t}^{-}}{\Delta t},\qquad
\rho_{a,t}^{+},\rho_{a,t}^{-}\ge0.\tag{82}
$$

Because procurement cost is in CNY and reserve requirement is in MW, $\rho_{a,t}^{\pm}$ has units CNY/MW. Dividing by $\Delta t=0.25$ h gives CNY/MWh. The prices express the marginal procurement cost of increasing a regional requirement under the selected unit commitment, renewable uncertainty set, and security constraints. Downward prices settle only conventional downward reserve; virtual reserve participates only in upward load-following reserve. Prices may differ across regions because of resource availability and network constraints.

Let $\mathcal M_a$ be the consortia supplying virtual reserve to region $a$. The market accepts quantities from their individual offers subject to

$$
\left\{\begin{aligned}
r_{m,t}&=\sum_{k\in\mathcal K_m}d_{m,k,t},\qquad
0\le d_{m,k,t}\le\overline d_{m,k,t},\\
0&\le z_{m,g,\nu,t}\le\overline z_{g,\nu,t},\qquad g\in G_j(m),\\
R_{\mathrm{gen},g,t}&=\sum_{\nu\in\mathcal N_g}z_{m,g,\nu,t},\qquad g\in G_j(m),\\
r_{m,t}&\le R_{\mathrm{bid},m,t}^{i\leftarrow j}.
\end{aligned}\right.\tag{83}
$$

$R_{\mathrm{bid},m,t}^{i\leftarrow j}$ is the bid capacity of consortium $m$. A generator supplies support only to its assigned consortium; $R_{\mathrm{gen},g,t}=0$ for units outside a consortium. Awards are bounded by each offered block, while actual migration and processing are determined in joint optimization. For every task sample, source-side awards must be deliverable:

$$
r_{m,t}\le\sum_{u\in\mathcal U_m^{\mathrm{src}}}
\left[P_{\mathrm{IDC},u,t,e}(x^0)-P_{\mathrm{IDC},u,t,e}(x^c)\right],
\qquad m\in\mathcal M,\quad e=0,\ldots,L.\tag{84}
$$

This constraint tests net source load reduction against the prescribed baseline for the same sample. Member centers do not overlap; regional awards are the sum of consortium awards, so no additional allocation of shared center capacity is required.

Task processing and receiving/restoration at destination centers create additional load, covered by the upward generation support purchased by the same consortium:

$$
\begin{aligned}
\Delta D_{m,t,e}^{\mathrm{dest}}
&=\sum_{v\in\mathcal U_m^{\mathrm{dest}}}
\left[P_{\mathrm{IDC},v,t,e}(x^c)-P_{\mathrm{IDC},v,t,e}(x^0)\right],\\
R_{\mathrm{consume},m,t,e}&\ge0,\qquad
R_{\mathrm{consume},m,t,e}\ge\Delta D_{m,t,e}^{\mathrm{dest}},\\
R_{\mathrm{consume},m,t,e}
&\le\sum_{g\in G_j(m)}\sum_{\nu\in\mathcal N_g}z_{m,g,\nu,t},
\qquad m\in\mathcal M,\quad e=0,\ldots,L.
\end{aligned}\tag{85}
$$

$\Delta D_{m,t,e}^{\mathrm{dest}}$ is the net demand increase at destination member centers, and $R_{\mathrm{consume},m,t,e}$ is a nonnegative auxiliary quantity for the required support capacity. Because queued tasks may be processed after their arrival period, demand is checked against actual processing power in every period. At its minimum feasible value, the auxiliary quantity equals the positive part of the net load increment. Each consortium covers its own requirement without offsetting it against load reductions of another consortium. Migration completed after the response window does not count as immediate reserve.

## 4.3. Load-Following Reserve Adjustment under Renewable Fluctuations

Let $\omega_{n,t}$ be the renewable forecast error at bus $n$ and $\Omega_{a,t}$ the aggregate error in region $a$. Under the affine adjustment method of Cai et al. (2023), unit $g$ shares its regional deviation through participation coefficient $\mu_{g,t}$:

$$
\Omega_{a,t}=\sum_{n\in\mathcal N_a}\omega_{n,t},\qquad
\sum_{g\in\mathcal G_a}\mu_{g,t}=1,\qquad
0\le\mu_{g,t}\le v_{g,t}.\tag{86}
$$

The separable affine policy represents task-arrival deviations, migration activation, and renewable-output deviations concurrently. $\delta_{g,t,e}^{\sigma,\xi}$ is the signed adjustment from base output at zero renewable error for task sample $e$ and state $\sigma$; $-\mu_{g,t}\Omega_{a(g),t}$ is the affine response to renewable error. Their sum determines actual output even when both deviations occur together. The reference adjustment and participation factors jointly meet robust constraints during optimization; after selection, variations in renewable error act through the affine term.

Let $a(g)$ denote the region of unit $g$. Both counterfactual states use the same $P_{g,t}$, $\mu_{g,t}$, and $\omega$. The state index $\sigma$ distinguishes operating plans, not stages at which uncertainty becomes known. The no-migration state may activate only directly procured upward reserve; the migration state may additionally use the destination support procured by the consortium. Actual output, activation limits, and interperiod ramping satisfy

$$
\left\{\begin{aligned}
P_{g,t,e}^{\sigma}(\omega)
&=P_{g,t}+\delta_{g,t,e}^{\sigma,\xi}-\mu_{g,t}\Omega_{a(g),t},\\
-r_{g,t}^{-}&\le\delta_{g,t,e}^{\sigma,\xi}-\mu_{g,t}\Omega_{a(g),t}
\le r_{g,t}^{+}+\mathbf 1_{\{\sigma=c\}}R_{\mathrm{gen},g,t},\\
v_{g,t}P_g^{\min}&\le P_{g,t,e}^{\sigma}(\omega)\le v_{g,t}P_g^{\max},\\
P_{g,t,e}^{\sigma}(\omega)-P_{g,t-1,e}^{\sigma}(\omega)
&\le v_{g,t-1}RU_g\Delta t+(v_{g,t}-v_{g,t-1})P_g^{\min}
+(1-v_{g,t})P_g^{\max},\\
P_{g,t-1,e}^{\sigma}(\omega)-P_{g,t,e}^{\sigma}(\omega)
&\le v_{g,t}RD_g\Delta t-(v_{g,t}-v_{g,t-1})P_g^{\min}
+(1-v_{g,t-1})P_g^{\max}.
\end{aligned}\right.\quad \sigma\in\{0,c\},\quad\boldsymbol\omega\in\mathcal W.\tag{87}
$$

Startup and shutdown transitions use (69)–(71). The two states satisfy system power balance and line security:

$$
\sum_{g\in\mathcal G}P_{g,t,e}^{\sigma}(\omega)
+\sum_{n\in\mathcal N}(\widehat W_{n,t}+\omega_{n,t})
=\sum_{n\in\mathcal N}D_{n,t,e}(x^{\sigma}),\quad \sigma\in\{0,c\}.\tag{88}
$$
$$
\begin{aligned}
F_{l,t,e}^{\sigma}(\omega)
&=\sum_{n\in\mathcal N}G_{l,n}\left[
\sum_{g\in\mathcal G_n}P_{g,t,e}^{\sigma}(\omega)
+\widehat W_{n,t}+\omega_{n,t}-D_{n,t,e}(x^\sigma)\right],\\
\underline F_l&\le F_{l,t,e}^{\sigma}(\omega)\le\overline F_l,
\qquad l\in\mathcal L,\quad \sigma\in\{0,c\},\quad e=0,\ldots,L,\quad\boldsymbol\omega\in\mathcal W.
\end{aligned}\tag{89}
$$

Both ordinary and tie-line limits hold for each task sample and every admissible renewable error. Generation can respond to renewable deviations; cross-center migration must be completed in advance and is not treated as an instantaneous automatic generation-control resource.

## 4.4. Load-Following Reserve Adjustment under Transmission Congestion

Transmission congestion leaves network topology unchanged, so the base and activation states use the same power transfer distribution factors. For the same task sample and renewable error, the changes in bus injection and unit output between the prescribed no-migration baseline and migration activation are

$$
\left\{\begin{aligned}
\Delta I_{\mathrm{IDC},n,t,e}
&=-\sum_{u\in\mathcal U_n}\left[P_{\mathrm{IDC},u,t,e}(x^c)
-P_{\mathrm{IDC},u,t,e}(x^0)\right],\\
\Delta P_{g,t,e}^{c}
&=P_{g,t,e}^{c}(\omega)-P_{g,t,e}^{0}(\omega)
=\delta_{g,t,e}^{c,\xi}-\delta_{g,t,e}^{0,\xi}.
\end{aligned}\right.\tag{90}
$$

At a sending bus, the injection increment reflects reduced processing load and additional sending-device power. At a receiving bus, processing and receiving/restoration power also enter. The second equality holds because both states use the same $P_{g,t}$, $\mu_{g,t}$, and $\omega$. Unit adjustments in both states remain subject to task and grid operating constraints. With lossless DC power flow, incremental activation balance and line limits are

$$
\sum_{n\in\mathcal N}\left[
\Delta I_{\mathrm{IDC},n,t,e}
+\sum_{g\in\mathcal G_n}\Delta P_{g,t,e}^{c}
\right]=0.\tag{91}
$$
$$
\underline F_l\le F_{l,t,e}^{0}(\omega)
+\sum_{n\in\mathcal N}G_{l,n}\left[
\Delta I_{\mathrm{IDC},n,t,e}
+\sum_{g\in\mathcal G_n}\Delta P_{g,t,e}^{c}
\right]\le\overline F_l.\tag{92}
$$

$F_{l,t,e}^{0}(\omega)$ is the no-migration reference flow under the same task sample and renewable error. Equation (91) follows by subtracting the two instances of (88); it does not imply that migration and renewable fluctuations occur at different times. The no-migration reference must be feasible after preventive dispatch, while activation must also meet arrival-period and nominal deadline constraints. If losses are modeled, the right side of (91) becomes the difference in losses between the states, and the line model must be extended accordingly.

**Joint SCED pricing.** Once joint optimization determines unit commitment, the unit statuses, migration arrival periods, and other discrete decisions are fixed as vector $\boldsymbol b^{*}$. With remaining continuous decisions $\boldsymbol y$, pricing uses the original bid information, no-migration baseline, task samples, renewable uncertainty set, and safety requirements to reoptimize continuous dispatch:

$$
\begin{aligned}
(\mathrm{SCED})\quad V(\boldsymbol D;\boldsymbol b^{*})
=\min_{\boldsymbol y}\quad&C_{\mathrm{market}}(\boldsymbol y;\boldsymbol b^{*})\\
\mathrm{s.t.}\quad&(\boldsymbol y,\boldsymbol b^{*})\in\mathcal F_{\mathrm{joint}}(\boldsymbol D).
\end{aligned}\tag{93}
$$

$\boldsymbol D$ collects the regional upward and downward reserve requirements in all periods, and $V$ is optimal procurement cost (CNY) with discrete choices fixed. $\mathcal F_{\mathrm{joint}}$ is the complete feasible set of the joint model: unit capacity and interperiod limits, regional requirements, source net reduction, matching destination support, communication and migration energy, task queues, exclusive assignment of centers and units, nonanticipative processing and generation adjustments, activation-state CVaR, and renewable activation and network constraints. The task-risk and robust counterparts are developed in Section 5. The continuous vector $\boldsymbol y$ contains output, awarded reserve, migration, processing, participation factors, history-dependent generation adjustments, and auxiliary variables; continuous award quantities are reoptimized rather than fixed at their original values. Reoptimized migration quantities must still meet the transfer-time interval corresponding to each fixed arrival period.

Optimal multipliers on regional reserve requirements provide settlement prices. All discrete choices remain fixed while continuous output, reserve, migration, and processing are reoptimized under the original uncertainty set and safety requirements. This is a post-clearing pricing calculation, not real-time redispatch at newly measured renewable output. The resulting prices reflect marginal procurement cost for the selected unit commitment but need not recover all fixed costs.

# 5. Robust Reformulation and Solution Procedure

## 5.1. Renewable Uncertainty Set and Task Samples

Renewable generation forecast errors are represented by a box uncertainty set:

$$
W_{\mathrm{actual},n,t}=\widehat W_{n,t}+\omega_{n,t},\qquad
\boldsymbol\omega_t\in\mathcal W_t
=\prod_{n\in\mathcal N_{\mathrm{RE}}}
[\underline\omega_{n,t},\overline\omega_{n,t}],\qquad
\mathcal W=\prod_{t\in\mathcal T}\mathcal W_t.\tag{94}
$$

The deadline-loss CVaR follows Han et al. (2026), with loss specified in (21). $\mathcal N_{\mathrm{RE}}$ is the set of buses with renewable generation; renewable output, error, and error bounds are zero at other buses. Errors and bounds are measured in MW. Each task sample is a possible trajectory of arrival errors across centers and periods; its index does not describe the order of realization. Samples approximate the task-loss distribution, while only arrivals already observed can inform operating decisions. The aggregate unfinished quantity is $H_e=\sum_{u\in U}H_{u,t_D,e}(x^c)$, measured in tasks. It is evaluated in the deadline-loss CVaR; losses in activation and no-migration states are not added. For each task sample, grid constraints hold throughout the renewable-error box. No joint probability distribution for the two uncertainties is required.

## 5.2. Robust Counterparts of Reserve Activation and Network Constraints

Regional renewable-error bounds are

$$
\underline\Omega_{a,t}=\sum_{n\in\mathcal N_a\cap\mathcal N_{\mathrm{RE}}}\underline\omega_{n,t},\qquad
\overline\Omega_{a,t}=\sum_{n\in\mathcal N_a\cap\mathcal N_{\mathrm{RE}}}\overline\omega_{n,t}.\tag{95}
$$

Since $\mu_{g,t}\ge0$, the reserve activation and interperiod ramping limits in (87) hold for every error in the box (94) if and only if

$$
\left\{\begin{aligned}
\delta_{g,t,e}^{\sigma,\xi}-\mu_{g,t}\underline\Omega_{a(g),t}
&\le r_{g,t}^{+}+\mathbf 1_{\{\sigma=c\}}R_{\mathrm{gen},g,t},\\
\delta_{g,t,e}^{\sigma,\xi}-\mu_{g,t}\overline\Omega_{a(g),t}
&\ge-r_{g,t}^{-},\\
P_{g,t}-P_{g,t-1}+\delta_{g,t,e}^{\sigma,\xi}-\delta_{g,t-1,e}^{\sigma,\xi}
-\mu_{g,t}\underline\Omega_{a(g),t}
+\mu_{g,t-1}\overline\Omega_{a(g),t-1}
&\le v_{g,t-1}RU_g\Delta t+(v_{g,t}-v_{g,t-1})P_g^{\min}
+(1-v_{g,t})P_g^{\max},\\
P_{g,t-1}-P_{g,t}+\delta_{g,t-1,e}^{\sigma,\xi}-\delta_{g,t,e}^{\sigma,\xi}
-\mu_{g,t-1}\underline\Omega_{a(g),t-1}
+\mu_{g,t}\overline\Omega_{a(g),t}
&\le v_{g,t}RD_g\Delta t-(v_{g,t}-v_{g,t-1})P_g^{\min}
+(1-v_{g,t-1})P_g^{\max}.
\end{aligned}\right.\quad \sigma\in\{0,c\}.\tag{96}
$$

The first two rows test activation at regional error bounds; the final two rows test ramping at the worst adjacent-period combination. Output before the first period is known, and the corresponding $\delta$ and $\Omega$ are zero. Because regional participation factors sum to one in (86), renewable errors and affine generation adjustments cancel in power balance (88); its deterministic component need only be checked at zero error. Let $n(g)$ be the bus of unit $g$ and $a(n)$ the region of bus $n$. Line sensitivity, zero-error reference flow, and actual flow are

$$
\left\{\begin{aligned}
A_{l,n,t}
&=G_{l,n}-\sum_{g\in\mathcal G_{a(n)}}G_{l,n(g)}\mu_{g,t},
\qquad n\in\mathcal N_{\mathrm{RE}},\\
F_{l,t,e}^{\xi,\sigma}
&=\sum_{n\in\mathcal N}G_{l,n}\left[
\sum_{g\in\mathcal G_n}(P_{g,t}+\delta_{g,t,e}^{\sigma,\xi})
+\widehat W_{n,t}-D_{n,t,e}(x^\sigma)\right],\\
F_{l,t,e}^{\sigma}(\omega)
&=F_{l,t,e}^{\xi,\sigma}
+\sum_{n\in\mathcal N_{\mathrm{RE}}}A_{l,n,t}\omega_{n,t}.
\end{aligned}\right.\quad l\in\mathcal L,\ \sigma\in\{0,c\}.\tag{97}
$$

The first term of $A_{l,n,t}$ is the direct flow effect of an additional 1 MW renewable injection at bus $n$; the second is the offsetting effect of reduced generation within the same region. The upper and lower line-flow conditions ensuring (89) for every $\boldsymbol\omega_t\in\mathcal W_t$ are

$$
F_{l,t,e}^{\xi,\sigma}
+\sum_{n\in\mathcal N_{\mathrm{RE}}}\max\{A_{l,n,t}\underline\omega_{n,t},
A_{l,n,t}\overline\omega_{n,t}\}
\le\overline F_l,\quad \sigma\in\{0,c\},\tag{98}
$$
$$
F_{l,t,e}^{\xi,\sigma}
+\sum_{n\in\mathcal N_{\mathrm{RE}}}\min\{A_{l,n,t}\underline\omega_{n,t},
A_{l,n,t}\overline\omega_{n,t}\}
\ge\underline F_l,\quad \sigma\in\{0,c\}.\tag{99}
$$

Ordinary and tie-lines both use these robust counterparts. In implementation, auxiliary linear variables represent the maximum and minimum terms. If participation factors are decisions, $A_{l,n,t}$ remains affine in them. Incremental activation flow and the two-state network constraints use the same task sample, renewable error, and network parameters.

## 5.3. Joint Solution by Multi-Cut Benders Decomposition

Before bidding, the feasible plan sequence in Section 3 is evaluated to fix each block's price, capacity cap, path, and service period. Joint clearing then selects awarded blocks, migration quantities, and arrival periods. The actual migration plan is a first-stage decision shared by all task samples; processing and unit adjustments follow observed information. Let $h_t(e)$ denote the arrival history observed through period $t$ in sample $e$. Current arrivals are observed before processing starts, but future arrivals remain unknown. The common master decisions $X$ include unit commitment, base output, awarded reserve, participation factors, migration plans, and processing rates $\bar p_{u,t,h}^{c}$ and generation-reference adjustments $\bar\delta_{g,t,h}^{\sigma,\xi}$ indexed by history $h$. Samples with $h_t(e)=h_t(e')$ use the same processing rate. After their observed arrivals diverge, later processing rates may differ. The reference generation adjustments obey the same nonanticipativity condition:

$$
\delta_{g,t,e}^{\sigma,\xi}
=\bar\delta_{g,t,h_t(e)}^{\sigma,\xi},
\qquad
h_t(e)=h_t(e')
\ \Longrightarrow\
\delta_{g,t,e}^{\sigma,\xi}=\delta_{g,t,e'}^{\sigma,\xi}.
\tag{100}
$$

$\bar\delta$ may be negative; renewable errors are still handled by the affine term in (87). Migration quantities must not exceed tasks available at the time in any sample.

Let $q_e$ be a lower bound on sample deadline loss, $\eta$ the VaR quantile threshold, and $z_e$ nonnegative excess loss. Let $\mathcal C_{\mathrm{opt},e}$ and $\mathcal C_{\mathrm{fea},e}$ be the generated optimality and feasibility cut sets. The master problem is

$$
\begin{aligned}
(\mathrm{MP})\quad\min_{X,\eta,\boldsymbol z,\boldsymbol q}\quad
&C_{\mathrm{market}}(X)\quad\text{as in (59)}\\
\mathrm{s.t.}\quad
&X\text{ satisfies the common-decision constraints in (5), (9), (26), (37), (60)--(81), (83), (86), and (100)},\\
&z_e\ge q_e-\eta,\quad z_e\ge0,\quad q_e\ge0,\quad e=1,\ldots,L,\\
&\eta+\frac{1}{(1-\theta)L}\sum_{e=1}^{L}z_e\le\psi,\\
&q_e\ge\pi_{e,j_{\mathrm{cut}}}^{\mathsf T}(b_e-T_eX),\quad j_{\mathrm{cut}}\in\mathcal C_{\mathrm{opt},e},\\
&\rho_{e,j_{\mathrm{cut}}}^{\mathsf T}(b_e-T_eX)\le0,\quad j_{\mathrm{cut}}\in\mathcal C_{\mathrm{fea},e}.
\end{aligned}\tag{101}
$$

Sample-by-sample deliverability in (84) is verified by subproblems. The master fixes migration and chooses processing for every observed history, so a sample label alone does not change processing under identical histories. Iteratively generated cuts make $q_e$ a lower bound on $H_e$. After all necessary cuts, $q_e\ge Q_e(X)$; when the optimal subproblem loss is used as $H_e$, one may take $q_e=H_e$. $\psi$ is measured in tasks.

For given $X$, the subproblem for sample $e$ spans the full scheduling horizon and minimizes unfinished tasks at the deadline:

$$
\begin{aligned}
(\mathrm{SP}_e)\quad Q_e(X)=\min_{Y_e}\quad
&H_e=\sum_{u\in U}H_{u,t_D,e}(x^c)\\
\mathrm{s.t.}\quad
&\text{queue, task-balance, and processing limits in (12)--(23)},\\
&\text{power, migration, and energy relations in (1)--(4), (9), (26), (33)--(36), (40), and (58)},\\
&\text{two-state load and network constraints in (84), (85), and (87)--(92)},\\
&\text{renewable robust counterparts in (96) and (98)--(99)},\\
&p_{u,t,e}^{0}=\bar p_{u,t,h_t(e)}^{0},\qquad
p_{u,t,e}^{c}=\bar p_{u,t,h_t(e)}^{c},\\
&\delta_{g,t,e}^{\sigma,\xi}=\bar\delta_{g,t,h_t(e)}^{\sigma,\xi},\qquad\sigma\in\{0,c\},\\
&\text{check two-state queue and network feasibility for sample }e.
\end{aligned}\tag{102}
$$

$Y_e$ contains continuous copies of sample-specific processing, queue remainders, unit adjustments, and $H_e$. No-migration processing $\bar p_{u,t,h}^{0}$ follows a prescribed baseline based only on observed information, not a free choice for increasing reserve. Activation processing is selected by history in the master, and its subproblem copy equals $\bar p_{u,t,h}^{c}$. Unit-adjustment copies likewise equal the history-dependent references in the master. Migration is zero in the no-migration state and follows the master plan in activation. Each state maintains its own queue, in-transit tasks, and deadline loss, and satisfies task conservation (20). Overall risk uses only activation loss $H_e$. The nominal sample $e=0$ separately meets the deadline condition (22) in both states and is excluded from equally weighted CVaR samples $e=1,\ldots,L$. Risk loss and bus demand use the same sample-specific processing plan.

With $X$ fixed, the subproblem tests queue and network feasibility and computes activation deadline loss. It does not reselect the history-dependent processing or reference unit adjustments. To construct Benders cuts, a signed adjustment is written as the difference of two nonnegative variables:

$$
\delta_{g,t,e}^{\sigma,\xi}
=\delta_{g,t,e}^{\sigma,\xi,+}-\delta_{g,t,e}^{\sigma,\xi,-},
\qquad \delta_{g,t,e}^{\sigma,\xi,+},\delta_{g,t,e}^{\sigma,\xi,-}\ge0.
\tag{103}
$$

All physical relations and copy equalities use that difference, without mutual-exclusion or complementarity constraints. Other signed subproblem components are transformed similarly into a nonnegative vector $\widetilde Y_e$:

$$
\begin{aligned}
Q_e(X)=\min_{\widetilde Y_e}\quad &\widetilde c_e^{\mathsf T}\widetilde Y_e\\
\mathrm{s.t.}\quad &\widetilde W_e\widetilde Y_e\ge b_e-T_eX,\\
&\widetilde Y_e\ge0.
\end{aligned}\tag{104}
$$

$\widetilde W_e$ and $T_e$ are the coefficient matrices for the transformed continuous and common decisions; $b_e$ is the known right-hand side containing sample task arrivals. Equalities become opposing inequalities. A column $w_\delta$ and objective coefficient $c_\delta$ of an original free variable become columns $w_\delta,-w_\delta$ and coefficients $c_\delta,-c_\delta$, preserving the net adjustment and optimum. Unit adjustments have zero direct coefficient in the deadline-loss objective. The transformed dual feasible set is $\pi\ge0$, $\widetilde W_e^{\mathsf T}\pi\le\widetilde c_e$. The inequalities for the positive and negative columns combine into $w_\delta^{\mathsf T}\pi=c_\delta$, recovering the dual equality for the original free variable.

An optimal dual solution $\pi_{e,j_{\mathrm{cut}}}$ yields a loss lower-bound cut; if (104) is infeasible, a dual extreme ray $\rho_{e,j_{\mathrm{cut}}}$ yields a feasibility cut:

$$
q_e\ge\pi_{e,j_{\mathrm{cut}}}^{\mathsf T}(b_e-T_eX),\qquad
\rho_{e,j_{\mathrm{cut}}}^{\mathsf T}(b_e-T_eX)\le0.\tag{105}
$$

The master and sample subproblems are solved alternately until the gap between upper and lower procurement-cost bounds reaches the specified tolerance. The multi-cut Benders method follows [Laporte and Louveaux (1993)](#ref-laporte1993) and [Noyan (2012)](#ref-noyan2012), adjusted for interperiod queues and CVaR.

**SCED solution and price verification.** Unit-adjustment variables retain their signed domain in pricing. If the solver requires nonnegative standard form, (103) gives an equivalent representation without changing optimal cost or the set of valid reserve-requirement dual prices under the fixed feasible region. Once all discrete choices are fixed, queue and power relations are linear; box endpoints are parameters, max/min terms use linear auxiliaries, and CVaR has a linear representation. With convex generation costs and fixed bid blocks, (93) is a continuous convex pricing model. Startup costs are constant at this stage and do not affect marginal prices.

After solving (93), the optimal multiplier of each regional reserve requirement gives the settlement price through (82). Implementation may solve the full continuous model with all task samples and robust counterparts after fixing discrete choices. Duals of the mixed-integer master relaxation and the $\pi$ or $\rho$ used for task-loss cuts in (105) are not themselves reserve prices. If joint optimization is globally optimal, the pricing model should have the same optimal cost, although continuous allocations can differ under multiple optima. With a single region, divisible bid blocks, and no other coupling constraints, the price may equal the marginal awarded block's bid. When capacity, ramping, network, or interperiod constraints bind, the highest awarded bid alone does not determine price. A numerical implementation should perturb $D_{a,t}^{+}$ slightly while fixing other inputs and discrete decisions and compare the cost increment with $\rho_{a,t}^{+}\Delta D_{a,t}^{+}$ in locally smooth intervals. At block boundaries or degenerate points, multiple valid dual prices may exist and the selected value should be reported.


# 6 Simulation Analysis

## 6.1 Simulation Scenario Settings

The existing prices in this chapter were calculated using the original deterministic block-clearing rule and have not been recomputed with the joint SCED pricing model. Future case studies must fix the discrete choices from joint optimization and recompute regional reserve prices and settlement receipts while retaining renewable robust constraints.

The following scenarios, figures, tables, and numerical results remain baseline results of the original deterministic model and its original participant-sorting, breakpoint-merging bidding algorithm. They do not validate the product admission, separate-offer, joint-clearing, marginal-price settlement, and allocation mechanisms revised in Section 3, nor the newly introduced queue, migration completion time, deadline, or CVaR constraints. The original case-study costs and receipts retain their original calculation basis; specifying a 15-minute trading interval here does not justify simply multiplying those values by $\Delta t=0.25$ h or presenting them as new-mechanism settlement results. Equation (84) and Section 5 robust constraints establish feasibility only within modeled task samples and renewable-error bounds; these cases do not simulate out-of-sample delivery deviations, actual metering, load recovery, or the proposed ex post deduction in Section 3.3. The new constraints may reduce feasible reserve capacity and increase bid prices. Quantifying these effects requires recalculation with task data sizes, distances, bandwidth, deadlines, metering data, uncertainty samples, $\theta$, and $\kappa_t$.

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

Within each comparison, task demand, physical migration capability, GO and other supplier offers, and actual resource costs will be fixed. A designated large DCO may choose path-specific offer markups and the share of verified feasible capacity it offers. The planned comparison includes its baseline offer; the offer maximizing its own net income within a prespecified finite set of markups and capacity shares after anticipating market reclearing; and the best permitted offer and its recleared outcome when a verified-cost-based review is imposed on the same strategy set. The review constrains acceptable DCO offers and does not automatically change the reported-cost allocation weights in (56). Contract-based allocation weights would require a separate mechanism comparison. This is a restricted unilateral best-response design, not a claim of a multi-participant game equilibrium.

For each case, the planned metrics are the DCO's award, settlement receipt under (57), and net income after actual migration, opportunity, and risk costs; the GO's allocation share; the marginal reserve clearing price; actual market settlement payments; and system cost assessed at the same underlying resource costs. Offer-based procurement costs in (59), marginal-price settlement payments, and actual resource costs will be reported separately so that payment effects are not confused with efficiency effects. Quantifying an electricity-bill effect after activation would first require the DCO supply contract, activation timing, and energy settlement rule. Price-forecast errors in strategic behavior also remain for future study: the existing task samples, CVaR term, and renewable uncertainty set do not substitute for that behavioral sensitivity analysis.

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

Symbols are grouped as sets and indices, parameters, variables, and abbreviations. Parameters and variables are further grouped by model component. Variables include decisions, auxiliaries, and state or derived quantities. Units in combined entries follow symbol order; “—” means dimensionless or inapplicable.

## Sets and indices

| Symbol | Meaning | Unit |
| --- | --- | --- |
| $t,\tau,t_0,t_D$ | Scheduling period, summation period, and batch release and deadline periods | — |
| $u,v$ | Data-center indices | — |
| $i,j,a$ | Source-region, destination-region, and general-region indices | — |
| $n,g,m$ | Bus, generating-unit, and consortium indices | — |
| $k,\nu$ | DCO and GO offer-block indices | — |
| $j_{\mathrm{cut}}$ | Benders-cut index | — |
| $d,D,e,L,l$ | Elapsed-period index and limit, task-arrival sample index and count, and line index | — |
| $\sigma\in\{0,c\}$ | No-migration baseline and migration-activation states | — |
| $U,U_i,V_j,G_j$ | All data centers, source centers, destination centers, and destination complementary upward-reserve generators | — |
| $\mathcal E,\mathcal E_{\mathrm{res},t},\mathcal A_{v,t\prime},\mathcal M_{u,t,d}$ | Migratable paths, deliverable paths, incoming batches, and arrivals recorded in a queue layer | — |
| $\mathcal T,\mathcal N,\mathcal G,\mathcal L,\mathcal A$ | Sets of periods, buses, generators, monitored lines, and regions | — |
| $\mathcal G_n,\mathcal U_n,\mathcal G_a,\mathcal N_a,\mathcal M_a$ | Generators and data centers at a bus, generators and buses in a region, and consortia serving a region | — |
| $\mathcal N_{\mathrm{RE}}$ | Buses with renewable generation | — |
| $\mathcal W,\mathcal W_t$ | Renewable-error box sets for the full horizon and one period | — |
| $\mathcal C_{\mathrm{opt},e},\mathcal C_{\mathrm{fea},e}$ | Index sets of sample optimality and feasibility cuts | — |
| $IDC,B_{\mathrm{IDC}}^{ij}$ | Buses with data centers and feasible interregional center pairs | — |
| $\mathcal K_m,\mathcal N_g$ | DCO and GO offer-block sets | — |
| $G_j(m)$ | Destination generating units available to consortium $m$ | — |
| $N,M$ | Task-class labels: not yet migrated and already migrated | — |
| $u_{m,k},v_{m,k},t_k,K_m$ | Source center, destination center, service period, and number of DCO offer blocks for block $k$ | — |
| $h,h_t(e),h_t(e')$ | Departure-period or observed-history index, as defined by context; observed arrival histories of samples $e$ and $e'$ through period $t$ | — |
| $\mathcal E_m,\mathcal U_m,\mathcal U_m^{\mathrm{src}},\mathcal U_m^{\mathrm{dest}}$ | Consortium migration links, member centers, and their source and destination subsets | — |
| $\mathcal M,\mathcal Z_{0,m}$ | All consortia and feasible demand-response arrangements without cross-regional migration | — |
| $i(m),j(m)$ | Source and destination region mappings of consortium $m$ | — |
| $a(n),a(g),n(g)$ | Region of bus $n$, region of unit $g$, and bus of unit $g$ | — |
| $\mathcal F_{\mathrm{joint}}(\boldsymbol D)$ | Complete feasible set of the joint model for given regional reserve requirements | — |

## Parameters

### Data-center tasks and migration

| Symbol | Meaning | Unit |
| --- | --- | --- |
| $\Delta t,s$ | Scheduling-period duration; average data size per task | h; GB/task |
| $\widehat a_{u,t},\overline p_{u,t},\overline B_{uv}$ | Forecast task-arrival rate, deterministic processing limit, and migration-link bandwidth limit | tasks/h; tasks/h; GB/h |
| $d_{uv},c_f,\tau_{\mathrm{prop},uv}$ | Route distance, effective propagation speed in fiber, and distance-based propagation delay | km; km/s; h |
| $T_{\mathrm{res},t},p_{\mathrm{base},u,t}$ | Reserve response window and prescribed no-migration baseline processing rate | h; tasks/h |
| $\alpha_{u,t},\beta_{i,t},\beta_{n,t}$ | Facility-power coefficient per processing rate and regional and bus fixed power | MWh/task; MW; MW |
| $\varepsilon_{\mathrm{send},uv},\varepsilon_{\mathrm{recv},uv}$ | Additional facility energy per unit of data sent and received; to be calibrated | kWh/GB |
| $\tau_{\mathrm{aux},uv,t}$ | Nontransmission time for instruction processing, checkpointing, and loading in the admission test | h |

| $\beta_{\mathrm{IDC},u,t}$ | Fixed operating power of one data center | MW |

### Power system and reserves

| Symbol | Meaning | Unit |
| --- | --- | --- |
| $D_{\mathrm{other},n,t},\widehat W_{n,t},D_{a,t}^{+},D_{a,t}^{-}$ | Other bus demand, forecast renewable output, and regional positive and negative load-following reserve requirements | MW |
| $P_g^{\min},P_g^{\max},\overline R_{g,t}^{+},\overline R_{g,t}^{-}$ | Generator output limits and positive and negative reserve offer limits | MW |
| $RU_g,RD_g,\tau_{\mathrm{resp}}$ | Generator upward and downward ramp rates and reserve response time | MW/h; MW/h; h |
| $T_g^{\mathrm{on}},T_g^{\mathrm{off}},L_g^{\mathrm{init}},d_g^{\mathrm{init}}$ | Minimum on/off period counts and elapsed and remaining initial-state periods | — |
| $G_{l,n}$ | Power-transfer distribution factor from bus $n$ to a monitored line; a corridor uses directed aggregate factors | — |
| $\underline F_l,\overline F_l$ | Lower and upper flow limits of a monitored line or tie corridor | MW |

### Market transactions and costs

| Symbol | Meaning | Unit |
| --- | --- | --- |
| $\overline d_{m,k,t},\overline z_{g,\nu,t}$ | DCO and GO reserve offer limits for the indicated blocks | MW |
| $\lambda_{\mathrm{DCO},m,k,t},\lambda_{\mathrm{GO},g,\nu,t},\lambda_{\mathrm{profit},m,t},\lambda_{g,t}^{+},\lambda_{g,t}^{-}$ | Given DCO and GO bid prices, consortium profit markup, and generator upward and downward reserve bids | CNY/MWh |
| $P^{\mathrm{base}}_{m,t},P^{\mathrm{meas}}_{m,t},\epsilon_{\mathrm{market}}$ | Registered source baseline power, metered power after activation, and market tolerance | MW; MW; — |
| $c_g^{\mathrm{on}},\bar y_{u\to v}$ | Cost per generator start and case-study path migration-rate limit | CNY; tasks/h |
| $C_{\mathrm{mig}}^{u,v},C_{\mathrm{opp}}^{u,v},C_{\mathrm{risk},legacy}^{u,v}$ | Given case-study per-task migration, opportunity, and empirical risk costs | CNY/task |
| $\kappa_m,w_{m,k},\Delta d_{m,k}$ | Monetary penalty per unfinished task, ex ante opportunity-cost allocation weight, and incremental net reserve of a block | CNY/task; —; MW |
| $\pi_{u,\tau}$ | Data-center electricity price, distinct from the subproblem dual $\pi_{e,j_{\mathrm{cut}}}$ | CNY/kWh |
| $\lambda_{\mathrm{DR},u,\tau}^{\downarrow},\lambda_{\mathrm{DR},u,\tau}^{\uparrow}$ | Compensation rates for conventional downward and upward demand response | CNY/MWh |
| $\overline R_{\mathrm{DR},m,\tau}^{\downarrow},\overline R_{\mathrm{DR},m,\tau}^{\uparrow}$ | Downward and upward demand-response capability limits of the same data-center resource pool | MW |
| $\Delta R_g^n,\lambda_g^n$ | Incremental reserve and bid price of generator block $n$ in the deterministic baseline case | MW; CNY/MWh |

### Uncertainty and solution method

| Symbol | Meaning | Unit |
| --- | --- | --- |
| $\xi_{u,t},\xi_e,a_{u,t}(\xi),a_{u,t,e}$ | Random task-arrival forecast error, error sample, and corresponding external arrival rates (not decision variables) | tasks/h |
| $\omega_{n,t},\Omega_{a,t}$ | Bus renewable forecast error and regional aggregate error (uncertain inputs) | MW |
| $\underline\omega_{n,t},\overline\omega_{n,t},\underline\Omega_{a,t},\overline\Omega_{a,t}$ | Box bounds on bus and regional renewable errors | MW |
| $\psi,\theta$ | Permitted aggregate task-loss CVaR and confidence level | tasks; — |
| $\widetilde W_e,T_e,b_e,\widetilde c_e$ | Nonnegative standard-form subproblem matrices, right-hand side, and objective coefficients | determined by the corresponding constraints |

## Variables

### Data-center tasks and migration

| Symbol | Meaning | Unit |
| --- | --- | --- |
| $p_{u,t,e}^{(d)},p_{u,t,e},p_{u,t}^{c},y_{u\to v,t,e}^{(d)},y_{u\to v,t,e}$ | Layer and total processing rates, nominal activation processing rate, and migration rates (decision variables) | tasks/h |
| $q_{u,t,e}^{(d)},r_{u,t,e}^{(d)}$ | Available and remaining queue rates (state quantities) | tasks/h |
| $q^{N,(d)},q^{M,(d)},p^{N,(d)},p^{M,(d)},r^{N,(d)},r^{M,(d)}$ | Queue states and processing decisions for both task classes (center, period, and sample indices omitted) | tasks/h |
| $S_{uv,t},\tau_{\mathrm{tx},uv,t},n_{uv,t}$ | Period migration data volume, transmission time, and arrival offset (derived quantities) | GB; h; — |
| $E_{\mathrm{send},uv,t},E_{\mathrm{recv},uv,t},E_{\mathrm{mig},u,t}$ | Additional sending, receiving, and total migration energy (derived quantities) | kWh |
| $P_{\mathrm{mig},u,t},P_{\mathrm{proc},u,t},P_{\mathrm{IDC},i,t},P_{\mathrm{IDC},u,t,e}(x^\sigma)$ | Migration, processing, aggregate regional, and center-state power (derived quantities) | MW |
| $M_{u\to v}^{i\to j}(t),M_{\mathrm{total}}^{i\to j}(t),R_{\mathrm{release}}^{i,u}(t),R_{\mathrm{release}}^i(t)$ | Path and regional transferable load and center and source-region net released power (derived quantities) | MW |
| $R_{\mathrm{consume}}^{j,v}(t),R_{\mathrm{consume}}^j(t)$ | Nominal destination-center and regional net load increments | MW |
| $\Delta I_{\mathrm{IDC},n,t,e}$ | Data-center bus-injection increment in activation relative to the no-migration baseline | MW |
| $I_{u,t,e}$ | Tasks departed but not yet arrived (state quantity) | tasks |
| $y_{u\to v,t},p_{u,t}^{0},p_{u,t,e}^{\sigma}$ | Common planned migration rate, nominal baseline processing rate, and sample-state processing rate | tasks/h |

### Power system and reserves

| Symbol | Meaning | Unit |
| --- | --- | --- |
| $P_{g,t},r_{g,t}^{+},r_{g,t}^{-},R_{\mathrm{gen},g,t}$ | Base generator output, directly sold positive and negative reserve, and destination complementary upward reserve (decision variables) | MW |
| $v_{g,t},s_{g,t}^{\mathrm{on}},s_{g,t}^{\mathrm{off}}$ | Binary commitment, start-up, and shut-down decisions | — |
| $\mu_{g,t}$ | Generator affine participation factor for renewable error | — |
| $\delta_{g,t,e}^{\sigma,\xi}$ | Generator adjustment relative to base output at zero renewable error | MW |
| $\bar\delta_{g,t,h}^{\sigma,\xi}$ | Generator reference adjustment determined by observed arrival history | MW |
| $\delta_{g,t,e}^{\sigma,\xi,+},\delta_{g,t,e}^{\sigma,\xi,-}$ | Positive and negative parts of the adjustment in standard form | MW |
| $D_{n,t}(x),P_{g,t,e}^{\sigma}(\omega),I_{n,t}^{0},\Delta P_{g,t,e}^{c}$ | Bus demand, actual unit output, base net injection, and activation output increment | MW |
| $F_{l,t,e}^{\sigma}(\omega)$ | Line flow for a task sample and operating state | MW |
| $A_{l,n,t}$ | Net renewable-error flow sensitivity including affine generator response | — |
| $D_{n,t,e}(x^\sigma),F_{l,t,e}^{\xi,\sigma}$ | Sample-specific bus demand and zero-renewable-error reference line flow | MW |

### Market transactions and costs

| Symbol | Meaning | Unit |
| --- | --- | --- |
| $R_{\mathrm{virtual}}^{i\leftarrow j}(t),R_{\mathrm{bid}}^{i\leftarrow j}(t),d_{m,k,t},z_{m,g,\nu,t},r_{m,t}$ | Virtual-reserve capacity, offered capacity, awarded DCO and GO blocks, and consortium award | MW |
| $R^{\mathrm{meas}}_{m,t},\delta_{m,t},\phi^{\mathrm{perf}}_{m,t},r^{\mathrm{settle}}_{m,t}$ | Metered delivery, deviation rate, performance factor, and settled capacity (derived quantities) | MW; —; —; MW |
| $\lambda_{\mathrm{clear},a}^{\pm}(t),C_{m,t}^{\mathrm{bid}},R_{\mathrm{revenue},m,t},C^{\mathrm{pen}}_{m,t}$ | Regional reserve clearing prices, consortium bid cost, settlement revenue, and performance deduction | CNY/MWh; CNY; CNY; CNY |
| $\rho_{a,t}^{+},\rho_{a,t}^{-}$ | Dual multipliers of regional reserve requirements in continuous pricing | CNY/MW |
| $C_{\mathrm{DCO},m,t},C_{\mathrm{GO},m,t},\phi_{\mathrm{DCO},m,t},\phi_{\mathrm{GO},m,t}$ | Participant accepted offer-cost contributions and income shares (derived quantities) | CNY; CNY; —; — |
| $C^{\mathrm{AS}}_{\mathrm{DCO},m,t},C^{\mathrm{AS}}_{\mathrm{GO},m,t},R_{\mathrm{revenue,DCO}}^{m}(t),R_{\mathrm{revenue,GO}-j}^{m}(t)$ | Participant A–S cost allocations and allocated settlement income (derived quantities) | CNY |
| $C_{\mathrm{market}},F_g(P_{g,t}),SU_{g,t}$ | Market procurement, energy, and start-up costs (derived quantities) | CNY |
| $\boldsymbol\gamma,b_{m,\tau},R_{\mathrm{DR},u,\tau}^{\downarrow},R_{\mathrm{DR},u,\tau}^{\uparrow}$ | No-migration demand-response plan, binary direction choice, and downward and upward load adjustment | component-specific; —; MW; MW |
| $\Pi_{\mathrm{DR},m}(\boldsymbol\gamma),V_{\mathrm{DR},m}^{0},C_{\mathrm{opp},m}^{\mathcal T}$ | Demand-response income, optimal no-migration demand-response income, and horizon opportunity cost | CNY |
| $C_{\mathrm{total},m},C_{\mathrm{mig},m,\tau},C_{\mathrm{gen},m,\tau},C_{\mathrm{risk},m}^{\mathrm{inc}}$ | Horizon cost baseline, period migration cost, generator-support procurement cost, and incremental deadline-risk cost | CNY |
| $\Delta C_{\mathrm{mig},m,k},\Delta C_{\mathrm{risk},m,k}$ | Changes in migration and deadline-risk costs between consecutive feasible offer plans | CNY |
| $\widetilde\lambda_{\mathrm{DCO},m,k},\lambda_{\mathrm{DCO},m,k}$ | Raw incremental unit cost and mapped nondecreasing offer price, fixed before bidding | CNY/MWh |
| $\mathcal B_{\mathrm{DCO},m,t},\mathcal B_{\mathrm{GO},m,t},\mathcal B_{m,t}$ | DCO, GO, and consortium quantity–price offers, including profit markup | capacity MW; price CNY/MWh |
| $R_{\mathrm{virtual}}^{i\leftarrow j*}(t)$ | Deliverable virtual reserve from the maximum-capacity model | MW |
| $R_{\mathrm{bid},m,t}^{i\leftarrow j}$ | Consortium-indexed virtual-reserve offer capacity | MW |
| $\Delta D_{m,t,e}^{\mathrm{dest}},R_{\mathrm{consume},m,t,e}$ | Destination load increment and supporting-reserve auxiliary quantity | MW |

### Risk measures and solution method

| Symbol | Meaning | Unit |
| --- | --- | --- |
| $H_{u,t_D,e},H_e,Q_e(X)$ | Center deadline loss, aggregate sample loss, and minimum subproblem loss (derived quantities) | tasks |
| $H_{m,e}^{\sigma},H_{m,e}(x),\mathcal R_m(x),\eta_m,\zeta_{m,e}$ | Consortium sample deadline loss in each state, plan-specific sample loss, CVaR, quantile threshold, and excess loss | tasks |
| $x,x^{(k)}$ | Complete scheduling plan and feasible plan used to form DCO offer block $k$ | component-specific |
| $\eta,z_e,q_e$ | VaR quantile threshold, tail excess, and Benders loss lower bound (auxiliary variables) | tasks |
| $x^0,x^c,X,Y_e,\widetilde Y_e$ | No-migration and activation plans, common decisions, original subproblem variables, and transformed nonnegative variables | component-specific |
| $\bar p_{u,t,h}^{\sigma}$ | Processing rate selected from observed arrival history | tasks/h |
| $\pi_{e,j_{\mathrm{cut}}},\rho_{e,j_{\mathrm{cut}}}$ | Optimality-cut dual solution and feasibility-cut extreme ray | determined by the corresponding constraints |
| $\boldsymbol b^{*},\boldsymbol y$ | Fixed discrete decisions and optimized continuous decisions in pricing | component-specific |
| $\boldsymbol D,V(\boldsymbol D;\boldsymbol b^{*})$ | Regional positive and negative reserve requirements and minimum procurement cost with discrete decisions fixed | MW; CNY |

## Abbreviations

| Symbol | Meaning | Unit |
| --- | --- | --- |
| $CRVRC$ | Cross-Regional Virtual Reserve Consortium | — |
| $CVaR,VaR$ | Conditional Value-at-Risk; Value-at-Risk | — |
| $DCO,GO,IDC$ | Data Center Operator; Generation Operator; Internet Data Center | — |
| $MP,SP,PTDF$ | Master Problem; Subproblem; Power Transfer Distribution Factor | — |
| $SCED$ | Security-Constrained Economic Dispatch | — |
| $SCUC$ | Security-Constrained Unit Commitment | — |
| $A\text{--}S,QoS$ | Aumann–Shapley cost allocation; Quality of Service | — |

# References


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

[33] Zhang, Qiaoyu, Lan Zhang, Yunpeng Xiao, Xiaojuan Dai, and Xiaowen Lai. 2020. “Design of the Southern (Starting with Guangdong) Power Reserve Market.” *Electric Power* 53 (9): 27–36.

[34] Independent Electricity System Operator (IESO). 2024. “Operating Reserve Markets.” https://www.ieso.ca/en/sector-participants/market-operations/markets-and-related-programs/operating-reserve-markets.

[35] National Development and Reform Commission and National Energy Administration. 2025. *Basic Rules for the Electricity Ancillary Services Market*. https://www.nea.gov.cn/20250429/df8e465e859245039b24fbbe21f04c5f/1590532f26ed4320ab7f6c86757f5c42.pdf.

[36] East China Regional Office of the National Energy Administration. 2023. *Operating Rules for the East China Grid Reserve Ancillary Services Market (Trial)*. https://hdj.nea.gov.cn/CMSSITES/hddjwucm/news/newsFile/2023/12/1.0/QAJF0MFRKNZOU4P508XGV96IBNG4JTMZ.pdf.

[37] PJM Interconnection. 2024. *Manual 12: Balancing Operations*, Revision 52, Section 4. https://www.pjm.com/-/media/DotCom/committees-groups/task-forces/rcstf/2024/20240717/20240717-item-02---rcstf-manual-12-revisions---clean.pdf.

[38] Lawrence Berkeley National Laboratory. 2010. *Demand Response and Open Automated Demand Response Opportunities for Data Centers*, LBNL-3047E. https://eta-publications.lbl.gov/sites/default/files/demand_response_and_open_automated_demand_response_opportunities_for_data_centers_lbnl-3047e.pdf.

[39] Zhang, Peng. 2021. "Optimization Operation Method of Virtual Data Center Clusters Considering Demand Response." PhD thesis, North China Electric Power University.

[40] Aumann, Robert J., and Lloyd S. Shapley. 1974. *Values of Non-Atomic Games*. Princeton, NJ: Princeton University Press.

[41] Ju, Ge, and Lizi Zhang. 2006. "A Study of Reserve Aumann-Shapley Pricing Mechanism in a Competitive Electricity Market." In *2006 International Conference on Power System Technology*, 1--4. IEEE. https://doi.org/10.1109/ICPST.2006.321498.

[42] Cai, Zhi, Sai Dai, Hui Cui, et al. 2023. "Provincial Reserve Capacity Retention Scheme for Regional Power Grid (I): Mechanism Design." *Proceedings of the CSEE* 43 (1): 61--69.

<a id="ref-cai2023"></a>

<a id="ref-cai2023"></a>

[43] Cai, Zhi, Qiang Ding, Hui Cui, et al. 2023. "Provincial Reserve Capacity Retention Scheme for Regional Power Grid (II): Optimization Model." *Proceedings of the CSEE* 43 (3): 1037--47.

<a id="ref-laporte1993"></a>

<a id="ref-laporte1993"></a>

[44] Laporte, Gilbert, and François V. Louveaux. 1993. "The Integer L-Shaped Method for Stochastic Integer Programs." *Operations Research Letters* 13 (3): 133--142. https://doi.org/10.1016/0167-6377(93)90002-X.

<a id="ref-noyan2012"></a>

<a id="ref-noyan2012"></a>

[45] Noyan, Nilay. 2012. "Risk-Averse Two-Stage Stochastic Programming with an Application to Disaster Management." *Computers & Operations Research* 39 (3): 541--559. https://doi.org/10.1016/j.cor.2011.03.017.

[46] Brenner, Aron, Line Roald, and Saurabh Amin. 2025. "Strategic Data Center Load Shifting: Implications for Market Efficiency and Transmission Value." arXiv:2510.20805, revised 2026. https://doi.org/10.48550/arXiv.2510.20805.

[47] NVIDIA. 2025. *NeMo Distributed Checkpoint User Guide*. NeMo Framework 25.04. https://docs.nvidia.com/nemo-framework/user-guide/25.04/nemotoolkit/checkpoints/dist_ckpt.html.

[48] Independent Electricity System Operator (IESO). 2024. *Renewed Market Rules for the Ontario Electricity Market*, Chapter 0.5, Appendix 5.1, Sections 1.2.4–1.2.6, Issue 1.0, November 11. https://www.ieso.ca/-/media/Files/IESO/Document-Library/Renewed-Market-Rules-and-Manuals/market-rules/ieso-consolidated-renewed-market-rules.pdf.

[49] Shanxi Regional Office of the National Energy Administration. 2023. *Trading Rules for the Shanxi Upward Reserve Ancillary Services Market (Trial)*, Articles 4 and 7. https://sxb.nea.gov.cn/xxgk/zcjd/202401/P020240119400749251760.pdf.

[50] Hunan Provincial Administration for Market Regulation. 2024. *Notice on the 2024 Energy Metering Review of Key Energy-Using Universities and Data Centers*, Sections 2–3 (under JJF 1356.1–2023). https://amr.hunan.gov.cn/amr/zwx/xxgkmlx/ywx/jlx/202404/t20240428_33288306.html.

[51] State Administration for Market Regulation and Standardization Administration of China. 2024. *Guidelines for Monitoring and Evaluation of Power Demand Response*, GB/T 32127–2024. National Public Service Platform for Standards Information. https://std.samr.gov.cn/gb/search/gbDetailed?id=E4c4xKKjp8g%3D&mode=p.

[52] De Maio, Vincenzo, Radu Prodan, Shajulin Benedict, and Gabor Kecskemeti. 2016. "Modelling Energy Consumption of Network Transfers and Virtual Machine Migration." *Future Generation Computer Systems* 56: 388–406. https://doi.org/10.1016/j.future.2015.07.007.
