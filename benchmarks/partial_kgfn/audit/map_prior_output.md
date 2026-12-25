# The MAP baseline with BoTorch's current default prior

Written by `audit/map_prior_analysis.py` from reruns on the audit's runner (`map_prior_rerun.py`).
`old` is the repo's `fit_map_node` unchanged (Gamma(3, 6) lengthscale prior, as before BoTorch 0.12);
`dimscaled` is the same Matern-5/2 ARD kernel with BoTorch 0.17.2's default priors; `dimscaled_r16` is
`dimscaled` with 16 restarts from 512 raw samples in the acquisition search instead of 4 from 128. ORC arms are the
committed runs. d = log10 regret (first) - log10 regret (second) at the end of the run, paired by seed;
mean [95% bootstrap interval], sign-flip p. Regrets floored at 1e-6 as in the published analysis.

## The LPBF network (item C, 48 seeds, 24 evaluations after 16)

**Score: `regret_best_observed`.** Geometric-mean final regret (seeds):

- runner dimscaled 4.80e-03 (16), ORC MAP 9.80e-03 (48), ORC SAAS (a) 1.98e-03 (48), ORC median model (d) 3.13e-03 (48)

| first - second | on the seeds both have |
|---|---|
| runner dimscaled - ORC MAP | -0.30 [-0.45, -0.15], p 0.003, first better on 13 of 16 (2.0x) |
| runner dimscaled - ORC SAAS (a) | +0.35 [+0.17, +0.54], p 0.002, first better on 3 of 16 (2.2x) |
| runner dimscaled - ORC median model (d) | +0.10 [-0.06, +0.26], p 0.259, first better on 5 of 16 (1.3x) |
| ORC MAP - ORC SAAS (a) | +0.69 [+0.56, +0.82], p 0.000, first better on 4 of 48 (5.0x) |

**Score: `regret_recommended`.** Geometric-mean final regret (seeds):

- runner dimscaled 1.44e-02 (16), ORC MAP 1.78e-02 (48), ORC SAAS (a) 4.66e-03 (48), ORC median model (d) 8.32e-03 (48)

| first - second | on the seeds both have |
|---|---|
| runner dimscaled - ORC MAP | -0.05 [-0.34, +0.22], p 0.738, first better on 8 of 16 (1.1x) |
| runner dimscaled - ORC SAAS (a) | +0.47 [+0.09, +0.84], p 0.032, first better on 4 of 16 (3.0x) |
| runner dimscaled - ORC median model (d) | +0.31 [+0.01, +0.61], p 0.067, first better on 4 of 16 (2.0x) |
| ORC MAP - ORC SAAS (a) | +0.58 [+0.39, +0.77], p 0.000, first better on 9 of 48 (3.8x) |

Median wall-clock per run on the runner (loaded, so only a rough guide): dimscaled 281 s.

## The 20-input Manu (first session, 24 seeds, budget 2240)

**Score: `regret_best_observed`.** Geometric-mean final regret (seeds):

- runner dimscaled 2.87e-03 (24), ORC MAP 5.51e-03 (24), ORC SAAS (a) 6.89e-04 (24), ORC median model (d) 6.67e-04 (24)

| first - second | on the seeds both have |
|---|---|
| runner dimscaled - ORC MAP | -0.28 [-0.76, +0.21], p 0.273, first better on 16 of 24 (1.9x) |
| runner dimscaled - ORC SAAS (a) | +0.62 [+0.02, +1.26], p 0.067, first better on 10 of 24 (4.2x) |
| runner dimscaled - ORC median model (d) | +0.63 [+0.08, +1.17], p 0.036, first better on 5 of 24 (4.3x) |
| ORC MAP - ORC SAAS (a) | +0.90 [+0.25, +1.56], p 0.013, first better on 8 of 24 (8.0x) |

Runs that end stuck (final regret above 0.01): runner dimscaled 10 of 24, ORC MAP 10 of 24, ORC SAAS (a) 3 of 24, ORC median model (d) 4 of 24.

Median wall-clock per run on the runner (loaded, so only a rough guide): dimscaled 97 s.

