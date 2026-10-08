![](images/5fbb8721d7327cc40ff0412dff0be4ec7f1435add9d34e4bca98ff9c925ae438.jpg)  
电力系统自动化Automation of Electric Power SystemsISSN 1000-1026,CN 32-1180/TP

# 《电力系统自动化》网络首发论文

题目： 数据中心通算任务负荷灵活性建模与优化

作者： 罗艾佳，田年丰，陈敏，郭庆来

收稿日期： 2025-11-17

网络首发日期： 2026-04-09

引用格式： 罗艾佳，田年丰，陈敏，郭庆来．数据中心通算任务负荷灵活性建模与优化[J/OL]．电力系统自动化.https://link.cnki.net/urlid/32.1180.TP.20260408.1542.002

![](images/5d00c238244fd75fcf07f7561f8d9b7e766e88a2a8295fc5a0658dd770553cb3.jpg)

![](images/7fb8cd5e3f46e4bb5cf72c3c986481f1beb0055c8de064b8536ea217dcf84631.jpg)

网络首发：在编辑部工作流程中，稿件从录用到出版要经历录用定稿、排版定稿、整期汇编定稿等阶段。录用定稿指内容已经确定，且通过同行评议、主编终审同意刊用的稿件。排版定稿指录用定稿按照期刊特定版式（包括网络呈现版式）排版后的稿件，可暂不确定出版年、卷、期和页码。整期汇编定稿指出版年、卷、期、页码均已确定的印刷或数字出版的整期汇编稿件。录用定稿网络首发稿件内容必须符合《出版管理条例》和《期刊出版管理规定》的有关规定；学术研究成果具有创新性、科学性和先进性，符合编辑部对刊文的录用要求，不存在学术不端行为及其他侵权行为；稿件内容应基本符合国家有关书刊编辑、出版的技术标准，正确使用和统一规范语言文字、符号、数字、外文字母、法定计量单位及地图标注等。为确保录用定稿网络首发的严肃性，录用定稿一经发布，不得修改论文题目、作者、机构名称和学术内容，只可基于编辑规范进行少量文字的修改。

出版确认：纸质期刊编辑部通过与《中国学术期刊（光盘版）》电子杂志社有限公司签约，在《中国学术期刊（网络版）》出版传播平台上创办与纸质期刊内容一致的网络版，以单篇或整期出版形式，在印刷出版之前刊发论文的录用定稿、排版定稿、整期汇编定稿。因为《中国学术期刊（网络版）》是国家新闻出版广电总局批准的网络连续型出版物（ISSN 2096-4188，CN 11-6037/Z），所以签约期刊的网络版上网络首发论文视为正式出版。

# 数据中心通算任务负荷灵活性建模与优化

罗艾佳，田年丰，陈 敏，郭庆来（清华大学电机工程与应用电子技术系，北京市 100084）

摘要：在全球数字化转型与人工智能加速发展的背景下，数据中心已成为电力系统中的重要负荷。面向数据中心中占比高、可中断性较强的通用算力任务，文中提出一种基于价格信号引导、兼顾任务性能和用能成本的通算任务负荷灵活性建模与优化方法。首先，以线程数和处理器频率为关键可调参数，建立单服务器场景下执行任务功率与完成任务时长关联的负荷用能特性模型，分析多服务器下不同任务分配方式对能效的影响，进而给出通算任务的上调、下调功率可调范围及相应时间窗口，实现通算任务负荷灵活性刻画。结合电价信号激励挖掘数据中心负荷灵活性，构建通算任务性能–能效协同优化模型，联合优化任务分配、线程数与处理器频率，规划不同电价时段的数据中心用能水平。在满足任务时限和服务器资源约束的前提下，降低运行成本。算例结果表明，所构建模型能准确刻画通算任务用能特性，灵活性评估验证了其显著的调节潜力；基于电价的优化调度在满足约束的同时重塑负荷并降低成本，为数据中心细粒度参与电力系统灵活调节提供了可行路径。

关键词：通算任务；数据中心；负荷灵活性；用能特性建模；优化调度

## 0 引言

近年来人工智能等应用推动数据中心规模快速扩张，能耗问题日益凸显。2022年全球数据中心耗电量已突破 460 TW·h，占全球总用电量的 2%<sup>［1］</sup>2023年中国数据中心用电量达 150 TW·h，占全社会用电量的1.63%<sup>［2］</sup>。算力需求持续增长对电力系统的安全、经济与低碳运行提出更高要求，亟须构建算力需求用能模型，挖掘负荷灵活性并实现优化调度。

数据中心算力需求可按计算系统处理能力分为通用算力、智能算力与超算算力<sup>［3］</sup>。通用算力主要依托中央处理器，承载在线服务与常规数据处理<sup>［4］</sup>，强调低时延与高稳定性<sup>［5］</sup>，任务具有较高可分解、可中断与可迁移性<sup>［6］</sup>。智能算力依托图形处理器等加速器支撑人工智能模型的训练与推理<sup>［4］</sup>。训练任务呈批量处理特性，关注吞吐量；推理任务面向实时在线请求，对时延敏感<sup>［7］</sup>。超算算力面向大规模科学与工程计算<sup>［4］</sup>，多为紧耦合并行作业，难以被中断、分解或迁移<sup>［8-9］</sup>。鉴于通用算力任务（简称通算任务）在数据中心占主导，且调度灵活性强，其运行效率直接影响资源利用率<sup>［6］</sup>和总拥有成本<sup>［10］</sup>，本文以通算任务为研究对象。

目前，针对通算任务的主要研究内容如下。在任务特征建模方面<sup>［11-14］</sup>，文献［12］构建了适用于异构多核嵌入式系统的功耗-执行时间联合模型；文献［13］提出了一种考虑不同指令类型概率分布的功率模型。在负荷灵活性建模方面<sup>［15-18］</sup>，文献［17］提出了一种通过任务动态调整处理器数量来平衡应用性能与系统吞吐量的调度算法；文献［18］分析批处理任务间依赖关系，建模负载的时间转移灵活性。在任务优化调度方面<sup>［19-23］</sup>，文献［23］提出了一种针对数据中心参与调频的自适应作业调度与服务器功率控制策略。

然而，现有研究仍存在不足：机理建模多聚焦于特定架构或指令，缺乏面向“执行任务功率—完成任务时长—可控参数”的可推广映射，且多服务器任务分配对用能的影响刻画不足；负荷灵活性描述多偏机制或经验化表述，缺少在参数调节下对功率可调区间与时长变化区间的统一量化表达，难以嵌入调度优化；调度策略未充分实现任务分配与可调参数的协同优化，降低能耗成本效果受限。

为此，本文聚焦通算任务展开研究：首先，构建精细化用能特性模型，定量刻画执行任务功率、完成任务时长与关键参数的映射关系，并分析多服务器任务分配策略对负荷用能特性的影响；然后，基于此建立负荷灵活性量化模型，明确执行任务功率可调范围和可调时间窗口；最后，面向峰谷分时电价场景构建电价信号驱动的优化调度方案，协同优化任务分配和参数设置，满足性能约束同时实现对电价的响应，从而降低调度周期内的数据中心用电成本。

## 1 数据中心通算任务负荷用能特性

为挖掘数据中心服务器层面的通算任务负荷灵活调节潜力，本章识别了影响执行任务功率与完成任务时长的负荷用能特性敏感参数，构建了单服务器负荷用能特性模型，刻画用能特性敏感参数与执行任务功率、完成任务时长的映射关系，并分析多服务器场景下不同任务分配策略对执行任务功率和完成任务时长的作用机理，为后续基于通算任务灵活性的性能-能效协同优化调度提供依据。本文整体框架如图1所示。

![](images/6b1c826ec147c4603cf2ce298140c6514e8926bbfdf688c1ad3af64bda1b760d.jpg)  
图1 面向数据中心的通算任务负荷灵活性建模与多约束协同优化调度框架  
Fig. 1 A data-center-oriented framework for load-flexibility modeling of general computing tasks and multi-constraint coordinated co-optimized scheduling

## 1. 1 负荷用能特性关键影响因素

为充分调度任务灵活性并保证系统安全稳定运行和操作可行性，负荷用能特性敏感参数需满足：参数应能有效优化完成任务时长，并控制服务器功率；调整过程需满足稳定性约束，确保系统在调节过程中持续保持安全运行；支持在线实时无中断动态配置（无须停机或重启），保障调优可行性。

影响通算任务用能特性的参数可分为两类：一类为任务侧参数，例如，算法复杂度、数据规模等，由业务逻辑决定，难以在执行端主动调节；另一类为资源侧参数，例如，线程数、CPU 频率、内存容量等。多数这类参数在运行时基本不可调（例如内存容量等），或高度依赖业务访问模式，机理复杂，难以保证业务正确和正常运行的前提并实现统一调节与模型化刻画。

综合参数可调性、机理清晰度及工程可行性，本文选取线程数和 CPU频率作为通算任务用能特性敏感参数。二者均可在不改变计算逻辑的前提下在线动态配置，且对任务完成时长与服务器功率具有直接且可解释的影响：提高CPU频率可缩短执行时间但提升功耗，增加线程数可提高并行度并改变功率–时间轨迹。本文基于线程数与 CPU频率建立通算任务用能特性模型，并进一步开展灵活性量化与价格信号驱动的协同优化调度研究。

## 1. 2 单服务器场景下通算任务负荷用能特性建模

本节以线程数与CPU频率为可调参数，以完成任务时长和执行任务功率为表征指标，建立通算任务负荷用能特性模型。

## 1. 2. 1 完成任务时长与线程数的关系

根据阿姆达尔定律<sup>［24］</sup>可推出CPU频率固定时，完成任务时长与线程数满足以下函数关系：

$$
t _ {\mathrm{F}} (n) = t _ {\mathrm{F}} ^ {\text { fix }} + \frac {\omega_ {\mathrm{F}} ^ {\text { par }}}{n}\tag{1}
$$

式中：下标 F 表示固定的 CPU 频率；n 为线程数；$t _ { \mathrm { F } } \left( n \right)$ 为在线程数n下的完成任务时长；tfix为任务中不可并行化的固定开销；ωpar为任务的并行化程度。

支持多线程的任务通常可并行性较高、线程间依赖与通信开销较小，易在空间或数据维度上分块，且计算模式较规则如数值仿直，矩阵运算等。因而适合多核并行以缩短执行时间并提高吞吐与资源利用率。部分含I/O的任务还可通过I/O与计算间的重叠降低空闲时间。对于不支持多线程的任务，本文在建模和算例中将其并行化程度系数取为0。

## 1. 2. 2 执行任务功率与线程数的关系

不考虑超线程时，线程与 CPU 核心以 1∶1 绑定。同服务器中的各核心可视为独立且计算特性一致，每个CPU核心的功率可近似为线性叠加<sup>［25］</sup>。

CPU频率为固定值时，服务器执行任务功率与线程数的关系为：

$$
p _ {\mathrm{F}} (n) = p _ {\mathrm{F}} ^ {\text { base }} + \omega_ {\mathrm{F}} ^ {\text { inc }} \cdot n\tag{2}
$$

式中： ${ p _ { \mathrm { F } } } ( n )$ 为在线程数 $n \mathrm { F }$ 下执行任务的功率； $; \boldsymbol { \phi } _ { \mathrm { F } } ^ { \mathrm { b a s e } }$ 为空载基础功率 $\vdots \omega _ { \mathrm { { F } } } ^ { \mathrm { { i n c } } }$ 为激活一个核心所增加的增量功率。

## 1. 2. 3 完成任务时长与CPU频率的关系

完成任务时长可拆解为 CPU 执行时间和与CPU无关的时间的和。由CPU执行时间表达式<sup>［26］</sup>可推出当线程数固定时，完成任务时长与CPU频率的关系如下：

$$
t _ {\mathrm{N}} (f) = t _ {\mathrm{N}} ^ {\text { const }} + \frac {\omega_ {\mathrm{N}} ^ {\mathrm{CPU}}}{f}\tag{3}
$$

式中：f为 CPU 频率；下标 N 表示固定的线程数；$t _ { \mathrm { N } } \left( f \right)$ 为 CPU 频率f下的完成任务时长；ω<sup>CPU</sup> 为CPU 执行耗时系数； $t _ { \mathrm { N } } ^ { \mathrm { c o n s t } }$ 为与 CPU 无关的固定开销。

## 1. 2. 4 执行任务功率与CPU频率的关系

服务器功率由动态功率和静态功率组成<sup>［27］</sup>。由此可得在线程数固定为N时，服务器系统执行任务功率与CPU频率之间的关系可表达为：

$$
p _ {\mathrm{N}} (f) = p _ {\mathrm{N}} ^ {\mathrm{s}} + \omega_ {\mathrm{N}} ^ {\mathrm{dyn}} f\tag{4}
$$

式中 ${ \it \Omega } : p _ { \mathrm { N } } ( { \bf \Omega } _ { f } )$ 为CPU频率f下的执行任务功率 $; \boldsymbol { \phi } _ { \mathrm { N } } ^ { \mathrm { s } }$ 为静态功率项； $; \omega$ <sup>dyn</sup>为动态功率系数。

以上模型中的参数本质上均与任务在给定规模的总计算量密切相关。本文基于历史运行数据拟合模型参数。以上模型的推导过程见附录A。

## 1. 3 多服务器场景下通算任务负荷用能特性分析

任务在多台服务器的运行主要包括任务级分配和作业级分配。本节分析这两种方式的用能特性及其对完成任务时长、执行任务功率的影响。

## 1. 3. 1 任务级分配

任务级分配将大型任务拆分为可并发子任务并分发至多服务器或多核心处理<sup>［28］</sup>，其目的在于通过在多处理单元共享任务提高速度和效率<sup>［29］</sup>。然而，这种分布执行会引入通信和同步等额外开销，当开销超过并行收益时，整体用能和性能可能劣于单服务器集中执行。相较之下单服务器任务集中运行不存在跨节点通信与同步开销，资源可被单一任务充分占用，能耗构成简单、资源利用率较高；而多服务场景中执行时间和能耗会叠加通信、同步以及空闲待机等因素，且单机往往仅被部分占用，闲置容量较多，难以达到高水平的资源利用率。

## 1. 3. 2 作业级分配

作业级分配以整个通算任务为调度单元，进行任务-服务器映射<sup>［30］</sup>。集中运行指将任务压缩到少量服务器上，易引发任务间资源争用、阻塞与资源切换，延长完成任务时长。实验表明，并发运行相较集中运行可将完成任务时长缩短约16.30%<sup>［31］</sup>。

在作业级分配中，部署异构任务（不同类型任务）相较同构任务（相同类型任务）更具能效优势。首先，异构部署可依据任务性能特征和核心能力进行匹配<sup>［32］</sup>，实现高能效的协同部署<sup>［33］</sup>。其次，同构任务集中争用资源易加剧干扰，延长执行时间、提高单位工作量能耗、降低吞吐量；异构组合资源需求互补，可有效降低竞争与空闲能耗，使单位工作量能耗下降、吞吐量上升，整体性能更优。研究表明，异构任务对功率竞争影响最小。实验证明内存密集型任务与CPU密集型任务协同部署可节省2%\~17%的能耗<sup>［33］</sup>。

本节围绕多服务器集群的结构特征与调度粒度，分析了通算任务在服务器间的分配方式，说明了通过合理的任务-服务器匹配提升能效的方法，为第3章中任务分配与集群调度方式提供基础。

## 2 通算任务负荷灵活性建模

通算任务负荷灵活性指在满足各项约束条件下，通过调整功率曲线、任务完成时间、乃至任务执行地点实现负荷功率灵活可调的能力。结合第1章的负荷用能特性模型，对于给定的任务和服务器，其执行任务功率与完成任务时长由两类参数决定：1）由任务本身性质 $( t _ { \mathrm { F } } ^ { \mathrm { f i x } } , \omega _ { \mathrm { F } } ^ { \mathrm { p a r } } )$ 和服务器硬件特性$( \boldsymbol { p } _ { \mathrm { F } } ^ { \mathrm { b a s e } } , \omega _ { \mathrm { F } } ^ { \mathrm { i n c } } , \omega _ { \mathrm { N } } ^ { \mathrm { C P U } } , t _ { \mathrm { N } } ^ { \mathrm { c o n s t } } , \boldsymbol { p } _ { \mathrm { N } } ^ { \mathrm { s } } , \omega _ { \mathrm { N } } ^ { \mathrm { d y n } } )$ 确定的固有参数。在分析特定任务时视为常数；2）调度可控的负荷用能特性敏感参数，即线程数和CPU频率。本章据此量化在调整线程数和CPU频率时，执行任务功率的可调节范围，即通算任务的负荷灵活性，并通过对比不同配置下的用能特性，揭示其受任务性质、服务器特性及能耗参数的影响。

定义负荷上调功率灵活性和下调功率灵活性为在给定线程数和CPU频率约束下，任务当前执行任务功率相对最大功率和最小功率的可调范围：

$$
\Delta p ^ {\mathrm{up}} = p ^ {\max} - p ^ {\text { current }}\tag{5}
$$

$$
\Delta p ^ {\mathrm{dn}} = p ^ {\text { current }} - p ^ {\min}\tag{6}
$$

式中： $\Delta \phi ^ { \mathrm { u p } }$ 和 $\Delta \boldsymbol { \phi } ^ { \mathrm { d n } }$ 分别为负荷上调功率灵活性和下调功率灵活性； $\mathsf { s } \phi ^ { \mathrm { c u r r e n t } }$ 为当前执行任务功率； $; { \boldsymbol { \phi } } ^ { \mathrm { m a x } }$ 和 ${ \boldsymbol { \phi } } ^ { \mathrm { m i n } }$

分别为最大和最小功率。

记可调时间窗口为 $\Delta t ,$ ，线程数和CPU频率均取离散值，线程数集合为 $\mathcal { N } { = } \{ n _ { 1 } , n _ { 2 } , \cdots , n _ { K } \}$ ，CPU 频率集合为 $F = = \{ \ f _ { 1 } , f _ { 2 } , \cdots , f _ { L } \} _ { \circ } 2 . 1$ 节和 2.2节将分别给出固定线程数调整CPU频率和固定CPU频率调整线程数的灵活性模型与可调时间窗口。

## 2. 1 通算任务针对线程数的负荷灵活性建模

由式（1）和式（2）可得，固定CPU频率时关于线程数的灵活性量化模型如下：

$$
\Delta p _ {\mathrm{F}} ^ {\mathrm{up}} = \omega_ {\mathrm{F}} ^ {\mathrm{inc}} (n ^ {\max} - n ^ {\text { current }})\tag{7}
$$

$$
\Delta p _ {\mathrm{F}} ^ {\mathrm{dn}} = \omega_ {\mathrm{F}} ^ {\text { inc }} (n ^ {\text { current }} - n ^ {\min})\tag{8}
$$

式中： $\Delta \phi$ <sup>up</sup>、 $. \Delta \phi$ <sup>dn</sup><sub>F</sub> 分别为固定 CPU 频率时的上调和下调灵活性 $\mathsf { s } n ^ { \mathrm { c u r r e n t } }$ 为当前执行线程数； $\mathsf { i } n ^ { \mathrm { m a x } }$ 和 $n ^ { \mathrm { m i n } }$ 分别为集合 N中的最大值和最小值。可调时间窗口$\Delta t = t _ { \mathrm { F } } ^ { \mathrm { f i x } } + \omega _ { \mathrm { F } } ^ { \mathrm { p a r } } / n ^ { \mathrm { c u r r e n t } }$

由于线程数离散，线程数调整导致的功率改变也为离散。对于在CPU固定频率以线程数 $n ^ { \mathrm { c u r r e n t } }$ 1行的通算任务，其针对线程数的可调功率范围为：

$$
\Delta p = \Delta n \cdot \omega_ {\mathrm{F}} ^ {\text { inc }}\tag{9}
$$

式中： $\Delta n = n _ { k } - n ^ { \mathrm { c u r r e n t } } , n _ { k } \in \mathcal { N } _ { \circ } \Delta { p } > 0$ 代表上调功率， $\Delta p < 0$ 代表下调功率。

## 2. 2 通算任务针对CPU频率的负荷灵活性建模

由式（3）和式（4）可得，固定线程数对CPU频率的负荷灵活性量化模型如下：

$$
\Delta p _ {\mathrm{N}} ^ {\mathrm{up}} = \omega_ {\mathrm{N}} ^ {\mathrm{dyn}} (f ^ {\max} - f ^ {\text { current }})\tag{10}
$$

$$
\Delta p _ {\mathrm{N}} ^ {\mathrm{dn}} = \omega_ {\mathrm{N}} ^ {\mathrm{dyn}} (f ^ {\text { current }} - f ^ {\min})\tag{11}
$$

式中： $: \Delta \phi$ <sup>up</sup><sub>N</sub> 、 $. \Delta \phi$ <sup>dn</sup><sub>N</sub> 分别为固定线程数时的上调和下调灵活性 $\mathsf { \Omega } _ { \mathsf { i } } f ^ { \mathrm { c u r r e n t } }$ 为当前CPU频率 $\mathsf { \Omega } ; f ^ { \mathrm { m a x } }$ 和 $f ^ { \mathrm { m i n } }$ 分别为集合 $\mathcal { F }$ 中的最大值和最小值。可调时间窗口 $\Delta t =$ $t _ { \mathrm { N } } ^ { \mathrm { c o n s t } } + \omega _ { \mathrm { N } } ^ { \mathrm { C P U } } / f ^ { \mathrm { c u r r e n t } }$ 。

同理，对于以固定线程数下的 CPU 频率 $f ^ { \mathrm { c u r r e n t } }$ 执行的任务，针对CPU频率的可调功率范围为：

$$
\Delta p = \Delta f \omega_ {\mathrm{N}} ^ {\mathrm{dyn}}\tag{12}
$$

式中： $\Delta f = f _ { l } - f ^ { \mathrm { c u r r e n t } } , f _ { l } \in \mathcal { F } \circ \ \Delta { p } < 0$ 和 $\Delta p > 0$ 分别代表功率下调和上调功率。

## 2. 3 通算任务负荷灵活性分析

由式（12）和式（15）可推出线程数 CPU频率同时变化时的功率变化：

$$
\Delta p = \omega_ {f _ {1}} ^ {\text { inc }} (n _ {2} - n _ {1}) + \omega_ {n _ {2}} ^ {\text { dyn }} (f _ {2} - f _ {1})\tag{13}
$$

式中： $n _ { 1 }$ 和 $n _ { 2 }$ 分别为原线程数和更改后的线程数 $; f _ { 1 }$ 和 $f _ { 2 }$ 分别为原CPU频率和更改后的CPU频率。

由式（9）和式（12）可知，线程数和 CPU频率的调节能力由 $\omega _ { \mathrm { { F } } } ^ { \mathrm { { i n c } } }$ 与 $\omega _ { \mathrm { N } } ^ { \mathrm { d y n } }$ 共同决定，二者数值越大，对应通算任务可调功率范围越大。

## 3 通算任务性能-能效协同优化调度

基于单服务器用能特性模型（1.2节）与多服务器任务分配分析（1.3节），本章从集群视角研究电价信号驱动下通算任务的灵活性响应与优化调度。以电价曲线作为外部引导信号，在各项约束下，联合优化任务分配、线程及 CPU频率，实现对集群负荷的移峰填谷和性能-能效协同优化，并提升通算负荷参与电力系统灵活性调节的效用。

## 3. 1 基于服务器集群的通算任务的调度策略

基于单服务器用能特性模型可知，在固定CPU频率下通算任务能耗关于线程数存在最优取值，即存在最优线程数n\*使完成任务能耗最小。该结论可用于调度阶段的线程数选取与能效配置（具体推导与表达式见附录B）。

为响应分时电价波动，调度以最小化集群用能成本为目标，促使通算任务尽量向低价时段转移。结合1.3节结论，资源分配应满足：优先选择高算效比服务器执行任务，以降低单位算力能耗；尽量跨服务器并发分配任务以分散负载，提高整体吞吐量，避免资源瓶颈；单服务器需并行多任务时优先组合异构任务，避免同类资源竞争，提升资源利用率并降低性能瓶颈。

## 3. 2 优化模型

## 3. 2. 1 目标函数

调度目标是在满足任务完成时限与性能约束下，利用电价信号引导算力负荷在时间维度上调节，实现调度周期内用能成本最小化。

视电价曲线为驱动信号，调度周期内的电费为：

$$
C ^ {\mathrm{e}} = \sum_ {t = t _ {0}} ^ {T - \delta t} P ^ {\text { avg }} (t) \pi (t) \Delta t\tag{14}
$$

式中： $C ^ { \mathrm { { e } } }$ 为调度周期内总电费 $\div t _ { 0 }$ 为调度起始时间点； $T$ 为调度总时长； $\Delta t$ 为时间粒度；π（t）为t时刻的电价； $P ^ { \mathrm { a v g } } \left( \mathrm { \Omega } t \right)$ 为t时刻起的Δt内集群平均功率。

假设 $\Delta t$ 足够小， $, \Delta t$ 内任务状态不变。 $P ^ { \mathrm { a v g } } \left( \mathrm { \Omega } t \right)$ 由任务运行状态、线程数与CPU频率共同决定。综合可得优化目标函数（功率聚合表达式见附录C）为：

$$
\begin{array}{l} \min \left\{\sum_ {t = t _ {0}} ^ {T - \Delta t} \left(\sum_ {i = 1} ^ {M} P _ {i} ^ {\text { idle }} (f _ {i} (t))\right) \pi (t) \Delta t + \right. \\ \left. \sum_ {t = t _ {0}} ^ {T - \Delta t} \left[ \sum_ {i = 1} ^ {M} \sum_ {j = 1} ^ {J} k _ {i j} (t) c _ {i j} (f _ {i} (t), n _ {i j} (t)) \right] \pi (t) \Delta t \right\} \end{array}\tag{15}
$$

式中： $M$ 为集群服务器数量 $; J$ 为通算任务类型数；$k _ { i j } \left( \mathbf { \boldsymbol { \mathbf { \mathit { t } } } } \right)$ 为 t时刻在服务器 i上运行的任务j数量 $\mathsf { \Omega } _ { \mathsf { j } } f _ { i } \left( t \right)$ 为t时刻服务器i的CPU设置频率 ${ \ ; n _ { i j } } ( t )$ 为t时刻任务 j 在 服 务 器 i 上 的 线 程 数 ，未 运 行 为 0；

$c _ { i j } \big ( f _ { i } ( t ) , n _ { i j } ( t ) \big )$ )为功率系数； $P _ { i } ^ { \mathrm { i d l e } } \left( \ f _ { i } \left( \ t \right) \right)$ 为 CPU 频率为fi(t)时服务器i的空载功率。

## 3. 2. 2 约束条件

1）时间约束。任务均需在其规定时间内完成，表达式为：

$$
t _ {j} ^ {\text { begin }} \leqslant t _ {j} ^ {\text { start }} \leqslant t _ {j} ^ {\text { finish }} \leqslant t _ {j} ^ {\text { end }}\tag{16}
$$

式中： $: t _ { j } ^ { \mathrm { b e g i n } }$ 和 $t _ { j } ^ { \mathrm { e n d } }$ 分别为任务 $j$ 可最早开始和最晚完成时间 $\ ; t _ { j } ^ { \mathrm { s t a r t } }$ 和 $t _ { j } ^ { \mathrm { f i n i s h } }$ 分别为实际开始和完成时间。

2）集群资源约束。线程数和 CPU设置频率取离散可行集合，服务器功率受上下限约束，且部分任务类型在单机存在并发上限，相关表达式如下：

$$
n _ {i j} (t) \in \mathcal {N} _ {i}\tag{17}
$$

$$
f _ {i} (t) \in \mathcal {F} _ {i}\tag{18}
$$

$$
P _ {i} ^ {\min} \leqslant P _ {i} (t) \leqslant P _ {i} ^ {\max}\tag{19}
$$

$$
0 \leqslant k _ {i j} (t) \leqslant k _ {i} ^ {\max}\tag{20}
$$

式中： $\mathcal { N } _ { i }$ 和 $\mathcal { F } _ { i }$ 分别为服务器i所支持的并发线程数和 CPU 频率的集合； $\mathrm { ; } P _ { i } ^ { \mathrm { m a x } }$ 和 $P _ { i } ^ { \mathrm { m i n } }$ 分别为服务器 i功率上限和下限；kmax为任务 $j$ 可同时在服务器 i运行的数量上限。

3）操作约束。调度周期内服务器保持开启。由式（15）及约束式（16）—式（20）可知，本调度优化问题为混合整数线性规划问题，可采用分支定界算法求解，在保证全局最优性的前提下获得调度方案。

## 4 仿真验证

为验证本文所提通算任务用能特性模型的准确性、负荷灵活性及优化调度策略的有效性，本章设计3 类典型算例并展开仿真实验。实验基于 SPECCPU 2017<sup>［34］</sup>基准测试中的整数和浮点型通算任务，平台为 4 台服务器组成的集群，包括 2 台型号为海光 7185（32 核，主频为 2.5 GHz，内存容量为128 GB）和 2 台型号为海光 7285H（64 核，主频为2.5 GHz，内存容量为 256 GB）的服务器，操作系统为Linux系统。仿真聚焦于服务器集群自身的功率与调度行为，不含辅助系统能耗。该集群可视为数据中心算力负载的代表性子系统，相关结论可通过扩展服务器数或机柜规模进行线性推估。

## 4. 1 通算任务负荷用能特性模型准确性分析

基于型号为海光7185的服务器，选择6种浮点型通算任务进行负荷用能特性模型准确性验证。

## 4. 1. 1 通算任务针对线程数的用能特性模型

固定 CPU 频率，对不同通算任务设置线程数$n \in \{ 1 , 2 , 4 , 8 , 1 6 , 3 2$ }进行测量并拟合（1）和式（2）。图 2（a）、（c）显示各任务的拟合决定系数均超过0.95，多数接近0.99，表明所提模型可统一刻画不同任务在线程数变化下的时间与功率响应，具有较强的通用性与解释力。对 n=24进行外推验证，计算基于理论值，并进行 3次独立复现实验，结果如图2（b）、（d）所示。理论点基本落在 3次实测的 95%置信区间内，各任务的平均绝对百分比误差（meanabsolute percentage error，MAPE）均 小 于 8%，多 数小于 5%，表明该模型均具有较好的精度与泛化能力。

## 4. 1. 2 通算任务针对CPU频率的用能特性模型

固 定 线 程 数 的 条 件 下 ，在 CPU 设 置 频 率f∈ { 1 200 MHz，1 600 MHz，2 500 MHz } 下 对 6 类 通算任务进行测量并拟合式（3）和式（4）。结果显示，各任务的拟合决定系数均大于0.95，多数接近0.99。此外，在f=1 585 MHz 处进行外推验证。结果表明，计算值落在或贴近 3次实测的 95% 置信区间，MAPE 均不大于 5%。验证模型形式对 CPU 频率调节下的时长与功率响应同样适用。结果见附录 D。

## 4. 2 通算任务灵活性分析

基于第2章得到的功率上调、下调可行域，本节选取 10种浮点型与整数型通算任务，在排队执行、默认频率与线程数配置下得到基线功率曲线，并据此量化给定任务集合与完成时限约束下服务器集群的瞬时灵活性容量。图 3的结果显示，基线功率在整个响应周期内始终位于上下可行功率曲线包络中。多个时段存在显著上调空间，峰值约为基线的38.5%，下调能力也在大部分时段存在，最大可下调幅度约为基线的 27.8%，说明在不改变任务集合与完成时限的前提下，仅通过调整线程数和CPU频率即可提供可观的上下调灵活性容量。

同时，扩展文献［35］中关于灵活性量化定义，对通算任务灵活性进行灵敏度分析，具体见附录E。

## 4. 3 通算任务优化调度仿真分析

仿真的电价曲线采用国网浙江省电力有限公司发布的 1.5 倍代理购电价格表<sup>［36］</sup>，电压等级设为10 kV。所有实验任务的完成时长限制为 24 h 以内，响应周期为当日 08：30至次日 08：30。本文对大、小两种规模的算例进行分析。

小规模算例包含10种共50个通算任务，每个任务需要在24 h内的规定时间窗口内完成运行。图4为优化调度前后服务器集群的负荷曲线。可以发现，优化调度明显削弱高电价时段的负荷水平，将部分任务平移至低电价时段，并通过调节线程数和CPU频率采用更节能的配置，从而降低集群整体用能，表明通算任务在满足各项约束的同时具备良好的价格响应灵活性。

![](images/2aee5d67acf9610978a09475f2a58b148562baea5f1e627966a60f67c9fdb2a0.jpg)  
!M"R<sup>2</sup>0.999 6 '%R20.998 3 ')R<sup>2</sup>1.000 0 "R<sup>2</sup>0.997 0 ""R<sup>2</sup>0.999 3 )R20.999 4

(a) CPUM(J-3/  
![](images/08afa4d3ff93b03bbbb6cfa5f37f774bdc8f0898db9da009c448735ecc7efe71.jpg)  
" @0 95%4K MAPE !  '  '  " "" )

![](images/abd2fd674acd0990c7b54c034aae24f7ee545fc83f5e8c3fbaec7559e4ee1057.jpg)  
!M"R<sup>2</sup>0.989 9 '% 2 ')R<sup>2</sup>0.957 6 "R<sup>2</sup>0.988 5 ""R<sup>2</sup>0.950 1 )R20.956 0 (c) CPUM(=(-3/

(b) CPUM(J-3/A  
![](images/6650504ab0baa95decc084682970319cb4c3f640cdd61fc721314c6fa578c621.jpg)  
" @0 95%4K MAPE 天气预测任务:爆炸建模任务:天体物理任务： " "" ) (d) CPUM(=(-3/A

图2 通算任务针对线程数的用能特性模型拟合与验证  
Fig. 2 Model fitting and validation of energy-consumption characteristics with respect to thread count for general computing tasks  
![](images/1fb79285b8e5086dc970ab2996413c2fe74a6bd803bf41affcdc76e58f182ebe.jpg)  
K4 3(/W K4P(/W K4(/W上调灵活性:下调灵活性。

图3 通算任务灵活性上调与下调潜力区间  
![](images/8306037729a57973e811a71fc31347e8308c71c3b0587d85a960fb56d19e49f7.jpg)  
图4 小规模算例优化调度前后负荷曲线对比  
Fig. 3 Potential ranges of up-regulation and downregulation load flexibility for general computing tasks  
Fig. 4 Comparison of load curves before and after optimized scheduling in the small-scale case study

图 5 对比了不同情形下的服务器集群用电成本。相较默认调度策略，引入本文优化调度策略后，在满足任务完成约束的前提下，4台服务器的用能成本均下降且接近其空载基值。相对空载的总电费增量由 1.433 元降为 0.353 元，降幅达 75.37%，总用能成本较默认调度策略减少6.50%。证明本策略在不改变任务规模与到达规律的前提下，可有效削减因不合理调度导致的冗余能耗，并在不影响任务处理的前提下显著降低用能成本。

![](images/7f4995f653f9c822a2a2572d54253c6b57b214c9aa31c7e362bec5856a8a28ca.jpg)  
图5 小规模算例各服务器电度电费对比  
Fig. 5 Comparison of energy charges of each server in the small-scale case study

由于篇幅限制，本节仅展示小规模算例，对于大规模算例分析详见附录F。

## 5 结论

在新型电力系统与算力基础设施加速耦合的背景下，本文围绕数据中心通算任务，提出了从用能特性机理建模到调度落地的一体化框架。

首先，构建以线程数与CPU频率为敏感变量的用能特性模型，统一刻画执行任务功率、能耗与完成任务时长之间的定量关系，并扩展至多服务器情景以揭示任务分配策略对能效的耦合影响。其次，基于上述机理提出面向通算任务的负荷灵活性量化方法，明确上调和下调功率的可达区间与可调时间窗口。然后，面向峰谷分时电价构建电价信号驱动的数据中心用电成本最小化协同优化调度模型，实现“任务分配—线程控制—频率调节”的跨层联动。最后，通过仿真结果验证了模型与策略的有效性与经济性：用能特性模型在多类通算任务上的拟合与外推精度均较高，MAPE不高于8%，灵活性评估显示瞬 时 上 调 能 力 可 达 基 线 约 38.5%，下 调 能 力 约27.8%；在小规模与大规模算例中，引入协同优化后，用能成本分别节省约6.50%与7.92%，完成相同任务集合的增量电费削减幅度可达75%与46%左右，服务器的降费区间约为 4.63%-7.46%，体现出在满足任务完成时限与性能的前提下，通算任务可提供可观、可调、可验证的负荷柔性与成本收益。

综上，本文为数据中心以更细粒度参与电价响应与负荷协同提供了可执行的建模与优化路径：一方面，以机理化模型支撑灵活性能力的可量化、可对比与可调度；另一方面，以跨层协同的优化框架，将通算任务从“被动负荷”转化为“可编排的柔性资源”。未来工作将面向更丰富的任务类型与更复杂的异构集群结构，纳入不确定性与实时电力市场机制，进一步探索与储能系统的协同、与电力辅助服务的融合，以及在线学习与自适应控制在大规模生产环境中的应用，以持续释放数据中心在新型电力系统中的灵活性潜力与系统价值。

附录见本刊网络版，点击 http：//www.aeps-info.com/aeps/article/abstract/20251117004，或扫描英文摘要后二维码，可阅读全文。

## 参 考 文 献

［1］International Energy Agency. Electricity 2024： analysis and forecast to 2026［EB/OL］.［2025-11-17］. https：//iea.blob.core. windows. net/assets/18f3ed24-4b26-4c83-a3d2-8a1be51c8cc8/ Electricity2024-Analysisandforecastto2026.pdf.

［2］中国信息通信研究院.数据中心全生命周期绿色算力指数白皮书［R］.北京：中国信息通信研究院，2023.China Academy of Information and CommunicationsTechnology. White paper on green computing power index forfull life cycle of data centers［R］. Beijing： China Academy ofInformation and Communications Technology，2023.

［3］郭亮 .数据中心发展综述［J］.信息通信技术与政策，2023，49（5）：2-8.GUO Liang. Overview of data center development ［J］.Information and Communications Technology and Policy，2023，49（5）：2-8.

［4］中国信息通信研究院.全球数字经济白皮书（2022年）［R/OL］.［2025-11-17］. http：//www.caict.ac.cn/kxyj/qwfb/bps/202212/P020221207397428021671.pdf.China Academy of Information and Communications Technology（CAICT）. Global Digital Economy White Paper （2022）［R/OL］. ［2025-11-17］. http：//www. caict. ac. cn/kxyj/qwfb/bps/202212/P020221207397428021671.pdf.

［5］DEAN J， BARROSO L A. The tail at scale ［J］.Communications of the ACM，2013，56（2）：74-80.

［6］VERMA A，PEDROSA L，KORUPOLU M， et al. Largescale cluster management at google with borg［C］// Proceedings of the Tenth European Conference on Computer Systems， April 21-24，2015， Bordeaux， France.

［7］MATTSON P，CHENG C，COLEMAN C， et al. MLPerf Training Benchmark［EB/OL］. ［2025-11-17］. https：//arxiv. org/abs/1910.01500.

［8］YOO A B，JETTE M A，GRONDONA M. SLURM： simplelinux utility for resource management［C］// 9th InternationalWorkshop， JSSPP 2003， June 24，2003， Seattle， USA.

［9］FEITELSON D G， RUDOLPH L， SCHWIEGELSHOHNU， et al. Theory and practice in parallel job scheduling［C］//IPPS '97 Workshop， April 5，1997， Geneva， Switzerland.

［10］DEAN J， GHEMAWAT S. MapReduce： simplified dataprocessing on large clusters［J］. Communications of the ACM，2008，51（1）：107-113.

［11］CHEN S C，LI Q J，ZHOU M C， et al. Recent advances in collaborative scheduling of computing tasks in an edge computing paradigm［J］. Sensors，2021，21（3）：779.

［12］BALSINI A，PANNOCCHI L，CUCINOTTA T. Modelingand simulation of power consumption and execution times forreal-time tasks on embedded heterogeneous architectures［J］.ACM SIGBED Review，2019，16（3）：51-56.

［13］LEON-VEGA L， TOSATO N， COZZINI S. A

Comprehensive analysis of process energy consumption on multisocket systems with GPUs［EB/OL］. ［2025-11-17］. https：// doi.org/10.48550/arXiv.2409.04941.

［14］GSCHWANDTNER P，KNOBLOCH M，MOHR B， et al. Modeling CPU energy consumption of HPC applications on the IBM POWER ［C］// 2014 22nd Euromicro International Conference on Parallel， Distributed， and Network-Based Processing， February 12-14，2014. Torino， Italy.

［15］PERRON M，CASTRO FERNANDEZ R，DEWITT D， etal. Cackle： analytical workload cost and performance stabilitywith elastic pools ［J］. Proceedings of the ACM onManagement of Data，2023，1（4）：1-25.

［16］KWON G， SHIM Y， CHO K， et al. Real-time taskscheduling and resource planning for IIoT-based flexiblemanufacturing with human – machine interaction ［J］.Mathematics，2025，13（11）：1842.

［17］ALMAAITAH N O， SINGH D E， ÖZDEN T， et al.Performance-driven scheduling for malleable workloads ［J］.The Journal of Supercomputing，2024，80（8）：11556-11584.

［18］MA J H， YAO R Y， ZHANG B C， et al. Data-drivenflexibility capability modeling of Internet data center consideringtask dependency［J］. IEEE Internet of Things Journal，2024，11（14）：24538-24550.

［19］YALAMANCHILI M T，HIREMATH P，MULPURI K. Acomprehensive survey on AI-enhanced CPU scheduling in real-time environments： techniques， challenges， and opportunities［J］. International Research Journal of Engineering andTechnology （IRJET），2024，11（12）：785-794.

［20］GU Y，LIU Z，DAI S， et al. Deep reinforcement learning for job scheduling and resource management in cloud computing： an algorithm-level review［EB/OL］. ［2025-11-17］. https：//doi. org/10.48550/arXiv.2501.01007.

［21］开放数据中心标准推进委员会 .数据中心储能白皮书［R］.北京：开放数据中心标准推进委员会，2019.Open Data Center Committee （ODCC）. Data center energystorage white paper ［R］. Beijing： Open Data CenterCommittee，2019.

［22］ZHANG Y，EKONOMIKA W，ZHANG W. DCAopt： a jointdata center and aggregator optimization framework for demandresponse with workload priority adjustment［J］. SustainableComputing： Informatics and Systems，2024，42：101648.

［23］ZHANG X， YANG T， YAN M， et al. Demand responseparticipation of data centers with QoS guarantees： hierarchicalscheduling and server power capping［C］// IEEE InternationalConference on High Performance Computing （HiPC） ，December 16-19，2020， Pune， India：47-57.

［24］龚向阳，李晓光，张红，等.宽带通信网原理［M］.北京：北京邮电大学出版社，2006.GONG Xiangyang， LI Xiaoguang， ZHANG Hong， et al.Principles of broadband communication networks［M］. Beijing：Beijing University of Posts and Telecommunications Press，2006.

［25］HENNESSY J L， PATTERSON D A. Computerarchitecture： a quantitative approach ［M］. San Francisco，USA： Morgan Kaufmann Publishers Inc.，2022.

［26］BAKHVALOV D. Performance analysis and tuning on modern CPUs［EB/OL］. ［2025-11-17］. https：//faculty. cs. niu. edu/

\~winans/notes/patmc.pdf.

［27］荒井英辅，邵春林，蔡凤鸣.集成电路［M］.北京：科学出版社，2000.ARAI Eisuke， SHAO Chunlin， CAI Fengming. Integratedcircuits［M］. Beijing： Science Press，2000.

［28］Lawrence Livermore National Laboratory. Introduction to parallel computing tutorial［EB/OL］. ［2025-11-17］. https：// hpc. llnl. gov/documentation/tutorials/introduction-parallelcomputing-tutorial.

［29］ADEFEMI T. What every computer scientist needs to know about parallelization［EB/OL］. ［2025-11-17］. https：//arxiv. org/abs/2504.03647.

［30］TU Delft OCW. 4.2.4 Job structure in distributed systems workloads［EB/OL］. ［2025-11-17］. https：//ocw. tudelft. nl/ course-readings/4-2-4-job-structure-in-distributed-systemsworkloads/.

［31］LUO Aijia，CHEN Min，WANG Yi， et al. Load flexibility modeling of CPU-intensive computing tasks in data centers［EB/ OL］. ［2025-11-17］. https：//doi. org/10.36227/techrxiv. 17600 3095.52850256/v1.

［32］LIU Y C，QU H X，CHEN S， et al. Energy efficient task scheduling for heterogeneous multicore processors in edge computing［J］. Scientific Reports，2025，15：11819.

［33］HAHNEL M，AREGA F M，DARGIE W， et al. Applicationinterference analysis： towards energy-efficient workloadmanagement on heterogeneous micro-server architectures［C］//2017 IEEE Conference on Computer CommunicationsWorkshops （INFOCOM WKSHPS） ， May 1-4， 2017.Atlanta， USA.

［34］Standard Performance Evaluation Corporation （SPEC）. SPEC CPU 2017 benchmark suite［EB/OL］.［2025-11-17］. https：// www.spec.org/cpu2017.

［35］STRIANI S，UNTERLUGGAUER T，ANDERSEN P B， et al. Flexibility potential quantification of electric vehicle charging clusters ［J］. Sustainable Energy， Grids and Networks，2024，40：101547.

［36］国网浙江省电力有限公司 .1.5倍代理购电价格表［EB/OL］. ［2025-11-17］. https：//www. sx. gov. cn/art/2024/11/28/art\_ 1229366601\_4199797.html. State Grid Zhejiang Electric Power Co.， Ltd. 1.5x agency electricity purchase price list［EB/OL］.［2025-11-17］. https：// www. sx. gov. cn/art/2024/11/28/art\_1229366601\_4199797. html.

罗艾佳(2002—)，女，博士研究生，主要研究方向：电算协同。E-mail：aimee.aijia@gmail.com

田年丰(1996—)，男，博士，主要研究方向：电算协同、电力系统隐私计算。E-mail：tiannf@mails.tsinghua.edu.cn

陈 敏(1993—)，女，博士，主要研究方向：负荷侧调控，尤其聚焦算力电力协同场景下的算力中心灵活性挖掘。E-mail：minchen@bjtu.edu.cn

郭庆来(1979—)，男，通信作者，博士，教授，博士生导师，主要研究方向：能源互联网、信息物理系统、人工智能应用。E-mail：guoqinglai@tsinghua.edu.cn

（编辑 杨松迎）

# Flexibility Modelling and Optimization for General Computing Task Loads in Data Centres

LUO Aijia， TIAN Nianfeng， CHEN Min， GUO Qinglai

(Department of Electrical Engineering, Tsinghua University, Beijing 100084, China)

Abstract: Against the backdrop of global digital transformation and the accelerated development of artificial intelligence, data centers have become significant loads in power systems. Focusing on general computing tasks with a high workload share and strong interruptibility, this paper proposes a price-signal-guided modeling and optimization method for the load flexibility of general computing tasks, while balancing task performance and energy costs. First, we take thread count and CPU frequency as ke adjustable parameters and establish an energy-consumption characteristic model for a single server that links task execution power and task completion time. We further analyze how different task allocation schemes affect energy efficiency in multi-server scenarios. Based on the above, we quantify load flexibility by deriving the feasible up-regulation and down-regulation power ranges and the corresponding time windows for general computing tasks. Guided by electricity price signals, we develop a performance– energy-efficiency co-optimization model and jointly optimize task allocation, thread count, and CPU frequency to plan the data center energy use across different price periods. The model minimizes operating cost while satisfying task deadlines and server resource constraints. Case studies show that the proposed model accurately characterizes energy-consumption characteristics, and the flexibility assessment confirms substantial regulation potential. The price-based optimized scheduling reshapes the load profile and reduces cost, providing a feasible pathway for data centers to participate in fine-grained power-system flexibility regulation.

This work is supported by Smart-Grid National Science and Technology Major Project (No. 2025ZD0804800).

![](images/9db515a0041360c08326bddf77df87e27ba4cf6df927a962467488763660b967.jpg)

Key words: general computing tasks; data centers; load flexibility; energy-consumption characteristic modeling; optimal scheduling

## 附录 A

## A1 完成任务时长与线程数的关系

根据阿姆达尔定律<sup>［24］</sup>，线程数对加速比的影响为：

$$
S = \frac {T}{T _ {n}} = \frac {n}{n (1 - P) + P}\tag{1}
$$

式中：S为加速比； $; n$ 为线程数；T和 $T _ { n }$ 分别为在单线程和 $n$ 个线程下完成任务时间； $P$ 为该任务可并行比例，满足 $0 \leqslant P \leqslant 1$ O

因此，在CPU频率固定时，完成任务时长与线程数满足以下函数关系：

$$
t _ {\mathrm{F}} (n) = t _ {\mathrm{F}} ^ {\text { fix }} + \frac {\omega_ {\mathrm{F}} ^ {\text { par }}}{n}\tag{2}
$$

式中： $\mathrm { ; F }$ 为固定的CPU频率；t为完成任务时长； ${ \mathrm { ; } } t _ { \mathrm { F } } ^ { \mathrm { f i x } } = T ( 1 - P )$ 为任务中不可并行化的固定开销； $\omega _ { \mathrm { F } } ^ { \mathrm { p a r } } = T P$ 为任务的并行化程度。

## A2完成任务时长与CPU频率的关系

CPU执行时间指应用进程启动后，CPU用于执行计算所花费的绝对时间。其表达式如下<sup>［26］</sup>：

$$
t ^ {\mathrm{CPU}} = I ^ {\mathrm{C}} \times C ^ {\mathrm{PI}} \times t ^ {\mathrm{clock}}\tag{3}
$$

式中 $: t ^ { \mathrm { C P U } }$ 为CPU执行时间； $; I ^ { \mathrm { c } }$ 为总指令数； $C ^ { \mathrm { P I } }$ 为执行每条指令平均时钟周期数； $t ^ { \mathrm { c l o c k } }$ 为时钟周期，即CPU频率f的倒数。

完成任务时长可拆解为由CPU执行时间和与CPU无关的执行时间的和。当线程数固定时，完成任务时长与CPU频率的关系如下：

$$
t _ {\mathrm{N}} (f) = t _ {\mathrm{N}} ^ {\text { const }} + \frac {\omega_ {\mathrm{N}} ^ {\mathrm{CPU}}}{f}\tag{4}
$$

式中：N为固定的线程数； ${ \bf \sf ; } \omega _ { \mathrm { N } } ^ { \mathrm { C P U } } = I ^ { \mathrm { c } } \times C ^ { \mathrm { P I } }$ 为CPU执行耗时系数 $ \vdots t _ { \mathrm { N } } ^ { \mathrm { c o n s t } }$ 为与CPU无关的固定开销。

## A3执行任务功率与CPU频率的关系

服务器功率可分为动态功率和静态功率两部分 $^ { [ 2 7 ] } \mathrm { _ { ~ o ~ } }$ 动态功率表达式为：

$$
p ^ {\mathrm{d}} = C \cdot V ^ {2} \cdot f \cdot \alpha\tag{5}
$$

式中： $: C$ 为负载电容；V为供电电压； $; f .$ 为CPU时钟频率； $; \alpha$ 是翻转率，即电路中每秒钟的开关次数。

由于静态功率与CPU频率基本无关，在线程数固定为N时，服务器系统执行任务功率与CPU频率之间的关系可表达为：

$$
p _ {\mathrm{N}} (f) = p _ {\mathrm{N}} ^ {\mathrm{s}} + \omega_ {\mathrm{N}} ^ {\mathrm{dyn}} \cdot f\tag{6}
$$

式中 $: { \boldsymbol { \phi } } _ { \mathrm { N } } ^ { \mathrm { s } }$ 为静态功率项； $\omega _ { \mathrm { N } } ^ { \mathrm { d y n } }$ 为动态功率系数。

## 附录 B

由正文式(2)和式(3)可得固定CPU频率下，完成任务所需能耗与线程数的函数关系：

$$
Q _ {\mathrm{F}} (n) = \frac {\omega_ {\mathrm{F}} ^ {\text { par }} p _ {\mathrm{F}} ^ {\text { base }}}{n} + t _ {\mathrm{F}} ^ {\text { fix }} \omega_ {\mathrm{F}} ^ {\text { inc }} \cdot n + \gamma^ {\text { const }}\tag{7}
$$

式中： $Q _ { \mathrm { r } }$ 为能耗； $\gamma ^ { \mathrm { c o n s t } } = t _ { \mathrm { F } } ^ { \mathrm { f i x } } \mathcal { P } _ { \mathrm { F } } ^ { \mathrm { b a s e } } + \omega _ { \mathrm { F } } ^ { \mathrm { p a r } } \omega _ { \mathrm { F } } ^ { \mathrm { i n c } }$ 为一固定常数。由式（7）可推导出使能耗最小的最优线程数：

$$
n ^ {*} = \sqrt {\frac {\omega_ {\mathrm{F}} ^ {\text { par }} p _ {\mathrm{F}} ^ {\text { base }}}{t _ {\mathrm{F}} ^ {\text { fix }} \omega_ {\mathrm{F}} ^ {\text { inc }}}}\tag{8}
$$

式中 $: n ^ { * }$ 为最优线程数。

由于线程数为整数，因此理论最优线程数为：

$$
n ^ {\text { opt }} = \arg \min _ {n \in \{\lfloor n ^ {*} \rfloor , \lfloor n ^ {*} \rfloor + 1 \}} Q _ {\mathrm{F}} (n)\tag{9}
$$

式中： $: \lfloor n ^ { * } \rfloor$ 为 n\*的向下取整。

由式（8）可知，通算任务并行化程度越高、不可并行化的固定时间越短、服务器基础功率越高、单核增量功率越小，则理论最优线程数越大。该值同时受任务与服务器特性影响。

## 附录 C

$P ^ { \mathrm { a v g } } \left( t \right)$ 为t时刻起的δt内集群平均功率，其表达式为：

$$
P ^ {\mathrm{avg}} (t) = \sum_ {i = 1} ^ {M} P _ {i} (t)\tag{10}
$$

式中：M为集群服务器数量；P（t）为服务器i在该区间的平均功率。

服务器功率由运行任务、CPU频率、线程数决定。假设各个通算任务产生的增量功率可独立叠加且固定，则服务器i的执行任务功率可表示为：

$$
P _ {i} (t) = P _ {i} ^ {\text { idle }} \left(f _ {i} (t)\right) + \sum_ {j = 1} ^ {J} k _ {i j} (t) \cdot c _ {i j} \left(f _ {i} (t), n _ {i j} (t)\right)\tag{11}
$$

式中 $: J$ 为通算任务类型数； ${ \bf \nabla } ; k _ { i j } \left( \it { \Omega } _ { t } \right)$ 为任务j在服务器i上的运行状态，表示t时刻有 $k _ { i j } \left( \mathbf { \boldsymbol { \mathbf { \mathit { t } } } } \right)$ 个任务j在其上运行；$f _ { i } ( t )$ 为 t 时刻服务器 i 的 CPU 设置频率； $n _ { i j } \left( t \right)$ 为 t 时刻任务j 在服务器 i 上的线程数，未运行为 0；$c _ { i j } \big ( f _ { i } ( t ) , n _ { i j } ( t ) \big )$ )为功率系数，对应到正文式（2）中有 $c _ { i j } ( \ f _ { i } ( \ t ) , n _ { i j } ( \ t ) ) { = } \omega _ { f _ { i } ( t ) } ^ { \mathrm { i n c } } \bullet n _ { i j } ( \ t ) ; P _ { i } ^ { \mathrm { i d e } } ( \ f _ { i } ( \ t ) )$ 为 CPU 频率为f(t)时服务器i的空载功率。

## 附录 D

![](images/5be8fbd6cd777b18a89eb86eadab4ed70151e5e0c3edc2c4f094ca9c119a24e9.jpg)

(a) 固定线程数下完成任务时长-线程数模型拟合  
![](images/dbdd94d729f649c415017f732702ba1d90272cf33307b5fa43ff82389d086366.jpg)  
(b) 固定线程数下完成任务时长-线程数模型误差

![](images/01bdca4ddedbc7d811b7b33834d375c41e58a81e39e36431ca1598f4f711c5f1.jpg)

(c) 固定线程数下执行任务功率-线程数模型拟合  
![](images/351702c742fb30c228ac1f9cd7d6325e955b00160fef3c716232aba183ca278b.jpg)  
(d) 固定线程数下执行任务功率-线程数模型误差  
图D1 通算任务针对CPU频率的用能特性模型拟合与验证  
Fig. D1 Model fitting and validation of energy-  
consumption characteristics with respect to CPU frequency for general computing tasks

## 附录 E

为量化不同完成时限下通算任务的可调节能量潜力，将文献[35]中每小时能量灵活性（hourly energyflexibility,HEF）推广为全时域能量灵活性（total energy flexibility,TEF），以表示在时限内，快速执行策略与延缓执行策略的功率差，即该时限下任务可延迟的总能量。定义如下：

$$
\mathrm{TEF} (T) = \int_ {0} ^ {T _ {\mathrm{d}}} \Delta P (t) \mathrm{d} t\tag{12}
$$

式中： $T _ { \mathrm { d } }$ 为时限； $\Delta P ( t )$ 为快速执行策略与延缓执行策略的功率差。

进一步，以原时限 $T _ { 0 }$ 为基准的灵敏度分析（图E1）显示，TEF随完成时限延迟单调递增：时限从0.5 $T _ { 0 }$ 增至1.5T ，TEF整体增加约2.03倍，表明放宽时限可显著扩展调节能量空间。从增量角度变化来看，随着时限由紧约束区（0.5\~0.7T）向宽松区（1.0\~1.5T）移动，相邻工况之间的TEF边际增量由约0.030 kW·h降至0.008\~0.010 kW·h，呈现出明显的边际收益递减特征，说明完成时限是影响通算任务全时域能量灵活性的关键敏感参数之一。

![](images/58351b5373a21cf68c6b26ffaa2019c97d546ee8d1695e9866eaa84fb6657a41.jpg)  
图E1 通算任务全时域能量灵活性TEF随完成时限比例T/T 变化的灵敏度曲线  
Fig. E1 Sensitivity of the total energy flexibility TEF of computational tasks with respect to the completion deadline ratio T/T

## 附录 F

为验证所提方法在更大规模通算任务集群上的适用性，本算例设置包含19种共166个通算任务，每个任务需在规定窗口内完成运行。图F1给出了大规模任务场景下优化前后服务器集群的功率曲线。与小规模算例相比，任务规模增加后，调度策略对任务的转移与调动变化幅度增大，在保证任务完成时限和性能要求的基础上，将更多负荷从高电价时段转移到低电价时段，并对线程数和CPU频率进行统一规划，服务器集群整体用能得到更大幅度的下降说明所提方法能够在更大规模场景下有效控掘通算任务的灵活性。

![](images/5503722b98be1e06c68988e6462a35b89e7ed7efcf8394d40a3ce6d39ca70dea.jpg)  
图F1 大规模算例优化调度前后负荷曲线对比  
Fig. F1 Load curve comparison before and after optimization for the large-scale case study

图 展示了大规模算例下，三种情形的电度电费对比。图中，两台 服务器优化调度后降费显著，接近空载最低能耗基线；两台7285服务器优化后电费较优化调度前小幅上升约2.41%与1.03%，表明优化策略会对任务的服务器分配进行权衡。对比服务器集群总增量电费发现，优化后为完成任务所产生的增量电费由2.601元降低为1.193元，显著降低了45.87%，相当于默认调度总成本的7.92%。结果表明，本文的优化调度能够有效挖掘节能潜力，在不影响任务处理的前提下实现显著的经济效益。

可见，优化策略虽可能导致部分服务器局部成本微增，但从服务器集群整体来看，总电费支出显著下降，表名本优化调度策略在异构环境下能够有效提升集群能源利用效率与经济性。

![](images/09ec78cdfccadfe00306fef422ec7dcba9a3c98b90e899b8573b39e89207573c.jpg)  
Fig. F2 Comparison of electricity charges for each server in the large-scale case  
图F2 大规模算例各服务器电度电费对比