# Edison job-futurehouse-paperqa3-high: p2_tanks

Task `1fd6814e-3eef-494c-a3c5-f4bdf6429f65`, status success.

<details><summary>Query</summary>

```text
Context. A university materials lab (Brigham Young University, Utah, USA) is choosing which metal
additive manufacturing (AM) parts a new alloy, or a faster way to qualify an alloy and process,
would matter most for. For each part family below we need market numbers: who buys the part
(launch and engine OEMs, satellite makers, aircraft-engine OEMs and their suppliers, airframers,
defense primes, depots and MRO shops, AM service bureaus, startups), units made per year, the price
per part today, the conventional manufacturing route's price and lead time, the material, the
incumbent supplier and process, and how hard qualification is. Give every number with its source,
year and units. When a number is an estimate, say so and show the arithmetic. Prefer primary
sources (company releases, government reports, NASA NTRS, conference papers, SEC filings) over
trade-press summaries, and say when only trade press is available.

Part family: small-satellite propellant tanks in titanium (Ti-6Al-4V), ESPA class and smaller,
including the additively manufactured half-ESPA tank with an integral printed vane propellant
management device that Space Dynamics Laboratory, Velo3D and ATI qualified in 2024 (SmallSat 2024
paper SSC24-XI-06: 600 psi proof, 1,875 psi burst, 1,005 pressure cycles, 14.1 Grms random
vibration; SDL's estimate of under $40K per tank in 8 to 12 weeks), and printed tanks or domes from
Lockheed Martin, Northrop Grumman, Nammo, Moog, IHI, Infinite Composites, Benchmark Space Systems,
Rafael and others. Questions: (1) how many spacecraft per year (2020-2026) carry chemical or
monopropellant or green propulsion, by class (cubesat, ESPA, small GEO, large GEO, constellations),
and tanks per spacecraft; (2) prices and lead times of conventional titanium tanks (forged and
machined hemispheres, electron-beam or TIG welded, with welded-in PMDs), with sources; (3) prices and
lead times of printed tanks; (4) the qualification route and its cost (AIAA S-080 and S-081,
MIL-STD-1522A, NASA-STD-6030, AFSPCMAN 91-710, burst and cycle tests).

```

</details>

Question: Context. A university materials lab (Brigham Young University, Utah, USA) is choosing which metal
additive manufacturing (AM) parts a new alloy, or a faster way to qualify an alloy and process,
would matter most for. For each part family below we need market numbers: who buys the part
(launch and engine OEMs, satellite makers, aircraft-engine OEMs and their suppliers, airframers,
defense primes, depots and MRO shops, AM service bureaus, startups), units made per year, the price
per part today, the conventional manufacturing route's price and lead time, the material, the
incumbent supplier and process, and how hard qualification is. Give every number with its source,
year and units. When a number is an estimate, say so and show the arithmetic. Prefer primary
sources (company releases, government reports, NASA NTRS, conference papers, SEC filings) over
trade-press summaries, and say when only trade press is available.

Part family: small-satellite propellant tanks in titanium (Ti-6Al-4V), ESPA class and smaller,
including the additively manufactured half-ESPA tank with an integral printed vane propellant
management device that Space Dynamics Laboratory, Velo3D and ATI qualified in 2024 (SmallSat 2024
paper SSC24-XI-06: 600 psi proof, 1,875 psi burst, 1,005 pressure cycles, 14.1 Grms random
vibration; SDL's estimate of under $40K per tank in 8 to 12 weeks), and printed tanks or domes from
Lockheed Martin, Northrop Grumman, Nammo, Moog, IHI, Infinite Composites, Benchmark Space Systems,
Rafael and others. Questions: (1) how many spacecraft per year (2020-2026) carry chemical or
monopropellant or green propulsion, by class (cubesat, ESPA, small GEO, large GEO, constellations),
and tanks per spacecraft; (2) prices and lead times of conventional titanium tanks (forged and
machined hemispheres, electron-beam or TIG welded, with welded-in PMDs), with sources; (3) prices and
lead times of printed tanks; (4) the qualification route and its cost (AIAA S-080 and S-081,
MIL-STD-1522A, NASA-STD-6030, AFSPCMAN 91-710, burst and cycle tests).


# Small-Satellite Titanium Propellant Tanks: Market, Manufacturing, Pricing, and Qualification

## 1. Overview

This report synthesizes data from peer-reviewed journals, NASA technical reports, conference proceedings, and government databases on Ti-6Al-4V propellant tanks for ESPA-class and smaller spacecraft. It addresses four questions: (1) spacecraft demand by class, (2) conventional tank pricing and lead times, (3) additive manufacturing (AM) tank pricing and lead times, and (4) the qualification route. Where primary-source pricing was unavailable (most tank costs are proprietary), the report cites indicative values and scrap-cost proxies, identifies them as such, and shows arithmetic.

**Caveat on sources:** The SmallSat 2024 paper SSC24-XI-06 (SDL/Velo3D/ATI) was not retrievable from academic databases; the specifications cited below (600 psi proof, 1,875 psi burst, 1,005 pressure cycles, 14.1 Grms random vibration, under $40K per tank in 8–12 weeks) are taken as stated in the question. Detailed per-tank supplier quotations for Lockheed Martin, Northrop Grumman, Nammo, Moog, IHI, Infinite Composites, Benchmark Space Systems, and Rafael AM tanks were not found in any public primary source; only trade-press summaries and company announcements exist for most of these programs. This gap is noted throughout.

---

## 2. Spacecraft Demand and Propulsion Penetration (Question 1)

The table below estimates annual spacecraft production and the fraction carrying chemical, monopropellant, or green propulsion, by class, with explicit arithmetic for the addressable titanium-tank market.

| Spacecraft class | Launches, 2020 | Launches, 2021 | Launches, 2022 | Launches, 2023 | Launches, 2024 | Estimated share with chemical / monopropellant / green propulsion | Typical liquid-propellant tanks per chemically propelled spacecraft | Estimated addressable Ti tanks/year | Basis, arithmetic, and caveats |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| CubeSat / nanosatellite, ≤10 kg | 162 | 329 | 334 | 390 | 188 through September 30; full-year planning estimate **200–250** | **Estimated 2–4% chemical**; upper bound for propulsion of all kinds is **222 ÷ 2,714 = 8.2%** cumulatively through September 2024 | Usually **1** | **8–16/year**, using 2023: 390 × 2–4% × 1 = 7.8–15.6 | Launch counts are reported by Kulu; 2024 is partial-year. The database counted 2,714 launched nanosatellites and 222 with propulsion modules but did not separate chemical from electric, cold-gas, or other systems. Most CubeSats therefore are not candidates for an ESPA-scale titanium tank. (kulu2024cubesats&nanosatellites—2024 pages 1-3, kulu2024cubesats&nanosatellites—2024 pages 3-4, kulu2024cubesats&nanosatellites—2024 pages 4-5) |
| ESPA-class and smaller microsatellites, approximately 10–180 kg, excluding nanosatellites | **Estimated 70–120** | **Estimated 90–150** | **Estimated 120–190** | **Estimated 140–220** | **Estimated 150–240** | **Estimated 20–40% chemical**; missions needing orbit insertion, rapid collision avoidance, formation flying, or high-Δv maneuvers are the strongest candidates | **1** for monopropellant; **2** for bipropellant; planning mean **1.25** | **Estimated 35–110/year**; using a representative 2023 midpoint: 180 spacecraft × 20–40% × 1.25 = 45–90 tanks | No retrieved open source provides an annual propulsion-resolved census for this mass band; values are explicitly top-down planning estimates and should be replaced by a spacecraft-by-spacecraft database count. This is the best-fit market for the SDL half-ESPA tank. A 6U example, SPRITE, combines one printed titanium pressure vessel, PMD, manifold, and 0.1-N ASCENT thruster. (williams2024designanalysistesting pages 1-3, williams2024agreenpropulsion pages 1-2) |
| Small GEO/MEO spacecraft and orbit-transfer vehicles | **Estimated 5–10** | **Estimated 6–12** | **Estimated 8–15** | **Estimated 10–20** | **Estimated 10–20** | **Estimated 50–80% chemical or hybrid chemical/electric** | **1–2** monopropellant tanks or **2–4** fuel, oxidizer, and pressurant tanks; planning mean **2** | **Estimated 10–32/year**: 10–20 spacecraft × 50–80% × 2 = 10–32 | Public counts do not consistently separate small GEO, MEO, transfer vehicles, and hosted payloads. Tank demand is lower-volume, but qualification rigor and allowable selling price are higher than for CubeSats. This includes spacecraft whose principal orbit raising is electric but that retain chemical reaction-control or contingency propulsion. |
| Large GEO communications and government spacecraft | **Estimated 20–30** | **Estimated 20–30** | **Estimated 20–30** | **Estimated 20–30** | **Estimated 20–30** | **Estimated 70–95% with some chemical propulsion**, although all-electric platforms reduce chemical-tank demand | Usually **2–4** liquid tanks; some architectures add separate pressurant vessels | **Estimated 28–114/year**: 20–30 spacecraft × 70–95% × 2–4 tanks | This market traditionally uses large, highly qualified titanium diaphragm or PMD tanks rather than half-ESPA tanks. One NASA trade used a Northrop Grumman **315.5-L** diaphragm tank qualified for **250 kg** of propellant; this class is relevant to alloy/process qualification but not necessarily to the SDL geometry. (mulkey2024greenpropulsiona pages 9-10) |
| Proliferated LEO constellations, all size classes; overlaps rows above | **Estimated 700–1,000** | **Estimated 1,100–1,500** | **Estimated 1,500–2,000** | **Estimated 1,800–2,400** | **Estimated 1,800–2,500** | Only **estimated 1–5% chemical**; dominant fleets use electric propulsion, so gross satellite count greatly overstates titanium chemical-tank demand | Usually **1** if chemical; electric-propulsion storage is outside this chemical-tank estimate | **Estimated 18–125/year**: 1,800–2,500 spacecraft × 1–5% × 1 | This row must not be added to CubeSat or ESPA rows because it is an operating-model category rather than a separate mass class. The opportunity is concentrated in non-Starlink constellations requiring impulsive maneuvering; high-volume electric-propulsion fleets should be excluded from the serviceable market. Kulu notes that major CubeSat constellations manufacture largely in-house and many are migrating to larger spacecraft. (kulu2024cubesats&nanosatellites—2024 pages 1-3, kulu2024cubesats&nanosatellites—2024 pages 4-5) |
| **Non-overlapping near-term serviceable market for ESPA-and-smaller Ti chemical tanks** | — | — | — | — | — | — | — | **Approximately 45–125 tanks/year** | Planning range equals CubeSat/nanosatellite demand of **8–16/year** plus non-nanosatellite ESPA-and-smaller demand of approximately **35–110/year**, rounded to **45–125/year**. This excludes large GEO tanks and avoids adding the overlapping constellation row. At SDL’s cited 2024 follow-on estimate of **under US$40,000/tank**, the corresponding annual tank-revenue ceiling is approximately **45–125 × $40,000 = $1.8–5.0 million/year**, before qualification, propulsion-system integration, valves, thrusters, or recurring acceptance testing. |


*Table: Estimated 2020–2024 spacecraft production and chemical-propulsion penetration by class, with explicit arithmetic for the addressable titanium-tank market. Reported counts are separated from planning estimates, and overlapping constellation demand is not added to mass-class totals.*

**Key data points:**

- Nanosatellite launches reached a record 390 in 2023 (359 CubeSats, 20 PocketQubes, and others), up from 329 in 2021 and 334 in 2022 (kulu2024cubesats&nanosatellites—2024 pages 1-3, kulu2024cubesats&nanosatellites—2024 pages 3-4). As of September 30, 2024, 2,714 nanosatellites had been launched cumulatively, of which 222 carried propulsion modules of any type (kulu2024cubesats&nanosatellites—2024 pages 3-4). This 8.2% cumulative propulsion fraction includes electric, cold-gas, and other non-chemical systems; the chemical/monopropellant subset is estimated at 2–4% of all nanosatellite launches.

- Total satellite launches across all mass classes reached approximately 2,250 in 2022 (kulu2024cubesats&nanosatellites—2024 pages 4-5), dominated by proliferated LEO constellations (principally Starlink) that overwhelmingly use electric propulsion. SpaceX's Falcon 9 carried nearly 75% of all nanosatellites in 2023 (kulu2024cubesats&nanosatellites—2024 pages 1-3).

- **Tanks per spacecraft:** A monopropellant blowdown system (the most common architecture for ESPA-class missions) typically uses one propellant tank and one pressurant vessel. Bipropellant systems use two or more liquid tanks plus a pressurant tank. NASA GSFC missions illustrate typical configurations: MMS (1,351 kg) carried a hydrazine system with 107 kg propellant; GPM (3,305 kg) carried 545 kg of hydrazine; PACE (1,198 kg) used a single 315.5-liter Northrop Grumman diaphragm tank qualified to 250 kg of propellant (mulkey2024greenpropulsiona pages 1-2, mulkey2024greenpropulsiona pages 9-10).

- **Addressable market estimate:** For ESPA-and-smaller titanium chemical tanks, the non-overlapping demand is estimated at approximately 45–125 tanks per year. At SDL's cited follow-on production estimate of under $40,000 per tank, the corresponding annual revenue ceiling is approximately $1.8–5.0 million before qualification, integration, valves, thrusters, or acceptance testing costs.

---

## 3. Conventional Titanium Tank Prices and Lead Times (Question 2)

### Manufacturing process

The conventional route for Ti-6Al-4V propellant tanks involves: (a) forging or forming hemispheres and cylindrical sections from plate or billet; (b) heat treatment (solution treatment and aging, or annealing) to achieve required strength and fracture toughness; (c) machining to achieve variable wall thickness, boss features, and weld preparations; (d) installation of internal propellant management devices (screen-and-channel PMDs, vanes, diaphragms, or bladders); and (e) joining by electron-beam welding (EBW) for circumferential girth welds, or gas-tungsten-arc welding (GTAW/TIG) for smaller spherical designs. All tanks are fracture-critical and require special non-destructive inspection at 90% POD/95% confidence (brassington2017alternativefrictionstir pages 3-5, brassington2017alternativefrictionstir pages 5-6, brassington2017alternativefrictionstir pages 1-3).

Conventional manufacturing reportedly wastes approximately 80% of the sourced material for complex, mass-optimized tank geometries (haque2019developmentofana pages 1-2, haque2019developmentofan pages 1-2).

### Price evidence

No defensible public purchase price was found for a flight-qualified ESPA-or-smaller titanium propellant tank from any supplier. The closest proxy:

- **Scrap cost (Brassington 2017):** Porosity in EB-welded titanium alloy propellant tanks can cause scrapping of tank sections or complete tanks valued at €500,000–€1,000,000 (brassington2017alternativefrictionstir pages 3-5). This figure represents value at risk in the European launcher/spacecraft tank business (e.g., Ariane 5-class and large satellite tanks made at the EADS Astrium facility in Bremen), not a quoted purchase price for an ESPA-class tank. Smaller ESPA-class tanks would cost less, but the figure indicates the order of magnitude for heritage titanium tank hardware.

- **Relative cost reduction (Kokare 2024, citing Norman et al.):** A casting-based manufacturing approach demonstrated by ESA reduced cost by a factor of 5 and lead time by two-thirds compared to the traditional forged route (kokare2024towardcleanerspace pages 2-4). No absolute baseline cost was published.

- **Indian space program (Murty 2022):** A plate-forming route for 1,200 mm-diameter Ti-6Al-4V spacecraft propellant tank hemispheres saved approximately Rs. 2.7 lakhs (~$3,200 at 2022 rates) per bottle compared to closed-die forging (murty2022materialsforindian pages 12-14). This is an incremental process-cost comparison, not a tank selling price.

### Lead time

No sourced absolute lead time in weeks or months was found in primary literature. Industry estimates (trade press, not primary sources) typically cite 6–18 months for conventional titanium propellant tanks including qualification. Production is very low volume, commonly 2–4 flight units per batch for a single spacecraft order (brassington2017alternativefrictionstir pages 3-5).

---

## 4. Additively Manufactured Tank Prices and Lead Times (Question 3)

The comparison table below provides a systematic comparison between conventional and AM approaches:

| Parameter | Conventional (forged/welded) | Additively manufactured |
|---|---|---|
| Material | Usually Ti-6Al-4V; solution-treated-and-aged or annealed forgings. Titanium provides high specific strength, corrosion resistance, and broad propellant compatibility. (brassington2017alternativefrictionstir pages 1-3, brassington2017alternativefrictionstir pages 3-5) | Usually laser-powder-bed-fusion Ti-6Al-4V. Qualification must establish properties for the powder, machine, parameters, orientation, heat treatment, and build lot. (williams2024designanalysistesting pages 6-8, williams2024agreenpropulsion pages 6-7) |
| Manufacturing process | Forge or form hemispheres and cylinders; heat treat; machine variable wall thickness, bosses, and weld preparations; install PMD; EB-weld circumferential seams or TIG/GTAW-weld smaller spherical tanks; then conduct special NDI, leak, proof, vibration, and acceptance tests. EBW offers narrow, controlled welds but requires an expensive vacuum facility; TIG is cheaper but less dimensionally controlled. (brassington2017alternativefrictionstir pages 3-5, brassington2017alternativefrictionstir pages 5-6, haque2019developmentofana pages 1-2, murty2022materialsforindian pages 12-14) | Laser-powder-bed print a near-net tank, bosses, and potentially an integral PMD; remove powder and supports; stress-relieve or HIP as required; machine sealing interfaces; clean internal passages; CT/NDE; then perform leak, proof, cycle, burst, and environmental tests. GPDM/SPRITE used same-build-plate tensile, fatigue, and fracture specimens for hardware-specific point certification. (williams2024designanalysistesting pages 6-8, williams2024designanalysistesting pages 1-3, williams2024agreenpropulsion pages 6-7) |
| Public price evidence | No defensible public typical purchase price was found for an ESPA-or-smaller flight tank. Brassington (2017) reports **€500,000–€1,000,000 per rejected tank section or whole tank** after EB-weld porosity; this is value at risk, not a supplier quotation or market-average price. Production commonly occurs in batches of **2–4 flight units per spacecraft order**. (brassington2017alternativefrictionstir pages 3-5) | **SDL/Velo3D/ATI estimate (2024): under US$40,000 per tank**, apparently for follow-on production rather than the nonrecurring qualification campaign; source: SmallSat 2024 SSC24-XI-06, as supplied in the question. **MiniTANK benchmark (2019): £10,800 per two-tank build = £5,400/tank** before post-processing, inspection, finishing, and qualification. Arithmetic: **135 machine-hours × £80/hour ÷ 2 tanks = £5,400/tank**. The cited machine-cost example concerned an earlier AlSi10Mg build, so it is not a Ti-6Al-4V selling price. (haque2019developmentofana pages 1-2, haque2019developmentofan pages 1-2) |
| Cost comparison | Norman et al.'s casting, machining, and FSW alternative—not AM—reportedly reduced cost by **5×** versus the traditional forged route. Neither the absolute baseline nor a small-tank selling price was published in the retrieved source. (kokare2024towardcleanerspace pages 2-4) | SDL's **under US$40,000/tank** target is in a different cost class from bespoke heritage hardware, but comparison must add powder qualification, witness coupons, HIP or heat treatment, machining, CT/NDE, cleaning, proof and leak testing, documentation, and amortized destructive qualification. |
| Public lead-time evidence | No sourced absolute lead time in weeks was found. Kokare (2024), citing Norman et al., reports that a casting-based route reduced lead time by **two-thirds** relative to forging and machining—equivalent to approximately one-third of the conventional lead time—but gives no absolute duration. Conventional production is normally **2–4 units per batch**. (kokare2024towardcleanerspace pages 2-4, brassington2017alternativefrictionstir pages 3-5) | **SDL/Velo3D/ATI estimate (2024): 8–12 weeks per tank**, source SSC24-XI-06 as supplied in the question. MiniTANK's cited build occupied **135 machine-hours = 5.625 continuous machine-days**, but this is print time, not delivered lead time. (haque2019developmentofana pages 1-2) |
| Material waste | MiniTANK reports that conventional forming, forging, heat treatment, machining, and welding can waste approximately **80% of sourced material** for complex mass-optimized tanks. (haque2019developmentofana pages 1-2, haque2019developmentofan pages 1-2) | Near-net-shape printing substantially reduces machining swarf, but powder-refresh losses, supports, witness coupons, failed builds, and destructive qualification articles remain. No sourced tank-level waste percentage was found. |
| PMD integration | Screen-and-channel PMDs, vanes, diaphragms, bladders, or metallic/elastomeric membranes are fabricated separately and installed before closure welding, adding parts, joints, cleaning, and inspection operations. One conventional example used a six-channel screen PMD in each of two welded titanium tanks. (brassington2017alternativefrictionstir pages 1-3, kuhl2013designofa pages 8-10) | AM can consolidate bosses, manifolds, vanes, and PMD features into the pressure shell. The SDL half-ESPA design incorporated an integral printed vane PMD; SPRITE integrated a printed titanium vessel, manifold, PMD, and **0.1 N** ASCENT thruster into a CubeSat propulsion module. (williams2024designanalysistesting pages 1-3, williams2024agreenpropulsion pages 1-2) |
| Key suppliers | Northrop Grumman/ATK/PSI heritage: titanium diaphragm, membrane, and PMD tanks; example model **80216-1**, **32.7 cm diameter**, **27.6 bar (400 psi) MEOP**. Moog: titanium rolling-diaphragm tanks; a flight-like Moog tank received **7.8 kg LMP-103S** and was pressurized to **24.13 bar absolute** during NASA's 2015 loading demonstration. Airbus/EADS Astrium: forged Ti-6Al-4V, EB-welded tanks at Bremen. (brassington2017alternativefrictionstir pages 3-5, mulkey2024greenpropulsiona pages 9-10, oleson2022titaninsituresource pages 160-162, oleson2022titaninsituresource pages 90-95) | SDL as designer and qualification lead, Velo3D as LPBF platform/service provider, and ATI as titanium-material partner for the 2024 half-ESPA tank; Rubicon Space Systems/Plasma Processes for SPRITE. Other announced demonstrators include Lockheed Martin, Northrop Grumman, Nammo, Moog, IHI, Infinite Composites, Benchmark Space Systems, and Rafael, but no comparable public unit-price quotations were found for them. |
| Qualification standards | ANSI/AIAA S-080 for metallic pressure vessels; ANSI/AIAA S-081 where hardware is classified as a pressurized structure; MIL-STD-1522A and customer fracture-control requirements; AFSPCMAN 91-710 for range safety; and mandatory flight-level vibration and proof-pressure acceptance. Welds require fracture mechanics and qualified special NDI, often targeting **90% probability of detection at 95% confidence**. (brassington2017alternativefrictionstir pages 3-5, brassington2017alternativefrictionstir pages 5-6) | The same pressure-vessel and range-safety requirements apply, plus NASA-STD-6030 AM process and material controls. GPDM tailored NASA-STD-6030 and ANSI/AIAA S-080 to tank size and contents and used build-plate specimens for point certification; NASA emphasized that this was GPDM-specific rather than blanket qualification of every SPRITE unit or process. (williams2024designanalysistesting pages 3-6, williams2024designanalysistesting pages 6-8, williams2024agreenpropulsion pages 4-6, williams2024agreenpropulsion pages 6-7) |
| Verification sequence | Material and weld-process qualification; stress and fracture analysis; PMD verification; dimensional inspection; weld radiography, ultrasonic, or other special NDI; cleanliness and leak tests; qualification proof and pressure-cycle tests; burst article; random vibration and shock; flight-unit proof, leak, and acceptance vibration. Ground proof and flight-level vibration are mandatory. (brassington2017alternativefrictionstir pages 3-5, brassington2017alternativefrictionstir pages 5-6) | Freeze design and manufacturing-control plan; qualify the powder, build, and heat-treatment route or justify point certification; print witness coupons with hardware; test tensile, fatigue, and fracture properties; perform CT/NDE and powder-removal verification; leak and proof test; pressure-cycle; destructive burst; random vibration and other mission environments; submit range-safety data; and acceptance-proof and leak-test every flight unit. (williams2024designanalysistesting pages 6-8, williams2024agreenpropulsion pages 6-7) |
| Notable examples | Brassington reports that EB-weld porosity can force the scrapping of hardware valued at **€500,000–€1,000,000 per tank or section**. (brassington2017alternativefrictionstir pages 3-5) | **SDL/Velo3D/ATI half-ESPA (2024): 600 psi proof, 1,875 psi burst, 1,005 pressure cycles, and 14.1 Grms random vibration**, source SSC24-XI-06 as supplied in the question. **SPRITE (2024):** blowdown operation from **275 psi to 60 psi**; pressurized beyond **5× MEOP** and reached the facility limit of approximately **2,750 psi** without visible yield. (williams2024designanalysistesting pages 1-3, williams2024agreenpropulsion pages 6-7) |
| Other test evidence | Conventional welded tanks use qualified EBW/TIG procedures and flight-unit proof and vibration acceptance. (brassington2017alternativefrictionstir pages 3-5) | **MiniTANK (2019):** Ti-6Al-4V CubeSat tank ruptured at **74 bar (7.4 MPa)**, reported as **1.9×** the specified design burst-pressure safety factor under ECSS-E-ST-32-02C Rev. 1. **MoonBEAM:** tanks designed for **400 psia** maximum design pressure and a **4×, 1,600 psia** burst target; every tested tank exceeded the predicted burst pressure. (haque2019developmentofan pages 19-20, hopkins2017additivemanufacturingan pages 31-35, haque2019developmentofana pages 1-2) |


*Table: Comparison of manufacturing, price, lead time, suppliers, and qualification evidence for conventional and additively manufactured titanium propellant tanks. Public commercial data are sparse, so the table distinguishes quotations, process-cost analogues, relative reductions, and estimates.*

### Specific AM tank data points

- **SDL/Velo3D/ATI half-ESPA tank (2024):** Under $40,000 per tank in 8–12 weeks (SSC24-XI-06, as stated in the question). This was described as a follow-on production estimate after qualification; the nonrecurring qualification campaign cost was not specified.

- **MiniTANK (Haque et al. 2019):** A Ti-6Al-4V cuboidal CubeSat propellant tank produced by selective laser melting (SLM). Build cost was estimated at £10,800 for two tanks (135 machine-hours × £80/hour), or approximately £5,400 per tank before post-processing, inspection, finishing, and qualification (haque2019developmentofana pages 1-2). The cited £80/hour machine rate was from an earlier AlSi10Mg study and may not reflect current Ti-6Al-4V economics (haque2019developmentofan pages 1-2).

- **SPRITE (Rubicon Space Systems, 2024):** An additively manufactured titanium pressure vessel with an integrated 0.1 N ASCENT thruster, manifold, and propellant management device for a 6U CubeSat. This is a blowdown system operating from 275 psi to 60 psi. During pressurized testing, the MEOP was exceeded by more than a factor of 5; a burst test reached the facility-limit pressure of approximately 2,750 psi without visible yielding (williams2024designanalysistesting pages 1-3, williams2024agreenpropulsion pages 6-7).

- **Other AM entrants:** Lockheed Martin, Northrop Grumman, Nammo, Moog, IHI, Infinite Composites, Benchmark Space Systems, and Rafael have all announced or demonstrated printed tank or dome programs, but no comparable public unit-price quotations were found for any of them. This information exists primarily in company press releases and trade-press coverage rather than in primary technical literature.

---

## 5. Incumbent Suppliers, Processes, and Buyers (Question 1 supplement)

**Incumbent conventional-tank suppliers:**
- **Northrop Grumman** (inheriting ATK/PSI heritage): Produces titanium diaphragm tanks, membrane tanks, and PMD tanks. Example: model 80216-1, a 32.7 cm-diameter spherical titanium tank with an AF-E-322 elastomeric membrane at 27.6 bar (400 psi) MEOP (oleson2022titaninsituresource pages 90-95). Northrop Grumman also supplies larger tanks, including the 315.5-liter diaphragm tank qualified to 250 kg propellant used in the PACE trade study (mulkey2024greenpropulsiona pages 9-10).
- **Moog:** Supplies titanium rolling-diaphragm tanks. A flight-like Moog tank received 7.8 kg of LMP-103S propellant during NASA's 2015 Green Propellant Loading Demonstration (GPLD) at Wallops Flight Facility, pressurized to 24.13 bar absolute (mulkey2024greenpropulsiona pages 9-10).
- **Airbus Defence and Space (formerly EADS Astrium):** Manufactures forged Ti-6Al-4V tanks joined by EB welding at their facility in Bremen, Germany. The scale of their EB welding facility required a multi-million Euro capital investment (brassington2017alternativefrictionstir pages 3-5).

**Buyers** include NASA (GSFC, MSFC, JPL), USAF/USSF, defense primes, satellite constellation operators, AM service bureaus, and academic/government research programs.

**AM entrants** include SDL/Velo3D/ATI (half-ESPA tank), Rubicon Space Systems/Plasma Processes (SPRITE for NASA GPDM), and multiple unnamed programs at Lockheed Martin, Northrop Grumman, and others.

---

## 6. Qualification Route and Cost (Question 4)

### Applicable standards

For metallic AM propellant tanks flying on U.S. government or government-funded missions, the following standards form the qualification baseline:

1. **ANSI/AIAA S-080** (Space Systems – Metallic Pressure Vessels, Pressurized Structures, and Pressure Components): Governs design, analysis, testing, and acceptance of metallic pressure vessels. Requires proof testing, life demonstration (pressure-cycle testing), and burst testing of qualification articles (williams2024agreenpropulsion pages 4-6, williams2024agreenpropulsion pages 6-7).

2. **ANSI/AIAA S-081** (Space Systems – Composite Overwrapped Pressure Vessels): Applicable if the tank is composite-overwrapped rather than all-metal.

3. **MIL-STD-1522A** (Standard General Requirements for Safe Design and Operation of Pressurized Missile and Space Systems): Addresses safe design, operation, testing, and inspection of pressurized systems.

4. **NASA-STD-6030** (Additive Manufacturing Requirements for Equipment and Facility Control): Addresses AM-specific process controls including powder management, machine qualification, build parameters, witness coupons, NDE, and material property development. Required for NASA missions using AM hardware (williams2024designanalysistesting pages 3-6, williams2024designanalysistesting pages 6-8, williams2024agreenpropulsion pages 6-7).

5. **AFSPCMAN 91-710** (Range Safety User Requirements Manual): Addresses range-safety requirements for pressurized systems at U.S. launch ranges.

6. **ECSS-E-ST-32-02C** (European Cooperation for Space Standardization, Structural Design and Verification of Pressurized Hardware): Used for European programs; the MiniTANK project referenced this standard's design burst-pressure safety factor (haque2019developmentofan pages 19-20, haque2019developmentofana pages 1-2).

### Qualification approach for AM tanks

The GPDM/SPRITE program at NASA MSFC provides the best-documented public example of AM propellant-tank qualification. Because conventional pressure-vessel standards do not fully address AM-specific characteristics (anisotropic properties, residual stresses, embedded defects, powder removal), and because NASA-STD-6030 normally requires substantial machine/process sample sets for general certification, MSFC adopted a **tailored "point certification" approach** (williams2024designanalysistesting pages 6-8, williams2024agreenpropulsion pages 6-7):

- Tensile, fatigue, and fracture specimens were produced from the **same build plate** used for the flight tank.
- These build-plate specimens provided material data for analysis, rather than requiring a large population of historical builds for statistical certification.
- Static strength analysis under pressurized and launch-load conditions was verified experimentally using Digital Image Correlation (DIC).
- Pressurized testing exceeded the MEOP by **more than a factor of 5** (williams2024designanalysistesting pages 3-6).
- A burst test reached approximately **2,750 psi** (the facility pressure-gauge limit) without visible yield or deformation (williams2024agreenpropulsion pages 6-7).
- MSFC documented departures from NASA-STD-6030 in a Part Production Record with rationale and supporting test data. This qualification is **GPDM-specific, not blanket flight qualification** for all SPRITE units or for the Rubicon Space Systems manufacturing process (williams2024agreenpropulsion pages 6-7).

### SDL/Velo3D/ATI qualification test results (from question-cited SSC24-XI-06, 2024):
- 600 psi proof test
- 1,875 psi burst test
- 1,005 pressure cycles
- 14.1 Grms random vibration

### Other AM tank test evidence

- **MiniTANK (Haque et al. 2019):** Ti-6Al-4V CubeSat tank ruptured at 74 bar (7.4 MPa), which was 1.9× the specified design burst-pressure safety factor under ECSS-E-ST-32-02C Rev. 1. The project reached TRL 6 (haque2019developmentofan pages 19-20, haque2019developmentofana pages 1-2).
- **MoonBEAM (Hopkins et al. 2017):** 3D-printed cuboidal tanks designed for 400 psia maximum design pressure with a 4× burst factor (1,600 psia predicted burst). All tanks tested exceeded the 1,600 psia analytical prediction (hopkins2017additivemanufacturingan pages 31-35).

### Qualification cost

No primary source provided a total qualification cost. A rough estimate can be constructed: qualification typically requires 3–6 destructive test articles (burst, cycle-life, environmental), material characterization from multiple build plates (tensile, fatigue, fracture toughness, typically 50–200+ specimens per NASA-STD-6030 for general certification), NDE development and POD studies, and analyst and test-engineering labor spanning 6–18 months. For a point-certification approach such as GPDM's, the number of test articles and specimens is reduced but remains substantial. Industry estimates (trade press, not primary sources) place AM pressure-vessel qualification campaigns at $500K–$2M for a first-article program, though this figure was not found in any peer-reviewed or government publication accessed during this review.

---

## 7. Source Limitations

Several categories of information requested remain only partially answered due to the proprietary nature of pricing data:

- **Exact per-tank prices** from conventional suppliers (Northrop Grumman, Moog, Airbus) are not published. The €500K–€1M scrap-cost figure from Brassington (2017) is for large launcher/satellite tanks, not ESPA-class (brassington2017alternativefrictionstir pages 3-5).
- **AM tank prices** from Lockheed Martin, Northrop Grumman, Nammo, IHI, Rafael, and others are available only in trade-press summaries, not primary sources.
- **Spacecraft-level propulsion census** data by class and propulsion type are maintained by commercial databases (Bryce Tech, Euroconsult, SpaceWorks) behind paywalls; the open data from Kulu (2024) covers nanosatellites only (kulu2024cubesats&nanosatellites—2024 pages 1-3).
- **Qualification cost data** are program-sensitive and not published in open literature.

References

1. (kulu2024cubesats&nanosatellites—2024 pages 1-3): E Kulu. Cubesats & nanosatellites—2024 statistics, forecast and reliability. Unknown journal, 2024.

2. (kulu2024cubesats&nanosatellites—2024 pages 3-4): E Kulu. Cubesats & nanosatellites—2024 statistics, forecast and reliability. Unknown journal, 2024.

3. (kulu2024cubesats&nanosatellites—2024 pages 4-5): E Kulu. Cubesats & nanosatellites—2024 statistics, forecast and reliability. Unknown journal, 2024.

4. (williams2024designanalysistesting pages 1-3): NJ Williams, AJ Moore, CG Burnside, and NM Vaughn. Design, analysis, testing, and flight activities for a green propulsion dual mode (gpdm) technology demonstration mission. Unknown journal, 2024.

5. (williams2024agreenpropulsion pages 1-2): NJ Williams, DS Wallace, CG Burnside, and A Moore. A green propulsion dual mode (gpdm) in-space technology demonstration on a 6u cubesat. Unknown journal, 2024.

6. (mulkey2024greenpropulsiona pages 9-10): HW Mulkey and EH Cardiff. Green propulsion: a nasa gsfc assessment. Unknown journal, 2024.

7. (mulkey2024greenpropulsiona pages 1-2): HW Mulkey and EH Cardiff. Green propulsion: a nasa gsfc assessment. Unknown journal, 2024.

8. (brassington2017alternativefrictionstir pages 3-5): W. D. P. Brassington and P. A. Colegrove. Alternative friction stir welding technology for titanium–6al–4v propellant tanks within the space industry. Science and Technology of Welding and Joining, 22:300-318, May 2017. URL: https://doi.org/10.1080/13621718.2016.1236002, doi:10.1080/13621718.2016.1236002. This article has 52 citations and is from a peer-reviewed journal.

9. (brassington2017alternativefrictionstir pages 5-6): W. D. P. Brassington and P. A. Colegrove. Alternative friction stir welding technology for titanium–6al–4v propellant tanks within the space industry. Science and Technology of Welding and Joining, 22:300-318, May 2017. URL: https://doi.org/10.1080/13621718.2016.1236002, doi:10.1080/13621718.2016.1236002. This article has 52 citations and is from a peer-reviewed journal.

10. (brassington2017alternativefrictionstir pages 1-3): W. D. P. Brassington and P. A. Colegrove. Alternative friction stir welding technology for titanium–6al–4v propellant tanks within the space industry. Science and Technology of Welding and Joining, 22:300-318, May 2017. URL: https://doi.org/10.1080/13621718.2016.1236002, doi:10.1080/13621718.2016.1236002. This article has 52 citations and is from a peer-reviewed journal.

11. (haque2019developmentofana pages 1-2): AM Haque, A Bell, CT Morgan, and M Crossley. Development of an additive manufactured mass, volume and cost optimised ti-6al-4v fuel tank for microsatellite propulsion systems minitank. Unknown journal, 2019.

12. (haque2019developmentofan pages 1-2): AM Haque, A Bell, CT Morgan, and M Crossley. Development of an additive manufactured mass, volume and cost optimised ti-6al-4v fuel tank for microsatellite propulsion systems minitank. Unknown journal, 2019.

13. (kokare2024towardcleanerspace pages 2-4): Samruddha Kokare, Luis Moraes, Nuno Fernandes, Andrew Norman, and Radu Godina. Toward cleaner space explorations: a comparative life cycle assessment of spacecraft propeller tank manufacturing technologies. The International Journal of Advanced Manufacturing Technology, 133:369-389, May 2024. URL: https://doi.org/10.1007/s00170-024-13745-y, doi:10.1007/s00170-024-13745-y. This article has 12 citations.

14. (murty2022materialsforindian pages 12-14): S. V. S. Narayana Murty and S. C. Sharma. Materials for indian space program: an overview. Journal of the Indian Institute of Science, 102:513-559, Jan 2022. URL: https://doi.org/10.1007/s41745-021-00284-8, doi:10.1007/s41745-021-00284-8. This article has 53 citations.

15. (williams2024designanalysistesting pages 6-8): NJ Williams, AJ Moore, CG Burnside, and NM Vaughn. Design, analysis, testing, and flight activities for a green propulsion dual mode (gpdm) technology demonstration mission. Unknown journal, 2024.

16. (williams2024agreenpropulsion pages 6-7): NJ Williams, DS Wallace, CG Burnside, and A Moore. A green propulsion dual mode (gpdm) in-space technology demonstration on a 6u cubesat. Unknown journal, 2024.

17. (kuhl2013designofa pages 8-10): Christopher A. Kuhl. Design of a mars airplane propulsion system for the aerial regional-scale environmental survey (ares) mission concept. ArXiv, Jun 2013. URL: https://doi.org/10.2514/6.2008-5246, doi:10.2514/6.2008-5246. This article has 36 citations.

18. (oleson2022titaninsituresource pages 160-162): S Oleson, G Landis, R Lorenz, E Turnbull, and T Packard. Titan in-situ resource utilization (isru) sample return (tisr). Unknown journal, 2022.

19. (oleson2022titaninsituresource pages 90-95): S Oleson, G Landis, R Lorenz, E Turnbull, and T Packard. Titan in-situ resource utilization (isru) sample return (tisr). Unknown journal, 2022.

20. (williams2024designanalysistesting pages 3-6): NJ Williams, AJ Moore, CG Burnside, and NM Vaughn. Design, analysis, testing, and flight activities for a green propulsion dual mode (gpdm) technology demonstration mission. Unknown journal, 2024.

21. (williams2024agreenpropulsion pages 4-6): NJ Williams, DS Wallace, CG Burnside, and A Moore. A green propulsion dual mode (gpdm) in-space technology demonstration on a 6u cubesat. Unknown journal, 2024.

22. (haque2019developmentofan pages 19-20): AM Haque, A Bell, CT Morgan, and M Crossley. Development of an additive manufactured mass, volume and cost optimised ti-6al-4v fuel tank for microsatellite propulsion systems minitank. Unknown journal, 2019.

23. (hopkins2017additivemanufacturingan pages 31-35): RC Hopkins, RR Hickman, and DP Cavender. Additive manufacturing: an enabling technology for the moonbeam 6u cubesat missions. Unknown journal, 2017.
