Question: Context. A university lab is building a small desktop laser powder bed fusion (LPBF) machine: a 400 W single-mode
1070 nm fiber laser with a galvo scanner (76 um spot), argon, 30 um layers, a 112 x 51 mm build plate (11 mm tall
builds) and a 40 mm diameter plate (15 mm builds); AlSi10Mg first, then 316L, nickel and titanium alloys. To pick
realistic test pieces, it is cataloging REAL maritime and naval parts (surface ships, the non-nuclear systems of
submarines, offshore platforms and commercial shipping) that have been made by metal additive manufacturing: LPBF
first but also DED (powder and wire, including WAAM, EBAM and laser-wire), cold spray, binder jetting and others. It
will make CAD reconstructions of each from public geometry (papers, Navy and shipyard releases, DVIDS, class-society
approvals, patents, company case studies, photos).

For EVERY specific, named part you can find (not generic test coupons or hypothetical designs), give:
1. the part, the navy / shipyard / OEM / shipowner / supplier, and the ship class, hull or platform it is on;
2. its role in the larger system: subsystem, function, and what it connects to;
3. process, machine model, material (e.g. nickel-aluminum bronze, 70/30 or 90/10 copper-nickel, duplex or
   super-duplex stainless, 316L, Inconel 625, Monel K-500, Ti-6Al-4V), and heat treatment / HIP / finishing;
4. size, mass, build orientation, with numbers where published;
5. what it replaced (a casting, a forging, an obsolete spare) and the savings in lead time, cost or mass;
6. performance requirements: seawater corrosion, pressure (e.g. submarine depth, piping class), temperature,
   shock (e.g. MIL-S-901D), vibration, fatigue, cavitation and erosion;
7. qualification and certification: NAVSEA technical warrant or approval (e.g. NAVSEA Technical Publication
   T9074-AX-GIB-010/100), Level I / SUBSAFE status if public, class-society approval (ABS, DNV, Lloyd's Register,
   Bureau Veritas, ClassNK, KR), standards used (e.g. ASTM F3184, F3187, AWS D20.1, ISO/ASTM 52900 series, DNV-ST-B203,
   ABS Guide for Additive Manufacturing), test results (tensile, fatigue, corrosion, hydrostatic, shock), CT/NDE;
8. status (development, tested, installed aboard for evaluation, approved, in service, in serial production) with dates;
9. sources with DOI or URL, and which figure or table in each source shows the part's geometry or dimensions.
Prefer primary sources (NAVSEA, NAVSEA warfare centers, DVIDS and navy.mil releases, shipyard and OEM statements,
class-society releases, journal and conference papers, patents). Say clearly when a number is not published. Skip
anything marked CUI, distribution-limited, ITAR or export-controlled, and skip naval nuclear propulsion entirely
(reactor plant and its propulsion steam plant). Be exhaustive: list as many distinct real parts as you can find, as
a table first and then a short paragraph per part.

Scope: rotating and flow parts on ships, submarines (non-nuclear systems) and platforms: propellers and propeller
blades (e.g. the Naval Group propeller for the French Navy minehunter Andromede, Damen/RAMLAB WAAMpeller, Nakashima,
Kongsberg, Wartsila and Rolls-Royce Kamewa propeller and waterjet parts, Hydro-Quebec or other WAAM blade repairs),
propeller hubs and boss caps, tunnel and azimuth thruster parts, waterjet impellers and stators, seawater, fire,
ballast, bilge and cargo pump impellers, casings and wear rings, valve bodies, bonnets, discs, seats, trim and
manifolds (gate, globe, ball, butterfly, check, relief and hydraulic manifolds), strainers and drains, heat
exchangers and coolers (shell and tube, plate, printed-circuit), diesel and gas-turbine parts on ships (including
marine versions of aero-derivative gas turbines such as the LM2500 and MT30 only where the printed part is
marine-specific), steering gear and stabilizer parts, and deck machinery (winch, crane and mooring parts). Give the
diameter, blade count, mass and pitch of propellers and impellers, and the size, pressure class and connection
standard of valves and pump casings, where published.

# Catalog of Real Additively Manufactured Maritime and Naval Rotating and Flow-System Parts

## 1. Summary Table

The following table consolidates every specific, named part identified in publicly available literature. Where a data field has not been published, it is explicitly marked rather than inferred.

| Part # | Part Name | Supplier/OEM | Ship/Platform | Process | Material | Key Dimensions | Certification | Status (year) | Replaced |
|---:|---|---|---|---|---|---|---|---|---|
| 1 | WAAMpeller | RAMLAB; Promarin; Autodesk; Damen Shipyards | Damen Stan Tug 1606 | WAAM / DED-Arc; 298 deposited layers | Nickel-aluminum bronze (NAB); 1.2 mm wire | Three blades; reported Ø1.35 m; 180 kg after finishing. Another review reports 400 kg, so mass/configuration should be checked against the primary release | Bureau Veritas supervised manufacture and certified the propeller | Manufactured, finished and installed in 2017 | Replacement for a conventionally cast propeller; printed in ten days (ziołkowski2020possibleapplicationsof pages 13-16, tang2026applicationofadditive pages 7-9, godec2022applicationsofam pages 224-227) |
| 2 | Andromède replacement propeller and individually printed blades | Naval Group; Centrale Nantes | French Navy minehunter Andromède; Tripartite class | WAAM / DED-Arc | NAB; exact grade not published in the cited evidence | Five blades at approximately 200 kg each; approximately 1 tonne total; reported Ø2.5 m; pitch not published | Bureau Veritas Marine & Offshore oversaw qualification; mechanical and corrosion properties met or exceeded cast-component requirements; crash-stop and sea trials reported | Installed and returned to operational service after sea trials, approximately 2021 | Cast propeller/blades or conventionally manufactured spares (tang2026applicationofadditive pages 7-9, lampros2026maritimeapplicationsas pages 1-2, stavropoulos2026additivemanufacturingin pages 7-9) |
| 3 | Replacement NAB propeller blade | Kawasaki Heavy Industries; Pelagus 3D | BW Epic Kosan vessel Epic Salina | Metal AM; reported by secondary review as WAAM, but machine and deposition parameters not published | NAB | Dimensions, mass, pitch and build orientation not published; reported 40% strength increase versus the conventional blade | Class approval or certificate not identified in the cited evidence | Installed November 2024; design-to-installation time six weeks | Conventionally manufactured/cast blade; conventional supply reportedly required several months (tang2026applicationofadditive pages 7-9) |
| 4 | Lightweight, low-noise underwater-propulsion propeller | VELO3D | Underwater-vehicle demonstrator; named vehicle not published | Metal PBF; VELO3D platform reported, but the cited evidence does not identify a Sapphire model explicitly | CuNi30, nominally 70/30 copper-nickel | Porous honeycomb interior and smooth exterior; diameter, blade count, mass, pitch and orientation not published | No naval or class-society approval reported | Reported as a 2025 development/demonstrator | Conventional solid propeller architecture; redesigned to damp hub/shaft shock and vibration and reduce noise and cavitation (tang2026applicationofadditive pages 9-11) |
| 5 | Support-free WAAM marine propeller | ABS; Mencast Marine (MMPL); Singapore University of Technology and Design; NAMIC | Marine-propeller development project; no vessel identified | Advanced WAAM / DED-Arc | Described only as a high-performance marine alloy | Diameter, blade count, mass, pitch and build orientation not published | ABS participated in the project; final product certification or installation approval not reported | Development announced October 2023 | Conventional supported fabrication/casting route; project targeted shorter manufacture and support-free deposition (tang2026applicationofadditive pages 7-9, tang2026applicationofadditive pages 9-11) |
| 6 | Submarine pump impeller component | Curtiss-Wright Engineered Pump Division; Bechtel Plant Machinery; Sintavia | U.S. Navy submarine application; boat and class not publicly identified | Qualified metal AM; process and machine not published | Described only as military-grade metal | Diameter, vane count, mass and orientation not published | Reported to have passed rigorous qualification and testing; NAVSEA approval basis, SUBSAFE/Level I status and test values not published | Qualification milestone announced January 2025; installation/in-service status not published | Conventionally manufactured submarine pump component; described as the first qualified AM submarine impeller component for the U.S. Navy (tang2026applicationofadditive pages 7-9, tang2026applicationofadditive pages 9-11) |
| 7 | Copper-nickel valve assembly | Hunt Valve; Lincoln Electric | U.S. Navy submarine; boat and class not publicly identified | Metal AM; specific process not published, so DED/WAAM should not be treated as confirmed | Copper-nickel alloy; exact 70/30 or 90/10 grade not published | Valve size, pressure class, end connections, mass and build orientation not published | Described as the first AM valve installed on a U.S. Navy submarine; NAVSEA technical-warrant basis and SUBSAFE/Level I status not public | Installed April 2024 | Sand-cast valve/assembly; manufacturing cycle reduced about 33% with improved first-pass yield (tang2026applicationofadditive pages 15-16, tang2026applicationofadditive pages 13-15) |
| 8 | MV286A chilled/cold-water valve body | Marotta Controls | U.S. Navy destroyer; hull and class not identified in the cited evidence | L-PBF / PBF; machine not published | Inconel 625 | Valve size, pressure class, connection standard, mass and orientation not published | Met high-impact shock requirements of MIL-S-901E and vibration requirements of MIL-STD-167-1 | Installed for operational testing in July 2025 | Porosity-prone sand-cast brass body with a 29-week historical lead time; AM reduced lead time by 70%, implying about 8.7 weeks (tang2026applicationofadditive pages 13-15, stavropoulos2026additivemanufacturingin pages 7-9) |
| 9 | Valve-manifold assembly | Huntington Ingalls Industries (HII) | Pump room of Gerald R. Ford-class aircraft carrier Enterprise (CVN-80); not yet commissioned as USS Enterprise at the reported milestone | Metal AM; process and machine not published | Not published | Approximately 5 ft (1.52 m) long and 1,000 lb (454 kg) | Navy acceptance/installation reported; detailed NAVSEA qualification, pressure class, CT/NDE and shock-test data not published | Installed during ship construction; date not stated in the cited excerpt | Conventional low-volume cast/forged and assembled valve manifold (stavropoulos2026additivemanufacturingin pages 6-7, stavropoulos2026additivemanufacturingin pages 7-9) |
| 10 | Handwheel for diesel-fuel-oil transfer valve | Joint U.S.–Australia–UK personnel; shipboard fabrication team | Made aboard submarine tender USS Frank Cable (AS-40); installed on Virginia-class submarine USS Vermont (SSN-792) | Hybrid additive/subtractive manufacturing; specific Phillips machine model not established by the cited evidence | Stainless steel; grade not published | Dimensions, mass and build orientation not published | Successful installation reported; technical-warrant, Level I/SUBSAFE and shock/vibration status not published | Fabricated and installed as an expeditionary demonstration; date not stated in the cited excerpt | Existing or unavailable diesel-fuel-oil transfer-valve handwheel (stavropoulos2026additivemanufacturingin pages 7-9) |
| 11 | HD3-AMES stackable directional-control/counterbalance valve | Aidro | Marine/offshore hydraulic systems; no named vessel | L-PBF | 316L stainless steel; variants also explored in aluminum and maraging steel | Reported mass reduction from 5 kg to 1.3 kg, approximately 74%; dimensions and port standard not published | No ship-specific class certificate reported | Commercial/development product; date not published | Conventionally machined hydraulic valve with drilled passages; redesigned with optimized flow channels (tang2026applicationofadditive pages 15-16) |
| 12 | Hydraulic valve block | Aidro | Marine/offshore hydraulic systems; no named vessel | L-PBF | 316L stainless steel | Mass reduced from 0.8 kg to 0.3 kg, 62.5%, while stiffness increased; dimensions and pressure rating not published | No ship-specific class certificate reported | Commercial/development product; date not published | Conventionally machined billet valve block (tang2026applicationofadditive pages 15-16, tang2026applicationofadditive pages 16-18) |
| 13 | Titanium control-valve family | Ramén Valves | Marine/process-industry applications; no named ship or platform | EBM among the AM processes reported; machine model not published | Titanium Grade 5, Ti-6Al-4V | Dimensions, valve type, pressure class, connections, mass and orientation not published | No vessel-specific class approval identified in the cited evidence | Produced/developed; installation date and serial-production status not published | Conventionally cast or machined control-valve bodies (tang2026applicationofadditive pages 15-16) |
| 14 | Pump casing with integrated guide vanes | Toray Precision Co., Ltd. | Marine-flow-component case study; no named ship/platform | L-PBF; machine not published | Inconel 718 | Ø150 × 50 mm; polished internal channels Ra 3.2–1.1 µm; mass, pressure rating and orientation not published | No class-society or naval approval reported | Manufactured and post-processed demonstrator; date not published | Multi-part conventionally manufactured pump casing and guide-vane arrangement; AM integrated the vanes (tang2026applicationofadditive pages 15-16) |
| 15 | Centrifugal-pump gear set and shaft; combined brine/air-injector nozzle; effluent-pump flexible coupling | Sembcorp Marine; 3D Metalforge; ConocoPhillips Polar Tankers | Polar Endeavor oil tanker | Metal AM; individual process and machine not published | Not published | Dimensions, masses and build orientations not published | Developed with ABS; the cited source reports installation and ABS involvement but does not establish that each item received a standalone ABS product certificate | Installed aboard Polar Endeavor by 2020–2021 reporting period | Replacement mechanical spares; ABS reported quality higher than conventionally manufactured equivalents (godec2022applicationsofam pages 227-235) |
| 16 | Reverse-osmosis pump emergency repair | Shipboard team using a Phillips Additive Hybrid system | San Antonio-class amphibious transport dock USS Somerset (LPD-25), during RIMPAC 2024 | Hybrid additive/subtractive metal repair | Printer capability included 316L stainless steel, but the exact repair material is not published in the cited evidence | Repaired feature and dimensions not published | Shipboard repair was accepted for exercise use; component qualification and NDE details not published | Emergency repair completed during RIMPAC 2024, avoiding a replacement delay of weeks or months | Shattered reverse-osmosis pump/component; whether a complete pump part was printed or repaired is not publicly resolved (stavropoulos2026additivemanufacturingin pages 6-7) |
| 17 | Racing-yacht hydraulic manifold | Renishaw with client/Land Rover BAR | Land Rover BAR America’s Cup-class racing catamaran, 2017 campaign | Metal L-PBF | First iteration aluminum alloy; second iteration 316L stainless steel | Original 9,600 cm³ and 25.6 kg; aluminum iteration 4,650 cm³ and 12.3 kg; 316L iteration 2,040 cm³ and 16.3 kg; up to 79% volume reduction and 60% flow-efficiency improvement | Racing-yacht engineering validation; no commercial class certificate reported | Manufactured and used for the 2017 America’s Cup campaign | Conventionally drilled aluminum/stainless billet manifold with sharp turns and plugged drillways (tang2026applicationofadditive pages 16-18, godec2022applicationsofam pages 227-235) |


*Table: Summary of publicly documented additively manufactured maritime and naval rotating or fluid-system components, including process, material, dimensions, qualification and service status. Unpublished or weakly supported fields are explicitly identified rather than inferred.*

---

## 2. Detailed Part Descriptions

### Part 1 — WAAMpeller (RAMLAB / Damen, 2017)

**Part and operator.** The WAAMpeller is a replacement ship propeller developed by Promarin, manufactured by the Rotterdam Additive Manufacturing LAB (RAMLAB), in collaboration with Autodesk, Damen Shipyard Group, and Bureau Veritas (BV). It was installed on a Damen Stan Tug 1606, a 15.5 m long, 5.5 m broad tug with a 16-ton bollard pull (godec2022applicationsofam pages 224-227, ziołkowski2020possibleapplicationsof pages 13-16).

**System role.** Main propulsion propeller; connects to the propeller shaft and gearbox on the tug's propulsion train.

**Process, material, and finishing.** WAAM (wire arc additive manufacturing, classified as DED-Arc per ISO/ASTM 52900), using 1.2 mm nickel-aluminum bronze (NAB) wire, deposited in 298 layers over approximately ten days. Post-processing included grinding/machining to final dimensions (godec2022applicationsofam pages 224-227, ziołkowski2020possibleapplicationsof pages 13-16).

**Size and mass.** The 2017 WAAMpeller is a three-bladed propeller. One review reports a diameter of 1.35 m and a mass of 400 kg (tang2026applicationofadditive pages 7-9); the original Godec et al. source reports 180 kg after post-processing (godec2022applicationsofam pages 224-227). The discrepancy may reflect different propeller units or as-deposited versus finished mass; primary source verification is recommended. Blade pitch is not published.

**What it replaced.** A conventionally cast NAB propeller; the WAAM route provided a ten-day print cycle compared with weeks-to-months for a cast replacement.

**Certification.** Bureau Veritas supervised the entire manufacturing process and certified the propeller, making it the first certified 3D-printed ship propeller (ziołkowski2020possibleapplicationsof pages 13-16, godec2022applicationsofam pages 224-227).

**Performance requirements.** Seawater corrosion resistance (NAB alloy); mechanical loads from tug propulsion duty, including bollard-pull and maneuvering loads. Specific shock, fatigue, or cavitation test data are not published in the reviewed literature.

**Status.** Installed and in service since 2017.

**Source geometry.** Figures showing the WAAMpeller during manufacturing and installed on the Damen tug appear in Godec et al. (2022), Figs. 6.75–6.77 (godec2022applicationsofam pages 224-227).

---

### Part 2 — Andromède Replacement Propeller Blades (Naval Group / Centrale Nantes, ~2021)

**Part and operator.** Spare propeller blades manufactured via WAAM through a collaboration between Naval Group and Centrale Nantes for the French Navy minehunter Andromède, a Tripartite-class vessel (lampros2026maritimeapplicationsas pages 1-2, stavropoulos2026additivemanufacturingin pages 7-9).

**System role.** Main propulsion propeller blades; bolted to the propeller hub.

**Process, material, and finishing.** WAAM / DED-Arc; material is NAB (exact alloy grade not publicly specified). Post-processing details (machining, heat treatment, HIP) are not stated in the publicly cited sources.

**Size and mass.** Five individually manufactured blades, each approximately 200 kg, yielding a total propeller assembly of approximately 1 tonne. The propeller diameter is reported as 2.5 m. At its time of installation, it was described as the largest 3D-printed propeller fitted to an active naval vessel. Build orientation is not published (tang2026applicationofadditive pages 7-9, stavropoulos2026additivemanufacturingin pages 7-9).

**What it replaced.** Conventionally cast propeller blades with long procurement lead times.

**Certification.** Bureau Veritas Marine & Offshore supervised and oversaw the certification, verifying that mechanical and corrosion-resistant properties met or exceeded cast-component requirements. The propeller passed rigorous sea trials including a crash-stop maneuver before the vessel returned to operational service (tang2026applicationofadditive pages 7-9, lampros2026maritimeapplicationsas pages 1-2).

**Performance requirements.** Seawater corrosion resistance; mine-hunting vessel operational loads including maneuvering and crash stops. Fatigue, cavitation, and shock requirements met military quality standards per Bureau Veritas assessment, though quantitative test data are not published in the reviewed literature.

**Status.** Installed and returned to operational service after sea trials, approximately 2021 (stavropoulos2026additivemanufacturingin pages 7-9).

**Source geometry.** Nota et al. (2023, Welding in the World, doi:10.1007/s40194-023-01475-w) is cited as the primary in-service feedback publication but was unobtainable in this review.

---

### Part 3 — NAB Propeller Blade for Epic Salina (Kawasaki Heavy Industries / Pelagus 3D, 2024)

**Part and operator.** A replacement NAB propeller blade produced by Kawasaki Heavy Industries and Pelagus 3D, installed on BW Epic Kosan's commercial vessel Epic Salina in November 2024 (tang2026applicationofadditive pages 7-9).

**System role.** Ship propulsion; individual replacement blade for a fixed-pitch propeller.

**Process, material, and finishing.** Metal AM (reported as WAAM in secondary reviews, but the specific machine and deposition parameters are not publicly confirmed); material is nickel-aluminum bronze (NAB), selected for corrosion resistance, high strength, and durability (tang2026applicationofadditive pages 7-9).

**Size and mass.** Dimensions, mass, blade pitch, and build orientation are not published. The blade reportedly achieved a 40% increase in strength versus a conventionally manufactured blade (tang2026applicationofadditive pages 7-9).

**What it replaced.** A conventionally cast/manufactured propeller blade; the conventional supply route typically required several months, while the AM design-to-installation took only six weeks.

**Certification.** Class approval details are not identified in the reviewed literature.

**Status.** Installed November 2024.

---

### Part 4 — Lightweight Low-Noise Underwater Propulsion Propeller (VELO3D, 2025)

**Part and operator.** An additively manufactured propulsion propeller for underwater vehicles, produced by VELO3D using CuNi30 alloy (nominally 70/30 copper-nickel). The propeller features a porous honeycomb internal structure and a smooth external surface (tang2026applicationofadditive pages 9-11).

**System role.** Propulsion for underwater vehicles (UUVs/AUVs); the honeycomb baffles dampen vibration and shock near the hub and shaft, mitigating noise and cavitation.

**Process, material, and finishing.** Metal PBF on a VELO3D platform; CuNi30 alloy selected for excellent marine corrosion resistance. Surface finishing details are not published.

**Size and mass.** Diameter, blade count, mass, pitch, and build orientation are not published.

**What it replaced.** Conventional solid-interior propellers; the redesign addresses acoustic signature and cavitation.

**Certification.** No naval or class-society approval reported; presented as a 2025 development/demonstrator.

**Status.** Development/demonstrator, 2025 (tang2026applicationofadditive pages 9-11).

---

### Part 5 — Support-Free WAAM Marine Propeller (ABS / MMPL / SUTD / NAMIC, 2023)

**Part and operator.** A WAAM marine propeller project involving ABS, Mencast Marine (MMPL), Singapore University of Technology and Design (SUTD), and the National Additive Manufacturing Innovation Cluster (NAMIC), announced October 2023. The project focused on quality improvement, reduced manufacturing time, and support-free fabrication (tang2026applicationofadditive pages 7-9).

**System role.** Ship propulsion propeller.

**Process, material, and finishing.** Advanced WAAM / DED-Arc; material described only as a "high-performance marine alloy." Machine, deposition parameters, and post-processing are not published.

**Size and mass.** Not published.

**What it replaced.** Conventional casting/supported AM fabrication routes.

**Certification.** ABS participated in the project; final product certification or vessel installation not reported.

**Status.** Development project, October 2023.

---

### Part 6 — Submarine Pump Impeller Component (Curtiss-Wright / Bechtel Plant Machinery / Sintavia, 2025)

**Part and operator.** Described as the first submarine impeller component for the U.S. Navy produced using qualified metal additive manufacturing. The consortium comprises Curtiss-Wright Engineered Pump Division, Bechtel Plant Machinery, Inc., and Sintavia LLC (tang2026applicationofadditive pages 7-9, tang2026applicationofadditive pages 9-11).

**System role.** Submarine pump impeller; subsystem not publicly identified (but explicitly described as a non-nuclear application). Connects to a pump shaft and casing in a submarine auxiliary or seawater system.

**Process, material, and finishing.** "Qualified metal AM"; the specific AM process, machine model, and material grade are described only as "military-grade metal." Heat treatment, HIP, and finishing are not published.

**Size and mass.** Impeller diameter, vane count, mass, and build orientation are not published.

**What it replaced.** A conventionally manufactured submarine pump component.

**Certification.** Reported to have passed rigorous qualification and testing. NAVSEA technical warrant, SUBSAFE/Level I status, and specific test values are not published (tang2026applicationofadditive pages 7-9).

**Status.** Qualification milestone announced January 2025; installation and in-service status not published.

---

### Part 7 — Copper-Nickel Valve Assembly (Hunt Valve / Lincoln Electric, 2024)

**Part and operator.** Hunt Valve, working with Lincoln Electric, produced the first additively manufactured valve installed on a U.S. Navy submarine, in April 2024 (tang2026applicationofadditive pages 15-16, tang2026applicationofadditive pages 13-15).

**System role.** Valve assembly in a submarine piping system (non-nuclear). The specific system (e.g., seawater, auxiliary, hydraulic) and what the valve connects to are not publicly identified.

**Process, material, and finishing.** Metal AM (the specific process—DED, WAAM, or LPBF—is not confirmed in publicly cited evidence). Material is copper-nickel alloy; exact grade (70/30 or 90/10) is not published.

**Size and mass.** Valve size, pressure class, end connections, mass, and build orientation are not published.

**What it replaced.** A sand-cast valve; the AM version reduced the manufacturing cycle by approximately 33% and improved first-pass yield and quality (tang2026applicationofadditive pages 15-16, tang2026applicationofadditive pages 13-15).

**Certification.** Described as the first AM valve installed on a U.S. Navy submarine. NAVSEA technical-warrant basis, SUBSAFE/Level I status, and shock/vibration test data are not publicly disclosed.

**Status.** Installed April 2024.

---

### Part 8 — MV286A Chilled/Cold-Water Valve Body (Marotta Controls, 2025)

**Part and operator.** Marotta Controls produced the MV286A cold-water valve body using L-PBF from Inconel 625, installed for operational testing on a U.S. Navy destroyer in July 2025 (tang2026applicationofadditive pages 13-15, stavropoulos2026additivemanufacturingin pages 7-9).

**System role.** Chilled-water system valve on a destroyer; connects to the ship's chilled-water piping distribution.

**Process, material, and finishing.** Laser powder bed fusion (L-PBF); corrosion-resistant Inconel 625. Post-processing and heat treatment details are not published.

**Size and mass.** Valve size, pressure class, connection standard, mass, and build orientation are not published.

**What it replaced.** A sand-cast brass valve body with a historical procurement time of 29 weeks and significant quality-control issues related to porosity and part rejection rates. The AM version reduced lead time by 70% (to approximately 8.7 weeks) and yielded a higher-performance component (stavropoulos2026additivemanufacturingin pages 7-9).

**Performance requirements.** Met high-impact shock requirements per MIL-S-901E and mechanical vibration requirements per MIL-STD-167-1 (tang2026applicationofadditive pages 13-15).

**Certification.** The valve met Navy requirements including MIL-S-901E and MIL-STD-167-1; it is undergoing operational testing (stavropoulos2026additivemanufacturingin pages 7-9).

**Status.** Installed for operational testing, July 2025.

---

### Part 9 — Valve-Manifold Assembly (Huntington Ingalls Industries, CVN-80)

**Part and operator.** Huntington Ingalls Industries (HII) successfully installed an additively manufactured valve-manifold assembly in a pump room on the Gerald R. Ford-class aircraft carrier Enterprise (CVN-80) (stavropoulos2026additivemanufacturingin pages 6-7, stavropoulos2026additivemanufacturingin pages 7-9).

**System role.** Valve manifold in a carrier pump room; directs fluid flow between valves, pumps, and actuators in the ship's auxiliary or machinery system.

**Process, material, and finishing.** Metal AM; the specific process, machine model, and material are not published.

**Size and mass.** Approximately 5 feet (1.52 m) long and 1,000 pounds (454 kg) (stavropoulos2026additivemanufacturingin pages 7-9).

**What it replaced.** Conventionally cast/forged and assembled low-volume valve manifold with long procurement lead times.

**Certification.** Installed during ship construction; detailed NAVSEA qualification, pressure class, CT/NDE, and shock-test data are not published.

**Status.** Installed during CVN-80 construction.

---

### Part 10 — Handwheel for Diesel-Fuel-Oil Transfer Valve (USS Frank Cable / USS Vermont)

**Part and operator.** A stainless-steel handwheel for a diesel fuel oil transfer valve, created by a multinational (U.S., Australia, UK) team using hybrid additive/subtractive manufacturing aboard the submarine tender USS Frank Cable (AS-40), and installed on the Virginia-class fast-attack submarine USS Vermont (SSN-792) (stavropoulos2026additivemanufacturingin pages 7-9).

**System role.** Manual valve operator (handwheel) on a diesel fuel oil transfer valve; connects to the valve stem for manual operation.

**Process, material, and finishing.** Hybrid additive/subtractive manufacturing (described as a Phillips Additive Hybrid system); stainless steel (grade not published).

**Size and mass.** Not published.

**What it replaced.** An existing or unavailable handwheel on the diesel fuel oil transfer valve. The demonstration showcased expeditionary on-vessel manufacturing combined with distributed manufacturing capabilities.

**Certification.** Successful installation reported; detailed NAVSEA technical-warrant, Level I/SUBSAFE, and shock/vibration status are not published.

**Status.** Fabricated and installed as an expeditionary demonstration.

---

### Part 11 — HD3-AMES Stackable Directional-Control / Counterbalance Valve (Aidro)

**Part and operator.** Aidro manufactured HD3-AMES directional-control valves and counterbalance valves from 316L stainless steel using L-PBF, with optimized internal flow channels and a plastic-encapsulated coil for high-pressure, corrosive, and shock-prone marine environments (tang2026applicationofadditive pages 15-16).

**System role.** Hydraulic directional-control and counterbalance valves in marine/offshore hydraulic systems. Variants have also been explored in aluminum alloy and maraging steel.

**Size and mass.** Mass reduced from 5 kg to 1.3 kg (approximately 74% weight reduction). Port dimensions, pressure rating, and connection standard are not published.

**What it replaced.** Conventionally machined hydraulic valve bodies with drilled internal passages.

**Certification.** No ship-specific class certificate reported.

**Status.** Commercial/development product for marine and industrial markets.

---

### Part 12 — Hydraulic Valve Block (Aidro)

**Part and operator.** Aidro produced a hydraulic valve block from 316L stainless steel via L-PBF (tang2026applicationofadditive pages 15-16, tang2026applicationofadditive pages 16-18).

**Size and mass.** Mass reduced from 0.8 kg to 0.3 kg (62.5% reduction) while enhancing stiffness. Pressure rating and dimensions are not published.

**What it replaced.** Conventionally machined billet valve block.

---

### Part 13 — Titanium Control-Valve Family (Ramén Valves)

**Part and operator.** Ramén Valves produced titanium Grade 5 (Ti-6Al-4V) control valves using various AM processes including electron beam melting (EBM) for marine and process-industry applications (tang2026applicationofadditive pages 15-16).

**System role.** Control valves for corrosive marine/process-industry service. Specific ship or platform not identified.

**Size and mass.** Valve type, dimensions, pressure class, connections, and mass are not published.

**Certification.** No vessel-specific class approval identified in the cited evidence. Ramén Valves' AM development is documented in the NUCOBAM project context (Misler & Hernandez, 2024).

**Status.** Produced/developed; installation date and serial-production status not published.

---

### Part 14 — Pump Casing with Integrated Guide Vanes (Toray Precision)

**Part and operator.** Toray Precision Co., Ltd. produced an Inconel 718 pump casing with integrated guide vanes using L-PBF (tang2026applicationofadditive pages 15-16).

**Size and mass.** Casing dimensions are φ150 × 50 mm (diameter × height). Internal channels were polished to achieve a surface roughness of Ra 3.2–1.1 µm, reducing fluid resistance. Mass, pressure rating, and build orientation are not published.

**What it replaced.** A multi-part conventionally manufactured pump casing and separate guide-vane arrangement; AM integrated the vanes into the casing body.

**Status.** Manufactured demonstrator; no named ship or platform.

---

### Part 15 — Mechanical Spares on Oil Tanker Polar Endeavor (Sembcorp Marine / 3D Metalforge / ABS)

**Part and operator.** Sembcorp Marine and 3D Metalforge, together with ABS, developed and installed working 3D-printed mechanical parts aboard the oil tanker Polar Endeavor (shipowner ConocoPhillips Polar Tankers). The parts included a gear set with shaft for a centrifugal pump, a nozzle for a combined brine/air injector, and a full flexible coupling for an effluent pump (godec2022applicationsofam pages 227-235).

**System role.** Auxiliary machinery spares: centrifugal pump drive components, injection nozzle, and pump coupling.

**Process, material, and finishing.** Metal AM; individual process, machine, and material are not published for each component.

**What it replaced.** Conventionally manufactured replacement/spare parts; ABS reported quality higher than conventionally manufactured equivalents.

**Certification.** Developed with ABS involvement and installed aboard a commercial vessel.

**Status.** Installed, circa 2020–2021.

**Source geometry.** Figure 6.80 in Godec et al. (2022) shows photographs of all three parts (godec2022applicationsofam pages 227-235).

---

### Part 16 — Reverse-Osmosis Pump Emergency Repair (USS Somerset, RIMPAC 2024)

**Part and operator.** A shipboard team aboard USS Somerset (LPD-25, San Antonio-class amphibious transport dock) used a Phillips Additive Hybrid metal printer to repair a shattered reverse-osmosis pump during RIMPAC 2024 (stavropoulos2026additivemanufacturingin pages 6-7).

**System role.** Reverse-osmosis freshwater production system pump; critical for shipboard potable water supply.

**Process, material, and finishing.** Hybrid additive/subtractive metal repair; the printer's capability included 316L stainless steel, but the exact repair material is not confirmed in the cited evidence.

**What it replaced.** The shattered pump/component, avoiding a replacement delay of weeks or months.

**Certification.** Repair accepted for continued exercise operations; detailed NAVSEA qualification and NDE are not published.

**Status.** Emergency repair completed during RIMPAC 2024.

---

### Part 17 — Racing-Yacht Hydraulic Manifold (Renishaw / Land Rover BAR)

**Part and operator.** Renishaw developed AM hydraulic manifolds for the Land Rover BAR America's Cup-class racing catamaran (2017 campaign). The manifold smooths hydraulic fluid flow, decreasing power loss compared to conventionally manufactured manifolds (tang2026applicationofadditive pages 16-18, godec2022applicationsofam pages 227-235).

**System role.** Hydraulic manifold in the yacht's hydraulic control system; directs fluid flow between valves, pumps, and actuators.

**Process, material, and finishing.** Metal L-PBF; first iteration in aluminum alloy, second iteration in 316L stainless steel.

**Size and mass.** Original: 9,600 cm³, 25.6 kg. Aluminum iteration: 4,650 cm³, 12.3 kg (52% volume and mass reduction). 316L iteration: 2,040 cm³, 16.3 kg (79% volume reduction, 36% mass reduction versus original). Flow efficiency improved 60% (tang2026applicationofadditive pages 16-18, godec2022applicationsofam pages 227-235).

**What it replaced.** Conventionally drilled aluminum/stainless billet manifold with sharp internal turns and plugged drillways.

**Status.** Used in 2017 America's Cup campaign. Renishaw subsequently developed further AM components (including a mast ball) for INEOS TEAM UK in the 2021 America's Cup (godec2022applicationsofam pages 227-235).

---

## 3. Certification and Qualification Landscape

The reviewed evidence identifies the following certification and approval frameworks applicable to these parts:

- **Bureau Veritas (BV):** Supervised and certified the 2017 WAAMpeller and the Naval Group Andromède propeller blades (ziołkowski2020possibleapplicationsof pages 13-16, lampros2026maritimeapplicationsas pages 1-2).
- **ABS:** Published its Guide for Additive Manufacturing (September 2018) and participated in the Sembcorp/3D Metalforge Polar Endeavor project and the MMPL/SUTD/NAMIC propeller project (godec2022applicationsofam pages 224-227, tang2026applicationofadditive pages 7-9).
- **DNV:** Published classification guidance (November 2017, later updated as DNV-ST-B203 and DNV-CG-0197) and sponsored PhD research at Linnaeus University on WAAM marine component characterization (godec2022applicationsofam pages 224-227, govindaraj2025characterisationofmarine pages 1-9).
- **Lloyd's Register (LR):** Published Guidance Notes for Additive Manufacturing certification in January 2016 and certified AML Technologies as the first WAAM facility in 2018 (godec2022applicationsofam pages 224-227).
- **NAVSEA:** As of October 2020, NAVSEA had approved 182 3D-printable parts with over 600 more undergoing engineering review; by the time of the USS Bataan deployment, more than 300 AM Technical Data Packages had been developed (godec2022applicationsofam pages 224-227, stavropoulos2026additivemanufacturingin pages 6-7).
- **MIL-S-901E / MIL-STD-167-1:** The Marotta Controls MV286A cold-water valve met both standards for high-impact shock and mechanical vibration, respectively (tang2026applicationofadditive pages 13-15).

---

## 4. Categories Not Found in Public Sources

Several categories of parts specified in the query were not found as specific, named, publicly documented AM parts installed on identified ships or platforms:

- **Waterjet impellers and stators** (Kongsberg, Wärtsilä, Rolls-Royce Kamewa): No publicly documented AM parts with identified vessels were found. These likely remain proprietary or in early development.
- **Seawater, fire, ballast, bilge, and cargo pump impellers and casings** (beyond the Curtiss-Wright submarine impeller and Toray demonstrator): No named, installed parts were identified.
- **AM heat exchangers or coolers** installed on ships or platforms: Not found in the reviewed literature, though printed-circuit heat exchangers for marine applications are an active research area.
- **Marine-specific gas turbine parts** (LM2500, MT30): No publicly documented AM parts specific to the marine installation (as opposed to the aero-engine base) were found.
- **Steering gear, stabilizer parts, and deck machinery** (winch, crane, mooring components): No specific AM parts were found.
- **Cold spray and binder jetting maritime parts:** No specific named maritime parts made by these processes with identified ships/platforms were found in the reviewed evidence.

These gaps likely reflect a combination of classification as CUI/ITAR, proprietary commercial information, and the still-early state of AM adoption for many maritime subsystems.

References

1. (ziołkowski2020possibleapplicationsof pages 13-16): Marcin Ziółkowski and Tomasz Dyl. Possible applications of additive manufacturing technologies in shipbuilding: a review. Machines, 8:84, Dec 2020. URL: https://doi.org/10.3390/machines8040084, doi:10.3390/machines8040084. This article has 174 citations.

2. (tang2026applicationofadditive pages 7-9): Hangbin Tang, Zhenyun Ma, Haiwen Ge, Wei Hua, and Pengpeng Dong. Application of additive manufacturing technology in marine equipment: a review. Metals, 16:596, May 2026. URL: https://doi.org/10.3390/met16060596, doi:10.3390/met16060596. This article has 2 citations.

3. (godec2022applicationsofam pages 224-227): Damir Godec, Tomislav Breški, Miodrag Katalenić, Axel Nordin, Olaf Diegel, Per Kristav, Damien Motte, and Jože Tavčar. Applications of am. Springer Tracts in Additive Manufacturing, pages 149-229, Jan 2022. URL: https://doi.org/10.1007/978-3-031-05863-9\_6, doi:10.1007/978-3-031-05863-9\_6. This article has 12 citations.

4. (lampros2026maritimeapplicationsas pages 1-2): Eleftherios Lampros and Anna D. Zervaki. Maritime applications as motivation for analytical calculation of thermal history in low-carbon mild steel waam cylinders. Metals, 16:192, Feb 2026. URL: https://doi.org/10.3390/met16020192, doi:10.3390/met16020192. This article has 3 citations.

5. (stavropoulos2026additivemanufacturingin pages 7-9): Panagiotis G. Stavropoulos, H. Bikas, and Fotis Stamatopoulos. Additive manufacturing in defense: applications and implementation framework for smaller nations. Journal of Manufacturing and Materials Processing, 10:428, Oct 2026. URL: https://doi.org/10.3390/jmmp10100428, doi:10.3390/jmmp10100428. This article has 0 citations.

6. (tang2026applicationofadditive pages 9-11): Hangbin Tang, Zhenyun Ma, Haiwen Ge, Wei Hua, and Pengpeng Dong. Application of additive manufacturing technology in marine equipment: a review. Metals, 16:596, May 2026. URL: https://doi.org/10.3390/met16060596, doi:10.3390/met16060596. This article has 2 citations.

7. (tang2026applicationofadditive pages 15-16): Hangbin Tang, Zhenyun Ma, Haiwen Ge, Wei Hua, and Pengpeng Dong. Application of additive manufacturing technology in marine equipment: a review. Metals, 16:596, May 2026. URL: https://doi.org/10.3390/met16060596, doi:10.3390/met16060596. This article has 2 citations.

8. (tang2026applicationofadditive pages 13-15): Hangbin Tang, Zhenyun Ma, Haiwen Ge, Wei Hua, and Pengpeng Dong. Application of additive manufacturing technology in marine equipment: a review. Metals, 16:596, May 2026. URL: https://doi.org/10.3390/met16060596, doi:10.3390/met16060596. This article has 2 citations.

9. (stavropoulos2026additivemanufacturingin pages 6-7): Panagiotis G. Stavropoulos, H. Bikas, and Fotis Stamatopoulos. Additive manufacturing in defense: applications and implementation framework for smaller nations. Journal of Manufacturing and Materials Processing, 10:428, Oct 2026. URL: https://doi.org/10.3390/jmmp10100428, doi:10.3390/jmmp10100428. This article has 0 citations.

10. (tang2026applicationofadditive pages 16-18): Hangbin Tang, Zhenyun Ma, Haiwen Ge, Wei Hua, and Pengpeng Dong. Application of additive manufacturing technology in marine equipment: a review. Metals, 16:596, May 2026. URL: https://doi.org/10.3390/met16060596, doi:10.3390/met16060596. This article has 2 citations.

11. (godec2022applicationsofam pages 227-235): Damir Godec, Tomislav Breški, Miodrag Katalenić, Axel Nordin, Olaf Diegel, Per Kristav, Damien Motte, and Jože Tavčar. Applications of am. Springer Tracts in Additive Manufacturing, pages 149-229, Jan 2022. URL: https://doi.org/10.1007/978-3-031-05863-9\_6, doi:10.1007/978-3-031-05863-9\_6. This article has 12 citations.

12. (govindaraj2025characterisationofmarine pages 1-9): RB Govindaraj. Characterisation of marine components produced by wire arc additive manufacturing. 2025. URL: https://doi.org/10.15626/lnulic.52.2025, doi:10.15626/lnulic.52.2025.
