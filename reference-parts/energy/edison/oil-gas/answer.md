Question: Context. A university lab is building a small desktop laser powder bed fusion (LPBF) machine: a 400 W single-mode
1070 nm fiber laser with a galvo scanner (76 um spot), argon, 30 um layers, a 112 x 51 mm build plate (11 mm tall
builds) and a 40 mm diameter plate (15 mm builds); AlSi10Mg first, then 316L, nickel alloys and titanium. It runs a
powder atomizer and develops new aluminum, steel, nickel and titanium alloys. To pick realistic test pieces and
target applications, it is cataloging REAL energy-sector parts (power generation, oil and gas, geothermal,
hydrogen, fuel cells, electrolyzers, concentrated solar power, compact heat exchangers) made by metal additive
manufacturing: LPBF first, but also EBM, DED (powder and wire, WAAM, laser cladding used as AM repair), binder
jetting, cold spray and others. It will make CAD reconstructions of each from public geometry (papers, DOE and
national-lab reports, patents, OEM case studies, conference talks, photos).

For EVERY specific, named part you can find (in service, qualified, or in qualification testing; not generic test
coupons, lattices or hypothetical designs), give:
1. the part, the OEM / operator / supplier, and the machine, plant, field or well it serves;
2. its role in the larger system: subsystem, function, and what it connects to;
3. process, machine model, material (exact alloy), and heat treatment / HIP / finishing;
4. size, mass, build orientation, with numbers where published;
5. how many parts it replaced and the savings in cost, lead time, weight or efficiency;
6. performance requirements: temperatures, pressures, loads, fatigue life, vibration, corrosion or sour service
   (H2S, CO2, chlorides), erosion, hydrogen embrittlement, fluids carried;
7. qualification and the code or standards route: API (20S, 6A, 17D, 20A-20H, 6DSS), DNV (DNV-ST-B203,
   DNV-CG-0197, DNVGL-RP-B204), ASME (BPVC Section VIII, B31.3, code cases), NORSOK, ISO/ASTM 52900-series,
   ASTM F3184/F3055/F3302, NACE MR0175/ISO 15156, EPRI guidance, or the plant owner's own procedure; engine or field
   test hours, installed count, published tensile/fatigue/corrosion/CT data on the part or its witness coupons;
8. status (development, field trial, qualified, in service, serial production) with dates;
9. sources with DOI or URL, and which figure or table in each source shows the part's geometry or dimensions.
Prefer primary sources (journal papers, DOE/OSTI and national-lab reports, ASME Turbo Expo and OTC/SPE papers,
patents, OEM and operator statements). Say clearly when a number is not published. Skip anything marked
export-controlled, CUI or proprietary. Be exhaustive: list as many distinct real parts as you can find, as a table
first and then a short paragraph per part.

Scope: oil and gas, upstream to downstream, onshore, offshore and subsea: downhole tools (drill bits and bit
bodies, MWD/LWD housings, reamers, stabilizers, packers, liner hangers, flow-control and inflow-control devices,
perforating-gun hardware, sand screens, ESP pump stages and impellers, mud motor parts), wellhead and Christmas
tree parts, valves (control valve trim and cages such as anti-cavitation trim, choke trim, ball valve parts, valve
bodies), pumps and compressors (impellers, diffusers, labyrinth seals), subsea parts (manifolds, hydraulic
blocks, connectors, ROV tooling), process-plant spares (refinery, LNG, petrochemical), and heat exchangers.
Companies: Baker Hughes, Halliburton, SLB (Schlumberger), Weatherford, NOV, TechnipFMC, OneSubsea, Aker
Solutions, Emerson (Fisher), Flowserve, Sulzer, Siemens Energy (Dresser-Rand compressors), Shell, Equinor,
TotalEnergies, BP, ExxonMobil, Chevron, ConocoPhillips, Aramco, ADNOC, Petrobras, Woodside, Vallourec, Wood,
Ivaldi Group, Oceaneering. Note every part qualified to API 20S (and API 20S's application in API 6A/16A/17D
equipment), or through the Joint Industry Programs (TWI, DNV JIP), and the first AM parts installed by each operator
(for example Equinor's first AM part on Troll or Oseberg, Shell Pernis/Moerdijk printed parts, TotalEnergies'
qualified printed impellers or valves, ConocoPhillips, Woodside).

## Catalog of Specific, Named Additively Manufactured Parts in Oil & Gas and Related Energy-Sector Service

### Summary Table

The following table lists every specific, named part for which primary-source evidence was found in peer-reviewed papers, conference proceedings, DOE reports, and OEM case studies. Parts for which a conference paper or OEM document exists but its full text was not retrievable are included with the available bibliographic reference. Unpublished data points are explicitly flagged.

| Part Name | OEM/Supplier | End-User/Plant | AM Process | Material | Key Dimensions | Qualification Route | Status (with dates) | Source |
|---|---|---|---|---|---|---|---|---|
| WAAM waterbushing | Vallourec; RAMLAB supported tool-path development | TotalEnergies; HP/HT EIG well, Elgin–Franklin field, North Sea | WAAM | Not published | 1.2 m tall; 220 kg; approximately half the conventionally manufactured weight | More than 150 tests; ultrasonic and visual inspection, heat-treatment verification, and pressure testing; formal API/DNV route not published | Field deployed February 2021; reported as first field-deployed WAAM pressure-containing component | TotalEnergies/Vallourec case study reproduced in Jin et al., *Materials* 2025, DOI: [10.3390/ma18143353](https://doi.org/10.3390/ma18143353) (jin2025researchandapplications pages 1-2, jin2025researchandapplications pages 2-2) |
| NovaLT12 first-stage high-pressure-turbine nozzle sectors (S1N) | Baker Hughes | Baker Hughes prototype engines and an unidentified customer's NovaLT12 commercial unit | DMLM | NP110 proprietary nickel-base superalloy | Dimensions and mass not published; five AM sectors installed in a 22-sector commercial nozzle ring | Proprietary life assessment for oxidation, LCF, HCF, creep, and crack propagation; thermal-cycling, FPI, CT, borescope and detailed inspections; heat treatment, HIP, and machining; prototype test completed 56 cycles and 81 firing hours | Commercial field validation: more than 20,000 h without issue by 2023; inspections every 8,000 h; reinstalled toward 35,000-h target | Tripoli et al., “Additive Manufacturing Gas Turbine High Pressure Nozzles: Design and Validation,” 11th IGTC, 2023; geometry in Figs. 2–5 and inspection/test hardware in Figs. 6–10 (tripoli2023additivemanufacturinggas pages 1-2, tripoli2023additivemanufacturinggas pages 2-4, tripoli2023additivemanufacturinggas pages 4-5) |
| Hydrogen-ready gas-turbine fuel burner/injector | Baker Hughes, Nuovo Pignone Tecnologie | Baker Hughes gas-turbine combustion development program; specific plant or customer unit not published | Metal powder-bed AM; exact machine and commercial process designation not published | Exact alloy not published; described in the nickel-/iron-superalloy AM context | Dimensions and mass not published; consolidates a multipart burner into one piece with three-dimensional fuel/air passages | Development-stage modal/damping “ping” testing and numerical dynamic analysis; qualification route and operating hours not published | Prototype/development as of December 2025; no field installation documented in the cited paper | Cascino et al., *Machines* 2025, 13, 1111, DOI: [10.3390/machines13121111](https://doi.org/10.3390/machines13121111); burner design and method described in §2.1 (cascino2025experimentalvalidationand pages 1-2, cascino2025experimentalvalidationand pages 2-4) |
| Topology-optimized 3D centrifugal-compressor impeller | Baker Hughes/BHGE Nuovo Pignone; University of Florence | Oil-and-gas centrifugal-compressor development case; specific compressor, plant, or field not disclosed | DMLS on EOS M400 | IN718, as identified by the study context; exact powder specification and heat-treatment schedule not published in retrieved text | Physical dimensions and mass not published; approximately 30% mass reduction; recommended orientation about 45° to horizontal | Static and modal topology optimization; stress limit below approximately 900–905 MPa; modal-frequency separation; HIP and annealing discussed as typical post-processing, but exact applied route not stated | Prototype manufactured by 2020; no field installation or operating hours reported | Meli et al., *IEEE Access* 2020, DOI: [10.1109/ACCESS.2020.2982841](https://doi.org/10.1109/access.2020.2982841); optimized geometry in Fig. 10, finished prototype in Fig. 11, results in Tables 6–7 (meli2020ageneralframework pages 1-2, meli2020ageneralframework pages 8-10) |
| Alloy 718 sour-service qualification blanks/coupons | Three anonymous DNV JIP suppliers | DNV-led oil-and-gas value-chain JIP; not a production part or named field installation | LPBF on SLM Solutions SLM 280, EOS M290, and 3D Systems ProX DMP 320B | UNS N07718 Alloy 718 | Near-net test blanks in horizontal and vertical orientations; part dimensions not published in retrieved pages; layers 40, 50, or 60 µm by supplier | API 6ACRA 150K solution-and-ageing window; ASTM F3055 process classification; ASTM E8, E23 and E1820 mechanical tests; NACE TM0177 Method A proof-ring and NACE TM0198 SSR tests against NACE MR0175/ISO 15156 sour limits; SR/HIP/STA routes varied | Material-qualification JIP published 2022; paper explicitly states AM 718 was not yet accepted in NACE MR0175/ISO 15156 | Cao and Taylor, AMPP CORROSION 2022, DOI: [10.5006/C2022-18029](https://doi.org/10.5006/c2022-18029); build layout in Fig. 1, machine/process data in Table 3, test matrix in Table 4 (cao2022performanceofadditively pages 1-3, cao2022performanceofadditively pages 3-5) |
| Closed-vane KSB pump-P impeller made through binder-jetted mold | Binder-jetted mold and foundry suppliers not identified; reverse-engineered from KSB original | Dow Chemical Ibérica polyol/polyglycol plant, Tarragona, Spain | Binder jetting of sand mold followed by conventional casting | EN 1.4408 / AISI 316 cast stainless steel | Ø206 mm × 68 mm high; 4 kg | Metallography and dimensional/operational comparison with original; plant-owner trial; no API, ASME, DNV, or ISO/ASTM AM-part qualification reported | In plant service from 30 October 2020 to April 2021 (six months); pressure 3.97 versus 3.99 bar and current 9.34 versus 9.41 A at 500 cSt, broadly matching original | Hernández Hernández, *Technical and Economic Feasibility Study of Metal 3D Printing in the Chemical Industry: Application to Pump Impellers* (doctoral thesis, 2023); dimensions and results in abstract/Chapter 3 (hernandez2023technicalandeconomicb pages 7-11, hernandez2023technicalandeconomica pages 98-100, hernandez2023technicalandeconomicb pages 46-50) |
| Open 16-vane Flowserve SIHI pump-O impeller | AM replacement produced for Dow; original OEM Flowserve SIHI | Dow Chemical Ibérica hydrocarbon plant, Tarragona, Spain; high-pressure stage of vacuum pump O serving hydrocarbon process vessels | SLM on Renishaw RenAM 500 | Ti6Al4V; replaced original stainless steel 1.4027.05 | Ø230 mm × 60 mm high; 2.990 kg versus 5.247 kg original (43% lighter); 2,056 layers × 60 µm; build about 40 h 38 min | Heat treatment, machining, 0.025–0.05 mm dimensional inspection, coupon tensile tests, liquid-penetrant NDT, and ISO 1940 dynamic balancing at 750 rpm; no API/ASME route stated | Installed 16 June 2022; operated to October 2022 (about four months); approximately 11–12 kW, with performance judged similar to original | Hernández Hernández thesis (2023), Chapter 4; dimensions/results in abstract and concluding tables, digital/printed geometry and processing in Chapter 4 (hernandez2023technicalandeconomicb pages 7-11, hernandez2023technicalandeconomica pages 98-100, hernandez2023technicalandeconomicb pages 82-88, hernandez2023technicalandeconomica pages 82-88) |
| Titanium gateway manifold for pipeline isolation/inspection tool | Safer Plug Company | Pipeline isolation-tool assembly for 6-in pipework; specific operator and pipeline not published | Metal powder-bed fusion | Ti-6Al-4V | Fits a tool for 6-in-diameter pipework; internal channels down to 1 mm; mass and external envelope not published | ASTM F2924-14 cited for AM Ti-6Al-4V; company undertaking type-approval certification; test details and approval body not published | Development/type approval; no confirmed field installation in the cited source | Sireesha et al., *RSC Advances* 2018, DOI: [10.1039/C8RA03194K](https://doi.org/10.1039/c8ra03194k); CAD/cross-sectional manifold geometry discussed in the application section (sireesha2018areviewon pages 6-7) |
| First-of-a-kind WAAM subsea flange | Authors affiliated with the subsea-component development program; OEM attribution to TechnipFMC is not independently established in the retrieved evidence | Subsea oil-and-gas qualification application; field/operator not published | WAAM | Not published in retrieved evidence | Dimensions, mass, build orientation, and part-consolidation count not available | Qualification program reported in OTC-32364-MS; detailed code route unavailable from the retrieved abstract/index record | Development/qualification reported in 2023; installation or in-service status not confirmed | Arcangeletti et al., “Wire Arc Additive Manufacturing for Subsea Components—The First of a Kind 3D Printed Subsea Flange,” OTC 2023, DOI: [10.4043/32364-MS](https://doi.org/10.4043/32364-ms); full figure/table details were unavailable in the retrieved record |
| ABS-classed metal-AM mechanical spare parts aboard *Polar Endeavor* | 3D Metalforge and Sembcorp Marine, with ABS | ConocoPhillips Polar Tankers' oil tanker *Polar Endeavor* | Metal AM; exact process and machine not published in retrieved passage | Not published | Specific part names, dimensions, masses, orientation, and consolidation count not published in retrieved passage | ABS collaboration/classification; detailed test plan and applicable ABS/API standards not published in retrieved passage | Reported installed aboard the tanker by 2022; installation count and service hours not published | Godec et al., *Applications of AM*, Springer Tracts in Additive Manufacturing, 2022, DOI: [10.1007/978-3-031-05863-9_6](https://doi.org/10.1007/978-3-031-05863-9_6) (godec2022applicationsofam pages 224-227) |


*Table: Evidence-qualified catalog of specific additive-manufactured oil-and-gas and adjacent process-energy parts, including deployment, geometry, material, qualification, and status. Unpublished or unverified details are explicitly marked rather than inferred.*

---

### Detailed Part-by-Part Descriptions

#### 1. Vallourec WAAM Waterbushing (TotalEnergies, Elgin-Franklin Field)

**Part, OEM, and location.** The waterbushing was designed and manufactured by Vallourec with tool-path development support from RAMLAB (Rotterdam) and deployed on TotalEnergies' HP/HT EIG well in the Elgin-Franklin field, North Sea (jin2025researchandapplications pages 1-2).

**Role in the larger system.** Waterbushings are safety-critical drilling components that sit in the BOP stack area and counter hydrocarbon kicks from wells under construction. Failure can result in equipment destruction; strength and reliability are paramount (jin2025researchandapplications pages 1-2).

**Process, material, heat treatment.** Wire Arc Additive Manufacturing (WAAM) using a welding source and robotic arm depositing material layer by layer in near-net shapes; Vallourec leveraged its welding, metallurgy, NDE, threading, surface-treatment, and pressure-testing expertise. The specific alloy is not published. Post-processing included heat treatment, ultrasonic testing, visual inspection, and pressure testing (jin2025researchandapplications pages 1-2).

**Size and mass.** 1.2 m tall, 220 kg—approximately half the weight of the conventionally forged and machined equivalent (jin2025researchandapplications pages 2-2, jin2025researchandapplications pages 1-2).

**Parts replaced and savings.** Replaces a single conventionally forged-and-machined waterbushing; 45% fewer CO₂ emissions compared to the conventional route; shorter guaranteed lead times; freedom to manufacture to customer-specific dimensions, eliminating the need to rent from a limited pool of standard-size waterbushings (jin2025researchandapplications pages 2-2).

**Performance requirements.** Pressure-containing, HP/HT service, safety-critical component requiring strength and reliability against hydrocarbon well kicks. Specific pressure, temperature, and fatigue data are not published (jin2025researchandapplications pages 1-2).

**Qualification.** More than 150 tests including ultrasonic examination, visual inspection, heat-treatment verification, and pressure testing. Vallourec and TotalEnergies chose to go above and beyond industry-standard NDE for this component. The specific API or DNV qualification route is not published (jin2025researchandapplications pages 1-2).

**Status.** World's first field-deployed WAAM pressure-containing component. Deployed February 2021. Described as the "world's first 3D-printed safety-critical component" (jin2025researchandapplications pages 2-2).

**Sources.** TotalEnergies/Vallourec case study reproduced in Jin et al., *Materials* 2025, doi:10.3390/ma18143353 (jin2025researchandapplications pages 1-2, jin2025researchandapplications pages 2-2). Geometry shown in photos within the case study.

---

#### 2. Baker Hughes NovaLT12 First-Stage High-Pressure Turbine Nozzle (S1N)

**Part, OEM, and location.** First-stage high-pressure turbine nozzle sectors for the NovaLT family of industrial gas turbines, developed entirely within Baker Hughes. Prototypes tested on internal Baker Hughes prototype engines; five AM sectors (out of 22 total) installed on an unnamed customer's commercial NovaLT12 unit (tripoli2023additivemanufacturinggas pages 1-2).

**Role in the larger system.** The S1N directs hot gas onto the first-stage turbine rotor. The NovaLT family has more than 900 units installed with approximately 80 million fleet hours. These gas turbines serve oil and gas compression, power generation, and mechanical-drive applications (tripoli2023additivemanufacturinggas pages 1-2).

**Process, material, heat treatment.** Direct Metal Laser Melting (DMLM); proprietary NP110 nickel-based superalloy, patented by Baker Hughes (EP3426811B1), developed from the René 108 / CM247LC high-gamma-prime family with chemistry modifications for weldability; heat treatment and HIP reduce residual stress and anisotropy; production including printing, post-processing, and machining is performed entirely in-house (tripoli2023additivemanufacturinggas pages 1-2).

**Size and mass.** Specific nozzle-sector dimensions and mass are not published in the retrieved paper. Each sector is part of a 22-sector annular nozzle ring (tripoli2023additivemanufacturinggas pages 1-2).

**Parts replaced and savings.** One-for-one replacement of investment-cast nozzle sectors; AM eliminates tooling development costs and lead time and allows rapid geometry customization for site-specific operating conditions (tripoli2023additivemanufacturinggas pages 1-2).

**Performance requirements.** Oxidation, LCF, HCF, creep, and crack propagation assessed against proprietary design requirements; thermal gradients during transient operation produce bending loads on platforms and stress on airfoils; the most demanding location is the trailing-edge hub fillet (tripoli2023additivemanufacturinggas pages 2-4).

**Qualification.** Prototype test: 56 cycles and 81 firing hours on an internal prototype engine, followed by disassembly, visual/FPI inspection, and CT inspection with no indications found. Endurance test: more than 20,000 hours on a commercial unit with borescope inspections every 8,000 hours; at 20,000 hours the parts were disassembled, inspected in detail, and showed no difference from the investment-cast version; both AM and cast parts showed similar normal wear-state degradation. Parts were reinstalled and the test continues toward 35,000 hours (the first major maintenance interval) (tripoli2023additivemanufacturinggas pages 4-5).

**Status.** Field validation, ongoing as of October 2023. Multi-year, multi-discipline program completed prototype, endurance, and commercial engine tests (tripoli2023additivemanufacturinggas pages 4-5).

**Sources.** Tripoli et al., "Additive Manufacturing Gas Turbine High Pressure Nozzles: Design and Validation," 11th IGTC, Brussels, October 2023 (tripoli2023additivemanufacturinggas pages 1-2, tripoli2023additivemanufacturinggas pages 2-4, tripoli2023additivemanufacturinggas pages 4-5). Geometry shown in Figures 2–5; inspection/test photos in Figures 6–10. Related papers: Cecconi & Giovannetti, GT2023-103043; Callisti & Dimatteo, GT2023-102874.

---

#### 3. Baker Hughes Hydrogen-Ready Gas Turbine Fuel Burner/Injector

**Part, OEM, and location.** Single-piece fuel burner (gas injector) for Baker Hughes / Nuovo Pignone Tecnologie gas turbines, designed for operation with both natural gas and hydrogen (cascino2025experimentalvalidationand pages 1-2).

**Role in the larger system.** The burner injects and premixes fuel and air in the gas turbine combustion system. For hydrogen operation, AM enables single-piece construction that eliminates internal sealing joints, minimizing hydrogen leak paths (cascino2025experimentalvalidationand pages 2-4).

**Process, material, heat treatment.** Metal powder-bed AM (specific machine and alloy not published); complex three-dimensional fuel and air channels with variable cross-sections; stress relief and heat treatment referenced but not detailed (cascino2025experimentalvalidationand pages 2-4).

**Size and mass.** Not published.

**Performance requirements.** Must resist high-cycle fatigue under combustion-induced vibration; hydrogen embrittlement resistance required; flashback resistance and full fuel-air premixing (cascino2025experimentalvalidationand pages 1-2).

**Qualification.** Development-stage ping-test modal/damping characterization combined with numerical half-power-bandwidth analysis; no field operating hours reported (cascino2025experimentalvalidationand pages 2-4).

**Status.** Prototype/development as of December 2025.

**Sources.** Cascino et al., *Machines* 2025, 13, 1111, doi:10.3390/machines13121111 (cascino2025experimentalvalidationand pages 1-2, cascino2025experimentalvalidationand pages 2-4).

---

#### 4. Baker Hughes / Nuovo Pignone Topology-Optimized Centrifugal Compressor Impeller

**Part, OEM, and location.** 3D centrifugal compressor impeller for oil and gas service, topology-optimized and additively manufactured, developed by Baker Hughes / BHGE Nuovo Pignone with the University of Florence (meli2020ageneralframework pages 1-2).

**Role in the larger system.** Rotoric component in a centrifugal compressor for oil and gas applications; designed for high-speed, high-load service (meli2020ageneralframework pages 1-2).

**Process, material, heat treatment.** DMLS on an EOS M400 (400 × 400 × 400 mm build volume); IN718 Inconel; recommended build orientation approximately 45° from horizontal to balance support-structure minimization and residual-stress uniformity; HIP and annealing are referenced as typical post-processing steps (meli2020ageneralframework pages 8-10).

**Size and mass.** Physical dimensions not published. Approximately 30% mass reduction achieved relative to the baseline non-optimized design; stress reduced below 905 MPa; maximum radial displacement maintained below 0.17 mm; modal frequencies optimized around the operating range (meli2020ageneralframework pages 8-10).

**Performance requirements.** Must withstand centrifugal loading at high speed; stress limit below approximately 900 MPa; modal frequency constraints to avoid resonance within the operating speed range (meli2020ageneralframework pages 8-10).

**Status.** Prototype manufactured by 2020. No field installation or operating hours reported.

**Sources.** Meli et al., *IEEE Access* 2020, 8, 60259–60269, doi:10.1109/ACCESS.2020.2982841 (meli2020ageneralframework pages 1-2, meli2020ageneralframework pages 8-10). Optimized geometry in Figure 10; finished prototype in Figure 11; results in Tables 6–7.

---

#### 5. DNV JIP AM Alloy 718 Sour-Service Qualification Blanks

**Part and context.** Not a production part but near-net-shape test blanks produced as part of a DNV-led Joint Industry Project (JIP) with cross-value-chain oil and gas member companies, specifically to evaluate whether LPBF Alloy 718 can meet the environmental limits for sour service specified in NACE MR0175/ISO 15156 (cao2022performanceofadditively pages 1-3).

**Process, material, heat treatment.** LPBF on three machines: SLM Solutions SLM 280 (50 µm layers, argon, customized process), EOS M290 (40 µm layers, argon, customized process), and 3D Systems ProX DMP 320B (60 µm layers, argon, default UNS N07718 parameters). All used argon-atomized N07718 powder (15–53 µm range). Heat treatment per API 6ACRA 150K designation: solution anneal 1021–1052 °C for 1–2.5 h, air cool; age 700–750 °C for 8 h minimum, furnace cool to 600–650 °C for 8 h minimum, air cool. Post-fabrication routes included SR+HIP+STA, HIP+STA, and a proprietary route+STA (per ASTM F3055 classification). Horizontal and vertical build orientations tested (cao2022performanceofadditively pages 1-3, cao2022performanceofadditively pages 3-5).

**Testing performed.** Room-temperature and 204 °C tensile (ASTM E8), Charpy impact at RT (ASTM E23), fracture toughness (ASTM E1820); sour-service performance via NACE TM0177 Method A proof-ring testing (GHSC) and NACE TM0198 SSR testing (SCC) under environmental limits analogous to the wrought 718 150K ballot conditions (cao2022performanceofadditively pages 1-3, cao2022performanceofadditively pages 3-5).

**Status.** Material qualification study published 2022. At the time of publication, AM alloys were not yet accepted in NACE MR0175/ISO 15156, and the paper explicitly states that AM 718 was not currently acceptable per that standard (cao2022performanceofadditively pages 1-3).

**Sources.** Cao & Taylor, AMPP CORROSION 2022, Paper No. 18029, doi:10.5006/C2022-18029 (cao2022performanceofadditively pages 1-3, cao2022performanceofadditively pages 3-5). Build layout in Figure 1; machine and process details in Table 3; test matrix in Table 4.

---

#### 6. Binder-Jetted/Cast KSB Closed-Vane Pump Impeller (Dow Chemical Ibérica)

**Part, supplier, and location.** Closed-vane centrifugal-pump impeller, reverse-engineered from an original KSB spare part, deployed in pump P at Dow Chemical Ibérica's polyol/polyglycol plant in Tarragona, Spain (hernandez2023technicalandeconomicb pages 46-50, hernandez2023technicalandeconomica pages 98-100).

**Role in the larger system.** The impeller is the rotating element of a centrifugal process pump handling polyol/polyglycol products at multiple viscosities (30, 180, 500 cSt) (hernandez2023technicalandeconomica pages 98-100).

**Process, material, heat treatment.** Sand mold fabricated by binder jetting 3D printing; impeller cast from EN 1.4408 (AISI 316 stainless steel), matching the original material. Post-processing included machining and polishing (hernandez2023technicalandeconomicb pages 46-50).

**Size and mass.** ø206 mm diameter, 68 mm height, 4 kg (hernandez2023technicalandeconomicb pages 7-11, hernandez2023technicalandeconomica pages 98-100).

**Performance requirements.** Must maintain pump pressure (~4 bar) and motor current at multiple product viscosities. At 500 cSt: average current 9.34 A (versus 9.41 A with original); pump pressure 3.97 bar (versus 3.99 bar); product flow and tank level similar (hernandez2023technicalandeconomica pages 98-100).

**Qualification.** Metallographic study showed austenitic matrix with 6.3% ferritic phase and 40 µm × 8 µm ferrite grains without precipitated carbides; operational validation by comparison with original impeller performance; no formal API/ASME qualification reported (hernandez2023technicalandeconomicb pages 7-11).

**Status.** In plant service from 30 October 2020 to April 2021 (six months) (hernandez2023technicalandeconomica pages 98-100).

**Sources.** Hernández Hernández, doctoral thesis, Universitat Rovira i Virgili, 2023 (hernandez2023technicalandeconomicb pages 7-11, hernandez2023technicalandeconomica pages 98-100, hernandez2023technicalandeconomicb pages 46-50). Dimensions, metallography, and performance data in Chapter 3 and abstract.

---

#### 7. SLM Ti6Al4V Flowserve SIHI Open Pump Impeller (Dow Chemical Ibérica)

**Part, supplier, and location.** Open 16-vane vacuum-pump impeller, reverse-engineered from an original Flowserve SIHI part, deployed in pump O at Dow Chemical Ibérica's hydrocarbon plant in Tarragona, Spain (hernandez2023technicalandeconomic pages 73-77, hernandez2023technicalandeconomicb pages 82-88).

**Role in the larger system.** High-pressure stage of a centrifugal vacuum pump serving hydrocarbon process vessels (hernandez2023technicalandeconomica pages 82-88).

**Process, material, heat treatment.** Selective Laser Melting on a Renishaw RenAM 500; Ti6Al4V titanium alloy (replacing original stainless steel 1.4027.05, which was unavailable as AM powder); argon atmosphere; 2,056 layers at 60 µm layer thickness; total build time approximately 40 h 38 min including cooldown; 0.5 mm extra material added for machining allowance (hernandez2023technicalandeconomicb pages 82-88, hernandez2023technicalandeconomica pages 82-88).

**Size and mass.** ø230 mm diameter, 60 mm height; 2.990 kg versus 5.247 kg original (43% weight reduction) (hernandez2023technicalandeconomicb pages 7-11, hernandez2023technicalandeconomica pages 98-100).

**Qualification.** Heat treatment, machining to 0.025–0.05 mm tolerances, coupon tensile tests, liquid-penetrant NDT, and ISO 1940 dynamic balancing at 750 rpm—all satisfactory. No formal API/ASME route stated (hernandez2023technicalandeconomicb pages 82-88, hernandez2023technicalandeconomica pages 82-88).

**Performance requirements.** Pump power approximately 11–12 kW; vacuum service with liquid and gaseous hydrocarbon products (hernandez2023technicalandeconomica pages 98-100).

**Status.** Installed 16 June 2022; operated to October 2022 (approximately four months); performance judged similar to original (hernandez2023technicalandeconomica pages 98-100).

**Sources.** Hernández Hernández, doctoral thesis, 2023 (hernandez2023technicalandeconomicb pages 7-11, hernandez2023technicalandeconomica pages 98-100, hernandez2023technicalandeconomicb pages 82-88, hernandez2023technicalandeconomica pages 82-88). Renishaw RenAM 500 build details, geometry, and processing in Chapter 4.

---

#### 8. Safer Plug Company Titanium Gateway Manifold

**Part and location.** A titanium gateway manifold for a pipeline isolation/inspection tool, designed for 6-inch-diameter pipework (sireesha2018areviewon pages 6-7).

**Process, material.** Powder bed fusion (LPBF); Ti-6Al-4V. Complex internal channels as small as 1 mm in diameter (sireesha2018areviewon pages 6-7).

**Qualification.** Cited against ASTM F2924-14 (standard specification for AM Ti-6Al-4V); the company was undertaking type-approval certification to produce manifolds on demand (sireesha2018areviewon pages 6-7).

**Status.** Development/type-approval stage as of 2018; no confirmed field deployment in the cited source.

**Sources.** Sireesha et al., *RSC Advances* 2018, 8, 22460–22468, doi:10.1039/C8RA03194K (sireesha2018areviewon pages 6-7).

---

#### 9. TechnipFMC First-of-a-Kind WAAM Subsea Flange

**Part and context.** Described as the "first of a kind 3D printed subsea flange" in an OTC conference paper; a subsequent 2025 paper describes a WAAM subsea tee-branch component with integrated substrate (tang2026applicationofadditive pages 7-9).

**Process.** Wire arc additive manufacturing (WAAM). Material, dimensions, and detailed qualification route are not available from the retrieved abstract/index records.

**Status.** Development/qualification, presented at OTC 2023.

**Sources.** Arcangeletti et al., OTC 2023, doi:10.4043/32364-MS; Caron et al., OTC 2025, doi:10.4043/35610-MS. Full-text papers were not retrievable.

---

#### 10. 3D Metalforge / Sembcorp Marine Metal AM Parts aboard ConocoPhillips *Polar Endeavor*

**Part and location.** Metal additively manufactured mechanical spare parts installed aboard the oil tanker *Polar Endeavor*, owned by ConocoPhillips Polar Tankers (godec2022applicationsofam pages 224-227).

**Process and qualification.** Metal AM (exact process and machine not published in the retrieved passage); developed with ABS classification society involvement (godec2022applicationsofam pages 224-227).

**Status.** Installed on the tanker by approximately 2022; specific part names, materials, dimensions, and service hours are not published in the retrieved source.

**Sources.** Godec et al., *Applications of AM*, Springer, 2022, doi:10.1007/978-3-031-05863-9_6 (godec2022applicationsofam pages 224-227).

---

### Additional Context: Qualification Standards Landscape

The adoption of AM in oil and gas remains in its early stages relative to aerospace. API 20S (Additive Manufacturing for the Petroleum and Natural Gas Industries) was published in 2021 to provide a risk-based qualification framework applicable to equipment covered by API 6A, 16A, and 17D, among others. No specific parts publicly documented as "API 20S-qualified" were identified in the accessible literature as of this search. The DNV JIP on AM Alloy 718 (Cao & Taylor, 2022) represents the most detailed public sour-service qualification dataset for LPBF nickel alloys and explicitly notes that AM alloys have not yet been balloted into NACE MR0175/ISO 15156 (cao2022performanceofadditively pages 1-3). DNV-CG-0197 and DNV-ST-B203 provide certification frameworks for AM in marine/offshore applications, and classification societies (Lloyd's Register, DNV, ABS, Bureau Veritas) began publishing AM guidance between 2016 and 2018 (godec2022applicationsofam pages 224-227). The ORNL/Sandia geothermal AM study evaluated eight downhole-tool geometries for AM manufacturability in materials including 17-4 PH, 4140, and Inconel 718, with recommendations for LPBF and DED processes, but no field-deployed parts resulted from that study (polsky2021studyofadditive pages 15-17, polsky2021studyofadditive pages 25-27).

### Limitations and Parts Not Found

Despite extensive searching, several categories of parts mentioned in the query scope were not found with sufficient public documentation to meet the requested criteria:

- **Equinor's first AM part on Troll or Oseberg**: Referenced in industry press but no peer-reviewed or DOE source with part name, material, dimensions, or qualification details was retrievable.
- **Shell Pernis/Moerdijk refinery 3D-printed parts**: No primary-source documentation found.
- **SLB (Schlumberger) / Cameron / OneSubsea specific AM deployed parts**: No specific named parts with dimensions and qualification data found in accessible literature.
- **Halliburton 3D-printed drill bit bodies or downhole tools**: Referenced generically in reviews but no specific named deployed part found.
- **Emerson (Fisher) AM valve trim/cages**: Not found in accessible literature.
- **Weatherford, NOV, Aker Solutions, Woodside, Aramco, ADNOC, Petrobras specific AM parts**: Not documented in retrievable primary sources.
- **Sulzer AM pump impellers for oil and gas**: Referenced in secondary literature but no specific named deployed part found.

Many of these companies have active AM programs documented in industry press releases and OEM websites, but their specific part details (geometry, dimensions, materials, qualification) are either proprietary, export-controlled, or published in conference papers (OTC, ADIPEC, SPE) whose full texts were not retrievable during this search. The user is encouraged to pursue the unobtainable references listed throughout this catalog—particularly Wooldridge et al. (OTC-30641, 2020), Vendra & Gladkikh (ASM Handbook 24A, 2023), Malkawi et al. (SPE-207628, 2021), De Bernardi (OMAE2020-19271), and Stella et al. (SPE-211141, 2022)—which likely contain additional specific part details.

References

1. (jin2025researchandapplications pages 1-2): Xiang Jin, Jubao Liu, Wei Fan, Mingyuan Sun, Zhongmin Xiao, Zongheng Fan, Ming Yang, and Liming Yao. Research and applications of additive manufacturing in oil and gas extraction and gathering engineering. Materials, Jul 2025. URL: https://doi.org/10.3390/ma18143353, doi:10.3390/ma18143353. This article has 17 citations.

2. (jin2025researchandapplications pages 2-2): Xiang Jin, Jubao Liu, Wei Fan, Mingyuan Sun, Zhongmin Xiao, Zongheng Fan, Ming Yang, and Liming Yao. Research and applications of additive manufacturing in oil and gas extraction and gathering engineering. Materials, Jul 2025. URL: https://doi.org/10.3390/ma18143353, doi:10.3390/ma18143353. This article has 17 citations.

3. (tripoli2023additivemanufacturinggas pages 1-2): G Tripoli, P Wluka, S Colantoni, and P Del Turco. Additive manufacturing gas turbine high pressure nozzles: design and validation. Unknown journal, 2023.

4. (tripoli2023additivemanufacturinggas pages 2-4): G Tripoli, P Wluka, S Colantoni, and P Del Turco. Additive manufacturing gas turbine high pressure nozzles: design and validation. Unknown journal, 2023.

5. (tripoli2023additivemanufacturinggas pages 4-5): G Tripoli, P Wluka, S Colantoni, and P Del Turco. Additive manufacturing gas turbine high pressure nozzles: design and validation. Unknown journal, 2023.

6. (cascino2025experimentalvalidationand pages 1-2): Alessio Cascino, Enrico Meli, Andrea Rindi, Egidio Pucci, and Emanuele Matoni. Experimental validation and dynamic analysis of additive manufacturing burner for gas turbine applications. Machines, 13:1111, Dec 2025. URL: https://doi.org/10.3390/machines13121111, doi:10.3390/machines13121111. This article has 15 citations.

7. (cascino2025experimentalvalidationand pages 2-4): Alessio Cascino, Enrico Meli, Andrea Rindi, Egidio Pucci, and Emanuele Matoni. Experimental validation and dynamic analysis of additive manufacturing burner for gas turbine applications. Machines, 13:1111, Dec 2025. URL: https://doi.org/10.3390/machines13121111, doi:10.3390/machines13121111. This article has 15 citations.

8. (meli2020ageneralframework pages 1-2): Enrico Meli, R. Furferi, A. Rind, A. Ridolfi, Y. Volpe, and Francesco Buonamici. A general framework for designing 3d impellers using topology optimization and additive manufacturing. IEEE Access, 8:60259-60269, Mar 2020. URL: https://doi.org/10.1109/access.2020.2982841, doi:10.1109/access.2020.2982841. This article has 26 citations and is from a peer-reviewed journal.

9. (meli2020ageneralframework pages 8-10): Enrico Meli, R. Furferi, A. Rind, A. Ridolfi, Y. Volpe, and Francesco Buonamici. A general framework for designing 3d impellers using topology optimization and additive manufacturing. IEEE Access, 8:60259-60269, Mar 2020. URL: https://doi.org/10.1109/access.2020.2982841, doi:10.1109/access.2020.2982841. This article has 26 citations and is from a peer-reviewed journal.

10. (cao2022performanceofadditively pages 1-3): Liu Cao and Christopher Taylor. Performance of additively manufactured alloy 718 in sour service. CONFERENCE 2022, pages 1-17, Mar 2022. URL: https://doi.org/10.5006/c2022-18029, doi:10.5006/c2022-18029. This article has 5 citations.

11. (cao2022performanceofadditively pages 3-5): Liu Cao and Christopher Taylor. Performance of additively manufactured alloy 718 in sour service. CONFERENCE 2022, pages 1-17, Mar 2022. URL: https://doi.org/10.5006/c2022-18029, doi:10.5006/c2022-18029. This article has 5 citations.

12. (hernandez2023technicalandeconomicb pages 7-11): F Hernández Hernández. Technical and economic feasibility study of metal 3d printing in the chemical industry: application to pump impellers. Unknown journal, 2023.

13. (hernandez2023technicalandeconomica pages 98-100): F Hernández Hernández. Technical and economic feasibility study of metal 3d printing in the chemical industry: application to pump impellers. Unknown journal, 2023.

14. (hernandez2023technicalandeconomicb pages 46-50): F Hernández Hernández. Technical and economic feasibility study of metal 3d printing in the chemical industry: application to pump impellers. Unknown journal, 2023.

15. (hernandez2023technicalandeconomicb pages 82-88): F Hernández Hernández. Technical and economic feasibility study of metal 3d printing in the chemical industry: application to pump impellers. Unknown journal, 2023.

16. (hernandez2023technicalandeconomica pages 82-88): F Hernández Hernández. Technical and economic feasibility study of metal 3d printing in the chemical industry: application to pump impellers. Unknown journal, 2023.

17. (sireesha2018areviewon pages 6-7): Merum Sireesha, Jeremy Lee, A. Sandeep Kranthi Kiran, Veluru Jagadeesh Babu, Bernard B. T. Kee, and Seeram Ramakrishna. A review on additive manufacturing and its way into the oil and gas industry. RSC Advances, 8:22460-22468, Jun 2018. URL: https://doi.org/10.1039/c8ra03194k, doi:10.1039/c8ra03194k. This article has 209 citations and is from a peer-reviewed journal.

18. (godec2022applicationsofam pages 224-227): Damir Godec, Tomislav Breški, Miodrag Katalenić, Axel Nordin, Olaf Diegel, Per Kristav, Damien Motte, and Jože Tavčar. Applications of am. Springer Tracts in Additive Manufacturing, pages 149-229, Jan 2022. URL: https://doi.org/10.1007/978-3-031-05863-9\_6, doi:10.1007/978-3-031-05863-9\_6. This article has 12 citations.

19. (hernandez2023technicalandeconomic pages 73-77): F Hernández Hernández. Technical and economic feasibility study of metal 3d printing in the chemical industry: application to pump impellers. Unknown journal, 2023.

20. (tang2026applicationofadditive pages 7-9): Hangbin Tang, Zhenyun Ma, Haiwen Ge, Wei Hua, and Pengpeng Dong. Application of additive manufacturing technology in marine equipment: a review. Metals, 16:596, May 2026. URL: https://doi.org/10.3390/met16060596, doi:10.3390/met16060596. This article has 2 citations.

21. (polsky2021studyofadditive pages 15-17): Yarom Polsky, Kristina Armstrong, Phillip Chesser, Brian Post, Chris Price, Jian-Cherng Su, and Annie Wang. Study of additive manufacturing applications to geothermal technologies final project report. ArXiv, Oct 2021. URL: https://doi.org/10.2172/1778076, doi:10.2172/1778076. This article has 5 citations.

22. (polsky2021studyofadditive pages 25-27): Yarom Polsky, Kristina Armstrong, Phillip Chesser, Brian Post, Chris Price, Jian-Cherng Su, and Annie Wang. Study of additive manufacturing applications to geothermal technologies final project report. ArXiv, Oct 2021. URL: https://doi.org/10.2172/1778076, doi:10.2172/1778076. This article has 5 citations.
