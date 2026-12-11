# FT-1T3's gas with the manifolds in: the slot nozzle's feed and distributor, the collector's baffle and ports (CFD)

For PR 294 (FT-1T3), 2026-12-09: the nozzle as drawn at CAD fe33e78 (§1–§4), and the fix of §5 built into the CAD
(MK-27e, MK-27f, on 262e1da's MK-27) and run on it. PR 339 (`tensile-bars.md` §10.2) ran FT-1T3's cross-flow with a
uniform 120 × 4 mm slot and an even-draw collector: at 86 L/min every blank was at 2.5 m/s or more over 99 % of its
area. This run puts in what MK-27 has between the 3/8 in. feed and the slot exit, and between the collector's face and
its ports, at the same 86 L/min of argon. OpenFOAM v2406, simpleFoam with k-ω SST. Scripts:
[`geom.py`](../../cfd/geom.py) (`--bed t3`), [`make_case.py`](../../cfd/make_case.py),
[`run_case.sh`](../../cfd/run_case.sh), [`post_t3.py`](../../cfd/post_t3.py). Numbers: [`ft1t3.json`](ft1t3.json).
Nothing here has been checked against a measurement.

## Short answer

- **The distributor as drawn does not give a uniform slot.** The 30 jets from the Ø1.5 holes (about 27 m/s, nine
  times the slot's mean 2.99 m/s) cross the 13 mm channel without merging. 0.5 mm inside the exit, the flow along x
  runs from slight backflow to 10–14 m/s (CoV 77–90 % on the three meshes, 56–81 % in a 4 mm average). The worst of
  it is on the center line: the feed's Ø7 jet (37 m/s) lands on the two middle holes, their jets pull in their
  neighbors', and a 10–14 m/s streak leaves the slot at x 0 with near-dead lanes at |x| 5–20 mm beside it.
- **So the bed gets streaks, not a sheet.** 3 mm up, 35–47 % of the blanks' area is at 2.5 m/s or more (PR 339:
  99 % or more on each blank), from 0.1–0.5 m/s at the slowest to 12–14 m/s in the center streak. The means are close
  to PR 339's (2.4–2.8 m/s against 2.88 over the plate), as they must be for the same flow.
- **The streaks would move powder.** Bed shear reaches 0.9–1.4 Pa, and 40–48 % of the plate is over the 0.118 Pa top
  of the 63 µm pick-up band (PR 339: 0.138 Pa at most, 0.3 % of the plate).
- **Less fume is caught:** 65–88 % of the tracers from 0.5–3 mm reach the collector, and 4–20 % escape into the box
  (PR 339: 97 % and 0.3 %). The finer meshes catch more, but none comes near 97 %.
- **The collector side works.** The baffle holes draw within a CoV of 7–10 %, the two ports split 49.7–50.0 % to the
  left, and the box sits 240–260 Pa over the port ends (hoses, tee and main not included).
- **Pressure:** at the fitting, the feed bore's static pressure is 1.1–1.4 kPa above the box (1.4–1.6 kPa above
  the port ends) and its total pressure 2.5–2.8 kPa above the port ends: the bore's 1.1 kPa of dynamic head is
  lost in the plenum.
- **The mesh study** (0.21 / 0.72 / 1.38 M cells) does not converge in the local numbers: the streaks shift and
  sharpen from mesh to mesh, so speeds and shear oscillate (no GCI). Only the slot exit's 4 mm-averaged CoV converges
  monotonically (0.56, 0.77, 0.81; p 2.8, extrapolated 0.85, GCI 6 %). Every mesh gives the same answer to the
  question asked: the slot is far from uniform, and the blanks are far from 2.5 m/s over 99 %.
- **No change to T3's gas keys alone fixes it** (§5). Fix F1, the best set of key changes the envelope allows (a
  Ø12 plenum whose axis is 4 mm above the holes, 60 Ø1.1 holes at 2 mm pitch, a deeper collector manifold and Ø2.5
  baffle holes), lifts the blanks from 47 to 59 % at 2.5 m/s or more on the coarse mesh and catches 84 % of the fume,
  but leaves the slot exit as uneven (CoV 86 %) and puts more of the plate over 0.118 Pa (52 %). A porous strip
  across the slot channel (a Darcy zone, about 300 Pa at the channel's mean 3 m/s, with the turbulence a real strip
  damps held low) evens the exit to a CoV of 24 % and lifts the blanks to 81 %, but leaves a center streak where the
  feed's jet lands.
- **Fix 2, now in the CAD (§5), works.** A strip of three 100 × 100 mesh 304 screens (0.114 mm
  wire) across the slot channel, 4 mm after the web (MK-27e: 300 Pa at the channel's 2.99 m/s by Armour & Cannon's
  woven-screen data, [doi:10.1002/aic.690140315](https://doi.org/10.1002/aic.690140315)), and a Ø4 dowel pin
  standing in the plenum on the feed's axis (MK-27f), on MK-27 with the fab's 10 × 10 plenum and its Ø6.6 feed at
  z 8. On the coarse mesh the slot exit's CoV falls to 13 % (6 % in a 4 mm average) with no center streak; 3 mm up the plate averages
  2.88 m/s (PR 339: 2.88) and 100 / 100 / 68 % of the blanks are at 2.5 m/s or more (89 % in all); the shear peaks
  at 0.145 Pa with 0.4 % of the plate over 0.118 Pa (PR 339: 0.138 Pa, 0.3 %); 84 % of the fume is caught and
  0.2 % escapes (PR 339: 97 %, 0.3 %). The feed needs 2.17 kPa static at the fitting (3.61 kPa total) over the port
  ends, about 0.65 kPa more than as drawn. **The medium mesh agrees:** slot-exit CoV 7 %, plate 2.87 m/s, blanks
  100 / 100 / 74 % (91 %), shear at most 0.155 Pa (0.5 % of the plate over 0.118 Pa), 90 % of the fume caught and
  0.1 % escaping, the feed 2.19 kPa static. **The fine mesh (1.48 M cells) agrees on the plate but is harder on the
  far blank:** slot-exit CoV 8 %, plate 2.85 m/s, shear at most 0.154 Pa (0.7 % of the plate over 0.118 Pa), 93 % of
  the fume caught and 0.4 % escaping, the feed 1.97 kPa static; but only 46 % of the far blank is at 2.5 m/s or more
  (100 / 99 / 46 %, 82 % in all). That blank's mean sits at 2.51–2.61 m/s on all three meshes, so its share over
  2.5 m/s swings with the mesh.
- **What remains** (§5): the far blank (46–74 % at 2.5 m/s or more over the three meshes, 2.1–2.3 m/s at the
  slowest, behind the holes that pass the least); the strip's resistance (a correlation's, ±20 %) and the turbulence it damps (set by hand
  in the model) want a bench check; the strip must fill the channel's 4 mm height, since a 0.2 mm gap over it
  would pass about a fifth of the flow.

![FT-1T3: horizontal gas speed 3 mm above the bed](ft1t3_speed_3mm.png)

*Horizontal gas speed 3 mm above the bed (fieldAverage means): as drawn (fine mesh); the strip alone with its
turbulence damped (coarse); fix 2, screens and pin (§5), on the coarse and the medium mesh. The three 104 × 13 blanks outlined, the plate dashed,
the 2.5 m/s contour in orange; flow along +y from the slot (y -24) to the collector (y 41).*

## 1. The model

- **Geometry.** `geom.py --state FT-1` (`--bed t3`, the default) takes FT-1 as `ft_model.build("FT-1", bed="t3")`
  draws it at CAD fe33e78 (the tee at x 88, the Ø120 window ring): the 132 × 91 × 40 well block with the 112 × 51 plate
  flush with the powder plane, the hopper at its left park (x -64), the X-LSM150B at its RC150 envelope, the Ø100 window
  stack, the deck and the box. The gas hardware comes from `t3_gas()` (the one source for the CAD and the CFD):
  - the nozzle: body |x| ≤ 65, y -52 to -24, 14 tall; a Ø10 plenum along x (x ±61, axis 7 mm up), fed at its center
    from the front through the Ø7 bore of the 3/8 in. tube's fitting boss (Ø14 × 8); 30 distributor holes Ø1.5 at
    4 mm pitch, 4 mm up, through the 2 mm web into the 120 × 4 slot channel (z 2–6), 13 mm long; the exit 7 mm in front
    of the plate;
  - the collector: the 125 × 6 opening (z 2–8) 7 mm behind the plate, a 7 mm channel, a 1.5 mm baffle with 25 holes
    Ø3 at 5 mm pitch, 5 mm up, a rear manifold 9.5 deep × 12 tall along x (±65.5), and a Ø9.5 port through a
    Ø16 × 6 boss at each end.
  - **At fe33e78 the CAD's MK-27 solids were not valid solids.** `build()` cut each of the nozzle and the collector
    with one compound of overlapping tools, and each came out as two solids with faces inside them; snappyHexMesh
    then meshed neither the feed nor the ports. For the as-drawn runs `geom.py` rebuilt both from `t3_gas()` with
    one cut at a time. 262e1da makes the same change in `ft_model.py`.
  - **Fix 2 (§5) is on the CAD as of 262e1da plus the fix,** and `geom.py` now takes MK-27 as `build()` draws it:
    6061 bodies on 2 mm PEEK base plates (the split at z 2), the nozzle body |x| ≤ 67.5, the plenum a 10 × 10
    channel milled from below (z 2–12, the base plate its floor; it was a Ø10 bore on an axis at z 7), the feed a
    Ø6.6 bore at z 8 through a 14 × 8 tab (it was Ø7 at z 7), the collector's manifold from z 2 and its ports at
    z 8.5; plus the deflector pin (MK-27f, a solid fused to the nozzle) and the screen strip (MK-27e, gas: a porous
    zone, §5). The new T3 keys are `noz_plen_sq`, `noz_feed`, `noz_pin`, `noz_strip` and `noz_strip_mesh`.
  - Obstacles only: the feed tube, the two 1/2 in. exhaust branches, the tee and the 3/4 in. main, the carriage
    bracket and arm, the vibration motor, the hinges and the latch, all as `build()` draws them.
- **Boundary conditions.** Inlet: the boss's face at y -60, where the tube's bore meets the fitting, 86 L/min as a
  plug flow (37.2 m/s in the Ø7 bore; 41.9 m/s in fix 2's Ø6.6). Outlets: the two port ends at x ±73.5 (`outlet_l`, `outlet_r`), both at 0 Pa.
  So the hoses, the tee and the main add no loss, and the split between the ports is the manifold's own. The tee sits
  15 mm right of the right port and the left branch is about 150 mm longer, so with the hoses in, the split would
  lean to the right. Walls are no-slip; the box is closed (no purge port or vent open).
- **Mesh.** snappyHexMesh over the whole box: background cells 8 × 12 × 4 mm × 1.6 / 1.0 / 0.8 (coarse / medium /
  fine), refined near the bed (level 2), over the jet and the collector (3), round the nozzle, the feed bore and the
  baffle (4) and the distributor holes (5: 0.25 × 0.375 × 0.125 mm on the medium mesh, six cells across a Ø1.5 hole
  in x and twelve in z). 209,642 / 717,425 / 1,379,606 cells. checkMesh fails on skewness on all three (35, 183 and
  333 faces) and, on the fine mesh, on 385 faces with inverted pyramids, at snapped edges.
- **Solver.** simpleFoam, k-ω SST, argon at ρ 1.65 kg/m³ and μ 2.26e-5 Pa s, SIMPLEC. The distributor's jets never
  settle (the initial residuals stall at 1e-3 to 2e-2), so every number here is a fieldAverage mean over the last
  iterations: coarse 800 iterations from rest, the last 300 averaged; medium 500 from the coarse solution (mapFields),
  the last 250; fine 260 from the coarse solution, the last 130 (cut from 500 to finish in the time available).
- **What is measured** (`post_t3.py`). Horizontal speed 1, 3 and 5 mm up on a 0.5 mm grid over each blank
  (x ±52; y -14 to -1, 2 to 15 and 18 to 31, the plate's center at (0, 8.5)) and over the plate; the wall shear on the
  bed; tracers released 0.5, 1, 2 and 3 mm up on a 2 mm grid over the plate and followed by `post.py`'s `trace()`,
  as PR 339 did; the slot's flow along x 0.5 mm inside the exit, averaged over its 4 mm height, at 0.25 mm pitch; the
  flow through each hole (the y-velocity sampled over the hole at the web's mid-plane: the point-interpolated field
  goes to zero at the hole walls, so the holes of a row sum to 45–87 % of the 86 L/min; only their spread is used); the ports'
  flows; and the pressures at probes along the gas path.

## 2. Against PR 339's uniform slot

| 3 mm above the bed | PR 339, uniform slot | as drawn, coarse | as drawn, medium | as drawn, fine | F1, coarse | strip, coarse | strip, damped, coarse |
|---|---|---|---|---|---|---|---|
| the plate: mean (min–max), share ≥ 2.5 m/s | 2.88 (2.30–3.20), 96 % | 2.78 (0.09–12.74), 50 % | 2.46 (0.19–13.61), 50 % | 2.60 (0.34–14.46), 40 % | 2.95 (0.34–11.16), 61 % | 2.50 (1.55–4.78), 42 % | 3.01 (1.93–5.89), 82 % |
| the blank nearest the nozzle | 3.10 (3.04–3.15), 100 % | 3.08 (1.12–12.05), 47 % | 2.64 (0.29–12.74), 50 % | 2.63 (0.47–13.99), 36 % | 3.15 (0.38–10.93), 68 % | 2.73 (2.08–4.66), 63 % | 3.25 (2.01–5.89), 92 % |
| the middle blank | 2.92 (2.72–3.07), 100 % | 2.79 (1.03–9.16), 48 % | 2.41 (0.39–9.06), 47 % | 2.51 (0.85–10.68), 34 % | 2.96 (0.86–8.70), 63 % | 2.47 (1.94–4.07), 41 % | 2.97 (2.24–5.34), 85 % |
| the blank nearest the collector | 2.66 (2.39–2.81), 99 % | 2.41 (0.10–7.54), 47 % | 2.19 (0.20–7.03), 42 % | 2.42 (0.55–8.17), 34 % | 2.66 (0.79–6.59), 46 % | 2.25 (1.70–3.57), 13 % | 2.72 (2.14–4.49), 68 % |
| all three blanks: share ≥ 2.5 m/s | ≥ 99 % each | 47 % | 46 % | 35 % | 59 % | 39 % | 81 % |
| bed shear, max over the blanks / the plate | 0.109 / 0.138 Pa | 0.961 / 0.961 Pa | 0.924 / 0.924 Pa | 1.375 / 1.375 Pa | 0.859 / 0.859 Pa | 0.210 / 0.210 Pa | 0.198 / 0.199 Pa |
| plate area over the band's 0.118 Pa top | 0.3 % | 47.4 % | 39.6 % | 48.4 % | 52.3 % | 9.0 % | 9.7 % |
| fume caught / escaped / stalled | 97 % / 0.3 % / – | 65 % / 20.0 % / 15 % | 76 % / 11.2 % / 12 % | 88 % / 4.5 % / 7 % | 84 % / 2.6 % / 13 % | 83 % / 0.0 % / 17 % | 85 % / 0.2 % / 14 % |

Every blank PR 339 had at 2.5 m/s or more over 99 % of its area is at 34–50 % here, on every mesh. At 1 and 5 mm up
the picture is the same (blanks 38–45 % and 30–41 % at 2.5 m/s or more). "Stalled" tracers neither reach the
collector nor leave the region within 600 mm of path (the slow lanes, the layer next to the bed).

## 3. The slot exit and the manifolds

![FT-1T3: the slot's flow along x, 0.5 mm inside the exit](ft1t3_slot_exit.png)

| the gas path | as drawn, coarse | as drawn, medium | as drawn, fine | F1, coarse | strip, coarse | strip, damped, coarse |
|---|---|---|---|---|---|---|
| slot exit along x, 0.25 mm: min–max (m/s), CoV | -0.4–10.3, 77 % | -1.4–12.3, 90 % | -1.2–14.1, 90 % | -2.3–12.2, 86 % | 0.4–4.7, 20 % | 0.4–5.3, 24 % |
| the same in a 4 mm average: min–max, CoV | 0.7–9.5, 56 % | -1.1–11.3, 77 % | -0.1–12.5, 81 % | -2.2–10.9, 78 % | 2.2–4.3, 15 % | 2.3–4.3, 14 % |
| distributor holes: flow min–max (L/min), CoV | 1.48–2.61, 14 % | 1.53–3.11, 16 % | 1.79–3.50, 14 % | 0.47–1.21, 20 % | 1.48–2.62, 14 % | 1.48–2.62, 14 % |
| baffle holes: flow min–max (L/min), CoV | 1.56–2.01, 7 % | 2.42–3.18, 9 % | 2.52–3.39, 10 % | 1.30–1.71, 7 % | 1.60–2.03, 7 % | 1.62–2.04, 6 % |
| ports: left / right (L/min) | 42.7 / 43.3 | 42.9 / 43.1 | 43.0 / 43.0 | 43.5 / 42.5 | 42.7 / 43.3 | 42.7 / 43.3 |
| feed bore at the boss (static / total, Pa) | 1500 / 2644 | 1359 / 2504 | 1649 / 2793 | 1584 / 2728 | 1693 / 2838 | 1691 / 2836 |
| plenum (Pa, 5 probes) | 1549–1686 | 1264–1469 | 1110–1311 | 1638–1756 | 1742–1880 | 1740–1878 |
| box, over the ports (Pa) | 259 | 242 | 249 | 433 | 262 | 260 |
| rear manifold, center / ends (Pa) | 130 / 44 | 129 / 19 | 123 / 8 | 127 / 52 | 130 / 43 | 130 / 43 |
| feed bore (static) to the box (Pa) | 1241 | 1118 | 1400 | 1151 | 1431 | 1431 |

Over the three meshes (`mesh_study_fix2` in [`ft1t3.json`](ft1t3.json)), only the ports' split and the fume caught
converge monotonically (GCI 2.3 % and 5.8 %). The rest oscillate in narrow bands: the plate's mean 2.85–2.88 m/s, the
blanks' peak shear 0.103–0.106 Pa and the plate's 0.145–0.155 Pa, the slot exit's CoV in a 4 mm average 4–6 %. The far
blank's mean goes 2.59 / 2.61 / 2.51 m/s, which swings its share over 2.5 m/s from 68 to 74 to 46 %.

(Hole flows: their absolute values are low, see §1; their spread is the number to read.)

- **The distributor holes** pass about the same flow each (CoV 14–16 %) in a W: the two under the feed's jet the
  most (1.6–1.7 times their neighbors), the next three or four on each side the least, the ends more again as the
  plenum recovers pressure toward its closed ends. That alone would make a 14–16 % spread along the slot.
- **The channel makes it much worse.** Each hole's jet leaves at about 27 m/s and the 13 mm channel (nine hole
  diameters) is too short for 4 mm-pitch jets to merge; the center pair, fed by the feed's jet, pull in the jets
  beside them and leave as one 10–14 m/s streak with backflow beside it. The outer two thirds of the slot carry a
  4 mm-period ripple of 1–7 m/s.
- **The collector** is fine as drawn: its baffle evens the draw to a CoV of 7–10 %, and the manifold falls 85–115 Pa
  from its center to its ends. The ports split the flow evenly (with no hose losses modeled).

## 4. Mesh study

![FT-1T3 mesh study: speeds and evenness against cells](ft1t3_mesh_study.png)

| mesh (0.21M, 0.72M, 1.38M cells) | coarse | medium | fine | observed order p | extrapolated | GCI (fine) |
|---|---|---|---|---|---|---|
| near_nozzle mean 3 mm (m/s) | 3.08 | 2.64 | 2.63 | monotone, no order found | – | – |
| middle mean 3 mm (m/s) | 2.79 | 2.41 | 2.51 | oscillatory | – | – |
| near_collector mean 3 mm (m/s) | 2.41 | 2.19 | 2.42 | oscillatory | – | – |
| plate mean 3 mm (m/s) | 2.78 | 2.46 | 2.6 | oscillatory | – | – |
| blanks share >= 2.5 m/s, 3 mm | 0.473 | 0.463 | 0.35 | divergent | – | – |
| plate share >= 2.5 m/s, 3 mm | 0.496 | 0.495 | 0.396 | divergent | – | – |
| slot exit CoV (0.25 mm) | 0.773 | 0.898 | 0.899 | monotone, no order found | – | – |
| slot exit CoV (4 mm average) | 0.557 | 0.773 | 0.809 | 2.83 | 0.85 | 6.4 % |
| distributor hole flow CoV | 0.139 | 0.16 | 0.143 | oscillatory | – | – |
| baffle hole flow CoV | 0.072 | 0.085 | 0.0994 | divergent | – | – |
| max bed shear, blanks (Pa) | 0.961 | 0.924 | 1.38 | oscillatory | – | – |
| max bed shear, plate (Pa) | 0.961 | 0.924 | 1.38 | oscillatory | – | – |
| feed to box (Pa) | 1.24e+03 | 1.12e+03 | 1.4e+03 | oscillatory | – | – |
| box to ports (Pa) | 259 | 242 | 249 | oscillatory | – | – |
| left port share | 0.497 | 0.499 | 0.5 | monotone, no order found | – | – |
| fume caught | 0.651 | 0.764 | 0.883 | divergent | – | – |

GCI after Celik et al. (2008, J. Fluids Eng. 130, 078001), with h set by the background cell size (r = 1.6 and
1.25: the refinement levels are the same on all three meshes). "Monotone, no order found": the medium and fine values
are within 1 % and the order iteration does not settle, so read these as converged at the medium mesh.

- **Converged:** the slot exit's CoV (0.90 at 0.25 mm on the medium and fine meshes; 0.81 in a 4 mm average, GCI
  6 %), the near-nozzle blank's mean (2.64, 2.63 m/s), the port split.
- **Not converged:** the speeds over the downstream blanks, the shares at 2.5 m/s, the peak shear and the fume
  caught move by 10–35 % from mesh to mesh without converging (the fume caught rises with each
  refinement: 65, 76, 88 %). These depend on where the streaks run and how sharp they
  are, which a steady RANS model of unsteady jets, averaged over a few hundred iterations, does not pin down; the
  fine mesh also had the fewest iterations. The spread (35–47 % of the blanks at 2.5 m/s, 40–48 % of the plate over
  0.118 Pa) is the uncertainty to carry, and it does not touch the conclusion.

## 5. Fixes

**F1, T3's gas keys only (tested on the coarse mesh, not kept).** Within the envelope (nozzle |x| ≤ 65, y ≥ -52,
collector |x| ≤ 67.5, y ≤ 63, heights ≤ 15):

| key | fe33e78 | F1 | why |
|---|---|---|---|
| `noz_h` | 14 | 15 | room for a bigger plenum |
| `noz_web` | 2.0 | 1.5 | keeps the plenum's front wall at 1 mm with the channel still 13 long |
| `noz_plen_d` | 10 | 12 | slower plenum (6.3 against 9.1 m/s each way from the feed), and its axis 4 mm above the holes, so the feed's jet lands on the web above them |
| `noz_holes` | (30, 4.0, 1.5) | (60, 2.0, 1.1) | about the same open area (57 against 53 mm²) at half the pitch, so the jets merge sooner |
| `col_man` | (9.5, 12.0) | (11.5, 12.0) | slower manifold (body to y 63) |
| `col_holes` | (25, 5.0, 3.0) | (25, 5.0, 2.5) | more baffle pressure drop against the manifold's |

On the coarse mesh (224k cells, 500 iterations from the as-drawn coarse solution, the last 250 averaged) F1 lifts
the blanks to 59 % at 2.5 m/s or more (47 % as drawn on the same mesh) and the fume caught to 84 % (65 %), but the
slot exit is no more even (CoV 86 % against 77 %), the holes are less even (20 % against 14 %: the feed's jet still
reaches the middle holes), the plate has more area over 0.118 Pa (52 % against 47 %), and the box rises to 433 Pa
over the ports (259). The coarse mesh has under three cells across a Ø1.1 hole, so these are indicative. F1 is not
a fix, and its keys were not kept. The reason no set of keys will do: the holes' jets have to be slow to merge
within 13 mm, but fast (their pressure drop well over the feed jet's 1.1 kPa dynamic head) to share the flow evenly
along a plenum fed by a 37 m/s jet. The envelope leaves no room for a channel long enough to reconcile the two.

**A porous strip in the channel (outside the keys; tested on the as-drawn coarse mesh, not drawn in the CAD).** A
Darcy zone across the whole channel (x ±60.5, y -33 to -30, z 2–6: 3 mm thick, 4 mm after the web, 6 mm before
the exit) with an isotropic resistance d = 1.5e9 1/m² (permeability about 7e-10 m²), about 300 Pa at the channel's
mean 3 m/s: a stand-in for a sintered or fiber-metal strip or a stack of fine screens. 500 iterations from the
as-drawn coarse solution, the last 250 averaged:

- **The slot exit evens out:** 0.4–4.7 m/s along x, CoV 20 % (15 % in a 4 mm average), against 77 % (56 %) as
  drawn on the same mesh. What is left is a 4–4.5 m/s bump at the center, where the feed's jet still lands, and a
  4 mm ripple of about ±0.5 m/s.
- **The bed:** no streaks; the blanks are at 1.7 m/s at the slowest; shear at most 0.21 Pa, 9 % of the plate over
  0.118 Pa (as drawn: 0.96 Pa and 47 %); no tracer escapes (17 % stall in the slow layer 0.5–1 mm up).
- **But the jet arrives slower than PR 339's:** 2.50 m/s over the plate (PR 339: 2.88), 2.73 / 2.47 / 2.25 m/s
  over the three blanks, so 39 % of the blanks' area is at 2.5 m/s or more (13 % of the far blank). One suspect stands
  out: at the exit the strip case's turbulence intensity is about 30 % (as drawn, about 65 %), made by the jets
  upstream of the strip. The model's porous zone does not damp it, as a real strip or screen would, so the jet
  spreads and slows faster. The next run tests that.
- **With the turbulence damped in the strip,** as a real one does (k and ω held in the strip at a 5 % intensity and
  a 0.5 mm scale: k 0.034 m²/s², ω 700 1/s; 300 more iterations, the last 150 averaged), the jet comes up to PR
  339's and past it: 3.01 m/s over the plate (PR 339: 2.88), 3.25 / 2.97 / 2.72 m/s over the three blanks, 92 / 85 /
  68 % of each at 2.5 m/s or more and 2.0 m/s at the slowest; shear at most 0.20 Pa, 10 % of the plate over 0.118 Pa
  (PR 339: 0.3 %); 85 % of the fume caught, 0.2 % escaping (14 % stall in the layer 0.5 mm up). What falls short of
  PR 339 lies beside the center streak: the feed's jet still has to be kept off the distributor.
- It costs about 190 Pa more at the feed (1693 against 1500 Pa static at the fitting).

**Fix 2, built into the CAD: the screen strip (MK-27e) and the deflector pin (MK-27f).** Both are T3 keys, both are
in `t3_gas()`, and `build()` draws each as its own part (FT-1 on the T3 bed: 0 clashes, 0 beam hits). The nozzle
also takes the fab's plenum and feed (§1: a 10 × 10 plenum from below, the Ø6.6 feed at z 8).

- **The strip: three 100 × 100 mesh 304 screens** (`noz_strip_mesh` (3, 100, 0.114)): plain square weave of
  0.114 mm (0.0045 in.) wire, 0.140 mm openings, 30 % open area, a stock stainless cloth; three layers in a strip
  120 × 3 × 4 across the whole channel, 4 mm after the web and 6 mm before the exit (`noz_strip` (4, 3)). It sits on
  the base plate under the channel's ceiling, so it goes in from below before the base plate does: for example the
  three layers sintered or spot-welded with a coarse spacer mesh between them and cut to 120 × 4. It sits in the
  clean feed, upstream of the bed, so nothing but argon reaches it.
- **Its resistance, from published data.** Armour & Cannon measured gas flow through woven metal screens of several
  weaves and fitted f = 8.61/Re + 0.52, with f = (Δp/L) ε²/(ρU²a), Re = ρU/(μa), a = 4(1−ε)/d_w and
  ε = 1 − πMd_w/4 for a plain weave 2d_w thick (AIChE J. 14, 415–420, 1968,
  [doi:10.1002/aic.690140315](https://doi.org/10.1002/aic.690140315)). For argon at the channel's mean 2.99 m/s: ε
  0.65, a 12,400 1/m, Re 18, so each screen drops 100 Pa (a loss coefficient K of 13.6) and the three 300 Pa.
  Wieghardt's screen formula (in Laws & Livesey's review, Annu. Rev. Fluid Mech. 10, 247–266, 1978,
  [doi:10.1146/annurev.fl.10.010178.001335](https://doi.org/10.1146/annurev.fl.10.010178.001335)) gives 83 Pa a
  screen, so take the strip's resistance as known to about 20 %. The model's zone: DarcyForchheimer d = 7.2e8 1/m²
  and f = 7.0e3 1/m (the screens' own 3.14e9 and 30,700, times their 0.68 mm over the zone's 3 mm), scaled to the
  depth the mesh gives the zone (2.39 mm on the coarse mesh, 3.01 on the medium; `post_t3.py stripfit`). In the
  runs it takes 333 / 545 Pa of total pressure (coarse / medium, weighted by the flow: it also stops the jets' head,
  which the medium mesh carries further) and 133 / 209 Pa of static.
- **Its turbulence.** As in the damped strip run, k and ω are held in the strip at a 5 % intensity and a 0.5 mm
  scale (k 0.033 m²/s², ω 670 1/s). What the screen literature supports: a screen cuts the turbulence that reaches
  it, by about 1/√(1 + K) in intensity in the classical estimate that Laws & Livesey review (about 0.26 a screen
  here), and Groth & Johansson measured the reduction behind wind-tunnel screens (J. Fluid Mech. 197, 139–155, 1988,
  [doi:10.1017/S0022112088003209](https://doi.org/10.1017/S0022112088003209)); what leaves a fine screen is its own
  turbulence, on the scale of its mesh (0.25 mm here), which decays within some tens of mesh lengths. So the 30–65 %
  the jets bring to the strip would leave it at a few percent. The 5 % at 0.5 mm is an estimate of that, not a
  measured value for this stack, and it matters: without it the strip-only jet arrived at 2.50 m/s, not 3.01.
- **The deflector: a Ø4 × 12 dowel pin** (`noz_pin` 4; a stock ISO 8734 m6 pin, stainless), standing in the plenum
  on the feed's axis, its face 3 mm from where the bore enters; pressed from the top through a reamed Ø4 H7 hole in
  the 2 mm top wall until it bottoms on the base plate, flush at the top (fab MK-27a, hole F). The 41.9 m/s feed jet
  (Ø6.6, wider than the pin) splits on it ±x instead of landing whole on the two middle holes.

On the coarse, medium and fine meshes (218,598, 769,507 and 1,484,313 cells; 500 iterations from the as-drawn
solution on the same mesh resolution, mapped cell by cell since the nozzle changed, the last 250 averaged):

| 3 mm above the bed | PR 339, uniform slot | as drawn, medium | strip, damped, coarse | fix 2, coarse | fix 2, medium | fix 2, fine |
|---|---|---|---|---|---|---|
| the plate: mean (min–max), share ≥ 2.5 m/s | 2.88 (2.30–3.20), 96 % | 2.46 (0.19–13.61), 50 % | 3.01 (1.93–5.89), 82 % | 2.88 (2.04–3.67), 88 % | 2.87 (2.16–3.52), 90 % | 2.85 (1.90–3.83), 80 % |
| the blank nearest the nozzle | 3.10 (3.04–3.15), 100 % | 2.64 (0.29–12.74), 50 % | 3.25 (2.01–5.89), 92 % | 3.14 (2.64–3.67), 100 % | 3.09 (2.73–3.47), 100 % | 3.18 (2.82–3.80), 100 % |
| the middle blank | 2.92 (2.72–3.07), 100 % | 2.41 (0.39–9.06), 47 % | 2.97 (2.24–5.34), 85 % | 2.86 (2.46–3.32), 100 % | 2.89 (2.53–3.30), 100 % | 2.86 (2.48–3.56), 99 % |
| the blank nearest the collector | 2.66 (2.39–2.81), 99 % | 2.19 (0.20–7.03), 42 % | 2.72 (2.14–4.49), 68 % | 2.59 (2.22–2.98), 68 % | 2.61 (2.27–2.97), 74 % | 2.51 (2.11–3.03), 46 % |
| all three blanks: share ≥ 2.5 m/s | ≥ 99 % each | 46 % | 81 % | 89 % | 91 % | 82 % |
| bed shear, max over the blanks / the plate | 0.109 / 0.138 Pa | 0.924 / 0.924 Pa | 0.198 / 0.199 Pa | 0.104 / 0.145 Pa | 0.103 / 0.155 Pa | 0.106 / 0.154 Pa |
| plate area over the band's 0.118 Pa top | 0.3 % | 39.6 % | 9.7 % | 0.4 % | 0.5 % | 0.7 % |
| fume caught / escaped / stalled | 97 % / 0.3 % / – | 76 % / 11.2 % / 12 % | 85 % / 0.2 % / 14 % | 84 % / 0.2 % / 16 % | 90 % / 0.1 % / 10 % | 93 % / 0.4 % / 6 % |

| the gas path | as drawn, medium | strip, damped, coarse | fix 2, coarse | fix 2, medium | fix 2, fine |
|---|---|---|---|---|---|
| slot exit along x, 0.25 mm: min–max (m/s), CoV | -1.4–12.3, 90 % | 0.4–5.3, 24 % | 0.5–3.6, 13 % | 0.6–3.1, 7 % | 0.6–3.4, 8 % |
| the same in a 4 mm average: min–max, CoV | -1.1–11.3, 77 % | 2.3–4.3, 14 % | 2.5–3.1, 6 % | 2.6–3.0, 4 % | 2.6–3.2, 5 % |
| distributor holes: flow min–max (L/min), CoV | 1.53–3.11, 16 % | 1.48–2.62, 14 % | 1.57–2.43, 14 % | 1.53–3.14, 17 % | 1.83–3.30, 16 % |
| baffle holes: flow min–max (L/min), CoV | 2.42–3.18, 9 % | 1.62–2.04, 6 % | 1.58–2.06, 7 % | 2.54–3.17, 7 % | 2.72–3.35, 7 % |
| ports: left / right (L/min) | 42.9 / 43.1 | 42.7 / 43.3 | 42.3 / 43.7 | 42.9 / 43.1 | 43.0 / 43.0 |
| feed bore at the boss (static / total, Pa) | 1359 / 2504 | 1691 / 2836 | 2165 / 3613 | 2189 / 3637 | 1967 / 3415 |
| plenum (Pa, 5 probes) | 1264–1469 | 1740–1878 | 1825–1956 | 1870–2158 | 1691–1870 |
| box, over the ports (Pa) | 242 | 260 | 277 | 241 | 245 |
| rear manifold, center / ends (Pa) | 129 / 19 | 130 / 43 | 146 / 54 | 133 / 24 | 136 / 12 |
| feed bore (static) to the box (Pa) | 1118 | 1431 | 1888 | 1948 | 1723 |
| the screen strip (MK-27e): drop across it, total (flow-weighted) / static (Pa) | – | – | 333 / 133 | 545 / 209 |

- **The center streak is gone.** The slot exit's speed, in 4 mm bins, runs 2.5–2.9 m/s along the whole slot on the
  coarse mesh and 2.6–3.0 m/s on the medium, with 2.9–3.0 m/s at the center where the strip alone left 4.1. CoV
  13 % and 7 % at 0.25 mm (the 4 mm ripple of the holes and the slot's ends), 6 % and 4 % in a 4 mm average,
  against 77–90 % and 56–81 % as drawn.
- **The bed** (coarse / medium): 3 mm up the plate averages 2.88 / 2.87 m/s (PR 339: 2.88) and 89 / 91 % of the
  blanks' area is at 2.5 m/s or more: 100 % of the near and middle blanks on both meshes, 68 / 74 % of the far one
  (2.59 / 2.61 m/s mean, 2.22 / 2.27 at the slowest; PR 339: 2.66 and 2.39). The shear peaks at 0.104 / 0.103 Pa
  over the blanks and 0.145 / 0.155 Pa over the plate, with 0.4 / 0.5 % of the plate over the band's 0.118 Pa top
  (PR 339: 0.109 / 0.138 Pa and 0.3 %): the powder stays put.
- **Fume:** 84 / 90 % caught, 0.2 / 0.1 % escaping (PR 339: 97 % and 0.3 %). The rest stalls in the layer 0.5 mm up
  (from 0.5 mm 41 / 62 % is caught; from 1 mm 95 / 97 %, from 2 and 3 mm all).
- **What is still short:** the far blank's slow lanes (x ≈ −15 and +12 on the coarse mesh, x 15–30 on the medium),
  which lie behind the holes that pass the least (the distributor's flows still spread with a CoV of 14–17 %: on
  the coarse mesh the middle four holes, which the jet's edges still reach past the pin, pass about 1.4 times the
  flow of those at |x| 10–30, against 1.6–1.7 times as drawn). The sheet is also thinner than PR 339's at the
  plate: 2.0–2.1 m/s at 1 mm up and 1.7–1.8 m/s at 5 mm over the blanks (as drawn 2.2–2.5 and 2.2–2.4), so
  "2.5 m/s at 3 mm" holds at about 3 mm only.
- **Pressure:** the feed's static pressure at the fitting is 2.17 / 2.19 kPa over the port ends (total 3.61 /
  3.64 kPa), 1.89 / 1.95 kPa over the box: about 0.65 kPa more than as drawn on the same mesh, from the strip
  (0.33 kPa) and the narrower feed bore (Ø6.6 against Ø7: 41.9 against 37.2 m/s). The plenum sits at 1.83–1.96 kPa
  (medium 1.87–2.16). The collector is as before (ports 42.3 / 43.7 and 42.9 / 43.1 L/min, baffle CoV 7 %).
- No end-fed tee was needed: the pin removes the center bump.

**Coarse against medium.** The medium mesh confirms the coarse: the plate's and the blanks' means agree within
0.05 m/s, the blanks' shares within 6 points (the far blank 68 against 74 %), the shear's peaks within 0.01 Pa,
the feed's pressure within 60 Pa; the fume caught rises from 84 to 90 % (as it rose with each mesh as drawn),
and the slot exit evens further (CoV 13 to 7 %). One thing differs: on the medium mesh the feed's jet leaves the
pin unevenly (the hole at x −6 passes 3.1 L/min, its mirror at +6 2.3), so the slot exit runs 2.7–3.0 m/s left of
center and 2.6 m/s from x 8 to 40, and the far blank's slow lane moves from both sides of center to x 15–30. That is
the pin's unsteady wake caught in a steady run; in the machine it would wander. No fine mesh was run.

**The fine mesh** (1,484,313 cells, 500 iterations from the as-drawn fine solution, the last 250 averaged) agrees on
the plate and the gas path: the plate averages 2.85 m/s, the near and middle blanks are at 2.5 m/s or more over 100
and 99 % of their area, the shear peaks at 0.106 Pa over the blanks and 0.154 Pa over the plate (0.7 % of the plate
over 0.118 Pa), the slot exit's CoV is 8 % (5 % in a 4 mm average), the ports split 43.0 / 43.0 L/min and the
baffle's CoV is 7 %; 93 % of the fume is caught and 0.4 % escapes. The feed needs 1.97 kPa static at the fitting
(3.42 total), 0.2 kPa less than on the coarser meshes. **The far blank is slower on it:** a mean of 2.51 m/s and
2.11 at the slowest, so 46 % of its area is at 2.5 m/s or more (82 % of the three blanks). Its mean is 2.51–2.61 m/s
on all three meshes, right at the threshold, so its share swings with the mesh; read the far blank as running at
about 2.5 m/s, 0.1–0.15 m/s under PR 339's uniform slot.

**Risks that remain:**

1. **The strip's resistance** is a correlation's (±20 %), and it sets how even the slot is. Measure the stack's
   pressure drop at 86 L/min on the bench (a manometer across a 120 × 4 test channel) before the nozzle is built,
   and keep it within 250–400 Pa.
2. **The strip must fill the channel's height.** At 300 Pa a gap over it bypasses gas as a jet: about 0.3 L/min
   through a 0.05 mm gap along its 120 mm, but about a fifth of the flow through 0.2 mm. Size it to the channel
   (4.00 ± 0.05 with the base plate on) and seal its top edge, or press it between the base plate and the ceiling.
3. **Its turbulence is set by hand** (5 %, 0.5 mm). If the stack let through more, the sheet would spread and slow
   as in the strip-only run (2.50 m/s over the plate). A hot-wire or Pitot traverse at the slot exit on the bench
   would settle it.
4. **The pin** needs a press fit in a 2 mm wall: ream to H7 and add a retaining compound so it neither walks nor
   leaks round its hole. Its loads are tiny (the jet's drag about 0.04 N).
5. **The far blank** (46–74 % at 2.5 m/s or more; 46 % on the fine mesh): more resistance in the strip (four or five screens, 400–500 Pa)
   would even the holes' lanes further, and about 97 L/min would lift the far blank's slowest point (coarse; about 102 L/min on
   the fine mesh) to 2.5 m/s at the cost of more shear (speeds scale with the flow, shear roughly as its 1.5–1.8 power: about
   0.17–0.18 Pa at the plate's peak). Neither was run.
6. **Steady RANS on three meshes (the pin's wake settles differently on each, which moves the far blank), no hose
   or tee losses.** The feed needs 2.0–2.2 kPa static at the fitting plus the tube's loss; check that the regulator and the
   flow controller give 86 L/min against it.

## 6. What this does not do

- No hose, tee or main losses (the ports are at 0 Pa); the real split would lean to the right branch.
- Steady RANS with averaged iterates. The jets in the channel are unsteady; a transient (or LES) run would place the
  streaks better, but would not remove them.
- A plug flow at the fitting's face (no developed tube profile), the bed flush at the start of a build, no heat,
  no powder.
- F1 and the first two strip runs only on the coarse mesh; fix 2 on all three meshes.
- The screen strip is a Darcy–Forchheimer zone from a correlation (Armour & Cannon; Wieghardt's gives 17 % less),
  isotropic (it resists flow along x inside the strip as much as through it, where a real stack with spacers
  lets some run along between its layers), and its turbulence is set by hand (k and ω held at 5 % and 0.5 mm).
- The deflector pin has about 5 cells across it on the coarse mesh, 8 on the medium and 10 on the fine, so its wake
  is coarse.
- The fine mesh ran 260 iterations (the last 130 averaged) against 500 and 800 on the others.
- `--bed d40` rebuilds the round-3 Ø40 model from the current CAD (the Ø40 window at `P["win_c"]["box"]`, the
  X-LSM100B envelope at `P["rc_*"]`, the Ø40 parts from `build(bed="d40")`); round 3's exact geometry needs CAD 555a01d.

## Re-run

```
# geometry at CAD fe33e78 (ft_model.py as committed there; ~3 min)
/tmp/venv/bin/python desktop-lpbf/fast-track/analysis/cfd/geom.py --state FT-1 --out /tmp/t3cfd/geom/t3
# cases (86 L/min); coarse 800 iterations from rest, the last 300 averaged
MC="/tmp/venv/bin/python desktop-lpbf/fast-track/analysis/cfd/make_case.py --geom /tmp/t3cfd/geom/t3 --model sst --bed t3 --nozzle-lpm 86"
RC="bash desktop-lpbf/fast-track/analysis/cfd/run_case.sh"
$MC --res coarse --iters 800 --avg-iters 300 --out /tmp/t3cfd/coarse && MEM=4g $RC /tmp/t3cfd/coarse mesh solve
# medium: 500 iterations from the coarse solution, the last 250; fine: 260 from the coarse, the last 130
$MC --res medium --iters 500 --avg-iters 250 --out /tmp/t3cfd/medium && MEM=6g $RC /tmp/t3cfd/medium mesh mapfrom /tmp/t3cfd/coarse solve
$MC --res fine --iters 260 --avg-iters 130 --out /tmp/t3cfd/fine && MEM=6g $RC /tmp/t3cfd/fine mesh mapfrom /tmp/t3cfd/coarse solve
# F1: set the six keys in T3 (§5), geom.py --out /tmp/t3cfd/geom/t3fix, then the coarse case with
#   --iters 500 --avg-iters 250, mesh, mapfrom /tmp/t3cfd/coarse, solve
# the porous strip: the coarse case copied (constant, system, and 0 from its iteration 800), a cellZone 'strip'
#   (topoSet: boxToCell (-0.0605 -0.033 0.0015) (0.0605 -0.030 0.0065), then setToCellZone), constant/fvOptions
#   with an explicitPorositySource, DarcyForchheimer d (1.5e9 1.5e9 1.5e9), f (0 0 0); endTime 500, the avg
#   function object from 250; then run_case.sh /tmp/t3cfd/strip solve
# the damped strip: /tmp/t3cfd/strip2, the same from the strip's iteration 500, plus a scalarFixedValueConstraint
#   on the cellZone strip (fieldValues { k 0.034; omega 700; }) in constant/fvOptions; endTime 300, avg from 150
# (geom.py at 2a60f90 builds the as-drawn geometry above from ft_model.py at fe33e78; from this commit on it takes
#  MK-27 as build() draws it)
# fix 2 (§5), on the CAD as committed here: make_case writes the strip's cellZone, its fvOptions (DarcyForchheimer
#   from the screens, k and omega held) and an empty mapFieldsDict (mapfrom then maps the cells only, as the patches
#   differ from the as-drawn meshes'); stripfit scales d and f to the meshed zone's depth before the solve
/tmp/venv/bin/python desktop-lpbf/fast-track/analysis/cfd/geom.py --state FT-1 --out /tmp/t3cfd/geom/t3pin
MC2="/tmp/venv/bin/python desktop-lpbf/fast-track/analysis/cfd/make_case.py --geom /tmp/t3cfd/geom/t3pin --model sst --bed t3 --iters 500 --avg-iters 250"
SF="/tmp/venv/bin/python desktop-lpbf/fast-track/analysis/cfd/post_t3.py stripfit"
$MC2 --res coarse --out /tmp/t3cfd/pin_coarse && MEM=4g $RC /tmp/t3cfd/pin_coarse mesh && $SF /tmp/t3cfd/pin_coarse && MEM=4g $RC /tmp/t3cfd/pin_coarse mapfrom /tmp/t3cfd/coarse solve
$MC2 --res medium --out /tmp/t3cfd/pin_medium && MEM=6g $RC /tmp/t3cfd/pin_medium mesh && $SF /tmp/t3cfd/pin_medium && MEM=6g $RC /tmp/t3cfd/pin_medium mapfrom /tmp/t3cfd/medium solve
# fine (2026-12-09, 36 min: 8 min to mesh, 28 to solve on 4 cores, run_case.sh's --cpus=2 raised to 4 in a copy)
$MC2 --res fine --out /tmp/t3cfd/pin_fine && MEM=8g NP=4 $RC /tmp/t3cfd/pin_fine mesh && $SF /tmp/t3cfd/pin_fine && MEM=10g NP=4 $RC /tmp/t3cfd/pin_fine mapfrom /tmp/t3cfd/fine solve
# post (2-6 min a case)
P="/tmp/venv/bin/python desktop-lpbf/fast-track/analysis/cfd/post_t3.py"
for c in coarse medium fine; do $P metrics /tmp/t3cfd/$c --name $c; done
$P metrics /tmp/t3cfd/fix1b --name fix1_coarse
$P metrics /tmp/t3cfd/strip --name strip_coarse
$P metrics /tmp/t3cfd/strip2 --name strip_damped_coarse
$P metrics /tmp/t3cfd/pin_coarse --name fix2_coarse
$P metrics /tmp/t3cfd/pin_medium --name fix2_medium
$P metrics /tmp/t3cfd/pin_fine --name fix2_fine
$P study --names fix2_coarse fix2_medium fix2_fine --key mesh_study_fix2
$P study --names coarse medium fine
$P tables --names coarse medium fine fix1_coarse strip_coarse strip_damped_coarse --study
$P tables --names medium strip_damped_coarse fix2_coarse fix2_medium fix2_fine
$P figures --map fine strip_damped_coarse fix2_coarse fix2_medium --profile fine strip_damped_coarse fix2_coarse fix2_medium --study coarse medium fine --labels ...
```
