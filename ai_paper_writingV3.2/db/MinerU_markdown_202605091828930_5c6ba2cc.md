# Challenges and applications of hosting capacity analysis in DER-rich power systems☆

![](images/47516ea355c2f42c6a6aca9a27fd8b3bc1163e38426bade28335a4044f13cfdd.jpg)


Ashish Kumar Karmaker a, Yang Du a,∗ iD, Jiajia Yang b, Mohan Jacob b iD 

a College of Science and Engineering, James Cook University, Cairns, QLD, Australia 

b College of Science and Engineering, James Cook University, Townsville, QLD, Australia 

# H I G H L I G H T S

• Reviews hosting capacity methods and challenges in DER-rich power systems. 

• Covers both transmission and distribution level hosting capacity analysis. 

• Highlights forecasting and transient constraints in hosting capacity estimation. 

• Discusses applications for planning, operation, resilience, and policy design. 

• Provides insights for hosting capacity-based TSO-DSO coordination. 

# A R T I C L E I N F O

Keywords: 

Hosting capacity 

Distributed energy resources 

Forecasting 

Steady-state and transient constraints 

Transmission-distribution networks 

# A B S T R A C T

Increasing trends of distributed energy resources (DERs) in power system networks have led to discussions on hosting capabilities. This paper presents a structured review of academic and industrial studies from the past decade, identifying key methodological challenges and applications of hosting capacity analysis covering both transmission and distribution networks. Unlike earlier reviews that focus mainly on distribution networks, this paper addresses hosting capacity analysis for both transmission- and distribution-levels, emphasizing forecasting, steady-state and transient constraints, and application-oriented perspectives for diverse DERs. This review identifies three principal research directions: (a) role of forecasting, scenario selection, performance factors, and control strategies in hosting capacity limits, (b) consideration of steady-state and transient constraints in violation checking, and (c) translation of hosting capacity insights into practical applications for grid planning, operational scheduling, resilience enhancement, operational coordination, and market participation. By synthesizing recent academic and industrial trends, this paper offers actionable insights and strategic recommendations to empower transmission and distribution system operators and drive future applications of hosting capacity analysis in DER-centric grid infrastructures. 

# 1 . Introduction

Conventional power systems were primarily built to handle unidirectional power flows to downstream customers. The rapid proliferation of distributed energy resources (DERs), including photovoltaic (PV) systems, electric vehicles (EVs), and battery storage systems, has transformed this paradigm and intensified concerns over network hosting capacity (HC). This HC analysis offers a means to quantify the amount of additional DERs that can be accommodated without violating operational or reliability limits, making it a necessary tool for planners and operators [1]. 

Hosting capacity analysis is generally applied at two levels: planning and operation. Planning HC analysis focuses on infrastructure upgrades to estimate the available capacity for future DER generation and consumption, considering long-term needs, seasonal variations, and extreme events [2]. In contrast, operational HC analysis evaluates short-term or near real-time capabilities to handle DER generation and consumption, taking into account network dynamics [3]. Although most HC studies have focused on distribution networks, transmission-level HC is equally important, since downstream DERs can significantly affect bulk system stability and inter-regional power transfers [4]. 

Since the origination of the term “Hosting Capacity” in 2011 by Math Bollen, HC analysis has employed a wide range of methods, datasets, and constraints [5]. Common approaches include deterministic, stochastic, optimization-based, and streamlined methods, each balancing accuracy and computational efficiency differently [4,5]. HC analysis requires network topology, load profiles, and DER import and export profiles as inputs. The requirements and complexities of DER hosting capacity assessment depend on the chosen technologies, regulatory constraints, downstream sizes, and characteristics of the investigated networks [5]. In existing HC studies, both static and empirical time-series datasets for DERs and loads are utilized, which provide a snapshot of the current network capabilities [6,7]. These datasets fail to capture future growth, weather variations, regional customer diversities, and regulatory standards. Forecasting and state estimation techniques can address these limitations but remain underutilized in HC analysis. 

Although network capacity is influenced by both steady-state and transient constraints, HC studies have primarily focused on steady-state limits such as voltage deviations, thermal loading, voltage imbalance, and power losses [8–10]. In contrast, transient constraints such as frequency stability, voltage dips and recovery, protection coordination, and dynamic voltage stability are largely unexplored in HC analysis. Research on EV hosting capacity estimation has shown that the use of multiple performance constraints may shrink hosting capacity limits and improve accuracy [11,12]. However, the computational complexity is also increased with the use of multiple constraints [11,12]. Additionally, the set of possible performance factors is theoretically open-ended (i.e., higher-order harmonics, flicker, and transient-level phenomena) [13,14]. Therefore, to achieve a balance between accuracy and computational burden, a critical selection of performance constraints through sensitivity analysis or grid-impact screening is necessary [15,16]. 

Table 1 presents a comparison of existing review papers published over the past decade on HC analysis, outlining DER types, performance factors, and the types of studied networks: microgrid, distribution, or transmission. It also indicates whether these studies consider application-oriented aspects, including planning and operations. The comparison shows a strong dominance of distribution-level HC studies, while transmission-level analyzes are limited and mostly appear as individual primary research articles. In addition, all reviews addressed the steady-state constraints listed in Table 1. However, due to rapid fluctuations in demand and generation among participating entities, both steady-state and transient constraints are crucial for a comprehensive hosting capacity assessment, as explained in [17]. 

In [4,18,19], EV hosting capacity analysis, existing methods, tools, constraints, and enhancement approaches are discussed. In [5,8–10,20– 24] methods, constraints, and tools available for PV hosting capacity estimation and enhancement in distribution networks are discussed. A few review papers discuss combined PV-EV hosting capacity estimation methods [25,26], and a few explain hosting capacity enhancement in distribution networks [27]. All these papers review and discuss distribution network-centric HC analysis, overlooking transmission-level studies in DER-rich power systems. 


Table 1 Comparison with existing review papers on hosting capacity.


<table><tr><td>Ref.</td><td>PV</td><td>EV</td><td>Performance factors</td><td>Network</td><td>Applications</td></tr><tr><td>[5]</td><td>√</td><td>√</td><td>S</td><td>D</td><td>×</td></tr><tr><td>[4]</td><td>×</td><td>√</td><td>S</td><td>D</td><td>×</td></tr><tr><td>[10]</td><td>√</td><td>×</td><td>S</td><td>D</td><td>×</td></tr><tr><td>[18]</td><td>×</td><td>√</td><td>S</td><td>D</td><td>×</td></tr><tr><td>[26]</td><td>√</td><td>√</td><td>S</td><td>D</td><td>×</td></tr><tr><td>[19]</td><td>×</td><td>√</td><td>S</td><td>M</td><td>×</td></tr><tr><td>[9]</td><td>√</td><td>√</td><td>S</td><td>D</td><td>×</td></tr><tr><td>[22]</td><td>√</td><td>×</td><td>S</td><td>D</td><td>×</td></tr><tr><td>[8]</td><td>√</td><td>√</td><td>S</td><td>D</td><td>×</td></tr><tr><td>[21]</td><td>√</td><td>×</td><td>S</td><td>D</td><td>×</td></tr><tr><td>Current</td><td>√</td><td>√</td><td>S + T</td><td>T - D</td><td>√</td></tr></table>


Note: ✓ - Yes, × - No, ?? - Steady-state limits, ?? - Transient limits, ?? - Microgrid, ?? - Distribution Network, ?? - Transmission Network. 


Only a limited number of studies have investigated transmissionlevel hosting capacity. In [17], transmission PV hosting capacity for a 2000-bus synthetic power grid system was studied using deterministic methods that account for steady-state and transient constraints. It is shown that PV hosting capacity limits are lower when both constraints are considered to ensure system stability and reliable operation. In [28], it is demonstrated that region convexification based on the exact power flow model yields significantly higher accuracy in transmissionlevel hosting capacity region estimation than the DC power flow method; however, the analysis is limited to voltage stability constraints only. Additionally, a few studies have examined the transmission-distribution interface to evaluate deterministic and optimization-based hosting capacity using static and historical datasets, mostly considering voltage stability as the main criterion [11,29,30]. Hence, careful consideration of critical constraints and explicit variability of load and DERs is essential to modernize the emerging hosting capacity analysis in transmission-distribution networks. 

In parallel, an industry report highlights three broader applications of hosting capacity analysis: guiding policymakers and operators, facilitating customer interconnections, and supporting strategic plans for stakeholders [31], which require a more granular application. Hence, this paper reviews HC assessment and applications in DER-rich power systems to support key stakeholders, particularly network operators and planners, in achieving mutually beneficial outcomes. 

Navigating the vast body of literature on hosting capacity can be daunting for power system professionals. This review will ease the process by providing a comprehensive overview of critical challenges and applications of HC analysis in DER-rich power networks. In the current transmission networks, there has traditionally been less need for a “hosting capacity” metric in the classical distribution-level sense. However, the rapid growth of aggregated behind-the-meter DERs is now creating upstream impacts that motivate emerging work on transmission-level HC. Therefore, this review intends to consolidate hosting capacity analysis frameworks for transmission-distribution networks, with a focus on the specific contributions as follows: 

• A unified review that bridges both transmission and distribution perspectives, 

• Comprehensive classification of steady-state & transient constraints and the need for scenario selection and critical constraint identification, 

• Role of forecasting, performance factors, prosumers, and control strategies in hosting capacity limits and 

• Application-oriented HC framework linking planning, operations, resilience, market participation, and transmission-distribution coordination. 

This paper addresses these gaps by presenting a structured review of academic and industrial studies from the past decade. It identifies methodological challenges, compares existing tools and approaches, and examines practical applications of HC analysis for both transmission and distribution networks. The remainder of the paper is divided into three sections. Section 2 presents background, methods, tools, and impact factors in hosting capacity analysis. Additionally, it discusses recent hosting capacity studies and challenges for both transmission and distribution networks. Section 3 summarizes the applications of hosting capacity in transmission and distribution networks. Section 4 explains future research directions, and Section 5 concludes with a summary of findings from this review. 

# 2 . Hosting capacity analysis

The term “Hosting Capacity” originated from the IT domain, specifically concerning server capacity to accommodate web user access [32]. Although Math Bollen introduced the term “Hosting Capacity” in 2011 to describe a network’s ability to integrate DERs [33], there are many interpretations of hosting capacity found in recent studies $[ 4 , 5 , 1 0 , 1 8 , 2 6 ]$ . These definitions focus on static conditions and specific limits, instead of explicitly covering diverse technologies, dynamic behavior, and multi-index requirements. Therefore, a unified and generic definition across various technologies, methodologies, and regulatory compliance remains elusive [9,34]. Determining hosting capacity is a multidimensional problem driven by specific DERs, grid, methods, constraints, and software used. This section will review these aspects in detail to comprehend the hosting capacity analysis. 

# 2.1 . Methods

According to the literature, hosting capacity estimation can be classified based on objectives, technologies, and methods, as shown in Fig. 1. Hosting capacity analysis requires inputs with varying time resolutions, ranging from very short-term to long-term, depending on its purpose. Besides, technological differences classify hosting capacity into import, export, or both. “Import” hosting capacity is the maximum power that can be supplied to the $\mathrm { g r i d } ,$ while “Export” hosting capacity is the maximum power that can be sent from the grid to distributed energy resources. Across these categories, the methods used in literature and industry projects vary, primarily falling into two groups: model-based and model-free approaches, as illustrated in Fig. 1. The model-based application requires a grid topology and associated parameters to find hosting capacity. In contrast, model-free estimation eliminates the need for an explicit grid model or extensive simulations, as applied in PV hosting capacity analysis [35,36]. Although model-free methods provide rapid data-driven responses, relying on smart devices is challenging for traditional networks, and training requires a vast amount of historical data [35]. As DERs, including PV and EV, continue to evolve and historical plug-in data remains scarce, model-free approaches still face significant challenges. 

Although data-driven models are being used in the literature for HC estimation [35,36], the scarcity of DER datasets remains. The stepby-step procedure for HC estimation using a model-based approach is depicted in Fig. 2, which includes setting objectives, forecasting for obtaining load and DER datasets, DER allocation, and impact analysis. The model-based assessment methods are divided into four categories: deterministic, probabilistic, optimization, and streamlined approaches [4,5]. The deterministic method emphasizes worst-case scenarios with predefined DER data, potentially overlooking dynamic features [37,38]. The worst-case, $t _ { W C } ,$ , is chosen in [39], using Eq. (1), where ?? , $P _ { L } ( t )$ and $P _ { P V } ( t )$ denote the set of possible worst cases, load demand and PV export, respectively, at a given time ??. 

$$
t _ {W C} = \arg \max _ {t \in W} \left(P _ {L} (t) - P _ {P V} (t)\right) \tag {1}
$$

![](images/6902e2960e31317946b7a6da8d0dca717d8ddd998866fd5d3cfb022aaba17ec8.jpg)



Fig. 1. Classification of hosting capacity analysis.


![](images/4c463eb54bf4c4927c611a2ced90946af45d30995b5ed69a410877155bbfdafe.jpg)



Fig. 2. Flowchart of hosting capacity analysis.


As the deterministic method reduces computational burden by skipping uncertainties with limited data, it may overlook critical events and compromise accuracy in planning and operation [10]. To capture the inherent variability of DERs, stochastic methods such as Monte Carlo simulation and Latin Hypercube sampling are widely used in scenario generation [40–42]. However, these stochastic approaches can produce inconsistent scenarios, impacting both accuracy and computational complexity [6,43]. In contrast, optimization methods aim to determine the maximum hosting capacity through optimal power flow (OPF) while adhering to grid performance for worst-cases with a specific set of constraints [44,45]. These methods are more scalable and efficient than stochastic approaches, using chance-constrained optimization to handle multiple scenarios and allow limited constraint violations within a defined probability threshold. Additionally, to address missing realtime data, forecasting and state estimation can be used to approximate unavailable inputs before executing the OPF. Moreover, selecting an inappropriate number of scenarios can distort system behavior, leading to inaccurate results, increased computational load, and suboptimal decision-making. 

To address these issues, studies used a modified stochastic method called “Streamlined approach,” with a structured scenario selection that ensures computational efficiency while capturing real-world variations [12,46,47]. Firstly, PG & E formulated a streamlined approach for determining hosting capacity, facilitating better planning and operation [5]. The streamlined hosting capacity studies offer fast responses; however, scenario selection is crucial for achieving optimal accuracy. Although current studies utilize a simplistic scenario selection approach, advanced clustering or percentile-based reduction methods may be more effective in capturing the planning and operational aspects [48]. Furthermore, considering regional plug-in variations and multiple DERs is vital, yet current studies primarily focus on PV systems. 

Although the core analytical steps involved in the hosting capacity analysis, such as power flow analysis, constraint checking, and scenario-based evaluation, for transmission networks are quite similar to those for distribution networks, the application granularity and operational focus differ significantly. Distribution-level HC analysis starts with downstream customers, whereas transmission-level HC starts with the aggregation of zone substations and major connection points in between T-D layers. 

Distribution networks are dominated by localized steady-state constraints where affect of transient phenomena rarely limits hosting capacity. In contrast, transmission networks emphasize transient limits in addition to steady-state constraints, as disturbances at the high-voltage level directly affect system-wide stability, generator synchronism, protection limits, and inter-regional oscillations. Also, transmission networks host large synchronous generators and utility-scale inverters whose dynamic interactions require rigorous EMT or RMS stability assessment. Therefore, the proposed method of transmission network hosting capacity analysis may consider those mentioned factors, as shown in Fig. 3, which shows how downstream distribution-level hosting capacity profiles (import/export) are fed into the transmission-level aggregation process. First, the aggregated envelopes are checked against steady-state limits, followed by scenario selection and identifying the most critical constraint cases. These cases can be between minimum and maximum import and export profiles. The selected cases are then tested against transient stability limits, and the remaining feasible import/export envelopes can be termed as final transmission hosting capacity. 

![](images/3f869077635f1ddeffcd539ab9f897eb19d95486b85498322863044c4d6da7aa.jpg)



Fig. 3. Proposed method for transmission hosting capacity analysis.


# 2.2 . Tools

In academia and industry, several open-source and commercial tools are used for load flow analysis, as shown in Table 2, covering features such as load flow engines, stochastic models, optimization, transient analysis, customizing options, and best applications [4,21]. Typically, the selection of a tool for hosting capacity analysis depends on the objectives, data needs, technical and operational constraints, methodology, and computational time [18,25]. In the existing review papers on hosting capacity [4,5,8,10,21] tools with capabilities for distributioncentric hosting capacity were discussed. However, emerging extreme and unprecedented events on power grids reveal the importance of tools capable of steady-state capability for transient analysis. 

For instance, open-source tools such as OpenDSS, GridLAB-D, and MATPOWER offer steady-state analysis with customization facilities. Among these, OpenDSS is particularly suitable for large-scale Monte Carlo simulations and hosting capacity studies, while GridLAB-D is better suited for time-series simulations and smart grid research. However, these tools generally lack transient analysis capabilities. 

Besides, commercial tools such as NEPLAN, CYME, and HOMER provide a range of features, including stochastic and optimization modules. Another software, HOMER is well-suited for hybrid microgrid design and economic optimization, whereas CYME is widely used by utilities for detailed distribution system modeling. EPRI also developed “Distribution Resource Integration and Value Estimation (DRIVE)” to determine hosting capacity using steady-state voltage and thermal limits, and locational features. To integrate transient analysis, several commercial tools, such as PSCAD, PSS®E, ETAP, Powerworld simulator, and DIgSILENT PowerFactory, can be used with varying degrees of customization in transmission and distribution network analysis. PSCAD is recommended for high-frequency Electromagnetic Transient (EMT) studies, while PowerFactory and PSS®E are suitable for Root Mean Square (RMS) analysis. DigSILENT PowerFactory, ideal for longterm planning, integrates most features but focuses on low-frequency transients, limiting its ability to capture high-frequency ones. PSS®E, used for both transient and steady-state analysis, employs the deterministic time-series method, which incurs a significant computational burden. Therefore, tool selection should align with the intended application, such as steady-state/dynamic studies, deterministic/stochastic approaches, and planning/operational analysis, to ensure methodological relevance and computational efficiency. 

# 2.3 . Impact factors

The impact factors are summarized in Fig. 4 and classified into grid and DER-specific factors. The consideration of more impact factors may constrain hosting capacity and increase computational burden, as explained in [4,10,26]. 

# 2.3.1 . Role of grid factors

Hosting capacity is significantly influenced by grid-specific factors, such as network topology, availability of control assets, and operational constraints [5]. Grid topology affects hosting capacity by influencing power flow paths, voltage regulation, and thermal loading, especially in radial networks, which often face more constraints than meshed ones. The availability of control assets, including voltage regulators, OLTCs, and smart inverters, may enhance hosting capacity by actively managing voltage and reactive power, mitigating the impacts of high DER penetration. 

![](images/f08d7b977cb12ff4b771cdab2084c346ac40aa70ec2710f1d042fee5890b60db.jpg)



Fig. 4. Impact factors in hosting capacity assessments.



Table 2 Comparison of load flow analysis tools in hosting capacity estimation [4,5,21].


<table><tr><td>Software</td><td>Load flow</td><td>Stochastic</td><td>Optimization</td><td>Transient</td><td>Customization</td><td>Type</td><td>Best use</td></tr><tr><td>OpenDSS</td><td>√</td><td>√</td><td>×</td><td>×</td><td>Python, MATLAB</td><td>Open-Source</td><td>Planning, operation</td></tr><tr><td>GridLAB-D</td><td>√</td><td>√</td><td>√</td><td>×</td><td>Python</td><td>Open-Source</td><td>Operational studies</td></tr><tr><td>DiSILENT</td><td>√</td><td>√</td><td>√</td><td>√</td><td>Python, DPL</td><td>Commercial</td><td>T-D coordination, transient</td></tr><tr><td>ETAP</td><td>√</td><td>√</td><td>√</td><td>√</td><td>Python, MATLAB</td><td>Commercial</td><td>Real-time operation</td></tr><tr><td>CYME</td><td>√</td><td>√</td><td>√</td><td>×</td><td>API, Excel</td><td>Commercial</td><td>Planning with uncertainty</td></tr><tr><td>PSS®E</td><td>√</td><td>√</td><td>√</td><td>√</td><td>Python, API</td><td>Commercial</td><td>Transmission-level analysis</td></tr><tr><td>NEPLAN</td><td>√</td><td>√</td><td>√</td><td>×</td><td>Python, API</td><td>Commercial</td><td>Distribution planning</td></tr><tr><td>PowerWorld</td><td>√</td><td>√</td><td>√</td><td>√</td><td>Python, API</td><td>Commercial</td><td>Market and co-simulation</td></tr><tr><td>MATPOWER</td><td>√</td><td>√</td><td>√</td><td>×</td><td>MATLAB, Python</td><td>Open-Source</td><td>Optimization, research</td></tr><tr><td>HOMER</td><td>√</td><td>√</td><td>√</td><td>×</td><td>Python, Excel</td><td>Commercial</td><td>Microgrid economics</td></tr><tr><td>PSCAD</td><td>√</td><td>×</td><td>×</td><td>√</td><td>Fortran, Python, API</td><td>Commercial</td><td>High-fidelity transient</td></tr></table>

![](images/c582af827aeccc93c99afa145978635ffeff603b6dfc2b27113dfe7b81982cb6.jpg)



Fig. 5. Performance constraints for hosting capacity analysis.


When determining hosting capacity, grid constraints, which are divided into steady-state and transient factors, as illustrated in Fig. 5, play a crucial role. The use of single or a few selective constraints may not necessarily reflect the dominant performance indices. As discussed in [12], selecting multiple constraints improves accuracy in EV hosting capacity assessment but introduces a computational burden, requiring a trade-off between accuracy and complexity. Currently, distribution network-centric HC estimation typically considers steady-state constraints, such as voltage deviations, power loss, thermal overloading, voltage unbalance, reverse power flow, and power quality issues, with voltage limits being the most common for estimation [4,5,10]. High inverter-based renewable penetration in upstream transmission increases transient limits, including frequency deviations and voltage dips, yet these are often overlooked in planning and operation [49,50]. Unlike steady-state constraints, transient constraints evaluate system stability during disturbances and can limit hosting capacity even when steadystate limits are met [17]. Accurately capturing these effects requires EMT or RMS simulations, which are computationally intensive but essential for identifying hidden constraints in transmission-distribution networks. 

# 2.3.2 . Role of DER factors

In HC estimation, DER sizes and their allocation significantly affect localized changes in performance constraints. Homogeneous DER placement can cause local voltage or thermal issues, while random allocation may unevenly strain the grid, complicating HC assessment. Hence, improved visibility or realistic assumptions are required for accurate HC estimation, which can be achieved using high-quality datasets for generation and consumption. However, the lack of smart metering and the early stage of DER adoption make it difficult to obtain reliable datasets for accurate HC analysis. 

The critical constraints and regulatory limits for hosting capacity vary across regions and network types, as shown in Table 3 [5,18]. Urban, suburban, and rural networks each have distinct topologies and operational characteristics, requiring tailored constraint selection. Urban networks should address thermal limits and voltage regulation 


Table 3 Performance constraints used in different countries.


<table><tr><td>Country</td><td>PC1</td><td>PC2</td><td>PC3</td></tr><tr><td>Australia</td><td>-6 % and +10 %</td><td>100–150 %</td><td>2 %</td></tr><tr><td>Brazil</td><td>-8 % and +5 %</td><td>187.5 %</td><td>3 %</td></tr><tr><td>Canada</td><td>±6 % of Vn</td><td>100 %</td><td>-</td></tr><tr><td>China/Taiwan</td><td>±5 % of Vn</td><td>100 %</td><td>2 %</td></tr><tr><td>Denmark</td><td>±5 % of Vn</td><td>-</td><td>2 %</td></tr><tr><td>United Kingdom</td><td>-15 % and +10 %</td><td>100 %</td><td>1.3 %</td></tr><tr><td>United States</td><td>±5 %</td><td>150 %</td><td>-</td></tr></table>


PC1- Voltage limits, PC2- Overloading limits, and PC3- Voltage unbalance. 


due to high customer density, while suburban networks must prioritize localized voltage deviations and thermal limits to balance current challenges and future growth. Furthermore, rural networks, with long feeders and sparse loads, should concentrate on reducing voltage drops and enhancing resilience to cope with extreme weather events. As such, explicitly incorporating the critical needs and standards allows for an accurate estimation of hosting capacity without the unnecessary inclusion of multiple constraints, which further increases complexity [62]. 

# 2.3.3 . Role of forecasting

As shown in Table 4, static and empirical time-series datasets are commonly used in HC estimation, offering a snapshot of current network capabilities [58,63,64]. Due to the uncertainty and variability in load and generation, these datasets often fail to capture critical factors such as customer diversity, growth rates, weather variations, plug-in choices, and usage patterns [65]. Therefore, precise forecasting of demand and generation is needed for the grid operators to manage network performance and stability [66]. 

To resolve these issues, advanced forecasting models can be implemented, categorized into very short, short, medium, and long-term horizons based on the objectives for hosting capacity analysis, as shown in Fig. 6. While forecasting models are often refined to minimize errors and economic losses, their integration into hosting capacity estimation remains limited, with most models overlooking distributed demand and generation growth [67]. For instance, solar forecasting often assumes uniform irradiance across different locations, such as residential areas, suburbs, or cities. However, solar irradiance and weather patterns can vary significantly across the jurisdictional areas of large-scale power systems [68,69]. Recent literature classifies load forecasting into quantitative methods, based on empirical data, and qualitative approaches, relying on expert judgment or customer opinions [70,71]. While aggregated load is more predictable, individual demand forecasting is challenging due to variability in DER behavior, weather, and regional demographics [70]. Despite growing recognition of the importance, forecasting is not yet explicitly integrated into most hosting capacity assessment frameworks, which can lead to biased HC estimates and unnecessary computational complexity [13,72]. 

In the practical hosting capacity assessment framework mentioned in Fig. 2, forecasting is used as a pre-processing step to generate load and generation profiles. Specifically, forecasted demand and generation profiles are used to construct representative scenarios for deterministic HC, reduce the dimensionality and sampling space of probabilistic scenarios in stochastic HC methods, and define boundary conditions for optimization-based HC calculations. Compared with conventional Monte Carlo-based stochastic sampling, forecast-based scenario formulation simplifies HC analysis workflows and reduces computational complexity without sacrificing realism in system variability. 

# 2.3.4 . Role of prosumers

The increasing presence of prosumers introduces significant fluctuations in power exports and imports, driven by the variability of rooftop PV generation and the time-dependent charging behavior of EVs, respectively. In PV-rich distribution networks, high levels of solar 


Table 4 Summary of hosting capacity studies.


<table><tr><td>Ref. &amp; Year</td><td>Network</td><td>HC Method</td><td>DER &amp; Load datasets</td><td>Type of DER</td><td>Constraints</td></tr><tr><td>[39], 2024</td><td>D</td><td>Stochastic</td><td>Empirical</td><td>PV</td><td>VL, TL, OL</td></tr><tr><td>[16], 2024</td><td>D</td><td>Data-driven</td><td>Empirical</td><td>PV</td><td>VS</td></tr><tr><td>[56], 2024</td><td>D</td><td>Optimization-based</td><td>Typical</td><td>PV</td><td>VL, TL</td></tr><tr><td>[57], 2024</td><td>D</td><td>Stochastic and optimization</td><td>Random</td><td>PV</td><td>VL, TL, OL</td></tr><tr><td>[12], 2023</td><td>D</td><td>Streamlined</td><td>Historical</td><td>EV</td><td>VL, TL, PL, VU</td></tr><tr><td>[38], 2022</td><td>D</td><td>Deterministic and stochastic</td><td>Random</td><td>PV</td><td>VL, VU, OL</td></tr><tr><td>[58], 2021</td><td>D</td><td>Optimization-based</td><td>Historical</td><td>PV</td><td>VL, PB</td></tr><tr><td>[7], 2021</td><td>D</td><td>Deterministic</td><td>Historical</td><td>PV-EV</td><td>VL</td></tr><tr><td>[59], 2021</td><td>D</td><td>Stochastic</td><td>Historical</td><td>PV</td><td>VL</td></tr><tr><td>[17], 2020</td><td>T</td><td>Time-series</td><td>Dynamic model</td><td>PV</td><td>TSL</td></tr><tr><td>[60], 2024</td><td>T</td><td>Time-series</td><td>Historical</td><td>PV</td><td>TLO</td></tr><tr><td>[28], 2024</td><td>T</td><td>DC power-flow</td><td>-</td><td>PV</td><td>VL, TL</td></tr><tr><td>[29], 2023</td><td>T-D</td><td>Optimization</td><td>Historical</td><td>PV</td><td>VL, TL, SCL</td></tr><tr><td>[11], 2021</td><td>T-D</td><td>Deterministic</td><td>Static</td><td>PV</td><td>VL</td></tr><tr><td>[30], 2020</td><td>T-D</td><td>Deterministic</td><td>Historical</td><td>PV</td><td>VL, TL, VSI</td></tr><tr><td>[61], 2015</td><td>T</td><td>Deterministic</td><td>Static</td><td>PV</td><td>HDL</td></tr></table>


Note: VL-Voltage limits, TL-Thermal limits, VU- Voltage unbalance, PL- Power loss, PB- Power balance, OL-Overloading limits, VS-Voltage sensitivity, VSI- Voltage stability index, HDL- Harmonic distortion limit, SCL- Short-circuit limit, TSL- Transient stability limits, TLO-Transmission line overloading. 


![](images/18f3380a74423c34616e874e0112077029238f8e8fb6a43ecf31d1e9da40680c.jpg)



Fig. 6. Forecasting techniques for operation and planning hosting capacity estimation (VSTF- Very Short-term Forecasting, STF- Short-term Forecasting, MTF-Medium-term Forecasting, and LTF - Long-term Forecasting).


![](images/10c952eb392b69d619292853874c82b573b21d5682158e07cf2bcf8210ee18b4.jpg)



Fig. 7. Duck curve for a real PV-rich Australian distribution feeder.


PV exports, largely driven by prosumers, lead to significant generationdemand mismatches, commonly known as the “Duck Curve,” as shown in Fig. 7. It illustrates the duck curve over four consecutive summer days in an Australian distribution network, highlighting the recurring impact of high midday solar generation [73]. The recent blackout in Spain highlights the critical importance of effectively managing prosumers in hosting capacity analysis, as unregistered or poorly coordinated distributed solar generation can cause rapid fluctuations in net load and compromise grid stability through unexpected frequency deviations. However, increasing trends of V2G prosumers will pose extra stress in the near future, shrinking export capabilities, which is evident in present studies [74,75]. Stability issues from solar and V2G exports, combined with rapid DER fluctuations from solar intermittency and EV charging, can trigger over-voltage, reverse power flow, and transient instability, reducing HC and straining protection systems [76,77]. To address these challenges, identifying potential prosumers in the network, as explored in [73,78], helps predict export probabilities and enhances the accuracy and effectiveness of HC calculations. 

# 2.3.5 . Role of control strategies

While hosting capacity is restricted by technical limits such as voltage, thermal loading, stability, and protection constraints, the extent to which these limits are reached depends strongly on how the network is operated and controlled. Therefore, HC is not a static attribute of the grid, but a dynamic outcome influenced by the effectiveness of control mechanisms across different voltage levels [79]. Fig. 8 shows the different categories of control mechanisms in transmission-distribution networks for performance management. These strategies obtained from existing studies [51–55] are divided into four categories, such as voltage control, thermal & power flow control, stability control, and flexibility & operational control strategy. 

In distribution networks, control strategies primarily aim to manage localized constraints arising from customer-level DER integration [51,80]. Smart inverter functions, such as Volt-VAR, Volt–Watt, constant power factor, coordinated operation of on-load tap changers and capacitor banks, and flexible demand control, all help mitigate voltage rise, reverse power flow, and thermal stress on feeders [81]. These actions can improve hosting capacity limits by expanding feasible operating regions in distribution networks. Emerging approaches, such as dynamic limits, may further enhance these control actions by adjusting exports and imports in real time based on network conditions. 

In transmission networks, control strategies operate at a broader system-level, shaping HC by maintaining stability, managing thermal congestion, and preserving security margins [55,82]. Synchronous condensers, STATCOMs, SVCs, and other flexible AC technologies enhance system strength, voltage stability, and controllability of power flow. However, the cost-effectiveness and technical viability of placement need to be assessed properly. Various schemes, such as wide-area monitoring, frequency response and ancillary services, and coordinated generation control, help ensure the system remains secure under dynamic contingencies, even with higher DER penetration at connection points [52,82]. These controls directly influence transfer capabilities, fault levels, stability margins, and expand the hosting capacity of the transmission assets. The control strategies at both levels extend operational limits, enabling greater DER accommodation without requiring immediate network augmentation. Therefore, integrating control strategies through cost-effective feasibility studies is necessary to increase HC in T-D networks. 

![](images/0c9bdca7da0df73bfd5885842c4477066bd7c0ca5465080d81fcf25ed6519072.jpg)



Fig. 8. Control strategies for transmission and distribution networks [51–55].


# 2.4 . Challenges in existing hosting capacity studies

HC is analyzed through assessment and enhancement in recent literature, both of which rely on estimation as a foundational step. In searching Google Scholar and Scopus databases by “Hosting Capacity” for the duration between 2014 and early 2025, 1061 research papers were found for hosting capacity estimation and enhancement. These were screened to retain only peer-reviewed English-language studies that explicitly address HC estimation, enhancement, or applications in transmission and distribution, considering individual or mixed DERs. 

It is seen that 72.31 % with PV, 26.29 % with EV, 0.48 % with heat pumps (HP), and 0.57 % with multiple DERs. Table 4 shows a detailed review of recent HC studies, including methods, networks, datasets, and constraints used. The majority of HC studies focus on distribution networks, with only a few studies referring to transmission-level analysis. To find the impacts of downstream DERs in upstream transmission networks, analyzing both steady-state and transient constraints is crucial, as explained in [50,83,84]. However, these studies mainly focus on standalone transient impacts, without integrating steady-state and transient effects to assess DER HC in transmission networks. Also, most studies focus on PV systems, with limited research addressing multiple DERs in assessing HC for transmission-distribution networks. 

There are several common challenges, such as modeling complexity, variability in DER and loads, a lack of standardized methods, and the scenario selection process for HC analysis in transmission and distribution networks. Radial and unbalanced distribution networks face challenges in modeling due to limited data availability and proximity to diverse DER interconnections. Also, in transmission network HC estimation, considering inertia and system stability, including steady-state and transient limits, is crucial due to the presence of inverter-based resources. The wide-area transmission network introduces multiple constraints, including N-1 contingency handling and inter-regional flows. Transient analysis in HC studies requires complex time-domain simulations, which are computationally intensive and pose challenges for stochastic analysis, necessitating efficient scenario reduction techniques. Another challenge lies in coordinating transmission HC studies with downstream distribution networks. Moreover, market and dispatch uncertainties may influence frequency variations and HC under complex operational and regulatory conditions. 

# 2.5 . Underlying challenges of hosting capacity analysis

Table 5 summarizes the key challenges and maturity levels for HC assessment in transmission and distribution networks. The maturity levels are semi-qualitative indicators based on a combination of factors, including methodological development, availability of tools and datasets, computational efficiency, and practical applications. Maturity values range from 0 (conceptually new) to 1 (well-established or widely adopted), indicating a comparative view of HC readiness levels across transmission and distribution networks. 

Although computational challenges in probabilistic hosting capacity assessment are higher in both transmission and distribution networks, they are particularly significant in transmission networks due to several unique factors. First, transmission network studies usually integrate both steady-state and dynamic contingencies. The dynamic contingencies, such as transient stability, frequency response, protection limits, and N-1 criteria, all require time-domain simulation for each probabilistic scenario. This causes a large scenario space, which incurs computational complexity. Secondly, transmission networks are highly meshed, with inter-regional coupling that precludes local linearization or feeder-level decoupling techniques often used in distribution HC studies. Thirdly, uncertainty at the transmission level typically involves large renewable farms, bulk industrial customers, market dispatch behavior, and downstream aggregated exports/imports, which require more sophisticated stochastic modeling than distribution networks. These factors collectively place stress on HC assessment, its complexity, and accuracy in transmission networks. 

Along with the computational complexity, transmission level HC studies still face challenges due to a lack of detailed downstream network models. Transmission system operators (TSOs) usually see only aggregated DER injections from downstream distribution feeders, without access to the detailed plug-in behavior for the behind-the-meter DERs. High DER penetration introduces fast inverter dynamics, voltage oscillations, and power quality transients [85]. Additionally, transmissiondistribution interactions are not fully captured in standard simulation tools, such as PSSE or PSCAD, which are primarily designed for bulksystem stability and transient studies [86]. Probabilistic HC studies are computationally intensive, and inter-regional flows and operational constraints further limit practical implementation. 


Table 5



Critical challenges and maturity levels for HC analysis in transmission and distribution networks, obtained from studies over the past decade. For maturity levels, Top (green) bar: Transmission network; Bottom (blue) bar: Distribution network.


<table><tr><td>Dimension</td><td>Transmission Networks</td><td>Distribution Networks</td><td>Maturity</td></tr><tr><td>Modeling</td><td>Lack of HC-specific models capturing DER impacts and T-D interactionsAccurate dynamic modeling of inverter-based resources for HC analysis</td><td>HC requires detailed feeder/LV representationHigh diversity of feeder topologies and DER types complicates modeling</td><td><img src="b6326b0335fe51c27d4943bb766642bde411da6b262a4e996436a7ef68498e75.jpg"/></td></tr><tr><td>Methodology</td><td>HC studies mostly rely on worst-case or contingency approachesProbabilistic HC at transmission level is conceptually new and computationally heavy</td><td>Deterministic HC well-established but conservativeStochastic HC is more advanced, but scenario selection is complex</td><td><img src="2e4118b3bd9da69377e5995501612f10cc356dcad59f574db2ec07de3da6909f.jpg"/></td></tr><tr><td>Data and Tools</td><td>PMU/SCADA data resolution limits dynamic HC studiesLow visibility for downstream DER profilesExisting transmission tools are tailored for stability studies rather than explicit HC analysis</td><td>Limited smart meter and DER operational data constrain realistic HCDistribution tools (OpenDSS, CYME, GridLAB-D) include HC features but lack scalability and interoperability with transmission-level platforms</td><td><img src="412033c9ae5f78f2b895069ac6c72db9ac25c3c876f6ce4f306146079c04c56a.jpg"/></td></tr><tr><td>Computational Complexity</td><td>Probabilistic HC under stability constraints is computationally intensiveFull-scale transmission HC assessment remains impractical due to nonlinear optimization and scenario explosion</td><td>HC estimation with high DER penetration is data- and computation-heavyReal-time HC assessment not yet feasible for operating envelopes due to high DER diversityScaling HC calculations across multiple feeders with diverse DER types remains challenging</td><td><img src="4c335ee10bf135a0ad335384a351bd5808872668cfda0045fe3a753500356b7d.jpg"/></td></tr><tr><td>Regulatory and Policy Constraints</td><td>No explicit HC standards or interconnection codes at transmission levelInter-regional transfer limits may restrict HC allocation</td><td>HC embedded in local interconnection/export rules, but varies widelyPolicies, tariffs, or restrictive limits can unintentionally constrain hosting potential of DERs</td><td><img src="0dc6e31534e4ef2a7cc06b6fdb65abf5ba1c422a25b1e3f1b538f376cd224925.jpg"/></td></tr><tr><td>Power Quality / Reliability</td><td>HC impact on oscillatory stability and bulk reactive power support is not well-studiedDER fault contributions challenge transmission protection schemes</td><td>HC constrained by voltage rise, harmonics, and imbalance issuesReliability indices (SAIFI, SAIDI) increasingly influenced by DER</td><td><img src="d6a8441cfddc6cba3c677a0ebf22dbccbfb280ef8151e043278619429b03b8d0.jpg"/></td></tr><tr><td>Geospatial / Topology Factors</td><td>Long-distance inter-regional flows affect HC distributionMethods for allocating HC spatially at the transmission scale are limited</td><td>Feeder type (urban/rural/suburban) and characteristics strongly influence HCUncertain DER locations and sizes cause voltage and thermal constraints to be more difficult to predict in HC analysis</td><td><img src="a1642361a4a8bf1a0ada408c1bd30f780bdd931a5b1b01b0c00859b01069e29b.jpg"/></td></tr><tr><td>Economic / Market Considerations</td><td>No clear framework for linking HC with wholesale energy market participationDER-driven flexibility services not yet reflected in HC metrics</td><td>HC already shaped by tariffs, incentives, and DER market pilotsEconomic constraints can limit practical HC despite technical headroom</td><td><img src="45e3489eae876cc976c7f3f3971e8750b170539d474f7dc994eb0f995968d5e6.jpg"/></td></tr><tr><td>Uncertainty / Forecasting</td><td>Transmission HC under uncertainty is largely unexploredForecast-driven HC methods emerging but not validated in the transmission scale</td><td>HC estimation under DER uncertainty is relatively complexRequires scenario generation and validation</td><td><img src="5df9463f9c5cee416a6768ab1b8570283b21e938fcba6f658cacb2077c9c4249.jpg"/></td></tr><tr><td>Scalability and Integration</td><td>HC concepts not integrated into transmission planning and operational workflowsMethods must extend across T-D boundaries for system-wide HC</td><td>HC integration with distribution network management is ongoing, but still limited to pilotsScaling across multiple feeders remains challenging</td><td><img src="8cb552a9ae0e374b825d411053216254ae7f2f27b6e5f753c72bcc0cd993f2dd.jpg"/></td></tr></table>

At the distribution level, HC estimation is more advanced but still faces significant hurdles. Real-time HC assessment is theoretically possible, but the combination of high DER diversity, uncertain locations, detailed time-series data requirements, and plug-in uncertainties 

makes it impractical. Distribution-level tools, such as OpenDSS, CYME, and GridLAB-D, can model feeder-level HC, but scaling across multiple feeders with upstream networks and integrating with real-time operational platforms remains challenging. 

![](images/8d04ba8c8ef80eb6f1a0eb149d71898cc87a4c347f9e5cf6bea7db17a539b9d0.jpg)



(a)


![](images/bd7fb7f0d4b9bf28bc718dfafc4defb93586611e32cb589bb0657f5e2435c6e8.jpg)



(b)



Fig. 9. Hosting capacity enhancement studies: a) types, b) technologies.


# 3 . Applications of hosting capacity analysis

This section examines practical applications at a granular level, based on DER hosting capacity estimation, primarily categorized for planning and operational purposes. 

# 3.1 . Increased DER integration capabilities

This section reviews the key applications of HC analysis to foster future DER integration. Current research statistics identify three key approaches to enhance hosting capacity: planning, operational, and technology adaptation methods, as shown in Fig. 9(a). The effectiveness of these methods depends on stakeholder benefits, technology readiness, network reliability, and regulatory compliance [5]. Fig. 9(b) highlights the greater PV hosting capacity enhancement research in the literature compared to the EVs. The growing shift toward transport electrification has driven the need for research on combined DER hosting capacity enhancement [7]. 

The technology adaptation deals with the reinforcement of advanced technology in the networks. These techniques integrate OLTC transformers [87], soft open points [88,89], and feeder reconfiguration [90], to comply with voltage and thermal limits. Real-time grid management and control strategies to optimize hosting capacity without major upgrades are known as operational strategies. It includes coordinated active/reactive power management [91,92] and smart inverter control [93] to improve hosting capacity. As these methods often involve costly adjustments and technology adaptations, prioritizing planning-level solutions is pivotal to minimize future retrofits and protect stakeholder benefits. In [94], optimization algorithms are used to allocate PV resources and strengthen hosting capabilities. To improve PV hosting capacity, several planning-level solutions, including optimal placement of battery storage systems [95], and static VAR compensators [96], are proposed. To improve EV hosting capacity, the optimal charger allocation [97] and capacitors [98] are proposed. All these factors are directly linked with regional demographics, policy frameworks, and initiatives [18]. 

# 3.2 . Managing prosumers’ flexibilities

Managing increased prosumers in the distribution networks employs two control mechanisms—fixed and dynamic limits [99], as explained in Fig. 10. Utility operators in Australia and several other countries assign fixed export or import limits to customers at connection points, regardless of the diverse needs, capacities, and network constraints [74]. Setting fixed limits for solar and V2G prosumers ensures equal export opportunities but may compromise network integrity, limiting flexibility and optimal resource utilization [100]. To resolve these issues, “dynamic operating envelope $( \mathrm { D O E } ) ^ { \mathfrak { N } }$ came to light, which provides time-varying limits for the customers while maintaining technical constraints [101]. The DOEs are usually computed in terms of hosting capacity using either an iterative [101] or OPF method considering voltage and thermal limits [102]. Although it offers flexible export opportunities for prosumers, ignorance of diverse capabilities and nodal situations limits stakeholder benefits. Table 6 shows a summary of the hosting capacity allocation methods in existing literature. To maintain fairness in prosumer exports, weighted proportional [75], and equitable allocation [103], dynamic export limits and community storage systems [104] are proposed. Recently, a Shaped Operating Envelopes (SOEs) have been introduced to refine DOEs by adding aggregator/customer preferences and network support [105]. However, diverse prosumer capacities and nodal constraints may affect fairness issues. As export limits are primarily determined for PV-based battery storage, adding V2G requires further analysis, necessitating an evaluation of market trends to identify potential compatibility issues. 

![](images/bf2f34f499809f3c6a89689f72269c6e427f5b54fb16a3dd90199b8df8300e73.jpg)



Fig. 10. Export-import control limits [74,102].



Table 6 Comparison of hosting capacity allocation methods.


<table><tr><td>Method</td><td>Complexity</td><td>Adaptability</td><td>Fairness</td><td>Forecasting</td></tr><tr><td>Fixed [74]</td><td>Low</td><td>No</td><td>Low</td><td>Not needed</td></tr><tr><td>Dynamic [102,103]</td><td>High</td><td>Yes</td><td>Medium</td><td>Load and DER</td></tr><tr><td>Priority-Based [73,75]</td><td>High</td><td>Yes</td><td>High</td><td>Load and DER</td></tr><tr><td>Market-Based [105]</td><td>High</td><td>Yes</td><td>Medium</td><td>Price</td></tr></table>

# 3.3 . Resilience and reliability planning

Hosting capacity analysis can play a pivotal role in resilience and reliability planning, especially for extreme weather events and grid uncertainties. Extreme events, such as heatwaves, storms, floods, or wildfires, can significantly impact power generation and consumption patterns [106]. The hosting capacity during extreme events can be affected by temperature, wind speed, flooding, and equipment failures. The combined effect of these factors may reduce hosting capacity by a factor known as the reduction factor, $R _ { f } ,$ as in equation (2) in Fig. 11. This reduction factor provides insights into the extent to which the grid can support customers during extreme events or vice versa. The hosting capacity under extreme events, $\mathrm { H C } _ { \mathrm { e x t r e m e } } ,$ , can be calculated as in equation (3), as shown in Fig. 11. $_ \mathrm { H C _ { \mathrm { { b a s e } } } }$ is the baseline hosting capacity, which can be estimated using the methods discussed in Section 2. Each extreme event contributes a reduction factor $R _ { i : }$ , where ?? is the number of extreme event factors. Fig. 11 shows the conceptual steps for improving network resilience during extreme events through hosting capacity analysis. The overall hosting capacity can be a factor of baseline hosting capacity and reduction factors based on extreme events. Network operators can enhance grid resilience by assessing hosting capacity for extreme cases to identify weak areas or optimize DER dispatch. Additionally, hosting capacity estimation helps prevent blackouts and plan for restoration by identifying DER potential in a microgrid, thereby supporting critical loads during outages [107]. 

# 3.4 . Operational scheduling and market regulation

HC analysis is crucial in scheduling DER import-export to ensure grid stability and optimize resource utilization. Operational scheduling for EV charging stations using dynamic charging-discharging rates is analyzed in [108]. By assessing real-time and forecast-based hosting capacity, grid operators can determine the best time slots for EV charging, battery storage charging/discharging, and demand response without exceeding network constraints [109]. HC analysis provides the technical foundation to align market mechanisms with real-time network constraints [110]. Dynamic pricing [6,111] and setting regulatory policies [10] for DER integration can be implemented using hosting capacity analysis. In both cases, forward-looking hosting capacity estimation can inform the market operators and participants about possible tariff rates and upcoming changes. In addition, hosting capacity analysis aids local and wholesale energy markets by evaluating the feasibility of DER participation and flexible trading services [112]. 

![](images/2c34cbabd7cb24655fad999aae3223c249fd19381e4762f2f9df2d7661b73b70.jpg)



Fig. 11. Resilience improvement through hosting capacity estimation.


# 3.5 . Transmission-distribution coordination

This subsection explains how DER hosting capacity can be applied to the transmission-distribution coordination model. The current coordination model for transmission service operators (TSOs) and distribution system operators (DSOs) relies on three models: TSO-managed, DSOmanaged, and hybrid [113]. TSO-managed coordination lacks DSO awareness, downstream visibility, and requires high data transfer, while the DSO-managed model faces market fragmentation, transmission-level risks, and limited system-wide visibility. To comprehend a win-win situation, hybrid coordination models are gaining popularity that employ market, operational, and grid management strategies [114,115]. 

Several studies have focused on enhancing flexibility in TSO-DSO coordination, addressing operational and market challenges. [116] proposes a DER and energy storage coordination scheme that minimises over-parameterisation and dynamically adjusts to TSO preferences, while Jiang et al. [117] introduce a market-based flexibility clearing strategy for energy transactions. Wang et al. [118] evaluate EV flexibility for optimizing ancillary services. These strategies highlight the need for hosting capacity analysis to support the integration of flexibility in coordination. However, challenges related to data granularity and latency in hybrid coordination can be addressed using smart metering, edge computing, and federated learning [113]. All these 

![](images/508fd67ad15e87956e1f51e23e5350cb8c7b11a0dd2dd96e17c3be1b1065e808.jpg)



Fig. 12. Proposed hybrid TSO-DSO coordination using forecast-based DOEs.


methods require quantitative visibility into downstream distribution networks, which can serve as a foundational metric for optimizing TSO-DSO coordination. Hosting capacity or dynamic operating envelope can provide downstream visibility to the coordination models. These coordination models require specific features: selecting an appropriate scheme, estimating the flexibility region, and sufficient communication facilities. 

Currently, the Australian Energy Market Operator (AEMO) uses forecasted load and generation profiles for their dispatch. While distribution networks increasingly use DOEs to manage network integrity, these limits are rarely shared with AEMO in aggregated form. As a result, AEMO continues to rely on top-down forecasting and static distribution feeder models to schedule generation and maintain system security [119]. Lacking downstream detailed visibility, their forecasts often fail to account for load and generation, leading to unintended events such as minimum demand and maximum export [120]. This gap in downstream visibility forces AEMO to infer the behavior of millions of DERs, leading to unpredictable events, security risks, and less efficient market dispatch. As DOE analysis practices and popularity grow, the use of DOEs in these coordination models will streamline the process and reduce duplication in flexibility calculations for operational or coordination models. 

Fig. 12 shows a proposed TSO-DSO coordination process considering DOEs in both transmission and distribution systems. The proposed TSO-DSO coordination framework has major workflows, which are as follows-

1) TSO collects day-ahead forecasts of net load and aggregates DER output at each transmission connection point. 

2) Based on these forecasts and transmission security constraints, the TSO computes TSO DOEs, i.e., allowable active/reactive power ranges at each T–D boundary bus. 

3) Local forecasting of demand and DERs at the DSO site and development of distribution-level DOEs. 

4) Sharing the distribution-level DOEs, aggregating DOEs into the upstream transmission-level, and publishing/adjusting the feasible operating region through operating setpoints. 

5) The adjusted DOEs will be shared with the stakeholders involved in the energy markets. 

This approach ensures the active participation and transparency between transmission and distribution operators by sharing consistent DOE information upstream and downstream. It improves DER utilization by applying coordinated, forward-looking limits rather than relying on emergency curtailment. This coordination increases the reliability of market dispatch, strengthens stakeholders’ confidence by revealing available export headroom, and lays the groundwork for future decentralized flexibility markets. However, several practical challenges remain. Data sharing between transmission and distribution operators is still limited, and there is no unified or standardized DOE calculation methodology across operators. DER behavior is highly variable, and the absence of detailed network models and smart-meter visibility constrains accurate envelope calculation [73,121]. Additionally, operational coordination and market dispatch using DOEs are still evolving. 

# 4 . Future research directions

Although there has been substantial growth in hosting capacity analysis in the literature and industry projects, several challenges remain in DER-rich power systems. Sections 2.4 and 2.5 discuss challenges and underlying causes, which are relevant for future research directions. An important consideration for standardizing hosting capacity definition is still missing in the literature [26,34]. The improvement in methods and tools, addressing accuracy and complexity issues, is still ongoing. As the technological and operational methods often involve costly adjustments and technology inclusions, prioritizing planning-level solutions for hosting capacity improvements is vital to reduce future retrofits and protect stakeholder benefits [5]. This section presents only the specific, application-oriented problems that should be the focus of future research and are discussed. 

• Integrated Transmission–Distribution Hosting Capacity and Coordination: As the hosting capacity concept increased significantly on the distribution side, a unified T-D hosting capacity framework is important that jointly considers feeder-level constraints, bulk system stability, and interface limits. Current HC analysis practices treat transmission and distribution separately due to differences in voltage levels and visibility. However, high DER penetration requires coordinated modelling of net-demand variability, interface power exchanges, and DER flexibility. This integrated assessment can reveal hidden hosting potential and prevent conflicting operational decisions across network layers. Additionally, this coordination framework can be used for potential market dispatch. The key research questions that may be considered in future research are as follows-

1) How can distribution-level hosting capacity and granularity be used in transmission security-constrained hosting capacity assessment? 

2) What is the minimum visibility granularity required for TSOs to incorporate downstream hosting limits into operational decision-making? 

3) How can a feasible operating envelope be allocated at the transmission level for downstream distribution network operators? 

• HC-based Remuneration and Market Participation Models: Most HC assessments remain technical and do not address the stakeholder economic perspectives, especially for prosumers and aggregators. Future research should develop market participation frameworks involving HC constraints-based locational pricing, flexibility procurement, and market trends. This includes developing remuneration mechanisms for network support services, such as voltage support, congestion management, fast frequency response, and compliance with export curtailment. HC-aware markets could also allocate costs more fairly and reward prosumers who contribute to increased system hosting capability. The research questions that can be handled in future research are as follows-

1) How can prosumers be remunerated for providing network support services based on local HC constraints fairly and equitably? 

2) How can HC metrics be incorporated into market bids/dispatch/locational pricing mechanisms to reflect network stress? 

• Real-time HC Estimation/Dynamic Hosting Capacity: Dynamic HC requires probabilistic envelopes that adapt to forecasts, uncertainty and DER variability. Current HC methods in distribution address these issues; however, in transmission, current methods are static or scenario-based, which cannot capture rapid DER fluctuations and operational uncertainty. Future studies should focus on dynamic hosting capacity models that can update export/import limits in real time or near-real time using measurements, forecasts, state estimation, and adaptive control strategies. Research questions may include-

1) What forecasting accuracy or resolution is required for dynamic hosting capacity to remain reliable under rapid DER fluctuations? 

2) How can dynamic hosting capacity be synchronized across transmission and distribution, so that changes at one level do not offer new constraints at the other? 

3) How will the probabilistic scenarios be developed in transmission-level dynamic hosting capacity estimation? 

4) Which control strategies may provide the greatest marginal improvement in dynamic hosting capacity for transmission and distribution levels? 

• Cross-DER Interactions in Distribution Networks and Bulk Generation at Transmission Nodes: Future HC research should examine the interactive and compound effects of multi-DER environments, in which rooftop PV, EV charging, battery storage systems, and industrial customers (either generation or load) collectively shape DER hosting limits at the T–D interface. A particular problem is that the Duck Curve is frequent in Australia’s network, increasing network challenges and reducing hosting headroom for DERs at T-D networks. Therefore, understanding how combined DER behaviours modify the depth and timing of minimum demand, and how coordinated DER operation can smooth these effects, will be crucial for designing HC frameworks aiming for high-DER and low-demand conditions. 

• Hosting Capacity Under Network Resilience and Extreme Events: Usually, hosting capacity estimation and enhancement are targeted for normal operating conditions, which should incorporate resilience considerations associated with heatwaves, bushfires, storms, floods, and other natural hazards. Future work must consider HC analysis under stressed conditions, evaluate the role of DERs in resilience support, and explore HC-based metrics for islanded operation, recovery, and black-start capabilities. This also requires stochastic and stress-withstanding frameworks to determine DER hosting headroom while maintaining robustness under disruptive events. 

# 5 . Conclusion

This paper reviews state-of-the-art hosting capacity analysis studies from the last decade, focusing on transmission-distribution networks to aid researchers, network operators, and planners in future augmentation. Although previous reviews have emphasized methods, tools, and technologies, the practical applications of hosting capacity outcomes for network operators and planners have been absent. The several takeaways from this review are as follows: 

• This review identifies challenges in hosting capacity analysis, including complexity in network modeling, variability of DER and loads, selecting critical constraints and scenarios, and lack of standardized methods. 

• Existing methods are broadly categorized into deterministic, stochastic, optimization-based, and streamlined approaches, each with trade-offs between accuracy, data needs, and computational complexity. 

• Appropriate forecasting horizon and region-specific evaluation of DER and load profiles may improve accuracy and avoid under- or overestimation of hosting capacity. 

• This review identifies a lack of transmission-level hosting capacity studies addressing multi-DER and transient impacts, signaling the need for transmission-distribution coordination. Despite their complexity with time-domain simulations and scenario selection, customizable tools can be utilized to achieve the best outcomes. 

• Hosting capacity analysis requires a unified transmissiondistribution perspective, as emerging DER-driven challenges span across network layers. Coordinated constraints, shared visibility, and T-D aligned operational frameworks are essential for accurate HC estimation, reliable dispatch, and future decentralized flexibility markets. 

• Hosting capacity serves as a cross-functional tool with practical applications in planning upgrades, real-time operations, prosumer management, extreme event resilience, and transmissiondistribution coordination. 

Future research directions for advancing hosting capacity studies that extend to transmission networks, coupled with downstream customersited feeders, are also discussed in Section 4. By highlighting best practices and emerging trends, this review supports utilities, policymakers, and researchers in decision-making and optimizes grid planning and operations with large-scale DER integration. 

# CRediT authorship contribution statement

Ashish Kumar Karmaker: Writing – original draft, Visualization, Resources, Methodology, Formal analysis, Conceptualization. Yang Du: Writing – review & editing, Supervision, Conceptualization. Jiajia Yang: Writing – review & editing, Supervision. Mohan Jacob: Writing – review & editing, Supervision. 

# Declaration of competing interest

The authors declare that they have no known competing financial interests or personal relationships that could have appeared to influence the work reported in this paper. 

# Data availability

Data will be made available on request. 

# References



[1] Lee K, Zhao P, Bhattacharya A, Mallick BK, Xie F. An active learning-based approach for hosting capacity analysis in distribution systems. IEEE Trans Smart Grid 2023;15(1):617–26. 





[2] Pérez Martínez JA, et al. Hosting capacity in power systems considering seasonal and hourly capacity ratings for the transmission lines, under sufficiency criterion, [Master’s thesis], Universidad de Oviedo; 2024. 





[3] Dwyer S, Braslavsky J, Graham P, Havas L, Heslop S, Hossain J, Ibrahim I, Amin R, Khorasany M, Langham E, et al. Opportunity assessment: network visibility and optimising hosting capacity. RACE for 2030 Cooperative Research Centre, Tech. Rep., 2021. 





[4] Karmaker AK, Prakash K, Siddique MNI, Hossain MA, Pota H. Electric vehicle hosting capacity analysis: challenges and solutions. Renew Sustain Energy Rev 2024;189:113916. 





[5] Ismael SM, Aleem SHEA, Abdelaziz y A, Zobaa AF. State-of-the-art of hosting capacity in modern power systems with distributed generation. Renew. Energy 2019;130:1002–20. 





[6] Xi Z, Xiang Y, Huang Y, Yu B, Weng L, Tang C, Xu W, Liu J. Hosting capability assessment and enhancement of electric vehicles in electricity distribution networks. J Clean Prod 2023;398:136638. 





[7] Fachrizal R, Ramadhani UH, Munkhammar J, Widén J. Combined pv–ev hosting capacity assessment for a residential LV distribution grid with smart EV charging and PV curtailment. Sustain Energy Grids Netw 2021;26:100445. 





[8] Mousa HH, Mahmoud K, Lehtonen M. A comprehensive review on recent developments of hosting capacity estimation and optimization for active distribution networks. IEEE Access 2024;12:18545-93 





[9] Qamar N, Arshad A, Mahmoud K, Lehtonen M. Hosting capacity in distribution grids: a review of definitions, performance indices, determination methodologies, and enhancement techniques. Energy Sci Eng 2023;11(4):1536–59. 





[10] Rajabi A, Elphick S, David J, Pors A, Robinson D. Innovative approaches for assessing and enhancing the hosting capacity of pv-rich distribution networks: an Australian perspective. Renew Sustain Energy Rev 2022;161: 112365. 





[11] Duan N, Huang C, Sun C-C, Donde V. Parallel hosting capacity analysis for integrated transmission and distribution planning. In: 2021 IEEE power & energy society general Meeting (PESGM). IEEE; 2021. p. 1–5. 





[12] Karmaker AK, Prakash K, Sturmberg B, Behrens S, Pota H. Estimating electric vehicle hosting capacity in distribution networks: a scalable approach. In: 2023 IEEE International conference on energy technologies for future grids (ETFG). IEEE; 2023. p. 1–6. 





[13] Islam MT, Hossain MJ, Habib MA, Zamee MA. Adaptive hosting capacity forecasting in distribution networks with distributed energy resources. Energies 2025;18(2):263. 





[14] Lin Z, Liu C, Chen C. Influencing factors analysis of PV hosting capacity. In: 2024 7th International conference on power and energy applications (ICPEA). IEEE; 2024. p. 502–7. 





[15] Karmaker AK, Behrens S, Pota H. Sensitivity analysis for electric vehicle hosting capacity in distribution networks. In: 2023 IEEE Transportation electrification conference and expo, Asia-pacific (ITEC Asia-pacific). IEEE; 2023. p. 1–7. 





[16] Su L, Pan X, Sun X, Guo J, Anvari-Moghaddam A. Research on PV hosting capacity of distribution networks based on data-driven and nonlinear sensitivity functions. IEEE Trans Sustain Energy 2025;16(1):483–95. 





[17] Cicilio P, Cotilla-Sanchez E, Vaagensmith B, Gentle J. Transmission hosting capacity of distributed energy resources. IEEE Trans Sustain Energy 2020;12(2):794–801. 





[18] Fatima S, Püvi V, Lehtonen M, Pourakbari-Kasmaei M. A review of electric vehicle hosting capacity quantification and improvement techniques for distribution networks. IET Gener Transm Distrib 2024;18(6):1095–113. 





[19] Lamedica R, Geri A, Gatta FM, Sangiovanni S, Maccioni M, Ruvio A. Integrating electric vehicles in microgrids: overview on hosting capacity and new controls. IEEE Trans Ind Appl 2019;55(6):7338–46. 





[20] Islam MT, Hossain MJ. Artificial intelligence for hosting capacity analysis: a systematic literature review. Energies 2023;16(4):1864. 





[21] Zain ul Abideen M, Ellabban O, Al-Fagih L. A review of the tools and methods for distribution networks’ hosting capacity calculation. Energies 2020;13(11):2758. 





[22] Mulenga E, Bollen MHJ, Etherden N. A review of hosting capacity quantification methods for photovoltaics in low-voltage distribution grids. Int J Electr Power Energy Syst 2020;115:105445. 





[23] Fatima S, Püvi V, Lehtonen M. Review on the PV hosting capacity in distribution networks. Energies 2020;13(18):4756. 





[24] de Cillo Moro V, Bonadia RS, Trindade FCL. A review of methods for assessing DER hosting capacity of power distribution systems. IEEE Latin America Trans 2022;20(10):2275–87. 





[25] Umoh V, Davidson I, Adebiyi A, Ekpe U. Methods and tools for PV and EV hosting capacity determination in low voltage distribution networks—a review. Energies 2023;16(8):3609. 





[26] Zenhom ZM, Aleem SHEA, Zobaa AF, Boghdady TA. A comprehensive review of renewables and electric vehicles hosting capacity in active distribution networks. IEEE Access 2024;12:3672–99. 





[27] Moro VC, Trindade FCL. A review on techniques to increase hosting capacity of distribution systems to ders. In: 2021 workshop on communication networks and power systems (WCNPS). IEEE; 2021. p. 1–6. 





[28] Gong S, Kok K, Cobben S. Hosting capacity region computation in transmission networks: accuracy and complexity. In: 2024 International conference on smart energy systems and technologies (SEST). IEEE; 2024. p. 1–6. 





[29] Kritikou E, Paspatis A, Hatziargyriou N, Karapidakis E. Considerations of the limitations of RES hosting capacity at the transmission system level. In: 2023 International conference on future energy solutions (FES). IEEE; 2023. p. 1–5. 





[30] Widiputra V, Kong J, Yang Y, Jung J, Broadwater R. Maximizing distributed energy resource hosting capacity of power system in South Korea using integrated feeder, distribution, and transmission system. Energies 2020;13(13):3367. 





[31] Electric Power Research Institute. Impact factors, methods, and considerations for calculating and applying hosting capacity. 2022, https://www.epri.com/research/ products/000000003002011009 [accessed: 15 December 2024]. 





[32] Prodan R, Ostermann S. A survey and taxonomy of infrastructure as a service and web hosting cloud providers. In: 2009 10th IEEE/ACM International conference on grid computing. IEEE; 2009. p. 17–25. 





[33] Bollen M, de Oliveira TT, Etherden N, Bhattacharyya S, Bahramirad S. 20 years of hosting capacity studies, 2004–2024. In: CIRED 2024 Vienna workshop, vol. 2024. IET; 2024. p. 217–20. 





[34] Benzerga A, Bahmanyar A, Derval G, Ernst D. A unified definition of hosting capacity, applications and review. IEEE Access 2024;13:7819–36. 





[35] Wu J, Yuan J, Weng Y, Ayyanar R. Spatial-temporal deep learning for hosting capacity analysis in distribution grids. IEEE Trans Smart Grid 2022;14(1):354–64. 





[36] Qammar N, Arshad A, Miller RJ, Mahmoud K, Lehtonen M. Machine learning based hosting capacity determination methodology for low voltage distribution networks. IET Gener Transm Distrib 2024;18(5):911–20. 





[37] Then J, Agalgaonkar AP, Muttaqi KMM. Hosting capacity of an Australian lowvoltage distribution network for electric vehicle adoption. IEEE Trans Ind Appl 2023;60(2):2601–10 





[38] Koirala A, Van Acker T, D’hulst R, Van Hertem D. Hosting capacity of photovoltaic systems in low voltage distribution systems: a benchmark of deterministic and stochastic approaches. Renew Sustain Energy Rev 2022;155:111899. 





[39] Qammar N, Arshad A, Miller RJ, Mahmoud K, Lehtonen M. Probabilistic hosting capacity assessment towards efficient pv-rich low-voltage distribution networks. Electr Power Syst Res 2024;226:109940. 





[40] Da Silva AML, De Castro AM. Risk assessment in probabilistic load flow via monte carlo simulation and cross-entropy method. IEEE Trans Power Syst 2018;34(2):1193–202. 





[41] Liang Q, Zhang C, Zhu J. Robust and risk-averse hosting capacity maximization for an unbalanced distribution network with volt/var control. CSEE J Power Energy Syst 2025:1–11. 





[42] Chihota MJ, Bekker B, Gaunt T. A stochastic analytic-probabilistic approach to distributed generation hosting capacity evaluation of active feeders. Int J Electr Power Energy Syst 2022;136:107598. 





[43] Wang Y, Ye Y, Yang B, Chongfuangprinya P. Electric vehicle stochastic hosting capacity assessment and analysis for distribution system. In: 2024 IEEE power & Energy society general meeting (PESGM). IEEE; 2024. p. 1–5. 





[44] Alturki M, Khodaei A, Paaso A, Bahramirad S. Optimization-based distribution grid hosting capacity calculations. Appl Energy 2018;219:350–60. 





[45] Cho Y, Lee E, Baek K, Kim J. Stochastic optimization-based hosting capacity estimation with volatile net load deviation in distribution grids. Appl Energy 2023;341:121075. 





[46] Rylander M, Smith J, Sunderman W. Streamlined method for determining distribution system hosting capacity. In: 2015 IEEE Rural electric power conference. IEEE; 2015. p. 3–9. 





[47] Abideen MZU, Ellabban O, Ahmad F, Al-Fagih L. An enhanced approach for solar PV hosting capacity analysis in distribution networks. IEEE Access 2022;10:120563–77. 





[48] Liang J, Tang W. Scenario reduction for stochastic day-ahead scheduling: a mixed autoencoder based time-series clustering approach. IEEE Trans Smart Grid 2020;12(3):2652–62. 





[49] Cicilio P, Gentle JP, Cotilla-Sanchez E. Transient voltage stability effects on hosting capacity of behind-the-meter devices. In: 2020 IEEE power & energy society general meeting (PESGM). IEEE; 2020. p. 1–5. 





[50] Alexander D, Bataduvaarachchi N, Manoharan A, Visvakumar A, Tamimi A. DER impacts and equity considerations for transmission assets in a multi area network. In: 2024 IEEE Green technologies conference (Greentech). IEEE; 2024. p. 168–72. 





[51] Gui Y, Jiang S, Bai L, Xue Y, Wang H, Reidt J, Ojetola ST, Schoenwald DA. Review of challenges and research opportunities for control of transmission grids. IEEE Access 2024;12:94543–69. 





[52] Smith EJ, Robinson DA, Elphick S. DER control and management strategies for distribution networks: a review of current practices and future directions. Energies 2024;17(11):2636. 





[53] Li Y, He L, Liu F, Li C, Cao Y, Shahidehpour M. Flexible voltage control strategy considering distributed energy storages for DC distribution network. IEEE Trans Smart Grid 2017;10(1):163–72. 





[54] Mahmud N, Zahedi A. Review of control strategies for voltage regulation of the smart distribution network with high penetration of renewable distributed generation. Renew Sustain Energy Rev 2016;64:582–95. 





[55] Soelistijanto B, Howarth MP. Transfer reliability and congestion control strategies in opportunistic networks: a survey. IEEE Commun Surv Tutorials 2013;16(1):538–55. 





[56] Hassan SJU, Mehdi A, Song J-S, Shin G-S, Alamgir S, Kim H-Y, Kim C-H. An efficient modelling and hosting capacity analysis of a distribution system integrating pvs supported by the v2g technology. Electr Power Syst Res 2024;236:110959. 





[57] Le LH, Le NK. A thorough comparison of optimization-based and stochastic methods for determining hosting capacity of low voltage distribution network. Electr Eng 2024;106(1):385–406. 





[58] Gupta R, Sossan F, Paolone M. Countrywide PV hosting capacity and energy storage requirements for distribution networks: the case of Switzerland. Appl Energy 2021;281:116010. 





[59] Mulenga E, Bollen MHJ, Etherden N. Solar PV stochastic hosting capacity in distribution networks considering aleatory and epistemic uncertainties. Int J Electr Power Energy Syst 2021;130:106928. 





[60] Carlini EM, Zagnoni A, De Cesare A, Giordano C, Zollo A, Del Rio L, De Bellis L. Transmission hosting capacity for connections planning in renewables high penetration areas. In: 2024 AEIT international annual conference (AEIT). IEEE; 2024. p. 1–6. 





[61] Santos IN, Ćuk V, Almeida PM, Bollen MHJ, Ribeiro PF. Considerations on hosting capacity for harmonic distortions on transmission and distribution systems. Electr Power Syst Res 2015;119:199–206. 





[62] Mahani K, Farzan F, Masiello R. Deployment of virtual power plants for electrification enablement: increasing hosting capacity to support electrification. IEEE Electrific Mag 2025;13(1):84–9. 





[63] Shabbir N, Kütt L, Astapov V, Daniel K, Jawad M, Husev O, Rosin A, Martins J. Enhancing PV hosting capacity and mitigating congestion in distribution networks with deep learning based PV forecasting and battery management. Appl Energy 2024;372:123770. 





[64] Yamamoto K, Moriyama R, Yamaguchi D, Kawachi Y, Kano N, Ichinomiya H, Hanakago H. Study on hosting capacity criteria other than thermal capacity in distribution network using long-term and geospatial load forecast. In: IET conference proceedings CP876, vol. 2024. IET; 2024. p. 523–6, no. (5). 





[65] Ahmed A, Khalid M. A review on the selected applications of forecasting models in renewable power systems. Renew Sustain Energy Rev 2019;100:9–21. 





[66] Knipe RA, Van Staden y C, Chihota MJ. Key elements in stochastic hosting capacity assessment frameworks: a review. In: 2025 33rd Southern African Universities power engineering conference (SAUPEC). IEEE; 2025. p. 1–6. 





[67] Gandhi O, Zhang W, Kumar DS, Rodríguez-Gallegos CD, Yagli GM, Yang D, Reindl T, Srinivasan D. The value of solar forecasts and the cost of their errors: a review. Renew Sustain Energy Rev 2024;189:113915. 





[68] Wen H, Du Y, Chen X, Lim EG, Wen H, Yan K. A regional solar forecasting approach using generative adversarial networks with solar irradiance maps. Renew Energy 2023;216:119043. 





[69] Ahmed R, Sreeram V, Mishra Y, Arif MD. A review and evaluation of the stateof-the-art in PV solar power forecasting: techniques and optimization. Renewable Sustain Energy Rev 2020;124:109792. 





[70] Ahmad N, Ghadi Y, Adnan M, Ali M. Load forecasting techniques for power system: research challenges and survey. IEEE Access 2022;10:71054–90. 





[71] Baur L, Ditschuneit K, Schambach M, Kaymakci C, Wollmann T, Sauer A. Explainability and interpretability in electric load forecasting using machine learning techniques–a review. Energy and AI 2024:100358. 





[72] Lindberg KB, Seljom P, Madsen H, Fischer D, Korpås M. Long-term electricity load forecasting: current and future trends. Utilities Policy 2019;58:102–19. 





[73] Karmaker AK, Behrens S, Sturmberg B, Pota H. Managing prosumer exports in distribution networks through participatory export limits. In: IET conference proceedings CP876, vol. 2024. IET; 2024. p. 1148–51, no. (5). 





[74] Blackhall L. On the calculation and use of dynamic operating envelopes, Australian National University Canberra ACT, 2020. 





[75] Petrou K, Liu MZ, Procopiou AT, Ochoa LF, Theunissen J, Harding J. Managing residential prosumers using operating envelopes: an Australian case study. In: Proceedings of the CIRED workshop, Berlin, Germany; 2020. p. 22–3. 





[76] Petrou K, Procopiou AT, Gutierrez-Lagos L, Liu M-Z, Ochoa LF, Langstaff T, Theunissen JM. Ensuring distribution network integrity using dynamic operating limits for prosumers. IEEE Trans Smart Grid 2021;12(5):3877–88. 





[77] Zhang J, Li J. Data-driven transient stability evaluation of electric distribution networks dominated by EV supercharging stations. IEEE Trans Smart Grid 2023;15(2):1939-50 





[78] Asghari P, Zakariazadeh A, Siano P. Selecting and prioritizing the electricity customers for participating in demand response programs. IET Gener Transm Distrib 2022;16(10):2086–96. 





[79] Mahairi MG, Mohamed B, Domínguez X, Miranda A, Arboleya P. Holistic framework for real-world management of hosting capacity in low-voltage distribution networks. Sustain Energy Grids Netw 2025:102026. 





[80] Hossan MS, Chowdhury B. Integrated CVR and demand response framework for advanced distribution management systems. IEEE Trans Sustain Energy 2019;11(1):534–44. 





[81] Hasheminasab S, Alzayed M, Chaoui H. A review of control techniques for inverterbased distributed energy resources applications. Energies 2024;17(12):2940. 





[82] Khan MW, Li G, Wang K, Numan M, Xiong L, Khan MA. Optimal control and communication strategies in multi-energy generation grid. IEEE Commun Surv Tutorials 2023;25(4):2599–653. 





[83] Suprême H, de Montigny M, Dione MM, Ramos-Leaños O, Compas N. A quasistatic time-series approach to assess the impact of high distributed energy resources penetration on transmission system expansion planning. Electr Power Syst Res 2024;235:110635. 





[84] Rizvi SMH, Srivastava AK. Integrated t&d voltage stability assessment considering impact of ders and distribution network topology. IEEE Access 2023;11:14702–14. 





[85] Alizadeh M, Wang X, Chen L, Nassif A, Mitra B, Feng S, Cheng Y, de Melo Vieira JC, Badizi EM. Sustained oscillations in modern AC distribution systems with high DER infiltration. IEEE Trans Power Syst 2024;40(1):244–55. 





[86] Thakar S. Detailed modeling and simulation of distribution systems using sub-transmission-distribution co-simulation, [Ph.D. dissertation], Arizona State University; 2023. 





[87] Wang S, Chen S, Ge L, Wu L. Distributed generation hosting capacity evaluation for distribution systems considering the robust optimal operation of oltc and SVC. IEEE Trans on Sustainable Energy 2016;7(3):1111–23. 





[88] Diao H, Li P, Tu C, Che L. Optimal co-planning of multi-port soft open points and energy storage systems for improving hosting capacity and operation efficiency in distribution networks. IEEE Trans Power Deliv 2024;40(1):459–71. 





[89] Zhang S, Fang Y, Zhang H, Cheng H, Wang X. Maximum hosting capacity of photovoltaic generation in sop-based power distribution network integrated with electric vehicles. IEEE Trans Ind Inform 2022;18(11):8213–24. 





[90] Aydin MS. Strategies for increasing hosting capacity in pv-rich LV feeders via radiality-imposed reconfiguration. Sustain Energy Grids Netw 2024;38:101288. 





[91] Mahmoodi M, Attarha A, Ra SMN, Scott P, Blackhall L. Adjustable robust approach to increase DG hosting capacity in active distribution systems. Electr Power Syst Res 2022;211:108347. 





[92] Home-Ortiz JM, Macedo LH, Vargas R, Romero R, Mantovani JRS, Catalao JPS. Increasing RES hosting capacity in distribution networks through closed-loop reconfiguration and volt/var control. IEEE Trans Ind Appl 2022;58(4):4424–35. 





[93] Jaramillo-Leon B, Zambrano-Asanza S, Franco JF, Soares J, Leite JB. Allocation and smart inverter setting of ground-mounted photovoltaic power plants for the maximization of hosting capacity in distribution networks. Renew Energy 2024;223:119968. 





[94] Taheri SI, Salles MBC, Nassif AB. Distributed energy resource placement considering hosting capacity by combining teaching–learning-based and honey-bee-mating optimisation algorithms. Appl Soft Comput 2021;113:107953. 





[95] Poulios V, Vrettos E, Kienzle F, Kaffe E, Luternauer H, Andersson G. Optimal placement and sizing of battery storage to increase the PV hosting capacity of low voltage grids. In: International ETG congress 2015; die energiewende-Blueprints for the New Energy Age. VDE; 2015. p. 1–8. 





[96] Xu X, Xu Z, Lyu X, Li J. Optimal SVC placement for maximizing photovoltaic hosting capacity in distribution network. IFAC-PapersOnLine 2018;51(28):356–61. 





[97] Kumar BV, Farhan MAA. Optimal simultaneous allocation of electric vehicle charging stations and capacitors in radial distribution network considering reliability. J Mod Power Syst Clean Energy 2024;12(5):1584–95. 





[98] Rahman QA, Chowdhury AH, Shah R. A heuristic technique for EV hosting capacity enhancement in power distribution network. In: 2023 33rd Australasian Universities power engineering conference (AUPEC). IEEE; 2023. p. 1–6. 





[99] Antić T, Geth F, Capuder T. The importance of technical distribution network limits in dynamic operating envelopes. In: 2023 IEEE Belgrade powertech. IEEE; 2023. p. 1–6. 





[100] Yi Y, Verbič G. Fair operating envelopes under uncertainty using chance constrained optimal power flow. Electr Power Syst Res 2022;213:108465. 





[101] Gerdroodbari YZ, Khorasany M, Razzaghi R. Dynamic pq operating envelopes for prosumers in distribution networks. Appl Energy 2022;325:119757. 





[102] Liu MZ, Ochoa LF, Wong PKC, Theunissen J. Using opf-based operating envelopes to facilitate residential DER services. IEEE Trans Smart Grid 2022;13(6):4494–504. 





[103] Alam MR, Nguyen PTH, Naranpanawe L, Saha TK, Lankeshwara G. Allocation of dynamic operating envelopes in distribution networks: technical and equitable perspectives. IEEE Trans Sustain Energy 2023;15(1):173–86. 





[104] Gerdroodbari YZ, Khorasany M, Razzaghi R, Heidari R. Management of prosumers using dynamic export limits and shared community energy storage. Appl Energy 2024;355:122222. 





[105] Attarha A, Ra SMN, Mahmoodi M, Iria J, Scott P. Shaped operating envelopes: distribution network capacity allocation for market services. Electr Power Syst Res 2024;234:110639. 





[106] Perera ATD, Hong T. Vulnerability and resilience of urban energy ecosystems to extreme climate events: a systematic review and perspectives. Renew Sustain Energy Rev 2023;173:113038. 





[107] Javadi MS. Unlocking responsive flexibility within local energy communities in the presence of grid-scale batteries. Sustain Cities Soc 2024;114:105697. 





[108] Kamruzzaman MD, Zhang X, Abdelmalak M, Benidris M, Shi D. A method to evaluate the maximum hosting capacity of power systems to electric vehicles. In: 2020 International conference on probabilistic methods applied to power systems (PMAPS). IEEE; 2020. p. 1–6. 





[109] Wu C, Yu H, Zhao J, Li P, Xu J, Wang C. Edge computing-based optimal dispatching of charging loads considering dynamic hosting capacity. IET Renew Power Gener 2024;18(15):2956–66. 





[110] Gorrasi C, Bruninx K, Delarue E. Comparison of market designs ensuring network integrity in low voltage distribution systems with high DER penetration. Appl Energy 2024;372:123804. 





[111] Rana MJ, Zaman F, Ray T, Sarker R. EV hosting capacity enhancement in a community microgrid through dynamic price optimization-based demand response. IEEE Trans on Cybernetics 2022;53(12):7431–42. 





[112] Ziras C, Zepter JM, Pechrak S, Tsaousoglou G. Designing a local flexibility market for buying back capacity from electricity consumers connected to the distribution network. Utilities Policy 2025;93:101889. 





[113] Givisiez AG, Petrou K, Ochoa LF. A review on tso-Dso coordination models and solution techniques. Electr Power Syst Res 2020;189:106659. 





[114] Movahednia M, Mahroo R, Kargarian A. Transmission-distribution coordination for enhancing grid resiliency against flood hazards. IEEE Trans Power Syst 2023;39(3):5272–82. 





[115] Guo M, Gao H, Xu X, Hu W, Chen Z, Liu Z, Liu J. Distributed distributionally robust scheduling for coordinated transmission and distribution systems considering decision-dependent uncertainties. IEEE Trans Power Syst 2025:1–12. 





[116] Gu C, Wang J, Wu L. Distributed energy resource and energy storage investment for enhancing flexibility under a Tso-Dso coordination framework. IEEE Trans Autom Sci Eng 2023;21(3):2961–73. 





[117] Jiang T, Wu C, Zhang R, Li X, Chen H, Li G. Flexibility clearing in joint energy and flexibility markets considering tso-Dso coordination. IEEE Trans Smart Grid 2022;14(2):1376–87. 





[118] Wang L, Kwon J, Schulz N, Zhou Z. Evaluation of aggregated EV flexibility with tso-Dso coordination. IEEE Trans on Sustainable Energy 2022;13(4): 2304–15. 





[119] Australian Energy Market Operator. Supporting secure operation with high levels of distributed resources: a report for the NEM. Australian Energy Market Operator (AEMO), Technical Report, 2024. [Online]. Available: https://www.aemo.com.au/-/media/files/initiatives/der/managing-minimumsystem-load/supporting-secure-operation-with-high-levels-of-distributedresources-q4-2024.pdf [accessed on 5 December 2025]. 





[120] Queensland P. 2025 transmission annual planning report. Powerlink Queensland, Technical Report, 2025. [Online]. Available: https://www.powerlink.com.au/ sites/default/files/2025-12/Transmission [accessed on 5 December 2025]. 





[121] The Australian Renewable Energy Agency. Review of dynamic operating envelope adoption by dnsps. 2022, https://arena.gov.au/knowledge-bank/review-ofdynamic-operating-envelope-adoption-by-dnsps/ [accessed: 15 February 2025]. 

