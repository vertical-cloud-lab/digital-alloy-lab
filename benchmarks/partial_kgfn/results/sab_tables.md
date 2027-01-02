# BoTorch's sample_around_best in place of the local starts (hosted check)

Written by `mcmc_sab.py`. EIFN with MC pending points on Manu, q = 2, 4 and 8, the budget of 24 evaluations after 8 initial ones (cost 2240), and q = 1 where it ran. `sample_around_best` arms: BoTorch's sequential greedy with the option at every step, on a GitHub runner; the other arms are the first ORC session's runs of the same seeds, from the same initial fits. Compute times are not comparable across machines.

## q = 1, seeds 0-9 (10)

At q = 1 every point is a batch's first, so ORC's local starts start every point locally (`--local-first`), while `sample_around_best` keeps its 128 Sobol points beside the perturbations.

| method | final regret, geometric mean [95% CI] | median | batches with two points within 0.05 | acquisition s per batch | NUTS s per batch | machine |
|---|---|---|---|---|---|---|
| default starts (ORC) | 3.31e-05 [1.24e-05, 1.05e-04] | 1.89e-05 | n/a | 2.4 | 60.7 | ORC, 1 core |
| local starts (ORC) | 2.49e-05 [8.09e-06, 8.11e-05] | 2.53e-05 | n/a | 1.3 | 35.5 | ORC, 1 core |
| sample_around_best, σ = 0.025 | 8.35e-06 [5.35e-06, 1.46e-05] | 7.43e-06 | n/a | 1.2 | 28.8 | GitHub runner, 2 threads |

Paired log10 regret, first minus second (negative: the first is better), 10 seeds:

| comparison | cost 1260 | cost 1750 | cost 2240 (budget) | p at the budget | seeds where the first is better (ties) |
|---|---|---|---|---|---|
| sample_around_best, σ = 0.025 minus local starts (ORC) | +0.16 [-0.50, +0.82] | -0.41 [-0.79, +0.01] | -0.47 [-1.01, +0.01] | 0.128 | 8 of 10 (0) |
| sample_around_best, σ = 0.025 minus default starts (ORC) | -0.69 [-1.32, -0.07] | -1.13 [-1.69, -0.60] | -0.60 [-1.19, -0.09] | 0.063 | 7 of 10 (0) |
| local starts (ORC) minus default starts (ORC) | -0.86 [-1.79, -0.02] | -0.72 [-1.34, -0.09] | -0.12 [-0.54, +0.27] | 0.562 | 6 of 10 (0) |

## q = 2, seeds 0-11 (12)

| method | final regret, geometric mean [95% CI] | median | batches with two points within 0.05 | acquisition s per batch | NUTS s per batch | machine |
|---|---|---|---|---|---|---|
| default starts (ORC) | 7.28e-05 [1.57e-05, 3.24e-04] | 4.43e-05 | 0 of 144 | 9.1 | 48.7 | ORC, 1 core |
| local starts (ORC) | 1.51e-05 [7.19e-06, 3.57e-05] | 1.19e-05 | 4 of 144 | 4.6 | 40.3 | ORC, 1 core |
| sample_around_best, σ = 1e-3 | 2.07e-05 [6.47e-06, 6.58e-05] | 1.45e-05 | 10 of 144 | 3.9 | 28.7 | GitHub runner, 2 threads |
| sample_around_best, σ = 0.025 | 6.49e-06 [3.79e-06, 1.11e-05] | 7.79e-06 | 5 of 144 | 4.1 | 29.5 | GitHub runner, 2 threads |

Paired log10 regret, first minus second (negative: the first is better), 12 seeds:

| comparison | cost 1260 | cost 1750 | cost 2240 (budget) | p at the budget | seeds where the first is better (ties) |
|---|---|---|---|---|---|
| sample_around_best, σ = 1e-3 minus local starts (ORC) | +0.05 [-0.29, +0.35] | +0.12 [-0.25, +0.50] | +0.14 [-0.26, +0.53] | 0.532 | 4 of 12 (0) |
| sample_around_best, σ = 0.025 minus local starts (ORC) | -0.31 [-0.66, +0.08] | -0.23 [-0.61, +0.20] | -0.37 [-0.80, +0.00] | 0.100 | 8 of 12 (0) |
| sample_around_best, σ = 1e-3 minus default starts (ORC) | -0.35 [-0.65, -0.06] | -0.97 [-1.33, -0.62] | -0.55 [-0.94, -0.12] | 0.038 | 8 of 12 (0) |
| sample_around_best, σ = 0.025 minus default starts (ORC) | -0.71 [-1.16, -0.24] | -1.33 [-1.67, -0.99] | -1.05 [-1.59, -0.49] | 0.004 | 9 of 12 (0) |
| sample_around_best, σ = 0.025 minus sample_around_best, σ = 1e-3 | -0.36 [-0.67, -0.05] | -0.36 [-0.81, +0.13] | -0.50 [-0.98, -0.06] | 0.057 | 8 of 12 (0) |
| local starts (ORC) minus default starts (ORC) | -0.40 [-0.80, -0.01] | -1.10 [-1.51, -0.71] | -0.68 [-1.29, -0.14] | 0.043 | 9 of 12 (0) |

## q = 4, seeds 0-11 (12)

| method | final regret, geometric mean [95% CI] | median | batches with two points within 0.05 | acquisition s per batch | NUTS s per batch | machine |
|---|---|---|---|---|---|---|
| default starts (ORC) | 4.18e-04 [1.18e-04, 1.44e-03] | 5.32e-04 | 0 of 72 | 34.3 | 49.1 | ORC, 1 core |
| local starts (ORC) | 3.47e-05 [1.56e-05, 8.79e-05] | 1.60e-05 | 11 of 72 | 17.4 | 41.1 | ORC, 1 core |
| sample_around_best, σ = 1e-3 | 4.39e-05 [1.40e-05, 1.29e-04] | 3.65e-05 | 11 of 72 | 17.2 | 29.9 | GitHub runner, 2 threads |
| sample_around_best, σ = 0.025 | 1.19e-05 [6.81e-06, 2.01e-05] | 1.52e-05 | 11 of 72 | 16.4 | 30.0 | GitHub runner, 2 threads |

Paired log10 regret, first minus second (negative: the first is better), 12 seeds:

| comparison | cost 1260 | cost 1750 | cost 2240 (budget) | p at the budget | seeds where the first is better (ties) |
|---|---|---|---|---|---|
| sample_around_best, σ = 1e-3 minus local starts (ORC) | -0.02 [-0.37, +0.28] | +0.04 [-0.26, +0.33] | +0.10 [-0.31, +0.54] | 0.674 | 4 of 12 (0) |
| sample_around_best, σ = 0.025 minus local starts (ORC) | -0.14 [-0.48, +0.18] | -0.14 [-0.54, +0.30] | -0.46 [-0.85, -0.10] | 0.038 | 8 of 12 (0) |
| sample_around_best, σ = 1e-3 minus default starts (ORC) | -0.35 [-0.78, +0.07] | -0.76 [-1.26, -0.18] | -0.98 [-1.54, -0.48] | 0.003 | 10 of 12 (0) |
| sample_around_best, σ = 0.025 minus default starts (ORC) | -0.47 [-0.94, -0.00] | -0.94 [-1.33, -0.48] | -1.55 [-2.22, -0.89] | 0.002 | 10 of 12 (0) |
| sample_around_best, σ = 0.025 minus sample_around_best, σ = 1e-3 | -0.12 [-0.38, +0.13] | -0.18 [-0.50, +0.16] | -0.57 [-0.98, -0.06] | 0.048 | 9 of 12 (0) |
| local starts (ORC) minus default starts (ORC) | -0.33 [-0.66, -0.02] | -0.80 [-1.33, -0.15] | -1.08 [-1.65, -0.52] | 0.004 | 11 of 12 (0) |

## q = 8, seeds 0-11 (12)

| method | final regret, geometric mean [95% CI] | median | batches with two points within 0.05 | acquisition s per batch | NUTS s per batch | machine |
|---|---|---|---|---|---|---|
| default starts (ORC) | 2.99e-03 [1.05e-03, 8.22e-03] | 2.54e-03 | 0 of 36 | 113.5 | 44.9 | ORC, 1 core |
| local starts (ORC) | 2.37e-04 [7.11e-05, 7.06e-04] | 4.66e-04 | 11 of 36 | 60.1 | 40.9 | ORC, 1 core |
| sample_around_best, σ = 1e-3 | 3.57e-04 [1.08e-04, 1.24e-03] | 5.42e-04 | 7 of 36 | 52.6 | 31.9 | GitHub runner, 2 threads |
| sample_around_best, σ = 0.025 | 4.48e-04 [1.57e-04, 1.18e-03] | 6.06e-04 | 7 of 36 | 56.6 | 31.7 | GitHub runner, 2 threads |

Paired log10 regret, first minus second (negative: the first is better), 12 seeds:

| comparison | cost 1260 | cost 1750 | cost 2240 (budget) | p at the budget | seeds where the first is better (ties) |
|---|---|---|---|---|---|
| sample_around_best, σ = 1e-3 minus local starts (ORC) | -0.17 [-0.48, +0.10] | +0.10 [-0.24, +0.41] | +0.18 [-0.51, +0.90] | 0.646 | 5 of 12 (0) |
| sample_around_best, σ = 0.025 minus local starts (ORC) | -0.03 [-0.30, +0.17] | +0.14 [-0.20, +0.49] | +0.28 [-0.11, +0.69] | 0.226 | 5 of 12 (0) |
| sample_around_best, σ = 1e-3 minus default starts (ORC) | -0.28 [-0.51, -0.08] | -0.32 [-0.73, +0.07] | -0.92 [-1.50, -0.39] | 0.016 | 8 of 12 (0) |
| sample_around_best, σ = 0.025 minus default starts (ORC) | -0.14 [-0.38, +0.02] | -0.28 [-0.78, +0.17] | -0.82 [-1.34, -0.32] | 0.010 | 11 of 12 (0) |
| sample_around_best, σ = 0.025 minus sample_around_best, σ = 1e-3 | +0.14 [-0.17, +0.44] | +0.04 [-0.31, +0.39] | +0.10 [-0.56, +0.76] | 0.777 | 5 of 12 (0) |
| local starts (ORC) minus default starts (ORC) | -0.11 [-0.24, +0.01] | -0.42 [-0.88, +0.01] | -1.10 [-1.72, -0.47] | 0.011 | 9 of 12 (0) |

## Summary at the budget

| q | seeds | sample_around_best, σ = 1e-3 minus local starts | sample_around_best, σ = 0.025 minus local starts | sample_around_best, σ = 1e-3 minus default starts | sample_around_best, σ = 0.025 minus default starts | local minus default starts |
|---|---|---|---|---|---|---|
| 1 | 10 |  | -0.47 [-1.01, +0.01]; p 0.13 |  | -0.60 [-1.19, -0.09]; p 0.06 | -0.12 [-0.54, +0.27]; p 0.56 |
| 2 | 12 | +0.14 [-0.26, +0.53]; p 0.53, Holm 1.00 | -0.37 [-0.80, +0.00]; p 0.10, Holm 0.50 | -0.55 [-0.94, -0.12]; p 0.04, Holm 0.04 | -1.05 [-1.59, -0.49]; p 0.00, Holm 0.02 | -0.68 [-1.29, -0.14]; p 0.04 |
| 4 | 12 | +0.10 [-0.31, +0.54]; p 0.67, Holm 1.00 | -0.46 [-0.85, -0.10]; p 0.04, Holm 0.23 | -0.98 [-1.54, -0.48]; p 0.00, Holm 0.01 | -1.55 [-2.22, -0.89]; p 0.00, Holm 0.01 | -1.08 [-1.65, -0.52]; p 0.00 |
| 8 | 12 | +0.18 [-0.51, +0.90]; p 0.65, Holm 1.00 | +0.28 [-0.11, +0.69]; p 0.23, Holm 0.90 | -0.92 [-1.50, -0.39]; p 0.02, Holm 0.03 | -0.82 [-1.34, -0.32]; p 0.01, Holm 0.03 | -1.10 [-1.72, -0.47]; p 0.01 |

## Same state, four batches (GitHub runner)

At one late state per seed (after 16 evaluations of the seed's first MC-pending run, the state of `orc/batch_check.py`), the next batch built four ways with the run's settings and seed, all scored by their qEI on the SAAS network with the same 4096 QMC samples. Ratios are to the local starts' batch: geometric means over seeds with 95% bootstrap intervals.

| q | seeds | method | qEI / local starts' | at least as good as local starts | best point's regret, geometric mean | closest pair in the batch, median | s per batch |
|---|---|---|---|---|---|---|---|
| 2 | 18 | default starts | 0.43 [0.24, 0.70] | 2 of 18 | 6.23e-03 | 1.55 | 4.9 |
| 2 | 18 | local starts | 1 |  | 8.09e-04 | 0.58 | 3.0 |
| 2 | 18 | sample_around_best, σ = 1e-3 | 0.94 [0.85, 1.03] | 5 of 18 | 4.37e-04 | 0.08 | 4.4 |
| 2 | 18 | sample_around_best, σ = 0.025 | 1.06 [1.00, 1.14] | 8 of 18 | 4.98e-04 | 0.15 | 4.7 |
| 4 | 18 | default starts | 0.31 [0.19, 0.49] | 2 of 18 | 2.08e-02 | 0.54 | 14.0 |
| 4 | 18 | local starts | 1 |  | 6.04e-04 | 0.09 | 10.5 |
| 4 | 18 | sample_around_best, σ = 1e-3 | 0.93 [0.86, 1.00] | 5 of 18 | 6.41e-04 | 0.05 | 15.5 |
| 4 | 18 | sample_around_best, σ = 0.025 | 0.88 [0.83, 0.93] | 3 of 18 | 6.52e-04 | 0.09 | 17.1 |
| 8 | 18 | default starts | 0.28 [0.15, 0.49] | 0 of 18 | 2.81e-02 | 0.20 | 52.6 |
| 8 | 18 | local starts | 1 |  | 1.49e-03 | 0.04 | 36.6 |
| 8 | 18 | sample_around_best, σ = 1e-3 | 0.96 [0.94, 0.99] | 6 of 18 | 1.28e-03 | 0.07 | 64.4 |
| 8 | 18 | sample_around_best, σ = 0.025 | 0.96 [0.92, 1.02] | 5 of 18 | 1.55e-03 | 0.05 | 66.9 |

The rebuilt states are this machine's, not ORC's: the NUTS refit at the late state drifts across machines, as the runs do, so the first run's own batch there has a qEI within a relative 0.15 (median; at most 3.40) of what `orc/batch_check.py` recorded on ORC. All four methods share each rebuilt state, so the comparison is within one machine.
Without a refit the machines agree: at the first state (the committed initial fit) the run's first batch scores within a relative 3e-04 of ORC's record (54 states).
