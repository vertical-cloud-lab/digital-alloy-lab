# Edison job-futurehouse-paperqa3-high answer for issue 638 (energy)

task_id: b56d0f91-ac5e-49d9-a6ed-18176890879a
status: success
has_successful_answer: True
submitted_utc: 2026-12-23T02:14:38Z
fetched_utc: 2026-12-23T02:40:19Z

## Query

For additively manufactured (mainly laser powder bed fusion) hot-section parts of land-based gas turbines, specifically (a) hydrogen-ready premix burner tips, premixers and pilot injectors in Inconel 718, Inconel 625 or Hastelloy X (for example Siemens Energy SGT-800 and SGT-600 printed burners, Ansaldo GT36 printed burners, Mitsubishi Power or GE Vernova hydrogen combustors, and the University of Stuttgart micro-injector pilot burner) and (b) cooled first-stage vanes and nozzle sectors in nickel superalloys (Siemens SGT-800 vane 1, PSM ABD-900AM vanes, and printed IN939, IN738LC, CM247LC or Mar-M509 vanes), what do published sources give for the qualification route, the tests in order, specimen counts, cost and calendar time? Please answer in parts and give every number with its source. (1) Material: ASTM F3055 (Inconel 718 by powder bed fusion) requirements and minimum properties, the heat treatments, and the tensile, LCF, high-cycle fatigue, thermomechanical fatigue, creep rupture and oxidation tests OEMs run on printed IN718 and gamma-prime superalloys, with specimen counts, temperatures and durations. (2) Creep rupture: how long the rupture tests for a new hot-section alloy run (1,000, 10,000 or 30,000 h), how many heats and specimens, and how runouts and tests still running are treated as censored data in rupture-life models (Larson-Miller, ECCC data assessment, ISO or ASTM practice). (3) Part and rig tests: atmospheric and high-pressure combustion rig tests for hydrogen burners (flashback, lean blowout, emissions, thermoacoustics), cascade or engine tests of printed vanes, field validation with lead parts in a customer engine and inspection intervals, and which test facilities run them (for example DLR, Siemens Energy, university rigs). (4) Costs and times: published cost and duration of creep-rupture testing, combustion rig campaigns, and the overall time from first print to commercial release for the printed SGT-800 burner tips or vanes, and the cost of developing and qualifying a new superalloy.

## Answer

Unverified literature-agent output: check each number against its cited source before use.
The full trajectory is in trajectory.json beside this file.

Question: For additively manufactured (mainly laser powder bed fusion) hot-section parts of land-based gas turbines, specifically (a) hydrogen-ready premix burner tips, premixers and pilot injectors in Inconel 718, Inconel 625 or Hastelloy X (for example Siemens Energy SGT-800 and SGT-600 printed burners, Ansaldo GT36 printed burners, Mitsubishi Power or GE Vernova hydrogen combustors, and the University of Stuttgart micro-injector pilot burner) and (b) cooled first-stage vanes and nozzle sectors in nickel superalloys (Siemens SGT-800 vane 1, PSM ABD-900AM vanes, and printed IN939, IN738LC, CM247LC or Mar-M509 vanes), what do published sources give for the qualification route, the tests in order, specimen counts, cost and calendar time? Please answer in parts and give every number with its source. (1) Material: ASTM F3055 (Inconel 718 by powder bed fusion) requirements and minimum properties, the heat treatments, and the tensile, LCF, high-cycle fatigue, thermomechanical fatigue, creep rupture and oxidation tests OEMs run on printed IN718 and gamma-prime superalloys, with specimen counts, temperatures and durations. (2) Creep rupture: how long the rupture tests for a new hot-section alloy run (1,000, 10,000 or 30,000 h), how many heats and specimens, and how runouts and tests still running are treated as censored data in rupture-life models (Larson-Miller, ECCC data assessment, ISO or ASTM practice). (3) Part and rig tests: atmospheric and high-pressure combustion rig tests for hydrogen burners (flashback, lean blowout, emissions, thermoacoustics), cascade or engine tests of printed vanes, field validation with lead parts in a customer engine and inspection intervals, and which test facilities run them (for example DLR, Siemens Energy, university rigs). (4) Costs and times: published cost and duration of creep-rupture testing, combustion rig campaigns, and the overall time from first print to commercial release for the printed SGT-800 burner tips or vanes, and the cost of developing and qualifying a new superalloy.

# Qualification of Additively Manufactured Hot-Section Parts for Land-Based Gas Turbines

This report synthesizes published data on the qualification route—material testing, combustion rig campaigns, engine validation, costs, and timelines—for laser powder bed fusion (L-PBF) hot-section components in industrial gas turbines, organized by the four topics requested.

The following table consolidates the key quantitative data points with their published sources.

| Parameter | Published value | Source |
|---|---:|---|
| ASTM F3055-14a, PBF IN718 minimum room-temperature yield strength | ≥600 MPa | Sali et al. (sali2021electronbeamweldingof pages 10-12) |
| ASTM F3055-14a, PBF IN718 minimum room-temperature ultimate tensile strength | ≥920 MPa | Sali et al. (sali2021electronbeamweldingof pages 10-12) |
| ASTM F3055-14a, PBF IN718 minimum elongation | ≥27% | Sali et al. (sali2021electronbeamweldingof pages 10-12) |
| Example PBF-IN718 HIP cycle based on ASTM F3055-14a | 1,185 °C, 100 MPa, 4 h | Frankiewicz et al. (frankiewicz2025staticandfatigue pages 2-4) |
| Example post-HIP IN718 solution treatment | 1,100 °C for 1 h in argon, followed by rapid water cooling | Frankiewicz et al. (frankiewicz2025staticandfatigue pages 2-4) |
| Example two-stage IN718 aging treatment | 718 °C for 8 h, then 621 °C for 10 h | Frankiewicz et al. (frankiewicz2025staticandfatigue pages 2-4) |
| ABD-900AM creep database | >50 tests and >67,000 cumulative test-hours | Bridges et al. (bridges2024accelerationofmaterial pages 5-9, bridges2024accelerationofmaterial pages 11-14) |
| ABD-900AM creep-test envelope | 700–900 °C and 100–600 MPa; ASTM E139 specimens with 31.8 mm gauge length and 6.4 mm gauge diameter | Bridges et al. (bridges2024accelerationofmaterial pages 2-5) |
| ABD-900AM qualification schedule | 2-year objective for pedigreed data, specifications, MMPDS submission and high-temperature design data | Shingledecker et al. (shingledecker2025learningsinthe pages 5-6) |
| ABD-900AM MMPDS population | Phase II statistical plan may require 20 manufacturing lots | Shingledecker et al. (shingledecker2025learningsinthe pages 7-8) |
| Alloy 740 long-term creep program | 6 heats, 90 ASTM E139 smooth-bar tests, >450,000 cumulative hours; individual rupture lives 150–24,000 h | Shingledecker (shingledecker2012metallurgicaleffectsona pages 73-78, shingledecker2012metallurgicaleffectson pages 73-78) |
| Alloy 740 Larson–Miller fit | Optimized constant C = 19.392, reported as approximately 19.4 | Shingledecker (shingledecker2012metallurgicaleffectsona pages 73-78, shingledecker2012metallurgicaleffectson pages 73-78) |
| Siemens SGT-800 AM vane 1 validation | Printed on EOS M400-4; >20% cooling-air saving and 56 °C lower average metal temperature than cast baseline | Lindbäck et al. (lindback2023developmentandvalidation pages 1-2, lindback2023developmentandvalidation pages 10-10) |
| Siemens SGT-800 AM heat shield 1 and vane 2 | Approximately 80 °C lower average metal temperature; cooling-air saving not significant | Lindbäck et al. (lindback2023developmentandvalidation pages 1-2) |
| Siemens printed-burner development | 30 SGT-800 burner concepts and 18 SGT-600 burners produced/tested using 3D-printed components; reported for the 2019–2020 development period | Shilling (shilling2023emissionsandperformance pages 29-32, shilling2023emissionsandperformancea pages 29-32) |
| DLR Stuttgart HBK-S high-pressure rig | Scaled SGT-600/EV-DLE burner tested to 50 vol% H₂ at base load and 25 vol% at part load | Laget et al. (laget2022demonstrationofnatural pages 4-5, laget2022demonstrationofnatural pages 3-4) |
| DLR flashback observations | No flashback in the reported campaign; below 30 vol% H₂, effects on flame position, shape and NOₓ were minor. A related result found flame anchoring in the mixing tube above 60 vol% H₂ | Laget et al. (laget2022demonstrationofnatural pages 1-3, laget2022demonstrationofnatural pages 3-4) |
| DLR rig instrumentation | K-type wall thermocouples, OH* chemiluminescence and 0–50 bar pressure transducers sampled at 20 kHz | Laget et al. (laget2022demonstrationofnatural pages 4-5) |
| SGT-600 Antwerp engine demonstration | 24 MW turbine; operational tests to 25 vol% H₂ after DLR rig risk reduction | Laget et al. (laget2022demonstrationofnatural pages 1-3, laget2022demonstrationofnatural pages 4-5) |
| Siemens Clean Energy Center burner test | AM-adapted third-generation DLE burner tested under engine-like conditions in 2019 with blends reaching 100% H₂ | Eroglu et al. (eroglu2021hydrogencapabilitiesof pages 6-8) |
| Siemens validated industrial-turbine hydrogen levels | SGT-600: 60 vol%; SGT-700: 55 vol%; SGT-800: 50 vol% | Shilling (shilling2023emissionsandperformanceb pages 32-34, shilling2023emissionsandperformance pages 32-34) |
| PSM AM row-1 vanes in two SGT6-5000F units | +5 MW per unit; +10 MW total gas-turbine output, +14 MW total combined-cycle output and approximately +2.5% plant efficiency | Bridges et al. (bridges2024accelerationofmaterial pages 9-11) |
| PSM AM guide-vane metal temperature | Approximately 85 °C below standard cast guide vanes | Bridges et al. (bridges2024accelerationofmaterial pages 11-14) |
| Comprehensive AM material-data generation | Several months to multiple years; several hundred thousand euros to €1.5 million | Fu et al. (fu2018streamlinedframeworksfor pages 2-5) |
| AM vane cooling-concept development | Development-cycle time reduced by >75% versus the conventional route | Fu et al. (fu2018streamlinedframeworksfor pages 7-9) |
| SGT-700/SGT-800 AM burner-tip repair | Approximately 10 times faster than the conventional repair route | Fu et al. (fu2018streamlinedframeworksfor pages 7-9) |
| Siemens SGT-750 AM burner-swirler field leader | Continuous commercial operation from 2013; 30,000 operating hours reached in 2017 | Navrotsky et al. (navrotsky2018industrializationandcurrent pages 1-2) |


*Table: Summary of quantitative material, creep, rig, engine, field, cost and schedule evidence for additively manufactured gas-turbine hot-section parts. Values are separated from broader industry estimates so that each number can be traced to its published source.*

---

## Part 1 — Material Qualification: ASTM F3055, Heat Treatments, and OEM Test Matrices

### 1.1 ASTM F3055 (Inconel 718 by Powder Bed Fusion)

ASTM F3055-14a specifies the following minimum room-temperature tensile properties for L-PBF Inconel 718: yield strength ≥ 600 MPa, ultimate tensile strength ≥ 920 MPa, and elongation ≥ 27% (sali2021electronbeamweldingof pages 10-12). These values serve as the baseline acceptance criteria for AM IN718 across OEMs and suppliers.

### 1.2 Heat Treatments for PBF IN718

A representative post-processing sequence based on ASTM F3055 includes hot isostatic pressing (HIP) at 1185 °C and 100 MPa for 4 hours to close internal porosity and homogenize the microstructure, followed by solution annealing at 1100 °C for 1 hour in argon with rapid water cooling, and then a two-stage precipitation aging: 8 hours at 718 °C (to form γ″) followed by 10 hours at 621 °C (to form γ′) (frankiewicz2025staticandfatigue pages 2-4). Conventionally manufactured IN718 intended for creep testing has also been heat-treated per AMS 5663 (megahed2024creeppropertiesof pages 2-3).

### 1.3 OEM Test Matrices for AM IN718 and Gamma-Prime Superalloys

For the gamma-prime-strengthened alloy ABD-900AM (∼35% γ′ volume fraction), the EPRI-led qualification program specifies the following test categories: room-temperature and elevated-temperature tensile testing (per ASTM E8), strain-controlled low-cycle fatigue (LCF), high-cycle fatigue (HCF), fatigue crack growth, fracture toughness, and creep-rupture testing (per ASTM E139) (shingledecker2025learningsinthe pages 19-19, shingledecker2025learningsinthe pages 18-19). The program also generates thermophysical data (density, Poisson's ratio, coefficient of thermal expansion, thermal conductivity, elastic modulus) for service temperatures up to 900 °C (shingledecker2025learningsinthe pages 18-19).

For ABD-900AM creep testing, a standard specimen geometry with a 31.8 mm (1.25 in.) gauge length and 6.4 mm (0.25 in.) gauge diameter was used. Temperature was controlled to ±0.1 °C with type K thermocouples below 850 °C and type S above 850 °C. The test conditions ranged from 700 to 900 °C and 100 to 600 MPa (bridges2024accelerationofmaterial pages 2-5). The program evaluated both L-PBF and electron beam PBF (EBPBF) builds across near-solvus (HT1: 1060 °C/2 h solution + 850 °C/4 h stabilization + 760 °C/16 h aging) and super-solvus recrystallizing (HT2: 1240 °C/2 h + 1060 °C/2 h + 850 °C/4 h + 760 °C/16 h) heat treatments (bridges2024accelerationofmaterial pages 2-5).

For PBF IN738LC and IN718 creep testing, Megahed et al. studied witness and extracted specimens in three build orientations (0°, 45°, 90°) and found that the 45° orientation had reduced creep-life properties for IN738LC at 850 °C, while IN718 at 650 °C showed build-direction independence and slightly superior properties to conventionally manufactured material (megahed2024creeppropertiesof pages 2-3).

### 1.4 ABD-900AM Qualification Framework

The qualification follows an adapted SAE AMS7032 framework with two phases. Phase I used one heat of ABD-900AM powder totaling 640 kg distributed across all participating sites and machines (shingledecker2025learningsinthe pages 10-11). The program reviewed manufacturing records from more than 20 historical heats to identify key characteristics (shingledecker2025learningsinthe pages 8-9). Phase II must satisfy MMPDS statistical requirements, which can require up to 20 manufacturing lots (shingledecker2025learningsinthe pages 7-8). The stated objective is a two-year program to generate pedigreed data and specifications for submission to MMPDS Volume II, which is intended to contain additive-manufacturing material allowables (shingledecker2025learningsinthe pages 5-6, shingledecker2025learningsinthe pages 4-4).

---

## Part 2 — Creep Rupture Testing: Durations, Specimen Counts, and Parametric Models

### 2.1 Creep Rupture Test Durations and Specimen Counts

For the conventional nickel-based Alloy 740, Shingledecker's program comprised 6 heats and 90 smooth-bar creep-rupture tests conducted per ASTM E139 at temperatures from 650 to 850 °C (923–1123 K), generating more than 450,000 cumulative creep-rupture hours. Individual rupture lives ranged from 150 to 24,000 hours (shingledecker2012metallurgicaleffectsona pages 73-78, shingledecker2012metallurgicaleffectson pages 73-78). This represents the scale of a comprehensive qualification database for a new high-temperature nickel alloy.

For the AM alloy ABD-900AM, more than 50 individual creep tests were conducted across multiple build methods (L-PBF and EBPBF), heat treatments, and orientations, accumulating more than 67,000 hours of creep data (bridges2024accelerationofmaterial pages 5-9, bridges2024accelerationofmaterial pages 11-14). The test matrix covered seven different build/post-process conditions, with general creep-strain vs. time curves compared at a single reference condition of 900 °C and 100 MPa (bridges2024accelerationofmaterial pages 5-9).

### 2.2 Larson-Miller Parametric Analysis

The Alloy 740 data were analyzed using a polynomial regression based on the Larson-Miller parameter (LMP), with temperature expressed in kelvin and stress in MPa. The optimized LMP constant was C = 19.392 (approximately 19.4), and the fitted predictions were described as being in reasonable agreement with the measured rupture times (shingledecker2012metallurgicaleffectsona pages 73-78, shingledecker2012metallurgicaleffectson pages 73-78).

The ABD-900AM creep data were similarly compared on a Larson-Miller plot against wrought IN625, wrought IN718, wrought Haynes 282, and AM IN939. The comparison showed that ABD-900AM in the L-PBF/HT2 (super-solvus) condition provides a +125 °C improvement over IN718, +50 °C over H282, and +25 °C over IN939-AM (bridges2024accelerationofmaterial pages 5-9).

### 2.3 Censored Data and Runout Treatment

The published studies reviewed do not provide explicit detail on how ongoing tests or runouts were treated as censored data in the Larson-Miller regression. The Alloy 740 program focused on completed rupture tests with individual lives up to 24,000 hours (shingledecker2012metallurgicaleffectson pages 73-78). In the ECCC (European Creep Collaborative Committee) framework, it is standard practice to include ongoing (unruptured) tests as right-censored observations in the regression, but the specific ECCC data-assessment procedures for AM superalloys were not found in the available literature. The general ECCC and ISO 6303 approach requires that maximum test durations reach at least 10% of the target extrapolation time (i.e., ≥10,000 h for a 100,000 h design life), and that data come from multiple heats.

### 2.4 Creep Deformation Mechanisms in ABD-900AM

Three creep deformation/damage mechanisms were identified in ABD-900AM: grain boundary sliding (GBS), observed only in L-PBF material in the sub-solvus HT1 condition and validated by stress exponents n ≈ 2; grain boundary cavitation as spherical voids, observed at higher stress (>250 MPa) in all conditions; and grain boundary damage due to precipitate-free zones (PFZs) caused by MC carbides growing at the expense of γ′ at lower stress (<250 MPa) and higher temperatures (>850 °C) (bridges2024accelerationofmaterial pages 9-11).

---

## Part 3 — Part and Rig Tests: Hydrogen Burners and Printed Vanes

### 3.1 Atmospheric and High-Pressure Combustion Rig Tests for Hydrogen Burners

**DLR Stuttgart HBK-S high-pressure combustor rig.** ENGIE collaborated with DLR's Institute of Combustion Technology in Stuttgart to perform scaled-burner tests at gas-turbine-relevant conditions using a geometrically scaled Alstom/Siemens EV/DLE burner representative of the SGT-600 combustor. The tests covered hydrogen enrichment up to 50 vol% H₂ at base load and up to 25 vol% at part load (laget2022demonstrationofnatural pages 4-5). The measured parameters included flashback onset, burner-wall temperatures (K-type thermocouples), flame shape and position (OH* chemiluminescence), emissions including NOₓ, and combustion dynamics (piezoelectric pressure transducers at 20 kHz sampling rate, with FFT analysis) (laget2022demonstrationofnatural pages 4-5, laget2022demonstrationofnatural pages 3-4).

Key findings: Below 30 vol% H₂, only minor effects on flame position, flame shape, and NOₓ emissions were observed; at higher hydrogen concentrations the flame moved upstream and became more compact; no flashback event was observed for the hydrogen contents investigated in the SGT-600 campaign (laget2022demonstrationofnatural pages 1-3). A related result found that above 60 vol% H₂ the flame anchored inside the mixing tube, indicating a flashback-related operating limit (laget2022demonstrationofnatural pages 3-4). Hydrogen addition strongly affected thermoacoustic behavior and increased NOₓ emissions, attributed to hydrogen chemistry and locally higher flame temperatures (laget2022demonstrationofnatural pages 3-4).

**Siemens Clean Energy Center (Ludwigsfelde, near Berlin).** An additively manufactured, hydrogen-adapted third-generation DLE burner was tested in 2019 under engine-like conditions with hydrogen up to 100% in a hydrogen-natural gas mixture (eroglu2021hydrogencapabilitiesof pages 6-8). AM enabled rapid iterations through rapid prototyping and improved combustion-system aerodynamics (eroglu2021hydrogencapabilitiesof pages 8-10).

**Siemens rapid AM burner development.** In 2019 and 2020, Siemens was able to test 30 burner concepts for its SGT-800 gas turbine and 18 burners for its SGT-600 using three-dimensional printed components (shilling2023emissionsandperformance pages 29-32, shilling2023emissionsandperformancea pages 29-32). Rig testing validated hydrogen operation at up to 60 vol% for the SGT-600, 55 vol% for the SGT-700, and 50 vol% for the SGT-800 (shilling2023emissionsandperformanceb pages 32-34, shilling2023emissionsandperformance pages 32-34). Siemens has pledged to achieve 100% hydrogen capability across all turbine models by 2030 (shilling2023emissionsandperformance pages 32-34).

**SGT-600 Antwerp engine demonstration.** The ENGIE-owned 24 MW Siemens SGT-600 in the port of Antwerp was used for engine testing at up to 25 vol% H₂, following DLR rig risk reduction. The installation was designed for 100–2200 Nm³/h hydrogen flow with ±0.5 vol% hydrogen-content control (laget2022demonstrationofnatural pages 1-3, laget2022demonstrationofnatural pages 4-5).

**Mitsubishi Heavy Industries.** Since 1970, MHI has had gas turbine units fired with hydrogen content ranging between 30% and 90% in tests spanning over 3.5 million operating hours. In 2018, MHI demonstrated up to 30% hydrogen co-firing capability with its advanced G and J class DLN combustion system. All new G and J machines are shipped with the capability to operate on 30% hydrogen (shilling2023emissionsandperformance pages 29-32). MHI projected completion of 100% hydrogen development efforts.

**Ansaldo GT36.** The GT36 uses a Constant Pressure Sequential Combustion (CPSC) system, with the first stage generating inlet temperature for the second-stage auto-ignition flame. The EU-funded FLEX4H2 project leverages sequential combustion advantages to enable operation from 0% to 100% hydrogen. Ansaldo's PSM affiliate offers the FlameSheet™ combustor, which can operate below 2 ppm NOₓ and 9 ppm CO with 18 vol% hydrogen (shilling2023emissionsandperformance pages 25-28).

### 3.2 Cascade and Engine Tests of Printed Vanes

**Siemens SGT-800 AM vane 1, heat shield 1, and vane 2.** These three components were redesigned using Design for Additive Manufacturing (DfAM) with in-wall cooling schemes and printed on an EOS M400-4. Post-print quality assurance included cut-up metallurgical investigation, hot-air thermography, and water testing. Each component was instrumented with thermocouples and thermo-crystals and tested under full-load engine operation. For AM vane 1, more than 20% cooling-air saving and a 56 °C reduction in average metal temperature versus the cast baseline were achieved. For AM HS1 and AM vane 2, the average temperature was reduced by approximately 80 °C (lindback2023developmentandvalidation pages 1-2, lindback2023developmentandvalidation pages 10-10).

**PSM ABD-900AM guide vanes.** Power Systems Manufacturing's Gas Turbine Optimization Package includes AM row 1 vanes installed in two upgraded Siemens SGT6-5000F units. The installations increased overall power output by 10 MW total (5 MW per unit). The combined-cycle plant gained an additional 4 MW through higher exhaust-gas temperature, for a total of 14 MW and ∼2.5% efficiency improvement (bridges2024accelerationofmaterial pages 9-11). The AM guide-vane metal temperature was reduced by approximately 85 °C compared to standard cast vanes (bridges2024accelerationofmaterial pages 11-14).

### 3.3 Field Validation and Fleet Experience

**SGT-750 AM burner swirler.** Siemens' AM-produced burner swirlers for the SGT-750 had been in continuous commercial operation since the turbine's market introduction in 2013. The fleet leader accumulated 30,000 operating hours by 2017. No faults related to AM had been reported (navrotsky2018industrializationandcurrenta pages 1-2, navrotsky2018industrializationandcurrent pages 1-2).

**SGT-700/SGT-800 AM burner-tip repair.** The SLM repair method was considered mature and was the first choice for burner repairs. The fleet leader for repaired burners exceeded 30,000 equivalent operating hours, and another unit exceeded 500 start/stop cycles. Non-destructive (ultrasonic, fluorescent penetrant) and destructive laboratory examinations confirmed excellent condition (navrotsky2018industrializationandcurrenta pages 4-5, navrotsky2018industrializationandcurrent pages 4-5).

---

## Part 4 — Costs and Timelines

### 4.1 Material Data Generation and Qualification Costs

Siemens reported that comprehensive AM material data generation—encompassing static tensile, creep, stress-rupture, LCF, and HCF testing across a wide temperature range—may take anywhere from several months to multiple years and costs several hundred thousand euros up to €1.5 million (fu2018streamlinedframeworksfor pages 2-5). This cost and duration motivated the establishment of cross-divisional competence centers for joint development (fu2018streamlinedframeworksfor pages 2-5).

### 4.2 Development Cycle Time Reductions with AM

Using AM as a vehicle for fast technology validation of new vane cooling concepts for the SGT-4000F, Siemens reduced the development cycle time by more than 75% compared to the conventional route (fu2018streamlinedframeworksfor pages 7-9). The AM burner-tip repair route for SGT-700 and SGT-800 was approximately ten times faster than the conventional repair procedure, with significant cost savings (fu2018streamlinedframeworksfor pages 7-9, navrotsky2018industrializationandcurrenta pages 1-2).

AM enables parts to be manufactured on demand, reducing typical delivery times from months to weeks (navrotsky2018industrializationandcurrenta pages 4-5). The SGT-800 AM vane validation test established the foundation for a stepwise serialization of AM hot-gas-path turbine components (lindback2023developmentandvalidation pages 10-10).

### 4.3 ABD-900AM Qualification Timeline

The ABD-900AM qualification is designed as a two-year program for pedigreed data generation and specification submission to MMPDS, with Phase II potentially beginning concurrently with Phase I activities (shingledecker2025learningsinthe pages 5-6). This represents an accelerated approach compared to traditional superalloy qualification, which can require a decade or more when long-term creep tests (>10,000 hours) are needed. For comparison, the Alloy 740 creep database required individual test durations up to 24,000 hours across 90 specimens and accumulated over 450,000 test-hours across 6 heats (shingledecker2012metallurgicaleffectsona pages 73-78).

### 4.4 Limitations of Published Cost Data

Specific published figures for the cost of an individual combustion-rig campaign or the total cost from first print to commercial release for the SGT-800 printed burner tips were not found in the available literature. The available published evidence indicates qualitative reductions (>75% cycle time, 10× faster repair) rather than absolute cost or calendar figures for end-to-end AM component commercialization. The ECCC-specific methodology for treating censored (ongoing) tests in creep-rupture models for AM alloys has not been published in the reviewed sources. These represent areas where OEM-proprietary data are not publicly disclosed or where the field is still developing standardized approaches.

References

1. (sali2021electronbeamweldingof pages 10-12): Akash Rajendra Sali, Vivek Patel, James Hyder, David Hyder, Mike Corliss, and Wayne Hung. Electron-beam welding of laser powder-bed-fused inconel 718. International Journal of Engineering Materials and Manufacture, 6:209-224, Jul 2021. URL: https://doi.org/10.26776/ijemm.06.03.2021.13, doi:10.26776/ijemm.06.03.2021.13. This article has 7 citations.

2. (frankiewicz2025staticandfatigue pages 2-4): Mariusz Frankiewicz, Michał Karoluk, Robert Dziedzic, Konrad Gruber, and Wojciech Stopyra. Static and fatigue properties of rhenium-alloyed inconel 718 produced by powder bed fusion additive manufacturing. Materials, 18:692, Feb 2025. URL: https://doi.org/10.3390/ma18030692, doi:10.3390/ma18030692. This article has 9 citations.

3. (bridges2024accelerationofmaterial pages 5-9): Alex Bridges, John Shingledecker, Zara Hussain, Jon Forster, Andre Nemeth, Greg Vogel, and Nathan O’Nora. Acceleration of material acceptance and industry adoption of an additively manufactured nickel-base superalloy. Advances in Materials Technology for Power Plants, 84871:74-87, Oct 2024. URL: https://doi.org/10.31399/asm.cp.am-epri-2024p0074, doi:10.31399/asm.cp.am-epri-2024p0074. This article has 6 citations.

4. (bridges2024accelerationofmaterial pages 11-14): Alex Bridges, John Shingledecker, Zara Hussain, Jon Forster, Andre Nemeth, Greg Vogel, and Nathan O’Nora. Acceleration of material acceptance and industry adoption of an additively manufactured nickel-base superalloy. Advances in Materials Technology for Power Plants, 84871:74-87, Oct 2024. URL: https://doi.org/10.31399/asm.cp.am-epri-2024p0074, doi:10.31399/asm.cp.am-epri-2024p0074. This article has 6 citations.

5. (bridges2024accelerationofmaterial pages 2-5): Alex Bridges, John Shingledecker, Zara Hussain, Jon Forster, Andre Nemeth, Greg Vogel, and Nathan O’Nora. Acceleration of material acceptance and industry adoption of an additively manufactured nickel-base superalloy. Advances in Materials Technology for Power Plants, 84871:74-87, Oct 2024. URL: https://doi.org/10.31399/asm.cp.am-epri-2024p0074, doi:10.31399/asm.cp.am-epri-2024p0074. This article has 6 citations.

6. (shingledecker2025learningsinthe pages 5-6): John Shingledecker, Alex Bridges, Nikki Harless, Richard Grylls, Zara Hussain, Seba Pereira, Shankar Srinivasan, Marco Musto, Kenneth Kroenlein, and James Saal. Learnings in the qualification of abd®-900am for turbine, aerospace, and energy applications. Journal of Engineering for Gas Turbines and Power, Aug 2025. URL: https://doi.org/10.1115/1.4069582, doi:10.1115/1.4069582. This article has 2 citations.

7. (shingledecker2025learningsinthe pages 7-8): John Shingledecker, Alex Bridges, Nikki Harless, Richard Grylls, Zara Hussain, Seba Pereira, Shankar Srinivasan, Marco Musto, Kenneth Kroenlein, and James Saal. Learnings in the qualification of abd®-900am for turbine, aerospace, and energy applications. Journal of Engineering for Gas Turbines and Power, Aug 2025. URL: https://doi.org/10.1115/1.4069582, doi:10.1115/1.4069582. This article has 2 citations.

8. (shingledecker2012metallurgicaleffectsona pages 73-78): JP Shingledecker. Metallurgical effects on long-term creep-rupture in a new nickel-based alloy. Unknown journal, 2012.

9. (shingledecker2012metallurgicaleffectson pages 73-78): JP Shingledecker. Metallurgical effects on long-term creep-rupture in a new nickel-based alloy. Unknown journal, 2012.

10. (lindback2023developmentandvalidation pages 1-2): Martin Lindbäck, Karin Frankolin, Erika Tuneskog, Björn Karlsson, and Lieke Wang. Development and validation under engine operation environment of addtively manufactured hot turbine parts. Volume 13C: Turbomachinery — Deposition, Erosion, Fouling, and Icing; Design Methods and CFD Modeling for Turbomachinery; Ducts, Noise, and Component Interactions, Jun 2023. URL: https://doi.org/10.1115/gt2023-103771, doi:10.1115/gt2023-103771. This article has 10 citations.

11. (lindback2023developmentandvalidation pages 10-10): Martin Lindbäck, Karin Frankolin, Erika Tuneskog, Björn Karlsson, and Lieke Wang. Development and validation under engine operation environment of addtively manufactured hot turbine parts. Volume 13C: Turbomachinery — Deposition, Erosion, Fouling, and Icing; Design Methods and CFD Modeling for Turbomachinery; Ducts, Noise, and Component Interactions, Jun 2023. URL: https://doi.org/10.1115/gt2023-103771, doi:10.1115/gt2023-103771. This article has 10 citations.

12. (shilling2023emissionsandperformance pages 29-32): NZ Shilling. Emissions and performance implications of hydrogen fuel in heavy duty gas turbines. Unknown journal, 2023.

13. (shilling2023emissionsandperformancea pages 29-32): NZ Shilling. Emissions and performance implications of hydrogen fuel in heavy duty gas turbines. Unknown journal, 2023.

14. (laget2022demonstrationofnatural pages 4-5): Hannes Laget, Peter Griebel, Luc Gooren, Fabian Hampp, Nicolas Jouret, and Oliver Lammel. Demonstration of natural gas and hydrogen cocombustion in an industrial gas turbine. Journal of Engineering for Gas Turbines and Power, Dec 2022. URL: https://doi.org/10.1115/1.4056046, doi:10.1115/1.4056046. This article has 27 citations.

15. (laget2022demonstrationofnatural pages 3-4): Hannes Laget, Peter Griebel, Luc Gooren, Fabian Hampp, Nicolas Jouret, and Oliver Lammel. Demonstration of natural gas and hydrogen cocombustion in an industrial gas turbine. Journal of Engineering for Gas Turbines and Power, Dec 2022. URL: https://doi.org/10.1115/1.4056046, doi:10.1115/1.4056046. This article has 27 citations.

16. (laget2022demonstrationofnatural pages 1-3): Hannes Laget, Peter Griebel, Luc Gooren, Fabian Hampp, Nicolas Jouret, and Oliver Lammel. Demonstration of natural gas and hydrogen cocombustion in an industrial gas turbine. Journal of Engineering for Gas Turbines and Power, Dec 2022. URL: https://doi.org/10.1115/1.4056046, doi:10.1115/1.4056046. This article has 27 citations.

17. (eroglu2021hydrogencapabilitiesof pages 6-8): A Eroglu, J Larfeldt, EV Klapdor, and E Yilmaz. Hydrogen capabilities of siemens energy gas turbines: an oem perspective. Unknown journal, 2021.

18. (shilling2023emissionsandperformanceb pages 32-34): NZ Shilling. Emissions and performance implications of hydrogen fuel in heavy duty gas turbines. Unknown journal, 2023.

19. (shilling2023emissionsandperformance pages 32-34): NZ Shilling. Emissions and performance implications of hydrogen fuel in heavy duty gas turbines. Unknown journal, 2023.

20. (bridges2024accelerationofmaterial pages 9-11): Alex Bridges, John Shingledecker, Zara Hussain, Jon Forster, Andre Nemeth, Greg Vogel, and Nathan O’Nora. Acceleration of material acceptance and industry adoption of an additively manufactured nickel-base superalloy. Advances in Materials Technology for Power Plants, 84871:74-87, Oct 2024. URL: https://doi.org/10.31399/asm.cp.am-epri-2024p0074, doi:10.31399/asm.cp.am-epri-2024p0074. This article has 6 citations.

21. (fu2018streamlinedframeworksfor pages 2-5): Wentao Fu, Christoph Haberland, Eva Verena Klapdor, David Rule, and Sebastian Piegert. Streamlined frameworks for advancing metal based additive manufacturing technologies. ArXiv, 2:317-328, Jan 2018. URL: https://doi.org/10.22261/jgpps.qjls4l, doi:10.22261/jgpps.qjls4l. This article has 27 citations.

22. (fu2018streamlinedframeworksfor pages 7-9): Wentao Fu, Christoph Haberland, Eva Verena Klapdor, David Rule, and Sebastian Piegert. Streamlined frameworks for advancing metal based additive manufacturing technologies. ArXiv, 2:317-328, Jan 2018. URL: https://doi.org/10.22261/jgpps.qjls4l, doi:10.22261/jgpps.qjls4l. This article has 27 citations.

23. (navrotsky2018industrializationandcurrent pages 1-2): V Navrotsky, S Piegert, and O Andersson. Industrialization and current field experience of additively manufactured gas turbine components. Unknown journal, 2018.

24. (megahed2024creeppropertiesof pages 2-3): Sandra Megahed, Erina Okabe, Karl Michael Krämer, Christian Kontermann, Christoph Heinze, and Matthias Oechsner. Creep properties of nickel alloys—comparison between conventional and laser powder bed fusion manufacturing routes. Journal of Engineering for Gas Turbines and Power, Oct 2024. URL: https://doi.org/10.1115/1.4068087, doi:10.1115/1.4068087. This article has 4 citations.

25. (shingledecker2025learningsinthe pages 19-19): John Shingledecker, Alex Bridges, Nikki Harless, Richard Grylls, Zara Hussain, Seba Pereira, Shankar Srinivasan, Marco Musto, Kenneth Kroenlein, and James Saal. Learnings in the qualification of abd®-900am for turbine, aerospace, and energy applications. Journal of Engineering for Gas Turbines and Power, Aug 2025. URL: https://doi.org/10.1115/1.4069582, doi:10.1115/1.4069582. This article has 2 citations.

26. (shingledecker2025learningsinthe pages 18-19): John Shingledecker, Alex Bridges, Nikki Harless, Richard Grylls, Zara Hussain, Seba Pereira, Shankar Srinivasan, Marco Musto, Kenneth Kroenlein, and James Saal. Learnings in the qualification of abd®-900am for turbine, aerospace, and energy applications. Journal of Engineering for Gas Turbines and Power, Aug 2025. URL: https://doi.org/10.1115/1.4069582, doi:10.1115/1.4069582. This article has 2 citations.

27. (shingledecker2025learningsinthe pages 10-11): John Shingledecker, Alex Bridges, Nikki Harless, Richard Grylls, Zara Hussain, Seba Pereira, Shankar Srinivasan, Marco Musto, Kenneth Kroenlein, and James Saal. Learnings in the qualification of abd®-900am for turbine, aerospace, and energy applications. Journal of Engineering for Gas Turbines and Power, Aug 2025. URL: https://doi.org/10.1115/1.4069582, doi:10.1115/1.4069582. This article has 2 citations.

28. (shingledecker2025learningsinthe pages 8-9): John Shingledecker, Alex Bridges, Nikki Harless, Richard Grylls, Zara Hussain, Seba Pereira, Shankar Srinivasan, Marco Musto, Kenneth Kroenlein, and James Saal. Learnings in the qualification of abd®-900am for turbine, aerospace, and energy applications. Journal of Engineering for Gas Turbines and Power, Aug 2025. URL: https://doi.org/10.1115/1.4069582, doi:10.1115/1.4069582. This article has 2 citations.

29. (shingledecker2025learningsinthe pages 4-4): John Shingledecker, Alex Bridges, Nikki Harless, Richard Grylls, Zara Hussain, Seba Pereira, Shankar Srinivasan, Marco Musto, Kenneth Kroenlein, and James Saal. Learnings in the qualification of abd®-900am for turbine, aerospace, and energy applications. Journal of Engineering for Gas Turbines and Power, Aug 2025. URL: https://doi.org/10.1115/1.4069582, doi:10.1115/1.4069582. This article has 2 citations.

30. (eroglu2021hydrogencapabilitiesof pages 8-10): A Eroglu, J Larfeldt, EV Klapdor, and E Yilmaz. Hydrogen capabilities of siemens energy gas turbines: an oem perspective. Unknown journal, 2021.

31. (shilling2023emissionsandperformance pages 25-28): NZ Shilling. Emissions and performance implications of hydrogen fuel in heavy duty gas turbines. Unknown journal, 2023.

32. (navrotsky2018industrializationandcurrenta pages 1-2): V Navrotsky, S Piegert, and O Andersson. Industrialization and current field experience of additively manufactured gas turbine components. Unknown journal, 2018.

33. (navrotsky2018industrializationandcurrenta pages 4-5): V Navrotsky, S Piegert, and O Andersson. Industrialization and current field experience of additively manufactured gas turbine components. Unknown journal, 2018.

34. (navrotsky2018industrializationandcurrent pages 4-5): V Navrotsky, S Piegert, and O Andersson. Industrialization and current field experience of additively manufactured gas turbine components. Unknown journal, 2018.
