# Strategic Data Center Load Shifting: Implications for Market Efficiency and Transmission Value

Aron Brenner<sup>∗</sup>, Line Roald<sup>†</sup>, and Saurabh Amin<sup>∗</sup>

<sup>∗</sup>Laboratory for Information & Decision Systems, MIT, Cambridge, MA, U.S.A.

<sup>†</sup>Department of Electrical & Computer Engineering, UW-Madison, Madison, WI, U.S.A.

Abstract—Data center electricity use may reach 12% of U.S. demand by 2030, alongside growing ability to shift workloads geographically in response to prices or carbon signals. We examine the system-level implications of such strategic flexibility using a bilevel two-zone model that couples economic dispatch with consumer cost minimization. Two market failures emerge. First, discontinuous price changes at generator capacity limits can induce flexible consumers to shift load in socially inefficient directions—for example, toward a higher-cost region to trigger a price drop elsewhere. Second, by positioning near capacity boundaries, consumers can counteract the marginal benefit of transmission expansion: although shadow prices suggest additional capacity is valuable, strategic consumers reoptimize to offset resulting flow changes, leaving dispatch and costs unchanged. We derive conditions under which these effects arise and show that conventional price signals can misrepresent system value in the presence of large spatially flexible loads.

Index Terms—Flexible demand, Data centers, Electricity markets, Locational marginal pricing, Transmission planning, Bilevel optimization

## I. INTRODUCTION

Data center growth is rapidly reshaping electricity demand. In the U.S., data center consumption may more than triple from 2023 to 2030, reaching ∼12% of total demand [1]. Because large operators can migrate workloads, these facilities act not only as major loads but also as sources of spatial and temporal flexibility—capabilities already used to reduce costs or emissions of hyperscale computing [2]–[5].

A common assumption is that such flexibility should improve system efficiency: by shifting load toward locations with lower locational marginal prices (LMPs), flexible consumers provide benefits similar to transmission—reducing congestion and better utilizing low-cost generation [6]. This view, however, relies on consumers behaving as price-takers. In contrast, empirical studies of electricity markets document that some large participants strategically exert market power, often at a net cost to social welfare [7], [8]. As data center loads grow large enough to influence prices, incentives emerge for strategic load shifting that undermines system efficiency.

These observations motivate two central questions:

1) When can strategic load shifting reduce system efficiency?

2) How do such shifting incentives reshape the effective value of transmission?

The second question follows from the first: if flexible load can change dispatch outcomes, the benefits of transmission expansion may depend on consumers’ strategic responses.

Prior work exploring the benefits of flexibility often assumes centralized coordination [6], [9] or treats consumers as priceor emissions-takers [5], [10], and therefore does not capture strategic interactions by large flexible loads. While recent work has begun to identify counterintuitive outcomes from decentralized load shifting with respect to emissions [11], the mechanisms by which flexible consumers influence prices and congestion—and the resulting implications for transmission value—remain underexplored.

We address this gap using a bilevel model in which a flexible consumer chooses spatial load allocation while the system operator clears the resulting market. In a two-zone system, we derive closed-form conditions under which a flexible consumer’s incentives align with or diverge from system objectives. Our contributions are:

1. Strategic misalignment. We show that decentralized shifting can raise system costs even as flexible consumers lower their own. Because consumers pay marginal-cost-based prices for load while the system incurs marginal costs only for incremental dispatch, consumers can benefit from positioning near generator capacity limits to depress prices (Theorem 1).

2. Zero bilevel marginal value of transmission. At these strategic equilibria, incremental transmission expansion has zero marginal value: flexible consumers shift load one-forone with new line capacity, offsetting its effect and leaving dispatch unchanged, even as shadow prices remain positive.

3. Implications for planning and design. Because marginal pricing can induce strategic behavior that departs from socially optimal outcomes and biases transmission investment signals, our findings point to a potential need to refine planning and market models to better account for strategic flexible demand.

## II. TWO-ZONE BILEVEL MODEL

We model the interaction between a spatially flexible electricity consumer and a system operator as a bilevel optimization problem. The consumer (upper level) chooses how to allocate load across two zones to minimize procurement costs, while the system operator (lower level) clears the market given a baseline system load and the consumer’s allocation decision.

Generation and network structure. Consider a power system with two zones, A and B, each containing a meritorder supply stack of generation resources. Each generator $g \in \mathcal { G } _ { A } \cup \mathcal { G } _ { B }$ has capacity $0 \leq p _ { g } \leq P _ { g }$ (MW) and constant marginal cost $C _ { g } \geq 0$ (\$/MWh). Let $F ~ \geq ~ 0$ denote the transmission capacity between the zones, and let $f \in [ - F , F ]$ denote power flow from A to $B .$

Generators in each zone are ordered by strictly increasing marginal cost. For a given dispatch, let $g _ { i }$ denote the marginal generator at zone $i ~ \in ~ \{ A , B \}$ , with $g _ { i } \pm 1$ denoting the adjacent generators in the merit order when they exist. This strict ordering is without loss of generality, as generators with identical marginal costs can be aggregated into a single unit.

Load allocation. Each zone has two types of loads: (i) Inflexible base load: $b _ { A } , b _ { B } \geq 0 \mathrm { ( M W h ) }$ , which cannot be shifted; (ii) Flexible consumer load: Initially allocated as $x _ { A } , x _ { B } \ge 0$ (MWh). Importantly, the flexible consumer can shift load between zones. Let $\delta \in [ \underline { { \delta } } , \overline { { \delta } } ]$ denote the net load shift from zone A to zone B, where $\delta > 0$ (resp. $\delta \ < \ 0 )$ means net shift from A to B (resp. from B to A). The bounds $\underline { { \delta } }$ and $\overline { { \delta } }$ capture operational constraints imposed by the flexible consumer (e.g., service constraints). After shifting, the realized flexible loads are $x _ { A } - \delta$ at zone A and $x _ { B } + \delta$ at zone $B .$

## A. Lower Level: Economic Dispatch

Given a load shift δ, the system operator solves an economic dispatch to minimize total generation cost:

Definition 1 (Market Clearing Problem).

$$
G (\delta , F) := \min _ {p, f} \sum_ {g \in \mathcal {G} _ {A} \cup \mathcal {G} _ {B}} C _ {g} p _ {g}\tag{1a}
$$

$$
\text { s.t. } \quad \sum_ {g \in \mathcal {G} _ {A}} p _ {g} = b _ {A} + x _ {A} - \delta + f \quad (\lambda_ {A})\tag{1b}
$$

$$
\sum_ {g \in \mathcal {G} _ {B}} p _ {g} = b _ {B} + x _ {B} + \delta - f (\lambda_ {B})\tag{1c}
$$

$$
- F \leq f \leq F \quad (\mu^ {-}, \mu^ {+})\tag{1d}
$$

$$
0 \leq p _ {g} \leq P _ {g}, \quad \forall g \in \mathcal {G} _ {A} \cup \mathcal {G} _ {B}\tag{1e}
$$

The dual variables have standard economic interpretations: $\lambda _ { A } , \lambda _ { B }$ denote the LMPs at zones A and B; $\mu ^ { + } , \mu ^ { - }$ the shadow price of upper/lower transmission limits. Importantly, LMPs equal the marginal cost of the marginal generator serving each zone.

We assume that all demand is inelastic and must be fully served (i.e., no load shedding) with willingness-to-pay exceeding the highest marginal generation cost. Under this standard assumption, minimizing the system objective $G ( \delta , F )$ is equivalent to maximizing social welfare [12].

## B. Upper Level: Flexible Consumer Problem

The flexible consumer chooses a load shift δ to minimize their own procurement cost; we assume the consumer has perfect information about parameters of the market clearing problem (1).

Definition 2 (Consumer Cost Minimization). Let $\lambda _ { A } ( \delta , F )$ and $\lambda _ { B } ( \delta , F )$ denote the LMPs resulting from dispatch problem (1). The consumer’s cost is:

$$
P (\delta , F) := \lambda_ {A} (\delta , F) (x _ {A} - \delta) + \lambda_ {B} (\delta , F) (x _ {B} + \delta)\tag{2}
$$

The consumer solves:

$$
\min _ {\underline {{\delta}} \leq \delta \leq \overline {{\delta}}} P (\delta , F)\tag{3}
$$

Unlike the system objective $G ( \delta , F )$ , which is convex and continuous in $\delta ,$ , the consumer objective $P ( \delta , F )$ exhibits two key properties:

1) Nonconvexity: $P ( \delta , F )$ is generally nonconvex due to the dependence on endogenous prices $\lambda _ { i } ( \delta , F )$

2) Discontinuities: When δ crosses a threshold where the marginal generator changes, the LMPs jump discontinuously. This causes $P ( \delta , F )$ to have upward (resp. downward) jumps at these thresholds where more (resp. less) expensive generators become marginal.

These discontinuities are the fundamental source of misalignment between private and social incentives, which we analyze in Sec. III.

## C. Objective Alignment

Definition 3 (Objective Alignment). Fix a reference point $\delta _ { 0 }$ $( e . g . , \ \delta _ { 0 } = 0 f o r$ no shifting). Define the incremental changes:

$$
\Delta P (\delta) := P (\delta , F) - P (\delta_ {0}, F)\tag{4}
$$

$$
\Delta G (\delta) := G (\delta , F) - G \left(\delta_ {0}, F\right)\tag{5}
$$

We say the system and consumer objectives are misaligned with respect to shift δ if:

$$
\Delta P (\delta) <   0 \quad a n d \quad \Delta G (\delta) > 0,\tag{6}
$$

$i . e .$ $i f$ the flexible consumer prefers a shift that increases system cost, and aligned otherwise.

While deliberately stylized, our two-zone framework captures key mechanisms of price formation and congestion while remaining analytically tractable. Setting $F = 0$ models disconnected markets, isolating how differences in local supply stacks can create misalignment between system and consumer objectives, while $F > 0$ represents interconnected regions, highlighting how spatially flexible demand interacts with congestion and marginal pricing to distort transmission value and investment signals.

## III. DISCONNECTED ELECTRICITY MARKETS

In the following section, we study the case of two disconnected electricity markets (i.e., assuming $F = 0 )$ and identify conditions under which system generation cost and flexible consumer cost objectives are aligned or misaligned. For now, we adopt the notation $G ( \delta ) : = G ( \delta , 0 )$ and $P ( \delta ) : = P ( \delta , 0 )$

## A. Basis Changes and Discontinuities

When load shifts are large enough to change marginal generators, the flexible consumer cost function develops discontinuities that can lead to misalignment. Proposition 1 characterizes how system and flexible consumer objectives change at basis changes of (1), denoted by $\tau _ { 1 }$ and $\tau _ { 2 }$

Proposition 1. Without loss of generality, consider a positive load shift $\delta > 0$ from A to B. Let $p _ { g _ { A } }$ and $p _ { g _ { B } }$ denote the pre-shift dispatch levels ofthe marginal generators $g _ { A }$ and $g _ { B }$ respectively. We assume $p _ { g _ { A } } \neq P _ { g _ { B } } - p _ { g _ { B } }$ so that exactly one marginal generator changes first as δ increases. Two cases then arise, depending on which zone’s marginal generator changes first.

Case 1. (Marginal generator at B changes first). Suppose

$$
P _ {g _ {B}} - p _ {g _ {B}} <   p _ {g _ {A}}.
$$

Let $\tau _ { 1 } : = P _ { g _ { B } } - p _ { g _ { B } }$ be the threshold where generator g reaches capacity. Then, for $\delta \leq \tau _ { 1 } .$

$$
\Delta G (\delta) = \left\{ \begin{array}{l l} \Delta P (\delta), & \delta \in [ 0, \tau_ {1}), \\ \Delta P (\delta) - \kappa_ {1}, & \delta = \tau_ {1}, \end{array} \right.
$$

where the discontinuity $\kappa _ { 1 }$ is given by

$$
\kappa_ {1} := (C _ {g _ {B + 1}} - C _ {g _ {B}}) (x _ {B} + \tau_ {1}) > 0.
$$

Case 2. (Marginal generator at A changes first). Suppose

$$
p _ {g _ {A}} <   P _ {g _ {B}} - p _ {g _ {B}}.
$$

Let $\tau _ { 2 } : = p _ { g _ { A } }$ be the threshold where generator $g _ { A }$ is fully de-committed. Then, for $\delta \leq \tau _ { 2 } .$

$$
\Delta G (\delta) = \left\{ \begin{array}{l l} \Delta P (\delta), & \delta \in [ 0, \tau_ {2}), \\ \Delta P (\delta) + \kappa_ {2}, & \delta = \tau_ {2}, \end{array} \right.
$$

where the discontinuity $\kappa _ { 2 }$ is given by

$$
\kappa_ {2} := (C _ {g _ {A}} - C _ {g _ {A - 1}}) (x _ {A} - \tau_ {2}) > 0.
$$

Interpreting Proposition 1, we first note that, for $\delta$ smaller than the first basis-change threshold (i.e., before either $\tau _ { 1 }$ or $\tau _ { 2 }$ is reached):

$$
\Delta G (\delta) = \Delta P (\delta) = (C _ {g _ {B}} - C _ {g _ {A}}) \delta .
$$

In other words, when load shifts are small enough that the optimal basis of the dispatch problem does not change, system and consumer objectives are perfectly aligned: both benefit linearly from shifting toward the lower-cost region.

Once a basis change occurs, however, the consumer pays the new marginal price on all load at affected locations while the system only pays incrementally. This yields discontinuities in the consumer objective at $\delta = \tau _ { 1 }$ or $\delta = \tau _ { 2 }$ , creating incentives for flexible consumers to depress prices by strategically shifting load to alter which generators are marginal in zones A and B, even when such shifts increase total system cost.

## B. Strategic Positioning and Misalignment

Theorem 1 formalizes the conditions under which these discontinuities induce load shifting outcomes that raise system costs.

Theorem 1 (Externalities at basis changes). Without loss of generality, consider a positive load shift $\delta = \tau > 0$ from A to B that is exactly the minimal shift required to change the optimal basis of (1) (i.e., to induce a change in the marginal generator at either A or B). Let $p _ { g _ { A } }$ and $p _ { g _ { B } }$ denote the preshift dispatch levels of the marginal generators at A and $B .$

The system and consumer objectives are misaligned with respect to δ if and only if all of the following conditions hold:

(i) The minimal basis-changing shift causes de-commitment of the marginal generator at A:

$$
\tau = p _ {g _ {A}} <   P _ {g _ {B}} - p _ {g _ {B}}.
$$

(ii) Before the shift, the marginal generator at $B$ is strictly more expensive:

$$
C _ {g _ {B}} > C _ {g _ {A}}.
$$

(iii) The downward jump in the price at A (from switching $g _ { A }$ to $g _ { A - 1 } )$ offsets the increase in price exposure at $B \colon$

$$
(C _ {g _ {A}} - C _ {g _ {A - 1}}) (x _ {A} - \tau) > (C _ {g _ {B}} - C _ {g _ {A}}) \tau .
$$

In other words, a flexible consumer is incentivized to shift load against LMP differences, and consequently raise generation costs, when the immediate cost drop from decommitting a marginal generator dominates the incremental cost of shifting load toward a higher-priced region.

## C. Illustrative Numerical Example

We illustrate this phenomenon in Fig. 1 using a simple twozone example in which flexible load accounts for 20% of total demand. The system parameters are:

Base loads: $b _ { A } = b _ { B } = 8 0 0 ~ \mathrm { M W h }$

Flexible loads: $x _ { A } = 4 0 0$ MWh and $x _ { B } = 0$ MWh

Zone A generators:

1) $g _ { A } ^ { 1 }$ : 1,000 MW at \$0/MWh

2) $g _ { A } ^ { 2 }$ : 200 MW at \$25/MWh

Zone B generators:

$$
1) g _ {B} ^ {1}: 1, 2 0 0 \mathrm{MW} \text {   at   } 4 0 / \mathrm{MWh}
$$

In this configuration, a flexible consumer minimizes procurement cost by shifting half of their load from A to B so that generator $g _ { A } ^ { 2 }$ is no longer marginal. This reduces the LMP at A from \$25/MWh to \$0/MWh. However, the resulting load shift forces a larger share of energy to be supplied by $g _ { B } ^ { 1 }$ at \$40/MWh, increasing total system generation costs. This occurs because the cost gap between $g _ { A } ^ { 1 }$ and $g _ { A } ^ { 2 }$ is large relative to the gap between $\overset { \cdot } { g } _ { A } ^ { 2 }$ and $g _ { B } ^ { 1 } ,$ , creating an incentive for strategic shifting even though it raises system costs.

![](images/256bbb8867757a90eb57d89f3c7284199e9faccd7e836c59d425d0eae31994b1.jpg)

![](images/df6078bf1401d7497224f2eba716e52c05668d1afa8ea63513e649eddcd9abba.jpg)  
Fig. 1: Comparison of system generation costs (left) and flexible consumer costs (right) for a range of shifts $\delta \in [ 0 , 2 5 0 ]$

## IV. TRANSMISSION-COUPLED MARKETS

We now introduce transmission coupling $( F > 0 )$ , which creates additional strategic interactions beyond those in Section III. When load is inflexible, the short-run marginal value of transmission—defined by $- { \frac { d } { d F } } G$ , or the reduction in cost per unit of added capacity—is conventionally understood to be the shadow price of the binding transmission constraint [13]. With flexible load, however, locational prices influence the spatial allocation of demand, meaning that transmission and load shifting are endogenously coupled. This raises the question of how strategic load shifting affects the marginal value of increasing transmission capacity.

## A. Marginal Value of Transmission Under Flexible Load

Theorem 2 addresses this question in a regime where flexible load optimally positions at a basis change by decommitting the otherwise-marginal generator at A (see Theorem 1). Under these conditions, transmission upgrades no longer yield the cost reductions suggested by the shadow price.

Theorem 2 (Zero bilevel marginal value of transmission). Fix initial transmission capacity $F _ { 0 } \geq 0$ and let $\delta _ { 0 } : = \delta ^ { * } ( F _ { 0 } )$ be the consumer-optimal load shift. Suppose the following conditions hold:

(A1) Marginal generation costs satisfy $C _ { g _ { A } } < C _ { g _ { A + 1 } } < C _ { g _ { B } }$ and the transmission line is congested from A to $B ;$

$$
\lambda_ {A} = C _ {g _ {A}} <   C _ {g _ {B}} = \lambda_ {B}, \quad f = F _ {0}.
$$

(A2) Strategic positioning is profitable:

$$
\left(C _ {g _ {A + 1}} - C _ {g _ {A}}\right) \left(x _ {A} - \delta_ {0}\right) > \left(C _ {g _ {B}} - C _ {g _ {A + 1}}\right) \delta_ {0},
$$

so that $g _ { A }$ is being dispatched at level $p _ { g _ { A } } = P _ { g _ { A } }$

(A3) The marginal generator g<sub>B</sub> has downward headroom: $p _ { g _ { B } } > 0 .$

Define the threshold transmission capacity:

$$
\Gamma := \left(\frac {C _ {g _ {A + 1}} - C _ {g _ {A}}}{C _ {g _ {B}} - C _ {g _ {A}}}\right) x _ {A} - \delta_ {0}
$$

and the upper limit:

$$
F _ {1} := F _ {0} + \min \left\{\Gamma , \bar {\delta} - \delta_ {0} \right\}
$$

Then for all $F \in [ F _ { 0 } , F _ { 1 } )$

(i) The transmission constraint remains binding with positive shadow price:

$$
\mu^ {+} = C _ {g _ {B}} - C _ {g _ {A}} > 0.
$$

(ii) The marginal value of transmission w.r.t. the system objective is zero under load shifting:

$$
- \frac {d}{d F} G (\delta^ {*} (F), F) = 0.
$$

(iii) The marginal value of transmission w.r.t. the flexible consumer objective is negative under load shifting:

$$
- \frac {d}{d F} P (\delta^ {*} (F), F) = C _ {g _ {A}} - C _ {g _ {B}} <   0.
$$

In this regime, the shadow price $\mu ^ { + }$ no longer reflects the marginal value of transmission capacity. If all load were held fixed, increasing $F$ would allow zone B to replace higher-cost local generation with lower-cost supply from zone A, yielding a reduction in system cost. However, at the equilibrium described in Theorem 2, the flexible load best response adjusts to keep generator $g _ { A }$ marginal in zone A. As F increases, the optimal load shift $\delta ^ { * } ( F )$ increases one-for-one, leaving the effective net transfer between zones unchanged.

As a consequence, the dispatch and total system cost remain constant even as transmission capacity expands: the systemlevel marginal value of transmission is zero. Meanwhile, flexible consumer costs increase, since maintaining $g _ { A }$ as the marginal generator in zone A requires allocating more load to the higher-cost zone B. Thus, although transmission expansion appears beneficial when evaluated through its shadow price, this apparent benefit is fully offset by strategic load shifting.

## B. Illustrative Numerical Example

To illustrate the interaction between load shifting and transmission capacity, we consider a system with initial base and flexible loads identical to those in Sec. III-C and with the following generation resources.

Zone A generation resources:

1) $g _ { 1 } ^ { A } \colon$ 400 MW capacity at \$0/MWh

2) $g _ { 2 } ^ { A }$ : 600 MW capacity at \$25/MWh

3) $g _ { 3 } ^ { A }$ : Unlimited capacity at \$60/MWh

Zone B generation resources:

1) $g _ { 1 } ^ { B }$ : 200 MW capacity at \$0/MWh

2) $g _ { 2 } ^ { B }$ : 400 MW capacity at \$40/MWh

3) $g _ { 3 } ^ { B }$ : Unlimited capacity at \$70/MWh

We solve the market-clearing problem (1) over $\delta \in [ 0 , 4 0 0 ]$ and $F ~ \in ~ [ 0 , 2 0 0 ]$ , and plot the resulting objective values $G ( \delta , F )$ and $P ( \delta , F )$ as heatmaps (Fig. 2). System operating conditions and cost metrics appear in Table I.

For all F, the system-optimal load shift is $\delta = 0$ , which allows full use of cheaper generation at A and avoids dispatching the high-cost unit $g _ { B } ^ { 3 }$ . However, when $F < \Gamma \left( 1 0 7 \ \mathrm { M W } \right)$ , flexible consumers reduce their own costs by shifting load to B to avoid dispatching $g _ { A } ^ { 3 }$ , thereby raising the price at A from \$25/MWh to \$60/MWh. This blocks the system operator from serving B with cheaper power from $g _ { A } ^ { 3 }$ , increasing total system cost (see $F = 0$ and $F = 1 0 0$ in Table I).

This illustrates the misalignment in objectives described in Theorem 2: the cost gap between marginal units within zone A (between $g _ { A } ^ { 3 }$ and $g _ { A } ^ { 2 } )$ is large relative to cross-zone differences, giving flexible load an incentive to shift even though it raises system cost. For $F ~ \geq ~ \Gamma$ , this incentive disappears because serving load in zone B becomes more expensive than depressing prices in zone A, restoring alignment between system and consumer objectives (see $F = 2 0 0 )$ .

The implications of Theorem 2 are further illustrated in Fig. 3, which compares system and flexible consumer costs with respect to $F$ both with and without load shifting. For $F < \Gamma$ , strategic load shifting exactly offsets the benefits of transmission expansion, yielding no change in system cost while raising costs for the flexible consumer. For $F \geq \Gamma .$ this offset vanishes and transmission capacity again provides system value.

![](images/3aac509eb357501c667e77183de3eed8245e9f77417477bf7e5bcb5cb9ed575b.jpg)

![](images/8faca1a15ef8e1db39193a4c873933aa89369c0194b4c5ef5cb5b0a33cd20558.jpg)

Fig. 2: System costs (left) and flexible consumer costs (right) evaluated over a range of load shifts δ and transmission capacities F.  
![](images/2d74cdfb8ab4498eb42eaf4f37cfd0a81871fce80f7df5381331ead34cd618a6.jpg)

![](images/cee0f3a382c8e440859bab286852115f9b9c04a047a99e22e56f4a9bb8626236.jpg)  
Fig. 3: Comparison of system (left) and flexible consumer costs (right) without load shifting (blue) and with strategic load shifting (orange) for a range of transmission capacities.

## V. CONCLUSION

We develop an analytical framework showing how pricemaking behavior by flexible consumers can reduce market efficiency and distort standard investment signals. By deriving closed-form expressions for private and social objectives, we characterize when strategic load shifting aligns with, or diverges from, system-optimal dispatch, and show that conventional measures of transmission value—such as shadow prices—may fail when demand adjusts endogenously. These results underscore the need to account for strategic load response in capacity expansion models and market design.

<table><tr><td rowspan="2">Metric</td><td colspan="3">Transmission Cap. (MW)</td></tr><tr><td> $F = 0$ </td><td> $F = 100$ </td><td> $F = 200$ </td></tr><tr><td colspan="4">No Load Shifting ( $\delta = 0$ )</td></tr><tr><td>System Cost ($)</td><td>57,000</td><td>56,000</td><td>55,000</td></tr><tr><td>Flexible Consumer Cost ($)</td><td>24,000</td><td>24,000</td><td>24,000</td></tr><tr><td>LMPs ( $\lambda_{A}, \lambda_{B}$ ) ($/MWh)</td><td>(60,70)</td><td>(60,70)</td><td>(60,70)</td></tr><tr><td>Marginal Units</td><td> $g_{A}^{3}, g_{B}^{3}$ </td><td> $g_{A}^{3}, g_{B}^{3}$ </td><td> $g_{A}^{3}, g_{B}^{3}$ </td></tr><tr><td colspan="4">Optimal Load Shifting</td></tr><tr><td>Optimal  $\delta^{*}$  (MW)</td><td>200</td><td>300</td><td>0</td></tr><tr><td>System Cost ($)</td><td>59,000</td><td>59,000</td><td>55,000</td></tr><tr><td>Flexible Consumer Cost ($)</td><td>19,000</td><td>23,500</td><td>24,000</td></tr><tr><td>LMPs ( $\lambda_{A}, \lambda_{B}$ ) ($/MWh)</td><td>(25,70)</td><td>(25,70)</td><td>(60,70)</td></tr><tr><td>Marginal Units</td><td> $g_{A}^{2}, g_{B}^{3}$ </td><td> $g_{A}^{2}, g_{B}^{3}$ </td><td> $g_{A}^{3}, g_{B}^{3}$ </td></tr><tr><td colspan="4">Impact of Load Shifting</td></tr><tr><td> $\Delta$  System Cost ($)</td><td>+2,000</td><td>+3,000</td><td>0</td></tr><tr><td> $\Delta$  Flexible Cost ($)</td><td>-5,000</td><td>-500</td><td>0</td></tr></table>

TABLE I: Dispatch decisions and cost metrics for $F = 0 , 1 0 0 , 2 0 0$

While our analysis focuses on a two-zone system with perfectly informed consumers for analytical tractability, the underlying mechanism—price discontinuities induced by basis changes in dispatch—extends naturally to general networked systems. In larger networks, flexible loads may similarly position near generator or transmission capacity limits to induce discrete price changes. In practice, such strategic positioning depends on consumers’ ability to anticipate price responses, and imperfect information or forecasting error may therefore limit how frequently such behavior arises. Characterizing the resulting misalignment in meshed networks and under imperfect information is an important direction for future work.

## ACKNOWLEDGMENTS

The authors would like to thank Nathan Engelman Lado, Rahman Khorramfar, and Daniel Shen for their insights as well as the MIT Energy Initiative and MIT Climate Grand Challenges, which contributed to the development of this work. The authors also acknowledge the use of ChatGPT for assistance with editing this manuscript.

## REFERENCES

[1] A. Green, H. Tai, J. Noffsinger, P. Sachdeva, A. Bhan, and R. Sharma. (2024) How data centers and the energy sector can sate ai’s hunger for power. https: //www.mckinsey.com/industries/private-capital/our-insights/ how-data-centers-and-the-energy-sector-can-sate-ais-hunger-for-power. how-data-centers-and-the-energy-sector-can-sate-ais-hunger-for-power

[2] Google LLC, “Google’s 2024 Environmental Report,” Report, 2024.

[3] Meta Platforms, Inc., “Meta’s 2024 Sustainability Report,” Report, 2024.

[4] J. Zheng, A. A. Chien, and S. Suh, “Mitigating curtailment and carbon emissions through load migration between data centers,” Joule, vol. 4, no. 10, pp. 2208–2222, 2020.

[5] A. Radovanovic, R. Koningstein, I. Schneider, B. Chen, A. Duarte,´ B. Roy, D. Xiao, M. Haridasan, P. Hung, N. Care et al., “Carbonaware computing for datacenters,” IEEE Transactions on Power Systems, vol. 38, no. 2, pp. 1270–1280, 2022.

[6] W. Zhang, L. A. Roald, A. A. Chien, J. R. Birge, and V. M. Zavala, “Flexibility from networks of data centers: A market clearing formulation with virtual links,” Electric Power Systems Research, vol. 189, p. 106723, 2020.

[7] S. Borenstein, J. Bushnell, and F. Wolak, “Diagnosing market power in california’s restructured wholesale electricity market,” National Bureau of Economic Research, Inc, NBER Working Papers 7868, Sep 2000. [Online]. Available: https://ideas.repec.org/p/nbr/nberwo/7868.html

[8] A. Hortacsu and S. L. Puller, “Understanding strategic bidding in restructured electricity markets: a case study of ercot,” 2005.

[9] C. R. Knittel, J. R. L. Senga, and S. Wang, “Flexible data centers and the grid: Lower costs, higher emissions?” National Bureau of Economic Research, Working Paper 34065, July 2025. [Online]. Available: http://www.nber.org/papers/w34065

[10] A. Souza, S. Jasoria, B. Chakrabarty, A. Bridgwater, A. Lundberg, F. Skogh, A. Ali-Eldin, D. Irwin, and P. Shenoy, “Casper: Carbonaware scheduling and provisioning for distributed web services,” in Proceedings of the 14th International Green and Sustainable Computing Conference, 2023, pp. 67–73.

[11] J. Gorka, N. Rhodes, and L. Roald, “Electricityemissions. jl: A framework for the comparison of carbon intensity signals,” arXiv preprint arXiv:2411.06560, 2024.

[12] F. C. Schweppe, R. D. Tabors, M. C. Caraminis, and R. E. Bohn, Spot pricing of electricity. Kluwer Academic Publishers,Norwell, MA, 01 1988. [Online]. Available: https://www.osti.gov/biblio/5838573

[13] W. W. Hogan, “Contract networks for electric power transmission,” Journal of regulatory economics, vol. 4, no. 3, pp. 211–242, 1992.