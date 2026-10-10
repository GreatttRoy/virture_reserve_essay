DOI：10.13334/j.0258-8013.pcsee.212547 文章编号：0258-8013 (2023) 03-1037-11 中图分类号：TM 73 文献标识码：A

# 区域电网的分省备用容量留取方案(二)：优化模型

蔡帜，丁强，崔晖，戴赛，李强，李宇轩

(电力调度自动化技术研究与系统评价北京市重点实验室(中国电力科学研究院有限公司)，北京市 海淀区 100192)

# Configuration Scheme of Provincial Reserve Capacity in Regional Power Grid (Part II): Optimization Model

CAI Zhi, DING Qiang, CUI Hui, DAI Sai, LI Qiang, LI Yuxuan (Beijing Key Laboratory of Research and System Evaluation of Power Dispatching Automation Technology (China Electric Power Research Institute), Haidian District, Beijing 100192, China)

ABSTRACT: In new power system, the uncertainty of high proportion of new energy output puts forward higher requirements for the provincial load reserve capacity and distribution in regional power grid. Meanwhile, the large-scale cross-provincial UHV power transmission also brings new challenges to the whole network emergency reserve configuration under N1 fault. Therefore, based on the provincial reserve mechanism and joint optimization model proposed in the previous part of the series (I) mechanism design, considering the reserve call scenarios under different scenarios of new energy fluctuation, N1 without power loss and N1 with power loss, a joint optimization model of electric energy and reserve of regional power grid is established. Then, based on the robust theory and considering the confidence interval of new energy output, the uncertainty constraints in the normal system and N1 scenario without power loss are transformed into deterministic mixed integer programming. Then, aiming at a large number of constraints under the N1 scenario of power loss, Benders decomposition solution method is proposed. The sub problem is the accident reserve call scenario after considering N1 scenario with power loss, and the main problem consists of base case scenario and the N1 scenario without power loss to improve the calculation efficiency. Finally, the example analysis is carried out based on three IEEE39 synthetic examples. The calculation results show the effectiveness of the proposed method.

KEY WORDS: renewable energy; power system reserve; N1 security; robust optimization; Benders decomposition

摘要：未来新型电力系统中，高比例新能源出力的不确定性对区域电网的分省负荷备用容量和配置分布提出了更高要求，同时，大规模的跨区跨省特高压功率输送也对 N1 故障下全网事故备用配置带来了新的挑战。为此，该文基于系列前篇提出的分省备用留取机制，考虑新能源波动、未发生功率缺失的N-1和发生功率缺失的N-1的不同场景下的备用调用场景，建立区域电网电能量和备用联合优化模型；其次，基于鲁棒理论，考虑新能源出力置信区间，将基态和无功率缺失的 N1 场景下的不确定性约束转化为确定性混合整数规划；然后，针对功率缺失的 N1 场景下的众多约束条件，提出Benders分解求解方法，子问题为考虑功率缺失N1后事故备用调用场景，主问题为考虑基态和无功率缺失的 N1 场景，以此提高计算效率；最后，基于 3×IEEE39合成算例开展了算例分析，计算结果验证了所提出方法的正确性｡

关键词：新能源；电网备用；N1安全；鲁棒优化；Benders分解

## 0 引言

随着新能源渗透率的持续增长，在未来的新型电力系统中，风力和光伏发电引起的波动会使系统潮流不确定性大幅增加，导致更多难以预见的过载，增加了运营风险<sup>[1-2]</sup>；同时，省间高压交直流联络线的持续建设和大规模功率输送，需要区域电网预留更多备用保证N1安全<sup>[3]</sup>。因此，未来的区域电网备用留取中需要同时考虑新能源的不确定性和N1 安全性。

目前针对电网备用优化的模型研究一般是将备用需求约束引入机组组合(security constrainedunit commitment，SCUC)模型，文献[4-6]基于预测信息优化各机组出力计划和备用容量分配，但未考虑备用调用过程中的机组出力调整过程及其对系统潮流的影响。大规模新能源并网后，新能源出力的不确定性使备用调用更加频繁，对系统备用容量的管理水平提出了更高要求<sup>[7]</sup>。文献[8]考虑了新能源不确定性的机组组合模型，文献[9-10]构造了风电功率极限下备用的机组组合模型，但是未考虑故障状态下的备用场景，文献[11]考虑无功率缺失N-1下的机组组合模型，但未考虑功率缺失N-1下的机组功率调整，文献[12]考虑故障N1 的机组功率调整爬坡速率约束，但未详细考虑备用调用的网络安全约束等其他约束。

目前对不确定性的处理方法已有不少研究，目前主要的分析方法包括概率优化法和鲁棒优化法。鲁棒优化法考虑不确定性参量取值最恶劣情况下的最优决策方案，目前在新能源并网优化中获得广泛应用<sup>[13-17]</sup>。与概率优化法相比，鲁棒优化法采用集合或者区间的形式来描述模型的不确定性，不需要获取精确的概率分布信息，实际工程中可操作性更高；同时，鲁棒优化要求在不确定参量取值最恶劣的情况下决策方案依然可行，能有效保证电网安全性。在现有研究中，鲁棒优化问题一般采用对偶理论进行模型转化<sup>[13-14]</sup>，或者采用分解算法如Benders 分解法<sup>[15-16]</sup>和 C&CG 算法<sup>[17]</sup>进行求解，模型较为复杂，为此本文通过增加辅助变量的方式，基于网络安全最坏场景构造等价线性约束，从而将模型转化为混合整数规划问题。

针对N1 场景带来的大量安全约束，一般可采用 Benders 分解的方法来进行约束，文献[18-20]在Benders 算法的基础上，纳入新增越限约束校正环节，文献[21]对功率波动和N1 故障子问题进行分解，并考虑了爬坡约束的影响。但目前的研究较少考虑功率缺失 N1 事故后的事故备用调用过程及费用最小，不能对事故备用调用场景进行校验，为此，本文针对功率缺失N1 的事故备用调用子问题特点，设计了 Benders 分解流程。

现有研究较少从新能源波动、无功率缺失N1和功率缺失 N1 三方面来整体考虑分省别用的调用场景，为此，本文一方面针对新能源输出不确定性因素，提出电能量和备用鲁棒联合优化模型，另一方面，针对功率缺失的N1约束提出一种Benders分解求解方法，通过以上方法，搭建区域电网的分省备用优化模型，可通过混合整数规划软件进行求解。最后，通过 3×IEEE39算例形成的多区域算例，验证了所提方法的有效性。

## 1 优化模型

根据系列文章提出的区域电网分省备用容量留取机制，在电力市场环境下考虑新能源不确定性和N1 场景，进而构建考虑分省备用合理预留的电能量和备用联合 SCUC 优化模型。在此将参与备用市场的设备统一按机组建模，如果有负荷侧资源和直流输电系统参与事故备用，则可将其等值为机组。

## 1.1 电能量和联合优化基本模型

## 1）目标函数。

目标函数为电能量和备用费用最低：

$$
\min \sum_ {t = 1} ^ {T} \sum_ {i = 1} ^ {N} [ F (p _ {i, t}) + S U _ {i, t} + a _ {i, 1 0} (r _ {i, t} ^ {+} + r _ {i, t} ^ {-}) + a _ {i, 3 0} r _ {i, t} ^ {3 0} ]\tag{1}
$$

式中：N 为电网总节点数，为简化公式，令节点 i上有参与市场的机组 i、负荷 i 和新能源机组 i，如实际无相应设备则置其功率为 0；T表示总时段数，一般 1 天为96 时段； $p _ { i , t }$ 为机组 i 在时段 t的出力；$F ( p _ { i , t } )$ $S U _ { i , t }$ 分别为机组 i 在时段 t 的运行费用、启动费用，其中机组运行费用 $F ( p _ { i , t } )$ 是机组申报的出力和电能量价格的分段线性函数； $r _ { i , t } ^ { + }$ $\boldsymbol { r } _ { i , t } ^ { - }$ $r _ { i , t } ^ { 3 0 }$ 分别为机组 i 在 t 时段的负荷正备用、负备用、事故备用中标容量； $a _ { i , 1 0 } , ~ a _ { i , 3 0 }$ 分别为机组 i 在时段 t 的负荷备用、事故备用报价。

## 2）约束条件。

电能量与备用辅助服务联合优化SCUC模型的约束条件主要包括系统约束、机组约束、网络约束等：

$$
\sum_ {i = 1} ^ {N} p _ {i, t} + \sum_ {i = 1} ^ {N} w _ {i, t} = \sum_ {i = 1} ^ {N} d _ {i, t}, \quad \forall t\tag{2}
$$

$$
p _ {i, t} + r _ {i, t} ^ {+} + r _ {i, t} ^ {3 0} \leq u _ {i, t} P _ {i} ^ {\max}, \quad \forall i, \forall t\tag{3}
$$

$$
p _ {i, t} - r _ {i, t} ^ {-} \geq u _ {i, t} P _ {i} ^ {\mathrm{min}}, \quad \forall i, \forall t\tag{4}
$$

$$
0 \leq r _ {i, t} ^ {+} \leq \min (R _ {i, t} ^ {+}, P _ {i} ^ {\mathrm{up}}), \quad \forall i, \forall t\tag{5}
$$

$$
0 \leq r _ {i, t} ^ {-} \leq \min (R _ {i, t} ^ {-}, P _ {i} ^ {\text { down }}), \quad \forall i, \forall t\tag{6}
$$

$$
0 \leq r _ {i, t} ^ {3 0} \leq R _ {i, t} ^ {3 0}, \quad \forall i, \forall t\tag{7}
$$

$$
p _ {i, t} - p _ {i, t - 1} \leq u _ {i, t - 1} P _ {i} ^ {\mathrm{up}} + (u _ {i, t} - u _ {i, t - 1}) P _ {i} ^ {\mathrm{min}} +
$$

$$
(1 - u _ {i, t}) P _ {i} ^ {\max}, \quad \forall i, \forall t\tag{8}
$$

$$
p _ {i, t - 1} - p _ {i, t} \leq u _ {i, t} P _ {i} ^ {\mathrm{down}} - (u _ {i, t} - u _ {i, t - 1}) P _ {i} ^ {\mathrm{min}} +
$$

$$
(1 - u _ {i, t - 1}) P _ {i} ^ {\max}, \quad \forall i, \forall t\tag{9}
$$

$$
(t _ {i, t} ^ {\mathrm{on}} - T _ {i} ^ {\mathrm{ON}}) (u _ {i, t - 1} - u _ {i, t}) \geq 0, \quad \forall i, \forall t\tag{10}
$$

$$
(t _ {i, t} ^ {\text { off }} - T _ {i} ^ {\text { OFF }}) (u _ {i, t} - u _ {i, t - 1}) \geq 0, \quad \forall i, \forall t\tag{11}
$$

$$
P _ {l} ^ {\min} \leq \sum_ {i = 1} ^ {N} G _ {l - i} (p _ {i, t} + w _ {i, t} - d _ {i, t}) \leq P _ {l} ^ {\max}, \quad \forall l, \forall t\tag{12}
$$

$$
\sum_ {i = 1} ^ {N} G _ {j - i} (p _ {i, t} + w _ {i, t} - d _ {i, t}) = P _ {j, t} ^ {\mathrm{sch}}, \quad \forall j, \forall t\tag{13}
$$

式中：式(2)为系统负荷平衡约束；式(3)—(11)为机组出力限值、备用申报容量限值、爬坡限值和最小开停机时间约束；式(12)为网络安全约束；式(13)为联络线潮流约束，区域互联电网需满足省间联络线交易曲线，在满足式(2)和(13)的情况下可以实现分省功率平衡； $w _ { i , t }$ 表示在节点 i 上的新能源机组 i在 t 时段的计划功率； $d _ { i , t }$ 为在节点 i 上的时段 t 的母线负荷预测功率； $P _ { i } ^ { \mathrm { m a x } }$ $P _ { i } ^ { \mathrm { { m i n } } }$ 分别为机组 i 在时段 t 的最小、最大出力； $R _ { i , t } ^ { + }$ $R _ { i , t } ^ { - }$ $R _ { i , t } ^ { 3 0 }$ 分别为机组 i 在 t 时段可供的负荷正备用、负荷负备用、事故备用最大申报容量； $P _ { i } ^ { \mathrm { u p } }$ 为机组 i 的最大爬坡速率； $P _ { i } ^ { \mathrm { { d o w n } } }$ 为机组 i 的最大滑坡速率； $u _ { i , t }$ 表示机组i 在时段 t的启停状态，0 表示机组停机，1 表示机组开机； $T _ { i } ^ { \mathrm { O N } }$ $T _ { i } ^ { \mathrm { { O F F } } }$ 为机组的最小连续开机时间和最小连续停机时间； $t _ { i , t } ^ { \mathrm { o n } }$ $t _ { i , t } ^ { \mathrm { o f f } }$ 为机组 i 在t时段时已经连续开机的时间和连续停机的时间； $P _ { l } ^ { \mathrm { m a x } }$ $P _ { l } ^ { \mathrm { { m i n } } }$ 为线路或断面 l 的潮流限值， $G _ { l - i }$ 为节点 i 对线路或断面 l的转移分布因子； $G _ { j - i }$ 为节点 i 对区域间交流联络线断面j 的功率转移分布因子； $P _ { j } ^ { \mathrm { s c h } }$ 为联络线断面j 在时段 t的计划功率。

## 1.2 分省备用约束

在互联电网情形下的联合优化市场，需考虑分区备用容量需求约束，负荷备用分省预留，事故备用全网共享，负荷正备用资源可替代事故备用资源，即：

$$
\sum_ {i = 1} ^ {N} K _ {a i} r _ {i, t} ^ {+} \geq R _ {a, t} ^ {+}, \quad \forall t, \forall a\tag{14}
$$

$$
\sum_ {i = 1} ^ {N} K _ {a i} r _ {i, t} ^ {-} \geq R _ {a, t} ^ {-}, \quad \forall t, \forall a\tag{15}
$$

$$
\sum_ {i = 1} ^ {N} (r _ {i, t} ^ {+} + r _ {i, t} ^ {3 0}) \geq R _ {a, t} ^ {3 0}, \quad \forall t, \forall a\tag{16}
$$

式中： $R _ { a , t } ^ { + }$ $R _ { a , t } ^ { - }$ $R _ { a , t } ^ { 3 0 }$ 分别表示省份 a 在时段t的负荷正备用、负荷负备用、事故备用的需求容量；$K _ { a i }$ 为省 $a$ 与发电机组 i 之间的关联关系，当省 a 中包含发电机组 i 时， $K _ { a i } { = } 1$ ，否则， $K _ { a i }$ 0。

## 1.3 应对新能源波动的负荷备用调整场景

在高比例新能源接入的电网中，新能源预测偏差比负荷预测更为显著，所以本文主要考虑新能源预测误差。基于系列前篇采用非事故备用满足概率(satisfaction probability of non-emergency reserve，SPN)形成的新能源出力区间描述方式，即新能源机组在出力区间内波动时，本省的负荷备用都能保证充裕且不受网络安全约束限制，以此满足 SPN指标的要求。本文将新能源波动的负荷备用调整建模为仿射控制策略，即通过机组负荷备用在每个时段的参与调整系数 τ来维持功率平衡，一般通过自动发电控制(automatic generation control，AGC)实现。

在负荷备用调用之后，需满足以下约束：

$$
p _ {i, t} ^ {w} = p _ {i, t} - K _ {a i} \tau_ {i, t} W _ {a, t}, \quad \forall t, \forall a\tag{17}
$$

$$
\sum_ {i = 0} ^ {N} K _ {a i} \tau_ {i, t} = 1, \quad \forall t\tag{18}
$$

$$
0 \leq \tau_ {i, t} \leq u _ {i, t}, \quad \forall i, \forall t\tag{19}
$$

$$
- r _ {i, t} ^ {+} \leq \tau_ {i, t} W _ {a, t} \leq r _ {i, t} ^ {-}, \quad i \in a, \forall t\tag{20}
$$

$$
P _ {l} ^ {\min} \leq \sum_ {i = 1} ^ {N} G _ {l - i} (p _ {i, t} ^ {w} + w _ {i, t} ^ {w} - d _ {i, t}) \leq P _ {l} ^ {\max},\tag{21}
$$

式中： $p _ { i , t } ^ { w }$ 机组 i 在备用调用后出力； $\tau _ { i , t }$ 为机组 i在时段 t 的负荷备用调整系数 $W _ { a , t }$ 为省 $a$ 的新能源整体预测偏差； $w _ { i , t } ^ { w }$ 为新能源机组的实际出力；式(21)表示在备用调用场景下需满足网络安全约束，保证负荷备用可用性。

## 1.4 应对无功率缺失的 N1的负荷备用调整场景

因为 220kV 及以上电压的电网结构多为环网或多回线路，在多数支路N1 的情况下，系统不会出现解列，因此并没有产生不平衡功率，可认为发电侧继续根据其预定的发电水平发电，只是功率转移分布因子发生了变化，即：

$$
P _ {l} ^ {\min} \leq \sum_ {i = 1} ^ {N} G _ {l - i} ^ {m} (p _ {i, t} ^ {w} + w _ {i, t} ^ {w} - d _ {i, t}) \leq P _ {l} ^ {\max}, \quad \forall l, \forall t\tag{22}
$$

式中 $G _ { l - i } ^ { m }$ 为设备 m 故障后，节点 i 对线路或断面 l的功率转移分布因子。

## 1.5 应对功率缺失的 N1的事故备用调整场景

当发生直流单极或双极闭锁、系统解列或机组故障等功率缺失N1 时，电网会产生功率缺额，当不平衡功率较大时需要调用全网事故备用，新能源波动一般较小，因此在发生功率缺失事故时不考虑对新能源波动的备用调用策略，需满足如下：

$$
p _ {i, t} ^ {c} = p _ {i, t} + \beta_ {i, t}, \quad \forall i, \forall t\tag{23}
$$

$$
\sum_ {i = 0} ^ {N} \beta_ {i, t} = P _ {\mathrm{loss}}, \quad \forall t\tag{24}
$$

$$
\beta_ {i, t} \leq r _ {i, t} ^ {+} + r _ {i, t} ^ {3 0}, \quad \forall i, \forall t\tag{25}
$$

$$
P _ {l} ^ {\min} \leq \sum_ {i = 1} ^ {N} G _ {l - i} ^ {c} (p _ {i, t} ^ {c} + w _ {i, t} - d _ {i, t}) \leq P _ {l} ^ {\max}, \quad \forall l, \forall t\tag{26}
$$

式中： $p _ { i , t } ^ { c }$ 为机组 i 在设备c故障后事故备用调用后出力； $\beta _ { i , t }$ 为机组 i 的出力调整量，不受爬坡约束；$G _ { l - i } ^ { m }$ 为设备 $c$ 故障后，节点 i对线路或断面 l的功率转移分布因子； $P _ { \mathrm { l o s s } }$ 为未参与事故备用市场的设备故障后电网引起的缺失功率，如果涉及参与事故备用市场的设备 c 停运，则有：

$$
\beta_ {c, t} = - p _ {c, t}\tag{27}
$$

在事故情况下可以申请调用全网资源，因此联络线功率约束(13)修改如下：

$$
P _ {j} ^ {\min} \leq \sum_ {i = 1} ^ {N} G _ {j - i} ^ {c} (p _ {i, t} ^ {c} + w _ {i, t} - d _ {i, t}) \leq P _ {j} ^ {\max}\tag{28}
$$

式中 $P _ { j } ^ { \mathrm { m a x } }$ $P _ { j } ^ { \mathrm { m i n } }$ 为区域间交流联络线j 的传输功率极限。

## 2 不确定性约束的鲁棒方法转化

在基态和无功率缺失 N1 情况下考虑新能源波动，主要涉及约束式(17)—(22)。

新能源实际功率包括两个分量，如下：

$$
w _ {i, t} ^ {w} = w _ {i, t} + W _ {i, t}, \quad W _ {i, t} \in [ W _ {i, t, \min}, W _ {i, t, \max} ]\tag{29}
$$

式中： $W _ { i , t }$ 为新能源机组 i的预测误差； $[ w _ { i , t } + W _ { i , t , \operatorname* { m i n } } ,$ $w _ { i , t } + W _ { i , t , \operatorname* { m a x } } ]$ 为满足SPN指标要求的新能源出力区间。显然

$$
W _ {a, t} = \sum_ {i = 1} ^ {N} K _ {a i} W _ {i, t}, W _ {a, t} \in [ \sum_ {i = 1} ^ {N} K _ {a i} W _ {i, t, \min}, \sum_ {i = 1} ^ {N} K _ {a i} W _ {i, t, \max} ]\tag{30}
$$

含有不确定性变量的约束主要是式(20)—(22)，对于式(20)，对于任意 $W _ { a , t }$ 都要满足，可得

$$
\tau_ {i, t} \sum_ {i = 1} ^ {N} K _ {a i} W _ {i, t, \max} \leq r _ {i, t} ^ {-}, \quad \forall t, \forall a\tag{31}
$$

$$
\tau_ {i, t} \sum_ {i = 1} ^ {N} K _ {a i} W _ {i, t, \min} \geq - r _ {i, t} ^ {+}, \quad \forall t, \forall a\tag{32}
$$

对于式(21)、(22)具有相同的形式，先考虑式(21)的最大值约束，代入式(17)，可转化为关于 $\tau _ { i , t }$ 、$W _ { i , t }$ <sub>t</sub>的表达式：

$$
\sum_ {i = 1} ^ {N} [ G _ {l - i} (p _ {i, t} + w _ {i, t} - d _ {i, t}) + G _ {l - i} (- \tau_ {i, t} W _ {a, t} + W _ {i, t}) ] \leq P _ {l} ^ {\max}\tag{33}
$$

式(33)左项为确定性变量表达式，右项为不确定性变量表达式，通过代入式(30)，右项可以表达成关于 $W _ { i , t }$ 的乘积项，如下所示：

$$
\begin{array}{l} \sum_ {i = 1} ^ {N} [ G _ {l - i} (p _ {i, t} + w _ {i, t} - d _ {i, t}) ] + \\ \sum_ {i = 1} ^ {N} [ (- \sum_ {j = 1} ^ {N} K _ {a j} G _ {l - j} \tau_ {j, t} + G _ {l - i}) W _ {i, t} ] \leq P _ {l} ^ {\max} \end{array}\tag{34}
$$

在鲁棒优化理论中，该约束旨在寻求一个解决方案以满足不确定集合内任何给定实现要求的所有约束，即在最不利情况下仍然满足约束。设 $W _ { i , t }$ 的系数项：

$$
A _ {l, i, t} = - \sum_ {j = 1} ^ {N} K _ {a j} G _ {l - j} \tau_ {j, t} + G _ {l - i}\tag{35}
$$

考虑式(34)潮流最大值的情况就是当 $A _ { l , i }$ 大于0时， $W _ { i , t }$ 取最大值，当 $A _ { l , i }$ 小于 0 时， $W _ { i , t }$ 取最小值，因此潮流最大值为

$$
\sum_ {i = 1} ^ {N} [ \max (A _ {l, i, t}, 0) W _ {i, t, \max} + \min (A _ {l, i, t}, 0) W _ {i, t, \min} ] \leq P _ {l} ^ {\max} - \sum_ {i = 1} ^ {N} [ G _ {l - i} (p _ {i, t} + w _ {i, t} - d _ {i, t}) ]\tag{36}
$$

构造辅助变量 $y _ { l , i , t + } , \ y _ { l , i , t - } ,$ 式(36)可以转化为

$$
\sum_ {i = 1} ^ {N} (y _ {l, i, t +} W _ {i, t, \max} + y _ {l, i, t -} W _ {i, t, \min}) \leq P _ {l} ^ {\max} -
$$

$$
\sum_ {i = 1} ^ {N} [ G _ {l - i} (p _ {i, t} + w _ {i, t} - d _ {i, t}) ]\tag{37}
$$

$$
y _ {l, i, t +} \geq 0, y _ {l, i, t +} \geq A _ {l, i, t}
$$

$$
y _ {l, i, t -} \leq 0, y _ {l, i, t -} \leq A _ {l, i, t}\tag{38}
$$

(39)

同样，式(34)的最小值约束可以转化为

$$
\begin{array}{c} \sum_ {i = 1} ^ {N} (y _ {l, i, t +} W _ {i, t, \min} + y _ {l, i, t -} W _ {i, t, \max}) \geq P _ {l} ^ {\min} - \\ \sum_ {i = 1} ^ {N} [ G _ {l - i} (p _ {i, t} + w _ {i, t} - d _ {i, t}) ] \end{array}\tag{40}
$$

类似的，式(22)可以转化为：

$$
\sum_ {i = 1} ^ {N} (z _ {l, i, t +} W _ {i, t, \max} + z _ {l, i, t -} W _ {i, t, \min}) \leq P _ {l} ^ {\max} -
$$

$$
\sum_ {i = 1} ^ {N} [ G _ {l - i} ^ {m} (p _ {i, t} + w _ {i, t} - d _ {i, t}) ]\tag{41}
$$

$$
\sum_ {i = 1} ^ {N} (z _ {l, i, t +} W _ {i, t, \min} + z _ {l, i, t -} W _ {i, t, \max}) \geq P _ {l} ^ {\min} -
$$

$$
\sum_ {i = 1} ^ {N} [ G _ {l - i} ^ {m} (p _ {i, t} + w _ {i, t} - d _ {i, t}) ]\tag{42}
$$

$$
z _ {l, i, t +} \geq 0, z _ {l, i, t +} \geq - \sum_ {j = 1} ^ {N} K _ {a j} G _ {l - j} ^ {m} \tau_ {j, t} + G _ {l - i}\tag{43}
$$

$$
z _ {l, i, t -} \leq 0, z _ {l, i, t -} \leq - \sum_ {j = 1} ^ {N} K _ {a j} G _ {l - j} ^ {m} \tau_ {j, t} + G _ {l - i}\tag{44}
$$

值得注意的是，在实际电网中针对式(21)、(22)的网络安全约束数量众多，但是真正起作用的是少数，文献[22]提出校核支路的缩减方法，可以有效提前筛减大量不起作用的网络约束，此处不再赘述。

## 3 基于 Benders 分解的求解流程

模型中式(23)—(28)考虑了各个功率缺失 N1故障后调用各机组事故备用的相关约束，约束数量众多，规模大难以求解，本文通过 Benders 分解方法，可以有效提高计算效率。

## 3.1 Benders 子问题

把事故备用相关目标和约束提取出来得到Benders 子问题，每个子问题跨越单个时间段，由该时间段内所有功率缺失 N1 的事故备用调用约束组成，机组组合变量、机组出力变量和负荷备用变量固定为主问题的求解值。

针对每个时间段制定一个 Benders 子问题，其目标是尽可能减少该时间段内的事故备用容量费用。对于固定的时间周期 t，子问题如下：

$$
\begin{array}{r l} \min & \sum_ {i = 1} ^ {N} a _ {i, 3 0} r _ {i, t} ^ {3 0} \\ & \text {s.t.} \\ \text {式(3)、(7)、(16)、(23) - (28)} \end{array}\tag{45}
$$

每个子问题都是一个线性规划，变量 $p _ { i , t }$ 、 $u _ { i , t ^ { \star } }$ $r _ { i , t } ^ { + }$ 的数值为主问题的求解值。根据子问题是否可行或者是否具有最优性，分别生成 Benders 可行性或最优性割平面。

## 3.2 Benders 主问题

把 t 时段的子问题约束写成线性规划 $\boldsymbol { A } _ { t } \boldsymbol { x } _ { t } { = } \boldsymbol { b } _ { t }$ 的标准形式，再引入辅助变量 $\theta _ { t }$ ，可得到 Benders 主问题为：

$$
\min \sum_ {t = 1} ^ {T} \sum_ {i = 1} ^ {N} [ F (p _ {i, t}) + S U _ {i, t} + a _ {i, 1 0} (r _ {i, t} ^ {+} + r _ {i, t} ^ {-}) ] + \sum_ {t = 1} ^ {T} \theta_ {t}\tag{46}
$$

$$
\text { 式 } (2) 、 (4) - (6) 、 (8) - (1 5) 、 (1 7) - (1 9) 、
$$

$$
(3 1) - (3 2), (3 7) - (4 4)
$$

子问题对偶得到

$$
\lambda_ {P, t} b _ {t} \leq \theta_ {t}, \quad \forall t\tag{47}
$$

$$
\lambda_ {R, t} b _ {t} \leq 0, \quad \forall t\tag{48}
$$

式中： $\lambda _ { P , t }$ 是第 t 个子问题有解时对应的极点； $\lambda _ { R , t }$ 是第 t个子问题无解时对应的极射线。式(47)和(48)是使用 Benders 子问题的最优解极点或不可行极射线生成的最优性割平面和可行性割平面。主问题的目标值提供了下限，使用子问题的解计算上限。当上限和下限之间的间隙位于要求范围内时，算法循环终止。

## 4 算例分析

## 4.1 算例参数和计算结果

为验证本文所提方法，采用修改的 3×IEEE39合成算例进行验证，如附图 A1 所示。该系统包括3 个区域 A、B、C，包括 7 个风电机组和 23 台常规发电机组成，具体为：机组 A6—A10、B10 和C10 为风电机组，其余为常规机组，机组参数如附表 A1 所示，机组报价如附表 A2 所示；风电功率占比区域 A负荷的 70%，需要大量外送，预测误差区间为预测功率的[10%，10%]；系统包括线路 144条，各区域间通过 6 条联络线连接；系统负荷预测如附表 A3 所示，节点负荷分配比例如附表 A4 所示，区域 A负荷最低，风电占比高，区域 B 负荷中等，在 B23节点处有大容量直流输电功率注入，占比区域 B 负荷的 45%，区域 C 负荷最高，区域 A、B 向区域 C输送功率。分区备用配置如下：各区域负荷正备用不小于区域负荷预测的 3%，负荷负备用不限制，全网事故备用和负荷正备用之和不小于全网负荷预测的 10%。

## 考虑以下 5种方案：

方案 1：采用本文所提模型，但负荷备用和事故备用都全网共享备用；

方案 2：采用本文所提模型，但负荷备用和事故备用都分区域各自留取，为了使得问题有解，适当降低区域 B 的事故备用要求；

方案 3：采用本文所提模型，但不考虑新能源波动性和负荷备用调用场景；

方案 4：采用本文所提模型，但不考虑事故备用调用场景；

方案 5：采用本文所提模型，负荷备用分区域留取，事故备用全网共享，考虑负荷备用和事故备用的调用场景。

不同方案下的机组组合和购电费用结果如表 1

表 1 不同方案下的机组组合  
Table1 Unit commitment under different schemes

<table><tr><td>区域</td><td></td><td>方案1</td><td>方案2</td><td>方案3</td><td>方案4</td><td>方案5</td></tr><tr><td rowspan="2">区域A</td><td>开机数</td><td>5</td><td>5</td><td>5</td><td>4</td><td>5</td></tr><tr><td>开机时段数</td><td>81</td><td>84</td><td>73</td><td>81</td><td>83</td></tr><tr><td rowspan="2">区域B</td><td>开机数</td><td>8</td><td>9</td><td>8</td><td>7</td><td>8</td></tr><tr><td>开机时段数</td><td>138</td><td>173</td><td>138</td><td>132</td><td>138</td></tr><tr><td rowspan="2">区域C</td><td>开机数</td><td>7</td><td>7</td><td>7</td><td>7</td><td>7</td></tr><tr><td>开机时段数</td><td>121</td><td>119</td><td>121</td><td>110</td><td>121</td></tr><tr><td rowspan="2">总数</td><td>开机数</td><td>20</td><td>21</td><td>20</td><td>18</td><td>20</td></tr><tr><td>开机时段数</td><td>340</td><td>376</td><td>340</td><td>323</td><td>342</td></tr></table>

和表 2 所示。

表2 不同方案下的购电费用结果  
Table 2 Costs detail under different schemes

<table><tr><td>费用/元</td><td>电能量费用</td><td>开机费用</td><td>负荷正备用费用</td><td>负荷负备用费用</td><td>事故负荷费用</td><td>总费用</td></tr><tr><td>方案1</td><td>9141061</td><td>37569</td><td>311531</td><td>227545</td><td>1163583</td><td>10881289</td></tr><tr><td>方案2</td><td>9250418</td><td>39420</td><td>534985</td><td>227281</td><td>1422382</td><td>11474486</td></tr><tr><td>方案3</td><td>9137565</td><td>37560</td><td>360787</td><td>0</td><td>1129573</td><td>10665485</td></tr><tr><td>方案4</td><td>8873365</td><td>24719</td><td>477636</td><td>217742</td><td>326086</td><td>9919548</td></tr><tr><td>方案5</td><td>9141626</td><td>37564</td><td>493106</td><td>227545</td><td>1032722</td><td>10932563</td></tr></table>

## 4.2 分区备用留取结果分析

比较方案 1、2 和 5 的结果，各区域负荷备用占本地负荷比例如表 3所示。

表3 各区域负荷正备用占本地负荷比例  
Table 3 Percentage of positive load reserves by region

<table><tr><td>方案</td><td>区域 A</td><td>区域 B</td><td>区域 C</td></tr><tr><td>方案 1</td><td>7.07%</td><td>1.04%</td><td>0.925%</td></tr><tr><td>方案 2</td><td>7%</td><td>3%</td><td>3%</td></tr><tr><td>方案 5</td><td>7%</td><td>3%</td><td>3%</td></tr></table>

从表 1、2 可知，对比方案 1、5，当考虑负荷备用分区留取时，相较于负荷备用全网留取的情况，电能量费用、开机费用和开机时段数相差不大，这是因为负荷备用占比较小，所以对机组本身的启停和出力影响较小；负荷正备用费用有了一定程度的增加，因事故备用和负荷正备用可共享，因此事故备用相应减少。由表 3 可知，方案 1 在全网留取负荷备用，根据机组负荷备用报价在全系统内进行优化，因为区域 A风电占比高，所以大部分负荷备用留取在区域 A，区域 B和区域 C 留取占负荷比例仅为 1.04%和 0.925%，难以满足《导则》对本地负荷备用的要求，当发生负荷和新能源功率偏差时，势必要频繁向区域 A寻求援助，增加多级调度机构协调的工作量，因负荷备用占比小，方案 5 总购电费用比方案 1 仅增加 0.47%，因此负荷备用适合在本地留取。

比较方案 1、2 和 5 的结果，各区域事故备用占本地负荷比例如表 4所示。

从表 1、2 可知，对比方案 2、5，当考虑事故备用全网留取时，相较于事故备用分区域留取的情况，电能量费用、开机费用和负荷正备用费用都有了一定程度的增加，而区域 B 的开机数、开机时段数显著增加，事故备用费用增加 37.7%，这是因为区域 B 有大容量直流功率馈入，为了应对直流系统闭锁故障，需要大量增加本地事故备用，进而显著增加了电网的购电费用。由表 4 可知，区域 B事故备用的最大能力为本地负荷的 31.75%，仍然不足以应对直流功率缺失带来的功率缺额，而在方案5中，区域 B 仅需要承担 6.06%的事故备用，因此在特高压交直流大功率输电系统的电网里，事故备用需要通过全网共享预留，才能更好得保证电网的安全性和经济性。

表4 各区域事故备用占本地负荷比例  
Table 4 Percentage of accidental reserves by region

<table><tr><td>方案</td><td>区域 A</td><td>区域 B</td><td>区域 C</td></tr><tr><td>方案 1</td><td>19.08%</td><td>7.80%</td><td>13.09%</td></tr><tr><td>方案 2</td><td>3%</td><td>31.75%</td><td>7%</td></tr><tr><td>方案 5</td><td>18.32%</td><td>6.06%</td><td>11.07%</td></tr></table>

## 4.3 负荷备用优化结果分析

比较方案 3和 5 的结果，各区域负荷正备用占本地负荷比例如表 5 所示，因为区域 A的风电占比高，所以主要对比区域 A 的优化结果，区域 A 中各机组负荷备用如图 1、2 所示。

对比表 1、2、5 和图 1、2 可知，在考虑新能源预测误差和负荷备用调用的情况下，相较于不考虑新能源预测误差，机组组合情况变化不大，但负荷备用费用显著增加，总购电费用增加了 2.5%。因为不考虑新能源预测误差场景的情况下，各区域负荷备用仅需按规定的比例容量留取，即只留取 3%正备用，不留取负备用，区域 A负荷备用主要分布在 A1 和 A2 机组上，这是因为该机组的负荷备用报价较低；但是在考虑了新能源预测误差场景后，因为区域 A的风电占比高达 70%区域负荷比例，预测误差 10%，因此需要预留 7%的负荷备用，且包括正备用和负备用，同时需要在 5个机组之间合理分配，以应对网络阻塞或N1 故障导致的负荷备用无法有效调度情况。对比方案 3 和方案 5 可知，通过负荷负备用交易品种，火电机组可以多获得227545 元，占负荷备用总费用的 31.6%， 有效提高了火电作为调节资源的备用服务收益

表5 各区域负荷正备用占本地负荷比例  
Table 5 Percentage of positive load reserves by region

<table><tr><td>方案</td><td>区域 A</td><td>区域 B</td><td>区域 C</td></tr><tr><td>方案 3</td><td>3%</td><td>3%</td><td>3%</td></tr><tr><td>方案 5</td><td>7%</td><td>3%</td><td>3%</td></tr></table>

![](images/4db3d163b7bb78d98a12e71ebc1dd7f2268fb3f38455763528af64cac138c7ef.jpg)  
图1 方案3 区域A 各机组负荷正备用容量曲线

Fig. 1 Positive load reserve capacity curve for each unit in zone A under scheme 3  
![](images/401bdc13173d5b849ad4ae123fbc1cfce857bbe5ce3c36ca4b2ca50c7a20dfa4.jpg)  
图2 方案5 区域A 各机组负荷正备用容量曲线  
Fig. 2 Positive load reserve capacity curve for each unit in zone A under scheme 5

在风电功率预测绝对误差不变的情况下，不同风电渗透率下的优化结果如表 6 所示，可以看出，因为预测误差的绝对值没有增加，预测误差置信区间宽度保持不变，为接纳新能源所需要的负荷备用容量相差不大，同时风电渗透水平的增加减少了开机时段数、降低了 SCUC 总购电费用。而不同预测误差置信区间下的优化结果如表7所示，可以看出，负荷备用和购电费用随着风电预测误差的增大而增大，当预测误差达到 15%时无法得到优化结果，因此负荷备用容量配置与新能源预测绝对误差大小关系密切，在提高新能源渗透率的同时，如能提高新能源预测精度，也能有效提高电网的安全性和经济性。

表6 预测绝对误差不变时不同风电渗透率下的优化结果  
Table 6 Optimization results under varying wind penetration levels with constant prediction absolute error

<table><tr><td>风电渗透率(占全网比例)/%</td><td>区域A开机时段数</td><td>负荷备用费用/元</td><td>总购电费用/元</td></tr><tr><td>21%</td><td>83</td><td>720651</td><td>10932563</td></tr><tr><td>24%</td><td>78</td><td>718695</td><td>10486242</td></tr><tr><td>27%</td><td>69</td><td>728711</td><td>10267261</td></tr><tr><td>30%</td><td>69</td><td>732646</td><td>10012214</td></tr></table>

表7 不同预测误差置信区间下的优化结果

Table 7 Optimization results under different prediction error confidence intervals

<table><tr><td>风电预测误差/%</td><td>区域A开机时段数</td><td>负荷备用费用/元</td><td>总购电费用/元</td></tr><tr><td>5</td><td>83</td><td>481032</td><td>10778071</td></tr><tr><td>10</td><td>83</td><td>720651</td><td>10932563</td></tr><tr><td>12</td><td>89</td><td>773229</td><td>10987522</td></tr><tr><td>15</td><td>无解</td><td></td><td></td></tr></table>

## 4.4 事故备用优化结果分析

比较方案 4和 5 的结果，各区域事故备用占本地负荷比例如表 8 所示，区域 B 各机组事故备用容量曲线如图 3、4 所示。

表8 各区域事故备用占本地负荷比例  
Table 8 Percentage of accidental reserves by region

<table><tr><td>方案</td><td>区域 A</td><td>区域 B</td><td>区域 C</td></tr><tr><td>方案 4</td><td>14.25%</td><td>4.99%</td><td>2.36%</td></tr><tr><td>方案 5</td><td>18.32%</td><td>6.06%</td><td>11.07%</td></tr></table>

![](images/58c93c6482fff45230f9481eea433bc132cd25971d7d3c2b6c3511f392b50801.jpg)  
图3 方案4 区域B 各机组事故备用容量曲线

Fig. 3 Accidental reserve capacity curve for each unit in zone B under scheme 4  
![](images/628441dd77dac127470105f2393d8bd252e0b4777cd1254ddfb18b681070d604.jpg)  
图4 方案5 区域B 各机组事故备用容量曲线  
Fig. 4 Accidental reserve capacity curve for each unit in zone B under scheme 5

从表 1、2、8 可知，对比方案 4、5，当考虑功率缺失N1备用调用留取时，相较于不考率功率缺失N1 的情况，负荷备用变化不大，但事故备用费用、开机费用、开机时段数和各区域配置的事故备用容量都有了显著增加，可见最大单机尤其是馈入大容量直流的 N1 事故对电网事故备用的合理分布预留是不可忽略的考虑因素。当发生直流N1故障时，计算得知区域 A、区域 B、区域 C 各分摊了34.3%、22.9%、43.8%功率缺额，实现了全网事故备用共享。

从图 3、4 可知，为了预防直流 N1 事故，因受到网络输送容量约束限值，区域 B 需要在直流输电系统附近多预留一些专用事故备用，并需要机组B4 开机，这也与目前实际电网中如天中、青豫等直流要求所在的河南电网专门为其预留特高压直流事故备用的要求相符，说明通过在模型中考虑功率N-1 事故备用调用场景约束，可以实现事故备用的合理配置

## 5 结论

本文针对系列文章前篇建立的区域电网电分省备用配置机制，考虑新能源波动、未发生功率缺失的 N-1 和发生功率缺失的 N-1 的不同场景下的备用调用场景，建立了区域电网电能量和备用联合优化模型。采用鲁棒优化方法实现分省预留负荷备用可以应对 SPN 指标要求范围内的新能源出力区间；同时，为了提高功率缺失N1 场景约束的处理效率，提出了针对事故备用调用场景子问题的Benders 分解方法。通过算例验证了所提出的分省备用容量留取模型和求解方法的有效性。我国电网结构和特性复杂，部分省份存在较大的阻塞情况，随着新能源比例的快速增长和电力现货市场的建设，对电网安全运行又提出了更高的要求，通过对新能源出力不确定性、无功率缺失N1、功率缺失N1 的多个场景的全面考虑，确保电力系统有充裕和合理分布的备用来应对新能源功率波动和事故功率缺额，对未来新型电力系统的安全调度具有一定的参考意义。

## 参考文献

[1] 石剑涛，郭烨，孙宏斌，等．备用市场机制研究与实践综述[J]．中国电机工程学报，2021，41(1)：123-134SHI Jiantao，GUO Ye，SUN Hongbin，et al．Review ofresearch and practice on reserve market[J]．Proceedings ofthe CSEE，2021，41(1)：123-134(in Chinese)

[2] 陈国平，董昱，梁志峰．能源转型中的中国特色新能源高质量发展分析与思考[J]．中国电机工程学报，2020，40(17)：5493-5505CHEN Guoping，DONG Yu，LIANG Zhifeng．Analysisand reflection on high-quality development of new energywith Chinese characteristics in energy transition[J]Proceedings of the CSEE，2020，40(17)：5493-5505(inChinese)

[3] CAI Zhi，XU Dan，LI Bo，et al，Hierarchical optimization of cross-provincial tie-line schedule considering new

energy consumption[C]//Proceedings of 2019 IEEE Innovative Smart Grid Technologies - Asia．Chengdu， China：IEEE，2019：396-401

[4] CARRION M ， ARROYO J M ． A computationallyefficient mixed-integer linear formulation for the thermalunit commitment problem[J]．IEEE Transactions on PowerSystems，2006，21(3)：1371-1378

[5] 刘广一，陈乃仕，蒲天骄，等．电能调频和运行备用同 时优化的数学模型与结算价格分析[J]．电力系统自动 化，2014，38(13)：71-78 LIU Guangyi，CHEN Naishi，PU Tianjiao，et al Mathematical model and clearing price analysis of Co-optimization of energy regulation and operating reserves[J]．Automation of Electric Power Systems，2014， 38(13)：71-78(in Chinese)

[6] 王楠，张粒子，袁喆，等．基于奔德斯算法的安全约束机组组合方法[J]．电网技术，2012，36(10)：203-208WANG Nan，ZHANG Lizi，YUAN Zhe，et al．A methodfor security constrained unit commitment based onBenders Algorithm[J]．Power System Technology，2012，36(10)：203-208(in Chinese)

[7] 张国强，吴文传，张伯明．考虑风电接入的有功运行备用协调优化[J]．电力系统自动化，2011，35(12)：15-19，46ZHANG Guoqiang，WU Wenchuan，ZHANG BomingOptimization of operation reserve coordinationconsidering wind power integration[J]．Automation ofElectric Power Systems，2011，35(12)：15-19，46(inChinese)

[8] 汪超群，韦化，吴思缘．计及风电不确定性的随机安全约束机组组合[J]．电网技术，2017，41(5)：1419-1427WANG Chaoqun，WEI Hua，WU Siyuan．Stochastic-security-constrained unit commitment consideringuncertainty of wind power[J]．Power System Technology，2017，41(5)：1419-1427(in Chinese)

[9] 颜远，林舜江，刘明波．考虑备用动作约束的含风电场电力系统多目标动态优化调度[J]．电网技术，2018，42(2)：479-487YAN Yuan，LIN Shunjiang，LIU Mingbo．Multi-objectiveoptimal dynamic dispatch of power system with windfarms considering reserve action constraints[J]．PowerSystem Technology，2018，42(2)：479-487(in Chinese)

[10] 梁访，潘毅，许丹，等．基于极限场景分析的电力系统

有功功率和备用协调调度[J]．电力系统自动化，2019，43(22)：101-109LIANG Fang，PAN Yi，XU Dan，et al．Coordinateddispatching of active power and reserve for power systembased on extreme scenario analysis[J]．Automation ofElectric Power Systems ， 2019 ， 43(22) ： 101-109(inChinese)

[11] 汪洋，夏清，康重庆．考虑电网 N1 闭环安全校核的最优安全发电计划[J]．中国电机工程学报，2011，31(10)：39-45WANG Yang，XIA Qing，KANG Chongqing．Optimalsecurity constrained generation scheduling consideringclosed-loop N1 security correction[J]．Proceedings of theCSEE，2011，31(10)：39-45(in Chinese)

[12] 张粒子，李丰，叶红豆，等．考虑风电和负荷波动及N1 故障的发电备用优化方法研究[J]．太阳能学报，2014，35(1)：64-73ZHANG Lizi，LI Feng，YE Hongdou，et al．Optimalreserve dispatch approach considering wind power andload fluctuations and N1 fault[J]．Acta Energiae SolarisSinica，2014，35(1)：64-73(in Chinese)

[13] 梅生伟，郭文涛，王莹莹，等．一类电力系统鲁棒优化问题的博弈模型及应用实例[J]．中国电机工程学报，2013，33(19)：47-56MEI Shengwei，GUO Wentao，WANG Yingying，et alA game model for robust optimization of power systemsand its application[J]．Proceedings of the CSEE，2013，33(19)：47-56(in Chinese)

[14] 陈建华，吴文传，张伯明，等．安全性与经济性协调的鲁棒区间风电调度方法[J]．中国电机工程学报，2014，34(7)：1033-1040CHEN Jianhua，WU Wenchuan，ZHANG Boming，et alA robust interval wind power dispatch method consideringthe tradeoff between security and economy[J]Proceedings of the CSEE，2014，34(7)：1033-1040(inChinese)

[15] BERTSIMAS D，LITVINOV E，SUN X A，et al．Adaptiverobust optimization for the security constrained unitcommitment problem[J]．IEEE Transactions on PowerSystems，2013，28(1)：52-63

[16] STREET A，MOREIRA A，ARROYO J M．Energy and reserve scheduling under a joint generation and transmission security criterion ： an adjustable robust optimization approach[J]．IEEE Transactions on Power

Systems，2014，29(1)：3-14

[17] 仉梦林，胡志坚，李燕，等．基于可行性检测的考虑风 电和需求响应的机组组合鲁棒优化方法[J]．中国电机工 程学报，2018，38(11)：3184-3194 ZHANG Menglin，HU Zhijian，LI Yan，et al．A robust optimization method for unit commitment considering wind power and demand response based on feasibility testing[J]．Proceedings of the CSEE，2018，38(11)： 3184-3194(in Chinese)

[18] 王楠，张粒子，袁喆，等．基于奔德斯算法的安全约束机组组合方法[J]．电网技术，2012，36(10)：203-208WANG Nan，ZHANG Lizi，YUAN Zhe，et al．A methodfor security constrained unit commitment based onBenders Algorithm[J]．Power System Technology，2012，36(10)：203-208(in Chinese)

[19] 汪洋，夏清，朱明祥，等．最优校正型安全机组组合模型及其求解算法[J]．电力系统自动化，2011，35(9)：19-24WANG Yang，XIA Qing，ZHU Mingxiang，et al．Optimalcorrective security constrained unit commitment modeland algorithm[J]．Automation of Electric Power Systems，2011，35(9)：19-24(in Chinese)

[20] 汪洋，夏清，康重庆．考虑电网 N−1 闭环安全校核的最优安全发电计划[J]．中国电机工程学报，2011，31(10)：39-45WANG Yang，XIA Qing，KANG Chongqing．Optimalsecurity constrained generation scheduling consideringclosed-loop N−1 security correction[J]．Proceedings of theCSEE，2011，31(10)：39-45(in Chinese)

[21] 张粒子，李丰，叶红豆，等．考虑风电和负荷波动及N1 故障的发电备用优化方法研究[J]．太阳能学报，2014，35(1)：64-73ZHANG Lizi，LI Feng，YE Hongdou，et al．Optimalreserve dispatch approach considering wind power andload fluctuations and N1 fault[J]．Acta Energiae SolarisSinica，2014，35(1)：64-73(in Chinese)

[22] 夏澍，周明，李庚银．考虑线路安全校核的含风电电力系统有功和备用协调调度[J]．中国电机工程学报，2013，33(13)：18-26XIA Shu，ZHOU Ming，LI Gengyin．A coordinated activepower and reserve dispatch approach for wind powerintegrated power systems considering line securityverification[J]．Proceedings of the CSEE，2013，33(13)：18-26(in Chinese)

附录 A

![](images/dd752ef906bdc7455d46a6550d9c40d2e4b4cdca18b24144b73122227181b1e5.jpg)  
图 A1 3×IEEE39 系统  
Fig. A1 3×IEEE39 system

表 A1 机组参数  
Table A1 Generator parameters

<table><tr><td>机组</td><td>最大出力/MW</td><td>最小出力/MW</td><td>上爬坡率/(MW·h)</td><td>下爬坡率/(MW·h)</td><td>最小开机时间/h</td><td>最小停机时间/h</td><td>开机费用/元</td><td>初始状态(1 开机,0 停机)</td><td>初始出力/MW</td><td>初始状态持续时间/h</td></tr><tr><td>A1</td><td>455</td><td>150</td><td>100</td><td>100</td><td>8</td><td>8</td><td>9000</td><td>1</td><td>455</td><td>8</td></tr><tr><td>A2</td><td>455</td><td>150</td><td>100</td><td>100</td><td>8</td><td>8</td><td>10000</td><td>1</td><td>300</td><td>8</td></tr><tr><td>A3</td><td>130</td><td>20</td><td>70</td><td>70</td><td>5</td><td>5</td><td>1100</td><td>0</td><td>0</td><td>5</td></tr><tr><td>A4</td><td>130</td><td>20</td><td>70</td><td>70</td><td>5</td><td>5</td><td>1120</td><td>0</td><td>0</td><td>5</td></tr><tr><td>A5</td><td>162</td><td>25</td><td>60</td><td>60</td><td>6</td><td>6</td><td>1800</td><td>0</td><td>0</td><td>6</td></tr><tr><td>B1</td><td>255</td><td>150</td><td>100</td><td>100</td><td>8</td><td>8</td><td>9000</td><td>1</td><td>255</td><td>8</td></tr><tr><td>B2</td><td>255</td><td>150</td><td>100</td><td>100</td><td>8</td><td>8</td><td>10000</td><td>1</td><td>255</td><td>8</td></tr><tr><td>B3</td><td>130</td><td>20</td><td>70</td><td>70</td><td>5</td><td>5</td><td>1100</td><td>0</td><td>0</td><td>5</td></tr><tr><td>B4</td><td>130</td><td>20</td><td>70</td><td>70</td><td>5</td><td>5</td><td>1120</td><td>0</td><td>0</td><td>5</td></tr><tr><td>B5</td><td>162</td><td>25</td><td>60</td><td>60</td><td>6</td><td>6</td><td>1800</td><td>0</td><td>0</td><td>6</td></tr><tr><td>B6</td><td>80</td><td>20</td><td>40</td><td>40</td><td>3</td><td>3</td><td>340</td><td>0</td><td>0</td><td>3</td></tr><tr><td>B7</td><td>85</td><td>25</td><td>40</td><td>40</td><td>3</td><td>3</td><td>520</td><td>0</td><td>0</td><td>3</td></tr><tr><td>B8</td><td>55</td><td>10</td><td>20</td><td>20</td><td>1</td><td>1</td><td>60</td><td>0</td><td>0</td><td>1</td></tr><tr><td>B9</td><td>55</td><td>10</td><td>20</td><td>20</td><td>1</td><td>1</td><td>60</td><td>0</td><td>0</td><td>1</td></tr><tr><td>C1</td><td>455</td><td>150</td><td>100</td><td>100</td><td>8</td><td>8</td><td>9000</td><td>1</td><td>455</td><td>8</td></tr><tr><td>C2</td><td>455</td><td>150</td><td>100</td><td>100</td><td>8</td><td>8</td><td>10000</td><td>1</td><td>300</td><td>8</td></tr><tr><td>C3</td><td>130</td><td>20</td><td>70</td><td>70</td><td>5</td><td>5</td><td>1100</td><td>0</td><td>0</td><td>5</td></tr><tr><td>C4</td><td>130</td><td>20</td><td>70</td><td>70</td><td>5</td><td>5</td><td>1120</td><td>0</td><td>0</td><td>5</td></tr><tr><td>C5</td><td>162</td><td>25</td><td>60</td><td>60</td><td>6</td><td>6</td><td>1800</td><td>0</td><td>0</td><td>6</td></tr><tr><td>C6</td><td>80</td><td>20</td><td>40</td><td>40</td><td>3</td><td>3</td><td>340</td><td>0</td><td>0</td><td>3</td></tr><tr><td>C7</td><td>85</td><td>25</td><td>40</td><td>40</td><td>3</td><td>3</td><td>520</td><td>0</td><td>0</td><td>3</td></tr><tr><td>C8</td><td>55</td><td>10</td><td>20</td><td>20</td><td>1</td><td>1</td><td>60</td><td>0</td><td>0</td><td>1</td></tr><tr><td>C9</td><td>55</td><td>10</td><td>20</td><td>20</td><td>1</td><td>1</td><td>60</td><td>0</td><td>0</td><td>1</td></tr></table>

表 A2 机组报价  
Table A2 Generator bidding

<table><tr><td>机组</td><td>第一段价格/(元 /(MW·h))</td><td>第二段价格/(元 /(MW·h))</td><td>第三段价格/(元 /(MW·h))</td><td>第四段价格/(元 /(MW·h))</td><td>第五段价格/(元 /(MW·h))</td><td>负荷备用价格/(元 /(MW·h))</td><td>事故备用价格/(元 /(MW·h))</td></tr><tr><td>A1</td><td>200</td><td>230</td><td>270</td><td>320</td><td>380</td><td>200</td><td>150</td></tr><tr><td>A2</td><td>181</td><td>221</td><td>271</td><td>331</td><td>401</td><td>181</td><td>131</td></tr><tr><td>A3</td><td>242</td><td>272</td><td>312</td><td>362</td><td>422</td><td>242</td><td>192</td></tr><tr><td>A4</td><td>223</td><td>253</td><td>283</td><td>313</td><td>343</td><td>223</td><td>173</td></tr><tr><td>A5</td><td>314</td><td>354</td><td>374</td><td>394</td><td>414</td><td>314</td><td>264</td></tr><tr><td>B1</td><td>200</td><td>230</td><td>270</td><td>320</td><td>380</td><td>200</td><td>150</td></tr><tr><td>B2</td><td>181</td><td>221</td><td>271</td><td>331</td><td>401</td><td>181</td><td>130</td></tr><tr><td>B3</td><td>272</td><td>302</td><td>342</td><td>392</td><td>452</td><td>272</td><td>222</td></tr><tr><td>B4</td><td>314</td><td>354</td><td>374</td><td>394</td><td>414</td><td>283</td><td>233</td></tr><tr><td>B5</td><td>314</td><td>354</td><td>374</td><td>394</td><td>414</td><td>314</td><td>264</td></tr><tr><td>B6</td><td>155</td><td>185</td><td>225</td><td>275</td><td>335</td><td>155</td><td>105</td></tr><tr><td>B7</td><td>136</td><td>176</td><td>226</td><td>286</td><td>356</td><td>136</td><td>86</td></tr><tr><td>B8</td><td>227</td><td>257</td><td>297</td><td>347</td><td>407</td><td>227</td><td>177</td></tr><tr><td>B9</td><td>208</td><td>238</td><td>268</td><td>298</td><td>328</td><td>208</td><td>158</td></tr><tr><td>C1</td><td>230</td><td>260</td><td>300</td><td>350</td><td>410</td><td>230</td><td>180</td></tr><tr><td>C2</td><td>211</td><td>251</td><td>301</td><td>361</td><td>431</td><td>211</td><td>161</td></tr><tr><td>C3</td><td>302</td><td>332</td><td>372</td><td>422</td><td>482</td><td>302</td><td>252</td></tr><tr><td>C4</td><td>253</td><td>283</td><td>313</td><td>343</td><td>373</td><td>253</td><td>203</td></tr><tr><td>C5</td><td>284</td><td>324</td><td>344</td><td>364</td><td>384</td><td>284</td><td>234</td></tr><tr><td>C6</td><td>185</td><td>215</td><td>255</td><td>305</td><td>365</td><td>185</td><td>135</td></tr><tr><td>C7</td><td>166</td><td>206</td><td>256</td><td>316</td><td>386</td><td>166</td><td>116</td></tr><tr><td>C8</td><td>257</td><td>287</td><td>327</td><td>377</td><td>437</td><td>257</td><td>207</td></tr><tr><td>C9</td><td>238</td><td>268</td><td>298</td><td>328</td><td>358</td><td>238</td><td>188</td></tr></table>

表 A3 系统负荷预测  
为什么设置事故备用价格更高

Table A3 System load forecast

<table><tr><td>时段数</td><td>系统负荷/MW</td><td>时段数</td><td>系统负荷/MW</td><td>时段数</td><td>系统负荷/MW</td><td>时段数</td><td>系统负荷/MW</td></tr><tr><td>1</td><td>1680</td><td>7</td><td>2760</td><td>13</td><td>3360</td><td>19</td><td>2880</td></tr><tr><td>2</td><td>1800</td><td>8</td><td>2880</td><td>14</td><td>3120</td><td>20</td><td>3360</td></tr><tr><td>3</td><td>2040</td><td>9</td><td>3120</td><td>15</td><td>2880</td><td>21</td><td>3120</td></tr><tr><td>4</td><td>2280</td><td>10</td><td>3360</td><td>16</td><td>2520</td><td>22</td><td>2640</td></tr><tr><td>5</td><td>2400</td><td>11</td><td>3480</td><td>17</td><td>2400</td><td>23</td><td>2160</td></tr><tr><td>6</td><td>2640</td><td>12</td><td>3600</td><td>18</td><td>2640</td><td>24</td><td>1920</td></tr></table>

表A4 节点负荷分配比例

Table A4 Node load distribution ratio

<table><tr><td>节点</td><td>分配比例</td><td>节点</td><td>分配比例</td><td>节点</td><td>分配比例</td><td>节点</td><td>分配比例</td><td>节点</td><td>分配比例</td><td>节点</td><td>分配比例</td></tr><tr><td>A3</td><td>0.013267</td><td>A23</td><td>0.010198</td><td>B3</td><td>0.01769</td><td>B23</td><td>0.016953</td><td>C3</td><td>0.022112</td><td>C23</td><td>0.016996</td></tr><tr><td>A4</td><td>0.020601</td><td>A24</td><td>0.012715</td><td>B4</td><td>0.027468</td><td>B24</td><td>0.012306</td><td>C4</td><td>0.034335</td><td>C24</td><td>0.021192</td></tr><tr><td>A7</td><td>0.009633</td><td>A25</td><td>0.009229</td><td>B7</td><td>0.012844</td><td>B25</td><td>0.007636</td><td>C7</td><td>0.016055</td><td>C25</td><td>0.015382</td></tr><tr><td>A8</td><td>0.021508</td><td>A26</td><td>0.005727</td><td>B8</td><td>0.028677</td><td>B26</td><td>0.015437</td><td>C8</td><td>0.035846</td><td>C26</td><td>0.009545</td></tr><tr><td>A12</td><td>0.00035</td><td>A27</td><td>0.011578</td><td>B12</td><td>0.000467</td><td>B27</td><td>0.011317</td><td>C12</td><td>0.000584</td><td>C27</td><td>0.019296</td></tr><tr><td>A15</td><td>0.013185</td><td>A28</td><td>0.008488</td><td>B15</td><td>0.01758</td><td>B28</td><td>0.015575</td><td>C15</td><td>0.021975</td><td>C28</td><td>0.014146</td></tr><tr><td>A16</td><td>0.013556</td><td>A29</td><td>0.011681</td><td>B16</td><td>0.018074</td><td>B29</td><td>0.000505</td><td>C16</td><td>0.022593</td><td>C29</td><td>0.019468</td></tr><tr><td>A18</td><td>0.00651</td><td>A31</td><td>0.000379</td><td>B18</td><td>0.00868</td><td>B31</td><td>0.06065</td><td>C18</td><td>0.01085</td><td>C31</td><td>0.000632</td></tr><tr><td>A20</td><td>0.028018</td><td>A39</td><td>0.045488</td><td>B20</td><td>0.037357</td><td>—</td><td>—</td><td>C20</td><td>0.046696</td><td>C39</td><td>0.075813</td></tr><tr><td>A21</td><td>0.011289</td><td>—</td><td>—</td><td>B21</td><td>0.015053</td><td>—</td><td>—</td><td>C21</td><td>0.018816</td><td>—</td><td>—</td></tr></table>

![](images/f0361ea24a356c706c337320bfc0bda9514b752fcf54eb5dee7f69271df6fd9b.jpg)  
收稿日期：2021-10-10。  
蔡帜  
作者简介：  
蔡帜(1985)，男，工学硕士，高级工程师，主要从事电力市场、电力系统调度方面的研究工作，caizhi@epri.sgcc.com.cn。

(责任编辑 邱丽萍)

# Configuration Scheme of Provincial Reserve Capacity in Regional Power Grid, Part II: Optimization Model

CAI Zhi, DING Qiang, CUI Hui, DAI Sai, LI Qiang, LI Yuxuan (China Electric Power Research Institute)

KEY WORDS: new energy consumption; power system reserve; N1 security; robust optimization; Benders decomposition

With the continuous increase of new energy penetration, the fluctuation caused by wind and photovoltaic power generation will greatly increase the uncertainty of system power flow, causing more unpredictable overloads and increasing operational risks. At the same time, during continuous construction and large-scale power transmission of inter-provincial highvoltage AC/DC tie lines, the regional power grid needs reservation of more reserves to ensure the N-1 safety. Therefore, both new energy uncertainty and N-1 shall be considered in the future reservation of regional power grid reserve.

According to the province-based reserve capacity reservation mechanism of regional power grid proposed in the previous article in the series (I) Mechanism Design, the new energy uncertainty, N-1 without power loss and N1 with power loss scenarios are considered in the joint optimization model of electric energy and reserve as follows:

1) In the joint optimization model under the condition of interconnected power grid, it is necessary to consider province-based reservation of load reserve and sharing of emergency reserve in the whole power grid.

2) In the power grid with access of new energy at a high proportion, the deviation of new energy prediction is more significant than that of load prediction, so the paper mainly considers the prediction error of new energy. Based on the previous article in the series (I) Mechanism Design, the means of expression of new energy output range formed by Satisfaction Probability of Non-emergency Reserve (SPN) is used, that is, when new energy units fluctuate in the output range, the province's load reserve need to be guaranteed abundant, so as to meet the requirements of SPN index. Based on the robust theory and considering the confidence interval of new energy output, the uncertainty constraints in the base case conditions and N1 without power loss are transformed into deterministic mixed integer programming.

3) In the scenario of load reserve adjustment of N-1 without power loss, it can be considered that power generation is not affected, and still performed according to its original generation schedule, but the power transfe distribution factor has changed.

4) In case of N1 with power loss, such as DC unipolar or bipolar blocking, system disconnection or unit fault, the power shortage will occur in the power grid. When the unbalanced power is larger, it is necessary to call the emergency reserve in whole power grid. The relevant objectives and constraints of emergency reserve are extracted to obtain Benders sub -problems. Each sub-problem spans a single period of time and consists of all emergency reserve call constraints. The unit commitment variables, unit output variables and load reserve variables are fixed as the solution value of the main problem. A Benders sub-problem is formulated for each period of time, to minimize the cost of emergency reserve capacity in that period of time. According to the feasibility or optimality of the sub-problem, the feasibility or optimality cutting plane of Benders is generated respectively and returned to the main problem.

A calculation example verifies the effectiveness of the proposed reservation model and solution method. Due to complex power grid structure and characteristics of China’s power grid, and large congestion in some provinces, higher requirements for safe operation of power grid are put forward with the rapid growth in the proportion of new energy and the construction of the electricity spot market. Upon comprehensive consideration of multiple scenarios of new energy output uncertainty, N1without power loss and N1 with power loss, it is ensured that the power system has sufficient and reasonably distributed reserves to handle new energy power fluctuation and emergency power shortage, which is of certain reference significance for the safe dispatching of new power systems in the future.