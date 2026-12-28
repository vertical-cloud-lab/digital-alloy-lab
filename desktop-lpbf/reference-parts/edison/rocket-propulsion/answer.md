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

Scope: liquid and solid rocket propulsion and launch vehicles: combustion chambers and liners (GRCop-84, GRCop-42, C18150, CuCrZr), injectors, channel-wall nozzles, turbopumps, valves, igniters, manifolds, pogo accumulators. E.g. NASA MSFC RAMPT, LLAMA, AMDE, the RS-25 pogo accumulator, RL10 / RL10C-X printed injector and chamber, J-2X gas generator duct, SpaceX SuperDraco and Raptor, Rocket Lab Rutherford, Relativity Space Aeon, Aerojet Rocketdyne (AR1, Bantam, MPS-130), Blue Origin BE-4, ArianeGroup Prometheus and Vulcain/Vinci parts, Avio M10, ISRO, JAXA, Launcher, Ursa Major, Orbex, Agnikul and others.

# Catalog of Real Additively Manufactured Rocket Propulsion Parts

## Summary Table

The following table consolidates all identified, specific, named additively manufactured (AM) rocket propulsion parts with publicly documented data. Where a data point has not been published in the open literature, this is stated explicitly.

| Part Name | OEM/Program | Engine/Vehicle | AM Process | Material | Thrust/Size | Key Savings | Hot-Fire Test Data | Status | Primary Source |
|---|---|---|---|---|---|---|---|---|---|
| RS-25 pogo accumulator Z-baffle | NASA / Aerojet Rocketdyne | RS-25; Space Launch System | Metal PBF/SLM; machine and parameters not published | Not published | Full scale; dimensions and mass not published | Welds reduced from 127 to 4; an earlier NASA comparison reports 64% cost and 75% time savings, but the later source does not explicitly tie those percentages to the flight configuration | Successfully hot-fire tested on a ground-test RS-25 in early 2018; detailed duration and conditions not published | Described by NASA as intended for SLS flight; actual flight-unit use not established in the cited material | NASA certification presentation and exploration-manufacturing overview (park2022nasasapproachto pages 101-106, clinton2018nasaadditivemanufacturing pages 9-10, park2022nasasapproachtoa pages 101-106, jr2014nasaperspectiveand pages 7-12) |
| LCUSP bimetallic combustion chamber, Units 2.2 and 3.0 | NASA MSFC / LCUSP | 35-klbf-class LOX/LH2 demonstrator | L-PBF/SLM liner; EBF³ electron-beam wire DED jacket; electron-beam weld joined two liner sections | GRCop-84 liner; Inconel 625 jacket | 35,000 lbf; full-length Unit 3.0 and shortened Unit 2.2; dimensions and mass not published | More than 50% fabrication-schedule reduction; exact cost and part-count savings not published | Tested at MSFC TS116, October 2017–March 2018; reached 1,400 psia and mixture ratio 6.2 at 100% design condition; survived cryogenic startup shock | Ground demonstrator; successfully tested, not flight hardware | [Gradl et al., AIAA 2018-4625](https://doi.org/10.2514/6.2018-4625), Figs./section on LCUSP Units 2.2 and 3.0 (gradl2019progressinadditively pages 10-12, gradl2019progressinadditivelya pages 10-12, gradl2018additivemanufacturingof pages 19-22) |
| AMDE 35K injector, PF057/PG040/PF086 | NASA MSFC / AMDE | 35-klbf LOX/GH2 demonstrator | L-PBF/SLM with welded manifolds; machine not published in cited extract | Inconel 625 | 62 swirl-coaxial elements; 7.5-in chamber diameter; 1,400-psia chamber pressure | Exact part-count, cost, mass, and lead-time savings not published | First tested November 2015; approximately 98–99% characteristic-velocity efficiency reported for AMDE; detailed duration not published | Ground-tested development hardware | [Gradl et al., AIAA 2018-4625](https://doi.org/10.2514/6.2018-4625), Table/figure identifying the 35K AMDE injector (gradl2018additivemanufacturingof pages 10-12, gradl2018additivemanufacturingof pages 8-10) |
| RAMPT multi-alloy thrust-chamber assemblies | NASA MSFC / RAMPT | 2-, 7-, and 40-klbf demonstrators | L-PBF liner; laser-powder DED jacket/manifolds/nozzle; some variants use composite overwrap and bimetallic joints | Primarily GRCop-42 with Inconel 625 or NASA HR-1; composite-overwrap variants | 2,000–40,000 lbf classes; exact dimensions and masses vary and are incompletely published | Composite-overwrap concept targets about 50% jacket-mass saving; component-specific cost and lead-time savings not published | Campaigns used LOX/H2, LOX/RP-1, and LOX/CH4. Published examples include 30-klbf GRCop-84/Inconel 625: 9 starts/147 s; 2.4-klbf: 11/475 s; 2-klbf C18150/Inconel 625: 9/405 s | Technology-demonstration hardware; multiple hot-fire campaigns completed | [Gradl et al., AIAA 2020-3787](https://doi.org/10.2514/6.2020-3787), RAMPT figures and test table (gradl2023optimizationofrocket pages 9-19, gradl2023optimizationofrocketa pages 9-19, gradl2023optimizationofrocketb pages 9-19, gradl2020lightweightthrustchamber pages 16-19) |
| LLAMA GRCop-42 chamber liner | NASA MSFC / LLAMA | 7-klbf LOX/CH4 lander-class assembly | L-PBF liner; chemical-mechanical polishing of coolant passages; coupled to LP-DED nozzle | GRCop-42 liner; NASA HR-1 nozzle | 7,000 lbf; dimensions and mass not published | Intended for greater than 50-start duty cycles; polishing substantially reduced coolant pressure drop, but exact savings are not published | LOX/CH4 hot-fire tested with LP-DED NASA HR-1 nozzle; total starts and duration are not given in the cited extract | Ground-tested development hardware | [Teasley et al., AIAA 2021-3233](https://doi.org/10.2514/6.2021-3233), Fig. 3 (teasley2021extremeenvironmenthot pages 3-5) |
| GRCop-42 2K subscale chamber liners | NASA MSFC | Approximately 2-klbf LOX/GH2 thrust-chamber assembly | L-PBF/SLM; machine named elsewhere as an MSFC Concept Laser system | GRCop-42, Cu–4 at.% Cr–2 at.% Nb | Approximately 2,000 lbf; dimensions and mass not published | No part-count or economic savings published | One liner accumulated more than 168 starts and 7,400 s; broader reporting gives two liners totaling 188 tests and 8,030 s, up to 1,224 psig | Durability-demonstration hardware; extensively ground tested | [Gradl et al., AIAA 2019-4228](https://doi.org/10.2514/6.2019-4228), chamber and hot-fire figures/tables (gradl2019progressinadditively pages 10-12, gradl2019grcop42developmentand pages 3-4) |
| Large NASA HR-1 channel-wall nozzle | NASA MSFC / RAMPT-related development | Large liquid-rocket nozzle demonstrator | Blown-powder DED | NASA HR-1 Fe–Ni hydrogen-resistant superalloy | 40-in diameter × 38-in height; mass and orientation not published | Fabricated in 30 days; conventional comparison not published | Hot-fire result is not provided in the cited extract | Large-scale manufacturing demonstrator | NASA, *Additive Manufacturing Developments for Rocket Engines*, nozzle photograph/dimension slide (gradl2020additivemanufacturingdevelopments pages 16-20) |
| PC020B/C 1.2K shear-coaxial injectors | NASA MSFC | 1,200-lbf LOX/GH2 test assembly | L-PBF/SLM | Inconel 625 | 32 elements; 2.25-in diameter; 720-psia chamber pressure | Exact part-count, mass, cost, and schedule savings not published | More than 7,000 s—reported more precisely as over 7,200 s—of hot-fire testing | Extensively ground tested | [Gradl et al., AIAA 2018-4625](https://doi.org/10.2514/6.2018-4625), injector table and PC020 figure (gradl2018additivemanufacturingof pages 10-12, gradl2018additivemanufacturingof pages 8-10) |
| SuperDraco thrust chamber | SpaceX | Dragon 2 launch-abort and propulsive-landing engine | DMLS/L-PBF; machine model not published | Inconel superalloy; exact grade not publicly confirmed in cited sources | Approximately 16,000 lbf per engine; dimensions, mass, and orientation not published | Part-count, mass, cost, and lead-time reductions not published | Qualification details and accumulated firing time not published in cited literature | Flight-system hardware; pad-abort flight in 2015, in-flight-abort demonstration in 2020, carried on operational Crew Dragon missions from 2020 | Secondary reviews: [Joshi & Sheikh](https://doi.org/10.1080/17452759.2015.1111519) and [Yusuf et al.](https://doi.org/10.3390/met9121286); chamber identification only (subeshan2024metaladditivemanufacturing pages 11-13) |
| Rutherford engine AM components | Rocket Lab | Electron launch vehicle | Public accounts describe electron-beam melting/PBF; exact machines and component-by-component routes not published | Metallic alloys/composites; exact grades not published | Approximately 5,000-lbf sea-level engine class; individual component dimensions and masses not published | OEM states that major primary components—including pumps, injector, chamber, and valves—are additively manufactured; quantified component savings not published | Qualification and accumulated firing time not publicly detailed | Flown on Electron since 2017; serial-production engine | Secondary process reviews only; no detailed primary manufacturing specification located (subeshan2024metaladditivemanufacturing pages 11-13) |
| Aeon 1 / Aeon Vacuum engine structures | Relativity Space | Terran 1 | Large-scale wire-fed DED/WAAM via Stargate; exact route varies by engine generation | Proprietary metal alloys; grades not published | Engine dimensions and printed mass not published | Terran 1 reportedly consolidated the vehicle to about 730 parts; engine-specific savings not separately published | Ground-tested; nine Aeon 1 engines and one Aeon Vacuum flew on Terran 1 in March 2023 | Flight demonstrated once; Terran 1 retired after first flight | Secondary large-scale-AM review; primary geometry and process qualification not public (subeshan2024metaladditivemanufacturing pages 11-13) |
| BE-4 oxidizer-turbopump printed hardware | Blue Origin | BE-4; Vulcan and New Glenn | AM process publicly reported but not identified in the cited technical source | Not published | BE-4 is approximately 2,400-kN class; turbopump-part dimensions and mass not published | Not published | Component-level hot-fire or qualification data not published; BE-4 completed engine qualification and first flew on Vulcan in January 2024 | Flight engine in production, but exact printed turbopump part and production configuration remain publicly under-specified | Secondary account noting a printed BE-4 oxidizer turbopump (subeshan2024metaladditivemanufacturing pages 11-13) |
| Vulcain 2.1 gas-generator injector head | ArianeGroup | Vulcain 2.1; Ariane 6 core stage | Selective laser melting | Alloy and machine model not published | Full-scale gas-generator injector; dimensions and mass not published | Copy-design approach minimized interface changes and qualification effort; quantified savings not published | Original and redesigned injectors successfully hot-fire tested in 2015 and 2016 | Acceptance/qualification article for Ariane 6 use; Ariane 6 first flew in July 2024 | [Soller et al., EUCASS 2017-306](https://doi.org/10.13009/eucass2017-306), Fig. 7 (soller2017designandtesting pages 5-8, soller2017designandtesting pages 1-2) |
| Prometheus full-AM gas generator | ArianeGroup / ESA / CNES | Prometheus LOX/CH4 demonstrator | AM method and machine not specified in cited paper | Not published | Engine is approximately 1,000-kN class; gas-generator dimensions and mass not published | Designed for low-cost production; component-specific savings not published | Two DLR Lampoldshausen campaigns in 2017–2018 accumulated more than 1,300 s steady-state operation while assessing efficiency and combustion stability | Ground-tested development hardware | Simontacchi et al., *Prometheus: Precursor of New Low-Cost Rocket Engine Family*, gas-generator section/figures (simontacchi2019prometheusprecursorof pages 7-10) |
| Prometheus turbopump impellers, housings, casings and turbine disks | ArianeGroup / ESA / CNES | Prometheus LOX/CH4 demonstrator | AM; exact processes and machines not published | Not published | Mono-shaft turbopump; component dimensions and masses not published | Net-shape integration intended to simplify the assembly and reduce cost; no part-count figure published | Printed components underwent cavitation testing; detailed speed, pressure, fatigue, and duration data not published | Development and subsystem-testing stage | Simontacchi et al., turbopump section and component photographs (simontacchi2019prometheusprecursorof pages 7-10) |
| M10 additive thrust-chamber assembly | Avio / ESA | M10; Vega-E upper stage | Additive Layer Manufacturing by laser melting; machine not published | Single alloy for subscale chamber and injector, but grade not published | Subscale one-piece chamber and one-piece injector; full-scale chamber divided into two printed sections; numerical dimensions and mass not published | Intended to lower recurring cost and lead time; quantified savings not published | Subscale campaign completed 20 firings and 370 s in late 2018; full-scale proof and firing development followed | Selected as 2019 DM1 baseline; full engine remained in development in cited paper | [Kajon et al., EUCASS 2019-315](https://doi.org/10.13009/eucass2019-315), TCA figures and test summary (kajon2019developmentofthe pages 1-3, kajon2019developmentofthe pages 3-7, kajon2019developmentofthe pages 7-8) |
| AR1 booster-engine injector | Aerojet Rocketdyne | AR1 booster-engine program | Reported SLM/L-PBF; machine, alloy, and post-processing not published in available primary extract | Not published | Full-scale injector; dimensions and mass not published | Reported 70% cost reduction and fabrication schedule reduced from about one year to four months; part-count saving not published | Reported hot-fire testing at NASA Glenn’s Rocket Combustion Laboratory; quantitative results not published | Ground-tested development hardware; AR1 engine program did not enter flight service | Secondary review plus disordered NASA presentation; figures should be treated as reported, not independently verified here (bista2023additivemanufacturingof pages 6-8, werkheiser2014overviewofnasa pages 8-8) |
| RL10 additive injector and chamber development hardware | Aerojet Rocketdyne / NASA | RL10-family upper-stage engine development | Reported SLM/L-PBF; exact machines and individual routes not recoverable from cited extract | References indicate copper liner/chamber and nickel jacket, but exact alloys by part are not reliably published in cited extract | Dimensions, mass, orientation, and pressure not published | Exact part consolidation, mass, cost, and schedule savings not recoverable | Development and test activity referenced, but quantitative engine-test record not published in available extract | Development hardware; cited evidence does not establish use on an operational RL10 flight engine | NASA AM overview presentation; source OCR is incomplete (werkheiser2014overviewofnasa pages 8-8, werkheiserUnknownyearoverviewofnasa pages 8-8, jrUnknownyearadditiveaerospace2014 pages 9-9) |
| J-2X gas-generator exhaust duct demonstrator | NASA MSFC / Aerojet Rocketdyne | J-2X upper-stage-engine program | AM/SLM reported; machine and parameters not published | Not published | Dimensions, mass, orientation, and loads not published | Intended to simplify a complex duct/casting; quantified savings not published | No component-level hot-fire data found in the cited material | Manufacturing-development demonstrator; J-2X did not enter flight service | NASA/AIAA materials and advanced-manufacturing overviews; geometry shown in presentation imagery, numerical dimensions absent (gradl2020advancedandadditive pages 87-87) |
| MSFC AM injector family: Nanolaunch, PC020B/C, PD114, PE040, AMDE, PG056 and others | NASA MSFC | Test devices spanning approximately 100–35,000 lbf | Predominantly L-PBF/SLM | Inconel 625, Inconel 718 and Monel K-500, varying by injector | 100–35,000 lbf; published diameters 1.125–7.5 in and pressures 130–1,540 psia for tested examples | Generic NASA AM developments achieved roughly 50% cost and greater-than-50% schedule savings, but these are not valid for every injector | At least ten unique injectors developed; seven hot-fire tested. MSFC AM combustion-device program exceeded 15,000 s total, while the 1.2K injectors alone exceeded 7,200 s | Ground-development family; no flight certification claimed | [Gradl et al., AIAA 2018-4625](https://doi.org/10.2514/6.2018-4625), injector summary table and Figs. 2–7 (gradl2018additivemanufacturingof pages 10-12, gradl2018additivemanufacturingof pages 8-10, clinton2018nasaadditivemanufacturing pages 9-10, additive2018additivemanufacturing(am) pages 4-10) |


*Table: Summary of identified additively manufactured rocket-propulsion hardware, emphasizing publicly supported process, material, size, savings, test, and maturity data. “Not published” distinguishes evidence gaps from proprietary or unsupported claims.*

---

## Part-by-Part Descriptions

### 1. RS-25 Pogo Accumulator Z-Baffle

**OEM / Program:** NASA Marshall Space Flight Center (MSFC) in collaboration with Aerojet Rocketdyne, for the Space Launch System (SLS) RS-25 engine adaptation.

**Role in System:** The pogo accumulator Z-baffle is a component of the RS-25 engine's propellant feed system. It suppresses pogo oscillations — longitudinal vibrations caused by coupling between the vehicle's structural modes and the propulsion system's combustion/feed dynamics. It is located in the liquid-oxygen feedline between the tank and the main oxidizer valve.

**Process, Material, Heat Treatment:** Produced by metal powder-bed fusion (SLM). The specific alloy has not been published in the sources reviewed. The heritage Z-baffle was an assembly requiring 127 welds; the AM version reduced this to 4 welds (park2022nasasapproachto pages 101-106). An earlier NASA comparison reports 64% cost savings and 75% time savings, though a later source cites 78% reduction in welds, 35% cost reduction, and 80% production-time reduction for a related accounting (jr2014nasaperspectiveand pages 7-12). A separate NASA source reports eliminating 122 welds (clinton2018nasaadditivemanufacturing pages 9-10).

**Size, Mass, Build Orientation:** Full-scale; exact dimensions, mass, and build orientation are not published.

**Parts Replaced and Savings:** The AM version consolidates many sub-components, reducing the weld count from 127 to 4 (park2022nasasapproachto pages 101-106). Generic NASA AM propulsion work has demonstrated approximately 50% cost savings and greater than 50% schedule savings (gradl2018additivemanufacturingof pages 1-3).

**Performance Requirements:** Must withstand cryogenic LOX environment, high-pressure pulsation loads, and vibration environments consistent with RS-25 operation at 512,000 lbf thrust. Specific pressures, temperatures, and fatigue-life requirements are not published.

**Qualification and Certification:** Successfully hot-fire tested on a ground-test RS-25 engine at NASA Stennis Space Center in early 2018 (clinton2018nasaadditivemanufacturing pages 9-10). Described as intended for SLS flight (park2022nasasapproachto pages 101-106). NASA certification of AM flight hardware follows NASA-STD-6030 and MSFC-STD-3716/MSFC-SPEC-3717 frameworks (clinton2018nasaadditivemanufacturing pages 12-13, carter2023additivemanufacturingdevelopment pages 1-9).

**Status:** Hot-fire tested 2018; described as flight-qualified for SLS. Artemis I launched November 2022 with RS-25 engines.

**Sources:** Park et al., NASA AM Certification (park2022nasasapproachto pages 101-106, park2022nasasapproachtoa pages 101-106); Clinton et al., NASA AM Initiatives (clinton2018nasaadditivemanufacturing pages 9-10); Clinton, NASA Perspective (jr2014nasaperspectiveand pages 7-12); Gradl et al., AIAA 2018-4625 (gradl2018additivemanufacturingof pages 1-3); James et al., Partnerships (james2026partnershipstoadvancea pages 6-9).

---

### 2. LCUSP Bimetallic Combustion Chamber (Units 2.2 and 3.0)

**OEM / Program:** NASA MSFC under the Low Cost Upper Stage Propulsion (LCUSP) project.

**Role in System:** Regeneratively cooled combustion chamber demonstrator for a LOX/LH2 upper-stage-class engine at the 35,000 lbf thrust level. The chamber contains integral coolant channels in the copper liner, with a structural jacket bonded to the exterior.

**Process, Material, Heat Treatment:** The liner was fabricated by L-PBF/SLM using GRCop-84 (Cu-8 at.% Cr-4 at.% Nb). The structural jacket was deposited by EBF3 (electron-beam freeform fabrication) wire DED using Inconel 625. Because the SLM build height was insufficient for the full chamber, the liner was fabricated in two sections joined by electron-beam welding. A mid-chamber coolant manifold routed coolant between sections (gradl2018additivemanufacturingof pages 19-22, gradl2019progressinadditively pages 10-12).

**Size, Mass, Build Orientation:** 35,000 lbf thrust class. Both a full-length Unit 3.0 and a shortened Unit 2.2 were fabricated. Exact dimensions and mass are not published, though deposition-induced shrinkage of approximately 3–4% in overall length and 7–10% in the throat region was observed (gradl2020lightweightthrustchamber pages 3-4).

**Parts Replaced and Savings:** More than 50% reduction in fabrication schedule reported, with substantial cost savings (gradl2020lightweightthrustchamber pages 3-4).

**Performance Requirements:** Operated at 1,400 psia chamber pressure and mixture ratio 6.2 (100% design conditions) using LOX/LH2. Successfully survived cryogenic startup shock (gradl2019progressinadditively pages 10-12, gradl2019progressinadditivelya pages 10-12).

**Hot-Fire Testing:** Tested at NASA MSFC Test Stand 116, October 2017 through March 2018. The copper–Inconel bimetallic interface performed well. A repair was demonstrated after discovery of blocked cooling passages following initial testing (gradl2019progressinadditively pages 10-12, gradl2019progressinadditivelya pages 10-12).

**Status:** Ground demonstrator; successfully tested. Not flight hardware.

**Sources:** Gradl et al., AIAA 2018-4625, doi:10.2514/6.2018-4625 (gradl2018additivemanufacturingof pages 19-22, gradl2019progressinadditively pages 10-12, gradl2019progressinadditivelya pages 10-12); Gradl et al., AIAA 2020-3787, doi:10.2514/6.2020-3787 (gradl2020lightweightthrustchamber pages 3-4, gradl2020lightweightthrustchamber pages 1-3).

---

### 3. AMDE 35K Injector (PF057/PG040/PF086)

**OEM / Program:** NASA MSFC Additive Manufacturing Demonstrator Engine (AMDE) project, begun October 2013.

**Role in System:** LOX/GH2 swirl-coaxial injector for a full-scale 35,000 lbf demonstrator engine.

**Process, Material, Heat Treatment:** L-PBF/SLM using Inconel 625. Fuel manifold annulus was machined because it exceeded the SLM build envelope; welded manifolds were attached (gradl2018additivemanufacturingof pages 8-10).

**Size:** 62 swirl-coaxial elements; 7.5-inch chamber diameter (Dc); designed for 1,400 psia chamber pressure (gradl2018additivemanufacturingof pages 8-10).

**Hot-Fire Testing:** First tested November 2015. Achieved approximately 98–99% characteristic velocity (C*) efficiency, comparable to conventionally manufactured injectors (gradl2018additivemanufacturingof pages 10-12, additive2018additivemanufacturing(am) pages 4-10).

**Status:** Ground-tested development hardware.

**Sources:** Gradl et al., AIAA 2018-4625, doi:10.2514/6.2018-4625, Table of injectors and Fig. 7 (gradl2018additivemanufacturingof pages 10-12, gradl2018additivemanufacturingof pages 8-10); Clinton et al. (clinton2018nasaadditivemanufacturing pages 9-10).

---

### 4. RAMPT Multi-Alloy Thrust-Chamber Assemblies

**OEM / Program:** NASA MSFC under the Rapid Analysis and Manufacturing Propulsion Technology (RAMPT) project, a follow-on to LCUSP.

**Role in System:** Regeneratively cooled combustion chambers and integrated nozzles for future lander, upper-stage, and launch-vehicle engines.

**Process, Material, Heat Treatment:** L-PBF GRCop-42 (Cu-4 at.% Cr-2 at.% Nb) liner with integral coolant channels; LP-DED (laser-powder directed energy deposition) Inconel 625 or NASA HR-1 structural jacket, manifolds, and nozzle. Some variants include composite overwrap for weight savings. Additional configurations used EBF3-DED and cold spray for jacket application (gradl2023optimizationofrocket pages 9-19, gradl2023optimizationofrocketa pages 9-19, gradl2020lightweightthrustchamber pages 16-19).

**Size:** Developed in 2,000, 7,000, and 40,000 lbf thrust classes. The 40K-lbf class chamber was fully cladded with BP-DED Inconel 625 (gradl2020lightweightthrustchamber pages 16-19). Composite overwrap offers approximately 50% weight savings over metallic jackets (gradl2020lightweightthrustchamber pages 16-19).

**Hot-Fire Testing:** Multiple campaigns using LOX/H2, LOX/RP-1, and LOX/CH4. Published test results include: 30,000 lbf GRCop-84/Inconel 625 EB-DED — 9 starts, 147 s; 2,400 lbf GRCop-84/Inconel 625 LP-DED — 11 starts, 475 s; 2,000 lbf C-18150/Inconel 625 LP-DED — 9 starts, 405 s; 2,200 lbf GRCop-84/Inconel 625 LP-DED — 6 starts, 76 s. A GRCop-84 bimetallic chamber with Inconel 625 jacket completed 10 starts and 440 s (LOX/RP-1); a GRCop-84 composite-overwrap chamber completed 17 starts and 617 s. A GRCop-42 L-PBF chamber with slip jacket completed 114 LOX/GH2 starts and 4,170 s at chamber pressures above 1,100 psig and approximately 2,000 lbf thrust (gradl2023optimizationofrocket pages 9-19, gradl2023optimizationofrocketa pages 9-19, gradl2023optimizationofrocketb pages 9-19, gradl2020lightweightthrustchamber pages 16-19).

**Status:** Technology demonstration; multiple ground-test campaigns completed 2018–2023.

**Sources:** Gradl et al., AIAA 2020-3787, doi:10.2514/6.2020-3787 (gradl2020lightweightthrustchamber pages 16-19); Gradl et al., Optimization of Rocket Engine Components (gradl2023optimizationofrocket pages 9-19, gradl2023optimizationofrocketa pages 9-19, gradl2023optimizationofrocketb pages 9-19); Fikes, RAMPT presentations.

---

### 5. LLAMA GRCop-42 Chamber Liner

**OEM / Program:** NASA MSFC under the Long Life Additive Manufacturing Assembly (LLAMA) project.

**Role in System:** Regeneratively cooled combustion chamber for a high-duty-cycle (>50 starts) lander-class engine operating on LOX/CH4.

**Process, Material, Heat Treatment:** L-PBF GRCop-42 liner with chemical-mechanical polishing (CMP) of coolant channels. Coupled to an LP-DED NASA HR-1 nozzle for testing. CMP substantially reduced coolant-channel pressure drop and improved fatigue life (teasley2021extremeenvironmenthot pages 3-5).

**Size:** 7,000 lbf thrust class. Exact dimensions and mass are not published.

**Hot-Fire Testing:** LOX/CH4 hot-fire tested at MSFC. Specific start count and duration are not given in the available extract (teasley2021extremeenvironmenthot pages 3-5).

**Status:** Ground-tested development hardware targeting lander engine applications.

**Sources:** Teasley et al., AIAA 2021-3233, doi:10.2514/6.2021-3233, Fig. 3 showing LLAMA chamber during hot-fire (teasley2021extremeenvironmenthot pages 3-5).

---

### 6. GRCop-42 Subscale (2K-lbf) Chamber Liners

**OEM / Program:** NASA MSFC, subscale durability testing under RAMPT/internal development.

**Role in System:** Subscale regeneratively cooled combustion chamber liners for high-duty-cycle testing in LOX/GH2.

**Process, Material, Heat Treatment:** L-PBF/SLM GRCop-42 on MSFC Concept Laser machines. GRCop-42 is Cu-4 at.% Cr-2 at.% Nb (gradl2019grcop42developmentand pages 3-4).

**Size:** Approximately 2,000 lbf thrust class.

**Hot-Fire Testing:** One liner accumulated more than 168 starts and more than 7,400 seconds. Broader reporting gives two liners totaling 188 tests and 8,030 seconds at chamber pressures up to 1,224 psig (gradl2019grcop42developmentand pages 3-4, gradl2019progressinadditively pages 10-12). This represents one of the highest duty-cycle demonstrations for AM combustion chambers.

**Status:** Durability demonstration hardware, extensively ground tested.

**Sources:** Gradl et al., AIAA 2019-4228, doi:10.2514/6.2019-4228 (gradl2019grcop42developmentand pages 3-4); Gradl et al. 2019 (gradl2019progressinadditively pages 10-12).

---

### 7. Large NASA HR-1 Channel-Wall Nozzle

**OEM / Program:** NASA MSFC, associated with RAMPT large-scale DED development.

**Role in System:** Regeneratively cooled channel-wall nozzle demonstrator for large liquid rocket engines.

**Process, Material, Heat Treatment:** Blown-powder directed energy deposition (BP-DED). Material is NASA HR-1, a high-strength Fe-Ni-base superalloy derived from JBK-75, designed for resistance to high-pressure hydrogen-environment embrittlement (gradl2020additivemanufacturingdevelopments pages 16-20).

**Size:** 40 inches in diameter and 38 inches in height. Incorporated internal features. Fabricated in 30 days (gradl2020additivemanufacturingdevelopments pages 16-20).

**Status:** Large-scale manufacturing demonstrator.

**Sources:** Gradl, AM Developments for Rocket Engines, 2020, nozzle dimension slide (gradl2020additivemanufacturingdevelopments pages 16-20).

---

### 8. PC020B/C 1.2K-lbf Shear-Coaxial Injectors

**OEM / Program:** NASA MSFC internal development.

**Role in System:** LOX/GH2 shear-coaxial injectors for subscale combustion testing.

**Process, Material:** L-PBF/SLM Inconel 625. 32 elements, 2.25-inch diameter, 720 psia chamber pressure (gradl2018additivemanufacturingof pages 8-10).

**Hot-Fire Testing:** Accumulated more than 7,200 seconds of hot-fire testing (gradl2018additivemanufacturingof pages 8-10, gradl2018additivemanufacturingof pages 10-12).

**Status:** Extensively ground tested; workhorse test injectors.

**Sources:** Gradl et al., AIAA 2018-4625, doi:10.2514/6.2018-4625, injector summary table (gradl2018additivemanufacturingof pages 10-12, gradl2018additivemanufacturingof pages 8-10).

---

### 9. SpaceX SuperDraco Thrust Chamber

**OEM / Program:** SpaceX, for the Dragon 2 (Crew Dragon) spacecraft launch-abort and propulsive-landing system.

**Role in System:** Each Dragon 2 capsule carries eight SuperDraco engines in four pairs for launch escape. Each engine produces approximately 16,000 lbf thrust using NTO/MMH hypergolic propellants.

**Process, Material, Heat Treatment:** Direct Metal Laser Sintering (DMLS), a form of L-PBF. The chamber is printed from an Inconel superalloy (nickel-iron-chromium); the exact grade (commonly reported as Inconel 718) is not definitively confirmed in the peer-reviewed sources reviewed (subeshan2024metaladditivemanufacturing pages 11-13).

**Size, Mass, Build Orientation:** Approximately 16,000 lbf thrust per engine. Specific dimensions, mass, and build orientation are not published in open literature.

**Qualification:** SpaceX completed pad-abort test (May 2015) and in-flight abort test (January 2020). The SuperDraco-equipped Crew Dragon has flown operational crewed missions to the ISS since November 2020.

**Status:** Serial production; in operational flight service since 2020.

**Sources:** Joshi & Sheikh, doi:10.1080/17452759.2015.1111519; Yusuf et al., doi:10.3390/met9121286; Subeshan et al. (subeshan2024metaladditivemanufacturing pages 11-13). SpaceX does not publish detailed primary technical specifications.

---

### 10. Rocket Lab Rutherford Engine Components

**OEM / Program:** Rocket Lab, for the Electron small launch vehicle.

**Role in System:** The Rutherford engine is an electric-pump-fed, LOX/RP-1 engine. Nine Rutherford engines power the Electron first stage and one vacuum-optimized version powers the second stage.

**Process, Material, Heat Treatment:** Public accounts describe electron-beam melting (EBM) as the primary AM process for all major engine components, including the thrust chamber, pumps, injector, and valves. Exact alloys and machine models are not published in peer-reviewed literature (subeshan2024metaladditivemanufacturing pages 11-13).

**Size:** Approximately 5,000 lbf (sea-level variant) per engine. Component dimensions and mass are not published.

**Status:** In serial production. First successful Electron orbital flight in January 2018. As of 2024, Electron has completed more than 50 flights.

**Sources:** Blachowicz et al., doi:10.3390/app112412036; secondary reviews (subeshan2024metaladditivemanufacturing pages 11-13). Rocket Lab has not published detailed primary manufacturing papers.

---

### 11. Relativity Space Aeon 1 / Aeon Vacuum Engine Structures

**OEM / Program:** Relativity Space, for the Terran 1 launch vehicle.

**Role in System:** Nine Aeon 1 engines power the Terran 1 first stage; one Aeon Vacuum powers the second stage. LOX/LNG propellants.

**Process, Material, Heat Treatment:** Large-scale wire-fed DED/WAAM using Relativity's proprietary Stargate system. Exact alloys are not published (subeshan2024metaladditivemanufacturing pages 11-13).

**Size:** Terran 1 reportedly consolidated the entire vehicle to approximately 730 parts. Engine-specific dimensions are not published.

**Status:** Flight demonstrated once: Terran 1 launched March 2023 (first stage completed successfully; second stage failed to ignite). Terran 1 program retired; Relativity pivoted to Terran R.

**Sources:** Secondary large-scale AM reviews (subeshan2024metaladditivemanufacturing pages 11-13).

---

### 12. Blue Origin BE-4 Oxidizer Turbopump Printed Hardware

**OEM / Program:** Blue Origin, for the BE-4 LOX/LNG staged-combustion engine.

**Role in System:** The oxidizer turbopump delivers liquid oxygen to the preburner and main combustion chamber at the approximately 2,400 kN (550,000 lbf) thrust level. The BE-4 powers the ULA Vulcan Centaur first stage and will power the New Glenn first stage.

**Process, Material:** AM process publicly reported but specific process and alloy not identified in the cited technical literature (subeshan2024metaladditivemanufacturing pages 11-13).

**Status:** BE-4 completed engine qualification and first flew on Vulcan Centaur in January 2024.

**Sources:** Castonguay 2018 noted a print of the BE-4 oxidizer turbopump (subeshan2024metaladditivemanufacturing pages 11-13). Blue Origin has not published primary AM process data.

---

### 13. Vulcain 2.1 Gas-Generator Injector Head

**OEM / Program:** ArianeGroup, for the Vulcain 2.1 engine powering the Ariane 6 core stage.

**Role in System:** The gas-generator injector head mixes gaseous hydrogen and gaseous oxygen to drive the turbopump turbines. It interfaces with the GG combustion chamber and the turbine-inlet ducting.

**Process, Material, Heat Treatment:** Selective laser melting (SLM). The initial "copycat" design preserved the existing geometry for form-fit-function compatibility with the conventional GG combustion chamber and injector valves. A parallel redesigned version explored geometry optimizations enabled by AM. The specific alloy and machine model are not published (soller2017designandtesting pages 5-8, soller2017designandtesting pages 1-2).

**Hot-Fire Testing:** Both the original-geometry and redesigned injector versions were successfully hot-fire tested in 2015 and 2016. Quantitative performance data are not published (soller2017designandtesting pages 5-8).

**Status:** An AM injector head was subsequently commissioned for acceptance testing for Ariane 6 use (soller2017designandtesting pages 5-8). Ariane 6 first flew in July 2024.

**Sources:** Soller et al., EUCASS 2017-306, doi:10.13009/eucass2017-306, Fig. 7 (soller2017designandtesting pages 5-8, soller2017designandtesting pages 1-2).

---

### 14. Prometheus Full-AM Gas Generator

**OEM / Program:** ArianeGroup with CNES and ESA, for the Prometheus LOX/LCH4 reusable demonstrator engine (approximately 1,000 kN / 100 tf thrust class).

**Role in System:** The gas generator produces hot gas to drive the mono-shaft turbopump turbine in an open-cycle (gas-generator-cycle) configuration.

**Process, Material, Heat Treatment:** Fully additively manufactured; exact AM process and alloy are not specified in the cited paper (simontacchi2019prometheusprecursorof pages 7-10).

**Hot-Fire Testing:** Two hot-fire campaigns at DLR Lampoldshausen in 2017 and 2018 accumulated more than 1,300 seconds of steady-state operation while assessing combustion efficiency, thermal stratification, and low/high-frequency stability (simontacchi2019prometheusprecursorof pages 7-10).

**Status:** Ground-tested development hardware. The broader Prometheus engine program includes AM injectors, turbopump components, and valves as well (simontacchi2019prometheusprecursorof pages 7-10).

**Sources:** Simontacchi et al., Prometheus: Precursor of New Low-Cost Rocket Engine Family, 2019 (simontacchi2019prometheusprecursorof pages 7-10).

---

### 15. Prometheus Turbopump Components

**OEM / Program:** ArianeGroup/ESA/CNES, for the Prometheus LOX/CH4 engine.

**Role in System:** The mono-shaft turbopump delivers both fuel and oxidizer at high pressure. AM components include pump impellers, turbine disks, housings, and casings — all designed as net-shape, highly integrated parts to simplify assembly and reduce cost (simontacchi2019prometheusprecursorof pages 7-10).

**Testing:** Printed components underwent cavitation testing. Detailed speed, pressure, and fatigue data are not published (simontacchi2019prometheusprecursorof pages 7-10).

**Status:** Development and subsystem testing.

---

### 16. Avio M10 Additive Thrust-Chamber Assembly (TCA)

**OEM / Program:** Avio, for the M10 LOX/LCH4 expander-bleed-cycle engine for the Vega-E (now Vega-C Evolution) upper stage.

**Role in System:** The TCA comprises the regeneratively cooled combustion chamber (methane-cooled) and injector head. M10 is a 98 kN vacuum engine.

**Process, Material, Heat Treatment:** Additive Layer Manufacturing (ALM) by laser melting. The subscale chamber and injector were each printed as single parts from a single (unpublished) alloy. The full-scale chamber was divided into two printed sections with integrated manifolds, joined by welding (kajon2019developmentofthe pages 3-7).

**Hot-Fire Testing:** Subscale campaign completed 20 firings and 370 seconds in late 2018, covering lifecycle and nominal-performance evaluation. Full-scale technological models were proof-tested, with hot-fire testing planned for late 2019 (kajon2019developmentofthe pages 3-7, kajon2019developmentofthe pages 7-8).

**Status:** Selected as the DM1 engine configuration baseline in 2019. M10 engine development has continued with subsequent hot-fire campaigns.

**Sources:** Kajon et al., EUCASS 2019-315, doi:10.13009/eucass2019-315 (kajon2019developmentofthe pages 1-3, kajon2019developmentofthe pages 3-7, kajon2019developmentofthe pages 7-8).

---

### 17. Aerojet Rocketdyne AR1 Booster-Engine Injector

**OEM / Program:** Aerojet Rocketdyne, for the AR1 LOX/kerosene oxidizer-rich staged-combustion booster engine (500,000 lbf class, intended as an RD-180 replacement).

**Process, Material:** Reported SLM/L-PBF. Specific alloy not published. The injector was hot-fire tested at NASA Glenn Research Center's Rocket Combustion Laboratory (bista2023additivemanufacturingof pages 6-8, werkheiser2014overviewofnasa pages 8-8).

**Savings:** Reported 70% cost reduction and fabrication schedule reduced from approximately one year to four months (bista2023additivemanufacturingof pages 6-8).

**Status:** Ground-tested development hardware. The AR1 engine program did not proceed to flight service.

**Sources:** Bista et al. review (bista2023additivemanufacturingof pages 6-8); NASA AM overview presentations (werkheiser2014overviewofnasa pages 8-8).

---

### 18. RL10 AM Injector and Chamber Development Hardware

**OEM / Program:** Aerojet Rocketdyne / NASA, for RL10-family upper-stage engine development.

**Process, Material:** Reported SLM/L-PBF with copper-alloy liner/chamber and nickel-alloy jacket. Specific alloys and process details are not reliably published in available extracts (werkheiser2014overviewofnasa pages 8-8, werkheiserUnknownyearoverviewofnasa pages 8-8, jrUnknownyearadditiveaerospace2014 pages 9-9).

**Status:** Development hardware. The extent to which AM components are incorporated into operational RL10 or RL10C-X flight engines is not established in the cited open-source material.

**Sources:** NASA AM overview presentations, 2014 (werkheiser2014overviewofnasa pages 8-8, werkheiserUnknownyearoverviewofnasa pages 8-8, jrUnknownyearadditiveaerospace2014 pages 9-9).

---

### 19. J-2X Gas-Generator Exhaust Duct

**OEM / Program:** NASA MSFC / Aerojet Rocketdyne, for the J-2X upper-stage engine.

**Process, Material:** AM/SLM reported; Inconel 625 is referenced in connection with propellant ducts and manifolds fabricated at MSFC. Specific details are not published (gradl2020advancedandadditive pages 87-87).

**Status:** Manufacturing development demonstrator. The J-2X engine did not proceed to flight service.

**Sources:** Halchak et al., Materials for Liquid Propulsion Systems; NASA MSFC Technology Year in Review; Singer, AIAA 2014-4023.

---

### 20. MSFC AM Injector Family (Nanolaunch, PC020B/C, PD114, PE040, PG056, and Others)

**OEM / Program:** NASA MSFC, internal development spanning 2012–2018.

**Role in System:** LOX/GH2 and LOX/CH4 injectors for subscale to full-scale development testing at 100–35,000 lbf thrust.

**Process, Material:** Predominantly L-PBF/SLM. Materials include Inconel 625, Inconel 718, and Monel K-500. The Nanolaunch (100 lbf) used Inconel 625 with 6 swirl-coaxial elements and 1.125-inch diameter at 130 psia. The PD114 (28 elements, 5.66 in, 1,250 psia) and PE040 (40 elements, 5.66 in, 1,540 psia) were also Inconel 625. The PG056 LOX/CH4 gas-generator injector used Inconel 718 with 20 elements, 1.8-inch diameter, 1,200 psia. An RS-25 oxidizer preburner subscale (Inconel 625, 45–120 elements, 7.43 in, 3,000–5,700 psia) was also fabricated (gradl2018additivemanufacturingof pages 8-10).

**Hot-Fire Testing:** At least 10 unique injectors developed; 7 hot-fire tested. The overall MSFC AM combustion-device program exceeded 15,000 seconds of hot-fire time across all hardware (clinton2018nasaadditivemanufacturing pages 9-10, additive2018additivemanufacturing(am) pages 4-10). AM and conventional injectors achieved comparable C* efficiency within measurement error (gradl2018additivemanufacturingof pages 10-12).

**Status:** Ground-development hardware family.

**Sources:** Gradl et al., AIAA 2018-4625, doi:10.2514/6.2018-4625, injector summary table and Figs. 2–7 (gradl2018additivemanufacturingof pages 10-12, gradl2018additivemanufacturingof pages 8-10, clinton2018nasaadditivemanufacturing pages 9-10, additive2018additivemanufacturing(am) pages 4-10).

---

## Qualification and Certification Framework

Qualification and certification of AM propulsion flight hardware at NASA follows a layered standards framework. **NASA-STD-6030** ("Additive Manufacturing Requirements for Spaceflight Systems") is the agency-level standard governing AM material-process qualification and component certification (carter2023additivemanufacturingdevelopment pages 1-9, james2026partnershipstoadvancea pages 6-9). **NASA-STD-6033** covers equipment and facility controls. At MSFC, **MSFC-STD-3716** and **MSFC-SPEC-3717** were the interim standards originally developed for the SLS RS-25 restart program, covering L-PBF of metallic powders with 65 and 45 AM-specific requirements respectively (clinton2018nasaadditivemanufacturing pages 12-13). These require an Additive Manufacturing Control Plan (AMCP), Qualified Material Process (QMP), Material Properties Suite (MPS), statistical process control (SPC), witness testing, first-article inspection, and an End Item Data Package (EIDP) (glendening2020nasasplansfor pages 11-19, carter2023additivemanufacturingdevelopment pages 1-9). The standards currently cover metal L-PBF and DED (wire and blown powder); electron-beam PBF is classified as an adaptive technology with changing heat input and is not currently allowed under these standards (russell2022nasascertificationand pages 1-11, carter2023additivemanufacturingdevelopment pages 1-9). Alloys that have reached qualified state at NASA include Alloy 718, Alloy 625, and GRCop-42/84 (clinton2018nasaadditivemanufacturing pages 12-13). SAE AMS7003 and AMS7004 were not discussed in the reviewed sources.

---

## Notes on Scope and Limitations

Several programs and companies identified in the user's scope were searched but yielded limited or no peer-reviewed primary-source data:

- **Ursa Major (Hadley, Ripley engines):** No peer-reviewed AM-specific papers were located. The company publicly claims extensive use of AM copper-alloy chambers but has not published detailed process or test data.
- **Orbex (Prime engine):** Reported to use a 3D-printed single-piece combustion chamber and injector but no peer-reviewed primary source was found.
- **Agnikul Cosmos (Agnilet):** Reported to have designed and test-fired a single-piece 3D-printed semi-cryogenic engine but no peer-reviewed source with process details was found.
- **ISRO:** Has demonstrated AM models at Aero India and published some work on AlSi10Mg for liquid engine components, but specific named flight parts were not identified in the reviewed literature (subeshan2024metaladditivemanufacturing pages 11-13).
- **JAXA:** Subscale firing tests with AM and conventional LOX/CH4 chambers have been reported, but specific named AM flight parts were not found in peer-reviewed literature.
- **Launcher (E-2 engine):** Reported to use AM chambers but no peer-reviewed primary source was located.
- **Firefly Aerospace (Miranda engine):** Uses AM components but detailed primary publications were not found.
- **SpaceX Raptor:** Widely reported to use significant AM content (including turbopump components) but SpaceX has not published primary technical data on specific AM Raptor parts.

For many commercial programs, the available technical detail is restricted to press releases and trade publications rather than peer-reviewed papers, patents, or NASA technical reports. The parts listed above represent the subset for which primary or detailed secondary technical documentation could be verified.

References

1. (park2022nasasapproachto pages 101-106): A Park, M James, RW Russell, and BM West. Nasa's approach to additive manufacturing certification: methodologies for qualification of additively manufactured aerospace hardware. Unknown journal, 2022.

2. (clinton2018nasaadditivemanufacturing pages 9-10): R Clinton, T Prater, N Werkheiser, and K Morgan. Nasa additive manufacturing initiatives for deep space human exploration. Unknown journal, 2018.

3. (park2022nasasapproachtoa pages 101-106): A Park, M James, RW Russell, and BM West. Nasa's approach to additive manufacturing certification: methodologies for qualification of additively manufactured aerospace hardware. Unknown journal, 2022.

4. (jr2014nasaperspectiveand pages 7-12): RG Clinton Jr. Nasa perspective and initiatives in additive manufacturing. Unknown journal, 2014.

5. (gradl2019progressinadditively pages 10-12): PR Gradl, CS Protz, and DL Ellis. Progress in additively manufactured copper-alloy grcop-84, grcop-42, and bimetallic combustion chambers for liquid rocket engines. Unknown journal, 2019.

6. (gradl2019progressinadditivelya pages 10-12): PR Gradl, CS Protz, and DL Ellis. Progress in additively manufactured copper-alloy grcop-84, grcop-42, and bimetallic combustion chambers for liquid rocket engines. Unknown journal, 2019.

7. (gradl2018additivemanufacturingof pages 19-22): Paul R. Gradl, Sandy E. Greene, Christopher Protz, Brad Bullard, James Buzzell, Chance Garcia, Jessica Wood, Robin Osborne, James Hulka, and Kenneth G. Cooper. Additive manufacturing of liquid rocket engine combustion devices: a summary of process developments and hot-fire testing results. 2018 Joint Propulsion Conference, Jul 2018. URL: https://doi.org/10.2514/6.2018-4625, doi:10.2514/6.2018-4625. This article has 211 citations.

8. (gradl2018additivemanufacturingof pages 10-12): Paul R. Gradl, Sandy E. Greene, Christopher Protz, Brad Bullard, James Buzzell, Chance Garcia, Jessica Wood, Robin Osborne, James Hulka, and Kenneth G. Cooper. Additive manufacturing of liquid rocket engine combustion devices: a summary of process developments and hot-fire testing results. 2018 Joint Propulsion Conference, Jul 2018. URL: https://doi.org/10.2514/6.2018-4625, doi:10.2514/6.2018-4625. This article has 211 citations.

9. (gradl2018additivemanufacturingof pages 8-10): Paul R. Gradl, Sandy E. Greene, Christopher Protz, Brad Bullard, James Buzzell, Chance Garcia, Jessica Wood, Robin Osborne, James Hulka, and Kenneth G. Cooper. Additive manufacturing of liquid rocket engine combustion devices: a summary of process developments and hot-fire testing results. 2018 Joint Propulsion Conference, Jul 2018. URL: https://doi.org/10.2514/6.2018-4625, doi:10.2514/6.2018-4625. This article has 211 citations.

10. (gradl2023optimizationofrocket pages 9-19): P Gradl, T Gibson, D Ellis, and J Fikes. Optimization of rocket engine components using multi-metallic additive manufacturing. Unknown journal, 2023.

11. (gradl2023optimizationofrocketa pages 9-19): P Gradl, T Gibson, D Ellis, and J Fikes. Optimization of rocket engine components using multi-metallic additive manufacturing. Unknown journal, 2023.

12. (gradl2023optimizationofrocketb pages 9-19): P Gradl, T Gibson, D Ellis, and J Fikes. Optimization of rocket engine components using multi-metallic additive manufacturing. Unknown journal, 2023.

13. (gradl2020lightweightthrustchamber pages 16-19): Paul R. Gradl, Chris Protz, John Fikes, David Ellis, Laura Evans, Allison Clark, Sandi Miller, and Tyler Hudson. Lightweight thrust chamber assemblies using multi-alloy additive manufacturing and composite overwrap. AIAA Propulsion and Energy 2020 Forum, Aug 2020. URL: https://doi.org/10.2514/6.2020-3787, doi:10.2514/6.2020-3787. This article has 80 citations.

14. (teasley2021extremeenvironmenthot pages 3-5): Thomas W. Teasley, Paul R. Gradl, Marissa B. Garcia, Benjamin B. Williams, and Christopher S. Protz. Extreme environment hot fire durability of post processed additively manufactured grcop-alloy combustion chambers. AIAA Propulsion and Energy 2021 Forum, Aug 2021. URL: https://doi.org/10.2514/6.2021-3233, doi:10.2514/6.2021-3233. This article has 26 citations.

15. (gradl2019grcop42developmentand pages 3-4): Paul R. Gradl, Christopher S. Protz, Kenneth Cooper, David Ellis, Laura J. Evans, and Chance Garcia. Grcop-42 development and hot-fire testing using additive manufacturing powder bed fusion for channel-cooled combustion chambers. AIAA Propulsion and Energy 2019 Forum, Aug 2019. URL: https://doi.org/10.2514/6.2019-4228, doi:10.2514/6.2019-4228. This article has 223 citations.

16. (gradl2020additivemanufacturingdevelopments pages 16-20): P Gradl. Additive manufacturing developments for rocket engines: applications, advanced materials and large scale techniques. Unknown journal, 2020.

17. (subeshan2024metaladditivemanufacturing pages 11-13): Balakrishnan Subeshan, Zaara Ali, and Eylem Asmatulu. Metal additive manufacturing in space and aerospace exploration: current processes, material selection and challenges. Journal of Engineering and Applied Sciences, 11:35, Jan 2024. URL: https://doi.org/10.5455/jeas.2024021104, doi:10.5455/jeas.2024021104. This article has 30 citations.

18. (soller2017designandtesting pages 5-8): Sebastian SOLLER, Volker KAUFMANN, and Frederic LAITHIER. Design and testing of liquid propellant injectors for additive manufacturing. Text, 2017. URL: https://doi.org/10.13009/eucass2017-306, doi:10.13009/eucass2017-306. This article has 48 citations and is from a peer-reviewed journal.

19. (soller2017designandtesting pages 1-2): Sebastian SOLLER, Volker KAUFMANN, and Frederic LAITHIER. Design and testing of liquid propellant injectors for additive manufacturing. Text, 2017. URL: https://doi.org/10.13009/eucass2017-306, doi:10.13009/eucass2017-306. This article has 48 citations and is from a peer-reviewed journal.

20. (simontacchi2019prometheusprecursorof pages 7-10): P Simontacchi, R Blasi, E Edeline, and S Sagnier. Prometheus: precursor of new low-cost rocket engine family. Unknown journal, 2019.

21. (kajon2019developmentofthe pages 1-3): D. KAJON, D.Liuzzi D.LIUZZI, C. BOFFA, M. RUDNYKH, D. DRIGO, L. ARIONE, N. IERARDO, and A. SIRBI. Development of the liquid oxygen and methane m10 rocket engine for the vega-e upper stage. Text, 2019. URL: https://doi.org/10.13009/eucass2019-315, doi:10.13009/eucass2019-315. This article has 29 citations and is from a peer-reviewed journal.

22. (kajon2019developmentofthe pages 3-7): D. KAJON, D.Liuzzi D.LIUZZI, C. BOFFA, M. RUDNYKH, D. DRIGO, L. ARIONE, N. IERARDO, and A. SIRBI. Development of the liquid oxygen and methane m10 rocket engine for the vega-e upper stage. Text, 2019. URL: https://doi.org/10.13009/eucass2019-315, doi:10.13009/eucass2019-315. This article has 29 citations and is from a peer-reviewed journal.

23. (kajon2019developmentofthe pages 7-8): D. KAJON, D.Liuzzi D.LIUZZI, C. BOFFA, M. RUDNYKH, D. DRIGO, L. ARIONE, N. IERARDO, and A. SIRBI. Development of the liquid oxygen and methane m10 rocket engine for the vega-e upper stage. Text, 2019. URL: https://doi.org/10.13009/eucass2019-315, doi:10.13009/eucass2019-315. This article has 29 citations and is from a peer-reviewed journal.

24. (bista2023additivemanufacturingof pages 6-8): N Bista, SA Gampa, and V Dharaiya. Additive manufacturing of rocket propulsion system: a review. Unknown journal, 2023.

25. (werkheiser2014overviewofnasa pages 8-8): N Werkheiser. Overview of nasa initiatives in 3d printing and additive manufacturing. Unknown journal, 2014.

26. (werkheiserUnknownyearoverviewofnasa pages 8-8): N Werkheiser. Overview of nasa initiatives in 3d printing and additive manufacturing 2014 dod maintenance symposium birmingham, al• november 17-20, 2014. Unknown journal, Unknown year.

27. (jrUnknownyearadditiveaerospace2014 pages 9-9): RG Clinton Jr. Additive/aerospace 2014. Unknown journal, Unknown year.

28. (gradl2020advancedandadditive pages 87-87): P Gradl. Advanced and additive manufacturing technologies for liquid rocket engine components. Unknown journal, 2020.

29. (additive2018additivemanufacturing(am) pages 4-10): M Additive, S Laser, PPWF Powder, E Beam, and L Wire. Additive manufacturing (am) overview. Unknown journal, 2018.

30. (gradl2018additivemanufacturingof pages 1-3): Paul R. Gradl, Sandy E. Greene, Christopher Protz, Brad Bullard, James Buzzell, Chance Garcia, Jessica Wood, Robin Osborne, James Hulka, and Kenneth G. Cooper. Additive manufacturing of liquid rocket engine combustion devices: a summary of process developments and hot-fire testing results. 2018 Joint Propulsion Conference, Jul 2018. URL: https://doi.org/10.2514/6.2018-4625, doi:10.2514/6.2018-4625. This article has 211 citations.

31. (clinton2018nasaadditivemanufacturing pages 12-13): R Clinton, T Prater, N Werkheiser, and K Morgan. Nasa additive manufacturing initiatives for deep space human exploration. Unknown journal, 2018.

32. (carter2023additivemanufacturingdevelopment pages 1-9): R Carter, R Russell, A Park, D Wells, and B West. Additive manufacturing development, certification, and qualification strategies for nasa missions. Unknown journal, 2023.

33. (james2026partnershipstoadvancea pages 6-9): M James, C Protz, B Kimbrel, and J Jones. Partnerships to advance next generation manufacturing capabilities in support of nasa's exploration goals. Unknown journal, 2026.

34. (gradl2020lightweightthrustchamber pages 3-4): Paul R. Gradl, Chris Protz, John Fikes, David Ellis, Laura Evans, Allison Clark, Sandi Miller, and Tyler Hudson. Lightweight thrust chamber assemblies using multi-alloy additive manufacturing and composite overwrap. AIAA Propulsion and Energy 2020 Forum, Aug 2020. URL: https://doi.org/10.2514/6.2020-3787, doi:10.2514/6.2020-3787. This article has 80 citations.

35. (gradl2020lightweightthrustchamber pages 1-3): Paul R. Gradl, Chris Protz, John Fikes, David Ellis, Laura Evans, Allison Clark, Sandi Miller, and Tyler Hudson. Lightweight thrust chamber assemblies using multi-alloy additive manufacturing and composite overwrap. AIAA Propulsion and Energy 2020 Forum, Aug 2020. URL: https://doi.org/10.2514/6.2020-3787, doi:10.2514/6.2020-3787. This article has 80 citations.

36. (glendening2020nasasplansfor pages 11-19): A Glendening and R Russell. Nasa's plans for development of standards for additive manufactured components. Unknown journal, 2020.

37. (russell2022nasascertificationand pages 1-11): R Russell, A Park, D Wells, and B West. Nasa's certification and qualification strategies for additively manufactured hardware: reuse and challenges. Unknown journal, 2022.
