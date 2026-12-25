# Three bars a build on the full machine: cross-flow over the wider flat module (fine mesh, `base`)

Written by `analysis/tensile/three_bars_cfd.py` (issue #338) from the `cfd_cases.py` cases below, each on the model's chamber with the setup given under its heading. The floor is flat in every case (the module's plate and plug and the port insert are flush with it), so every plate width is sampled from the same solution. Horizontal speed (m/s) 1, 3 and 10 mm above the powder; bed shear (Pa) on the floor, against the 63 µm powder's pick-up band (0.053–0.118 Pa). Gas flows in -y; the downstream bar is the one at -y. Blanks 104 x 13 mm, 3 mm from the plate's edge.

## base: 200 + 40 L/min, 445515 cells, 600 iterations, pressure drop 608 Pa

Run with: 120 mm inlet slot, 200 + 40 L/min, the screened layout with the upper slot at z 114-118 (one window), under the cover slide a Ø88 lid bore (z 120-125) and a Ø88 drawer opening (z 125-127), each drawn as a square of its area (78.0 and 78.0 mm), and the gas knife body at x -44 to 44, y -52 to -46, z 106-112.

How far the solution still moves (horizontal speed at the probes from iteration 460 to the end, min–max, and at the end): (0, 0, 3) mm 3.08–3.09, 3.09; (0, 0, 10) mm 2.60–2.67, 2.64; (0, 37.5, 3) mm 3.23–3.25, 3.24; (0, -37.5, 3) mm 2.88–2.90, 2.89; (0, 0, 115) mm 0.56–0.84, 0.84.

simpleFoam's initial residuals, mean from iteration 450 to the end (at the end): Ux 1.4e-03 (1.2e-03), Uy 2.7e-04 (2.4e-04), p 1.8e-03 (1.7e-03), omega 1.0e-03 (9.8e-04), k 2.8e-03 (2.5e-03).

| Region | 3 mm mean (min–max) | share ≥ 2.5 m/s at 3 mm | 1 mm mean | 10 mm mean | bed shear mean / max |
|---|---|---|---|---|---|
| Ø75 (control) | 2.96 (2.62–3.30) | 100.0 % | 2.03 | 2.36 | 0.079 / 0.102 |
| B: 112 x 34 plate | 2.88 (2.23–3.23) | 97.9 % | 2.02 | 2.24 | 0.077 / 0.112 |
| B: two blanks, 2 mm apart | 2.90 (2.55–3.22) | 100.0 % | 2.00 | 2.31 | 0.076 / 0.108 |

Three blanks, 3 mm above the powder:

| Gap between blanks | Plate | Layout moved toward the inlet | All three: mean (min–max), share ≥ 2.5 | Downstream blank: mean (min–max), share | Middle: mean (min) | Upstream: mean (min) | Whole plate: share ≥ 2.5 | Bed shear max over the blanks / the plate |
|---|---|---|---|---|---|---|---|---|
| 2 mm | 112 × 49 | 0 mm | 2.90 (2.51–3.25), 100.0 % | 2.82 (2.51–3.10), 100.0 % | 2.91 (2.58) | 2.98 (2.66) | 97.7 % | 0.113 / 0.117 |
| 2 mm | 112 × 49 | 5 mm | 2.93 (2.53–3.27), 100.0 % | 2.85 (2.53–3.13), 100.0 % | 2.93 (2.61) | 3.01 (2.69) | 98.3 % | 0.118 / 0.122 |
| 3 mm | 112 × 51 | 0 mm | 2.90 (2.50–3.25), 100.0 % | 2.81 (2.50–3.09), 100.0 % | 2.91 (2.58) | 2.99 (2.66) | 97.5 % | 0.115 / 0.120 |
| 3 mm | 112 × 51 | 5 mm | 2.93 (2.53–3.27), 100.0 % | 2.84 (2.53–3.12), 100.0 % | 2.93 (2.61) | 3.01 (2.69) | 98.3 % | 0.118 / 0.122 |
| 4 mm | 112 × 53 | 0 mm | 2.90 (2.50–3.25), 99.9 % | 2.81 (2.50–3.09), 99.8 % | 2.91 (2.58) | 2.99 (2.67) | 97.4 % | 0.115 / 0.120 |
| 4 mm | 112 × 53 | 5 mm | 2.93 (2.52–3.27), 100.0 % | 2.84 (2.52–3.12), 100.0 % | 2.93 (2.61) | 3.01 (2.70) | 98.3 % | 0.120 / 0.125 |
| 5 mm | 112 × 55 | 0 mm | 2.90 (2.49–3.26), 99.9 % | 2.80 (2.49–3.08), 99.6 % | 2.91 (2.58) | 3.00 (2.67) | 97.3 % | 0.115 / 0.120 |
| 5 mm | 112 × 55 | 5 mm | 2.93 (2.52–3.28), 100.0 % | 2.83 (2.52–3.11), 100.0 % | 2.93 (2.61) | 3.02 (2.70) | 98.3 % | 0.120 / 0.125 |

Speed along the flow, 3 mm up (y from +32, upstream, to −32, downstream; every 8 mm):

| x | y +32 | y +24 | y +16 | y +8 | y +0 | y -8 | y -16 | y -24 | y -32 |
|---|---|---|---|---|---|---|---|---|---|
| -50 | 3.07 | 3.03 | 2.98 | 2.92 | 2.86 | 2.79 | 2.71 | 2.63 | 2.55 |
| +0 | 3.29 | 3.26 | 3.22 | 3.19 | 3.15 | 3.10 | 3.06 | 3.01 | 2.96 |
| +50 | 3.10 | 3.06 | 3.01 | 2.96 | 2.91 | 2.84 | 2.78 | 2.71 | 2.64 |

