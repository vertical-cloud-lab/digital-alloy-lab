# Three bars a build on the full machine: cross-flow over the wider flat module (coarse mesh)

Written by `analysis/tensile/three_bars_cfd.py` (issue #338, 2026-12-09) from `cfd_cases.py`'s `base` case: the model's chamber, 120 mm inlet slot, 200 + 40 L/min, the screened layout with the upper slot. The floor is flat in the case, so every plate width is sampled from the same solution. Horizontal speed (m/s) 1, 3 and 10 mm above the powder; bed shear (Pa) on the floor. Gas flows in -y; the downstream bar is the one at -y. Blanks 104 x 13 mm, 3 mm from the plate's edge.

## base: 200 + 40 L/min, 178251 cells, 800 iterations, pressure drop 587 Pa

| Region | 3 mm mean (min–max) | share ≥ 2.5 m/s at 3 mm | 1 mm mean | 10 mm mean | bed shear mean / max |
|---|---|---|---|---|---|
| Ø75 (control) | 2.95 (2.60–3.31) | 100.0 % | 2.19 | 2.34 | 0.081 / 0.090 |
| B: 112 x 34 plate | 2.86 (1.89–3.22) | 95.7 % | 2.19 | 2.21 | 0.080 / 0.094 |
| B: two blanks, 2 mm apart | 2.89 (2.59–3.21) | 100.0 % | 2.19 | 2.29 | 0.080 / 0.094 |

Three blanks, 3 mm above the powder:

| Gap between blanks | Plate | Layout moved toward the inlet | All three: mean (min–max), share ≥ 2.5 | Downstream blank: mean (min–max), share | Middle: mean (min) | Upstream: mean (min) | Whole plate: share ≥ 2.5 | Bed shear max over the blanks |
|---|---|---|---|---|---|---|---|---|
| 2 mm | 112 × 49 | 0 mm | 2.89 (2.50–3.24), 100.0 % | 2.81 (2.50–3.09), 99.9 % | 2.89 (2.65) | 2.98 (2.73) | 95.6 % | 0.096 |
| 2 mm | 112 × 49 | 5 mm | 2.92 (2.56–3.27), 100.0 % | 2.84 (2.56–3.12), 100.0 % | 2.92 (2.68) | 3.00 (2.76) | 96.3 % | 0.097 |
| 3 mm | 112 × 51 | 0 mm | 2.89 (2.49–3.25), 100.0 % | 2.80 (2.49–3.09), 99.9 % | 2.89 (2.65) | 2.98 (2.74) | 95.6 % | 0.096 |
| 3 mm | 112 × 51 | 5 mm | 2.92 (2.55–3.27), 100.0 % | 2.83 (2.55–3.11), 100.0 % | 2.92 (2.68) | 3.01 (2.76) | 96.3 % | 0.097 |
| 4 mm | 112 × 53 | 0 mm | 2.89 (2.48–3.25), 99.9 % | 2.80 (2.48–3.08), 99.8 % | 2.89 (2.65) | 2.99 (2.74) | 95.6 % | 0.096 |
| 4 mm | 112 × 53 | 5 mm | 2.92 (2.54–3.28), 100.0 % | 2.83 (2.54–3.11), 100.0 % | 2.92 (2.68) | 3.01 (2.77) | 96.3 % | 0.097 |
| 5 mm | 112 × 55 | 0 mm | 2.89 (2.46–3.26), 99.9 % | 2.79 (2.46–3.08), 99.7 % | 2.89 (2.65) | 2.99 (2.75) | 95.6 % | 0.097 |
| 5 mm | 112 × 55 | 5 mm | 2.92 (2.52–3.28), 100.0 % | 2.82 (2.52–3.10), 100.0 % | 2.92 (2.68) | 3.02 (2.77) | 96.2 % | 0.097 |

Speed along the flow, 3 mm up (y from +32, upstream, to −32, downstream; every 8 mm):

| x | y +32 | y +24 | y +16 | y +8 | y +0 | y -8 | y -16 | y -24 | y -32 |
|---|---|---|---|---|---|---|---|---|---|
| -50 | 3.01 | 2.97 | 2.92 | 2.87 | 2.81 | 2.75 | 2.68 | 2.61 | 2.55 |
| +0 | 3.29 | 3.26 | 3.22 | 3.18 | 3.14 | 3.10 | 3.05 | 3.01 | 2.97 |
| +50 | 3.02 | 2.98 | 2.92 | 2.86 | 2.80 | 2.72 | 2.65 | 2.57 | 2.49 |

