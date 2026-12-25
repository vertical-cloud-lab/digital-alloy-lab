# The MAP baseline with BoTorch's current default prior

Written by `audit/map_prior_analysis.py` from reruns on the audit's runner (`map_prior_rerun.py`).
`old` is the repo's `fit_map_node` unchanged (Gamma(3, 6) lengthscale prior, as before BoTorch 0.12);
`dimscaled` is the same Matern-5/2 ARD kernel with BoTorch 0.17.2's default priors; `dimscaled_r16` is
`dimscaled` with 16 restarts from 512 raw samples in the acquisition search instead of 4 from 128, and `old_r16` is
`old` with that wider search (the published arm with only its search changed). ORC arms are the
committed runs. d = log10 regret (first) - log10 regret (second) at the end of the run, paired by seed;
mean [95% bootstrap interval], sign-flip p. Regrets floored at 1e-6 as in the published analysis.

## The LPBF network (item C, 48 seeds, 24 evaluations after 16)

**Score: `regret_best_observed`.** Geometric-mean final regret (seeds):

- runner old 1.00e-02 (19), runner dimscaled 4.99e-03 (48), runner dimscaled_r16 3.67e-03 (20), ORC MAP 9.80e-03 (48), ORC SAAS (a) 1.98e-03 (48), ORC median model (d) 3.13e-03 (48)

| first - second | on the seeds both have |
|---|---|
| runner old - ORC MAP | +0.02 [-0.15, +0.19], p 0.825, first better on 7 of 19 (1.0x) |
| runner dimscaled - runner old | -0.36 [-0.55, -0.17], p 0.003, first better on 14 of 19 (2.3x) |
| runner dimscaled - ORC MAP | -0.29 [-0.39, -0.20], p 0.000, first better on 38 of 48 (2.0x) |
| runner dimscaled - ORC SAAS (a) | +0.40 [+0.27, +0.53], p 0.000, first better on 8 of 48 (2.5x) |
| runner dimscaled - ORC median model (d) | +0.20 [+0.09, +0.31], p 0.001, first better on 15 of 48 (1.6x) |
| ORC MAP - ORC SAAS (a) | +0.69 [+0.57, +0.82], p 0.000, first better on 4 of 48 (5.0x) |
| runner dimscaled_r16 - runner dimscaled | -0.09 [-0.26, +0.08], p 0.328, first better on 13 of 20 (1.2x) |
| runner dimscaled_r16 - ORC SAAS (a) | +0.34 [+0.13, +0.56], p 0.007, first better on 4 of 20 (2.2x) |
| runner dimscaled_r16 - ORC MAP | -0.39 [-0.55, -0.23], p 0.000, first better on 17 of 20 (2.5x) |

**Score: `regret_recommended`.** Geometric-mean final regret (seeds):

- runner old 2.00e-02 (19), runner dimscaled 1.28e-02 (48), runner dimscaled_r16 1.02e-02 (20), ORC MAP 1.78e-02 (48), ORC SAAS (a) 4.66e-03 (48), ORC median model (d) 8.32e-03 (48)

| first - second | on the seeds both have |
|---|---|
| runner old - ORC MAP | -0.05 [-0.29, +0.19], p 0.696, first better on 11 of 19 (1.1x) |
| runner dimscaled - runner old | -0.29 [-0.57, +0.00], p 0.069, first better on 13 of 19 (1.9x) |
| runner dimscaled - ORC MAP | -0.14 [-0.30, +0.00], p 0.069, first better on 29 of 48 (1.4x) |
| runner dimscaled - ORC SAAS (a) | +0.44 [+0.25, +0.62], p 0.000, first better on 10 of 48 (2.7x) |
| runner dimscaled - ORC median model (d) | +0.19 [+0.01, +0.36], p 0.042, first better on 18 of 48 (1.5x) |
| ORC MAP - ORC SAAS (a) | +0.58 [+0.39, +0.77], p 0.000, first better on 9 of 48 (3.8x) |
| runner dimscaled_r16 - runner dimscaled | -0.11 [-0.33, +0.14], p 0.396, first better on 12 of 20 (1.3x) |
| runner dimscaled_r16 - ORC SAAS (a) | +0.36 [+0.10, +0.59], p 0.013, first better on 4 of 20 (2.3x) |
| runner dimscaled_r16 - ORC MAP | -0.32 [-0.52, -0.11], p 0.009, first better on 15 of 20 (2.1x) |

**Calibration, step by step.** The runner's `old` rerun has ORC's recorded regrets at every step on 0 of 19 seeds. First step at which they differ, by seed: 0: 1, 1: 1, 2: 2, 3: 1, 4: 1, 5: 1, 6: 1, 7: 1, 8: 1, 9: 1, 12: 1, 13: 1, 14: 1, 15: 1, 16: 2, 17: 1, 18: 1, 19: 1, 20: 1.

**Along the run** (`regret_best_observed`, the 48 seeds `dimscaled` has; d as above, with its factor):

| evaluations after the design | dimscaled - ORC MAP | dimscaled - ORC SAAS (a) | dimscaled - ORC (d) | ORC MAP - ORC SAAS (a) |
|---|---|---|---|---|
| 4 | -0.24 [-0.31, -0.16] (1.7x) | +0.29 [+0.17, +0.41] (1.9x) | +0.17 [+0.06, +0.27] (1.5x) | +0.53 [+0.41, +0.66] (3.4x) |
| 8 | -0.31 [-0.40, -0.22] (2.1x) | +0.34 [+0.22, +0.46] (2.2x) | +0.13 [+0.03, +0.23] (1.4x) | +0.66 [+0.53, +0.79] (4.5x) |
| 12 | -0.33 [-0.42, -0.23] (2.1x) | +0.32 [+0.20, +0.45] (2.1x) | +0.11 [-0.00, +0.22] (1.3x) | +0.65 [+0.52, +0.78] (4.5x) |
| 16 | -0.28 [-0.38, -0.18] (1.9x) | +0.35 [+0.22, +0.48] (2.2x) | +0.18 [+0.07, +0.29] (1.5x) | +0.63 [+0.50, +0.75] (4.3x) |
| 20 | -0.33 [-0.43, -0.23] (2.1x) | +0.35 [+0.21, +0.48] (2.2x) | +0.17 [+0.06, +0.29] (1.5x) | +0.68 [+0.54, +0.81] (4.7x) |
| 24 | -0.29 [-0.39, -0.20] (2.0x) | +0.40 [+0.27, +0.53] (2.5x) | +0.20 [+0.09, +0.31] (1.6x) | +0.69 [+0.57, +0.82] (5.0x) |

**The wider search along the run** (`regret_best_observed`; `dimscaled_r16` - `dimscaled`, both on the runner, 20 seeds):

| evaluations after the design | d |
|---|---|
| 4 | +0.01 [-0.09, +0.11] (1.0x) |
| 8 | -0.04 [-0.16, +0.07] (1.1x) |
| 12 | +0.05 [-0.07, +0.16] (1.1x) |
| 16 | -0.05 [-0.15, +0.06] (1.1x) |
| 20 | -0.06 [-0.22, +0.11] (1.1x) |
| 21 | -0.06 [-0.24, +0.12] (1.2x) |
| 22 | -0.06 [-0.24, +0.12] (1.2x) |
| 23 | -0.07 [-0.25, +0.11] (1.2x) |
| 24 | -0.09 [-0.26, +0.08] (1.2x) |

Median wall-clock per run on the runner (loaded, so only a rough guide): dimscaled_r16 855 s, dimscaled 348 s, old 351 s.

## The 20-input Manu (first session, 24 seeds, budget 2240)

**Score: `regret_best_observed`.** Geometric-mean final regret (seeds):

- runner old 4.09e-03 (24), runner dimscaled 2.87e-03 (24), runner dimscaled_r16 5.61e-04 (24), runner old_r16 5.22e-03 (24), ORC MAP 5.51e-03 (24), ORC SAAS (a) 6.89e-04 (24), ORC median model (d) 6.67e-04 (24)

| first - second | on the seeds both have |
|---|---|
| runner old - ORC MAP | -0.13 [-0.60, +0.34], p 0.602, first better on 12 of 24 (1.3x) |
| runner dimscaled - runner old | -0.15 [-0.74, +0.43], p 0.629, first better on 12 of 24 (1.4x) |
| runner dimscaled - ORC MAP | -0.28 [-0.77, +0.20], p 0.272, first better on 16 of 24 (1.9x) |
| runner dimscaled - ORC SAAS (a) | +0.62 [+0.01, +1.24], p 0.066, first better on 10 of 24 (4.2x) |
| runner dimscaled - ORC median model (d) | +0.63 [+0.08, +1.17], p 0.036, first better on 5 of 24 (4.3x) |
| ORC MAP - ORC SAAS (a) | +0.90 [+0.26, +1.57], p 0.013, first better on 8 of 24 (8.0x) |
| runner dimscaled_r16 - runner dimscaled | -0.71 [-1.19, -0.23], p 0.009, first better on 15 of 24 (5.1x) |
| runner dimscaled_r16 - ORC SAAS (a) | -0.09 [-0.75, +0.57], p 0.798, first better on 14 of 24 (1.2x) |
| runner dimscaled_r16 - ORC MAP | -0.99 [-1.51, -0.48], p 0.001, first better on 16 of 24 (9.8x) |
| runner old_r16 - runner old | +0.11 [-0.36, +0.54], p 0.661, first better on 11 of 24 (1.3x) |
| runner old_r16 - ORC MAP | -0.02 [-0.47, +0.42], p 0.920, first better on 14 of 24 (1.1x) |
| runner old_r16 - ORC SAAS (a) | +0.88 [+0.19, +1.56], p 0.023, first better on 8 of 24 (7.6x) |
| runner dimscaled_r16 - runner old_r16 | -0.97 [-1.46, -0.50], p 0.001, first better on 17 of 24 (9.3x) |

Runs that end stuck (final regret above 0.01): runner old 12 of 24, runner dimscaled 10 of 24, runner dimscaled_r16 7 of 24, runner old_r16 14 of 24, ORC MAP 10 of 24, ORC SAAS (a) 3 of 24, ORC median model (d) 4 of 24.

The wider search against the published one, split by where the runs end (24 seeds both have):

| seeds | n | geometric-mean final regret, published search | wider search | wider - published |
|---|---|---|---|---|
| end below 0.01 with both searches | 13 | 2.91e-04 | 5.15e-05 | -0.75 [-1.35, -0.20], p 0.034, first better on 9 of 13 (5.7x) |
| stuck with the published search, freed by the wider one | 4 | 3.10e-02 | 2.10e-04 | -2.17 [-2.63, -1.71], p 0.126, first better on 4 of 4 (147.1x) |
| stuck with both | 6 | 1.38e-01 | 1.09e-01 | -0.10 [-0.23, +0.00], p 0.500, first better on 2 of 6 (1.3x) |
| stuck with the wider search only | 1 | 1.47e-04 | 1.63e-02 | +2.04 |

On the 16 seeds where neither the wider-search MAP run nor ORC's SAAS (a) run ends stuck, wider-search MAP - SAAS (a): -0.49 [-1.17, +0.23], p 0.202, first better on 12 of 16 (3.1x).

On the 13 seeds where neither ORC's published MAP run nor ORC's SAAS (a) run ends stuck, that MAP run - SAAS (a): +0.09 [-0.58, +0.75], p 0.787, first better on 6 of 13 (1.2x).

On the 13 seeds where neither the default-prior MAP run with the published search nor ORC's SAAS (a) run ends stuck, that MAP run - SAAS (a): -0.24 [-0.83, +0.38], p 0.453, first better on 8 of 13 (1.7x).

**Calibration, step by step.** The runner's `old` rerun has ORC's recorded regrets at every step on 0 of 24 seeds. First step at which they differ, by seed: 0: 1, 1: 1, 2: 1, 3: 1, 4: 1, 5: 1, 6: 1, 7: 1, 8: 2, 9: 1, 10: 1, 11: 3, 12: 2, 13: 2, 14: 1, 15: 1, 16: 1, 17: 1, 18: 1, 19: 1, 20: 1, 21: 1, 22: 1, 23: 2.

**Along the run** (`regret_best_observed`, the 24 seeds `dimscaled` has; d as above, with its factor):

| evaluations after the design | dimscaled - ORC MAP | dimscaled - ORC SAAS (a) | dimscaled - ORC (d) | ORC MAP - ORC SAAS (a) |
|---|---|---|---|---|
| 4 | -0.24 [-0.50, -0.03] (1.7x) | +0.07 [-0.22, +0.32] (1.2x) | +0.13 [-0.17, +0.38] (1.3x) | +0.30 [+0.09, +0.55] (2.0x) |
| 8 | -0.54 [-0.94, -0.19] (3.5x) | -0.30 [-0.68, +0.07] (2.0x) | -0.30 [-0.66, +0.03] (2.0x) | +0.25 [-0.12, +0.66] (1.8x) |
| 12 | -0.45 [-0.93, +0.02] (2.8x) | -0.21 [-0.54, +0.13] (1.6x) | -0.12 [-0.54, +0.28] (1.3x) | +0.24 [-0.30, +0.77] (1.7x) |
| 16 | -0.40 [-0.87, +0.06] (2.5x) | -0.11 [-0.55, +0.34] (1.3x) | +0.04 [-0.50, +0.54] (1.1x) | +0.28 [-0.29, +0.87] (1.9x) |
| 20 | -0.19 [-0.66, +0.25] (1.5x) | +0.22 [-0.27, +0.71] (1.7x) | +0.53 [+0.00, +1.01] (3.4x) | +0.41 [-0.16, +0.98] (2.6x) |
| 24 | -0.28 [-0.77, +0.20] (1.9x) | +0.62 [+0.02, +1.24] (4.2x) | +0.63 [+0.07, +1.16] (4.3x) | +0.90 [+0.25, +1.56] (8.0x) |

**The wider search along the run** (`regret_best_observed`; `dimscaled_r16` - `dimscaled`, both on the runner, 24 seeds):

| evaluations after the design | d |
|---|---|
| 4 | +0.00 [-0.09, +0.10] (1.0x) |
| 8 | -0.02 [-0.13, +0.11] (1.0x) |
| 12 | -0.03 [-0.30, +0.31] (1.1x) |
| 16 | +0.00 [-0.25, +0.31] (1.0x) |
| 20 | -0.17 [-0.55, +0.20] (1.5x) |
| 21 | -0.50 [-0.89, -0.13] (3.2x) |
| 22 | -0.63 [-1.10, -0.19] (4.3x) |
| 23 | -0.70 [-1.18, -0.24] (5.0x) |
| 24 | -0.71 [-1.19, -0.23] (5.1x) |

**The wider search along the run** (`regret_best_observed`; `old_r16` - `old`, both on the runner, 24 seeds):

| evaluations after the design | d |
|---|---|
| 4 | -0.00 [-0.09, +0.09] (1.0x) |
| 8 | +0.08 [-0.05, +0.22] (1.2x) |
| 12 | +0.26 [+0.02, +0.54] (1.8x) |
| 16 | +0.11 [-0.21, +0.44] (1.3x) |
| 20 | +0.09 [-0.26, +0.43] (1.2x) |
| 21 | +0.11 [-0.30, +0.52] (1.3x) |
| 22 | +0.05 [-0.35, +0.46] (1.1x) |
| 23 | +0.15 [-0.27, +0.57] (1.4x) |
| 24 | +0.11 [-0.35, +0.55] (1.3x) |

Median wall-clock per run on the runner (loaded, so only a rough guide): dimscaled_r16 188 s, dimscaled 97 s, old_r16 233 s, old 136 s.

## pKGFN on the 20-input Manu (first session, 24 seeds, the recommendation at cost 2240)

Scored as published: `orc/pkgfn_rec.py`'s refined recommendation at the last state with cost <= 2240.

- runner old 4.57e-03 (4), runner dimscaled 4.21e-04 (24), ORC MAP 5.58e-03 (24), ORC SAAS (a) 3.54e-04 (24), ORC median model (d) 4.10e-04 (24)

The runner's `old` reruns equal ORC's committed MAP run on 4 of 4 seeds (the regret at 2240 agrees to nine digits), so this arm reproduces across machines and `dimscaled` is compared with ORC's arms directly.

| first - second | on the seeds both have |
|---|---|
| runner dimscaled - ORC MAP | -1.12 [-1.54, -0.72], p 0.000, first better on 23 of 24 (13.3x) |
| runner dimscaled - ORC SAAS (a) | +0.07 [-0.04, +0.19], p 0.246, first better on 6 of 24 (1.2x) |
| runner dimscaled - ORC median model (d) | +0.01 [-0.10, +0.15], p 0.873, first better on 9 of 24 (1.0x) |
| ORC MAP - ORC SAAS (a) | +1.20 [+0.82, +1.58], p 0.000, first better on 1 of 24 (15.8x) |

**By cost** (the 24 seeds `dimscaled` has; geometric-mean regret, and d with its factor):

| cost | dimscaled | ORC MAP | ORC SAAS (a) | dimscaled - ORC MAP | dimscaled - ORC SAAS (a) | dimscaled - ORC (d) | ORC MAP - ORC SAAS (a) |
|---|---|---|---|---|---|---|---|
| 840 | 8.97e-02 | 2.11e-01 | 3.84e-03 | -0.37 [-0.70, -0.08] (2.4x) | +1.37 [+0.97, +1.76] (23.4x) | +0.37 [+0.04, +0.74] (2.3x) | +1.74 [+1.38, +2.07] (55.1x) |
| 1120 | 5.84e-03 | 1.45e-01 | 6.53e-04 | -1.39 [-1.79, -0.98] (24.8x) | +0.95 [+0.60, +1.31] (8.9x) | +0.84 [+0.46, +1.25] (7.0x) | +2.35 [+2.18, +2.50] (221.7x) |
| 1400 | 8.52e-04 | 9.14e-02 | 4.88e-04 | -2.03 [-2.23, -1.82] (107.3x) | +0.24 [+0.04, +0.46] (1.7x) | +0.20 [-0.01, +0.43] (1.6x) | +2.27 [+2.12, +2.42] (187.2x) |
| 1680 | 5.28e-04 | 4.54e-02 | 4.19e-04 | -1.93 [-2.18, -1.69] (86.0x) | +0.10 [-0.00, +0.23] (1.3x) | +0.04 [-0.04, +0.11] (1.1x) | +2.04 [+1.81, +2.25] (108.4x) |
| 1960 | 4.77e-04 | 2.14e-02 | 3.89e-04 | -1.65 [-1.97, -1.33] (44.8x) | +0.09 [-0.01, +0.21] (1.2x) | +0.02 [-0.05, +0.11] (1.0x) | +1.74 [+1.45, +2.02] (54.9x) |
| 2240 | 4.21e-04 | 5.58e-03 | 3.54e-04 | -1.12 [-1.53, -0.73] (13.3x) | +0.07 [-0.05, +0.19] (1.2x) | +0.01 [-0.10, +0.15] (1.0x) | +1.20 [+0.82, +1.58] (15.8x) |

