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

- **The argon sheet over the Ø40 bed runs at about 2.6 m/s, 3 mm up, in both enclosures.** The table quotes the fine
  mesh for both: 2.63 m/s in the Saginaw box (475,156 cells) and 2.56 m/s in FT-1V's 12 in. cube (446,655 cells),
  mean over the Ø30 build area. A fourth, finer mesh of each (899,285 and 852,078 cells) gives 2.65 and 2.58 m/s,
  0.7 and 0.5 % above the fine mesh, so the sheet speed has settled in both. The box runs 2.5 to 2.7 % faster than
  the cube on the same mesh level, a small but consistent difference. The speed falls from about 2.75 m/s
  at the nozzle side to about 2.3 m/s at the collector side. The repo's 2.50 m/s for the box came from one medium
  mesh and was about 5 % low.
- **The three-bar bed (FT-1T3, 86 L/min) runs faster: about 2.9 to 3.0 m/s over the three blanks.** Today's CAD gives 2.91,
  2.93 and 3.02 m/s on its coarse, medium and fine meshes (227,542, 804,594 and 1,548,028 cells), with 91, 96 and
  100 % of the blanks' area at 2.5 m/s or more. The repo's study of the same nozzle fix, which the table quotes, gives 2.86,
  2.86 and 2.85 m/s on its three meshes (218,598 to 1,484,313 cells).
- **The shear at the powder is inside the range where loose 63 µm powder can start to lift on every bed; on the
  three-bar bed its peak reaches the top on today's fine mesh.** The range runs from 0.0525 Pa (Shao and Lu, cohesion 1.65e-4 N/m) to 0.1179 Pa (cohesion
  5e-4 N/m). The peak on the Ø40 build area is 0.064 Pa (box) and 0.067 Pa (cube) on the fine mesh: 123 and 128 % of
  the range's bottom, 55 and 57 % of its top. On the x 0.63 meshes it is 0.067 Pa (box) and 0.076 Pa (cube, 64 % of
  the top): the peak is a single-cell value and moves by up to 11 % between meshes. On the three-bar bed it is 0.106 Pa on the repo's fine mesh and 0.109 Pa
  on today's CAD at the medium level: about 205 % of the bottom and 90 to 92 % of the top. **Today's CAD on the fine
  mesh peaks at 0.142 Pa, 120 % of the top**, with 2.3 % of the blanks' area above the top (the area's 99th percentile
  is 0.124 Pa); its mean over the blanks is 0.068 Pa. The peak goes 0.122, 0.109 and 0.142 Pa over today's three
  meshes, so it has not settled, and the repo's fine mesh of the same fix (1,484,313 cells) gives 0.106 Pa. Treat
  the three-bar bed's peak as 0.11 to 0.14 Pa: at or above the range's top on small spots, not settled by the mesh.
- **The gas carries most spatter off and cuts what falls back on the part about tenfold.** With droplets of 10 to
  150 µm launched at 1, 3 and 10 m/s and 30 to 90 deg (equal weights), on the Ø40 bed in the box (fine mesh):
  AlSi10Mg, 3.3 % land back on the build area against 52 % in still argon, and 71 % reach the outlet side; 316L,
  3.0 % against 37 %, and 57 % reach the outlet side. Droplets of 60 µm and less are almost all carried off; at
  100 and 150 µm about a third fly up out of the sheet and end on the walls and roof, and 9 % (AlSi10Mg) to 19 %
  (316L) of them reach the cover slide, mostly from launches at 3 and 10 m/s. The cube (fine mesh) gives the same
  shares within 2 points: 2.6 % (AlSi10Mg) and 2.7 % (316L) back on the build area, 74 % and 58 % to the outlet side
  (3.3 and 3.2 % back, 72 and 57 % to the outlet side on its x 0.63 mesh).
  On the three-bar bed (today's CAD, medium mesh) 5.9 % of AlSi10Mg and 6.5 % of 316L land back on the blanks,
  against 59 % and 42 % in still argon (5.7 and 6.2 % on the fine mesh).
- **The largest size that the gas clears (under 5 % back on the build area for it and every smaller size)** is
  100 µm for AlSi10Mg in the box and the cube. For 316L it is 30 µm in the box (its 60 µm droplets leave 6.7 % on the
  build area) and 100 µm in the cube. On the three-bar bed it is 60 µm (AlSi10Mg) and 30 µm (316L).
- **Fume tracers released 0.5 to 3 mm over the build area reach the collector on the first pass:** 100 % (box,
  fine), 99 % (box, x 0.63 mesh), 98 % (cube, fine), 99 % (cube, x 0.63 mesh) and 90 % (three-bar bed, today's medium mesh; 86 and 96 % on its
  coarse and fine meshes). None escapes into the box on the Ø40 bed; 0.3 to 0.5 % escapes on the three-bar bed.
- **A 20 % higher flow in the cube (32.4 L/min, medium mesh)** raises the sheet speed from 2.49 to 2.96 m/s (+19 %)
  and the peak shear from 0.070 to 0.092 Pa (+31 %, 78 % of the lift range's top). Spatter back on the build area
  falls from 2.8 to 2.2 % (AlSi10Mg) and from 2.9 to 2.4 % (316L), and 316L droplets up to 150 µm are then cleared.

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
  One core per case, except the cube's x 0.63 case (3 cores).
- **Boundary conditions.** A fixed flow at the nozzle's inlet: 27 L/min for the Ø40 bed (2.5 m/s mean in the
  45 x 4 mm slot; 32.4 L/min in the higher-flow cube case) and 86 L/min for the three-bar bed (2.99 m/s mean in the
  120 x 4 mm slot). Fixed pressure at the collector's port (the Ø40) or at its two port ends (T3). No-slip walls
  with wall functions; the bed is the block's top face, with 3 prism layers asked for.
- **Meshes.** snappyHexMesh; only the background cell changes between levels (make_case's `--res` factor, which
  scales every refinement level with it): coarse x 1.6, medium x 1.0 (the round-3 mesh), fine x 0.8, and for the two
  Ø40 enclosures a fourth level at x 0.63. In `convergence.csv`, h is the geometric mean of the background cell's three edges
  (11.7, 7.3, 5.8 and 4.6 mm for the Ø40 cases), and "nodes" is the cell count. The table quotes the fine level for
  both Ø40 enclosures, so the box and the cube are compared on the same mesh; the x 0.63 level checks it.

| Case | Cells | Max non-orthogonality (deg) | Max skewness | Failed checks | Bed layers meshed (of 3), thickness | Iterations | Solve time (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Box, coarse | 74,331 | 67.4 | 8.41 (4 faces) | 1 (skewness) | 2.67, 0.71 mm | 600 | 292 |
| Box, medium | 256,478 | 65.0 | 4.25 (2 faces) | 1 (skewness) | 2.90, 0.51 mm | 600 | 1,007 |
| Box, fine | 475,156 | 68.1 | 7.84 (74 faces) | 1 (skewness) | 2.97, 0.42 mm | 600 | 2,049 |
| Box, x 0.63 | 899,285 | 69.2 | 5.97 (21 faces) | 1 (skewness) | 2.92, 0.33 mm | 600 | 4,247 |
| Cube, coarse | 69,056 | 72.0 | 5.42 (33 faces) | 1 (skewness) | 2.85, 0.74 mm | 600 | 266 |
| Cube, medium | 237,119 | 65.0 | 5.52 (7 faces) | 1 (skewness) | 2.84, 0.50 mm | 600 | 930 |
| Cube, fine | 446,655 | 65.0 | 6.29 (11 faces) | 1 (skewness) | 2.94, 0.42 mm | 600 | 1,699 |
| Cube, x 0.63 | 852,078 | 65.0 | 8.61 (14 faces) | 1 (skewness) | 2.89, 0.33 mm | 600, on 3 cores | 1,265 (wall clock) |
| Cube, medium, 32.4 L/min | 237,119 | 65.0 | 5.52 (7 faces) | 1 (skewness) | 2.84, 0.50 mm | 600 | 887 |
| T3, coarse | 227,542 | 65.0 | 8.40 (6 faces) | 2 (skewness; 90 incorrectly oriented face pyramids) | 2.86, 0.77 mm | 800, fields averaged over the last 300 | 1,409 |
| T3, medium | 804,594 | 65.1 | 19.3 (147 faces) | 1 (skewness) | 2.97, 0.52 mm | 800, fields averaged over the last 300 | 5,574 |
| T3, fine | 1,548,028 | 65.0 | 6.15 (259 faces) | 2 (skewness; 241 incorrectly oriented face pyramids) | 2.97, 0.42 mm | 650 on 3 cores, fields averaged over 500 to 650 | 2,947 (wall clock) |

- **Iterations and run convergence.** Each Ø40 case ran 600 iterations; each finer mesh started from the next
  coarser solution (`mapFields`), and the higher-flow cube case from the 27 L/min medium solution. All ran on one
  core except the cube's x 0.63 case, which ran in parallel on 3 cores (scotch decomposition, then reconstructed);
  its residuals at iteration 600 (Ux 1.0e-3, p 5.1e-4) match the serial fine case's (1.1e-3, 5.6e-4). No run was
  cut short: every Ø40 case ran its full 600 iterations, with no field averaging. The T3 coarse case
  ran 800 iterations from rest and the T3 medium case 800 from the coarse solution; both average their fields over
  iterations 500 to 800, as the repo's T3 cases do, because the distributor's jets keep the iterates from settling.
  The T3 fine case (today's CAD) was meshed and solved on 3 cores, mapped from the medium solution, and **cut to 650
  iterations to finish in time: its fields average over iterations 500 to 650, not 500 to 800.** On the medium case
  the six probes' 500 to 650 means are within 0.4 % of their 500 to 800 means. Over the fine run's last 20 %
  (iterations 520 to 650) the probes over the blanks drift +1.1 to +2.7 % between the last two tenths, under twice
  their scatter (2.0 to 3.5 %), the outlet flow drifts 0.01 % and the port split 0.4 %, so it passes the settled rule.
  Its final initial residuals are higher than the other cases' (p 2.2e-3, Uz 8.4e-3).
  A run counts as settled when the speed probes over the bed and the outlet flow drift by less than 1 % between the
  last two tenths of the iterations; for the averaged T3 runs the limit is 1 % or twice the iterates' own scatter,
  whichever is larger. Every run passes. The largest drift is 0.3 % on the Ø40 cases; on T3 medium one probe 1 mm
  over the plate drifts 1.2 % while its iterates scatter by 0.7 %. The probe under the cover slide sits at about
  0.01 m/s (Ø40) and drifts by tens of percent of that, which is not counted. Final initial residuals for pressure are
  1.1e-3 or less on the Ø40 cases and 1.5e-3 on T3 medium.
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
  The headline spatter rows are the fine mesh for the Ø40 bed and today's medium mesh for T3.

## Convergence checks

`results.json`'s `convergence` list gives every metric per case: the values on each mesh, the change between each
pair of neighboring meshes in percent of the finer value (for shares, also in percentage points), the Celik et al.
(2008) classification on the three finest meshes with a plain statement of the Richardson result (`richardson`), and
a verdict: settled within 2 %, within 5 %, within 10 % ("use with care"), or not settled.

| Case | Quantity | Coarse | Medium | Fine | x 0.63 | Change, two finest | Verdict |
|---|---|---:|---:|---:|---:|---:|---|
| Ø40, Saginaw box | Mean sheet speed, 3 mm (m/s) | 2.372 | 2.491 | 2.629 | 2.648 | +0.7 % | settled; GCI 1.4 % with the order set to 2 |
| Ø40, Saginaw box | Peak bed shear (Pa) | 0.0755 | 0.0705 | 0.0644 | 0.0669 | +3.7 % | settled within 5 %; back and forth |
| Ø40, Saginaw box | Fume caught (%) | 87.9 | 94.4 | 100.0 | 98.7 | -1.3 points | settled within 3 points |
| Ø40, Saginaw box | AlSi10Mg spatter back on the build area (%) | 1.81 | 3.29 | 3.26 | 3.03 | -0.2 points | settled |
| Ø40, Saginaw box | 316L spatter back on the build area (%) | 2.22 | 3.23 | 2.99 | 3.00 | 0.0 points | settled |
| Ø40, 12 in. cube | Mean sheet speed, 3 mm (m/s) | 2.329 | 2.486 | 2.565 | 2.578 | +0.5 % | settled; GCI 1.0 % with the order set to 2 |
| Ø40, 12 in. cube | Peak bed shear (Pa) | 0.0659 | 0.0701 | 0.0674 | 0.0758 | +11 % | not settled; back and forth |
| Ø40, 12 in. cube | Fume caught (%) | 96.0 | 96.2 | 98.0 | 99.2 | +1.2 points | settled within 3 points |
| Ø40, 12 in. cube | AlSi10Mg spatter back on the build area (%) | 2.74 | 2.76 | 2.61 | 3.28 | +0.7 points | settled within 1 point |
| Ø40, 12 in. cube | 316L spatter back on the build area (%) | 2.78 | 2.86 | 2.71 | 3.24 | +0.5 points | settled within 1 point |
| T3, today's CAD | Mean sheet speed over the blanks (m/s) | 2.907 | 2.934 | 3.017 | | +2.7 % | within 5 %; changes grow, no GCI |
| T3, today's CAD | Peak shear over the blanks (Pa) | 0.1222 | 0.1089 | 0.1419 | | +23 % | not settled; back and forth |
| T3, today's CAD | Mean shear over the blanks (Pa) | 0.0637 | 0.0601 | 0.0683 | | +12 % | not settled; back and forth |
| T3, today's CAD | Fume caught (%) | 86.1 | 89.6 | 95.8 | | +6.2 points | not settled |
| T3, today's CAD | AlSi10Mg spatter back on the blanks (%) | 6.19 | 5.94 | 5.67 | | -0.3 points | settled |
| T3, today's CAD | 316L spatter back on the blanks (%) | 5.99 | 6.48 | 6.23 | | -0.2 points | settled |
| T3, repo's fix study | Mean sheet speed over the blanks (m/s) | 2.864 | 2.861 | 2.849 | | -0.4 % | settled (repo) |
| T3, repo's fix study | Peak shear over the blanks (Pa) | 0.1043 | 0.1035 | 0.1059 | | +2.3 % | within 5 % (repo) |
| T3, repo's fix study | Fume caught (%) | 83.9 | 89.7 | 93.1 | | +3.4 points | not settled (repo) |

**Richardson extrapolation and GCI (Celik et al. 2008)** on the three finest meshes of each case:

- Box, sheet speed (medium, fine, x 0.63): monotone. The change shrinks from +5.3 % (medium to fine) to +0.7 % (fine
  to x 0.63). The observed order comes out at 9.1, far above the schemes' second order, which happens when the
  change drops abruptly, so the extrapolated 2.65 m/s and the 0.11 % GCI are not credible. With the order set to 2
  (Roache's conservative choice), the GCI on the x 0.63 mesh is 1.4 %: 2.61 to 2.69 m/s. The fine mesh that the
  table quotes, 2.63 m/s, is inside that band.
- Box, peak shear: oscillatory (0.0705, 0.0644, 0.0669 Pa), so no extrapolation. The three finest values spread by
  0.0061 Pa, 9 % of the fine value, so the peak shear is good to about plus or minus 5 %.
- On the coarse, medium and fine meshes alone, the box was NOT in the asymptotic range: the change from medium to fine
  (+0.138 m/s) was larger than from coarse to medium (+0.119 m/s) although the refinement step was smaller. The likely
  reason is that the 4 mm high sheet sits in the level-3 refinement zone, whose cells are 0.81, 0.50, 0.40 and
  0.32 mm high on the four meshes: only 5, 8, 10 and 12.6 cells across the slot's height. The sheet's speed 3 mm up
  depends on how fast the jet spreads, which numerical diffusion controls on so few cells. The x 0.63 mesh, with
  about 12 cells across the slot, is the first where the change becomes small.
- Cube, sheet speed (medium, fine, x 0.63): monotone. The change shrinks from +3.1 % (medium to fine) to +0.5 %
  (fine to x 0.63). As for the box, the observed order (8.1) is not credible, so with the order set to 2 the GCI on
  the x 0.63 mesh is 1.0 %: 2.55 to 2.61 m/s. The fine mesh that the table quotes, 2.56 m/s, is inside that band.
  On coarse, medium and fine alone the observed order was 0.62 and the GCI 26 % (nominal only); the fourth mesh
  replaces that estimate.
- Cube, peak shear: oscillatory (0.0701, 0.0674, 0.0758 Pa); no extrapolation; the three finest values spread by
  0.0084 Pa, 11 % of the x 0.63 value. The mean shear over the build area moves less (0.0550, 0.0545, 0.0523 Pa,
  -4.4 % last), so the swing is in a local peak, not in the sheet as a whole.
- T3 on today's CAD (coarse, medium, fine; fine averaged over 500 to 650): sheet speed divergent, the change from
  medium to fine (+0.083 m/s) larger than from coarse to medium (+0.027 m/s), so no observed order and no GCI; peak
  shear oscillatory (0.122, 0.109, 0.142 Pa), spread 0.033 Pa, no extrapolation. The repo's three-mesh study of the same fix settles within
  2 % for the sheet speed and 5 % for the peak shear (oscillatory, so no extrapolation either).

Plain verdict.
- **Box: converged** for the sheet speed (0.7 % from fine to x 0.63) and within 5 % for the peak shear.
- **Cube: converged** for the sheet speed (0.5 % from fine to x 0.63), fume caught (1.2 points) and spatter back on
  the build area (0.7 point or less). The peak bed shear is **not settled**: it rises 11 %, from 0.067 to 0.076 Pa,
  on the x 0.63 mesh; read it as 0.067 to 0.076 Pa, still well inside the lift range (57 to 64 % of its top).
- **Three-bar bed on today's CAD: not converged.** The sheet speed is within 5 % (+2.7 % from medium to fine) but
  the change grows; the peak shear (+23 %), mean shear (+12 %) and fume caught (+6.2 points) have not settled. Spatter
  back on the blanks has (within 0.3 point). The fine mesh again has wrongly oriented face pyramids (241; the coarse
  had 90, the medium none), and it ran 650 rather than 800 iterations, so its shear and fume values carry those
  caveats too. The medium mesh agrees with the repo's medium mesh of the same fix within 2.6 % for speed, 5 % for
  peak shear and 0.2 point for fume, but today's fine mesh does not agree with the repo's fine mesh (3.02 against
  2.85 m/s, 0.142 against 0.106 Pa, 95.8 against 93.1 % fume).
- **Spatter tracker:** checked on the box's medium field. Halving the path step (0.4, 0.2, 0.1 mm) changes no share by
  more than 0.1 point, and 96, 200 or 400 launches per group change the shares by at most 0.8 point.

## Limits

- Re-run today: the Ø40 bed in the box and in the cube (four meshes each, and the cube's medium mesh at
  32.4 L/min), the three-bar bed on the coarse, medium and fine meshes, and all spatter. Copied from `analysis/out/cfd/`:
  the three-bar bed's three-mesh study of the fix and its headline numbers (`ft1t3.json`, fine mesh,
  1,484,313 cells). The table still quotes those as the headline; today's three-mesh check on the current CAD
  (coarse, medium, fine) has not converged for the peak shear and fume, so it is reported beside them, not instead.
  Today's T3 fine case ran 650 iterations (averaged over 500 to 650), not 800.
- Today's T3 cases use my stand-ins for today's exhaust lines and feed socket (see Geometry).
- Steady RANS: no unsteady shedding, and the T3 fields are averages over iterations, not over time.
- The pick-up range is one correlation (Shao and Lu 2000) for 63 µm AlSi10Mg; 316L, finer cuts and a spread layer's
  real cohesion are not covered.
- Spatter: no bounce, no break-up, no cooling or solidification in flight, no turbulent dispersion, and launch
  speeds and angles with equal weights rather than a measured distribution. "Reaching the outlet side" includes
  droplets that land on any surface past the plate, not only those taken into the collector.
- The higher-flow cube case was run on the medium mesh only, so compare it with the 27 L/min medium case (2.49 m/s,
  0.070 Pa), not with the fine-mesh headline.
