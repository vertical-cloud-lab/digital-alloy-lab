# Two-sided powder feed for one-pass recoating (issue 422)

Ronnie Guymon asked under the MRS talk recording (YouTube `eUNQRj4TdqA`, 2026-12-12) whether two feed volumes, one on
each side of the bed, would cut the recoat time, because the blade could then spread on every pass instead of going
back and forth. This folder answers that with numbers for FT-1's design as it stands on
`claude/desktop-lpbf-fast-track`: FT-1 with the three-bar (T3) plate or the Ø40 bed, and FT-1V with the Ø40. It uses
the Ø40 hopper and its dosing as fixed in #413, and the 300 W laser's settings. FT-0 has no recoater: a person spreads
single layers with a 48 mm bar for single tracks and pads, so the question starts at FT-1.

## Short answer

- **The return stroke only repositions.** ftctl runs it before the plate steps down, with the vibrator off, at the
  stage's top speed of 104 mm/s. The spread runs at 40 mm/s. So the return is 1.45 s of the T3 plate's 5.68 s
  recoat (26%), and 0.74 s of the Ø40's 3.42 s (22%). A one-pass layer saves that, about a quarter of the recoat, not
  half.
- **Most layers wait on plate heat, not on the recoat.** The plate has to shed each layer's heat before the next
  layer. With the block at its set point, that wait sets the layer time, and the recoat happens inside it. A one-pass
  layer only saves time when the block runs 20 K low or unheated and the plate absorbs little of the laser's energy.
  - Three-bar build: 0 to 0.15 h saved (0–9 min). At best that is 4.03 → 3.88 h.
  - Ø40 coupons: 0 to 0.07 h saved (0–4 min).
  - ftctl's own simulated builds agree: 2–9 min on the three-bar build and 0–1 min on the Ø40.
  - Whatever the heat does, the most a build can save is its layer count times the return: 8.8 min on the three-bar
    build and 4.1 min on the Ø40.
- **DEM (§3): the direction doesn't change the layer.** Two layers in a row on PR 355's spreading model give the
  same second layer either way: about 11 µm of solid, 40% coverage, an Sa of 25 µm, and no short feed at the far
  edge with a full pile. But the return, as FT-1 runs it at the spread's height, drags 99% of the fresh layer's
  grains (median 0.5 mm) and takes 21% of it out of the middle. The next layer puts most of that back: the two-layer
  stack ends 4% thinner than two-sided. **Stepping the plate before the return** keeps layer 1 within 3% and matches
  two-sided, at no cost in time or hardware. Alternating the direction does even out the two ends of a stroke (the
  stack's CV along it is 0.25–0.29 against 0.41–0.43). On FT-1, though, those ends should mostly fall off the plate.
- **What a two-sided FT-1 needs.** The next dose has to land between the plate and the overflow, or the cord would
  push it into the overflow slot. So each side needs its own dose point and overflow slot, outboard of where they are
  today. The cord rides 12–17 mm behind the hopper's outlet, and whatever waits at an end during the scan has to clear
  the plate. Together these move the carriage's ends out ([`out/layout.md`](out/layout.md)):
  - **Ø40 bed:** 85 mm of travel for one hopper with a cord on each side. Both FT-1's X-LSM150B and FT-1V's X-LSM100B
    have that, as mounted.
  - **T3 plate:** 146–186 mm, against the X-LSM150B's 152.4. Only the doser-line layout fits (a doser line on each
    side and the cord alone on the carriage), and only with the stage re-centered, leaving 3 mm spare at each end. The
    hopper layouts need Zaber's X-LSM200B (203.2 mm, $3,136, 1–5 days), about 51 mm longer. Every T3 layout needs a
    longer well block (150–176 mm, today 136) with a wire-EDM'd overflow slot at each end.
- **Cost and lead time** (rounded to $500):
  - **Ø40:** under $500 in parts and 16–28 shop hours, about 2 weeks.
  - **T3:** $1,000–3,000 with the doser lines, or $3,500–5,000 with the longer stage, plus 20–35 shop hours. The
    block's outside EDM sets the lead time at 6–16 working days.
- **Commercial machines do it, for build rate.** SLM Solutions (now Nikon SLM Solutions) sells a patented
  bi-directional recoater on the SLM 280, and said in 2016 that spreading both ways cuts build time by 30%. Eplus3D's EP-M400S and EP-M450H
  recoat both ways too. Renishaw hides the recoat a different way (TEMPUS fires the lasers while the recoater moves)
  and says a recoat typically takes under 10 s a layer. On those machines the recoat is a large share of every
  layer. On FT-1 it mostly is not, because the small plate's heat sets the pace.
- **Recommendation: keep the one-sided recoat, and test stepping the plate before the return.** A two-sided recoat
  saves at most minutes a build and costs a new block, a second overflow, a new hopper or second dose point, ftctl
  changes and fresh dose calibration. On the T3 it also costs stage travel FT-1 does not have. The reorder is free and
  answers the one layer-quality point the DEM raises. Two-sided is a later upgrade. These would reopen it (§5):
  - FT-1 takes the doser line (#354). Its one-sided sequence adds 5–7 s a layer that a second line could hide inside
    the scan, worth 39–52 min on a three-bar build whenever the scan, not the heat, sets the pace.
  - Larger plates or cooler blocks make builds scan-paced.

  Nothing is drawn in the CAD, since it is not a clear, cheap win.

## 1. What the stroke does now

ftctl's layer loop ([`control/ftctl/supervisor.py`](../control/ftctl/supervisor.py) `build()`, lines 607–613;
[`control/README.md`](../control/README.md) §1.1) is:

1. Preflight.
2. **RECOAT_RETURN**: the hopper-blade goes back to the left park at `return_speed` (104 mm/s, the stage's maximum),
   vibrator off. It is skipped on the first layer.
3. **PLATE_STEP**: the plate drops 30 µm at 5 mm/s, then settles for 0.10 s.
4. **SPREAD**: the dose, then the stroke to the right park at 40 mm/s.
   - T3: the vibrator switches on at the left park, the stage starts 0.05 s later, and the brake comes on at 0.15 s.
   - Ø40 and Ø25: the hopper doses parked: a 0.11 s pulse, the brake, then 0.24 s while the heap under the slit
     chokes it (#413). The stroke then runs with the vibrator off.
5. Camera ('powder'), release, dwell if the plate is hot, scan, camera, dwell.

So the return lays no powder: it runs before the plate steps, with no dose and the vibrator off. It only brings the
hopper back to the dosing park. The fast-track README's design note ([§3.3](../README.md#33-the-powder-bed): "A
compliant blade copes with raised edges on the return") already allows for the cord touching the scanned layer on the
way back. The cord crosses that layer at the same height it spread it at, over any raised edges and the loose powder
around the parts. The DEM below shows what that does to the loose powder.

The parks come from the CAD ([`cad/ft_model.py`](../cad/ft_model.py) `T3["park"]`; ftctl `PARKS`):

- **T3:** the hopper parks at x −64 to dose (its outlet 8 mm outboard of the plate) and at +76.5 while lasing (the
  cord 1.5 mm into the overflow slot at x 58–63). That is a 140.5 mm stroke of the X-LSM150B's 152.4 mm.
- **Ø40:** −31.1 and +35.5, a 66.6 mm stroke.

## 2. The recoat's share of layer time

[`layer_time.py`](layer_time.py) times the recoat part by part with ftctl's own `trapezoid_time()` and Motion
settings, and adds the 0.5 s a layer of host overhead that [`process/README.md`](../process/README.md) §R3.3 allows.
It scales each build's scan list to the 300 W laser's set (IPG YLR-300-AC, L1v1 in
[`analysis/out/configurations`](../analysis/out/configurations/)): AlSi10Mg at 258 W and 1.25 m/s with a 101 µm hatch,
316L at 291 W and 1.25 m/s with a 72 µm hatch. Each layer's heat limit is A × E / P10: E is the laser energy a layer,
A the share the plate absorbs (0.30, 0.45 or 0.60), and P10 the absorbed power that holds the plate within +10 K. P10
comes from the repo's thermal FE ([issue 388's scaling](../../pareto/bed-recoater/sim/thermal/out/thermal_scaling.json)),
with the block at its set point, 20 K low, or unheated. A layer is the longer of scan + recoat and that limit. The full
table is [`out/layer_time.md`](out/layer_time.md).

**Per layer (s):**

| | T3 plate, three tensile bars (366 layers) | Ø40, first coupons (333 layers) |
|---|---:|---:|
| Stroke (mm) | 140.5 | 66.6 |
| Return at 104 mm/s | **1.45** | **0.74** |
| Plate step and settle | 0.12 | 0.12 |
| Dose | 0.05 (moving pulse's lead) | 0.35 (parked pulse and choke) |
| Spread at 40 mm/s | 3.55 | 1.70 |
| Host overhead | 0.50 | 0.50 |
| **Recoat, one-sided** | **5.68** | **3.42** |
| **Recoat, two-sided** (no return) | **4.23** | **2.68** |
| Scan, AlSi10Mg / 316L | 33.9 / 47.2 | 3.4 / 4.6 |
| Heat limit, block at set point, A 0.30–0.60: AlSi10Mg / 316L | 55–110 / 87–175 | 15–31 / 25–49 |
| Heat limit, block 20 K low | 31–61 / 49–97 | 8–17 / 13–27 |
| Heat limit, block unheated | 21–41 / 33–65 | 5–11 / 9–17 |

**Per build (h):**

| Build | Alloy | Plate heat, A | Layer, one-sided → two-sided (s) | Build, one-sided → two-sided (h) | Saved |
|---|---|---|---|---|---:|
| Three bars | AlSi10Mg | set point, 0.30 / 0.45 / 0.60 | 54.9 / 82.3 / 109.8, unchanged | 5.58 / 8.37 / 11.16, unchanged | 0 |
| Three bars | AlSi10Mg | 20 K low, 0.30 | 39.6 → 38.2 | 4.03 → 3.88 | 9 min |
| Three bars | AlSi10Mg | 20 K low, 0.45 / 0.60 | 45.9 / 61.1, unchanged | 4.66 / 6.22 | 0 |
| Three bars | AlSi10Mg | unheated, 0.30 / 0.45 | 39.6 → 38.2 | 4.03 → 3.88 | 9 min |
| Three bars | AlSi10Mg | unheated, 0.60 | 41.1, unchanged | 4.18 | 0 |
| Three bars | 316L | set point, 0.30–0.60 | 87–175, unchanged | 8.89–17.77 | 0 |
| Three bars | 316L | 20 K low 0.30; unheated 0.30 / 0.45 | 52.9 → 51.4 | 5.38 → 5.23 | 9 min |
| Three bars | 316L | 20 K low 0.45 / 0.60; unheated 0.60 | 65–97, unchanged | 6.65–9.90 | 0 |
| Ø40 coupons | AlSi10Mg | set point, 0.30–0.60 | 15.4–30.9, unchanged | 1.43–2.86 | 0 |
| Ø40 coupons | AlSi10Mg | 20 K low, 0.30–0.60; unheated, 0.45 / 0.60 | 8.1–16.8, unchanged | 0.75–1.56 | 0 |
| Ø40 coupons | AlSi10Mg | unheated, 0.30 | 6.8 → 6.0 | 0.63 → 0.56 | 4 min |
| Ø40 coupons | 316L | every case | 8.6–49.2, unchanged | 0.79–4.55 | 0 |
| Ø25 sleeve | AlSi10Mg, 316L | 5 of 18 cases: 20 K low at 0.30, or unheated | 4.3–4.6 → 3.6–4.1 | 0.40–0.43 → 0.33–0.38 | 1–4 min |

Across all 18 cases per build, the three-bar build is paced by scan + recoat in 6 and the Ø40 in 1. In the rest the
plate's heat sets the layer, and the recoat time is hidden in the wait.

**ftctl's simulated build** ([`out/layer_time.md`](out/layer_time.md), last table) runs the supervisor and simulated
machine as they are, then again with the return skipped and the parks swapped every layer (`TwoSided` in
`layer_time.py`). Its thermal model is the supervisor's lumped one with a +5 K band, so it checks the mechanism by
another route rather than reproducing the same numbers:

- three-bar build, block at set point, A 0.30–0.60: 5.92–10.24 h one-sided, 5.88–10.18 h two-sided, 2.4–3.9 min
  saved;
- three-bar build, block 20 K low: 4.03 → 3.88 h at A 0.30 (9.1 min), 1.9–2.5 min at A 0.45–0.60;
- Ø40, FT-1 and FT-1V alike: 0.1–1.2 min.

It saves a little even when heat paces the build, because ftctl checks the dwell before the scan. The plate cools
during the recoat, so a shorter recoat lengthens the dwell by most, not all, of the time it saves.

**With FT-1's planned doser line** (#354, [`../../doser-line.md`](../../doser-line.md)): one-sided, the line can only
be laid after the return, because a return over a line laid earlier would push it off the block. The doser's weighing,
moves and 2.6 s line add 5–7 s a layer, for a 10.6–12.6 s recoat on the T3. Two-sided, with a doser line on each side,
the cord already sits outboard of the next line when the scan starts, so the line is laid during the scan. The recoat
is then the step and the spread, 4.2 s, and the saving is 39–52 min of a three-bar build when the scan paces it (20 K
low or unheated, A 0.30–0.45), 0–4 min otherwise ([`out/layer_time.md`](out/layer_time.md), doser table).

## 3. DEM: two layers in a row

[`recoat_dem.py`](recoat_dem.py) runs PR 355's spreading model unchanged, imported from
[`desktop-lpbf/analysis/powder/`](../../analysis/powder/) (`deposit/dem.py`, `deposit/spread_dem.py`, `dem_spread.py`):

- LAMMPS GRANULAR with JKR cohesion (1 mJ/m²) and a modulus softened to 1 MPa for speed;
- the measured AlSi10Mg sizes (20–75 µm, D50 37 µm) in a 0.40 mm wide periodic strip;
- the rough floor: 30 µm bumps over 35% of it, 10 µm proud;
- the 3 mm silicone cord at 40 mm/s over a 40 µm gap.

It spreads two layers in a row over a 4.8 mm stroke (x 2.6 to 7.4 mm) and deletes what passes a stroke's end, as the
overflow slot would. Four sequences:

| Run | Layer 1 | Between the layers | Layer 2 |
|---|---|---|---|
| one-sided, as FT-1 runs it | spread +X | the return −X at 104 mm/s at layer 1's height, then the 40 µm step | spread +X from a new pile |
| one-sided, stepped first | spread +X | the 40 µm step, then the return | spread +X from a new pile |
| two-sided | spread +X | the 40 µm step | spread −X from a new pile at the far end |
| control | spread +X | the run restarted, the cord held still as long as a return takes | none |

The piles are 1 mm² a unit width, PR 355's standard, which reaches the far edge with plenty to spare. Its layer 2 runs
twice, from two different draws of the pile. Two smaller piles, 0.1 and 0.05 mm², run short before the far edge. The
measures are PR 355's, over the middle of a stroke (from 1.2 mm after its start to 0.6 mm before its end): packing, the
solid laid (solid volume per area, µm), coverage, holes (the share of the floor more than D50/2 from any grain, so gaps
wider than D50) and Sa of the top surface. The short feed at the far edge is the solid laid in a stroke's last 0.6 mm
over the zone's mean. The two directions are compared on both layers over x 3.8–6.2 mm, which sits inside both
strokes' zones.

**Layer 1 reproduces PR 355.** With the 1 mm² pile, layer 1 has packing 0.20, 10.9 µm of solid, 41% coverage and an
Sa of 20.3 µm. PR 355's cord at the same gap gave 0.22, 12.1 µm, 44% and 21.2 µm.

**The return, as FT-1 runs it, drags the fresh layer.** "Moved" counts grains that moved more than D50/2 (18.5 µm):

| Pile (mm² a unit width) | Layer 1 as spread: solid (µm), coverage | After the return at layer 1's height | After the return with the plate stepped first | Control: restarted, cord held still |
|---|---|---|---|---|
| 1 | 10.9, 41% | 8.6 (−21%), 35%; 99% of grains moved, median 0.53 mm | 10.6 (−3%), 41%; 52% moved, median 22 µm | 10.9, 41%; 0.6% moved |
| 0.1 | 6.2, 23% | 4.0 (−35%), 17%; 95% moved, median 0.41 mm | 4.8 (−22%), 20%; 43% moved, median 10 µm | 6.2, 23%; 3% moved |
| 0.05 | 3.7, 14% | 2.2 (−42%), 9%; 93% moved, median 0.26 mm | 3.4 (−9%), 13%; 19% moved, median 0 | 3.7, 14%; 2% moved |

At the height it spread the layer, the returning cord shifts nearly every grain about half a millimeter back toward
the dose end. It takes a fifth to two-fifths of the solid out of the measured zone and smooths the top (Sa 20.3 →
15.6 µm with the 1 mm² pile). The control, restarted with the cord still, moves under 3% of the grains by D50/2, so
this is the return's doing, not the restart's. Stepping the plate before the return leaves layer 1 within 3–22% of
itself: the cord still clips the tallest grains, but the median grain moves 22 µm or less.

The DEM's soft contact (1 MPa) lets a spread layer spring back above the gap, and that is what the return clips here.
The cord feels nearly the same upward push on the return as on the spread (1.4 against 1.7 N/m with the 1 mm² pile),
so it rides on the layer rather than over it. The real machine gets to the same place by another route. Issue 388's
FEA and DEM put the cord and its carrier about 18–20 µm above the set gap while the pile pushes on them during a
spread, so the cord lays the layer up to two-thirds of a 30 µm layer thicker than set
([issue 388's study](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/pareto-bed-recoater-20261212/desktop-lpbf/pareto/bed-recoater/README.md)).
The return, at the same set height with no pile, then runs into the top of that layer. How hard it drags real grains
depends on the silicone's grip and the grains' stiffness, which this DEM softens. On a scanned layer, the parts' tops
have shrunk below the powder, so the cord mostly meets loose powder, raised edges and spatter.

**Layer 2: the same layer either way, a slightly thicker and more even stack two-sided**
([`out/dem/summary.md`](out/dem/summary.md); every run in [`out/dem/table.md`](out/dem/table.md)). With the 1 mm² pile,
where two pile draws give a range:

| Run | Layer 1 before layer 2: solid (µm) | Layer 2: solid (µm), coverage, Sa (µm) | Layer 2's far edge ÷ its zone | Both layers, x 3.8–6.2: solid (µm), coverage, holes | Both layers along the whole stroke: CV |
|---|---:|---|---:|---|---:|
| one-sided, as FT-1 runs it (2 draws) | 8.6 | 10.9 (10.8–10.9), 39–40%, 24.7 | 1.57 (1.40–1.74) | 16.3 (16.1–16.5), 56%, 7% | 0.41–0.42 |
| one-sided, plate stepped before the return (1 draw) | 10.6 | 10.8, 40%, 25.9 | 1.02 | 17.1, 58%, 5% | 0.43 |
| two-sided (2 draws) | 10.9 | 11.1 (10.8–11.5), 40%, 24.6 | 1.09 (1.05–1.13) | 16.9 (16.8–17.0), 59%, 6% | 0.25–0.29 |

- **Layer 2 itself is the same in every run**: about 11 µm of solid, 40% coverage and an Sa of 25 µm, within the
  scatter between pile draws. Its density and roughness don't depend on the direction.
- **Both layers in the middle of the stroke:** 16.3 µm one-sided against 16.9 two-sided, about 4% less. The return
  took 2.3 µm of layer 1 out of the middle, and layer 2 put back most of it but not all. Layer 2 lays extra where the
  return scraped layer 1, which is why its far edge runs 40–74% above its zone one-sided. Stepping the plate first
  gives 17.1 µm, the same as two-sided.
- **Along the whole stroke, two-sided is more even** (CV 0.25–0.29 against 0.41–0.43). Every stroke lays little in
  its first 0.6 mm (layer 1: 2.8 µm in its first mm against 11.8 in the middle) and a bit extra where it stops.
  Alternating the direction puts the thin start of one layer over the thick end of the other. This is the "sweep both
  ways to even the layer" effect Sterling guessed at, but on FT-1 it should mostly fall off the plate. FT-1's strokes
  start 8 mm before the plate, so the pile is already moving when it reaches the plate's edge, and they stop 3.5 mm
  past the plate, over the overflow slot. Away from the ends, the 0.6 mm blocks of the two-layer stack scatter alike
  in all three runs.
- **Short feed at the far edge:** none with the 1 mm² pile, in any run. With the piles that run short, the
  two-sided stroke ran shorter at its far edge (0.27 and 0.84 of its zone, against 0.88–1.20 one-sided). The one-sided
  return had dragged some of layer 1 back to the start, where layer 2's pile picked it up. FT-1 doses about 2× a layer
  on purpose, so its piles are the 1 mm² kind.
- **The small piles** (one run each) scatter more than these differences: their two-layer stacks in the middle are
  7.2 / 7.9 / 11.2 µm (0.05 mm²: one-sided, stepped first, two-sided) and 9.1 / 11.0 / 9.1 µm (0.1 mm²).

![Two layers in a row, 1 mm² pile](out/dem/dem_profile_p1_a.png)

*Solid laid along the 4.8 mm stroke, 1 mm² pile, first pile draw. Top: layer 1, and layer 1 after each kind of return.
Middle: layer 2 in each run. Bottom: both layers. Gray: x 3.8–6.2 mm, where the two directions are compared.*

**What the DEM says for FT-1:** the direction doesn't change the layer. The return, as FT-1 runs it, disturbs the
loose powder it crosses and leaves the two-layer stack about 4% thinner. Stepping the plate before the return avoids
that for free, with no hardware and no time. It is worth a look at commissioning: photograph a spread layer under the
raking lights before and after a return, both ways.

## 4. The two-sided option

### 4.1 Where the dose and the overflow go

A one-sided layer doses at one end and overflows at the other. A two-sided layer has to do both at each end, in the
right order: from the plate outward, first the land where the next dose falls, then the overflow slot. If the slot sat
between the plate and the dose, as it would if today's +x slot (x 58–63) were kept and a dose added beyond it, the
cord would push the next dose straight into the slot. The cord also rides 12 mm (Ø40) or 17 mm (T3) behind the
hopper's outlet, so it has to start a stroke at least that far outboard of the dose. Together these push each end of
the carriage's travel out. While the laser scans, the carriage waits at one end, so everything on it has to clear the
plate there. Today's right park leaves the cord 2 mm off the plate's edge and the hopper's wall 5.5 mm off it.
[`layout.py`](layout.py) applies these rules to five layouts, each mirrored about the plate's center
([`out/layout.md`](out/layout.md)):

| Bed | Layout | Carriage travel (mm) | Well block (mm) | Fits |
|---|---|---:|---:|---|
| T3 | one-sided, as drawn | 140.5 | 136 | X-LSM150B as mounted |
| T3 | B: one hopper with a cord each side of its outlet, a slot each side, the dose pulsed on the move | 167 | 150 | needs the X-LSM200B (14.6 mm short on the X-LSM150B) |
| T3 | C: the cord alone on a symmetric carrier, #354's doser line on a fixed bridge each side, a slot each side | 146 | 152 | X-LSM150B re-centered (3.2 mm spare each end) |
| T3 | D: one hopper with a cord each side, no overflow (the excess rides between the cords) | 153 | 163 | 0.6 mm short on the X-LSM150B |
| T3 | E: two hoppers, one each side of a single cord, a slot each side | 186 | 176 | needs the X-LSM200B (8.6 mm spare each end) |
| Ø40 | one-sided, as drawn | 66.6 | 80 | both stages as mounted |
| Ø40 | B | 85 | 82 | X-LSM150B and X-LSM100B as mounted |
| Ø40 | D | 71 | 81 | both, as mounted |
| Ø40 | E | 94 | 98 | X-LSM150B as mounted; X-LSM100B re-centered (3.8 mm spare) |

E is the longest. At the end of each stroke, the hopper that doses the next stroke is the inboard one, so its body
has to clear the plate during the scan, and its outlet then drops the dose 20 mm (T3) or 15 mm (Ø40) outboard of the
plate.

D is not viable as it stands. The T3's pulse lays about 2× a layer's powder by design (ftctl `DOSE_S`, from #355's
DEM), so that the far edge gets enough. With no overflow, the surplus would pile up between the cords by about a
layer's worth every layer. D would need the dose trimmed to what the layer uses, with feedback, which is the doser
line's job (C). That leaves C on the T3 and B on the Ø40.

### 4.2 What changes

- **A second hopper, its vibrator or its shutter.**
  - B (one hopper, two cords): no second hopper or vibrator. It needs a second cord and clamp on the hopper's other
    wall (MK-08c or MK-28c, 4.9–7.2 shop hours) and walls re-cut to take the clamp. The vibrator pulses at the start
    of each stroke, in either direction. The Ø40's dose changes from parked-and-choked (#413) to a pulse on the move,
    as the T3 doses today. That needs a new dose calibration, since #413 calibrated the parked dose only. A 316L build
    on the Ø40 still needs the M3s shutter.
  - E (two hoppers): a second hopper (MK-08a/b or MK-28a/b, 2–3 hours of SendCutSend parts) and a second
    QFF-130DHVZ-12290 vibrator. It also needs a ninth relay output: the relay interface (P-03) has eight relays, and
    ARGON, ARGON_LOW, VENT, TRACE_SAMPLE, VIBRATOR, HEAT_EN, LEDS and BEACON use them all. A 316L build on the Ø40
    would need a second M3s shutter. The carriage carries twice the hoppers and powder (the T3's holds ~164 g), and
    issue 388's blade-carrier FEA (16.8 µm/N of lift on the T3) would need re-running for the wider carrier.
  - C (doser lines): a second doser line (~$1,000, #354's estimate), with two more NEMA 11 drivers, a load cell and
    its own bridge and post. The hopper comes off the carriage, as in #363's drawing of the upgrade. The cord's
    carrier is made symmetric, the cord under the carriage's center, so its arm clears the plate at both parks.
    #363's low arm runs from 19 mm behind the carriage's center to 8 mm ahead of it, for one direction only.
- **Blade wear on both edges.** The blade is a 3 mm round silicone cord, so it has no single edge to wear. In C and E
  one cord spreads both ways and wears on both sides. In B each cord spreads one way and sees half the spreading
  strokes. Today the cord also crosses the scanned layer on every return, so the number of passes over the part does
  not change. A crash notches a silicone lip up to 1.5 mm deep (Brenner et al. 2023,
  [doi:10.1007/s40964-023-00471-2](https://doi.org/10.1007/s40964-023-00471-2), via
  [issue 388's study](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/pareto-bed-recoater-20261212/desktop-lpbf/pareto/bed-recoater/README.md)),
  so the cord is a wear part either way: keep spare lengths. A ground steel blade would need both edges ground; the
  cord doesn't care. Blade wear is not a reason against two-sided.
- **Gas flow against the spreading direction.** FT-1's gas crosses the plate along +y: from the slot nozzle at the
  front to the collector at the back (T3: 120 × 4 mm slot, 125 × 6 mm collector; Ø40: 45 × 4 mm). The cord moves
  along ±x, so both strokes run across the flow and neither spreads with or against it. What changes is where the
  hopper sits during the scan: after a −x stroke, it parks at the −x end. The T3 CFD
  ([`analysis/out/cfd/ft1t3.md`](../analysis/out/cfd/ft1t3.md)) drew the hopper at its dosing park, x −64, where its
  body reaches 7 mm over the plate. Every two-sided −x park keeps the carriage 5 mm or more off the plate, so the
  flow should be no worse. That is a reading, not a re-run.
- **Monitoring.** The −x raking light (MON2, 15° above the plate, through the box's left wall) lights the layer
  camera's 'powder' photo, taken right after the spread. Today the carriage is at the +x end then. Two-sided, it is
  at the −x end after every other spread, right in that light's path. A 15° ray aimed at the plate's center passes
  20 mm above the plate 73 mm out from the center, so even C's cord carrier (its arm at z 24–32) shades most of the
  plate, and the T3's 95 mm hopper shades all of it. Every other photo would keep only the −y light, which reaches
  67% of the T3 blanks ([`cad/README.md`](../cad/README.md)), unless MON2 moves.
- **Space inside the chamber.**
  - The 306 mm deck leaves 48 mm to the box's walls along x, and the X-LSM150B's base sits 8 mm inside it at each end
    ([`cad/README.md`](../cad/README.md)).
  - T3 layout C moves the stage 6 mm along x, to center its travel on the plate: new deck holes, or a new MK-01
    (5.2–6.8 shop hours).
  - The X-LSM200B should be about 51 mm longer, as the X-LSM150B is 50.8 mm longer than the X-LSM100B (290 against
    239.2 mm, both from Zaber's STEP files); not read from its own drawing. The deck would grow to ~357 mm, leaving
    ~22 mm to each wall. The stage shield (MK-12), the glands and MON2's port at the box ends would all need
    checking.
  - FT-1V's cube: layout B fits the X-LSM100B's travel as mounted (−45.8 to +55.8), but its −x park, at −42.5, is
    11 mm further out than today's −31.1. Not clash-checked against the 245 mm cassette.
- **The Ø40 block.** Its four heaters go in from the −x face at y ±15 and ±30 (`P["blk_heaters"]`), 20 mm deep. A −x
  overflow slot spanning y ±22 cuts through the two at ±15, so a two-sided Ø40 block moves them, for example to the
  ±y faces as on the T3 block.
- **ftctl.** Alternate the spread direction: skip the return and swap the parks each layer, as `TwoSided` in
  `layer_time.py` does. Dose at either end. The closed-loop re-spread, today a return and a second forward stroke,
  becomes a stroke back the other way with its own dose. The state machine and the commissioning ladder's dose tests
  need doing for each direction.

### 4.3 Cost and lead time (rounded to $500)

| Option | Parts and outside work | Shop hours | Lead time |
|---|---|---:|---|
| Ø40, B (one hopper, two cords) | under $500: a new Ø40 block, 82 mm, with a slot each side and its −x heaters moved (MK-03); a second overflow cup (MK-16); a second cord clamp (MK-08c); re-cut hopper walls (MK-08a/b) | 16–28 (MK-03 5.4–13.0, MK-16 3.5–5.0, MK-08c 4.9–7.2, MK-08a/b 2.2–2.4) | ~2 weeks |
| Ø40, E (two hoppers) | under $500: as B with a 98 mm block, a second hopper, vibrator and relay instead of the second clamp | 12–22 | ~2 weeks |
| T3, C (a doser line each side) | $1,000–3,000: the second doser line, ~$1,000; a T3 block 152 mm long with a slot each end (MK-24; wire EDM $500–1,500 with the second slot); a second overflow cup (MK-30); the cord's symmetric carrier | 20–35 (MK-24 7.3–10.7, MK-30 3.5–5.0, the deck's holes or MK-01 5.2–6.8, the second doser's milled parts) | the EDM, 6–16 working days |
| T3, B or E (X-LSM200B) | $3,500–5,000: the X-LSM200B, $3,136 if it replaces an X-LSM150B already bought (bought instead of it, it is $132 more); the block and cup as in C, 150–176 mm long; a longer deck and shield | 20–30 | the stage 1–5 days; the EDM 6–16 working days |

If the choice were made before the T3 block is cut, a block with two slots would cost only its second slot more,
about $500.

The shop hours are fab's ([`fab/out/hours.md`](../fab/out/hours.md)) for the parts made again. EDM is
[`parts.csv`](../parts.csv) F1e, plus 39% for a second slot as fab estimates. Prices are from parts.csv and Zaber's page
of 2026-12-12. Not included: re-running the CAD's clash checks, the CFD and the blade FEA, and a commissioning day per
direction.

### 4.4 What commercial machines do

- **SLM Solutions (now Nikon SLM Solutions), SLM 280.** A patented bi-directional recoater that "deposits powder without returning to a
  home position" ([SLM 280 2.0 page](https://nikon-slm-solutions.com/slm-systems/slm280-2-0/)). At the SLM 280HL's
  launch in 2016 the company said: "By laying fresh powder on the build plate in both directions, as opposed to
  coating in one direction and then returning to a 'home' position, build times can be reduced by 30%"
  ([Modern Machine Shop, 2016](https://mmsonline.com/products/metal-additive-manufacturing-system-increases-build-speeds)).
  These are vendor claims, not independent tests.
- **Eplus3D.** The EP-M450H: "Bi-directional powder re-coating method leads to reduced re-coating time"
  ([3D Printing Industry](https://3dprintingindustry.com/news/eplus3d-launches-new-large-format-ep-m450h-3d-printer-technical-specifications-and-pricing-202713/)).
  The EP-M400S pairs a top-feeding hopper with bi-directional recoating, "reducing dosing time by up to 30%"
  ([Metal AM](https://www.metal-am.com/?p=97365)).
- **Renishaw** keeps the recoat and fires the lasers while it runs instead (TEMPUS). It says that in conventional
  L-PBF "the laser will stop firing while the recoater adds a new layer", and that recoating "typically takes under
  ten seconds per layer". TEMPUS saves up to 9 s a layer and up to 50% of a build
  ([introduction](https://renishaw.com/en/an-introduction-to-tempus-technology-for-additive-manufacturing--48487),
  [release](https://www.renishaw.com/en/new-renishaw-technology-cuts-additive-manufacturing-build-times-by-up-to-50--48447)).
  FT-1 can't do this: its hopper crosses the whole scan field, and the field is the plate.
- **Research rigs.** A 2025 selection framework for blade recoaters weighs blade count, uni- or bi-directional
  motion, layer thickness, recoating time and powder waste, and picks a dual-blade bi-directional recoater for its own
  L-PBF apparatus, tested with resin-coated sand
  ([doi:10.1007/s44245-025-00118-2](https://doi.org/10.1007/s44245-025-00118-2); abstract only, the full text was not
  reachable).

These machines spread large plates with several lasers, where a 5–10 s recoat is a large share of a layer that the
scan, not the heat, paces. On FT-1 the recoat is 3.4–5.7 s, and the plate's heat paces most layers.

## 5. Recommendation

**Keep the one-sided recoat as drawn.** The reasons:

1. It saves little: at most 9 min of a 4–18 h three-bar build and 4 min of a Ø40 build, and nothing at all whenever
   the block runs at its set point.
2. It isn't cheap. Every layout needs a new well block with a second overflow slot, a second cup, a new hopper or
   dose point, ftctl changes and dose calibration in both directions. The T3 needs 146–186 mm of carriage travel
   against the X-LSM150B's 152.4 mm. With the carriage at the −x end after every other spread, those powder photos
   lose the −x raking light.
3. Neither FT-1's gas nor its blade needs it. Both stroke directions run across the gas flow, and the round cord
   wears the same either way.
4. The layer doesn't need it. In the DEM the second layer is the same either way. The one cost of the return it finds,
   a disturbed loose layer, goes away for free by stepping the plate first.

**One free change worth testing at commissioning:** step the plate before the return (`PLATE_STEP` before
`RECOAT_RETURN` in `supervisor.py build()`). It takes the same time and gives the return 30 µm of clearance over the
scanned layer. In the DEM it keeps the fresh layer within 3% instead of losing 21% of it, and the two-layer stack
matches two-sided. Left as a test, not changed in ftctl: check it with the layer camera and raking lights first.

**What would change that:**

- **FT-1 adopts the doser line (#354).** Its one-sided sequence adds 5–7 s a layer that a second line could hide in
  the scan: up to 39–52 min of a three-bar build, if the build is scan-paced. Layout C then fits the X-LSM150B
  re-centered, with no hopper on the carriage, though its cord carrier still shades the −x light. Decide it when the
  doser line is bought: at that point the second bridge, the longer block and the second slot cost least.
- **Builds become scan-paced.** A cooler block, a larger plate (PR 266's machine) or a faster laser set would make
  scan + recoat set the layer, and every second of return would count. Re-run `layer_time.py` with the new P10 or scan
  list.
- **A faster stage** would not. The spread's 40 mm/s is set by the powder, not the stage, so a faster stage only
  shortens the return. The X-LSQ075B's 280 mm/s takes the Ø40's return from 0.74 to 0.52 s
  ([`process/README.md`](../process/README.md) §R3.3), which makes two-sided worth even less.

## 6. Draft reply to Ronnie (for Sterling to post; not posted)

> Thanks, Ronnie, good question, so we ran the numbers. On our design the return trip is about a quarter of the
> recoat, not half: the blade spreads at 40 mm/s but comes back empty at the stage's top speed of 104 mm/s. That's
> 1.5 s of a 5.7 s recoat on the tensile-bar plate. And most of our layers are paced by heat, not motion: the small
> plate needs time to shed each layer's heat, and the recoat happens inside that wait. So spreading on both passes
> would save 0 to 9 minutes on a 4 to 18 hour build, and on the bigger plate it would need more stage travel than our
> recoater has. Big commercial machines do spread both ways (SLM Solutions has claimed 30% shorter builds), because
> there the recoat is a bigger share of each layer. On evening out the layer: in a powder simulation the layer comes
> out the same either way. Our empty return does drag the fresh powder a little, though, so we'll try lowering the
> plate before the return, which costs nothing. We'll revisit two-sided feeding if our builds become limited by scan
> time rather than heat.

## 7. Files and how to re-run

| File | What it is |
|---|---|
| [`layer_time.py`](layer_time.py) | The recoat part by part, the layer and build times one-sided against two-sided, the doser-line case, and ftctl's simulated builds both ways. `python layer_time.py` (~2 min); `--no-sim` reuses `out/ftctl_sim.csv`. |
| [`out/layer_time.md`](out/layer_time.md), [`.csv`](out/layer_time.csv), [`out/layer_time_doser.csv`](out/layer_time_doser.csv), [`out/ftctl_sim.csv`](out/ftctl_sim.csv) | Its tables |
| [`layout.py`](layout.py), [`out/layout.md`](out/layout.md) | Carriage travel and block length for each two-sided layout |
| [`recoat_dem.py`](recoat_dem.py), [`out/dem/`](out/dem/) | The two-layer DEM (§3): `DEPOSIT_WORK=/tmp/recoat-dem python recoat_dem.py drive --pile 1.0 --reps a b`, then `post` and `table`. Needs LAMMPS with GRANULAR (Ubuntu's `lammps` package, 10 Dec 2025) and `desktop-lpbf/analysis/powder/` on the path. |

## 8. Done and not done

**Done:**

- Read FT-1's layer sequence in ftctl and the design notes: the return only repositions.
- Timed the recoat part by part and every layer and build one-sided against two-sided at the 300 W laser's set, for
  the Ø40 coupons, the three-bar tensile build and the Ø25 sleeve, in 54 cases of alloy, plate heat and absorptivity,
  by hand and with ftctl's simulator (36 simulated builds). Added the case with FT-1's planned doser line.
- Ran a two-layer DEM on PR 355's setup: one-sided as FT-1 runs it, one-sided with the plate stepped before the return,
  and two-sided, for three pile sizes, with a restart control.
- Worked out five layouts for both beds (travel, block, fit on the stages), and what each changes: hopper, vibrator,
  shutter, relay, blade wear, gas, chamber space, monitoring, the Ø40 block's heaters, ftctl, cost and lead time.
  Found what commercial machines do, with sources.
- Recommendation, the open-items line in the fast-track README, and a draft reply for Ronnie.

**Not done:**

- No CAD for any two-sided layout (not a clear, cheap win), so no clash check, CFD or blade FEA with the carriage at
  the −x end.
- The DEM's layer 1 is loose powder only. The return in the real machine also crosses melted tracks, their raised
  edges and spatter, which the DEM has none of. It is two layers on a 0.4 mm strip with soft contacts and a rigid
  cord, not the steady state of many layers, and the small piles ran once each.
- The DEM uses PR 355's 40 µm gap, not FT-1's 30 µm layers.
- The moving-pulse dose a two-sided Ø40 needs is neither simulated nor calibrated.
- Stepping the plate before the return is not changed in ftctl; it is left as a commissioning test.
- The X-LSM200B's length is inferred from the series, not read from its drawing. The second doser line's price is
  #354's estimate, and the EDM's is parts.csv's range.
