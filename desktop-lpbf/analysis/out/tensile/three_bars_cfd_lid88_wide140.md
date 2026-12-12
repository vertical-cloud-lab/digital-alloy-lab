# Three bars a build on the full machine: cross-flow over the wider flat module (coarse mesh, `wide140`)

Written by `analysis/tensile/three_bars_cfd.py` (issue #338) from the `cfd_cases.py` cases below, each on the model's chamber with the setup given under its heading. The floor is flat in every case (the module's plate and plug and the port insert are flush with it), so every plate width is sampled from the same solution. Horizontal speed (m/s) 1, 3 and 10 mm above the powder; bed shear (Pa) on the floor, against the 63 µm powder's pick-up band (0.053–0.118 Pa). Gas flows in -y; the downstream bar is the one at -y. Blanks 104 x 13 mm, 3 mm from the plate's edge.

## wide140: 233 + 47 L/min, 180788 cells, 800 iterations, pressure drop 642 Pa

Run with: 140 mm inlet slot, 233 + 47 L/min, the screened layout with the upper slot at z 114-118 (one window), under the cover slide a Ø88 lid bore (z 120-125) and a Ø88 drawer opening (z 125-127), each drawn as a square of its area (78.0 and 78.0 mm), and the gas knife body at x -44 to 44, y -52 to -46, z 106-112.

How far the solution still moves (horizontal speed at the probes from iteration 600 to the end, min–max, and at the end): (0, 0, 3) mm 3.31–3.34, 3.33; (0, 0, 10) mm 2.53–2.60, 2.60; (0, 37.5, 3) mm 3.55–3.58, 3.57; (0, -37.5, 3) mm 3.08–3.12, 3.10; (0, 0, 115) mm 0.84–1.17, 1.01.

simpleFoam's initial residuals, mean from iteration 600 to the end (at the end): Ux 8.1e-04 (6.4e-04), Uy 2.1e-04 (1.7e-04), p 2.3e-03 (1.7e-03), omega 1.2e-03 (1.1e-03), k 2.0e-03 (1.9e-03).

| Region | 3 mm mean (min–max) | share ≥ 2.5 m/s at 3 mm | 1 mm mean | 10 mm mean | bed shear mean / max |
|---|---|---|---|---|---|
| Ø75 (control) | 3.01 (2.61–3.46) | 100.0 % | 2.28 | 2.35 | 0.087 / 0.099 |
| B: 112 x 34 plate | 2.89 (2.49–3.36) | 99.8 % | 2.19 | 2.30 | 0.079 / 0.098 |
| B: two blanks, 2 mm apart | 2.90 (2.51–3.34) | 100.0 % | 2.19 | 2.31 | 0.079 / 0.097 |

Three blanks, 3 mm above the powder:

| Gap between blanks | Plate | Layout moved toward the inlet | All three: mean (min–max), share ≥ 2.5 | Downstream blank: mean (min–max), share | Middle: mean (min) | Upstream: mean (min) | Whole plate: share ≥ 2.5 | Bed shear max over the blanks / the plate |
|---|---|---|---|---|---|---|---|---|
| 2 mm | 112 × 49 | 0 mm | 2.90 (2.47–3.38), 98.8 % | 2.81 (2.47–3.20), 96.5 % | 2.90 (2.54) | 2.98 (2.61) | 98.3 % | 0.099 / 0.099 |
| 2 mm | 112 × 49 | 5 mm | 2.93 (2.50–3.41), 99.9 % | 2.84 (2.50–3.24), 99.6 % | 2.93 (2.56) | 3.01 (2.64) | 99.6 % | 0.099 / 0.099 |
| 3 mm | 112 × 51 | 0 mm | 2.90 (2.47–3.39), 98.5 % | 2.80 (2.47–3.20), 95.5 % | 2.90 (2.54) | 2.99 (2.62) | 98.1 % | 0.099 / 0.099 |
| 3 mm | 112 × 51 | 5 mm | 2.93 (2.49–3.41), 99.8 % | 2.83 (2.49–3.23), 99.3 % | 2.93 (2.56) | 3.02 (2.64) | 99.4 % | 0.099 / 0.099 |
| 4 mm | 112 × 53 | 0 mm | 2.90 (2.46–3.39), 98.1 % | 2.80 (2.46–3.19), 94.4 % | 2.90 (2.54) | 3.00 (2.62) | 97.8 % | 0.099 / 0.099 |
| 4 mm | 112 × 53 | 5 mm | 2.93 (2.49–3.42), 99.6 % | 2.83 (2.49–3.22), 98.9 % | 2.93 (2.56) | 3.02 (2.65) | 99.2 % | 0.099 / 0.099 |
| 5 mm | 112 × 55 | 0 mm | 2.90 (2.46–3.40), 97.7 % | 2.79 (2.46–3.18), 93.2 % | 2.90 (2.54) | 3.00 (2.63) | 97.6 % | 0.099 / 0.099 |
| 5 mm | 112 × 55 | 5 mm | 2.93 (2.48–3.42), 99.4 % | 2.82 (2.48–3.22), 98.3 % | 2.93 (2.56) | 3.03 (2.65) | 99.0 % | 0.099 / 0.099 |

Speed along the flow, 3 mm up (y from +32, upstream, to −32, downstream; every 8 mm):

| x | y +32 | y +24 | y +16 | y +8 | y +0 | y -8 | y -16 | y -24 | y -32 |
|---|---|---|---|---|---|---|---|---|---|
| -50 | 2.77 | 2.74 | 2.70 | 2.66 | 2.63 | 2.59 | 2.56 | 2.53 | 2.49 |
| +0 | 3.44 | 3.40 | 3.36 | 3.31 | 3.26 | 3.21 | 3.15 | 3.10 | 3.05 |
| +50 | 2.81 | 2.77 | 2.73 | 2.69 | 2.65 | 2.61 | 2.56 | 2.52 | 2.48 |

