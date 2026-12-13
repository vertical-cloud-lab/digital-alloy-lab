# The fixed fantasy conditioning (issue 343)

Written by `mcmc_fixed_fantasy.py`. MC pending points and fantasy models with the fitted noise are ORC's runs with local starts (`orc/results/step3/eifn/q*/{pending,fantasy}_local_seed*.json`); fantasy models with the fix are this rerun (`results/mcmc_batch/fixed_fantasy/`), from the same initial designs and NUTS fits and the same local-start code (which reproduces ORC's picks exactly on the GitHub runner). Regret: geometric mean over seeds with 95% percentile bootstrap intervals over seeds. Times: ORC used one core per run, the rerun 2 threads on a GitHub runner, so compare times within a machine.

### q = 2, 15 seeds (local starts for every method)

| method | final regret, geometric mean [95% CI] | median | batches with two points within 0.05 | median closest pair in a batch | acquisition s per batch | NUTS s per batch | machine |
|---|---|---|---|---|---|---|---|
| MC pending points (ORC) | 1.43e-05 [7.23e-06, 3.06e-05] | 1.25e-05 | 5 of 180 | 1.11 | 4.5 | 39.4 | ORC, 1 core |
| fantasy models, fitted noise (ORC) | 1.82e-05 [6.78e-06, 5.51e-05] | 1.82e-05 | 32 of 180 | 1.16 | 15.2 | 38.6 | ORC, 1 core |
| fantasy models, fixed (rerun) | 2.76e-05 [9.00e-06, 1.45e-04] | 1.02e-05 | 16 of 180 | 1.17 | 7.8 | 34.7 | GitHub runner, 2 threads |

Paired log10 regret (negative: the first method is better), q = 2, 15 seeds:

| comparison | cost 1260 | cost 1750 | cost 2240 (budget) | seeds where the first is better at 2240 (ties) |
|---|---|---|---|---|
| MC pending points (ORC) minus fantasy models, fixed (rerun) | -0.03 [-0.25, +0.20] | +0.06 [-0.21, +0.35] | -0.29 [-0.95, +0.26] | 7 of 15 (0) |
| fantasy models, fixed (rerun) minus fantasy models, fitted noise (ORC) | +0.19 [-0.20, +0.60] | +0.14 [-0.19, +0.52] | +0.18 [-0.35, +0.80] | 7 of 15 (0) |
| MC pending points (ORC) minus fantasy models, fitted noise (ORC) | +0.16 [-0.24, +0.55] | +0.20 [-0.26, +0.69] | -0.10 [-0.66, +0.39] | 7 of 15 (0) |

### q = 4, 15 seeds (local starts for every method)

| method | final regret, geometric mean [95% CI] | median | batches with two points within 0.05 | median closest pair in a batch | acquisition s per batch | NUTS s per batch | machine |
|---|---|---|---|---|---|---|---|
| MC pending points (ORC) | 5.45e-05 [2.28e-05, 1.44e-04] | 2.26e-05 | 13 of 90 | 0.15 | 16.8 | 40.2 | ORC, 1 core |
| fantasy models, fitted noise (ORC) | 6.88e-05 [2.04e-05, 3.19e-04] | 4.63e-05 | 52 of 90 | 0.03 | 48.7 | 39.0 | ORC, 1 core |
| fantasy models, fixed (rerun) | 1.60e-05 [6.13e-06, 4.79e-05] | 1.54e-05 | 22 of 90 | 0.10 | 24.0 | 35.4 | GitHub runner, 2 threads |

Paired log10 regret (negative: the first method is better), q = 4, 15 seeds:

| comparison | cost 1260 | cost 1750 | cost 2240 (budget) | seeds where the first is better at 2240 (ties) |
|---|---|---|---|---|
| MC pending points (ORC) minus fantasy models, fixed (rerun) | +0.06 [-0.25, +0.39] | +0.42 [-0.08, +0.95] | +0.53 [+0.16, +0.90] | 6 of 15 (0) |
| fantasy models, fixed (rerun) minus fantasy models, fitted noise (ORC) | -0.11 [-0.38, +0.13] | -0.20 [-0.64, +0.22] | -0.63 [-1.08, -0.21] | 11 of 15 (0) |
| MC pending points (ORC) minus fantasy models, fitted noise (ORC) | -0.05 [-0.34, +0.26] | +0.22 [-0.10, +0.57] | -0.10 [-0.72, +0.44] | 7 of 15 (0) |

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

