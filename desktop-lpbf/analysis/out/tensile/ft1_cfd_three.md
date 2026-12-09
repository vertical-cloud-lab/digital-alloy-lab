# FT-1T3: FT-1's cross-flow over a 112 x 51 mm plate with three blanks

Written by `analysis/tensile/ft1_cfd/ft1_three_bars.py` (issue #338, 2026-12-09): PR 294's purge case, k-omega SST, 600 iterations, with the plate, well block, nozzle, collector, hopper and their hoses changed in memory (see the script's docstring). Gas flows in +y, from the slot nozzle at y -32.5 to the collector at y +32.5. Horizontal speed (m/s) 1, 3 and 5 mm above the bed; bed shear (Pa) against the 63 um powder's pick-up band (0.053-0.118 Pa); tracers released 0.5-3 mm over the plate.

| Run | Region | 3 mm: mean (min-max) | share >= 2.5 m/s | 1 mm mean | 5 mm mean | bed shear mean / max |
|---|---|---|---|---|---|---|
| FT-1T3 | plate | 2.45 (1.94-2.72) | 46 % | 1.61 | 1.51 | 0.047 / 0.098 |
| FT-1T3 | all blanks | 2.45 (2.03-2.67) | 45 % | 1.67 | 1.48 | 0.051 / 0.083 |
| FT-1T3 | blank nearest the nozzle (y -16) | 2.63 (2.58-2.67) | 100 % | 1.73 | 1.30 | 0.067 / 0.083 |
| FT-1T3 | middle blank (y 0) | 2.47 (2.31-2.60) | 36 % | 1.79 | 1.49 | 0.053 / 0.059 |
| FT-1T3 | blank nearest the collector (y +16) | 2.25 (2.03-2.38) | 0 % | 1.48 | 1.65 | 0.032 / 0.045 |
| FT-1T, two bars, for reference | plate | 2.46 (2.13-2.69) | 44 % | 1.70 | 1.46 | 0.054 / 0.077 |
| FT-1T, two bars, for reference | all blanks | 2.47 (2.24-2.66) | 46 % | 1.75 | 1.44 | 0.056 / 0.077 |
| FT-1T, two bars, for reference | blank nearest the nozzle (y -7.5) | 2.57 (2.48-2.66) | 92 % | 1.82 | 1.34 | 0.068 / 0.077 |
| FT-1T, two bars, for reference | blank nearest the collector (y +7.5) | 2.36 (2.24-2.48) | 0 % | 1.69 | 1.54 | 0.044 / 0.054 |

| Run | Cells | Pressure drop | Fume caught / escaped / stalled | Caught, by blank (nozzle, middle, collector) |
|---|---|---|---|---|
| FT-1T3 | 400459 | 1.6 Pa | 97 % / 0.3 % / 2.6 % | 99 %, 100 %, 99 % |
| FT-1T, two bars, for reference | 369004 | 1.5 Pa | 94 % / 0.0 % / 6.2 % | - |
