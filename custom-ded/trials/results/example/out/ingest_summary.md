# Trial results (synthetic example)

Written by `ingest.py`. Thresholds: midpoint between the highest power that did not fuse and the lowest that did. eta = A_base x P_fusion,base / P* (PR 471 model at each machine's geometry).

## 1. Fusion thresholds and effective absorptance

| Case | Machine | Feedstock | v (mm/s) | layer (mm) | Bracket (W) | P* (W) | eta | eta range | out-of-order tracks |
|---|---|---|---|---|---|---|---|---|---|
| plate, 25 C | MX | CuNi | 10 | 0.12 | 420-430 | 425 | 0.321 | 0.318-0.325 | 0 |
| plate, 400 C | MX | CuNi | 10 | 0.12 | 300-350 | 325 | 0.311 | 0.289-0.337 | 0 |
| plate, 25 C | MX | CuNi | 10 | 0.2 | 400-450 | 425 | 0.325 | 0.307-0.346 | 0 |
| plate, 25 C | MX | CuNi | 15 | 0.12 | 400-450 | 425 | 0.333 | 0.314-0.353 | 0 |
| plate, 400 C | MX | CuNi | 15 | 0.12 | 300-350 | 325 | 0.322 | 0.299-0.349 | 0 |
| plate, 25 C | MX | CuNi | 15 | 0.2 | 400-450 | 425 | 0.339 | 0.320-0.360 | 0 |
| plate, 25 C | MX | CuNi | 5 | 0.12 | 350-400 | 375 | 0.351 | 0.329-0.376 | 0 |
| plate, 400 C | MX | CuNi | 5 | 0.12 | 250-300 | 275 | 0.355 | 0.325-0.391 | 0 |
| plate, 25 C | MX | CuNi | 5 | 0.2 | 350-400 | 375 | 0.354 | 0.332-0.379 | 0 |
| plate, 25 C | MX | NAB | 10 | 0.12 | 480-490 | 485 | 0.283 | 0.280-0.286 | 0 |
| plate, 400 C | MX | NAB | 10 | 0.12 | 300-350 | 325 | 0.307 | 0.285-0.332 | 0 |
| plate, 25 C | MX | NAB | 10 | 0.2 | 450-500 | 475 | 0.292 | 0.278-0.309 | 0 |
| plate, 25 C | MX | NAB | 15 | 0.12 | 450-500 | 475 | 0.298 | 0.283-0.315 | 0 |
| plate, 400 C | MX | NAB | 15 | 0.12 | 350-400 | 375 | 0.273 | 0.256-0.293 | 0 |
| plate, 25 C | MX | NAB | 15 | 0.2 | 450-500 | 475 | 0.303 | 0.288-0.320 | 0 |
| plate, 25 C | MX | NAB | 5 | 0.12 | 400-450 | 425 | 0.313 | 0.296-0.333 | 0 |
| plate, 400 C | MX | NAB | 5 | 0.12 | 300-350 | 325 | 0.298 | 0.276-0.322 | 0 |
| plate, 25 C | MX | NAB | 5 | 0.2 | 450-500 | 475 | 0.282 | 0.268-0.298 | 0 |
| plate, 25 C | X2 | CuNi | 10 | 0.4 | censored: no fusion up to 1000 |  |  | below 0.351 | 0 |
| plate, 400 C | X2 | CuNi | 10 | 0.4 | 760-780 | 770 | 0.338 | 0.333-0.342 | 1 |
| plate, 25 C | X2 | CuNi | 10 | 0.7 | censored: no fusion up to 1000 |  |  | below 0.367 | 0 |
| plate, 25 C | X2 | CuNi | 15 | 0.4 | censored: no fusion up to 1000 |  |  | below 0.380 | 0 |
| plate, 400 C | X2 | CuNi | 15 | 0.4 | 800-900 | 850 | 0.331 | 0.312-0.351 | 0 |
| plate, 25 C | X2 | CuNi | 15 | 0.7 | censored: no fusion up to 1000 |  |  | below 0.403 | 0 |
| plate, 25 C | X2 | CuNi | 5 | 0.4 | 900-1000 | 950 | 0.339 | 0.323-0.358 | 0 |
| plate, 400 C | X2 | CuNi | 5 | 0.4 | 700-800 | 750 | 0.319 | 0.299-0.341 | 0 |
| plate, 25 C | X2 | CuNi | 5 | 0.7 | 900-1000 | 950 | 0.348 | 0.330-0.367 | 0 |
| plate, 25 C | X2 | NAB | 10 | 0.4 | censored: no fusion up to 1000 |  |  | below 0.349 | 0 |
| plate, 400 C | X2 | NAB | 10 | 0.4 | 820-840 | 830 | 0.304 | 0.300-0.308 | 0 |
| plate, 25 C | X2 | NAB | 10 | 0.7 | censored: no fusion up to 1000 |  |  | below 0.362 | 0 |
| plate, 25 C | X2 | NAB | 15 | 0.4 | censored: no fusion up to 1000 |  |  | below 0.374 | 0 |
| plate, 400 C | X2 | NAB | 15 | 0.4 | 900-1000 | 950 | 0.284 | 0.270-0.300 | 0 |
| plate, 25 C | X2 | NAB | 15 | 0.7 | censored: no fusion up to 1000 |  |  | below 0.394 | 0 |
| plate, 25 C | X2 | NAB | 5 | 0.4 | censored: no fusion up to 1000 |  |  | below 0.324 | 0 |
| plate, 400 C | X2 | NAB | 5 | 0.4 | 700-800 | 750 | 0.313 | 0.293-0.335 | 0 |
| plate, 25 C | X2 | NAB | 5 | 0.7 | censored: no fusion up to 1000 |  |  | below 0.330 | 0 |
| wall, 25 C | MX | CuNi | 10 | 0.12 | 100-150 | 125 | 0.318 | 0.265-0.397 | 0 |
| wall, 25 C | MX | NAB | 10 | 0.12 | 75-125 | 100 | 0.385 | 0.308-0.514 | 0 |
| wall, 25 C | X2 | CuNi | 10 | 0.4 | 400-550 | 475 | 0.308 | 0.266-0.366 | 0 |
| wall, 25 C | X2 | NAB | 10 | 0.4 | 450-600 | 525 | 0.265 | 0.232-0.309 | 0 |

## 2. eta from each fused track's depth and width (median, with the number of tracks)

| Machine | Feedstock | eta from depth | eta from half-width |
|---|---|---|---|
| MX | CuNi | 0.327 (n=29) | 0.326 (n=29) |
| MX | NAB | 0.297 (n=20) | 0.295 (n=20) |
| X2 | CuNi | 0.335 (n=11) | 0.327 (n=11) |
| X2 | NAB | 0.295 (n=9) | 0.307 (n=9) |

## 3. Do the X2 and the MX agree? (decision map row 3: within about 15 %)

| Alloy | eta, X2 (median of bracketed plate thresholds) | eta, MX | MX / X2 | Spot scaling holds? |
|---|---|---|---|---|
| NAB | 0.304 | 0.298 | 0.98 | yes |
| CuNi90 | 0.338 | 0.333 | 0.98 | yes |

## 4. Laser power (decision map row 1): measured eta against the eta CuDED-1 needs

eta is the X2's where it has one (the smaller extrapolation), else the MX's.

| Alloy | v (mm/s) | Case | eta measured | needed for 1 kW | needed for 1.5 kW | Verdict |
|---|---|---|---|---|---|---|
| NAB | 5 | plate, 25 C | 0.304 | 0.389 | 0.259 | 1.5 kW suffices |
| NAB | 5 | plate, 400 C | 0.304 | 0.283 | 0.188 | 1 kW suffices |
| NAB | 5 | wall, 25 C | 0.304 | 0.134 | 0.089 | 1 kW suffices |
| NAB | 10 | plate, 25 C | 0.304 | 0.419 | 0.279 | 1.5 kW suffices |
| NAB | 10 | plate, 400 C | 0.304 | 0.304 | 0.203 | borderline for 1 kW (within 5 %): run the fine ladder at this speed, or plan 1.5 kW |
| NAB | 10 | wall, 25 C | 0.304 | 0.176 | 0.117 | 1 kW suffices |
| CuNi90 | 5 | plate, 25 C | 0.338 | 0.388 | 0.258 | 1.5 kW suffices |
| CuNi90 | 5 | plate, 400 C | 0.338 | 0.287 | 0.192 | 1 kW suffices |
| CuNi90 | 5 | wall, 25 C | 0.338 | 0.139 | 0.093 | 1 kW suffices |
| CuNi90 | 10 | plate, 25 C | 0.338 | 0.422 | 0.281 | 1.5 kW suffices |
| CuNi90 | 10 | plate, 400 C | 0.338 | 0.313 | 0.208 | 1 kW suffices |
| CuNi90 | 10 | wall, 25 C | 0.338 | 0.186 | 0.124 | 1 kW suffices |

## 5. Preheat ratio (decision map row 2): P*(400 C) / P*(25 C), same machine, speed and layer

| Machine | Feedstock | v (mm/s) | ratio | note |
|---|---|---|---|---|
| MX | CuNi | 10 | 0.76 | |
| MX | CuNi | 15 | 0.76 | |
| MX | CuNi | 5 | 0.73 | |
| MX | NAB | 10 | 0.67 | |
| MX | NAB | 15 | 0.79 | |
| MX | NAB | 5 | 0.76 | |
| X2 | CuNi | 10 | below 0.77 | cold threshold above 1000 W |
| X2 | CuNi | 15 | below 0.85 | cold threshold above 1000 W |
| X2 | CuNi | 5 | 0.79 | |
| X2 | NAB | 10 | below 0.83 | cold threshold above 1000 W |
| X2 | NAB | 15 | below 0.95 | cold threshold above 1000 W |
| X2 | NAB | 5 | below 0.75 | cold threshold above 1000 W |

## 6. Archimedes density

| Specimen | State | Density (g/cm3) | Relative |
|---|---|---|---|
| X2-NAB-W-1 | machined | 7.605 | 99.54% |
| X2-NAB-C-2 | machined | 7.543 | 98.73% |
| X2-NAB-C-3 | machined | 7.562 | 98.98% |
| X2-NAB-C-4 | machined | 7.580 | 99.21% |
| X2-NAB-C-5 | machined | 7.560 | 98.95% |
| X2-CuNi-W-6 | machined | 8.830 | 98.77% |
| X2-CuNi-C-7 | machined | 8.851 | 99.01% |
| X2-CuNi-C-8 | machined | 8.767 | 98.06% |
| X2-CuNi-C-9 | machined | 8.948 | 100.09% |
| X2-CuNi-C-10 | machined | 8.804 | 98.48% |
| MX-NAB-W-11 | machined | 7.525 | 98.50% |
| MX-NAB-C-12 | machined | 7.548 | 98.80% |
| MX-NAB-C-13 | machined | 7.536 | 98.63% |
| MX-NAB-C-14 | machined | 7.602 | 99.50% |
| MX-CuNi-W-15 | machined | 8.866 | 99.17% |
| MX-CuNi-C-16 | machined | 8.921 | 99.78% |
| MX-CuNi-C-17 | machined | 8.949 | 100.10% |
| MX-CuNi-C-18 | machined | 8.888 | 99.42% |

## 7. Catchment (decision map row 5)

18 walls and cubes: median 43%, range 35%-53%. Replace the 30 / 50 / 70 % cases in ../lab-fit/feedstock_use.csv with the median.

## 8. Gradient composition (decision map row 7)

9 steps: largest error 1.0 wt% Ni, mean +0.0. Rule: within about +-1.5 wt% -> blending in the head works: yes.
