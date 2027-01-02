# Issue 464's comparison recomputed a second time (written by `audit/recheck_464.py`)

pKGFN (a), 48 h runs, minus EIFN, 48 seeds: paired log10 regret differences, mean [95% bootstrap
interval], sign-flip p, seeds on which pKGFN is lower, ratio of geometric means.

## 1. At 24, by EIFN arm and score

| EIFN arm | score | d |
|---|---|---|
| budget 16 | | |
| `sample_around_best` | refined | -0.28 [-0.44, -0.13], p = 0.001, 31 of 48 lower, 1.90x |
| `sample_around_best` | C's rule | -0.28 [-0.44, -0.13], p = 0.001, 33 of 48 lower, 1.91x |
| C's runs (the baseline issue 464's request named) | C's rule | -0.19 [-0.36, -0.04], p = 0.022, 31 of 48 lower, 1.57x |
| the two EIFN arms, mean of their log10 regrets | C's rule | -0.24 [-0.38, -0.11], p = 0.001, 32 of 48 lower, 1.73x |
| budget 24 | | |
| `sample_around_best` | refined | -0.19 [-0.34, -0.04], p = 0.016, 31 of 48 lower, 1.54x |
| `sample_around_best` | C's rule | -0.20 [-0.33, -0.06], p = 0.007, 32 of 48 lower, 1.57x |
| C's runs (the baseline issue 464's request named) | C's rule | -0.12 [-0.31, +0.06], p = 0.208, 26 of 48 lower, 1.33x |
| the two EIFN arms, mean of their log10 regrets | C's rule | -0.16 [-0.29, -0.03], p = 0.020, 29 of 48 lower, 1.44x |

## 2. At every integer budget: the sign of d and whether its interval excludes 0

| budget | refined, against `sample_around_best` | C's rule, against `sample_around_best` | C's rule, against C's runs |
|---|---|---|---|
| 1 | -0.14 [-0.29, +0.01] | +0.19 [+0.08, +0.30] | +0.20 [+0.09, +0.30] |
| 2 | -0.23 [-0.40, -0.07] | +0.15 [+0.04, +0.26] | +0.21 [+0.09, +0.33] |
| 3 | -0.18 [-0.35, -0.02] | +0.24 [+0.12, +0.35] | +0.31 [+0.19, +0.43] |
| 4 | -0.18 [-0.35, -0.01] | +0.15 [+0.04, +0.25] | +0.24 [+0.12, +0.37] |
| 5 | -0.14 [-0.31, +0.01] | +0.22 [+0.09, +0.34] | +0.31 [+0.18, +0.45] |
| 6 | -0.20 [-0.35, -0.06] | +0.01 [-0.14, +0.16] | +0.17 [+0.03, +0.32] |
| 7 | -0.23 [-0.39, -0.08] | -0.01 [-0.16, +0.13] | -0.02 [-0.18, +0.14] |
| 8 | -0.12 [-0.29, +0.05] | -0.06 [-0.21, +0.09] | +0.11 [-0.07, +0.29] |
| 9 | -0.20 [-0.35, -0.05] | -0.15 [-0.30, -0.00] | +0.04 [-0.13, +0.22] |
| 10 | -0.16 [-0.30, -0.02] | -0.11 [-0.26, +0.04] | -0.00 [-0.15, +0.16] |
| 11 | -0.21 [-0.35, -0.07] | -0.16 [-0.32, -0.01] | -0.03 [-0.17, +0.11] |
| 12 | -0.19 [-0.31, -0.07] | -0.25 [-0.42, -0.10] | -0.09 [-0.25, +0.07] |
| 13 | -0.23 [-0.39, -0.07] | -0.28 [-0.44, -0.12] | -0.13 [-0.30, +0.03] |
| 14 | -0.18 [-0.34, -0.03] | -0.25 [-0.40, -0.10] | -0.17 [-0.33, -0.01] |
| 15 | -0.25 [-0.42, -0.09] | -0.21 [-0.37, -0.06] | -0.15 [-0.31, -0.00] |
| 16 | -0.28 [-0.44, -0.13] | -0.28 [-0.45, -0.12] | -0.19 [-0.36, -0.04] |
| 17 | -0.29 [-0.46, -0.12] | -0.30 [-0.47, -0.13] | -0.22 [-0.37, -0.07] |
| 18 | -0.24 [-0.42, -0.08] | -0.19 [-0.36, -0.03] | -0.25 [-0.40, -0.09] |
| 19 | -0.32 [-0.47, -0.16] | -0.26 [-0.42, -0.11] | -0.21 [-0.35, -0.05] |
| 20 | -0.26 [-0.45, -0.07] | -0.17 [-0.34, -0.01] | -0.27 [-0.43, -0.09] |
| 21 | -0.22 [-0.42, -0.04] | -0.20 [-0.36, -0.04] | -0.16 [-0.33, +0.03] |
| 22 | -0.25 [-0.42, -0.10] | -0.23 [-0.38, -0.08] | -0.26 [-0.41, -0.11] |
| 23 | -0.19 [-0.37, -0.02] | -0.19 [-0.33, -0.04] | -0.19 [-0.37, -0.02] |
| 24 | -0.19 [-0.34, -0.05] | -0.20 [-0.33, -0.06] | -0.12 [-0.31, +0.06] |

pKGFN's mean is lower at 24 of 24 budgets on the refined score, at 18 of 24 by C's rule against the `sample_around_best` arm, and at 16 of 24 by C's rule against C's runs.

## 3. Scores that need no model

| budget | best measured point: pKGFN regret x 1e-3 (geometric mean) | EIFN `sample_around_best` | d | best completed point, noiseless: pKGFN | EIFN | d | pKGFN's complete lineages (median) |
|---|---|---|---|---|---|---|---|
| 2 | 76.07 | 13.42 | +0.75 [+0.60, +0.91], p = 0.000, 0 of 48 lower, 5.67x | 58.30 | 8.58 | +0.83 [+0.68, +0.98], p = 0.000, 0 of 48 lower, 6.80x | 16 |
| 4 | 69.64 | 13.96 | +0.70 [+0.55, +0.84], p = 0.000, 4 of 48 lower, 4.99x | 53.85 | 6.50 | +0.92 [+0.78, +1.06], p = 0.000, 0 of 48 lower, 8.29x | 16 |
| 8 | 18.02 | 17.50 | +0.01 [-0.17, +0.20], p = 0.896, 24 of 48 lower, 1.03x | 13.33 | 5.18 | +0.41 [+0.23, +0.59], p = 0.000, 14 of 48 lower, 2.57x | 17 |
| 12 | 7.07 | 18.84 | -0.43 [-0.63, -0.22], p = 0.000, 37 of 48 lower, 2.67x | 4.26 | 3.93 | +0.03 [-0.13, +0.20], p = 0.688, 25 of 48 lower, 1.08x | 19 |
| 16 | 5.88 | 16.50 | -0.45 [-0.65, -0.25], p = 0.000, 38 of 48 lower, 2.80x | 2.95 | 3.02 | -0.01 [-0.17, +0.14], p = 0.898, 26 of 48 lower, 1.02x | 22 |
| 20 | 5.22 | 15.53 | -0.47 [-0.65, -0.30], p = 0.000, 39 of 48 lower, 2.98x | 2.37 | 2.41 | -0.01 [-0.16, +0.14], p = 0.920, 24 of 48 lower, 1.02x | 24 |
| 24 | 5.05 | 13.82 | -0.44 [-0.62, -0.26], p = 0.000, 38 of 48 lower, 2.74x | 2.15 | 2.26 | -0.02 [-0.17, +0.12], p = 0.777, 23 of 48 lower, 1.05x | 26 |

The best completed point of each pKGFN run equals the run's own `regret_best_completed` at every budget
and seed (asserted). Regrets under 1e-6 are set to 1e-6 before the log, as in the published tables.

## 4. The two EIFN arms against each other

The `sample_around_best` arm and C's runs are the same method, seeds, design and initial fits and differ only in
the raw samples of the acquisition search (AUDIT.md, finding 9: with the default raw samples the search often
stops short of the acquisition's maximum; with `sample_around_best` it is steadier). d = log10 regret
(`sample_around_best`) - log10 regret (C's runs); negative would mean the steadier search ends lower.

| evaluations | C's rule (the model's recommendation) | best evaluated point, noiseless |
|---|---|---|
| 4 | +0.09 [-0.08, +0.27], p = 0.305, 22 of 48 lower, 1.24x | +0.05 [-0.06, +0.16], p = 0.433, 24 of 48 lower, 1.11x |
| 8 | +0.17 [+0.03, +0.31], p = 0.027, 19 of 48 lower, 1.47x | +0.13 [+0.01, +0.24], p = 0.040, 18 of 48 lower, 1.33x |
| 12 | +0.16 [+0.02, +0.31], p = 0.038, 20 of 48 lower, 1.46x | +0.09 [-0.02, +0.21], p = 0.130, 20 of 48 lower, 1.24x |
| 16 | +0.09 [-0.10, +0.26], p = 0.355, 18 of 48 lower, 1.22x | +0.04 [-0.11, +0.17], p = 0.626, 23 of 48 lower, 1.09x |
| 20 | -0.10 [-0.29, +0.11], p = 0.353, 26 of 48 lower, 1.25x | +0.01 [-0.16, +0.18], p = 0.897, 20 of 48 lower, 1.03x |
| 24 | +0.07 [-0.12, +0.27], p = 0.477, 23 of 48 lower, 1.18x | +0.06 [-0.12, +0.23], p = 0.532, 19 of 48 lower, 1.14x |
| each seed's mean over 13 to 24 | +0.04 [-0.11, +0.18], p = 0.628, 25 of 48 lower, 1.09x | +0.05 [-0.10, +0.18], p = 0.544, 20 of 48 lower, 1.11x |

