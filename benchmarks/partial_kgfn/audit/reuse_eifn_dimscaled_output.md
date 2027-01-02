# EIFN on powders it already has, against EIFN with a new powder every time (MAP arm)

Written by `audit/reuse_eifn_rerun.py`. 21 seeds with both arms (21 reuse runs, 48 unrestricted). The same MAP fit (BoTorch 0.17.2 default priors), design, incumbent and acquisition function.
d = log10 regret, reuse minus unrestricted, paired by seed: mean [95% bootstrap interval], sign-flip p,
seeds on which reuse is lower.

## Per evaluation: both arms after n evaluations

| n | score | reuse x 1e-3 (geometric mean) | unrestricted x 1e-3 | d |
|---|---|---|---|---|
| 4 | the model's recommendation (C's rule) | 17.50 | 18.47 | -0.02 [-0.21, +0.14], p = 0.799, 7 of 21 lower, 1.06x |
| 4 | the point with the best measured objective | 13.34 | 18.98 | -0.15 [-0.37, +0.05], p = 0.171, 12 of 21 lower, 1.42x |
| 4 | best evaluated point, noiseless (oracle) | 8.65 | 12.01 | -0.14 [-0.29, -0.01], p = 0.064, 11 of 21 lower, 1.39x |
| 8 | the model's recommendation (C's rule) | 14.08 | 14.91 | -0.02 [-0.23, +0.17], p = 0.816, 10 of 21 lower, 1.06x |
| 8 | the point with the best measured objective | 12.54 | 17.81 | -0.15 [-0.35, +0.05], p = 0.164, 13 of 21 lower, 1.42x |
| 8 | best evaluated point, noiseless (oracle) | 7.59 | 8.92 | -0.07 [-0.24, +0.10], p = 0.446, 11 of 21 lower, 1.17x |
| 12 | the model's recommendation (C's rule) | 12.03 | 12.39 | -0.01 [-0.23, +0.19], p = 0.911, 10 of 21 lower, 1.03x |
| 12 | the point with the best measured objective | 19.51 | 16.70 | +0.07 [-0.17, +0.31], p = 0.603, 8 of 21 lower, 1.17x |
| 12 | best evaluated point, noiseless (oracle) | 5.93 | 6.29 | -0.03 [-0.21, +0.16], p = 0.792, 11 of 21 lower, 1.06x |
| 16 | the model's recommendation (C's rule) | 9.40 | 17.03 | -0.26 [-0.47, -0.06], p = 0.026, 14 of 21 lower, 1.81x |
| 16 | the point with the best measured objective | 21.44 | 23.23 | -0.04 [-0.28, +0.20], p = 0.787, 8 of 21 lower, 1.08x |
| 16 | best evaluated point, noiseless (oracle) | 4.04 | 5.68 | -0.15 [-0.31, +0.01], p = 0.102, 11 of 21 lower, 1.40x |
| 20 | the model's recommendation (C's rule) | 9.20 | 11.65 | -0.10 [-0.41, +0.22], p = 0.534, 12 of 21 lower, 1.27x |
| 20 | the point with the best measured objective | 24.66 | 24.45 | +0.00 [-0.24, +0.26], p = 0.978, 9 of 21 lower, 1.01x |
| 20 | best evaluated point, noiseless (oracle) | 3.83 | 4.55 | -0.08 [-0.23, +0.08], p = 0.371, 10 of 21 lower, 1.19x |
| 24 | the model's recommendation (C's rule) | 10.37 | 10.51 | -0.01 [-0.29, +0.29], p = 0.969, 12 of 21 lower, 1.01x |
| 24 | the point with the best measured objective | 23.60 | 26.18 | -0.05 [-0.26, +0.20], p = 0.717, 10 of 21 lower, 1.11x |
| 24 | best evaluated point, noiseless (oracle) | 3.52 | 4.30 | -0.09 [-0.24, +0.07], p = 0.296, 11 of 21 lower, 1.22x |

## At equal spend: reuse at 750 an evaluation against unrestricted at 1051

| unrestricted evaluations (spend in full passes) | reuse evaluations at that spend | score | reuse x 1e-3 | unrestricted x 1e-3 | d |
|---|---|---|---|---|---|
| 8 | 11 | the model's recommendation (C's rule) | 11.81 | 14.91 | -0.10 [-0.30, +0.09], p = 0.331, 12 of 21 lower, 1.26x |
| 8 | 11 | the point with the best measured objective | 16.86 | 17.81 | -0.02 [-0.22, +0.18], p = 0.825, 11 of 21 lower, 1.06x |
| 8 | 11 | best evaluated point, noiseless (oracle) | 6.27 | 8.92 | -0.15 [-0.32, +0.02], p = 0.098, 12 of 21 lower, 1.42x |
| 12 | 16 | the model's recommendation (C's rule) | 9.40 | 12.39 | -0.12 [-0.34, +0.09], p = 0.291, 12 of 21 lower, 1.32x |
| 12 | 16 | the point with the best measured objective | 21.44 | 16.70 | +0.11 [-0.18, +0.39], p = 0.470, 7 of 21 lower, 1.28x |
| 12 | 16 | best evaluated point, noiseless (oracle) | 4.04 | 6.29 | -0.19 [-0.35, -0.03], p = 0.035, 13 of 21 lower, 1.55x |
| 16 | 22 | the model's recommendation (C's rule) | 7.24 | 17.03 | -0.37 [-0.58, -0.16], p = 0.003, 16 of 21 lower, 2.35x |
| 16 | 22 | the point with the best measured objective | 25.79 | 23.23 | +0.05 [-0.16, +0.25], p = 0.679, 8 of 21 lower, 1.11x |
| 16 | 22 | best evaluated point, noiseless (oracle) | 3.56 | 5.68 | -0.20 [-0.36, -0.06], p = 0.018, 13 of 21 lower, 1.60x |
| 20 | 28 | the model's recommendation (C's rule) | 8.11 | 11.65 | -0.16 [-0.43, +0.12], p = 0.282, 13 of 21 lower, 1.44x |
| 20 | 28 | the point with the best measured objective | 19.58 | 24.45 | -0.10 [-0.33, +0.17], p = 0.474, 12 of 21 lower, 1.25x |
| 20 | 28 | best evaluated point, noiseless (oracle) | 2.99 | 4.55 | -0.18 [-0.34, -0.02], p = 0.045, 14 of 21 lower, 1.52x |
| 24 | 33 | the model's recommendation (C's rule) | 7.45 | 10.51 | -0.15 [-0.41, +0.12], p = 0.290, 14 of 21 lower, 1.41x |
| 24 | 33 | the point with the best measured objective | 23.60 | 26.18 | -0.05 [-0.27, +0.20], p = 0.723, 12 of 21 lower, 1.11x |
| 24 | 33 | best evaluated point, noiseless (oracle) | 2.69 | 4.30 | -0.20 [-0.36, -0.04], p = 0.026, 15 of 21 lower, 1.60x |

## Averaged over the second half of the run

Each seed's mean of d over unrestricted n = 13 to 24 (reuse at the same spend, or at the same n), then over seeds.

| score | at equal spend | at equal numbers of evaluations |
|---|---|---|
| the model's recommendation (C's rule) | -0.15 [-0.34, +0.06], p = 0.167, 12 of 21 lower, 1.40x | -0.10 [-0.31, +0.12], p = 0.393, 11 of 21 lower, 1.25x |
| the point with the best measured objective | -0.01 [-0.20, +0.19], p = 0.954, 10 of 21 lower, 1.01x | +0.01 [-0.19, +0.22], p = 0.898, 9 of 21 lower, 1.03x |
| best evaluated point, noiseless (oracle) | -0.19 [-0.33, -0.05], p = 0.020, 14 of 21 lower, 1.55x | -0.09 [-0.24, +0.05], p = 0.229, 10 of 21 lower, 1.24x |

The reuse arm printed on a median of 9 of the 16 design powders per run (range 6 to 13).

