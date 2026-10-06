DOI：10.13334/j.0258-8013.pcsee.212546 文章编号：0258-8013 (2023) 01-0061-09 中图分类号：TM 73 文献标识码：A

# 区域电网的分省备用容量留取方案(一)：机制设计

蔡帜，戴赛，崔晖，丁强，李宇轩，李强

(电力调度自动化技术研究与系统评价北京市重点实验室(中国电力科学研究院有限公司)，北京市 海淀区 100192)

# Configuration Scheme of Provincial Reserve Capacity in Regional Power Grid (Part I): Mechanism Design

CAI Zhi, DAI Sai, CUI Hui, DING Qiang, LI Yuxuan, LI Qiang

(Beijing Key Laboratory of Research and System Evaluation of Power Dispatching Automation Technology (China Electric Power Research Institute), Haidian District, Beijing 100192, China)

ABSTRACT: Under the traditional dispatching mode, the reserve capacity demand of power system is generally determined according to the planning mode, and the inter-provincial reserve availability is not well considered. With the rapid development of the new energy and power market, this traditional method has been having difficulty meeting the development requirements of future power grid. First, this paper analyzes the current reserve acquisition mode at home and abroad. Then, based on the current standards, the classification and mechanism are discussed, the impact of high proportion of new energy access and spot market construction is analyzed, and the provincial reserve management and the down reserve are discussed. On this basis, based on China's multi-level dispatching mode, the reserve mechanism of regional power grid is proposed, and the reserve varieties, characteristics and relationship in the power market are designed. Considering the impact of high proportion of new energy on the adequacy, the security and flexibility of power grid, the provincial reserve mode of "province-based load reserve reservation and emergency reserve sharing by the whole network" is proposed, and the necessity of down load reserve is analyzed. Finally, based on the auxiliary service market mechanism of regional power grid, considering the uncertainty of new energy and the N-1 reserve re-dispatch scenarios, the joint optimization process of energy and reserve is designed.

KEY WORDS: regional power grid; reserve capacity; new energy; N-1 security; new type power system

摘要：在传统调度模式下，区域电网的分省备用容量一般按照计划模式留取，对省间备用互济的可调用性缺乏考虑，随着新能源和电力市场的快速发展，已难以适应未来电网的发展要求。为此，该文首先分析国内外备用留取方法现状；然后，基于现行标准和各区域管理规定对备用的分类和机制进行探讨，分析高比例新能源接入和现货市场建设对备用容量的影响，探讨分省备用管理特点和各区域负备用留取方案；在此基础上，基于我国的调度模式，设计了区域电网备用容量预留机制，确定电力市场中的备用品种、特点和相互关系，从高比例新能源接入对电网充裕性、安全性、灵活性的影响出发，提出“负荷备用分省预留、事故备用全网共享”的分区备用留取模式，并分析负荷负备用的必要性；最后，基于区域电网辅助服务市场机制，考虑新能源不确定性和事故N-1的备用调用场景约束，设计区域电网的电能与备用联合优化流程｡

关键词：区域电网；备用容量；新能源；N-1 安全；新型电力系统

## 0 引言

对于电力系统来说，应预留一定的备用容量，以应对设备事故、负荷和新能源预测偏差导致的功率缺额，保障系统安全稳定运行。传统区域电网对备用容量预留规定较为简单，一般仅规定各省总备用容量的大小，主要是按照统调负荷比例和最大单机或直流系统容量来制定，另外在省间备用互济方面也缺乏相关制度和经验。近年来，随着大规模新能源的发展和电力现货市场的建设，未来新型电力系统的不确定性将大幅增加，对电网安全运行提出了更高的要求，因此需要制定更为精细化的区域电网备用容量留取机制，才能满足未来新型电力系统的建设，实现全网备用容量经济性和安全性的统一<sup>[1-4]</sup>。

在多区域备用共享机制下，备用资源相对不足的地区可以从其他互联地区获取备用容量支援，有利于提高全网运行的安全性<sup>[5]</sup>。文献[6]主要针对省内市场出清，对比电能量和备用联合优化出清和分别出清的模型，文献[7-9]提出区域互联电网电能量与备用辅助服务联合优化模型，但未考虑地区间的备用互济约束，文献[10]提出大规模风电接入后的分区备用配置方法，文献[11]分析应对电力系统区内阻塞的最小备用容量需求，文献[12]针对事故保护准则，提出一种分区备用模型，文献[13]从电网的可靠性出发，建立考虑旋转备用的安全约束机组组合模型，文献[14-16]在多区域优化调度模型中引入区域备用支援的相关约束来表征区域间的备用共享机制，但以上文献所提方法主要是配置分区备用总量，未充分考虑新能源功率偏差和事故 N-1 后的具体备用调用场景，无法确保区域电网在新能源不确定性和大容量直流事故等场景下的备用可用性。

目前国内外对备用的分类依据多集中于资源的响应时间尺度，较少从备用的用途出发来考虑区域和各省电网备用配置。为此，本文基于国家标准GB/T 38969-2020《电力系统技术导则》(后文简称为《导则》)<sup>[17]</sup>，考虑我国区域备用管理现状，设计了区域电网的分省备用容量留取机制。首先总结国内外的电网备用容量管理模式现状，基于《导则》和各区域备用管理规定，从用途上对备用进行分类，探讨备用来源和相互关系；然后，分析未来高比例新能源接入电网对备用留取的影响，设计应对新能源不确定性和电网事故的分省备用留取机制，并详细分析负荷负备用的必要性；最后，基于国内区域电网和省级协调运作现状，提出区域电网的电能与备用联合优化流程。

## 1 区域电网备用留取现状

## 1.1 国外电网备用容量留取模式

目前，各国电力系统的备用容量管理办法有所区别，但普遍是基于备用资源的响应时间和是否与电网同步来进行分类，如美国的多个区域性电力市场都把备用分为旋转备用与非旋转备用，其中ERCOT、ISO-NE 和 NYISO 在此基础上按照 10min和 30min 响应时间进一步分类<sup>[18-19]</sup>，欧洲电力市场也是按照响应时间把备用分为频率控制备用和频率恢复备用及替代备用<sup>[20]</sup>。

目前，各国市场对备用需求容量一般考虑最大在线发电机组的容量(即最大单次事故)，如CAISO、ERCOT、ISO-NE、NYISO 和 PJM；另外一个普遍考虑因素是取负荷预测的一定比例，如 CAISO 对总备用容量采用事故容量和负荷一定比例的较大者；还有部分区域取固定值，如 MISO 对备用需求量取值 1000MW<sup>[18-19]</sup>；在新能源比例日益升高的趋势下，部分市场如 Irish System、ERCOT 在留取备用考虑了新能源预测功率的一定比例，ERCOT按照调节方向考虑了正备用和负备用<sup>[21-22]</sup>。目前，各国市场实际运行中考虑的主要是留取总量，较少考虑新能源随机性场景和事故场景下的备用可调用性。

在电能量和辅助服务市场优化模式方面，美国PJM、澳大利亚等市场采用电能量和辅助服务市场统一出清的方式，实现电能市场与运行备用市场间的更好的衔接<sup>[18-19]</sup>。PJM 日前市场与实时市场，要求发电商申报其机组运行的物理参数，包括开停参数、额定容量、爬坡速率等，交易出清模型本质上是电能、备用联合出清的安全约束机组组合(security constrained unit commitment，SCUC)和安全 约 束 经 济 调 度 (security constrained economicdispatch，SCED)。欧洲市场普遍采用单独出清的方式<sup>[20]</sup>。为了降低电能市场和备用市场分别出清带来的不利影响，欧洲市场通常将运行备用市场的安排尽可能接近现货市场，意大利和西班牙电力市场在日前电能市场出清后，系统调度运行机构立即运行专门的运行备用市场。而德国则在日前市场的时间范围内，也就是在日前电能市场出清前几分钟购买调频备用。欧洲市场各国内部阻塞较少，可采用单独出清的方式；PJM 的阻塞情况较多，其电能量和备用联合优化的方式更适合我国对大规模资源优化配置的需求。

与大多数国家不同，我国存在“分层分区”的电力调度管理体制，电网安全与备用容量管理在区域、省级调度中心之间各有权责，存在全网及各省的备用需求容量配置、分省间备用的有效调度等问题，不能直接照搬国外的电能量与备用联合出清机制与模型。

## 1.2 国内区域电网备用容量留取模式

长期以来，目前国内备用容量留取方法还是计划留取模式为主，根据各区域电网制定的《运行备用调度管理规定》统一安排。根据各区域管理规定和实际调度方法，总结国内区域现行备用留取方法如表 1 所示，包括各区域备用分类、留取机制、新能源因素、负备用、分省备用管理办法。

从表 1 可以看出，目前在各区域电网的管理规定中，对备用分类、各省电网备用留取容量规定了基本要求。在备用的命名和分类方面，各区域并不统一；在留取机制方面，各区域备用容量需求一般按照统调负荷比例、最大单机容量或者最大直流单(双)极闭锁功率留取，部分直接根据人工经验确定了数值，较为粗略；在应对新能源波动方面，新能源较少的区域没有考虑，新能源较多的区域一般采取固定比例或固定误差区间的方法；在备用的可用性校核方面考虑较少。

表1 现行国内区域电网的分省备用留取方法  
Table 1 Regional power grid reserve capacity access method in China

<table><tr><td>区域电网</td><td>备用分类</td><td>留取机制</td><td>新能源预留备用</td><td>负备用</td><td>分省备用管理</td></tr><tr><td>华中</td><td>运行正备用、运行负备用(15 min级)</td><td>不小于全网最大用电负荷的3%、最严重事故容量</td><td>结合预测值比例预留</td><td>不低于用电负荷的2%</td><td>统一安排、分省校核、集中监控、全网共享</td></tr><tr><td>华北</td><td>旋转备用、30min备用、负备用</td><td>不小于最高负荷的2%、按最严重事故容量留取</td><td>按照预测误差区间预留</td><td>留取一定容量,主要用于调整频率</td><td>分省留取,不足时可申请支援</td></tr><tr><td>华东</td><td>运行正备用、运行负备用(包括10min、30 min级)</td><td>10分钟备用不小于最高负荷2.5%,30min备用不小于最严重事故容量</td><td>未明确规定</td><td>取预测最低负荷的3%</td><td>统一调度,分级管理</td></tr><tr><td>东北</td><td>运行正备用,涵盖负荷备用及事故备用</td><td>不小于最高负荷2%和最严重机组跳闸事故容量</td><td>结合预测值和可信度按比例预留</td><td>未明确规定</td><td>统一留取,不足时可申请支援</td></tr><tr><td>西北</td><td>负荷备用(旋转备用)、事故备用(运行备用)</td><td>负荷备用不小于最大负荷的2%,事故备用不小于最大负荷的10%</td><td>高峰按一定比例纳入可调出力及备用</td><td>未明确规定</td><td>统一调度、分省配置、集中监控、全网共享、省内优先</td></tr><tr><td>西南</td><td>主要考虑旋转备用,涵盖负荷备用及事故备用</td><td>负荷备用按负荷的3%留取,不小于2%,事故备用按最严重事故容量留取</td><td>未明确规定</td><td>未明确规定</td><td>分区预留、全网共享、区内优先、随用随还</td></tr><tr><td>南方</td><td>多时间尺度的负荷备用和事故备用</td><td>不低于该省最大统调负荷的2%~5%</td><td>考虑清洁能源超预期发电的负备用</td><td>原则上应不低于最小统调负荷的3%</td><td>备用不足时向总调申请统一调配支援</td></tr></table>

在未来新型电力系统中，新能源比例大幅增加，大容量直流系统接入，粗放式的备用管理极易造成备用过多或不足，系统备用容量不足可能会导致运行过程中难以平衡负荷及风光功率波动，在紧急状况下甚至还会威胁到电力系统的安全稳定运行；备用容量过多会造成部分火电机组的负荷率大幅下降而偏离最佳运行点，引起整体运行效率的降低，同时受机组启动速度和最小技术出力的限制，火电机组开机过多可能导致负荷低谷时段系统对风光接纳能力不足而引起弃风弃光，从而造成经济成本的提高和资源的浪费。因此，当前的备用管理机制，难以适应新型电力系统安全性和经济性的协调。

## 2 备用容量留取关键问题探讨

## 2.1 备用分类

从表 1 可以看出，我国各区域的备用分类和命名并不统一，但还是有很多共通点。本文基于《导则》和各区域管理规定，通过用途、时间、来源等方面来进行整体分类，如有其他命名如快速备用等可按照其定义归于相应分类中。

根据《导则》，电网备用按照用途可以分为负荷备用、事故备用和检修备用，其中检修备用主要用于中长期规划，本文主要考虑现货市场时间尺度，在此没有考虑；负荷备用为接于母线且立即可以带负荷的系统备用容量，用以平衡瞬间负荷或新能源引起的功率波动与预计之间的偏差；事故备用为电力系统发生事故后在规定时间内可供调用的备用容量。

在实际生产运行中，国内外的调度机构普遍按照响应时间来进行划分，可以分为 10 或 15min 备用、30min 备用，部分省份有 1 或2h 的长时间备用用于启动燃气机组。

其他的分类方式还有：按照提供备用的发电机组状态可以分为旋转备用和非旋转备用，可以按照来源可以分为电源侧备用和负荷侧备用，按照调节方向可以分为正备用和负备用。

## 2.2 新能源对备用留取的影响

新能源大量接入后其不确定性和弱支撑性对电网的充裕性、安全性和灵活性带来了新的挑战，对电网备用容量管理提出了更高要求，主要体现在以下 3 个方面：

1）新能源的不确定性需要电网预留更多负荷备用。随着新能源比例的提高，新能源功率预测偏差会远高于负荷预测偏差，其造成的不平衡功率需要更多的负荷备用容量来应对。

2）新能源的大容量跨区跨省输送增加了电网的不安全性。当大功率直流输电系统发生故障时，直流馈入省份受电功率大幅度失去，需要多省联合支援，在特殊情况下需要专门为特高压直流预留事故备用。

3）新能源占比日益提高，而承担系统调节功能的火电等常规能源占比逐步减少，为了保证电网的灵活性，一方面需要大幅提升火电等常规电源的调节能力，另一方面需要引入储能、抽水蓄能、柔性负荷等更多的灵活性资源。

因此，未来区域电网的备用留取机制需要针对以上几个方面进行设计，保证电网的安全经济运行，同时提高电网的新能源接纳水平。

## 2.3 分省备用管理机制

随着电力市场化改革的稳步推进，未来电力交易品种将逐步由电能向备用、容量等辅助服务扩展，系统备用的分配方式将由计划模式向市场模式过渡。通过备用市场这一资源优化配置手段，使得备用能力受市场驱动被充分调用，从“安排备用”转为“主动备用”，从“本省自备”转为“全网利用”。目前，华中、华东等电网已经建立了备用辅助服务市场，并进入正式试运行。区域电网备用辅助服务市场可作为全国统一电力市场建设体系的一部分，继续发挥探索电力市场实施路径、积累运行经验的积极作用。

现行的分省备用管理机制主要体现在以下方面：

1）目前区域电网一般都采用统一确定备用容量模式，然后通过一定的比例配置方法进行分省配置，在调用和管理上进行统一调度和全网共享。

2）强调“省内优先”，为提高调度效率，优先调用本省的备用，只有在电网功率严重不平衡和紧急事故等本省备用已无法满足电网运行需求的情况下，才申请区域电网备用共享。

3）备用辅助服务市场依据市场出清和机组中标结果，可按月度等周期时间对机组参与备用辅助服务进行结算。

## 3 区域电网备用容量机制设计

## 3.1 基本原则

电力系统备用配置应满足系统运行安全性和经济性的协调统一。一是备用预留总量应满足负荷或新能源引起的功率波动、事故功率缺额需求，且预留备用调用不应受电网安全约束，可在一定时间内有效调出，并持续一段时间；二是备用容量和分布应合理配置，避免电力资源浪费，降低电力系统运营成本。

在未来高比例能源接入下的新型电力系统中，对于负荷备用和事故备用容量的确定，不适合仅使用简单的比例方法来确定，因为新能源占比大，电网的不确定性增加，如果备用容量比例定义小了则危及电网安全，比例大了将大幅影响运行经济性，因此需要通过构建备用调用场景来进行更精细的计算。

## 3.2 备用交易品种和相互关系

## 3.2.1 备用交易品种定义

目前储能、新能源机组、负荷侧资源等新型备用类型越来越受到关注，其中部分资源虽然响应时间快，但不一定与电网同步，调用优先级也不一定高，因此传统的按时间或旋转/非旋转的备用分类方法存在一定的局限性。本文基于国内区域电网运行管理规定和经验总结，根据《导则》从用途的角度设计了区域电网备用交易品种：负荷正备用、负荷负备用、事故备用，具体定义如下：

1）负荷备用是接于母线且立即可以带负荷的系统备用容量，用以平衡瞬间负荷或新能源引起的功率波动与预计之间的偏差。负荷备用按照调节方向分为负荷正备用和负荷负备用。

2）事故备用是电力系统发生事故后在规定时间内可供调用的备用容量。事故备用一般只考虑正备用。

## 3.2.2 不同备用的性质和特点

根据表1总结，对备用的性质和特点归纳如下：

1）负荷备用相对容量较小，对应响应时间尺度为 10 或 15min(国内各区域选择这两个时间尺度)，可包括旋转备用和非旋转备用，主要包括：火电机组、储能、抽水蓄能机组和水电机组等在规定时间内可增发的有功功率。《导则》规定负荷备用容量不小于最大发电负荷的2%\~5%。从表1可以看出目前各区域电网的备用留取比例与此相差不大。

2）从表 1 可以看出，华北等区域备用预留时考虑了负备用，主要是为了增加对机组组合的约束限值，提高开机方式的合理性，而东北等部分区域目前尚未考虑。国内各区域的电网构成和需求不同，对负备用预留容量有不同的标准。

3）因为事故对电网的影响较大，因此事故备用相对需要预留较多，《导则》规定事故备用容量为最大发电负荷的 10%左右，同时不小于系统一台最大机组或馈入最大容量直流的单极(双极)容量，对此数值绝大多数省份单靠自身电网很难达到要求，因此需要进行省间互济才能实现预留足够的事故容量。

由于考虑连锁故障的情况，事故备用包括 10或 15min 事故备用、30min 事故备用，部分地区甚至考虑了 2h事故备用。

10 或 15min 事故备用为 10 或 15min 内在运机组可调用的旋转备用，10或 15min 内具备快速启动能力的机组可调用的非旋转备用，包括：火电机组、储能、抽水蓄能机组、水电机组在规定时间内可调用的有功功率。

30min 事故备用为 30min 内可调用的发电侧备用和负荷侧备用。包括：火电机组、抽水蓄能、水电机组、新能源机组、负荷侧资源、直流可调功率备用在规定时间内可调用的有功功率。

2h 事故备用额外考虑由燃气机组等资源提供的非旋转备用。

为应对多重相继事故冲击，事故备用应能全部调出，不受电网稳定限额约束。发生事故、并调用了事故备用容量后，应在规定时间内恢复备用容量至规定标准。

## 3.2.3 不同备用之间的相互关系

基于国内电源构成和电网运行现状，对于备用交易品种相关关系，主要总结如下：

1）在实际生产中，从电网的经济性出发，负荷备用与事故备用一般可合并留取，即 10 或 15min备用可取 10 或 15min 负荷备用和 10 或 15min 事故备用的较大值。

2）优质的备用可以替代性能较差的备用，10或 15min 备用可以替代 30min 备用，10 或 15min备用、30min 备用可以替代 2h 备用。

3）因为 15min 内可调用的负荷侧资源很少，所以负荷备用和 10 或 15min 事故备用原则上为电源侧备用，而 30min 及以上事故备用可包括电源侧备用和负荷侧备用。

## 3.3 分省备用容量配置

## 3.3.1 整体思路

目前，电力资源大范围调用已成为常态，《导则》规定事故备用需要达到发电负荷的 10%左右，这对于部分省份很难达到，需要通过省间共享机制，更好地实现备用预留的安全性和经济性。

从表 1 可以看出，大部分区域电网对备用进行统一留取管理，采用“分省预留、全网共享”和“省内优先、随用随还”的分省备用留取模式。即某省在备用足够时优先调用本省的备用资源，在备用不足时可采用日前、日内联络线支援、市场交易等模式开展互济。基于此，本文设计通用分省备用容量配置方案如下：

1）省网备用配置原则由所在的区域电网对应的调度机构制定，在备用紧急情况下可由区域电网统一调度使用；

2）省内预留备用应能满足本省负荷正负备用的需求；

3）当发生重大功率缺失(如直流输电系统双极闭锁)而导致省内备用不足时，可申请进行省间互济，通过全网事故备用恢复功率平衡；

4）备用应不受电网稳定限额约束，即满足备用调用后的电网设备和稳定断面不越限；

5）应考虑局部区域的备用可用性，局部区域应根据其对外通道输电能力和本地负荷大小，配置一定容量的本地备用以应对区域内电网的功率缺额。

综合以上设计，可总结主要备用交易品种和配置要求如表 2 所示。

表2 备用交易品种和配置要求  
Table 2 Transactions types and requirements of reserve

<table><tr><td rowspan="2">内容</td><td colspan="2">负荷备用</td><td rowspan="2">事故备用</td></tr><tr><td>正备用</td><td>负备用</td></tr><tr><td>响应时间</td><td>10或15min以内</td><td>10或15min以内</td><td>可以30min或更长</td></tr><tr><td>爬坡约束</td><td>考虑</td><td>考虑</td><td>可不考虑</td></tr><tr><td>来源</td><td>电源侧备用</td><td>电源侧备用</td><td>电源或负荷侧备用</td></tr><tr><td>调用范围</td><td>省内</td><td>省内</td><td>全网</td></tr></table>

## 3.3.2 高比例新能源接入下的备用容量配置

按照《导则》要求，同时考虑 2.2 节提到的新能源对电网充裕性和安全性的影响，在分省备用容量配置上分为 3 个部分：

1）负荷的增长速度和不确定性远低于新能源，因此可以按照《导则》要求，各省预留负荷备用容量不小于最大负荷的 2%\~5%，此处的负荷备用一般指负荷正备用。

2）《导则》规定事故备用容量为最大发电负荷的 10％左右，同时不小于系统一台最大机组或馈入最大容量直流的单极(双极)容量，对此数值绝大多数省份单靠自身电网很难达到要求，因此需要进行全网共享留取。

3）为应对新能源的波动性和不确定性需要电网为预留更多的备用容量，按照《导则》的定义，其属于负荷备用范畴，《导则》规定“风电、太阳能发电等新能源装机较多的地区，需结合新能源出力特性和参与平衡的比例，额外设置一定的负荷备用容量。”目前国内新能源占比小的地区一般未考虑新能源预测误差，部分占比较大的地区已将新能源纳入备用容量计算范围，主要方法包括按新能源预测比例(东北、华中等)和预测误差区间(华北等)。

有必要探索适合高比例新能源接入下的旋转备用容量评估方法，失负荷概率(loss of load proability，LOLP)、失负荷期望时间(loss of load expected time，LOLE) 和 电 量 不 足 期 望 值 (expected energy notsupplied，EENS)等传统可靠性指标一般是考虑机组故障情况下的电网总备用的充裕性<sup>[23]</sup>，而不是针对应对新能源不确定性的负荷备用指标。因此，本文建议采用文献[24]提出的非事故备用满足概率(satisfaction probability of non-emergency reserve，SPN)评估应对新能源随机性的负荷备用容量。

具体计算公式如式(1)所示。

$$
R _ {\mathrm{SPN}} = \operatorname * {P r} (P _ {\mathrm{SR}} \geq P _ {\mathrm{XL}})\tag{1}
$$

式中： $P _ { \mathrm { S R } }$ 表示负荷备用容量； $P _ { \mathrm { X I } }$ 表示新能源预测偏差引起的不平衡功率。

假设新能源机组 i 的预测误差满足正态分布，如式(2)所示。

$$
W _ {i, t} \sim N (0, \sigma_ {i, t} ^ {2})\tag{2}
$$

式中： $W _ { i , t }$ 为新能源机组 i在 t时段的预测误差； $\sigma _ { i , i }$ 为其标准差。

设 $R _ { \mathrm { S P N , m i n } }$ 为电网要求的 SPN 指标最小值，新能源机组 i在 t时段的预测功率为 $w _ { i , t }$ ，则满足 SPN指标要求的负荷正备用和负荷负备用应能应对新能源机组 i 在出力区间 $\dot { \mathbf { \Phi } } w _ { i , t } – \Delta w _ { i , t } , w _ { i , t } – \Delta w _ { i , t } ]$ 的波动，其中 $\Delta w _ { i , t }$ 如式(3)所示。

$$
\Delta w _ {i, t} = \sigma_ {i, t} \Phi^ {- 1} (\frac {R _ {\mathrm{SPN,min}} + 1}{2})\tag{3}
$$

采用备用满足新能源出力置信区间的方法也与华北、华中等地目前的留取方式相符。各省可根据自身的新能源预测误差精度和电网灵活调节能力来设定 $R _ { \mathrm { S P N , m i n } }$ 指标的大小，一般可取 95%左右<sup>[24]</sup>。

以上规定了分省备用容量配置的基本要求，另外从经济性和可用性角度，还应满足以下要求：

4）以上方案仅规定了各省负荷备用容量和全网事故备用容量应留取的总量大小，在各省预留的负荷备用需能应对考虑 SPN 指标形成的新能源出力在区间 $w _ { i , t } – \Delta w _ { i , t } , w _ { i , t } – \Delta w _ { i , t } ]$ 内的各种场景，全网预留的事故备用需能应对各种功率缺失 N-1 事故场景，保证备用的可调用性，实际留取容量应大于或等于以上方案要求的备用容量。

5）考虑到备用留取的经济性，负荷备用和事故备用共享留取。考虑到“省内优先”的原则，各省在实际调度时，无论是负荷、新能源波动还是事故引起的电网功率不平衡情况，都优先调用本省负荷备用。当新能源波动超出 SPN指标预期的出力区间或事故后功率缺额超出负荷备用范围时，出现了本省负荷备用不足的情况下，可调用本省事故备用或向区域电网申请跨省备用支援。

## 3.3.3 负荷负备用交易品种的必要性分析

在新能源占比较低的电网中，当电网频率超过阈值一定时间后，新能源可以脱网，也可以停用火电等常规机组，从此意义上说，并不需要负荷负备用也可以实现电网平衡；但是在新能源占比高的电网中，电网调节能力降低，同时风光出力使峰谷差增大，在低谷时段停用常规机组可能导致剩余开机容量无法应对高峰时段负荷，因此需要考虑引入负荷负备用。

参考各区域电网对负备用的定义，负荷负备用是指以应对负荷向下偏差和新能源超预期发电等情况而预留的机组下调容量：对于火电等常规机组而言，是指其不停机的情况的可下调容量；对于储能等其他快速响应资源，负荷负备用是指接于母线且立即可以充电的备用容量。引入负荷负备用交易品种的作用分析如下：

1）提升电网中灵活性调节资源的重要性，扩展新能源消纳空间。

随着新能源占比不断提高，将逐步取代火电成为提供电量的主体，但考虑到新能源波动性，仍然需要依靠火电、储能等灵活性资源满足电网高峰用电和功率平衡需要。因此，未来火电等资源将更多承担系统调节功能，由电量供应主体向电力供应主体转变，提供高峰备用和低谷调峰服务。灵活性资源包括火电的发电收益可能会逐步缩减甚至为负收益，其生存、盈利模式将由以往的“发电量收益”转变为“发电量收益+备用市场收益+调峰市场收益”。通过引入负荷负备用辅助服务市场机制可以加快灵活性资源的调节功能定位，吸引储能、柔性负荷等新型灵活性资源参与市场，更好地服务于新型电力系统。

2）减少机组频繁启停，提升电网安全水平和调节能力。

在电网实际运行中，在新能源出力较高、波动较大、峰谷差增大时，需安排火电机组大量停机、频繁启停，导致火电开机容量可能无法应对高峰负荷，同时频繁启停增加了机组故障的概率，影响电力供应能力。通过考虑负荷负备用，在新能源出力较高时，火电机组可低负荷运行而不必停机，同时提升电网调节能力，有效应对电网阻塞，提升电网安全水平<sup>[25]</sup>。同时，目前国内部分区域对于考虑新能源消纳的开机方式管理缺乏手段，增加负荷负备用交易品种可以约束机组组合，在部分区域有实际需求。

3）通过市场机制激励，推动火电进行深调改造。

在我国尤其是北方地区，以华北电网为例，火电装机 2.62 亿 kW，占总装机比例 55%，而供热非供热火电机组对应平均最低技术出力分别为53%、45%，其运行特性极大地限制了电力系统灵活性，是新能源消纳困难的首要原因。通过负荷负备用的市场机制激励，增加火电深度调峰改造后收益，推动电网调峰能力提升。以华北电网为例，假设供热机组、非供热机组开展深度调峰改造后最低技术出力达到 20%、30%、40%的比例分别达到40%、30%、30%和 50%、50%、0%，则改造后可提升调节能力 4800 万 kW，相当于增加新能源建设空间 8000 万 kW。

综合以上设计，总结应对高比例新能源对电网影响的备用配置措施如图 1 所示。

## 3.4 电能与备用联合优化流程

国内部分区域电网如华东、华中已建立了省间备用辅助服务市场，可通过市场化手段来实现备用资源的优化配置。辅助服务市场可分为“占而不用”和“又占又用”，具体中标量按照辅助服务市场相关的结算规则进行结算，调用量根据省间备用交易规则计算和结算。

![](images/5ebd320ee9b1badb883ace610c0baa6eb06604ae777f942b9cc2c94bc29fed62.jpg)  
图1 应对高比例新能源对电网影响的备用配置措施  
Fig. 1 Reserve configuration measures to deal with the impact of high proportion of new energy

为了实现对资源的更佳配置，本文建议采用电能与备用的联合优化方法，目前在 PJM 等国外电力市场已经获得广泛的应用，但目前的出清方法一般也是简单采用固定比例的总备用容量方式竞价留取，比较粗略，对于未来新型电力系统不适用，一是不符合我国多级调度模式，二是不能适应新能源高占比的电网。

为了进行精细化的备用优化计算，设计了区域电能量与备用联合优化出清流程，如图 2 所示。主要从下几个方面进行考虑：

1）区域现货市场联合优化出清流程主要是：首先进行优化全网备用的 SCUC 计算，然后确定机组启停后，通过 SCED获得节点电价等出清结果，本文主要研究备用优化，所以重点关注区域电网的电能量和备用的联合 SCUC 优化模型和求解。

2）未来新能源高占比的电力系统中，需要考虑新能源的不确定性，在数据源获取上可以有两种方式：①预测误差置信区间，对应鲁棒优化出清模型；②预测误差概率分布，对应概率优化出清模型，相对而言误差的概率分布统计较为复杂。

3）在区域备用管理上采用“负荷备用分省预留、事故备用全网共享”的方式，负荷备用为 10或 15min 尺度，考虑爬坡约束，事故备用可以为30min 及以上，可不考虑爬坡约束。

4）对备用可用性进行精细化校核，在模型中增加考虑 SPN 指标形成的新能源出力区间内的本省负荷备用调用场景约束，包括基态潮流和无功率缺失N-1 两种情况；增加全网事故备用调用场景约束，为功率缺失N-1 情况。

![](images/97f01f60a252186d8df2bdc0e1b82158f90c0fd31841c7561a43250f50238771.jpg)  
图2 区域电能量与备用联合优化出清流程图  
Fig. 2 Flow chart of joint optimization and clearing of regional electric energy and reserve

## 4 结论

新能源并网规模快速增长，互联电网联系日益紧密，市场化使得区域电网备用留取面临保障电网安全运行和市场有序运作的双重压力。本文从《导则》和国内各区域的备用留取现状出发，设计了通用的精细化区域备用留取机制。通过本机制，能够更好去适应新能源高占比的电力系统的安全经济运行：

1）设计备用预留的类型和相互关系，满足新能源引起的功率波动、事故功率缺额的调用需求；

2）规定了各类备用的留取原则和使用范围，明确了备用的调用规则；

3）通过考虑新能源不确定性和 N-1 事故下的备用调用场景，实现备用容量和分布合理配置，保证备用的可调用性，促进备用资源在互联电网之间的深度互济；

4）设计了市场化手段完成备用资源与电能资源的优化协调，满足电力市场化改革的客观需求。本文提出的备用留取可为实际电网中的分省备用预留方案提供参考。

在后续系列文章中，将按本文所提设计方案，在电力市场环境下考虑新能源不确定性和 N-1 场景，构建考虑分省备用合理预留的电能量和备用联合 SCUC 优化模型，并进行分析和求解。

## 参考文献

[1] 石剑涛，郭烨，孙宏斌，等．备用市场机制研究与实践综述[J]．中国电机工程学报，2021，41(1)：123-134SHI Jiantao，GUO Ye，SUN Hongbin，et al．Review ofresearch and practice on reserve market[J]．Proceedings ofthe CSEE，2021，41(1)：123-134(in Chinese)

[2] 陈国平，董昱，梁志峰．能源转型中的中国特色新能源高质量发展分析与思考[J]．中国电机工程学报，2020，40(17)：5493-5505CHEN Guoping，DONG Yu，LIANG Zhifeng．Analysisand reflection on high-quality development of new energywith Chinese characteristics in energy transition[J]Proceedings of the CSEE，2020，40(17)：5493-5505(inChinese)

[3] CAI Zhi，DAI Sai，ZHAO Kun，et al．Future power grid dispatch and control mode with large-scale clean energy integration in China[C]//IEEE PES Asia-Pacific Power and Energy Engineering Conference．Xi’an，China：IEEE， 2016：1749-1754

[4] XIE Le，CARVALHO P M S，FERREIRA L A F M，et alWind integration in power systems：operational challengesand possible solutions[J]．Proceedings of the IEEE，2011，99(1)：214-232

[5] 王建学，王锡凡，丁晓莺．区域电力市场中的分区备用模型[J]．中国电机工程学报，2006，26(18)：28-33WANG Jianxue，WANG Xifan，DING Xiaoying．Studyon zonal reserve model in power market[J]．Proceedingsof the CSEE，2006，26(18)：28-33(in Chinese)

[6] 曹宇峰，陈启鑫，夏清，等．基于风险预控的多区域电力网络能量-备用联合优化[J]．电网技术，2014，38(8)：2155-2160CAO Yufeng，CHEN Qixin，XIA Qing，et al．Energy-reserve co-optimization in multi-area power systemstowards risk precaution target[J] ． Power SystemTechnology，2014，38(8)：2155-2160(in Chinese)

[7] 杨建林，严正，冯冬涵．考虑分区备用的主能量–备用联合市场均衡模型[J]．电力系统自动化，2009，33(11)：13-17YANG Jianlin，YAN Zheng，FENG Donghan．Equilibriummodel for integrated energy-reserve electricity marketwith regional reserve constraints[J] ． Automation ofElectric Power Systems，2009，33(11)：13-17(in Chinese)

[8] 王延纬，刘凡，丁涛，等．含多分区电力系统能量备用实时优化调度的动态积极集求解算法[J]．西安交通大学学报，2017，51(4)：45-52WANG Yanwei，LIU Fan，DING Tao，et al．Dynamicactive set algorithm for real-time energy-reserve optimaldispatch in multi-zonal power system[J]．Journal of Xian Jiaotong University，2017，51(4)：45-52(in Chinese)

[9] CHEN C L，CHEN Z Y，LEE T Y．Multi-area economic generation and reserve dispatch considering large-scale integration of wind power[J]．International Journal of Electrical Power & Energy Systems，2014，55：171-178

[10] 李姗．含高比例风电互联系统跨区备用共享研究[D]武汉：华中科技大学，2019LI Shan．Research on cross-regional reserve sharing ininterconnected system with high wind power penetration[D] ． Wuhan ： Huazhong University of Science andTechnology，2019(in Chinese)

[11] LYON J D，HEDMAN K W，ZHANG Muhong．Reserve requirements to efficiently manage intra-zonal congestion [J]．IEEE Transactions on Power Systems，2014，29(1)： 251-258

[12] ZHENG Tongxin ， LITVINOV E ． Contingency-based zonal reserve modeling and pricing in a co-optimized energy and reserve market[J] ． IEEE Transactions on Power Systems，2008，23(2)：277-286

[13] AHMADI-KHATIR A，BOZORG M，CHERKAOUI RProbabilistic spinning reserve provision model inmulti-control zone power system[J]．IEEE Transactions onPower Systems，2013，28(3)：2819-2829

[14] ZHOU Ming，WANG Mu，LI Jianfeng，et al．Multi-area generation-reserve joint dispatch approach considering wind power cross-regional accommodation[J] ． CSEE Journal of Power and Energy Systems，2017，3(1)：74-83

[15] MOGO J B，KAMWA I．Improved deterministic reserve allocation method for multi-area unit scheduling and dispatch under wind uncertainty[J]．Journal of Modern Power Systems and Clean Energy，2019，7(5)：1142-1154

[16] 周华锋，胡亚平，聂涌泉，等．区域互联电网电能量与备用辅助服务联合优化模型研究[J]．电网技术，2020，44(3)：991-1000ZHOU Huafeng，HU Yaping，NIE Yongquan，et alCo-optimization model of energy and reserve auxiliaryservice for regional interconnected power grid[J]．PowerSystem Technology，2020，44(3)：991-1000(in Chinese)

[17] 国家市场监督管理总局，国家标准化管理委员会．GB/T38969—2020 电力系统技术导则[S]．北京：中国标准出版社，2020State Administration for Market Regulation ，

Standardization Administration ． GB/T 38969 — 2020 Guide on technology for power system[S]．Beijing： Standards Press of China，2020(in Chinese)

[18] ELLISON J F，TESFATSION L S，LOOSE V W，et al Byrne：a survey of operating reserve markets in U.S. ISO/RTO-managed electric energy regions[EB/OL] Sandia National Laboratories，2016．https://www.sandia. gov/ess-ssl/publications/SAND2012\_1000.pdf

[19] ZHOU Zhi，LEVIN T，CONZELMANN G．Survey of U.S. ancillary services markets[EB/OL]．Chicago，Illinois： Argonne National Laboratory，2016．https://publications. anl.gov/anlpubs/2016/01/124217.pdf

[20] ENTSO：survey on ancillary services procurement and electricity balancing market design[EB/OL] ． 2018 https://docstore.entsoe.eu/Documents

[21] LOWERY C，OMALLEY M．Reserves in stochastic unitcommitment ： an Irish system case study[J] ． IEEETransactions on Sustainable Energy ， 2015 ， 6(3) ：1029-1038

[22] ANDRADE J，BALDICK R，DONG Yingzhang．Analysis of ERCOT regulation-up and regulation-down operationa reserves[C]//2017 IEEE Texas Power and Energy Conference．College Station，USA：IEEE，2017：1-4

[23] 程林，何剑．电力系统可靠性原理和应用[M]．2 版北京：清华大学出版社，2015CHENG Lin，HE Jian．Principles and applications ofpower system reliability[M]．2nd ed．Beijing：TsinghuaUniversity Press，2015(in Chinese)

[24] 刘建涛，朱炳铨，马经纬，等．计及可靠性的日前旋转备用容量评估指标[J]．电网技术，2019，43(6)：2147-2153LIU Jiantao，ZHU Bingquan，MA Jingwei，et al．Studyon evaluation indexes of spinning reserve capacityconsidering reliability in day-ahead schedule[J]．PowerSystem Technology，2019，43(6)：2147-2153(in Chinese)

[25] YANG Yang，BAO Minglei，DING Yi，et al．Impact of down spinning reserve on operation reliability of power systems[J]．Journal of Modern Power Systems and Clean Energy，2020，8(4)：709-718

![](images/21128aa527c486666a26e5b3f7555c96b55d01651426b679502a2f9b2a0ebb59.jpg)  
在线出版日期：2022-05-30。  
蔡帜

收稿日期：2021-10-10。

作者简介：

蔡帜(1985)，男，工学硕士，高级工程师，主要从事电力市场、电力系统调度方面的研究工作，caizhi@epri.sgcc.com.cn。

(责任编辑 邱丽萍)

# Configuration Scheme of Provincial Reserve Capacity in Regional Power Grid (Part I): Mechanism Design

CAI Zhi, DAI Sai, CUI Hui, DING Qiang, LI Yuxuan, LI Qiang (China Electric Power Research Institute)

KEY WORDS: regional power grid; reserve capacity; new energy; N-1 security; new power system

The regulations for reservation of reserve capacity are mainly based on the proportion of the demand and the maximum unit capacity or DC system capacity. Besides, there is a lack of relevant system and experience in inter-provincial mutual aid of reserve. In recent years, with the development of large-scale new energy and the construction of electricity spot market, it is necessary to formulate a more refined reserve capacity reservation mechanism of regional power grid.

Based on the national standard GB/T 38969-2020 Guide on Technology for Power System, the paper designs the province-based reserve capacity reservation mechanism of regional power grid as follows:

## 1) Reserve type.

The paper designs three types of reserve transactions of regional power grid with respect to use: up load reserve, down load reserve and emergency reserve, and specifies the response time, source and mutual substitution relationship of all kinds of reserves.

2) Reserve reservation scheme under access of new energy at a high proportion.

The Satisfaction Probability of Non-emergency

Reserve (SPN) is used to evaluate the load reserve capacity to cope with the randomness of new energy. In addition to specifying the total of load reserve capacity of each province and emergency reserve capacity of the whole power grid, it is necessary to consider the call situation of load reserve under the new energy output range scenario, and the effect of down load reserve on new energy absorption is also discussed.

3) Province-based reserve capacity allocation.

The region-based reserve reservation mode of "province-based load reserve reservation and emergency reserve sharing by the whole network" is put forward.

4) Joint optimization process of energy and reserve.

SCUC calculation is performed to optimize the reserve of the whole power grid, and then clearing results are obtained as shown in Fig. 1. It is necessary to add the province's load reserve call scenario constraints in the new energy output range, including two cases (base case conditions and N-1 without power loss) and emergency reserve call scenario constraints in the whole power grid, namely, N-1 with power loss, so as to ensure the availability of reserve.

![](images/ea02af2368f4f925e59c4d5b230f661b2896bb977a2d98e02f5f8b6163fca63e.jpg)  
Fig. 1 Flow chart of joint optimization and clearing of regional electric energy and reserve