# Third ORC session (2026-12-15): tables

Written by `orc/followup_analyze.py` from `orc/results_followup/`. Paired log10 regret differences with 95% percentile bootstrap intervals over seeds (2,000 resamples) and two-sided sign-flip p-values (10^6 sign vectors).

## A. The q = 8 lead on new seeds (the test fixed in advance)

EIFN, q = 8, local starts in both arms, seeds 48-95 with fresh initial NUTS fits (M = 8). d = log10 regret (MC pending points) - log10 regret (exact fantasy models) of the best observed point at cost 2240; positive favors fantasy models.

| seeds | mean d [95% interval] | p (sign flip) | median d | seeds where fantasy is better / pending is better (ties) |
|---|---|---|---|---|
| 48 | +0.16 [-0.09, +0.41] | 0.232 | +0.03 | 25 / 23 (0) |

Final regret (geometric mean over seeds, 95% interval): MC pending points 4.64e-04 [2.70e-04, 8.22e-04], exact fantasy models 3.22e-04 [1.81e-04, 5.81e-04]. Median compute after the initial fit: 352 s and 522 s.

**Verdict: not confirmed.** The interval does not exclude 0 on the positive side.

Descriptive, not part of the test: seeds 0-47 of the second session gave +0.33 [+0.08, +0.59] (p = 0.015); all 96 seeds together give +0.24 [+0.06, +0.42] (p = 0.010).

## B. Past q = 8: q = 12 and 24

EIFN, local starts in both arms, seeds 0-47 (the first session's initial fits), the same budget (24 evaluations after 8: two batches at q = 12, one at q = 24). d = log10 regret (MC pending points) - log10 regret (exact fantasy models) at cost 2240; positive favors fantasy models. q = 2, 4 and 8 are the second session's runs (seeds 0-47), for comparison.

| q | mean d [95% interval] | p (sign flip) | fantasy better / pending better (ties) | final regret, pending / fantasy (geometric mean) | compute, pending / fantasy (median s) |
|---|---|---|---|---|---|
| 2 (second session) | -0.23 [-0.59, +0.12] | 0.210 | 21 / 27 (0) | 1.82e-05 / 3.10e-05 | 498 / 659 (0.76) |
| 4 (second session) | +0.21 [-0.06, +0.51] | 0.139 | 28 / 20 (0) | 4.82e-05 / 2.96e-05 | 340 / 555 (0.61) |
| 8 (second session) | +0.33 [+0.08, +0.59] | 0.015 | 29 / 19 (0) | 4.90e-04 / 2.30e-04 | 295 / 549 (0.54) |
| 12 | +0.29 [+0.08, +0.49] | 0.009 | 27 / 21 (0) | 2.55e-03 / 1.30e-03 | 463 / 668 (0.69) |
| 24 | +0.39 [+0.23, +0.57] | < 0.001 | 37 / 10 (1) | 6.98e-02 / 2.84e-02 | 881 / 807 (1.09) |

**Against the criterion** (a lead whose interval excludes 0 at both q = 12 and 24): met.
Holm's adjustment over the two: p = 0.009 (q = 12) and p < 0.001 (q = 24).

Control: MC pending points with 256 MC samples per configuration (4 times the runs above), minus the other method (negative favors the 256-sample runs):

| q | against | seeds | mean d [95% interval] | p | 256 samples better / other better (ties) | compute, 256 samples (median s) |
|---|---|---|---|---|---|---|
| 12 | MC pending points, 64 samples | 48 | -0.38 [-0.58, -0.18] | < 0.001 | 33 / 15 (0) | 2193 |
| 12 | exact fantasy models | 48 | -0.09 [-0.28, +0.11] | 0.366 | 29 / 19 (0) | 2193 |
| 24 | MC pending points, 64 samples | 48 | -0.05 [-0.21, +0.11] | 0.594 | 29 / 19 (0) | 3790 |
| 24 | exact fantasy models | 48 | +0.34 [+0.17, +0.52] | < 0.001 | 11 / 37 (0) | 3790 |

## C. The lab's LPBF network (synthetic node functions, noisy nodes)

`lpbf_problem.py`: 10 single-output SAAS nodes, 13 inputs, Gaussian observation noise of 3% of each node's output range; objective: yield strength inside the process window. 16 initial evaluations and 24 more (cost 1051 each, so the budget is 42,040). Regret is measured on the noiseless network: the best evaluated point (`regret_best_observed`), and the posterior-mean recommendation (`regret_recommended`). 48 seeds.

### q = 1: how the node GPs carry their hyperparameters

| comparison | metric | seeds | mean d [95% interval] | p (sign flip) | first better / second better (ties) |
|---|---|---|---|---|---|
| (a) - (d) | best_observed | 48 | -0.20 [-0.32, -0.09] | 0.002 | 33 / 15 (0) |
| (a) - (d) | recommended | 48 | -0.25 [-0.46, -0.06] | 0.018 | 29 / 19 (0) |
| (a) - MAP | best_observed | 48 | -0.69 [-0.82, -0.56] | < 0.001 | 44 / 4 (0) |
| (a) - MAP | recommended | 48 | -0.58 [-0.79, -0.39] | < 0.001 | 39 / 9 (0) |
| (d) - MAP | best_observed | 48 | -0.50 [-0.61, -0.37] | < 0.001 | 42 / 6 (0) |
| (d) - MAP | recommended | 48 | -0.33 [-0.48, -0.18] | < 0.001 | 37 / 11 (0) |

Holm's adjustment over (a) - (d) and (a) - MAP, best_observed: p = 0.002 ((a) - (d)), p < 0.001 ((a) - MAP).
Holm's adjustment over (a) - (d) and (a) - MAP, recommended: p = 0.018 ((a) - (d)), p < 0.001 ((a) - MAP).

Final regret of the best evaluated point (geometric mean): (a) 1.98e-03, (d) 3.13e-03, MAP 9.80e-03; median compute after the initial fit 2375, 2014 and 156 s.

### q = 2, 4, 8: MC pending points against fantasy models (fitted noise), both with local starts

| q | metric | seeds | mean d [95% interval] | p (sign flip) | fantasy better / pending better (ties) | final regret, pending / fantasy | compute, pending / fantasy (median s) |
|---|---|---|---|---|---|---|---|
| 2 | best_observed | 48 | +0.05 [-0.07, +0.18] | 0.427 | 22 / 24 (2) | 2.32e-03 / 2.06e-03 | 2808 / 5693 |
| 2 | recommended | 48 | -0.03 [-0.17, +0.12] | 0.718 | 22 / 26 (0) | 6.63e-03 / 7.08e-03 | 2808 / 5693 |
| 4 | best_observed | 48 | -0.17 [-0.33, -0.03] | 0.028 | 18 / 28 (2) | 1.99e-03 / 2.94e-03 | 2519 / 6645 |
| 4 | recommended | 48 | -0.18 [-0.35, -0.04] | 0.030 | 19 / 29 (0) | 4.23e-03 / 6.45e-03 | 2519 / 6645 |
| 8 | best_observed | 48 | -0.00 [-0.13, +0.14] | 0.960 | 23 / 24 (1) | 2.89e-03 / 2.92e-03 | 2655 / 7308 |
| 8 | recommended | 48 | -0.01 [-0.19, +0.16] | 0.944 | 20 / 26 (2) | 5.92e-03 / 6.01e-03 | 2655 / 7308 |

Holm's adjustment over q = 2, 4 and 8, best_observed: p = 0.853 at q = 2, p = 0.084 at q = 4, p = 0.960 at q = 8.
Holm's adjustment over q = 2, 4 and 8, recommended: p = 1.000 at q = 2, p = 0.089 at q = 4, p = 1.000 at q = 8.

Control, plain yield strength (no window), (a) at q = 1, 12 seeds: median regret 7.4e-03 after the initial design, 1.1e-04 after one EI evaluation, 2.3e-05 at the end; the noise on yield strength is 5.1e-3.

## D. (a) against (d) with more NUTS draws

EIFN at q = 1 with BoTorch's default starts, as the M = 8 runs of the first session. M = 32: warmup 256, 256 samples, thinning 8; M = 64: warmup 256, 512 samples, thinning 8 (the M = 8 runs: warmup 128, 64 samples, thinning 8). New initial NUTS fits for every seed and M, shared by both arms. d = log10 regret (a) - log10 regret (d) at cost 2240; negative favors (a), the aligned draws, over (d), one GP per node from the median of the same draws.

| problem | M | seeds | mean d [95% interval] | p (sign flip) | (a) better / (d) better (ties) | final regret, (a) / (d) (geometric mean) | compute, (a) / (d) (median s) |
|---|---|---|---|---|---|---|---|
| Manu | 8 (first session) | 48 | -0.00 [-0.34, +0.31] | 0.984 | 21 / 27 (0) | 2.85e-05 / 2.88e-05 | 921 / 887 |
| Manu | 32 | 48 | -0.20 [-0.51, +0.09] | 0.206 | 28 / 20 (0) | 3.08e-05 / 4.82e-05 | 1645 / 1510 |
| Manu | 64 | 48 | -0.22 [-0.46, +0.03] | 0.075 | 31 / 17 (0) | 3.53e-05 / 5.91e-05 | 2308 / 2068 |
| 20-input Manu | 8 (first session) | 24 | +0.01 [-0.46, +0.47] | 0.955 | 10 / 14 (0) | 6.89e-04 / 6.67e-04 | 1035 / 995 |
| 20-input Manu | 32 | 48 | -0.16 [-0.57, +0.23] | 0.437 | 28 / 20 (0) | 5.95e-04 / 8.63e-04 | 2394 / 2231 |
| 20-input Manu | 64 | 48 | +0.02 [-0.37, +0.43] | 0.908 | 25 / 23 (0) | 5.25e-04 / 4.96e-04 | 3250 / 2826 |

Holm's adjustment over the M > 8 cells: p = 0.619 (Manu, M = 32), p = 0.298 (Manu, M = 64), p = 0.874 (20-input Manu, M = 32), p = 0.908 (20-input Manu, M = 64).
**Against the criterion** ((a) ahead with an interval excluding 0 would retire (d) as the fallback): not met at any M > 8.

## E. `sample_around_best` (sigma 0.025) against local starts, 48 seeds

EIFN with MC pending points: BoTorch's sequential greedy with `sample_around_best` at every step (sigma 0.025, through `NetworkQLogEI`'s `X_baseline`), against the first session's runs with local starts (`greedy_batch_local_starts`) and with BoTorch's default starts, on the same initial fits (seeds 0-47). d = log10 regret (sample_around_best) - log10 regret (other) at cost 2240; negative favors `sample_around_best`.

| q | vs. local starts: mean d [95% interval] | p | sab better / local better (ties) | vs. default starts: mean d [95% interval] | p | final regret: sab / local / default (geometric mean) | compute, sab / local (median s) |
|---|---|---|---|---|---|---|---|
| 2 | -0.31 [-0.62, -0.06] | 0.024 | 30 / 18 (0) | -1.09 [-1.44, -0.75] | < 0.001 | 8.82e-06 / 1.82e-05 / 1.08e-04 | 590 / 498 |
| 4 | -0.27 [-0.54, +0.01] | 0.064 | 28 / 20 (0) | -1.21 [-1.47, -0.95] | < 0.001 | 2.61e-05 / 4.82e-05 / 4.24e-04 | 449 / 340 |
| 8 | +0.01 [-0.23, +0.26] | 0.919 | 21 / 27 (0) | -0.65 [-0.96, -0.33] | < 0.001 | 5.06e-04 / 4.90e-04 / 2.25e-03 | 457 / 295 |

**Against the criterion** (intervals spanning 0 at every q would let it replace the helper): not met; intervals excluding 0 against `sample_around_best`: none.
Holm's adjustment over the three (against local starts): p = 0.073 at q = 2, p = 0.128 at q = 4, p = 0.919 at q = 8.

Extensions (MC pending points with `sample_around_best`, sigma 0.025, minus the other method; negative favors `sample_around_best`):

| q | against | seeds | mean d [95% interval] | p | sab better / other better (ties) |
|---|---|---|---|---|---|
| 1 | BoTorch's default starts (first session) | 48 | -0.33 [-0.59, -0.07] | 0.017 | 27 / 21 (0) |
| 12 | local starts (B) | 48 | -0.09 [-0.32, +0.12] | 0.428 | 24 / 24 (0) |
| 12 | exact fantasy models, local starts (B) | 48 | +0.20 [-0.04, +0.44] | 0.118 | 19 / 29 (0) |
| 24 | local starts (B) | 48 | -0.09 [-0.24, +0.06] | 0.254 | 27 / 21 (0) |
| 24 | exact fantasy models, local starts (B) | 48 | +0.30 [+0.15, +0.47] | < 0.001 | 16 / 32 (0) |

Control (local starts rerun at this session's commit, seeds 0-7, against the first session's runs): q = 2: 8 of 8 reruns have the same regret history exactly, 8 the same points to 1e-6; q = 4: 8 of 8 reruns have the same regret history exactly, 8 the same points to 1e-6; q = 8: 8 of 8 reruns have the same regret history exactly, 8 the same points to 1e-6.
