Question: Context. A university lab is building a small desktop laser powder bed fusion (LPBF) machine: a 400 W single-mode
1070 nm fiber laser with a galvo scanner (76 um spot), argon, 30 um layers, a 112 x 51 mm build plate (11 mm tall
builds) and a 40 mm diameter plate (15 mm builds); AlSi10Mg first, then 316L, steels, nickel and titanium alloys.
It already has a catalog of real aerospace AM parts (aircraft, engines, rockets, spacecraft, missiles' flight
hardware). It is now cataloging REAL metal additively manufactured parts used by land forces and defense outside
aircraft and spacecraft, made by LPBF but also EBM, DED (powder and wire, WAAM, EBAM), cold spray (supersonic
deposition, e.g. SPEE3D), binder jetting, friction-stir AM and others, and will make CAD reconstructions of each
from public geometry (papers, DTIC reports, patents, Army/DLA/America Makes case studies, press photos).

For EVERY specific, named part you can find (not generic test coupons or hypothetical designs), give:
1. the part, the program or vehicle it serves, the organization that printed it (depot, arsenal, lab, company) and
   who approved it;
2. its role in the larger system: subsystem, function, and what it connects to;
3. process, machine model, material, and heat treatment / HIP / finishing;
4. size, mass, build orientation, with numbers where published;
5. what it replaced (casting, forging, obsolete supplier) and the savings in cost, lead time or readiness;
6. requirements: temperatures, pressures, loads, fatigue, vibration and shock, corrosion, ballistic or blast;
7. qualification and approval route: Army or DLA technical data and engineering approval (e.g. TACOM, AMCOM,
   DEVCOM GVSC/AC/ARL engineering support activity, Army Directive 2019-29, DoDI 5000.93), MIL specs and standards
   (MIL-STD, MIL-DTL, ASTM F42/F3xxx, AWS D20.1, SAE AMS7000-series), the national stock number (NSN) where
   published, tests run on the part (fit, function, field trials, mileage, firing tests), allowables, CT/NDE;
8. status (prototype, tested, field trial, fielded, in serial production) with dates;
9. sources with DOI or URL, and which figure or table in each source shows the part's geometry or dimensions.
Prefer primary sources (DTIC reports, Army.mil/DVIDS articles, journal and conference papers, patents, America Makes
and NCDMM project reports, company case studies). Say clearly when a number is not published. Use PUBLIC information
only: skip anything marked CUI, distribution-limited, ITAR or export-controlled. Be exhaustive: list as many
distinct real parts as you can find, as a table first and then a short paragraph per part.

Scope: expeditionary, deployable and field-repair metal AM for land forces. Examples to look for (find more):
SPEE3D's cold-spray printers (WarpSPEE3D, XSPEE3D) in US Army, US Marine Corps, Australian Army, Japanese and
Ukrainian field trials and the specific parts printed (e.g. sprockets, brackets, valve bodies, M1A1 or M88 parts,
truck parts, weapon-mount parts); the Army's Expeditionary Lab Mobile (ExLab), Rapid Fabrication via Additive
Manufacturing on the Battlefield (R-FAB), the Jointless Hull project, Army Research Laboratory (ARL) and DEVCOM
cold-spray repairs of ground-vehicle and helicopter parts (the ground-vehicle ones), Marine Corps X-FAB and Advanced
Manufacturing Operations Cell parts, Army National Guard printed parts, field-deployable DED (e.g. Meltio wire-laser
in a container, Phillips Hybrid Additive, Xact Metal or Velo3D in a shelter), and DLA's Joint Additive Manufacturing
Model Exchange (JAMMEX) parts. For each part, also say where and how quickly it was printed in the field, and what
fit, function or field tests it passed. Exclude aircraft, helicopters and spacecraft parts and naval ship parts.

# Metal Additively Manufactured Parts for Land Forces and Ground Defense: An Evidence-Based Inventory

## 1. Overview and Limitations

This report catalogs every specific, named, real metal (or metal-candidate) additively manufactured part that could be identified in the open literature for land forces and ground defense applications, excluding aircraft, helicopter, spacecraft, and naval ship components. The search covered academic papers, theses, DTIC reports, conference proceedings, patents, and review articles. A critical finding is that **the publicly documented inventory of fully qualified, fielded metal AM parts for ground-force applications remains remarkably thin** compared to aerospace. Many programs and demonstrations are described at the strategy or capability level without naming individual components, their materials, dimensions, or test outcomes. Where specific details are not published, this is explicitly stated.

The following table summarizes all identified parts, followed by a paragraph per entry.

| Part name | Platform / vehicle | Organization / printer | AM process & material | Key specifications, dimensions, NSN & tests | Status / date | What it replaced |
|---|---|---|---|---|---|---|
| Armored-vehicle wheel-bearing cover | Australian Army armored vehicle; model not published | Australian Army and SPEE3D; machine model not stated | Supersonic cold-spray AM; alloy and post-processing not published | Manufactured during a 12-month field trial and vehicle-tested. Dimensions, mass, orientation, NSN, criteria, and quantitative results not published. (patel2022metal3dprinting pages 1-2) | Field trial, reported by 2022; formal fielding not established | Conventionally supplied cover; original process and savings not published |
| RAMBO M203-type grenade launcher and ammunition | 40 mm grenade-launcher demonstrator | U.S. Army ManTech, RDECOM, ARL, Edgewood Chemical and Biological Center, ARDEC, and America Makes | Multiple AM processes/materials; component-level assignments not published in cited evidence | Complete weapon and compatible ammunition made in a six-month project; successful ARDEC live-fire test. Dimensions, mass, orientation, NSN, round count, and NDE not published. (blantonUnknownyearcfellowa pages 14-20, blantonUnknownyearcfellow pages 14-20) | Functional prototype; live-fired; not shown as fielded | Demonstrated an AM alternative to conventionally manufactured launcher and ammunition |
| Powertrain impeller fan | M1 Abrams tank powertrain | U.S. Army Research Laboratory; printer not published | Metal powder-bed fusion; alloy, heat treatment, HIP, finishing, and orientation not published | Designed for erosive sand/dust exposure; greater surface hardness was expected to extend life. Dimensions, mass, NSN, allowables, and measured durability results not published. (stavropoulos2026additivemanufacturingin pages 7-9) | Research prototype; vehicle-test and fielding status not published | Conventional impeller vulnerable to sand/dust erosion; savings not published |
| Vehicle-mounted night-vision-device mounting part | U.S. Army combat vehicle; exact platform/system not identified | U.S. Army; producing organization and printer not published | Two AM versions in different materials; process, materials, and finishing not published | Produced within several days. Dimensions, mass, orientation, NSN, fit/function results, and qualification authority not published. (stankiewiczUnknownyearadditivemanufacturingin pages 10-13, stankiewicz2023additivemanufacturingin pages 10-13) | Replacement prototypes, 2020; fielding not published | Discontinued supplier part; conventional replacement reportedly cost $10,000 and required three months |
| Periscope-system replacement components | British Army Titan and Trojan armored engineer vehicles | Babcock International for British Army; printer and approval authority not published | Metal AM; process, alloy, heat treatment, and finishing not published | Preserve operator visibility and address obsolescence. Exact component names, dimensions, mass, NSNs, and test results not published. (stankiewiczUnknownyearadditivemanufacturingin pages 10-13, stankiewicz2023additivemanufacturingin pages 10-13) | Obsolescence-management replacements reported by 2023; fleet status unclear | Obsolete or commercially unavailable periscope components |
| Jointless underbody hull / hull-scale structures | Future U.S. Army combat vehicles; M113 is historical context only | DEVCOM GVSC, ASTRO America, Ingersoll Machine Tool, Siemens, MELD Manufacturing; Rock Island Arsenal | MELD additive-friction-stir deposition; intended for aluminum structures, but actual hull alloy not published | Target machine envelope about 30 × 20 × 12 ft; other reported research/production envelopes are 2 × 3 × 3 ft and about 20 × 30 × 10 ft. These are machine—not completed-part—dimensions. No operational hull, mass, NSN, ballistic/blast test, or qualification result publicly identified. (wells2022mechanicalandphysicala pages 15-22, ficzere2024additivemanufacturingin pages 1-3, wells2022mechanicalandphysical pages 15-22, patel2022metal3dprinting pages 2-4) | Development program; no publicly verified fielded hull | Multi-piece welded/forged underbody hulls; intended to reduce joints and welds |
| Unspecified on-site metal replacement parts | M113 tracked armored personnel carrier | Allied military field-maintenance activity; exact force, unit, and printer not published | Metal AM; process, machine, alloy, and post-processing not published | Review reports various M113 parts made on site but does not name them. Dimensions, mass, NSNs, tests, and approval route not published. (stavropoulos2026additivemanufacturingin pages 7-9) | In-field maintenance demonstration; individual-part status unknown | Conventionally supplied M113 spares unavailable at point of need |
| Pulley; air-firing-hatch retainer; rear-door interior handle; fuel-valve handle; fastener | MT-LB tracked armored personnel carrier | Finnish/international maintenance study; no physical producer or approver identified | AM candidates; evidence does not establish that every item was physically metal-printed. Processes, machines, and materials not published | Named dataset used for system-dynamics modeling. Dimensions, mass, orientation, NSNs, physical tests, and qualification results not published. (stavropoulos2026additivemanufacturingin pages 7-9) | Candidate/modeling study, not confirmed fielded hardware | Conventional stocked MT-LB spares; model predicted better recovery, without part-specific savings |
| Hammer axis | Swedish AK5C assault rifle | Lasertech LSH AB, Karlskoga; tested by Saab in Östersund | DMLS, EOS M 290, MS1 maraging steel; support removal/fitting; exact heat treatment not published | Two axes each survived 1,000 rounds without severe damage; diameter fell from 5.00 to 4.98 mm and wear was observed. Rifle achieved 639 rounds/min versus 600-round/min requirement. Other dimensions, mass, orientation, NSN, and CT/NDE not published. (simic2018additivemanufacturingfor pages 36-41, simic2018additivemanufacturingfor pages 31-36, simic2018additivemanufacturingfor pages 1-5, simic2018additivemanufacturingfor pages 12-16) | Functional prototype, firing-tested in 2018; not fielded | Conventional 34CrNiMoS6 high-strength-steel axis |
| Gas cylinder | Swedish AK5C assault rifle | Lasertech LSH AB, Karlskoga; tested by Saab in Östersund | DMLS, EOS M 290, Inconel 718; supports removed, edges polished, threads/pins finished, spring/pin installed; heat treatment not published | Intended bore 16.84 mm; finished bore 17.03 mm. Survived 1,000 semiautomatic rounds, but leakage prevented normal automatic fire; 595 rounds/min versus 600 required. Mass, orientation, NSN, CT/NDE, pressure, and gas temperature not published. (simic2018additivemanufacturingfor pages 36-41, simic2018additivemanufacturingfor pages 31-36, simic2018additivemanufacturingfor pages 1-5, simic2018additivemanufacturingfor pages 12-16) | Functional but deficient prototype, tested in 2018; not fielded | Conventional X5CrNi18-10 stainless-steel gas cylinder |
| Brake-fluid reservoir/tank and redesigned insert | Light tactical multirole vehicle braking system | Czech University of Defence-led multinational team; printer not published | Polymer—not metal—AM: recycled PETG, Prusament PETG/PTG, PP11, and nylon-CF15; original brass insert redesigned in polymer | Print time reduced from 22 h to 18 h and then 13 h; final design used 82% less support. Passed installation checks for fit, sealing, and static stability, followed by controlled driving; final mileage and durability not published. Dimensions, mass, orientation, and NSN not published. (kravcov2026utilizationofadditive pages 1-3, kravcov2026utilizationofadditive pages 6-9, kravcov2026utilizationofadditive pages 9-12, kravcov2026utilizationofadditive pages 12-15) | Rapid-repair prototype and preliminary driving trial, 2025–2026; not a qualified metal part | Original polymer reservoir with brass insert; demonstrates polymer replacement of the insert |
| M252 baseplate locking mechanism | M252 81 mm mortar | 626th Light Support Battalion, 101st Airborne Division, with UTK-DARC | Not AM in reported build: CNC-machined billet aluminum; CSAM, WAAM, and captured-metal AM were only demonstrated as alternatives | Reverse-engineered without OEM drawings, test-fitted, and dry-fired. Dimensions, mass, alloy grade, NSN, load limits, and live-fire results not published. (bolton2026u.s.armyallied pages 3-4, bolton2026u.s.armyallied pages 4-4) | Machined prototype, tested in 2026; not fielded | Reverse-engineered replacement for existing locking mechanism; savings not published |
| Swing-arm machine-gun-mount prototype | U.S. Army Infantry Squad Vehicle | 626th Light Support Battalion, 101st Airborne Division | Polymer—not metal—ABS material-extrusion prototype; printer not published | Printed for fit evaluation. Dimensions, mass, orientation, NSN, weapon load, vibration, firing, and vehicle-test results not published. (bolton2026u.s.armyallied pages 4-4) | Fit-check prototype, reported in 2026; later metal fabrication not documented | Proposed mount prototype; no confirmed replaced item |
| Additively repaired AGT1500 components | Honeywell AGT1500 turbine engine for M1 Abrams | U.S. Army; organization, machine, and approval authority not published | Additive repair; component names, process, alloy, heat treatment, and finishing not published | Public evidence references AGT1500 component repair without identifying parts. Dimensions, mass, orientation, NSNs, temperature/pressure requirements, NDE, engine tests, and savings not published. (stankiewiczUnknownyearadditivemanufacturingin pages 10-13, stankiewicz2023additivemanufacturingin pages 10-13) | Repair demonstration; qualification and fielding status not published | Worn/damaged engine components otherwise needing conventional depot repair or replacement |
| About 400 AM-candidate components across eight armored-vehicle platforms | French, German, and Royal Netherlands vehicles used in Serval–Barkhane; individual platforms/parts not named | European multinational logistics study; no physical producer or printer identified | Candidate set for localized AM; individual processes and materials not published | About 400 of 3,000 components judged suitable. Modeling estimated total savings up to 47%, part-specific savings of 20–61%, and logistics-only savings near 9%. Dimensions, NSNs, and tests not published. (kravcov2026utilizationofadditive pages 3-6) | Feasibility/modeling result, not a catalog of printed or fielded parts | Conventionally stocked and transported expeditionary spares |


*Table: Evidence-qualified inventory of named ground-force AM parts and closely related reported candidates or nonmetal prototypes. It explicitly flags unpublished dimensions, materials, NSNs, tests, and cases that were not actually metal-additively manufactured.*

---

## 2. Part-by-Part Descriptions

### 2.1 Armored-Vehicle Wheel-Bearing Covers (SPEE3D / Australian Army)

Australian Army soldiers fabricated armored-vehicle wheel-bearing covers during a 12-month field trial of SPEE3D's supersonic cold-spray metal 3D-printing technology (patel2022metal3dprinting pages 1-2). SPEE3D's process uses compressed air to accelerate metal powder to supersonic velocities; particles bond on impact in the solid state, producing parts that can reportedly be used directly off the printer and may be "stronger than cast" (patel2022metal3dprinting pages 1-2). The specific vehicle model, alloy (aluminum or copper), post-processing, dimensions, mass, build orientation, NSN, and quantitative pass/fail criteria are not published in the peer-reviewed literature examined. The trial demonstrated the feasibility of on-demand metal part production in a field environment. SPEE3D's WarpSPEE3D and XSPEE3D printers have been demonstrated in exercises with the U.S. Army, U.S. Marine Corps, and other allied forces, but the specific part names from those trials (e.g., sprockets, brackets, valve bodies) were not documented in the academic sources retrieved; they appear primarily in company press releases and DVIDS articles.

### 2.2 RAMBO Grenade Launcher (US Army MANTECH / ARDEC / America Makes)

The Rapid Additively Manufactured Ballistics Ordnance (RAMBO) project was a six-month collaboration between U.S. Army Manufacturing Technology (MANTECH), the U.S. Army Research, Development and Engineering Command (RDECOM), and America Makes (blantonUnknownyearcfellowa pages 14-20, blantonUnknownyearcfellow pages 14-20). The project produced a complete 40 mm grenade launcher using multiple AM processes, with compatible ammunition developed by the Army Research Laboratory and the U.S. Army Edgewood Chemical and Biological Center. The U.S. Army Armament Research, Development and Engineering Center (ARDEC) conducted the first successful live-fire test of the additively manufactured weapon and ammunition. The specific AM processes for each component (barrel, receiver, etc.), alloys, heat treatments, dimensions, mass, and detailed ballistic test data are not published in the cited sources. RAMBO demonstrated that a complete weapon system could be additively manufactured to withstand military firing requirements, but it was a functional prototype, not fielded hardware.

### 2.3 M1 Abrams Powertrain Impeller Fan (US ARL / PBF)

The U.S. Army Research Laboratory produced a powder-bed-fusion (PBF) impeller fan for the M1 Abrams tank powertrain, targeting a component exposed to erosive sand and dust conditions (stavropoulos2026additivemanufacturingin pages 7-9). Greater surface hardness was expected to extend service life. The specific alloy, PBF machine model, heat treatment, HIP conditions, finishing, dimensions, mass, build orientation, NSN, and measured durability results are not published. The Army also investigated high-strength steels such as AF-96 and qualified industrial metal AM suppliers for ground vehicle sustainment, including systems capable of producing larger components in Inconel 718 and aluminum CP1 (stavropoulos2026additivemanufacturingin pages 7-9). The impeller fan appears to have remained at the research prototype stage.

### 2.4 Vehicle-Mounted Night-Vision-Device Mount (US Army, 2020)

In 2020, the U.S. Army used additive manufacturing to produce two versions of a replacement mounting part for night-vision devices on combat vehicles, after the original supplier discontinued the part (stankiewiczUnknownyearadditivemanufacturingin pages 10-13, stankiewicz2023additivemanufacturingin pages 10-13). The conventional replacement reportedly required three months and cost $10,000, while AM produced the parts within several days at substantially lower cost. The two versions used different materials, but the specific AM process, materials, printer, dimensions, NSN, and fit/function test results are not published. This case exemplifies the obsolescence-management use case driving much of the Army's AM adoption interest.

### 2.5 Titan and Trojan Periscope-System Parts (Babcock / British Army)

Babcock International Group produced metal 3D-printed replacement components for the British Army's Titan and Trojan armored engineer vehicle fleets (stankiewiczUnknownyearadditivemanufacturingin pages 10-13, stankiewicz2023additivemanufacturingin pages 10-13). These parts belong to the vehicles' periscope systems and are intended to preserve operator visibility, extend vehicle operability, and address technical and commercial obsolescence. The specific periscope part names, metal alloy, AM process, machine model, heat treatment, dimensions, mass, NSN, approval authority, and quantitative test results are not published in the academic literature examined.

### 2.6 Jointless Hull Underbody Structures (DEVCOM GVSC / MELD / Rock Island Arsenal)

The U.S. Army's Jointless Hull project, led by DEVCOM Army Ground Vehicle Systems Center with ASTRO America, Ingersoll Machine Tool, Siemens, and MELD Manufacturing, is developing what is described as the world's largest metal 3D printer at Rock Island Arsenal (wells2022mechanicalandphysicala pages 15-22, ficzere2024additivemanufacturingin pages 1-3, wells2022mechanicalandphysical pages 15-22, patel2022metal3dprinting pages 2-4). The stated objective is to produce monolithic, one-piece underbody hulls for combat vehicles, eliminating joints and welds that represent structural vulnerabilities. MELD's additive friction stir deposition (AFSD) process was selected; the target machine envelope is approximately 30 ft × 20 ft × 12 ft, with a smaller research system at 2 ft × 3 ft × 3 ft (wells2022mechanicalandphysicala pages 15-22, wells2022mechanicalandphysical pages 15-22). In June 2022, MELD won a U.S. Army contract to build the large machine (patel2022metal3dprinting pages 2-4). However, no publicly verified completed hull panel, armor plate, or structural component has been identified, and no alloy, ballistic test, or qualification result has been published. The program targets aluminum alloys (5xxx/7xxx series) based on related AFSD research.

### 2.7 M113 APC On-Site Metal Replacement Parts (Allied Field Maintenance)

Various metal parts for the M113 fully tracked armored personnel carrier were manufactured on-site for in-field maintenance by allied forces including Australian and Norwegian military units (stavropoulos2026additivemanufacturingin pages 7-9). The specific component names, metal alloys, AM processes, machines, dimensions, and test results are not published. This demonstrates field-level metal AM capability for a legacy tracked vehicle platform widely used by land forces globally.

### 2.8 MT-LB APC Spare-Part Candidates (Finnish/International Study)

A maintenance study of the MT-LB armored personnel carrier identified AM-candidate spare parts including a pulley, air-firing hatch retainer, rear-door interior handle, fuel valve handle, and fastener (stavropoulos2026additivemanufacturingin pages 7-9). System dynamics modeling suggested that incorporating metal AM at mechanized battalion-level maintenance could improve APC recovery rates. However, it is not confirmed that all of these parts were physically metal-printed; the study used them as a modeling dataset. Individual material, process, and test specifics are not published.

### 2.9 AK5C Hammer Axis (Lasertech / Saab / Swedish Defense)

Two hammer axes for the Swedish AK5C assault rifle were additively manufactured by Lasertech LSH AB in Karlskoga using direct laser metal sintering (DMLS) on an EOS M 290 in MS1 maraging steel (simic2018additivemanufacturingfor pages 36-41, simic2018additivemanufacturingfor pages 31-36, simic2018additivemanufacturingfor pages 1-5). The conventional part material is 34CrNiMoS6 high-strength steel (simic2018additivemanufacturingfor pages 12-16). Each axis survived 1,000 rounds of firing without severe damage; the diameter decreased from 5.00 mm to 4.98 mm due to friction-related abrasion. The rifle achieved 639 rounds/min, exceeding the 600 rounds/min requirement at 20°C (simic2018additivemanufacturingfor pages 1-5). System requirements included corrosion resistance in saline air, operation from −40 to +40°C, and a component lifetime of at least 1,000–10,000 rounds (simic2018additivemanufacturingfor pages 12-16). The parts are functional prototypes tested in 2018; they have not been fielded. Mass, build orientation, NSN, CT/NDE, and detailed heat-treatment parameters are not published.

### 2.10 AK5C Gas Cylinder (Lasertech / Saab / Swedish Defense)

The gas cylinder for the AK5C was produced by DMLS on an EOS M 290 in Inconel 718 (simic2018additivemanufacturingfor pages 36-41, simic2018additivemanufacturingfor pages 31-36, simic2018additivemanufacturingfor pages 1-5). The conventional material is X5CrNi18-10 austenitic stainless steel (simic2018additivemanufacturingfor pages 12-16). Post-processing included support removal, edge polishing, thread machining, and installation of an internal spring and pin. The intended bore was 16.84 mm, but the finished bore was 17.03 mm due to a build interruption and support-material-related issues (simic2018additivemanufacturingfor pages 36-41). The part survived 1,000 rounds of semiautomatic fire but could not sustain automatic fire due to gas leakage from the oversized bore; firing rate was 595 rounds/min versus the required 600 (simic2018additivemanufacturingfor pages 1-5). Two initial build attempts failed before two successful builds were achieved (simic2018additivemanufacturingfor pages 31-36). This is a functional but deficient prototype from 2018, not fielded.

### 2.11 Brake-Fluid Reservoir (Czech University of Defence / Light Tactical Vehicle)

A brake-fluid reservoir for a light tactical multirole vehicle was re-engineered and produced using polymer AM as a rapid-repair case study within the Battle Damage Repair framework aligned with STANAG 2418 (kravcov2026utilizationofadditive pages 1-3, kravcov2026utilizationofadditive pages 6-9, kravcov2026utilizationofadditive pages 9-12, kravcov2026utilizationofadditive pages 12-15). The original part is a polymer tank with a brass insert; the redesigned version replaces the brass insert with polymer. Multiple material variants were printed (recycled PETG, Prusament PETG/PTG, PP11, and nylon with 15% carbon fiber) and tested on the vehicle. Design optimization using DfAM principles reduced print time from 22 h to 13 h and support volume by 82% (kravcov2026utilizationofadditive pages 9-12). The prototypes passed installation checks for fitness, sealing, and mechanical stability and underwent controlled driving tests (kravcov2026utilizationofadditive pages 12-15). Component criticality was classified per AQAP-2070. This is explicitly a **polymer**, not metal, rapid-repair demonstration but is included because it exemplifies the AM-for-rapid-repair workflow applicable to ground vehicles.

### 2.12 M252 Baseplate Locking Mechanism (626th LSB / 101st Airborne)

Soldiers from the 626th Light Support Battalion, 101st Division Sustainment Brigade, 101st Airborne Division, reverse-engineered an M252 baseplate locking mechanism without OEM drawings using a Zeiss 3D scanner and SOLIDWORKS at the UTK Defense Development and Applied Research Center (bolton2026u.s.armyallied pages 3-4, bolton2026u.s.armyallied pages 4-4). The prototype was CNC-machined from billet aluminum, test-fitted, and dry-fired. Alternative AM workflows including cold spray AM, wire arc AM, and captured-metal 3D printing were demonstrated but not used for the actual fabricated part. This represents the emerging Army 91E Allied Trades Specialist reverse-engineering capability rather than a fielded AM part.

### 2.13 ISV Swing-Arm Machine-Gun Mount Prototype (626th LSB / 101st Airborne)

As part of the same training program, soldiers designed a swing-arm machine-gun mount for the Infantry Squad Vehicle in SOLIDWORKS and 3D-printed it in ABS plastic for fit evaluation (bolton2026u.s.armyallied pages 4-4). Additional metal prototypes were planned to be CNC-machined from steel and aluminum but are not documented as completed. This is a polymer prototype only; it is included because it represents a real reverse-engineering project targeting a specific ground-vehicle accessory.

### 2.14 Honeywell AGT1500 Engine Components (US Army Additive Repair)

The U.S. Army has used additive manufacturing to repair components from the Honeywell AGT 1500 gas-turbine engine powering the M1 Abrams (stankiewiczUnknownyearadditivemanufacturingin pages 10-13, stankiewicz2023additivemanufacturingin pages 10-13). The specific component names, AM repair process, alloy, heat treatment, test results, and qualification status are not published in the available academic literature. This is noted as a repair demonstration.

### 2.15 Serval–Barkhane AM-Candidate Components (European Multinational Operations)

An evaluation of AM deployment in expeditionary environments during European force participation in Operation Serval–Operation Barkhane identified approximately 400 out of 3,000 components across eight standardized armored-vehicle platforms jointly operated by the Royal Netherlands Army, France, and Germany as suitable candidates for localized AM production (kravcov2026utilizationofadditive pages 3-6). Modeling estimated total cost savings up to 47%, with part-specific savings ranging from 20% to 61%. Even logistics-only optimization yielded approximately 9% cost reductions. Individual part names, platforms, materials, and processes are not published; this is a modeling and feasibility study rather than a catalog of printed parts.

---

## 3. Programs Without Specific Named Parts

Several major programs are well-documented at the strategy level but do not publicly identify specific named metal parts for ground applications in the academic literature:

**Army Expeditionary Lab Mobile (ExLab):** Operational since 2012, the ExLab connects scientists and engineers with forward-deployed soldiers to solve unit-specific problems using additive manufacturing and rapid prototyping (blantonUnknownyearcfellow pages 26-31). Specific metal parts produced are not named in the public literature. R-FAB (Rapid Fabrication via Additive Manufacturing on the Battlefield) was first used during an Army assessment in Texas in 2016 and prints battle-damage-assessment repair and emergency-repair parts in the field, with material capability from soft rubber to high-strength Kevlar-reinforced nylon (blantonUnknownyearcfellow pages 26-31).

**USMC Expeditionary Fabrication Facility (XFAB):** First fielded in June 2022, the XFAB contains polymer AM capabilities and was scheduled to receive metal AM capability in FY2025 (strieby2024operationalizingmetaladditivea pages 1-9, strieby2024operationalizingmetaladditivea pages 18-23). The ExMan system paired a 3D Hybrid Solutions hybrid AM (WAAM) machine with a Tormach CNC machine for operational experimentation since 2018 (strieby2024operationalizingmetaladditivea pages 1-9). Candidate metal AM processes for the XFAB include WAAM, liquid metal (Xerox ElemX), fused filament fabrication (Markforged Metal X), and bound metal deposition (Desktop Metal Studio System 2) (strieby2024operationalizingmetaladditivea pages 18-23). Over 160 3D printers were deployed and 200+ new individual parts added to the USMC AM library, though these were predominantly polymer (strieby2024operationalizingmetaladditivea pages 1-9).

**DLA Joint Additive Manufacturing Model Exchange (JAMMEX):** The DoD AM Strategy identifies JAMMEX as a repository for AM technical data packages, but specific named ground-vehicle metal parts are not individually identified in the academic literature (stavropoulos2026additivemanufacturingin pages 7-9). The U.S. Army has assessed more than 40,000 ground-vehicle parts and developed over 600 CAD models for on-demand fabrication (stavropoulos2026additivemanufacturingin pages 7-9).

---

## 4. Key Observations

1. **Most publicly documented ground-force metal AM parts remain at the prototype, demonstration, or feasibility-study stage.** The AK5C hammer axis and gas cylinder represent the most thoroughly documented firing-tested metal AM parts in the land-force scope, with specific alloys, processes, dimensions, and round counts published (simic2018additivemanufacturingfor pages 36-41, simic2018additivemanufacturingfor pages 31-36, simic2018additivemanufacturingfor pages 1-5).

2. **The gap between aerospace and ground-vehicle AM maturity is significant.** While aerospace programs have fielded qualified metal AM parts (e.g., GE fuel nozzles, Airbus brackets), ground-vehicle programs remain largely in the development or obsolescence-management phase.

3. **Cold spray (SPEE3D) and additive friction stir deposition (MELD) represent the most distinctive AM processes for land forces**, targeting field-deployable repair and large-scale hull manufacturing respectively. Neither has yet produced a publicly documented qualified production part for ground vehicles.

4. **The 626th LSB / 101st Airborne training pipeline** (Bolton et al., 2026) demonstrates a rapidly maturing capability to reverse-engineer and fabricate parts for the M252 mortar, M119 howitzer, and Infantry Squad Vehicle, using combined CAD/scan/CNC/AM workflows with CSAM, WAAM, and captured-metal printing demonstrated as alternative processes (bolton2026u.s.armyallied pages 1-3, bolton2026u.s.armyallied pages 3-4, bolton2026u.s.armyallied pages 4-4).

5. **Qualification remains the principal barrier.** The absence of NSNs, formal engineering approval documentation, and published allowables data for nearly all identified parts reflects the current state of DoD metal AM qualification for ground systems, which is less mature than for aviation applications under Army Directive 2019-29 and DoDI 5000.93.

6. **Many specific SPEE3D parts** (sprockets, brackets, valve bodies for M1A1/M88, truck parts, weapon mounts) are referenced in company press releases and DVIDS articles but do not appear in the peer-reviewed academic or DTIC literature examined here. A complete catalog would require mining those non-academic primary sources directly.

References

1. (patel2022metal3dprinting pages 1-2): Prachi Patel. Metal 3d printing is showing its mettle. ACS Central Science, 8:1231-1234, Sep 2022. URL: https://doi.org/10.1021/acscentsci.2c01030, doi:10.1021/acscentsci.2c01030. This article has 1 citations and is from a highest quality peer-reviewed journal.

2. (blantonUnknownyearcfellowa pages 14-20): CJR Blanton, MT Sturgeon, and MDE Waters. C fellow. Unknown journal, Unknown year.

3. (blantonUnknownyearcfellow pages 14-20): CJR Blanton, MT Sturgeon, and MDE Waters. C fellow. Unknown journal, Unknown year.

4. (stavropoulos2026additivemanufacturingin pages 7-9): Panagiotis G. Stavropoulos, H. Bikas, and Fotis Stamatopoulos. Additive manufacturing in defense: applications and implementation framework for smaller nations. Journal of Manufacturing and Materials Processing, 10:428, Oct 2026. URL: https://doi.org/10.3390/jmmp10100428, doi:10.3390/jmmp10100428. This article has 0 citations.

5. (stankiewiczUnknownyearadditivemanufacturingin pages 10-13): G Stankiewicz, K Kowalski, and R Kocur. Additive manufacturing in military using produkcja przyrostowa w zastosowaniach wojskowych. Unknown journal, Unknown year.

6. (stankiewicz2023additivemanufacturingin pages 10-13): Grzegorz Stankiewicz, Robert Kocur, and Kazimierz Kowalski. Additive manufacturing in military using. Systemy Logistyczne Wojsk, 58:127-146, Sep 2023. URL: https://doi.org/10.37055/slw/175936, doi:10.37055/slw/175936. This article has 8 citations.

7. (wells2022mechanicalandphysicala pages 15-22): MC Wells. Mechanical and physical properties in additive friction stir deposited aluminum. Unknown journal, 2022.

8. (ficzere2024additivemanufacturingin pages 1-3): Péter Ficzere. Additive manufacturing in the military and defence industry. Design of Machines and Structures, 12:73-77, Nov 2024. URL: https://doi.org/10.32972/dms.2022.016, doi:10.32972/dms.2022.016. This article has 9 citations.

9. (wells2022mechanicalandphysical pages 15-22): MC Wells. Mechanical and physical properties in additive friction stir deposited aluminum. Unknown journal, 2022.

10. (patel2022metal3dprinting pages 2-4): Prachi Patel. Metal 3d printing is showing its mettle. ACS Central Science, 8:1231-1234, Sep 2022. URL: https://doi.org/10.1021/acscentsci.2c01030, doi:10.1021/acscentsci.2c01030. This article has 1 citations and is from a highest quality peer-reviewed journal.

11. (simic2018additivemanufacturingfor pages 36-41): E Simic. Additive manufacturing for field repair and maintenance of the assault rifle ak5c–a feasibility study. Unknown journal, 2018.

12. (simic2018additivemanufacturingfor pages 31-36): E Simic. Additive manufacturing for field repair and maintenance of the assault rifle ak5c–a feasibility study. Unknown journal, 2018.

13. (simic2018additivemanufacturingfor pages 1-5): E Simic. Additive manufacturing for field repair and maintenance of the assault rifle ak5c–a feasibility study. Unknown journal, 2018.

14. (simic2018additivemanufacturingfor pages 12-16): E Simic. Additive manufacturing for field repair and maintenance of the assault rifle ak5c–a feasibility study. Unknown journal, 2018.

15. (kravcov2026utilizationofadditive pages 1-3): Alexander Ilkstrom-Kravcov, S. Rautio, M. Vlkovský, M. H. Rodriguez, F. Khoshnaw, and T. Slajs. Utilization of additive manufacturing for rapid repair in military applications. Advances in Military Technology, pages 325-344, Jun 2026. URL: https://doi.org/10.3849/aimt.02032, doi:10.3849/aimt.02032. This article has 1 citations.

16. (kravcov2026utilizationofadditive pages 6-9): Alexander Ilkstrom-Kravcov, S. Rautio, M. Vlkovský, M. H. Rodriguez, F. Khoshnaw, and T. Slajs. Utilization of additive manufacturing for rapid repair in military applications. Advances in Military Technology, pages 325-344, Jun 2026. URL: https://doi.org/10.3849/aimt.02032, doi:10.3849/aimt.02032. This article has 1 citations.

17. (kravcov2026utilizationofadditive pages 9-12): Alexander Ilkstrom-Kravcov, S. Rautio, M. Vlkovský, M. H. Rodriguez, F. Khoshnaw, and T. Slajs. Utilization of additive manufacturing for rapid repair in military applications. Advances in Military Technology, pages 325-344, Jun 2026. URL: https://doi.org/10.3849/aimt.02032, doi:10.3849/aimt.02032. This article has 1 citations.

18. (kravcov2026utilizationofadditive pages 12-15): Alexander Ilkstrom-Kravcov, S. Rautio, M. Vlkovský, M. H. Rodriguez, F. Khoshnaw, and T. Slajs. Utilization of additive manufacturing for rapid repair in military applications. Advances in Military Technology, pages 325-344, Jun 2026. URL: https://doi.org/10.3849/aimt.02032, doi:10.3849/aimt.02032. This article has 1 citations.

19. (bolton2026u.s.armyallied pages 3-4): Christopher Bolton, Moises Chavez, Matthew Patterson, and Kaitlyn Toth. U.s. army allied trades specialist workforce development for advanced manufacturing. Proceedings of the MMRL-XMO Industrial Seminar 2026, Aug 2026. URL: https://doi.org/10.5703/1288284318678, doi:10.5703/1288284318678. This article has 0 citations.

20. (bolton2026u.s.armyallied pages 4-4): Christopher Bolton, Moises Chavez, Matthew Patterson, and Kaitlyn Toth. U.s. army allied trades specialist workforce development for advanced manufacturing. Proceedings of the MMRL-XMO Industrial Seminar 2026, Aug 2026. URL: https://doi.org/10.5703/1288284318678, doi:10.5703/1288284318678. This article has 0 citations.

21. (kravcov2026utilizationofadditive pages 3-6): Alexander Ilkstrom-Kravcov, S. Rautio, M. Vlkovský, M. H. Rodriguez, F. Khoshnaw, and T. Slajs. Utilization of additive manufacturing for rapid repair in military applications. Advances in Military Technology, pages 325-344, Jun 2026. URL: https://doi.org/10.3849/aimt.02032, doi:10.3849/aimt.02032. This article has 1 citations.

22. (blantonUnknownyearcfellow pages 26-31): CJR Blanton, MT Sturgeon, and MDE Waters. C fellow. Unknown journal, Unknown year.

23. (strieby2024operationalizingmetaladditivea pages 1-9): S Strieby. Operationalizing metal additive manufacturing for expeditionary employment by the united states marine corps. Unknown journal, 2024.

24. (strieby2024operationalizingmetaladditivea pages 18-23): S Strieby. Operationalizing metal additive manufacturing for expeditionary employment by the united states marine corps. Unknown journal, 2024.

25. (bolton2026u.s.armyallied pages 1-3): Christopher Bolton, Moises Chavez, Matthew Patterson, and Kaitlyn Toth. U.s. army allied trades specialist workforce development for advanced manufacturing. Proceedings of the MMRL-XMO Industrial Seminar 2026, Aug 2026. URL: https://doi.org/10.5703/1288284318678, doi:10.5703/1288284318678. This article has 0 citations.
