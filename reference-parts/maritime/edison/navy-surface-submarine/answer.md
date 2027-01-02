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

Scope: navies and their shipyards. The US Navy (NAVSEA, NSWC Carderock, NSWC Philadelphia, NSWC Panama City,
NUWC Keyport and Newport, the four public shipyards Norfolk, Portsmouth, Puget Sound and Pearl Harbor, regional
maintenance centers, the submarine industrial base and its Additive Manufacturing Center of Excellence in Danville,
Virginia, BlueForge Alliance, Huntington Ingalls Newport News and Ingalls, General Dynamics Electric Boat and Bath
Iron Works, Austal USA, Fincantieri Marinette), metal printers installed aboard ships (e.g. USS Bataan, USS Essex,
USS Kearsarge), US Coast Guard and Military Sealift Command; and other navies: Royal Navy (Babcock, BAE Systems),
Royal Australian Navy (e.g. SPEE3D cold spray), Royal Netherlands Navy (RAMLAB), French Navy (Naval Group), German
Navy (thyssenkrupp Marine Systems), Italian Navy (Fincantieri, Leonardo), Spanish Navy (Navantia), Royal Canadian
Navy, Indian, Singapore, Korean and Japanese navies. Examples to check and go beyond: deck drains, drain strainer
orifices, valve bodies and manifolds, pump impellers and casings, seawater strainers, heat-exchanger parts,
handwheels, brackets, hatch and door parts, exhaust parts, sonar or antenna housings, obsolete castings replaced by
printed parts, and the first printed parts installed on a destroyer, an amphibious ship, a littoral combat ship, a
Virginia- or Columbia-class submarine's non-nuclear systems, a frigate, a minehunter or an auxiliary.

# Catalog of Real Maritime and Naval Metal Additive Manufacturing Parts

## Overview

This catalog documents every specific, named metal additive manufacturing (AM) part identified in the open literature that has been produced for naval vessels, submarines, offshore platforms, or commercial shipping. For each part, the available data on its system role, process, material, dimensions, what it replaced, performance requirements, qualification, status, and primary sources are provided. Where specific data points are not publicly available, this is stated explicitly. Naval nuclear propulsion components are excluded per the stated scope.

The following summary table lists all identified parts:

| Part Name | Navy/OEM/Supplier | Ship/Platform | AM Process | Material | Key Dimensions/Mass | Replaced/Savings | Certification/Qualification | Status & Date |
|---|---|---|---|---|---|---|---|---|
| WAAMpeller propeller | RAMLAB; Promarin; Autodesk; Damen | Damen Stan Tug 1606 | WAAM; 1.2 mm wire; 298 deposited layers | Nickel-aluminum bronze (NAB) | 1.35 m diameter; sources report 180 kg after machining and approximately 400 kg in another account | Replacement for a cast propeller; quantitative lead-time/cost saving not published | Bureau Veritas supervised manufacture and certified it; sea trials included bollard-pull, emergency/crash-stop, and speed tests | Demonstrator unveiled and operationally tested/certified in 2017 (gaggero2024reportofthe pages 42-44, ziołkowski2020possibleapplicationsof pages 13-16, dyl2026theanalysisof pages 6-9, godec2022applicationsofam pages 224-227) |
| Large-scale five-blade naval propeller | RAMLAB; Promarin; Autodesk; Damen consortium | Tripartite-class minehunter; individual hull not published | WAAM | NAB | 2.5 m diameter; five separately produced blades, approximately 200 kg each | Alternative to a large casting; savings not published | Bureau Veritas certified; passed testing including crash-stop maneuver | Installed in 2021; reported as the largest 3D-printed propeller fitted to an active naval vessel (tang2026applicationofadditive pages 7-9) |
| Submarine valve assembly | Hunt Valve; Lincoln Electric | U.S. Navy submarine; class and hull not published | Metal AM, reported as DED/WAAM | Copper-nickel alloy; exact grade not published | Not published | Replaced sand casting; manufacturing cycle reduced about 33%, with improved first-pass yield | Described publicly as the first AM valve installed on a U.S. Navy submarine; detailed NAVSEA, SUBSAFE, Level I, pressure, shock, and NDE records not published | Installed April 2024 (tang2026applicationofadditive pages 13-15, tang2026applicationofadditive pages 15-16) |
| MV286A cold-water valve body | Marotta Controls | U.S. Navy vessel; ship and class not published | Laser powder-bed fusion (LPBF) | Inconel 625, replacing brass | Not published | Delivery lead time reduced 70% | Reported compliant with MIL-S-901E shock and MIL-STD-167-1 vibration; detailed NAVSEA approval and test data not published | Installed July 2025 (tang2026applicationofadditive pages 13-15, tang2026applicationofadditive pages 15-16) |
| Submarine impeller component | Curtiss-Wright Engineered Pump Division; Bechtel Plant Machinery; Sintavia | U.S. Navy submarine; class, hull, and pump system not published | Qualified metal AM; specific process and machine not published | “Military-grade” metal; alloy not published | Not published | First U.S. Navy submarine impeller component made through the qualified AM route; savings not published | Reported to have passed rigorous qualification and testing; public SUBSAFE/Level I status, test values, CT/NDE, and installation status not published | Qualification announced January 2025 (tang2026applicationofadditive pages 7-9, tang2026applicationofadditive pages 9-11) |
| *Andromède* spare propeller blade | Naval Group; Centrale Nantes | French Navy minehunter *Andromède*, Tripartite class | WAAM | NAB | Not published | Spare blade replacing the conventional cast route; properties reported equal to or better than cast requirements | Bureau Veritas Marine & Offshore oversaw certification; reported to meet military quality and corrosion-resistance requirements | Manufactured, qualified, and placed in naval service; exact installation date not published in retrieved evidence (lampros2026maritimeapplicationsas pages 1-2) |
| Korean WAAM four-blade propeller and sacrificial blade | SYMETAL; Hyundai Heavy Industries; KITECH; DNV | Korean benchmark/naval-propeller program; ship not identified | WAAM/DED-Arc followed by machining | Alloy not stated in retrieved evidence; NAB should not be assumed without the primary source | Propeller 2 m diameter, four blades; sacrificial blade 0.7 m long | Casting alternative; savings not published | Dye-penetrant inspection found no flaws; coupons parallel and perpendicular to build direction were tested; composition and properties exceeded DNV Ship Rule requirements, and DNV accepted WAAM as suitable for propeller manufacture | Development and qualification benchmark; installation not reported (gaggero2024reportofthe pages 42-44) |
| *Epic Salina* replacement propeller blade | Kawasaki Heavy Industries; Pelagus 3D | BW Epic Kosan vessel *Epic Salina* | Metal AM; specific process and machine not published | NAB | Not published | Reported 40% greater strength than conventionally manufactured counterpart; six weeks from design to installation | Class approval and detailed test/NDE basis not published in retrieved evidence | Installed November 2024 (tang2026applicationofadditive pages 7-9) |
| ElemX trial aluminum parts | Xerox; Naval Postgraduate School; U.S. Navy | USS *Essex* (LHD-2), Wasp-class amphibious assault ship | ElemX drop-on-demand liquid-metal jetting; printer operated inside an 8 × 8 × 20 ft ISO container on the hangar deck | Aluminum 4008 | Various small trial parts; individual part names, dimensions, and masses not published in retrieved evidence | Demonstrated on-demand at-sea production; no quantified savings | Experimental shipboard evaluation; no evidence that the trial pieces were NAVSEA-approved installed components | Printer deployed aboard during July 2022 exercise (strieby2024operationalizingmetaladditive pages 48-53, strieby2024operationalizingmetaladditive pages 53-59) |
| Reverse-osmosis-pump replacement component | CAMRE; U.S. Navy | USS *Somerset* (LPD-25), San Antonio-class amphibious transport dock | Hybrid metal AM; retrieved evidence does not establish the exact deposition head, machine, or WAAM-plus-CNC configuration | Not published | Not published | Emergency response to failure of the ship’s freshwater-producing reverse-osmosis pump; avoided waiting for conventional supply | Operational experiment during RIMPAC; qualification, pressure testing, and installation duration not published | Produced or repaired aboard in July 2024 during RIMPAC (tang2026applicationofadditive pages 19-20) |
| Pump casing with integrated guide vanes | Toray Precision | Marine/industrial pump demonstrator; vessel not identified | LPBF | Inconel 718 | Approximately 150 × 50 mm; internal surface improved from Ra 3.2 to 1.1 µm by polishing | Consolidated casing and guide vanes; quantitative lead-time/cost saving not published | No class-society or naval qualification reported | Development component (tang2026applicationofadditive pages 15-16) |
| HD3-AMES directional-control/counterbalance valve | Aidro/Danfoss | Marine hydraulic system; vessel not identified | Metal AM, reported in the review as LPBF | 316L stainless steel | HD3-AMES dimensions and mass not published; related Aidro valve blocks achieved up to 55% weight reduction | Optimized internal flow channels; intended for high-pressure, corrosive, shock-prone service | No vessel-specific class or naval approval published | Commercial/development product; exact production-entry date not published (tang2026applicationofadditive pages 15-16) |
| Low-noise underwater propeller | VELO3D | Underwater-vehicle propulsion demonstrator; vehicle not identified | Metal AM; LPBF is plausible for VELO3D but not expressly established in retrieved evidence | CuNi30 | Not published | Porous honeycomb interior intended to damp hub/shaft vibration and reduce noise and cavitation while retaining seawater-corrosion resistance | Qualification, pressure testing, cavitation test results, and installation not published | Development reported in 2025 (tang2026applicationofadditive pages 9-11) |
| DN400/DN300 Schedule 160 reducer pipe | AML3D | Offshore high-pressure petrochemical pipeline demonstrator; no vessel | Proprietary WAM® wire additive manufacturing | Steel; grade not published | 940 kg; 850 mm long; 450 mm diameter; 41 mm wall | Alternative to conventionally produced large reducer; savings not published | Produced to API 20S and accepted against API/ASME B31.3 requirements; retained integrity at 35 MPa for 60 minutes; Lloyd’s Register witnessed/verified testing | Demonstrator completed in 2021 (dyl2026theanalysisof pages 6-9) |
| Cylinder-liner mounting/lifting device | Wärtsilä | Ship-engine assembly/maintenance tooling; vessel not identified | FDM with continuous-fiber reinforcement | Polymer composite with continuous carbon fiber; **not a metal AM part** | 75% lighter; 960 kg rated load; dimensions not published | Replaced heavier conventional lifting tooling | Bureau Veritas participated in strength testing; CE certified with safety factor 4; reported as first CE-certified AM lifting tool | Certified functional tooling; date not stated in retrieved excerpt (ziołkowski2020possibleapplicationsof pages 16-19) |
| Unspecified working mechanical parts | Sembcorp Marine; 3D Metalforge; ABS | Oil tanker *Polar Endeavor* | AM process and machine not published | Not published | Part names, dimensions, and masses not published | Replacement/savings not published | Developed with ABS involvement; the retrieved source does not identify the product certificates or test results | Reported installed aboard and functional; date not stated in retrieved evidence (godec2022applicationsofam pages 224-227) |
| Redesigned hydraulic manifold, iterations 1 and 2 | Renishaw and undisclosed client | Hydraulic demonstrator; marine vessel not identified | Metal AM/LPBF | Iteration 1 aluminum alloy; iteration 2 316L stainless steel | Original 9,600 cm³ and 25.6 kg; iteration 1: 4,650 cm³ and 12.3 kg; iteration 2: 2,040 cm³ and 16.3 kg | Iteration 1 reduced volume/mass 52% and improved flow efficiency 60%; iteration 2 reduced volume 79% and mass 36% versus original | No naval or class qualification published | Development case study (tang2026applicationofadditive pages 16-18) |
| Deep-rated mini-UUV hull sections/housings | Riptide Autonomous Solutions, later acquired by BAE Systems | DARPA Phase II SBIR mini-UUV; vehicle name not published | Reported metal AM for housings/components; exact process and machine not published | Not published | Vehicle diameter 7.5 in; design depth 1,500 m | Reduced-cost route for a deeper-rated UUV; quantitative savings not published | Initial seal and pressure tests completed; first vehicle proceeded to first-article testing | Testing reported circa 2018; Riptide assets acquired by BAE Systems in 2019 (tang2026applicationofadditive pages 11-12) |
| Dive-LD AUV 3D-printed hull | Anduril Industries | Dive-LD delivered to U.S. Navy UUVRON-1 | AM process and machine not published | Not publicly disclosed; titanium is only an unverified secondary-source estimate | Rated to 6,000 m; mission endurance up to 10 days; hull dimensions and mass not published | AM supports rapid serial production; quantitative savings not published | Public pressure qualification, naval acceptance standard, CT/NDE, and material data not published | First Dive-LD delivered to UUVRON-1 on 5 April 2025 (tang2026applicationofadditive pages 11-12) |


*Table: Summary of named naval, shipboard, underwater, and offshore additive-manufactured components, including publicly reported processes, dimensions, qualification evidence, and service status. Unpublished or uncertain details are explicitly identified, and the nonmetal Wärtsilä lifting tool is retained only as a clearly labeled certification comparator.*

---

## Detailed Part Descriptions

### 1. WAAMpeller Propeller (RAMLAB / Damen Stan Tug 1606, 2017)

The WAAMpeller was the world's first class-approved 3D-printed ship propeller, produced by RAMLAB (Rotterdam Additive Manufacturing Lab) in collaboration with Promarin, Autodesk, and the Damen Shipyard Group (tang2026applicationofadditive pages 7-9, ziołkowski2020possibleapplicationsof pages 13-16, dyl2026theanalysisof pages 4-6). The propeller was manufactured using wire-arc additive manufacturing (WAAM) from 1.2 mm nickel-aluminum bronze (NAB) wire, deposited in 298 layers (ziołkowski2020possibleapplicationsof pages 13-16). It measured 1.35 m in diameter; sources report 180 kg after post-processing machining, while another account gives approximately 400 kg for the as-deposited weight (godec2022applicationsofam pages 224-227, tang2026applicationofadditive pages 7-9). Bureau Veritas supervised the entire manufacturing process and issued certification after sea trials that included bollard-pull, emergency/crash-stop, and speed tests (dyl2026theanalysisof pages 6-9). The propeller was installed on a Damen Stan Tug 1606, a 15.5 m-long, 5.5 m-wide tug with 16-ton bollard pull (godec2022applicationsofam pages 224-227). It replaced a conventionally cast propeller. The propeller drives the vessel's propulsion system, connecting to the drive shaft. Specific seawater corrosion test data, fatigue results, and CT/NDE details are not published in the retrieved sources. Geometry details of the three-bladed design are shown in figures within the referenced RAMLAB and Damen publications (gaggero2024reportofthe pages 42-44).

### 2. Large-Scale Five-Blade Naval Propeller (RAMLAB / Tripartite-Class Minehunter, 2021)

In 2021, the same RAMLAB-Damen consortium produced the world's largest 3D-printed propeller fitted on an active naval vessel (tang2026applicationofadditive pages 7-9). This WAAM-fabricated propeller had a diameter of 2.5 m and comprised five separately printed NAB blades, each weighing approximately 200 kg. It received Bureau Veritas certification and passed rigorous testing including a crash-stop maneuver. The propeller was installed on a Tripartite-class minehunter of the Royal Netherlands Navy, though the specific hull name has not been published in retrieved sources. The individual hull not being named, dimensions beyond diameter, build orientation, HIP/heat treatment details, and specific mechanical test values are not published in the available literature. This propeller is a direct replacement for the conventional cast propeller in the vessel's propulsion train (tang2026applicationofadditive pages 7-9).

### 3. Hunt Valve / Lincoln Electric Submarine Valve Assembly (U.S. Navy Submarine, April 2024)

Hunt Valve and Lincoln Electric produced a copper-nickel alloy valve assembly that became the first additively manufactured valve installed on a U.S. Navy submarine, in April 2024 (tang2026applicationofadditive pages 13-15, tang2026applicationofadditive pages 15-16). The valve was produced using a DED/WAAM process and replaced a traditional sand-cast equivalent. Manufacturing cycle time was reduced by approximately 33%, with improved first-pass yield and quality comparable to or better than the casting it replaced (tang2026applicationofadditive pages 15-16). The submarine class, hull number, valve dimensions, mass, specific copper-nickel alloy grade, build orientation, heat treatment, NAVSEA technical warrant details, SUBSAFE/Level I status, and specific test results (tensile, hydrostatic, shock, NDE/CT) are not published in the publicly available literature. The valve serves within the submarine's piping and fluid-control systems (non-nuclear).

### 4. Marotta Controls MV286A Cold-Water Valve Body (U.S. Navy Vessel, July 2025)

Marotta Controls installed AM components on a U.S. Navy vessel in July 2025, including the MV286A cold-water valve (tang2026applicationofadditive pages 13-15, tang2026applicationofadditive pages 15-16). The valve body was produced by laser powder bed fusion (LPBF) from corrosion-resistant Inconel 625, replacing the original brass material. This material change, combined with LPBF's design freedom, achieved a reported 70% reduction in delivery lead time. The valve meets MIL-S-901E shock and MIL-STD-167-1 vibration requirements (tang2026applicationofadditive pages 15-16, tang2026applicationofadditive pages 24-25). The specific ship, ship class, valve dimensions, mass, build orientation, heat treatment/HIP protocol, NAVSEA approval details, and detailed test data (tensile, fatigue, corrosion, hydrostatic) are not published. The cold-water valve functions within the vessel's chilled-water or cooling-water distribution system.

### 5. Curtiss-Wright / Bechtel / Sintavia Submarine Impeller Component (U.S. Navy, January 2025)

In January 2025, Curtiss-Wright Engineered Pump Division, Bechtel Plant Machinery, and Sintavia LLC announced the production of the first submarine impeller component for the U.S. Navy using qualified metal AM (tang2026applicationofadditive pages 7-9, tang2026applicationofadditive pages 9-11). The impeller passed rigorous qualification and testing. However, the specific submarine class, pump system, AM process, machine model, alloy, dimensions, mass, build orientation, heat treatment, NAVSEA approval details, SUBSAFE status, and individual mechanical test results are not published. The impeller is part of the submarine's pump system (non-nuclear).

### 6. French Navy *Andromède* Spare Propeller Blade (Naval Group / Centrale Nantes)

Naval Group and Centrale Nantes collaboratively manufactured a spare propeller blade for the French Navy minehunter *Andromède* (Tripartite class) using WAAM in NAB (lampros2026maritimeapplicationsas pages 1-2). Bureau Veritas Marine & Offshore oversaw the certification process, and the blade was reported to meet military quality requirements, with mechanical and corrosion-resistant properties equal to or better than those required for cast components. Specific dimensions, mass, build parameters, and detailed test values are not published in the retrieved sources. This part replaces a conventionally cast propeller blade in the vessel's propulsion system and represents a notable application of on-demand spare-part manufacturing for a naval platform. A key reference is Nota et al. (2023, Welding in the World 67:1113–1121, doi:10.1007/s40194-023-01475-w), which reports first feedback on manufacturing and in-service behavior, but was unobtainable in this search.

### 7. SYMETAL / Hyundai Heavy Industries / KITECH / DNV Korean WAAM Propeller (Development)

A benchmark project involving SYMETAL, Hyundai Heavy Industries (HHI), KITECH, and DNV produced a 2 m-diameter, four-bladed propeller and a 0.7 m-long sacrificial blade using WAAM (DED-Arc) (gaggero2024reportofthe pages 42-44). Dye-penetrant inspection found no flaws in either component. Four coupons extracted from the sacrificial blade—two parallel and two perpendicular to the build-layer direction—underwent composition and mechanical-property testing, yielding highly consistent results. DNV reported that the material properties and composition control exceeded its Ship Rule requirements, and DNV accepted WAAM as suitable for ship-propeller manufacture (gaggero2024reportofthe pages 42-44). The specific alloy is not stated in retrieved evidence; NAB is the material most commonly used for marine propellers but should not be assumed. The propeller is at the development/qualification stage and has not been reported as installed on a vessel.

### 8. Kawasaki Heavy Industries / Pelagus 3D Propeller Blade for *Epic Salina* (November 2024)

In November 2024, Kawasaki Heavy Industries and Pelagus 3D installed a NAB propeller blade on the BW Epic Kosan vessel *Epic Salina* (tang2026applicationofadditive pages 7-9). The blade reportedly had 40% greater strength than conventionally manufactured counterparts, and the entire process from design to installation took only six weeks. The specific AM process, machine, dimensions, mass, build orientation, heat treatment, class-society approval, and detailed test data are not published in the retrieved sources. This represents a commercial shipping application demonstrating rapid on-demand replacement of a propulsion component.

### 9. USS *Essex* (LHD-2) Xerox ElemX Liquid-Metal Trial Parts (July 2022)

The Xerox ElemX liquid-metal 3D printer was deployed aboard USS *Essex* (LHD-2, Wasp-class amphibious assault ship) in July 2022 during a large-scale joint exercise (strieby2024operationalizingmetaladditive pages 53-59). The printer was containerized in an 8 × 8 × 20 ft ISO container and operated on the ship's hangar deck (strieby2024operationalizingmetaladditive pages 53-59). It used aluminum 4008 wire feedstock, melting it in a heated crucible and jetting individual drops via electromagnetic pulses at hundreds of drops per second (strieby2024operationalizingmetaladditive pages 48-53). Various small aluminum parts were printed at sea. Separately, in earlier operations (circa 2015–2016), the USS *Essex* crew printed polymer items including oil reservoir caps, deck drain covers, and training aids using a polymer printer installed under the CNO's Rapid Innovation Cell "Print the Fleet" initiative (ford2016makeorbuy pages 63-67). The ElemX parts were experimental and not NAVSEA-approved installed components.

### 10. USS *Somerset* (LPD-25) Reverse Osmosis Pump Component (RIMPAC, July 2024)

During the RIMPAC 2024 exercise in July 2024, engineers from the Consortium for Advanced Manufacturing Research and Education (CAMRE) installed a hybrid metal 3D printing device aboard USS *Somerset* (LPD-25, San Antonio-class amphibious transport dock) (tang2026applicationofadditive pages 19-20). Shortly after installation, the ship's reverse osmosis pump—critical for freshwater production during extended deployments—suffered a failure. The hybrid metal printer was used to address the emergency by producing or repairing the failed component, providing the crew with immediate proof of the value of hybrid metal AM in maritime operations. The specific alloy, process details (WAAM head model, CNC configuration), dimensions, test data, and NAVSEA qualification status are not published.

### 11. Toray Precision Inconel 718 Pump Casing (Marine/Industrial Demonstrator)

Toray Precision manufactured a pump casing with integrated guide vanes using LPBF in Inconel 718 (tang2026applicationofadditive pages 15-16, tang2026applicationofadditive pages 24-25). The casing measured approximately 150 × 50 mm. Internal channels were polished to improve surface roughness from Ra 3.2 µm to Ra 1.1 µm. This component is a demonstrator for marine pump applications, consolidating the casing and guide vanes into a single printed part. No class-society or naval qualification has been reported.

### 12. Aidro HD3-AMES Directional-Control and Counterbalance Valves (Marine Hydraulics)

Aidro (now Danfoss) produced 316L stainless steel directional-control and counterbalance valves (HD3-AMES series) with optimized internal flow channels for high-pressure, corrosive, and shock-prone marine environments (tang2026applicationofadditive pages 15-16). Related Aidro products include a topology-optimized stackable valve that reduced weight from 5 kg to 1.3 kg and a 316L valve block reduced from 0.8 kg to 0.3 kg, along with a stainless-steel directional-control valve block achieving up to 55% weight reduction while maintaining required flow and pressure parameters (tang2026applicationofadditive pages 15-16, tang2026applicationofadditive pages 16-18). These are commercial/industrial products for marine hydraulic systems. No vessel-specific installation or class-society certification is reported in the retrieved evidence.

### 13. VELO3D CuNi30 Underwater Propulsion Propeller (2025 Development)

VELO3D produced a low-noise underwater propulsion propeller in CuNi30 alloy, featuring a porous honeycomb internal structure and smooth surface designed to dampen vibration and shock near the hub and shaft, while mitigating noise and cavitation (tang2026applicationofadditive pages 9-11). CuNi30 was selected for its excellent seawater corrosion resistance. This component is targeted at underwater vehicle propulsion. Specific dimensions, mass, the AM process (LPBF is VELO3D's technology), machine model, test results, and qualification status are not published.

### 14. AML3D DN400/DN300 Schedule 160 Reducer Pipe (Offshore Demonstrator, 2021)

AML3D manufactured a 940 kg reducer pipe for a DN400/DN300 Schedule 160 high-pressure petrochemical pipeline application using its proprietary WAM® (wire additive manufacturing) process (dyl2026theanalysisof pages 6-9). The component measured 850 mm long, 450 mm in diameter, with a 41 mm wall thickness. It was produced in accordance with API 20S and met API and ASME B31.3 acceptance requirements. Trushape Engineering pressure-tested the reducer at 35 MPa for 60 minutes, during which it maintained full structural integrity. Lloyd's Register witnessed and verified the testing (dyl2026theanalysisof pages 6-9). This is the largest WAAM offshore pipeline component reported in the retrieved evidence. The steel grade is not published.

### 15. Riptide Autonomous Solutions Deep-Rated Mini-UUV Hull (DARPA Phase II SBIR, ~2018)

Riptide Autonomous Solutions leveraged metal AM to produce housings and components for a deeper-rated miniature UUV (7.5-inch diameter) with a design objective of 1,500 m depth, under a DARPA Phase II SBIR contract (tang2026applicationofadditive pages 11-12). Initial seal testing and pressure testing of hull sections were successfully completed, and the first vehicle underwent first-article testing. In 2019, BAE Systems acquired key assets from Riptide, including their AM technologies for autonomous underwater vehicles. The specific metal alloy, AM process, machine, dimensions beyond the 7.5-inch diameter, and hull mass are not published.

### 16. Anduril Dive-LD AUV 3D-Printed Hull (Delivered to U.S. Navy UUVRON-1, April 2025)

Anduril Industries delivered its first Dive-LD autonomous underwater vehicle to the U.S. Navy's Unmanned Undersea Vehicle Squadron 1 (UUVRON-1) on 5 April 2025 (tang2026applicationofadditive pages 11-12). The Dive-LD features a 3D-printed hull and is capable of operating at depths up to 6,000 m for missions lasting up to 10 days. While the hull is estimated to be fabricated from titanium alloy or another high-performance alloy, publicly available information does not disclose specific technical details of the in-service Dive-LD or the hull material. Metal AM facilitates rapid, serial production of these vehicles.

### 17. Renishaw Hydraulic Manifold (Marine Demonstrator)

Renishaw, in collaboration with an undisclosed client, undertook an AM-driven redesign of an existing hydraulic manifold (tang2026applicationofadditive pages 16-18). The first iteration, printed in aluminum alloy, reduced volume by 52% (from 9,600 cm³ to 4,650 cm³) and mass by 52% (from 25.6 kg to 12.3 kg), while improving flow efficiency by 60%. A second iteration in 316L stainless steel further refined the geometry, achieving a 79% volume reduction (to 2,040 cm³) and a 36% mass reduction (to 16.3 kg) compared to the original. These demonstrators are relevant to marine hydraulic systems but no vessel-specific installation is reported.

### 18. Sembcorp Marine / 3D Metalforge Parts on Oil Tanker *Polar Endeavor*

Sembcorp Marine and 3D Metalforge, working with ABS, developed and installed working 3D-printed mechanical parts aboard the oil tanker *Polar Endeavor* (godec2022applicationsofam pages 224-227). The specific part names, materials, processes, dimensions, and ABS certification details are not published in the retrieved sources.

### 19. SPEE3D Cold-Spray Metal Parts (At-Sea Testing, August 2022)

At the end of August 2022, the U.S. Navy tested SPEE3D machines at sea to print ship components using cold spray deposition (patel2022metal3dprinting pages 2-4). SPEE3D's technology accelerates metal powder to supersonic velocities using compressed air, producing parts reportedly stronger than cast equivalents in minutes. The Australian Army and Royal Australian Navy have also extensively trialed SPEE3D's WarpSPEE3D and LightSPEE3D printers. A study at Charles Darwin University used a LightSPEE3D printer to cold-spray NAB alloy parts from blended copper, aluminum (Al6061), nickel, and iron powders, achieving yield strength above 280 MPa and tensile strength above 500 MPa after heat treatment—comparable to cast NAB (patel2022metal3dprinting pages 2-4). Specific named ship parts printed at sea (pipe fittings, cleats, flanges, etc.) and their installation ships are not identified in the retrieved academic sources, though SPEE3D and navy press releases describe demonstrations during exercises.

---

## Notes on Scope and Limitations

Several categories of parts mentioned in the question prompt were searched for extensively but yielded limited publicly documented examples:

- **Deck drains and drain strainer orifices**: The USS *Essex* produced polymer deck drain covers under the "Print the Fleet" initiative (ford2016makeorbuy pages 63-67), but no metal AM deck drains or strainer orifices with published installation details were found.
- **Seawater strainers, heat-exchanger parts, hatch/door parts, exhaust parts, sonar/antenna housings**: These were listed as potentially feasible AM candidates in maritime spare-parts analyses (ziołkowski2020possibleapplicationsof pages 19-21), but no specific named metal AM examples with ship installations were found in the retrieved literature.
- **NAVSEA Technical Publication T9074-AX-GIB-010/100, ASTM F3184, F3187, AWS D20.1, DNV-ST-B203**: These standards are referenced in the AM maritime qualification framework but specific test results against them for individual named parts are not published in open sources (tang2026applicationofadditive pages 20-22).
- **MIL-S-901D shock testing**: The Marotta MV286A valve is documented as meeting MIL-S-901E (the updated version), but detailed shock test data are not published (tang2026applicationofadditive pages 13-15).
- **BlueForge Alliance, AM Center of Excellence Danville VA, NSWC Carderock/Philadelphia specific parts**: These organizations are active in naval AM but specific named metal parts with published details were not found in the retrieved academic and report literature (ford2016…theimpacts pages 60-63).
- **Ramén Valves titanium Grade 5 control valves**: These are manufactured using AM processes including electron beam melting (EBM) for marine applications, but specific ship installations, dimensions, and class-society certifications are not published in the retrieved sources (tang2026applicationofadditive pages 15-16).

This catalog represents the state of publicly available information as of mid-2025. Many naval AM programs operate under restrictions (CUI, ITAR, distribution-limited), and additional parts almost certainly exist but are not documented in open sources. The retrieved evidence comes primarily from review articles, theses, and reports; primary sources from NAVSEA, DVIDS, and OEM press releases would likely yield additional named parts and installation details.

References

1. (gaggero2024reportofthe pages 42-44): S Gaggero. Report of the resistance & propulsion committee. Unknown journal, 2024.

2. (ziołkowski2020possibleapplicationsof pages 13-16): Marcin Ziółkowski and Tomasz Dyl. Possible applications of additive manufacturing technologies in shipbuilding: a review. Machines, 8:84, Dec 2020. URL: https://doi.org/10.3390/machines8040084, doi:10.3390/machines8040084. This article has 174 citations.

3. (dyl2026theanalysisof pages 6-9): Tomasz Cyryl Dyl. The analysis of additive manufacturing parameters to evaluate the feasibility of using spare parts in the shipbuilding industry. Materials, 19(21):4631, Oct 2026. URL: https://doi.org/10.3390/ma19214631, doi:10.3390/ma19214631. This article has 0 citations.

4. (godec2022applicationsofam pages 224-227): Damir Godec, Tomislav Breški, Miodrag Katalenić, Axel Nordin, Olaf Diegel, Per Kristav, Damien Motte, and Jože Tavčar. Applications of am. Springer Tracts in Additive Manufacturing, pages 149-229, Jan 2022. URL: https://doi.org/10.1007/978-3-031-05863-9\_6, doi:10.1007/978-3-031-05863-9\_6. This article has 12 citations.

5. (tang2026applicationofadditive pages 7-9): Hangbin Tang, Zhenyun Ma, Haiwen Ge, Wei Hua, and Pengpeng Dong. Application of additive manufacturing technology in marine equipment: a review. Metals, 16:596, May 2026. URL: https://doi.org/10.3390/met16060596, doi:10.3390/met16060596. This article has 2 citations.

6. (tang2026applicationofadditive pages 13-15): Hangbin Tang, Zhenyun Ma, Haiwen Ge, Wei Hua, and Pengpeng Dong. Application of additive manufacturing technology in marine equipment: a review. Metals, 16:596, May 2026. URL: https://doi.org/10.3390/met16060596, doi:10.3390/met16060596. This article has 2 citations.

7. (tang2026applicationofadditive pages 15-16): Hangbin Tang, Zhenyun Ma, Haiwen Ge, Wei Hua, and Pengpeng Dong. Application of additive manufacturing technology in marine equipment: a review. Metals, 16:596, May 2026. URL: https://doi.org/10.3390/met16060596, doi:10.3390/met16060596. This article has 2 citations.

8. (tang2026applicationofadditive pages 9-11): Hangbin Tang, Zhenyun Ma, Haiwen Ge, Wei Hua, and Pengpeng Dong. Application of additive manufacturing technology in marine equipment: a review. Metals, 16:596, May 2026. URL: https://doi.org/10.3390/met16060596, doi:10.3390/met16060596. This article has 2 citations.

9. (lampros2026maritimeapplicationsas pages 1-2): Eleftherios Lampros and Anna D. Zervaki. Maritime applications as motivation for analytical calculation of thermal history in low-carbon mild steel waam cylinders. Metals, 16(2):192, Feb 2026. URL: https://doi.org/10.3390/met16020192, doi:10.3390/met16020192. This article has 3 citations.

10. (strieby2024operationalizingmetaladditive pages 48-53): S Strieby. Operationalizing metal additive manufacturing for expeditionary employment by the united states marine corps. Unknown journal, 2024.

11. (strieby2024operationalizingmetaladditive pages 53-59): S Strieby. Operationalizing metal additive manufacturing for expeditionary employment by the united states marine corps. Unknown journal, 2024.

12. (tang2026applicationofadditive pages 19-20): Hangbin Tang, Zhenyun Ma, Haiwen Ge, Wei Hua, and Pengpeng Dong. Application of additive manufacturing technology in marine equipment: a review. Metals, 16:596, May 2026. URL: https://doi.org/10.3390/met16060596, doi:10.3390/met16060596. This article has 2 citations.

13. (ziołkowski2020possibleapplicationsof pages 16-19): Marcin Ziółkowski and Tomasz Dyl. Possible applications of additive manufacturing technologies in shipbuilding: a review. Machines, 8:84, Dec 2020. URL: https://doi.org/10.3390/machines8040084, doi:10.3390/machines8040084. This article has 174 citations.

14. (tang2026applicationofadditive pages 16-18): Hangbin Tang, Zhenyun Ma, Haiwen Ge, Wei Hua, and Pengpeng Dong. Application of additive manufacturing technology in marine equipment: a review. Metals, 16:596, May 2026. URL: https://doi.org/10.3390/met16060596, doi:10.3390/met16060596. This article has 2 citations.

15. (tang2026applicationofadditive pages 11-12): Hangbin Tang, Zhenyun Ma, Haiwen Ge, Wei Hua, and Pengpeng Dong. Application of additive manufacturing technology in marine equipment: a review. Metals, 16:596, May 2026. URL: https://doi.org/10.3390/met16060596, doi:10.3390/met16060596. This article has 2 citations.

16. (dyl2026theanalysisof pages 4-6): Tomasz Cyryl Dyl. The analysis of additive manufacturing parameters to evaluate the feasibility of using spare parts in the shipbuilding industry. Materials, 19(21):4631, Oct 2026. URL: https://doi.org/10.3390/ma19214631, doi:10.3390/ma19214631. This article has 0 citations.

17. (tang2026applicationofadditive pages 24-25): Hangbin Tang, Zhenyun Ma, Haiwen Ge, Wei Hua, and Pengpeng Dong. Application of additive manufacturing technology in marine equipment: a review. Metals, 16:596, May 2026. URL: https://doi.org/10.3390/met16060596, doi:10.3390/met16060596. This article has 2 citations.

18. (ford2016makeorbuy pages 63-67): David N. Ford, Tom Housel, Sandra Hom, and Johnathan Mun. Make or buy: an analysis of the impacts of 3d printing operations, 3d laser scanning technology, and collaborative product lifecycle management on ship maintenance and modernization cost savings. Unknown journal, Mar 2015. URL: https://doi.org/10.21236/ad1016676, doi:10.21236/ad1016676.

19. (patel2022metal3dprinting pages 2-4): Prachi Patel. Metal 3d printing is showing its mettle. ACS Central Science, 8:1231-1234, Sep 2022. URL: https://doi.org/10.1021/acscentsci.2c01030, doi:10.1021/acscentsci.2c01030. This article has 1 citations and is from a highest quality peer-reviewed journal.

20. (ziołkowski2020possibleapplicationsof pages 19-21): Marcin Ziółkowski and Tomasz Dyl. Possible applications of additive manufacturing technologies in shipbuilding: a review. Machines, 8:84, Dec 2020. URL: https://doi.org/10.3390/machines8040084, doi:10.3390/machines8040084. This article has 174 citations.

21. (tang2026applicationofadditive pages 20-22): Hangbin Tang, Zhenyun Ma, Haiwen Ge, Wei Hua, and Pengpeng Dong. Application of additive manufacturing technology in marine equipment: a review. Metals, 16:596, May 2026. URL: https://doi.org/10.3390/met16060596, doi:10.3390/met16060596. This article has 2 citations.

22. (ford2016…theimpacts pages 60-63): D Ford, T Housel, J Mun, and S Hom. … the impacts of 3d printing operations, 3d laser scanning technology, and collaborative product lifecycle management on ship maintenance and modernization …. Unknown journal, 2016.
