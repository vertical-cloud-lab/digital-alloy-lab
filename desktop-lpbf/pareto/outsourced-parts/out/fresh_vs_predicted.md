# Fresh quotes against the fit's predictions (issue 391)

Five Xometry instant quotes read 2026-12-12 (07:17 to 07:40 UTC) through the lab Pi rig, signed in as PR 379 did: the 12 simplified pieces and the as-drawn MK-22b as a control. Prices are each quote's own record (`out/xometry/results/391-*.json`). Predictions are `out/predicted_options.csv` (variants: the fit's ratio on the base piece's own Dec 11 quote) or the fit alone (the control), made before the quotes were run.

| tier | n | median quote / predicted | median abs error | within the fit's LOO band |
|---|---|---|---|---|
| economy | 18 | 1.02 | 4% | 17 of 18 (×/÷ 1.14) |
| domestic economy | 16 | 1.03 | 13% | 13 of 16 (×/÷ 1.25) |
| standard | 16 | 1.03 | 12% | 13 of 16 (×/÷ 1.28) |
| expedite | 18 | 1.22 | 25% | 11 of 18 (×/÷ 1.39) |

| piece | qty | tier | quoted $ | predicted $ | quote / predicted |
|---|---|---|---|---|---|
| MK-03-S | 1 | domestic economy | 297.63 | 297.72 | 1.00 |
| MK-03-S | 1 | economy | 222.28 | 228.88 | 0.97 |
| MK-03-S | 1 | expedite | 521.55 | 382.95 | 1.36 |
| MK-03-S | 1 | standard | 353.53 | 348.07 | 1.02 |
| MK-04-S | 1 | domestic economy | 292.76 | 272.25 | 1.07 |
| MK-04-S | 1 | economy | 205.64 | 200.04 | 1.03 |
| MK-04-S | 1 | expedite | 548.26 | 587.43 | 0.93 |
| MK-04-S | 1 | standard | 363.13 | 326.15 | 1.11 |
| MK-05-S | 20 | domestic economy | 530.46 | 755.20 | 0.70 |
| MK-05-S | 20 | economy | 263.06 | 277.84 | 0.95 |
| MK-05-S | 20 | expedite | 1053.60 | 1108.26 | 0.95 |
| MK-05-S | 20 | standard | 617.40 | 997.16 | 0.62 |
| MK-06a-S | 1 | economy | 229.12 | 224.37 | 1.02 |
| MK-06a-S | 1 | expedite | 1040.27 | 857.90 | 1.21 |
| MK-06a-S | 2 | domestic economy | 718.92 | 596.42 | 1.21 |
| MK-06a-S | 2 | economy | 269.29 | 246.16 | 1.09 |
| MK-06a-S | 2 | expedite | 1591.18 | 1234.91 | 1.29 |
| MK-06a-S | 2 | standard | 878.06 | 715.21 | 1.23 |
| MK-06a-S2 | 1 | economy | 197.48 | 207.66 | 0.95 |
| MK-06a-S2 | 1 | expedite | 599.43 | 598.63 | 1.00 |
| MK-06a-S2 | 2 | domestic economy | 504.11 | 430.08 | 1.17 |
| MK-06a-S2 | 2 | economy | 224.62 | 227.82 | 0.99 |
| MK-06a-S2 | 2 | expedite | 1052.32 | 861.71 | 1.22 |
| MK-06a-S2 | 2 | standard | 581.09 | 503.01 | 1.16 |
| MK-10a-S | 1 | domestic economy | 679.77 | 676.36 | 1.00 |
| MK-10a-S | 1 | economy | 318.09 | 334.89 | 0.95 |
| MK-10a-S | 1 | expedite | 1615.35 | 929.24 | 1.74 |
| MK-10a-S | 1 | standard | 850.03 | 898.02 | 0.95 |
| MK-10c-S | 1 | domestic economy | 317.67 | 465.14 | 0.68 |
| MK-10c-S | 1 | economy | 221.91 | 253.66 | 0.88 |
| MK-10c-S | 1 | expedite | 687.76 | 642.84 | 1.07 |
| MK-10c-S | 1 | standard | 387.44 | 587.20 | 0.66 |
| MK-15c-S | 1 | domestic economy | 326.25 | 384.31 | 0.85 |
| MK-15c-S | 1 | economy | 226.54 | 232.20 | 0.98 |
| MK-15c-S | 1 | expedite | 661.76 | 463.55 | 1.43 |
| MK-15c-S | 1 | standard | 404.76 | 422.69 | 0.96 |
| MK-19b-S | 2 | domestic economy | 729.00 | 747.76 | 0.97 |
| MK-19b-S | 2 | economy | 290.59 | 279.71 | 1.04 |
| MK-19b-S | 2 | expedite | 1674.36 | 2103.76 | 0.80 |
| MK-19b-S | 2 | standard | 902.03 | 992.33 | 0.91 |
| MK-20c-S | 3 | domestic economy | 259.39 | 328.66 | 0.79 |
| MK-20c-S | 3 | economy | 183.23 | 178.54 | 1.03 |
| MK-20c-S | 3 | expedite | 430.59 | 667.79 | 0.65 |
| MK-20c-S | 3 | standard | 291.01 | 393.35 | 0.74 |
| MK-21a-S | 2 | domestic economy | 506.59 | 567.34 | 0.89 |
| MK-21a-S | 2 | economy | 238.37 | 226.93 | 1.05 |
| MK-21a-S | 2 | expedite | 1151.70 | 1142.95 | 1.01 |
| MK-21a-S | 2 | standard | 652.54 | 683.17 | 0.95 |
| MK-22b | 1 | domestic economy | 357.16 | 322.15 | 1.11 |
| MK-22b | 1 | economy | 219.05 | 224.10 | 0.98 |
| MK-22b | 1 | expedite | 753.46 | 488.69 | 1.54 |
| MK-22b | 1 | standard | 466.88 | 407.01 | 1.15 |
| MK-22b-S | 1 | domestic economy | 296.47 | 264.29 | 1.12 |
| MK-22b-S | 1 | economy | 205.19 | 195.31 | 1.05 |
| MK-22b-S | 1 | expedite | 599.81 | 580.82 | 1.03 |
| MK-22b-S | 1 | standard | 371.99 | 337.51 | 1.10 |
| MK-24-S | 1 | domestic economy | 359.46 | 288.71 | 1.25 |
| MK-24-S | 1 | economy | 256.99 | 241.83 | 1.06 |
| MK-24-S | 1 | expedite | 688.84 | 387.13 | 1.78 |
| MK-24-S | 1 | standard | 415.45 | 365.74 | 1.14 |
| MK-25-S | 1 | domestic economy | 334.33 | 292.44 | 1.14 |
| MK-25-S | 1 | economy | 239.41 | 223.67 | 1.07 |
| MK-25-S | 1 | expedite | 750.82 | 386.26 | 1.94 |
| MK-25-S | 1 | standard | 408.89 | 346.86 | 1.18 |
| MK-29c-S | 1 | domestic economy | 253.92 | 242.23 | 1.05 |
| MK-29c-S | 1 | economy | 194.24 | 192.23 | 1.01 |
| MK-29c-S | 1 | expedite | 529.12 | 322.14 | 1.64 |
| MK-29c-S | 1 | standard | 301.85 | 289.32 | 1.04 |

## Simplified against as drawn

Each simplified piece's fresh price against its base piece's own quote (PR 379, Dec 11; the control shows the day-to-day drift is nil at economy and standard), same tier, same quantity, both tiers selectable. `simplified_vs_as_drawn.csv`.

| piece | qty | economy as drawn → simplified | standard as drawn → simplified | expedite as drawn → simplified |
|---|---|---|---|---|
| MK-10c-S | 1 | 278.09 → 221.91 (-20%) | 707.62 → 387.44 (-45%) | not both selectable |
| MK-22b-S | 1 | 219.05 → 205.19 (-6%) | 466.88 → 371.99 (-20%) | 821.65 → 599.81 (-27%) |
| MK-03-S | 1 | 237.38 → 222.28 (-6%) | 405.37 → 353.53 (-13%) | not both selectable |
| MK-04-S | 1 | 210.54 → 205.64 (-2%) | 383.20 → 363.13 (-5%) | 688.70 → 548.26 (-20%) |
| MK-15c-S | 1 | 244.28 → 226.54 (-7%) | 498.35 → 404.76 (-19%) | not both selectable |
| MK-10a-S | 1 | 343.79 → 318.09 (-7%) | 1018.49 → 850.03 (-17%) | not both selectable |
| MK-24-S | 1 | 260.58 → 256.99 (-1%) | 495.18 → 415.45 (-16%) | not both selectable |
| MK-29c-S | 1 | 202.33 → 194.24 (-4%) | 340.10 → 301.85 (-11%) | not both selectable |
| MK-25-S | 1 | 235.37 → 239.41 (+2%) | 406.97 → 408.89 (+0%) | not both selectable |
| MK-20c-S | 3 | 178.54 → 183.23 (+3%) | 393.36 → 291.01 (-26%) | 667.80 → 430.59 (-36%) |
| MK-19b-S | 2 | 297.98 → 290.59 (-2%) | 1167.98 → 902.03 (-23%) | 2537.76 → 1674.36 (-34%) |
| MK-21a-S | 2 | 241.76 → 238.37 (-1%) | 804.10 → 652.54 (-19%) | 1378.74 → 1151.70 (-16%) |

economy: 12 pieces, median -3%, range -20% to +3%

standard: 12 pieces, median -18%, range -45% to +0%

expedite: 5 pieces, median -27%, range -36% to -17%

## Day-to-day drift (the control)

MK-22b as drawn, same STEP geometry, drawing and settings as PR 379's Q72-4189-4101 (2026-12-11):

| tier | Dec 11 | Dec 12 |
|---|---|---|
| economy | 219.05 | 219.05 |
| standard | 466.88 | 466.88 |
| expedite | 821.65 | 753.46 |

## Refit with the fresh quotes

`fit_with_fresh.json`: the design model refitted on PR 379's quotes plus the 40 fresh piece-tier prices at qty 1 (the 10 simplified pieces quoted at 1, and the control).

| tier | n before | R² before | LOO median abs before | n after | R² after | LOO median abs after |
|---|---|---|---|---|---|---|
| economy | 74 | 0.795 | 7.4% | 84 | 0.804 | 6.9% |
| domestic economy | 70 | 0.811 | 11.2% | 80 | 0.816 | 11.1% |
| standard | 74 | 0.793 | 11.5% | 84 | 0.798 | 12.4% |
| expedite | 67 | 0.7 | 19.0% | 77 | 0.678 | 23.4% |

A price Xometry lists for a tier the quote could not select (its own record has one for every tier) is not the price that tier would cost. Adding a flag for it (`design_nonsel`, predict with `nonsel` = 0):

| tier | n not selectable | factor on the price when not selectable | R² | LOO median abs |
|---|---|---|---|---|
| domestic economy | 22 | 1.05 | 0.817 | 11.3% |
| expedite | 51 | 0.60 | 0.825 | 15.0% |
