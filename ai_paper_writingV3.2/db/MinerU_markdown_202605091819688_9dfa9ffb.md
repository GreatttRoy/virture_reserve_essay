# Learning mixtures of polynomials of multidimensional probability densities from data using B-spline interpolation

![](images/bb8065e8e908ab563b7d07b860162dad849bb7d0f004ced9befea3708c632874.jpg)


Pedro L. López-Cruz ∗, Concha Bielza, Pedro Larrañaga 

Computational Intelligence Group, Departamento de Inteligencia Artificial, Facultad de Informática, Universidad Politécnica de Madrid, Campus de Montegancedo s/n, 28660 Boadilla del Monte, Madrid, Spain 

# a r t i c l e i n f o

Article history: 

Available online 1 October 2013 

Keywords: 

Mixtures of polynomials 

Interpolation 

Density estimation 

Bayesian classifiers 

# a b s t r a c t

Non-parametric density estimation is an important technique in probabilistic modeling and reasoning with uncertainty. We present a method for learning mixtures of polynomials (MoPs) approximations of one-dimensional and multidimensional probability densities from data. The method is based on basis spline interpolation, where a density is approximated as a linear combination of basis splines. We compute maximum likelihood estimators of the mixing coefficients of the linear combination. The Bayesian information criterion is used as the score function to select the order of the polynomials and the number of pieces of the MoP. The method is evaluated in two ways. First, we test the approximation fitting. We sample artificial datasets from known one-dimensional and multidimensional densities and learn MoP approximations from the datasets. The quality of the approximations is analyzed according to different criteria, and the new proposal is compared with MoPs learned with Lagrange interpolation and mixtures of truncated basis functions. Second, the proposed method is used as a non-parametric density estimation technique in Bayesian classifiers. Two of the most widely studied Bayesian classifiers, i.e., the naive Bayes and tree-augmented naive Bayes classifiers, are implemented and compared. Results on real datasets show that the non-parametric Bayesian classifiers using MoPs are comparable to the kernel density-based Bayesian classifiers. We provide a free R package implementing the proposed methods. 

© 2013 Elsevier Inc. All rights reserved. 

# 1. Introduction

In real life problems, continuous data may not fit any standard parametric distribution. Therefore, the assumption of a parametric shape might yield misleading conclusions or results. Non-parametric density estimation is used to avoid the parametric assumptions in probabilistic modeling and reasoning [1,2]. Non-parametric estimation techniques can be classified in four categories [3]: histograms, orthogonal series, kernels and splines. Histograms are based on transforming the continuous data into discrete data. Discretization is one of the most widely used approaches for data transformation, and a large number of discretization techniques have been proposed in the literature [4,5]. However, important information can be lost during the discretization process. A different approach approximates probability densities by an orthogonal series expansion using, e.g., Hermite, Fourier or trigonometric orthonormal systems of functions. Their main drawback is that the resulting estimate is not a proper density (non-negative and integrating to one). Recently, kernel-based density estimation has received a lot of attention because it provides a flexible and powerful tool for non-parametric density estimation. However, kernel density estimation has to save and analyze the complete training dataset to evaluate the density of each data point. Also, bandwidth selection for kernel density estimation can be challenging and a lot of different approaches have been proposed for finding bandwidth values that accurately model the data without overfitting [6,7]. Finally, splines are piecewise polynomial curves frequently used for approximating arbitrary functions. 

Here, we focus on a family of related models including mixtures of truncated exponentials (MTEs) [8], mixtures of polynomials (MoPs) [9] and mixtures of truncated basis functions (MoTBFs) [10]. Given a continuous random variable X with a probability density function $f _ { X } ( x )$ , the goal is to find an approximation ϕX (x) of $f _ { X } ( x )$ over a closed domain $\Omega _ { X } \subset \mathbb { R } .$ . MTEs approximate $f _ { X } ( x )$ by a linear combination of exponential functions [8]. Additionally, the domain of approximation $\varOmega x$ can be divided into subintervals, and $f _ { X } ( x )$ is approximated (piecewise) in each subinterval using a linear combination of exponential functions. Similarly, MoPs use polynomial functions instead of exponential functions to approximate $f _ { X } ( x )$ in each subinterval of $\varOmega x$ [9]. Recently, MoTBFs [10] have been proposed as a framework for representing hybrid Bayesian networks with continuous and discrete variables. MoTBFs approximate $f _ { X } ( x )$ as a (piecewise) linear combination of truncated basis functions. MTEs and MoPs are particular scenarios of MoTBFs when using exponential or polynomial functions, respectively, as basis functions. MoTBFs, MTEs and MoPs are closed under multiplication, addition and integration. Therefore, exact probabilistic inference can be performed using the Shenoy–Shafer architecture [11]. 

Different methods have been proposed for approximating with MTEs. Cobb et al. [12] provided MTE approximations of seven standard parametric probability density functions. Rumí et al. [13] proposed an iterative least squares algorithm for learning MTE approximations of one-dimensional and conditional probability densities from data. This approach used exponential regression and empirical histograms for density estimation. Romero et al. [14] enhanced the algorithm by applying a kernel smoothing of the probability densities obtained with the empirical histograms. Langseth et al. [15] provided a maximum likelihood (ML) estimation approach for MTE approximations. Polynomial approximation and interpolation techniques have been used to obtain MoPs. Shenoy and West [9] found MoP approximations of known parametric densities by computing their Taylor series expansions. Later, Lagrange interpolating polynomials (LIPs) were used to obtain MoPs [16]. Regarding MoTBFs, Langseth et al. [10] proposed a method for finding approximations of one-dimensional and conditional densities by minimizing the Kullback–Leibler divergence from the MoTBF to the true distribution. Recently, the Kullback–Leibler approach was combined with kernel density estimation techniques to approximate MoTBFs from data [17]. 

In this paper, we present a method for learning MoP approximations of one-dimensional and multidimensional probability densities directly from data. Langseth et al. [18] have shown that only univariate and conditional MoTBFs appear during inference. However, finding MoP approximations of conditional densities is challenging. Polynomials are not closed under division. Therefore, given two multidimensional random variables X and Y, it is not possible to obtain a MoP approximation of the conditional density of X|Y by dividing the MoP approximations of the joint density of (X, Y) and the marginal density of Y. The standard approach for learning approximations of conditional densities in the MoTBF framework involves discretizing the conditioning variables Y. Then, an approximation of the marginal density of X is found for each combination of the (discrete) values of the conditioning variables Y [10,15,19]. Therefore, the correlation between X and Y is captured by the discretization procedure, instead of directly in the functional forms of the MoTBFs. However, some information may be lost during this discretization procedure. Here, we focus on finding MoP approximations of one-dimensional and multidimensional probability densities from data instead. Non-parametric density estimation for multidimensional data is an interesting topic, e.g., a number of multidimensional kernel-based approaches have been proposed [20–23]. These MoP approximations of multidimensional densities could be used inside probabilistic models which do not require conditional densities, e.g., compositional models defined in the valuation-based systems framework [24,25]. Additionally, even though explicit MoP approximations of conditional densities cannot be obtained, it is still possible to compute the value of the conditional density of X|Y for two given values x and y. This conditional density value is computed by dividing the evaluation of the MoP of joint density of (X, Y) for values (x, y) and the evaluation of the MoP of the marginal density of Y for value y. 

The proposed method is based on a probability density estimation technique [26,27] that uses basis spline (B-spline) interpolation [28]. B-splines have some good properties for probability density estimation. B-splines form a basis in the space of piecewise polynomial functions, and the Stone–Weierstrass theorem proves that any continuous function can be approximated arbitrarily well in a closed domain using a polynomial function. Also, B-splines are continuous, differentiable and non-negative. B-splines have been used to find approximations of one-dimensional and two-dimensional probability densities underlying a dataset [27]. Here, we extend the method to n-dimensional MoP approximations of probability densities. The method ensures that the MoP approximation is a valid probability density function, i.e., it is non-negative and integrates to one. Additionally, the proposed method yields continuous MoP approximations. Previous proposals for learning MoPs assume that the mathematical expression of the generating parametric density is known [9] or apply some interpolation technique using the true densities of a set of points [16]. In real settings, this information might not be available because the data may not fit any standard parametric distribution or the true density at the interpolation points may not be known. On the contrary, the proposed method learns the MoP approximations directly from data without assuming any prior knowledge. Additionally, the proposed method is able to fit both one-dimensional and multidimensional joint probability densities. To the best of our knowledge, multidimensional joint probability density estimation has not been attempted with MoPs, MTEs or MoTBFs before. The proposed methodology comprises three steps: First, we use Zong’s B-spline interpolation method [27] to approximate the probability density underlying the data. Second, we develop the approximated B-splines into a MoP function. Third, we use the Bayesian information criterion (BIC) score for model selection. In this way, we can select the order of the polynomials and the number of pieces of the MoP in a principled way, avoiding overfitting and highly complex models. We have implemented a free R package including the proposed methods. 

Finally, we illustrate the use of the proposed methods as a non-parametric density estimation technique for supervised classification problems. Supervised classification [29] studies the problem of assigning a class label to an object based on a set of features that characterize the object. Bayesian classifiers [30] are a kind of Bayesian networks specially designed to solve supervised classification problems. Bayesian classifiers have traditionally dealt with problems where the predictive features are discrete. For hybrid Bayesian classifiers with both continuous and discrete predictive features, the conditional linear Gaussian (CLG) network model [31] has been studied in a number of works, e.g., see [32] for a recent study. However, the Gaussianity assumption and the structural constraints of CLG-based networks can limit the applicability and the performance of these classifiers in real world problems. In these scenarios, discretization approaches can yield better results than CLG-based Bayesian classifiers [33]. Some theoretical analysis of this phenomenon has been given in [34,35]. Kernel density estimation has been proposed as a non-parametric alternative to avoid discretization and the assumptions of CLG-based Bayesian classifiers [36,37]. Also, Bayesian classifiers using MTEs have been studied in [38,39]. Here, we use the proposed methods for learning one-dimensional and multidimensional MoPs from data as a non-parametric density estimation technique in supervised classification problems for the first time. Two of the best-known Bayesian classifier models, i.e., the naive Bayes (NB) classifier [40] and the tree-augmented naive Bayes (TAN) classifier [30], are analyzed. 

The remainder of the paper is organized as follows. Section 2 reviews MoPs and the MoP learning methods reported in the literature. Section 3 details the proposed method for learning MoP approximations of probability densities from data. Section 4 reports the experimental evaluation of the proposed methods for learning MoPs and their use for probability density estimation in Bayesian classifiers. Finally, Section 5 ends with conclusions and future work. 

# 2. Mixtures of polynomials

Let X be a one-dimensional continuous random variable with probability density $f _ { X } ( x )$ . Shenoy and West [9] defined a one-dimensional MoP approximation of $f _ { X } ( x )$ over a closed domain $\Omega _ { X } = [ \epsilon _ { X } , \xi _ { X } ] \subset \mathbb { R }$ as an L X -piece dX -degree piecewise function of the form 

$$
\varphi_ {X} (x) = \left\{ \begin{array}{l l} p _ {l _ {X}} (x) & \text { for } x \in A _ {l _ {X}}, l _ {X} = 1, \dots , L _ {X}, \\ 0 & \text { otherwise }, \end{array} \right. \tag {1}
$$

where $p _ { l _ { X } } ( x ) = b _ { 0 , l _ { X } } + b _ { 1 , l _ { X } } x + b _ { 2 , l _ { X } } x ^ { 2 } + \cdot \cdot \cdot + b _ { d _ { X } , l _ { X } } x ^ { d _ { X } }$ is a polynomial function with degree $d _ { X }$ (and order $r _ { X } = d _ { X } +$ 1), $\{ b _ { 0 , l _ { X } } , \dotsc , b _ { d _ { X } , l _ { X } } \}$ are constants and $A _ { 1 } , \dots , A _ { L _ { X } }$ are disjoint intervals in $\varOmega x$ , which do not depend on x with $\varOmega x =$ $\cup _ { l _ { X } = 1 } ^ { L _ { X } } A _ { l _ { X } } , A _ { i } \cap A _ { j } = \varnothing , i \neq j .$ 

X  Given a vector of n random variables $\mathbf { X } = ( X _ { 1 } , \ldots , X _ { n } )$ and an approximation domain $\varOmega \mathbf { x } = \varOmega \boldsymbol { x } _ { 1 } \times \cdots \times \varOmega \boldsymbol { X } _ { n }$ , Shenoy and West [9] defined an n-dimensional MoP as the product of one-dimensional MoPs as defined in (1): 

$$
\varphi_ {\mathbf {X}} (\mathbf {x}) = \prod_ {i = 1} ^ {n} \varphi_ {X _ {i}} (x _ {i}). \tag {2}
$$

MoPs are closed under multiplication, integration, differentiation and addition. Therefore, the Shenoy–Shafer algorithm [11] can be used to perform exact inference in the associated hybrid Bayesian network. Shenoy and West [9] found MoP approximations of parametric probability density functions by computing the Taylor series expansion around the middle point of each subinterval $A _ { l _ { X } }$ in the MoP. The mathematical expression of the probability density $f _ { X } ( x )$ needs to be known for computing the Taylor series expansion. However, real data might not fit any known parametric density, so the Taylor series expansion cannot be used in practice. Also, Taylor series expansion cannot ensure that MoP approximations are valid densities, i.e., they are continuous, non-negative and integrate to one. Later, Shenoy [16] proposed estimating $p _ { l _ { X } } ( x )$ as the LIP over the Chebyshev points defined in $A _ { l _ { X } }$ . However, the true probability densities of the Chebyshev points in each $A _ { l _ { X } }$ need to be known or estimated beforehand (e.g., using empirical histograms or kernel density estimation techniques). Lagrange interpolation can ensure non-negativity by increasing the order of the polynomials, and continuity by putting interpolation points at the limits of the intervals. However, it cannot ensure that the resulting MoP integrates to one. 

# 3. Learning MoPs using B-spline interpolation

In this section we detail a method for learning MoP approximations of one-dimensional and multidimensional probability densities from data. The proposal does not assume any prior knowledge about the true density underlying the data, as opposed to previously proposed methods such as the Taylor series or the Lagrange interpolation. Also, it ensures that the resulting MoP approximation is continuous, non-negative and integrates to one. Finally, it provides maximum likelihood estimators of some of the parameters in the approximation. The BIC is used as a score for finding appropriate values for the other parameters in a principled way. Section 3.1 introduces B-spline interpolation. Section 3.2 studies MoP approximations of one-dimensional probability densities. Section 3.3 extends the proposed approach to multidimensional densities. Section 3.4 addresses the model selection problem for finding appropriate values for the order and the number of intervals of a MoP. 

![](images/40f24bf6f220fd1ae54286c33ee7d3af57168f2392bbf94e4134e69ddff07fcb.jpg)



(a) B-splines with $r _ { X } = 3$


![](images/2fa8c7760e5b70913ff48229e53c8d8a1f2850fc931fce610861c8eac7138325.jpg)



(b) B-splines with $r _ { X } = 4$



Fig. 1. Ten uniform B-splines defined in the domain $\mathcal { Q } _ { X } = [ 0 , 1 0 ]$ . Each B-spline is shown in a different color. The vertical dashed lines show the knot sequence $\pmb { \delta } = ( a _ { 0 } , \ldots , a _ { L _ { X } } )$ , where $L _ { X } = M _ { X } - r _ { X } + 1$ and $M _ { X } = 1 0$ B-splines. (For interpretation of the references to color in this figure legend, the reader is referred to the web version of this article.)


# 3.1. B-spline interpolation

B-splines or basis splines [28] are polynomial curves that form a basis for the space of piecewise polynomial functions over a closed domain $\mathcal { Q } _ { X } = [ \epsilon _ { X } , \xi _ { X } ] \subset \mathbb { R } \ [ 4 1 ]$ . Therefore, any piecewise polynomial function can be written as a linear combination of B-splines. Zong [27] proposed a method for finding B-spline approximations of one-dimensional and twodimensional probability density functions from data. 

Given a non-decreasing knot sequence of $L _ { X } + 1$ real numbers $\delta x = \{ a _ { 0 } , a _ { 1 } , \ldots , a _ { L _ { X } } \}$ in the approximation domain $\varOmega x =$ $[ \epsilon _ { X } , \xi _ { X } ]$ with $a _ { i - 1 } < a _ { i } , \epsilon _ { X } = a _ { 0 }$ and $\xi _ { X } = a _ { L _ { X } } ,$ , one can define $M _ { X } = L _ { X } + r _ { X } - 1$ different B-splines with order $r _ { X }$ spanning the whole domain $\varOmega _ { X }$ . The j X th B-spline $B _ { X , j _ { X } } ^ { \hat { r } _ { X } } ( x ) , j _ { X } = 1 , \dots , M _ { X }$ , is written as 

$$
B _ {X, j _ {X}} ^ {r _ {X}} (x) = \left(a _ {j _ {X}} - a _ {j _ {X} - r _ {X}}\right) H \left(x - a _ {j _ {X} - r _ {X}}\right) \sum_ {t = 0} ^ {r _ {X}} \frac {\left(a _ {j _ {X} - r _ {X} + t} - x\right) ^ {r _ {X} - 1} H \left(a _ {j _ {X} - r _ {X} + t} - x\right)}{w _ {j _ {X} - r _ {X}} ^ {\prime} \left(a _ {j _ {X} - r _ {X} + t}\right)}, \quad x \in \Omega_ {X}, \tag {3}
$$

where $w _ { j _ { X } - r _ { X } } ^ { \prime } ( x )$ is the first derivative of $\begin{array} { r } { w _ { j _ { X } - r _ { X } } ( x ) = \prod _ { u = 0 } ^ { r _ { X } } ( x - a _ { j _ { X } - r _ { X } + u } ) } \end{array}$ and $H ( x )$ is the Heaviside function 

$$
H (x) = \left\{ \begin{array}{l l} 1 & x \geqslant 0, \\ 0 & x <   0. \end{array} \right.
$$

e.g.  B-splines have a number of interesting properties for approximating probability densities, e.g., BrXX, j X (x) is right-side con- A recursive definition of B-splines and an efficient and well conditioned evaluation algorithm are available, $B _ { X , j _ { X } } ^ { r _ { X } } ( x )$ $\mathbf { e . g . }$ , in [42]. tinuous, differentiable, positive in and zero outside $( a _ { j _ { X } } , a _ { j _ { X } - r _ { X } } )$ [43]. B-splines form a basis in the space of piecewise polynomials and MoPs are piecewise polynomials. Therefore, every MoP can be written as a linear combination of B-splines. Also, given a continuous function $f _ { X } ( x )$ defined in a closed domain $\Omega _ { X } = [ \epsilon _ { X } , \xi _ { X } ] \subset \mathbb { R }$ , the Stone–Weierstrass approximation theorem [44] states that there is a polynomial function $p o l _ { X } ( x )$ that uniformly converges to $f _ { X } ( x )$ with an error less than ζ , i.e., there is a polynomial function $p o l _ { X } ( x )$ so that $\begin{array} { r } { \mathsf { s u p } _ { x \in \Omega _ { X } } | f _ { X } ( x ) - p o l _ { X } ( x ) | < \zeta } \end{array}$ . 

When the points in the knot sequence $\pmb { \delta } _ { X }$ are equally spaced, the B-splines are called uniform. A B-spline $B _ { X , j x } ^ { r _ { X } } ( x )$ can be written as a MoP function (Eq. (1)) with $L _ { X }$ pieces, where each piece $p _ { l _ { X } } ( x )$ is defined as the expansion of Eq. (3) in the interval $A _ { l _ { X } } = [ a _ { l _ { X } - 1 } , a _ { l _ { X } } ) , l _ { X } = 1 , \dots , L _ { X }$ . Fig. 1 shows ten uniform B-splines defined in $\mathcal { Q } _ { X } = [ 0 , 1 0 ] ~ $ for orders (a) $r _ { X } = 3$ and $( { \mathsf { b } } ) r _ { X } = 4$ . With the exception of the B-splines in the limits of $\varOmega _ { X } ,$ we find that each B-spline is non-zero in $r _ { X }$ intervals and zero in the rest. Also, for each interval $A _ { l _ { X } }$ , we find $r _ { X }$ non-zero B-splines. 

# 3.2. Learning one-dimensional MoPs

Zong [27] proposed using B-spline interpolation to find an approximation of the density $f _ { X } ( x )$ as a linear combination of $M _ { X } = L _ { X } + r _ { X } - 1$ B-splines 

$$
\varphi_ {X} (x; \boldsymbol {\alpha}) = \sum_ {j _ {X} = 1} ^ {M _ {X}} \alpha_ {j _ {X}} B _ {X, j _ {X}} ^ {r _ {X}} (x), \quad x \in \Omega_ {X}, \tag {4}
$$

where ${ \pmb { \alpha } } = ( \alpha _ { 1 } , . . . , \alpha _ { M _ { X } } )$ are the mixing coefficients and $B _ { X , j _ { X } } ^ { r _ { X } } ( x ) , \ j _ { X } = 1 , \ldots , M _ { X }$ , are B-splines with order $r _ { X }$ (degree $d _ { X } = r _ { X } - 1 )$ as defined in Eq. (3). MoPs are closed under multiplication and addition. Thus, the linear combination of $M _ { X }$ 

B-splines with order $r _ { X }$ X defined in the interval $r _ { X } ~ ( \operatorname { E q . } \ ( 4 ) )$ $\begin{array} { r } { A _ { l _ { X } } \colon p _ { l _ { X } } ( x ) = \sum _ { j _ { X } = 1 } ^ { M _ { X } } \alpha _ { j _ { X } } B _ { X , j _ { X } } ^ { r _ { X } } ( x ) , \forall x \in A _ { l _ { X } } = [ a _ { l _ { X } - 1 } , a _ { l _ { X } } ) } \end{array}$ yields a MoP function with M X $L _ { X }$ pieces, where each piece . $p _ { l _ { X } } ( x )$ is a polynomial with order 

Therefore, four elements need to be specified to define a MoP using B-spline interpolation: the order $( r _ { X } ) ,$ , the number of intervals/pieces $( L _ { X } )$ , the knot sequence $( \delta _ { X } )$ and the mixing coefficients (α). We used uniform B-splines so the intervals $A _ { l _ { X } }$ have an equal width of $\begin{array} { r } { a _ { l _ { X } } - a _ { l _ { X } - 1 } = \frac { \xi _ { X } - \epsilon _ { X } } { L _ { X } } } \end{array}$ , and $\pmb { \delta } _ { X }$ is easily found. The values of the order $( r _ { X } )$ and the number of intervals $( L _ { X } )$ of the MoP were found by testing different values and selecting the ones with the highest BIC score (see Section $3 . 4 )$ . Zong [27] derived an iterative procedure for computing the ML estimators of the mixing coefficients, $\hat { \pmb { \alpha } } ,$ , in Eq. (4). To ensure that the resulting linear combinationthe optimization procedure introduces two constraints: $\textstyle \sum _ { j _ { X } = 1 } ^ { M _ { X } } \alpha _ { j _ { X } } c _ { j _ { X } } = 1$ alid  and $\alpha _ { j _ { X } } \geqslant 0 , j _ { X } = 1 , \ldots , M _ { X }$ d integrating to one),, where 

$$
c _ {j _ {X}} = \int_ {a _ {j _ {X} - r _ {X}}} ^ {a _ {j _ {X}}} B _ {X, j _ {X}} ^ {r _ {X}} (x) d x = \frac {a _ {j _ {X}} - a _ {j _ {X} - r _ {X}}}{r _ {X}}.
$$

Given a dataset $\mathcal { D } _ { X } = \{ x _ { 1 } , . . . , x _ { N } \}$ with N observations of variable X, the ML estimators of the mixing coefficients are computed using the formula: 

$$
\hat {\alpha} _ {j _ {X}} ^ {(q)} = \frac {1}{N c _ {j _ {X}}} \sum_ {x \in \mathcal {D}} \frac {\hat {\alpha} _ {j _ {X}} ^ {(q - 1)} B _ {X , j _ {X}} ^ {r _ {X}} (x)}{\varphi_ {X} (x ; \hat {\boldsymbol {\alpha}} ^ {(q - 1)})}, \quad j _ {X} = 1, \dots , M _ {X}, \tag {5}
$$

where q is the iterlog-likelihood  of $\mathcal { D } _ { X }$ n number in the optimizagiven the approximation $\varphi _ { X } ( x ; \pmb { \alpha } )$ ess. Zong showed that Eq. (5(Eq. (4)). The initial values $\hat { \alpha } _ { j _ { X } } ^ { ( 0 ) }$ lds the onlare set to $1 / { \sum _ { j _ { X } = 1 } ^ { M _ { X } } c _ { j _ { X } } }$ f the. The relative change in the log-likelihood  of $\mathcal { D } _ { X }$ given $\varphi _ { X } \big ( x ; \hat { \pmb { \alpha } } ^ { ( q ) } \big )$ is used as a stopping criterion, i.e., Eq. (5) iterates until $\Big | \frac { \ell ^ { ( q ) } - \ell ^ { ( q - 1 ) } } { \ell ^ { ( q ) } } \Big | < e ,$ where $\ell ^ { ( q ) }$ is the log-likelihood at iteration q. We used $e = 1 0 ^ { - 6 }$ in our experiments. The computational complexity of this optimization process is $\mathcal { O } ( M _ { X } N q _ { \mathrm { m a x } } )$ , where $q _ { \mathrm { m a x } }$ is the number of iterations of Eq. (5) performed until the optimization converges. Algorithm 1 summarizes the whole process for obtaining a MoP approximation of a probability density function using a dataset. 

Algorithm 1 (Learning a MoP approximation of a one-dimensional probability density from data). 

• Inputs: 

– $\mathcal { D } _ { X } : A$ dataset with N observations $\mathcal { D } _ { X } = \{ x _ { 1 } , \ldots , x _ { N } \}$ 

– $L _ { X } \colon$ The number of pieces of the MoP 

– $r _ { X } :$ The order of the polynomials 

• Output: An L X -piece $( r _ { X } - 1 )$ -degree MoP approximation $\varphi _ { X } ( x ; { \hat { \pmb { \alpha } } } )$ of the probability density underlying the dataset $\mathcal { D } _ { X }$ 

• Steps: 

1. Compute the domain of the approximation $\varOmega _ { X } = [ \epsilon _ { X } , \xi _ { X } ]$ , where $\epsilon _ { X } = \operatorname* { m i n } \{ x _ { 1 } , \dots , x _ { N } \}$ and $\xi _ { X } = \operatorname* { m a x } \{ x _ { 1 } , \ldots , x _ { N } \}$ . 

2. Compute the knot sequence $\delta _ { X } = \{ a _ { 0 } , a _ { 1 } , \ldots , a _ { L _ { X } } \}$ and define the intervals $A _ { l _ { X } } = [ a _ { l _ { X } - 1 } , a _ { l _ { X } } ) , l _ { X } = 1 , \ldots , L _ { X } .$ . 

3. Apply Eq. (3) to build the $M _ { X } = L _ { X } + r _ { X } - 1$ B-splines $B _ { X , j _ { X } } ^ { r _ { X } } ( x )$ Br XX , j X (x). 

4. Apply Eq. (5) iteratively to compute the ML estimators of the mixing coefficients $\hat { \pmb { \alpha } } .$ 

5. Compute the polynomials $p _ { l _ { X } } ( x )$ from Eq. (1) as the linear combination of the B-splines defined for each interval $A _ { l _ { X } }$ , and build the MoP. 

# 3.3. Learning multidimensional MoPs

The approach in Section 3.2 can be intuitively extended to learn MoP approximations of multidimensional joint probability densities. Zong and Lam [26] and Zong [27] studied B-spline approximations of two-dimensional joint probability density functions. Here, we extend their work to general n-dimensional joint probability density functions. Given a vector of n random variables $\mathbf { X } = ( X _ { 1 } , \ldots , X _ { n } )$ , we can approximate the joint probability density function $f _ { \mathbf { X } } ( \mathbf { x } )$ with a multidimensional linear combination of B-splines: 

$$
\varphi_ {\mathbf {X}} (\mathbf {x}; \boldsymbol {\alpha}) = \sum_ { \begin{array}{c} j _ {X _ {1}} = 1, \dots , M _ {X _ {1}} \\ \dots \\ j _ {X _ {n}} = 1, \dots , M _ {X _ {n}} \end{array} } \alpha_ {j _ {X _ {1}}, \dots , j _ {X _ {n}}} \prod_ {i = 1} ^ {n} B _ {X _ {i}, j _ {X _ {i}}} ^ {r _ {X _ {i}}} (x _ {i}), \quad \mathbf {x} \in \Omega_ {\mathbf {X}}, \tag {6}
$$

where $r _ { X _ { i } }$ is the order of the B-splines for variable $X _ { i } , M _ { X _ { i } } = L _ { X _ { i } } + r _ { X _ { i } } - 1$ is the number of B-splines for variable $X _ { i } , ~ L _ { X _ { i } }$ is i the number of pieces for variable $X _ { i } ,$ , and $\alpha _ { j _ { X _ { 1 } } , \dots , j _ { X _ { n } } }$ i i i  i is the mixing coefficient for the combination of B-splines given by the indices $j _ { X _ { 1 } } , \ldots , j _ { X _ { n } } . \mathrm { F i g } . 2 ( \mathbf { a } )$ 1   shows an example of two-dimensional B-splines defined as a linear combination of the product of one-dimensional B-splines as in Eq. (6). The corresponding one-dimensional B-splines are shown in Figs. 2(b) and $2 ( \mathsfit { c } )$ . 

![](images/1145084898126e1271e5e1209eaf343f835792d873da6865399143a3c08a7f29.jpg)



(a） Two-dimensional approximation by a linear combination of the product of one-dimensional Bsplines


![](images/ff821785797eece05aa2337c8408a891565a675ffedfd1cd8e34f16222a0ed64.jpg)



(b) One-dimensional B-splines for $X _ { 1 }$ with $r _ { X _ { 1 } } = 3$


![](images/25392adf837129ebb5b967368562ee9a5690a6c41bde618f3be432c2f5d71da2.jpg)



(c) One-dimensional B-splines for X2 with $r _ { X _ { 2 } } = 4$



Fig. 2. (a) Two-dimensional B-splines defined as the product of one-dimensional B-splines. The domain of the approximation is $\varOmega \mathbf { x } = [ 0 , 6 ] \times [ 0 , 3 ] .$ . Five B-splines are used for each dimension $( M _ { X _ { 1 } } = M _ { X _ { 2 } } = 5 )$ . Different orders are used for dimensions $X _ { 1 } \ ( r _ { X _ { 1 } } = 3 )$ and $X _ { 2 } \ ( r _ { X _ { 2 } } = 4 )$ . Therefore, the number of intervals for each dimension is different, $\mathsf { i . e . , } L _ { X _ { 1 } } = 3$ and $L _ { X _ { 2 } } = 2 .$ . The dashed lines show the two-dimensional subintervals (rectangles Al ) in which the two-dimensional B-splines are defined. (b) One-dimensional B-splines for X . (c) One-dimensional B-splines for X . Each B-spline in (b) and (c) is shown in a different color. (For interpretation of the references to color in this figure legend, the reader is referred to the web version of this article.)


As in the one-dimensional scenario, each B-spline $B _ { X _ { i } , j _ { X _ { i } } } ^ { r _ { X _ { i } } } ( x _ { i } )$ can be written as a MoP, and each product of one-dimensional iB-splines in Eq. (6) yields a multidimensional MoP as defined in Eq. (2). The dimensions in the multidimensional MoP ϕX(x; α) in Eq. (6) are related through the mixing coefficients $\alpha _ { j _ { X _ { 1 } } , \dots , j _ { X _ { n } } }$ , one for each combination of B-splines. 

X1  Xn As in the one-dimensional scenario, we have to specify the number of intervals for each dimension $( L _ { X _ { 1 } } , \ldots , L _ { X _ { n } } ) ,$ , the order of the polynomials for each dimension $( r _ { X _ { 1 } } , \ldots , r _ { X _ { n } } ) ,$ , the knot sequence $\left( \delta \mathbf { x } \right)$ and the mixing coefficients (α) in order to completely define a multidimensional MoP. Here, we found the knot sequence as the Cartesian product of the knot sequences of each dimension $\delta _ { \mathbf { X } } = \delta _ { X _ { 1 } } \times \dots \times \delta _ { X _ { n } }$ , where $\delta _ { X _ { i } }$ are defined to yield equal-width intervals as in the one-dimensional case (see Section 3.2). Similarly, the mixing coefficient vector has one value for each combination of one-dimensional B-splines, i.e., $\pmb { \alpha } = ( \alpha _ { 1 , \dots , 1 } , \dots , \alpha _ { M _ { X _ { 1 } } , \dots , M _ { X _ { n } } } )$ . The resulting MoP has $\Pi _ { i = 1 } ^ { n } L _ { X _ { i } }$ pieces, where each piece $p _ { l _ { X _ { 1 } } , \ldots , l _ { X _ { n } } } ( \mathbf { x } )$ 1 is defined in an n-dimensional hyperrectangle $A _ { l _ { X _ { 1 } } , \dots , l _ { X _ { n } } } = [ a _ { l _ { X _ { 1 } } - 1 } , a _ { l _ { X _ { 1 } } } ] \times \dots \times [ a _ { l _ { X _ { n } } - 1 } , a _ { l _ { X _ { n } } } ]$ . 

Given a dataset with N observations of n-dimensional vectors $\mathcal { D } _ { \mathbf { X } } = \{ \dot { \mathbf { x } } _ { 1 } , \hdots , \dot { \mathbf { x } } _ { N } \} , \ \mathbf { x } _ { z } = ( x _ { z , 1 } , \hdots , x _ { z , n } ) , \ z = 1 , \hdots , N$ , the ML estimators of the mixing coefficients αˆ in Eq. (6) are approached by the iteration formula 

$$
\hat {\alpha} _ {j _ {X _ {1}}, \dots , j _ {X _ {n}}} ^ {(q)} = \frac {1}{N c _ {j _ {X _ {1}} , \dots , j _ {X _ {n}}}} \sum_ {\mathbf {x} \in \mathcal {D} _ {\mathbf {X}}} \frac {\hat {\alpha} _ {j _ {X _ {1}} , \dots , j _ {X _ {n}}} ^ {(q)} \prod_ {i = 1} ^ {n} B _ {X _ {i} , j _ {X _ {i}}} ^ {r _ {X _ {i}}} (x _ {i})}{\varphi_ {\mathbf {X}} (\mathbf {x} ; \hat {\boldsymbol {\alpha}} ^ {(q - 1)})}, \tag {7}
$$

subject to the constraints $\sum { _ { j } } _ { X _ { 1 } = 1 , \ldots , M _ { X _ { 1 } } } \alpha _ { j _ { X _ { 1 } } , \ldots , j _ { X _ { n } } } c _ { j _ { X _ { 1 } } , \ldots , j _ { X _ { n } } } = 1$ and $\alpha _ { j _ { X _ { 1 } } , \dots , j _ { X _ { n } } } \geqslant 0$ , where $j _ { X _ { i } } = 1 , \ldots , M _ { X _ { i } } , i = 1 , \ldots , n ,$ $j _ { X _ { n } } { = } 1 , { \dots } , M _ { X _ { n } }$ and 

$$
c _ {j _ {X _ {1}}, \dots , j _ {X _ {n}}} = \prod_ {i = 1} ^ {n} \int_ {a _ {j _ {X _ {i}}} - r _ {X _ {i}}} ^ {a _ {j _ {X _ {i}}}} B _ {X _ {i}, j _ {X _ {i}}} ^ {r _ {X _ {i}}} (x _ {i}) d x _ {i} = \prod_ {i = 1} ^ {n} \frac {a _ {j _ {X _ {i}}} - a _ {j _ {X _ {i}} - r _ {X _ {i}}}}{r _ {X _ {i}}}.
$$

Algorithm 2 details the steps for learning a MoP approximation of a multidimensional joint density from a dataset of observations. 

Algorithm 2 (Learning a MoP approximation of a multidimensional joint probability density from data). 

• Inputs: 

– ${ \mathcal { D } } _ { \mathbf { X } } { : A }$ dataset with N observations $\mathcal { D } _ { \mathbf { X } } = \{ \mathbf { x } _ { 1 } , \ldots , \mathbf { x } _ { N } \}$ 

– $L _ { X _ { 1 } } , \ldots , L _ { X _ { n } }$ : The number of pieces of the MoP for each dimension 

– $r _ { X _ { 1 } } , \ldots , r _ { X _ { n } }$ : The order of the polynomials for each dimension 

1 n • Output: A multidimensional MoP approximation $\varphi _ { \mathbf { X } } ( \mathbf { x } ; \hat { \pmb { \alpha } } )$ of the joint probability density underlying the dataset $\mathcal { D } _ { \mathbf { X } }$ 

• Steps: 

1. Compute the domain of the approximation for each dimension $\varOmega _ { X _ { i } } = [ \epsilon _ { X _ { i } } , \xi _ { X _ { i } } ] , i = 1 , \ldots , n _ { \mathrm { ~ } }$ , where $\epsilon _ { X _ { i } } = \operatorname* { m i n } \{ x _ { 1 , i } , . . . , x _ { N , i } \}$ and $\xi _ { X _ { i } } = \operatorname* { m a x } \{ x _ { 1 , i } , . . . , x _ { N , i } \}$ . 

i 2. Compute the multidimensional domain of the approximation $\varOmega \mathbf { x } = \varOmega \mathbf { \varSigma } _ { 1 } \times \cdots \times \varOmega \mathbf { \varSigma } _ { X _ { n } }$ 

3. Compute the knot sequence for each dimension $\delta _ { X _ { i } } = \{ a _ { X _ { i } , 0 } , a _ { X _ { i } , 1 } , \ldots , a _ { X _ { i } , L _ { X _ { i } } } \}$ Xn } and define the hyperrectangles $A _ { l _ { X _ { 1 } } , \dots , l _ { X _ { n } } } =$ $[ a _ { l _ { X _ { 1 } } - 1 } , a _ { l _ { X _ { 1 } } } ] \times \cdots \times [ a _ { l _ { X _ { n } } - 1 } , a _ { l _ { X _ { n } } } ]$ for each pi 

$M _ { X _ { i } } = L _ { X _ { i } } + r _ { X _ { i } } - 1$ $B _ { X _ { i } , j _ { X _ { i } } } ^ { r _ { X _ { i } } } ( x _ { i } )$ $i = 1 , \ldots , n$ 

5. Apply Eq. (7) to compute the ML estimators of the mixing coefficients αˆ . 

6. Compute the polynomials $p _ { l _ { X _ { 1 } } , \ldots , l _ { X _ { n } } } ( \mathbf { x } )$ from Eq. (2) as the linear combination of the B-splines in Eq. (6) and build the MoP. 

# 3.4. Model selection

The number of pieces $L _ { X }$ and the order of the polynomials $r _ { X }$ have to be specified a priori in Algorithm 1. Similarly, the parameters $L _ { X _ { i } }$ and $r _ { X _ { i } }$ have to be specified for each variable $X _ { i } , i = 1 , \ldots , n ,$ in Algorithm 2. Since the ML estimators of the mixing coefficients, $\hat { \pmb { \alpha } } ,$ , are computed in Eqs. (5) and (7), we can use a penalized likelihood score to perform model selection in a principled way. Here, we used the BIC [45] to find appropriate values for the order of the polynomials and the number of pieces of the MoP. The BIC score is defined as 

$$
B I C \big (\varphi_ {\mathbf {X}} (\mathbf {x}), \mathcal {D} _ {\mathbf {X}} \big) = \ell \big (\mathcal {D} _ {\mathbf {X}} \big | \varphi_ {\mathbf {X}} (\mathbf {x}) \big) - \frac {\dim (\varphi_ {\mathbf {X}} (\mathbf {x})) \log N}{2}, \tag {8}
$$

where $\ell ( \mathcal { D } \mathbf { x } | \varphi \mathbf { x } ( \mathbf { x } ) )$ is the log-likelihood of the training dataset $\mathcal { D } \mathbf { x }$ given a MoP model ϕX(x), N is the number of observations in the dataset $\mathcal { D } \mathbf { x }$ and $\dim ( \varphi \mathbf { x } ( \mathbf { x } ) )$ is the dimension of the model. Given the knot sequence $\delta \mathbf { x } .$ , the order $r _ { X _ { 1 } } , \ldots , r _ { X _ { n } }$ of the B-splines and the number of pieces $L _ { X _ { 1 } } , \ldots , L _ { X _ { n } }$ , the only free parameters that need to be estimated are the mixing coefficients α of the linear combination of B-splines. Therefore, we used the number of mixing coefficients as a measure of the dimension of the MoP, i.e., dim $\begin{array} { r } { ( \varphi _ { \mathbf { X } } ( \mathbf { x } ) ) = ( \prod _ { i = 1 } ^ { n } M _ { X _ { i } } ) } \end{array}$ ). In all our experiments, we selected the MoP approximation with the highest BIC score. 

# 4. Experiments

We report the results of the experiments to evaluate the proposed methods. Section 4.1 includes the experiments related to MoP learning of probability densities from data. Section 4.2 reports the results of the Bayesian classifiers using MoPs as a non-parametric density estimation technique. Section 4.3 shows a comparison of the evaluation time of MoPs versus kernel density estimation. 


Table 1 Probability density functions used to sample artificial datasets and for learning mixtures of polynomials.


<table><tr><td>Name</td><td>Dimensions</td><td>Distribution</td><td>Domain</td></tr><tr><td>Gauss</td><td>1</td><td><eq>\mathcal{N}(0,1)</eq></td><td>[-3,3]</td></tr><tr><td>Exp</td><td>1</td><td>Exp(1)</td><td>[0,3]</td></tr><tr><td>Chisq</td><td>1</td><td><eq>\chi^{2}_{3}</eq></td><td>[0,8]</td></tr><tr><td>MixGauss</td><td>1</td><td><eq>0.5\mathcal{N}(0,1)+0.5\mathcal{N}(4,1)</eq></td><td>[-3,7]</td></tr><tr><td>Mix1d</td><td>1</td><td><eq>0.8\chi^{2}(3)+0.2\mathcal{N}(7,1)</eq></td><td>[0,10]</td></tr><tr><td>Gauss2d</td><td>2</td><td><eq>\mathcal{N}\left((0,0), \begin{pmatrix} 1 &amp; 0 \\ 0 &amp; 1 \end{pmatrix}\right)</eq></td><td>[-3,3] × [-3,3]</td></tr><tr><td>Mix2d</td><td>2</td><td><eq>0.7\mathcal{N}\left((5,6), \begin{pmatrix} 0.5 &amp; 0.3 \\ 0.3 &amp; 0.5 \end{pmatrix}\right)</eq><eq>+0.3\mathcal{N}\left((7,6.5), \begin{pmatrix} 0.4 &amp; -0.2 \\ -0.2 &amp; 0.4 \end{pmatrix}\right)</eq></td><td>[3,8] × [4,8]</td></tr><tr><td>Mix3d</td><td>3</td><td><eq>0.4\mathcal{N}\left((3,5.5,4), \begin{pmatrix} 1 &amp; 0.5 &amp; 0.3 \\ 0.5 &amp; 0.5 &amp; 0 \\ 0.3 &amp; 0 &amp; 1 \end{pmatrix}\right)</eq><eq>+0.6\mathcal{N}\left((4,4,2), \begin{pmatrix} 1 &amp; 0.75 &amp; -0.1 \\ 0.75 &amp; 1.5 &amp; -0.2 \\ -0.1 &amp; -0.2 &amp; 2 \end{pmatrix}\right)</eq></td><td>[2,7] × [1,7] × [0,8]</td></tr></table>

# 4.1. Experiments with MoP approximations

In this section we report the experiments on the MoP approximations of one-dimensional and multidimensional probability densities from data. 

# 4.1.1. Artificial datasets

We sampled datasets with different number of observations N from known one-dimensional and multidimensional densities with different shapes. The study included both known parametric probability densities and mixtures of densities. Table 1 shows the name of the datasets, the respective probability distributions and the domains of approximation. 

# 4.1.2. Comparison measures

We used different measures to evaluate the quality of the MoPs learned from the datasets. First, two measures are reported to analyze the goodness of fit of the MoPs to the datasets from which they were learned: 

• The log-likelihood () of the dataset given the MoP. We used both the training dataset and a test dataset with the same size as the training dataset. 

• The BIC score of the dataset given the MoP. We used both the training dataset and a test dataset with the same size as the training dataset. 

Additionally, we report three measures for evaluating how close the MoP approximation is to the true density which generated the training datasets (Table 1): 

• The Kullback–Leibler (KL) divergence [46] of the MoP ϕX(x) from the true density $f _ { \mathbf { X } } ( \mathbf { x } )$ : 

$$
K L \big (f _ {\mathbf {X}} (\mathbf {x}), \varphi_ {\mathbf {X}} (\mathbf {x}) \big) = \int_ {\Omega_ {\mathbf {X}}} f _ {\mathbf {X}} (\mathbf {x}) \log \frac {f _ {\mathbf {X}} (\mathbf {x})}{\varphi_ {\mathbf {X}} (\mathbf {x})} d \mathbf {x}.
$$

• The mean squared error (MSE) between the MoP ϕX(x) and the true density fX(x): 

$$
M S E \big (f _ {\mathbf {X}} (\mathbf {x}), \varphi_ {\mathbf {X}} (\mathbf {x}) \big) = \int_ {\Omega_ {\mathbf {X}}} f _ {\mathbf {X}} (\mathbf {x}) \big (f _ {\mathbf {X}} (\mathbf {x}) - \varphi_ {\mathbf {X}} (\mathbf {x}) \big) ^ {2} d \mathbf {x}.
$$

• The maximum absolute error (MAE) between the MoP $\varphi _ { \mathbf { X } } ( \mathbf { x } )$ and the true density $f _ { \mathbf { X } } ( \mathbf { x } )$ : 

$$
M A E \big (f _ {\mathbf {X}} (\mathbf {x}), \varphi_ {\mathbf {X}} (\mathbf {x}) \big) = \max _ {\mathbf {x} \in \Omega_ {\mathbf {X}}} \big | f _ {\mathbf {X}} (\mathbf {x}) - \varphi_ {\mathbf {X}} (\mathbf {x}) \big |.
$$

The MoP ϕX(x) needs to be a proper density (non-negative and integrating to one in ΩX) to compute the log-likelihood and the BIC scores. Similarly, both the MoP ϕX(x) and the true density $f _ { \mathbf { X } } ( \mathbf { x } )$ need to be proper densities in the domain $\varOmega \mathbf { x }$ to compute the KL divergence. MoPs using B-splines learned with Algorithms 1 and 2 are ensured to be non-negative and integrate to one in $\varOmega \mathbf { x }$ (see Sections 3.2 and 3.3). MoTBFs learned using the approach in [17] are valid densities (see Section 4.1.3). Also, non-negative MoPs learned using LIPs were considered and normalized to integrate to one in $\varOmega \mathbf { x }$ (see 

Section 4.1.3). Finally, the true probability densities $f _ { \mathbf { X } } ( \mathbf { x } )$ also need to be normalized because a (small) part of the density mass lays outside the domain of approximation $\varOmega \mathbf { x } .$ Thus, a normalization constant $\begin{array} { r } { T = \int _ { \Omega \mathbf { x } } f _ { \mathbf { X } } ( \mathbf { x } ) } \end{array}$ dx was computed and the true density values $f _ { \mathbf { X } } ( \mathbf { x } )$ were normalized by multiplying them by $1 / T$ when computing KL, MSE and MAE. 

The integrals in the KL divergence and the MSE were computed using an adaptive quadrature integration procedure available in R [47,48]. To avoid local maxima, the MAE was computed from the density differences on 1000 equally-spaced points defined in the domain $\varOmega \mathbf { x } .$ Then, the 50 points yielding the maximum values of $| f _ { \mathbf { X } } ( \mathbf { x } ) - \varphi _ { \mathbf { X } } ( \mathbf { x } ) |$ | in the equally-spaced grid were used as starting values of a non-linear optimization algorithm bounded to the interval $\varOmega \mathbf { x }$ (nlminb function in R) to find the global maximum. 

# 4.1.3. Related work

We compared the proposed method for learning MoP approximations of one-dimensional densities from data with two proposals from the literature: 

• MoP approximation using Lagrange interpolating polynomials: The results were compared with the MoPs obtained by computing the LIP over the Chebyshev points defined in each interval independently [16]. The density at the Chebyshev points was estimated using kernel density estimation. Gaussian kernels with the normal scale bandwidth were computed using the ks package [49]. We considered different values for the order $r _ { X }$ and the number of pieces $L _ { X }$ of the MoP. Equal-width intervals $A _ { l _ { X } }$ were assumed for each piece $l _ { X } = 1 , \ldots , L _ { X }$ . The BIC score (see Section 3.4) was used to select appropriate values for the order $r _ { X }$ and the number of pieces $L _ { X }$ of the MoPs. Here, the number of polynomial coefficients different from zero was used as a measure of the dimension of the model $\mathrm { d i m } ( \varphi _ { X } ( x ) )$ in Eq. (8). 

We checked whether or not the MoP approximations learned with LIPs yielded negative values. To check this situation, the values of ϕX (x) were computed at 1000 equally-spaced points in $\varOmega x$ . Then, the points corresponding to local minima values of $\varphi _ { X } ( x )$ were found. These points were used as the starting points for a non-linear optimization procedure (nlminb function in R) to find the global minimum $\upsilon = \mathrm { m i n } _ { x \in \Omega _ { X } } \varphi _ { X } ( x )$ . If the MoP yielded negative values, the minimum value of the function was added to the MoP: $\varphi _ { X } ( x ) \gets \varphi _ { X } ( x ) - \upsilon .$ . Then, the normalization constant was computed as $\begin{array} { r } { T = \int _ { \Omega _ { X } } \varphi _ { X } ( x ) \ d x \qquad } \end{array}$ dx and the MoP was normalized by computing $\begin{array} { r } { \varphi _ { X } ( x )  \frac { 1 } { T } \varphi _ { X } ( x ) } \end{array}$ . These two steps (finding X the minimum value and normalizing) were repeated until the final MoP $\varphi _ { X } ( x )$ was non-negative. Thus, we ensured that $\varphi _ { X } ( x )$ learned with LIPs was non-negative and integrated to one in $\varOmega x$ . Other options could be considered to ensure that the MoP approximations with LIPs are proper densities, e.g., see [50]. 

As opposed to the one-dimensional scenario, multidimensional Lagrange interpolation is more challenging [51], although some approaches have been proposed for two-dimensional scenarios, e.g., see [52–54]. Additionally, estimating the densities at the interpolation nodes is more difficult in multidimensional domains than in the one-dimensional scenario. 

• Mixtures of Truncated Basis Functions: We compared the proposed approach with the method proposed in [17] for learning MoTBF approximations of one-dimensional densities from data. MoPs are a particular scenario of MoTBFs when using polynomials as basis functions. Here, we used Legendre polynomials as basis functions. The MoTBF approximations obtained in [17] are valid densities, i.e., non-negative and integrating to one. Additionally, the approach does not split the domain of approximation $\varOmega x$ , i.e., the resulting MoTBF has only one piece $( L \chi = 1 )$ and it is therefore continuous. We considered Legendre polynomials up to order $r _ { X } = 7$ . The BIC score was used to select the order $r _ { X }$ of the final MoTBF approximation. 

# 4.1.4. Results for one-dimensional datasets

We analyzed the behavior of Algorithm 1 used to build MoP approximations of probability densities from data using artificial examples. For each one of the datasets in Table 1, we sampled ten training sets and ten test sets with $N =$ 50, 100, 500, 1000 observations each. From each training dataset, we found a MoP approximation of the probability density underlying the data using Algorithm 1. We considered different values for the order of the polynomials $r _ { X } = 2 , \ldots , 5$ and the number of intervals/pieces $L _ { X } = 1 , \dots , 1 0$ . 

Fig. 3 shows the MoP approximations for each of the one-dimensional datasets in Table 1. For the first repetition, the MoPs with the highest BIC score in the training dataset with N = 1000 are shown. The MoPs learned with the proposed Algorithm 1 (dashed lines) are continuous, non-negative and integrate to one. Eq. (9) is an example of the MoP with the highest BIC score learned with Algorithm 1 for the Mix1d dataset $( L \chi = 5$ and $r _ { X } = 3 )$ in Fig. 3(d): 

$$
\varphi_ {X} (x) = \left\{ \begin{array}{l l} 0. 1 0 0 6 + 0. 1 2 6 6 x - 0. 0 4 5 1 x ^ {2}, & 0 \leqslant x \leqslant 2, \\ 0. 3 0 3 8 - 0. 0 7 6 6 x + 0. 0 0 5 7 x ^ {2}, & 2 \leqslant x \leqslant 4, \\ 0. 4 8 4 3 - 0. 1 6 6 8 x + 0. 0 1 6 9 x ^ {2}, & 4 \leqslant x \leqslant 6, \\ - 1. 0 0 2 8 + 0. 3 2 8 9 x - 0. 0 2 4 4 x ^ {2}, & 6 \leqslant x \leqslant 8, \\ 1. 6 1 8 7 - 0. 3 2 6 5 x + 0. 0 1 6 6 x ^ {2}, & 8 \leqslant x \leqslant 1 0. \end{array} \right. \tag {9}
$$

It is easy to check that the MoP in Eq. (9) is continuous for $x = 2 , 4 , 6 , 8$ and that the integral of $\varphi _ { X } ( x )$ in $\varOmega _ { X } = [ 0$ , 10] is 1. 

Table 2 shows the numerical comparison of the MoPs learned using B-splines, LIPs and the MoTBF approach for the one-dimensional datasets in Table 1. For each of the ten experiments, we selected the MoP with the highest BIC score (8) in training. Table 2 reports the mean of the ten values for the number of pieces $( L _ { X } )$ , order of the polynomials $( r _ { X } )$ , number 

Table 2 

Co mpari s o n o f M o Ps learne d fro m data us i ng B - s p l i ne s ( Algo rithm 1 ) with LI Ps and M oTB Fs ( S ectio n 4.1 .3 ) . Fo r each o f the te n repetitio ns , the M o P with the highe st B I C s co re i n trai ni ng was s e lecte d , and the mean values of the performance measures were reported : order of the polynomials ( rX ), number of pieces ( L X ), number of free parameters to estimate ( #par), Kullback–Leibler divergence ( KL), mean squared e rro r ( M S E ) and maxi mum ab s o lute e rro r ( MAE ) . The b e st ( lowe st ) value fo r each datas et, trai ni ng s i ze ( N ) and pe rfo rmance meas ure i s s hown i n bo ld . Stati stical ly s igni fi cant re s ults o f M o Ps us i ng B - s p l i ne s with respect to LIPs and MoTBFs are marked with ∗ and † respectively. A Wilcoxon signed-rank tests was used with α = 0 . 05 . 

<table><tr><td rowspan="2"></td><td colspan="5">B-splines</td><td colspan="5">LIP</td><td colspan="5">MoTBF</td></tr><tr><td>Gauss</td><td>Exp</td><td>Chisq</td><td>MixGauss</td><td>Mix1d</td><td>Gauss</td><td>Exp</td><td>Chisq</td><td>MixGauss</td><td>Mix1d</td><td>Gauss</td><td>Exp</td><td>Chisq</td><td>MixGauss</td><td>Mix1d</td></tr><tr><td colspan="16">N = 50</td></tr><tr><td><eq>r_X</eq></td><td><eq>2.1^{*\dagger}</eq></td><td><eq>2.3^{*\dagger}</eq></td><td>2.0</td><td>2.6</td><td>2.0</td><td>3.8</td><td>3.5</td><td>2.3</td><td>3.0</td><td>2.0</td><td>4.4</td><td>3.2</td><td>2.5</td><td>2.1</td><td>1.9</td></tr><tr><td><eq>L_X</eq></td><td>2.7</td><td>1.1</td><td>1.0</td><td>2.9</td><td>1.2</td><td>1.4*</td><td>1.2</td><td>1.0</td><td>1.3</td><td>1.0</td><td><eq>1.0^{\dagger}</eq></td><td>1.0</td><td>1.0</td><td>1.0</td><td>1.0</td></tr><tr><td>#par</td><td>3.8</td><td><eq>2.4^{*\dagger}</eq></td><td>2.0</td><td>4.5</td><td>2.2</td><td>4.6</td><td>3.9</td><td>2.3</td><td>3.8</td><td>2.0</td><td>4.4</td><td>3.2</td><td>2.5</td><td><eq>2.1^{\dagger}</eq></td><td>1.9</td></tr><tr><td>KL</td><td>0.2303</td><td>0.0342</td><td><eq>0.0259^{*}</eq></td><td>0.1606</td><td>0.0434</td><td>0.0728</td><td>0.0555</td><td>0.0384</td><td>0.1205</td><td>0.0417</td><td>0.1796</td><td>0.0341</td><td>0.0482</td><td>0.2168</td><td>0.0522</td></tr><tr><td>MSE</td><td>0.0045</td><td>0.0199</td><td>0.0010</td><td><eq>0.0024^{\dagger}</eq></td><td>0.0008</td><td>0.0045</td><td>0.0148</td><td>0.0013</td><td>0.0028</td><td>0.0008</td><td>0.0121</td><td><eq>0.0085^{\dagger}</eq></td><td>0.0016</td><td>0.0040</td><td>0.0010</td></tr><tr><td>MAE</td><td>0.1064</td><td>0.3018</td><td>0.2461</td><td>0.0922</td><td>0.1889</td><td>0.1049</td><td>0.2564</td><td>0.2330</td><td>0.0880</td><td>0.1715*</td><td>0.1619</td><td><eq>0.1706^{\dagger}</eq></td><td>0.2332</td><td>0.1015</td><td><eq>0.1682^{\dagger}</eq></td></tr><tr><td colspan="16">N = 100</td></tr><tr><td><eq>r_X</eq></td><td><eq>2.3^{*\dagger}</eq></td><td><eq>2.1^{*\dagger}</eq></td><td><eq>2.0^{\dagger}</eq></td><td>2.4</td><td>2.0</td><td>3.9</td><td>3.4</td><td>2.1</td><td>3.0</td><td>2.0</td><td>4.0</td><td>3.5</td><td>3.3</td><td>3.1</td><td>2.4</td></tr><tr><td><eq>L_X</eq></td><td>3.6</td><td>1.5</td><td>1.4</td><td>4.1</td><td>1.2</td><td>1.5*</td><td>1.1</td><td>1.1</td><td>2.1*</td><td>1.0</td><td><eq>1.0^{\dagger}</eq></td><td><eq>1.0^{\dagger}</eq></td><td>1.0</td><td><eq>1.0^{\dagger}</eq></td><td>1.0</td></tr><tr><td>#par</td><td>4.9</td><td><eq>2.6^{*\dagger}</eq></td><td>2.4</td><td>5.5</td><td>2.2</td><td>5.3</td><td>3.6</td><td>2.3</td><td>6.0</td><td>2.0</td><td>4.0</td><td>3.5</td><td>3.3</td><td><eq>3.1^{\dagger}</eq></td><td>2.4</td></tr><tr><td>KL</td><td><eq>0.0359^{\dagger}</eq></td><td>0.0265*</td><td>0.0311</td><td><eq>0.0623^{\dagger}</eq></td><td>0.0410</td><td>0.0356</td><td>0.0551</td><td>0.0301</td><td>0.0715</td><td>0.0416</td><td>0.1858</td><td>0.0242</td><td>0.0513</td><td>0.1432</td><td>0.0389</td></tr><tr><td>MSE</td><td><eq>0.0019^{\dagger}</eq></td><td>0.0159</td><td>0.0013</td><td><eq>0.0015^{\dagger}</eq></td><td>0.0008</td><td>0.0019</td><td>0.0186</td><td>0.0012</td><td>0.0018</td><td>0.0008</td><td>0.0131</td><td>0.0077</td><td>0.0015</td><td>0.0033</td><td>0.0007</td></tr><tr><td>MAE</td><td><eq>0.0880^{\dagger}</eq></td><td>0.2670</td><td>0.2368</td><td><eq>0.0707^{\dagger}</eq></td><td>0.1909</td><td>0.0948</td><td>0.3041</td><td>0.2397</td><td>0.0821</td><td>0.1825</td><td>0.1638</td><td>0.1704</td><td>0.2086</td><td>0.0941</td><td><eq>0.1661^{\dagger}</eq></td></tr><tr><td colspan="16">N = 500</td></tr><tr><td><eq>r_X</eq></td><td><eq>2.8^{\dagger}</eq></td><td>2.7</td><td><eq>2.6^{\dagger}</eq></td><td>2.8*</td><td>2.9</td><td>3.5</td><td>3.4</td><td>3.1</td><td>3.8</td><td>2.4</td><td>4.6</td><td>3.4</td><td>4.5</td><td>3.7</td><td>4.6</td></tr><tr><td><eq>L_X</eq></td><td>3.2</td><td>1.3</td><td>1.4</td><td>5.6</td><td>2.9</td><td>1.8*</td><td>1.9</td><td>1.0</td><td>2.7*</td><td>1.4*</td><td><eq>1.0^{\dagger}</eq></td><td>1.0</td><td>1.0</td><td><eq>1.0^{\dagger}</eq></td><td><eq>1.0^{\dagger}</eq></td></tr><tr><td>#par</td><td>5.0*</td><td><eq>3.0^{*}</eq></td><td><eq>3.0^{\dagger}</eq></td><td>7.4*</td><td>4.8</td><td>6.0</td><td>5.3</td><td>3.1</td><td>9.8</td><td>3.6</td><td>4.6</td><td>3.4</td><td>4.5</td><td><eq>3.7^{\dagger}</eq></td><td>4.6</td></tr><tr><td>KL</td><td><eq>0.0069^{*\dagger}</eq></td><td><eq>0.0041^{*}</eq></td><td>0.0190</td><td><eq>0.0078^{*\dagger}</eq></td><td>0.0205</td><td>0.0148</td><td>0.0131</td><td>0.0215</td><td>0.0201</td><td>0.0305</td><td>0.1120</td><td>0.0092</td><td>0.0158</td><td>0.1327</td><td>0.0213</td></tr><tr><td>MSE</td><td><eq>0.0003^{*\dagger}</eq></td><td>0.0030</td><td>0.0009</td><td><eq>0.0002^{\dagger}</eq></td><td>0.0004</td><td>0.0008</td><td>0.0039</td><td>0.0009</td><td>0.0005</td><td>0.0006</td><td>0.0075</td><td>0.0022</td><td><eq>0.0004^{\dagger}</eq></td><td>0.0030</td><td>0.0004</td></tr><tr><td>MAE</td><td><eq>0.0336^{*\dagger}</eq></td><td>0.1434</td><td>0.2079</td><td><eq>0.0277^{\dagger}</eq></td><td>0.1389</td><td>0.0552</td><td>0.1486</td><td>0.1926</td><td>0.0401</td><td>0.1657</td><td>0.1136</td><td><eq>0.1014^{\dagger}</eq></td><td>0.1687</td><td>0.0924</td><td>0.1206</td></tr><tr><td colspan="16">N = 1000</td></tr><tr><td><eq>r_X</eq></td><td><eq>2.9^{\dagger}</eq></td><td>2.8*</td><td><eq>3.6^{\dagger}</eq></td><td>2.9*</td><td><eq>3.3^{\dagger}</eq></td><td>3.3</td><td>4.2</td><td>4.0</td><td>3.8</td><td>3.3</td><td>5.1</td><td>3.8</td><td>6.0</td><td>3.7</td><td>6.6</td></tr><tr><td><eq>L_X</eq></td><td>3.2</td><td>1.6</td><td>2.7</td><td>5.2</td><td>4.2</td><td>2.2*</td><td>1.5</td><td>1.0*</td><td>3.1*</td><td>2.5*</td><td><eq>1.0^{\dagger}</eq></td><td><eq>1.0^{\dagger}</eq></td><td><eq>1.0^{\dagger}</eq></td><td><eq>1.0^{\dagger}</eq></td><td><eq>1.0^{\dagger}</eq></td></tr><tr><td>#par</td><td>5.1*</td><td><eq>3.4^{*}</eq></td><td>5.3</td><td>7.1*</td><td>6.5*</td><td>7.2</td><td>5.6</td><td>4.0</td><td>11.1</td><td>7.7</td><td>5.1</td><td>3.8</td><td>6.0</td><td><eq>3.7^{\dagger}</eq></td><td>6.6</td></tr><tr><td>KL</td><td><eq>0.0043^{*\dagger}</eq></td><td><eq>0.0031^{*}</eq></td><td><eq>0.0071^{*}</eq></td><td><eq>0.0047^{*\dagger}</eq></td><td><eq>0.0068^{*}</eq></td><td>0.0087</td><td>0.0074</td><td>0.0151</td><td>0.0115</td><td>0.0120</td><td>0.1056</td><td>0.0082</td><td>0.0109</td><td>0.1199</td><td>0.0118</td></tr><tr><td>MSE</td><td><eq>0.0003^{*\dagger}</eq></td><td>0.0022</td><td><eq>0.0003^{*}</eq></td><td><eq>0.0001^{*\dagger}</eq></td><td><eq>0.0002^{*}</eq></td><td>0.0006</td><td>0.0018</td><td>0.0006</td><td>0.0002</td><td>0.0004</td><td>0.0067</td><td><eq>0.0017</eq></td><td>0.0003</td><td>0.0029</td><td>0.0002</td></tr><tr><td>MAE</td><td><eq>0.0311^{*\dagger}</eq></td><td>0.1199</td><td>0.1551</td><td><eq>0.0188^{*\dagger}</eq></td><td>0.0982</td><td>0.0511</td><td><eq>0.0927</eq></td><td>0.1724</td><td>0.0288</td><td>0.0995</td><td>0.1054</td><td>0.1363</td><td><eq>0.1298</eq></td><td>0.0930</td><td>0.1002</td></tr></table>

![](images/b4196a11505dd49958c5f684bbda904925a28c0880553b897260e55c5ed34a99.jpg)



(a) Gauss


![](images/ccb6364f05030d34e361e1b19b03d736cbfc71a0f905449abcc11f54722f43b6.jpg)



(b) Exp


![](images/bf5ad6b83a5e546fc79b6ba1cc9360da994b449d4405b79bef0081d9939b484b.jpg)



(c) Chisq


![](images/2a74b2f2045ced515d161790c28cce21d592d54cae647fcda58b5ef5128c0366.jpg)



(d) MixGauss


![](images/8d289de73fc1eebdf9ff48d2135c84519152890ca6881118af4aa98ba69e0281.jpg)



(e)Mix1d



Fig. 3. MoP approximations learned from a training dataset of N = 1000 observations. The MoPs with the highest BIC score for the first training dataset learned with Algorithm 1 (dashed lines), using Lagrange interpolating polynomials (thin solid lines) and using MoTBFs (dotted lines) are shown. A thick solid line represents the true density used to generate the training datasets. An equal-frequency histogram of the training dataset is displayed in gray. Crosses along the horizontal axis mark the limits of the intervals for the MoPs learned with Algorithm 1, whereas circles mark the intervals for the MoPs learned with Lagrange interpolating polynomials. MoTBFs do not split the approximation domain.


of free parameters to be estimated from data (#par), KL divergence, MSE and MAE. The best result out of the three methods (B-splines, LIP and MoTBF) is highlighted in bold for each dataset, sample size (N) and performance measure. We performed a non-parametric Wilcoxon paired signed-rank test to check whether or not the differences between the methods (B-splines vs. LIPs and MoTBFs) in the ten repetitions were significant. Statistically significant differences between B-splines and LIPs at a significance level α = 0.05 are marked with an asterisk (∗). Similarly, statistically significant differences between B-splines and MoTBFs are shown with † symbols. In general, we can see that the three methods performed similarly in datasets with fewer observations (N = 50, 100) according to KL, MSE and MAE. However, for larger sample sizes (N = 1000), MoPs learned with the proposed approach yielded the best result in all but three scenarios (MSE and MAE for Exp dataset, and MAE for Chisq dataset). 

According to the KL divergence and MSE, MoPs learned with LIPs did not significantly outperform MoPs learned with B-splines in any experiment. On the other hand, MoPs learned with B-splines frequently outperformed MoPs learned with LIPs, specially in datasets with higher sample sizes (N = 500, 1000). Regarding the MAE values, MoPs learned with LIPs significantly outperformed MoPs learned with B-splines in only one scenario (Mix1d dataset with N = 50). On the other hand, MoPs learned with B-splines significantly outperformed MoPs learned with LIPs according to MAE in three scenarios (Gauss dataset with N = 500, 1000 and MixGauss dataset with N = 1000). In general, MoPs learned with B-splines had a lower order $r _ { X }$ than MoPs learned with LIPs, whereas MoPs learned with LIPs had fewer pieces $L _ { X }$ than MoPs learned with B-splines. MoPs learned with B-splines frequently outperformed MoPs learned with LIPs regarding the number of free 

Table 3 

Goodness of fit to training data of MoPs learned using B-splines, LIPs or MoTBFs. For each of the ten repetitions, the MoP with the highest BIC score in training was selected. The mean of the BIC and the log-likelihood values for the training datasets were reported. The best (highest) values for each dataset, training size (N) and performance measure are shown in bold. Statistically significant results of MoPs using B-splines with respect to LIPs and MoTBFs are marked with ∗ and †, respectively. A Wilcoxon signed-rank tests was used with α = 0.05. 

<table><tr><td></td><td>Gauss</td><td>Exp</td><td>Chisq</td><td>MixGauss</td><td>Mix1d</td></tr><tr><td colspan="6">B-spline</td></tr><tr><td>N = 50</td><td></td><td></td><td></td><td></td><td></td></tr><tr><td><eq>\ell</eq></td><td>-74.2434</td><td>-92.9197</td><td>-129.8114</td><td>-105.4568*</td><td>-121.8635*</td></tr><tr><td>BIC</td><td>-81.6763*</td><td>-97.6141</td><td>-133.7234</td><td>-114.2589*</td><td>-126.1668*</td></tr><tr><td>N = 100</td><td></td><td></td><td></td><td></td><td></td></tr><tr><td><eq>\ell</eq></td><td>-140.3938*†</td><td>-202.9901</td><td>-298.2955*</td><td>-204.5909*†</td><td>-238.3183*</td></tr><tr><td>BIC</td><td>-151.6765*†</td><td>-208.9768</td><td>-303.8217*</td><td>-217.2551*†</td><td>-243.3840*</td></tr><tr><td>N = 500</td><td></td><td></td><td></td><td></td><td></td></tr><tr><td><eq>\ell</eq></td><td>-742.0852*</td><td>-936.4823</td><td>-1430.2364*</td><td>-1034.8860*†</td><td>-1251.5952*</td></tr><tr><td>BIC</td><td>-757.6217*</td><td>-945.8042</td><td>-1439.5583*</td><td>-1057.8801*†</td><td>-1266.5103*</td></tr><tr><td>N = 1000</td><td></td><td></td><td></td><td></td><td></td></tr><tr><td><eq>\ell</eq></td><td>-1465.4902</td><td>-1894.6422</td><td>-2820.4319*</td><td>-2086.0252*†</td><td>-2432.0485</td></tr><tr><td>BIC</td><td>-1483.1049*</td><td>-1906.3854</td><td>-2838.7374*</td><td>-2110.5478*†</td><td>-2454.4987*</td></tr><tr><td colspan="6">LIP</td></tr><tr><td>N = 50</td><td></td><td></td><td></td><td></td><td></td></tr><tr><td><eq>\ell</eq></td><td>-75.2285</td><td>-56.9162*</td><td>-129.5575</td><td>-108.8679</td><td>-122.4329</td></tr><tr><td>BIC</td><td>-84.2261</td><td>-64.5446*</td><td>-134.0564</td><td>-116.3008</td><td>-126.3449</td></tr><tr><td>N = 100</td><td></td><td></td><td></td><td></td><td></td></tr><tr><td><eq>\ell</eq></td><td>-141.4615</td><td>-107.7676*</td><td>-298.8976</td><td>-207.8215</td><td>-238.9595</td></tr><tr><td>BIC</td><td>-153.6652</td><td>-116.0569*</td><td>-304.1935</td><td>-221.6370</td><td>-243.5647</td></tr><tr><td>N = 500</td><td></td><td></td><td></td><td></td><td></td></tr><tr><td><eq>\ell</eq></td><td>-744.4494</td><td>-505.7897*</td><td>-1431.0348</td><td>-1039.7299</td><td>-1259.1202</td></tr><tr><td>BIC</td><td>-763.0932</td><td>-522.2584*</td><td>-1440.6675</td><td>-1070.1815</td><td>-1270.3065</td></tr><tr><td>N = 1000</td><td></td><td></td><td></td><td></td><td></td></tr><tr><td><eq>\ell</eq></td><td>-1467.9710</td><td>-1026.9327*</td><td>-2828.6025</td><td>-2089.9849</td><td>-2435.6393</td></tr><tr><td>BIC</td><td>-1492.8390</td><td>-1046.2744*</td><td>-2842.4180</td><td>-2128.3230</td><td>-2462.2342</td></tr><tr><td colspan="6">MoTBF</td></tr><tr><td>N = 50</td><td></td><td></td><td></td><td></td><td></td></tr><tr><td><eq>\ell</eq></td><td>-78.7599</td><td>-44.8323†</td><td>-101.4539†</td><td>-112.4362</td><td>-110.8565</td></tr><tr><td>BIC</td><td>-87.3664</td><td>-51.0915†</td><td>-106.3439†</td><td>-116.5438</td><td>-114.5729</td></tr><tr><td>N = 100</td><td></td><td></td><td></td><td></td><td></td></tr><tr><td><eq>\ell</eq></td><td>-158.4464</td><td>-99.4518†</td><td>-200.9559†</td><td>-218.4757</td><td>-219.0745</td></tr><tr><td>BIC</td><td>-167.6568</td><td>-107.5109†</td><td>-208.5544†</td><td>-225.6137</td><td>-224.6007</td></tr><tr><td>N = 500</td><td></td><td></td><td></td><td></td><td></td></tr><tr><td><eq>\ell</eq></td><td>-772.2923</td><td>-426.3810†</td><td>-981.8123†</td><td>-1093.0535</td><td>-1097.6671†</td></tr><tr><td>BIC</td><td>-786.5859</td><td>-436.9458†</td><td>-995.7952†</td><td>-1104.5505</td><td>-1111.9607†</td></tr><tr><td>N = 1000</td><td></td><td></td><td></td><td></td><td></td></tr><tr><td><eq>\ell</eq></td><td>-1519.3761</td><td>-864.4513†</td><td>-1922.0468†</td><td>-2172.7794</td><td>-2175.2008†</td></tr><tr><td>BIC</td><td>-1536.9909</td><td>-877.5760†</td><td>-1942.7701†</td><td>-2185.5588</td><td>-2197.9964†</td></tr></table>

parameters that need to be estimated from data (#par). MoPs learned with LIPs did not significantly outperform MoPs learned with B-splines in any scenario according to #par. 

When we compared MoPs learned with B-splines and the MoTBF approach, we found that MoPs learned using B-splines significantly outperformed MoTBFs according to the KL, MSE and MAE values for the Gauss and MixGauss datasets. On the other hand, MoTBFs significantly outperformed MoPs learned with B-splines for MSE and MAE in some experiments with datasets Exp (MSE and MAE for N = 50, MAE for N = 500), Chisq (MSE for N = 500) and Mix1d (MAE for N = 50, 100). MoPs learned using B-splines frequently had significantly lower orders (rX ) than MoTBFs. On the other hand, MoTBFs frequently had significantly fewer intervals (L X ) than MoPs with B-splines, because MoTBFs do not split the approximation domain. Summarizing, the proposed B-spline approach yields MoPs with several pieces of lower order polynomials, whereas MoTBFs yield only one high-order polynomial. 

Additionally, Tables 3 and 4 show the mean log-likelihood and mean BIC values in the training and the test datasets, respectively, for the three methods (B-splines, LIPs and MoTBFs). The best results out of the three methods (B-splines, LIPs and MoTBFs) are highlighted in bold. Statistically significant results according to a Wilcoxon signed-rank test are marked: ∗ for the comparison of B-splines vs. LIPs, and † for the comparison of B-splines vs. MoTBFs. MoPs learned using B-spline interpolation yielded the best results for the Gauss and MixGauss datasets, significantly outperforming both LIPs and MoTBFs. Additionally, B-splines significantly outperformed LIPs in Chisq and Mix1d datasets. On the other hand, MoPs learned with LIPs yielded significantly better log-likelihood and BIC scores in training and test datasets than MoPs learned with B-splines for the Exp dataset. Also, MoTBFs significantly outperformed MoPs learned with the proposed approach for the Exp, Chisq and Mix1d datasets. 


Table 4 Goodness of fit to test data of MoPs learned using B-splines, LIPs or MoTBFs. For each of the ten repetitions, the MoP with the highest BIC score in training was selected. The mean of the BIC and the log-likelihood values for the test datasets were reported. The best (highest) values for each dataset, training size (N) and performance measure are shown in bold. Statistically significant results of MoPs using B-splines with respect to LIPs and MoTBFs are marked with ∗ and †, respectively. A Wilcoxon signed-rank tests was used with α = 0.05.


<table><tr><td></td><td>Gauss</td><td>Exp</td><td>Chisq</td><td>MixGauss</td><td>Mix1d</td></tr><tr><td colspan="6">B-spline</td></tr><tr><td>N = 50</td><td></td><td></td><td></td><td></td><td></td></tr><tr><td><eq>\ell</eq></td><td>-79.5767</td><td>-93.2633</td><td>-129.8750</td><td>-114.7723</td><td>-123.3364</td></tr><tr><td>BIC</td><td><eq>- {87.0095}^{ \dagger }</eq></td><td>-97.9577</td><td>-133.7870</td><td>-123.5744</td><td>-127.6396</td></tr><tr><td>N = 100</td><td></td><td></td><td></td><td></td><td></td></tr><tr><td><eq>\ell</eq></td><td><eq>- {146.3397}^{ \dagger }</eq></td><td>-204.1776</td><td>-301.2035</td><td><eq>- {209.8748}^{ * }{}^{ \dagger }</eq></td><td>-239.9437</td></tr><tr><td>BIC</td><td><eq>- {157.6224}^{ * }{}^{ \dagger }</eq></td><td>-210.1643</td><td>-306.7297</td><td><eq>- {222.5390}^{ * }{}^{ \dagger }</eq></td><td>-245.0094</td></tr><tr><td>N = 500</td><td></td><td></td><td></td><td></td><td></td></tr><tr><td><eq>\ell</eq></td><td><eq>- {746.2855}^{ * }</eq></td><td>-936.5723</td><td>-1435.5890*</td><td><eq>- {1039.9328}^{ * }{}^{ \dagger }</eq></td><td>-1259.3034*</td></tr><tr><td>BIC</td><td><eq>- {761.8220}^{ * }</eq></td><td>-945.8942</td><td>-1444.9109</td><td><eq>- {1062.9269}^{ * }{}^{ \dagger }</eq></td><td>-1274.2185*</td></tr><tr><td>N = 1000</td><td></td><td></td><td></td><td></td><td></td></tr><tr><td><eq>\ell</eq></td><td><eq>- {1469.7016}^{ * }</eq></td><td>-1896.4301</td><td>-2824.9728*</td><td><eq>- {2091.7876}^{ * }{}^{ \dagger }</eq></td><td>-2435.8958*</td></tr><tr><td>BIC</td><td><eq>- {1487.3164}^{ * }</eq></td><td>-1908.1733</td><td>-2843.2783*</td><td><eq>- {2116.3102}^{ * }{}^{ \dagger }</eq></td><td>-2458.3460*</td></tr><tr><td colspan="6">LIP</td></tr><tr><td>N = 50</td><td></td><td></td><td></td><td></td><td></td></tr><tr><td><eq>\ell</eq></td><td>-77.6997</td><td>-58.9507*</td><td>-129.9454</td><td><eq>- {110.7329}^{ * }</eq></td><td>-122.6929</td></tr><tr><td>BIC</td><td><eq>- {86.6974}^{ * }</eq></td><td>-66.5792*</td><td>-134.4443</td><td>-118.1658*</td><td>-126.6049</td></tr><tr><td>N = 100</td><td></td><td></td><td></td><td></td><td></td></tr><tr><td><eq>\ell</eq></td><td>-146.6636</td><td>-111.9894*</td><td>-300.9243</td><td>-211.3858</td><td>-239.5149</td></tr><tr><td>BIC</td><td>-158.8673</td><td>-120.2787**</td><td>-306.2203</td><td>-225.2013</td><td>-244.1201</td></tr><tr><td>N = 500</td><td></td><td></td><td></td><td></td><td></td></tr><tr><td><eq>\ell</eq></td><td>-748.0553</td><td>-511.8273*</td><td>-1436.5960</td><td>-1049.0035</td><td>-1265.4826</td></tr><tr><td>BIC</td><td>-766.6991</td><td>-528.2960*</td><td>-1446.2287</td><td>-1079.4551</td><td>-1276.6688</td></tr><tr><td>N = 1000</td><td></td><td></td><td></td><td></td><td></td></tr><tr><td><eq>\ell</eq></td><td>-1473.6051</td><td>-1029.4941*</td><td>-2832.5492</td><td>-2099.5512</td><td>-2440.9640</td></tr><tr><td>BIC</td><td>-1498.4730</td><td>-1048.8358*</td><td>-2846.3647</td><td>-2137.8892</td><td>-2467.5588</td></tr><tr><td colspan="6">MoTBF</td></tr><tr><td>N = 50</td><td></td><td></td><td></td><td></td><td></td></tr><tr><td><eq>\ell</eq></td><td>-79.1049</td><td><eq>- {44.8089}^{ \dagger }</eq></td><td><eq>- {101.5481}^{ \dagger }</eq></td><td>-113.7129</td><td><eq>- {111.6256}^{ \dagger }</eq></td></tr><tr><td>BIC</td><td>-87.7113</td><td><eq>- {51.0682}^{ \dagger }</eq></td><td><eq>- {106.4381}^{ \dagger }</eq></td><td>-117.8206</td><td><eq>- {115.3420}^{ \dagger }</eq></td></tr><tr><td>N = 100</td><td></td><td></td><td></td><td></td><td></td></tr><tr><td><eq>\ell</eq></td><td>-158.3109</td><td><eq>- {95.4190}^{ \dagger }</eq></td><td><eq>- {203.3731}^{ \dagger }</eq></td><td>-218.8418</td><td><eq>- {219.7180}^{ \dagger }</eq></td></tr><tr><td>BIC</td><td>-167.5212</td><td><eq>- {103.4780}^{ \dagger }</eq></td><td><eq>- {210.9716}^{ \dagger }</eq></td><td>-225.9798</td><td><eq>- {225.2442}^{ \dagger }</eq></td></tr><tr><td>N = 500</td><td></td><td></td><td></td><td></td><td></td></tr><tr><td><eq>\ell</eq></td><td>-766.1069</td><td><eq>- {426.1658}^{ \dagger }</eq></td><td><eq>- {989.0500}^{ \dagger }</eq></td><td>-1092.1853</td><td><eq>- {1103.0910}^{ \dagger }</eq></td></tr><tr><td>BIC</td><td>-780.4004</td><td><eq>- {436.7306}^{ \dagger }</eq></td><td><eq>- {1003.0329}^{ \dagger }</eq></td><td>-1103.6824</td><td><eq>- {1117.3846}^{ \dagger }</eq></td></tr><tr><td>N = 1000</td><td></td><td></td><td></td><td></td><td></td></tr><tr><td><eq>\ell</eq></td><td>-1528.5510</td><td><eq>- {862.8373}^{ \dagger }</eq></td><td><eq>- {1926.7964}^{ \dagger }</eq></td><td>-2171.7743</td><td><eq>- {2178.6629}^{ \dagger }</eq></td></tr><tr><td>BIC</td><td>-1546.1658</td><td><eq>- {875.9620}^{ \dagger }</eq></td><td><eq>- {1947.5197}^{ \dagger }</eq></td><td>-2184.5536</td><td><eq>- {2201.4585}^{ \dagger }</eq></td></tr></table>

Finally, we assessed the accuracy of the coefficients of the polynomial functions in the MoP approximations learned with Algorithm 1. We considered the following one-dimensional polynomial functions: 

$$
g _ {X} (x) = 2. 2 5 - 7. 5 x + 7. 5 x ^ {2}, \quad 0 \leqslant x \leqslant 1,
$$

and 

$$
h _ {X} (x) = 1. 0 7 4 6 + 0. 8 9 5 5 x - 3. 5 8 2 1 x ^ {2} + 2. 6 8 6 6 x ^ {3}, \quad 0 \leqslant x \leqslant 1.
$$

These two polynomial functions are non-negative and integrate to one in the domain $\varOmega x = [ 0 , 1 ] .$ . Therefore, they are valid densities in $\varOmega x$ . We used an acceptance–rejection sampling algorithm to generate datasets with different sample sizes (N = 100, 1000, 10 000, 100 000, 1 000 000) from $g _ { X } ( x )$ and $h _ { X } ( x )$ . We learned MoP approximations from the datasets by applying Algorithm 1. We considered different values for the order $r _ { X } = 2 , 3 , 4 , 5$ and the number of intervals $L _ { X } = 1 , \dots .$ , 10 and selected the MoP with the highest BIC score. Ten independent repetitions were performed for each polynomial function $( g _ { X } ( x )$ and $h _ { X } ( x ) )$ and each sample size N. Table 5 shows the mean and the standard deviation of the absolute value of the difference between the coefficients $b _ { i }$ of the true polynomials $( g _ { X } ( x )$ and $h _ { X } ( x ) )$ and the coefficients $\hat { b } _ { i } , i = 0 , \ldots , r _ { X } - 1$ , of the polynomial functions in the MoP approximations. We observe that both the means and the standard deviations decrease as we consider higher sample sizes N. This reduction is clearer for the coefficients of higher order monomials $b _ { i } , i > 1$ . These coefficients are the most important because they control the shape of the polynomial functions. For instance, the MoP approximations computed for the first repetition with $N = 1 0 0 0 0 0 0$ are 


Table 5 Accuracy of the estimates of the polynomial coefficients of the MoPs learned with Algorithm 1. The table shows the mean and the standard deviation of the absolute value of the difference between the true coefficients $b _ { i }$ of the polynomials and the coefficients $\hat { b } _ { i }$ of the MoP approximations learned from data. Each coefficient $b _ { i }$ corresponds to the monomial term $x ^ { i - 1 } , i = 1 , \dots , r _ { X } ,$ , in the polynomial.


<table><tr><td></td><td>N = 100</td><td>N = 1000</td><td>N = 10000</td><td>N = 100000</td><td>N = 1000000</td></tr><tr><td colspan="6"><eq>g_X(x) = 2.25 - 7.5x + 7.5x^2, 0 \leqslant x \leqslant 1</eq></td></tr><tr><td><eq>|b_0 - \hat{b}_0|</eq></td><td>1.8962 ± 1.7411</td><td>0.5547 ± 1.1966</td><td>0.0636 ± 0.0618</td><td>0.0181 ± 0.0105</td><td>0.011 ± 0.0059</td></tr><tr><td><eq>|b_1 - \hat{b}_1|</eq></td><td>6.7028 ± 3.8739</td><td>1.8805 ± 3.0029</td><td>0.2435 ± 0.1909</td><td>0.0767 ± 0.0526</td><td>0.0586 ± 0.0238</td></tr><tr><td><eq>|b_2 - \hat{b}_2|</eq></td><td>6.4774 ± 2.3707</td><td>1.8563 ± 2.4548</td><td>0.2321 ± 0.1444</td><td>0.0714 ± 0.0547</td><td>0.0552 ± 0.0242</td></tr><tr><td colspan="6"><eq>h_X(x) = 1.0746 + 0.8955x - 3.5821x^2 + 2.6866x^3, 0 \leqslant x \leqslant 1</eq></td></tr><tr><td><eq>|b_0 - \hat{b}_0|</eq></td><td>0.0653 ± 0.0482</td><td>0.3546 ± 0.7428</td><td>0.3612 ± 0.4977</td><td>0.2747 ± 0.4189</td><td>0.0141 ± 0.0039</td></tr><tr><td><eq>|b_1 - \hat{b}_1|</eq></td><td>1.1466 ± 0.1293</td><td>1.3046 ± 0.6223</td><td>1.6654 ± 2.0572</td><td>1.3534 ± 1.7715</td><td>0.0815 ± 0.0263</td></tr><tr><td><eq>|b_2 - \hat{b}_2|</eq></td><td>3.5821 ± 0.0000</td><td>3.5821 ± 0.0000</td><td>2.9182 ± 2.4737</td><td>2.3931 ± 2.3841</td><td>0.0689 ± 0.0544</td></tr><tr><td><eq>|b_3 - \hat{b}_3|</eq></td><td>2.6866 ± 0.0000</td><td>2.6866 ± 0.0000</td><td>2.007 ± 1.0685</td><td>1.5805 ± 1.3263</td><td>0.0353 ± 0.0143</td></tr></table>

$$
\varphi_ {g, X} (x) = \left\{ \begin{array}{l l} 2. 2 4 0 2 - 7. 4 4 8 4 x + 7. 4 5 4 7 x ^ {2}, & 0 \leqslant x \leqslant 0. 5, \\ 2. 2 3 4 4 - 7. 4 2 5 1 x + 7. 4 3 1 5 x ^ {2}, & 0. 5 \leqslant x \leqslant 1, \end{array} \right.
$$

for the $g _ { X } ( x )$ polynomial density, and 

$$
\varphi_ {h, X} (x) = 1. 0 6 8 7 + 0. 9 3 5 2 x - 3. 5 9 6 7 x ^ {2} + 2. 6 5 0 5 x ^ {3}, \quad 0 \leqslant x \leqslant 1,
$$

for the $h _ { X } ( x )$ polynomial density. We observe that the selected MoP approximation $\varphi _ { g , X } ( x )$ for the polynomial density $g _ { X } ( x )$ has two pieces $\left( L _ { X } = 2 \right)$ instead of only one as it would be expected. However, both pieces have very similar coefficients to the true polynomial $g _ { X } ( x )$ . We could use this kind of comparisons to simplify the $\mathsf { M o P }$ approximations obtained with Algorithm 1. On the other hand, the MoP approximation $\varphi _ { h , X } ( x )$ has only one piece, and its polynomial coefficients are very close to the coefficients of the true polynomial $h _ { X } ( x )$ . We empirically conclude that the proposed Algorithm 1 asymptotically converges to the true probability density functions for these two polynomial densities, $g _ { X } ( x )$ and $h _ { X } ( x )$ . Therefore, Algorithm 1 is able to retrieve these true polynomial models from the data. 

# 4.1.5. Results for multidimensional datasets

We analyzed the behavior of Algorithm 2 for learning MoP approximations of two-dimensional densities from data (see Table 1). For each probability density, we sampled ten datasets for each sample size $N = 5 0 , 1 0 0 , 5 0 0 , 1 0 0 0$ . To reduce the number of combinations of parameters to try, we only considered MoPs that had the same order and number of intervals for each dimension, i.e., $r _ { X _ { 1 } } = r _ { X _ { 2 } } = r _ { X }$ and $L _ { X _ { 1 } } = L _ { X _ { 2 } } = L _ { X }$ . The values considered for these parameters were $r _ { X } = 2 , \ldots , 5$ and $L _ { X } = 1 , \ldots , 1 0 .$ For each combination of values of these parameters, we applied Algorithm 2 to learn a MoP approximation of the two-dimensional density from each of the ten training sets. As in the one-dimensional scenario, the multidimensional Taylor series expansion cannot be used unless the mathematical expression of the true multidimensional joint density is known, so it is not applicable to learning from data. On the other hand, Lagrange interpolation and MoTBF estimation are not straightforward tasks in multidimensional spaces (see Section 4.1.3). 

Fig. 4 shows contour plots of the $\mathsf { M o P }$ approximations with the highest BIC score of one of the training sets and the respective true densities. Table 6 reports the values of the performance measures for the two-dimensional MoP approximations learned using B-splines. For the Gauss2d dataset, the proposed method yielded good results even with very small sample sizes $( N = 5 0 , 1 0 0 )$ , as the low KL divergence, MSE and MAE values show. On the other hand, the Mix2d dataset is more complex, and the algorithm needed more samples $( N = 5 0 0 , 1 0 0 0 )$ to yield good approximations to the true probability density. As expected, better approximations are obtained as we increase the training sample size. Regarding the complexity of the approximations, we observe that the MoPs frequently have low orders $( r _ { X } ) ,$ , whereas the number of parameters (#par) and the number of intervals $( L \chi )$ in each dimension increases with the sample size (N). We also observe that more parameters (#par) and intervals $\left( L _ { X } \right)$ are necessary to find MoPs approximations for the Mix2d dataset than for the Gauss2d dataset because the former is more complex than the latter. 

We also show an example of a three-dimensional MoP learned with Algorithm 2. We used a dataset with $N = 1 0 0 0$ observations sampled from the Mix3d density in Table 1. Fig. 5 shows the contour plots of the true density and the MoP approximation for the domain $\varOmega \ v { { X } } _ { 1 } \times \varOmega \ v { { X } } _ { 2 }$ and three different values of $X _ { 3 } .$ . We can see that the MoP approximation clearly replicates the two modes and is similar to the true multidimensional density. 

# 4.1.6. Rmop: An R package for multidimensional mixture of polynomials learning from data

The proposed Algorithms 1 and 2 have been implemented in a freely available R package called Rmop. The package offers methods for learning multidimensional MoPs from data using B-spline interpolation. Also, it includes methods for managing MoPs, e.g., operations (sum, product, integration, marginalization, etc.), computation of statistics (mean, variance and covariance), comparison (KL divergence, MSE and MAE), plotting, etc. The package is available at http://cig.fi.upm.es/index.php/members/151-rmop. 

![](images/653e066fd788074369e44885d79c9e8a231dae8d87f3d3146d1398387a2a377f.jpg)



(a) Gauss2d. True density


![](images/eaed9db33b65820caa3a9efc0fc06e1bc02ac4754ce872c661ba6fc36dd33a86.jpg)



(b) Gauss2d. MoP approximation


![](images/cd29328490ff9819854b56dc5709e83206e2b87bc52333e81805153110165f3c.jpg)



(c) Mix2d. True density


![](images/879d9c3b0630730ea8d8518793bc2b6e0f2756061907be49111a3e607124591c.jpg)



(d) Mix2d.MoP approximation



Fig. 4. Contour plots of the two-dimensional MoP approximations learned from a training dataset of N = 1000 observations. The true densities used to generate the training datasets are shown in (a) and (c). The MoPs with the highest BIC score learned with Algorithm 2 are shown in (b) and (d).



Table 6 Evaluation of the two-dimensional MoPs learned from data using B-splines (Algorithm 2). The MoP with the highest BIC score was selected for each of the ten repetitions, and the mean values of the performance measures were reported: order of the polynomials $( r _ { X } ) ,$ , number of pieces $( L _ { X } ) ,$ number of free parameters (#par), Kullback–Leibler divergence (KL), mean squared error (MSE) and maximum absolute error (MAE).


<table><tr><td rowspan="2"></td><td colspan="2">N=50</td><td colspan="2">N=100</td><td colspan="2">N=500</td><td colspan="2">N=1000</td></tr><tr><td>Gauss2d</td><td>Mix2d</td><td>Gauss2d</td><td>Mix2d</td><td>Gauss2d</td><td>Mix2d</td><td>Gauss2d</td><td>Mix2d</td></tr><tr><td><eq>r_X</eq></td><td>2</td><td>2</td><td>2</td><td>2</td><td>2.6</td><td>2</td><td>2.9</td><td>2</td></tr><tr><td><eq>L_X</eq></td><td>2</td><td>2</td><td>2</td><td>2.3</td><td>2.8</td><td>4.4</td><td>3.1</td><td>5.1</td></tr><tr><td>#par</td><td>9</td><td>9</td><td>9</td><td>11.1</td><td>20.2</td><td>29.8</td><td>25</td><td>37.3</td></tr><tr><td>KL</td><td>0.1182</td><td>0.3226</td><td>0.1127</td><td>0.2782</td><td>0.0433</td><td>0.1103</td><td>0.0116</td><td>0.0517</td></tr><tr><td>MSE</td><td>0.0010</td><td>0.0049</td><td>0.0010</td><td>0.0050</td><td>0.0003</td><td>0.0020</td><td>0.0001</td><td>0.0007</td></tr><tr><td>MAE</td><td>0.0583</td><td>0.1531</td><td>0.0574</td><td>0.1625</td><td>0.0364</td><td>0.1079</td><td>0.0276</td><td>0.0673</td></tr></table>

# 4.2. Non-parametric Bayesian classifiers using MoP density estimation

In this section, we illustrate how to use the proposed methods for learning one-dimensional and multidimensional MoPs from data as a non-parametric density estimation technique in Bayesian classifiers. We retrieved 14 datasets from the UCI [55] and KEEL [56] repositories. We deleted the first variable in the ion dataset because it was discrete, i.e., it only took values 0 or 1. The values of the predictive variables were scaled to the domain $\varOmega _ { X _ { i } } = [ 0 , 1 ] , i = 1 , \ldots , n .$ . Table 7 shows the main features of the final datasets used in the experimentation. 

![](images/9fe94569c4478a6e955b20562302fadd1cc88edef96bc18f3718651c86656a2c.jpg)



(a) $X _ { 3 } = 0 . 6 7$ . True density


![](images/5eb080b49773787c6c6b2d930abd0f500338d1a2163eb0bf0b768caacccc0b02.jpg)



(b) $X _ { 3 } = 0 . 6 7$ . MoP approximation


![](images/ac50d56097c7f492a784bce53b23153c67e75ac543bd89a7b0e12b5185c9e347.jpg)



（c） $X _ { 3 } = 2 . 5 0 $ . True density


![](images/6c26b54816c47baa56d592d64809c7490d13c2fd5cc41dc398e9c36251ecbce5.jpg)



(d) $X _ { 3 } = 2 . 5 0$ . MoP approximation


![](images/cd218fe57ae9e1d41cfb9b4a64d311c860c68a9605f2108d29bde402c4226b98.jpg)



(e) $X _ { 3 } = 4 . 3 3$ . True density


![](images/4645d7cac5ec29b07f291339f588c4d8aa007a9295a77766720eec6d5374fc81.jpg)



(f) $X _ { 3 } = 4 . 3 3$ . MoP approximation



Fig. 5. Contour plots of the three-dimensional MoP approximation learned from a training dataset of $N = 1 0 0 0$ observations sampled from the Mix3d dataset. The true densities are shown in (a), (c) and (e). The respective densities of the MoP approximation with $r _ { X _ { 1 } } = r _ { X _ { 2 } } = r _ { X _ { 3 } } = 3$ and $L _ { X _ { 1 } } = L _ { X _ { 2 } } = L _ { X _ { 3 } } =$ 5 are shown in (b), (d) and (f) for different values of X3.


NB [40] and TAN [30] classifiers were induced for each dataset. The NB classifier is one of the most popular methods for supervised classification. It assumes the predictive variables to be conditionally independent given the class. Although the conditional independence assumption in NB classifiers seems very restrictive, it has shown competitive results in a number of real-world problems [57,30]. Several extensions have been proposed in the literature that relax the conditional independence assumption in NB classifiers. The TAN classifier allows relationships between pairs of predictive variables in the network. At the same time, it controls the complexity of the learning algorithm by imposing a tree structure over the subgraph structure of the predictive variables X. 

In NB and TAN classifiers, the probability of the class labels was modeled as a categorical distribution $p _ { C } ( c ) , c \in \varOmega _ { C }$ . On the other hand, the conditional density of the predictive variables X given the class label C = c was modeled using six different density estimation techniques, yielding twelve Bayesian classifiers for comparison: 

• NBMoP and TANMoP use MoPs for non-parametric density estimation. The MoPs $\varphi _ { X _ { i } | C } ( x _ { i } | c ) , \ i = 1 , \ldots , n ,$ , were api  proximated using Algorithm 1 for NB classifiers. We considered different number of pieces $L _ { X } = 1 , \dots , 1 0$ and orders $r _ { X } = 2 , \ldots , 5 ,$ , and we chose the MoP approximation with the highest BIC score (Eq. (8)). Similarly, the MoPs $\varphi _ { X _ { i } X _ { j } | C } ( x _ { i } , x _ { j } | c ) , \ i \neq j$ , were approximated using Algorithm 2 for TAN classifiers. In TAN classifiers, we computed $\varphi _ { X _ { i } | C } ( x _ { i } | c )$ by marginalizing out $X _ { j }$ from $\varphi _ { X _ { i } X _ { j } | C } ( x _ { i } , x _ { j } | c )$ . Note that we did not find explicit MoP approximations of the conditional densities $\varphi _ { X _ { i } | X _ { i } C } ( x _ { i } | x _ { j } , c )$ for TAN classifiers. Instead, we computed the values of the conditional densities by dividing the evaluation of the MoP $\varphi _ { X _ { i } X _ { j } | C } ( x _ { i } , x _ { j } | c )$ by the evaluation of the MoP $\varphi _ { X _ { i } | C } ( x _ { j } | c )$ . We only considered two-dimensional MoPs $\varphi _ { X _ { i } | X _ { j } C } ( x _ { i } | x _ { j } , c )$ that had the same order and number of intervals for each dimension, i.e., $r _ { X _ { i } } = r _ { X _ { i } } = r _ { X }$ and $L _ { X _ { i } } = L _ { X _ { i } } \stackrel { . } { = } L _ { X }$ . The values considered for these parameters were $r _ { X } = 2 , \ldots , 5$ and $L _ { X } = 1 , \dots , 1 0$ . The MoP approximation with highest BIC score was selected (see Section 3.4). 


Table 7 Datasets used in the Bayesian classifier experiments.


<table><tr><td>Name</td><td>Num. instances N</td><td>Num. pred. variables n</td><td>Num. class labels K</td></tr><tr><td>appendicitis</td><td>106</td><td>7</td><td>2</td></tr><tr><td>fourclass</td><td>862</td><td>2</td><td>2</td></tr><tr><td>glass</td><td>214</td><td>9</td><td>2</td></tr><tr><td>haberman</td><td>306</td><td>3</td><td>2</td></tr><tr><td>ion</td><td>351</td><td>32</td><td>2</td></tr><tr><td>iris</td><td>150</td><td>4</td><td>3</td></tr><tr><td>liver</td><td>341</td><td>6</td><td>2</td></tr><tr><td>newthyroid</td><td>215</td><td>5</td><td>3</td></tr><tr><td>phoneme</td><td>5404</td><td>5</td><td>2</td></tr><tr><td>svmguide1</td><td>7089</td><td>4</td><td>2</td></tr><tr><td>vehicle</td><td>846</td><td>18</td><td>4</td></tr><tr><td>waveform</td><td>5000</td><td>21</td><td>3</td></tr><tr><td>wdbc</td><td>569</td><td>30</td><td>2</td></tr><tr><td>wine</td><td>178</td><td>13</td><td>3</td></tr></table>

• NBKernel and TANKernel use a Gaussian kernel density estimation technique as proposed by Pérez et al. [37]. The parameters and the densities of the one-dimensional and the multidimensional Gaussian kernels were computed using the ks [49] and KernSmooth [58] R packages. A normal scale bandwidth was used for computing the kernel density estimates. 

• NBGauss and TANGauss use Gaussian distributions to model the conditional densities as in a conditional linear Gaussian network [32]. 

• NBFI and TANFI use Fayyad and Irani’s supervised discretization method [59] to discretize the continuous variables. ML estimators with Laplace correction were computed to fill in the (conditional) probability tables in the NB and TAN classifiers. 

• NBEF5 and TANEF5 use an equal-frequency unsupervised discretization technique. Each variable is discretized into five bins. The parameters of the probability distributions were estimated using ML with Laplace correction. 

• NBEF10 and TANEF10 discretize each variable into ten equal-frequency bins, and the (conditional) probability tables are filled in using the ML estimators with Laplace correction. 

Once the probability distributions have been estimated, a new instance x is classified by applying the maximum a posteriori rule: $c ^ { * } = \arg \operatorname* { m a x } _ { c \in \varOmega _ { C } } p _ { C } ( c ) f _ { \mathbf { X } | C } ( \mathbf { x } | c )$ , where $f _ { \mathbf { X } | C } ( \mathbf { x } | c )$ depends on the probability distribution used for modeling the predictive variables X and factorizes according to the graphical structure of the classifier (either NB or TAN). 

Table 8 shows the mean accuracy achieved by each classifier in each dataset estimated using a stratified 10-fold crossvalidation. The results show a clear example of the “no free lunch” theorem [60], as there is no algorithm that significantly outperforms the others in all the datasets. Kernel density estimation (NBKernel and TANKernel) achieves the best results in five out of fourteen datasets, whereas the parametric Gaussian Bayesian classifiers (NBGauss and TANGauss) and the proposed classifiers using MoPs (NBMoP and TANMoP) obtain the best result in three datasets. The null hypothesis of equal performance of all algorithms could not be rejected at a significance level $\alpha = 0 . 0 5$ using Friedman’s test (p-value $= 0 . 0 5 2 4 )$ [61]. On the other hand, Iman and Davenport’s test [62] rejected the null hypothesis of equal performance of all algorithms $( p \mathrm { - v a l u e } = 0 . 0 4 5 6 )$ . However, we found no significant differences when we studied all pairwise comparisons between algorithms using Nemenyi, Holm and Shaffer post-hoc tests [63]. Similarly, we found no significant differences between the algorithms when we analyzed NB classifiers and TAN classifiers separately. Most of the datasets included in the study had few instances for the different class values. This makes it difficult for the proposed methods to obtain MoPs that can model complex probability distributions, as we saw when fitting MoPs to samples from the Mix2d dataset (Section 4.1.5). Additionally, for small samples, the BIC score tends to select simple MoP models with fewer intervals. 

NBMoP’s accuracy was higher than NBKernel’s accuracy in four datasets, whereas NBKernel outperformed NBMoP in nine datasets. However, we found no significant differences between the two methods when we considered all the datasets using Friedman’s test and Iman and Davenport’s test. Additionally, we compared MoPs with kernel density estimation for each dataset independently. We applied a non-parametric paired Wilcoxon signed-rank test using the accuracy of the classifiers in the 10 folds of the cross-validation procedure. NBMoP significantly outperformed NBKernel in two datasets (vehicle and waveform). On the other hand, TANMoP significantly outperformed TANKernel in only one dataset (fourclass), whereas TANKernel significantly outperformed TANMoP in four datasets (iris, liver, vehicle and wine). We could not find significant differences between MoP-based and kernel-based classifiers in most of the datasets. Therefore, we can conclude that NB and TAN classifiers using MoPs perform competitively against kernel-based NB and TAN classifiers. 


Table 8 Mean accuracy of the classifiers estimated using a stratified 10-fold cross-validation. The best result for each dataset is highlighted in boldface.


<table><tr><td></td><td>NBMoP</td><td>NBKernel</td><td>NBGauss</td><td>NBFI</td><td>NBEF5</td><td>NBEF10</td></tr><tr><td>appendicitis</td><td>84.82</td><td>84.82</td><td>84.82</td><td>83.91</td><td>82.00</td><td>85.00</td></tr><tr><td>fourclass</td><td>85.49</td><td>83.87</td><td>75.41</td><td>78.18</td><td>76.91</td><td>83.41</td></tr><tr><td>glass</td><td>92.51</td><td>91.10</td><td>90.61</td><td>91.10</td><td>90.63</td><td>92.51</td></tr><tr><td>haberman</td><td>72.91</td><td>73.55</td><td>74.85</td><td>72.24</td><td>73.88</td><td>75.85</td></tr><tr><td>ion</td><td>86.06</td><td>90.87</td><td>81.17</td><td>89.16</td><td>88.59</td><td>88.87</td></tr><tr><td>iris</td><td>94.67</td><td>96.00</td><td>95.33</td><td>93.33</td><td>93.33</td><td>94.00</td></tr><tr><td>liver</td><td>62.76</td><td>67.45</td><td>57.18</td><td>57.75</td><td>63.94</td><td>61.29</td></tr><tr><td>newthyroid</td><td>94.87</td><td>96.77</td><td>96.77</td><td>94.89</td><td>95.41</td><td>95.87</td></tr><tr><td>phoneme</td><td>77.90</td><td>78.11</td><td>76.02</td><td>77.20</td><td>77.09</td><td>77.07</td></tr><tr><td>svmguide1</td><td>95.67</td><td>95.82</td><td>93.13</td><td>96.42</td><td>96.01</td><td>96.25</td></tr><tr><td>vehicle</td><td>64.06</td><td>60.51</td><td>46.21</td><td>61.22</td><td>58.63</td><td>63.23</td></tr><tr><td>waveform</td><td>81.08</td><td>80.70</td><td>80.90</td><td>80.78</td><td>80.82</td><td>80.64</td></tr><tr><td>wdbc</td><td>94.38</td><td>94.55</td><td>93.49</td><td>94.55</td><td>93.50</td><td>94.73</td></tr><tr><td>wine</td><td>96.60</td><td>98.33</td><td>98.33</td><td>98.33</td><td>98.33</td><td>96.67</td></tr><tr><td></td><td>TANMoP</td><td>TANKernel</td><td>TANGauss</td><td>TANFI</td><td>TANEF5</td><td>TANEF10</td></tr><tr><td>appendicitis</td><td>82.91</td><td>81.91</td><td>79.09</td><td>84.91</td><td>86.64</td><td>80.91</td></tr><tr><td>fourclass</td><td>98.84</td><td>96.64</td><td>79.70</td><td>86.76</td><td>90.83</td><td>96.87</td></tr><tr><td>glass</td><td>90.17</td><td>92.47</td><td>92.49</td><td>92.03</td><td>91.13</td><td>93.94</td></tr><tr><td>haberman</td><td>75.85</td><td>74.18</td><td>74.84</td><td>72.24</td><td>69.97</td><td>73.52</td></tr><tr><td>ion</td><td>92.29</td><td>91.45</td><td>90.87</td><td>91.72</td><td>92.29</td><td>91.72</td></tr><tr><td>iris</td><td>88.00</td><td>97.33</td><td>97.33</td><td>93.33</td><td>94.00</td><td>91.33</td></tr><tr><td>liver</td><td>60.14</td><td>70.69</td><td>59.22</td><td>57.75</td><td>64.82</td><td>59.84</td></tr><tr><td>newthyroid</td><td>91.67</td><td>95.84</td><td>95.84</td><td>93.51</td><td>93.53</td><td>92.62</td></tr><tr><td>phoneme</td><td>80.53</td><td>80.31</td><td>77.87</td><td>80.46</td><td>80.64</td><td>83.22</td></tr><tr><td>svmguide1</td><td>95.70</td><td>95.97</td><td>93.75</td><td>96.67</td><td>96.23</td><td>96.39</td></tr><tr><td>vehicle</td><td>61.46</td><td>77.90</td><td>75.89</td><td>72.45</td><td>71.88</td><td>72.11</td></tr><tr><td>waveform</td><td>80.96</td><td>80.74</td><td>82.28</td><td>81.60</td><td>81.22</td><td>80.96</td></tr><tr><td>wdbc</td><td>94.02</td><td>95.25</td><td>95.43</td><td>94.37</td><td>94.91</td><td>95.44</td></tr><tr><td>wine</td><td>93.89</td><td>100.00</td><td>99.44</td><td>96.11</td><td>97.22</td><td>93.30</td></tr></table>

NB and TAN classifiers with Gaussian densities and the three discretization algorithms (FI, EF5 and EF10) yielded good performances. Discretization can help to reduce the noise in a dataset, specially when few training instances are available. We could not find significant differences between the Bayesian classifiers using the three discretization algorithms. This conforms to the results reported in [64], showing that there is no discretization method that yields better Bayesian classifiers in terms of accuracy for an extensive set of problems. 

# 4.3. Comparison of evaluation times of MoPs and kernel density estimation

We studied the evaluation time of the non-parametric density estimation techniques, i.e., MoPs and kernel-based density estimation. Other density estimation techniques such as discretization or assuming Gaussian densities were considered parametric alternatives and are expected to yield shorter evaluation times. Fig. 6 shows the evaluation time of MoPs and kernel density estimation for two artificial datasets (see Table 1): the one-dimensional Gauss dataset and the two-dimensional Gauss2d dataset. Different training and test sizes were considered, and the evaluation times were averaged over 10 repetitions. Algorithms 1 and 2 were applied to learn the MoPs from the data and the BIC score was used to find appropriate values for the order and the number of intervals of the MoPs. We can see that the evaluation times for MoPs (solid lines) were almost constant, independently of the sizes of the training and test sets. On the contrary, the evaluation time for the kernel density estimation technique (dashed lines) increased with both the training and test sizes. We can also see that the evaluation time for kernels increased from the one-dimensional (Fig. 6(a)) to the two-dimensional scenario (Fig. 6(b)). Additionally, MoPs are more efficient than kernels regarding storage. A MoP provides an explicit model of a probability density. Therefore, it only needs to store the coefficients of the polynomials and the limits of the intervals/hyperrectangles for each piece. On the other hand, kernels do not provide an explicit model, so they need to save and analyze the complete training dataset to estimate the density of a new observation. 

# 5. Conclusion

We have presented a method for learning MoP approximations of the probability density underlying a dataset using Bspline interpolation. Both one-dimensional and multidimensional MoP approximations of probability densities were learned from data. A MoP was approximated as a linear combination of B-splines, since B-splines can be written as MoPs, and MoPs are closed under multiplication and addition. The mixing coefficients of the linear combination were found using a maximum likelihood approach. Thus we were able to perform model selection in a principled way by using a penalized likelihood criterion like the BIC score. Appropriate values for the order of the polynomials and the number of pieces of the MoPs were selected based on the BIC score of the MoPs. MoPs learned with B-splines have a number of advantages over other methods proposed in the literature, i.e., they are continuous, non-negative and integrate to one. These properties are important in some settings, e.g., for model interpretation or for performing inference tasks. MoPs learned with B-spline interpolation were compared with MoPs using LIPs as proposed in [16] and with the MoTBF learning approach in [17]. Artificial datasets were used to evaluate the proposed method for learning MoP approximations. MoPs learned using B-spline interpolation outperformed MoPs learned with LIPs according to the Kullback–Leibler divergence, the mean squared error and the maximum absolute error between the MoPs and the true generating distributions. Also, the proposed method yielded MoPs with better generalization behavior than LIPs according to the log-likelihood and BIC values computed in the test datasets. MoPs learned with B-splines yielded competitive results against MoTBFs. The proposed approach yielded MoPs with several pieces and low-order polynomials, whereas the MoTBF approximations had a single high-order polynomial. In general, we would like to obtain low values for both the number of pieces and the order of the MoPs. Therefore, the two proposals represent alternative approaches to the problem of handling the model complexity. 

![](images/4811f0cdf51aa8550a0904dba1fdcf772f88f2f49249b8fed9e08c81ac3ec6aa.jpg)



(a) One-dimensional Norm dataset


![](images/d85a7eb964f5a17efe0c423faf9a464fd8fc45941127084d541dbcf1087cd043.jpg)



(b) Two-dimensional Norm2d dataset



Fig. 6. Comparison of evaluation time of MoPs (solid lines) with kernel density estimation (dashed lines) for: (a) the one-dimensional Norm dataset and (b) the two-dimensional Norm2d dataset (see Table 1). One line is shown for each training dataset size N: 50 (), 100 (), 500 (+) and 1000 (×). The mean evaluation time (in seconds) over ten repetitions is shown. For each repetition, the MoP with the highest BIC score learned with Algorithms 1 and 2 was considered.


We also studied the use of MoPs as a non-parametric density estimation technique for Bayesian classifiers for the first time. In particular, we studied and implemented two well-known Bayesian classifiers: the naive Bayes classifier and the tree-augmented naive Bayes classifier. NB and TAN classifiers using MoPs yielded competitive results against other state-ofthe-art Bayesian classifier approaches. MoPs offer some advantages over kernels as non-parametric density estimators. First, MoPs provide an explicit model of the generating probability density. Second, the evaluation time for MoPs is shorter than for kernel density estimation. Therefore, Bayesian classifiers using MoPs have faster classification times than those using kernel density estimation. Additionally, MoPs only need to store the model parameters (coefficients of the polynomials and limits of the intervals/hyperrectangles), whereas kernel density estimation has to save the complete training dataset. On the other hand, training time is longer for MoPs because the approach includes parameter estimation and model selection, although Eq. (5) converges in few iterations [27]. Gaussian and discretization-based classifiers also yielded competitive results compared with the other methods. The parametric assumption of Gaussian densities may not hold in some settings. On the other hand, MoPs are a more flexible approach since they provide a non-parametric density estimation technique that can model any probability density without the need for discretization. 

Future work will study the problem of finding the limits of the intervals/hyperrectangles $A _ { l _ { X } }$ when they do not have the same width (non-uniform B-splines). Finding the best knot sequence given a dataset is expected to reduce the number of pieces necessary to find accurate MoPs. Some heuristics can be used to find a set of candidate points defining the limits of the intervals $A _ { l _ { X } } , \mathbf { e } . \mathbf { g } .$ , considering the local maxima, the local minima and the inflection points of the probability density function yielded good results for approximating with MTEs [13]. Then, a greedy search procedure could be used to split or merge adjacent intervals defined at these candidate points. Also, more complex methods can be found in the literature, for instance, knot density estimation [65], bootstrapping techniques [66], statistical testing [67], regularization [68], Bayesian estimation [69,70], etc. 

In this paper, we evaluated conditional probability density functions by dividing the values of the MoP approximations of the joint probability density of $( X _ { 1 } , X _ { 2 } )$ and the marginal probability density of the parent variable $X _ { 2 } { \mathrm { : } }$ $\varphi _ { X _ { 1 } X _ { 2 } } ( x _ { 1 } , x _ { 2 } ) / \varphi _ { X _ { 2 } } ( x _ { 2 } )$ ). However, we do not obtain explicit MoP approximations of conditional probability densities $\varphi _ { X _ { 1 } | X _ { 2 } } ( x _ { 1 } | x _ { 2 } )$ . Existing methods for approximating conditional densities with MTEs or MoTBFs rely on the discretization of the conditioning variables and the estimation of a collection of marginal densities, one for each combination of the (discrete) values of the conditioning variables. This approach could be easily applied for approximating conditional densities with MoPs, where the marginal densities of the conditional variables could be found with Algorithms 1 and 2. In the future, we would like to investigate methods for learning MoP approximations of conditional densities without the need of discretization. 

Regarding the use of MoPs as a non-parametric density estimation technique in supervised classification problems, extensions to more complex Bayesian classifiers will be considered, e.g., semi-naive Bayes classifiers, k-dependence Bayesian classifiers, etc. Here, we followed a generative approach and computed ML estimates of the mixing coefficients of the linear combination of B-splines to build the MoPs that were used in the Bayesian classifiers. However, the main goal in supervised learning problems is obtaining models that correctly classify the instances. Discriminative approaches to parameter fitting in Bayesian classifiers look for parameters which maximize the classification accuracy or, alternatively, the conditional loglikelihood of the class variable given the predictive variables, e.g., see [71,72]. We intend to investigate this discriminative approach for fitting Bayesian classifiers with MoPs in the future. 

Finally, the performance of the proposed method will be compared with related approximation methods such as MoTBFs or MTEs. These comparisons can be performed at different levels: quality of the approximations, modeling power, efficiency and computational complexity of the learning algorithms, discriminative power when used inside Bayesian classifiers, etc. Also, probabilistic graphical models using MTEs have been applied in clustering [73,74] and regression [75–77] problems. We would like to study and compare the use of MoPs for solving these different machine learning problems. 

# Acknowledgements

This work has been partially supported by the Spanish Ministry of Economy and Competitiveness through Cajal Blue Brain (C080020-09) and TIN2010-20900-C04-04 projects. The authors thankfully acknowledge the computer resources, technical expertise and assistance provided by the Centro de Supercomputación y Visualización de Madrid (CeSViMa). P.L.L.C. is supported by a Fellowship (FPU AP2009-1772) from the Spanish Ministry of Education, Culture and Sport. A preliminary version of this paper was presented at the Sixth European Workshop on Probabilistic Graphical Models [78]. This extended version includes methods for learning multidimensional probability densities from data (Section 3.3). All the experimental results in Section 4 have been updated. It also adds a comparison between the proposed algorithms and LIPs (Section 4.1) and the study of MoPs as a density estimation technique in tree-augmented naive Bayes classifiers (Section 4.2). 

# References



[1] S. Siegel, N.J. Castellan, Nonparametric Statistics for the Behavioral Sciences, 2nd edition, McGraw-Hill, 1988. 





[2] J.D. Gibbons, S. Chakraborti, Nonparametric Statistical Inference, 5th edition, Chapman & Hall, 2010. 





[3] M.J. Fryer, A review of some non-parametric methods of density estimation, IMA J. Appl. Math. 20 (1977) 335–354. 





[4] Y. Yang, G.I. Webb, X. Wu, Discretization methods, in: O. Maimon, L. Rokach (Eds.), Data Mining and Knowledge Discovery Handbook, Springer, 2010, pp. 101–116. 





[5] S. García, J. Luengo, J.A. Sáez, V. López, F. Herrera, A survey of discretization techniques: Taxonomy and empirical analysis in supervised learning, IEEE Trans. Knowl. Data Eng. 25 (2013) 734–750. 





[6] S.-T. Chiu, A comparative review of bandwidth selection for kernel density estimation, Stat. Sin. 6 (1996) 129–146. 





[7] M.C. Jones, J.S. Marron, S.J. Sheather, A brief survey of bandwidth selection for density estimation, J. Am. Stat. Assoc. 91 (1996) 401–407. 





[8] S. Moral, R. Rumí, A. Salmerón, Mixtures of truncated exponentials in hybrid Bayesian networks, in: S. Benferhat, P. Besnard (Eds.), Proceedings of the 6th European Conference on Symbolic and Quantitative Approaches to Reasoning with Uncertainty (ECSQARU2001), in: Lecture Notes in Computer Science, vol. 2143, Springer, 2001, pp. 145–167. 





[9] P.P. Shenoy, J.C. West, Inference in hybrid Bayesian networks using mixtures of polynomials, Int. J. Approx. Reason. 52 (2011) 641–657. 





[10] H. Langseth, T.D. Nielsen, R. Rumí, A. Salmerón, Mixtures of truncated basis functions, Int. J. Approx. Reason. 53 (2012) 212–227. 





[11] P.P. Shenoy, G. Shafer, Axioms for probability and belief functions propagation, in: R.D. Shachter, T.S. Levitt, L.N. Kanal, J.F. Lemmer (Eds.), Proceedings of the 4th Annual Conference on Uncertainty in Artificial Intelligence (UAI1988), North-Holland, 1990, pp. 169–198. 





[12] B. Cobb, P.P. Shenoy, R. Rumí, Approximating probability density functions with mixtures of truncated exponentials, Stat. Comput. 16 (2006) 193–308. 





[13] R. Rumí, A. Salmerón, S. Moral, Estimating mixtures of truncated exponentials in hybrid Bayesian networks, Test 15 (2006) 397–421. 





[14] V. Romero, R. Rumí, A. Salmerón, Learning hybrid Bayesian networks using mixtures of truncated exponentials, Int. J. Approx. Reason. 42 (2006) 54–68. 





[15] H. Langseth, T.D. Nielsen, R. Rumí, A. Salmerón, Parameter estimation and model selection for mixtures of truncated exponentials, Int. J. Approx. Reason. 51 (2010) 485–498. 





[16] P.P. Shenoy, Two issues in using mixtures of polynomials for inference in hybrid Bayesian networks, Int. J. Approx. Reason. 53 (2012) 847–866. 





[17] H. Langseth, T.D. Nielsen, R. Rumí, A. Salmerón, Learning mixtures of truncated basis functions from data, in: A. Cano, M. Gómez-Olmedo, T.D. Nielsen (Eds.), Proceedings of the 6th European Workshop on Probabilistic Graphical Models (PGM2012), 2012, pp. 163–170. 





[18] H. Langseth, T.D. Nielsen, R. Rumí, A. Salmerón, Inference in hybrid Bayesian networks with mixtures of truncated basis functions, in: A. Cano, M. Gómez-Olmedo, T.D. Nielsen (Eds.), Proceedings of the 6th European Workshop on Probabilistic Graphical Models (PGM2012), 2012, pp. 171–178. 





[19] H. Langseth, T.D. Nielsen, R. Rumí, A. Salmerón, Maximum likelihood learning of conditional MTE distributions, in: C. Sossai, G. Chemello (Eds.), Proceedings of the 10th European Conference on Symbolic and Quantitative Approaches to Reasoning with Uncertainty (ECSQARU2009), in: Lecture Notes in Computer Science, vol. 5590, Springer, 2009, pp. 240–251. 





[20] V.A. Epanechnikov, Non-parametric estimation of a multivariate probability density, Theory Probab. Appl. 14 (1969) 153–158. 





[21] J.-N. Hwang, S.-R. Lay, A. Lippman, Nonparametric multivariate density estimation: A comparative study, IEEE Trans. Signal Process. 42 (1994) 2795–2810. 





[22] J.E. Chacón, T. Duong, M. Wand, Asymptotics for general multivariate kernel density derivative estimators, Stat. Sin. 21 (2011) 807–840. 





[23] V.M. Panaretos, K. Konis, Nonparametric construction of multivariate kernels, J. Am. Stat. Assoc. 107 (2012) 1085–1095. 





[24] R. Jiroušek, P.P. Shenoy, Compositional models in valuation-based systems, Int. J. Approx. Reason. (2013), in press. 





[25] P.P. Shenoy, A valuation-based language for expert systems, Int. J. Approx. Reason. 3 (1989) 383–411. 





[26] Z. Zong, K. Lam, Estimation of complicated distributions using B-spline functions, Struct. Saf. 20 (1998) 341–355. 





[27] Z. Zong, Information-Theoretic Methods for Estimating Complicated Probability Distributions, Elsevier, 2006. 





[28] I.J. Schoenberg, Contributions to the problem of approximation of equidistant data by analytic functions. Part A: On the problem of smoothing of graduation. A first class of analytic approximation formulae, Q. Appl. Math. 4 (1946) 45–99. 





[29] R.O. Duda, P.E. Hart, D.G. Stork, Pattern Classification, 2nd edition, John Wiley & Sons, 2001. 





[30] N. Friedman, D. Geiger, M. Goldszmidt, Bayesian network classifiers, Mach. Learn. 29 (1997) 131–163. 





[31] S.L. Lauritzen, N. Wermuth, Graphical models for associations between variables, some of which are qualitative and some quantitative, Ann. Stat. 17 (1989) 31–57. 





[32] A. Pérez, P. Larrañaga, I. Inza, Supervised classification with conditional Gaussian networks: Increasing the structure complexity from naive Bayes, Int. J. Approx. Reason. 43 (2006) 1–25. 





[33] J. Dougherty, R. Kohavi, M. Sahami, Supervised and unsupervised discretization of continuous features, in: A. Prieditis, S.J. Russell (Eds.), Proceedings of the 12th International Conference on Machine Learning (ICML1995), Morgan Kaufmann, 1995, pp. 194–202. 





[34] C.-N. Hsu, H.-J. Huang, T.-T. Wong, Implications of the Dirichlet assumption for discretization of continuous variables in naive Bayesian classifiers, Mach. Learn. 53 (2003) 235–263. 





[35] Y. Yang, G.I. Webb, On why discretization works for naive-Bayes classifiers, in: T.D. Gedeon, L.C.C. Fung (Eds.), Proceedings of the 16th Australian Conference on Artificial Intelligence, in: Lecture Notes in Computer Science, vol. 2903, Springer, 2003, pp. 440–452. 





[36] G.H. John, P. Langley, Estimating continuous distributions in Bayesian classifiers, in: P. Besnard, S. Hanks (Eds.), Proceedings of the 11th Annual Conference on Uncertainty in Artificial Intelligence (UAI1995), Morgan Kaufmann, 1995, pp. 338–345. 





[37] A. Pérez, P. Larrañaga, I. Inza, Bayesian classifiers based on kernel density estimation: Flexible classifiers, Int. J. Approx. Reason. 50 (2009) 341–362. 





[38] M.J. Flores, J.A. Gámez, A.M. Martínez, A. Salmerón, Mixture of truncated exponentials in supervised classification: Case study for the naive Bayes and averaged one-dependence estimators classifiers, in: S. Ventura, A. Abraham, K.J. Cios, C. Romero, F. Marcelloni, J.M. Benítez, E.L.G. Galindo (Eds.), Proceedings of the 11th International Conference on Intelligent Systems Design and Applications (ISDA2011), IEEE, 2011, pp. 593–598. 





[39] I. Flesch, A. Fernández, A. Salmerón, Incremental supervised classification for the MTE distribution: A preliminary study, in: I. Rojas, H. Pomares (Eds.), Proceedings of the 2nd Simposio de Inteligencia Computacional (SICO2007), Thomson, 2007, pp. 217–224. 





[40] M. Minsky, Steps toward artificial intelligence, Proc. Inst. Radio Eng. 49 (1961) 8–30. 





[41] I. Faux, M. Pratt, Computational Geometry for Design and Manufacture, Wiley, 1979. 





[42] C. de Boor, A Practical Guide to Splines, Springer-Verlag, 1978. 





[43] H. Prautzsch, W. Boehm, M. Paluszny, Bézier and B-Spline Techniques, Springer-Verlag, 2002. 





[44] M.H. Stone, The generalized Weierstrass approximation theorem, Math. Mag. 21 (1948) 237–254. 





[45] G. Schwarz, Estimating the dimension of a model, Ann. Stat. 6 (1978) 461–464. 





[46] S. Kullback, R.A. Leibler, On information and sufficiency, Ann. Math. Stat. 22 (1951) 79–86. 





[47] R Core Team, R: A Language and Environment for Statistical Computing, R Foundation for Statistical Computing, Vienna, Austria, ISBN 3-900051-07-0, 2012. 





[48] S.G. Johnson, B. Narasimhan, Cubature: Adaptive multivariate integration over hypercubes, R package version 1.1-1, 2011. 





[49] T. Duong, ks: Kernel smoothing, R package version 1.8.11, 2012. 





[50] I.K. Glad, N.L. Hjort, N.G. Ushakov, Correction of density estimators that are not densities, Scand. J. Stat. 30 (2003) 415–427. 





[51] M. Gasca, T. Sauer, Polynomial interpolation in several variables, Adv. Comput. Math. 12 (2000) 377–410. 





[52] L. Bos, S. De Marchi, M. Vianello, Y. Xu, Bivariate Lagrange interpolation at the Padua points: The ideal theory approach, Numer. Math. 108 (2007) 47–57. 





[53] L.A. Harris, Bivariate Lagrange interpolation at the Chebyshev nodes, Proc. Am. Math. Soc. 138 (2010) 4447–4453. 





[54] M. Caliari, S. De Marchi, M. Vianello, Hyperinterpolation in the cube, Comput. Math. Appl. 55 (2008) 2490–2497. 





[55] K. Bache, M. Lichman, UCI machine learning repository, http://archive.ics.uci.edu/ml, 2013. 





[56] J. Alcalá-Fdez, A. Fernández, J. Luengo, J. Derrac, S. García, L. Sánchez, F. Herrera, KEEL data-mining software tool: Data set repository, integration of algorithms and experimental analysis framework, J. Mult.-Valued Log. Soft Comput. 17 (2011) 255–287. 





[57] P. Domingos, M. Pazzani, On the optimality of the simple Bayesian classifier under zero-one loss, Mach. Learn. 29 (1997) 103–130. 





[58] M. Wand, B. Ripley, KernSmooth: Functions for kernel smoothing for Wand & Jones, “Kernel smoothing”, 2012, R package version 2.23-8, 1995. 





[59] U.M. Fayyad, K.B. Irani, Multi-interval discretization of continuous-valued attributes for classification learning, in: R. Bajcsy (Ed.), Proceedings of the 13th International Joint Conference on Artificial Intelligence (IJCAI1993), Morgan Kaufmann, 1993, pp. 1022–1027. 





[60] D.H. Wolpert, W.G. Macready, No free lunch theorems for optimization, IEEE Trans. Evol. Comput. 1 (1997) 67–82. 





[61] M. Friedman, The use of ranks to avoid the assumption of normality implicit in the analysis of variance, J. Am. Stat. Assoc. 32 (1937) 675–701. 





[62] R.L. Iman, J.M. Davenport, Approximations of the critical region of the Friedman statistic, Commun. Stat., Theory Methods 9 (1980) 571–595. 





[63] S. García, F. Herrera, An extension on “Statistical comparisons of classifiers over multiple data sets” for all pairwise comparisons, J. Mach. Learn. Res. 9 (2008) 2677–2694. 





[64] M.J. Flores, J.A. Gámez, A.M. Martínez, J.M. Puerta, Handling numeric attributes when comparing Bayesian network classifiers: Does the discretization method matter?, Appl. Intell. 34 (2011) 372–385. 





[65] A. Crampton, A.B. Forbes, Spline approximation using knot density functions, in: A. Iske, J. Levesley (Eds.), Algorithms for Approximation, Springer, 2007, pp. 249–258. 





[66] F. Leitenstorfer, G. Tutz, Knot selection by boosting techniques, Comput. Stat. Data Anal. 51 (2007) 4605–4621. 





[67] C.J. Stone, M.H. Hansen, C. Kooperberg, Y.K. Truong, Polynomial splines and their tensor products in extended linear modeling, Ann. Stat. 25 (1997) 1371–1470. 





[68] M.R. Osborne, B. Presnell, B.A. Turlach, Knot selection for regression splines via the LASSO, in: S. Weisberg (Ed.), Dimension Reduction, Computational Complexity, and Information, in: Computing Science and Statistics, vol. 30, Interface Foundation of North America, 1998, pp. 44–49. 





[69] D.G.T. Denison, B.K. Mallick, A.F.M. Smith, Automatic Bayesian curve fitting, J. R. Stat. Soc., Ser. B, Stat. Methodol. 60 (1998) 333–350. 





[70] I. DiMatteo, C.R. Genovese, R.E. Kass, Bayesian curve-fitting with free-knot splines, Biometrika 88 (2001) 1055–1071. 





[71] R. Greiner, X. Su, B. Shen, W. Zhou, Structural extension to logistic regression: Discriminative parameter learning of belief net classifiers, Mach. Learn. 59 (2005) 297–322. 





[72] A.M. Carvalho, T. Roos, A.L. Oliveira, P. Myllymäki, Discriminative learning of Bayesian networks via factorized conditional log-likelihood, J. Mach. Learn. Res. 12 (2011) 2181–2210. 





[73] J.A. Gámez, R. Rumí, A. Salmerón, Unsupervised naive Bayes for data clustering with mixtures of truncated exponentials, in: M. Studený, J. Vomlel (Eds.), Proceedings of the 3rd European Workshop on Probabilistic Graphical Models (PGM2006), 2006, pp. 123–130. 





[74] A. Fernández, J.A. Gámez, R. Rumí, A. Salmerón, Data clustering using hidden variables in hybrid Bayesian networks, in: Proceedings of the 4th International Conference of the European Research Consortium for Informatics and Mathematics, Working Group on Computing & Statistics (ERCIM2011), 2011. 





[75] A. Fernández, J.D. Nielsen, A. Salmerón, Learning Bayesian networks for regression from incomplete databases, Int. J. Uncertain. Fuzziness Knowl.-Based Syst. 18 (2010) 69–86. 





[76] A. Fernández, M. Morales, A. Salmerón, Tree augmented naive Bayes for regression using mixtures of truncated exponentials: Application to higher education management, in: M.R. Berthold, J. Shawe-Taylor, N. Lavrac (Eds.), Advances in Intelligent Data Analysis VII, Proceedings of the 7th International Symposium on Intelligent Data Analysis (IDA2007), in: Lecture Notes in Computer Science, vol. 4723, Springer, 2007, pp. 59–69. 





[77] M. Morales, C. Rodríguez, A. Salmerón, Selective naive Bayes for regression using mixtures of truncated exponentials, Int. J. Uncertain. Fuzziness Knowl.-Based Syst. 15 (2007) 697–716. 





[78] P.L. López-Cruz, C. Bielza, P. Larrañaga, Learning mixtures of polynomials from data using B-spline interpolation, in: A. Cano, M. Gómez-Olmedo, T.D. Nielsen (Eds.), Proceedings of the 6th European Workshop on Probabilistic Graphical Models (PGM2012), 2012, pp. 211–218. 

