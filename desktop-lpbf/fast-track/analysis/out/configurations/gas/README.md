# Gas flow over the bed for each configuration

Made by [`gas_cases.py`](../../../configurations/gas_cases.py), [`gas_run_case.sh`](../../../configurations/gas_run_case.sh),
[`gas_post.py`](../../../configurations/gas_post.py), [`gas_spatter.py`](../../../configurations/gas_spatter.py) and
[`gas_plots.py`](../../../configurations/gas_plots.py) on 2026-12-11, on today's CAD (`cad/ft_model.py` with PR 364
merged). `results.json` holds one record per configuration, metric and mesh, the `convergence` list, and the meta data
(meshes, monitors, the spatter settings). Records copied from `analysis/out/cfd/` by
[`gas_table.py`](../../../configurations/gas_table.py) are marked `from repo`; every record re-run today is marked
`simulated`. The one row per configuration and metric that the comparison table quotes has `"headline": true`.
[`convergence.csv`](convergence.csv) lists each mesh check, and `spatter_<config>_<mesh>.csv` gives the spatter shares
per alloy, size, launch speed and launch angle. FT-0 has the same box, slot nozzle, collector, Ø40 plate and 27 L/min
as FT-1, so it carries FT-1-d40's records with a note; it was not run on its own.

## What it shows

- **The argon sheet over the Ø40 bed runs at about 2.5 to 2.6 m/s, 3 mm up, in both enclosures, but the meshes
  do not yet agree on it.** In the Saginaw box the mean over the Ø30 build area is 2.37, 2.49 and 2.63 m/s on the
  coarse, medium and fine meshes (74,331, 256,478 and 475,156 cells). In FT-1V's 12 in. cube it is 2.33, 2.49 and
  2.56 m/s (69,056, 237,119 and 446,655 cells). The box and the cube differ by less than 0.01 m/s on the medium mesh
  and by 0.06 m/s (2.5 %) on the fine one, less than the change between meshes, so the enclosure does not measurably
  change the sheet. The speed falls from about 2.7 m/s at the nozzle side to about 2.3 m/s at the collector side.
- **The three-bar bed (FT-1T3, 86 L/min) runs faster: 2.91 m/s mean over the three blanks** on today's CAD (coarse
  mesh, 227,542 cells), with 91 % of the blanks' area at 2.5 m/s or more. The repo's study of the same nozzle fix
  gives 2.86, 2.86 and 2.85 m/s on its three meshes (218,598 to 1,484,313 cells).
- **The shear at the powder is inside the band where loose 63 µm powder can start to lift on every bed.** The band
  runs from 0.0525 Pa (Shao and Lu, cohesion 1.65e-4 N/m) to 0.1179 Pa (cohesion 5e-4 N/m). The peak on the Ø40 build
  area is 0.064 Pa (box) and 0.067 Pa (cube), both on the fine mesh: 123 and 128 % of the band's bottom, 55 and 57 %
  of its top. On the three-bar bed the repo's fine mesh gives 0.106 Pa (202 % of the bottom, 90 % of the top), and
  today's coarse T3 case gives 0.122 Pa, 104 % of the top, over 0.4 % of the blanks' area.
- **The gas carries most spatter off and cuts what falls back on the part by a factor of 10 or more.** With droplets
  of 10 to 150 µm launched at 1, 3 and 10 m/s and 30 to 90 deg (equal weights), on the Ø40 bed in the box (fine mesh):
  AlSi10Mg, 3.3 % land back on the build area against 52 % in still argon, and 71 % reach the outlet side; 316L,
  3.0 % against 37 %, and 57 % reach the outlet side. Droplets of 60 µm and less are almost all carried off; at
  100 and 150 µm about a third fly up out of the sheet and end on the walls and roof, and 9 % (AlSi10Mg) to 19 %
  (316L) of them reach the cover slide, mostly from launches at 3 and 10 m/s. The cube (fine mesh) gives the same
  shares within 2 points: 2.6 % (AlSi10Mg) and 2.7 % (316L) back on the build area, 74 % and 58 % to the outlet side. On the three-bar bed (coarse mesh) 6.2 % of AlSi10Mg and 6.0 % of 316L land back on the blanks, against
  59 % and 42 % in still argon.
- **The largest size that the gas clears (under 5 % back on the build area for it and every smaller size)** is
  100 µm for AlSi10Mg in the box and the cube, and 30 µm for 316L in the box (its 60 µm droplets leave 6.7 % on the
  build area on the medium mesh) but 100 µm in the cube. On the three-bar bed it is 60 µm (AlSi10Mg) and 30 µm (316L).
- **Fume tracers released 0.5 to 3 mm over the build area reach the collector on the first pass:** 94 % (box,
  medium), 100 % (box, fine), 96 % (cube, medium), 98 % (cube, fine) and 86 % (three-bar bed, today's coarse case); none escapes into
  the box on the Ø40 bed, 0.3 % on the three-bar bed.

![](../plots/gas-mesh-check-sheet-speed.png)

![](../plots/gas-bed-shear-vs-pickup.png)

![](../plots/gas-spatter-alsi10mg-d40.png)

![](../plots/gas-spatter-316l-d40.png)

![](../plots/gas-spatter-alsi10mg-t3.png)

## How the numbers are made

- **Geometry.** `analysis/cfd/geom.py` run on today's CAD through `gas_cases.py geom` (geom.py itself is not edited).
  Two adaptations were needed and are made in `gas_cases.py`. The cube's frame was renamed when it was redrawn (#350),
  so its name is mapped back. For the three-bar bed, today's CAD runs the exhaust as two separate lines (a 3/8 in.
  stub bonded in each end port, an SS-810-6-6 reducing union, a 1/2 in. line to a bulkhead), and its argon feed tube
  is hollow and bonded into a socket in the feed boss. geom.py expects solid obstacles that start at the port ends and
  at the feed bore's front end, whose end discs are the outlets and the inlet. So the stubs are left out, each union
  is drawn as a solid Ø22 mm cylinder from the port end (|x| 73.5 mm) to |x| 123 mm, the two 1/2 in. lines stand in
  for the old tee and main, and a solid Ø9.5 mm plug with the Ø6.6 mm bore carried on to y -60 mm closes the feed
  tube's first leg. The exhaust tee, check valve and filter are outside the box and not modeled.
- **Solver.** OpenFOAM v2406 (`opencfd/openfoam-run:2406`), simpleFoam, steady, k-omega SST, isothermal argon at
  1.65 kg/m3 and 22.6 µPa s, the settings of the round-3 case `v2-sst` (`make_case.py --kind cross --model sst`).
  One core per case.
- **Boundary conditions.** A fixed flow at the nozzle's inlet: 27 L/min for the Ø40 bed (2.5 m/s mean in the
  45 x 4 mm slot) and 86 L/min for the three-bar bed (2.99 m/s mean in the 120 x 4 mm slot). Fixed pressure at the
  collector's port (the Ø40) or at its two port ends (T3). No-slip walls with wall functions; the bed is the block's
  top face, with 3 prism layers asked for.
- **Meshes.** snappyHexMesh; only the background cell changes between levels (make_case's `--res` factor, which
  scales every refinement level with it): coarse x 1.6, medium x 1.0 (the round-3 mesh), fine x 0.8. In
  `convergence.csv`, h is the geometric mean of the background cell's three edges (11.7, 7.3 and 5.8 mm for the Ø40
  cases), and "nodes" is the cell count.

| Case | Cells | Max non-orthogonality (deg) | Max skewness | Failed checks | Bed layers meshed (of 3) | Iterations | Solve time (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Box, coarse | 74,331 | 67.4 | 8.41 (4 faces) | 1 (skewness) | 2.67 | 600 | 292 |
| Box, medium | 256,478 | 65.0 | 4.25 (2 faces) | 1 (skewness) | 2.90 | 600 | 1,007 |
| Box, fine | 475,156 | 68.1 | 7.84 (74 faces) | 1 (skewness) | 2.97 | 600 | 2,049 |
| Cube, coarse | 69,056 | 72.0 | 5.42 (33 faces) | 1 (skewness) | 2.85 | 600 | 266 |
| Cube, medium | 237,119 | 65.0 | 5.52 (7 faces) | 1 (skewness) | 2.84 | 600 | 930 |
| Cube, fine | 446,655 | 65.0 | 6.29 (11 faces) | 1 (skewness) | 2.94 | 600 | 1,699 |
| T3, coarse | 227,542 | 65.0 | 8.40 (6 faces) | 2 (skewness; 90 incorrectly oriented face pyramids) | 2.86 | 800, fields averaged over the last 300 | 1,409 |

- **Iterations and run convergence.** Each Ø40 case ran 600 iterations, each finer mesh started from the coarser
  solution (`mapFields`); the T3 case ran 800 from rest and averages its fields over iterations 500 to 800, as the
  repo's T3 cases do, because the distributor's jets keep the iterates from settling. A run counts as settled when
  the speed probes 1, 3 and 5 mm over the bed's center, the two side probes, and the outlet flow drift by less than
  1 % between the last two tenths of the iterations. Every run here passes (largest drift 0.6 %); the probe under the
  cover slide sits at about 0.01 m/s and drifts by tens of percent of that, which is not counted. Final initial
  residuals are 1.1e-3 or less for pressure in every case.
- **Fume.** `analysis/cfd/post.py` (Ø40) and `post_t3.py` (T3) tracers: massless points released 0.5 to 3 mm over the
  build area (Ø40: 2,730) or the plate (T3: 5,600), followed through the mean flow to the collector.
- **Spatter** (`gas_spatter.py`). One-way inertial droplets through the steady mean velocity, resampled on a
  0.5 x 0.5 x 0.25 mm grid near the bed and a 2 mm grid elsewhere. AlSi10Mg (2,400 kg/m3) and 316L (7,000 kg/m3);
  10, 30, 60, 100 and 150 µm; launched 0.05 mm above random points of the build area (Ø30 on the Ø40 plate; the three
  104 x 13 mm blanks on the T3 plate) at 1, 3 and 10 m/s and 30, 60 and 90 deg, 600 launches per alloy, size and
  speed, 18,000 in all, repeated in still argon. Schiller-Naumann drag, gravity and buoyancy; no turbulent
  dispersion, no bounce (a droplet ends where it first meets a solid), no cooling. Random numbers from numpy's
  `default_rng(20261211)`. A droplet counts as **reaching the outlet side** when it enters the collector's opening or
  first meets any surface past the plate's downstream edge; in still argon only the launch itself takes it there.
  A bug was fixed before any run: the gravity term was indexed over all droplets instead of the ones still flying.

## Convergence checks

`results.json`'s `convergence` list gives every metric per case, with the values on each mesh, the change between the
two finest meshes in percent of the finer value (for shares, also in percentage points), the Celik et al. (2008)
classification where three meshes exist, and a verdict: settled within 2 %, within 5 %, within 10 % ("use with
care"), or not settled.

| Case | Quantity | Coarse | Medium | Fine | Change, two finest | Verdict |
|---|---|---:|---:|---:|---:|---|
| Ø40, Saginaw box | Mean sheet speed, 3 mm (m/s) | 2.372 | 2.491 | 2.629 | +5.3 % | within 10 %; still rising, no order |
| Ø40, Saginaw box | Peak bed shear (Pa) | 0.0755 | 0.0705 | 0.0644 | -9.4 % | within 10 %; still falling |
| Ø40, Saginaw box | Fume caught (%) | 87.9 | 94.4 | 100.0 | +5.6 points | not settled |
| Ø40, Saginaw box | AlSi10Mg spatter back on the build area (%) | 1.81 | 3.29 | 3.26 | -0.03 points | settled |
| Ø40, Saginaw box | 316L spatter back on the build area (%) | 2.22 | 3.23 | 2.99 | -0.24 points | settled |
| Ø40, 12 in. cube | Mean sheet speed, 3 mm (m/s) | 2.329 | 2.486 | 2.565 | +3.1 % | within 5 %; monotone but order 0.62, GCI 26 % |
| Ø40, 12 in. cube | Peak bed shear (Pa) | 0.0659 | 0.0701 | 0.0674 | -4.0 % | within 5 %; up then down, no extrapolation |
| Ø40, 12 in. cube | Fume caught (%) | 96.0 | 96.2 | 98.0 | +1.8 points | settled within 3 points |
| Ø40, 12 in. cube | AlSi10Mg spatter back on the build area (%) | 2.74 | 2.76 | 2.61 | -0.15 points | settled |
| Ø40, 12 in. cube | 316L spatter back on the build area (%) | 2.78 | 2.86 | 2.71 | -0.15 points | settled |
| T3, repo's fix study | Mean sheet speed over the blanks (m/s) | 2.864 | 2.861 | 2.849 | -0.4 % | settled (repo) |
| T3, repo's fix study | Peak shear over the blanks (Pa) | 0.1043 | 0.1035 | 0.1059 | +2.3 % | within 5 % (repo) |
| T3, today's CAD | Mean sheet speed over the blanks (m/s) | 2.907 | | | +1.5 % against the repo's coarse | one mesh only |
| T3, today's CAD | Peak shear over the blanks (Pa) | 0.1222 | | | +17 % against the repo's coarse | one mesh only |

**Richardson extrapolation and GCI (Celik et al. 2008)** on the three finest meshes, with refinement ratios 1.25
(medium to fine) and 1.6 (coarse to medium):

- Box, sheet speed: not in the asymptotic range. The change from medium to fine (+0.138 m/s) is larger than from
  coarse to medium (+0.119 m/s) although the refinement step is smaller, so no observed order, extrapolated value or
  GCI can be given.
- Box, peak shear: the same (-0.0061 Pa against -0.0050 Pa); no estimate.
- Cube, sheet speed: monotone, with an observed order of 0.62 (the schemes are second order), an extrapolated value
  of 3.1 m/s and a GCI of 26 % on the fine mesh (1.90 to 3.23 m/s). An order this far below 2 means the meshes are
  not in the asymptotic range either, so the extrapolation is not a usable estimate; it is given only as the
  method's output.
- Cube, peak shear: oscillatory (up from coarse to medium, down from medium to fine), spread 0.0043 Pa; no
  extrapolation.

Why the meshes are not in the asymptotic range: every refinement level scales with the background cell, and the
4 mm high sheet sits in the level-3 zone, whose cells are 0.81, 0.50 and 0.40 mm high on the coarse, medium and fine
meshes. That puts only 5, 8 and 10 cells across the slot's height, and the sheet's speed 3 mm up depends on how fast
the jet spreads, which numerical diffusion on so few cells controls. The bed's prism layers also thin with the mesh
(0.71, 0.51 and 0.42 mm in the box), which moves the first cell's wall distance and so the wall function's
regime, and with it the peak shear.

Plain verdict. **Neither Ø40 case is mesh-converged for the sheet speed or the peak shear.** The box's sheet speed
rises by about 5 % and its peak shear falls by about 8 % at each refinement, with no sign of slowing. The cube's
sheet speed rises by 6.3 % and then 3.1 %, and its peak shear moves by 6 % and then -4 %. So the fine meshes'
2.63 and 2.56 m/s, and 0.064 and 0.067 Pa, carry an uncertainty of at least 5 %, and probably more. The repo's
single-mesh 2.50 m/s for the box came from the medium mesh. Both enclosures now quote their fine mesh as the
headline, so the box and the cube are compared on the same mesh level. A fourth, finer box mesh (x 0.63) is running
to see whether the change starts to shrink. **The three-bar bed's** mesh check is
the repo's three-mesh study of the same fix, which settles within 2 % for the sheet speed and 5 % for the peak shear;
today's CAD was run on its coarse mesh only, so it is not in `convergence.csv`. The spatter tracker itself was
checked on the box's medium field: halving the path step (0.4, 0.2, 0.1 mm) changes no share by more than 0.1 point,
and 96, 200 or 400 launches per group change the shares by at most 0.8 point.

## Limits

- Re-run today: the Ø40 bed in the box (three meshes, a fourth running) and in the cube (three meshes), the
  three-bar bed on the coarse mesh, and all spatter. Copied from `analysis/out/cfd/`: the three-bar bed's
  mesh study and its headline numbers (`ft1t3.json`, fine mesh of the fix), which the table still quotes because
  today's T3 case is coarse only.
- Today's T3 case differs from the repo's coarse case in two places: today's CAD (exhaust lines, feed socket) and my
  stand-ins for them. Its peak shear is 17 % higher (0.122 against 0.104 Pa), its mean sheet speed 1.5 % higher and
  its fume capture 2 points higher; whether the higher peak is the new CAD or the coarse mesh is not known until a
  finer T3 mesh is run. Its mesh has 90 incorrectly oriented face pyramids, which the repo's T3 meshes do not report.
- Steady RANS: no unsteady shedding, and the T3 fields are averages over iterations, not over time.
- The pick-up band is one correlation (Shao and Lu 2000) for 63 µm AlSi10Mg; 316L, finer cuts and a spread layer's
  real cohesion are not covered.
- Spatter: no bounce, no break-up, no cooling or solidification in flight, no turbulent dispersion, and launch
  speeds and angles with equal weights rather than a measured distribution. "Reaching the outlet side" includes
  droplets that land on any surface past the plate, not only those taken into the collector.
- The second flow for the cube (`gas_cases.py case cube medium --lpm 32.4 --tag q120`, 120 % flow) was not run.
