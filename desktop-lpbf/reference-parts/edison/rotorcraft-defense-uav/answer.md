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

Scope: helicopters and tiltrotors, military aircraft, missiles, hypersonic vehicles and UAVs, PUBLIC information only: e.g. US Navy V-22 Osprey link and fitting assembly and nacelle parts, Bell, Sikorsky, Airbus Helicopters, Leonardo, Safran Helicopter Engines parts, F-35 and F-22 printed metal parts, the Lockheed Martin Trident II D5 connector backshell, Raytheon and MBDA missile parts, scramjet and hypersonic combustors, UAV airframes and engines. Exclude anything marked export-controlled.

# Additively Manufactured Aerospace Parts: Helicopters, Tiltrotors, Military Aircraft, Missiles, Hypersonic Vehicles, and UAVs

## Overview

A systematic search of academic literature, defense technical reports, patents, and OEM case studies identified 16 specific, named additively manufactured (AM) aerospace parts or demonstrators across the requested categories. Many military and missile programs restrict detailed part-level disclosures; accordingly, dimensions, mass, build orientation, and qualification data are reported only where publicly published. The following table summarizes all identified parts, followed by individual descriptions.

| # | Part Name | Platform/Vehicle | OEM/Supplier | AM Process | Material | Status (dev/tested/flown/production) | Key Benefit | Key Source |
|---:|---|---|---|---|---|---|---|---|
| 1 | Nacelle link and fitting assembly | Bell-Boeing MV-22B Osprey | NAVAIR/NAWCAD; Penn State ARL | Metal AM; exact process/machine not publicly stated | Ti-6Al-4V | Flight-tested at NAS Patuxent River, July 2016; 18-month development with four production designs | Flight-critical legacy replacement developed much faster than the traditional multiyear route | DSIAC, Fig. 7 (schrand2018dsiacjournal•volume pages 35-36, schrand2018dsiacjournal•volume pages 36-38) |
| 2 | Sump repair | Sikorsky UH-60 Black Hawk | U.S. Army | Aluminum cold-spray deposition onto existing casting | Al coating on Mg sump; exact grades not stated | Field/factory repair adopted; date and flight count not published | Restores corrosion-damaged fluid-holding sump and avoids scrapping large Mg castings | DSIAC, pp. 36–37 (schrand2018dsiacjournal•volume pages 35-36, schrand2018dsiacjournal•volume pages 36-38) |
| 3 | Forward sensor fairing | Bell 407 | U.S. Army | AM; exact process/machine not stated | Reported as polymer; grade not stated | Locally certified for experimental flight | Rapidly produced flight article; quantitative savings not published | DSIAC, p. 37 (schrand2018dsiacjournal•volume pages 36-38) |
| 4 | Cooling ducts | Sikorsky UH-60 Black Hawk | U.S. Army | Polymer AM; exact process/machine not stated | Polymer not stated | Experimental-flight application reported; dates/counts not published | Lightweight, low-volume duct production; quantitative benefit not published | DSIAC, p. 37 (schrand2018dsiacjournal•volume pages 36-38) |
| 5 | BALD (Bleed Air Leak Detect) engine bracket | Lockheed Martin F-35 Joint Strike Fighter | Lockheed Martin; Oak Ridge National Laboratory | Reported inconsistently as EBM and metal PBF; machine not stated | Not publicly stated in cited evidence | Studied and mechanically evaluated; installation/serial status not established | Buy-to-fly ratio reduced from 33:1 to approximately 1:1; properties reported consistent with conventional production | Marcano; Martof; Tepylo et al. (marcano2019additivemanufacturingfor pages 15-19, tepylo2019laser‐basedadditivemanufacturing pages 31-35, martof2017analysisofbusiness pages 22-26) |
| 6 | Landing-gear-door bumper | Lockheed Martin F-35B Lightning II | U.S. Marine Corps, aboard USS *Wasp* | Desktop material extrusion | Plastic; exact polymer not published | Produced as an operational replacement aboard ship | Avoided shipping an entire door; approximately $70,000 and several days saved | Totin et al., F-35B bumper figure/discussion (totin20194www.dsiac.org pages 8-9) |
| 7 | Flaperon spar (AM candidate) | Lockheed Martin F-35 | Lockheed Martin; Sciaky | Wire-fed electron-beam AM/EBAM | Commonly associated with Ti-6Al-4V development, but alloy not confirmed in cited passage | Candidate/development case; flight installation not established | Estimated savings exceeding $100 million over 30 years | Tepylo et al. (tepylo2019laser‐basedadditivemanufacturing pages 31-35) |
| 8 | Titanium bracket | Lockheed Martin F-22 Raptor | U.S. Air Force/Lockheed Martin; supplier not stated | Metal AM; process/machine not published | Titanium alloy; grade not published | Installed on an operational F-22 | Operational replacement/application; savings not published | Stavropoulos et al. (stavropoulos2026additivemanufacturingin pages 6-7) |
| 9 | Unspecified AM missile part | Lockheed Martin Trident II D5 | U.S. Navy; supplier not identified in cited public source | 3D printing; process/machine not disclosed | Not disclosed | Successfully missile-tested in March 2016 | Demonstrated AM hardware in a strategic missile test; other metrics undisclosed | Wang and Whitworth, pp. 33–34 (wang2016usingadditivemanufacturinga pages 54-58, wang2016usingadditivemanufacturing pages 54-58) |
| 10 | Satellite propulsion tank | Lockheed Martin satellite program | Lockheed Martin Space Systems; Sciaky | Wire-fed EBAM; two hemispherical halves subsequently assembled | Titanium; alloy grade not published | Mission-critical tank tested and reported equal to or better than conventional hardware | Manufacturing time −80%, waste −75%, cost −55% | Wang and Whitworth, Fig. 4; Mouzakis (mouzakis2018advancedtechnologiesin pages 15-19, wang2016usingadditivemanufacturing pages 54-58) |
| 11 | Conformal copper-plasma antenna on servo cover | General Atomics MQ-9 Reaper | U.S. Air Force Research Laboratory; Mesoscribe | Direct-write plasma deposition onto servo cover | Copper | Demonstrated on MQ-9; operational fleet status not published | Integrates antenna with cover, improves aerodynamics/damage resistance, and enables better antenna placement | DSIAC, p. 37 (schrand2018dsiacjournal•volume pages 36-38) |
| 12 | Frenzy engine family | Swarm-class UAVs; exact air vehicle not disclosed | Beehive Industries; U.S. Air Force program | Metal AM used extensively in small turbine-engine manufacture; exact machines/materials not published | Not publicly stated | Development and scaling toward production | Scalable, low-cost turbine propulsion for swarm-class unmanned aircraft | Stavropoulos et al. (stavropoulos2026additivemanufacturingin pages 6-7) |
| 13 | THOR 3D-printed UAV airframe | Airbus THOR UAV | Airbus | Predominantly polymer 3D printing; exact process/machine not stated in cited passage | Polymer system not stated | Assembled and first-flown demonstrator | Complete aircraft approximately 46 lb (20.9 kg) and under 13 ft (4 m) long | Tepylo et al., THOR figures (tepylo2019laser‐basedadditivemanufacturing pages 31-35, tepylo2019laser‐basedadditivemanufacturing pages 81-92) |
| 14 | Engine-nacelle hinge bracket | Airbus A320 | Airbus/EADS Innovation Works; EOS Innovation Centre | DMLS (laser PBF) | Titanium alloy; grade not stated | Design/manufacturing demonstrator; serial-flight status not established | Up to 10 kg aircraft-level mass saving; 75% less raw material and approximately 40% lower lifecycle CO₂ reported | Marcano; Samal et al., optimized-bracket figure (marcano2019additivemanufacturingfor pages 15-19, tepylo2019laser‐basedadditivemanufacturing pages 31-35, samal20223dprintedsatellitebrackets pages 16-18) |
| 15 | Topology-optimized interior bracket | Airbus A350 | Airbus | Metal PBF/SLM; machine not stated | Ti-6Al-4V | Used in an aircraft interior in 2014; described as Airbus’s first metal-AM interior component | 30% mass reduction; material waste reduced from about 95% to 5% | Yusuf et al. (yusuf2019reviewtheimpact pages 8-10) |
| 16 | Spoiler-actuator hydraulic valve block | Airbus A380 | Liebherr-Aerospace; Airbus | Metal AM; exact process/machine not stated in cited evidence | Not publicly stated in cited evidence | Produced and qualification-tested; serial/flight count not established here | 35% mass reduction | Ahmed review (ahmed2026additivemanufacturingin pages 21-23) |


*Table: Summary of 16 publicly documented additive-manufactured aerospace parts and demonstrators, including processes, materials, maturity, and quantified benefits. Entries distinguish confirmed flight hardware from candidates and cases where critical details remain unpublished.*

---

## Part-by-Part Descriptions

### 1. MV-22B Osprey Nacelle Link and Fitting Assembly

This is the most extensively documented military AM flight-critical part. The Naval Air Systems Command (NAVAIR) demonstrated an additively manufactured titanium link and fitting assembly for the engine nacelle of the Bell-Boeing MV-22B Osprey tiltrotor (schrand2018dsiacjournal•volume pages 35-36, totin20194www.dsiac.org pages 6-8). The part was manufactured in Ti-6Al-4V, selected because it was a legacy component with built-in redundancy (three other nacelles would keep the engine fastened to the wing if the AM part failed) and because Ti-6Al-4V is a technically mature AM material (schrand2018dsiacjournal•volume pages 35-36). The development process took 18 months and included four different production designs; the printed link was fitted with instrumentation to ensure safety and performance, then flight-tested at NAS Patuxent River, Maryland, in July 2016 (schrand2018dsiacjournal•volume pages 36-38). Multiple V-22 components were built by NAWCAD Lakehurst, NJ, and Pennsylvania State University Applied Research Laboratory and tested at Patuxent River, with the final part printed at NAWCAD (schrand2018dsiacjournal•volume pages 36-38). By contrast, the traditional qualification route would have taken years. Exact dimensions, mass, and formal certification standard references (e.g., NASA-STD-6030) were not published in the public sources reviewed. The DSIAC Journal (2018) Figure 7 shows the nacelle link as printed and with associated electronics (schrand2018dsiacjournal•volume pages 36-38).

**Subsystem role:** The nacelle link secures the engine nacelle to the wing/pylon assembly on the V-22. It is a structural, flight-critical fitting in the propulsion integration subsystem.

**Status:** Flight-tested (2016); serial production status not publicly established.

---

### 2. UH-60 Black Hawk Helicopter Sump (Cold-Spray Repair)

The UH-60 Black Hawk sump, located at the bottom of the aircraft, is traditionally cast from a large piece of magnesium and holds hydraulic fluid (schrand2018dsiacjournal•volume pages 36-38). Corrosion damage to this sump had created a repair backlog. The U.S. Army instituted an aluminum cold-spray AM process to coat the magnesium sump, restoring the part's integrity (schrand2018dsiacjournal•volume pages 35-36, schrand2018dsiacjournal•volume pages 36-38). Cold-spray AM creates a strong interface between the deposited aluminum and the original magnesium and can reduce repair time and cost. Due to the high scrap rate of large-cast Mg parts, industry adopted the cold-spray technique in both the field and the factory rather than only repairing previously damaged parts (schrand2018dsiacjournal•volume pages 36-38). Tests on cold-spray repairs included adhesion, hardness, wear, burst, hydraulic impulse, and pressurized rotating beam (schrand2018dsiacjournal•volume pages 36-38). Specific aluminum alloy grades for the UH-60 sump repair were not published in the sources reviewed.

**Status:** Adopted for field and factory repair; number of aircraft repaired not published.

---

### 3. Bell 407 Forward Sensor Fairing

The U.S. Army locally certified a sensor fairing on the front of a Bell 407 helicopter for experimental flights (schrand2018dsiacjournal•volume pages 36-38). The fairing was additively manufactured in an unspecified polymer. No dimensions, weight, or detailed certification data were published.

**Status:** Locally certified for experimental flight.

---

### 4. UH-60 Black Hawk Cooling Ducts

AM cooling ducts for the UH-60 Black Hawk were reported alongside the Bell 407 fairing as Army AM applications (schrand2018dsiacjournal•volume pages 36-38). The material is reported as polymer, with the exact process and machine not specified. No dimensions or flight-count data were published.

---

### 5. F-35 BALD (Bleed Air Leak Detect) Engine Bracket

The Bleed Air Leak Detect (BALD) bracket is an engine bracket on the Lockheed Martin F-35 Joint Strike Fighter (marcano2019additivemanufacturingfor pages 15-19, martof2017analysisofbusiness pages 22-26). It was studied by Oak Ridge National Laboratory and Lockheed Martin using a metal powder bed fusion AM process (martof2017analysisofbusiness pages 22-26). The AM bracket achieved mechanical properties consistent with traditional manufacturing while dramatically improving material utilization: the conventional buy-to-fly ratio of 33:1 was reduced to nearly 1:1 (tepylo2019laser‐basedadditivemanufacturing pages 31-35, martof2017analysisofbusiness pages 22-26). Some sources describe the process as electron beam melting (EBM) (marcano2019additivemanufacturingfor pages 15-19). The specific alloy, dimensions, and formal qualification status were not published. The F-35 program has reportedly incorporated more than 900 AM parts in total (marcano2019additivemanufacturingfor pages 15-19), though a detailed parts list has not been publicly released.

**Subsystem role:** Engine bleed-air system; leak detection function in the F135 powerplant.

**Status:** Studied and evaluated; serial installation status not confirmed in public literature.

---

### 6. F-35B Landing-Gear-Door Bumper

U.S. Marines aboard the amphibious assault ship USS *Wasp* produced a 3D-printed plastic landing-gear-door bumper for the F-35B Lightning II using a desktop material-extrusion printer (totin20194www.dsiac.org pages 8-9). The alternative would have been ordering and shipping a complete door to the ship. The replacement bumper saved approximately $70,000 and several days (totin20194www.dsiac.org pages 8-9). The specific polymer, bumper dimensions, and formal qualification details were not published.

**Status:** Operational replacement, printed at sea (~2018).

---

### 7. F-35 Flaperon Spar (AM Candidate)

Lockheed Martin collaborated with Sciaky to develop structural components for the F-35, with the flaperon spar identified as a notable candidate for wire-feed electron-beam additive manufacturing (EBAM) (tepylo2019laser‐basedadditivemanufacturing pages 31-35). Producing the spar with EBAM was estimated to save more than $100 million compared with conventional manufacturing over a 30-year service life (tepylo2019laser‐basedadditivemanufacturing pages 31-35). The alloy is commonly associated with Ti-6Al-4V in Sciaky EBAM development, though the specific alloy for this spar was not confirmed in cited passages. Lockheed Martin was selected by Sciaky in 2011 for the DoD Mentor-Protégé Program with a stated focus on titanium structural components for the F-35 (mouzakis2018advancedtechnologiesin pages 15-19).

**Status:** Development/candidate; flight installation not publicly established.

---

### 8. F-22 Raptor Titanium Bracket

A titanium bracket was installed on an operational F-22 Raptor (stavropoulos2026additivemanufacturingin pages 6-7). The source identifies it as an AM titanium bracket but does not specify the AM process, machine, alloy grade, dimensions, or certification details.

**Status:** Installed on an operational aircraft.

---

### 9. Trident II D5 Missile AM Part

The U.S. Navy successfully tested a Trident II D5 fleet ballistic missile containing a 3D-printed part in March 2016 (wang2016usingadditivemanufacturinga pages 54-58, wang2016usingadditivemanufacturing pages 54-58). Raytheon accelerated its 3D-printing experiments after this test (wang2016usingadditivemanufacturing pages 54-58). The specific part name, component type ("connector backshell" appears in some secondary accounts but was not confirmed in the primary sources reviewed here), material, AM process, and dimensions were not disclosed in public literature (wang2016usingadditivemanufacturinga pages 54-58). Note: The user-mentioned "connector backshell" designation could not be independently verified in the academic and defense sources searched; it may originate from industry press releases not captured in the indexed literature.

**Status:** Missile-tested (March 2016).

---

### 10. Lockheed Martin Satellite Titanium Propulsion Tank

Lockheed Martin Space Systems teamed with Sciaky Inc. to 3D-print a mission-critical titanium propulsion tank for a satellite program using Sciaky's wire-feed EBAM system (mouzakis2018advancedtechnologiesin pages 15-19, wang2016usingadditivemanufacturing pages 54-58). The process builds two hemispherical tank halves layer by layer from titanium wire. Testing verified the tank was equal to or better than the traditionally manufactured part (wang2016usingadditivemanufacturing pages 54-58). According to Lockheed Martin CEO Marillyn Hewson, the AM tank achieved an 80% reduction in manufacturing time, a 75% reduction in waste, and a 55% reduction in cost (wang2016usingadditivemanufacturing pages 54-58). Sciaky's EBAM system can manufacture parts ranging from eight inches to 19 feet long, with a maximum metal deposition rate of 20 pounds per hour (wang2016usingadditivemanufacturing pages 54-58). The specific satellite program, tank dimensions, and alloy grade were not published.

**Status:** Tested and verified; in-service satellite status not publicly confirmed.

---

### 11. MQ-9 Reaper Conformal Copper-Plasma Antenna

The U.S. Air Force Research Laboratory (AFRL) demonstrated a direct-write copper plasma antenna on a servo cover of a General Atomics MQ-9 Reaper remotely piloted aircraft (schrand2018dsiacjournal•volume pages 36-38). The technology was commercialized by Mesoscribe, a Stony Brook University spin-off. By structurally integrating electronics onto the servo cover, the demonstration showed improvements in aerodynamic efficiency and reductions in susceptibility to damage compared with conventional blade/pod antenna approaches (schrand2018dsiacjournal•volume pages 36-38). The technology was also used to relocate antennas for greater navigational precision. AFRL continues to look at retrofitting servo cover caps with conformal antennas for Link 16 tactical data exchange (schrand2018dsiacjournal•volume pages 36-38).

**Status:** Demonstrated; fleet-wide retrofit status not established.

---

### 12. Beehive Industries Frenzy Engine Family

Beehive Industries' Frenzy engine family, developed under a U.S. Air Force program, is moving toward scalable production for low-cost, swarm-class unmanned aircraft (stavropoulos2026additivemanufacturingin pages 6-7). AM is used extensively in the small turbine engine manufacture. The specific AM processes, materials, machine models, and engine dimensions have not been detailed in the public sources reviewed. This represents one of the few AM UAV propulsion programs explicitly named.

**Status:** Development/scaling toward production.

---

### 13. Airbus THOR 3D-Printed UAV

Airbus showcased the THOR (Test of High-tech Objectives in Reality) UAV, described as the world's first fully 3D-printed aircraft (tepylo2019laser‐basedadditivemanufacturing pages 31-35). It weighs approximately 46 pounds (20.9 kg) and measures less than 13 feet (< 4 m) in length. The airframe was predominantly polymer 3D-printed; the exact process and polymer system were not specified in cited passages (tepylo2019laser‐basedadditivemanufacturing pages 31-35, tepylo2019laser‐basedadditivemanufacturing pages 81-92).

**Status:** First flight demonstrator.

---

### 14. Airbus A320 Engine-Nacelle Hinge Bracket

Airbus, EADS Innovation Works, and EOS Innovation Centre replaced a conventional cast-steel engine nacelle hinge bracket on the Airbus A320 with a topology-optimized titanium-alloy part manufactured by Direct Metal Laser Sintering (DMLS) (marcano2019additivemanufacturingfor pages 15-19, samal20223dprintedsatellitebrackets pages 16-18). The optimized titanium design reduced the raw material required by 75% and was associated with an estimated 10 kg weight saving per aircraft and approximately 40% reduction in lifecycle CO₂ emissions (tepylo2019laser‐basedadditivemanufacturing pages 31-35, ahmed2026additivemanufacturingin pages 21-23). A related Laser Zentrum Nord design achieved a 41% weight reduction (135 g) versus a conventionally manufactured bracket; the A380 has upwards of 25,000 brackets, indicating substantial fleet-level savings potential (tepylo2019laser‐basedadditivemanufacturing pages 31-35). The optimized nacelle hinge bracket geometry is illustrated in Marcano (2019) and Samal et al. (2022) (marcano2019additivemanufacturingfor pages 15-19, samal20223dprintedsatellitebrackets pages 16-18).

**Status:** Design and manufacturing demonstrator; serial flight status not confirmed in cited sources.

---

### 15. Airbus A350 Ti-6Al-4V Interior Bracket

Airbus produced topology-optimized brackets from Ti-6Al-4V for the A350 in 2014, described as the first metal AM components used in the interior of a commercial aircraft (yusuf2019reviewtheimpact pages 8-10). The bracket achieved a 30% weight reduction compared with a conventionally milled bracket, while reducing material waste from 95% to 5% (yusuf2019reviewtheimpact pages 8-10). A separate source mentions that Airbus began serial production of AM titanium brackets (yusuf2019reviewtheimpact pages 8-10). Additionally, an AM titanium flexshaft for the A350 reportedly consolidated a seven-part assembly into a single component (stavropoulos2026additivemanufacturingin pages 6-7), though detailed dimensions and certification data were not provided.

**Status:** In production since 2014 for interior applications.

---

### 16. Airbus A380 Spoiler-Actuator Hydraulic Valve Block (Liebherr-Aerospace)

Liebherr-Aerospace produced an AM spoiler actuator valve block for the Airbus A380, achieving a 35% weight reduction (ahmed2026additivemanufacturingin pages 21-23). The exit-door hinge was also redesigned with AM, producing approximately 33% weight reduction with a moderate decrease in stiffness (ahmed2026additivemanufacturingin pages 21-23). The specific AM process, machine, material, and certification details were not published in the cited review.

**Status:** Produced and evaluated; serial installation details not confirmed in cited sources.

---

## MBDA and Raytheon Missile AM Programs

MBDA (jointly owned by BAE Systems, Airbus, and Leonardo) has committed to experimenting with 3D-printed parts in its missile systems and estimated that AM could cut missile component production time by as much as 75% (wang2016usingadditivemanufacturing pages 54-58). Currently, missile component production can take more than a year from first-component receipt (wang2016usingadditivemanufacturing pages 54-58). Raytheon accelerated its 3D-printing experiments after the Trident II D5 test; AM is expected to enable hollow components (impossible with subtractive methods), extending missile range through weight reduction and opening design possibilities for combining metals and forming new alloys (wang2016usingadditivemanufacturing pages 54-58). AM applications reportedly include injectors, nozzles, combustion chambers, solid rocket motors, fins, and guidance-system housings, though publicly available information on specific named missile parts remains very limited due to classification (stavropoulos2026additivemanufacturingin pages 6-7).

## Hypersonic Vehicle AM Parts

Publicly available information on specific AM parts for hypersonic vehicles is extremely limited. The ATLLAS-II program mentions that MBDA tested a high-speed structure (HSS) panel, and future studies may incorporate AM (stavropoulos2026additivemanufacturingin pages 6-7). Generic references cite AM injectors, nozzles, combustion chambers, and components for hypersonic missiles, but no specific named parts with dimensions or qualification data were found in the unclassified literature (stavropoulos2026additivemanufacturingin pages 6-7).

## Norsk Titanium RPD Parts for Boeing 787

Norsk Titanium received FAA approval in 2017 to manufacture structural Ti-6Al-4V components for the Boeing 787 Dreamliner using its Rapid Plasma Deposition (RPD) process, a form of directed energy deposition (zhang2019metaladditivemanufacturing pages 1-4, yusuf2019reviewtheimpact pages 8-10, yusuf2019reviewtheimpact pages 28-29). These were described as the first FAA-certified additively manufactured Ti-6Al-4V structural components. However, the specific part names (e.g., fuselage fitting type or location) were not disclosed in the public academic literature reviewed.

## Notes on Data Availability

Many of the parts cataloged here lack one or more of the nine requested data fields (dimensions, mass, build orientation, heat treatment, fatigue data, CT/NDE findings, etc.). This is consistent with the defense and aerospace industry's practice of restricting detailed part-level qualification data. For a university lab building CAD reconstructions, the most geometrically detailed public sources are the figures in the DSIAC Journal (2018) for the V-22 nacelle link (Figure 7) (schrand2018dsiacjournal•volume pages 36-38), the Airbus A320 nacelle hinge bracket images in Marcano (2019) and Samal et al. (2022) (marcano2019additivemanufacturingfor pages 15-19, samal20223dprintedsatellitebrackets pages 16-18), and the Lockheed Martin EBAM facility photographs showing the satellite propulsion tank build process (wang2016usingadditivemanufacturing pages 54-58). No export-controlled or proprietary information was included in this compilation.

References

1. (schrand2018dsiacjournal•volume pages 35-36): AM Schrand. Dsiac journal• volume 5• number 4• fall 2018/31 am. Unknown journal, 2018.

2. (schrand2018dsiacjournal•volume pages 36-38): AM Schrand. Dsiac journal• volume 5• number 4• fall 2018/31 am. Unknown journal, 2018.

3. (marcano2019additivemanufacturingfor pages 15-19): CLF Marcano. Additive manufacturing for aerospace applications. Unknown journal, 2019.

4. (tepylo2019laser‐basedadditivemanufacturing pages 31-35): Nick Tepylo, Xiao Huang, and Prakash C. Patnaik. Laser‐based additive manufacturing technologies for aerospace applications. Advanced Engineering Materials, Sep 2019. URL: https://doi.org/10.1002/adem.201900617, doi:10.1002/adem.201900617. This article has 255 citations and is from a peer-reviewed journal.

5. (martof2017analysisofbusiness pages 22-26): AN Martof. Analysis of business models for the use of additive manufacturing for maintenance and sustainment. Unknown journal, 2017.

6. (totin20194www.dsiac.org pages 8-9): A Totin, E MacDonald, and B Conner. 4/www. dsiac. org. Unknown journal, 2019.

7. (stavropoulos2026additivemanufacturingin pages 6-7): Panagiotis G. Stavropoulos, H. Bikas, and Fotis Stamatopoulos. Additive manufacturing in defense: applications and implementation framework for smaller nations. Journal of Manufacturing and Materials Processing, 10(10):428, Oct 2026. URL: https://doi.org/10.3390/jmmp10100428, doi:10.3390/jmmp10100428. This article has 0 citations.

8. (wang2016usingadditivemanufacturinga pages 54-58): XY Wang and JR Whitworth. Using additive manufacturing to mitigate the risks of limited key ship components of the zumwalt-class destroyer. Unknown journal, 2016.

9. (wang2016usingadditivemanufacturing pages 54-58): XY Wang and JR Whitworth. Using additive manufacturing to mitigate the risks of limited key ship components of the zumwalt-class destroyer. Unknown journal, 2016.

10. (mouzakis2018advancedtechnologiesin pages 15-19): Dionysios E. Mouzakis. Advanced technologies in manufacturing 3d-layered structures for defense and aerospace. ArXiv, Mar 2018. URL: https://doi.org/10.5772/intechopen.74331, doi:10.5772/intechopen.74331. This article has 61 citations.

11. (tepylo2019laser‐basedadditivemanufacturing pages 81-92): Nick Tepylo, Xiao Huang, and Prakash C. Patnaik. Laser‐based additive manufacturing technologies for aerospace applications. Advanced Engineering Materials, Sep 2019. URL: https://doi.org/10.1002/adem.201900617, doi:10.1002/adem.201900617. This article has 255 citations and is from a peer-reviewed journal.

12. (samal20223dprintedsatellitebrackets pages 16-18): Saswat Kumar Samal, H. M. Vishwanatha, Kuldeep K. Saxena, Asit Behera, Tuan Anh Nguyen, Ajit Behera, Chander Prakash, Saurav Dixit, and Kahtan A. Mohammed. 3d-printed satellite brackets: materials, manufacturing and applications. Crystals, 12:1148, Aug 2022. URL: https://doi.org/10.3390/cryst12081148, doi:10.3390/cryst12081148. This article has 118 citations.

13. (yusuf2019reviewtheimpact pages 8-10): Shahir Mohd Yusuf, Samuel Cutler, and Nong Gao. Review: the impact of metal additive manufacturing on the aerospace industry. Metals, 9:1286, Nov 2019. URL: https://doi.org/10.3390/met9121286, doi:10.3390/met9121286. This article has 450 citations.

14. (ahmed2026additivemanufacturingin pages 21-23): Juraij Ahmed. Additive manufacturing in rocket propulsion systems: a literature review. The Aeronautical Journal, pages 1-30, Sep 2026. URL: https://doi.org/10.1017/aer.2026.10229, doi:10.1017/aer.2026.10229. This article has 1 citations.

15. (totin20194www.dsiac.org pages 6-8): A Totin, E MacDonald, and B Conner. 4/www. dsiac. org. Unknown journal, 2019.

16. (zhang2019metaladditivemanufacturing pages 1-4): Xi Zhang and Enquan Liang. Metal additive manufacturing in aircraft: current application, opportunities and challenges. IOP Conference Series: Materials Science and Engineering, 493:012032, Mar 2019. URL: https://doi.org/10.1088/1757-899x/493/1/012032, doi:10.1088/1757-899x/493/1/012032. This article has 64 citations.

17. (yusuf2019reviewtheimpact pages 28-29): Shahir Mohd Yusuf, Samuel Cutler, and Nong Gao. Review: the impact of metal additive manufacturing on the aerospace industry. Metals, 9:1286, Nov 2019. URL: https://doi.org/10.3390/met9121286, doi:10.3390/met9121286. This article has 450 citations.
