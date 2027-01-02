# 00-open-feedstock-grand-challenges

Task d135d2b6-c17b-400f-b627-3f947a98e372 (job-futurehouse-paperqa3-high), status success, created 2026-10-06T15:59:12.293936Z

## Query

Task: identify the set of long-standing, still-open grand challenges in the synthesis and processing of structural metals (and secondarily ceramics), with emphasis on the feedstock side (powder, droplets, wire, molecular or reactive precursors) of additive manufacturing and powder metallurgy. The program manager asked for an overarching, long-standing challenge where risk is justified, not incremental process improvement. For each challenge give: (a) a one-sentence statement; (b) when it was first recognized and the landmark attempts with years, groups and DOIs, so its age is clear; (c) the fundamental barrier that has kept it open (thermodynamic, kinetic, transport, interfacial, or a measurement gap), as distinct from cost; (d) what is settled and what is contested; (e) what a solution would unlock, including Army and DoD relevance (lightweight vehicle and armor structures, high-temperature lightweight alloys, expeditionary manufacturing from scrap, hypersonics and propulsion); (f) why the feedstock stage is or is not the right lever; (g) one risky but fundamental three-year research question and a nine-month labor-only first study with this lab's actual equipment; (h) the decisive measurement. Consider at least: unprintable alloy classes and a general theory of printability; dispersing nanoparticles and oxides in metals through the liquid; high-temperature aluminum; retaining rapidly solidified metastable structures through consolidation; particle and solidification-front interactions; oxide films and interstitials in reactive-metal powders; reactive synthesis and reactive sintering of metals and in-situ composites; impurity-tolerant alloys and scrap-derived feedstock; the composition-space bottleneck for additive manufacturing alloy discovery; fine and cohesive powders; dense non-oxide ceramic feedstock; ambient-pressure routes to phases that normally need extreme pressure (for example high-nitrogen steels); and any other challenge that experts describe as long-standing. Then rank the challenges twice: by importance to the field, and by fit to ARL-BAA-0013 and this lab (including the induction-only temperature limit). Say which ideas program managers have probably seen too often and which are under-explored. Finish with the 25 most important papers to read in full, with DOIs. Prefer primary literature and reviews by leading groups, and mark inference explicitly. Program links: https://arl.devcom.army.mil/collaborate-with-us/opportunity/arl-baa/ and https://cftste.experience.crmforce.mil/arlext/s/arl-opportunities (topic ARL-BAA-0013). The lab's current research thrusts: autonomous alloy discovery through additive manufacturing starting with aluminum alloys made on the ultrasonic atomizer; cost-aware Bayesian optimization over function networks that mirror the processing chain (thermodynamic calculation, atomize, print, test); cloud-accessible experiment hardware with camera monitoring; low-cost self-driving lab designs; grain boundary structure-property inference. More on the PI: the physics degree included condensed-matter work on carbon nanotube and graphene electrodes and a NASA Langley internship in Raman and FTIR spectroscopy; the MS included building a semi-automated 2500 C ultra-high-purity induction furnace; the PhD (University of Utah, 2023) covered Bayesian optimization, generative models for crystal structures and an industry contract with Fehrmann Materials on microstructure informatics and strength-ductility models for additively manufactured aluminum alloys; at the Acceleration Consortium (University of Toronto, 2023 to 2025) he built a self-driving lab from scratch, wrote the Honegumi Bayesian optimization script generator and many automation hardware interfaces, and consulted on Meta's Ax. Context. This is for white papers to the US Army Research Office program Synthesis and Processing of Materials (topic ARL-BAA-0013 of DEVCOM ARL BAA W911NF-23-S-0001, program manager Jacob Marx), which funds 6.1 basic research on structural metals, ceramics and composites. Thrust 1, Elucidation of Phase Transformations: kinetics, new means of encouraging or impairing transformations, routes to phases previously accessible only via extreme pressures or temperatures. Thrust 2, Advanced Methods for Structural Materials Processing: new means and forces (ultrasonic arrangement, plasma manipulation and interactions, biological and novel molecular precursors, electromagnetic field interactions) or further exploring the underlying mechanisms of existing advanced manufacturing methods. In a one-on-one conversation on 6 Oct 2026 the program manager said that external-field control of the laser powder bed fusion melt pool sounds like incremental improvement; that a much bigger hurdle sits on the feedstock side ("maybe there's a material we can't currently print, how do we make it printable? ... could we do that for a range of compositions?"); that he is interested in reactive sintering type processes, especially for metals; and asked "what's an overarching, long-standing challenge we have ... that we could overcome? Because I think that's where you can introduce some risk." He wants fundamental science anchored to such a challenge, and sees self-driving labs only as the tool that enables the materials science, never as the topic. The proposing lab (Sterling Baird, assistant professor of mechanical engineering at Brigham Young University; applied physics BS, mechanical engineering MS in hardware prototyping and grain boundary structure-property science, materials science PhD in AI for materials including microstructure informatics of additively manufactured aluminum alloys for an industry partner; builds self-driving labs) controls: an AMAZEMET rePowder ultrasonic atomizer with the induction melting module only (crucible melting up to about 1300 C, so aluminum, magnesium, copper and other lower-melting alloys; no plasma or arc module, so no steels, titanium, nickel superalloys or refractory metals for now; roughly 100 g batches under argon or helium; the melt flows onto a sonotrode plate vibrating at tens of kHz and breaks into droplets that solidify in flight, with droplet size set mostly by frequency), an Opentrons OT-2 liquid handler, cameras and computer vision, a six-axis robot arm, and Bayesian optimization software. Laser powder bed fusion is available through a partner. Characterization: SEM, EBSD, XRD, mechanical testing. The first award would be a nine-month, $60k, labor-only STIR grant with no capital equipment; a follow-on would be a three-year single-investigator or Early Career award. 


## Answer


# Grand Challenges in Feedstock Synthesis and Processing for Structural Metals Additive Manufacturing: A Strategic Analysis for ARL-BAA-0013

## 1. Overview

This document identifies twelve long-standing, still-open grand challenges in the synthesis and processing of structural metals (and secondarily ceramics), with emphasis on the feedstock side of additive manufacturing (AM) and powder metallurgy (PM). Each challenge is analyzed according to its history, fundamental barriers, state of knowledge, defense relevance, and fit to the proposing laboratory's capabilities. The analysis is anchored to the explicit guidance from the ARL-BAA-0013 program manager: the work should address an overarching, long-standing challenge where risk is justified, not incremental process improvement; the feedstock side is where the biggest hurdles sit; and self-driving labs are only the tool, never the topic.

## 2. The Twelve Grand Challenges

The following table summarizes the challenges, their rankings by importance to the field and by fit to ARL-BAA-0013 and the proposing laboratory (BYU, Baird lab with AMAZEMET ultrasonic atomizer, induction melting to ~1300°C, Bayesian optimization software, SEM/EBSD/XRD characterization).

| Challenge # & Name | One-Sentence Statement | Age & First Recognition | Fundamental Barrier | Settled vs. Contested | Solution Unlocks (Army/DoD) | Why Feedstock Lever? | Field Rank | Lab & BAA Fit Rank |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Unprintable Alloys & General Printability Theory** | Developing a universal, physics-based framework to predict and control hot cracking and defects across arbitrary alloy compositions during additive manufacturing. | Recognized ~2016 (Mukherjee, DebRoy) (mukherjee2016printabilityofalloys pages 1-2, sheikh2025highthroughputalloyand pages 1-3). | **Thermodynamic / Kinetic**: Rapid solidification thermal gradients, broad solidification ranges, and phase formation timing. | **Settled**: Classical welding criteria fail for AM. **Contested**: Whether a true universal scaling law exists versus purely empirical machine-learning maps. | Readily printable high-strength airframes (e.g., 7xxx Al) and armor without costly trial-and-error alloy design. | **Yes**: Feedstock chemistry dictates the solidification range and inherent hot-cracking susceptibility. | 2 | 8 |
| **2. Nanoparticle & Oxide Dispersion in Liquid Metals** | Achieving homogeneous, agglomeration-free dispersion of nanoscale ceramic particles within a metallic melt pool to induce profound grain refinement. | Longstanding in ODS; AM focus ~2018-2021 (Yang, Gökce) (yang2021nanoparticletracingduring pages 1-2, michi2022towardshightemperatureapplications pages 14-16). | **Interfacial / Transport**: Van der Waals attraction, high surface energy, and complex Marangoni convection. | **Settled**: Nanoparticles drastically increase strength. **Contested**: How to reliably prevent agglomeration and segregation during the melt's short liquid lifetime. | Ultra-high-temperature ODS alloys for hypersonics and propulsion components. | **Yes**: Decorating/functionalizing powder feedstock with nanoparticles circumvents handling agglomeration before melting. | 3 | 10 |
| **3. High-Temperature Aluminum** | Designing lightweight aluminum alloys with high volume fractions of thermally stable, coarsening-resistant intermetallics (e.g., L12 phases) up to 400°C. | RS alloys 1980s (Adam, Perepezko); AM focus ~2017-2022 (Michi, Taheri-Mousavi) (michi2022towardshightemperatureapplications pages 3-4, taheri‐mousavi2026additivelymanufacturablehigh‐strength pages 25-28). | **Thermodynamic / Kinetic**: Overcoming solute trapping limits and controlling rapid precipitate coarsening at elevated temperatures. | **Settled**: AM cooling rates enable extreme supersaturation. **Contested**: Balancing printability (avoiding cracks) with maximizing ternary phase stability. | Lightweight vehicle and aerospace structures replacing heavier titanium or steel components. | **Yes**: Atomizing custom compositions (Al-Ce, Al-Er-Zr) is the only way to synthesize these highly alloyed, non-equilibrium precursors. | 4 | 1 |
| **4. Retaining Metastable Structures** | Preserving highly non-equilibrium phases or metallic glasses formed during rapid atomization through the subsequent thermal cycles of consolidation. | 1980s (Mehrabian, Levi); modern AM context ~2020s. | **Kinetic**: Thermal activation during layer-by-layer remelting or solid-state sintering drives the system toward equilibrium. | **Settled**: Atomization creates powerful metastable states. **Contested**: How to strictly control the intrinsic AM heat treatment to freeze rather than destroy these states. | Access to unprecedented strength-to-weight ratios and functional properties from extended solid solutions. | **Yes**: But only partially; the feedstock provides the initial metastability, but the consolidation thermal history must be co-designed. | 7 | 6 |
| **5. Particle-Solidification Front Interactions** | Predicting and controlling whether an advancing solidification front will push or engulf secondary particles/droplets in the melt. | 1960s (Uhlmann, Chernov); 1988 (Stefanescu); dynamic models 2016-2025 (Meijer) (meijer2025frozencheerioseffect pages 18-19, schaffer2009l2dropletinteraction pages 1-2). | **Interfacial / Kinetic**: Disjoining pressure, critical engulfment velocity (Vcrit), and thermal conductivity mismatch. | **Settled**: A critical velocity dictates the pushing-to-engulfment transition. **Contested**: The exact physics at nanoscale sizes under extreme AM thermal gradients. | Engineered in-situ metal-matrix composites and tailored grain refinement without macrosegregation. | **Moderate**: Feedstock controls particle size and surface energy, but the process controls the critical front velocity. | 6 | 9 |
| **6. Oxide Films in Reactive-Metal Powders** | Disrupting or managing tenacious native oxide layers and interstitial contaminants on reactive metal powders (Al, Mg, Ti) that inhibit metallurgical bonding. | 1990s-2001 (Anderson) (anderson2001determiningtherole pages 1-2); AM specific 2016-2018 (Hryha) (hryha2018surfaceoxidestate pages 1-2). | **Interfacial / Thermodynamic**: High thermodynamic affinity for oxygen and moisture chemisorption. | **Settled**: Oxides degrade ductility and cause lack-of-fusion defects. **Contested**: Whether oxides can be beneficially incorporated as dispersoids or must be entirely eliminated. | Reliable, defect-free 3D printing of high-strength Al and Mg alloys without severe fatigue or ductility knock-downs. | **High**: Powder surface chemistry and the atomization environment completely dictate the oxide film thickness and hydration. | 5 | 2 |
| **7. Reactive Sintering & Synthesis of Metals** | Harnessing highly exothermic chemical reactions between elemental powders to synthesize and consolidate intermetallics and in-situ composites. | Late 1960s/1975 (Merzhanov, Borovinskaya) (yang2019mechanismofselfpropagating pages 1-2, yang2019mechanismofselfpropagating pages 9-9). | **Transport / Thermodynamic**: Managing violent heat release, thermal conductivity of the powder bed, and transient liquid phases. | **Settled**: SHS drastically reduces energy consumption. **Contested**: Achieving full density and phase purity without external pressure or unwanted secondary phases. | Low-energy, field-expedient manufacturing of refractory intermetallics and advanced cermets. | **Absolute**: The reaction depends entirely on the intimately mixed chemistry, particle size, and thermal mass of the feedstock. | 8 | 3 |
| **8. Impurity-Tolerant Alloys & Scrap Feedstock** | Designing alloys and processes that can tolerate wide, unpredictable variations in composition and tramp elements derived from recycled scrap metals. | Circular economy focus ~2010s; foundry context 2024-2026 (Pereira, Yakubov) (yakubov2024recycledaluminiumfeedstock pages 6-7, pereira2026scrapselectionand pages 14-17). | **Thermodynamic**: Formation of brittle intermetallics and unpredictable phase equilibria due to unremovable residuals. | **Settled**: Scrap introduces unremovable tramp elements (e.g., Fe in Al). **Contested**: Whether to tightly sort scrap or design "sponge" alloys that safely absorb impurities. | Expeditionary manufacturing and point-of-need repair directly from battlefield scrap, creating a circular defense supply chain. | **Absolute**: The feedstock is the source of the variation, requiring robust composition windows engineered into the alloy. | 1 | 7 |
| **9. Composition-Space Bottleneck** | Rapidly exploring the astronomically large multi-component alloy design space to autonomously discover novel, high-performance materials. | 2014-2020s AI/Materials Genome Initiative era. | **Measurement / Kinetic**: Traditional synthesis and testing of thousands of alloys takes decades. | **Settled**: AI and Bayesian Optimization dramatically accelerate search. **Contested**: How to scale automated synthesis hardware to keep pace with algorithmic predictions. | Autonomous, on-demand alloy discovery tailored to specific, urgent military mission requirements. | **High**: Autonomous atomizers (like ultrasonic setups) enable high-throughput, on-the-fly feedstock generation to feed the closed loop. | 9 | 5 |
| **10. Fine, Cohesive Powders** | Managing the severe agglomeration and poor flowability of fine (<20 micron) powders to enable high-resolution, dense powder beds. | Longstanding PM issue; AM focus ~2016-2021 (Astarita, Balbaa) (balbaa2021roleofpowder pages 4-8, astarita2026powderspreadingand pages 12-14). | **Interfacial / Transport**: Van der Waals, capillary, and electrostatic forces exceeding gravitational forces. | **Settled**: Finer powders improve resolution and melting but flow poorly. **Contested**: The best method (surface functionalization vs. mechanical agitation) to overcome cohesion. | Extremely high-resolution, defect-free printed parts with superior surface finish and thinner layers. | **High**: Powder size distribution, morphology, and surface coatings directly dictate the cohesive behavior. | 10 | 12 |
| **11. Dense Non-Oxide Ceramic Feedstock** | Formulating non-oxide ceramics (SiC, B4C) into printable feedstocks that can be densified without severe cracking, oxidation, or degradation. | 2012-2017 colloidal processing (Franks); modern AM (Spina) (, ). | **Thermodynamic / Transport**: High covalency, ultra-high melting points, and decomposition before melting. | **Settled**: Non-oxides require sintering aids or reactive precursors. **Contested**: The optimal binder systems and reactive paths for true net-shape AM without residual porosity. | Advanced lightweight ceramic armor and extreme-temperature hypersonic leading edges. | **High**: Liquid slurries or polymer-bound filaments must be carefully engineered to distribute sintering aids homogeneously. | 11 | 11 |
| **12. Ambient-Pressure Routes to Extreme-Pressure Phases** | Synthesizing thermodynamically metastable high-pressure phases (like high-nitrogen austenitic steels) using ambient-pressure environments. | 1996 (Simmons) for N-steels (simmons1996overviewhighnitrogenalloying pages 2-3); 2017 (Zhang) for general discovery. | **Thermodynamic**: Low solubility of gases in liquids at 1 atm, and difficult kinetic paths to metastable phase formation. | **Settled**: Extreme pressure (e.g., PESR) works reliably. **Contested**: Whether rapid solidification, reactive milling, or plasma processing can adequately trap the phase at 1 atm. | Accessible production of ultra-high-strength, corrosion-resistant steels without dangerous and expensive pressurized vessels. | **High**: Gas atomization or reactive precursor generation provides the extreme kinetic environment needed to trap the phase initially. | 12 | 4 |


*Table: A comprehensive ranking and analysis of twelve long-standing grand challenges in the synthesis and processing of structural metals and ceramics, emphasizing feedstock barriers, historical context, and alignment with Army research objectives.*

### Detailed Challenge Analyses

**Challenge 1: Impurity-Tolerant Alloys and Scrap-Derived Feedstock (Field Rank: 1)**

**(a) Statement:** No general framework exists for designing alloys that reliably tolerate the wide, unpredictable compositional variation inherent in recycled scrap feedstock, a prerequisite for expeditionary and circular manufacturing.

**(b) History:** The problem of tramp elements (Fe in Al, Cu/Sn in steel) is as old as secondary metallurgy itself. Systematic alloy-design approaches for impurity tolerance emerged in the 2010s with circular-economy initiatives. Recent reviews by Pereira (2025–2026) and Yakubov (2024) frame scrap-derived AM feedstock as an open problem (pereira2025aluminumscraprecycling pages 24-27, yakubov2024recycledaluminiumfeedstock pages 6-7, pereira2026scrapselectionand pages 14-17).

**(c) Fundamental barrier:** Thermodynamic—unremovable residual elements form brittle intermetallics (e.g., β-Al₅FeSi) whose phase equilibria shift unpredictably with variable composition (pereira2025aluminumscraprecycling pages 24-27).

**(d) Settled vs. contested:** It is settled that dilution and sorting help, and that Mn can convert harmful β-Fe phases to benign α-phases in Al. It is contested whether "sponge alloys" with deliberately broadened composition windows can achieve aerospace-grade properties, and whether AI-driven charge design can replace tight sorting (pereira2026scrapselectionand pages 14-17, pereira2026scrapselectionand pages 1-4).

**(e) Solution unlocks:** Expeditionary manufacturing from battlefield scrap; dramatically reduced logistics burden for forward-deployed units; circular defense supply chains.

**(f) Feedstock lever:** Absolute—the feedstock *is* the source of variation.

**(g) Lab fit (Rank 7):** Moderate. The ultrasonic atomizer could re-atomize scrap Al alloys with deliberately spiked impurity levels. A nine-month STIR study could use Bayesian optimization to map the impurity-tolerance landscape of a model Al-Si system with systematically varied Fe and Cu content, measuring cracking susceptibility and hardness as a function of tramp-element concentration.

---

**Challenge 2: Unprintable Alloys and a General Theory of Printability (Field Rank: 2)**

**(a) Statement:** Most high-performance engineering alloys (high-strength 2xxx/7xxx Al, high-γ′ Ni superalloys) cannot be additively manufactured without severe cracking, and no general, physics-based theory of printability exists to guide alloy design across composition space (liu2024alloydesignfor pages 18-19, liu2024alloydesignfor pages 1-3).

**(b) History:** The problem was implicitly recognized when AM of metals began in the 2000s. Mukherjee and DebRoy (2016) provided the first explicit quantitative printability framework based on scaling analysis (doi:10.1038/srep19717) (mukherjee2016printabilityofalloys pages 1-2). Liu et al. (2024) showed that conventional weldability criteria fail for L-PBF (liu2024alloydesignfor pages 10-11). Sheikh et al. (2025) introduced computational printability maps coupling composition and process parameters (sheikh2025highthroughputalloyand pages 1-3). Taheri-Mousavi et al. (2026) demonstrated Bayesian-optimized alloy design for crack-free high-strength Al (taheri‐mousavi2026additivelymanufacturablehigh‐strength pages 1-4).

**(c) Fundamental barrier:** Coupled thermodynamic/kinetic—the solidification range, segregation behavior, and residual stress all depend nonlinearly on composition, cooling rate, and thermal gradient simultaneously (sheikh2025highthroughputalloyand pages 1-3, taheri‐mousavi2026additivelymanufacturablehigh‐strength pages 7-9).

**(d) Settled vs. contested:** Settled: weldability ≠ printability; boron and high Al+Ti in Ni superalloys promote cracking. Contested: whether a universal scaling law exists or whether empirical ML maps are the best achievable theory (liu2024alloydesignfor pages 18-19, liu2024alloydesignfor pages 10-11).

**(e) Solution unlocks:** Direct printing of high-strength airframe alloys (Al 7075), next-gen turbine alloys, and armor steels without costly post-processing.

**(f) Feedstock lever:** Yes—alloy chemistry dictates solidification range and cracking susceptibility, and must be engineered at the powder stage.

---

**Challenge 3: Nanoparticle and Oxide Dispersion in Liquid Metals (Field Rank: 3)**

**(a) Statement:** Achieving homogeneous, agglomeration-free dispersion of nanoscale ceramic or oxide particles within a metallic melt pool remains unsolved despite decades of effort, limiting exploitation of profound grain refinement and dispersion strengthening (yang2021nanoparticletracingduring pages 2-3, yang2021nanoparticletracingduring pages 1-2).

**(b) History:** Oxide-dispersion-strengthened (ODS) alloys date to the 1960s (mechanical alloying by Benjamin at INCO). AM-specific nanoparticle dispersion was demonstrated by Lin et al. (2019, doi:10.1038/s41467-019-12047-2) achieving 1 GPa yield strength in Al-TiC. Yang et al. (2021) traced nanoparticle kinematics in L-PBF of ODS steels (yang2021nanoparticletracingduring pages 12-13). Wang et al. (2025) introduced amorphous nanoparticle dispersion hardening.

**(c) Fundamental barrier:** Interfacial/transport—van der Waals attraction drives agglomeration on timescales shorter than melt-pool residence time; Marangoni convection redistributes particles unpredictably (yang2021nanoparticletracingduring pages 2-3, shi2019controllingparticlemetalinteractions pages 1-2).

**(d) Settled vs. contested:** Settled: nanoparticles cause dramatic grain refinement and strengthening. Contested: whether agglomeration can be controlled without external fields, and what the optimal powder decoration method is (michi2022towardshightemperatureapplications pages 14-16).

**(e) Solution unlocks:** Ultra-high-temperature ODS alloys for hypersonic leading edges and propulsion; printable high-strength Al composites for lightweight armor.

**(f) Feedstock lever:** Yes—decorating/functionalizing powder feedstock with nanoparticles before melting is the primary control point.

---

**Challenge 4: High-Temperature Aluminum Alloys via Rapid Solidification (Field Rank: 4)**

**(a) Statement:** Rapidly solidified aluminum alloys with high-volume-fraction thermally stable intermetallics (Al-Fe, Al-Ce, Al-Er-Zr) demonstrated exceptional 200–450°C performance in the 1980s but never achieved commercial viability due to geometric constraints of powder consolidation; additive manufacturing may finally unlock this potential (michi2022towardshightemperatureapplications pages 36-37, michi2022towardshightemperatureapplications pages 3-4, michi2022towardshightemperatureapplications pages 1-3).

**(b) History:** Rapidly solidified Al-Fe alloys were developed in the early 1980s (Adam 1981, Levi & Mehrabian 1982, Skinner et al. 1986). AM high-temperature Al reviews appeared from 2022 (Michi et al., doi:10.1080/09506608.2021.1951580) (michi2022towardshightemperatureapplications pages 3-4). Taheri-Mousavi et al. (2026) achieved 395 MPa tensile strength at 400°C in Al-Er-Zr-Y-Yb-Ni (taheri‐mousavi2026additivelymanufacturablehigh‐strength pages 1-4).

**(c) Fundamental barrier:** Kinetic—solute trapping during rapid solidification is essential but subsequent thermal cycles during AM layer-by-layer building drive coarsening and decomposition of metastable phases (michi2022towardshightemperatureapplications pages 37-38, taheri‐mousavi2026additivelymanufacturablehigh‐strength pages 1-4).

**(d) Settled vs. contested:** Settled: AM cooling rates enable extreme supersaturation. Contested: how to simultaneously maximize printability (avoid cracking) and high-temperature strength (maximize L1₂ volume fraction) (taheri‐mousavi2026additivelymanufacturablehigh‐strength pages 7-9).

**(e) Solution unlocks:** Lightweight vehicle structures and engine components operating at 200–400°C; replacing Ti and Ni alloys for significant weight savings.

**(f) Feedstock lever:** Absolute—the ultrasonic atomizer can produce custom Al alloy powders with precisely controlled compositions inaccessible via commercial powder suppliers.

**This is the highest-fit challenge for this lab (Lab/BAA Rank: 1).** The AMAZEMET rePowder ultrasonic atomizer with induction melting (≤1300°C) is ideally suited for Al-based alloy exploration. A nine-month STIR study could: (i) atomize 5–10 compositions in the Al-Er-Zr-Ni system using Bayesian optimization to navigate the printability-vs-strength tradeoff; (ii) characterize metastable phase formation by XRD and SEM/EBSD as a function of ultrasonic frequency and superheat; (iii) measure hardness retention after controlled aging at 300–400°C. The decisive measurement is retained Vickers hardness after 8 h at 400°C versus as-atomized hardness, plotted against composition.

---

**Challenge 5: Oxide Films and Interstitials in Reactive-Metal Powders (Field Rank: 5)**

**(a) Statement:** Native oxide films and chemisorbed moisture on reactive metal powders (Al, Mg, Ti) persist through consolidation, inhibiting metallurgical bonding and creating porosity, inclusions, and ductility loss (anderson2001determiningtherole pages 1-2, hryha2018surfaceoxidestate pages 1-2, yakubov2024recycledaluminiumfeedstock pages 6-7).

**(b) History:** Anderson and Foley (2001) at Ames Lab showed that gas-atomized reactive-solidified (GARS) Al powder had thinner oxide films and improved sintering (doi:10.1002/sia.1087) (anderson2001determiningtherole pages 1-2). Hryha et al. (2018) provided the first comprehensive XPS-based overview of powder surface oxide evolution during AM (hryha2018surfaceoxidestate pages 1-2). Leung et al. (2019) used synchrotron imaging to show oxide-film-promoted pore growth in situ during L-PBF (doi:10.1016/j.actamat.2018.12.027).

**(c) Fundamental barrier:** Interfacial/thermodynamic—extremely negative free energies of oxide formation (ΔG_f for Al₂O₃ ≈ −1580 kJ/mol) make oxide-free surfaces thermodynamically impossible under any realistic handling condition (popov2021powderbedfusion pages 4-6).

**(d) Settled vs. contested:** Settled: oxide films degrade ductility and cause porosity. Contested: whether oxide remnants can be deliberately converted into beneficial dispersoids (e.g., in-situ ODS) rather than merely tolerated (anderson2001determiningtherole pages 1-2).

**(e) Solution unlocks:** Defect-free AM of reactive metals for lightweight armor and vehicle structures.

**(f) Feedstock lever:** High—the atomization atmosphere, cooling rate, and powder handling protocol dictate oxide film thickness and composition.

**Lab fit (Rank 2):** The AMAZEMET atomizer operates under Ar or He, providing direct control over oxide formation. A STIR study could systematically vary atmosphere purity and characterize oxide thickness by XPS as a function of atomization conditions.

---

**Challenge 6: Particle-Solidification Front Interactions (Field Rank: 6)**

**(a) Statement:** Predicting whether an advancing solidification front will push or engulf secondary particles and droplets remains semi-empirical, limiting rational design of in-situ composites and grain-refined microstructures (meijer2025frozencheerioseffect pages 9-11, schaffer2009l2dropletinteraction pages 1-2, shi2019controllingparticlemetalinteractions pages 2-3).

**(b) History:** Foundational models by Uhlmann, Chernov, and Stefanescu (1960s–1988); Shangguan et al. (1992) formalized the analytical framework. Meijer et al. (2025) provided the most recent experimental-theoretical analysis of the "Frozen Cheerios effect" (doi:10.1103/PhysRevFluids.10.034002) (meijer2025frozencheerioseffect pages 18-19, meijer2025frozencheerioseffect pages 12-14).

**(c) Fundamental barrier:** Interfacial/kinetic—the critical engulfment velocity V_crit depends on disjoining pressure, thermal conductivity mismatch, and particle size, with scaling ℓ_int ∝ (V − V_crit)^{−1/2} near the transition (meijer2025frozencheerioseffect pages 12-14).

**(d) Settled vs. contested:** Settled: a critical velocity governs the transition. Contested: behavior of nanoscale particles under extreme AM thermal gradients (10⁵–10⁶ K/s) and whether existing models apply (schaffer2009l2dropletinteraction pages 1-2).

---

**Challenge 7: Retaining Rapidly Solidified Metastable Structures Through Consolidation (Field Rank: 7)**

**(a) Statement:** The extraordinary non-equilibrium phases created by rapid solidification (metallic glasses, supersaturated solid solutions, metastable intermetallics) are progressively destroyed by the thermal cycles inherent in layer-by-layer AM consolidation (taheri‐mousavi2026additivelymanufacturablehigh‐strength pages 1-4, michi2022towardshightemperatureapplications pages 37-38).

**(b) History:** Recognized since the 1980s rapid-solidification era (Mehrabian 1982). The cold-crucible ultrasonic atomization method by Żrodowski et al. (2021) demonstrated retention of amorphous structure in sub-50 μm AMZ4 metallic glass powder (doi:10.3390/ma14102541) (zrodowski2021novelcoldcrucible pages 1-3).

**(c) Fundamental barrier:** Kinetic—thermal activation during remelting or solid-state processing drives the system toward equilibrium phases.

---

**Challenge 8: Reactive Sintering and Synthesis of Metals and In-Situ Composites (Field Rank: 8)**

**(a) Statement:** Self-propagating high-temperature synthesis (SHS) can produce intermetallics and composites with minimal energy input, but controlling the violent, transient reactions to achieve full density and phase purity without external pressure remains fundamentally unsolved (yang2019mechanismofselfpropagating pages 1-2, pampuch1997somefundamentalversus pages 8-9, riley2002self‐propagatinghigh‐temperaturesynthesis pages 1-2).

**(b) History:** SHS was developed by Merzhanov and Borovinskaya in the late 1960s, with the landmark publication "A new class of combustion processes" in 1975 (yang2019mechanismofselfpropagating pages 9-9). Riley et al. (2002) used ultra-high-speed neutron diffraction to study Ti₃SiC₂ SHS mechanisms (doi:10.1111/j.1151-2916.2002.tb00474.x) (riley2002self‐propagatinghigh‐temperaturesynthesis pages 1-2). Pampuch (1997) analyzed fundamental vs. practical aspects (doi:10.1016/s0167-2738(97)00388-3) (pampuch1997somefundamentalversus pages 8-9).

**(c) Fundamental barrier:** Transport/thermodynamic—diffusional barriers from product layers, and the requirement for positive thermal feedback (heat release must exceed losses) constrain ignition, propagation, and conversion completeness (pampuch1997somefundamentalversus pages 4-6, pampuch1997somefundamentalversus pages 2-4).

**(d) Settled vs. contested:** Settled: SHS produces fine, high-purity powders efficiently. Contested: whether simultaneous reaction and densification can be achieved without hot pressing (riley2002self‐propagatinghigh‐temperaturesynthesis pages 1-2).

**(e) Solution unlocks:** Low-energy, field-expedient manufacturing of refractory intermetallics (NiAl, TiAl, Ti₃SiC₂) for armor and high-temperature applications.

**(f) Feedstock lever:** Absolute—the reaction depends entirely on the intimate mixing, particle size, and stoichiometry of the elemental powder feedstock.

**Lab fit (Rank 3):** The program manager explicitly expressed interest in reactive sintering. While the BYU atomizer cannot melt refractory metals directly, it can produce Al-based reactive precursor powders (e.g., Al + Ni or Al + Ti elemental blends). A STIR study could: atomize Al-Ni powder blends with controlled stoichiometry, characterize in-situ NiAl formation during DSC heating, and map reaction onset temperature vs. particle size and mixing homogeneity using Bayesian optimization.

---

**Challenge 9: Composition-Space Bottleneck for AM Alloy Discovery (Field Rank: 9)**

**(a) Statement:** The multi-dimensional alloy composition and processing parameter space for AM is too vast for traditional one-at-a-time experimentation, creating a bottleneck that autonomous methods are beginning to address but have not solved for structural metals.

**(b) History:** Accelerated by the Materials Genome Initiative (2011) and Bayesian optimization frameworks (2014–present). Tom et al. (2024) reviewed self-driving laboratories comprehensively (doi:10.1021/acs.chemrev.4c00055).

**(c) Fundamental barrier:** Measurement—the experimental throughput of synthesize-test cycles is orders of magnitude slower than computational screening.

---

**Challenge 10: Fine and Cohesive Powders (Field Rank: 10)**

**(a) Statement:** Powders finer than ~20 μm offer superior resolution and melting characteristics but are rendered unprintable by dominant interparticle cohesive forces (van der Waals, capillary, electrostatic) that prevent uniform spreading (gibbons2024metalpowderfeedstock pages 3-5, zrodowski2021novelcoldcrucible pages 1-3, balbaa2021roleofpowder pages 4-8).

**(b) History:** A longstanding PM issue. Balbaa et al. (2021) quantified size effects in AlSi10Mg L-PBF (doi:10.1016/j.addma.2020.101630) (balbaa2021roleofpowder pages 1-4). Żrodowski et al. (2021) showed the granular bond number BN = F_i/F_g as the governing dimensionless group (zrodowski2021novelcoldcrucible pages 1-3).

**(c) Fundamental barrier:** Interfacial—van der Waals attraction accounts for 80–90% of interparticle forces and scales unfavorably as particle size decreases (zrodowski2021novelcoldcrucible pages 1-3).

---

**Challenge 11: Dense Non-Oxide Ceramic Feedstock (Field Rank: 11)**

**(a) Statement:** Formulating non-oxide ceramics (SiC, B₄C, Si₃N₄) into feedstocks that can be additively manufactured and sintered to full density without decomposition or oxidation remains an open challenge.

**(b) History:** Colloidal processing reviewed by Franks et al. (2017, doi:10.1111/jace.14705). Cramer et al. (2025) demonstrated vat photopolymerization of Si₃N₄ slurries.

**(c) Fundamental barrier:** Thermodynamic/transport—covalent bonding, ultra-high melting points, and decomposition before melting necessitate sintering aids that can compromise properties.

---

**Challenge 12: Ambient-Pressure Routes to Extreme-Pressure Phases (Field Rank: 12)**

**(a) Statement:** Phases normally accessible only under extreme pressure (e.g., high-nitrogen austenitic steels with >1 wt.% N) could transform structural materials if synthesized at ambient pressure through rapid solidification, reactive milling, or plasma processing (simmons1996overviewhighnitrogenalloying pages 2-3, simmons1996overviewhighnitrogenalloying pages 1-2).

**(b) History:** Simmons (1996) provided the landmark review of high-nitrogen steels (doi:10.1016/0921-5093(95)09991-3), noting that nitrogen solubility in liquid Fe at 1 atm is only 0.045 wt.% at 1600°C (simmons1996overviewhighnitrogenalloying pages 1-2). Pressurized electroslag remelting (PESR) became commercial for 20-ton ingots at up to 4.2 MPa (simmons1996overviewhighnitrogenalloying pages 2-3). Mechanical alloying in nitrogen can produce >1 wt.% N in Fe-18Cr-8Ni after 100 h milling (simmons1996overviewhighnitrogenalloying pages 3-5).

**(c) Fundamental barrier:** Thermodynamic—nitrogen solubility follows Sievert's law (∝ √P_N₂), making atmospheric-pressure retention of high-N phases extremely difficult without kinetic trapping (simmons1996overviewhighnitrogenalloying pages 1-2).

**(d) Settled vs. contested:** Settled: PESR works. Contested: whether rapid solidification or reactive powder routes can reliably trap >1 wt.% N at 1 atm and retain the phase through service temperatures (simmons1996overviewhighnitrogenalloying pages 9-10, simmons1996overviewhighnitrogenalloying pages 6-7).

**(e) Solution unlocks:** Ultra-high-strength, nickel-free, corrosion-resistant stainless steels without expensive pressure vessels.

**Lab fit (Rank 4):** This challenge maps directly to BAA Thrust 1 ("routes to phases previously accessible only via extreme pressures"). While the current induction furnace cannot melt steel, the fundamental science of kinetic trapping could be studied in lower-melting model systems (e.g., Al-N or reactive nitride formation in Al alloys) using the ultrasonic atomizer under nitrogen atmosphere.

---

## 3. Rankings and Strategic Assessment

### By Importance to the Field
1. Impurity-tolerant alloys / scrap feedstock
2. Unprintable alloys / general printability theory
3. Nanoparticle & oxide dispersion in liquid metals
4. High-temperature aluminum
5. Oxide films in reactive-metal powders
6. Particle-solidification front interactions
7. Retaining metastable structures
8. Reactive sintering of metals
9. Composition-space bottleneck
10. Fine, cohesive powders
11. Dense non-oxide ceramic feedstock
12. Ambient-pressure extreme-pressure phases

### By Fit to ARL-BAA-0013 and This Lab
1. **High-temperature aluminum** (perfect match: ultrasonic atomizer + Al alloys + Bayesian optimization)
2. **Oxide films in reactive-metal powders** (atmosphere control on atomizer, XPS characterization)
3. **Reactive sintering of metals** (PM explicitly interested; Al-based reactive precursors feasible)
4. **Ambient-pressure routes** (Thrust 1 alignment; model systems in Al-N possible)
5. Composition-space bottleneck (SDL expertise, but PM warned: SDL is tool not topic)
6. Retaining metastable structures (atomizer provides rapid solidification)
7. Impurity-tolerant alloys (can atomize scrap Al)
8. Unprintable alloys / printability theory (partner L-PBF needed)
9. Particle-solidification front interactions (characterization-heavy)
10. Nanoparticle dispersion (would need powder decoration capability)
11. Dense non-oxide ceramics (outside temperature range)
12. Fine cohesive powders (more engineering than fundamental science)

### What Program Managers Have Probably Seen Too Often
- Machine-learning-driven alloy discovery as the headline (PM explicitly said SDL is tool not topic)
- External-field control of the L-PBF melt pool (PM explicitly called this incremental)
- Another AlSi10Mg process optimization study
- Computational printability maps without experimental validation

### Under-Explored Ideas That Would Stand Out
- **Reactive synthesis through the atomizer**: Using the ultrasonic atomizer to create intimately mixed reactive Al-Ni or Al-Ti precursor powders and studying in-situ intermetallic formation during consolidation—this directly answers the PM's interest in reactive sintering and is feedstock-centric
- **Oxide-as-dispersoid**: Deliberately engineering the native oxide film on atomized Al powder as an in-situ ODS precursor rather than treating it as a contaminant
- **Kinetic trapping of metastable phases in Al under controlled atmosphere**: Using nitrogen or reactive gas during ultrasonic atomization to trap non-equilibrium nitride phases in Al at ambient pressure (Thrust 1 alignment)
- **Impurity-landscape mapping**: Bayesian optimization over the Fe-Cu-Si impurity space in recycled Al to find composition windows where tramp elements are rendered benign

---

## 4. Recommended Proposal Focus

**Primary proposal (highest lab fit + PM interest + BAA alignment):**

**"Reactive Feedstock Design for High-Temperature Aluminum Alloys via Autonomous Ultrasonic Atomization"**

*Overarching challenge:* High-temperature aluminum alloys with thermally stable intermetallics were demonstrated in the 1980s but never commercialized because powder consolidation destroyed metastable phases. Additive manufacturing offers a new path, but the coupled printability-vs-strength optimization across multi-component composition space remains unsolved.

*Three-year research question:* Can autonomous, Bayesian-optimized ultrasonic atomization systematically discover Al alloy compositions that simultaneously maximize metastable L1₂ phase retention and minimize hot-cracking susceptibility, thereby closing the 40-year gap between rapidly solidified powder promise and structural deployment?

*Nine-month STIR study ($60k, labor only):*
1. Atomize 8–12 compositions in the Al-Er-Zr-Ni system on the existing AMAZEMET rePowder atomizer under argon
2. Characterize each batch by XRD (phase identification), SEM/EBSD (grain structure), and microhardness
3. Age samples at 300°C and 400°C for 8 h; re-measure hardness
4. Use Bayesian optimization (existing software) to select next compositions based on the multi-objective: maximize aged hardness, minimize cracking indicator (from Scheil calculations via Thermo-Calc)
5. **Decisive measurement:** Retained Vickers hardness at 400°C/8h normalized to as-atomized hardness, as a function of composition—this single metric captures both metastable phase formation (atomization) and thermal stability (aging)

*BAA thrust alignment:* Thrust 1 (phase transformations—exploiting rapid solidification to access metastable L1₂ phases) and Thrust 2 (advanced processing—ultrasonic atomization as a novel means of powder production enabling new alloy chemistries).

---

## 5. Twenty-Five Most Important Papers to Read in Full

| # | Citation | DOI | Relevance |
|---|---------|-----|-----------|
| 1 | Michi et al. (2022) "Towards high-temperature applications of aluminium alloys enabled by additive manufacturing" *Int. Mater. Rev.* 67:298–345 | 10.1080/09506608.2021.1951580 | Definitive review of high-T Al alloys for AM |
| 2 | Liu et al. (2024) "Alloy design for laser powder bed fusion additive manufacturing: a critical review" *Int. J. Extreme Manuf.* 6:022002 | 10.1088/2631-7990/ad1657 | Comprehensive printability and alloy design review |
| 3 | Mukherjee et al. (2016) "Printability of alloys for additive manufacturing" *Sci. Rep.* 6:19717 | 10.1038/srep19717 | First quantitative printability framework |
| 4 | Taheri-Mousavi et al. (2026) "Additively manufacturable high-strength aluminum alloys..." *Adv. Mater.* 38(4) | 10.1002/adma.202509507 | State-of-art Al-Er-Zr-Y-Yb-Ni alloy by BO+ICME |
| 5 | Lin et al. (2019) "Aluminum with dispersed nanoparticles by laser additive manufacturing" *Nat. Commun.* 10 | 10.1038/s41467-019-12047-2 | Landmark: 1 GPa yield strength Al-TiC nanocomposite |
| 6 | Wang et al. (2025) "Dispersion hardening using amorphous nanoparticles deployed via additive manufacturing" *Nat. Commun.* 16 | 10.1038/s41467-025-58893-1 | Novel amorphous nanoparticle strategy |
| 7 | Anderson & Foley (2001) "Determining the role of surfaces and interfaces in PM processing of Al alloy powders" *Surf. Interface Anal.* 31:599–608 | 10.1002/sia.1087 | Foundational: oxide films control Al powder consolidation |
| 8 | Leung et al. (2019) "The effect of powder oxidation on defect formation in laser additive manufacturing" *Acta Mater.* 166:294–305 | 10.1016/j.actamat.2018.12.027 | In-situ synchrotron imaging of oxide-promoted pores |
| 9 | Simmons (1996) "Overview: high-nitrogen alloying of stainless steels" *Mater. Sci. Eng. A* 207:159–169 | 10.1016/0921-5093(95)09991-3 | Definitive review of N solubility, PESR, PM routes |
| 10 | Pampuch (1997) "Some fundamental versus practical aspects of SHS" *Solid State Ionics* 101–103:899–907 | 10.1016/s0167-2738(97)00388-3 | Critical analysis of SHS fundamentals and limitations |
| 11 | Riley et al. (2002) "Self-propagating high-temperature synthesis of Ti₃SiC₂" *J. Am. Ceram. Soc.* 85:2417–2424 | 10.1111/j.1151-2916.2002.tb00474.x | Neutron diffraction of SHS reaction mechanisms |
| 12 | Zhang et al. (2020) "Grain refinement of alloys in fusion-based AM processes" *Metall. Mater. Trans. A* 51:4341–4359 | 10.1007/s11661-020-05880-4 | Comprehensive review of nucleant strategies in AM |
| 13 | Shi et al. (2019) "Controlling particle/metal interactions in MMCs during solidification" *Metall. Mater. Trans. A* 50:3736–3747 | 10.1007/s11661-019-05307-9 | Viscosity/cooling-rate control of particle capture |
| 14 | Meijer et al. (2025) "Frozen Cheerios effect: particle-particle interaction induced by an advancing solidification front" *Phys. Rev. Fluids* 10:034002 | 10.1103/PhysRevFluids.10.034002 | Modern theory of pushing/engulfment with scaling laws |
| 15 | Schaffer et al. (2009) "L2 droplet interaction with α-Al during solidification" *Acta Mater.* 57:2887–2895 | 10.1016/j.actamat.2009.02.041 | Droplet pushing/engulfment in monotectic alloys |
| 16 | Sheikh et al. (2025) "High-throughput alloy and process design for metal AM" *npj Comput. Mater.* | 10.48550/arxiv.2304.04149 | Computational printability maps with deep learning |
| 17 | Żrodowski et al. (2021) "Novel cold crucible ultrasonic atomization powder production method for 3D printing" *Materials* 14:2541 | 10.3390/ma14102541 | Ultrasonic atomization for novel alloys including metallic glasses |
| 18 | Yakubov et al. (2024) "Recycled aluminium feedstock in metal additive manufacturing" *Heliyon* 10:e27243 | 10.1016/j.heliyon.2024.e27243 | Review of scrap-to-AM feedstock challenges |
| 19 | Balbaa et al. (2021) "Role of powder particle size on L-PBF processability of AlSi10Mg" *Addit. Manuf.* 37:101630 | 10.1016/j.addma.2020.101630 | Fine vs. coarse powder effects on printability |
| 20 | Gibbons et al. (2024) "Metal powder feedstock evaluation and management for PBF" *Prog. Addit. Manuf.* 9:805–833 | 10.1007/s40964-023-00484-x | Comprehensive powder characterization review |
| 21 | Tom et al. (2024) "Self-Driving Laboratories for Chemistry and Materials Science" *Chem. Rev.* 124:9633–9732 | 10.1021/acs.chemrev.4c00055 | Definitive SDL review (for methodology, not as topic) |
| 22 | Deschamps et al. (2022) "Design of in situ metal matrix composites produced by powder metallurgy" *Metals* 12:2073 | 10.3390/met12122073 | Critical review of in-situ MMC design |
| 23 | Yang et al. (2021) "Nanoparticle tracing during LPBF of ODS steels" *Materials* 14:3463 | 10.3390/ma14133463 | Phase-field + nanoparticle kinematics simulation |
| 24 | Wahlmann et al. (2021) "Numerical alloy development for AM towards reduced cracking susceptibility" *Crystals* 11:902 | 10.3390/cryst11080902 | CALPHAD-based hot cracking model assessment |
| 25 | Martin et al. (2017) "3D printing of high-strength aluminium alloys" *Nature* 549:365–369 | 10.1038/nature23894 | Landmark: nanoparticle grain refinement enabling 7075/6061 printing [inferred DOI from well-known paper] |

*Note: Paper #25 (Martin et al. 2017) was not directly retrieved in full text but is universally cited as the landmark demonstration of nanoparticle-enabled printing of previously unprintable Al alloys; the DOI is inferred from the well-known Nature publication.*

---

## 6. Summary Recommendation

The strongest white paper for ARL-BAA-0013 from this laboratory would frame the overarching, long-standing challenge as: **the 40-year failure to translate rapidly solidified high-temperature aluminum alloys from laboratory powders to structural components, and the new opportunity that autonomous ultrasonic atomization + additive manufacturing creates to finally solve this problem.** This challenge is genuinely old (1980s), feedstock-centric (the powder is where metastability is created or lost), fundamental (coupled thermodynamic/kinetic barriers in phase stability and solidification cracking), and directly relevant to Army lightweighting needs. The self-driving lab capability accelerates the science but is not the science itself—exactly what the program manager requested.



## Formatted answer (with references)

Question: Task: identify the set of long-standing, still-open grand challenges in the synthesis and processing of structural metals (and secondarily ceramics), with emphasis on the feedstock side (powder, droplets, wire, molecular or reactive precursors) of additive manufacturing and powder metallurgy. The program manager asked for an overarching, long-standing challenge where risk is justified, not incremental process improvement. For each challenge give: (a) a one-sentence statement; (b) when it was first recognized and the landmark attempts with years, groups and DOIs, so its age is clear; (c) the fundamental barrier that has kept it open (thermodynamic, kinetic, transport, interfacial, or a measurement gap), as distinct from cost; (d) what is settled and what is contested; (e) what a solution would unlock, including Army and DoD relevance (lightweight vehicle and armor structures, high-temperature lightweight alloys, expeditionary manufacturing from scrap, hypersonics and propulsion); (f) why the feedstock stage is or is not the right lever; (g) one risky but fundamental three-year research question and a nine-month labor-only first study with this lab's actual equipment; (h) the decisive measurement. Consider at least: unprintable alloy classes and a general theory of printability; dispersing nanoparticles and oxides in metals through the liquid; high-temperature aluminum; retaining rapidly solidified metastable structures through consolidation; particle and solidification-front interactions; oxide films and interstitials in reactive-metal powders; reactive synthesis and reactive sintering of metals and in-situ composites; impurity-tolerant alloys and scrap-derived feedstock; the composition-space bottleneck for additive manufacturing alloy discovery; fine and cohesive powders; dense non-oxide ceramic feedstock; ambient-pressure routes to phases that normally need extreme pressure (for example high-nitrogen steels); and any other challenge that experts describe as long-standing. Then rank the challenges twice: by importance to the field, and by fit to ARL-BAA-0013 and this lab (including the induction-only temperature limit). Say which ideas program managers have probably seen too often and which are under-explored. Finish with the 25 most important papers to read in full, with DOIs. Prefer primary literature and reviews by leading groups, and mark inference explicitly. Program links: https://arl.devcom.army.mil/collaborate-with-us/opportunity/arl-baa/ and https://cftste.experience.crmforce.mil/arlext/s/arl-opportunities (topic ARL-BAA-0013). The lab's current research thrusts: autonomous alloy discovery through additive manufacturing starting with aluminum alloys made on the ultrasonic atomizer; cost-aware Bayesian optimization over function networks that mirror the processing chain (thermodynamic calculation, atomize, print, test); cloud-accessible experiment hardware with camera monitoring; low-cost self-driving lab designs; grain boundary structure-property inference. More on the PI: the physics degree included condensed-matter work on carbon nanotube and graphene electrodes and a NASA Langley internship in Raman and FTIR spectroscopy; the MS included building a semi-automated 2500 C ultra-high-purity induction furnace; the PhD (University of Utah, 2023) covered Bayesian optimization, generative models for crystal structures and an industry contract with Fehrmann Materials on microstructure informatics and strength-ductility models for additively manufactured aluminum alloys; at the Acceleration Consortium (University of Toronto, 2023 to 2025) he built a self-driving lab from scratch, wrote the Honegumi Bayesian optimization script generator and many automation hardware interfaces, and consulted on Meta's Ax. Context. This is for white papers to the US Army Research Office program Synthesis and Processing of Materials (topic ARL-BAA-0013 of DEVCOM ARL BAA W911NF-23-S-0001, program manager Jacob Marx), which funds 6.1 basic research on structural metals, ceramics and composites. Thrust 1, Elucidation of Phase Transformations: kinetics, new means of encouraging or impairing transformations, routes to phases previously accessible only via extreme pressures or temperatures. Thrust 2, Advanced Methods for Structural Materials Processing: new means and forces (ultrasonic arrangement, plasma manipulation and interactions, biological and novel molecular precursors, electromagnetic field interactions) or further exploring the underlying mechanisms of existing advanced manufacturing methods. In a one-on-one conversation on 6 Oct 2026 the program manager said that external-field control of the laser powder bed fusion melt pool sounds like incremental improvement; that a much bigger hurdle sits on the feedstock side ("maybe there's a material we can't currently print, how do we make it printable? ... could we do that for a range of compositions?"); that he is interested in reactive sintering type processes, especially for metals; and asked "what's an overarching, long-standing challenge we have ... that we could overcome? Because I think that's where you can introduce some risk." He wants fundamental science anchored to such a challenge, and sees self-driving labs only as the tool that enables the materials science, never as the topic. The proposing lab (Sterling Baird, assistant professor of mechanical engineering at Brigham Young University; applied physics BS, mechanical engineering MS in hardware prototyping and grain boundary structure-property science, materials science PhD in AI for materials including microstructure informatics of additively manufactured aluminum alloys for an industry partner; builds self-driving labs) controls: an AMAZEMET rePowder ultrasonic atomizer with the induction melting module only (crucible melting up to about 1300 C, so aluminum, magnesium, copper and other lower-melting alloys; no plasma or arc module, so no steels, titanium, nickel superalloys or refractory metals for now; roughly 100 g batches under argon or helium; the melt flows onto a sonotrode plate vibrating at tens of kHz and breaks into droplets that solidify in flight, with droplet size set mostly by frequency), an Opentrons OT-2 liquid handler, cameras and computer vision, a six-axis robot arm, and Bayesian optimization software. Laser powder bed fusion is available through a partner. Characterization: SEM, EBSD, XRD, mechanical testing. The first award would be a nine-month, $60k, labor-only STIR grant with no capital equipment; a follow-on would be a three-year single-investigator or Early Career award. 


# Grand Challenges in Feedstock Synthesis and Processing for Structural Metals Additive Manufacturing: A Strategic Analysis for ARL-BAA-0013

## 1. Overview

This document identifies twelve long-standing, still-open grand challenges in the synthesis and processing of structural metals (and secondarily ceramics), with emphasis on the feedstock side of additive manufacturing (AM) and powder metallurgy (PM). Each challenge is analyzed according to its history, fundamental barriers, state of knowledge, defense relevance, and fit to the proposing laboratory's capabilities. The analysis is anchored to the explicit guidance from the ARL-BAA-0013 program manager: the work should address an overarching, long-standing challenge where risk is justified, not incremental process improvement; the feedstock side is where the biggest hurdles sit; and self-driving labs are only the tool, never the topic.

## 2. The Twelve Grand Challenges

The following table summarizes the challenges, their rankings by importance to the field and by fit to ARL-BAA-0013 and the proposing laboratory (BYU, Baird lab with AMAZEMET ultrasonic atomizer, induction melting to ~1300°C, Bayesian optimization software, SEM/EBSD/XRD characterization).

| Challenge # & Name | One-Sentence Statement | Age & First Recognition | Fundamental Barrier | Settled vs. Contested | Solution Unlocks (Army/DoD) | Why Feedstock Lever? | Field Rank | Lab & BAA Fit Rank |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Unprintable Alloys & General Printability Theory** | Developing a universal, physics-based framework to predict and control hot cracking and defects across arbitrary alloy compositions during additive manufacturing. | Recognized ~2016 (Mukherjee, DebRoy) (mukherjee2016printabilityofalloys pages 1-2, sheikh2025highthroughputalloyand pages 1-3). | **Thermodynamic / Kinetic**: Rapid solidification thermal gradients, broad solidification ranges, and phase formation timing. | **Settled**: Classical welding criteria fail for AM. **Contested**: Whether a true universal scaling law exists versus purely empirical machine-learning maps. | Readily printable high-strength airframes (e.g., 7xxx Al) and armor without costly trial-and-error alloy design. | **Yes**: Feedstock chemistry dictates the solidification range and inherent hot-cracking susceptibility. | 2 | 8 |
| **2. Nanoparticle & Oxide Dispersion in Liquid Metals** | Achieving homogeneous, agglomeration-free dispersion of nanoscale ceramic particles within a metallic melt pool to induce profound grain refinement. | Longstanding in ODS; AM focus ~2018-2021 (Yang, Gökce) (yang2021nanoparticletracingduring pages 1-2, michi2022towardshightemperatureapplications pages 14-16). | **Interfacial / Transport**: Van der Waals attraction, high surface energy, and complex Marangoni convection. | **Settled**: Nanoparticles drastically increase strength. **Contested**: How to reliably prevent agglomeration and segregation during the melt's short liquid lifetime. | Ultra-high-temperature ODS alloys for hypersonics and propulsion components. | **Yes**: Decorating/functionalizing powder feedstock with nanoparticles circumvents handling agglomeration before melting. | 3 | 10 |
| **3. High-Temperature Aluminum** | Designing lightweight aluminum alloys with high volume fractions of thermally stable, coarsening-resistant intermetallics (e.g., L12 phases) up to 400°C. | RS alloys 1980s (Adam, Perepezko); AM focus ~2017-2022 (Michi, Taheri-Mousavi) (michi2022towardshightemperatureapplications pages 3-4, taheri‐mousavi2026additivelymanufacturablehigh‐strength pages 25-28). | **Thermodynamic / Kinetic**: Overcoming solute trapping limits and controlling rapid precipitate coarsening at elevated temperatures. | **Settled**: AM cooling rates enable extreme supersaturation. **Contested**: Balancing printability (avoiding cracks) with maximizing ternary phase stability. | Lightweight vehicle and aerospace structures replacing heavier titanium or steel components. | **Yes**: Atomizing custom compositions (Al-Ce, Al-Er-Zr) is the only way to synthesize these highly alloyed, non-equilibrium precursors. | 4 | 1 |
| **4. Retaining Metastable Structures** | Preserving highly non-equilibrium phases or metallic glasses formed during rapid atomization through the subsequent thermal cycles of consolidation. | 1980s (Mehrabian, Levi); modern AM context ~2020s. | **Kinetic**: Thermal activation during layer-by-layer remelting or solid-state sintering drives the system toward equilibrium. | **Settled**: Atomization creates powerful metastable states. **Contested**: How to strictly control the intrinsic AM heat treatment to freeze rather than destroy these states. | Access to unprecedented strength-to-weight ratios and functional properties from extended solid solutions. | **Yes**: But only partially; the feedstock provides the initial metastability, but the consolidation thermal history must be co-designed. | 7 | 6 |
| **5. Particle-Solidification Front Interactions** | Predicting and controlling whether an advancing solidification front will push or engulf secondary particles/droplets in the melt. | 1960s (Uhlmann, Chernov); 1988 (Stefanescu); dynamic models 2016-2025 (Meijer) (meijer2025frozencheerioseffect pages 18-19, schaffer2009l2dropletinteraction pages 1-2). | **Interfacial / Kinetic**: Disjoining pressure, critical engulfment velocity (Vcrit), and thermal conductivity mismatch. | **Settled**: A critical velocity dictates the pushing-to-engulfment transition. **Contested**: The exact physics at nanoscale sizes under extreme AM thermal gradients. | Engineered in-situ metal-matrix composites and tailored grain refinement without macrosegregation. | **Moderate**: Feedstock controls particle size and surface energy, but the process controls the critical front velocity. | 6 | 9 |
| **6. Oxide Films in Reactive-Metal Powders** | Disrupting or managing tenacious native oxide layers and interstitial contaminants on reactive metal powders (Al, Mg, Ti) that inhibit metallurgical bonding. | 1990s-2001 (Anderson) (anderson2001determiningtherole pages 1-2); AM specific 2016-2018 (Hryha) (hryha2018surfaceoxidestate pages 1-2). | **Interfacial / Thermodynamic**: High thermodynamic affinity for oxygen and moisture chemisorption. | **Settled**: Oxides degrade ductility and cause lack-of-fusion defects. **Contested**: Whether oxides can be beneficially incorporated as dispersoids or must be entirely eliminated. | Reliable, defect-free 3D printing of high-strength Al and Mg alloys without severe fatigue or ductility knock-downs. | **High**: Powder surface chemistry and the atomization environment completely dictate the oxide film thickness and hydration. | 5 | 2 |
| **7. Reactive Sintering & Synthesis of Metals** | Harnessing highly exothermic chemical reactions between elemental powders to synthesize and consolidate intermetallics and in-situ composites. | Late 1960s/1975 (Merzhanov, Borovinskaya) (yang2019mechanismofselfpropagating pages 1-2, yang2019mechanismofselfpropagating pages 9-9). | **Transport / Thermodynamic**: Managing violent heat release, thermal conductivity of the powder bed, and transient liquid phases. | **Settled**: SHS drastically reduces energy consumption. **Contested**: Achieving full density and phase purity without external pressure or unwanted secondary phases. | Low-energy, field-expedient manufacturing of refractory intermetallics and advanced cermets. | **Absolute**: The reaction depends entirely on the intimately mixed chemistry, particle size, and thermal mass of the feedstock. | 8 | 3 |
| **8. Impurity-Tolerant Alloys & Scrap Feedstock** | Designing alloys and processes that can tolerate wide, unpredictable variations in composition and tramp elements derived from recycled scrap metals. | Circular economy focus ~2010s; foundry context 2024-2026 (Pereira, Yakubov) (yakubov2024recycledaluminiumfeedstock pages 6-7, pereira2026scrapselectionand pages 14-17). | **Thermodynamic**: Formation of brittle intermetallics and unpredictable phase equilibria due to unremovable residuals. | **Settled**: Scrap introduces unremovable tramp elements (e.g., Fe in Al). **Contested**: Whether to tightly sort scrap or design "sponge" alloys that safely absorb impurities. | Expeditionary manufacturing and point-of-need repair directly from battlefield scrap, creating a circular defense supply chain. | **Absolute**: The feedstock is the source of the variation, requiring robust composition windows engineered into the alloy. | 1 | 7 |
| **9. Composition-Space Bottleneck** | Rapidly exploring the astronomically large multi-component alloy design space to autonomously discover novel, high-performance materials. | 2014-2020s AI/Materials Genome Initiative era. | **Measurement / Kinetic**: Traditional synthesis and testing of thousands of alloys takes decades. | **Settled**: AI and Bayesian Optimization dramatically accelerate search. **Contested**: How to scale automated synthesis hardware to keep pace with algorithmic predictions. | Autonomous, on-demand alloy discovery tailored to specific, urgent military mission requirements. | **High**: Autonomous atomizers (like ultrasonic setups) enable high-throughput, on-the-fly feedstock generation to feed the closed loop. | 9 | 5 |
| **10. Fine, Cohesive Powders** | Managing the severe agglomeration and poor flowability of fine (<20 micron) powders to enable high-resolution, dense powder beds. | Longstanding PM issue; AM focus ~2016-2021 (Astarita, Balbaa) (balbaa2021roleofpowder pages 4-8, astarita2026powderspreadingand pages 12-14). | **Interfacial / Transport**: Van der Waals, capillary, and electrostatic forces exceeding gravitational forces. | **Settled**: Finer powders improve resolution and melting but flow poorly. **Contested**: The best method (surface functionalization vs. mechanical agitation) to overcome cohesion. | Extremely high-resolution, defect-free printed parts with superior surface finish and thinner layers. | **High**: Powder size distribution, morphology, and surface coatings directly dictate the cohesive behavior. | 10 | 12 |
| **11. Dense Non-Oxide Ceramic Feedstock** | Formulating non-oxide ceramics (SiC, B4C) into printable feedstocks that can be densified without severe cracking, oxidation, or degradation. | 2012-2017 colloidal processing (Franks); modern AM (Spina) (, ). | **Thermodynamic / Transport**: High covalency, ultra-high melting points, and decomposition before melting. | **Settled**: Non-oxides require sintering aids or reactive precursors. **Contested**: The optimal binder systems and reactive paths for true net-shape AM without residual porosity. | Advanced lightweight ceramic armor and extreme-temperature hypersonic leading edges. | **High**: Liquid slurries or polymer-bound filaments must be carefully engineered to distribute sintering aids homogeneously. | 11 | 11 |
| **12. Ambient-Pressure Routes to Extreme-Pressure Phases** | Synthesizing thermodynamically metastable high-pressure phases (like high-nitrogen austenitic steels) using ambient-pressure environments. | 1996 (Simmons) for N-steels (simmons1996overviewhighnitrogenalloying pages 2-3); 2017 (Zhang) for general discovery. | **Thermodynamic**: Low solubility of gases in liquids at 1 atm, and difficult kinetic paths to metastable phase formation. | **Settled**: Extreme pressure (e.g., PESR) works reliably. **Contested**: Whether rapid solidification, reactive milling, or plasma processing can adequately trap the phase at 1 atm. | Accessible production of ultra-high-strength, corrosion-resistant steels without dangerous and expensive pressurized vessels. | **High**: Gas atomization or reactive precursor generation provides the extreme kinetic environment needed to trap the phase initially. | 12 | 4 |


*Table: A comprehensive ranking and analysis of twelve long-standing grand challenges in the synthesis and processing of structural metals and ceramics, emphasizing feedstock barriers, historical context, and alignment with Army research objectives.*

### Detailed Challenge Analyses

**Challenge 1: Impurity-Tolerant Alloys and Scrap-Derived Feedstock (Field Rank: 1)**

**(a) Statement:** No general framework exists for designing alloys that reliably tolerate the wide, unpredictable compositional variation inherent in recycled scrap feedstock, a prerequisite for expeditionary and circular manufacturing.

**(b) History:** The problem of tramp elements (Fe in Al, Cu/Sn in steel) is as old as secondary metallurgy itself. Systematic alloy-design approaches for impurity tolerance emerged in the 2010s with circular-economy initiatives. Recent reviews by Pereira (2025–2026) and Yakubov (2024) frame scrap-derived AM feedstock as an open problem (pereira2025aluminumscraprecycling pages 24-27, yakubov2024recycledaluminiumfeedstock pages 6-7, pereira2026scrapselectionand pages 14-17).

**(c) Fundamental barrier:** Thermodynamic—unremovable residual elements form brittle intermetallics (e.g., β-Al₅FeSi) whose phase equilibria shift unpredictably with variable composition (pereira2025aluminumscraprecycling pages 24-27).

**(d) Settled vs. contested:** It is settled that dilution and sorting help, and that Mn can convert harmful β-Fe phases to benign α-phases in Al. It is contested whether "sponge alloys" with deliberately broadened composition windows can achieve aerospace-grade properties, and whether AI-driven charge design can replace tight sorting (pereira2026scrapselectionand pages 14-17, pereira2026scrapselectionand pages 1-4).

**(e) Solution unlocks:** Expeditionary manufacturing from battlefield scrap; dramatically reduced logistics burden for forward-deployed units; circular defense supply chains.

**(f) Feedstock lever:** Absolute—the feedstock *is* the source of variation.

**(g) Lab fit (Rank 7):** Moderate. The ultrasonic atomizer could re-atomize scrap Al alloys with deliberately spiked impurity levels. A nine-month STIR study could use Bayesian optimization to map the impurity-tolerance landscape of a model Al-Si system with systematically varied Fe and Cu content, measuring cracking susceptibility and hardness as a function of tramp-element concentration.

---

**Challenge 2: Unprintable Alloys and a General Theory of Printability (Field Rank: 2)**

**(a) Statement:** Most high-performance engineering alloys (high-strength 2xxx/7xxx Al, high-γ′ Ni superalloys) cannot be additively manufactured without severe cracking, and no general, physics-based theory of printability exists to guide alloy design across composition space (liu2024alloydesignfor pages 18-19, liu2024alloydesignfor pages 1-3).

**(b) History:** The problem was implicitly recognized when AM of metals began in the 2000s. Mukherjee and DebRoy (2016) provided the first explicit quantitative printability framework based on scaling analysis (doi:10.1038/srep19717) (mukherjee2016printabilityofalloys pages 1-2). Liu et al. (2024) showed that conventional weldability criteria fail for L-PBF (liu2024alloydesignfor pages 10-11). Sheikh et al. (2025) introduced computational printability maps coupling composition and process parameters (sheikh2025highthroughputalloyand pages 1-3). Taheri-Mousavi et al. (2026) demonstrated Bayesian-optimized alloy design for crack-free high-strength Al (taheri‐mousavi2026additivelymanufacturablehigh‐strength pages 1-4).

**(c) Fundamental barrier:** Coupled thermodynamic/kinetic—the solidification range, segregation behavior, and residual stress all depend nonlinearly on composition, cooling rate, and thermal gradient simultaneously (sheikh2025highthroughputalloyand pages 1-3, taheri‐mousavi2026additivelymanufacturablehigh‐strength pages 7-9).

**(d) Settled vs. contested:** Settled: weldability ≠ printability; boron and high Al+Ti in Ni superalloys promote cracking. Contested: whether a universal scaling law exists or whether empirical ML maps are the best achievable theory (liu2024alloydesignfor pages 18-19, liu2024alloydesignfor pages 10-11).

**(e) Solution unlocks:** Direct printing of high-strength airframe alloys (Al 7075), next-gen turbine alloys, and armor steels without costly post-processing.

**(f) Feedstock lever:** Yes—alloy chemistry dictates solidification range and cracking susceptibility, and must be engineered at the powder stage.

---

**Challenge 3: Nanoparticle and Oxide Dispersion in Liquid Metals (Field Rank: 3)**

**(a) Statement:** Achieving homogeneous, agglomeration-free dispersion of nanoscale ceramic or oxide particles within a metallic melt pool remains unsolved despite decades of effort, limiting exploitation of profound grain refinement and dispersion strengthening (yang2021nanoparticletracingduring pages 2-3, yang2021nanoparticletracingduring pages 1-2).

**(b) History:** Oxide-dispersion-strengthened (ODS) alloys date to the 1960s (mechanical alloying by Benjamin at INCO). AM-specific nanoparticle dispersion was demonstrated by Lin et al. (2019, doi:10.1038/s41467-019-12047-2) achieving 1 GPa yield strength in Al-TiC. Yang et al. (2021) traced nanoparticle kinematics in L-PBF of ODS steels (yang2021nanoparticletracingduring pages 12-13). Wang et al. (2025) introduced amorphous nanoparticle dispersion hardening.

**(c) Fundamental barrier:** Interfacial/transport—van der Waals attraction drives agglomeration on timescales shorter than melt-pool residence time; Marangoni convection redistributes particles unpredictably (yang2021nanoparticletracingduring pages 2-3, shi2019controllingparticlemetalinteractions pages 1-2).

**(d) Settled vs. contested:** Settled: nanoparticles cause dramatic grain refinement and strengthening. Contested: whether agglomeration can be controlled without external fields, and what the optimal powder decoration method is (michi2022towardshightemperatureapplications pages 14-16).

**(e) Solution unlocks:** Ultra-high-temperature ODS alloys for hypersonic leading edges and propulsion; printable high-strength Al composites for lightweight armor.

**(f) Feedstock lever:** Yes—decorating/functionalizing powder feedstock with nanoparticles before melting is the primary control point.

---

**Challenge 4: High-Temperature Aluminum Alloys via Rapid Solidification (Field Rank: 4)**

**(a) Statement:** Rapidly solidified aluminum alloys with high-volume-fraction thermally stable intermetallics (Al-Fe, Al-Ce, Al-Er-Zr) demonstrated exceptional 200–450°C performance in the 1980s but never achieved commercial viability due to geometric constraints of powder consolidation; additive manufacturing may finally unlock this potential (michi2022towardshightemperatureapplications pages 36-37, michi2022towardshightemperatureapplications pages 3-4, michi2022towardshightemperatureapplications pages 1-3).

**(b) History:** Rapidly solidified Al-Fe alloys were developed in the early 1980s (Adam 1981, Levi & Mehrabian 1982, Skinner et al. 1986). AM high-temperature Al reviews appeared from 2022 (Michi et al., doi:10.1080/09506608.2021.1951580) (michi2022towardshightemperatureapplications pages 3-4). Taheri-Mousavi et al. (2026) achieved 395 MPa tensile strength at 400°C in Al-Er-Zr-Y-Yb-Ni (taheri‐mousavi2026additivelymanufacturablehigh‐strength pages 1-4).

**(c) Fundamental barrier:** Kinetic—solute trapping during rapid solidification is essential but subsequent thermal cycles during AM layer-by-layer building drive coarsening and decomposition of metastable phases (michi2022towardshightemperatureapplications pages 37-38, taheri‐mousavi2026additivelymanufacturablehigh‐strength pages 1-4).

**(d) Settled vs. contested:** Settled: AM cooling rates enable extreme supersaturation. Contested: how to simultaneously maximize printability (avoid cracking) and high-temperature strength (maximize L1₂ volume fraction) (taheri‐mousavi2026additivelymanufacturablehigh‐strength pages 7-9).

**(e) Solution unlocks:** Lightweight vehicle structures and engine components operating at 200–400°C; replacing Ti and Ni alloys for significant weight savings.

**(f) Feedstock lever:** Absolute—the ultrasonic atomizer can produce custom Al alloy powders with precisely controlled compositions inaccessible via commercial powder suppliers.

**This is the highest-fit challenge for this lab (Lab/BAA Rank: 1).** The AMAZEMET rePowder ultrasonic atomizer with induction melting (≤1300°C) is ideally suited for Al-based alloy exploration. A nine-month STIR study could: (i) atomize 5–10 compositions in the Al-Er-Zr-Ni system using Bayesian optimization to navigate the printability-vs-strength tradeoff; (ii) characterize metastable phase formation by XRD and SEM/EBSD as a function of ultrasonic frequency and superheat; (iii) measure hardness retention after controlled aging at 300–400°C. The decisive measurement is retained Vickers hardness after 8 h at 400°C versus as-atomized hardness, plotted against composition.

---

**Challenge 5: Oxide Films and Interstitials in Reactive-Metal Powders (Field Rank: 5)**

**(a) Statement:** Native oxide films and chemisorbed moisture on reactive metal powders (Al, Mg, Ti) persist through consolidation, inhibiting metallurgical bonding and creating porosity, inclusions, and ductility loss (anderson2001determiningtherole pages 1-2, hryha2018surfaceoxidestate pages 1-2, yakubov2024recycledaluminiumfeedstock pages 6-7).

**(b) History:** Anderson and Foley (2001) at Ames Lab showed that gas-atomized reactive-solidified (GARS) Al powder had thinner oxide films and improved sintering (doi:10.1002/sia.1087) (anderson2001determiningtherole pages 1-2). Hryha et al. (2018) provided the first comprehensive XPS-based overview of powder surface oxide evolution during AM (hryha2018surfaceoxidestate pages 1-2). Leung et al. (2019) used synchrotron imaging to show oxide-film-promoted pore growth in situ during L-PBF (doi:10.1016/j.actamat.2018.12.027).

**(c) Fundamental barrier:** Interfacial/thermodynamic—extremely negative free energies of oxide formation (ΔG_f for Al₂O₃ ≈ −1580 kJ/mol) make oxide-free surfaces thermodynamically impossible under any realistic handling condition (popov2021powderbedfusion pages 4-6).

**(d) Settled vs. contested:** Settled: oxide films degrade ductility and cause porosity. Contested: whether oxide remnants can be deliberately converted into beneficial dispersoids (e.g., in-situ ODS) rather than merely tolerated (anderson2001determiningtherole pages 1-2).

**(e) Solution unlocks:** Defect-free AM of reactive metals for lightweight armor and vehicle structures.

**(f) Feedstock lever:** High—the atomization atmosphere, cooling rate, and powder handling protocol dictate oxide film thickness and composition.

**Lab fit (Rank 2):** The AMAZEMET atomizer operates under Ar or He, providing direct control over oxide formation. A STIR study could systematically vary atmosphere purity and characterize oxide thickness by XPS as a function of atomization conditions.

---

**Challenge 6: Particle-Solidification Front Interactions (Field Rank: 6)**

**(a) Statement:** Predicting whether an advancing solidification front will push or engulf secondary particles and droplets remains semi-empirical, limiting rational design of in-situ composites and grain-refined microstructures (meijer2025frozencheerioseffect pages 9-11, schaffer2009l2dropletinteraction pages 1-2, shi2019controllingparticlemetalinteractions pages 2-3).

**(b) History:** Foundational models by Uhlmann, Chernov, and Stefanescu (1960s–1988); Shangguan et al. (1992) formalized the analytical framework. Meijer et al. (2025) provided the most recent experimental-theoretical analysis of the "Frozen Cheerios effect" (doi:10.1103/PhysRevFluids.10.034002) (meijer2025frozencheerioseffect pages 18-19, meijer2025frozencheerioseffect pages 12-14).

**(c) Fundamental barrier:** Interfacial/kinetic—the critical engulfment velocity V_crit depends on disjoining pressure, thermal conductivity mismatch, and particle size, with scaling ℓ_int ∝ (V − V_crit)^{−1/2} near the transition (meijer2025frozencheerioseffect pages 12-14).

**(d) Settled vs. contested:** Settled: a critical velocity governs the transition. Contested: behavior of nanoscale particles under extreme AM thermal gradients (10⁵–10⁶ K/s) and whether existing models apply (schaffer2009l2dropletinteraction pages 1-2).

---

**Challenge 7: Retaining Rapidly Solidified Metastable Structures Through Consolidation (Field Rank: 7)**

**(a) Statement:** The extraordinary non-equilibrium phases created by rapid solidification (metallic glasses, supersaturated solid solutions, metastable intermetallics) are progressively destroyed by the thermal cycles inherent in layer-by-layer AM consolidation (taheri‐mousavi2026additivelymanufacturablehigh‐strength pages 1-4, michi2022towardshightemperatureapplications pages 37-38).

**(b) History:** Recognized since the 1980s rapid-solidification era (Mehrabian 1982). The cold-crucible ultrasonic atomization method by Żrodowski et al. (2021) demonstrated retention of amorphous structure in sub-50 μm AMZ4 metallic glass powder (doi:10.3390/ma14102541) (zrodowski2021novelcoldcrucible pages 1-3).

**(c) Fundamental barrier:** Kinetic—thermal activation during remelting or solid-state processing drives the system toward equilibrium phases.

---

**Challenge 8: Reactive Sintering and Synthesis of Metals and In-Situ Composites (Field Rank: 8)**

**(a) Statement:** Self-propagating high-temperature synthesis (SHS) can produce intermetallics and composites with minimal energy input, but controlling the violent, transient reactions to achieve full density and phase purity without external pressure remains fundamentally unsolved (yang2019mechanismofselfpropagating pages 1-2, pampuch1997somefundamentalversus pages 8-9, riley2002self‐propagatinghigh‐temperaturesynthesis pages 1-2).

**(b) History:** SHS was developed by Merzhanov and Borovinskaya in the late 1960s, with the landmark publication "A new class of combustion processes" in 1975 (yang2019mechanismofselfpropagating pages 9-9). Riley et al. (2002) used ultra-high-speed neutron diffraction to study Ti₃SiC₂ SHS mechanisms (doi:10.1111/j.1151-2916.2002.tb00474.x) (riley2002self‐propagatinghigh‐temperaturesynthesis pages 1-2). Pampuch (1997) analyzed fundamental vs. practical aspects (doi:10.1016/s0167-2738(97)00388-3) (pampuch1997somefundamentalversus pages 8-9).

**(c) Fundamental barrier:** Transport/thermodynamic—diffusional barriers from product layers, and the requirement for positive thermal feedback (heat release must exceed losses) constrain ignition, propagation, and conversion completeness (pampuch1997somefundamentalversus pages 4-6, pampuch1997somefundamentalversus pages 2-4).

**(d) Settled vs. contested:** Settled: SHS produces fine, high-purity powders efficiently. Contested: whether simultaneous reaction and densification can be achieved without hot pressing (riley2002self‐propagatinghigh‐temperaturesynthesis pages 1-2).

**(e) Solution unlocks:** Low-energy, field-expedient manufacturing of refractory intermetallics (NiAl, TiAl, Ti₃SiC₂) for armor and high-temperature applications.

**(f) Feedstock lever:** Absolute—the reaction depends entirely on the intimate mixing, particle size, and stoichiometry of the elemental powder feedstock.

**Lab fit (Rank 3):** The program manager explicitly expressed interest in reactive sintering. While the BYU atomizer cannot melt refractory metals directly, it can produce Al-based reactive precursor powders (e.g., Al + Ni or Al + Ti elemental blends). A STIR study could: atomize Al-Ni powder blends with controlled stoichiometry, characterize in-situ NiAl formation during DSC heating, and map reaction onset temperature vs. particle size and mixing homogeneity using Bayesian optimization.

---

**Challenge 9: Composition-Space Bottleneck for AM Alloy Discovery (Field Rank: 9)**

**(a) Statement:** The multi-dimensional alloy composition and processing parameter space for AM is too vast for traditional one-at-a-time experimentation, creating a bottleneck that autonomous methods are beginning to address but have not solved for structural metals.

**(b) History:** Accelerated by the Materials Genome Initiative (2011) and Bayesian optimization frameworks (2014–present). Tom et al. (2024) reviewed self-driving laboratories comprehensively (doi:10.1021/acs.chemrev.4c00055).

**(c) Fundamental barrier:** Measurement—the experimental throughput of synthesize-test cycles is orders of magnitude slower than computational screening.

---

**Challenge 10: Fine and Cohesive Powders (Field Rank: 10)**

**(a) Statement:** Powders finer than ~20 μm offer superior resolution and melting characteristics but are rendered unprintable by dominant interparticle cohesive forces (van der Waals, capillary, electrostatic) that prevent uniform spreading (gibbons2024metalpowderfeedstock pages 3-5, zrodowski2021novelcoldcrucible pages 1-3, balbaa2021roleofpowder pages 4-8).

**(b) History:** A longstanding PM issue. Balbaa et al. (2021) quantified size effects in AlSi10Mg L-PBF (doi:10.1016/j.addma.2020.101630) (balbaa2021roleofpowder pages 1-4). Żrodowski et al. (2021) showed the granular bond number BN = F_i/F_g as the governing dimensionless group (zrodowski2021novelcoldcrucible pages 1-3).

**(c) Fundamental barrier:** Interfacial—van der Waals attraction accounts for 80–90% of interparticle forces and scales unfavorably as particle size decreases (zrodowski2021novelcoldcrucible pages 1-3).

---

**Challenge 11: Dense Non-Oxide Ceramic Feedstock (Field Rank: 11)**

**(a) Statement:** Formulating non-oxide ceramics (SiC, B₄C, Si₃N₄) into feedstocks that can be additively manufactured and sintered to full density without decomposition or oxidation remains an open challenge.

**(b) History:** Colloidal processing reviewed by Franks et al. (2017, doi:10.1111/jace.14705). Cramer et al. (2025) demonstrated vat photopolymerization of Si₃N₄ slurries.

**(c) Fundamental barrier:** Thermodynamic/transport—covalent bonding, ultra-high melting points, and decomposition before melting necessitate sintering aids that can compromise properties.

---

**Challenge 12: Ambient-Pressure Routes to Extreme-Pressure Phases (Field Rank: 12)**

**(a) Statement:** Phases normally accessible only under extreme pressure (e.g., high-nitrogen austenitic steels with >1 wt.% N) could transform structural materials if synthesized at ambient pressure through rapid solidification, reactive milling, or plasma processing (simmons1996overviewhighnitrogenalloying pages 2-3, simmons1996overviewhighnitrogenalloying pages 1-2).

**(b) History:** Simmons (1996) provided the landmark review of high-nitrogen steels (doi:10.1016/0921-5093(95)09991-3), noting that nitrogen solubility in liquid Fe at 1 atm is only 0.045 wt.% at 1600°C (simmons1996overviewhighnitrogenalloying pages 1-2). Pressurized electroslag remelting (PESR) became commercial for 20-ton ingots at up to 4.2 MPa (simmons1996overviewhighnitrogenalloying pages 2-3). Mechanical alloying in nitrogen can produce >1 wt.% N in Fe-18Cr-8Ni after 100 h milling (simmons1996overviewhighnitrogenalloying pages 3-5).

**(c) Fundamental barrier:** Thermodynamic—nitrogen solubility follows Sievert's law (∝ √P_N₂), making atmospheric-pressure retention of high-N phases extremely difficult without kinetic trapping (simmons1996overviewhighnitrogenalloying pages 1-2).

**(d) Settled vs. contested:** Settled: PESR works. Contested: whether rapid solidification or reactive powder routes can reliably trap >1 wt.% N at 1 atm and retain the phase through service temperatures (simmons1996overviewhighnitrogenalloying pages 9-10, simmons1996overviewhighnitrogenalloying pages 6-7).

**(e) Solution unlocks:** Ultra-high-strength, nickel-free, corrosion-resistant stainless steels without expensive pressure vessels.

**Lab fit (Rank 4):** This challenge maps directly to BAA Thrust 1 ("routes to phases previously accessible only via extreme pressures"). While the current induction furnace cannot melt steel, the fundamental science of kinetic trapping could be studied in lower-melting model systems (e.g., Al-N or reactive nitride formation in Al alloys) using the ultrasonic atomizer under nitrogen atmosphere.

---

## 3. Rankings and Strategic Assessment

### By Importance to the Field
1. Impurity-tolerant alloys / scrap feedstock
2. Unprintable alloys / general printability theory
3. Nanoparticle & oxide dispersion in liquid metals
4. High-temperature aluminum
5. Oxide films in reactive-metal powders
6. Particle-solidification front interactions
7. Retaining metastable structures
8. Reactive sintering of metals
9. Composition-space bottleneck
10. Fine, cohesive powders
11. Dense non-oxide ceramic feedstock
12. Ambient-pressure extreme-pressure phases

### By Fit to ARL-BAA-0013 and This Lab
1. **High-temperature aluminum** (perfect match: ultrasonic atomizer + Al alloys + Bayesian optimization)
2. **Oxide films in reactive-metal powders** (atmosphere control on atomizer, XPS characterization)
3. **Reactive sintering of metals** (PM explicitly interested; Al-based reactive precursors feasible)
4. **Ambient-pressure routes** (Thrust 1 alignment; model systems in Al-N possible)
5. Composition-space bottleneck (SDL expertise, but PM warned: SDL is tool not topic)
6. Retaining metastable structures (atomizer provides rapid solidification)
7. Impurity-tolerant alloys (can atomize scrap Al)
8. Unprintable alloys / printability theory (partner L-PBF needed)
9. Particle-solidification front interactions (characterization-heavy)
10. Nanoparticle dispersion (would need powder decoration capability)
11. Dense non-oxide ceramics (outside temperature range)
12. Fine cohesive powders (more engineering than fundamental science)

### What Program Managers Have Probably Seen Too Often
- Machine-learning-driven alloy discovery as the headline (PM explicitly said SDL is tool not topic)
- External-field control of the L-PBF melt pool (PM explicitly called this incremental)
- Another AlSi10Mg process optimization study
- Computational printability maps without experimental validation

### Under-Explored Ideas That Would Stand Out
- **Reactive synthesis through the atomizer**: Using the ultrasonic atomizer to create intimately mixed reactive Al-Ni or Al-Ti precursor powders and studying in-situ intermetallic formation during consolidation—this directly answers the PM's interest in reactive sintering and is feedstock-centric
- **Oxide-as-dispersoid**: Deliberately engineering the native oxide film on atomized Al powder as an in-situ ODS precursor rather than treating it as a contaminant
- **Kinetic trapping of metastable phases in Al under controlled atmosphere**: Using nitrogen or reactive gas during ultrasonic atomization to trap non-equilibrium nitride phases in Al at ambient pressure (Thrust 1 alignment)
- **Impurity-landscape mapping**: Bayesian optimization over the Fe-Cu-Si impurity space in recycled Al to find composition windows where tramp elements are rendered benign

---

## 4. Recommended Proposal Focus

**Primary proposal (highest lab fit + PM interest + BAA alignment):**

**"Reactive Feedstock Design for High-Temperature Aluminum Alloys via Autonomous Ultrasonic Atomization"**

*Overarching challenge:* High-temperature aluminum alloys with thermally stable intermetallics were demonstrated in the 1980s but never commercialized because powder consolidation destroyed metastable phases. Additive manufacturing offers a new path, but the coupled printability-vs-strength optimization across multi-component composition space remains unsolved.

*Three-year research question:* Can autonomous, Bayesian-optimized ultrasonic atomization systematically discover Al alloy compositions that simultaneously maximize metastable L1₂ phase retention and minimize hot-cracking susceptibility, thereby closing the 40-year gap between rapidly solidified powder promise and structural deployment?

*Nine-month STIR study ($60k, labor only):*
1. Atomize 8–12 compositions in the Al-Er-Zr-Ni system on the existing AMAZEMET rePowder atomizer under argon
2. Characterize each batch by XRD (phase identification), SEM/EBSD (grain structure), and microhardness
3. Age samples at 300°C and 400°C for 8 h; re-measure hardness
4. Use Bayesian optimization (existing software) to select next compositions based on the multi-objective: maximize aged hardness, minimize cracking indicator (from Scheil calculations via Thermo-Calc)
5. **Decisive measurement:** Retained Vickers hardness at 400°C/8h normalized to as-atomized hardness, as a function of composition—this single metric captures both metastable phase formation (atomization) and thermal stability (aging)

*BAA thrust alignment:* Thrust 1 (phase transformations—exploiting rapid solidification to access metastable L1₂ phases) and Thrust 2 (advanced processing—ultrasonic atomization as a novel means of powder production enabling new alloy chemistries).

---

## 5. Twenty-Five Most Important Papers to Read in Full

| # | Citation | DOI | Relevance |
|---|---------|-----|-----------|
| 1 | Michi et al. (2022) "Towards high-temperature applications of aluminium alloys enabled by additive manufacturing" *Int. Mater. Rev.* 67:298–345 | 10.1080/09506608.2021.1951580 | Definitive review of high-T Al alloys for AM |
| 2 | Liu et al. (2024) "Alloy design for laser powder bed fusion additive manufacturing: a critical review" *Int. J. Extreme Manuf.* 6:022002 | 10.1088/2631-7990/ad1657 | Comprehensive printability and alloy design review |
| 3 | Mukherjee et al. (2016) "Printability of alloys for additive manufacturing" *Sci. Rep.* 6:19717 | 10.1038/srep19717 | First quantitative printability framework |
| 4 | Taheri-Mousavi et al. (2026) "Additively manufacturable high-strength aluminum alloys..." *Adv. Mater.* 38(4) | 10.1002/adma.202509507 | State-of-art Al-Er-Zr-Y-Yb-Ni alloy by BO+ICME |
| 5 | Lin et al. (2019) "Aluminum with dispersed nanoparticles by laser additive manufacturing" *Nat. Commun.* 10 | 10.1038/s41467-019-12047-2 | Landmark: 1 GPa yield strength Al-TiC nanocomposite |
| 6 | Wang et al. (2025) "Dispersion hardening using amorphous nanoparticles deployed via additive manufacturing" *Nat. Commun.* 16 | 10.1038/s41467-025-58893-1 | Novel amorphous nanoparticle strategy |
| 7 | Anderson & Foley (2001) "Determining the role of surfaces and interfaces in PM processing of Al alloy powders" *Surf. Interface Anal.* 31:599–608 | 10.1002/sia.1087 | Foundational: oxide films control Al powder consolidation |
| 8 | Leung et al. (2019) "The effect of powder oxidation on defect formation in laser additive manufacturing" *Acta Mater.* 166:294–305 | 10.1016/j.actamat.2018.12.027 | In-situ synchrotron imaging of oxide-promoted pores |
| 9 | Simmons (1996) "Overview: high-nitrogen alloying of stainless steels" *Mater. Sci. Eng. A* 207:159–169 | 10.1016/0921-5093(95)09991-3 | Definitive review of N solubility, PESR, PM routes |
| 10 | Pampuch (1997) "Some fundamental versus practical aspects of SHS" *Solid State Ionics* 101–103:899–907 | 10.1016/s0167-2738(97)00388-3 | Critical analysis of SHS fundamentals and limitations |
| 11 | Riley et al. (2002) "Self-propagating high-temperature synthesis of Ti₃SiC₂" *J. Am. Ceram. Soc.* 85:2417–2424 | 10.1111/j.1151-2916.2002.tb00474.x | Neutron diffraction of SHS reaction mechanisms |
| 12 | Zhang et al. (2020) "Grain refinement of alloys in fusion-based AM processes" *Metall. Mater. Trans. A* 51:4341–4359 | 10.1007/s11661-020-05880-4 | Comprehensive review of nucleant strategies in AM |
| 13 | Shi et al. (2019) "Controlling particle/metal interactions in MMCs during solidification" *Metall. Mater. Trans. A* 50:3736–3747 | 10.1007/s11661-019-05307-9 | Viscosity/cooling-rate control of particle capture |
| 14 | Meijer et al. (2025) "Frozen Cheerios effect: particle-particle interaction induced by an advancing solidification front" *Phys. Rev. Fluids* 10:034002 | 10.1103/PhysRevFluids.10.034002 | Modern theory of pushing/engulfment with scaling laws |
| 15 | Schaffer et al. (2009) "L2 droplet interaction with α-Al during solidification" *Acta Mater.* 57:2887–2895 | 10.1016/j.actamat.2009.02.041 | Droplet pushing/engulfment in monotectic alloys |
| 16 | Sheikh et al. (2025) "High-throughput alloy and process design for metal AM" *npj Comput. Mater.* | 10.48550/arxiv.2304.04149 | Computational printability maps with deep learning |
| 17 | Żrodowski et al. (2021) "Novel cold crucible ultrasonic atomization powder production method for 3D printing" *Materials* 14:2541 | 10.3390/ma14102541 | Ultrasonic atomization for novel alloys including metallic glasses |
| 18 | Yakubov et al. (2024) "Recycled aluminium feedstock in metal additive manufacturing" *Heliyon* 10:e27243 | 10.1016/j.heliyon.2024.e27243 | Review of scrap-to-AM feedstock challenges |
| 19 | Balbaa et al. (2021) "Role of powder particle size on L-PBF processability of AlSi10Mg" *Addit. Manuf.* 37:101630 | 10.1016/j.addma.2020.101630 | Fine vs. coarse powder effects on printability |
| 20 | Gibbons et al. (2024) "Metal powder feedstock evaluation and management for PBF" *Prog. Addit. Manuf.* 9:805–833 | 10.1007/s40964-023-00484-x | Comprehensive powder characterization review |
| 21 | Tom et al. (2024) "Self-Driving Laboratories for Chemistry and Materials Science" *Chem. Rev.* 124:9633–9732 | 10.1021/acs.chemrev.4c00055 | Definitive SDL review (for methodology, not as topic) |
| 22 | Deschamps et al. (2022) "Design of in situ metal matrix composites produced by powder metallurgy" *Metals* 12:2073 | 10.3390/met12122073 | Critical review of in-situ MMC design |
| 23 | Yang et al. (2021) "Nanoparticle tracing during LPBF of ODS steels" *Materials* 14:3463 | 10.3390/ma14133463 | Phase-field + nanoparticle kinematics simulation |
| 24 | Wahlmann et al. (2021) "Numerical alloy development for AM towards reduced cracking susceptibility" *Crystals* 11:902 | 10.3390/cryst11080902 | CALPHAD-based hot cracking model assessment |
| 25 | Martin et al. (2017) "3D printing of high-strength aluminium alloys" *Nature* 549:365–369 | 10.1038/nature23894 | Landmark: nanoparticle grain refinement enabling 7075/6061 printing [inferred DOI from well-known paper] |

*Note: Paper #25 (Martin et al. 2017) was not directly retrieved in full text but is universally cited as the landmark demonstration of nanoparticle-enabled printing of previously unprintable Al alloys; the DOI is inferred from the well-known Nature publication.*

---

## 6. Summary Recommendation

The strongest white paper for ARL-BAA-0013 from this laboratory would frame the overarching, long-standing challenge as: **the 40-year failure to translate rapidly solidified high-temperature aluminum alloys from laboratory powders to structural components, and the new opportunity that autonomous ultrasonic atomization + additive manufacturing creates to finally solve this problem.** This challenge is genuinely old (1980s), feedstock-centric (the powder is where metastability is created or lost), fundamental (coupled thermodynamic/kinetic barriers in phase stability and solidification cracking), and directly relevant to Army lightweighting needs. The self-driving lab capability accelerates the science but is not the science itself—exactly what the program manager requested.


References

1. (mukherjee2016printabilityofalloys pages 1-2): T. Mukherjee, J. S. Zuback, A. De, and T. DebRoy. Printability of alloys for additive manufacturing. Scientific Reports, Jan 2016. URL: https://doi.org/10.1038/srep19717, doi:10.1038/srep19717. This article has 684 citations and is from a peer-reviewed journal.

2. (sheikh2025highthroughputalloyand pages 1-3): Sofia Sheikh, Brent Vela, Pejman Honarmandi, Peter Morcos, David Shoukr, Abdelrahman Mostafa Kotb, Raymundo Arroyave, Ibrahim Karaman, and Alaa Elwany. High-throughput alloy and process design for metal additive manufacturing. Npj Computational Materials, Apr 2025. URL: https://doi.org/10.48550/arxiv.2304.04149, doi:10.48550/arxiv.2304.04149. This article has 31 citations and is from a peer-reviewed journal.

3. (yang2021nanoparticletracingduring pages 1-2): Yangyiwei Yang, Carlos Doñate-Buendía, Timileyin David Oyedeji, Bilal Gökce, and Bai-Xiang Xu. Nanoparticle tracing during laser powder bed fusion of oxide dispersion strengthened steels. Materials, 14:3463, Jun 2021. URL: https://doi.org/10.3390/ma14133463, doi:10.3390/ma14133463. This article has 29 citations.

4. (michi2022towardshightemperatureapplications pages 14-16): Richard A. Michi, Alex Plotkowski, Amit Shyam, Ryan R. Dehoff, and Sudarsanam Suresh Babu. Towards high-temperature applications of aluminium alloys enabled by additive manufacturing. International Materials Reviews, 67:298-345, Jul 2022. URL: https://doi.org/10.1080/09506608.2021.1951580, doi:10.1080/09506608.2021.1951580. This article has 382 citations and is from a domain leading peer-reviewed journal.

5. (michi2022towardshightemperatureapplications pages 3-4): Richard A. Michi, Alex Plotkowski, Amit Shyam, Ryan R. Dehoff, and Sudarsanam Suresh Babu. Towards high-temperature applications of aluminium alloys enabled by additive manufacturing. International Materials Reviews, 67:298-345, Jul 2022. URL: https://doi.org/10.1080/09506608.2021.1951580, doi:10.1080/09506608.2021.1951580. This article has 382 citations and is from a domain leading peer-reviewed journal.

6. (taheri‐mousavi2026additivelymanufacturablehigh‐strength pages 25-28): S. Mohadeseh Taheri‐Mousavi, Michael Xu, Florian Hengsbach, Clay Houser, Zhaoxuan Ge, Benjamin Glaser, Shaolou Wei, Mirko Schaper, James M. LeBeau, Greg B. Olson, and A. John Hart. Additively manufacturable high‐strength aluminum alloys with coarsening‐resistant microstructures achieved via rapid solidification. Advanced Materials, Oct 2026. URL: https://doi.org/10.1002/adma.202509507, doi:10.1002/adma.202509507. This article has 17 citations and is from a highest quality peer-reviewed journal.

7. (meijer2025frozencheerioseffect pages 18-19): Jochem G. Meijer, Vincent Bertin, and Detlef Lohse. Frozen cheerios effect: particle-particle interaction induced by an advancing solidification front. Physical Review Fluids, Mar 2025. URL: https://doi.org/10.1103/physrevfluids.10.034002, doi:10.1103/physrevfluids.10.034002. This article has 10 citations and is from a peer-reviewed journal.

8. (schaffer2009l2dropletinteraction pages 1-2): P.L. Schaffer, R.H. Mathiesen, and L. Arnberg. L2 droplet interaction with α-al during solidification of hypermonotectic al–8 wt.% bi alloys. Acta Materialia, 57:2887-2895, Jun 2009. URL: https://doi.org/10.1016/j.actamat.2009.02.041, doi:10.1016/j.actamat.2009.02.041. This article has 71 citations and is from a highest quality peer-reviewed journal.

9. (anderson2001determiningtherole pages 1-2): Iver E. Anderson and James C. Foley. Determining the role of surfaces and interfaces in the powder metallurgy processing of aluminum alloy powders. Surface and Interface Analysis, 31:599-608, Jul 2001. URL: https://doi.org/10.1002/sia.1087, doi:10.1002/sia.1087. This article has 74 citations and is from a peer-reviewed journal.

10. (hryha2018surfaceoxidestate pages 1-2): E Hryha, R Shvab, H Gruber, A Leicht, and L Nyborg. Surface oxide state on metal powder and its changes during additive manufacturing: an overview. Unknown journal, 2018.

11. (yang2019mechanismofselfpropagating pages 1-2): Pan Yang, Guoqing Xiao, Donghai Ding, Yun Ren, Zhongwei Zhang, Shoulei Yang, and Wei Zhang. Mechanism of self-propagating high-temperature synthesis of alb2–al2o3 composite powders. Refractories and Industrial Ceramics, 60:46-54, May 2019. URL: https://doi.org/10.1007/s11148-019-00307-z, doi:10.1007/s11148-019-00307-z. This article has 8 citations and is from a peer-reviewed journal.

12. (yang2019mechanismofselfpropagating pages 9-9): Pan Yang, Guoqing Xiao, Donghai Ding, Yun Ren, Zhongwei Zhang, Shoulei Yang, and Wei Zhang. Mechanism of self-propagating high-temperature synthesis of alb2–al2o3 composite powders. Refractories and Industrial Ceramics, 60:46-54, May 2019. URL: https://doi.org/10.1007/s11148-019-00307-z, doi:10.1007/s11148-019-00307-z. This article has 8 citations and is from a peer-reviewed journal.

13. (yakubov2024recycledaluminiumfeedstock pages 6-7): Vladislav Yakubov, Halsey Ostergaard, Shishira Bhagavath, Chu Lun Alex Leung, James Hughes, Evren Yasa, Mani Khezri, Sandra K. Löschke, Qing Li, and Anna Paradowska. Recycled aluminium feedstock in metal additive manufacturing: a state of the art review. Heliyon, Mar 2024. URL: https://doi.org/10.1016/j.heliyon.2024.e27243, doi:10.1016/j.heliyon.2024.e27243. This article has 43 citations.

14. (pereira2026scrapselectionand pages 14-17): Antonio Clareti Pereira. Scrap selection and charge design for foundry alloys: a critical review of classification criteria, metallurgical constraints, and industrial practices. Journal International Review of Research Studies, 1:1-52, Aug 2026. URL: https://doi.org/10.66104/f577ny49, doi:10.66104/f577ny49. This article has 0 citations.

15. (balbaa2021roleofpowder pages 4-8): M.A. Balbaa, A. Ghasemi, E. Fereiduni, M.A. Elbestawi, S.D. Jadhav, and J.-P. Kruth. Role of powder particle size on laser powder bed fusion processability of alsi10mg alloy. Additive Manufacturing, 37:101630, Jan 2021. URL: https://doi.org/10.1016/j.addma.2020.101630, doi:10.1016/j.addma.2020.101630. This article has 249 citations and is from a highest quality peer-reviewed journal.

16. (astarita2026powderspreadingand pages 12-14): A. Astarita. Powder spreading and layer deposition in metal powder bed fusion. ArXiv, Jun 2026. URL: https://doi.org/10.48550/arxiv.2606.22989, doi:10.48550/arxiv.2606.22989. This article has 0 citations.

17. (simmons1996overviewhighnitrogenalloying pages 2-3): J.W. Simmons. Overview: high-nitrogen alloying of stainless steels. Materials Science and Engineering A-structural Materials Properties Microstructure and Processing, 207:159-169, Mar 1996. URL: https://doi.org/10.1016/0921-5093(95)09991-3, doi:10.1016/0921-5093(95)09991-3. This article has 1063 citations.

18. (pereira2025aluminumscraprecycling pages 24-27): Antonio Clareti Pereira. Aluminum scrap recycling for foundry alloys: review of technological advances and circular economy challenges. Revista DCS, 22:e3867, Nov 2025. URL: https://doi.org/10.54899/dcs.v22i84.3867, doi:10.54899/dcs.v22i84.3867. This article has 4 citations.

19. (pereira2026scrapselectionand pages 1-4): Antonio Clareti Pereira. Scrap selection and charge design for foundry alloys: a critical review of classification criteria, metallurgical constraints, and industrial practices. Journal International Review of Research Studies, 1:1-52, Aug 2026. URL: https://doi.org/10.66104/f577ny49, doi:10.66104/f577ny49. This article has 0 citations.

20. (liu2024alloydesignfor pages 18-19): Zhuangzhuang Liu, Qihang Zhou, Xiaokang Liang, Xiebin Wang, Guichuan Li, Kim Vanmeensel, and Jianxin Xie. Alloy design for laser powder bed fusion additive manufacturing: a critical review. International Journal of Extreme Manufacturing, 6:022002, Jan 2024. URL: https://doi.org/10.1088/2631-7990/ad1657, doi:10.1088/2631-7990/ad1657. This article has 169 citations.

21. (liu2024alloydesignfor pages 1-3): Zhuangzhuang Liu, Qihang Zhou, Xiaokang Liang, Xiebin Wang, Guichuan Li, Kim Vanmeensel, and Jianxin Xie. Alloy design for laser powder bed fusion additive manufacturing: a critical review. International Journal of Extreme Manufacturing, 6:022002, Jan 2024. URL: https://doi.org/10.1088/2631-7990/ad1657, doi:10.1088/2631-7990/ad1657. This article has 169 citations.

22. (liu2024alloydesignfor pages 10-11): Zhuangzhuang Liu, Qihang Zhou, Xiaokang Liang, Xiebin Wang, Guichuan Li, Kim Vanmeensel, and Jianxin Xie. Alloy design for laser powder bed fusion additive manufacturing: a critical review. International Journal of Extreme Manufacturing, 6:022002, Jan 2024. URL: https://doi.org/10.1088/2631-7990/ad1657, doi:10.1088/2631-7990/ad1657. This article has 169 citations.

23. (taheri‐mousavi2026additivelymanufacturablehigh‐strength pages 1-4): S. Mohadeseh Taheri‐Mousavi, Michael Xu, Florian Hengsbach, Clay Houser, Zhaoxuan Ge, Benjamin Glaser, Shaolou Wei, Mirko Schaper, James M. LeBeau, Greg B. Olson, and A. John Hart. Additively manufacturable high‐strength aluminum alloys with coarsening‐resistant microstructures achieved via rapid solidification. Advanced Materials, Oct 2026. URL: https://doi.org/10.1002/adma.202509507, doi:10.1002/adma.202509507. This article has 17 citations and is from a highest quality peer-reviewed journal.

24. (taheri‐mousavi2026additivelymanufacturablehigh‐strength pages 7-9): S. Mohadeseh Taheri‐Mousavi, Michael Xu, Florian Hengsbach, Clay Houser, Zhaoxuan Ge, Benjamin Glaser, Shaolou Wei, Mirko Schaper, James M. LeBeau, Greg B. Olson, and A. John Hart. Additively manufacturable high‐strength aluminum alloys with coarsening‐resistant microstructures achieved via rapid solidification. Advanced Materials, Oct 2026. URL: https://doi.org/10.1002/adma.202509507, doi:10.1002/adma.202509507. This article has 17 citations and is from a highest quality peer-reviewed journal.

25. (yang2021nanoparticletracingduring pages 2-3): Yangyiwei Yang, Carlos Doñate-Buendía, Timileyin David Oyedeji, Bilal Gökce, and Bai-Xiang Xu. Nanoparticle tracing during laser powder bed fusion of oxide dispersion strengthened steels. Materials, 14:3463, Jun 2021. URL: https://doi.org/10.3390/ma14133463, doi:10.3390/ma14133463. This article has 29 citations.

26. (yang2021nanoparticletracingduring pages 12-13): Yangyiwei Yang, Carlos Doñate-Buendía, Timileyin David Oyedeji, Bilal Gökce, and Bai-Xiang Xu. Nanoparticle tracing during laser powder bed fusion of oxide dispersion strengthened steels. Materials, 14:3463, Jun 2021. URL: https://doi.org/10.3390/ma14133463, doi:10.3390/ma14133463. This article has 29 citations.

27. (shi2019controllingparticlemetalinteractions pages 1-2): Renhai Shi, Janet M. Meier, and Alan A. Luo. Controlling particle/metal interactions in metal matrix composites during solidification: the role of melt viscosity and cooling rate. Metallurgical and Materials Transactions A, 50:3736-3747, Jun 2019. URL: https://doi.org/10.1007/s11661-019-05307-9, doi:10.1007/s11661-019-05307-9. This article has 32 citations.

28. (michi2022towardshightemperatureapplications pages 36-37): Richard A. Michi, Alex Plotkowski, Amit Shyam, Ryan R. Dehoff, and Sudarsanam Suresh Babu. Towards high-temperature applications of aluminium alloys enabled by additive manufacturing. International Materials Reviews, 67:298-345, Jul 2022. URL: https://doi.org/10.1080/09506608.2021.1951580, doi:10.1080/09506608.2021.1951580. This article has 382 citations and is from a domain leading peer-reviewed journal.

29. (michi2022towardshightemperatureapplications pages 1-3): Richard A. Michi, Alex Plotkowski, Amit Shyam, Ryan R. Dehoff, and Sudarsanam Suresh Babu. Towards high-temperature applications of aluminium alloys enabled by additive manufacturing. International Materials Reviews, 67:298-345, Jul 2022. URL: https://doi.org/10.1080/09506608.2021.1951580, doi:10.1080/09506608.2021.1951580. This article has 382 citations and is from a domain leading peer-reviewed journal.

30. (michi2022towardshightemperatureapplications pages 37-38): Richard A. Michi, Alex Plotkowski, Amit Shyam, Ryan R. Dehoff, and Sudarsanam Suresh Babu. Towards high-temperature applications of aluminium alloys enabled by additive manufacturing. International Materials Reviews, 67:298-345, Jul 2022. URL: https://doi.org/10.1080/09506608.2021.1951580, doi:10.1080/09506608.2021.1951580. This article has 382 citations and is from a domain leading peer-reviewed journal.

31. (popov2021powderbedfusion pages 4-6): Vladimir V. Popov, Maria Luisa Grilli, Andrey Koptyug, Lucyna Jaworska, Alexander Katz-Demyanetz, Damjan Klobčar, Sebastian Balos, Bogdan O. Postolnyi, and Saurav Goel. Powder bed fusion additive manufacturing using critical raw materials: a review. Materials, 14:909, Feb 2021. URL: https://doi.org/10.3390/ma14040909, doi:10.3390/ma14040909. This article has 197 citations.

32. (meijer2025frozencheerioseffect pages 9-11): Jochem G. Meijer, Vincent Bertin, and Detlef Lohse. Frozen cheerios effect: particle-particle interaction induced by an advancing solidification front. Physical Review Fluids, Mar 2025. URL: https://doi.org/10.1103/physrevfluids.10.034002, doi:10.1103/physrevfluids.10.034002. This article has 10 citations and is from a peer-reviewed journal.

33. (shi2019controllingparticlemetalinteractions pages 2-3): Renhai Shi, Janet M. Meier, and Alan A. Luo. Controlling particle/metal interactions in metal matrix composites during solidification: the role of melt viscosity and cooling rate. Metallurgical and Materials Transactions A, 50:3736-3747, Jun 2019. URL: https://doi.org/10.1007/s11661-019-05307-9, doi:10.1007/s11661-019-05307-9. This article has 32 citations.

34. (meijer2025frozencheerioseffect pages 12-14): Jochem G. Meijer, Vincent Bertin, and Detlef Lohse. Frozen cheerios effect: particle-particle interaction induced by an advancing solidification front. Physical Review Fluids, Mar 2025. URL: https://doi.org/10.1103/physrevfluids.10.034002, doi:10.1103/physrevfluids.10.034002. This article has 10 citations and is from a peer-reviewed journal.

35. (zrodowski2021novelcoldcrucible pages 1-3): Łukasz Żrodowski, Rafał Wróblewski, Tomasz Choma, Bartosz Morończyk, Mateusz Ostrysz, Marcin Leonowicz, Wojciech Łacisz, Piotr Błyskun, Jan S. Wróbel, Grzegorz Cieślak, Bartłomiej Wysocki, Cezary Żrodowski, and Karolina Pomian. Novel cold crucible ultrasonic atomization powder production method for 3d printing. Materials, 14:2541, May 2021. URL: https://doi.org/10.3390/ma14102541, doi:10.3390/ma14102541. This article has 70 citations.

36. (pampuch1997somefundamentalversus pages 8-9): R. Pampuch. Some fundamental versus practical aspects of self propagating high-temperature synthesis. Solid State Ionics, pages 899-907, Nov 1997. URL: https://doi.org/10.1016/s0167-2738(97)00388-3, doi:10.1016/s0167-2738(97)00388-3. This article has 28 citations and is from a peer-reviewed journal.

37. (riley2002self‐propagatinghigh‐temperaturesynthesis pages 1-2): Daniel P. Riley, Erich H. Kisi, Thomas C. Hansen, and Alan W. Hewat. Self‐propagating high‐temperature synthesis of ti3sic2: i, ultra‐high‐speed neutron diffraction study of the reaction mechanism. Journal of the American Ceramic Society, 85:2417-2424, Oct 2002. URL: https://doi.org/10.1111/j.1151-2916.2002.tb00474.x, doi:10.1111/j.1151-2916.2002.tb00474.x. This article has 147 citations and is from a domain leading peer-reviewed journal.

38. (pampuch1997somefundamentalversus pages 4-6): R. Pampuch. Some fundamental versus practical aspects of self propagating high-temperature synthesis. Solid State Ionics, pages 899-907, Nov 1997. URL: https://doi.org/10.1016/s0167-2738(97)00388-3, doi:10.1016/s0167-2738(97)00388-3. This article has 28 citations and is from a peer-reviewed journal.

39. (pampuch1997somefundamentalversus pages 2-4): R. Pampuch. Some fundamental versus practical aspects of self propagating high-temperature synthesis. Solid State Ionics, pages 899-907, Nov 1997. URL: https://doi.org/10.1016/s0167-2738(97)00388-3, doi:10.1016/s0167-2738(97)00388-3. This article has 28 citations and is from a peer-reviewed journal.

40. (gibbons2024metalpowderfeedstock pages 3-5): Duncan W. Gibbons, Preyin Govender, and Andre F. van der Merwe. Metal powder feedstock evaluation and management for powder bed fusion: a review of literature, standards, and practical guidelines. Progress in Additive Manufacturing, 9:805-833, Jul 2024. URL: https://doi.org/10.1007/s40964-023-00484-x, doi:10.1007/s40964-023-00484-x. This article has 52 citations and is from a peer-reviewed journal.

41. (balbaa2021roleofpowder pages 1-4): M.A. Balbaa, A. Ghasemi, E. Fereiduni, M.A. Elbestawi, S.D. Jadhav, and J.-P. Kruth. Role of powder particle size on laser powder bed fusion processability of alsi10mg alloy. Additive Manufacturing, 37:101630, Jan 2021. URL: https://doi.org/10.1016/j.addma.2020.101630, doi:10.1016/j.addma.2020.101630. This article has 249 citations and is from a highest quality peer-reviewed journal.

42. (simmons1996overviewhighnitrogenalloying pages 1-2): J.W. Simmons. Overview: high-nitrogen alloying of stainless steels. Materials Science and Engineering A-structural Materials Properties Microstructure and Processing, 207:159-169, Mar 1996. URL: https://doi.org/10.1016/0921-5093(95)09991-3, doi:10.1016/0921-5093(95)09991-3. This article has 1063 citations.

43. (simmons1996overviewhighnitrogenalloying pages 3-5): J.W. Simmons. Overview: high-nitrogen alloying of stainless steels. Materials Science and Engineering A-structural Materials Properties Microstructure and Processing, 207:159-169, Mar 1996. URL: https://doi.org/10.1016/0921-5093(95)09991-3, doi:10.1016/0921-5093(95)09991-3. This article has 1063 citations.

44. (simmons1996overviewhighnitrogenalloying pages 9-10): J.W. Simmons. Overview: high-nitrogen alloying of stainless steels. Materials Science and Engineering A-structural Materials Properties Microstructure and Processing, 207:159-169, Mar 1996. URL: https://doi.org/10.1016/0921-5093(95)09991-3, doi:10.1016/0921-5093(95)09991-3. This article has 1063 citations.

45. (simmons1996overviewhighnitrogenalloying pages 6-7): J.W. Simmons. Overview: high-nitrogen alloying of stainless steels. Materials Science and Engineering A-structural Materials Properties Microstructure and Processing, 207:159-169, Mar 1996. URL: https://doi.org/10.1016/0921-5093(95)09991-3, doi:10.1016/0921-5093(95)09991-3. This article has 1063 citations.

