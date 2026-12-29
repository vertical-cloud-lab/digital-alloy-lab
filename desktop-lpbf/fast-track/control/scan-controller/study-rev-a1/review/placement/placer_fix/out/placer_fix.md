# The placer fix, tested

Written by `placer_fix/test_placer_fix.py`: `gen_pcb.py place` run on copies of `kicad/` before and after `gen_pcb.patch` and `design.patch`, each placement judged by `placement_check.py --unrouted` with `rules/scan-controller.json`. Copper lengths are estimates (1.25 x the straight line): nothing is routed.

| | Gate | Checks failing (any level) |
|---|---|---|
| before | failed | 46 |
| after | passed | 33 |

Where the parts went (x, y in mm, rotation in degrees):

| Part | Before | After |
|---|---|---|
| C4 | 22.60, 24.30, 180 | 162.15, 44.09, -90 |
| C5 | 26.85, 28.55, -90 | 159.40, 44.09, -90 |
| TP2 | 23.60, 27.30, 0 | 156.40, 45.59, 0 |
| TP3 | 157.35, 43.09, 0 | 142.85, 29.09, 0 |
| D3 | 160.79, 44.19, -90 | 138.54, 28.94, 180 |
| C10 | 163.54, 43.44, -90 | 153.54, 45.94, -90 |
| R16 | 83.36, 14.95, -90 | 115.82, 2.50, 0 |
| R17 | 79.36, 21.49, 0 | 100.39, 38.20, 0 |
| C30 | 33.87, 66.78, 180 | 42.12, 77.28, 180 |
| C18 | 59.50, 46.73, 180 | 60.25, 43.98, 90 |

Checks whose result changed:

| Check | Level | Before | After | x limit before -> after |
|---|---|---|---|---|
| `C44@OPA_FB~U26.2` | later | FAIL | PASS | 1.96 -> 0.9 |
| `R1-sense` | should | FAIL | PASS | 8.72 -> 0.41 |
| `R16@AUX1_RAW~A1.20` | later | FAIL | PASS | 2.61 -> 0.1 |
| `R17@GATE_FINAL~U57.4` | later | FAIL | PASS | 2.06 -> 0.13 |
| `R27@OPA_FB~U26.2` | later | FAIL | PASS | 1.99 -> 0.74 |
| `U1-COUT-C4` | should | FAIL | PASS | 27.41 -> 0.27 |
| `U1-COUT-C5` | should | FAIL | PASS | 26.76 -> 0.38 |
| `U1-COUT-return` | should | FAIL | PASS | 3.7 -> 0.71 |
| `U36.8-bypass` | later | FAIL | PASS | 2.1 -> 0.45 |
| `auto:inductor:L1:+5V` | should | FAIL | PASS | 8.32 -> 0.23 |
| `auto:serves:C30` | should | FAIL | PASS | 1.05 -> 0.07 |
| `auto:serves:C4` | should | FAIL | PASS | 2.21 -> 0.07 |
| `auto:serves:C5` | should | FAIL | PASS | 2.02 -> 0.09 |

The patched placer's own report: PLACED FAR FROM THEIR ANCHOR: JP1 (next to A1: no room within 10 mm, searched 25 mm); D3 (next to A1: no room within 10 mm, searched 25 mm); C10 (next to A1: no room within 10 mm, searched 25 mm); C12 (next to L1: no room within 10 mm, searched 25 mm); R54 (next to A1: no room within 10 mm, searched 25 mm)

Repeatability (placed with PYTHONHASHSEED 1 and 2): before, 10 parts land elsewhere on the second run (D20, D21, D22, D23, D24, D25, R20, R21, R22, TP31); after, 0. The tables above use seed 1.
