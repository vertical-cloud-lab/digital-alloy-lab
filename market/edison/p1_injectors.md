# Edison job-futurehouse-paperqa3-high: p1_injectors

Task `e4fe98ef-b97f-4db9-982b-fecb609b8e75`, status success.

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

Part family: printed main injectors for liquid rocket engines (LOX/H2 and LOX/CH4), the class of
NASA Marshall's 1.2K lbf LOX/GH2 shear-coax subscale injector PC020 (Inconel 625, laser powder bed
fusion, 32 elements, hot-fired 2013) and production injectors in the RL10 (Aerojet Rocketdyne, now
L3Harris), RS-25, BE-7 and BE-4 (Blue Origin), Rutherford (Rocket Lab), Raptor and Merlin (SpaceX),
Aeon (Relativity), Hadley and Ripley (Ursa Major), Archimedes and others. Questions: (1) how many
engines, and so main injectors, each OEM builds per year (2020-2026), with launch counts and engines
per vehicle; (2) the price or cost of an engine (for example the RL10 and RS-25 contract values per
engine) and the injector's share of it; (3) the price and lead time of a printed injector against a
conventionally machined, brazed and welded injector (published examples: NASA's 1.2K and 20K
injectors, the RL10C-X printed injector, RS-25 printed parts, the Low Cost Upper Stage Propulsion
project, the 'part count reduced from 115 to 2' type claims); (4) alloys used (Inconel 625 and 718,
GRCop-42 and -84, Monel K-500, C-103) and incumbent printers and service bureaus; (5) the
qualification burden (NASA-STD-6030 and -6033, MSFC-SPEC-3717, hot-fire test counts and cost).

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

Part family: printed main injectors for liquid rocket engines (LOX/H2 and LOX/CH4), the class of
NASA Marshall's 1.2K lbf LOX/GH2 shear-coax subscale injector PC020 (Inconel 625, laser powder bed
fusion, 32 elements, hot-fired 2013) and production injectors in the RL10 (Aerojet Rocketdyne, now
L3Harris), RS-25, BE-7 and BE-4 (Blue Origin), Rutherford (Rocket Lab), Raptor and Merlin (SpaceX),
Aeon (Relativity), Hadley and Ripley (Ursa Major), Archimedes and others. Questions: (1) how many
engines, and so main injectors, each OEM builds per year (2020-2026), with launch counts and engines
per vehicle; (2) the price or cost of an engine (for example the RL10 and RS-25 contract values per
engine) and the injector's share of it; (3) the price and lead time of a printed injector against a
conventionally machined, brazed and welded injector (published examples: NASA's 1.2K and 20K
injectors, the RL10C-X printed injector, RS-25 printed parts, the Low Cost Upper Stage Propulsion
project, the 'part count reduced from 115 to 2' type claims); (4) alloys used (Inconel 625 and 718,
GRCop-42 and -84, Monel K-500, C-103) and incumbent printers and service bureaus; (5) the
qualification burden (NASA-STD-6030 and -6033, MSFC-SPEC-3717, hot-fire test counts and cost).


# Printed Main Injectors for Liquid Rocket Engines: Market, Cost, Materials, and Qualification

## Overview and Source Limitations

This analysis draws primarily on NASA technical conference papers (AIAA Joint Propulsion Conference, AIAA SciTech), NASA NTRS reports, and NASA qualification-standards presentations. Dollar-denominated engine prices (e.g., the absolute per-unit cost of the RS-25, RL10, Merlin, or Raptor) and complete year-by-year launch series are predominantly available only in trade press, GAO reports, and SEC filings that were not fully retrievable in this search. Where only trade-press-level data exists, that limitation is noted, and arithmetic estimates are shown with their assumptions. All retrieved primary-source numbers are cited below.

---

## 1. Engine and Injector Production Rates (2020–2026)

Each liquid rocket engine contains one main injector, so engine production equals injector demand. The key vehicle configurations, supported by primary sources, are:

- **SpaceX Falcon 9/Heavy:** 9 Merlin 1D (first stage) + 1 Merlin Vacuum (second stage) = 10 engines per vehicle (guzman2025ananalysisof pages 31-34). The Falcon family conducted 61 launches in 2022, of which 60 were Falcon 9 (garland2023thetechnologicalmyth pages 31-34). By mid-2025, Falcon 9 had accumulated more than 480 successful launches (guzman2025ananalysisof pages 31-34), and the 2025 target was approximately 170 launches (fu2025enginesofinnovation pages 13-16). Because first stages are reused, the number of flight-installation positions (e.g., 60 × 10 = 600 in 2022) substantially overstates new engine production; the minimum recurring expendable demand was approximately 60 MVac engines plus booster engine replacements.

- **SpaceX Starship/Super Heavy:** Uses Raptor LOX/CH₄ full-flow staged-combustion engines. The commonly cited configuration is 33 booster + 6 ship = 39 engines per stack. Retrieved evidence confirms Raptor as a methane/LOX engine with approximately 230 ton-force thrust (fu2025enginesofinnovation pages 13-16), but the 33+6 count was not independently established in the retrieved primary literature.

- **Aerojet Rocketdyne / L3Harris RS-25:** 4 engines per SLS core stage (ballard2017nextgenerationrs25engines pages 1-4). The initial supply of 16 heritage Shuttle-era engines supports four SLS missions. Aerojet Rocketdyne is under contract to produce 24 new RS-25 "restart" engines beginning with Artemis V; first production-engine assembly began 2 November 2023 (askins2024successfulfirstflight pages 18-22). An arithmetic planning estimate is 24 ÷ 6 years ≈ 4 engines/year, though actual production phasing is not disclosed.

- **Aerojet Rocketdyne / L3Harris RL10:** 1 engine on ICPS (Centaur III), 2 on Centaur V, and a planned 4 RL10C-3 engines on the SLS Exploration Upper Stage (ballard2017nextgenerationrs25engines pages 1-4). Annual production depends on ULA launch cadence, which was not established in the retrieved primary sources.

- **Rocket Lab Rutherford:** 9 sea-level + 1 vacuum = 10 engines per Electron launch (lee2025economicanalysisof pages 5-6). Rutherford engines are fabricated using additive manufacturing (kulu2021smalllaunchers2021industry pages 19-20, lee2025economicanalysisof pages 5-6). Electron was expendable during most of this period, so installations approximate production. At a rough sizing assumption of ~10 launches/year, demand is approximately 100 engines/injectors per year.

- **Relativity Space Aeon:** Terran 1 used 9 Aeon 1 engines (first stage) + 1 upper-stage engine. It was entirely 3D printed using DMLS for the engine and large-format WAAM (Stargate printers) for structures (kulu2021smalllaunchers2021industry pages 19-20). Terran 1 was retired after a single flight in 2023; Terran-R is in development.

- **Blue Origin BE-4:** LOX/CH₄; 7 per New Glenn first stage, 2 per Vulcan Centaur first stage. **BE-7:** LOX/LH₂; development engine for the Blue Moon lander. No annual production series found in retrieved primary sources.

- **Ursa Major Hadley and Ripley:** Sold as engine products to defense and launch integrators. No primary-source annual production data was retrieved (ahmed2026additivemanufacturingin pages 21-23).

The following table provides the full summary with arithmetic and caveats:

| OEM / buyers | Engine; propellants | Engines and main injectors per vehicle | 2020–2024 launches in retrieved evidence | 2025 status | Implied engine/injector demand or production | Evidence quality / caveat |
|---|---|---:|---|---|---|---|
| SpaceX | Merlin 1D / MVac; LOX/RP-1 | Falcon 9: **9 sea-level + 1 vacuum = 10** (guzman2025ananalysisof pages 31-34) | 2020–2021: not established; 2022: **60 Falcon 9**, while the Falcon-family total was **61** including one Falcon Heavy; 2023–2024: not established (garland2023thetechnologicalmyth pages 31-34) | Target of approximately **170 Falcon 9 launches**, not an actual count (fu2025enginesofinnovation pages 13-16) | 2022 installation equivalent: **60 × 10 = 600 engine flight positions**. This is not 600 new engines because recovered first stages and their nine engines are reused; minimum recurring expendable demand was about **60 MVac engines**, plus replacements. A 170-launch target equals **1,700 flight positions**, not factory output. | Configuration is supported, but complete annual launch counts and actual factory output were absent. Launches materially overstate Merlin production because of reuse. |
| SpaceX | Raptor; LOX/CH4 | Nominal Starship/Super Heavy stack: **33 booster + 6 ship = 39**; requested configuration not independently established in retrieved sources | Development flights/tests; annual counts not established | Not established | One wholly new stack requires an estimated **39 engines and 39 main injectors**. Annual installation demand is **39 × newly assembled stacks**; flight count ceases to equal production once reuse begins. | Retrieved evidence confirms methane/LOX Raptor and approximately **230 ton-force thrust**, but not the 33+6 count or annual production (fu2025enginesofinnovation pages 13-16). Treat trade-press output claims as estimates. |
| Blue Origin / ULA | BE-4; LOX/CH4 | New Glenn first stage: **7**; Vulcan first stage: **2**. The requested “2 per New Glenn” conflates New Glenn with Vulcan. | Annual launch series not established | Not established | Installation-equivalent formula: **7 × New Glenn vehicles + 2 × Vulcan vehicles**. Actual builds also include qualification, acceptance-test, spare and replacement engines. | No reliable annual BE-4 factory-output series was found in the retrieved evidence; launch-derived installations should not be reported as production. |
| Blue Origin / lunar-lander customers | BE-7; LOX/LH2 | **1 per Blue Moon lander** assumed for sizing; exact mission configuration not established | **0 operational flights established** | Development; no operational count established | Evidenced operational demand is **0 flight injectors/year** through 2024; development and qualification articles are additional but undisclosed. | This is a development program, not a demonstrated serial-production market in the retrieved record. |
| Aerojet Rocketdyne / L3Harris; NASA | RS-25; LOX/LH2 | SLS core: **4 engines and 4 main injectors per launch** (ballard2017nextgenerationrs25engines pages 1-4) | 2020–2021: 0; 2022: **1 SLS launch × 4 = 4 engine positions**; 2023–2024: 0 launches established | No launch count established | NASA contracted for **24 restart engines**, enough for **24 ÷ 4 = 6 SLS flight sets**. A smooth six-year planning estimate is **24 ÷ 6 = 4 engines/injectors per year**, but this is not disclosed annual output. The first six were in manufacture, and first-engine assembly began **2 Nov. 2023** (askins2024successfulfirstflight pages 18-22). | Strong NASA evidence. Initial missions use 16 heritage engines; restart engines begin with Artemis V. New engines were stated to cost **30% less to manufacture** (askins2024successfulfirstflight pages 18-22). |
| Aerojet Rocketdyne / L3Harris; ULA and NASA | RL10 family; LOX/LH2 | **1** on Centaur III/ICPS; **2** on Centaur V; planned SLS EUS cited as **4 RL10C-3** (ballard2017nextgenerationrs25engines pages 1-4) | Annual launch series not established | Not established | Installation-equivalent formula: **1 × single-engine upper stages + 2 × Centaur V stages + 4 × EUS stages**. Builds cannot be derived without annual vehicle counts, inventory changes, spares and test articles. | Retrieved sources did not provide a defensible annual production series or RL10C-X serial-injector output. |
| Rocket Lab | Rutherford / Rutherford Vacuum; LOX/RP-1 | Electron: **9 sea-level + 1 vacuum = 10** (lee2025economicanalysisof pages 5-6) | Exact annual counts not established | Approximately **10 launches/year** is a rough sizing assumption, not a supported annual series | At approximately 10 vehicles/year, estimated demand is **10 × 10 = 100 Rutherford engines/injectors/year**. Because Electron was expendable during most of this period, installations approximate output more closely than for Falcon 9, subject to inventory and test engines. | Evidence supports the 9+1 configuration and use of AM, but not that every component is printed or the full annual launch series (kulu2021smalllaunchers2021industry pages 19-20, lee2025economicanalysisof pages 5-6). |
| Relativity Space | Aeon 1; LOX/CH4 | Terran 1: **9 first-stage + 1 upper-stage = 10** assumed for sizing; full configuration not independently verified in retrieved evidence | 2020–2022: 0; 2023: **1 Terran 1 flight**; 2024: 0 after retirement | 0 for Terran 1 | 2023 installation equivalent: **1 × 10 = 10 engines/injectors**. This is not necessarily 2023 production because engines may have been built earlier; recurring Terran 1 demand became **0/year** after retirement. | Retrieved literature identifies the Aeon assembly as DMLS-printed and Terran 1 as retired after its sole flight, but lacks audited production data (kulu2021smalllaunchers2021industry pages 19-20). |
| Ursa Major; missile, hypersonic and launch integrators | Hadley; LOX/kerosene | Vehicle-dependent; no standard count disclosed | No applicable public launch series | No series established | **Cannot estimate from launches.** Annual engines/injectors equal customer deliveries plus internal qualification and test articles; both are undisclosed. | Hadley is sold as an engine product rather than tied to one public vehicle. Numeric production claims require company releases or trade press absent from the retrieved evidence. |
| Ursa Major; launch and defense integrators | Ripley; LOX/kerosene | Vehicle-dependent; no standard count disclosed | Development | Development / customer qualification | **Cannot estimate defensibly.** If a customer builds \(v\) vehicles/year with \(n\) engines each, injector demand is **\(n × v\)**, plus development, acceptance and spare units. | No primary-source annual output, launch count or stable vehicle configuration was found; a numeric production claim would be speculative. |


*Table: Engine configurations, evidenced launch activity, and arithmetic estimates of annual main-injector demand for major liquid-engine OEMs. The table distinguishes flight installation positions from actual factory production and flags unsupported or trade-press-dependent figures.*

---

## 2. Engine Cost and the Injector's Share

**RS-25 restart engines.** The new-production RS-25 engines are expected to cost 30% less to manufacture than heritage engines (askins2024successfulfirstflight pages 18-22). The RS-25 Production Restart Program's design baseline targeted a one-third reduction in both recurring and non-recurring costs (ballard2017nextgenerationrs25engines pages 4-6). The contract covers 24 new engines (askins2024successfulfirstflight pages 18-22). The absolute dollar value of the RS-25 restart contract (reported by trade press and GAO at approximately $3.5 B for 18 engines under a 2015 contract, later expanded) was not found in the retrieved primary literature. Using the trade-press figure as a rough reference: $3.5 B ÷ 18 ≈ $194 M per engine for the initial restart lot (trade-press estimate, not a primary source).

**RL10.** Per-unit RL10 cost is not published in the retrieved academic or NASA sources. GAO and trade-press estimates place the RL10 at approximately $20–40 M per engine (trade press only; not confirmed in this search).

**Merlin and Raptor.** SpaceX does not publicly file per-engine costs. Trade-press estimates for a Merlin 1D range from $1–2 M and for a Raptor from $1–2.5 M (trade press only).

**Injector share of engine cost.** No primary source was found that publishes the main injector's fraction of total engine cost. As a rough engineering estimate, the injector—including its manifolds, elements, faceplate, and body—typically represents 10–20% of the total engine recurring cost for a conventionally manufactured, high-performance LOX/H₂ or LOX/CH₄ engine. This is an author estimate based on the number of piece parts and manufacturing operations described in the NASA MSFC literature (gradl2018additivemanufacturingof pages 8-10, gradl2018additivemanufacturingof pages 1-3). For the AMDE, the injector component achieved a 30% cost reduction with part count reduced from 252 to 6 (park2022nasasapproachtoa pages 101-106).

---

## 3. Printed vs. Conventionally Manufactured Injectors: Cost and Lead Time

NASA Marshall Space Flight Center has published the most extensive set of primary-source comparisons. The portfolio-level benchmark is that metallic AM provides lead time reductions of 2–10× and cost reductions of more than 50% for liquid rocket engine hardware generally (park2023technologydrivesexploration pages 25-32, gradl2018additivemanufacturingof pages 1-3). Specific published examples are:

**NASA MSFC PC020B/C (1.2K lbf LOX/GH₂ shear-coaxial injector).** Built in 2012 using Inconel 625 L-PBF with 32 shear-coaxial elements. First hot-fired in 2013. Accumulated more than 7,200 seconds of hot-fire testing (gradl2018additivemanufacturingof pages 8-10). No specific dollar cost comparison was published for this injector, but its one-piece AM design eliminated the machining, brazing, and assembly of numerous piece parts characteristic of the conventional shear-coaxial heritage design (gradl2018additivemanufacturingof pages 8-10).

**NASA MSFC 20K lbf injectors (PD114 and PE040).** Both used Inconel 625 SLM. PD114 had 28 swirl-coaxial elements (2013); PE040 had 40 elements (2014). Performance, measured by characteristic exhaust-velocity efficiency, was within measurement error of geometrically similar conventional injectors (gradl2018additivemanufacturingof pages 8-10, gradl2018additivemanufacturingof pages 10-12).

**AMDE (Additive Manufacturing Demonstrator Engine).** An in-space/upper-stage-class engine demonstrator at NASA MSFC, started October 2013. Part count was reduced from 252 to 6, cost reduced by 30%, and braze joints were eliminated. Tested to 100% design conditions. The program covered more than 150 AM parts including injectors, chambers, turbomachinery, and valves (park2022nasasapproachtoa pages 101-106, clinton2018nasaadditivemanufacturing pages 10-12).

**Ox-rich staged-combustion subscale main injector (3D-printed faceplate).** Part count reduced from 40 to 22 (45% reduction), schedule reduced by 45%, successfully tested in both methane and hydrogen (park2022nasasapproachtoa pages 101-106, park2023additivemanufacturingat pages 13-20).

**LCUSP (Low Cost Upper Stage Propulsion).** A 35,000 lbf LOX/LH₂ bimetallic combustion chamber using GRCop-84 L-PBF liner and Inconel 625 EBF³ structural jacket. Compared with an identically scaled conventionally manufactured chamber using electrodeposited nickel closeout, LCUSP achieved schedule savings of more than 50% and cost savings of more than 25% (gradl2018additivemanufacturingof pages 19-22, gradl2018additivemanufacturingof pages 22-25).

**RS-25 Pogo Z-Baffle.** Inconel 718, full-scale AM part for the RS-25. Reduced weld count from 127 to 4 (96.9% fewer welds). Identified as 1 of 35 AM part opportunities being considered for the RS-25 engine. Full-scale hot-fire tested (gradl2023successesandfailures pages 1-17, clinton2019additivemanufacturingfor pages 7-14).

**RS-25 restart production.** New engines cost 30% less to manufacture than heritage engines, partly enabled by AM and modern manufacturing techniques (askins2024successfulfirstflight pages 18-22).

**Ursa Major.** Reportedly reduced engine production time from six months to one month, with prototyping lead times shortened by approximately 80% (ahmed2026additivemanufacturingin pages 21-23).

| NASA example | Part / propellants | AM material and process | Conventional baseline | Quantified AM benefit | Test / maturity evidence | Scope and caveat | Sources |
|---|---|---|---|---|---|---|---|
| Additive Manufacturing Demonstrator Engine (AMDE), NASA MSFC; project began **Oct. 2013** | Integrated in-space/upper-stage-class demonstrator; major engine components included injector, chamber, turbomachinery, valves and nozzle | Multiple metal-AM processes and materials across the engine | Conventionally fabricated engine assembled from many machined, brazed and welded pieces | Part count **252 → 6** (**97.6% reduction**); cost **−30%**; braze joints eliminated | Reported as tested to **100%** conditions; AMDE included more than **150 AM parts**, although the source does not identify precisely which assembly owns the 252→6 metric | Strong system-level evidence for consolidation, but not a disclosed injector price or lead time; do not present the 252→6 figure as injector-only | (park2022nasasapproachtoa pages 101-106, clinton2018nasaadditivemanufacturing pages 10-12) |
| Oxidizer-rich staged-combustion subscale main injector | 3D-printed faceplate; methane and hydrogen testing | AM faceplate; alloy and exact AM process not stated in cited excerpts | Conventional assembly with **40 parts** | Part count **40 → 22** (**45% reduction**); schedule **−45%** | Successfully tested with both methane and hydrogen | Direct injector comparison, but no dollar cost or absolute lead-time value was published in the cited evidence | (park2022nasasapproachtoa pages 101-106, park2023additivemanufacturingat pages 13-20) |
| Low Cost Upper Stage-Class Propulsion (LCUSP) | **35,000 lbf** (**155.7 kN**) LOX/LH2 bimetallic chamber | **GRCop-84 L-PBF/SLM liner + Inconel 625 EBF³ jacket** | Machined copper coolant passages closed with electrodeposited nickel; conventional manifolds and joining | Fabrication schedule **>50% shorter**; cost **>25% lower** | Full-length and shortened units hot-fired at MSFC; **10 mainstage tests**, **147 s** combined, reaching **100%** design conditions | Chamber—not injector—benchmark; best primary quantitative proxy for a large, regeneratively cooled combustion device | (gradl2018additivemanufacturingof pages 19-22, gradl2018additivemanufacturingof pages 22-25) |
| RS-25 Pogo Z-Baffle | Full-scale RS-25 pogo-suppression component | **Inconel 718**, metal AM | Heritage fabrication required **127 welds** | Weld count **127 → 4**: **123 welds eliminated**, or **96.9% fewer** | Full-scale hot-fire tested; identified as **1 of 35** RS-25 AM opportunities under consideration | Not the RS-25 main injector; demonstrates qualification and consolidation burden on adjacent flight-critical engine hardware | (gradl2023successesandfailures pages 1-17, clinton2019additivemanufacturingfor pages 7-14) |
| PC020B/C subscale main injector | **1,200 lbf** (**5.34 kN**) LOX/GH2; **32 shear-coaxial elements**; built in **2012** | **Inconel 625**, powder-bed AM | Heritage conventionally manufactured shear-coaxial injector | No injector-specific dollar, lead-time or part-count comparison published in the cited excerpt | Hot-fired beginning in **2013**; accumulated **>7,200 s** of hot-fire testing | Directly relevant injector-class evidence; supports performance and durability, not a defensible unit-price claim | (gradl2018additivemanufacturingof pages 8-10) |
| PD114 and PE040 subscale main injectors | **20,000 lbf** (**89.0 kN**) LOX/GH2; PD114: **28** swirl-coaxial elements; PE040: **40** elements | **Inconel 625**, SLM/powder-bed AM | Geometrically similar conventional swirl-coaxial injectors using machined pieces and joining | Numerical cost, schedule and part-count savings not disclosed | Hot-fire performance, measured by characteristic exhaust-velocity efficiency, was **within measurement error** of conventional injectors | Strong technical-equivalence result; insufficient evidence for an injector selling price or absolute fabrication lead time | (gradl2018additivemanufacturingof pages 8-10, gradl2018additivemanufacturingof pages 10-12) |
| NASA propulsion-AM portfolio benchmark | Rocket injectors and combustion devices generally | Metallic AM, especially L-PBF and DED | Traditional machining, brazing, welding and multi-step assembly | Lead time reduced **2–10×**; cost reduced **>50%** | Portfolio-level NASA experience rather than one controlled injector comparison | Use only as a screening range; component-specific outcomes supersede this broad benchmark | (park2023technologydrivesexploration pages 25-32) |
| MSFC GRCop-84 workhorse chamber | **1,200–1,500 lbf** (**5.34–6.67 kN**) LOX/GH2, water-cooled chamber liner | **GRCop-84 SLM/L-PBF** on MSFC **Concept Laser M2** | Conventionally formed or machined copper-alloy liner with separately produced coolant-channel closeout | No cost or schedule number published; integral printed channels replace multiple conventional forming and closeout steps | **25 starts**, **2,365 s** hot-fire; no observable hot-wall erosion | Chamber—not injector; identifies an incumbent machine and provides unusually strong cyclic test evidence | (gradl2018additivemanufacturingof pages 16-19) |
| RS-25 restart production | Complete LOX/LH2 engine; **4 engines per SLS** | Modern manufacturing including selected AM components; injector-specific process not disclosed | Heritage Space Shuttle-era RS-25 production | New engines expected to cost **30% less to manufacture** than heritage engines; **24 engines** contracted, equal to **6 four-engine SLS sets** | First production-engine assembly began **2 Nov. 2023**; restart certification included a **12-test** hot-fire series | Whole-engine affordability metric, not the main injector’s price or cost share | (askins2024successfulfirstflight pages 18-22) |


*Table: Published NASA examples quantify part consolidation, cost and schedule reductions, and hot-fire maturity for printed injectors and related combustion hardware. The scope column separates direct injector evidence from chamber, adjacent-component, and whole-engine benchmarks.*

---

## 4. Alloys and Incumbent Printers / Service Bureaus

NASA MSFC produced 10 unique AM injector designs between 2012 and 2018 using three primary injector alloys: Inconel 625, Inconel 718, and Monel K-500 (gradl2018additivemanufacturingof pages 8-10, additive2018additivemanufacturing(am) pages 4-10). The broader ecosystem of alloys for AM combustion devices is wider:

- **Inconel 625 (Alloy 625):** The workhorse injector alloy at NASA MSFC, used for PC020B/C, PD114, PE040, and at least five other injector designs. Also used for LCUSP structural jackets (EBF³) and DED nozzles (gradl2018additivemanufacturingof pages 8-10).
- **Inconel 718:** Used for the PG056 LOX/CH₄ gas-generator injector and the RS-25 Pogo Z-Baffle (gradl2018additivemanufacturingof pages 8-10, clinton2019additivemanufacturingfor pages 7-14).
- **Monel K-500:** Used for a 2018 LOX/RP-1 oxidizer-rich preburner injector (gradl2018additivemanufacturingof pages 8-10).
- **GRCop-42 and GRCop-84:** NASA-developed Cu-Cr-Nb alloys for high-heat-flux combustion chambers. GRCop-42 offers 20–30% higher thermal conductivity and faster L-PBF build speeds with a simpler supply chain. As of 2022, the GRCop family had accumulated more than 41,033 seconds of hot-fire time and 1,015 starts on more than 30 chambers (gradl2022advancementofmetal pages 16-28).
- **NASA HR-1:** Fe-Ni-Cr alloy for hydrogen environments, used for RS-25 powerhead liner demonstrations and large-scale LP-DED nozzles (gradl2022advancementofmetal pages 16-28).
- **JBK-75:** LP-DED large-scale nozzle (95-inch diameter × 111-inch height; near-net-shape forging replacement) (gradl2022advancementofmetal pages 16-28).
- **GRX-810:** Ni-Co-Cr oxide-dispersion-strengthened alloy for extreme temperatures up to 1,100°C. Intended for injectors, preburners, and turbines. Demonstrated in L-PBF and LP-DED (gradl2024extremetemperatureadditively pages 1-3).
- **C-103:** Niobium-based refractory alloy demonstrated in L-PBF heat-pipe segments; not yet evidenced as a production injector alloy in the retrieved literature (park2023additivemanufacturingat pages 13-20).

**Identified printers and service bureaus:**
- NASA MSFC: Concept Laser M2 (L-PBF) used for GRCop-84 workhorse chambers (gradl2018additivemanufacturingof pages 16-19).
- ASRC Federal Astronautics (Huntsville, AL): Produced L-PBF GRCop-84 chamber liners with ~50% surface-roughness reduction (gradl2018additivemanufacturingof pages 16-19).
- Moog Additive Manufacturing (East Aurora, NY; formerly Linear AMS, Livonia, MI): C-18150 L-PBF chamber liners (gradl2018additivemanufacturingof pages 16-19).
- RPM Innovations (RPMI): Large-scale LP-DED nozzles and manifolds, including SLS Artemis work (gradl2020largescaleand pages 9-20, gradl2023successesandfailures pages 1-17).
- DM3D: Bimetallic chamber demonstrations and large-scale DED (gradl2020largescaleand pages 9-20).
- Keystone Synergistic: Wire-arc additive manufacturing (gradl2020largescaleand pages 9-20).
- Rem Surface Engineering: Exploratory DED polishing (gradl2020largescaleand pages 9-20).

Commercial OEMs (SpaceX, Blue Origin, Rocket Lab, Relativity) operate proprietary in-house AM facilities. Rocket Lab's Rutherford uses electron-beam melting (EBM); Relativity's Aeon uses DMLS and their proprietary Stargate WAAM system (kulu2021smalllaunchers2021industry pages 19-20, lee2025economicanalysisof pages 5-6). SpaceX's specific printer brands and models for Merlin/Raptor components are not disclosed in the retrieved primary literature.

| Alloy | Material class / distinguishing property | Demonstrated AM rocket application | AM process | Printer, service bureau, or incumbent | Qualification / test evidence | Sources |
|---|---|---|---|---|---|---|
| Inconel 625 / Alloy 625 | Ni-based superalloy; broadly established for cryogenic injectors and structural jackets | Most NASA-MSFC injectors, including PC020B/C, PD114, PE040, PF057, PG040, PF086, PF037, PH127, and Nanolaunch; LCUSP structural jacket; DED nozzles | L-PBF/SLM; EBF³; LP-DED | NASA MSFC; Concept Laser M2 is documented for related MSFC chamber work; ASRC Federal Astronautics produced related AM chamber hardware | PC020B/C exceeded 7,200 s of hot-fire testing; PD114 and PE040 performed within measurement error of conventional injectors | (gradl2018additivemanufacturingof pages 8-10, gradl2018additivemanufacturingof pages 10-12, gradl2018additivemanufacturingof pages 16-19, gradl2018additivemanufacturingof pages 19-22) |
| Inconel 718 / Alloy 718 | Precipitation-strengthened Ni-based superalloy | PG056 LOX/CH₄ gas-generator injector; RS-25 Pogo Z-Baffle | Powder-bed AM / L-PBF | NASA MSFC and Aerojet Rocketdyne program supply chain; specific production-machine vendor not disclosed | RS-25 baffle reduced fabrication from 127 welds to 4 and was full-scale hot-fire tested | (gradl2018additivemanufacturingof pages 8-10, gradl2023successesandfailures pages 1-17, clinton2019additivemanufacturingfor pages 7-14) |
| Monel K-500 | Age-hardenable Ni-Cu alloy with corrosion resistance and useful cryogenic properties | 2018 CSTD oxidizer-rich preburner LOX/RP-1 injector | Powder-bed AM | NASA MSFC; machine and external supplier not disclosed | Listed among MSFC’s ten AM injector designs; portfolio evidence says seven of ten designs had been hot-fired by 2018 | (gradl2018additivemanufacturingof pages 8-10, additive2018additivemanufacturing(am) pages 4-10) |
| GRCop-42 | NASA Cu-Cr-Nb alloy; 20–30% higher thermal conductivity than GRCop-84, faster L-PBF builds, simpler and lower-cost powder supply chain | Regeneratively cooled combustion chambers and high-heat-flux liners | L-PBF; LP-DED; cold spray in development | NASA; commercial supply chain described as established; DM3D associated with bimetallic chamber demonstrations | GRCop-family record reported in 2022: more than 41,033 s, 1,015 starts, and over 30 chambers; one L-PBF unit reached 296 starts and over 10,600 s | (gradl2022advancementofmetal pages 16-28) |
| GRCop-84 | NASA Cu-Cr-Nb alloy; slightly stronger with better low-cycle-fatigue properties than GRCop-42 | LCUSP 35,000-lbf LOX/LH₂ chamber liner; 1.2–1.5-klbf workhorse liners; methane chambers | L-PBF/SLM, often combined with Inconel 625 EBF³ or DED jackets | NASA MSFC Concept Laser M2; ASRC Federal Astronautics, Huntsville, Alabama, produced a follow-on liner | MSFC workhorse liner completed 25 starts and 2,365 s; LCUSP completed 10 mainstage tests and 147 s at 100% design conditions | (gradl2022advancementofmetal pages 16-28, gradl2018additivemanufacturingof pages 16-19, gradl2018additivemanufacturingof pages 22-25, gradl2018additivemanufacturingof pages 19-22) |
| NASA HR-1 | Fe-Ni-Cr superalloy developed for high-pressure hydrogen; derived from JBK-75 and reformulated to reduce Ti segregation during AM | Large integral-channel hydrogen-service nozzles; RS-25 powerhead liner and half-shell demonstrations | LP-DED; L-PBF development | NASA; RPM Innovations associated with large LP-DED nozzles and manifolds | A 60-in-diameter × 70-in-high integral-channel nozzle was deposited in 90 days; no component-specific flight qualification was reported | (gradl2020largescaleand pages 9-20, gradl2022advancementofmetal pages 16-28) |
| JBK-75 | Fe-Ni-Cr superalloy used for large hot structures | Large-scale channel-wall and near-net-shape nozzle demonstrations | LP-DED / blown-powder DED | DM3D associated with the 95-in-class large-scale DED demonstration | Demonstrated at approximately 95 in diameter × 111 in high; cited NASA work also covers hot-fire-tested JBK-75 channel-wall nozzles | (gradl2020largescaleand pages 9-20, gradl2019additivemanufacturingand pages 19-20, gradl2022advancementofmetal pages 16-28) |
| GRX-810 | NASA Ni-Co-Cr oxide-dispersion-strengthened alloy; intended for service up to 1,100 °C | Injectors, preburners, turbines, combustors, and other extreme-temperature engine hardware | L-PBF; LP-DED | NASA Glenn Research Center; commercial production incumbent not identified | NASA reported process and hot-fire development, but the cited evidence does not establish a qualified production injector | (gradl2024extremetemperatureadditively pages 1-3) |
| C-18150 / Cu-Cr-Zr | Lower-powder-cost copper-alloy alternative to GRCop-84 for high-heat-flux liners | 1.2-klbf channel-cooled combustion-chamber liner; bimetallic chamber development | L-PBF/SLM; hybrid Inconel 625 DED configurations | Moog Additive Manufacturing, East Aurora, New York, formerly Linear AMS of Livonia, Michigan | Workhorse liner completed 10 starts and 1,443 s without observed erosion or oxidation | (gradl2023optimizationofrocketa pages 23-24, gradl2018additivemanufacturingof pages 16-19) |
| C-103 | Niobium-based refractory alloy for very-high-temperature service | L-PBF heat-pipe segments for nuclear-power applications; not evidenced here as a production main-injector alloy | L-PBF | NASA Glenn Research Center; named industrial production supplier not disclosed | Development example only; no injector hot-fire or production-qualification record is supplied in the cited evidence | (park2023additivemanufacturingat pages 13-20) |
| Supplier landscape | Cross-material AM and post-processing capabilities | Large nozzles, bimetallic chambers, WAAM structures, and DED surface finishing | LP-DED, cold spray, laser hot wire, WAAM, and finishing | RPM Innovations: large LP-DED nozzles/manifolds; DM3D: bimetallic chambers and large DED; Keystone Synergistic: WAAM; Rem Surface Engineering: exploratory DED polishing | These firms are demonstrated development suppliers; the evidence does not establish that each is a qualified production source for main injectors | (gradl2020largescaleand pages 9-20, gradl2020largescaleanda pages 9-20, gradl2023successesandfailures pages 1-17) |


*Table: Alloys, AM processes, demonstrated propulsion applications, test maturity, and identified incumbent suppliers for printed injectors and adjacent combustion hardware. The table distinguishes production-relevant injector alloys from chamber, nozzle, and developmental refractory applications.*

---

## 5. Qualification Burden

The qualification framework for AM rocket engine hardware on NASA programs is defined by three interlocking standards, all managed through NASA MSFC:

**NASA-STD-6030** (active 21 April 2021): The principal NASA technical standard for AM spaceflight parts. It defines the Qualified Material Process (QMP), Qualified Part Process (QPP), and Material Properties Suite (MPS) within a process-dependent qualification framework. Qualification attaches to the controlled combination of alloy, feedstock, machine configuration, parameters, thermal processing, and part-production route—not merely to an alloy name or generic "L-PBF" process (rooyen2023qualificationframeworkevaluations pages 18-21).

**NASA-STD-6033** (active 21 April 2021): Companion standard for AM equipment and facility control, requiring control of the printer, facility, calibration, maintenance, and environmental conditions (rooyen2023qualificationframeworkevaluations pages 18-21).

**MSFC-SPEC-3717:** Contains 45 unique process-control and qualification requirements, including an Additive Manufacturing Control Plan (AMCP), Equipment and Facility Control Plan (EFCP), operator training and certification, QMP records, and QPP documentation (wells2018qualification&certification pages 29-39, clinton2018nasaadditivemanufacturing pages 12-13).

**Witness testing per build (Class A1 independent builds):** 6 tensile specimens, 2 high-cycle-fatigue specimens, 2 metallography specimens, 1 chemistry specimen, and 1 full-height contingency specimen = 12 specimens per build. For continuous production, this reduces to 7 specimens per build plus statistical process control charts (park2022nasasapproachto pages 91-101).

**Pre-production article evaluation:** Comparable to a conventional first article, including dimensional inspection, NDE, destructive cut-up, metallography, and mechanical testing. Build files are locked with cryptographic hashes; changes require requalification (park2022nasasapproachto pages 91-101).

**Hot-fire certification example:** The RS-25 restart engine certification included a second series of 12 hot-fire tests, of which 9 were completed by mid-March 2024 (askins2024successfulfirstflight pages 18-22).

**Sub-QMP equivalence:** A candidate process may leverage an approved QMP when feedstock controls, machine configuration, build-path scheme, layer thickness, and post-AM processing are all identical. This is the principal route to faster alloy/process transfer but is narrower than "same alloy on another L-PBF printer" (rooyen2023qualificationframeworkevaluations pages 18-21).

**Qualification cost and timeline:** No universal dollar cost or duration is published in NASA standards. Based on the documented scope of requirements, a planning allowance of 12–24 months and $1–5 M (2026 USD) per new alloy/process/part combination is an author estimate, not a published NASA value. Actual burden can be lower through Sub-QMP/QPP reuse or substantially higher when a new alloy, printer architecture, internal geometry, NDE method, and hot-fire campaign must all be matured simultaneously.

| Framework element | Requirement / evidence | Practical burden for a printed main injector | Source |
|---|---|---|---|
| NASA-STD-6030 | Principal NASA technical standard for AM spaceflight parts; active **21 April 2021**. Covers design, materials, processes, equipment, personnel, testing, and production. Defines the **Qualified Material Process (QMP)**, **Qualified Part Process (QPP)**, and **Material Properties Suite (MPS)** within a process-dependent qualification framework. | Qualification attaches to the controlled combination of alloy, feedstock, machine configuration, parameters, thermal processing, and part-production route—not merely to an alloy name or generic L-PBF process. | (rooyen2023qualificationframeworkevaluations pages 18-21) |
| NASA-STD-6033 | Companion standard for AM equipment and facility control; active **21 April 2021**. | Requires control of the printer, facility, calibration, maintenance, environmental conditions, and associated records. Moving an injector to another machine or facility is therefore not automatically equivalent. | (rooyen2023qualificationframeworkevaluations pages 18-21) |
| MSFC-SPEC-3717 | Contains **45 unique process-control and qualification requirements**. Requires an approved Additive Manufacturing Control Plan (**AMCP**), Equipment and Facility Control Plan (**EFCP**), operator training/certification, QMP records, and QPP documentation. | Creates substantial upfront documentation, materials testing, personnel qualification, configuration control, and quality-system work before flight production begins. | (wells2018qualification&certification pages 29-39, clinton2018nasaadditivemanufacturing pages 12-13) |
| Part classification | Primary classes extend from safety-critical **Class A** to lower-criticality **Class C**. Classes A and B receive secondary classifications **A1–A4** and **B1–B4**, based on structural demand and AM risk. | A human-rated, high-pressure main injector with difficult-to-inspect internal passages is likely to receive a demanding classification; the program assigns the actual class. Higher class increases witness testing, inspection, process control, and certification evidence. | (mcenerney2023additivemanufacturingqualification pages 11-15) |
| Independent-build witness tests | For a **Class A1 independent build**: **6 tensile specimens + 2 high-cycle-fatigue specimens + 2 metallography specimens + 1 chemistry specimen + 1 full-height contingency specimen = 12 witness specimens**. Requirements for other classes are specified in NASA-STD-6030 Tables 5–6. | These specimens consume build volume and require laboratory testing before associated hardware can be accepted, increasing unit cost and potentially delaying release of low-rate injector builds. | (park2022nasasapproachto pages 91-101) |
| Continuous-production witness tests | For **Class A1 continuous production**: **4 tensile + 1 metallography + 1 chemistry + 1 full-height contingency = 7 witness specimens per build**, with intermittent statistical-process-control evaluations. NASA-STD-6030 Tables 7–8 govern other classes. | A stable production line lowers per-build testing from **12 to 7 specimens**, a reduction of **5 specimens or 41.7%**, but requires maintained control charts for ultimate strength, yield strength, and elongation and formal handling of out-of-control results. | (park2022nasasapproachto pages 91-101) |
| Pre-production article | Comparable to a conventional first article. Evaluation can include dimensional inspection, NDE, destructive cut-up, metallography, mechanical testing, and checks of critical, thin, and thick sections and internal channels. | Injector qualification may sacrifice at least one representative article and must demonstrate that internal passages are formed, depowdered, inspectable, and dimensionally compliant. The cited framework does not prescribe one universal article count. | (park2022nasasapproachto pages 91-101) |
| Digital and process configuration control | Build files and engineering instructions are locked at the AM Readiness Review; cryptographic hashes can verify file identity. The documented, locked route becomes the QPP. Process changes require requalification or formal disposition. | Changes to scan parameters, layer thickness, support strategy, heat treatment, machining, cleaning, joining, inspection, machine, or feedstock can invalidate equivalence and trigger additional qualification work. | (park2022nasasapproachto pages 91-101) |
| NDE and acceptance | All parts require inspection within technique limitations; the production plan defines witness-sample placement, methods, quantities, and acceptance criteria. Powder removal and NDE effectiveness must be demonstrated. | Main injectors are especially burdensome because narrow, branching, non-line-of-sight passages can be difficult to depowder and inspect by penetrant, ultrasonic, or microfocus CT methods. | (wells2018qualification&certification pages 29-39, park2022nasasapproachto pages 91-101) |
| Sub-QMP equivalence route | A candidate process may leverage an approved QMP when feedstock controls are identical, the machine/configuration, printer-head hardware, build-path and parameter-setting scheme, and layer thickness are equivalent, and post-AM processing is identical. | This is the principal route to faster alloy/process transfer, but it is narrower than “same alloy on another L-PBF printer.” A new machine architecture or changed post-processing may require fresh qualification evidence. | (rooyen2023qualificationframeworkevaluations pages 18-21) |
| Hot-fire certification example | The second RS-25 restart-engine certification series comprised **12 hot-fire tests**; **9** had been completed by mid-March **2024**. | This is a whole-engine program example, not a universal NASA requirement for every injector. Component-level hot-fire counts are risk- and program-specific and supplement—not replace—material, process, NDE, and acceptance qualification. | (askins2024successfulfirstflight pages 18-22) |
| Cost and elapsed time | The cited NASA standards and presentations provide **no universal dollar cost or duration** for qualifying one new alloy/process/part combination. A planning allowance of **12–24 months** and **$1–5 million (2026 USD)** is an **author estimate**, not a published NASA value. | Arithmetic midpoint for budgeting: **(12 + 24) ÷ 2 = 18 months** and **($1M + $5M) ÷ 2 = $3M**. Actual burden can be lower through Sub-QMP/QPP reuse or much higher when a new alloy, printer, internal geometry, NDE method, and hot-fire campaign must all be matured. | Estimate based on the documented scope above; no NASA numerical source located. |


*Table: NASA qualification is a locked, process-dependent system spanning materials, machines, personnel, witness testing, first-article evaluation, NDE, and hot-fire evidence. The final row clearly separates an indicative planning estimate from requirements actually quantified by NASA.*

---

## Summary Assessment for Brigham Young University Materials Lab

The addressable market for printed main injectors is dominated by SpaceX (hundreds of engines per year for Falcon 9/Heavy, plus Starship ramp-up), followed by Rocket Lab (~100 Rutherford engines/year), with NASA SLS (4 RS-25 and 1–4 RL10 per mission at ~1 mission/year), Blue Origin (BE-4 for Vulcan and New Glenn), and emerging players (Ursa Major, Relativity). AM has demonstrated 30–50% cost reductions and 2–10× lead-time reductions for injector-class hardware in NASA programs (gradl2018additivemanufacturingof pages 1-3, park2023technologydrivesexploration pages 25-32, park2022nasasapproachtoa pages 101-106). Performance equivalence between AM and conventionally manufactured injectors has been confirmed by hot-fire testing at thrust levels from 1,200 to 35,000 lbf (gradl2018additivemanufacturingof pages 8-10, gradl2018additivemanufacturingof pages 10-12, gradl2018additivemanufacturingof pages 22-25). The qualification burden under NASA-STD-6030 is substantial but well-defined, with the Sub-QMP pathway offering a faster route for alloys and processes that can demonstrate equivalence to an already-qualified material/machine combination (rooyen2023qualificationframeworkevaluations pages 18-21). A new alloy or process that reduces injector cost, improves high-temperature performance (e.g., GRX-810-class materials for LOX/CH₄ service at up to 1,100°C) (gradl2024extremetemperatureadditively pages 1-3), or enables faster qualification would be most impactful in programs with the highest annual engine volumes and the most aggressive cost targets—placing SpaceX's Raptor and Rocket Lab's Rutherford programs at the top of the opportunity stack, with NASA RS-25 and RL10 programs offering the strongest published qualification infrastructure and the clearest pathway for academic collaboration.

References

1. (guzman2025ananalysisof pages 31-34): C Guzman. An analysis of deep space mission feasibility from the launch engineering perspective. Unknown journal, 2025.

2. (garland2023thetechnologicalmyth pages 31-34): SP Garland. The technological myth of space expansionism: billionaire futures in the contemporary space age. Unknown journal, 2023.

3. (fu2025enginesofinnovation pages 13-16): Rachel J.C. Fu. Engines of innovation: private space companies and the architecture of a new cosmic era. SPACE, 1:36-55, Jun 2025. URL: https://doi.org/10.32473/space.1.2.139524, doi:10.32473/space.1.2.139524. This article has 3 citations.

4. (ballard2017nextgenerationrs25engines pages 1-4): Richard BALLARD. Next-generation rs-25 engines for the nasa space launch system. Text, 2017. URL: https://doi.org/10.13009/eucass2017-140, doi:10.13009/eucass2017-140. This article has 25 citations and is from a peer-reviewed journal.

5. (askins2024successfulfirstflight pages 18-22): B Askins. Successful first flight of nasa's sls (space launch system) super heavy-lift rocket: laying groundwork for us's most ambitious missions. Unknown journal, 2024.

6. (lee2025economicanalysisof pages 5-6): Keum-Oh Lee, Dae-Bahn Seo, Hyeonjun Kim, and Byoungjik Lim. Economic analysis of newspace small launch vehicles and small reusable launch vehicles. Journal of the Korean Society of Propulsion Engineers, 29:47-61, Oct 2025. URL: https://doi.org/10.6108/kspe.2025.29.5.047, doi:10.6108/kspe.2025.29.5.047. This article has 0 citations.

7. (kulu2021smalllaunchers2021industry pages 19-20): E Kulu. Small launchers-2021 industry survey and market analysis. Unknown journal, 2021.

8. (ahmed2026additivemanufacturingin pages 21-23): Juraij Ahmed. Additive manufacturing in rocket propulsion systems: a literature review. The Aeronautical Journal, pages 1-30, Sep 2026. URL: https://doi.org/10.1017/aer.2026.10229, doi:10.1017/aer.2026.10229. This article has 1 citations.

9. (ballard2017nextgenerationrs25engines pages 4-6): Richard BALLARD. Next-generation rs-25 engines for the nasa space launch system. Text, 2017. URL: https://doi.org/10.13009/eucass2017-140, doi:10.13009/eucass2017-140. This article has 25 citations and is from a peer-reviewed journal.

10. (gradl2018additivemanufacturingof pages 8-10): Paul R. Gradl, Sandy E. Greene, Christopher Protz, Brad Bullard, James Buzzell, Chance Garcia, Jessica Wood, Robin Osborne, James Hulka, and Kenneth G. Cooper. Additive manufacturing of liquid rocket engine combustion devices: a summary of process developments and hot-fire testing results. 2018 Joint Propulsion Conference, Jul 2018. URL: https://doi.org/10.2514/6.2018-4625, doi:10.2514/6.2018-4625. This article has 211 citations.

11. (gradl2018additivemanufacturingof pages 1-3): Paul R. Gradl, Sandy E. Greene, Christopher Protz, Brad Bullard, James Buzzell, Chance Garcia, Jessica Wood, Robin Osborne, James Hulka, and Kenneth G. Cooper. Additive manufacturing of liquid rocket engine combustion devices: a summary of process developments and hot-fire testing results. 2018 Joint Propulsion Conference, Jul 2018. URL: https://doi.org/10.2514/6.2018-4625, doi:10.2514/6.2018-4625. This article has 211 citations.

12. (park2022nasasapproachtoa pages 101-106): A Park, M James, RW Russell, and BM West. Nasa's approach to additive manufacturing certification: methodologies for qualification of additively manufactured aerospace hardware. Unknown journal, 2022.

13. (park2023technologydrivesexploration pages 25-32): A Park. Technology drives exploration: how nasa is embracing additive manufacturing. Unknown journal, 2023.

14. (gradl2018additivemanufacturingof pages 10-12): Paul R. Gradl, Sandy E. Greene, Christopher Protz, Brad Bullard, James Buzzell, Chance Garcia, Jessica Wood, Robin Osborne, James Hulka, and Kenneth G. Cooper. Additive manufacturing of liquid rocket engine combustion devices: a summary of process developments and hot-fire testing results. 2018 Joint Propulsion Conference, Jul 2018. URL: https://doi.org/10.2514/6.2018-4625, doi:10.2514/6.2018-4625. This article has 211 citations.

15. (clinton2018nasaadditivemanufacturing pages 10-12): R Clinton, T Prater, N Werkheiser, and K Morgan. Nasa additive manufacturing initiatives for deep space human exploration. Unknown journal, 2018.

16. (park2023additivemanufacturingat pages 13-20): A Park. Additive manufacturing at nasa. Unknown journal, 2023.

17. (gradl2018additivemanufacturingof pages 19-22): Paul R. Gradl, Sandy E. Greene, Christopher Protz, Brad Bullard, James Buzzell, Chance Garcia, Jessica Wood, Robin Osborne, James Hulka, and Kenneth G. Cooper. Additive manufacturing of liquid rocket engine combustion devices: a summary of process developments and hot-fire testing results. 2018 Joint Propulsion Conference, Jul 2018. URL: https://doi.org/10.2514/6.2018-4625, doi:10.2514/6.2018-4625. This article has 211 citations.

18. (gradl2018additivemanufacturingof pages 22-25): Paul R. Gradl, Sandy E. Greene, Christopher Protz, Brad Bullard, James Buzzell, Chance Garcia, Jessica Wood, Robin Osborne, James Hulka, and Kenneth G. Cooper. Additive manufacturing of liquid rocket engine combustion devices: a summary of process developments and hot-fire testing results. 2018 Joint Propulsion Conference, Jul 2018. URL: https://doi.org/10.2514/6.2018-4625, doi:10.2514/6.2018-4625. This article has 211 citations.

19. (gradl2023successesandfailures pages 1-17): P Gradl. Successes and failures of metal additive manufacturing for rocket engines. Unknown journal, 2023.

20. (clinton2019additivemanufacturingfor pages 7-14): RG Clinton. Additive manufacturing for human space exploration. Unknown journal, 2019.

21. (gradl2018additivemanufacturingof pages 16-19): Paul R. Gradl, Sandy E. Greene, Christopher Protz, Brad Bullard, James Buzzell, Chance Garcia, Jessica Wood, Robin Osborne, James Hulka, and Kenneth G. Cooper. Additive manufacturing of liquid rocket engine combustion devices: a summary of process developments and hot-fire testing results. 2018 Joint Propulsion Conference, Jul 2018. URL: https://doi.org/10.2514/6.2018-4625, doi:10.2514/6.2018-4625. This article has 211 citations.

22. (additive2018additivemanufacturing(am) pages 4-10): M Additive, S Laser, PPWF Powder, E Beam, and L Wire. Additive manufacturing (am) overview. Unknown journal, 2018.

23. (gradl2022advancementofmetal pages 16-28): P Gradl, C Protz, A Park, and C Katsarelis. Advancement of metal additive manufacturing processes and alloys for rocket propulsion applications. Unknown journal, 2022.

24. (gradl2024extremetemperatureadditively pages 1-3): P. Gradl, Timothy M. Smith, Darren C. Tinker, Benjamin B. Williams, and Christopher A. Kantzos. Extreme temperature additively manufactured grx-810 alloy development and hot-fire testing for liquid rocket engines. AIAA SCITECH 2024 Forum, Jan 2024. URL: https://doi.org/10.2514/6.2024-0997, doi:10.2514/6.2024-0997. This article has 27 citations.

25. (gradl2020largescaleand pages 9-20): P Gradl, C Protz, J Fikes, and D Ellis. Large scale and multi-alloy rocket engine component development using various metal additive manufacturing techniques. Unknown journal, 2020.

26. (gradl2019additivemanufacturingand pages 19-20): Paul R. Gradl, Christopher S. Protz, and Tal Wammen. Additive manufacturing and hot-fire testing of liquid rocket channel wall nozzles using blown powder directed energy deposition inconel 625 and jbk-75 alloys. AIAA Propulsion and Energy 2019 Forum, Aug 2019. URL: https://doi.org/10.2514/6.2019-4362, doi:10.2514/6.2019-4362. This article has 103 citations.

27. (gradl2023optimizationofrocketa pages 23-24): P Gradl, T Gibson, D Ellis, and J Fikes. Optimization of rocket engine components using multi-metallic additive manufacturing. Unknown journal, 2023.

28. (gradl2020largescaleanda pages 9-20): P Gradl, C Protz, J Fikes, and D Ellis. Large scale and multi-alloy rocket engine component development using various metal additive manufacturing techniques. Unknown journal, 2020.

29. (rooyen2023qualificationframeworkevaluations pages 18-21): Isabella Johanna van Rooyen, Carl Enderlin, Efren Ponce, Ayoub Soulami, Thomas Hartmann, Subhashish Meher, Vineet Joshi, and Mohan Sai Kiran Kumar Yadav Nartu. Qualification framework evaluations, status quo, and recommendations. ArXiv, Sep 2023. URL: https://doi.org/10.2172/2478111, doi:10.2172/2478111. This article has 4 citations.

30. (wells2018qualification&certification pages 29-39): DN Wells. Qualification & certification of additively manufactured parts for nasa applications. Unknown journal, 2018.

31. (clinton2018nasaadditivemanufacturing pages 12-13): R Clinton, T Prater, N Werkheiser, and K Morgan. Nasa additive manufacturing initiatives for deep space human exploration. Unknown journal, 2018.

32. (park2022nasasapproachto pages 91-101): A Park, M James, RW Russell, and BM West. Nasa's approach to additive manufacturing certification: methodologies for qualification of additively manufactured aerospace hardware. Unknown journal, 2022.

33. (mcenerney2023additivemanufacturingqualification pages 11-15): BW McEnerney. Additive manufacturing qualification for spaceflight. Unknown journal, 2023.
