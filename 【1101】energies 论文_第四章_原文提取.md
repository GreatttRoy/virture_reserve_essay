# 4 电能量和备用联合优化模型

## 4.1 电能量和备用联合优化基本模型

$Α$为区域集合，令$\mathcal{G}$为所有节点$g$的集合，为简化公式，节点$g$上有发电机$g$，$\mathcal{G}^{V}$为参与虚拟备用机组的集合，$\mathcal{G}^{C}$为任务迁入侧的机组的集合，$\mathcal{G}^{T}$为常规火电机组的集合,$\mathcal{G}^{a}$为区域a的机组的集合。

电能量和备用联合优化的目标函数为电能量和备用费用最低\[53\]

$$
\min\sum_{g \in \mathcal{G}}^{}\left\lbrack F(P_{g}) + R(r_{g}^{+}) + R(r_{g}^{-}) \right\rbrack\tag{46}
$$

其中，$F(P_{g})$为电能量的报量报价曲线，$R(r_{g}^{+})$为包含了虚拟备用机组的所有机组的正备用报量报价曲线，$R(r_{g}^{-})$为负备用报量报价曲线，不含虚拟备用。

约束条件如下：

$$
\sum_{g \in \mathcal{G}}^{}P_{g} + \sum_{g \in \mathcal{G}}^{}w_{g}^{w} = \sum_{g \in \mathcal{G}}^{}{\widetilde{d}}_{g}:\lambda\tag{47}
$$

$$
P_{g} + r_{g}^{+} \leq P_{g}^{\max},\ \forall g\tag{48}
$$

$$
P_{g} - r_{g}^{-} \geq P_{g}^{\min},\ \forall g\tag{49}
$$

$$
0 \leq r_{g}^{+} \leq min(R_{g}^{+},P_{g}^{up}),\ \forall g\tag{50}
$$

$$
0 \leq r_{g}^{-} \leq min(R_{g}^{-},P_{g}^{down}),\ \forall g\tag{51}
$$

$$
r_{g}^{-} = 0,\ \forall g \in \mathcal{G}^{V}\tag{52}
$$

$$
P_{g} - P_{g,0} \leq P_{g}^{up},\ \ \ \ \ \forall g\tag{53}
$$

$$
P_{g,0} - P_{g} \leq P_{g}^{down},\quad\ \ \ \ \ \forall g\tag{54}
$$

$$
P_{f}^{\min} \leq \sum_{g \in \mathcal{G}}^{}{G_{f - g}\left( P_{g} + w_{g}^{w} - {\widetilde{d}}_{g} \right)} \leq P_{f}^{\max}\ \forall f\tag{55}
$$

式(47)为系统负荷平衡约束，设非负拉格朗日乘子是$\lambda$，式(48)---(49)为机组出力限值、式(50)---(51)为备用申报容量限值，式(52)表示虚拟备用机组仅提供上调备用，式(53)---(54)为爬坡限值约束；式(55)为网络安全约束，区域互联电网可通过区域间联络线交易电能量和传输备用容量，在满足式(47)-(55)的情况下可以实现多区域功率平衡；$w_{g}^{w}$表示在节点 $g$ 上的新能源机组$g$的实际功率；${\widetilde{d}}_{g}$ 为在节点$g$的母线负荷预测功率；$P_{g}^{max}$ 、$P_{g}^{\min}$ 分别为机组$g$的最小、最大出力；$R_{g}^{+}$、$R_{g}^{-}$分别为机组$g$在该时段可供的负荷正备用、负荷负备用最大申报容量； $P_{g}^{up}$ 为机组$g$ 的最大上爬坡限值； $P_{g}^{down}$ 为机组$g$ 的最大下爬坡限值； $P_{f}^{\min}$ 、$P_{f}^{\max}$为线路或断面 $f$ 的潮流限值，$G_{f - g}$ 为节点 $g$ 对线路或断面 $f$ 的转移分布因子，其中$f$ 包含了区域间联络线路。$r_{g}^{+}$和$r_{g}^{-}$为机组$g$系统提供的备用容量。

## 4.2 区域备用约束与备用定价

$$
\sum_{g \in G}^{}r_{ga}^{+} \geq R_{a}^{+}\ :\ \rho_{a}^{+}\ \forall a\tag{56}
$$

$$
\sum_{g \in G}^{}r_{ga}^{-}, \geq R_{a}^{-}\ :\ \rho_{a}^{-}\ \ \ \ \forall a\tag{57}
$$

$$
\sum_{a \in A}^{}{r_{ga}^{+} = r_{g}^{+}},\ \sum_{a \in A}^{}{r_{ga}^{-} = r_{g}^{-}}\ \forall g\tag{58}
$$

式（56）、（57）表示区域正负备用可以由全网资源提供\[54\]。将式（56）、（57）写为$\sum_{g \in G}^{}r_{ga}^{+} - R_{a}^{+} \geq 0和\sum_{g \in G}^{}r_{ga}^{-} - R_{a}^{-} \geq 0$，设各自的非负拉格朗日乘子是$\rho_{a}^{+}、\rho_{a}^{-}$：

本文将新能源波动的负荷备用调整建模为仿射控制策略，即通过机组负荷备用的参与调整系数$\chi_{g}$来维持功率平衡，常规机组通过自动发电控制(automatic generation control，AGC)实现，虚拟备用通过数据中心下调负荷功率实现正备用：

$$
p_{g}^{w} = p_{g} - \sum_{a \in A}^{}{\chi_{g}W_{a}},\ \forall a\tag{59}
$$

$$
\sum_{g \in \mathcal{G}}^{}\chi_{g} = 1,\ \forall g\tag{60}
$$

$$
0 \leq \chi_{g} \leq 1,\quad\ \forall g\tag{61}
$$

$$
- r_{g}^{+} \leq \chi_{g}W_{a} \leq r_{g}^{-},\quad\ \forall g,\ \ \ \forall a\tag{62}
$$

$$
P_{g}^{\min} \leq \sum_{g \in \mathcal{G}}^{}{G_{f - g}\left( p_{g}^{w} + w_{g}^{w} - {\widetilde{d}}_{g} \right)} \leq P_{g}^{\max},\quad\ \forall l,\tag{63}
$$

$$
- r_{g}^{+} \leq \chi_{g}W_{a} \leq 0,\quad\ \forall g \in \mathcal{G}^{V}\tag{64}
$$

式中： $p_{g}^{w}$机组 $g$ 在备用调用后出力；$\chi_{g}$为机组$\ g$ 的负荷备用调整系数；$W_{a}$ 为区域 a 的新能源整体预测偏差； $w_{g}^{w}$为新能源机组的实际出力；式(63)表示在备用调用场景下需满足网络安全约束，保证负荷备用可用性。式(64)表示虚拟备用机组无法下调来响应可再生能源正偏。易从市场定价理论推导得到，区域$a$的正、负备用边际价格为

$$
\pi_{a}^{R +} = \frac{\rho_{a}^{+}}{\Delta t},\pi_{a}^{R -} = \frac{\rho_{a}^{-}}{\Delta t},\ \forall a\tag{65}
$$

## 4.3 问题的鲁棒转换

新能源实际功率包括两个分量，如下

$$
w_{g}^{w} = {\widetilde{w}}_{g} + W_{g},\quad W_{g} \in \left\lbrack W_{g,min},W_{g,max} \right\rbrack\tag{66}
$$

式中：$W_{g}$ 为新能源机组 $g$ 的预测误差；$\left\lbrack W_{g,min},W_{g,max} \right\rbrack$为满足调度指标要求的新能源出力区间。

$$
W_{a} = \sum_{g \in \mathcal{G}}^{}W_{g},W_{a} \in \left\lbrack \sum_{g \in \mathcal{G}}^{}W_{g,min},\sum_{g \in \mathcal{G}}^{}W_{g,max} \right\rbrack\ \forall a\tag{67}
$$

对于式(67)，对于任意 $W_{a}$ 都要满足，可得

$$
\chi_{g}\sum_{g \in \mathcal{G}}^{}W_{g,max} \leq r_{g}^{-},\quad\ \forall a\tag{68}
$$

$$
\chi_{g}\sum_{g \in \mathcal{G}}^{}W_{g,min} \geq - r_{g}^{+},\quad\ \forall a\tag{69}
$$

考虑式(63)的最大值约束，代入式(59)，可转化为关于$\chi_{g}$、$W_{g}$的表达式

$$
\sum_{g \in \mathcal{G}}^{}\left\lbrack G_{f - g}\left( P_{g} + {\widetilde{w}}_{g} - {\widetilde{d}}_{g} \right) + G_{f - g}\left( - \chi_{g}W_{a} + W_{g} \right) \right\rbrack \leq P_{f}^{\max}\ \ \ \forall a\tag{70}
$$

式(70)左项为确定性变量表达式，右项为不确定性变量表达式，通过代入式(67)，右项可以表达成关于$W_{a}$的乘积项，以输电容量上限约束为例：

$$
\sum_{g \in \mathcal{G}}^{}\left\lbrack G_{f - g}\left( p_{g} + {\widetilde{w}}_{g} - {\widetilde{d}}_{g} \right) \right\rbrack + \sum_{g \in \mathcal{G}}^{}\left\lbrack \left( - \sum_{h \in \mathcal{G}}^{}{G_{f - h}\chi_{h}} + G_{f - g} \right)W_{g} \right\rbrack \leq P_{f}^{\max}\ \forall a\tag{71}
$$

在鲁棒优化理论中，该约束旨在寻求一个解决方案以满足不确定集合内任何给定实现要求的所有约束，即在最不利情况下仍然满足约束。设 $W_{g}$的系数项：

$$
A_{l,g} = - \sum_{h \in \mathcal{G}}^{}{G_{f - h}\chi_{h}} + G_{f - g},\ \ \forall a\tag{72}
$$

对公式（72）进行放缩，潮流最大值情况为$A_{f,g}$取正值的时候预测偏差取正偏最大值同时正备用被调用或者$A_{f,g}$取负值的时候预测偏差取负偏最小值同时负备用被调用。

构造辅助变量令$y_{f,g +}$=$\max\left( A_{f,g},0 \right)$，$y_{g,g -}$=$\min\left( A_{f,g},0 \right)$，有以下式子：

$$
\sum_{g \in \mathcal{G}}^{}\left( y_{f,g +}W_{g,max} + y_{f,g -}W_{g,min} \right) \leq P_{g}^{\max} - \sum_{g \in \mathcal{G}}^{}\left\lbrack G_{f - g}\left( p_{g} + {\widetilde{w}}_{g} - {\widetilde{d}}_{g} \right) \right\rbrack:{\overline{\mu}}_{f}\tag{73}
$$

$$
y_{f,g +} \geq 0,y_{f,g +} \geq A_{f,g}\tag{74}
$$

$$
y_{f,g -} \leq 0,y_{f,g -} \leq A_{f,g}\tag{75}
$$

同理，线路约束的最小值限制约束可以这样写

$$
\sum_{g \in \mathcal{G}}^{}\left( y_{f,g +}W_{g,min} + y_{f,g -}W_{g,max} \right) \geq P_{l}^{\min} - \sum_{g \in \mathcal{G}}^{}\left\lbrack G_{f - g}\left( p_{g} + {\widetilde{w}}_{g} - {\widetilde{d}}_{g} \right) \right\rbrack:{\underline{\mu}}_{f}\tag{76}
$$

从市场定价理论推导得到的节点$g$的边际电能量价格计算方法：

$$
\pi_{g}^{E} = \frac{\lambda - \sum_{f \in F}^{}G_{f - g}\left( {\overline{\mu}}_{f} - {\underline{\mu}}_{f} \right)}{\Delta t},\ \forall g\tag{77}
$$

其中${\overline{\mu}}_{f},{\underline{\mu}}_{f}$分别为线路潮流上下限约束$(73)和(76)$的非负拉格朗日乘子。

接下来构造鲁棒优化问题，子问题为

$$
SP:\min\sum_{g \in \mathcal{G}}^{}{R(r_{g}^{+}) + R(r_{g}^{-})}\tag{78}
$$

$s.t.式$（48）-（52）、（56）-（58）、（60）-（62）、（68）-（69）、（73）-（76）

把单时段子问题约束写成线性规划的标准形式，再引入辅助变量$\theta$ 可以用Benders分解算法来求解问题

$$
\min q^{T}y\tag{79}
$$

$$
s.t.Wy = b - Tx,\quad y \geq 0\tag{80}
$$

其中，$y = \left\lbrack r^{+},r^{-},\chi,y^{+},y^{-} \right\rbrack ，x = \lbrack P\rbrack$

子问题对偶之后得

$$
\max_{\lambda}\lambda^{T}(b - Tx)\tag{81}
$$

$$
s.t.W^{T}\lambda \leq q\tag{82}
$$

子问题可行时：

$$
\theta \geq \lambda_{P}^{T}(b - Tx)\tag{83}
$$

$$
\lambda_{P}^{T}b \leq \theta + \lambda_{P}^{T}Tx\tag{84}
$$

子问题不可行时：

$$
\lambda_{R}^{T}(b - Tx) \leq 0\tag{85}
$$

主问题为

$$
MP:\min{\quad\sum_{g \in \mathcal{G}}^{}\left\lbrack F(P_{g}) \right\rbrack} + \theta\tag{86}
$$

$s.t.式$（47）（53）-（54）

$$
\lambda_{P}^{T}b \leq \theta + \lambda_{P}^{T}Tx\tag{87}
$$

$$
\lambda_{R}^{T}(b - Tx) \leq 0\tag{88}
$$

主问题的目标值提供了下限，使用子问题的解计算上限。当上限和下限之间的间隙位于要求范围内时，算法循环终止。
