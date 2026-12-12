# Three bars a build on the full machine: cross-flow over the wider flat module (fine mesh, `base`)

Written by `analysis/tensile/three_bars_cfd.py` (issue #338) from the `cfd_cases.py` cases below, each on the model's chamber with the setup given under its heading. The floor is flat in every case (the module's plate and plug and the port insert are flush with it), so every plate width is sampled from the same solution. Horizontal speed (m/s) 1, 3 and 10 mm above the powder; bed shear (Pa) on the floor, against the 63 µm powder's pick-up band (0.053–0.118 Pa). Gas flows in -y; the downstream bar is the one at -y. Blanks 104 x 13 mm, 3 mm from the plate's edge.

## base: 200 + 40 L/min, 447737 cells, 600 iterations, pressure drop 608 Pa

Run with: 120 mm inlet slot, 200 + 40 L/min, the screened layout with the upper slot at z 110-114 (2 ribs), under the cover slide a Ø88 lid bore (z 120-125) and a Ø88 drawer opening (z 125-127), each drawn as a square of its area (78.0 and 78.0 mm), and the gas knife body at x -44 to 44, y -52 to -46, z 106-112.

How far the solution still moves (horizontal speed at the probes from iteration 460 to the end, min–max, and at the end): (0, 0, 3) mm 3.07–3.09, 3.08; (0, 0, 10) mm 2.61–2.66, 2.63; (0, 37.5, 3) mm 3.22–3.23, 3.23; (0, -37.5, 3) mm 2.88–2.91, 2.90; (0, 0, 115) mm 0.80–1.10, 1.05.

simpleFoam's initial residuals, mean from iteration 450 to the end (at the end): Ux 1.5e-03 (1.3e-03), Uy 2.9e-04 (2.9e-04), p 1.7e-03 (1.9e-03), omega 1.0e-03 (1.0e-03), k 2.8e-03 (2.6e-03).

| Region | 3 mm mean (min–max) | share ≥ 2.5 m/s at 3 mm | 1 mm mean | 10 mm mean | bed shear mean / max |
|---|---|---|---|---|---|
| Ø75 (control) | 2.96 (2.63–3.29) | 100.0 % | 2.02 | 2.39 | 0.079 / 0.102 |
| B: 112 x 34 plate | 2.88 (2.21–3.22) | 97.6 % | 2.03 | 2.24 | 0.078 / 0.113 |
| B: two blanks, 2 mm apart | 2.90 (2.57–3.21) | 100.0 % | 2.01 | 2.32 | 0.077 / 0.110 |

Three blanks, 3 mm above the powder:

| Gap between blanks | Plate | Layout moved toward the inlet | All three: mean (min–max), share ≥ 2.5 | Downstream blank: mean (min–max), share | Middle: mean (min) | Upstream: mean (min) | Whole plate: share ≥ 2.5 | Bed shear max over the blanks / the plate |
|---|---|---|---|---|---|---|---|---|
| 2 mm | 112 × 49 | 0 mm | 2.90 (2.53–3.24), 100.0 % | 2.82 (2.53–3.09), 100.0 % | 2.90 (2.61) | 2.98 (2.69) | 97.4 % | 0.114 / 0.118 |
| 2 mm | 112 × 49 | 5 mm | 2.93 (2.56–3.26), 100.0 % | 2.85 (2.56–3.12), 100.0 % | 2.93 (2.64) | 3.01 (2.71) | 98.1 % | 0.119 / 0.123 |
| 3 mm | 112 × 51 | 0 mm | 2.90 (2.52–3.24), 100.0 % | 2.82 (2.52–3.09), 100.0 % | 2.90 (2.61) | 2.99 (2.69) | 97.4 % | 0.116 / 0.120 |
| 3 mm | 112 × 51 | 5 mm | 2.93 (2.55–3.26), 100.0 % | 2.84 (2.55–3.12), 100.0 % | 2.93 (2.64) | 3.01 (2.72) | 98.0 % | 0.119 / 0.123 |
| 4 mm | 112 × 53 | 0 mm | 2.90 (2.52–3.25), 100.0 % | 2.81 (2.52–3.08), 100.0 % | 2.90 (2.61) | 2.99 (2.70) | 97.4 % | 0.116 / 0.120 |
| 4 mm | 112 × 53 | 5 mm | 2.93 (2.55–3.27), 100.0 % | 2.84 (2.55–3.11), 100.0 % | 2.93 (2.64) | 3.01 (2.72) | 98.0 % | 0.121 / 0.125 |
| 5 mm | 112 × 55 | 0 mm | 2.90 (2.51–3.25), 100.0 % | 2.80 (2.51–3.08), 100.0 % | 2.90 (2.61) | 3.00 (2.70) | 97.3 % | 0.116 / 0.120 |
| 5 mm | 112 × 55 | 5 mm | 2.93 (2.54–3.27), 100.0 % | 2.83 (2.54–3.11), 100.0 % | 2.93 (2.64) | 3.02 (2.72) | 97.9 % | 0.121 / 0.125 |

Speed along the flow, 3 mm up (y from +32, upstream, to −32, downstream; every 8 mm):

| x | y +32 | y +24 | y +16 | y +8 | y +0 | y -8 | y -16 | y -24 | y -32 |
|---|---|---|---|---|---|---|---|---|---|
| -50 | 3.08 | 3.04 | 2.99 | 2.93 | 2.86 | 2.79 | 2.70 | 2.61 | 2.52 |
| +0 | 3.28 | 3.25 | 3.22 | 3.18 | 3.14 | 3.10 | 3.05 | 3.01 | 2.97 |
| +50 | 3.11 | 3.07 | 3.02 | 2.97 | 2.92 | 2.86 | 2.79 | 2.71 | 2.64 |

