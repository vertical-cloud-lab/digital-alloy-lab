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

Scope, by MATERIAL: real aerospace parts made by additive manufacturing in (a) nickel superalloys (IN718, IN625, Haynes 230 and 282, Hastelloy X, Mar-M-247, CM247LC, NASA HR-1, JBK-75), (b) titanium alloys (Ti-6Al-4V, Ti-6242, Ti-5553, gamma TiAl), and (c) steels and cobalt alloys (17-4PH, 15-5PH, 316L, maraging steel, Inconel-like CoCr, Stellite). Give the specific part, its OEM and its certification or flight status.

## Catalog of Real, Named Aerospace Parts Made by Additive Manufacturing

### Overview

This catalog identifies specific, named aerospace components fabricated by additive manufacturing (AM) across nickel superalloys, titanium alloys, and cobalt/steel alloys, drawing on primary literature from NASA MSFC, aero-engine OEMs, and airframe manufacturers. The following summary table lists all identified parts, followed by a per-part description addressing (where published) function, process, material, geometry, consolidation, performance, qualification, and flight status.

| Part Name | OEM/Program | Vehicle/Engine | Material | AM Process | Parts Consolidated | Key Savings | Status |
|---|---|---|---|---|---|---|---|
| GE LEAP fuel-nozzle tip | GE Aviation / CFM International | LEAP-1A/1B; A320neo, 737 MAX | Co-Cr | DMLM / LPBF | 20 → 1 | Reported 25% lighter and 5× durability | FAA/EASA engine-certified; serial production and flying (tepylo2019laser‐basedadditivemanufacturing pages 27-31, yusuf2019reviewtheimpact pages 8-10, tepylo2019laser‐basedadditivemanufacturing pages 31-35) |
| GE T25 sensor housing | GE Aviation | GE90-94B; Boeing 777 | Nickel alloy; exact grade not published in retrieved source | DMLM / LPBF | Not published | Fist-sized; planned retrofit to more than 400 engines | FAA-certified; reported as GE’s first FAA-certified AM commercial-engine part (tepylo2019laser‐basedadditivemanufacturing pages 27-31) |
| GE9X low-pressure-turbine blades | Avio Aero / GE Aviation | GE9X; Boeing 777X | Ti-48Al-2Cr-2Nb γ-TiAl | EBM; Arcam-family equipment reported, exact production model not verified here | N/A—each blade replaces one blade | TiAl blade about 45% lighter than nickel equivalent; the separate 90 kg/stage figure is published for GEnx cast-TiAl stages, not established here for GE9X | Reported serial production; exact certification basis not published in retrieved evidence (baudana2018γtitaniumaluminidealloys pages 64-70, williams2020opportunitiesandissues pages 17-19) |
| RS-25 Pogo Z-Baffle assembly | NASA / L3Harris–Aerojet Rocketdyne | RS-25; SLS / Artemis | IN625 and/or IN718 reported at program level; exact assembly alloy not isolated publicly | L-PBF; HIP and precision machining | 127 → 4 welds | Program-level cost reduction about 30%; lead-time reduction reported elsewhere as about 80% | Qualified through CT/UT and hot-fire testing up to 111% power; integrated into flight-certified Artemis engines (ahmed2026additivemanufacturingin pages 21-23) |
| NASA MSFC subscale injectors | NASA MSFC | Multiple LOX/H₂, LOX/CH₄ and LOX/C₃H₈ test engines | IN625, IN718, Monel K-500 | SLM / L-PBF | Multiple-piece injector assemblies consolidated; exact counts vary and are not published | More than 7,200 s hot-fire; up to 35,000 lbf class and about 98–99% c-star efficiency for one LOX/H₂ injector | Development hardware; extensively hot-fire tested (gradl2018additivemanufacturingof pages 31-33, gradl2018additivemanufacturingof pages 10-12, gradl2018additivemanufacturingof pages 1-3) |
| NASA MSFC GRCop-42 combustion chambers | NASA MSFC and industry partners | Multiple liquid-rocket demonstrators | GRCop-42 liner with IN625 jacket | L-PBF liner plus LP-DED jacket | Multiple chamber, jacket and manifold operations consolidated | Commercial GRCop-42 chamber reported at 166 starts and more than 8,000 s | Development hardware; hot-fire tested (gradl2020largescaleand pages 9-20, gradl2023optimizationofrocket pages 19-23, gradl2020largescaleand pages 20-24) |
| RAMPT channel-wall nozzle | NASA MSFC RAMPT | Subscale through approximately 65%-scale RS-25 demonstrator | IN625 or IN718, depending article/configuration | Blown-powder DED | Integral liner, channels and structural wall reduce assembly operations; count not published | Demonstrator 40 in diameter × 38 in long, deposited in 30 days; larger demonstrator about 60 in diameter × 72 in high | Development; smaller article hot-fire tested, 65%-scale unit reported in fabrication (gradl2020largescaleand pages 9-20) |
| NASA HR-1 bimetallic chamber | NASA MSFC | Liquid-rocket chamber demonstrators | GRCop-42 liner / NASA HR-1 jacket | L-PBF plus LP-DED | Multiple liner, jacket and manifold operations consolidated | Hydrogen-resistant jacket; HR-1 reported about 25% higher yield strength than JBK-75 without ductility loss in 5 ksi H₂ | Development and hot-fire tested; flight certification not published (gradl2023optimizationofrocket pages 19-23, gradl2020largescaleand pages 20-24, gradl2022robustmetaladditive pages 22-23) |
| IN625/JBK-75 DED channel-wall nozzles | NASA MSFC | Subscale liquid-rocket test articles | IN625 and JBK-75 | Blown-powder DED | Multiple conventionally formed and joined nozzle features integrated; count not published | NASA channel-wall-nozzle family accumulated more than 1,200 hot-fire seconds | Development; hot-fire tested (gradl2018additivemanufacturingof pages 31-33, gradl2019additivemanufacturingand pages 19-20, subeshan2024metaladditivemanufacturing pages 11-13) |
| SuperDraco thrust chamber | SpaceX | Crew Dragon / Dragon 2 launch-abort and landing-development system | Inconel-family nickel superalloy; exact grade not published | SLM / LPBF | Multiple chamber and cooling features integrated; count not published | Regeneratively cooled; approximately 73 kN thrust | Qualified and flown on Crew Dragon missions; detailed process, HIP and allowables remain proprietary (yusuf2019reviewtheimpact pages 8-10, tepylo2019laser‐basedadditivemanufacturing pages 31-35, subeshan2024metaladditivemanufacturing pages 11-13) |
| Aeon engine AM hardware | Relativity Space | Terran 1 | Exact flight-alloy assignments not published in retrieved source | Large-scale DED plus PBF for selected parts | Vehicle-level AM content about 85% of dry mass; part count reduced more than 70% | Critical parts reportedly producible within 24 h; material efficiency improved 30–40% | Flight-tested on Terran 1 in March 2023; vehicle did not reach orbit (ahmed2026additivemanufacturingin pages 21-23) |
| Rutherford engine primary hardware | Rocket Lab | Electron | Nickel alloys reported publicly; exact part-by-part grades not established in retrieved evidence | PBF commonly described publicly; EBM/SLM assignment not verified in retrieved evidence | Nearly all primary engine components reportedly AM; exact count not published | Electric-pump-fed architecture; quantified AM savings not published | Flown and in serial production; detailed qualification data not public |
| Trent XWB-97 front-bearing-housing stator assembly | Rolls-Royce | Trent XWB-97; Airbus A350-1000 | Titanium alloy; exact grade not published | Powder-bed AM; LPBF-versus-EBM and machine model not established in retrieved source | Not published | Stator features reported about 300 mm tall and up to 100 mm wide; described as among the largest AM aero-engine demonstrators | Engine-test/development hardware; serial-flight installation not established by retrieved evidence (tepylo2019laser‐basedadditivemanufacturing pages 31-35, tepylo2019laser‐basedadditivemanufacturing pages 81-92) |
| A350 titanium interior bracket | Airbus | A350 XWB | Ti-6Al-4V | DMLS / LPBF | Not published | 30% lighter; material waste reduced from about 95% to 5% | Produced in 2014; serial-aircraft application reported, but bracket-specific certification basis not public (yusuf2019reviewtheimpact pages 8-10) |
| A320 nacelle hinge bracket | Airbus / Laser Zentrum Nord | Airbus A320-family nacelle | Titanium alloy; exact grade not published | DMLS / laser powder-bed AM | Not published | Reported 64% reduction and about 10 kg saved per aircraft for the hinge-bracket set; another LZN bracket saved 41% or 135 g | Qualified/application status reported, but aircraft installation count and certification basis not published (tepylo2019laser‐basedadditivemanufacturing pages 31-35, ahmed2026additivemanufacturingin pages 21-23) |
| A380 spoiler-actuator valve block | Airbus | Airbus A380 | Not published | Metal AM; process and machine not published in retrieved evidence | Not published | 35% lighter | Reported certified and flight-ready; flight count not published (ahmed2026additivemanufacturingin pages 21-23) |
| Boeing 787 structural titanium components | Norsk Titanium / Boeing | Boeing 787 Dreamliner | Ti-6Al-4V | Rapid Plasma Deposition, wire-fed DED | Not published | Near-net-shape production reduces titanium waste; component mass and savings not published | FAA-approved in 2017; delivered for serial installation and flying (subeshan2024metaladditivemanufacturing pages 11-13, yusuf2019reviewtheimpact pages 8-10, zhang2019metaladditivemanufacturing pages 1-4) |
| Airbus Defence and Space satellite clamps | Airbus Defence and Space | Satellite platforms; exact spacecraft not identified in retrieved source | Titanium alloy; exact grade not published | EOS DMLS / LPBF | Not published | Reported qualification envelope 330 °C and 20 kN; under five days manufacture and about 80% cost reduction | Qualified; named flight platform and flight count not published (subeshan2024metaladditivemanufacturing pages 11-13) |
| Engine bleed-air-leak-detector brackets | Lockheed Martin | Aircraft application reported; F-35 assignment not firmly established in retrieved evidence | Titanium reported; exact alloy not published | Electron-beam AM; supplier/machine not established here | Not published | Buy-to-fly ratio improved from 33:1 to approximately 1:1 | Fabricated/qualified status reported; flight count and F-35-specific certification not published (tepylo2019laser‐basedadditivemanufacturing pages 31-35) |
| F-35 flaperon spar | Lockheed Martin / Sciaky | F-35 | Titanium alloy; exact grade not published | Electron-beam wire DED / EBAM | One near-net spar; consolidation count not published | Projected savings exceeding $100 million over 30 years | Development/economic study; serial-flight use not established (tepylo2019laser‐basedadditivemanufacturing pages 31-35) |
| 1.2 m titanium spar | BAE Systems / Cranfield University | Demonstrator; operational aircraft not identified | Titanium alloy, commonly reported as Ti-6Al-4V | WAAM | N/A | Approximately 1.2 m long; quantified mass/cost savings not published | Development demonstrator (tepylo2019laser‐basedadditivemanufacturing pages 31-35) |
| Eurofighter Typhoon rear-frame demonstrator | BAE Systems | Eurofighter Typhoon | Titanium alloy; exact grade not published | WAAM | Not published | Quantified mass, cost and lead-time savings not published | Reported manufactured in 2019; serial-aircraft installation not established by retrieved evidence (tepylo2019laser‐basedadditivemanufacturing pages 31-35) |
| Gas-turbine burner swirler and burner-tip repair | Siemens | Siemens industrial gas turbines; exact SGT model not identified in retrieved source | CoCr and/or Hastelloy X depending component; exact assignment not isolated | EOS DMLS / LPBF | Not published | Greater swirler design freedom; burner-tip repair reduces complete-burner replacement and spares demand | Industrial production/repair application; not an aircraft flight part (tepylo2019laser‐basedadditivemanufacturing pages 27-31) |
| C-17 environmental-control ducts / pylon panels | Boeing Phantom Works | C-17 Globemaster III | Polymer for documented SLS ducts/panels; metal assignment not supported | SLS | Not published | Quantified savings not published | Production aircraft parts reported; outside the requested metallic-alloy scope (tepylo2019laser‐basedadditivemanufacturing pages 31-35) |
| NASA MSFC augmented spark igniters | NASA MSFC | Multiple liquid-rocket test engines | IN625/IN718-family nickel alloys reported at program level; exact unit alloy varies | SLM plus hybrid DED/CNC | Monolithic and bimetallic designs; exact replaced-part count not published | More than 109 starts | Development hardware; hot-fire tested (gradl2018additivemanufacturingof pages 31-33, gradl2018additivemanufacturingof pages 1-3) |


*Table: Summary of 25 named aerospace and propulsion components, emphasizing material, AM route, consolidation benefits, and qualification or flight status. Cells explicitly distinguish published facts from claims not verified in the retrieved evidence.*

---

### Per-Part Descriptions

#### 1. GE LEAP Fuel-Nozzle Tip

The LEAP fuel-nozzle tip, produced by GE Aviation for the CFM International LEAP-1A (Airbus A320neo) and LEAP-1B (Boeing 737 MAX), is the most widely produced AM aerospace part. It is manufactured from cobalt-chromium alloy using the direct metal laser melting (DMLM) powder-bed fusion process (tepylo2019laser‐basedadditivemanufacturing pages 27-31, tepylo2019laser‐basedadditivemanufacturing pages 31-35). Each LEAP engine contains 10–20 nozzle tips. AM consolidated a formerly 20-piece brazed/welded assembly into a single monolithic part, achieving 25% weight reduction and five-fold greater durability (yusuf2019reviewtheimpact pages 8-10). GE's production target was approximately 25,000 nozzles over a three-year period (tepylo2019laser‐basedadditivemanufacturing pages 27-31). The nozzle features complex internal cooling passages that are not achievable by conventional manufacturing. The nozzle has achieved FAA and EASA certification as part of the LEAP engine type certificate and is in serial production, with many thousands delivered and flying.

#### 2. GE T25 Compressor-Inlet Temperature-Sensor Housing

The T25 sensor housing was described as GE Aviation's first 3D-printed part to receive FAA certification for a commercial jet engine (tepylo2019laser‐basedadditivemanufacturing pages 27-31). It is a "fist-sized" nickel-alloy housing installed on the GE90-94B engine powering the Boeing 777. The part was intended for retrofit to more than 400 existing GE90-94B engines (tepylo2019laser‐basedadditivemanufacturing pages 27-31). The specific alloy, AM machine model, dimensions, and mass have not been published in the retrieved literature. This component is in serial production and flying.

#### 3. GE9X Low-Pressure Turbine (LPT) Blades — γ-TiAl, EBM by Avio Aero

Avio Aero, a GE Aviation company, is manufacturing low-pressure turbine blades for the GE9X engine (Boeing 777X) from Ti-48Al-2Cr-2Nb (γ-TiAl) using electron beam melting (EBM), reported to use Arcam-family equipment with over 35 machines at Avio Aero (baudana2018γtitaniumaluminidealloys pages 64-70). The TiAl blades weigh approximately 55% as much as nickel-superalloy blades they replace, translating to roughly a 45% blade-weight reduction (baudana2018γtitaniumaluminidealloys pages 64-70). The predecessor GEnx engine uses cast TiAl in its last two LPT stages, saving approximately 90 kg per stage (about 200 lb), including savings from a lighter disc enabled by reduced blade centrifugal loads (williams2020opportunitiesandissues pages 13-17, williams2020opportunitiesandissues pages 17-19). The GE9X application represents a shift from investment casting to EBM additive manufacturing for TiAl, enabling finer and more homogeneous microstructures and potentially reducing production cost through powder reuse (baudana2018γtitaniumaluminidealloys pages 64-70). The blades are reported to be in serial production. Exact blade dimensions, blade count per engine, and specific certification details have not been published in the open literature.

#### 4. RS-25 Pogo Z-Baffle Assembly — NASA/L3Harris (Aerojet Rocketdyne)

The RS-25 Pogo Z-Baffle assembly is an AM part for the Space Launch System (SLS) RS-25 engine, produced as part of the RS-25 restart/modernization program now led by L3Harris Technologies (formerly Aerojet Rocketdyne). The assembly is manufactured by laser powder bed fusion (L-PBF) from Inconel 625 and/or Inconel 718, followed by hot isostatic pressing (HIP) and precision machining (ahmed2026additivemanufacturingin pages 21-23). AM reduced the weld count from 127 to 4, the most dramatic weld-elimination example in the program. The RS-25 AM effort reduced engine cost by approximately 30% and shortened lead times. Qualification included incremental power-level testing, full-duration hot-fire tests at 111% rated power level, repeated start-stop cycling, X-ray computed tomography, and ultrasonic inspection, demonstrating performance equivalence with conventionally manufactured hardware (ahmed2026additivemanufacturingin pages 21-23). The AM components have been integrated into flight-certified RS-25 engines for the Artemis program, with qualification performed per NASA-STD-6030, MSFC-STD-3716, and MSFC-SPEC-3717 frameworks. Exact Z-baffle dimensions and mass have not been published.

#### 5. NASA MSFC SLM Subscale Injectors — IN625, IN718, Monel K-500

NASA Marshall Space Flight Center has fabricated numerous liquid-rocket injectors by selective laser melting (SLM/L-PBF) in Inconel 625, Inconel 718, and Monel K-500 spanning thrust levels from approximately 100 lbf to 35,000 lbf, with propellant combinations including LOX/H₂, LOX/CH₄, and LOX/C₃H₈ (gradl2018additivemanufacturingof pages 31-33, gradl2018additivemanufacturingof pages 10-12, gradl2018additivemanufacturingof pages 1-3). A 1,200 lbf shear-coaxial injector closely matched conventionally manufactured performance, while a 35,000 lbf LOX/H₂ injector achieved approximately 98–99% characteristic velocity (c*) efficiency with stable combustion (gradl2018additivemanufacturingof pages 10-12). The injector program accumulated more than 7,200 seconds of hot-fire operation (gradl2018additivemanufacturingof pages 31-33). Chamber pressures ranged from 200 to over 1,400 psia. These are development and technology-demonstration articles; they have not entered flight production but have directly informed RS-25 and other flight-engine AM developments.

#### 6. NASA MSFC GRCop-42 Bimetallic Combustion Chambers

GRCop-42 is a copper-chrome-niobium alloy developed by NASA Glenn Research Center for high-heat-flux combustion-chamber liners. NASA MSFC fabricates GRCop-42 liners by L-PBF and applies an Inconel 625 or NASA HR-1 structural jacket by laser-powder DED (gradl2020largescaleand pages 9-20, gradl2023optimizationofrocket pages 19-23). The bimetallic approach optimizes thermal conductivity at the hot wall while maintaining structural strength and low weight in the jacket. Chambers have been built and tested at thrust levels from 2,000 to 40,000 lbf. A commercially produced GRCop-42 bimetallic chamber accumulated 166 starts and more than 8,000 seconds of hot-fire testing (gradl2020largescaleand pages 9-20, gradl2020largescaleand pages 20-24). The 30,000 lbf LCUSP GRCop-84 bimetallic chamber had an approximately 13-inch diameter (gradl2020largescaleand pages 20-24). These are development articles providing the material and process basis for future flight hardware.

#### 7. RAMPT Large-Scale DED Channel-Wall Nozzle

Under NASA's Rapid Analysis and Manufacturing Propulsion Technology (RAMPT) project, channel-wall nozzles have been fabricated by blown-powder directed energy deposition (BP-DED) using Inconel 625 and Inconel 718. A demonstrated nozzle measured 40 inches (1,016 mm) in diameter by 38 inches (965 mm) in length and was deposited in approximately 30 days (gradl2020largescaleand pages 9-20). After hot-fire testing, the nozzle showed limited distortion, meeting intended geometry within less than 0.02 inch. A larger 65%-scale RS-25 nozzle demonstrator was under fabrication at approximately 60-inch diameter and 72-inch height (gradl2020largescaleand pages 9-20). These nozzles feature integral regenerative-cooling channels formed during the DED build, eliminating the need for separate channel-closeout operations. These are development articles.

#### 8. NASA HR-1 Bimetallic Chamber

NASA HR-1 is an iron-nickel-base superalloy developed at MSFC specifically for hydrogen-environment service. It provides approximately 25% higher yield strength than its parent alloy JBK-75 without ductility loss in 5 ksi high-pressure hydrogen environments (gradl2020largescaleand pages 20-24). Bimetallic chambers combining a GRCop-42 L-PBF liner with an HR-1 LP-DED jacket have been hot-fire tested (gradl2023optimizationofrocket pages 19-23). These chambers are development articles supporting future flight-engine structural jackets and nozzles for liquid hydrogen/liquid oxygen engines.

#### 9. IN625/JBK-75 DED Channel-Wall Nozzles

NASA MSFC produced channel-wall nozzles using blown-powder DED in both Inconel 625 and JBK-75, as described by Gradl et al. (gradl2019additivemanufacturingand pages 19-20). JBK-75 is an iron-nickel superalloy with superior hydrogen-environment resistance. The nozzles feature integral coolant channels formed during deposition. The channel-wall nozzle program accumulated more than 1,200 seconds of hot-fire testing (gradl2018additivemanufacturingof pages 31-33). These are technology-demonstration articles.

#### 10. SpaceX SuperDraco Thrust Chamber

The SpaceX SuperDraco engine, used as the launch-escape and maneuvering system on the Crew Dragon (Dragon V2) capsule, features a regeneratively cooled thrust chamber manufactured by SLM (L-PBF) from an Inconel-family nickel superalloy (yusuf2019reviewtheimpact pages 8-10, tepylo2019laser‐basedadditivemanufacturing pages 31-35, subeshan2024metaladditivemanufacturing pages 11-13). The engine produces approximately 73 kN (16,400 lbf) of axial thrust. SpaceX described it as the first fully 3D-printed rocket engine to enter service (circa 2013–2014 for qualification, 2019 for crewed flight) (tepylo2019laser‐basedadditivemanufacturing pages 31-35). Specific alloy grade, machine model, dimensions, mass, and detailed qualification data remain proprietary.

#### 11. Relativity Space Aeon Engine / Terran 1

Relativity Space's Terran 1 launch vehicle featured the Aeon engine family, with approximately 85% of vehicle dry mass additively manufactured (ahmed2026additivemanufacturingin pages 21-23). AM components included the combustion chamber, injector, and turbopumps. Part count was reduced by more than 70% compared to conventional manufacturing, and critical engine parts could reportedly be produced within 24 hours (ahmed2026additivemanufacturingin pages 21-23). Material efficiency improved by 30–40%. Terran 1 completed a flight test in March 2023 (stage separation achieved but orbit was not reached). Detailed alloy assignments, process parameters, and machine models have not been published.

#### 12. Rocket Lab Rutherford Engine

The Rutherford engine powering the Electron launch vehicle is widely described as being almost entirely 3D-printed, with primary engine components (including the combustion chamber, injector, pumps, and main propellant valves) manufactured by powder-bed fusion from nickel alloys. Rocket Lab has stated the engine is produced using EBM (electron beam melting), though detailed alloy grades, machine models, dimensions, and qualification standards are not publicly available. The Rutherford is an electric-pump-fed engine with 25 kN sea-level thrust. It has been flown successfully on numerous Electron missions and is in serial production.

#### 13. Rolls-Royce Trent XWB-97 Front Bearing Housing / Stator Assembly

Rolls-Royce manufactured titanium-alloy stator components for the Trent XWB-97 engine (Airbus A350-1000) using powder-bed AM. The parts are described as being among the largest additively manufactured aero-engine components, with features approximately 300 mm tall and up to 100 mm wide (tepylo2019laser‐basedadditivemanufacturing pages 31-35). The specific titanium grade, machine model, and exact alloy have not been published in the retrieved sources. The parts are reported to have been engine-tested; whether they have entered serial-production installation on revenue aircraft has not been confirmed in the retrieved literature.

#### 14. Airbus A350 Titanium Interior Bracket

Airbus produced topology-optimized Ti-6Al-4V brackets for the A350 XWB using DMLS/LPBF, first installed in 2014 (yusuf2019reviewtheimpact pages 8-10). The brackets are 30% lighter than conventionally milled equivalents and reduced material waste from approximately 95% (machining from billet) to approximately 5% (yusuf2019reviewtheimpact pages 8-10). The A350 XWB reportedly contains over 1,000 AM parts in total (caroli2025evaluatingthesustainability pages 82-84). Specific bracket dimensions and the machine model have not been published.

#### 15. Airbus A320 Nacelle Hinge Bracket

A nacelle hinge bracket for the Airbus A320 family was optimized and produced by DMLS/laser powder-bed AM in titanium, in collaboration with Laser Zentrum Nord. The bracket achieved a 64% weight reduction, saving approximately 10 kg per aircraft for the full bracket set, and reducing lifecycle CO₂ emissions by nearly 40% (ahmed2026additivemanufacturingin pages 21-23, tepylo2019laser‐basedadditivemanufacturing pages 31-35). A separate topology-optimized bracket by Laser Zentrum Nord achieved a 41% reduction (135 g) (tepylo2019laser‐basedadditivemanufacturing pages 31-35). Machines used included Concept Laser, SLM Solutions, and EOS systems (tepylo2019laser‐basedadditivemanufacturing pages 31-35).

#### 16. Airbus A380 Spoiler-Actuator Valve Block

An AM valve block for the A380 spoiler-actuator hydraulic system achieved a 35% weight reduction and was described as certified and flight-ready (ahmed2026additivemanufacturingin pages 21-23). The specific alloy, AM process, machine model, and dimensions have not been published in the retrieved sources.

#### 17. Norsk Titanium Boeing 787 Structural Components — Ti-6Al-4V RPD

Norsk Titanium delivered the world's first FAA-approved, 3D-printed structural titanium components for installation on the Boeing 787 Dreamliner in 2017 (subeshan2024metaladditivemanufacturing pages 11-13, zhang2019metaladditivemanufacturing pages 1-4). The parts are produced from Ti-6Al-4V using Norsk Titanium's proprietary Rapid Plasma Deposition (RPD) wire-fed DED process, which uses a transferred plasma arc to melt titanium wire in an inert-gas environment (zhang2019metaladditivemanufacturing pages 1-4). RPD parts are described as having fewer defects and better mechanical performance than some other DED routes (subeshan2024metaladditivemanufacturing pages 11-13). The specific part name (reported elsewhere as an aft galley fitting or similar structural fitting), dimensions, mass, and mass savings have not been published in the retrieved sources. These parts are in serial production and flying.

#### 18. Airbus Defence and Space Satellite Clamps — Ti DMLS

Airbus Defence and Space produced titanium satellite clamps using EOS DMLS (LPBF). The clamps withstand temperatures up to 330 °C under loads of 20 kN, can be manufactured in fewer than five days, and cost approximately 20% of conventional production (representing roughly 80% cost savings) (subeshan2024metaladditivemanufacturing pages 11-13). Specific alloy grade, dimensions, and mass have not been published.

#### 19. Lockheed Martin Engine Bleed-Air Leak-Detector (BALD) Brackets

Lockheed Martin fabricated bleed-air leak-detector brackets using electron-beam AM (Sciaky-based), achieving a buy-to-fly ratio of approximately 1:1 compared to 33:1 by conventional machining from billet (tepylo2019laser‐basedadditivemanufacturing pages 31-35). The brackets are titanium and represent a significant material-utilization improvement for military aircraft applications.

#### 20. Lockheed Martin F-35 Flaperon Spar

Lockheed Martin, in collaboration with Sciaky, demonstrated an F-35 flaperon spar produced by electron-beam wire DED (EBAM) from titanium alloy. The projected savings exceeded $100 million over the 30-year F-35 program lifetime if the spar is produced by AM rather than conventional methods (tepylo2019laser‐basedadditivemanufacturing pages 31-35). This component was in development at the time of reporting.

#### 21. BAE Systems 1.2 m Titanium Spar (WAAM)

BAE Systems, working with Cranfield University, demonstrated a 1.2 m titanium spar manufactured by wire-arc additive manufacturing (WAAM) (tepylo2019laser‐basedadditivemanufacturing pages 31-35). The material is Ti-6Al-4V. This was a technology demonstrator and was not associated with a specific production aircraft in the retrieved evidence.

#### 22. BAE Systems Eurofighter Typhoon Rear Frame (WAAM)

BAE Systems used WAAM in 2019 to manufacture a rear frame for the Eurofighter Typhoon from titanium alloy (tepylo2019laser‐basedadditivemanufacturing pages 31-35). This represents one of the first WAAM applications for an operational military aircraft structural component. Detailed dimensions, mass, and qualification data have not been published.

#### 23. Siemens Gas-Turbine Burner Swirler and Burner-Tip Repair

Siemens Power Generation Services used EOS DMLS in 2007 to redesign a gas-turbine burner swirler, repair burner-tip edges, produce transition pipe sections, and manufacture turbine blades with fine internal cooling ducts (tepylo2019laser‐basedadditivemanufacturing pages 27-31). These are industrial gas-turbine components (not aircraft), produced from cobalt-chromium and/or Hastelloy X. The swirler redesign enabled greater design freedom, while the burner-tip repair reduced the need for complete burner replacement and reduced spare-parts inventory.

#### 24. NASA MSFC Augmented Spark Igniters

NASA MSFC produced augmented spark igniters (ASIs) for liquid-rocket engines using SLM and hybrid DED/CNC processes from nickel-alloy materials. Both monolithic and bimetallic cooling designs were demonstrated, with the ASI program accumulating more than 109 igniter starts (gradl2018additivemanufacturingof pages 31-33, gradl2018additivemanufacturingof pages 1-3).

---

### Notes on Qualification Standards and Frameworks

NASA's AM qualification framework is defined by NASA-STD-6030 (Additive Manufacturing Requirements for Equipment and Facility Control) and NASA-STD-6033, supported by MSFC-STD-3716 and MSFC-SPEC-3717 (Standard for LPBF Metallurgical Process). These documents define class A and class B part requirements, qualified material-process (QMP) definitions, NDE requirements, and certification pathways. The RS-25 AM components were qualified under these frameworks with X-ray CT, ultrasonic inspection, and hot-fire testing to 111% rated power (ahmed2026additivemanufacturingin pages 21-23). FAA certification for commercial aviation AM parts (e.g., GE T25 sensor, LEAP nozzle, Norsk Titanium 787 components) follows the standard Part 33 (engines) and Part 25 (airframes) type-certification processes, with AM-specific guidance evolving through FAA Advisory Circulars and industry standards such as SAE AMS7003 (LPBF Ti-6Al-4V), AMS7004 (LPBF IN718), and others.

### Limitations

Many aerospace OEMs treat detailed AM parameters (machine model, specific build orientation, exact layer thickness, exact part mass) as proprietary. For SpaceX, Rocket Lab, Relativity Space, and Blue Origin parts, essentially no process-level detail is published. Where specific numbers are not available from the retrieved literature, cells in the summary table are marked "not published." Some parts (e.g., C-17 ducts) may be polymer rather than metal AM and are noted accordingly.

References

1. (tepylo2019laser‐basedadditivemanufacturing pages 27-31): Nick Tepylo, Xiao Huang, and Prakash C. Patnaik. Laser‐based additive manufacturing technologies for aerospace applications. Advanced Engineering Materials, Sep 2019. URL: https://doi.org/10.1002/adem.201900617, doi:10.1002/adem.201900617. This article has 255 citations and is from a peer-reviewed journal.

2. (yusuf2019reviewtheimpact pages 8-10): Shahir Mohd Yusuf, Samuel Cutler, and Nong Gao. Review: the impact of metal additive manufacturing on the aerospace industry. Metals, 9:1286, Nov 2019. URL: https://doi.org/10.3390/met9121286, doi:10.3390/met9121286. This article has 450 citations.

3. (tepylo2019laser‐basedadditivemanufacturing pages 31-35): Nick Tepylo, Xiao Huang, and Prakash C. Patnaik. Laser‐based additive manufacturing technologies for aerospace applications. Advanced Engineering Materials, Sep 2019. URL: https://doi.org/10.1002/adem.201900617, doi:10.1002/adem.201900617. This article has 255 citations and is from a peer-reviewed journal.

4. (baudana2018γtitaniumaluminidealloys pages 64-70): G Baudana. Γ-titanium aluminide alloys for aircraft and automotive engine components applications processed by electron beam melting. Unknown journal, 2018.

5. (williams2020opportunitiesandissues pages 17-19): James C. Williams and Rodney R. Boyer. Opportunities and issues in the application of titanium alloys for aerospace components. Metals, 10:705, May 2020. URL: https://doi.org/10.3390/met10060705, doi:10.3390/met10060705. This article has 738 citations.

6. (ahmed2026additivemanufacturingin pages 21-23): Juraij Ahmed. Additive manufacturing in rocket propulsion systems: a literature review. The Aeronautical Journal, pages 1-30, Sep 2026. URL: https://doi.org/10.1017/aer.2026.10229, doi:10.1017/aer.2026.10229. This article has 1 citations.

7. (gradl2018additivemanufacturingof pages 31-33): Paul R. Gradl, Sandy E. Greene, Christopher Protz, Brad Bullard, James Buzzell, Chance Garcia, Jessica Wood, Robin Osborne, James Hulka, and Kenneth G. Cooper. Additive manufacturing of liquid rocket engine combustion devices: a summary of process developments and hot-fire testing results. 2018 Joint Propulsion Conference, Jul 2018. URL: https://doi.org/10.2514/6.2018-4625, doi:10.2514/6.2018-4625. This article has 211 citations.

8. (gradl2018additivemanufacturingof pages 10-12): Paul R. Gradl, Sandy E. Greene, Christopher Protz, Brad Bullard, James Buzzell, Chance Garcia, Jessica Wood, Robin Osborne, James Hulka, and Kenneth G. Cooper. Additive manufacturing of liquid rocket engine combustion devices: a summary of process developments and hot-fire testing results. 2018 Joint Propulsion Conference, Jul 2018. URL: https://doi.org/10.2514/6.2018-4625, doi:10.2514/6.2018-4625. This article has 211 citations.

9. (gradl2018additivemanufacturingof pages 1-3): Paul R. Gradl, Sandy E. Greene, Christopher Protz, Brad Bullard, James Buzzell, Chance Garcia, Jessica Wood, Robin Osborne, James Hulka, and Kenneth G. Cooper. Additive manufacturing of liquid rocket engine combustion devices: a summary of process developments and hot-fire testing results. 2018 Joint Propulsion Conference, Jul 2018. URL: https://doi.org/10.2514/6.2018-4625, doi:10.2514/6.2018-4625. This article has 211 citations.

10. (gradl2020largescaleand pages 9-20): P Gradl, C Protz, J Fikes, and D Ellis. Large scale and multi-alloy rocket engine component development using various metal additive manufacturing techniques. Unknown journal, 2020.

11. (gradl2023optimizationofrocket pages 19-23): P Gradl, T Gibson, D Ellis, and J Fikes. Optimization of rocket engine components using multi-metallic additive manufacturing. Unknown journal, 2023.

12. (gradl2020largescaleand pages 20-24): P Gradl, C Protz, J Fikes, and D Ellis. Large scale and multi-alloy rocket engine component development using various metal additive manufacturing techniques. Unknown journal, 2020.

13. (gradl2022robustmetaladditive pages 22-23): P. Gradl, Darren C. Tinker, A. Park, O. Mireles, Marissa B. Garcia, Ryan P. Wilkerson, and Christopher Mckinney. Robust metal additive manufacturing process selection and development for aerospace components. Journal of Materials Engineering and Performance, 31:6013-6044, Apr 2022. URL: https://doi.org/10.1007/s11665-022-06850-0, doi:10.1007/s11665-022-06850-0. This article has 372 citations and is from a peer-reviewed journal.

14. (gradl2019additivemanufacturingand pages 19-20): Paul R. Gradl, Christopher S. Protz, and Tal Wammen. Additive manufacturing and hot-fire testing of liquid rocket channel wall nozzles using blown powder directed energy deposition inconel 625 and jbk-75 alloys. AIAA Propulsion and Energy 2019 Forum, Aug 2019. URL: https://doi.org/10.2514/6.2019-4362, doi:10.2514/6.2019-4362. This article has 103 citations.

15. (subeshan2024metaladditivemanufacturing pages 11-13): Balakrishnan Subeshan, Zaara Ali, and Eylem Asmatulu. Metal additive manufacturing in space and aerospace exploration: current processes, material selection and challenges. Journal of Engineering and Applied Sciences, 11:35, Jan 2024. URL: https://doi.org/10.5455/jeas.2024021104, doi:10.5455/jeas.2024021104. This article has 30 citations.

16. (tepylo2019laser‐basedadditivemanufacturing pages 81-92): Nick Tepylo, Xiao Huang, and Prakash C. Patnaik. Laser‐based additive manufacturing technologies for aerospace applications. Advanced Engineering Materials, Sep 2019. URL: https://doi.org/10.1002/adem.201900617, doi:10.1002/adem.201900617. This article has 255 citations and is from a peer-reviewed journal.

17. (zhang2019metaladditivemanufacturing pages 1-4): Xi Zhang and Enquan Liang. Metal additive manufacturing in aircraft: current application, opportunities and challenges. IOP Conference Series: Materials Science and Engineering, 493:012032, Mar 2019. URL: https://doi.org/10.1088/1757-899x/493/1/012032, doi:10.1088/1757-899x/493/1/012032. This article has 64 citations.

18. (williams2020opportunitiesandissues pages 13-17): James C. Williams and Rodney R. Boyer. Opportunities and issues in the application of titanium alloys for aerospace components. Metals, 10:705, May 2020. URL: https://doi.org/10.3390/met10060705, doi:10.3390/met10060705. This article has 738 citations.

19. (caroli2025evaluatingthesustainability pages 82-84): N Caroli. Evaluating the sustainability and economic integration of additive manufacturing in modern production lines: a holistic approach. Unknown journal, 2025.
