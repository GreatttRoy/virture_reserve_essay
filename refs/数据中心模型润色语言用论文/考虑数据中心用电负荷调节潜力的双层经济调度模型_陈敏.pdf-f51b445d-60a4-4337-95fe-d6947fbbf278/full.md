DOI：10.13334/j.0258-8013.pcsee.180456 文章编号：0258-8013 (2019) 05-1301-13 中图分类号：TM 73

# 考虑数据中心用电负荷调节潜力的双层经济调度模型

陈敏 <sup>1</sup>，高赐威 <sup>1</sup>，陈宋宋<sup>2</sup>，李德智 <sup>2</sup>，刘强 <sup>3</sup>

(1．东南大学电气工程学院，江苏省 南京市 210096；2．中国电力科学研究院有限公司，北京市 海淀区 100192；3．国网浙江省电力有限公司，浙江省 杭州市 310007)

# Bi-level Economic Dispatch Modeling Considering the Load Regulation Potential of Internet Data Centers

CHEN Min<sup>1</sup>, GAO Ciwei<sup>1</sup>, CHEN Songsong<sup>2</sup>, LI Dezhi<sup>2</sup>, LIU Qiang<sup>3</sup>

(1. School of Electrical Engineering, Southeast University, Nanjing 210096, Jiangsu Province, China;

2. China Electric Power Research Institute, Haidian District, Beijing 100192, China;

3. Zhejiang Electric Power Corporation, Hangzhou 310007, Zhejiang Province, China)

ABSTRACT: With the rapid development of internet technology, the scale and quantity of the data centers is expanding rapidly, and the data centers have become a heavy load. Geographically distributed internet data centers (IDCs) can transfer power load by transferring data workload through data network. This paper established the encapsulated power consumption model of IDCs and analyzed their load regulation potential, based on which, a bi-level economic dispatch model considering the load regulation potential of IDCs was proposed. The sensitivity of the regulation potential of IDCs to the delay bound for processing data load was also analyzed in this paper. The case study showed the application of the proposed model. The simulation results showed that, the economic dispatch considering the load regulation potential of IDCs can reduce operation cost of the power system. Furthermore, the regulation potential of IDCs increases with the increase of the delay bound, and the sensitivity of their regulation potential to the delay bound decreases with the increase of the delay bound.

KEY WORDS: internet data centers; regulation potential; bi-level economic dispatch; delay bound; sensitivity analysis

摘要：随着互联网技术的高速发展，数据中心的规模和数量正在迅速扩大，数据中心已成为体量可观的电力负荷。互联网数据中心(internet data centers，IDCs)通过数据网络传递数据负荷可实现电力负荷的转移。该文首先建立IDCs的功耗模型，对其进行封装并分析其负荷调节潜力，在此基础上，提出含 IDCs 的双层经济调度模型，同时进行 IDCs 的负荷调节潜力关于数据负荷处理延迟界限的灵敏度分析。通过算例分析说明所提出模型的应用方法，仿真结果说明，IDCs参与电力系统经济调度能够降低电力系统的全系统运行成本，同时，IDCs的负荷调节潜力随延迟界限的增加而增加，且其灵敏度随延迟界限的增加而减小。

关键词：互联网数据中心；负荷调节潜力；双层经济调度；延迟界限；灵敏度分析

## 0 引言

近年来，随着互联网技术的高速发展，数据中心的规模和数量正在迅速扩大，数据中心已成为体量可观的电力负荷。据统计，全球数据中心的电力消耗已经占到全球电力总供给的 1.3%<sup>[1]</sup>，我国的数据中心电耗也已经占到全国总电耗的 1%<sup>[2]</sup>。其中，根据是否与其他数据中心互联，数据中心可以分为两类：一是独立的数据中心，如传统的机房，这些数据中心一般不与其他数据中心进行数据传输，且其规模一般较小；二是互联网数据中心(internet datacenters，IDCs)，如谷歌、微软、腾讯等大型互联网公司都拥有多个分布在全球(全国)的数据中心，这些数据中心通过光纤等网络传输设备互联，数据负荷可以在不同的数据中心之间传输，且这些数据中心的规模一般较大。据统计，微软在华盛顿的数据中心的功耗已达 48MW，相当于约 40000 户家庭的电力消耗<sup>[3]</sup>。

利用 IDCs 的地理分布差异，可以通过 IDCs数据负荷的转移实现电力负荷的空间转移，区别于传统柔性负荷(空调<sup>[4-7]</sup>、电动汽车<sup>[8-10]</sup>等)主要是在时间维度上调节负荷从而达到削峰、填谷的效果，IDCs 这一类型的负荷主要是在空间维度上调节负荷从而达到平衡地区负荷的效果，可将其作为一种重要的需求响应资源纳入到电力系统运行中，以提高电力系统的综合运营效率。然而，目前，电力系统运营商并未有效地利用IDCs的地理分布差异特性。

目前关于利用 IDCs 的地理分布差异特性的研究，主要集中在以下三方面：一是研究利用实时电价的时间和地域差异性，通过将数据负荷分配到电价较低的数据中心处理来减少电费<sup>[11-33]</sup>；二是考虑到 IDCs 的数据负荷分配给电网带来的不确定性，研究制定针对IDCs的电价政策以引导IDCs的数据负荷分配，从而平衡地区电力负荷<sup>[3,34-35]</sup>；三是研究IDCs如何参与一般的电力调节市场(辅助服务市场)<sup>[36-41]</sup>。然而，电价引导负荷调节一般具有滞后性和不确定性，对于实时电力系统，难以及时引导IDCs 进行数据负荷转移来有效地调节不同电力节点的电力需求量；而在参与调节市场(辅助服务市场)投标时，市场设计者没有考虑到 IDCs的地理分布差异，IDCs只被允许和一般参与方一样进行单独投标，IDCs的电力负荷调节潜力没有被充分利用。

基于上述考虑，考虑到 IDCs 的地理分布差异特性，本文研究考虑 IDCs 负荷调节潜力的经济调度模型，以评估其负荷调节潜力及其参与经济调度的经济效益，从而帮助电力系统运营商有效地利用IDCs的地理分布差异特性。此外，考虑到数据负荷处理的延迟界限是IDCs服务水平的重要评价标准，而放宽延迟界限可以降低 IDCs的功耗、提高 IDCs的电力负荷调节潜力，进一步，本文还分别研究独立的数据中心、以及 IDCs 的负荷调节潜力关于延迟界限的灵敏度，以帮助数据中心运营商寻找电力负荷调节潜力和延迟界限之间的平衡。

## 1 IDCs 的功耗模型

数据中心的功耗主要由处理数据负荷(web 数据负荷、视频处理数据负荷等)的服务器以及维持服务器正常运行的网络传输设备、存储设备、冷却系统、照明系统、配电系统等产生。其中，服务器能耗约占 40%，存储设备和网络通信设备约各占 5%，空调系统约占 40%，配电系统约占 10%<sup>[2]</sup>。此外，IDCs 之间通过光纤等传输设施可以进行数据(数据负荷)传输。因此，IDCs 的功耗建模包括以下三方面：一是数据中心功耗与服务器功耗之间的函数关系建模；二是服务器的功耗与数据负荷量之间的函数关系建模；三是分布于不同电力节点的 IDCs 之间的函数关系建模。

本节首先提出建模的假设条件，接着从以上三个方面分别进行建模，得到完整的 IDCs 的功耗模型，在此基础上，推导出 IDCs 的功耗模型的转换形式，对其进行封装并分析 IDCs的负荷调节潜力，以适应电力系统的经济调度。

## 1.1 假设条件

定义 T= {1,2,…,U}为时间槽的集合，时间槽的长度与电力系统调度计划和更新数据负荷分配决策的时间尺度相匹配，如：一个小时；定义 N{1,2,…,V}为一组分布于不同电力节点的IDCs的集合。在时间槽 t(t ∈ T)内，对于数据中心 i(i ∈ N)，有：

假设条件 1：数据中心 i 为高效数据中心，其他(网络传输设备、存储设备、冷却系统、照明系统、配电系统等)功耗是服务器功耗的线性函数；

假设条件 2：数据中心 i 采用动态集群服务器配置(dynamic cluster server configuration，DCSC)，即仅运行最少数量的活跃服务器以额定功率处理数据负荷，其他服务器关闭或睡眠；

假设条件 3：数据中心 i 为均匀数据中心，即数据中心 i 中的所有服务器是同质的(性能、额定功率等)；

假设条件 4：分配到数据中心 i 的数据负荷均匀分布到各活跃服务器上，并采用 M/M/1 排队模型来估计数据负荷在数据中心 i 中的平均逗留时间，平均逗留时间不超过数据中心运营商和用户签订的服务水平协议(service level agreement，SLA)中的延迟界限D；

假设条件 5：数据负荷为延迟敏感型数据负荷，延迟界限D不超过一个时间槽的长度；

假设条件 6：分布于不同电力节点的互联网数据中心 i 由 1 个单一的数据中心运营商统一管理，并 采 用 数 据 负 荷 均 衡 技 术 (geographic loadbalancing，GLB)。即由一个数据负荷均衡管理器负责分配到达前端门户网站服务器的数据负荷量 L<sup>t</sup>到不同地区的数据中心。

## 1.2 功耗模型

1.2.1 数据中心功耗与服务器功耗之间的函数关系建模

根据假设条件 1、2、3，数据中心功耗可以建

模为活跃服务器数量的线性函数，即：

$$
e _ {i} ^ {t} = k _ {i} m _ {i} ^ {t} + \beta_ {i}, \quad \forall i \in N, t \in T\tag{1}
$$

式中：T为时间槽的集合；N 为一组分布于不同电力节点的 IDCs的集合； $e _ { i } ^ { t }$ 为在时间槽t，数据中心i 的功耗； $m _ { i } ^ { t }$ 为在时间槽 t，数据中心 i中活跃服务器的数量；正常数 $k _ { i }$ 为增加一个活跃服务器数量而增加的数据中心 i 的功耗；正常数 $\beta _ { i }$ 为数据中心 i运营时的固定功耗。

此外，由于数据中心 i 中的服务器的数量是有限的，有：

$$
m _ {i} ^ {t} = 0, 1, \dots , M _ {i}, \quad \forall i \in N, t \in T\tag{2}
$$

式中 $M _ { i }$ 为数据中心 i 中服务器的数量。

## 1.2.2 服务器功耗与数据负荷量之间的函数关系建模

根据假设条件 2、3，服务器功耗是活跃服务器数量的线性函数，因此服务器功耗与数据负荷量之间的函数关系可以用活跃服务器数量与数据负荷量之间的函数关系表示。根据假设条件 4、5，活跃服务器数量与数据负荷量之间的函数关系(即数据负荷处理延迟约束)建模为

$$
0 <   \frac {1}{\sum_ {\mu_ {i} - \frac {\delta \in \Phi}{m _ {i} ^ {t}}} \lambda_ {\delta i} ^ {t}} \leq D, \quad \forall i \in N, t \in T\tag{3}
$$

式中： $\lambda _ { \delta i } ^ { t }$ 为在时间槽 t，从前端门户网站服务器$\delta ( { \boldsymbol { \delta } } \in { \boldsymbol { \phi } } )$ 分配到数据中心 i的数据负荷量； $\sum _ { \delta \in \mathcal { P } } \lambda _ { \delta i } ^ { t }$ 为在时间槽 t，到达数据中心 i 的总数据负荷量；$\big ( \sum _ { \delta \in \boldsymbol { \phi } }$ )<sup>t</sup> $) / m _ { i } ^ { t }$ 为在时间槽 t，到达数据中心 i 中的每个活跃服务器上的数据负荷量； $\mu _ { i }$ 为数据中心 i 中的每个活跃服务器的平均服务速率，当服务器同质时(假设条件 3)， $\mu _ { i }$ 的值等于单个活跃服务器的服务速率，是一个取决于服务器性能和数据负荷种类的固定性能参数； $1 / [ \mu _ { i } - ( \sum _ { \delta \in \phi } \lambda _ { \delta i } ^ { t } ) / m _ { i } ^ { t } ]$ 为 M/M/1 排队模型下，数据负荷在数据中心 i 中的平均逗留时间<sup>[42]</sup>；D为数据中心运营商和用户签订的服务水平协议中数据负荷处理的延迟界限。

此外，当 $\sum _ { \delta \in \phi } \lambda _ { \delta i } ^ { t } = 0$ 时，认为满足延迟约束时的最小活跃服务器数量 $m _ { i } ^ { t } { = } 0$ 。基于此，可将式(3)改写为以下形式：

$$
m _ {i} ^ {t} \geq \frac {1}{\mu_ {i} - \frac {1}{D}} \sum_ {\delta \in \Phi} \lambda_ {\delta i} ^ {t}, \quad \forall i \in N, t \in T\tag{4}
$$

## 1.2.3 分布于不同电力节点的 IDCs 之间的函数关系建模

根据假设条件 6，有数据负荷进出平衡约束：

$$
L _ {\delta} ^ {t} = \sum_ {i \in N} \lambda_ {\delta i} ^ {t}, \quad \lambda_ {\delta i} ^ {t} = 0, 1, \dots , L _ {\delta} ^ {t}, \forall i \in N, \delta \in \Phi , t \in T\tag{5}
$$

式中： $L _ { \delta } ^ { t }$ 表示在时间槽 t，到达前端门户网站服务器的数据负荷量。

## 1.2.4 IDCs 的功耗模型

综上，根据式(1)—(3)、(5)可得，IDCs 的功耗模型为

$$
\left\{ \begin{array}{l} e _ {i} ^ {t} = k _ {i} m _ {i} ^ {t} + \beta_ {i} \\ 0 \leq m _ {i} ^ {t} \leq M _ {i} \\ m _ {i} ^ {t} \geq \frac {1}{\mu_ {i} - \frac {1}{D}} \sum_ {\delta \in \Phi} \lambda_ {\delta i} ^ {t} \\ L _ {\delta} ^ {t} = \sum_ {i \in N} \lambda_ {\delta i} ^ {t} \\ \lambda_ {\delta i} ^ {t}, m _ {i} ^ {t} \text {为正整数} \end{array} \right.\tag{6}
$$

## 1.3 转换&封装

## 1.3.1 IDCs 功耗模型的转换

根据式(6)中的第一项，有：

$$
m _ {i} ^ {t} = \frac {e _ {i} ^ {t} - \beta_ {i}}{k _ {i}}\tag{7}
$$

1）式(6)中第二项的转换。

将式(7)代入式(6)中的第二项，得 $e _ { i } ^ { t }$ 的范围为

$$
\beta_ {i} \leq e _ {i} ^ {t} \leq k _ {i} M _ {i} + \beta_ {i}\tag{8}
$$

2）式(6)中第三、第四项的转换。将式(7)代入式(6)中第三项，得到：

$$
\frac {\mu_ {i} - \frac {1}{D}}{k _ {i}} (e _ {i} ^ {t} - \beta_ {i}) \geq \sum_ {\delta \in \Phi} \lambda_ {\delta i} ^ {t}\tag{9}
$$

其中，式(9)取等号时， $e _ { i } ^ { t }$ 有最小值，记为 $e _ { i , \mathrm { m i n } } ^ { t } \colon$

$$
e _ {i, \min} ^ {t} = \frac {k _ {i}}{\mu_ {i} - \frac {1}{D}} \sum_ {\delta \in \Phi} \lambda_ {\delta i} ^ {t} + \beta_ {i}\tag{10}
$$

此时，根据式(7)，活跃服务器数量为 $m _ { i } ^ { t } =$ $( \sum _ { \delta \in \phi } \lambda _ { \delta i } ^ { t } ) / ( \mu _ { i } - 1 / D )$ ，根据 M/M/1 排队模型，数据中心i中的数据负荷处理的延迟时间为 $1 / [ \mu _ { i } - ( \sum _ { \delta \in \phi } \lambda _ { \delta i } ^ { t } ) /$ $m _ { i } ^ { t } ] = D$ ，刚好等于延迟界限。因此， $e _ { i , \mathrm { m i n } } ^ { t }$ 的物理含义为数据中心 i 满足数据负荷处理延迟约束时的最小功耗值，而 $k _ { i } / ( \mu _ { i } - 1 / D )$ 的物理含义为数据中心 i处理单位数据负荷所需的最小变动功耗。

将式(9)关于 i 求和，有：

$$
\sum_ {i \in N} [ \frac {\mu_ {i} - \frac {1}{D}}{k _ {i}} (e _ {i} ^ {t} - \beta_ {i}) ] \geq \sum_ {i \in N} \sum_ {\delta \in \Phi} \lambda_ {\delta i} ^ {t}\tag{11}
$$

将式(6)中的第四项关于 $\delta$ 求和，有：

$$
\sum_ {\delta \in \varPhi} L _ {\delta} ^ {t} = \sum_ {\delta \in \varPhi} \sum_ {i \in N} \lambda_ {\delta i} ^ {t}\tag{12}
$$

将式(12)代入式(11)，得式(6)中第三、第四项的转换形式为

$$
\sum_ {i \in N} [ \frac {\mu_ {i} - \frac {1}{D}}{k _ {i}} (e _ {i} ^ {t} - \beta_ {i}) ] \geq \sum_ {\delta \in \Phi} L _ {\delta} ^ {t}\tag{13}
$$

其中，当且仅当 $e _ { i } ^ { t } { = } e _ { i , \mathrm { m i n } } ^ { t }$ 、∀i∈N时，式(13)取等号。

3）式(6)中第五项的处理。

式(6)中第五项为 $\lambda _ { \delta i } ^ { t }$ 、 $m _ { i } ^ { t }$ 的整数约束，在该约束下， $e _ { i } ^ { t }$ 为一个非连续变量，但考虑到一个数据中心中有数以万计的服务器及数据负荷量，一个服务器或一个数据负荷所产生的功耗(W 级)对 e<sub>i</sub><sup>t</sup>(kW 级甚至 MW 级)的影响几乎可以忽略不计，因此，可以近似认为 $e _ { i } ^ { t }$ 是连续变化的。换句话说，在将式(6)转换为变量仅为 $e _ { i } ^ { t }$ 的功耗模型的过程中，可放松对$\lambda _ { \delta i } ^ { t }$ $m _ { i } ^ { t }$ 的整数约束，即忽略式(6)中第五项。

综上，IDCs 的功耗模型可用式(8)、(13)表示。

## 1.3.2 IDCs 功耗模型的封装

根据式(8)、(13)，可将 IDCs功耗模型封装为

$$
\left\{ \begin{array}{l} \sum_ {i \in N} [ \alpha_ {i} (e _ {i} ^ {t} - \beta_ {i}) ] \geq \vartheta_ {t} \\ \beta_ {i} \leq e _ {i} ^ {t} \leq \xi_ {i} \end{array} \right.\tag{14}
$$

式中： $\alpha _ { i } = ( \mu _ { i } - 1 / D ) / k _ { i } ; ~ \vartheta _ { t } = \sum _ { \delta \in \Phi } L _ { \delta } ^ { t } ; ~ \xi _ { i } = k _ { i } M _ { i } + \beta _ { i }$ 其中，当且仅当 $e _ { i } ^ { t } { = } e _ { i , \operatorname* { m i n } } ^ { t } , \forall i \in N$ 时，式(14)取等号。

式(14)中， $\alpha _ { i } .$ 、 $\beta _ { i }$ 、 $\mathcal { A } _ { t }$ 、<sub>i</sub>是数据中心运营商需要提供给电力系统运营商的参数。其中： $1 / \alpha _ { i }$ 表示数据中心 i 处理单位数据负荷所需的最小变动功耗； $\mathcal { s } _ { t }$ 表示时间槽 t 内 IDCs 所需处理的数据负荷总量； $\xi _ { i } .$ 、 $\beta _ { i }$ 分别为数据中心 i 功耗的上、下限。

从式(6)到(14)的转换，可以发现，IDCs之间的数据负荷流动，也是 IDCs 所在节点之间的电力需求的流动。定义 $\varPi = \{ 1 , 2 , \cdots , W \}$ 为电力节点的集合，假设互联网数据中心 i(iN)位于电力系统节点I(I∈II)，分布于不同电力节点的 IDCs 之间的数据流动和功率流动如图 1所示。

![](images/0b34a796bb5f141a5efa358ebe665d762882f38447d356660b163f5ebce845bb.jpg)  
图 1 分布于不同电力节点的 IDCs 之间的  
数据流动和功率流动  
Fig. 1 Data and power flow between geo-distributed IDCs

## 1.3.3 IDCs 的负荷调节潜力分析

定义 IDC i 在时间槽 t 内的负荷调节潜力为 $e _ { i } ^ { t }$ 在满足式(14)下的取值范围的上、下限之差。根据式(14)， $e _ { i } ^ { t }$ 取值范围的上限为 $\xi _ { i }$ ，在其他参数 $( \alpha _ { i } ,$ $\beta _ { i }$ $\mathcal { S } _ { t } ( \forall i \in N ) )$ 不变的情况下， $e _ { i } ^ { t }$ 取值范围的下限$e _ { i , \mathrm { m i n } } ^ { t }$ 仅取决于 $e _ { j } ^ { t } ( \forall j \in N$ 且 $j \neq i )$ 的取值。以下具体分析 $e _ { i , \mathrm { m i n } } ^ { t }$ 与 $e _ { j } ^ { t }$ 的关系。

根据式(14)，有：

$$
e _ {i, \min} ^ {t} \leq e _ {i} ^ {t} \geq \max \left\{\beta_ {i} + \frac {\vartheta_ {t} - \sum_ {j \in N , j \neq i} \left[ \alpha_ {j} (e _ {j} ^ {t} - \beta_ {j}) \right]}{\alpha_ {i}}, \beta_ {i} \right\}\tag{15}
$$

其中，当且仅当 $e _ { i } ^ { t } { = } e _ { i , \mathrm { m i n } } ^ { t } , ~ e _ { j } ^ { t } { = } e _ { j , \mathrm { m i n } } ^ { t }$ 时，式(15)取等号，即：

$$
e _ {i, \min} ^ {t} = \max \left\{\beta_ {i} + \frac {\vartheta_ {t} - \sum_ {j \in N , j \neq i} \left[ \alpha_ {j} (e _ {j , \min} ^ {t} - \beta_ {j}) \right]}{\alpha_ {i}}, \beta_ {i} \right\}\tag{16}
$$

根据式(15)、(16)，可以发现，只有当 $e _ { i } ^ { t } { = } e _ { i , \operatorname* { m i n } } ^ { t }$ $e _ { j } ^ { t } { = } e _ { j , \mathrm { m i n } } ^ { t }$ 时， $e _ { i , \mathrm { m i n } } ^ { t }$ 和 $e _ { j , \mathrm { m i n } } ^ { t }$ 之间才存在明确的数值关系(即式(16))。具体如下：

1）当 $\beta _ { i } \ge \beta _ { i } + \{ \vartheta _ { t } - \sum _ { j \in N , j \ne i } [ \alpha _ { j } ( e _ { j , \mathrm { m i n } } ^ { t } - \beta _ { j } ) ] \} / \alpha _ { i }$ 时：

$$
e _ {i, \mathrm{min}} ^ {t} = \beta_ {i}\tag{17}
$$

此时， $e _ { i , \mathrm { m i n } } ^ { t }$ 不随 $e _ { j , \mathrm { m i n } } ^ { t }$ 变化，即 IDC i的负荷调节潜力不变。

2）当 $\beta _ { i } \le \beta _ { i } + \{ \vartheta _ { t } - \sum _ { j \in N , j \ne i } [ \alpha _ { j } ( e _ { j , \mathrm { m i n } } ^ { t } - \beta _ { j } ) ] \} / \alpha _ { i }$ 时：

$$
e _ {i, \min} ^ {t} = \beta_ {i} + \frac {\vartheta_ {t} - \sum_ {j \in N , j \neq i} [ \alpha_ {j} (e _ {j , \min} ^ {t} - \beta_ {j}) ]}{\alpha_ {i}}\tag{18}
$$

此时， $e _ { i , \mathrm { m i n } } ^ { t }$ 随着 $e _ { j , \mathrm { m i n } } ^ { t }$ 的增加而线性减小，比例因子为 $k _ { i } ( \mu _ { j } - 1 / D ) / [ k _ { j } ( \mu _ { i } - 1 / D ) ]$ 。即 IDC i 的负荷调节潜力随着 $e _ { j , \mathrm { m i n } } ^ { t }$ 的增加而线性增加，比例因子为$k _ { i } ( \mu _ { j } - 1 / D ) / [ k _ { j } ( \mu _ { i } - 1 / D ) ]$

3）特殊的，当各 IDCs的 $\mu _ { i } , k _ { i }$ 相同时，即 $\mu _ { i } = \mu _ { \setminus }$ $k _ { i } = k$ 、∀i∈N时，有：

$$
e _ {i, \min} ^ {t} = \max \left\{\beta_ {i}, \frac {\vartheta_ {t}}{\alpha_ {i}} + \sum_ {j \in N} \beta_ {j} - \sum_ {j \in N, j \neq i} e _ {j, \min} ^ {t} \right\}\tag{19}
$$

其中，当 $\beta _ { i } \le \mathcal { S } _ { t } / \alpha _ { i } + \sum _ { j \in N } \beta _ { j } - \sum _ { j \in N , j \ne i } e _ { j , \operatorname* { m i n } } ^ { t }$ 时，有：

$$
e _ {i, \min} ^ {t} = \frac {\vartheta_ {t}}{\alpha_ {i}} + \sum_ {j \in N} \beta_ {j} - \sum_ {j \in N, j \neq i} e _ {j, \min} ^ {t}\tag{20}
$$

此时， $e _ { i , \mathrm { m i n } } ^ { t }$ 随着 $e _ { j , \mathrm { m i n } } ^ { t }$ 的增加而等量减小。即IDCi 的负荷调节潜力随着 $e _ { j , \mathrm { m i n } } ^ { t }$ 的增加而等量增加。

## 2 双层经济调度模型

## 2.1 基本架构

假设由 1 组分布于不同电力节点的 V个 IDCs由 1 个单一的数据中心运营商统一管理，1 组为 V个 IDCs 供电的发电厂由 1 个单一的电力系统运营商统一管理。含 IDCs 的双层经济调度模型的基本架构如图 2所示。

上层模型为含 IDCs 的日前经济调度模型，由电力系统运营商使用。数据中心运营商根据对次日每个时间槽 t 内的数据负荷量预测情况 $\sum _ { \delta \in \phi } \lambda _ { \delta } ^ { t }$ ，向电力系统运营商上报封装好的 IDCs 功耗约束条件(即式(14))，电力系统运营商以最小化有功成本的方式确定次日时间槽 t 内的机组出力计划 $P _ { \mathrm { G } , I } ^ { t }$ 和各

![](images/91724b8d5a0e413d2497e450fd226bb5feaec0e9f197586ddcc184e823b8aa9b.jpg)  
图2 含IDCs 的双层经济调度的基本架构  
Fig. 2 Framework of bi-level economic dispatch with IDCs

IDCs的负荷计划 $e _ { i ^ { \mathsf { c } } } ^ { t }$ 。

下层模型为 IDCs 的实时负荷控制模型，由数据中心运营商使用。在实时运行时，数据中心运营商根据调度计划 e<sup>t</sup>以及实际数据负荷量 $L _ { \delta } ^ { t \prime } ,$ ，以最小化 IDCs 的实际出力与调度计划之间的偏差、以及最小化数据负荷处理的总延迟时间为优化目标，确定时间槽 t 内各 IDCs 的数据负荷分配量<sup>t</sup>' 以及活跃服务器数量 $m _ { i } ^ { t \prime }$ 。

## 2.2 上层模型

上层模型的目标函数为最小化发电机组的有功供电成本(式(21))，约束条件主要考虑电力系统的有功功率平衡约束(式(22))、IDCs 用电负荷的功耗约束(式(23))、节点电压约束(式(24))、发电机组有功出力约束(式(25))、发电机组爬坡约束(式(26))、以及线路传输有功功率约束(式(27))。数学模型具体如下：

$$
\min C = \sum_ {t \in T} \sum_ {I \in \Pi} (F (P _ {\mathrm{G}, I} ^ {t}) \Delta t)\tag{21}
$$

s.t.

$$
P _ {\mathrm{G}, I} ^ {t} = (P _ {\mathrm{B}, I} ^ {t} + \eta_ {I} e _ {i} ^ {t}) + V _ {I} ^ {t} \sum_ {J \in \varPi} V _ {J} ^ {t} (G _ {I J} \cos \theta_ {I J} ^ {t} + B _ {I J} \sin \theta_ {I J} ^ {t})\tag{22}
$$

$$
\sum_ {i \in N} [ \alpha_ {i} (e _ {i} ^ {t} - \beta_ {i}) ] \geq \vartheta_ {t}, \quad \beta_ {i} \leq e _ {i} ^ {t} \leq \xi_ {i}\tag{23}
$$

$$
V _ {I, \mathrm{min}} \leq V _ {I} ^ {t} \leq V _ {I, \mathrm{max}}\tag{24}
$$

$$
P _ {\mathrm{G}, I, \min} \leq P _ {\mathrm{G}, I} ^ {t} \leq P _ {\mathrm{G}, I, \max}\tag{25}
$$

$$
- P _ {\mathrm{G}, I} ^ {\mathrm{D}} \leq P _ {\mathrm{G}, I} ^ {t} - P _ {\mathrm{G}, I} ^ {t - 1} \leq P _ {\mathrm{G}, I} ^ {\mathrm{U}}\tag{26}
$$

$$
\mid P _ {I J} ^ {t} \mid \leq P _ {I J, \max}\tag{27}
$$

其中：

$$
P _ {I J} ^ {t} = \left(V _ {I} ^ {t}\right) ^ {2} G _ {I J} - V _ {I} ^ {t} V _ {J} ^ {t} \left(G _ {I J} \cos \theta_ {I J} ^ {t} + B _ {I J} \sin \theta_ {I J} ^ {t}\right)\tag{28}
$$

$$
\eta_ {I} = \left\{ \begin{array}{l l} 1, & \text { IDC } i \text {   位于节点   } I \\ 0, & \text { IDC } i \text {   不位于节点   } I \end{array} \right.\tag{29}
$$

式中：C 为发电机组在时间槽集合 T、节点集合 内的总有功供电成本； $F ( P _ { \mathrm { G } , I } ^ { t } )$ 为节点 I 处发电机组在时间槽 t内的有功出力成本； $P _ { \mathrm { G } , I } ^ { t }$ 为节点I处发电机组在时间槽 t 内的有功出力； $P _ { \mathrm { B } , I } ^ { t }$ 为节点 I 处除IDCs 外的其他负荷在时间槽 t 内的有功功耗； $\eta _ { I }$ 表示 IDC i是否位于节点 $I ;$ ； $e _ { i } ^ { t }$ 为 IDC i 在时间槽 t内的有功功耗； $V _ { I } ^ { t } .$ 、 $\mathit { V } _ { J } ^ { t }$ 分别为节点 I、J在时间槽 t内的电压模值； $\theta _ { I J } ^ { t }$ 为节点I、J在时间槽 t内的电压相角差； $G _ { I J \setminus } \ B _ { I J }$ 分别为节点 I、J间线路导纳的实数和虚数部分； $\alpha _ { i }$ $\beta _ { i }$ $\mathcal { A } _ { t }$ $\xi _ { i }$ 是数据中心运营商需要提供给电力系统运营商的参数( $. / \alpha _ { i }$ 表示 IDC i处理单位数据负荷所需的最小变动功耗； $\mathcal { A } _ { t }$ 表示时间槽 t 内 IDCs 所需处理的数据负荷总量； $\xi _ { i } ,$ $\beta _ { i }$ 分别为数据中心 i 功耗的上、下限)； $V _ { I , \mathrm { { m a x } } }$ $V _ { I , \operatorname* { m i n } }$ 分别为节点I处电压模值的上、下限； $P _ { \mathrm { G } , I , \operatorname* { m a x } } \setminus P _ { \mathrm { G } , I , \operatorname* { m i n } }$ 分别为节点I处发电机组的有功出力的上、下限；$P _ { \mathrm { G } , I } ^ { \mathrm { D } }$ 、 $P _ { \mathrm { G } , I } ^ { \mathrm { U } }$ 分别为节点I处发电机组的最大下调有功量和最大上调有功量； $P _ { I J } ^ { t }$ 为节点 I、J 间线路在时间槽 t 内的有功功率流； $P _ { I J , \operatorname* { m a x } }$ 为节点 I、J间线路有功功率流上限。

该模型为典型的大规模混合整数非线性规划模型，决策变量为时间槽 t内的节点电压模值 $V _ { I } ^ { t } ,$ 、节点电压相角 $\theta _ { I ^ { \star } } ^ { t }$ 、发电机组有功出力 $P _ { \mathrm { G } , I } ^ { t } ,$ 、以及 IDCi 有功功耗 $e _ { i ^ { \mathsf { c } } } ^ { t }$ 。

根据式(23)中第一项，可以发现，IDCs 这一类型的负荷同传统负荷(如：空调、电动汽车等)的调度模型的区别主要在于：含 IDCs 这一类型的负荷的调度模型中，主要考虑的是其电力需求在空间维度上的耦合约束；而含传统柔性负荷的调度模型中，主要考虑的是柔性负荷需求在时间维度上的耦合约束。

## 2.3 下层模型

下层模型的目标函数为最小化数据中心的实际出力与调度计划之间的偏差、以及最小化数据负荷处理的总延迟时间，约束条件为服务器数量约束、数据负荷均衡约束、以及延迟约束。数学模型具体如下：

$$
\min \left[ \omega_ {1} \left(k _ {i} m _ {i} ^ {t ^ {\prime}} + \beta_ {i} - e _ {i} ^ {t}\right) ^ {2} + \omega_ {2} \sum_ {i \in N} \left(\frac {\sum_ {\delta \in \Phi} \lambda_ {\delta i} ^ {t ^ {\prime}}}{\mu_ {i} - \frac {\sum_ {\delta \in \Phi} \lambda_ {\delta i} ^ {t ^ {\prime}}}{m _ {i} ^ {t ^ {\prime}}}}\right) \right]\tag{30}
$$

s.t.

$$
m _ {i} ^ {t ^ {\prime}} = 0, 1, \dots , M _ {i}\tag{31}
$$

$$
m _ {i} ^ {t ^ {\prime}} \geq \frac {1}{\mu_ {i} - \frac {1}{D}} \sum_ {\delta \in \Phi} \lambda_ {\delta i} ^ {t ^ {\prime}}\tag{32}
$$

$$
L _ {\delta} ^ {t ^ {\prime}} = \sum_ {i \in N} \lambda_ {\delta i} ^ {t ^ {\prime}}, \quad \lambda_ {\delta i} ^ {t ^ {\prime}} = 0, 1, \dots , L _ {\delta} ^ {t ^ {\prime}}\tag{33}
$$

式中： $\omega _ { 1 }$ 、 $\omega _ { 2 }$ 为目标权重； $L _ { \delta } ^ { t \prime }$ 表示在时间槽 t，实际到达前端门户网站服务器δ的数据负荷量；λ为在时间槽 t，从前端门户网站服务器分配到数据中心 i 的数据负荷量； $m _ { i } ^ { t }$ '为在时间槽 t 的数据中

心 i 的活跃服务器数量。

该模型为典型的大规模非线性整数规划模型，决策变量为在时间槽 t 内从前端门户网站服务器 $\delta$ 分配到数据中心 i 的数据负荷量<sup>t</sup>'、数据中心 i 的活跃服务器数量 $m _ { i } ^ { t } { ' }$ '。

## 3 IDCs 的负荷调节潜力关于延迟界限的灵敏度分析

首先，需要指出：一是本文 1.1 节所提的假设条件 5 在本节中仍然有效，即本文中提及的延迟界限的上界等于一个时间槽的长度；二是本节提及的数据中心的负荷调节潜力指的是数据中心的最大功耗与满足延迟约束下的数据中心最小功耗之间的差值。

增加延迟界限会减少满足延迟约束下的数据中心最小功耗，从而提高数据中心参与电力系统运行的调节潜力，但同时，增加延迟界限会增加数据负荷的平均逗留时间，降低用户体验。基于上述考虑，本节研究了独立的数据中心以及 IDCs 的负荷调节潜力关于延迟界限的灵敏度，以寻找数据中心运营商负荷调节潜力和用户体验之间的利益均衡点。

本节首先分别从数学公式和物理含义两个角度推导出独立数据中心的负荷调节潜力关于延迟界限的灵敏度公式，在此基础上，推导出 IDCs 的负荷调节潜力关于延迟界限的灵敏度公式。

## 3.1 独立数据中心的负荷调节潜力关于延迟界限的灵敏度

## 3.1.1 数学公式推导

对满足延迟约束下的独立数据中心的最小功耗 $e _ { i , \mathrm { m i n } } ^ { t } ($ (即式(10))进行求导，得到 $e _ { i , \mathrm { m i n } } ^ { t }$ 关于延迟界限D的导数为

$$
\frac {\partial}{\partial D} e _ {i, \min} ^ {t} = - \frac {k _ {i}}{(D \mu_ {i} - 1) ^ {2}} \sum_ {\delta \in \Phi} \lambda_ {\delta i} ^ {t}\tag{34}
$$

根据式(34)，可以发现其导数恒为负值，且导数绝对值随D的增加而减小，其物理意义为：在数据负荷量不变的情况下， $e _ { i , \mathrm { m i n } } ^ { t }$ 随着D的增加而减少，并且 $e _ { i , \mathrm { m i n } } ^ { t }$ 随着D的增加而减少的速率会逐渐减小。即独立的数据中心的负荷调节潜力随着 D 的增加而增加，并且其负荷调节潜力随着D的增加而增加的速率会逐渐减小。

## 3.1.2 物理含义推导

以下通过图3所描述的放宽延迟界限对满足延迟约束下的数据中心的最小功耗的影响示意图，分析 $e _ { i , \mathrm { m i n } } ^ { t }$ 关于D的灵敏度。

![](images/c297aec6f8493c7603b1885e9cf2cb90575f10502eadb5cdb1c6440c28393155.jpg)  
图3 放宽延迟界限对满足延迟约束下的数据中心最小功耗的影响示意图  
Fig. 3 The influence of delay bound relaxation on the minimum power consumption of data centers under delay constraint

在任一时间槽 $( \boldsymbol { t } _ { \varsigma } , \boldsymbol { t } _ { \varsigma } + \Delta { t } )$ 内，数据中心能耗 $E _ { i } ^ { t _ { \varsigma } } =$ $e _ { i , \mathrm { m i n } } ^ { t } \Delta t$ 由两部分构成：一是和数据负荷无关的固定能耗 $\beta _ { i } \Delta t ($ (可以理解为数据负荷量为零时的数据中心能耗)；二是和数据负荷有关的能耗(除固定能耗之外的数据中心能耗)。为满足延迟界限，活跃服务器的服务能力必然是冗余的(服务强度 $\rho { = } ( \sum _ { \delta \in \phi } \lambda _ { \delta i } ^ { t } ) /$ $m _ { i } ^ { t } / \mu _ { i } < 1 )$ ，因此和数据负荷有关的能耗可分为有效能耗 $E _ { i , \# \# \# } ^ { t _ { \zeta } }$ (和运算次数有关的能耗)和无效能耗(和运算次数无关的能耗，可以理解为因活跃服务器服务能力冗余而产生的能耗)。

由于处理一定数量的数据负荷所需运算次数是固定的，即不同延迟界限下的有效能耗相同，有：

$$
\begin{array}{r l} & E _ {i, \text {有效}} ^ {t _ {\zeta}} = (e _ {i, \min} ^ {t} - \beta_ {i}) g (D) = \\ & \qquad (e _ {i, \min} ^ {t} - \Delta e _ {i, \min} ^ {t} - \beta_ {i}) g (D + \Delta D) \end{array}\tag{35}
$$

式中： $g ( D )$ 为有效能耗的等效时间长度，是关于延迟界限 D 的函数； $\Delta e _ { i , \mathrm { m i n } } ^ { t }$ 为延迟界限增加ΔD时，满足延迟约束下的数据中心 i 的最小功耗减少量。

在时间区间 $( \boldsymbol { t } _ { \varsigma } , \boldsymbol { t } _ { \varsigma } + \Delta \boldsymbol { t } )$ 内，若一定数量的活跃服务器具备的计算能力刚好能够满足处理一定数量的数据负荷所需的运算次数，则有效能耗可以表示为该数量的活跃服务器所对应的能耗，即：

$$
E _ {i, \text {有效}} ^ {t _ {\varsigma}} = k _ {i} \frac {\sum_ {\delta \in \varPhi} \lambda_ {\delta i} ^ {t}}{\mu_ {i}} \Delta t\tag{36}
$$

将式(10)代入式(36)，有：

$$
E _ {i, \text {有效}} ^ {t _ {\varsigma}} = (e _ {i, \min} ^ {t} - \beta_ {i}) \frac {\mu_ {i} - \frac {1}{D}}{\mu_ {i}} \Delta t\tag{37}
$$

将式(37)代入式(35)，有：

$$
g (D) = \frac {\mu_ {i} - \frac {1}{D}}{\mu_ {i}} \Delta t\tag{38}
$$

将式(10)、(38)代入式(35)，则：

$$
\begin{array}{l} \Delta e _ {i, \min} ^ {t} = (e _ {i, \min} ^ {t} - \beta_ {i}) \frac {g (D + \Delta D) - g (D)}{g (D + \Delta D)} = \\ \frac {k _ {i} \sum_ {\delta \in \Phi} \lambda_ {\delta i} ^ {t}}{(D \mu_ {i} - 1) [ (D + \Delta D) \mu_ {i} - 1 ]} \Delta D \approx \frac {k _ {i} \sum_ {\delta \in \Phi} \lambda_ {\delta i} ^ {t}}{(D \mu_ {i} - 1) ^ {2}} \Delta D \end{array}\tag{39}
$$

根据式(39)，可以得出与式(34)相同的结论，即$e _ { i , \mathrm { m i n } } ^ { t }$ 随着 D 的增加而减少，并且 $e _ { i , \mathrm { m i n } } ^ { t }$ 随着 D 的增加而减少的速率 $\Delta e _ { i , \mathrm { m i n } } ^ { t }$ 会逐渐减小。

3.2 IDCs 的负荷调节潜力关于延迟界限的灵敏度

$$
\beta_ {i} \leq \beta_ {i} + \left\{\vartheta_ {t} - \sum_ {j \in N, j \neq i} \left[ \alpha_ {j} \left(e _ {j, \min} ^ {t} - \beta_ {j} \right. \right. \right.
$$

$$
/ \alpha_ {i}
$$

对满足延迟约束下的IDC的最小功耗 $e _ { i , \mathrm { m i n } } ^ { t }$ 即式(18)进行求导，得到 $e _ { i , \mathrm { m i n } } ^ { t }$ 关于D的导数为

$$
\begin{array}{l} \frac {\partial}{\partial D} e _ {i, \min} ^ {t} = - \frac {k _ {i}}{\mu_ {i} - \frac {1}{D}} \sum_ {j \in N, j \neq i} \frac {e _ {j , \min} ^ {t} - \beta_ {j}}{k _ {j} D ^ {2}} - \frac {k _ {i}}{(\mu_ {i} D - 1) ^ {2}}. \\ \{\sum_ {\delta \in \Phi} L _ {\delta} ^ {t} - \sum_ {j \in N, j \neq i} [ \frac {\mu_ {j} - \frac {1}{D}}{k _ {j}} (e _ {j, \min} ^ {t} - \beta_ {j}) ] \} \end{array}\tag{40}
$$

根据式(40)，可以发现其导数恒为负值，且导数绝对值随D的增加而减小，其物理意义为：在数据负荷量、 $e _ { j , \mathrm { m i n } } ^ { t }$ 不变的情况下， $e _ { i , \mathrm { m i n } } ^ { t }$ 随着D的增加而减少，并且 $e _ { i , \mathrm { m i n } } ^ { t }$ 随着 D 的增加而减少的速率会逐渐减小。即 IDCs 的负荷调节潜力随着D 的增加而增加，并且随着D的增加而增加的速率会逐渐减小。这与独立数据中心的结论一致。

特殊的，当各 IDCs 的 $\mu _ { i } , ~ k _ { i }$ 相同，即 $\mu _ { i } = \mu \cdot$ $k _ { i } = k , ~ \forall i \in N$ 时：

当 $\beta _ { i } \le \mathcal { S } _ { t } / \alpha _ { i } + \sum _ { j \in N } \beta _ { j } - \sum _ { j \in N , j \ne i } e _ { j , \operatorname* { m i n } } ^ { t }$ 时 ， 有 ：

$$
\frac {\partial}{\partial D} e _ {i, \min} ^ {t} = - \frac {k}{(\mu D - 1) ^ {2}} \sum_ {\delta \in \Phi} L _ {\delta} ^ {t}\tag{41}
$$

此外，有：

$$
\sum_ {i \in N} e _ {i, \min} ^ {t} = \sum_ {i \in N} \beta_ {i} + \frac {k}{\mu - \frac {1}{D}} \sum_ {\delta \in \Phi} L _ {\delta} ^ {t}\tag{42}
$$

$$
\frac {\partial}{\partial D} \sum_ {i \in N} e _ {i, \min} ^ {t} = \frac {\partial}{\partial D} e _ {i, \min} ^ {t}, \quad \forall i\tag{43}
$$

根据式(41)，可以发现，各 IDCs的负荷调节潜力关于D的灵敏度是相同的。对比式(34)，可以发现，当位于不同地点的数据中心互联之后，数据中心的负荷调节潜力关于延迟界限D的灵敏度是独立状态下的 $\sum _ { \delta \in \phi } L _ { \delta } ^ { t } / \sum _ { \delta \in \phi } L _ { \delta i } ^ { t }$ 倍。

综上，对于独立的数据中心或者 IDCs，都有以下结论： $e _ { i , \mathrm { m i n } } ^ { t }$ 随着 D 的增加而减少，并且 $e _ { i , \mathrm { m i n } } ^ { t }$ 随着D的增加而减少的速率会逐渐减小。即其负荷调节潜力随着 D 的增加而增加，并且随着 D 的增加而增加的速率会逐渐减小。 $e _ { i , \mathrm { m i n } } ^ { t }$ 关于D的变化曲线示意图如图 4 所示。

![](images/53e1d16f4815d6bb003bb0b6dfc0d490a5eec91fe51af14ccf2a404ee1964e65.jpg)  
图4 满足延迟约束下的数据中心最小功耗关于延迟界限的变化曲线  
Fig. 4 The curve of the minimum power consumption of data centers to the delay bound under delay constraint

## 4 案例分析

基于 IEEE 30 系统，对其负荷情况进行修改，其中，3 个 IDCs 分别位于 3、7、21 节点，机组特性参数、IDCs 的参数见附录，延迟界限D100ms，时间槽长度为 1h。图 5、6 分别为典型日除 IDCs外的其他负荷的变化曲线、典型日的数据负荷变化曲线。数据负荷量的实时值与日前预测值一致。算例对 IDCs 参与电力系统经济调度的情形进行了单时段以及多场景下的多时段仿真分析，并分析了IDCs的负荷调节潜力关于延迟界限的灵敏度。

![](images/eae1476791a280b4f3a1c0baf2338f639611c18b6e5f153f9679bc63dcde5df0.jpg)  
图 5 典型日的负荷变化曲线  
Fig. 5 Typical daily load curve

![](images/1871366b640232f9896ecfb73ce3fd55393c2ce173d81326538edc1120e91a52.jpg)  
图6 典型日数据负荷变化曲线  
Fig. 6 Typical daily workload curve

## 4.1 单时段仿真结果分析

某小时内到达5个前端门户网站服务器的数据负荷速率分别是 $( 0 . 9 , 1 . 2 , 1 . 2 , 1 . 2 , 1 . 5 ) \times 1 0 ^ { 6 }$ 个/s。案例1为IDCs参与电力系统经济调度；案例2为IDCs不参与电力系统经济调度(假设分配优先级为 IDC3、IDC 2、IDC 1)。

案例 1、案例 2 下的电力系统运行成本分别为11002\$/hr、11167\$/hr。表 1 为不同案例下 IDCs 能耗及数据负荷分配(为便于计算，取 $\lambda _ { \delta i } ^ { t }$ 的步进值为30)对比。

表1 不同案例下IDCs 能耗及数据负荷分配对比  
Tab. 1 Power consumption and workload distribution of IDCs under different scenarios

<table><tr><td rowspan="2" colspan="2">参数</td><td colspan="3">案例1</td><td colspan="3">案例2</td></tr><tr><td>数据中心1</td><td>数据中心2</td><td>数据中心3</td><td>数据中心1</td><td>数据中心2</td><td>数据中心3</td></tr><tr><td colspan="2"> $e_{i}^{t}/MW$ </td><td>77.0</td><td>10.1</td><td>9.4</td><td>2</td><td>2</td><td>92.5</td></tr><tr><td colspan="2"> $m_{i}^{t}/个$ </td><td>249999</td><td>26875</td><td>23129</td><td>0</td><td>2</td><td>300000</td></tr><tr><td rowspan="5"> $λ_{δi}^{t}/(个/s)$ </td><td>前端门户1</td><td>600000</td><td>150000</td><td>150000</td><td>0</td><td>0</td><td>900000</td></tr><tr><td>前端门户2</td><td>900000</td><td>150000</td><td>150000</td><td>0</td><td>0</td><td>1200000</td></tr><tr><td>前端门户3</td><td>900000</td><td>150000</td><td>150000</td><td>0</td><td>0</td><td>1200000</td></tr><tr><td>前端门户4</td><td>1200000</td><td>0</td><td>0</td><td>0</td><td>30</td><td>1199970</td></tr><tr><td>前端门户5</td><td>1399950</td><td>87480</td><td>12570</td><td>0</td><td>0</td><td>1500000</td></tr><tr><td colspan="2"> $(\sum_{\delta \in\Phi}\lambda_{\delta i}^{t})/(个/s)$ </td><td>4999950</td><td>537480</td><td>462570</td><td>0</td><td>30</td><td>5999970</td></tr></table>

可以发现，在该小时内，数据负荷都得到了有效分配；案例 1 相对于案例 2，数据中心 1、数据中心2的功耗明显增加，数据中心3功耗明显减少，且数据中心 3 减少的功耗与数据中心 1、2 增加的功耗相等，并节省了电力系统运行成本 165\$/hr。

## 4.2 多时段仿真结果分析

为便于分析电力系统背景负荷、数据中心数据负荷情况分别对 IDCs 参与电力系统经济调度的经济效果的影响，以下在两种场景下进行仿真分析：1）数据负荷量恒定，除 IDCs 外的其他负荷按图 5等比例变化；2）数据负荷按图 6 等比例变化，除IDCs外的其他负荷恒定。

图 7、8 分别给出了 2 种场景下的电力系统运行成本和 IDCs 中的活跃服务器台数情况。可以发现，2 种场景下，IDCs参与电力系统经济调度后，均有：

## 1）电力系统运行成本均明显减少；

2）数据中心1 中的活跃服务器数量明显增加，数据中心 3中的活跃服务器数量明显减少，即大多数数据负荷被分配到数据中心 1 中处理。

![](images/eb68d9e71651d7a68135c6c5730d50c023e79ceeffdb5f1909989883b54447ae.jpg)  
(a) 场景 1

![](images/e07c7cdda891e759b34a8b60b0342e7ad418c406e4245a2c289cf14ce715e0d2.jpg)  
(b) 场景 2  
图7 不同场景下的电力系统运行成本对比

Fig. 7 Operation cost of power system under different scenarios  
![](images/a1f7152f971f5307c2ccab53b2442425451512ca36c4fb8740320fe42fb066bb.jpg)  
(a) 场景 1 数据中心 1

![](images/d114202e5ae440dab73b51d6541489f65f16e016415871e63bfe6ca9c8b5775a.jpg)

(b) 场景1数据中心 2  
![](images/905001e1d3d21bc92254f23f60fc135f31506e83206817ac0c250d86d617c84b.jpg)

(c) 场景1 数据中心3  
![](images/5cc50b2dce9b98b6f3de5cfc47fd5f4019ec64417f09bb2d3e820c2346db57b6.jpg)

(d) 场景2数据中心 1  
![](images/59a99c7e81437cc8a4da63cf02cfa9fdbaa09269d13a934df437e106143c6a22.jpg)

(e) 场景2 数据中心2  
![](images/de9cf97b952648c0096153f6665d604f66a02f9ec56c48d94fcbc6e6e53ad4f9.jpg)  
(f) 场景2 数据中心3  
图8 不同场景下的IDCs 中的活跃服务器台数对比  
Fig. 8 The number of active servers in IDCs under different scenarios

对比两种场景下的 IDCs 参与电力系统经济调度的经济效果和数据中心的数据负荷分配情况，可以发现：

1）IDCs 参与电力系统经济调度的经济效果与电网负荷水平有关。一般来说，电网负荷越重，IDCs参与电力系统经济调度的经济效果越显著，例如图 7(a)中的时间段 10:00—16:00、20:00—23:00。

2）IDCs 参与电力系统经济调度的经济效果与数据负荷量有关。数据负荷量越小，IDCs的最大可调节量越大，IDCs参与电力系统经济调度的经济效果越好，如图 7(b)中的时间段 02:00—08:00；数据负荷量越大，IDCs 的最大可调节量越小，IDCs 参与电力系统经济调度的经济效果越小，如图 7(b)中时间点 20:00，此时，各 IDCs中的活跃服务器数量变化量不大，如图 8(d)、(f)，数据中心 1(3)增加(减少)的活跃服务器数量仅占总量的 6%左右。

## 4.3 IDCs 的负荷调节潜力关于延迟界限的灵敏度分析

根据式(41)，3 个数据中心的负荷调节潜力关于延迟界限的灵敏度是一样的，本节以数据中心 1为例，分析其负荷调节潜力关于延迟界限的灵敏度。根据式(19)，有：

$$
\left\{ \begin{array}{l} e _ {1, \min} ^ {t} = \max \left\{2, \frac {1 8 0 0}{3 0 - \frac {1 0 0 0}{D}} + 6. 5 - e _ {2, \min} ^ {t} - e _ {3, \min} ^ {t} \right\} \\ 2 \leq e _ {1, \min} ^ {t} \leq 7 7 \\ 2 \leq e _ {2, \min} ^ {t} \leq 7 7 \\ 2. 5 \leq e _ {3, \min} ^ {t} \leq 9 2. 5 \end{array} \right.\tag{44}
$$

当 $2 \leq 1 8 0 0 / ( 3 0 - 1 / D ) + 6 . 5 - e _ { 2 , \mathrm { { m i n } } } ^ { t } - e _ { 3 , \mathrm { { m i n } } } ^ { t }$ 时，根据式(41)，有：

$$
\frac {\partial}{\partial D} e _ {1, \min} ^ {t} = - \frac {1 8 0 0 0 0 0}{(3 0 D - 1 0 0 0) ^ {2}}\tag{45}
$$

此外，根据式(42)、(43)，有：

$$
\sum_ {i \in N} e _ {i, \min} ^ {t} = \frac {1 8 0 0}{3 0 - \frac {1 0 0 0}{D}} + 6. 5\tag{46}
$$

$$
\frac {\partial}{\partial D} \sum_ {i \in N} e _ {i, \min} ^ {t} = - \frac {1 8 0 0 0 0 0}{(3 0 D - 1 0 0 0) ^ {2}}\tag{47}
$$

式中： $e _ { i } ^ { t }$ 的单位为 MW；D的单位为 ms。

根据式(44)、(45)，绘制 $e _ { 1 , \mathrm { m i n } } ^ { t }$ 关于延迟界限的变化曲线如图 9 所示，其中，取 $e _ { 2 , \mathrm { m i n } } ^ { t } = 7 7 , e _ { 3 , \mathrm { m i n } } ^ { t } =$ $\operatorname* { m i n } \left\{ 1 8 0 0 \div ( 3 0 - 1 0 0 0 / D ) + 6 . 5 - 2 - 7 7 , 9 2 . 5 \right\}$ 。根据式(46)、(47)，绘制 $\sum _ { i \in N } e _ { i , \operatorname* { m i n } } ^ { t }$ 关于延迟界限的变化曲线如图 10 所示。

![](images/9ca94ed3d86c0e462312ce895cdd73e79ccf29aeec806be2af7dd160aaf5c819.jpg)  
图9 满足延迟约束下的IDC 1最小功耗关于延迟界限的变化曲线及其负荷调节潜力关于延迟界限的灵敏度曲线  
Fig. 9 The curve of the minimum power consumption of IDC 1 to the delay bound under delay constraint and the sensitivity curve of its regulation potential to the delay bound

![](images/2d08978924be00c7f133e0147b104788095d8fea9650d7d3e3aa82a351c704dc.jpg)  
图10 满足延迟约束下的IDCs 最小总功耗关于延迟界限的变化曲线及其负荷调节潜力关于延迟界限的灵敏度曲线  
Fig. 10 The curve of the minimum power consumption of IDCs to the delay bound under delay constraint and the sensitivity curve of their regulation potential to the delay bound

根据图 9 可以发现，数据中心 1 的负荷调节潜力随着 D 的增加而增加，并且随着 D 的增加而增加的速率逐渐减小。且当D大于约 52ms之后，数据中心 1 的负荷调节潜力几乎不再增加，相应的，其关于延迟界限的灵敏度也几乎降为零。

根据图 10 可以发现，3 个 IDCs 的负荷调节潜力随着 D 的增加而增加，并且随着 D 的增加而增加的速率逐渐减小。且当D大于约 200ms之后，3个 IDCs的负荷调节潜力几乎不再增加，相对应的，其关于延迟界限的灵敏度也几乎降为零。

## 5 结论

IDCs 通过数据网络传递数据负荷可实现电力负荷的转移，区别于传统柔性负荷主要是在时间维度上调节负荷，IDCs 可在空间维度上进行负荷调节，可将其作为一种重要的需求响应资源纳入到电力系统运行中，以提高电力系统的综合运营效率。本文建立考虑 IDCs 用电负荷调节潜力的双层经济调度模型，相关理论分析和算例表明：

1）当 IDCs参与电力系统经济调度后，能够在满足延迟约束的同时，降低电力系统的全系统运行成本，提高系统的运行效率。

2）单位时间内到达的数据负荷量是决定 IDCs参与电网运行的负荷调节潜力的重要因素。单位时间内到达的数据负荷量越小，IDCs的负荷调节潜力越大。

3）IDCs的负荷调节潜力随着延迟界限D的增加而增加，并且随着D的增加而增加的速率会逐渐减小。

本文的研究仅是一个开始，未来还可进一步研究考虑含多种数据负荷类型(延迟敏感型数据负荷、延迟容忍型数据负荷)、多种能源提供方式(储能设备、自备发电机、自建新能源电厂等)的 IDCs参与电力系统经济调度的模型，以及研究设计允许分布于不同电力节点的 IDCs 联合投标的市场(调节市场、辅助服务市场等)机制，以充分利用其地理分布差异特性。

## 参考文献

[1] Koomey J G．Growth in data center electricity use 2005 to 2010[R]．New York：Analytical Press，2011

[2] 谷立静，周伏秋，孟辉．我国数据中心能耗及能效水平研究[J]．中国能源，2010，32(11)：42-45，29Gu Lijing，Zhou Fuqiu，Meng Hui．Research on energyconsumption and energy efficiency of data center in ourcountry[J]．Energy of China，2010，32(11)：42-45，29(inChinese)

[3] Wang Hao，Huang Jianwei，Lin Xiaojun，et al．Proactive demand response for data centers：a win-win solution[J] IEEE Transactions on Smart Grid，2016，7(3)：1584-1596

[4] 高赐威，李倩玉，李扬．基于 DLC 的空调负荷双层优化调度和控制策略[J]．中国电机工程学报，2014，34(10)：1546-1555Gao Ciwei，Li Qianyu，Li Yang．Bi-level optimal dispatchand control strategy for air-conditioning load based ondirect load control[J]．Proceedings of the CSEE，2014，34(10)：1546-1555(in Chinese)

[5] 周磊，李扬，高赐威．聚合空调负荷的温度调节方法改

进及控制策略[J]．中国电机工程学报，2014，34(31)：5579-5589Zhou Lei ， Li Yang ， Gao Ciwei ． Improvement oftemperature adjusting method for aggregatedair-conditioning loads and its control strategy[J]Proceedings of the CSEE，2014，34(31)：5579-5589(inChinese)

[6] 高赐威，张良杰，杨晓梅．中央空调负荷聚合及平抑风电出力波动研究[J]．中国电机工程学报，2017，37(11)：3184-3191，3373Gao Ciwei，Zhang Liangjie，Yang Xiaomei．Research onload aggregation of central air conditioning and itsparticipation in the operation of power system[J]Proceedings of the CSEE，2017，37(11)：3184-3191，3373(in Chinese)

[7] Song Meng，Gao Ciwei，Yan Huaguang，et al．Thermal battery modeling of inverter air conditioning for demand response[J]．IEEE Transactions on Smart Grid，2017，doi： 10．1109/TSG．2017．2689820

[8] 项顶，胡泽春，宋永华，等．通过电动汽车与电网互动减少弃风的商业模式与日前优化调度策略[J]．中国电机工程学报，2015，35(24)：6293-6303Xiang Ding，Hu Zechun，Song Yonghua，et al．Businessmodel and day-ahead dispatch strategy to reduce windpower curtailment through vehicle-to-grid[J]．Proceedingsof the CSEE，2015，35(24)：6293-6303(in Chinese)

[9] 孙辉，沈钟浩，周玮，等．电动汽车群响应的主动配电网阻塞调度研究[J]．中国电机工程学报，2017，37(19)：5549-5559，5832Sun Hui，Shen Zhonghao，Zhou Wei，et al．Congestiondispatch research of active distribution network withelectric vehicle group response[J]．Proceedings of theCSEE，2017，37(19)：5549-5559，5832(in Chinese)

[10] 黄敏丽，于艾清．基于改进布谷鸟算法的电动汽车换电站有序充电策略研究[J]．中国电机工程学报，2018，38(4)：1075-1083，1284Huang Minli，Yu Aiqing．Study on coordinated chargingstrategy for battery swapping station based on improvedcuckoo search algorithm[J]．Proceedings of the CSEE，2018，38(4)：1075-1083，1284(in Chinese)

[11] Qureshi A，Weber R，Balakrishnan H，et al．Cutting the electric bill for Internet-scale systems[J] ． ACM SIGCOMM Computer Communication Review，2009， 39(4)：123-134

[12] Rao Lei，Liu Xue，Xie Le，et al．Hedging against uncertainty：a tale of internet data center operations under smart grid environment[J]．IEEE Transactions on Smart Grid，2011，2(3)：555-563

[13] Rao Lei，Liu Xue，Xie Le，et al．Coordinated energy cost management of distributed internet data centers in smart grid[J]．IEEE Transactions on Smart Grid，2012，3(1)： 50-58

[14] Li Jie，Li Zuyi，Ren Kui，et al．Towards optimal electricdemand management for internet data centers[J]．IEEETransactions on Smart Grid，2012，3(1)：183-192

[15] Zhang Yanwei，Wang Yefu，Wang Xiaorui．Electricity bill capping for cloud-scale data centers that impact the power markets[C]//Proceedings of the 41st International Conference on Parallel Processing．Pittsburgh，PA，USA： IEEE，2012：440-449

[16] Wang Peijian，Rao Lei，Liu Xue，et al．D-Pro：dynamic data center operations with demand-responsive electricity prices in smart grid[J]．IEEE Transactions on Smart Grid， 2012，3(4)：1743-1754

[17] Ghamkhari M ， Mohsenian-Rad H ． Energy andperformance management of green data centers：a profitmaximization approach[J]．IEEE Transactions on SmartGrid，2013，4(2)：1017-1025

[18] Shao Huajie，Rao Lei，Wang Zhi，et al．Optimal Load Balancing and energy cost management for internet data centers in deregulated electricity markets[J] ． IEEE Transactions on Parallel and Distributed Systems，2014， 25(10)：2659-2669

[19] Yao Jianguo，Liu Xue，Zhang Chen．Predictive electricity cost minimization through energy buffering in data centers[J]．IEEE Transactions on Smart Grid，2014，5(1)： 230-238

[20] Guo Yuanxiong，Gong Yanmin，Fang Yuguang，et al Energy and Network Aware Workload Management for Sustainable Data Centers with Thermal Storage[J]．IEEE Transactions on Parallel and Distributed Systems，2014， 25(8)：2030-2042

[21] Yu Liang，Jiang Tao，Cao Yang，et al．Risk-constrained Operation for Internet Data Centers in Deregulated Electricity Markets[J]．IEEE Transactions on Parallel and Distributed Systems，2014，25(5)：1306-1316

[22] Rahman A ， Liu Xue ， Kong Fanxin ． A survey ongeographic load balancing based data center powermanagement in the smart grid environment[J]． IEEECommunications Surveys & Tutorials，2014，16(1)：214-233

[23] Kiani A，Ansari N．A fundamental tradeoff between total and brown power consumption in geographically dispersed data centers[J]．IEEE Communications Letters， 2016，20(10)：1955-1958

[24] Yu Liang，Jiang Tao，Zou Yulong，et al．Joint energy

management strategy for geo-distributed data centers and electric vehicles in smart grid environment[J] ． IEEE Transactions on Smart Grid，2016，7(5)：2378-2392

[25] Yu Liang，Jiang Tao，Zou Yulong．Price-sensitivity aware load balancing for geographically distributed internet data centers in smart grid environment[J]．IEEE Transactions on Cloud Computing，2016，doi：10．1109/TCC．2016 2564406

[26] Yu Liang，Jiang Tao，Zou Yulong．Distributed online energy management for data centers and electric vehicles in smart grid[J]．IEEE Internet of Things Journal，2016， 3(6)：1373-1384

[27] Ghamkhari M，Wierman A，Mohsenian-Rad H．Energyportfolio optimization of data centers[J] ． IEEETransactions on Smart Grid，2017，8(4)：1898-1910

[28] Tripathi R，Vignesh S，Tamarapalli V．Optimizing greenenergy ， cost ， and availability in distributed datacenters[J]．IEEE Communications Letters，2017，21(3)：500-503

[29] Toosi A N，Qu Chenhao，de Assunção M D，et al Renewable-aware geographical load balancing of web applications for sustainable data centers[J]．Journal of Network and Computer Applications，2017，83：155-168

[30] Tripathi R，Vignesh S，Tamarapalli V．Optimizing greenenergy ， cost ， and availability in distributed datacenters[J]．IEEE Communications Letters，2017，21(3)：500-503

[31] Kiani A，Ansari N．Profit maximization for geographically dispersed green data centers[J]．IEEE Transactions on Smart Grid，2018，9(2)：703-711

[32] Li Jie，Qi Wenbo．Toward optimal operation of internetdata center microgrid[J]．IEEE Transactions on SmartGrid，2018，9(2)：971-979

[33] Yu Liang，Jiang Tao，Zou Yulong．Distributed real-time energy management in data center microgrids[J]．IEEE Transactions on Smart Grid，2018，9(4)：3748-3762

[34] Wang Yanzhi ， Lin Xue ， Pedram M ． A stackelberggame-based optimization framework of the smart gridwith distributed PV power generations and datacenters[J]．IEEE Transactions on Energy Conversion，2014，29(4)：978-987

[35] Tran N H ， Tran D H ， Ren Shaolei ， et al ． Howgeo-distributed data centers do demand response ： agame-theoretic approach[J]．IEEE Transactions on SmartGrid，2016，7(2)：937-947

[36] Chen Zhi，Wu Lei，Li Zuyi．Electric demand response management for distributed large-scale internet data centers[J]．IEEE Transactions on Smart Grid，2014，5(2)：

651-661

[37] Li Sen，Brocanelli M，Zhang Wei，et al．Integrated power management of data centers and electric vehicles for energy and regulation market participation[J] ． IEEE Transactions on Smart Grid，2014，5(5)：2283-2294

[38] Li Jie，Bao Zhen，Li Zuyi．Modeling demand response capability by internet data centers processing batch computing jobs[J]．IEEE Transactions on Smart Grid， 2015，6(2)：737-747

[39] Bajracharyay L，Awasthi S，Chalise S，et al．Economic analysis of a data center virtual power plant participating in demand response[C]//Proceedings of 2016 IEEE Power and Energy Society General Meeting．Boston，MA，USA： IEEE，2016：1-5

[40] Zhang Shan，Sun Xiaoshan，Liu Hengchang．Combining data centers with electric vehicle battery swapping stations for grid regulation[C]//Proceedings of the 2nd International Conference on Intelligent Green Building and Smart Grid．Prague，Czech Republic：IEEE，2016： 1-6

[41] Basmadjian R，Botero J F，Giuliani G，et al．Making data centers fit for demand response：introducing GreenSDA and GreenSLA contracts[J]．IEEE Transactions on Smart Grid，2018，9(4)：3453-3464

[42] 陆传赉．排队论[M]．2 版．北京：北京邮电大学出版社，2009Lu Chuanlai．Queuing theory[M]．2nd ed．Beijing：BeijingUniversity of Posts and Telecommunications Press ，2009(in Chinese)

## 附录 A

发电机组参数如表 A1 所示，数据中心参数如表 A2所示。

表 A1 发电机组参数  
Tab. A1 The parameters of generators

<table><tr><td>机组序号</td><td> $P_{\text{max}}$ </td><td> $P_{\text{min}}$ </td><td> $P^{\text{D}}$ </td><td> $P^{\text{U}}$ </td></tr><tr><td>1</td><td>360.2</td><td>0</td><td>20</td><td>20</td></tr><tr><td>2</td><td>140.0</td><td>0</td><td>20</td><td>20</td></tr><tr><td>5</td><td>100.0</td><td>0</td><td>20</td><td>20</td></tr><tr><td>8</td><td>100.0</td><td>0</td><td>20</td><td>20</td></tr><tr><td>11</td><td>100.0</td><td>0</td><td>20</td><td>20</td></tr><tr><td>13</td><td>100.0</td><td>0</td><td>20</td><td>20</td></tr></table>

表A2 数据中心参数

Tab. A2 The parameters of data centers

<table><tr><td>参数</td><td>数据中心1</td><td>数据中心2</td><td>数据中心3</td></tr><tr><td> $M_i$ /个</td><td>250000</td><td>250000</td><td>300000</td></tr><tr><td> $k_i$ /(W/个)</td><td>300</td><td>300</td><td>300</td></tr><tr><td> $β_i$ /MW</td><td>2.0</td><td>2.0</td><td>2.5</td></tr><tr><td> $μ_i$ /(个/s)</td><td>30</td><td>30</td><td>30</td></tr><tr><td>D/ms</td><td>100</td><td>100</td><td>100</td></tr></table>

![](images/81c9588b7407a78ee6809ff3c6846086fbb56b7884cb609e8e9ef9eacff9274a.jpg)  
陈敏

收稿日期：2018-03-16。

作者简介：

陈敏(1993)，女，博士研究生，主要从事电力需求侧管理、电力市场方面的研究工作，230169508@seu.edu.cn；

高赐威(1977)，男，博士，教授，研究方向为电力市场、电力需求侧管理、电力规划等，ciwei.gao@seu.edu.cn；

陈宋宋(1987)，男，高级工程师，研究方向为电力需求侧管理等；

李德智(1982)，男，高级经济师，研究方向为电力需求侧管理等；

刘强(1974)，男，高级工程师，研究方向为智能电网等。

(责任编辑 邱丽萍)

# Bi-level Economic Dispatch Modeling Considering the Load Regulation Potential of Internet Data Centers

Chen Min<sup>1</sup>, Gao Ciwei<sup>1</sup>, Chen Songsong<sup>2</sup>, Li Dezhi<sup>2</sup>, Qiang Liu<sup>3</sup>

(1. Southeast University; 2. China Electric Power Research Institute)

KEY WORDS: internet data centers; regulation potential; bi-level economic dispatch; delay bound; sensitivity analysis

With the rapid development of internet technology, the scale and quantity of the data centers is expanding rapidly, and the data centers have become a heavy load. In order to make use of the geographical distribution of the Internet data centers (IDCs) which can transfer power load by transferring data load through data network, this paper establishes the encapsulated power consumption model of the IDCs and analyses their load regulation potential. On this basis, a bi-level economic dispatch model considering the load regulation potential of IDCs is proposed as follows:

Upper layer model:

$$
\left\{ \begin{array}{l l} \min & C = \sum_ {t \in \mathrm{T}} \sum_ {I \in \Pi} F (P _ {\mathrm{G}, I} ^ {t}) \Delta t \\ \text { s.t. } & P _ {\mathrm{G}, I} ^ {t} = (P _ {\mathrm{B}, I} ^ {t} + \eta_ {I} e _ {i} ^ {t}) + V _ {I} ^ {t} \sum_ {J \in \Pi} V _ {J} ^ {t} (G _ {I J} \cos \theta_ {I J} ^ {t} + B _ {I J} \sin \theta_ {I J} ^ {t}) \\ & \sum_ {i \in N} [ \alpha_ {i} (e _ {i} ^ {t} - \beta_ {i}) ] \geq \vartheta_ {t}, \quad \beta_ {i} \leq e _ {i} ^ {t} \leq \xi_ {i} \\ & V _ {I, \min} \leq V _ {I} ^ {t} \leq V _ {I, \max} \\ & P _ {\mathrm{G}, I, \min} \leq P _ {\mathrm{G}, I} ^ {t} \leq P _ {\mathrm{G}, I, \max} \\ & - P _ {\mathrm{G}, I} ^ {\mathrm{D}} \leq P _ {\mathrm{G}, I} ^ {t} - P _ {\mathrm{G}, I} ^ {t - 1} \leq P _ {\mathrm{G}, I} ^ {\mathrm{U}} \\ & | P _ {I J} ^ {t} | \leq P _ {I J, \max} \end{array} \right.\tag{1}
$$

Lower layer model:

$$
\left[ \min \omega_ {1} (k _ {i} m _ {i} ^ {t ^ {\prime}} + \beta_ {i} - e _ {i} ^ {t}) ^ {2} + \omega_ {2} \sum_ {i \in N} (\frac {1}{\mu_ {i} - \frac {\sum_ {\delta \in \Phi} \lambda_ {\delta i} ^ {t ^ {\prime}}}{m _ {i} ^ {t ^ {\prime}}}} \sum_ {\delta \in \Phi} \lambda_ {\delta i} ^ {t ^ {\prime}}) \right.
$$

$$
\left\{ \begin{array}{l l} \text {s.t.} & m _ {i} ^ {t ^ {\prime}} = 0, 1, \dots , M _ {i}, \quad \forall i, t \\ & m _ {i} ^ {t ^ {\prime}} \geq \frac {1}{\mu_ {i} - \frac {1}{D}} \sum_ {\delta \in \Phi} \lambda_ {\delta i} ^ {t ^ {\prime}}, \quad \forall i, t \\ & L _ {\delta} ^ {t ^ {\prime}} = \sum_ {i \in N} \lambda_ {\delta i} ^ {t ^ {\prime}}, \quad \lambda_ {\delta i} ^ {t ^ {\prime}} = 0, 1, \dots , L _ {\delta} ^ {t ^ {\prime}}, \forall i, \delta , t \end{array} \right.\tag{2}
$$

In upper layer model, the scheduled IDCs power demand is considered as an optimization variable and encapsulated power consumption constraints of IDCs are considered to satisfy the delay bound for processing data load in IDCs. In lower layer model, the scheduled data load and active servers in IDCs is considered as optimization variables based on the scheduled IDCs power demand in upper layer model.

The simulation study shows that, the economic dispatch of IDCs can reduce the operation cost of the power system, which can be seen in Fig. 1. Furthermore, the regulation potential of IDCs increases with the increase of the delay bound for processing data load, and the sensitivity of regulation potential to delay bound decreases with the increase of the delay bound, which can be seen in Fig. 2.

![](images/05b5643f9dc31cf9ac1f2106c9732350f8089ae473ae98cf311981d3192b6e5d.jpg)

Fig. 1 Operation costs of power system  
![](images/7d77d93b045fdba2fac6f24a6aca92498aa8698f060d533ff8522bac342fd5dd.jpg)  
Fig. 2 The curve of the minimum power consumption of IDC 1 to the delay bound under delay constraint and the sensitivity curve of its regulation potential to the delay bound