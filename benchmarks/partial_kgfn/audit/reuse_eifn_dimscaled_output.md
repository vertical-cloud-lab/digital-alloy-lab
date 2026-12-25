# EIFN on powders it already has, against EIFN with a new powder every time (MAP arm)

Written by `audit/reuse_eifn_rerun.py`. 15 seeds with both arms (15 reuse runs, 48 unrestricted). The same MAP fit (BoTorch 0.17.2 default priors), design, incumbent and acquisition function.
d = log10 regret, reuse minus unrestricted, paired by seed: mean [95% bootstrap interval], sign-flip p,
seeds on which reuse is lower.

## Per evaluation: both arms after n evaluations

| n | score | reuse x 1e-3 (geometric mean) | unrestricted x 1e-3 | d |
|---|---|---|---|---|
| 4 | the model's recommendation (C's rule) | 19.60 | 17.52 | +0.05 [-0.11, +0.21], p = 0.577, 4 of 15 lower, 1.12x |
| 4 | the point with the best measured objective | 15.26 | 18.83 | -0.09 [-0.32, +0.14], p = 0.467, 8 of 15 lower, 1.23x |
| 4 | best evaluated point, noiseless (oracle) | 8.79 | 11.09 | -0.10 [-0.24, +0.04], p = 0.193, 8 of 15 lower, 1.26x |
| 8 | the model's recommendation (C's rule) | 15.83 | 14.31 | +0.04 [-0.18, +0.27], p = 0.720, 6 of 15 lower, 1.11x |
| 8 | the point with the best measured objective | 14.47 | 16.44 | -0.06 [-0.27, +0.18], p = 0.647, 8 of 15 lower, 1.14x |
| 8 | best evaluated point, noiseless (oracle) | 7.96 | 8.12 | -0.01 [-0.19, +0.19], p = 0.932, 7 of 15 lower, 1.02x |
| 12 | the model's recommendation (C's rule) | 11.92 | 11.94 | -0.00 [-0.25, +0.21], p = 0.996, 7 of 15 lower, 1.00x |
| 12 | the point with the best measured objective | 19.31 | 17.03 | +0.05 [-0.23, +0.36], p = 0.740, 6 of 15 lower, 1.13x |
| 12 | best evaluated point, noiseless (oracle) | 5.63 | 5.59 | +0.00 [-0.21, +0.22], p = 0.980, 7 of 15 lower, 1.01x |
| 16 | the model's recommendation (C's rule) | 8.45 | 16.30 | -0.29 [-0.54, -0.05], p = 0.045, 10 of 15 lower, 1.93x |
| 16 | the point with the best measured objective | 18.62 | 25.03 | -0.13 [-0.45, +0.18], p = 0.437, 7 of 15 lower, 1.34x |
| 16 | best evaluated point, noiseless (oracle) | 4.47 | 5.14 | -0.06 [-0.23, +0.11], p = 0.513, 7 of 15 lower, 1.15x |
| 20 | the model's recommendation (C's rule) | 7.64 | 10.67 | -0.14 [-0.45, +0.19], p = 0.404, 9 of 15 lower, 1.40x |
| 20 | the point with the best measured objective | 23.63 | 24.31 | -0.01 [-0.32, +0.32], p = 0.942, 6 of 15 lower, 1.03x |
| 20 | best evaluated point, noiseless (oracle) | 4.15 | 4.47 | -0.03 [-0.21, +0.16], p = 0.748, 7 of 15 lower, 1.08x |
| 24 | the model's recommendation (C's rule) | 9.57 | 10.46 | -0.04 [-0.38, +0.31], p = 0.830, 9 of 15 lower, 1.09x |
| 24 | the point with the best measured objective | 20.70 | 25.19 | -0.09 [-0.37, +0.24], p = 0.618, 8 of 15 lower, 1.22x |
| 24 | best evaluated point, noiseless (oracle) | 3.69 | 4.13 | -0.05 [-0.22, +0.14], p = 0.616, 8 of 15 lower, 1.12x |

## At equal spend: reuse at 750 an evaluation against unrestricted at 1051

| unrestricted evaluations (spend in full passes) | reuse evaluations at that spend | score | reuse x 1e-3 | unrestricted x 1e-3 | d |
|---|---|---|---|---|---|
| 8 | 11 | the model's recommendation (C's rule) | 12.37 | 14.31 | -0.06 [-0.29, +0.15], p = 0.596, 8 of 15 lower, 1.16x |
| 8 | 11 | the point with the best measured objective | 18.83 | 16.44 | +0.06 [-0.17, +0.30], p = 0.646, 7 of 15 lower, 1.15x |
| 8 | 11 | best evaluated point, noiseless (oracle) | 6.09 | 8.12 | -0.13 [-0.31, +0.07], p = 0.241, 8 of 15 lower, 1.33x |
| 12 | 16 | the model's recommendation (C's rule) | 8.45 | 11.94 | -0.15 [-0.36, +0.05], p = 0.187, 10 of 15 lower, 1.41x |
| 12 | 16 | the point with the best measured objective | 18.62 | 17.03 | +0.04 [-0.30, +0.37], p = 0.834, 6 of 15 lower, 1.09x |
| 12 | 16 | best evaluated point, noiseless (oracle) | 4.47 | 5.59 | -0.10 [-0.27, +0.08], p = 0.314, 8 of 15 lower, 1.25x |
| 16 | 22 | the model's recommendation (C's rule) | 6.61 | 16.30 | -0.39 [-0.62, -0.16], p = 0.006, 12 of 15 lower, 2.47x |
| 16 | 22 | the point with the best measured objective | 24.47 | 25.03 | -0.01 [-0.29, +0.25], p = 0.945, 6 of 15 lower, 1.02x |
| 16 | 22 | best evaluated point, noiseless (oracle) | 3.75 | 5.14 | -0.14 [-0.29, +0.02], p = 0.113, 9 of 15 lower, 1.37x |
| 20 | 28 | the model's recommendation (C's rule) | 8.57 | 10.67 | -0.10 [-0.41, +0.23], p = 0.574, 9 of 15 lower, 1.25x |
| 20 | 28 | the point with the best measured objective | 17.20 | 24.31 | -0.15 [-0.45, +0.19], p = 0.395, 9 of 15 lower, 1.41x |
| 20 | 28 | best evaluated point, noiseless (oracle) | 3.13 | 4.47 | -0.15 [-0.33, +0.04], p = 0.135, 11 of 15 lower, 1.43x |
| 24 | 33 | the model's recommendation (C's rule) | 5.85 | 10.46 | -0.25 [-0.57, +0.08], p = 0.164, 11 of 15 lower, 1.79x |
| 24 | 33 | the point with the best measured objective | 23.85 | 25.19 | -0.02 [-0.31, +0.29], p = 0.888, 9 of 15 lower, 1.06x |
| 24 | 33 | best evaluated point, noiseless (oracle) | 2.71 | 4.13 | -0.18 [-0.35, +0.01], p = 0.079, 12 of 15 lower, 1.52x |

## Averaged over the second half of the run

Each seed's mean of d over unrestricted n = 13 to 24 (reuse at the same spend, or at the same n), then over seeds.

| score | at equal spend | at equal numbers of evaluations |
|---|---|---|
| the model's recommendation (C's rule) | -0.21 [-0.44, +0.03], p = 0.115, 9 of 15 lower, 1.61x | -0.14 [-0.37, +0.09], p = 0.263, 8 of 15 lower, 1.39x |
| the point with the best measured objective | -0.06 [-0.31, +0.19], p = 0.646, 8 of 15 lower, 1.15x | -0.05 [-0.31, +0.21], p = 0.706, 8 of 15 lower, 1.13x |
| best evaluated point, noiseless (oracle) | -0.14 [-0.28, +0.02], p = 0.108, 10 of 15 lower, 1.37x | -0.04 [-0.20, +0.13], p = 0.659, 6 of 15 lower, 1.09x |

The reuse arm printed on a median of 10 of the 16 design powders per run (range 7 to 13).

