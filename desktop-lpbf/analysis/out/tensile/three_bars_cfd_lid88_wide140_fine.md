# Three bars a build on the full machine: cross-flow over the wider flat module (fine mesh, `wide140`)

Written by `analysis/tensile/three_bars_cfd.py` (issue #338) from the `cfd_cases.py` cases below, each on the model's chamber with the setup given under its heading. The floor is flat in every case (the module's plate and plug and the port insert are flush with it), so every plate width is sampled from the same solution. Horizontal speed (m/s) 1, 3 and 10 mm above the powder; bed shear (Pa) on the floor, against the 63 µm powder's pick-up band (0.053–0.118 Pa). Gas flows in -y; the downstream bar is the one at -y. Blanks 104 x 13 mm, 3 mm from the plate's edge.

## wide140: 233 + 47 L/min, 441560 cells, 600 iterations, pressure drop 672 Pa

Run with: 140 mm inlet slot, 233 + 47 L/min, the screened layout with the upper slot at z 114-118 (one window), under the cover slide a Ø88 lid bore (z 120-125) and a Ø88 drawer opening (z 125-127), each drawn as a square of its area (78.0 and 78.0 mm), and the gas knife body at x -44 to 44, y -52 to -46, z 106-112.

How far the solution still moves (horizontal speed at the probes from iteration 460 to the end, min–max, and at the end): (0, 0, 3) mm 3.19–3.22, 3.20; (0, 0, 10) mm 2.65–2.70, 2.67; (0, 37.5, 3) mm 3.38–3.39, 3.39; (0, -37.5, 3) mm 3.00–3.04, 3.03; (0, 0, 115) mm 0.64–0.89, 0.64.

simpleFoam's initial residuals, mean from iteration 450 to the end (at the end): Ux 5.4e-03 (6.5e-03), Uy 1.4e-03 (1.6e-03), p 4.4e-03 (4.5e-03), omega 2.0e-03 (2.3e-03), k 7.0e-03 (9.4e-03).

| Region | 3 mm mean (min–max) | share ≥ 2.5 m/s at 3 mm | 1 mm mean | 10 mm mean | bed shear mean / max |
|---|---|---|---|---|---|
| Ø75 (control) | 3.03 (2.68–3.45) | 100.0 % | 2.11 | 2.37 | 0.084 / 0.112 |
| B: 112 x 34 plate | 2.90 (2.45–3.34) | 99.5 % | 1.99 | 2.32 | 0.076 / 0.098 |
| B: two blanks, 2 mm apart | 2.91 (2.47–3.32) | 99.7 % | 2.00 | 2.33 | 0.076 / 0.096 |

Three blanks, 3 mm above the powder:

| Gap between blanks | Plate | Layout moved toward the inlet | All three: mean (min–max), share ≥ 2.5 | Downstream blank: mean (min–max), share | Middle: mean (min) | Upstream: mean (min) | Whole plate: share ≥ 2.5 | Bed shear max over the blanks / the plate |
|---|---|---|---|---|---|---|---|---|
| 2 mm | 112 × 49 | 0 mm | 2.92 (2.42–3.38), 99.0 % | 2.85 (2.42–3.22), 97.0 % | 2.91 (2.51) | 2.99 (2.60) | 98.8 % | 0.100 / 0.102 |
| 2 mm | 112 × 49 | 5 mm | 2.94 (2.45–3.42), 99.6 % | 2.87 (2.45–3.24), 98.7 % | 2.93 (2.54) | 3.02 (2.62) | 99.5 % | 0.105 / 0.108 |
| 3 mm | 112 × 51 | 0 mm | 2.92 (2.42–3.39), 98.9 % | 2.84 (2.42–3.22), 96.6 % | 2.91 (2.51) | 2.99 (2.60) | 98.7 % | 0.102 / 0.105 |
| 3 mm | 112 × 51 | 5 mm | 2.94 (2.45–3.42), 99.5 % | 2.87 (2.45–3.23), 98.4 % | 2.93 (2.54) | 3.03 (2.63) | 99.4 % | 0.105 / 0.108 |
| 4 mm | 112 × 53 | 0 mm | 2.92 (2.41–3.40), 98.7 % | 2.84 (2.41–3.21), 96.1 % | 2.91 (2.51) | 3.00 (2.61) | 98.5 % | 0.102 / 0.105 |
| 4 mm | 112 × 53 | 5 mm | 2.94 (2.44–3.43), 99.4 % | 2.86 (2.44–3.23), 98.2 % | 2.93 (2.54) | 3.04 (2.64) | 99.3 % | 0.108 / 0.110 |
| 5 mm | 112 × 55 | 0 mm | 2.92 (2.41–3.40), 98.5 % | 2.83 (2.41–3.21), 95.4 % | 2.91 (2.51) | 3.01 (2.61) | 98.4 % | 0.102 / 0.105 |
| 5 mm | 112 × 55 | 5 mm | 2.95 (2.43–3.43), 99.3 % | 2.86 (2.43–3.23), 97.8 % | 2.93 (2.54) | 3.04 (2.64) | 99.2 % | 0.108 / 0.110 |

Speed along the flow, 3 mm up (y from +32, upstream, to −32, downstream; every 8 mm):

| x | y +32 | y +24 | y +16 | y +8 | y +0 | y -8 | y -16 | y -24 | y -32 |
|---|---|---|---|---|---|---|---|---|---|
| -50 | 2.77 | 2.72 | 2.68 | 2.65 | 2.63 | 2.60 | 2.56 | 2.51 | 2.48 |
| +0 | 3.44 | 3.40 | 3.34 | 3.29 | 3.25 | 3.22 | 3.19 | 3.14 | 3.10 |
| +50 | 2.75 | 2.70 | 2.65 | 2.61 | 2.57 | 2.53 | 2.49 | 2.45 | 2.42 |

