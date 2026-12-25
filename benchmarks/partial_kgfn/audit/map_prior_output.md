# The MAP baseline with BoTorch's current default prior

Written by `audit/map_prior_analysis.py` from reruns on the audit's runner (`map_prior_rerun.py`).
`old` is the repo's `fit_map_node` unchanged (Gamma(3, 6) lengthscale prior, as before BoTorch 0.12);
`dimscaled` is the same Matern-5/2 ARD kernel with BoTorch 0.17.2's default priors; `dimscaled_r16` is
`dimscaled` with 16 restarts from 512 raw samples in the acquisition search instead of 4 from 128. ORC arms are the
committed runs. d = log10 regret (first) - log10 regret (second) at the end of the run, paired by seed;
mean [95% bootstrap interval], sign-flip p. Regrets floored at 1e-6 as in the published analysis.

## The LPBF network (item C, 48 seeds, 24 evaluations after 16)

**Score: `regret_best_observed`.** Geometric-mean final regret (seeds):

- runner dimscaled 4.86e-03 (36), ORC MAP 9.80e-03 (48), ORC SAAS (a) 1.98e-03 (48), ORC median model (d) 3.13e-03 (48)

| first - second | on the seeds both have |
|---|---|
| runner dimscaled - ORC MAP | -0.28 [-0.39, -0.17], p 0.000, first better on 28 of 36 (1.9x) |
| runner dimscaled - ORC SAAS (a) | +0.41 [+0.26, +0.57], p 0.000, first better on 6 of 36 (2.6x) |
| runner dimscaled - ORC median model (d) | +0.20 [+0.07, +0.33], p 0.007, first better on 12 of 36 (1.6x) |
| ORC MAP - ORC SAAS (a) | +0.69 [+0.57, +0.82], p 0.000, first better on 4 of 48 (5.0x) |

**Score: `regret_recommended`.** Geometric-mean final regret (seeds):

- runner dimscaled 1.24e-02 (36), ORC MAP 1.78e-02 (48), ORC SAAS (a) 4.66e-03 (48), ORC median model (d) 8.32e-03 (48)

| first - second | on the seeds both have |
|---|---|
| runner dimscaled - ORC MAP | -0.14 [-0.32, +0.03], p 0.117, first better on 23 of 36 (1.4x) |
| runner dimscaled - ORC SAAS (a) | +0.49 [+0.26, +0.73], p 0.000, first better on 8 of 36 (3.1x) |
| runner dimscaled - ORC median model (d) | +0.19 [-0.00, +0.39], p 0.068, first better on 12 of 36 (1.5x) |
| ORC MAP - ORC SAAS (a) | +0.58 [+0.39, +0.77], p 0.000, first better on 9 of 48 (3.8x) |

**Along the run** (`regret_best_observed`, the 36 seeds `dimscaled` has; d as above, with its factor):

| evaluations after the design | dimscaled - ORC MAP | dimscaled - ORC SAAS (a) | dimscaled - ORC (d) | ORC MAP - ORC SAAS (a) |
|---|---|---|---|---|
| 4 | -0.22 [-0.30, -0.13] (1.7x) | +0.31 [+0.19, +0.44] (2.1x) | +0.18 [+0.06, +0.30] (1.5x) | +0.53 [+0.41, +0.66] (3.4x) |
| 8 | -0.31 [-0.41, -0.21] (2.1x) | +0.32 [+0.19, +0.45] (2.1x) | +0.12 [+0.00, +0.24] (1.3x) | +0.63 [+0.49, +0.77] (4.3x) |
| 12 | -0.34 [-0.45, -0.23] (2.2x) | +0.28 [+0.13, +0.42] (1.9x) | +0.09 [-0.04, +0.23] (1.2x) | +0.61 [+0.47, +0.75] (4.1x) |
| 16 | -0.30 [-0.42, -0.18] (2.0x) | +0.32 [+0.17, +0.47] (2.1x) | +0.14 [+0.02, +0.27] (1.4x) | +0.62 [+0.47, +0.77] (4.2x) |
| 20 | -0.32 [-0.44, -0.20] (2.1x) | +0.34 [+0.17, +0.50] (2.2x) | +0.16 [+0.03, +0.30] (1.5x) | +0.66 [+0.49, +0.83] (4.6x) |
| 24 | -0.28 [-0.39, -0.17] (1.9x) | +0.41 [+0.25, +0.57] (2.6x) | +0.20 [+0.07, +0.34] (1.6x) | +0.69 [+0.53, +0.85] (4.9x) |

Median wall-clock per run on the runner (loaded, so only a rough guide): dimscaled 346 s.

## The 20-input Manu (first session, 24 seeds, budget 2240)

**Score: `regret_best_observed`.** Geometric-mean final regret (seeds):

- runner dimscaled 2.87e-03 (24), ORC MAP 5.51e-03 (24), ORC SAAS (a) 6.89e-04 (24), ORC median model (d) 6.67e-04 (24)

| first - second | on the seeds both have |
|---|---|
| runner dimscaled - ORC MAP | -0.28 [-0.76, +0.20], p 0.271, first better on 16 of 24 (1.9x) |
| runner dimscaled - ORC SAAS (a) | +0.62 [+0.01, +1.26], p 0.066, first better on 10 of 24 (4.2x) |
| runner dimscaled - ORC median model (d) | +0.63 [+0.08, +1.17], p 0.037, first better on 5 of 24 (4.3x) |
| ORC MAP - ORC SAAS (a) | +0.90 [+0.26, +1.56], p 0.013, first better on 8 of 24 (8.0x) |

Runs that end stuck (final regret above 0.01): runner dimscaled 10 of 24, ORC MAP 10 of 24, ORC SAAS (a) 3 of 24, ORC median model (d) 4 of 24.

**Along the run** (`regret_best_observed`, the 24 seeds `dimscaled` has; d as above, with its factor):

| evaluations after the design | dimscaled - ORC MAP | dimscaled - ORC SAAS (a) | dimscaled - ORC (d) | ORC MAP - ORC SAAS (a) |
|---|---|---|---|---|
| 4 | -0.24 [-0.52, -0.02] (1.7x) | +0.07 [-0.23, +0.32] (1.2x) | +0.13 [-0.17, +0.39] (1.3x) | +0.30 [+0.09, +0.56] (2.0x) |
| 8 | -0.54 [-0.94, -0.18] (3.5x) | -0.30 [-0.69, +0.07] (2.0x) | -0.30 [-0.65, +0.03] (2.0x) | +0.25 [-0.12, +0.66] (1.8x) |
| 12 | -0.45 [-0.94, +0.02] (2.8x) | -0.21 [-0.54, +0.13] (1.6x) | -0.12 [-0.55, +0.28] (1.3x) | +0.24 [-0.30, +0.76] (1.7x) |
| 16 | -0.40 [-0.88, +0.04] (2.5x) | -0.11 [-0.57, +0.34] (1.3x) | +0.04 [-0.49, +0.54] (1.1x) | +0.28 [-0.31, +0.85] (1.9x) |
| 20 | -0.19 [-0.64, +0.25] (1.5x) | +0.22 [-0.28, +0.72] (1.7x) | +0.53 [+0.01, +1.01] (3.4x) | +0.41 [-0.17, +0.97] (2.6x) |
| 24 | -0.28 [-0.76, +0.19] (1.9x) | +0.62 [+0.02, +1.25] (4.2x) | +0.63 [+0.08, +1.16] (4.3x) | +0.90 [+0.25, +1.57] (8.0x) |

Median wall-clock per run on the runner (loaded, so only a rough guide): dimscaled 97 s.

## pKGFN on the 20-input Manu (first session, 24 seeds, the recommendation at cost 2240)

Scored as published: `orc/pkgfn_rec.py`'s refined recommendation at the last state with cost <= 2240.

- runner dimscaled 4.55e-04 (11), ORC MAP 5.58e-03 (24), ORC SAAS (a) 3.54e-04 (24), ORC median model (d) 4.10e-04 (24)

| first - second | on the seeds both have |
|---|---|
| runner dimscaled - ORC MAP | -0.97 [-1.57, -0.45], p 0.001, first better on 11 of 11 (9.3x) |
| runner dimscaled - ORC SAAS (a) | +0.02 [-0.09, +0.13], p 0.695, first better on 4 of 11 (1.1x) |
| runner dimscaled - ORC median model (d) | -0.02 [-0.12, +0.05], p 0.746, first better on 3 of 11 (1.1x) |
| ORC MAP - ORC SAAS (a) | +1.20 [+0.82, +1.58], p 0.000, first better on 1 of 24 (15.8x) |

**By cost** (the 11 seeds `dimscaled` has; geometric-mean regret, and d with its factor):

| cost | dimscaled | ORC MAP | ORC SAAS (a) | dimscaled - ORC MAP | dimscaled - ORC SAAS (a) | dimscaled - ORC (d) | ORC MAP - ORC SAAS (a) |
|---|---|---|---|---|---|---|---|
| 840 | 1.10e-01 | 2.37e-01 | 1.74e-03 | -0.33 [-0.64, -0.04] (2.1x) | +1.80 [+1.27, +2.31] (63.5x) | +0.44 [-0.08, +1.01] (2.8x) | +2.13 [+1.86, +2.40] (136.0x) |
| 1120 | 5.39e-03 | 1.51e-01 | 6.06e-04 | -1.45 [-1.82, -1.03] (28.0x) | +0.95 [+0.57, +1.39] (8.9x) | +0.66 [+0.20, +1.19] (4.5x) | +2.40 [+2.22, +2.54] (248.9x) |
| 1400 | 1.22e-03 | 8.32e-02 | 5.23e-04 | -1.83 [-2.04, -1.63] (68.1x) | +0.37 [+0.15, +0.64] (2.3x) | +0.34 [+0.13, +0.62] (2.2x) | +2.20 [+2.02, +2.39] (159.2x) |
| 1680 | 5.58e-04 | 4.07e-02 | 4.84e-04 | -1.86 [-2.21, -1.51] (73.0x) | +0.06 [+0.02, +0.11] (1.2x) | +0.04 [+0.01, +0.07] (1.1x) | +1.92 [+1.56, +2.27] (84.0x) |
| 1960 | 4.98e-04 | 1.34e-02 | 4.99e-04 | -1.43 [-1.93, -0.96] (26.9x) | -0.00 [-0.05, +0.04] (1.0x) | -0.01 [-0.06, +0.03] (1.0x) | +1.43 [+0.96, +1.92] (26.9x) |
| 2240 | 4.55e-04 | 4.23e-03 | 4.30e-04 | -0.97 [-1.55, -0.46] (9.3x) | +0.02 [-0.10, +0.14] (1.1x) | -0.02 [-0.12, +0.05] (1.1x) | +0.99 [+0.49, +1.54] (9.8x) |

