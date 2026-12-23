# Issue 464: pKGFN against EIFN on the LPBF network at equal cost

Written by `orc/pkgfn_analyze.py`. Budgets are in full evaluations after the 16-point initial design (1051 each; 871 for the atomization-20 arm). Regret is the geometric mean over seeds; d is the mean paired log10 regret difference [95% interval], negative favoring the first arm. A number in parentheses is how many runs reached that budget before the time cap, when not all did.

Runs that ended before writing their results are read from their logs (regrets to four decimals): pKGFN (a) 32 of 48 (32 killed for memory); pKGFN (d) 7 of 48 (7 killed for memory); pKGFN (a), atomization 20, 3 h 10 min 25 of 48 (25 killed for memory). Each such run stops at its last logged step, like a run the time cap stopped. The logs do not give step 0, the recommendation from the initial fit: option (a)'s is EIFN's (the same fit, rule and refinement; identical on every run with a results file: pKGFN (a) 16 of 16; pKGFN (a), atomization 20, 3 h 10 min 23 of 23; pKGFN (a), 48 h cap 48 of 48), so those runs take EIFN's, and the (d) runs read from logs have no value at budget 0.

Of the long (a) runs that died at ORC's home file quota, 23 are their reruns' results: 23 resumed from the died logs and 0 run again from the start (`summary.json`'s `reruns_match_died_logs` checks them against the died logs, step for step).

## Regret of the refined recommendation (L-BFGS-B), recorded by this session's runs

| arm | 0 | 2 | 4 | 8 | 12 | 16 | 20 | 24 | seeds |
|---|---|---|---|---|---|---|---|---|---|
| pKGFN (a) | 2.38e-02 | 7.72e-03 | 9.03e-03 (45) | 7.81e-03 (4) | n/a | n/a | n/a | n/a | 48 |
| pKGFN (d) | 3.20e-02 (41) | 1.39e-02 | 9.05e-03 | 6.85e-03 | 5.77e-03 | 5.24e-03 (45) | 5.20e-03 (23) | 3.27e-03 (5) | 48 |
| pKGFN (a), atomization 20, 3 h 10 min | 2.38e-02 | 8.12e-03 | 8.24e-03 (47) | 7.89e-03 (20) | n/a | n/a | n/a | n/a | 48 |
| pKGFN (a), 48 h cap | 2.38e-02 | 7.73e-03 | 8.17e-03 | 7.53e-03 | 5.54e-03 | 4.69e-03 | 3.63e-03 | 3.52e-03 | 48 |
| pKGFN (d), 9 h cap | 3.33e-02 | 1.39e-02 | 9.06e-03 | 6.86e-03 | 5.77e-03 | 5.36e-03 | 5.54e-03 | 4.55e-03 (47) | 48 |
| EIFN, sample_around_best | 2.38e-02 | 1.32e-02 | 1.23e-02 | 9.87e-03 | 8.62e-03 | 8.88e-03 | 6.56e-03 | 5.42e-03 | 48 |

## Regret of the recommendation by C's rule (1024 Sobol points and the completely evaluated points)

| arm | 0 | 2 | 4 | 8 | 12 | 16 | 20 | 24 | seeds |
|---|---|---|---|---|---|---|---|---|---|
| pKGFN (a) | 2.48e-02 | 1.54e-02 | 1.53e-02 (45) | 9.44e-03 (4) | n/a | n/a | n/a | n/a | 48 |
| pKGFN (d) | 3.32e-02 (41) | 1.79e-02 | 1.59e-02 | 1.10e-02 | 6.21e-03 | 3.95e-03 (45) | 3.12e-03 (23) | 1.80e-03 (5) | 48 |
| pKGFN (a), atomization 20, 3 h 10 min | 2.48e-02 | 1.58e-02 | 1.62e-02 (47) | 8.71e-03 (20) | n/a | n/a | n/a | n/a | 48 |
| pKGFN (a), 48 h cap | 2.48e-02 | 1.53e-02 | 1.52e-02 | 7.75e-03 | 4.68e-03 | 3.94e-03 | 3.65e-03 | 3.51e-03 | 48 |
| pKGFN (d), 9 h cap | 3.32e-02 | 1.79e-02 | 1.59e-02 | 1.10e-02 | 6.21e-03 | 4.30e-03 | 4.51e-03 | 3.66e-03 (47) | 48 |
| EIFN, sample_around_best | 2.48e-02 | 1.08e-02 | 1.08e-02 | 8.81e-03 | 8.39e-03 | 7.52e-03 | 5.41e-03 | 5.52e-03 | 48 |
| EIFN, C's runs (default starts) | 2.48e-02 | 9.51e-03 | 8.69e-03 | 6.01e-03 | 5.76e-03 | 6.17e-03 | 6.76e-03 | 4.66e-03 | 48 |

## Seeds per arm at each budget

Runs with a regret at each budget (full evaluations after the design); one number where both scores have the same count, else refined / C's rule.

| arm | 0 | 2 | 4 | 8 | 12 | 16 | 20 | 24 |
|---|---|---|---|---|---|---|---|---|
| pKGFN (a) | 48 | 48 | 45 | 4 | 0 | 0 | 0 | 0 |
| pKGFN (d) | 41 | 48 | 48 | 48 | 48 | 45 | 23 | 5 |
| pKGFN (a), atomization 20, 3 h 10 min | 48 | 48 | 47 | 20 | 0 | 0 | 0 | 0 |
| pKGFN (a), 48 h cap | 48 | 48 | 48 | 48 | 48 | 48 | 48 | 48 |
| pKGFN (d), 9 h cap | 48 | 48 | 48 | 48 | 48 | 48 | 48 | 47 |
| EIFN, sample_around_best | 48 | 48 | 48 | 48 | 48 | 48 | 48 | 48 |
| EIFN, C's runs (default starts) | 48 | 48 | 48 | 48 | 48 | 48 | 48 | 48 |

## Paired comparisons

p (two-sided sign flip) and the seeds each arm did better on are at the largest budget every seed of both arms reached (B).

| first - second | metric | d at 2 | d at 4 | d at 8 | d at 12 | d at 16 | d at 20 | d at 24 | B | p at B | first better / second better at B |
|---|---|---|---|---|---|---|---|---|---|---|---|
| pKGFN (a) - EIFN, sample_around_best | refined | -0.23 [-0.41, -0.08] | -0.14 [-0.33, +0.03] (45 seeds) | -0.03 [-0.31, +0.24] (4 seeds) | n/a | n/a | n/a | n/a | 2 | 0.006 | 29 / 19 |
| pKGFN (a) - EIFN, sample_around_best | recommended | +0.15 [+0.04, +0.26] | +0.13 [+0.02, +0.24] (45 seeds) | +0.34 [-0.07, +0.61] (4 seeds) | n/a | n/a | n/a | n/a | 2 | 0.010 | 14 / 33 |
| pKGFN (a) - EIFN, C's runs (default starts) | recommended | +0.21 [+0.09, +0.32] | +0.26 [+0.13, +0.38] (45 seeds) | +0.43 [-0.27, +1.05] (4 seeds) | n/a | n/a | n/a | n/a | 2 | 0.001 | 12 / 35 |
| EIFN, sample_around_best - EIFN, C's runs (default starts) | recommended | +0.05 [-0.07, +0.18] | +0.09 [-0.08, +0.28] | +0.17 [+0.03, +0.31] | +0.16 [+0.01, +0.31] | +0.09 [-0.10, +0.26] | -0.10 [-0.29, +0.11] | +0.07 [-0.12, +0.29] | 24 | 0.48 | 23 / 25 |
| pKGFN (a) - pKGFN (d) | refined | -0.26 [-0.42, -0.08] | -0.02 [-0.16, +0.13] (45 seeds) | +0.23 [-0.09, +0.47] (4 seeds) | n/a | n/a | n/a | n/a | 2 | 0.006 | 35 / 13 |
| pKGFN (d) - EIFN, sample_around_best | refined | +0.02 [-0.13, +0.17] | -0.13 [-0.28, +0.02] | -0.16 [-0.37, +0.04] | -0.17 [-0.37, -0.01] | -0.24 [-0.39, -0.09] (45 seeds) | -0.12 [-0.34, +0.09] (23 seeds) | -0.07 [-0.54, +0.39] (5 seeds) | 12 | 0.05 | 28 / 20 |
| pKGFN (d) - EIFN, sample_around_best | recommended | +0.22 [+0.10, +0.33] | +0.17 [+0.06, +0.28] | +0.09 [-0.05, +0.23] | -0.13 [-0.31, +0.05] | -0.27 [-0.48, -0.08] (45 seeds) | -0.24 [-0.46, -0.01] (23 seeds) | -0.34 [-0.75, +0.09] (5 seeds) | 12 | 0.15 | 28 / 20 |
| pKGFN (d) - EIFN, C's runs (default starts) | recommended | +0.28 [+0.17, +0.38] | +0.26 [+0.13, +0.39] | +0.26 [+0.11, +0.41] | +0.03 [-0.13, +0.19] | -0.20 [-0.38, -0.02] (45 seeds) | -0.30 [-0.52, -0.05] (23 seeds) | -0.58 [-0.84, -0.32] (5 seeds) | 12 | 0.69 | 25 / 23 |
| pKGFN (a), atomization 20, 3 h 10 min - EIFN, sample_around_best | refined | -0.21 [-0.39, -0.04] | -0.16 [-0.31, -0.01] (47 seeds) | -0.08 [-0.23, +0.09] (20 seeds) | n/a | n/a | n/a | n/a | 2 | 0.02 | 25 / 23 |
| pKGFN (a), atomization 20, 3 h 10 min - pKGFN (a) | refined | +0.02 [-0.09, +0.12] | -0.03 [-0.12, +0.06] (45 seeds) | +0.02 [-0.10, +0.13] (4 seeds) | n/a | n/a | n/a | n/a | 2 | 0.68 | 18 / 30 |
| pKGFN (a), 48 h cap - EIFN, sample_around_best | refined | -0.23 [-0.41, -0.08] | -0.18 [-0.35, -0.02] | -0.12 [-0.29, +0.05] | -0.19 [-0.32, -0.07] | -0.28 [-0.43, -0.13] | -0.26 [-0.45, -0.08] | -0.19 [-0.34, -0.05] | 24 | 0.02 | 31 / 17 |
| pKGFN (a), 48 h cap - EIFN, sample_around_best | recommended | +0.15 [+0.04, +0.26] | +0.15 [+0.04, +0.25] | -0.06 [-0.21, +0.09] | -0.25 [-0.42, -0.08] | -0.28 [-0.44, -0.12] | -0.17 [-0.33, -0.01] | -0.20 [-0.34, -0.06] | 24 | 0.007 | 32 / 16 |
| pKGFN (a), 48 h cap - EIFN, C's runs (default starts) | recommended | +0.21 [+0.09, +0.32] | +0.24 [+0.12, +0.37] | +0.11 [-0.07, +0.29] | -0.09 [-0.26, +0.06] | -0.19 [-0.36, -0.04] | -0.27 [-0.42, -0.09] | -0.12 [-0.30, +0.06] | 24 | 0.21 | 26 / 22 |
| pKGFN (d), 9 h cap - EIFN, sample_around_best | refined | +0.02 [-0.13, +0.17] | -0.13 [-0.28, +0.02] | -0.16 [-0.37, +0.04] | -0.17 [-0.37, -0.01] | -0.22 [-0.37, -0.07] | -0.07 [-0.23, +0.07] | -0.09 [-0.24, +0.06] (47 seeds) | 20 | 0.35 | 25 / 23 |
| pKGFN (d), 9 h cap - EIFN, sample_around_best | recommended | +0.22 [+0.10, +0.33] | +0.17 [+0.06, +0.28] | +0.09 [-0.05, +0.23] | -0.13 [-0.31, +0.05] | -0.24 [-0.44, -0.06] | -0.08 [-0.25, +0.09] | -0.20 [-0.35, -0.04] (47 seeds) | 20 | 0.37 | 26 / 22 |
| pKGFN (d), 9 h cap - EIFN, C's runs (default starts) | recommended | +0.28 [+0.17, +0.38] | +0.26 [+0.13, +0.39] | +0.26 [+0.11, +0.41] | +0.03 [-0.13, +0.19] | -0.16 [-0.33, +0.01] | -0.18 [-0.33, -0.00] | -0.11 [-0.30, +0.09] (47 seeds) | 20 | 0.05 | 28 / 20 |
| pKGFN (a), 48 h cap - pKGFN (d), 9 h cap | refined | -0.26 [-0.42, -0.08] | -0.04 [-0.19, +0.10] | +0.04 [-0.14, +0.23] | -0.02 [-0.16, +0.14] | -0.06 [-0.23, +0.10] | -0.18 [-0.37, -0.01] | -0.10 [-0.28, +0.08] (47 seeds) | 20 | 0.04 | 29 / 19 |

## The lead from 16 to 24 full evaluations, on the same seeds

d at 16, 20 and 24 on the seeds whose runs reached 24; the per-seed change in d from 16 to 24 [95% interval] and its p (positive: the second arm gains on the first); the share of the lead at 16 that is gone at 24; and the ratio of geometric-mean regrets (second over first, 10^-d) at 16 and 24.

| first - second | metric | seeds | d at 16 | d at 20 | d at 24 | change 16 to 24, p | lead gone | regret ratio at 16, 24 |
|---|---|---|---|---|---|---|---|---|
| pKGFN (a), 48 h cap - EIFN, sample_around_best | refined | 48 | -0.28 [-0.43, -0.13], p < 0.001 | -0.26 [-0.45, -0.08], p 0.008 | -0.19 [-0.34, -0.05], p 0.02 | +0.09 [-0.03, +0.21], p 0.15 | 32% | 1.90, 1.54 |
| pKGFN (a), 48 h cap - EIFN, sample_around_best | recommended | 48 | -0.28 [-0.44, -0.12], p 0.001 | -0.17 [-0.33, -0.01], p 0.05 | -0.20 [-0.34, -0.06], p 0.007 | +0.08 [-0.02, +0.20], p 0.14 | 30% | 1.91, 1.57 |
| pKGFN (a), 48 h cap - EIFN, C's runs (default starts) | recommended | 48 | -0.19 [-0.36, -0.04], p 0.02 | -0.27 [-0.42, -0.09], p 0.003 | -0.12 [-0.30, +0.06], p 0.21 | +0.07 [-0.09, +0.24], p 0.38 | 37% | 1.57, 1.33 |
| pKGFN (d), 9 h cap - EIFN, sample_around_best | refined | 47 | -0.22 [-0.38, -0.05], p 0.010 | -0.07 [-0.23, +0.08], p 0.37 | -0.09 [-0.24, +0.06], p 0.23 | +0.12 [+0.00, +0.25], p 0.07 | 57% | 1.64, 1.24 |
| pKGFN (d), 9 h cap - EIFN, sample_around_best | recommended | 47 | -0.28 [-0.46, -0.10], p 0.005 | -0.11 [-0.27, +0.06], p 0.20 | -0.20 [-0.35, -0.04], p 0.02 | +0.08 [-0.04, +0.22], p 0.26 | 28% | 1.89, 1.58 |
| pKGFN (d), 9 h cap - EIFN, C's runs (default starts) | recommended | 47 | -0.15 [-0.33, +0.01], p 0.09 | -0.19 [-0.36, -0.02], p 0.03 | -0.11 [-0.30, +0.09], p 0.29 | +0.04 [-0.13, +0.23], p 0.63 | 29% | 1.43, 1.29 |

## Where pKGFN spends its budget

Share of each run's spend (mean over runs), evaluations per run (mean, median), runs that used the group, and of the records the runs made there, the share that no later step continued (for CALPHAD: compositions screened and never atomized).

### pKGFN (a) (48 runs; median 117 steps, 0 new complete lineages; 48 stopped by the time cap or killed, 32 read from logs)

| group | share of spend | evaluations, mean (median) | runs using it | records made | not continued |
|---|---|---|---|---|---|
| calphad | 0.8% | 49.7 (51) | 48 | 2385 | 2385 (100%) |
| powder | 0.1% | 0.0 (0) | 1 | 1 | 1 (100%) of 1 in the 16 runs where it is known |
| energy | 76.7% | 51.8 (54) | 48 | 2487 | 738 (87%) of 847 in the 17 runs where it is known |
| scan | 12.7% | 8.8 (9) | 47 | 422 | 166 (87%) of 191 in the 21 runs where it is known |
| thermal | 1.8% | 2.4 (2) | 40 | 115 | 15 (30%) of 50 in the 22 runs where it is known |
| density | 5.1% | 1.8 (2) | 38 | 87 | 37 (67%) of 55 in the 34 runs where it is known |
| mech | 2.9% | 0.8 (0) | 23 | 36 | 36 (100%) |

### pKGFN (d) (48 runs; median 258 steps, 7 new complete lineages; 43 stopped by the time cap or killed, 7 read from logs)

| group | share of spend | evaluations, mean (median) | runs using it | records made | not continued |
|---|---|---|---|---|---|
| calphad | 0.3% | 70.9 (72) | 48 | 3402 | 2998 (99%) of 3016 in the 43 runs where it is known |
| powder | 0.8% | 0.6 (0) | 19 | 29 | 2 (9%) of 23 in the 41 runs where it is known |
| energy | 70.6% | 145.3 (148) | 48 | 6973 | 5241 (89%) of 5868 in the 41 runs where it is known |
| scan | 11.4% | 24.0 (24) | 48 | 1151 | 863 (83%) of 1045 in the 44 runs where it is known |
| thermal | 1.7% | 7.6 (8) | 40 | 363 | 19 (6%) of 338 in the 44 runs where it is known |
| density | 6.4% | 7.1 (7) | 40 | 342 | 29 (9%) of 319 in the 44 runs where it is known |
| mech | 8.7% | 6.5 (7) | 40 | 313 | 313 (100%) |

### pKGFN (a), atomization 20, 3 h 10 min (48 runs; median 114 steps, 0 new complete lineages; 48 stopped by the time cap or killed, 25 read from logs)

| group | share of spend | evaluations, mean (median) | runs using it | records made | not continued |
|---|---|---|---|---|---|
| calphad | 0.8% | 47.6 (48) | 48 | 2284 | 1748 (100%) of 1754 in the 37 runs where it is known |
| powder | 1.0% | 0.5 (0) | 20 | 26 | 2 (18%) of 11 in the 23 runs where it is known |
| energy | 77.4% | 50.7 (53) | 48 | 2435 | 1032 (90%) of 1146 in the 23 runs where it is known |
| scan | 12.2% | 8.2 (8) | 48 | 395 | 179 (90%) of 198 in the 27 runs where it is known |
| thermal | 1.7% | 2.3 (2) | 37 | 111 | 20 (50%) of 40 in the 27 runs where it is known |
| density | 4.4% | 1.6 (1) | 34 | 77 | 26 (84%) of 31 in the 33 runs where it is known |
| mech | 2.6% | 0.7 (0) | 20 | 34 | 34 (100%) |

### pKGFN (a), 48 h cap (48 runs; median 348 steps, 10 new complete lineages; 0 stopped by the time cap or killed)

| group | share of spend | evaluations, mean (median) | runs using it | records made | not continued |
|---|---|---|---|---|---|
| calphad | 0.5% | 127.1 (122) | 48 | 6100 | 6044 (99%) |
| powder | 1.6% | 1.4 (1) | 37 | 65 | 13 (20%) |
| energy | 61.8% | 156.3 (156) | 48 | 7504 | 6398 (85%) |
| scan | 13.9% | 35.3 (36) | 48 | 1694 | 1344 (79%) |
| thermal | 2.2% | 11.4 (12) | 48 | 545 | 38 (7%) |
| density | 8.3% | 10.6 (11) | 48 | 507 | 39 (8%) |
| mech | 11.6% | 9.8 (10) | 48 | 468 | 468 (100%) |

### pKGFN (d), 9 h cap (48 runs; median 320 steps, 8 new complete lineages; 1 stopped by the time cap or killed)

| group | share of spend | evaluations, mean (median) | runs using it | records made | not continued |
|---|---|---|---|---|---|
| calphad | 0.3% | 87.4 (91) | 48 | 4197 | 4158 (99%) |
| powder | 1.1% | 0.9 (1) | 28 | 45 | 8 (18%) |
| energy | 68.8% | 173.9 (171) | 48 | 8348 | 7405 (89%) |
| scan | 12.1% | 30.6 (30) | 48 | 1467 | 1226 (84%) |
| thermal | 1.7% | 8.7 (9) | 43 | 419 | 23 (5%) |
| density | 6.5% | 8.2 (8) | 43 | 396 | 17 (4%) |
| mech | 9.4% | 7.9 (8) | 43 | 379 | 379 (100%) |

## Where the budget goes in each third of the run

For the full-budget arms: per group, the share of each third's spend (mean over runs) and, in parentheses, evaluations per run in it (mean); then the third's atomizations (in how many runs) and tensile tests. A step counts in the third its cumulative cost ends in, and a run's last step, which can end past 24, in the last.

### pKGFN (a), 48 h cap (48 runs)

| third | calphad | powder | energy | scan | thermal | density | mech | atomizations (runs) | tensile tests |
|---|---|---|---|---|---|---|---|---|---|
| 0-8 | 0.7% (59.6) | 0.2% (0.1) | 74.1% (61.9) | 12.8% (10.7) | 1.9% (3.2) | 6.2% (2.6) | 4.0% (1.1) | 3 (3) | 53 |
| 8-16 | 0.4% (33.9) | 1.9% (0.5) | 57.2% (48.1) | 14.3% (12.0) | 2.2% (3.8) | 8.8% (3.7) | 15.1% (4.2) | 26 (18) | 203 |
| 16-24 | 0.4% (33.6) | 2.6% (0.8) | 54.3% (46.4) | 14.7% (12.6) | 2.5% (4.4) | 10.0% (4.3) | 15.5% (4.4) | 36 (25) | 212 |

New compositions atomized (screened by the run, then atomized): 56 in 34 of 48 runs (at most 3 in a run), the first after 4.1 full evaluations, the median after 16.7; by third 3, 22, 31. The furthest each one's lineage reached: powder 11, energy 26, scan 11, thermal 2, density 3, mech 3.

### pKGFN (d), 9 h cap (48 runs)

| third | calphad | powder | energy | scan | thermal | density | mech | atomizations (runs) | tensile tests |
|---|---|---|---|---|---|---|---|---|---|
| 0-8 | 0.4% (29.8) | 0.5% (0.1) | 80.0% (66.7) | 9.2% (7.7) | 1.5% (2.5) | 4.5% (1.9) | 3.8% (1.1) | 7 (7) | 51 |
| 8-16 | 0.3% (28.6) | 0.7% (0.2) | 65.5% (55.1) | 12.8% (10.8) | 2.0% (3.3) | 7.6% (3.2) | 11.1% (3.1) | 9 (7) | 149 |
| 16-24 | 0.3% (29.0) | 2.1% (0.6) | 61.2% (52.1) | 14.2% (12.1) | 1.7% (2.9) | 7.4% (3.2) | 13.1% (3.7) | 29 (20) | 179 |

New compositions atomized (screened by the run, then atomized): 39 in 25 of 48 runs (at most 4 in a run), the first after 3.9 full evaluations, the median after 18.0; by third 6, 7, 26. The furthest each one's lineage reached: powder 8, energy 14, scan 10, thermal 0, density 0, mech 7.

## The knowledge gradient by group

Over every step of every run: the share of steps at which the group had candidates, the share of those at which its best candidate's knowledge gradient was positive, the medians of that knowledge gradient and of it per unit cost, and the share of steps that chose the group.

### pKGFN (a) (16 runs with results files, 1816 steps; 70% of the chosen candidates local)

| group | with candidates | KG > 0 | median KG | median KG per unit cost | chosen |
|---|---|---|---|---|---|
| calphad | 100% | 100% | 8.79e-07 | 8.79e-07 | 41% |
| powder | 100% | 86% | 3.95e-06 | 1.32e-08 | 0% |
| energy | 100% | 100% | 1.04e-04 | 1.04e-06 | 45% |
| scan | 100% | 99% | 2.81e-05 | 2.81e-07 | 8% |
| thermal | 100% | 99% | 5.16e-06 | 1.03e-07 | 2% |
| density | 29% | 38% | -2.51e-05 | -1.25e-07 | 2% |
| mech | 30% | 52% | 2.26e-06 | 7.54e-09 | 1% |

### pKGFN (d) (41 runs with results files, 10699 steps; 72% of the chosen candidates local)

| group | with candidates | KG > 0 | median KG | median KG per unit cost | chosen |
|---|---|---|---|---|---|
| calphad | 100% | 99% | 8.45e-08 | 8.45e-08 | 27% |
| powder | 100% | 77% | 3.55e-07 | 1.18e-09 | 0% |
| energy | 100% | 98% | 3.59e-05 | 3.59e-07 | 55% |
| scan | 100% | 97% | 3.97e-06 | 3.97e-08 | 9% |
| thermal | 100% | 91% | 3.62e-07 | 7.24e-09 | 3% |
| density | 33% | 49% | -2.20e-08 | -1.10e-10 | 3% |
| mech | 41% | 55% | 8.70e-07 | 2.90e-09 | 3% |

### pKGFN (a), atomization 20, 3 h 10 min (23 runs with results files, 2426 steps; 74% of the chosen candidates local)

| group | with candidates | KG > 0 | median KG | median KG per unit cost | chosen |
|---|---|---|---|---|---|
| calphad | 100% | 100% | 1.21e-06 | 1.21e-06 | 43% |
| powder | 100% | 88% | 6.09e-06 | 5.07e-08 | 0% |
| energy | 100% | 100% | 1.42e-04 | 1.42e-06 | 47% |
| scan | 100% | 98% | 3.03e-05 | 3.03e-07 | 6% |
| thermal | 100% | 99% | 7.10e-06 | 1.42e-07 | 2% |
| density | 19% | 24% | -8.76e-05 | -4.38e-07 | 1% |
| mech | 14% | 38% | -1.54e-05 | -5.14e-08 | 0% |

### pKGFN (a), 48 h cap (48 runs with results files, 9218 steps; 68% of the chosen candidates local)

| group | with candidates | KG > 0 | median KG | median KG per unit cost | chosen |
|---|---|---|---|---|---|
| calphad | 100% | 100% | 1.36e-07 | 1.36e-07 | 34% |
| powder | 100% | 87% | 1.96e-06 | 6.54e-09 | 0% |
| energy | 100% | 99% | 2.36e-05 | 2.36e-07 | 44% |
| scan | 100% | 99% | 7.37e-06 | 7.37e-08 | 11% |
| thermal | 100% | 97% | 1.55e-06 | 3.11e-08 | 4% |
| density | 34% | 44% | -1.59e-06 | -7.93e-09 | 4% |
| mech | 49% | 49% | -3.74e-07 | -1.25e-09 | 3% |

### pKGFN (d), 9 h cap (48 runs with results files, 15251 steps; 72% of the chosen candidates local)

| group | with candidates | KG > 0 | median KG | median KG per unit cost | chosen |
|---|---|---|---|---|---|
| calphad | 100% | 99% | 7.02e-08 | 7.02e-08 | 28% |
| powder | 100% | 76% | 3.28e-07 | 1.09e-09 | 0% |
| energy | 100% | 98% | 2.83e-05 | 2.83e-07 | 55% |
| scan | 100% | 98% | 3.41e-06 | 3.41e-08 | 10% |
| thermal | 100% | 85% | 2.03e-07 | 4.06e-09 | 3% |
| density | 27% | 49% | -1.31e-08 | -6.55e-11 | 3% |
| mech | 35% | 54% | 8.64e-07 | 2.88e-09 | 2% |

## pKGFN (a), 48 h cap against the 3 h 10 min runs

Over the steps both made, 48 of 48 seeds chose the same group and recorded the same cost and regrets (as the logs give them, to four decimals) at every step.

## pKGFN (d), 9 h cap against the 3 h 10 min runs

Over the steps both made, 48 of 48 seeds chose the same group and recorded the same cost and regrets (as the logs give them, to four decimals) at every step.

## Compute

| arm | runs | median steps | median s per step (acquisition + NUTS) | median acquisition s | median NUTS s | peak memory of the killed runs, GiB |
|---|---|---|---|---|---|---|
| pKGFN (a) | 48 | 117 | 69.1 | 6005 | 2080 | 10.0–10.1 (32 runs) |
| pKGFN (d) | 48 | 258 | 38.5 | 3465 | 6316 | 6.0–6.1 (7 runs) |
| pKGFN (a), atomization 20, 3 h 10 min | 48 | 114 | 77.5 | 6986 | 1979 | 10.1–10.1 (25 runs) |
| pKGFN (a), 48 h cap | 48 | 348 | 186.2 | 56730 | 8411 |  |
| pKGFN (d), 9 h cap | 48 | 320 | 48.8 | 5388 | 9862 |  |
| EIFN, sample_around_best | 48 | 24 | 128.5 | 1155 | 1878 |  |
| EIFN, C's runs (default starts) | 48 | 24 | 99.0 | 538 | 1844 |  |

