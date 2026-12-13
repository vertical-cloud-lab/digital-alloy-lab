# The fixed fantasy conditioning (issue 343)

Written by `mcmc_fixed_fantasy.py`. MC pending points and fantasy models with the fitted noise are the first ORC run's runs with local starts (`orc/results/step3/eifn/q*/{pending,fantasy}_local_seed*.json`). Fantasy models with the fix are the second ORC session's 48 seeds (`orc/results_fixed_fantasy/`, `orc/fixed_fantasy.sh`, 2026-12-13) and the earlier rerun of seeds 0-14 on a GitHub runner (`results/mcmc_batch/fixed_fantasy/`), from the same initial designs and NUTS fits and the same local-start code. Regret: geometric mean over seeds with 95% percentile bootstrap intervals over seeds; differences are paired per seed. Times: ORC used one core per run, the GitHub runner 2 threads, so compare times within a machine.

## Fantasy models conditioned exactly, 48 seeds (ORC)

### q = 2, 48 seeds (local starts for every method)

| method | final regret, geometric mean [95% CI] | median | batches with two points within 0.05 | median closest pair in a batch | compute to spend the budget, s | acquisition s per batch | NUTS s per batch | machine |
|---|---|---|---|---|---|---|---|---|
| MC pending points | 1.82e-05 [1.09e-05, 3.44e-05] | 1.35e-05 | 25 of 576 | 1.12 | 515 | 4.4 | 38.5 | ORC, 1 core |
| fantasy models, fitted noise | 2.43e-05 [1.32e-05, 4.78e-05] | 1.78e-05 | 111 of 576 | 1.14 | 660 | 17.1 | 37.9 | ORC, 1 core |
| fantasy models, exact | 3.10e-05 [1.57e-05, 6.79e-05] | 1.39e-05 | 41 of 576 | 1.20 | 680 | 17.7 | 39.0 | ORC, 1 core |

Paired log10 regret (negative: the first method is better), 48 seeds:

| comparison | cost 1260 | cost 1750 | cost 2240 (budget) | seeds where the first is better at 2240 (ties) | compute, first / second |
|---|---|---|---|---|---|
| MC pending points minus fantasy models, exact | -0.01 [-0.18, +0.15] | +0.02 [-0.25, +0.26] | -0.23 [-0.59, +0.12] | 27 of 48 (0) | 0.76 |
| fantasy models, exact minus fantasy models, fitted noise | +0.08 [-0.13, +0.31] | -0.05 [-0.30, +0.21] | +0.11 [-0.10, +0.33] | 23 of 48 (0) | 1.03 |
| MC pending points minus fantasy models, fitted noise | +0.06 [-0.17, +0.31] | -0.03 [-0.35, +0.27] | -0.12 [-0.44, +0.20] | 23 of 48 (0) | 0.78 |

### q = 4, 48 seeds (local starts for every method)

| method | final regret, geometric mean [95% CI] | median | batches with two points within 0.05 | median closest pair in a batch | compute to spend the budget, s | acquisition s per batch | NUTS s per batch | machine |
|---|---|---|---|---|---|---|---|---|
| MC pending points | 4.82e-05 [2.78e-05, 8.84e-05] | 2.30e-05 | 41 of 288 | 0.15 | 344 | 17.3 | 40.0 | ORC, 1 core |
| fantasy models, fitted noise | 5.58e-05 [2.67e-05, 1.28e-04] | 2.72e-05 | 153 of 288 | 0.03 | 550 | 53.2 | 38.5 | ORC, 1 core |
| fantasy models, exact | 2.96e-05 [1.49e-05, 6.27e-05] | 2.43e-05 | 55 of 288 | 0.12 | 584 | 57.3 | 40.0 | ORC, 1 core |

Paired log10 regret (negative: the first method is better), 48 seeds:

| comparison | cost 1260 | cost 1750 | cost 2240 (budget) | seeds where the first is better at 2240 (ties) | compute, first / second |
|---|---|---|---|---|---|
| MC pending points minus fantasy models, exact | -0.04 [-0.25, +0.19] | +0.10 [-0.21, +0.41] | +0.21 [-0.06, +0.51] | 20 of 48 (0) | 0.59 |
| fantasy models, exact minus fantasy models, fitted noise | -0.05 [-0.20, +0.09] | +0.11 [-0.17, +0.40] | -0.28 [-0.55, +0.03] | 29 of 48 (0) | 1.05 |
| MC pending points minus fantasy models, fitted noise | -0.09 [-0.26, +0.09] | +0.22 [-0.04, +0.46] | -0.06 [-0.41, +0.29] | 26 of 48 (0) | 0.62 |

### q = 8, 48 seeds (local starts for every method)

| method | final regret, geometric mean [95% CI] | median | batches with two points within 0.05 | median closest pair in a batch | compute to spend the budget, s | acquisition s per batch | NUTS s per batch | machine |
|---|---|---|---|---|---|---|---|---|
| MC pending points | 4.90e-04 [2.74e-04, 9.18e-04] | 4.69e-04 | 49 of 144 | 0.07 | 300 | 59.9 | 40.3 | ORC, 1 core |
| fantasy models, fitted noise | 5.04e-04 [2.74e-04, 1.00e-03] | 5.26e-04 | 77 of 144 | 0.04 | 524 | 135.5 | 39.1 | ORC, 1 core |
| fantasy models, exact | 2.30e-04 [1.35e-04, 4.18e-04] | 4.06e-04 | 32 of 144 | 0.09 | 565 | 147.6 | 40.7 | ORC, 1 core |

Paired log10 regret (negative: the first method is better), 48 seeds:

| comparison | cost 1260 | cost 1750 | cost 2240 (budget) | seeds where the first is better at 2240 (ties) | compute, first / second |
|---|---|---|---|---|---|
| MC pending points minus fantasy models, exact | +0.22 [+0.10, +0.35] | +0.07 [-0.12, +0.25] | +0.33 [+0.08, +0.59] | 19 of 48 (0) | 0.53 |
| fantasy models, exact minus fantasy models, fitted noise | -0.11 [-0.25, +0.03] | -0.22 [-0.49, +0.04] | -0.34 [-0.62, -0.07] | 28 of 48 (0) | 1.07 |
| MC pending points minus fantasy models, fitted noise | +0.11 [-0.02, +0.24] | -0.15 [-0.37, +0.07] | -0.01 [-0.29, +0.26] | 25 of 48 (0) | 0.57 |

### Summary (48 seeds unless noted)

| q | MC pending points | fantasy, fitted noise | fantasy, exact | pending minus exact | exact minus fitted noise | batches with two points within 0.05: pending, fitted noise, exact | compute, pending / exact |
|---|---|---|---|---|---|---|---|
| 2 | 1.82e-05 | 2.43e-05 | 3.10e-05 | -0.23 [-0.59, +0.12] | +0.11 [-0.10, +0.33] | 25, 111 and 41 of 576 | 0.76 |
| 4 | 4.82e-05 | 5.58e-05 | 2.96e-05 | +0.21 [-0.06, +0.51] | -0.28 [-0.55, +0.03] | 41, 153 and 55 of 288 | 0.59 |
| 8 | 4.90e-04 | 5.04e-04 | 2.30e-04 | **+0.33 [+0.08, +0.59]** | **-0.34 [-0.62, -0.07]** | 49, 77 and 32 of 144 | 0.53 |

## The earlier rerun on a GitHub runner (seeds 0-14), and the same seeds on ORC

### q = 2, 15 seeds, exact method on a GitHub runner

| method | final regret, geometric mean [95% CI] | median | batches with two points within 0.05 | median closest pair in a batch | compute to spend the budget, s | acquisition s per batch | NUTS s per batch | machine |
|---|---|---|---|---|---|---|---|---|
| MC pending points | 1.43e-05 [7.23e-06, 3.06e-05] | 1.25e-05 | 5 of 180 | 1.11 | 527 | 4.5 | 39.4 | ORC, 1 core |
| fantasy models, fitted noise | 1.82e-05 [6.78e-06, 5.51e-05] | 1.82e-05 | 32 of 180 | 1.16 | 645 | 15.2 | 38.6 | ORC, 1 core |
| fantasy models, exact (GitHub runner) | 2.76e-05 [9.00e-06, 1.45e-04] | 1.02e-05 | 16 of 180 | 1.17 | 510 | 7.8 | 34.7 | GitHub runner, 2 threads |

Paired log10 regret (negative: the first method is better), 15 seeds:

| comparison | cost 1260 | cost 1750 | cost 2240 (budget) | seeds where the first is better at 2240 (ties) | compute, first / second |
|---|---|---|---|---|---|
| MC pending points minus fantasy models, exact (GitHub runner) | -0.03 [-0.25, +0.20] | +0.06 [-0.21, +0.35] | -0.29 [-0.95, +0.26] | 7 of 15 (0) | 1.03 |
| fantasy models, exact (GitHub runner) minus fantasy models, fitted noise | +0.19 [-0.20, +0.60] | +0.14 [-0.19, +0.52] | +0.18 [-0.35, +0.80] | 7 of 15 (0) | 0.79 |

### q = 2, the same 15 seeds, exact method on ORC and on the GitHub runner

| method | final regret, geometric mean [95% CI] | median | batches with two points within 0.05 | median closest pair in a batch | compute to spend the budget, s | acquisition s per batch | NUTS s per batch | machine |
|---|---|---|---|---|---|---|---|---|
| MC pending points | 1.43e-05 [7.23e-06, 3.06e-05] | 1.25e-05 | 5 of 180 | 1.11 | 527 | 4.5 | 39.4 | ORC, 1 core |
| fantasy models, exact | 3.45e-05 [1.13e-05, 1.67e-04] | 1.18e-05 | 16 of 180 | 1.21 | 665 | 17.3 | 38.1 | ORC, 1 core |
| fantasy models, exact (GitHub runner) | 2.76e-05 [9.00e-06, 1.45e-04] | 1.02e-05 | 16 of 180 | 1.17 | 510 | 7.8 | 34.7 | GitHub runner, 2 threads |

Paired log10 regret (negative: the first method is better), 15 seeds:

| comparison | cost 1260 | cost 1750 | cost 2240 (budget) | seeds where the first is better at 2240 (ties) | compute, first / second |
|---|---|---|---|---|---|
| MC pending points minus fantasy models, exact | -0.03 [-0.25, +0.20] | +0.11 [-0.13, +0.34] | -0.38 [-1.04, +0.18] | 8 of 15 (0) | 0.80 |
| fantasy models, exact minus fantasy models, exact (GitHub runner) | +0.00 [+0.00, +0.00] | -0.04 [-0.19, +0.09] | +0.10 [-0.05, +0.25] | 4 of 15 (0) | 1.29 |

### q = 4, 15 seeds, exact method on a GitHub runner

| method | final regret, geometric mean [95% CI] | median | batches with two points within 0.05 | median closest pair in a batch | compute to spend the budget, s | acquisition s per batch | NUTS s per batch | machine |
|---|---|---|---|---|---|---|---|---|
| MC pending points | 5.45e-05 [2.28e-05, 1.44e-04] | 2.26e-05 | 13 of 90 | 0.15 | 342 | 16.8 | 40.2 | ORC, 1 core |
| fantasy models, fitted noise | 6.88e-05 [2.04e-05, 3.19e-04] | 4.63e-05 | 52 of 90 | 0.03 | 526 | 48.7 | 39.0 | ORC, 1 core |
| fantasy models, exact (GitHub runner) | 1.60e-05 [6.13e-06, 4.79e-05] | 1.54e-05 | 22 of 90 | 0.10 | 357 | 24.0 | 35.4 | GitHub runner, 2 threads |

Paired log10 regret (negative: the first method is better), 15 seeds:

| comparison | cost 1260 | cost 1750 | cost 2240 (budget) | seeds where the first is better at 2240 (ties) | compute, first / second |
|---|---|---|---|---|---|
| MC pending points minus fantasy models, exact (GitHub runner) | +0.06 [-0.25, +0.39] | +0.42 [-0.08, +0.95] | +0.53 [+0.16, +0.90] | 6 of 15 (0) | 0.96 |
| fantasy models, exact (GitHub runner) minus fantasy models, fitted noise | -0.11 [-0.38, +0.13] | -0.20 [-0.64, +0.22] | -0.63 [-1.08, -0.21] | 11 of 15 (0) | 0.68 |

### q = 4, the same 15 seeds, exact method on ORC and on the GitHub runner

| method | final regret, geometric mean [95% CI] | median | batches with two points within 0.05 | median closest pair in a batch | compute to spend the budget, s | acquisition s per batch | NUTS s per batch | machine |
|---|---|---|---|---|---|---|---|---|
| MC pending points | 5.45e-05 [2.28e-05, 1.44e-04] | 2.26e-05 | 13 of 90 | 0.15 | 342 | 16.8 | 40.2 | ORC, 1 core |
| fantasy models, exact | 1.85e-05 [7.80e-06, 5.35e-05] | 1.24e-05 | 21 of 90 | 0.11 | 556 | 54.0 | 38.7 | ORC, 1 core |
| fantasy models, exact (GitHub runner) | 1.60e-05 [6.13e-06, 4.79e-05] | 1.54e-05 | 22 of 90 | 0.10 | 357 | 24.0 | 35.4 | GitHub runner, 2 threads |

Paired log10 regret (negative: the first method is better), 15 seeds:

| comparison | cost 1260 | cost 1750 | cost 2240 (budget) | seeds where the first is better at 2240 (ties) | compute, first / second |
|---|---|---|---|---|---|
| MC pending points minus fantasy models, exact | +0.06 [-0.25, +0.39] | +0.33 [-0.10, +0.81] | +0.47 [+0.02, +0.92] | 4 of 15 (0) | 0.62 |
| fantasy models, exact minus fantasy models, exact (GitHub runner) | +0.00 [+0.00, +0.00] | +0.09 [-0.21, +0.44] | +0.06 [-0.20, +0.33] | 7 of 15 (0) | 1.54 |

## Reproduction controls (second ORC session, seeds 0-7)

The first ORC run's MC-pending runs (commit d45e5cea) and fitted-noise fantasy runs (c8a7c4a8), rerun at the second session's commit with the same settings, environment lock and partition. Identical picks in every batch mean the code path and the environment reproduce exactly, so the paired differences above come from the conditioning alone.

| q | method | runs | identical in every batch | largest difference in a picked input | first different batch (runs that differ) |
|---|---|---|---|---|---|
| 2 | MC pending points | 8 | 8 of 8 | 0.0e+00 | none |
| 2 | fantasy models, fitted noise | 8 | 8 of 8 | 0.0e+00 | none |
| 4 | MC pending points | 8 | 8 of 8 | 0.0e+00 | none |
| 4 | fantasy models, fitted noise | 8 | 8 of 8 | 0.0e+00 | none |
| 8 | MC pending points | 8 | 8 of 8 | 0.0e+00 | none |
| 8 | fantasy models, fitted noise | 8 | 8 of 8 | 0.0e+00 | none |

### Reproduction across machines

ORC's MC-pending run with local starts, q = 2, seed 0, rerun on the GitHub runner: 12 of 12 batches compared, largest difference in a picked input 2.00e+00, first different batch 6; final regret 2.168e-05 here, 1.253e-05 on ORC.

### One batch's acquisition time on the same state and machine (4 seeds, initial fits)

| q | MC pending points, s | fantasy models, fitted noise, s | fantasy models, fixed, s | fixed / fitted noise | pending / fixed |
|---|---|---|---|---|---|
| 2 | 1.7 | 3.3 | 2.7 | 0.83 | 0.57 |
| 4 | 7.7 | 7.9 | 9.1 | 1.14 | 0.84 |

### Tower property next to the pending point (4 seeds)

(qEI([x, x_p]) - fantasy EI(x) - EI(x_p)) / EI(x_p): zero if the fantasy networks pass through their fantasies. x at distance 0 to 0.4 from x_p (5 random directions each) and 40 Sobol points.

| seed | EI(x_p) | fitted noise: at x_p | within 0.02 | Sobol x | fixed: at x_p | within 0.02 | Sobol x |
|---|---|---|---|---|---|---|---|
| 0 | 0.0917 | -0.1175 | -0.1154 | -0.0006 | -0.0004 | -0.0002 | -0.0000 |
| 1 | 0.1774 | -0.0659 | -0.0637 | -0.0002 | -0.0003 | -0.0001 | -0.0000 |
| 2 | 0.0894 | -0.1384 | -0.1360 | -0.0023 | -0.0005 | -0.0003 | -0.0003 |
| 3 | 0.0941 | -0.0942 | -0.0899 | +0.0001 | -0.0008 | -0.0003 | +0.0002 |

