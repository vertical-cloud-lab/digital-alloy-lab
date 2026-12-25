# The MAP baseline with BoTorch's current default prior

Written by `audit/map_prior_analysis.py` from reruns on the audit's runner (`map_prior_rerun.py`).
`old` is the repo's `fit_map_node` unchanged (Gamma(3, 6) lengthscale prior, as before BoTorch 0.12);
`dimscaled` is the same Matern-5/2 ARD kernel with BoTorch 0.17.2's default priors; `dimscaled_r16` is
`dimscaled` with 16 restarts from 512 raw samples in the acquisition search instead of 4 from 128. ORC arms are the
committed runs. d = log10 regret (first) - log10 regret (second) at the end of the run, paired by seed;
mean [95% bootstrap interval], sign-flip p. Regrets floored at 1e-6 as in the published analysis.

## The LPBF network (item C, 48 seeds, 24 evaluations after 16)

**Score: `regret_best_observed`.** Geometric-mean final regret (seeds):

- runner dimscaled 4.85e-03 (10), ORC MAP 9.80e-03 (48), ORC SAAS (a) 1.98e-03 (48), ORC median model (d) 3.13e-03 (48)

| first - second | on the seeds both have |
|---|---|
| runner dimscaled - ORC MAP | -0.33 [-0.52, -0.14], p 0.014, first better on 9 of 10 (2.1x) |
| runner dimscaled - ORC SAAS (a) | +0.24 [+0.04, +0.44], p 0.059, first better on 3 of 10 (1.8x) |
| runner dimscaled - ORC median model (d) | +0.14 [-0.10, +0.36], p 0.292, first better on 4 of 10 (1.4x) |
| ORC MAP - ORC SAAS (a) | +0.69 [+0.57, +0.82], p 0.000, first better on 4 of 48 (5.0x) |

**Score: `regret_recommended`.** Geometric-mean final regret (seeds):

- runner dimscaled 1.08e-02 (10), ORC MAP 1.78e-02 (48), ORC SAAS (a) 4.66e-03 (48), ORC median model (d) 8.32e-03 (48)

| first - second | on the seeds both have |
|---|---|
| runner dimscaled - ORC MAP | -0.17 [-0.55, +0.17], p 0.428, first better on 6 of 10 (1.5x) |
| runner dimscaled - ORC SAAS (a) | +0.25 [-0.24, +0.68], p 0.316, first better on 3 of 10 (1.8x) |
| runner dimscaled - ORC median model (d) | +0.15 [-0.25, +0.57], p 0.541, first better on 4 of 10 (1.4x) |
| ORC MAP - ORC SAAS (a) | +0.58 [+0.39, +0.77], p 0.000, first better on 9 of 48 (3.8x) |

Median wall-clock per run on the runner (loaded, so only a rough guide): dimscaled 246 s.

## The 20-input Manu (first session, 24 seeds, budget 2240)

**Score: `regret_best_observed`.** Geometric-mean final regret (seeds):

- runner dimscaled 1.39e-03 (15), ORC MAP 5.51e-03 (24), ORC SAAS (a) 6.89e-04 (24), ORC median model (d) 6.67e-04 (24)

| first - second | on the seeds both have |
|---|---|
| runner dimscaled - ORC MAP | -0.62 [-1.13, -0.14], p 0.031, first better on 12 of 15 (4.1x) |
| runner dimscaled - ORC SAAS (a) | +0.32 [-0.45, +1.18], p 0.487, first better on 7 of 15 (2.1x) |
| runner dimscaled - ORC median model (d) | +0.18 [-0.51, +0.81], p 0.618, first better on 5 of 15 (1.5x) |
| ORC MAP - ORC SAAS (a) | +0.90 [+0.26, +1.56], p 0.013, first better on 8 of 24 (8.0x) |

Runs that end stuck (final regret above 0.01): runner dimscaled 4 of 15, ORC MAP 10 of 24, ORC SAAS (a) 3 of 24, ORC median model (d) 4 of 24.

Median wall-clock per run on the runner (loaded, so only a rough guide): dimscaled 87 s.

