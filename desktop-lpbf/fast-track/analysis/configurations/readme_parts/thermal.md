## 2. Thermal: heaters, plate drift over a build, heat into the box and the window

Scripts: `thermal_fe.py`, `thermal_window.py`, `thermal_table.py`, `thermal_plots.py`. Data and the full write-up:
[`thermal/README.md`](thermal/README.md). Status: `simulated` for the finite-element cases run today,
`hand calculation` for the per-laser scaling and the window, `from repo` where a case has not been re-run.

**What was computed.** The heated bed of each machine in the repo's thermal finite-element code: the heater power
that holds 200 °C, the warm-up, and how far the plate runs above 200 °C for a given laser heat. From that, for each
laser at its own process point: the plate's rise over a build with no pause between layers, the pause (dwell) that
keeps it within 10 K, and the build time with that dwell. Separately: the laser light the bed does not absorb, which
heats the box, and the heating of the window and cover slide, which moves the focus.

**What it shows.**

- **The heaters have power to spare.** Holding 200 °C takes 57 W on the Ø40 bed (58 W in the vacuum cube, and 57 to
  62 W on `FT-0`'s bench, in 39 °C box air and in 25 °C room air) and 108 W on the three-bar bed, against 300 W and
  400 W of cartridges. From 20 °C the Ø40 plate reaches 199 °C in 6.4 min and its block in 9.5 min; the three-bar
  plate takes 8.9 min and its block 15.1 min. The Ø25 sleeve in the Ø40 well holds 200 °C with 58 W and warms up in
  8.4 min (block 11.4 min).
- **The box fan is needed, not optional.** With it on, the recoater stage's hottest point is 39 °C in the box and
  36 °C in the cube, under the stage's 50 °C rating. With it off the model gives 71 °C and 61 °C.
- **The plate's cooling, not the laser, sets the build time.** The Ø40 plate runs 10 K hot at 14.5 W of absorbed
  laser heat, and the three-bar plate at 45.5 W. A build with no dwell puts in more, 35 to 69 W on the Ø40 bed and
  63 to 125 W on the three-bar bed (30 to 60 % of the laser energy absorbed), so the Ø40 plate ends 40 to 107 K hot
  and the three-bar plate 19 to 61 K hot.
- **Layer-by-layer runs agree with those steady values and show how fast the plate gets there.** At 30 % absorbed
  the plate is 40.6 K hot after 110 layers on the Ø40 bed (steady: 40.4 K) and 18.9 K hot after 24 layers on the
  three-bar bed (steady: 18.6 K). At 60 % it is 96 K and 53 K hot at the end of those runs and still rising toward
  107 K and 61 K. In all four runs the plate passes +10 K within the first three layers.
- **With the dwell that holds 10 K, every laser gives about the same build time:** 5.5 to 6.2 h for the three bars
  in AlSi10Mg at 30 % absorbed, against 3.0 to 5.2 h with no dwell, and 1.4 to 1.6 h for the Ø40 bed's first
  coupons, against 0.5 to 0.7 h. A stronger laser shortens the scan and lengthens the dwell by the same amount. At
  60 % absorbed the times double.
- **A cooler block lets the plate shed about twice the heat.** With the block held 20 K below the plate and the
  plate's own heater off during the build, the laser heat that keeps the plate within 10 K rises from 14.5 to
  26.6 W on the Ø40 bed and from 45.5 to 81.7 W on the three-bar bed, which roughly halves the dwell. Both numbers
  hold within 0.3 % on a finer mesh. These two cases are in [`thermal/README.md`](thermal/README.md), not in the
  table.
- **Heat into the box:** the heaters put 52 to 56 W into the box air. The laser light the bed does not absorb adds 70
  to 105 W on the Ø40 bed and 114 to 220 W on the three-bar bed, averaged over a layer with no dwell.
- **A clean window moves the focus by under 1 mm at any power,** against a Rayleigh range of 3.9 mm: 0.09 to
  0.23 mm in the box, 0.05 to 0.11 mm on the three-bar bed and 0.30 to 0.75 mm in the vacuum cube, from 200 to
  500 W.
- **The vacuum cube is the weak point for the optics.** Its window sits about 100 mm higher, so the same heating
  moves the focus 3.3 times as far. With a coating at the bound for "clean" (0.1 % absorbed a face) the focus moves
  3.65 mm at 500 W, where the spot would be about 40 % wider.

![Three-bar build time by laser](plots/thermal-t3-build-time-by-laser.png)

**How the numbers are made.** Steady and transient heat conduction on linear tetrahedra, each body meshed from the
CAD, heaters under their control loops, argon and box air as heat-transfer coefficients, radiation to the box, and
the laser as a uniform flux over the scanned area. Mesh sizes, node counts and time steps are in the area's README.
The numbers agree with the repo's earlier thermal results to within 4 %. The set points, laser sweeps, warm-ups,
layer-by-layer runs, cooler-block cases and the Ø25 sleeve each have a mesh check, and the warm-ups a time-step check
(section 8). Powers, times and plate rises change by 1.3 % or less. Small quantities change more: the warm-up's
overshoot (1.2 to 1.4 K) by up to 5 %, the swing within a layer on the Ø40 bed by 3.6 %, and one plate rise of
0.05 K (the cooler block at 20 W) by 0.02 K.

**Limits.**

- The share of the laser energy the plate absorbs is a range (30 to 60 %), not a measurement, and every drift and
  dwell number scales with it. It is a different quantity from the melt-pool model's absorptivity (0.20 for
  AlSi10Mg), which describes the track and not the whole plate.
- 10 K is the band chosen here. A lab that accepts a hotter plate needs less dwell.
- The melt pool is not resolved, so the swing within a layer (11 to 22 K on the bare Ø40 substrate in the repo's
  earlier runs) is not in the drift numbers, which are layer means.
- The window numbers depend on a coating absorption that has not been measured.
- `FT-0` has a heater set point only: it has no recoater or piston stage in the model and no build cycle, so no
  drift numbers. `FT-1V` uses the Ø40 bed's warm-up and drift, since it carries the same cassette. `PR266` has no
  thermal number in the repo.
