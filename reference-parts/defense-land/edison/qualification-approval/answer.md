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

Scope: how land-defense AM parts are qualified and approved, with the specific parts that went through each
route. Look for: Army Directive 2019-29 (Enabling Readiness and Modernization Through Advanced Manufacturing), the
Army's Additive Manufacturing Implementation Plan and its part-approval process, DoD Instruction 5000.93 (Use of
Additive Manufacturing in the DoD), the DoD Additive Manufacturing Strategy (2021), TACOM, AMCOM and CECOM
engineering support activities approving printed parts, DLA's process for adding printed parts to the supply system
(NSNs, technical data packages, MIL-STD-31000, JAMMEX), America Makes and NCDMM projects on Army ground vehicles
(for example the Army "Additive Manufacturing for Army vehicles" project calls, Maturation of Advanced Manufacturing
for Low-cost Sustainment MAMLS), the Army's "AM parts list" or "parts approved for printing", Army Materiel Command
and Army Contracting Command contracts for printed spares, DEVCOM GVSC qualification of printed ground-vehicle
parts (destructive and field tests), Rock Island Arsenal and Anniston Army Depot first-article tests, and
international equivalents (UK MoD/DE&S, Australian Army, Bundeswehr, Rheinmetall, KNDS). For every route name the
parts that were approved through it, with the data and test results that were published.

# Additively Manufactured Parts for Land Forces and Defense: Catalog of Publicly Documented Components, Qualification Routes, and Approval Frameworks

## 1. Introduction and Important Caveats

This report catalogs every specific, named additively manufactured (AM) part for land-defense applications (excluding aircraft and spacecraft end items) that could be identified from publicly available academic literature, DTIC reports, standards documents, and press accounts. A critical finding of this survey is that **the vast majority of specific part identifications, NSNs, qualification test data, and engineering-approval dispositions for U.S. Army ground-vehicle AM parts are not published in unclassified, unrestricted public literature.** The Army's candidate-parts lists (e.g., the ~1,700 TACOM-screened candidates, including 100+ Abrams-specific components) and the results of the "Path to 450 Parts Qualified for Advanced Manufacturing" effort (Burton et al., SAE 2024-01-3928) are known to exist but were not obtainable in full text (dominonni2026additivemanufacturingas pages 1-3, dominonni2026additivemanufacturingas pages 7-9, dominonni2026additivemanufacturingas pages 3-7). Similarly, the Extra-Large Metal AM System program overview (Rodriguez et al., SAE 2024-01-3924) was identified but not retrievable. Many operational details carry CUI or distribution-limited markings.

## 2. Summary Table of Documented Parts

The following table lists every specific, named part or demonstrator found in public sources:

| Part name | Vehicle/system | Organization | AM process | Material | Status | Source |
|---|---|---|---|---|---|---|
| Powertrain impeller fan | M1 Abrams powertrain; intended for erosive sand-and-dust service | U.S. Army Research Laboratory | Powder-bed fusion; machine and finishing not published | Alloy not published; increased surface hardness was a design objective | R&D prototype; service qualification and approval not published | Stavropoulos et al., 2026 (stavropoulos2026additivemanufacturingin pages 7-9) |
| Pulley | M113 armored personnel carrier | UK, Australian, and/or Norwegian forces; exact producer and approving authority not identified publicly | On-site metal AM; process and machine not published | Not published | Field-demonstration/sustainment example; qualification results not published | Stavropoulos et al., 2026 (stavropoulos2026additivemanufacturingin pages 7-9) |
| Air-firing hatch retainer | M113 armored personnel carrier hatch system | UK, Australian, and/or Norwegian forces; exact producer and approving authority not identified publicly | On-site metal AM; process and machine not published | Not published | Field-demonstration/sustainment example; qualification results not published | Stavropoulos et al., 2026 (stavropoulos2026additivemanufacturingin pages 7-9) |
| Rear-door interior handle | M113 armored personnel carrier rear door | UK, Australian, and/or Norwegian forces; exact producer and approving authority not identified publicly | On-site metal AM; process and machine not published | Not published | Field-demonstration/sustainment example; qualification results not published | Stavropoulos et al., 2026 (stavropoulos2026additivemanufacturingin pages 7-9) |
| Fuel-valve handle | M113 armored personnel carrier fuel system | UK, Australian, and/or Norwegian forces; exact producer and approving authority not identified publicly | On-site metal AM; process and machine not published | Not published | Field-demonstration/sustainment example; qualification results not published | Stavropoulos et al., 2026 (stavropoulos2026additivemanufacturingin pages 7-9) |
| Fastener | M113 armored personnel carrier; specific attachment not published | UK, Australian, and/or Norwegian forces; exact producer and approving authority not identified publicly | On-site metal AM; process and machine not published | Not published | Field-demonstration/sustainment example; qualification results not published | Stavropoulos et al., 2026 (stavropoulos2026additivemanufacturingin pages 7-9) |
| Steel front bumper | 1953 Willys Jeep; mounted to vehicle frame | Oak Ridge National Laboratory Manufacturing Demonstration Facility under an Army military-vehicle project | Robotic TIG wire-arc DED/WAAM using Mitsubishi PA10-7C robot, Miller Dynasty 350 welder, and CK Worldwide WP-5 feeder; printed and machined | ER70S-6 mild-steel wire, 0.045 in diameter | Completed, installed, and displayed at the 2015 Defense Manufacturing Conference; no operational qualification reported | Love et al., 2016, Figs. 24–27 and 32–34 (love2016developmentanddemonstration pages 9-14, love2016developmentanddemonstration pages 21-30, love2016developmentanddemonstration pages 34-39) |
| Outer-door mold (nonmetal tooling) | Low-Velocity Airdrop Delivery vehicle door; resin-infusion mold | ORNL MDF/Army project | Cincinnati BAAM pellet extrusion; printed about 0.100 in oversize and CNC-machined | ABS with 20 wt% carbon fiber | Demonstrated; about 680 lb and one day; narrative reports $1,870, although Table 1 appears internally inconsistent | Love et al., 2016, Figs. 9–12 and Table 1 (love2016developmentanddemonstration pages 14-21, love2016developmentanddemonstration pages 21-30) |
| Inner-door mold (nonmetal tooling) | Low-Velocity Airdrop Delivery vehicle door; resin-infusion mold | ORNL MDF/Army project | Cincinnati BAAM pellet extrusion; printed about 0.100 in undersize and coated 0.25 in thick | ABS with 20 wt% carbon fiber; about 3 gal coating | Demonstrated; about 160 lb and three days; narrative reports $2,670, although Table 1 appears internally inconsistent | Love et al., 2016, Figs. 9–12 and Table 1 (love2016developmentanddemonstration pages 14-21, love2016developmentanddemonstration pages 21-30) |
| Roof replacement (nonmetal) | Low-Velocity Airdrop Delivery vehicle cab roof | ORNL MDF/Army project | Cincinnati BAAM pellet extrusion followed by machining/finishing | Carbon-fiber-reinforced ABS | Fabricated and installed; 180 lb feedstock, 3 h printing, 10 h reported production, and $2,060 | Love et al., 2016, Table 2 and Figs. 13–15 (love2016developmentanddemonstration pages 21-30) |
| Full replacement body (nonmetal) | 1953 Willys Jeep body on original frame and drivetrain | ORNL MDF/Army project | Cincinnati BAAM pellet extrusion; laser-tracker reconstruction, coating, finishing, and assembly | Carbon-fiber-reinforced ABS | Completed in under one month and displayed at the 2015 Defense Manufacturing Conference | Love et al., 2016, Figs. 16–23 (love2016developmentanddemonstration pages 21-30) |
| Periscope-system replacement components | British Army Titan and Trojan armored engineer vehicles; crew external-visibility system | Babcock International for the UK Ministry of Defence/British Army | Metal 3D printing; process, machine, post-treatment, and finishing not published | Not published | Produced for fleet support and obsolescence mitigation; formal certification evidence not published | Stankiewicz et al., 2023 (stankiewicz2023additivemanufacturingin pages 10-13, stankiewiczUnknownyearadditivemanufacturingin pages 10-13) |
| Wheel-bearing covers | Australian Army armored vehicle; model not published | Australian Army personnel using SPEE3D equipment; approving authority not published | SPEE3D supersonic cold-spray deposition; machine model and machining route not published | Metal alloy not published | Manufactured and field-tested during a 12-month Army trial; quantitative results not published | Patel, 2022 (patel2022metal3dprinting pages 1-2) |
| AGT1500 gas-turbine components | Honeywell AGT1500 engine powering the M1 Abrams | U.S. Army; facility and engineering approval not identified in the cited passage | AM repair; process, machine, heat treatment, and NDE not published | Not published | Repair/sustainment activity reported; component names and qualification results not published | Stankiewicz et al., 2023 (stankiewicz2023additivemanufacturingin pages 10-13) |
| Brake-fluid reservoir/tank (nonmetal temporary repair) | Unnamed light tactical multirole vehicle; installed in engine bay and connected to braking system | Czech/NATO-affiliated research team; no fleet engineering approval reported | Material extrusion/FFF; machine not published; build optimized from 22 to 13 h and support reduced 82% | Recycled PETG, Prusament PETG, Prusament PP11, and nylon with 15% carbon fiber | Prototypes tested for fit, sealing, stability, heat, vibration, fluid interaction, and controlled driving; not a qualified serial spare | Ilkstrom-Kravcov et al., 2026 (kravcov2026utilizationofadditive pages 12-15) |
| Protective cap for tank lens (nonmetal) | U.S. Army tank optical-lens system; exact tank not published | U.S. Army field-repair activity; producer and approving engineering authority not published | AM process and machine not published | Presumed polymer; exact material not published | Field-repair example cited by the DoD AM Strategy; qualification status not published | DoD Additive Manufacturing Strategy, 2021 (council2021departmentofdefense pages 4-6) |
| Sensor housing | U.S. Marine Corps sensor; exact system not published | U.S. Marine Corps | AM process, machine, post-processing, and inspection not published | Not published | Demonstrated example; fielding and qualification status not published | DoD Additive Manufacturing Strategy, 2021 (council2021departmentofdefense pages 4-6) |
| Jointless combat-vehicle hull (development target) | Future monolithic combat-vehicle hull intended to reduce joints and welds | Rock Island Arsenal with Army/DEVCOM participation | Extra-large-format metal AM; final process and machine not published | Not published | R&D program; target build envelope about 30 × 20 × 12 ft; no completed qualified hull established | Stavropoulos et al., 2026 (stavropoulos2026additivemanufacturingin pages 7-9) |
| ExMan hybrid-WAAM experimental parts | USMC expeditionary fabrication, repair, and refurbishment; no specific vehicle part named | U.S. Marine Corps using 3D Hybrid Solutions equipment | Wire-arc DED head integrated with Tormach CNC; about 18 × 11 × 16.25 in envelope and up to 8 lb/h deposition | Common welding wire; alloy for actual USMC parts not published | Used since 2018, including deployed environments; experimental and not a program of record | Strieby, 2024, Figs. 4–6 (strieby2024operationalizingmetaladditived pages 48-53) |
| ElemX aluminum demonstration parts | Navy/Marine Corps expeditionary-manufacturing evaluation aboard USS Essex | Naval Postgraduate School, U.S. Navy, and Marine Corps with Xerox | Xerox ElemX drop-on-demand liquid-metal jetting in an 8 × 8 × 20 ft ISO container | Aluminum 4008 wire | Experimental parts printed at NPS; system deployed aboard USS Essex in July 2022; operational part names and qualifications not published | Strieby, 2024, Figs. 9–11 (strieby2024operationalizingmetaladditived pages 53-59) |


*Table: Summary of publicly documented additive-manufacturing parts and demonstrators associated with land-defense systems. Nonmetal items and development concepts are explicitly labeled to distinguish them from completed metal end-use parts.*

## 3. Qualification and Approval Routes

The following table summarizes the institutional routes through which land-defense AM parts are screened, qualified, or approved:

| Route/framework | Issuing authority | Key provisions | Parts known to be approved through this route | Status/date |
|---|---|---|---|---|
| Army Directive 2019-29, *Enabling Readiness and Modernization Through Advanced Manufacturing* | Secretary of the Army | Directed Army organizations to identify AM opportunities and establish governance for advanced-manufacturing adoption. The retrieved evidence did not contain the directive text or a traceable approved-parts annex. | No specific metal part can be publicly tied to approval under this directive from the retrieved evidence; the Army’s underlying approved-parts list was not disclosed. | Issued 2019; superseding or supplementary policy followed in 2025. |
| Army Directive 2025-14 | Secretary of the Army | Expanded advanced-manufacturing implementation and was associated with DEVCOM Ground Vehicle Systems Center activity to qualify vendors and processes for ground-system sustainment. | No individual qualified part was named publicly in the retrieved evidence. | Issued 2025; implementation and vendor/process qualification in progress (dominonni2026additivemanufacturingas pages 1-3, dominonni2026additivemanufacturingas pages 7-9). |
| AMC advanced-manufactured-part qualification authority | Army Materiel Command | Authorized AMC to fully qualify advanced-manufactured parts as secondary supply sources rather than limit them to temporary repairs; reported targets were 60 parts in 60 days and 425 parts within 12 months. | Specific parts completing this route were not published in the retrieved evidence. | Authority reported from July 2025 onward (dominonni2026additivemanufacturingas pages 1-3, dominonni2026additivemanufacturingas pages 7-9, dominonni2026additivemanufacturingas pages 3-7). |
| TACOM AM-candidate screening and technical-data development | U.S. Army Tank-automotive and Armaments Command | Approximately 1,700 parts identified as advanced-manufacturing candidates, including more than 100 Abrams-specific components. A related Army effort reportedly assessed more than 40,000 ground-vehicle parts and developed over 600 CAD models. Candidate selection is not equivalent to qualification or approval. | Individual candidates and approval dispositions were not publicly listed; the M1 Abrams PBF impeller fan is a documented research part, but the evidence does not establish that it completed this route (stavropoulos2026additivemanufacturingin pages 7-9). | Ongoing; candidate totals reported in 2025–2026 sources (dominonni2026additivemanufacturingas pages 1-3, dominonni2026additivemanufacturingas pages 7-9, dominonni2026additivemanufacturingas pages 3-7, stavropoulos2026additivemanufacturingin pages 7-9). |
| DoD Additive Manufacturing Strategy | Joint Defense Manufacturing Council, Department of Defense | Five goals: integrate AM into DoD and the defense industrial base; align activities; advance agile use; expand proficiency; and secure the workflow. Calls for common standards, qualification/certification guides, secure digital workflows, configuration control, and incremental adoption beginning with lower-risk, noncritical applications. | Army tank-lens protective cap and Marine Corps sensor housing are cited as use examples, not demonstrated formal certifications under the strategy. | Published January 2021; department-wide implementation continues (council2021departmentofdefense pages 8-9, council2021departmentofdefense pages 4-6, council2021departmentofdefenseb pages 18-21, strieby2024operationalizingmetaladditived pages 63-66). |
| DoDI 5000.93, *Use of Additive Manufacturing in the DoD* | Office of the Secretary of Defense | Institutional policy framework for AM governance, risk management, technical authority, data, cybersecurity, and qualification across DoD. The instruction itself was not present in the retrieved evidence packet. | No specific land-defense part was publicly linked to final approval under DoDI 5000.93 in the retrieved evidence. | Published framework; exact issue date and change status should be checked against the current DoD Issuances copy. |
| JAMMEX | Department of Defense, joint/service participants | Joint Additive Manufacturing Model Exchange supporting controlled exchange of AM models and implementation metrics; a digital-data mechanism rather than an engineering approval authority. | No specific approved part or NSN was identified in the retrieved evidence. | Active DoD digital infrastructure referenced by the 2021 strategy (council2021departmentofdefense pages 8-9). |
| RAPTOR | Department of Defense/service-level users | Repository of Additive Parts for Tactical and Operational Readiness; intended to provide controlled access to part models and associated production information. Repository inclusion should not be assumed to equal unrestricted authorization for every material, machine, or operational use. | No named metal part or NSN was traceable to RAPTOR in the retrieved evidence. TACFAB doctrine separately anticipates a central repository of approved designs. | Active/referenced digital infrastructure (council2021departmentofdefense pages 8-9, strieby2024operationalizingmetaladditived pages 43-48). |
| UK Project TAMPA and ASTM defence-AM certification work | UK Ministry of Defence and ASTM International | Criticality-based approach intended to match qualification, inspection, and oversight to the consequence of part failure and support distributed defence production. | No specific Titan, Trojan, or other land-system part was shown to have completed certification under the guide. Babcock’s Titan/Trojan periscope components predate the reported guide and cannot be attributed to it from public evidence. | Guide reported as published in June 2026; framework-level route (dominonni2026additivemanufacturingas pages 1-3). |
| America Makes/ANSI Additive Manufacturing Standardization Roadmap | America Makes and ANSI Additive Manufacturing Standardization Collaborative | Maps standards and specifications to AM processes and lifecycle stages, identifies gaps, and supports development of common terminology, feedstock, process control, qualification, NDE, and testing practices. It is a standards roadmap, not a part-approval authority. | No specific Army ground-system part was shown in the retrieved evidence to have been approved solely through the roadmap. | Version 2.0 published 2017; supporting reference framework rather than an approval decision. |


*Table: Qualification, candidate-screening, digital-repository, and standards routes relevant to land-defense additive manufacturing. The table distinguishes documented approval authority from candidate identification, repository inclusion, and framework-level guidance.*

## 4. Part-by-Part Descriptions

### 4.1. M1 Abrams Powertrain Impeller Fan (PBF, U.S. Army Research Laboratory)

The U.S. Army Research Laboratory produced a powder-bed-fusion (PBF) impeller fan intended for the M1 Abrams powertrain. The component was designed for environments with erosive sand and dust, and increased surface hardness was a stated design objective expected to extend service life (stavropoulos2026additivemanufacturingin pages 7-9). The specific alloy, machine model, build parameters, dimensions, mass, heat treatment, and qualification test results have not been published in the unclassified literature. The Army assessed more than 40,000 ground-vehicle parts and developed over 600 CAD models for on-demand fabrication, with this fan being one of the documented higher-performance demonstrators (stavropoulos2026additivemanufacturingin pages 7-9). It also investigated AF-96 high-strength steel and qualified suppliers capable of producing parts in Inconel 718 and aluminum CP1 for vehicle sustainment, although these materials were not tied to a specific named vehicle part in the public record (stavropoulos2026additivemanufacturingin pages 7-9).

### 4.2. M113 On-Site Metal Replacement Parts (Multiple Allied Forces)

UK, Australian, and Norwegian forces manufactured on-site metal replacement parts for the M113 fully tracked armored personnel carrier as part of field-level maintenance demonstrations (stavropoulos2026additivemanufacturingin pages 7-9). The specific parts identified include a pulley, air-firing hatch retainer, rear-door interior handle, fuel valve handle, and fastener. These are documented as sustainment examples where AM was used to address obsolescence and field-repair needs. The AM process, machine, alloy, post-processing, and formal qualification or approval route for each individual part have not been published (stavropoulos2026additivemanufacturingin pages 7-9).

### 4.3. ORNL Steel Bumper for 1953 Willys Jeep (WAAM/DED)

Under a DOE/Army-funded program at Oak Ridge National Laboratory's Manufacturing Demonstration Facility, a steel front bumper was additively manufactured for a 1953 Willys Jeep using robotic TIG wire-arc directed energy deposition. The system comprised a Mitsubishi PA10-7C seven-DOF manipulator, a Miller Dynasty 350 TIG welder (rated at 350 A maximum, 250 A continuous at 100% duty cycle), and a CK Worldwide WP-5 wire feeder. The feedstock was ER70S-6 mild steel wire at 0.045-inch diameter. Mechanical testing of the steel showed ultimate tensile strength of approximately 80 ksi in x- and y-directions and 75 ksi in z, yield strength of approximately 65/65/60 ksi in x/y/z respectively, and highly anisotropic Charpy toughness (15–25 ft-lb in x, 100–250 ft-lb in y, 150–260 ft-lb in z). The bumper was printed, CNC-machined, and installed on the Jeep for display at the 2015 Defense Manufacturing Conference. No operational qualification was pursued (love2016developmentanddemonstration pages 9-14, love2016developmentanddemonstration pages 21-30, love2016developmentanddemonstration pages 34-39, love2016developmentanddemonstration pages 39-44, love2016developmentanddemonstration pages 44-49).

### 4.4. LVAD Door Molds and Roof Replacement (BAAM, ORNL)

Also under the ORNL program, Big Area Additive Manufacturing (BAAM) using a Cincinnati Incorporated gantry system (capable of 100 lb/h, 200 in/s peak velocity, 0.002-inch position accuracy) was employed to fabricate tooling and direct replacement parts for the Army's Low Velocity Airdrop Delivery (LVAD) vehicle. The outer door mold weighed approximately 680 lb using 20 wt% carbon-fiber-reinforced ABS at $4.50/lb, was printed ~0.100 in oversize and CNC-machined, at a total manufacturing cost of approximately $1,870 in roughly one day. The inner door mold weighed approximately 160 lb and cost approximately $2,670 with coating. A replacement roof section was printed at 180 lb of material in 3 hours, with total production time of 10 hours and cost of $2,060. While these parts are not metal, they demonstrate the Army's approach to reverse engineering and directly replacing legacy vehicle components using AM. The CF ABS parts were compared against conventional Kirksite alloy tooling (which would have weighed approximately 4,500 lb for the outer door mold), demonstrating significant weight and cost advantages (love2016developmentanddemonstration pages 14-21, love2016developmentanddemonstration pages 21-30).

### 4.5. 1953 Willys Jeep Full Body (BAAM, ORNL)

The same program produced a complete replacement body for the Willys Jeep in CF ABS using BAAM. The original body was removed, critical dimensions were measured with a laser tracker, a SolidWorks model was created, and the body was printed, assembled, coated, and finished in under one month. The vehicle was displayed at the 2015 DMC (love2016developmentanddemonstration pages 21-30).

### 4.6. Titan/Trojan Periscope System Components (Babcock/UK MoD)

Babcock International Group produced metal 3D-printed replacement components for the British Army's Titan and Trojan armored engineer vehicles. These components were part of the vehicles' periscope system, which provides operators with external visibility. The effort addressed technical and commercial obsolescence of parts that were no longer available from original manufacturers. The specific AM process, alloy, machine, post-treatment, and formal certification evidence have not been published in the unclassified literature (stankiewicz2023additivemanufacturingin pages 10-13, stankiewiczUnknownyearadditivemanufacturingin pages 10-13).

### 4.7. Australian Army Armored Vehicle Wheel-Bearing Covers (SPEE3D Cold Spray)

During a 12-month field trial, Australian Army soldiers fabricated wheel-bearing covers for armored vehicles using SPEE3D's supersonic cold-spray metal 3D-printing technology. SPEE3D's process accelerates metal powder to supersonic speeds using compressed gas and bonds it to a substrate through plastic deformation upon impact, without melting. The specific vehicle model, alloy, dimensional data, and quantitative test results were not published (patel2022metal3dprinting pages 1-2).

### 4.8. AGT-1500 Gas Turbine Component Repair (U.S. Army)

The U.S. Army has used additive manufacturing to repair components from the Honeywell AGT-1500 gas-turbine engine that powers the M1 Abrams. The specific component names, repair process, materials, facility (likely Anniston Army Depot), and qualification details have not been disclosed in the public academic literature (stankiewicz2023additivemanufacturingin pages 10-13).

### 4.9. Brake Fluid Reservoir for Light Tactical Vehicle (Czech/NATO Study)

A Czech/NATO-affiliated research team reverse-engineered and additively manufactured a brake fluid reservoir/tank for an unnamed light tactical multirole vehicle as a battle-damage-repair demonstrator. Several prototypes were printed using recycled PETG, Prusament PETG, Prusament PP11, and nylon reinforced with 15% carbon fiber. Build time was optimized from 22 to 13 hours through DfAM, reducing support material by 82%. Parts were installed in the engine bay and evaluated for fit, sealing, mechanical stability, heat, vibration, fluid interaction, and behavior during controlled driving tests. This was characterized as a temporary field-repair application, not a qualified serial spare (kravcov2026utilizationofadditive pages 12-15).

### 4.10. USMC ExMan Hybrid WAAM System

The U.S. Marine Corps has operated a hybrid wire-arc additive manufacturing system since 2018, including in deployed environments. The system consists of a 3D Hybrid Solutions wire-arc DED printing head integrated with a Tormach CNC machine, contained in the Expeditionary Manufacturing unit ("ExMan"). The system offers approximately 18 × 11 × 16.25 inches of build volume and up to 8 lb/h deposition rate using common welding wire. The DED head can be automatically interchanged with the CNC cutting spindle for in-process machining. No specific named vehicle part produced by the ExMan system was identified in the unclassified literature; the system has not been designated as a program of record (strieby2024operationalizingmetaladditived pages 48-53).

### 4.11. Xerox ElemX Aluminum Parts (USS Essex Demonstration)

As part of a Naval Postgraduate School cooperative research agreement with Xerox, the ElemX liquid-metal 3D printer was deployed aboard the USS Essex in an 8 × 8 × 20-foot ISO container during a large-scale joint exercise in July 2022. The printer uses a "drop-on-demand" process, melting aluminum 4008 wire in a heated crucible at over 800°C and depositing droplets via electromagnetic pulses. Parts were printed at NPS and aboard ship. No specific operational part name or qualification was published (strieby2024operationalizingmetaladditived pages 53-59).

### 4.12. Jointless Combat-Vehicle Hull (Rock Island Arsenal, Development)

The Jointless Hull Project at Rock Island Arsenal aims to investigate extremely large-scale metal AM for producing monolithic, one-piece combat-vehicle hulls, eliminating joints and welds from conventional fabrication. The target build volume is approximately 30 × 20 × 12 feet. This is an active R&D program with no completed or qualified hull established (stavropoulos2026additivemanufacturingin pages 7-9).

## 5. Policy and Institutional Framework

The DoD's approach to qualifying AM parts for land-defense applications proceeds through a layered governance structure:

**At the DoD level**, the 2021 Department of Defense Additive Manufacturing Strategy (published by the Joint Defense Manufacturing Council) establishes five goals: integrate AM across DoD, align activities, advance agile use, expand proficiency, and secure the digital workflow. It explicitly recommends starting with low-risk, non-critical applications (support equipment, vehicles, tooling, non-critical weapon-system parts) before expanding to metal structural parts (council2021departmentofdefense pages 8-9, council2021departmentofdefense pages 4-6, council2021departmentofdefenseb pages 18-21). Digital infrastructure includes JAMMEX (Joint Additive Manufacturing Model Exchange) for metrics and data exchange, and RAPTOR (Repository of Additive Parts for Tactical and Operational Readiness) for controlled access to part models (council2021departmentofdefense pages 8-9).

**At the Army level**, Army Directive 2019-29 directed commands to identify AM opportunities and establish governance. In 2025, Army Directive 2025-14 expanded implementation, and in July 2025, Army Materiel Command received authority to fully qualify advanced-manufactured parts as secondary supply sources—moving beyond temporary field repairs. TACOM identified approximately 1,700 AM-candidate parts (including 100+ Abrams components) from an assessment of over 40,000 ground-vehicle parts. Initial targets were 60 parts qualified in 60 days, then 425 parts within 12 months (dominonni2026additivemanufacturingas pages 1-3, dominonni2026additivemanufacturingas pages 7-9, dominonni2026additivemanufacturingas pages 3-7). DEVCOM GVSC issued a vendor-qualification RFI in support of this effort. The Army's backlog of approximately 34,000 delinquent backordered parts provides the operational urgency driving these programs (dominonni2026additivemanufacturingas pages 1-3).

**For the USMC**, Marine Corps Order 4700.4 defines the TACFAB (Tactical Fabrication) and XFAB (Expeditionary Fabrication Facility) as the organizational- and intermediate-level AM capabilities, respectively. The XFAB is an 8 × 8 × 20-foot expandable shelter with polymer printers and planned metal AM capability (expected FY2025). The Marine Corps deployed over 160 3D printers and added 200+ part designs to its information exchange portal (strieby2024operationalizingmetaladditived pages 43-48, strieby2024operationalizingmetaladditived pages 48-53, strieby2024operationalizingmetaladditived pages 63-66).

**Internationally**, in June 2026, ASTM International and the UK Ministry of Defence, under Project TAMPA, published the first criticality-based certification guide for additive parts in defense, matching qualification rigor to part-failure consequences (dominonni2026additivemanufacturingas pages 1-3). Babcock International produced metal periscope-system components for the British Army's Titan and Trojan vehicles to address obsolescence (stankiewicz2023additivemanufacturingin pages 10-13). Spanish and South Korean forces have reportedly used directed energy deposition to produce discontinued armored-vehicle parts, though specific details were not disclosed (dominonni2026additivemanufacturingas pages 3-7).

## 6. Mechanical Properties from ORNL Metal BAAM Testing

The most detailed published mechanical data for large-scale metal AM relevant to military vehicles comes from the ORNL program. For ER70S-6 steel wire-arc DED: UTS of ~80 ksi (x, y) and ~75 ksi (z); YS of ~65 ksi (x, y) and ~60 ksi (z); elongation varied from 4% to 30% depending on orientation and thermal history; Charpy impact toughness was highly anisotropic (15–25 ft-lb in x, 100–250 ft-lb in y, 150–260 ft-lb in z). For Al-5356 wire-arc DED: scatter in z-direction elongation (4–20%) was attributed to interlayer lack of fusion and porosity, while x- and y-directions showed more consistent elongation (22–28%). These data highlight the importance of build orientation and thermal management for structural military applications (love2016developmentanddemonstration pages 39-44, love2016developmentanddemonstration pages 44-49, love2016developmentanddemonstration pages 49-60).

## 7. Gaps and Limitations

Several categories of information requested remain unfilled from publicly available sources:

- **Specific part numbers, NSNs, and engineering-approval documentation** for the ~1,700 TACOM AM candidates and the "450 parts" effort are not in the unclassified academic literature.
- **Detailed qualification test data** (fatigue, ballistic, vibration, corrosion) for fielded land-defense AM parts are not published.
- **Rheinmetall, KNDS, and Bundeswehr** AM parts for specific vehicle programs were not found in the retrieved literature.
- **DLA-assigned NSNs** for additively manufactured parts were not identified.
- **MIL-STD, MIL-DTL, and ASTM F3xxx** test results for specific approved land-defense parts were not disclosed.
- **MAMLS (Maturation of Advanced Manufacturing for Low-Cost Sustainment)** project-specific part deliverables were not found in the public academic literature.

The SAE papers by Burton et al. (2024-01-3928, "Path to 450 Parts Qualified for Advanced Manufacturing") and Rodriguez et al. (2024-01-3924, "Program Overview: Extra-Large Metal AM System, Targeted Towards Army Ground Vehicle Systems") are known to contain directly relevant information but could not be retrieved due to access restrictions. Future searches of DTIC, Army.mil/DVIDS articles, and America Makes project reports with appropriate distribution access would likely yield significantly more part-level detail.

References

1. (dominonni2026additivemanufacturingas pages 1-3): Paulo Dominonni. Additive manufacturing as an architecture of sustainment sovereignty why 3d-printed parts, not inventory, determine fleet availability, and what it means for brazil's defense industrial base. Unknown journal, Jan 2026. URL: https://doi.org/10.2139/ssrn.7592739, doi:10.2139/ssrn.7592739.

2. (dominonni2026additivemanufacturingas pages 7-9): Paulo Dominonni. Additive manufacturing as an architecture of sustainment sovereignty why 3d-printed parts, not inventory, determine fleet availability, and what it means for brazil's defense industrial base. Unknown journal, Jan 2026. URL: https://doi.org/10.2139/ssrn.7592739, doi:10.2139/ssrn.7592739.

3. (dominonni2026additivemanufacturingas pages 3-7): Paulo Dominonni. Additive manufacturing as an architecture of sustainment sovereignty why 3d-printed parts, not inventory, determine fleet availability, and what it means for brazil's defense industrial base. Unknown journal, Jan 2026. URL: https://doi.org/10.2139/ssrn.7592739, doi:10.2139/ssrn.7592739.

4. (stavropoulos2026additivemanufacturingin pages 7-9): Panagiotis G. Stavropoulos, H. Bikas, and Fotis Stamatopoulos. Additive manufacturing in defense: applications and implementation framework for smaller nations. Journal of Manufacturing and Materials Processing, 10:428, Oct 2026. URL: https://doi.org/10.3390/jmmp10100428, doi:10.3390/jmmp10100428. This article has 0 citations.

5. (love2016developmentanddemonstration pages 9-14): Lonnie Love, Andrzej Nycz, Mark Noakes, Brian Post, Alex Roschli, and Sudarsanam Babu. Development and Demonstration of Large-Scale Metal Additive Manufacturing for Military Vehicle Applications (Final Report). Office of Scientific and Technical Information (OSTI), Dec 2016. URL: https://doi.org/10.2172/1569396, doi:10.2172/1569396.

6. (love2016developmentanddemonstration pages 21-30): Lonnie Love, Andrzej Nycz, Mark Noakes, Brian Post, Alex Roschli, and Sudarsanam Babu. Development and Demonstration of Large-Scale Metal Additive Manufacturing for Military Vehicle Applications (Final Report). Office of Scientific and Technical Information (OSTI), Dec 2016. URL: https://doi.org/10.2172/1569396, doi:10.2172/1569396.

7. (love2016developmentanddemonstration pages 34-39): Lonnie Love, Andrzej Nycz, Mark Noakes, Brian Post, Alex Roschli, and Sudarsanam Babu. Development and Demonstration of Large-Scale Metal Additive Manufacturing for Military Vehicle Applications (Final Report). Office of Scientific and Technical Information (OSTI), Dec 2016. URL: https://doi.org/10.2172/1569396, doi:10.2172/1569396.

8. (love2016developmentanddemonstration pages 14-21): Lonnie Love, Andrzej Nycz, Mark Noakes, Brian Post, Alex Roschli, and Sudarsanam Babu. Development and Demonstration of Large-Scale Metal Additive Manufacturing for Military Vehicle Applications (Final Report). Office of Scientific and Technical Information (OSTI), Dec 2016. URL: https://doi.org/10.2172/1569396, doi:10.2172/1569396.

9. (stankiewicz2023additivemanufacturingin pages 10-13): Grzegorz Stankiewicz, Robert Kocur, and Kazimierz Kowalski. Additive manufacturing in military using. Systemy Logistyczne Wojsk, 58:127-146, Sep 2023. URL: https://doi.org/10.37055/slw/175936, doi:10.37055/slw/175936. This article has 8 citations.

10. (stankiewiczUnknownyearadditivemanufacturingin pages 10-13): G Stankiewicz, K Kowalski, and R Kocur. Additive manufacturing in military using produkcja przyrostowa w zastosowaniach wojskowych. Unknown journal, Unknown year.

11. (patel2022metal3dprinting pages 1-2): Prachi Patel. Metal 3d printing is showing its mettle. ACS Central Science, 8:1231-1234, Sep 2022. URL: https://doi.org/10.1021/acscentsci.2c01030, doi:10.1021/acscentsci.2c01030. This article has 1 citations and is from a highest quality peer-reviewed journal.

12. (kravcov2026utilizationofadditive pages 12-15): Alexander Ilkstrom-Kravcov, S. Rautio, M. Vlkovský, M. H. Rodriguez, F. Khoshnaw, and T. Slajs. Utilization of additive manufacturing for rapid repair in military applications. Advances in Military Technology, pages 325-344, Jun 2026. URL: https://doi.org/10.3849/aimt.02032, doi:10.3849/aimt.02032. This article has 1 citations.

13. (council2021departmentofdefense pages 4-6): JDM Council. Department of defense additive manufacturing strategy. Unknown journal, 2021.

14. (strieby2024operationalizingmetaladditived pages 48-53): S Strieby. Operationalizing metal additive manufacturing for expeditionary employment by the united states marine corps. Unknown journal, 2024.

15. (strieby2024operationalizingmetaladditived pages 53-59): S Strieby. Operationalizing metal additive manufacturing for expeditionary employment by the united states marine corps. Unknown journal, 2024.

16. (council2021departmentofdefense pages 8-9): JDM Council. Department of defense additive manufacturing strategy. Unknown journal, 2021.

17. (council2021departmentofdefenseb pages 18-21): JDM Council. Department of defense additive manufacturing strategy. Unknown journal, 2021.

18. (strieby2024operationalizingmetaladditived pages 63-66): S Strieby. Operationalizing metal additive manufacturing for expeditionary employment by the united states marine corps. Unknown journal, 2024.

19. (strieby2024operationalizingmetaladditived pages 43-48): S Strieby. Operationalizing metal additive manufacturing for expeditionary employment by the united states marine corps. Unknown journal, 2024.

20. (love2016developmentanddemonstration pages 39-44): Lonnie Love, Andrzej Nycz, Mark Noakes, Brian Post, Alex Roschli, and Sudarsanam Babu. Development and Demonstration of Large-Scale Metal Additive Manufacturing for Military Vehicle Applications (Final Report). Office of Scientific and Technical Information (OSTI), Dec 2016. URL: https://doi.org/10.2172/1569396, doi:10.2172/1569396.

21. (love2016developmentanddemonstration pages 44-49): Lonnie Love, Andrzej Nycz, Mark Noakes, Brian Post, Alex Roschli, and Sudarsanam Babu. Development and Demonstration of Large-Scale Metal Additive Manufacturing for Military Vehicle Applications (Final Report). Office of Scientific and Technical Information (OSTI), Dec 2016. URL: https://doi.org/10.2172/1569396, doi:10.2172/1569396.

22. (love2016developmentanddemonstration pages 49-60): Lonnie Love, Andrzej Nycz, Mark Noakes, Brian Post, Alex Roschli, and Sudarsanam Babu. Development and Demonstration of Large-Scale Metal Additive Manufacturing for Military Vehicle Applications (Final Report). Office of Scientific and Technical Information (OSTI), Dec 2016. URL: https://doi.org/10.2172/1569396, doi:10.2172/1569396.
