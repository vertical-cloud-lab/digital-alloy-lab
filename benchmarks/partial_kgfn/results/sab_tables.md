# BoTorch's sample_around_best in place of the local starts (hosted check)

Written by `mcmc_sab.py`. EIFN with MC pending points on Manu, q = 2, 4 and 8, the budget of 24 evaluations after 8 initial ones (cost 2240). `sample_around_best` arms: BoTorch's sequential greedy with the option at every step, on a GitHub runner; the other arms are the first ORC session's runs of the same seeds, from the same initial fits. Compute times are not comparable across machines.

## q = 2, seeds 0-0 (1)

| method | final regret, geometric mean [95% CI] | median | batches with two points within 0.05 | acquisition s per batch | NUTS s per batch | machine |
|---|---|---|---|---|---|---|
| default starts (ORC) | 1.16e-05 [1.16e-05, 1.16e-05] | 1.16e-05 | 0 of 12 | 7.6 | 46.9 | ORC, 1 core |
| local starts (ORC) | 1.25e-05 [1.25e-05, 1.25e-05] | 1.25e-05 | 2 of 12 | 4.9 | 43.1 | ORC, 1 core |
| sample_around_best, σ = 1e-3 | 1.00e-06 [1.00e-06, 1.00e-06] | 1.00e-06 | 2 of 12 | 4.4 | 27.5 | GitHub runner, 2 threads |
| sample_around_best, σ = 0.025 | 1.21e-06 [1.21e-06, 1.21e-06] | 1.21e-06 | 1 of 12 | 4.3 | 27.7 | GitHub runner, 2 threads |

Paired log10 regret, first minus second (negative: the first is better), 1 seeds:

| comparison | cost 1260 | cost 1750 | cost 2240 (budget) | p at the budget | seeds where the first is better (ties) |
|---|---|---|---|---|---|
| sample_around_best, σ = 1e-3 minus local starts (ORC) | -1.08 [-1.08, -1.08] | -0.55 [-0.55, -0.55] | -1.10 [-1.10, -1.10] | 1.000 | 1 of 1 (0) |
| sample_around_best, σ = 0.025 minus local starts (ORC) | -0.53 [-0.53, -0.53] | -0.57 [-0.57, -0.57] | -1.02 [-1.02, -1.02] | 1.000 | 1 of 1 (0) |
| sample_around_best, σ = 1e-3 minus default starts (ORC) | -0.14 [-0.14, -0.14] | -1.40 [-1.40, -1.40] | -1.06 [-1.06, -1.06] | 1.000 | 1 of 1 (0) |
| sample_around_best, σ = 0.025 minus default starts (ORC) | +0.40 [+0.40, +0.40] | -1.41 [-1.41, -1.41] | -0.98 [-0.98, -0.98] | 1.000 | 1 of 1 (0) |
| sample_around_best, σ = 0.025 minus sample_around_best, σ = 1e-3 | +0.54 [+0.54, +0.54] | -0.01 [-0.01, -0.01] | +0.08 [+0.08, +0.08] | 1.000 | 0 of 1 (0) |
| local starts (ORC) minus default starts (ORC) | +0.94 [+0.94, +0.94] | -0.85 [-0.85, -0.85] | +0.04 [+0.04, +0.04] | 1.000 | 0 of 1 (0) |

## q = 4, seeds 0-0 (1)

| method | final regret, geometric mean [95% CI] | median | batches with two points within 0.05 | acquisition s per batch | NUTS s per batch | machine |
|---|---|---|---|---|---|---|
| default starts (ORC) | 1.50e-03 [1.50e-03, 1.50e-03] | 1.50e-03 | 0 of 6 | 23.6 | 47.2 | ORC, 1 core |
| local starts (ORC) | 1.57e-05 [1.57e-05, 1.57e-05] | 1.57e-05 | 1 of 6 | 19.6 | 44.7 | ORC, 1 core |
| sample_around_best, σ = 1e-3 | 2.16e-06 [2.16e-06, 2.16e-06] | 2.16e-06 | 1 of 6 | 15.1 | 30.6 | GitHub runner, 2 threads |
| sample_around_best, σ = 0.025 | 1.81e-06 [1.81e-06, 1.81e-06] | 1.81e-06 | 0 of 6 | 13.4 | 30.2 | GitHub runner, 2 threads |

Paired log10 regret, first minus second (negative: the first is better), 1 seeds:

| comparison | cost 1260 | cost 1750 | cost 2240 (budget) | p at the budget | seeds where the first is better (ties) |
|---|---|---|---|---|---|
| sample_around_best, σ = 1e-3 minus local starts (ORC) | -0.64 [-0.64, -0.64] | -0.34 [-0.34, -0.34] | -0.86 [-0.86, -0.86] | 1.000 | 1 of 1 (0) |
| sample_around_best, σ = 0.025 minus local starts (ORC) | -0.26 [-0.26, -0.26] | +0.34 [+0.34, +0.34] | -0.94 [-0.94, -0.94] | 1.000 | 1 of 1 (0) |
| sample_around_best, σ = 1e-3 minus default starts (ORC) | -0.51 [-0.51, -0.51] | -1.89 [-1.89, -1.89] | -2.84 [-2.84, -2.84] | 1.000 | 1 of 1 (0) |
| sample_around_best, σ = 0.025 minus default starts (ORC) | -0.13 [-0.13, -0.13] | -1.21 [-1.21, -1.21] | -2.92 [-2.92, -2.92] | 1.000 | 1 of 1 (0) |
| sample_around_best, σ = 0.025 minus sample_around_best, σ = 1e-3 | +0.38 [+0.38, +0.38] | +0.68 [+0.68, +0.68] | -0.08 [-0.08, -0.08] | 1.000 | 1 of 1 (0) |
| local starts (ORC) minus default starts (ORC) | +0.13 [+0.13, +0.13] | -1.55 [-1.55, -1.55] | -1.98 [-1.98, -1.98] | 1.000 | 1 of 1 (0) |

## q = 8, seeds 0-0 (1)

| method | final regret, geometric mean [95% CI] | median | batches with two points within 0.05 | acquisition s per batch | NUTS s per batch | machine |
|---|---|---|---|---|---|---|
| default starts (ORC) | 2.55e-04 [2.55e-04, 2.55e-04] | 2.55e-04 | 0 of 3 | 62.1 | 46.8 | ORC, 1 core |
| local starts (ORC) | 5.81e-04 [5.81e-04, 5.81e-04] | 5.81e-04 | 0 of 3 | 59.5 | 43.2 | ORC, 1 core |
| sample_around_best, σ = 1e-3 | 1.80e-05 [1.80e-05, 1.80e-05] | 1.80e-05 | 1 of 3 | 63.9 | 29.9 | GitHub runner, 2 threads |
| sample_around_best, σ = 0.025 | 2.52e-04 [2.52e-04, 2.52e-04] | 2.52e-04 | 1 of 3 | 57.3 | 29.7 | GitHub runner, 2 threads |

Paired log10 regret, first minus second (negative: the first is better), 1 seeds:

| comparison | cost 1260 | cost 1750 | cost 2240 (budget) | p at the budget | seeds where the first is better (ties) |
|---|---|---|---|---|---|
| sample_around_best, σ = 1e-3 minus local starts (ORC) | -0.52 [-0.52, -0.52] | -0.29 [-0.29, -0.29] | -1.51 [-1.51, -1.51] | 1.000 | 1 of 1 (0) |
| sample_around_best, σ = 0.025 minus local starts (ORC) | -0.09 [-0.09, -0.09] | -0.99 [-0.99, -0.99] | -0.36 [-0.36, -0.36] | 1.000 | 1 of 1 (0) |
| sample_around_best, σ = 1e-3 minus default starts (ORC) | -0.63 [-0.63, -0.63] | -0.23 [-0.23, -0.23] | -1.15 [-1.15, -1.15] | 1.000 | 1 of 1 (0) |
| sample_around_best, σ = 0.025 minus default starts (ORC) | -0.20 [-0.20, -0.20] | -0.93 [-0.93, -0.93] | -0.00 [-0.00, -0.00] | 1.000 | 1 of 1 (0) |
| sample_around_best, σ = 0.025 minus sample_around_best, σ = 1e-3 | +0.43 [+0.43, +0.43] | -0.70 [-0.70, -0.70] | +1.15 [+1.15, +1.15] | 1.000 | 0 of 1 (0) |
| local starts (ORC) minus default starts (ORC) | -0.11 [-0.11, -0.11] | +0.06 [+0.06, +0.06] | +0.36 [+0.36, +0.36] | 1.000 | 0 of 1 (0) |

## Summary at the budget

| q | seeds | sample_around_best, σ = 1e-3 minus local starts | sample_around_best, σ = 0.025 minus local starts | sample_around_best, σ = 1e-3 minus default starts | sample_around_best, σ = 0.025 minus default starts | local minus default starts |
|---|---|---|---|---|---|---|
| 2 | 1 | -1.10 [-1.10, -1.10]; p 1.00, Holm 1.00 | -1.02 [-1.02, -1.02]; p 1.00, Holm 1.00 | -1.06 [-1.06, -1.06]; p 1.00, Holm 1.00 | -0.98 [-0.98, -0.98]; p 1.00, Holm 1.00 | +0.04 [+0.04, +0.04]; p 1.00 |
| 4 | 1 | -0.86 [-0.86, -0.86]; p 1.00, Holm 1.00 | -0.94 [-0.94, -0.94]; p 1.00, Holm 1.00 | -2.84 [-2.84, -2.84]; p 1.00, Holm 1.00 | -2.92 [-2.92, -2.92]; p 1.00, Holm 1.00 | -1.98 [-1.98, -1.98]; p 1.00 |
| 8 | 1 | -1.51 [-1.51, -1.51]; p 1.00, Holm 1.00 | -0.36 [-0.36, -0.36]; p 1.00, Holm 1.00 | -1.15 [-1.15, -1.15]; p 1.00, Holm 1.00 | -0.00 [-0.00, -0.00]; p 1.00, Holm 1.00 | +0.36 [+0.36, +0.36]; p 1.00 |
