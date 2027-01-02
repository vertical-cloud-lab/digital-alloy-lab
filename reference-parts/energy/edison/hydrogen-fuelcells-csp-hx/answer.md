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

Scope: hydrogen production and use, electrolyzers (PEM, alkaline, solid oxide: porous transport layers, bipolar
plates, flow fields, end plates, manifolds printed in titanium, nickel or steel), fuel cells (PEM and SOFC
bipolar plates, interconnects, metal-supported cells printed by LPBF, binder jetting or DED), hydrogen burners and
combustors for power and industry, hydrogen compressors and valves, ammonia cracking reactors; concentrated solar
power (printed solar receivers for sCO2, molten salt or particles, e.g. Sandia, NREL, Brayton Energy, Vacuum
Process Engineering, University of Wisconsin, Georgia Tech, Heliogen); supercritical CO2 power cycles (printed
recuperators, primary heat exchangers, turbine parts, STEP pilot plant at SwRI); compact and microchannel heat
exchangers for power and process plants (printed in Inconel 625/718, Haynes 282, 316L, AlSi10Mg; e.g. Hieta,
Conflux industrial units, Fabrisonic UAM, Velo3D/Vacuum Process Engineering, Alfa Laval, Kelvion, Heatric
diffusion-bonded comparisons, ORNL and NETL designs); thermal energy storage, nuclear-adjacent process heat (skip
reactor parts), and battery or power-electronics cold plates for grid storage. Include DOE ARPA-E HITEMMP and
SETO projects that built and tested real hardware.

# Additively Manufactured Energy-Sector Parts: A Catalog of Real Hardware

This report catalogs specific, named additively manufactured parts for energy-sector applications spanning hydrogen/electrolyzer/fuel cell systems, concentrated solar power (CSP) receivers, supercritical CO₂ (sCO₂) power cycle components, compact heat exchangers, and hydrogen-capable gas-turbine burners. The focus is on real hardware that has been built and tested (not generic coupons or hypothetical designs). The summary table below is followed by per-part detail paragraphs.

| Part Name/Type | Organization(s) | Application/System | AM Process | Material | Key Dimensions | Operating Conditions | Status/Date |
|---|---|---|---|---|---|---|---|
| Cathode bipolar plate with parallel flow field | Yang et al.; University of Tennessee Knoxville; ORNL | PEM water-electrolyzer cathode flow field and current distributor; tested in a 5 cm² cell | SLM/LPBF; Renishaw AM250; 200 W, 50 µm layers; mechanically polished with SiC papers | 316L stainless steel | 5 cm² active area; plate envelope and mass not published | 80°C; 2.0 A/cm² at 1.779 V; 83.4% calculated efficiency; approximately 0.129 Ω·cm² ohmic resistance | Laboratory hardware tested and published in 2017–2018 (yang2017additivemanufacturedbipolar pages 1-2, yang2018developmentofwater pages 51-58) |
| Integrated bipolar plate, pin flow field and LGDL | Yang et al.; University of Tennessee Knoxville | Multifunctional PEM-electrolyzer component replacing separate bipolar plate, liquid/gas diffusion layer, gasket and current distributor | SLM/LPBF; Renishaw AM250; three plates printed in approximately 1.6 h; milled, polished and ultrasonically cleaned | Stainless steel, reported in the project as SS316L | Approximately 148 g per plate; external dimensions not published | Up to 2 A/cm² at 80°C; reported energy efficiency 86.48% | Laboratory prototype tested; reported in 2018 (yang2018developmentofwater pages 65-70) |
| Titanium liquid/gas diffusion layer (LGDL) | Mo et al. | Porous transport layer between bipolar plate and catalyst layer in a PEM electrolyzer | Electron-beam melting (EBM); machine and post-processing not published in the available source | Titanium; exact grade not published | Dimensions and mass not published | Electrochemical testing reported unsatisfactory pore size and overall performance; numerical conditions not published | Developmental prototype; reported before 2018 (yang2018developmentofwater pages 28-33, yang2018developmentofwater pages 22-28) |
| Fractal-like meso-scale solar-receiver structures: flat plate, 0°/30°/45° offset tubes, diamond tubes and offset rectangles | Sandia National Laboratories; GPI Prototype & Manufacturing Services | Light-trapping absorber/flow-element concepts for larger CSP central receivers; tested at Sandia’s National Solar Thermal Test Facility | Metal powder-bed fusion by GPI; machine, orientation and heat treatment not published | Inconel 718 | Each prototype 5 cm tall; other dimensions and masses not published | On-sun at approximately 30 W/cm² for up to 2 min; approximately 600–700°C; modeled effective absorptance increased from 86% to 92% for oxidized Inconel-like surfaces | Fabricated and solar-furnace tested by 2015; optical validation, not plant qualification (yellowhair2015testingandoptical pages 3-6, yellowhair2015testingandoptical pages 6-11, yellowhair2015testingandoptical pages 1-3) |
| Horizontal bladed solar receiver | Sandia National Laboratories | CSP receiver designed to improve optical interception and thermal efficiency over a flat receiver | Fabrication included internal tube welds, caps, headers and a full-penetration seam weld; AM is **not established** for this particular receiver | Inconel 625 | Dimensions and mass not published in the available source | On-sun testing showed approximately 5% higher thermal efficiency than a flat receiver; exact flux, temperature and duration not published | Tested development receiver; included for comparison but not verified as AM (ho2017overviewofcentral pages 22-31) |
| Micro-pin-array direct-sCO₂ solar receiver panel | Carnegie Mellon University Next Manufacturing Center; UC Davis | Direct CSP receiver heating pressurized sCO₂ for a Brayton power cycle; headers feed an internal micro-pin heat-transfer core | Additive manufacturing, reported elsewhere in the project as LPBF; exact machine and build orientation not published; second unit machined and heat treated | Haynes 282 | Panel dimensions and mass not published | Design: 500°C inlet, 720°C outlet, 200 bar, 100 W/cm² flux and 0.36% predicted pressure drop; second panel held 750°C/200 bar for 2 h and survived 20 pressure-relief cycles | Two panels built and pressure tested by 2023; first failed hot testing, second passed after machining/heat treatment (marshall2023designofadditivelya pages 91-94, marshall2023designofadditivelyc pages 91-94) |
| Modular molten-chloride-salt-to-sCO₂ primary heat exchanger | NREL; Carnegie Mellon University | CSP primary heat exchanger coupling thermal storage salt to an sCO₂ power block | LPBF on single-laser EOS M290; four five-channel-pair cores assembled for experimental validation | Haynes 282; Haynes 230 also investigated | Module approximately 24 × 24 × 20 cm, predicted 167.5 kW; six-module 1 MW assembly approximately 48 × 60 × 20 cm | Baseline model: 720°C hot inlet, 500°C cold inlet, 167.5 kW, effectiveness 0.948; air–sCO₂ tests at 100–200 bar transferred 3.0–8.4 kW | Subscale cores built and tested; full chloride-salt/1 MW module not demonstrated in the cited test (tano2024additivelymanufacturedhigha pages 191-196) |
| Internally cooled 30 kW sCO₂ turbine-generator | University of Wisconsin–Madison; Raytheon Technologies Research Center; ARPA-E HITEMMP | Prototype middle expansion stage for a high-temperature recompression Brayton cycle | Metal AM by an industry partner; exact process, machine, orientation and geometry proprietary | Haynes 282 | 30 kW rating; physical dimensions and mass not published | Design point 800°C, 11 MPa, 0.43 kg/s and 80,000 rpm; emergency shutdown at 87,000 rpm and overspeed limit 96,800 rpm | Test facility validated in 2025 to 700°C, 9 MPa and 0.40 kg/s using an orifice; turbine testing described as forthcoming (grotjan2025experimentalvalidationof pages 2-3, grotjan2025experimentalvalidationof pages 1-2, grotjan2024designofa pages 1-3, grotjan2024designofa pages 8-11) |
| Parallel high-temperature recuperators, pair | University of Wisconsin–Madison; ARPA-E HITEMMP team | Highest-temperature recuperation stage in the 30 kW sCO₂ turbine test loop, downstream of brazed-plate and 316SS PCHE stages | Additive manufacturing; machine, orientation and post-processing not published | Haynes 282 | Two units operated in parallel; dimensions and mass not published | Intended for the loop’s 800°C, 11 MPa, approximately 0.43 kg/s turbine test point; component-specific inlet/outlet values not published | Fabricated and installed in the test facility by 2024–2025; detailed qualification data not published (grotjan2024designofa pages 3-6, grotjan2025experimentalvalidationof pages 2-3) |
| Binder-jetted high-temperature recuperator core | GE Research; DOE Solar Energy Technologies Office, Award DE-EE0008737 | High-temperature recuperator for a CSP sCO₂ power block | Binder-jet additive manufacturing followed by curing, depowdering and sintering | 316L stainless steel; approximately 98–98.7% sintered density | Curved trifurcating flow cells with 1–2 mm channels; flow divides/merges every 1–3 channel diameters; full core dimensions not published | Intended for cyclic service near 590°C and above 90 bar; creep design point approximately 588°C/68 MPa wall stress; projected life over 20 years, subject to extrapolation | Material/process qualification and core development published in 2023; full recuperator operating test not reported (gerstler2023binderjetadditive pages 1-2, gerstler2023binderjetadditive pages 8-10, gerstler2023binderjetadditive pages 10-12, gerstler2023binderjetadditive pages 12-14) |
| 5 kW plate pin-fin recuperator prototype | ORNL; NETL; Robey et al. | Counterflow high-temperature recuperator for an indirect sCO₂ power cycle | Laser powder-bed fusion; assumed minimum feature 0.3 mm; specific machine, alloy and post-processing not published | Alloy not published in the available source | Baseline: 2,194 cells and approximately 66.3 kg; optimized six-cell iteration approximately 0.919 kg; reported optimum near 1 kg for 5 kW | Hot side 800 K/9 MPa; cold side 400 K/25 MPa; targets: >5 kW, >97% effectiveness and <0.13 MPa pressure drop | Prototype manufactured at ORNL and tested at NETL; design/optimization published in 2022, but detailed test results were not available (robey2022designoptimizationof pages 10-12, robey2022designoptimizationof pages 1-10) |
| Manifold-microchannel compact heat exchanger | Zhang et al. | High-temperature gas-to-gas recuperator/compact heat exchanger | Direct metal laser sintering/LPBF; machine and finishing not published | Inconel 718 | Core approximately 67 × 74 × 27 mm | Nitrogen hot inlet 600°C; air cold inlet 38°C; reported 25% greater heat-transfer density than an optimized plate-fin exchanger at equivalent COP | Laboratory hardware built and thermally tested; date not stated in the available evidence (tano2024additivelymanufacturedhighc pages 37-41, sheykhpoor2023improvingefficiencyof pages 14-15) |
| SGT-700 GV1 first-stage turbine guide vanes | Siemens Energy; E.ON customer engine | Hot-gas-path stationary vanes with AM-enabled in-wall cooling channels in airfoil and platforms | LPBF; HIP is identified in the paper’s process nomenclature, but vane-specific heat treatment details are not published | IN939 nickel-base superalloy | Dimensions and mass not published; three instrumented vanes initially installed | Full field-engine thermal, vibration and oxidation duty; inspections after 2,700, 5,900 and 11,500 operating hours found no cracks or degradation | Three vanes installed March 2021; complete AM vane set subsequently installed for lifetime validation (navrotsky2025gasturbinesperformance pages 4-5) |
| SGT AM GV2 turbine guide-vane set | Siemens Energy; field operators | Industrial gas-turbine hot-gas-path guide vanes with AM cooling architecture | LPBF; machine and post-processing not published | Exact alloy not published in the available excerpt | Dimensions, mass and installed count not published | One turbine accumulated 30,000 h and 70 starts over four years; three others reached up to 8,000 h; oxidation generally ≤100 µm; 7% cooling-flow loss restored by water cleaning | Field validated and replaced at the normal 30,000 h service interval; serial-production approval status not separately stated (navrotsky2025gasturbinesperformance pages 7-9) |
| Hydrogen-capable Dry Low Emission burners for SGT-600, SGT-700 and SGT-800 | Siemens Energy | DLE combustor fuel injectors/burners enabling hydrogen-rich operation in medium-size industrial gas turbines | AM/LPBF is reported at program level; burner machine, alloy, orientation and finishing not published | Exact burner alloy not published | Dimensions, mass, part count and consolidation not published | Offered for fuels containing up to 75 vol% H₂; model-specific pressure, temperature, NOₓ and service-hour data not published | Product offering reported in 2025; AM gas-turbine components collectively exceeded 1.7 million field hours, but burner-only hours were not separated (navrotsky2025gasturbinesperformance pages 1-2, navrotsky2025gasturbinesperformance pages 9-9) |
| STEP turbine stop valve | STEP partnership: GTI Energy, SwRI, GE Vernova; installed at SwRI, San Antonio | Main isolation/control valve upstream of the 10 MWe-class STEP sCO₂ turbine | Three-pour **casting, not additive manufacturing**; included only as an advanced-manufacturing comparator | Haynes 282 | Approximately 9,250 lb (4,196 kg) casting | Plant ultimate design approximately 715°C and 250 bar; valve-specific test conditions not published | Installed/commissioned for STEP; not an AM part and therefore outside the strict AM catalogue (iv2024thestep10 pages 4-7, moore2024step10mwe pages 1-3) |
| Five-nozzle premix/micromix hydrogen injector array | Durocher et al.; McGill-linked research team and collaborators | Fuel-flexible burner combining primary premixed injection with secondary micromix passages | LPBF on EOS M290 machines; external mating surfaces machined after printing | Inconel 625 | Five injectors; full envelope not published; supported roughness 5–20 µm and unsupported roughness 40–80 µm | Atmospheric rig; compressed-air flow up to approximately 2,500 SLPM; micromix-fuel ratio 0–100%; tested-unit effective areas within ±4% | Functional burner array fabricated and tested; results published in 2024 (durocher2024characterizationofa pages 3-4) |
| Space-filling micro-injector/static-mixer and porous pilot plate | Rubio et al.; Fraunhofer/University collaborators | Fuel-flexible gas-turbine injector and flashback arrestor for hydrogen, ammonia-derived fuels and hydrocarbons | PBF-LB/M; 75 W, 1,000 mm/s, 20 µm layers and 30 µm spot under argon for reported solid walls | Inconel 718 | 400 µm microchannels; 200 µm micropores; nominal porous-region porosity 0.32 | Demonstrated with 80% H₂/20% CH₄ and air at equivalence ratio 0.55; 1,647 K adiabatic flame temperature; pilot-plate heat loss 200–400 K | Experimental development hardware reported in 2025; engine qualification and field deployment not reported (rubio2025amenabledinjection pages 2-3) |
| Integrated cylindrical recuperator and combustion chamber | HiETA Technologies | Counterflow micro-gas-turbine combustor/recuperator with indirect fuel preheating; larger hot-gas than cold-gas conduits | AM-enabled configuration referenced through a UK patent; exact AM process and machine not published | Material not published | Dimensions, mass and channel sizes not published | Real-condition heat-transfer performance, pressure ratio, temperature and pressure not published | Patented design; fabrication and operating-test status could not be verified from the available public source (sheykhpoor2023improvingefficiencyof pages 14-15) |


*Table: Summary of publicly documented metal-AM energy hardware, including process, material, geometry, operating conditions and maturity. Entries whose additive-manufacturing status is unverified—or demonstrably non-AM—are explicitly flagged.*

---

## Detailed Part Descriptions

### 1. SS 316L Cathode Bipolar Plate for PEM Electrolyzer (Yang et al., UTK/ORNL)

**Part and operator:** Cathode bipolar plate with a parallel flow field for a proton exchange membrane electrolyzer cell (PEMEC), developed by Yang et al. at the University of Tennessee Knoxville and fabricated at Oak Ridge National Laboratory (yang2017additivemanufacturedbipolar pages 1-2, yang2018developmentofwater pages 51-58).

**System role:** The bipolar plate distributes water/gas and conducts current on the cathode side of the PEMEC; it also replaces a separate current distributor, reducing interfacial contact resistance.

**Process and material:** Selective laser melting (SLM) on a Renishaw AM250; 316L stainless steel powder (spherical, 15–45 µm); 200 W laser power, 50 µm layer thickness, 60 µm point spacing, 80 µs exposure time, 110 µm hatch spacing, ~0.64 m/s beam speed. Post-processing included mechanical polishing (SiC #250–#1200) (yang2018developmentofwater pages 65-70).

**Dimensions:** Active area 5 cm²; plate mass ~148 g; external envelope not published. Authors note single plates approaching 0.3 m² are feasible (yang2018developmentofwater pages 51-58).

**Consolidation and savings:** The integrated design merged the bipolar plate, current distributor, and gasket into a single AM part, eliminating multiple interfaces (yang2018developmentofwater pages 65-70).

**Performance:** At 80 °C and 2.0 A/cm², the AM cell reached 1.779 V versus 1.880 V for a conventional graphite-BP cell (83.4% vs. 78.9% efficiency). Ohmic resistance was 0.129 Ω·cm² versus 0.203 Ω·cm² for the conventional cell (yang2018developmentofwater pages 51-58). Three plates were printed simultaneously in ~1.6 h, and the integrated version achieved 86.48% energy efficiency at 2 A/cm² (yang2018developmentofwater pages 65-70).

**Qualification:** Laboratory-scale in-situ electrochemical testing; no code or standards qualification was reported.

**Status:** Laboratory prototype, published 2017–2018.

**Source:** Yang et al., *Int. J. Hydrogen Energy*, 42:14734–14740, 2017 (DOI: 10.1016/j.ijhydene.2017.04.100); Yang, UTK dissertation, 2018.

---

### 2. Titanium Liquid/Gas Diffusion Layer for PEM Electrolyzer (Mo et al.)

**Part:** EBM-fabricated titanium LGDL intended as a porous transport layer between the bipolar plate and the anode catalyst layer in a PEM electrolyzer (yang2018developmentofwater pages 28-33, yang2018developmentofwater pages 22-28).

**Process:** Electron beam melting (EBM); machine and post-processing details not published.

**Performance:** Both pore size and electrochemical performance were reported as unsatisfactory; the part motivated further work on alternative AM approaches for titanium LGDLs (yang2018developmentofwater pages 22-28).

**Status:** Early developmental prototype; date prior to 2018.

---

### 3. Sandia Fractal-Like Meso-Scale Solar Receiver Structures

**Part and operator:** Six meso-scale receiver geometries (flat plate baseline, 0°/30°/45°-offset tubes, diamond tubes, offset rectangles) fabricated for Sandia National Laboratories by GPI Prototype & Manufacturing Services (yellowhair2015testingandoptical pages 3-6).

**System role:** Fluid-carrying absorber elements for CSP central receivers, designed to increase light trapping and effective solar absorptance without requiring degradable coatings.

**Process and material:** Metal powder-bed fusion (PBF) using Inconel 718; each part 5 cm tall; build parameters and post-processing not published (yellowhair2015testingandoptical pages 3-6, yellowhair2015testingandoptical pages 1-3).

**Performance:** On-sun testing in Sandia's 16 kW_th National Solar Thermal Test Facility solar furnace at ~30 W/cm² (5% attenuator) for up to 2 min; surfaces reached 600–700 °C. For a material with 86% intrinsic absorptance, effective absorptance increased to 92% via light trapping; for 60% intrinsic absorptance (alumina), it increased to 73%. Post-exposure flat-plate reflectance dropped from 24% to 14% due to in-situ oxidation (yellowhair2015testingandoptical pages 3-6, yellowhair2015testingandoptical pages 6-11, yellowhair2015testingandoptical pages 1-3).

**Qualification:** Research prototypes; on-sun optical and infrared characterization only. No structural or pressure testing reported.

**Status:** Fabricated and on-sun tested by 2015.

**Source:** Yellowhair et al., SPIE Proc. 9559:95590A, 2015 (DOI: 10.1117/12.2186647). Geometry shown in Figs. 3 and 7 of this paper.

---

### 4. Sandia Bladed Solar Receiver (Inconel 625)

**Part:** Horizontal bladed receiver structure for CSP, fabricated from Inconel 625 tubes with internal welds, caps, headers, and full-penetration seam welds (ho2017overviewofcentral pages 22-31).

**Performance:** On-sun testing demonstrated ~5% higher thermal efficiency than a flat receiver. Fabrication details suggest conventional methods (welding, not AM), so this part is included only as a system-context comparator.

**Source:** Ho, OSA/SPIE, 2017 (DOI: 10.1364/pv.2017.jtu2a.1).

---

### 5. Micro-Pin Array sCO₂ Solar Receiver Panel (CMU/UC Davis, Haynes 282)

**Part and operator:** Direct sCO₂ solar thermal receiver panel with an internal micro-pin heat-transfer core, printed at Carnegie Mellon University's Next Manufacturing Center and tested at UC Davis (marshall2023designofadditivelya pages 91-94, marshall2023designofadditivelyc pages 91-94).

**System role:** Heated directly by concentrated sunlight; delivers high-temperature sCO₂ (720 °C outlet) to a Brayton power cycle.

**Process and material:** LPBF (exact machine not published); Haynes 282 (H282) selected for 100,000-hour creep life at temperature. The second receiver was machined to remove surface roughness and given two heat treatments.

**Performance:** Design: 500 °C inlet, 720 °C outlet, 200 bar, 100 W/cm² flux, 0.36% predicted pressure drop. Both panels passed cold hydrostatic testing to 200 bar. The first panel failed during high-temperature testing (surface roughness-initiated cracking). The second panel sustained 750 °C and 200 bar for 2 h without leakage and survived 20 full pressurization/relief cycles. FEA showed header-corner stresses up to 180 MPa; edge insulation reduced peak temperatures by 320 °C (marshall2023designofadditivelya pages 91-94, marshall2023designofadditivelyc pages 91-94).

**Status:** Development hardware, 2023; plant-scale qualification not attempted.

**Source:** Marshall, CMU thesis/UC Davis, 2023 (and associated ASME GT papers).

---

### 6. NREL Modular Molten-Salt-to-sCO₂ Primary Heat Exchanger (Haynes 282)

**Part and operator:** Scalable LPBF primary heat exchanger designed by NREL and printed at Carnegie Mellon University for CSP applications (tano2024additivelymanufacturedhigha pages 191-196).

**System role:** Couples chloride-molten-salt thermal-energy storage to the sCO₂ power block; pin arrays on the sCO₂ side and lattice structures on the salt side.

**Process and material:** LPBF on a single-laser EOS M290 (25 × 25 cm bed); Haynes 282 (Haynes 230 also investigated). Four cores with five hot/cold channel pairs each were assembled into a 20-pair experimental unit.

**Dimensions:** One module ~24 × 24 × 20 cm, 167.5 kW predicted; six-module ~1 MW assembly ~48 × 60 × 20 cm (tano2024additivelymanufacturedhigha pages 191-196).

**Performance:** Baseline model (salt/sCO₂): 720 °C hot inlet, 500 °C cold inlet, effectiveness 0.948, volumetric power density 16.8 MW/m³. Experimental tests used heated air (not salt) on the hot side at 100–200 bar sCO₂, measuring 3.0–8.4 kW heat transfer; model predictions agreed closely (tano2024additivelymanufacturedhigha pages 191-196).

**Status:** Sub-scale demonstration (air–sCO₂), ~2023–2024; full salt-loop testing not yet reported.

**Source:** Tano, NREL thesis/report, 2024.

---

### 7. University of Wisconsin 30 kW Haynes 282 sCO₂ Turbine (ARPA-E HITEMMP)

**Part and operator:** Internally cooled radial turbine-generator rated at 30 kW, designed as a prototype of the middle of three expansion stages for a high-temperature sCO₂ recompression Brayton cycle. Manufactured by Raytheon Technology Research Center for the University of Wisconsin–Madison under the ARPA-E HITEMMP program (grotjan2025experimentalvalidationof pages 2-3, grotjan2025experimentalvalidationof pages 1-2, grotjan2024designofa pages 1-3).

**Process and material:** Additively manufactured from Haynes 282 with advanced internal cooling channels. The specific AM process, machine, and build parameters are proprietary (grotjan2024designofa pages 3-6).

**Operating conditions:** Design point 800 °C turbine inlet, 11 MPa, 0.43 kg/s mass flow, 80,000 rpm. Emergency shutdown at 87,000 rpm; overspeed limit 96,800 rpm (grotjan2024designofa pages 8-11).

**Test facility:** Includes a Hydro-Pac LX single-stage dual-piston compressor, three recuperation stages (brazed-plate, 316SS PCHE, and two parallel AM Haynes 282 recuperators), and 120 kW direct-electrical-resistance heating. Validation testing reached 700 °C, 9 MPa, and 0.40 kg/s using an orifice as the expansion device; ISO 5167-2 predicted mass flow within 0.5–7.5% deviation (grotjan2025experimentalvalidationof pages 2-3, grotjan2025experimentalvalidationof pages 1-2).

**Status:** Test facility validated 2024–2025; turbine testing described as forthcoming.

**Source:** Grotjan et al., *ASME J. Eng. Gas Turbines Power*, 2025 (DOI: 10.1115/1.4069021); Grotjan & Nellis, 2024 (ASME GT papers).

---

### 8. University of Wisconsin AM Haynes 282 High-Temperature Recuperators

**Part:** A pair of parallel AM Haynes 282 recuperators providing the highest-temperature recuperation stage in the Wisconsin sCO₂ test loop (grotjan2024designofa pages 3-6, grotjan2025experimentalvalidationof pages 2-3). These were designed, fabricated, and tested as part of the same ARPA-E HITEMMP project. Component-specific dimensions and thermal test data are not published separately.

---

### 9. GE Research Binder-Jet 316L High-Temperature Recuperator Core (DOE SETO)

**Part and operator:** Binder-jet additively manufactured (BJAM) 316L stainless steel high-temperature recuperator core for CSP sCO₂ power blocks, developed by GE Research under DOE Award DE-EE0008737 (gerstler2023binderjetadditive pages 1-2, gerstler2023binderjetadditive pages 12-14).

**System role:** High-temperature recuperator (HTR) in a recompression sCO₂ cycle; recuperators represent >50% of power-block cost.

**Process and material:** Binder jet AM with gas-atomized 316L powder, followed by curing, depowdering, and sintering to ~98–98.7% density. The design uses curved trifurcating flow cells with 1–2 mm channels, dividing/merging every 1–3 diameters (gerstler2023binderjetadditive pages 1-2, gerstler2023binderjetadditive pages 2-4).

**Performance targets:** Cyclic service near 590 °C, >90 bar; creep design point ~588 °C/68 MPa. Tensile properties comparable to cast 316L from RT to 580 °C (YS from 31.0 ksi at RT to 18.3 ksi at 580 °C; UTS from 80.5 to 50.3 ksi). Accelerated creep testing at 600–700 °C and 170–300 MPa showed rupture in 2.4–106.2 h; Larson-Miller extrapolation projected >20-year life at design conditions, though at the low end of published wrought/welded data (gerstler2023binderjetadditive pages 8-10, gerstler2023binderjetadditive pages 10-12).

**Savings claims:** >50% reduction in HX volume, mass, and projected cost versus conventional PCHEs (gerstler2023binderjetadditive pages 1-2).

**Status:** Material and process qualification published 2023; full recuperator operating test not reported.

**Source:** Gerstler et al., *Metals* 13:617, 2023 (DOI: 10.3390/met13030617).

---

### 10. ORNL/NETL 5 kW Plate Pin-Fin sCO₂ Recuperator Prototype

**Part and operator:** Additively manufactured plate pin-fin (PPF) counterflow heat exchanger prototype, designed by NETL and manufactured at ORNL (robey2022designoptimizationof pages 10-12, robey2022designoptimizationof pages 1-10).

**Process:** LPBF; assumed minimum feature size 0.3 mm. Specific machine, alloy, and post-processing details are not published in the available source.

**Design:** Hot side 800 K / 9 MPa; cold side 400 K / 25 MPa; heat duty >5 kW; >97% effectiveness target; <0.13 MPa pressure drop. Baseline design: 2,194 flow cells, ~66.3 kg. Steepest-descent optimization reduced the core to ~0.92 kg (6 cells) with material requirement ~0.216 kg/kW and pressure drop ~5× lower than the PCHE benchmark (robey2022designoptimizationof pages 10-12, robey2022designoptimizationof pages 1-10).

**Status:** Prototype manufactured at ORNL and tested at NETL; design optimization published 2022.

**Source:** Robey et al., *Energy*, 251:123961, 2022 (DOI: 10.1016/j.energy.2022.123961).

---

### 11. Zhang et al. Inconel 718 Manifold-Microchannel Heat Exchanger

**Part:** Compact manifold-microchannel heat exchanger fabricated by direct metal laser sintering (DMLS) using Inconel 718 (tano2024additivelymanufacturedhighc pages 37-41).

**Dimensions:** Core ~67 × 74 × 27 mm (sheykhpoor2023improvingefficiencyof pages 14-15).

**Performance:** Tested with nitrogen (hot inlet 600 °C) and air (cold inlet 38 °C); reported 25% higher heat-transfer density than an optimized plate-fin exchanger at equivalent COP (tano2024additivelymanufacturedhighc pages 37-41).

**Status:** Laboratory prototype; AM machine, post-processing, and institutional affiliation not fully identified in the available evidence.

---

### 12. Siemens Energy SGT-700 AM First-Stage Guide Vane (GV1, IN939)

**Part and operator:** Additively manufactured first-stage guide vane (GV1) for the SGT-700 industrial gas turbine, fabricated by Siemens Energy and installed in an E.ON customer engine (navrotsky2025gasturbinesperformance pages 4-5).

**System role:** Hot-gas-path stationary vane with AM-enabled in-wall cooling channels in the airfoil and platforms, designed to reduce cooling-air consumption and improve turbine efficiency.

**Process and material:** LPBF; IN939 nickel-base superalloy. HIP is listed in the paper's nomenclature; vane-specific heat-treatment details are not published.

**Field validation:** Three instrumented vanes installed March 2021. Thermal testing confirmed good agreement between predicted and measured metal temperatures. Borescope inspections at 2,700, 5,900, and 11,500 operating hours found no degradation or cracks. A complete AM vane set was subsequently installed for lifetime validation (navrotsky2025gasturbinesperformance pages 4-5).

**AM fleet total:** Siemens Energy reports >1,700,000 accumulated operating hours on AM gas-turbine components (navrotsky2025gasturbinesperformance pages 1-2, navrotsky2025gasturbinesperformance pages 9-9).

**Source:** Navrotsky et al., *E3S Web Conf.* 663:01011, 2025 (DOI: 10.1051/e3sconf/202566301011).

---

### 13. Siemens Energy AM GV2 Guide Vanes (30,000 h Field Service)

**Part:** AM second-stage guide vanes installed in multiple industrial gas turbines. One engine accumulated 30,000 h and 70 starts over four years; three others operated up to 8,000 h. Post-service inspections found no cracking, pores, blockages, delamination, or interface irregularities; oxidation ≤100 µm. Vanes were replaced at the normal 30,000 h service interval (navrotsky2025gasturbinesperformance pages 7-9).

---

### 14. Siemens Energy H₂-Capable AM DLE Burners (SGT-600/700/800)

**Part and operator:** Additively manufactured Dry Low Emission (DLE) burners enabling hydrogen-rich fuel operation for the SGT-600, SGT-700, and SGT-800 medium-size industrial gas turbines (navrotsky2025gasturbinesperformance pages 1-2).

**Capability:** Offered for fuels containing up to 75 vol% H₂. AM enables complex internal fuel-mixing and cooling geometries that conventional manufacturing cannot achieve.

**Details published:** Process confirmed as LPBF at the program level; burner alloy, dimensions, specific NOₓ performance, and operating hours are not separately published for the burner component (navrotsky2025gasturbinesperformance pages 1-2, navrotsky2025gasturbinesperformance pages 9-9).

**Status:** Commercial product offering as of 2025.

---

### 15. Five-Nozzle Premix/Micromix Hydrogen Injector Array (Durocher et al.)

**Part:** Five-nozzle modular hydrogen injector array with primary premixed and secondary micromix fuel passages, fabricated by LPBF on EOS M290 machines using Inconel 625 (durocher2024characterizationofa pages 3-4).

**System role:** Fuel-flexible burner for gas-turbine applications, tested from pure methane to pure hydrogen.

**Post-processing:** External mating surfaces machined after printing; supported-surface roughness 5–20 µm, unsupported 40–80 µm.

**Testing:** Atmospheric rig, compressed air up to ~2,500 SLPM; micromix-fuel ratio 0–100%; tested unit effective areas within ±4% (durocher2024characterizationofa pages 3-4).

**Source:** Durocher et al., *Appl. Energy Combust. Sci.* 18:100260, 2024 (DOI: 10.1016/j.jaecs.2024.100260).

---

### 16. AM Space-Filling Micro-Injector and Porous Pilot Plate (Rubio et al., IN718)

**Part:** Additively manufactured static mixer, fuel distributor, and flashback arrestor with 400 µm microchannels and 200 µm micropores; porous pilot plate with thermocouples; manufactured by PBF-LB/M in Inconel 718 (75 W, 1000 mm/s, 20 µm layers, 30 µm spot, argon) (rubio2025amenabledinjection pages 2-3).

**Testing:** Demonstrated with 80% H₂/20% CH₄ and air at Φ = 0.55 (adiabatic flame temperature 1,647 K); pilot-plate heat losses 200–400 K.

**Source:** Rubio et al., *E3S Web Conf.* 663:01012, 2025 (DOI: 10.1051/e3sconf/202566301012).

---

### 17. HiETA Integrated Recuperator/Combustion Chamber

**Part:** Counterflow micro-gas-turbine combustor and recuperator integrated into a single cylindrical AM unit, with indirect fuel preheating and larger-diameter hot-gas conduits (sheykhpoor2023improvingefficiencyof pages 14-15).

**Status:** Patented in the UK. Exact AM process, material, dimensions, and test data are not published in the available sources.

**Source:** Referenced in Sheykhpoor et al., *Int. J. Adv. Manuf. Technol.*, 2023 (DOI: 10.1007/s00170-023-11396-z).

---

## Parts Noted But Not Fully Verified in Available Sources

Several additional parts or programs were identified in literature references but could not be fully documented from the available retrieved sources:

- **Fabrisonic UAM heat exchangers** in copper and aluminum are referenced but specific energy-sector units with dimensions were not found in full-text sources.
- **Conflux Technology** manufactured a gas-duct heat exchanger in Monel K-500, mentioned in review literature, but detailed energy-application specifications were not available.
- **Oregon State University / NETL** micro-laminated pin-array sCO₂ receivers (Rasouli et al., 2024) were cited in bibliographies but the full paper with on-sun performance data was unobtainable.
- **ORNL HITEMMP ceramic heat exchangers** (SiC binder-jet) were referenced but only sub-scale coupon-level air testing (42–250 °C) was documented.
- **Sánchez-Molina et al.** (2021) reported AM bipolar plates for PEM water electrolysis but the full paper was unobtainable.

---

## Limitations and Caveats

Many of the parts cataloged above are laboratory or development-stage prototypes, not qualified or deployed hardware. Detailed dimensions, mass, and build orientation are frequently withheld as proprietary, particularly for the Siemens Energy burner/vane program and the Wisconsin/Raytheon turbine. Qualification against energy-sector codes (ASME BPVC, API, DNV, NACE) was not reported for any of the parts found; the most advanced qualification evidence is the Siemens Energy field-validation program with >1.7 million accumulated operating hours on AM gas-turbine components (navrotsky2025gasturbinesperformance pages 9-9). For the small desktop LPBF machine described in the query context (112 × 51 mm and 40 mm diameter build plates), the most directly reproducible parts are the Yang et al. 316L electrolyzer bipolar plates (5 cm² active area, ~148 g), the Sandia fractal-like receiver elements (5 cm tall Inconel 718), and the Zhang et al. IN718 manifold-microchannel HX (67 × 74 × 27 mm).

References

1. (yang2017additivemanufacturedbipolar pages 1-2): Gaoqiang Yang, Jingke Mo, Zhenye Kang, Frederick A. List, Johney B. Green, Sudarsanam S. Babu, and Feng-Yuan Zhang. Additive manufactured bipolar plate for high-efficiency hydrogen production in proton exchange membrane electrolyzer cells. International Journal of Hydrogen Energy, 42:14734-14740, May 2017. URL: https://doi.org/10.1016/j.ijhydene.2017.04.100, doi:10.1016/j.ijhydene.2017.04.100. This article has 125 citations and is from a peer-reviewed journal.

2. (yang2018developmentofwater pages 51-58): G Yang. Development of water electrolyzers with additive manufacturing for efficient and low-cost energy conversion and storage. Unknown journal, 2018.

3. (yang2018developmentofwater pages 65-70): G Yang. Development of water electrolyzers with additive manufacturing for efficient and low-cost energy conversion and storage. Unknown journal, 2018.

4. (yang2018developmentofwater pages 28-33): G Yang. Development of water electrolyzers with additive manufacturing for efficient and low-cost energy conversion and storage. Unknown journal, 2018.

5. (yang2018developmentofwater pages 22-28): G Yang. Development of water electrolyzers with additive manufacturing for efficient and low-cost energy conversion and storage. Unknown journal, 2018.

6. (yellowhair2015testingandoptical pages 3-6): Julius Yellowhair, Clifford K. Ho, Jesus D. Ortega, Joshua M. Christian, and Charles E. Andraka. Testing and optical modeling of novel concentrating solar receiver geometries to increase light trapping and effective solar absorptance. SPIE Proceedings, 9559:95590A, Sep 2015. URL: https://doi.org/10.1117/12.2186647, doi:10.1117/12.2186647. This article has 21 citations.

7. (yellowhair2015testingandoptical pages 6-11): Julius Yellowhair, Clifford K. Ho, Jesus D. Ortega, Joshua M. Christian, and Charles E. Andraka. Testing and optical modeling of novel concentrating solar receiver geometries to increase light trapping and effective solar absorptance. SPIE Proceedings, 9559:95590A, Sep 2015. URL: https://doi.org/10.1117/12.2186647, doi:10.1117/12.2186647. This article has 21 citations.

8. (yellowhair2015testingandoptical pages 1-3): Julius Yellowhair, Clifford K. Ho, Jesus D. Ortega, Joshua M. Christian, and Charles E. Andraka. Testing and optical modeling of novel concentrating solar receiver geometries to increase light trapping and effective solar absorptance. SPIE Proceedings, 9559:95590A, Sep 2015. URL: https://doi.org/10.1117/12.2186647, doi:10.1117/12.2186647. This article has 21 citations.

9. (ho2017overviewofcentral pages 22-31): CK Ho. Overview of central receiver systems for concentrating solar power: optical advancements and needs. ArXiv, pages JTu2A.1, Nov 2017. URL: https://doi.org/10.1364/pv.2017.jtu2a.1, doi:10.1364/pv.2017.jtu2a.1. This article has 5 citations.

10. (marshall2023designofadditivelya pages 91-94): AP Marshall. Design of additively manufactured micro-pin array solar thermal receiver panels for sco2 power cycles. Unknown journal, 2023.

11. (marshall2023designofadditivelyc pages 91-94): AP Marshall. Design of additively manufactured micro-pin array solar thermal receiver panels for sco2 power cycles. Unknown journal, 2023.

12. (tano2024additivelymanufacturedhigha pages 191-196): INT Tano. Additively manufactured high pressure high temperature heat exchangers for solar thermal applications. Unknown journal, 2024.

13. (grotjan2025experimentalvalidationof pages 2-3): Anthony M. Grotjan, Tiago A. Moreira, Dan J. Thoma, Bruce C. Beihoff, Gregory F. Nellis, and Mark H. Anderson. Experimental validation of a high-temperature test facility for future additive manufactured supercritical carbon dioxide turbine testing. Journal of Engineering for Gas Turbines and Power, pages 1-42, Jun 2025. URL: https://doi.org/10.1115/1.4069021, doi:10.1115/1.4069021. This article has 1 citations.

14. (grotjan2025experimentalvalidationof pages 1-2): Anthony M. Grotjan, Tiago A. Moreira, Dan J. Thoma, Bruce C. Beihoff, Gregory F. Nellis, and Mark H. Anderson. Experimental validation of a high-temperature test facility for future additive manufactured supercritical carbon dioxide turbine testing. Journal of Engineering for Gas Turbines and Power, pages 1-42, Jun 2025. URL: https://doi.org/10.1115/1.4069021, doi:10.1115/1.4069021. This article has 1 citations.

15. (grotjan2024designofa pages 1-3): AM Grotjan and GF Nellis. Design of a high-temperature test facility for an additive manufactured supercritical carbon dioxide turbine. Unknown journal, 2024.

16. (grotjan2024designofa pages 8-11): AM Grotjan and GF Nellis. Design of a high-temperature test facility for an additive manufactured supercritical carbon dioxide turbine. Unknown journal, 2024.

17. (grotjan2024designofa pages 3-6): AM Grotjan and GF Nellis. Design of a high-temperature test facility for an additive manufactured supercritical carbon dioxide turbine. Unknown journal, 2024.

18. (gerstler2023binderjetadditive pages 1-2): William D. Gerstler, Ananda Barua, Shenyan Huang, Daniel J. Erno, Yongxiang Wang, Siyeong Ju, and Naveenan Thiagarajan. Binder jet additive manufacturing process and material characterization for high temperature heat exchangers used in concentrated solar power applications. Metals, 13:617, Mar 2023. URL: https://doi.org/10.3390/met13030617, doi:10.3390/met13030617. This article has 10 citations.

19. (gerstler2023binderjetadditive pages 8-10): William D. Gerstler, Ananda Barua, Shenyan Huang, Daniel J. Erno, Yongxiang Wang, Siyeong Ju, and Naveenan Thiagarajan. Binder jet additive manufacturing process and material characterization for high temperature heat exchangers used in concentrated solar power applications. Metals, 13:617, Mar 2023. URL: https://doi.org/10.3390/met13030617, doi:10.3390/met13030617. This article has 10 citations.

20. (gerstler2023binderjetadditive pages 10-12): William D. Gerstler, Ananda Barua, Shenyan Huang, Daniel J. Erno, Yongxiang Wang, Siyeong Ju, and Naveenan Thiagarajan. Binder jet additive manufacturing process and material characterization for high temperature heat exchangers used in concentrated solar power applications. Metals, 13:617, Mar 2023. URL: https://doi.org/10.3390/met13030617, doi:10.3390/met13030617. This article has 10 citations.

21. (gerstler2023binderjetadditive pages 12-14): William D. Gerstler, Ananda Barua, Shenyan Huang, Daniel J. Erno, Yongxiang Wang, Siyeong Ju, and Naveenan Thiagarajan. Binder jet additive manufacturing process and material characterization for high temperature heat exchangers used in concentrated solar power applications. Metals, 13:617, Mar 2023. URL: https://doi.org/10.3390/met13030617, doi:10.3390/met13030617. This article has 10 citations.

22. (robey2022designoptimizationof pages 10-12): Ed Robey, Sridharan Ramesh, Adrian S. Sabau, Abas Abdoli, James Black, Doug Straub, and Joe Yip. Design optimization of an additively manufactured prototype recuperator for supercritical co2 power cycles. Energy, 251:123961, Jul 2022. URL: https://doi.org/10.1016/j.energy.2022.123961, doi:10.1016/j.energy.2022.123961. This article has 31 citations and is from a highest quality peer-reviewed journal.

23. (robey2022designoptimizationof pages 1-10): Ed Robey, Sridharan Ramesh, Adrian S. Sabau, Abas Abdoli, James Black, Doug Straub, and Joe Yip. Design optimization of an additively manufactured prototype recuperator for supercritical co2 power cycles. Energy, 251:123961, Jul 2022. URL: https://doi.org/10.1016/j.energy.2022.123961, doi:10.1016/j.energy.2022.123961. This article has 31 citations and is from a highest quality peer-reviewed journal.

24. (tano2024additivelymanufacturedhighc pages 37-41): INT Tano. Additively manufactured high pressure high temperature heat exchangers for solar. Unknown journal, 2024.

25. (sheykhpoor2023improvingefficiencyof pages 14-15): Hossein Sheykhpoor, Hamidreza Gohari Darabkhani, and Abdul Waheed Awan. Improving efficiency of micro gas turbine systems by integration of combustor and recuperator using additive manufacturing techniques. The International Journal of Advanced Manufacturing Technology, pages 1-22, May 2023. URL: https://doi.org/10.1007/s00170-023-11396-z, doi:10.1007/s00170-023-11396-z. This article has 19 citations.

26. (navrotsky2025gasturbinesperformance pages 4-5): Vladimir Navrotsky, Sebastian Piegert, Ilya Fedorov, and Oleg Naryzhnyy. Gas turbines performance improvement enabled by additive manufacturing. E3S Web of Conferences, 663:01011, Jan 2025. URL: https://doi.org/10.1051/e3sconf/202566301011, doi:10.1051/e3sconf/202566301011. This article has 0 citations and is from a peer-reviewed journal.

27. (navrotsky2025gasturbinesperformance pages 7-9): Vladimir Navrotsky, Sebastian Piegert, Ilya Fedorov, and Oleg Naryzhnyy. Gas turbines performance improvement enabled by additive manufacturing. E3S Web of Conferences, 663:01011, Jan 2025. URL: https://doi.org/10.1051/e3sconf/202566301011, doi:10.1051/e3sconf/202566301011. This article has 0 citations and is from a peer-reviewed journal.

28. (navrotsky2025gasturbinesperformance pages 1-2): Vladimir Navrotsky, Sebastian Piegert, Ilya Fedorov, and Oleg Naryzhnyy. Gas turbines performance improvement enabled by additive manufacturing. E3S Web of Conferences, 663:01011, Jan 2025. URL: https://doi.org/10.1051/e3sconf/202566301011, doi:10.1051/e3sconf/202566301011. This article has 0 citations and is from a peer-reviewed journal.

29. (navrotsky2025gasturbinesperformance pages 9-9): Vladimir Navrotsky, Sebastian Piegert, Ilya Fedorov, and Oleg Naryzhnyy. Gas turbines performance improvement enabled by additive manufacturing. E3S Web of Conferences, 663:01011, Jan 2025. URL: https://doi.org/10.1051/e3sconf/202566301011, doi:10.1051/e3sconf/202566301011. This article has 0 citations and is from a peer-reviewed journal.

30. (iv2024thestep10 pages 4-7): WW Follett IV, J Moore, and J Wade. The step 10 mwe sco2 pilot installation and commissioning status update. Unknown journal, 2024.

31. (moore2024step10mwe pages 1-3): J Moore, J Wade, and J Klaerner. Step 10 mwe sco2 turbine design, assembly and commissioning. Unknown journal, 2024.

32. (durocher2024characterizationofa pages 3-4): Antoine Durocher, Luming Fan, Marc Füri, Gilles Bourque, Julien Sirois, David May, Jeffrey M. Bergthorson, Sean Yun, and Patrizio Vena. Characterization of a 5-nozzle array using premix/micromix injection for hydrogen. Applications in Energy and Combustion Science, 18:100260, Jun 2024. URL: https://doi.org/10.1016/j.jaecs.2024.100260, doi:10.1016/j.jaecs.2024.100260. This article has 35 citations and is from a peer-reviewed journal.

33. (rubio2025amenabledinjection pages 2-3): Vicente Rubio, Jihwan Ahn, Clemens Maucher, Hans-Christian Möhring, and Fabian Hampp. Am enabled injection systems for enhanced fuel flexibility. E3S Web of Conferences, 663:01012, Jan 2025. URL: https://doi.org/10.1051/e3sconf/202566301012, doi:10.1051/e3sconf/202566301012. This article has 3 citations and is from a peer-reviewed journal.

34. (gerstler2023binderjetadditive pages 2-4): William D. Gerstler, Ananda Barua, Shenyan Huang, Daniel J. Erno, Yongxiang Wang, Siyeong Ju, and Naveenan Thiagarajan. Binder jet additive manufacturing process and material characterization for high temperature heat exchangers used in concentrated solar power applications. Metals, 13:617, Mar 2023. URL: https://doi.org/10.3390/met13030617, doi:10.3390/met13030617. This article has 10 citations.
