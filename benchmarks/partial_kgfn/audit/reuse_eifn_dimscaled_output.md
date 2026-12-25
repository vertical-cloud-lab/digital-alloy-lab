# EIFN on powders it already has, against EIFN with a new powder every time (MAP arm)

Written by `audit/reuse_eifn_rerun.py`. 13 seeds with both arms (13 reuse runs, 48 unrestricted). The same MAP fit (BoTorch 0.17.2 default priors), design, incumbent and acquisition function.
d = log10 regret, reuse minus unrestricted, paired by seed: mean [95% bootstrap interval], sign-flip p,
seeds on which reuse is lower.

## Per evaluation: both arms after n evaluations

| n | score | reuse x 1e-3 (geometric mean) | unrestricted x 1e-3 | d |
|---|---|---|---|---|
| 4 | the model's recommendation (C's rule) | 20.46 | 17.39 | +0.07 [-0.10, +0.24], p = 0.466, 3 of 13 lower, 1.18x |
| 4 | the point with the best measured objective | 15.33 | 18.53 | -0.08 [-0.34, +0.19], p = 0.564, 7 of 13 lower, 1.21x |
| 4 | best evaluated point, noiseless (oracle) | 8.12 | 10.72 | -0.12 [-0.27, +0.04], p = 0.175, 8 of 13 lower, 1.32x |
| 8 | the model's recommendation (C's rule) | 16.00 | 13.65 | +0.07 [-0.18, +0.33], p = 0.626, 5 of 13 lower, 1.17x |
| 8 | the point with the best measured objective | 14.41 | 16.37 | -0.06 [-0.30, +0.21], p = 0.688, 7 of 13 lower, 1.14x |
| 8 | best evaluated point, noiseless (oracle) | 7.47 | 7.97 | -0.03 [-0.23, +0.21], p = 0.811, 7 of 13 lower, 1.07x |
| 12 | the model's recommendation (C's rule) | 11.83 | 12.25 | -0.02 [-0.30, +0.24], p = 0.923, 7 of 13 lower, 1.04x |
| 12 | the point with the best measured objective | 19.54 | 17.05 | +0.06 [-0.26, +0.41], p = 0.751, 5 of 13 lower, 1.15x |
| 12 | best evaluated point, noiseless (oracle) | 5.55 | 5.17 | +0.03 [-0.20, +0.27], p = 0.809, 6 of 13 lower, 1.07x |
| 16 | the model's recommendation (C's rule) | 7.97 | 15.61 | -0.29 [-0.58, -0.03], p = 0.066, 9 of 13 lower, 1.96x |
| 16 | the point with the best measured objective | 18.65 | 26.58 | -0.15 [-0.50, +0.19], p = 0.410, 6 of 13 lower, 1.43x |
| 16 | best evaluated point, noiseless (oracle) | 4.26 | 4.90 | -0.06 [-0.26, +0.13], p = 0.560, 6 of 13 lower, 1.15x |
| 20 | the model's recommendation (C's rule) | 6.60 | 11.81 | -0.25 [-0.57, +0.10], p = 0.176, 9 of 13 lower, 1.79x |
| 20 | the point with the best measured objective | 24.27 | 23.86 | +0.01 [-0.34, +0.38], p = 0.975, 5 of 13 lower, 1.02x |
| 20 | best evaluated point, noiseless (oracle) | 3.91 | 4.36 | -0.05 [-0.24, +0.17], p = 0.677, 7 of 13 lower, 1.11x |
| 24 | the model's recommendation (C's rule) | 8.56 | 11.55 | -0.13 [-0.48, +0.25], p = 0.521, 9 of 13 lower, 1.35x |
| 24 | the point with the best measured objective | 20.01 | 24.85 | -0.09 [-0.43, +0.29], p = 0.635, 7 of 13 lower, 1.24x |
| 24 | best evaluated point, noiseless (oracle) | 3.67 | 4.04 | -0.04 [-0.24, +0.17], p = 0.708, 7 of 13 lower, 1.10x |

## At equal spend: reuse at 750 an evaluation against unrestricted at 1051

| unrestricted evaluations (spend in full passes) | reuse evaluations at that spend | score | reuse x 1e-3 | unrestricted x 1e-3 | d |
|---|---|---|---|---|---|
| 8 | 11 | the model's recommendation (C's rule) | 11.61 | 13.65 | -0.07 [-0.32, +0.17], p = 0.607, 7 of 13 lower, 1.18x |
| 8 | 11 | the point with the best measured objective | 19.54 | 16.37 | +0.08 [-0.18, +0.36], p = 0.600, 6 of 13 lower, 1.19x |
| 8 | 11 | best evaluated point, noiseless (oracle) | 5.55 | 7.97 | -0.16 [-0.36, +0.08], p = 0.199, 8 of 13 lower, 1.44x |
| 12 | 16 | the model's recommendation (C's rule) | 7.97 | 12.25 | -0.19 [-0.41, +0.05], p = 0.153, 10 of 13 lower, 1.54x |
| 12 | 16 | the point with the best measured objective | 18.65 | 17.05 | +0.04 [-0.34, +0.42], p = 0.853, 5 of 13 lower, 1.09x |
| 12 | 16 | best evaluated point, noiseless (oracle) | 4.26 | 5.17 | -0.08 [-0.27, +0.11], p = 0.408, 7 of 13 lower, 1.22x |
| 16 | 22 | the model's recommendation (C's rule) | 6.40 | 15.61 | -0.39 [-0.65, -0.12], p = 0.018, 10 of 13 lower, 2.44x |
| 16 | 22 | the point with the best measured objective | 24.27 | 26.58 | -0.04 [-0.35, +0.25], p = 0.805, 5 of 13 lower, 1.10x |
| 16 | 22 | best evaluated point, noiseless (oracle) | 3.73 | 4.90 | -0.12 [-0.29, +0.06], p = 0.222, 7 of 13 lower, 1.31x |
| 20 | 28 | the model's recommendation (C's rule) | 7.53 | 11.81 | -0.20 [-0.50, +0.16], p = 0.286, 9 of 13 lower, 1.57x |
| 20 | 28 | the point with the best measured objective | 18.50 | 23.86 | -0.11 [-0.44, +0.27], p = 0.572, 8 of 13 lower, 1.29x |
| 20 | 28 | best evaluated point, noiseless (oracle) | 3.23 | 4.36 | -0.13 [-0.32, +0.10], p = 0.257, 9 of 13 lower, 1.35x |
| 24 | 33 | the model's recommendation (C's rule) | 5.79 | 11.55 | -0.30 [-0.64, +0.08], p = 0.145, 10 of 13 lower, 1.99x |
| 24 | 33 | the point with the best measured objective | 27.56 | 24.85 | +0.04 [-0.24, +0.39], p = 0.806, 7 of 13 lower, 1.11x |
| 24 | 33 | best evaluated point, noiseless (oracle) | 2.74 | 4.04 | -0.17 [-0.35, +0.05], p = 0.143, 10 of 13 lower, 1.47x |

## Averaged over the second half of the run

Each seed's mean of d over unrestricted n = 13 to 24 (reuse at the same spend, or at the same n), then over seeds.

| score | at equal spend | at equal numbers of evaluations |
|---|---|---|
| the model's recommendation (C's rule) | -0.26 [-0.51, +0.00], p = 0.077, 9 of 13 lower, 1.83x | -0.20 [-0.44, +0.07], p = 0.174, 8 of 13 lower, 1.57x |
| the point with the best measured objective | -0.04 [-0.31, +0.23], p = 0.759, 7 of 13 lower, 1.11x | -0.05 [-0.34, +0.25], p = 0.757, 7 of 13 lower, 1.12x |
| best evaluated point, noiseless (oracle) | -0.12 [-0.29, +0.06], p = 0.203, 8 of 13 lower, 1.33x | -0.04 [-0.23, +0.15], p = 0.713, 5 of 13 lower, 1.09x |

The reuse arm printed on a median of 10 of the 16 design powders per run (range 7 to 13).

