# FT-1T3's gas with the manifolds in: the slot nozzle's feed and distributor, the collector's baffle and ports (CFD)

For PR 294 (FT-1T3, CAD fe33e78), 2026-12-09. PR 339 (`tensile-bars.md` §10.2) ran FT-1T3's cross-flow with a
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
  but leaves the slot exit as uneven (CoV 86 %) and puts more of the plate over 0.118 Pa (52 %). So `ft_model.py` is
  left as at fe33e78. A porous strip across the slot channel (not a key; a
  Darcy zone 3 mm thick, about 300 Pa at the channel's mean 3 m/s; coarse mesh) evens the exit to a CoV of
  20–24 %. With the turbulence that a real strip damps held low in it, the plate averages 3.01 m/s, 81 % of the
  blanks' area is at 2.5 m/s or more (92 / 85 / 68 % from the nozzle's side), the shear peaks at 0.20 Pa (10 % of
  the plate over 0.118 Pa) and 0.2 % of the fume escapes. What is still under 2.5 m/s lies beside the center
  streak that the feed's jet drives (§5).
- **What it needs** (outside T3's keys): something in the slot channel that spreads the jets (a porous strip or
  stacked fine screens across the channel), and something that keeps the feed's jet off the distributor (a deflector
  in the plenum in front of the feed bore, or the feed brought in at the plenum's end). The strip test in §5
  shows the first does most of the evening; both are needed. See §5.

![FT-1T3: horizontal gas speed 3 mm above the bed](ft1t3_speed_3mm.png)

*Horizontal gas speed 3 mm above the bed (fieldAverage means): as drawn (fine mesh), F1, the porous strip and the
strip with its turbulence damped (§5, coarse mesh). The three 104 × 13 blanks outlined, the plate dashed,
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
  - **The CAD's MK-27 solids are not valid solids.** At fe33e78, `build()` cuts each of the nozzle and the collector
    with one compound of overlapping tools, and each comes out as two solids with faces inside them; snappyHexMesh
    then meshes neither the feed nor the ports. `geom.py` rebuilds both from `t3_gas()` with one cut at a time. The
    same change in `ft_model.py` would fix the CAD's own parts (and their STEP).
  - Obstacles only: the feed tube, the two 1/2 in. exhaust branches, the tee and the 3/4 in. main, the carriage
    bracket and arm, the vibration motor, the hinges and the latch, all as `build()` draws them.
- **Boundary conditions.** Inlet: the boss's face at y -60, where the tube's bore meets the fitting, 86 L/min as a
  plug flow (37.2 m/s in the Ø7 bore). Outlets: the two port ends at x ±73.5 (`outlet_l`, `outlet_r`), both at 0 Pa.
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
a fix, and `ft_model.py` is unchanged. The reason no set of keys will do: the holes' jets have to be slow to merge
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

**What it needs (beyond the keys):**

1. **Spread the jets in the channel:** a porous strip across the slot channel, a few millimeters after the web (a
   sintered or fiber-metal strip, or a stack of fine stainless screens, sized for a few hundred pascals at the
   channel's mean 3 m/s), so the exit sees an even, slow flow. This is the standard way to make an even slot from a
   row of holes, and it costs little height. On the coarse mesh it takes the blanks from 47 to 81 % at 2.5 m/s or
   more, if it damps the jets' turbulence as screens and sintered strips do.
2. **Keep the feed's jet off the distributor:** an impingement plate (deflector) in the plenum in front of the feed
   bore, or the feed brought in at one end of the plenum (or at both, through a tee), so the plenum's pressure is set
   by its own flow and not by a 37 m/s jet.
3. Re-run this case with both, at the medium mesh, before the nozzle is made, with the strip's resistance and its
   effect on the turbulence taken from the chosen material's data.

## 6. What this does not do

- No hose, tee or main losses (the ports are at 0 Pa); the real split would lean to the right branch.
- Steady RANS with averaged iterates. The jets in the channel are unsteady; a transient (or LES) run would place the
  streaks better, but would not remove them.
- A plug flow at the fitting's face (no developed tube profile), the bed flush at the start of a build, no heat,
  no powder.
- F1 and the porous strips only on the coarse mesh; the strip is a Darcy zone, and the damped run sets its
  turbulence by hand.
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
# post (2-6 min a case)
P="/tmp/venv/bin/python desktop-lpbf/fast-track/analysis/cfd/post_t3.py"
for c in coarse medium fine; do $P metrics /tmp/t3cfd/$c --name $c; done
$P metrics /tmp/t3cfd/fix1b --name fix1_coarse
$P metrics /tmp/t3cfd/strip --name strip_coarse
$P metrics /tmp/t3cfd/strip2 --name strip_damped_coarse
$P study --names coarse medium fine
$P tables --names coarse medium fine fix1_coarse strip_coarse strip_damped_coarse --study
$P figures --map fine fix1_coarse strip_coarse strip_damped_coarse --profile coarse fine fix1_coarse strip_damped_coarse --study coarse medium fine --labels ...
```
