# Thermal: bed heaters, plate drift over a build, and heat into the box and the window

Made by [`thermal_fe.py`](../../../configurations/thermal_fe.py) (the finite-element cases),
[`thermal_window.py`](../../../configurations/thermal_window.py) (window and cover slide),
[`thermal_table.py`](../../../configurations/thermal_table.py) (the records) and
[`thermal_plots.py`](../../../configurations/thermal_plots.py) on 2026-12-11. The finite-element cases are in
[`fe_cases.json`](fe_cases.json), the window cases in [`window_lens.json`](window_lens.json), the records in
[`results.json`](results.json) and the mesh and time-step checks in [`convergence.csv`](convergence.csv).

State at 20:52 UTC: the steady set point (Ø40 and three-bar beds), the steady laser sweeps on both beds, both
warm-ups, and the steady mesh checks on both beds (three mesh levels each) have run. Still running or queued, in
this order: FT-1V and FT-0 at the set
point, the layer-by-layer transients, the laser-sweep, warm-up and time-step checks, and the Ø25 sleeve. Records
that wait on them are marked `from repo` (taken from `thermal.md` or `thermal_t3.md`) or left out.

## What it shows

- **Heater power held at 200 °C:** 56.7 W on the Ø40 bed (10.8 W plate, 46.0 W block) and 107.8 W on the three-bar
  bed (30.6 W plate, 77.2 W block), with the argon on and the box fan on. Argon off: 53.3 W and 85.7 W. The
  cartridges give 300 W (12.5 A at 24 V) and 400 W (16.7 A), 5.3 and 3.7 times what is held. FT-1V's cassette in
  the cube holds 57.8 W (cube air 36 °C).
- **Warm-up from 20 °C:** the Ø40 substrate is at 199 °C after 6.4 min and the block after 9.5 min, with 1.4 K of
  overshoot. With all eight cartridges (400 W) the three-bar substrate is at 199 °C after 8.9 min and the block
  after 15.1 min, with 1.2 K of overshoot. Capping it at 350 W or 300 W (7 or 6 cartridges' worth) gives
  10.5 / 15.9 min and 13.2 / 16.5 min.
- **The plate drifts well past +10 K with no dwell, and the dwell, not the laser, sets the build time.** The Ø40 plate
  takes 14.5 W of absorbed laser heat for +10 K and the three-bar plate 45.5 W. The reference builds with no dwell put
  in 34.7 to 69.3 W (Ø40, +40 to +107 K) and 62.6 to 125.2 W (three bars, +19 to +61 K), at 30 to 60 % of the
  laser energy absorbed. Holding +10 K takes 15.5 to 30.9 s layers on the Ø40 (1.4 to 2.9 h for 10 mm, against
  0.6 h with no dwell) and 55 to 110 s layers on the three-bar bed (5.6 to 11.2 h for the 11 mm bars, against
  4.1 h).
- **Per laser:** at each laser's best AlSi10Mg point the 10 mm Ø40 build takes 1.4 to 1.6 h with the dwell at 30 %
  absorbed (0.5 to 0.7 h without), and the three bars 5.5 to 6.2 h (3.0 to 5.2 h without). A stronger laser shortens
  the no-dwell build but not the build with the dwell, because each layer's energy is about the same or larger. For
  316L the dwell builds are 2.3 to 2.5 h and 8.9 to 9.6 h.
- **Heat into the box:** the heaters put 52 W (Ø40) and 56 W (three-bar bed, plus 47 W carried out by the argon)
  into the box air. The laser light that the bed does not absorb adds, averaged over a no-dwell layer, 70 to 105 W on
  the Ø40 and 114 to 220 W on the three-bar bed (AlSi10Mg, 70 % not absorbed); with a dwell it is less, in
  proportion to the longer layer.
- **Window and cover slide:** a clean stack (200 ppm absorbed a face) absorbs 0.16 W at 200 W and 0.41 W at 500 W,
  and moves the focus while a layer scans by 0.09 to 0.23 mm in the Ø40 box, 0.05 to 0.11 mm on the three-bar bed
  and 0.30 to 0.75 mm in the vacuum cube, from 200 to 500 W. At the 0.1 % a face bound the shift is 0.45 to 1.13 mm,
  0.23 to 0.57 mm and 1.46 to 3.65 mm. At each laser's own best power and Rayleigh range the spot grows by under
  0.1 % (box, clean), 2.0 % (box, bound), 0.9 % (cube, clean) and up to 19 % (cube, bound).
- **The vacuum cube is the weak point for the optics.** Its window sits about 100 mm higher, so the same heating
  moves the focus about 3.3 times as far as in the box. At 0.1 % a face and 500 W it moves 3.65 mm, close to the 3.88 mm Rayleigh
  range of the 76 µm spot, where the spot would be 41 % wider.

![](../plots/thermal-heater-power-by-bed.png)

![](../plots/thermal-plate-rise-vs-laser-heat.png)

![](../plots/thermal-plate-over-build.png)

![](../plots/thermal-t3-build-time-by-laser.png)

![](../plots/thermal-window-focus-shift.png)

## The machines

| | FT-1 Ø40 bed | FT-1T3 three-bar bed | FT-1V (Ø40 in the cube) |
|---|---:|---:|---:|
| Heater power held at 200 °C, argon on, fan | 56.7 W | 107.8 W | 57.8 W |
| Same, argon off / fan off (argon on) | 53.3 / 44.8 W | 85.7 / 94.5 W | 54.3 / 48.5 W |
| All cartridges at full power | 300 W, 12.5 A at 24 V | 400 W, 16.7 A | 300 W |
| Warm-up to 199 °C, substrate / block | 6.4 / 9.5 min | 8.9 / 15.1 min | as FT-1 |
| Plate thermocouple reading at 200 °C substrate | 201.7 °C | 201.6 °C | 201.8 °C |
| Block mean / spread | 197.5 °C / 6.4 K | 199.0 °C / 6.2 K | 197.5 °C / 6.5 K |
| Build area spread | 0.23 K (Ø30) | 0.63 K (the blanks) | 0.22 K (Ø30) |
| Recoater stage, hottest point, fan / still air | 39 / 71 °C | 39 / 71 °C | 36 / 61 °C |
| Piston stage platform | 26.6 °C | 26.4 °C | 26.0 °C |
| Heater heat into the box air (argon's share) | 51.9 W | 56.5 W (46.6 W) | 53.5 W |
| Laser heat absorbed that gives +10 K | 14.5 W | 45.5 W | as FT-1 |
| Plate drift with no dwell, 30 / 60 % absorbed, steady | +40 / +107 K | +19 / +61 K | as FT-1 |
| Same, at the end of the layer-by-layer run | +41 / +96 K (110 layers, 12 min) | +19 / +53 K (24 layers, 16 min) | as FT-1 |
| Block heater left with no dwell, 30 / 60 % | 24 / 0 W | 48 / 0 W | as FT-1 |
| Layer for +10 K, 30 / 60 % (no dwell) | 15.5 / 30.9 s (6.46 s) | 54.9 / 109.8 s (39.9 s) | as FT-1 |
| Build time for +10 K, 30 / 60 % (no dwell) | 1.43 / 2.86 h (0.60 h) | 5.58 / 11.17 h (4.06 h) | as FT-1 |

At 60 % absorbed with no dwell the block heater switches off on both beds and the block drifts above its set point:
to 212 °C at steady state on the three-bar bed at 125 W, and to 205 °C on both beds by the end of the layer-by-layer
runs. FT-1V's cassette in the cube differs from FT-1's by under 2 % in heater power, so its laser cases are FT-1's. FT-0 spreads its layers by hand and has no reference build cycle, so it
has no drift numbers; its set-point case is queued.

## Layer by layer against the steady sweep

The per-laser drift and dwell columns read the plate's steady rise off the steady sweep at the build's mean absorbed
heat. The layer-by-layer runs of the reference builds with no dwell (heaters under their PI loops, 0.5 s steps on the
Ø40 and 1 s on the three-bar bed) check that reading:

| Bed, absorbed share (mean heat) | Steady sweep | Layer by layer, layer mean at the end | Swing within a layer | Past +10 K at layer |
|---|---:|---:|---:|---:|
| Ø40, 30 % (34.6 W) | +40.4 K | +40.6 K after 110 layers (12 min) | 10.7 K | 2 |
| Ø40, 60 % (69.3 W) | +107.0 K | +96.1 K after 110 layers, still rising | 21.3 K | 1 |
| Three-bar, 30 % (62.6 W) | +18.6 K | +18.9 K after 24 layers (16 min) | 4.1 K | 3 |
| Three-bar, 60 % (125.2 W) | +60.6 K | +52.9 K after 24 layers, still rising | 8.6 K | 1 |

At 30 % absorbed the plate reaches the steady value within the run (to 0.3 K). At 60 % it is 10 to 13 % short after
12 to 16 min and still climbing, because the block, whose heater has switched off, warms slowly; a full no-dwell build (36 min on the Ø40,
4.1 h on the three-bar bed) runs closer to the steady value. So the steady reading is the drift a whole build tends
to, slightly high for the first quarter hour, and both readings say the same about the dwell: the plate passes +10 K within the first one to three layers.

## How the numbers are made

**Model.** `thermal_fe.py` imports the repo's own thermal finite-element code,
[`analysis/fea/ft_thermal.py`](../../../fea/ft_thermal.py), without changing it, and points its scratch output at
`/tmp`. That code meshes each body of the bed from the CAD (`cad/ft_model.py` as checked out on this branch, after
PR 364's integration) with gmsh as linear tetrahedra, and solves steady and transient heat conduction with its own
sparse solver. CalculiX is not used: `ft_thermal.py` is the repo's thermal solver, and the earlier results in
[`../../fea/thermal.md`](../../fea/thermal.md) and [`../../fea/thermal_t3.md`](../../fea/thermal_t3.md) were made
with it. The CAD's vendor passes (the bought geometry of the motion stages and the electrical parts) are turned off
for the thermal mesh, as the wrapper's docstring explains, so the stage bodies are the stand-ins the thermal model
was built on.

**Beds.** The Ø40 bed (FT-1; FT-0 and FT-1V carry the same cassette) and FT-1T3's 112 x 51 mm three-bar bed, with
the MK-27 nozzle and collector as drawn on 2 mm PEEK base plates.

**Boundary conditions.** Heaters under the control worker's PI loops, the plate loop on its thermocouple and the
block loop on its thermocouple, set so that the substrate top center and the block thermocouple sit at 200 °C. Box
air 39 °C with the fan and 71 °C without it (cube air 36 °C and 61 °C), room 25 °C. The argon cross-flow over the bed
(and, on the three-bar bed, the flow through the nozzle and collector) as heat-transfer coefficients with an energy
balance of the gas. Radiation to the box. Contacts as conductances (substrate to heater plate 2,000 W/m2K, an
estimate).

**Laser heat.** A uniform flux over the scanned footprints while the laser is on; the melt pool is not resolved.
Absorbed share 0.3 and 0.6 of the delivered energy, the range `thermal.md` uses. The reference builds are
`ft_thermal.py`'s: on the Ø40, the first coupons (746 J delivered a layer, 3.01 s of laser-on time in a 6.46 s
layer, 333 layers for 10 mm); on the three-bar bed, the three bars (8,321 J a layer, 33.0 s on in a 39.9 s layer,
366 layers for 11 mm). The drift with no dwell is the steady rise of the plate's layer mean (substrate top center on
the Ø40, mean of the blanks on the three-bar bed) at the build's mean absorbed power, read off a steady sweep at
13 powers (Ø40, 5 to 100 W absorbed) and 15 powers (three-bar bed, 10 to 240 W). The layer that holds +10 K is the
one at which the mean absorbed power equals the power that gives +10 K on that sweep.

**Per laser.** Each laser's best process point (power and area rate, AlSi10Mg and 316L) is from
[`../process/results.json`](../process/results.json). A layer of the same build then takes
E = P x (E_ref / 255 W) x (125 mm2/s / area rate) of delivered energy, the scaling `process_model.py` uses for its
build times, over a no-dwell layer from that file's build time. The mean absorbed heat A x E / layer goes into the
plate; the rest, (1 - A) x E / layer, leaves the bed as reflected and scattered light into the box. Where a laser's
mean absorbed heat lies past the sweep, the rise is extrapolated linearly from the last two points (the record's note
says so).

**Window and cover slide.** `thermal_window.py` uses `process/optics.py`'s conduction solve of a fused-silica disc
(rim at the mount temperature) and its paraboloid fit of the optical path across the beam. Absorption: 20 ppm/cm in
the bulk plus 200 ppm a face (clean) or 0.1 % a face (the bound for a clean coating); a sooted slide at 1 % and 2 %
is in `window_lens.json` but not in the headline. The parked beam (held still until steady) is a bound. The scanning
numbers are the repo's own layer-1 runs at the build program's power
([`process/out/optics_v2.json`](../../../../process/out/optics_v2.json),
[`process/out/ft1t3-optics.json`](../../../../process/out/ft1t3-optics.json)), scaled with P / 255 W and the absorbed
share, which those models are linear in. The window and slide shifts are added. The spot growth at a shift dz is
sqrt(1 + (dz / z_R)^2) - 1 with each laser's own Rayleigh range from `lasers.csv`. The script's check against
`optics.py`'s own static case at 400 W agrees to 0.0000 mm.

**Mesh and time steps.** gmsh sets an element size per body, scaled by one mesh scale (larger is coarser). At scale
1.0 the substrate's element size is 2.0 mm on the Ø40 and 2.5 mm on the three-bar bed (block 3.0 and 3.5 mm).

| Case | Mesh scale | Substrate element | Nodes | Time step | Run time |
|---|---:|---:|---:|---|---:|
| Ø40 set point (`steady_d40`) | 1.0 | 2.0 mm | 56,120 | steady | 325 s |
| Three-bar set point (`steady_t3`) | 1.0 | 2.5 mm | 78,897 | steady | 379 s |
| Ø40 laser sweep (`laser_d40`) | 1.3 | 2.6 mm | 36,748 | steady, 13 powers | 295 s |
| Three-bar laser sweep (`laser_t3`) | 1.3 | 3.25 mm | 51,842 | steady, 15 powers | 621 s |
| Ø40 warm-up (`warmup_d40`) | 1.3 | 2.6 mm | 36,748 | implicit Euler, 2 s, to 2,400 s | 342 s |
| Three-bar warm-up (`warmup_t3`), 3 heater variants | 1.3 | 3.25 mm | 51,842 | implicit Euler, 2 s, to 2,400 s | 1,250 s |
| Mesh checks (`conv_steady_*_1.3`) | 1.3 | 2.6 / 3.25 mm | 36,748 / 51,842 | steady | 72 / 134 s |
| Mesh check (`conv_steady_d40_0.7`) | 0.7 | 1.4 mm | 114,090 | steady | 316 s |
| Mesh check (`conv_steady_t3_0.8`) | 0.8 | 2.0 mm | 125,337 | steady | 322 s |

## Convergence checks

Each row compares a coarser mesh with a finer one (or a longer time step with a shorter one); the full list is in
[`convergence.csv`](convergence.csv). Change is (fine - coarse) / coarse.

| Check | Quantity | Coarse | Fine | Change |
|---|---|---:|---:|---:|
| Ø40 set point, scale 1.3 to 1.0 (36,748 to 56,120 nodes) | heater power | 56.80 W | 56.73 W | -0.12 % |
| | block heater | 46.01 W | 45.96 W | -0.12 % |
| | plate heater | 10.79 W | 10.78 W | -0.09 % |
| | plate thermocouple | 201.72 °C | 201.73 °C | 0.01 K |
| Ø40 set point, scale 1.0 to 0.7 (56,120 to 114,090 nodes) | heater power | 56.73 W | 56.66 W | -0.12 % |
| | block heater | 45.96 W | 45.95 W | -0.02 % |
| | plate heater | 10.78 W | 10.72 W | -0.56 % |
| | plate thermocouple | 201.73 °C | 201.73 °C | 0.00 K |
| Three-bar set point, scale 1.3 to 1.0 (51,842 to 78,897 nodes) | heater power | 107.84 W | 107.79 W | -0.05 % |
| | block heater | 77.36 W | 77.22 W | -0.18 % |
| | plate heater | 30.48 W | 30.57 W | +0.29 % |
| | plate thermocouple | 201.56 °C | 201.57 °C | 0.01 K |
| Three-bar set point, scale 1.0 to 0.8 (78,897 to 125,337 nodes) | heater power | 107.79 W | 106.90 W | -0.82 % |
| | block heater | 77.22 W | 76.25 W | -1.25 % |
| | plate heater | 30.57 W | 30.66 W | +0.27 % |
| | plate thermocouple | 201.57 °C | 201.57 °C | 0.00 K |

**Verdict so far:** the set-point heater power changes by under 0.3 % from scale 1.3 to 1.0 on both beds, and by
0.12 % from 1.0 to 0.7 on the Ø40 (the plate heater alone by 0.56 %, 0.06 W). On the three-bar bed the step from
1.0 to 0.8 lowers the total by 0.82 % (0.9 W), almost all of it in the block heater (-1.25 %, 1.0 W); the plate
heater and the plate thermocouple do not move. The change does not shrink monotonically there (-0.05 % from 1.3 to
1.0, then -0.82 %), so the three-bar heater power is good to about 1 W (1 %), not better. Both are converged
well inside what the comparison needs: the heater supply has 3.7 to 5.3 times the held power. The laser sweeps
and the warm-up run at scale 1.3, the mesh `thermal.md` also used for its transients; their own mesh checks
(`conv_laser_*_1.0`, `conv_warmup_*_1.0`) and the warm-up's time-step check (1 s against 2 s) are queued and not yet
run. Until they land, those numbers rest on the set-point check above and on their agreement with the repo's earlier
runs (below).

**Reported cases with no check of their own yet:** `laser_d40` and `laser_t3` (mesh check at scale 1.0 queued:
`conv_laser_*_1.0`), `warmup_d40` and `warmup_t3` (mesh checks at 1.0 and finer, and the time-step check at 1 s
against 2 s, queued: `conv_warmup_*`). These are not in `convergence.csv`.

**Agreement with the repo's earlier thermal results** (same solver, CAD v2 and MK-27 models): heater power 56.7 W
against 56.8 W (`thermal.md`) and 107.8 W against 108.5 W (`thermal_t3.md`); Ø40 warm-up 6.4 / 9.5 min against
6.5 / 9.7 min; three-bar warm-up 8.9 / 15.1 min against 8.9 / 15.1 min; laser heat for +10 K 14.5 W against 14.0 W (Ø40) and 45.5 W against 46.1 W (three bars); no-dwell
drift +40 / +107 K against +40 / +106 K (Ø40) and +19 / +61 K against +18 / +59 K (three bars). Every number is within
4 % of the earlier one.

## Limits

- The laser heat is a uniform flux over the footprints. The swing within a layer on the bare substrate (11 to 22 K on
  the Ø40 in `thermal.md`) is not in the drift numbers, which are layer means.
- The absorbed share is a range (0.3 to 0.6), not a measurement. Every drift and dwell number scales with it.
- The per-laser drift and dwell use the build's mean energy a layer. On the Ø40 the two 5 mm cubes finish halfway up,
  so the upper half takes less heat than the mean. Above the sweep's top power (100 W on the Ø40) the rise is
  extrapolated.
- The substrate-to-plate contact (2,000 W/m2K) and the 0.1 mm plate-bore gap set the plate's path to the block. Both
  are estimates; `thermal.md` shows a graphite foil gains 16 % of allowed heat.
- The window numbers depend on a coating absorption that is not measured. The scanning numbers are the repo's layer-1
  runs scaled with power, for a 5 mm beam on the window; a laser with a different beam size would see a somewhat
  different shift.
- `process/README.md` §1.4 labels its scanning columns "400 W", but `optics.py`'s transient takes its power from the
  build program's scan path (255 W hatches); `ft1t3-optics.json` scales the same runs by 400 / 255. This page follows
  the second reading, so its shifts at 400 W are 1.57 times the §1.4 table's.
- The stage and electrical parts are the thermal model's stand-ins, not the vendor geometry now in the CAD.
- PR 266's machine has no thermal number in the repo, so its rows are empty.
