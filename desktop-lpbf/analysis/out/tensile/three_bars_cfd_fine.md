# Three bars a build on the full machine: cross-flow over the wider flat module (fine mesh)

Written by `analysis/tensile/three_bars_cfd.py` (issue #338, 2026-12-09) from `cfd_cases.py`'s `base` case: the model's chamber, 120 mm inlet slot, 200 + 40 L/min, the screened layout with the upper slot. The floor is flat in the case, so every plate width is sampled from the same solution. Horizontal speed (m/s) 1, 3 and 10 mm above the powder; bed shear (Pa) on the floor. Gas flows in -y; the downstream bar is the one at -y. Blanks 104 x 13 mm, 3 mm from the plate's edge.

## base: 200 + 40 L/min, 442611 cells, 600 iterations, pressure drop 608 Pa

| Region | 3 mm mean (min–max) | share ≥ 2.5 m/s at 3 mm | 1 mm mean | 10 mm mean | bed shear mean / max |
|---|---|---|---|---|---|
| Ø75 (control) | 2.96 (2.60–3.29) | 100.0 % | 2.02 | 2.37 | 0.078 / 0.101 |
| B: 112 x 34 plate | 2.88 (2.28–3.22) | 98.4 % | 2.02 | 2.24 | 0.077 / 0.112 |
| B: two blanks, 2 mm apart | 2.90 (2.55–3.21) | 100.0 % | 2.00 | 2.31 | 0.076 / 0.108 |

Three blanks, 3 mm above the powder:

| Gap between blanks | Plate | Layout moved toward the inlet | All three: mean (min–max), share ≥ 2.5 | Downstream blank: mean (min–max), share | Middle: mean (min) | Upstream: mean (min) | Whole plate: share ≥ 2.5 | Bed shear max over the blanks |
|---|---|---|---|---|---|---|---|---|
| 2 mm | 112 × 49 | 0 mm | 2.90 (2.51–3.24), 100.0 % | 2.82 (2.51–3.10), 100.0 % | 2.90 (2.59) | 2.98 (2.66) | 98.0 % | 0.115 |
| 2 mm | 112 × 49 | 5 mm | 2.93 (2.54–3.26), 100.0 % | 2.85 (2.54–3.13), 100.0 % | 2.93 (2.62) | 3.00 (2.69) | 98.7 % | 0.119 |
| 3 mm | 112 × 51 | 0 mm | 2.90 (2.50–3.24), 100.0 % | 2.81 (2.50–3.09), 100.0 % | 2.90 (2.59) | 2.99 (2.67) | 97.9 % | 0.115 |
| 3 mm | 112 × 51 | 5 mm | 2.93 (2.53–3.26), 100.0 % | 2.84 (2.53–3.12), 100.0 % | 2.93 (2.62) | 3.01 (2.69) | 98.6 % | 0.119 |
| 4 mm | 112 × 53 | 0 mm | 2.90 (2.50–3.25), 100.0 % | 2.80 (2.50–3.09), 99.9 % | 2.90 (2.59) | 2.99 (2.67) | 97.7 % | 0.115 |
| 4 mm | 112 × 53 | 5 mm | 2.93 (2.53–3.26), 100.0 % | 2.83 (2.53–3.11), 100.0 % | 2.93 (2.62) | 3.01 (2.69) | 98.6 % | 0.119 |
| 5 mm | 112 × 55 | 0 mm | 2.90 (2.49–3.25), 99.9 % | 2.80 (2.49–3.08), 99.6 % | 2.90 (2.59) | 3.00 (2.68) | 97.6 % | 0.117 |
| 5 mm | 112 × 55 | 5 mm | 2.93 (2.52–3.27), 100.0 % | 2.83 (2.52–3.11), 100.0 % | 2.93 (2.62) | 3.02 (2.70) | 98.5 % | 0.121 |

Speed along the flow, 3 mm up (y from +32, upstream, to −32, downstream; every 8 mm):

| x | y +32 | y +24 | y +16 | y +8 | y +0 | y -8 | y -16 | y -24 | y -32 |
|---|---|---|---|---|---|---|---|---|---|
| -50 | 3.08 | 3.04 | 2.99 | 2.93 | 2.87 | 2.79 | 2.72 | 2.64 | 2.56 |
| +0 | 3.27 | 3.25 | 3.22 | 3.18 | 3.15 | 3.10 | 3.06 | 3.01 | 2.97 |
| +50 | 3.10 | 3.06 | 3.02 | 2.97 | 2.91 | 2.85 | 2.78 | 2.70 | 2.63 |

