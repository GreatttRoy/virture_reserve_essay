# 基于数据模型双驱动的新能源微电网分布鲁棒优化调度

郭方洪<sup>1</sup>，冯秀荣<sup>1</sup>，杨 淏<sup>1</sup>，唐雅洁<sup>2</sup>，王 雷<sup>3</sup>

（1. 浙江工业大学信息工程学院，浙江省杭州市 310023；

2. 国网浙江省电力有限公司电力科学研究院，浙江省杭州市 310014；

3. 浙江大学控制科学与工程学院，浙江省杭州市 310027）

摘要：针对新建新能源微电网数据稀缺性和源荷不确定性的能量优化调度问题，文中提出了一种基于数据模型双驱动的微电网分布鲁棒优化调度框架。首先，通过神经网络与光伏发电物理模型相结合，利用历史气象数据增强场景生成的准确性和鲁棒性，以应对数据稀缺带来的问题。其次，通过引入基于Wasserstein距离的分布鲁棒优化策略和线性决策规则，将考虑源荷不确定性的微电网能量优化调度问题由复杂的半无限规划问题转化为易于求解的混合整数线性规划问题。所提出的分布鲁棒优化能源调度框架能够在低运营成本和高可靠性之间实现平衡，并适应光伏发电功率和其他因素的实时变化。最后，在3种典型气象条件下的实验对比结果验证了所提方法的有效性。

关键词：微网（微电网）；新能源；分布鲁棒优化；不确定性；数据驱动；优化调度

## 0 引言

近年来，为落实“双碳”目标，众多新能源电站相继投入使用<sup>［1-2］</sup>，新能源微电网（microgrid，MG）的稳定运行问题日益突出<sup>［3-4］</sup>。其中，源荷两侧的不确定性<sup>［5］</sup>以及新建电站的历史数据稀缺性问题<sup>［6］</sup>，成为制约微电网系统性能和优化调度的重要挑战。

为有效应对上述挑战，其关键在于获取大量真实、准确的历史电力数据，并设计高效的优化调度算法 。 目 前 ，分 布 鲁 棒 优 化（distributionally robustoptimization，DRO）方 法 有 效 平 衡 了 随 机 优 化（stochastic optimization，SO）的 特 殊 性<sup>［7-9］</sup>和 鲁 棒 优化（robust optimization，RO）的 保 守 性<sup>［10-13］</sup>，在 解 决源荷不确定性问题中具有极大的优越性，从而受到广泛关注<sup>［14-16］</sup>。DRO 方法假设真实概率分布非先验已知，并属于一个模糊集，该模糊集包含所有接近于设定概率的一些潜在的概率分布。DRO方法通过找到可能分布簇中最坏情况的概率分布，对其进行优化<sup>［17-18］</sup>，从而实现经济性与鲁棒性的平衡<sup>［19-20］</sup>。由于建立精确的模糊集对于DRO的决策结果来说至关重要，文献［21-23］分别采用局部矩信息、可变矩和近似统计距离来构造更精确的模糊集。然而，上述优化调度算法在精确性上高度依赖于历史数据的质量和数量<sup>［24］</sup>。新建电站在运营初期往往存在历史电力数据匮乏、数据质量不高等问题。

为解决上述问题，本文结合光伏发电预测领域的相关知识，生成大量光伏发电数据。文献［6，25分别对光伏发电功率预测的学习策略和物理模型进行了广泛比较。此外，蒙特卡洛模拟和拉丁超立方抽 样 技 术 等 统 计 学 数 据 生 成 方 法 也 被 广 泛 使用<sup>［26-28］</sup>。在此基础上，一些研究通过生成对抗网络<sup>［18］</sup>和反向传播（back propagation，BP）神经网络<sup>［29］</sup>等数据生成技术来优化求解结果，降低光伏发电功率不确定性对系统的影响。

然而，在上述方法中，基于物理模型的方法对模型精度要求很高<sup>［30-31］</sup>；基于学习及统计学的方法，仅基于有限历史数据进行生成易脱离实际。因此，如何利用光伏物理模型和气象数据充分发挥有限历史数据的统计特征，是本文解决的首要问题。同时，尽管将数据生成方法和优化算法结合的研究目前已取得了一定的进展，但如何利用生成数据构造并解决考虑潮流问题和源荷不确定性的问题仍面临诸多挑战。

因此，本文针对不确定源荷数据稀缺背景下的微电网日前能量管理问题开展了研究，提出了一种光伏发电物理模型与历史数据双驱动的DRO调度框架。首先，通过引入光伏发电机理模型，为学习方法提供物理约束和先验知识，并利用真实气象数据解决新建光伏电站数据稀缺问题；然后，建立考虑潮流约束的微电网源荷不确定性模型，并给出DRO求解方案实现新建微电网运行成本最小化，从而提升能量管理过程中的经济性和可靠性；最后，验证所提策略的理论可行性和有效性。

## 1 考虑时空耦合特性的DRO模型构建

## 1. 1　微电网运行优化模型

本文研究的微电网采用集中控制策略，在考虑潮流分布的基础上，灵活调整可控分布式电源、需求响应负荷和储能，并通过与配电网交互来应对波动较大的可再生能源机组和常规负荷的变化，增强微电网的供电可靠性，并提高能源利用效率。

## 1. 1. 1　可控分布式电源

微型燃气轮机具有可控性和灵活性，能够快速响应负载变化和光伏发电功率波动，其在 t时刻的输出有功功率约束如式（1）所示<sup>［32］</sup>。

$$
P _ {\mathrm{G}, \min} \leqslant P _ {\mathrm{G}, t} \leqslant P _ {\mathrm{G}, \max}\tag{1}
$$

式中： $P _ { \mathrm { G } , t \setminus } P _ { \mathrm { G } , \operatorname* { m i n } } \setminus P _ { \mathrm { G } , \operatorname* { m a x } }$ 分别为微型燃气轮机在 t时刻的输出有功功率、输出有功功率下限和输出有功功率上限。

## 1. 1. 2　储能

储能不仅能提高可再生能源的整体渗透率，还能显著增加微电网的弹性，并减少对主网的依赖。储能在充放电过程中需要满足的约束如式（2）至式（6）所示<sup>［32］</sup>。

$$
0 \leqslant P _ {\mathrm{ch}, n, t} \leqslant u _ {\mathrm{S}, n, t} P _ {\mathrm{ch}, \max}\tag{2}
$$

$$
0 \leqslant P _ {\mathrm{dis}, n, t} \leqslant (1 - u _ {\mathrm{S}, n, t}) P _ {\mathrm{dis}, \max}\tag{3}
$$

$$
\eta_ {\mathrm{ch}} \sum_ {t = 1} ^ {N _ {\mathrm{T}}} (P _ {\mathrm{ch}, n, t} \Delta t) - \frac {1}{\eta_ {\mathrm{dis}}} \sum_ {t = 1} ^ {N _ {\mathrm{T}}} (P _ {\mathrm{dis}, n, t} \Delta t) = 0\tag{4}
$$

$$
S _ {n, t} = S _ {0} + \eta_ {\mathrm{ch}} \sum_ {\tau = 1} ^ {t} (P _ {\mathrm{ch}, n, \tau} \Delta t) - \frac {1}{\eta_ {\mathrm{dis}}} \sum_ {\tau = 1} ^ {t} (P _ {\mathrm{dis}, n, \tau} \Delta t)\tag{5}
$$

$$
S _ {\min} \leqslant S _ {n, t} \leqslant S _ {\max}\tag{6}
$$

式中： $\colon u _ { \mathrm { S } , n , t }$ 为表示第n个储能在t时刻处于充电或放电状态的0-1变量； $P _ { \mathrm { c h } , n , t } \setminus P _ { \mathrm { d i s } , n , }$ 分别为第n个储能在t时刻的充电功率、放电功率； $P _ { \mathrm { c h } , n , \tau \setminus } P _ { \mathrm { d i s } , n , }$ 分别为第$n$ 个储能在 τ时刻的充电功率、放电功率； $P _ { \mathrm { c h , m a x } } ,$ $P _ { \mathrm { d i s , m a x } }$ 分别为储能的最大充电功率、最大放电功率；$\eta _ { \mathrm { c h } } \mathrm { , } \eta _ { \mathrm { d i s } }$ 分别为储能的充电、放电效率； $\ d _ { ; S _ { n , t } }$ 为第 $n$ 个储能在t时刻的储能容量 $\dag { S _ { \mathrm { m i n } } } \setminus \dag { S _ { \mathrm { m a x } } }$ 分别为储能的最小容量、最大容量 ${ \ \mathfrak { s } } S _ { 0 }$ 为储能在初始状态的容量； $N _ { \mathrm { T } }$ 为调度周期，取24 $\mathrm { h } ; \Delta t$ 为时间间隔，取1 h。

## 1. 1. 3　需求响应负荷

## 1）可转移负荷

可转移负荷通常对电价或激励措施具有较高的敏感性。因此，它们不仅有利于微电网经济运行，还能调控用户侧需求弹性，达到削峰填谷的目的<sup>［9］</sup>。其在需求响应服务过程中需要满足的用电特性约束如式（7）—式（14）所示。

$$
L _ {\mathrm{DR}, i, t} - L _ {i, t} + L _ {\mathrm{DR1}, i, t} - L _ {\mathrm{DR2}, i, t} = 0
$$

$$
L _ {\mathrm{DR}, i, t} = (1 - l _ {\mathrm{DR}, t}) L _ {i, t} + L _ {\mathrm{INC}, t}\tag{7}
$$

$$
L _ {\mathrm{INC}, t} \geqslant 0\tag{8}
$$

$$
L _ {\mathrm{DR1}, i, t} \geqslant 0\tag{9}
$$

$$
L _ {\mathrm{DR2}, i, t} \geqslant 0\tag{10}
$$

（11）

$$
\iota_ {\mathrm{DR}, \min} L _ {i, t} \leqslant L _ {\mathrm{INC}, t} - l _ {\mathrm{DR}, t} L _ {i, t} \leqslant \iota_ {\mathrm{DR}, \max} L _ {i, t}\tag{12}
$$

$$
l _ {\mathrm{DR}, \min} \leqslant l _ {\mathrm{DR}, t} \leqslant l _ {\mathrm{DR}, \max}\tag{13}
$$

$$
\sum_ {t = 1} ^ {N _ {\mathrm{T}}} L _ {\mathrm{INC}, t} = \sum_ {t = 1} ^ {N _ {\mathrm{T}}} l _ {\mathrm{DR}, t} L _ {i, t}\tag{14}
$$

式中： $L _ { i , t \setminus } L _ { \mathrm { D R } , i , t }$ 分别为 t时刻节点 i需求响应前、后的负荷； $L _ { \mathrm { D R 1 } , i , t \setminus } L _ { \mathrm { D R 2 } , i , t }$ 分别为增加的2个辅助变量；$\boldsymbol { l } _ { \mathrm { D R , \ell } }$ 为需求响应系数； $L _ { \mathrm { I N C } , t }$ 为t时刻在需求响应后增加的负荷 $\mathbf { \psi } _ { \mathrm { { } } } ^ { \mathrm { { } } } \mathbf { \psi } _ { \mathrm { { D R , m a x } } } \mathrm { ~ , ~ } \mathbf { \psi } _ { \mathrm { { D R , m i n } } }$ 分别为需求响应后负荷变化的最大比例、最小比例； $l _ { \mathrm { D R , m a x } } \setminus l _ { \mathrm { D R , m i n } }$ 分别为需求响应系数的最大值、最小值。

## 2）可中断负荷

可中断负荷是用户同意在特定条件下暂时中断其电力供应的一种负荷。空调作为典型的可中断负荷，用户可根据自身需求响应电价变化，在某些时刻中断空调运行，其模型可以表示为<sup>［33］</sup>：

$$
T _ {\text { in }, i, t + 1} = \exp \left(\frac {- \Delta t}{R c}\right) T _ {\text { in }, i, t} +
$$

$$
R \Delta t \left[ \exp \left(\frac {- \Delta t}{R c}\right) - 1 \right] u _ {\text { airc }, i, t} P _ {\text { airc }, i, t} +
$$

$$
\left[ 1 - \exp \left(\frac {- \Delta t}{R c}\right) \right] T _ {\text { out }, i, t}\tag{15}
$$

$$
T _ {\text { in,   min }} \leqslant T _ {\text { in,   i,   t }} \leqslant T _ {\text { in,   max }}\tag{16}
$$

式中： $T _ { \mathrm { i n } , i , t + 1 }$ 为节点 i 在 $t + 1$ 时刻的室内温度；$T _ { \mathrm { i n } , i , t \setminus } T _ { \mathrm { o u t } , i , t }$ 分别为节点i在t时刻的室内温度、室外温度；R为房间热阻；c为房间热容量； $P _ { \mathrm { a i r c } , i , t }$ 为节点i处空调在t时刻的功率； $; u _ { \mathrm { a i r c } , i , t }$ 为表示节点i处空调在t时刻启停的0-1变量； $T _ { \mathrm { i n , m a x } } , T _ { \mathrm { i n , m i n } }$ 分别为室内温度允许的上限，下限。

## 1. 1. 4　潮流约束模型

在保证一定精度的前提下，本文使用线性化distflow潮流模型分析微电网线路功率，降低计算复杂度，具体模型如下：

$$
\sum_ {j \in s (i)} P _ {i j, t} = \sum_ {k \in \phi (i)} P _ {k i, t} + P _ {i, t}\tag{17}
$$

$$
\sum_ {j \in s (i)} Q _ {i j, t} = \sum_ {k \in \phi (i)} Q _ {k i, t} + Q _ {i, t}\tag{18}
$$

$$
v _ {i, t} = v _ {j, t} + r _ {i j} P _ {i j, t} + x _ {i j} Q _ {i j, t}\tag{19}
$$

$$
P _ {i, t} = P _ {\text { buy }, i, t} + P _ {\mathrm{G}, i, t} + P _ {\text { dis }, i, t} + P _ {\mathrm{PV}, i, t} - P _ {\text { sell }, i, t} -
$$

$$
P _ {\mathrm{ch}, i, t} - L _ {\mathrm{DR}, i, t} - P _ {\mathrm{L}, i, t} - N _ {\mathrm{r}} u _ {\text { a   i   r   c }, i, t} P _ {\text { a   i   r   c }, i, t}\tag{20}
$$

$$
Q _ {i, t} = Q _ {\text { buy }, i, t} + Q _ {\text { SVG }, i, t} - Q _ {\text { L }, i, t}\tag{21}
$$

式中 $: s ( i ) , \phi ( i )$ 分别为以节点i为首端、末端的节点集合； $\xi P _ { i j , t \setminus Q _ { i j , i } }$ 分别为支路（i，j）在t时刻传输的有功功率和无功功率； $P _ { \mathit { k i } , \mathit { t } \setminus } Q _ { \mathit { k i } , \mathit { t } }$ 分别为支路 $( k , i )$ 在 t时刻传输的有功功率和无功功率； $P _ { i , t } \setminus Q _ { i , i }$ 分别为节点i在t时刻注入的有功功率和无功功率 $\mathbf { : } \mathcal { V } _ { i , t } \setminus \mathcal { V } _ { j , i }$ <sub>t</sub> 分别为节点 i、节点j在 t时刻的电压 $\ ; r _ { i j } \setminus \mathcal { X } _ { i j }$ 分别为支路 $( i , j )$ 的电阻、电抗； $P _ { \mathrm { b u y } , i , t } \setminus P _ { \mathrm { s e l l } , i , t } \setminus P _ { \mathrm { P V } , i , t } \setminus P _ { \mathrm { G } , i , t } \setminus P _ { \mathrm { L } , i , t }$ 分别为节点 i在 t时刻的购电功率、售电功率、光伏发电功率、燃气轮机输出有功功率、负荷有功功率；$P _ { \mathrm { c h } , i , t \setminus } P _ { \mathrm { d i s } , i , t }$ 分别为节点 i储能在 t时刻的充电功率、放电功率； $Q _ { \mathrm { { b u y } , \it { i , t } } } \Omega _ { \mathrm { { S V G } , \it { i , t } } } Q _ { \mathrm { { L } , \it { i , t } } }$ 分别为节点i在t时刻购买的无功功率、静止无功补偿器补偿的无功功率、负荷无功功率；N 为典型房间数。

## 1. 1. 5　微电网安全约束

为保证微电网正常运行，节点电压 $\mathcal { V } _ { i , i }$ 以及支路传输功率还需满足以下不等式约束：

$$
V _ {i, \min} \leqslant v _ {i, t} \leqslant V _ {i, \max}\tag{22}
$$

$$
- H _ {i j} ^ {2} \leqslant P _ {i j, t} ^ {2} + Q _ {i j, t} ^ {2} \leqslant H _ {i j} ^ {2}\tag{23}
$$

式中： $V _ { i , \operatorname* { m i n } } \setminus V _ { i , \operatorname* { m a x } }$ 分别为节点 i电压下限、上限； $H _ { i j }$ 为支路（i，j）传输容量上限。

非线性约束条件式（23）可通过线性化方法转化为如下线性约束条件<sup>［18］</sup>：

$$
\left\{ \begin{array}{l} - H _ {i j} \leqslant P _ {i j, t} \leqslant H _ {i j} \\ - H _ {i j} \leqslant Q _ {i j, t} \leqslant H _ {i j} \\ - \sqrt {2} H _ {i j} \leqslant P _ {i j, t} + Q _ {i j, t} \leqslant \sqrt {2} H _ {i j} \\ - \sqrt {2} H _ {i j} \leqslant P _ {i j, t} - Q _ {i j, t} \leqslant \sqrt {2} H _ {i j} \end{array} \right.\tag{24}
$$

## 1. 1. 6　配电网交互功率

微电网直接与配电网相连，可通过与配电网的购售电实现系统功率平衡，购售电约束如下：

$$
0 \leqslant P _ {\mathrm{Mbuy}, t} \leqslant u _ {\mathrm{M}, t} P _ {\mathrm{M}, \max}\tag{25}
$$

$$
0 \leqslant P _ {\mathrm{Msell}, t} \leqslant (1 - u _ {\mathrm{M}, t}) P _ {\mathrm{M}, \max}\tag{26}
$$

式中： $P _ { \mathrm { M b u y } , t \setminus } P _ { \mathrm { M s e l l } , }$ 分别为 t时刻微电网向配电网购电、售电的功率； $; u _ { \mathrm { M } , t }$ 为表示微电网购电或售电的0-1变量； $P _ { \mathrm { M , m a x } }$ 为微电网向配电网购电或售电的功率上限。

## 1. 1. 7　目标函数

本文考虑微电网日运行成本最小化，包括微型燃气轮机发电成本、储能充放电成本、用户舒适度补偿成本，以及微电网与配电网交互成本，如式（27）所示；微电网运行约束包括式（1）—式（26）。

$$
\min \sum_ {t = 1} ^ {N _ {\mathrm{T}}} (C _ {\mathrm{G}, t} + C _ {\mathrm{S}, t} + C _ {\mathrm{DR}, t} + C _ {\mathrm{M}, t})\tag{27}
$$

$$
C _ {\mathrm{G}, t} = (a P _ {\mathrm{G}, t} + b) \Delta t\tag{28}
$$

$$
C _ {\mathrm{S}, t} = K _ {\mathrm{S}} \sum_ {n = 1} ^ {2} \left(\eta_ {\mathrm{ch}} P _ {\mathrm{ch}, n, t} + \frac {1}{\eta_ {\mathrm{dis}}} P _ {\mathrm{dis}, n, t}\right) \Delta t\tag{29}
$$

$$
C _ {\mathrm{DR}, t} = K _ {\mathrm{DR}} \left[ L _ {\mathrm{DR1}, i, t} + L _ {\mathrm{DR2}, i, t} + \right.
$$

$$
\left. N _ {\mathrm{r}} \left(1 - u _ {\text { a   i   r   c }, i, t}\right) P _ {\text { a   i   r   c }, i, t} \right] \Delta t\tag{30}
$$

$$
C _ {\mathrm{M}, t} = \left(K _ {\mathrm{b}} P _ {\mathrm{Mbuy}, t} - K _ {\mathrm{a}} P _ {\mathrm{Msell}, t}\right) \Delta t\tag{31}
$$

式中： $C _ { \mathrm { G } , t }$ 为微型燃气轮机在t时刻的发电成本 $; a$ 和b为微型燃气轮机发电成本系数； $C _ { \mathrm { s } , t }$ 为储能在 t时刻的平均充放电成本； $K _ { \mathrm { s } }$ 为充放电成本单价； $C _ { \mathrm { D R } , }$ 为t时刻由于微电网用电计划改变而影响用户舒适度所给予的补偿成本； $K _ { \mathrm { D R } }$ 为调度补偿成本单价；$C _ { \mathrm { M } , i }$ 为t时刻微电网和配电网的交互成本； $K _ { \mathrm { b } } , K _ { \mathrm { a } }$ 分别为单位购电成本、售电成本。

## 1. 2 DRO 模型

当不考虑源荷两侧不确定性问题时，上述模型为一个确定性的模型，很容易由常规商业求解器求解。然而，新建微电网总是受高比例接入的可再生能源和负荷波动性、不确定性的影响而导致系统不能安全稳定运行<sup>［34-35］</sup>。因此，本节考虑源荷带来的不确定性建立DRO模型进行处理。

## 1. 2. 1　源荷不确定性建模

本文考虑光伏发电功率和负荷的不确定性，建立微电网DRO模型，通过引入光伏发电功率和负荷有功功率的预测误差，引出不确定问题<sup>［15］</sup>。

$$
P _ {\mathrm{L}, i, t} \geqslant \hat {P} _ {\mathrm{L}, i, t} + \xi_ {\mathrm{L}, i, t} \quad \forall t = 1, 2, \dots , N _ {\mathrm{T}}
$$

$$
P _ {\mathrm{L}, i, t} \geqslant 0\tag{32}
$$

（33）

$$
P _ {\mathrm{PV}, m, t} \leqslant \hat {P} _ {\mathrm{PV}, m, t} + \xi_ {\mathrm{PV}, m, t} \quad \forall t = 1, 2, \dots , N _ {\mathrm{T}}\tag{34}
$$

$$
P _ {\mathrm{PV}, m, t} \geqslant 0\tag{35}
$$

式中： $P _ { \mathrm { P V } , m , t }$ 为 t时刻第 m台光伏设备的发电功率；$\hat { P } _ { \mathrm { P V } , m , t }$ 为t时刻第m台光伏设备的发电功率预测值；$\hat { P } _ { { \mathrm { L } } , i , t }$ 为t时刻节点i的负荷有功功率预测值； $\xi _ { \mathrm { P V } , m , t }$ 为t时刻第 m台光伏设备发电功率预测误差； $\xi _ { \mathrm { L } , i , t }$ 为 t时刻节点i的负荷有功功率预测误差。

这里不确定的光伏发电功率和负荷功率进一步被描述为各自对应的预测值和随机变量的不等式。用 $\pmb { \xi } _ { t } = [ \pmb { \xi } _ { \mathrm { P V } , 1 , t } , \pmb { \xi } _ { \mathrm { P V } , 2 , t } , \pmb { \xi } _ { \mathrm { L } , 1 , t } , \pmb { \xi } _ { \mathrm { L } , 2 , t } , \cdots , \pmb { \xi } _ { \mathrm { L } , N _ { t } - 2 , t } ] \in \mathbf { R } ^ { N _ { t } } ( N _ { t }$ 为向量维数）表示t时刻不确定参数向量，其不确定集合为 $\pmb { { \psi } } _ { t \circ }$ 。其中， $\xi _ { \mathrm { P V } , 1 , t \setminus \xi _ { \mathrm { P V } , 2 , i } }$ 分别为第1台、第2台光伏设备在 t 时刻的发电功率预测误差； $\xi _ { \mathrm { L } , 1 , t }$ $\xi _ { \mathrm { L } , 2 , t } , \cdots , \xi _ { \mathrm { L } , N _ { t } - 2 , i }$ 分别为第 ，， ，N 个负荷在t时刻的有功功率预测误差；对于收集到的M个历史样本，可以很容易得到概率分布G在t时刻的第z个数据支持集为 $\pmb { \psi } _ { z , t } = \{ \pmb { \xi } _ { z , t } | \pmb { \xi } _ { z , t } ^ { \mathrm { m i n } } \le \pmb { \xi } _ { z , t } \le \pmb { \xi } _ { z , t } ^ { \mathrm { m a x } } \}$ ，其中，$\xi _ { z , t }$ 表示第z个数据集的元素，ξ<sup>max</sup><sub>z t</sub> 、ξ<sup>min</sup><sub>z t</sub> 分别为第z个数据集参数的最大值、最小值。因此，在考虑不确定性的情况下，该问题可建模为一个DRO模型。其紧凑形式可表述如下：

$$
\min _ {\boldsymbol {x} \in X} \left\{\sum_ {t = 1} ^ {N _ {\mathrm{T}}} (\boldsymbol {p} _ {t} ^ {\mathrm{T}} \boldsymbol {x} _ {t}) + \min _ {\boldsymbol {y} \in Y} \sup _ {G \in O} E _ {G} \left[ \sum_ {t = 1} ^ {N _ {\mathrm{T}}} \boldsymbol {q} _ {t} ^ {\mathrm{T}} \boldsymbol {y} _ {t} (\boldsymbol {\xi} _ {\hat {t}}) \right] \right\}\tag{36}
$$

$$
\text { s.t. } \quad \boldsymbol {\alpha} _ {t} \boldsymbol {x} _ {t} + \boldsymbol {\beta} _ {t} \boldsymbol {y} _ {t + 1} (\boldsymbol {\xi} _ {\hat {t} + 1}) + \boldsymbol {\gamma} _ {t} \boldsymbol {y} _ {t} (\boldsymbol {\xi} _ {\hat {t}}) = \boldsymbol {d} _ {t}
$$

$$
\forall t = 1, 2, \dots , N _ {\mathrm{T}}\tag{37}
$$

$$
D _ {t} \boldsymbol {x} _ {t} + W _ {t} \boldsymbol {y} _ {t} (\boldsymbol {\xi} _ {\hat {t}}) \leqslant U _ {t} \boldsymbol {\xi} _ {\hat {t}}\tag{38}
$$

式中 $: x _ { t } = [ \ : u _ { \mathrm { S } , n , t } , u _ { \mathrm { M } , t } , u _ { \mathrm { a i r c } , i , t } ] ^ { \mathrm { T } }$ ，为 优 化 模 型 的 0-1变 量 $; y _ { t } ( \pmb { \xi } _ { t } ) = [ P _ { \mathrm { G } , t } , P _ { \mathrm { c h } , n , t } , P _ { \mathrm { d i s } , n , t } , L _ { \mathrm { D R 1 } , i , t } , L _ { \mathrm { D R 2 } , i , t } ,$ $\begin{array} { r } { P _ { \mathrm { M b u y } , \imath } , P _ { \mathrm { M s e l l } , \imath } , T _ { \mathrm { i n } , i , \imath } , S _ { n , \imath } , l _ { \mathrm { D R } , \imath } , L _ { \mathrm { I N C } , \imath } , L _ { \mathrm { D R } , i , \imath } , P _ { i j , \imath } , P _ { k i , \imath } , } \end{array}$ $P _ { i , \iota } , Q _ { i j , \iota } , Q _ { k i , \iota } , Q _ { i , \iota } , Q _ { \mathrm { b u y } , i , \iota } , Q _ { \mathrm { S V G } , i , \iota } , Q _ { \mathrm { L } , i , \iota } , \ v _ { i , \iota } , v _ { j , \iota } ,$ $P _ { \mathrm { L } , i , t } , P _ { \mathrm { P V } , m , t } ] ^ { \mathrm { T } }$ ，为所有受不确定项 $\boldsymbol { \xi } _ { i }$ 影响的连续型决策变量，它是关于 $\pmb { \xi } _ { \hat { \imath } } = [ \pmb { \xi } _ { 0 } , \pmb { \xi } _ { 1 } , \cdots , \pmb { \xi } _ { t } ] \in \mathbf { R } ^ { N _ { \hat { \imath } } } ( N _ { \hat { \imath } } =$ $\sum _ { \tau = 0 } ^ { t } N _ { \tau }$ ，为向量的维数）的线性仿射函数，其中， $\xi _ { \scriptscriptstyle 0 }$ 设置为元素均为1的向量；X、Y为可行集 $\smash { \mathsf { i } \phi _ { t } , q _ { i } }$ 为目标函数的系数向量； $\alpha _ { t } \setminus { \beta _ { t } } \setminus \gamma _ { t } \setminus D _ { t } , W _ { t }$ 为约束条件的系数矩阵； $; d , U _ { t }$ 为约束条件的常数向量； $E _ { G } [ \cdot ]$ 为采用概率分布G时求期望的数学函数； $O$ 为模糊集。式（37）和式（38）分别表示等式约束和不等式约束，详细 矩 阵 描 述 见 附 录 A；目 标 函 数 中$\operatorname* { s u p } _ { G \in O } E _ { G } \biggl [ \sum _ { t = 1 } ^ { N _ { \mathbb { T } } } { { q } _ { t } ^ { \mathrm { T } } { \pmb y } _ { t } ( { \pmb \xi } _ { \hat { t } } ) } \biggr ]$ 为最差场景下采用模糊集中概率分布G时求得的数学期望。

## 1. 2. 2　模糊集构建

考虑到基于距离的 Wasserstein模糊集不仅具有强大的样本外性能保证，而且不需要统计推断，抗数据扰动性能强，并具有对称性、不含非线性、易于推 导 出 该 问 题 的 可 解 形 式 等 特 点 ，本 文 采 用Wasserstein 距离来构建模糊集<sup>［12，36］</sup>。假设分别有 M个光伏发电功率和负荷的历史样本数据，可以分别得到支持空间 $\pmb { { \psi } } _ { \hat { \imath } }$ 的边界。于是，在给定支持空间 $\pmb { { \psi } } _ { i }$ 以及真实分布 $G _ { 1 } \in \mathbf { R } ( \pmb { \Psi } _ { \hat { t } } )$ 和经验分布 $G _ { 2 } \in \mathbf { R } ( \pmb { \Psi } _ { \hat { t } } )$ 下，Wasserstein距离可以定义为：

$$
\varphi_ {\mathrm{W}} \left(G _ {1}, G _ {2}\right) = \inf \left\{\int_ {\boldsymbol {\Psi} _ {i} ^ {2}} \| \boldsymbol {\zeta} - \boldsymbol {\xi} \| \Pi (\mathrm{d} \boldsymbol {\zeta}, \mathrm{d} \boldsymbol {\xi}) \right\}\tag{39}
$$

式中： $: \zeta$ 为真实分布 $G _ { 1 }$ 的随机变量 ${ \ ; \xi }$ 为由M个样本得到的经验分布 G 的随机变量， $G _ { 2 } = \sum _ { \rho = 1 } ^ { M } ( \delta _ { \xi } / M )$ 其中， $\delta _ { \xi }$ 为狄拉克测度，样本 $\rho$ 为支持空间 $\pmb { { \Psi } } _ { i }$ 中第 $\rho$ 个样本的预测误差 $\xi _ { \rho } ; \parallel \cdot$ ■为求随机变量之间距离的函数； $\varPi ( \cdot )$ 为边际分布G 和G 的联合分布。

模糊集 O 为一个以 $G _ { 2 }$ 为中心、ϵ 为半径的Wasserstein 球，可表示为：

$$
O = \left\{G _ {1} \in \mathrm{R} \left(\boldsymbol {\Psi} _ {\hat {t}}\right) \mid \varphi_ {\mathrm{w}} \left(G _ {1}, G _ {2}\right) \leqslant \epsilon \right\}\tag{40}
$$

历史数据越多，ϵ就越小，即经验分布越接近真实分布，尤其是 $M \to \infty$ 时，经验分布无限接近真实分布。这表明半径ϵ直接决定了模型性能的保守程度，如何得到合适的半径 ϵ至关重要。本文参考基于统计的方法得到半径 $\epsilon ,$ ，有

$$
G \left\{\varphi_ {\mathrm{w}} (G _ {1}, G _ {2}) \geqslant \epsilon \right\} \leqslant 1 - \exp \left(- M \frac {\epsilon^ {2}}{\theta^ {2}}\right)\tag{41}
$$

式中： $: \theta$ 为随机变量支持空间 $\pmb { { \Psi } } _ { \hat { \imath } } ^ { 2 }$ 的直径。

由决策者给定模糊集的置信度水平 ε，本文取0.95。ϵ 和 θ 可以分别通过式（42）和式（43）计算得到<sup>［36］</sup>。

$$
\epsilon = \theta \sqrt {\frac {2}{M} \ln \left(\frac {1}{1 - \varepsilon}\right)}\tag{42}
$$

$$
\theta = \min _ {\lambda \geqslant 0} 2 \sqrt {\frac {1}{2 \lambda} \left[ 1 + \ln \left[ \frac {1}{M} \sum_ {\rho = 1} ^ {M} \exp \left(\lambda \| \boldsymbol {\xi} _ {\rho} - \hat {\boldsymbol {\xi}} \|\right) \right] \right]}
$$

式中： $\hat { \xi }$ 为样本均值，即 $\hat { \xi } { = } \sum _ { \rho = 1 } ^ { M } ( \xi _ { \rho } / M ) ; \lambda$ 为变量。

（43）

## 2 基于数据模型双驱动的光伏发电数据生成算法

对于新建的微电网优化调度系统，面临的主要挑战是历史数据的缺乏。而上述DRO模型决策结果依赖于充足且准确的电力数据支撑。因此，使用短期历史光伏发电数据进行训练，并利用大量历史气象数据作为输入，结合基于学习的算法和光伏发电机理模型，生成可靠的光伏发电数据，以解决新建电站光伏发电数据匮乏的问题。

## 2. 1　光伏发电机理模型

根据文献［37］，光伏发电功率的计算公式如式（44）所示。

$$
P _ {\mathrm{PV}} = \left[ 1 + \mu (T _ {\mathrm{c}} - T _ {\mathrm{STC}}) \right] \frac {\Gamma_ {\mathrm{c}}}{\Gamma_ {\mathrm{STC}}} P _ {\mathrm{STC}}\tag{44}
$$

式中： $P _ { \mathrm { P V } }$ 为光伏发电功率； $; \mu$ 为功率温度系数； $T _ { \mathrm { c } }$ 、$\boldsymbol { { \Gamma } } _ { \mathrm { { c } } }$ 分别为光伏设备表面实际温度、实际工况下的光照强度； $T _ { \mathrm { S T C } } , \Gamma _ { \mathrm { S T C } }$ 分别为标准条件下光伏设备表面温度、光照强度； $P _ { \mathrm { { s r c } } }$ 为光伏设备在标准测试条件下的额定输出功率。

## 2. 2　数据模型双驱动算法

由于实际发电量主要受 $T _ { \mathrm { c } }$ 和 $\varGamma _ { \mathrm { c } }$ 的影响，而它们的历史数据在光伏发电机理模型中难以获得。本文利用更容易获取的历史气象数据，采用基于学习的方法来估计光伏发电模型的 $T _ { \mathrm { { c } } }$ 和 $\varGamma _ { \mathrm { c } }$ 。

如 图 1 所 示 ，本 文 使 用 卷 积 神 经 网 络（convolutional neural network，CNN）作 为 主 要 算法，其可以使用较少的参数量获取更宽的感知范围，从而可以更好地拟合历史气象数据特征与光伏发电模型间的关系。

![](images/4a01840eb5a3b29a66a4306450f230f626d8541c85c708ed3fd14bdd2cddd48b.jpg)  
图1 算法结构图  
Fig. 1 Structure diagram of algorithm

本文以真实的短期气象数据作为输入，短期光伏发电数据作为标签，由2个CNN层和1个全连接层组成的神经网络进行前向传播。在这个过程中，数据经过CNN层和ReLU激活函数处理，提取数据的特征信息，然后，传递到全连接层进行特征组合和输出。随后，神经网络输出的光伏发电模型参数输入到光伏发电功率计算公式（44）中，生成最终的光伏发电数据。生成的光伏发电数据与短期光伏发电数据不同，使用 Huber损失函数 $F _ { \mathrm { H u b e r } } ( \cdot )$ 计算损失，如式（45）所示；然后，通过反向传播并更新网络参数以降低损失。通过多次训练迭代直至模型收敛，从而实现有效的光伏发电数据生成。

$$
F _ {\text { Huber }} (\sigma , f) = \left\{ \begin{array}{l l} \frac {1}{2} (\sigma - f) ^ {2} & | \sigma - f | \leqslant \chi \\ \chi | \sigma - f | - \frac {1}{2} \chi^ {2} & | \sigma - f | > \chi \end{array} \right.\tag{45}
$$

式中： $\sigma$ 为真实值 $; f$ 为生成数据值； $; \chi$ 为超参数。

光伏发电数据生成结果的准确度直接影响优化调度结果，对其进行精度分析是必要的。气象状况多变，可能导致生成的光伏发电数据存在异常情况，而平均绝对误差（mean absolute deviation，MAE）衡量了预测值与真实值之间的平均绝对距离，MAE更加具有鲁棒性，对异常值不敏感。因此，选用平均绝对误差衡量光伏发电数据精确度，计算公式如式

（46）所示。

$$
I _ {\mathrm{MAE}} = \frac {1}{N} \sum_ {o = 1} ^ {N} | \sigma - f _ {o} |\tag{46}
$$

式中 $: f _ { o }$ 为第 $o$ 个生成数据值；N为生成数据的个数。

## 3 算法求解

上述 DRO模型针对源荷不确定性导致的半无限 规 划（semi-infinite programming，SIP）问 题 进 行了处理，但 min-max-min三阶段 DRO问题仍是一个不能直接求解的形式。为了解决上述问题，通过线性决策规则和强对偶理论分别对等式约束和不等式约束进行重构，从而将该问题转化为一个易于 处 理 的 混 合 整 数 线 性 规 划（mixed-integer linearprogramming，MILP）问题。具体求解流程如附录B所示。

## 3. 1　线性决策规则和不等式约束重构

针对DRO问题，本文采用具有可扩展性的线性决策规则进行近似处理。该线性决策规则是关于所有不确定变量的仿射函数，可表示决策变量和不确定量之间的耦合关系，具体为：

$$
\mathbf {y} _ {t} \left(\boldsymbol {\xi} _ {\hat {t}}\right) = \boldsymbol {\Lambda} _ {t} \boldsymbol {\xi} _ {\hat {t}} \quad \forall t = 1, 2, \dots , N _ {\mathrm{T}}\tag{47}
$$

式中 $: \pmb { \Lambda } _ { i }$ 为向量 $\xi _ { i }$ 在t时刻的系数矩阵。

由此推导出DRO问题的重构形式如式(48)所示（详细推导过程见附录 ）。

$$
\left\{ \begin{array}{l} Z _ {1, t} - \pi_ {t} ^ {\mathrm{T}} h _ {1, t} \geqslant D _ {t} x _ {t} \\ Z _ {2, t} + \pi_ {t} ^ {\mathrm{T}} h _ {2, t} = 0 \\ \pi_ {t} ^ {\mathrm{T}} \geqslant 0 \\ \forall t = 1, 2, \dots , N _ {\mathrm{T}} \end{array} \right.\tag{48}
$$

式中： $Z _ { 1 , t \setminus } , Z _ { 2 , i }$ 为 t时刻决策变量对应的线性决策规则的系数向量； $\mathbf { \rho } : \pi _ { t }$ 为对偶变量； $; h _ { 1 , t } , h _ { 2 , t }$ 分别为边界范围向量、不确定量的系数。

## 3. 2　等式约束重构

对于等式约束，亦可使用对偶理论重构等式约束。然而，对偶理论会引入大量的对偶变量，并导致计算负担。为了减少计算负担，将等式约束式（37）重构为其等效形式<sup>［15］</sup>，如式（49）所示（详细推导过程见附录C）。

$$
\left\{ \begin{array}{l} \boldsymbol {\alpha} _ {t} \boldsymbol {x} _ {t} + \boldsymbol {g} _ {0, t} \boldsymbol {e} = \boldsymbol {d} _ {t} \\ \boldsymbol {g} _ {1, t} = 0 \\ \forall t = 1, 2, \dots , N _ {\mathrm{T}} \end{array} \right.\tag{49}
$$

式中： $g _ { 0 , t \setminus g _ { 1 , } }$ 为系数矩阵； $; e$ 为元素全为1的向量。

## 3. 3　目标函数重构

在 决 策 规 则 式（47）下 ，目 标 函 数 式（36）中 的 函 数 $\sum _ { t = 1 } ^ { N _ { \mathbb { T } } } \pmb { q } _ { t } ^ { \mathrm { \scriptscriptstyle T } } \pmb { y } _ { t } ( \pmb { \xi } _ { \hat { t } } )$ 可 表 示 为 $\pmb q ^ { \operatorname { T } } \pmb \xi$ ，其 中 ， $\xi =$ $\pmb { \xi } _ { \hat { \imath } = \hat { N } _ { \mathrm { T } } } \bigg ( \hat { N } _ { \mathrm { T } } = \sum _ { \tau = 1 } ^ { N _ { \mathrm { T } } } N _ { \tau } \bigg )$ ，为不确定量，q为系数向量。构建 DRO 模型的目的是寻找一个可根据模糊集得到的最坏情况分布，并且式（36）中的 $\operatorname* { s u p } _ { \boldsymbol { G } \in \boldsymbol { O } } E _ { \boldsymbol { G } } [ \boldsymbol { q } ^ { \mathrm { T } } \boldsymbol { \xi } ]$ 被强对偶理论重构为有限维凸规划。根据文献［18］中的定理，将 DRO 模型重构为如式（50）和式（51）所示的形式（详细推导过程见附录C）。

（50）

$$
\begin{array}{c} \min \sum_ {t = 1} ^ {N _ {\mathrm{T}}} (\boldsymbol {p} _ {t} ^ {\mathrm{T}} \boldsymbol {x} _ {t}) + B \epsilon + \frac {1}{M} \sum_ {\rho = 1} ^ {M} v _ {\rho} \\ \left\{ \begin{array}{l} \left\langle \boldsymbol {q} ^ {\mathrm{T}} - A _ {N _ {\mathrm{T}}, \rho} ^ {\mathrm{T}} \boldsymbol {h} _ {2, t}, \boldsymbol {\xi} _ {\rho} \right\rangle + A _ {N _ {\mathrm{T}}, \rho} ^ {\mathrm{T}} \boldsymbol {h} _ {1, t} \leqslant v _ {\rho} \\ \| \boldsymbol {q} ^ {\mathrm{T}} - A _ {N _ {\mathrm{T}}, \rho} ^ {\mathrm{T}} \boldsymbol {h} _ {2, t} \| \leqslant B \\ A _ {N _ {\mathrm{T}}, \rho} ^ {\mathrm{T}} \geqslant 0 \\ \boldsymbol {\alpha} _ {t} \boldsymbol {x} _ {t} + \boldsymbol {g} _ {0, t} \boldsymbol {e} = d _ {t} \\ \boldsymbol {g} _ {1, t} = 0 \\ Z _ {1, t} - \boldsymbol {\pi} _ {t} ^ {\mathrm{T}} \boldsymbol {h} _ {1, t} \geqslant D _ {t} \boldsymbol {x} _ {t} \\ Z _ {2, t} + \boldsymbol {\pi} _ {t} ^ {\mathrm{T}} \boldsymbol {h} _ {2, t} = 0 \\ \boldsymbol {\pi} _ {t} ^ {\mathrm{T}} \geqslant 0 \\ \forall \rho = 1, 2, \dots , M \\ \forall t = 1, 2, \dots , N _ {\mathrm{T}} \end{array} \right. \end{array}\tag{51}
$$

式中： $A _ { N _ { \mathrm { T } } , \rho } ^ { \mathrm { ~ T ~ } }$ 为时间N<sub>T</sub>和样本 $\rho$ 的对偶变量；B为拉格朗日乘子 $; \upsilon _ { \rho }$ 为经验辅助变量；⋅，⋅ 为表示点积的数学符号。

## 4 算例分析

本文采用 Python3.6的开发环境对光伏发电机理 模 型 进 行 训 练 ，系 统 环 境 为 Intel Core i5-12500H，16 GB 内 存 。 同 时 ，采 用 MATLABR2020b 与 Gurobi 求 解 该 优 化 问 题 ，以 IEEE 33 节点 系 统 为 例 验 证 本 文 模 型 及 算 法 的 有 效 性 。IEEE 33节点系统如图1所示。

## 4. 1　光伏发电数据生成结果分析

将本文所提出的方法与长短期记忆（long short-term memory，LSTM）和梅森旋转矩阵 2 种数据生成方法进行对比，以证明其有效性，对比结果如表1和附录D图D1所示。

表1 不同方法生成数据的对比  
Table 1 Comparison of data generated by different methods

<table><tr><td rowspan="2">方法</td><td colspan="3">MAE/kW</td><td colspan="2">成本/(元·kW-1)</td></tr><tr><td>晴天</td><td>阴雨天</td><td>剧烈天气变化</td><td>真实数据</td><td>生成数据</td></tr><tr><td>本文方法</td><td>21.38</td><td>15.56</td><td>29.21</td><td>16 536.22</td><td>17 700.69</td></tr><tr><td>LSTM方法</td><td>31.47</td><td>21.42</td><td>27.89</td><td></td><td></td></tr><tr><td>梅森旋转矩阵方法</td><td>16.71</td><td>8.95</td><td>17.28</td><td></td><td></td></tr></table>

本文数据来自2022至2023年美国亚利桑那州立大学凤凰城校区的可再生能源数据集和美国国家环境信息中心全球历史气候网络数据集。在进行数据预处理时，首先，统一对数据进行归一化处理，然后，直接删除缺失值和异常值，以确保数据的连续性和完整性，使得模型训练更为稳定。

依据经验从数据集中选取 90组历史光伏发电数据，使用其中 60组数据作为短期数据来训练算法，30组数据作为验证。此外，将收集到的2022至2023年的气象数据作为算法的输入数据来生成光伏发电数据。在过滤掉气象数据中的部分真实特征和高度近似的样本后，生成后的整个数据集共包含292组光伏发电数据。这些数据包括32种气象特征和24 h的光伏发电分时数据。具体地，这32种气象特征包括9种晴天特征、12种阴雨天特征和11种剧烈天气变化特征，如图2所示。

以短期数据结合光伏发电模型的数据模型双驱动算法预测的光伏发电功率曲线以及所有负荷节点的预测曲线如图 2所示。其中，负荷预测值是以均值为历史数据期望值、标准差为 0.1的正态分布所生成的随机数。

从附录D图D1可以看出，在特征提取方面，相比于单一的学习方法和统计方法，本文使用的数据生成方法更加有效，尤其是在晴天和阴雨天的气象条件下。总体而言，本文根据多变的气象数据所生成数据的MAE值均在可接受范围内。但本文所提方法的MAE值优于LSTM方法而劣于梅森旋转矩阵方法。显然，这是由于梅森旋转矩阵方法仅在设定的标准差内基于历史数据的气象特征生成数据，没有考虑未来气象状况，具有一定的随机性和决策者的主观性。而 LSTM 方法具有较好的动态捕捉能力，在剧烈天气变化特征捕捉方面表现较好。采用本文所提方法生成的数据得到的成本比所有真实数据得到的成本更高，这表明根据气象数据生成的数据考虑了新建电网未来更广泛的应用场景，使优化结果具有更强的鲁棒性。

![](images/c0cdf6e8dc1f0f3626e41d39a0a407a077f1850ce397cc8fd6a21b8e27ff65b8.jpg)  
特征 特征 特征特征4; 特征5; 特征6;特征7; 特征8; 特征9。

(a) 晴天9种特征曲线  
![](images/d9b8941a92cc4dc8739c1fc376257759c7d511670fd4d777451b2ebd811628c0.jpg)  
(b) 晴天时的预测曲线

![](images/53f775c303dca1d60d4db421693d634b3fe2b6ae96f4aa1382412cccbcb6a996.jpg)  
特征1; 特征2; 特征3; 特征4; 特征5; 特征6; 特征7; 特征8; 特征9; 特征10; 特征11; 特征12。

![](images/db6fae48529e0d9d19c4956a28017685946a5352bc02e138c0933ab9d9c8d491.jpg)  
(d) 阴雨天时的预测曲线

(c) 阴雨天12种特征曲线  
![](images/8185ae8d77a4d57865d06b645d82681d68ac806fa120d69c8d695baa4569392d.jpg)  
特征1; 特征2; 特征3; 特征4; 特征5; 特征6; 特征7; 特征8; 特征9; 特征10; 特征11。

![](images/797119ed76d79f70aeb3b622bf4a4f6cac269ae929f13f7734e52526b52618b2.jpg)  
(e) 剧烈天气变化11种特征曲线  
(f) 剧烈天气变化时的预测曲线

![](images/8ec8597152abb809b8d5f75865ea5da30997afe9d3a952486ebda0575b4ed500.jpg)  
(g) 负荷预测曲线  
图2 特征数据与预测数据  
Fig. 2 Feature data and predicted data

## 4. 2　不同算法下的优化结果对比

根据真实气象特征将微电网运行场景分为晴天、阴雨天和剧烈天气变化3种气象情况进行分析。同时，为验证本文考虑源荷不确定性DRO算法的优越性，在上述 3种气象条件下对 SO、RO和 DRO算法进行对比分析。微电网运行参数和日前交易电价分别如附录 D表 D1、表 D2所示。不同算法得到的微电网运行成本和时间分别如表2和表3所示。

表2 不同算法的运行成本对比  
Table 2 Comparison of operation costs among different algorithms

<table><tr><td rowspan="2">气象条件</td><td rowspan="2">样本数量/个</td><td colspan="3">成本/(元·kW-1)</td></tr><tr><td>SO</td><td>DRO</td><td>RO</td></tr><tr><td rowspan="3">晴天</td><td>9</td><td>12 330.20</td><td>15 348.06</td><td>15 976.32</td></tr><tr><td>100</td><td>11 877.19</td><td>16 572.58</td><td>19 446.00</td></tr><tr><td>210</td><td>11 814.06</td><td>16 532.00</td><td>19 196.21</td></tr><tr><td rowspan="3">阴雨天</td><td>12</td><td>18 366.59</td><td>21 909.83</td><td>23 737.32</td></tr><tr><td>24</td><td>18 392.09</td><td>22 198.95</td><td>24 230.24</td></tr><tr><td>40</td><td>18 275.27</td><td>22 520.48</td><td>24 685.87</td></tr><tr><td rowspan="3">剧烈天气变化</td><td>11</td><td>14 813.26</td><td>18 411.73</td><td>21 749.55</td></tr><tr><td>22</td><td>14 549.94</td><td>18 347.78</td><td>21 959.62</td></tr><tr><td>42</td><td>14 491.00</td><td>18 953.86</td><td>23 493.13</td></tr></table>

表3 不同算法的运行时间对比

Table 3 Comparison of operation time among different algorithms

<table><tr><td rowspan="2">气象条件</td><td rowspan="2">样本数量/个</td><td colspan="3">求解时间/s</td></tr><tr><td>SO</td><td>DRO</td><td>RO</td></tr><tr><td rowspan="3">晴天</td><td>9</td><td>&gt;10 000</td><td>982</td><td>565</td></tr><tr><td>100</td><td>&gt;50 000</td><td>3 295</td><td>1 070</td></tr><tr><td>210</td><td>&gt;100 000</td><td>11 680</td><td>12 572</td></tr><tr><td rowspan="3">阴雨天</td><td>12</td><td>&gt;10 000</td><td>571</td><td>600</td></tr><tr><td>24</td><td>&gt;10 000</td><td>815</td><td>955</td></tr><tr><td>40</td><td>&gt;10 000</td><td>590</td><td>856</td></tr><tr><td rowspan="3">剧烈天气变化</td><td>11</td><td>&gt;100 000</td><td>6 388</td><td>1 525</td></tr><tr><td>22</td><td>&gt;100 000</td><td>7 788</td><td>1 005</td></tr><tr><td>42</td><td>&gt;100 000</td><td>15 356</td><td>2 670</td></tr></table>

由表 及表 的优化结果和求解时间可知，与SO算法相比，DRO得到的结果具有较高的鲁棒性，虽然DRO算法的调度成本更高，但求解耗时远远低于SO，并且这种时间上的差距会随着数据量的增加呈指数级上升，而这种情况是日前优化调度不能容忍的。此外，与传统 RO 算法相比，DRO 算法降低了解的保守性，实现了更低的调度成本，尤其在剧烈天气变化时，相比于 RO 算法，DRO 算法得到的成本将减少约 20%。在 3种气象条件下，由于阴雨天光照不充足，日平均光伏发电功率仅有晴天的 1/2储能1放电功率; 储能2充电功率; 储能2放电功率。

及以下，需要从主网和微型燃气轮机获取更多的电能，以维持系统平衡，在阴雨天发电成本也更高。

## 4. 3　不同气象特征数据的优化结果分析

图3至图5展示了采用DRO算法得到的微电网在不同气象条件下的运行结果。其中，图 3、图 4、图 5分别为晴天、阴雨天和剧烈天气变化 3种气象条件下的运行结果，包括微电网向配电网购电、售电的功率（购电为正，售电为负），储能的充放电功率（充电为正，售电为负）和微型燃气轮机的输出有功功率，以及需求响应前后的负荷、空调功率以及室内平均气温。在3种气象条件下，1\~6 h及21\~24 h的光伏发电功率均为 0 kW。此时，微电网无法从光伏设备获取电能，必须依赖微型燃气轮机、储能及配电网来满足电能需求。

空调功率; 需求响应后负荷; 需求响应前负荷。  
空调功率 需求响应后负荷 需求响应前负荷  
![](images/e465135168b409d83051fcba4c6b5ea92f5588ac44aa967f4580b95a6c87c861.jpg)

(a) 需求响应负荷与可控分布式电源运行结果  
![](images/1eb18b7e19bc39cf2c479fe91550f806c180bfff2417f998ad9a11a4d8e6bef1.jpg)  
(b) 储能与配电网购售电运行结果  
图3 晴天时微电网运行结果  
Fig. 3 Operation results of microgrid on sunny days

图3（a）展示了晴天时2种需求响应负荷的削峰填谷能力，可转移负荷在用电高峰时段减少运行，将8\~11 h、16\~22 h 的 用 电 需 求 分 配 至 1\~7 h、12\~17 h、23\~24 h的用电低峰时段，从而提升微电网应对负荷高峰和潜在电力短缺的能力。在阴雨天时，如图 4（a）所示，用电需求从 8\~11 h、16\~22 h转移至 、 ；在剧烈天气变化时，如图 （）所示，用电需求从 8\~9 h、15\~22 h 转移至 1\~7 h、12\~14 h、23\~24 h。而空调作为典型的可中断负荷，在满足人体舒适度且室温保持在设定值 20\~

![](images/db94ba848ad0d00e310e1dac70f1470f59c312915c6187f91b33dfcabc024f63.jpg)  
室内温度; 微型燃气轮机输出有功功率;  
空调功率; 需求响应后负荷; 需求响应前负荷。

(a) 需求响应负荷与可控分布式电源运行结果  
![](images/18f48b8c90316ae218b9febae5ab76c7b972c837e9a621ad0fad0d8d4c9b7c97.jpg)  
(b) 储能与配电网购售电运行结果  
图4 阴雨天时微电网运行结果

Fig. 4 Operation results of microgrid on rainy days  
![](images/65c0108e07d216199c72ceb58d8de10905fa1dac03fe58b0cafb6d1a4bbce7bd.jpg)

需求响应负荷与可控分布式电源 行结果  
![](images/7cde4457e6a23183cdeb2874ab21a0cc468f0b272bb104c33cd4b0f2b0113a22.jpg)  
储能与配电网购售电运行结果  
图5 剧烈天气变化时微电网运行结果  
Fig. 5 Operation results of microgrid with drastic weather change

28 ℃之间时，在3种天气条件下整个运行周期内通过增加中断次数来减少运行成本，分别如图 3（a）、图 4（a）、图 5（a）所示。可见，通过需求响应负荷灵活调节微电网的调度计划非常有潜力。

在晴天时，如图 3（a）所示，当上游电网阶梯电价低于微型燃气轮机的发电成本时，微型燃气轮机在1\~7 h和23\~24 h时以低功率运行；在其余时段，微型燃气轮机以较高功率运行，根据电力供需情况，向上游电网售电或减少购电，从而有效降低运行成本。为了应对剧烈变化的天气，如图 5（a）所示，微电网仅在 15\~17 h 售电，微型燃气轮机发电结果与晴天时类似。而阴雨天由于缺乏足够的光伏发电功率支持，如图4（a）所示，微电网在13\~17 h仍需向电网购电，没有多余电量向电网售电。

从图 3（b）可以看出，在晴天时，由于分时电价机制引导作用，储能在夜间低电价时段进行充电，在用电高峰时段进行放电，可以及时响应电价，实现削峰填谷效果。在阴雨天和剧烈天气变化时，储能不仅在夜晚低电价时段进行充电，还能在白天非用电高峰时段进行充电。因此，系统可以减少购买高成本的上游电网功率，以应对接下来一段时间内光伏发电功率不足或用电高峰的情况，具体运行结果如图4（b）和图5（b）所示。

## 4. 4　灵敏度分析

本 节 将 基 于 3 种 气 象 条 件 的 不 同 样 本 ，对Wasserstein半径ϵ、置信度ε的影响进行对比分析。

实际上，置信度 ε的选择主要取决于决策者对于优化结果的容忍度，本文将Wasserstein球的置信度设置为 0.95。由于半径 ϵ对模型性能有重要影响，ε的选择过于保守，使得DRO无法在数据量合理的情况下获得比传统 RO明显的优势，本文通过数值算法估计其值。同时，本文分别在表 4和附录 D图D2中对不同半径及置信度下的优化结果进行对比分析。

表4 不同情况下Wasserstein球半径的对比  
Table 4 Comparison of Wasserstein sphere radius under different conditions

<table><tr><td rowspan="2">气象条件</td><td rowspan="2">样本量/个</td><td colspan="6">Wasserstein球半径</td></tr><tr><td>ε=0</td><td>ε=0.01</td><td>ε=0.50</td><td>ε=0.80</td><td>ε=0.95</td><td>ε=0.99</td></tr><tr><td rowspan="3">晴天</td><td>9</td><td>0</td><td>36.48</td><td>302.96</td><td>461.65</td><td>629.84</td><td>780.91</td></tr><tr><td>100</td><td>0</td><td>14.26</td><td>118.45</td><td>180.50</td><td>246.26</td><td>305.32</td></tr><tr><td>210</td><td>0</td><td>13.85</td><td>115.05</td><td>175.31</td><td>239.19</td><td>296.55</td></tr><tr><td rowspan="3">阴雨天</td><td>12</td><td>0</td><td>33.36</td><td>277.07</td><td>422.20</td><td>576.01</td><td>714.17</td></tr><tr><td>24</td><td>0</td><td>28.91</td><td>240.11</td><td>365.88</td><td>499.17</td><td>618.90</td></tr><tr><td>40</td><td>0</td><td>22.43</td><td>186.29</td><td>283.87</td><td>387.28</td><td>480.17</td></tr><tr><td rowspan="3">剧烈天气变化</td><td>11</td><td>0</td><td>42.88</td><td>356.09</td><td>542.61</td><td>740.29</td><td>917.85</td></tr><tr><td>22</td><td>0</td><td>30.31</td><td>251.75</td><td>383.61</td><td>524.26</td><td>648.90</td></tr><tr><td>42</td><td>0</td><td>21.98</td><td>182.53</td><td>278.14</td><td>379.47</td><td>470.49</td></tr></table>

由表4可知，同一气象相同样本下，随着置信度ε的增加，Wasserstein球半径 ϵ逐渐增加；同一气象不同样本下，随着样本数量增加，Wasserstein球半径ϵ逐渐减小。这验证了Wasserstein模糊集历史数据越多，ϵ越小，经验分布越接近真实分布的特性。因此，一个合适的置信度至关重要。

从附录 D图 D2可以看出，在 3种气象条件下，不同样本数量下DRO算法得到的成本随着置信度水平的增大而逐渐增加，但它们总介于SO和RO之间。尤其是置信水平为 0时，根据 Wasserstein距离的性质，模糊集退化为只包含经验分布的集合。因此，DRO算法的成本等于SO算法。而当置信水平为 时， 算法的成本接近于 ，但即使置信水平非常大（0.99）时仍小于RO。原因是根据式（40）确定的模糊集有界，模糊集中最坏情况分布的保守性低于不确定性集中最坏情况的保守性，DRO算法的成本比RO算法要更低。

## 5 结语

本文针对新建微电网数据稀缺和源荷两侧的不确定性问题，提出了基于数据模型双驱动的 算法，对日前微电网进行优化调度，并在改进的IEEE33节点系统中进行了仿真分析。所得结论如下：

1）基于数据模型双驱动学习算法生成数据的方法，不仅可以利用更易获得的历史气象信息解决新建电站数据稀缺的问题，而且可以提升数据的真实性，并增强优化算法结果的可靠性。

2）相 较 于 仅 采 用 有 限 历 史 数 据 构 成 的Wasserstein 模糊集，基于数据模型双驱动的 DRO算法，可以更准确地刻画源荷的波动特征，通过更精确的模糊集降低优化结果的保守性，从而降低系统的运行成本。

本研究对具有潮流约束和源荷两侧不确定性的微电网进行了系统建模，并有效解决了数据稀缺及不确定性问题，提高了优化结果的真实性与鲁棒性。需要指出的是，由于负荷的复杂性和多样性，本文未考虑负荷的不确定性，下一步将以此为研究基础，进一步探讨网侧拓扑的不确定性以及分布式可再生能源、常规电源及储能之间的互补性，以减小微电网运行规模，提升求解效率和供电可靠性。

本文研究还得到国家自然科学基金项目（62203386）的资助，特此感谢！

附录见本刊网络版（http：//www.aeps-info.com/aeps/ch/index.aspx），扫英文摘要后二维码可以阅读网络全文。

## 参 考 文 献

［1］国家能源局 .能源转型步伐加快，我国风电太阳能发电装机超 11 亿 千 瓦［EB/OL］.（2024-04-26）［2024-05-14］. https：//www. nea.gov.cn/2024-04/26/c\_1310772757.htm. National Energy Administration. The pace of energy transformation accelerated， and China’s installed wind and solar power generation exceeded 1.1 billion kilowatts［EB/OL］.（2024- 04-26）［2024-05-14］. https：//www. nea. gov. cn/2024-04/26/c\_ 1310772757.htm.

［ ］林舜江，冯祥勇，梁炜焜，等 新能源电力系统不确定优化调度方法研究现状及展望［J］.电力系统自动化，2024，48（10）：20-41.LIN Shunjiang， FENG Xiangyong， LIANG Weikun， et al.Research status and prospect of uncertain optimal dispatchmethods for renewable energy power systems［J］. Automation ofElectric Power Systems，2024，48（10）：20-41.

［3］MU C X， SHI Y K， XU N， et al. Multi-objective intervaoptimization dispatch of microgrid via deep reinforcement learning［J］. IEEE Transactions on Smart Grid，2024，15（3）：2957-2970.

［4］陈池瑶，苗世洪，姚福星，等.基于多智能体算法的多微电网-配电网分层协同调度策略［J］.电力系统自动化，2023，47（10）：57-65.CHEN Chiyao， MIAO Shihong， YAO Fuxing， et al.Hierarchical cooperative dispatching strategy of multi-microgridand distribution networks based on multi-agent algorithm［J］.Automation of Electric Power Systems，2023，47（10）：57-65.

［5］鲁卓欣，徐潇源，严正，等 .不确定性环境下数据驱动的电力系统优化调度方法综述［J］. 电力系统自动化，2020，44（21）：172-183.LU Zhuoxin， XU Xiaoyuan， YAN Zheng， et al. Overview ondata-driven optimal scheduling methods of power system inuncertain environment ［J］. Automation of Electric PowerSystems，2020，44（21）：172-183.

［6］TANG Y G， YANG K， ZHANG S J， et al. Photovoltaic

power forecasting： a dual-attention gated recurrent unit framework incorporating weather clustering and transfer learning strategy［J］. Engineering Applications of Artificial Intelligence， 2024，130：107691.

［7］ZHANG X S，DING T，MU C G， et al. Dual stochastic dual dynamic programming for multi-stage economic dispatch with renewable energy and thermal energy storage ［J］. IEEE Transactions on Power Systems，2024，39（2）：3725-3737.

［8］CAO Y，MU Y F，JIA H J， et al. A multi-objective stochastic optimization approach for planning a multi-energy microgrid considering unscheduled islanded operation ［J］. IEEE Transactions on Sustainable Energy，2024，15（2）：1300-1314.

［9］魏梅芳，吴燕，黎跃龙，等 .基于分布鲁棒优化的微电网日前经济运行模型与求解方法［J］.电力系统及其自动化学报，2022，34（12）：81-90.WEI Meifang， WU Yan， LI Yuelong， et al. Day-aheadeconomic operation model of microgrid and its solving methodbased on distributed robust optimization［J］. Proceedings of theCSU-EPSA，2022，34（12）：81-90.

［10］QIU H F，LIU P X，GU W， et al. Incorporating data-drivendemand-price uncertainty correlations into microgrid optimaldispatch［J］. IEEE Transactions on Smart Grid， 2024， 15（3）：2804-2818.

［11］ZHONG J J， LI Y， CAO Y J， et al. Robust coordinatedoptimization with adaptive uncertainty set for a multi-energymicrogrid ［J］. IEEE Transactions on Sustainable Energy，2023，14（1）：111-124.

［12］赵毅，王维庆，闫斯哲 .考虑阶梯型碳交易的风光储联合系统分布鲁棒优化调度［J］.电力系统保护与控制，2023，51（6）：127-136.ZHAO Yi， WANG Weiqing， YAN Sizhe. Distributionallyrobust optimization scheduling of a joint wind-solar-storagesystem considering step-type carbon trading［J］. Power SystemProtection and Control，2023，51（6）：127-136.

［13］吴孟雪，房方.计及风光不确定性的电-热-氢综合能源系统分布鲁棒优化［J］. 电工技术学报，2023，38（13）：3473-3485.WU Mengxue， FANG Fang. Distributionally robustoptimization of electricity-heat-hydrogen integrated energysystem with wind and solar uncertainties［J］. Transactions ofChina Electrotechnical Society，2023，38（13）：3473-3485.

［14］曹金声，曾君，刘俊峰，等.考虑极限场景的并网型微电网分布鲁棒优化方法［J］.电力系统自动化，2022，46（7）：50-59.CAO Jinsheng， ZENG Jun， LIU Junfeng， et al.Distributionally robust optimization method for grid-connectedmicrogrid considering extreme scenarios［J］. Automation ofElectric Power Systems，2022，46（7）：50-59.

［15］LIU S，GUO F H，WU X， et al. A distributed secure and robust power management framework for more electric aircraft［J/ OL］. IEEE Transactions on Transportation Electrification ［2024-05-10］. https：//ieeexplore.ieee.org/document/10433713.

［16］MOHAJERIN ESFAHANI P， KUHN D. Data-drivendistributionally robust optimization using the Wassersteinmetric： performance guarantees and tractable reformulations［J］Mathematical Programming，2018，171（1）：115-166.

［17］YANG L F， YANG Y， CHEN G， et al. Distributionally robust framework and its approximations based on vector and region split for self-scheduling of generation companies［J］. IEEE Transactions on Industrial Informatics，2022，18（8）： 5231-5241.

［18］李运鸿，徐潇源，严正.基于生成对抗网络的独立微电网光-储容量分布鲁棒优化配置［J］.电力系统自动化，2023，47（7）：51-62.LI Yunhong， XU Xiaoyuan， YAN Zheng. Distributionallyrobust optimal allocation for capacity distribution of photovoltaicand energy storage units in standalone microgrid based ongenerative adversarial network ［J］. Automation of ElectricPower Systems，2023，47（7）：51-62.

［19］朱佳男，艾芊，李嘉媚 .基于分布鲁棒优化的广义共享储能容量配置方法［J］.电力系统自动化，2024，48（8）：185-194.ZHU Jianan， AI Qian， LI Jiamei. Capacity allocation methodfor generalized shared energy storage based on distributionallyrobust optimization［J］. Automation of Electric Power Systems，2024，48（8）：185-194.

［20］李鸿，朱继忠，董瀚江 .考虑协变量因素的多能微电网两阶段 分布鲁棒优化调度［J/OL］.中国电机工程学报［2024-05-10］. http：//kns. cnki. net/kcms/detail/11.2107. TM. 20240507.2003. 012.html. LI Hong， ZHU Jizhong， DONG Hanjiang. Two-stage distributionally robust optimization scheduling for multi-energy microgrid considering covariate factors［J/OL］. Proceedings of the CSEE［2024-05-10］. http：//kns. cnki. net/kcms/detail/11. 2107.TM.20240507.2003.012.html.

［21］LI L Y，NING C，QIU H F， et al. Online data-stream-driven distributionally robust optimal energy management for hydrogenbased multimicrogrids［J］. IEEE Transactions on Industrial Informatics，2024，20（3）：4370-4384.

［22］ZHOU A P，YANG M，WU T， et al. Distributionally robustenergy management for islanded microgrids with variablemoment information： an MISOCP approach ［J］. IEEETransactions on Smart Grid，2023，14（5）：3668-3680.

［23］SHEN F F， ZHENG X D， LYU M C， et al. Transactiveenergy-based sequential load restoration of distribution systemswith networked microgrids under uncertainty ［J］. IEEETransactions on Smart Grid，2024，15（3）：2601-2613.

［24］WANG Y B， DONG W， YANG Q. Multi-stage optimal energy management of multi-energy microgrid in deregulated electricity markets［J］. Applied Energy，2022，310：118528.

［25］MAYER M J， GRÓF G. Extensive comparison of physicalmodels for photovoltaic power forecasting［J］. Applied Energy，2021，283：116239.

［26］LEI Y，WANG D，JIA H J， et al. Multi-objective stochastic expansion planning based on multi-dimensional correlation scenario generation method for regional integrated energy system integrated renewable energy ［J］. Applied Energy， 2020，276：115395.

［27］陈艳波，田昊欣，刘宇翔，等.计及电动汽车需求响应的高速公路服务区光储充鲁棒优化配置［J/OL］. 中国电机工程学报［2024-06-05］. https：//doi. org/10.13334/j. 0258-8013. pcsee.

231850. CHEN Yanbo， TIAN Haoxin， LIU Yuxiang， et al. Robust optimization configuration of photovoltaic-energy storagecharging integrated system in expressway service area considering demand response of electric vehicles ［J/OL］. Proceedings of the CSEE［2024-06-05］. https：//doi. org/10. 13334/j.0258-8013.pcsee.231850.

［28］高海淑，张玉敏，吉兴全，等.基于场景聚类的主动配电网分布鲁棒综合优化［J］.电力系统自动化，2020，44（21）：32-41.GAO Haishu， ZHANG Yumin， JI Xingquan， et al. Scenarioclustering based distributionally robust comprehensiveoptimization of active distribution network［J］. Automation ofElectric Power Systems，2020，44（21）：32-41.

［29］贾晓强，杨永标，杜姣，等.气候变化条件下基于智能预测模型的虚拟电厂不确定性运行优化研究［J］.发电技术，2023，44（6）：790-799.JIA Xiaoqiang， YANG Yongbiao， DU Jiao， et al. Study onuncertainty operation optimization of virtual power plant basedon intelligent prediction model under climate change［J］. PowerGeneration Technology，2023，44（6）：790-799.

［30］DU Y P， FELL C J， DUCK B， et al. Evaluation ofphotovoltaic panel temperature in realistic scenarios［J］. EnergyConversion and Management，2016，108：60-67.

［31］LIU S H， SIMBURGER E J， MATSUMOTO J， et al.Evaluation of thin-film solar cell temperature coefficients forspace applications［J］. Progress in Photovoltaics： Research andApplications，2005，13（2）：149-156.

［32］刘一欣，郭力，王成山 .微电网两阶段鲁棒优化经济调度方法［J］. 中国电机工程学报，2018，38（14）：4013-4022.LIU Yixin， GUO Li， WANG Chengshan. Economic dispatchof microgrid based on two stage robust optimization ［J］.Proceedings of the CSEE，2018，38（14）：4013-4022.

［33］ZHONG J J，CAO Y J，LI Y， et al. Distributed modeling considering uncertainties for robust operation of integrated energy system［J］. Energy，2021，224：120179.

［34］毕锐，王孝淦，袁华凯，等.考虑供需双侧响应和碳交易的氢能综合能源系统鲁棒调度［J］.电力系统保护与控制，2023，51（12）：122-132.BI Rui， WANG Xiaogan， YUAN Huakai， et al. Robustdispatch of a hydrogen integrated energy system consideringdouble side response and carbon trading mechanism［J］. PowerSystem Protection and Control，2023，51（12）：122-132.

［35］李长云，徐敏灵，蔡淑媛 .计及电动汽车违约不确定性的微电网两段式优化调度策略［J］.电工技术学报，2023，38（7）：1838-1851.LI Changyun， XU Minling， CAI Shuyuan. Two-stage optimalscheduling strategy for micro-grid considering EV defaultuncertainty［J］. Transactions of China Electrotechnical Society，2023，38（7）：1838-1851.

［36］ZHU R J， WEI H， BAI X Q. Wasserstein metric baseddistributionally robust approximate framework for unitcommitment［J］. IEEE Transactions on Power Systems，2019，34（4）：2991-3001.

［37］GAVANIDOUS E S， BAKIRTZIS A G. Design of a stand

alone system with renewable energy sources using trade off methods［J］. IEEE Transactions on Energy Conversion，1992， 7（1）：42-48.

郭方洪（1987—)，男，博士，副教授，博士生导师，主要研究方向：微电网控制与优化。E-mail：fhguo@zjut.edu.cn

冯秀荣（1999—)，女，硕士研究生，主要研究方向：电力

系统优化运行。E-mail：211122030050@zjut.edu.cn

杨 淏（1999—)，男，硕士研究生，主要研究方向：微电网控制与优化。E-mail：haoyang@zjut.edu.cn

王 雷（1990—)，男，通信作者，博士，研究员，博士生导师 ，主 要 研 究 方 向 ：微 电 网 控 制 与 优 化 。 E-mail：lei.wangzju@zju.edu.cn

（编辑 顾晓荣）

# Dual-data-model-driven Distributionally Robust Optimal Scheduling of Renewable Energy Microgrid

GUO Fanghong1， FENG Xiurong1， YANG Hao1， TANG Yajie2， WANG Lei3

(1. School of Information Engineering, Zhejiang University of Technology, Hangzhou 310023, China; 2. Electric Power Research Institute of State Grid Zhejiang Electric Power Co., Ltd., Hangzhou 310014, China; 3. School of Control Science and Engineering, Zhejiang University, Hangzhou 310027, China)

Abstract: Aiming at energy optimal scheduling problems in newly established microgrids (MGs) with the data scarcity and the uncertainty of source and load, this paper proposes a dual-data-model-driven distributionally robust optimization (DRO) framework for MGs. Firstly, the accuracy and robustness of the scenario generation using historical meteorological data are enhanced by the integration of neural networks with photovoltaic physical generation models to address the problem of data scarcity. Secondly, b the introduction of the DRO strategy and linear decision rules based on the Wasserstein distance, the energy optimization scheduling problem of MGs considering the uncertainty of source and load is transformed from a complex semi-infinit programming (SIP) problem to a mixed-integer linear programming (MILP) problem that is easy to be solved. The proposed DRObased energy scheduling framework can realize the balance between low operation costs and high reliability, and can adapt to th real-time changes in photovoltaic generation power and other factors. Finally, the experimental comparison results under three typical weather conditions verify the effectiveness of the proposed method.

This work is supported by National Natural Science Foundation of China (No. 62373328) and Zhejiang Provincial Natural Science Foundation of China (No. LZ23F030008).

Key words: microgrid; renewable energy; distributionally robust optimization; uncertainty; data-driven; optimal scheduling

![](images/72714ddccacafc6d6ea8d074b37afce84f021f1c06e2d64a2907b6cc276d2337.jpg)