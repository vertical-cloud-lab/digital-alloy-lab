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

Scope: industrial and power-generation gas turbines and steam turbines (not aircraft engines): Siemens Energy
(SGT-100 to SGT-8000H, SGT-A35/A65, steam turbines), GE Vernova (7HA/9HA, 6B/6F, LM2500/LM6000 aeroderivatives in
power service, DLN combustors, premixers), Mitsubishi Power (M501J, H-25), Ansaldo Energia (GT26, GT36, AE94.3A,
AE64.3A; burners, vanes, repairs), Baker Hughes (NovaLT, Frame 5/6/7 nozzles, combustion liners), Solar Turbines
(Titan, Taurus, Mars fuel injectors), MAN Energy Solutions (MGT6000, turbochargers), Kawasaki, Doosan Enerbility,
Rolls-Royce/Siemens Energy industrial Trent, Capstone and other microturbines, EthosEnergy, Sulzer, Liburdi and
other repair shops. Include burners and fuel nozzles (including hydrogen burners such as HYFLEXPOWER and the
Ansaldo/GE/MHI hydrogen programs), combustor parts, vanes, blades, seals, heat shields, compressor parts, and AM
repairs (DED or LPBF rebuilt burner tips, blade tips, vane segments). ALREADY CATALOGED, SKIP: Siemens SGT-400 AM
turbine blades, Siemens SGT-700/800 burner tip SLM repair, Siemens SGT-700 IN939 guide vanes GV1/GV2, Siemens
SGT-750 AM burner swirler. Also include turbochargers and reciprocating-engine power-plant parts if printed.

# Additively Manufactured Parts for Industrial and Power-Generation Gas Turbines

## Summary Table

The following table catalogues all specific, named additively manufactured (AM) parts identified in the public literature for industrial gas turbines, excluding the four Siemens parts already cataloged by the user (SGT-400 AM turbine blades, SGT-700/800 burner tip SLM repair, SGT-700 IN939 guide vanes GV1/GV2, and SGT-750 AM burner swirler).

| Part Name | OEM / Supplier | Turbine Model | AM Process | Material | Status | Field Hours / Test Evidence | Key Source |
|---|---|---|---|---|---|---|---|
| AM Vane 1 | Siemens Energy | SGT-800 | LPBF; EOS M400-4 | Exact alloy not published | Full-load engine validation completed; customer-engine implementation planned; >20% cooling-air saving and 56 °C lower average metal temperature | Duration not published; thermocouples and thermocrystals used during full-load engine testing | Lindbäck et al., ASME GT2023-103771, Figs. 2–3 and 8–15 (lindback2023developmentandvalidation pages 1-2, lindback2023developmentandvalidation pages 10-10) |
| AM Heat Shield 1 (HS1) | Siemens Energy | SGT-800 | LPBF; EOS M400-4 | Exact alloy not published | Full-load engine validation completed; customer-engine implementation planned; approximately 80 °C lower average metal temperature | Duration not published; thermocouple/thermocrystal engine test, thermography, water testing, and metallurgical cut-up | Lindbäck et al., ASME GT2023-103771, Figs. 2 and 8–15 (lindback2023developmentandvalidation pages 1-2, lindback2023developmentandvalidation pages 4-4) |
| AM Vane 2 | Siemens Energy | SGT-800 | LPBF; EOS M400-4 | Exact alloy not published | Full-load engine validation completed; customer-engine implementation planned; approximately 80 °C lower average metal temperature | Duration not published; thermocouple/thermocrystal engine test, thermography, water testing, and metallurgical cut-up | Lindbäck et al., ASME GT2023-103771, Figs. 2 and 8–15 (lindback2023developmentandvalidation pages 1-2, lindback2023developmentandvalidation pages 10-10) |
| AM DLE burners | Siemens Energy | SGT-600, SGT-700, and SGT-800 | Metal AM/LPBF; machine not published | Exact alloy not published | Offered as serial-production, green-fuel-capable burners; turbine offering supports fuel containing up to 75 vol% H₂ | Part-specific hours not separated; Siemens reports >1.7 million cumulative operating hours for its broader fielded AM-component fleet | Navrotsky et al., 2025, DOI: 10.1051/e3sconf/202566301011, pp. 1–2 (navrotsky2025gasturbinesperformance pages 1-2, runyon2021additivemanufactureand pages 6-8) |
| AM premixer | Siemens Energy | SGT-A05 | Metal AM; process and machine not published | Not published | Reported as a manufactured combustion component; detailed qualification or service status not published | Not published | Sheykhpoor et al., 2023, DOI: 10.1007/s00170-023-11396-z, Fig. 7 (sheykhpoor2023improvingefficiencyof pages 8-11) |
| AM burner head | Siemens Energy | SGT-1000F | Metal AM; process and machine not published | Not published | Reported as a manufactured burner head; qualification and service status not published | Not published | Sheykhpoor et al., 2023, DOI: 10.1007/s00170-023-11396-z, Fig. 7 (sheykhpoor2023improvingefficiencyof pages 8-11) |
| AM swirlers and burners | Siemens Energy | SGT-5/6-8000H family | LPBF; machine not published | Not published | Production-oriented build demonstration; array of 16 components per build; engine qualification status not published | Not published | Sheykhpoor et al., 2023, DOI: 10.1007/s00170-023-11396-z, discussion/figure of 16-part build array (sheykhpoor2023improvingefficiencyof pages 8-11) |
| AM HPT S1N first-stage nozzle sectors | Baker Hughes / Nuovo Pignone | NovaLT12; developed for NovaLT family | DMLM; machine not published | NP110 proprietary γ′-strengthened Ni superalloy derived from the René 108/CM247LC family; heat treatment and HIP | Commercial-engine endurance qualification in progress by 2023; five AM sectors installed in a 22-sector ring and returned to service after inspection | Prototype: 56 cycles and 81 firing hours; commercial engine: >20,000 hours, borescopes every 8,000 hours, continued toward 35,000 hours | Tripoli et al., 2023, component and validation figures on pp. 1–5 (tripoli2023additivemanufacturinggasa pages 1-2, tripoli2023additivemanufacturinggas pages 4-5, tripoli2023additivemanufacturinggasa pages 2-4, tripoli2023additivemanufacturinggasa pages 4-5) |
| Four-channel fully premixed AM fuel burner | Baker Hughes / Nuovo Pignone | Modified standard burner for NovaLT12 and NovaLT16 | Integral metal AM; process and machine not published | Burner alloy not published; test flame tube was Hastelloy X | Development/rig qualification; tested with pure H₂ and H₂/CH₄ mixtures for dry-low-NOₓ operation | Atmospheric single-cup BlueRig testing; combustion/cooling air at 390 °C and 3.6–4% pressure drop; service hours not published | Romano et al., 2024, DOI: 10.11159/icmfht24.159, Figs. 1–5 (romano2024hydrogencombustionfor pages 1-3, romano2024hydrogencombustionfor pages 3-6) |
| HA-class fuel/air mixing nozzle | GE Power / GE Vernova | HA-class industrial gas turbines; exact 7HA/9HA variant not published | Metal AM; often described as DMLM, but machine and alloy not published in the cited source | Not published | Reported OEM production application | Hours and installed count not published; design eliminated thousands of brazed joints and reportedly improved reliability and combustor efficiency | Runyon et al., 2021, industrial OEM applications section/figure (runyon2021additivemanufactureand pages 6-8) |
| DLN 2.6e AM micromixer / fuel-air premixer | GE Power / GE Vernova | DLN 2.6e combustor for 7HA.03 and 9HA.02 | Metal AM; machine not published | Not published | More than 30 premixer concepts printed and tested; micromixer incorporated into commercially offered DLN 2.6e system | Testing supported potential operation with approximately 50 vol% H₂; hours and installed count not published | Runyon et al., 2021, hydrogen-premixer discussion/figure (runyon2021additivemanufactureand pages 6-8) |
| AM fuel nozzle | Solar Turbines | Turbine model not published | Metal AM; process and machine not published | Alloy X; exact commercial specification not clarified | Reported as a manufactured nozzle; qualification, field use, and serial-production status not published | Not published | Runyon et al., 2021, industrial OEM applications section (runyon2021additivemanufactureand pages 6-8) |
| IGT blade-tip repair buildups | Liburdi Turbine Services | Industrial and aeroderivative gas turbines; specific engine models not published | Laser-beam welding / laser DED; GTAW also used for some repair routes | LW3 and LW7 for equiaxed/DS IGT blades; LW7901 and LCT for single-crystal tips; LW4280 for DED/LPBF; substrates/applications include René 80, GTD111, IN738, and René N5 | Repair procedures demonstrated on IGT Row-1 and single-crystal HP blade tips; customer-specific qualification and installed fleet counts not published | Service hours not published; evidence includes tensile, creep/stress-rupture, oxidation, cracking, and microstructural data; aged LW4280 reached 1,261 MPa room-temperature UTS | Gontcharov and Lowden, 2024, DOI: 10.31399/asm.cp.am-epri-2024p0650, repair and blade-tip figures on pp. 650–661 (gontcharov2024thedevelopmentof pages 8-10, gontcharov2024thedevelopmentof pages 5-8, gontcharov2024thedevelopmentof pages 2-5) |
| 4275M72 blade-tip repair buildup | Liburdi-led development with McGill University | HP blades for aeroderivative industrial gas turbines; specific engine model not published | Laser directed-energy deposition at ambient temperature | 75 wt% René 142 + 25 wt% MERL 72 powder blend, designated 4275M72; demonstrated on Haynes 230 substrate | Repair-material and process demonstration; production qualification and field installation not published | No field hours; tensile tests from room temperature to 1,366 K, creep at 1,255 K, and oxidation testing; superior creep to René 80 and oxidation resistance similar to René 142 | Keshavarz et al., 2021, DOI: 10.3390/jmmp5010021, Figs. 1–13 and associated property tables (keshavarz2021turbinebladetip pages 1-2) |


*Table: Summary of specific additively manufactured industrial gas-turbine parts and repair buildups identified in the reviewed public literature. User-designated previously cataloged Siemens parts are excluded.*

---

## Detailed Descriptions

### 1. Siemens Energy SGT-800 AM Vane 1

**Part and system role.** Turbine stage-one guide vane for the Siemens Energy SGT-800 industrial gas turbine (~50 MW class). Vane 1 sits in the first turbine stage immediately downstream of the combustor, directing and accelerating the hot gas onto the first-stage rotor blades while being subjected to the highest gas temperatures in the turbine section (lindback2023developmentandvalidation pages 1-2).

**Process, material, and finishing.** Manufactured by laser powder bed fusion (LPBF) on an EOS M400-4 system. The specific alloy has not been published in the available open literature; the broader Siemens program uses γ′-hardened nickel-based superalloys for hot turbine vanes. Post-processing included cut-up metallurgical investigation, hot-air thermography testing, and water testing for quality confirmation (lindback2023developmentandvalidation pages 1-2).

**Design and performance.** The AM vane 1 features in-wall cooling channels positioned close to the hot-gas-path surface, enabled by AM design freedom. It achieved more than 20% cooling-air savings and a 56 °C reduction in average metal temperature compared with the cast baseline vane (lindback2023developmentandvalidation pages 10-10, lindback2023developmentandvalidation pages 1-2). These savings can be traded for improved engine efficiency or extended vane life.

**Qualification and status.** Instrumented with thermocouples and thermo-crystals and validated under full-load engine operating conditions. Thermo-crystal results confirmed design tool predictions. Customer-engine implementation was planned following this engine-environment validation (lindback2023developmentandvalidation pages 1-2). Dimensions, mass, and build orientation are not published.

**Source.** Lindbäck et al., "Development and Validation Under Engine Operation Environment of Additively Manufactured Hot Turbine Parts," ASME GT2023-103771, 2023. DOI: 10.1115/gt2023-103771.

---

### 2. Siemens Energy SGT-800 AM Heat Shield 1 (HS1)

**Part and system role.** Heat shield 1 is a stator-side hot-gas-path component in the SGT-800 turbine section, shielding supporting structures from extreme temperatures. It connects between vane platforms and the turbine casing (lindback2023developmentandvalidation pages 1-2).

**Process and performance.** LPBF on EOS M400-4. The AM HS1 achieved approximately 80 °C lower average metal temperature than the cast baseline, through optimized in-wall cooling channel placement. Cooling-air savings were described as not significant for HS1, but the temperature reduction translates to substantial life extension (lindback2023developmentandvalidation pages 10-10, lindback2023developmentandvalidation pages 1-2).

**Qualification.** Full-load engine validation with thermocouples and thermo-crystals. Quality confirmed by hot-air thermography, water test, and metallurgical cut-up. Material grade, dimensions, and mass are not published (lindback2023developmentandvalidation pages 4-4).

**Source.** Lindbäck et al., ASME GT2023-103771, 2023. DOI: 10.1115/gt2023-103771.

---

### 3. Siemens Energy SGT-800 AM Vane 2

**Part and system role.** Second-stage turbine guide vane for the SGT-800. Operates at lower temperatures than vane 1 but uses a console attachment (connected at the outer platform only), leading to heightened stress from aerodynamic forces (navrotsky2025gasturbinesperformance pages 7-9).

**Process and performance.** LPBF on EOS M400-4. Achieved approximately 80 °C lower average metal temperature than the cast equivalent. Temperature reduction is expected to significantly extend part lifetime (lindback2023developmentandvalidation pages 10-10, lindback2023developmentandvalidation pages 1-2).

**Qualification.** Full-load engine validation completed. Customer-engine implementation planned. Material, dimensions, and mass not published (lindback2023developmentandvalidation pages 4-4).

**Source.** Lindbäck et al., ASME GT2023-103771, 2023. DOI: 10.1115/gt2023-103771.

---

### 4. Siemens Energy SGT-600/700/800 AM DLE Burners

**Part and system role.** Dry low emission (DLE) burners for Siemens Energy medium-size gas turbines SGT-600, SGT-700, and SGT-800. These burners sit in the combustion section, premixing fuel and air before ignition, and are critical for emissions and fuel-flexibility performance (navrotsky2025gasturbinesperformance pages 1-2).

**Process and design.** Metal AM (LPBF implied by context). The prior conventional (3rd-generation) burner comprised 13 machined parts, 18 welds, and an external pilot-gas feed line; the AM design consolidates these into a monolithic or near-monolithic component, eliminating most joints (runyon2021additivemanufactureand pages 6-8). AM design enabled the burners to operate with fuel containing up to 75 vol% hydrogen (navrotsky2025gasturbinesperformance pages 1-2).

**Status.** Siemens Energy describes these as serial-production, green-fuel-capable AM burners. The broader Siemens AM fleet has accumulated more than 1,700,000 operating hours under real field conditions (navrotsky2025gasturbinesperformance pages 1-2, navrotsky2025gasturbinesperformance pages 9-9). Material, dimensions, and individual part field hours are not disaggregated in the public literature.

**Source.** Navrotsky et al., "Gas Turbines Performance Improvement Enabled by Additive Manufacturing," E3S Web of Conferences, 663:01011, 2025. DOI: 10.1051/e3sconf/202566301011.

---

### 5. Siemens Energy SGT-A05 AM Premixer

**Part and system role.** Premixer component in the combustion system of the SGT-A05 (industrial variant of the Rolls-Royce Avon-derived aeroderivative turbine). Functions to mix fuel and air prior to ignition (sheykhpoor2023improvingefficiencyof pages 8-11).

**Process and status.** Identified as an AM-produced combustion component in Figures in Sheykhpoor et al. (2023). The specific AM process, material, dimensions, and qualification status are not published in the available open literature (sheykhpoor2023improvingefficiencyof pages 8-11, sheykhpoor2023improvingefficiencyof pages 20-21).

**Source.** Sheykhpoor et al., Int. J. Adv. Manuf. Technol., 2023, Fig. 7. DOI: 10.1007/s00170-023-11396-z.

---

### 6. Siemens Energy SGT-1000F AM Burner Head

**Part and system role.** Burner head for the SGT-1000F gas turbine combustor (sheykhpoor2023improvingefficiencyof pages 8-11).

**Process and status.** Identified as an AM-manufactured burner head in Sheykhpoor et al. (2023). Process, material, dimensions, and qualification details are not published (sheykhpoor2023improvingefficiencyof pages 8-11).

**Source.** Sheykhpoor et al., Int. J. Adv. Manuf. Technol., 2023, Fig. 7. DOI: 10.1007/s00170-023-11396-z.

---

### 7. Siemens Energy SGT-5/6-8000H AM Swirlers and Burners

**Part and system role.** Swirlers and burners for the combustion system of Siemens' largest frame gas turbines, the SGT-5-8000H and SGT-6-8000H (H-class, >340 MW). These components premix and swirl the fuel-air mixture for stable lean combustion (sheykhpoor2023improvingefficiencyof pages 8-11).

**Process.** Manufactured by LPBF as an array of 16 swirler/burner components per build, demonstrating production-scale additive manufacturing (sheykhpoor2023improvingefficiencyof pages 8-11).

**Status.** The build demonstration is documented, but engine qualification status and field hours for these specific components are not published in the available literature. Material, dimensions, and mass are not disclosed (sheykhpoor2023improvingefficiencyof pages 8-11).

**Source.** Sheykhpoor et al., Int. J. Adv. Manuf. Technol., 2023. DOI: 10.1007/s00170-023-11396-z.

---

### 8. Baker Hughes NovaLT12 AM HPT First-Stage Nozzle (S1N)

**Part and system role.** High-pressure turbine (HPT) first-stage nozzle (S1N) for the Baker Hughes NovaLT12 gas turbine (~12 MW). The S1N is a cooled stator component that sits immediately downstream of the combustor and directs hot gas onto the first-stage rotor. The nozzle ring comprises 22 sectors (tripoli2023additivemanufacturinggas pages 4-5, tripoli2023additivemanufacturinggasa pages 4-5).

**Process, material, and finishing.** Manufactured internally by Baker Hughes using Direct Metal Laser Melting (DMLM). Material is NP110, a proprietary γ′-strengthened nickel-based superalloy derived from the René 108/CM247LC family, with chemistry modified to address non-weldability and crack formation during printing. Post-processing includes heat treatment and hot isostatic pressing (HIP) to reduce residual stresses and anisotropy. The manufacturing route includes printing, post-processing, and final machining (tripoli2023additivemanufacturinggasa pages 1-2, tripoli2023additivemanufacturinggas pages 1-2).

**Qualification program.** A two-phase engine validation was conducted. In prototype testing, the HPT S1N ring was assembled in a "rainbow" arrangement with both cast and AM sectors (including deliberately notched versions) to identify early failures. The prototype completed 56 cycles and 81 firing hours; liquid penetrant inspection and computed tomography found no indications, including around the stress-concentrating notch. For endurance qualification, five AM S1N sectors were installed among 22 sectors on a commercial NovaLT12 engine. The unit operated for more than 20,000 hours with borescope inspections every 8,000 hours, and the subsequent disassembly showed AM and cast parts in comparable wear condition. The parts were reassembled and testing continued toward the standard 35,000-hour major-maintenance target (tripoli2023additivemanufacturinggas pages 4-5, tripoli2023additivemanufacturinggasa pages 4-5).

**Performance requirements.** The AM nozzles were assessed for oxidation, crack initiation and propagation, high-cycle fatigue (HCF), low-cycle fatigue (LCF), and creep under operating conditions. Transient-mission stress testing (startup, shutdown, emergency shutdown) was performed. The trailing-edge hub fillet was identified as the most demanding location (tripoli2023additivemanufacturinggasa pages 2-4). Specific temperature and pressure values are not published.

**Dimensions and savings.** Physical nozzle dimensions and mass are not published. The original investment-casting geometry was partly modified for AM to address critical regions (tripoli2023additivemanufacturinggasa pages 2-4). Cost and lead-time savings are not quantified in the public paper.

**Source.** Tripoli et al., "Additive Manufacturing Gas Turbine High Pressure Nozzles: Design and Validation," 2023.

---

### 9. Baker Hughes NovaLT16/12 AM Fuel Burner

**Part and system role.** A fully premixed dry-low-NOₓ fuel burner used in the NovaLT16 (~16 MW) and NovaLT12 (~12 MW) gas turbines. The burner sits at the inlet of the combustion chamber, premixing and injecting fuel for stable lean combustion (romano2024hydrogencombustionfor pages 1-3, romano2024ammoniablendsfor pages 1-2).

**Process and design.** The burner is "integrally printed in Additive Manufacturing" with four channels: a premixer channel for the main fuel injection (Line 1) and a secondary injection downstream near the burner tip (Line 2) (romano2024hydrogencombustionfor pages 1-3). The specific AM process and machine are not named in the public literature; the material of the burner body is not published, though the test flame tube used Hastelloy X (romano2024hydrogencombustionfor pages 1-3).

**Hydrogen capability.** Atmospheric rig testing (BlueRig at Baker Hughes Nuovo Pignone, Florence) demonstrated operation with pure hydrogen and hydrogen/methane blends. At 390 °C combustion-air temperature and 3.6–4% pressure drop, NOₓ emissions were characterized by OH* chemiluminescence (romano2024hydrogencombustionfor pages 1-3, romano2024hydrogencombustionfor pages 3-6). Testing was also performed with ammonia blends as part of the EU FLEXnCONFU project (romano2024ammoniablendsfor pages 1-2).

**Status.** Development and atmospheric rig-testing phase as of 2024. Engine-level validation status and serial-production status are not published. Dimensions and mass are not disclosed (romano2024hydrogencombustionfor pages 1-3).

**Sources.** Romano et al., 9th World Congress MHMT, 2024, DOI: 10.11159/icmfht24.159; Romano et al., Proc. Combust. Inst., 40:105494, 2024, DOI: 10.1016/j.proci.2024.105494.

---

### 10. GE Power/Vernova HA-Class AM Fuel/Air Mixing Nozzle

**Part and system role.** Fuel/air mixing nozzle in the combustion system of GE's HA-class gas turbines (7HA/9HA, >400 MW combined cycle). The nozzle premixes fuel and air before combustion (runyon2021additivemanufactureand pages 6-8).

**Process and design.** Manufactured by metal AM (GE uses the term DMLM, Direct Metal Laser Melting, for its LPBF process). The AM design eliminated thousands of brazed joints present in the conventional nozzle, reportedly improving reliability and combustor efficiency (runyon2021additivemanufactureand pages 6-8). GE/Baker Hughes reported more than 450 AM production parts in development across their gas turbine portfolio (runyon2021additivemanufactureand pages 6-8).

**Status.** Described as a production application. Specific installed count, field hours, and dimensions are not published in the available open literature (runyon2021additivemanufactureand pages 6-8). Material grade is not disclosed.

**Source.** Runyon et al., "Additive Manufacture and the Gas Turbine Combustor," 2021.

---

### 11. GE Power/Vernova DLN 2.6e AM Micromixer/Premixer

**Part and system role.** An additively manufactured fuel-air premixer/micromixer concept integrated into GE's DLN 2.6e combustor system, which serves the 7HA.03 and 9HA.02 gas turbines. The micromixer is part of the fuel-injection system and was developed to enable high-hydrogen combustion (runyon2021additivemanufactureand pages 6-8).

**Process and design.** GE printed and rig-tested more than 30 fuel-air premixer concepts, including swirl premixers and micromixers. The micromixer was selected for integration into the DLN 2.6e combustor. Testing indicated that operation with approximately 50 vol% hydrogen may be achievable (runyon2021additivemanufactureand pages 6-8).

**Status.** The DLN 2.6e combustor is commercially offered for GE's HA-class turbines. Specific AM component dimensions, material, build parameters, and individual field-hour accumulation for the micromixer are not published (runyon2021additivemanufactureand pages 6-8).

**Source.** Runyon et al., "Additive Manufacture and the Gas Turbine Combustor," 2021.

---

### 12. Solar Turbines AM Fuel Nozzle (Alloy X)

**Part and system role.** A fuel nozzle for a Solar Turbines industrial gas turbine (the specific turbine model—Titan, Taurus, Mars, Mercury, or Centaur—is not identified in the cited source). The fuel nozzle atomizes and mixes fuel with air in the combustor (runyon2021additivemanufactureand pages 6-8).

**Process and material.** Manufactured by metal AM from Alloy X (Hastelloy X, a solid-solution-strengthened Ni-Cr-Mo-Fe alloy rated for high-temperature oxidation resistance). AM process and machine are not identified (runyon2021additivemanufactureand pages 6-8).

**Status.** Reported as an AM-manufactured nozzle. Qualification status, field hours, dimensions, mass, and specific performance data are not published (runyon2021additivemanufactureand pages 6-8).

**Source.** Runyon et al., "Additive Manufacture and the Gas Turbine Combustor," 2021.

---

### 13. Liburdi IGT Blade-Tip Repair Buildups (LW3/LW7/LW7901/LCT/LW4280)

**Part and system role.** Turbine blade tip repairs for Row 1 and high-pressure (HP) blades in industrial and aeroderivative gas turbines. The blade tips operate at the highest centrifugal and thermal loads and are degraded by oxidation, erosion, and thermal fatigue cracking during service (gontcharov2024thedevelopmentof pages 2-5, gontcharov2024thedevelopmentof pages 5-8).

**Process and materials.** Multiple repair routes are documented:
- **LW3** powder and wire: applied directly by laser-beam welding (LBW) to equiaxed/directionally solidified IGT blades made from René 80, GTD111, IN738, and similar alloys. The B-Si-rich eutectic in LW3 promotes self-healing of liquation cracks during solidification (gontcharov2024thedevelopmentof pages 2-5).
- **LW7** ductile buttering layer: deposited by GTAW over the blade stub before an oxidation-resistant LW3 top layer, demonstrated on IGT Row-1 bucket tip repair (gontcharov2024thedevelopmentof pages 2-5).
- **LW7901 and LCT**: designed for single-crystal HP turbine blade tip repair (e.g., René N5 substrates). Both contain ~30–32 wt% Co for improved ductility. Repair can be performed by manual GTAW with wire or by automatic LBW with powder or wire at ambient temperature (gontcharov2024thedevelopmentof pages 5-8).
- **LW4280**: a modified LCT composition developed specifically for DED and LPBF additive manufacturing. Rapid solidification reduces γ/γ′ eutectic formation and cracking. DED LW4280 achieved 1,044 MPa UTS as-built and 1,261 MPa UTS after aging at room temperature. Stress-rupture performance approaches cast IN738, supporting possible use in LPT blisks and turbine blades for aeroderivative industrial gas turbines (gontcharov2024thedevelopmentof pages 8-10).

**Qualification and status.** Repair procedures have been demonstrated on IGT components. Customer-specific qualification programs and installed fleet counts are not published. Tensile, creep, stress-rupture, oxidation, cracking, and microstructural data are provided in the referenced paper (gontcharov2024thedevelopmentof pages 8-10, gontcharov2024thedevelopmentof pages 5-8, gontcharov2024thedevelopmentof pages 2-5).

**Source.** Gontcharov and Lowden, "The Development of Weldable Nickel-Based Superalloys and Technologies for Repair and Additive Manufacturing of Turbine Engine Components," Advances in Materials Technology for Power Plants, 84871:650–661, 2024. DOI: 10.31399/asm.cp.am-epri-2024p0650.

---

### 14. 4275M72 Blade-Tip Repair Buildup (Rene 142–MERL 72 Blend)

**Part and system role.** A blade-tip repair buildup material for high-pressure turbine blades in aeroderivative and industrial gas turbines. Blade tips require periodic restoration due to creep elongation, oxidation, and erosion (keshavarz2021turbinebladetip pages 1-2).

**Process and material.** Laser directed energy deposition (LDED) at ambient temperature using a powder blend of 75 wt% René 142 + 25 wt% MERL 72, designated 4275M72. Demonstrated on Haynes 230 substrates. As-deposited material contained fine γ′ precipitates; after aging, approximately 40 vol% γ′ with bimodal precipitate size distribution and Ta-Hf-W carbides (keshavarz2021turbinebladetip pages 1-2).

**Performance data.** Tensile properties from room temperature to 1,366 K exceeded René 80 (higher UTS, though with lower elevated-temperature elongation). Creep properties at 1,255 K were superior to René 80. Oxidation resistance was similar to René 142 (keshavarz2021turbinebladetip pages 1-2).

**Status.** Repair material and process demonstration stage. Production qualification and field installation are not reported. Specific blade dimensions are not published (keshavarz2021turbinebladetip pages 1-2).

**Source.** Keshavarz et al., "Turbine Blade Tip Repair by Laser Directed Energy Deposition Additive Manufacturing Using a Rene 142–MERL 72 Powder Blend," J. Manuf. Mater. Process., 5:21, 2021. DOI: 10.3390/jmmp5010021.

---

## Parts for Which Limited or No Published Data Were Found

- **Ansaldo Energia GT26/GT36**: The hydrogen combustion development programs (FLEX4H2, CPSC sequential combustion) are documented (romano2024ammoniablendsfor pages 1-2), but no specific AM-produced turbine or combustor parts with published names, materials, and qualification data were identified in the reviewed literature. Ansaldo Energia SpA is reported to use AM for compressor components (sheykhpoor2023improvingefficiencyof pages 8-11), and Baker Hughes (which shares heritage with Ansaldo for NovaLT) develops AM nozzle rings adaptable to the broader turbine portfolio.
- **Mitsubishi Power M501J**: No specific named AM-produced parts were found in the public literature, although MHI is investing in AM cooling technology for future high-temperature turbine components.
- **MAN Energy Solutions**: MAN planned to extend AM production to combustion chambers, burners, and nozzles for the MGT6000 and turbochargers (runyon2021additivemanufactureand pages 6-8), but no specific named AM parts with published qualification data were identified.
- **Kawasaki, Doosan Enerbility, Capstone, EthosEnergy, Sulzer, Chromalloy**: No specific named AM turbine parts with published qualification or field-service data were found in the reviewed open literature. These companies are known to use AM and DED for repair services, but detailed public disclosures with part names, materials, and test data are limited.
- **Turbochargers and reciprocating-engine power-plant parts**: No specific named AM production parts were identified in the retrieved literature.

## Notes on Scope and Limitations

This catalog is based on peer-reviewed journal papers, ASME Turbo Expo conference proceedings, AM-EPRI conference proceedings, and review articles retrievable through the available search tools. Several ASME papers known to contain additional detail (e.g., Kalb et al. GT2022-82746 on a GE F-class AM pilot nozzle; Ehlig et al. GT2024-122064 on a Solar Turbines AM production injector; Cecconi and Giovannetti GT2023-103043 on Baker Hughes AM hot-gas-path vanes; Soman et al. GT2023-103426 on Baker Hughes AM nozzle redesign for the services market; Fardelli et al. GT2025-151411 on a Baker Hughes gas turbine nozzle redesign; and Fedorov et al. 2025 on long-term lifetime validation of LPBF guide vanes) were identified as potentially relevant but could not be retrieved for full-text analysis. These may contain additional specific part names, dimensions, and qualification data not captured here. OEM press releases and trade-show presentations (e.g., Siemens Energy and GE Vernova promotional materials) often contain part photographs and high-level specifications but are not indexed in academic databases and were not available for systematic retrieval.

References

1. (lindback2023developmentandvalidation pages 1-2): Martin Lindbäck, Karin Frankolin, Erika Tuneskog, Björn Karlsson, and Lieke Wang. Development and validation under engine operation environment of addtively manufactured hot turbine parts. Volume 13C: Turbomachinery — Deposition, Erosion, Fouling, and Icing; Design Methods and CFD Modeling for Turbomachinery; Ducts, Noise, and Component Interactions, Jun 2023. URL: https://doi.org/10.1115/gt2023-103771, doi:10.1115/gt2023-103771. This article has 10 citations.

2. (lindback2023developmentandvalidation pages 10-10): Martin Lindbäck, Karin Frankolin, Erika Tuneskog, Björn Karlsson, and Lieke Wang. Development and validation under engine operation environment of addtively manufactured hot turbine parts. Volume 13C: Turbomachinery — Deposition, Erosion, Fouling, and Icing; Design Methods and CFD Modeling for Turbomachinery; Ducts, Noise, and Component Interactions, Jun 2023. URL: https://doi.org/10.1115/gt2023-103771, doi:10.1115/gt2023-103771. This article has 10 citations.

3. (lindback2023developmentandvalidation pages 4-4): Martin Lindbäck, Karin Frankolin, Erika Tuneskog, Björn Karlsson, and Lieke Wang. Development and validation under engine operation environment of addtively manufactured hot turbine parts. Volume 13C: Turbomachinery — Deposition, Erosion, Fouling, and Icing; Design Methods and CFD Modeling for Turbomachinery; Ducts, Noise, and Component Interactions, Jun 2023. URL: https://doi.org/10.1115/gt2023-103771, doi:10.1115/gt2023-103771. This article has 10 citations.

4. (navrotsky2025gasturbinesperformance pages 1-2): Vladimir Navrotsky, Sebastian Piegert, Ilya Fedorov, and Oleg Naryzhnyy. Gas turbines performance improvement enabled by additive manufacturing. E3S Web of Conferences, 663:01011, Jan 2025. URL: https://doi.org/10.1051/e3sconf/202566301011, doi:10.1051/e3sconf/202566301011. This article has 0 citations and is from a peer-reviewed journal.

5. (runyon2021additivemanufactureand pages 6-8): J Runyon, I Psomoglou, R Kahraman, and A Jones. Additive manufacture and the gas turbine combustor: challenges and opportunities to enable low-carbon fuel flexibility. Unknown journal, 2021.

6. (sheykhpoor2023improvingefficiencyof pages 8-11): Hossein Sheykhpoor, Hamidreza Gohari Darabkhani, and Abdul Waheed Awan. Improving efficiency of micro gas turbine systems by integration of combustor and recuperator using additive manufacturing techniques. The International Journal of Advanced Manufacturing Technology, pages 1-22, May 2023. URL: https://doi.org/10.1007/s00170-023-11396-z, doi:10.1007/s00170-023-11396-z. This article has 19 citations.

7. (tripoli2023additivemanufacturinggasa pages 1-2): G Tripoli, P Wluka, S Colantoni, and P Del Turco. Additive manufacturing gas turbine high pressure nozzles: design and validation. Unknown journal, 2023.

8. (tripoli2023additivemanufacturinggas pages 4-5): G Tripoli, P Wluka, S Colantoni, and P Del Turco. Additive manufacturing gas turbine high pressure nozzles: design and validation. Unknown journal, 2023.

9. (tripoli2023additivemanufacturinggasa pages 2-4): G Tripoli, P Wluka, S Colantoni, and P Del Turco. Additive manufacturing gas turbine high pressure nozzles: design and validation. Unknown journal, 2023.

10. (tripoli2023additivemanufacturinggasa pages 4-5): G Tripoli, P Wluka, S Colantoni, and P Del Turco. Additive manufacturing gas turbine high pressure nozzles: design and validation. Unknown journal, 2023.

11. (romano2024hydrogencombustionfor pages 1-3): Christian Romano, Lorenzo Miris, Emanuela Gallo, and Giulia Babazzi. Hydrogen combustion for an industrial gas turbine burner: oh* chemiluminescence preliminary measurements. Proceedings of the 9th World Congress on Momentum, Heat and Mass Transfer, Apr 2024. URL: https://doi.org/10.11159/icmfht24.159, doi:10.11159/icmfht24.159. This article has 0 citations.

12. (romano2024hydrogencombustionfor pages 3-6): Christian Romano, Lorenzo Miris, Emanuela Gallo, and Giulia Babazzi. Hydrogen combustion for an industrial gas turbine burner: oh* chemiluminescence preliminary measurements. Proceedings of the 9th World Congress on Momentum, Heat and Mass Transfer, Apr 2024. URL: https://doi.org/10.11159/icmfht24.159, doi:10.11159/icmfht24.159. This article has 0 citations.

13. (gontcharov2024thedevelopmentof pages 8-10): Alexandre B. Gontcharov and Paul Lowden. The development of weldable nickel-based superalloys and technologies for repair and additive manufacturing of turbine engine components. Advances in Materials Technology for Power Plants, 84871:650-661, Oct 2024. URL: https://doi.org/10.31399/asm.cp.am-epri-2024p0650, doi:10.31399/asm.cp.am-epri-2024p0650. This article has 3 citations.

14. (gontcharov2024thedevelopmentof pages 5-8): Alexandre B. Gontcharov and Paul Lowden. The development of weldable nickel-based superalloys and technologies for repair and additive manufacturing of turbine engine components. Advances in Materials Technology for Power Plants, 84871:650-661, Oct 2024. URL: https://doi.org/10.31399/asm.cp.am-epri-2024p0650, doi:10.31399/asm.cp.am-epri-2024p0650. This article has 3 citations.

15. (gontcharov2024thedevelopmentof pages 2-5): Alexandre B. Gontcharov and Paul Lowden. The development of weldable nickel-based superalloys and technologies for repair and additive manufacturing of turbine engine components. Advances in Materials Technology for Power Plants, 84871:650-661, Oct 2024. URL: https://doi.org/10.31399/asm.cp.am-epri-2024p0650, doi:10.31399/asm.cp.am-epri-2024p0650. This article has 3 citations.

16. (keshavarz2021turbinebladetip pages 1-2): Mohsen K. Keshavarz, Alexandre Gontcharov, Paul Lowden, Anthony Chan, Devesh Kulkarni, and Mathieu Brochu. Turbine blade tip repair by laser directed energy deposition additive manufacturing using a rene 142–merl 72 powder blend. Journal of Manufacturing and Materials Processing, 5:21, Mar 2021. URL: https://doi.org/10.3390/jmmp5010021, doi:10.3390/jmmp5010021. This article has 57 citations.

17. (navrotsky2025gasturbinesperformance pages 7-9): Vladimir Navrotsky, Sebastian Piegert, Ilya Fedorov, and Oleg Naryzhnyy. Gas turbines performance improvement enabled by additive manufacturing. E3S Web of Conferences, 663:01011, Jan 2025. URL: https://doi.org/10.1051/e3sconf/202566301011, doi:10.1051/e3sconf/202566301011. This article has 0 citations and is from a peer-reviewed journal.

18. (navrotsky2025gasturbinesperformance pages 9-9): Vladimir Navrotsky, Sebastian Piegert, Ilya Fedorov, and Oleg Naryzhnyy. Gas turbines performance improvement enabled by additive manufacturing. E3S Web of Conferences, 663:01011, Jan 2025. URL: https://doi.org/10.1051/e3sconf/202566301011, doi:10.1051/e3sconf/202566301011. This article has 0 citations and is from a peer-reviewed journal.

19. (sheykhpoor2023improvingefficiencyof pages 20-21): Hossein Sheykhpoor, Hamidreza Gohari Darabkhani, and Abdul Waheed Awan. Improving efficiency of micro gas turbine systems by integration of combustor and recuperator using additive manufacturing techniques. The International Journal of Advanced Manufacturing Technology, pages 1-22, May 2023. URL: https://doi.org/10.1007/s00170-023-11396-z, doi:10.1007/s00170-023-11396-z. This article has 19 citations.

20. (tripoli2023additivemanufacturinggas pages 1-2): G Tripoli, P Wluka, S Colantoni, and P Del Turco. Additive manufacturing gas turbine high pressure nozzles: design and validation. Unknown journal, 2023.

21. (romano2024ammoniablendsfor pages 1-2): Christian Romano, Matteo Cerutti, Giulia Babazzi, Lorenzo Miris, Rachele Lamioni, Chiara Galletti, Luca Mazzotta, and Domenico Borello. Ammonia blends for gas-turbines: preliminary test and cfd-crn modelling. Proceedings of the Combustion Institute, 40:105494, Jan 2024. URL: https://doi.org/10.1016/j.proci.2024.105494, doi:10.1016/j.proci.2024.105494. This article has 32 citations and is from a domain leading peer-reviewed journal.
