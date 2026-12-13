# The fixed fantasy conditioning (issue 343)

Written by `mcmc_fixed_fantasy.py`. MC pending points and fantasy models with the fitted noise are ORC's runs with local starts (`orc/results/step3/eifn/q*/{pending,fantasy}_local_seed*.json`); fantasy models with the fix are this rerun (`results/mcmc_batch/fixed_fantasy/`), from the same initial designs and NUTS fits and the same local-start code (which reproduces ORC's picks exactly on the GitHub runner). Regret: geometric mean over seeds with 95% percentile bootstrap intervals over seeds. Times: ORC used one core per run, the rerun 2 threads on a GitHub runner, so compare times within a machine.

### q = 2, 12 seeds (local starts for every method)

| method | final regret, geometric mean [95% CI] | median | batches with two points within 0.05 | median closest pair in a batch | acquisition s per batch | NUTS s per batch | machine |
|---|---|---|---|---|---|---|---|
| MC pending points (ORC) | 1.51e-05 [7.19e-06, 3.57e-05] | 1.19e-05 | 4 of 144 | 1.13 | 4.6 | 40.3 | ORC, 1 core |
| fantasy models, fitted noise (ORC) | 9.52e-06 [3.62e-06, 2.57e-05] | 7.29e-06 | 25 of 144 | 1.17 | 15.1 | 38.9 | ORC, 1 core |
| fantasy models, fixed (rerun) | 1.00e-05 [5.38e-06, 1.77e-05] | 8.65e-06 | 15 of 144 | 1.17 | 7.9 | 34.8 | GitHub runner, 2 threads |

Paired log10 regret (negative: the first method is better), q = 2, 12 seeds:

| comparison | cost 1260 | cost 1750 | cost 2240 (budget) | seeds where the first is better at 2240 (ties) |
|---|---|---|---|---|
| MC pending points (ORC) minus fantasy models, fixed (rerun) | -0.09 [-0.33, +0.14] | +0.08 [-0.29, +0.46] | +0.18 [-0.21, +0.55] | 4 of 12 (0) |
| fantasy models, fixed (rerun) minus fantasy models, fitted noise (ORC) | +0.26 [-0.17, +0.77] | +0.02 [-0.27, +0.35] | +0.02 [-0.40, +0.42] | 6 of 12 (0) |
| MC pending points (ORC) minus fantasy models, fitted noise (ORC) | +0.17 [-0.31, +0.67] | +0.10 [-0.40, +0.62] | +0.20 [-0.24, +0.66] | 4 of 12 (0) |

### q = 4, 12 seeds (local starts for every method)

| method | final regret, geometric mean [95% CI] | median | batches with two points within 0.05 | median closest pair in a batch | acquisition s per batch | NUTS s per batch | machine |
|---|---|---|---|---|---|---|---|
| MC pending points (ORC) | 3.47e-05 [1.56e-05, 8.79e-05] | 1.60e-05 | 11 of 72 | 0.16 | 17.4 | 41.1 | ORC, 1 core |
| fantasy models, fitted noise (ORC) | 2.56e-05 [9.68e-06, 6.94e-05] | 1.81e-05 | 41 of 72 | 0.03 | 48.0 | 39.3 | ORC, 1 core |
| fantasy models, fixed (rerun) | 8.88e-06 [3.39e-06, 2.59e-05] | 1.13e-05 | 17 of 72 | 0.10 | 24.3 | 35.6 | GitHub runner, 2 threads |

Paired log10 regret (negative: the first method is better), q = 4, 12 seeds:

| comparison | cost 1260 | cost 1750 | cost 2240 (budget) | seeds where the first is better at 2240 (ties) |
|---|---|---|---|---|
| MC pending points (ORC) minus fantasy models, fixed (rerun) | -0.06 [-0.39, +0.30] | +0.32 [-0.25, +0.94] | +0.59 [+0.23, +0.98] | 4 of 12 (0) |
| fantasy models, fixed (rerun) minus fantasy models, fitted noise (ORC) | +0.03 [-0.20, +0.24] | -0.07 [-0.58, +0.38] | -0.46 [-0.92, -0.00] | 8 of 12 (0) |
| MC pending points (ORC) minus fantasy models, fitted noise (ORC) | -0.03 [-0.39, +0.37] | +0.25 [-0.08, +0.63] | +0.13 [-0.36, +0.64] | 5 of 12 (0) |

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

