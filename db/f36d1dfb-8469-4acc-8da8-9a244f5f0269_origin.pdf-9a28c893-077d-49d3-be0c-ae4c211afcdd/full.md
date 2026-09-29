# Evaluating the Dispatchable Capacity of Cross-Regional Data Center Clusters Toward Power System Operation

Jianpei Han , Member, IEEE, Ershun Du , Member, IEEE, Bojun Du, Student Member, IEEE, Yaowang Li , Member, IEEE, Jingrong Guo, Ning Zhang , Senior Member, IEEE, and Chongqing Kang , Fellow, IEEE

Abstract—Data center clusters (DCCs) are becoming a promising dispatchable resource for power system owing to the temporal and spatial flexibility. To characterize the dispatchable potential of DCCs for power system operation accurately, this study focuses on the cross-regional DCCs with communication links and a dispatchable capacity evaluation method with extended spatial-temporal flexibility and operation risk is proposed. Firstly, the system architecture and the temporal-spatial flexibility description of cross-regional DCCs are illustrated, and the overall dispatchable capacity evaluation framework is presented. Secondly, the extended spatial-temporal flexibility models for cross-regional DCCs are established, which account for the spatial-temporal coupling characteristics of workloads scheduling as well as the data transmission constraints. Then, the conditional value at risk (CVaR) index is employed for qualifying the potential risk of uncertain workloads, and the risk-constrained dispatchable capacity evaluation of cross-regional DCCs is established. Finally, the simplified urban computing power networks with 3 DCCs and 10 DCCs in China are adopted for case studies, from numerical analysis we can draw that, the proposed evaluation method could capture the dispatchable capacity of cross-regional DCCs toward power system operation efectively and features favorable scalability.

Index Terms—Data center cluster, dispatchable capacity evaluation, operation risk, extended spatial-temporal flexibility.

## NOMENCLATURE

<table><tr><td colspan="2">Abbreviation</td></tr><tr><td>DCs</td><td>Data Centers.</td></tr><tr><td>DCCs</td><td>Data Center Clusters.</td></tr><tr><td>QoS</td><td>Quality of Service.</td></tr></table>

Received 23 December 2024; revised 6 May 2025 and 11 August 2025; accepted 14 October 2025. Date of publication 20 October 2025; date of current version 23 February 2026. This work was supported in part by the National Natural Science Foundation of China under Grant 52277106 and Grant 52507116; in part by Beijing Natural Science Foundation under Grant 3254046; and in part by the Science and Technology Project of Electric Power Research Institute of State Grid Jibei Electric Power Company Ltd., under Grant SGJBDK00DZJS2400296. Paper no. TSG-02257-2024. (Corresponding author: Ershun Du.)

Jianpei Han is with the Laboratory of Low Carbon Energy, Tsinghua University, Beijing 100084, China, and also with the School of Energy Storage Science and Engineering, North China University of Technology, Beijing 100144, China.

Ershun Du is with the Laboratory of Low Carbon Energy, Tsinghua University, Beijing 100084, China (e-mail: duershun@tsinghua.edu.cn).

Bojun Du, Yaowang Li, Ning Zhang, and Chongqing Kang are with the Department of Electrical Engineering, Tsinghua University, Beijing 100084, China.

Jingrong Guo is with State Grid Jibei Electric Power Supply Company Ltd., Beijing 100045, China.

Color versions of one or more figures in this article are available at https://doi.org/10.1109/TSG.2025.3623107.

Digital Object Identifier 10.1109/TSG.2025.3623107

VaR Value at Risk. CVaR Conditional Value at Risk. ESS Energy Storage System. PUE Power Usage Efectiveness. SOC State of Charge. PDF Probability Density Function.

$i , j$ DCC index. $t , \tau , k$ Time index. l Sample index. $\tau$ Set of time slots. $\mathcal { I }$ Set of DCCs. $\mathrm { T }$ Number of time slots. I Number of DCCs. $L$ Number of samples.

$$
K _ {i}
$$

tion to the servers’ power consumption of DCC i. $\mathbf { \mathsf { P } } _ { i } ^ { U E _ { i } } , \mathbf { \mathsf { P } } _ { i } ^ { \mathrm { p e a k } }$ Average PUE of DCC i. Given idle and peak power of a server in DCC i. $\mu _ { i }$ Average computing rate of servers in DCC i. $u _ { i } ^ { \operatorname* { m a x } }$ Maximum allowable CPU utilization rate of DCC i. $\lambda _ { i , t } ^ { D S , i \ n i } , \lambda _ { i , t } ^ { D T , i \ n i }$ Initial delay-sensitive and delay-tolerant workloads. $D _ { i }$ Maximum acceptable deferment for delaytolerant workloads of DCC i. $^ { S O C _ { i } ^ { E S S , \operatorname* { m a x } } } ,$ Upper/lower limits of SOC of backup ESS of. $S O C _ { i } ^ { E S S , \operatorname* { m i n } }$ DCC i. $P _ { i } ^ { E S S , \operatorname* { m a x } } ,$ Rated power and rated capacity of backup. $E _ { i } ^ { E S S , \operatorname* { m a x } }$ ESS of DCC i. $\eta _ { i } ^ { \dot { c } h a } , \eta _ { i } ^ { d i s }$ Charging and discharging eficiencies of backup ESS of DCC i. $\delta _ { i }$ Self-discharge rate of backup ESS of DCC i. $S _ { j , t }$ Required data size for delay-tolerant workloads of DCC j at time slot t. $B _ { j i } ^ { \operatorname* { m a x } }$ Maximum available bandwidth for data transfer between DCCj to DCCi. $T D _ { i } ^ { \mathrm { m a x } }$ Maximum tolerant delay of DCC i.

<table><tr><td> $\theta$ </td><td>Given confidence level.</td></tr><tr><td> $\psi$ </td><td>Given parameter for risk management.</td></tr><tr><td colspan="2">Variables</td></tr><tr><td> $P_{i,t}^{DC}, P_{i,t}^{ser}$ </td><td>Total power consumption and the servers&#x27; power consumption of DCC  $i$  at time slot  $t$ .</td></tr><tr><td> $X_{i,t}^{on}$ </td><td>Number of running servers of DCC  $i$  at time slot  $t$ .</td></tr><tr><td> $\lambda_{i,t}$ </td><td>Total workload that should be processed by DCC  $i$  at time slot  $t$ .</td></tr><tr><td> $u_{i,t}$ </td><td>Average CPU utilization rate of DCC $i$  at time slot  $t$ .</td></tr><tr><td> $\lambda_{i,t}^{DS}, \lambda_{i,t}^{DT}$ </td><td>Delay-sensitive and delay-tolerant parts of the total workloads of DCC  $i$  at time slot  $t$ .</td></tr><tr><td> $\lambda_{i,t}^{DS}, \Delta\lambda_{i,t}^{DT}$ </td><td>Dispatchable parts of delay-sensitive and delay-tolerant workloads of DCC  $i$  at time slot  $t$ .</td></tr><tr><td> $\Delta\lambda_{i,t}^{DS,tem}, \Delta\lambda_{i,t}^{DT,spa}$ </td><td>Dispatchable parts of delay-tolerant workloads at the temporal and spatial aspects.</td></tr><tr><td> $\Delta\lambda_{i,t}^{DS,spa}$ </td><td>Dispatchable capacity of delay-sensitive workloads of DCC  $i$  at time slot  $t$ .</td></tr><tr><td> $\lambda_{ji,t}^{DT,tra}$ </td><td>Transfer-in part of delay-tolerant workloads from DCC  $j$  to DCC  $i$  at time slot  $t$ .</td></tr><tr><td> $\lambda_{ij,t+\tau_{ji,t}'}^{DT,tra}$ </td><td>Transfer-out part of delay-tolerant workloads from DCC  $i$  to DCC  $j$  at time slot  $t$ .</td></tr><tr><td> $P_{i,t}^{ESS,cha}, P_{i,t}^{ESS,dis}$ </td><td>Charging and discharging power of backup ESS of DCC  $i$  at time slot  $t$ .</td></tr><tr><td> $s_{i,t}^{cha}, s_{i,t}^{dis}$ </td><td>Charging and discharging state of backup ESS of DCC  $i$  at time slot  $t$ .</td></tr><tr><td> $SOC_{i,t}^{ESS}$ </td><td>SOC of backup ESS of DCC  $i$  at time slot  $t$ .</td></tr><tr><td> $b_{ji,t}$ </td><td>Bandwidth for transferring required data from DCC  $j$  to DCC  $i$  at time slot  $t$ .</td></tr></table>

## I. INTRODUCTION

## A. Background and Motivation

the renewable energy dominated power system has been facilitated worldwide [1], [2]. However, since the intermittent and uncertain nature of renewable energy generation, the traditional balance way of power system between supply and demand, i.e., dispatching the generation-side resources to maintain the balance of power system, has become dificult to sustain [3], especially for situations with high proportions of renewables integration. As a supplementary to power generation dispatching, load dispatching (e.g., the application of demand response technology) plays an increasingly valuable role in maintaining the balance between power supply and demand by leveraging the flexibility of load side resources [4], [5].

With the rapid development of the digital economy and information and communications technology (e.g., artificial intelligence technology), its core carrier, data centers (DCs), have experienced explosive growth, resulting in an unprecedented surge in electric power consumption [6]. In this trend, DCs are evolving into an emerging energy-intensive industrial load for power system. Specifically, it is estimated that by 2026, the electricity consumption of DCs in the USA is almost 260 TWh to account for 6% of total electricity demand, and that in China is around 300 TWh [7]. Moreover, owing to the dispatchable potential from the spatial and temporal flexibility, DCs are gradually becoming important load-side resources for power systems [6], [8]. However, from power system operation perspective, there is a prominent gap in DCs participation in power system operation, i.e., it is unclear how much dispatchable capacity can DCs contribute to the power system and what factors matter. Especially, the regionally centralized development trend has formed cross-regional data center clusters(DCCs), e.g., the 10 geographically dispersed DCCs originated from the “East Data, West Calculation” project in China [9], and evaluating the dispatchable capacity of cross-regional DCCs remains an open topic. In this regard, this study focuses on the power system operation scenario, and the motivation is to develop a novel dispatchable capacity evaluation method to qualify the dispatchable potential of cross-regional DCCs, thereby providing dispatchable capacity boundaries of cross-regional DCCs that can be quantifiable and replicated for power system, and consequently filling the aforementioned gap for DCCs participating in the power system operation.

## B. Literature Review

DCs can serve as the typical load-side resources to engage in power system operation. Especially, oriented to the power system operation, the existing researches can be summarized into two categories: 1) Flexibility analysis and modelling of DCs, 2) Collaborative operation of DCs and power systems. Specifically, regarding the flexibility analysis and modelling of DCs, the detailed components models and the corresponding analytical flexibility representations have been performed [6], [10]. Typically, the DCs workloads can be divided into delaysensitive and delay-tolerant according to the terminal user’s sensitivity to time delay (similar expressions are the interactive workload and the batch workload [11]). Specifically, delay-sensitive workloads require real-time or near-real-time processing to meet strict latency constraints, the typical examples include interactive web services, video streaming, online game, etc. Delay-tolerant workloads can tolerate longer processing times without afecting functionality, typical examples include data backup, ofline model training, scientific simulations, etc. These typical characteristics enable DCs with spatial and temporal flexibility through optimal workloads scheduling. But in practical application, for simplicity, the idea of spatialtemporal decoupling has been commonly employed in the flexibility modeling process of DCs, i.e., the temporal flexibility of delay-tolerant workloads and the spatial flexibility of delay-sensitive workloads are considered, specific application examples can be found in [6] and [11]. Note that since the relaxation of the spatial-temporal coupling characteristic, the flexibility modeling complexity of workloads for DCs reduces notably.Besides, from flexibility variety perspective, despite the aforementioned flexibility of workloads, dispatching the energy storage of DCs further enlarges the temporal flexibility [12], [13], and the cooling requirement empowers DCs with the multiple energy flexibility [14], [15]. Note that this study mainly focuses on the spatial and temporal flexibility of crossregional DCCs, while the multiple energy flexibility would be investigated further.

Regarding the collaborative operation of DCs and power systems, it has been demonstrated that DCs perform essential roles in the power system operation as the promising load-side resource. Note that distinct from the conventional load-side resources of power systems (e.g., water desalination, air conditioners, electric vehicles, etc.), DCs are currently known as the unique new-type of load-side resources that can achieve instantaneous transfer of electric loads without depending on the power networks [16]. Specifically, DCs ofer not only the temporal flexibility (similar to water desalination [17], air conditioners [18], electric vehicles [19], etc.), but also the spatial flexibility with large geographical ranges of regulation, which is the distinguishing diference with conventional loadside resources. While electric vehicles exhibit spatial flexibility as well, their spatial flexibility is quite limited and restricted by infrastructure and user habits.From collaborative operation perspective, the coordinated operation approaches for DCs and power systems are formulated in [6] and [15] to capture the flexibility of DCs. Besides, the participation of DCs in multiple markets has been evaluated extensively, e.g., local energy market [20], balancing market [11], electricity-carbon markets [21], etc. Overall, from supporting power system operation, it has been verified that DCs can engage in power system operation efectively.

It can be drawn from the above analysis that DCs hold the promising prospect in supporting power system operation, but the efective exertion of the DCs’ support capability for power system operation depends heavily on whether the flexibility can be accurately captured. Therefore, it is essential to accurately characterize and evaluate dispatchable capacity for fully exploiting the flexibility potential of DCs, which is also the foundation for carrying out this study. Take the conventional load-side resources as an example, the general philosophy of evaluating the dispatchable capacity aims to quantify the upward and downward dispatchable margins according to their operation characteristics [22], [23], such as the aggregated upward and downward dispatchable capability of electric vehicles is evaluated in [3] and [24], while the dispatchable margins of base station backup batteries, high-speed trains and residential thermal consumer are investigated in [25], [26], and [27], respectively. For DCs, the existing evaluation ideas for conventional load-side resources can be followed. However, the dispatchable capacity of DCs (especially for cross-regional DCCs) is restricted by numerous factors, such as the temporal and spatial flexibility of workloads, energy consumption characteristics, backup power supply, etc., rendering that the core dificulty still exists for evaluating the dispatchable capacity of DCs, i.e., how to fully integrate the operational characteristics of DCs into dispatchable capacity evaluation. Note that even though some preliminary explorations for dispatchable capacity modelling and evaluation of DCs have been investigated, e.g., and a data-driven method is developed in [28] to obtain the dispatchable capability of DCs, the energy consumption and workload rescheduling are considered in [29] for evaluating and unlocking operational flexibility of DCs, there are still the following issues to be tackled urgently. On the one hand, flexibility modeling is a prerequisite for evaluating the dispatchable capacity of DCs, whereas existing studies on spatial and temporal flexibility of DCs commonly hold the idea of spatial-temporal decoupling, which fails to capture the spatial-temporal coupling characteristics during the workloads scheduling. Moreover, the impact of data transmission is rarely factored into the spatial flexibility of computational workloads, which may lead to overestimation of dispatchable capacity. On the other hand, the operational risk originated from workloads uncertainty should be included in the dispatchable capacity evaluation of DCs. Generally, the uncertainty of the predicted workloads would directly bring the violation risk of quality of service (QoS) constraints (usually defined through the maximum tolerant delay) during workload scheduling, leaving existing deterministic-based evaluation methods susceptible to inaccurate results (i.e., overestimation or underestimation). Overall, for DCs, the above two aspects are critical and should be integrated for achieving an accurate evaluation of dispatchable capacity.

## C. Contributions and Paper Organization

In this regard, oriented to power system operation scenario, this paper focuses on the dispatchable capacity evaluation problem of cross-regional DCCs, the main idea is to develop a novel dispatchable capacity evaluation method for crossregional DCCs that reasonably integrating the spatial-temporal coupling characteristic of workloads and the QoS violation risk. Specifically, the contributions are summarized as follows:

1) The extended spatial-temporal flexibility model is established for cross-regional DCCs. Distinct from existing modeling ideas of spatial-temporal decoupling (i.e., the spatial flexibility of delay-tolerant workloads and temporal flexibility of delay-tolerant workloads), the spatial-temporal coupling characteristic of workloads dispatching is investigated in this study. Specifically, the extended spatial-temporal flexibility integrates temporal flexibility, spatial flexibility, and spatial-temporal coupling flexibility, thus enabling a more accurate flexibility representation for cross-regional DCCs.

2) The generalized data transmission model among diferent DCCs is established. Generally, it is assumed that the required datasets are available when implementing spatial workloads migration (i.e., data completeness assumption), but this assumption is not exactly ensured in practice, especially for the spatial-temporal coupling flexibility of delay-tolerant workloads. Thus, in this study, the data transmission constraints are involved and the data-constrained spatial flexibility model is proposed.

3) The risk-constrained dispatchable capacity evaluation method of cross-regional DCCs for power system operation is proposed. Specifically, the conditional value at risk (CVaR) index is employed for depicting the QoS violation risk from workloads uncertainty during workload scheduling. Then, from power system operation perspective, the dispatchable capacity evaluation method with QoS violation risk constraints is proposed for crossregional DCCs, thereby enhancing the adaptability of the proposed evaluation method to uncertain workloads scenario.

![](images/56f5cdcc2dcb5b53ca2534870be7f46dcb4be04b2fb190eba69f11fd2284e60e.jpg)

![](images/b725cdd23b33ae399509456f9b9d501783a2cf80aeb50466801eeb6ff4e62ac1.jpg)  
Fig. 1. The whole system architecture of the cross-regional DCCs. (a) Collaboration schematic of power network and computing network, (b) Schematic of a single DC.

The remainder of this paper is organized as follows. Section II introduces the system description and evaluation framework of this study. the cross-regional DCCs models with extended spatial-temporal flexibility and data transmission constraints are presented in Section III. Section IV presents the riskconstrained dispatchable capacity evaluation of cross-regional DCCs, followed by the numerical analysis in Section V. Finally, Section VI concludes this paper.

## II. SYSTEM DESCRIPTION AND EVALUATION FRAMEWORK A. System Description of Cross-Regional DCCs

The whole system architecture of the cross-regional DCCs and the illustrative composition of a single DC is depicted in Fig. 1. As shown in Fig. 1 (a), it is clear that there is significant coupling between the power network and computing network, and the cross-regional DCCs serve as the coupling parts. From the graph-theoretic perspective, cross-regional DCCs can be regarded as the nodes of the computing power network while the communication links as the edges. Meanwhile, from the perspective of the electricity supply-demand balance, crossregional DCCs work as the electricity users, which consume electricity from the connected electric power network.

For an individual DC in the cross-regional DCCs, the detailed composition is further illustrated in Fig. 1 (b), which consists of the IT equipment and the ancillary equipment.

![](images/aa313370c3d720b877fac7ba9e9fcddaec1ccbf434c4adacd3b21a39b768dcb8.jpg)  
Fig. 2. Schematic of cross-regional DCCs’ extended spatial-temporal flexibility.

Specifically, the IT equipment is the key functional equipment for DC, which fulfills users’ computational requirements through handling the workloads. Besides, the ancillary equipment (e.g., the cooling, lighting, power distribution, etc.) can also consume the significant proportion of electricity. Note that for DC, the IT equipment and the cooling system account for about 90% of the total electricity consumption [21]. On this basis, the energy consumption model of cross-regional DCCs in this study mainly involves these two aspects, and the detailed modeling will be introduced in Section III.

## B. Flexibility Description of the Cross-Regional DCCs Towards Power System Operation

From power system operation perspective, cross-regional DCCs can be viewed not only as the electricity consumer, but also as the flexibility provider with multiple aspects of flexibility, i.e., the extended spatial-temporal flexibility as shown in Fig. 2.

1) Temporal flexibility: Oriented towards the power system operation, the temporal flexibility of cross-regional DCCs in this study refers to the characteristic that the electricity consumption of DCC can be flexibly adjusted (e.g., reduced or shifted) during a certain time period, such as a few hours [11], [21]. This flexibility stems from two main aspects: The first is the flexibility of the delay-tolerant workloads. The second is the flexibility of backup power supplies. DCC is usually equipped with the energy storage system (ESS) as the backup power supply, and this backup ESS theoretically ofers DCC the temporal flexibility.

2) Spatial flexibility: Similar to the above description of temporal flexibility, the spatial flexibility means the characteristic that the electricity consumption of DCC can be flexibly adjusted over a certain geographical space range. Generally, this flexibility originates from the spatial migration of the delay-sensitive workloads [6], [11]. Besides, from technically feasible perspective, the geographically dispersed cross-regional DCCs are connected through communication links, which enables spatially dimensional workloads migration among diferent DCCs.

3) Spatial-temporal coupling flexibility: Distinct from existing modeling ideas of spatial-temporal decoupling (i.e., the spatial flexibility of delay-tolerant workloads and temporal flexibility of delay-tolerant workloads), the spatial-temporal coupling flexibility is investigated in this study, which derives from the spatial migration of the delay-tolerant workloads. Note that for delay-tolerant workloads, especially for the data-intensive workloads, the spatial workloads migration would cause great pressure on the communication networks. Fortunately, with the construction of high-performance crossregional computing network (e.g., the “East Data, West Calculation” Project in China) and the soaring growth of newtype delay-tolerant workloads (e.g., large model pre-training), the spatial-temporal coupling flexibility of cross-regional DCCs will be manifest in the near future.

![](images/77f4bc33dc7ded21d2e4ebbc61c138c380efb9efe49e03c510ad598a98237a36.jpg)  
Fig. 3. Flowchart of the dispatchable capacity evaluation for cross-regional DCCs.

## C. Overall Dispatchable Capacity Evaluation Framework

Considering the system architecture and extended spatialtemporal flexibility, cross-regional DCCs can provide the dispatchable capacity to the power system. This paper concentrates on the dispatchable capacity evaluation problem of cross-regional DCCs, and the specific evaluation framework is outlined into four sequential aspects, as shown in Fig. 3. Firstly, the detailed power models and workloads models are developed as the foundation for dispatchable capacity evaluation. Secondly, the extended spatial-temporal flexibility models of cross-regional DCCs are established with spatial-temporal coupling of workloads and data transmission constraints. Then, the CVaR theory is employed to characterize the influence of workloads uncertainty, which defined by the QoS violation risk constraints. Finally, an optimization-based capacity evaluation method of cross-regional DCCs towards power system operation is proposed, which regarding the cost minimization problem as the benchmark scenario.

## III. MODELS FOR CROSS-REGIONAL DCCS WITH EXTENDED SPATIAL-TEMPORAL FLEXIBILITY AND DATA TRANSMISSION CONSTRAINTS

## A. Description of Time-Scale Matching

For power system operation, the time scales vary significantly, e.g., the day-ahead optimization (24-hour optimization cycle with 1-hour time interval [30]), the real-time optimization (1a)-hour cycle with 15-minute time interval [31]).

Generally, the time granularity of power system operation is at the 15-minute or 1-hour level. As for cross-regional DCCs, the time scales span a wide range, especially for workloads dispatching. For example, for delay-sensitive workloads, the maximum allowable delay is at the millisecond level [21] or the second level [14], while for delay-tolerant workloads, the maximum allowable delay can reach the hourly level. Let T and ∆t denote the number of time slots of power system operation and corresponding time interval, respectively. Thus, the following assumptions are held in this study:

1) Taking the time interval of power system operation as the benchmark, the average value during ∆t is applied to characterize the workloads of cross-regional DCCs.

2) For the case that the time scale is much lower than ∆t (e.g., the flexibility of the delay-sensitive workloads), the impact of time delay when implementing flexible regulation (e.g., spatial workloads migration) on the dispatchable capacity of cross-regional DCCs is not included in this study, this is due to the fact that the response time (i.e., in milliseconds or second level) for spatial scheduling of delay-sensitive workload is negligible compared to the time scale of power system operation (i.e., 15-minute or 1-hour level), thus this assumption is acceptable for practical engineering applications. Moreover, from academic research perspective, the similar conclusions can be demonstrated in numerous existing studies (e.g., [6], [11], [15]), which further validates the rationality of this assumption.

3) For the case that the time scale is greater than ∆t (e.g., the flexibility of the delay-tolerant workloads), the ceiling method is adopted to match the time scale to the power system operation. Besides, it is assumed that all the delay-tolerant workloads can be processed within the time period ∆t.

## B. Power and Workloads Models of Cross-Regional DCCs

1) Power consumption model of cross-regional DCCs: Given the geographically distributed DCCs sets $\mathcal { T } \equiv \{ 1 , 2 , \cdots , I \}$ and for any DCC i, the power consumption mainly includes two aspects: the IT equipment and the ancillary equipment. Generally, the power consumption of a single DC can be defined by its power usage efectiveness (PUE), the CPU utilization rate, the parameters of server power, and the number of running servers [11], [21], which is also applicable to DCC.

$$
P _ {i, t} ^ {D C} = \kappa_ {i} P _ {i, t} ^ {s e r} \cdot P U E _ {i}, \forall i \in \mathcal {I}, t \in \mathcal {T}\tag{1a}
$$

$$
P _ {i, t} ^ {\text { ser }} = X _ {i, t} ^ {\text { on }} \left[ P _ {i} ^ {\text { idle }} + \left(P _ {i} ^ {\text { peak }} - P _ {i} ^ {\text { idle }}\right) u _ {i, t} \right], \forall i \in \mathcal {I}, t \in \mathcal {T}\tag{1b}
$$

$$
u _ {i, t} = \frac {\lambda_ {i , t}}{X _ {i , t} ^ {o n} \mu_ {i}}, \forall i \in \mathcal {I}, t \in \mathcal {T}\tag{1c}
$$

$$
0 \leqslant u _ {i, t} \leqslant u _ {i} ^ {\max}, \forall i \in \mathcal {I}, t \in \mathcal {T}\tag{1d}
$$

where, $P _ { i , t } ^ { D C }$ and $P _ { i , t } ^ { s e r }$ are the total power consumption and the servers’ power consumption of DCC i at time slot t, respectively. T is the set of time slots. κ is the ratio of IT equipment’s power consumption to the servers’ power consumption in DCC $i , P U E _ { i }$ is the average PUE of DCC i. $X _ { i , t } ^ { o n }$ and $u _ { i , t }$ are the number of running servers and the average

CPU utilization rate of DCC i at time slot t, respectively. $P _ { i } ^ { i d l e }$ and $P _ { i } ^ { p e a k }$ are the given idle and peak power of a server in DCC $i . \lambda _ { i , t }$ is the total workload that should be processed by DCC $i , \mu _ { i }$ is the average computing rate of servers in DCC i, and $u _ { i } ^ { m a x }$ is the maximum allowable CPU utilization rate of DCC i.

2) Workloads model ofcross-regional DCCs: As mentioned previously, for any DCC in cross-regional DCCs, the workloads can be classified into two categories: delay-sensitive workloads and delay-tolerant workloads, thus the total workloads of DCC i at time slot t can be defined as

$$
\lambda_ {i, t} = \lambda_ {i, t} ^ {D S} + \lambda_ {i, t} ^ {D T}, \forall i \in \mathcal {I}, t \in \mathcal {T}\tag{2a}
$$

$$
\lambda_ {i, t} ^ {D S} = \lambda_ {i, t} ^ {D S, i n i} + \Delta \lambda_ {i, t} ^ {D S}, \forall i \in \mathcal {I}, t \in \mathcal {T}\tag{2b}
$$

$$
\lambda_ {i, t} ^ {D T} = \lambda_ {i, t} ^ {D T, i n i} + \Delta \lambda_ {i, t} ^ {D T}, \forall i \in \mathcal {I}, t \in \mathcal {T}\tag{2c}
$$

where, $\lambda _ { i , t } ^ { D S }$ and $\lambda _ { i , t } ^ { D T }$ are the delay-sensitive and delay-tolerant parts of the total workloads of DCC i at time slot $t ,$ respectively. Specifically, considering the flexibility potential of workloads, both $\dot { \lambda } _ { i , t } ^ { D S }$ and $\lambda _ { i , t } ^ { D T }$ are further divided into two parts, i.e., the initial workloads $( \mathbf { e . g . } , \lambda _ { i . t } ^ { D S , i n i }$ and $\lambda _ { i , t } ^ { D T , i n i } )$ and the dispatchable workloads $( \mathrm { e . g . , } \ \Delta \lambda _ { i , t } ^ { D S }$ and $\Delta \lambda _ { i , t } ^ { D T } )$ . Generally, the values of $\lambda _ { i \textit { t } } ^ { D S , i n i }$ and $\lambda _ { i , t } ^ { D T , i n i }$ are positive while the value of $\Delta \lambda _ { i , t } ^ { D S }$ and $\Delta \lambda _ { i , t } ^ { D \ddot { T } }$ can be positive or negative.

## C. Extended Spatial-Temporal Flexibility Models of Cross-Regional DCCs

1) Basic description: In this study, the flexibility of crossregional DCCs originates from the flexible workloads and the dispatchable backup ESS. Especially, for any DCC i, the workloads execution requires the interaction between processors and memories within DCC i (as shown in Fig. 4). Specifically, the workloads execution of DCC i should satisfy two conditions:

① Availability of the computing resources, i.e., the total workloads shall not exceed the maximum processing capacity of DCC i.

② Completeness of the required data, i.e., the input datasets required by the workload are available in DCC i [32].

2) Temporal Flexibility model: As mentioned in Section II-B, in this study, the temporal flexibility of cross-regional DCCs includes two aspects, i.e., the flexibility of the delay-tolerant workloads and the flexibility of the backup ESS. For the delay-tolerant workloads, both temporal flexibility and spatial flexibility are considered in this study. Note that the delay-tolerant workloads can be allocated optimally to diferent time periods as long as they are completed before deadlines, the temporal flexibility model can be defined as follows.

$$
\Delta \lambda_ {i, t} ^ {D T} = \Delta \lambda_ {i, t} ^ {D T, t e m} + \Delta \lambda_ {i, t} ^ {D T, s p a}, \forall i \in \mathcal {I}, t \in \mathcal {T}\tag{3a}
$$

$$
\Delta \lambda_ {i, t} ^ {D T, t e m} = \sum_ {\tau = 1} ^ {t - 1} \lambda_ {i, \tau t} ^ {D T} - \sum_ {k = t + 1} ^ {t + D _ {i}} \lambda_ {i, t k} ^ {D T}, \forall i \in \mathcal {I}, t \in \mathcal {T}\tag{3b}
$$

$$
\lambda_ {i, \tau t} ^ {D T}, \lambda_ {i, t k} ^ {D T} \geqslant 0, \forall i \in \mathcal {I}, t \in \mathcal {T}\tag{3c}
$$

$$
\sum_ {k = t} ^ {t + D _ {i}} \lambda_ {i, t k} ^ {D T} \leqslant \lambda_ {i, t} ^ {D T, i n i}, \forall i \in \mathcal {I}, t \in \mathcal {T}\tag{3d}
$$

where (3a) denotes the composition of the dispatchable part of delay-tolerant workloads, (3b)-(3d) present the operating constraints for delay-tolerant workloads with temporal flexibility. $\Delta \lambda _ { i , t } ^ { D S , t e m }$ and $\bar { \Delta x _ { i , t } ^ { D T , s p a } }$ represent the dispatchable parts of delay-tolerant workloads at the temporal and spatial aspects, respectively. $\sum _ { \tau = 1 } ^ { t - 1 } \lambda _ { i , \tau t } ^ { D T }$ and $\sum _ { k = t + 1 } ^ { t + D _ { i } } \lambda _ { i , t k } ^ { D T }$ are the total amounts of delay-tolerant workloads migrated into and migrated out for each time period t, respectively. $D _ { i }$ denotes the maximum acceptable workloads deferment of DCC i (an integer number for simplicity). Specifically, for the temporal flexibility of the delay-tolerant workloads, the deferred workloads amount must be non-negative (as illustrated by (3c)). Besides, for DCC i at any time slot $t ,$ the total amount of deferrable workloads within the allowable time span $( \mathrm { i } . \mathrm { e } . , D _ { i } )$ may not exceed the amount of arrived workloads correspondingly (as illustrated by (3d)).

For the flexibility of the backup ESS, it is assumed that each DCC is equipped with the backup ESS. Thus, the flexibility of the backup ESS is the modeling of the power characteristics and the dispatchable capacity of the backup ESS. For DCC i, the operating model of the corresponding backup ESS can be expressed in the following general form.

$$
0 \leqslant P _ {i, t} ^ {E S S, d i s} \leqslant s _ {i, t} ^ {d i s} P _ {i} ^ {E S S, \max}, \forall i \in \mathcal {I}, t \in \mathcal {T}\tag{4a}
$$

$$
0 \leqslant P _ {i, t} ^ {E S S, c h a} \leqslant s _ {i, t} ^ {c h a} P _ {i} ^ {E S S, \max}, \forall i \in \mathcal {I}, t \in \mathcal {T}\tag{4b}
$$

$$
s _ {i, t} ^ {d i s} + s _ {i, t} ^ {c h a} = 1, \forall i \in \mathcal {I}, t \in \mathcal {T}\tag{4c}
$$

$$
\begin{array}{r l} S O C _ {i, t} ^ {E S S} & = \delta_ {i} S O C _ {i, t - 1} ^ {E S S} + \left(\eta_ {i} ^ {c h a} P _ {i, t} ^ {E S S, c h a} \right. \\ & \quad \left. - P _ {i, t} ^ {E S S, d i s} \Big / \eta_ {i} ^ {d i s}\right) \Delta t / E _ {i} ^ {E S S, \max}, \forall i \in \mathcal {I}, t \in \mathcal {T} \end{array}
$$

$$
S O C _ {i} ^ {E S S, \min} \leqslant S O C _ {i, t} ^ {E S S} \leqslant S O C _ {i} ^ {E S S, \max}, \forall i \in \mathcal {I}, t \in \mathcal {T}\tag{4d}
$$

(4e)

where, for each time slot t, (4a)-(4c) depict the charging and discharging constraints of backup ESS of DCC i, $\cdot \stackrel { \smile } { P _ { i , t } ^ { E S S , c h a } }$ and $P _ { i , t } ^ { \bar { E S } S , \bar { d } i s }$ are the corresponding charging and discharging power, respectively, while $s _ { i , t } ^ { c h a }$ and $s _ { i , t } ^ { d i s }$ denote the charging and discharging state. $P _ { i } ^ { E S S , m a x }$ is the corresponding rated power. (4d) and (4e) present the state of charge (SOC) constraints, $S O C _ { i , t } ^ { E S S }$ is SOC of the ESS of DCC i at time slot t, which is limited within the interval $[ S O C _ { i } ^ { E S S , m i n } ,$ $S O C _ { i } ^ { E S S , m a x } ] . \ E _ { i } ^ { E S S , m a x }$ is rated capacity, δ denotes the selfdischarge rate, while $\eta _ { i } ^ { c h a }$ and $\dot { \eta _ { i } ^ { d i s } }$ are the corresponding charging and discharging eficiencies, respectively. Generally, $s _ { i , t } ^ { c h a }$ and $s _ { i , t } ^ { d i s }$ are binary variables. However, the integration of large-scale binary variables would substantially complicate the resolution of the optimization problem. To this end, a linearized relaxation technique based on the large-M method is introduced in this study. Specifically, the binary variables $s _ { i , t } ^ { c h a }$ and $s _ { i , t } ^ { d i s }$ are slacked to the real variables with values in [0,1]. Meanwhile, the penalty term is incorporated into the objective function to render the optimal $s _ { i , t } ^ { c h a }$ and $s _ { i , t } ^ { d i s }$ converging to 0 or 1. For this study, the penalty term is employed in the form of $M s _ { i , t } ^ { c h a } ( 1 - s _ { i , t } ^ { c h a } )$ , with M being a large number. More details about the objective function can be found in subsections IV-C and IV-D.

Note that diferent from the traditional ESS of power systems, the fundamental role of backup ESS is to ensure the highly reliable power supply of the DCC, resulting in its capacity not being fully dispatched. To guarantee the reliable power supply of DCC, the reliability capacity of backup ESS is introduced, which presents a linear relationship between the reliability capacity for reliable power supply and CPU utilization rate of DCC.

$$
S O C _ {i, t} ^ {E S S, r e l} - S O C _ {i} ^ {E S S, \min} = \rho_ {i} u _ {i, t}, \forall i \in \mathcal {I}, t \in \mathcal {T}\tag{5}
$$

where, $S O C _ { i , t } ^ { E S S , r e l } - S O C _ { i } ^ { E S S , m i n }$ denotes the reliability capacity of backup ESS at time slot $t ,$ and $\rho _ { i }$ is the given coeficient, which meets $0 { \le } \rho _ { i } { \le } 1$

Thus, for DCC i, after considering reliability capacity of backup ESS, the formula (4c) can be revised as

$$
S O C _ {i} ^ {E S S, r e l} \leqslant S O C _ {i, t} ^ {E S S} \leqslant S O C _ {i} ^ {E S S, \max}, \forall i \in \mathcal {I}, t \in \mathcal {T}\tag{6}
$$

3) Spatial Flexibility model: Generally, only the spatial flexibility of delay-sensitive workloads is considered. And for the geographically transferred workloads, it is assumed that local computational resources are employed to handle both local and transferred workloads together, which is in accordance with the current philosophy of dynamic resource sharing to maximize hardware utilization and flexibility. Based on this assumption, the spatial migration of workloads will directly afect the workloads distribution among diferent DCCs, which would be straightforwardly reflected on the power consumption of diferent DCCs through formula (1), similar strategies have also been implemented in prior studies [11], [21]. Besides, in this study, the aforementioned data completeness condition is deemed to be guaranteed when implementing the spatial migration of delay-sensitive workloads. Thus, for delay-sensitive workloads, spatial workloads transfer occurs only among DCCs fulfilling data completeness. Therefore, for DCC i, the spatial flexibility of delay-sensitive workloads can be commonly defined as follows [11], [14]

$$
\Delta \lambda_ {i, t} ^ {D S, s p a} = - \sum_ {j \in \mathcal {I}, j \neq i} \lambda_ {i j, t} ^ {D S, t r a}, \forall i \in \mathcal {I}, t \in \mathcal {T}\tag{7a}
$$

$$
- \lambda_ {j, t} ^ {D S, i n i} \leqslant \lambda_ {i j, t} ^ {D S, t r a} \leqslant \lambda_ {i, t} ^ {D S, i n i}, \forall i, j \in \mathcal {I}, i \neq j, t \in \mathcal {T}\tag{7b}
$$

$$
\lambda_ {i j, t} ^ {D S, t r a} + \lambda_ {j i, t} ^ {D S, t r a} = 0, \forall i, j \in \mathcal {I}, i \neq j, t \in \mathcal {T}\tag{7c}
$$

where, (7a) illustrates the spatial flexibility of delay-sensitive workloads at time slot t, and $\Delta \lambda _ { i , t } ^ { D S , s p a }$ is the dispatchable parts of delay-sensitive workloads of DCC i. (7b) denotes the migrated workloads limits between DCC i to DCC $j , \lambda _ { i j , t } ^ { D S }$ tra is the transferable part of delay-sensitive workloads between DCC i and DCC j at time slot t. Specifically, $\lambda _ { i j , t } ^ { D S , t r a } > 0$ if the workload is migrated from DCC i to DCC j, and vice versa $\lambda _ { i j , t } ^ { D S , t r a } < 0$ . Note that for delay-sensitive workloads, the temporal flexibility is not considered for ensuring QoS, thus we have $\Delta \lambda _ { i . t } ^ { D S } = \dot { \Delta } \lambda _ { i . t } ^ { D S , s p a }$

4) Spatial-temporal coupling flexibility model: Note that in this study, diferent from the existing research [11], [21], the spatial flexibility of delay-tolerant workloads is also investigated. Specifically, compared with delay-sensitive workloads, the significant distinction is in the consideration of data transfer delay among diferent DCCs and the spatial-temporal coupling of dispatching delay-tolerant workloads. Therefore, the data-constrained spatial flexibility of delay-tolerant workloads can be defined as follows.

$$
\begin{array}{l} \Delta \lambda_ {i, t + \tau^ {\prime} _ {j i, t}} ^ {D T, s p a} = \sum_ {j \in \mathcal {I}, j \neq i} \lambda_ {j i, t} ^ {D T, t r a} \\ - \sum_ {j \in \mathcal {I}, j \neq i} \lambda_ {i j, t + \tau^ {\prime} _ {j i, t}} ^ {D T, t r a}, \forall i \in \mathcal {I}, t + \tau_ {j i, t} ^ {\prime} \in \mathcal {T} \end{array}\tag{8a}
$$

$$
\tau_ {j i, t} = \frac {S _ {j , t}}{b _ {j i , t} \Delta t}, \forall i, j \in \mathcal {I}, i \neq j, t \in \mathcal {T}\tag{8b}
$$

$$
\tau_ {j i, t} ^ {\prime} = \left\lceil \frac {\tau_ {j i , t}}{\Delta t} \right\rceil , \forall i, j \in \mathcal {I}, i \neq j, t \in \mathcal {T}\tag{8c}
$$

$$
0 \leqslant \tau_ {j i, t} ^ {\prime} \leqslant D _ {j}, \forall i, j \in \mathcal {I}, i \neq j, t \in \mathcal {T}\tag{8d}
$$

$$
0 \leqslant b _ {j i, t} \leqslant B _ {j i} ^ {\max}, \forall i, j \in \mathcal {I}, i \neq j, t \in \mathcal {T}\tag{8e}
$$

$$
- \lambda_ {i, t} ^ {D T, i n i} \leqslant \lambda_ {j i, t} ^ {D T, t r a} \leqslant \lambda_ {j, t} ^ {D T, i n i}, \forall i, j \in \mathcal {I}, i \neq j, t \in \mathcal {T}
$$

$$
- \lambda_ {j, t + \tau^ {\prime} _ {j i, t}} ^ {D T, i n i} \leqslant \lambda_ {i j, t + \tau^ {\prime} _ {j i, t}} ^ {D T, t r a}\tag{8f}
$$

$$
\leqslant \lambda_ {i, t + \tau_ {j i, t} ^ {\prime}} ^ {D T, i n i}, \forall i, j \in \mathcal {I}, i \neq j, t + \tau_ {j i, t} ^ {\prime} \in \mathcal {T}\tag{8g}
$$

$$
\lambda_ {i j, t} ^ {D T, t r a} + \lambda_ {j i, t} ^ {D T, t r a} = 0, \forall i, j \in \mathcal {I}, i \neq j, t \in \mathcal {T}\tag{8h}
$$

$$
\lambda_ {i j, t + \tau_ {j i, t} ^ {\prime}} ^ {D T, t r a} + \lambda_ {j i, t + \tau_ {j i, t} ^ {\prime}} ^ {D T, t r a} = 0, \forall i, j \in \mathcal {I}, i \neq j, t + \tau_ {j i, t} ^ {\prime} \in \mathcal {T}\tag{8i}
$$

where, (8a) depicts the spatial flexibility of delay-tolerant workloads at time slot $t + \tau _ { j i , t } ^ { \prime } .$ , which includes the workloads transferred into DCC i with data transmission latency and the workloads transferred from DCC i to other DCCs. Specifically, $\lambda _ { j i , t } ^ { D T , t r a }$ denotes the transfer-in part of delay-tolerant workloads from DCC j to DCC i at time slot $t ,$ and $\lambda _ { i j , t + \tau _ { i i } ^ { \prime } } ^ { D T , t r a }$ is the transfer-out part of delay-tolerant workloads from DCC i to DCC j at time slot t. (8b)-(8d) denote the data transmission latency constraints, $S _ { j , t }$ is the required data size for delaytolerant workloads of DCC $j$ at time slot $t , \ \tau _ { j i , t }$ denotes the data transmission latency. It is clear from (8b) that $\tau _ { j i , t }$ is a continuous value, which is mismatched with the discrete time scales of power system operation. Thus, the ceiling operation is adopted in this study for simplicity, and $\lceil \tau _ { j i , t } / \bar { \Delta t } \rceil$ denotes the smallest integer greater than $\tau _ { j i , t } / \Delta t$ (8e) denotes the network bandwidth limit, $b _ { j i , t }$ is the bandwidth for transferring required data from DCC j to DCC i at time slot t. $B _ { j i } ^ { m a x }$ is the maximum available bandwidth for data transfer between DCC j to DCC i. (8f) denotes the transferred workloads limits between DCC i to DCC j. (8g)-(8i) denote the transferred workloads limits between DCC i to DCC j. Note that in this study, similar to the existing research [32], [33], the data integrity is assumed to be ensured during cross-regional scheduling, i.e., the data wrong or data losses is excluded.

5) QoS constraint: For DCCs, the QoS is mainly determined by the time delay, which means that the workloads must be processed within the maximum tolerant delay [14]. Oriented towards power system operation, in this study, the extended spatial-temporal flexibility of workloads scheduling includes two aspects of time scales, i.e., the time scale greater than ∆t (e.g., the temporal flexibility and the spatial-temporal coupling flexibility of the delay-tolerant workloads) and the time scale lower than ∆t (e.g., the spatial flexibility of the delay-sensitive workloads). For the former, the time delay limits can be described by the formulas (3) and (8d). For the latter, the time delay mainly contains queuing waiting time and the processing time of cross-regional DCCs workloads.

Specifically, the queuing waiting time can be calculated based on queuing theory [14], [34]. Therefore, the QoS constraint is introduced as the mandatory constraint and the total time delay constraint can be depicted as follows [15], [21], [35]

$$
\frac {1}{X _ {i , t} ^ {o n} \mu_ {i} - \lambda_ {i , t}} + \frac {1}{\mu_ {i}} \leqslant T D _ {i} ^ {\max}, \forall i \in \mathcal {I}, t \in \mathcal {T}\tag{9}
$$

where $T D _ { i } ^ { m a x }$ denotes the maximum tolerant delay of DCC i.

## IV. RISK-CONSTRAINED DISPATCHABLE CAPACITY EVALUATION OF CROSS-REGIONAL DCCS

## A. Dispatchable Capacity Description

From power system operation perspective, for the given time slot t, the dispatchable capacity of DCC i can be defined as

$$
F _ {i, t} = P _ {i, t} ^ {p r o} - P _ {i, t} ^ {r e f}, \forall i \in \mathcal {I}, t \in \mathcal {T}\tag{10}
$$

where $F _ { i , t }$ denotes the dispatchable capacity of DCC i at time slot t, which is calculated by the diference between $P _ { i , t } ^ { p r c }$ and $P _ { i , t } ^ { r e f }$ . Specifically, $P _ { i , t } ^ { p r o }$ is the purchased power that DCC i imports from power system during dispatchable capacity provision period, $P _ { i . t } ^ { r e f }$ indicates the reference of purchased power that the DCC i in normal operation. Moreover, it can be drawn from (10) that the value of $F _ { i , t }$ can be positive or negative, i.e., $F _ { i , t } > 0$ indicates that the DCC i provides upward dispatchable capacity, and vice versa for downward dispatchable capacity. For visualization purpose, (10) can be further transformed as

$$
F _ {i, t} ^ {u p} = \left\{ \begin{array}{l l} P _ {i, t} ^ {p r o} - P _ {i, t} ^ {r e f} & P _ {i, t} ^ {p r o} - P _ {i, t} ^ {r e f} > 0 \\ 0 & o t h e r s \end{array} \right.\tag{11a}
$$

$$
F _ {i, t} ^ {d o w n} = \left\{ \begin{array}{l l} P _ {i, t} ^ {r e f} - P _ {i, t} ^ {p r o} & P _ {i, t} ^ {p r o} - P _ {i, t} ^ {r e f} <   0 \\ 0 & o t h e r s \end{array} \right.\tag{11b}
$$

where, $\boldsymbol { F } _ { i , t } ^ { u p }$ and $F _ { i , t } ^ { d o w n }$ are the upward and downward dispatchable capacity of DCC i at time slot t, respectively.

Therefore, the above definition of dispatchable capacity can be further extended from both spatial and temporal dimensions. For cross-regional DCCs with I DCCs, the aggregated dispatchable capacity can be expressed by

$$
F _ {a g g, t} ^ {u p} = \sum_ {i \in \mathcal {I}} F _ {i, t} ^ {u p}, \forall t \in \mathcal {T}\tag{12a}
$$

$$
F _ {a g g, t} ^ {d o w n} = \sum_ {i \in \mathcal {I}} F _ {i, t} ^ {d o w n}, \forall t \in \mathcal {T}\tag{12b}
$$

For the operation cycle with T time slots, the total dispatchable capacity DCC i can be calculated by

$$
F _ {i} ^ {u p} = \sum_ {t \in \mathcal {T}} F _ {i, t} ^ {u p}, \forall i \in \mathcal {I}\tag{13a}
$$

$$
F _ {i} ^ {d o w n} = \sum_ {t \in \mathcal {T}} F _ {i, t} ^ {d o w n}, \forall i \in \mathcal {I}\tag{13b}
$$

## B. Qualification of QoS Violation Risk

In this study, the initial workloads $( \mathbf { e . g . } , \lambda _ { i , t } ^ { D S , i n i }$ and $\lambda _ { i , t } ^ { D T , i n i }$ in formulas (2)) are modeled with the predicted values. However, since the inherent uncertainty of the workloads of DCCs, the dispatchable capacity evaluation with predicted data cannot account for the actual variable computation requirements, rendering the DCCs operation at risk. Specifically, when the actual workloads are higher than the predicted values, there will be a portion of workloads whose computation requirements cannot be satisfied, thereby leading to QoS violation risk. Compared to other existing uncertainty modeling methods (e.g., robust optimization method, stochastic programming approach), the CVaR-based QoS violation risk model allows for the qualification of the expected loss in the tail end of the loss distribution, the more eficient numerical solution, and the clear expected loss information for decision-makers. Therefore, in this paper, the CVaR is employed for the QoS guarantee considering the uncertainty of the workloads. For clarity, formula (9) with the uncertainty of the initial workloads can be expressed in the following generalized form.

$$
\begin{array}{l} H (x, y) = \mu_ {i} + (1 - \mu_ {i} T D _ {i} ^ {\max}) (X _ {i, t} ^ {o n} \mu_ {i} - \tilde {\lambda} _ {i, t}) \\ \leqslant 0, \forall i \in \mathcal {I}, t \in \mathcal {T} \\ \tilde {\lambda} _ {i, t} = \lambda_ {i, t} ^ {D S, i n i} + \Delta \lambda_ {i, t} ^ {D S} + e _ {i, t} ^ {D S, i n i} \\ \quad + \lambda_ {i, t} ^ {D T, i n i} + \Delta \lambda_ {i, t} ^ {D T} + e _ {i, t} ^ {D T, i n i}, \forall i \in \mathcal {I}, t \in \mathcal {T} \end{array} \tag {1}\tag{14a}
$$

(14b)

where, $\tilde { \lambda _ { i , t } }$ is the total workloads of DCC i at time slot t considering the uncertainty of the initial predicted workloads. $e _ { i , t } ^ { D S , i n i }$ and $e _ { i , t } ^ { D T , i n i }$ denote the prediction errors of $\lambda _ { i , t } ^ { D S , i n i }$ and $\lambda _ { i , t } ^ { \overset { * } { D } T , i n i }$ , respectively. $H ( x , y )$ is defined as the risk loss function, $\mathbf { \Phi } _ { X } ^ { \prime * } = \{ X _ { i , t } ^ { o n } , \mathbf { \Phi } \Delta \lambda _ { i , t } ^ { D S } , \mathbf { \Phi } \Delta \lambda _ { i , t } ^ { D T } \} , y = e _ { i , t } ^ { D S , i n i } + e _ { i , t } ^ { D T , i n i }$

Denote the probability density function (PDF) of the random variable y as $p ( y )$ , then the probability that $H ( x , y )$ in Eq. (14) not exceed the given threshold α is

$$
\psi (x, \alpha) = \int_ {H (x, y) \leqslant \alpha} p (y) d y\tag{15}
$$

For a given confidence level $\theta { \in } ( 0 , 1 )$ , the corresponding value at risk (VaR)and CVaR can be calculated as follows

$$
F _ {V a R _ {\theta}} = \min \left\{\alpha \in R | \psi (x, \alpha) \geqslant \theta \right\}\tag{16a}
$$

$$
F _ {C V a R _ {\theta}} = \frac {1}{1 - \theta} \int_ {H (x, y) \geqslant F _ {V a R _ {\theta}}} p (y) H (x, y) d y\tag{16b}
$$

It is clear from (15) and (16) that $F _ { V a R _ { \theta } }$ minimizes $H ( x , y )$ over the scenarios while $F _ { C V a R _ { \theta } }$ is the expected mean value of the risk loss function where the H(x, y) is greater than $F _ { V a R _ { \theta } }$ at the confidence level θ. Moreover, it is dificult to compute the $F _ { C V a R _ { \theta } }$ because of the existence of $F _ { V a R _ { 6 } }$ in (16b). Therefore, an auxiliary function is introduced and defined as follows [36], [37]

$$
f _ {\theta} = \alpha + \frac {1}{1 - \theta} \int_ {y \in R} p (y) [ H (x, y) - \alpha ] ^ {+} d y\tag{17}
$$

where the indicator $\left[ H ( x , y ) - \alpha \right] ^ { + } = \mathrm { m a x } \left\{ H ( x , y ) - \alpha , 0 \right\}$ Moreover, $F _ { C V a R _ { \theta } }$ can be obtained by minimizing the auxiliary function $f _ { \theta } ,$ that is

$$
\min _ {x, y} F _ {C V a R _ {\theta}} = \min _ {x, y, \alpha} f _ {\theta}\tag{18}
$$

![](images/895a2de4bc563f6aec29cd845ce2570a1a64b4de1fe104a621057888b1a37385.jpg)  
Fig. 4. Schematic diagram of workloads execution.

Since the complexity of integral calculation in (17), the sampling-based discretization approximation is adopted and (17) can be rewritten as

$$
f _ {\theta} = \alpha + \frac {1}{(1 - \theta) L} \sum_ {l = 1} ^ {L} \left[ H (x, y _ {l}) - \alpha \right] ^ {+}\tag{19}
$$

where L is the sampling number of the probability distribution of random variable y.

Further, for easier computation of $\left[ H ( x , y _ { l } ) - \alpha \right] ^ { + }$ , (19) can be reformulated as (20) through introducing auxiliary variable z<sub>l</sub>

$$
f _ {\theta} = \alpha + \frac {1}{(1 - \theta) L} \sum_ {l = 1} ^ {L} z _ {l}\tag{20a}
$$

$$
z _ {l} \geqslant H (x, y _ {l}) - \alpha\tag{20b}
$$

$$
z _ {l} \geqslant 0\tag{20c}
$$

Thus, the risk constraint associated with the QoS guarantee can be defined by restricting $F _ { C V a R _ { \theta } }$ to be bounded by the maximum tolerable limit as follows

$$
\left\{ \begin{array}{l} \alpha + \frac {1}{(1 - \theta) L} \sum_ {l = 1} ^ {L} z _ {l} \leqslant \psi \\ z _ {l} \geqslant H (x, y _ {l}) - \alpha \\ z _ {l} \geqslant 0 \end{array} \right.\tag{21}
$$

where $\psi$ is a given parameter, which can be set appropriately according to the purpose of risk management.

## C. Dispatchable Capacity Evaluation With CVaR

The maximum upward and downward dispatchable capacity of DCC i for T time slots can be formulated as the following maximization problem with CVaR-based risk constraints. Note that the upward and downward dispatchable capacity boundaries for each DCC are derived separately rather than simultaneously. Specifically, for any DCC i, the maximization problem (22a) is solved to obtain the upward dispatchable capacity boundary, while (22b) to get the downward boundary. These subproblems are solved independently, which enables each boundary to explore its full theoretical potential with the extended spatial-temporal flexibility models defined in subsection III-C. Besides, the penalty term based on the large-M method is introduced to render the optimal $s _ { i , t } ^ { c h a }$ and $s _ { i , t } ^ { d i s }$ converging to 0 or 1, as follows.

$$
\left\{ \begin{array}{l l} \max & \sum_ {t \in \mathcal {T}} \big (F _ {i, t} ^ {u p} - M s _ {i, t} ^ {c h a} (1 - s _ {i, t} ^ {c h a}) \big), \forall i \in \mathcal {I} \\ s. t. & (1) - (9), (2 0) - (2 1) \end{array} \right.\tag{22a}
$$

![](images/dfe21b966b41134561c7e7176bafa14b9c78fec5b1dd7e02c1ca1aeefa0b7ed0.jpg)  
Fig. 5. The simplified urban computing power network with 3 DCCs. (a) Geographical schematic diagram, (b) Equivalent topology of the test system.

$$
\left\{ \begin{array}{l l} \max & \sum_ {t \in \mathcal {T}} \big (F _ {i, t} ^ {\text { down }} - M s _ {i, t} ^ {\text { cha }} (1 - s _ {i, t} ^ {\text { cha }}) \big), \forall i \in \mathcal {I} \\ s. t. & (1) - (9), (2 0) - (2 1) \end{array} \right.\tag{22b}
$$

Similarly, for cross-regional DCCs with I DCCs, the aggregated upward and downward dispatchable capacity evaluation model can be expressed as

$$
\left\{ \begin{array}{l} \max \sum_ {t \in \mathcal {T}} F _ {a g g, t} ^ {u p} - \sum_ {t \in \mathcal {T}} \sum_ {i \in \mathcal {I}} M s _ {i, t} ^ {c h a} (1 - s _ {i, t} ^ {c h a}) \\ s. t. (1) - (9), (2 0) - (2 1) \end{array} \right.\tag{23a}
$$

$$
\left\{ \begin{array}{l} \max \sum_ {t \in \mathcal {T}} F _ {a g g, t} ^ {d o w n} - \sum_ {t \in \mathcal {T}} \sum_ {i \in \mathcal {I}} M s _ {i, t} ^ {c h a} (1 - s _ {i, t} ^ {c h a}) \\ s. t. (1) - (9), (2 0) - (2 1) \end{array} \right.\tag{23b}
$$

## D. Benchmark Models

As shown in eq. 10, $P _ { i , t } ^ { r e f }$ serves as the benchmark for evaluating the dispatchable capacity of DCCs. Thus, the selection of $P _ { i , t } ^ { \check { r } \check { e } f }$ is a preliminary for dispatchable capacity evaluation. In this study, according to [13] and [38], the cost minimization model is established to obtain $P _ { i , t } ^ { r e f }$ , as follows

$$
\left\{ \begin{array}{l} P _ {i, t} ^ {r e f} = \arg \min \sum_ {t \in \mathcal {T}} \left(g _ {i, t} P _ {i, t} ^ {b u y} + M s _ {i, t} ^ {c h a} (1 - s _ {i, t} ^ {c h a})\right) \\ \text {   s.t.   } (1) - (9), (2 0) - (2 1) \\ P _ {i, t} ^ {b u y} = P _ {i, t} ^ {D C} + P _ {i, t} ^ {E S S}, \forall i \in \mathcal {I}, t \in \mathcal {T} \end{array} \right.\tag{24}
$$

where $g _ { i , t }$ and $P _ { i , t } ^ { b u y }$ denote the electricity price and the purchased power from power system for DCC i at time slot $t ,$ respectively.

Note that the above dispatchable capacity evaluation method is suitable for a variety of scenarios. Regarding the time scale of dispatchable capacity, both single-timescale and multitimescale can be accommodated through modification of the objective function in (22). Regarding the subject of the evaluation, both single DCC and cross-regional DCCs can be achieved by altering the objective function in (23). These capabilities highlight the adaptability of the proposed model in addressing the complexities of the dispatchable capacity evaluation of cross-regional DCCs.

TABLE I  
PARAMETERS IN SIMULATION

<table><tr><td>Parameters</td><td>Value</td><td>Parameters</td><td>Value</td></tr><tr><td> $\kappa_i$ </td><td>1.1</td><td> $\theta$ </td><td>0.95</td></tr><tr><td> $P_{i}^{idle}/P_{i}^{peak}(W)$ </td><td>200/500</td><td> $SOC_{i}^{max}/SOC_{i}^{min}$ </td><td>0.9/0.1</td></tr><tr><td> $\mu_i (requests/s)$ </td><td>50</td><td> $\Delta t$ </td><td>1</td></tr><tr><td> $u_{i}^{max}$ </td><td>0.9</td><td>T</td><td>24</td></tr><tr><td> $D_i (h)$ </td><td>6</td><td> $TD_{i}^{max}(ms)$ </td><td>300</td></tr></table>

## V. NUMERICAL ANALYSIS

## A. Basic Data

To verify the efectiveness of the dispatchable capacity evaluation method for cross-regional DCCs toward power system operation, the numerical simulation is implemented on a simplified urban computing power network in China, consisting of 3 DCCs and 3 communication links in diferent regions (as shown in Fig. 5(a)). The equivalent topology of the test system is shown in Fig. 5(b), where the nodes of the graph denote the DCCs while the edges indicate the communication links. Without loss of generality, we set the operation period to be one day, and we divide one day into $T = 2 4$ time slots, where each time slot is one hour. Moreover, these DCCs possess server capacities of 100,000, 80,000, and 60,000, respectively, with PUE values of 1.2, 1.3, and 1.5 [11], [28]. Besides, each server has an estimated peak power of 500 W and an idle power of 200 W. In this case, the peak power of all servers in three DCCs are around 50 MW, 40 MW and 30 MW, respectively, and the electricity storage with the capacities of 10 MW/20 MWh, 8 MW/16 MWh and 6 MW/12 MWh are considered. For simplicity, 50% of the workloads in each DCC are assumed to be delay-sensitive workloads and the other 50% are delay-tolerant workloads [13]. For delay-sensitive workloads, the maximum allowable delay is set to be 300 ms [39]. Similarly, we assume a homogenous configuration for the delay-tolerant workloads, featuring a delay time D of 6 h in this study. Since the diversification characteristic of workloads, the required data size for diferent workloads varies dramatically, which may vary from megabytes (MB) to gigabytes (GB) or terabytes (even petabytes) of data while workflow implementation [40]. To facilitate the calculation, the required data size for workflow implementation is constrained with a range of [10 MB, 1 GB]. The specific parameters are shown in TABLE I. Note that the PDF of the prediction error of the initial workloads is assumed to be known, which follows the Gaussian distribution (in line with the findings of existing literatures [21], [41]) and the confidence level θ is set as 0.95 in all experiments of this subsection. All of numerical tests were conducted on a laptop with an Intel(R) Core (TM) i7-4790 CPU at 3.60 GHz and 8 GB RAM and the optimal problems were solved using MATLAB software (ver. R2018b).

## B. Numerical Results and Analysis

For further validation of the proposed method, the six comparative schemes were purposefully structured for two considerations, i.e., to validate the contributions of this study, and to compare with existing methods. Specifically, three com parative analyses are carried out from the following aspects.

![](images/0d8c67117a327a2fbf225dff03bd52dfd8c7c764aeaf3d6fd8a00ed441c5a033.jpg)  
(a)

![](images/1822ac3e1a27c632d21c008ca0982d5482854487323c71d357ade31542d9af8e.jpg)

![](images/2887d24341926778edc110871043291184ae981f7e852b821728beec6a893cca.jpg)  
Fig. 6. Dispatchable capacity results of cross-regional DCCs under diferent schemes. (a) DCC 1, (b) DCC 2, (c) DCC 3.

1) Verification of the extended spatial-temporal flexibility on dispatchable capacity: To demonstrate the impact of the considered extended spatial-temporal flexibility on the dispatchable capacity of cross-regional DCCs, four schemes are designed for comparison.

Scheme 1: Only the spatial flexibility is considered.

Scheme 2: Only the temporal flexibility is considered.

Scheme 3: Both the spatial flexibility and temporal flexibility are considered, but the spatial-temporal decoupling idea is employed (such as [11] and [13]), i.e., the spatial flexibility of delay-sensitive workloads and the temporal flexibility of delay-tolerant workloads are considered, while the temporal flexibility of delay-tolerant workloads is not considered.

Scheme 4: The extended spatial-temporal flexibility is considered, i.e., both the spatial flexibility of delay-sensitive workloads and the spatial-temporal flexibility of delay-tolerant workloads are considered.

The optimal results of the dispatchable capacity under diferent schemes are shown in Fig. 6. Take DCC 1 as an example, it can be clearly seen that the dispatchable capacity boundaries under diferent schemes vary significantly. Specifically, by comparing Scheme 3 with Schemes 1 and 2, we can derive that the consideration of both temporal and spatial flexibility yields a larger dispatchable capacity for DCC 1 than only one of them. This is because incorporating additional flexibility resources could directly enhance the dispatchable capacity boundaries of DCCs in both upward and downward directions. Moreover, From the comparison of Scheme 3 and 4, it can be drawn that the extended spatial-temporal flexibility can significantly improve the dispatchable capacity boundary of DCC 1, thus verifying that the considered extended spatialtemporal flexibility is capable of improving the dispatchable capacity of DCCs.

![](images/6637b8c5c87e4e863eccb4d85e0affb0564a3d2243e26919629a3c9cd817620d.jpg)  
(a)

![](images/0f7f87021550df35456adc78b9de86e82926de5da9d81c21b5a57bc687c441c2.jpg)

Fig. 7. Results of spatial-temporal flexibility of DCC 1 at time slot 6. (a) Optimal results of workloads, (b) Optimal results of backup ESS of DCC 1.  
![](images/59adb21226bdf1dc6cc5f9b680702a846b6438db64b98908f523e645bd76299c.jpg)  
Fig. 8. Dispatchable capacity results of cross-regional DCCs with impact of data transmission constraints.

Further, to illustrate the correlation between the dispatchable capacity of DCCs and the spatial-temporal flexibility clearly, taking the maximum upward dispatchable capacity of DCC 1 at time slot 6 as the optimization objective, the detailed spatialtemporal optimization results are obtained as shown in Fig. 7. It can be concluded that to maximize the upward dispatchable capacity of DCC 1 at time slot 6, the workloads of DCC 1 at this time slot is significantly increased (as shown in Fig. 7(a)), while its backup ESS is charged at maximum power (as shown in Fig. 7(b)). Specifically, the ability to increase workloads for DCC 1 at time slot 6 is facilitated not only by the spatial workload migration (e.g., the workloads moved in from DCC 2 and DCC 3 at time slot 6) and temporal workload migration (e.g., the workloads of DCC 1 moved in at time slots 4 and 5), but also by the spatial-temporal workload migration (e.g., the workloads moved in from DCC 2 at time slot 5).

2) Efectiveness analysis of data transmission constraints: To verify the efectiveness of data transmission constraints, a comparative scheme with existing method is designed, i.e., Scheme 5: The extended spatial-temporal flexibility is considered, but the data transmission delay constraints while implementing trafic scheduling is not included (such as [1] and [6]), and the optimized results of DCC 1 are shown in Fig. 8. It can be clearly derived that ignoring the data transmission constraint leads to a significant overestimation of the dispatchable capacity of DCC. Specifically, when the data transmission constraint is not considered (i.e., Scheme 5), the upward dispatchable capacity of DCC is increased by a maximum of 16.94%, and the downward dispatchable capacity is increased by a maximum of 21.88% compared to Scheme 4. Hence, it is not hard to draw that the data transmission constraints considered in this study are crucial for the dispatchable capacity of DCC, and ignoring the data transmission constraints would straightforwardly overestimate the dispatchable capacity.

![](images/431f5865ee496ed08d3d46c528c3095b742ae8a339723d2cca4882e2adca2ae8.jpg)  
Fig. 9. Dispatchable capacity results of cross-regional DCCs with the impact of risk-constrained QoS requirement.

3) Efectiveness analysis of the risk-constrained QoS requirement: To evaluate the impact of the risk-constrained QoS requirement on dispatchable capacity, the comparative scheme is also designed, i.e., Scheme 6: The extended spatial temporal flexibility is considered, but the QoS violation risk constraints (i.e., (21)) is not included. Note that the aforementioned five Schemes incorporated risk QoS violation risk constraints, Scheme 6 is capable of validating the impact of workloads uncertainty through comparison with Scheme 4. The optimized results of DCC 1 are shown in Fig. 9. It can be observed that when the QoS violation risk constraints are not included, the dispatchable capacity boundaries of DCC 1 become larger, i.e., the upward dispatchable capacity boundary is higher and the downward dispatchable boundary is lower. This conclusion is similar to the aforementioned situation on whether or not to take into account the data transmission constraints, thus demonstrating the validity of the considered risk constraints.

## C. Sensitivity Analysis

1) Impact of communication bandwidth, data size and time delay: To investigate the influence of diferent communication bandwidth, data size and time delay on the dispatchable capacity results, the impact of these parameters is examined here by considering diferent change ratios of bandwidth, data size and maximum tolerant delay. Specifically, we take the parameters shown in Table I as the benchmark and set the change ratio of bandwidth with respect to the benchmark varying between 0.5 and 3, change ratio of data size varying between 1 and 100, and maximum tolerant delay varying from

![](images/b4c6c112eb54a04ab74329c1f67ea3083b9cb47c09d0d8d9eb5207547c870bc7.jpg)

![](images/6db18e8a08c7a7dcf07c7e8f856018f794587b4ac433a64d999656fad6c40736.jpg)

Fig. 10. Impact analysis of communication bandwidth, data size and time delay. (a) Impact of communication bandwidth and data size, (b) Impact of communication bandwidth and time delay.  
![](images/16c4167f773fb6772c4f0fe27296cd222c60efdf6dfbfda1317b45aef275295c.jpg)  
Fig. 11. Impact analysis of backup ESS capacity.

2 hours and 12 hours, thus yielding the results of the upward dispatchable boundary of DCC 1 at time slot 6 shown in Fig. 10. It can be observed that the reduction of data size and the increase of both bandwidth and maximum tolerant delay can directly enhance the dispatchable capacity. This can be interpreted based on the definition of extended spatialtemporal flexibility for workloads (i.e., Eqs. (8)). Specifically, the data size required for spatially scheduling delay-tolerant workloads directly determines the data transmission delay (as defined by Eq. (8b)), leading to the counterintuitive outcome that larger data size yields smaller dispatchable capacity. In contrast, regarding communication bandwidth and maximum tolerant delay, (8d) and (8e) demonstrate that they exhibit a positive correlation with the dispatchable capacity of DCCs. Therefore, it is clear that the data size is a critical factor that determines the dispatchable capacity of DCCs. Besides, it can be drawn from Fig. 10(b) that a 50% increase in communication bandwidth would result straightforwardly in a 1% increase in the upward dispatchable capacity, which demonstrates that communication technological advances play a positive role in improving the dispatchable capacity of DCCs.

2) Impact of backup ESS capacity: The backup ESS capacity on the dispatchable capacity of DCCs is conducted through setting the change ratio with respect to the benchmark in the range of 0.4 to 1.6, and taking DCC 1 at time slot 6 as an example, Fig. 11 illustrates the optimized results of the upward and downward dispatchable boundaries under diferent change ratio. As the capacity of the backup ESS increases, the upward and downward dispatchable capacities of DCC 1 exhibit a corresponding increase. This efect stems primarily from the flexibility definition of the backup ESS of crossregional DCCs (i.e., (4)-(6)), which explicitly constrains the dispatchable capacity by backup ESS capacity (i.e., $P _ { i } ^ { E S S }$ <sub>,</sub>max and $E _ { i } ^ { E S S , m a x } )$ . Consequently, augmenting the ESS capacity directly elevates the dispatchable capacity of the cross-regional

![](images/b8971809c2ad55affead0f6cd757938f7c0d0dfd3aac1435838ba28afd4a5ecb.jpg)

Fig. 12. The extended testing system with 10 DCCs. (a) Geographical schematic diagram, (b) Equivalent topology of the test system.  
![](images/c14ca89755b14621a3faff2180b152aef0869563cd3bfd1e96c107177c7f6a70.jpg)  
Fig. 13. Dispatchable capacity results of DCC 1 in extended testing system.

DCCs. Specifically, a 20% increase in ESS capacity would contribute to a proximate 1.05% increase in upward dispatchable capacity. Consequently, it can be concluded that it is another efective way to enhance the dispatchable capacity of DCC by increasing the capacity of backup ESS. Nevertheless, the capacity configuration of backup ESS for DCCs depends on the investment cost, the utilization rate of new energy, etc., which is a task that should be further investigated.

## D. Scalability Test

In this study, the proposed formulation for the dispatchable capacity evaluation is the convex quadratic programming problem with a quadratic objective function and linear constraints, which generally exhibits a polynomial-time computational complexity [42]. To show the scalability of the proposed method, the modified computing power network with 10 DCCs and 16 communication links (which is simplified from the typical DCCs of the “East Data, West Calculation” project in China) is used as the extended test system (as shown in Fig. 11). And the illustrative dispatchable capacity result (Taking DCC 1 in extended testing system as an example) is shown in Fig. 12. From computation performance perspective, the average computation time of the proposed method is 18.47s in the testing system with 3 DCCs and 64.63s in the testing system with 10 DCCs, both of which are within the minute level and fully enough for the power system operation. This indicates that the proposed dispatchable capacity evaluation method of cross-regional DCCs possesses well scalability and is compatible for power system operation requirements.

## VI. CONCLUSION

In this paper, a dispatchable capacity evaluation method of cross-regional DCCs with extended spatial-temporal flexibility and risk is proposed for power system operation, and through comprehensive numerical case studies, we can draw that:

1) Compared with the existing spatial-temporal decoupling idea, the proposed extended spatial-temporal flexibility model can significantly improve the dispatchable capacity boundaries of cross-regional DCCs, which is suitable for power system operation.

2) The proposed risk-constrained dispatchable capacity evaluation of cross-regional DCCs is applicable for the uncertain workloads. Moreover, the consideration of data transmission constraints is crucial for the dispatchable capacity evaluation, which avoids the overestimation of dispatchable capacity of cross-regional DCCs.

3) From power system operation perspective, we draw that there are significant impacts of bandwidth, data size, maximum tolerant delay and backup ESS capacity on the dispatchable capacity of cross-regional DCCs. Besides, the proposed evaluation method shows favourable scalability for larger systems, which is applicable to other similar scenarios.

Note that this study focuses on dispatchable capacity from a technical perspective. For cross-regional DCCs operators, however, technical dispatchable potential alone is insufficient to characterize practical dispatchability, economic incentives, operational costs, and communication network conditions (e.g., data incompleteness, network congestion, network failures) also exert significant influence and thus require further analysis. Additionally, the proposed evaluation method, although computationally tractable, adopts a static formulation, which precludes capturing the dynamic characteristics (e.g., the time-coupled, state-dependent nature of real dispatchability) inherent in practical applications. Thus, the dynamic decision-making processes inherent in practical application will be incorporated into future dispatchable capacity evaluation. Furthermore, given that workloads (particularly artificial intelligence workloads) exhibit distinct timescale response characteristics, future research will examine multitimescale collaborative dispatchable capacity evaluation.

## REFERENCES

[1] M. Wang, J. Guo, S. Ma, X. Zhang, T. Wang, and K. Luo, “A novel decentralized frequency regulation method of renewable energy stations based on minimum reserve capacity for renewable energydominated power systems,” IEEE Trans. Power Syst., vol. 39, no. 2, pp. 3701–3714, Mar. 2024.

[2] Q. Hou, E. Du, N. Zhang, and C. Kang, “Impact of high renewable penetration on the power system operation mode: A data-driven approach,” IEEE Trans. Power Syst., vol. 35, no. 1, pp. 731–741, Jan. 2020.

[3] X. Xu et al., “Evaluating multitimescale response capability of EV aggregator considering users’ willingness,” IEEE Trans. Ind. Appl., vol. 57, no. 4, pp. 3366–3376, Jul. 2021.

[4] C. Li, Z. Yan, Y. Yao, Y. Deng, C. Shao, and Q. Zhang, “Coordinated low-carbon dispatching on source-demand side for integrated electricitygas system based on integrated demand response exchange,” IEEE Trans. Power Syst., vol. 39, no. 1, pp. 1287–1303, Jan. 2024.

[5] J. Han, Y. Fang, E. Du, P. Yong, N. Zhang, and N. Liu, “Eliminating distribution network congestion based on spatial–temporal migration of multiple base stations,” IEEE Trans. Smart Grid, vol. 15, no. 6, pp. 5638–5652, Nov. 2024.

[6] Z. Wu, L. Chen, J. Wang, M. Zhou, G. Li, and Q. Xia, “Incentivizing the spatiotemporal flexibility of data centers toward power system coordination,” IEEE Trans. Netw. Sci. Eng., vol. 10, no. 3, pp. 1766–1778, May 2023.

[7] IEA. (2024). Electricity 2024. [Online]. Available: https://www.iea.org/ reports/electricity-2024

[8] O. Han, T. Ding, C. Mu, Y. Huang, X. Zhang, and Z. Ma, “Multitime scale optimal dispatch for the wind power integrated system with demand response of data centers based on neural network-based model predictive control,” IEEE Trans. Ind. Appl., vol. 59, no. 6, pp. 7238–7249, Nov. 2023.

[9] J. Su, Y. Dong, and J. Zhao, “Research of the approach to consuming renewable energy across multiple data centers in the context of ‘east data, west calculation,”’ High Voltage Eng., vol. 50, no. 1, pp. 55–64, 2024.

[10] Z. Yang, A. Trivedi, M. Ni, H. Liu, and D. Srinivasan, “Distribution locational marginal pricing based equilibrium optimization strategy for data center park with spatial–temporal demand-side resources,” J. Modern Power Syst. Clean Energy, vol. 11, no. 4, pp. 1959–1970, 2023.

[11] Y. Cao, F. Cao, Y. Wang, J. Wang, L. Wu, and Z. Ding, “Managing data center cluster as non-wire alternative: A case in balancing market,” Appl. Energy, vol. 360, Apr. 2024, Art. no. 122769.

[12] G. Zhang, S. Zhang, W. Zhang, Z. Shen, and L. Wang, “Distributed energy management for multiple data centers with renewable resources and energy storages,” IEEE Trans. Cloud Comput., vol. 10, no. 4, pp. 2469–2480, Oct. 2022.

[13] Z. Ding, L. Xie, Y. Lu, P. Wang, and S. Xia, “Emission-aware stochastic resource planning scheme for data center microgrid considering batch workload scheduling and risk management,” IEEE Trans. Ind. Appl., vol. 54, no. 6, pp. 5599–5608, Nov. 2018.

[14] S. Zhang, J. Lyu, W. Jin, H. Cheng, C. Li, and X. Wang, “Coordinated planning of multiple energy hubs considering the spatiotemporal load regulation of data centers,” IEEE Trans. Power Syst., vol. 39, no. 2, pp. 4193–4207, Mar. 2024.

[15] X. Yin, C. Ye, Y. Ding, and Y. Song, “Exploiting internet data centers as energy prosumers in integrated electricity-heat system,” IEEE Trans. Smart Grid, vol. 14, no. 1, pp. 167–182, Jan. 2023.

[16] M. Chen, C. Gao, M. Shahidehpour, Z. Li, S. Chen, and D. Li, “Internet data center load modeling for demand response considering the coupling of multiple regulation methods,” IEEE Trans. Smart Grid, vol. 12, no. 3, pp. 2060–2076, May 2021.

[17] M. Elsir, A. T. Al-Awami, M. A. Antar, K. Oikonomou, and M. Parvania, “Risk-based operation coordination of water desalination and renewable-rich power systems,” IEEE Trans. Power Syst., vol. 38, no. 2, pp. 1162–1175, Mar. 2023.

[18] Z. Zhang, H. Hui, and Y. Song, “Response capacity allocation of air conditioners for peak-valley regulation considering interaction with surrounding microclimate,” IEEE Trans. Smart Grid, vol. 16, no. 2, pp. 1155–1167, Mar. 2025.

[19] X. Lu, K. W. Chan, S. Xia, X. Zhang, G. Wang, and F. Li, “A model to mitigate forecast uncertainties in distribution systems using the temporal flexibility of EVAs,” IEEE Trans. Power Syst., vol. 35, no. 3, pp. 2212–2221, May 2020.

[20] C. Guo, F. Luo, J. Yang, and Z. Cai, “Transactive operational framework for internet data centers in geo-distributed local energy markets,” IEEE Trans. Cloud Comput., vol. 11, no. 2, pp. 1133–1143, Apr. 2023.

[21] B. Zeng, Y. Zhou, X. Xu, and D. Cai, “Bi-level planning approach for incorporating the demand-side flexibility of cloud data centers under electricity-carbon markets,” Appl. Energy, vol. 357, Mar. 2024, Art. no. 122406.

[22] K. Wang, R. Yin, L. Yao, J. Yao, T. Yong, and N. Deforest, “A twolayer framework for quantifying demand response flexibility at bulk supply points,” IEEE Trans. Smart Grid, vol. 9, no. 4, pp. 3616–3627, Jul. 2018.

[23] Y. Zhao, C. Wang, Z. Zhang, and H. Lv, “Flexibility evaluation method of power system considering the impact of multi-energy coupling,” IEEE Trans. Ind. Appl., vol. 57, no. 6, pp. 5687–5697, Nov. 2021.

[24] L. Wang, J. Kwon, N. Schulz, and Z. Zhou, “Evaluation of aggregated EV flexibility with TSO-DSO coordination,” IEEE Trans. Sustain. Energy, vol. 13, no. 4, pp. 2304–2315, Oct. 2022.

[25] P. Yong et al., “Evaluating the dispatchable capacity of base station backup batteries in distribution networks,” IEEE Trans. Smart Grid, vol. 12, no. 5, pp. 3966–3979, Sep. 2021.

[26] H. Yu, C. Ye, Y. Ding, L. Qiu, Y. Fang, and Y. Song, “Demand response potential evaluation of aggregated high-speed trains toward power system operation,” IEEE Trans. Smart Grid, vol. 14, no. 5, pp. 3614–3626, Sep. 2023.

[27] M. B. Anwar, D. J. Burke, and M. J. O’Malley, “A multi-perspective model for evaluation of residential thermal demand response,” IEEE Trans. Smart Grid, vol. 10, no. 6, pp. 6214–6227, Nov. 2019.

[28] J. Ma, R. Yao, B. Zhang, Z. Wang, and Y. Yan, “Data-driven flexibility capability modeling of internet data center considering task dependency,” IEEE Internet Things J., vol. 11, no. 14, pp. 24538–24550, Jul. 2024.

[29] M. S. Misaghian, G. Tardioli, A. G. Cabrera, I. Salerno, D. Flynn, and R. Kerrigan, “Assessment of carbon-aware flexibility measures from data centres using machine learning,” IEEE Trans. Ind. Appl., vol. 59, no. 1, pp. 70–80, Jan. 2023.

[30] X. Shi, Y. Xu, Q. Guo, H. Sun, and X. Zhang, “Day-ahead distributionally robust optimization-based scheduling for distribution systems with electric vehicles,” IEEE Trans. Smart Grid, vol. 14, no. 4, pp. 2837–2850, Jul. 2023.

[31] H. Qiu, W. Gu, Y. Xu, and B. Zhao, “Multi-time-scale rolling optimal dispatch for AC/DC hybrid microgrids with day-ahead distributionally robust scheduling,” IEEE Trans. Sustain. Energy, vol. 10, no. 4, pp. 1653–1663, Oct. 2019.

[32] B. Lin et al., “A time-driven data placement strategy for a scientific workflow combining edge computing and cloud computing,” IEEE Trans. Ind. Informat., vol. 15, no. 7, pp. 4254–4265, Jul. 2019.

[33] X. Lu, F. Kong, X. Liu, J. Yin, Q. Xiang, and H. Yu, “Bulk savings for bulk transfers: Minimizing the energy-cost for geo-distributed data centers,” IEEE Trans. Cloud Comput., vol. 8, no. 1, pp. 73–85, Jan. 2020.

[34] N. H. Tran, D. H. Tran, S. Ren, Z. Han, E.-N. Huh, and C. S. Hong, “How geo-distributed data centers do demand response: A game-theoretic approach,” IEEE Trans. Smart Grid, vol. 7, no. 2, pp. 937–947, Mar. 2016.

[35] L. Yu, T. Jiang, Y. Cao, and Q. Zhang, “Risk-constrained operation for internet data centers in deregulated electricity markets,” IEEE Trans. Parallel Distrib. Syst., vol. 25, no. 5, pp. 1306–1316, May 2014.

[36] X. Ran, J. Zhang, and K. Liu, “An interval—Probabilistic CVaR (IP-CVaR) and modelling for unknown probability distribution of some random variables,” IEEE Trans. Power Syst., vol. 38, no. 3, pp. 2035–2045, May 2023.

[37] J. Wang, Y. Zhou, Y. Zhang, F. Lin, and J. Wang, “Risk-averse optimal combining forecasts for renewable energy trading under CVaR assessment of forecast errors,” IEEE Trans. Power Syst., vol. 39, no. 1, pp. 2296–2309, Jan. 2024.

[38] L. Yu, T. Jiang, and Y. Zou, “Price-sensitivity aware load balancing for geographically distributed internet data centers in smart grid environment,” IEEE Trans. Cloud Comput., vol. 6, no. 4, pp. 1125–1135, Oct. 2018.

[39] A. Vafamehr, M. E. Khodayar, S. D. Manshadi, I. Ahmad, and J. Lin, “A framework for expansion planning of data centers in electricity and data networks under uncertainty,” IEEE Trans. Smart Grid, vol. 10, no. 1, pp. 305–316, Jan. 2019.

[40] N. Hogade, S. Pasricha, and H. J. Siegel, “Energy and network aware workload management for geographically distributed data centers,” IEEE Trans. Sustain. Comput., vol. 7, no. 2, pp. 400–413, Apr. 2022.

[41] Y. Zhang, D. C. Wilson, I. C. Paschalidis, and A. K. Coskun, “HPC data center participation in demand response: An adaptive policy with QoS assurance,” IEEE Trans. Sustain. Comput., vol. 7, no. 1, pp. 157–171, Jan. 2022.

[42] I. Pervez, C. Antoniadis, and H. Ghazzai, “Computationally eficient model predictive control for enhanced primary-level management of standalone microgrids with hybrid storage systems,” IEEE Trans. Sustain. Energy, vol. 16, no. 4, pp. 2586–2599, Oct. 2025.

![](images/384e24a89fea9d59ee2d6657790dae36d3eeaf4625f6c9db75f0bc61d3fea19e.jpg)

Ershun Du (Member, IEEE) received the B.S. and Ph.D. degrees from the Department of Electrical Engineering, Tsinghua University, Beijing, China, in 2013 and 2018, respectively. He is currently an Associate Professor with Tsinghua University. His research interests include renewable energy uncertainty analysis, power system economics and planning, and concentrating solar power.

![](images/4d152b15ed06052cca14b243677b4a7da02b3b75e9e83bccd0d99f3e7ada0b79.jpg)

Bojun Du (Student Member, IEEE) received the B.S. degree in electrical engineering from Tsinghua University, Beijing, China, in 2024, where he is currently pursuing the Ph.D. degree. His research interests include power system operation and optimization, low-carbon demand response, and deep learning for power system analysis.

![](images/eef18a58f39f73158764c5780f2fd51ff81b921e3c7cd109fdcdfc8c7fa79454.jpg)

Yaowang Li (Member, IEEE) received the B.S. and Ph.D. degrees from the Huazhong University of Science and Technology, Wuhan, China, in 2015 and 2020, respectively. He is currently an Assistant Research Fellow with Sichuan Energy Internet Research Institute, Tsinghua University, Beijing, China. His research interests include low-carbon power technology, cloud energy storage, and compressed air energy storage.

![](images/4360941535987826d59a05a481df61faaaa9798692444a42076b0387fd733fe1.jpg)

Jingrong Guo received the M.S. degree in electrical engineering from the College of Electrical Engineering, Sichuan University, Chengdu, China, in 2021. She is currently an Assistant Engineer with State Grid Jibei Electric Power Company Ltd., China. Her research interests include integrated energy system optimization, demand response, and joint optimization of computing and power systems.

![](images/2c33f13cd311eb5f1c0a2305cc7ac1b2e0abf7b7b5c55b42a4c700f17064f578.jpg)

Ning Zhang (Senior Member, IEEE) received the B.S. and Ph.D. degrees from Tsinghua University, Beijing, China, in 2007 and 2012, respectively. He is an Associate Professor at Tsinghua University. His research interests include renewable energy, power system planning and operation, and multiple energy systems integration.

![](images/239f5a19a42dea3b75f5823d2d241cda0c33499231fea6e6df6eabf32fd396ea.jpg)

Jianpei Han (Member, IEEE) received the Ph.D. degree from the School of Electrical and Electronic Engineering, North China Electric Power University, Beijing, China, in 2023. From 2023 to 2025, he was a Post-Doctoral Researcher with the Department of Electrical Engineering, Tsinghua University, Beijing. He is currently a Lecturer at the School of Energy Storage Science and Engineering, North China University of Technology, Beijing. His research interests include distribution system optimization, demand response, collaboration of computing power, and electric power.

![](images/435da021c5cccc26233059000ea38e37569b628bb347a5dc6919f10628ed12ea.jpg)

Chongqing Kang (Fellow, IEEE) received the Ph.D. degree in engineering from Tsinghua University, Beijing, China, in 1997. He is currently a Professor at Tsinghua University. His research interests include power system planning, power system operation, renewable energy, low carbon electricity technology, and load forecasting.