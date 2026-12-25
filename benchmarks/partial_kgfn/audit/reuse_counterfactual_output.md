# pKGFN against EIFN if EIFN's evaluations reused a design powder (a counterfactual)

Written by `audit/reuse_counterfactual.py` from the committed runs. EIFN after n evaluations is
compared with pKGFN at the last state that has spent no more than 16 x 1051 + 750 n, the cost of
those n evaluations without CALPHAD and atomization. d = log10 regret (pKGFN) - log10 regret (EIFN),
paired by seed, mean [95% bootstrap interval], sign-flip p. The published comparison (both at
1051 per evaluation) is alongside.

## pKGFN (a) against EIFN, sample_around_best, refined recommendation

| EIFN evaluations n | pKGFN budget at 750 n (full passes) | as published (equal 1051) | EIFN paying 750 per evaluation |
|---|---|---|---|
| 8 | 5.7 | -0.12 [-0.29, +0.05], p 0.187, pKGFN better on 26 of 48 (pKGFN 1.31x lower) | -0.11 [-0.26, +0.03], p 0.133, pKGFN better on 28 of 48 (pKGFN 1.30x lower) |
| 12 | 8.6 | -0.19 [-0.31, -0.07], p 0.004, pKGFN better on 31 of 48 (pKGFN 1.56x lower) | -0.07 [-0.22, +0.07], p 0.345, pKGFN better on 26 of 48 (pKGFN 1.18x lower) |
| 16 | 11.4 | -0.28 [-0.43, -0.13], p 0.001, pKGFN better on 31 of 48 (pKGFN 1.90x lower) | -0.22 [-0.37, -0.07], p 0.005, pKGFN better on 31 of 48 (pKGFN 1.66x lower) |
| 20 | 14.3 | -0.26 [-0.44, -0.07], p 0.008, pKGFN better on 30 of 48 (pKGFN 1.81x lower) | -0.16 [-0.30, -0.02], p 0.035, pKGFN better on 28 of 48 (pKGFN 1.44x lower) |
| 24 | 17.1 | -0.19 [-0.34, -0.05], p 0.016, pKGFN better on 31 of 48 (pKGFN 1.54x lower) | -0.08 [-0.24, +0.07], p 0.309, pKGFN better on 27 of 48 (pKGFN 1.21x lower) |

## pKGFN (a) against EIFN, sample_around_best, C's rule

| EIFN evaluations n | pKGFN budget at 750 n (full passes) | as published (equal 1051) | EIFN paying 750 per evaluation |
|---|---|---|---|
| 8 | 5.7 | -0.06 [-0.21, +0.09], p 0.467, pKGFN better on 25 of 48 (pKGFN 1.14x lower) | +0.18 [+0.04, +0.32], p 0.013, pKGFN better on 14 of 48 (EIFN 1.52x lower) |
| 12 | 8.6 | -0.25 [-0.42, -0.09], p 0.004, pKGFN better on 31 of 48 (pKGFN 1.79x lower) | -0.09 [-0.24, +0.06], p 0.267, pKGFN better on 27 of 48 (pKGFN 1.22x lower) |
| 16 | 11.4 | -0.28 [-0.44, -0.13], p 0.001, pKGFN better on 33 of 48 (pKGFN 1.91x lower) | -0.13 [-0.28, +0.02], p 0.085, pKGFN better on 28 of 48 (pKGFN 1.36x lower) |
| 20 | 14.3 | -0.17 [-0.33, -0.01], p 0.050, pKGFN better on 33 of 48 (pKGFN 1.48x lower) | -0.09 [-0.25, +0.08], p 0.313, pKGFN better on 29 of 48 (pKGFN 1.22x lower) |
| 24 | 17.1 | -0.20 [-0.33, -0.06], p 0.007, pKGFN better on 32 of 48 (pKGFN 1.57x lower) | -0.17 [-0.32, -0.03], p 0.028, pKGFN better on 30 of 48 (pKGFN 1.48x lower) |

## pKGFN (a) against EIFN, C's runs, C's rule

| EIFN evaluations n | pKGFN budget at 750 n (full passes) | as published (equal 1051) | EIFN paying 750 per evaluation |
|---|---|---|---|
| 8 | 5.7 | +0.11 [-0.07, +0.29], p 0.250, pKGFN better on 18 of 48 (EIFN 1.29x lower) | +0.35 [+0.20, +0.50], p 0.000, pKGFN better on 13 of 48 (EIFN 2.23x lower) |
| 12 | 8.6 | -0.09 [-0.25, +0.07], p 0.284, pKGFN better on 29 of 48 (pKGFN 1.23x lower) | +0.08 [-0.08, +0.23], p 0.348, pKGFN better on 18 of 48 (EIFN 1.19x lower) |
| 16 | 11.4 | -0.19 [-0.36, -0.04], p 0.022, pKGFN better on 31 of 48 (pKGFN 1.57x lower) | -0.05 [-0.21, +0.11], p 0.569, pKGFN better on 27 of 48 (pKGFN 1.12x lower) |
| 20 | 14.3 | -0.27 [-0.43, -0.10], p 0.003, pKGFN better on 34 of 48 (pKGFN 1.85x lower) | -0.18 [-0.35, -0.01], p 0.040, pKGFN better on 32 of 48 (pKGFN 1.53x lower) |
| 24 | 17.1 | -0.12 [-0.31, +0.06], p 0.207, pKGFN better on 26 of 48 (pKGFN 1.33x lower) | -0.10 [-0.29, +0.10], p 0.332, pKGFN better on 26 of 48 (pKGFN 1.25x lower) |

## pKGFN (d) against EIFN, sample_around_best, refined recommendation

| EIFN evaluations n | pKGFN budget at 750 n (full passes) | as published (equal 1051) | EIFN paying 750 per evaluation |
|---|---|---|---|
| 8 | 5.7 | -0.16 [-0.37, +0.05], p 0.146, pKGFN better on 29 of 48 (pKGFN 1.44x lower) | -0.11 [-0.28, +0.06], p 0.202, pKGFN better on 29 of 48 (pKGFN 1.29x lower) |
| 12 | 8.6 | -0.17 [-0.35, -0.01], p 0.054, pKGFN better on 28 of 48 (pKGFN 1.50x lower) | -0.10 [-0.28, +0.06], p 0.262, pKGFN better on 24 of 48 (pKGFN 1.26x lower) |
| 16 | 11.4 | -0.22 [-0.37, -0.07], p 0.008, pKGFN better on 29 of 48 (pKGFN 1.66x lower) | -0.16 [-0.31, -0.01], p 0.046, pKGFN better on 27 of 48 (pKGFN 1.45x lower) |
| 20 | 14.3 | -0.07 [-0.23, +0.08], p 0.355, pKGFN better on 25 of 48 (pKGFN 1.18x lower) | -0.07 [-0.23, +0.09], p 0.413, pKGFN better on 25 of 48 (pKGFN 1.17x lower) |
| 24 | 17.1 | -0.08 [-0.23, +0.07], p 0.317, pKGFN better on 25 of 48 (pKGFN 1.19x lower) | -0.03 [-0.19, +0.12], p 0.678, pKGFN better on 21 of 48 (pKGFN 1.08x lower) |

## pKGFN (d) against EIFN, sample_around_best, C's rule

| EIFN evaluations n | pKGFN budget at 750 n (full passes) | as published (equal 1051) | EIFN paying 750 per evaluation |
|---|---|---|---|
| 8 | 5.7 | +0.09 [-0.04, +0.23], p 0.188, pKGFN better on 23 of 48 (EIFN 1.24x lower) | +0.22 [+0.09, +0.34], p 0.001, pKGFN better on 15 of 48 (EIFN 1.65x lower) |
| 12 | 8.6 | -0.13 [-0.31, +0.04], p 0.152, pKGFN better on 28 of 48 (pKGFN 1.35x lower) | +0.08 [-0.07, +0.22], p 0.301, pKGFN better on 23 of 48 (EIFN 1.20x lower) |
| 16 | 11.4 | -0.24 [-0.43, -0.05], p 0.017, pKGFN better on 30 of 48 (pKGFN 1.75x lower) | -0.07 [-0.23, +0.09], p 0.385, pKGFN better on 28 of 48 (pKGFN 1.18x lower) |
| 20 | 14.3 | -0.08 [-0.25, +0.09], p 0.373, pKGFN better on 26 of 48 (pKGFN 1.20x lower) | -0.05 [-0.25, +0.15], p 0.628, pKGFN better on 22 of 48 (pKGFN 1.12x lower) |
| 24 | 17.1 | -0.17 [-0.33, -0.00], p 0.053, pKGFN better on 31 of 48 (pKGFN 1.46x lower) | -0.09 [-0.26, +0.08], p 0.313, pKGFN better on 25 of 48 (pKGFN 1.23x lower) |

## pKGFN (d) against EIFN, C's runs, C's rule

| EIFN evaluations n | pKGFN budget at 750 n (full passes) | as published (equal 1051) | EIFN paying 750 per evaluation |
|---|---|---|---|
| 8 | 5.7 | +0.26 [+0.11, +0.41], p 0.001, pKGFN better on 13 of 48 (EIFN 1.82x lower) | +0.38 [+0.24, +0.52], p 0.000, pKGFN better on 9 of 48 (EIFN 2.42x lower) |
| 12 | 8.6 | +0.03 [-0.13, +0.19], p 0.690, pKGFN better on 25 of 48 (EIFN 1.08x lower) | +0.24 [+0.11, +0.38], p 0.001, pKGFN better on 15 of 48 (EIFN 1.74x lower) |
| 16 | 11.4 | -0.16 [-0.33, +0.01], p 0.078, pKGFN better on 28 of 48 (pKGFN 1.43x lower) | +0.01 [-0.13, +0.16], p 0.846, pKGFN better on 23 of 48 (EIFN 1.03x lower) |
| 20 | 14.3 | -0.18 [-0.34, -0.01], p 0.045, pKGFN better on 28 of 48 (pKGFN 1.50x lower) | -0.15 [-0.31, +0.01], p 0.079, pKGFN better on 29 of 48 (pKGFN 1.40x lower) |
| 24 | 17.1 | -0.09 [-0.29, +0.10], p 0.364, pKGFN better on 28 of 48 (pKGFN 1.24x lower) | -0.02 [-0.19, +0.16], p 0.860, pKGFN better on 26 of 48 (pKGFN 1.04x lower) |

