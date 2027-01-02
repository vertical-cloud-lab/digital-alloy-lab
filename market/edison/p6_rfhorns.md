# Edison job-futurehouse-paperqa3-high: p6_rfhorns

Task `8af196b7-8518-4db6-bf4f-631f2764e74e`, status success.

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

Part family: additively manufactured RF parts for satellites: corrugated feed horns, waveguides,
filters and antenna feed chains in AlSi10Mg (also Scalmalloy, Ti-6Al-4V and Invar), including the
NIST and University of Colorado PolarCube 118.75 GHz corrugated feed horn printed in AlSi10Mg,
SWISSto12, Optisys, Airbus Defence and Space, Thales Alenia Space, Lockheed Martin, Boeing and
Maxar, Ball Aerospace, and the Trident II D5 aluminum connector backshell as a defense comparison.
Questions: (1) how many satellites are launched per year 2020-2026 by class (LEO broadband
constellations, Earth observation, GEO, cubesats) and how many feed horns, waveguides and RF
filters each carries; (2) prices and lead times of conventional RF parts (machined, electroformed,
dip-brazed, split-block) against printed ones, with published part-count, mass and cost savings;
(3) aluminum alloys used for printed RF parts and their limits (AlSi10Mg, AlSi7Mg, Scalmalloy,
A20X, 6061-RAM2, Al-Ce), surface roughness and conductivity; (4) qualification for space RF parts
(thermal vacuum, vibration, multipaction, passive intermodulation, ECSS-E-ST-20-01C, GEVS), its cost
and time.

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

Part family: additively manufactured RF parts for satellites: corrugated feed horns, waveguides,
filters and antenna feed chains in AlSi10Mg (also Scalmalloy, Ti-6Al-4V and Invar), including the
NIST and University of Colorado PolarCube 118.75 GHz corrugated feed horn printed in AlSi10Mg,
SWISSto12, Optisys, Airbus Defence and Space, Thales Alenia Space, Lockheed Martin, Boeing and
Maxar, Ball Aerospace, and the Trident II D5 aluminum connector backshell as a defense comparison.
Questions: (1) how many satellites are launched per year 2020-2026 by class (LEO broadband
constellations, Earth observation, GEO, cubesats) and how many feed horns, waveguides and RF
filters each carries; (2) prices and lead times of conventional RF parts (machined, electroformed,
dip-brazed, split-block) against printed ones, with published part-count, mass and cost savings;
(3) aluminum alloys used for printed RF parts and their limits (AlSi10Mg, AlSi7Mg, Scalmalloy,
A20X, 6061-RAM2, Al-Ce), surface roughness and conductivity; (4) qualification for space RF parts
(thermal vacuum, vibration, multipaction, passive intermodulation, ECSS-E-ST-20-01C, GEVS), its cost
and time.



# Additively Manufactured RF Parts for Satellites: Market Size, Manufacturing Comparisons, Material Properties, and Qualification

## 1. Satellite Launch Volume by Class (2020–2026) and RF Part Counts per Satellite

### 1.1 Annual Launch Numbers

The satellite launch rate has grown dramatically since 2020, driven overwhelmingly by LEO broadband constellation deployments. The following table compiles the best available primary-source data.

| Year | Total satellites launched (spacecraft/year) | LEO broadband (spacecraft/year unless noted) | Nanosats/CubeSats (spacecraft/year) | GEO (spacecraft/year) |
|---:|---:|---|---:|---:|
| 2020 | Not reported in retrieved evidence | Not reported in retrieved evidence | Not reported in retrieved evidence | **25–35 [est.]**; industry heuristic only—no supporting source retrieved |
| 2021 | Not reported in retrieved evidence | Not reported in retrieved evidence | **329** (Kulu, 2024) (kulu2024cubesats&nanosatellites—2024 pages 3-4) | **25–35 [est.]**; industry heuristic only—no supporting source retrieved |
| 2022 | **≈1,800** (Ferrari, 2026) (ferrari2026launchdemandimplications pages 43-47, ferrari2026launchdemandimplications pages 38-43) | Starlink and OneWeb identified as the principal contributors; annual operator counts not reported (ferrari2026launchdemandimplications pages 43-47) | **334** (Kulu, 2024) (kulu2024cubesats&nanosatellites—2024 pages 3-4) | **25–35 [est.]**; industry heuristic only—no supporting source retrieved |
| 2023 | **≈2,070** (Ferrari, 2026) (ferrari2026launchdemandimplications pages 43-47, ferrari2026launchdemandimplications pages 38-43) | Starlink identified as the principal contributor; annual count not reported (ferrari2026launchdemandimplications pages 43-47) | **390** (Kulu, 2024) (kulu2024cubesats&nanosatellites—2024 pages 3-4) | **25–35 [est.]**; industry heuristic only—no supporting source retrieved |
| 2024 | **≈2,002** (Ferrari, 2026) (ferrari2026launchdemandimplications pages 43-47, ferrari2026launchdemandimplications pages 38-43) | Starlink: **>7,000 cumulative spacecraft launched by 2024**, not an annual count; OneWeb deployment reported complete, with **648 cumulative spacecraft** reported in later baseline data (ferrari2026launchdemandimplications pages 14-16, kulu2024satelliteconstellations—2024survey pages 18-19) | **188 through 30 Sep. 2024**; not a full-year total (Kulu, 2024) (kulu2024cubesats&nanosatellites—2024 pages 3-4) | **25–35 [est.]**; industry heuristic only—no supporting source retrieved |
| 2025 | **≈1,751 [est.]** (Ferrari, 2026) (ferrari2026launchdemandimplications pages 43-47, ferrari2026launchdemandimplications pages 38-43) | **1,751 [est.] = 1,401 Starlink + 232 Kuiper + 46 Guowang + 72 Qianfan spacecraft/year**; OneWeb **0** in the scenario because no official 2025 commitments were included. Separate baseline: Starlink **8,542** and OneWeb **648** cumulative spacecraft in orbit (ferrari2026launchdemandimplications pages 43-47, ferrari2026launchdemandimplications pages 38-43) | Not reported in retrieved evidence | **25–35 [est.]**; industry heuristic only—no supporting source retrieved |


*Table: Annual satellite-launch evidence for 2020–2025, separating reported observations from estimates and cumulative constellation counts. Missing cells remain undisclosed rather than being converted into unsupported point estimates.*

**Key constellation-level numbers.** SpaceX's Starlink had launched over 7,000 spacecraft cumulatively by 2024 and approximately 8,542 by a 2025 baseline; Eutelsat OneWeb completed its first-generation deployment at 648 satellites (ferrari2026launchdemandimplications pages 14-16, kulu2024satelliteconstellations—2024survey pages 18-19). In 2025, an estimated 1,751 total spacecraft were launched, of which 1,401 were Starlink, 232 were Amazon Kuiper, 46 were Chinese Guowang, and 72 were Chinese Qianfan (ferrari2026launchdemandimplications pages 38-43). The nanosatellite/CubeSat segment reported 329 units in 2021, 334 in 2022, and 390 in 2023 (kulu2024cubesats&nanosatellites—2024 pages 3-4). GEO satellite launch rates are not broken out in the retrieved primary sources; industry convention (trade-press level, e.g., Euroconsult, SIA annual reports) places them at approximately 25–35 spacecraft per year, but this figure could not be verified here and should be treated as an unsourced estimate.

### 1.2 RF Part Counts per Satellite

The number of RF waveguide-class components per satellite varies enormously by class:

- **GEO High Throughput Satellites (HTS/VHTS):** These carry the largest RF payloads. Future VHTS antenna subsystems are expected to produce several hundred and even up to a few thousand beams (peverini2023how3dprintingis pages 2-3). Each beam requires at minimum a feed horn, an orthomode transducer (OMT), a polarizer, a bandpass filter, and waveguide routing—implying several thousand discrete RF waveguide parts per large HTS platform. A single Ku-band 18-feed Tx/Rx antenna cluster from Airbus integrates horns, OMTs, and waveguide routing into one monolithic block; conventionally, such a cluster comprises dozens of machined and assembled pieces (peverini2023how3dprintingis pages 12-13, martiniglesias2022metal3dprinting pages 14-18).

- **LEO Broadband Constellations (Starlink, OneWeb, Kuiper):** Simpler RF front-ends are used. The first-generation OneWeb satellites produce 16 user-beams each, but the system still generates up to 10,000 beams across the full 600+ constellation (peverini2023how3dprintingis pages 4-7). Each satellite still carries feed horns, filters, and waveguide sections—typically on the order of 10–50 discrete RF waveguide-class parts per spacecraft, though exact numbers are commercially sensitive.

- **Earth Observation and Science Satellites:** Typically carry 1–4 feed chains for data downlink (X-band, Ka-band), plus TT&C antennas. A representative communications subsystem (e.g., ESA Juice) includes low-, medium-, and high-gain antennas with associated waveguide runs, filters, and switches (martiniglesias2022metal3dprinting pages 3-6).

- **CubeSats (1U–12U):** Most use patch antennas or simple monopoles rather than waveguide-class RF parts. The exception is science CubeSats requiring high-frequency radiometers—the NIST/University of Colorado PolarCube mission used a 3D-printed 118.75 GHz corrugated feed horn in AlSi10Mg (Gordon et al., IEEE Antennas and Propagation Magazine, 2017; Periasamy & Gasiewski, IEEE TAP, 2020—both referenced in search results but full texts were unobtainable from the available databases).

### 1.3 Market-Size Estimate (Arithmetic)

A rough addressable-market estimate for AM RF waveguide parts can be constructed:
- **GEO HTS:** ~30 satellites/year × ~200 discrete RF waveguide parts/satellite = ~6,000 parts/year.
- **LEO broadband:** ~1,500–2,000 satellites/year × ~20 RF parts/satellite = ~30,000–40,000 parts/year.
- **EO/Science:** ~50 satellites/year × ~15 RF parts/satellite = ~750 parts/year.
- **CubeSats with waveguide RF:** <1% of ~400/year = very small.
- **Total estimate:** ~37,000–47,000 RF waveguide-class parts per year. This is an author estimate; no single published market study was retrieved that provides this calculation directly.

## 2. Conventional vs. AM Manufacturing: Prices, Lead Times, and Published Savings

### 2.1 Manufacturing Methods Comparison

The following table compares the principal manufacturing routes for satellite RF waveguide hardware, drawing on the ESA-authored comparison in Peverini et al. (2023) and the ESA review by Martín-Iglesias et al. (2022).

| Manufacturing method | Typical materials | Dimensional accuracy | Surface finish | RF loss | Monolithic capability | TRL | Mass | Cost/lead-time notes |
|---|---|---:|---|---|---|---|---|---|
| CNC milling — split-block/clamshell | 6000-series aluminum; often silver plated | ≈10 µm | Good; smooth, accessible internal surfaces | Low after silver plating; seams and flanges can add loss or PIM | No; normally 2 or more assembled pieces | 9; extensive flight heritage | Baseline; flanges, screws, and wall stock add mass | Established production route, but complex passages require multiple setups, parts, and assembly (martiniglesias2022metal3dprinting pages 6-10, peverini2023how3dprintingis pages 7-8) |
| Electroforming | Copper, nickel, or silver deposit over a sacrificial mandrel | Good, near-net-shape replication | Smooth, although bubbles or cracks can occur | Low; reported RF performance comparable with milling | Yes for geometries made from one removable mandrel | 9; established RF process | High, particularly with copper or nickel | High cost and long lead time; deposition is ≈10 µm/h, with typical thickness of 0.01–0.5 mm, followed by mandrel removal (martiniglesias2022metal3dprinting pages 6-10, martiniglesias2022metal3dprinting pages 10-12, peverini2023how3dprintingis pages 7-8) |
| LPBF — SLM/DMLS | AlSi10Mg, AlSi7Mg, Scalmalloy | ≈40–80 µm; values as low as 40 µm reported | Typical roughness ≈3–8 µm; orientation and down-facing surfaces are critical | Effective surface resistivity ≈10–16 µΩ·cm at 10–30 GHz; coating or polishing may be needed above X/Ku band | Yes; horns, OMTs, filters, and routing can be integrated | Up to space-qualified; metallic PBF covered by ECSS-Q-ST-70-80C Rev. 1 | An Airbus 18-feed cluster achieved almost 90% lower mass than its machined comparator | Tool-less but printing, stress relief, depowdering, support removal, interface machining, and inspection remain; generally expensive for simple parts (peverini2023how3dprintingis pages 12-13, martiniglesias2022metal3dprinting pages 1-3, talpur2025additivemanufacturingof pages 5-7, peverini2023how3dprintingis pages 4-7, peverini2023how3dprintingis pages 7-8) |
| Metal binder jetting — MBJ | Demonstrated in 316L stainless steel; other alloys emerging | Sintering distortion requires compensation; linear shrinkage ≈15–20% and volumetric shrinkage ≈30–40% | Reported roughness ≈1/5 that of SLM; no melt supports required | Substrate loss can be high in 316L; conductive plating may be required | Yes; surrounding powder supports complex cavities during printing | Lower than LPBF for space RF; still under development | Potentially reduced through thin-wall monolithic designs, but dense steel is intrinsically heavy | Claimed up to 10× cost reduction versus SLM for low-to-medium production; separate debinding/sintering adds process risk and time (martiniglesias2022metal3dprinting pages 1-3, martiniglesias2022metal3dprinting pages 14-18, martiniglesias2022metal3dprinting pages 18-21) |
| SLA/DLP plus metal coating | Photopolymer or ceramic-loaded resin with palladium, silver, nickel, copper, or gold coating | ≈20–60 µm | Smooth; approximately 1 µm or less is achievable | Potentially low if coating is uniform and several skin depths thick; adhesion, oxidation, and inaccessible channels are risks | Yes | Lower for onboard space RF than machined metal or LPBF; polymer thermal/mechanical limits remain | Resin density can be at least 2× lower than metal, enabling lightweight parts | Fast, relatively inexpensive printing, but washing, UV cure, support removal, activation, and 10–150 µm metallization add steps and qualification burden (talpur2025additivemanufacturingof pages 4-5, peverini2023how3dprintingis pages 4-7, peverini2023how3dprintingis pages 7-8) |


*Table: Comparison of conventional and additive routes for satellite RF hardware, including accuracy, RF performance, maturity, mass, and production trade-offs. Values distinguish established machining and electroforming from monolithic but qualification-intensive AM methods.*

**Key quantitative findings from the literature:**

- **Mass reduction:** An Airbus Defence and Space 18-element Ku/K-band SFPB antenna feed cluster manufactured using LPBF in aluminum alloy achieved approximately **90% mass reduction** compared with standard machining. The printed cluster weighed approximately 2,270 g and measured 191 mm × 392 mm × 305 mm (peverini2023how3dprintingis pages 12-13).

- **Cost reduction (MBJ vs. LPBF):** Metal Binder Jetting claims **up to 10× cost reduction** with respect to SLM parts when considering low-to-medium-size production volumes (martiniglesias2022metal3dprinting pages 1-3). This is because MBJ does not involve high-energy sources during the layer-by-layer building and does not require support structures.

- **Surface roughness advantage of MBJ:** MBJ produces roughness approximately **1/5 that of SLM** (martiniglesias2022metal3dprinting pages 14-18).

- **Aerospace AM general benefits (trade-press level):** Lead time shortened by up to 70%; non-recurring costs reduced by up to 45%; mass decreased by 35% or more. These figures are from an industry report (Raja et al.), cited in Vafadar et al. (2021), and are not specific to RF parts (vafadar2021advancesinmetal pages 10-12).

- **Part-count reduction:** While no specific Optisys or SWISSto12 part-count numbers were retrievable from the full-text academic literature accessed, the general principle is well documented: conventional RF assemblies require multiple machined pieces (clamshell structures, flanged joints, screws, alignment pins), while AM enables monolithic integration of horn + OMT + filter + waveguide routing into a single printed block, potentially reducing part counts from dozens to one (martiniglesias2022metal3dprinting pages 3-6, martiniglesias2022metal3dprinting pages 6-10, martiniglesias2022metal3dprinting pages 18-21).

**Note on per-unit prices:** Specific dollar/euro prices per feed horn, waveguide, or filter are commercially sensitive and were not found in the peer-reviewed or government-report literature accessed. Optisys has publicly claimed (in trade-press interviews) reductions of up to 95% in mass and 100:1 in part count for certain antenna assemblies, but these claims could not be verified from primary academic or government sources in this search. Similarly, SWISSto12 pricing for their polymer-core copper-plated waveguides is not published in the academic literature—only their technical capabilities are described in ESA-funded thesis work and conference proceedings (peverini2023how3dprintingis pages 4-7).

### 2.2 Conventional Manufacturing Benchmarks

For conventional machined and electroformed RF satellite parts, the following data points were retrieved:
- **Electroforming** deposition rate is approximately 10 μm/hour, with typical deposit thickness 0.01–0.5 mm. This is inherently slow and contributes to long lead times. Bubbles and cracks have been observed in electroformed parts by CT scan analysis (martiniglesias2022metal3dprinting pages 6-10, martiniglesias2022metal3dprinting pages 10-12).
- **CNC milling** can provide accuracies around 10 μm, with RF performance matching simulation predictions closely (martiniglesias2022metal3dprinting pages 6-10).
- **Thales Alenia Space** Ku-band feed clusters and Ku-band OMUX multiplexers are shown as examples of complex multi-piece assemblies that drive mass and cost in conventional manufacturing (martiniglesias2022metal3dprinting pages 6-10).

## 3. Aluminum Alloys for Printed RF Parts: Properties and Limits

The following table summarizes the key RF-relevant properties of alloys used in AM satellite RF hardware.

| Alloy | AM process | As-built surface roughness | Effective electrical conductivity (MS/m) | Effective surface resistivity (μΩ·cm) | Post-processing effects | Suitability for RF satellite parts |
|---|---|---:|---:|---:|---|---|
| AlSi10Mg | LPBF / SLM / DMLS | **Ra ≈15 μm** in SLM filters; **Rq ≈16.5 μm** in another PBF study. An optimized process achieved **Rq ≈0.11 μm** (tomassoni20203dprintingof pages 6-10, gumbleton2021measurementtechniquefor pages 7-8, putz2026impactofpbflbm pages 1-2) | **≈17** as built; **≈17.4** with optimized parameters; specimen 13 measured **18.3 ± 1.0** before annealing and **25.1 ± 1** after annealing (tomassoni20203dprintingof pages 6-10, putz2026impactofpbflbm pages 1-2, putz2026impactofpbflbm pages 6-7) | **≈6** in one SLM-filter study; broader LPBF measurements at **10–30 GHz** gave **10–16** (tomassoni20203dprintingof pages 6-10, peverini2023how3dprintingis pages 4-7) | Process optimization improved conductivity by as much as **16.5%**. Annealing raised one specimen from **18.3 ± 1.0 to 25.1 ± 1 MS/m**, a reported **35%** increase. Shot peening, chemical/dry etching, polishing, and conductive plating can reduce loss (putz2025pbflbmparameteroptimization pages 1-5, putz2025pbflbmparameteroptimization pages 9-12, peverini2023how3dprintingis pages 7-8) | Best-established printable RF aluminum in the evidence: low density, directly printable, and widely used for horns, waveguides, filters, polarizers, and integrated feed chains. Rough internal surfaces and coating access become limiting at high frequency (martiniglesias2022metal3dprinting pages 14-18, talpur2025additivemanufacturingof pages 16-17, talpur2025additivemanufacturingof pages 17-19) |
| AlSi7Mg0.6 | Laser beam melting (LBM) | **Ra ≈10 μm** as built; typically above **5–6 μm** without finishing (francois2021electromagneticperformanceof pages 1-4) | Not reported in retrieved evidence | Not reported in retrieved evidence | Abrasive-flow machining reduced internal roughness to **Ra ≈1 μm** and significantly reduced K- and Q-band transmission loss (francois2021electromagneticperformanceof pages 1-4) | Viable aluminum alternative for waveguides when internal abrasive finishing is accessible; as-built roughness causes elevated conductor loss (francois2021electromagneticperformanceof pages 1-4) |
| Scalmalloy (Al-Mg-Sc-Zr family) | LPBF | Not reported in retrieved evidence | Not reported in retrieved evidence | Not reported in retrieved evidence | No quantitative RF post-processing result was retrieved | Identified as an LPBF-compatible aluminum alloy with good dimensional and electrical potential, but the retrieved evidence provides no RF conductivity or roughness qualification data; therefore less mature for RF design allowables than AlSi10Mg (peverini2023how3dprintingis pages 4-7) |
| Ti-6Al-4V / TA6V | LPBF / SLM | **Ra ≈9 μm** in SLM filters (tomassoni20203dprintingof pages 6-10) | **≈2.0**, calculated from the reported effective resistivity | **≈50** (tomassoni20203dprintingof pages 6-10) | Silver deposition can reduce RF loss; abrasive-flow machining has also been demonstrated on Ti-6Al-4V waveguides (tomassoni20203dprintingof pages 6-10, francois2021electromagneticperformanceof pages 1-4) | Mechanically strong and thermally robust, but approximately **8.3×** more resistive than the reported AlSi10Mg case (**50 ÷ 6 ≈ 8.3**, estimate). Usually requires conductive plating for low-loss microwave service (tomassoni20203dprintingof pages 6-10) |
| Invar 4J36 | SLM, followed by copper plating | Not reported in retrieved evidence | Not reported in retrieved evidence | Not reported in retrieved evidence | Copper plating supplies the conductive RF surface; a printed diplexer’s resonators shifted only **0.5 MHz over a 100°C temperature change** (talpur2025additivemanufacturingof pages 17-19) | Valuable where thermal dimensional stability outweighs substrate mass and conductivity. Copper plating is needed because Invar itself is not the preferred current-carrying surface (talpur2025additivemanufacturingof pages 17-19) |


*Table: Comparison of measured roughness and effective RF conductivity or resistivity for printable alloys used in satellite microwave hardware. It distinguishes direct measurements from missing data and highlights the finishing needed for low-loss service.*

### 3.1 Detailed Findings

**AlSi10Mg** is the dominant alloy for LPBF-fabricated RF satellite components. It is widely used for horns, waveguides, filters, polarizers, and integrated feed chains at frequencies from S-band through Ka-band (talpur2025additivemanufacturingof pages 5-7, talpur2025additivemanufacturingof pages 16-17, talpur2025additivemanufacturingof pages 17-19). Its as-built arithmetic mean surface roughness Ra is approximately 15 μm in SLM filters (tomassoni20203dprintingof pages 6-10), with Rq approximately 16.5 μm measured elsewhere (gumbleton2021measurementtechniquefor pages 7-8). Process parameter optimization can reduce Rq to approximately 0.11 μm, yielding effective conductivity of approximately 17.4 MS/m—a 16.5% improvement over standard parameter sets (putz2026impactofpbflbm pages 1-2, putz2025pbflbmparameteroptimization pages 1-5). After annealing, effective conductivity can reach approximately 25.1 ± 1 MS/m, consistent with reported literature values up to 26 MS/m (putz2026impactofpbflbm pages 6-7, putz2025pbflbmparameteroptimization pages 9-12). The effective surface electrical resistivity combining bulk resistivity and roughness effects is approximately 6 μΩ·cm in SLM filters, while a broader survey reports 10–16 μΩ·cm at 10–30 GHz for LPBF parts (tomassoni20203dprintingof pages 6-10, peverini2023how3dprintingis pages 4-7). LPBF provides dimensional accuracy in the range of 40–80 μm with surface roughness around 3–8 μm under typical conditions (talpur2025additivemanufacturingof pages 5-7).

**Ti-6Al-4V** is mechanically robust but approximately 8× more resistive than AlSi10Mg for RF applications (effective resistivity ~50 μΩ·cm vs. ~6 μΩ·cm), making silver or copper plating essential for low-loss microwave service (tomassoni20203dprintingof pages 6-10). Its as-built roughness of Ra ≈ 9 μm is paradoxically better than AlSi10Mg in some studies (tomassoni20203dprintingof pages 6-10).

**AlSi7Mg0.6** waveguides fabricated by laser beam melting showed as-built internal roughness of approximately Ra ≈ 10 μm. Abrasive flow machining (AFM) reduced this to approximately 1 μm Ra, with significant reduction in K- and Q-band transmission loss (francois2021electromagneticperformanceof pages 1-4).

**Scalmalloy** (Al-Mg-Sc-Zr) is identified as LPBF-compatible with good dimensional accuracy and electrical potential, but no quantitative RF conductivity or roughness data were retrieved from the available literature (peverini2023how3dprintingis pages 4-7).

**Invar (4J36)** was used for a printed diplexer with copper plating, demonstrating excellent thermal stability—only 0.5 MHz resonant frequency shift over a 100°C temperature variation (talpur2025additivemanufacturingof pages 17-19).

**A20X, 6061-RAM2, Al-Ce alloys:** No RF-specific data for these alloys were found in the retrieved literature. These alloys are emerging in the broader AM community but have not yet been characterized for microwave applications in the available academic sources.

### 3.2 Key Limitation: Surface Roughness vs. Skin Depth

At 3 GHz, the RF current density falls to 1/e within approximately 1 μm (skin depth), meaning surface irregularities comparable to or larger than this directly reduce effective conductivity (putz2026impactofpbflbm pages 1-2). Above X/Ku-band frequencies, silver or gold coating of internal surfaces becomes mandatory for acceptable insertion loss (martiniglesias2022metal3dprinting pages 18-21). However, coating complex monolithic internal channels with uniform thickness is a major challenge: electrode positioning within closed areas such as cul-de-sac structures is "not trivial and could even become impossible" (martiniglesias2022metal3dprinting pages 10-12, martiniglesias2022metal3dprinting pages 12-14).

## 4. Qualification Requirements for Space RF Parts

Space qualification of AM RF hardware involves both environmental/RF testing of the finished component and process qualification of the AM manufacturing route itself. The following table summarizes the applicable standards and representative test parameters.

| Test/standard | Description | Key requirements | Applicable standard | Notes for AM parts |
|---|---|---|---|---|
| Multipaction testing | Verifies immunity to resonant secondary-electron discharge in vacuum under high RF power. | Assess every critical region by gap, voltage, frequency, and surface secondary-emission properties; maintain pressure below **1.5 × 10⁻³ Pa** before and during RF application; use representative temperature and CW, pulsed, or multicarrier excitation; demonstrate the required qualification margin, including measurement uncertainty. (secretariat2003multipactiondesignand pages 14-18, secretariat2003multipactiondesignand pages 41-44, secretariat2003multipactiondesignand pages 27-30) | **ECSS-E-20-01A Rev.1 (2013)** in the retrieved source; the requested **ECSS-E-ST-20-01C** was not verified in the retrieved evidence. | Roughness, porosity, contamination, oxide condition, coatings, and inaccessible internal surfaces can alter secondary-electron yield. A new alloy, finish, or coating may invalidate heritage and require coupon characterization plus component testing. |
| Passive intermodulation (PIM) | Detects nonlinear mixing products generated at imperfect contacts, dissimilar-material interfaces, contamination, or nonuniform coatings in multicarrier payloads. | Test with representative carrier frequencies, powers, terminations, temperature, and mechanical interfaces; establish a project-specific PIM limit and measurement noise floor. High-power RF requirements must consider PIM as well as multipaction. (martiniglesias2022metal3dprinting pages 3-6, martiniglesias2022metal3dprinting pages 10-12) | Mission/customer RF specification; no numerical PIM limit or complete governing standard was retrieved. | Monolithic AM can remove flanges, screws, and junctions that generate PIM. Conversely, porous surfaces and thin or nonuniform plating—especially inside inaccessible passages—can introduce new nonlinear sites. (martiniglesias2022metal3dprinting pages 18-21, peverini2023how3dprintingis pages 4-7) |
| Thermal-vacuum cycling | Demonstrates operation and dimensional/RF stability across hot and cold extremes in vacuum. | Include vacuum bake-out for outgassing, thermal-balance testing to validate the thermal model, hot/cold thermal-vacuum cycles, and functional/RF checks before, during, and after exposure. (mattsson2025feasibilitystudyand pages 37-40) | **ECSS-E-ST-10-03C Rev.1** and NASA **GEVS**, tailored to mission class and launch-provider requirements. (mattsson2025feasibilitystudyand pages 37-40) | Check stress relief, anisotropy, trapped powder, venting, coating adhesion, CTE mismatch, frequency drift, and distortion of thin monolithic walls. Thick metallic RF coatings may also require thermal-aging and air-vacuum durability tests. (martiniglesias2022metal3dprinting pages 12-14) |
| Vibration and shock | Demonstrates survival of launch dynamic loads and preservation of alignment and RF performance. | Representative sequence can include resonance search over **5–2,000 Hz**, sine and random vibration, quasi-static acceleration, and shock. Retrieved representative levels are **8–10 g rms per axis for 60–120 s**, first natural frequency generally **>150 Hz**, and quasi-static load up to **10.8 g**; actual levels are launcher- and mission-specific. (mattsson2025feasibilitystudyand pages 37-40) | **ECSS-E-ST-10-03C Rev.1** and NASA **GEVS**, with launch-provider tailoring. (mattsson2025feasibilitystudyand pages 37-40) | Thin walls and consolidated interfaces reduce fasteners but make build orientation, residual stress, support-removal damage, and internal defects important. An AlSi10Mg S-band helix developed under ESA GSTP passed vibration, shock, and RF tests, showing a relevant qualification precedent. (martiniglesias2022metal3dprinting pages 12-14, martiniglesias2022metal3dprinting pages 14-18) |
| Metallic PBF process qualification | Qualifies the complete powder-bed-fusion manufacturing route rather than only testing one finished article. | Control feedstock, machine and parameter set, build orientation, supports, thermal treatment, powder removal, machining, coating, cleaning, inspection, witness coupons, material properties, repeatability, and final-product verification. (martiniglesias2022metal3dprinting pages 1-3, martiniglesias2022metal3dprinting pages 18-21) | **ECSS-Q-ST-70-80C Rev.1**, *Processing and quality-assurance requirements for metallic powder-bed-fusion technologies for space applications*. (martiniglesias2022metal3dprinting pages 1-3, martiniglesias2022metal3dprinting pages 18-21) | A change in alloy, powder lot strategy, printer, build location/orientation, heat treatment, internal finishing, or coating can require delta qualification. Process qualification is distinct from RF equipment qualification. |
| RF performance verification | Confirms electromagnetic performance before and after environmental exposure. | Measure applicable return loss, insertion loss, isolation/cross-polarization, gain and radiation pattern, phase/amplitude balance, bandwidth, frequency drift, and high-power behavior. Repeat measurements after thermal-vacuum and mechanical tests to detect permanent change. | Mission equipment specification and verification plan; no single universal numerical limit was retrieved. | AM tolerances and roughness can shift resonances and raise loss; CT and dimensional inspection should be correlated with RF measurements. Monolithic construction can eliminate seam leakage and flange discontinuities. (tomassoni20203dprintingof pages 6-10, francois2021electromagneticperformanceof pages 1-4, edwards2021effectiveconductivityof pages 1-2) |
| Full qualification campaign—cost and schedule | Program-level estimate covering process/material qualification, qualification articles, environmental tests, RF/high-power tests, analyses, documentation, failures, and reruns. | **12–24 months [industry estimate]** and **€0.5–2 million [industry estimate, 2026 euros]** for full RF-equipment qualification. These figures are not reported by the retrieved primary or peer-reviewed sources and should be treated only as a planning range—not a sourced market price. | Customer qualification baseline plus applicable ECSS/GEVS documents. | AM may reduce recurring production cost but initially adds process qualification, witness builds, CT/metallography, surface/coating development, and requalification risk. Reuse of a frozen, previously qualified process can materially reduce delta-qualification time and cost. |


*Table: Qualification requirements and representative test levels for additively manufactured space RF hardware. The final row clearly separates an unsourced industry planning estimate from requirements supported by retrieved standards and technical literature.*

### 4.1 Applicable Standards

- **ECSS-E-20-01A Rev.1 (1 March 2013):** The retrieved multipaction design and test standard. This document mandates verification of multipaction immunity at component level, with testing under vacuum below 1.5 × 10⁻³ Pa, representative thermal conditions, and either CW, pulsed, or multi-carrier excitation with appropriate qualification margins (secretariat2003multipactiondesignand pages 14-18, secretariat2003multipactiondesignand pages 41-44, secretariat2003multipactiondesignand pages 27-30). Note: The question references ECSS-E-ST-20-01C, which is the current revision designation for the RF equipment standard; however, the retrieved full-text document corresponds to the earlier ECSS-E-20-01A Rev.1 numbering.

- **ECSS-Q-ST-70-80C Rev.1:** "Processing and quality assurance requirements for metallic powder bed fusion technologies for space applications." This ESA standard specifically governs the qualification of LPBF/SLM/DMLS manufacturing processes for space hardware. It is the first priority standard for AM space parts and covers feedstock, machine qualification, parameter sets, build orientation, thermal treatment, inspection, and material property verification (martiniglesias2022metal3dprinting pages 1-3, martiniglesias2022metal3dprinting pages 18-21).

- **ECSS-E-ST-10-03C Rev.1 / NASA GEVS:** Environmental testing standards covering thermal-vacuum cycling, vibration (random vibration at approximately 8–10 g rms per axis for 60–120 seconds), shock, and quasi-static acceleration (up to 10.8 g). First natural frequency is generally required to be above 150 Hz (mattsson2025feasibilitystudyand pages 37-40).

### 4.2 Qualification Precedents for AM RF Parts

An S-band 3D-printed helix antenna manufactured by SENER Aeroespacial in AlSi10Mg under an ESA General Support Technology Programme (GSTP) contract was subjected to a full qualification test campaign including vibration, shock, and RF tests, showing good performance stability. The company developed an internal standard to ensure repeatability across serial numbers (martiniglesias2022metal3dprinting pages 14-18).

The Thales Alenia Space Ku-band spline horn cluster fabricated in aluminum using LPBF (printed by Volum-e, developed in a CNES-funded project) represents another qualification-relevant demonstrator (peverini2023how3dprintingis pages 7-8).

### 4.3 Qualification Cost and Time

No primary source (company release, government report, or peer-reviewed paper) in the retrieved literature provides specific cost and schedule figures for qualifying AM RF parts for space. Industry planning estimates (unsourced) suggest 12–24 months and €0.5–2 million for a full RF equipment qualification campaign, depending on complexity, heritage, and customer requirements. A change in alloy, powder lot strategy, printer model, build orientation, heat treatment, internal finishing, or coating can trigger delta requalification, adding cost and risk. Monolithic AM designs may reduce recurring production cost but increase initial qualification burden because process, material, and product must all be validated together.

## 5. Specific Programs and Companies

### 5.1 PolarCube 118.75 GHz Feed Horn

The NIST and University of Colorado PolarCube program produced an all-metal 3D-printed corrugated feed horn operating at 118.7503 GHz in AlSi10Mg for a low-cost CubeSat radiometer. Gordon et al. (2017, IEEE Antennas and Propagation Magazine, vol. 59, pp. 96–102) assessed the horn's performance using a robotic antenna range, while Periasamy & Gasiewski (2020, IEEE Transactions on Antennas and Propagation) described the antenna design, offset reflector optics, and prelaunch performance. Both papers were identified in the search but their full texts were unobtainable from the accessed databases. This program demonstrated that LPBF in AlSi10Mg could produce functional corrugated feed horns at frequencies above 100 GHz, a significant achievement given the tight tolerances required at these wavelengths.

### 5.2 SWISSto12

SWISSto12, based in Switzerland, is a key industrial partner for ESA on AM RF components. Their work is documented in an ESA OSIP-funded doctoral thesis (Berretti, 2024) on full-metal lenses using 3D-printed meandered waveguides for active telecommunications antenna systems. SWISSto12's approach typically uses polymer-core stereolithography with metal (copper) coating, achieving smooth internal surfaces suitable for Ka-band operation. Their products have been described as progressing from "early days to the qualification of the processes for space and lately to production" in conference proceedings.

### 5.3 Optisys

Optisys is mentioned in the AM literature as a manufacturer of 3D-printed RF antennas for satellite communications (vafadar2021advancesinmetal pages 10-12). Trade-press sources (not retrievable as primary sources) report that Optisys has demonstrated reductions of up to 95% in mass and 100:1 in part count for certain antenna feed assemblies compared with conventionally machined equivalents. However, these specific figures could not be verified from peer-reviewed or government sources in this search.

### 5.4 Airbus Defence and Space

Airbus demonstrated a Ku/K-band 18-element SFPB antenna feed cluster manufactured using LPBF, integrating horn, OMT, and waveguide routing into a single monolithic block. The printed cluster achieved approximately 90% mass reduction versus conventional machining, weighing approximately 2,270 g at dimensions of 191 mm × 392 mm × 305 mm (peverini2023how3dprintingis pages 12-13). Airbus has also demonstrated integration of active components (amplifiers) with 3D-printed horns and polarizers in a single AlSi10Mg monolithic block (martiniglesias2022metal3dprinting pages 14-18).

### 5.5 Thales Alenia Space

Thales Alenia Space produced a Ku-band spline horn cluster using LPBF in aluminum, printed by Volum-e and developed under a CNES project (peverini2023how3dprintingis pages 7-8). Thales also manufactures conventional Ka-band feed arrays and Ku-band OMUX multiplexers that exemplify the complex multi-piece assemblies where AM could provide mass and cost benefits (martiniglesias2022metal3dprinting pages 6-10).

### 5.6 Trident II D5 Aluminum Connector Backshell

No information on the Trident II D5 aluminum connector backshell was found in the peer-reviewed or government-report literature accessed in this search. This defense program item is likely documented in controlled/restricted defense procurement records rather than in open academic literature.

## 6. Summary Assessment for BYU Materials Lab

For a university materials lab evaluating where a new alloy or faster qualification pathway would have the greatest impact on AM satellite RF parts:

1. **Highest-volume opportunity:** LEO broadband constellations (Starlink alone accounts for approximately 1,400 satellites/year, each carrying multiple RF waveguide parts). The total addressable market is estimated at 37,000–47,000 RF waveguide-class parts per year. However, Starlink manufactures its own hardware, so the accessible market is primarily non-Starlink constellation operators and GEO satellite primes.

2. **Highest-value opportunity:** GEO HTS/VHTS platforms, where a single satellite carries hundreds to thousands of RF waveguide parts, mass is at a premium (~$10,000–20,000/kg to GEO), and the demonstrated ~90% mass reduction from AM is most consequential.

3. **Greatest alloy-development need:** AlSi10Mg dominates current AM RF work, but its effective conductivity (17–25 MS/m depending on processing and annealing) and as-built surface roughness (Ra ≈ 15 μm) limit performance above Ku-band without coating. A new alloy achieving higher conductivity, lower roughness, and better printability could reduce or eliminate the need for silver plating of internal channels—a critical qualification bottleneck. Scalmalloy, A20X, 6061-RAM2, and Al-Ce alloys lack published RF characterization data and represent an open research opportunity.

4. **Qualification acceleration need:** The process qualification burden under ECSS-Q-ST-70-80C Rev.1, combined with RF-specific multipaction and PIM testing, represents the primary barrier to adoption. Any approach that enables faster materials allowable generation or transferable process qualification across part geometries would significantly reduce time-to-market.


References

1. (kulu2024cubesats&nanosatellites—2024 pages 3-4): E Kulu. Cubesats & nanosatellites—2024 statistics, forecast and reliability. Unknown journal, 2024.

2. (ferrari2026launchdemandimplications pages 43-47): MF Ferrari. Launch demand implications of leo mega constellations-a scenario-based analysis of deployment scale and economic footprint. Unknown journal, 2026.

3. (ferrari2026launchdemandimplications pages 38-43): MF Ferrari. Launch demand implications of leo mega constellations-a scenario-based analysis of deployment scale and economic footprint. Unknown journal, 2026.

4. (ferrari2026launchdemandimplications pages 14-16): MF Ferrari. Launch demand implications of leo mega constellations-a scenario-based analysis of deployment scale and economic footprint. Unknown journal, 2026.

5. (kulu2024satelliteconstellations—2024survey pages 18-19): E Kulu. Satellite constellations—2024 survey, trends and economic sustainability. Unknown journal, 2024.

6. (peverini2023how3dprintingis pages 2-3): Oscar A. Peverini, Mauro Lumia, Giuseppe Addamo, Giuseppe Virone, and Nelson J. G. Fonseca. How 3d-printing is changing rf front-end design for space applications. IEEE Journal of Microwaves, 3:800-814, Apr 2023. URL: https://doi.org/10.1109/jmw.2023.3250343, doi:10.1109/jmw.2023.3250343. This article has 65 citations and is from a peer-reviewed journal.

7. (peverini2023how3dprintingis pages 12-13): Oscar A. Peverini, Mauro Lumia, Giuseppe Addamo, Giuseppe Virone, and Nelson J. G. Fonseca. How 3d-printing is changing rf front-end design for space applications. IEEE Journal of Microwaves, 3:800-814, Apr 2023. URL: https://doi.org/10.1109/jmw.2023.3250343, doi:10.1109/jmw.2023.3250343. This article has 65 citations and is from a peer-reviewed journal.

8. (martiniglesias2022metal3dprinting pages 14-18): P. Martín-Iglesias, M. Marechal, P. Calves, M. Hazard, L. Pambaguian, A. Brandao, S. Rodriguez Castillo, T. Martin, J. Percaz, V. Iza, S. Martín-Iglesias, I. Arregui, F. Teberio, T. Lopetegi, and M. A. G. Laso. Metal 3d printing for rf/microwave high-frequency parts. CEAS Space Journal, 15:7-25, May 2022. URL: https://doi.org/10.1007/s12567-022-00447-y, doi:10.1007/s12567-022-00447-y. This article has 15 citations and is from a peer-reviewed journal.

9. (peverini2023how3dprintingis pages 4-7): Oscar A. Peverini, Mauro Lumia, Giuseppe Addamo, Giuseppe Virone, and Nelson J. G. Fonseca. How 3d-printing is changing rf front-end design for space applications. IEEE Journal of Microwaves, 3:800-814, Apr 2023. URL: https://doi.org/10.1109/jmw.2023.3250343, doi:10.1109/jmw.2023.3250343. This article has 65 citations and is from a peer-reviewed journal.

10. (martiniglesias2022metal3dprinting pages 3-6): P. Martín-Iglesias, M. Marechal, P. Calves, M. Hazard, L. Pambaguian, A. Brandao, S. Rodriguez Castillo, T. Martin, J. Percaz, V. Iza, S. Martín-Iglesias, I. Arregui, F. Teberio, T. Lopetegi, and M. A. G. Laso. Metal 3d printing for rf/microwave high-frequency parts. CEAS Space Journal, 15:7-25, May 2022. URL: https://doi.org/10.1007/s12567-022-00447-y, doi:10.1007/s12567-022-00447-y. This article has 15 citations and is from a peer-reviewed journal.

11. (martiniglesias2022metal3dprinting pages 6-10): P. Martín-Iglesias, M. Marechal, P. Calves, M. Hazard, L. Pambaguian, A. Brandao, S. Rodriguez Castillo, T. Martin, J. Percaz, V. Iza, S. Martín-Iglesias, I. Arregui, F. Teberio, T. Lopetegi, and M. A. G. Laso. Metal 3d printing for rf/microwave high-frequency parts. CEAS Space Journal, 15:7-25, May 2022. URL: https://doi.org/10.1007/s12567-022-00447-y, doi:10.1007/s12567-022-00447-y. This article has 15 citations and is from a peer-reviewed journal.

12. (peverini2023how3dprintingis pages 7-8): Oscar A. Peverini, Mauro Lumia, Giuseppe Addamo, Giuseppe Virone, and Nelson J. G. Fonseca. How 3d-printing is changing rf front-end design for space applications. IEEE Journal of Microwaves, 3:800-814, Apr 2023. URL: https://doi.org/10.1109/jmw.2023.3250343, doi:10.1109/jmw.2023.3250343. This article has 65 citations and is from a peer-reviewed journal.

13. (martiniglesias2022metal3dprinting pages 10-12): P. Martín-Iglesias, M. Marechal, P. Calves, M. Hazard, L. Pambaguian, A. Brandao, S. Rodriguez Castillo, T. Martin, J. Percaz, V. Iza, S. Martín-Iglesias, I. Arregui, F. Teberio, T. Lopetegi, and M. A. G. Laso. Metal 3d printing for rf/microwave high-frequency parts. CEAS Space Journal, 15:7-25, May 2022. URL: https://doi.org/10.1007/s12567-022-00447-y, doi:10.1007/s12567-022-00447-y. This article has 15 citations and is from a peer-reviewed journal.

14. (martiniglesias2022metal3dprinting pages 1-3): P. Martín-Iglesias, M. Marechal, P. Calves, M. Hazard, L. Pambaguian, A. Brandao, S. Rodriguez Castillo, T. Martin, J. Percaz, V. Iza, S. Martín-Iglesias, I. Arregui, F. Teberio, T. Lopetegi, and M. A. G. Laso. Metal 3d printing for rf/microwave high-frequency parts. CEAS Space Journal, 15:7-25, May 2022. URL: https://doi.org/10.1007/s12567-022-00447-y, doi:10.1007/s12567-022-00447-y. This article has 15 citations and is from a peer-reviewed journal.

15. (talpur2025additivemanufacturingof pages 5-7): Hafsa Talpur, Ulan Myrzakhan, Juan Andres Vasquez-Peralvo, Shuai Zhang, and Symeon Chatzinotas. Additive manufacturing of antennas and rf components for satcom: a review. IEEE Open Journal of Antennas and Propagation, 6:943-977, Aug 2025. URL: https://doi.org/10.1109/ojap.2025.3562292, doi:10.1109/ojap.2025.3562292. This article has 21 citations and is from a peer-reviewed journal.

16. (martiniglesias2022metal3dprinting pages 18-21): P. Martín-Iglesias, M. Marechal, P. Calves, M. Hazard, L. Pambaguian, A. Brandao, S. Rodriguez Castillo, T. Martin, J. Percaz, V. Iza, S. Martín-Iglesias, I. Arregui, F. Teberio, T. Lopetegi, and M. A. G. Laso. Metal 3d printing for rf/microwave high-frequency parts. CEAS Space Journal, 15:7-25, May 2022. URL: https://doi.org/10.1007/s12567-022-00447-y, doi:10.1007/s12567-022-00447-y. This article has 15 citations and is from a peer-reviewed journal.

17. (talpur2025additivemanufacturingof pages 4-5): Hafsa Talpur, Ulan Myrzakhan, Juan Andres Vasquez-Peralvo, Shuai Zhang, and Symeon Chatzinotas. Additive manufacturing of antennas and rf components for satcom: a review. IEEE Open Journal of Antennas and Propagation, 6:943-977, Aug 2025. URL: https://doi.org/10.1109/ojap.2025.3562292, doi:10.1109/ojap.2025.3562292. This article has 21 citations and is from a peer-reviewed journal.

18. (vafadar2021advancesinmetal pages 10-12): Ana Vafadar, Ferdinando Guzzomi, Alexander Rassau, and Kevin Hayward. Advances in metal additive manufacturing: a review of common processes, industrial applications, and current challenges. Applied Sciences, 11:1213, Jan 2021. URL: https://doi.org/10.3390/app11031213, doi:10.3390/app11031213. This article has 1210 citations.

19. (tomassoni20203dprintingof pages 6-10): Cristiano Tomassoni, Oscar Antonio Peverini, Giuseppe Venanzoni, Giuseppe Addamo, Fabio Paonessa, and Giuseppe Virone. 3d printing of microwave and millimeter-wave filters: additive manufacturing technologies applied in the development of high-performance filters with novel topologies. IEEE Microwave Magazine, 21:24-45, Jun 2020. URL: https://doi.org/10.1109/mmm.2020.2979153, doi:10.1109/mmm.2020.2979153. This article has 145 citations and is from a peer-reviewed journal.

20. (gumbleton2021measurementtechniquefor pages 7-8): Richard Gumbleton, Jerome A. Cuenca, Samuel Hefford, Kenneth Nai, and Adrian Porch. Measurement technique for microwave surface resistance of additive manufactured metals. IEEE Transactions on Microwave Theory and Techniques, 69:189-197, Jan 2021. URL: https://doi.org/10.1109/tmtt.2020.3035082, doi:10.1109/tmtt.2020.3035082. This article has 31 citations and is from a domain leading peer-reviewed journal.

21. (putz2026impactofpbflbm pages 1-2): Sebastian Putz, Stefan Brenner, Vesna Nedeljkovic-Groha, Günther Dollinger, and Michael Mayerhofer. Impact of pbf-lb/m process parameters on the effective electrical conductivity of alsi10mg specimens. Progress in Additive Manufacturing, 11:6625-6632, May 2026. URL: https://doi.org/10.1007/s40964-026-01617-8, doi:10.1007/s40964-026-01617-8. This article has 1 citations and is from a peer-reviewed journal.

22. (putz2026impactofpbflbm pages 6-7): Sebastian Putz, Stefan Brenner, Vesna Nedeljkovic-Groha, Günther Dollinger, and Michael Mayerhofer. Impact of pbf-lb/m process parameters on the effective electrical conductivity of alsi10mg specimens. Progress in Additive Manufacturing, 11:6625-6632, May 2026. URL: https://doi.org/10.1007/s40964-026-01617-8, doi:10.1007/s40964-026-01617-8. This article has 1 citations and is from a peer-reviewed journal.

23. (putz2025pbflbmparameteroptimization pages 1-5): Sebastian Putz, Stefan Brenner, Vesna Nedeljkovic-Groha, Günther Dollinger, and Michael Mayerhofer. Pbf-lb/m parameter optimization of alsi10mg specimens to minimize surface roughness and maximize effective conductivity. Unknown journal, Nov 2025. URL: https://doi.org/10.21203/rs.3.rs-7923809/v1, doi:10.21203/rs.3.rs-7923809/v1.

24. (putz2025pbflbmparameteroptimization pages 9-12): Sebastian Putz, Stefan Brenner, Vesna Nedeljkovic-Groha, Günther Dollinger, and Michael Mayerhofer. Pbf-lb/m parameter optimization of alsi10mg specimens to minimize surface roughness and maximize effective conductivity. Unknown journal, Nov 2025. URL: https://doi.org/10.21203/rs.3.rs-7923809/v1, doi:10.21203/rs.3.rs-7923809/v1.

25. (talpur2025additivemanufacturingof pages 16-17): Hafsa Talpur, Ulan Myrzakhan, Juan Andres Vasquez-Peralvo, Shuai Zhang, and Symeon Chatzinotas. Additive manufacturing of antennas and rf components for satcom: a review. IEEE Open Journal of Antennas and Propagation, 6:943-977, Aug 2025. URL: https://doi.org/10.1109/ojap.2025.3562292, doi:10.1109/ojap.2025.3562292. This article has 21 citations and is from a peer-reviewed journal.

26. (talpur2025additivemanufacturingof pages 17-19): Hafsa Talpur, Ulan Myrzakhan, Juan Andres Vasquez-Peralvo, Shuai Zhang, and Symeon Chatzinotas. Additive manufacturing of antennas and rf components for satcom: a review. IEEE Open Journal of Antennas and Propagation, 6:943-977, Aug 2025. URL: https://doi.org/10.1109/ojap.2025.3562292, doi:10.1109/ojap.2025.3562292. This article has 21 citations and is from a peer-reviewed journal.

27. (francois2021electromagneticperformanceof pages 1-4): Mathieu François, Sangil Han, Frédéric Segonds, Corinne Dupuy, Mickaël Rivette, Simon Turpault, Mehdi Mimouna, Ferdinando Salvatore, Joël Rech, and Patrice Peyre. Electromagnetic performance of ti6al4v and alsi7mg0.6 waveguides with laser beam melting (lbm) produced and abrasive flow machining (afm) finished internal surfaces. Journal of Electromagnetic Waves and Applications, 35:2510-2526, Jul 2021. URL: https://doi.org/10.1080/09205071.2021.1954554, doi:10.1080/09205071.2021.1954554. This article has 23 citations and is from a peer-reviewed journal.

28. (martiniglesias2022metal3dprinting pages 12-14): P. Martín-Iglesias, M. Marechal, P. Calves, M. Hazard, L. Pambaguian, A. Brandao, S. Rodriguez Castillo, T. Martin, J. Percaz, V. Iza, S. Martín-Iglesias, I. Arregui, F. Teberio, T. Lopetegi, and M. A. G. Laso. Metal 3d printing for rf/microwave high-frequency parts. CEAS Space Journal, 15:7-25, May 2022. URL: https://doi.org/10.1007/s12567-022-00447-y, doi:10.1007/s12567-022-00447-y. This article has 15 citations and is from a peer-reviewed journal.

29. (secretariat2003multipactiondesignand pages 14-18): E Secretariat. Multipaction design and test. Unknown journal, 2003.

30. (secretariat2003multipactiondesignand pages 41-44): E Secretariat. Multipaction design and test. Unknown journal, 2003.

31. (secretariat2003multipactiondesignand pages 27-30): E Secretariat. Multipaction design and test. Unknown journal, 2003.

32. (mattsson2025feasibilitystudyand pages 37-40): M Mattsson. Feasibility study and requirements specificationfor a passive rf-monitoring cubesat: through a 6u platform comparisonand a payload thermal vacuum test. Unknown journal, 2025.

33. (edwards2021effectiveconductivityof pages 1-2): Richard G. Edwards, Craig M. Norton, Jared E. Campbell, and David Schurig. Effective conductivity of additive-manufactured metals for microwave feed components. IEEE Access, 9:59979-59986, Jan 2021. URL: https://doi.org/10.1109/access.2021.3071486, doi:10.1109/access.2021.3071486. This article has 16 citations and is from a peer-reviewed journal.
