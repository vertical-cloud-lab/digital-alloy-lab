# Thermal: bed heaters, plate drift over a build, and heat into the box and the window

Made by [`thermal_fe.py`](../../../configurations/thermal_fe.py) (the finite-element cases),
[`thermal_window.py`](../../../configurations/thermal_window.py) (window and cover slide),
[`thermal_table.py`](../../../configurations/thermal_table.py) (the records) and
[`thermal_plots.py`](../../../configurations/thermal_plots.py) on 2026-12-11. The finite-element cases are in
[`fe_cases.json`](fe_cases.json), the window cases in [`window_lens.json`](window_lens.json), the records in
[`results.json`](results.json) and the mesh and time-step checks in [`convergence.csv`](convergence.csv).

State at 23:10 UTC: every case the tables use has run. Each has a mesh check (three mesh levels for the Ø40 and
three-bar set points and warm-ups, two for the laser sweeps and the layer-by-layer runs), and the warm-ups also a
time-step check. FT-1V's and FT-0's set points are the Ø40 cassette's mesh at scale 1.0 and rest on its check. The run queue stopped at its two-hour limit during the 15 mm built case (`laser_d40_pz-5`); the
laser-class transients (`lasertr_*_classes`) did not run. The cooler-block and Ø25 cases were checked
afterwards (00:07 UTC on 2026-12-12). Neither of the two cases that did not run feeds a table column.

## What it shows

- **Heater power held at 200 °C:** 56.7 W on the Ø40 bed (10.8 W plate, 46.0 W block) and 107.8 W on the three-bar
  bed (30.6 W plate, 77.2 W block), with the argon on and the box fan on. Argon off: 53.3 W and 85.7 W. The
  cartridges give 300 W (12.5 A at 24 V) and 400 W (16.7 A), 5.3 and 3.7 times what is held. FT-1V's cassette in
  the cube holds 57.8 W (cube air 36 °C), and FT-0's on the bench 56.7 W (62.1 W in 25 °C room air).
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

| | FT-1 Ø40 bed | FT-1T3 three-bar bed | FT-1V (Ø40 in the cube) | FT-0 (Ø40 bench) |
|---|---:|---:|---:|---:|
| Heater power held at 200 °C, argon on, fan | 56.7 W | 107.8 W | 57.8 W | 56.7 W |
| Same, argon off / fan off (argon on) | 53.3 / 44.8 W | 85.7 / 94.5 W | 54.3 / 48.5 W | 53.3 W / (25 °C air: 62.1 W) |
| All cartridges at full power | 300 W, 12.5 A at 24 V | 400 W, 16.7 A | 300 W | 300 W |
| Warm-up to 199 °C, substrate / block | 6.4 / 9.5 min | 8.9 / 15.1 min | as FT-1 | as FT-1 |
| Plate thermocouple reading at 200 °C substrate | 201.7 °C | 201.6 °C | 201.8 °C | 201.7 °C |
| Block mean / spread | 197.5 °C / 6.4 K | 199.0 °C / 6.2 K | 197.5 °C / 6.5 K | 197.5 °C / 6.4 K |
| Build area spread | 0.23 K (Ø30) | 0.63 K (the blanks) | 0.22 K (Ø30) | 0.22 K (Ø30) |
| Recoater stage, hottest point, fan / still air | 39 / 71 °C | 39 / 71 °C | 36 / 61 °C | no recoater |
| Piston stage platform | 26.6 °C | 26.4 °C | 26.0 °C | no piston stage |
| Heater heat into the box air (argon's share) | 51.9 W | 56.5 W (46.6 W) | 53.5 W | 52.4 W |
| Laser heat absorbed that gives +10 K | 14.5 W | 45.5 W | as FT-1 | no build cycle |
| Plate drift with no dwell, 30 / 60 % absorbed, steady | +40 / +107 K | +19 / +61 K | as FT-1 | |
| Same, at the end of the layer-by-layer run | +41 / +96 K (110 layers, 12 min) | +19 / +53 K (24 layers, 16 min) | as FT-1 | |
| Block heater left with no dwell, 30 / 60 % | 24 / 0 W | 48 / 0 W | as FT-1 | |
| Layer for +10 K, 30 / 60 % (no dwell) | 15.5 / 30.9 s (6.46 s) | 54.9 / 109.8 s (39.9 s) | as FT-1 | |
| Build time for +10 K, 30 / 60 % (no dwell) | 1.43 / 2.86 h (0.60 h) | 5.58 / 11.17 h (4.06 h) | as FT-1 | |

At 60 % absorbed with no dwell the block heater switches off on both beds and the block drifts above its set point:
to 212 °C at steady state on the three-bar bed at 125 W, and to 205 °C on both beds by the end of the layer-by-layer
runs. FT-1V's cassette in the cube differs from FT-1's by under 2 % in heater power, so its laser cases are FT-1's. FT-0 is the same cassette on a bench with no stages; it spreads its layers by hand and has no
reference build cycle, so it has no drift numbers. Its heater power is FT-1's to 0.02 W with box air at 39 °C, and
62.1 W in 25 °C air, where the cassette loses more to the colder air.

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
| FT-1V set point (`steady_ft1v`) | 1.0 | 2.0 mm | 83,093 | steady | 340 s |
| FT-0 set point (`steady_ft0`) | 1.0 | 2.0 mm | 37,611 | steady | 250 s |
| Ø40 layer by layer (`lasertr_d40`), 2 runs | 1.3 | 2.6 mm | 36,748 | implicit Euler, 0.5 s, 110 layers | 181 s |
| Three-bar layer by layer (`lasertr_t3`), 2 runs | 1.3 | 3.25 mm | 51,842 | implicit Euler, 1 s, 24 layers | 212 s |
| Laser sweep checks (`conv_laser_*_1.0`), 3 powers | 1.0 | 2.0 / 2.5 mm | 56,120 / 78,897 | steady | 178 / 357 s |
| Ø40 warm-up checks (`conv_warmup_d40_1.0`, `_dt1`) | 1.0 / 1.3 | 2.0 / 2.6 mm | 56,120 / 36,748 | 2 s / 1 s, to 1,200 s | 580 / 278 s |
| Three-bar warm-up checks (`conv_warmup_t3_1.0`, `_dt1`) | 1.0 / 1.3 | 2.5 / 3.25 mm | 78,897 / 51,842 | 2 s / 1 s, to 1,500 s | 937 / 512 s |
| Warm-up third level (`conv_warmup_d40_0.8`, `conv_warmup_t3_0.85`) | 0.8 / 0.85 | 1.6 / 2.1 mm | 86,604 / 111,862 | 2 s | 1,057 / 1,707 s |
| Layer-by-layer checks (`conv_lasertr_*_1.0`), 60 % absorbed | 1.0 | 2.0 / 2.5 mm | 56,120 / 78,897 | 0.5 s / 1 s | 348 / 340 s |
| Ø25 sleeve set point and warm-up (`steady_d25`, `warmup_d25`) | 1.0 / 1.3 | 1.6 / 2.1 mm | 60,767 / 39,199 | steady / 2 s | 200 / 202 s |
| Block 20 K low (`lever_d40`, `lever_t3`) | 1.3 | 2.6 / 3.25 mm | 36,748 / 51,842 | steady sweeps | 140 / 282 s |
| Their checks (`conv_lever_*_0.8`, `conv_steady_d25_0.8`, `conv_warmup_d25_dt1`) | 0.8 / 1.3 | 1.6 / 2.0 / 1.3 / 2.1 mm | 86,604 / 125,337 / 95,046 / 39,199 | steady / 1 s | 295 / 620 / 260 / 370 s |

## Convergence checks

Each row compares a coarser mesh with a finer one (or a longer time step with a shorter one); the full list is in
[`convergence.csv`](convergence.csv). Change is (fine - coarse) / coarse.

| Check | Quantity | Coarse | Fine | Change |
|---|---|---:|---:|---:|
| Ø40 set point, mesh 2.6 to 2.0 mm (36,748 to 56,120 nodes) | heater power | 56.799 W | 56.732 W | -0.12 % |
|  | plate heater | 10.786 W | 10.776 W | -0.09 % |
|  | block heater | 46.012 W | 45.957 W | -0.12 % |
|  | plate thermocouple | 201.72 °C | 201.73 °C | +0.00 % |
| Ø40 set point, mesh 2.0 to 1.4 mm (56,120 to 114,090 nodes) | heater power | 56.732 W | 56.662 W | -0.12 % |
|  | plate heater | 10.776 W | 10.716 W | -0.56 % |
|  | block heater | 45.957 W | 45.946 W | -0.02 % |
|  | plate thermocouple | 201.73 °C | 201.73 °C | +0.00 % |
| Three-bar set point, mesh 3.25 to 2.5 mm (51,842 to 78,897 nodes) | heater power | 107.84 W | 107.79 W | -0.05 % |
|  | plate heater | 30.484 W | 30.572 W | +0.29 % |
|  | block heater | 77.356 W | 77.215 W | -0.18 % |
|  | plate thermocouple | 201.56 °C | 201.57 °C | +0.00 % |
| Three-bar set point, mesh 2.5 to 2.0 mm (78,897 to 125,337 nodes) | heater power | 107.79 W | 106.9 W | -0.82 % |
|  | plate heater | 30.572 W | 30.655 W | +0.27 % |
|  | block heater | 77.215 W | 76.247 W | -1.25 % |
|  | plate thermocouple | 201.57 °C | 201.57 °C | +0.00 % |
| Ø40 warm-up, mesh 2.6 to 2.0 mm (36,748 to 56,120 nodes) | substrate at 199 °C | 6.4 min | 6.4 min | +0.00 % |
|  | block at 199 °C | 9.5333 min | 9.5333 min | +0.00 % |
|  | substrate overshoot | 1.4 K | 1.38 K | -1.43 % |
| Ø40 warm-up, mesh 2.0 to 1.6 mm (56,120 to 86,604 nodes) | substrate at 199 °C | 6.4 min | 6.4 min | +0.00 % |
|  | block at 199 °C | 9.5333 min | 9.5333 min | +0.00 % |
|  | substrate overshoot | 1.38 K | 1.42 K | +2.90 % |
| Ø40 warm-up, time step 2 s to 1 s | substrate at 199 °C | 6.4 min | 6.3833 min | -0.26 % |
|  | block at 199 °C | 9.5333 min | 9.5167 min | -0.17 % |
|  | substrate overshoot | 1.4 K | 1.43 K | +2.14 % |
| Three-bar warm-up, mesh 3.25 to 2.5 mm (51,842 to 78,897 nodes) | substrate at 199 °C | 8.8667 min | 8.8333 min | -0.38 % |
|  | block at 199 °C | 15.1 min | 14.933 min | -1.10 % |
|  | substrate overshoot | 1.22 K | 1.28 K | +4.92 % |
| Three-bar warm-up, mesh 2.5 to 2.12 mm (78,897 to 111,862 nodes) | substrate at 199 °C | 8.8333 min | 8.8333 min | +0.00 % |
|  | block at 199 °C | 14.933 min | 14.8 min | -0.89 % |
|  | substrate overshoot | 1.28 K | 1.25 K | -2.34 % |
| Three-bar warm-up, time step 2 s to 1 s | substrate at 199 °C | 8.8667 min | 8.85 min | -0.19 % |
|  | block at 199 °C | 15.1 min | 15.033 min | -0.44 % |
|  | substrate overshoot | 1.22 K | 1.26 K | +3.28 % |
| Ø40 laser sweep, mesh 2.6 to 2.0 mm (36,748 to 56,120 nodes) | rise at 14 W absorbed | 9.27 K | 9.2 K | -0.76 % |
|  | rise at 34.6 W absorbed | 40.3 K | 40.14 K | -0.40 % |
|  | rise at 69.3 W absorbed | 107 K | 106.85 K | -0.14 % |
|  | laser heat for +10 K | 14.485 W | 14.533 W | +0.33 % |
| Three-bar laser sweep, mesh 3.25 to 2.5 mm (51,842 to 78,897 nodes) | rise at 46 W absorbed | 10.27 K | 10.27 K | +0.00 % |
|  | rise at 62.6 W absorbed | 18.59 K | 18.63 K | +0.22 % |
|  | rise at 125.2 W absorbed | 60.71 K | 60.88 K | +0.28 % |
|  | laser heat for +10 K | 44.78 W | 44.78 W | +0.00 % |
| Ø40 layer by layer, mesh 2.6 to 2.0 mm (36,748 to 56,120 nodes) | drift at the end, 60 % absorbed | 96.09 K | 95.8 K | -0.30 % |
|  | swing in a layer, 60 % absorbed | 21.31 K | 20.55 K | -3.57 % |
| Three-bar layer by layer, mesh 3.25 to 2.5 mm (51,842 to 78,897 nodes) | drift at the end, 60 % absorbed | 52.86 K | 53.01 K | +0.28 % |
|  | swing in a layer, 60 % absorbed | 8.56 K | 8.6 K | +0.47 % |
| Ø40 block 20 K low, mesh 2.6 to 1.6 mm (36,748 to 86,604 nodes) | rise at 20 W absorbed | 0.05 K | 0.07 K | +40.00 % |
|  | rise at 27.5 W absorbed | 11.38 K | 11.39 K | +0.09 % |
|  | laser heat for +10 K | 26.586 W | 26.579 W | -0.03 % |
| Three-bar block 20 K low, mesh 3.25 to 2.0 mm (51,842 to 125,337 nodes) | rise at 75 W absorbed | 6.65 K | 6.73 K | +1.20 % |
|  | rise at 90 W absorbed | 14.18 K | 14.3 K | +0.85 % |
|  | laser heat for +10 K | 81.673 W | 81.48 W | -0.24 % |
| Ø25 set point, mesh 1.6 to 1.28 mm (60,767 to 95,046 nodes) | heater power | 57.836 W | 57.752 W | -0.15 % |
|  | plate heater | 7.34 W | 7.281 W | -0.80 % |
|  | block heater | 50.496 W | 50.471 W | -0.05 % |
|  | plate thermocouple | 202.38 °C | 202.39 °C | +0.00 % |
| Ø25 warm-up, time step 2 s to 1 s | substrate at 199 °C | 8.4333 min | 8.4333 min | +0.00 % |
|  | block at 199 °C | 11.367 min | 11.383 min | +0.15 % |
|  | substrate overshoot | 1.38 K | 1.41 K | +2.17 % |

**Verdicts.**
- *Set point (heater power):* converged. Under 0.3 % from scale 1.3 to 1.0 on both beds, and 0.12 % from 1.0 to 0.7
  on the Ø40 (the plate heater alone 0.56 %, 0.06 W). On the three-bar bed the step from 1.0 to 0.8 lowers the total
  by 0.82 % (0.9 W), almost all in the block heater (-1.25 %, 1.0 W); the plate heater and the plate thermocouple do
  not move. That change does not shrink monotonically (-0.05 %, then -0.82 %), so the three-bar heater power is good
  to about 1 W (1 %), not better. The supply has 3.7 to 5.3 times the held power, so this does not matter.
- *Laser sweeps (the plate's rise, and the laser heat that gives +10 K, which every dwell and build-time number
  rests on):* converged. From scale 1.3 to 1.0 the rise changes by under 0.8 % at every power checked and the +10 K
  power by 0.33 % (Ø40) and 0.00 % (three-bar bed).
- *Ø40 warm-up:* converged. Scale 1.3 to 1.0 leaves the times to 199 °C unchanged at the 2 s step; halving the step
  to 1 s shortens them by 1 s (0.2 %). The overshoot moves by 0.02 to 0.03 K.
- *Three-bar warm-up (all eight cartridges):* converged. Scale 1.3 to 1.0 (51,842 to 78,897 nodes) shortens the
  block's time to 199 °C by 10 s (1.1 %) and the substrate's by 2 s; a 1 s step instead of 2 s shortens them by 4 s
  and 1 s. The overshoot moves by 0.04 to 0.06 K.

- *Three-bar warm-up, third level:* scale 1.0 to 0.85 (78,897 to 111,862 nodes) leaves the substrate's time
  unchanged and shortens the block's by 8 s (0.9 %). Ø40 warm-up from scale 1.0 to 0.8 (56,120 to 86,604 nodes): both
  times unchanged at the 2 s step. Converged.
- *Layer by layer, 60 % absorbed:* converged. Scale 1.3 to 1.0 moves the drift at the end of the run by 0.3 K on
  both beds (-0.30 % Ø40, +0.28 % three-bar). The swing within a layer moves by 0.8 K (-3.6 %) on the Ø40 and
  0.04 K on the three-bar bed; the swing is a surface effect at the footprints and is the least converged number
  here, which is one reason the tables use layer means.

- *Block held 20 K low (finding: the laser heat allowed for +10 K):* converged. Rerun at scale 0.8 on the two powers
  that bracket +10 K (Ø40: 20 and 27.5 W, 86,604 nodes, 295 s; three-bar: 75 and 90 W, 125,337 nodes, 620 s), the
  allowed heat moves from 26.59 to 26.58 W (-0.03 %) on the Ø40 and from 81.67 to 81.48 W (-0.24 %) on the three-bar
  bed. The rise at 20 W on the Ø40 reads +40 % only because it is 0.05 against 0.07 K.
- *Ø25 sleeve:* converged. Set point at scale 0.8 (60,767 to 95,046 nodes, 260 s): 57.84 to 57.75 W (-0.15 %), the
  sleeve's cartridge 7.34 to 7.28 W (-0.8 %). Warm-up at a 1 s step instead of 2 s (39,199 nodes, 370 s): the
  substrate's time unchanged at 8.4 min, the block's 1 s longer (0.15 %).

**Not checked:** FT-1V's and FT-0's set points (they rest on the Ø40 check).

**Extra cases** (`steady_d25`, `warmup_d25`, `lever_d40`, `lever_t3`):
- The Ø25 sleeve in the Ø40 well holds 200 °C with 7.3 W in its one 50 W cartridge and 50.5 W in the block
  (57.8 W in all; `thermal_t3.md`: 7.4 and 49.7 W). From 20 °C its substrate is at 199 °C after 8.4 min and the
  block after 11.4 min (8.4 and 11.2 min in the repo).
- With the block held 20 K below the plate and the plate heater off during the build, the laser heat allowed for
  +10 K rises from 14.5 W to 26.6 W on the Ø40 (repo 26.7 W) and from 45.5 W to 81.7 W on the three-bar bed (repo
  82.3 W). That roughly halves the dwell on both beds.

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
