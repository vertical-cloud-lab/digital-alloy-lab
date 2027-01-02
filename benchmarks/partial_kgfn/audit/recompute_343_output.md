# Issue 343 / PR 381 headline numbers, recomputed from the raw per-seed files

Written by `audit/recompute_343.py`, which imports none of the repo's analysis scripts. d = log10 regret (first arm) - log10 regret (second arm), paired by seed at the full budget; negative favors the first arm. EIFN regret is `regret_best_observed` of the last history record unless the row names another field; pKGFN regret is `regret` of the `pkgfn_rec` checkpoint at cost target 2240.

- **Published rule** columns reproduce the published statistic: regrets floored at 1e-06 before the log, percentile bootstrap with the published 2000 resamples (`default_rng(343)`), and a two-sided sign-flip p (200000 sign vectors here, 10^6 published).
- **Raw** columns use the regrets as recorded (no floor), a percentile bootstrap of 20000 resamples and the same sign-flip test, both from `default_rng(20261225)`.

## Summary

66 published comparisons checked; 0 do not reproduce under the published rule:

- none

22 of the published comparisons have at least one final regret below the 1e-6 floor (all on Manu; none on the LPBF network). Comparisons where the floor moves the mean by 0.02 or more, or moves the interval across 0:

- EIFN, (d) - (a), Manu, seeds 0-23 (as published): floored -0.00 [-0.31, +0.30], p = 0.976; raw -0.03 [-0.34, +0.29], p = 0.861; values below the floor: 2 + 0
- MC pending - fantasy (fitted noise), local starts, q = 2: floored -0.12 [-0.44, +0.20], p = 0.459; raw -0.17 [-0.53, +0.17], p = 0.356; values below the floor: 4 + 1
- MC pending - exact fantasy, q = 2: floored -0.23 [-0.59, +0.12], p = 0.211; raw -0.25 [-0.64, +0.12], p = 0.211; values below the floor: 4 + 1
- exact fantasy - fitted-noise fantasy, q = 2: floored +0.11 [-0.10, +0.33], p = 0.376; raw +0.09 [-0.15, +0.33], p = 0.502; values below the floor: 1 + 1
- sample_around_best - local starts, q = 2: floored -0.31 [-0.62, -0.06], p = 0.025; raw -0.27 [-0.59, +0.04], p = 0.092; values below the floor: 1 + 4 **(interval crosses 0)**
- sample_around_best - local starts, q = 4: floored -0.27 [-0.54, +0.01], p = 0.063; raw -0.27 [-0.56, -0.00], p = 0.062; values below the floor: 2 + 1 **(interval crosses 0)**
- sample_around_best - default starts, q = 1 ('2.1x'): floored -0.33 [-0.59, -0.07], p = 0.017; raw -0.35 [-0.62, -0.09], p = 0.013; values below the floor: 2 + 0
- sample_around_best - local starts for every point (--local-first), q = 1: floored -0.35 [-0.66, -0.03], p = 0.035; raw -0.37 [-0.70, -0.07], p = 0.026; values below the floor: 2 + 1

## Third session C: the LPBF network (48 seeds, cost 42,040)

| comparison | published | published rule: mean d [95% CI], p | reproduces? | raw: mean d [95% CI], p | n | geometric means, raw (ratio) |
|---|---|---|---|---|---|---|
| (a) - (d), q = 1, best evaluated point by its noiseless value | -0.20 [-0.32, -0.09], p 0.002 | -0.20 [-0.32, -0.09], 0.002 | reproduced | -0.20 [-0.32, -0.08], 0.002 | 48 | 1.98e-03 / 3.13e-03 (0.63x) |
| (a) - (d), q = 1, the model's recommendation | -0.25 [-0.46, -0.06], p 0.018 | -0.25 [-0.46, -0.06], 0.018 | reproduced | -0.25 [-0.45, -0.05], 0.018 | 48 | 4.66e-03 / 8.32e-03 (0.56x) |
| (a) - (d), q = 1, point with the best noisy observation | not published | -0.20 [-0.41, -0.00], 0.053 | not published | -0.20 [-0.40, -0.00], 0.052 | 48 | 1.22e-02 / 1.95e-02 (0.63x) |
| (a) - MAP, q = 1, best evaluated point by its noiseless value | -0.69 [-0.82, -0.56], p < 0.001 | -0.69 [-0.82, -0.56], < 0.001 | reproduced | -0.69 [-0.82, -0.57], < 0.001 | 48 | 1.98e-03 / 9.80e-03 (0.20x) |
| (a) - MAP, q = 1, the model's recommendation | -0.58 [-0.79, -0.39], p < 0.001 | -0.58 [-0.79, -0.39], < 0.001 | reproduced | -0.58 [-0.77, -0.40], < 0.001 | 48 | 4.66e-03 / 1.78e-02 (0.26x) |
| (a) - MAP, q = 1, point with the best noisy observation | not published | -0.28 [-0.46, -0.12], 0.002 | not published | -0.28 [-0.45, -0.11], 0.002 | 48 | 1.22e-02 / 2.35e-02 (0.52x) |
| (d) - MAP, q = 1, best evaluated point by its noiseless value | -0.50 [-0.61, -0.37], p < 0.001 | -0.50 [-0.61, -0.37], < 0.001 | reproduced | -0.50 [-0.61, -0.37], < 0.001 | 48 | 3.13e-03 / 9.80e-03 (0.32x) |
| within (a): best noisy observation - recommendation ('2.6x', PR 381 item 6) | not published | +0.42 [+0.24, +0.63], < 0.001 | not published | +0.42 [+0.24, +0.60], < 0.001 | 48 | 1.22e-02 / 4.66e-03 (2.62x) |
| within (a): recommendation - best evaluated point by its noiseless value | not published | +0.37 [+0.26, +0.50], < 0.001 | not published | +0.37 [+0.25, +0.50], < 0.001 | 48 | 4.66e-03 / 1.98e-03 (2.36x) |
| MC pending - fantasy (fitted noise), q = 2, best evaluated point | +0.05 [-0.07, +0.18], p 0.427 | +0.05 [-0.07, +0.18], 0.425 | reproduced | +0.05 [-0.07, +0.18], 0.426 | 48 | 2.32e-03 / 2.06e-03 (1.13x) |
| MC pending - fantasy (fitted noise), q = 2, recommendation | -0.03 [-0.17, +0.12], p 0.718 | -0.03 [-0.17, +0.12], 0.718 | reproduced | -0.03 [-0.18, +0.12], 0.718 | 48 | 6.63e-03 / 7.08e-03 (0.94x) |
| MC pending - fantasy (fitted noise), q = 4, best evaluated point | -0.17 [-0.33, -0.03], p 0.028 | -0.17 [-0.33, -0.03], 0.028 | reproduced | -0.17 [-0.32, -0.03], 0.027 | 48 | 1.99e-03 / 2.94e-03 (0.68x) |
| MC pending - fantasy (fitted noise), q = 4, recommendation | -0.18 [-0.35, -0.04], p 0.030 | -0.18 [-0.35, -0.04], 0.029 | reproduced | -0.18 [-0.35, -0.03], 0.029 | 48 | 4.23e-03 / 6.45e-03 (0.66x) |
| MC pending - fantasy (fitted noise), q = 8, best evaluated point | -0.00 [-0.13, +0.14], p 0.960 | -0.00 [-0.13, +0.14], 0.959 | reproduced | -0.00 [-0.13, +0.14], 0.959 | 48 | 2.89e-03 / 2.92e-03 (0.99x) |
| MC pending - fantasy (fitted noise), q = 8, recommendation | -0.01 [-0.19, +0.16], p 0.944 | -0.01 [-0.19, +0.16], 0.945 | reproduced | -0.01 [-0.18, +0.17], 0.945 | 48 | 5.92e-03 / 6.01e-03 (0.99x) |

Other tests and robustness (raw regrets):

| comparison | t p | Wilcoxon p | sign-test p | first better / second better (ties) | median d | medians (ratio) | arithmetic means (ratio) | BCa 95% CI | 3 most extreme seeds (seed: d) | mean d (t p) without the 1 / 2 / 3 seeds most favorable to the effect | mean d (t p) floored at 1e-5 / 1e-4 [values below, first + second] |
|---|---|---|---|---|---|---|---|---|---|---|---|
| (a) - (d), q = 1, best evaluated point by its noiseless value | 0.002 | 0.003 | 0.013 | 33 / 15 (0) | -0.17 | 2.38e-03 / 2.91e-03 (0.82x) | 2.72e-03 / 4.04e-03 (0.67x) | [-0.32, -0.08] | 43: -1.00, 5: -0.97, 8: -0.97 | -0.18 (0.003) / -0.17 (0.006) / -0.15 (0.011) | -0.20 (0.002) [0+0] / -0.20 (0.002) [0+0] |
| (a) - (d), q = 1, the model's recommendation | 0.019 | 0.037 | 0.193 | 29 / 19 (0) | -0.16 | 4.07e-03 / 9.78e-03 (0.42x) | 8.36e-03 / 1.38e-02 (0.61x) | [-0.46, -0.06] | 8: -2.10, 40: -1.34, 36: -1.28 | -0.21 (0.034) / -0.19 (0.058) / -0.16 (0.093) | -0.25 (0.019) [0+0] / -0.25 (0.019) [0+0] |
| (a) - (d), q = 1, point with the best noisy observation | 0.052 | 0.042 | 0.013 | 33 / 15 (0) | -0.30 | 1.48e-02 / 2.50e-02 (0.59x) | 2.13e-02 / 2.97e-02 (0.72x) | [-0.40, +0.00] | 34: -1.61, 29: -1.52, 18: -1.51 | -0.17 (0.089) / -0.14 (0.146) / -0.11 (0.236) | -0.20 (0.052) [0+0] / -0.20 (0.052) [0+0] |
| (a) - MAP, q = 1, best evaluated point by its noiseless value | < 0.001 | < 0.001 | < 0.001 | 44 / 4 (0) | -0.78 | 2.38e-03 / 9.75e-03 (0.24x) | 2.72e-03 / 1.23e-02 (0.22x) | [-0.82, -0.56] | 8: -1.70, 4: -1.41, 16: -1.38 | -0.67 (< 0.001) / -0.66 (< 0.001) / -0.64 (< 0.001) | -0.69 (< 0.001) [0+0] / -0.69 (< 0.001) [0+0] |
| (a) - MAP, q = 1, the model's recommendation | < 0.001 | < 0.001 | < 0.001 | 39 / 9 (0) | -0.58 | 4.07e-03 / 2.16e-02 (0.19x) | 8.36e-03 / 2.44e-02 (0.34x) | [-0.78, -0.39] | 8: -2.37, 5: -1.89, 16: -1.69 | -0.54 (< 0.001) / -0.51 (< 0.001) / -0.49 (< 0.001) | -0.58 (< 0.001) [0+0] / -0.58 (< 0.001) [0+0] |
| (a) - MAP, q = 1, point with the best noisy observation | 0.003 | 0.003 | 0.013 | 33 / 15 (0) | -0.20 | 1.48e-02 / 2.77e-02 (0.53x) | 2.13e-02 / 3.39e-02 (0.63x) | [-0.46, -0.12] | 22: -1.90, 16: -1.69, 26: -1.37 | -0.25 (0.005) / -0.22 (0.009) / -0.19 (0.016) | -0.28 (0.003) [0+0] / -0.28 (0.003) [0+0] |
| (d) - MAP, q = 1, best evaluated point by its noiseless value | < 0.001 | < 0.001 | < 0.001 | 42 / 6 (0) | -0.45 | 2.91e-03 / 9.75e-03 (0.30x) | 4.04e-03 / 1.23e-02 (0.33x) | [-0.61, -0.37] | 37: -1.55, 24: -1.22, 32: -1.12 | -0.47 (< 0.001) / -0.46 (< 0.001) / -0.44 (< 0.001) | -0.50 (< 0.001) [0+0] / -0.50 (< 0.001) [0+0] |
| within (a): best noisy observation - recommendation ('2.6x', PR 381 item 6) | < 0.001 | < 0.001 | < 0.001 | 7 / 33 (8) | +0.41 | 1.48e-02 / 4.07e-03 (3.63x) | 2.13e-02 / 8.36e-03 (2.54x) | [+0.23, +0.61] | 8: +2.02, 5: +1.70, 40: +1.63 | +0.38 (< 0.001) / +0.36 (< 0.001) / +0.33 (< 0.001) | +0.42 (< 0.001) [0+0] / +0.42 (< 0.001) [0+0] |
| within (a): recommendation - best evaluated point by its noiseless value | < 0.001 | < 0.001 | < 0.001 | 0 / 32 (16) | +0.18 | 4.07e-03 / 2.38e-03 (1.71x) | 8.36e-03 / 2.72e-03 (3.08x) | [+0.26, +0.51] | 9: +1.51, 22: +1.47, 33: +1.18 | +0.35 (< 0.001) / +0.32 (< 0.001) / +0.30 (< 0.001) | +0.37 (< 0.001) [0+0] / +0.37 (< 0.001) [0+0] |
| MC pending - fantasy (fitted noise), q = 2, best evaluated point | 0.423 | 0.840 | 0.883 | 24 / 22 (2) | -0.01 | 2.31e-03 / 2.29e-03 (1.01x) | 2.93e-03 / 3.11e-03 (0.94x) | [-0.06, +0.19] | 47: +1.41, 24: +1.20, 27: +0.93 | +0.02 (0.696) / -0.00 (0.963) / -0.02 (0.652) | +0.05 (0.423) [0+0] / +0.05 (0.441) [0+2] |
| MC pending - fantasy (fitted noise), q = 2, recommendation | 0.719 | 0.780 | 0.665 | 26 / 22 (0) | -0.06 | 6.91e-03 / 8.46e-03 (0.82x) | 9.84e-03 / 1.00e-02 (0.98x) | [-0.17, +0.13] | 40: -1.15, 3: +1.03, 7: +1.03 | -0.00 (0.957) / +0.02 (0.825) / +0.04 (0.613) | -0.03 (0.719) [0+0] / -0.03 (0.719) [0+0] |
| MC pending - fantasy (fitted noise), q = 4, best evaluated point | 0.030 | 0.050 | 0.184 | 28 / 18 (2) | -0.07 | 2.31e-03 / 2.96e-03 (0.78x) | 3.15e-03 / 3.67e-03 (0.86x) | [-0.33, -0.04] | 38: -1.88, 8: -1.37, 9: -1.13 | -0.13 (0.055) / -0.11 (0.101) / -0.08 (0.175) | -0.17 (0.030) [0+0] / -0.17 (0.029) [1+0] |
| MC pending - fantasy (fitted noise), q = 4, recommendation | 0.031 | 0.061 | 0.193 | 29 / 19 (0) | -0.09 | 4.62e-03 / 6.56e-03 (0.70x) | 7.60e-03 / 9.06e-03 (0.84x) | [-0.36, -0.04] | 38: -1.88, 8: -1.63, 32: -1.46 | -0.15 (0.058) / -0.12 (0.107) / -0.09 (0.195) | -0.18 (0.031) [0+0] / -0.18 (0.031) [1+0] |
| MC pending - fantasy (fitted noise), q = 8, best evaluated point | 0.958 | 0.575 | 1.000 | 24 / 23 (1) | -0.02 | 3.30e-03 / 3.19e-03 (1.03x) | 3.80e-03 / 4.44e-03 (0.86x) | [-0.12, +0.15] | 0: +2.02, 10: -1.04, 39: -0.82 | +0.02 (0.790) / +0.04 (0.590) / +0.05 (0.410) | -0.00 (0.958) [0+0] / -0.01 (0.905) [0+1] |
| MC pending - fantasy (fitted noise), q = 8, recommendation | 0.944 | 0.943 | 0.461 | 26 / 20 (2) | -0.07 | 6.71e-03 / 5.19e-03 (1.29x) | 9.33e-03 / 9.79e-03 (0.95x) | [-0.18, +0.17] | 10: -1.46, 32: -1.20, 22: +1.15 | +0.02 (0.777) / +0.05 (0.545) / +0.08 (0.349) | -0.01 (0.944) [0+0] / -0.01 (0.944) [0+0] |

Pairing (does each seed start both arms from the same state and stop at the same cost?):

| comparison | same seed set | seeds with the same start record (to 1e-9) | seeds with identical final cost | final cost, first arm (min-max) | second arm |
|---|---|---|---|---|---|
| (a) - (d), q = 1, best evaluated point by its noiseless value | yes | 48 of 48 | 48 of 48 | 42040-42040 | 42040-42040 |
| (a) - (d), q = 1, the model's recommendation | yes | 48 of 48 | 48 of 48 | 42040-42040 | 42040-42040 |
| (a) - (d), q = 1, point with the best noisy observation | yes | 48 of 48 | 48 of 48 | 42040-42040 | 42040-42040 |
| (a) - MAP, q = 1, best evaluated point by its noiseless value | yes | 48 of 48 | 48 of 48 | 42040-42040 | 42040-42040 |
| (a) - MAP, q = 1, the model's recommendation | yes | 48 of 48 | 48 of 48 | 42040-42040 | 42040-42040 |
| (a) - MAP, q = 1, point with the best noisy observation | yes | 48 of 48 | 48 of 48 | 42040-42040 | 42040-42040 |
| (d) - MAP, q = 1, best evaluated point by its noiseless value | yes | 48 of 48 | 48 of 48 | 42040-42040 | 42040-42040 |
| within (a): best noisy observation - recommendation ('2.6x', PR 381 item 6) | yes | 48 of 48 | 48 of 48 | 42040-42040 | 42040-42040 |
| within (a): recommendation - best evaluated point by its noiseless value | yes | 48 of 48 | 48 of 48 | 42040-42040 | 42040-42040 |
| MC pending - fantasy (fitted noise), q = 2, best evaluated point | yes | 48 of 48 | 48 of 48 | 42040-42040 | 42040-42040 |
| MC pending - fantasy (fitted noise), q = 2, recommendation | yes | 48 of 48 | 48 of 48 | 42040-42040 | 42040-42040 |
| MC pending - fantasy (fitted noise), q = 4, best evaluated point | yes | 48 of 48 | 48 of 48 | 42040-42040 | 42040-42040 |
| MC pending - fantasy (fitted noise), q = 4, recommendation | yes | 48 of 48 | 48 of 48 | 42040-42040 | 42040-42040 |
| MC pending - fantasy (fitted noise), q = 8, best evaluated point | yes | 48 of 48 | 48 of 48 | 42040-42040 | 42040-42040 |
| MC pending - fantasy (fitted noise), q = 8, recommendation | yes | 48 of 48 | 48 of 48 | 42040-42040 | 42040-42040 |

## SAAS against MAP and the options (b)-(d), first session, q = 1

| comparison | published | published rule: mean d [95% CI], p | reproduces? | raw: mean d [95% CI], p | n | geometric means, raw (ratio) |
|---|---|---|---|---|---|---|
| EIFN, MAP - (a), 20-input Manu ('8x') | +0.90 [+0.28, +1.54] | +0.90 [+0.28, +1.54], 0.014 | reproduced | +0.91 [+0.26, +1.57], 0.013 | 24 | 5.51e-03 / 6.84e-04 (8.05x) |
| pKGFN, MAP - (a), 20-input Manu ('16x') | +1.20 [+0.82, +1.59] | +1.20 [+0.82, +1.59], < 0.001 | reproduced | +1.20 [+0.82, +1.59], < 0.001 | 24 | 5.58e-03 / 3.54e-04 (15.75x) |
| EIFN, (d) - (a), 20-input Manu | -0.01 [-0.47, +0.46] | -0.01 [-0.47, +0.46], 0.955 | reproduced | -0.01 [-0.48, +0.46], 0.966 | 24 | 6.67e-04 / 6.84e-04 (0.98x) |
| pKGFN, (d) - (a), 20-input Manu | +0.06 [-0.07, +0.19] | +0.06 [-0.07, +0.19], 0.372 | reproduced | +0.06 [-0.07, +0.19], 0.372 | 24 | 4.10e-04 / 3.54e-04 (1.16x) |
| EIFN, MAP - (a), Manu, seeds 0-23 (as published) | +0.04 [-0.37, +0.47] | +0.04 [-0.37, +0.47], 0.863 | reproduced | +0.04 [-0.36, +0.46], 0.865 | 24 | 2.30e-05 / 2.11e-05 (1.09x) |
| EIFN, MAP - (a), Manu, all 48 seeds on file | not published | +0.00 [-0.34, +0.38], 0.987 | not published | -0.02 [-0.37, +0.35], 0.935 | 48 | 2.75e-05 / 2.85e-05 (0.96x) |
| EIFN, (d) - (a), Manu, seeds 0-23 (as published) | -0.00 [-0.31, +0.30] | -0.00 [-0.31, +0.30], 0.976 | reproduced | -0.03 [-0.34, +0.29], 0.861 | 24 | 1.97e-05 / 2.11e-05 (0.94x) |
| EIFN, (b) - (a), Manu, seeds 0-23 ('2-3x') | +0.46 [+0.15, +0.81] | +0.46 [+0.15, +0.81], 0.006 | reproduced | +0.46 [+0.17, +0.81], 0.006 | 24 | 6.14e-05 / 2.11e-05 (2.91x) |
| EIFN, (c) - (a), Manu, seeds 0-23 ('2-3x') | +0.30 [+0.05, +0.55] | +0.30 [+0.05, +0.55], 0.037 | reproduced | +0.30 [+0.05, +0.57], 0.037 | 24 | 4.20e-05 / 2.11e-05 (1.99x) |
| pKGFN, MAP - (a), Manu | +0.24 [+0.07, +0.44] | +0.24 [+0.07, +0.44], 0.009 | reproduced | +0.24 [+0.07, +0.43], 0.009 | 48 | 6.26e-04 / 3.57e-04 (1.76x) |
| pKGFN, (d) - (a), Manu | +0.03 [-0.04, +0.12] | +0.03 [-0.04, +0.12], 0.469 | reproduced | +0.03 [-0.04, +0.11], 0.470 | 48 | 3.84e-04 / 3.57e-04 (1.08x) |

Other tests and robustness (raw regrets):

| comparison | t p | Wilcoxon p | sign-test p | first better / second better (ties) | median d | medians (ratio) | arithmetic means (ratio) | BCa 95% CI | 3 most extreme seeds (seed: d) | mean d (t p) without the 1 / 2 / 3 seeds most favorable to the effect | mean d (t p) floored at 1e-5 / 1e-4 [values below, first + second] |
|---|---|---|---|---|---|---|---|---|---|---|---|
| EIFN, MAP - (a), 20-input Manu ('8x') | 0.014 | 0.019 | 0.152 | 8 / 16 (0) | +1.00 | 7.50e-03 / 5.73e-04 (13.08x) | 5.23e-02 / 1.82e-02 (2.87x) | [+0.27, +1.58] | 5: +5.18, 4: +2.40, 12: +2.39 | +0.72 (0.024) / +0.64 (0.044) / +0.56 (0.079) | +0.86 (0.012) [0+1] / +0.81 (0.010) [4+5] |
| pKGFN, MAP - (a), 20-input Manu ('16x') | < 0.001 | < 0.001 | < 0.001 | 1 / 23 (0) | +0.95 | 2.31e-03 / 5.14e-04 (4.49x) | 3.78e-02 / 3.98e-04 (94.97x) | [+0.83, +1.59] | 19: +2.80, 15: +2.57, 1: +2.50 | +1.13 (< 0.001) / +1.06 (< 0.001) / +0.99 (< 0.001) | +1.20 (< 0.001) [0+0] / +1.19 (< 0.001) [0+1] |
| EIFN, (d) - (a), 20-input Manu | 0.965 | 0.747 | 0.541 | 14 / 10 (0) | -0.03 | 5.21e-04 / 5.73e-04 (0.91x) | 1.92e-02 / 1.82e-02 (1.05x) | [-0.47, +0.48] | 5: +2.79, 15: -2.66, 6: +2.34 | +0.10 (0.648) / +0.19 (0.406) / +0.26 (0.242) | -0.05 (0.826) [1+1] / +0.02 (0.936) [7+5] |
| pKGFN, (d) - (a), 20-input Manu | 0.352 | 0.049 | 0.064 | 7 / 17 (0) | +0.00 | 5.14e-04 / 5.14e-04 (1.00x) | 4.64e-04 / 3.98e-04 (1.17x) | [-0.07, +0.19] | 19: -0.93, 22: +0.83, 23: +0.67 | +0.03 (0.621) / +0.00 (0.975) / -0.02 (0.680) | +0.06 (0.352) [0+0] / +0.09 (0.088) [1+1] |
| EIFN, MAP - (a), Manu, seeds 0-23 (as published) | 0.862 | 0.877 | 0.839 | 11 / 13 (0) | +0.08 | 2.03e-05 / 1.89e-05 (1.07x) | 1.41e-04 / 7.33e-05 (1.93x) | [-0.33, +0.50] | 10: +2.83, 4: -1.88, 13: +1.63 | -0.08 (0.653) / -0.16 (0.364) / -0.23 (0.177) | +0.12 (0.492) [8+6] / +0.05 (0.591) [21+22] |
| EIFN, MAP - (a), Manu, all 48 seeds on file | 0.935 | 0.996 | 0.471 | 21 / 27 (0) | +0.07 | 2.37e-05 / 1.65e-05 (1.43x) | 2.80e-03 / 6.64e-04 (4.22x) | [-0.37, +0.37] | 46: +4.34, 10: +2.83, 35: -2.61 | +0.04 (0.833) / +0.10 (0.598) / +0.15 (0.387) | +0.03 (0.856) [15+16] / -0.03 (0.777) [40+39] |
| EIFN, (d) - (a), Manu, seeds 0-23 (as published) | 0.862 | 0.812 | 0.839 | 13 / 11 (0) | -0.01 | 1.18e-05 / 1.89e-05 (0.62x) | 1.31e-04 / 7.33e-05 (1.79x) | [-0.35, +0.28] | 4: -1.82, 19: -1.42, 17: +1.35 | +0.05 (0.752) / +0.12 (0.428) / +0.17 (0.219) | +0.11 (0.428) [10+6] / +0.09 (0.224) [19+22] |
| EIFN, (b) - (a), Manu, seeds 0-23 ('2-3x') | 0.011 | 0.025 | 0.541 | 10 / 14 (0) | +0.30 | 2.43e-05 / 1.89e-05 (1.28x) | 1.23e-03 / 7.33e-05 (16.82x) | [+0.20, +0.84] | 12: +2.92, 16: +1.90, 8: +1.42 | +0.36 (0.014) / +0.29 (0.025) / +0.23 (0.050) | +0.44 (0.013) [7+6] / +0.26 (0.035) [15+22] |
| EIFN, (c) - (a), Manu, seeds 0-23 ('2-3x') | 0.039 | 0.107 | 0.541 | 10 / 14 (0) | +0.09 | 2.39e-05 / 1.89e-05 (1.26x) | 3.56e-04 / 7.33e-05 (4.85x) | [+0.06, +0.60] | 8: +1.92, 16: +1.58, 17: +1.37 | +0.23 (0.074) / +0.17 (0.144) / +0.11 (0.278) | +0.30 (0.021) [6+6] / +0.16 (0.069) [17+22] |
| pKGFN, MAP - (a), Manu | 0.012 | < 0.001 | < 0.001 | 10 / 38 (0) | +0.02 | 5.14e-04 / 5.14e-04 (1.00x) | 4.84e-03 / 4.02e-04 (12.04x) | [+0.09, +0.47] | 30: +2.44, 47: +2.08, 43: +1.71 | +0.20 (0.020) / +0.16 (0.037) / +0.12 (0.069) | +0.24 (0.012) [0+0] / +0.24 (0.007) [2+2] |
| pKGFN, (d) - (a), Manu | 0.442 | 0.796 | 0.665 | 22 / 26 (0) | +0.00 | 5.14e-04 / 5.14e-04 (1.00x) | 4.20e-04 / 4.02e-04 (1.04x) | [-0.03, +0.13] | 5: +1.32, 38: +0.79, 21: -0.64 | +0.00 (0.892) / -0.01 (0.627) / -0.02 (0.407) | +0.03 (0.442) [0+0] / +0.02 (0.599) [0+2] |

Pairing (does each seed start both arms from the same state and stop at the same cost?):

| comparison | same seed set | seeds with the same start record (to 1e-9) | seeds with identical final cost | final cost, first arm (min-max) | second arm |
|---|---|---|---|---|---|
| EIFN, MAP - (a), 20-input Manu ('8x') | yes | 24 of 24 | 24 of 24 | 2240-2240 | 2240-2240 |
| pKGFN, MAP - (a), 20-input Manu ('16x') | yes | 16 of 24 | 8 of 24 | 2200-2240 | 2200-2240 |
| EIFN, (d) - (a), 20-input Manu | yes | 24 of 24 | 24 of 24 | 2240-2240 | 2240-2240 |
| pKGFN, (d) - (a), 20-input Manu | yes | 13 of 24 | 5 of 24 | 2200-2240 | 2200-2240 |
| EIFN, MAP - (a), Manu, seeds 0-23 (as published) | yes | 24 of 24 | 24 of 24 | 2240-2240 | 2240-2240 |
| EIFN, MAP - (a), Manu, all 48 seeds on file | yes | 48 of 48 | 48 of 48 | 2240-2240 | 2240-2240 |
| EIFN, (d) - (a), Manu, seeds 0-23 (as published) | yes | 24 of 24 | 24 of 24 | 2240-2240 | 2240-2240 |
| EIFN, (b) - (a), Manu, seeds 0-23 ('2-3x') | yes | 24 of 24 | 24 of 24 | 2240-2240 | 2240-2240 |
| EIFN, (c) - (a), Manu, seeds 0-23 ('2-3x') | yes | 24 of 24 | 24 of 24 | 2240-2240 | 2240-2240 |
| pKGFN, MAP - (a), Manu | yes | 9 of 48 | 11 of 48 | 2200-2240 | 2205-2240 |
| pKGFN, (d) - (a), Manu | yes | 29 of 48 | 7 of 48 | 2200-2240 | 2205-2240 |

## EIFN batches, first session (48 seeds, cost 2240)

| comparison | published | published rule: mean d [95% CI], p | reproduces? | raw: mean d [95% CI], p | n | geometric means, raw (ratio) |
|---|---|---|---|---|---|---|
| MC pending - fantasy, default starts, q = 2 | +0.08 [-0.20, +0.38] | +0.08 [-0.20, +0.38], 0.572 | reproduced | +0.08 [-0.21, +0.37], 0.588 | 48 | 8.77e-05 / 7.28e-05 (1.20x) |
| MC pending - fantasy (fitted noise), local starts, q = 2 | -0.12 [-0.44, +0.20], p 0.460 | -0.12 [-0.44, +0.20], 0.459 | reproduced | -0.17 [-0.53, +0.17], 0.356 | 48 | 1.62e-05 / 2.39e-05 (0.68x) |
| first runs' MC pending (max over q smoothed in output units) - fantasy, q = 2 | +0.17 [-0.10, +0.44] | +0.17 [-0.10, +0.44], 0.221 | reproduced | +0.17 [-0.10, +0.43], 0.227 | 48 | 1.07e-04 / 7.28e-05 (1.47x) |
| MC pending - fantasy, default starts, q = 4 | +0.80 [+0.50, +1.09] | +0.80 [+0.50, +1.09], < 0.001 | reproduced | +0.80 [+0.49, +1.10], < 0.001 | 48 | 7.28e-04 / 1.15e-04 (6.31x) |
| MC pending - fantasy (fitted noise), local starts, q = 4 | -0.06 [-0.41, +0.29], p 0.714 | -0.06 [-0.41, +0.29], 0.713 | reproduced | -0.07 [-0.40, +0.26], 0.703 | 48 | 4.79e-05 / 5.58e-05 (0.86x) |
| first runs' MC pending (max over q smoothed in output units) - fantasy, q = 4 | +0.57 [+0.21, +0.91] | +0.57 [+0.21, +0.91], 0.003 | reproduced | +0.57 [+0.22, +0.92], 0.003 | 48 | 4.24e-04 / 1.15e-04 (3.68x) |
| MC pending - fantasy, default starts, q = 8 | +0.58 [+0.34, +0.82] | +0.58 [+0.34, +0.82], < 0.001 | reproduced | +0.58 [+0.34, +0.82], < 0.001 | 48 | 3.45e-03 / 9.05e-04 (3.82x) |
| MC pending - fantasy (fitted noise), local starts, q = 8 | -0.01 [-0.29, +0.26], p 0.934 | -0.01 [-0.29, +0.26], 0.934 | reproduced | -0.01 [-0.28, +0.25], 0.934 | 48 | 4.90e-04 / 5.04e-04 (0.97x) |
| first runs' MC pending (max over q smoothed in output units) - fantasy, q = 8 | +0.40 [+0.10, +0.68] | +0.40 [+0.10, +0.68], 0.008 | reproduced | +0.40 [+0.12, +0.68], 0.007 | 48 | 2.25e-03 / 9.05e-04 (2.49x) |

Other tests and robustness (raw regrets):

| comparison | t p | Wilcoxon p | sign-test p | first better / second better (ties) | median d | medians (ratio) | arithmetic means (ratio) | BCa 95% CI | 3 most extreme seeds (seed: d) | mean d (t p) without the 1 / 2 / 3 seeds most favorable to the effect | mean d (t p) floored at 1e-5 / 1e-4 [values below, first + second] |
|---|---|---|---|---|---|---|---|---|---|---|---|
| MC pending - fantasy, default starts, q = 2 | 0.591 | 0.757 | 1.000 | 24 / 24 (0) | -0.01 | 8.39e-05 / 5.95e-05 (1.41x) | 9.46e-04 / 9.56e-04 (0.99x) | [-0.21, +0.38] | 39: +2.26, 43: -1.90, 34: +1.75 | +0.03 (0.814) / -0.00 (0.983) / -0.04 (0.768) | +0.12 (0.357) [12+9] / +0.11 (0.235) [25+30] |
| MC pending - fantasy (fitted noise), local starts, q = 2 | 0.351 | 0.788 | 0.885 | 23 / 25 (0) | +0.02 | 1.35e-05 / 1.78e-05 (0.76x) | 3.68e-03 / 2.90e-03 (1.27x) | [-0.55, +0.14] | 46: -4.14, 15: -3.20, 14: -2.94 | -0.08 (0.606) / -0.01 (0.921) / +0.05 (0.712) | -0.13 (0.360) [18+20] / -0.07 (0.468) [43+39] |
| first runs' MC pending (max over q smoothed in output units) - fantasy, q = 2 | 0.229 | 0.182 | 0.059 | 17 / 31 (0) | +0.15 | 8.35e-05 / 5.95e-05 (1.40x) | 1.58e-03 / 9.56e-04 (1.65x) | [-0.10, +0.43] | 18: +2.67, 37: -1.67, 20: +1.65 | +0.11 (0.381) / +0.08 (0.529) / +0.05 (0.688) | +0.20 (0.118) [9+9] / +0.18 (0.024) [25+30] |
| MC pending - fantasy, default starts, q = 4 | < 0.001 | < 0.001 | < 0.001 | 11 / 37 (0) | +0.92 | 1.22e-03 / 1.15e-04 (10.61x) | 3.84e-03 / 8.32e-04 (4.62x) | [+0.49, +1.10] | 25: +2.92, 42: +2.65, 0: +2.52 | +0.75 (< 0.001) / +0.71 (< 0.001) / +0.67 (< 0.001) | +0.75 (< 0.001) [1+5] / +0.61 (< 0.001) [13+23] |
| MC pending - fantasy (fitted noise), local starts, q = 4 | 0.701 | 0.851 | 0.665 | 26 / 22 (0) | -0.02 | 2.30e-05 / 2.72e-05 (0.84x) | 7.32e-04 / 1.01e-02 (0.07x) | [-0.42, +0.24] | 37: -3.59, 12: -3.00, 30: +2.25 | +0.01 (0.956) / +0.07 (0.616) / +0.13 (0.376) | -0.12 (0.442) [9+11] / -0.13 (0.295) [32+32] |
| first runs' MC pending (max over q smoothed in output units) - fantasy, q = 4 | 0.003 | 0.007 | 0.111 | 18 / 30 (0) | +0.43 | 5.28e-04 / 1.15e-04 (4.61x) | 2.68e-03 / 8.32e-04 (3.22x) | [+0.22, +0.92] | 25: +3.50, 15: +2.61, 17: +2.57 | +0.50 (0.005) / +0.46 (0.010) / +0.41 (0.018) | +0.53 (0.003) [4+5] / +0.41 (0.001) [12+23] |
| MC pending - fantasy, default starts, q = 8 | < 0.001 | < 0.001 | < 0.001 | 12 / 36 (0) | +0.65 | 2.95e-03 / 6.83e-04 (4.33x) | 1.04e-02 / 7.31e-03 (1.43x) | [+0.34, +0.82] | 10: +2.22, 15: +2.20, 42: +2.07 | +0.55 (< 0.001) / +0.51 (< 0.001) / +0.48 (< 0.001) | +0.58 (< 0.001) [0+1] / +0.54 (< 0.001) [1+5] |
| MC pending - fantasy (fitted noise), local starts, q = 8 | 0.933 | 0.803 | 0.885 | 25 / 23 (0) | -0.04 | 4.69e-04 / 5.26e-04 (0.89x) | 8.89e-03 / 9.46e-03 (0.94x) | [-0.30, +0.23] | 36: -3.12, 37: -2.35, 26: -1.69 | +0.05 (0.655) / +0.11 (0.346) / +0.15 (0.178) | -0.00 (0.994) [2+0] / -0.02 (0.865) [7+12] |
| first runs' MC pending (max over q smoothed in output units) - fantasy, q = 8 | 0.008 | 0.015 | 0.029 | 16 / 32 (0) | +0.22 | 2.58e-03 / 6.83e-04 (3.78x) | 7.65e-03 / 7.31e-03 (1.05x) | [+0.13, +0.68] | 19: +3.11, 15: +2.74, 10: +2.22 | +0.34 (0.015) / +0.29 (0.028) / +0.24 (0.052) | +0.40 (0.008) [0+1] / +0.35 (0.010) [0+5] |

Pairing (does each seed start both arms from the same state and stop at the same cost?):

| comparison | same seed set | seeds with the same start record (to 1e-9) | seeds with identical final cost | final cost, first arm (min-max) | second arm |
|---|---|---|---|---|---|
| MC pending - fantasy, default starts, q = 2 | yes | 48 of 48 | 48 of 48 | 2240-2240 | 2240-2240 |
| MC pending - fantasy (fitted noise), local starts, q = 2 | yes | 48 of 48 | 48 of 48 | 2240-2240 | 2240-2240 |
| first runs' MC pending (max over q smoothed in output units) - fantasy, q = 2 | yes | 48 of 48 | 48 of 48 | 2240-2240 | 2240-2240 |
| MC pending - fantasy, default starts, q = 4 | yes | 48 of 48 | 48 of 48 | 2240-2240 | 2240-2240 |
| MC pending - fantasy (fitted noise), local starts, q = 4 | yes | 48 of 48 | 48 of 48 | 2240-2240 | 2240-2240 |
| first runs' MC pending (max over q smoothed in output units) - fantasy, q = 4 | yes | 48 of 48 | 48 of 48 | 2240-2240 | 2240-2240 |
| MC pending - fantasy, default starts, q = 8 | yes | 48 of 48 | 48 of 48 | 2240-2240 | 2240-2240 |
| MC pending - fantasy (fitted noise), local starts, q = 8 | yes | 48 of 48 | 48 of 48 | 2240-2240 | 2240-2240 |
| first runs' MC pending (max over q smoothed in output units) - fantasy, q = 8 | yes | 48 of 48 | 48 of 48 | 2240-2240 | 2240-2240 |

## Second session: fantasy models conditioned exactly (48 seeds)

| comparison | published | published rule: mean d [95% CI], p | reproduces? | raw: mean d [95% CI], p | n | geometric means, raw (ratio) |
|---|---|---|---|---|---|---|
| MC pending - exact fantasy, q = 2 | -0.23 [-0.59, +0.12], p 0.210 | -0.23 [-0.59, +0.12], 0.211 | reproduced | -0.25 [-0.64, +0.12], 0.211 | 48 | 1.62e-05 / 2.90e-05 (0.56x) |
| exact fantasy - fitted-noise fantasy, q = 2 | +0.11 [-0.10, +0.33], p 0.376 | +0.11 [-0.10, +0.33], 0.376 | reproduced | +0.09 [-0.15, +0.33], 0.502 | 48 | 2.90e-05 / 2.39e-05 (1.22x) |
| MC pending - exact fantasy, q = 4 | +0.21 [-0.06, +0.51], p 0.139 | +0.21 [-0.06, +0.51], 0.140 | reproduced | +0.22 [-0.06, +0.50], 0.136 | 48 | 4.79e-05 / 2.90e-05 (1.65x) |
| exact fantasy - fitted-noise fantasy, q = 4 | -0.28 [-0.55, +0.03], p 0.071 | -0.28 [-0.55, +0.03], 0.071 | reproduced | -0.28 [-0.57, +0.01], 0.067 | 48 | 2.90e-05 / 5.58e-05 (0.52x) |
| MC pending - exact fantasy, q = 8 | +0.33 [+0.08, +0.59], p 0.015 | +0.33 [+0.08, +0.59], 0.014 | reproduced | +0.33 [+0.08, +0.58], 0.014 | 48 | 4.90e-04 / 2.30e-04 (2.13x) |
| exact fantasy - fitted-noise fantasy, q = 8 | -0.34 [-0.62, -0.07], p 0.021 | -0.34 [-0.62, -0.07], 0.020 | reproduced | -0.34 [-0.62, -0.07], 0.020 | 48 | 2.30e-04 / 5.04e-04 (0.46x) |

Other tests and robustness (raw regrets):

| comparison | t p | Wilcoxon p | sign-test p | first better / second better (ties) | median d | medians (ratio) | arithmetic means (ratio) | BCa 95% CI | 3 most extreme seeds (seed: d) | mean d (t p) without the 1 / 2 / 3 seeds most favorable to the effect | mean d (t p) floored at 1e-5 / 1e-4 [values below, first + second] |
|---|---|---|---|---|---|---|---|---|---|---|---|
| MC pending - exact fantasy, q = 2 | 0.208 | 0.384 | 0.471 | 27 / 21 (0) | -0.09 | 1.35e-05 / 1.39e-05 (0.97x) | 3.68e-03 / 7.35e-03 (0.50x) | [-0.66, +0.11] | 46: -4.14, 12: -3.61, 35: -3.29 | -0.17 (0.360) / -0.09 (0.582) / -0.02 (0.882) | -0.17 (0.319) [18+16] / -0.13 (0.302) [43+39] |
| exact fantasy - fitted-noise fantasy, q = 2 | 0.488 | 0.552 | 0.885 | 23 / 25 (0) | +0.01 | 1.39e-05 / 1.78e-05 (0.78x) | 7.35e-03 / 2.90e-03 (2.54x) | [-0.12, +0.36] | 12: +3.51, 31: -1.91, 30: +1.56 | +0.01 (0.904) / -0.02 (0.824) / -0.05 (0.611) | +0.03 (0.757) [16+20] / +0.06 (0.453) [39+39] |
| MC pending - exact fantasy, q = 4 | 0.135 | 0.148 | 0.312 | 20 / 28 (0) | +0.10 | 2.30e-05 / 2.43e-05 (0.94x) | 7.32e-04 / 3.11e-03 (0.23x) | [-0.07, +0.50] | 30: +2.53, 7: +2.48, 46: -2.38 | +0.17 (0.226) / +0.12 (0.369) / +0.07 (0.557) | +0.06 (0.654) [9+18] / -0.03 (0.782) [32+38] |
| exact fantasy - fitted-noise fantasy, q = 4 | 0.066 | 0.035 | 0.193 | 29 / 19 (0) | -0.33 | 2.43e-05 / 2.72e-05 (0.89x) | 3.11e-03 / 1.01e-02 (0.31x) | [-0.56, +0.02] | 35: +2.55, 37: -2.40, 46: +2.36 | -0.24 (0.111) / -0.20 (0.181) / -0.16 (0.269) | -0.18 (0.185) [18+11] / -0.10 (0.307) [38+32] |
| MC pending - exact fantasy, q = 8 | 0.015 | 0.029 | 0.193 | 19 / 29 (0) | +0.22 | 4.69e-04 / 4.06e-04 (1.15x) | 8.89e-03 / 2.27e-03 (3.91x) | [+0.08, +0.59] | 20: +2.71, 35: +2.05, 22: +1.99 | +0.28 (0.027) / +0.24 (0.049) / +0.20 (0.086) | +0.31 (0.013) [2+3] / +0.23 (0.012) [7+16] |
| exact fantasy - fitted-noise fantasy, q = 8 | 0.021 | 0.050 | 0.312 | 28 / 20 (0) | -0.12 | 4.06e-04 / 5.26e-04 (0.77x) | 2.27e-03 / 9.46e-03 (0.24x) | [-0.63, -0.08] | 36: -3.09, 20: -2.63, 37: -2.39 | -0.28 (0.040) / -0.23 (0.073) / -0.18 (0.132) | -0.31 (0.025) [3+0] / -0.25 (0.031) [16+12] |

Pairing (does each seed start both arms from the same state and stop at the same cost?):

| comparison | same seed set | seeds with the same start record (to 1e-9) | seeds with identical final cost | final cost, first arm (min-max) | second arm |
|---|---|---|---|---|---|
| MC pending - exact fantasy, q = 2 | yes | 48 of 48 | 48 of 48 | 2240-2240 | 2240-2240 |
| exact fantasy - fitted-noise fantasy, q = 2 | yes | 48 of 48 | 48 of 48 | 2240-2240 | 2240-2240 |
| MC pending - exact fantasy, q = 4 | yes | 48 of 48 | 48 of 48 | 2240-2240 | 2240-2240 |
| exact fantasy - fitted-noise fantasy, q = 4 | yes | 48 of 48 | 48 of 48 | 2240-2240 | 2240-2240 |
| MC pending - exact fantasy, q = 8 | yes | 48 of 48 | 48 of 48 | 2240-2240 | 2240-2240 |
| exact fantasy - fitted-noise fantasy, q = 8 | yes | 48 of 48 | 48 of 48 | 2240-2240 | 2240-2240 |

## Third session A: q = 8 on new seeds

| comparison | published | published rule: mean d [95% CI], p | reproduces? | raw: mean d [95% CI], p | n | geometric means, raw (ratio) |
|---|---|---|---|---|---|---|
| MC pending - exact fantasy, q = 8, seeds 48-95 (the test fixed in advance) | +0.16 [-0.09, +0.41], p 0.232 | +0.16 [-0.09, +0.41], 0.230 | reproduced | +0.16 [-0.10, +0.42], 0.232 | 48 | 4.64e-04 / 3.22e-04 (1.44x) |
| the same, seeds 0-95 pooled (descriptive) | +0.24 [+0.06, +0.42], p 0.010 | +0.24 [+0.06, +0.42], 0.010 | reproduced | +0.24 [+0.06, +0.42], 0.010 | 96 | 4.77e-04 / 2.72e-04 (1.75x) |

Other tests and robustness (raw regrets):

| comparison | t p | Wilcoxon p | sign-test p | first better / second better (ties) | median d | medians (ratio) | arithmetic means (ratio) | BCa 95% CI | 3 most extreme seeds (seed: d) | mean d (t p) without the 1 / 2 / 3 seeds most favorable to the effect | mean d (t p) floored at 1e-5 / 1e-4 [values below, first + second] |
|---|---|---|---|---|---|---|---|---|---|---|---|
| MC pending - exact fantasy, q = 8, seeds 48-95 (the test fixed in advance) | 0.232 | 0.243 | 0.885 | 23 / 25 (0) | +0.03 | 6.08e-04 / 5.16e-04 (1.18x) | 5.55e-03 / 7.09e-03 (0.78x) | [-0.09, +0.42] | 67: +2.00, 84: -1.98, 88: +1.90 | +0.12 (0.355) / +0.08 (0.520) / +0.04 (0.715) | +0.17 (0.204) [2+1] / +0.13 (0.231) [10+16] |
| the same, seeds 0-95 pooled (descriptive) | 0.010 | 0.019 | 0.261 | 42 / 54 (0) | +0.14 | 5.53e-04 / 4.66e-04 (1.19x) | 7.22e-03 / 4.68e-03 (1.54x) | [+0.07, +0.42] | 20: +2.71, 35: +2.05, 67: +2.00 | +0.22 (0.017) / +0.20 (0.027) / +0.18 (0.043) | +0.24 (0.008) [4+4] / +0.18 (0.011) [17+32] |

Pairing (does each seed start both arms from the same state and stop at the same cost?):

| comparison | same seed set | seeds with the same start record (to 1e-9) | seeds with identical final cost | final cost, first arm (min-max) | second arm |
|---|---|---|---|---|---|
| MC pending - exact fantasy, q = 8, seeds 48-95 (the test fixed in advance) | yes | 48 of 48 | 48 of 48 | 2240-2240 | 2240-2240 |
| the same, seeds 0-95 pooled (descriptive) | yes | 96 of 96 | 96 of 96 | 2240-2240 | 2240-2240 |

## Third session B: q = 12 and 24

| comparison | published | published rule: mean d [95% CI], p | reproduces? | raw: mean d [95% CI], p | n | geometric means, raw (ratio) |
|---|---|---|---|---|---|---|
| MC pending - exact fantasy, q = 12 | +0.29 [+0.08, +0.49], p 0.009 | +0.29 [+0.08, +0.49], 0.009 | reproduced | +0.29 [+0.08, +0.51], 0.009 | 48 | 2.55e-03 / 1.30e-03 (1.96x) |
| MC pending - exact fantasy, q = 24 | +0.39 [+0.23, +0.57], p < 0.001 | +0.39 [+0.23, +0.57], < 0.001 | reproduced | +0.39 [+0.23, +0.57], < 0.001 | 48 | 6.98e-02 / 2.84e-02 (2.46x) |
| MC pending with 256 samples - exact fantasy, q = 12 | -0.09 [-0.28, +0.11], p 0.366 | -0.09 [-0.28, +0.11], 0.369 | reproduced | -0.09 [-0.27, +0.10], 0.364 | 48 | 1.06e-03 / 1.30e-03 (0.82x) |
| MC pending with 256 samples - exact fantasy, q = 24 | +0.34 [+0.17, +0.52], p < 0.001 | +0.34 [+0.17, +0.52], < 0.001 | reproduced | +0.34 [+0.16, +0.53], < 0.001 | 48 | 6.28e-02 / 2.84e-02 (2.21x) |

Other tests and robustness (raw regrets):

| comparison | t p | Wilcoxon p | sign-test p | first better / second better (ties) | median d | medians (ratio) | arithmetic means (ratio) | BCa 95% CI | 3 most extreme seeds (seed: d) | mean d (t p) without the 1 / 2 / 3 seeds most favorable to the effect | mean d (t p) floored at 1e-5 / 1e-4 [values below, first + second] |
|---|---|---|---|---|---|---|---|---|---|---|---|
| MC pending - exact fantasy, q = 12 | 0.010 | 0.031 | 0.471 | 21 / 27 (0) | +0.08 | 1.75e-03 / 1.08e-03 (1.62x) | 1.67e-02 / 1.18e-02 (1.42x) | [+0.09, +0.51] | 35: +2.49, 46: -2.00, 28: +1.71 | +0.25 (0.018) / +0.21 (0.033) / +0.19 (0.057) | +0.29 (0.010) [0+0] / +0.28 (0.011) [1+5] |
| MC pending - exact fantasy, q = 24 | < 0.001 | < 0.001 | < 0.001 | 10 / 37 (1) | +0.21 | 1.21e-01 / 4.11e-02 (2.94x) | 1.38e-01 / 7.07e-02 (1.95x) | [+0.24, +0.59] | 43: +2.14, 38: +2.06, 4: +1.53 | +0.35 (< 0.001) / +0.32 (< 0.001) / +0.29 (< 0.001) | +0.39 (< 0.001) [0+0] / +0.39 (< 0.001) [0+0] |
| MC pending with 256 samples - exact fantasy, q = 12 | 0.365 | 0.211 | 0.193 | 29 / 19 (0) | -0.12 | 8.65e-04 / 1.08e-03 (0.80x) | 3.58e-03 / 1.18e-02 (0.30x) | [-0.27, +0.10] | 47: -1.95, 27: +1.70, 45: +1.36 | -0.05 (0.590) / -0.02 (0.805) / -0.00 (0.980) | -0.09 (0.374) [1+0] / -0.07 (0.432) [2+5] |
| MC pending with 256 samples - exact fantasy, q = 24 | < 0.001 | < 0.001 | < 0.001 | 11 / 37 (0) | +0.30 | 1.50e-01 / 4.11e-02 (3.64x) | 1.30e-01 / 7.07e-02 (1.83x) | [+0.17, +0.53] | 43: +2.13, 1: +1.72, 13: +1.53 | +0.31 (< 0.001) / +0.28 (0.002) / +0.25 (0.003) | +0.34 (< 0.001) [0+0] / +0.34 (< 0.001) [0+0] |

Pairing (does each seed start both arms from the same state and stop at the same cost?):

| comparison | same seed set | seeds with the same start record (to 1e-9) | seeds with identical final cost | final cost, first arm (min-max) | second arm |
|---|---|---|---|---|---|
| MC pending - exact fantasy, q = 12 | yes | 48 of 48 | 48 of 48 | 2240-2240 | 2240-2240 |
| MC pending - exact fantasy, q = 24 | yes | 48 of 48 | 48 of 48 | 2240-2240 | 2240-2240 |
| MC pending with 256 samples - exact fantasy, q = 12 | yes | 48 of 48 | 48 of 48 | 2240-2240 | 2240-2240 |
| MC pending with 256 samples - exact fantasy, q = 24 | yes | 48 of 48 | 48 of 48 | 2240-2240 | 2240-2240 |

## Third session D: (a) against (d) with more NUTS draws

| comparison | published | published rule: mean d [95% CI], p | reproduces? | raw: mean d [95% CI], p | n | geometric means, raw (ratio) |
|---|---|---|---|---|---|---|
| (a) - (d), Manu, M = 8 (first session) | -0.00 [-0.34, +0.31], p 0.984 | -0.00 [-0.34, +0.31], 0.984 | reproduced | +0.01 [-0.33, +0.33], 0.945 | 48 | 2.85e-05 / 2.78e-05 (1.03x) |
| (a) - (d), Manu, M = 32 | -0.20 [-0.51, +0.09], p 0.206 | -0.20 [-0.51, +0.09], 0.207 | reproduced | -0.20 [-0.49, +0.09], 0.206 | 48 | 3.08e-05 / 4.82e-05 (0.64x) |
| (a) - (d), Manu, M = 64 | -0.22 [-0.46, +0.03], p 0.075 | -0.22 [-0.46, +0.03], 0.075 | reproduced | -0.22 [-0.45, +0.02], 0.075 | 48 | 3.53e-05 / 5.91e-05 (0.60x) |
| (a) - (d), 20-input Manu, M = 8 (first session) | +0.01 [-0.46, +0.47], p 0.955 | +0.01 [-0.46, +0.47], 0.956 | reproduced | +0.01 [-0.47, +0.48], 0.966 | 24 | 6.84e-04 / 6.67e-04 (1.03x) |
| (a) - (d), 20-input Manu, M = 32 | -0.16 [-0.57, +0.23], p 0.437 | -0.16 [-0.57, +0.23], 0.438 | reproduced | -0.16 [-0.56, +0.24], 0.438 | 48 | 5.95e-04 / 8.63e-04 (0.69x) |
| (a) - (d), 20-input Manu, M = 64 | +0.02 [-0.37, +0.43], p 0.908 | +0.02 [-0.37, +0.43], 0.909 | reproduced | +0.02 [-0.38, +0.44], 0.908 | 48 | 5.25e-04 / 4.96e-04 (1.06x) |

Other tests and robustness (raw regrets):

| comparison | t p | Wilcoxon p | sign-test p | first better / second better (ties) | median d | medians (ratio) | arithmetic means (ratio) | BCa 95% CI | 3 most extreme seeds (seed: d) | mean d (t p) without the 1 / 2 / 3 seeds most favorable to the effect | mean d (t p) floored at 1e-5 / 1e-4 [values below, first + second] |
|---|---|---|---|---|---|---|---|---|---|---|---|
| (a) - (d), Manu, M = 8 (first session) | 0.945 | 0.512 | 0.471 | 21 / 27 (0) | +0.03 | 1.65e-05 / 1.60e-05 (1.03x) | 6.64e-04 / 2.87e-03 (0.23x) | [-0.37, +0.30] | 46: -4.34, 29: -2.52, 45: +2.22 | -0.04 (0.833) / -0.08 (0.649) / -0.11 (0.510) | -0.08 (0.593) [16+19] / -0.05 (0.588) [39+36] |
| (a) - (d), Manu, M = 32 | 0.205 | 0.320 | 0.312 | 28 / 20 (0) | -0.09 | 2.44e-05 / 2.66e-05 (0.92x) | 1.07e-04 / 4.39e-04 (0.24x) | [-0.52, +0.08] | 0: -3.55, 43: -2.49, 29: -1.96 | -0.12 (0.370) / -0.07 (0.578) / -0.03 (0.809) | -0.20 (0.138) [13+13] / -0.18 (0.015) [38+32] |
| (a) - (d), Manu, M = 64 | 0.075 | 0.020 | 0.059 | 31 / 17 (0) | -0.19 | 2.26e-05 / 3.03e-05 (0.75x) | 1.14e-03 / 4.99e-04 (2.29x) | [-0.45, +0.04] | 26: +2.70, 35: +1.98, 25: -1.88 | -0.19 (0.124) / -0.15 (0.197) / -0.12 (0.295) | -0.15 (0.186) [16+8] / -0.05 (0.512) [38+32] |
| (a) - (d), 20-input Manu, M = 8 (first session) | 0.965 | 0.747 | 0.541 | 10 / 14 (0) | +0.03 | 5.73e-04 / 5.21e-04 (1.10x) | 1.82e-02 / 1.92e-02 (0.95x) | [-0.48, +0.47] | 5: -2.79, 15: +2.66, 6: -2.34 | -0.10 (0.648) / -0.19 (0.406) / -0.26 (0.242) | +0.05 (0.826) [1+1] / -0.02 (0.936) [5+7] |
| (a) - (d), 20-input Manu, M = 32 | 0.437 | 0.291 | 0.312 | 28 / 20 (0) | -0.26 | 5.37e-04 / 8.31e-04 (0.65x) | 1.48e-02 / 1.54e-02 (0.96x) | [-0.55, +0.25] | 30: +3.34, 15: +3.15, 21: -2.87 | -0.10 (0.610) / -0.05 (0.803) / +0.00 (0.990) | -0.16 (0.422) [2+3] / -0.16 (0.359) [15+10] |
| (a) - (d), 20-input Manu, M = 64 | 0.908 | 0.859 | 0.885 | 25 / 23 (0) | -0.00 | 5.55e-04 / 5.26e-04 (1.05x) | 6.63e-03 / 1.49e-02 (0.44x) | [-0.37, +0.45] | 11: +3.59, 26: +2.90, 2: +2.63 | -0.05 (0.801) / -0.12 (0.560) / -0.18 (0.360) | +0.02 (0.927) [2+5] / -0.06 (0.705) [12+15] |

Pairing (does each seed start both arms from the same state and stop at the same cost?):

| comparison | same seed set | seeds with the same start record (to 1e-9) | seeds with identical final cost | final cost, first arm (min-max) | second arm |
|---|---|---|---|---|---|
| (a) - (d), Manu, M = 8 (first session) | yes | 48 of 48 | 48 of 48 | 2240-2240 | 2240-2240 |
| (a) - (d), Manu, M = 32 | yes | 48 of 48 | 48 of 48 | 2240-2240 | 2240-2240 |
| (a) - (d), Manu, M = 64 | yes | 48 of 48 | 48 of 48 | 2240-2240 | 2240-2240 |
| (a) - (d), 20-input Manu, M = 8 (first session) | yes | 24 of 24 | 24 of 24 | 2240-2240 | 2240-2240 |
| (a) - (d), 20-input Manu, M = 32 | yes | 48 of 48 | 48 of 48 | 2240-2240 | 2240-2240 |
| (a) - (d), 20-input Manu, M = 64 | yes | 48 of 48 | 48 of 48 | 2240-2240 | 2240-2240 |

## Third session E: sample_around_best (48 seeds)

| comparison | published | published rule: mean d [95% CI], p | reproduces? | raw: mean d [95% CI], p | n | geometric means, raw (ratio) |
|---|---|---|---|---|---|---|
| sample_around_best - local starts, q = 2 | -0.31 [-0.62, -0.06], p 0.024 | -0.31 [-0.62, -0.06], 0.025 | reproduced | -0.27 [-0.59, +0.04], 0.092 | 48 | 8.65e-06 / 1.62e-05 (0.53x) |
| sample_around_best - 'default starts' as published (the first runs, max smoothed in output units), q = 2 | -1.09 [-1.44, -0.75], p < 0.001 | -1.09 [-1.44, -0.75], < 0.001 | reproduced | -1.09 [-1.44, -0.76], < 0.001 | 48 | 8.65e-06 / 1.07e-04 (0.08x) |
| sample_around_best - default starts with the same qLogEI (the corrected runs), q = 2 | not published | -1.00 [-1.35, -0.65], < 0.001 | not published | -1.01 [-1.37, -0.65], < 0.001 | 48 | 8.65e-06 / 8.77e-05 (0.10x) |
| sample_around_best - local starts, q = 4 | -0.27 [-0.54, +0.01], p 0.064 | -0.27 [-0.54, +0.01], 0.063 | reproduced | -0.27 [-0.56, -0.00], 0.062 | 48 | 2.55e-05 / 4.79e-05 (0.53x) |
| sample_around_best - 'default starts' as published (the first runs, max smoothed in output units), q = 4 | -1.21 [-1.47, -0.95], p < 0.001 | -1.21 [-1.47, -0.95], < 0.001 | reproduced | -1.22 [-1.49, -0.96], < 0.001 | 48 | 2.55e-05 / 4.24e-04 (0.06x) |
| sample_around_best - default starts with the same qLogEI (the corrected runs), q = 4 | not published | -1.44 [-1.71, -1.16], < 0.001 | not published | -1.46 [-1.74, -1.17], < 0.001 | 48 | 2.55e-05 / 7.28e-04 (0.03x) |
| sample_around_best - local starts, q = 8 | +0.01 [-0.23, +0.26], p 0.919 | +0.01 [-0.23, +0.26], 0.919 | reproduced | +0.01 [-0.24, +0.27], 0.919 | 48 | 5.06e-04 / 4.90e-04 (1.03x) |
| sample_around_best - 'default starts' as published (the first runs, max smoothed in output units), q = 8 | -0.65 [-0.96, -0.33], p < 0.001 | -0.65 [-0.96, -0.33], < 0.001 | reproduced | -0.65 [-0.94, -0.35], < 0.001 | 48 | 5.06e-04 / 2.25e-03 (0.22x) |
| sample_around_best - default starts with the same qLogEI (the corrected runs), q = 8 | not published | -0.83 [-1.08, -0.59], < 0.001 | not published | -0.83 [-1.07, -0.58], < 0.001 | 48 | 5.06e-04 / 3.45e-03 (0.15x) |
| sample_around_best - default starts, q = 1 ('2.1x') | -0.33 [-0.59, -0.07], p 0.017 | -0.33 [-0.59, -0.07], 0.017 | reproduced | -0.35 [-0.62, -0.09], 0.013 | 48 | 1.27e-05 / 2.85e-05 (0.44x) |
| sample_around_best - local starts for every point (--local-first), q = 1 | not published | -0.35 [-0.66, -0.03], 0.035 | not published | -0.37 [-0.70, -0.07], 0.026 | 48 | 1.27e-05 / 2.95e-05 (0.43x) |
| sample_around_best - local starts, q = 12 | -0.09 [-0.32, +0.12], p 0.428 | -0.09 [-0.32, +0.12], 0.429 | reproduced | -0.09 [-0.33, +0.13], 0.428 | 48 | 2.06e-03 / 2.55e-03 (0.80x) |
| sample_around_best - local starts, q = 24 | -0.09 [-0.24, +0.06], p 0.254 | -0.09 [-0.24, +0.06], 0.255 | reproduced | -0.09 [-0.23, +0.06], 0.254 | 48 | 5.72e-02 / 6.98e-02 (0.82x) |
| sample_around_best - exact fantasy, q = 12 | +0.20 [-0.04, +0.44], p 0.118 | +0.20 [-0.04, +0.44], 0.119 | reproduced | +0.20 [-0.04, +0.44], 0.120 | 48 | 2.06e-03 / 1.30e-03 (1.58x) |
| sample_around_best - exact fantasy, q = 24 | +0.30 [+0.15, +0.47], p < 0.001 | +0.30 [+0.15, +0.47], < 0.001 | reproduced | +0.30 [+0.15, +0.47], < 0.001 | 48 | 5.72e-02 / 2.84e-02 (2.01x) |

Other tests and robustness (raw regrets):

| comparison | t p | Wilcoxon p | sign-test p | first better / second better (ties) | median d | medians (ratio) | arithmetic means (ratio) | BCa 95% CI | 3 most extreme seeds (seed: d) | mean d (t p) without the 1 / 2 / 3 seeds most favorable to the effect | mean d (t p) floored at 1e-5 / 1e-4 [values below, first + second] |
|---|---|---|---|---|---|---|---|---|---|---|---|
| sample_around_best - local starts, q = 2 | 0.093 | 0.047 | 0.111 | 30 / 18 (0) | -0.20 | 9.20e-06 / 1.35e-05 (0.68x) | 2.12e-05 / 3.68e-03 (0.01x) | [-0.60, +0.02] | 45: -4.62, 15: +3.39, 16: -1.78 | -0.18 (0.178) / -0.15 (0.269) / -0.11 (0.381) | -0.22 (0.060) [27+18] / -0.11 (0.124) [47+43] |
| sample_around_best - 'default starts' as published (the first runs, max smoothed in output units), q = 2 | < 0.001 | < 0.001 | < 0.001 | 38 / 10 (0) | -1.17 | 9.20e-06 / 8.35e-05 (0.11x) | 2.12e-05 / 1.58e-03 (0.01x) | [-1.45, -0.77] | 30: -4.42, 18: -3.34, 2: -3.06 | -1.02 (< 0.001) / -0.97 (< 0.001) / -0.93 (< 0.001) | -0.90 (< 0.001) [27+9] / -0.48 (< 0.001) [47+25] |
| sample_around_best - default starts with the same qLogEI (the corrected runs), q = 2 | < 0.001 | < 0.001 | < 0.001 | 36 / 12 (0) | -1.13 | 9.20e-06 / 8.39e-05 (0.11x) | 2.12e-05 / 9.46e-04 (0.02x) | [-1.38, -0.65] | 25: -4.14, 39: -4.11, 29: -2.73 | -0.94 (< 0.001) / -0.87 (< 0.001) / -0.83 (< 0.001) | -0.83 (< 0.001) [27+12] / -0.40 (< 0.001) [47+25] |
| sample_around_best - local starts, q = 4 | 0.062 | 0.111 | 0.312 | 28 / 20 (0) | -0.17 | 2.39e-05 / 2.30e-05 (1.04x) | 8.96e-05 / 7.32e-04 (0.12x) | [-0.57, -0.01] | 14: -2.59, 30: -2.47, 31: -2.30 | -0.23 (0.109) / -0.18 (0.187) / -0.13 (0.310) | -0.19 (0.114) [13+9] / -0.13 (0.059) [40+32] |
| sample_around_best - 'default starts' as published (the first runs, max smoothed in output units), q = 4 | < 0.001 | < 0.001 | < 0.001 | 44 / 4 (0) | -1.25 | 2.39e-05 / 5.28e-04 (0.05x) | 8.96e-05 / 2.68e-03 (0.03x) | [-1.49, -0.95] | 24: -3.05, 15: -2.95, 34: -2.79 | -1.18 (< 0.001) / -1.14 (< 0.001) / -1.11 (< 0.001) | -1.11 (< 0.001) [13+4] / -0.72 (< 0.001) [40+12] |
| sample_around_best - default starts with the same qLogEI (the corrected runs), q = 4 | < 0.001 | < 0.001 | < 0.001 | 43 / 5 (0) | -1.70 | 2.39e-05 / 1.22e-03 (0.02x) | 8.96e-05 / 3.84e-03 (0.02x) | [-1.73, -1.14] | 14: -3.36, 29: -2.97, 7: -2.80 | -1.42 (< 0.001) / -1.38 (< 0.001) / -1.35 (< 0.001) | -1.33 (< 0.001) [13+1] / -0.91 (< 0.001) [40+13] |
| sample_around_best - local starts, q = 8 | 0.918 | 0.666 | 0.471 | 21 / 27 (0) | +0.05 | 5.45e-04 / 4.69e-04 (1.16x) | 7.77e-03 / 8.89e-03 (0.87x) | [-0.26, +0.25] | 47: -2.45, 46: +2.38, 2: -2.13 | -0.04 (0.766) / -0.07 (0.567) / -0.10 (0.398) | +0.00 (0.982) [0+2] / -0.00 (0.998) [9+7] |
| sample_around_best - 'default starts' as published (the first runs, max smoothed in output units), q = 8 | < 0.001 | < 0.001 | < 0.001 | 37 / 11 (0) | -0.46 | 5.45e-04 / 2.58e-03 (0.21x) | 7.77e-03 / 7.65e-03 (1.02x) | [-0.94, -0.34] | 19: -2.96, 44: -2.39, 46: +2.36 | -0.60 (< 0.001) / -0.56 (< 0.001) / -0.52 (< 0.001) | -0.65 (< 0.001) [0+0] / -0.55 (< 0.001) [9+0] |
| sample_around_best - default starts with the same qLogEI (the corrected runs), q = 8 | < 0.001 | < 0.001 | < 0.001 | 38 / 10 (0) | -1.07 | 5.45e-04 / 2.95e-03 (0.18x) | 7.77e-03 / 1.04e-02 (0.74x) | [-1.07, -0.57] | 9: -2.46, 41: -1.98, 12: -1.79 | -0.80 (< 0.001) / -0.77 (< 0.001) / -0.75 (< 0.001) | -0.83 (< 0.001) [0+0] / -0.74 (< 0.001) [9+1] |
| sample_around_best - default starts, q = 1 ('2.1x') | 0.013 | 0.023 | 0.471 | 27 / 21 (0) | -0.25 | 1.25e-05 / 1.65e-05 (0.76x) | 5.35e-04 / 6.64e-04 (0.81x) | [-0.63, -0.10] | 35: -2.54, 12: +2.30, 6: -2.03 | -0.31 (0.024) / -0.27 (0.042) / -0.23 (0.071) | -0.22 (0.052) [22+16] / -0.09 (0.230) [45+39] |
| sample_around_best - local starts for every point (--local-first), q = 1 | 0.029 | 0.059 | 0.111 | 30 / 18 (0) | -0.16 | 1.25e-05 / 1.45e-05 (0.87x) | 5.35e-04 / 1.00e-02 (0.05x) | [-0.75, -0.10] | 46: -4.23, 47: -3.95, 6: -2.01 | -0.29 (0.054) / -0.21 (0.101) / -0.17 (0.169) | -0.30 (0.045) [22+21] / -0.19 (0.076) [45+39] |
| sample_around_best - local starts, q = 12 | 0.427 | 0.636 | 1.000 | 24 / 24 (0) | -0.00 | 2.60e-03 / 1.75e-03 (1.49x) | 1.03e-02 / 1.67e-02 (0.62x) | [-0.33, +0.12] | 12: -2.40, 3: -1.68, 34: +1.58 | -0.05 (0.681) / -0.01 (0.927) / +0.02 (0.815) | -0.09 (0.427) [0+0] / -0.06 (0.573) [6+1] |
| sample_around_best - local starts, q = 24 | 0.252 | 0.234 | 0.471 | 27 / 21 (0) | -0.03 | 8.22e-02 / 1.21e-01 (0.68x) | 1.16e-01 / 1.38e-01 (0.84x) | [-0.23, +0.06] | 1: +1.50, 4: -1.28, 33: +1.09 | -0.06 (0.399) / -0.04 (0.581) / -0.02 (0.783) | -0.09 (0.252) [0+0] / -0.09 (0.252) [0+0] |
| sample_around_best - exact fantasy, q = 12 | 0.118 | 0.121 | 0.193 | 19 / 29 (0) | +0.15 | 2.60e-03 / 1.08e-03 (2.40x) | 1.03e-02 / 1.18e-02 (0.88x) | [-0.04, +0.44] | 35: +2.49, 47: -1.63, 45: +1.48 | +0.15 (0.208) / +0.12 (0.304) / +0.09 (0.434) | +0.20 (0.118) [0+0] / +0.22 (0.063) [6+5] |
| sample_around_best - exact fantasy, q = 24 | < 0.001 | < 0.001 | 0.029 | 16 / 32 (0) | +0.17 | 8.22e-02 / 4.11e-02 (2.00x) | 1.16e-01 / 7.07e-02 (1.64x) | [+0.16, +0.49] | 43: +2.14, 1: +1.69, 27: +1.39 | +0.27 (0.001) / +0.23 (0.002) / +0.21 (0.004) | +0.30 (< 0.001) [0+0] / +0.30 (< 0.001) [0+0] |

Pairing (does each seed start both arms from the same state and stop at the same cost?):

| comparison | same seed set | seeds with the same start record (to 1e-9) | seeds with identical final cost | final cost, first arm (min-max) | second arm |
|---|---|---|---|---|---|
| sample_around_best - local starts, q = 2 | yes | 48 of 48 | 48 of 48 | 2240-2240 | 2240-2240 |
| sample_around_best - 'default starts' as published (the first runs, max smoothed in output units), q = 2 | yes | 48 of 48 | 48 of 48 | 2240-2240 | 2240-2240 |
| sample_around_best - default starts with the same qLogEI (the corrected runs), q = 2 | yes | 48 of 48 | 48 of 48 | 2240-2240 | 2240-2240 |
| sample_around_best - local starts, q = 4 | yes | 48 of 48 | 48 of 48 | 2240-2240 | 2240-2240 |
| sample_around_best - 'default starts' as published (the first runs, max smoothed in output units), q = 4 | yes | 48 of 48 | 48 of 48 | 2240-2240 | 2240-2240 |
| sample_around_best - default starts with the same qLogEI (the corrected runs), q = 4 | yes | 48 of 48 | 48 of 48 | 2240-2240 | 2240-2240 |
| sample_around_best - local starts, q = 8 | yes | 48 of 48 | 48 of 48 | 2240-2240 | 2240-2240 |
| sample_around_best - 'default starts' as published (the first runs, max smoothed in output units), q = 8 | yes | 48 of 48 | 48 of 48 | 2240-2240 | 2240-2240 |
| sample_around_best - default starts with the same qLogEI (the corrected runs), q = 8 | yes | 48 of 48 | 48 of 48 | 2240-2240 | 2240-2240 |
| sample_around_best - default starts, q = 1 ('2.1x') | yes | 48 of 48 | 48 of 48 | 2240-2240 | 2240-2240 |
| sample_around_best - local starts for every point (--local-first), q = 1 | yes | 48 of 48 | 48 of 48 | 2240-2240 | 2240-2240 |
| sample_around_best - local starts, q = 12 | yes | 48 of 48 | 48 of 48 | 2240-2240 | 2240-2240 |
| sample_around_best - local starts, q = 24 | yes | 48 of 48 | 48 of 48 | 2240-2240 | 2240-2240 |
| sample_around_best - exact fantasy, q = 12 | yes | 48 of 48 | 48 of 48 | 2240-2240 | 2240-2240 |
| sample_around_best - exact fantasy, q = 24 | yes | 48 of 48 | 48 of 48 | 2240-2240 | 2240-2240 |

## Hosted sample_around_best check (12 seeds)

| comparison | published | published rule: mean d [95% CI], p | reproduces? | raw: mean d [95% CI], p | n | geometric means, raw (ratio) |
|---|---|---|---|---|---|---|
| hosted sample_around_best (sigma 0.025) - ORC local starts, q = 2, seeds 0-11 | -0.37 [-0.80, +0.00], p 0.100 | -0.37 [-0.80, +0.00], 0.102 | reproduced | -0.37 [-0.80, +0.00], 0.102 | 12 | 6.49e-06 / 1.51e-05 (0.43x) |
| hosted sample_around_best (sigma 0.025) - ORC local starts, q = 4, seeds 0-11 | -0.46 [-0.85, -0.10], p 0.038 | -0.46 [-0.85, -0.10], 0.038 | reproduced | -0.46 [-0.85, -0.11], 0.038 | 12 | 1.19e-05 / 3.47e-05 (0.34x) |
| hosted sample_around_best (sigma 0.025) - ORC local starts, q = 8, seeds 0-11 | not published | +0.28 [-0.11, +0.69], 0.226 | not published | +0.28 [-0.10, +0.69], 0.224 | 12 | 4.48e-04 / 2.37e-04 (1.89x) |
| hosted sigma 0.025 - sigma 1e-3, q = 2 | -0.50 [-0.98, -0.06], p 0.057 | -0.50 [-0.98, -0.06], 0.056 | reproduced | -0.49 [-0.98, -0.06], 0.065 | 12 | 6.49e-06 / 2.02e-05 (0.32x) |
| hosted sigma 0.025 - sigma 1e-3, q = 4 | -0.57 [-0.98, -0.06], p 0.048 | -0.57 [-0.98, -0.06], 0.048 | reproduced | -0.56 [-1.01, -0.05], 0.059 | 12 | 1.19e-05 / 4.28e-05 (0.28x) |

Other tests and robustness (raw regrets):

| comparison | t p | Wilcoxon p | sign-test p | first better / second better (ties) | median d | medians (ratio) | arithmetic means (ratio) | BCa 95% CI | 3 most extreme seeds (seed: d) | mean d (t p) without the 1 / 2 / 3 seeds most favorable to the effect | mean d (t p) floored at 1e-5 / 1e-4 [values below, first + second] |
|---|---|---|---|---|---|---|---|---|---|---|---|
| hosted sample_around_best (sigma 0.025) - ORC local starts, q = 2, seeds 0-11 | 0.114 | 0.110 | 0.388 | 8 / 4 (0) | -0.28 | 7.79e-06 / 1.19e-05 (0.66x) | 1.04e-05 / 5.94e-05 (0.17x) | [-0.88, -0.04] | 6: -2.21, 0: -1.02, 8: -0.69 | -0.20 (0.201) / -0.12 (0.400) / -0.06 (0.687) | -0.22 (0.158) [7+5] / -0.06 (0.339) [12+11] |
| hosted sample_around_best (sigma 0.025) - ORC local starts, q = 4, seeds 0-11 | 0.038 | 0.052 | 0.388 | 8 / 4 (0) | -0.35 | 1.52e-05 / 1.60e-05 (0.95x) | 1.83e-05 / 1.72e-04 (0.11x) | [-0.89, -0.14] | 5: -1.84, 8: -1.24, 2: -0.97 | -0.34 (0.069) / -0.25 (0.142) / -0.17 (0.287) | -0.33 (0.101) [5+2] / -0.16 (0.153) [12+9] |
| hosted sample_around_best (sigma 0.025) - ORC local starts, q = 8, seeds 0-11 | 0.217 | 0.233 | 0.774 | 5 / 7 (0) | +0.25 | 6.06e-04 / 4.66e-04 (1.30x) | 1.37e-03 / 9.16e-04 (1.49x) | [-0.08, +0.72] | 9: +1.91, 10: -0.99, 1: +0.91 | +0.13 (0.454) / +0.05 (0.765) / -0.02 (0.911) | +0.23 (0.275) [0+2] / +0.14 (0.331) [3+3] |
| hosted sigma 0.025 - sigma 1e-3, q = 2 | 0.070 | 0.110 | 0.388 | 8 / 4 (0) | -0.29 | 7.79e-06 / 1.45e-05 (0.54x) | 1.04e-05 / 1.11e-04 (0.09x) | [-1.03, -0.11] | 6: -2.21, 8: -1.86, 10: +0.82 | -0.34 (0.135) / -0.19 (0.266) / -0.12 (0.473) | -0.45 (0.035) [7+4] / -0.12 (0.158) [12+9] |
| hosted sigma 0.025 - sigma 1e-3, q = 4 | 0.053 | 0.077 | 0.146 | 9 / 3 (0) | -0.79 | 1.52e-05 / 3.65e-05 (0.42x) | 1.83e-05 / 1.64e-04 (0.11x) | [-0.94, +0.06] | 1: -1.64, 10: +1.49, 5: -1.30 | -0.46 (0.108) / -0.37 (0.201) / -0.28 (0.358) | -0.56 (0.016) [5+2] / -0.21 (0.037) [12+7] |

Pairing (does each seed start both arms from the same state and stop at the same cost?):

| comparison | same seed set | seeds with the same start record (to 1e-9) | seeds with identical final cost | final cost, first arm (min-max) | second arm |
|---|---|---|---|---|---|
| hosted sample_around_best (sigma 0.025) - ORC local starts, q = 2, seeds 0-11 | yes | 12 of 12 | 12 of 12 | 2240-2240 | 2240-2240 |
| hosted sample_around_best (sigma 0.025) - ORC local starts, q = 4, seeds 0-11 | yes | 12 of 12 | 12 of 12 | 2240-2240 | 2240-2240 |
| hosted sample_around_best (sigma 0.025) - ORC local starts, q = 8, seeds 0-11 | yes | 12 of 12 | 12 of 12 | 2240-2240 | 2240-2240 |
| hosted sigma 0.025 - sigma 1e-3, q = 2 | yes | 12 of 12 | 12 of 12 | 2240-2240 | 2240-2240 |
| hosted sigma 0.025 - sigma 1e-3, q = 4 | yes | 12 of 12 | 12 of 12 | 2240-2240 | 2240-2240 |

## pKGFN batches on Manu, first session (refined recommendation at cost <= 2240)

| comparison | published | published rule: mean d [95% CI], p | reproduces? | raw: mean d [95% CI], p | n | geometric means, raw (ratio) |
|---|---|---|---|---|---|---|
| pKGFN, MC pending - fantasy, q = 2 | -0.07 [-0.20, +0.06] | -0.07 [-0.20, +0.06], 0.336 | reproduced | -0.07 [-0.20, +0.06], 0.336 | 48 | 2.58e-04 / 3.00e-04 (0.86x) |
| pKGFN, MC pending - fantasy, q = 4 | -0.12 [-0.24, -0.02] | -0.12 [-0.24, -0.02], 0.040 | reproduced | -0.12 [-0.24, -0.01], 0.040 | 48 | 2.59e-04 / 3.41e-04 (0.76x) |
| pKGFN, MC pending - fantasy, q = 8 | -0.03 [-0.08, +0.02] | -0.03 [-0.08, +0.02], 0.322 | reproduced | -0.03 [-0.08, +0.02], 0.320 | 48 | 4.14e-04 / 4.43e-04 (0.94x) |

Other tests and robustness (raw regrets):

| comparison | t p | Wilcoxon p | sign-test p | first better / second better (ties) | median d | medians (ratio) | arithmetic means (ratio) | BCa 95% CI | 3 most extreme seeds (seed: d) | mean d (t p) without the 1 / 2 / 3 seeds most favorable to the effect | mean d (t p) floored at 1e-5 / 1e-4 [values below, first + second] |
|---|---|---|---|---|---|---|---|---|---|---|---|
| pKGFN, MC pending - fantasy, q = 2 | 0.328 | 0.395 | 0.312 | 28 / 20 (0) | -0.00 | 5.14e-04 / 5.14e-04 (1.00x) | 3.57e-04 / 3.91e-04 (0.91x) | [-0.21, +0.05] | 7: -1.70, 47: -1.16, 31: +1.03 | -0.03 (0.598) / -0.01 (0.912) / +0.01 (0.821) | -0.06 (0.306) [1+1] / -0.06 (0.197) [9+7] |
| pKGFN, MC pending - fantasy, q = 4 | 0.044 | 0.023 | 0.111 | 30 / 18 (0) | -0.00 | 5.14e-04 / 5.14e-04 (1.00x) | 3.59e-04 / 4.00e-04 (0.90x) | [-0.26, -0.03] | 38: -1.69, 42: -1.23, 22: -1.03 | -0.09 (0.080) / -0.06 (0.153) / -0.04 (0.290) | -0.12 (0.044) [0+0] / -0.06 (0.087) [10+3] |
| pKGFN, MC pending - fantasy, q = 8 | 0.311 | 0.036 | 0.029 | 32 / 16 (0) | -0.00 | 5.15e-04 / 5.16e-04 (1.00x) | 4.64e-04 / 4.76e-04 (0.97x) | [-0.09, +0.02] | 10: -0.75, 34: +0.61, 19: -0.53 | -0.01 (0.580) / -0.00 (0.925) / +0.01 (0.750) | -0.03 (0.311) [0+0] / -0.01 (0.669) [3+1] |

Pairing (does each seed start both arms from the same state and stop at the same cost?):

| comparison | same seed set | seeds with the same start record (to 1e-9) | seeds with identical final cost | final cost, first arm (min-max) | second arm |
|---|---|---|---|---|---|
| pKGFN, MC pending - fantasy, q = 2 | yes | 48 of 48 | 7 of 48 | 2155-2240 | 2155-2240 |
| pKGFN, MC pending - fantasy, q = 4 | yes | 48 of 48 | 2 of 48 | 2125-2240 | 2100-2240 |
| pKGFN, MC pending - fantasy, q = 8 | yes | 48 of 48 | 2 of 48 | 2010-2240 | 2035-2240 |

## Holm adjustments

Second session, the nine comparisons of `results/holm.json` (sign-flip p, raw / Holm):

| comparison | published mean | published p / Holm | published rule, recomputed: mean, p / Holm | raw regrets: mean, p / Holm | raw, Wilcoxon p / Holm |
|---|---|---|---|---|---|
| q = 2: MC pending - exact | -0.2305 | 0.210 / 1.000 | -0.2305, 0.211 / 1.000 | -0.2522, 0.210 / 1.000 | 0.384 / 1.000 |
| q = 2: exact - fitted | +0.1061 | 0.376 / 1.000 | +0.1061, 0.374 / 1.000 | +0.0851, 0.503 / 1.000 | 0.552 / 1.000 |
| q = 2: MC pending - fitted | -0.1244 | 0.460 / 1.000 | -0.1244, 0.462 / 1.000 | -0.1671, 0.355 / 1.000 | 0.788 / 1.000 |
| q = 4: MC pending - exact | +0.2120 | 0.139 / 0.836 | +0.2120, 0.139 / 0.836 | +0.2186, 0.137 / 0.821 | 0.148 / 0.887 |
| q = 4: exact - fitted | -0.2757 | 0.071 / 0.499 | -0.2757, 0.070 / 0.493 | -0.2848, 0.066 / 0.460 | 0.035 / 0.281 |
| q = 4: MC pending - fitted | -0.0636 | 0.714 / 1.000 | -0.0636, 0.713 / 1.000 | -0.0663, 0.702 / 1.000 | 0.851 / 1.000 |
| q = 8: MC pending - exact | +0.3280 | 0.015 / 0.132 | +0.3280, 0.015 / 0.135 | +0.3280, 0.014 / 0.126 | 0.029 / 0.262 |
| q = 8: exact - fitted | -0.3395 | 0.021 / 0.166 | -0.3395, 0.021 / 0.166 | -0.3395, 0.020 / 0.164 | 0.050 / 0.351 |
| q = 8: MC pending - fitted | -0.0115 | 0.934 / 1.000 | -0.0115, 0.934 / 1.000 | -0.0115, 0.934 / 1.000 | 0.803 / 1.000 |

Third session, Holm within each family as published:

| family | published rule: raw p -> Holm | raw regrets: raw p -> Holm |
|---|---|---|
| B over q = 12, 24 (published 0.009, < 0.001) | 0.009, < 0.001 -> 0.009, < 0.001 | 0.009, < 0.001 -> 0.009, < 0.001 |
| C over (a) - (d) and (a) - MAP, best evaluated point (published 0.002, < 0.001) | 0.002, < 0.001 -> 0.002, < 0.001 | 0.002, < 0.001 -> 0.002, < 0.001 |
| C over q = 2, 4, 8, best evaluated point (published 0.853, 0.084, 0.960) | 0.425, 0.028, 0.959 -> 0.850, 0.084, 0.959 | 0.426, 0.027, 0.959 -> 0.851, 0.082, 0.959 |
| C over q = 2, 4, 8, recommendation (published 1.000, 0.089, 1.000) | 0.718, 0.029, 0.945 -> 1.000, 0.088, 1.000 | 0.718, 0.029, 0.945 -> 1.000, 0.088, 1.000 |
| D over the four M > 8 cells (published 0.619, 0.298, 0.874, 0.908) | 0.207, 0.075, 0.438, 0.909 -> 0.622, 0.299, 0.876, 0.909 | 0.206, 0.075, 0.438, 0.908 -> 0.619, 0.300, 0.876, 0.908 |
| E over q = 2, 4, 8 against local starts (published 0.073, 0.128, 0.919) | 0.025, 0.063, 0.919 -> 0.074, 0.127, 0.919 | 0.092, 0.062, 0.919 -> 0.185, 0.185, 0.919 |

For scale only: one Holm family over all 18 third-session tests above (the published tables adjust within each question, which is what the questions' own criteria ask for):

| test | p (published rule) | Holm over all |
|---|---|---|
| MC pending - exact fantasy, q = 12 | 0.009 | 0.131 |
| MC pending - exact fantasy, q = 24 | < 0.001 | < 0.001 |
| (a) - (d), q = 1, best evaluated point by its noiseless value | 0.002 | 0.027 |
| (a) - MAP, q = 1, best evaluated point by its noiseless value | < 0.001 | < 0.001 |
| MC pending - fantasy (fitted noise), q = 2, best evaluated point | 0.425 | 1.000 |
| MC pending - fantasy (fitted noise), q = 4, best evaluated point | 0.028 | 0.364 |
| MC pending - fantasy (fitted noise), q = 8, best evaluated point | 0.959 | 1.000 |
| MC pending - fantasy (fitted noise), q = 2, recommendation | 0.718 | 1.000 |
| MC pending - fantasy (fitted noise), q = 4, recommendation | 0.029 | 0.364 |
| MC pending - fantasy (fitted noise), q = 8, recommendation | 0.945 | 1.000 |
| (a) - (d), Manu, M = 32 | 0.207 | 1.000 |
| (a) - (d), Manu, M = 64 | 0.075 | 0.748 |
| (a) - (d), 20-input Manu, M = 32 | 0.438 | 1.000 |
| (a) - (d), 20-input Manu, M = 64 | 0.909 | 1.000 |
| sample_around_best - local starts, q = 2 | 0.025 | 0.344 |
| sample_around_best - local starts, q = 4 | 0.063 | 0.698 |
| sample_around_best - local starts, q = 8 | 0.919 | 1.000 |
| MC pending - exact fantasy, q = 8, seeds 48-95 (the test fixed in advance) | 0.230 | 1.000 |

## Fixed in advance, or chosen after seeing data

Checked by hand against the git history and the issue 343 thread (not computed by this script):

- **Fixed in advance:** A's test. The progress comment on issue 343 carried the full statistic (best evaluated point at cost 2240, floored at 1e-6, one comparison, confirmed if the interval excludes 0 on the positive side) in its edit of 2026-12-15 20:06:50 UTC; A's first run started at 20:08:39 and the first one ended at 20:15:26 (provenance files).
- **Criteria stated before the runs:** B, C, D and E, in the open questions of `MCMC_DIMENSION.md` at `fba576a5` (2026-12-14 19:52 UTC); the third session's first job started 2026-12-15 20:06 UTC. C's criterion was only 'the same signs as on Manu'; which regret to headline (the best evaluated point by its noiseless value, the recommendation, or the best noisy observation) was not stated.
- **The 1e-6 floor** entered `orc/analyze.py` in `9748dc6d` (2026-12-12 08:14 UTC), before the first ORC run ended (08:25 UTC), so it was not tuned on the ORC results.
- **Chosen after seeing data:** every comparison of the first and second sessions (`MCMC_DIMENSION.md` says so for the nine of the second); the corrected qLogEI (`c94f9803`) and the local starts (`d45e5cea`), both added after the first runs showed fantasy models ahead; pKGFN's refined recommendation (`pkgfn_rec.py`), added after the grid floor of 0.0601 was seen; the third session's extensions (sample_around_best at q = 1, 12 and 24, the 256-sample control); the '2.6x' of PR 381 item 6.

## (a) against (d) on Manu at M = 32 and 64, the two averaged per seed (not published)

The two cells share seeds (the same initial designs), so they are not independent tests. Per-seed average of the two differences: mean -0.21 [-0.40, -0.02], t p = 0.036, sign-flip p = 0.035, Wilcoxon p = 0.032, (a) better in 30 of 48 seeds; correlation of the two cells' differences across seeds -0.02.

All four M > 8 cells (Manu and the 20-input Manu) averaged per seed: mean -0.14 [-0.34, +0.07], t p = 0.201, (a) better in 30 of 48 seeds. Both poolings were chosen in this audit, after seeing the cells, so they describe the data and are not tests.

## Compute (seconds after the initial fit, as each run recorded them)

| quoted in PR 381 | n | median s, first / second | ratio of medians | median of per-seed ratios |
|---|---|---|---|---|
| '0.6-0.8x': Manu, MC pending / fitted-noise fantasy, local starts, q = 2 | 48 | 498 / 655 | 0.76 | 0.79 |
| '0.6-0.8x': Manu, MC pending / fitted-noise fantasy, local starts, q = 4 | 48 | 340 / 534 | 0.64 | 0.63 |
| '0.6-0.8x': Manu, MC pending / fitted-noise fantasy, local starts, q = 8 | 48 | 295 / 495 | 0.60 | 0.60 |
| '0.35-0.5x': LPBF, MC pending / fantasy, q = 2 | 48 | 2808 / 5693 | 0.49 | 0.48 |
| '0.35-0.5x': LPBF, MC pending / fantasy, q = 4 | 48 | 2519 / 6645 | 0.38 | 0.36 |
| '0.35-0.5x': LPBF, MC pending / fantasy, q = 8 | 48 | 2655 / 7308 | 0.36 | 0.37 |
| '1.9x at q = 8': exact fantasy (second session) / MC pending (first session), q = 2 | 48 | 659 / 498 | 1.32 | 1.28 |
| '1.9x at q = 8': exact fantasy (second session) / MC pending (first session), q = 4 | 48 | 555 / 340 | 1.63 | 1.71 |
| '1.9x at q = 8': exact fantasy (second session) / MC pending (first session), q = 8 | 48 | 549 / 295 | 1.86 | 1.97 |
| '1.4x and 0.9x': exact fantasy / MC pending, q = 12 | 48 | 668 / 463 | 1.44 | 1.43 |
| '1.4x and 0.9x': exact fantasy / MC pending, q = 24 | 48 | 807 / 881 | 0.92 | 0.93 |
| '3.3x': MC pending with 256 samples / exact fantasy, q = 12 | 48 | 2193 / 668 | 3.28 | 3.07 |
| '1.2-1.5x': sample_around_best (third session) / local starts (first session), q = 1 | 48 | 973 / 867 | 1.12 | 1.09 |
| '1.2-1.5x': sample_around_best (third session) / local starts (first session), q = 2 | 48 | 590 / 498 | 1.19 | 1.16 |
| '1.2-1.5x': sample_around_best (third session) / local starts (first session), q = 4 | 48 | 449 / 340 | 1.32 | 1.30 |
| '1.2-1.5x': sample_around_best (third session) / local starts (first session), q = 8 | 48 | 457 / 295 | 1.55 | 1.49 |
| '1.2-1.5x': sample_around_best / local starts, q = 12 | 48 | 702 / 463 | 1.52 | 1.78 |
| '1.2-1.5x': sample_around_best / local starts, q = 24 | 48 | 1267 / 881 | 1.44 | 1.59 |
| '0.5-0.8x': pKGFN, MC pending / fantasy, q = 2 | 48 | 1784 / 2293 | 0.78 | 0.78 |
| '0.5-0.8x': pKGFN, MC pending / fantasy, q = 4 | 48 | 1302 / 2163 | 0.60 | 0.62 |
| '0.5-0.8x': pKGFN, MC pending / fantasy, q = 8 | 48 | 908 / 1823 | 0.50 | 0.49 |
| '(d) saves only 7-15%': (d) / (a), LPBF, EIFN | 48 | 2014 / 2375 | 0.85 | 0.84 |
| '(d) saves only 7-15%': (d) / (a), Manu, EIFN, M = 8 | 48 | 887 / 921 | 0.96 | 0.97 |
| '(d) saves only 7-15%': (d) / (a), Manu, pKGFN, M = 8 | 48 | 1933 / 2293 | 0.84 | 0.85 |
| '(d) saves only 7-15%': (d) / (a), 20-input Manu, EIFN, M = 8 | 24 | 995 / 1035 | 0.96 | 0.96 |
| '(d) saves only 7-15%': (d) / (a), 20-input Manu, pKGFN, M = 8 | 24 | 2593 / 3102 | 0.84 | 0.85 |
| '(d) saves only 7-15%': (d) / (a), Manu, EIFN, M = 32 | 48 | 1510 / 1645 | 0.92 | 0.93 |
| '(d) saves only 7-15%': (d) / (a), Manu, EIFN, M = 64 | 48 | 2068 / 2308 | 0.90 | 0.89 |
| '(d) saves only 7-15%': (d) / (a), 20-input Manu, EIFN, M = 32 | 48 | 2231 / 2394 | 0.93 | 0.92 |
| '(d) saves only 7-15%': (d) / (a), 20-input Manu, EIFN, M = 64 | 48 | 2826 / 3250 | 0.87 | 0.87 |

## Reruns of earlier arms in later sessions (is a cross-session pairing or time ratio safe?)

| rerun | against | seeds | identical final regret | identical regret history | rerun / original seconds, median (min-max) |
|---|---|---|---|---|---|
| second session, MC pending, local starts, q = 2 | first session | 8 | 8 | 8 | 0.85 (0.78-0.91) |
| second session, MC pending, local starts, q = 4 | first session | 8 | 8 | 8 | 0.87 (0.81-0.98) |
| second session, MC pending, local starts, q = 8 | first session | 8 | 8 | 8 | 0.88 (0.80-1.02) |
| second session, fitted-noise fantasy, local starts, q = 2 | first session | 8 | 8 | 8 | 0.91 (0.82-1.00) |
| second session, fitted-noise fantasy, local starts, q = 4 | first session | 8 | 8 | 8 | 0.93 (0.81-1.00) |
| second session, fitted-noise fantasy, local starts, q = 8 | first session | 8 | 8 | 8 | 0.95 (0.80-1.15) |
| third session, MC pending, local starts, q = 2 | first session | 8 | 8 | 8 | 0.92 (0.82-1.04) |
| third session, MC pending, local starts, q = 4 | first session | 8 | 8 | 8 | 0.98 (0.86-1.09) |
| third session, MC pending, local starts, q = 8 | first session | 8 | 8 | 8 | 1.09 (0.96-1.14) |

## LPBF network, q = 1: geometric-mean regret by scoring rule (48 seeds)

`regret_best_observed` is the evaluated point with the best noiseless objective, which an experimenter who only sees noisy outputs cannot pick out; `regret_recommended` is the model's posterior-mean maximizer over 1024 Sobol points and the evaluated points; `regret_best_noisy` is the evaluated point with the best noisy observation.

| arm | after the 16-point design: best evaluated (noiseless) / recommendation / best noisy | at the budget: best evaluated (noiseless) / recommendation / best noisy |
|---|---|---|
| (a) | 5.83e-02 / 2.48e-02 / 7.61e-02 | 1.98e-03 / 4.66e-03 / 1.22e-02 |
| (d) | 5.83e-02 / 3.32e-02 / 7.61e-02 | 3.13e-03 / 8.32e-03 / 1.95e-02 |
| MAP | 5.83e-02 / 3.37e-02 / 7.61e-02 | 9.80e-03 / 1.78e-02 / 2.35e-02 |

Ratios at the budget, (d) / (a) and MAP / (a): best evaluated (noiseless) 1.58x and 4.95x; recommendation 1.79x and 3.81x; best noisy 1.60x and 1.92x.

The same comparison on the 16-point design, before any BO step (all three arms have the same data; (a) and (d) the same NUTS draws), and how much the gap grows by the budget (recommendation regret, paired log10):

| comparison | on the design: mean d [95% CI], t p | identical recommendations | at the budget | growth over the run: mean [95% CI], t p |
|---|---|---|---|---|
| (a) - (d) | -0.13 [-0.21, -0.05], 0.004 | 22 of 48 | -0.25 | -0.13 [-0.35, +0.10], 0.279 |
| (a) - MAP | -0.13 [-0.22, -0.05], 0.004 | 7 of 48 | -0.58 | -0.45 [-0.68, -0.22], < 0.001 |

## pKGFN on Manu: the refined recommendation at the budget

The true optimum has x4 = -0.9551. A recommendation with x4 on the bound (-1) and the other inputs right has regret 5.14e-4.

| arm | seeds | geometric mean | median | within 1% of 5.14e-4 | with x4 <= -0.999 | below 1e-4 | cost at the scored state, min / median / max | replay matched the run at every checkpoint |
|---|---|---|---|---|---|---|---|---|
| Manu, q = 1, pending | 48 | 3.57e-04 | 5.14e-04 | 25 | 26 | 2 | 2205 / 2235 / 2240 | 48 of 48 |
| Manu, q = 1, pending_point | 48 | 3.84e-04 | 5.14e-04 | 28 | 30 | 0 | 2200 / 2235 / 2240 | 48 of 48 |
| Manu, q = 1, pending_map | 48 | 6.26e-04 | 5.14e-04 | 28 | 39 | 2 | 2200 / 2235 / 2240 | 48 of 48 |
| Manu, q = 2, pending | 48 | 2.58e-04 | 5.14e-04 | 27 | 27 | 9 | 2155 / 2230 / 2240 | 48 of 48 |
| Manu, q = 2, fantasy | 48 | 3.00e-04 | 5.14e-04 | 31 | 31 | 7 | 2155 / 2230 / 2240 | 48 of 48 |
| Manu, q = 4, pending | 48 | 2.59e-04 | 5.14e-04 | 24 | 25 | 10 | 2125 / 2215 / 2240 | 48 of 48 |
| Manu, q = 4, fantasy | 48 | 3.41e-04 | 5.14e-04 | 26 | 29 | 3 | 2100 / 2220 / 2240 | 48 of 48 |
| Manu, q = 8, pending | 48 | 4.14e-04 | 5.15e-04 | 29 | 36 | 3 | 2010 / 2165 / 2240 | 48 of 48 |
| Manu, q = 8, fantasy | 48 | 4.43e-04 | 5.16e-04 | 24 | 40 | 1 | 2035 / 2195 / 2240 | 48 of 48 |
| 20-input Manu, q = 1, pending | 24 | 3.54e-04 | 5.14e-04 | 14 | 14 | 1 | 2200 / 2235 / 2240 | 24 of 24 |
| 20-input Manu, q = 1, pending_point | 24 | 4.10e-04 | 5.14e-04 | 20 | 20 | 1 | 2200 / 2240 / 2240 | 24 of 24 |
| 20-input Manu, q = 1, pending_map | 24 | 5.58e-03 | 2.31e-03 | 0 | 0 | 0 | 2200 / 2235 / 2240 | 24 of 24 |

## Regret values: zero, negative, non-finite, below the published floor

| folder | files | regret values read | zero | negative | non-finite | below 1e-6 | smallest (field, file) |
|---|---|---|---|---|---|---|---|
| first session (`orc/results/step3`) | 2304 | 72901 | 0 | 0 | 0 | 74 | 2.703e-08 (`regret_recommended`, `orc/results/step3/eifn/q2/pending_local_seed15.json`) |
| first session, 20-input Manu (`orc/results/step3_hd8`) | 216 | 17113 | 0 | 0 | 0 | 2 | 8.441e-07 (`regret_best_observed`, `orc/results/step3_hd8/eifn/q1/pending_seed5.json`) |
| second session (`orc/results_fixed_fantasy/step3`) | 192 | 3072 | 0 | 0 | 0 | 12 | 4.298e-08 (`regret_recommended`, `orc/results_fixed_fantasy/step3/eifn/q2/fantasy_local_seed31.json`) |
| third session (`orc/results_followup`) | 1524 | 45588 | 0 | 0 | 0 | 45 | 1.571e-07 (`regret_best_observed`, `orc/results_followup/c_lpbf_nowin/eifn/q1/pending_seed0.json`) |
| hosted (`results/mcmc_batch`) | 173 | 2902 | 0 | 0 | 0 | 11 | 3.607e-07 (`regret_recommended`, `results/mcmc_batch/fixed_fantasy/eifn/q4/fantasy_local_seed10.json`) |

No run beats the optimum its regret is measured against. `audit/recompute_343_optimum_check.py` polishes the Manu optimum with tight tolerances and from a new 2^16-point scan: the stored f* is short of the best value found by 2.3e-13, so regrets between 1e-8 and 1e-6 are real differences, and the 1e-6 floor is a choice of the analysis, not a limit of the optimum.

