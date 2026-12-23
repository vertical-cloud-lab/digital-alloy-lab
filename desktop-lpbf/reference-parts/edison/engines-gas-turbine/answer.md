Question: Context. A university lab is building a small desktop laser powder bed fusion (LPBF) machine: a 400 W single-mode
1070 nm fiber laser with a galvo scanner (76 um spot), argon, 30 um layers, a 112 x 51 mm build plate (11 mm tall
builds) and a 40 mm diameter plate (15 mm builds); AlSi10Mg first, then 316L and others. To pick realistic test
pieces, it is cataloging REAL aerospace parts that have been made by additive manufacturing, LPBF first but also
EBM, DED (powder and wire, including EBAM, WAAM and plasma-wire RPD), binder jetting and others, and will make CAD
reconstructions of each from public geometry (papers, NASA reports, patents, OEM case studies, photos).

For EVERY specific, named part you can find (not generic test coupons or hypothetical designs), give:
1. the part, the OEM / program / supplier, and the vehicle or engine it flies on;
2. its role in the larger system: subsystem, function, and what it connects to;
3. process, machine model, material, and heat treatment / HIP / finishing;
4. size, mass, build orientation, with numbers where published;
5. how many parts it replaced and the savings in mass, cost, lead time;
6. performance requirements: temperatures, pressures, loads, fatigue life, vibration, fluids carried;
7. qualification and certification: FAA/EASA certification, standards used (e.g. NASA-STD-6030, MSFC-SPEC-3717,
   SAE AMS7003/AMS7004 etc.), hot-fire or engine-test time, flights and counts, published allowables, CT/NDE
   findings, fatigue and tensile data measured on the part or its witness coupons;
8. status (development, tested, flown, in serial production) with dates;
9. sources with DOI or URL, and which figure or table in each source shows the part's geometry or dimensions.
Prefer primary sources (NASA NTRS reports, AIAA/JPC papers, journal papers, patents, OEM statements). Say clearly
when a number is not published. Skip anything marked export-controlled or proprietary. Be exhaustive: list as many
distinct real parts as you can find, as a table first and then a short paragraph per part.

Scope: aircraft gas turbine engines and APUs (turbofan, turboprop, turboshaft): e.g. GE LEAP fuel nozzle tip, GE T25 sensor housing (GE90-94B), GE9X printed parts (fuel nozzles, heat exchanger, inducer, particle separator, TiAl LPT blades), GE Catalyst, Rolls-Royce Trent XWB-97 front bearing housing, Pratt & Whitney / MTU PW1100G borescope bosses, Honeywell ATF3 bearing housing and other Honeywell parts, Safran (Arrano injectors, APU parts), Siemens, GKN, ITP, Avio Aero, Liebherr, plus combustors, vanes, blades, seals, brackets, manifolds, oil and fuel system parts.

# Catalog of Additively Manufactured Aerospace Gas Turbine Engine Parts

## Summary Table

The following table consolidates all specific, named additively manufactured parts identified in the open literature for aircraft gas turbine engines, APUs, and closely adjacent structural aircraft parts. Where a datum is not published in the retrieved primary or secondary sources, this is explicitly noted.

| Part name | OEM / supplier | Engine / vehicle | AM process | Material | Consolidation | Key savings | Published size / mass | Status | Qualification / certification |
|---|---|---|---|---|---|---|---|---|---|
| LEAP fuel-nozzle tip | GE Aviation / CFM International | LEAP-1A, -1B, -1C; Airbus A320neo, Boeing 737 MAX, COMAC C919 | DMLM / laser PBF | Co-Cr alloy | 20 welded pieces → 1 | ≈25% lighter; ≈5× durability; welding eliminated | Absolute dimensions and mass not published in retrieved sources | Serial production; >30,000 reportedly in service by 2018 | Qualified as part of the FAA/EASA-certified LEAP engine; public part-level allowables and witness-coupon data not published (tepylo2019laser‐basedadditivemanufacturing pages 27-31, wegrzyn2022theuseof pages 6-9, srinivasan2022recentadvancesin pages 3-4) |
| T25 compressor-inlet temperature-sensor housing | GE Aviation | GE90-94B; Boeing 777 | DMLM / laser PBF | Co-Cr alloy reported; exact grade not published | Not published | Enabled low-volume replacement production; quantitative mass, cost, and lead-time savings not published | “Fist-sized”; absolute dimensions and mass not published | FAA approval announced in 2015; planned retrofit to >400 engines | Identified as the first FAA-certified AM component in a commercial jet engine; standards, fatigue data, and CT acceptance limits not public (tepylo2019laser‐basedadditivemanufacturing pages 27-31, marcano2019additivemanufacturingfor pages 15-19) |
| GE9X fuel nozzles | GE Aviation | GE9X; Boeing 777X | Laser PBF / DMLM | Co-Cr alloy | Often reported as 20 pieces → 1, following the LEAP architecture; GE9X-specific count not established here | Public GE9X-specific mass, cost, and lead-time savings not published | Not published | GE9X production configuration; engine FAA type-certified in 2020 | Part-specific certification record and allowables not public; some secondary sources conflate LEAP and GE9X nozzle data (subeshan2024metaladditivemanufacturing pages 11-13, wegrzyn2022theuseof pages 6-9) |
| GE9X TiAl low-pressure-turbine blades | Avio Aero / GE Aviation | GE9X; Boeing 777X | Electron-beam PBF / EBM; Arcam production fleet | Ti-48Al-2Cr-2Nb (Ti-48-2-2) | One blade replaces one conventionally produced blade; no assembly consolidation | ≈45–50% lighter than Ni-superalloy blade; reduced centrifugal loading | Approximately 400 mm long reported; absolute mass and build orientation not published | Serial production; 777X first flight in 2020 | Qualified within the GE9X type design; production HIP cycle, NDE limits, fatigue allowables, and blade count are not public (fu2022actualstateoftheartof pages 29-31, sinha2022areviewon pages 14-17, baudana2018γtitaniumaluminidealloys pages 64-70) |
| GE9X combustion mixer | GE Aviation | GE9X; Boeing 777X | Laser PBF / DMLM | Co-Cr reported in secondary review | Not published | Not published | Not published | Production engine component reported | GE9X engine type-certified; component-level certification evidence and test data not publicly separated (wegrzyn2022theuseof pages 6-9) |
| GE9X cyclonic inducer | GE Aviation | GE9X; Boeing 777X | Laser PBF / DMLM | Co-Cr reported in secondary review | Not published | Not published | Eight units per engine reported in secondary literature; dimensions and mass not published | Production engine component reported | GE9X engine type-certified; part-specific allowables and NDE findings not published (wegrzyn2022theuseof pages 6-9) |
| GE9X heat exchanger | GE Aviation | GE9X; Boeing 777X | Laser PBF / DMLM | Co-Cr reported in secondary review | Not published | Not published | One per engine often reported; dimensions and mass not published | Production engine component reported | GE9X engine type-certified; part-level certification basis and qualification data not public (wegrzyn2022theuseof pages 6-9) |
| Catalyst AM component set | GE Aviation / Avio Aero | Catalyst turboprop; Beechcraft Denali | Multiple metal-AM processes; individual machines and alloys not publicly itemized | Not published by component | 855 conventionally manufactured pieces consolidated into 12 AM parts | ≈5% engine-mass reduction; ≈1% specific-fuel-consumption improvement; fewer suppliers | Individual-part dimensions and masses not published | Catalyst FAA type certificate issued in 2025; production program | FAA engine certification reported, but component-level standards, CT findings, allowables, and the identities of all 12 parts remain unpublished (boretti2026metaladditivemanufacturing pages 10-11, bihlman2020amethodologyto pages 42-47) |
| GEnx TiAl low-pressure-turbine blades **(non-AM comparator)** | GE Aviation | GEnx-1B / -2B; Boeing 787 / 747-8 | Investment casting, not additive manufacturing | Ti-48Al-2Nb-2Cr / Ti-48-2-2 | None | ≈50% lighter than replaced Ni-superalloy blades | Not published in retrieved sources | Commercial service since 2012 | Certified conventional TiAl rotating hardware; included only as a comparator and must not be catalogued as an AM part (grilli2021criticalrawmaterials pages 14-16) |
| Trent XWB-97 front-bearing housing with integrated stators | Rolls-Royce | Trent XWB-97 test engine; Airbus A350-1000 program | Metal AM generally reported as EBM; retrieved evidence does not substantiate DED | Titanium alloy; grade not published | Housing incorporating 48 aerofoils | Manufacturing-time reduction sometimes reported as ≈30%, but not firmly tied to this article in primary evidence; mass saving not published | ≈1.5 m diameter; ≈0.5 m axial depth often reported; 48 aerofoils | Built and ground-engine-tested as a development demonstrator; production-flight use not established | Not shown to be a certified serial-flight component; public fatigue, CT, and allowables data unavailable (tepylo2019laser‐basedadditivemanufacturing pages 31-35, marcano2019additivemanufacturingfor pages 15-19) |
| Trent XWB-97 compressor stator aerofoils | Rolls-Royce | Trent XWB-97; Airbus A350-1000 program | Titanium metal AM; exact production process and machine not established in retrieved evidence | Titanium alloy; grade not published | Associated with the integrated front-bearing-housing demonstrator | Not published | Aerofoils approximately 300 mm high and up to 100 mm wide | Development / engine-test hardware; serial flight status not established | No separate FAA/EASA part certification, standards, or coupon dataset publicly identified (tepylo2019laser‐basedadditivemanufacturing pages 31-35) |
| PW1500G compressor stator vanes | Pratt & Whitney | PW1500G; Airbus A220 | Laser PBF followed by thermal treatment, surface finishing, and CNC machining | Inconel; exact grade not published | Not published | Secondary source reports ≈50% lower weight and ≈15-month lead-time reduction | Not published | Reported as qualified; exact serial-production status not established | Engine is certified, but public part-level approval, allowables, fatigue data, and NDE criteria were not found (wegrzyn2022theuseof pages 6-9, srinivasan2022recentadvancesin pages 3-4) |
| Borescope bosses | MTU Aero Engines | PW1100G-JM geared turbofan; Airbus A320neo family | Laser PBF / selective laser melting | Nickel alloy; exact grade not publicly established here | Not published | Production and supply-chain benefits claimed; quantitative savings not published | Not published | Publicly reported serial production | Qualification details, certification basis, witness-coupon properties, and CT limits were not available in the retrieved evidence corpus |
| Passenger-floor galley diagonal fittings | Norsk Titanium / Boeing | Boeing 787-9 Dreamliner | Rapid Plasma Deposition (RPD), plasma-wire DED; MERKE IV system illustrated | Ti-6Al-4V | Near-net preform replaces heavily machined wrought stock; exact part-count consolidation not published | Material and cost reduction claimed; quantified mass saving not published | Dimensions and mass not published | First deliveries reported in 2017; production flight hardware | FAA-approved Boeing structural components after material and component testing; not an engine part (li2020recentadvancesin pages 1-4, zhang2019metaladditivemanufacturing pages 1-4, yusuf2019reviewtheimpact pages 8-10) |
| Spoiler-actuator hydraulic valve block | Liebherr-Aerospace | Airbus A380 flight-control system | Laser PBF | Titanium alloy; exact grade not given in retrieved evidence | Internal hydraulic passages consolidated into one block; replaced-part count not published | ≈35% lighter | Absolute dimensions and mass not published | Certified, flight-ready hardware reported | Aircraft-qualified component; exact EASA approval document, fatigue data, and NDE acceptance limits not published; not an engine part (ahmed2026additivemanufacturingin pages 21-23) |
| SGT-400 turbine blades | Siemens / Materials Solutions | Siemens SGT-400, 13 MW industrial gas turbine | DMLS / laser PBF on EOS equipment | Nickel-base superalloy; exact grade not published | Not published | Improved internal cooling geometry; production saving not quantified | Dimensions and mass not published | Full-load engine test completed | Demonstrated at ≈1,250 °C and ≈13,000 rpm; industrial rather than FAA/EASA certification, with test duration and fatigue dataset not published (sinha2022areviewon pages 14-17) |
| Burner swirler | Siemens Power Generation | Siemens industrial gas turbine; model not identified | EOS DMLS / laser PBF | Material not published | Not published | Design freedom and improved internal geometry; quantitative savings not published | Not published | Redesigned after Siemens acquired an EOS system in 2007; operational status not specified | Industrial qualification details and test hours not published (tepylo2019laser‐basedadditivemanufacturing pages 27-31) |
| A350 nacelle hinge bracket **(non-engine structural item)** | Airbus / AM supplier not identified in retrieved evidence | Airbus A350 nacelle installation | Laser PBF | Ti-6Al-4V | One optimized bracket replaces one machined bracket; no consolidation count published | ≈30% lighter; machining waste reportedly reduced from ≈95% to ≈5% for a related A350 bracket case | Absolute dimensions and mass not published | Flight-use status not established in the retrieved evidence | Certification record not identified; outside the requested gas-turbine-part scope and retained only as a reconstruction comparator (yusuf2019reviewtheimpact pages 8-10, ribeiro2022thermoelasticmodellingof pages 11-15) |


*Table: Evidence-qualified comparison of reported additively manufactured engine and adjacent aircraft components. Caveats identify non-AM comparators, non-engine hardware, and claims for which public part-level certification or dimensional data are unavailable.*

---

## Detailed Part-by-Part Descriptions

### 1. LEAP Fuel Nozzle Tip — GE Aviation / CFM International

**Part and program.** The LEAP fuel nozzle tip is the most widely cited AM aerospace engine part. Manufactured by GE Aviation at its Auburn, Alabama facility, the nozzle tip is used in the CFM LEAP-1A (Airbus A320neo family), LEAP-1B (Boeing 737 MAX), and LEAP-1C (COMAC C919) turbofan engines.

**Role.** The fuel nozzle tip is part of the combustor fuel-injection system, atomizing and distributing fuel into the combustion chamber. It connects to the fuel manifold upstream and faces hot combustion gases downstream.

**Process, material, and post-processing.** The nozzle tip is produced by direct metal laser melting (DMLM), a laser powder bed fusion process, using a cobalt-chromium alloy (tepylo2019laser‐basedadditivemanufacturing pages 27-31, wegrzyn2022theuseof pages 6-9, srinivasan2022recentadvancesin pages 3-4). Post-processing details (HIP, machining, heat treatment) have not been published in open literature.

**Size, mass, and consolidation.** AM enabled consolidation of 20 previously welded or brazed subcomponents into a single monolithic part. The resulting nozzle tip is approximately 25% lighter than the conventional design and reportedly exhibits a fivefold improvement in durability (tepylo2019laser‐basedadditivemanufacturing pages 27-31, wegrzyn2022theuseof pages 6-9). Absolute dimensions and mass are not published. Each LEAP engine contains 18–19 fuel nozzles; GE planned production of approximately 25,000–45,000 nozzle tips per year, and by 2018 more than 30,000 had been manufactured and placed into service (wegrzyn2022theuseof pages 6-9).

**Performance requirements.** The nozzle tip operates in the combustor hot section and must withstand combustion temperatures, fuel pressure, thermal cycling, and vibratory loads. Specific temperatures and pressures are not published.

**Qualification and certification.** The nozzle tip is qualified as part of the FAA- and EASA-certified LEAP engine type design. Part-level allowables, witness-coupon tensile and fatigue data, and CT/NDE acceptance criteria have not been released publicly (tepylo2019laser‐basedadditivemanufacturing pages 27-31, srinivasan2022recentadvancesin pages 3-4).

**Status.** Serial production, in service since 2015–2016.

---

### 2. T25 Compressor-Inlet Temperature-Sensor Housing — GE Aviation

**Part and program.** A "fist-sized" housing for the T25 compressor-inlet temperature sensor, manufactured by GE Aviation for the GE90-94B engine powering the Boeing 777.

**Role.** The housing protects and positions a thermocouple that measures compressor-inlet air temperature. It is a non-rotating, externally mounted engine component.

**Process and material.** Produced by DMLM (laser PBF) using a cobalt-chromium alloy (tepylo2019laser‐basedadditivemanufacturing pages 27-31).

**Consolidation and savings.** The T25 housing was identified as GE's first FAA-certified 3D-printed part for a commercial jet engine. It was planned for retrofit to more than 400 in-service GE90-94B engines (tepylo2019laser‐basedadditivemanufacturing pages 27-31, marcano2019additivemanufacturingfor pages 15-19). Specific mass, cost, or lead-time savings are not published.

**Certification.** FAA certification announced circa 2015. It represents the first FAA-approved AM component flying in a commercial aviation engine (tepylo2019laser‐basedadditivemanufacturing pages 27-31).

**Status.** In service (retrofit).

---

### 3. GE9X Additively Manufactured Component Suite

The GE9X engine powering the Boeing 777X incorporates the largest suite of AM components of any commercial aviation engine. Secondary sources cite approximately 267–304 individually printed parts, belonging to five major part families (subeshan2024metaladditivemanufacturing pages 11-13, wegrzyn2022theuseof pages 6-9):

#### 3a. GE9X Fuel Nozzles
Produced by laser PBF (DMLM) in a cobalt-chrome alloy, following the architecture established by the LEAP nozzle. Specific GE9X nozzle dimensions and per-engine counts are not published in the retrieved sources. The GE9X engine received FAA type certification in 2020.

#### 3b. GE9X TiAl Low-Pressure-Turbine Blades
Manufactured by Avio Aero (a GE Aviation company) using electron-beam powder-bed fusion (EBM) on a fleet of approximately 35 Arcam EBM machines installed in the USA and Europe (sinha2022areviewon pages 14-17). The blades are made from Ti-48Al-2Cr-2Nb (at.%) titanium aluminide alloy. They are approximately 400 mm long and weigh approximately 45–50% less than the nickel-base superalloy blades they replace, reducing centrifugal loads and enabling a lighter disc design (sinha2022areviewon pages 14-17, baudana2018γtitaniumaluminidealloys pages 64-70). The TiAl LPT blade temperature capability is limited to approximately 700 °C (fu2022actualstateoftheartof pages 29-31). The original Arcam development work used an Arcam S12 machine in 2007 (fu2022actualstateoftheartof pages 29-31). HIP is expected to be part of the post-processing, as described for TiAl processing generally (baudana2018γtitaniumaluminidealloys pages 64-70), and the alloy undergoes combined HIP at 1185 °C/1700 bar for the GE48-2-2 composition per aerospace specifications (bunck2023resourceefficientmanufacturingtechnology pages 2-4). The GE9X LPT blades are in serial production.

#### 3c. GE9X Combustion Mixers
Produced by laser PBF (DMLM) in cobalt-chrome. Component-specific dimensions, quantities per engine, and test data are not published (wegrzyn2022theuseof pages 6-9).

#### 3d. GE9X Cyclonic Inducers
Produced by laser PBF in cobalt-chrome; eight units per engine are reported in secondary literature (wegrzyn2022theuseof pages 6-9).

#### 3e. GE9X Heat Exchanger
Produced by laser PBF in cobalt-chrome; one unit per engine is typically reported. Dimensions and mass are not published (wegrzyn2022theuseof pages 6-9).

---

### 4. GE Catalyst Turboprop AM Component Set — GE Aviation / Avio Aero

**Part and program.** The GE Catalyst is a 1,300 shp class turboprop engine for the Beechcraft Denali. Approximately 35% of the engine is 3D-printed, with 855 conventionally manufactured parts consolidated into 12 additively manufactured components (boretti2026metaladditivemanufacturing pages 10-11, bihlman2020amethodologyto pages 42-47). The individual identities of all 12 parts have not been publicly itemized, though they are reported to be mainly structural castings (bihlman2020amethodologyto pages 42-47).

**Savings.** The consolidation produced an approximately 5% engine-weight reduction and approximately 1% improvement in specific fuel consumption. It also eliminated nearly a dozen suppliers from the supply chain (boretti2026metaladditivemanufacturing pages 10-11, bihlman2020amethodologyto pages 42-47).

**Certification.** The Catalyst engine received FAA type certification (reported 2025). The engine competed against the Pratt & Whitney Canada PT6A and was designed as a 1,500 shp class powerplant (bihlman2020amethodologyto pages 42-47).

**Status.** Certified, entering production.

---

### 5. GEnx TiAl Low-Pressure-Turbine Blades (Non-AM Comparator)

The GEnx-1B/-2B engines (Boeing 787, 747-8) entered service in 2012 with TiAl (Ti-48Al-2Nb-2Cr) low-pressure turbine blades, representing the first use of a titanium aluminide alloy in rotating parts of a commercial aircraft engine (grilli2021criticalrawmaterials pages 14-16). These blades are investment-cast, **not** additively manufactured, and are included here only as the technology precursor to the GE9X EBM TiAl blades. They provide approximately 50% weight reduction versus nickel-alloy blades and operate in the 650–750 °C range (grilli2021criticalrawmaterials pages 14-16).

---

### 6. Rolls-Royce Trent XWB-97 Front Bearing Housing

**Part and program.** A large titanium front bearing housing for the Trent XWB-97 engine, demonstrated by Rolls-Royce in partnership with the University of Sheffield and Arcam. The Trent XWB-97 powers the Airbus A350-1000.

**Role.** The front bearing housing is a primary structural element at the front of the engine, supporting the front bearing and integrating 48 compressor-stator aerofoils (marcano2019additivemanufacturingfor pages 15-19).

**Dimensions.** Approximately 1.5 m in diameter and 0.5 m thick (axial depth), making it the largest AM engine component reported at the time of demonstration (tepylo2019laser‐basedadditivemanufacturing pages 31-35, marcano2019additivemanufacturingfor pages 15-19). The incorporated stator aerofoils are approximately 300 mm tall and up to 100 mm wide (tepylo2019laser‐basedadditivemanufacturing pages 31-35).

**Process and material.** Titanium alloy, produced by metal AM (the exact process — EBM, DED, or laser PBF — is not unambiguously established in the retrieved primary evidence). Rolls-Royce partnered with Arcam and the EU FP7 MERLIN project, which investigated laser metal deposition for aero-engine bladed disks and reported approximately 60% material savings and 30% production-time reduction (tepylo2019laser‐basedadditivemanufacturing pages 31-35).

**Status.** Development demonstrator; ground-engine-tested. Serial production flight use on the A350-1000 is not confirmed in the retrieved literature.

---

### 7. PW1500G Compressor Stator Vanes — Pratt & Whitney

**Part and program.** Compressor stator vanes for the PW1500G geared turbofan engine powering the Airbus A220.

**Process and material.** Produced by laser PBF (L-PBF) from sieved Inconel powder, with subsequent thermal treatment, surface finishing, and CNC machining (wegrzyn2022theuseof pages 6-9).

**Savings.** Reported approximately 50% weight reduction and 15-month lead-time reduction compared to conventionally manufactured stators (wegrzyn2022theuseof pages 6-9).

**Certification and status.** Reported as qualified; the PW1500G engine is FAA/EASA-certified. Part-level qualification details and mechanical property allowables have not been publicly released.

---

### 8. MTU Aero Engines Borescope Bosses — PW1100G GTF

**Part and program.** Borescope bosses for the PW1100G-JM geared turbofan engine (Airbus A320neo family), manufactured by MTU Aero Engines using laser PBF (selective laser melting) in a nickel alloy. Borescope bosses are small threaded ports in the engine casing that allow insertion of optical inspection equipment during maintenance.

**Status.** Reported as being in serial production. Exact process parameters, machine model, dimensional data, mass savings, and qualification basis were not available in the retrieved academic literature, though MTU has presented on this work at conferences (the Bamberg et al. 2015 conference paper was not obtainable).

---

### 9. Norsk Titanium / Boeing 787-9 Galley Fittings

**Part and program.** Diagonal fittings in the passenger-floor galley structure of the Boeing 787-9 Dreamliner (li2020recentadvancesin pages 1-4). These are structural airframe parts, not engine components, but are included as the first FAA-approved wire-DED AM structural titanium components for commercial aviation.

**Process and material.** Produced by Norsk Titanium's Rapid Plasma Deposition (RPD) process, a plasma-arc wire-fed directed energy deposition method, on the MERKE IV RPD system. Material is Ti-6Al-4V (li2020recentadvancesin pages 1-4, zhang2019metaladditivemanufacturing pages 1-4).

**Certification.** FAA-approved, with first deliveries reported in 2017, making these the first FAA-certified additively manufactured Ti-6Al-4V structural components (zhang2019metaladditivemanufacturing pages 1-4, yusuf2019reviewtheimpact pages 8-10). Material and component testing demonstrated compliance with FAA requirements and Boeing specifications (li2020recentadvancesin pages 1-4).

**Status.** In production and flying on 787-9 aircraft since 2017.

---

### 10. Liebherr-Aerospace Spoiler-Actuator Valve Block — Airbus A380

**Part and program.** A hydraulic valve block for the spoiler actuator in the Airbus A380 flight control system. This is a flight-control component (not an engine part) but is included as a notable certified L-PBF flight hardware example.

**Process and material.** Laser PBF in titanium alloy (exact grade not specified in retrieved sources) (ahmed2026additivemanufacturingin pages 21-23).

**Savings.** Approximately 35% weight reduction compared to the conventional part (ahmed2026additivemanufacturingin pages 21-23). Internal hydraulic passages are consolidated into a single monolithic block.

**Certification and status.** Reported as certified flight-ready hardware. The exact EASA approval documentation, dimensions, and NDE acceptance criteria are not published.

---

### 11. Siemens SGT-400 Turbine Blades and Burner Components

**Part and program.** Siemens (now Siemens Energy) produced additively manufactured turbine blades for the SGT-400, a 13 MW industrial gas turbine. The blades were fabricated by DMLS (EOS laser PBF equipment) from a nickel-base superalloy powder, in collaboration with Materials Solutions (sinha2022areviewon pages 14-17).

**Testing.** The AM blades were tested under full-load conditions at approximately 1,250 °C and 13,000 rpm (sinha2022areviewon pages 14-17). Internal cooling geometry was improved through AM design freedom.

**Other AM burner parts.** In 2007, Siemens Power Generation acquired an EOS DMLS system and used it to redesign a burner swirler (enabling greater design freedom), to repair burner-tip edges (reducing repair time), and to manufacture a pipe section with a round-to-square cross-section transition (tepylo2019laser‐basedadditivemanufacturing pages 27-31). These are industrial gas turbine components, not aero-engine parts, but represent applicable AM precedent.

**Status.** The SGT-400 blades completed engine validation testing. The burner components were development/production demonstrators.

---

### 12. Airbus A350 Nacelle Hinge Bracket

A topologically optimized nacelle hinge bracket for the Airbus A350 was produced by laser PBF in Ti-6Al-4V. It is reported to be approximately 30% lighter than the conventionally machined bracket, with machining waste reduced from approximately 95% to 5% (yusuf2019reviewtheimpact pages 8-10). This is an airframe structural bracket, not an engine rotating part, but its geometry is publicly available and potentially suitable for CAD reconstruction. Flight certification details are not established in the retrieved sources.

---

## Notes on Data Gaps and Methodology

Several important caveats apply to this catalog:

1. **Dimensions and mass** are rarely published at the individual-part level for certified engine components, as OEMs treat this data as proprietary. The LEAP fuel nozzle tip, for example, is universally cited but has no published absolute dimensions in the open literature.

2. **Fatigue life, tensile allowables, and CT/NDE acceptance criteria** for production AM engine parts are not published in academic papers. The aviation certification framework (FAA Part 33, EASA CS-E) requires these data but does not mandate public release.

3. **Qualification standards** applicable to these parts include NASA-STD-6030 (Additive Manufacturing Requirements for Equipment and Facility Control) and MSFC-SPEC-3717 for NASA programs (levine2024providingarigorous pages 2-4). For commercial aviation, SAE AMS7003 (laser PBF of metals) and AMS7004 (EBM of metals) are the relevant material/process specifications, but their application to specific OEM parts is not publicly documented.

4. **Build orientation** is not published for any of the cataloged parts.

5. **Safran/Arrano engine AM parts** (spinning-combustion injectors) are known from industry announcements and Safran Helicopter Engines development programs, but no specific part-level data were obtainable from the retrieved academic literature. The Arrano engine uses a "spinning combustion technology" developed by Safran Helicopter Engines, but whether specific injector components are AM-produced in the production engine is not confirmed in the retrieved sources.

6. **Honeywell** AM engine parts (e.g., bearing housing demonstrators for ATF3-6 or HTF7000-series engines) are referenced in industry presentations but were not substantiated with part-level data in the retrieved academic corpus.

7. **GKN Aerospace** and **ITP Aero** AM engine-component programs exist (GKN has demonstrated WAAM and laser PBF engine cases; ITP has worked on AM turbine components) but were not documented with specific part names and performance data in the sources retrieved.

8. **Oerlikon** (AM hollow turbine blades/vanes) was mentioned without specific engine attribution (wegrzyn2022theuseof pages 6-9).

For the university lab's desktop LPBF machine, the most geometrically tractable parts for CAD reconstruction from public sources are likely the LEAP-class fuel nozzle tip (many photos and cross-sections published), the T25 sensor housing ("fist-sized," simple geometry), borescope bosses (small cylindrical ports), and the Airbus nacelle hinge bracket (topology-optimized geometry publicly shown). The TiAl LPT blades (~400 mm) and the Trent XWB front bearing housing (1.5 m) far exceed the build volume of the described machine.

References

1. (tepylo2019laser‐basedadditivemanufacturing pages 27-31): Nick Tepylo, Xiao Huang, and Prakash C. Patnaik. Laser‐based additive manufacturing technologies for aerospace applications. Advanced Engineering Materials, Sep 2019. URL: https://doi.org/10.1002/adem.201900617, doi:10.1002/adem.201900617. This article has 255 citations and is from a peer-reviewed journal.

2. (wegrzyn2022theuseof pages 6-9): N Węgrzyn. The use of additive manufacturing for production of commercial airplane power plants components: a review. Unknown journal, 2022.

3. (srinivasan2022recentadvancesin pages 3-4): Dheepa Srinivasan and Kiruthika Ananth. Recent advances in alloy development for metal additive manufacturing in gas turbine/aerospace applications: a review. Journal of the Indian Institute of Science, 102:311-349, Jan 2022. URL: https://doi.org/10.1007/s41745-022-00290-4, doi:10.1007/s41745-022-00290-4. This article has 99 citations.

4. (marcano2019additivemanufacturingfor pages 15-19): CLF Marcano. Additive manufacturing for aerospace applications. Unknown journal, 2019.

5. (subeshan2024metaladditivemanufacturing pages 11-13): Balakrishnan Subeshan, Zaara Ali, and Eylem Asmatulu. Metal additive manufacturing in space and aerospace exploration: current processes, material selection and challenges. Journal of Engineering and Applied Sciences, 11:35, Jan 2024. URL: https://doi.org/10.5455/jeas.2024021104, doi:10.5455/jeas.2024021104. This article has 30 citations.

6. (fu2022actualstateoftheartof pages 29-31): Zongwen Fu and Carolin Körner. Actual state-of-the-art of electron beam powder bed fusion. European Journal of Materials, 2:54-116, Apr 2022. URL: https://doi.org/10.1080/26889277.2022.2040342, doi:10.1080/26889277.2022.2040342. This article has 186 citations.

7. (sinha2022areviewon pages 14-17): Ayush Sinha, Biswajit Swain, Asit Behera, Priyabrata Mallick, Saswat Kumar Samal, H. M. Vishwanatha, and Ajit Behera. A review on the processing of aero-turbine blade using 3d print techniques. Journal of Manufacturing and Materials Processing, 6:16, Jan 2022. URL: https://doi.org/10.3390/jmmp6010016, doi:10.3390/jmmp6010016. This article has 142 citations.

8. (baudana2018γtitaniumaluminidealloys pages 64-70): G Baudana. Γ-titanium aluminide alloys for aircraft and automotive engine components applications processed by electron beam melting. Unknown journal, 2018.

9. (boretti2026metaladditivemanufacturing pages 10-11): Alberto Boretti. Metal additive manufacturing for unmanned aerial vehicle propulsion: a narrative review of recent advances in gas turbine systems. Frontiers in Materials, Aug 2026. URL: https://doi.org/10.3389/fmats.2026.1910551, doi:10.3389/fmats.2026.1910551. This article has 1 citations.

10. (bihlman2020amethodologyto pages 42-47): William Bihlman. A methodology to predict the impact of additive manufacturing on the aerospace supply chain. ArXiv, Apr 2020. URL: https://doi.org/10.25394/pgs.12168255.v1, doi:10.25394/pgs.12168255.v1. This article has 3 citations.

11. (grilli2021criticalrawmaterials pages 14-16): Maria Luisa Grilli, Daniele Valerini, Anca Elena Slobozeanu, Bogdan O. Postolnyi, Sebastian Balos, Antonella Rizzo, and Radu Robert Piticescu. Critical raw materials saving by protective coatings under extreme conditions: a review of last trends in alloys and coatings for aerospace engine applications. Materials, 14:1656, Mar 2021. URL: https://doi.org/10.3390/ma14071656, doi:10.3390/ma14071656. This article has 129 citations.

12. (tepylo2019laser‐basedadditivemanufacturing pages 31-35): Nick Tepylo, Xiao Huang, and Prakash C. Patnaik. Laser‐based additive manufacturing technologies for aerospace applications. Advanced Engineering Materials, Sep 2019. URL: https://doi.org/10.1002/adem.201900617, doi:10.1002/adem.201900617. This article has 255 citations and is from a peer-reviewed journal.

13. (li2020recentadvancesin pages 1-4): Dongjian(Don) Li and Vasisht Venkatesh. Recent advances in titanium technology in the united states. MATEC Web of Conferences, 321:01007, Jan 2020. URL: https://doi.org/10.1051/matecconf/202032101007, doi:10.1051/matecconf/202032101007. This article has 1 citations.

14. (zhang2019metaladditivemanufacturing pages 1-4): Xi Zhang and Enquan Liang. Metal additive manufacturing in aircraft: current application, opportunities and challenges. IOP Conference Series: Materials Science and Engineering, 493:012032, Mar 2019. URL: https://doi.org/10.1088/1757-899x/493/1/012032, doi:10.1088/1757-899x/493/1/012032. This article has 64 citations.

15. (yusuf2019reviewtheimpact pages 8-10): Shahir Mohd Yusuf, Samuel Cutler, and Nong Gao. Review: the impact of metal additive manufacturing on the aerospace industry. Metals, 9:1286, Nov 2019. URL: https://doi.org/10.3390/met9121286, doi:10.3390/met9121286. This article has 450 citations.

16. (ahmed2026additivemanufacturingin pages 21-23): Juraij Ahmed. Additive manufacturing in rocket propulsion systems: a literature review. The Aeronautical Journal, pages 1-30, Sep 2026. URL: https://doi.org/10.1017/aer.2026.10229, doi:10.1017/aer.2026.10229. This article has 1 citations.

17. (ribeiro2022thermoelasticmodellingof pages 11-15): M dos Santos Ribeiro. Thermoelastic modelling of additive manufacturing by selective laser melting. Unknown journal, 2022.

18. (bunck2023resourceefficientmanufacturingtechnology pages 2-4): Matthias Bünck, Roland Salber, and Todor Stoyanov. Resource-efficient manufacturing technology for titanium aluminide aerospace components. Transactions of the Indian National Academy of Engineering, 9:141-154, Nov 2023. URL: https://doi.org/10.1007/s41403-023-00436-5, doi:10.1007/s41403-023-00436-5. This article has 11 citations.

19. (levine2024providingarigorous pages 2-4): Lyle Levine, Brandon Lane, Edward Glaessgen, and Michael Gorelik. Providing a rigorous benchmark measurement foundation for modeling-informed qualification and certification of metal additive manufactured components. JOM, 76:1897-1904, Feb 2024. URL: https://doi.org/10.1007/s11837-024-06388-7, doi:10.1007/s11837-024-06388-7. This article has 11 citations and is from a peer-reviewed journal.
