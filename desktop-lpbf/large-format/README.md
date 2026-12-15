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

## Answers in brief

Model hours are lower bounds (80 µm layers at 1 kW, no supports): compare set-ups with each other, and with PR 444's
real builds only for scale.

- **Verdict on Sterling's concept: it works, with three changes, and its gains are powder, lasers and room for DED
  rather than raw speed.**
  - **Change 1, move Z into the bed.** A bridge that climbs its columns ends up 1.4 m above its carriages and sways at
    15 Hz. On an office-class floor, neighboring fields then miss each other by 77-92 µm at 95 %, mostly from floor
    vibration, which fiducials cannot remove; flaws start at 60 µm. Lower the bed modules instead and keep the bridge
    0.6 m up (39 Hz). With a fiducial fix good to 3 µm the stitch is then 11-15 µm, near the 10 µm where no flaws were
    found; with the 6-10 µm (1σ) that published scan-field calibrations reach, it is 18-31 µm, still under 60 µm. A
    fixed array registered the same way does no better (section 4).
  - **Change 2, register every pass.** Each head reads fiducials once per pass, in a conditioned enclosure. Fixed
    arrays need the same: SCANLAB's 8 h drift spec alone allows about 11 µm at a 0.55 m throw, the whole 10 µm
    tolerance.
  - **Change 3, rework the powder tools.** Put a slot or fluted-roller doser and a profilometer row on both sides of
    the bridge: the lab's doser tubes would need one every 5 mm (section 5).
  - **What already works:** steering the galvos from the gantry's encoder is sold today, and its timing error is at
    most 1 µm (0.6 µm, 1σ) even at the leveler's 100 mm/s. Measuring each strip before lasing adds 1-2 % when the
    profilometer runs ahead of the heads. A light enclosure with recirculating shrouds holds the argon at about $8,000
    per 100 h of build (estimate). The enclosure has to hold the oxygen too: in a 2D CFD the shroud's jet draws
    enclosure gas in under its leading skirt, so 15-37 % of the gas at the powder comes from the enclosure (standard
    mesh; finer meshes give about a third less). A 3 mm skirt gap, a 1.5 times faster jet and a clean purge of a tenth
    of its flow cut that to 0.3-0.6 % and hold PR 397's 2.5 m/s cross-flow over 87-88 % of the strip (two mesh
    levels). That purge needs 40 m³/h of clean gas for 8 heads, from a purifier on the enclosure (not sized) or about
    $63,500 per 100 h as fresh argon (section 7.1).
  - **Against a fixed array:** with a full bed and 8 heads, the gantry builds 1-2 m nozzles in about the time a 16-36
    laser array takes (82 against 87 h, 301 against 279 h), with 2-4.5 times fewer lasers, and it is 1.5-1.6 times
    slower on rings. Dosing inside printed walls cuts the powder in the machine 13-34 times, but the walls are lased
    too: 0.5-1.5 mm walls add 16-64 % and put the gantry at 1.3-2.2 times the array's time (1.3-1.8 times for the
    nozzles: 109-130 h and 407-493 h, section 5). So local dosing trades time for powder. On dense blocks every
    machine is limited by its laser count.
- **Best alternative: a rotary bed for rings and nozzles.** It matches the gantry's full-bed times (77 and 308 h for 1
  and 2 m nozzles) and needs no printed walls, since its powder lies in the machine's own annulus. Its heads stay
  still on fixed arms, so with a 3 µm fiducial fix it holds the stitch to 12-13 µm on a quiet floor, and to 12 µm on
  an office floor if the arms also rest on outer columns (FEA and budget, section 4); with today's 6-10 µm, 19-30 µm,
  like the others. But it only builds annular parts, and it is still research (ORNL). The fixed array stays the
  low-risk benchmark: products to about 2 m and a 3 m machine shown in 2026, fastest on rings, trusses, the 2 m nozzle
  and the 2 m block, but heavy on lasers and powder. For ENABLE, the best route is the gantry bay plus an LP-DED head
  in the same cell (section 9).
- **Timing: LPBF is not too slow for meter-scale shells, but it is for solid parts of hundreds of kilograms.**
  - Today's machines take 1-3 weeks for 10-20 L of metal (PR 444's fit to 19 real builds); the 8-head gantry or rotary
    bed would take 3-13 days for 1-2 m IN718 nozzles and rings with a full bed, and the gantry up to about 3 weeks
    when it doses inside lased walls (model, section 5).
  - A 2 m IN718 block takes 840 h on a 24-laser array and 2,400 h on the gantry (model). Solid parts that size are
    DED's job.
  - **Time per layer:** 22-98 s for 1-2 m shells on the gantry with a full bed, the rotary bed or a fixed array
    (model, averaged over the build). Of that, a fixed array's recoat is 15-25 s, against 3-11 s of exposed powder
    time on the gantry and the rotary bed, which lay powder ahead of the lasers (section 3.4).
  - **Spreading:** Sterling's guess holds for one laser and fails for many. Recoating is 4-10 % of the time with one
    laser, but 32-62 % on fixed arrays that cover 1-2 m beds for rings and nozzles. Doubling the spreading speed
    shortens those builds by 12-26 %; laying powder ahead of the lasers hides most of it: the gantry spends 3-29 % on
    powder (section 3).
- **ENABLE.01.27A: large-format LPBF alone does not fit; LPBF and DED in one cell fits well.** The call wants
  structures larger than "a single additive method" can make, so a bigger powder bed alone misses its focus. The
  gantry bay as host for LPBF seeds, with LP-DED printing extensions directly onto them, answers the scale gap and its
  "single manufacturing unit" point on measurement-to-model alignment, and it logs the "real time positioning values"
  the call asks for. The study's own finding for the call: a larger LPBF seed is faster, not slower. For a 2 m
  channel-wall nozzle, a hybrid takes 2,000-2,700 h when DED builds the channel walls at NASA's fine-wall rate (kept
  under 16.4 cm³/h), against 300 h on the gantry alone with a full bed. LPBF should build every channel-wall section,
  and DED the thick features (section 9.1). The subtopic is SBIR-only, so a small business with large-scale DED would
  have to prime (section 1).
- **Next step:** one moving-axis module on FT-1 (section 10).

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

**Large-format LPBF on its own** answers the scale gap, but the call "primarily seeks" hybrid processing "to create
larger, more complex structures than what is currently possible with a single additive method". A proposal built
only on a bigger powder bed would likely be read as off its focus (estimate). The call also notes that today's
single cells limit "the part dimensions to the build dimensions of a single unit", which a bay that grows by modules
addresses.

**Large-format LPBF with DED fits well, if both live in one cell.** The gantry studied here can carry an LP-DED head on
the same bridge as the galvo heads. With local dosing (section 5), powder sits only inside printed walls, so the rest of
the plate is open for DED. Then:

| what the call asks | how a hybrid gantry cell answers it | where in this study |
|---|---|---|
| LPBF seed parts with LP-DED extensions, printed on, not joined | DED deposits straight onto the LPBF section without moving the part | sections 2, 9 |
| Parts over 1 m, Phase II over 1 m³ | the bay grows by bolting on rail and bed modules | section 2, renders |
| Measurement-to-model alignment in one unit | one plate, one set of fiducials and one profilometer for both processes | sections 4, 6 |
| "Real time positioning values" for certification | the encoder and fiducial log of every exposure, and a height map of every layer | sections 4, 6 |
| 2-3 key challenges, modeled (Phase I item 2) | stitch error at meter scale (`motion_budget.py`), layer time against laser count (`timing_model.py`), gas cover (`powder_gas.py`, `shroud_cfd.py`) | sections 3, 4, 7 |
| Exemplar section (Phase I item 5) | the FT-1-scale module demonstration | section 10 |

What `funding/sbir-sttr/` already says still holds: the subtopic is SBIR only, so a small business must be prime, and
it scored 3 for fit, fifth in its ranked list, because "a partner with large DED has to prime". This study adds that a
moving-gantry LPBF is a natural host for the DED head, which strengthens the lab's half of such a proposal.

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

1. **Motion and optics.** A portal on long X rails moves continuously, at 1-100 mm/s, while each galvo head scans a 400 mm
   field. The scan controller adds the gantry's encoder position to every command ("on the fly"), so the field slides
   along X with no seams in that direction. Heads ride their own carriages on the bridge, so the work can be shared
   across the bridge. Fiducial targets every 250 mm along the pit rim, and a camera on each head, re-register the
   heads to the plate.
   - **Changed: Z moves to the bed, not the gantry.** If the bridge climbs its columns as the part grows, the portal
     softens: its first mode falls from 39 Hz (bridge 0.6 m above the carriages) to 15 Hz (1.4 m), and its floor-driven
     spot motion grows about sevenfold (section 4). The bay instead lowers its bed modules on screw jacks, ganged for
     parts that span modules, and keeps the bridge low. If each module's lift closes its loop on its own linear scale,
     neighboring modules step together to a few µm (estimate). A mismatch there changes the layer's thickness at the
     module seam, not the stitch, and the profilometer sees it before the lasers do.
2. **Powder.** A slot doser lays a measured dose along the bridge, a roller levels it, and the powder goes only inside
   printed containment walls 15 mm off the part (section 5), which add 16-64 % to the build time of rings and nozzles
   (a full bed avoids that, at the cost of powder). The lab's doser tube line is the starting point, but its
   tubes are too slow at this scale, so the bay uses a slot or fluted-roller feeder. The timing model lases in both
   directions, which needs the doser, roller and profilometers on both sides of the bridge; the render shows the
   leading side only. With one set, each pass adds a return at 200 mm/s (`machines.csv`).
3. **Inline checks.** Six line profilometers 50 mm ahead of the fields measure each strip's height before the laser
   reaches it, and the dose's weight gives its packing (section 6). A strip that fails is leveled again or skipped
   and flagged.
4. **Gas.** A light enclosure holds the argon and the oxygen, and a recirculating shroud under the heads keeps the
   flow over the fields (section 7). The CFD of section 7.1 changed the shroud: a 3 mm skirt gap, a jet of about
   830 L/min a head, and a small clean purge out of the leading skirt's underside, which keeps the enclosure's gas off the
   powder.

## 3. Timing: is LPBF too slow, and how much of a build is powder?

### 3.1 What real large builds take (PR 444)

From [`largest-lpbf-parts/`](largest-lpbf-parts/README.md), built for this question:

- **The largest one-piece LPBF parts** are 1.3-2.8 m across. All are makers' show parts with no published build time,
  except LEAP 71's 1.3 m, 43.5 kg thruster: 354 h without a stop on an Eplus3D machine.
- **Real builds over 1 L ran at a median of 26 cm³/h** (range 4-126, n = 7), and **5.6 cm³/h per laser** (range
  1.4-10.7, n = 10), against makers' "up to" figures of 25-100 cm³/h per laser.
- **Build time grows as V^0.60** over 19 builds: T ≈ 1.13 h x V^0.60, V in cm³ (R² = 0.69). That gives 280-420 h for
  10-20 L of metal: **meter-scale parts take 1-3 weeks today.**
- **Recoating alone adds about 3-6 days at 1.5 m of height** (estimate there: 25,000-50,000 layers at 60-30 µm and
  about 10 s a layer, so 70-140 h).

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

- **Not for meter-scale shells, nozzles and rings** with 8-35 L of metal. PR 444's fit to today's builds gives
  238-586 h (10-24 days) for these parts, and an 8-head gantry or an 8-laser rotary bed would build a 1 m IN718 nozzle
  in about 80 h and a 2 m one in about 300 h with a full bed (model); the gantry takes 109-130 h and 407-493 h when it
  doses inside lased walls (section 5).
- **Yes for solid parts of hundreds of kilograms.** A 2 m IN718 block (480 L) takes about 840 h on a 24-laser array
  and 2,400 h on the 8-head gantry (model). One wire-arc DED torch takes about 2,300 h (model, at 2 kg/h, an
  estimate), and torches are cheaper to add than galvo heads (estimate). PR 444 reached the same split: LPBF for thin
  walls and channels, DED and WAAM for mass.
- **That split is ENABLE.01.27A's hybrid:** LPBF where the walls are thin, DED where the metal is thick.

### 3.4 Is powder spreading a significant share of the time?

**Time per layer.** Averaged over the build, an 80 µm layer of a 1-2 m IN718 shell takes 22-177 s across the set-ups,
and a block's 217-1,711 s ([`per_layer.py`](per_layer.py), [`out/timing/per_layer.md`](out/timing/per_layer.md);
model; in brackets, the seconds that are powder):

| IN718 part | layers | fixed array (lasers) | gantry, 8 heads: full bed | gantry: 0.5 / 1.5 mm lased walls | rotary bed, 8 | roaming heads, 4 |
|---|---|---|---|---|---|---|
| ring, 1 m | 3,750 | 47 s (15), 16 lasers | 68 s (4) | 79 / 88 s | 71 s (7) | 129 s (0) |
| ring, 2 m | 7,500 | 58 s (25), 36 lasers | 92 s (3) | 113 / 130 s | 98 s (10) | 177 s (0) |
| nozzle, 1 m | 12,500 | 25 s (15), 16 lasers | 24 s (7) | 31 / 37 s | 22 s (6) | 34 s (1) |
| nozzle, 2 m | 25,000 | 40 s (25), 36 lasers | 43 s (9) | 59 / 71 s | 44 s (11) | 68 s (1) |
| block, 1 m | 5,000 | 225 s (11), 8 lasers | 217 s (3) | - | - | 428 s (0) |
| block, 2 m | 10,000 | 302 s (17), 24 lasers | 859 s (3) | - | - | 1,711 s (0) |

On a fixed array the recoat is 15-25 s every layer on these 1-2 m beds, 60-62 % of a nozzle's layer. Where powder is
laid ahead of the lasers, on the gantry, the rotary bed and the roaming heads, it costs 0-11 s a layer. In the model
the gantry's spreading time is set by the leveler's speed, so local dosing does not change it, but its lased walls add
7-38 s a layer on these shells (section 5).

**Sterling's guess holds for one laser and fails for many.** With one laser the lasers are busy and the recoat hides
in the lasing time; as lasers are added, lasing shrinks but the recoat stays.

![Recoat share against laser count](out/timing/fig_recoat_share_vs_lasers.png)

- **In the model:** with a 15 s recoat on a 1.1 m bed, recoating is 4 % of a 1 m ring's build with 1 laser, 24 % with
  8 and 71 % with 64; for the 1 m nozzle it is 10 %, 48 % and 88 % ([`fig_recoat_share_vs_lasers.csv`](out/timing/fig_recoat_share_vs_lasers.csv)).
  Fixed arrays sized to cover 1-2 m beds (16-36 lasers) spend **32-62 % of the build recoating** at 100 mm/s on rings
  and nozzles (21-22 % on trusses, 5-6 % on blocks).
- **Measured:** coating averaged **36 % of build time, and up to 60 %**, over 25 production jobs
  ([Rudolph and Emmelmann 2018](https://doi.org/10.1016/j.procir.2017.12.197)). Four lasers built the same plate
  only 2.74 times faster than one ([Wong et al. 2019](https://doi.org/10.1007/s00170-019-04417-3), via PR 444).
  Renishaw's TEMPUS fires the lasers while the recoater moves, which removes "up to nine seconds of build time from
  every layer" and makes some builds "up to twice as fast"
  ([Renishaw brochure, 2024](https://www.renishaw.com/media/pdf/en/96341de974c64706b0b6700b7c138e0a.pdf)), which implies
  that recoating took up to half of those builds (inference).
- **Overlap helps more than speed.** Doubling the spreading speed from 100 to 200 mm/s cuts the arrays' powder share
  only from 32-62 % to 23-49 %, and their build times by 12-26 % (rings and nozzles; 2-9 % for trusses and blocks). Laying powder ahead of the lasers hides most of it:
  the gantry spends 3-29 %, the roaming heads 0-2 %, and the rotary bed 10-25 %:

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
| fixed array, the lasers wait for a full-bed check each layer | +6.0 % (87 to 92 h) | +2.6 % (120 to 124 h) |
| roaming heads, each head waits for its own field's check | +30 % (117 to 152 h) | +15 % (368 to 423 h) |

A line profilometer across a 1.2 m strip at 100 mm/s with 50 µm pixels makes 48 million points per second from 6
sensors ([`powder_gas.py`](powder_gas.py), estimate), which a GPU handles in real time (estimate); section 6 has the
sensor options.

## 4. Motion: can a moving gantry hold the stitch?

**Short answer:** yes, if the bridge is low, the floor is quiet and every head re-registers on fiducials each pass.
Not as first drawn. With Z on the gantry, the bridge sits 1.4 m above its carriages and sways at 15 Hz. On an
office-class floor, vibration alone then misaligns neighboring fields by about 76 µm at 95 %, more than the 60 µm
where flaws start. Moving Z into the bed modules lowers the bridge to 0.6 m (39 Hz). The stitch mismatch is then
11-15 µm at 95 % with a 3 µm fiducial fix, close to the 10 µm that showed no flaws, or 18-31 µm with the 6-10 µm (1σ) that
published calibrations reach. A fixed galvo array needs the same fiducials: over an 8 h build its galvo drift alone
can use up the 10 µm tolerance.

### 4.1 How well must neighboring fields line up?

| measurement | result | source |
|---|---|---|
| Alloy 718 stitch zones, contour-hatch offset added on purpose | no flaws at 10 µm of added offset; about 5 flaws at 60 µm, then a rapid rise. Keeping lasers aligned to about 10 µm was called "difficult and costly" | Rindler 2022, thesis (via Edison, [`edison/moving-optics-lpbf/answer.md`](edison/moving-optics-lpbf/answer.md) section 5) |
| IN718 walls on a two-laser Concept Laser M2 with designed misalignments | a 150 µm gap raised the porosity of angled walls from 0.023 % (one laser) to 0.236 %; 150-200 µm of shear or overlap gave 0.07-0.10 % in angled walls and 0.01-0.06 % in vertical ones (0.049 % with one laser) | [Marquez et al. 2024, SFF](https://utw10945.utweb.utexas.edu/sites/default/files/2024/108%20The%20Effects%20of%20Laser%20Misalignments%20in%20Multi-La.pdf) |
| IN718, a 0.12 mm overlap exposed twice | porosity up 80 %, the largest pore 90 % larger, tensile strength down 16 MPa: more overlap is not a cure | Pfalz et al. 2023, via Edison ([`edison/moving-optics-lpbf/answer.md`](edison/moving-optics-lpbf/answer.md) section 5) |
| in-situ multi-laser calibration on a commercial machine | "errors less than 20 micrometers" | [NIST](https://www.nist.gov/publications/development-situ-laser-calibration-method-multi-laser-powder-bed-fusion-additive) |
| this lab's FT-1 process, AlSi10Mg | a 76 µm spot and a 0.10 mm hatch; the melt pool is about 176 µm wide at 255 W (model there) | [`../fast-track/process/README.md`](../fast-track/process/README.md) |

The budget below is judged against 10 µm (no flaws) and 60 µm (flaws start), as the 95 % (2σ) mismatch between two
neighboring exposures. **Against the spot and the hatch:** on FT-1's process, 10 µm is a tenth of the hatch and an
eighth of the spot. A seam offset across the tracks eats into the 76 µm by which neighboring tracks overlap (a 176 µm
pool on a 0.10 mm hatch), so lack of fusion would start at roughly 60-80 µm, in line with Rindler's 60 µm (estimate).
Machines with 1 kW lasers run larger spots and hatches (estimate), which loosens these limits in proportion.

### 4.2 The frame: modes, floor vibration and heat

[`gantry_modal.py`](gantry_modal.py) models the portal as a 3D frame (columns, a box bridge, the heads as masses and
the X drive as a 10⁸ N/m servo spring, estimate) and shakes it with floor vibration of 100 µm/s rms in every
1/3-octave band from 4 to 100 Hz ([`out/motion/gantry_modal.md`](out/motion/gantry_modal.md), 1.5, 2 and 3 m spans,
three materials). [`ccx_bridge_check.py`](ccx_bridge_check.py) checks the box bridge's walls with CalculiX shells.

| 2 m steel bridge, 8 heads | first mode | spot rms on a 100 µm/s floor, along / across the rails | sag |
|---|---|---|---|
| 0.3 m above the carriages | 69 Hz | 2.4 / 0.2 µm | 8 µm |
| 0.6 m (Z moved into the bed modules) | 39 Hz | 1.0 / 0.3 µm | 10 µm |
| 1.4 m (as first drawn, Z on the gantry) | 15 Hz | 6.7 / 3.9 µm | 12 µm |

- **The first mode is always the portal swaying along the rails on its drive.** For a 2 m bridge with 8 heads,
  aluminum and CFRP raise it by nothing at 0.3 m and by 14-23 % at 0.6-1.4 m, because the heads carry the mass and
  the columns and the drive set the stiffness.
- **Sag is static and repeatable,** so it is mapped once. Moving heads along the bridge changes it by about 2 µm.
- **Heat matters more than vibration on a steel bridge.** A 2 m steel bridge grows 23 µm per kelvin, and a 1 K
  top-to-bottom gradient bows it enough to move the spot about 17 µm (at f = 0.5 m). CFRP cuts both by more than
  20 times (0.7 µm/K of bow). Either the enclosure holds temperature or the fiducials remove the drift, and in practice
  both.
- **The box bridge needs internal diaphragms.** Without them, the walls of a 250 x 350 mm box with 10 mm walls ring at
  270-364 Hz over a 2 m span in CalculiX's shell model, close to the bending modes. With a diaphragm every 250 mm, the
  first wall-panel mode rises to 613 Hz ([`out/motion/ccx_bridge_check.md`](out/motion/ccx_bridge_check.md)).

### 4.3 Tracking a moving head: what is sold

Steering the galvo to cancel the stage's motion is a product for laser marking and micromachining. None of the
vendors below publishes LPBF data at meter scale:

- **SCANLAB XL SCAN** (an excelliSCAN or intelliSCAN IV head, SCANmotionControl, formerly syncAXIS, and an ACS stage)
  plans one path and splits it between the stage and the scanner ahead of time. The data sheet says "no stitching
  errors will occur", that "maximum system inaccuracy is defined solely by the sum of the scan head's and stage's
  combined positioning errors", and that one marking job ran 41 % faster than step-and-scan
  ([XL SCAN data sheet, 11/2026](https://www.scanlab.de/sites/default/files/2025-06/SCANLAB-XLSCAN-EN.pdf)). It also
  names the weakness of plain on-the-fly mode: "A temporal offset between the stage and scan head reduces accuracy
  during the stage's acceleration and braking movements." SCANLAB's 2018 release gives the scale: a "10-µs
  transmission/preview latency, together with a scanner speed of 2.5 m/s, could already cause deviations of 25 µm"
  ([SCANLAB, 2018](https://www.scanlab.de/sites/default/files/2020-11/PR-SCANLAB-XL-SCAN-Scanning-without-limits-20181206-EN.pdf)).
- **SCANLAB RTC6 processing on the fly** is the simpler route. It has "two encoder inputs with 32-bit counter" and a
  "10 µs output period" ([RTC6 brochure, 07/2021, archived](https://web.archive.org/web/2022/https://www.scanlab.de/sites/default/files/2020-08/12_RTC6%20control%20boards.pdf)):
  the gantry moves at its own speed, and the card adds the encoder count to every command.
- **Aerotech IFOV** splits one trajectory in real time from encoder feedback, with a 10-500 ms lookahead and a 1 or
  5 ms update ([setup guide](https://help.aerotech.com/automation1/current/user-guides/PDF/Automation1-IFOV-Setup-User-Guide.pdf)).
  **RAYLASE's SP-ICE-3** card has "two quadrature decoders" and a "10 μs step period"
  ([data sheet](https://shop.amstechnologies.com/media/98/e8/44/1720719690/SP-ICE-3-Deflection-Unit-Control-Card-Raylase-Datasheet.pdf)),
  and Novanta's SyncMaster claims "zero stitching error"
  ([Laser Focus World, 2020](https://www.laserfocusworld.com/software-accessories/positioning-support-accessories/article/14169043/cambridge-technology-laser-control-method-offers-large-field-laser-processing)).
- **In LPBF,** Fraunhofer ILT's futureAM machine moved a head with "five laser-scanner-systems" over 1000 x 800 x
  500 mm with "a synchronized movement of the galvanometer scanners and the linear axis system"
  ([futureAM, 2019](https://www.futuream.fraunhofer.de/en/news_and_media/video-multi-scanner-on-the-fly-processing-LPBF.html)),
  and GE's ATLAS was "gantry-based" (section 8). Neither published a stitch accuracy.
- **Measured, outside LPBF:** laser processing of wafers on a moving conveyor, with optical tracking feeding the
  galvo, reached 13.2 µm (1σ) after compensation against 82.2 µm without, limited by a 10.2 ms sensor delay
  ([Hoppe et al. 2025](https://doi.org/10.1109/tase.2025.3589129)); stitching galvo fields in micromachining reached
  8.1 µm RMS in X, with an 11.5 µm mean offset left in Y ([Delgado 2016](https://doi.org/10.2961/jlmn.2016.02.0008)).
  Both via Edison
  ([`edison/fiducial-registration/answer.md`](edison/fiducial-registration/answer.md)).

**Why SCANLAB's 25 µm warning does not bite here.** That error comes from latency multiplied by a fast move shared
between stage and scanner. In this concept the galvo makes every fast move, and the gantry moves at 1-100 mm/s while
lasing, slowest where the lasing is dense, so a 10 µs timing error is 0.01-1 µm (0.6 µm 1σ at 100 mm/s,
`motion_budget.py`). The gantry does not lase while it
brakes or turns at the end of a pass.

### 4.4 The error budget

[`motion_budget.py`](motion_budget.py) adds the 1σ errors of two neighboring exposures, from two heads or from one
head on two passes. The fast terms are floor vibration, drive ripple, leveler drag, on-the-fly timing and galvo
repeatability. The slow ones are galvo thermal and long-term drift, bridge bow and growth, and plate growth. The
static ones are the X scale and Abbe errors. The fiducial fix resets the slow terms and adds its own error. A slow
term grows as a ramp between updates, so it counts in proportion to the time since the last fix. The mismatch at 95 %
is 2√2 times the root sum of squares. Inputs and their sources are in
[`motion_budget_inputs.csv`](motion_budget_inputs.csv), and every term is in
[`out/motion/motion_budget.md`](out/motion/motion_budget.md).

| set-up | first mode | mismatch at 95 %, office floor (400 µm/s) | quiet floor (100 µm/s) | largest terms |
|---|---|---|---|---|
| G0: as first drawn: steel bridge 1.4 m up, calibrated once per 8 h, no temperature control | 15 Hz | 92 µm | 55 µm | floor vibration, bridge bow, galvo drift, plate growth |
| G1: G0 with a fiducial fix every pass, a mapped scale and a conditioned enclosure | 15 Hz | 77 µm | 23 µm | floor vibration |
| **G2: G1 with the bridge 0.6 m up (Z in the bed modules)** | 39 Hz | **15 µm** | **11 µm** | floor vibration, the fiducial fix |
| G3: G1 with active galvo correction of the measured vibration | 15 Hz | 13 µm | 13 µm | the fiducial fix |
| G4: CFRP bridge 0.6 m up, conditioned, no fiducials | 48 Hz | 43 µm | 34 µm | floor vibration, galvo long-term drift, plate growth |
| F0: fixed galvo array on an 80 Hz frame (estimate), calibrated once per build | 80 Hz | 44 µm | 34 µm | floor vibration, galvo long-term drift, plate growth |
| F1: F0 with a fiducial fix every 5 minutes | 80 Hz | 30 µm | 12 µm | floor vibration |
| R0: rotary bed (alternative C), arms cantilevered from a central post, calibrated once per build | 54 Hz | 43 µm | 36 µm | galvo long-term drift, floor vibration, plate growth |
| R1: R0 with a fiducial fix on table marks every revolution, encoder and bearing mapped | 54 Hz | 26 µm | 13 µm | floor vibration |
| R2: R1 with each arm also resting on a column outside the annulus | 139 Hz | 12 µm | 12 µm | the fiducial fix |

![Stitch error budget by set-up, and against floor vibration](out/motion/fig_motion_budget.png)

*Left: the mismatch at 95 % on an office floor for each set-up, each bar split into fast, slow, static and fiducial
terms by their share of the variance; the diamond is the total on a quiet floor. Right: the mismatch against floor
vibration for a 2 m steel bridge at three heights, with a fiducial fix every pass.*

- **The tall bridge fails on vibration, and fiducials cannot fix that.** They remove what drifts over minutes, not a
  15 Hz sway. Active correction (G3) would rescue it: accelerometers or an interferometer on each head feeding the
  galvo leave 2 sin(πfτ), about 5 % of a 15 Hz sway at a 0.5 ms loop delay (estimate). That is a research item, not a
  product.
- **Moving Z into the bed is the change that matters.** It costs a lift under each bed module (the screw jacks in the
  render), and it buys a 39 Hz bridge that deflects 3 µm and settles in 0.2 s when it turns at the end of a pass,
  against 22 µm and 1.6 s for the tall one (settling to 1 µm, model).
- **The fiducial fix sets the floor of the budget, and 3 µm is a target, not today's practice.** Published camera
  calibrations of LPBF scan fields reach 7.9 µm mean for one scanner ([NIST, Yeung and Grantham 2022](https://doi.org/10.26153/tsw/44220)),
  17 ± 9 µm between two lasers ([Searle et al. 2024](https://doi.org/10.1016/j.procir.2024.08.076)) and 95 % under
  20 µm on an industrial machine (cited by [Le and Quinsat 2020](https://doi.org/10.1007/s00170-020-06189-7)); the
  best stitching found in laser micromachining is 8.1 µm RMS in X ([Delgado 2016](https://doi.org/10.2961/jlmn.2016.02.0008)),
  all via Edison ([`edison/fiducial-registration/answer.md`](edison/fiducial-registration/answer.md)). Read as a
  1σ per axis for one head, with the radial errors taken as Rayleigh-distributed, the three LPBF results are about
  6.3, 9.6 and 8.2 µm (estimate). A fix good to 1, 3, 6, 8 or 10 µm (1σ) gives G2 13, 15, 21, 26 or 31 µm on an
  office floor and 8, 11, 18, 24 or 29 µm on a quiet one; the fixed array registered the same way (F1) gets 29, 30,
  34, 37 or 41 µm and 9, 12, 19, 24 or 30 µm. So at today's 6-10 µm both land at 18-41 µm: under the 60 µm where
  flaws start, above the 10 µm with none.
- **A fixed array is not exempt.** If it is calibrated only once a build, SCANLAB's 8 h drift (under 20 µrad of
  offset, 11 µm at a 0.55 m throw, and under 20 ppm of gain, 4 µm at a 200 mm half-field) plus 1 K of plate growth
  put it at 34 µm even on a quiet floor (F0). NIST's in-situ calibration and the fiducials here are the same idea,
  and with them the gantry (G2, 11-15 µm) is no worse than the fixed array (F1, 12-30 µm).
- **The floors are worst-case criterion curves,** applied at full level in every band from 4 to 100 Hz. A real floor
  is usually below its class curve at most frequencies (estimate), so the absolute numbers are conservative and the
  comparison between set-ups is the point. A machine this size would sit on its own slab: the plinth in the render.
- **The fixed array uses a one-mode stand-in, which is pessimistic.** For the gantry and the rotary bed, an FEA gives
  the spot's response; for F0 and F1, [`motion_budget.py`](motion_budget.py) treats the frame as one 80 Hz mode
  (estimate) that moves the spot one for one. At the portal's own frequencies, that stand-in over-predicts the FEA
  1.2 times at 69 Hz and 5 times at 39 Hz, so F's office-floor numbers are high next to G's. On a quiet floor the
  difference matters little (F1 12 µm, G2 11 µm).
- **With its arms on outer columns, the rotary bed is the stiffest, because nothing above the bed moves.**
  [`rotary_modal.py`](rotary_modal.py) models the four arms and the post with the same beam elements
  ([`out/motion/rotary_modal.md`](out/motion/rotary_modal.md)): cantilevered from the post, the arms' first mode is
  54 Hz, below the fixed array's assumed 80 Hz; resting also on columns outside the annulus, 139 Hz,
  and the spot moves 0.3 µm rms on a 100 µm/s floor. With a fix every revolution, the budget is 13 µm on a quiet
  floor with cantilevered arms and 12 µm with supported ones, which also hold 12 µm on an office floor; with a
  6-10 µm fix, 20-30 µm and 19-30 µm ([`rotary_budget.py`](rotary_budget.py),
  [`out/motion/rotary_budget.md`](out/motion/rotary_budget.md)). The post's
  base is taken as rigid, which flatters both. The turntable's own terms are small once mapped: the HEIDENHAIN ERA
  8000 tape encoder's graduation is good to ±4.7 to ±0.9 arc seconds over 0.46-3 m diameters
  ([brochure, 2022](https://www.heidenhain.us/wp-content/uploads/2022/08/PR_Modular_Angle_Encoders_Scale_Drum_Tape_ID1371806_en.pdf)),
  so about ±1 arc second for a 2.4 m table (estimate), or ±6 µm at its 1.2 m rim before mapping.

### 4.5 Fiducials

- **Targets:** fixed marks every 250 mm along both rail beams (in the render), marks on the build plate, and, for
  long builds, small marks printed into the containment walls every few millimeters of height (estimate).
- **Reading them:** each head carries a camera (in the render, beside the scan head) that reads the rail targets as
  the gantry passes. A coaxial camera that looks through the scan lens, or a low-power mark on a witness strip that
  the camera then measures, ties the reading to where the beam actually lands (estimate).
- **Updating:** each head's offset, scale and rotation are refitted at least every 300 s in the budget. In the
  timing model a 2 m pass takes about 45-90 s for nozzles and rings (the bridge runs at up to the leveler's 100 mm/s
  and slows where the lasing is dense) and up to about 860 s for a 2 m block, which the rail targets every 250 mm can
  serve with fixes during the pass. Over 300 s the drifts that ramp (galvos, bridge) move under 1 µm in all, while
  the plate's growth between neighboring exposures stays at about 1.5 µm (1σ) (`motion_budget.py`,
  `fid_interval_s`, `dT_plate_K`).
- **Unknown until tested:** whether a 3 µm fix holds through 0.5 m of warm, flowing argon over hot powder. Heat haze
  is predicted to bias static targets by 58-69 µm through hot air in stereo image correlation ([Dastidar et al.
  2023](https://doi.org/10.1051/meca/2023034)), and no published mark-location accuracy through an LPBF chamber's gas
  was found ([`edison/fiducial-registration/answer.md`](edison/fiducial-registration/answer.md)). Reading the rail
  targets beside the bed, out of the plume, and fitting many marks per fix should help (estimate). Thermal drift is
  real in today's machines: one dual-laser build ended with the two fields 53 µm apart (Searle et al. 2024). FT-1's
  monitoring camera, at 39.5 µm per pixel, would need sub-pixel fitting to reach 3 µm (estimate).

## 5. Powder: local dosing and leveling

From [`powder_gas.py`](powder_gas.py) ([`out/powder_gas/powder_gas.md`](out/powder_gas/powder_gas.md)); all
geometry is estimate, packing 0.55 (estimate, near the 0.52 apparent and 0.56 tapped density of gas-atomized
AlSi10Mg; the repo's DEM gives 0.10-0.24 for one thin pass and reads low; both in `../powder-spreading.md`).

- **Dosing inside printed walls pays off when the part is a thin shell in a big box.** A full bed for a 2 m IN718 ring
  holds about 11,900 kg of powder; dosing only inside 1.5 mm printed walls 15 mm off the part needs about 500 kg,
  24 times less, plus 92 kg of walls. A 2 m nozzle drops from about 39,700 kg to 1,200 kg (34x); at 1 m the ring and
  nozzle save 13x and 18x. For trusses and blocks the saving is small (1.1-1.5x), because their bounding box is mostly
  part or lattice.
- **Less powder in the machine matters beyond cost:** a 12 t bed is a structural load on the Z axis, a long sieve and
  a large inventory of IN718 at risk from one oxygen excursion.
- **The lab's doser tubes are too slow for a bridge.** One line tube delivers 0.27 g/s (`../doser-line.md` section
  1.5). A 1 m leveler laying 80 µm of IN718 at 100 mm/s needs 51 g/s: 188 tubes, one every 5 mm. At 25 mm/s it is one
  every 21 mm. A **slot feeder with a fluted roller** along the bridge (in the render) meters the same powder from one
  hopper; the tube design stays useful for the FT-1 module and for touch-up doses.
- **Packing can be read from the dose.** Weighing each dose to 1 % and measuring the layer height to 3 µm gives the
  local packing to about ±0.013 over the part (at 145 µm of powder) and ±0.021 over loose powder (80 µm) (estimate,
  `powder_gas.py`).
- **The walls cost lasing time, and for thin shells it is a lot.** Two walls 15 mm off a shell are 10-11 % (0.5 mm
  thick) or 29-32 % (1.5 mm) of a ring's metal, and 29 % or 86 % of a nozzle's, whose own wall is 3.5 mm.
  [`walls_estimate.py`](walls_estimate.py) reruns the timing model with the walls lased every layer
  ([`out/timing/walls.md`](out/timing/walls.md); IN718, 100 mm/s, model):

| IN718 part | fixed array (lasers) | rotary bed, 8 | gantry, 8 heads: full bed / 0.5 mm walls / 1.5 mm walls | roaming heads, 4: the same |
|---|---|---|---|---|
| ring, 1 m | 49 h (16) | 74 h | 71 / 82 / 91 h | 134 / 155 / 174 h |
| ring, 2 m | 120 h (36) | 204 h | 192 / 236 / 270 h | 368 / 468 / 536 h |
| nozzle, 1 m | 87 h (16) | 77 h | 82 / 109 / 130 h | 117 / 169 / 210 h |
| nozzle, 2 m | 279 h (36) | 308 h | 301 / 407 / 493 h | 470 / 681 / 851 h |

- **So local dosing trades build time for powder.** On the gantry the walls add 16-64 % and put it at 1.3-2.2 times
  the fixed array's time, against 13-34 times less powder in the machine. Thinner walls cut the cost (0.5 mm walls
  add 16-36 %), but whether 0.5 mm walls stay up beside 1-2 m of powder is untested (estimate). Where powder is
  cheap and the floor can carry it, a full bed is faster.

## 6. Inline checks before lasing

The check sits on the bridge between the leveling roller and the scan fields (the tool row in the render), so each
strip is measured after it is leveled and before the laser reaches it. What it must catch: short feeds and streaks
from the doser or roller, raised particles or spatter that the roller dragged, and part edges that swelled or warped
upward and could strike the roller. What it costs in time is in section 3.5: about 1-2 % when it runs ahead of the
lasers.

| method | lateral resolution | height | coverage and speed | what it finds | fit on a moving bridge | source |
|---|---|---|---|---|---|---|
| **Laser line profilometry** (triangulation), Keyence LJ-X8400 class | 3,200 points over about 210 mm (about 65 µm) | 5 µm repeatability (LJ-X8300: 3 µm over 150 mm) | one sensor per 200 mm of bridge; up to 16 kHz profiles (2 kHz needed at 100 mm/s and 50 µm pitch) | layer height, short feeds, streaks, swelled or warped edges, particles and spatter above about 20 µm (estimate) | **the best fit:** direct heights, works while moving, and its height map plus the dose's weight gives packing (section 5) | [Keyence LJ-X8000 specs](https://keyence.com/products/measure/laser-2d/lj-x8000/specs); a blade-mounted laser line scanner (Barrett et al., in [Lu et al. 2022](https://doi.org/10.1016/j.addma.2022.102626), Table 1) |
| **Contact image sensor** (the line sensor of a flatbed document scanner) on the recoater | about 5 µm per pixel (4,800 dpi) | from blur, "< 50" µm | 210 x 297 mm in one pass, at recoating speed | single powder particles, streaks, spatter; the texture of fused layers predicted the density of 316L parts within 0.66 % (RMSE 0.051 g/cm³, 13 of 16 predictions in agreement) | fits a leveler; but each sensor is about 210 mm wide and rides close above the bed, so a 2 m bridge needs about 10 (estimate) | [Lu et al. 2022](https://doi.org/10.1016/j.addma.2022.102626); Le and Seita 2019, Materials & Design 164 ([DOAJ record](https://doaj.org/article/91408fa322324778a3cc8a48b6487e68)) |
| **Fringe projection** (projector and camera) | 6.8 µm per pixel over 28 x 15 mm (LPBF); 50 µm over 200 x 200 mm (EB-PBF) | 0.47 µm repeatability (LPBF, small field); under 20 µm (EB-PBF) | several phase-shifted frames per field; 16 s cut to about 4 s per layer (EB-PBF) | whole-field heights of powder and fused metal | needs still frames: suits a fixed array or a stopped head better than a moving bridge (estimate) | [Zhang et al. 2016](https://doi.org/10.1016/j.addma.2016.08.001); [Suresh et al. 2025](https://doi.org/10.3390/jmmp9040133); both via Edison, [`edison/layer-time-budget/answer.md`](edison/layer-time-budget/answer.md) section 3 |
| **Off-axis visible and NIR imaging with machine learning** (ORNL's Peregrine) | about 100 x 100 µm voxels | none | whole bed, a frame before and after each layer | 18 classes of printed regions and anomalies | a cheap complement, but no heights | Hyer et al. 2024, via the same Edison answer |
| **Raking-light imaging** (a low light along the strip and a camera) | camera-limited | none; relief shows as shadow | per field or per strip | streaks, ridges, short feeds | cheap; the profilometer's own laser line does much the same | estimate |
| **Multispectral imaging** | camera-limited | none | per field | might show oxidation or contamination by color | no LPBF results found in this study: research | estimate |

**Recommendation for the gantry bay:** a row of line profilometers across the bridge, plus a raking-light camera per
head that looks at its own field. For a 1 m part's 1.2 m strip that is 6 sensors, 2 kHz and 48 million points a
second; a 2.2 m strip needs 11 sensors and about 88 million points a second
([`powder_gas.py`](powder_gas.py), estimate). A GPU handles that in real time (estimate). The contact image sensor is
the cheapest per meter and the sharpest, and worth testing on FT-1's leveler (section 10). Fringe projection suits the
fixed-array and rotary alternatives, whose fields stand still between layers.

**What the check decides,** section by section, while the strip is still ahead of the fields: lase, level again, add
powder, or skip the section and flag it. The timing model allows 2 % of sections to be leveled again (estimate). A
second profilometer behind the heads, on the trailing side, would also measure each fused layer before the next
dose, which is the measurement Lu et al. tied to density.

## 7. Gas and atmosphere at large scale

From [`powder_gas.py`](powder_gas.py), using this repo's gas-flow CFD
([PR 397](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/397): a 128 x 5 mm slot at 100 L/min holds
2.5 m/s 3 mm above the plate) and the argon study of
[issue #426](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/426) ($16 per standard m³ industrial
grade, $24 UHP).

| option | argon use | cost for a 100 h build | O₂ at the melt | notes |
|---|---|---|---|---|
| Sealed chamber over the whole bay | 43 m³ purge, then leaks of about 4.5 m³/h (14 m³ enclosure) | about $8,000 with recirculating shrouds (estimate) | set by the enclosure's purge and leaks (estimate) | the simplest route; the enclosure need not hold vacuum |
| Traveling shroud, once-through | 43 m³/h a head (552 L/min of cross-flow plus skirt leakage, scaled from PR 397, estimate) | about $5,500 an hour for 8 heads, or about $548,500 a build | as section 7.1's CFD, which assumes a fresh supply | not affordable |
| Light enclosure plus recirculating shrouds (the bay's choice) | purge plus leaks, as the sealed chamber, plus the shroud's clean make-up (40 m³/h for 8 heads with the recommended purge, section 7.1) through a purifier | about $8,000 (estimate), plus the purifier; about $71,500 if the make-up is fresh argon | the enclosure's, unless the shroud's loop has a purifier; with a 5 ppm supply, 5-40 ppm at the powder if the enclosure holds 100 ppm; at 1,000 ppm, 8-73 ppm with a 10 % purge or a 20 % spill, 65-177 ppm with a 10 % spill, and 153-373 ppm with neither (CFD, section 7.1) | the shroud controls flow; the enclosure controls oxygen |
| Modular chambers, one per bed module | as the sealed chamber, per module | similar | as sealed | seals between modules and a moving gantry are hard |

- No peer-reviewed study of a traveling inert-gas shroud for LPBF was found (Edison,
  `edison/moving-optics-lpbf/answer.md` section 7). Fraunhofer ILT's futureAM head had a "local inert gas system"
  (section 8), but no oxygen data from it were found.
  In DED a segmented nozzle shroud held Ti-6Al-4V under 200 ppm O₂ within 2.1 s and used 85 % less argon
  ([Ragampeta et al. 2025](https://doi.org/10.3390/app15042247)).
- In a meter-scale LPBF chamber (BLT-S1500), conventional cross-flow removed only 10.5-32.7 % of spatter at 0.5-2.5 m/s
  ([Liu et al. 2026](https://doi.org/10.1016/j.amf.2026.200404), via Edison). A local shroud's short flow path is an
  advantage over a 1.5 m cross-flow (estimate).

### 7.1 The shroud in CFD: how much of the enclosure's gas reaches the powder

[`shroud_cfd.py`](shroud_cfd.py) models a section across the 400 mm strip with OpenFOAM, set up like PR 397's gas CFD
(`simpleFoam`, k-ω SST, run by `../pareto/gas-cfd/grun.sh`). An 8 mm slot in the leading skirt blows argon across the
strip at `powder_gas.py`'s 552 L/min a head (2.9 m/s), a 30 mm slot in the trailing skirt draws it off, and both 10 mm
skirts ride a gap above powder that slides under them at the gantry's speed, in the direction that drags enclosure gas
in under the supply skirt. A passive scalar marks the enclosure's gas. With a clean supply at 5 ppm, the oxygen at the
powder is 5 ppm plus that share of the enclosure's excess ([`out/gas/shroud_cfd.md`](out/gas/shroud_cfd.md); model,
2D, so the shroud's ends along the bridge are left out):

| case | skirt gap | suction / supply | purge / supply | jet | enclosure gas within 3 mm of the powder, mean (max) | O₂ there, enclosure at 100 / 1,000 ppm | drawn in under the supply skirt | cross-flow at 3 mm: mean; share of the strip at 2.5 m/s | clean make-up, 8 heads |
|---|---|---|---|---|---|---|---|---|---|
| g3 | 3 mm | 1.0 | 0.0 | 2.9 m/s | 15 % (58 %) | 19 / 153 ppm | 8 % of the supply | 2.0 m/s; 8 % | none |
| g5 | 5 mm | 1.0 | 0.0 | 2.9 m/s | 34 % (100 %) | 37 / 339 ppm | 19 % of the supply | 0.9 m/s; 0 % | none |
| g10 | 10 mm | 1.0 | 0.0 | 2.9 m/s | 37 % (97 %) | 40 / 373 ppm | 23 % of the supply | 0.9 m/s; 0 % | none |
| g5_draw20 | 5 mm | 1.2 | 0.0 | 2.9 m/s | 27 % (99 %) | 31 / 277 ppm | 15 % of the supply | 1.8 m/s; 0 % | none |
| g5_spill10 | 5 mm | 0.9 | 0.0 | 2.9 m/s | 17 % (62 %) | 21 / 177 ppm | 10 % of the supply | 0.9 m/s; 0 % | 27 m³/h |
| g5_spill20 | 5 mm | 0.8 | 0.0 | 2.9 m/s | 2.2 % (6.5 %) | 7 / 27 ppm | 1 % of the supply | 1.0 m/s; 8 % | 53 m³/h |
| g5_purge10 | 5 mm | 1.0 | 0.1 | 2.9 m/s | 6.9 % (31 %) | 12 / 73 ppm | 9 % of the supply, 39 % of it enclosure gas | 1.8 m/s; 0 % | 27 m³/h |
| g3_spill10 | 3 mm | 0.9 | 0.0 | 2.9 m/s | 6.0 % (21 %) | 11 / 65 ppm | 3 % of the supply | 2.0 m/s; 14 % | 27 m³/h |
| g3_jet15 | 3 mm | 1.0 | 0.0 | 4.3 m/s | 16 % (63 %) | 20 / 160 ppm | 8 % of the supply | 3.1 m/s; 88 % | none |
| g3_jet15_purge10 | 3 mm | 1.0 | 0.1 | 4.3 m/s | 0.3 % (0.9 %) | 5 / 8 ppm | 3 % of the supply, 0 % of it enclosure gas | 3.1 m/s; 88 % | 40 m³/h |
| g5_v100 (gantry at 100 mm/s) | 5 mm | 1.0 | 0.0 | 2.9 m/s | 33 % (99 %) | 37 / 338 ppm | 19 % of the supply | 1.2 m/s; 0 % | none |
| g5_fine (1.5 times finer mesh) | 5 mm | 1.0 | 0.0 | 2.9 m/s | 23 % (98 %) | 27 / 238 ppm | 14 % of the supply | 0.8 m/s; 10 % | none |
| g5_fine2 (2 times finer mesh) | 5 mm | 1.0 | 0.0 | 2.9 m/s | 24 % (97 %) | 28 / 246 ppm | 13 % of the supply | 1.4 m/s; 0 % | none |
| g5_spill20_fine (1.5 times finer mesh) | 5 mm | 0.8 | 0.0 | 2.9 m/s | 0.5 % (1.0 %) | 6 / 10 ppm | none (1 % flows out) | 0.8 m/s; 23 % | 53 m³/h |
| g3_jet15_purge10_fine (1.5 times finer mesh) | 3 mm | 1.0 | 0.1 | 4.3 m/s | 0.6 % (1.4 %) | 6 / 11 ppm | 3 % of the supply, 0 % of it enclosure gas | 3.1 m/s; 87 % | 40 m³/h |

![Enclosure gas over the shroud's section](out/gas/fig_shroud_cfd_field.png)

*Enclosure gas (dark) across the shroud's section, from `shroud_cfd.py` (log scale). Top: suction equal to the supply;
the jet (white) mixes fast, and enclosure gas slides in under the supply skirt along the powder. Middle: suction at
0.8 times the supply, so the excess leaves under the trailing skirt, only 1 % of the supply still comes in under the
supply skirt, and the powder sees almost only supply gas. Bottom: the shroud to build first, with a 3 mm gap, a
1.5 times faster jet and a purge of a tenth of its flow out of the supply skirt's underside; a layer of clean gas lies
along the powder across the strip. Profiles along the strip, for more cases, are in
[`out/gas/fig_shroud_cfd.png`](out/gas/fig_shroud_cfd.png).*

- **The supply jet pulls enclosure gas in under its own skirt.** A jet entrains the gas around it, and the nearest is
  the enclosure's, through the gap under the supply skirt. With the suction equal to the supply, 8-23 % of the
  supply's flow comes in there and runs along the powder beneath the jet. Next to that skirt the gas within 3 mm of
  the powder is 95 % enclosure gas at a 5 mm gap (38 % at 3 mm; the first bin of `profile_s_0_3mm` in
  [`out/gas/shroud_cfd.json`](out/gas/shroud_cfd.json)), and over the strip 15-37 % for 3-10 mm gaps. The
  gantry's speed does not change it (34 % at 10 mm/s, 33 % at 100 mm/s).
- **A little clean gas seals the gap.** Running the suction below the supply sends the excess out under the skirts,
  which cuts what comes in under the supply skirt (at a 5 mm gap, from 19 % of the supply to 10 % at 0.9 times and 1 %
  at 0.8 times). The enclosure gas within 3 mm of the powder falls with it: at 0.9 times the supply, 17 % at a 5 mm
  gap and 6.0 % at 3 mm; at 0.8 times, 2.2 %. The same 10 % fed as a purge out of the supply skirt's underside does
  better than spilling it: 6.9 %. Drawing 1.2 times the supply helps a little (27 %), since the flow along the powder
  speeds up.
- **That gas has to be clean, and so does the supply.** What spills or purges leaves the loop and must be replaced:
  27 m³/h at 10 % and 53 m³/h at 20 % for 8 heads. As fresh argon at issue 426's $16 per m³ that is about $42,500 or
  $85,000 per 100 h of build (estimate), five to ten times the enclosure's argon, so it would be drawn from the
  enclosure through a purifier, as in a glovebox (not sized here). The loop's own supply needs the same: a
  recirculating shroud returns the enclosure gas it draws in, so without a purifier its supply drifts to the
  enclosure's oxygen, and so does the powder's.
- **So the enclosure holds the oxygen.** With the enclosure at 100 ppm, the powder sees 100 ppm or less in every case
  (5-40 ppm with a clean supply), inside the lab's target of operating below 100-200 ppm, with an interlock at
  1,000 ppm ([`../vacuum-and-purge.md`](../vacuum-and-purge.md)). At 1,000 ppm the shrouds with a 10 % purge or a 20 % spill give 8-73 ppm,
  those with a 10 % spill 65-177 ppm, and the rest 153-373 ppm. Keeping the enclosure low in oxygen costs about $8,000 per 100 h (section 7, estimate); a
  narrow gap, a small purge and a purified supply then add margin.
- **PR 397's 2.5 m/s cross-flow, for fume and spatter, needs a stronger jet.** At 552 L/min a head, the cross-flow
  3 mm above the powder averages 0.8-2.0 m/s and reaches PR 397's 2.5 m/s over at most 14 % of the strip (23 % on the
  finer mesh). A 1.5 times faster jet (4.3 m/s, about 830 L/min a head) at a 3 mm gap averages 3.1 m/s, with 88 % of
  the strip at 2.5 m/s or more, and leaves the enclosure gas at 16 %. Run together at a 3 mm gap, the faster jet and a
  purge of 10 % of its flow give both: 0.3 % enclosure gas (5 / 8 ppm) and 88 % of the strip at 2.5 m/s, for 40 m³/h
  of clean make-up for 8 heads (about $63,500 per 100 h as fresh argon, estimate). That is the shroud this study would
  build first. On the 1.5 times finer mesh it gives 0.6 % and 87 %.
- **How far to trust it.** The model is 2D, isothermal and steady. A 1.5 times finer mesh moved the 5 mm balanced case
  from 34 % to 23 %, and a 2 times finer one left it at 24 %, so the finer meshes agree and the standard mesh reads
  the large shares high by about a third. The 20 % spill went from 2.2 % to 0.5 % and the recommended shroud from
  0.3 % to 0.6 %: read the small shares only as small (both sealed designs stay under 1 % on the finer mesh, but swap
  places). The share of the strip at 2.5 m/s rose on the 1.5 times finer mesh for the slower jets (0 to 10 %, 8 to
  23 %) and held for the recommended shroud (88 to 87 %).

## 8. Prior art: what others built, and why

From a research sub-agent's read of the makers' and institutes' own pages (December 2026) and the Edison literature
tasks ([`edison/`](edison/)). PR 444's [`largest-lpbf-parts/`](largest-lpbf-parts/README.md) lists the largest parts
each maker has shown.

| system | how it covers a big bed | size and lasers | what came of it | lesson for this concept |
|---|---|---|---|---|
| **GE Additive, Project ATLAS** BETA machine, 2017 | "Gantry-based architecture"; the "3D scanner translates with laser"; "Discrete dosing"; "Optimal air flow over the print area" | 1.1 x 1.1 x 0.3 m, Z to "1.0M and beyond"; one 1 kW laser | BETA machines with "a small group of customers", "more are available for delivery in 2018"; dosing cut powder use by "69 percent". It later printed the 1 m IN718 turbine center frame for the EU MOnACO project ([GE Aerospace, 2022-12-13](https://www.geaerospace.com/news/articles/manufacturing-product/turn-larger-lighter-additive-parts); [AIAA SciTech 2024](https://doi.org/10.2514/6.2024-1994); via PR 444), but no ATLAS product was announced | the closest precedent: a gantry, moving optics, local dosing and local gas at 1.1 m were built in "nine months". One laser, though ([GE, 2017-11-14](https://www.ge.com/news/press-releases/ge-additive-unveils-first-beta-machine-its-project-atlas-program); [GE Reports](https://www.ge.com/news/reports/an-engineers-dream-ge-unveils-a-huge-3d-printer-for-metals)) |
| **Fraunhofer ILT, futureAM**, 2017-2021 | a processing head with "five laser-scanner-systems" on linear axes, "synchronized movement of the galvanometer scanners and the linear axis system", and a "local inert gas system" | 1000 x 800 x 500 mm (later 1000 x 800 x 350 mm) | a research machine; "a factor of 10" productivity claimed against conventional LPBF ([futureAM, 2019](https://www.futuream.fraunhofer.de/en/news_and_media/scalable-machine-concept-for-LPBF.html)); a paper on laser-plume interaction in multi-scanner LPBF ([Tenbrock et al. 2021](https://doi.org/10.1016/j.addma.2020.101810)) | on-the-fly multi-scanner heads and local shielding work at 1 m. No stitch accuracy published ([ILT, 2017](https://ilt.fraunhofer.de/en/press/press-releases/press-release-2017/press-release-2017-11-8.html); [futureAM, 2019](https://www.futuream.fraunhofer.de/en/news_and_media/video-multi-scanner-on-the-fly-processing-LPBF.html); [2020](https://www.futuream.fraunhofer.de/en/news_and_media/video-lpbf-scalable-machine-concept.html)) |
| **Adira AddCreator** ("tiled laser melting"), 2016-2023 | a chamber with its own optics that "moves around the powder bed", lasing 250 x 250 mm tiles; "scan fields are overlapped" | 1000 x 1000 x 500 mm; 400 W lasers ([3D Printing Industry, 2017](https://3dprintingindustry.com/?p=125455)), four then five ([3DPrint.com, 2023](https://3dprint.com/302379/slm-solutions-acquires-addcreative-tech-to-enhance-large-scale-metal-3d-printing/)) | Nikon SLM bought the technology and team in 2023: "up to 12 lasers", "1m by 1m", "based on the Fraunhofer ILT moveable process head technology" | tiles stitch in X and Y; the "100 micron accuracy" quoted is "of the laser system", and no stitch accuracy was published ([3D Printing Industry, 2017](https://3dprintingindustry.com/?p=125455); [Siemens blog, 2021](https://blogs.sw.siemens.com/solidedge/adira-introduces-new-additive-manufacturing-process-for-large-scale-parts/); [Nikon SLM, 2023-08-08](https://nikon-slm-solutions.com/?p=4897)) |
| **Fixed galvo arrays** (Eplus3D, BLT, Farsoon, Nikon SLM, Velo3D, Colibrium) | many fixed scanners with overlapping fields over a fixed bed | Eplus3D EP-M2050 (2058 x 2058 x 1100 mm, Z to 2000 mm as an option; 36 lasers, 49 or 64 optional) and EP-M3050 (3050 x 3050 x 1200 mm, 100); BLT-S1500 (1500 x 1500 x 1200 mm, 26); Farsoon FS1521M (Ø1530 x 1650 mm, 16); Nikon SLM NXG XII 600E (600 x 600 x 1500 mm, 12); Velo3D Sapphire XC 1MZ (Ø600 x 1000 mm, 8 x 1 kW); Colibrium X Line 2000R (800 x 400 x 500 mm, 2 lasers, via PR 444). Colibrium Additive is GE Additive, renamed in 2024 ([GE Aerospace](https://www.geaerospace.com/news/press-releases/ge-additive-rebrands-colibrium-additive)), so ATLAS's maker now sells fixed-optics machines | the industry's choice: products to about 2 m and a 3 m machine shown in 2026, with show parts to 2.8 m (PR 444) | proven, and fast per hour when the part fills the bed, but most lasers idle on shells and recoating takes 32-62 % of the time (section 3.4). Specs from PR 444's README and Edison's [`edison/moving-optics-lpbf/answer.md`](edison/moving-optics-lpbf/answer.md) |
| **ORNL rotary powder bed** (Wang et al. 2024) | a toroidal bed turns under fixed scanner stations that mark on the fly, so spreading and lasing never stop | a 1 m rotating table; 2 lasers in the baseline | modeled: 18-50 cm³/h per laser at 1,000-4,000 mm/s, and a 20-laser retrofit raising output from 27 to 294 parts a quarter | recoating disappears into the rotation; the annulus suits rings and nozzles only ([Wang et al. 2024](https://doi.org/10.1089/3dp.2022.0288), via Edison) |
| **Sheffield Diode Area Melting** (Zavala-Arredondo, Mumtaz) | an array of low-power diode lasers on an XY gantry, like an inkjet head | research rigs, 9 to 100 diodes | slow scanning gave heat-affected zones up to about 1 mm; the chamber held about 0.2 % O₂ | a gantry of many small beams is cheap but slow, and fine features suffer (via Edison) |
| **RWTH ALPHA 140** (Bernsmann et al. 2023) | a Cartesian XY gantry moves the beam itself, no galvo | one 200 W laser | 150 mm/s at most | without galvos the beam is too slow for LPBF rates (via Edison) |
| **Seurat area printing** | a 2D image of the layer projected tile by tile from a pulsed laser and a light valve ([LLNL origin](https://doi.org/10.1364/OE.25.011788)) | 450 x 450 x 450 mm | "3kg/ hr" in 2023, with "1,700kg/hr" the 2030 goal ([TCT, 2023](https://www.tctmagazine.com/new-territories-seurat-technologies-on-the-additive/)) | the most likely route to a large jump in rate; it would still need large beds and stitching |
| **Aerosint selective powder deposition** | a drum lays two powders, each only where it is needed | recoater-scale | bought by Desktop Metal (2021), sold to Schaeffler (2023) | local dosing is buildable as a recoater ([3dnatives, 2021](https://www.3dnatives.com/en/desktop-metal-aerosint-150720215/); [3DPrint.com, 2023](https://3dprint.com/304568/schaeffler-acquires-multi-material-3d-printing-division-from-desktop-metal/)) |

**Why the industry chose fixed arrays.** Galvos are fast and mature, nothing heavy moves above the powder, and a fixed
array scales by adding lasers to a frame, which customers buy as productivity. The moving-optics programs that reached
about 1 m (GE's ATLAS, Fraunhofer ILT, Adira) did not become catalog machines that this study found: ATLAS printed
MOnACO's 1 m frame (2022), but no ATLAS product was announced, and Adira's technology went to Nikon SLM in 2023 with no product
announced. None of them published a stitch accuracy, and none had what this study adds: a budget for the stitch,
inline checks of each strip, and a bed that moves in Z under a low bridge.

## 9. Alternatives and the comparison table

Every alternative below runs through the same timing model (section 3), and the motion budget covers the gantry, the
fixed array and the rotary bed (section 4). Sizes, costs and maturity levels are estimates unless a source is given.

- **A. The gantry bay** (Sterling's concept, changed as in section 2: Z in the bed modules, fiducials every pass, a
  tool row on both sides of the bridge). A variant with two bridges of 4 heads ("gantry train, 2 x 4") times about
  the same as one bridge of 8 (section 3.2).
- **B. A fixed galvo array over a fixed bed,** the industry's route, sized here with one 1 kW laser per 400 mm field.
- **C. A rotary bed** (ORNL's architecture, scaled up): an annulus 1.0-2.4 m across turns under four arms with two
  heads each, plus a doser station and a profilometer station, and descends in a helix so it never stops to recoat.

  ![Rotary bed concept](out/cad/render_rotary_bed_overview.png)

  *The rotary alternative (`concept_cad.py`): a 2 m ring grows on the annulus; the slot doser and the profilometer
  sit at their own stations between the arms. Sizes are concept estimates.*
- **D. Roaming heads with local chambers** (Adira's route): four heads, each in its own small chamber with its own
  leveler, lase 400 mm tiles anywhere on the bed, with no bridge across it.
- **E. A hybrid cell: an LPBF seed on the gantry bay, then LP-DED extensions** (ENABLE.01.27A's split; below).
- **F. DED alone,** laser powder (LP-DED) or wire arc, as the reference for rate.

| | A. gantry bay, 8 heads | B. fixed array | C. rotary bed, 8 heads | D. roaming heads, 4 | E. hybrid: gantry seed + LP-DED | F. DED alone |
|---|---|---|---|---|---|---|
| **build time, IN718 nozzle 1 m / 2 m** (model) | 82 / 301 h with a full bed; 109-130 / 407-493 h dosing inside 0.5-1.5 mm lased walls (section 5) | 87 / 279 h (16 / 36 lasers) | 77 / 308 h | 117 / 470 h with a full bed; 169-210 / 681-851 h with lased walls (half the lasers of A; per laser as good or better, about 16 against 12-13 cm³/h) | 2 m with a 1.4 m seed (full bed): 488 h with DED at 80 cm³/h, 1,955 h at 16 cm³/h | LP-DED 151 / 604 h; wire arc cannot make channel walls |
| **build rate, 2 m IN718 nozzle** (model, an upper bound: PR 444's real builds over 1 L ran at a median 26 cm³/h; [`summary.md`](out/timing/summary.md), [`walls.md`](out/timing/walls.md)) | 102 cm³/h with a full bed (13 per head); 62-75 cm³/h of part with lased walls | 110 cm³/h (3.1 per laser) | 100 cm³/h (12.5 per laser) | 65 cm³/h (16 per head) | 63 cm³/h with DED at 80 cm³/h; 16 cm³/h with DED at 16 | LP-DED 51 cm³/h; wire arc 148 cm³/h on the 2 m ring, but no channel walls |
| **2 m ring / 2 m block** (model) | 192 / 2,386 h | 120 / 839 h (36 / 24 lasers) | 204 h / annulus only | 368 / 4,752 h | as A for the seed; flanges and bosses by DED | LP-DED 528 / 6,300 h; wire arc 235 / 2,260 h |
| **share of time spent on powder** (section 3.4) | 3-29 % | 32-62 % | 10-25 % | 0-2 % | as A | none |
| **stitch at 95 %, quiet / office floor** (section 4; 3 µm fiducial fix) | 11 / 15 µm (18-29 / 21-31 µm with a 6-10 µm fix) | 12 / 30 µm with fiducials (19-30 / 34-41 µm with a 6-10 µm fix); 34 / 44 µm without | 13 / 26 µm with a fix every revolution and cantilevered arms (20-30 / 30-38 µm with a 6-10 µm fix); 12 / 12 µm with the arms on outer columns (19-29 / 19-30 µm) | tiles in X and Y; no stitch accuracy published | as A in the seed; the seed-to-DED interface to be qualified | no seams |
| **finest walls** | LPBF: under 0.25 mm ([Gradl](https://doi.org/10.13140/rg.2.2.10504.75527), via Edison) | LPBF | LPBF | LPBF | LPBF in the seed; over 1 mm in the DED | LP-DED: over 1 mm (same source); wire arc: several mm, then machining (estimate) |
| **powder in the machine, 2 m nozzle** (section 5) | about 1,200 kg, dosed inside printed walls | about 39,700 kg, full bed | the annulus only (between the two) | local | as A for the seed | powder or wire as deposited |
| **cost class** (estimate) | high: 8 x 1 kW heads, precision axes over several meters, enclosure, and a purifier for the shrouds' clean gas | highest: 16-36 x 1 kW and a 2 m chamber | high, plus a large precision turntable | medium: 4 heads, but 4 chambers | A plus a DED head on the bridge or a robot | lowest per kg/h |
| **main risks** | a 3 µm fiducial fix is unproven; a quiet floor and a low bridge are required; local dosing walls (16-64 % more time); the moving shroud, which needs a clean purge and a faster jet (section 7.1) | idle lasers; recoating share; gas flow across 2 m; 10-40 t of powder | annular parts only; synchronization in polar coordinates; a sealed rotating powder annulus | seams in both directions; four moving chambers to keep inert; checks add 15-30 % if each head waits | two processes to qualify, and their interface; distortion of a large seed | resolution and surface; machining; channels need LPBF |
| **maturity** (estimate) | parts at TRL 9 elsewhere (on-the-fly galvos in marking); moving-optics LPBF prototypes at 1 m (GE, ILT); the whole bay TRL 3 | products to about 2 m (TRL 9), a 3 m machine shown in 2026 | research (TRL 3-4) | prototype, bought by Nikon SLM in 2023 (TRL 5-6) | NASA clad LPBF liners with LP-DED jackets in a separate machine, and printed LP-DED nozzles up to 2.41 m across and 2.82 m tall (via Edison); one cell for both: TRL 3-4 | LP-DED nozzles over 2 m at NASA; wire arc in production |

### 9.1 The hybrid split, in numbers

[`hybrid_estimate.py`](hybrid_estimate.py) cuts the nozzle where its diameter equals the largest seed an LPBF
machine holds. LPBF builds the narrow end (where the channels are finest), and LP-DED adds the wide end. Results are
in [`out/hybrid/hybrid.md`](out/hybrid/hybrid.md) (estimate; changeover 8 h; DED rates from NASA's numbers in
[`ded.csv`](ded.csv); seed times are for a full bed: dosing inside lased walls, which the one-cell hybrid relies on
(section 1), would add about 32-64 % to them, section 5):

| IN718 nozzle | seed up to | seed's share of the metal | seed on the 8-head gantry | extension by LP-DED: 1 head at 80 cm³/h / 2 heads / 1 head at 16 cm³/h | total with 1 head at 80 / at 16 cm³/h |
|---|---|---|---|---|---|
| 1 m | 0.6 m (an NXG XII 600-class seed) | 24 % | 20 h | 115 / 57 / 574 h | 143 / 602 h |
| 1 m | 1 m (all LPBF) | 100 % | 82 h | - | 82 h |
| 2 m | 1 m (a 1 m-class seed) | 11 % | 30 h | 539 / 270 / 2,696 h | 577 / 2,734 h |
| 2 m | 1.4 m | 39 % | 114 h | 367 / 183 / 1,834 h | 488 / 1,955 h |
| 2 m | 2 m (all LPBF) | 100 % | 300 h | - | 300 h |

- **For a channel-wall nozzle, a bigger LPBF seed is faster, not slower.** LP-DED's 80 cm³/h is its rate on thick
  walls; on fine channel walls NASA kept the rate below 16.4 cm³/h. At 16 cm³/h a hybrid 2 m nozzle takes
  2,000-2,700 h, against 300 h for the 8-head gantry alone with a full bed (407-493 h with lased walls).
- **DED earns its place on thick, simple metal:** flanges, bosses, attachment rings and jackets, where its rate holds
  and the walls are well over 1 mm. That is how NASA uses it: LPBF liners, LP-DED jackets and extensions (via Edison,
  [`edison/hybrid-lpbf-ded/answer.md`](edison/hybrid-lpbf-ded/answer.md)).
- **So large-format LPBF changes where the cut goes.** A 0.6 m machine forces DED to build most of a 1-2 m nozzle,
  channels included. A 1-2 m gantry bay lets LPBF build every channel-wall section, and leaves DED the thick
  features.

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
2. **A scan controller that adds the encoder to every command.** FT-1's RTC4 is chosen for its 2003 XY2-100 head. On
   the RTC4, processing on the fly is an option: the manual lists the "MARKING ON THE FLY" connector as a "Connector
   for Processing-on-the-fly applications (optional)" and covers it in a separate supplement ([RTC4 manual, Rev. 1.3
   e](https://www.manualslib.com/manual/1581336/Scanlab-Rtc-4.html?page=8)). So check that the used card has that
   connector, and which encoder signals the supplement allows; if not, FT-1's own fallback, an RTC5 with SCANLAB's
   XY2-100 converter, also lists processing on the fly ([SCANLAB's RTC
   comparison](https://www.scanlab.de/sites/default/files/2020-08/14_RTC4_control%20boards.pdf)); section 4.3 lists
   what the current cards do.
3. **A long plate**, about 300 x 60 mm, with fiducial targets along both edges every 25 mm, and a camera that sees
   them through or beside the scan lens (FT-1's monitoring camera has 39.5 µm pixels over 160 x 120 mm).
4. **Local powder:** the lab's line-tube doser ahead of the field, a small leveling roller, and printed containment
   walls; weigh each dose.
5. **A line profilometer** (or the camera with raking light) between the leveler and the field.
6. **A small recirculating shroud** over the field, with an O₂ sensor at the plate, built like section 7.1's
   recommended one: a 3 mm skirt gap, a strong jet, and a clean purge out of the leading skirt's underside.

**What to measure, in order:**

| test | what it answers | pass mark (from this study) |
|---|---|---|
| Mark crosses on a coated plate at 0, 1, 5, 10 and 50 mm/s, measure them under a microscope | on-the-fly placement error against speed | under 5 µm, flat with speed (estimate; the budget's timing error is 0.1 µm at 10 mm/s and at most 1 µm at 100 mm/s) |
| Build AlSi10Mg (FT-1's alloy) coupons across a seam lased from two plate positions, with designed offsets of 0, ±10, ±30, ±60 and ±150 µm; section them, or CT them | the stitch tolerance on our own process, to replace Rindler's and Marquez's numbers | no flaws at the offsets the budget predicts: 11-15 µm at 95 % with a 3 µm fix, 18-31 µm with today's 6-10 µm |
| Run 8 h with a fiducial fix every few minutes, logging scan-head and frame temperatures | the drift the fiducials must remove, against the budget's galvo and thermal terms | residuals after each fix near the 3 µm target (estimate; published scan-field calibrations reach about 6-10 µm, 1σ) |
| Dose and level strips inside printed walls, weighing every dose and mapping every layer | packing and layer height from the dose and the height map, against the doser-line DEM | packing to ±0.02, height to ±5 µm (estimates) |
| Seed defects (a short feed, a streak, a raised particle) and run the check-before-lase step | whether the check catches what matters before the laser does | all seeded defects found, under 2 % false alarms (estimate) |
| Move the shroud, or the plate under it, at working speed | O₂ at the melt and spatter cleared under a moving local hood | at or under the box's own O₂ reading; with the box at 1,000 ppm and the hood fed clean argon, about 8-73 ppm at the plate with a 10 % purge or a 20 % spill, 153-373 ppm with neither (section 7.1) |

**What it costs and how long:** one precision axis, one line profilometer and a scan-controller upgrade are the main
purchases. The rest is FT-1's. That is a small fraction of FT-1's own budget (estimate), and the six tests above are
a few weeks of machine time once FT-1 prints (estimate). The results are also ENABLE.01.27A's Phase I item 5
(metrology, microstructure and properties on an exemplar section) at coupon scale.

## 11. Done and not done

**Done**

- A timing model that schedules real layer geometry: 4 part archetypes, 8 sizes from 0.25 to 3 m, 3 alloys, 15
  machine set-ups and 2 kinds of DED, with spreading at 50, 100 and 200 mm/s and the inline check pipelined or
  blocking. Its fixed array runs at 5.5 cm³/h per laser, against PR 444's measured median of 5.6 (section 3).
- A motion study: a frame FEA of the portal (54 cases of span, height, material and head count; modes, floor
  vibration, sag, heat), a CalculiX shell check of the bridge, and a stitch budget with sourced galvo, encoder and
  floor specs for 7 set-ups on 2 floors, plus an FEA and a budget for the rotary bed's arms (section 4).
- Powder and gas arithmetic: inventory with local dosing, doser throughput, packing from weighed doses, the
  profilometer's data rate, and argon for four gas options (sections 5, 7).
- Literature: four Edison tasks (moving optics, layer time, hybrid LPBF-DED, and, in this run, scan-field
  registration accuracy) and research sub-agents (galvo-stage synchronization and drift specs; prior art), with the
  metrology sources added in this run (sections 4, 6, 8).
- Concept CAD of the gantry bay and the rotary bed (CadQuery, STEP files) with four renders (sections 2, 9).
- A hybrid seed-plus-DED estimate for the channel-wall nozzle (section 9.1).
- A rerun of the timing model with local dosing's containment walls lased, for rings and nozzles (section 5), and
  the time per layer for each set-up (`per_layer.py`, section 3.4).
- Three independent reviews of this README against its sources and script outputs, with their corrections applied.
- A 2D CFD of the traveling shroud (15 cases: skirt gap, suction against supply, a purge, jet speed and the two
  together, gantry speed, and finer meshes), in place of `powder_gas.py`'s assumed 10-30 % entrainment (section 7.1).
- ENABLE.01.27A's full text read and mapped (section 1), and a list for an FT-1-scale demonstration (section 10).

**Not done**

- **The bed's Z lifts are not modeled.** Neither the screw jacks' stiffness nor how well several modules stay in
  step when lowered together is in the stitch budget.
- **The rotary bed's turntable is not modeled.** Its arms have an FEA, but the table's bearing, drive and runout are
  estimates, and the posts' bases are taken as rigid.
- **The shroud's CFD is 2D, isothermal and steady, on up to three mesh levels.** It leaves out the shroud's ends along the bridge, the plume's heat, and
  spatter and fume, and its scalar stands in for oxygen without modeling the purifier that would clean the
  make-up gas.
- **No thermal or residual-stress model** of meter-scale parts, of the containment walls, or of a large seed
  distorting before DED.
- **Costs are classes, not quotes.** No vendor was asked.
- **The fiducial fix of 3 µm is a target,** and it sets the floor of the budget. Published scan-field calibrations reach
  about 6-10 µm (1σ per head), and none through an LPBF chamber's gas was found. It is the first thing to test.
- **Some sources were read only second-hand:** Rindler's 2022 thesis and Pfalz et al. 2023 via Edison; Tenbrock et
  al. 2021 not at all (closed access). Whether FT-1's used RTC4 has the optional on-the-fly connector, and which
  encoder signals it takes, is not checked (section 10).
- **A claim from the first run was dropped:** "Renishaw: recoating 28 % of the time with one laser, 53 % with four"
  could not be traced to a source.
- **The timing model leaves out** support structures, and rotary or DED runs of trusses and blocks. The containment
  walls are lased only in `walls_estimate.py`, for rings and nozzles on the gantry and the roaming heads.
- **The floor vibration of any real site** was not measured.

## 12. Files and how to rerun

| file | what it does | output |
|---|---|---|
| [`timing_inputs.csv`](timing_inputs.csv), [`machines.csv`](machines.csv), [`ded.csv`](ded.csv) | inputs with sources or "estimate" | |
| [`timing_model.py`](timing_model.py) | build time by layer geometry, for every part, size, alloy and set-up | `out/timing/builds*.csv` |
| [`timing_figures.py`](timing_figures.py), [`timing_summary.py`](timing_summary.py) | figures and the README's tables | `out/timing/` |
| [`gantry_modal.py`](gantry_modal.py) | frame FEA of the portal | `out/motion/gantry_modal.*` |
| [`ccx_bridge_check.py`](ccx_bridge_check.py) | CalculiX shell model of the box bridge (needs `ccx`) | `out/motion/ccx_bridge_check.*` |
| [`motion_budget_inputs.csv`](motion_budget_inputs.csv), [`motion_budget.py`](motion_budget.py) | the stitch error budget | `out/motion/motion_budget.*`, `fig_motion_budget.png` |
| [`rotary_modal.py`](rotary_modal.py) | frame FEA of the rotary bed's arms and post | `out/motion/rotary_modal.*` |
| [`rotary_budget_inputs.csv`](rotary_budget_inputs.csv), [`rotary_budget.py`](rotary_budget.py) | the same budget for the rotary bed | `out/motion/rotary_budget.*` |
| [`powder_gas.py`](powder_gas.py) | powder inventory, doser, packing, profilometer and argon | `out/powder_gas/` |
| [`hybrid_estimate.py`](hybrid_estimate.py) | LPBF seed plus LP-DED extension | `out/hybrid/` |
| [`walls_estimate.py`](walls_estimate.py) | the timing model with local dosing's containment walls lased | `out/timing/walls.*` |
| [`per_layer.py`](per_layer.py) | average time per layer, from the two above | `out/timing/per_layer.*` |
| [`shroud_cfd.py`](shroud_cfd.py) | 2D OpenFOAM model of the traveling shroud: enclosure gas reaching the powder (needs Docker) | `out/gas/` |
| [`concept_cad.py`](concept_cad.py), [`concept_render.py`](concept_render.py) | concept CAD (CadQuery) and renders (PyVista) | `out/cad/` |
| [`edison/`](edison/) | the four Edison tasks, with every artifact | |
| [`largest-lpbf-parts/`](largest-lpbf-parts/README.md) | PR 444's study of the largest LPBF parts | |

```bash
cd desktop-lpbf/large-format
pip install numpy scipy matplotlib cadquery pyvista    # CalculiX (ccx) only for ccx_bridge_check.py
python timing_model.py                                 # then --spread 50 --tag _spread50, and --spread 200 --tag _spread200
python timing_figures.py && python timing_summary.py
python gantry_modal.py && python ccx_bridge_check.py && python motion_budget.py
python rotary_modal.py && python rotary_budget.py
python powder_gas.py && python hybrid_estimate.py && python walls_estimate.py && python per_layer.py
python shroud_cfd.py run-all                           # OpenFOAM v2406 in Docker, via ../pareto/gas-cfd/grun.sh; about 3.5 h
python concept_cad.py && xvfb-run -a -s "-screen 0 1600x1000x24" python concept_render.py
```
