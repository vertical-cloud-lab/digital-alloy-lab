# Thermal: bed heaters, plate drift over a build, and heat into the box and the window

Made by [`thermal_fe.py`](../../../configurations/thermal_fe.py) (the finite-element cases),
[`thermal_window.py`](../../../configurations/thermal_window.py) (window and cover slide),
[`thermal_table.py`](../../../configurations/thermal_table.py) (the records) and
[`thermal_plots.py`](../../../configurations/thermal_plots.py) on 2026-12-11. The finite-element cases are in
[`fe_cases.json`](fe_cases.json), the window cases in [`window_lens.json`](window_lens.json), the records in
[`results.json`](results.json) and the mesh and time-step checks in [`convergence.csv`](convergence.csv).

STATUS_LINE

## What it shows

WHAT_IT_SHOWS

![](../plots/thermal-heater-power-by-bed.png)

![](../plots/thermal-plate-rise-vs-laser-heat.png)

![](../plots/thermal-t3-build-time-by-laser.png)

![](../plots/thermal-window-focus-shift.png)

PLOT_TRACE

## How the numbers are made

**Model.** `thermal_fe.py` imports the repo's own thermal finite-element code,
[`analysis/fea/ft_thermal.py`](../../../fea/ft_thermal.py), without changing it, and points its scratch output at
`/tmp`. That code meshes each body of the bed from the CAD (`cad/ft_model.py` as checked out on this branch, after
PR 364's integration) with gmsh as linear tetrahedra and solves steady and transient heat conduction with its own
sparse solver. CalculiX is not used: `ft_thermal.py` is the repo's thermal solver, and the earlier results in
[`../../fea/thermal.md`](../../fea/thermal.md) and [`../../fea/thermal_t3.md`](../../fea/thermal_t3.md) were made
with it. The CAD's vendor passes (the motion stages' and the electrical parts' bought geometry) are turned off for
the thermal mesh, as the wrapper's docstring explains, so the stage bodies are the parametric stand-ins the thermal
model was built on.

**Beds.** The Ø40 bed (FT-1; FT-0 and FT-1V carry the same cassette) and the 112 x 51 mm three-bar bed of FT-1T3
(MK-27 nozzle and collector as drawn, on 2 mm PEEK base plates). FT-1V is the same cassette in the vacuum cube with
cube air at 36 °C with the fan.

**Boundary conditions.** Heaters under the control worker's PI loops, the plate loop on its thermocouple and the
block loop on its thermocouple, both set so that the substrate top center and the block thermocouple sit at 200 °C.
Box air 39 °C with the fan and 71 °C without it, room 25 °C. Argon cross-flow over the bed (and on T3 through the
nozzle and collector, 86 L/min) as heat-transfer coefficients and a one-dimensional gas energy balance. Radiation to
the box with per-surface emissivities. Contacts as conductances (substrate to heater plate 2,000 W/m2K, an
estimate).

**Laser heat.** A uniform flux over the scanned footprints while the laser is on; the melt pool is not resolved.
Absorbed share 0.3 and 0.6 of the delivered energy, the range used in `thermal.md`. The reference builds are
`ft_thermal.py`'s: on the Ø40, the first coupons (746 J delivered a layer, 3.01 s of laser-on time in a 6.46 s layer,
333 layers for 10 mm); on T3, the three bars (8,321 J a layer, 33.0 s on in a 39.9 s layer, 366 layers for 11 mm).
The plate's drift with no dwell is the steady rise of the plate's layer mean at the build's mean absorbed power,
read off a steady sweep at 13 powers (Ø40, 5 to 100 W absorbed) and 15 powers (T3, 10 to 240 W). The dwell that
holds +10 K is the layer period at which the mean absorbed power equals the power that gives +10 K on that sweep.

**Per laser.** Each laser's best process point (power, area rate) is from
[`../process/results.json`](../process/results.json). A layer of the same build then takes
E = P x (E_ref / 255 W) x (125 mm2/s / area rate) of delivered energy, as `process_model.py` scales the build
times, over a no-dwell layer of that file's build time. The mean absorbed heat A x E / layer time goes into the
plate; the rest, (1 - A) x E / layer time, leaves the bed as reflected and scattered light into the box.

**Window and cover slide.** `thermal_window.py` uses `process/optics.py`'s conduction solve of a fused-silica disc
(rim at the mount temperature) and its paraboloid fit of the optical path over the beam. Absorption: 20 ppm/cm in
the bulk plus 200 ppm a face (clean) or 0.1 % a face (worst clean case); a sooted slide at 1 % and 2 % is in
`window_lens.json` but not in the headline. Two beams: parked until steady (a bound) and scanning a layer, the
second taken from the repo's own layer-1 runs at the build program's 255 W
([`process/out/optics_v2.json`](../../../../process/out/optics_v2.json),
[`process/out/ft1t3-optics.json`](../../../../process/out/ft1t3-optics.json)) scaled with the power and the
absorbed share, which those models are linear in. The spot growth at a shift dz is sqrt(1 + (dz / z_R)^2) with the
laser's own Rayleigh range from `lasers.csv`. Its check against `optics.py`'s own static case at 400 W differs by
0.0000 mm.

**Mesh and time steps.** Element size is set per body and scaled by a mesh scale (larger is coarser). The
substrate's element size is 2.0 mm on the Ø40 and 2.5 mm on T3 at scale 1.0.

MESH_TABLE

## Convergence checks

CONVERGENCE

## Limits

- The laser heat is a uniform flux over the footprints. The swing within a layer at the bare substrate (11 to 22 K
  on the Ø40 in `thermal.md`) is not in the drift numbers, which are layer means.
- The absorbed share is a range (0.3 to 0.6), not a measurement. Every drift and dwell number scales with it.
- The per-laser drift and dwell use the build's mean energy a layer; on the Ø40 the two 5 mm cubes finish halfway
  up, so the upper half of the build takes less heat than the mean.
- The substrate-to-plate contact (2,000 W/m2K) and the 0.1 mm plate-bore gap set the plate's path to the block.
  Both are estimates; `thermal.md` shows a graphite foil gains 16 %.
- The window numbers depend on the coating absorption, which is not measured. The scanning numbers are the repo's
  layer-1 runs scaled; they assume a 5 mm beam on the window for every laser.
- The stage and electrical parts are the thermal model's stand-ins, not the vendor geometry now in the CAD.
- PR 266's machine has no thermal number in the repo, so its rows are empty.

LIMITS_EXTRA
