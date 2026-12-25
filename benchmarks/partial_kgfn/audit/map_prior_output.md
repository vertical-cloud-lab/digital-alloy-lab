# The MAP baseline with BoTorch's current default prior

Written by `audit/map_prior_analysis.py` from reruns on the audit's runner (`map_prior_rerun.py`).
`old` is the repo's `fit_map_node` unchanged (Gamma(3, 6) lengthscale prior, as before BoTorch 0.12);
`dimscaled` is the same Matern-5/2 ARD kernel with BoTorch 0.17.2's default priors; `dimscaled_r16` is
`dimscaled` with 16 restarts from 512 raw samples in the acquisition search instead of 4 from 128. ORC arms are the
committed runs. d = log10 regret (first) - log10 regret (second) at the end of the run, paired by seed;
mean [95% bootstrap interval], sign-flip p. Regrets floored at 1e-6 as in the published analysis.

## The LPBF network (item C, 48 seeds, 24 evaluations after 16)

**Score: `regret_best_observed`.** Geometric-mean final regret (seeds):

- runner old 2.60e-02 (4), runner dimscaled 4.99e-03 (48), ORC MAP 9.80e-03 (48), ORC SAAS (a) 1.98e-03 (48), ORC median model (d) 3.13e-03 (48)

| first - second | on the seeds both have |
|---|---|
| runner old - ORC MAP | +0.38 [-0.05, +0.80], p 0.501, first better on 1 of 4 (2.4x) |
| runner dimscaled - runner old | -0.75 [-1.03, -0.43], p 0.125, first better on 4 of 4 (5.6x) |
| runner dimscaled - ORC MAP | -0.29 [-0.39, -0.20], p 0.000, first better on 38 of 48 (2.0x) |
| runner dimscaled - ORC SAAS (a) | +0.40 [+0.27, +0.53], p 0.000, first better on 8 of 48 (2.5x) |
| runner dimscaled - ORC median model (d) | +0.20 [+0.09, +0.32], p 0.001, first better on 15 of 48 (1.6x) |
| ORC MAP - ORC SAAS (a) | +0.69 [+0.56, +0.82], p 0.000, first better on 4 of 48 (5.0x) |

**Score: `regret_recommended`.** Geometric-mean final regret (seeds):

- runner old 4.91e-02 (4), runner dimscaled 1.28e-02 (48), ORC MAP 1.78e-02 (48), ORC SAAS (a) 4.66e-03 (48), ORC median model (d) 8.32e-03 (48)

| first - second | on the seeds both have |
|---|---|
| runner old - ORC MAP | +0.29 [-0.11, +0.70], p 0.500, first better on 2 of 4 (2.0x) |
| runner dimscaled - runner old | -0.89 [-1.29, -0.48], p 0.125, first better on 4 of 4 (7.7x) |
| runner dimscaled - ORC MAP | -0.14 [-0.29, +0.01], p 0.070, first better on 29 of 48 (1.4x) |
| runner dimscaled - ORC SAAS (a) | +0.44 [+0.25, +0.63], p 0.000, first better on 10 of 48 (2.7x) |
| runner dimscaled - ORC median model (d) | +0.19 [+0.01, +0.36], p 0.042, first better on 18 of 48 (1.5x) |
| ORC MAP - ORC SAAS (a) | +0.58 [+0.39, +0.77], p 0.000, first better on 9 of 48 (3.8x) |

**Calibration, step by step.** The runner's `old` rerun has ORC's recorded regrets at every step on 0 of 4 seeds. First step at which they differ, by seed: 0: 1, 1: 1, 2: 2, 3: 1.

**Along the run** (`regret_best_observed`, the 48 seeds `dimscaled` has; d as above, with its factor):

| evaluations after the design | dimscaled - ORC MAP | dimscaled - ORC SAAS (a) | dimscaled - ORC (d) | ORC MAP - ORC SAAS (a) |
|---|---|---|---|---|
| 4 | -0.24 [-0.31, -0.16] (1.7x) | +0.29 [+0.17, +0.41] (1.9x) | +0.17 [+0.06, +0.27] (1.5x) | +0.53 [+0.41, +0.65] (3.4x) |
| 8 | -0.31 [-0.40, -0.22] (2.1x) | +0.34 [+0.23, +0.46] (2.2x) | +0.13 [+0.03, +0.23] (1.4x) | +0.66 [+0.53, +0.79] (4.5x) |
| 12 | -0.33 [-0.42, -0.23] (2.1x) | +0.32 [+0.20, +0.45] (2.1x) | +0.11 [-0.00, +0.22] (1.3x) | +0.65 [+0.52, +0.78] (4.5x) |
| 16 | -0.28 [-0.38, -0.18] (1.9x) | +0.35 [+0.22, +0.48] (2.2x) | +0.18 [+0.07, +0.29] (1.5x) | +0.63 [+0.50, +0.75] (4.3x) |
| 20 | -0.33 [-0.43, -0.23] (2.1x) | +0.35 [+0.21, +0.48] (2.2x) | +0.17 [+0.06, +0.29] (1.5x) | +0.68 [+0.54, +0.81] (4.7x) |
| 24 | -0.29 [-0.38, -0.20] (2.0x) | +0.40 [+0.27, +0.53] (2.5x) | +0.20 [+0.09, +0.32] (1.6x) | +0.69 [+0.56, +0.82] (5.0x) |

Median wall-clock per run on the runner (loaded, so only a rough guide): dimscaled 348 s, old 285 s.

## The 20-input Manu (first session, 24 seeds, budget 2240)

**Score: `regret_best_observed`.** Geometric-mean final regret (seeds):

- runner dimscaled 2.87e-03 (24), runner dimscaled_r16 2.05e-03 (6), ORC MAP 5.51e-03 (24), ORC SAAS (a) 6.89e-04 (24), ORC median model (d) 6.67e-04 (24)

| first - second | on the seeds both have |
|---|---|
| runner dimscaled - ORC MAP | -0.28 [-0.76, +0.20], p 0.274, first better on 16 of 24 (1.9x) |
| runner dimscaled - ORC SAAS (a) | +0.62 [+0.02, +1.25], p 0.066, first better on 10 of 24 (4.2x) |
| runner dimscaled - ORC median model (d) | +0.63 [+0.08, +1.17], p 0.036, first better on 5 of 24 (4.3x) |
| ORC MAP - ORC SAAS (a) | +0.90 [+0.27, +1.56], p 0.013, first better on 8 of 24 (8.0x) |
| runner dimscaled_r16 - runner dimscaled | -0.59 [-1.12, -0.11], p 0.251, first better on 3 of 6 (3.9x) |
| runner dimscaled_r16 - ORC SAAS (a) | +0.44 [-1.39, +2.20], p 0.718, first better on 2 of 6 (2.8x) |

Runs that end stuck (final regret above 0.01): runner dimscaled 10 of 24, runner dimscaled_r16 3 of 6, ORC MAP 10 of 24, ORC SAAS (a) 3 of 24, ORC median model (d) 4 of 24.

**Along the run** (`regret_best_observed`, the 24 seeds `dimscaled` has; d as above, with its factor):

| evaluations after the design | dimscaled - ORC MAP | dimscaled - ORC SAAS (a) | dimscaled - ORC (d) | ORC MAP - ORC SAAS (a) |
|---|---|---|---|---|
| 4 | -0.24 [-0.50, -0.02] (1.7x) | +0.07 [-0.23, +0.31] (1.2x) | +0.13 [-0.18, +0.38] (1.3x) | +0.30 [+0.09, +0.56] (2.0x) |
| 8 | -0.54 [-0.94, -0.19] (3.5x) | -0.30 [-0.68, +0.07] (2.0x) | -0.30 [-0.65, +0.02] (2.0x) | +0.25 [-0.12, +0.65] (1.8x) |
| 12 | -0.45 [-0.94, +0.03] (2.8x) | -0.21 [-0.55, +0.12] (1.6x) | -0.12 [-0.55, +0.27] (1.3x) | +0.24 [-0.31, +0.78] (1.7x) |
| 16 | -0.40 [-0.87, +0.06] (2.5x) | -0.11 [-0.56, +0.34] (1.3x) | +0.04 [-0.47, +0.54] (1.1x) | +0.28 [-0.30, +0.86] (1.9x) |
| 20 | -0.19 [-0.65, +0.25] (1.5x) | +0.22 [-0.26, +0.72] (1.7x) | +0.53 [+0.02, +1.02] (3.4x) | +0.41 [-0.17, +0.99] (2.6x) |
| 24 | -0.28 [-0.77, +0.21] (1.9x) | +0.62 [+0.01, +1.25] (4.2x) | +0.63 [+0.09, +1.16] (4.3x) | +0.90 [+0.25, +1.56] (8.0x) |

Median wall-clock per run on the runner (loaded, so only a rough guide): dimscaled_r16 181 s, dimscaled 97 s.

## pKGFN on the 20-input Manu (first session, 24 seeds, the recommendation at cost 2240)

Scored as published: `orc/pkgfn_rec.py`'s refined recommendation at the last state with cost <= 2240.

- runner dimscaled 4.22e-04 (22), ORC MAP 5.58e-03 (24), ORC SAAS (a) 3.54e-04 (24), ORC median model (d) 4.10e-04 (24)

| first - second | on the seeds both have |
|---|---|
| runner dimscaled - ORC MAP | -1.15 [-1.59, -0.73], p 0.000, first better on 21 of 22 (14.1x) |
| runner dimscaled - ORC SAAS (a) | +0.02 [-0.09, +0.13], p 0.685, first better on 6 of 22 (1.1x) |
| runner dimscaled - ORC median model (d) | +0.02 [-0.10, +0.17], p 0.775, first better on 8 of 22 (1.0x) |
| ORC MAP - ORC SAAS (a) | +1.20 [+0.82, +1.58], p 0.000, first better on 1 of 24 (15.8x) |

**By cost** (the 22 seeds `dimscaled` has; geometric-mean regret, and d with its factor):

| cost | dimscaled | ORC MAP | ORC SAAS (a) | dimscaled - ORC MAP | dimscaled - ORC SAAS (a) | dimscaled - ORC (d) | ORC MAP - ORC SAAS (a) |
|---|---|---|---|---|---|---|---|
| 840 | 8.31e-02 | 2.02e-01 | 3.53e-03 | -0.38 [-0.75, -0.07] (2.4x) | +1.37 [+0.94, +1.79] (23.6x) | +0.40 [+0.04, +0.80] (2.5x) | +1.76 [+1.37, +2.10] (57.1x) |
| 1120 | 5.53e-03 | 1.49e-01 | 6.60e-04 | -1.43 [-1.78, -1.05] (26.9x) | +0.92 [+0.58, +1.27] (8.4x) | +0.81 [+0.43, +1.21] (6.4x) | +2.35 [+2.18, +2.51] (225.8x) |
| 1400 | 8.27e-04 | 8.42e-02 | 5.01e-04 | -2.01 [-2.22, -1.79] (101.8x) | +0.22 [+0.00, +0.45] (1.7x) | +0.19 [-0.04, +0.45] (1.6x) | +2.23 [+2.08, +2.37] (168.3x) |
| 1680 | 5.20e-04 | 4.57e-02 | 4.63e-04 | -1.94 [-2.21, -1.68] (87.9x) | +0.05 [-0.04, +0.14] (1.1x) | +0.03 [-0.04, +0.11] (1.1x) | +1.99 [+1.75, +2.22] (98.7x) |
| 1960 | 4.83e-04 | 2.30e-02 | 4.55e-04 | -1.68 [-2.01, -1.34] (47.6x) | +0.03 [-0.05, +0.11] (1.1x) | +0.03 [-0.05, +0.13] (1.1x) | +1.70 [+1.39, +2.01] (50.4x) |
| 2240 | 4.22e-04 | 5.93e-03 | 4.00e-04 | -1.15 [-1.60, -0.72] (14.1x) | +0.02 [-0.09, +0.12] (1.1x) | +0.02 [-0.10, +0.17] (1.0x) | +1.17 [+0.76, +1.60] (14.8x) |

