# The MAP baseline with BoTorch's current default prior

Written by `audit/map_prior_analysis.py` from reruns on the audit's runner (`map_prior_rerun.py`).
`old` is the repo's `fit_map_node` unchanged (Gamma(3, 6) lengthscale prior, as before BoTorch 0.12);
`dimscaled` is the same Matern-5/2 ARD kernel with BoTorch 0.17.2's default priors; `dimscaled_r16` is
`dimscaled` with 16 restarts from 512 raw samples in the acquisition search instead of 4 from 128. ORC arms are the
committed runs. d = log10 regret (first) - log10 regret (second) at the end of the run, paired by seed;
mean [95% bootstrap interval], sign-flip p. Regrets floored at 1e-6 as in the published analysis.

## The LPBF network (item C, 48 seeds, 24 evaluations after 16)

**Score: `regret_best_observed`.** Geometric-mean final regret (seeds):

- runner old 1.17e-02 (15), runner dimscaled 4.99e-03 (48), runner dimscaled_r16 4.05e-03 (1), ORC MAP 9.80e-03 (48), ORC SAAS (a) 1.98e-03 (48), ORC median model (d) 3.13e-03 (48)

| first - second | on the seeds both have |
|---|---|
| runner old - ORC MAP | +0.08 [-0.12, +0.28], p 0.486, first better on 4 of 15 (1.2x) |
| runner dimscaled - runner old | -0.44 [-0.65, -0.22], p 0.003, first better on 12 of 15 (2.7x) |
| runner dimscaled - ORC MAP | -0.29 [-0.38, -0.20], p 0.000, first better on 38 of 48 (2.0x) |
| runner dimscaled - ORC SAAS (a) | +0.40 [+0.27, +0.53], p 0.000, first better on 8 of 48 (2.5x) |
| runner dimscaled - ORC median model (d) | +0.20 [+0.09, +0.32], p 0.001, first better on 15 of 48 (1.6x) |
| ORC MAP - ORC SAAS (a) | +0.69 [+0.57, +0.82], p 0.000, first better on 4 of 48 (5.0x) |

**Score: `regret_recommended`.** Geometric-mean final regret (seeds):

- runner old 2.27e-02 (15), runner dimscaled 1.28e-02 (48), runner dimscaled_r16 1.58e-02 (1), ORC MAP 1.78e-02 (48), ORC SAAS (a) 4.66e-03 (48), ORC median model (d) 8.32e-03 (48)

| first - second | on the seeds both have |
|---|---|
| runner old - ORC MAP | +0.03 [-0.22, +0.28], p 0.808, first better on 8 of 15 (1.1x) |
| runner dimscaled - runner old | -0.32 [-0.63, +0.01], p 0.080, first better on 11 of 15 (2.1x) |
| runner dimscaled - ORC MAP | -0.14 [-0.30, +0.01], p 0.070, first better on 29 of 48 (1.4x) |
| runner dimscaled - ORC SAAS (a) | +0.44 [+0.25, +0.62], p 0.000, first better on 10 of 48 (2.7x) |
| runner dimscaled - ORC median model (d) | +0.19 [+0.01, +0.36], p 0.043, first better on 18 of 48 (1.5x) |
| ORC MAP - ORC SAAS (a) | +0.58 [+0.39, +0.77], p 0.000, first better on 9 of 48 (3.8x) |

**Calibration, step by step.** The runner's `old` rerun has ORC's recorded regrets at every step on 0 of 15 seeds. First step at which they differ, by seed: 0: 1, 1: 1, 2: 2, 3: 1, 4: 1, 5: 1, 6: 1, 7: 1, 12: 1, 13: 1, 14: 1, 15: 1, 16: 2, 17: 1, 18: 1.

**Along the run** (`regret_best_observed`, the 48 seeds `dimscaled` has; d as above, with its factor):

| evaluations after the design | dimscaled - ORC MAP | dimscaled - ORC SAAS (a) | dimscaled - ORC (d) | ORC MAP - ORC SAAS (a) |
|---|---|---|---|---|
| 4 | -0.24 [-0.31, -0.16] (1.7x) | +0.29 [+0.17, +0.41] (1.9x) | +0.17 [+0.06, +0.27] (1.5x) | +0.53 [+0.41, +0.65] (3.4x) |
| 8 | -0.31 [-0.40, -0.22] (2.1x) | +0.34 [+0.22, +0.47] (2.2x) | +0.13 [+0.03, +0.23] (1.4x) | +0.66 [+0.53, +0.79] (4.5x) |
| 12 | -0.33 [-0.42, -0.23] (2.1x) | +0.32 [+0.20, +0.45] (2.1x) | +0.11 [-0.01, +0.22] (1.3x) | +0.65 [+0.52, +0.78] (4.5x) |
| 16 | -0.28 [-0.37, -0.18] (1.9x) | +0.35 [+0.22, +0.48] (2.2x) | +0.18 [+0.07, +0.29] (1.5x) | +0.63 [+0.51, +0.75] (4.3x) |
| 20 | -0.33 [-0.43, -0.23] (2.1x) | +0.35 [+0.21, +0.48] (2.2x) | +0.17 [+0.06, +0.29] (1.5x) | +0.68 [+0.54, +0.81] (4.7x) |
| 24 | -0.29 [-0.38, -0.20] (2.0x) | +0.40 [+0.27, +0.53] (2.5x) | +0.20 [+0.09, +0.31] (1.6x) | +0.69 [+0.56, +0.82] (5.0x) |

Median wall-clock per run on the runner (loaded, so only a rough guide): dimscaled_r16 628 s, dimscaled 348 s, old 344 s.

## The 20-input Manu (first session, 24 seeds, budget 2240)

**Score: `regret_best_observed`.** Geometric-mean final regret (seeds):

- runner old 3.02e-03 (16), runner dimscaled 2.87e-03 (24), runner dimscaled_r16 4.94e-04 (21), ORC MAP 5.51e-03 (24), ORC SAAS (a) 6.89e-04 (24), ORC median model (d) 6.67e-04 (24)

| first - second | on the seeds both have |
|---|---|
| runner old - ORC MAP | -0.18 [-0.73, +0.34], p 0.552, first better on 8 of 16 (1.5x) |
| runner dimscaled - runner old | -0.25 [-0.91, +0.43], p 0.501, first better on 9 of 16 (1.8x) |
| runner dimscaled - ORC MAP | -0.28 [-0.76, +0.20], p 0.273, first better on 16 of 24 (1.9x) |
| runner dimscaled - ORC SAAS (a) | +0.62 [+0.02, +1.25], p 0.065, first better on 10 of 24 (4.2x) |
| runner dimscaled - ORC median model (d) | +0.63 [+0.09, +1.17], p 0.036, first better on 5 of 24 (4.3x) |
| ORC MAP - ORC SAAS (a) | +0.90 [+0.27, +1.58], p 0.012, first better on 8 of 24 (8.0x) |
| runner dimscaled_r16 - runner dimscaled | -0.92 [-1.39, -0.48], p 0.001, first better on 14 of 21 (8.3x) |
| runner dimscaled_r16 - ORC SAAS (a) | -0.26 [-0.97, +0.47], p 0.494, first better on 13 of 21 (1.8x) |

Runs that end stuck (final regret above 0.01): runner old 7 of 16, runner dimscaled 10 of 24, runner dimscaled_r16 6 of 21, ORC MAP 10 of 24, ORC SAAS (a) 3 of 24, ORC median model (d) 4 of 24.

**Calibration, step by step.** The runner's `old` rerun has ORC's recorded regrets at every step on 0 of 16 seeds. First step at which they differ, by seed: 0: 1, 1: 1, 2: 1, 3: 1, 4: 1, 5: 1, 6: 1, 7: 1, 8: 2, 9: 1, 10: 1, 11: 3, 12: 2, 13: 2, 14: 1, 15: 1.

**Along the run** (`regret_best_observed`, the 24 seeds `dimscaled` has; d as above, with its factor):

| evaluations after the design | dimscaled - ORC MAP | dimscaled - ORC SAAS (a) | dimscaled - ORC (d) | ORC MAP - ORC SAAS (a) |
|---|---|---|---|---|
| 4 | -0.24 [-0.50, -0.03] (1.7x) | +0.07 [-0.23, +0.32] (1.2x) | +0.13 [-0.17, +0.38] (1.3x) | +0.30 [+0.09, +0.56] (2.0x) |
| 8 | -0.54 [-0.93, -0.19] (3.5x) | -0.30 [-0.68, +0.06] (2.0x) | -0.30 [-0.66, +0.03] (2.0x) | +0.25 [-0.11, +0.65] (1.8x) |
| 12 | -0.45 [-0.94, +0.02] (2.8x) | -0.21 [-0.55, +0.13] (1.6x) | -0.12 [-0.54, +0.28] (1.3x) | +0.24 [-0.31, +0.76] (1.7x) |
| 16 | -0.40 [-0.86, +0.06] (2.5x) | -0.11 [-0.56, +0.33] (1.3x) | +0.04 [-0.49, +0.55] (1.1x) | +0.28 [-0.30, +0.85] (1.9x) |
| 20 | -0.19 [-0.65, +0.26] (1.5x) | +0.22 [-0.26, +0.72] (1.7x) | +0.53 [+0.02, +1.01] (3.4x) | +0.41 [-0.16, +0.96] (2.6x) |
| 24 | -0.28 [-0.75, +0.20] (1.9x) | +0.62 [+0.02, +1.25] (4.2x) | +0.63 [+0.08, +1.16] (4.3x) | +0.90 [+0.27, +1.56] (8.0x) |

Median wall-clock per run on the runner (loaded, so only a rough guide): dimscaled_r16 186 s, dimscaled 97 s, old 131 s.

## pKGFN on the 20-input Manu (first session, 24 seeds, the recommendation at cost 2240)

Scored as published: `orc/pkgfn_rec.py`'s refined recommendation at the last state with cost <= 2240.

- runner old 4.57e-03 (4), runner dimscaled 4.21e-04 (24), ORC MAP 5.58e-03 (24), ORC SAAS (a) 3.54e-04 (24), ORC median model (d) 4.10e-04 (24)

The runner's `old` reruns equal ORC's committed MAP run on 4 of 4 seeds (the regret at 2240 agrees to nine digits), so this arm reproduces across machines and `dimscaled` is compared with ORC's arms directly.

| first - second | on the seeds both have |
|---|---|
| runner dimscaled - ORC MAP | -1.12 [-1.53, -0.73], p 0.000, first better on 23 of 24 (13.3x) |
| runner dimscaled - ORC SAAS (a) | +0.07 [-0.04, +0.20], p 0.248, first better on 6 of 24 (1.2x) |
| runner dimscaled - ORC median model (d) | +0.01 [-0.10, +0.15], p 0.872, first better on 9 of 24 (1.0x) |
| ORC MAP - ORC SAAS (a) | +1.20 [+0.81, +1.58], p 0.000, first better on 1 of 24 (15.8x) |

**By cost** (the 24 seeds `dimscaled` has; geometric-mean regret, and d with its factor):

| cost | dimscaled | ORC MAP | ORC SAAS (a) | dimscaled - ORC MAP | dimscaled - ORC SAAS (a) | dimscaled - ORC (d) | ORC MAP - ORC SAAS (a) |
|---|---|---|---|---|---|---|---|
| 840 | 8.97e-02 | 2.11e-01 | 3.84e-03 | -0.37 [-0.70, -0.08] (2.4x) | +1.37 [+0.98, +1.76] (23.4x) | +0.37 [+0.03, +0.74] (2.3x) | +1.74 [+1.38, +2.06] (55.1x) |
| 1120 | 5.84e-03 | 1.45e-01 | 6.53e-04 | -1.39 [-1.79, -0.97] (24.8x) | +0.95 [+0.60, +1.32] (8.9x) | +0.84 [+0.45, +1.25] (7.0x) | +2.35 [+2.18, +2.51] (221.7x) |
| 1400 | 8.52e-04 | 9.14e-02 | 4.88e-04 | -2.03 [-2.24, -1.83] (107.3x) | +0.24 [+0.04, +0.46] (1.7x) | +0.20 [-0.01, +0.44] (1.6x) | +2.27 [+2.12, +2.43] (187.2x) |
| 1680 | 5.28e-04 | 4.54e-02 | 4.19e-04 | -1.93 [-2.17, -1.69] (86.0x) | +0.10 [-0.01, +0.22] (1.3x) | +0.04 [-0.04, +0.11] (1.1x) | +2.04 [+1.81, +2.25] (108.4x) |
| 1960 | 4.77e-04 | 2.14e-02 | 3.89e-04 | -1.65 [-1.95, -1.34] (44.8x) | +0.09 [-0.01, +0.21] (1.2x) | +0.02 [-0.06, +0.12] (1.0x) | +1.74 [+1.44, +2.02] (54.9x) |
| 2240 | 4.21e-04 | 5.58e-03 | 3.54e-04 | -1.12 [-1.53, -0.73] (13.3x) | +0.07 [-0.05, +0.19] (1.2x) | +0.01 [-0.10, +0.15] (1.0x) | +1.20 [+0.82, +1.58] (15.8x) |

