文章编号：1000-3673（2024）11-4417-10

中图分类号：TM 721

文献标志码：A

学科代码：470·40

# 激发多元灵活性的数据中心协同优化运行方法

周世博 <sup>1</sup>，周明 <sup>1</sup>，孙黎滢 <sup>2</sup>，孙轶恺 <sup>2</sup>，王帅 <sup>3</sup>，武昭原 <sup>1</sup>

（1．华北电力大学电气与电子工程学院，北京市 昌平区 102206；

2．国网浙江省电力公司经济技术研究院，浙江省 杭州市 310008；

3．可再生能源并网全国重点实验室(中国电力科学研究院有限公司)，北京市 海淀区 100192）

Optimal Synergistic Operation Method for Data Center by Activating Multiple Flexibilities ZHOU Shibo<sup>1</sup>, ZHOU Ming<sup>1</sup>, SUN Liying<sup>2</sup>, SUN Yikai<sup>2</sup>, WANG Shuai<sup>3</sup>, WU Zhaoyuan

(1. School of Electrical and Electronic Engineering, North China Electric Power University,

Changping District, Beijing 102206, China;

2. State Grid Zhejiang Electric Power Economy and Technology Research Institute, Hangzhou 310008, Zhejiang Province, China; 3. National Key Laboratory of Renewable Energy Grid Integration (China Electric Power Research Institute), Haidian District, Beijing 100192, China)

<sub>1</sub>ABSTRACT: The '3060' targets for carbon peak and carbon neutrality have hastened the development of a new power system with a high proportion of new energy generation, and the integration of large-scale intermittent new energy sources into the grid has necessitated enhanced standards for flexible system operation. The rapidly developing data center has become a new resource to enhance the flexibility of the power system. A flexible operation model for the auxiliary equipment is established, as well as spatiotemporal flexibility in processing workloads across multiple data centers to exploit the flexibility of power consumption. A bi-level optimization model for the coordination between data centers and the power system is also developed. The upper level measures the influence of the data center's involvement in the electricity market, while the lower level makes decisions on the data center’s power consumption after price steering. The enhanced case analysis of the IEEE-30 nodes containing three data centers indicates that the suggested approach can facilitate new energy trading between data centers and the power system. This can effectively reduce the cost of electricity for the data centers and improve the regional new energy accommodation compared to existing researches. The operation flexibility of auxiliary equipment reduces costs by 11.78%, increases regional new energy consumption by 8.11%, and decreases power system carbon emissions by 2.42%.

KEY WORDS: data center; multiple flexibility; bi-level model; coordinated optimization

摘要：“双碳”目标加快了以新能源发电为主体的新型电力系统建设，大规模波动性新能源并网对系统灵活运行提出了更高的要求。而快速发展的大规模数据中心已成为电力系统灵活智能运行的新型资源。为此，在建模多数据中心负载处理时空灵活性的基础上，建立其制冷和储能辅助设备的灵活运行模型，以激发数据中心用能的多元灵活性；进而建立数据中心与电力系统协同优化双层模型，即上层模拟数据中心参与电力市场出清对节点电价的作用，下层给出电价引导后的数据中心用电行为决策；含3个数据中心的IEEE-30 节点改进算例分析表明，相较于已有方法，所提优化运行策略能促进数据中心与电力系统的新能源交易，有效降低数据中心用电成本并提高区域新能源消纳水平。其中辅助设备运行灵活性能降低成本达 11.78%，进一步提升区域新能源消纳水平达8.11%，减少电力系统碳排放达2.42%。

关键词：数据中心；多元灵活性；双层模型；协同优化DOI：10.13335/j.1000-3673.pst.2023.1872

## 0 引言

“双碳”目标加快了我国能源转型和新型电力系统的建设，同时也对新型电力系统灵活智能运行提出了更高要求<sup>[1]</sup>。快速发展的信息化和云计算技术，为我国电力行业智能化发展注入活力<sup>[2]</sup>。而作为云计算技术的核心载体，数据中心一方面消耗大量电能支撑整个算力系统的正常运行(2022 年数据中心用电量占全社会用电量的 2.71%<sup>[3]</sup>)；另一方面其计算负载具有较大的时空可调度特性，使其可作为一种灵活性资源改善电力系统运行的灵活性<sup>[4-5]</sup>。

因此，挖掘数据中心的用能灵活性，探索数据中心与电力系统协同优化运行策略具有重要工程应用价值。

由于数据中心内部用电负荷与计算负载处理量呈正相关性，部分计算负载可在时间上推迟和空间上转移，计算负载的这种时空转移等价为相应的用电负荷在不同时段和不同区域之间实现灵活调度，即这种用能灵活性从传统的“时间”平移扩展为“时-空”双维度迁移，使其成为一种潜力巨大的灵活性资源参与系统运行<sup>[6]</sup>。对于消耗大量电能的数据中心而言，该特性可能使数据中心从电价的被动接受者转变为电价的主动利用者，积极利用不同区域市场电价差异，减少自身运营成本；对电力系统而言，激发高耗能数据中心灵活用电的潜力，能够解决区域新能源消纳困难问题，促进我国区域电力供需发展均衡<sup>[7]</sup>。因此，准确量化数据中心用能灵活性价值，设计合理的数据中心与电力系统协同策略是实现数据中心和电力系统双赢的关键。

准确刻画数据中心用电灵活性是发挥协同效应的关键。现有数据中心用电建模主要分为 3类：一是基于 IT 设备工效的建模方式<sup>[8-10]</sup>；二是基于计算负载处理影响因素的建模方式<sup>[11-14]</sup>；三是基于计算负载调度手段的建模方式，该方式主要是在能耗建模的基础上，加入计算机领域的负载均衡<sup>[15-16]</sup>、资源分配<sup>[17]</sup>等算法，增强计算负载调度系统对数据中心用能的实时感知能力。设计合理的算力-电力激励机制，是发挥协同效应的另一关键。数据中心可在价格信号的引导下进行用电负荷的时空转移，且数据中心响应能力能达到电力系统调频的秒级、分钟级<sup>[18]</sup>，移峰填谷的小时级<sup>[19]</sup>，甚至能参与日前机组组合<sup>[20]</sup>。文献[21]将计算负载从计算资源紧张时段转移到富裕时段，这种调节方式既保障了数据中心安全稳定运行，又可以实现用电负荷移峰填谷，缓解用电负荷尖峰时段的用电紧张问题。还有研究数据中心空间灵活性以解决系统输电阻塞成本高昂以及输电线路容量限制等问题<sup>[22]</sup>。但这些考虑数据中心与电力系统协同研究，多集中于挖掘计算负载灵活调度潜力，较少进一步挖掘数据中心辅助设备的灵活调节潜力，对数据中心用能灵活性挖掘不足。此外，现有研究多将数据中心作为电价的被动接受者，未考察数据中心用电行为对电价的作用，未能充分激发数据中心用能灵活性在电力市场中的经济价值。

为此，本文梳理了数据中心用能灵活性的组成和特点，着重挖掘数据中心制冷设备和储能 2 类辅助设备的用能灵活性，建立数据中心在时间、空间及辅助设备用能灵活性的表征模型；进而建立数据中心与电力系统协同运行的双层优化模型，量化数据中心多元灵活性的协同运行成本和绿色环境价值。本文的主要创新如下：

1）综合考虑算力用电和制冷用能，建立了反映数据中心负载处理灵活性和辅助设备运行灵活性的功率模型。在常规计算负载时空灵活性建模的基础上，着重建立了 2类辅助设备，即制冷设备与计算负载的协同运行、储能参与电力系统灵活调节的用能模型，挖掘辅助设备灵活运行潜力，为协同优化提供更大的可调空间。

2）将数据中心建模为一个电价的“maker”，建立多数据中心-电力系统协同运行的双层优化模型，实现算力-电力协同调度，并给出数据中心多元灵活性的成本价值量化方法，还能分析对电力系统新能源消纳和碳减排的效果。

## 1 数据中心用能多元灵活性建模

数据中心作为一种新兴的灵活性资源，其灵活性是指自身用电负荷的跨区域、跨时域、多能耦合的调节特性<sup>[23-24]</sup>。根据自身计算需求的延迟容忍度及内部辅助设备的运行特征，数据中心灵活性可分为负载处理灵活性和运行方式灵活性。

## 1）负载处理灵活性。

数据中心的核心设备是 IT 设备，其主要负责对信息网络中的计算任务进行数据计算。部分计算负载具备时间延迟和空间转移的特点，即数据中心的负载处理灵活性。数据中心通过计算负载在处理时间和处理空间位置上的改变，完成用电负荷时空维度上的调度，使其作为一种高灵活性资源参与电力系统协同运行<sup>[25]</sup>。借助于时间上的可延迟特性，数据中心可以有效缓解用电高峰时段电力系统供电压力，提高电力系统的灵活运行能力<sup>[26]</sup>。而数据中心用电负荷的空间转移是通过通信网络实现，摆脱了对电力传输线路的依赖，可有效减轻电网阻塞，相当于提高了电网的运载能力<sup>[27]</sup>。此外，计算负载在进行跨区域处理时受到网络带宽、数据丢失、通信设备能耗等多方面因素影响较大。一般多数据中心之间的负载交换由骨干光网络所支撑，其能耗主要来自核心交换设备<sup>[28]</sup>。因此，在进行计算负载空间转移时，所带来的额外成本不可忽视。

## 2）运行方式灵活性。

在数据中心正常运行过程中，IT 设备能耗仅占总能耗的 40%\~50%，其余部分由制冷设备、保证可靠运行的储能等辅助设备消耗，挖掘这些辅助设备的用能灵活性，优化其运行方式同样能发挥很大的灵活性潜力，即数据中心的运行方式灵活性。而且对辅助设备的运行方式进行灵活调节相较于 IT设备负载处理灵活性更具可行性和优势，因为可以很大程度上避免因计算负载的调度所造成的服务质量下降。

1）制冷系统：在数据中心正常运行过程中，核心 IT 设备消耗大量电能，排放大量余热，导致数据中心内部温度升高，制约服务器的高效运行。考虑到数据中心内部温度变化存在迟滞效应及大的热惯性效应，可以探究数据中心释放余热与制冷过程的耦合关系，以空气为传热介质，合理调整制冷资源分配，实现数据中心动态热平衡<sup>[29]</sup>，保证服务器在可接受温度范围内正常工作。

2）储能设备：数据中心高可靠性需要配备大容量的储能设备，以防电力系统发生故障时作为备用电源投入工作为数据中心供电，保障数据中心内部设备的不间断供电。事实上电力系统供电可靠性本身很高，数据中心内部的储能设备大多处于闲置状态，造成资源的浪费。若能将这部分闲置的资源利用起来，在保证数据中心可靠运行的前提下，为其制定合理的充放电调度策略，协助电力系统灵活运行，相当于提高了数据中心运行灵活性，发挥数据中心与电力系统的高效协同作用。

此外，辅助设备作为 IT 设备的可靠性支撑，其运行方式与计算负载的调度情况联系紧密。某时刻、某节点数据中心的负载处理情况将影响制冷资源的合理分配和储能的充放电状态的改变，即负载灵活性发挥作用时，也影响运行方式灵活性，反之亦然。即数据中心 2 种灵活性不是彼此独立，而是相互耦合的，因此，本文将其统称为“多元灵活性”。

综上，数据中心通过多元灵活性可实现自身用电负荷的精准调控，同时也为电力系统提供了一种高效优质的用电负荷侧灵活性资源。因此，探索数据中心与电力系统协同优化运行的潜力与价值尤为重要。图 1所示为地理分散的多数据中心灵活运行框架示意图。图中：不同地区的多个数据中心在云服务商构建的合作框架下，利用自身多元灵活特性参与电力系统运行，实现自身用电负荷的时空调度，优化自身运行成本的同时，提高电力系统运行灵活性。

![](images/fde070081cb9b567dd0645f3558923855edd8650aafc62067627a20f4d6eb70d.jpg)  
图1 不同地区多数据中心灵活运行框架  
Fig. 1 Framework for flexible operation of geo-distributed IDCs

## 2 数据中心-电力系统协同优化双层模型

由于数据中心用电负荷占比大且不断提升，其用电行为的改变可能影响所在区域的节点边际电价(locational marginal price，LMP)，而 LMP 的改变又进一步引导数据中心用电行为的优化。因此，本文建立发挥多元灵活性的数据中心-电力系统协同优化双层模型，上层模型为市场出清模型，形成市场价格信号；下层模型为数据中心用电行为决策，根据自身设备用能灵活特性和上层传递的电价信号优化数据中心用电行为，并将优化后的各数据中心用电负荷反馈给上层模型。

## 2.1 上层模型

上层模型考虑初始数据中心用电功率，以系统总运行成本最小为目标进行市场出清，形成节点边际电价，并传递给数据中心引导其自身用电行为决策。

## 1）目标函数。

上层模型的目标函数包含 2部分：火电机组运行成本 <sup>th</sup> C 和考虑新能源弃电惩罚成本 <sup>curt</sup> C 。

$$
\min C = C ^ {\text { th }} + C ^ {\text { curt }}\tag{1}
$$

$$
C ^ {\text { th }} = \sum_ {t \in T} \sum_ {k \in N ^ {K}} a _ {k} (P _ {k, t} ^ {\text { th }}) ^ {2} + b _ {k} P _ {k, t} ^ {\text { th }} + c _ {k}\tag{2}
$$

$$
C ^ {\text { curt }} = \sum_ {t \in T} \sum_ {m \in N ^ {M}} \xi^ {\text { curt }} P _ {m, t} ^ {\text { curt }}\tag{3}
$$

式(2)表示火电机组发电成本；式(3)表示新能源弃电成本。

## 2）约束条件。

上层模型的约束条件包括节点功率平衡约束、机组爬坡约束、机组出力约束、线路潮流约束和新能源出力约束等。节点功率平衡约束如式(4)所示，其余约束参见文献[30]。

## 1）节点功率平衡约束(以节点x 为例)。

式(4)为包含数据中心用电需求的节点功率平衡表达式。

$$
\begin{array}{l} \sum_ {k \in \Omega_ {x} ^ {K}} P _ {k, t} ^ {\text {th}} + \sum_ {m \in \Omega_ {x} ^ {M}} P _ {m, t} ^ {\text {re}} - \sum_ {x \in \Omega_ {x}} P _ {x y, t} ^ {\text {l}} = \\ \sum_ {i \in \Omega_ {x} ^ {I}} P _ {i, t} ^ {\text {flex}} + D _ {t}: [ \gamma_ {i, t} ] \end{array}\tag{4}
$$

式中： $\phi _ { x } ^ { \mathrm { k } }$ , $\phi _ { x } ^ { \mathrm { { M } } }$ , $\phi _ { x } ^ { \mathrm { I } }$ 和 $\phi _ { x }$ 分别为与节点 x 相连的火电机组集合、新能源机组集合、数据中心集合以及节点集合； $P _ { k , t } ^ { \mathrm { t h } }$ 为火电机组 k在 t时刻的出力； $P _ { m , t } ^ { \mathrm { r e } }$ 为新能源机组 m 在 t 时刻的实际出力； $P _ { x y , t } ^ { 1 }$ 为 t 时段节点x流向节点 的线路潮流； $D _ { t }$ 为 t时段节点x的常规用电负荷(非数据中心用电负荷)； $\gamma _ { i , t }$ 表示数据中心 i 所在节点 t 时刻的节点边际电价，是约束式(4)的对偶变量。

## 2.2 下层模型

下层模型从云服务商的角度建立数据中心运行成本模型，以多数据中心运行成本最小化为目标，得到成本最优情况下的各数据中心计算负载处理策略和用电负荷大小。

## 1）目标函数。

目标函数包含 2 部分：数据中心运行用电成本<sup>op</sup> C 和计算负载迁移成本 $C ^ { \mathrm { t r a n s } }$ 。具体模型如下：

$$
\min C = C ^ {\mathrm{op}} + C ^ {\mathrm{trans}}\tag{5}
$$

$$
C ^ {\mathrm{op}} = \sum_ {t \in T} \sum_ {i \in N ^ {I}} P _ {i, t} ^ {\text {flex}} \gamma_ {i, t}\tag{6}
$$

$$
C ^ {\text { trans }} = \gamma_ {i, t} \left\{\sum_ {i \in N ^ {I}} p _ {\text { dyna }} [ | \lambda_ {i, t} ^ {\text { flex }} - \lambda_ {i, t} ^ {\text { org }} | + \right.
$$

$$
\left. \left| \omega_ {i, t} ^ {\text {flex}} - \varpi_ {i, t} ^ {\text {org}} \right\rvert \right] + P _ {\text {base}} \}\tag{7}
$$

式(6)表示多数据中心运行用电成本，数据中心i 所在节点的边际电价来源于上层市场出清模型；式(7)表示多数据中心利用光网络迁移计算负载时的传输成本<sup>[28]</sup>。

## 2）约束条件。

下层模型的约束条件包括数据中心计算负载约束、制冷系统约束、储能设备约束以及用电功率约束。

## ①计算负载约束。

由于数据中心计算负载具有时空灵活可调特性，可以将数据中心待处理的计算负载根据自身延迟敏感性转移到电价较低的节点或时段进行处理，从而实现自身运行成本最小。数据中心灵活调度前后计算负载的约束关系详见附录式(A1)—(A9)。

## ②数据中心制冷系统约束。

由于热力系统具有较长的时间常数，结合热惯性效应可以灵活调节制冷设备出力功率，实现数据中心制冷用电负荷调节，达到热满意度和节能的平衡。数据中心中央空调调节系统的约束关系详见附录式(A10)—(A16)。

## ③数据中心储能设备约束。

本文拟调动数据中心配备的大量储能设备参与电力系统灵活运行，目前数据中心多采用锂离子动力电池作为储能设施。满足数据中心可靠运行的储能工作约束关系详见附录式(A17)—(A21)。

## ④数据中心用电功率约束。

数据中心用电总功率主要由计算负载用电功率和制冷系统用电功率所组成，但仍有一小部分，如照明设备、监控设备用电功率等不具有灵活调节能力的刚性用电负荷，本文为简化计算，数据中心总用电负荷不考虑这部分固定用电负荷。即数据中心用电功率表达如下：

$$
P _ {i, t} ^ {\text { flex }} = P _ {i, t} ^ {\text { wor }} + P _ {i, t} ^ {\text { col }} + P _ {i, t} ^ {\text { cha }} - P _ {i, t} ^ {\text { dis }}\tag{8}
$$

式中： $P _ { i , t } ^ { \mathrm { w o r } }$ 表示数据中心 i 在时段 t 内计算负载的用电功率； $P _ { i , t } ^ { \mathrm { c o l } }$ 表示数据中心 在时段 t内制冷系统的用电功率； $P _ { i , t } ^ { \mathrm { c h a } }$ $P _ { i , t } ^ { \mathrm { d i s } }$ 表示数据中心 i 内储能在时段 t的充电、放电功率。

综上，目标函数式(1)和式(5)以及约束式(A1)—(A21)、式(4)和式(8)分别构成的上层、下层优化模型，即考虑数据中心多元灵活性的协同优化双层模型。优化变量包括上层模型中的火电机组运行状态、出力和节点边际电价以及下层模型中的负载处理决策、辅助设备运行状态。此外，针对模型中的非线性量，式(7)中的绝对值，利用 0-1 变量转变为线性约束进行求解。由此可将上述模型转化为混合整数线性规划模型，具体求解过程如 2.3 节所示。

## 2.3 模型的求解

随着电力市场的发展，电力系统可以通过市场手段挖掘数据中心这种新型需求侧灵活性资源的用电负荷调节能力，引导数据中心参与电网的运行决策中，充分实现其电量价值。与此同时，市场价格或激励信息将改变数据中心运行策略，通过改变自身用电负荷曲线使其更贴近于电网的期望时序用电负荷曲线<sup>[31]</sup>，不再只通过追求更低的能耗来优化高额的用电成本。因此电力市场环境下的数据中心优化运营是一个涉及多元主体的博弈互动过程。而以往研究多考虑电网直接控制数据中心用电负荷，缺乏对两者互动模式的探讨与建模。本文提出的双层迭代模型，通过决策变量(节点电价/用电需求)的交互，不仅考虑了数据中心在电力市场中的交易行为对市场电价的影响，还充分挖掘了数据中心用电负荷灵活性对电网运行决策的潜在优势。算法求解流程详见附录 C 所示。

## 3 算例分析

## 3.1 基础参数

网络拓扑结构选取 IEEE-30 节点<sup>[32]</sup>，具体如附录 D所示，其中节点 4 配置一个风力电站、一个光伏电站和一个数据中心，节点 16 配置一个水电站和一个数据中心，节点 22 配置一个风力电站、一个光伏电站和一个数据中心，风电和光伏出力的预测值选取中国西北和华北某新能源场站实际数据，水电出力的预测值则选取中国西南某水电厂实际数据，数据中心基础参数来源于文献[13,28,32-33]，具体参数详见附录 D 所示。此外，随着数字化时代的快速发展，数据中心用电负荷快速增长的同时，也呈现分布不均匀现象，部分区域数据中心用电负荷渗透率达到 40%<sup>[34]</sup>，本文中数据中心用电负荷约占总用电负荷的 15%。本文建立的双层决策模型在MATLAB R2018a 中使用 YALMIP 优化工具箱并调用 CPLEX求解器进行迭代求解。

为验证本文所提模型的有效性，设计了 3 个对比场景：

1）S1(基准场景)，数据中心不具备灵活调节能力，即全部用电负荷视为刚性用电负荷，不可调节。

2）S2(传统场景)，数据中心仅具备 IT 设备用能的时空灵活调节能力，辅助设备能耗不可调节，以电源使用效率(power usage effectiveness，PUE)表征。

3）S3(验证场景)，数据中心不仅考虑 IT 设备用能的时空灵活调节能力，还考虑辅助设备调节能力，即本文所提方法的验证场景。

## 3.2 多元灵活性对数据中心运行的作用

为了量化数据中心多元灵活性的成本价值，表1给出了不同场景数据中心的运行总成本及灵活调节成本。

表1 不同场景数据中心运行成本变化情况  
Table 1 Operational cost of multiple data centers in different scenarios

<table><tr><td>场景</td><td>数据中心运行总成本/$</td><td>灵活调节成本/$</td></tr><tr><td>S1</td><td>20023.0</td><td>0.0</td></tr><tr><td>S2</td><td>19072.0</td><td>1402.9</td></tr><tr><td>S3</td><td>16826.0</td><td>1895.0</td></tr></table>

为观察数据中心多元灵活性对数据中心运行总成本的影响，并分析成本变化的原因，图 2给出了3个数据中心运行成本一天内不同场景下对比情况。由图 2 可知，在绝大多数时段内，本文所提出的验证场景 S3 相较于场景 S1 和 S2 的数据中心运行成本皆有所下降(仅有 5 个时段出现了成本逆增现象)。分析其原因，主要来自 2方面：一是数据中心的计算负载在区域电价差异的激励下进行时空迁移，即负载处理灵活性带来的成本变化；二是数据中心的辅助设备通过自身调节手段参与系统灵活调度，即运行方式灵活性带来的成本变化。

## 3.2.1 负载处理灵活性对节点电价的作用

图3给出了数据中心用电行为的改变对节点边

![](images/de112f2b52fa86f617a2d1592ba17804b59b24f717922d7617ea5026adfece3d.jpg)

(a) S1与S2对比  
![](images/e8990102e08abb71a0bcf2bbc3178ff703596dfc6e6ff0ddb04dda966d6f126a.jpg)

![](images/aa41f2864be9ec299059491fe1b20c417ca9c14c62c11eab719ac79900d286ac.jpg)  
(c) S2与S3对比  
图2 多元灵活性对数据中心运行成本的影响  
Fig. 2 Impact of multiple flexibility on data center operating costs

![](images/9784a3ab3c82c16514969413c0b5425551f5241a8d6ff79b679af3d50706c8b7.jpg)  
(a) 节点4的LMP

![](images/1ff6bc2d2444716da01e8a01578b0b531ac0dd9a921e10b758101746793d1a6a.jpg)  
(b) 节点16的LMP

![](images/b985d3d7e53881038b5a7b2bd3254b107830f645d0d70a124f4aec7a9768bcfd.jpg)  
(c) 节点22的LMP  
图3 不同场景下数据中心所在区域的节点边际电价  
Fig. 3 Locational marginal electricity price of region in the data center in different scenarios

际电价的影响，图 4给出了在节点边际电价影响下的各数据中心计算负载的调度情况。对比图 3 中不同场景下的电价曲线，其中节点 16 的边际电价在09:00—13:00 和 19:00—22:00 时段变化较为显著，从 28\~29\$/MW 下降至 24\~25\$/MW，其原因如图 4(b)所示，节点 16 的数据中心计算负载在这些时段迁移到其他数据中心进行处理，从而导致用电需求的降低、边际电价的降低。由图 4 可以看出，数据中心1和数据中心2中的计算负载迁移至数据中心 3 内进行处理，其原因如图 3(b)所示，数据中心 3所在节点 22 的边际电价要低于其他数据中心所在区域，导致大量的计算负载在价格信号的激励下进行空间转移。此外，数据中心 3中的部分负载从 01:00 和 18:00—20:00 时段迁移至其他时段，来避开图 3(c)所示的电价高峰时段，实现负载的时间延迟。由此可见，电价的差异引导数据中心用电行为的改变，而数据中心用电行为的改变也影响着不同时段、不同区域的电价。由此证明本文所建协同模型反映了双方交互博弈实现共赢。

![](images/68e2a91af86ca7a8dd9aaf758653c5c82d06f68e40740a5568a95ffe6b3fdbbb.jpg)  
(a) 数据中心1

![](images/deb196b691121a03d6df8c68dc91997e7636fa4fece5033310b82c05b936117a.jpg)  
(b) 数据中心2

![](images/360c446b30fb5e0aecbf7e1cc674ec81eb6702db33ed6d3eab91581578185da8.jpg)  
(c) 数据中心3  
图4 不同场景下各数据中心计算负载处理情况  
Fig. 4 Data center workload processing in different scenarios

此外，在实现多数据中心计算负载迁移时，会带来承担该项任务的骨干光网络功耗的增加，其功耗主要来自于核心交换设备，迁移的计算负载数量越多，核心交换设备的能耗越大，造成的迁移成本越高。由表 1 可知，验证场景 S3 的迁移成本最高，侧面证实本文所提方法的灵活调节能力最强。

## 3.2.2 辅助设备的灵活调度(运行方式灵活性)

## 1）制冷设备灵活运行效果。

以往研究常将数据中心制冷设备功耗视作 IT设备能耗的附属，以 PUE 值进行表征，无法做到完全按照实际需求进行动态调节，造成数据中心过冷现象的发生。热力系统中存在热惯性效应，可将冷却管道视作储热设备存储热能，进而在不影响服务器正常工作情况下，允许数据中心制冷设备进行快速调节，进而改变数据中心用电负荷。图5 给出了各个数据中心在传统场景S2和验证场景S3下制冷设备能耗变化情况。注意：在基准场景和传统场景中，数据中心总能耗等于 IT 设备能耗乘以 PUE 的值，而数据中心在负载时空迁移时，IT 设备总能耗不变，进而 S1 和 S2 的制冷设备总能耗也不变，因此本文只需给出 S2和 S3的对比即可。

由图 5 可以看出，对比传统场景 S2，验证场景S3 的 3 个数据中心总的制冷能耗从 453.2MW 减少至 413.7MW，下降了 8.72%。由此可见数据中心的运行方式灵活性可有效减少制冷设备能耗，在不影响计算负载服务质量的前提下实现数据中心内部的节能优化。值得注意的是，对于数据中心 3，其内部制冷设备能耗是要高于传统场景 S2 中的制冷设备能耗。造成这一现象的原因是大批量计算负载在价格激励作用下从数据中心1和2中迁移至数据中心 3 中进行处理，需要更多的服务器处于工作状态，释放更多低品位的余热，进而导致制冷设备能耗有所上升。由此可见，本文所提出的制冷设备灵活调节方法可以按照数据中心各部分的实际需要进行动态分配，提升了制冷设备的能源利用效率。

![](images/b52e44c5690313c1edfb1b61a54ea094e0445bcbd69a2464de85b96f06bb266f.jpg)  
图5 不同场景下各数据中心制冷能耗  
Fig. 5 Power consumption of cooling system of data centers in different scenarios

## 2）储能设备灵活调度效果。

储能设备参与电力系统运行，可以使电力系统具备更多的灵活性资源；而储能可以通过多样化手段参与电力系统运行并获取收益，减少数据中心日益增长的用电成本。图 6给出了数据中心储能设备参与电力系统运行的充放电情况。

![](images/b07ed7bde9b0b6b33d194344263211c3f1902c4f9662ae4c61038de97fee474a.jpg)  
图6 各个数据中心储能设备的充放电功率  
Fig. 6 Charge and discharge power of each data center energy storage device

储能是通过自身的充放电行为对电能量进行时域上的迁移。以数据中心 2 为例，由图 3(b)的电价曲线可知，00:00、10:00—12:00 和 18:00—20:00是数据中心 2 所在区域的电价高峰时段；01:00—03:00、13:00—14:00 和 23:00 时段则是所在区域的电价低谷时段。图6 显示，数据中心 2中的储能设备在区域电价低谷时段选择充电，在区域电价高峰时段选择放电，从而实现利用电价峰谷差减少数据中心用电成本。其他数据中心内部储能设备与之类似，不再赘述。最终在储能设备的帮助下，数据中心运行总成本从 17239\$减少至 16826\$，下降了2.40%。

综上，不同于一般电能消费者，数据中心用电具有时空灵活可调特性，且整体用电规模较大，对实时电价影响较为显著。因此，开展数据中心与电力系统的协同优化调度，能够充分发挥数据中心作为一种大用电负荷资源的灵活调节能力，并从中获取收益，实现降本增效。

## 3.3 数据中心多元灵活性对电力系统运行的作用

数据中心多元灵活性除了能够实现自身的降本增效，还可以作为一种用电负荷侧灵活性资源助力电力系统的运行优化。为量化数据中心多元灵活性对电力系统的新能源消纳和环保价值，分析了多元灵活性应用前后区域新能源消纳情况的变化和区域电力系统碳排放变化情况。

## 3.3.1 多元灵活性对区域新能源消纳作用

由于新能源自身的零边际成本特征，在其富裕地区往往节点边际电价较低，激励着数据中心用电负荷的时空迁移，而用电负荷的转入则增加了区域的用电需求，进而促进新能源的消纳。图7 给出了数据中心 3 所在区域的新能源消纳情况。

![](images/d500ba5bf998426ae0d0669ae33701bb7aec14a21b42df704329968dc0f5a957.jpg)  
图7 数据中心3所在区域新能源消纳情况  
Fig. 7 New energy accommodation in the region where data center 3 is located

由图 7 可知，在发挥数据中心灵活调度前(即基准场景 S1)，数据中心 3 所在区域的大部分时段，新能源供电要大于区域电力需求，而电能又不能大量存储，最终造成资源的浪费。而数据中心的时空用能灵活性可以将用电负荷从新能源紧缺的区域转移至新能源富裕的区域，弥补电力需求的缺口。采用本文提出的协同优化方法(即验证场景 S3)，其新能源消纳率相较于基准场景S1和传统场景S2提升了 15.15%和 8.11%。由此可见，数据中心多元灵活性可以有效提升区域新能源消纳率，改善区域间电力供需不平衡。

此外，若考虑场景 S4(仅考虑辅助设备调节能力，而不考虑 IT 设备用能的时空灵活调节能力)，分析其对新能源消纳的影响。由图 8 可知本文所提出的协同优化方法(S3)的新能源消纳水平优于场景S4，提升了 13.13%。其原因在于场景 S4放弃了用电负荷的空间转移能力，仅考虑辅助设备在时间尺度上的调整。此外，本文考虑的是新能源机组零边界成本，新能源消纳水平的提升意味着用电成本的下降，提升了数据中心运行经济性。

## 3.3.2 多元灵活性对电力系统碳减排的作用

数据中心多元灵活性在提升新能源消纳的同时，还有明显降低碳排放的作用。考虑到与火电相比，新能源的碳排放量极少，因此本文仅考虑火电机组的碳排放量，火电的碳排放率为 0.968t/MW，具体计算公式见文献[30]。图 9 给出了不同场景下电力系统碳排放的变化情况。

![](images/49c66d72fd750a4000afe31beffc5a81b20235b898a93c3cc948a7cc60d58a6a.jpg)  
图8 场景3和场景4中数据中心3所在区域新能源消纳情况  
Fig. 8 New energy accommodation in the region where data center 3 is located in S3 and S4

由图 9 可知，采用本文所提出的方法(即验证场景 S3)可有效降低电力系统碳排放量，相较于其他场景(S1 和 S2)碳排放量分别下降了 1526.1t 和80.9t，下降了 31.88%和 2.42%。一部分原因是借助数据中心负载处理灵活性将能耗巨大的计算负载迁移到新能源供给充足的区域或时段，利用绿色低碳新能源直接降低碳排放量；另一部分原因则是辅助设备运行方式的灵活调节，包括制冷系统的节能优化和储能设备的能量存储，减少火电需求，间接减少区域系统碳排放。

![](images/a96c303f8d9feaaafdfbb4922e7df15e5a25527041423cfa1f4ac6001da94873.jpg)  
图9 不同场景下电力系统碳排放量  
Fig. 9 Carbon emissions of power system in different scenarios

此外，为加快实现低碳目标，各国相继出台了多项低碳政策：基于市场机制的碳排放权交易市场和以政府管制为主的新能源配额机制，具体约束见文献[35]。在市场交易过程中，不同的低碳政策会影响系统的运行调度，进而影响到数据中心多元灵活性对系统碳减排的作用。为探究不同低碳政策对系统碳减排的影响，本文建立 4个对比方案，分别为：方案 1，不考虑任何低碳政策；方案 2，只考虑碳排放权交易；方案 3，只考虑新能源配额机制；

方案 4，既考虑碳排放权交易，也考虑新能源配额机制。不同低碳政策影响下系统碳排放量如图 10所示。

由图 10 可知，在同时考虑碳排放权交易和新能源配额机制的情况下，系统的总碳排放量最低。原因在于系统以运行总成本最小为目标，由于考虑了碳排放权交易和新能源配额机制，在运行总成本中加入了碳交易成本以及新能源配额成本，火电机组的出力被严格限制，从而导致系统碳排放量的减少。由此可见，低碳政策可以引导系统的运行决策，得到低碳调度。

![](images/0bf7b1371969886bbebcb3f4883994d56874bf702583b74ca1185f5846a41ebc.jpg)  
图10 不同低碳政策影响下系统碳排放量  
Fig. 10 Carbon emissions of power system in different low-carbon policy

## 4 结论

大规模数据中心对新型电力系统灵活智能运行起着重要作用。本文分析数据中心用电设备的多元灵活调节能力，提出了基于多元灵活性的数据中心-电力系统协同优化模型，能给出数据中心与电力系统的协同调度方案，建立了数据中心多元灵活性的成本和环境价值量化方法。取得的主要结论如下：

1）从数据中心角度，发挥数据中心辅助设备灵活性不仅能够大幅提升自身资源的优化配置和利用效率，还能与其用电负荷时空迁移发挥协同作用，参与电力系统运行获取收益，降本增效。

2）从电力系统角度，数据中心多元灵活性有利于提升新型电力系统应对高比新能源出力强随机波动性，增强“荷随源动”能力。此外，数据中心用电负荷的时空迁移可以有效促进新能源消纳，推进区域电力供需平衡，助力电力系统的碳减排。

因此，本文所提出的基于多元灵活性的数据中心协同优化方法为数据中心-电力系统协同优化提供有效方法，后续将以如何进行快速调度响应的数据中心负载调度在线算法作为重点研究方向。

附 录 见 本 刊 网 络 版 (http://www.dwjs.com.cn/CN/1000-

3673/current.shtml)。

## 参考文献

[1] 王继业，季知祥，史梦洁，等．智能配用电大数据需求分析与应用研究[J]．中国电机工程学报，2015，35(8)：1829-1836WANG Jiye，JI Zhixiang，SHI Mengjie，et al．Scenario analysis andapplication research on big data in smart power distribution andconsumption systems[J]．Proceedings of the CSEE，2015，35(8)：1829-1836(in Chinese)

[2] 彭小圣，邓迪元，程时杰，等．面向智能电网应用的电力大数据关键技术[J]．中国电机工程学报，2015，35(3)：503-511PENG Xiaosheng，DENG Diyuan，CHENG Shijie，et al．Keytechnologies of electric power big data and its application prospects insmart grid[J]．Proceedings of the CSEE，2015，35(3)：503-511(inChinese)

[3] 陈冬林，邹安琪，王蕾，等．“东数西算”赋能数据中心可再生能源消纳研究[J]．情报杂志，2023，42(7)：77-85CHEN Donglin，ZOU Anqi，WANG Lei，et al．Research on therenewable energy accommodation in east data and west calculationempowering data centers[J]．Journal of Intelligence，2023，42(7)：77-85(in Chinese)

[4] HAN Ouzhu，DING Tao，MU Chenggang，et al．Coordinative optimization between multiple data center operators and a system operator based on two-level distributed scheduling algorithm[J]．IEEE Internet of Things Journal，2023，10(9)：7517-7527

[5] 周嘉，马世龙．从赋能到使能：新基建驱动下的工业企业数字化转型[J]．西安交通大学学报(社会科学版)，2022，42(3)：20-30ZHOU Jia，MA Shilong．From empowerment to enablement：newinfrastructure helps industrial enterprises’digital transformation[J]Journal of Xi'an Jiaotong University (Social Sciences)，2022，42(3)：20-30(in Chinese)

[6] 曹雨洁，丁肇豪，王鹏，等．能源互联网背景下数据中心与电力系统协同优化(二)：机遇与挑战[J]．中国电机工程学报，2022，42(10)：3512-3526CAO Yujie，DING Zhaohao，WANG Peng，et al．Coordinatedoperation for data center and power system in the context of energyinternet (II)：opportunities and challenges[J]．Proceedings of the CSEE，2022，42(10)：3512-3526(in Chinese)

[7] 宁剑，江长明，张哲，等．可调节负荷资源参与电网调控的思考与技术实践[J]．电力系统自动化，2020，44(17)：1-8NING Jian，JIANG Changming，ZHANG Zhe，et al．Thinking andtechnical practice of adjustable load resources participating indispatching and control of power grid[J]．Automation of ElectricPower Systems，2020，44(17)：1-8(in Chinese)

[8] 王继业，周碧玉，张法，等．数据中心能耗模型及能效算法综述[J]．计算机研究与发展，2019，56(8)：1587-1603WANG Jiye，ZHOU Biyu，ZHANG Fa，et al．Data center energyconsumption models and energy efficient algorithms[J]．Journal ofComputer Research and Development，2019，56(8)：1587-1603(inChinese)

[9] WU Zhaoyuan，CHEN Lin，WANG Jianxiao，et al．Incentivizing the spatiotemporal flexibility of data centers toward power system coordination[J] ． IEEE Transactions on Network Science and Engineering，2023，10(3)：1766-1778

[10] DAYARATHNA M，WEN Yonggang，FAN Rui．Data center energyconsumption modeling：a survey[J]．IEEE Communications Surveys& Tutorials，2016，18(1)：732-794

[11] 祁兵，曹望璋，李彬，等．计及负载特征及响应特性的多数据中心双层优化模型[J]．电力系统自动化，2022，46(21)：30-41

QI Bing，CAO Wangzhang，LI Bin，et al．Bi-level optimization model of multiple data centers considering workload features and response characteristics[J]．Automation of Electric Power Systems，2022， 46(21)：30-41(in Chinese)

[1[12] 曹望璋，李彬，祁兵，等．计算资源共享模式下的托管式数据中心群两阶段鲁棒优化模型[J]．电网技术，2022，46(10)：4102-4115CAO Wangzhang，LI Bin，QI Bing，et al．Two stage robustoptimization model of colocation data centers cluster under computingresource sharing mode[J]．Power System Technology，2022，46(10)：4102-4115(in Chinese)

[1[13] CHEN Min，GAO Ciwei，SHAHIDEHPOUR M，et al．Internet data center load modeling for demand response considering the coupl  ing of multiple regulation methods[J]．IEEE Transactions on Smart Grid， 2021，12(3)：2060-2076

[1[14] 祁兵，曹望璋，李彬，等．考虑托管式数据中心负荷调节不确定性的区间优化模型[J] ．电网技术，2022，46(1)：39-49QI Bing，CAO Wangzhang，LI Bin，et al．Interval optimization modelconsidering uncertainty of load regulation for colocation data center[J]Power System Technology，2022，46(1)：39-49(in Chinese)

[1[15] YUAN Haitao，BI Jing，ZHOU Mengchu，et al．Biobjective task scheduling for distributed green data centers[J] ．IEEE Transactions on Automation Science and Enginee  ring，2021，18(2)：731-742

[1[16] WU Xin，YOU Lan，WU Ruofan，et al．Management and control of load clusters for ancillary services using internet of electric loads based on cloud-edge-end distributed computing[J]  ．IEEE Internet of Things Journal，2022，9(19)：18267-18279

[1[17] SHARIF Z，JUNG T L，RAZZAK I，et al．Adaptive and priority-based resource allocation for efficient resources utilization in mobile -edge computing[J]．IEEE Internet of Things Journal ，2023，10(4)： 3079-3093

[1[18] YU Liang，JIANG Tao ，ZOU Yulong．Distributed real-time energy management in data center microgrids[J]  ．IEEE Transactions on Smart Grid，2018，9(4)：3748-3762

[1[19] 刘拥军，曹晓峻，胡朝阳，等．数据网络参与多调峰辅助服务市场组合优化调度策略[J]．电力建设，2019，40(9)：82-90LIU Yongjun，CAO Xiaojun，HU Zhaoyang，et al．Research on schedulingstrategy of data centers participating in multi-peak-regulating ancillaryservice markets[J]．Electric Power Construction，2019，40(9)：82-90(inChinese)

[2020] CHEN Min，GAO Ciwei，SHAHIDEHPOUR M，et al．Incentive-- compatible demand response for spatially coupled internet data centers in electricity markets[J]．IEEE Transactions on Smart Grid， 2021，12(4)：3056-3069

[2121] GUO Chao，XU Kai，SHEN Gangxiang，et al．Temperature-aware virtual data center embedding to avoid hot spots in data centers[J] IEEE Transactions on Green Communicat  ions and Networking ，2021， 5(1)：497-511

[2[22] TAO Xiaoyi，OTA K，DONG Mianxiong，et al．Congestion-awaretraffic allocation for geo-distributed data centers[J]  ． IEEETransactions on Cloud Computing  ，2022，10(3)：1675-1687

[2[23] YAO Fan，WU Jingxin，VENKATARAMANI G，et al．TS--BatPro： improving energy efficiency in data centers by leveraging temporal-- spatial batching[J]．IEEE Transactions on Green Communications and Networking，2019，3(1)：236-249

[2[24] HU Han，WEN Yonggang，YIN Lei，et al．Coordinating workload scheduling of geo-distributed data centers and electricity generation of smart grid[J]．IEEE Transactions on Services Computing，2020，13(6)： 1007-1020

[2[25] YIN Xunhu，YE Chengjin，DING Yi，et al．Exploiting internet data

centers as energy prosumers in integrated electricitycenters as energy prosumers in integrated electricity   -heat  system[J] IEEE Transactions on Smart GridIEEE Transactions on Smart Grid  ，2023，14(1)：167-182

[26] CHENG Yue，，ANWAR A，and DUAN Xuejing．Analyzing Alibaba’s co-located datacenter workloads[C]//Proceedings of 2018 IEEE located datacenter workloads[C]//Proceedings of 2018 IEEE International Conference on Big Data (Big Data)International Conference on Big Data (Big Data)   ．Seattle：IEEE，2018： 292-297

[27] QI Wenbo，LI JieLI Jie，LIU Yaoqing，et al．Planning of distributed internet data center microgrids[J]data center microgrids[J] ．IEEE Transactions on Smart Grid ，2019， 10(1)：762-771771

[28] 杨挺，姜含，侯昱丞，等．基于计算负荷时杨挺，姜含，侯昱丞，等．基于计算负荷时-空双维迁移的互联多数据中心碳中和调控方法研究数据中心碳中和调控方法研究[J]．中国电机工程学报，2022，42(1)：164-176YANG Ting，，JIANG Han，HOU Yucheng，et al．Study on carbonneutrality regulation method of interconnected multineutrality regulation method of interconnected multi  -datacenter basedon spatio-temporal dualtemporal dual-dimensional computing load migration[J]Proceedings of the CSEEProceedings of the CSEE ，2022，42(1)：164-176(in Chinese)

[29] SUN GuoqiangSUN Guoqiang，QIAN Weihang，HUANG Wenjin，et al．Stochastic adaptive robust dispatch for virtual power plants using the bindingadaptive robust dispatch for virtual power plants using the binding scenario identification approach[J] scenario identification approach[J] ．Energies，2019，12(10)：1918

[30] 苏彦冰，周明，武昭原，等．基于外部性理论的网侧储能成本疏苏彦冰，周明，武昭原，等．基于外部性理论的网侧储能成本疏导机制研究[J][J]．电网技术，2024，48(1)：110-120SU Yanbing，ZHOU MingZHOU Ming ，WU Zhaoyuan，et al ．Externality theory-based cost sharing mechanism of grid side energy storage[J] based cost sharing mechanism of grid side energy storage[J]    ．PowerSystem TechnologySystem Technology ，2024，48(1)：110-120(in Chinese)

[31] 陈振宇，刘金波，李晨，等．基于陈振宇，刘金波，李晨，等．基于 LSTM 与 XGBoost 组合模型的 超短期电力负荷预测超短期电力负荷预测[J]．电网技术，2020，44(2)：614-620 CHEN ZhenyuCHEN Zhenyu，LIU Jinbo ，LI Chen，et al．Ultra short -term power load forecasting based on combined LSTM    load forecasting based on combined LSTM -XGBoost model[J] ．Power System TechnologySystem Technology ，2020，44(2)：614-620(in Chinese)

[32] SHAHIDEHPOUR MSHAHIDEHPOUR M ，WANG Yaoyu．Appendix C：IEEE-30 bussystem data[M]//SHAHIDEHPOUR Msystem data[M]//SHAHIDEHPOUR M  ， WANG YaoyuCommunication and Control iCommunication and Control i n Electric Power Systems  ．Piscataway：IEEE，2003：：493-495

[33] 陈锦鹏，胡志坚，陈嘉滨，等．考虑阶梯式碳交易与供需灵活双陈锦鹏，胡志坚，陈嘉滨，等．考虑阶梯式碳交易与供需灵活双 响应的综合能源系统优化调度响应的综合能源系统优化调度[J]．高电压技术，2021，47(9)： 3094-3104 CHEN JinpengCHEN Jinpeng，HU Zhijian，CHEN Jiabin，et al．Optimal dispatch of integrated energy system considering ladderof integrated energy system considering ladder -type carbon tradi ng and flexible double response of supply and demand[J]and flexible double response of supply and demand[J]  ．High Voltage Engineering，，2021，47(9)：3094-3104(in Chinese)

[34] 万秀斌，苏滨．后发赶超贵州有“数”万秀斌，苏滨．后发赶超贵州有“数”[N]．人民日报海外版，2022-08-18(010)18(010)

[35] CHEN Xinyu，，LV Jiajun，MCELROY M B，et al．Power system capacity expansion under higher p capacity expansion under higher p enetration of renewable considering flexibility constraints and low carbon policies[J] considering flexibility constraints and low carbon policies[J]  ．IEEE Transactions on Power Systems Transactions on Power Systems ，2018，33(6)：6240-6253

![](images/68e21682e5ea2681fc7a5be73d98d495c0066baefff0d0ac69412f43134b46a2.jpg)  
周世博

在线出版日期：2024-02-26。

收稿日期：2023-10-23。

作者简介：

周世博(1999)，男，硕士研究生，研究方向为电力市场、新能源电力系统优化运行，E-mail：908181875@qq.com；

周明(1967)，女，教授，博士生导师，通信作者，研究方向为新能源电力系统分析和运行、电力市场、需求响应等，Email：zhouming@ncepu.edu.cn。

（责任编辑 马晓华）