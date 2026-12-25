# pKGFN against EIFN if EIFN's evaluations reused a design powder (a counterfactual)

Written by `audit/reuse_counterfactual.py` from the committed runs. EIFN after n evaluations is
compared with pKGFN at the last state that has spent no more than 16 x 1051 + 750 n, the cost of
those n evaluations without CALPHAD and atomization. d = log10 regret (pKGFN) - log10 regret (EIFN),
paired by seed, mean [95% bootstrap interval], sign-flip p. Alongside: the published design at the
same spend (EIFN at the last evaluation it has paid for at 1051 each), and the published comparison
at budget n.

## pKGFN (a) against EIFN, sample_around_best, refined recommendation

| EIFN evaluations n | spend at 750 n (full passes) | published design at that spend | EIFN paying 750 per evaluation, at that spend | published, at budget n |
|---|---|---|---|---|
| 8 | 5.7 | -0.20 [-0.36, -0.05], p 0.017, pKGFN better on 31 of 48 (pKGFN 1.59x lower) | -0.11 [-0.26, +0.03], p 0.133, pKGFN better on 28 of 48 (pKGFN 1.30x lower) | -0.12 [-0.29, +0.05], p 0.188, pKGFN better on 26 of 48 (pKGFN 1.31x lower) |
| 12 | 8.6 | -0.13 [-0.29, +0.03], p 0.110, pKGFN better on 28 of 48 (pKGFN 1.35x lower) | -0.07 [-0.22, +0.08], p 0.347, pKGFN better on 26 of 48 (pKGFN 1.18x lower) | -0.19 [-0.31, -0.07], p 0.003, pKGFN better on 31 of 48 (pKGFN 1.56x lower) |
| 16 | 11.4 | -0.20 [-0.35, -0.06], p 0.008, pKGFN better on 30 of 48 (pKGFN 1.59x lower) | -0.22 [-0.37, -0.07], p 0.005, pKGFN better on 31 of 48 (pKGFN 1.66x lower) | -0.28 [-0.44, -0.13], p 0.001, pKGFN better on 31 of 48 (pKGFN 1.90x lower) |
| 20 | 14.3 | -0.25 [-0.41, -0.09], p 0.005, pKGFN better on 32 of 48 (pKGFN 1.78x lower) | -0.16 [-0.30, -0.02], p 0.035, pKGFN better on 28 of 48 (pKGFN 1.44x lower) | -0.26 [-0.44, -0.08], p 0.009, pKGFN better on 30 of 48 (pKGFN 1.81x lower) |
| 24 | 17.1 | -0.27 [-0.44, -0.11], p 0.002, pKGFN better on 32 of 48 (pKGFN 1.86x lower) | -0.08 [-0.24, +0.07], p 0.312, pKGFN better on 27 of 48 (pKGFN 1.21x lower) | -0.19 [-0.34, -0.05], p 0.016, pKGFN better on 31 of 48 (pKGFN 1.54x lower) |
| mean over n = 1 to 24 | 0.7 to 17.1 | -0.20 [-0.29, -0.12], p 0.000, pKGFN better on 33 of 48 (pKGFN 1.60x lower) | -0.13 [-0.21, -0.04], p 0.007, pKGFN better on 30 of 48 (pKGFN 1.34x lower) | |
| mean over n = 13 to 24 | 9.3 to 17.1 | -0.23 [-0.34, -0.12], p 0.000, pKGFN better on 31 of 48 (pKGFN 1.70x lower) | -0.15 [-0.26, -0.03], p 0.019, pKGFN better on 28 of 48 (pKGFN 1.40x lower) | |

## pKGFN (a) against EIFN, sample_around_best, C's rule

| EIFN evaluations n | spend at 750 n (full passes) | published design at that spend | EIFN paying 750 per evaluation, at that spend | published, at budget n |
|---|---|---|---|---|
| 8 | 5.7 | +0.14 [+0.01, +0.27], p 0.045, pKGFN better on 16 of 48 (EIFN 1.39x lower) | +0.18 [+0.04, +0.32], p 0.014, pKGFN better on 14 of 48 (EIFN 1.52x lower) | -0.06 [-0.20, +0.09], p 0.470, pKGFN better on 25 of 48 (pKGFN 1.14x lower) |
| 12 | 8.6 | -0.11 [-0.26, +0.05], p 0.180, pKGFN better on 27 of 48 (pKGFN 1.28x lower) | -0.09 [-0.24, +0.06], p 0.270, pKGFN better on 27 of 48 (pKGFN 1.22x lower) | -0.25 [-0.42, -0.09], p 0.004, pKGFN better on 31 of 48 (pKGFN 1.79x lower) |
| 16 | 11.4 | -0.14 [-0.30, +0.02], p 0.094, pKGFN better on 30 of 48 (pKGFN 1.38x lower) | -0.13 [-0.28, +0.01], p 0.086, pKGFN better on 28 of 48 (pKGFN 1.36x lower) | -0.28 [-0.44, -0.13], p 0.001, pKGFN better on 33 of 48 (pKGFN 1.91x lower) |
| 20 | 14.3 | -0.25 [-0.41, -0.10], p 0.003, pKGFN better on 30 of 48 (pKGFN 1.78x lower) | -0.09 [-0.25, +0.08], p 0.315, pKGFN better on 29 of 48 (pKGFN 1.22x lower) | -0.17 [-0.33, -0.01], p 0.049, pKGFN better on 33 of 48 (pKGFN 1.48x lower) |
| 24 | 17.1 | -0.28 [-0.46, -0.12], p 0.001, pKGFN better on 33 of 48 (pKGFN 1.92x lower) | -0.17 [-0.32, -0.03], p 0.028, pKGFN better on 30 of 48 (pKGFN 1.48x lower) | -0.20 [-0.33, -0.06], p 0.007, pKGFN better on 32 of 48 (pKGFN 1.57x lower) |
| mean over n = 1 to 24 | 0.7 to 17.1 | -0.08 [-0.15, +0.00], p 0.060, pKGFN better on 32 of 48 (pKGFN 1.19x lower) | +0.00 [-0.08, +0.08], p 0.932, pKGFN better on 24 of 48 (EIFN 1.01x lower) | |
| mean over n = 13 to 24 | 9.3 to 17.1 | -0.23 [-0.35, -0.11], p 0.001, pKGFN better on 34 of 48 (pKGFN 1.69x lower) | -0.13 [-0.25, -0.01], p 0.044, pKGFN better on 29 of 48 (pKGFN 1.35x lower) | |

## pKGFN (a) against EIFN, C's runs, C's rule

| EIFN evaluations n | spend at 750 n (full passes) | published design at that spend | EIFN paying 750 per evaluation, at that spend | published, at budget n |
|---|---|---|---|---|
| 8 | 5.7 | +0.24 [+0.08, +0.39], p 0.004, pKGFN better on 14 of 48 (EIFN 1.72x lower) | +0.35 [+0.20, +0.50], p 0.000, pKGFN better on 13 of 48 (EIFN 2.23x lower) | +0.11 [-0.08, +0.29], p 0.248, pKGFN better on 18 of 48 (EIFN 1.29x lower) |
| 12 | 8.6 | +0.06 [-0.14, +0.25], p 0.562, pKGFN better on 19 of 48 (EIFN 1.14x lower) | +0.08 [-0.08, +0.24], p 0.349, pKGFN better on 18 of 48 (EIFN 1.19x lower) | -0.09 [-0.25, +0.07], p 0.284, pKGFN better on 29 of 48 (pKGFN 1.23x lower) |
| 16 | 11.4 | -0.00 [-0.15, +0.14], p 0.951, pKGFN better on 22 of 48 (pKGFN 1.01x lower) | -0.05 [-0.21, +0.11], p 0.567, pKGFN better on 27 of 48 (pKGFN 1.12x lower) | -0.19 [-0.36, -0.04], p 0.022, pKGFN better on 31 of 48 (pKGFN 1.57x lower) |
| 20 | 14.3 | -0.17 [-0.33, -0.02], p 0.042, pKGFN better on 29 of 48 (pKGFN 1.48x lower) | -0.18 [-0.35, -0.01], p 0.040, pKGFN better on 32 of 48 (pKGFN 1.53x lower) | -0.27 [-0.43, -0.10], p 0.003, pKGFN better on 34 of 48 (pKGFN 1.85x lower) |
| 24 | 17.1 | -0.21 [-0.36, -0.06], p 0.009, pKGFN better on 30 of 48 (pKGFN 1.62x lower) | -0.10 [-0.29, +0.09], p 0.331, pKGFN better on 26 of 48 (pKGFN 1.25x lower) | -0.12 [-0.31, +0.07], p 0.207, pKGFN better on 26 of 48 (pKGFN 1.33x lower) |
| mean over n = 1 to 24 | 0.7 to 17.1 | +0.02 [-0.07, +0.11], p 0.681, pKGFN better on 23 of 48 (EIFN 1.05x lower) | +0.07 [-0.01, +0.16], p 0.090, pKGFN better on 21 of 48 (EIFN 1.18x lower) | |
| mean over n = 13 to 24 | 9.3 to 17.1 | -0.10 [-0.23, +0.02], p 0.115, pKGFN better on 26 of 48 (pKGFN 1.27x lower) | -0.09 [-0.21, +0.03], p 0.136, pKGFN better on 29 of 48 (pKGFN 1.24x lower) | |

## pKGFN (d) against EIFN, sample_around_best, refined recommendation

| EIFN evaluations n | spend at 750 n (full passes) | published design at that spend | EIFN paying 750 per evaluation, at that spend | published, at budget n |
|---|---|---|---|---|
| 8 | 5.7 | -0.20 [-0.37, -0.02], p 0.032, pKGFN better on 31 of 48 (pKGFN 1.58x lower) | -0.11 [-0.28, +0.06], p 0.202, pKGFN better on 29 of 48 (pKGFN 1.29x lower) | -0.16 [-0.37, +0.04], p 0.149, pKGFN better on 29 of 48 (pKGFN 1.44x lower) |
| 12 | 8.6 | -0.16 [-0.34, +0.02], p 0.087, pKGFN better on 31 of 48 (pKGFN 1.45x lower) | -0.10 [-0.28, +0.07], p 0.260, pKGFN better on 24 of 48 (pKGFN 1.26x lower) | -0.17 [-0.35, -0.01], p 0.054, pKGFN better on 28 of 48 (pKGFN 1.50x lower) |
| 16 | 11.4 | -0.14 [-0.29, +0.00], p 0.068, pKGFN better on 27 of 48 (pKGFN 1.39x lower) | -0.16 [-0.31, -0.01], p 0.046, pKGFN better on 27 of 48 (pKGFN 1.45x lower) | -0.22 [-0.37, -0.07], p 0.007, pKGFN better on 29 of 48 (pKGFN 1.66x lower) |
| 20 | 14.3 | -0.16 [-0.32, -0.01], p 0.050, pKGFN better on 29 of 48 (pKGFN 1.44x lower) | -0.07 [-0.23, +0.09], p 0.412, pKGFN better on 25 of 48 (pKGFN 1.17x lower) | -0.07 [-0.23, +0.08], p 0.354, pKGFN better on 25 of 48 (pKGFN 1.18x lower) |
| 24 | 17.1 | -0.22 [-0.38, -0.06], p 0.010, pKGFN better on 28 of 48 (pKGFN 1.66x lower) | -0.03 [-0.18, +0.12], p 0.678, pKGFN better on 21 of 48 (pKGFN 1.08x lower) | -0.08 [-0.22, +0.07], p 0.315, pKGFN better on 25 of 48 (pKGFN 1.19x lower) |
| mean over n = 1 to 24 | 0.7 to 17.1 | -0.16 [-0.25, -0.07], p 0.001, pKGFN better on 34 of 48 (pKGFN 1.44x lower) | -0.08 [-0.18, +0.01], p 0.102, pKGFN better on 25 of 48 (pKGFN 1.21x lower) | |
| mean over n = 13 to 24 | 9.3 to 17.1 | -0.18 [-0.30, -0.06], p 0.005, pKGFN better on 29 of 48 (pKGFN 1.51x lower) | -0.09 [-0.22, +0.03], p 0.154, pKGFN better on 25 of 48 (pKGFN 1.24x lower) | |

## pKGFN (d) against EIFN, sample_around_best, C's rule

| EIFN evaluations n | spend at 750 n (full passes) | published design at that spend | EIFN paying 750 per evaluation, at that spend | published, at budget n |
|---|---|---|---|---|
| 8 | 5.7 | +0.18 [+0.05, +0.29], p 0.007, pKGFN better on 14 of 48 (EIFN 1.50x lower) | +0.22 [+0.09, +0.34], p 0.001, pKGFN better on 15 of 48 (EIFN 1.65x lower) | +0.09 [-0.05, +0.23], p 0.187, pKGFN better on 23 of 48 (EIFN 1.24x lower) |
| 12 | 8.6 | +0.06 [-0.09, +0.20], p 0.460, pKGFN better on 24 of 48 (EIFN 1.14x lower) | +0.08 [-0.06, +0.22], p 0.301, pKGFN better on 23 of 48 (EIFN 1.20x lower) | -0.13 [-0.31, +0.04], p 0.152, pKGFN better on 28 of 48 (pKGFN 1.35x lower) |
| 16 | 11.4 | -0.08 [-0.26, +0.11], p 0.418, pKGFN better on 28 of 48 (pKGFN 1.19x lower) | -0.07 [-0.23, +0.09], p 0.384, pKGFN better on 28 of 48 (pKGFN 1.18x lower) | -0.24 [-0.43, -0.06], p 0.016, pKGFN better on 30 of 48 (pKGFN 1.75x lower) |
| 20 | 14.3 | -0.21 [-0.40, -0.04], p 0.023, pKGFN better on 26 of 48 (pKGFN 1.64x lower) | -0.05 [-0.25, +0.15], p 0.624, pKGFN better on 22 of 48 (pKGFN 1.12x lower) | -0.08 [-0.25, +0.09], p 0.376, pKGFN better on 26 of 48 (pKGFN 1.20x lower) |
| 24 | 17.1 | -0.20 [-0.37, -0.04], p 0.021, pKGFN better on 27 of 48 (pKGFN 1.59x lower) | -0.09 [-0.26, +0.08], p 0.315, pKGFN better on 25 of 48 (pKGFN 1.23x lower) | -0.17 [-0.33, -0.00], p 0.053, pKGFN better on 31 of 48 (pKGFN 1.46x lower) |
| mean over n = 1 to 24 | 0.7 to 17.1 | -0.01 [-0.09, +0.07], p 0.775, pKGFN better on 24 of 48 (pKGFN 1.03x lower) | +0.07 [-0.02, +0.15], p 0.148, pKGFN better on 17 of 48 (EIFN 1.17x lower) | |
| mean over n = 13 to 24 | 9.3 to 17.1 | -0.16 [-0.29, -0.02], p 0.028, pKGFN better on 30 of 48 (pKGFN 1.44x lower) | -0.06 [-0.21, +0.08], p 0.410, pKGFN better on 25 of 48 (pKGFN 1.15x lower) | |

## pKGFN (d) against EIFN, C's runs, C's rule

| EIFN evaluations n | spend at 750 n (full passes) | published design at that spend | EIFN paying 750 per evaluation, at that spend | published, at budget n |
|---|---|---|---|---|
| 8 | 5.7 | +0.27 [+0.14, +0.40], p 0.000, pKGFN better on 11 of 48 (EIFN 1.87x lower) | +0.38 [+0.24, +0.52], p 0.000, pKGFN better on 9 of 48 (EIFN 2.42x lower) | +0.26 [+0.11, +0.41], p 0.002, pKGFN better on 13 of 48 (EIFN 1.82x lower) |
| 12 | 8.6 | +0.22 [+0.06, +0.39], p 0.013, pKGFN better on 15 of 48 (EIFN 1.67x lower) | +0.24 [+0.10, +0.37], p 0.001, pKGFN better on 15 of 48 (EIFN 1.74x lower) | +0.03 [-0.12, +0.19], p 0.688, pKGFN better on 25 of 48 (EIFN 1.08x lower) |
| 16 | 11.4 | +0.06 [-0.09, +0.21], p 0.455, pKGFN better on 23 of 48 (EIFN 1.14x lower) | +0.01 [-0.14, +0.16], p 0.848, pKGFN better on 23 of 48 (EIFN 1.03x lower) | -0.16 [-0.33, +0.01], p 0.078, pKGFN better on 28 of 48 (pKGFN 1.43x lower) |
| 20 | 14.3 | -0.13 [-0.30, +0.03], p 0.122, pKGFN better on 29 of 48 (pKGFN 1.36x lower) | -0.15 [-0.31, +0.01], p 0.080, pKGFN better on 29 of 48 (pKGFN 1.40x lower) | -0.18 [-0.34, -0.01], p 0.046, pKGFN better on 28 of 48 (pKGFN 1.50x lower) |
| 24 | 17.1 | -0.13 [-0.28, +0.03], p 0.123, pKGFN better on 27 of 48 (pKGFN 1.34x lower) | -0.02 [-0.19, +0.16], p 0.859, pKGFN better on 26 of 48 (pKGFN 1.04x lower) | -0.09 [-0.29, +0.10], p 0.365, pKGFN better on 28 of 48 (pKGFN 1.24x lower) |
| mean over n = 1 to 24 | 0.7 to 17.1 | +0.08 [-0.00, +0.17], p 0.074, pKGFN better on 21 of 48 (EIFN 1.21x lower) | +0.14 [+0.06, +0.22], p 0.001, pKGFN better on 16 of 48 (EIFN 1.37x lower) | |
| mean over n = 13 to 24 | 9.3 to 17.1 | -0.03 [-0.16, +0.09], p 0.602, pKGFN better on 23 of 48 (pKGFN 1.08x lower) | -0.02 [-0.14, +0.09], p 0.683, pKGFN better on 26 of 48 (pKGFN 1.06x lower) | |

