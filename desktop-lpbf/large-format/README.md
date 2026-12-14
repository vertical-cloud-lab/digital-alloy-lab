# Large-format modular LPBF: moving gantry, tracking optics, local powder dosing and inline layer checks

Curiosity study for [issue #441](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/441), 2026-12-14.
Stacked on [PR 294](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294) (`claude/desktop-lpbf-fast-track`),
in [PR 443](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/443). It uses the largest-parts study of
[issue #442](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/442)
([`largest-lpbf-parts/`](largest-lpbf-parts/README.md), PR 444) for "is LPBF too slow?".

**The funding call behind it:** NASA SBIR **ENABLE.01.27A, "Hybrid Additive Manufacturing for Large-Scale Metal
Components"**, lead center MSFC, SBIR only, closing **2027-01-20 at 5 pm ET**
([NASA Appendix 27A-I](https://www.nasa.gov/wp-content/uploads/2024/01/nasa2026-2027sbirsttrbaaappendix27a-isbir.pdf),
pages 8-11; [BW&CO's page](https://www.bwcoconsulting.com/fod/enable-01-27a); the ranked list in `funding/sbir-sttr/` on
`main`, [issue #437](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/437)).

Every number below has a source link, comes from a script in this folder (named), or is labeled "estimate".

<!-- ANSWER -->

## Contents

1. [The funding call, and where large-format LPBF fits it](#1-the-funding-call-and-where-large-format-lpbf-fits-it)
2. [The concept as studied](#2-the-concept-as-studied)
3. [Timing: is LPBF too slow, and how much of a build is powder?](#3-timing-is-lpbf-too-slow-and-how-much-of-a-build-is-powder)
4. [Motion: can a moving gantry hold the stitch?](#4-motion-can-a-moving-gantry-hold-the-stitch)
5. [Powder: local dosing and leveling](#5-powder-local-dosing-and-leveling)
6. [Inline checks before lasing](#6-inline-checks-before-lasing)
7. [Gas and atmosphere at large scale](#7-gas-and-atmosphere-at-large-scale)
8. [Prior art: what others built, and why](#8-prior-art-what-others-built-and-why)
9. [Alternatives and the comparison table](#9-alternatives-and-the-comparison-table)
10. [A one-module demonstration at FT-1 scale](#10-a-one-module-demonstration-at-ft-1-scale)
11. [Done and not done](#11-done-and-not-done)
12. [Files and how to rerun](#12-files-and-how-to-rerun)

## 1. The funding call, and where large-format LPBF fits it

What ENABLE.01.27A asks for ([Appendix 27A-I](https://www.nasa.gov/wp-content/uploads/2024/01/nasa2026-2027sbirsttrbaaappendix27a-isbir.pdf), pages 8-11):

- **Parts over 1 m** made "while meeting flight-critical requirements", by **combining additive methods**. "Laser Powder
  Bed Fusion (LPBF) seed parts with Laser Powder Directed Energy Deposition (LPDED) extensions, are of particular
  interest." NASA wants "demonstration of the first category" (combined process physics), "to create larger, more
  complex structures than what is currently possible with a single additive method".
- **The state of the art it wants to beat:** parts "made within a single cell, usually combining Directed Energy
  Deposition (DED) methods combined with Computer Numerical Control (CNC) machining", and LPBF chambers with LP-DED
  nozzle extensions that "were joined post-process as opposed to directly printing a DED nozzle to the PBF 'seed
  part'". Meter-scale hybrid parts are at TRL 3.
- **Critical gaps:** scale; "measurement-to-model alignment"; materials properties control; and qualification across
  combined methods. On alignment the text says "if a build or component is solidly attached to a build plate in a
  single manufacturing unit, reliable measurement and feedback can be informed by sensor suites within that unit",
  which "does not always hold true if the part is ... passed between multiple manufacturing units". The data it lists
  for certification include "real time positioning values".
- **Phase I deliverables:** (1) a down-select of at least two AM methods to combine for meter-scale parts (rings,
  domes, struts, nozzles); (2) 2-3 key challenges, with process and material modeling; (3) mitigations, with
  modeling; (4) a qualification plan for a fracture-critical part (a tailored NASA-STD-6030 is fine); (5) metrology,
  microstructure and properties on an exemplar section. **Phase II** needs a full-scale first article "whose
  dimensions exceed a 1 cubic meter build volume". TRL 3-5 at the end.
- **Applications named:** large rocket engine components, rocket body structures, staging adapter rings, truss and
  support frames, cryogenic tanks, habitat structures, power infrastructure, airlock interfaces, refueling manifolds,
  surface vehicles.

**Large-format LPBF on its own** answers the scale gap, but it is "a single additive method", which the call says it is
not seeking as the focus. A proposal built only on a bigger powder bed would score as off-topic.

**Large-format LPBF with DED fits well, if both live in one cell.** The gantry studied here can carry an LP-DED head on
the same bridge as the galvo heads. With local dosing (section 5), powder sits only inside printed walls, so the rest of
the plate is open for DED. Then:

| what the call asks | how a hybrid gantry cell answers it | where in this study |
|---|---|---|
| LPBF seed parts with LP-DED extensions, printed on, not joined | DED deposits straight onto the LPBF section without moving the part | sections 2, 9 |
| Parts over 1 m, Phase II over 1 m³ | the bay grows by bolting on rail and bed modules | section 2, renders |
| Measurement-to-model alignment in one unit | one plate, one set of fiducials and one profilometer for both processes | sections 4, 6 |
| "Real time positioning values" for certification | the encoder and fiducial log of every exposure, and a height map of every layer | sections 4, 6 |
| 2-3 key challenges, modeled (Phase I item 2) | stitch error at meter scale (`motion_budget.py`), layer time against laser count (`timing_model.py`), gas cover (`powder_gas.py`, PR 397's CFD) | sections 3, 4, 7 |
| Exemplar section (Phase I item 5) | the FT-1-scale module demonstration | section 10 |

What `funding/sbir-sttr/` already says still holds: the subtopic is SBIR only, so a small business must be prime, and it
ranked 3 of 5 for fit because "a partner with large DED has to prime". This study adds that a moving-gantry LPBF is a
natural host for the DED head, which strengthens the lab's half of such a proposal.

## 2. The concept as studied

![The modular gantry bay](out/cad/render_gantry_bay_overview.png)

*The gantry bay (`concept_cad.py`, `concept_render.py`): three 1 m x 2 m bed modules on screw jacks in a pit, a steel
box bridge with 8 galvo heads on their own carriages, a traveling argon shroud, and ahead of the fields a row of line
profilometers, a leveling roller and a slot doser. A 1.6 m ring grows inside printed walls. The ghosted module at the
right shows how the bay extends. All sizes are concept estimates.*

![The head row, close up](out/cad/render_gantry_bay_heads.png)

![The row of tools in profile](out/cad/render_gantry_bay_tools.png)

*Close up, and a cutaway from the side with the columns hidden: going against the direction of travel, the slot doser
lays the dose, the roller levels it, the line profilometer measures it, and then the galvo heads lase it through the
shroud's window (one head's 400 mm field shown). The shroud's inlet and outlet manifolds run along the bridge.
`out/cad/gantry_bay.step` and `rotary_bed.step` hold the geometry.*

Sterling's idea, as tested here, and what the study changed:

1. **Motion and optics.** A portal on long X rails moves slowly and continuously while each galvo head scans a 400 mm
   field. The scan controller adds the gantry's encoder position to every command ("on the fly"), so the field slides
   along X with no seams in that direction. Heads ride their own carriages on the bridge, so the work can be shared
   across the bridge. Fiducial targets every 250 mm along the pit rim, and a camera on each head, re-register the
   heads to the plate.
   - **Changed: Z moves to the bed, not the gantry.** If the bridge climbs its columns as the part grows, the portal
     softens: its first mode falls from 39 Hz (bridge 0.6 m above the carriages) to 15 Hz (1.4 m), and its floor-driven
     spot motion grows about sevenfold (section 4). The bay instead lowers its bed modules on screw jacks, ganged for
     parts that span modules, and keeps the bridge low.
2. **Powder.** A slot doser lays a measured dose along the bridge, a roller levels it, and the powder goes only inside
   printed containment walls 15 mm off the part (section 5). The lab's doser tube line is the starting point, but its
   tubes are too slow at this scale, so the bay uses a slot or fluted-roller feeder.
3. **Inline checks.** Six line profilometers 50 mm ahead of the fields measure each strip's height before the laser
   reaches it, and the dose's weight gives its packing (section 6). A strip that fails is leveled again or skipped
   and flagged.
4. **Gas.** A light enclosure holds the argon, and a recirculating shroud under the heads keeps the flow over the
   fields (section 7).

## 3. Timing: is LPBF too slow, and how much of a build is powder?

### 3.1 What real large builds take (PR 444)

From [`largest-lpbf-parts/`](largest-lpbf-parts/README.md), built for this question:

- **The largest one-piece LPBF parts** are 1.3-2.8 m across. All are makers' show parts with no published build time,
  except LEAP 71's 1.3 m, 43.5 kg thruster: 354 h without a stop on an Eplus3D machine.
- **Real builds over 1 L ran at a median of 26 cm³/h** (range 4-126, n = 7), and **5.6 cm³/h per laser** (range
  1.4-10.7, n = 10), against makers' "up to" figures of 25-100 cm³/h per laser.
- **Build time grows as V^0.60** over 19 builds: T ≈ 1.13 h x V^0.60, V in cm³ (R² = 0.69). That gives 280-420 h for
  10-20 L of metal: **meter-scale parts take 1-3 weeks today.**
- **Recoating alone adds about 3-6 days at 1.5 m of height** (estimate there: 25,000 layers at 60 µm and about 10 s a
  layer).

### 3.2 The timing model

[`timing_model.py`](timing_model.py) schedules real layer geometry rather than an average rate. For each part it
rasterizes the layers, splits the lasing between lasers or heads by where they can reach, and adds what each
architecture spends on powder, checks and moves. Inputs are in [`timing_inputs.csv`](timing_inputs.csv) and
[`machines.csv`](machines.csv), each with a source or the label "estimate": EOS data-sheet build rates (IN718 at
4.2 mm³/s on 400 W; 8.4 mm³/s at 1 kW is an estimate), an EOS M 290's measured 9.3 s recoat
([Chalmers](https://research.chalmers.se/publication/530198/file/530198_Fulltext.pdf)), and NASA's measured LP-DED
rates (49-82 cm³/h at 2.0-2.6 kW, [Gradl et al. 2021](https://doi.org/10.2514/6.2021-3236)). Parts are four archetypes
scaled by size D: a flanged ring (D x 0.3 D), a channel-wall nozzle (D tall), a 3 % lattice truss and a 25 % solid
block. [`timing_summary.py`](timing_summary.py) makes the tables below.

**A check against PR 444:** the model's fixed array runs a 1 m IN718 nozzle at 5.5 cm³/h per laser, inside the measured
range and close to its median of 5.6. The model's hours are a lower bound (80 µm layers at 1 kW, no supports), so the
set-ups should be compared with each other rather than with real builds.

Build time for IN718 parts, spreading at 100 mm/s (model). The fixed array has one 1 kW laser per 400 mm field over the part's bed; every other set-up has the lasers shown. The PR 444 column is its fit to real builds, for scale:

| IN718 part | solid (L) | real builds, PR 444 fit | fixed array | gantry, 8 heads | gantry train, 2 x 4 | roaming heads, 4 | rotary bed, 8 | LP-DED, 1 head | wire arc DED, 1 torch |
|---|---|---|---|---|---|---|---|---|---|
| ring, 1 m | 10 | 275 h | 49 h (16 lasers) | 71 h | 69 h | 134 h | 74 h | 146 h | 63 h |
| ring, 2 m | 35 | 586 h | 120 h (36 lasers) | 192 h | 194 h | 368 h | 204 h | 528 h | 235 h |
| nozzle, 1 m | 8 | 238 h | 87 h (16 lasers) | 82 h | 69 h | 117 h | 77 h | 151 h | 85 h |
| nozzle, 2 m | 31 | 545 h | 279 h (36 lasers) | 301 h | 315 h | 470 h | 308 h | 604 h | 342 h |
| truss, 1 m | 15 | 355 h | 119 h (16 lasers) | 193 h | 190 h | 374 h | - | n/a | n/a |
| truss, 2 m | 120 | 1,230 h | 419 h (36 lasers) | 1,508 h | 1,508 h | 2,991 h | - | n/a | n/a |
| block, 1 m | 60 | 813 h | 312 h (8 lasers) | 302 h | 299 h | 594 h | - | 788 h | 283 h |
| block, 2 m | 480 | 2,816 h | 839 h (24 lasers) | 2,386 h | 2,381 h | 4,752 h | - | 6,300 h | 2,260 h |

![Build time against part size, IN718](out/timing/fig_build_time_vs_size_in.png)

### 3.3 Is LPBF too slow for large parts?

- **Not for meter-scale shells, nozzles and rings** with 10-30 L of metal. Today's machines take 1-3 weeks (PR 444),
  and an 8-head gantry or an 8-laser rotary bed would build a 1 m IN718 nozzle in about 80 h and a 2 m one in about
  300 h (model).
- **Yes for solid parts of hundreds of kilograms.** A 2 m IN718 block (480 L) takes about 840 h on a 36-laser array and
  2,400 h on the 8-head gantry (model). One wire-arc DED torch takes about 2,300 h (model, at 2 kg/h, an estimate),
  and torches are cheaper to add than galvo heads. PR 444 reached the same split: LPBF for thin walls and channels,
  DED and WAAM for mass.
- **That split is ENABLE.01.27A's hybrid:** LPBF where the walls are thin, DED where the metal is thick.

### 3.4 Is powder spreading a significant share of the time?

**Sterling's guess holds for one laser and fails for many.** With one laser the lasers are busy and the recoat hides
in the lasing time; as lasers are added, lasing shrinks but the recoat stays.

![Recoat share against laser count](out/timing/fig_recoat_share_vs_lasers.png)

- **In the model:** with a 15 s recoat on a 1.1 m bed, recoating is 4 % of a 1 m ring's build with 1 laser, 24 % with
  8 and 71 % with 64; for the 1 m nozzle it is 10 %, 48 % and 88 % ([`fig_recoat_share_vs_lasers.csv`](out/timing/fig_recoat_share_vs_lasers.csv)).
  Fixed arrays sized to cover 1-2 m beds (16-36 lasers) spend **32-62 % of the build recoating** at 100 mm/s.
- **Measured:** coating averaged **36 % of build time, and up to 60 %**, over 25 production jobs
  ([Rudolph and Emmelmann 2018](https://doi.org/10.1016/j.procir.2017.12.197)). Four lasers built the same plate
  only 2.74 times faster than one ([Wong et al. 2019](https://doi.org/10.1007/s00170-019-04417-3), via PR 444).
  Renishaw's TEMPUS fires the lasers while the recoater moves, which removes "up to nine seconds of build time from
  every layer" and makes some builds "up to twice as fast"
  ([Renishaw brochure, 2024](https://www.renishaw.com/media/pdf/en/96341de974c64706b0b6700b7c138e0a.pdf)), so recoating
  was up to half of those builds.
- **What fixes it is overlap, not speed.** Doubling the spreading speed from 100 to 200 mm/s cuts the arrays' powder
  share only from 32-62 % to 23-49 %. Laying powder ahead of the lasers removes it: the gantry spends 3-29 %, the
  roaming heads 0-5 %, and the rotary bed 10-25 %:

| IN718 part | set-up | lasers | powder share at 50 / 100 / 200 mm/s | build time at 50 / 100 / 200 mm/s |
|---|---|---|---|---|
| ring, 1 m | array | 16 | 45 % / 32 % / 23 % | 61 h / 49 h / 43 h |
| ring, 1 m | gantry8 | 8 | 8 % / 5 % / 5 % | 74 h / 71 h / 70 h |
| ring, 1 m | headxy4 | 4 | 0 % / 0 % / 0 % | 134 h / 134 h / 134 h |
| ring, 1 m | rotary8 | 8 | 24 % / 10 % / 10 % | 88 h / 74 h / 74 h |
| ring, 2 m | array | 36 | 58 % / 43 % / 31 % | 164 h / 120 h / 99 h |
| ring, 2 m | gantry8 | 8 | 5 % / 3 % / 3 % | 197 h / 192 h / 190 h |
| ring, 2 m | headxy4 | 4 | 0 % / 0 % / 0 % | 369 h / 368 h / 368 h |
| ring, 2 m | rotary8 | 8 | 34 % / 10 % / 10 % | 276 h / 204 h / 204 h |
| nozzle, 1 m | array | 16 | 72 % / 60 % / 48 % | 125 h / 87 h / 68 h |
| nozzle, 1 m | gantry8 | 8 | 48 % / 29 % / 21 % | 115 h / 82 h / 74 h |
| nozzle, 1 m | headxy4 | 4 | 5 % / 2 % / 1 % | 121 h / 117 h / 116 h |
| nozzle, 1 m | rotary8 | 8 | 61 % / 25 % / 10 % | 148 h / 77 h / 63 h |
| nozzle, 2 m | array | 36 | 75 % / 62 % / 49 % | 424 h / 279 h / 206 h |
| nozzle, 2 m | gantry8 | 8 | 38 % / 21 % / 14 % | 390 h / 301 h / 272 h |
| nozzle, 2 m | headxy4 | 4 | 4 % / 2 % / 1 % | 485 h / 470 h / 465 h |
| nozzle, 2 m | rotary8 | 8 | 62 % / 25 % / 10 % | 601 h / 308 h / 255 h |

### 3.5 What a per-section measure-then-lase step adds

The check is cheap if it runs ahead of the lasers and expensive if the lasers wait for it (model; capture 0.5 s and
analysis 1.0 s per 400 mm field, 2 % of sections re-leveled, all estimates):

| set-up | 1 m IN718 nozzle | 2 m IN718 ring |
|---|---|---|
| gantry, profilometer 50 mm ahead of the fields | +1.9 % | +1.0 % |
| fixed array, the lasers wait for a full-bed check each layer | +5.6 % | +2.5 % |
| roaming heads, each head waits for its own field's check | +30 % (117 to 152 h) | +15 % (368 to 423 h) |

A bridge-wide line profilometer at 100 mm/s with 50 µm pixels makes 48 million points per second across 6 sensors
([`powder_gas.py`](powder_gas.py), estimate), which a GPU handles in real time (estimate).

<!-- MOTION -->

## 5. Powder: local dosing and leveling

From [`powder_gas.py`](powder_gas.py) ([`out/powder_gas/powder_gas.md`](out/powder_gas/powder_gas.md)); all
geometry is estimate, packing 0.55 (estimate; the repo's DEM gives 0.23-0.5 for one pass, `../powder-spreading.md`).

- **Dosing inside printed walls pays off when the part is a thin shell in a big box.** A full bed for a 2 m IN718 ring
  holds about 11,900 kg of powder; dosing only inside 1.5 mm printed walls 15 mm off the part needs about 500 kg, 24
  times less, plus 92 kg of walls. A 2 m nozzle drops from about 39,700 kg to 1,200 kg (34x). For trusses and blocks
  the saving is small (1.1-1.5x), because their bounding box is mostly part or lattice.
- **Less powder in the machine matters beyond cost:** a 12 t bed is a structural load on the Z axis, a long sieve and
  a large inventory of IN718 at risk from one oxygen excursion.
- **The lab's doser tubes are too slow for a bridge.** One line tube delivers 0.27 g/s (`../doser-line.md` section
  1.5). A 1 m leveler laying 80 µm of IN718 at 100 mm/s needs 51 g/s: 188 tubes, one every 5 mm. At 25 mm/s it is one
  every 21 mm. A **slot feeder with a fluted roller** along the bridge (in the render) meters the same powder from one
  hopper; the tube design stays useful for the FT-1 module and for touch-up doses.
- **Packing can be read from the dose.** Weighing each dose to 1 % and measuring the layer height to 3 µm gives the
  local packing to about ±0.013 over the part (at 145 µm of powder) and ±0.021 over loose powder (80 µm) (estimate,
  `powder_gas.py`).
- **The walls cost lasing time,** which the timing model does not yet include (about 0.6-1.0 % more melted volume for
  rings and nozzles at 2 m, estimate from the wall masses above).

## 6. Inline checks before lasing

<!-- METROLOGY -->

## 7. Gas and atmosphere at large scale

From [`powder_gas.py`](powder_gas.py), using this repo's gas-flow CFD
([PR 397](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/397): a 128 x 5 mm slot at 100 L/min holds
2.5 m/s 3 mm above the plate) and the argon study of
[issue #426](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/426) ($16 per standard m³ industrial
grade, $24 UHP).

| option | argon use | cost for a 100 h build | O₂ at the melt | notes |
|---|---|---|---|---|
| Sealed chamber over the whole bay | 43 m³ purge, then leaks of about 4.5 m³/h (14 m³ enclosure) | about $8,000 with recirculating shrouds (estimate) | set by the enclosure's purge and leaks (estimate) | the simplest route; the enclosure need not hold vacuum |
| Traveling shroud, once-through | 43 m³/h a head (scaled from PR 397, estimate) | about $5,500 an hour for 8 heads, or about $548,500 a build | depends on entrainment | not affordable |
| Light enclosure plus recirculating shrouds (the bay's choice) | purge plus leaks, as the sealed chamber | about $8,000 (estimate) | 14-27 ppm under the shroud if the enclosure holds 100 ppm; 95-235 ppm at 1,000 ppm (10-30 % entrainment, estimate) | the shroud controls flow; the enclosure controls oxygen |
| Modular chambers, one per bed module | as the sealed chamber, per module | similar | as sealed | seals between modules and a moving gantry are hard |

- No traveling inert-gas shroud for LPBF has been published (Edison, `edison/moving-optics-lpbf/answer.md` section 7).
  In DED a segmented nozzle shroud held Ti-6Al-4V under 200 ppm O₂ within 2.1 s and used 85 % less argon
  ([Ragampeta et al. 2025](https://doi.org/10.3390/app15042247)).
- In a meter-scale LPBF chamber (BLT-S1500), conventional cross-flow removed only 10.5-32.7 % of spatter at 0.5-2.5 m/s
  ([Liu et al. 2026](https://doi.org/10.1016/j.amf.2026.200404), via Edison). A local shroud's short flow path is an
  advantage over a 1.5 m cross-flow (estimate).

<!-- PRIOR_ART -->

<!-- ALTERNATIVES -->

## 10. A one-module demonstration at FT-1 scale

FT-1 ([`../fast-track/`](../fast-track/README.md)) has the parts that matter: a CW single-mode 1070 nm fiber laser
(the pick is a used 400 W unit), a galvo and f-theta with a 76 µm spot, an argon box, a 200 °C plate, the lab's
powder doser and Python control (`ftctl`). Its bed is small (a 112 x 51 mm plate, or Ø40 mm). The cheapest test of
this concept keeps FT-1's optics and moves the plate under them on one linear axis, which is the same on-the-fly
problem with the motion on the other side, and needs no moving optics or moving shroud. A second step moves the scan
head instead.

**What to add** (all estimates until quoted):

1. **One linear axis with a linear encoder** under the scan head, 300-500 mm of travel, moving the plate at 1-50 mm/s.
   A slot or longer box keeps the argon over it.
2. **A scan controller that adds the encoder to every command.** FT-1's RTC4 is chosen for its 2003 XY2-100 head;
   whether its on-the-fly mode takes this axis's encoder has to be checked against SCANLAB's RTC4 manual (section 4.3
   lists what the current cards do).
3. **A long plate**, about 300 x 60 mm, with fiducial targets along both edges every 25 mm, and a camera that sees
   them through or beside the scan lens (FT-1's monitoring camera has 39.5 µm pixels over 160 x 120 mm).
4. **Local powder:** the lab's line-tube doser ahead of the field, a small leveling roller, and printed containment
   walls; weigh each dose.
5. **A line profilometer** (or the camera with raking light) between the leveler and the field.
6. **A small recirculating shroud** over the field, with an O₂ sensor at the plate.

**What to measure, in order:**

| test | what it answers | pass mark (from this study) |
|---|---|---|
| Mark crosses on a coated plate at 0, 1, 5, 10 and 50 mm/s, measure them under a microscope | on-the-fly placement error against speed | under 5 µm, flat with speed (budget: timing jitter under 0.1 µm at 10 mm/s) |
| Build AlSi10Mg (FT-1's alloy) coupons across a seam lased from two plate positions, with designed offsets of 0, ±10, ±30, ±60 and ±150 µm; section them, or CT them | the stitch tolerance on our own process, to replace Rindler's and Marquez's numbers | no flaws at the offsets the budget predicts (11-16 µm at 95 %) |
| Run 8 h with a fiducial fix every few minutes, logging scan-head and frame temperatures | the drift the fiducials must remove, against the budget's galvo and thermal terms | residuals after each fix under the fix's own 3 µm (estimate) |
| Dose and level strips inside printed walls, weighing every dose and mapping every layer | packing and layer height from the dose and the height map, against the doser-line DEM | packing to ±0.02, height to ±5 µm (estimates) |
| Seed defects (a short feed, a streak, a raised particle) and run the check-before-lase step | whether the check catches what matters before the laser does | all seeded defects found, under 2 % false alarms (estimate) |
| Move the shroud, or the plate under it, at working speed | O₂ at the melt and spatter cleared under a moving local hood | at or under the box's own O₂ reading |

**What it costs and how long:** one precision axis, one line profilometer and a scan-controller upgrade are the main
purchases. The rest is FT-1's. That is a small fraction of FT-1's own budget (estimate), and the six tests above are
a few weeks of machine time once FT-1 prints (estimate). The results are also ENABLE.01.27A's Phase I item 5
(metrology, microstructure and properties on an exemplar section) at coupon scale.


<!-- DONE -->

<!-- FILES -->
