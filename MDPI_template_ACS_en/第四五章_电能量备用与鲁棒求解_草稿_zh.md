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
+\left(\lambda_{g,t}^{+}r_{g,t}^{+}+\lambda_{g,t}^{-}r_{g,t}^{-}\right)\Delta t\right]
+\sum_{m\in\mathcal M}\sum_{k=1}^{K_m}\lambda_{m,t}^{k}r_{m,t}^{k}\Delta t\right\}.\tag{4-2}
$$

式中：$F_g(P_{g,t})$ 和 $SU_{g,t}$ 分别为机组电能量费用和启动费用，单位为元；$r_{g,t}^{+}$、$r_{g,t}^{-}$ 分别为机组直接向市场出售的正、负备用容量，$r_{m,t}^{k}$ 为联合体第 $k$ 档的中标容量，单位均为 MW；$\lambda$ 为对应的备用报价，单位为元/MWh。联合体报价已计入目的端机组支撑成本；$R_{\mathrm{gen},g,t}$ 不再作为直接出售的机组备用重复计费。

在新能源预测功率 $\widehat W_{n,t}$ 下，系统功率平衡及机组容量约束分别为

$$
\sum_{g\in\mathcal G}P_{g,t}+\sum_{n\in\mathcal N}\widehat W_{n,t}
=\sum_{n\in\mathcal N}D_{n,t}(x^0),\tag{4-3}
$$

机组运行与基态网络约束依次为

$$
v_{g,t}P_g^{\min}\le P_{g,t}\le v_{g,t}P_g^{\max}.\tag{4-4}
$$

$$
P_{g,t}+r_{g,t}^{+}+R_{\mathrm{gen},g,t}\le v_{g,t}P_g^{\max}.\tag{4-5}
$$

$$
P_{g,t}-r_{g,t}^{-}\ge v_{g,t}P_g^{\min}.\tag{4-6}
$$

$$
0\le r_{g,t}^{+}\le\overline R_{g,t}^{+}.\tag{4-7}
$$

$$
0\le r_{g,t}^{-}\le\overline R_{g,t}^{-}.\tag{4-8}
$$

$$
R_{\mathrm{gen},g,t}\ge0.\tag{4-9}
$$

$$
r_{g,t}^{+}+R_{\mathrm{gen},g,t}\le RU_g\tau_{\mathrm{resp}}.\tag{4-10}
$$

$$
r_{g,t}^{-}\le RD_g\tau_{\mathrm{resp}}.\tag{4-11}
$$

$$
v_{g,t}-v_{g,t-1}=s_{g,t}^{\mathrm{on}}-s_{g,t}^{\mathrm{off}}.\tag{4-12}
$$

$$
s_{g,t}^{\mathrm{on}}+s_{g,t}^{\mathrm{off}}\le1.\tag{4-13}
$$

$$
v_{g,t},\ s_{g,t}^{\mathrm{on}},\ s_{g,t}^{\mathrm{off}}\in\{0,1\}.\tag{4-14}
$$

$$
\begin{aligned}P_{g,t}-P_{g,t-1}\le{}&v_{g,t-1}RU_g\Delta t\\&+(v_{g,t}-v_{g,t-1})P_g^{\min}+(1-v_{g,t})P_g^{\max}.\end{aligned}\tag{4-15}
$$

$$
\begin{aligned}P_{g,t-1}-P_{g,t}\le{}&v_{g,t}RD_g\Delta t\\&-(v_{g,t}-v_{g,t-1})P_g^{\min}+(1-v_{g,t-1})P_g^{\max}.\end{aligned}\tag{4-16}
$$

$$
\sum_{\tau=\max\{t_0,t-T_g^{\mathrm{on}}+1\}}^{t}s_{g,\tau}^{\mathrm{on}}\le v_{g,t}.\tag{4-17}
$$

$$
\sum_{\tau=\max\{t_0,t-T_g^{\mathrm{off}}+1\}}^{t}s_{g,\tau}^{\mathrm{off}}\le1-v_{g,t}.\tag{4-18}
$$

$$
SU_{g,t}=c_g^{\mathrm{on}}s_{g,t}^{\mathrm{on}}.\tag{4-19}
$$

$$
d_g^{\mathrm{init}}=\max\!\left\{v_{g,t_0-1}T_g^{\mathrm{on}}+(1-v_{g,t_0-1})T_g^{\mathrm{off}}-L_g^{\mathrm{init}},\ 0\right\}.\tag{4-20}
$$

$$
v_{g,t}=v_{g,t_0-1},\qquad t\in\mathcal T,\quad t_0\le t<t_0+d_g^{\mathrm{init}}.\tag{4-21}
$$

$$
I_{n,t}^{0}=\sum_{g\in\mathcal G_n}P_{g,t}
+\widehat W_{n,t}-D_{n,t}(x^0).\tag{4-22}
$$

$$
\underline F_l\le\sum_{n\in\mathcal N}G_{l,n}I_{n,t}^{0}
\le\overline F_l,\qquad l\in\mathcal L.\tag{4-23}
$$

$$
F_{\mathrm{sch},j,t}
=\sum_{n\in\mathcal N}G_{\mathrm{tie},j,n}I_{n,t}^{0},
\qquad j\in\mathcal J_{\mathrm{sch}}.\tag{4-24}
$$

$$
\underline F_{\mathrm{tie},j}\le F_{\mathrm{sch},j,t}
\le\overline F_{\mathrm{tie},j},
\qquad j\in\mathcal J_{\mathrm{sch}}.\tag{4-25}
$$

式（4-4）给出机组基态出力范围。式（4-5）限制正备用与目的端支撑共同占用的上调裕度。式（4-6）限制负备用的下调裕度。式（4-7）限制正备用的申报容量。式（4-8）限制负备用的申报容量。式（4-9）规定目的端支撑容量非负。式（4-10）限制正备用在响应时间内可达到的功率变化。式（4-11）限制负备用在响应时间内可达到的功率变化。式（4-12）描述机组启动与停机时的状态转换。式（4-13）禁止同一时段同时启动和停机。式（4-14）限定状态变量为二元变量。式（4-15）约束基态上爬坡。式（4-16）约束基态下爬坡。式（4-17）规定最短开机时间。式（4-18）规定最短停机时间。式（4-19）计算启动费用。式（4-20）计算调度开始时尚需保持初始状态的时段数。式（4-21）固定这些时段的状态。例如最短开机为 4 个时段、已连续开机 2 个时段时，机组还需保持开机 2 个时段。式（4-22）为节点净注入定义，式（4-23）为线路安全约束，式（4-24）为联络线潮流定义，式（4-25）为联络线安全约束。

式中，$P_{g,t}$ 为机组基态出力，$P_g^{\min}$、$P_g^{\max}$ 为最小、最大出力；$r_{g,t}^{+}$、$r_{g,t}^{-}$ 为机组直接出售的正、负备用，$\overline R_{g,t}^{+}$、$\overline R_{g,t}^{-}$ 为对应申报上限；$R_{\mathrm{gen},g,t}$ 为联合体从现有机组购买的目的端支撑容量。$RU_g$、$RD_g$ 为上、下爬坡率（MW/h），$\tau_{\mathrm{resp}}$ 为备用响应时间（h），$\Delta t$ 为调度时段长度（h）。$v_{g,t}$ 为开机状态，$s_{g,t}^{\mathrm{on}}$、$s_{g,t}^{\mathrm{off}}$ 为启动、停机指示变量；$T_g^{\mathrm{on}}$、$T_g^{\mathrm{off}}$ 为最短开机、停机时段数，$c_g^{\mathrm{on}}$ 为单次启动费用，$SU_{g,t}$ 为相应时段的启动费用。$L_g^{\mathrm{init}}$ 为调度开始前该机组已连续保持初始状态的时段数；初始状态 $v_{g,t_0-1}$、初始出力 $P_{g,t_0-1}$ 均为已知参数。若最短开停机时间以小时给出，则除以 $\Delta t$ 后向上取整为时段数。$I_{n,t}^{0}$ 为节点 $n$ 的基态净注入；$\mathcal G_n$ 为接入该节点的机组集合，$\widehat W_{n,t}$ 为新能源预测出力，$D_{n,t}(x^0)$ 为无迁移状态的节点负荷；$G_{l,n}$、$G_{\mathrm{tie},j,n}$ 分别为节点 $n$ 对线路 $l$、联络线 $j$ 的功率转移分布因子；$\underline F_l$、$\overline F_l$ 为线路潮流下、上限，$F_{\mathrm{sch},j,t}$ 为由基态注入计算的联络线计划潮流；$\underline F_{\mathrm{tie},j}$、$\overline F_{\mathrm{tie},j}$ 为联络线潮流下、上限，单位均为 MW。式（4-3）保证各节点净注入之和为零。

## 4.2 分区负荷备用约束

设 $D_{a,t}^{+}$ 和 $D_{a,t}^{-}$ 分别为区域 $a$ 的正、负负荷备用需求。数据中心下调负荷可提供正备用；本文所考虑的单向任务迁移不提供负备用。区域备用需求约束为

$$
\sum_{g\in\mathcal G_a}r_{g,t}^{+}
+\sum_{m\in\mathcal M_a}\sum_{k=1}^{K_m}r_{m,t}^{k}
\ge D_{a,t}^{+},\qquad
\sum_{g\in\mathcal G_a}r_{g,t}^{-}\ge D_{a,t}^{-}.\tag{4-26}
$$

式中：$\mathcal M_a$ 为向区域 $a$ 提供虚拟备用的联合体集合。一个联合体由数据中心运营商与参与服务的火电机组运营商组成；同一数据中心运营商可拥有多个迁出和迁入中心，机组运营商可提供一台或多台机组。联合体中标容量由迁移完成时间、链路带宽、队列、任务截止时间、源端净负荷削减及目的端机组支撑共同决定。对联合体的阶梯报价，采用如下中标容量约束：

$$
\left\{\begin{aligned}
r_{m,t}^{k}&=\chi_{m,t}^{k}\Delta R_{m,t}^{k},
\quad\chi_{m,t}^{k}\in\{0,1\},\quad k=1,\ldots,K_m,\\
\chi_{m,t}^{k+1}&\le\chi_{m,t}^{k},\quad
\lambda_{m,t}^{k+1}\ge\lambda_{m,t}^{k},\quad k=1,\ldots,K_m-1.
\end{aligned}\right.\tag{4-27}
$$

式中：$\Delta R_{m,t}^{k}=R_m^k(t)-R_m^{k-1}(t)$ 为联合体 $m$ 第 $k$ 档的容量，$R_m^0(t)=0$；$\chi_{m,t}^{k}$ 为该档是否全额中标的二元变量。档位按容量顺序中标且每档只能全额中标或不中标，报价 $\lambda_{m,t}^{k}$ 按档位单调不降，与式（21）的联合体累计容量断点一致。各档中标容量之和不得超过迁移计划的可兑现容量。为避免任务到达偏差导致备用容量不足，对任一任务样本 $e=0,\ldots,L$，有

$$
\sum_{m\in\mathcal M_a}\sum_k r_{m,t}^{k}
\le\sum_{u\in\mathcal U_a}\left[
P_{\mathrm{DC},u,t,e}(x^0)-P_{\mathrm{DC},u,t,e}(x^c)
\right],\quad e=0,\ldots,L.\tag{4-28}
$$

式中：$\mathcal U_a$ 为区域 $a$ 提供虚拟备用的数据中心集合，每个物理中心在集合中仅计入一次；$P_{\mathrm{DC},u,t,e}(x^0)$ 和 $P_{\mathrm{DC},u,t,e}(x^c)$ 分别为同一样本下中心 $u$ 在无迁移和迁移调用计划中的功率。式（4-28）限制区域所有联合体的中标总量不超过可兑现的净负荷削减总量。无迁移功率采用既定基线，预定迁移量在各样本下均受可用任务量约束。

迁移任务到达目的区域后，其处理及接收恢复增加当地负荷。队列可能使迁入任务晚于到达时段处理，因此以各样本的实际功率差确定支撑需求。记该功率差为 $\Delta D_{j,t,e}^{\mathrm{dest}}$，则

$$
\left\{\begin{aligned}
\Delta D_{j,t,e}^{\mathrm{dest}}
&=\sum_{v\in V_j}\left[P_{\mathrm{DC},v,t,e}(x^c)-P_{\mathrm{DC},v,t,e}(x^0)\right],\\
R_{\mathrm{consume},e}^{j}(t)&\ge0,\qquad
R_{\mathrm{consume},e}^{j}(t)\ge\Delta D_{j,t,e}^{\mathrm{dest}},\\
R_{\mathrm{consume},e}^{j}(t)&\le\sum_{g\in G_j}R_{\mathrm{gen},g,t},\qquad e=0,\ldots,L.
\end{aligned}\right.\tag{4-29}
$$

$R_{\mathrm{consume},e}^{j}(t)$ 是目的区域所需机组支撑容量的非负辅助量。该组线性约束使联合体购买的容量至少覆盖目的端的正向负荷增量；当取最小可行值时，$R_{\mathrm{consume},e}^{j}(t)=[\Delta D_{j,t,e}^{\mathrm{dest}}]_+$。名义样本 $e=0$ 对应式（11）的 $R_{\mathrm{consume}}^{j}(t)$。机组容量仍由式（4-5）及式（4-10）统一限制，$R_{\mathrm{gen},g,t}$ 的费用已进入联合体报价，直接出售的 $r_{g,t}^{+}$ 按机组报价计费。不能在响应窗口内完成的迁移不计入即时备用。

## 4.3 应对新能源波动的负荷备用调整场景

设 $\omega_{n,t}$ 为节点 $n$ 的新能源预测误差，$\Omega_{a,t}$ 为区域 $a$ 的误差总量。参考蔡帜等（2023）的仿射调整方法，机组 $g$ 以系数 $\mu_{g,t}$ 分担所在区域的功率偏差，且满足

$$
\Omega_{a,t}=\sum_{n\in\mathcal N_a}\omega_{n,t},\qquad
\sum_{g\in\mathcal G_a}\mu_{g,t}=1,\qquad
0\le\mu_{g,t}\le v_{g,t}.\tag{4-30}
$$

对任务到达样本 $e$，令 $s=0$ 表示无迁移基线，$s=c$ 表示迁移调用状态，$a(g)$ 为机组 $g$ 所属区域。两状态使用相同的基态出力 $P_{g,t}$、新能源分担系数 $\mu_{g,t}$ 和新能源误差 $\omega$。无迁移状态只能调用直接购入的正备用；迁移调用状态还可使用联合体购买的目的端支撑容量。机组实际出力、调用限值和跨时段爬坡约束合写为

$$
\left\{\begin{aligned}
P_{g,t,e}^{s}(\omega)
&=P_{g,t}+\delta_{g,t,e}^{s,\xi}-\mu_{g,t}\Omega_{a(g),t},\\
-r_{g,t}^{-}&\le\delta_{g,t,e}^{s,\xi}-\mu_{g,t}\Omega_{a(g),t}
\le r_{g,t}^{+}+\mathbf 1_{\{s=c\}}R_{\mathrm{gen},g,t},\\
v_{g,t}P_g^{\min}&\le P_{g,t,e}^{s}(\omega)\le v_{g,t}P_g^{\max},\\
P_{g,t,e}^{s}(\omega)-P_{g,t-1,e}^{s}(\omega)
&\le v_{g,t-1}RU_g\Delta t+(v_{g,t}-v_{g,t-1})P_g^{\min}
+(1-v_{g,t})P_g^{\max},\\
P_{g,t-1,e}^{s}(\omega)-P_{g,t,e}^{s}(\omega)
&\le v_{g,t}RD_g\Delta t-(v_{g,t}-v_{g,t-1})P_g^{\min}
+(1-v_{g,t-1})P_g^{\max}.
\end{aligned}\right.\quad s\in\{0,c\},\quad\boldsymbol\omega\in\mathcal W.\tag{4-31}
$$

式（4-31）同时限制新能源波动和迁移调用下的机组出力；开停机转换沿用式（4-12）—（4-14）的状态变量。两状态的功率平衡及线路安全约束为

$$
\sum_{g\in\mathcal G}P_{g,t,e}^{s}(\omega)
+\sum_{n\in\mathcal N}(\widehat W_{n,t}+\omega_{n,t})
=\sum_{n\in\mathcal N}D_{n,t,e}(x^{s}),\quad s\in\{0,c\}.\tag{4-32}
$$

$$
\underline F_l\le
\sum_{n\in\mathcal N}G_{l,n}\left[
\sum_{g\in\mathcal G_n}P_{g,t,e}^{s}(\omega)
+\widehat W_{n,t}+\omega_{n,t}-D_{n,t,e}(x^{s})
\right]\le\overline F_l,
\quad l\in\mathcal L,\ s\in\{0,c\}.\tag{4-33}
$$

$$
F_{\mathrm{tie},j,t,e}^{s}(\omega)
=\sum_{n\in\mathcal N}G_{\mathrm{tie},j,n}\left[
\sum_{g\in\mathcal G_n}P_{g,t,e}^{s}(\omega)
+\widehat W_{n,t}+\omega_{n,t}-D_{n,t,e}(x^s)
\right],\quad j\in\mathcal J_{\mathrm{sch}},\ s\in\{0,c\}.\tag{4-34}
$$

$$
\underline F_{\mathrm{tie},j}
\le F_{\mathrm{tie},j,t,e}^{s}(\omega)
\le\overline F_{\mathrm{tie},j},
\quad j\in\mathcal J_{\mathrm{sch}},\ s\in\{0,c\},\ e=0,\ldots,L,
\ \boldsymbol\omega\in\mathcal W.\tag{4-35}
$$

式中，$D_{n,t,e}(x^{s})$ 包括样本 $e$ 下的任务处理功率和迁移额外功率。式（4-32）为两状态功率平衡约束，式（4-33）为调用后线路安全约束，式（4-34）为联络线实际潮流定义，式（4-35）为联络线安全约束；两种安全约束均对每个任务样本及允许的新能源误差成立。机组可根据新能源误差调整出力；跨中心任务迁移须提前完成，不作为即时自动发电控制资源。

## 4.4 应对输电阻塞的负荷备用调整场景

输电阻塞不改变网络拓扑，因此基态与调用态采用相同的功率转移分布因子。对于同一任务到达样本，以 $x^0$ 表示无跨中心迁移的可行运行计划，以 $x^c$ 表示调用已准备的任务迁移及目的端支撑的运行计划。节点净注入和机组出力在两状态之间的变化为

$$
\left\{\begin{aligned}
\Delta I_{\mathrm{DC},n,t,e}
&=-\sum_{u\in\mathcal U_n}\left[P_{\mathrm{DC},u,t,e}(x^c)
-P_{\mathrm{DC},u,t,e}(x^0)\right],\\
\Delta P_{g,t,e}^{c}
&=P_{g,t,e}^{c}(\omega)-P_{g,t,e}^{0}(\omega)
=\delta_{g,t,e}^{c,\xi}-\delta_{g,t,e}^{0,\xi}.
\end{aligned}\right.\tag{4-36}
$$

迁出节点的注入增量由任务处理负荷下降及发送设备附加功率共同决定；迁入节点还需计入处理和接收恢复功率。第二个等号要求两状态采用相同的 $P_{g,t}$、$\mu_{g,t}$ 和 $\omega$。两组 $\delta$ 均由式（4-31）—（4-33）及相应任务约束决定。对忽略网损的直流潮流模型，调用增量平衡及线路限额为

$$
\sum_{n\in\mathcal N}\left[
\Delta I_{\mathrm{DC},n,t,e}
+\sum_{g\in\mathcal G_n}\Delta P_{g,t,e}^{c}
\right]=0.\tag{4-37}
$$

$$
\underline F_l\le F_{l,t,e}^{0}(\omega)
+\sum_{n\in\mathcal N}G_{l,n}\left[
\Delta I_{\mathrm{DC},n,t,e}
+\sum_{g\in\mathcal G_n}\Delta P_{g,t,e}^{c}
\right]\le\overline F_l.\tag{4-38}
$$

式中，$F_{l,t,e}^{0}(\omega)$ 为同一任务样本与新能源误差下的无迁移参考潮流。式（4-37）由两状态的式（4-32）相减得到，不表示任务迁移与新能源波动分时发生。联络线在无迁移及迁移调用状态下均满足式（4-35）。无迁移参考须为预调度后的可行状态；迁移调用还须满足式（5a）和式（3e）的到达时段及名义截止约束。若计及网损，式（4-37）的右端应改为两状态网损之差，线路模型也需相应扩展。

# 5 鲁棒方法转化与求解流程

## 5.1 新能源不确定集与任务样本

采用箱式集合表示新能源出力预测误差：

$$
W_{\mathrm{actual},n,t}=\widehat W_{n,t}+\omega_{n,t},\qquad
\boldsymbol\omega_t\in\mathcal W_t
=\prod_{n\in\mathcal N_{\mathrm{RE}}}
[\underline\omega_{n,t},\overline\omega_{n,t}],\qquad
\mathcal W=\prod_{t\in\mathcal T}\mathcal W_t.\tag{5-1}
$$

式中，$\mathcal N_{\mathrm{RE}}$ 为新能源接入节点集合，$\omega$ 及其上下界的单位均为 MW。任务到达误差另以样本 $\xi_e$ 表示，$e=1,\ldots,L$；其截止未完成量 $H_e(x)$ 以任务为单位，并按式（22b）—（22d）的 CVaR 模型计算。对每个任务样本，电网约束均须在新能源箱式集合内成立，无须设定两类误差的联合概率分布。

## 5.2 备用调用与网络约束的鲁棒对应式

记区域新能源误差的上下界为 $\underline\Omega_{a,t}=\sum_{n\in\mathcal N_a\cap\mathcal N_{\mathrm{RE}}}\underline\omega_{n,t}$ 和 $\overline\Omega_{a,t}=\sum_{n\in\mathcal N_a\cap\mathcal N_{\mathrm{RE}}}\overline\omega_{n,t}$。由于 $\mu_{g,t}\ge0$，式（4-31）的备用调用和跨时段爬坡约束对式（5-1）的箱式集合内所有误差成立，当且仅当

$$
\left\{\begin{aligned}
\delta_{g,t,e}^{s,\xi}-\mu_{g,t}\underline\Omega_{a(g),t}
&\le r_{g,t}^{+}+\mathbf 1_{\{s=c\}}R_{\mathrm{gen},g,t},\\
\delta_{g,t,e}^{s,\xi}-\mu_{g,t}\overline\Omega_{a(g),t}
&\ge-r_{g,t}^{-},\\
P_{g,t}-P_{g,t-1}+\delta_{g,t,e}^{s,\xi}-\delta_{g,t-1,e}^{s,\xi}
-\mu_{g,t}\underline\Omega_{a(g),t}
+\mu_{g,t-1}\overline\Omega_{a(g),t-1}
&\le v_{g,t-1}RU_g\Delta t+(v_{g,t}-v_{g,t-1})P_g^{\min}
+(1-v_{g,t})P_g^{\max},\\
P_{g,t-1}-P_{g,t}+\delta_{g,t-1,e}^{s,\xi}-\delta_{g,t,e}^{s,\xi}
-\mu_{g,t-1}\underline\Omega_{a(g),t-1}
+\mu_{g,t}\overline\Omega_{a(g),t}
&\le v_{g,t}RD_g\Delta t-(v_{g,t}-v_{g,t-1})P_g^{\min}
+(1-v_{g,t-1})P_g^{\max}.
\end{aligned}\right.\quad s\in\{0,c\}.\tag{5-2}
$$

式（5-2）前两行以区域误差端点检验备用调用量，后两行按相邻时段误差的最不利组合检验机组爬坡。初始时段以前的出力为已知值，并约定相应 $\delta$ 和 $\Omega$ 为零。由于式（4-30）规定各区域的参与系数之和为 1，式（4-32）中的新能源误差与机组仿射调整在功率平衡中相互抵消，因而其确定性部分只需在零误差处校验。令 $n(g)$ 为机组 $g$ 的接入节点，$a(n)$ 为节点 $n$ 所属区域。线路灵敏度、无预测误差时的参考潮流及实际潮流合写为

$$
\left\{\begin{aligned}
A_{l,n,t}
&=G_{l,n}-\sum_{g\in\mathcal G_{a(n)}}G_{l,n(g)}\mu_{g,t},
\qquad n\in\mathcal N_{\mathrm{RE}},\\
F_{l,t,e}^{\xi,s}
&=\sum_{n\in\mathcal N}G_{l,n}\left[
\sum_{g\in\mathcal G_n}(P_{g,t}+\delta_{g,t,e}^{s,\xi})
+\widehat W_{n,t}-D_{n,t,e}(x^s)\right],\\
F_{l,t,e}^{s}(\omega)
&=F_{l,t,e}^{\xi,s}
+\sum_{n\in\mathcal N_{\mathrm{RE}}}A_{l,n,t}\omega_{n,t}.
\end{aligned}\right.\quad l\in\mathcal L,\ s\in\{0,c\}.\tag{5-3}
$$

式中，$A_{l,n,t}$ 的第一项表示新能源在节点 $n$ 增加 1 MW 注入的直接潮流影响，第二项表示同一区域机组按参与系数降低出力的影响。式（4-33）对所有 $\boldsymbol\omega_t\in\mathcal W_t$ 成立的线路上、下限条件分别为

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

联络线的净潮流灵敏度、零误差参考潮流和实际潮流定义为

$$
\left\{\begin{aligned}
A_{\mathrm{tie},j,n,t}
&=G_{\mathrm{tie},j,n}
-\sum_{g\in\mathcal G_{a(n)}}G_{\mathrm{tie},j,n(g)}\mu_{g,t},
\quad n\in\mathcal N_{\mathrm{RE}},\\
F_{\mathrm{tie},j,t,e}^{\xi,s}
&=\sum_{n\in\mathcal N}G_{\mathrm{tie},j,n}
\left[\sum_{g\in\mathcal G_n}(P_{g,t}+\delta_{g,t,e}^{s,\xi})
+\widehat W_{n,t}-D_{n,t,e}(x^s)\right],\\
F_{\mathrm{tie},j,t,e}^{s}(\omega)
&=F_{\mathrm{tie},j,t,e}^{\xi,s}
+\sum_{n\in\mathcal N_{\mathrm{RE}}}A_{\mathrm{tie},j,n,t}\omega_{n,t}.
\end{aligned}\right.\quad j\in\mathcal J_{\mathrm{sch}},\ s\in\{0,c\},\ e=0,\ldots,L.\tag{5-6}
$$

箱式误差下，联络线潮流的上限与下限约束分别为

$$
F_{\mathrm{tie},j,t,e}^{\xi,s}
+\sum_{n\in\mathcal N_{\mathrm{RE}}}
\max\{A_{\mathrm{tie},j,n,t}\underline\omega_{n,t},
A_{\mathrm{tie},j,n,t}\overline\omega_{n,t}\}
\le\overline F_{\mathrm{tie},j},\quad j\in\mathcal J_{\mathrm{sch}},\ s\in\{0,c\},\ e=0,\ldots,L.\tag{5-7}
$$

$$
F_{\mathrm{tie},j,t,e}^{\xi,s}
+\sum_{n\in\mathcal N_{\mathrm{RE}}}
\min\{A_{\mathrm{tie},j,n,t}\underline\omega_{n,t},
A_{\mathrm{tie},j,n,t}\overline\omega_{n,t}\}
\ge\underline F_{\mathrm{tie},j},\quad j\in\mathcal J_{\mathrm{sch}},\ s\in\{0,c\},\ e=0,\ldots,L.\tag{5-8}
$$

式（5-6）定义联络线的净潮流灵敏度、参考潮流和实际潮流，式（5-7）—（5-8）对两个任务运行状态分别检验联络线安全约束。实施时对各项最大值、最小值引入线性辅助变量；若 $\mu_{g,t}$ 为决策变量，$A_{l,n,t}$ 与 $A_{\mathrm{tie},j,n,t}$ 对它保持仿射关系。式（4-38）的调用态增量潮流与式（5-4）—（5-5）、（5-7）—（5-8）使用同一个任务样本、同一个新能源误差及相同的网络参数。

## 5.3 多割 Benders 联合求解

在备用报量提交前确定迁移路径、迁移量、带宽和到达时段，并在全部任务样本下使用同一计划。令 $h_t(e)$ 表示样本 $e$ 截至时段 $t$ 已观察到的任务到达历史；时段 $t$ 开始处理前，当前到达量可被观察，未来时段的到达量尚不可知。主问题的共同决策 $X$ 包括机组启停、基态出力、备用中标容量、参与系数、迁移方案，以及按历史 $h$ 索引的处理量 $\bar p_{u,t,h}^{c}$。当 $h_t(e)=h_t(e')$ 时，样本 $e$ 与 $e'$ 共用同一个 $\bar p_{u,t,h}^{c}$；实际到达量不同后，后续处理量可以不同。迁移量在每个样本下均不得超过当时可用的任务量。

设 $q_e$ 为样本 $e$ 的截止损失下界，$\eta$ 为 VaR 分位阈值，$z_e$ 为非负超额损失。令 $\mathcal C_{\mathrm{opt},e}$、$\mathcal C_{\mathrm{fea},e}$ 分别为已生成的最优性割与可行性割集合。主问题写为

$$
\begin{aligned}
(\mathrm{MP})\quad\min_{X,\eta,\boldsymbol z,\boldsymbol q}\quad
&C_{\mathrm{market}}(X)\quad\text{见式（4-2）}\\
\mathrm{s.t.}\quad
&X\text{ 满足式（1）、（5a）、（5c）、（7a）、（20）、（4-3）—（4-27）、（4-30）的共同决策约束},\\
&z_e\ge q_e-\eta,\quad z_e\ge0,\quad q_e\ge0,\quad e=1,\ldots,L,\\
&\eta+\frac{1}{(1-\theta)L}\sum_{e=1}^{L}z_e\le\psi,\\
&q_e\ge\pi_{e,j}^{\mathsf T}(b_e-T_eX),\quad j\in\mathcal C_{\mathrm{opt},e},\\
&\rho_{e,j}^{\mathsf T}(b_e-T_eX)\le0,\quad j\in\mathcal C_{\mathrm{fea},e}.
\end{aligned}\tag{5-9}
$$

式（4-28）中的逐样本可兑现容量由子问题校验。主问题固定迁移方案，并为每一种已观察到的历史确定相应处理量；同一历史下不因样本编号不同而改变处理量。$q_e$ 经迭代生成的割形成样本损失 $H_e$ 的下界。全部必要的割生成后，$q_e\ge H_e$，且不改变可行性时可取 $q_e=H_e$。$\psi$ 的单位为任务。

给定 $X$，样本 $e$ 的子问题覆盖全部调度时段，以截止未完成任务量为目标：

$$
\begin{aligned}
(\mathrm{SP}_e)\quad Q_e(X)=\min_{Y_e}\quad
&H_e=\Delta t\sum_{u\in U}\sum_{\tau=t_0}^{t_D}
\left[a_{u,\tau}(\xi_e)-p_{u,\tau,e}^{c}\right]\\
\mathrm{s.t.}\quad
&\text{式（3c）—（3d）、（4）、（5c）的任务守恒与处理上限约束},\\
&\text{式（5a）、（7a）—（13）、（15）—（19）的迁移到达与可兑现约束},\\
&\text{式（4-28）—（4-29）、（4-31）—（4-38）的两状态负荷、出力、平衡及网络约束},\\
&\text{式（5-2）、（5-4）—（5-5）、（5-7）—（5-8）的新能源鲁棒对应式},\\
&p_{u,t,e}^{0}=\bar p_{u,t,h_t(e)}^{0},\qquad
p_{u,t,e}^{c}=\bar p_{u,t,h_t(e)}^{c},\\
&H_0=0\quad\text{仅当 }e=0\text{ 为名义样本时，见式（3e）}.
\end{aligned}\tag{5-10}
$$

$Y_e$ 包含各样本的连续处理量副本、队列余量、机组调整量及损失变量 $H_e$。无迁移处理量 $\bar p_{u,t,h}^{0}$ 由既定、仅使用已观察信息的基线规则确定，不作为提高备用容量的自由决策。迁移调用处理量在主问题中按历史索引选定，子问题中的处理量副本须等于对应的 $\bar p_{u,t,h}^{c}$。无迁移状态的迁移量为零，调用状态使用固定迁移方案；两状态都执行式（3d）的任务守恒。名义样本 $e=0$ 单独满足式（3e），不计入 $e=1,\ldots,L$ 的 CVaR 等权样本。风险损失与网络节点负荷由同一样本的处理安排计算。

固定 $X$ 后，子问题最小化截止未完成任务量，用以检验该共同计划在样本 $e$ 下的队列与网络可行性；由于处理量已由主问题确定，子问题不独立重选处理量。为构造 Benders 割，可将式（5-10）的线性子问题写为

$$
\begin{aligned}
Q_e(X)=\min_{Y_e}\quad &c_e^{\mathsf T}Y_e\\
\mathrm{s.t.}\quad &W_eY_e\ge b_e-T_eX,\\
&Y_e\ge0.
\end{aligned}
$$

其中，$W_e$ 和 $T_e$ 分别为连续变量 $Y_e$ 和共同决策 $X$ 的约束系数矩阵，$b_e$ 为包含样本实际任务到达量的已知右端数据向量，$W_eY_e\ge b_e-T_eX$ 是式（5-10）全部线性约束的合写形式，其中等式用两个方向相反的不等式表示。

求解子问题后，利用其对偶最优解 $\pi_{e,j}$ 生成损失下界约束；若子问题不可行，则利用对偶极射线 $\rho_{e,j}$ 生成可行性约束：

$$
q_e\ge\pi_{e,j}^{\mathsf T}(b_e-T_eX),\qquad
\rho_{e,j}^{\mathsf T}(b_e-T_eX)\le0.\tag{5-11}
$$

交替求解主问题与各样本子问题，直至采购目标的上下界之差达到设定容差。该多割 Benders 方法参考 [Laporte 与 Louveaux（1993）](#ref-laporte1993) 及 [Noyan（2012）](#ref-noyan2012)，并结合跨时段队列和 CVaR 约束进行调整。

本模型需补充节点拓扑、PTDF、机组参数、新能源误差区间和任务样本后重新求解，才能评价新增约束对容量、潮流及采购费用的影响。

本文电网约束与蔡帜等（2023）模型的关系见表 1。表中只列出参考方法的对应部分；数据中心任务守恒、迁移、截止损失及联合体报价为本文另行建立的约束。

| 本文公式           | 蔡帜等（2023）公式                 | 本文调整                                                                     |
| ------------------ | ---------------------------------- | ---------------------------------------------------------------------------- |
| （4-2）—（4-24）  | （1）—（13），不含事故备用式（7） | 加入数据中心负荷和联合体备用；显式区分机组直售正备用与联合体购买的支撑容量。 |
| （4-26）           | （14）—（15）                     | 分区正备用增加虚拟备用容量；删除事故备用需求。                               |
| （4-30）—（4-33） | （17）—（21）                     | 在机组仿射调整、调用后平衡与潮流校验中纳入两种数据中心运行状态。             |
| （5-1）—（5-5）   | （29）—（40）                     | 在任务到达样本下，用箱式误差端点和线路灵敏度检验网络约束。                   |
| （4-25）、（4-34）—（4-35）、（5-6）—（5-8） | 本文补充 | 对基态及调用后两状态增加联络线安全约束，并给出箱式误差下的鲁棒形式。 |

## 参考文献

<a id="ref-cai2023"></a>蔡帜，丁强，崔晖，戴赛，李强，李宇轩．2023．区域电网的分省备用容量留取方案（二）：优化模型．*中国电机工程学报*，43(3)：1037–1047．[DOI: 10.13334/j.0258-8013.pcsee.212547](https://doi.org/10.13334/j.0258-8013.pcsee.212547)。

<a id="ref-laporte1993"></a>Laporte, Gilbert, and François V. Louveaux. 1993. “The Integer L-Shaped Method for Stochastic Integer Programs with Complete Recourse.” *Operations Research Letters* 13(3): 133–142. [DOI: 10.1016/0167-6377(93)90002-X](https://doi.org/10.1016/0167-6377(93)90002-X).

<a id="ref-noyan2012"></a>Noyan, Nilay. 2012. “Risk-Averse Two-Stage Stochastic Programming with an Application to Disaster Management.” *Computers & Operations Research* 39(3): 541–559. [DOI: 10.1016/j.cor.2011.03.017](https://doi.org/10.1016/j.cor.2011.03.017).
