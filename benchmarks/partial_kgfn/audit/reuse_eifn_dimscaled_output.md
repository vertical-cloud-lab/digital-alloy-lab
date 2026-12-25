# EIFN on powders it already has, against EIFN with a new powder every time (MAP arm)

Written by `audit/reuse_eifn_rerun.py`. 6 seeds with both arms (6 reuse runs, 33 unrestricted). The same MAP fit (BoTorch 0.17.2 default priors), design, incumbent and acquisition function.
d = log10 regret, reuse minus unrestricted, paired by seed: mean [95% bootstrap interval], sign-flip p,
seeds on which reuse is lower.

## Per evaluation: both arms after n evaluations

| n | score | reuse x 1e-3 (geometric mean) | unrestricted x 1e-3 | d |
|---|---|---|---|---|
| 4 | the model's recommendation (C's rule) | 24.99 | 23.02 | +0.04 [-0.16, +0.18], p = 0.876, 1 of 6 lower, 1.09x |
| 4 | the point with the best measured objective | 13.05 | 23.12 | -0.25 [-0.65, +0.19], p = 0.312, 4 of 6 lower, 1.77x |
| 4 | best evaluated point, noiseless (oracle) | 7.28 | 14.18 | -0.29 [-0.45, -0.14], p = 0.062, 5 of 6 lower, 1.95x |
| 8 | the model's recommendation (C's rule) | 17.29 | 20.18 | -0.07 [-0.40, +0.26], p = 0.813, 3 of 6 lower, 1.17x |
| 8 | the point with the best measured objective | 13.05 | 19.88 | -0.18 [-0.51, +0.21], p = 0.437, 4 of 6 lower, 1.52x |
| 8 | best evaluated point, noiseless (oracle) | 6.62 | 11.17 | -0.23 [-0.43, -0.02], p = 0.156, 4 of 6 lower, 1.69x |
| 12 | the model's recommendation (C's rule) | 14.74 | 17.40 | -0.07 [-0.58, +0.33], p = 0.843, 3 of 6 lower, 1.18x |
| 12 | the point with the best measured objective | 17.48 | 18.41 | -0.02 [-0.41, +0.36], p = 0.907, 2 of 6 lower, 1.05x |
| 12 | best evaluated point, noiseless (oracle) | 5.46 | 6.47 | -0.07 [-0.40, +0.22], p = 0.685, 3 of 6 lower, 1.19x |
| 16 | the model's recommendation (C's rule) | 10.72 | 17.61 | -0.22 [-0.62, +0.20], p = 0.344, 4 of 6 lower, 1.64x |
| 16 | the point with the best measured objective | 21.22 | 23.75 | -0.05 [-0.42, +0.35], p = 0.905, 3 of 6 lower, 1.12x |
| 16 | best evaluated point, noiseless (oracle) | 4.85 | 5.76 | -0.07 [-0.39, +0.22], p = 0.688, 2 of 6 lower, 1.19x |
| 20 | the model's recommendation (C's rule) | 10.17 | 9.82 | +0.02 [-0.48, +0.58], p = 0.907, 3 of 6 lower, 1.04x |
| 20 | the point with the best measured objective | 22.56 | 15.96 | +0.15 [-0.43, +0.82], p = 0.658, 2 of 6 lower, 1.41x |
| 20 | best evaluated point, noiseless (oracle) | 4.37 | 4.47 | -0.01 [-0.37, +0.39], p = 0.969, 3 of 6 lower, 1.02x |
| 24 | the model's recommendation (C's rule) | 15.99 | 8.25 | +0.29 [-0.29, +0.85], p = 0.346, 2 of 6 lower, 1.94x |
| 24 | the point with the best measured objective | 22.56 | 15.46 | +0.16 [-0.43, +0.83], p = 0.658, 2 of 6 lower, 1.46x |
| 24 | best evaluated point, noiseless (oracle) | 3.94 | 4.05 | -0.01 [-0.35, +0.37], p = 0.906, 3 of 6 lower, 1.03x |

## At equal spend: reuse at 750 an evaluation against unrestricted at 1051

| unrestricted evaluations (spend in full passes) | reuse evaluations at that spend | score | reuse x 1e-3 | unrestricted x 1e-3 | d |
|---|---|---|---|---|---|
| 8 | 11 | the model's recommendation (C's rule) | 13.58 | 20.18 | -0.17 [-0.60, +0.23], p = 0.469, 4 of 6 lower, 1.49x |
| 8 | 11 | the point with the best measured objective | 17.48 | 19.88 | -0.06 [-0.34, +0.26], p = 0.875, 3 of 6 lower, 1.14x |
| 8 | 11 | best evaluated point, noiseless (oracle) | 5.46 | 11.17 | -0.31 [-0.58, -0.05], p = 0.156, 4 of 6 lower, 2.04x |
| 12 | 16 | the model's recommendation (C's rule) | 10.72 | 17.40 | -0.21 [-0.64, +0.20], p = 0.407, 4 of 6 lower, 1.62x |
| 12 | 16 | the point with the best measured objective | 21.22 | 18.41 | +0.06 [-0.34, +0.45], p = 0.875, 2 of 6 lower, 1.15x |
| 12 | 16 | best evaluated point, noiseless (oracle) | 4.85 | 6.47 | -0.13 [-0.41, +0.15], p = 0.436, 3 of 6 lower, 1.33x |
| 16 | 22 | the model's recommendation (C's rule) | 9.41 | 17.61 | -0.27 [-0.66, +0.15], p = 0.313, 4 of 6 lower, 1.87x |
| 16 | 22 | the point with the best measured objective | 22.56 | 23.75 | -0.02 [-0.48, +0.38], p = 1.000, 2 of 6 lower, 1.05x |
| 16 | 22 | best evaluated point, noiseless (oracle) | 3.94 | 5.76 | -0.17 [-0.44, +0.11], p = 0.374, 3 of 6 lower, 1.46x |
| 20 | 28 | the model's recommendation (C's rule) | 10.86 | 9.82 | +0.04 [-0.54, +0.65], p = 0.907, 3 of 6 lower, 1.11x |
| 20 | 28 | the point with the best measured objective | 20.38 | 15.96 | +0.11 [-0.47, +0.78], p = 0.752, 3 of 6 lower, 1.28x |
| 20 | 28 | best evaluated point, noiseless (oracle) | 3.49 | 4.47 | -0.11 [-0.41, +0.31], p = 0.563, 4 of 6 lower, 1.28x |
| 24 | 33 | the model's recommendation (C's rule) | 8.54 | 8.25 | +0.02 [-0.61, +0.66], p = 0.969, 3 of 6 lower, 1.04x |
| 24 | 33 | the point with the best measured objective | 20.38 | 15.46 | +0.12 [-0.47, +0.81], p = 0.752, 3 of 6 lower, 1.32x |
| 24 | 33 | best evaluated point, noiseless (oracle) | 3.49 | 4.05 | -0.06 [-0.38, +0.31], p = 0.687, 4 of 6 lower, 1.16x |

## Averaged over the second half of the run

Each seed's mean of d over unrestricted n = 13 to 24 (reuse at the same spend, or at the same n), then over seeds.

| score | at equal spend | at equal numbers of evaluations |
|---|---|---|
| the model's recommendation (C's rule) | -0.05 [-0.49, +0.38], p = 0.938, 2 of 6 lower, 1.12x | +0.02 [-0.38, +0.42], p = 0.969, 2 of 6 lower, 1.05x |
| the point with the best measured objective | +0.03 [-0.47, +0.53], p = 0.937, 3 of 6 lower, 1.07x | +0.04 [-0.41, +0.52], p = 0.906, 3 of 6 lower, 1.09x |
| best evaluated point, noiseless (oracle) | -0.11 [-0.40, +0.21], p = 0.533, 3 of 6 lower, 1.28x | -0.03 [-0.35, +0.28], p = 0.844, 3 of 6 lower, 1.08x |

The reuse arm printed on a median of 10 of the 16 design powders per run (range 7 to 13).

