# FT-1T3: FT-1's cross-flow over a 112 x 51 mm plate with three blanks

Written by `analysis/tensile/ft1_cfd/ft1_three_bars.py` (issue #338, 2026-12-09): PR 294's purge case, k-omega SST, 600 iterations, with the plate, well block, nozzle, collector, hopper and their hoses changed in memory (see the script's docstring). Gas flows in +y, from the slot nozzle at y -32.5 to the collector at y +32.5. Horizontal speed (m/s) 1, 3 and 5 mm above the bed; bed shear (Pa) against the 63 um powder's pick-up band (0.053-0.118 Pa); tracers released 0.5-3 mm over the plate.

| Run | Region | 3 mm: mean (min-max) | share >= 2.5 m/s | 1 mm mean | 5 mm mean | bed shear mean / max / area over 0.118 Pa |
|---|---|---|---|---|---|---|
| FT-1T3 | plate | 2.45 (1.94-2.72) | 46 % | 1.61 | 1.51 | 0.047 / 0.098 / 0.0 % |
| FT-1T3 | all blanks | 2.45 (2.03-2.67) | 45 % | 1.67 | 1.48 | 0.051 / 0.083 / 0.0 % |
| FT-1T3 | blank nearest the nozzle (y -16) | 2.63 (2.58-2.67) | 100 % | 1.73 | 1.30 | 0.067 / 0.083 / 0.0 % |
| FT-1T3 | middle blank (y 0) | 2.47 (2.31-2.60) | 36 % | 1.79 | 1.49 | 0.053 / 0.059 / 0.0 % |
| FT-1T3 | blank nearest the collector (y +16) | 2.25 (2.03-2.38) | 0 % | 1.48 | 1.65 | 0.032 / 0.045 / 0.0 % |
| FT-1T3, 1.2 x flow | plate | 2.88 (2.30-3.20) | 96 % | 1.98 | 1.80 | 0.063 / 0.138 / 0.3 % |
| FT-1T3, 1.2 x flow | all blanks | 2.89 (2.39-3.15) | 100 % | 2.04 | 1.77 | 0.066 / 0.109 / 0.0 % |
| FT-1T3, 1.2 x flow | blank nearest the nozzle (y -16) | 3.10 (3.04-3.15) | 100 % | 2.08 | 1.59 | 0.087 / 0.109 / 0.0 % |
| FT-1T3, 1.2 x flow | middle blank (y 0) | 2.92 (2.72-3.07) | 100 % | 2.19 | 1.77 | 0.069 / 0.078 / 0.0 % |
| FT-1T3, 1.2 x flow | blank nearest the collector (y +16) | 2.66 (2.39-2.81) | 99 % | 1.86 | 1.94 | 0.043 / 0.060 / 0.0 % |
| FT-1T, two bars, for reference | plate | 2.46 (2.13-2.69) | 44 % | 1.70 | 1.46 | 0.054 / 0.077 / 0.0 % |
| FT-1T, two bars, for reference | all blanks | 2.47 (2.24-2.66) | 46 % | 1.75 | 1.44 | 0.056 / 0.077 / 0.0 % |
| FT-1T, two bars, for reference | blank nearest the nozzle (y -7.5) | 2.57 (2.48-2.66) | 92 % | 1.82 | 1.34 | 0.068 / 0.077 / 0.0 % |
| FT-1T, two bars, for reference | blank nearest the collector (y +7.5) | 2.36 (2.24-2.48) | 0 % | 1.69 | 1.54 | 0.044 / 0.054 / 0.0 % |
| FT-1T, two bars, 1.2 x flow, for reference | plate | 2.90 (2.51-3.17) | 100 % | 2.08 | 1.73 | 0.071 / 0.107 / 0.0 % |
| FT-1T, two bars, 1.2 x flow, for reference | all blanks | 2.91 (2.65-3.14) | 100 % | 2.15 | 1.71 | 0.074 / 0.102 / 0.0 % |
| FT-1T, two bars, 1.2 x flow, for reference | blank nearest the nozzle (y -7.5) | 3.03 (2.92-3.14) | 100 % | 2.21 | 1.60 | 0.090 / 0.102 / 0.0 % |
| FT-1T, two bars, 1.2 x flow, for reference | blank nearest the collector (y +7.5) | 2.79 (2.65-2.94) | 100 % | 2.08 | 1.83 | 0.058 / 0.072 / 0.0 % |

| Run | Cells | Pressure drop | Fume caught / escaped / stalled | Caught, by blank (nozzle, middle, collector) |
|---|---|---|---|---|
| FT-1T3 | 400459 | 1.6 Pa | 97 % / 0.3 % / 2.6 % | 99 %, 100 %, 99 % |
| FT-1T3, 1.2 x flow | 400459 | 2.0 Pa | 97 % / 0.3 % / 2.5 % | 99 %, 100 %, 99 % |
| FT-1T, two bars, for reference | 369004 | 1.5 Pa | 94 % / 0.0 % / 6.2 % | - |
| FT-1T, two bars, 1.2 x flow, for reference | 369004 | 1.8 Pa | 95 % / 0.0 % / 5.4 % | - |
