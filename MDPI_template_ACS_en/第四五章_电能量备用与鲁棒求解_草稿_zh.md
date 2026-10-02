# 4 电能量和备用联合优化模型

数据中心的跨区域任务迁移会同时改变迁出、迁入节点的用电功率，进而影响线路潮流和备用调用效果。为此，在第2章数据中心负荷模型和第3章联合体报量报价机制的基础上，参考[蔡帜等（2023）](#ref-cai2023)的电能量与备用联合优化方法，将数据中心虚拟备用纳入网络约束出清模型。

## 4.1 电能量和备用联合优化基本模型

设 $\mathcal N$、$\mathcal G$、$\mathcal L$ 和 $\mathcal A$ 分别为节点、常规机组、受监视线路及区域的集合；$\mathcal G_n$ 和 $\mathcal U_n$ 分别为接入节点 $n$ 的机组和数据中心。根据第2章式（2），数据中心功率由任务处理功率、迁移附加功率和基础功率组成。节点 $n$ 的总负荷表示为

$$
D_{n,t}(x)=D_{\mathrm{other},n,t}
+\sum_{u\in\mathcal U_n}\left[\alpha_{u,t}p_{u,t}(x)+P_{\mathrm{mig},u,t}(x)\right]
+\beta_{n,t},\qquad n\in\mathcal N.\tag{4-1}
$$

式中：$D_{\mathrm{other},n,t}$ 为不含数据中心的其他负荷；$p_{u,t}$ 为任务处理速率；$P_{\mathrm{mig},u,t}$ 为跨中心迁移产生的附加功率；$\beta_{n,t}$ 为节点 $n$ 的数据中心基础功率，没有数据中心时取零。若基础功率已按节点统计，则不再按中心重复计入。各功率变量的单位均为 MW。

设 $x^0$ 为未调用跨中心迁移的运行计划，$x^c$ 为联合体中标后预先确定的迁移调用计划。基态电能量出清采用 $x^0$；虚拟备用容量由 $x^0$ 与 $x^c$ 的功率差确定。考虑机组电能量费用、启动费用及各类备用采购费用，联合优化目标为

$$
\min\ C_{\mathrm{market}}=\sum_{t\in\mathcal T}\left\{
\sum_{g\in\mathcal G}\left[F_g(P_{g,t})+SU_{g,t}
+\left(\lambda_{\mathrm{dir},g,t}^{+}r_{\mathrm{dir},g,t}^{+}+\lambda_{g,t}^{-}r_{g,t}^{-}\right)\Delta t\right]
+\sum_{m\in\mathcal M}\sum_{k=1}^{K_m}\lambda_{m,t}^{k}r_{m,t}^{k}\Delta t\right\}.\tag{4-2}
$$

式中：$F_g(P_{g,t})$ 和 $SU_{g,t}$ 分别为机组电能量费用和启动费用，单位为元；$r_{\mathrm{dir},g,t}^{+}$、$r_{g,t}^{-}$ 分别为机组直接向市场出售的正、负备用容量，$r_{m,t}^{k}$ 为联合体第 $k$ 档的中标容量，单位均为 MW；$\lambda$ 为对应的备用报价，单位为元/MWh。联合体报价已计入目的端机组支撑成本；$R_{\mathrm{gen},g,t}$ 不再作为直接出售的机组备用重复计费。

在新能源预测功率 $\widehat W_{n,t}$ 下，系统功率平衡及机组容量约束分别为

$$
\sum_{g\in\mathcal G}P_{g,t}+\sum_{n\in\mathcal N}\widehat W_{n,t}
=\sum_{n\in\mathcal N}D_{n,t}(x^0),\tag{4-3}
$$

$$
\left\{\begin{aligned}
v_{g,t}P_g^{\min}&\le P_{g,t},\\
P_{g,t}+r_{\mathrm{dir},g,t}^{+}+R_{\mathrm{gen},g,t}&\le v_{g,t}P_g^{\max},\\
P_{g,t}-r_{g,t}^{-}&\ge v_{g,t}P_g^{\min},\\
0\le r_{\mathrm{dir},g,t}^{+}&\le\overline R_{g,t}^{+},\quad
0\le r_{g,t}^{-}\le\overline R_{g,t}^{-},\quad R_{\mathrm{gen},g,t}\ge0.
\end{aligned}\right.\tag{4-4}
$$

式中，$v_{g,t}$ 为机组开停机状态；$R_{\mathrm{gen},g,t}$ 沿用第三章式（12），表示联合体从现有备用机组购买的支撑容量，而非专门设置的机组。直接出售的备用和联合体支撑共同占用同一机组的可用裕度。机组爬坡、最小开停机时间和备用响应能力参照蔡帜等（2023）式（8）—（11），爬坡率乘以 $\Delta t$ 后得到每时段可调功率。本文不设置事故备用。

设 $G_{l,n}$ 为节点 $n$ 对线路 $l$ 的功率转移分布因子，$G_{\mathrm{tie},j,n}$ 为节点 $n$ 对联络断面 $j$ 的功率转移分布因子。基态节点净注入及线路潮流约束为

$$
I_{n,t}^{0}=\sum_{g\in\mathcal G_n}P_{g,t}
+\widehat W_{n,t}-D_{n,t}(x^0),\qquad
\underline F_l\le\sum_{n\in\mathcal N}G_{l,n}I_{n,t}^{0}
\le\overline F_l,\quad l\in\mathcal L,\tag{4-5}
$$

$$
\sum_{n\in\mathcal N}G_{\mathrm{tie},j,n}I_{n,t}^{0}
=F_{\mathrm{sch},j,t},\qquad j\in\mathcal J_{\mathrm{sch}}.\tag{4-6}
$$

式中：$\underline F_l$ 和 $\overline F_l$ 为线路潮流下、上限；$F_{\mathrm{sch},j,t}$ 为联络断面计划功率。式（4-6）仅适用于具有固定交易曲线的断面。式（4-3）保证各节点净注入之和为零。式（4-3）—（4-6）分别在蔡帜等（2023）式（2）—（6）、（12）—（13）的基础上，以式（4-1）的可调数据中心负荷替代固定负荷。

## 4.2 分区负荷备用约束

参照蔡帜等（2023）的分区备用留取方法，设 $D_{a,t}^{+}$ 和 $D_{a,t}^{-}$ 分别为区域 $a$ 的正、负负荷备用需求。数据中心下调负荷可提供正备用；本文所考虑的单向任务迁移不提供负备用。区域备用需求约束为

$$
\sum_{g\in\mathcal G_a}r_{\mathrm{dir},g,t}^{+}
+\sum_{m\in\mathcal M_a}\sum_{k=1}^{K_m}r_{m,t}^{k}
\ge D_{a,t}^{+},\qquad
\sum_{g\in\mathcal G_a}r_{g,t}^{-}\ge D_{a,t}^{-}.\tag{4-7}
$$

式中：$\mathcal M_a$ 为向区域 $a$ 提供虚拟备用的联合体集合。一个联合体由数据中心运营商与参与服务的火电机组运营商组成；同一数据中心运营商可拥有多个迁出和迁入中心，机组运营商可提供一台或多台机组。联合体中标容量由迁移完成时间、链路带宽、队列、任务截止时间、源端净负荷削减及目的端机组支撑共同决定。对联合体的阶梯报价，采用如下中标容量约束：

$$
0\le r_{m,t}^{k}\le \chi_{m,t}^{k}\Delta R_{m,t}^{k},\qquad
\chi_{m,t}^{k+1}\le \chi_{m,t}^{k},\qquad \chi_{m,t}^{k}\in\{0,1\},\tag{4-8}
$$

式中：$\Delta R_{m,t}^{k}$ 为联合体 $m$ 第 $k$ 档的容量上限；$\chi_{m,t}^{k}$ 为该档是否开放的二元变量，末档之后取 $\chi_{m,t}^{K_m+1}=0$。若规定必须依次满额中标，还应施加 $r_{m,t}^{k}\ge \chi_{m,t}^{k+1}\Delta R_{m,t}^{k}$。各档中标容量之和不得超过迁移计划的可兑现容量。为避免任务到达偏差导致备用容量不足，对任一任务样本 $e=0,\ldots,L$，有

$$
\sum_{m\in\mathcal M_a}\sum_k r_{m,t}^{k}
\le\sum_{u\in\mathcal U_a}\left[
P_{\mathrm{DC},u,t,e}(x^0)-P_{\mathrm{DC},u,t,e}(x^c)
\right],\quad e=0,\ldots,L.\tag{4-8a}
$$

式中：$\mathcal U_a$ 为区域 $a$ 提供虚拟备用的数据中心集合，每个物理中心在集合中仅计入一次；$P_{\mathrm{DC},u,t,e}(x^0)$ 和 $P_{\mathrm{DC},u,t,e}(x^c)$ 分别为同一样本下中心 $u$ 在无迁移和迁移调用计划中的功率。式（4-8a）限制区域所有联合体的中标总量不超过可兑现的净负荷削减总量。无迁移功率由既定运行基线给出，不作为提高申报容量的自由变量；预先承诺的迁移任务量在各样本下均不得超过可用任务量。

迁移任务到达目的区域后，其处理及接收恢复增加当地负荷。沿用第三章式（11）—（12）的符号，目的端机组支撑容量满足

$$
R_{\mathrm{consume}}^{j}(t;\xi_e)\le\sum_{g\in G_j}R_{\mathrm{gen},g,t},\qquad e=0,\ldots,L,\qquad
P_{g,t}+r_{\mathrm{dir},g,t}^{+}+R_{\mathrm{gen},g,t}
\le v_{g,t}P_g^{\max},\quad g\in G_j.\tag{4-9}
$$

队列可使迁入任务晚于到达时段处理，因此在样本约束中以实际功率差计算目的端新增负荷：

$$
R_{\mathrm{consume}}^{j}(t;\xi_e)
=\left[\sum_{v\in V_j}\bigl(
P_{\mathrm{DC},v,t,e}(x^c)-P_{\mathrm{DC},v,t,e}(x^0)
\bigr)\right]_+,\qquad [z]_+=\max\{z,0\}.\tag{4-9a}
$$

式（4-9a）沿用第三章的目的端负荷名称，并以实际处理时段校验机组支撑容量；当迁入任务在到达时段全部处理且其他处理计划不变时，退化为第三章式（11）的名义表达。在线性子问题中，可用 $R_{\mathrm{consume}}^{j}(t;\xi_e)\ge0$ 及其不小于括号内功率差的约束，与式（4-9）的上界联合表示容量可行性。式（4-9）与式（4-4）共同限制同一机组的容量占用。$R_{\mathrm{gen},g,t}$ 的费用已进入联合体报价，直接出售的 $r_{\mathrm{dir},g,t}^{+}$ 则按机组报价计费。不能在响应窗口内完成的迁移不计入即时备用。

## 4.3 应对新能源波动的负荷备用调整场景

设 $\omega_{n,t}$ 为节点 $n$ 的新能源预测误差，$\Omega_{a,t}$ 为区域 $a$ 的误差总量。参考蔡帜等（2023）的仿射调整方法，机组 $g$ 以系数 $\mu_{g,t}$ 分担所在区域的功率偏差，且满足

$$
\Omega_{a,t}=\sum_{n\in\mathcal N_a}\omega_{n,t},\qquad
\sum_{g\in\mathcal G_a}\mu_{g,t}=1,\qquad
0\le\mu_{g,t}\le v_{g,t}.\tag{4-10}
$$

对任务到达样本 $e$，令 $s=0$ 表示无迁移基线，$s=c$ 表示迁移调用状态。两状态使用相同的基态出力 $P_{g,t}$、新能源分担系数 $\mu_{g,t}$ 和新能源误差 $\omega$，但允许各自的连续处理及机组调整 $\delta_{g,t,e}^{s,\xi}$。机组实际出力为

$$
P_{g,t,e}^{s}(\omega)
=P_{g,t}+\delta_{g,t,e}^{s,\xi}
-\mu_{g,t}\Omega_{a(g),t},\qquad s\in\{0,c\}.\tag{4-11}
$$

式中，$a(g)$ 为机组 $g$ 所属的区域。无迁移状态仅能调用直接购入的正备用；迁移调用状态还可使用联合体购买的目的端支撑容量。相应调用限值、实际出力及爬坡约束分别为

$$
-r_{g,t}^{-}\le
\delta_{g,t,e}^{s,\xi}-\mu_{g,t}\Omega_{a(g),t}
\le r_{\mathrm{dir},g,t}^{+}+\mathbf 1_{\{s=c\}}R_{\mathrm{gen},g,t},
\quad s\in\{0,c\},\ \omega\in\mathcal W_t.\tag{4-11a}
$$

$$
\left\{\begin{aligned}
v_{g,t}P_g^{\min}&\le P_{g,t,e}^{s}(\omega)\le v_{g,t}P_g^{\max},\\
-RD_g\Delta t&\le P_{g,t,e}^{s}(\omega)-P_{g,t-1,e}^{s}(\omega)
\le RU_g\Delta t.
\end{aligned}\right.\quad s\in\{0,c\}.\tag{4-11b}
$$

$RU_g$、$RD_g$ 分别为机组每小时向上、向下爬坡限值（MW/h）。式（4-11a）计及同时发生的新能源偏差和任务迁移，式（4-11b）对实际出力施加容量及跨时段爬坡约束。两状态的功率平衡及线路安全约束为

$$
\sum_{g\in\mathcal G}P_{g,t,e}^{s}(\omega)
+\sum_{n\in\mathcal N}(\widehat W_{n,t}+\omega_{n,t})
=\sum_{n\in\mathcal N}D_{n,t,e}(x^{s}),\quad s\in\{0,c\}.\tag{4-12}
$$

$$
\underline F_l\le
\sum_{n\in\mathcal N}G_{l,n}\left[
\sum_{g\in\mathcal G_n}P_{g,t,e}^{s}(\omega)
+\widehat W_{n,t}+\omega_{n,t}-D_{n,t,e}(x^{s})
\right]\le\overline F_l,
\quad l\in\mathcal L,\ s\in\{0,c\}.\tag{4-13}
$$

式中，$D_{n,t,e}(x^{s})$ 包括样本 $e$ 下的任务处理功率和迁移额外功率。式（4-12）—（4-13）对每个任务样本及允许的新能源误差成立。机组可根据新能源误差调整出力；跨中心任务迁移须提前完成，不作为即时自动发电控制资源。

## 4.4 应对输电阻塞的负荷备用调整场景

输电阻塞不改变网络拓扑，因此基态与调用态采用相同的功率转移分布因子。对于同一任务到达样本，以 $x^0$ 表示无跨中心迁移的可行运行计划，以 $x^c$ 表示调用已准备的任务迁移及目的端支撑的运行计划。两种计划的节点负荷差为

$$
\Delta I_{\mathrm{DC},n,t,e}
=-\sum_{u\in\mathcal U_n}\left[
P_{\mathrm{DC},u,t,e}(x^c)
-P_{\mathrm{DC},u,t,e}(x^0)\right].\tag{4-14}
$$

迁出节点的注入增量由任务处理负荷下降及发送设备附加功率共同决定；迁入节点还需计入处理和接收恢复功率。对同一 $(e,\omega)$，机组由无迁移状态转入调用状态的出力变化定义为

$$
\Delta P_{g,t,e}^{c}
=P_{g,t,e}^{c}(\omega)-P_{g,t,e}^{0}(\omega)
=\delta_{g,t,e}^{c,\xi}-\delta_{g,t,e}^{0,\xi}.\tag{4-14a}
$$

第二个等号成立的条件是两状态采用相同的 $P_{g,t}$、$\mu_{g,t}$ 和 $\omega$。两组 $\delta$ 均由式（4-11a）—（4-13）及相应任务约束决定。对忽略网损的直流潮流模型，调用增量平衡及线路限额为

$$
\sum_{n\in\mathcal N}\left[
\Delta I_{\mathrm{DC},n,t,e}
+\sum_{g\in\mathcal G_n}\Delta P_{g,t,e}^{c}
\right]=0.\tag{4-15}
$$

$$
\underline F_l\le F_{l,t,e}^{0}(\omega)
+\sum_{n\in\mathcal N}G_{l,n}\left[
\Delta I_{\mathrm{DC},n,t,e}
+\sum_{g\in\mathcal G_n}\Delta P_{g,t,e}^{c}
\right]\le\overline F_l.\tag{4-16}
$$

式中，$F_{l,t,e}^{0}(\omega)$ 为同一任务样本与新能源误差下的无迁移参考潮流。式（4-15）由两状态的式（4-12）相减得到，不表示任务迁移与新能源波动分时发生。无迁移参考须为预调度后的可行状态；迁移调用还须满足第 2 章的到达时段和截止约束。若计及网损，式（4-15）的右端应改为两状态网损之差，线路模型也需相应扩展。

# 5 鲁棒方法转化与求解流程

## 5.1 新能源不确定集与任务样本

采用箱式集合表示新能源出力预测误差：

$$
W_{\mathrm{actual},n,t}=\widehat W_{n,t}+\omega_{n,t},\qquad
\boldsymbol\omega_t\in\mathcal W_t
=\prod_{n\in\mathcal N_{\mathrm{RE}}}
[\underline\omega_{n,t},\overline\omega_{n,t}].\tag{5-1}
$$

式中，$\mathcal N_{\mathrm{RE}}$ 为新能源接入节点集合，$\omega$ 及其上下界的单位均为 MW。该式与蔡帜等（2023）式（29）—（30）的预测偏差定义相对应。任务到达误差另以样本 $\xi_e$ 表示，$e=1,\ldots,L$；其截止未完成量 $H_e(x)$ 以任务为单位，并按前述 CVaR 模型计算。对每个任务样本，电网约束均须在新能源箱式集合内成立，无须设定两类误差的联合概率分布。

## 5.2 备用调用与网络约束的鲁棒对应式

记区域新能源误差的上下界为 $\underline\Omega_{a,t}=\sum_{n\in\mathcal N_a\cap\mathcal N_{\mathrm{RE}}}\underline\omega_{n,t}$ 和 $\overline\Omega_{a,t}=\sum_{n\in\mathcal N_a\cap\mathcal N_{\mathrm{RE}}}\overline\omega_{n,t}$。由于 $\mu_{g,t}\ge0$，式（4-11a）对箱式集合内所有误差成立，当且仅当

$$
\left\{\begin{aligned}
\delta_{g,t,e}^{s,\xi}-\mu_{g,t}\underline\Omega_{a(g),t}
&\le r_{\mathrm{dir},g,t}^{+}+\mathbf 1_{\{s=c\}}R_{\mathrm{gen},g,t},\\
\delta_{g,t,e}^{s,\xi}-\mu_{g,t}\overline\Omega_{a(g),t}
&\ge-r_{g,t}^{-}.
\end{aligned}\right.\quad s\in\{0,c\}.\tag{5-2}
$$

式（5-2）以区域误差的两个端点检验机组备用调用量。令 $n(g)$ 为机组 $g$ 的接入节点，$a(n)$ 为节点 $n$ 所属区域。线路 $l$ 对节点 $n$ 的新能源误差的净潮流灵敏度单独定义为

$$
A_{l,n,t}=G_{l,n}
-\sum_{g\in\mathcal G_{a(n)}}G_{l,n(g)}\mu_{g,t},
\quad l\in\mathcal L,\ n\in\mathcal N_{\mathrm{RE}}.\tag{5-3}
$$

第一项是新能源在节点 $n$ 增加 1 MW 注入的直接潮流影响；第二项是同一区域机组按参与系数降低出力的影响。两状态各自的不含新能源误差的参考潮流及实际潮流为

$$
\left\{\begin{aligned}
F_{l,t,e}^{\xi,s}
&=\sum_{n\in\mathcal N}G_{l,n}\left[
\sum_{g\in\mathcal G_n}(P_{g,t}+\delta_{g,t,e}^{s,\xi})
+\widehat W_{n,t}-D_{n,t,e}(x^s)\right],\\
F_{l,t,e}^{s}(\omega)
&=F_{l,t,e}^{\xi,s}
+\sum_{n\in\mathcal N_{\mathrm{RE}}}A_{l,n,t}\omega_{n,t}.
\end{aligned}\right.\quad s\in\{0,c\}.\tag{5-3a}
$$

式（4-13）对所有 $\omega\in\mathcal W_t$ 成立的线路上、下限条件分别为

$$
F_{l,t,e}^{\xi,s}
+\sum_{n\in\mathcal N_{\mathrm{RE}}}\max\{A_{l,n,t}\underline\omega_{n,t},
A_{l,n,t}\overline\omega_{n,t}\}
\le\overline F_l,\quad s\in\{0,c\},\tag{5-4}
$$

$$
F_{l,t,e}^{\xi,s}
+\sum_{n\in\mathcal N_{\mathrm{RE}}}\min\{A_{l,n,t}\underline\omega_{n,t},
A_{l,n,t}\overline\omega_{n,t}\}
\ge\underline F_l,\quad s\in\{0,c\}.\tag{5-5}
$$

式（5-3）—（5-5）对应蔡帜等（2023）最坏情况潮流转化的紧凑形式。实施时对每项最大值、最小值引入线性辅助变量；若 $\mu_{g,t}$ 为决策变量，$A_{l,n,t}$ 对它保持仿射关系。式（4-16）的调用态增量潮流须与式（5-5）采用同一个任务样本、同一个新能源误差及相同的网络参数；式（5-4）—（5-5）直接对两状态校验，避免遗漏同时发生的波动和迁移。联络线交易曲线用于基态计划，其误差下运行限额另按同样方法校验。

## 5.3 多割 Benders 联合求解

在备用报量提交前确定迁移路径、迁移量、带宽和到达时段，并在全部任务样本下使用同一计划。主问题的共同决策记为 $X$，包括机组启停、基态出力、备用中标容量、参与系数、迁移和带宽计划。若离散到达时段取决于带宽，在主问题预先枚举可行的带宽与到达时段组合，使样本子问题仅含连续变量。对于尚未观察到的任务批次，主问题另设共同历史处理量 $\bar p_{u,t,\nu}^{c}$，其中 $\nu$ 为已观察到的任务到达信息。固定迁移量在每个样本下均不得超过当时可用的任务量。

设 $q_e$ 为样本 $e$ 的截止损失下界，$\eta$ 为 VaR 分位阈值，$z_e$ 为非负超额损失。令 $\mathcal C_{\mathrm{opt},e}$、$\mathcal C_{\mathrm{fea},e}$ 分别为已生成的最优性割与可行性割集合。主问题写为

$$
\begin{aligned}
(\mathrm{MP})\quad\min_{X,\eta,\boldsymbol z,\boldsymbol q}\quad
&C_{\mathrm{market}}(X)\quad\text{见式（4-2）}\\
\mathrm{s.t.}\quad
&X\text{ 满足式（4-3）—（4-8）、（4-10）的共同决策约束},\\
&X\text{ 满足第 2 章式（1）、（5a）、（7a）、（20）的固定迁移与报量约束},\\
&z_e\ge q_e-\eta,\quad z_e\ge0,\quad q_e\ge0,\quad e=1,\ldots,L,\\
&\eta+\frac{1}{(1-\theta)L}\sum_{e=1}^{L}z_e\le\psi,\\
&q_e\ge\pi_{e,j}^{\mathsf T}(b_e-T_eX),\quad j\in\mathcal C_{\mathrm{opt},e},\\
&\rho_{e,j}^{\mathsf T}(b_e-T_eX)\le0,\quad j\in\mathcal C_{\mathrm{fea},e}.
\end{aligned}\tag{5-6}
$$

式（4-8a）中的逐样本可兑现容量在固定 $X$ 后由子问题校验。主问题给出的机组、迁移和处理共同决策不得因样本不同而重新选择。$q_e$ 通过迭代生成的割逼近样本子问题最优损失；$z_e$ 与 $\eta$ 构成式（22c）的 CVaR 约束，$\psi$ 的单位为任务。

给定 $X$，样本 $e$ 的子问题覆盖全部调度时段，以截止未完成任务量为目标：

$$
\begin{aligned}
(\mathrm{SP}_e)\quad Q_e(X)=\min_{Y_e}\quad
&H_e=\Delta t\sum_{u\in U}\sum_{\tau=t_0}^{t_D}
\left[a_{u,\tau}(\xi_e)-p_{u,\tau,e}^{c}\right]\\
\mathrm{s.t.}\quad
&\text{第 2 章式（3c）—（3e）、（4）、（5c）的队列守恒、名义截止及处理上限},\\
&\text{第 2 章式（5a）、（7a）—（13）、（15）—（19）的迁移到达与可兑现约束},\\
&\text{式（4-8a）—（4-9a）、（4-11）—（4-11b）、（4-12）—（4-16）的两状态负荷、出力、平衡及线路约束},\\
&\text{式（5-2）、（5-4）—（5-5）的新能源鲁棒对应式},\\
&\text{无迁移处理量与共同历史处理量满足式（5-7a）};\\
& H_0=0\quad\text{仅当 }e=0\text{ 为名义样本时}.
\end{aligned}\tag{5-7}
$$

$Y_e$ 包含样本可调整的连续处理量、队列余量、机组调整量及损失变量 $H_e$；目标中的到达任务量通过 $H_e$ 的定义等式保留在子问题中。名义样本 $e=0$ 单独校验截止清零，不计入上式 $e=1,\ldots,L$ 的 CVaR 等权样本。为防止无迁移基线被任意抬高，并保证子问题按样本分解，施加

$$
p_{u,t,e}^{0}=\bar p_{u,t,e}^{0},\qquad
p_{u,t,e}^{c}=\bar p_{u,t,\nu_t(e)}^{c},\qquad e=0,\ldots,L.\tag{5-7a}
$$

式中，$\bar p_{u,t,e}^{0}$ 为按同一样本的无迁移基线规则预先确定的处理量，$\nu_t(e)$ 为样本 $e$ 在时段 $t$ 已观察到的任务到达历史。无迁移状态令全部迁移量为零，调用状态采用主问题固定的迁移量；两状态分别执行第 2 章的任务守恒。具有相同历史的样本共用一个主问题处理变量；任务到达并使历史分支不同后，可选择不同的处理量。风险损失和网络节点负荷使用同一处理计划。

将子问题的等式拆成两侧不等式，对无界符号的连续变量作正负分解，可整理为 $W_eY_e\ge b_e-T_eX$、$Y_e\ge0$，目标 $c_e^{\mathsf T}Y_e=H_e$。因此，到达任务量的常数项包含在 $b_e$ 中。若对偶最优解为 $\pi_{e,j}$，或不可行极射线为 $\rho_{e,j}$，则分别向主问题加入

$$
q_e\ge\pi_{e,j}^{\mathsf T}(b_e-T_eX),\qquad
\rho_{e,j}^{\mathsf T}(b_e-T_eX)\le0.\tag{5-8}
$$

逐次求解主问题和每个任务样本的子问题，直到采购目标上下界之差达到设定容差。该多割 Benders 方法参考 [Laporte 与 Louveaux（1993）](#ref-laporte1993) 及 [Noyan（2012）](#ref-noyan2012)，并针对跨时段队列和 CVaR 约束调整。若样本实现后还允许改变迁移路径、带宽或离散到达时段，子问题将含整数变量，式（5-8）的线性对偶割便不再直接适用。

本模型需补充节点拓扑、PTDF、机组参数、新能源误差区间和任务样本后重新求解，才能评价新增约束对容量、潮流及采购费用的影响。

## 参考文献

<a id="ref-cai2023"></a>蔡帜，丁强，崔晖，戴赛，李强，李宇轩．2023．区域电网的分省备用容量留取方案（二）：优化模型．*中国电机工程学报*，43(3)：1037–1047．[DOI: 10.13334/j.0258-8013.pcsee.212547](https://doi.org/10.13334/j.0258-8013.pcsee.212547)。

<a id="ref-laporte1993"></a>Laporte, Gilbert, and François V. Louveaux. 1993. “The Integer L-Shaped Method for Stochastic Integer Programs with Complete Recourse.” *Operations Research Letters* 13(3): 133–142. [DOI: 10.1016/0167-6377(93)90002-X](https://doi.org/10.1016/0167-6377(93)90002-X).

<a id="ref-noyan2012"></a>Noyan, Nilay. 2012. “Risk-Averse Two-Stage Stochastic Programming with an Application to Disaster Management.” *Computers & Operations Research* 39(3): 541–559. [DOI: 10.1016/j.cor.2011.03.017](https://doi.org/10.1016/j.cor.2011.03.017).
