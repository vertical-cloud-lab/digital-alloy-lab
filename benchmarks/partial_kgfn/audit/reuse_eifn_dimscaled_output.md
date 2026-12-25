# EIFN on powders it already has, against EIFN with a new powder every time (MAP arm)

Written by `audit/reuse_eifn_rerun.py`. 19 seeds with both arms (19 reuse runs, 48 unrestricted). The same MAP fit (BoTorch 0.17.2 default priors), design, incumbent and acquisition function.
d = log10 regret, reuse minus unrestricted, paired by seed: mean [95% bootstrap interval], sign-flip p,
seeds on which reuse is lower.

## Per evaluation: both arms after n evaluations

| n | score | reuse x 1e-3 (geometric mean) | unrestricted x 1e-3 | d |
|---|---|---|---|---|
| 4 | the model's recommendation (C's rule) | 19.02 | 19.96 | -0.02 [-0.20, +0.14], p = 0.825, 6 of 19 lower, 1.05x |
| 4 | the point with the best measured objective | 15.61 | 21.14 | -0.13 [-0.36, +0.08], p = 0.276, 10 of 19 lower, 1.35x |
| 4 | best evaluated point, noiseless (oracle) | 9.66 | 12.74 | -0.12 [-0.28, +0.02], p = 0.141, 9 of 19 lower, 1.32x |
| 8 | the model's recommendation (C's rule) | 14.96 | 15.31 | -0.01 [-0.22, +0.20], p = 0.928, 9 of 19 lower, 1.02x |
| 8 | the point with the best measured objective | 14.57 | 18.88 | -0.11 [-0.32, +0.10], p = 0.311, 11 of 19 lower, 1.30x |
| 8 | best evaluated point, noiseless (oracle) | 8.37 | 9.38 | -0.05 [-0.24, +0.14], p = 0.616, 9 of 19 lower, 1.12x |
| 12 | the model's recommendation (C's rule) | 13.92 | 13.03 | +0.03 [-0.21, +0.24], p = 0.813, 8 of 19 lower, 1.07x |
| 12 | the point with the best measured objective | 21.07 | 18.40 | +0.06 [-0.20, +0.33], p = 0.680, 7 of 19 lower, 1.15x |
| 12 | best evaluated point, noiseless (oracle) | 6.36 | 6.37 | -0.00 [-0.20, +0.20], p = 0.995, 9 of 19 lower, 1.00x |
| 16 | the model's recommendation (C's rule) | 9.55 | 16.88 | -0.25 [-0.48, -0.03], p = 0.051, 12 of 19 lower, 1.77x |
| 16 | the point with the best measured objective | 20.47 | 23.80 | -0.07 [-0.34, +0.19], p = 0.644, 8 of 19 lower, 1.16x |
| 16 | best evaluated point, noiseless (oracle) | 4.17 | 5.93 | -0.15 [-0.32, +0.02], p = 0.114, 10 of 19 lower, 1.42x |
| 20 | the model's recommendation (C's rule) | 8.91 | 11.89 | -0.13 [-0.40, +0.16], p = 0.404, 11 of 19 lower, 1.33x |
| 20 | the point with the best measured objective | 24.71 | 23.26 | +0.03 [-0.24, +0.30], p = 0.856, 7 of 19 lower, 1.06x |
| 20 | best evaluated point, noiseless (oracle) | 3.93 | 4.65 | -0.07 [-0.24, +0.10], p = 0.416, 9 of 19 lower, 1.18x |
| 24 | the model's recommendation (C's rule) | 10.64 | 11.49 | -0.03 [-0.33, +0.26], p = 0.832, 11 of 19 lower, 1.08x |
| 24 | the point with the best measured objective | 23.54 | 25.08 | -0.03 [-0.27, +0.24], p = 0.842, 8 of 19 lower, 1.07x |
| 24 | best evaluated point, noiseless (oracle) | 3.57 | 4.37 | -0.09 [-0.25, +0.08], p = 0.334, 10 of 19 lower, 1.22x |

## At equal spend: reuse at 750 an evaluation against unrestricted at 1051

| unrestricted evaluations (spend in full passes) | reuse evaluations at that spend | score | reuse x 1e-3 | unrestricted x 1e-3 | d |
|---|---|---|---|---|---|
| 8 | 11 | the model's recommendation (C's rule) | 12.31 | 15.31 | -0.09 [-0.30, +0.10], p = 0.390, 11 of 19 lower, 1.24x |
| 8 | 11 | the point with the best measured objective | 17.94 | 18.88 | -0.02 [-0.24, +0.20], p = 0.849, 10 of 19 lower, 1.05x |
| 8 | 11 | best evaluated point, noiseless (oracle) | 6.77 | 9.38 | -0.14 [-0.33, +0.04], p = 0.161, 10 of 19 lower, 1.39x |
| 12 | 16 | the model's recommendation (C's rule) | 9.55 | 13.03 | -0.14 [-0.36, +0.07], p = 0.251, 11 of 19 lower, 1.37x |
| 12 | 16 | the point with the best measured objective | 20.47 | 18.40 | +0.05 [-0.25, +0.34], p = 0.770, 7 of 19 lower, 1.11x |
| 12 | 16 | best evaluated point, noiseless (oracle) | 4.17 | 6.37 | -0.18 [-0.35, -0.01], p = 0.063, 11 of 19 lower, 1.53x |
| 16 | 22 | the model's recommendation (C's rule) | 7.94 | 16.88 | -0.33 [-0.54, -0.11], p = 0.010, 14 of 19 lower, 2.13x |
| 16 | 22 | the point with the best measured objective | 25.97 | 23.80 | +0.04 [-0.20, +0.26], p = 0.753, 7 of 19 lower, 1.09x |
| 16 | 22 | best evaluated point, noiseless (oracle) | 3.62 | 5.93 | -0.21 [-0.37, -0.06], p = 0.019, 12 of 19 lower, 1.64x |
| 20 | 28 | the model's recommendation (C's rule) | 8.34 | 11.89 | -0.15 [-0.40, +0.12], p = 0.275, 12 of 19 lower, 1.43x |
| 20 | 28 | the point with the best measured objective | 19.15 | 23.26 | -0.08 [-0.35, +0.20], p = 0.571, 10 of 19 lower, 1.21x |
| 20 | 28 | best evaluated point, noiseless (oracle) | 2.98 | 4.65 | -0.19 [-0.36, -0.01], p = 0.050, 13 of 19 lower, 1.56x |
| 24 | 33 | the model's recommendation (C's rule) | 7.20 | 11.49 | -0.20 [-0.47, +0.08], p = 0.171, 13 of 19 lower, 1.60x |
| 24 | 33 | the point with the best measured objective | 24.79 | 25.08 | -0.01 [-0.24, +0.25], p = 0.970, 10 of 19 lower, 1.01x |
| 24 | 33 | best evaluated point, noiseless (oracle) | 2.66 | 4.37 | -0.21 [-0.38, -0.04], p = 0.029, 14 of 19 lower, 1.64x |

## Averaged over the second half of the run

Each seed's mean of d over unrestricted n = 13 to 24 (reuse at the same spend, or at the same n), then over seeds.

| score | at equal spend | at equal numbers of evaluations |
|---|---|---|
| the model's recommendation (C's rule) | -0.17 [-0.36, +0.03], p = 0.123, 11 of 19 lower, 1.48x | -0.11 [-0.31, +0.10], p = 0.351, 10 of 19 lower, 1.27x |
| the point with the best measured objective | -0.01 [-0.23, +0.20], p = 0.911, 9 of 19 lower, 1.03x | -0.00 [-0.23, +0.22], p = 0.969, 9 of 19 lower, 1.01x |
| best evaluated point, noiseless (oracle) | -0.20 [-0.34, -0.04], p = 0.022, 13 of 19 lower, 1.58x | -0.09 [-0.24, +0.06], p = 0.267, 9 of 19 lower, 1.24x |

The reuse arm printed on a median of 9 of the 16 design powders per run (range 6 to 13).

