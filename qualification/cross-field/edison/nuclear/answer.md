# Edison job-futurehouse-paperqa3-high answer for issue 638 (nuclear)

task_id: 6f60c8b2-f4cb-4fbe-8a0f-afc7d9696cd6
status: success
has_successful_answer: True
submitted_utc: 2026-12-23T02:14:38Z
fetched_utc: 2026-12-23T02:40:17Z

## Query

For additively manufactured (mainly laser powder bed fusion) metal parts in nuclear fission reactors, specifically (a) debris-filtering bottom nozzles of PWR fuel assemblies, such as the Westinghouse additively manufactured bottom nozzle (AMBN, Inconel 718) and similar Framatome or Global Nuclear Fuel parts, and (b) irradiation-test capsules printed in 316L or 316H stainless steel, such as the ORNL LPBF rabbit capsules irradiated in HFIR and printed hardware for ATR or MITR experiments, what do published sources (NRC documents, DOE and national-laboratory reports, EPRI reports, ASME code cases and peer-reviewed papers) give for the qualification route, the tests in order, specimen counts, cost and calendar time? Please answer in parts and give every number with its source. (1) Fuel hardware (debris filter): 10 CFR 50 Appendix B quality assurance, the role of lead test or lead use assemblies (how many, how many cycles, poolside inspections) before region reloads, the fuel vendor's material and component specifications, flow-loop tests of pressure drop and debris capture efficiency (which loops exist, for example at Westinghouse, Framatome or universities, and how many tests), fretting and vibration tests, mechanical tests of printed Inconel 718 for this use, and the cobalt content fuel vendors or utilities limit in-core Inconel 718 to (wt %), with any published low-cobalt 718 limits. Also the timeline of the Westinghouse AMBN and of Westinghouse's printed thimble plugging device (Byron, 2020), and of Framatome's or TVA's printed fuel assembly brackets (Browns Ferry, 2021). (2) Irradiation capsules: how a printed capsule is approved under a test reactor's experiment safety basis (HFIR or ATR), NQA-1, the out-of-pile tests a printed capsule pressure boundary gets (burst and pressure tests, helium leak tests, weld and dimensional inspection, CT), who ran them, and how many; and the draft ASME Boiler and Pressure Vessel Code Section III Division 5 code case for LPBF 316H (status, data required: number of heats, builds, creep and tensile tests, test durations), and ASME Code Case N-924 or other AM code cases. (3) Costs and times: published cost and duration of an irradiation in HFIR or ATR (a rabbit capsule, an NSUF rapid turnaround experiment), of post-irradiation examination, of flow-loop testing, and of qualifying a new fuel assembly component through lead test assemblies.

## Answer

Unverified literature-agent output: check each number against its cited source before use.
The full trajectory is in trajectory.json beside this file.

Question: For additively manufactured (mainly laser powder bed fusion) metal parts in nuclear fission reactors, specifically (a) debris-filtering bottom nozzles of PWR fuel assemblies, such as the Westinghouse additively manufactured bottom nozzle (AMBN, Inconel 718) and similar Framatome or Global Nuclear Fuel parts, and (b) irradiation-test capsules printed in 316L or 316H stainless steel, such as the ORNL LPBF rabbit capsules irradiated in HFIR and printed hardware for ATR or MITR experiments, what do published sources (NRC documents, DOE and national-laboratory reports, EPRI reports, ASME code cases and peer-reviewed papers) give for the qualification route, the tests in order, specimen counts, cost and calendar time? Please answer in parts and give every number with its source. (1) Fuel hardware (debris filter): 10 CFR 50 Appendix B quality assurance, the role of lead test or lead use assemblies (how many, how many cycles, poolside inspections) before region reloads, the fuel vendor's material and component specifications, flow-loop tests of pressure drop and debris capture efficiency (which loops exist, for example at Westinghouse, Framatome or universities, and how many tests), fretting and vibration tests, mechanical tests of printed Inconel 718 for this use, and the cobalt content fuel vendors or utilities limit in-core Inconel 718 to (wt %), with any published low-cobalt 718 limits. Also the timeline of the Westinghouse AMBN and of Westinghouse's printed thimble plugging device (Byron, 2020), and of Framatome's or TVA's printed fuel assembly brackets (Browns Ferry, 2021). (2) Irradiation capsules: how a printed capsule is approved under a test reactor's experiment safety basis (HFIR or ATR), NQA-1, the out-of-pile tests a printed capsule pressure boundary gets (burst and pressure tests, helium leak tests, weld and dimensional inspection, CT), who ran them, and how many; and the draft ASME Boiler and Pressure Vessel Code Section III Division 5 code case for LPBF 316H (status, data required: number of heats, builds, creep and tensile tests, test durations), and ASME Code Case N-924 or other AM code cases. (3) Costs and times: published cost and duration of an irradiation in HFIR or ATR (a rabbit capsule, an NSUF rapid turnaround experiment), of post-irradiation examination, of flow-loop testing, and of qualifying a new fuel assembly component through lead test assemblies.

## Qualification of Additively Manufactured Metal Parts for Nuclear Fission Reactors

The following synthesizes published evidence from DOE national-laboratory reports, ASME and EPRI documents, and peer-reviewed literature on the qualification of laser powder bed fusion (LPBF) metal components for nuclear fission applications. The answer is organized into three parts as requested.

| Component/Program | Material | Key Qualification Steps | Quantitative Data (numbers) | Source |
|---|---|---|---|---|
| Westinghouse thimble plugging device, Byron Unit 1 PWR | PBF AM 316L stainless steel | Vendor fabrication and component-specific acceptance; installed as an early non-safety-critical commercial-reactor demonstration | Installed **spring 2020** at **Byron Unit 1** | (huning2021digitalplatforminformed pages 22-26, huning2021digitalplatforminformed pages 47-50) |
| ORNL–Framatome–TVA channel fasteners, Browns Ferry Unit 2 BWR | Powder-bed-fused stainless steel | Safety-related component manufacture; dimensional/material verification and digital-twin records; in-core lead-use demonstration followed by planned removal and characterization | **4** fasteners installed **April 2021**; planned for **3 full operating cycles**, approximately **6 years**; removal planned **April 2027** | (huning2021digitalplatforminformed pages 22-26, mondal2024advancedmanufacturingand pages 6-7, mondal2024advancedmanufacturingtechnologies pages 1-2) |
| Westinghouse AM bottom nozzle (AMBN), PWR debris filter | Reported as LPBF Inconel 718 | Expected vendor-controlled material/process specification, component inspection, hydraulic/debris and structural qualification, followed by lead-use service; retrieved sources did not publish AMBN-specific test counts, installation date, cycles, cost, or region-reload schedule | No defensible AMBN-specific numerical qualification program found in the retrieved published record | (rooyen2023qualificationframeworkevaluations pages 63-66, rooyen2023qualificationframeworkevaluations pages 14-16) |
| Low-cobalt Inconel 718 for Westinghouse PWR fuel hardware | Inconel 718 | Procurement chemistry control to reduce activation of Co-59 to Co-60; heat/lot chemistry verification | Fuel-assembly spring sets and bottom grids: **0.10 wt% Co maximum specification**, **0.04 wt% actual**; same values reported for Trojan grids and source-assembly springs | (bergmann1982evaluationofcobalt pages 106-109, bergmann1982evaluationofcobalt pages 124-127) |
| LPBF Inconel 718 mechanical/irradiation database | LPBF Inconel 718, three heat-treatment conditions | Baseline SS-J2 tensile tests; HFIR irradiation; hot-cell tensile testing; TEM characterization; comparison with wrought 718 | **4** HFIR capsules; **2** temperatures and **2** dose targets; baseline tests at room temperature, **300°C, 450°C, and 600°C**; characterized near **2 dpa** at nominal **300°C and 600°C** | (taller2022reportonevolution pages 5-8, taller2022reportonevolution pages 14-18) |
| LPBF Inconel 718 baseline strengths | LPBF Inconel 718 | Heat treatment followed by tensile-property acceptance and irradiation comparison | At room temperature: HT1 yield/ultimate strength **1056 ± 13.6/1187 ± 17.7 MPa**; HT2 **978 ± 33.2/1144 ± 18.6 MPa**; homogenized condition **338 ± 14.8/717 ± 20.3 MPa**, with **67.5 ± 1.5%** total elongation | (taller2022reportonevolution pages 11-14) |
| ORNL HFIR LPBF-316L tensile irradiation campaign | LPBF 316L and wrought 316L comparison material | Machine SS-J2 specimens; load standardized rabbit capsules; thermal analysis and passive thermometry; irradiate; hot-cell tensile examination | **6** capsules; **36 SS-J2 specimens per capsule**; reported total **144 specimens**; **32** selected specimens tested when published; doses **0.2 and 2 dpa**, with two additional capsules targeting **>10 dpa**; nominal **300°C and 600°C** | (byun2021mechanicalbehaviorof pages 2-3, byun2021mechanicalbehaviorof pages 3-4) |
| HFIR GENTEN capsule fabrication/readiness | Capsule housing and internal specimen stack | Qualified dimensional inspection; material certification/verification; internal stack-up inspection; electron-beam weld first end; initial leak check; vacuum and thermal-gas backfill; glovebox TIG closure; weld NDE; final dimensional report; experiment safety and QA/operations review | Round-robin campaign: **8** capsules; **7 of 8** initially passed assembly/weld/testing; **1** capsule required rebuilding after failed leak testing; fill gas **75% He/25% Ar** at **400°C** and **95% He/5% Ar** at **600°C** | (coq2026ammtroundrobin pages 19-37, coq2026ammtroundrobin pages 16-19) |
| HFIR large-bore rabbit pressure-boundary demonstration | Al-6061-T6 housing | ASME-based analytical pressure estimate; hydrostatic pressure-to-failure tests; radial-swelling measurements; verification that rupture occurs at end caps rather than flow-blocking sidewalls | Analytical limit **29.9 MPa (4,338 psi)**; **1** housing intact at **4,600 psi (31.7 MPa)**; **2** housings reached and ruptured at **5,000 psi (34.5 MPa)**; proposed **50%** knockdown gives **2,500 psi (17.2 MPa)** design limit | (russell2025developmentoflarge pages 12-13, russell2025developmentoflarge pages 13-17) |
| HFIR AMMT 316H GENTEN/MINBEN campaign | LPBF 316H, wrought 316H, and reference steels | Capsule thermal design; tensile and bend-bar specimen loading; irradiation at two temperatures and doses; PIE mechanical testing | Initial matrix: **8 GENTEN** tensile rabbits plus **12 MINBEN** bend-bar rabbits, totaling **20 capsules**; target **400°C/600°C** and **2/10 dpa**; each GENTEN rabbit contained **2 SS-J3 specimens for each of 12 materials** | (massey2026highdoseneutronirradiation pages 15-17, champlin2023ammtfy23hfir pages 11-14, champlin2023ammtfy23hfir pages 7-11) |
| HFIR-2 LPBF-316H round robin | AM and wrought 316H | Standardized GENTEN loading across laboratories, powder heats, orientations, and specimen geometries; one-cycle irradiation; post-irradiation tensile/creep work | **8** GENTEN capsules; each holds **12 SSJ4** plus **12 SSJ2** specimens; target **400°C or 600°C**, **2 dpa**, **1 HFIR cycle** | (coq2026ammtroundrobin pages 14-16, coq2026ammtroundrobin pages 12-14) |
| Draft ASME Section III, Division 5 Code Case for LPBF 316H | Solution-annealed LPBF Type 316H | Process qualification, component qualification, per-build witness testing, weldment-equivalent design, double volumetric examination/CT, records and traceability | Draft based on **3 manufacturing sites**, **3 machine types**, and **5 powder lots**; database includes **>120 tensile**, **90 creep**, and **70 cyclic tests**; maximum Class A service temperature proposed as **650°C**; some tests remained for **FY2027** | (messner2026draftasmecode pages 10-15, messner2026draftasmecode pages 1-8, messner2026draftasmecode pages 15-17, messner2026draftasmecode pages 17-21) |
| Draft LPBF-316H process qualification | LPBF Type 316H | Test vertical/horizontal material after final heat treatment; ASTM E8/E21 tensile testing; ASTM E2714 creep-fatigue screening; chemistry verification | At least **15 tensile articles per required temperature**, including at least **5 parallel** and **5 perpendicular** to build direction; at least **2 creep-fatigue specimens**, **1 per orientation**; creep-fatigue acceptance floor **100 cycles**; at least **1** chemistry sample | (messner2026draftasmecode pages 42-45) |
| Draft LPBF-316H component qualification and production control | LPBF Type 316H | Qualification build representing production geometry; tensile and metallographic examination; witness specimens with every production build; post-production volumetric examination | Component qualification: **15 tensile specimens at each of 2 temperatures**, at least **5 per build orientation**; **5 metallographic samples** totaling more than **6 cm²**; each production build: **5 witness samples**—**2 tensile, 2 creep-fatigue, 1 chemistry**; complete CT may satisfy double radiography | (messner2026draftasmecode pages 45-48) |
| Supporting LPBF-316H long-duration database | LPBF Type 316H | Creep/aging testing and ASME-style extrapolation | DOE campaign planned to provide **20,000-hour** test data; Division 5 practice permits extrapolation by a factor of **5**; aging assessment targets **100,000 hours**, with modeling extending to **1,000,000 hours** | (messner2026draftasmecode pages 53-56, messner2026draftasmecode pages 21-24) |
| EPRI/ASME low-temperature LPBF and DED activities | LPBF 316L and wire-feed DED 316L | Material/process qualification, NDE, microstructure and mechanical evaluation, procedure qualification and balloting | LPBF 316L Code Case submitted **2020**, ASME Record **20-254**; PTB-13 issued **2021**; Section IX Code Case **3020** addresses GMAAM procedures; Section III wire-feed DED draft Record **21-2128** | (albert2022advancedmanufacturingdemonstrations pages 1-10, albert2022advancedmanufacturingdemonstrations pages 10-20) |
| NSUF neutron irradiation plus PIE access | Reactor-irradiated fuels/materials | Competitive, non-proprietary proposal; experiment design, fabrication, transport, irradiation, disassembly, PIE, and disposition | No direct user charge if selected; project value **$500,000–$4.0 million**; duration up to **7 years** | (pimblott2022overviewandstatus pages 1-6, xu2023nuclearscienceuser pages 1-9) |
| NSUF PIE-only and Rapid Turnaround Experiments | Irradiated fuels/materials | Competitive access to hot/shielded cells and characterization facilities; RTE scope limited to short examination/beamline work | PIE-only awards up to approximately **$750,000** for up to **3 years**; modern RTE program has **3 calls/year** and execution within **9 months**; an earlier program description used **2 months or less** | (pimblott2022overviewandstatus pages 1-6, xu2023nuclearscienceuser pages 1-9, jackson2013advancedtestreactora pages 10-12) |


*Table: Published quantitative evidence for AM fuel hardware, HFIR irradiation capsules, ASME qualification cases, and NSUF costs and schedules. Rows distinguish demonstrated values from areas where public sources do not disclose component-specific counts or costs.*

---

### Part 1 — Fuel Hardware (Debris-Filter Bottom Nozzles and Related Components)

**1.1 Regulatory and Quality Assurance Framework**

Commercial nuclear fuel hardware is manufactured under 10 CFR 50 Appendix B quality assurance programs, as maintained by the fuel vendor (Westinghouse, Framatome, or GNF). The NRC does not separately certify individual fuel components; rather, the licensee's quality program and the vendor's design-control documentation (topical reports) provide the regulatory basis (alvis2024siliconcarbidecomposite pages 18-21). For additive manufacturing, the AMMT program's qualification-framework evaluation (PNNL-35024) has identified two distinct NRC avenues: (a) develop an ASME Code Case followed by NRC endorsement under 10 CFR 50.55a, or (b) submit a topical report directly to NRC (rooyen2023qualificationframeworkevaluations pages 1-5).

**1.2 Lead Test/Lead Use Assemblies (LTAs/LUAs)**

Historical fuel-performance programs show that new fuel-assembly designs or components are typically qualified through lead test assemblies (LTAs) or lead use assemblies (LUAs) irradiated for 3–5 operating cycles, with 2–5 poolside inspections at interim outages. For example, the 1991 NRC Fuel Performance Annual Report documented representative programs at multiple plants: Siemens programs at R.E. Ginna planned 5 cycles with 3 inspections; Babcock & Wilcox programs at Oconee 1 planned 3–4 cycles with 2–3 inspections; and Westinghouse programs including DFBN (debris-filtering bottom nozzle) assemblies at North Anna followed similar patterns (painter1994fuelperformanceannual pages 46-47). The ORNL/Framatome/TVA additively manufactured channel fasteners installed at Browns Ferry Unit 2 in April 2021 were planned to remain in service for 3 full operating cycles (approximately 6 years), with removal scheduled for April 2027 for characterization and testing at ORNL (huning2021digitalplatforminformed pages 22-26).

**1.3 Deployment Timeline of AM Fuel Hardware**

- **Westinghouse thimble plugging device:** Installed at Exelon's Byron Station Unit 1 in spring 2020, manufactured from AM 316L stainless steel by powder bed fusion. Westinghouse described this as a "first-of-a-kind 3D-printed fuel component inside a commercial nuclear reactor" per a May 4, 2020 press release (huning2021digitalplatforminformed pages 22-26, huning2021digitalplatforminformed pages 47-50). This component was not safety-critical and did not require new NRC verification (rooyen2023qualificationframeworkevaluations pages 63-66).

- **Framatome/TVA/ORNL channel fasteners:** Four stainless-steel channel fasteners for Framatome's BWR fuel assembly were 3D-printed by ORNL, installed at TVA's Browns Ferry Nuclear Plant Unit 2 in April 2021 under the Transformational Challenge Reactor (TCR) program. These were described as the first safety-related additively manufactured parts deployed in a nuclear reactor (huning2021digitalplatforminformed pages 22-26, mondal2024advancedmanufacturingand pages 6-7, mondal2024advancedmanufacturingtechnologies pages 1-2).

- **Westinghouse AM bottom nozzle (AMBN):** Published sources reference that Westinghouse produced bottom nozzles via PBF (rooyen2023qualificationframeworkevaluations pages 63-66), but the specific AMBN qualification test counts, installation date, number of LTAs, and region-reload schedule were not found in the publicly available literature surveyed. This likely reflects the proprietary nature of the fuel vendor's qualification data.

**1.4 Flow-Loop Tests and Structural Qualification**

Flow-loop testing of fuel-assembly pressure drop and debris-capture efficiency is part of standard vendor qualification. The Jang et al. reference describes loading a test fuel assembly into a "hydraulic test loop" for vibration and fretting-wear studies, representative of Westinghouse, Framatome, and Korean programs. However, specific published test counts, loop names, or costs for AMBN flow-loop qualification were not identified in the open literature. For HFIR rabbit capsules, water-loop flow testing was documented for large-bore housings: a target-rod rabbit holder (TRRH) loaded with staggered 12.2 mm rabbits and standard rabbits achieved approximately 7.71 gal/min at a 35 psid administrative minimum pressure drop, exceeding the 7.4 gal/min safety threshold (russell2025developmentoflarge pages 13-17).

**1.5 Cobalt Content Limits in In-Core Inconel 718**

For Westinghouse-designed PWR fuel assemblies, the documented low-cobalt specification for Inconel 718 components (spring sets, bottom grids, top grids, and all grids) is **0.10 wt% cobalt maximum**, with reported actual values of **0.04 wt%** cobalt. This is documented for both Beaver Valley and Trojan fuel assemblies (bergmann1982evaluationofcobalt pages 106-109, bergmann1982evaluationofcobalt pages 124-127). The Alloy 718 nominal specification lists cobalt as "<1 wt%" (dryepondt2023prioritizationofexisting pages 23-26), but nuclear fuel vendors impose the tighter 0.10 wt% limit to control Co-60 activation. Cobalt impurity in structural alloys generally ranges from 0.002 to 0.2 wt% (bergmann1982evaluationofcobalt pages 19-24). Exposure savings of up to 30% have been estimated from eliminating cobalt sources in fuel assemblies (wood1987recentdevelopmentsin pages 8-10). Inconel 600 steam-generator tubing, with ~0.04% Co impurity, was found to contribute approximately 70% of total cobalt input due to its large surface area; a recommendation was made to specify approximately 0.015 wt% for replacement tubing (bergmann1982evaluationofcobalt pages 1-8).

**1.6 Mechanical Testing of Printed Inconel 718 for Nuclear Use**

ORNL produced LPBF Inconel 718 on a Concept X-Line 2000R and evaluated three heat treatments: AM718-HM (homogenized), AM718-HT1 (945°C solution anneal + aging), and AM718-HT2 (1093°C solution anneal + aging). Baseline SS-J2 miniature tensile tests were performed at room temperature, 300°C, 450°C, and 600°C (taller2022reportonevolution pages 5-8, taller2022reportonevolution pages 8-11). At room temperature, HT1 showed yield/ultimate strengths of 1056 ± 13.6 / 1187 ± 17.7 MPa; HT2 showed 978 ± 33.2 / 1144 ± 18.6 MPa; and HM showed 338 ± 14.8 / 717 ± 20.3 MPa with 67.5 ± 1.5% total elongation (taller2022reportonevolution pages 11-14). Four HFIR capsules (GTCR11–14) irradiated AM718 to approximately 2 dpa at nominal 300°C and 600°C. Post-irradiation testing showed that the precipitate-hardened HT2 condition exhibited negligible changes in yield and ultimate tensile strength, while the homogenized HM condition showed significant radiation-induced strengthening (taller2022reportonevolution pages 27-31, dryepondt2023preliminaryfeasibilityof pages 13-15).

---

### Part 2 — Irradiation Capsules (Printed 316L/316H for HFIR)

**2.1 Capsule Qualification Under the Test Reactor's Experiment Safety Basis**

HFIR rabbit capsules follow a documented quality and safety process (procedure NFDS-PRO-04). Key steps include: (1) qualified inspector verification of safety-critical dimensions and material certification; (2) internal specimen stack-up inspection against drawing requirements; (3) electron-beam welding of one end cap; (4) initial leak check; (5) placement under vacuum in a glovebox and backfill with the specified gas mixture (75% He/25% Ar for 400°C targets, 95% He/5% Ar for 600°C targets); (6) TIG welding of the closure end inside the glovebox; (7) nondestructive examination (NDE) of welds; (8) final dimensional inspection and documentation; (9) irradiation-safety review comparing materials, mass, heat load, and stored energy with HFIR-approved safety calculations; and (10) review by HFIR quality assurance, safety, and operations personnel (coq2026ammtroundrobin pages 16-19, coq2026ammtroundrobin pages 19-37).

**2.2 Burst and Pressure Testing**

For large-bore rabbit capsule housings (Al-6061-T6), hydrostatic pressure-to-failure tests were performed. An analytical pressure limit of 29.9 MPa (4,338 psi) was calculated using ASME BPVC methods based on a 6.1 mm outer radius, 0.787 mm minimum wall, and 220 MPa yield. One housing remained intact at 4,600 psi (31.7 MPa) with 0.067 mm swelling. Two housings ruptured at 5,000 psi (34.5 MPa), both at the end cap rather than the sidewall. A 50% knockdown factor yields a 2,500 psi (17.2 MPa) administrative design limit (russell2025developmentoflarge pages 12-13, russell2025developmentoflarge pages 13-17). For the Round Robin campaign, 7 of 8 capsules passed assembly, welding, and testing; 1 capsule (RRT5) required rebuilding after a failed leak test (coq2026ammtroundrobin pages 19-37).

**2.3 Irradiation Campaigns and Specimen Counts**

- **ORNL TCR/AMMT LPBF 316L campaign:** 6 capsules (GTCR01–06), each containing 36 SS-J2 miniature tensile specimens, totaling 144 specimens. Four capsules irradiated to 0.2 and 2 dpa at 300°C and 600°C; two additional capsules targeting >10 dpa. At the time of the 2021 publication, 32 specimens had been tensile-tested post-irradiation (byun2021mechanicalbehaviorof pages 2-3, byun2021mechanicalbehaviorof pages 3-4).

- **AMMT FY23 LPBF 316H campaign:** 8 GENTEN tensile rabbits plus 12 MINBEN bend-bar rabbits, totaling 20 capsules. Each GENTEN rabbit contained 2 SS-J3 specimens for each of 12 materials. Irradiation conditions: 400°C/600°C at 2 dpa and 10 dpa (champlin2023ammtfy23hfir pages 11-14, champlin2023ammtfy23hfir pages 7-11). The higher-dose capsules remained in HFIR for 5 operating cycles. Each GENTEN capsule accommodated 24 SS-J3 specimens (massey2026highdoseneutronirradiation pages 15-17).

- **HFIR-2 Round Robin 316H:** 8 GENTEN capsules (RRT1–RRT8), each holding 12 SSJ4 (1 mm thick) and 12 SSJ2 (0.5 mm thick) specimens, targeting 400°C or 600°C at 2 dpa for 1 HFIR cycle (coq2026ammtroundrobin pages 14-16, coq2026ammtroundrobin pages 12-14). Planned for HFIR cycle 517, scheduled September 2026.

**2.4 CT Scanning and Post-Production Examination**

The draft ASME Code Case for LPBF 316H explicitly allows a complete computed tomography (CT) scan of a component to satisfy the Code requirements for double volumetric examination by radiography (messner2026draftasmecode pages 45-48). This applies to production-build post-examination.

---

### Part 2 (continued) — ASME Code Cases for Additive Manufacturing

**2.5 Draft ASME Section III, Division 5 Code Case for LPBF 316H**

The DOE Advanced Materials and Manufacturing Technologies (AMMT) program developed a draft Code Case to qualify L-PBF 316H material for Section III, Division 5, Class A and Class SM high-temperature nuclear construction. As of September 2026, the draft was near submission to ASME, with some remaining tests to be completed in FY2027 (messner2026draftasmecode pages 15-17).

Key data:
- **Manufacturing sites:** 3 (Argonne National Laboratory, Oak Ridge National Laboratory, Los Alamos National Laboratory) (messner2026draftasmecode pages 15-17)
- **Machine types:** 3 (Renishaw AM 400, GE Concept Laser M2, EOS M290) (messner2026draftasmecode pages 15-17)
- **Powder lots:** 5 (all Type 316H, different compositions) (messner2026draftasmecode pages 15-17)
- **Test database:** More than 120 tension tests, 90 creep tests, and 70 cyclic tests (messner2026draftasmecode pages 10-15)
- **Creep data duration:** Campaign planned to provide 20,000-hour test data; Division 5 permits 5× time extrapolation (messner2026draftasmecode pages 53-56)
- **Maximum service temperature:** 650°C, limited by reduced creep ductility due to σ-phase formation (messner2026draftasmecode pages 21-24)
- **Design approach:** L-PBF component treated as equivalent to a Type 316 weldment for design-by-analysis; stress rupture factor of 1.0 (messner2026draftasmecode pages 1-8, messner2026draftasmecode pages 39-42)

**Process qualification requirements** (per draft):
- At least 15 tensile test articles per required temperature, with ≥5 vertical and ≥5 horizontal samples (messner2026draftasmecode pages 42-45)
- At least 2 creep-fatigue specimens (1 per orientation), acceptance based on HBB-2800 with a minimum of 100 cycles (messner2026draftasmecode pages 42-45)
- At least 1 chemistry sample per ASTM/ISO 52946 (messner2026draftasmecode pages 42-45)

**Component qualification:** At least 15 tensile specimens at each of 2 temperatures, plus 5 metallographic samples (total examined area >6 cm²) (messner2026draftasmecode pages 45-48).

**Production witness testing:** Each production build must include 5 witness samples—2 tensile, 2 creep-fatigue, and 1 chemistry (messner2026draftasmecode pages 45-48).

**2.6 Other ASME AM Code Cases**

- **EPRI LPBF 316L Code Case (Record No. 20-254):** Submitted in 2020, the first ASME code case on additive manufacturing, in ASME balloting as of 2022. It leverages ASTM F3184 for feedstock and addresses low-temperature (non-time-dependent) pressure-retaining applications (albert2022advancedmanufacturingdemonstrations pages 10-20).
- **ASME PTB-13-2021:** Criteria for pressure-retaining metallic components using powder bed fusion (laser and electron beam), limited to low-temperature applications due to insufficient creep data (rooyen2023qualificationframeworkevaluations pages 66-69, messner2023asmecodequalification pages 28-30).
- **ASME Section IX Code Case 3020:** Qualification of gas metal arc additive manufacturing (GMAAM) procedures (albert2022advancedmanufacturingdemonstrations pages 10-20).
- **Record No. 21-2128:** Draft Section III Code Case for pressure-retaining components via wire-feed direct energy deposition (albert2022advancedmanufacturingdemonstrations pages 10-20).
- **Code Case N-955:** Referenced in the draft LPBF 316H report as an approved nuclear Code Case for low-temperature wire arc additive manufacturing (WAAM) components (messner2026draftasmecode pages 10-15). The user's question mentions "N-924"; while the retrieved literature references N-955 rather than N-924, both relate to AM code activities for Section III. The specific identifier N-924 was not found in the surveyed documents.
- **PBF qualification structure (from PTB-13-2021):** Requires at least 3 builds representing at least 3 powder batches, with specimens in vertical and horizontal orientations (messner2023asmecodequalification pages 28-30).

---

### Part 3 — Costs and Calendar Times

**3.1 NSUF Irradiation and PIE Costs**

The Nuclear Science User Facilities (NSUF) program provides access to irradiation and post-irradiation examination at no direct cost to users through competitive, non-proprietary proposals (pimblott2022overviewandstatus pages 1-6, xu2023nuclearscienceuser pages 1-9, heidrich2022nuclearscienceuser pages 1-12).

- **Neutron irradiation + PIE (CINR pathway):** $500,000–$4.0 million per project; duration up to 7 years (pimblott2022overviewandstatus pages 1-6, xu2023nuclearscienceuser pages 1-9).
- **PIE-only projects:** Up to approximately $750,000; duration up to 3 years (pimblott2022overviewandstatus pages 1-6, xu2023nuclearscienceuser pages 1-9).
- **Rapid Turnaround Experiments (RTEs):** 3 calls per year; executed within 9 months under the modern program (pimblott2022overviewandstatus pages 1-6); an earlier program description specified 2 months or less for PIE/ion-beam/scattering work (jackson2013advancedtestreactora pages 10-12). RTEs have limited funding and do not receive separate R&D support (heidrich2022nuclearscienceuser pages 1-12).
- **NSUF effective budget:** Approximately $19 million in FY 2022, of which approximately $4.6 million was direct project funding and approximately $4 million supported PIE coordination, irradiation coordination, and shipping (xu2023nuclearscienceuser pages 9-24).
- **Historical throughput:** 512 RTEs executed and 35 ongoing as of the FY2022 reporting period; approximately 100–130 projects managed at any given time (xu2023nuclearscienceuser pages 9-24).

**3.2 Lead Test Assembly Qualification Duration**

LTA/LUA programs for new fuel components typically span 3–5 operating cycles (each PWR cycle being approximately 18–24 months), with 2–5 poolside inspections at refueling outages. This translates to approximately 4.5–10 years of in-reactor service. The Browns Ferry channel fastener program was planned for 3 operating cycles (~6 years) with post-service characterization (huning2021digitalplatforminformed pages 22-26, painter1994fuelperformanceannual pages 46-47).

**3.3 HFIR Irradiation Capsule Campaign Durations**

HFIR operates on a ~25-day cycle. Capsules targeting 2 dpa typically require 1 cycle; those targeting 10 dpa require 5 cycles (massey2026highdoseneutronirradiation pages 15-17). The HFIR-2 Round Robin was planned for 1 cycle starting September 2026 (coq2026ammtroundrobin pages 14-16). The complete irradiation + post-irradiation characterization timeline for the AMMT 316L campaign spanned approximately 2019–2021 (fabrication through publication of initial PIE results) (byun2021mechanicalbehaviorof pages 2-3).

**3.4 Limitations on Published Cost Data**

Specific dollar costs for flow-loop testing of debris-filter assemblies, the Westinghouse AMBN qualification program, and individual HFIR rabbit capsule fabrication/irradiation were not found in the publicly available literature. These costs are typically held as proprietary by fuel vendors or are embedded within DOE program budgets. The EPRI Advanced Manufacturing for SMRs demonstration project noted a "40% cost reduction potential" through PM-HIP, electron beam welding, and diode laser cladding compared to conventional fabrication routes, but this is an aggregate manufacturing estimate rather than a qualification cost (albert2022advancedmanufacturingdemonstrations pages 10-20).

---

### Summary of Key Gaps

Several items requested by the user were not found as published numbers with sources: (1) the specific Westinghouse AMBN installation date, number of lead test assemblies, and cycle count; (2) ASME Code Case N-924 (the retrieved literature references N-955 for WAAM instead); (3) individual costs of flow-loop testing or single HFIR capsule fabrication; and (4) the total cost and duration of qualifying a new fuel assembly component through lead test assemblies (this is vendor-proprietary). These gaps reflect the proprietary nature of fuel vendor qualification programs and the absence of itemized cost disclosures in DOE and ASME publications.

References

1. (huning2021digitalplatforminformed pages 22-26): Alex Huning, Randall Fair, Alyson Coates, Vincent Paquit, Luke Scime, Michael Russell, Kenneth Kane, Samuel Bell, Bruce Lin, and Benjamin Betzler. Digital platform informed certification of components derived from advanced manufacturing technologies. ArXiv, Sep 2021. URL: https://doi.org/10.2172/1824955, doi:10.2172/1824955. This article has 14 citations.

2. (huning2021digitalplatforminformed pages 47-50): Alex Huning, Randall Fair, Alyson Coates, Vincent Paquit, Luke Scime, Michael Russell, Kenneth Kane, Samuel Bell, Bruce Lin, and Benjamin Betzler. Digital platform informed certification of components derived from advanced manufacturing technologies. ArXiv, Sep 2021. URL: https://doi.org/10.2172/1824955, doi:10.2172/1824955. This article has 14 citations.

3. (mondal2024advancedmanufacturingand pages 6-7): Kunal Mondal, Oscar Martinez, and Prashant Jain. Advanced manufacturing and digital twin technology for nuclear energy*. Frontiers in Energy Research, Feb 2024. URL: https://doi.org/10.3389/fenrg.2024.1339836, doi:10.3389/fenrg.2024.1339836. This article has 60 citations.

4. (mondal2024advancedmanufacturingtechnologies pages 1-2): Kunal Mondal, Ryan Karkkainen, Oscar Martinez, Isaac Sikkema, Mahim Mathur, Sam Hollifield, and Mingyan Li. Advanced manufacturing technologies for enhancing security in nuclear and radiological materials transport. International Journal of Advanced Nuclear Reactor Design and Technology, 5:144-150, Jan 2024. URL: https://doi.org/10.1016/j.jandt.2024.01.001, doi:10.1016/j.jandt.2024.01.001. This article has 17 citations.

5. (rooyen2023qualificationframeworkevaluations pages 63-66): Isabella Johanna van Rooyen, Carl Enderlin, Efren Ponce, Ayoub Soulami, Thomas Hartmann, Subhashish Meher, Vineet Joshi, and Mohan Sai Kiran Kumar Yadav Nartu. Qualification framework evaluations, status quo, and recommendations. ArXiv, Sep 2023. URL: https://doi.org/10.2172/2478111, doi:10.2172/2478111. This article has 4 citations.

6. (rooyen2023qualificationframeworkevaluations pages 14-16): Isabella Johanna van Rooyen, Carl Enderlin, Efren Ponce, Ayoub Soulami, Thomas Hartmann, Subhashish Meher, Vineet Joshi, and Mohan Sai Kiran Kumar Yadav Nartu. Qualification framework evaluations, status quo, and recommendations. ArXiv, Sep 2023. URL: https://doi.org/10.2172/2478111, doi:10.2172/2478111. This article has 4 citations.

7. (bergmann1982evaluationofcobalt pages 106-109): CA Bergmann. Evaluation of cobalt sources in westinghouse-designed three- and four-loop plants. final report. Unknown journal, Oct 1982. URL: https://doi.org/10.2172/6736593, doi:10.2172/6736593.

8. (bergmann1982evaluationofcobalt pages 124-127): CA Bergmann. Evaluation of cobalt sources in westinghouse-designed three- and four-loop plants. final report. Unknown journal, Oct 1982. URL: https://doi.org/10.2172/6736593, doi:10.2172/6736593.

9. (taller2022reportonevolution pages 5-8): Stephen Taller, Annabelle Le Coq, Caleb Massey, Jesse Werden, Matthew Lynch, and Kory Linton. Report on evolution of inconel 718 following hfir irradiation. ArXiv, Oct 2022. URL: https://doi.org/10.2172/1963154, doi:10.2172/1963154. This article has 6 citations.

10. (taller2022reportonevolution pages 14-18): Stephen Taller, Annabelle Le Coq, Caleb Massey, Jesse Werden, Matthew Lynch, and Kory Linton. Report on evolution of inconel 718 following hfir irradiation. ArXiv, Oct 2022. URL: https://doi.org/10.2172/1963154, doi:10.2172/1963154. This article has 6 citations.

11. (taller2022reportonevolution pages 11-14): Stephen Taller, Annabelle Le Coq, Caleb Massey, Jesse Werden, Matthew Lynch, and Kory Linton. Report on evolution of inconel 718 following hfir irradiation. ArXiv, Oct 2022. URL: https://doi.org/10.2172/1963154, doi:10.2172/1963154. This article has 6 citations.

12. (byun2021mechanicalbehaviorof pages 2-3): T.S. Byun, B.E. Garrison, M.R. McAlister, X. Chen, M.N. Gussev, T.G. Lach, A. Le Coq, K. Linton, C.B. Joslin, J.K. Carver, F.A. List, R.R. Dehoff, and K.A. Terrani. Mechanical behavior of additively manufactured and wrought 316l stainless steels before and after neutron irradiation. Journal of Nuclear Materials, 548:152849, May 2021. URL: https://doi.org/10.1016/j.jnucmat.2021.152849, doi:10.1016/j.jnucmat.2021.152849. This article has 142 citations and is from a domain leading peer-reviewed journal.

13. (byun2021mechanicalbehaviorof pages 3-4): T.S. Byun, B.E. Garrison, M.R. McAlister, X. Chen, M.N. Gussev, T.G. Lach, A. Le Coq, K. Linton, C.B. Joslin, J.K. Carver, F.A. List, R.R. Dehoff, and K.A. Terrani. Mechanical behavior of additively manufactured and wrought 316l stainless steels before and after neutron irradiation. Journal of Nuclear Materials, 548:152849, May 2021. URL: https://doi.org/10.1016/j.jnucmat.2021.152849, doi:10.1016/j.jnucmat.2021.152849. This article has 142 citations and is from a domain leading peer-reviewed journal.

14. (coq2026ammtroundrobin pages 19-37): Annabelle Le Coq, Abby Till, Kory Linton, and Caleb Massey. Ammt round robin 316h hfir irradiation test matrix and readiness for insertion. Unknown journal, Apr 2026. URL: https://doi.org/10.2172/3362854, doi:10.2172/3362854.

15. (coq2026ammtroundrobin pages 16-19): Annabelle Le Coq, Abby Till, Kory Linton, and Caleb Massey. Ammt round robin 316h hfir irradiation test matrix and readiness for insertion. Unknown journal, Apr 2026. URL: https://doi.org/10.2172/3362854, doi:10.2172/3362854.

16. (russell2025developmentoflarge pages 12-13): Nick Russell, Kenneth Cooper, Abby Till, Caleb Massey, Annabelle Le Coq, and Jason Harp. Development of large bore rabbit capsules in support of bwr cladding irradiations in hfir. Unknown journal, May 2025. URL: https://doi.org/10.2172/3029907, doi:10.2172/3029907.

17. (russell2025developmentoflarge pages 13-17): Nick Russell, Kenneth Cooper, Abby Till, Caleb Massey, Annabelle Le Coq, and Jason Harp. Development of large bore rabbit capsules in support of bwr cladding irradiations in hfir. Unknown journal, May 2025. URL: https://doi.org/10.2172/3029907, doi:10.2172/3029907.

18. (massey2026highdoseneutronirradiation pages 15-17): Caleb Massey, Annabelle Le Coq, Jesse Werden, Abby Till, David Collins, Anthony Guajardo, Stewart Marsh, TS Byun, Nick Russell, and Kory Linton. High-dose neutron irradiation effects on mechanical properties of 3d printed 316h stainless steel. Unknown journal, Aug 2026. URL: https://doi.org/10.2172/17431257, doi:10.2172/17431257.

19. (champlin2023ammtfy23hfir pages 11-14): Patrick Champlin, Caleb Massey, Annabelle Le Coq, Stephen Taller, T. Byun, and Kory Linton. AMMT FY23 HFIR Irradiation Test Matrix – Supported by the Design of a Miniature Bend Bar Irradiation Vehicle. Office of Scientific and Technical Information (OSTI), Aug 2023. URL: https://doi.org/10.2172/1996657, doi:10.2172/1996657.

20. (champlin2023ammtfy23hfir pages 7-11): Patrick Champlin, Caleb Massey, Annabelle Le Coq, Stephen Taller, T. Byun, and Kory Linton. AMMT FY23 HFIR Irradiation Test Matrix – Supported by the Design of a Miniature Bend Bar Irradiation Vehicle. Office of Scientific and Technical Information (OSTI), Aug 2023. URL: https://doi.org/10.2172/1996657, doi:10.2172/1996657.

21. (coq2026ammtroundrobin pages 14-16): Annabelle Le Coq, Abby Till, Kory Linton, and Caleb Massey. Ammt round robin 316h hfir irradiation test matrix and readiness for insertion. Unknown journal, Apr 2026. URL: https://doi.org/10.2172/3362854, doi:10.2172/3362854.

22. (coq2026ammtroundrobin pages 12-14): Annabelle Le Coq, Abby Till, Kory Linton, and Caleb Massey. Ammt round robin 316h hfir irradiation test matrix and readiness for insertion. Unknown journal, Apr 2026. URL: https://doi.org/10.2172/3362854, doi:10.2172/3362854.

23. (messner2026draftasmecode pages 10-15): Mark Messner, Xuan Zhang, Yiren Chen, Heramb Mahajan, and Caleb Massey. Draft asme code case to qualify l-pbf 316h material for section iii, division 5 applications. Unknown journal, Sep 2026. URL: https://doi.org/10.2172/3729583, doi:10.2172/3729583.

24. (messner2026draftasmecode pages 1-8): Mark Messner, Xuan Zhang, Yiren Chen, Heramb Mahajan, and Caleb Massey. Draft asme code case to qualify l-pbf 316h material for section iii, division 5 applications. Unknown journal, Sep 2026. URL: https://doi.org/10.2172/3729583, doi:10.2172/3729583.

25. (messner2026draftasmecode pages 15-17): Mark Messner, Xuan Zhang, Yiren Chen, Heramb Mahajan, and Caleb Massey. Draft asme code case to qualify l-pbf 316h material for section iii, division 5 applications. Unknown journal, Sep 2026. URL: https://doi.org/10.2172/3729583, doi:10.2172/3729583.

26. (messner2026draftasmecode pages 17-21): Mark Messner, Xuan Zhang, Yiren Chen, Heramb Mahajan, and Caleb Massey. Draft asme code case to qualify l-pbf 316h material for section iii, division 5 applications. Unknown journal, Sep 2026. URL: https://doi.org/10.2172/3729583, doi:10.2172/3729583.

27. (messner2026draftasmecode pages 42-45): Mark Messner, Xuan Zhang, Yiren Chen, Heramb Mahajan, and Caleb Massey. Draft asme code case to qualify l-pbf 316h material for section iii, division 5 applications. Unknown journal, Sep 2026. URL: https://doi.org/10.2172/3729583, doi:10.2172/3729583.

28. (messner2026draftasmecode pages 45-48): Mark Messner, Xuan Zhang, Yiren Chen, Heramb Mahajan, and Caleb Massey. Draft asme code case to qualify l-pbf 316h material for section iii, division 5 applications. Unknown journal, Sep 2026. URL: https://doi.org/10.2172/3729583, doi:10.2172/3729583.

29. (messner2026draftasmecode pages 53-56): Mark Messner, Xuan Zhang, Yiren Chen, Heramb Mahajan, and Caleb Massey. Draft asme code case to qualify l-pbf 316h material for section iii, division 5 applications. Unknown journal, Sep 2026. URL: https://doi.org/10.2172/3729583, doi:10.2172/3729583.

30. (messner2026draftasmecode pages 21-24): Mark Messner, Xuan Zhang, Yiren Chen, Heramb Mahajan, and Caleb Massey. Draft asme code case to qualify l-pbf 316h material for section iii, division 5 applications. Unknown journal, Sep 2026. URL: https://doi.org/10.2172/3729583, doi:10.2172/3729583.

31. (albert2022advancedmanufacturingdemonstrations pages 1-10): M Albert. Advanced manufacturing demonstrations and codes & standards development. Unknown journal, 2022.

32. (albert2022advancedmanufacturingdemonstrations pages 10-20): M Albert. Advanced manufacturing demonstrations and codes & standards development. Unknown journal, 2022.

33. (pimblott2022overviewandstatus pages 1-6): SM Pimblott and R Kennedy. Overview and status of the us nuclear science user facilities program. Unknown journal, 2022.

34. (xu2023nuclearscienceuser pages 1-9): P Xu. Nuclear science user facilities (nsuf) overview. Unknown journal, 2023.

35. (jackson2013advancedtestreactora pages 10-12): J Jackson, T Allen, F Marshall, and J Cole. Advanced test reactor national scientific user facility: addressing advanced nuclear materials research. Unknown journal, 2013.

36. (alvis2024siliconcarbidecomposite pages 18-21): J Alvis. Silicon carbide composite cladding qualification test plan. Unknown journal, 2024.

37. (rooyen2023qualificationframeworkevaluations pages 1-5): Isabella Johanna van Rooyen, Carl Enderlin, Efren Ponce, Ayoub Soulami, Thomas Hartmann, Subhashish Meher, Vineet Joshi, and Mohan Sai Kiran Kumar Yadav Nartu. Qualification framework evaluations, status quo, and recommendations. ArXiv, Sep 2023. URL: https://doi.org/10.2172/2478111, doi:10.2172/2478111. This article has 4 citations.

38. (painter1994fuelperformanceannual pages 46-47): C.L. Painter, J.M. Alvis, C.E. Beyer, A.L. Marion, G.A. Payne, and E.D. Kendrick. Fuel performance annual report for 1991. volume 9. ArXiv, Aug 1994. URL: https://doi.org/10.2172/10180161, doi:10.2172/10180161. This article has 0 citations.

39. (dryepondt2023prioritizationofexisting pages 23-26): Sebastien Dryepondt, Stephen Taller, Fred List III, Zackary Snow, Michael McMurtrey, Michael Moorehead, Michael Mulholland, Srinivas Mantri, Xuan Zhang, Subhashish Meher, Chinthaka Silva, Mohan Nartu, Ankit Roy, William Frazier, Mageswari Komarasamy, Tanvi Ajantiwalay, Shalini Tripathi, Nathan Canfield, and Isabella van Rooyen. Prioritization of existing reactor materials. ArXiv, Sep 2023. URL: https://doi.org/10.2172/2345330, doi:10.2172/2345330. This article has 5 citations.

40. (bergmann1982evaluationofcobalt pages 19-24): CA Bergmann. Evaluation of cobalt sources in westinghouse-designed three- and four-loop plants. final report. Unknown journal, Oct 1982. URL: https://doi.org/10.2172/6736593, doi:10.2172/6736593.

41. (wood1987recentdevelopmentsin pages 8-10): Christopher J. Wood. Recent developments in lwr radiation field control. Progress in Nuclear Energy, 19:241-266, Jan 1987. URL: https://doi.org/10.1016/0149-1970(87)90021-7, doi:10.1016/0149-1970(87)90021-7. This article has 19 citations and is from a peer-reviewed journal.

42. (bergmann1982evaluationofcobalt pages 1-8): CA Bergmann. Evaluation of cobalt sources in westinghouse-designed three- and four-loop plants. final report. Unknown journal, Oct 1982. URL: https://doi.org/10.2172/6736593, doi:10.2172/6736593.

43. (taller2022reportonevolution pages 8-11): Stephen Taller, Annabelle Le Coq, Caleb Massey, Jesse Werden, Matthew Lynch, and Kory Linton. Report on evolution of inconel 718 following hfir irradiation. ArXiv, Oct 2022. URL: https://doi.org/10.2172/1963154, doi:10.2172/1963154. This article has 6 citations.

44. (taller2022reportonevolution pages 27-31): Stephen Taller, Annabelle Le Coq, Caleb Massey, Jesse Werden, Matthew Lynch, and Kory Linton. Report on evolution of inconel 718 following hfir irradiation. ArXiv, Oct 2022. URL: https://doi.org/10.2172/1963154, doi:10.2172/1963154. This article has 6 citations.

45. (dryepondt2023preliminaryfeasibilityof pages 13-15): Sebastien Dryepondt, Stephen Taller, Fred List III, and Zackary Snow. Preliminary feasibility of printing, microstructure analysis and mechanical performance of a down selected ni alloy. ArXiv, Jul 2023. URL: https://doi.org/10.2172/2479047, doi:10.2172/2479047. This article has 1 citations.

46. (messner2026draftasmecode pages 39-42): Mark Messner, Xuan Zhang, Yiren Chen, Heramb Mahajan, and Caleb Massey. Draft asme code case to qualify l-pbf 316h material for section iii, division 5 applications. Unknown journal, Sep 2026. URL: https://doi.org/10.2172/3729583, doi:10.2172/3729583.

47. (rooyen2023qualificationframeworkevaluations pages 66-69): Isabella Johanna van Rooyen, Carl Enderlin, Efren Ponce, Ayoub Soulami, Thomas Hartmann, Subhashish Meher, Vineet Joshi, and Mohan Sai Kiran Kumar Yadav Nartu. Qualification framework evaluations, status quo, and recommendations. ArXiv, Sep 2023. URL: https://doi.org/10.2172/2478111, doi:10.2172/2478111. This article has 4 citations.

48. (messner2023asmecodequalification pages 28-30): Mark Messner, Bipul Barua, Alex Huning, Stephen Arndt, Caleb Massey, Stephen Taller, Ryan Dehoff, Michael Russell, Luke Scime, Zackary Snow, Amir Ziabari, William Halsey, Stephanie Cooper, Vladimir Orlyanchik, Michael Sprayberry, Gerry Knapp, Benjamin Stump, Vincent Paquit, Thomas Butcher, Michael McMurtrey, Tate Patterson, Subhashish Meher, and Isabella van Rooyen. Asme code qualification plan for lpbf 316 ss. ArXiv, Sep 2023. URL: https://doi.org/10.2172/1997134, doi:10.2172/1997134. This article has 15 citations.

49. (heidrich2022nuclearscienceuser pages 1-12): J Heidrich. Nuclear science user facilities. Unknown journal, 2022.

50. (xu2023nuclearscienceuser pages 9-24): P Xu. Nuclear science user facilities (nsuf) overview. Unknown journal, 2023.
