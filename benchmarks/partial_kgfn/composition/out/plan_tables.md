# Starting-set plans and powder prices: tables

Written by `plan_analysis.py` from `out/plan_summary.json`. Regrets are x 1e-3, noiseless, seeds 0-47.

## The best regret reachable with only the starting powders

Median over seeds [10th, 90th percentile] of the best regret among the 16 starting powders with the
8 process inputs re-optimized for each, and of the best of the 16 starting evaluations themselves
(the design's process inputs). With all powders the best regret is 0.

### process re-optimized

| plan | none | weak | medium | strong |
|---|---|---|---|---|
| sobol | 0.13 [0.04, 0.30] | 3.87 [2.29, 4.93] | 8.33 [4.94, 11.12] | 13.76 [7.51, 19.00] |
| balanced | 0.00 [0.00, 0.00] | 3.02 [1.86, 3.02] | 6.24 [3.45, 8.04] | 9.55 [4.56, 14.29] |
| baseline | 0.00 [0.00, 0.00] | 3.02 [1.37, 3.02] | 7.95 [2.50, 8.04] | 11.92 [3.65, 14.29] |
| discovery | 0.00 [0.00, 0.00] | 3.02 [1.27, 3.02] | 6.74 [2.15, 8.04] | 9.73 [2.88, 14.29] |

### starting evaluations

| plan | none | weak | medium | strong |
|---|---|---|---|---|
| sobol | 64.99 [21.48, 142.84] | 132.53 [48.53, 237.35] | 200.89 [89.77, 291.07] | 279.84 [153.97, 625.59] |
| balanced | 60.45 [22.11, 140.97] | 108.02 [36.34, 226.17] | 176.18 [64.20, 259.22] | 240.83 [127.95, 317.50] |
| baseline | 60.13 [21.99, 140.85] | 113.88 [35.21, 221.90] | 176.18 [64.20, 259.73] | 224.93 [129.29, 318.89] |
| discovery | 61.22 [21.31, 143.49] | 116.58 [33.01, 230.67] | 188.94 [64.20, 259.19] | 213.19 [126.26, 320.23] |

## Which kind of starting powder is the best one (process re-optimized)

Share of the 48 seeds in which the best starting powder is of each kind.

| plan | level | oem_bought | oem_inhouse | literature | ai | explore |
|---|---|---|---|---|---|---|
| balanced | weak | 52% | 0% | 23% | 25% | 0% |
| balanced | medium | 31% | 0% | 31% | 38% | 0% |
| balanced | strong | 17% | 0% | 35% | 48% | 0% |
| baseline | weak | 65% | 0% | 19% | 17% | 0% |
| baseline | medium | 50% | 0% | 27% | 23% | 0% |
| baseline | strong | 35% | 0% | 29% | 35% | 0% |
| discovery | weak | 54% | 0% | 10% | 35% | 0% |
| discovery | medium | 27% | 0% | 17% | 56% | 0% |
| discovery | strong | 19% | 0% | 12% | 69% | 0% |

## Each kind's best-process regret

Median over all powders of that kind in the balanced plan, 48 seeds.

| level | oem_bought | oem_inhouse | literature | ai | explore |
|---|---|---|---|---|---|
| none | 0.00 | 0.69 | 0.69 | 0.70 | 0.69 |
| weak | 3.61 | 5.52 | 6.03 | 5.49 | 8.42 |
| medium | 9.30 | 11.43 | 12.71 | 11.43 | 15.93 |
| strong | 16.66 | 19.17 | 21.19 | 19.10 | 30.48 |

## OEM alloys: the vendor's powder against the lab's

Best-process regret of the vendor's powder (the best the lab's atomizer could make of the alloy) and
of the lab's powder at the design's atomization: median [10th, 90th percentile] over the seeds of the
balanced and baseline plans.

| level | alloy | phase fraction | bought | in-house, design atomization |
|---|---|---|---|---|
| none | oem_1 | 0.77 | 0.00 | 0.70 [0.20, 1.14] |
| none | oem_2 | 0.68 | 0.00 | 0.70 [0.40, 1.17] |
| none | oem_3 | 0.58 | 0.01 | 0.65 [0.15, 1.16] |
| none | oem_4 | 0.49 | 0.01 | 0.68 [0.16, 1.12] |
| weak | oem_1 | 0.77 | 3.02 | 5.33 [3.30, 8.98] |
| weak | oem_2 | 0.68 | 3.61 | 5.39 [4.23, 9.63] |
| weak | oem_3 | 0.58 | 4.10 | 5.70 [4.33, 9.75] |
| weak | oem_4 | 0.49 | 4.53 | 6.12 [4.88, 9.38] |
| medium | oem_1 | 0.77 | 8.04 | 10.85 [8.38, 15.38] |
| medium | oem_2 | 0.68 | 9.30 | 11.49 [10.08, 16.98] |
| medium | oem_3 | 0.58 | 10.13 | 12.33 [10.41, 17.43] |
| medium | oem_4 | 0.49 | 10.75 | 12.81 [11.20, 17.04] |
| strong | oem_1 | 0.77 | 14.29 | 17.78 [14.75, 23.12] |
| strong | oem_2 | 0.68 | 16.66 | 19.35 [17.56, 35.38] |
| strong | oem_3 | 0.58 | 18.04 | 20.71 [18.36, 41.07] |
| strong | oem_4 | 0.49 | 18.93 | 21.38 [19.47, 38.82] |

## Prices under the ledger (benchmark dollars)

A full pass on a new composition: 2,801 at 25 g a run, 1,801 at 50 g a run, 1,301 at 100 g a run (the stored runs charged 1,051).

| plan | g a run | starting set cost | atomizer runs | weeks at 3 runs a week | builds | days at 2 builds a day | reuse full pass, in-house | reuse full pass, bought |
|---|---|---|---|---|---|---|---|---|
| sobol | 25 | 44,816 | 128 | 42.7 | 80 | 40 | 1,250 | - |
| sobol | 50 | 28,816 | 64 | 21.3 | 80 | 40 | 1,000 | - |
| sobol | 100 | 20,816 | 32 | 10.7 | 80 | 40 | 1,000 | - |
| balanced | 25 | 39,266 | 104 | 34.7 | 80 | 40 | 1,250 | 750 |
| balanced | 50 | 26,266 | 52 | 17.3 | 80 | 40 | 1,000 | 750 |
| balanced | 100 | 19,766 | 26 | 8.7 | 80 | 40 | 1,000 | 750 |
| baseline | 25 | 37,416 | 96 | 32.0 | 80 | 40 | 1,250 | 750 |
| baseline | 50 | 25,416 | 48 | 16.0 | 80 | 40 | 1,000 | 750 |
| baseline | 100 | 19,416 | 24 | 8.0 | 80 | 40 | 1,000 | 750 |
| discovery | 25 | 41,116 | 112 | 37.3 | 80 | 40 | 1,250 | 750 |
| discovery | 50 | 27,116 | 56 | 18.7 | 80 | 40 | 1,000 | 750 |
| discovery | 100 | 20,116 | 28 | 9.3 | 80 | 40 | 1,000 | 750 |
