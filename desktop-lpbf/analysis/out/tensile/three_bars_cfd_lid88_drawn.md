# Three bars a build on the full machine: cross-flow over the wider flat module (coarse mesh, `base`)

Written by `analysis/tensile/three_bars_cfd.py` (issue #338) from the `cfd_cases.py` cases below, each on the model's chamber with the setup given under its heading. The floor is flat in every case (the module's plate and plug and the port insert are flush with it), so every plate width is sampled from the same solution. Horizontal speed (m/s) 1, 3 and 10 mm above the powder; bed shear (Pa) on the floor, against the 63 µm powder's pick-up band (0.053–0.118 Pa). Gas flows in -y; the downstream bar is the one at -y. Blanks 104 x 13 mm, 3 mm from the plate's edge.

## base: 200 + 40 L/min, 186101 cells, 800 iterations, pressure drop 586 Pa

Run with: 120 mm inlet slot, 200 + 40 L/min, the screened layout with the upper slot at z 110-114 (2 ribs), under the cover slide a Ø88 lid bore (z 120-125) and a Ø88 drawer opening (z 125-127), each drawn as a square of its area (78.0 and 78.0 mm), and the gas knife body at x -44 to 44, y -52 to -46, z 106-112.

How far the solution still moves (horizontal speed at the probes from iteration 600 to the end, min–max, and at the end): (0, 0, 3) mm 3.22–3.23, 3.22; (0, 0, 10) mm 2.51–2.56, 2.55; (0, 37.5, 3) mm 3.43–3.44, 3.43; (0, -37.5, 3) mm 3.00–3.02, 3.01; (0, 0, 115) mm 0.89–1.17, 1.10.

simpleFoam's initial residuals, mean from iteration 600 to the end (at the end): Ux 5.3e-04 (4.4e-04), Uy 1.1e-04 (9.2e-05), p 1.1e-03 (9.0e-04), omega 1.0e-03 (1.0e-03), k 1.6e-03 (1.5e-03).

| Region | 3 mm mean (min–max) | share ≥ 2.5 m/s at 3 mm | 1 mm mean | 10 mm mean | bed shear mean / max |
|---|---|---|---|---|---|
| Ø75 (control) | 2.95 (2.60–3.31) | 100.0 % | 2.19 | 2.34 | 0.081 / 0.090 |
| B: 112 x 34 plate | 2.87 (2.01–3.22) | 96.2 % | 2.20 | 2.22 | 0.081 / 0.095 |
| B: two blanks, 2 mm apart | 2.90 (2.60–3.21) | 100.0 % | 2.20 | 2.30 | 0.081 / 0.093 |

Three blanks, 3 mm above the powder:

| Gap between blanks | Plate | Layout moved toward the inlet | All three: mean (min–max), share ≥ 2.5 | Downstream blank: mean (min–max), share | Middle: mean (min) | Upstream: mean (min) | Whole plate: share ≥ 2.5 | Bed shear max over the blanks / the plate |
|---|---|---|---|---|---|---|---|---|
| 2 mm | 112 × 49 | 0 mm | 2.90 (2.56–3.24), 100.0 % | 2.82 (2.56–3.09), 100.0 % | 2.90 (2.64) | 2.98 (2.72) | 96.0 % | 0.096 / 0.097 |
| 2 mm | 112 × 49 | 5 mm | 2.93 (2.59–3.27), 100.0 % | 2.85 (2.59–3.12), 100.0 % | 2.93 (2.67) | 3.01 (2.75) | 96.7 % | 0.097 / 0.098 |
| 3 mm | 112 × 51 | 0 mm | 2.90 (2.56–3.25), 100.0 % | 2.81 (2.56–3.09), 100.0 % | 2.90 (2.64) | 2.99 (2.73) | 96.0 % | 0.096 / 0.097 |
| 3 mm | 112 × 51 | 5 mm | 2.93 (2.58–3.27), 100.0 % | 2.84 (2.58–3.11), 100.0 % | 2.93 (2.67) | 3.01 (2.75) | 96.7 % | 0.097 / 0.098 |
| 4 mm | 112 × 53 | 0 mm | 2.90 (2.55–3.25), 100.0 % | 2.80 (2.55–3.08), 100.0 % | 2.90 (2.64) | 2.99 (2.73) | 96.0 % | 0.096 / 0.097 |
| 4 mm | 112 × 53 | 5 mm | 2.93 (2.58–3.27), 100.0 % | 2.83 (2.58–3.11), 100.0 % | 2.93 (2.67) | 3.02 (2.76) | 96.7 % | 0.098 / 0.098 |
| 5 mm | 112 × 55 | 0 mm | 2.90 (2.55–3.26), 100.0 % | 2.80 (2.55–3.08), 100.0 % | 2.90 (2.64) | 3.00 (2.74) | 96.0 % | 0.097 / 0.097 |
| 5 mm | 112 × 55 | 5 mm | 2.93 (2.57–3.28), 100.0 % | 2.83 (2.57–3.10), 100.0 % | 2.93 (2.67) | 3.02 (2.76) | 96.7 % | 0.098 / 0.099 |

Speed along the flow, 3 mm up (y from +32, upstream, to −32, downstream; every 8 mm):

| x | y +32 | y +24 | y +16 | y +8 | y +0 | y -8 | y -16 | y -24 | y -32 |
|---|---|---|---|---|---|---|---|---|---|
| -50 | 3.03 | 2.99 | 2.94 | 2.89 | 2.83 | 2.77 | 2.70 | 2.63 | 2.55 |
| +0 | 3.29 | 3.26 | 3.22 | 3.18 | 3.14 | 3.10 | 3.05 | 3.01 | 2.96 |
| +50 | 3.04 | 3.00 | 2.96 | 2.91 | 2.85 | 2.79 | 2.72 | 2.64 | 2.56 |

