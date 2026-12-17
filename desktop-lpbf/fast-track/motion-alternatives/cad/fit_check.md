# CAD fit checks for options A and B (issue 483)

**Option A fits FT-1 with the Ø40 bed. Its three bridge pieces are drawn with holes, and nothing clashes at either
end of the stroke. The check turned up one new limit: the rod's offset puts a moment on the Thorlabs stage.**
B's ball-screw stage doesn't fit under the rod, but it fits beside the rod in A's place if its motor is folded beside
the screw.

All numbers come from [`fit_check.py`](fit_check.py). It builds `ft_model.py`'s `build("FT-1", piston="thorlabs",
bed="d40")` at three plate heights and writes [`fit_check.json`](fit_check.json). The clash and clearance numbers
are from the CAD model, using OpenCascade's exact booleans and distances. Each result is labeled model or estimate
below. The run took 13 min on 4 cores after the three builds were cached
([`_build_cache.py`](_build_cache.py), about 3 min each).

![Option A's piston drive at both ends of the stroke](fit_check.png)

## Option A: the Thorlabs MTS50/M-Z8 beside the rod

### Clashes and clearances (model)

The check covers three plate heights:

| Pose | Plate (pz) | Stage position (of 50 mm) | Drive parts checked | Clashes |
|---|---:|---:|---:|---:|
| Stroke bottom | -15.0 | 0.0 | 12 | 0 |
| Build start (`ftctl` `build_start`) | +0.5 | 15.5 | 12 | 0 |
| Stroke top | +5.0 | 20.0 | 12 | 0 |

- **The Ø40 bed clears, too.** All 17 parts that ride on the piston cleared everything that doesn't, inside the box as
  well, at the stroke's bottom and top. The heater plate's underside is 7.7 mm above the deck at the bottom, and the
  rope wiper stays inside the well's bore at both ends. `ft_checks.py` had checked the Thorlabs layout on the T3 bed
  only.
- **Closest gaps outside the box:**

  | Between | Gap (mm) | Moves relative? |
  |---|---:|---|
  | Stage's top end and the box floor | 2.0 | no |
  | Tower plate and the box floor | 4.65 | no |
  | Rod-end block and the gland plate MK-07 | 23.0 at the bottom, 7.5 at build start, 3.0 at the top | yes |
  | L-arm and the stage's body | 2.45 | yes |
  | Piston rod and the box floor's hole | 3.65 | yes |
  | Piston rod and the gland's four M5 screws | 7.08 | yes |
  | L-arm and the AE sensor | 1.0 | no (both ride on the carriage) |
  | Bracket plate and the heater and thermocouple harness | 9.2-10.7 | yes |

- **The heater and thermocouple harness touches the terminal block on the rod-end block (0 mm).** That is where it
  plugs in, as in the Zaber layout. It needs a service loop for the 20 mm stroke.
- **Nothing in the bench's base rails** comes within 25 mm of the drive.

### Travel (model)

- The stroke uses 0-20 mm of the stage's 50 mm, and `ftctl` builds between 0.3 and 15.5 mm.
- **The rod-end block meets the gland plate at 23.0 mm.** Set the KDC101's soft limits to 0-20.5 mm. That leaves
  2.5 mm before the gland, and the 30 mm above it is never used.

### The bridge pieces, drawn ([`bridge/`](bridge/))

Each piece is in two versions: `_as-modeled.step` is `ft_model.py`'s rough shape, and `_drawn.step` adds holes and
thicknesses. The two plates also have DXF outlines for a water jet or laser.

| Piece | Size (mm) | Holes | Files |
|---|---|---|---|
| L-arm, 6061 | 64 × 52 × 41.5: a 10 mm horizontal plate under the rod-end block and an 8 mm vertical plate on the carriage | 4 × M6 tapped (Ø5.0 drill) at (±25, ±12.5) under the block; 3 × Ø4.5 on the carriage's center line (its center and 12.5 mm either side), 90° countersunk from the rod side | `l-arm_drawn.step` |
| Tower plate, 6061 | 60 × **20** × 163.3 (the model's is 10 thick) | 8 × Ø3.4 through with Ø6.5 × 3.3 counterbores from the back, at the MTS50 base's Ø2.5 holes; 2 × M6 × 15 tapped in its bottom edge at x ±18 | `tower-plate_drawn.step`, `tower-plate_front.dxf` |
| Bracket plate, second copy, 6061 | 180 × 296.7 × 10, MK-15a's outline with a 48 × 25 slot where the stage stands | 4 × Ø6.6 at (±70, y -88.35 and 178.35) for the base rails' M6 T-nuts, as MK-15a; 2 × Ø6.6 with Ø11 × 6.5 counterbores from below for the tower's screws | `bracket-plate-slotted_drawn.step`, `bracket-plate-slotted_top.dxf` |

- **The drawn pieces clear everything at all three poses (model).** The nearest parts are the AE sensor (1.0 mm to the
  L-arm, which it rides with), the box floor (4.65 mm to the tower) and the harness (9.2 mm or more to the bracket
  plate).
- **Confirm the stage's threads on Thorlabs' drawing before drilling.** Thorlabs' STEP shows the holes but not their
  threads.
  - The carriage's center hole is Ø3.3, an M4 tap drill. The two either side of it are Ø3.0, which isn't a common
    tap drill, and the L-arm is drawn for M4 flat heads at all three, so check those two first.
  - The base's holes are Ø2.5, read here as M3 tap drills.
- **A second bracket plate keeps MK-15a as ordered**, so the Zaber piston can go back on later without recutting.

### The tower's stiffness (estimate)

- The tower is a cantilever from the bracket plate, loaded by the rod's offset axial force (a beam formula, with no
  allowance for the bolted joints).
| Tower thickness | Give at the rod (µm per N) | Bed movement for the seal's ±2 N scatter (µm) |
|---|---:|---:|
| 10 mm (the model's) | 0.72-1.63 | up to 3.3 |
| 12.7 mm (1/2 in.) | 0.37-0.83 | up to 1.7 |
| 19.05 mm (3/4 in.) | 0.12-0.27 | up to 0.55 |
| **20 mm (as drawn)** | **0.11-0.24** | **up to 0.5** |

- The range covers the thrust taken at either end of the stage's lead screw; the STEP doesn't say which.
- **Make it from 3/4 in. plate if the 20 mm isn't stocked.** That's within 15 % of the drawn stiffness.
- **1/2 in. would do for first coupons, but no thinner.** It's the thickest 6061 that SendCutSend's laser pages
  list (one of its pages also lists 0.750 in.), and its 1.7 µm is about 6 % of a 30 µm layer. The model's 10 mm
  would give up to 3.3 µm, a tenth of a layer.

### Making the pieces

- **The bracket plate is a sheet part.** Cut it like MK-15a, which `shop/order-now.md` sends to OSH Cut ($93.80,
  2-4 days).
- **The tower is a thick plate with counterbores and tapped end holes, so it's machined.** Use 3/4 in. bar or plate,
  through SendCutSend's or Xometry's CNC service or the BYU shop. Otherwise cut it at 1/2 in. and accept the give in
  the table above.
- **The L-arm is an L with tapped holes and countersinks.** Machine it from solid, or make it as two flat plates
  (0.313 in. and 0.375 in.) joined with two M4 screws and a dowel.
- **Dates.** `dates.py` has the pieces ordered Mon Dec 21 and in hand Dec 29 - Jan 5.
  - Machined parts may take a week longer than cut ones (estimate).
  - A's date is set by first tracks on Thu Jan 14, not by the piston. So the pieces have slack to about Jan 14
    before they move first coupons.

### Moments on the stage's carriage (model geometry, estimated loads)

The rod's axis is 42.0 mm from the stage's lead screw, and 42.45 mm from its guide plane. So every axial force on the
rod is also a moment on the carriage. **Thorlabs rates no moment for the MTS50.** The lean plan's figure is
0.7-1.0 N·m, and its source isn't given.

| Axial load on the rod | Force (N) | Moment on the carriage (N·m) |
|---|---:|---:|
| One O-ring at 10 %, running (`struct.md`) | 15.8 | **0.66** |
| One O-ring at 10 %, breakout (`struct.md`) | 20.7 | **0.87** |
| One O-ring at 15 %, breakout (this run's estimate) | 25.0 | **1.05** |
| Two O-rings at 15 %, running (`struct.md`) | 34.3 | 1.44 |
| Two O-rings at 15 %, breakout (`struct.md`) | 51.0 | 2.14 |

- **One O-ring puts the stage at or a little past the lean plan's 0.7-1.0 N·m.** Two O-rings put it at twice that,
  which is one more reason the bridge runs one O-ring.
- **Where the 8 N counter-spring hooks on matters.** The nut's preload is the same either way, and so is the loop
  simulation's 0.71 µm RMS. The moment on the carriage isn't:
  - **Hooked at the rod-end block**, the spring adds 0.34 N·m to every down step. That's about 0.50 N·m running and
    1.03 N·m at breakout.
  - **Hooked on the L-arm's vertical plate, close to the stage, and anchored on the tower plate's top**, the down
    steps (the build) see about 0.16 N·m running and 0.70 N·m at breakout. Only the reset back up sees the 1.05 N·m.
  - So hook it close to the stage (estimate: 8 N, and the 4.2 N lifted and 8 N running drag from section 3 of the
    README).
- **A recoater crash pushes the platform sideways at the powder plane.** That gives 0.130 N·m per N with the carriage
  at the stroke's bottom, 0.114 at build start and 0.110 at the top.
  - **Cap the recoater's crash force at 5 N to stay under 0.7 N·m** (5.4 N at the stroke's bottom). That is still
    2.6 times the 1.9 N the stroke needs.
  - The gland's O-ring takes some of a side push, so this is the conservative case.
- **Commissioning:** measure the one-O-ring breakout first. With the indicator on the L-arm's far end, also check the
  carriage's tilt as the load reverses.

### The KDC101 controller (model)

A 60 × 62.2 × 82 mm box, the KDC101's envelope on its side, was checked in three places on the bracket plate:

- **Behind the tower:** clear, with nothing within 10 mm, and a 37 mm straight run from the stage's motor end. This
  is the place to put it.
- **Either side of the tower:** clear, 6.1 mm from the L-arm, with a 65 mm straight run.
- All three are well within the stage's 0.5 m cable, so the PAA701 extension isn't needed.

## Option B: the BYU-built ball-screw piston

B isn't drawn in `ft_model.py`. It is checked here as box models built from catalog dimensions (`B_DIMS` in
`fit_check.py`, from typical sellers' drawings: estimate). Its parts are an SFU1204 with BK10 and BF10 end supports,
two MGN12H blocks, and a NEMA 17 with its gearbox.

- **It doesn't fit under the rod.**
  - There are 93 mm between the bracket plate and the rod-end block at the stroke's bottom, and 113 mm at the top.
    Taking the bracket plate out and standing on the bench gives 133 mm.
  - The screw module alone is 115 mm: the BK10, the nut housing with 20 mm of stroke, the BF10 and two 5 mm gaps.
    With the motor in line it's 234 mm.
- **It fits beside the rod, in A's place, with the motor folded beside the screw on a GT2 belt.**
  - The belt runs 2 mm above the bracket plate, and the module stands over it, its top 37 mm under the box. The
    module comes no closer than 12 mm to the rod-end block, and the motor no closer than 13.6 mm.
  - No clashes at the stroke's bottom.
  - Its carriage sits 37 mm lower than the MTS50's. So either its L-arm is 37 mm taller, or the module is raised by
    up to about 35 mm, using the 37 mm under the box.
- **So B reuses A's layout:** the bracket plate with its slot, and a tower plate drilled for B's rail and end
  supports instead of the MTS50's base.
- **It keeps both O-rings in the gland.** A ball screw has thrust to spare, and with the rails beside the screw the
  moment goes into two MGN12H blocks, not a stage's guide.

## What this check didn't do

- The counter-spring's mount isn't drawn; the moments above place it by hand.
- The KDC101's and the stage's cable routes aren't drawn.
- B is box models only: no rail, screw or belt geometry, and no hole patterns.
- The threads on the MTS50's carriage and base are read from hole diameters, not Thorlabs' drawing.
- Nothing was checked on the T3 bed here: `ft_checks.py` covers the Thorlabs layout on the T3.

## Files

| File | What it is |
|---|---|
| [`fit_check.py`](fit_check.py) | the checks; run it in a CadQuery environment (`python fit_check.py`) |
| [`_build_cache.py`](_build_cache.py) | builds FT-1 at one plate height and caches every part as BREP under `/tmp/ft-fit-cache` |
| [`render_fit.py`](render_fit.py) | the side view above, from the cached builds |
| [`fit_check.json`](fit_check.json) | every number: poses, clashes, clearances, travel, moments, the tower, the pieces, the KDC101, B |
| [`bridge/`](bridge/) | the three bridge pieces as modeled and as drawn (STEP), and the two plates' outlines (DXF) |
