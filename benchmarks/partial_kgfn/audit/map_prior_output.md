# The MAP baseline with BoTorch's current default prior

Written by `audit/map_prior_analysis.py` from reruns on the audit's runner (`map_prior_rerun.py`).
`old` is the repo's `fit_map_node` unchanged (Gamma(3, 6) lengthscale prior, as before BoTorch 0.12);
`dimscaled` is the same Matern-5/2 ARD kernel with BoTorch 0.17.2's default priors; `dimscaled_r16` is
`dimscaled` with 16 restarts from 512 raw samples in the acquisition search instead of 4 from 128. ORC arms are the
committed runs. d = log10 regret (first) - log10 regret (second) at the end of the run, paired by seed;
mean [95% bootstrap interval], sign-flip p. Regrets floored at 1e-6 as in the published analysis.

## The LPBF network (item C, 48 seeds, 24 evaluations after 16)

**Score: `regret_best_observed`.** Geometric-mean final regret (seeds):

- runner dimscaled 4.90e-03 (32), ORC MAP 9.80e-03 (48), ORC SAAS (a) 1.98e-03 (48), ORC median model (d) 3.13e-03 (48)

| first - second | on the seeds both have |
|---|---|
| runner dimscaled - ORC MAP | -0.28 [-0.40, -0.16], p 0.000, first better on 25 of 32 (1.9x) |
| runner dimscaled - ORC SAAS (a) | +0.41 [+0.25, +0.58], p 0.000, first better on 5 of 32 (2.6x) |
| runner dimscaled - ORC median model (d) | +0.22 [+0.07, +0.36], p 0.007, first better on 10 of 32 (1.6x) |
| ORC MAP - ORC SAAS (a) | +0.69 [+0.57, +0.82], p 0.000, first better on 4 of 48 (5.0x) |

**Score: `regret_recommended`.** Geometric-mean final regret (seeds):

- runner dimscaled 1.25e-02 (32), ORC MAP 1.78e-02 (48), ORC SAAS (a) 4.66e-03 (48), ORC median model (d) 8.32e-03 (48)

| first - second | on the seeds both have |
|---|---|
| runner dimscaled - ORC MAP | -0.15 [-0.33, +0.03], p 0.134, first better on 20 of 32 (1.4x) |
| runner dimscaled - ORC SAAS (a) | +0.49 [+0.23, +0.74], p 0.001, first better on 7 of 32 (3.1x) |
| runner dimscaled - ORC median model (d) | +0.21 [+0.00, +0.43], p 0.062, first better on 11 of 32 (1.6x) |
| ORC MAP - ORC SAAS (a) | +0.58 [+0.39, +0.77], p 0.000, first better on 9 of 48 (3.8x) |

**Along the run** (`regret_best_observed`, the 32 seeds `dimscaled` has; d as above, with its factor):

| evaluations after the design | dimscaled - ORC MAP | dimscaled - ORC SAAS (a) | dimscaled - ORC (d) | ORC MAP - ORC SAAS (a) |
|---|---|---|---|---|
| 4 | -0.22 [-0.31, -0.13] (1.7x) | +0.34 [+0.21, +0.48] (2.2x) | +0.22 [+0.09, +0.35] (1.7x) | +0.57 [+0.43, +0.71] (3.7x) |
| 8 | -0.32 [-0.43, -0.21] (2.1x) | +0.35 [+0.21, +0.49] (2.2x) | +0.16 [+0.03, +0.28] (1.4x) | +0.67 [+0.52, +0.82] (4.7x) |
| 12 | -0.34 [-0.47, -0.21] (2.2x) | +0.31 [+0.15, +0.46] (2.0x) | +0.13 [-0.01, +0.28] (1.4x) | +0.64 [+0.49, +0.79] (4.4x) |
| 16 | -0.32 [-0.44, -0.20] (2.1x) | +0.34 [+0.18, +0.50] (2.2x) | +0.17 [+0.04, +0.30] (1.5x) | +0.66 [+0.50, +0.81] (4.6x) |
| 20 | -0.34 [-0.46, -0.21] (2.2x) | +0.35 [+0.18, +0.52] (2.2x) | +0.19 [+0.05, +0.34] (1.6x) | +0.68 [+0.51, +0.85] (4.8x) |
| 24 | -0.28 [-0.40, -0.17] (1.9x) | +0.41 [+0.25, +0.58] (2.6x) | +0.22 [+0.07, +0.36] (1.6x) | +0.70 [+0.54, +0.86] (5.0x) |

Median wall-clock per run on the runner (loaded, so only a rough guide): dimscaled 335 s.

## The 20-input Manu (first session, 24 seeds, budget 2240)

**Score: `regret_best_observed`.** Geometric-mean final regret (seeds):

- runner dimscaled 2.87e-03 (24), ORC MAP 5.51e-03 (24), ORC SAAS (a) 6.89e-04 (24), ORC median model (d) 6.67e-04 (24)

| first - second | on the seeds both have |
|---|---|
| runner dimscaled - ORC MAP | -0.28 [-0.77, +0.20], p 0.274, first better on 16 of 24 (1.9x) |
| runner dimscaled - ORC SAAS (a) | +0.62 [+0.02, +1.24], p 0.065, first better on 10 of 24 (4.2x) |
| runner dimscaled - ORC median model (d) | +0.63 [+0.08, +1.17], p 0.035, first better on 5 of 24 (4.3x) |
| ORC MAP - ORC SAAS (a) | +0.90 [+0.27, +1.56], p 0.013, first better on 8 of 24 (8.0x) |

Runs that end stuck (final regret above 0.01): runner dimscaled 10 of 24, ORC MAP 10 of 24, ORC SAAS (a) 3 of 24, ORC median model (d) 4 of 24.

**Along the run** (`regret_best_observed`, the 24 seeds `dimscaled` has; d as above, with its factor):

| evaluations after the design | dimscaled - ORC MAP | dimscaled - ORC SAAS (a) | dimscaled - ORC (d) | ORC MAP - ORC SAAS (a) |
|---|---|---|---|---|
| 4 | -0.24 [-0.51, -0.02] (1.7x) | +0.07 [-0.23, +0.32] (1.2x) | +0.13 [-0.17, +0.39] (1.3x) | +0.30 [+0.10, +0.55] (2.0x) |
| 8 | -0.54 [-0.94, -0.19] (3.5x) | -0.30 [-0.70, +0.07] (2.0x) | -0.30 [-0.65, +0.02] (2.0x) | +0.25 [-0.12, +0.64] (1.8x) |
| 12 | -0.45 [-0.93, +0.02] (2.8x) | -0.21 [-0.55, +0.13] (1.6x) | -0.12 [-0.56, +0.28] (1.3x) | +0.24 [-0.30, +0.76] (1.7x) |
| 16 | -0.40 [-0.86, +0.05] (2.5x) | -0.11 [-0.56, +0.33] (1.3x) | +0.04 [-0.49, +0.54] (1.1x) | +0.28 [-0.31, +0.85] (1.9x) |
| 20 | -0.19 [-0.65, +0.26] (1.5x) | +0.22 [-0.26, +0.70] (1.7x) | +0.53 [+0.01, +1.02] (3.4x) | +0.41 [-0.16, +0.97] (2.6x) |
| 24 | -0.28 [-0.76, +0.21] (1.9x) | +0.62 [+0.01, +1.26] (4.2x) | +0.63 [+0.09, +1.15] (4.3x) | +0.90 [+0.25, +1.56] (8.0x) |

Median wall-clock per run on the runner (loaded, so only a rough guide): dimscaled 97 s.

## pKGFN on the 20-input Manu (first session, 24 seeds, the recommendation at cost 2240)

Scored as published: `orc/pkgfn_rec.py`'s refined recommendation at the last state with cost <= 2240.

- runner dimscaled 4.46e-04 (9), ORC MAP 5.58e-03 (24), ORC SAAS (a) 3.54e-04 (24), ORC median model (d) 4.10e-04 (24)

| first - second | on the seeds both have |
|---|---|
| runner dimscaled - ORC MAP | -1.15 [-1.81, -0.57], p 0.004, first better on 9 of 9 (14.0x) |
| runner dimscaled - ORC SAAS (a) | +0.03 [-0.11, +0.17], p 0.654, first better on 3 of 9 (1.1x) |
| runner dimscaled - ORC median model (d) | -0.03 [-0.15, +0.07], p 0.985, first better on 2 of 9 (1.1x) |
| ORC MAP - ORC SAAS (a) | +1.20 [+0.82, +1.58], p 0.000, first better on 1 of 24 (15.8x) |

**By cost** (the 9 seeds `dimscaled` has; geometric-mean regret, and d with its factor):

| cost | dimscaled | ORC MAP | ORC SAAS (a) | dimscaled - ORC MAP | dimscaled - ORC SAAS (a) | dimscaled - ORC (d) | ORC MAP - ORC SAAS (a) |
|---|---|---|---|---|---|---|---|
| 840 | 1.19e-01 | 2.48e-01 | 1.77e-03 | -0.32 [-0.69, +0.01] (2.1x) | +1.83 [+1.24, +2.38] (67.1x) | +0.47 [-0.18, +1.16] (3.0x) | +2.15 [+1.85, +2.43] (140.0x) |
| 1120 | 7.38e-03 | 1.76e-01 | 6.19e-04 | -1.38 [-1.78, -0.91] (23.9x) | +1.08 [+0.66, +1.55] (11.9x) | +0.77 [+0.24, +1.36] (5.9x) | +2.45 [+2.32, +2.58] (284.6x) |
| 1400 | 1.39e-03 | 9.00e-02 | 5.24e-04 | -1.81 [-2.07, -1.57] (64.8x) | +0.42 [+0.17, +0.74] (2.6x) | +0.40 [+0.15, +0.72] (2.5x) | +2.23 [+2.01, +2.46] (171.7x) |
| 1680 | 5.64e-04 | 6.29e-02 | 4.78e-04 | -2.05 [-2.35, -1.72] (111.5x) | +0.07 [+0.02, +0.13] (1.2x) | +0.05 [+0.01, +0.09] (1.1x) | +2.12 [+1.79, +2.43] (131.5x) |
| 1960 | 4.98e-04 | 1.75e-02 | 4.95e-04 | -1.55 [-2.11, -0.99] (35.1x) | +0.00 [-0.06, +0.05] (1.0x) | -0.00 [-0.07, +0.04] (1.0x) | +1.55 [+1.01, +2.09] (35.3x) |
| 2240 | 4.46e-04 | 6.25e-03 | 4.13e-04 | -1.15 [-1.81, -0.56] (14.0x) | +0.03 [-0.11, +0.17] (1.1x) | -0.03 [-0.15, +0.07] (1.1x) | +1.18 [+0.64, +1.78] (15.1x) |

