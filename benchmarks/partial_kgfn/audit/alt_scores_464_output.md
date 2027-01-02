# pKGFN (a) against EIFN on scores that need no model (48 seeds)

Written by `audit/alt_scores_464.py`. d = log10 regret (pKGFN) - log10 regret (EIFN), paired by seed;
negative favors pKGFN. Mean [95% bootstrap interval], sign-flip p, seeds on which pKGFN is better.

| budget | score | geometric means x 1e-3: pKGFN / EIFN sample_around_best / EIFN C's runs | d against sample_around_best | d against C's runs | pKGFN complete points (median; EIFN has 16 + budget) |
|---|---|---|---|---|---|
| 2 | best measured | 76.07 / 13.42 / 11.67 | +0.75 [+0.60, +0.91], p 0.000, 0 of 48 | +0.81 [+0.65, +0.98], p 0.000, 1 of 48 | 16 |
| 2 | best completed, noiseless (oracle) | 58.30 / 8.58 / 7.80 | +0.83 [+0.68, +0.98], p 0.000, 0 of 48 | +0.87 [+0.74, +1.01], p 0.000, 0 of 48 | 16 |
| 4 | best measured | 69.64 / 13.96 / 10.10 | +0.70 [+0.55, +0.84], p 0.000, 4 of 48 | +0.84 [+0.69, +0.98], p 0.000, 4 of 48 | 16 |
| 4 | best completed, noiseless (oracle) | 53.85 / 6.50 / 5.85 | +0.92 [+0.78, +1.05], p 0.000, 0 of 48 | +0.96 [+0.85, +1.08], p 0.000, 0 of 48 | 16 |
| 8 | best measured | 18.02 / 17.50 / 12.61 | +0.01 [-0.17, +0.20], p 0.895, 24 of 48 | +0.16 [-0.08, +0.39], p 0.206, 23 of 48 | 17 |
| 8 | best completed, noiseless (oracle) | 13.33 / 5.18 / 3.89 | +0.41 [+0.23, +0.59], p 0.000, 14 of 48 | +0.54 [+0.33, +0.74], p 0.000, 14 of 48 | 17 |
| 12 | best measured | 7.07 / 18.84 / 11.88 | -0.43 [-0.63, -0.22], p 0.000, 37 of 48 | -0.23 [-0.44, -0.00], p 0.055, 31 of 48 | 19 |
| 12 | best completed, noiseless (oracle) | 4.26 / 3.93 / 3.18 | +0.03 [-0.13, +0.20], p 0.689, 25 of 48 | +0.13 [-0.05, +0.31], p 0.177, 25 of 48 | 19 |
| 16 | best measured | 5.88 / 16.50 / 12.57 | -0.45 [-0.64, -0.25], p 0.000, 38 of 48 | -0.33 [-0.55, -0.11], p 0.006, 30 of 48 | 21 |
| 16 | best completed, noiseless (oracle) | 2.95 / 3.02 / 2.78 | -0.01 [-0.16, +0.14], p 0.898, 26 of 48 | +0.03 [-0.16, +0.20], p 0.785, 25 of 48 | 21 |
| 20 | best measured | 5.22 / 15.53 / 12.61 | -0.47 [-0.65, -0.31], p 0.000, 39 of 48 | -0.38 [-0.61, -0.15], p 0.002, 32 of 48 | 24 |
| 20 | best completed, noiseless (oracle) | 2.37 / 2.41 / 2.35 | -0.01 [-0.15, +0.14], p 0.920, 24 of 48 | +0.00 [-0.18, +0.17], p 0.966, 22 of 48 | 24 |
| 24 | best measured | 5.05 / 13.82 / 12.22 | -0.44 [-0.61, -0.26], p 0.000, 38 of 48 | -0.38 [-0.60, -0.16], p 0.001, 33 of 48 | 26 |
| 24 | best completed, noiseless (oracle) | 2.15 / 2.26 / 1.98 | -0.02 [-0.17, +0.12], p 0.777, 23 of 48 | +0.04 [-0.14, +0.21], p 0.696, 22 of 48 | 26 |
