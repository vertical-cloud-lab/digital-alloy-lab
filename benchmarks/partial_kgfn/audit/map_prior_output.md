# The MAP baseline with BoTorch's current default prior

Written by `audit/map_prior_analysis.py` from reruns on the audit's runner (`map_prior_rerun.py`).
`old` is the repo's `fit_map_node` unchanged (Gamma(3, 6) lengthscale prior, as before BoTorch 0.12);
`dimscaled` is the same Matern-5/2 ARD kernel with BoTorch 0.17.2's default priors; `dimscaled_r16` is
`dimscaled` with 16 restarts from 512 raw samples in the acquisition search instead of 4 from 128. ORC arms are the
committed runs. d = log10 regret (first) - log10 regret (second) at the end of the run, paired by seed;
mean [95% bootstrap interval], sign-flip p. Regrets floored at 1e-6 as in the published analysis.

## The LPBF network (item C, 48 seeds, 24 evaluations after 16)

**Score: `regret_best_observed`.** Geometric-mean final regret (seeds):

- runner dimscaled 4.97e-03 (44), ORC MAP 9.80e-03 (48), ORC SAAS (a) 1.98e-03 (48), ORC median model (d) 3.13e-03 (48)

| first - second | on the seeds both have |
|---|---|
| runner dimscaled - ORC MAP | -0.29 [-0.38, -0.19], p 0.000, first better on 35 of 44 (1.9x) |
| runner dimscaled - ORC SAAS (a) | +0.41 [+0.28, +0.54], p 0.000, first better on 7 of 44 (2.6x) |
| runner dimscaled - ORC median model (d) | +0.20 [+0.08, +0.32], p 0.003, first better on 14 of 44 (1.6x) |
| ORC MAP - ORC SAAS (a) | +0.69 [+0.56, +0.82], p 0.000, first better on 4 of 48 (5.0x) |

**Score: `regret_recommended`.** Geometric-mean final regret (seeds):

- runner dimscaled 1.30e-02 (44), ORC MAP 1.78e-02 (48), ORC SAAS (a) 4.66e-03 (48), ORC median model (d) 8.32e-03 (48)

| first - second | on the seeds both have |
|---|---|
| runner dimscaled - ORC MAP | -0.13 [-0.29, +0.02], p 0.105, first better on 27 of 44 (1.4x) |
| runner dimscaled - ORC SAAS (a) | +0.49 [+0.29, +0.68], p 0.000, first better on 9 of 44 (3.1x) |
| runner dimscaled - ORC median model (d) | +0.19 [+0.02, +0.36], p 0.038, first better on 16 of 44 (1.5x) |
| ORC MAP - ORC SAAS (a) | +0.58 [+0.39, +0.77], p 0.000, first better on 9 of 48 (3.8x) |

**Along the run** (`regret_best_observed`, the 44 seeds `dimscaled` has; d as above, with its factor):

| evaluations after the design | dimscaled - ORC MAP | dimscaled - ORC SAAS (a) | dimscaled - ORC (d) | ORC MAP - ORC SAAS (a) |
|---|---|---|---|---|
| 4 | -0.22 [-0.30, -0.14] (1.7x) | +0.30 [+0.19, +0.41] (2.0x) | +0.19 [+0.09, +0.30] (1.6x) | +0.52 [+0.41, +0.63] (3.3x) |
| 8 | -0.31 [-0.40, -0.22] (2.1x) | +0.32 [+0.21, +0.44] (2.1x) | +0.13 [+0.02, +0.24] (1.4x) | +0.63 [+0.51, +0.76] (4.3x) |
| 12 | -0.33 [-0.43, -0.23] (2.2x) | +0.31 [+0.18, +0.43] (2.0x) | +0.11 [-0.01, +0.23] (1.3x) | +0.64 [+0.51, +0.77] (4.4x) |
| 16 | -0.29 [-0.39, -0.18] (1.9x) | +0.33 [+0.20, +0.47] (2.2x) | +0.17 [+0.06, +0.28] (1.5x) | +0.62 [+0.49, +0.74] (4.2x) |
| 20 | -0.32 [-0.42, -0.22] (2.1x) | +0.35 [+0.21, +0.49] (2.2x) | +0.17 [+0.04, +0.29] (1.5x) | +0.67 [+0.53, +0.81] (4.7x) |
| 24 | -0.29 [-0.38, -0.19] (1.9x) | +0.41 [+0.28, +0.54] (2.6x) | +0.20 [+0.08, +0.32] (1.6x) | +0.70 [+0.56, +0.83] (5.0x) |

Median wall-clock per run on the runner (loaded, so only a rough guide): dimscaled 347 s.

## The 20-input Manu (first session, 24 seeds, budget 2240)

**Score: `regret_best_observed`.** Geometric-mean final regret (seeds):

- runner dimscaled 2.87e-03 (24), ORC MAP 5.51e-03 (24), ORC SAAS (a) 6.89e-04 (24), ORC median model (d) 6.67e-04 (24)

| first - second | on the seeds both have |
|---|---|
| runner dimscaled - ORC MAP | -0.28 [-0.76, +0.20], p 0.272, first better on 16 of 24 (1.9x) |
| runner dimscaled - ORC SAAS (a) | +0.62 [+0.02, +1.24], p 0.066, first better on 10 of 24 (4.2x) |
| runner dimscaled - ORC median model (d) | +0.63 [+0.08, +1.16], p 0.036, first better on 5 of 24 (4.3x) |
| ORC MAP - ORC SAAS (a) | +0.90 [+0.27, +1.57], p 0.013, first better on 8 of 24 (8.0x) |

Runs that end stuck (final regret above 0.01): runner dimscaled 10 of 24, ORC MAP 10 of 24, ORC SAAS (a) 3 of 24, ORC median model (d) 4 of 24.

**Along the run** (`regret_best_observed`, the 24 seeds `dimscaled` has; d as above, with its factor):

| evaluations after the design | dimscaled - ORC MAP | dimscaled - ORC SAAS (a) | dimscaled - ORC (d) | ORC MAP - ORC SAAS (a) |
|---|---|---|---|---|
| 4 | -0.24 [-0.51, -0.02] (1.7x) | +0.07 [-0.23, +0.32] (1.2x) | +0.13 [-0.17, +0.38] (1.3x) | +0.30 [+0.09, +0.56] (2.0x) |
| 8 | -0.54 [-0.93, -0.19] (3.5x) | -0.30 [-0.68, +0.06] (2.0x) | -0.30 [-0.65, +0.02] (2.0x) | +0.25 [-0.12, +0.65] (1.8x) |
| 12 | -0.45 [-0.93, +0.03] (2.8x) | -0.21 [-0.54, +0.14] (1.6x) | -0.12 [-0.55, +0.28] (1.3x) | +0.24 [-0.30, +0.77] (1.7x) |
| 16 | -0.40 [-0.87, +0.04] (2.5x) | -0.11 [-0.56, +0.33] (1.3x) | +0.04 [-0.49, +0.53] (1.1x) | +0.28 [-0.31, +0.87] (1.9x) |
| 20 | -0.19 [-0.65, +0.26] (1.5x) | +0.22 [-0.27, +0.72] (1.7x) | +0.53 [+0.01, +1.03] (3.4x) | +0.41 [-0.15, +0.98] (2.6x) |
| 24 | -0.28 [-0.76, +0.19] (1.9x) | +0.62 [+0.00, +1.25] (4.2x) | +0.63 [+0.09, +1.16] (4.3x) | +0.90 [+0.26, +1.55] (8.0x) |

Median wall-clock per run on the runner (loaded, so only a rough guide): dimscaled 97 s.

## pKGFN on the 20-input Manu (first session, 24 seeds, the recommendation at cost 2240)

Scored as published: `orc/pkgfn_rec.py`'s refined recommendation at the last state with cost <= 2240.

- runner dimscaled 4.30e-04 (16), ORC MAP 5.58e-03 (24), ORC SAAS (a) 3.54e-04 (24), ORC median model (d) 4.10e-04 (24)

| first - second | on the seeds both have |
|---|---|
| runner dimscaled - ORC MAP | -1.14 [-1.64, -0.67], p 0.000, first better on 16 of 16 (13.8x) |
| runner dimscaled - ORC SAAS (a) | -0.01 [-0.14, +0.09], p 0.858, first better on 5 of 16 (1.0x) |
| runner dimscaled - ORC median model (d) | -0.06 [-0.17, +0.02], p 0.374, first better on 5 of 16 (1.1x) |
| ORC MAP - ORC SAAS (a) | +1.20 [+0.82, +1.58], p 0.000, first better on 1 of 24 (15.8x) |

**By cost** (the 16 seeds `dimscaled` has; geometric-mean regret, and d with its factor):

| cost | dimscaled | ORC MAP | ORC SAAS (a) | dimscaled - ORC MAP | dimscaled - ORC SAAS (a) | dimscaled - ORC (d) | ORC MAP - ORC SAAS (a) |
|---|---|---|---|---|---|---|---|
| 840 | 8.72e-02 | 2.33e-01 | 2.21e-03 | -0.43 [-0.79, -0.09] (2.7x) | +1.60 [+1.16, +2.01] (39.4x) | +0.39 [-0.08, +0.91] (2.4x) | +2.02 [+1.77, +2.26] (105.1x) |
| 1120 | 6.55e-03 | 1.62e-01 | 6.28e-04 | -1.39 [-1.81, -0.97] (24.8x) | +1.02 [+0.61, +1.43] (10.4x) | +0.82 [+0.35, +1.32] (6.7x) | +2.41 [+2.22, +2.58] (258.5x) |
| 1400 | 8.97e-04 | 8.89e-02 | 5.22e-04 | -2.00 [-2.23, -1.77] (99.0x) | +0.24 [+0.02, +0.46] (1.7x) | +0.21 [-0.03, +0.45] (1.6x) | +2.23 [+2.05, +2.42] (170.4x) |
| 1680 | 5.71e-04 | 4.21e-02 | 4.94e-04 | -1.87 [-2.16, -1.57] (73.7x) | +0.06 [+0.03, +0.10] (1.2x) | +0.04 [+0.01, +0.08] (1.1x) | +1.93 [+1.62, +2.24] (85.1x) |
| 1960 | 5.08e-04 | 2.45e-02 | 4.94e-04 | -1.68 [-2.08, -1.28] (48.3x) | +0.01 [-0.03, +0.04] (1.0x) | -0.00 [-0.04, +0.03] (1.0x) | +1.70 [+1.29, +2.08] (49.6x) |
| 2240 | 4.30e-04 | 5.92e-03 | 4.41e-04 | -1.14 [-1.64, -0.67] (13.8x) | -0.01 [-0.14, +0.09] (1.0x) | -0.06 [-0.17, +0.02] (1.1x) | +1.13 [+0.69, +1.59] (13.4x) |

