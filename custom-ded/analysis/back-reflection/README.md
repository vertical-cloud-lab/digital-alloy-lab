# Back reflection into the CuDED-1 head and fiber (issue 514)

[Issue 514](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/514), ping 3 of
[`../../pings/README.md`](../../pings/README.md), asks how much of CuDED-1's 1 kW, 1,080 nm beam comes back off
copper, nickel-aluminum bronze (NAB) and copper-nickel, into the coaxial head and its 50 µm fiber, and what stops
it. The method is the aluminum LPBF's back-reflection study (issue 451, `desktop-lpbf/analysis/optics/back-reflection/`
on PR 294's branch), rebuilt for a DED head. A DED head adds a nozzle bore and a protective window, the pool sits
under a powder stream, and a bead grows behind it. Every number below is one of three things: a model result from the
scripts here, a sourced value (linked), or marked *estimate*.

## The answer

- **What comes back.** A level head over bare polished copper sends 916 W of the 1 kW back to the fiber end. Of
  that, 4 W goes into the core, 157 W into the cladding, and about 755 W onto the end cap's holder. NAB and
  CuNi 90/10 return 2-3.5 % less.
  - A level head over a real pool and bead returns up to 120 W (135 W rippled), nearly all onto the holder (core
    under 1 W).
  - The worst pool shapes are smooth caps centered on the beam, which act as a cat's eye. Through the head's real
    lenses they send up to 114 W into the core and 740 W into the cladding (§2). The CAD child's head (Head C) gives
    the same from its own scan: 119 W and 736 W. Any ripple on the cap blurs the cat's eye: 1-2 W into the core.
- **A 10° tilt with the beam pointing along the travel stops it in normal work.** Pushing at 10°, no bead (on a
  plate, on a wall or beside a pad) sends more than 1 W to the fiber end, and a polished plate sends none. Rough cold
  plates still scatter 18-100 W back.
  - A rippled pool adds a little: up to 35 W at the strongest ripple tried (an RMS slope of 0.2 rad, *estimate*),
    10 W on Head C. The photodiode's mean reading stays at about half its trip or less (44-53 W against 100 W;
    §2, §5).
  - The scan direction matters as much as the tilt. Dragging (the beam pointing back at the bead) returns up to
    550 W at 10°; moving across the track, up to 210 W. So deposition is unidirectional, within 45° of the push
    direction.
  - **3-6° is not enough.** On a flat plate at 3°, 790 W lands on the head's wall under the focus lens. At 6°, the
    nozzle bore turns 650 W back up onto the holder (840 W with the focus below the plate). The safety README's
    "3-6° tilt" ([`../../safety/README.md`](../../safety/README.md), hazard 4) should read 10°.
- **Copper never melts cold, so the start needs a pad.** A cold Cu plate (polished, oxidized or grit-blasted) never
  forms a pool at 1 kW with a 1.5 mm spot, so the mirror return would last as long as the laser stays on.
  - A grit-blasted 316 stainless start pad melts within 13 ms on a 50 ms ramp, and returns 15-20 W at any tilt.
  - NAB and CuNi 90/10 melt only when oxidized or grit-blasted and preheated to 400 °C, in 57-61 ms on the ramp.
    Cold, they come within 7-12 % of melting, so that is close. Laying powder first melts them on a cold plate in
    36-114 ms on the 50 ms ramp (§6, [`out/coldstart.md`](out/coldstart.md)).
- **No laser maker publishes what returned power its laser tolerates**, so the trip has to be the machine's own
  (§4):
  - Raycus's and MAX's 1 kW manuals describe no return sensor at all;
  - IPG's trips at an unstated level;
  - nLIGHT fits hardware protection.
  A water-cooled QBH plug takes 0.5 kW of lost light continuously; an air-cooled one takes 10 W.
- **The monitor.** An InGaAs photodiode goes in the head's camera port, behind a 1,000 nm longpass and a diffuser. It
  reads the return through the camera splitter's small leak at 1,080 nm, and compares it with **the laser's own
  output-power signal** at two levels (§5):
  - **10 %, through a 500 ms filter,** for the fiber end, whose limit is thermal. Every one of the 247 over-limit
    cases passes it, rippled pools and powder included. It sits 1.9-2.25× above the highest mean reading in normal
    work (a rippled pool pushing at 10°: 44 W in the facet model, 53 W averaged over frozen ripple patterns) and
    2.66× below the lowest hazard; any fiber-end hazard reads at least 2.55× it. The smallest hazard trips it in
    0.24 s, with 60 J onto the fiber end; a water-cooled plug is rated for 20 kJ.
  - **50 %, through a 10 ms filter,** for the core. Only a smooth cat's eye loads the core, and each reads at least
    1.7× this level (1.5× on Head C). It trips in 9.0 ms (11.0 ms on Head C), cutting the laser's modulation and
    enable inputs, with about 1 J into the core.
  - **The pool's slosh sets both filters** (§5, `run_slosh_trip.py`). No 10° raster, smooth or rippled, and no start
    pad reaches either level on average, but a sloshing pool sends bursts over both. Simulated in time on §2's tilt
    maps at 0.1-0.2 rad RMS (*estimate*; no measurement exists), an unfiltered 50 % level would trip about 130-40,000
    times an hour, and a 50 ms filter on the 10 % level 860 times an hour if the pool sloshes at 50 Hz (6,400 at
    20 Hz). A 2.5-4 mm pool sloshes at about 20-85 Hz (*estimate*). Through 10 ms and 500 ms, no case trips at
    20-100 Hz with the map interpolated (at most 3 an hour read at its nearest point), as long as the pool never
    tilts as a whole past 29°. A 5 ms filter, the first choice, lets up to 2 an hour through at 20-25 Hz, and up to
    122 read at the nearest point.
  - A relay in the safety chain backs both up, 11 ms after either level trips. The laser's power signal goes
    through the same filters as the reading, so a ramp or a laser-off doesn't move the ratio. The board's parts
    come to about $165 (`trip_board.csv`).
  - The same levels work for the CAD child's head (Head C), with margins of 5.7× and 2.8× on the 10 % level.
  - If a level head is ever used for deposition on Head B, the 10 % level has to go up to 20 %, with only a 1.35×
    margin.
- **Inside the CAD child's head, the photodiode has a blind spot.** Its nozzle holder has a 34 mm bore, with the
  window 133 mm above the tip. In Head C's own pool-cap scan, a smooth, shallow pool dish 1 mm off the beam at 10°
  sends 850 W into that bore, and none of it reaches the window; at 15°, a dish 1.5 mm off sends 700 W. Rippled,
  the same dishes still leave 170-550 W there with the photodiode under its trip, and beads laid the wrong way
  (dragging, across the track, or with a level head) up to 685 W. One of the two thermostats (R07) belongs on the
  nozzle holder (§3, §7).
- **Heat.** A clean window warms 15 K from the forward beam alone. A fumed one (0.3 % absorbed a pass, *estimate*)
  warms about 440 K, conduction only.
  - The return adds up to 1.1× that, and pushing at 10° adds nothing.
  - The copper nozzle absorbs at most 107 W on Head B (dragging at 10°) and 144 W on Head C (a level head), under
    1.5 K on its cooling water.
  - Pushing at 10-15°, 850-900 W leaves the head region into the chamber in every bead case. Where it goes depends
    on the bead. On the CAD child's head, pushing at 10°, a low, wide bead sends up to 700 W onto the seal plate's
    underside, in a band 118-155 mm from the axis, at up to 91 W/cm² 300 mm from the pool; that calls for a dump
    there, or a 15° tilt (at most 180 W). A tall bead, the kind a wall needs, sends most of it out within 30° of the
    horizontal instead (up to 690 W, at about 10-12 W/cm² 300 mm away), and on top of a thin wall up to 500 W of it
    goes down past the wall's flank. So everything ahead of and beside the pool, below the plate, must be metal,
    down to the build plate (§3, §7).
- **For the coaxial-head CAD (PR 531):** a 10° working tilt, on a mount that reaches 0-15°. With the CAD's positive
  tilt (head top toward +X), deposit toward −X. Keep the photodiode in the splitter's side port at 368 mm, as
  drawn (§7).
- **No published measurement tests these numbers.** Nobody has published how much power copper sends back into the
  optics in DED or cladding. The nearest are two copper-welding theses from the University of Stuttgart's IFSW: one
  tilts its optic 10° with the beam along the travel to keep reflections out, as here; the other tilted about 12°
  and still had its 1 kW laser shut itself off at the start of welds, so it welded copper only up to about 900 W.
  A tilt test at commissioning checks the model on the real head (§11).

## 1. The model

`head.py` traces the beam in 3D, ray by ray (Monte Carlo, 10,000-400,000 rays a case). It follows the beam from the
fiber through the head to the work, and reflects it there with Fresnel's equations for the local angle. It then
follows the return back up until it is absorbed, leaves the nozzle region, or lands on the fiber end.

- Above the window, the train is sequential: each glass face in turn, with its anti-reflection loss.
- Below the window, it is not: the return can bounce up to 60 times between the work and the copper nozzle's bore,
  tip face and outer cone. The drawer's wall and the nozzle's top face inside it absorb whatever reaches them
  (*estimate*: a dark, rough wall); a shiny one would pass some of it on, up toward the window or back down.

Where the light ends:

| Bin | What it is |
|---|---|
| core, cladding | inside the 50 µm core (NA 0.22) or the cladding (NA 0.46) at the fiber face: guided back toward the laser |
| holder (`ferrule`, `qbh_face`) | the end cap and the QBH plug's face around the fiber: light the QBH's mode stripper and water have to take |
| head walls | the collimator, focus and lower tubes, the window mount and drawer |
| window | absorbed in the protective window (0.3 % a pass, a fumed window: *estimate*) |
| nozzle | absorbed by the copper nozzle (bore, tip face, outer cone; reflectance 0.90: *estimate*) |
| chamber | left the head and nozzle region: lands on the chamber's walls and ceiling (§3 follows it further) |
| tap | a monitor, not a bin: the return leaving the focus lens upward, which a photodiode at the camera beam splitter sees (§5) |

"Fiber end" below means core + cladding + holder. Energy closes to 10⁻¹³ W in `check.py`'s 12 cases.

**The head.** The BOM's head (H01) is a generic Chinese coaxial cladding head, so three versions are traced:

| | Head B (the baseline) | Head A (first pass) | Head C (the CAD child's head) |
|---|---|---|---|
| What it is | the values research found for a Raytools BC104-class head ([`sources/head-optics.md`](sources/head-optics.md)) | every value an *estimate* | the Edinburgh (Nanjing) OE CL100 / FL200 that the coaxial-head CAD child draws (PR 531) |
| Lenses | equi-biconvex fused silica, D30, f 100 and f 200, 4.5 and 4.8 mm thick, clear aperture 28 | plano-convex, the same focal lengths | biconvex, 2 inch: clear aperture 46 (*estimate*), 9.3 and 5.6 mm thick (*estimate*) |
| Cover glass and window | D30 × 1.5 cover glass above the collimator; D38 × 2 window (clear aperture 34) | no cover glass; 5 mm window | cover glass; D37 × 7 window (the CAD child's *estimate*), 133 mm above the tip |
| Nozzle | 7.5 mm bore at the tip opening to 18 mm over 60 mm (*estimate*), 15 mm stand-off | 5 mm bore, 12 mm stand-off | as drawn by the CAD child: D16 tip, cone and flange to D80 at 48.5 mm, bore 7.5 opening to 30; 14 mm stand-off |
| Fiber | 50/360 µm, NA 0.22 / 0.46, BPP 2 mm·mrad; 7 mm end cap (*estimate*: no source gives it) in a 22.5 mm QBH receiver bore | 50/400 µm, 4 mm end cap | as B |
| Collimator to focus lens | 60 mm (*estimate*) | 60 mm | 225 mm (scaled from the CL100 drawing) |

The beam is focused 19 mm above the work for a 1.5 mm spot. Focusing 19 mm below the work instead changes some
cases a lot: on a flat polished plate, 191 W instead of 122 W at 3° and 837 W instead of 650 W at 6°; a level head
over a bead, 120 W instead of 43 W. The bead and cap tables take the larger of the two, the flat table gives both
for polished Cu, and the ripple and frozen-pattern runs use the focus above. Real singlets focus about 5 mm above their paraxial focus,
so the lens stack is shifted until the smallest rms waist sits where it should.

**Surfaces** (`surfaces.py`, `powder.py`; every shape and roughness value is an *estimate*, run over a range):

- flat plates, polished or rough. Roughness uses a facet model, with an RMS slope of 0.08 for machined and 0.4 for
  grit-blasted. Grit-blasted plates take the oxidized state's reflectance (R 0.90 for Cu, against 0.97 polished).
  The 316 rows use iron's optical constants when polished (R 0.63) and an absorptance of 0.65 when grit-blasted
  (R 0.35, *estimate*);
- smooth pool caps: convex domes and concave dishes of radius 5-150 mm, 2.5 or 4 mm wide, centered up to 1.5 mm
  off the beam (the beam's axis stays on the pool);
- realistic beads. The pool rises from the plate at its front edge to the bead's height at its tail, with a
  parabolic cross-section. Three shapes (2.5 × 0.3, 2.0 × 0.5 and 1.8 × 0.8 mm) are laid in three settings (on a
  plate, on top of a thin wall, beside the last track of a pad), in 12 scan directions;
- powder: 45-150 µm spheres dropped on the plate as a sprinkle, a monolayer or two layers, with three random beds of
  each.

**Materials** (`materials.py`): Fresnel reflectance from complex indices along the Cu-Ni-Fe line (Johnson and
Christy), scaled to the melt-pool model's absorptances (`../../sim/meltpool/`). Each alloy has four states:
polished, oxidized, hot solid and liquid. The liquid pool uses the high end, R 0.90 for Cu (*estimate*). NAB and
CuNi 90/10 always return less than Cu: 2-9 % less on flat plates, up to 7 % in the bead reruns and 2-18 % on
powder. So Cu bounds them.

**Checks** (`python check.py`, all pass, about 20 s):

- the materials match the melt-pool model, and energy closes in 12 cases;
- a mirror at the focus, and a dome centered on the focus, send exactly the closed-form power back to the fiber end
  (on the work × R × the train's transmission), and a dome 0.1 mm off center does not;
- a flat mirror 19 mm either side of focus matches an independent paraxial trace of the same rays to 10⁻⁹, for
  Heads A and B;
- a point on the fiber axis leaves the collimator collimated (residual slope 2 × 10⁻⁶ of the input), and a paraxial
  collimated ray crosses the axis at the set focus, for all three heads with ideal and real lenses;
- the real biconvex train with a low-NA fiber gives the closed-form cat's eye (958.8 W against 958.8 W);
- tilt sign and azimuth don't matter on a flat plate;
- bead hits lie on the surface, with no self-hits;
- the rough-surface sampler: its facets' RMS slope is the σ asked for, and at 75° incidence the area-weighted
  mean slope matches its closed form within 1.4 standard errors (the check allows 4), with no draw falling back to
  the mean normal
  (the sampler before the second review's fix missed it by 130 standard errors at σ 0.5).

An independent review of the tracer (a separate agent with the code and no conclusions) checked the biconvex
geometry, the cover glass, the forward-ghost floor, the frame rotations and the window model. Its fixes are in.
None of them moved a result in the 24 representative cases it reran (the review's figure; those runs aren't kept).

A second independent review (2026-12-18), of the surfaces, the scan scripts and the monitor, found seven problems.
All are fixed, and every scan they touch was rerun for the numbers below:

- **The rough-surface sampler leaned toward grazing facets.** It weighted each facet by the wrong projected area and
  fell back to a mirror when a draw failed. Grit-blasted Cu under a level head now returns 52.1 W to the fiber end
  (51.1 W with 200,000 rays, `out/design.md`), against 58.5 W before and 51.5 W from the reviewer's exact integral
  (the review's figures). `check.py` now holds the sampler to its closed forms (above).
- **The design cases took one scan direction for each sector,** instead of the worst in it. Moving across at 6° on
  Head B now reaches 331 W.
- **The monitor's worst core energy left out the pool caps;** it now takes every case.
- **In the wall setting, part of the pool was labeled hot solid,** which reflects more (R 0.95 against the
  liquid's 0.90).
- **Powder runs stopped after 40 passes,** which side wraps could use up (at most 0.9 % of the light was left
  unresolved, the review's figure). They now run to 400.
- **The monitor didn't count the powder cases,** so a level head over powder wasn't among its hazards.
- **The smallest hazard's reading depends on ray noise,** since it is a case just over the limit. §5 now also gives
  a bound that doesn't.

The reviewer confirmed the rest, including the window's heating against a finite-difference solution (437 K
against 442 K from the formula; 577 K against 619 K at 3°, so the formula is an upper bound), Fresnel and the index
mapping, the cold-start sums, the bead geometry and the fiber-end and wall bins.

## 2. What comes back

Full tables: [`out/summary.md`](out/summary.md) (all three heads), from `run_flat.py`, `run_bead.py`,
`run_pool_scan.py` and `run_powder.py`.

**Flat cold plates, Head B**: fiber end, W at 1 kW, by head tilt; [core / cladding] for the level head. Focus 19 mm
above the plate unless marked.

| Plate | 0° | 3° | 6° | 10° | 15° | Nozzle at 10° (absorbed) | Chamber at 10° | Head walls at 3° |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Cu polished | 916 [3.7 / 157] | 122 | 650 | 0 | 0 | 95 | 822 | 788 |
| Cu polished, focus 19 mm below | 931 [1.2 / 62] | 191 | 837 | 0 | 0 | 95 | 832 | 736 |
| Cu machined | 463 [0.2 / 12] | 432 | 319 | 98 | 4 | 80 | 731 | 249 |
| Cu grit-blasted | 52 [0.0 / 0] | 51 | 49 | 46 | 39 | 26 | 768 | 25 |
| NAB polished | 894 [3.5 / 154] | 120 | 634 | 0 | 0 | 93 | 783 | 769 |
| CuNi 90/10 polished | 885 [3.5 / 151] | 118 | 628 | 0 | 0 | 92 | 767 | 761 |
| 316 polished | 593 [2.4 / 102] | 79 | 420 | 0 | 0 | 61 | 345 | 511 |
| 316 grit-blasted | 20 [0.0 / 0] | 20 | 20 | 18 | 15 | 9 | 264 | 11 |

- At 3°, the return misses the fiber but lands on the tube between the focus lens and the window (726 W).
- At 6°, it comes back up into the nozzle's bore, which relays it back up the axis, through the window, onto the
  holder: 650 W, all of it on the holder (837 W with the focus below the plate). The bore and tip absorb 95 W.
- From 10°, the nozzle's tip face takes the return and relays it out at 30° from vertical. The nozzle absorbs 95 W,
  and the rest leaves into the chamber.
- Head A, with plano-convex lenses, a 5 mm bore and a narrower head: 925 W at 0°, 326 W at 6°, 1 W at 10°.
- Head C, with the CAD child's head and nozzle: 933 W at 0°, 468 W at 3°, and 0 W from 6° on. Its bore opens to
  30 mm and its drawer is 85 mm long, so a 6° return isn't relayed back up. A 3° return lands on the head's walls
  instead (471 W).

**Realistic beads, Head B**: the largest value over 3 shapes, 3 settings, both focus signs and the scan directions
in each sector. Push: the beam points along the travel, within 45°. Drag: it points back at the bead. Across: the
head leans across the track. W at 1 kW.

| Tilt | Sector | Cases | Fiber end | Core | Cladding | Head walls | Nozzle | Chamber (mean) | Tap |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0° | level | 18 | 120 | 0.67 | 6.6 | 30 | 85 | 800 | 121 |
| 3° | push | 54 | 29 | 0.71 | 3.9 | 26 | 88 | 823 | 30 |
| 3° | drag | 54 | 557 | 0.22 | 28.1 | 94 | 85 | 714 | 564 |
| 6° | push | 54 | 17 | 0.00 | 0.0 | 9 | 43 | 857 | 18 |
| 6° | drag | 54 | 584 | 1.60 | 48.9 | 312 | 78 | 647 | 600 |
| 10° | push | 54 | 1 | 0.00 | 0.0 | 9 | 17 | 872 | 1 |
| 10° | across | 108 | 212 | 0.06 | 3.2 | 62 | 86 | 814 | 224 |
| 10° | drag | 54 | 549 | 0.56 | 64.8 | 279 | 107 | 632 | 571 |
| 15° | push | 54 | 0 | 0.00 | 0.0 | 3 | 6 | 876 | 0 |
| 15° | drag | 54 | 427 | 0.17 | 5.1 | 88 | 88 | 674 | 437 |

- At 10°, by direction (fiber end, W), with 0° = across and 270° = push: 0°: 128, 30°: 212, 60°: 466, 90°
  (drag): 549, 120°: 469, 150°: 212, 180°: 32, 210°: 7, 240°: 1, 270° (push): 0, 300°: 1, 330°: 57.
- Pushing at 10°, the largest fiber-end load in each setting is 0.5 W on a plate, 0.25 W on a wall, and 0.6 W
  beside the last track of a pad.
- The worst cases, rerun with 4× the rays in NAB and CuNi 90/10, return up to 4 % less than Cu (7 % on Head C).
- Head A's beads give the same pattern at lower values: drag 387 W at 10°, push 3 W.
- Head C: pushing from 6° on, 0 W; dragging at 10°, 508 W; a level head, 50 W.

![Largest fiber-end load by scan direction at a 10° tilt, and on a flat polished Cu plate by head tilt, for Heads A, B and C](out/fig_direction_tilt.png)

*Left: the largest fiber-end load over the beads at a 10° tilt, by scan direction; in the push sector (gray) every
head stays near 0 W. Right: a flat polished Cu plate by head tilt. 3° and 6° are not safe tilts (`plot_summary.py`).*

**Sensitivity** (`run_sensitivity.py`, [`out/sensitivity.md`](out/sensitivity.md); Head B, the low bead on a plate).
Pushing at 10°, and a polished plate at 10°, stay at 0 W with the nozzle's reflectance at 0.80-0.97, the pool's at
0.85, the bore at 6-9 mm at the tip and the stand-off at 12-18 mm. The 6° plate's relay up the bore moves most:
281 W with a 6 mm bore, 795 W at a 12 mm stand-off. Dragging at 10° stays at 369-503 W.

**Smooth pool caps** (Head B). A dome or a dish of the right radius, centered near the beam, images the focus back
onto itself.

- **Ideal lenses**, the scan's worst cap at each tilt: core 838 W at 0° (Rc 19 mm, centered), 636 W at 3°, 18 W
  at 6°, 1 W at 10°.
- **Real lenses** blur that into the cladding. Rerun through them, the worst caps give:

  | Tilt | Core | Cladding | Fiber end |
  |---:|---:|---:|---:|
  | 0° | 114 W | 740 W | 861 W |
  | 6° | 15 W | 553 W | 852 W |

- At 10° and 15°, the worst caps put no light in the core. But a shallow concave dish (radius 15 mm, 4 mm wide,
  0.13 mm deep) 1 mm off the beam still relays 691 W onto the holder at 10°, and a dish 1.5 mm off gives 507 W at 15°.
- **Head C**, from its own scan over the same caps (`out/pool_scan_headC.json`). With ideal lenses the worst core is
  837 W at 0°, 637 W at 3°, 18 W at 6°, 1 W at 10° and 0.2 W at 15°. Rerun through its real lenses
  (`out/design_headC.md`, W):

  | Tilt | Worst cap for the core (ideal-lens scan) | Core | Cladding | Fiber end | Tap (the photodiode's view, without the 7.9 W floor) |
  |---:|---|---:|---:|---:|---:|
  | 0° | radius 19 mm, 2.5 mm wide, centered | 119 | 736 | 863 | 872 |
  | 3° | dish, radius 19 mm, 4 mm wide, 1 mm off | 81 | 723 | 845 | 854 |
  | 6° | radius 15 mm, 4 mm wide, 1.5 mm off | 15 | 599 | 741 | 749 |
  | 10° | dish, radius 10 mm, 4 mm wide, 1.5 mm off | 0 | 32 | 638 | 644 |
  | 15° | radius 5 mm, 4 mm wide, 1 mm off | 0.5 | 32 | 141 | 143 |

  Through the real lenses, other caps load the core a little more at 3° (112 W: a dome of radius 19 mm, 4 mm wide,
  1 mm off, with the focus below the plate) and at 10° (1.7 W) (`out/pool_scan_headC.json`, `worst_rerun`).

  The 10° cap's 638 W on the fiber end (605 W of it on the holder) is the worst fiber-end load at 10°, and the
  photodiode sees it. The dish that relays 691 W onto Head B's holder at 10° sends 850 W into Head C's nozzle-holder
  bore instead, where the photodiode
  can't see it. It is also the worst in Head C's own scan for that bore, and at 15° a dish 1.5 mm off puts 696 W
  there (§3).
- These are the cases the trip is for (§5): no realistic bead in the push sector comes near them. They need a pool
  that holds a smooth, steep curvature under the beam (`out/pool_scan.json`; `out/design.md` for the real-lens
  reruns).

**Powder on the plate** (Head B, Cu powder on polished Cu; fiber end, W, mean of 3 beds):

| Cover | 0° | 3° | 6° | 10° | 15° |
|---|---:|---:|---:|---:|---:|
| sprinkle (30 % covered) | 638 | 88 | 435 | 10 | 11 |
| monolayer (60 %) | 363 | 63 | 229 | 23 | 24 |
| 2 layers (86 %) | 132 | 41 | 66 | 31 | 30 |

Powder cuts a level head's return in proportion to how much plate it covers. Tilted, it adds a little diffuse return
(10-31 W at 10°). NAB and CuNi 90/10 powders return 2-18 % less than Cu (the most over two layers, where little comes back). Head C gives the same at 0° (644, 355 and
114 W), and 3-10 W from 6° on (`out/summary.md`). The trace is geometric, so it leaves out powder's coherent
backscatter peak, a wave effect of up to 2× on the multiply scattered light within a few mrad of the reversed beam
(`powder.py`). Doubling the core figure covers it: at most 3.6 W for 2 layers with a level head (3.7 W on Head C), and under
0.1 W at 10°.

**A rippled pool** (`run_ripple.py`, [`out/ripple.md`](out/ripple.md), [`out/ripple_headC.md`](out/ripple_headC.md)).
The LPBF study found that a rippled pool can return more than a smooth one (its §10.4). A DED pool oscillates, and
the bead behind it freezes the ripples (chevrons). No measurement of a copper DED pool's surface slopes at this scale
was found, so the ripple is a facet model: each ray meets a facet tilted at random, with an RMS slope σ on the pool
and the bead behind it. σ is an *estimate*, bracketed: 0.05 rad (gentle: 4 µm over 0.5 mm), 0.1 rad and 0.2 rad
(strong: 10 µm over 0.3 mm). The ripples are far longer than the 1.08 µm wavelength, so tilted facets are the right
optics. The facet model gives the mean over ripple patterns; §10 says what it leaves out.

The same beads as above (3 shapes × 3 settings × 12 directions × 5 tilts, focus 19 mm above the work), fiber end in
W at 1 kW, the largest in each sector:

| Head | Tilt, sector | Smooth | σ 0.05 | σ 0.1 | σ 0.2 |
|---|---|---:|---:|---:|---:|
| B | 10°, push | 0.6 | 4.4 | 11.5 | 35 |
| B | 15°, push | 0.0 | 0.1 | 2.6 | 17 |
| B | 0°, level | 43 | 91 | 135 | 116 |
| B | 10°, across | 204 | 174 | 171 | 117 |
| B | 10°, drag | 451 | 379 | 331 | 163 |
| C | 10°, push | 0.0 | 0.1 | 1.4 | 9.5 |
| C | 15°, push | 0.1 | 0.1 | 0.2 | 3.9 |

- **Pushing, the ripple adds a little and the core stays under 0.03 W.** It tilts some facets back toward the beam,
  which the smooth pool's slope had turned away. At σ 0.2, the photodiode reads 44 W on Head B, floor included,
  under half the 10 % trip (§5); averaged over frozen ripple patterns instead (below), 53 W.
- **Dragging or moving across, ripple mostly lowers the return** (on Head B at 10°, dragging, from 451 W to 163 W),
  because it spreads the smooth front's mirror over a wider cone. Not everywhere: on Head C, dragging at 6° rises
  from 154 W to 211 W at σ 0.05, and on Head B, moving across at 3°, from 86 W to 175 W. Those directions aren't
  used anyway.

The worst smooth caps from the pool-cap scan, rippled, through the real lenses (fiber end, with the core in brackets,
W):

| Head | Cap | Tilt | Smooth | σ 0.05 | σ 0.1 | σ 0.2 |
|---|---|---:|---:|---:|---:|---:|
| B | cat's eye: dome Rc 19 mm, centered | 0° | 861 [117] | 543 [1.1] | 450 [0.3] | 198 [0.1] |
| B | dish Rc −15 mm, 1 mm off | 10° | 691 [0] | 372 [0] | 253 [0] | 141 [0] |
| C | cat's eye: dome Rc 19 mm, centered | 0° | 863 [120] | 560 [2.2] | 211 [0.8] | 61 [0.2] |
| C | dish Rc −10 mm, 1.5 mm off | 10° | 636 [0] | 383 [0.4] | 167 [0.1] | 52 [0.1] |

- **Ripple blurs the cat's eye.** The worst cap's 117 W into the core (114 W in the 200,000-ray rerun above) falls
  to 1.1 W at σ 0.05. The core's image
  at the focus is 100 µm across (the 50 µm core magnified 2×), 19 mm from the dome, so a facet tilted by more than
  about 1 mrad sends its ray past it, and σ 0.05 is 50 mrad. What the ripple takes from the core it spreads over the
  cladding, the holder and the head's walls.
- **The hazards stay hazards, and the photodiode still sees them.** Of the 45 rippled caps, 32 on Head B and 10 on
  Head C still exceed a limit, and every one of them reads above the trip (§5).
- **The blind spot on Head C survives the ripple.** The dishes that put 850 W (10°) and 696 W (15°) into the nozzle
  holder's bore, which the photodiode can't see, still leave 546/352/194 W (10°) and 453/303/171 W (15°) on the
  head's walls at σ 0.05/0.1/0.2, nearly all of it in that bore, with the photodiode under its trip (§3). On Head B,
  no rippled cap leaves over 100 W on the walls without tripping.

**Frozen patterns and a sloshing pool** (`run_ripple_frozen.py`, [`out/ripple_frozen.md`](out/ripple_frozen.md),
[`out/ripple_frozen_headC.md`](out/ripple_frozen_headC.md)). The facet model gives the mean over ripple patterns,
but the photodiode sees one pattern at a time. The LPBF study checked that spread the same way (its §10.4): short
waves pattern by pattern, long waves as tilts of the whole pool. The cases are the 27 push beads at 10° (3 shapes ×
3 settings × 3 directions in the push sector), Cu, at RMS slopes of 0.05, 0.1 and 0.2 rad (*estimates*). A second run
repeats them at 15° (`--tilt=15`: [`out/ripple_frozen_t15.md`](out/ripple_frozen_t15.md),
[`out/ripple_frozen_t15_headC.md`](out/ripple_frozen_t15_headC.md)).

- **Short waves** (frozen random surfaces with a 0.25 mm correlation length, 12 patterns a case): one pattern can
  focus more than the mean. At σ 0.2 on Head B, the worst case averages 44 W on the fiber end over its patterns
  (35 W in the facet model), and its largest pattern gives 103 W. The photodiode reads 53 W on average over those
  patterns, floor included, and up to 114 W, so 1 run of 324 passes 10 % unfiltered. On Head C it reads at most
  38 W, and at 15° at most 51 W on Head B and 22 W on Head C. No pattern at 15° passes 10 %.
- **Long waves** (the pool sloshing). The waves are as long as the pool, so it tilts as a whole; the solid bead
  behind it doesn't. The return was mapped over every whole-pool tilt out to 0.5 rad (317 a case), then weighted by
  a Gaussian tilt of each RMS slope. On Head B, a tilt of 0.20 rad (11°) leaning back toward the beam undoes the
  head's tilt and reaches 10 % (0.27 rad on Head C). At 15° it takes 0.30 rad (17°) on Head B and 0.35 rad (20°) on
  Head C. Tilts past the map's 0.5 rad count as over every level, which is 0.19 % of the time at 0.2 rad RMS and
  none at 0.1 rad; that share is included below.

  | Head, tilt | RMS whole-pool tilt | Worst case: time over 10 % | its mean reading | Most time over 50 %, any case |
  |---|---:|---:|---:|---:|
  | B, 10° | 0.05 rad | 0 | 8 W | 0 |
  | B, 10° | 0.1 rad | 0.56 % | 9 W | 0.03 % |
  | B, 10° | 0.2 rad | 9.1 % | 25 W | 1.0 % |
  | C, 10° | 0.1 rad | 0.01 % | 8 W | 0 |
  | C, 10° | 0.2 rad | 1.9 % | 11 W | 0.36 % |
  | B, 15° | 0.1 rad | under 0.01 % | 8 W | 0 |
  | B, 15° | 0.2 rad | 2.2 % | 13 W | 0.48 % |
  | C, 15° | 0.1 rad | 0 | 8 W | 0 |
  | C, 15° | 0.2 rad | 0.73 % | 9 W | 0.24 % |

- **So an unfiltered 10 % trip would stop builds** if the pool sloshes by 0.1 rad RMS or more: 0.6 % of the time
  over it at 0.1 rad and 9 % at 0.2 rad, in bursts of a few milliseconds at the slosh's 20-85 Hz
  (*estimate*, §5), while the mean stays far below. That is why the 10 % level is filtered; §5 runs the slosh through
  the filters in time. At 15° the same slosh
  spends at most 2.2 % of the time over 10 % (0.73 % on Head C), so 15° is the quieter tilt for the trip.
- **No measurement of a copper DED pool's slosh was found.** 0.05 rad is about ±60 µm across a 2.5 mm pool, and
  at that nothing crosses either level.

## 3. Heat in the window, nozzle and head, and where the rest goes

From `run_design.py` ([`out/design.md`](out/design.md)), which reruns the cases that size things with 200,000 rays.

- **Window.** It is modeled as an edge-cooled fused silica disk (k 1.38 W/m·K), with Gaussian heating at the beam's
  size there. Conduction only, so the values are an upper bound:
  ΔT = P/(4πkt) · (ln(2b²/w²) + 0.577).
  - The forward beam alone heats Head B's 2 mm window 15 K center to edge when clean (0.01 % a pass, *estimate*),
    and about 440 K when fumed (0.3 %, *estimate*). Head C's 7 mm window, where the beam is wider: 3 K and 93 K.
  - The return adds to that in proportion to the light coming back through the window. That ranges from nothing
    (pushing at 10°) to 0.8× the forward heating (a level head on polished Cu) and 1.1× (the worst cap).
  - So the window's state matters far more than the return. A fumed or dirty window heats that much on the
    forward beam alone, so it needs replacing before it fumes that far. The return can double its load in a bad case.
- **Nozzle.** It absorbs at most 107 W on Head B (a bead, dragging at 10°; a flat polished plate at 6-10° gives
  95 W), which raises its 1.5 L/min cooling water ([`../../design/cooling.md`](../../design/cooling.md)) by 1.0 K.
  Pushing at 10°, it absorbs at most 17 W (26 W at the strongest ripple). On Head C it takes up to 144 W (a level
  head over a bead), 1.4 K on its water.
- **Head walls (Head B).** The worst are smooth caps at 0-6°, 790-870 W, and a polished plate at 3°, 789 W (726 W
  of it on the tube between the focus lens and the window). Dragging at 6-10° puts 280-310 W there. Pushing at 10°,
  no bead puts more than 9 W on a wall (17 W at the strongest ripple).
- **Head C's drawer.** Head C is the CAD child's head: a 34 mm bore in the nozzle holder runs 85 mm up to the
  window. In Head C's own pool-cap scan, the worst dish for that bore at 10° (radius 15 mm, 4 mm wide, 1 mm off the
  beam) sends 850 W into it, and 0.1 W reaches the window, so the photodiode can't see it.
  - At 15°, a dish 1.5 mm off sends 696 W there. A flat polished plate at 6°, not a working tilt, sends 822 W.
  - Beads laid the wrong way (dragging, across the track, or with a level head) leave up to 685 W in that bore with
    the photodiode under its trip: 377 W dragging and 303 W across at 10° (`out/bead_headC.json`, 110 cases over
    100 W, none of them pushing). Those directions and the level head aren't used.
  - A thermostat on the nozzle holder catches it in tens of seconds (*estimate*: 850 W into a few hundred grams of
    metal heats it about 3 K/s). Another option is a 6-8 K rise on the nozzle's 1.5 L/min water outlet.
  - The dish has to hold a smooth 15 mm radius 1 mm off the beam; no realistic bead does that. Rippled, the same
    dishes still leave 170-550 W in the bore with the photodiode under its trip (§2). At that load the same
    thermostat takes under a minute (*estimate*). Of R07's two thermostats, put one on the QBH receiver and one on
    the nozzle holder.
  - `out/monitor_headC.md` lists the design cases and rippled caps that leave over 100 W on the head's walls with
    the photodiode under its trip; the bead cases above are in `out/bead_headC.json`. On Head B, those come only
    from caps at 0-6° (790-870 W onto the tube below the focus lens), and from no bead; the design doesn't deposit
    at those tilts.
- **Where the rest goes.** Pushing at 10-15°, 850-900 W leaves the nozzle region into the chamber in every bead
  case; the other directions keep more of it in the head (dragging lets as little as 43 W out). Pushing, it leaves
  toward the travel direction, at an angle set by the bead: from the low bead on a plate, 869 W at 23-37° from
  vertical (p1-p99, Head C); from a tall bead, mostly within 30° of the horizontal; and off a tall bead on a thin
  wall, up to 500 W goes down past the wall's flank (below).

`cad_clearance.py` follows that light into the parts the coaxial-head CAD child draws around Head C
([`out/cad_clearance_headC.md`](out/cad_clearance_headC.md); its parts simplified to solids of revolution,
*estimate*). Polar is degrees from vertical. Azimuth is degrees from the way the beam points: 0 is the push
direction, which with the CAD's positive tilt is world −X.

| Case (Head C) | Tilt | Escaping | Seal plate | Clear | Clear: polar, p1 / p50 / p99 | Clear: azimuth, p1 / p99 | On the plate: radius, p1 / p50 / p99 (mm) | On the plate: azimuth, p1 / p99 |
|---|---:|---:|---:|---:|---|---|---|---|
| depositing, pushing | 10° | 869 | 542 | 327 | 29 / 30 / 41 | −61 / 63 | 117 / 148 / 155 | −38 / 38 |
| depositing, pushing | 15° | 880 | 111 | 768 | 30 / 34 / 39 | −44 / 44 | 88 / 134 / 155 | −43 / 43 |
| depositing, head leaning across the track | 10° | 700 | 203 | 497 | 28 / 33 / 39 | 1 / 52 | 123 / 143 / 155 | 11 / 51 |
| depositing, dragging | 10° | 83 | 43 | 40 | 28 / 31 / 48 | −82 / 82 | 107 / 126 / 155 | −52 / 52 |
| depositing with a level head | 0° | 588 | 8 | 580 | 37 / 48 / 54 | −74 / 74 | 133 / 142 / 154 | −90 / 87 |
| start pad, grit-blasted 316 | 10° | 254 | 22 | 232 | 30 / 48 / 84 | −171 / 171 | 105 / 139 / 155 | −71 / 71 |
| bare polished Cu plate, no pad | 10° | 811 | 3 | 808 | 28 / 30 / 33 | −5 / 5 | 152 / 155 / 155 | −8 / 8 |

Escaping, seal plate and clear are in W. Before any CAD part, all the escaping light from that bead pushing at 10°
lies 23-37° from vertical and within ±50° of the push direction (p1-p99); at 15°, 18-38° and ±44°.

**Every push bead.** The rows above use one bead, the low one on a plate, pushing straight. A second pass traces all
27 push beads (3 settings × 3 shapes × 3 directions within ±45° of the push) at 10° and 15°, with 20,000 rays each:

| Tilt | Escaping light, polar p1 / p50 / p99 | azimuth p1 / p50 / p99 | Over 60° from vertical: pooled / most from one bead | Peak 300 mm away, one bead | Most on the seal plate, one bead | where on the plate: radius, azimuth (p1-p99) |
|---:|---|---|---|---:|---:|---|
| 10° | 24 / 47 / 88° | −88 / 4 / 105° | 29 % / 694 W | 91 W/cm² | 703 W | 118-155 mm, −50 to 56° |
| 15° | 18 / 50 / 89° | −86 / 4 / 101° | 27 % / 653 W | 88 W/cm² | 180 W | 86-155 mm, −62 to 66° |

- **The bead's shape sets the direction.** At 10°, the low bead (2.5 × 0.3 mm) sends its light up at 24-55° from
  vertical, into the seal plate: 700 W when its scan direction is 30° off the push. The tall bead (1.8 × 0.8 mm),
  which a thin wall needs, sends 82 % of it beyond 60° from vertical, under the plate's rim and out toward the
  chamber's walls at the work's height. The peak irradiance, 91 W/cm² 300 mm away, is a low bead's (beside a pad,
  aimed up into the plate); the tall beads' light near the horizontal peaks at 10-12 W/cm².
- **Some of it goes down, and isn't followed.** Light that leaves below the horizontal is counted but not traced
  further: 7.8 % of the escaping light pooled over the push beads at 10° (10.8 % at 15°), almost all of it from
  tall beads on a thin wall, up to 500 W from one (600 W at 15°). It goes down past the wall's flank toward the
  build plate, and what reflects from there can go anywhere in the chamber below the seal plate.
- 59 % of the escaping light, pooled over the beads, falls outside the keep-out cone that this README first gave
  the CAD child (15-45° from vertical, ±60°). §7 now gives a keep-out zone that covers it: 0.7 % of the upward
  light falls outside it at 10° (34 W at most from one bead), and none at 15°.
- The head body, the boot and its collar still take nothing from any push bead.

The silicone boot, its collar and the head's own body take nothing of the light going up in any case, because the
plate and the head's lower modules shadow them. The bellows sits above the plate and is shielded by it. The light that misses the plate
goes on to the chamber's walls and roof at up to 217 W/cm² (300 mm from the pool, bare polished plate), so anything
it can reach must be metal.

## 4. What the lasers tolerate

From [`sources/laser-makers.md`](sources/laser-makers.md) (the makers' own data sheets and manuals, read
2026-12-17):

- **No maker publishes a returned-power limit** for any 1 kW, 50 µm laser CuDED-1 could buy: not Raycus, MAX, IPG, JPT
  or nLIGHT. There is no limit for the core, the cladding or the total, whether in watts, percent or time. The
  aluminum LPBF's study found the same for IPG, SPI/TRUMPF and Raycus.
- **What the 1 kW candidates have:**
  - nLIGHT fits hardware back-reflection protection as standard, including on its 50 µm CFL-1000-MM, and says it
    handles "even the most reflective metals".
  - IPG's YLR has an internal sensor that stops emission at an unstated "preinstalled maximal applicable level".
  - Raycus's and MAX's 1 kW manuals describe no return sensor at all. Their anti-reflection claims are on other
    models: Raycus's 14 µm RFL-C1000AM, and MAX's 2-4 kW Elite and its welding/cladding series.
- **The nearest published numbers are for QBH cables.** A water-cooled QBH plug takes 0.5 kW of lost light
  continuously, 1 kW for 10 min and 2 kW for 10 s (Coherent); Lightel gives "< 500 W" water-cooled. An
  air-cooled plug takes only 10 W (Coherent's RQB; Lightel). CuDED-1's QBH must stay on its water branch, as
  `../../design/cooling.md` already has it, and an air-cooled plug must never be fitted.
- **Interfaces.** No laser offers a back-reflection trip at a known level, only a generic fault output:
  - Raycus DB25 pin 22;
  - MAX's dry contact on pins 14/1, which closes on fault on the G4.0 but opens on an older generation;
  - IPG pin 19 and status bit 3, "High Back Reflection".

  So the trip at a known level has to be CuDED-1's own (§5).
- **Fiber facts for the model:** Raycus gives a core NA of 0.2 for its 50 µm option; the model uses 0.22. No laser
  maker gives the cladding. A QBH maker's 50 µm fiber is 50/70/360 µm at NA 0.22/0.46, which Head B uses.
- **Response times in the literature** (patents; no thresholds): 0.1 µs to 20 ms for return monitors, and up to
  100 ms for fiber-fuse detection at 1 kW or more.

Two corrections for `../../design/architecture.md` §2 (not edited here, since it isn't this study's file):

- the JPT YDFLC-1000-L2-W it lists is a 14 µm laser, not 50 µm;
- JPT, MAX and Raycus do claim reflection protection, on other models.

**Limits used here** (design choices, *estimates*, since no maker gives one):

- 250 W continuous onto the fiber end: half the water-cooled QBH's 0.5 kW, which also has to take the laser's own
  cladding light;
- 10 W into the core: 1 % of the rated power.

## 5. The return monitor and its trip

`run_monitor.py` ([`out/monitor.md`](out/monitor.md)).

**Where.** In the head's camera port. Coaxial cladding heads carry a 45° dichroic plate in the collimated beam, which
sends the process's visible light sideways to a C-mount camera port and passes the 1,080 nm beam. Its small
reflectance at 1,080 nm sends a share of everything going *up* through the collimated space into the port. The
forward beam's share goes to the opposite side.

- So a photodiode in the port reads the return as it leaves the focus lens upward (the tracer's "tap"). It does not
  read the forward beam.
- It also sees the forward beam's own ghosts off the focus lens and window faces: 7.8 W at 1 kW (0.8 %), the floor
  every reading sits on.
- The CL100 that the CAD child draws has this port (its "CCD" side port), and Raytools-class heads have one too.

**How well it tracks.** Wherever the fiber-end load is over 20 W, the tap reads 1.02-1.56× that load (1,243 cases
on Head B, rippled pools and powder included). The tap also catches what lands on the head's upper walls.

**The trip.** A comparator trips when the photodiode's reading passes a fraction k of the laser's own output-power
signal: Raycus's analog power monitor, 0-8 V for 0-100 % ([R2](sources/laser-makers.md)). The ratio works at any
power, so it also covers the ramp (§6). Each level runs the power signal through the same filter as the reading
(below).

Head B, with smooth and rippled pools and powder (`out/monitor.md`):

| Trip at (% of output) | Hazards missed (of 247) | Nuisance trips: pushing at 10° (of 135) | Level head (of 45) | Start pad (of 10) |
|---:|---:|---:|---:|---:|
| 3 | 0 | 5 | 26 | 3 |
| 5 | 0 | 0 | 15 | 0 |
| 10 | 0 | 0 | 6 | 0 |
| 15 | 0 | 0 | 0 | 0 |
| 20 | 0 | 0 | 0 | 0 |
| 25 | 0 | 0 | 0 | 0 |
| 30 | 22 | 0 | 0 | 0 |

- A hazard is any case over a limit: 250 W on the fiber end or 10 W in the core. They come from the beads, flat
  plates, caps (smooth and rippled) and powder. The smallest hazard reads 266 W at the tap. Whichever case sits
  nearest the limit, any fiber-end hazard reads at least 255 W, since the tap is never under 1.02× the fiber-end
  load (1,335 cases, design cases and rippled caps included).
- Normal work is rasters pushing at the mount's working tilts, 10° and 15°, smooth or rippled, plus the grit-blasted
  pad. It reads at most 44 W, floor included, from a rippled pool (σ 0.2) pushing at 10°; the pad reads 32 W. At 6°,
  not a working tilt, a rippled pool reads 68 W.
- **Set the trip at 10 %.** The gap's geometric middle is 10.9 %, rounded down. That puts the trip 2.25× above the
  highest normal reading and 2.66× below the smallest hazard (2.55× below the bound). `out/monitor.md` tabulates
  every case at 10 %. Averaged over the frozen ripple patterns of the worst case instead (§2), normal work reads
  53 W: the middle moves to 11.9 % and the margin above to 1.9×. Without the ripple, the pad sets the normal side
  (32 W) and the middle is 9.2 %, so the choice doesn't hinge on it.
- On Head C (the CAD child's head), the normal work reads at most 18 W (59 W with a level head), and the smallest
  hazard reads 279 W. So 10 % leaves margins of 5.7× and 2.8× (`out/monitor_headC.md`).
- A level head reads up to 146 W over a rippled pool (129 W smooth). Allowing level-head deposition would move the
  middle to 20 %, with a 1.35× margin, too thin for a calibration that is good to ±20 %. So the design deposits only
  tilted, pushing.
- **Detector-alive check:** while the laser emits, the reading must stay above 0.3 % of output, which is the ghost
  floor's 0.8 % less margin. A dead diode, a blocked port or an unplugged cable fails it.
  It compares the unfiltered reading, amplified ×10 (U6), with the unfiltered power signal. Without that gain, the
  floor at the 100 W probe reads about 3.4 mV against 1.3 mV for 0.3 %, too close for the comparators' few
  millivolts of offset (*estimate*). It waits about 1 ms after the laser comes on (*estimate*).

**Two levels.** A sloshing pool sends brief bursts over both levels that carry little energy (§2), so each level has
its own first-order filter, set from a simulated slosh (below). Both compare the same ratio and set the same latch:

| Level | Filter | What it guards | Trips |
|---|---|---|---|
| **Fast: 50 %** of output | RC, τ 10 ms (10.0 kΩ × 1.0 µF film on the trip board), and a matched RC on the power signal | the core. The only cases over 10 W into the core are smooth cat's eyes: 6 on Head B, the smallest reading 852 W (1.7× the level); 3 on Head C, from 756 W (1.5×) | 9.0 ms after a step to the smallest on Head B (11.0 ms on Head C), sooner for larger ones |
| **Slow: 10 %** of output | RC, τ 500 ms (49.9 kΩ × 10 µF film), and a matched RC on the power signal; both held while the laser is off and read through a buffer | the fiber end, whose limit is thermal: every case over a limit, and alone for those that read under 50 % (146 on Head B, 74 on Head C) | 0.24 s after a step to the smallest hazard on Head B (0.22 s on Head C), sooner for larger ones |

- The slow level sees the mean: at most 33 W from a sloshing pool pushing at 10° on Head B (`out/ripple_frozen.json`, `tap_mean_on_map`), and
  53 W from short waves (§2), floor included. The fast level sits 9× above the highest mean reading in normal work (28× on Head C),
  and 4.4× above the highest single short-wave pattern (114 W).
- Before the fast level trips, a cat's eye puts about 1 J into the core (0.98 J on Head B, 1.02 J on Head C;
  0.02 J with no filter, about 0.5 J through 5 ms). The relay backup alone, if the fast path failed, would let
  2.3-2.6 J through. Before the slow level trips, a hazard puts at most 60 J onto the fiber end and under
  0.1 J into the core. A water-cooled QBH plug is rated for 2 kW for 10 s, 20 kJ (§4).
- **The power signal is filtered too.** Each level runs the laser's power signal through an RC matched to the
  reading's, so both carry the same power history and their ratio stays the surface's through a ramp, the probe
  and every laser-off. With an unfiltered power signal, the reference would fall to zero within about 0.1 ms of
  every laser-off while the filtered reading lingered, and both levels would trip. The levels act only while the
  laser emits ("emission present": the unfiltered power signal over 5 % of full scale), and each is blanked for
  about 1 ms after emission starts (*estimate*), while its inputs are still near zero and the comparators' input
  offset of a few millivolts would decide it.
- **The slow level holds between tracks.** An analog switch (U5) disconnects its two RCs while the laser is off,
  and a buffer (U6) reads the held capacitors, so each track starts from the last track's filtered ratio. Without
  the hold, after any pause much longer than half a second, the filter would average only over the time since the
  laser came on, for the first half second of the track, and pass a slosh more easily. On reset and at power-up,
  U5's other two switches preset the capacitors (the reading's to zero, the power signal's to its full-power value),
  so a reset after a slow trip doesn't trip again at once and the first track is filtered like the rest. Leakage
  through the open switches drifts the held capacitors (up to about 10 mV a second, *estimate*, a few percent of
  the slow level), so the controller presets them again after a pause of more than a few seconds. The simulation below runs the laser continuously, which is what the
  hold reproduces. The fast level needs no hold: its window is about 10 ms.
- **The probe check.** A 20 ms probe shows the slow level only 4 % of a step (1 − e^(−20/500)), and with its RCs
  held from a 1 kW track, the 100 W probe moves its ratio about 0.4 %, so the slow level can't judge the probe. A
  separate comparator (U7) compares the unfiltered reading with 10 % of the unfiltered power signal, enabled by the
  controller only during the probe, gated on emission present and blanked like the levels, and sets the same latch
  (§6). It acts within tens of microseconds, so on a bad surface it stops the laser before the fast level can.

**The filters, from a simulated slosh** (`run_slosh_trip.py`, [`out/slosh_trip.md`](out/slosh_trip.md)). §2's maps
give the reading at every whole-pool tilt. Here the tilt moves in time, each axis a damped oscillator driven by
noise (damping ratio 0.2, *estimate*), and the reading runs through each filter. The slosh's frequency is the
pool's fundamental, f = (1/2π)·√((g·k + (γ/ρ)·k³)·tanh(kh)) with k = π/L, where surface tension dominates:
46-85 Hz for a 2.5 mm pool 0.2-1 mm deep, and 19-38 Hz for a 4 mm pool (γ 1.3 N/m, the melt-pool model's input in
[`../../sim/cluster/meltpool_lbf/make_case.py`](../../sim/cluster/meltpool_lbf/make_case.py), and ρ 7,900 kg/m³;
both *estimates*). So the runs cover 20, 25, 50 and 100 Hz. Trips per hour of deposition, the most of any of the 27
push beads, at an RMS whole-pool tilt of 0.2 rad (at 0.1 rad in brackets, where any), from the map alone:

| Head, tilt | Slosh | Fast level, no filter | 3 ms | 5 ms | 7 ms | 10 ms | Slow level, 50 ms | 200 ms | 500 ms |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| B, 10° | 100 Hz | 39,154 (656) | 0 | 0 | 0 | 0 | 15 | 0 | 0 |
| B, 10° | 50 Hz | 20,565 (374) | 0 | 0 | 0 | 0 | 864 | 0 | 0 |
| B, 10° | 25 Hz | 10,249 (148) | 26 | 2 | 0 | 0 | 4,828 (17) | 6 | 0 |
| B, 10° | 20 Hz | 8,433 (129) | 71 (5) | 0 | 0 | 0 | 6,358 (82) | 17 | 0 |
| C, 10° | 20-100 Hz | 1,393-6,319 (2-8) | 0 | 0 | 0 | 0 | 0-79 | 0 | 0 |
| B, 15° | 20-100 Hz | 2,687-12,959 (2-13) | 0-22 | 0-2 | 0 | 0 | 0-675 | 0 | 0 |
| C, 15° | 20-100 Hz | 320-1,428 | 0 | 0 | 0 | 0 | 0-3 | 0 | 0 |

A 0 means none in any of the 27 cases, each run for 600 s, and 3,600 s for the three worst of each row (one case
seen with none in 600 s is under 18 an hour at 95 % confidence, in 3,600 s under 3). At 0.05 rad (run at 100 Hz)
nothing trips.

- **The bursts are short.** The slosh sweeps the pool through the tilts that aim the return back up the beam in a
  fraction of its period: at 100 Hz a 1 ms filter already removes all but 11 an hour. A slower slosh stays over the
  levels longer, so the slowest, 20-25 Hz, sets both filters: 10 ms on the fast level and 500 ms on the slow one.
- **Other assumptions** (§3 of the output: the case with the most trips through 5 ms, Head B at 10° over a low bead
  on a plate, 270°, at 0.2 rad, an hour each). Damping ratios of 0.1 and 0.4 change little (0-1 an hour through
  5 ms). Read at its nearest map point instead of interpolated, the map lets more through: 25 an hour through 5 ms
  at 25 Hz and 122 at 20 Hz, against 0 and 3 through 10 ms. 500 ms trips none in any of these runs. So 10 ms, not
  the first choice of 5 ms.
- **Which reading is right.** Read at the nearest point, with tilts past the map counted as over, the simulated
  slosh spends the map's own share of time over 50 % (1.01 % against 1.00 %), and its share past the map matches
  the Gaussian tail (0.197 % against 0.193 %). Interpolated, it spends 0.44 % over 50 %, which suggests the peaks
  over 50 % are narrower than the map's 0.05 rad spacing (inferred; a finer map would settle it). That checks the
  tilt's distribution, not how long the bursts last, so the true rate likely lies between the two readings.
- **Tilts past 29°.** The map stops at 0.5 rad. Counting every tilt past it as a full return, as §2 does, leaves up
  to 1,100 trips an hour on the fast level through 5 ms at 20-25 Hz and 490 through 10 ms (none at 100 Hz), and up
  to 2 through 500 ms. A 29°
  tilt across a 2.5 mm pool is a 1.4 mm rise from one side to the other, 1.4-7× the pool's depth of 0.2-1 mm
  (*estimate*), so the map alone is the design case. The scope at commissioning checks it (step 5 below).

**The chain** (every value an *estimate* until commissioning):

- splitter leak 0.5 % at 1,080 nm (0.1-2 % expected);
- longpass FELH1000, 90 %, which blocks the process's visible light;
- a 600-grit diffuser that fills the port's 25 mm (1 inch) tube, so 1.6 × 10⁻³ reaches a 1 mm detector;
- InGaAs at 0.6 A/W (Hamamatsu G12180-010A, read by the CAD child);
- a 1 kΩ transimpedance.

That gives 4.3 V for a full 1 kW return, 0.43 V at the 10 % level, 2.2 V at the 50 % level and 34 mV for the floor.
Add the ND filter (R03) only if the splitter leaks more than about 1 %, where the 50 % level would reach the
amplifier's 5 V rail.

**Calibration at commissioning:**

1. Fire the 100 W probe at a polished copper plate with the head level, with the probe window held low so the probe
   check stays off. The model says the tap is then 93 % of the output, 93 W (floor included), so the fast level
   trips at the end of its 1 ms blanking (its two RCs start together from zero, so it sees the ratio at once).
   Record the photodiode's step on a scope from the board's BNC output. Fire it again with the probe window on: the
   probe check should stop it within about 0.2 ms. The slow level can't see a 20 ms probe; step 3 checks it.
2. Set the gain so that this step is 1.86× the fast level and 9.3× the slow one.
3. Check that the reading on the grit-blasted pad, pushing at 10°, is under a third of the slow level. Check the
   filters' delays with steps from a signal generator into the reading's input, with a fixed voltage in place of
   the laser's power signal (which also asserts emission present), each step starting from the floor's 34 mV, not
   zero, so the detector-alive check stays satisfied: 7.7 ms for a step to 1.86× the fast level, and 0.24 s for a
   step to 2.6× the slow one.
4. Repeat step 1 with the head at 3°, 6° and 10°, and compare the readings with §11's table: the model's tilt
   dependence, checked on the real head.
5. On the first beads, record the reading on the scope: the slosh's frequency and the length of its bursts over each
   level. If the pool sloshes at 50 Hz or faster, 5 ms and 200 ms trip at most once an hour in the model, read
   either way, so the filters can be shortened; if slower than 20 Hz, or by more than 0.2 rad RMS, they need
   rechecking with `run_slosh_trip.py`.

**Timing:**

| Path | Steps (each an *estimate*) | Total | Worst case before emission stops |
|---|---|---|---|
| Fast | the 10 ms filter reaching 50 % (8.8 ms after a step to the smallest cat's eye on Head B, 10.8 ms on Head C), then photodiode and amplifier (35 µs), comparator and latch (10 µs), laser off after MOD/EN go low (about 100 µs) | 9.0 ms (11.0 ms on Head C) | 8-10 J onto the fiber end, 1.0-1.3 J into the core (the largest loads of any case for that long) |
| Slow level | the 500 ms filter reaching 10 % (0.24 s after a step to the smallest hazard on Head B, 0.22 s on Head C), then the fast path | 0.24 s | 60 J onto the fiber end, under 0.1 J into the core |
| Backup | the trip board's relay contact opens safety relay 1 (10 ms), then the laser's interlock (1 ms) | 11 ms after either level trips: 19.9 ms after a step to the smallest cat's eye on Head B (21.9 ms on Head C) | 18-20 J onto the fiber end, 2.3-2.6 J into the core |

- The laser-off time is an *estimate*: Raycus modulates to 5 kHz (R2); IPG's YLR-1000-K switches in 30 µs typical
  and 50 µs max (I2). The 35 µs, 10 µs, 10 ms and 1 ms are *estimates* too (`run_monitor.py`).
- Against a QBH plug's 2 kW for 10 s, even the backup path is a large margin. No maker states what the core
  tolerates.

**Wiring** (Raycus RFL-C1000 global version, DB25 [R2]; check the pin numbers in the unit's own guide before
wiring):

- the reference comes from the analog power monitor, pin 13, buffered, then through each level's matched RC;
- the controller's probe window (a digital output, high for the 20 ms probe) enables the probe check;
- the controller's preset line (a digital output) presets the slow level's capacitors after a pause of more than a
  few seconds;
- either level sets the latch, whose output pulls the modulation and laser-enable inputs low;
- the relay contact sits in series with safety relay 1 (`../../design/bom.csv`, the G9SE-201), which opens the
  laser's two-channel interlock;
- the trip latches until a person resets it;
- the laser's own fault output (pin 22) and the two thermostats (QBH receiver, nozzle holder) go into the same
  safety chain.

## 6. The power ramp and the start pad

The start is when the head sees bare metal: no pool yet, so the full mirror return. `run_coldstart.py`
([`out/coldstart.md`](out/coldstart.md)) gives the time to the first pool for a stationary 1.5 mm spot:

- the model is a Gaussian source on a semi-infinite plate, with the melt-pool model's temperature-dependent
  conductivity through the Kirchhoff transform (Lax 1977);
- each start surface's absorptance comes from the melt-pool model;
- powder-first surfaces use the share the traced powder bed keeps.

| Start surface | Plate | Absorptance | Pool after: step to 1 kW | 50 ms ramp | 1 s ramp | Fiber end, level | at 10° |
|---|---|---:|---:|---:|---:|---:|---:|
| Cu, any finish | cold or 400 °C | 0.03-0.10 | never | never | never | 52-916 | 0-46 |
| NAB or CuNi 90/10, oxidized or grit-blasted | 400 °C | 0.15 | 26-32 ms | 57-61 ms | 0.86-0.89 s | 48-800 | 0-44 |
| NAB or CuNi 90/10, any finish | cold | 0.05-0.15 | never | never | never | | |
| 316 polished | cold | 0.37 | 1 ms | 20 ms | 0.23 s | 593 | 0 |
| **316 grit-blasted** | cold | 0.65 | **< 1 ms** | **13 ms** | 0.14 s | **20** | **18** |
| Cu powder first (2 layers) on polished Cu | cold | 0.19 | never | never | never | 132 | 31 |
| NAB powder first (2 layers) | cold | 0.29 | 5 ms | 41 ms | 0.65 s | 126 | 27 |
| CuNi 90/10 powder first (2 layers) | cold | 0.33 | 4 ms | 36 ms | 0.56 s | 124 | 26 |

- **Start pad: grit-blasted 316 stainless.**
  - It is the only start surface that melts at once and returns little at any tilt.
  - Grit-blasted copper never melts. Polished steel melts, but returns 593 W to a level head.
  - Powder first doesn't make copper melt, but works for NAB and CuNi 90/10 when a pad can't be used.
  - **"Never" is close for cold NAB and CuNi 90/10.** Their steady rise under the spot reaches 88 % and 93 % of
    what melting needs, so an absorptance of 0.17 and 0.16 instead of 0.15 would melt them cold. Copper is far from
    it: 14 %, and it would need 0.73. The pad doesn't depend on which way that goes.
  - Whether a pool started on the pad survives onto a cold copper plate is the melt-pool model's question
    (`../../sim/meltpool/`).
- **Ramp:**
  1. Fire a **probe at 10 % (100 W, the bottom of the Raycus's 10-100 % range, R2) for 20 ms**. It runs the
     detector-alive check, and the probe check (U7, §5) stops a surface that would trip at full power before the
     ramp starts: the trip is a ratio.
  2. Then **ramp to full power in 50 ms**.

  The model ramps from zero to full power in 50 ms, without the probe, and the pool on the pad forms 13 ms in. The
  probe alone would take 0.86 s to melt the pad, so it doesn't in its 20 ms, and its 2 J leave the pad a little
  warm; with the ramp starting from the probe's 10 %, the pool forms sooner than 13 ms. If the fast path ever
  failed, the ramp would keep the power low while the relay backup acts: it opens 11 ms after a level trips, about
  20 ms after the return steps up, when a ramp that started at the same moment is at about 45-50 % power.
- **No dwell.** Start the traverse with the probe, and have the controller refuse a dwell with the laser on. A pool
  parked under the beam is free to take the smooth, centered cap shapes of §2, the cat's eye; the LPBF study found its
  parked keyhole returned 150 W, and its controller now refuses slow marks. At the 3-20 mm/s that the melt-pool model
  covers (`../../sim/meltpool/`), the spot moves 0.04-0.26 mm in the 13 ms the pad takes to melt, so moving doesn't
  delay the start.

## 7. Numbers for the coaxial-head CAD (PR 531)

For `custom-ded/cad/coaxial_head.py` on PR 531's branch (read at 96bf6a80). The CAD itself is the CAD child's job.

| What | Number | Why |
|---|---|---|
| Working tilt | **10°** | 0-1 W onto the fiber end from every smooth push bead (35 W at the strongest ripple, 31 W over two layers of powder); 3-6° is the worst range on a flat plate (§2) |
| Mount range | **0-15°**, index holes at **0, 10 and 15°**; no deposition at 3-6° | 0° for alignment and the calibration shot (§5); 15° cuts the seal plate's load from 700 W to 180 W (below) and is the quieter tilt for the trip (§2) |
| Tilt pivot | the powder focus, 14 mm below the tip (as drawn) | the spot and stand-off don't move |
| Deposition direction | with the CAD's positive tilt (head top toward +X), **travel toward −X**, within ±45°; unidirectional rasters, laser off on the return stroke | the beam must point along the travel (push) |
| Photodiode | **the splitter's side port, 368 mm above the tip, −x face, as drawn.** From the port: ND (only if needed), FELH1000 longpass, DG10-600 diffuser, then the G12180-010A on the axis behind the diffuser | the port sees only the up-going return and the 0.8 % ghost floor (§5) |
| Seal plate's underside | **Takes up to about 700 W pushing at 10°** (a low, wide bead, its scan 30° off the push; 540 W pushing straight), in a band **118-155 mm from the plate's center, within about ±55° of the push direction (−X)**. At 15°, at most 180 W (86-155 mm, ±65°). Make that band a dump: metal, heat-sunk or water-cooled, with a dark, rough finish (black anodize or a ceramic coat), not a mirror. Or work at 15° | `cad_clearance.py`, every push bead (§3) |
| Keep-out zone | From the pool: **15-90° from vertical, within ±110° of −X**, that is, the half-space ahead of the pool from 15° off vertical down to the horizontal, below the seal plate and out to the chamber wall. Over all 27 push beads at 10-15°, the escaping light spans 18-89° and −88° to +105° (p1-p99). Low beads send it up into the plate, at up to 91 W/cm² 300 mm away; tall beads send most of it within 30° of the horizontal, up to 690 W at about 10-12 W/cm². A bare polished plate sends 811 W in a pencil at 28-33° and ±5°: 217 W/cm² 300 mm away. On top of a thin wall, a tall bead also sends up to 500 W (600 W at 15°) below the horizontal, down past the wall's flank toward the build plate; that light isn't traced further, so on the push side the zone runs down to the build plate. Anything in the zone must be metal, and the chamber wall it reaches, above, at and below the work's height on the push side, needs a dump. (The 15-45°, ±60° cone this README first gave covered only the low bead; the zone holds all but 0.7 % of the light going up) | `cad_clearance.py`, every push bead (§3) |
| Thermostats | one on the QBH receiver, one on the **nozzle holder** (its bore can take 850 W at 10° and 700 W at 15° from a smooth dish, and up to 685 W from beads laid the wrong way, that the photodiode can't see, §3) | R07, Sensata 67L060 (TO-220, one M3 screw) |
| Polymer | the boot and bellows get nothing in any case traced; keep hoses (powder, water, gas) and cables out of the keep-out zone, and route the −X side's hoses up along the head body rather than outward. A viewing window on the push side at the work's height needs to be rated for about 12 W/cm² 300 mm from the pool, and more if it is closer | |

## 8. BOM rows

New subsystem **Return monitor** in [`../../design/bom.py`](../../design/bom.py) (lines R01-R08 of `bom.csv`;
architecture.md §11's table is regenerated from it):

| Line | Item | Expected | Status |
|---|---|---:|---|
| R01 | InGaAs photodiode, 1 mm, TO-18 (Hamamatsu G12180-010A) | $93.22 (Newark's listing) | now |
| R02 | 1,000 nm longpass filter, 25 mm (Thorlabs FELH1000) | $169.26 (list) | now |
| R03 | ND filter OD 2, 25 mm (Thorlabs NE20B), only if the splitter leaks more than ~1 % | $43.55 (list) | now |
| R04 | 600-grit ground-glass diffuser, 25 mm (Thorlabs DG10-600) | $18.95 (list) | now |
| R05 | C-mount to SM1 adapter and SM1 tube (Thorlabs SM1A9 + SM1L10) | $39.37 (list) | now |
| R06 | Trip board, BYU-built: amplifier, two comparator levels against the laser's own output signal (50 % through 10 ms, 10 % through 500 ms, the signal filtered the same way), a probe check, latch, MOD/EN outputs, relay contact ([`trip_board.csv`](trip_board.csv)) | $164.37 ($110.37 of parts from Mouser's API, $54 *estimate* for the PCB and passives) | now |
| R07 | Two NC bimetal thermostats that open at 60 °C, TO-220 (Sensata 67L060), on the QBH receiver and the nozzle holder | $17.36 (Mouser's API, 2 × $8.68) | now |
| R08 | Monitor cube, for a head without a camera port | $0 in the total ($300-800, *estimate*) | later |

The subsystem comes to $546 expected, $445 low and about $2,000 high (`design/out/bom-totals.md`). The expected
figure is inside the $500-1,500 that architecture.md §12 set aside; the high end, every row at its dearest, is not.
It is CuDED-1's own BOM: FT-1's $35,000 hardware cap (the desktop LPBF, `desktop-lpbf/fast-track/budget-35k/` on
PR 294's branch) doesn't cover it, and nothing here is added to FT-1.

- Thorlabs prices were read through the lab Pi's tunnel on 2026-12-17 (the runner gets only a script stub).
- R01 is Newark's price as listed on findchips.com (read 2026-12-17, 10:50Z); Newark had no G12180-010A in stock,
  and Mouser doesn't carry it.
- R06 and R07 were read from Mouser's API on 2026-12-18 (01:44-01:52Z; U1, U5 and U7 at 05:28Z, U6 at 06:09Z). `trip_board.csv` gives
  each of the trip board's 21 lines: OPA2376 transimpedance amplifier, LM339 comparators (the fast and the slow
  trip levels, detector alive, emission present), a 74HC4066 that holds and presets the slow level's RCs, a quad
  OPA4376 that buffers them and amplifies the reading for the detector-alive check, an LM393 for the probe check, 74HC74 latch that powers up tripped, 74HCT08 gate on MOD, AQY212EH PhotoMOS in series with EN, G6K-2F relay in
  safety relay 1's two channels, trimmers for the ratios, a 24-to-5 V regulator, terminals, DB25 and BNC, a 3 m RG58
  cable, a lit reset button and a Bud DMB-4772 DIN-rail box.
- Digi-Key could not be read: on 2026-12-17 its pages showed a bot check through the tunnel and its API had used up
  its day's calls; on 2026-12-18 the API rejected its client ID (401, "Invalid clientId").
- The tilt mount and the dump on the seal plate are the CAD child's; a chamber-wall dump is the enclosure's.

## 9. What carried over from the aluminum LPBF study (issue 451), and what is new

**The tracer.** The LPBF's `sim/beamline.py` (on PR 294's branch) traces that machine's galvo mirrors, f-theta lens
and window stack, and scores the core by overlap with the mode of a single-mode fiber (IPG's laser, M² 1.1). CuDED-1
has a collimator, a focus lens, a window and a nozzle, and a 50 µm multimode fiber, which takes any ray that lands
inside its core within its NA. So its code doesn't carry over, and `head.py` is a new tracer built the same way: a
3D Monte Carlo trace with Fresnel reflection at every face, every returning ray binned where it ends, the fiber end
split into core, cladding and holder, and the powder bed dropped particle by particle after Boley et al. 2015, as
in the LPBF's `powder.py`. `check.py` holds it to closed forms (§1).

**Its code where the physics is shared** (`cross_lpbf.py`, [`out/cross_lpbf.md`](out/cross_lpbf.md)). The LPBF's
own `sim/surfaces.py` and `sim/powder.py`, read at a pinned commit (169c14bc on its branch), were run on this
study's cases:

- **Fresnel:** its `fresnel_metal` and this study's `fresnel_R` agree to 8 × 10⁻¹⁶ over 29 indices and 179 angles.
- **Powder:** on the same nine CuDED-1 beds (sprinkle, monolayer and two layers, three seeds each), lit by the same
  beam with the same reflectance, the two tracers agree on the reflected total to 0.003 and on the share sent back
  within 50-200 mrad of the reversed beam to 0.005.
- **On the LPBF's own deep beds** (20-63 µm spheres, about 1,000 of them), this study's code reflects 0.012 more.
  The LPBF's `trace` stops at 40 bounces and counts the rays still bouncing as absorbed. With its cap at 400, the
  gap on the same bed closes from 0.019 to 0.004 (15,000 rays; `python cross_lpbf.py --bounces`,
  `out/cross_lpbf_bounces.json`). So that cap under-counts a deep copper bed's reflection by about 1.5 % of the
  beam; aluminum, which absorbs more a bounce, loses less. This study's own `powder.py` had the same kind of cap
  until the second review (§1). The LPBF's code is left as it is: that is for its own thread.

Carried over, and confirmed here:

- **The front of the pool, not its top, decides the return, and the scan direction relative to the tilt can cancel
  the tilt.** Here it is the biggest single effect: at 10°, pushing gives at most 1 W, dragging up to 550 W.
- **A pool parked under the beam is a cat's eye.** A dome or dish centered near the focus sends most of the light
  straight back (§2). CuDED-1 has no keyhole to make one: its 1 kW is far below copper's keyhole threshold, about
  8 kW at 10 mm/s with a 1 mm spot (`../../sim/meltpool/`, King's criterion). But the rule is the same: no dwell
  with the laser on (§6).
- **A small tilt can be worse than none, and the wrong scan direction fails badly.** On a flat plate, 3° puts more
  on Head B's walls than 0° does (788 W against 18 W), and on Head C 6° puts 822 W into its drawer. At 10°,
  dragging returns up to 550 W where pushing returns 1 W.
- **Count the cladding and the holder, not only the core.** Except in a cat's eye, the core never takes more than a
  few percent of what reaches the fiber end.
- **Use enough rays before trusting a worst case.** Worst cases are rerun at 4× the rays, and in NAB and
  CuNi 90/10.
- **A rippled pool can return more than a smooth one** (the LPBF's §10.4). Here, pushing at 10°, it raises the fiber
  end from 0.6 W to 35 W at the strongest ripple tried. It also blurs a cat's eye: the worst cap's 114-117 W into the
  core falls to 1-2 W. So in this head ripple raises the floor of normal work and lowers the peaks (§2). Frozen
  patterns and whole-pool tilts, as the LPBF did, give the spread around that mean: a sloshing pool sends brief
  bursts over both trip levels, which is why both are filtered (§5).
- **No maker publishes a limit;** the trip has to be the machine's own.

New for copper DED:

- **The nozzle is part of the optics.**
  - Its bore turns a 6° return back up the head: 650 W onto the holder.
  - Its tip face relays a 10° flat-plate return out into the chamber at 30° from vertical.
  - It absorbs up to 107 W on Head B and 144 W on Head C.
- **A cold copper plate never melts at 1 kW with a 1.5 mm spot**, so the mirror return would last as long as the
  laser stays on. The start has to be on something that melts.
- **Real singlet lenses blur a cat's eye into the cladding:** about 115 W into the core, against 840 W through
  ideal lenses. The ideal-lens scan finds the worst geometries; the real lenses set the loads.
- **Most of the light ends in the chamber:** 850-900 W pushing at 10-15°. The enclosure, not the head, takes most
  of copper's reflection, and on the CAD child's head much of it lands on the seal plate.
- **The pool's slosh sets the trip's filters.** Run in time through the filters (`run_slosh_trip.py`), a pool that
  sloshes at 0.2 rad RMS would trip an unfiltered 50 % level 8,000-40,000 times an hour on Head B at 10°, at
  20-100 Hz. The slower the slosh, the longer its bursts, so a 20-25 Hz slosh sets both filters: 10 ms and 500 ms
  (§5).

## 10. Limits

- **Shapes.** The pool, bead and powder shapes are idealized and static: no keyhole, no spatter, no plume, no moving
  pool. Each was run over a range (radius, width, offset, shape, setting, direction, cover), and the tables give the
  largest value found.
- **Ripple and slosh.** The ripple's RMS slope and the slosh's RMS whole-pool tilt (0.05-0.2 rad each) are
  *estimates*: no measurement of a copper DED pool's surface was found. The frozen patterns and tilt maps cover the
  27 push beads at 10° and 15° in Cu, with the focus above the work. How long a burst lasts comes from the slosh's
  frequency, about 20-85 Hz from the pool's size (*estimate*); the filters are set for 20-100 Hz, and the scope at
  commissioning (§5) checks it.
- **Reflectances.** The liquid's R 0.90 for Cu is the high end (*estimate*); NAB and CuNi 90/10 always return less
  than Cu. The nozzle's R 0.90 is an *estimate*: clean copper is 0.97, and spatter lowers it.
- **The head.** It is a catalog-class head, with lens shapes derived from focal length and thickness, not from a
  maker's lens prescription (no maker publishes one). Heads A and C bound how much the answer moves with the head.
  The CAD child's nozzle is modeled as one outer cone, D16 to D80, over its 48.5 mm.
- **Optics not modeled.** The window and the camera splitter are clean flat plates. The splitter's 1,080 nm leak
  (0.5 %) is an *estimate*, to be measured at commissioning.
- **Thermal numbers.** The window's rise is conduction only, so it is an upper bound. The start's melt times hold
  the absorptance at its cold value, though it rises as the surface heats, so they are upper bounds too; they leave
  out convection and radiation, which are small against conduction under a 1 kW spot (*estimate*).
- **The limits used** (core 10 W, fiber end 250 W continuous) are design choices; no maker states what returned
  power its laser tolerates.
- **The clearance check** stops at the first CAD part each ray meets, and doesn't follow light reflected off that
  part, or light that leaves the nozzle region going down (§3).

## 11. What published work shows

From a search of papers, theses, makers' notes and patents, read on 2026-12-18; the quotes, translations and links
are in [`sources/published-evidence.md`](sources/published-evidence.md).

- **The search found no published measurement of the power that copper sends back into the optics** in DED,
  cladding or deposition, and none in watts or percent for welding either. So this study's numbers rest on the model alone, and §5's
  calibration and the tilt test below are what check them.
- **The nearest evidence is two copper-welding theses from the University of Stuttgart's IFSW**, both read in
  full:
  - [H2] tilts its 1:1, 200 mm optic **10°, with the beam pointing along the travel**, "to keep back reflections
    out of the optic", on every weld in the thesis (a 1,030 nm disk laser, fibers of 100-600 µm). That is this
    study's push at 10° (§7).
  - [H1] tilted its optic about 12°, and still a large share of the power came back, "above all at the start of the
    process", and the 1 kW laser's own back-reflection sensor shut it off, so it welded copper only up to about
    900 W. That is consistent with §2 and §6:
    about 10° clears a flat plate and a smooth pool, but a pool that leans back by about the head's tilt undoes it
    (§2, long waves), and the start on cold copper is the worst moment. Its optics differ (a 14 µm single-mode
    fiber and a 14 µm focus), so it confirms the hazard and when it comes, not this study's watts. It gives no trip level.
- **Copper's absorptance.** [H1] gives about 5 % at room temperature at 1 µm, stepping from about 8 % to about
  13 % across melting. This study uses 3 % polished, 5 % hot solid and 10 % liquid (§1), so it reflects more than
  that at every stage, which is conservative for the return. §6's finding that cold copper doesn't melt at 1 kW
  holds at those values too: it would take an absorptance of 0.73.
- **Makers of DED heads say the same in words.** A trade article quotes Optomec: "Laser energy reflects directly back
  up through the optics train and fibre cable, and back to the laser, which can damage it", and "Most infrared
  lasers will just shut down, requiring field personnel to come and reset or restart the laser". No numbers.

**A tilt test at commissioning.** It checks the model's strongest prediction, that the return depends sharply on
tilt and on the nozzle's bore. After §5's step 1 (the 100 W probe on polished copper, head level), repeat it with the
head at 3°, 6° and 10° (on a bare plate the travel direction doesn't matter), and record each step on the scope.
The model predicts these readings as a fraction of the level-head reading (focus 19 mm above the plate, floor
included; from [`out/flat.json`](out/flat.json) and [`out/flat_headC.json`](out/flat_headC.json)):

| Head | 3° | 6° | 10° |
|---|---:|---:|---:|
| B (the sourced head) | 0.14 | 0.71 | 0.008 |
| C (the CAD child's head) | 0.51 | 0.008 | 0.008 |

- On Head B the reading rises again at 6°, where the nozzle's bore turns the return back up; on Head C the light at
  6° goes into the nozzle holder's bore instead, which the photodiode can't see (§3). A reading at 6° that matches
  neither row means the real nozzle and holder differ from both models: trace the real ones before relying on §7's
  blind-spot numbers.
- As a share of the probe's output, the readings are 13 %, 66 % and 0.8 % on Head B, and 48 %, 0.8 % and 0.8 % on
  Head C. With the probe window held low, as in §5's step 1, the fast level trips at 6° on Head B and nowhere else
  (Head C's 48 % at 3° sits just under it); with the window on, the probe check (10 %, unfiltered) stops the 3°
  shots on both heads and the 6° one on Head B. Those trips are expected; one that doesn't come is the failure to look for. At
  10° the reading should sit on the floor.

## Files

| File | What it does | Time |
|---|---|---|
| `head.py`, `surfaces.py`, `powder.py`, `materials.py` | the tracer, the work surfaces, the powder bed, the optical constants | |
| `check.py` | the checks above | about 20 s |
| `run_flat.py` | flat cold plates: Cu, NAB, CuNi 90/10 and 70/30 in 4 finishes and 316 stainless in 2, 5 tilts, both focus signs, ideal and real lenses | 4-6 min |
| `run_pool_scan.py` | smooth pool caps: 15 radii × 5-7 offsets (the beam's axis on the pool) × 2 widths × 5 tilts × 2 focus signs, then the worst again with real lenses | 17-27 min |
| `run_bead.py` | realistic beads: 3 settings × 3 shapes × 2 focus signs × 5 tilts × 12 directions; worst cases again in NAB and CuNi 90/10 | 4-6 min |
| `run_powder.py` | powder-covered plates: 3 alloys × 3 covers × 2 plates × 5 tilts × 3 random beds | 6 min |
| `run_coldstart.py` | time to the first pool on a cold or preheated start surface, with and without a ramp | 10 s |
| `run_design.py` | the cases that size things: loads, window and nozzle heating, where the escaping light goes | 3 min |
| `run_ripple.py` | rippled pools: the beads of `run_bead.py` and the worst smooth caps at RMS slopes 0.05, 0.1 and 0.2 rad | 9 min |
| `run_ripple_frozen.py` | frozen ripple patterns (12 a case) and maps of whole-pool tilts (317 a case) for the 27 push beads at 10° (`--tilt=15`: at 15°) | 15-25 min |
| `run_sensitivity.py` | the design cases with the nozzle's and pool's reflectance, the bore and the stand-off varied (Head B) | 1 min |
| `run_monitor.py` | the return monitor: ghost floor, tap readings, trip levels and filters, timing (reads the scans' `out/*.json`, rippled and powder included) | 30 s |
| `run_slosh_trip.py` | a sloshing pool in time (20, 25, 50 and 100 Hz) on `run_ripple_frozen.py`'s tilt maps, through fast filters of 0-10 ms and slow ones of 50-500 ms: trips per hour; a cat's eye's and the smallest hazard's trip times | 30 min |
| `trip_board.csv` | the trip board's (R06) parts, priced from Mouser's API | |
| `cad_clearance.py` | the escaping light against the CAD child's head body, boot and seal plate (Head C), every push bead, and the light going down | 3 min |
| `for_cad.json` | §7's numbers for the coaxial-head CAD child, machine-readable | |
| `cross_lpbf.py` | the LPBF study's own Fresnel and powder code (pinned commit, read with `git show`) on this study's powder beds; `--bounces`: its bounce cap | 10-16 min; 3 min |
| `summarize.py` | `out/summary.md`, the tables in this README | 1 s |
| `plot_summary.py` | `out/fig_direction_tilt.png`, the figure in §2 | 2 s |

Every run script but `run_sensitivity.py` (Head B only) takes `--head A|B|C`. B is the default; A and C write
`out/*_headA.*` and `out/*_headC.*`, and `cad_clearance.py` defaults to C. `sources/` holds the research notes on
the head optics, on the laser makers' published protection and on published copper back reflection (§11), with
every source's URL and read time.
