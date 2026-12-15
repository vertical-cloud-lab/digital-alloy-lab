# BoTorch's sample_around_best in place of the local starts (hosted check)

Written by `mcmc_sab.py`. EIFN with MC pending points on Manu, q = 2, 4 and 8, the budget of 24 evaluations after 8 initial ones (cost 2240). `sample_around_best` arms: BoTorch's sequential greedy with the option at every step, on a GitHub runner; the other arms are the first ORC session's runs of the same seeds, from the same initial fits. Compute times are not comparable across machines.

## q = 2, seeds 0-4 (5)

| method | final regret, geometric mean [95% CI] | median | batches with two points within 0.05 | acquisition s per batch | NUTS s per batch | machine |
|---|---|---|---|---|---|---|
| default starts (ORC) | 9.62e-05 [1.37e-05, 7.50e-04] | 4.48e-05 | 0 of 60 | 9.2 | 53.0 | ORC, 1 core |
| local starts (ORC) | 7.62e-06 [4.05e-06, 1.43e-05] | 8.89e-06 | 2 of 60 | 4.6 | 40.7 | ORC, 1 core |
| sample_around_best, σ = 1e-3 | 1.48e-05 [3.83e-06, 4.87e-05] | 1.33e-05 | 4 of 60 | 3.7 | 28.5 | GitHub runner, 2 threads |
| sample_around_best, σ = 0.025 | 7.55e-06 [2.93e-06, 1.35e-05] | 1.23e-05 | 1 of 60 | 4.1 | 29.2 | GitHub runner, 2 threads |

Paired log10 regret, first minus second (negative: the first is better), 5 seeds:

| comparison | cost 1260 | cost 1750 | cost 2240 (budget) | p at the budget | seeds where the first is better (ties) |
|---|---|---|---|---|---|
| sample_around_best, σ = 1e-3 minus local starts (ORC) | -0.18 [-0.66, +0.18] | -0.04 [-0.38, +0.41] | +0.29 [-0.52, +0.94] | 0.499 | 1 of 5 (0) |
| sample_around_best, σ = 0.025 minus local starts (ORC) | -0.50 [-0.83, -0.18] | -0.42 [-0.76, -0.08] | -0.00 [-0.54, +0.45] | 1.000 | 2 of 5 (0) |
| sample_around_best, σ = 1e-3 minus default starts (ORC) | -0.17 [-0.32, -0.02] | -1.24 [-1.54, -0.99] | -0.81 [-1.30, -0.28] | 0.126 | 4 of 5 (0) |
| sample_around_best, σ = 0.025 minus default starts (ORC) | -0.50 [-0.98, -0.00] | -1.63 [-2.18, -1.07] | -1.11 [-1.84, -0.37] | 0.126 | 4 of 5 (0) |
| sample_around_best, σ = 0.025 minus sample_around_best, σ = 1e-3 | -0.32 [-0.82, +0.20] | -0.39 [-0.91, +0.06] | -0.29 [-0.59, +0.01] | 0.249 | 3 of 5 (0) |
| local starts (ORC) minus default starts (ORC) | +0.01 [-0.39, +0.52] | -1.21 [-1.50, -0.92] | -1.10 [-2.14, -0.24] | 0.125 | 4 of 5 (0) |

## q = 4, seeds 0-4 (5)

| method | final regret, geometric mean [95% CI] | median | batches with two points within 0.05 | acquisition s per batch | NUTS s per batch | machine |
|---|---|---|---|---|---|---|
| default starts (ORC) | 9.44e-04 [1.05e-04, 6.39e-03] | 1.50e-03 | 0 of 30 | 35.6 | 52.9 | ORC, 1 core |
| local starts (ORC) | 1.60e-05 [1.00e-05, 2.56e-05] | 1.57e-05 | 3 of 30 | 17.9 | 43.1 | ORC, 1 core |
| sample_around_best, σ = 1e-3 | 3.53e-05 [6.86e-06, 1.92e-04] | 3.01e-05 | 4 of 30 | 17.9 | 30.2 | GitHub runner, 2 threads |
| sample_around_best, σ = 0.025 | 6.15e-06 [2.79e-06, 1.35e-05] | 8.90e-06 | 2 of 30 | 16.9 | 30.3 | GitHub runner, 2 threads |

Paired log10 regret, first minus second (negative: the first is better), 5 seeds:

| comparison | cost 1260 | cost 1750 | cost 2240 (budget) | p at the budget | seeds where the first is better (ties) |
|---|---|---|---|---|---|
| sample_around_best, σ = 1e-3 minus local starts (ORC) | -0.15 [-0.80, +0.42] | +0.21 [-0.31, +0.73] | +0.34 [-0.38, +1.18] | 0.562 | 1 of 5 (0) |
| sample_around_best, σ = 0.025 minus local starts (ORC) | -0.05 [-0.77, +0.56] | +0.06 [-0.43, +0.66] | -0.41 [-0.88, +0.06] | 0.250 | 3 of 5 (0) |
| sample_around_best, σ = 1e-3 minus default starts (ORC) | -0.37 [-1.11, +0.41] | -1.24 [-1.64, -0.85] | -1.43 [-2.43, -0.43] | 0.125 | 4 of 5 (0) |
| sample_around_best, σ = 0.025 minus default starts (ORC) | -0.26 [-1.12, +0.59] | -1.39 [-1.68, -1.08] | -2.19 [-3.20, -0.92] | 0.126 | 4 of 5 (0) |
| sample_around_best, σ = 0.025 minus sample_around_best, σ = 1e-3 | +0.11 [-0.06, +0.28] | -0.15 [-0.62, +0.32] | -0.76 [-1.34, -0.18] | 0.188 | 4 of 5 (0) |
| local starts (ORC) minus default starts (ORC) | -0.22 [-0.65, +0.12] | -1.45 [-1.73, -1.21] | -1.77 [-2.40, -0.97] | 0.063 | 5 of 5 (0) |

## q = 8, seeds 0-3 (4)

| method | final regret, geometric mean [95% CI] | median | batches with two points within 0.05 | acquisition s per batch | NUTS s per batch | machine |
|---|---|---|---|---|---|---|
| default starts (ORC) | 8.50e-04 [3.73e-04, 1.92e-03] | 9.01e-04 | 0 of 12 | 97.3 | 44.4 | ORC, 1 core |
| local starts (ORC) | 8.30e-05 [5.61e-06, 1.23e-03] | 2.94e-04 | 2 of 12 | 60.1 | 43.7 | ORC, 1 core |
| sample_around_best, σ = 1e-3 | 3.52e-04 [4.42e-05, 1.65e-03] | 5.98e-04 | 4 of 12 | 55.3 | 30.2 | GitHub runner, 2 threads |
| sample_around_best, σ = 0.025 | 1.86e-04 [3.42e-05, 1.37e-03] | 1.53e-04 | 3 of 12 | 55.5 | 32.5 | GitHub runner, 2 threads |

Paired log10 regret, first minus second (negative: the first is better), 4 seeds:

| comparison | cost 1260 | cost 1750 | cost 2240 (budget) | p at the budget | seeds where the first is better (ties) |
|---|---|---|---|---|---|
| sample_around_best, σ = 1e-3 minus local starts (ORC) | -0.01 [-0.43, +0.40] | +0.24 [-0.27, +0.76] | +0.63 [-1.05, +2.31] | 0.625 | 2 of 4 (0) |
| sample_around_best, σ = 0.025 minus local starts (ORC) | +0.24 [-0.00, +0.47] | +0.05 [-0.66, +0.46] | +0.35 [-0.11, +0.78] | 0.374 | 1 of 4 (0) |
| sample_around_best, σ = 1e-3 minus default starts (ORC) | -0.28 [-0.56, -0.00] | +0.12 [-0.21, +0.70] | -0.38 [-0.93, +0.16] | 0.502 | 2 of 4 (0) |
| sample_around_best, σ = 0.025 minus default starts (ORC) | -0.03 [-0.15, +0.06] | -0.08 [-0.92, +0.76] | -0.66 [-1.72, +0.40] | 0.374 | 3 of 4 (0) |
| sample_around_best, σ = 0.025 minus sample_around_best, σ = 1e-3 | +0.25 [+0.00, +0.50] | -0.20 [-0.72, +0.33] | -0.28 [-1.52, +0.97] | 0.751 | 2 of 4 (0) |
| local starts (ORC) minus default starts (ORC) | -0.27 [-0.45, -0.13] | -0.13 [-0.90, +0.44] | -1.01 [-2.51, +0.49] | 0.499 | 2 of 4 (0) |

## Summary at the budget

| q | seeds | sample_around_best, σ = 1e-3 minus local starts | sample_around_best, σ = 0.025 minus local starts | sample_around_best, σ = 1e-3 minus default starts | sample_around_best, σ = 0.025 minus default starts | local minus default starts |
|---|---|---|---|---|---|---|
| 2 | 5 | +0.29 [-0.52, +0.94]; p 0.50, Holm 1.00 | -0.00 [-0.54, +0.45]; p 1.00, Holm 1.00 | -0.81 [-1.30, -0.28]; p 0.13, Holm 0.75 | -1.11 [-1.84, -0.37]; p 0.13, Holm 0.75 | -1.10 [-2.14, -0.24]; p 0.13 |
| 4 | 5 | +0.34 [-0.38, +1.18]; p 0.56, Holm 1.00 | -0.41 [-0.88, +0.06]; p 0.25, Holm 1.00 | -1.43 [-2.43, -0.43]; p 0.12, Holm 0.75 | -2.19 [-3.20, -0.92]; p 0.13, Holm 0.75 | -1.77 [-2.40, -0.97]; p 0.06 |
| 8 | 4 | +0.63 [-1.05, +2.31]; p 0.63, Holm 1.00 | +0.35 [-0.11, +0.78]; p 0.37, Holm 1.00 | -0.38 [-0.93, +0.16]; p 0.50, Holm 0.75 | -0.66 [-1.72, +0.40]; p 0.37, Holm 0.75 | -1.01 [-2.51, +0.49]; p 0.50 |
