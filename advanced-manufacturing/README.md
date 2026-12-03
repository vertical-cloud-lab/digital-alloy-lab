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

**Video:** [*From grams to production*](https://www.youtube.com/watch?v=d2KUxwjWkuE) (8½ minutes, narrated) walks through this page: the
scale gap, the cooling-rate gap, what the equipment costs new and used, the gates for an alloy found on
prints, where to rent pilot scale, and the options in order. The voice is synthesized (Kokoro TTS), and
the script, with the numbers as spoken, is [`video/narration.md`](video/narration.md).

Files here:
- [`equipment.csv`](equipment.csv): one row per piece of equipment or service, with scale, examples,
  cost tier, where to get it, standards and source.
- [`costs.csv`](costs.csv): 155 sourced price records (new, used, and rent or service) for the rows of
  `equipment.csv` (§11). [`check_costs.py`](check_costs.py) re-checks the federal ones.
- [`figures/cost_ladder.gif`](figures/cost_ladder.gif) (and [`.png`](figures/cost_ladder.png)) and
  [`figures/cost_testkit.png`](figures/cost_testkit.png): the price charts in §11, drawn from `costs.csv`
  and [`figures/metal_per_run.csv`](figures/metal_per_run.csv).
- [`video/`](video/): the video's script ([`narration.md`](video/narration.md)) and renderer
  ([`make_video.py`](video/make_video.py), Kokoro TTS and matplotlib), which also draws the price charts.
- [`figures/cooling_rates.png`](figures/cooling_rates.png), drawn by
  [`cooling_rates.py`](figures/cooling_rates.py) from [`cooling_rates.csv`](figures/cooling_rates.csv), which gives
  each row's source.

**Cost tiers** (my estimates unless a public price is cited): **$** under $50k, **$$** $50–250k,
**$$$** $250k–1M, **$$$$** over $1M. These are wider bands than PR 263's. Sourced prices, new and used,
are in [§11](#11-what-the-equipment-costs-new-and-used).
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
  - **Not found at BYU, Utah or USU:** a Gleeble, a research foundry, a VIM furnace for ingots, an extrusion
    press, or a sheet-formability tester.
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
- **Approximate prices** ([§11](#11-what-the-equipment-costs-new-and-used), [`costs.csv`](costs.csv)):
  - discovery tools $5–30k new; screening tools about $80k–1.4M; pilot melting, forging and extrusion about
    $0.5–5M; production equipment tens of millions;
  - used lab tools often list at a tenth to a fifth of the cheapest new price;
  - renting Gleeble time ($50–280 an hour) or LPBF time ($105–300 an hour) costs far less than buying for a
    few runs.
- **Automation is uneven across the chain:**
  - **Synthesis:** robotic arc melters exist (NIMS, 0.5 g; UW–Madison's AlloyBot claims more than 100
    compositions a week).
  - **Testing:** robot-fed tensile frames hold up to 400 specimens, and Sandia ran more than 1,000
    automated tensile tests on printed bars.
  - **Thermomechanical processing and specimen preparation are still the bottleneck.** Every high-throughput
    bulk workflow found (RAP, BIRDSHOT) runs them by hand.
- **Qualification sets the timeline, not discovery:**
  - MGI puts first use at 10–20 years after initial research.
  - QuesTek's computationally designed M54 steel went from a clean-sheet design to flight qualification and
    an MMPDS listing in under six years.
  - An MMPDS program for a printed superalloy (ABD-900AM) calls for 10 powder heats and 20 lots.
  - So the lab's job at scale is to hand over a ranked, de-risked alloy with its process window, not an
    allowable.
- **Application tests split by scale** ([§7.2](#72-application-specific-testing-by-sector) by sector, with
  standard numbers; [§7.3](#73-what-forces-scale-up) and [§7.4](#74-small-specimen-surrogates)):
  - **Coupon tests the lab can run on prints and buttons now,** mostly in-house and under $1k each:
    - intergranular corrosion, exfoliation and sensitization (ASTM G110, G34, G66, G67);
    - cavitation erosion (G32), and galvanic and polarization tests;
    - conductivity, laser flash and wear;
    - indentation plastometry (E3499) or small punch (E3205) in place of tensile.
  - **Tests that need production-form material:** MMPDS allowables (10 heats and 10 lots, at least 100
    tests), a valid K_IC (10–25 mm thick in Al), short-transverse stress-corrosion cracking, ballistic V50,
    crush, casting radiography and weld qualification.
  - **Utah has no accredited commercial metals test lab;** the nearest are in Colorado and Arizona. USU's
    Space Dynamics Laboratory in Logan does outgassing tests.

## 1. Where the lab sits today

Every discovery step the lab runs now works on grams to about a kilogram of metal:

| Step | Scale now | Source |
|---|---|---|
| Ultrasonic atomization (AMAZEMET rePOWDER) | Charges of 169–180 g (Al) and 816–1,080 g (C63000 bronze). The best run, Oct 27, gave 984.6 g of powder below 250 µm, about 91 % of its charge. The Al runs so far made little powder. | [run table, PR 286](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/issue-219-20261125-2156/atomizer-runs/README.md) |
| LPBF (Utah Aconity MIDI) | About 1 kg to fill the hopper | [PR 52 review replies](../edison-trajectories/pr52-followup/pr52-review-replies.md), citing byu-vcl issue 77 |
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
| **2. Screening** | 0.2–10 kg | atomizer lots (0.2–1 kg) for LPBF or DED coupons; book, wedge and step molds; suction-cast or swaged rod; Gleeble cylinders; lab rolling | tensile ranking, cooling-rate sensitivity, hot-tearing ranking, hot-working window, strength of lab sheet (within about 10 % of conventionally processed sheet in RAP) | texture, r-value and earing; inclusion-controlled fatigue and toughness; production yield |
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
| Copper wedge or step mold | the cooling-rate range of castings, 0.25–100 K/s in one pour; dendrite arm spacing vs property | 0.1–1 kg | buy the molds ($); pour from a crucible furnace |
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

The same melt that makes a screening button can also be cast into a **feed rod for the rePOWDER**, which
takes 20 mm rod ([#152](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/152)). Whether the AM 500's
rod molds come in 20 mm is UNVERIFIED.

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
| Investment casting | — | — | the A20X / A205 route (§13) |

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
  - The same Scheil cracking indices the lab uses for LPBF printability rank these alloys too (S5 in PR 263).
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

These are the tests that decide whether an alloy is accepted for a use, beyond tensile and hardness.
- **Sources:** standard numbers, editions and titles were checked on astm.org's committee listings and on
  ISO, SAE, NASA, AWS, MIL, CSA, UL and VDA catalog pages in December 2026.
- **"Typical"** marks specimen sizes and durations from general practice that weren't checked against the
  standard's text.
- **Service cost per test** (my estimates): **S1** under $1k, **S2** $1–10k, **S3** $10–100k, **S4** over $100k.
  Equipment uses the $ tiers above; [§11](#11-what-the-equipment-costs-new-and-used) gives sourced prices
  for most of it.
- **Where:** "in-house" means a coupon test with glassware, a bath or the lab's potentiostat. Test labs are
  listed in §7.5.

**Aerospace structures (Al)**

| Need | Test and standard | Equipment | Specimen, time, cost | Where |
|---|---|---|---|---|
| High-cycle fatigue | constant-amplitude axial fatigue, ASTM E466-21; statistics by E3498-26 (E739 was withdrawn in 2024) | servo-hydraulic frame ($$); 20 kHz ultrasonic fatigue for ranking | 15–30 bars per S-N curve; 10⁷ cycles is about 4 days at 30 Hz; S2–S3 per curve | Westmoreland (WMTR), Metcut, IMR, LTI, Element, NIAR |
| Damage tolerance | fatigue crack growth, E647-24; spectrum loads counted by E1049 | the same frames, plus crack-length measurement | C(T) specimens; 1–3 days; S2 | the same |
| Fracture toughness | K_IC by E399-24, with B645-21 for aluminum; J and CTOD by E1820 (B646 for aluminum); K_R curves for sheet by E561-23 | the same; wide panels need large frames | a valid K_IC needs 10–25 mm thickness in Al (§7.3); S1–S2 | the same |
| Stress-corrosion cracking, 2xxx and 7xxx | alternate immersion in 3.5 % NaCl (G44-21) of short-transverse bars or C-rings (G47-26, G49-26, G38-26), rated by G64; residual strength by breaking load (G139); threshold on precracked double beams (G168-26); low-Cu 7xxx in boiling NaCl (G103) | immersion tank and stressing jigs, lab-built ($) | 10 days (2xxx) or 20 days (7xxx), typical; S2 | LTI, IMR, Element, WMTR |
| Exfoliation and intergranular corrosion | EXCO (G34-23) for 2xxx and 7xxx; ASSET (G66-23) for 5xxx; NaCl + H₂O₂ immersion (G110) for heat-treatable alloys; modified salt spray (G85) | beakers, a bath, metallography | coupons; 6–96 h; S1 | in-house |
| Sensitization of Al-Mg (Scalmalloy-type) | nitric acid mass loss, NAMLT (G67-24a), after sensitizing anneals | balance, bath | coupons; 24 h; S1 | in-house |
| Temper check | corrosion potential (G69-20) | potentiostat | minutes; S1 | in-house |

**Space and launch**

| Need | Test and standard | Equipment | Specimen, time, cost | Where |
|---|---|---|---|---|
| Ignition and burning in oxygen | NASA-STD-6001B (Change 3, 2025); mechanical impact in liquid and gaseous O₂ (G86); promoted combustion (G124-18); oxygen-service guides G94 and G88 | high-pressure O₂ test cells | small discs and rods; S2–S3 | NASA White Sands Test Facility, which runs an O₂-compatibility program for AM metals |
| Hydrogen embrittlement | disc rupture in He vs H₂ (F1459); tension in high-pressure H₂ (G142); slow strain rate (G129-21); permeation (G148) | autoclave load frames ($$$) | small bars; days; S2–S3 | [Sandia's Hydrogen Effects on Materials Laboratory](https://energy.sandia.gov/facilities/hydrogen-effects-on-materials-laboratory/) (gaseous H₂ above 100 MPa, 230–400 K); the [H-Mat consortium](https://www.energy.gov/cmei/fuels/h-mat-hydrogen-materials-compatibility-consortium) |
| Outgassing (coatings, seals and lubricants more than bare metal) | total mass loss and condensables, E595-15(2021) | micro-VCM apparatus ($) | hundreds of mg; 24 h at 125 °C; S1 | **USU Space Dynamics Laboratory, Logan** ([brochure](https://www.sdl.usu.edu/downloads/brochures/space-qualification.pdf)); NASA Goddard's outgassing database |
| Cryogenic properties | the [cryogenic report](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/issue-254-20261112-1637/cryogenic-testing-aerospace-alloys.md) | | | |

**Automotive**

| Need | Test and standard | Equipment | Specimen, time, cost | Where |
|---|---|---|---|---|
| Crash flow stress | high-rate tensile: ISO 26203-1:2025 (elastic-bar systems) and ISO 26203-2:2011 (servo-hydraulic, up to 10³ s⁻¹) | [Instron VHS](https://www.instron.com/en/products/testing-systems/dynamic-and-fatigue-systems/vhs-systems/) (to 25 m/s); [ZwickRoell HTM](https://www.zwickroell.com/products/dynamic-and-fatigue-testing-systems/servohydraulic-testing-machines/high-speed-testing-machine-htm/) (to 20 m/s) ($$$) | sheet dog-bones; S1–S2 per strain rate | no commercial provider confirmed |
| Crash fracture, bendability | VDA 238-100 plate bend (§5.7) | fixture on a universal frame ($) | about 60 × 60 mm, typical; minutes; S1 | in-house |
| Axial crush | no ASTM or ISO standard found; OEM specs | drop tower or sled | production extrusions; S2–S3 | OEM and supplier labs |
| Paint-bake response (6xxx) | no standard found; about 2 % prestrain, then 170–185 °C for about 20 min (UNVERIFIED) | frame and oven | sheet tensile; S1 | in-house |
| Corrosion | neutral salt fog (B117-26a); cyclic SAE J2334 and GMW14872; filiform on coated Al (D2803, ISO 4623-2) | cyclic cabinet with humidity control, e.g., [Q-Lab Q-FOG CRH](https://www.q-lab.com/crh) ($–$$) | panels; 4–12 weeks; S1–S2 | Q-Lab, LTI, Element |
| Casting soundness | radiography against reference films (E505-22 for die castings, E155 for castings); CT (E1570); leak testing (E432, E1003, E498) | X-ray or CT ($$–$$$); helium leak detector ($) | real castings; S1–S2 | IMR, Element, ATS |
| EV battery enclosures | torch and grit (TaG) and thermal runaway (BETR), UL 2596 | UL's rigs | plaques; S2 | [UL Solutions](https://www.ul.com/services/battery-enclosure-material-screening-bems-services) |

**Marine and naval (NAB, 5xxx)**

| Need | Test and standard | Equipment | Specimen, time, cost | Where |
|---|---|---|---|---|
| Uniform and localized corrosion | lab immersion (G31-21); natural seawater (G52-20); crevice (G78-20, written for stainless steels, adaptable) | tanks; crevice formers ($) | weeks in the lab, 1–5 years at sea; S1 or S2–S3 | [NASA Kennedy Corrosion Engineering Laboratory](https://www.nasa.gov/kennedy/partnerships/corrosionengineeringlaboratory/) (seawater flow tanks, beach site, outside customers) |
| Galvanic corrosion (NAB with steel or Ti; Al with fasteners) | couples, zero-resistance ammeter (G71, G82) | potentiostat | days to weeks; S1 | in-house |
| **Cavitation erosion** (propellers, pumps) | vibratory (G32-16(2021)e1); cavitating jet (G134-17(2023)) | 20 kHz ultrasonic horn ($) | Ø15.9 mm button, typical; 6–20 h; S1 | in-house |
| Erosion-corrosion and impingement | rotating apparatus (G73); jet impingement (G208, adapted); wear-corrosion synergy (G119) | jet rig plus potentiostat | days; S1–S2 | the Copper Development Association's [NAB jet-impingement study](https://archive.copper.org/applications/marine/nickel_al_bronze/NACE05233/) is a template |
| Biofouling | raft exposure (D3623, D6990) | raft | months; S2 | coastal sites |
| 5xxx sensitization | NAMLT and ASSET (above); marine plate spec B928 | | 24 h; S1 | in-house |
| NAB product acceptance | MIL-B-24480A (C95800 castings for seawater, excluding propellers; catalogs disagree on whether it is active); B148-24 (aluminum-bronze sand castings); B150/B150M-26 (aluminum-bronze rod, bar and shapes, including C63000); radiography of Cu castings (E272-21) | | castings; S2 | a foundry, plus IMR or Element |

**Defense and armor**

| Need | Test and standard | Equipment | Specimen, time, cost | Where |
|---|---|---|---|---|
| Ballistic resistance | V50, MIL-STD-662F (1997) | gun range, chronographs, witness plate | production plate; 6–10 shots per V50, typical; S2–S3 | H.P. White Laboratory, Aberdeen Test Center (both UNVERIFIED) |
| Al armor plate acceptance | MIL-DTL-46027 (5083, 5456, 5059); MIL-DTL-46063H (7039); MIL-DTL-32262 (6061 appliqué; Rev A adds weldable 6055); MIL-DTL-32341 (2139, 2195, 2060); MIL-DTL-32375 (7xxx appliqué). Titles of the last two UNVERIFIED | | plate lots | |
| Impact toughness | Charpy (E23-25); instrumented (E2298-25). FCC Al and Cu have no ductile-brittle transition, so this ranks rather than screens | BYU's Charpy tester (§1) | 10 × 10 × 55 mm; S1 | in-house |

**Electrical and thermal (Cu alloys)**

| Need | Test and standard | Equipment | Specimen, time, cost | Where |
|---|---|---|---|---|
| Conductivity | four-wire resistivity (B193-25); eddy current (E1004-23) | micro-ohmmeter; eddy-current meter such as the [Foerster SIGMATEST](https://www.foerstergroup.com/en/usa/products/sigmatest/) ($) | wire, strip or flat coupon; minutes; S1 | in-house (PR 263 recommends the meter) |
| Thermal diffusivity | laser flash (E1461); heat capacity by DSC (E1269); expansion (E228) | NETZSCH LFA 467 HT, to 1250 °C ($$) | Ø12.7 × 1.5–2.5 mm discs; hours; S1 | PR 263 |
| Softening resistance | isochronal anneals, then Vickers (E92-26) or conductivity; no dedicated standard | furnace and Vickers tester | S1 | in-house |
| Connector stress relaxation | E328-26 | bent-beam fixtures in ovens ($) | strip; about 1,000 h, typical; S2 | in-house |
| Strip formability and springs | bend formability of Cu strip (B820-26); bend ductility (E290-26); spring bending (E855-21); bending fatigue (B593-21) | bend dies ($) | minutes; S1–S2 | in-house |
| Fretting of contacts | G204-21; fretting fatigue (E2789); connector durability by resistance (B794) | tribometer with a fretting stage | hours; S1–S2 | in-house or a university |
| Benchmarks for Be-Cu replacements | Cu-Be strip (B194-22); Cu-Ni-Si and Cu-Ni-Sn strip (B422/B422M-22); spinodal Cu-Ni-Sn strip (B740-21) | | | |

**Joining**

| Need | Test and standard | Equipment | Specimen, time, cost | Where |
|---|---|---|---|---|
| Hot cracking | ISO 17641-1:2004 and ISO 17641-2:2015 (self-restraint tests); ISO/TR 17641-3:2005 (externally loaded: Varestraint, Transvarestraint, hot tensile) | custom Varestraint rig or a Gleeble ($$–$$$) | S2 | written for stainless steels and Ni alloys; extendable to Al |
| Aerospace welds | AWS D17.1/D17.1M:2024 (fusion welding for aerospace: Al, Mg, Ni, Fe, Co, Ti) | | production-thickness coupons; S2–S3 | |
| Structural Al welds | AWS D1.2/D1.2M:2026. It has no prequalified procedures, so every procedure must be qualified | | | |
| Weld tests | guided bend (E190-21); stress-corrosion specimens from weldments (G58) | | | |
| Friction-stir weldability | bead-on-plate and butt welds | BYU's friction stir center (§1) | plate | BYU |

**Biomedical (Mg)**

| Need | Test and standard | Equipment | Specimen, time, cost | Where |
|---|---|---|---|---|
| Biocompatibility | ISO 10993-1:2025 (the framework); ISO 10993-15:2019 (degradation products of metals) | outsourced program | S3–S4 | Nelson Labs, headquartered in Salt Lake City (its ISO 10993 scope UNVERIFIED) |
| In-vitro degradation | absorbable metals (F3268-26); characterization of absorbable metals (F3160-21) | 37 °C immersion, potentiostat | days to weeks; S1 | in-house |
| Localized and galvanic corrosion | cyclic polarization (F2129-25); galvanic (F3044-26) | potentiostat | hours; S1 | in-house |
| Corrosion fatigue | F1801-20; absorbable metals (F3744-26) | frame plus bath | S2–S3 | IMR |
| Device fatigue | bone plates (F382-24); screws (F543-23); spinal constructs (F1717-21) | | finished devices; S2–S3 | |

**Wear**

| Need | Test and standard | Equipment | Specimen, time, cost | Where |
|---|---|---|---|---|
| Sliding wear | pin- or ball-on-disk (G99-23); reciprocating (G133-26); block-on-ring (G77) | [Anton Paar TRB³](https://www.anton-paar.com/corp-en/products/details/trb3-pin-on-disk-tribometer/) (to 60 N, optional 450 °C; $–$$); Bruker UMT TriboLab ($$) | pins and discs; hours; S1 | in-house |
| Abrasion | dry sand and rubber wheel (G65) | G65 rig ($) | blocks; S1 | in-house |
| Galling (bronze bearings) | G98-23; couples (G196-24) | universal frame | S1 | in-house |
| Tribocorrosion | G119 | tribometer plus potentiostat | S1 | in-house |

**Other sectors, briefly:**
- **High temperature:** the [elevated-temperature report](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/issue-254-20261128-0845/elevated-temperature-and-mechanical-testing.md)
  covers creep (E139-24), hot tensile (E21-20), low-cycle fatigue (E606), thermomechanical fatigue (E2368-25),
  creep-fatigue (E2714-26) and oxidation (ISO 21608, ISO 13573). Hot-salt cracking is G41-24.
- **Nuclear:**
  - Ion irradiation (E521-25a; helium effects in E942-25) damages a layer micrometers deep, read by
    nanoindentation or TEM.
  - Neutron and ion irradiation and post-irradiation examination are available through DOE's
    [Nuclear Science User Facilities](https://nsuf.inl.gov/Home/Article/121): peer-reviewed, at no cost to the
    user. Rapid Turnaround Experiments finish within 9 months. The FY2026 first call closed Jan 29, 2026.
- **Hydrogen storage and transport:** CSA/ANSI CHMC 1-2026 covers metals for compressed hydrogen, and its
  Annex I keeps a screening test for Al alloys. SAE J2579 covers vehicle fuel systems. ASTM F1624 is for
  steel only.
- **Oil and gas:** sour service (NACE TM0177-2024, ANSI/NACE MR0175/ISO 15156) needs a specialist H₂S lab.
- **Finishing (anodized Al):**
  - Tests: coating mass (B137), thickness by eddy current (B244), seal quality (B680), stain resistance
    (B136), hard-coat abrasion (B1023). Specifications: B580-25 and ISO 7599:2018.
  - All are S1 and can be done in-house.
  - High-Si AM aluminum is commonly said to anodize dark and uneven; that wasn't checked here.
- **AM qualification:**
  - **AlSi10Mg material specs:** ASTM F3318-18, and SAE
    [AMS7030](https://saemobilus.sae.org/standards/ams7030-aluminum-alloy-100si-035mg-stress-relieved-hot-isostatic-pressed-hip-solution-treated-artificially-aged-produced-laser-powder-bed-fusion-l-pbf)
    (August 2024; L-PBF, HIP, solution treated and aged).
  - **No AMS was found for Al-Mg-Sc-Zr.** AMS7071 (A7050-RAM2) and AMS7062 (HPA1) are on the AMS-AM
    committee's list; their status is UNVERIFIED.
  - **Process and machine:** AMS7003A (the L-PBF process); ISO/ASTM 52904-24 (PBF for critical
    applications); 52930-21 (installation, operation and performance qualification of PBF-LB machines);
    52920-23 (production sites); 52941-26 (machine performance tests for aerospace).
  - **Post-processing and properties:** F3301-18a (thermal post-processing); ISO/ASTM 52908-23 (inspection
    and testing); F3122-24 (evaluating mechanical properties); F3637-23 (density); F3624-23 (surface
    texture).
  - **NDE:** E3166-20e1 (NDE of AM aerospace parts); E3353-22 (in-process optical and thermal monitoring of
    LPBF); E1570 (CT).
  - **Spaceflight:** NASA-STD-6030 (2021), which replaced MSFC-SPEC-3717.
  - **DED, for the Cu work:** the F3187-16(2023) guide.

### 7.3 What forces scale-up

**MMPDS** is the handbook of design allowables for aerospace metals. Its data requirements (Battelle's
[2015 overview](https://www.mmpds.org/wp-content/uploads/2015/03/mmpds_2015_statistical_property_analysis_overview.pdf)):

| Basis | Minimum data |
|---|---|
| A- and B-basis, primary tensile, computed directly | 10 heats and 10 lots, at least 100 tests; a non-parametric A-basis needs 299 |
| Secondary properties (compression, shear, bearing) | 3 heats and 10 lots, 20 paired tests |
| S-basis | the specification minimum |
| AMS specification minima | 3 heats, 30 tests |

- **What the bases mean:**
  - **A-basis** is the lower of T99 (a value 99 % of the population exceeds, at 95 % confidence) and the
    specification minimum.
  - **B-basis** is T90.
- **How data reach the handbook:**
  - MMPDS needs a public specification (AMS or ASTM), so one has to be written first if none exists.
  - The producer generates the data **from production material**.
  - Battelle runs the statistics, and a government–industry committee reviews the data each year.
- **AM data:** [Volume II](https://www.mmpds.org/wp-content/uploads/2025/05/Slick-Sheet_884_Metallic-Materials-Properties-Development-and-Standardization-MMPDS.pdf)
  (July 2024) covers process-intensive materials, including AM, with C-, D- and S-basis values. Battelle notes
  that these need a larger sample.
- **Writing an AMS:** an SAE committee (AMS-AM for AM metals) drafts and ballots it. Registering the alloy
  designation (the Aluminum Association for Al, UNS for Cu) is a separate step, not checked here.

**Tests that need production-form material**, because lab samples miss ingot segregation, texture, thick-section
quench and, for AM, machine-to-machine and powder-reuse variation:
- **Valid K_IC.** E399 needs thickness B and crack length a of at least 2.5(K_IC/σ_YS)². At K_IC = 30 MPa√m that
  is B ≥ 25 mm for a 300 MPa yield strength (a C(T) about 60 mm wide), and B ≥ 10 mm at 475 MPa.
- **Short-transverse SCC** needs thick plate. An AM build direction isn't equivalent.
- **Wide-panel K_R curves** (E561).
- **Ballistic V50** and armor-plate lot acceptance.
- **Axial crush** of extrusions.
- **Casting radiography and leak tests,** on real castings.
- **AWS D17.1 and D1.2 weld qualification,** on production-thickness joints.
- **Natural seawater and atmospheric exposure,** which takes panels and years.
- **NAB casting acceptance** to MIL-B-24480.
- **Implant device fatigue** (F382, F543, F1717), on finished devices.

### 7.4 Small-specimen surrogates

What the lab can run on prints and buttons now, and how far each result carries:

| Full-size test | Surrogate | Standard | Specimen | How well it agrees |
|---|---|---|---|---|
| Tensile (E8, B557) | indentation plastometry (PIP) | E3499-25 | a few mm thick; about 72 mm³ against 2,100 mm³ for a sub-size E8 bar; 5–15 min | yield, UTS and work hardening in homogeneous, near-isotropic metal. Gives no elongation. Strongly anisotropic AM builds are a limitation. Plastometrex PLX-Benchtop ($$, estimate) |
| Tensile, creep, toughness ranking | small punch | E3205-26; EN 10371:2021 | discs about Ø8 × 0.5 mm, typical | UTS is good with a correlation for each alloy class; yield fair; toughness qualitative; creep ranks only. Reviews: [J. Mater. Sci. 2021](https://doi.org/10.1007/s10853-021-05929-8), [NIST IR 8303](https://doi.org/10.6028/NIST.IR.8303) |
| Tensile | shear punch | none | thin discs | reported to track tensile better than small punch does (a 2022 *Materials & Design* paper; details UNVERIFIED) |
| Tensile | sub-size and mini tensile | E8 sub-size; B557 | 10–25 mm gauge, typical | strength good; elongation depends on size, porosity and surface |
| S-N fatigue | 20 kHz ultrasonic fatigue | none found | small hourglass | ranks very-high-cycle behavior; not allowable-grade |
| K_IC, crack growth | mini C(T), J-integral | E1820 | small | K_IC invalid below the size limit; J usable for ranking |
| SCC | slow strain rate on small bars | G129-21 | small bars | ranking only; no short-transverse threshold |
| Intergranular corrosion, exfoliation, sensitization, cavitation, conductivity, thermal diffusivity | the standard test itself | G110, G34, G66, G67, G32, E1004, E1461 | already coupon-scale | full value, provided the coupon's thermal history matches the product |
| Immersion and salt-fog corrosion | robotic electrochemistry, scanning droplet cell | G5, G59, G61, G102, G69 | mm-scale | good for ranking pitting and passivity; fair against immersion and salt fog; poor for SCC and exfoliation |

### 7.5 Test labs

| Lab | Where | What was confirmed on its site |
|---|---|---|
| Westmoreland Mechanical Testing & Research (WMTR) | Youngstown, PA; a UK site | Charpy, corrosion, creep, CTOD, low- and high-cycle fatigue, fracture toughness |
| IMR Test Labs | Lansing, NY; labs in Ithaca NY, Louisville KY, Portland OR | ISO 17025 and Nadcap; fatigue, corrosion |
| Metcut Research | Cincinnati, OH | mechanical testing of metals, 300+ machines |
| Laboratory Testing Inc. (LTI) | near Philadelphia, PA | Nadcap and A2LA; fatigue, crack growth, fracture, salt spray, cyclic corrosion |
| Element | a network | Nadcap aerospace mechanical and corrosion testing (no Utah site confirmed) |
| Applied Technical Services (ATS) | includes Denver, CO and Phoenix, AZ | A2LA ISO 17025 tensile and metallurgy |
| Touchstone Testing Lab | Triadelphia, WV | A2LA; mechanical, corrosion, failure analysis |
| Test Metals | Colorado | ISO 17025; tensile, hardness, Charpy |
| NIAR, Wichita State | Wichita, KS | aerospace static and fatigue testing |
| Q-Lab | Homestead, FL; Saarbrücken, Germany | cyclic corrosion |
| UL Solutions | — | UL 2596 battery-enclosure tests |

- **In Utah:** no accredited commercial metals test lab was found. USU's Space Dynamics Laboratory (Logan)
  does outgassing and thermal vacuum. Nelson Labs (Salt Lake City) does medical-device testing. The nearest
  metals labs are ATS in Denver and Phoenix and Test Metals in Colorado.
- **Government facilities** (agreement types UNVERIFIED unless stated):
  - NASA White Sands (oxygen compatibility; open to private firms since 1980);
  - NASA Kennedy's corrosion lab (seawater and beach exposure, through KSC partnerships);
  - Sandia's hydrogen lab and H-Mat;
  - DOE NSUF (irradiation, at no cost to the user; see above).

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
- **Application tests** that decide marine use are in §7.2, notably cavitation erosion, erosion-corrosion
  and galvanic corrosion, and NAB castings are accepted to MIL-B-24480A and ASTM B148.
- **Conductor alloys** (Cu-Cr-Zr, Cu-Ni, possible Be-Cu replacements) go through continuous casting, then
  drawing or swaging, and conductivity. NASA's GRCop alloys show the path: extruded wrought first, then LPBF
  (§13).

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
| **Test labs** | §7.5 and the #254 reports | quote |

**Funding instruments for pilot equipment:**
- **NSF MRI** ([NSF 23-519](https://www.nsf.gov/funding/opportunities/mri-major-research-instrumentation-program/nsf23-519/solicitation)):
  Track 1 >$100k to <$1.4M; Track 2 $1.4–4M; cost share waived.
- **DoD DURIP:** $50k–$3M, no cost share. The FY2027 deadline (Oct 16, 2026) has passed, so the next
  cycle is probably fall 2027.
- `alloy-workflow-review.md` §6 has the wider funding picture.

## 11. What the equipment costs, new and used

![Animated chart: metal per run and approximate price for each piece of processing equipment, tier by tier](figures/cost_ladder.gif)

*Metal per run (left) and approximate price (right) for the processing equipment in §4 and §5, from
discovery to production. Blue bars span the new prices found for each row; orange rings are used listings.
Drawn by [`video/make_video.py`](video/make_video.py) (`python make_video.py figures`) from
[`costs.csv`](costs.csv) and [`figures/metal_per_run.csv`](figures/metal_per_run.csv); a still version is
[`figures/cost_ladder.png`](figures/cost_ladder.png).*

- **The data:** [`costs.csv`](costs.csv) has 155 price records for 40 of the 79 rows in `equipment.csv`:
  104 new prices, 35 used listings and 16 rental or service rates. Each record gives its source link, the
  figure as the source gave it, what the figure covers (installation, options, VAT), and how well it matches
  the row: exact, comparable, partial or weak. The figures and the table below use only exact and comparable
  records.
- **New prices** come from federal purchase records (USAspending, and NSF awards), public tenders (UK
  Contracts Finder and Find a Tender, EU-Supply), a company filing, dealer price pages and press releases.
  [`check_costs.py`](check_costs.py) re-checks all 81 federal records against the USAspending and NSF APIs;
  on 2026-12-03 every amount and start year matched.
- **Used prices** are asking prices on Machinio, LabX, Exapro and Machineseeker, read on 2026-12-03 in a
  headed Chrome browser on the GitHub runner. Its traffic left through one of the lab's Raspberry Pis on
  BYU's network, and it was driven with ordinary pointer, scroll and keyboard input. eBay sent every search
  to a sign-in page, so no eBay prices are included.
- **Currency:** 2026 prices in euros and pounds are converted at the ECB reference rates of 2026-12-02
  (1.09 dollars per euro, 1.30 per pound), older ones at a rate for their year; each record gives its rate.
- **Read them as orders of magnitude.** A purchase record often bundles installation, training or
  accessories. A used listing is an asking price without installation, service or software, so it is a
  floor rather than a quote. Prices from the lab's partner companies are left out on purpose.
- **Cost tiers:** where the sourced prices disagreed with the tiers in `equipment.csv`, the tiers were
  changed: E029 and E031 (now `$$-$$$$`) and E038 (`$$$ new; $-$$ used`).

**What it comes to:**
- **Discovery tools cost $5–30k new:** arc melters, jeweler's rolling mills and heated bench presses. Lab
  SPS/FAST presses are the exception, at $140k–1.4M.
- **Screening tools:** suction or tilt-cast arc melters $79–250k; lab HIPs $150k–1.4M; single-laser LPBF
  printers in the EOS M 290 class $530k–1.4M in federal purchases. Used induction melters list at $5–13k and
  used vacuum casters at $31–40k.
- **Pilot melting, forging and extrusion: about $0.5–5M.** VIM furnaces $540k–1.3M, a 1,500 t forging press
  $1.1M, a pilot gas atomizer $2.4M, a cold-spray system $4.9M.
- **Production: tens of millions.** A 16,000 t gigacasting press more than $14M, production HIPs $20–22M,
  extrusion press lines $30–54M, and one aluminum CASH line about $180M.
- **Used lab tools often list at a tenth to a fifth of the cheapest new price:** an SLM 280 printer at $71k,
  a Dr. Sinter SPS press at $25k, a 1986 lab HIP at $30k, a servo-hydraulic frame at $37k. Large furnaces
  hold their value: a used 450 lb VAR/ESR furnace lists at $1.1M, about 60% of the one new price found.
- **Renting beats buying for a few runs:** Gleeble time costs $50–280 an hour against $590k–2M to buy one;
  LPBF time $105–300 an hour plus powder; a lab HIP run $525–1,050 at Northwestern; a commercial HIP run
  $2.6–4.3k and a contract VIM order about $18–19k (both NASA purchases).
- **Test equipment:** conductivity meters, flaw detectors and ultrasonic processors under $20k; corrosion
  cabinets mostly $9–52k; tribometers and Charpy testers $54–130k; spark OES, laser flash and indentation
  plastometers $52–270k; servo-hydraulic frames $150–360k; Gleebles, serial-sectioning robots and CT
  scanners $410k–2M.

![Chart: new price ranges and used listings for the test and characterization equipment](figures/cost_testkit.png)

**By row.** Each cell is the range over the exact and comparable records, with their count in brackets;
every record is in [`costs.csv`](costs.csv).

| Step | Item (`equipment.csv` id) | New, USD (records) | Used, USD (listings) | Rent or service (records) |
|---|---|---|---|---|
| Melting and casting | Small arc melter (E001) | $19k–30k (2) | — | — |
|  | Arc melter with tilt and suction casting (E002) | $100k–250k (3) | — | — |
|  | Arc melter (E003) | $79k (1) | — | — |
|  | Vacuum tilt caster (jewelry industry) (E006) | — | $31k–40k (2) | — |
|  | Crucible furnace with book, wedge, step and test-bar molds (E007) | — | $5k–13k (3) | — |
|  | VIM, VAR and ESR (E010) | $540k–1.8M (4) | $1.1M (1) | — |
|  | Contract VIM and arc melting (E013) | — | — | $18k–31k per order (3) |
|  | 3D sand printer (E014) | $960k–1.4M (2) | — | — |
|  | HPDC cell (E017) | — | $48k–130k (2) | — |
|  | Gigacasting press (E018) | $14M (1) | — | — |
| Melt quality | Spark optical emission spectrometer (E021) | $52k–270k (5) | $16k–41k (2) | — |
| Powder | Lab close-coupled gas atomizer (E026) | $2.4M (1) | — | — |
| Consolidation | SPS/FAST press (E029) | $140k–1.4M (8) | $25k (1) | — |
|  | Lab HIP (E031) | $150k–1.4M (4) | $30k (1) | $525–1.1k per run (1) |
|  | Production HIP with quench (E032) | $20M–22M (2) | — | $2.6k–4.3k per run (3) |
| AM | Single-laser LPBF (E035) | $530k–1.4M (5) | $71k (1) | $105–300 per hour (2) |
|  | 12-laser LPBF (E036) | — | $660k (1) | — |
|  | Cold-spray AM (E037) | $4.9M (1) | — | — |
|  | WAAM cell (E038) | $420k (1) | $23k–89k (2) | — |
| Deformation | Bench rolling mill (E041) | $5.4k–6.3k (2) | — | — |
|  | Lab rolling mill (E042) | — | — | $315–630 per hour (1) |
|  | Pilot hot and cold mills (E043) | — | $88k (1) | — |
|  | Hot and cold tandem mills; CASH lines (E044) | $180M (1) | — | — |
|  | Heated-platen bench press (E045) | $12k–24k (2) | $1.4k–33k (5) | — |
|  | Press forge (E046) | $1.1M (1) | — | — |
|  | Extrusion press (E048) | $1.7M–54M (3) | $25k (1) | — |
|  | Gleeble (E053) | $590k–2M (5) | — | $50–280 per hour (2) |
|  | Quench and deformation dilatometer (E055) | $290k (1) | — | — |
| Quality control | Eddy-current conductivity meter (E057) | $7.6k–9.3k (2) | — | — |
|  | Ultrasonic, radiography and CT (E058) | $9.5k–1.5M (6) | — | — |
| Testing | Servo-hydraulic fatigue frame (E059) | $150k–360k (3) | $37k (1) | $32–200 per hour (1) |
|  | Ultrasonic cavitation rig (E062) | $6.3k–10k (2) | — | — |
|  | Cyclic corrosion cabinet (E063) | $9k–230k (8) | $2.6k–14k (6) | — |
|  | High-speed tensile frame (E064) | $760k (1) | — | — |
|  | Laser flash apparatus (E071) | $130k–180k (2) | — | — |
|  | Pin-on-disk tribometer (E072) | $64k–97k (2) | — | — |
|  | Indentation plastometer (E073) | $130k–160k (3) | — | — |
|  | Charpy and Izod tester (E076) | $54k–130k (4) | — | — |
| Specimen preparation | Automated grinding and polishing line (E078) | $62k–130k (3) | $2.6k–60k (3) | — |
|  | Robotic serial sectioning (E079) | $410k–840k (3) | — | — |

- **Not priced yet: 39 rows.**
  - **No purchase price to find:** services and research builds, such as contract melting centers, DOE
    facilities, robotic and self-driving melters, and irradiation and hydrogen test labs.
  - **Simple fixtures:** wedge and hot-tear molds, bend and small-punch fixtures.
  - **Equipment still missing a price:** DC and upcast casters, inclusion counters, small gas and VIGA or
    EIGA atomizers, industrial SPS, EBAM and AFSD machines, sheet-metal testers, hot-form-and-quench and
    servo presses, multi-hit mill simulators, furnaces, and robot-fed tensile frames.

## 12. Options, in order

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

## 13. Case studies: from discovery to production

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

## 14. How this was made, and gaps

- **How it was made:** four research passes, one each for casting, deformation processing, application
  testing, and high-throughput workflows and access. Each used vendor, standards-body, facility and DOI
  sources, and I spot-checked them (Crossref for DOIs; the vendor sheets for the AM rates and the
  METALLIC flyer). Facility and equipment statements are as each page gave them on 2026-12-02. Nothing was
  booked, and no one was contacted.
- **Prices (§11):** gathered on 2026-12-03 from public purchase records, tenders, filings, dealer pages and
  used-equipment marketplaces, as described in §11; the federal records are re-checked by
  [`check_costs.py`](check_costs.py). No quotes were requested.
- **Video:** the narration is [`video/narration.md`](video/narration.md), voiced by Kokoro TTS (`af_heart`),
  with frames drawn by [`video/make_video.py`](video/make_video.py) from this folder's CSV files.
- **Gaps:**
  - arc-button cooling rates;
  - hydrogen and fluidity test details;
  - pilot DC and twin-roll casters;
  - lab extrusion presses;
  - current LIFT equipment;
  - whether BYU's rolling mill rolls hot;
  - whether BYU or Utah has a Gleeble;
  - the binder-jetting build rate;
  - prices for 39 rows of `equipment.csv` (§11), and eBay sold prices, which need a signed-in account.
