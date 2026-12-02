# Equipment and workflows for advanced manufacturing, from grams to production (#320)

The request ([issue 320](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/320)): *"look at scale
processes, including traditional. Testing equipment, synthesis and characterization equipment,
application-specific testing. Casting, rolling, forming."*

This page maps what it takes to move an alloy from the lab's discovery loop (atomize, print, test, on grams
to about a kilogram) to pilot and production scale. It covers the traditional routes (melting and casting,
rolling, forging, extrusion, sheet forming, heat treatment) as well as AM at production scale. For each step it
lists the equipment at lab, pilot and production scale, the tests that go with it, and where the lab can get it
done. Wherever the repo already covers something, this page links to it rather than repeating it:

- **Lab characterization:** 50 measurements, the BYU and Utah instruments for each, and SOPs, in
  [`thermo-calc-measurements/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/issue-262-20261114-0207/thermo-calc-measurements/README.md)
  (PR 263, #262).
- **Cryogenic testing** ([report](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/issue-254-20261112-1637/cryogenic-testing-aerospace-alloys.md))
  and **elevated-temperature, beyond-tensile and strain-rate testing**
  ([report](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/issue-254-20261128-0845/elevated-temperature-and-mechanical-testing.md)),
  both from #254, each with equipment, vendors and test labs.
- **Atomizer makers and powder producers:** [`company-landscape.md`](../company-landscape.md) and
  [`edison-trajectories/companies_powder_atomization.md`](../edison-trajectories/companies_powder_atomization.md).
- **Desktop LPBF** (#260), **in-situ DED** (#317) and **Mg LPBF** (#319) on their own branches.

Files here:
- [`equipment.csv`](equipment.csv): one row per piece of equipment or service, with scale, examples,
  cost tier, where to get it, standards and source.
- [`figures/cooling_rates.png`](figures/cooling_rates.png), drawn by
  [`cooling_rates.py`](figures/cooling_rates.py) from [`cooling_rates.csv`](figures/cooling_rates.csv), which gives
  each row's source.

**Cost tiers** (my estimates unless a public price is cited): **$** under $50k, **$$** $50–250k,
**$$$** $250k–1M, **$$$$** over $1M. These are wider bands than PR 263's.
**†** marks facts read from search-engine extracts of a page, when the page itself blocked automated
fetches or wasn't opened. Everything else was read on the page or checked against Crossref.

## Short answers

- **The gap is about 10³ in mass and 10³–10⁵ in cooling rate.**
  - **Mass:** the lab's discovery loop runs on 0.2–1 kg per atomizer charge and about 1 kg per LPBF build.
    Pilot processing starts at 5–500 kg, and design allowables need several production heats or lots.
  - **Cooling rate:** no bulk casting in the table below solidifies faster than about 130 K/s. LPBF
    aluminum solidifies at 10⁵–10⁷ K/s ([figure](#3-what-changes-with-scale-and-what-bridges-it)).
  - **So a hit found on prints is not automatically a casting or wrought alloy.** Decide early, per alloy,
    whether it is meant to be AM-only or also cast or wrought, and test that cheaply.
- **The cheapest bridges between scales take grams, not tonnes:**
  - copper wedge and step molds (about 0.25–100 K/s) for cooling-rate sensitivity;
  - constrained-rod molds for hot tearing;
  - Gleeble or dilatometer hot compression and plane-strain tests for rolling and forging schedules and
    processing maps (a few grams per specimen);
  - laser single tracks on a cast plate, for AM solidification of the same chemistry;
  - small-specimen mechanical tests.
- **BYU already has part of a traditional-route line.** The proposal lists a 6-inch rolling mill, furnaces
  to 1600 °C (2500 °C in the PI's induction furnace), 100 and 20 kip frames and a Charpy tester. BYU's friction
  stir center adds a MELD additive friction stir deposition machine (solid-state AM).
  - **Not found anywhere in Utah:** a Gleeble, a research foundry, VIM, an extrusion press, or a
    sheet-formability tester.
  - **Nearest verified Gleeble:** Colorado School of Mines (ASPPRC).
- **Pilot scale is reachable through DOE labs, consortia and contract melters:**
  - **Ames MPC:** grams to 25 kg ingots, rolling, swaging and gas atomization, fee for service.
  - **NETL Albany:** VIM to 500 lb, VAR/ESR, a press forge, hot and cold mills.
  - **DOE's METALLIC ADAM center** (NETL, PNNL, Ames): solid-phase processing at 0.5–1,000 kg, and
    **ultrasonic atomization**, the same class as the lab's rePOWDER.
  - **PNNL ShAPE:** extrudes powder or chips straight to tube and rod.
  - **Consortia and university centers:** CANFSA (Mines and Iowa State, non-ferrous alloys, membership),
    LIFT (Detroit), the UNI Metal Casting Center (sand printing as a service).
  - **Contract VIM and arc melters:** ACI Alloys, Sophisticated Alloys, VEM.
- **Automation is uneven across the chain:**
  - **Synthesis:** robotic arc melters exist (NIMS, 0.5 g; UW–Madison's AlloyBot claims more than 100
    compositions a week).
  - **Testing:** robot-fed tensile frames hold up to 400 specimens, and Sandia ran more than 1,000
    automated tensile tests on printed bars.
  - **Thermomechanical processing and specimen preparation are still the bottleneck.** Every high-throughput
    bulk workflow found (RAP, BIRDSHOT) runs them by hand.
- **Qualification sets the timeline, not discovery:**
  - MGI puts first use at 10–20 years after initial research.
  - QuesTek's computationally designed M54 steel went from clean sheet to MMPDS in under six years.
  - An MMPDS program for a printed superalloy (ABD-900AM) calls for 10 powder heats and 20 lots.
  - So the lab's job at scale is to hand over a ranked, de-risked alloy with its process window, not an
    allowable.
- **Application tests** are listed by sector in [§7.2](#72-application-specific-testing-by-sector), with
  standard numbers. Most need production-form material. Only some have small-specimen surrogates the lab
  can run on prints.

## 1. Where the lab sits today

Every discovery step the lab runs now works on grams to about a kilogram of metal:

| Step | Scale now | Source |
|---|---|---|
| Ultrasonic atomization (AMAZEMET rePOWDER) | Charges of 169–180 g (Al) and 816–1,080 g (C63000 bronze). The best run, Oct 27, gave 984.6 g of powder below 250 µm, about 91 % of its charge. The Al runs so far made little powder. | [run table, PR 286](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/issue-219-20261125-2156/atomizer-runs/README.md) |
| LPBF (Utah Aconity MIDI) | About 1 kg to fill the hopper | repo note citing byu-vcl issue 77 |
| DED (Utah InssTek MX-Lab; Mines FormAlloy X2) | Single tracks, thin walls and small blocks on the MX-Lab; larger deposits on the X2, which takes about 2 kg to fill its hoppers | [#317 campaign plan](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/issue-317-20261202-1704/insitu-ded-campaign/README.md) |
| Arc melting (Utah, Sparks group) | Master alloys from powder. AMAZEMET advised an arc melter over the induction furnace for this | [#153](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/153) |

BYU already has some traditional-route equipment, according to the proposal's equipment appendix
([`flaime-genesis-proposal.tex`](../genesis-mission-proposal/flaime-genesis-proposal.tex), Appendix 3):
- a rolling mill with 6-inch-wide rolls;
- box furnaces to 2250–2350 °F, one with Ar or N₂;
- a vacuum tube furnace to 1100 °C;
- a hydrogen furnace to 1600 °C;
- the PI's custom induction tube furnace, to 2500 °C;
- 100 kip and 20 kip (axial-torsion) load frames;
- a 300 ft-lb Charpy and Izod impact tester;
- microhardness and an automatic polisher.

BYU's **Center for Friction Stir Processing** lists a **MELD L3** additive friction stir deposition machine. It
also lists friction stir welding and refill friction stir spot welding machines
([cfsp.byu.edu](https://cfsp.byu.edu/)†; the capabilities page blocks automated fetches).

## 2. The scale ladder

| Tier | Metal per sample | Typical forms and equipment | What it can tell you | What it can't |
|---|---|---|---|---|
| **0. Computation** | none | CALPHAD (Scheil freezing range, solvus–solidus window, cracking indices), casting and forming simulation | which routes an alloy could take, and its heat-treatment window | anything about defects |
| **1. Discovery** | 0.5–50 g | arc buttons, DSC, single tracks, small atomizer lots | phases, hardness, aging response, printability | castability, workability, defect populations |
| **2. Screening** | 0.2–10 kg | atomizer lots (0.2–1 kg) for LPBF or DED coupons; book, wedge and step molds; suction-cast or swaged rod; Gleeble cylinders; lab rolling | tensile ranking, cooling-rate sensitivity, hot-tearing ranking, hot-working window, strength of lab sheet (within about 10 % of production in RAP) | texture, r-value and earing; inclusion-controlled fatigue and toughness; production yield |
| **3. Pilot** | 5–500 kg | VIM, VAR and ESR ingots; pilot gas atomization (2–12 kg of Al at Ames); press forging, hot and cold mills; extrusion; HPDC trials; HIP | realistic multi-pass schedules, product forms, first full property sets, first application tests | statistically based allowables, which need several heats and lots |
| **4. Production** | tonnes | DC slabs and billets; continuous casting; gigacasting; VIGA batches of 5–2,500 kg; tandem mills; CASH lines | cost, scrap rate, specifications, MMPDS allowables | — |

## 3. What changes with scale, and what bridges it

![Solidification cooling rate by process, aluminum alloys](figures/cooling_rates.png)

Solidification cooling rate, aluminum alloys. Each row's source is in [`cooling_rates.csv`](figures/cooling_rates.csv).
Most rows come from one review ([Machines 13, 160, 2025](https://doi.org/10.3390/machines13020160)). The
direct-chill, wedge, melt-spinning and gas-atomization rows come from
[Met. Mater. Trans. B 2017](https://doi.org/10.1007/s11663-017-1016-7)†,
[TMS 2023](https://doi.org/10.1007/978-3-031-22532-1_166)†,
[IJMMM 2015](https://doi.org/10.1007/s12613-015-1143-6)† and
[Met. Mater. Trans. B 2013](https://doi.org/10.1007/s11663-013-9856-2)†.
- **Gas atomization:** that study measured about 10⁴ K/s for powder below 38 µm, from dendrite arm spacing,
  and notes that many models quote higher rates.
- **Arc buttons:** no source was found, so the rate has to be measured from dendrite arm spacing on the
  lab's own buttons.

**What changes as the casting gets bigger:**
- **Microstructure scale follows cooling rate.** Al-4.5Cu has secondary dendrite arm spacing of 100–150 µm at
  about 1 K/s and under 20 µm at about 100 K/s (Machines 2025). LPBF's cells are finer again, and its
  supersaturated solid solutions can't be reached by any bulk casting.
- **Segregation appears only at scale.** A DC billet cools at 0.4–1 K/s in the center and 10–20 K/s at the
  surface. In A4032 the critical rate for channel segregation was 0.5–1 K/s (Met. Mater. Trans. B 2017†).
  Buttons instead need repeated remelting and flipping to be homogeneous.
- **Defect populations change.** Castings pick up hydrogen and shrinkage porosity and oxide films from
  pouring. LPBF has keyhole and lack-of-fusion pores and powder oxide. Arc buttons have little of either but
  lose volatile elements (Mg, Zn, Li), which matters for Al-Mg(-Sc) and Mg alloys.
- **Rolling and forming: texture and edges don't transfer.**
  - **Texture:** the ratio of roll contact length to thickness sets the through-thickness texture
    ([Met. Mater. Trans. A 2000](https://doi.org/10.1007/s11661-000-0175-2)). Small lab rolls on thick
    lab slabs give ratios production never sees, so r-value and earing don't transfer.
  - **Schedules:** lab mills can't match production strain rates or interpass times.
- **Properties need lots.** Rare defects from a single build lot set the low-ductility tail in Sandia's
  1,000-bar study (§8), and MMPDS-style allowables need many heats or lots (§7.3).

**Tools that bridge scales on grams to kilograms:**

| Tool | What it stands in for | Metal needed | Where |
|---|---|---|---|
| Copper wedge or step mold | the cooling-rate range of castings, 0.25–100 K/s in one pour; dendrite arm spacing vs property | 0.1–1 kg | buy the molds ($); pour from a crucible furnace or the induction furnace |
| Constrained-rod hot-tear mold, with a load cell | hot-tearing ranking of casting and wrought candidates | 0.5–2 kg | buy or machine ($) ([WPI design](https://digital.wpi.edu/downloads/44558d40f)†) |
| Bridgman directional solidification | set thermal gradient G and growth rate R separately | rods | specialist labs (NETL plans one†) |
| Melt spinning | about 10⁴–10⁶ K/s, close to AM rates, for phase selection | grams | specialist labs |
| **Laser single tracks on a cast or arc-melted plate** | AM solidification of the same chemistry, without powder | one plate | Utah MIDI, the MX-Lab, or the desktop LPBF (#260); SOP 02 in PR 263 |
| Gleeble or quench/deformation dilatometer | multi-pass rolling and forging schedules, hot ductility, processing maps | about 3 g per Gleeble cylinder, about 0.5 g per DIL specimen for Al (estimate) | Mines ASPPRC; toll service at Lucideon; university Gleebles (§10) |
| Small-specimen tests (small punch, indentation plastometry, mini-tensile) | full-size tensile and some application tests | coupons | §7.4 |

## 4. Melting and casting

### 4.1 Lab-scale melting (1 g – 5 kg)

| Equipment | Charge | Casting options | Notes | Tier |
|---|---|---|---|---|
| Edmund Bühler [MAM-1](https://www.edmund-buehler.de/en/materials-science/arc-melting) arc melter | 5–20 g ([Fraunhofer IFAM](https://www.ifam.fraunhofer.de/content/dam/ifam/en/documents/dd/Datenblaetter_Technologien/Kompakter%20Lichtbogenofen.pdf)†) | suction casting with an optional crucible† | glovebox version available (for Mg- and Li-bearing alloys) | $ |
| Edmund Bühler [AM 500](https://www.edmund-buehler.de/en/materials-science/arc-melting/arc-melter-am-500) | up to about 500 g | tilt and suction casting; button and rod molds | motor-driven electrode; melting programs to prevent overheating; optional sample manipulator | $$ |
| [Arcast](https://arcastinc.com/arcmelters.html) Arc 200 / Arc 500 | 200 g nominal / larger | Arc 500: tilt, vacuum, centrifugal or continuous casting options† | Mines has an Arc 200 ([SIF](https://sif.mines.edu/project/arcast/)†) | $–$$ |
| Indutherm VC and VTC vacuum (tilt) casters (jewelry industry) | up to about 4 kg Cu† | small shaped castings and rods; Cu alloys to about 2100 °C† | suits Cu-alloy test castings and atomizer feed rods | $ |
| Crucible or tilting furnace, with book, wedge and step molds and test-bar molds | 1–10 kg | gravity pour | the main lab tool for castability; also makes rolling slabs | $ |
| Robotic arc melter, NIMS and Tsukuba ([STAM Methods 2026](https://doi.org/10.1080/27660400.2025.2611510), [arXiv 2509.12011](https://arxiv.org/abs/2509.12011)) | about 0.5 g | automated dosing, purge in under 3.5 min, melt and flip | ROS2 and a PLC; a template for automating this step | research build |

The same melt that makes a screening button can also be cast into a **feed rod for the rePOWDER**. Whether
the AM 500's rod molds come in 20 mm is UNVERIFIED.

### 4.2 Pilot and production casting

| Process | Scale and equipment | Cooling rate (Al) | What matters for a new alloy |
|---|---|---|---|
| Sand casting, including **3D-printed sand molds** | [ExOne S-Max Pro](https://exone.com/en-US/S-MAX-Pro)† (1,800 × 1,000 × 700 mm, up to 145 L/h); [voxeljet VX4000](https://www.voxeljet.com/?p=5069)† (4 × 2 × 1 m) | 0.1–1 K/s | no pattern tooling, so the fastest way to a first real casting of a new alloy. UNI's Metal Casting Center prints sand molds as a service ([mcc.uni.edu](https://mcc.uni.edu/)) |
| Permanent mold, low pressure | tilt-pour and low-pressure cells | about 6 K/s (copper mold) | ASTM B108 test bars |
| High-pressure die casting, up to "gigacasting" | [Bühler Carat](https://www.buhlergroup.com/global/pt/products/carat_die-castingmachine.html) 10,500–92,000 kN; [Idra Giga Press](https://idragroup.com/en/gigapress) "8.000 and 9.000 ton" machines | 10–100 K/s | fluidity, die soldering and heat-treatment-free strength. Tesla's patented as-cast alloys are an example ([US11421304](https://patents.google.com/patent/US11421304B2/en)) |
| Semi-solid die casting | rheocasting cells | 30–130 K/s | — |
| Direct-chill (DC) casting of slabs and billets | Wagstaff AirSlip and others† | 0.4–20 K/s, center to surface | crack-prone high-strength alloys are modeled before a cast ([TMS 2024](https://doi.org/10.1007/978-3-031-50308-5_128)†) |
| Continuous casting of copper | [Rautomead](https://www.expometals.net/fr/hall/machines/stand/rautomead-limited/products/continuous-casting-machines-for-oxygen-free-copper-rod-production) upcast†: oxygen-free Cu at 5,000–20,000 t/yr, 8–32 mm rod; also Cu-Mg, Cu-Ag, Cu-Sn | — | the route for conductor alloys |
| Twin-roll casting | — | about 117 K/s | the fastest bulk route for Al sheet |
| Investment casting | — | — | the A20X / A205 route (§12) |

**Pilot melting you can buy time on:**
- **NETL Albany** ([AASC](https://netl.doe.gov/key-lab-initiatives/aasc)†):
  - VIM at 10, 50 and 500 lb; VAR and ESR, 50–500 lb; air induction to 300 lb; button melting of 50–500 g.
  - NETL's public fact sheet gives about $1.3M for the 500-lb VIM.
- **Ames Materials Preparation Center** ([MPC](https://www.ameslab.gov/dmse/materials-preparation-center/materials-preparation-center-services-and-capabilities)):
  - arc, VIM and plasma-arc melting; grams to 25 kg; ingots up to 5 × 17 in.
  - "not a production facility", charges at cost recovery.
- **METALLIC ADAM** ([Oct 2026 flyer](https://netl.doe.gov/sites/default/files/2026-10/METALLIC%20Alloy%20Design%20and%20Advanced%20Manufacturing.pdf)):
  alloy production at 0.1–10 kg, up to 1,800 °C.
- **Contract VIM and arc melting:**
  - [ACI Alloys](https://www.acialloys.com/capabilities/)† (arc melters, a large VIM);
  - Sophisticated Alloys† (five VIMs, the largest 400–500 lb);
  - [VEM](https://www.vem-co.com/vacuum-induction-melting-services/)† (toll VIM).
  - All by quote.

### 4.3 Melt quality and chemistry

What a foundry measures, and the lab doesn't yet:
- **Composition by spark OES.**
  - ASTM E1251, *Analysis of Aluminum and Aluminum Alloys by Spark Atomic Emission Spectrometry*.
  - ASTM E716, *Sampling and Sample Preparation of Aluminum and Aluminum Alloys for Determination of
    Chemical Composition by Spark Atomic Emission Spectrometry*.
  - Instruments and price tiers are in PR 263 (§5.1).
- **Inclusions:**
  - [PoDFA](https://new.abb.com/products/measurement-products/analytical/metallurgical-analyzers/podfa)†:
    pressure filtration plus metallography, reported in mm²/kg.
  - Prefil†: filtration with live flow-rate feedback.
  - LiMCA†: a live count and size distribution, 20–300 µm.
- **Hydrogen** (reduced-pressure test and density index, in-melt probes): not checked here.
- **Oxygen, nitrogen and hydrogen in powder:** PR 263 (LECO; send out).

### 4.4 Castability tests and casting specs

- **Hot tearing:** the constrained-rod casting (CRC) mold, with a load cell or LVDT on one arm.
  - Wrought alloys tear far more than casting alloys ([WPI](https://digital.wpi.edu/downloads/44558d40f)†;
    [ACRC report](https://acrc.manufacturing.uci.edu/wp-content/uploads/2020/08/A4-14_Hot_Tearing_in_Aluminum_Cast_Alloys_-_Measures_and_Effect_of_Process_Variables.pdf)†;
    Al-Mg-Si study, [Met. Mater. Trans. A 2021](https://doi.org/10.1007/s11661-020-06101-8)).
  - The same Scheil cracking indices the lab uses for LPBF printability rank these alloys too (#262 S5).
- **Cooling-rate sensitivity:** wedge and step plates.
  - A390 step plates of 4, 10, 20 and 40 mm cooled at 11.6, 9.2, 5.7 and 3.3 K/s (Machines 2025).
- **Specifications** (titles from astm.org listings†):

  | Standard | Title |
  |---|---|
  | ASTM B26 | Aluminum-Alloy Sand Castings |
  | ASTM B108 | Aluminum-Alloy Permanent Mold Castings |
  | ASTM B85 | Aluminum-Alloy Die Castings |
  | ASTM B179 | Aluminum Alloys in Ingot and Molten Forms for Castings from All Casting Processes |
  | ASTM B917 | Heat Treatment of Aluminum-Alloy Castings From All Processes |
  | ASTM B557 | Tension testing of wrought and cast Al and Mg products |
  | SAE AMS 2771 | Heat Treatment of Aluminum Alloy Castings |

- **Simulation:** MAGMASOFT, ProCAST, FLOW-3D CAST, NovaFlow&Solid and Altair Inspire Cast are the usual
  commercial codes (vendor pages not checked).

### 4.5 Powder production and powder consolidation

| Tier | Example | Capacity |
|---|---|---|
| Ultrasonic, lab | AMAZEMET rePOWDER (in-house) | 0.2–1 kg charges (§1) |
| Small gas atomizer derived from jewelry equipment | Blue Power / Indutherm AUG 3000† | batches down to about 100 g |
| Lab close-coupled gas atomizer | PSI HERMIGA 75/5 VI at the [University of Alabama](https://aaf.ua.edu/capabilities.html)† | 5 kg steel or 2 kg Al per run |
| DOE lab and pilot | [Ames Powder Synthesis and Development](https://www.ameslab.gov/dmse/powder-synthesis-and-development-capability/faq-about-psd)† | 2–2.5 kg Al (experimental unit), 10–12 kg (pilot unit) |
| DOE ultrasonic | METALLIC ADAM (flyer above) | "custom metal powder via ultrasonic metal atomization"; capacity not stated |
| Production VIGA/EIGA | [ALD](https://www.ald-vt.com/?p=1518)† | batches of 5–2,500 kg at 5–20 kg/min |

Powder doesn't have to go through a printer. Routes from the atomizer's output to bulk test material:

- **Field-assisted sintering (SPS/FAST):** dense discs from grams of powder in minutes, and the same
  process runs at industrial size.
  - FCT HP D 25 at Royce: under 10 g of powder, 20–80 mm diameter, 250 kN, 2200 °C
    ([Royce](https://www.royce.ac.uk/equipment-and-facilities/field-assisted-sintering-spark-plasma-sintering-fast-sps-furnace/)).
  - Thermal Technology 10-4: 10, 20 or 40 mm samples ([UNL](https://nercf.unl.edu/major-equipment/spark-plasma-sintering-system/)†).
  - INL's DCS-800 in Idaho Falls: parts up to about 2 ft across at 800 t, described by INL as a way to
    demonstrate bench-scale materials at industrial scale
    ([INL](https://inl.gov/article/idaho-lab-unveils-industrial-scale-advanced-manufacturing-technology/)†).
- **HIP:**
  - Lab: Quintus QIH 15L, 170 × 290 mm chamber, 200 MPa, 1400 °C
    ([metal-am](https://www.metal-am.com/fraunhofer-ifam-to-explore-future-of-pressurised-heat-treatment-with-quintus-hip-qih-15l-system/)).
  - HIP as a service: [RISE](https://www.ri.se/en/am-center/equipment-and-expertise/hip-densification-of-am-components),
    Stack Metallurgical, Paulo.
- **Shear-assisted extrusion (PNNL [ShAPE](https://www.pnnl.gov/shape-shear-assisted-processing-and-extrusion)):**
  - Extruded an Al-12.4TM powder straight into tubing in one step
    ([PNNL-32387](https://www.pnnl.gov/main/publications/external/technical_reports/PNNL-32387.pdf)).
  - Made 6063 profiles from compacted chips and shreddings
    ([PNNL-33766](https://www.pnnl.gov/main/publications/external/technical_reports/PNNL-33766.pdf)).
- **Press and sinter:**
  - Aluminum PM uses elemental blends because the oxide on prealloyed powder blocks bonding. The Alumix
    grades are an example; camshaft bearing caps are the classic part
    ([Fraunhofer IFAM](https://www.ifam.fraunhofer.de/content/dam/ifam/de/documents/dd/Publikationen/2004/2004_schubert_europm.pdf)†).
  - ASTM B925 sets how PM test specimens are pressed and prepared.

### 4.6 AM at production scale

Build rates, for comparison with the lab's roughly 1 kg per atomizer run (vendor figures are claims):

| Process | Example | Rate | Source |
|---|---|---|---|
| LPBF, one laser | EOS M 290, AlSi10Mg | 5.1 mm³/s (18.2 cm³/h, about 50 g/h) at 30 µm layers; 10.5 mm³/s at 60 µm | [EOS process data](https://www.eos.info/metal-solutions/data-sheets/aluminium/pds-eos-aluminium-alsi10mg-eos-m-290-30um) |
| LPBF, 12 lasers | Nikon SLM NXG XII 600 | "up to" about 1,000 cm³/h (about 2.7 kg/h of Al) | vendor, via [The Fabricator](https://www.thefabricator.com/additivereport/product/additive/slm-solutions-debuts-12-laser-3d-printing-system)† |
| Cold spray | SPEE3D XSPEE3D | Al 6061 18.5 g/min; **aluminum bronze 93 g/min**; Cu 100 g/min. Parts up to 40 kg, Ø0.9 × 0.7 m | [spec sheet](https://www.spee3d.com/wp-content/uploads/2024/04/XSPEE3D-Specifications-Sheet-04-1.pdf) |
| Wire-arc DED (WAAM) | — | "up to several kg/h for aluminum" | [Materials 2021](https://doi.org/10.3390/ma14185370) |
| Electron-beam wire DED | Sciaky EBAM | 40 lb/h (18 kg/h) of Ti, 2022 | vendor, via [VoxelMatters](https://www.voxelmatters.com/sciakys-ebam-surpasses-40-lbs-18-14-kg-of-titanium-hour/)† |
| Additive friction stir deposition | MELD (BYU has an L3) | rate not found | — |

## 5. Deformation processing and heat treatment

### 5.1 Rolling

| Scale | Stock | Equipment | What it can and can't tell you |
|---|---|---|---|
| Bench | 10–100 g button or bar | manual jeweler's mills; small powered mills, for example Fenn's "4 in. dia × 6 in. face … used for university research" ([GlobalSpec](https://datasheets.globalspec.com/ps/5546/FENN)) ($) | **Can:** cold rollability; coupons for hardness, conductivity and aging. **Can't:** hot rolling, texture, edges at width |
| Lab mill, 2-high and 4-high | 1–5 kg book-mold ingot | Fenn Model 081 at Royce: 213 mm × 406 mm rolls, hot and cold ([Royce](https://www.royce.ac.uk/equipment-and-facilities/sheet-metal-rolling-mill/)). Stanat and Bühler combination mills (used listings). Carl Wezel quarto stand used for accumulative roll bonding at FAU Erlangen ($$). **BYU's 6-inch mill is in this class**; whether it rolls hot is not stated | **Can:** hot and cold rollability window, reduction at the first edge crack, strength and aging ranking. **Can't:** production texture, r-value, earing, surface, coil self-anneal |
| Pilot | 10–200 kg ingot | NETL Albany 2- and 4-high hot and cold mills; Ames MPC 100-ton 12-inch mill; METALLIC ADAM "extensive rolling mills" ($$$) | **Can:** realistic multi-pass schedules, bigger gauges. **Can't:** tandem interpass times, coil-scale annealing |
| Production | DC slabs | SMS and Primetals hot reversing and tandem mills; cold tandem mills; continuous anneal / solution heat treat (CASH) lines ([SMS](https://sms-group.com/plants/hot-rolling-mills-for-aluminum)) ($$$$) | the ground truth for texture, anisotropy, surface and cost |

**A lab route for Al sheet** (standard practice; parameters vary by alloy):
1. Book-mold cast and scalp.
2. Homogenize.
3. Hot roll with reheats.
4. Cold roll at least 50 %.
5. Solution treat and water quench.
6. Age naturally (T4), then pre-strain 2 % and simulate paint bake, or age to T6.

**Rolling during AM.** Rolling between WAAM layers refines grains and closes pores in Al-Mg alloys
([KIT](https://publikationen.bibliothek.kit.edu/1000159662/150897274)†,
[J. Mater. Res. Technol. 2024](https://doaj.org/article/5ebde8f04d2a47009554cec65fe75fcb)†). Interpass rolling
or peening could be one more variable for the lab's Cu DED work.

### 5.2 Forging

| Scale | Equipment | Use |
|---|---|---|
| Simulation | Gleeble and DIL hot compression (§5.6) | flow stress, recrystallization windows, processing maps, upset cracking |
| Lab press | Carver 12–30 t presses with heated platens to 650 °F ([TAMU](https://somf.engr.tamu.edu/carver-bench-top-standard-heated-presses), [Carver 30-12H](https://www.directindustry.com/prod/carver-inc/product-34822-2187633.html)) ($) | warm work on Al and Mg, and ring-compression friction checks; not hot forging of Cu |
| Lab to pilot | 100–500 t hydraulic presses with heated dies ($$) | open- and closed-die trials, isothermal forging |
| Pilot | NETL's 500-ton press forge; METALLIC ADAM "hot forging capabilities" ($$$) | ingot breakdown, forged bar |

### 5.3 Extrusion, drawing, swaging and solid-phase processing

- **Lab:**
  - Ames MPC has rolling, swaging (five rotary swagers, 1 in. down to 0.014 in.), wire drawing and EDM.
  - Mines ASPPRC lists swaging and wire drawing ([ASPPRC](https://aspprc.mines.edu/research_facilities/)).
  - These set the strength–conductivity trade-off for Cu conductor wire.
- **Solid phase:** PNNL's ShAPE adds shear with a rotating die and runs "up to 10×" faster than conventional
  extrusion. It turns powder, chips or billet into tube, rod and wire (§4.5). Access is through CRADAs, or by
  sending billets under a material transfer agreement.
- **Pilot:** LIFT (Detroit) listed a 12 MN extrusion press with a 250 mm container in 2018
  ([brochure](https://lift.technology/wp-content/uploads/2018/05/FINAL-Advanced-Manufacturing-Center-Brochure.pdf)).
  NETL lists an extrusion press and wire drawing as planned.

### 5.4 Sheet forming

| Scale | Equipment | Notes |
|---|---|---|
| Lab tests | [ZwickRoell BUP](https://www.zwickroell.com/products/static-materials-testing-machines/bup-sheet-metal-testing-machines/) sheet testers, up to 1,000 kN (the BUP 200 has 200 kN, with quick-change Nakajima tooling); DIC strain measurement, for example ZEISS ARAMIS ($$–$$$) | forming-limit curves, cupping, hole expansion (§5.7) |
| Robotic incremental forming | [Machina Labs](https://www.machinalabs.ai/capabilities) RoboForming: two robots, sheet up to 1/4 in. thick, parts up to 12 ft; one cell also trims, scans and heat-treats | die-less, so a new alloy can be formed without tooling; relevant to automation |
| Hot form and quench (HFQ) for Al | solution heat treat, form and quench in a cooled die, then age; for 2xxx, 6xxx and 7xxx ([HFQ](https://hfqtechnology.com/hfq-technology/what-is-hfq/)) | — |
| Pilot | LIFT: 300 t press with in-die temperature control, 1,000 t hydroforming (2018). Ohio State CPF: 300 t servo press with a CNC hydraulic cushion ([Fabricator](https://www.thefabricator.com/thefabricator/article/bending/r-d-update-the-effects-of-servo-press-motion-and-servo-cushions-on-stamping-results)) | — |
| Production | servo transfer and tandem press lines, superplastic and stretch forming, roll forming ($$$$) | — |

### 5.5 Heat treatment and HIP

- **Lab:** box, tube, vacuum and salt-bath furnaces. BYU already has these (§1). Mines ASPPRC lists 7 salt
  pots and 8 air furnaces.
- **HIP:**
  - Lab HIP is the Quintus QIH 15L class (§4.5).
  - Production units such as the QIH 200 URC have an 880 mm × 2.15 m hot zone and cool under pressure, so
    HIP and quench are one cycle ([Quintus](https://quintustechnologies.com/products/material-densification/hot-isostatic-presses/high-pressure-heat-treatment/cooling-capabilities/)).
- **Production Al:** drop-bottom quench furnaces and continuous anneal / solution heat treat (CASH) lines.
- **Specs** (titles from SAE and AIAG):

  | Spec | Title |
  |---|---|
  | AMS 2770 | Heat Treatment of Wrought Aluminum Alloy Parts |
  | AMS 2771 | Heat Treatment of Aluminum Alloy Castings |
  | AMS 2750H | Pyrometry |
  | CQI-9 | Special Process: Heat Treat System Assessment (automotive) |

### 5.6 Thermomechanical simulators and processing maps

These are the main bridge from grams to wrought processing.

| Tool | Capability |
|---|---|
| [Gleeble 3800-GTC](https://www.gleeble.com/products/gleeble-3000-series/gleeble-3800) | 20 t compression, 10 t tension; stroke rate 0.001–2,000 mm/s; direct-resistance heating to 10,000 °C/s; specimens up to Ø20 mm; hot tension and compression, plane-strain compression, stress relaxation, creep. Hot torsion is an add-on unit |
| Gleeble HDS-V40 | 392 kN, unlimited hits with programmable interpass times; sold as a "pilot mill alternative" (steel-oriented) |
| TA Instruments [DIL 805A/D/T](https://www.tainstruments.com/dil-805ad/) | quench dilatometer with compression (A/D) and tension (T). It can alternate tension and compression "to emulate mill processing"; deformation at 0.01–200 mm/s |

**How a mill schedule is simulated:**
1. Convert each pass to temperature, strain, strain rate and interpass time.
2. Run the sequence in plane-strain compression (rolling) or axisymmetric compression (forging).
3. Read the flow stress and softening from each hit.
4. Compare the microstructure with mill product by EBSD.

**Processing maps** come from a matrix of flow stresses over temperature and strain rate (dynamic materials
model): strain-rate sensitivity m gives the power-dissipation efficiency η = 2m/(m + 1), and an instability
criterion marks regions to avoid ([J. Mater. Eng. Perform. 2003](https://doi.org/10.1361/105994903322692420)).
A 16–20-point map needs only tens of grams of dense material. That means consolidated atomizer powder (arc-melted
rod, HIP or SPS) or an arc-melted bar.

**Where:**
- Mines ASPPRC (Gleeble 3500 and a Fenn hot and cold mill).
- Toll testing at [Lucideon](https://www.lucideon.com/insighthub/news-releases/gleeble-testing-service), which
  says it is the only ISO 17025 lab in North America doing Gleeble work on a toll basis.
- University Gleebles: [CMU](https://engineering.cmu.edu/mfi/facilities/equipment-details/gleeble-3500.html),
  [Mississippi State CAVS](https://www.cavs.msstate.edu/flyers/CAVS_Gleeble.pdf),
  [Northwestern](https://cmpf.northwestern.edu/equipment/gleeble-3500-gtc) and
  [Michigan Tech](https://www.mtu.edu/materials/facilities/processing-fabrication/thermo-mechanical-testing/).
- **At BYU:** two theses report Gleeble work ([2011, hot torsion](https://scholarsarchive.byu.edu/etd/2854/);
  [HSLA](https://scholarsarchive.byu.edu/etd/5943/)) without saying where the machine was. **Ask BYU Mechanical
  Engineering before paying for one elsewhere.**

**Simulation software:**
- Simufact Forming (now under Cadence).
- DEFORM, QForm, FORGE, AutoForm (sheet), PAM-STAMP and HyperXtrude (not checked).

### 5.7 Formability, workability and product QC tests

| Property | Standard (title) |
|---|---|
| Forming-limit curve | ISO 12004-2 (laboratory FLCs, Nakajima or Marciniak); [ASTM E2218](https://store.astm.org/standards/e2218), *Determining Forming Limit Curves* |
| Erichsen cupping | [ISO 20482](https://www.iso.org/standard/90049.html), *Sheet and strip — Erichsen cupping test* |
| Hole expansion | [ISO 16630](https://www.iso.org/standard/87912.html), *Sheet and strip — Hole expanding test* |
| Bendability | [VDA 238-100](https://www.zwickroell.com/industries/metals/metals-standards/vda-238-100-small-plate-bending-test/), plate bending test (bending angle at maximum force; covers Al) |
| r-value, n-value | [ASTM E517](https://store.astm.org/e0517-00r06.html), *Plastic Strain Ratio r for Sheet Metal*; [ASTM E646](https://www.astm.org/Standards/E646.htm), *Tensile Strain-Hardening Exponents (n-Values) of Metallic Sheet Materials* |
| Bend ductility, ball punch | [ASTM E290](https://www.astm.org/Standards/E290.htm), *Bend Testing of Material for Ductility*; [ASTM E643](https://store.astm.org/standards/e643), *Ball Punch Deformation of Metallic Sheet Material* |
| Earing (texture) | [ISO 11531](https://www.iso.org/standard/62977.html), *Sheet and strip — Earing test* |
| Superplasticity | [ASTM E2448](https://www.astm.org/Standards/E2448.htm), *Determining the Superplastic Properties of Metallic Sheet Materials* |
| Hot ductility, upset and ring compression | no standard found; run on a Gleeble or a press |
| Temper verification | [AMS 2658](https://saemobilus.sae.org/standards/ams2658-hardness-conductivity-inspection-heat-treated-aluminum-alloy-parts), *Hardness and Conductivity Inspection of … Aluminum Alloy Parts*. This is the eddy-current meter that PR 263 already recommends buying |
| Ultrasonic inspection of plate and forgings | [AMS-STD-2154](https://saemobilus.sae.org/content/amsstd2154e), *Inspection, Ultrasonic, Wrought Metals, Process for* |

### 5.8 What a 2–5 kg lab ingot can and can't tell you about wrought product

- **Can:**
  - Rank alloys for strength, ductility and aging response. MPIE's rapid alloy prototyping got thin-sheet
    strengths within about 10 % of conventionally processed material
    ([Acta Mater. 2012](https://doi.org/10.1016/j.actamat.2012.05.017)). Its ductility was sometimes lower,
    which the authors put down to surface effects and fast kinetics in thin sections.
  - Find the hot-working window and processing map.
  - Screen recrystallization qualitatively.
  - Screen corrosion and conductivity.
  - Check friction-stir weldability with bead-on-plate runs.
- **Can't:**
  - production texture, r-value and earing;
  - surface quality and flatness;
  - fatigue and toughness governed by inclusions and segregation;
  - thick sections, for example quench sensitivity of plate;
  - coil-scale annealing;
  - yield and cost.

## 6. Characterization across scales

- **Lab-scale characterization is covered in PR 263.** It ranks ten measurements and maps 50 to instruments at
  BYU, Utah and national labs. Most of it carries over unchanged to cast and wrought samples:
  - ICP-OES and O/N/H;
  - Vickers through an aging matrix;
  - DSC;
  - Archimedes density;
  - XRD;
  - eddy-current conductivity;
  - SEM, EDS and EBSD.
- **What changes at scale is that QC moves onto the product, and to standard methods:**
  - **chemistry:** spark OES on chill-cast discs (E1251, E716);
  - **melt cleanliness:** PoDFA, Prefil, LiMCA (§4.3);
  - **temper:** hardness plus eddy-current conductivity on every lot (AMS 2658);
  - **internal soundness:** ultrasonic inspection (AMS-STD-2154), radiography and CT;
  - **texture:** XRD pole figures, EBSD, and the earing cup (ISO 11531).
- **What is new for the lab** is mostly macro-scale: macro-etching for grain structure and segregation in
  ingots, and porosity and density across a casting. Both are cheap with existing tools: a saw, the polisher
  and the Keyence microscope.

## 7. Testing

### 7.1 Mechanical testing

The #254 reports cover tensile at temperature, creep, fatigue, toughness, impact, high strain rate and
cryogenic testing. They include vendors, ranges and commercial and government labs. BYU's frames and Charpy
tester (§1) cover room-temperature tensile, compression, torsion and impact.

### 7.2 Application-specific testing by sector

*Being written; filled in from the application-testing survey in the next commit.*

## 8. High-throughput and autonomous bulk-alloy workflows

| Workflow | Who | Steps | Throughput | What is automated | DOI / URL |
|---|---|---|---|---|---|
| **Rapid alloy prototyping (RAP)** | MPIE (Düsseldorf) | VIM, 5 alloys cast in one operation into separate molds → homogenize → hot roll at 1100 °C to 2 mm → 9 aging treatments → EDM all specimens at once → tensile and microstructure | 45 conditions (5 alloys × 9 aging states) within 35 h | nothing robotic; parallel batches through ordinary equipment | [10.1016/j.actamat.2012.05.017](https://doi.org/10.1016/j.actamat.2012.05.017) |
| **BIRDSHOT** (Army HTMDEC) | Texas A&M, UC San Diego, Georgia Tech | batch BO → each alloy made twice, by vacuum arc melting and by DED → sectioning → XRD, SEM/EBSD, microhardness → tensile (arc-melted) or small punch (DED) → high-rate nanoindentation and laser-induced projectile impact → BO update | 16 alloys per 2-month iteration; 80 alloys in about a year | data capture, travelers and analysis; machining, polishing and EBSD prep are manual and named as the bottleneck | [arXiv 2405.13132](https://arxiv.org/abs/2405.13132) |
| **Robotic arc melter** | NIMS and Tsukuba | powder dosing → cobot → purge → arc melt → motorized flip → re-weigh | not given | synthesis only | [10.1080/27660400.2025.2611510](https://doi.org/10.1080/27660400.2025.2611510) |
| **AlloyBot** | UW–Madison | automated dispensing → arc melting and homogenization → optional suction casting | ">100 alloy compositions per week" within 1 at.% (TMS 2026 abstract†) | synthesis; downstream not described | [UW news](https://research.wisc.edu/uncategorized/2026/07/27/bringing-the-alloybot-self-driving-laboratory-to-life-integrating-lab-automation-computation-and-ai-and-developing-tungsten-alloys-for-fusion-energy-100x-faster/)† |
| SFB 1232 "Farbige Zustände" | Univ. Bremen | droplet-generated micro-spheres → heat treatment and deformation → fast micro-tests as "descriptors", correlated with matched macro samples | thousands of micro-samples per experiment | synthesis automated | [10.1007/s11837-021-04901-w](https://doi.org/10.1007/s11837-021-04901-w) |
| NiCoCr AM self-driving lab | Univ. of Toronto | active learning → robot-assisted printing → hot hardness, puncture and oxidation tests | 6 promising alloys "in a few weeks" | "minimal human intervention" | [10.1038/s44334-026-00098-5](https://doi.org/10.1038/s44334-026-00098-5) |
| **High-throughput tensile** | Sandia | LPBF arrays of miniature dog-bones → automated tensile → CT and EBSD on outliers | more than 1,000 tests in one study | testing | [10.1002/adem.201700102](https://doi.org/10.1002/adem.201700102) |
| Robot-fed testing | ZwickRoell [roboTest](https://www.zwickroell.com/products/automated-testing-systems/) | magazine-fed tensile and flexure | magazines of 24–400 specimens | testing | vendor |
| Automated metallography | AFRL and UES Robo-Met.3D; Struers Xmatic | robotic serial sectioning; grind, polish, clean, dry on a conveyor | "hours or days instead of weeks or months" (Robo-Met) | prep, one stream at a time | [AFRL](https://www.wpafb.af.mil/News/Article-Display/Article/819347/afrl-ues-develop-automated-serial-sectioning-system-for-3-d-microstructural-inv/); [Struers](https://struers.com/Products/Grinding-and-Polishing/Grinding-and-polishing-equipment/Xmatic) |
| Graded and discrete DED libraries | several groups, including HT-READ on a FormAlloy | many compositions per build, then heat treatment and mapping | tens of compositions per build (estimate) | deposition | [10.1016/j.actamat.2021.117352](https://doi.org/10.1016/j.actamat.2021.117352) |

**What this says for the lab:**
- **Synthesis and testing can be automated today.** Thermomechanical processing and specimen preparation
  can't, and they set throughput: RAP managed 45 conditions in 35 h by batching, not by robots.
- **The automatable pieces of a bulk branch** are a robot-tended furnace with hardness and eddy-current
  stations (aging curves), scripted Gleeble or DIL schedules, and a robot-fed load frame. Rolling and
  machining stay human-paced unless batched the RAP way.
- **The lab's own design already fits a bulk branch.** BOFN's function network can take the process route
  (LPBF, DED, cast, wrought) as a node, with route-specific intermediate measurements (§9).

## 9. Workflows for this lab

### W1. An LPBF hit: is it also a casting or wrought alloy?

| Gate | Scale and time | Steps | Decision |
|---|---|---|---|
| **G0** | none; hours | CALPHAD: freezing range and Scheil cracking index; solvus–solidus window; equilibrium vs Scheil phase fractions. Does its strength depend on supersaturation that only AM cooling rates give? | AM-only, or a candidate for other routes too |
| **G1** | 10–50 g; days | arc buttons → DSC, hardness through an aging matrix. A laser single-track pad on a button or plate gives the AM-rate microstructure on the same chemistry | is the chemistry right; is aging response route-independent |
| **G2 cast** | 0.5–2 kg; 1–2 weeks | wedge or step casting (property vs dendrite arm spacing) and a constrained-rod hot-tear casting from a crucible furnace; then ASTM B108-style test bars → tensile | castable, and how strong at 1–100 K/s |
| **G2 wrought** | 1–5 kg; 2–4 weeks | book-mold ingot → homogenize → Gleeble hot-compression map (tens of grams) → BYU rolling mill → solution treat and age → tensile, bend (VDA 238-100), conductivity, corrosion (§7.2) | workable, and its window |
| **G3** | 10–500 kg; months | a pilot heat (Ames MPC, NETL, METALLIC ADAM or a contract VIM) → pilot rolling, extrusion or ShAPE, or a sand or HPDC trial → full properties, first application tests | worth a partner's production trial |
| **G4** | tonnes; years | production heats and lots → AMS or ASTM spec → allowables (MMPDS) | partner's decision |

Most alloys should stop at G0 or G1 on the cast and wrought branches. The point is to know which ones
shouldn't. The aluminum benchmark already spans the routes: AlSi10Mg powders are specified to the EN AC-43000
casting-alloy chemistry ([EOS](https://www.eos.info/en-us/metal-solutions/metal-materials/data-sheets/mds-eos-aluminium-alsi10mg?topdf)),
while Scalmalloy is sold only as LPBF powder.

### W2. Copper alloys: from DED to cast and wrought

- **The traditional C63000 routes** are castings (sand or centrifugal) and hot-worked bar, forging and
  extrusion.
- **The scale bridge** for the Cu work is DED or WAAM, plus cold spray.
  - The XSPEE3D sprays aluminum bronze at 93 g/min (§4.6), about 5.6 kg/h, roughly one atomizer charge
    every 10–15 minutes.
- **Application tests** that decide marine use are in §7.2, notably cavitation erosion and selective-phase
  corrosion.
- **Conductor alloys** (Cu-Cr-Zr, Cu-Ni, possible Be-Cu replacements) go through continuous casting, then
  drawing or swaging, and conductivity. NASA's GRCop alloys show the path: extruded wrought first, then LPBF
  (§12).

### W3. A bulk branch beside the LPBF loop

A small version of RAP or BIRDSHOT, sized to the lab:
- **Per week:** 4–8 compositions arc-melted (Utah, or an in-house arc melter).
- **Processing:** homogenize in the BYU furnaces, then cold roll on the BYU mill.
- **Specimens:** cut sub-size bars (EDM by send-out, or abrasive).
- **Measurements:** hardness and eddy-current aging curves, sub-size tensile and DSC.
- **In BOFN, give each process route its own branch** with shared composition inputs. Then cheap bulk
  measurements inform the LPBF branch and the reverse, the same way the function network already links powder,
  print and test nodes.

## 10. Access: where each step can be done

Utah and the Mountain West first.

| Facility | Relevant capabilities | Access |
|---|---|---|
| **BYU** (in-house) | rolling mill, furnaces, load frames, Charpy, polishing (§1); friction stir center with MELD AFSD, FSW and refill spot welding; SEM and TEM (Apreo C, Verios, Helios 600, Tecnai TF-20); XRD; ICP-MS; a Concept Laser M2 LPBF that has been down for about two years ([company landscape](../company-landscape.md)) | internal |
| **University of Utah** | arc melter (Sparks group); Aconity MIDI; MX-Lab DED; Materials Characterization Lab and Nanofab (PR 263); split-Hopkinson-bar lab ([Kingstedt lab](https://kingstedt.mech.utah.edu/lab-facilities/)†); IperionX titanium AM center. No casting, rolling, VIM or Gleeble found | collaboration; MCL takes outside work |
| **Colorado School of Mines** | ASPPRC: Gleeble 3500, Fenn 2-high hot and cold mill, swaging, wire drawing, heat-treat furnaces; SIF Arcast 200; FormAlloy X2 | ASPPRC sponsors; partner relationship |
| **CANFSA** (Mines and Iowa State, NSF IUCRC) | solidification, AM, thermomechanical processing and joining for Al, Mg, Ti, Ni and Cu alloys | membership ([CANFSA](https://www.mines.edu/canfsa/)) |
| **INL** (Idaho Falls) | DCS-800 and smaller SPS/FAST machines; Nuclear Science User Facilities (§7.2) | collaboration or proposal (not checked) |
| **NETL Albany** (Oregon) | VIM 10–500 lb, VAR/ESR, air melting, press forge, hot and cold mills, furnaces to 1650 °C | DOE agreements, CRADA or SPP (not confirmed) |
| **METALLIC ADAM** (NETL, PNNL, Ames) | solid-phase processing at 0.5–1,000 kg; alloy production at 0.1–10 kg; ultrasonic atomization | the flyer gives a program contact |
| **PNNL** (Richland, WA) | ShAPE and friction extrusion of powder, chips and billet | CRADA, or billets under a material transfer agreement |
| **Ames MPC and Powder Synthesis** (Iowa) | arc, VIM, plasma melting; grams to 25 kg; rolling, swaging, wire drawing; gas atomization of 2–12 kg | fee for service at cost recovery |
| **ORNL MDF** | metal AM and feedstock development | technical collaborations: CRADA or user agreement; 1:1 cost match ([MDF](https://www.ornl.gov/mdf-tcp/)) |
| **LIFT** (Detroit) | extrusion, warm forming, hydroforming, HIP, joining (2018 list) | membership, or paid equipment time ([LIFT](https://lift.technology/become-a-member)) |
| **UNI Metal Casting Center** | foundry R&D, sand 3D printing as a service | fee for service |
| **WPI Metal Processing Institute** | Advanced Casting Research Center, Center for Heat Treating Excellence | membership |
| **Ohio State CPF** | servo-press sheet forming | membership |
| **Gleeble toll testing** | Lucideon; university Gleebles (§5.6) | quote |
| **Contract melting and rolling** | ACI Alloys, Sophisticated Alloys, VEM (VIM and arc); Ulbrich (precision strip, "small quantities for R&D"); Fort Wayne Metals (ingot to wire) | quote |
| **Test labs** | §7.2 and the #254 reports | quote |

**Funding instruments for pilot equipment:**
- **NSF MRI** ([NSF 23-519](https://www.nsf.gov/funding/opportunities/mri-major-research-instrumentation-program/nsf23-519/solicitation)):
  Track 1 >$100k to <$1.4M; Track 2 $1.4–4M; cost share waived.
- **DoD DURIP:** $50k–$3M, no cost share. The FY2027 deadline (Oct 16, 2026) has passed, so the next
  cycle is probably fall 2027.
- `alloy-workflow-review.md` §6 has the wider funding picture.

## 11. Options, in order

1. **Give each process route its own branch in the BOFN graph,** and run G0 (CALPHAD) on every campaign alloy
   for casting and wrought suitability. Costs nothing, and it tells the new-alloy discovery campaign (#277) which of its
   alloys are AM-only.
2. **Buy the small casting kit ($):**
   - a copper wedge mold, a step-plate mold, a constrained-rod hot-tear mold with a load cell, ASTM B108
     test-bar molds, and a crucible furnace if BYU has none.
   - Pour from arc-melted or induction-melted charges.
   - This is the cheapest way to get cooling-rate and castability data on campaign alloys.
3. **Find a Gleeble.** First ask BYU Mechanical Engineering (the theses suggest one has been used). Otherwise
   ask Mines ASPPRC or toll-test at Lucideon. Start with processing maps for the two benchmarks and the top
   campaign alloy.
4. **Ask BYU's rolling-mill owner whether the mill rolls hot,** and pair it with the furnaces to run the W2/W3
   wrought route on 0.5–2 kg ingots.
5. **Contact METALLIC ADAM and Ames MPC about finalists.** That means 1–25 kg heats, and possibly an ultrasonic
   atomization comparison with the rePOWDER. Ask PNNL whether ShAPE can consolidate atomizer powder into rod.
6. **Plan the application tests per target sector early** (§7.2). They decide which product form must be made
   at pilot scale.
7. **Fund in-house pilot pieces through DURIP or MRI in the 2027 cycles,** if items 2–5 show demand:
   - an arc melter with suction and tilt casting ($–$$);
   - a quench and deformation dilatometer ($$$);
   - a lab hot mill ($$);
   - an automated hardness and eddy-current station ($–$$$).

## 12. Case studies: from discovery to production

| Alloy | Origin | Forms | Years | Scale-up and qualification |
|---|---|---|---|---|
| **Ferrium M54** steel | QuesTek, computational design, Navy SBIR | wrought | AMS 6516 under 48 months after goals were set (2011); "full flight qualification from clean sheet design in less than six years" | production melts → AMS → MMPDS → component tests ([airframer](https://www.airframer.com/news/release/questek-s-ferrium-m54-steel-approved-in-mmpds)†) |
| **A20X / A205** (Al-Cu-Ag) | Aeromet (UK) | sand and investment castings, then LPBF powder of the same composition | dates not verified | casting alloy registered as A205 → AMS 4471 and 4482 (castings) and MMPDS for the castings → atomized → AMS 7033 for powder ([metal-am](https://www.metal-am.com/amts-a20x-aluminium-powder-secures-aerospace-recognition/)†) |
| **Al-Ce** casting alloys | DOE Critical Materials Institute (ORNL lead, Ames, LLNL) with Eck Industries | castings with no added heat treatment; later LPBF variants | exclusive licence 2017 | lab → pilot casts at Eck → licence; AM work redesigned with CALPHAD for AM cooling rates ([energy.gov](https://www.energy.gov/eere/success-stories/articles/eere-success-story-taking-aluminum-alloys-new-heights)†) |
| **Scalmalloy** (Al-Mg-Sc-Zr) | APWORKS (Airbus) | LPBF powder only | sold since 2013; Toyal production from 2017 | licensed powder producers → machine-maker parameter sets ([metal-am](https://www.metal-am.com/apworks-partners-toyal-scalmalloy-metal/)†) |
| **7A77** (nanoparticle-functionalized 7075) | HRL Laboratories | powder and LPBF parts | *Nature* 2017 → Aluminum Association registration in April 2019 | registrations 7A77.50 and 7A77.60L. A registration, not a qualification ([HRL](https://www.hrl.com/news/2019/04/15/hrl-laboratories-is-first-ever-to-register-new-3d-printed-alloy)) |
| **A6061-RAM2** | Elementum 3D with NASA (RAMFIRE) | LP-DED and LPBF | NASA award 2021 → hot-fire 2023–24 | 22 hot-fire starts on LOX/LH₂ and LOX/LCH₄ ([NTRS](https://ntrs.nasa.gov/citations/20240000197)†) |
| **GRCop-84 / -42** (Cu-Cr-Nb) | NASA Glenn | extruded wrought first, then LPBF | about 25 years | wrought → atomized powder → LPBF, with properties comparable to extruded ([NTRS](https://ntrs.nasa.gov/citations/20205008272)†) |
| **GRX-810** (ODS NiCoCr) | NASA Glenn | LPBF powder and parts | *Nature* 2023 → four co-exclusive licences in May 2024 | licensed powder producers ([NASA](https://www.nasa.gov/centers-and-facilities/glenn/nasa-licenses-3d-printable-superalloy-to-benefit-us-economy/)) |
| **ABD-900AM** (Ni superalloy) | Alloyed (Oxford spin-out) | AM powder | more than 5 years of R&D before launch | MMPDS Phase II needs **10 powder heats and 20 manufacturing lots** ([ASM AM&P, Sept 2025](https://static.asminternational.org/amp/202509/26/)†) |

**Discovery to use, by the MGI's own account:** "typically about 10 to 20 years from initial research to first
use" ([MGI white paper, 2011](https://mgi.gov/sites/mgi/files/materials_genome_initiative-final.pdf), p. 5).

**Evidence on whether lab-scale results carry over:**
- **RAP:** strength within about 10 % of conventional material (§5.8).
- **Sandia:** miniature AM bars were slightly weaker and much less ductile than wrought, and much less
  repeatable. About 2 % of bars, from one lot, set the low tail.
- **HEA buttons:** an 8 kg VIM study preferred VIM because non-consumable arc buttons "may produce
  non-representative and non-reproducible properties" ([JMEP 2015](https://doi.org/10.1007/s11665-015-1679-7)†).
- **Gap:** no study was found that follows an LPBF aluminum alloy from coupons to production-scale material.

## 13. How this was made, and gaps

- **How it was made:** four research passes, one each for casting, deformation processing, application
  testing, and high-throughput workflows and access. Each used vendor, standards-body, facility and DOI
  sources, and I spot-checked them (Crossref for DOIs; the vendor sheets for the AM rates and the
  METALLIC flyer). Facility and equipment statements are as each page gave them on 2026-12-02. Nothing was
  booked, and no one was contacted.
- **Gaps:**
  - arc-button cooling rates;
  - hydrogen and fluidity test details;
  - pilot DC and twin-roll casters;
  - lab extrusion presses;
  - current LIFT equipment;
  - whether BYU's rolling mill rolls hot;
  - whether BYU or Utah has a Gleeble;
  - Copper Development Association and NAVSEA casting specs for C63000 (only partly covered in §7.2);
  - the binder-jetting build rate.
