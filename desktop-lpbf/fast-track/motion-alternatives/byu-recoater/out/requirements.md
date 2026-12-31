# BYU-built recoater: requirements from the design

Written by [`../requirements.py`](../requirements.py). Every number is labeled: published (with its source),
model, or estimate. Frame and parks as `control/ftctl/config.py` and `cad/ft_model.py` on the base branch.

## 1. Blade height from stroke to stroke (the tight one)

- A layer's powder thickness is t_n = s + (h_n - h_(n-1)), with s = 30 µm the piston's step and h_n the
  blade's height on stroke n. A fixed bow along the travel is in both strokes and cancels from the second layer
  on. A stroke-to-stroke scatter doesn't add up over a build, but enters every layer twice.
- **Process margin (model):** for the AlSi10Mg starting set (255 W, 1.25 m/s, 0.10 mm hatch) the Eagar-Tsai pool
  is 176 µm wide and 83 µm deep at a 200 °C plate (`process/README.md`). Tang's lack-of-fusion sum is
  0.45 at 30 µm, 0.56 for a 40 µm layer, and reaches 1 only at a 68 µm layer, 38 µm over
  the nominal. A blade that comes down 5 µm low on one stroke and 5 µm high on the next makes one 40 µm layer:
  it uses about a quarter of that margin.
- **The powder is coarser than that (model):** the DEM's spread layers have a roughness Sa of 18-34 µm,
  and the lots' D50 is 35-44 µm. ±5 µm of blade height sits inside the powder's own texture.

**Target: each stroke within ±5 µm of the mean at every point over the plate, and sigma <= 1.5 µm (goal ±3 µm),
measured on the bench with the hopper on (test T1).**

What that gives over a 20 mm build (667 layers), with the BYU piston's step error (Monte Carlo, model):

| blade sigma_h (µm) | piston sigma_p (µm) | layer RMS (µm) | worst layer, mean of 400 builds (µm) | worst as % of 30 µm |
|---:|---:|---:|---:|---:|
| 0.5 | 0.73 | 1.02 | 3.4 | 11 % |
| 0.5 | 1.11 | 1.31 | 4.4 | 15 % |
| 1.0 | 0.73 | 1.59 | 5.3 | 18 % |
| 1.0 | 1.11 | 1.80 | 6.0 | 20 % |
| 1.5 | 0.73 | 2.24 | 7.4 | 25 % |
| 1.5 | 1.11 | 2.39 | 7.9 | 26 % |
| 2.0 | 0.73 | 2.92 | 9.6 | 32 % |
| 2.0 | 1.11 | 3.04 | 10.0 | 33 % |
| 2.5 | 0.73 | 3.61 | 11.9 | 40 % |
| 2.5 | 1.11 | 3.70 | 12.2 | 41 % |

- At sigma_h = 1.5 µm the layer RMS is about 2.2 µm (7 % of a layer) and the worst layer of a build is about
  8 µm, inside the process margin above.
- **Why 1.5 µm on the bench and not looser:** the bench test runs clean, so it sees the stage's share only. In FT-1
  the arm adds its own 0.55-1.7 µm on the X-LSM and 0.5-1.2 µm on the BYU stage (the scatter of the powder's push,
  next table), which brings sigma_h to about 1.6-2.3 µm (1.6-1.9 µm on the BYU stage) and the layer RMS to about
  2.4-3.3 µm: right at this PR's 10 %-of-a-layer mark for the piston (P2). A looser bench mark would spend that
  margin before the powder arrives.
- **Straightness is a separate, loose number.** The first powder layer copies the bow; after that it cancels. Keep
  it within one layer, 30 µm over the T3 plate's 112 mm, or level the plate to the travel when the plate is touched
  off, and spread three to five powder-only layers before the first exposure. It's recorded in T1, not gated.

### Where the scatter comes from (one sigma, µm)

| source | BYU module | used X-LSM150A | basis |
|---|---:|---:|---|
| guide running scatter (ball passage, clean raceways) | 0.40-1.20 | 0.40-1.50 | estimate: recirculating-ball guides; the bench test (T1) measures it. Zaber publishes <3 µm along x, nothing in z |
| carriage roll under the hopper's weight, its scatter (+-15 % stiffness with ball phase) | 0.10-0.40 | 0.20-0.60 | model: 0.6 N·m on two blocks 30 mm apart (BYU) or one carriage (X-LSM); see roll_scatter() |
| arm and hopper compliance x the scatter of the powder's push on the blade (+-0.05-0.1 N) | 0.51-1.22 | 0.55-1.68 | model: at the blade, 10.2-12.2 µm/N for the BYU arm and its seat (fe/arm_fe.py: CalculiX by the bed-recoater FE's method, plus the seat's contacts by Hertz; out/arm_fe.md) and 11.0-16.8 µm/N for the hopper on the X-LSM's upright with the carriage rigid (this PR's requirements.csv R6, bed-recoater FE), x the DEM force's scatter (estimate) |
| vibration during the strike-off (motor ripple; the hopper's vibrator is braked before the plate) | 0.10-0.30 | 0.10-0.30 | estimate; config.py: the vibrator is off by the time the cord reaches the plate |
| thermal drift between two strokes (box air steady to 0.1 K a minute) | 0.02-0.05 | 0.02-0.05 | model: the BYU and X-LSM stacks' µm/K (the Thermal note below; thermal()) x 0.01-0.02 K between strokes |
| **root sum of squares** | **0.7-1.8** | **0.7-2.4** | |
| root sum of squares without the arm (the clean bench, T1) | 0.4-1.3 | 0.5-1.6 | no powder, so no drag on the blade |

- Both stages carry the same hopper, but not the same arm, and the arm's share (the scatter of the powder's push
  times the arm's compliance at the blade) is as large as the guide's. On the X-LSM the hopper hangs from a 121 mm
  upright: 11.0-16.8 µm/N with the carriage taken rigid (bed-recoater FE). The BYU arm is shorter (a 60 mm riser
  on the T3, none on the Ø40) and sits on the kinematic seat: CalculiX by the same method gives 10.2-12.2 µm/N
  with the seat's six ball-on-pin contacts added by Hertz (about 3 µm/N of it; `out/arm_fe.md`, model). The bench
  test runs clean, without powder, so it measures the stage's share; the arm's share shows up in FT-1's first
  layers. T1b in `tests/README.md` measures the stiffness at the blade on both stages.
- **Not counted: the BYU seat's re-seat after each dose.** The hopper's vibration motor will open the seat at
  every dose (19-36 N turning at 133-183 Hz against 2.4-3.6 N held at the motor; `out/seat_statics.md`, model).
  The vibrator stops before the plate, so the seat has the move out to settle, but its re-seat scatter then joins
  every stroke's. No model gives it; T1b's dosing run (T1 at point C with a dose before each stroke) measures it.
- **Roll (model):** the hopper's 0.60 N·m roll moment on two blocks 30 mm apart is a couple of 20 N, which
  seats both blocks the same way every stroke. The blade sags 2.6 µm (constant) and scatters about 0.39 µm.
  One X-LSM carriage, at 20-60 µrad per N·m (estimate), sags 1-4 µm and scatters 0.2-0.6 µm.
- **Thermal (model):** the blade moves 1.3-1.5 µm/K (BYU stack, with its 416 rail plate) and 1.7 µm/K
  (X-LSM stack) against the deck as the box air warms. That is drift, not scatter: start the build once the box
  air has settled (ftctl's preheat), as for any stage.

## 2. Travel, speed and position

- **Travel:** the T3 parks are at x -64.0 and +76.5 (140.5 mm, `config.py PARKS`), the Ø40's at -31.1 and +35.5
  (66.6 mm). Keep the Zaber's 152.4 mm (carriage center -69.95 to +82.45), so ftctl's offset of 69.95 mm and the
  parks stay as they are, with home and over-travel switches just outside it.
- **Speed:** 40 mm/s steady over the plate, the powder studies' speed (`config.py spread_speed`); the cord reaches
  the T3 plate 25 mm after the left park, and at 1000 mm/s2 the stage is at speed in 0.8 mm. Return 40 mm/s on
  the BYU stage, not ftctl's 104, so a hit on the fresh layer stays inside the crash limit (§3).
  The used X-LSM150A tops out at 26 mm/s (Zaber's page, this PR's round 3).
- **Velocity ripple:** within ±5 % over the plate (estimate; a closed-loop stepper on a 10 mm lead runs 4 rev/s
  while spreading, far from the low-speed resonance of a NEMA 17).
- **Stopping:** ±0.5 mm at the parks (`requirements.csv` R7; the T3's blade goes 1.5 mm into the overflow slot).
  The motor's 1000-line encoder reads 2.5 µm a count on a 10 mm lead, and a C7 screw is ±50 µm per 300 mm, so a
  millimeter is easy. An inductive home repeats to about 0.05 mm (estimate).
- **Clear of the scan field:** the hopper parks where the Zaber's did, so `ft_checks`' beam checks stand. The new
  carriage bracket stays behind the hopper (y > 37), and the beam's cone narrows toward the lens axis at y -30
  as it rises.
- **Both beds:** the same travel serves the Ø40 and the T3. Each bed's hopper (MK-08 for the Ø40, MK-28 for the T3) keeps its own arm (MK-47, MK-46), and both arms drop onto the same kinematic seat on the carriage.

## 3. Loads

- **Spreading:** about 1.9 N (0.4 N of DEM powder drag, 0.5 kg at 1 m/s2, about 1 N of friction; this PR's R3).
  A closed-loop NEMA 17 on a 10 mm lead gives about 200 N at stall (estimate), 100 times what's needed.
- **Crash limit: 20 N at the blade.** The 5 N cap in this PR's option A protected the Thorlabs stage's carriage
  (0.7 N·m). The now plan's piston is the BYU-built screw stage: 0.123 N·m per N of side push (piston_fe.py),
  so 20 N is 2.46 N·m on blocks rated 36.26 N·m each (`pareto/byu-built/checks.md`, a factor of 14.7).
  20 N is also the thrust the bed-recoater run asked of the Zaber.
- **A motor current can't hold that limit on a ball screw (model).** In a hard crash the stored momentum hits
  before the current matters: F = v sqrt(m_eff k), with the motor's and screw's inertia reflected through the lead
  and k the stiffness along x at the blade (FE with the seat held rigid: the BYU arms 11.5 µm/N on the T3 and 3.4
  on the Ø40; the base's upright on the Zaber 19.0 and 6.4). These are upper bounds: a rigid obstacle, no damping,
  and the silicone cord, which a low curl meets first, left out. **The return is the stroke to size for:** it is
  the faster one, and it passes over the freshly scanned layer before the plate steps down (`supervisor.py`), so
  a curl from that layer meets the blade there first.

| stage | lead (mm) | effective mass (kg) | spread (mm/s) | T3 arm (N) | Ø40 arm (N) | return (mm/s) | T3 arm (N) | Ø40 arm (N) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| BYU, SFU1610, 10 mm lead, seat jammed | 10 | 10.8 | 40 | 39 | 71 | 104 | 101 | 186 |
| BYU, SFU1204, 4 mm lead, seat jammed | 4 | 34.8 | 40 | 70 | 128 | 104 | 181 | 334 |
| BYU with the breakaway (hopper and arm only) | 10 | 0.5 | 40 | 8 | 15 | 104 | 22 | 40 |
| used X-LSM150A (low rotor estimate), the base's upright | 0.6096 | 22.0 | 26 | 28 | 48 | 26 | 28 | 48 |
| used X-LSM150A (high rotor estimate), the base's upright | 0.6096 | 96.4 | 26 | 59 | 101 | 26 | 59 | 101 |

- So the BYU design caps a crash mechanically: the arm sits on the carriage bracket through a **magnetic kinematic
  mount** (three balls in V-grooves, two NdFeB magnets) that lets go at about 2.5-4 N along x at the blade
  (`out/seat_statics.md`, model: the blade is 91.5 mm in front of an 11 mm seat, so the twist sets the release).
  Nothing here models whether it drops back to the same height; T1b measures it. Nothing detects a release
  either: once the arm lets go the motor feels no load, so the CL42T's position-error alarm doesn't trip, and the
  build would go on without a blade until someone sees it (a sensor at the seat would catch it; none is drawn).
  The same mount makes hopper swaps quick. While spreading, the seat still holds 1.9 N more at the blade, about
  5 times the powder's drag (frictionless, model).
- **Even with the breakaway, the hopper and arm alone** peak at 8-15 N on the spread but 22-40 N on a
  return at 104 mm/s (T3 and Ø40 arms, the table). **So on the BYU stage the return runs at 40 mm/s too** (ftctl's
  `return_speed`, a setting): the T3 return then takes 3.6 s, not 1.5 s, about 2.1 s more a layer and still 1.9 s
  less than the used X-LSM150A's 5.4 s at its 26 mm/s top (model, 1000 mm/s2). That keeps both strokes inside 20 N.
- The used X-LSM150A's fine lead makes its effective mass larger still: 28-59 N on the T3 and 48-101 N on the Ø40,
  both strokes at its 26 mm/s top, with no breakaway on the base's upright. Its run current alone doesn't cap a
  hard crash either (model, with its rotor inertia estimated).
- **A 50 N hit** (the desktop-LPBF recoater's FE case) with the seat jammed: on the T3 arm's 16 x 8 mm bar, about
  18 MPa in torsion and up to 15 MPa in bending, about 35 MPa combined, against 6061-T6's 276 MPa yield (a factor
  of about 8), and about 5 N·m on the MGN12H blocks (hand calc, `README.md`, Checks). CalculiX on the arm and
  hopper with the seat held rigid agrees away from the joints (99.9th percentile 36-45 MPa in the 6061); the
  peaks are at the sharp corner where the arm meets the hopper's end wall, 78-123 MPa in the 6061 and 143-168 MPa
  in the 304 sheet, against its 205 MPa (annealed, minimum). Nothing yields at 50 N; the hopper, the same on both
  stages, is the closest (`out/arm_fe.md`, model).
- **A jammed seat (or T1b's bolted-arm fallback) hits harder:** 39-71 N at 40 mm/s and 101-186 N at 104 mm/s
  (the table). Scaled linearly, the 304 corner's peak reaches its yield at about 72 N on the T3 arm and 61 N
  on the Ø40's, so a jammed hit at 104 mm/s would yield it locally on either arm, and so would one at 40 mm/s on
  the Ø40 (71 N, about 17 % past its 61 N).
  That peak sits at a sharp corner in a linear model, so it is mesh-sensitive and a small plastic zone, not a
  failure; a fillet or the real riveted joint would ease it. One more reason to keep the breakaway and the slower
  return.

