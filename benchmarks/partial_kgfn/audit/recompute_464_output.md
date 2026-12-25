# Issue 464 / PR 468: the headline numbers recomputed from the raw per-seed files

Written by `audit/recompute_464.py` (it does not import `orc/pkgfn_analyze.py`). "Published" is `orc/results_pkgfn/summary.json` / `tables.md` at `c070ecab`; "mine" is this script. Budgets are full evaluations after the 16-point design (1051 each; 871 for the atomization-20 arm). Bootstrap intervals (20,000 resamples) and sign-flip p-values (200,000 flips) use this script's own random numbers, so they can differ from the published ones in the last digit.

## Summary

- **Reproduction.** 88 of 88 regret-table cells, 95 of 95 paired entries (n, mean, better-on counts), the spend, CALPHAD-stop, new-composition and knowledge-gradient tables, the probe summary and the provenance counts (5533, 12573, 2215, 2686 and 7665 steps) all come out as published. Intervals and p-values agree to resampling error. No published number was found to be miscomputed.
- **The budget rule** is the last state at or under the budget's cost, the same for both arms; no pKGFN value is credited with spend past the budget.
- **The lead late in the run is robust.** Over budgets 12 to 24, pKGFN (a) minus EIFN is -0.24 [-0.37, -0.11], p 0.001 (refined, against `sample_around_best`), -0.21 [-0.33, -0.10], p <0.001 (C's rule, against the two EIFN arms pooled) and -0.17 [-0.29, -0.06], p 0.006 (pKGFN refined against pooled EIFN by C's rule).
- **The lead early in the run depends on the scoring rule.** Over budgets 1 to 6: -0.18 [-0.29, -0.07], p 0.002 by the refined rule, but +0.20 [+0.13, +0.27], p <0.001 by C's rule (EIFN ahead), and -0.06 [-0.15, +0.03], p 0.217 with pKGFN on the refined rule and EIFN on C's rule, the better one for each. "pKGFN leads EIFN at every budget" holds for the refined score only. C's rule is not a fair early reading either: its fixed 1024-point grid has a regret floor of 0.0106 that no pKGFN run gets under before it completes a lineage (0 of 48 seeds at budgets 2 and 4; section 11).
- **At exactly 24 the size depends on the EIFN arm.** Against `sample_around_best`: 1.54x (refined, p 0.016) and 1.57x (C's rule, p 0.007). Against the third session's EIFN runs (C's rule): 1.33x, d -0.12 [-0.31, +0.06], p 0.206, better on 26 of 48. Against the two pooled: 1.44x, d -0.16 [-0.29, -0.03], p 0.020.
- **"Times lower" is a ratio of geometric means, and the per-seed ratios are heavy-tailed.** At 24 (refined): geometric means 1.54x, median of per-seed ratios 1.25x, ratio of medians 1.31x; Wilcoxon p 0.037, sign test p 0.059 (31 of 48); without the two most favorable seeds (36 and 32) d is -0.134, p 0.055. At 16 (refined) the result survives all of these (Wilcoxon p 0.002; d without the three most favorable seeds -0.200), except the sign test (p 0.059).
- **A single state at a budget is a noisy reading early on.** At budget 2 (refined) the published d is -0.234; the first state at or past the budget gives -0.130 and the mean over the last full evaluation's worth of states -0.146. At 16 and 24 the three readings agree to 0.03.
- **The refined rule is not the same computation in both arms** (pKGFN's is warm-started from its previous refined point, EIFN's is not). Its size is not measured here; section 11 gives what the recorded data show. The late-budget results do not hinge on it, since C's rule gives the same d at 16 and 24.
- **Provenance holds.** Results files equal their logs at every step; every attempt at a seed (3 h 10 min, long, rerun, both resumes) repeats the others exactly over shared steps, at full precision where two results files exist; the resumed seeds do not differ from the others in the headline differences.

## 1. Files behind each arm

| arm | seeds with a results file | seeds read from the log only | final cost reached budget 24 | results files flagged `truncated` |
|---|---|---|---|---|
| pKGFN (a), 3 h 10 min | 16 | 32 | 0 | 16 |
| pKGFN (d), 3 h 10 min | 41 | 7 | 5 | 36 |
| pKGFN (a), atomization 20 | 23 | 25 | 0 | 23 |
| pKGFN (a), 48 h cap | 48 | 0 | 48 | 0 |
| pKGFN (d), 9 h cap | 48 | 0 | 47 | 1 |
| EIFN, sample_around_best | 48 | 0 | 48 | 0 |
| EIFN, C's runs | 48 | 0 | 48 | 0 |

## 2. Which state counts as the regret at a budget

EIFN records one state per full evaluation, so its cost is exactly the budget's. A pKGFN run records a state after every partial evaluation, and its cost rarely lands on a budget. Two readings are possible: the last state whose cumulative cost does not exceed the budget (`last_at_or_under`), or the first state at or past it (`first_at_or_over`, which has spent up to one evaluation's cost more). The table counts, over every published paired mean, how many each reading reproduces to 4 decimals.

| published paired means checked | reproduced by `last_at_or_under` | reproduced by `first_at_or_over` | largest gap under `last_at_or_under` |
|---|---|---|---|
| 113 | 113 | 11 | 1.11e-16 |

So the published analysis uses `last_at_or_under` for pKGFN, which never credits pKGFN with spend past the budget. That treats the arms alike on cost. Everything below uses it unless a row says otherwise.

Sensitivity of the main comparison (pKGFN (a), 48 h cap, minus EIFN `sample_around_best`) to the reading, and to averaging pKGFN's log10 regret over every state in the last full evaluation's worth of cost before the budget (`window`):

| score | budget | d, last at or under (published) | d, first at or over | d, window mean [95%], p flip | pKGFN states per seed in the window (median) |
|---|---|---|---|---|---|
| refined | 2 | -0.234 | -0.130 | -0.146 [-0.29, -0.01], p 0.049 | 18 |
| refined | 4 | -0.177 | -0.194 | -0.185 [-0.33, -0.04], p 0.018 | 16 |
| refined | 8 | -0.117 | -0.141 | -0.156 [-0.29, -0.01], p 0.035 | 15 |
| refined | 12 | -0.192 | -0.182 | -0.189 [-0.31, -0.07], p 0.005 | 13 |
| refined | 16 | -0.278 | -0.281 | -0.282 [-0.43, -0.13], p <0.001 | 12 |
| refined | 20 | -0.257 | -0.263 | -0.258 [-0.42, -0.10], p 0.003 | 13 |
| refined | 24 | -0.188 | -0.214 | -0.201 [-0.35, -0.05], p 0.012 | 12 |
| rule | 2 | +0.153 | +0.163 | +0.193 [+0.08, +0.30], p 0.002 | 18 |
| rule | 4 | +0.148 | +0.184 | +0.164 [+0.06, +0.27], p 0.005 | 16 |
| rule | 8 | -0.056 | -0.064 | -0.048 [-0.19, +0.09], p 0.514 | 15 |
| rule | 12 | -0.254 | -0.256 | -0.199 [-0.36, -0.04], p 0.018 | 13 |
| rule | 16 | -0.281 | -0.277 | -0.266 [-0.43, -0.11], p 0.002 | 12 |
| rule | 20 | -0.170 | -0.172 | -0.141 [-0.30, +0.01], p 0.085 | 13 |
| rule | 24 | -0.196 | -0.209 | -0.200 [-0.34, -0.07], p 0.007 | 12 |

A pKGFN run stops at the first state at or past the budget. Its last state overshoots budget 24 by a median of 71 (largest 272) cost units for (a) and 61 (largest 277) for (d); 0 of 48 (a) runs end exactly on the budget. The published value at 24 is the state before that last step unless the run ends exactly on the budget.

One-step changes of log10 regret within a pKGFN run (all seeds and steps): mean absolute change, 99th percentile, and the share of steps that move the regret by more than a factor of 2:

| arm | score | mean abs change | 99th percentile | share of steps > 0.3 |
|---|---|---|---|---|
| pKGFN (a), 48 h cap | refined | 0.075 | 0.81 | 6.2% |
| pKGFN (a), 48 h cap | rule | 0.021 | 0.48 | 3.1% |
| pKGFN (d), 9 h cap | refined | 0.078 | 0.79 | 6.6% |
| pKGFN (d), 9 h cap | rule | 0.025 | 0.47 | 2.9% |

## 3. Geometric-mean regret by arm and budget (x 1e-3): published / mine (seeds)

### Refined recommendation (L-BFGS-B)

| arm | 0 | 2 | 4 | 8 | 12 | 16 | 20 | 24 |
|---|---|---|---|---|---|---|---|---|
| pKGFN (a), 3 h 10 min | 23.80 / 23.82 | 7.72 / 7.72 | 9.03 / 9.03 (45) | 7.81 / 7.81 (4) | n/a | n/a | n/a | n/a |
| pKGFN (d), 3 h 10 min | 32.00 / 31.98 (41) | 13.90 / 13.91 | 9.05 / 9.05 | 6.85 / 6.85 | 5.77 / 5.77 | 5.24 / 5.24 (45) | 5.20 / 5.20 (23) | 3.27 / 3.27 (5) |
| pKGFN (a), atomization 20 | 23.80 / 23.82 | 8.12 / 8.12 | 8.24 / 8.24 (47) | 7.89 / 7.89 (20) | n/a | n/a | n/a | n/a |
| pKGFN (a), 48 h cap | 23.80 / 23.82 | 7.73 / 7.73 | 8.17 / 8.17 | 7.53 / 7.53 | 5.54 / 5.54 | 4.69 / 4.69 | 3.63 / 3.63 | 3.52 / 3.52 |
| pKGFN (d), 9 h cap | 33.30 / 33.35 | 13.90 / 13.91 | 9.06 / 9.06 | 6.86 / 6.86 | 5.77 / 5.77 | 5.36 / 5.36 | 5.54 / 5.54 | 4.55 / 4.55 (47) |
| EIFN, sample_around_best | 23.80 / 23.82 | 13.20 / 13.23 | 12.30 / 12.27 | 9.87 / 9.87 | 8.62 / 8.62 | 8.88 / 8.88 | 6.56 / 6.56 | 5.42 / 5.42 |

### C's rule (1024 Sobol points and the complete points)

| arm | 0 | 2 | 4 | 8 | 12 | 16 | 20 | 24 |
|---|---|---|---|---|---|---|---|---|
| pKGFN (a), 3 h 10 min | 24.80 / 24.83 | 15.40 / 15.36 | 15.30 / 15.26 (45) | 9.44 / 9.44 (4) | n/a | n/a | n/a | n/a |
| pKGFN (d), 3 h 10 min | 33.20 / 33.23 (41) | 17.90 / 17.92 | 15.90 / 15.91 | 11.00 / 10.96 | 6.21 / 6.21 | 3.95 / 3.95 (45) | 3.12 / 3.12 (23) | 1.80 / 1.80 (5) |
| pKGFN (a), atomization 20 | 24.80 / 24.83 | 15.80 / 15.77 | 16.20 / 16.24 (47) | 8.71 / 8.71 (20) | n/a | n/a | n/a | n/a |
| pKGFN (a), 48 h cap | 24.80 / 24.83 | 15.30 / 15.34 | 15.20 / 15.16 | 7.75 / 7.75 | 4.68 / 4.68 | 3.94 / 3.94 | 3.65 / 3.65 | 3.51 / 3.51 |
| pKGFN (d), 9 h cap | 33.20 / 33.23 | 17.90 / 17.92 | 15.90 / 15.90 | 11.00 / 10.96 | 6.21 / 6.21 | 4.30 / 4.30 | 4.51 / 4.51 | 3.66 / 3.66 (47) |
| EIFN, sample_around_best | 24.80 / 24.83 | 10.80 / 10.78 | 10.80 / 10.79 | 8.81 / 8.81 | 8.39 / 8.39 | 7.52 / 7.52 | 5.41 / 5.41 | 5.52 / 5.52 |
| EIFN, C's runs | 24.80 / 24.83 | 9.51 / 9.51 | 8.69 / 8.69 | 6.01 / 6.01 | 5.76 / 5.76 | 6.17 / 6.17 | 6.76 / 6.76 | 4.66 / 4.66 |

88 of 88 table cells agree with the published ones to their 3 printed figures and in their seed counts.

## 4. Paired comparisons (first minus second, log10 regret; negative favors the first arm)

Published columns come from `summary.json`. Mine: the same mean and counts, a bootstrap interval and a sign-flip p of my own, then a paired t-test, Wilcoxon signed-rank, a sign test, the median paired difference, and three ways of stating "times lower regret": the ratio of geometric means (the published one), the ratio of medians, and the ratio of arithmetic means (second over first).

| comparison | score | budget | n pub / mine | d pub | d mine | interval pub | interval mine | p flip pub / mine | p t | p Wilcoxon | p sign | better pub | better mine | median d | ratio: geo / median / mean |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pKGFN (a), 3 h 10 min - EIFN, sample_around_best | refined | 2 | 48 / 48 | -0.234 | -0.234 | [-0.41, -0.08] | [-0.40, -0.08] | 0.006 / 0.006 | 0.007 | 0.008 | 0.193 | 29 / 19 | 29 / 19 | -0.230 | 1.71 / 1.31 / 1.83 |
| pKGFN (a), 3 h 10 min - EIFN, sample_around_best | refined | 4 | 45 / 45 | -0.145 | -0.145 | [-0.33, +0.03] | [-0.32, +0.03] | 0.110 / 0.110 | 0.110 | 0.109 | 0.766 | 24 / 21 | 24 / 21 | -0.093 | 1.40 / 1.39 / 1.59 |
| pKGFN (a), 3 h 10 min - EIFN, sample_around_best | refined | 8 | 4 / 4 | -0.034 | -0.034 | [-0.31, +0.24] | [-0.31, +0.24] | 1.000 / 1.000 | 0.852 | n/a | 1.000 | 2 / 2 | 2 / 2 | +0.028 | 1.08 / 0.96 / 1.15 |
| pKGFN (a), 3 h 10 min - EIFN, sample_around_best | rule | 2 | 48 / 48 | +0.154 | +0.154 | [+0.04, +0.26] | [+0.04, +0.26] | 0.010 / 0.009 | 0.009 | 0.010 | 0.008 | 14 / 33 | 14 / 33 | +0.208 | 0.70 / 0.71 / 0.96 |
| pKGFN (a), 3 h 10 min - EIFN, sample_around_best | rule | 4 | 45 / 45 | +0.132 | +0.132 | [+0.02, +0.24] | [+0.02, +0.23] | 0.020 / 0.021 | 0.020 | 0.022 | 0.007 | 13 / 32 | 13 / 32 | +0.187 | 0.74 / 0.63 / 0.97 |
| pKGFN (a), 3 h 10 min - EIFN, sample_around_best | rule | 8 | 4 / 4 | +0.336 | +0.336 | [-0.07, +0.61] | [-0.07, +0.61] | 0.250 / 0.249 | 0.214 | n/a | 0.625 | 1 / 3 | 1 / 3 | +0.500 | 0.46 / 0.40 / 0.42 |
| pKGFN (a), 3 h 10 min - EIFN, C's runs | rule | 2 | 48 / 48 | +0.208 | +0.208 | [+0.09, +0.32] | [+0.09, +0.33] | 0.001 / 0.001 | 0.001 | 0.002 | 0.001 | 12 / 35 | 12 / 35 | +0.245 | 0.62 / 0.63 / 0.84 |
| pKGFN (a), 3 h 10 min - EIFN, C's runs | rule | 4 | 45 / 45 | +0.257 | +0.257 | [+0.13, +0.38] | [+0.12, +0.39] | <0.001 / <0.001 | <0.001 | <0.001 | <0.001 | 11 / 34 | 11 / 34 | +0.259 | 0.55 / 0.52 / 0.86 |
| pKGFN (a), 3 h 10 min - EIFN, C's runs | rule | 8 | 4 / 4 | +0.434 | +0.434 | [-0.27, +1.05] | [-0.27, +1.05] | 0.375 / 0.375 | 0.340 | n/a | 0.625 | 1 / 3 | 1 / 3 | +0.523 | 0.37 / 0.40 / 0.53 |
| EIFN, sample_around_best - EIFN, C's runs | rule | 2 | 48 / 48 | +0.054 | +0.054 | [-0.07, +0.18] | [-0.07, +0.19] | 0.433 / 0.434 | 0.429 | 0.725 | 0.771 | 25 / 22 | 25 / 22 | -0.000 | 0.88 / 0.88 / 0.88 |
| EIFN, sample_around_best - EIFN, C's runs | rule | 4 | 48 / 48 | +0.094 | +0.094 | [-0.08, +0.28] | [-0.08, +0.27] | 0.304 / 0.305 | 0.304 | 0.473 | 0.665 | 22 / 26 | 22 / 26 | +0.019 | 0.81 / 0.93 / 0.91 |
| EIFN, sample_around_best - EIFN, C's runs | rule | 8 | 48 / 48 | +0.166 | +0.166 | [+0.03, +0.31] | [+0.03, +0.31] | 0.027 / 0.026 | 0.028 | 0.033 | 0.193 | 19 / 29 | 19 / 29 | +0.051 | 0.68 / 0.75 / 0.88 |
| EIFN, sample_around_best - EIFN, C's runs | rule | 12 | 48 / 48 | +0.163 | +0.163 | [+0.01, +0.31] | [+0.01, +0.31] | 0.038 / 0.039 | 0.038 | 0.045 | 0.312 | 20 / 28 | 20 / 28 | +0.197 | 0.69 / 0.55 / 0.63 |
| EIFN, sample_around_best - EIFN, C's runs | rule | 16 | 48 / 48 | +0.086 | +0.086 | [-0.10, +0.26] | [-0.09, +0.26] | 0.358 / 0.357 | 0.358 | 0.226 | 0.111 | 18 / 30 | 18 / 30 | +0.245 | 0.82 / 0.57 / 0.82 |
| EIFN, sample_around_best - EIFN, C's runs | rule | 20 | 48 / 48 | -0.097 | -0.097 | [-0.29, +0.11] | [-0.29, +0.11] | 0.352 / 0.353 | 0.352 | 0.373 | 0.665 | 26 / 22 | 26 / 22 | -0.152 | 1.25 / 1.15 / 1.32 |
| EIFN, sample_around_best - EIFN, C's runs | rule | 24 | 48 / 48 | +0.073 | +0.073 | [-0.12, +0.29] | [-0.12, +0.27] | 0.478 / 0.478 | 0.477 | 0.644 | 0.885 | 23 / 25 | 23 / 25 | +0.045 | 0.84 / 0.70 / 1.08 |
| pKGFN (a), 3 h 10 min - pKGFN (d), 3 h 10 min | refined | 2 | 48 / 48 | -0.255 | -0.255 | [-0.42, -0.08] | [-0.42, -0.08] | 0.006 / 0.006 | 0.006 | 0.003 | 0.002 | 35 / 13 | 35 / 13 | -0.270 | 1.80 / 1.93 / 1.88 |
| pKGFN (a), 3 h 10 min - pKGFN (d), 3 h 10 min | refined | 4 | 45 / 45 | -0.018 | -0.018 | [-0.16, +0.13] | [-0.17, +0.13] | 0.810 / 0.810 | 0.810 | 0.729 | 0.766 | 24 / 21 | 24 / 21 | -0.008 | 1.04 / 1.24 / 1.15 |
| pKGFN (a), 3 h 10 min - pKGFN (d), 3 h 10 min | refined | 8 | 4 / 4 | +0.230 | +0.230 | [-0.09, +0.47] | [-0.09, +0.47] | 0.376 / 0.374 | 0.275 | n/a | 0.625 | 1 / 3 | 1 / 3 | +0.317 | 0.59 / 0.50 / 0.78 |
| pKGFN (d), 3 h 10 min - EIFN, sample_around_best | refined | 2 | 48 / 48 | +0.022 | +0.022 | [-0.13, +0.17] | [-0.13, +0.17] | 0.778 / 0.778 | 0.779 | 0.636 | 0.471 | 21 / 27 | 21 / 27 | +0.114 | 0.95 / 0.68 / 0.97 |
| pKGFN (d), 3 h 10 min - EIFN, sample_around_best | refined | 4 | 48 / 48 | -0.132 | -0.132 | [-0.28, +0.02] | [-0.28, +0.02] | 0.101 / 0.102 | 0.101 | 0.142 | 0.665 | 26 / 22 | 26 / 22 | -0.078 | 1.36 / 1.15 / 1.40 |
| pKGFN (d), 3 h 10 min - EIFN, sample_around_best | refined | 8 | 48 / 48 | -0.159 | -0.159 | [-0.37, +0.04] | [-0.37, +0.05] | 0.145 / 0.143 | 0.145 | 0.219 | 0.193 | 29 / 19 | 29 / 19 | -0.128 | 1.44 / 1.14 / 1.15 |
| pKGFN (d), 3 h 10 min - EIFN, sample_around_best | refined | 12 | 48 / 48 | -0.175 | -0.175 | [-0.37, -0.01] | [-0.35, -0.01] | 0.055 / 0.055 | 0.056 | 0.126 | 0.312 | 28 / 20 | 28 / 20 | -0.099 | 1.49 / 1.48 / 1.43 |
| pKGFN (d), 3 h 10 min - EIFN, sample_around_best | refined | 16 | 45 / 45 | -0.240 | -0.240 | [-0.39, -0.09] | [-0.39, -0.09] | 0.004 / 0.004 | 0.004 | 0.010 | 0.135 | 28 / 17 | 28 / 17 | -0.139 | 1.74 / 1.70 / 1.38 |
| pKGFN (d), 3 h 10 min - EIFN, sample_around_best | refined | 20 | 23 / 23 | -0.119 | -0.119 | [-0.34, +0.09] | [-0.34, +0.11] | 0.309 / 0.308 | 0.312 | 0.393 | 0.405 | 14 / 9 | 14 / 9 | -0.127 | 1.31 / 1.53 / 1.30 |
| pKGFN (d), 3 h 10 min - EIFN, sample_around_best | refined | 24 | 5 / 5 | -0.075 | -0.075 | [-0.54, +0.39] | [-0.54, +0.39] | 0.813 / 0.813 | 0.793 | n/a | 1.000 | 3 / 2 | 3 / 2 | -0.313 | 1.19 / 0.58 / 1.14 |
| pKGFN (d), 3 h 10 min - EIFN, sample_around_best | rule | 2 | 48 / 48 | +0.221 | +0.221 | [+0.10, +0.33] | [+0.11, +0.33] | <0.001 / <0.001 | <0.001 | <0.001 | <0.001 | 12 / 36 | 12 / 36 | +0.204 | 0.60 / 0.69 / 0.81 |
| pKGFN (d), 3 h 10 min - EIFN, sample_around_best | rule | 4 | 48 / 48 | +0.169 | +0.169 | [+0.06, +0.28] | [+0.06, +0.28] | 0.006 / 0.005 | 0.005 | 0.007 | 0.006 | 14 / 34 | 14 / 34 | +0.210 | 0.68 / 0.60 / 0.90 |
| pKGFN (d), 3 h 10 min - EIFN, sample_around_best | rule | 8 | 48 / 48 | +0.095 | +0.095 | [-0.05, +0.23] | [-0.04, +0.23] | 0.189 / 0.190 | 0.188 | 0.142 | 0.885 | 23 / 25 | 23 / 25 | +0.116 | 0.80 / 0.79 / 0.90 |
| pKGFN (d), 3 h 10 min - EIFN, sample_around_best | rule | 12 | 48 / 48 | -0.131 | -0.131 | [-0.31, +0.05] | [-0.30, +0.04] | 0.152 / 0.153 | 0.153 | 0.207 | 0.312 | 28 / 20 | 28 / 20 | -0.178 | 1.35 / 0.88 / 1.37 |
| pKGFN (d), 3 h 10 min - EIFN, sample_around_best | rule | 16 | 45 / 45 | -0.275 | -0.275 | [-0.48, -0.08] | [-0.47, -0.08] | 0.009 / 0.008 | 0.009 | 0.008 | 0.072 | 29 / 16 | 29 / 16 | -0.265 | 1.88 / 2.38 / 1.54 |
| pKGFN (d), 3 h 10 min - EIFN, sample_around_best | rule | 20 | 23 / 23 | -0.239 | -0.239 | [-0.46, -0.01] | [-0.46, -0.00] | 0.060 / 0.059 | 0.059 | 0.042 | 0.035 | 17 / 6 | 17 / 6 | -0.222 | 1.73 / 2.47 / 1.86 |
| pKGFN (d), 3 h 10 min - EIFN, sample_around_best | rule | 24 | 5 / 5 | -0.342 | -0.342 | [-0.75, +0.09] | [-0.79, +0.11] | 0.249 / 0.248 | 0.244 | n/a | 0.375 | 4 / 1 | 4 / 1 | -0.360 | 2.20 / 1.74 / 2.14 |
| pKGFN (d), 3 h 10 min - EIFN, C's runs | rule | 2 | 48 / 48 | +0.275 | +0.275 | [+0.17, +0.38] | [+0.17, +0.39] | <0.001 / <0.001 | <0.001 | <0.001 | <0.001 | 11 / 35 | 11 / 35 | +0.243 | 0.53 / 0.61 / 0.71 |
| pKGFN (d), 3 h 10 min - EIFN, C's runs | rule | 4 | 48 / 48 | +0.262 | +0.262 | [+0.13, +0.39] | [+0.13, +0.39] | <0.001 / <0.001 | <0.001 | <0.001 | 0.029 | 16 / 32 | 16 / 32 | +0.186 | 0.55 / 0.56 / 0.82 |
| pKGFN (d), 3 h 10 min - EIFN, C's runs | rule | 8 | 48 / 48 | +0.261 | +0.261 | [+0.11, +0.41] | [+0.11, +0.41] | 0.002 / 0.002 | 0.001 | <0.001 | 0.002 | 13 / 35 | 13 / 35 | +0.336 | 0.55 / 0.59 / 0.79 |
| pKGFN (d), 3 h 10 min - EIFN, C's runs | rule | 12 | 48 / 48 | +0.033 | +0.033 | [-0.13, +0.19] | [-0.12, +0.19] | 0.685 / 0.685 | 0.686 | 0.718 | 0.885 | 25 / 23 | 25 / 23 | -0.071 | 0.93 / 0.48 / 0.86 |
| pKGFN (d), 3 h 10 min - EIFN, C's runs | rule | 16 | 45 / 45 | -0.195 | -0.195 | [-0.38, -0.02] | [-0.37, -0.03] | 0.034 / 0.034 | 0.034 | 0.074 | 0.135 | 28 / 17 | 28 / 17 | -0.233 | 1.57 / 1.32 / 1.29 |
| pKGFN (d), 3 h 10 min - EIFN, C's runs | rule | 20 | 23 / 23 | -0.296 | -0.296 | [-0.52, -0.05] | [-0.52, -0.06] | 0.024 / 0.024 | 0.023 | 0.016 | 0.093 | 16 / 7 | 16 / 7 | -0.271 | 1.98 / 2.61 / 1.78 |
| pKGFN (d), 3 h 10 min - EIFN, C's runs | rule | 24 | 5 / 5 | -0.575 | -0.575 | [-0.84, -0.32] | [-0.84, -0.32] | 0.062 / 0.063 | 0.019 | n/a | 0.062 | 5 / 0 | 5 / 0 | -0.556 | 3.76 / 5.33 / 3.41 |
| pKGFN (a), atomization 20 - EIFN, sample_around_best | refined | 2 | 48 / 48 | -0.212 | -0.212 | [-0.39, -0.04] | [-0.39, -0.04] | 0.021 / 0.022 | 0.022 | 0.065 | 0.885 | 25 / 23 | 25 / 23 | -0.055 | 1.63 / 1.14 / 1.54 |
| pKGFN (a), atomization 20 - EIFN, sample_around_best | refined | 4 | 47 / 47 | -0.163 | -0.163 | [-0.31, -0.01] | [-0.32, -0.01] | 0.050 / 0.051 | 0.050 | 0.053 | 0.382 | 27 / 20 | 27 / 20 | -0.135 | 1.46 / 1.38 / 1.69 |
| pKGFN (a), atomization 20 - EIFN, sample_around_best | refined | 8 | 20 / 20 | -0.079 | -0.079 | [-0.23, +0.09] | [-0.24, +0.09] | 0.364 / 0.365 | 0.368 | 0.277 | 0.263 | 13 / 7 | 13 / 7 | -0.148 | 1.20 / 1.37 / 1.37 |
| pKGFN (a), atomization 20 - pKGFN (a), 3 h 10 min | refined | 2 | 48 / 48 | +0.021 | +0.021 | [-0.09, +0.12] | [-0.08, +0.12] | 0.683 / 0.684 | 0.682 | 0.330 | 0.111 | 18 / 30 | 18 / 30 | +0.053 | 0.95 / 0.87 / 0.84 |
| pKGFN (a), atomization 20 - pKGFN (a), 3 h 10 min | refined | 4 | 45 / 45 | -0.029 | -0.029 | [-0.12, +0.06] | [-0.13, +0.06] | 0.570 / 0.570 | 0.557 | 0.991 | 0.766 | 24 / 21 | 24 / 21 | -0.011 | 1.07 / 1.02 / 1.07 |
| pKGFN (a), atomization 20 - pKGFN (a), 3 h 10 min | refined | 8 | 4 / 4 | +0.024 | +0.024 | [-0.10, +0.13] | [-0.10, +0.13] | 0.625 / 0.623 | 0.739 | n/a | 0.625 | 1 / 3 | 1 / 3 | +0.045 | 0.95 / 0.88 / 0.86 |
| pKGFN (a), 48 h cap - EIFN, sample_around_best | refined | 2 | 48 / 48 | -0.234 | -0.234 | [-0.41, -0.08] | [-0.40, -0.08] | 0.006 / 0.006 | 0.007 | 0.008 | 0.193 | 29 / 19 | 29 / 19 | -0.231 | 1.71 / 1.31 / 1.83 |
| pKGFN (a), 48 h cap - EIFN, sample_around_best | refined | 4 | 48 / 48 | -0.177 | -0.177 | [-0.35, -0.02] | [-0.35, -0.01] | 0.044 / 0.044 | 0.045 | 0.036 | 0.471 | 27 / 21 | 27 / 21 | -0.165 | 1.50 / 1.46 / 1.65 |
| pKGFN (a), 48 h cap - EIFN, sample_around_best | refined | 8 | 48 / 48 | -0.117 | -0.117 | [-0.29, +0.05] | [-0.29, +0.05] | 0.188 / 0.187 | 0.188 | 0.207 | 0.665 | 26 / 22 | 26 / 22 | -0.180 | 1.31 / 1.22 / 1.36 |
| pKGFN (a), 48 h cap - EIFN, sample_around_best | refined | 12 | 48 / 48 | -0.192 | -0.192 | [-0.32, -0.07] | [-0.31, -0.07] | 0.004 / 0.004 | 0.003 | 0.005 | 0.059 | 31 / 17 | 31 / 17 | -0.215 | 1.56 / 1.36 / 1.77 |
| pKGFN (a), 48 h cap - EIFN, sample_around_best | refined | 16 | 48 / 48 | -0.278 | -0.278 | [-0.43, -0.13] | [-0.43, -0.13] | <0.001 / <0.001 | <0.001 | 0.002 | 0.059 | 31 / 17 | 31 / 17 | -0.199 | 1.90 / 1.80 / 1.63 |
| pKGFN (a), 48 h cap - EIFN, sample_around_best | refined | 20 | 48 / 48 | -0.257 | -0.257 | [-0.45, -0.08] | [-0.44, -0.08] | 0.008 / 0.008 | 0.009 | 0.022 | 0.111 | 30 / 18 | 30 / 18 | -0.193 | 1.81 / 1.26 / 1.50 |
| pKGFN (a), 48 h cap - EIFN, sample_around_best | refined | 24 | 48 / 48 | -0.188 | -0.188 | [-0.34, -0.05] | [-0.34, -0.05] | 0.015 / 0.016 | 0.016 | 0.037 | 0.059 | 31 / 17 | 31 / 17 | -0.097 | 1.54 / 1.31 / 1.41 |
| pKGFN (a), 48 h cap - EIFN, sample_around_best | rule | 2 | 48 / 48 | +0.153 | +0.153 | [+0.04, +0.26] | [+0.04, +0.26] | 0.010 / 0.010 | 0.010 | 0.010 | 0.008 | 14 / 33 | 14 / 33 | +0.208 | 0.70 / 0.71 / 0.96 |
| pKGFN (a), 48 h cap - EIFN, sample_around_best | rule | 4 | 48 / 48 | +0.148 | +0.148 | [+0.04, +0.25] | [+0.04, +0.25] | 0.011 / 0.011 | 0.010 | 0.013 | 0.006 | 14 / 34 | 14 / 34 | +0.198 | 0.71 / 0.60 / 0.95 |
| pKGFN (a), 48 h cap - EIFN, sample_around_best | rule | 8 | 48 / 48 | -0.056 | -0.056 | [-0.21, +0.09] | [-0.20, +0.09] | 0.466 / 0.467 | 0.468 | 0.651 | 0.885 | 25 / 23 | 25 / 23 | -0.086 | 1.14 / 0.82 / 1.18 |
| pKGFN (a), 48 h cap - EIFN, sample_around_best | rule | 12 | 48 / 48 | -0.254 | -0.254 | [-0.42, -0.08] | [-0.42, -0.09] | 0.004 / 0.004 | 0.004 | 0.007 | 0.059 | 31 / 17 | 31 / 17 | -0.220 | 1.79 / 2.14 / 1.74 |
| pKGFN (a), 48 h cap - EIFN, sample_around_best | rule | 16 | 48 / 48 | -0.281 | -0.281 | [-0.44, -0.12] | [-0.44, -0.12] | 0.001 / 0.001 | 0.001 | 0.002 | 0.013 | 33 / 15 | 33 / 15 | -0.292 | 1.91 / 2.29 / 1.75 |
| pKGFN (a), 48 h cap - EIFN, sample_around_best | rule | 20 | 48 / 48 | -0.170 | -0.170 | [-0.33, -0.01] | [-0.33, -0.01] | 0.050 / 0.049 | 0.049 | 0.048 | 0.013 | 33 / 15 | 33 / 15 | -0.184 | 1.48 / 1.64 / 1.35 |
| pKGFN (a), 48 h cap - EIFN, sample_around_best | rule | 24 | 48 / 48 | -0.196 | -0.196 | [-0.34, -0.06] | [-0.33, -0.06] | 0.007 / 0.007 | 0.007 | 0.015 | 0.029 | 32 / 16 | 32 / 16 | -0.178 | 1.57 / 1.41 / 1.50 |
| pKGFN (a), 48 h cap - EIFN, C's runs | rule | 2 | 48 / 48 | +0.208 | +0.208 | [+0.09, +0.32] | [+0.09, +0.33] | 0.001 / 0.001 | 0.001 | 0.002 | 0.002 | 12 / 34 | 12 / 34 | +0.245 | 0.62 / 0.63 / 0.84 |
| pKGFN (a), 48 h cap - EIFN, C's runs | rule | 4 | 48 / 48 | +0.241 | +0.241 | [+0.12, +0.37] | [+0.12, +0.37] | <0.001 / <0.001 | <0.001 | <0.001 | 0.002 | 13 / 35 | 13 / 35 | +0.240 | 0.57 / 0.56 / 0.87 |
| pKGFN (a), 48 h cap - EIFN, C's runs | rule | 8 | 48 / 48 | +0.111 | +0.111 | [-0.07, +0.29] | [-0.08, +0.29] | 0.248 / 0.248 | 0.249 | 0.157 | 0.111 | 18 / 30 | 18 / 30 | +0.187 | 0.78 / 0.61 / 1.04 |
| pKGFN (a), 48 h cap - EIFN, C's runs | rule | 12 | 48 / 48 | -0.090 | -0.090 | [-0.26, +0.06] | [-0.25, +0.06] | 0.285 / 0.284 | 0.281 | 0.341 | 0.193 | 29 / 19 | 29 / 19 | -0.091 | 1.23 / 1.17 / 1.09 |
| pKGFN (a), 48 h cap - EIFN, C's runs | rule | 16 | 48 / 48 | -0.195 | -0.195 | [-0.36, -0.04] | [-0.36, -0.04] | 0.022 / 0.021 | 0.023 | 0.047 | 0.059 | 31 / 17 | 31 / 17 | -0.079 | 1.57 / 1.30 / 1.43 |
| pKGFN (a), 48 h cap - EIFN, C's runs | rule | 20 | 48 / 48 | -0.267 | -0.267 | [-0.42, -0.09] | [-0.43, -0.10] | 0.003 / 0.003 | 0.003 | 0.002 | 0.006 | 34 / 14 | 34 / 14 | -0.315 | 1.85 / 1.88 / 1.78 |
| pKGFN (a), 48 h cap - EIFN, C's runs | rule | 24 | 48 / 48 | -0.123 | -0.123 | [-0.30, +0.06] | [-0.31, +0.06] | 0.206 / 0.206 | 0.206 | 0.306 | 0.665 | 26 / 22 | 26 / 22 | -0.074 | 1.33 / 0.98 / 1.62 |
| pKGFN (d), 9 h cap - EIFN, sample_around_best | refined | 2 | 48 / 48 | +0.022 | +0.022 | [-0.13, +0.17] | [-0.13, +0.17] | 0.777 / 0.777 | 0.778 | 0.629 | 0.471 | 21 / 27 | 21 / 27 | +0.114 | 0.95 / 0.68 / 0.97 |
| pKGFN (d), 9 h cap - EIFN, sample_around_best | refined | 4 | 48 / 48 | -0.132 | -0.132 | [-0.28, +0.02] | [-0.29, +0.02] | 0.102 / 0.103 | 0.102 | 0.145 | 0.665 | 26 / 22 | 26 / 22 | -0.078 | 1.35 / 1.15 / 1.40 |
| pKGFN (d), 9 h cap - EIFN, sample_around_best | refined | 8 | 48 / 48 | -0.158 | -0.158 | [-0.37, +0.04] | [-0.37, +0.04] | 0.146 / 0.146 | 0.146 | 0.219 | 0.193 | 29 / 19 | 29 / 19 | -0.129 | 1.44 / 1.14 / 1.15 |
| pKGFN (d), 9 h cap - EIFN, sample_around_best | refined | 12 | 48 / 48 | -0.175 | -0.175 | [-0.37, -0.01] | [-0.36, -0.01] | 0.055 / 0.053 | 0.056 | 0.123 | 0.312 | 28 / 20 | 28 / 20 | -0.099 | 1.50 / 1.48 / 1.43 |
| pKGFN (d), 9 h cap - EIFN, sample_around_best | refined | 16 | 48 / 48 | -0.219 | -0.219 | [-0.37, -0.07] | [-0.37, -0.07] | 0.008 / 0.007 | 0.008 | 0.017 | 0.193 | 29 / 19 | 29 / 19 | -0.131 | 1.66 / 1.60 / 1.34 |
| pKGFN (d), 9 h cap - EIFN, sample_around_best | refined | 20 | 48 / 48 | -0.074 | -0.074 | [-0.23, +0.07] | [-0.23, +0.07] | 0.353 / 0.355 | 0.353 | 0.673 | 0.885 | 25 / 23 | 25 / 23 | -0.014 | 1.18 / 1.30 / 1.15 |
| pKGFN (d), 9 h cap - EIFN, sample_around_best | refined | 24 | 47 / 47 | -0.092 | -0.092 | [-0.24, +0.06] | [-0.24, +0.05] | 0.229 / 0.230 | 0.228 | 0.369 | 0.771 | 25 / 22 | 25 / 22 | -0.026 | 1.24 / 0.82 / 1.12 |
| pKGFN (d), 9 h cap - EIFN, sample_around_best | rule | 2 | 48 / 48 | +0.221 | +0.221 | [+0.10, +0.33] | [+0.11, +0.33] | <0.001 / <0.001 | <0.001 | <0.001 | <0.001 | 12 / 36 | 12 / 36 | +0.204 | 0.60 / 0.69 / 0.81 |
| pKGFN (d), 9 h cap - EIFN, sample_around_best | rule | 4 | 48 / 48 | +0.169 | +0.169 | [+0.06, +0.28] | [+0.06, +0.28] | 0.006 / 0.006 | 0.005 | 0.007 | 0.006 | 14 / 34 | 14 / 34 | +0.210 | 0.68 / 0.60 / 0.90 |
| pKGFN (d), 9 h cap - EIFN, sample_around_best | rule | 8 | 48 / 48 | +0.095 | +0.095 | [-0.05, +0.23] | [-0.04, +0.23] | 0.189 / 0.188 | 0.188 | 0.142 | 0.885 | 23 / 25 | 23 / 25 | +0.116 | 0.80 / 0.79 / 0.90 |
| pKGFN (d), 9 h cap - EIFN, sample_around_best | rule | 12 | 48 / 48 | -0.131 | -0.131 | [-0.31, +0.05] | [-0.30, +0.04] | 0.151 / 0.151 | 0.152 | 0.207 | 0.312 | 28 / 20 | 28 / 20 | -0.179 | 1.35 / 0.88 / 1.37 |
| pKGFN (d), 9 h cap - EIFN, sample_around_best | rule | 16 | 48 / 48 | -0.242 | -0.242 | [-0.44, -0.06] | [-0.44, -0.06] | 0.016 / 0.016 | 0.017 | 0.017 | 0.111 | 30 / 18 | 30 / 18 | -0.244 | 1.75 / 2.30 / 1.42 |
| pKGFN (d), 9 h cap - EIFN, sample_around_best | rule | 20 | 48 / 48 | -0.079 | -0.079 | [-0.25, +0.09] | [-0.25, +0.09] | 0.374 / 0.374 | 0.374 | 0.373 | 0.665 | 26 / 22 | 26 / 22 | -0.070 | 1.20 / 1.82 / 1.14 |
| pKGFN (d), 9 h cap - EIFN, sample_around_best | rule | 24 | 47 / 47 | -0.198 | -0.198 | [-0.35, -0.04] | [-0.35, -0.05] | 0.015 / 0.015 | 0.015 | 0.021 | 0.040 | 31 / 16 | 31 / 16 | -0.169 | 1.58 / 1.85 / 1.31 |
| pKGFN (d), 9 h cap - EIFN, C's runs | rule | 2 | 48 / 48 | +0.275 | +0.275 | [+0.17, +0.38] | [+0.17, +0.38] | <0.001 / <0.001 | <0.001 | <0.001 | <0.001 | 11 / 35 | 11 / 35 | +0.243 | 0.53 / 0.61 / 0.71 |
| pKGFN (d), 9 h cap - EIFN, C's runs | rule | 4 | 48 / 48 | +0.262 | +0.262 | [+0.13, +0.39] | [+0.13, +0.39] | <0.001 / <0.001 | <0.001 | <0.001 | 0.029 | 16 / 32 | 16 / 32 | +0.186 | 0.55 / 0.56 / 0.82 |
| pKGFN (d), 9 h cap - EIFN, C's runs | rule | 8 | 48 / 48 | +0.261 | +0.261 | [+0.11, +0.41] | [+0.11, +0.41] | 0.002 / 0.002 | 0.001 | <0.001 | 0.002 | 13 / 35 | 13 / 35 | +0.335 | 0.55 / 0.59 / 0.79 |
| pKGFN (d), 9 h cap - EIFN, C's runs | rule | 12 | 48 / 48 | +0.032 | +0.032 | [-0.13, +0.19] | [-0.12, +0.19] | 0.689 / 0.687 | 0.690 | 0.733 | 0.885 | 25 / 23 | 25 / 23 | -0.071 | 0.93 / 0.48 / 0.86 |
| pKGFN (d), 9 h cap - EIFN, C's runs | rule | 16 | 48 / 48 | -0.156 | -0.156 | [-0.33, +0.01] | [-0.33, +0.01] | 0.078 / 0.079 | 0.079 | 0.172 | 0.312 | 28 / 20 | 28 / 20 | -0.225 | 1.43 / 1.30 / 1.16 |
| pKGFN (d), 9 h cap - EIFN, C's runs | rule | 20 | 48 / 48 | -0.175 | -0.175 | [-0.33, -0.00] | [-0.34, -0.01] | 0.045 / 0.046 | 0.045 | 0.061 | 0.312 | 28 / 20 | 28 / 20 | -0.212 | 1.50 / 2.09 / 1.51 |
| pKGFN (d), 9 h cap - EIFN, C's runs | rule | 24 | 47 / 47 | -0.110 | -0.110 | [-0.30, +0.09] | [-0.31, +0.09] | 0.287 / 0.287 | 0.287 | 0.326 | 0.243 | 28 / 19 | 28 / 19 | -0.211 | 1.29 / 1.29 / 1.41 |
| pKGFN (a), 48 h cap - pKGFN (d), 9 h cap | refined | 2 | 48 / 48 | -0.255 | -0.255 | [-0.42, -0.08] | [-0.42, -0.08] | 0.006 / 0.006 | 0.006 | 0.003 | 0.002 | 35 / 13 | 35 / 13 | -0.270 | 1.80 / 1.93 / 1.88 |
| pKGFN (a), 48 h cap - pKGFN (d), 9 h cap | refined | 4 | 48 / 48 | -0.045 | -0.045 | [-0.19, +0.10] | [-0.18, +0.09] | 0.540 / 0.541 | 0.539 | 0.430 | 0.471 | 27 / 21 | 27 / 21 | -0.039 | 1.11 / 1.27 / 1.18 |
| pKGFN (a), 48 h cap - pKGFN (d), 9 h cap | refined | 8 | 48 / 48 | +0.041 | +0.041 | [-0.14, +0.23] | [-0.15, +0.23] | 0.679 / 0.678 | 0.678 | 0.883 | 0.665 | 22 / 26 | 22 / 26 | +0.074 | 0.91 / 1.07 / 1.18 |
| pKGFN (a), 48 h cap - pKGFN (d), 9 h cap | refined | 12 | 48 / 48 | -0.018 | -0.018 | [-0.16, +0.14] | [-0.16, +0.13] | 0.818 / 0.816 | 0.816 | 0.418 | 0.885 | 25 / 23 | 25 / 23 | -0.020 | 1.04 / 0.92 / 1.23 |
| pKGFN (a), 48 h cap - pKGFN (d), 9 h cap | refined | 16 | 48 / 48 | -0.059 | -0.059 | [-0.23, +0.10] | [-0.23, +0.11] | 0.502 / 0.502 | 0.501 | 0.681 | 0.885 | 23 / 25 | 23 / 25 | +0.047 | 1.14 / 1.13 / 1.22 |
| pKGFN (a), 48 h cap - pKGFN (d), 9 h cap | refined | 20 | 48 / 48 | -0.183 | -0.183 | [-0.37, -0.01] | [-0.36, -0.02] | 0.042 / 0.042 | 0.043 | 0.048 | 0.193 | 29 / 19 | 29 / 19 | -0.126 | 1.52 / 0.97 / 1.30 |
| pKGFN (a), 48 h cap - pKGFN (d), 9 h cap | refined | 24 | 47 / 47 | -0.103 | -0.103 | [-0.28, +0.08] | [-0.27, +0.08] | 0.260 / 0.261 | 0.260 | 0.179 | 0.771 | 25 / 22 | 25 / 22 | -0.132 | 1.27 / 1.59 / 1.26 |

95 of 95 published paired entries (n, mean, and the better-on counts) are reproduced exactly.

## 5. The PR 468 headlines

| headline | n | ratio of geometric means | ratio of medians | median of per-seed ratios | ratio of arithmetic means | d [95%] | p flip | p t | p Wilcoxon | p sign | better / worse |
|---|---|---|---|---|---|---|---|---|---|---|---|
| (a) at 16, refined: "1.9x lower, p < 0.001" | 48 | 1.90 | 1.80 | 1.58 | 1.63 | -0.278 [-0.43, -0.13] | <0.001 | <0.001 | 0.002 | 0.059 | 31 / 17 |
| (a) at 16, C's rule: "p = 0.001" | 48 | 1.91 | 2.29 | 1.96 | 1.75 | -0.281 [-0.44, -0.12] | 0.001 | 0.001 | 0.002 | 0.013 | 33 / 15 |
| (d) at 16, refined: "1.7x" | 48 | 1.66 | 1.60 | 1.35 | 1.34 | -0.219 [-0.37, -0.07] | 0.007 | 0.008 | 0.017 | 0.193 | 29 / 19 |
| (d) at 16, C's rule | 48 | 1.75 | 2.30 | 1.75 | 1.42 | -0.242 [-0.44, -0.06] | 0.016 | 0.017 | 0.017 | 0.111 | 30 / 18 |
| (a) at 24, refined: "1.5x, p = 0.015, 31 of 48" | 48 | 1.54 | 1.31 | 1.25 | 1.41 | -0.188 [-0.34, -0.05] | 0.016 | 0.016 | 0.037 | 0.059 | 31 / 17 |
| (a) at 24, C's rule: "1.6x, p = 0.007" | 48 | 1.57 | 1.41 | 1.51 | 1.50 | -0.196 [-0.33, -0.06] | 0.007 | 0.007 | 0.015 | 0.029 | 32 / 16 |
| (a) at 24 against C's EIFN runs, C's rule | 48 | 1.33 | 0.98 | 1.19 | 1.62 | -0.123 [-0.31, +0.06] | 0.206 | 0.206 | 0.306 | 0.665 | 26 / 22 |
| (d) at 24, refined | 47 | 1.24 | 0.82 | 1.06 | 1.12 | -0.092 [-0.24, +0.05] | 0.230 | 0.228 | 0.369 | 0.771 | 25 / 22 |
| (d) at 24, C's rule | 47 | 1.58 | 1.85 | 1.48 | 1.31 | -0.198 [-0.35, -0.05] | 0.015 | 0.015 | 0.021 | 0.040 | 31 / 16 |
| (a) at 2, refined (the Dec 16 headline "1.7 times, p = 0.006") | 48 | 1.71 | 1.31 | 1.70 | 1.83 | -0.234 [-0.40, -0.08] | 0.006 | 0.007 | 0.008 | 0.193 | 29 / 19 |
| (a) at 2, C's rule | 48 | 0.70 | 0.71 | 0.62 | 0.96 | +0.153 [+0.04, +0.26] | 0.010 | 0.010 | 0.010 | 0.008 | 14 / 33 |

Per-seed distribution of the paired log10 differences, and the mean with the 1, 2 and 3 seeds most favorable to the first arm dropped (paired t-test p in parentheses):

| headline | min | q1 | median | q3 | max | sd | 3 most favorable seeds (seed: d) | drop 1 | drop 2 | drop 3 | 3 least favorable (seed: d) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| (a) at 16, refined: "1.9x lower, p < 0.001" | -2.19 | -0.58 | -0.20 | +0.08 | +0.65 | 0.55 | 46: -2.19, 23: -1.08, 36: -1.07 | -0.237 (0.001) | -0.219 (0.002) | -0.200 (0.005) | 9: +0.65, 45: +0.62, 34: +0.50 |
| (a) at 16, C's rule: "p = 0.001" | -2.05 | -0.57 | -0.29 | +0.20 | +0.71 | 0.57 | 12: -2.05, 32: -1.38, 36: -1.34 | -0.243 (0.002) | -0.218 (0.004) | -0.193 (0.007) | 22: +0.71, 19: +0.67, 2: +0.54 |
| (d) at 16, refined: "1.7x" | -1.42 | -0.64 | -0.13 | +0.14 | +0.71 | 0.54 | 12: -1.42, 18: -1.38, 35: -1.06 | -0.194 (0.014) | -0.168 (0.026) | -0.148 (0.045) | 28: +0.71, 43: +0.68, 40: +0.67 |
| (d) at 16, C's rule | -1.97 | -0.62 | -0.24 | +0.16 | +1.35 | 0.68 | 8: -1.97, 26: -1.96, 12: -1.26 | -0.205 (0.031) | -0.167 (0.058) | -0.143 (0.097) | 1: +1.35, 27: +1.05, 28: +0.90 |
| (a) at 24, refined: "1.5x, p = 0.015, 31 of 48" | -1.43 | -0.44 | -0.10 | +0.21 | +0.76 | 0.52 | 36: -1.43, 32: -1.42, 7: -1.25 | -0.161 (0.030) | -0.134 (0.055) | -0.109 (0.098) | 13: +0.76, 22: +0.66, 9: +0.55 |
| (a) at 24, C's rule: "1.6x, p = 0.007" | -1.18 | -0.53 | -0.18 | +0.18 | +0.63 | 0.48 | 32: -1.18, 46: -1.05, 36: -1.02 | -0.175 (0.013) | -0.157 (0.023) | -0.137 (0.041) | 9: +0.63, 22: +0.58, 28: +0.55 |
| (a) at 24 against C's EIFN runs, C's rule | -1.78 | -0.51 | -0.07 | +0.37 | +1.65 | 0.67 | 12: -1.78, 46: -1.24, 3: -1.22 | -0.088 (0.340) | -0.063 (0.487) | -0.037 (0.674) | 8: +1.65, 5: +1.13, 10: +0.73 |
| (d) at 24, refined | -1.58 | -0.45 | -0.03 | +0.26 | +0.83 | 0.52 | 8: -1.58, 47: -1.16, 38: -0.87 | -0.060 (0.395) | -0.035 (0.600) | -0.016 (0.806) | 23: +0.83, 28: +0.70, 19: +0.64 |
| (d) at 24, C's rule | -1.36 | -0.60 | -0.17 | +0.18 | +0.87 | 0.54 | 8: -1.36, 32: -1.11, 25: -1.03 | -0.173 (0.028) | -0.152 (0.048) | -0.132 (0.080) | 27: +0.87, 28: +0.77, 45: +0.70 |
| (a) at 2, refined (the Dec 16 headline "1.7 times, p = 0.006") | -1.98 | -0.46 | -0.23 | +0.09 | +1.19 | 0.58 | 29: -1.98, 46: -1.85, 30: -1.20 | -0.197 (0.013) | -0.161 (0.024) | -0.138 (0.044) | 47: +1.19, 23: +0.61, 5: +0.51 |
| (a) at 2, C's rule | -0.80 | -0.06 | +0.21 | +0.35 | +1.08 | 0.39 | 16: -0.80, 46: -0.74, 6: -0.47 | +0.174 (0.002) | +0.193 (<0.001) | +0.208 (<0.001) | 32: +1.08, 24: +0.84, 1: +0.72 |

**Which EIFN arm is the baseline.** The headlines compare pKGFN with EIFN `sample_around_best`. The third session's EIFN runs (C's runs, BoTorch's default starts) are a second EIFN arm on the same seeds, design and costs, scored by C's rule only. EIFN `sample_around_best` minus C's runs, and pKGFN (a) against each and against the two pooled (per seed, the mean of the two arms' log10 regrets):

| budget | EIFN sab - EIFN C's runs | pKGFN (a) - EIFN sab | pKGFN (a) - EIFN C's runs | pKGFN (a) - pooled EIFN | pKGFN (d) - pooled EIFN |
|---|---|---|---|---|---|
| 2 | +0.05 [-0.08, +0.19], p 0.432 | +0.15 [+0.04, +0.26], p 0.010 | +0.21 [+0.09, +0.32], p 0.001 | +0.18 [+0.09, +0.27], p <0.001 | +0.25 [+0.16, +0.34], p <0.001 |
| 4 | +0.09 [-0.08, +0.27], p 0.305 | +0.15 [+0.04, +0.25], p 0.010 | +0.24 [+0.12, +0.37], p <0.001 | +0.19 [+0.12, +0.27], p <0.001 | +0.22 [+0.13, +0.30], p <0.001 |
| 8 | +0.17 [+0.03, +0.31], p 0.026 | -0.06 [-0.21, +0.09], p 0.465 | +0.11 [-0.07, +0.29], p 0.248 | +0.03 [-0.13, +0.18], p 0.726 | +0.18 [+0.05, +0.30], p 0.008 |
| 12 | +0.16 [+0.01, +0.31], p 0.039 | -0.25 [-0.42, -0.09], p 0.004 | -0.09 [-0.25, +0.07], p 0.285 | -0.17 [-0.32, -0.03], p 0.024 | -0.05 [-0.20, +0.10], p 0.521 |
| 16 | +0.09 [-0.09, +0.26], p 0.358 | -0.28 [-0.44, -0.13], p 0.001 | -0.19 [-0.36, -0.04], p 0.022 | -0.24 [-0.37, -0.11], p <0.001 | -0.20 [-0.36, -0.05], p 0.016 |
| 20 | -0.10 [-0.29, +0.10], p 0.355 | -0.17 [-0.33, -0.01], p 0.049 | -0.27 [-0.43, -0.10], p 0.003 | -0.22 [-0.35, -0.09], p 0.002 | -0.13 [-0.26, +0.01], p 0.074 |
| 24 | +0.07 [-0.12, +0.27], p 0.479 | -0.20 [-0.33, -0.06], p 0.007 | -0.12 [-0.31, +0.06], p 0.206 | -0.16 [-0.29, -0.03], p 0.020 | -0.15 [-0.30, -0.01], p 0.046 (47) |

**"pKGFN leads EIFN at every budget".** Mean d at each integer budget from 1 to 24 (pKGFN (a), 48 h cap, minus the EIFN arm):

| comparison | score | budgets (of 24) with mean d < 0 | budgets with a 95% interval below 0 | budgets with a 95% interval above 0 | mean d at budgets 1 to 24 |
|---|---|---|---|---|---|
| pKGFN (a) - EIFN, sample_around_best | refined | 24 | 21 (2, 3, 4, 6, 7, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24) | 0 (none) | -0.14, -0.23, -0.18, -0.18, -0.14, -0.20, -0.23, -0.12, -0.20, -0.16, -0.21, -0.19, -0.23, -0.18, -0.25, -0.28, -0.29, -0.24, -0.32, -0.26, -0.22, -0.25, -0.19, -0.19 |
| pKGFN (a) - EIFN, sample_around_best | rule | 18 | 15 (9, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24) | 5 (1, 2, 3, 4, 5) | +0.19, +0.15, +0.24, +0.15, +0.22, +0.01, -0.01, -0.06, -0.15, -0.11, -0.16, -0.25, -0.28, -0.25, -0.21, -0.28, -0.30, -0.19, -0.26, -0.17, -0.20, -0.23, -0.19, -0.20 |
| pKGFN (a) - EIFN, C's runs | rule | 16 | 8 (14, 16, 17, 18, 19, 20, 22, 23) | 6 (1, 2, 3, 4, 5, 6) | +0.20, +0.21, +0.31, +0.24, +0.31, +0.17, -0.02, +0.11, +0.04, -0.00, -0.03, -0.09, -0.13, -0.17, -0.15, -0.19, -0.22, -0.25, -0.21, -0.27, -0.16, -0.26, -0.19, -0.12 |

A summary that does not pick a budget: each seed's mean of d over all 24 integer budgets (1 to 24), then a test over seeds. And Holm's adjustment of the seven published budgets' sign-flip p-values (2 to 24) for the main comparison.

| comparison | score | mean over budgets 1-24 of d [95%] | p flip | p t | seeds with a negative mean | Holm-adjusted p at 2, 4, 8, 12, 16, 20, 24 |
|---|---|---|---|---|---|---|
| pKGFN (a), 48 h cap - EIFN, sample_around_best | refined | -0.212 [-0.31, -0.11] (48 seeds) | <0.001 | <0.001 | 31 of 48 | 0.031, 0.088, 0.187, 0.021, 0.004, 0.033, 0.047 |
| pKGFN (a), 48 h cap - EIFN, sample_around_best | rule | -0.106 [-0.19, -0.02] (48 seeds) | 0.019 | 0.018 | 30 of 48 | 0.038, 0.038, 0.467, 0.025, 0.007, 0.098, 0.036 |
| pKGFN (a), 48 h cap - EIFN, C's runs | rule | -0.036 [-0.13, +0.06] (48 seeds) | 0.460 | 0.462 | 22 of 48 | 0.007, 0.004, 0.619, 0.619, 0.084, 0.016, 0.619 |
| pKGFN (d), 9 h cap - EIFN, sample_around_best | refined | -0.132 [-0.23, -0.03] (47 seeds) | 0.012 | 0.013 | 27 of 47 | 0.777, 0.514, 0.585, 0.320, 0.052, 0.711, 0.690 |
| pKGFN (d), 9 h cap - EIFN, sample_around_best | rule | -0.046 [-0.14, +0.04] (47 seeds) | 0.327 | 0.326 | 24 of 47 | 0.003, 0.034, 0.454, 0.454, 0.076, 0.454, 0.076 |

The same, over ranges of budgets (each seed's mean of d over the integer budgets in the range, then a test over seeds). Pooled EIFN: per seed and budget, the mean of the two EIFN arms' log10 regrets.

| comparison | score | budgets 1-6 | budgets 7-11 | budgets 12-24 | budgets 1-24 |
|---|---|---|---|---|---|
| pKGFN (a) - EIFN sab | refined | -0.18 [-0.29, -0.07], p 0.002 | -0.18 [-0.31, -0.06], p 0.005 | -0.24 [-0.37, -0.11], p <0.001 | -0.21 [-0.31, -0.11], p <0.001 |
| pKGFN (a) - EIFN sab | rule | +0.16 [+0.08, +0.24], p <0.001 | -0.10 [-0.22, +0.02], p 0.126 | -0.23 [-0.36, -0.11], p 0.001 | -0.11 [-0.19, -0.02], p 0.019 |
| pKGFN (a) - EIFN C's runs | rule | +0.24 [+0.15, +0.34], p <0.001 | +0.02 [-0.12, +0.16], p 0.776 | -0.19 [-0.32, -0.05], p 0.010 | -0.04 [-0.13, +0.06], p 0.463 |
| pKGFN (a) - pooled EIFN | rule | +0.20 [+0.13, +0.27], p <0.001 | -0.04 [-0.15, +0.08], p 0.523 | -0.21 [-0.32, -0.10], p <0.001 | -0.07 [-0.15, +0.00], p 0.073 |
| pKGFN (d) - EIFN sab | refined | -0.11 [-0.21, -0.00], p 0.052 | -0.12 [-0.27, +0.02], p 0.094 | -0.15 [-0.28, -0.03], p 0.019 (47) | -0.13 [-0.23, -0.03], p 0.012 (47) |
| pKGFN (d) - pooled EIFN | rule | +0.22 [+0.16, +0.29], p <0.001 | +0.10 [+0.00, +0.21], p 0.053 | -0.15 [-0.27, -0.04], p 0.013 (47) | -0.01 [-0.08, +0.07], p 0.845 (47) |
| EIFN sab - EIFN C's runs | rule | +0.08 [-0.03, +0.20], p 0.179 | +0.12 [+0.00, +0.24], p 0.059 | +0.05 [-0.10, +0.19], p 0.533 | +0.07 [-0.02, +0.17], p 0.162 |

EIFN's own refined recommendation has a higher regret than its C's-rule one up to 16 (section 11), so a comparison that gives each arm the rule that suits it better is pKGFN's refined regret against EIFN's C's-rule regret. This picks a rule per arm after seeing the results, so it is a bound, not a test:

| comparison | 2 | 4 | 8 | 12 | 16 | 20 | 24 | budgets 1-6 | budgets 12-24 |
|---|---|---|---|---|---|---|---|---|---|
| pKGFN (a) refined - EIFN sab by C's rule | -0.14 [-0.30, -0.00] | -0.12 [-0.27, +0.03] | -0.07 [-0.25, +0.09] | -0.18 [-0.32, -0.04] | -0.21 [-0.38, -0.05] | -0.17 [-0.36, +0.01] | -0.20 [-0.34, -0.05] | -0.10 [-0.19, -0.01], p 0.051 | -0.19 [-0.33, -0.07], p 0.006 |
| pKGFN (a) refined - EIFN C's runs by C's rule | -0.09 [-0.23, +0.04] | -0.03 [-0.19, +0.13] | +0.10 [-0.07, +0.27] | -0.02 [-0.17, +0.13] | -0.12 [-0.29, +0.05] | -0.27 [-0.46, -0.08] | -0.12 [-0.32, +0.07] | -0.02 [-0.13, +0.10], p 0.782 | -0.15 [-0.29, -0.01], p 0.048 |
| pKGFN (a) refined - pooled EIFN by C's rule | -0.12 [-0.25, +0.01] | -0.07 [-0.20, +0.05] | +0.02 [-0.14, +0.17] | -0.10 [-0.23, +0.03] | -0.16 [-0.31, -0.03] | -0.22 [-0.38, -0.07] | -0.16 [-0.30, -0.02] | -0.06 [-0.15, +0.03], p 0.217 | -0.17 [-0.29, -0.06], p 0.006 |

**The atomization-20 arm's budget axis.** The published comparison puts both arms on "full evaluations" of their own cost model (871 against 1051), so at the same budget the atomization-20 arm has spent 17% fewer cost units after its design. The same comparison at equal cost units after the design (B x 1051 for both):

| budget | atomization 20 minus the file's costs, own units (published reading) | at equal cost units |
|---|---|---|
| 2 | +0.02 [-0.08, +0.12] (48) | -0.01 [-0.04, -0.00] (48) |
| 4 | -0.03 [-0.13, +0.06] (45) | +0.02 [-0.03, +0.07] (45) |

## 6. "EIFN closes about a third of the lead at 16 by 24"

Per seed, change = d(24) - d(16); lead gone = 1 - mean d(24) / mean d(16). The published tables give an interval for the change only; the interval for the share is mine (bootstrap over seeds of the ratio).

| comparison | score | n | d 16 pub / mine | d 24 pub / mine | change pub | change mine [95%], p flip | lead gone pub / mine | share's 95% bootstrap interval | bootstrap samples with d(16) >= 0 |
|---|---|---|---|---|---|---|---|---|---|
| pKGFN (a), 48 h cap - EIFN, sample_around_best | refined | 48 | -0.278 / -0.278 | -0.188 / -0.188 | +0.090 [-0.03, +0.21], p 0.147 | +0.090 [-0.03, +0.21], p 0.147 | 32% / 32% | -15% to 76% | 1 of 20000 |
| pKGFN (a), 48 h cap - EIFN, sample_around_best | rule | 48 | -0.281 / -0.281 | -0.196 / -0.196 | +0.084 [-0.02, +0.20], p 0.137 | +0.084 [-0.02, +0.20], p 0.137 | 30% / 30% | -10% to 66% | 5 of 20000 |
| pKGFN (a), 48 h cap - EIFN, C's runs | rule | 48 | -0.195 / -0.195 | -0.123 / -0.123 | +0.071 [-0.09, +0.24], p 0.379 | +0.071 [-0.08, +0.23], p 0.377 | 37% / 37% | -74% to 167% | 125 of 20000 |
| pKGFN (d), 9 h cap - EIFN, sample_around_best | refined | 47 | -0.216 / -0.216 | -0.092 / -0.092 | +0.124 [+0.00, +0.25], p 0.067 | +0.124 [-0.00, +0.25], p 0.066 | 57% / 57% | -1% to 147% | 53 of 20000 |
| pKGFN (d), 9 h cap - EIFN, sample_around_best | rule | 47 | -0.276 / -0.276 | -0.198 / -0.198 | +0.078 [-0.04, +0.22], p 0.264 | +0.078 [-0.05, +0.21], p 0.264 | 28% / 28% | -33% to 72% | 17 of 20000 |
| pKGFN (d), 9 h cap - EIFN, C's runs | rule | 47 | -0.154 / -0.154 | -0.110 / -0.110 | +0.044 [-0.13, +0.23], p 0.631 | +0.044 [-0.13, +0.22], p 0.632 | 29% / 29% | -201% to 230% | 761 of 20000 |

## 7. Spend by group, CALPHAD stops, and the knowledge gradient per dollar

### pKGFN (a), 48 h cap (48 results files)

| group | share of spend pub / mine | evaluations per run pub / mine | records made pub / mine | not continued pub / mine | median KG per unit cost pub / mine | chosen pub / mine |
|---|---|---|---|---|---|---|
| calphad | 0.5% / 0.5% | 127.1 / 127.1 | 6100 / 6100 | 6044 / 6044 | 1.36e-07 / 1.36e-07 | 34% / 34% |
| powder | 1.6% / 1.6% | 1.4 / 1.4 | 65 / 65 | 13 / 13 | 6.54e-09 / 6.54e-09 | 0% / 0% |
| energy | 61.8% / 61.8% | 156.3 / 156.3 | 7504 / 7504 | 6398 / 6398 | 2.36e-07 / 2.36e-07 | 44% / 44% |
| scan | 13.9% / 13.9% | 35.3 / 35.3 | 1694 / 1694 | 1344 / 1344 | 7.37e-08 / 7.37e-08 | 11% / 11% |
| thermal | 2.2% / 2.2% | 11.4 / 11.4 | 545 / 545 | 38 / 38 | 3.11e-08 / 3.11e-08 | 4% / 4% |
| density | 8.3% / 8.3% | 10.6 / 10.6 | 507 / 507 | 39 / 39 | -7.93e-09 / -7.93e-09 | 4% / 4% |
| mech | 11.6% / 11.6% | 9.8 / 9.8 | 468 / 468 | 468 / 468 | -1.25e-09 / -1.25e-09 | 3% / 3% |

New compositions (screened by the run, then atomized): published 56 in 34 runs, at most 3 in a run, median after 16.7 full evaluations, furthest {'powder': 11, 'energy': 26, 'scan': 11, 'thermal': 2, 'density': 3, 'mech': 3}; mine 56 in 34 runs, at most 3, median after 16.7, furthest {'powder': 11, 'energy': 26, 'scan': 11, 'thermal': 2, 'density': 3, 'mech': 3}. Knowledge-gradient rows cover 9218 steps (published 9218): replayed steps are left out because they searched one group only. The run also atomized 8 more powders of compositions that were already in the 16-point design.

### pKGFN (d), 9 h cap (48 results files)

| group | share of spend pub / mine | evaluations per run pub / mine | records made pub / mine | not continued pub / mine | median KG per unit cost pub / mine | chosen pub / mine |
|---|---|---|---|---|---|---|
| calphad | 0.3% / 0.3% | 87.4 / 87.4 | 4197 / 4197 | 4158 / 4158 | 7.02e-08 / 7.02e-08 | 28% / 28% |
| powder | 1.1% / 1.1% | 0.9 / 0.9 | 45 / 45 | 8 / 8 | 1.09e-09 / 1.09e-09 | 0% / 0% |
| energy | 68.8% / 68.8% | 173.9 / 173.9 | 8348 / 8348 | 7405 / 7405 | 2.83e-07 / 2.83e-07 | 55% / 55% |
| scan | 12.1% / 12.1% | 30.6 / 30.6 | 1467 / 1467 | 1226 / 1226 | 3.41e-08 / 3.41e-08 | 10% / 10% |
| thermal | 1.7% / 1.7% | 8.7 / 8.7 | 419 / 419 | 23 / 23 | 4.06e-09 / 4.06e-09 | 3% / 3% |
| density | 6.5% / 6.5% | 8.2 / 8.2 | 396 / 396 | 17 / 17 | -6.55e-11 / -6.55e-11 | 3% / 3% |
| mech | 9.4% / 9.4% | 7.9 / 7.9 | 379 / 379 | 379 / 379 | 2.88e-09 / 2.88e-09 | 2% / 2% |

New compositions (screened by the run, then atomized): published 39 in 25 runs, at most 4 in a run, median after 18.0 full evaluations, furthest {'powder': 8, 'energy': 14, 'scan': 10, 'thermal': 0, 'density': 0, 'mech': 7}; mine 39 in 25 runs, at most 4, median after 18.0, furthest {'powder': 8, 'energy': 14, 'scan': 10, 'thermal': 0, 'density': 0, 'mech': 7}. Knowledge-gradient rows cover 15251 steps (published 15251): replayed steps are left out because they searched one group only. The run also atomized 5 more powders of compositions that were already in the 16-point design.

Every figure in these tables matches the published one.

PR 468's "99% of the compositions pKGFN screens stop at CALPHAD (6044 of 6100 for (a)). It atomized 56 ... and 3 of those reached a tensile test": mine 6044 of 6100 (99.1%), 56 atomized, 3 reached a tensile test.

## 8. "(d) is level with (a) through 16 at a quarter of the compute"

| arm | threads | median acquisition + NUTS seconds per run | median seconds per step | median steps |
|---|---|---|---|---|
| pKGFN (a), 48 h cap | 2 | 65645 | 186.2 | 348 |
| pKGFN (d), 9 h cap | 1 | 15211 | 48.8 | 320 |
| EIFN, sample_around_best | 1 | 3083 | 128.5 | 24 |
| EIFN, C's runs | 1 | 2375 | 99.0 | 24 |

(d) over (a): 0.23 of the wall-clock seconds per run, 0.26 per step. The (a) runs had 2 threads and the (d) runs 1, so in core-seconds (d) is about 0.12 of (a). pKGFN (a) took 21 times EIFN's wall-clock seconds per run (43 times in core-seconds).

"Level through 16": pKGFN (a), 48 h cap, minus pKGFN (d), 9 h cap (refined, then C's rule):

| score | 2 | 4 | 8 | 12 | 16 | 20 | 24 |
|---|---|---|---|---|---|---|---|
| refined | -0.26 [-0.42, -0.08], p 0.006 | -0.04 [-0.18, +0.10], p 0.538 | +0.04 [-0.14, +0.23], p 0.680 | -0.02 [-0.16, +0.13], p 0.818 | -0.06 [-0.23, +0.11], p 0.501 | -0.18 [-0.35, -0.02], p 0.042 | -0.10 [-0.27, +0.08], p 0.259 (47) |
| rule | -0.07 [-0.13, -0.01], p 0.035 | -0.02 [-0.08, +0.03], p 0.474 | -0.15 [-0.31, +0.00], p 0.066 | -0.12 [-0.27, +0.02], p 0.097 | -0.04 [-0.20, +0.13], p 0.661 | -0.09 [-0.26, +0.06], p 0.278 | -0.00 [-0.14, +0.14], p 0.989 (47) |

## 9. Provenance of each seed's numbers

**Results file against the same run's log** (group, knowledge gradient per unit cost to 3 figures, cost, both regrets to 4 decimals, as the log prints them):

| arm | runs with both | steps compared | steps that differ |
|---|---|---|---|
| pKGFN (a), 3 h 10 min | 16 | 1816 | 0 |
| pKGFN (d), 3 h 10 min | 41 | 10699 | 0 |
| pKGFN (a), atomization 20 | 23 | 2426 | 0 |
| pKGFN (a), 48 h cap | 48 | 16883 | 0 |
| pKGFN (d), 9 h cap | 48 | 15251 | 0 |

**Which attempt the published long (a) numbers use.** 25 seeds: the first array's results file (`pending_long_seed*.json.gz`). 23 seeds (1, 2, 4, 5, 11, 12, 14, 15, 16, 17, 21, 25, 28, 33, 35, 36, 37, 38, 39, 40, 42, 44, 45): the resumed run's results file (`resume/.../pending_long4_seed*.json.gz`). No long-arm value is read from a log. The 3 h 10 min arms read 32 of 48 (pKGFN (a), 3 h 10 min), 7 of 48 (pKGFN (d), 3 h 10 min), 25 of 48 (pKGFN (a), atomization 20) runs from logs (regrets to 4 decimals).

**Attempts at the same seed, step for step over their overlap** (the five logged fields):

| pair | seeds | steps compared | steps that differ | published count |
|---|---|---|---|---|
| pKGFN (a), 3 h 10 min log against pKGFN (a), 48 h cap log | 48 | 5533 | 0 | 5533 |
| pKGFN (d), 3 h 10 min log against pKGFN (d), 9 h cap log | 48 | 12573 | 0 | 12573 |
| died long (a) log against the rerun from the start (`_long2`, died Dec 18) log | 23 | 2215 | 0 | 2215 |
| died long (a) log against the first resume (`_long3`, died Dec 18) log | 23 | 2686 | 0 | 2686 |
| died long (a) log against the second resume (`_long4`, finished) log | 23 | 7665 | 0 | 7665 |

The resumed runs' own `replay` records: 7665 logged steps, 7665 repeated exactly as printed; the log each one replayed has the sha256 of the committed died log for 23 of 23 seeds.

**At full precision**, where a 3 h 10 min run and the long run of the same seed both wrote a results file (the chosen inputs, the observations, both regrets, the refined point and the knowledge gradient):

| pair | seeds with both files | of them resumed runs | steps | seeds with identical records | largest absolute difference in any compared number |
|---|---|---|---|---|---|
| pKGFN (a), 3 h 10 min against pKGFN (a), 48 h cap | 16 | 5 | 1816 | 16 | 0.0e+00 |
| pKGFN (d), 3 h 10 min against pKGFN (d), 9 h cap | 41 | 0 | 10699 | 41 | 0.0e+00 |

So no published number depends on which attempt was picked: every attempt at a seed repeats the others exactly over the steps they share, including the (a) runs made with `--chunk 8` against `--chunk 2` and the replayed steps of the resumed runs. What the data cannot show is that a resumed run's steps *after* its log ended equal those the died run would have made: the only direct check is `followup/replay_test` (seed 0, a log cut to 5 steps, 3 further steps).

That test: 8 steps, 5 replayed, and all 8 equal the uninterrupted seed-0 run's log (0 differ).

**Resumed against uninterrupted seeds.** Mean d (pKGFN (a), 48 h cap, minus EIFN `sample_around_best`) on the 23 resumed seeds and on the 25 others, with Welch's t-test between the two groups:

| score | budget | resumed seeds | uninterrupted seeds | Welch p |
|---|---|---|---|---|
| refined | 8 | -0.192 | -0.048 | 0.424 |
| refined | 16 | -0.170 | -0.377 | 0.189 |
| refined | 24 | -0.228 | -0.151 | 0.613 |
| rule | 8 | -0.050 | -0.062 | 0.938 |
| rule | 16 | -0.320 | -0.244 | 0.648 |
| rule | 24 | -0.222 | -0.173 | 0.725 |

**Regrets read from logs.** A log prints regrets to 4 decimals, so a logged value has a relative error of up to 0.00005 / value (5% at 1e-3, 50% at 1e-4), and a regret under 5e-5 prints as 0.0000:

| arm | runs read from logs | logged refined regrets equal to 0.0000 (seed, step, full evaluations) | any of them the value at a published budget |
|---|---|---|---|
| pKGFN (a), 3 h 10 min | 32 | 32, 85, 3.2 | no |
| pKGFN (d), 3 h 10 min | 7 | 34, 93, 6.4 | no |
| pKGFN (a), atomization 20 | 25 | 46, 90, 7.5; 46, 91, 7.5; 46, 115, 9.4 | no |

Effect of that rounding on a paired mean, measured on the long (a) arm (which has full precision) by rounding its regrets to 4 decimals: refined at 2: -0.0011; refined at 4: +0.0010; refined at 8: -0.0011; refined at 16: +0.0025; refined at 24: +0.0005; rule at 2: +0.0005; rule at 4: +0.0006; rule at 8: +0.0000; rule at 16: -0.0009; rule at 24: -0.0006. No regret in any arm is negative or non-finite; the smallest full-precision regret at a published budget is 3.5e-05.

## 10. Do the arms start from the same data and pay the same costs?

| arm | results files | f* equals `optimum.json` | step-0 fit time equals the init file's | step-0 cost is 16 full evaluations | step-0 C's-rule regret equals EIFN's | step-0 refined regret and point equal EIFN's | step-0 best complete point equals EIFN's best evaluated | design records identical to long (a)'s |
|---|---|---|---|---|---|---|---|---|
| pKGFN (a), 3 h 10 min | 16 | 16 | 16 | 16 | 16 | 16 | 16 | 16 |
| pKGFN (d), 3 h 10 min | 41 | 41 | 41 | 41 | 19 | 0 | 41 | 41 |
| pKGFN (a), atomization 20 | 23 | 23 | 23 | 23 | 23 | 23 | 23 | 23 |
| pKGFN (a), 48 h cap | 48 | 48 | 48 | 48 | 48 | 48 | 48 | 48 |
| pKGFN (d), 9 h cap | 48 | 48 | 48 | 48 | 22 | 0 | 48 | 48 |
| EIFN, sample_around_best | 48 | 48 | 48 | 48 | 48 | 48 | 48 | n/a |
| EIFN, C's runs | 48 | 48 | 48 | 48 | 48 | n/a | 48 | n/a |

Costs: every one of 47075 pKGFN steps adds exactly its group's cost (0 exceptions); group costs [1.0, 300.0, 100.0, 100.0, 50.0, 200.0, 300.0] sum to 1051 ([1.0, 120.0, 100.0, 100.0, 50.0, 200.0, 300.0] = 871 at atomization 20); both EIFN arms add 1051 per evaluation for 24 evaluations (0 exceptions). The budget is 16 + 24 full evaluations (42040) in every arm.

Why the budget-0 column differs between arms although the data are the same: (a) and EIFN share the initial NUTS fit, so their step-0 recommendations are identical (23.8e-3 refined, 24.8e-3 by C's rule; the two scores are two rules applied to one model). Option (d) builds a different model (one GP per node from the median of the same draws) from the same fit, and its step-0 recommendation is worse: 33.3e-3 refined and 33.2e-3 by C's rule over 48 seeds (its grid recommendation is EIFN's in 22 of 48 seeds). The 3 h 10 min (d) arm shows 32.0e-3 over 41 seeds only because the 7 runs read from logs have no step 0.

## 11. How each arm's refined recommendation is computed (read from the code, with what the data show)

`orc/lpbf.py` (`run_eifn_noisy.record`) starts EIFN's L-BFGS-B refinement from the 3 best of the 1024 Sobol points and the evaluated points, afresh after every evaluation (24 times a run, 50 iterations each). `pkgfn_lpbf.py` (`run_pkgfn_lpbf.record`) adds the previous step's refined point to the starts, so pKGFN's refinement is warm-started and repeated after every partial evaluation (a median of 347 times a run). The two arms' step-0 values are identical, so the rule is the same only at step 0. This script cannot say how much that moves the refined comparison; these are the symptoms in the recorded data:

| arm | budget | geometric mean, refined | geometric mean, C's rule | refined / C's rule | seeds where refined is better / worse / equal |
|---|---|---|---|---|---|
| EIFN, sample_around_best | 0 | 23.82e-3 | 24.83e-3 | 0.96 | 22 / 26 / 0 |
| EIFN, sample_around_best | 2 | 13.23e-3 | 10.78e-3 | 1.23 | 24 / 24 / 0 |
| EIFN, sample_around_best | 4 | 12.27e-3 | 10.79e-3 | 1.14 | 25 / 23 / 0 |
| EIFN, sample_around_best | 8 | 9.87e-3 | 8.81e-3 | 1.12 | 23 / 25 / 0 |
| EIFN, sample_around_best | 16 | 8.88e-3 | 7.52e-3 | 1.18 | 23 / 25 / 0 |
| EIFN, sample_around_best | 24 | 5.42e-3 | 5.52e-3 | 0.98 | 25 / 23 / 0 |
| pKGFN (a), 48 h cap | 0 | 23.82e-3 | 24.83e-3 | 0.96 | 22 / 26 / 0 |
| pKGFN (a), 48 h cap | 2 | 7.73e-3 | 15.34e-3 | 0.50 | 37 / 11 / 0 |
| pKGFN (a), 48 h cap | 4 | 8.17e-3 | 15.16e-3 | 0.54 | 34 / 14 / 0 |
| pKGFN (a), 48 h cap | 8 | 7.53e-3 | 7.75e-3 | 0.97 | 22 / 26 / 0 |
| pKGFN (a), 48 h cap | 16 | 4.69e-3 | 3.94e-3 | 1.19 | 20 / 28 / 0 |
| pKGFN (a), 48 h cap | 24 | 3.52e-3 | 3.51e-3 | 1.00 | 23 / 25 / 0 |
| pKGFN (d), 9 h cap | 0 | 33.35e-3 | 33.23e-3 | 1.00 | 17 / 31 / 0 |
| pKGFN (d), 9 h cap | 2 | 13.91e-3 | 17.92e-3 | 0.78 | 24 / 24 / 0 |
| pKGFN (d), 9 h cap | 4 | 9.06e-3 | 15.90e-3 | 0.57 | 31 / 17 / 0 |
| pKGFN (d), 9 h cap | 8 | 6.86e-3 | 10.96e-3 | 0.63 | 28 / 20 / 0 |
| pKGFN (d), 9 h cap | 16 | 5.36e-3 | 4.30e-3 | 1.25 | 21 / 27 / 0 |
| pKGFN (d), 9 h cap | 24 | 4.55e-3 | 3.66e-3 | 1.24 | 18 / 29 / 0 |

Largest coordinate change of the refined point from one recorded state to the next: EIFN median 0.260 (one full evaluation apart), pKGFN (a) median 0.0049 (one partial evaluation apart); share of transitions that move some coordinate by more than 0.25 of its range: EIFN 51%, pKGFN (a) 20.5%.

**C's rule has a floor for pKGFN.** C's rule picks among the fixed 1024 Sobol points and the completely evaluated points. The best of the 1024 points has a noiseless regret of 0.0106 (the next best 0.0155), so a run that has completed no new lineage cannot score below that unless a design point does. EIFN completes one point per evaluation. Seeds whose C's-rule regret is below the grid's floor, and new complete lineages per pKGFN (a) run:

| budget | pKGFN (a), 48 h cap | EIFN, sample_around_best | EIFN, C's runs | new complete lineages per pKGFN (a) run, median (max) |
|---|---|---|---|---|
| 2 | 0 of 48 | 23 of 48 | 25 of 48 | 0 (0) |
| 4 | 0 of 48 | 27 of 48 | 26 of 48 | 0 (1) |
| 8 | 20 of 48 | 29 of 48 | 36 of 48 | 1 (4) |
| 12 | 37 of 48 | 29 of 48 | 37 of 48 | 3 (7) |
| 16 | 37 of 48 | 27 of 48 | 35 of 48 | 6 (11) |
| 24 | 42 of 48 | 35 of 48 | 35 of 48 | 10 (22) |

So at budgets 2 and 4 C's rule cannot show pKGFN below the floor in any seed, whatever its model has learned, which is why the published tables call that rule a handicap. The early C's-rule comparison (EIFN ahead) measures the candidate set as much as the methods; the refined rule, or pKGFN's refined regret against EIFN's C's-rule regret (section 5), is the reading that does not have this floor.

Whether a warm restart alone changes the refined point on an unchanged model is checked on the shared step-0 model by the audit's `check_refine_chain.py`, not here.

## 12. The knowledge-gradient fidelity probe (`followup/probe_summary.json`)

Only logs exist for the probe runs (they died at the Dec 18 quota), so regrets are to 4 decimals. Base: the long (a) run of the same seed. First difference: the first step whose logged group, cost or regrets differ from the base's.

| probe | seed | steps pub / mine | first differing step pub / mine | groups equal to published | CALPHAD steps, probe / base over the same cost (pub base) | median acq s pub / mine | probe acq / base acq over the same steps |
|---|---|---|---|---|---|---|---|
| f32 | 0 | 46 / 46 | 1 / 1 | yes | 27 / 13 (13) | 130.9 / 130.9 | 2.31 |
| f32 | 3 | 46 / 46 | 2 / 2 | yes | 21 / 26 (26) | 129.8 / 129.8 | 2.62 |
| f32 | 6 | 36 / 36 | 3 / 3 | yes | 20 / 14 (14) | 153.4 / 153.4 | 4.89 |
| f32 | 7 | 38 / 38 | 8 / 8 | yes | 20 / 11 (11) | 180.2 / 180.2 | 4.56 |
| f32 | 8 | 38 / 38 | 2 / 2 | yes | 19 / 9 (9) | 167.2 / 167.2 | 5.15 |
| f32 | 9 | 47 / 47 | 2 / 2 | yes | 9 / 10 (10) | 122.2 / 122.2 | 3.68 |
| f32 | 13 | 49 / 49 | 1 / 1 | yes | 19 / 10 (10) | 118.3 / 118.3 | 2.63 |
| f32 | 18 | 47 / 47 | 1 / 1 | yes | 24 / 17 (17) | 119.5 / 119.5 | 4.09 |
| i1025 | 0 | 46 / 46 | 1 / 1 | yes | 20 / 19 (19) | 132.8 / 132.8 | 2.33 |
| i1025 | 3 | 51 / 51 | 2 / 2 | yes | 22 / 26 (26) | 110.6 / 110.6 | 2.31 |
| i1025 | 6 | 46 / 46 | 1 / 1 | yes | 19 / 31 (31) | 123.9 / 123.9 | 3.50 |
| i1025 | 7 | 40 / 40 | 3 / 3 | yes | 15 / 16 (16) | 153.6 / 153.6 | 4.34 |
| i1025 | 8 | 40 / 40 | 2 / 2 | yes | 15 / 11 (11) | 155.5 / 155.5 | 4.91 |
| i1025 | 9 | 40 / 40 | 1 / 1 | yes | 7 / 10 (10) | 150.8 / 150.8 | 4.73 |
| i1025 | 13 | 39 / 39 | 2 / 2 | yes | 12 / 10 (10) | 158.1 / 158.1 | 3.69 |
| i1025 | 18 | 54 / 54 | 1 / 1 | yes | 24 / 20 (20) | 108.5 / 108.5 | 3.31 |
| f32_i1025 | 0 | 19 / 19 | 1 / 1 | yes | 9 / 11 (11) | 345.5 / 345.5 | 8.04 |
| f32_i1025 | 3 | 18 / 18 | 2 / 2 | yes | 7 / 7 (7) | 350.7 / 350.7 | 8.74 |
| f32_i1025 | 6 | 14 / 14 | 3 / 3 | yes | 7 / 11 (11) | 532.8 / 532.8 | 16.60 |
| f32_i1025 | 7 | 14 / 14 | 2 / 2 | yes | 4 / 5 (5) | 544.5 / 544.5 | 16.82 |

Steps, first differing step, group counts and median acquisition seconds match the published summary for every probe run. Acquisition time against the base run (ratio of sums over the steps both made, median over seeds): f32 3.9x (published 3.6x), i1025 3.6x (published 3.5x), f32_i1025 12.7x (published 10.6x).

"...but not its regret or the groups it chose": the probe's log10 regret minus the base's at the last state with cost at or under each budget, mean over the seeds that reached it [95% t interval] (published mean), and CALPHAD steps per seed, probe minus base over the same cost:

| probe | score | d at 0.5 | d at 1.0 | d at 1.5 | d at 2.0 | CALPHAD steps, probe - base: mean per seed [95% t interval], totals |
|---|---|---|---|---|---|---|
| f32 | refined | -0.28 [-0.77, +0.21] (n 8; pub -0.28, n 8) | +0.08 [-0.55, +0.71] (n 8; pub +0.08, n 8) | +0.29 [-0.13, +0.71] (n 8; pub +0.29, n 8) | -0.14 [-0.75, +0.47] (n 4; pub -0.14, n 4) | +6.1 [+0.9, +11.3], 159 against 110 |
| f32 | rule | -0.18 [-0.38, +0.02] (n 8; pub -0.18, n 8) | +0.03 [-0.11, +0.16] (n 8; pub +0.03, n 8) | +0.01 [-0.26, +0.28] (n 8; pub +0.01, n 8) | +0.14 [-0.16, +0.45] (n 4; pub +0.14, n 4) |  |
| i1025 | refined | -0.13 [-0.81, +0.55] (n 8; pub -0.13, n 8) | -0.19 [-0.59, +0.22] (n 8; pub -0.19, n 8) | +0.01 [-0.45, +0.47] (n 8; pub +0.01, n 8) | -0.01 [-0.25, +0.23] (n 8; pub -0.01, n 8) | -1.1 [-5.6, +3.3], 134 against 143 |
| i1025 | rule | -0.02 [-0.21, +0.18] (n 8; pub -0.02, n 8) | +0.09 [-0.10, +0.29] (n 8; pub +0.09, n 8) | -0.00 [-0.17, +0.17] (n 8; pub -0.00, n 8) | +0.09 [-0.12, +0.30] (n 8; pub +0.09, n 8) |  |
| f32_i1025 | refined | -0.04 [-0.68, +0.60] (n 4; pub -0.04, n 4) | +0.55 (n 1) | n/a | n/a | -1.8 [-4.5, +1.0], 27 against 34 |
| f32_i1025 | rule | +0.02 [-0.39, +0.44] (n 4; pub +0.02, n 4) | +0.36 (n 1) | n/a | n/a |  |

The probe's regret differences agree with the published ones to within 0.02 (the published ones read the base from the same logs or files). With 4 to 8 seeds and under 2 to 3 full evaluations of budget, the intervals are about +-0.3 to +-0.6 in log10 (a factor of 2 to 4 either way), so the probe shows that the choices change, and cannot show that the regret does not.

