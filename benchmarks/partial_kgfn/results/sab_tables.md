# BoTorch's sample_around_best in place of the local starts (hosted check)

Written by `mcmc_sab.py`. EIFN with MC pending points on Manu, q = 2, 4 and 8, the budget of 24 evaluations after 8 initial ones (cost 2240), and q = 1 where it ran. `sample_around_best` arms: BoTorch's sequential greedy with the option at every step, on a GitHub runner; the other arms are the first ORC session's runs of the same seeds, from the same initial fits. Compute times are not comparable across machines.

## q = 2, seeds 0-7 (8)

| method | final regret, geometric mean [95% CI] | median | batches with two points within 0.05 | acquisition s per batch | NUTS s per batch | machine |
|---|---|---|---|---|---|---|
| default starts (ORC) | 1.01e-04 [1.65e-05, 5.25e-04] | 2.80e-04 | 0 of 96 | 10.2 | 51.0 | ORC, 1 core |
| local starts (ORC) | 1.86e-05 [7.08e-06, 6.12e-05] | 1.30e-05 | 3 of 96 | 4.7 | 40.7 | ORC, 1 core |
| sample_around_best, σ = 1e-3 | 2.66e-05 [6.84e-06, 9.39e-05] | 3.95e-05 | 6 of 96 | 3.8 | 28.7 | GitHub runner, 2 threads |
| sample_around_best, σ = 0.025 | 7.81e-06 [3.77e-06, 1.53e-05] | 1.04e-05 | 3 of 96 | 4.0 | 29.7 | GitHub runner, 2 threads |

Paired log10 regret, first minus second (negative: the first is better), 8 seeds:

| comparison | cost 1260 | cost 1750 | cost 2240 (budget) | p at the budget | seeds where the first is better (ties) |
|---|---|---|---|---|---|
| sample_around_best, σ = 1e-3 minus local starts (ORC) | +0.06 [-0.35, +0.41] | -0.18 [-0.53, +0.16] | +0.16 [-0.33, +0.60] | 0.539 | 2 of 8 (0) |
| sample_around_best, σ = 0.025 minus local starts (ORC) | -0.08 [-0.53, +0.38] | -0.43 [-0.71, -0.14] | -0.38 [-1.02, +0.13] | 0.311 | 5 of 8 (0) |
| sample_around_best, σ = 1e-3 minus default starts (ORC) | -0.24 [-0.67, +0.16] | -1.08 [-1.36, -0.79] | -0.58 [-1.04, -0.09] | 0.078 | 5 of 8 (0) |
| sample_around_best, σ = 0.025 minus default starts (ORC) | -0.38 [-0.88, +0.10] | -1.32 [-1.82, -0.84] | -1.11 [-1.75, -0.45] | 0.031 | 6 of 8 (0) |
| sample_around_best, σ = 0.025 minus sample_around_best, σ = 1e-3 | -0.14 [-0.51, +0.21] | -0.24 [-0.72, +0.28] | -0.53 [-1.11, -0.13] | 0.032 | 6 of 8 (0) |
| local starts (ORC) minus default starts (ORC) | -0.30 [-0.78, +0.18] | -0.90 [-1.23, -0.55] | -0.73 [-1.51, -0.02] | 0.118 | 6 of 8 (0) |

## q = 4, seeds 0-6 (7)

| method | final regret, geometric mean [95% CI] | median | batches with two points within 0.05 | acquisition s per batch | NUTS s per batch | machine |
|---|---|---|---|---|---|---|
| default starts (ORC) | 5.43e-04 [1.06e-04, 2.69e-03] | 5.50e-04 | 0 of 42 | 39.8 | 52.7 | ORC, 1 core |
| local starts (ORC) | 2.96e-05 [1.20e-05, 1.08e-04] | 1.57e-05 | 5 of 42 | 17.5 | 42.5 | ORC, 1 core |
| sample_around_best, σ = 1e-3 | 4.66e-05 [1.16e-05, 1.66e-04] | 3.01e-05 | 5 of 42 | 17.6 | 30.1 | GitHub runner, 2 threads |
| sample_around_best, σ = 0.025 | 7.40e-06 [3.85e-06, 1.33e-05] | 8.90e-06 | 5 of 42 | 16.7 | 30.3 | GitHub runner, 2 threads |

Paired log10 regret, first minus second (negative: the first is better), 7 seeds:

| comparison | cost 1260 | cost 1750 | cost 2240 (budget) | p at the budget | seeds where the first is better (ties) |
|---|---|---|---|---|---|
| sample_around_best, σ = 1e-3 minus local starts (ORC) | +0.01 [-0.51, +0.46] | +0.09 [-0.29, +0.54] | +0.20 [-0.33, +0.76] | 0.593 | 2 of 7 (0) |
| sample_around_best, σ = 0.025 minus local starts (ORC) | -0.12 [-0.63, +0.33] | -0.18 [-0.73, +0.39] | -0.60 [-1.11, -0.14] | 0.093 | 5 of 7 (0) |
| sample_around_best, σ = 1e-3 minus default starts (ORC) | -0.26 [-0.83, +0.26] | -0.72 [-1.41, +0.15] | -1.07 [-1.95, -0.30] | 0.094 | 5 of 7 (0) |
| sample_around_best, σ = 0.025 minus default starts (ORC) | -0.39 [-1.05, +0.25] | -0.99 [-1.50, -0.40] | -1.87 [-2.70, -0.96] | 0.031 | 6 of 7 (0) |
| sample_around_best, σ = 0.025 minus sample_around_best, σ = 1e-3 | -0.13 [-0.50, +0.17] | -0.26 [-0.68, +0.18] | -0.80 [-1.23, -0.33] | 0.046 | 6 of 7 (0) |
| local starts (ORC) minus default starts (ORC) | -0.27 [-0.64, +0.05] | -0.81 [-1.54, +0.21] | -1.26 [-2.04, -0.40] | 0.062 | 6 of 7 (0) |

## q = 8, seeds 0-6 (7)

| method | final regret, geometric mean [95% CI] | median | batches with two points within 0.05 | acquisition s per batch | NUTS s per batch | machine |
|---|---|---|---|---|---|---|
| default starts (ORC) | 2.42e-03 [7.95e-04, 7.54e-03] | 2.29e-03 | 0 of 21 | 118.9 | 46.3 | ORC, 1 core |
| local starts (ORC) | 2.62e-04 [3.75e-05, 1.50e-03] | 5.81e-04 | 3 of 21 | 60.0 | 41.7 | ORC, 1 core |
| sample_around_best, σ = 1e-3 | 4.98e-04 [7.45e-05, 3.35e-03] | 5.45e-04 | 6 of 21 | 52.5 | 31.3 | GitHub runner, 2 threads |
| sample_around_best, σ = 0.025 | 5.12e-04 [1.14e-04, 2.00e-03] | 8.71e-04 | 4 of 21 | 55.1 | 32.1 | GitHub runner, 2 threads |

Paired log10 regret, first minus second (negative: the first is better), 7 seeds:

| comparison | cost 1260 | cost 1750 | cost 2240 (budget) | p at the budget | seeds where the first is better (ties) |
|---|---|---|---|---|---|
| sample_around_best, σ = 1e-3 minus local starts (ORC) | +0.02 [-0.24, +0.30] | +0.27 [-0.05, +0.64] | +0.28 [-0.88, +1.43] | 0.685 | 3 of 7 (0) |
| sample_around_best, σ = 0.025 minus local starts (ORC) | -0.02 [-0.48, +0.29] | +0.06 [-0.43, +0.56] | +0.29 [+0.01, +0.58] | 0.141 | 2 of 7 (0) |
| sample_around_best, σ = 1e-3 minus default starts (ORC) | -0.20 [-0.41, -0.04] | +0.08 [-0.19, +0.42] | -0.69 [-1.35, -0.06] | 0.125 | 4 of 7 (0) |
| sample_around_best, σ = 0.025 minus default starts (ORC) | -0.24 [-0.63, +0.01] | -0.13 [-0.64, +0.42] | -0.67 [-1.28, -0.02] | 0.078 | 6 of 7 (0) |
| sample_around_best, σ = 0.025 minus sample_around_best, σ = 1e-3 | -0.05 [-0.45, +0.29] | -0.20 [-0.63, +0.22] | +0.01 [-0.99, +1.06] | 1.000 | 3 of 7 (0) |
| local starts (ORC) minus default starts (ORC) | -0.22 [-0.37, -0.09] | -0.19 [-0.67, +0.25] | -0.97 [-1.84, -0.11] | 0.110 | 5 of 7 (0) |

## Summary at the budget

| q | seeds | sample_around_best, σ = 1e-3 minus local starts | sample_around_best, σ = 0.025 minus local starts | sample_around_best, σ = 1e-3 minus default starts | sample_around_best, σ = 0.025 minus default starts | local minus default starts |
|---|---|---|---|---|---|---|
| 2 | 8 | +0.16 [-0.33, +0.60]; p 0.54, Holm 1.00 | -0.38 [-1.02, +0.13]; p 0.31, Holm 1.00 | -0.58 [-1.04, -0.09]; p 0.08, Holm 0.31 | -1.11 [-1.75, -0.45]; p 0.03, Holm 0.18 | -0.73 [-1.51, -0.02]; p 0.12 |
| 4 | 7 | +0.20 [-0.33, +0.76]; p 0.59, Holm 1.00 | -0.60 [-1.11, -0.14]; p 0.09, Holm 0.56 | -1.07 [-1.95, -0.30]; p 0.09, Holm 0.31 | -1.87 [-2.70, -0.96]; p 0.03, Holm 0.18 | -1.26 [-2.04, -0.40]; p 0.06 |
| 8 | 7 | +0.28 [-0.88, +1.43]; p 0.69, Holm 1.00 | +0.29 [+0.01, +0.58]; p 0.14, Holm 0.70 | -0.69 [-1.35, -0.06]; p 0.12, Holm 0.31 | -0.67 [-1.28, -0.02]; p 0.08, Holm 0.31 | -0.97 [-1.84, -0.11]; p 0.11 |

## Same state, four batches (GitHub runner)

At one late state per seed (after 16 evaluations of the seed's first MC-pending run, the state of `orc/batch_check.py`), the next batch built four ways with the run's settings and seed, all scored by their qEI on the SAAS network with the same 4096 QMC samples. Ratios are to the local starts' batch: geometric means over seeds with 95% bootstrap intervals.

| q | seeds | method | qEI / local starts' | at least as good as local starts | best point's regret, geometric mean | closest pair in the batch, median | s per batch |
|---|---|---|---|---|---|---|---|
| 2 | 4 | default starts | 0.42 [0.12, 0.94] | 0 of 4 | 4.27e-03 | 2.17 | 4.4 |
| 2 | 4 | local starts | 1 |  | 1.21e-03 | 0.82 | 3.4 |
| 2 | 4 | sample_around_best, σ = 1e-3 | 1.02 [0.87, 1.20] | 3 of 4 | 1.15e-03 | 0.08 | 4.8 |
| 2 | 4 | sample_around_best, σ = 0.025 | 1.17 [1.02, 1.33] | 3 of 4 | 9.46e-04 | 0.13 | 4.4 |
| 4 | 4 | default starts | 0.28 [0.17, 0.45] | 0 of 4 | 5.77e-02 | 0.62 | 13.5 |
| 4 | 4 | local starts | 1 |  | 3.81e-04 | 0.11 | 10.3 |
| 4 | 4 | sample_around_best, σ = 1e-3 | 0.77 [0.65, 0.92] | 0 of 4 | 4.75e-04 | 0.04 | 14.3 |
| 4 | 4 | sample_around_best, σ = 0.025 | 0.83 [0.74, 0.95] | 1 of 4 | 4.91e-04 | 0.09 | 18.3 |
| 8 | 4 | default starts | 0.10 [0.03, 0.51] | 0 of 4 | 4.56e-02 | 0.22 | 43.1 |
| 8 | 4 | local starts | 1 |  | 1.60e-03 | 0.04 | 35.5 |
| 8 | 4 | sample_around_best, σ = 1e-3 | 1.03 [0.98, 1.08] | 3 of 4 | 1.56e-03 | 0.09 | 66.6 |
| 8 | 4 | sample_around_best, σ = 0.025 | 1.00 [0.98, 1.01] | 2 of 4 | 1.68e-03 | 0.07 | 57.3 |

The rebuilt states are this machine's, not ORC's: the NUTS refit at the late state drifts across machines, as the runs do, so the first run's own batch there has a qEI within a relative 0.26 (median; at most 0.79) of what `orc/batch_check.py` recorded on ORC. All four methods share each rebuilt state, so the comparison is within one machine.
Without a refit the machines agree: at the first state (the committed initial fit) the run's first batch scores within a relative 6e-05 of ORC's record (12 states).
