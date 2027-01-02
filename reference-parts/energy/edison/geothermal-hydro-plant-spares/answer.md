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

Scope: geothermal energy (Utah FORGE and other DOE GTO projects: printed drill bits, PDC cutters and bit bodies,
downhole tools, packers, zonal isolation tools, sensor housings and high-temperature electronics housings, well
completion hardware, geothermal turbine blades, nozzles and valves; Fervo, Eavor, Sage, Quaise, Ormat, Toshiba,
Fuji Electric), hydropower (Pelton, Francis and Kaplan runners and buckets made or repaired by WAAM, laser DED or
hybrid manufacturing: Andritz, Voith, GE Vernova Hydro; cavitation repair), wind turbines (metal-printed parts in
nacelles or gearboxes, cast-part replacements), conventional power-plant spares and repairs (coal, gas and
combined-cycle boilers, feedwater and condensate pumps and impellers, valves, steam turbine parts; EPRI's additive
programs; Siemens Energy's spare-part printing at power plants; utilities such as Duke Energy, Southern Company,
Uniper, E.ON, Vattenfall, RWE, Enel, EDF thermal fleet, TVA), and electric grid hardware (switchgear parts, busbar
connectors, transformer cooling parts). Leave nuclear reactor parts out (another team covers fission and fusion),
but non-nuclear balance-of-plant parts at power stations are in scope.

## Catalog of Real, Named Additively Manufactured Parts in the Specified Energy Sectors

This report catalogs every specific, named additively manufactured (AM) or AM-enabled part identified across the in-scope energy sectors: geothermal, hydropower, wind, conventional power generation (gas turbines, combined-cycle, district heating, balance-of-plant), and electric grid hardware. Nuclear reactor parts are excluded per instructions. The summary table below is followed by per-part detail.

| Part name | Sector | OEM / supplier | AM process / machine | Material | Size / mass | Plant / location served | Status / date | Operating hours | Key savings / benefits |
|---|---|---|---|---|---|---|---|---|---|
| SGT-750 advanced burner swirler | Gas-turbine power | Siemens | Laser powder-bed fusion; machine model not published | Exact alloy not published | Not published | SGT-750 fleet; individual plants not published | Serial production and commercial service since 2013 | Fleet leader: 30,000 EOH by 2017 | Complex geometry reportedly manufacturable only by AM; quantitative part-count or cost saving not published (navrotsky2018industrializationandcurrent pages 2-4, navrotsky2018industrializationandcurrentb pages 7-9) |
| SGT-600/700/800 full-AM third-generation burner | Gas-turbine power | Siemens | Metal AM; specific machine and process not published in cited source | Exact alloy not published | Not published | SGT-700 installation at E.ON Philippsthal CCGT plant, Germany, in 2017; same burner family covers SGT-600/700/800 | Installed field trial / operational validation | More than 8,000 h at Philippsthal | Consolidated 13 machined parts and 18 welds into one part; 75% shorter lead time and 20% lower weight (runyon2021additivemanufactureanda pages 8-9, runyon2021additivemanufactureanda pages 6-8) |
| SGT-1000F pilot-burner head / fuel–air mixer | Gas-turbine power and district heat | Siemens; Materials Solutions | SLM; machine model not published | Proprietary Ni-based alloy; exact grade not published | Maximum geometric deviation reported as 0.2 mm; overall dimensions and mass not published | Unnamed Czech district-heating power station; SGT-1000F annular combustor uses 24 burners | Installed and field-validated by 2017 | More than 8,000 EOH | Replaced an investment casting; more accurate geometry and on-demand spare production; cost and lead-time numbers not published (navrotsky2018industrializationandcurrent pages 4-5, navrotsky2018industrializationandcurrent pages 7-9, navrotsky2018industrializationandcurrentb pages 5-7) |
| SGT-700/SGT-800 burner-tip repair | Gas-turbine power | Siemens; EOS machine architecture | SLM deposited directly on retained burner body; customized machine accommodates approximately 720 mm-high DLE burners | Exact deposited alloy not published | Burner height approximately 720 mm; repaired-tip dimensions and mass not published | Multiple unnamed SGT-700/800 plants | Qualified repair and fleet service since 2013 | Fleet leader exceeded 30,000 EOH; highest-cycling unit exceeded 500 starts | Replaces cutting, welding, and fitting a prefabricated tip; updates old burners to current configuration and extends component life; quantitative cost saving not published (navrotsky2018industrializationandcurrent pages 2-4, navrotsky2018industrializationandcurrent pages 4-5, navrotsky2018industrializationandcurrentb pages 2-4) |
| Fire-protection pump impeller | Non-nuclear balance of plant | Siemens for Krško Nuclear Power Plant | Reverse engineering by CT/X-ray tomography followed by metal AM at Finspång, Sweden; machine/process not published | Metallic alloy; exact grade not published | Not published | Fire-protection pump, Krško Nuclear Power Plant, Slovenia | Qualified and installed; reported in 2018 | Not published | Replaced an obsolete impeller dating from plant commissioning; digital-twin route avoided unavailable legacy tooling; testing indicated properties superior to the original (navrotsky2018industrializationandcurrentb pages 5-7) |
| GTOP7 row-1 AM guide vanes for two SGT6-5000F units | Combined-cycle gas-turbine power | Power Systems Manufacturing, EPRI and Vistra | Powder-bed fusion route; study evaluates LBPBF and EBPBF, but production route for installed vanes is not explicitly published | ABD900-AM nickel-base superalloy | Not published | Vistra Ontelaunee Energy Center, Pennsylvania, USA | Installed upgrade; in service by 2023 | More than 25,000 h; planned life approximately 32,000 h | Advanced internal cooling enabled about 10 MW additional gas-turbine output plus 4 MW steam-turbine output and approximately 2.5% plant-efficiency improvement (bridges2023optionsforimproving pages 1-2, bridges2023optionsforimproving pages 9-9) |
| SGT-800 AM burners for hydrogen-fuel testing | CHP / hydrogen-ready gas turbine | Siemens and Göteborg Energi | Metal AM; process and machine not published | Exact alloy not published | Not published | Rya CHP plant, Gothenburg, Sweden | Installed for operational validation in December 2019 | Not published | Supported testing of hydrogen-containing fuels and fuel-flexible combustion; quantitative savings not published (runyon2021additivemanufactureanda pages 8-9) |
| SGT-600 AM burner tips for high-hydrogen process gas | Industrial CHP / hydrogen-rich fuel | Siemens and Braskem | Metal AM with enhanced burner-tip cooling; process and machine not published | Exact alloy not published | Not published | Braskem industrial site, Brazil; two SGT-600 units | Planned/qualification program reported for operation by 2021; subsequent service status not established in cited source | Not published | Designed for process gas containing up to 60% hydrogen; AM improves burner-tip cooling; cost and efficiency gains not published (runyon2021additivemanufactureanda pages 8-9) |
| Closed-vane KSB replacement impeller for centrifugal pump P | Chemical/process-energy balance of plant | Dow Chemical Ibérica; Voxeljet; Barcelona foundry | Indirect AM: Voxeljet VX1000 binder-jet silica-sand mould, 460 × 300 µm layers; casting, machining, polishing, solution treatment at 1100 °C for 90 min, water quench | EN 1.4408 / AISI 316 cast stainless steel | 206 mm diameter; approximately 68 mm high; 4.03 kg | Polyol/polyglycol plant, Tarragona, Spain | In plant service from 30 October 2020 through April 2021 | Approximately six months of monitored production service | Operationally matched original: 9.34 versus 9.41 A and 3.97 versus 3.99 bar at 500 cSt; mould printed in 7 h 48 min; enabled obsolete-spare reproduction (hernandez2022fabricationofa pages 1-2, hernandez2022fabricationofa pages 4-6, hernandez2022fabricationofa pages 2-4, hernandez2022fabricationofa pages 6-10) |
| Ti-6Al-4V impeller for centrifugal pump O | Chemical/process-energy balance of plant | Dow Chemical Ibérica; printing supplier not identified | SLM on Renishaw RenAM 500 series; 2,056 × 60 µm layers; argon; heat treatment, machining, penetrant inspection and balancing to ISO 1940 | Ti-6Al-4V | 2.990 kg; overall dimensions not published | Dow Tarragona plant, Spain | Installed 16 June 2022 | Not published | 43% lighter than original SIHI impeller; build lasted 40 h 37 min 36 s; dimensional tolerances reported as 0.025–0.05 mm (hernandez2023technicalandeconomic pages 82-88) |
| Auto Indexer geothermal downhole vane-motor rotor | Geothermal drilling | ORNL and Sandia National Laboratories | LPBF on AddUp FormUp 350; post-machined and nitrided | Gas-atomized 18Ni300 maraging steel | Dimensions/mass not published; printed masses within 1.6% of CAD values | Sandia geothermal drilling-tool development program; no field well identified | Development prototype / dynamometer testing planned in 2021 | No field hours published | Topology optimization reduced polar moment of inertia by nearly 50% while retaining torque stiffness; target hardness approximately 60 HRC and yield strength above 100 ksi (polsky2021geothermaladditivemanufacturing pages 1-14, polsky2021additivemanufacturingcase pages 1-3) |
| Replacement hydropower turbine runner for rural hospital | Hydropower | Supplier/OEM not published | Indirect AM: binder-jet 3D-printed sand casting mould; casting process and printer not published | Cast metal grade not published | Not published | Rural hospital in Ethiopia | Replacement part produced; installation/service duration not published | Not published | One-piece printed internal mould completed in about 5 h and reportedly cost 75% less than the conventional mould route (kurup2018analysisofsupply pages 39-42) |
| Low-head turbine runner, draft tube and inlet thimble | Hydropower | Cadens | Large-format polymer-composite AM; machine model not published | Carbon-fiber-reinforced ABS | Not published | Unnamed low-head hydropower installation | Components installed; date and service duration not published | Not published | Enabled rapid integrated manufacture of runner and water-passage components; quantitative cost, weight and efficiency gains not published (musa2023advancedmanufacturingand pages 46-50) |
| Thirteen-metre wind-turbine blade mould | Wind-energy tooling | ORNL and TPI Composites | BAAM / large-area extrusion AM; 16 printed sections assembled in a steel frame, with integrated heating channels | Carbon-fiber-reinforced thermoplastic; exact polymer grade not published | 13 m long; mass not published | Wind-blade manufacturing development based on a Sandia blade design; no operating turbine served directly | Tooling demonstration / prototype blade production | Not applicable | Eliminated the conventional plug and integrated heating passages; modeled AM-mould cost ranged from approximately $422,000–$1.058 million short-term and potentially $284,000 with mature production (dutta2020engineeringandeconomic pages 31-34, mann2017thecurrentstate pages 8-10, tuzemen2026shapingthefuture pages 11-11) |
| Hollow stainless-steel wind-turbine blade prototype | Wind-energy component development | ADDere | Large-scale laser wire/metal deposition with closed-loop in-situ monitoring; machine model not published | Stainless steel; exact grade not published | 5 ft 11 in tall; 20 in wide; 0.5 mm walls; 135 lb (61.2 kg) | Prototype only; no turbine or wind farm identified | Development demonstrator; single 30 h build | No service hours | Demonstrated one-piece manufacture of a large hollow blade; production savings and structural qualification not published (dutta2020engineeringandeconomic pages 31-34) |
| GIS-ELK-04/145 kV aluminum component candidates | Electric-grid switchgear | Hitachi Energy | Feasibility routes: AlSi10Mg SLM/PBF or aluminum-5XXX DED plus heat treatment and machining; no production machine selected | Candidate AlSi10Mg or 5XXX aluminum; conventional parts use 6061/6063 | Example candidates: 0.767, 0.554, 0.370 and 0.040 kg; economic threshold approximately 12–13 kg | GIS-ELK-04/145 kV gas-insulated switchgear product | Feasibility study only in 2024; no specific component demonstrated or installed | None | More than 1,500 aluminum parts screened; potential delivery reduction from 3–6 months to about two weeks for prototypes/spares, but production AM was judged uneconomic and over 90% of candidates required post-processing (naeini2024evaluationofadditive pages 3-6, naeini2024evaluationofadditive pages 9-10, naeini2024evaluationofadditive pages 10-12, naeini2024evaluationofadditive pages 2-3) |


*Table: Summary of specific AM parts and closely related AM-enabled castings or tooling documented across geothermal, hydropower, wind, conventional power, and grid applications. Entries explicitly distinguish installed hardware from prototypes, planned trials, and feasibility-only candidates.*

---

## Detailed Part Descriptions

### 1. Siemens SGT-750 Advanced Burner Swirler

**Part and OEM:** Advanced burner swirler for the Siemens SGT-750 industrial gas turbine. The design is so geometrically complex that AM was described as the only manufacturing technology capable of producing it (navrotsky2018industrializationandcurrenta pages 1-2, navrotsky2018industrializationandcurrent pages 1-2).

**Subsystem and function:** The swirler sits inside the combustion system and mixes fuel and air to stabilize the flame. It connects to the burner assembly within the annular combustion chamber.

**Process and material:** Manufactured by selective laser melting (SLM). The exact alloy grade and machine model are not published in the cited sources (navrotsky2018industrializationandcurrent pages 2-4, navrotsky2018industrializationandcurrentb pages 7-9).

**Size and mass:** Not published.

**Savings:** The swirler could not be produced by any conventional method, making AM an enabling rather than cost-saving technology. Lead-time and part-count benefits are stated qualitatively but not quantified (navrotsky2018industrializationandcurrenta pages 1-2).

**Performance requirements:** Industrial gas turbine combustion environment; exact temperatures and pressures not published.

**Qualification:** Siemens internal qualification. The fleet leader had accumulated 30,000 equivalent operating hours (EOH) by 2017 (navrotsky2018industrializationandcurrent pages 7-9, navrotsky2018industrializationandcurrentb pages 7-9).

**Status:** Serial production and commercial service since the SGT-750 market entry in 2013 (navrotsky2018industrializationandcurrenta pages 1-2, navrotsky2018industrializationandcurrentb pages 7-9).

**Sources:** Navrotsky et al. (2018), ASME Turbo Expo paper; no DOI available for the conference proceedings version. Figures in the paper show the swirler geometry (navrotsky2018industrializationandcurrent pages 2-4, navrotsky2018industrializationandcurrentb pages 7-9).

---

### 2. Siemens SGT-600/700/800 Full AM Third-Generation Burner

**Part and OEM:** Complete additively manufactured burner for the SGT-600, SGT-700, and SGT-800 industrial gas turbines, produced by Siemens. The conventional third-generation burner comprised 13 machined parts joined by 18 welds with an external pilot-gas feed line (runyon2021additivemanufactureanda pages 8-9, runyon2021additivemanufactureanda pages 6-8).

**Subsystem and function:** The burner is the primary fuel–air mixing and flame-stabilization component in the combustion system. It connects to the combustion chamber and fuel supply.

**Process and material:** Metal AM (SLM-based); the specific machine model and alloy grade are not published in the cited sources (runyon2021additivemanufactureanda pages 8-9).

**Size and mass:** Not published, but the AM version is reported as 20% lighter than the conventional burner (runyon2021additivemanufactureanda pages 8-9).

**Savings:** Consolidated 13 parts and 18 welds into a single component; 75% reduction in lead time; 20% weight reduction (runyon2021additivemanufactureanda pages 8-9).

**Performance requirements:** Gas turbine combustion environment. The SGT-700 at E.ON's Philippsthal combined-cycle gas turbine plant operated successfully for more than 8,000 hours after installation in 2017 (runyon2021additivemanufactureanda pages 8-9).

**Qualification and field experience:** In December 2019, Siemens partnered with Göteborg Energi to install an SGT-800 with AM burners at the Rya CHP plant in Sweden for hydrogen-fuel testing (runyon2021additivemanufactureanda pages 8-9). Separately, Braskem planned two SGT-600s in Brazil with AM burner tips designed for process gas containing up to 60% hydrogen by 2021 (runyon2021additivemanufactureanda pages 8-9).

**Status:** Installed and operational; dates from 2017 (Philippsthal) and 2019 (Rya CHP).

**Sources:** Runyon et al. (2021), conference paper on AM and gas turbine combustors (runyon2021additivemanufactureanda pages 8-9, runyon2021additivemanufactureanda pages 6-8).

---

### 3. Siemens SGT-1000F Pilot-Burner Head (Fuel–Air Mixer)

**Part and OEM:** Pilot-burner head for the SGT-1000F industrial gas turbine, manufactured by Siemens and Materials Solutions (a Siemens business) (navrotsky2018industrializationandcurrent pages 4-5, navrotsky2018industrializationandcurrenta pages 4-5).

**Subsystem and function:** The pilot-burner head is a fuel–air mixer for the pilot flame within the annular combustion chamber. The SGT-1000F uses 24 burners (navrotsky2018industrializationandcurrent pages 4-5).

**Process and material:** SLM. The material is a nickel-based alloy; the exact grade is not published but was noted as a material with an AM process specifically developed by Materials Solutions (navrotsky2018industrializationandcurrent pages 4-5, navrotsky2018industrializationandcurrenta pages 4-5).

**Size and mass:** The printed component showed a maximum geometric deviation of 0.2 mm relative to the design intent, outperforming the investment casting it replaced. Overall dimensions and mass are not published (navrotsky2018industrializationandcurrent pages 4-5, navrotsky2018industrializationandcurrenta pages 4-5).

**Savings:** Replaced a conventionally investment-cast component. The "spare parts on demand" concept reduced dependency on casting tooling and legacy supply chains (navrotsky2018industrializationandcurrent pages 7-9, navrotsky2018industrializationandcurrentb pages 7-9).

**Performance requirements:** Operates in a mature combustion system for industrial power generation and fossil power plants (navrotsky2018industrializationandcurrent pages 4-5).

**Qualification:** Siemens qualification process. The fleet leader had accumulated more than 8,000 EOH by 2017, with no indications reported at the first minor hot-gas-path inspection (navrotsky2018industrializationandcurrentb pages 7-9, navrotsky2018industrializationandcurrentb pages 5-7).

**Status:** Installed and operational at an unnamed district-heating power station in the Czech Republic (navrotsky2018industrializationandcurrenta pages 1-2, navrotsky2018industrializationandcurrentb pages 1-2).

**Sources:** Navrotsky et al. (2018) (navrotsky2018industrializationandcurrent pages 4-5, navrotsky2018industrializationandcurrentb pages 7-9, navrotsky2018industrializationandcurrentb pages 5-7).

---

### 4. Siemens SGT-700/SGT-800 SLM Burner-Tip Repair

**Part and OEM:** Burner tips for SGT-700 and SGT-800 gas turbines, repaired in-situ by Siemens using SLM. The damaged portion (typically caused by thermomechanical fatigue and oxidation on the combustion-chamber face) is machined away, and a new tip is printed directly onto the retained burner body (navrotsky2018industrializationandcurrent pages 2-4, navrotsky2018industrializationandcurrentb pages 2-4).

**Subsystem and function:** The burner tip is the downstream end of the burner assembly exposed to the combustion chamber.

**Process and material:** Selective laser melting on a customized machine based on EOS GmbH architecture. The process chamber, z-axis, and powder handling were redesigned to accommodate DLE burners approximately 720 mm tall. The deposited alloy is not published (navrotsky2018industrializationandcurrent pages 2-4, tepylo2019laser‐basedadditivemanufacturing pages 27-31).

**Size and mass:** Burner height approximately 720 mm; repaired-tip dimensions not published (navrotsky2018industrializationandcurrent pages 2-4).

**Savings:** Replaces the conventional repair approach of cutting off the tip and welding or fitting a prefabricated replacement. Enables updating older burner variants to the latest design standard and extends component life (navrotsky2018industrializationandcurrent pages 2-4, navrotsky2018industrializationandcurrent pages 4-5).

**Qualification:** Introduced in 2013 as Siemens' first SLM deployment in gas-turbine repair. By 2017 the fleet leader exceeded 30,000 EOH and the highest-cycling unit exceeded 500 start/stop cycles. Laboratory NDT and destructive examinations found examined burners in excellent condition. SLM repair became Siemens' first-choice burner-repair method (navrotsky2018industrializationandcurrent pages 4-5).

**Status:** Qualified fleet-wide repair; in serial service since 2013 (navrotsky2018industrializationandcurrent pages 2-4, navrotsky2018industrializationandcurrent pages 4-5).

**Sources:** Navrotsky et al. (2018); Tepylo et al. (2019) doi:10.1002/adem.201900617 (navrotsky2018industrializationandcurrent pages 2-4, tepylo2019laser‐basedadditivemanufacturing pages 27-31).

---

### 5. Siemens Fire-Protection Pump Impeller, Krško Nuclear Power Plant

**Part and OEM:** A metallic pump impeller for the fire-protection system, designed, reverse-engineered, and 3D-printed by Siemens at its Finspång, Sweden facility (navrotsky2018industrializationandcurrentb pages 5-7).

**Subsystem and function:** Impeller for a fire-protection pump that operates continuously in rotation. Part of the balance-of-plant fire-protection system at Krško Nuclear Power Plant in Slovenia (not a reactor component) (navrotsky2018industrializationandcurrentb pages 5-7).

**Process and material:** The original part was digitized using X-ray tomography, converted into a digital twin, digitally repaired, and then additively manufactured. The exact AM process and alloy are not published (navrotsky2018industrializationandcurrenta pages 1-2, navrotsky2018industrializationandcurrentb pages 5-7).

**Size and mass:** Not published.

**Savings:** Replaced an original impeller in continuous service since plant commissioning in 1981. The legacy tooling was no longer available, making AM the only practical route for reproduction (navrotsky2018industrializationandcurrentb pages 5-7).

**Performance requirements:** Continuous-duty rotational service in a fire-protection pump.

**Qualification:** Extensive testing including independent material testing and CT scanning. The 3D-printed material properties were stated as superior to those of the original part (navrotsky2018industrializationandcurrentb pages 5-7).

**Status:** Qualified, installed, and operating. Reported as the first successful installation of a 3D-printed commercial part in a nuclear power station (balance-of-plant) (navrotsky2018industrializationandcurrenta pages 1-2, navrotsky2018industrializationandcurrentb pages 5-7).

**Sources:** Navrotsky et al. (2018) (navrotsky2018industrializationandcurrentb pages 5-7).

---

### 6. PSM/EPRI/Vistra GTOP7 Row-1 AM Guide Vanes for SGT6-5000F

**Part and OEM:** Additively manufactured row-1 (R1) hot-section guide vanes, designed and supplied by Power Systems Manufacturing (PSM) as part of their GTOP7 upgrade package, in collaboration with EPRI and Vistra Energy (bridges2023optionsforimproving pages 1-2).

**Subsystem and function:** The R1 vane is a first-row stationary guide vane in the turbine hot section. It features improved internal cooling designs that lower component temperatures and enable higher firing and exhaust temperatures (bridges2023optionsforimproving pages 1-2).

**Process and material:** ABD®900-AM nickel-base superalloy, a highly printable alloy with approximately 35% γ′ volume fraction. The study evaluated both laser powder bed fusion (LBPBF) and electron beam powder bed fusion (EBPBF). A super-solvus heat treatment improved creep-rupture strength by approximately 3× for LBPBF material. Longitudinal EBPBF material with columnar grains matched cast IN939 in creep strength (bridges2023optionsforimproving pages 1-2, bridges2023optionsforimproving pages 9-9).

**Size and mass:** Not published.

**Savings:** The installation produced approximately 10 MW additional gas-turbine output and about 4 MW additional steam-turbine output, totaling roughly 14 MW and approximately 2.5% plant-efficiency improvement (bridges2023optionsforimproving pages 1-2).

**Performance requirements:** F-class combined-cycle gas-turbine hot section; temperatures and pressures comparable to conventional F-class operation.

**Qualification:** EPRI-supported qualification. The vanes had operated for more than 25,000 hours and were approaching the planned 32,000-hour life at the time of reporting (bridges2023optionsforimproving pages 1-2, bridges2023optionsforimproving pages 9-9).

**Status:** Installed and in service at Vistra's Ontelaunee Energy Center, Pennsylvania, USA, on two Siemens SGT6-5000F combined-cycle units (bridges2023optionsforimproving pages 1-2).

**Sources:** Bridges et al. (2023), ASME Turbo Expo GT2023-102648, doi:10.1115/gt2023-102648 (bridges2023optionsforimproving pages 1-2, bridges2023optionsforimproving pages 9-9).

---

### 7. Dow Chemical BJ Sand-Cast SS316 Pump Impeller (Tarragona)

**Part and OEM:** Closed-vane centrifugal pump impeller, reverse-engineered from an original KSB impeller, for centrifugal pump P at Dow Chemical Ibérica's polyol/polyglycol plant in Tarragona, Spain (hernandez2022fabricationofa pages 1-2, hernandez2022fabricationofa pages 4-6).

**Process and material:** Indirect AM: a silica-sand mold was binder-jet 3D-printed on a Voxeljet VX1000 (460 layers at 300 µm, 7 h 48 min print time, epoxy-infiltrated). The impeller was then cast in EN 1.4408 / AISI 316 stainless steel at a Barcelona foundry, followed by heat treatment (1100 °C austenization for 90 min, water quench), machining, and polishing (hernandez2022fabricationofa pages 4-6, hernandez2022fabricationofa pages 2-4, hernandez2022fabricationofa pages 6-10).

**Size and mass:** 206 mm diameter, approximately 68 mm tall, 4.03 kg finished weight. Brinell hardness 183 ± 5 (hernandez2022fabricationofa pages 1-2, hernandez2022fabricationofa pages 6-10).

**Savings:** Enabled reproduction of a spare part without legacy casting patterns. Mold printed in under 8 hours (hernandez2022fabricationofa pages 4-6).

**Performance:** In plant service from 30 October 2020 through April 2021. At 500 cSt product viscosity, average current was 9.34 A versus 9.41 A for the original; pump pressure was 3.97 bar versus 3.99 bar (hernandez2022fabricationofa pages 1-2, hernandez2022fabricationofa pages 10-15).

**Qualification:** Metallography showed austenitic matrix with 6.3% ferritic phase and no carbide precipitation. Dynamic balancing met ISO 1940/1 grade G 2.5 at 3000 rpm (hernandez2022fabricationofa pages 6-10).

**Sources:** Hernández and Fragoso (2022), Applied Sciences 12:3539, doi:10.3390/app12073539 (hernandez2022fabricationofa pages 1-2, hernandez2022fabricationofa pages 4-6, hernandez2022fabricationofa pages 6-10).

---

### 8. Dow Chemical SLM Ti-6Al-4V Pump Impeller (Tarragona)

**Part and OEM:** Centrifugal pump impeller for pump O at Dow Chemical Ibérica's Tarragona plant, printed as a lightweight replacement for a conventional SIHI impeller (hernandez2023technicalandeconomic pages 82-88).

**Process and material:** SLM on a Renishaw RenAM 500 series; 2,056 layers at 60 µm; argon atmosphere; followed by heat treatment, machining, liquid-penetrant testing, and dynamic balancing per ISO 1940 at 750 rpm (hernandez2023technicalandeconomic pages 82-88).

**Size and mass:** 2.990 kg printed weight, 43% lighter than the original SIHI impeller. Dimensional tolerances of 0.025–0.05 mm achieved. Build time 40 h 37 min 36 s (hernandez2023technicalandeconomic pages 82-88).

**Status:** Installed 16 June 2022 (hernandez2023technicalandeconomic pages 82-88).

**Sources:** Hernández (2023), doctoral thesis, Universitat Rovira i Virgili (hernandez2023technicalandeconomic pages 82-88).

---

### 9. ORNL/Sandia Auto-Indexer Vane-Motor Rotor (Geothermal Downhole)

**Part and OEM:** Topology-optimized rotor for a geothermal downhole auto-indexing drilling motor, designed by Oak Ridge National Laboratory and Sandia National Laboratories under DOE's Geothermal Technologies Office program (polsky2021geothermaladditivemanufacturing pages 1-14, polsky2021additivemanufacturingcase pages 1-3).

**Subsystem and function:** The rotor is part of a vane-motor power-generation section in an elastomer-free, high-temperature, low-torque percussive drilling tool. The motor drives hammering elements that produce discrete rotational indexing at the drill bit (polsky2021additivemanufacturingcase pages 1-3).

**Process and material:** Laser powder bed fusion on an AddUp FormUp 350; gas-atomized 18Ni300 maraging steel; post-machined and nitrided. Target hardness approximately 60 HRC at impacting surfaces and yield strength above 100 ksi (polsky2021geothermaladditivemanufacturing pages 1-14).

**Size and mass:** Specific dimensions not published. Printed masses were within 1.6% of solid-model values (polsky2021geothermaladditivemanufacturing pages 1-14).

**Savings:** Topology optimization achieved nearly 50% reduction in polar moment of inertia while retaining sufficient rotational stiffness for torque transmission. The resulting geometry could not be produced by conventional manufacturing (polsky2021additivemanufacturingcase pages 1-3).

**Status:** Development prototype manufactured; dynamometer testing planned on a Sandia Magtrol 4PB15 as of 2021. No field well deployment reported (polsky2021geothermaladditivemanufacturing pages 1-14, polsky2021additivemanufacturingcase pages 1-3).

**Sources:** Polsky et al. (2021), Geothermal Rising Conference 2021, doi:10.2172/1888139; Polsky et al. (2021) ORNL Final Report, doi:10.2172/1778076 (polsky2021geothermaladditivemanufacturing pages 1-14, polsky2021additivemanufacturingcase pages 1-3).

---

### 10. ORNL/Sandia Geothermal Downhole Tool Part Set (17 Parts Evaluated)

A broader ORNL/Sandia techno-economic study evaluated 17 representative geothermal downhole-tool parts from two drilling motor assemblies, a seismic monitoring tool, and a logging tool. Parts designated M1–M4, A1–A6, C1–C5, and F1–F2 were assessed for SLM and DED manufacturability. Materials included SS 17-4, 316, 316L, 4140, 8620, Nitronic 60, 6061-T6 aluminum, brass, Ti-6Al-4V, IN 625, and IN 718 AM. Part M1 was described as an SS 4140 tube approximately 5 in. OD × 0.75 in. wall × 23 in. tall. DED was less expensive than conventional manufacturing for 9 of 17 parts (single-part runs), and SLM was cheaper for 13 of 17 when economy-of-scale factors were included (polsky2021studyofadditive pages 10-12, polsky2020studyofadditive pages 2-4, price2021atechnoeconomicframework pages 5-7, price2021atechnoeconomicframework pages 3-5). These remained desk studies and techno-economic analyses rather than fabricated, fielded parts.

**Sources:** Price et al. (2021), Journal of Manufacturing Processes 72:458–468, doi:10.1016/j.jmapro.2021.10.028 (price2021atechnoeconomicframework pages 5-7, price2021atechnoeconomicframework pages 3-5); Polsky et al. (2021) doi:10.2172/1778076 (polsky2021studyofadditive pages 10-12).

---

### 11. Replacement Hydropower Turbine Runner (Ethiopian Hospital)

**Part:** A replacement turbine runner for a micro-hydropower installation at a rural hospital in Ethiopia (kurup2018analysisofsupply pages 39-42).

**Process:** Indirect AM: a binder-jet 3D-printed sand-casting mold produced the internal geometry as one piece, avoiding laborious conventional core production. The mold was completed in approximately 5 hours and was reported to be 75% cheaper than the conventional alternative (kurup2018analysisofsupply pages 39-42). The casting material and printer are not published.

**Status:** Replacement part produced; installation and service duration not documented in the cited source (kurup2018analysisofsupply pages 39-42).

**Sources:** Kurup et al. (2018), NREL/DOE, doi:10.2172/1459341 (kurup2018analysisofsupply pages 39-42).

---

### 12. Cadens Low-Head Hydropower Polymer-Composite Runner and Water Passage

**Part:** Turbine runner, draft tube, and inlet thimble for a low-head hydropower installation, manufactured by Cadens using large-format polymer-composite AM (carbon-fiber-reinforced ABS) (musa2023advancedmanufacturingand pages 46-50).

**Status:** Components were incorporated into a low-head hydropower installation. These are polymer-composite, not metal, parts. No metal AM hydropower runner in service was identified in the accessible literature, though DOE/ORNL reports identify DED-manufactured wicket gates, shafts, and complete runners as promising but not-yet-adopted targets (musa2023advancedmanufacturingand pages 44-46).

**Sources:** Musa et al. (2023), ORNL, doi:10.2172/1960692 (musa2023advancedmanufacturingand pages 46-50).

---

### 13. ORNL/TPI Composites 13-Meter Wind-Turbine Blade Mold (BAAM)

**Part:** A 13-meter wind-turbine blade mold produced by ORNL's Big Area Additive Manufacturing (BAAM) system in collaboration with TPI Composites, based on a Sandia blade design (dutta2020engineeringandeconomic pages 31-34, mann2017thecurrentstate pages 8-10).

**Process and material:** BAAM large-area extrusion AM using carbon-fiber-reinforced thermoplastic. The mold was assembled from 16 printed sections mounted into a steel frame and incorporated integrated heating channels, eliminating the conventional plug and much of the manual heating-wire installation (dutta2020engineeringandeconomic pages 31-34, mann2017thecurrentstate pages 8-10).

**Size:** 13 m in length (mann2017thecurrentstate pages 8-10).

**Savings:** Modeled AM-mold cost ranged from approximately $422,000–$1,058,000 short-term and potentially $284,000 with mature production. The conventional plug-and-fiberglass mold route for prototypes can cost millions of dollars (mann2017thecurrentstate pages 8-10).

**Status:** Tooling demonstration completed; prototype blades produced. This is manufacturing tooling, not an installed metal turbine part (tuzemen2026shapingthefuture pages 11-11).

**Sources:** Mann et al. (2017), NREL/ORNL, doi:10.2172/1415918 (mann2017thecurrentstate pages 8-10); Dutta et al. (2020) doi:10.31224/osf.io/ezu9w (dutta2020engineeringandeconomic pages 31-34).

---

### 14. ADDere Stainless-Steel Wind-Turbine Blade Prototype

**Part:** A large hollow stainless-steel wind-turbine blade demonstrator produced by ADDere (Wisconsin, USA) using large-scale laser wire/metal deposition with closed-loop in-situ monitoring (dutta2020engineeringandeconomic pages 31-34).

**Size and mass:** 5 ft 11 in (1.80 m) tall, 20 in (0.51 m) wide, 0.5 mm wall thickness, 135 lb (61.2 kg). Built in a single 30-hour run (dutta2020engineeringandeconomic pages 31-34).

**Status:** Development demonstrator only; no turbine or wind farm installation (dutta2020engineeringandeconomic pages 31-34).

**Sources:** Dutta et al. (2020) doi:10.31224/osf.io/ezu9w (dutta2020engineeringandeconomic pages 31-34).

---

### 15. Hitachi Energy GIS-ELK-04/145 kV Aluminum Components (Feasibility Study)

**Part:** More than 1,500 aluminum components in Hitachi Energy's GIS-ELK-04/145 kV gas-insulated high-voltage switchgear were evaluated for AM feasibility. No specific component was actually produced (naeini2024evaluationofadditive pages 3-6, naeini2024evaluationofadditive pages 9-10, naeini2024evaluationofadditive pages 1-2, naeini2024evaluationofadditive pages 10-12, naeini2024evaluationofadditive pages 2-3).

**Process:** Candidate routes include AlSi10Mg powder bed fusion (SLM at ~$0.8/g) and aluminum 5XXX DED with post heat treatment and machining (naeini2024evaluationofadditive pages 3-6, naeini2024evaluationofadditive pages 9-10).

**Findings:** AM was judged uneconomic for production-line GIS parts due to simple-to-medium geometric complexity, large sizes, stringent electrical/mechanical requirements, threading, sealing, and absence of AM-specific high-voltage standards. However, AM could be useful for spare-part prototyping and R&D (parts up to ~12–13 kg), potentially reducing delivery from 3–6 months to approximately two weeks (naeini2024evaluationofadditive pages 10-12). Over 90% of evaluated components required post-printing machining, threading, or surface-finish improvement (naeini2024evaluationofadditive pages 9-10).

**Status:** Feasibility study only (2024); no deployed parts (naeini2024evaluationofadditive pages 1-2).

**Sources:** Naeini and Sekula (2024), Applied Sciences 14:6237, doi:10.3390/app14146237 (naeini2024evaluationofadditive pages 3-6, naeini2024evaluationofadditive pages 9-10, naeini2024evaluationofadditive pages 10-12).

---

## Key Observations

1. **Conventional gas-turbine power generation dominates the installed-parts count.** Siemens Energy's program is the most mature, with SLM burner-tip repair in fleet-wide serial service since 2013, the SGT-750 swirler in serial production since 2013, and full AM burners for the SGT-600/700/800 family installed at named plants (E.ON Philippsthal, Göteborg Energi Rya CHP) (navrotsky2018industrializationandcurrent pages 2-4, runyon2021additivemanufactureanda pages 8-9). The PSM/EPRI/Vistra R1 AM guide vanes represent the most advanced hot-section AM component in a combined-cycle plant, with more than 25,000 field hours and a measurable 14 MW output gain (bridges2023optionsforimproving pages 1-2).

2. **Geothermal AM is at the development stage.** ORNL and Sandia manufactured a topology-optimized downhole motor rotor in 18Ni300 maraging steel on an AddUp FormUp 350, and analyzed 17 additional parts techno-economically, but no geothermal-specific AM parts have been reported as deployed downhole (polsky2021geothermaladditivemanufacturing pages 1-14, polsky2021studyofadditive pages 10-12).

3. **Hydropower metal AM is nascent.** DOE/ORNL studies identify DED-fabricated wicket gates, shafts, and runners as high-potential targets, but wide adoption has not occurred; the only documented installed components are polymer-composite (Cadens) and indirect-AM sand-cast runners (Ethiopian hospital) (musa2023advancedmanufacturingand pages 46-50, kurup2018analysisofsupply pages 39-42, musa2023advancedmanufacturingand pages 44-46). Published literature on specific Andritz, Voith, or GE Vernova Hydro WAAM/DED-repaired Pelton or Francis runners was not accessible through the sources searched. Industry trade reporting suggests these activities exist, but peer-reviewed or DOE-report-level documentation with geometry, alloy, and service data was not found.

4. **Wind-energy metal AM is limited to tooling and prototypes.** The most documented example is the ORNL/TPI Composites 13-meter BAAM blade mold. No specific metal parts for nacelles or gearboxes were found installed in operating wind turbines (dutta2020engineeringandeconomic pages 31-34, mann2017thecurrentstate pages 8-10).

5. **Electric grid AM is at the feasibility-study stage.** Hitachi Energy screened over 1,500 GIS aluminum parts but concluded AM was uneconomic for production, though promising for spare parts and prototyping (naeini2024evaluationofadditive pages 9-10, naeini2024evaluationofadditive pages 10-12).

6. **Balance-of-plant pump impellers** produced via binder-jet sand-cast (SS316) and direct SLM (Ti-6Al-4V) methods have been installed and operated at Dow Chemical Ibérica's Tarragona facility and at the Krško nuclear power plant (fire protection), demonstrating the AM spare-parts use case for chemical-process and power-plant pumps (hernandez2022fabricationofa pages 1-2, hernandez2023technicalandeconomic pages 82-88, navrotsky2018industrializationandcurrentb pages 5-7).

Where specific data items (alloy grades, dimensions, standard codes) are marked "not published," this reflects the state of the publicly available literature rather than the absence of the data within the OEMs' internal records.

References

1. (navrotsky2018industrializationandcurrent pages 2-4): V Navrotsky, S Piegert, and O Andersson. Industrialization and current field experience of additively manufactured gas turbine components. Unknown journal, 2018.

2. (navrotsky2018industrializationandcurrentb pages 7-9): V Navrotsky, S Piegert, and O Andersson. Industrialization and current field experience of additively manufactured gas turbine components. Unknown journal, 2018.

3. (runyon2021additivemanufactureanda pages 8-9): J Runyon, I Psomoglou, R Kahraman, and A Jones. Additive manufacture and the gas turbine combustor: challenges and opportunities to enable low-carbon fuel flexibility. Unknown journal, 2021.

4. (runyon2021additivemanufactureanda pages 6-8): J Runyon, I Psomoglou, R Kahraman, and A Jones. Additive manufacture and the gas turbine combustor: challenges and opportunities to enable low-carbon fuel flexibility. Unknown journal, 2021.

5. (navrotsky2018industrializationandcurrent pages 4-5): V Navrotsky, S Piegert, and O Andersson. Industrialization and current field experience of additively manufactured gas turbine components. Unknown journal, 2018.

6. (navrotsky2018industrializationandcurrent pages 7-9): V Navrotsky, S Piegert, and O Andersson. Industrialization and current field experience of additively manufactured gas turbine components. Unknown journal, 2018.

7. (navrotsky2018industrializationandcurrentb pages 5-7): V Navrotsky, S Piegert, and O Andersson. Industrialization and current field experience of additively manufactured gas turbine components. Unknown journal, 2018.

8. (navrotsky2018industrializationandcurrentb pages 2-4): V Navrotsky, S Piegert, and O Andersson. Industrialization and current field experience of additively manufactured gas turbine components. Unknown journal, 2018.

9. (bridges2023optionsforimproving pages 1-2): Alex Bridges, John Shingledecker, John Clark, David Crudden, Michael Kirka, and Patxi Fernandez-Zelaia. Options for improving performance of additively manufactured nickel-base superalloys for gas turbine applications. Volume 8: Industrial and Cogeneration; Manufacturing Materials and Metallurgy, Jun 2023. URL: https://doi.org/10.1115/gt2023-102648, doi:10.1115/gt2023-102648. This article has 8 citations.

10. (bridges2023optionsforimproving pages 9-9): Alex Bridges, John Shingledecker, John Clark, David Crudden, Michael Kirka, and Patxi Fernandez-Zelaia. Options for improving performance of additively manufactured nickel-base superalloys for gas turbine applications. Volume 8: Industrial and Cogeneration; Manufacturing Materials and Metallurgy, Jun 2023. URL: https://doi.org/10.1115/gt2023-102648, doi:10.1115/gt2023-102648. This article has 8 citations.

11. (hernandez2022fabricationofa pages 1-2): Felix Hernández and Alex Fragoso. Fabrication of a stainless-steel pump impeller by integrated 3d sand printing and casting: mechanical characterization and performance study in a chemical plant. Applied Sciences, 12:3539, Mar 2022. URL: https://doi.org/10.3390/app12073539, doi:10.3390/app12073539. This article has 29 citations.

12. (hernandez2022fabricationofa pages 4-6): Felix Hernández and Alex Fragoso. Fabrication of a stainless-steel pump impeller by integrated 3d sand printing and casting: mechanical characterization and performance study in a chemical plant. Applied Sciences, 12:3539, Mar 2022. URL: https://doi.org/10.3390/app12073539, doi:10.3390/app12073539. This article has 29 citations.

13. (hernandez2022fabricationofa pages 2-4): Felix Hernández and Alex Fragoso. Fabrication of a stainless-steel pump impeller by integrated 3d sand printing and casting: mechanical characterization and performance study in a chemical plant. Applied Sciences, 12:3539, Mar 2022. URL: https://doi.org/10.3390/app12073539, doi:10.3390/app12073539. This article has 29 citations.

14. (hernandez2022fabricationofa pages 6-10): Felix Hernández and Alex Fragoso. Fabrication of a stainless-steel pump impeller by integrated 3d sand printing and casting: mechanical characterization and performance study in a chemical plant. Applied Sciences, 12:3539, Mar 2022. URL: https://doi.org/10.3390/app12073539, doi:10.3390/app12073539. This article has 29 citations.

15. (hernandez2023technicalandeconomic pages 82-88): F Hernández Hernández. Technical and economic feasibility study of metal 3d printing in the chemical industry: application to pump impellers. Unknown journal, 2023.

16. (polsky2021geothermaladditivemanufacturing pages 1-14): Yarom Polsky, Phillip Chesser, Brian Post, and Jiann-Cherng Su. Geothermal additive manufacturing case study. Proposed for presentation at the Geothermal Rising Conference 2021 held October 3-6, 2021 in San Diego, CA., Sep 2021. URL: https://doi.org/10.2172/1888139, doi:10.2172/1888139. This article has 0 citations.

17. (polsky2021additivemanufacturingcase pages 1-3): Y Polsky, P Chesser, B Post, and JC Su. Additive manufacturing case study. Unknown journal, 2021.

18. (kurup2018analysisofsupply pages 39-42): Parthiv Kurup, Timothy W. Remo, Scott Dale Jenne, Patrick O'Connor, and Jason Cotrell. Analysis of supply chains and advanced manufacturing of small hydropower systems. ArXiv, Jul 2018. URL: https://doi.org/10.2172/1459341, doi:10.2172/1459341. This article has 10 citations.

19. (musa2023advancedmanufacturingand pages 46-50): Mirko Musa, Lillie Ghobrial, Colin Sasthav, Jesse Heineman, Mitchell Rencheck, Kevin Stewart, Scott DeNeale, Chien-Yung Tseng, Dawn White, Lora Davis, Morgan Nachman, and Rugani Kelsey. Advanced manufacturing and materials for hydropower: challenges and opportunities. ArXiv, Mar 2023. URL: https://doi.org/10.2172/1960692, doi:10.2172/1960692. This article has 23 citations.

20. (dutta2020engineeringandeconomic pages 31-34): Sandip Dutta, Sagar Dasgupta, and Geetha Pravallika Chimata. Engineering and economic aspects of additive manufacturing in energy related industries. EngRxiv, Sep 2020. URL: https://doi.org/10.31224/osf.io/ezu9w, doi:10.31224/osf.io/ezu9w. This article has 7 citations.

21. (mann2017thecurrentstate pages 8-10): Margaret Mann, Sierra Palmer, Dominic Lee, Parthiv Kurup, Timothy Remo, Dale Jenne, Bradley Richardson, Lonnie Love, and Brian Post. The current state of additive manufacturing in wind energy systems. ArXiv, Dec 2017. URL: https://doi.org/10.2172/1415918, doi:10.2172/1415918. This article has 10 citations.

22. (tuzemen2026shapingthefuture pages 11-11): Gülbahar Bilgiç Tüzemen, Emre Yurtkuran, Nazim Babacan, Muhammad Muzamal Ashfaq, Fatih Arlı, Ali Emre Gök, and Mehmet Çağrı Tüzemen. Shaping the future of energy: breakthrough additive manufacturing (3d) technologies for renewables. International Journal of Energy Research, Jan 2026. URL: https://doi.org/10.1155/er/5032104, doi:10.1155/er/5032104. This article has 3 citations and is from a peer-reviewed journal.

23. (naeini2024evaluationofadditive pages 3-6): Elham Haghighat Naeini and Robert Sekula. Evaluation of additive manufacturing feasibility in the energy sector: a case study of a gas-insulated high-voltage switchgear. Applied Sciences, 14:6237, Jul 2024. URL: https://doi.org/10.3390/app14146237, doi:10.3390/app14146237. This article has 2 citations.

24. (naeini2024evaluationofadditive pages 9-10): Elham Haghighat Naeini and Robert Sekula. Evaluation of additive manufacturing feasibility in the energy sector: a case study of a gas-insulated high-voltage switchgear. Applied Sciences, 14:6237, Jul 2024. URL: https://doi.org/10.3390/app14146237, doi:10.3390/app14146237. This article has 2 citations.

25. (naeini2024evaluationofadditive pages 10-12): Elham Haghighat Naeini and Robert Sekula. Evaluation of additive manufacturing feasibility in the energy sector: a case study of a gas-insulated high-voltage switchgear. Applied Sciences, 14:6237, Jul 2024. URL: https://doi.org/10.3390/app14146237, doi:10.3390/app14146237. This article has 2 citations.

26. (naeini2024evaluationofadditive pages 2-3): Elham Haghighat Naeini and Robert Sekula. Evaluation of additive manufacturing feasibility in the energy sector: a case study of a gas-insulated high-voltage switchgear. Applied Sciences, 14:6237, Jul 2024. URL: https://doi.org/10.3390/app14146237, doi:10.3390/app14146237. This article has 2 citations.

27. (navrotsky2018industrializationandcurrenta pages 1-2): V Navrotsky, S Piegert, and O Andersson. Industrialization and current field experience of additively manufactured gas turbine components. Unknown journal, 2018.

28. (navrotsky2018industrializationandcurrent pages 1-2): V Navrotsky, S Piegert, and O Andersson. Industrialization and current field experience of additively manufactured gas turbine components. Unknown journal, 2018.

29. (navrotsky2018industrializationandcurrenta pages 4-5): V Navrotsky, S Piegert, and O Andersson. Industrialization and current field experience of additively manufactured gas turbine components. Unknown journal, 2018.

30. (navrotsky2018industrializationandcurrentb pages 1-2): V Navrotsky, S Piegert, and O Andersson. Industrialization and current field experience of additively manufactured gas turbine components. Unknown journal, 2018.

31. (tepylo2019laser‐basedadditivemanufacturing pages 27-31): Nick Tepylo, Xiao Huang, and Prakash C. Patnaik. Laser‐based additive manufacturing technologies for aerospace applications. Advanced Engineering Materials, Sep 2019. URL: https://doi.org/10.1002/adem.201900617, doi:10.1002/adem.201900617. This article has 255 citations and is from a peer-reviewed journal.

32. (hernandez2022fabricationofa pages 10-15): Felix Hernández and Alex Fragoso. Fabrication of a stainless-steel pump impeller by integrated 3d sand printing and casting: mechanical characterization and performance study in a chemical plant. Applied Sciences, 12:3539, Mar 2022. URL: https://doi.org/10.3390/app12073539, doi:10.3390/app12073539. This article has 29 citations.

33. (polsky2021studyofadditive pages 10-12): Yarom Polsky, Kristina Armstrong, Phillip Chesser, Brian Post, Chris Price, Jian-Cherng Su, and Annie Wang. Study of additive manufacturing applications to geothermal technologies final project report. ArXiv, Oct 2021. URL: https://doi.org/10.2172/1778076, doi:10.2172/1778076. This article has 5 citations.

34. (polsky2020studyofadditive pages 2-4): Y Polsky, K Armstrong, C Price, JC Su, and A Wang. Study of additive manufacturing application to geothermal technologies. Unknown journal, 2020.

35. (price2021atechnoeconomicframework pages 5-7): Christopher Price, Kristina Armstrong, Yarom Polsky, Annie Wang, Sachin Nimbalkar, Phillip Chesser, Brian Post, and Jiann-Cherng Su. A techno-economic framework for comparing conventionally and additively manufactured parts for geothermal applications. Journal of Manufacturing Processes, 72:458-468, Dec 2021. URL: https://doi.org/10.1016/j.jmapro.2021.10.028, doi:10.1016/j.jmapro.2021.10.028. This article has 8 citations and is from a peer-reviewed journal.

36. (price2021atechnoeconomicframework pages 3-5): Christopher Price, Kristina Armstrong, Yarom Polsky, Annie Wang, Sachin Nimbalkar, Phillip Chesser, Brian Post, and Jiann-Cherng Su. A techno-economic framework for comparing conventionally and additively manufactured parts for geothermal applications. Journal of Manufacturing Processes, 72:458-468, Dec 2021. URL: https://doi.org/10.1016/j.jmapro.2021.10.028, doi:10.1016/j.jmapro.2021.10.028. This article has 8 citations and is from a peer-reviewed journal.

37. (musa2023advancedmanufacturingand pages 44-46): Mirko Musa, Lillie Ghobrial, Colin Sasthav, Jesse Heineman, Mitchell Rencheck, Kevin Stewart, Scott DeNeale, Chien-Yung Tseng, Dawn White, Lora Davis, Morgan Nachman, and Rugani Kelsey. Advanced manufacturing and materials for hydropower: challenges and opportunities. ArXiv, Mar 2023. URL: https://doi.org/10.2172/1960692, doi:10.2172/1960692. This article has 23 citations.

38. (naeini2024evaluationofadditive pages 1-2): Elham Haghighat Naeini and Robert Sekula. Evaluation of additive manufacturing feasibility in the energy sector: a case study of a gas-insulated high-voltage switchgear. Applied Sciences, 14:6237, Jul 2024. URL: https://doi.org/10.3390/app14146237, doi:10.3390/app14146237. This article has 2 citations.
