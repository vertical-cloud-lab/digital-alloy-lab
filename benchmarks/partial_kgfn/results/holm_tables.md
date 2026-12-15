# Holm adjustment of the second ORC session's nine paired comparisons

Written by `mcmc_holm.py`. EIFN with local starts, 48 seeds, log10 final regret at the budget (cost 2240), first method minus second (negative: the first is better). The p-values are two-sided sign-flip permutation tests of the mean paired difference (1,000,000 sign vectors); Holm's step-down method adjusts the nine together. The 95% intervals are the published percentile bootstrap intervals; the 99.44% ones (1 - 0.05/9) cover all nine at once.

| q | comparison | mean [95% CI] | p | Holm p | 99.44% CI | seeds where the first is better (ties) |
|---|---|---|---|---|---|---|
| 2 | MC pending points minus fantasy, exact | -0.23 [-0.59, +0.12] | 0.210 | 1.000 | [-0.77, +0.24] | 27 of 48 (0) |
| 2 | fantasy, exact minus fantasy, fitted noise | +0.11 [-0.10, +0.33] | 0.376 | 1.000 | [-0.18, +0.46] | 23 of 48 (0) |
| 2 | MC pending points minus fantasy, fitted noise | -0.12 [-0.44, +0.20] | 0.460 | 1.000 | [-0.61, +0.32] | 23 of 48 (0) |
| 4 | MC pending points minus fantasy, exact | +0.21 [-0.06, +0.51] | 0.139 | 0.836 | [-0.18, +0.60] | 20 of 48 (0) |
| 4 | fantasy, exact minus fantasy, fitted noise | -0.28 [-0.55, +0.03] | 0.071 | 0.499 | [-0.67, +0.15] | 29 of 48 (0) |
| 4 | MC pending points minus fantasy, fitted noise | -0.06 [-0.41, +0.29] | 0.714 | 1.000 | [-0.54, +0.38] | 26 of 48 (0) |
| 8 | MC pending points minus fantasy, exact | +0.33 [+0.08, +0.59] | 0.015 | 0.132 | [-0.01, +0.70] | 19 of 48 (0) |
| 8 | fantasy, exact minus fantasy, fitted noise | -0.34 [-0.62, -0.07] | 0.021 | 0.166 | [-0.73, +0.04] | 28 of 48 (0) |
| 8 | MC pending points minus fantasy, fitted noise | -0.01 [-0.29, +0.26] | 0.934 | 1.000 | [-0.40, +0.34] | 25 of 48 (0) |

Checks with other tests (raw / Holm):

| q | comparison | paired t-test | Wilcoxon signed-rank |
|---|---|---|---|
| 2 | MC pending points minus fantasy, exact | 0.207 / 1.000 | 0.412 / 1.000 |
| 2 | fantasy, exact minus fantasy, fitted noise | 0.358 / 1.000 | 0.525 / 1.000 |
| 2 | MC pending points minus fantasy, fitted noise | 0.453 / 1.000 | 0.835 / 1.000 |
| 4 | MC pending points minus fantasy, exact | 0.139 / 0.834 | 0.142 / 0.853 |
| 4 | fantasy, exact minus fantasy, fitted noise | 0.071 / 0.498 | 0.037 / 0.296 |
| 4 | MC pending points minus fantasy, fitted noise | 0.712 / 1.000 | 0.851 / 1.000 |
| 8 | MC pending points minus fantasy, exact | 0.015 / 0.133 | 0.029 / 0.262 |
| 8 | fantasy, exact minus fantasy, fitted noise | 0.021 / 0.171 | 0.050 / 0.351 |
| 8 | MC pending points minus fantasy, fitted noise | 0.933 / 1.000 | 0.803 / 1.000 |

Comparisons with a Holm-adjusted p below 0.05: none.
