# Edison job-futurehouse-paperqa3-high: qual_value

Task `698e8688-d095-44de-9cab-9b1f6e06c121`, status success.

<details><summary>Query</summary>

```text
Context. A university materials lab (Brigham Young University, Utah, USA) is choosing which metal
additive manufacturing (AM) parts a new alloy, or a faster way to qualify an alloy and process,
would matter most for. For each part family below we need market numbers: who buys the part
(launch and engine OEMs, satellite makers, aircraft-engine OEMs and their suppliers, airframers,
defense primes, depots and MRO shops, AM service bureaus, startups), units made per year, the price
per part today, the conventional manufacturing route's price and lead time, the material, the
incumbent supplier and process, and how hard qualification is. Give every number with its source,
year and units. When a number is an estimate, say so and show the arithmetic. Prefer primary
sources (company releases, government reports, NASA NTRS, conference papers, SEC filings) over
trade-press summaries, and say when only trade press is available.

Question: what does it cost, and how long does it take, to qualify a new alloy and process for
flight parts made by metal additive manufacturing, and what is a faster qualification worth?
(1) Costs and durations reported for qualifying AM materials and processes: MMPDS A- and B-basis
allowables (lots, heats and specimen counts, cost), NASA-STD-6030 qualified material processes and
part production plans, FAA AC 33.15-3 and AC 20-107-style material specifications, SAE AMS 7000
series, and examples (GE LEAP fuel nozzle, Norsk Titanium on the 787, Aerojet RL10, NASA GRCop-42,
NASA GRX-810, HRL Al 7A77, Scalmalloy, Elementum 6061-RAM2, Al-Ce alloys), often quoted as millions
of dollars and many years; (2) the value of time to market and of schedule (per month of delay) for
aerospace parts, engines and launch vehicles; (3) studies estimating savings from model-based or
data-driven qualification (ICME, NIST, America Makes, ASTM AM CoE, DARPA Open Manufacturing,
AFRL), including 'qualification time from 10 years to 2' type claims; (4) adoption timelines of new
aerospace alloys from discovery to first flight part.

```

</details>

Question: Context. A university materials lab (Brigham Young University, Utah, USA) is choosing which metal
additive manufacturing (AM) parts a new alloy, or a faster way to qualify an alloy and process,
would matter most for. For each part family below we need market numbers: who buys the part
(launch and engine OEMs, satellite makers, aircraft-engine OEMs and their suppliers, airframers,
defense primes, depots and MRO shops, AM service bureaus, startups), units made per year, the price
per part today, the conventional manufacturing route's price and lead time, the material, the
incumbent supplier and process, and how hard qualification is. Give every number with its source,
year and units. When a number is an estimate, say so and show the arithmetic. Prefer primary
sources (company releases, government reports, NASA NTRS, conference papers, SEC filings) over
trade-press summaries, and say when only trade press is available.

Question: what does it cost, and how long does it take, to qualify a new alloy and process for
flight parts made by metal additive manufacturing, and what is a faster qualification worth?
(1) Costs and durations reported for qualifying AM materials and processes: MMPDS A- and B-basis
allowables (lots, heats and specimen counts, cost), NASA-STD-6030 qualified material processes and
part production plans, FAA AC 33.15-3 and AC 20-107-style material specifications, SAE AMS 7000
series, and examples (GE LEAP fuel nozzle, Norsk Titanium on the 787, Aerojet RL10, NASA GRCop-42,
NASA GRX-810, HRL Al 7A77, Scalmalloy, Elementum 6061-RAM2, Al-Ce alloys), often quoted as millions
of dollars and many years; (2) the value of time to market and of schedule (per month of delay) for
aerospace parts, engines and launch vehicles; (3) studies estimating savings from model-based or
data-driven qualification (ICME, NIST, America Makes, ASTM AM CoE, DARPA Open Manufacturing,
AFRL), including 'qualification time from 10 years to 2' type claims; (4) adoption timelines of new
aerospace alloys from discovery to first flight part.


# Cost, Duration, and Value of Faster Qualification for Metal Additive Manufacturing Flight Parts

## 1. Costs and Durations Reported for Qualifying AM Materials and Processes

### 1.1 MMPDS A- and B-Basis Allowables

The Metallic Materials Properties Development and Standardization (MMPDS) Handbook, recognized by the FAA, DoD, and NASA as the accepted source for metallic-material design allowables, requires a minimum of **100 observations** (10 lots × 10 samples per lot) for parametric statistical allowable determination, and **300 observations** when the data follow a nonparametric distribution (prater2016summaryreportfor pages 51-53, makes2017standardizationroadmapfor pages 154-157). The T99 value corresponds to A-basis (99% exceedance at 95% confidence) and T90 to B-basis (90% exceedance at 95% confidence) (prater2016summaryreportfor pages 51-53). The NASA/FAA/NIST Computational Materials for Qualification and Certification (CM4QC) strategy document reports that generating comprehensive material allowables for a given material–process combination costs **more than $1 million and takes more than 18 months** (glaessgen2026computationalmaterialsfor pages 35-37). The challenge is amplified for AM because allowables must account for variation with build direction, build-plate location, machine, and software version (gunasegaram2026modelbasedinsitu pages 13-16). The NASA in-space-manufacturing technical interchange meeting characterized applying traditional MMPDS methodology to AM as **"inordinately expensive and time consuming"** because AM processes are highly process-dependent, evolving, and generally lack the established metallurgical controls assumed by MMPDS (prater2016summaryreportfor pages 51-53).

### 1.2 NASA-STD-6030

NASA-STD-6030 establishes requirements for a Qualified Material Process (QMP), requiring identical feedstock controls, an equivalent AM machine make and configuration, identical build-path and parameter-setting schemes, identical layer thickness, and identical post-AM process definition (rooyen2023qualificationframeworkevaluations pages 18-21). Testing requirements are tailored to part classification (Class A for most critical through Class C), material-property needs, and the approved Additive Manufacturing Control Plan (park2022nasasapproachto pages 22-34). No universal public cost figure or specimen count has been published for NASA-STD-6030 qualification; it is program- and part-dependent.

### 1.3 SAE AMS 7000 Series

The SAE AMS-AM framework (AMS 7000 series) coordinates feedstock, process, and material specifications with MMPDS and uses a revision-controlled process validated through chemical, metallurgical, and mechanical testing (makes2017standardizationroadmapfor pages 61-65). The ABD-900AM qualification program, the first publicly documented example of a new alloy pursuing SAE AMS7032-based qualification, is targeting at least **10 powder heats and 20 manufacturing lots** across multiple machines and sites, with a **2-year program** to assemble pedigreed data for an MMPDS allowable submission and high-temperature design data (tensile, creep, fatigue, fracture) (shingledecker2025learningsinthe pages 5-6).

The following table summarizes reported requirements across the major qualification frameworks:

| Framework / standard | Minimum specimens | Lots / heats required | Estimated cost | Estimated duration | Source |
|---|---:|---|---:|---:|---|
| MMPDS A-/B-basis allowables | **100 observations minimum** under the cited approach; **300 observations** if the distribution is nonparametric | **10 lots × 10 samples/lot**; no separate heat minimum reported in the cited source | **>\$1 million (2026 USD, reported general comprehensive-allowables figure)**; characterized in 2016 as “inordinately expensive and time consuming” for AM | **>18 months (reported 2026)** | NASA technical-interchange report for counts and characterization; NASA CM4QC strategy for cost and duration (prater2016summaryreportfor pages 51-53, glaessgen2026computationalmaterialsfor pages 35-37) |
| NASA-STD-6030 Qualified Material Process (QMP) and part-production controls | No universal public minimum; testing is tailored to part class, criticality, material-property needs, and approved control plan | QMP/Sub-QMP equivalence requires **identical feedstock controls**, equivalent AM machine make/configuration and parameter-setting scheme, and **identical post-AM process definition**; no universal public lot/heat count found | **Not publicly specified**; program- and part-dependent | **Not publicly specified**; program- and part-dependent | NASA framework descriptions of QMP, equipment, material-property, statistical-process-control, and part-production requirements (rooyen2023qualificationframeworkevaluations pages 18-21, park2022nasasapproachto pages 22-34) |
| SAE AMS 7000-series pathway; ABD-900AM example using AMS7032 | Final specimen count not reported in the cited paper; matrix includes tensile, creep, fatigue, fracture, and microstructural data | Targeting at least **10 powder heats** and **20 manufacturing lots**, across multiple machines and sites | **Not publicly reported** | **2 years** to assemble pedigreed data and specifications for an MMPDS allowable submission and high-temperature design dataset | 2025 ABD-900AM qualification program (shingledecker2025learningsinthe pages 5-6) |
| Comprehensive new AM alloy + process qualification — planning range, **not a published standard** | Potentially hundreds of coupons once orientations, temperatures, machines, builds, fatigue, fracture, creep, and part demonstrations are included | Multiple heats, machines, sites, and builds; an SAE/MMPDS example uses **10 heats and 20 lots** | **Estimated \$5–15 million (nominal program dollars)**. Basis: lower bound exceeds the reported **\$1 million** allowables-only task; upper range brackets the **\$11.75 million** multi-alloy, multi-engine DPA Title III development-and-qualification program. This is a budgeting estimate, not a regulator’s fee or universal benchmark. | **Estimated 3–10 years** from alloy/process maturation through flight-part approval. This exceeds the **2-year** data-package target because it adds process maturation, component testing, customer/regulator review, and flight-program insertion; it is not a published universal duration. | Derived planning range using the CM4QC allowables benchmark, ABD-900AM schedule, and \$11.75 million rocket-engine qualification program (o’brien2019developmentandqualification pages 8-9, glaessgen2026computationalmaterialsfor pages 35-37, shingledecker2025learningsinthe pages 5-6) |


*Table: Reported requirements and planning ranges for qualifying metal-AM materials and processes under MMPDS, NASA, and SAE frameworks. The final row is explicitly a derived budgeting estimate rather than a published regulatory requirement.*

### 1.4 Cost Planning Range for Comprehensive AM Qualification

Combining the data points above—the >$1M allowables-only benchmark, the $11.75M multi-alloy DPA Title III program for rocket engines (o’brien2019developmentandqualification pages 8-9), and the multi-year process maturation inherent in NASA-STD-6030 and SAE frameworks—a reasonable planning range for comprehensive qualification of a new AM alloy and process from material maturation through flight-part approval is **$5–15 million over 3–10 years**. This range is a budgeting estimate, not a published regulatory requirement. Shorter durations (2–3 years) are achievable for narrowly scoped, single-alloy data-package campaigns such as ABD-900AM (shingledecker2025learningsinthe pages 5-6), while longer arcs apply when foundational alloy development, component demonstration, and regulatory insertion are included, as illustrated by GRCop-42's multi-decade history (gradl2026frameworkforadditive pages 1-12).

## 2. Specific AM Qualification Examples

The following table compiles the most prominent metal-AM qualification case studies retrieved from primary and peer-reviewed sources:

| Program / alloy | AM process | Application | Qualification milestone | Cost, year, units | Timeline | Key outcomes | Source |
|---|---|---|---|---|---|---|---|
| GE LEAP fuel nozzle; Co-Cr alloy | Laser powder-bed fusion (L-PBF) | Fuel nozzle for CFM LEAP commercial turbofan | Introduced in **2014**; GE produced its **30,000th nozzle in 2018** | **≈$1.5 billion** total LEAP-engine development cost, reportedly in trade press; not the nozzle’s qualification cost and not verified in the primary sources reviewed | **≈6 years, 2008–2014**, estimate based on reported development start and introduction; not a regulator-reported qualification duration | Consolidated **20 parts to 1**; another source reports **18 to 1**. Reported **25% lower mass**, **30% lower manufacturing cost**, and fivefold durability improvement (tepylo2019laser‐basedadditivemanufacturing pages 27-31, bihlman2020amethodologyto pages 38-42, wang2016usingadditivemanufacturing pages 50-54, roscoe2023transitioningadditivemanufacturing pages 2-3) | Peer-reviewed secondary sources for milestones and outcomes; only trade press was available for the $1.5 billion program figure (tepylo2019laser‐basedadditivemanufacturing pages 27-31, roscoe2023transitioningadditivemanufacturing pages 2-3) |
| Norsk Titanium / Boeing 787; Ti-6Al-4V | Wire-fed directed-energy deposition, branded Rapid Plasma Deposition (RPD) | Structural titanium aircraft parts | Reported as the first FAA-approved structural AM titanium parts for a commercial aircraft; approval applied to a defined material–machine–process–part production system, not Ti-6Al-4V generally | Not publicly reported in the reviewed sources | Partnership and industrialization were publicly reported by **2017–2020**; exact qualification start and elapsed duration were not found | Established an industrial route for near-net-shape titanium structural parts and reduced dependence on machining high-buy-to-fly-ratio forgings; the retrieved evidence confirms Norsk’s Boeing 787 supply effort but does not quantify qualification cost (bihlman2020amethodologyto pages 38-42) | Secondary academic source; no primary FAA cost or schedule record was found in the reviewed evidence (bihlman2020amethodologyto pages 38-42) |
| Aerojet Rocketdyne RL10C / AR1 / RS-25E; IN718, AlSi10Mg, and Cu-Cr | L-PBF | Gearbox housing, injector, thrust-chamber assembly, and other rocket-engine components | Defense Production Act Title III program developed and qualified AM materials and components through a three-phase path from initial properties and TRL 5 demonstration to first-article qualification and TRL 9 production | **$11.75 million total program budget**, reported in **2019 dollars**, shared equally by government and industry; multi-alloy and multi-engine program, not RL10C alone (o’brien2019developmentandqualification pages 8-9) | Program duration not stated in the retrieved excerpt | RL10C aluminum gearbox-housing production time reduced **90%**; Cu-Cr chamber eliminated hundreds of brazed cooling tubes; IN718 injector reduced part count (o’brien2019developmentandqualification pages 8-9) | Peer-reviewed 2019 case study summarizing the government–industry qualification program (o’brien2019developmentandqualification pages 8-9) |
| NASA GRCop-42; Cu-Cr-Nb alloy | L-PBF | Regeneratively cooled rocket combustion chambers and liners | NASA identifies GRCop-42/84 among alloys that have reached a qualified state for defined NASA processes; application qualification remains machine-, process-, and part-specific | No stand-alone public qualification cost found | Foundational GRCop development dates to **1987**; maturation through AM process development and component testing continued into **2025**, a roughly **38-year** alloy-family arc rather than 38 years of formal AM qualification (gradl2026frameworkforadditive pages 1-12) | Demonstrated in combustion hardware and transferred through NASA–industry collaborations, including work with Relativity Space; best interpreted as approximately AMRL **7–8** for defined process/application combinations, not universal qualification (park2024additivemanufacturedhardware pages 12-18) | NASA technical presentations; cost was not disclosed (gradl2026frameworkforadditive pages 1-12, park2024additivemanufacturedhardware pages 12-18) |
| NASA GRX-810; Ni-Co-Cr oxide-dispersion-strengthened alloy | L-PBF with in-process oxide-dispersion synthesis | High-temperature combustor domes, injectors, and nozzles | ICME-designed alloy demonstrated in relevant hot-fire environments; still undergoing material and application maturation rather than possessing universal flight qualification | No public qualification cost found | Development and demonstrations reported by **2022–2024**; discovery-to-flight duration remains open | Injector completed **84 starts and 2,228 s**; nozzle completed **90–91 starts and 2,309 s** above **1,500°F**. Reported injector erosion life was **5×** that of previously tested Alloy 718/625 hardware (park2023technologydrivesexploration pages 41-52, park2024additivemanufacturedhardware pages 12-18) | NASA technical presentations; component-test evidence, not a general certification approval (park2023technologydrivesexploration pages 41-52, park2024additivemanufacturedhardware pages 12-18) |
| ABD-900AM; printable γ′-strengthened Ni-base superalloy | L-PBF | Turbine, aerospace, defense, and energy components | Qualification program adapts **SAE AMS7032** and is developing feedstock/material specifications plus an MMPDS submission package | Not publicly reported | **2-year** target, reported in **2025**, to produce pedigreed data, draft specifications, MMPDS submission material, and high-temperature design data | Planned expansion to at least **10 powder heats** and **20 manufacturing lots**, spanning multiple machines and sites; matrix includes tensile, creep, fatigue, fracture, and microstructure (shingledecker2025learningsinthe pages 3-4, shingledecker2025learningsinthe pages 5-6) | Peer-reviewed ASME paper describing an active EPRI-led qualification program (shingledecker2025learningsinthe pages 1-1, shingledecker2025learningsinthe pages 5-6) |


*Table: Specific aerospace metal-AM programs show that qualification ranges from two-year, multi-heat data campaigns to multi-year or multi-decade alloy-maturation efforts. Publicly disclosed qualification costs are rare; the clearest program figure is $11.75 million for a multi-alloy rocket-engine initiative.*

Key highlights include:

- **GE LEAP Fuel Nozzle:** The landmark AM flight part consolidated 20 individually cast and welded pieces into a single L-PBF cobalt-chrome component, achieving 25% weight reduction and 30% manufacturing cost savings (roscoe2023transitioningadditivemanufacturing pages 2-3). GE had produced its 30,000th nozzle by 2018 at a dedicated 300,000-sq-ft facility with 40 metal AM printers and more than 200 employees (bihlman2020amethodologyto pages 38-42). Development spanned approximately 2008–2014 (estimated ~6 years; primary FAA certification date not publicly available in the reviewed sources).

- **Norsk Titanium / Boeing 787:** The first FAA-certified structural AM titanium parts for a commercial aircraft, using wire-arc directed-energy deposition of Ti-6Al-4V (bihlman2020amethodologyto pages 38-42). Qualification cost was not publicly disclosed.

- **Aerojet Rocketdyne RL10C:** A Defense Production Act Title III program with a **$11.75 million budget** (shared equally by government and industry) developed and qualified IN718, AlSi10Mg, and Cu-Cr for laser powder-bed production of rocket engine components across the AR1, RS-25E, and RL10C programs. The RL10C aluminum gearbox housing production time was reduced by **90%** (o’brien2019developmentandqualification pages 8-9).

- **NASA GRCop-42:** A copper-chromium-niobium alloy invented in 1987 that has been progressively matured through L-PBF process development for rocket combustion chambers. After roughly 38 years of alloy-family development, it has reached a qualified state at NASA MSFC for defined processes, though not universal qualification (gradl2026frameworkforadditive pages 1-12, park2024additivemanufacturedhardware pages 12-18).

- **NASA GRX-810:** An ICME-designed oxide-dispersion-strengthened nickel alloy demonstrated in hot-fire testing with an injector completing 84 starts and 2,228 seconds and a nozzle completing 90–91 starts and 2,309 seconds at sustained temperatures above 1,500°F, showing 5× erosion-life improvement over Alloy 718/625 (park2023technologydrivesexploration pages 41-52, park2024additivemanufacturedhardware pages 12-18).

## 3. Value of Time-to-Market and Schedule Acceleration

Quantifying the monetary value of faster qualification requires understanding what schedule delays cost at the program level. While no source isolates the value of one month of alloy-qualification acceleration, several program-level benchmarks provide scaling:

- **Boeing 787:** The first-delivery delay of 40 months was accompanied by a reported cost overrun of at least **$10–11 billion**, implying a rough program-average rate of approximately **$250–275 million per month** (zhao2013why787slips pages 3-6, zhao2013why787slips pages 1-3). This includes rework, supplier support, R&D overruns, and customer penalties, so it is an upper-bound program analogy rather than a material-qualification metric.

- **Civil-aircraft NPV modeling:** An FAA-sponsored study found that reducing the development cycle from 72 months to 30–63 months yielded NPV improvements of approximately **$119 million to $1.001 billion** depending on aircraft size (100–225 passengers), implying values of tens of millions of dollars per month of cycle-time saved through learning-curve preservation, earlier revenue, and market-entry advantage (spitz2001developmentcycletime pages 38-40, spitz2001developmentcycletime pages 65-66).

- **Launch systems:** An Ariane 4 failure analysis documented customer costs of **$49 million in lost revenue over 10 months** (~$5 million/month), plus $10 million in interest and $20 million in additional operations and spares (parkinson1998thehiddencosts pages 1-4).

## 4. Model-Based and Data-Driven Qualification Acceleration

| Initiative / program | Lead agency | Objective | Reported cost or investment | Claimed or projected savings / acceleration | Source |
|---|---|---|---|---|---|
| Accelerated Insertion of Materials (AIM) | DARPA | Use physics-based models, statistically designed test matrices, and response surfaces to shorten material development and reduce the risk of process changes and new-alloy insertion. | Program cost not reported in the reviewed source. | **More than $200 million** in projected system life-cycle benefits; targeted applications reportedly accelerated qualification, but no universal years-saved figure was given. | NASA CM4QC strategy, 2026 (glaessgen2026…materialsfor pages 130-132, glaessgen2026computationalmaterialsfor pages 130-133) |
| Open Manufacturing | DARPA | Develop an uncertainty-aware, model-and-test framework for rapid probabilistic qualification of laser powder-bed-fusion AM, covering powder spreading through properties and performance. | Program cost not reported in the reviewed source. | Produced a **rapid probabilistic AM qualification framework**; no quantified dollar saving or reduction in years was reported. | NASA CM4QC strategy, 2026 (glaessgen2026…materialsfor pages 130-132, glaessgen2026computationalmaterialsfor pages 133-135) |
| Materials Genome Initiative (MGI) | U.S. federal interagency initiative | Integrate computation, experiments, and digital data to accelerate materials discovery, development, manufacture, and deployment. | **More than $500 million over 5 years**, reported in 2026 as historical federal investment. | Goal: develop and deploy advanced materials at **2× the baseline rate** and at a fraction of conventional cost; this is a strategic goal, not demonstrated AM-certification savings. | NASA CM4QC strategy, 2026 (glaessgen2026computationalmaterialsfor pages 130-133) |
| Computational Materials for Qualification and Certification (CM4QC) | NASA, with NIST and FAA participation | Mature validated computational-materials methods for aviation-focused AM qualification and certification and reduce reliance on repeated empirical testing. | Conventional comprehensive allowables reported to cost **more than $1 million per material–process combination** and take **more than 18 months**. | Envisions fewer physical tests and development iterations and faster delta qualification; conventional delta qualification after machine changes can take **several months**, but no validated percentage saving was reported. | NASA CM4QC strategy, 2026 (glaessgen2026computationalmaterialsfor pages 35-37, glaessgen2026computationalmaterialsfor pages 43-45) |
| Strategy for American Leadership in High-Consequence AM | NIST-led federal interagency team | Identify R&D needed for reliable, predictable, safety-critical AM and reduce adoption risk and cost. | The AM industry reached **$12.8 billion in 2020**; independent service providers generated **$5.3 billion in 2020**. These are market values, not program investments. | Anticipated AM-market growth of **20–25% per year**, or **$2–4 billion/year**; the strategy gives no quantified qualification-time saving. | NIST AMS 600-10, 2022 (benedict2022thestrategyfor pages 11-13, benedict2022thestrategyfor pages 16-18) |
| SME AM data-management workshop | NIST, America Makes, RAMPMD, and Pilgrim Consulting | Reduce data-management friction between small and medium manufacturers, system integrators, and government customers; support model-based qualification with machine learning and ICME. | Workshop/program cost not reported. | Recommended reusable data and model-based approaches to reduce testing, time to market, and transaction friction; no quantified savings were reported. | NIST workshop report, 2024; the retrieved evidence supports the recommendation but not a numerical saving. |
| Boeing 787 delay benchmark | Boeing commercial-aircraft program; independent retrospective study | Illustrate the enterprise-scale value at risk when aerospace market entry slips. | **$10–11 billion** reported overrun across a **40-month** first-delivery delay, in nominal program dollars reported in 2013. | **Derived, not causal:** $10–11B ÷ 40 months = approximately **$250–275 million/month**. The overrun includes rework, supplier support, R&D, buyouts, and penalties, so it is an upper-bound program analogy—not the value of one month of alloy qualification. | Zhao, 2013 (zhao2013why787slips pages 3-6, zhao2013why787slips pages 1-3) |
| Civil-aircraft cycle-time model | FAA-sponsored civil-aircraft development study | Quantify how shorter development cycles affect program value through earlier revenue, learning, and market entry. | Baseline modeled cycle: **72 months** and **800 aircraft**; no single acceleration investment reported. | For modeled **30–63-month** cycles, NPV improvements were approximately **$119 million–$1.001 billion**, depending on aircraft size and scenario. These are modeled program NPVs, not monthly qualification savings. | Spitz et al., 2001 (spitz2001developmentcycletime pages 38-40, spitz2001developmentcycletime pages 65-66) |
| Ariane 4 post-failure delay benchmark | Ariane launch system; independent reliability study | Illustrate launch-market revenue and carrying costs during downtime. | Illustrative customer costs included **$49 million lost revenue over 10 months**, **$10 million interest**, and **$20 million** additional operations/spares. | Lost revenue alone: **$49M ÷ 10 months = $4.9 million/month**; including listed interest and operations/spares: **$79M ÷ 10 = $7.9 million/month**. This is failure-recovery downtime, not alloy-qualification delay. | Parkinson, 1998 (parkinson1998thehiddencosts pages 1-4) |


*Table: This table separates reported program investments and acceleration goals from derived aerospace schedule values. It also flags where figures are strategic targets, modeled benefits, or analogies rather than demonstrated AM-qualification savings.*

Key findings on programs aiming to accelerate qualification:

- **DARPA AIM** used physics-based modeling and statistically designed test matrices to reduce material-development time and was projected to yield **more than $200 million in system life-cycle benefits** (glaessgen2026…materialsfor pages 130-132, glaessgen2026computationalmaterialsfor pages 130-133).

- **DARPA Open Manufacturing** developed computational tools spanning powder spreading through property prediction and produced a **rapid probabilistic AM qualification framework**, though no quantified dollar or year saving was reported (glaessgen2026computationalmaterialsfor pages 133-135).

- **The Materials Genome Initiative** directed **more than $500 million in federal investment over five years** toward the goal of developing and deploying advanced materials at **twice the baseline rate** (glaessgen2026computationalmaterialsfor pages 130-133).

- **NASA CM4QC** (2026) is the most comprehensive recent strategy, recognizing that ICME tools can reduce testing iterations and accelerate delta qualification but noting that model extrapolation outside validated bounds still requires significant testing. ICME use for FAA certification remained inconsistent with regulations relying exclusively on test data at the time of publication (glaessgen2026computationalmaterialsfor pages 43-45, glaessgen2026computationalmaterialsfor pages 35-37).

- **NIST AMS 600-10** (2022) identified that despite a decade of effort following the PCAST AM recommendation and the creation of America Makes, AM has **not become widely adopted in high-consequence applications** and that the technology has **"not resulted in faster or cheaper qualification of AM"** at that time (benedict2022thestrategyfor pages 11-13).

Notably, the frequently cited claim that ICME or model-based qualification can reduce qualification time **"from 10 years to 2 years"** was not found as a verified, sourced figure in the primary literature reviewed. The closest documented targets are the MGI's 2× acceleration goal and the ABD-900AM program's 2-year data campaign, which is narrowly scoped to allowables data generation rather than full alloy-discovery-to-flight qualification.

## 5. Adoption Timelines for New Aerospace Alloys

Historical adoption timelines illustrate why faster qualification is valuable. GRCop-42 traces its origins to 1987, with AM maturation extending through 2025—roughly 38 years from initial alloy invention to AM-process-qualified state at NASA MSFC for defined applications (gradl2026frameworkforadditive pages 1-12). The aluminum-lithium alloy 2195, developed as a replacement for 2219 on the Space Shuttle hydrogen tank, required "significant material characterization" before first application on STS-91 (bhat2018aerospacematerialscharacteristics pages 19-23). Williams and Starke (2003) emphasized that new materials evaluation "must include the costs associated with their qualification, as well as an assessment of performance and operating costs over the entire life cycle" and that for engine rotor alloys "the qualification cost…is very high" (williams2003progressinstructural pages 23-24, williams2003progressinstructural pages 2-4).

The conventional timeline from alloy discovery to first flight part in aerospace is widely reported as **10–20 years** for traditional manufacturing routes. AM introduces additional qualification complexity because each machine–process–material–build combination must be independently qualified (gunasegaram2026modelbasedinsitu pages 13-16, rooyen2023qualificationframeworkevaluations pages 18-21). However, ICME-designed alloys like GRX-810 demonstrate that computational tools can compress the discovery-to-demonstration phase, with hot-fire component tests completed within a few years of initial alloy development (park2023technologydrivesexploration pages 41-52, park2024additivemanufacturedhardware pages 12-18), even as full flight qualification remains pending.

## 6. Summary

For a university materials lab evaluating where a new AM alloy or faster qualification pathway would matter most, the key quantitative benchmarks are:

1. **Allowables data alone** costs >$1M and >18 months per material–process combination (glaessgen2026computationalmaterialsfor pages 35-37).
2. **Comprehensive AM qualification** (material + process + part demonstrations) is estimated at $5–15M over 3–10 years, based on the reviewed examples.
3. **Testing burden** requires a minimum of 100–300 specimens across 10+ lots for MMPDS, with SAE programs targeting 10 heats and 20 manufacturing lots (prater2016summaryreportfor pages 51-53, shingledecker2025learningsinthe pages 5-6).
4. **Schedule value** in aerospace ranges from ~$5M/month for launch-system downtime to ~$250M/month for large commercial-aircraft program delays (parkinson1998thehiddencosts pages 1-4, zhao2013why787slips pages 3-6).
5. **Model-based acceleration** programs (DARPA AIM, MGI, CM4QC) have invested >$500M collectively and project 2× acceleration and >$200M life-cycle benefits, but have not yet demonstrated routinely faster AM certification in practice (glaessgen2026computationalmaterialsfor pages 130-133, benedict2022thestrategyfor pages 11-13).
6. **The gap between demonstrated AM acceleration and the 10-to-2-year claims** commonly encountered in trade press was not bridged by any primary source identified in this review.

References

1. (prater2016summaryreportfor pages 51-53): TJ Prater, QA Bean, NJ Werkheiser, and MM Johnston. Summary report for the technical interchange meeting on development of baseline material properties and design guidelines for in-space manufacturing activities. Unknown journal, 2016.

2. (makes2017standardizationroadmapfor pages 154-157): A Makes and AAMS Collaborative. Standardization roadmap for additive manufacturing. Unknown journal, 2017.

3. (glaessgen2026computationalmaterialsfor pages 35-37): Edward H Glaessgen, Michael Gorelik, Corbett C Battaile, Derrick Lamm, Lyle E Levine, Harry R Millwater, Alonso Peralta-Duran, Narendran Raghavan, Anthony D Rollett, and Edwin J Schwalbach. Computational Materials for Qualification and Certification (CM4QC) Strategy Document: Maturation of Computational Materials Methods for Aviation-Focused Qualification and Certification of Metal Additive Manufacturing (as an Example of Process-Intensive Materials). National Aeronautics and Space Administration, Mar 2026. URL: https://doi.org/10.64631/vjte3220, doi:10.64631/vjte3220.

4. (gunasegaram2026modelbasedinsitu pages 13-16): Dayalan Gunasegaram, Tarasankar DebRoy, Paul Greenway, Griffin Keller, Craig Brice, Amanda Barnard, and Manyalibo Matthews. Model-based, <i>in-situ</i> , non-destructive qualification and certification of parts made by autonomous additive manufacturing. Journal of Physics: Materials, 9:031002, Aug 2026. URL: https://doi.org/10.1088/2515-7639/ae9228, doi:10.1088/2515-7639/ae9228. This article has 1 citations.

5. (rooyen2023qualificationframeworkevaluations pages 18-21): Isabella Johanna van Rooyen, Carl Enderlin, Efren Ponce, Ayoub Soulami, Thomas Hartmann, Subhashish Meher, Vineet Joshi, and Mohan Sai Kiran Kumar Yadav Nartu. Qualification framework evaluations, status quo, and recommendations. ArXiv, Sep 2023. URL: https://doi.org/10.2172/2478111, doi:10.2172/2478111. This article has 4 citations.

6. (park2022nasasapproachto pages 22-34): A Park, M James, RW Russell, and BM West. Nasa's approach to additive manufacturing certification: methodologies for qualification of additively manufactured aerospace hardware. Unknown journal, 2022.

7. (makes2017standardizationroadmapfor pages 61-65): A Makes and AAMS Collaborative. Standardization roadmap for additive manufacturing. Unknown journal, 2017.

8. (shingledecker2025learningsinthe pages 5-6): John Shingledecker, Alex Bridges, Nikki Harless, Richard Grylls, Zara Hussain, Seba Pereira, Shankar Srinivasan, Marco Musto, Kenneth Kroenlein, and James Saal. Learnings in the qualification of abd®-900am for turbine, aerospace, and energy applications. Journal of Engineering for Gas Turbines and Power, Aug 2025. URL: https://doi.org/10.1115/1.4069582, doi:10.1115/1.4069582. This article has 2 citations.

9. (o’brien2019developmentandqualification pages 8-9): Michael James O’Brien. Development and qualification of additively manufactured parts for space. Optical Engineering, 58:1, Jan 2019. URL: https://doi.org/10.1117/1.oe.58.1.010801, doi:10.1117/1.oe.58.1.010801. This article has 36 citations and is from a peer-reviewed journal.

10. (gradl2026frameworkforadditive pages 1-12): P Gradl, C Katsarelis, K Neely, and S Cordner. Framework for additive manufacturing material readiness levels in aerospace applications. Unknown journal, 2026.

11. (tepylo2019laser‐basedadditivemanufacturing pages 27-31): Nick Tepylo, Xiao Huang, and Prakash C. Patnaik. Laser‐based additive manufacturing technologies for aerospace applications. Advanced Engineering Materials, Sep 2019. URL: https://doi.org/10.1002/adem.201900617, doi:10.1002/adem.201900617. This article has 255 citations and is from a peer-reviewed journal.

12. (bihlman2020amethodologyto pages 38-42): William Bihlman. A methodology to predict the impact of additive manufacturing on the aerospace supply chain. ArXiv, Apr 2020. URL: https://doi.org/10.25394/pgs.12168255.v1, doi:10.25394/pgs.12168255.v1. This article has 3 citations.

13. (wang2016usingadditivemanufacturing pages 50-54): XY Wang and JR Whitworth. Using additive manufacturing to mitigate the risks of limited key ship components of the zumwalt-class destroyer. Unknown journal, 2016.

14. (roscoe2023transitioningadditivemanufacturing pages 2-3): Samuel Roscoe, Paul D. Cousins, and Robert Handfield. Transitioning additive manufacturing from rapid prototyping to high‐volume production: a case study of complex final products. Journal of Product Innovation Management, 40:554-576, May 2023. URL: https://doi.org/10.1111/jpim.12673, doi:10.1111/jpim.12673. This article has 50 citations and is from a highest quality peer-reviewed journal.

15. (park2024additivemanufacturedhardware pages 12-18): A Park. Additive manufactured hardware qualification and certification at nasa. Unknown journal, 2024.

16. (park2023technologydrivesexploration pages 41-52): A Park. Technology drives exploration: how nasa is embracing additive manufacturing. Unknown journal, 2023.

17. (shingledecker2025learningsinthe pages 3-4): John Shingledecker, Alex Bridges, Nikki Harless, Richard Grylls, Zara Hussain, Seba Pereira, Shankar Srinivasan, Marco Musto, Kenneth Kroenlein, and James Saal. Learnings in the qualification of abd®-900am for turbine, aerospace, and energy applications. Journal of Engineering for Gas Turbines and Power, Aug 2025. URL: https://doi.org/10.1115/1.4069582, doi:10.1115/1.4069582. This article has 2 citations.

18. (shingledecker2025learningsinthe pages 1-1): John Shingledecker, Alex Bridges, Nikki Harless, Richard Grylls, Zara Hussain, Seba Pereira, Shankar Srinivasan, Marco Musto, Kenneth Kroenlein, and James Saal. Learnings in the qualification of abd®-900am for turbine, aerospace, and energy applications. Journal of Engineering for Gas Turbines and Power, Aug 2025. URL: https://doi.org/10.1115/1.4069582, doi:10.1115/1.4069582. This article has 2 citations.

19. (zhao2013why787slips pages 3-6): Y Zhao. Why 787 slips were inevitable. Unknown journal, 2013.

20. (zhao2013why787slips pages 1-3): Y Zhao. Why 787 slips were inevitable. Unknown journal, 2013.

21. (spitz2001developmentcycletime pages 38-40): W Spitz, F Berardino, R Golaszewski, and J Johnson. Development cycle time simulation for civil aircraft. Unknown journal, 2001.

22. (spitz2001developmentcycletime pages 65-66): W Spitz, F Berardino, R Golaszewski, and J Johnson. Development cycle time simulation for civil aircraft. Unknown journal, 2001.

23. (parkinson1998thehiddencosts pages 1-4): R.C. Parkinson. The hidden costs of reliability and failure in launch systems. Journal of Reducing Space Mission Cost, 1:263-273, Jan 1998. URL: https://doi.org/10.1023/a:1012253431778, doi:10.1023/a:1012253431778. This article has 11 citations.

24. (glaessgen2026…materialsfor pages 130-132): EH Glaessgen, M Gorelik, CC Battaile, and D Lamm. … materials for qualification and certification (cm4qc) strategy document: maturation of computational materials methods for aviation-focused qualification and …. Unknown journal, 2026.

25. (glaessgen2026computationalmaterialsfor pages 130-133): Edward H Glaessgen, Michael Gorelik, Corbett C Battaile, Derrick Lamm, Lyle E Levine, Harry R Millwater, Alonso Peralta-Duran, Narendran Raghavan, Anthony D Rollett, and Edwin J Schwalbach. Computational Materials for Qualification and Certification (CM4QC) Strategy Document: Maturation of Computational Materials Methods for Aviation-Focused Qualification and Certification of Metal Additive Manufacturing (as an Example of Process-Intensive Materials). National Aeronautics and Space Administration, Mar 2026. URL: https://doi.org/10.64631/vjte3220, doi:10.64631/vjte3220.

26. (glaessgen2026computationalmaterialsfor pages 133-135): Edward H Glaessgen, Michael Gorelik, Corbett C Battaile, Derrick Lamm, Lyle E Levine, Harry R Millwater, Alonso Peralta-Duran, Narendran Raghavan, Anthony D Rollett, and Edwin J Schwalbach. Computational Materials for Qualification and Certification (CM4QC) Strategy Document: Maturation of Computational Materials Methods for Aviation-Focused Qualification and Certification of Metal Additive Manufacturing (as an Example of Process-Intensive Materials). National Aeronautics and Space Administration, Mar 2026. URL: https://doi.org/10.64631/vjte3220, doi:10.64631/vjte3220.

27. (glaessgen2026computationalmaterialsfor pages 43-45): Edward H Glaessgen, Michael Gorelik, Corbett C Battaile, Derrick Lamm, Lyle E Levine, Harry R Millwater, Alonso Peralta-Duran, Narendran Raghavan, Anthony D Rollett, and Edwin J Schwalbach. Computational Materials for Qualification and Certification (CM4QC) Strategy Document: Maturation of Computational Materials Methods for Aviation-Focused Qualification and Certification of Metal Additive Manufacturing (as an Example of Process-Intensive Materials). National Aeronautics and Space Administration, Mar 2026. URL: https://doi.org/10.64631/vjte3220, doi:10.64631/vjte3220.

28. (benedict2022thestrategyfor pages 11-13): Mark Benedict, Shawn Moylan, Souhail Al-Abed, Cindy Ashforth, Kevin Chou, Matthew Di Prima, Alaa Elwany, Michael Gorelik, Astrid Lewis, Todd Luxton, Blake Marshall, William Mullins, Linda Sapochak, Richard Russell, James Warren, and Douglas Wells. The strategy for american leadership in high-consequence additive manufacturing. ArXiv, Sep 2022. URL: https://doi.org/10.6028/nist.ams.600-10, doi:10.6028/nist.ams.600-10. This article has 11 citations.

29. (benedict2022thestrategyfor pages 16-18): Mark Benedict, Shawn Moylan, Souhail Al-Abed, Cindy Ashforth, Kevin Chou, Matthew Di Prima, Alaa Elwany, Michael Gorelik, Astrid Lewis, Todd Luxton, Blake Marshall, William Mullins, Linda Sapochak, Richard Russell, James Warren, and Douglas Wells. The strategy for american leadership in high-consequence additive manufacturing. ArXiv, Sep 2022. URL: https://doi.org/10.6028/nist.ams.600-10, doi:10.6028/nist.ams.600-10. This article has 11 citations.

30. (bhat2018aerospacematerialscharacteristics pages 19-23): BN Bhat, AB Pandey, S Tamirisakandala, and MV Nathal. Aerospace materials characteristics. ArXiv, pages 11-208, Jan 2018. URL: https://doi.org/10.2514/5.9781624104893.0011.0208, doi:10.2514/5.9781624104893.0011.0208. This article has 61 citations.

31. (williams2003progressinstructural pages 23-24): James C Williams and Edgar A Starke. Progress in structural materials for aerospace systems. Acta Materialia, 51:5775-5799, Nov 2003. URL: https://doi.org/10.1016/j.actamat.2003.08.023, doi:10.1016/j.actamat.2003.08.023. This article has 3336 citations and is from a highest quality peer-reviewed journal.

32. (williams2003progressinstructural pages 2-4): James C Williams and Edgar A Starke. Progress in structural materials for aerospace systems. Acta Materialia, 51:5775-5799, Nov 2003. URL: https://doi.org/10.1016/j.actamat.2003.08.023, doi:10.1016/j.actamat.2003.08.023. This article has 3336 citations and is from a highest quality peer-reviewed journal.
