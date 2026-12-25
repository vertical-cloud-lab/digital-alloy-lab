Independent recheck of AUDIT.md findings 10 and 11 (issue 343, items C and E), recomputed from the raw per-seed result files; written by `audit/recheck_343.py`.

## Method

- Only the per-seed JSON files are read. Nothing is imported from `orc/analyze.py`, `orc/followup_analyze.py` or `audit/recompute_343.py`; those were opened only to learn which file pattern is which arm.
- Intervals: 95% percentile bootstrap of the mean, 10,000 resamples, `default_rng(20261225)`. Their Monte Carlo SD is the standard deviation of each end over 20 more bootstraps with other seeds.
- p: two-sided sign-flip test on |mean|, 100,000 random sign vectors, `default_rng(20261225)`, add-one estimate; its Monte Carlo SE is sqrt(p(1 - p) / N).
- "Published resamples" is the published rule written again here (2,000 resamples from `default_rng(343)`), to check the printed digits of published intervals without Monte Carlo error.
- Where an interval end is too close to 0 for that to place it, 400,000 resamples are used as well, and the text says so.
- Verdicts: "reproduced" = my value rounds to the quoted digits; "within Monte Carlo error" = it does not, but is within half a printed unit plus 3 SD of the difference between my estimate and the quoted one (whose SD is scaled from mine by its number of resamples or sign vectors); otherwise "NOT reproduced".

Every EIFN arm read has all its seeds at the full budget (cost 2240 on Manu, 42,040 on the LPBF network), none truncated, and no file pattern came up empty.

## Verdicts

### Finding 10: survives, with a correction to one sentence and one addition

- Every quoted number is reproduced (rows that differ in a last digit: 6; the published 4.9x is 4.95x unrounded, and the rest are bootstrap Monte Carlo error). The three p-values quoted without a test name are t-test p-values; the sign-flip p-values agree with them to 0.001.
- The headline score is an oracle score (3456 of 3456 step records follow the stored noiseless values), the arms start from the same data (48 of 48 seeds on every data-only field), and the floor plays no part (0 LPBF values under 1e-6).
- Correction: "half of it is the starting model, not the search" is arithmetic on two means (-0.127 at step 0, -0.125 gained), not something the runs show. The step-0 gap is not held (it is +0.005 at step 7); across seeds it does not predict the final gap (r = -0.08); the final gap is -0.366 on the 22 seeds that started with the same recommendation and -0.155 on the 26 that did not (slope of final on starting gap -0.19 [-0.89, +0.48], where "carried" needs 1); and the split in section 10.6 puts 79% of the final gap in what was evaluated, leaving -0.052 for the recommendation rule. What stands is the weaker statement: the gain during the run is not distinguishable from 0 (-0.125 [-0.35, +0.09], sign-flip p 0.28). Since nothing shows the starting gap being carried, that difference is not a cleaner measure of the search than the final gap (-0.252, p 0.018) or its average over the run (below); it is a noisier one.
- Addition: the recommendation's factors are an end point of a noisy curve. (d) over (a) runs from 1.17x to 1.79x over steps 20-24 and its interval excludes 0 at 8 of 24 steps; averaged over steps 17-24 it is 1.41x (-0.148 [-0.31, +0.01]), over steps 1-24 1.42x (-0.152 [-0.25, -0.06], p 0.003). So "the headline factors move to 1.8x and 3.8x" replaces one end point with a noisier one: MAP over (a) runs from 2.93x to 3.96x over the same five steps, while the oracle score's factors stay within 1.49x-1.63x and 4.74x-5.05x.
- `MCMC_DIMENSION.md:619-621` already names the score and prints the recommendation's d next to it; the fix is needed at `:53-55` and `:62`, and for the word "noiseless".

### Finding 11: survives, with a narrower wording

- Every quoted number is reproduced (rows that differ in a last digit: 1, within bootstrap Monte Carlo error), including 22 of 66 comparisons with a regret under the floor and none of them on the LPBF network.
- "The only one whose interval moves across 0" holds under the published resamples and under this script's (1 and 1 comparison). It is not robust at q = 4, whose upper end sits on 0: floored and unfloored it is -0.002 and -0.005 here, +0.011 and +0.010 with the published resamples, and +0.0008 and -0.0008 with 400,000 resamples, where it changes sides the other way (without the floor q = 4 would exclude 0). The audit's own evidence file marks q = 4 as a second crossing; AUDIT.md's sentence should name the resamples or say "by more than the bootstrap's Monte Carlo error". AUDIT.md also prints the unfloored upper end at q = 2 as +0.03 where its evidence file prints +0.04; +0.03 is what this script gets.
- Narrower wording 1: "decided by the floor" is true of the mean (sign-flip p 0.024 with the floor, 0.092 without). The Wilcoxon signed-rank test gives 0.032 and 0.047, under 0.05 both ways, so "not distinguishable from level without the floor" depends on the test.
- Narrower wording 2: the floor's effect is mostly one run. Seed 15 of the local-starts arm accounts for 79% of the shift in the mean; with it left out the result is the same with and without the floor (-0.360, p 0.006, and -0.351, p 0.011). The floored result in turn leans on seed 45, where the local-starts run stayed at regret 0.17: without it, -0.223 [-0.44, -0.01], p 0.050.
- With a floor of 1e-7 the result is already gone by the mean (-0.285 [-0.59, +0.00], p 0.066); Holm over q = 2, 4, 8 gives 0.073 with the floor and 0.186 without.

## Finding 10 (item C, LPBF network, q = 1): quoted against recomputed

Files: `orc/results_followup/c_lpbf/eifn/q1/pending_seed*.json` (a), `pending_point_seed*.json` (d), `pending_map_seed*.json` (MAP); 48 seeds each, 25 history records (step 0 = the 16-point design, step 24 = the budget). d = log10 regret (a) - log10 regret (other arm), paired by seed; a factor is the ratio of geometric means, 10^|mean d|. No floor is applied: no LPBF regret is under 1e-6 (section 10.7).

| quantity | quoted | recomputed here | Monte Carlo SD (mine) | verdict |
|---|---|---|---|---|
| factor (d) over (a) at step 24, best evaluated point, noiseless (oracle) | 1.58x | 1.5841 | none (exact) | reproduced |
| factor MAP over (a) at step 24, best evaluated point, noiseless (oracle) | 4.95x | 4.9528 | none (exact) | reproduced |
| factor (d) over (a) at step 24, the model's recommendation | 1.79x | 1.7855 | none (exact) | reproduced |
| factor MAP over (a) at step 24, the model's recommendation | 3.81x | 3.8105 | none (exact) | reproduced |
| factor (d) over (a) at step 24, point with the best measured objective | 1.60x | 1.5965 | none (exact) | reproduced |
| factor MAP over (a) at step 24, point with the best measured objective | 1.92x | 1.9187 | none (exact) | reproduced |
| published headline '1.6 times' ((d) over (a), oracle score) | 1.6x | 1.5841 | none (exact) | reproduced |
| published headline '4.9 times' (MAP over (a), oracle score) | 4.9x | 4.9528 | none (exact) | NOT reproduced; a rounding matter only: 4.9 is 10^0.69 from the rounded d, or 4.95 cut short; to one decimal the factor is 5.0 |
| (a) - (d), recommendation, step 24: mean d | -0.25 | -0.2518 | none (exact) | reproduced |
| ... its interval, lower end (published) | -0.46 | -0.4562 | 0.0025 | reproduced; the published resamples give -0.4599, which matches the printed digits |
| ... its interval, upper end (published) | -0.06 | -0.0548 | 0.0024 | within Monte Carlo error; the published resamples give -0.0552, which matches the printed digits |
| ... sign-flip p | 0.018 | 0.0179 | 0.0004 | reproduced |
| ... seeds where (a) is better, of 48 | 29 | 29 | none (exact) | reproduced; 19 where (d) is better, 0 ties; sign test p = 0.193 |
| ... p without the three seeds most favorable to (a) | 0.093 | t test 0.0932 | none (exact) | reproduced; the quoted p is a t-test p; the sign-flip p is 0.0922 (SE 0.0009); mean d there -0.164; seeds dropped: 8, 40, 36 |
| (a) - (d), recommendation, step 0: mean d | -0.13 | -0.1265 | none (exact) | reproduced |
| ... its p | 0.004 | t test 0.0042 | none (exact) | reproduced; the quoted p is a t-test p; the sign-flip p is 0.0037 (SE 0.0002) |
| gain during the run (step 24 minus step 0): mean | -0.13 | -0.1252 | none (exact) | reproduced |
| ... its interval, lower end | -0.35 | -0.3545 | 0.0028 | reproduced |
| ... its interval, upper end | +0.10 | +0.0888 | 0.0024 | within Monte Carlo error; the mean of 20 more bootstraps is +0.0954: the end sits on the rounding edge between +0.09 and +0.10 |
| ... its p | 0.28 | t test 0.2793 | none (exact) | reproduced; the quoted p is a t-test p; the sign-flip p is 0.2790 (SE 0.0014) |
| oracle score at step 0: seeds where (a) and (d) are equal, of 48 | 48 | 48 | none (exact) | reproduced |
| (a) - (d), oracle score, step 24 (published): mean d | -0.20 | -0.1998 | none (exact) | reproduced |
| ... its interval, lower end | -0.32 | -0.3182 | 0.0015 | reproduced; the published resamples give -0.3160, which matches the printed digits |
| ... its interval, upper end | -0.09 | -0.0866 | 0.0016 | reproduced; the published resamples give -0.0879, which matches the printed digits |
| ... sign-flip p (published) | 0.002 | 0.0018 | 0.0001 | reproduced |
| (a) - MAP, oracle score, step 24 (published): mean d | -0.69 | -0.6949 | none (exact) | reproduced |
| ... its interval, lower end | -0.82 | -0.8216 | 0.0019 | reproduced; the published resamples give -0.8228, which matches the printed digits |
| ... its interval, upper end | -0.56 | -0.5685 | 0.0015 | within Monte Carlo error; the published resamples give -0.5606, which matches the printed digits |
| (a) - MAP, recommendation, step 24 (published): mean d | -0.58 | -0.5810 | none (exact) | reproduced |
| ... its interval, lower end | -0.79 | -0.7754 | 0.0019 | within Monte Carlo error; the published resamples give -0.7888, which matches the printed digits |
| ... its interval, upper end | -0.39 | -0.3964 | 0.0025 | within Monte Carlo error; the published resamples give -0.3938, which matches the printed digits |
| geometric-mean oracle regret at step 24, (a) (x 1e-3) | 2.0 | 1.978 | none (exact) | reproduced |
| geometric-mean oracle regret at step 24, (d) (x 1e-3) | 3.1 | 3.134 | none (exact) | reproduced |
| geometric-mean oracle regret at step 24, MAP (x 1e-3) | 9.8 | 9.798 | none (exact) | reproduced |

Rows that differ from the quoted number in a printed digit: 6. They are:

| quantity | quoted | recomputed here | Monte Carlo SD (mine) | verdict |
|---|---|---|---|---|
| published headline '4.9 times' (MAP over (a), oracle score) | 4.9x | 4.9528 | none (exact) | NOT reproduced; a rounding matter only: 4.9 is 10^0.69 from the rounded d, or 4.95 cut short; to one decimal the factor is 5.0 |
| ... its interval, upper end (published) | -0.06 | -0.0548 | 0.0024 | within Monte Carlo error; the published resamples give -0.0552, which matches the printed digits |
| ... its interval, upper end | +0.10 | +0.0888 | 0.0024 | within Monte Carlo error; the mean of 20 more bootstraps is +0.0954: the end sits on the rounding edge between +0.09 and +0.10 |
| ... its interval, upper end | -0.56 | -0.5685 | 0.0015 | within Monte Carlo error; the published resamples give -0.5606, which matches the printed digits |
| ... its interval, lower end | -0.79 | -0.7754 | 0.0019 | within Monte Carlo error; the published resamples give -0.7888, which matches the printed digits |
| ... its interval, upper end | -0.39 | -0.3964 | 0.0025 | within Monte Carlo error; the published resamples give -0.3938, which matches the printed digits |

Not recomputed here: the random-search anchor (28e-3), which needs the problem code, not the result files.

## Finding 10: attempts to break it

### 10.1 Is `regret_best_observed` an oracle score?

From the files: in 3456 of 3456 step records of the three arms, `regret_best_observed` equals the smaller of the previous record's value and f* minus the new point's `y_final_true` (the noiseless objective the run stored for the point). So the score follows the noiseless values and never the measured ones. The point an experimenter would pick from the measurements (`regret_best_noisy`) ends worse than it on 44 of 48 seeds for (a), 43 of 48 seeds for (d), 34 of 48 seeds for MAP.

From reading `orc/lpbf.py` (lines 145-151, not executed here): `y_true = true_final(prob, X)` is `prob.objective_true(X)`, the objective of `evaluate_true(X)` with no noise term, and `regret_best_observed = f_star - y_true.max()`. `regret_recommended` is the noiseless regret of the plug-in posterior-mean maximizer over 1024 Sobol points and the evaluated points, and `regret_best_noisy` is the noiseless regret of the evaluated point whose noisy objective is largest. The finding's description of the three scores is right.

One thing the finding leaves out: `MCMC_DIMENSION.md:619-621` does name the score ("for the best evaluated point") and gives the recommendation's d (-0.25 and -0.58) in the same sentence. What is missing there is that "best" is judged by the noiseless value, and the recommendation's factors. The summary lines (`:53-55`, `:62`) give the factors with no score.

### 10.2 Are the arms on the same 16 evaluations at step 0?

Step-0 fields that depend on the data only, identical between arms (exact float equality), of 48 seeds:

| field | (a) and (d) | (a) and MAP |
|---|---|---|
| `regret_best_observed` | 48 | 48 |
| `regret_best_noisy` | 48 | 48 |
| `best_noisy_observation` | 48 | 48 |
| `feasible_evaluated` | 48 | 48 |
| `cost` | 48 | 48 |

The step-0 `fit_seconds` is identical for (a) and (d) on 48 of 48 seeds (one cached NUTS fit serves both) and for (a) and MAP on 0. The step-0 recommendation's regret is identical for (a) and (d) on 22 seeds, for (a) and MAP on 7, for (d) and MAP on 7. So the step-0 gap is between models of the same data, as the finding says.

### 10.3 Other summaries of the step-0 gap, the final gap and the gain ((a) - (d), recommendation)

| quantity | mean | 95% interval (mine) | sign-flip p (SE) | t p | median | 10% / 20% trimmed mean | Wilcoxon p (zeros dropped / Pratt) | (a) better / (d) better / ties | sign test p |
|---|---|---|---|---|---|---|---|---|---|
| step 0 | -0.127 | [-0.209, -0.047] | 0.0037 (0.0002) | 0.0042 | +0.000 | -0.106 / -0.075 | 0.0046 / 0.0310 | 17 / 9 / 22 | 0.169 |
| step 24 | -0.252 | [-0.456, -0.055] | 0.0179 (0.0004) | 0.0185 | -0.155 | -0.250 / -0.225 | 0.0370 / 0.0370 | 29 / 19 / 0 | 0.193 |
| gain, step 24 minus step 0 | -0.125 | [-0.355, +0.089] | 0.2790 (0.0014) | 0.2793 | -0.065 | -0.112 / -0.081 | 0.3839 / 0.3839 | 27 / 21 / 0 | 0.471 |

The step-0 mean rests on few seeds: the three most favorable (seeds 34, 37, 24: -0.87, -0.80, -0.68) carry 39% of the sum; without them the step-0 mean is -0.083 (sign-flip p 0.027). The step-0 gap is there by the mean and the signed-rank test; its median is 0 and the sign test does not see it. The gain is not distinguishable from 0 by any summary.

### 10.4 The gap step by step: is the step-0 gap stable?

(a) - (d) at every step. `rec` is the recommendation, `oracle` the best evaluated point by its noiseless value. Intervals are this script's bootstrap.

| step | rec: mean d [95% interval] | rec: median | rec: (a) / (d) better (ties) | rec: factor (d) over (a) | oracle: mean d [95% interval] | oracle: factor | (a) - MAP, rec: mean d |
|---|---|---|---|---|---|---|---|
| 0 | -0.127 [-0.21, -0.05] | +0.000 | 17 / 9 (22) | 1.34x | +0.000 [+0.00, +0.00] | 1.00x | -0.133 |
| 1 | -0.075 [-0.19, +0.03] | -0.017 | 25 / 21 (2) | 1.19x | -0.027 [-0.13, +0.06] | 1.06x | -0.405 |
| 2 | -0.128 [-0.27, +0.01] | -0.022 | 26 / 21 (1) | 1.34x | -0.079 [-0.20, +0.03] | 1.20x | -0.447 |
| 3 | -0.153 [-0.32, +0.01] | -0.093 | 26 / 22 (0) | 1.42x | -0.136 [-0.27, -0.01] | 1.37x | -0.502 |
| 4 | -0.120 [-0.29, +0.04] | -0.085 | 27 / 21 (0) | 1.32x | -0.124 [-0.26, +0.00] | 1.33x | -0.443 |
| 5 | -0.108 [-0.28, +0.05] | -0.062 | 25 / 23 (0) | 1.28x | -0.092 [-0.22, +0.03] | 1.24x | -0.558 |
| 6 | -0.066 [-0.25, +0.12] | -0.062 | 26 / 22 (0) | 1.16x | -0.142 [-0.29, -0.00] | 1.39x | -0.483 |
| 7 | +0.005 [-0.17, +0.17] | +0.029 | 21 / 27 (0) | 0.99x | -0.133 [-0.28, +0.01] | 1.36x | -0.495 |
| 8 | -0.254 [-0.43, -0.09] | -0.305 | 30 / 18 (0) | 1.80x | -0.209 [-0.35, -0.07] | 1.62x | -0.666 |
| 9 | -0.248 [-0.40, -0.09] | -0.268 | 31 / 17 (0) | 1.77x | -0.213 [-0.35, -0.07] | 1.63x | -0.671 |
| 10 | -0.276 [-0.41, -0.14] | -0.306 | 34 / 14 (0) | 1.89x | -0.203 [-0.34, -0.06] | 1.60x | -0.607 |
| 11 | -0.239 [-0.38, -0.10] | -0.193 | 33 / 15 (0) | 1.74x | -0.200 [-0.33, -0.07] | 1.58x | -0.678 |
| 12 | -0.239 [-0.38, -0.09] | -0.224 | 33 / 15 (0) | 1.73x | -0.215 [-0.34, -0.09] | 1.64x | -0.692 |
| 13 | -0.219 [-0.36, -0.08] | -0.190 | 33 / 15 (0) | 1.65x | -0.232 [-0.35, -0.12] | 1.70x | -0.624 |
| 14 | -0.072 [-0.22, +0.07] | -0.098 | 27 / 21 (0) | 1.18x | -0.218 [-0.32, -0.11] | 1.65x | -0.608 |
| 15 | -0.130 [-0.30, +0.04] | -0.155 | 29 / 19 (0) | 1.35x | -0.166 [-0.26, -0.07] | 1.47x | -0.639 |
| 16 | -0.147 [-0.32, +0.03] | -0.098 | 27 / 21 (0) | 1.40x | -0.169 [-0.27, -0.07] | 1.47x | -0.603 |
| 17 | -0.105 [-0.30, +0.09] | -0.087 | 26 / 22 (0) | 1.27x | -0.148 [-0.25, -0.05] | 1.41x | -0.568 |
| 18 | -0.077 [-0.26, +0.10] | -0.068 | 26 / 22 (0) | 1.19x | -0.157 [-0.26, -0.05] | 1.44x | -0.515 |
| 19 | -0.114 [-0.32, +0.09] | -0.068 | 26 / 22 (0) | 1.30x | -0.170 [-0.28, -0.06] | 1.48x | -0.530 |
| 20 | -0.067 [-0.25, +0.11] | -0.073 | 25 / 23 (0) | 1.17x | -0.174 [-0.29, -0.06] | 1.49x | -0.477 |
| 21 | -0.249 [-0.45, -0.06] | -0.143 | 27 / 21 (0) | 1.78x | -0.192 [-0.32, -0.07] | 1.56x | -0.598 |
| 22 | -0.140 [-0.31, +0.03] | -0.018 | 24 / 24 (0) | 1.38x | -0.198 [-0.32, -0.08] | 1.58x | -0.466 |
| 23 | -0.181 [-0.38, +0.02] | -0.204 | 29 / 19 (0) | 1.52x | -0.211 [-0.34, -0.09] | 1.63x | -0.516 |
| 24 | -0.252 [-0.46, -0.05] | -0.155 | 29 / 19 (0) | 1.79x | -0.200 [-0.32, -0.09] | 1.58x | -0.581 |

- The step-0 gap (-0.127) is not held: it is -0.075 at step 1 and +0.005 at step 7 (the smallest in size), then -0.254 at step 8.
- Of steps 1-24, the recommendation's interval excludes 0 at 8: steps 8, 9, 10, 11, 12, 13, 21, 24. The oracle score's excludes 0 at every step from 8 on.
- Over the last five steps (20-24) the recommendation's factor (d) over (a) runs from 1.17x to 1.79x and MAP over (a) from 2.93x to 3.96x; the oracle score's run from 1.49x to 1.63x and from 4.74x to 5.05x. Step 24's 1.79x is the largest of the five for (d) over (a) on the recommendation.

The same comparison with each seed's log10 regret averaged over a window of steps (an end point is one draw of a noisy curve; the windows are this script's choice, made after seeing the table above):

| window | rec, (a) - (d): mean [95% interval], sign-flip p; factor | oracle, (a) - (d) | rec, (a) - MAP | oracle, (a) - MAP |
|---|---|---|---|---|
| step 24 only | -0.252 [-0.46, -0.05], 0.018; 1.79x | -0.200 [-0.32, -0.09], 0.002; 1.58x | -0.581 [-0.78, -0.40], < 0.001; 3.81x | -0.695 [-0.82, -0.57], < 0.001; 4.95x |
| steps 21-24 | -0.206 [-0.38, -0.04], 0.022; 1.61x | -0.200 [-0.32, -0.08], 0.002; 1.59x | -0.540 [-0.71, -0.38], < 0.001; 3.47x | -0.692 [-0.82, -0.57], < 0.001; 4.92x |
| steps 17-24 | -0.148 [-0.31, +0.01], 0.082; 1.41x | -0.181 [-0.29, -0.08], 0.002; 1.52x | -0.531 [-0.67, -0.39], < 0.001; 3.40x | -0.673 [-0.79, -0.55], < 0.001; 4.72x |
| steps 13-24 | -0.146 [-0.29, -0.01], 0.051; 1.40x | -0.186 [-0.29, -0.09], < 0.001; 1.54x | -0.560 [-0.68, -0.44], < 0.001; 3.63x | -0.664 [-0.78, -0.55], < 0.001; 4.61x |
| steps 1-24 | -0.152 [-0.25, -0.06], 0.003; 1.42x | -0.167 [-0.26, -0.07], 0.001; 1.47x | -0.557 [-0.65, -0.47], < 0.001; 3.61x | -0.619 [-0.72, -0.52], < 0.001; 4.16x |

### 10.5 Does a seed's step-0 gap carry to the end?

Across the 48 seeds, the step-0 gap and the step-24 gap (recommendation) have Pearson r = -0.08 (p = 0.60) and Spearman rho = -0.04 (p = 0.78); the least-squares slope of the final gap on the step-0 gap is -0.19 [-0.89, +0.48] (paired bootstrap; 1 would mean the starting gap is carried whole, 0 that it is not carried).

| seeds | n | step-0 mean d | step-24 mean d [95% interval] | gain |
|---|---|---|---|---|
| same recommendation at step 0 (gap 0) | 22 | +0.000 | -0.366 [-0.66, -0.11] | -0.366 |
| different recommendations at step 0 | 26 | -0.234 | -0.155 [-0.43, +0.13] | +0.079 |

The two groups' final gaps do not differ reliably (Welch t p = 0.31, Mann-Whitney p = 0.37), so this is no evidence that the order is reversed. But nothing in the per-seed data shows the step-0 gap being carried into the final gap, and a slope of 1 is outside the interval. Subtracting the step-0 gap from the final gap (the finding's "gain") then removes nothing that is in the final gap; it adds the step-0 gap's noise.

### 10.6 Another split of the final gap

log10 recommendation regret = log10 oracle regret + (how far the recommendation is from the best evaluated point). The (a) - (d) difference of each part, paired:

| step | recommendation (total) | oracle part (what was evaluated) | recommendation-rule part (rec minus oracle) [95% interval], sign-flip p |
|---|---|---|---|
| 0 | -0.127 | +0.000 | -0.127 [-0.21, -0.05], 0.004 |
| 8 | -0.254 | -0.209 | -0.045 [-0.18, +0.09], 0.537 |
| 16 | -0.147 | -0.169 | +0.021 [-0.14, +0.19], 0.805 |
| 24 | -0.252 | -0.200 | -0.052 [-0.24, +0.13], 0.585 |

Averaged over steps 13-24 the recommendation-rule part is +0.040 [-0.10, +0.18]. By this split the model's edge at recommending from given data is -0.127 at step 0 and -0.052 at step 24, and 79% of the final recommendation gap is matched by the gap in what was evaluated. This split and the finding's (step 0 plus gain) are both bookkeeping, not causal; they disagree on how much of the final gap is "the model, not the search".

### 10.7 The floor

All nine LPBF arms (q = 1, 2, 4, 8), every history record, three scores: 17712 regret values, 0 under 1e-6; the smallest is 6.156e-05 (q8/fantasy_local_seed0.json, `regret_best_observed`). The floor does not touch item C.

## Finding 11 (item E, Manu, q = 2): quoted against recomputed

Files: `orc/results_followup/e_sab/eifn/q2/pending_sab_s025_seed*.json` (`sample_around_best`) and `orc/results/step3/eifn/q2/pending_local_seed*.json` (local starts); 48 seeds in both, final `regret_best_observed` at cost 2240. d = log10 regret (`sample_around_best`) - log10 regret (local starts).

| quantity | quoted | recomputed here | Monte Carlo SD (mine) | verdict |
|---|---|---|---|---|
| floor 1e-6 (published): mean d | -0.31 | -0.3149 | none (exact) | reproduced |
| ... interval, lower end | -0.62 | -0.6047 | 0.0043 | within Monte Carlo error; the published resamples give -0.6209, which matches the printed digits |
| ... interval, upper end | -0.06 | -0.0565 | 0.0030 | reproduced; the published resamples give -0.0609, which matches the printed digits |
| ... sign-flip p | 0.024 | 0.0245 | 0.0005 | reproduced |
| no floor: mean d | -0.27 | -0.2733 | none (exact) | reproduced |
| ... interval, lower end | -0.59 | -0.5885 | 0.0047 | reproduced |
| ... interval, upper end (AUDIT.md prints +0.03, `recompute_343_output.md` +0.04) | +0.03 | +0.0313 | 0.0036 | reproduced; against the +0.04 of the evidence file: within Monte Carlo error; the mean of 20 more bootstraps is +0.0305 |
| ... sign-flip p | 0.09 | 0.0916 | 0.0009 | reproduced |
| final regrets under 1e-6, both arms | 5 | 5 | none (exact) | reproduced |
| ... of them in the local-starts arm | 4 | 4 | none (exact) | reproduced |
| local starts, seed 15: final regret (x 1e-8) | 2.7 | 2.703 | none (exact) | reproduced |
| Holm-adjusted p over q = 2, 4, 8, at q = 2 (published) | 0.073 | 0.0734 | 0.0015 | reproduced |
| published comparisons (the first audit session's list), all recomputed here | 66 | 66 | none (exact) | reproduced |
| ... with at least one final regret under 1e-6 | 22 | 22 | none (exact) | reproduced; on the LPBF network: 0 |
| ... whose interval moves across 0 when the floor is removed (this script's 10,000 resamples for both) | 1 | 1 | none (exact) | reproduced; sample_around_best - local starts, q = 2 |
| ... the same with the published 2,000 resamples for both | 1 | 1 | none (exact) | reproduced; sample_around_best - local starts, q = 2 |

Rows that differ from the quoted number in a printed digit: 1. They are:

| quantity | quoted | recomputed here | Monte Carlo SD (mine) | verdict |
|---|---|---|---|---|
| ... interval, lower end | -0.62 | -0.6047 | 0.0043 | within Monte Carlo error; the published resamples give -0.6209, which matches the printed digits |

## Finding 11: attempts to break it

### 11.1 Every final regret under 1e-6 in the two arms

| q | `sample_around_best` (seed: regret) | local starts (seed: regret) |
|---|---|---|
| 1 | 1: 1.84e-07, 21: 3.93e-07 | 22: 7.94e-07 |
| 2 | 25: 3.89e-07 | 14: 5.94e-07, 15: 2.70e-08, 23: 4.30e-07, 41: 5.67e-07 |
| 4 | 7: 8.08e-07, 31: 3.40e-07 | 22: 7.49e-07 |
| 8 | none | none |

(q = 1 against local starts is not a published row; it is listed for completeness.) No final regret in these arms is zero or negative (smallest 2.70e-08). Whether values under 1e-6 are real differences depends on f* being right to better than that, which the result files cannot show; AUDIT.md cites a separate check of the optimum for it.

### 11.2 The floor at 1e-6, 1e-7, 1e-8 and none (q = 2)

| floor | values under it (sab + local) | mean d | 95% interval, mine (Monte Carlo SD of the ends) | interval, published resamples | sign-flip p (SE) | t p | Wilcoxon p | median d | sab / local better |
|---|---|---|---|---|---|---|---|---|---|
| 1e-06 | 1 + 4 | -0.315 | [-0.605, -0.057] (0.004, 0.003) | [-0.621, -0.061] | 0.0245 (0.0005) | 0.0309 | 0.0324 | -0.198 | 30 / 18 |
| 1e-07 | 0 + 1 | -0.285 | [-0.592, +0.003] (0.004, 0.003) | [-0.612, +0.005] | 0.0665 (0.0008) | 0.0699 | 0.0465 | -0.198 | 30 / 18 |
| 1e-08 | 0 + 0 | -0.273 | [-0.588, +0.031] (0.005, 0.004) | [-0.597, +0.033] | 0.0916 (0.0009) | 0.0926 | 0.0465 | -0.198 | 30 / 18 |
| none | 0 + 0 | -0.273 | [-0.588, +0.031] (0.005, 0.004) | [-0.597, +0.033] | 0.0916 (0.0009) | 0.0926 | 0.0465 | -0.198 | 30 / 18 |

The Wilcoxon signed-rank test, which uses ranks and so barely depends on how far under the floor a value goes, gives p = 0.032 with the floor and p = 0.047 without: under 0.05 both ways. The sign test (30 against 18) gives p = 0.111 both ways. So "not distinguishable from level without the floor" holds for the published statistic (the mean) and not for the rank test; by the sign test the result is not there even with the floor. With a floor of 1e-7 the interval's upper end is +0.003 (Monte Carlo SD 0.003), so the change of status happens between 1e-6 and 1e-7.

### 11.3 Single seeds (q = 2)

The two largest differences are seed 45 (d = -4.62: `sample_around_best` 4.16e-06, local starts 1.74e-01) and seed 15 (d = +3.39 unfloored, +1.82 floored: 6.57e-05 against 2.70e-08). The floor cuts seed 15's difference by 1.57, which is +0.033 of the +0.042 that the mean moves (79%).

| seeds left out | floor 1e-6: mean d [95% interval], sign-flip p | no floor: mean d [95% interval], sign-flip p |
|---|---|---|
| none | -0.315 [-0.60, -0.06], 0.024 | -0.273 [-0.59, +0.03], 0.092 |
| seed 15 (the local-starts run at 2.7e-08) | -0.360 [-0.65, -0.12], 0.006 | -0.351 [-0.64, -0.10], 0.011 |
| seed 45 (the local-starts run that ended at 0.17) | -0.223 [-0.44, -0.01], 0.050 | -0.181 [-0.43, +0.08], 0.181 |
| seeds 45 and 15 | -0.268 [-0.47, -0.07], 0.013 | -0.258 [-0.47, -0.05], 0.023 |

Leaving out one seed at a time: the floored interval stops excluding 0 for 0 of 48 seeds (none); the unfloored interval starts excluding 0 for 2 of 48 (15, 23). So the floor's effect at q = 2 is mostly how one local-starts run is counted: with seed 15 left out the mean is -0.360 with the floor and -0.351 without, and both intervals exclude 0. Seed 15's local-starts run went under the floor only at its last batch (from 2.64e-06 to 2.70e-08); seed 45's was within 0.1% of its final 0.174 from batch 4 of 12 on.

### 11.4 The other item E comparisons, with and without the floor

All rows are Manu, 48 seeds, `regret_best_observed` at cost 2240. "sab" is `sample_around_best` (sigma 0.025). These are all 11 published item E rows and one that is not published.

| comparison | under 1e-6 (first + second) | floor 1e-6: mean d [95% interval], sign-flip p | no floor: mean d [95% interval], sign-flip p | no floor: Wilcoxon p | interval end nearest 0, floored / unfloored (Monte Carlo SD) | excludes 0: floored / unfloored |
|---|---|---|---|---|---|---|
| sab - local starts, q = 2 | 1 + 4 | -0.315 [-0.60, -0.06], 0.024 | -0.273 [-0.59, +0.03], 0.092 | 0.047 | -0.057 (0.003) / +0.031 (0.004) | yes / no |
| sab - default starts (first runs), q = 2 | 1 + 1 | -1.087 [-1.44, -0.75], < 0.001 | -1.093 [-1.44, -0.76], < 0.001 | < 0.001 | -0.754 (0.004) / -0.759 (0.004) | yes / yes |
| sab - local starts, q = 4 | 2 + 1 | -0.266 [-0.54, -0.00], 0.064 | -0.275 [-0.56, -0.00], 0.062 | 0.111 | -0.002 (0.003) / -0.005 (0.003) | yes / yes |
| sab - default starts (first runs), q = 4 | 2 + 0 | -1.210 [-1.47, -0.94], < 0.001 | -1.222 [-1.48, -0.95], < 0.001 | < 0.001 | -0.940 (0.003) / -0.953 (0.003) | yes / yes |
| sab - local starts, q = 8 | 0 + 0 | +0.013 [-0.24, +0.26], 0.919 | +0.013 [-0.24, +0.26], 0.919 | 0.666 | -0.238 (0.003) / -0.238 (0.003) | no / no |
| sab - default starts (first runs), q = 8 | 0 + 0 | -0.648 [-0.94, -0.35], < 0.001 | -0.648 [-0.94, -0.35], < 0.001 | < 0.001 | -0.351 (0.004) / -0.351 (0.004) | yes / yes |
| sab - default starts, q = 1 | 2 + 0 | -0.329 [-0.58, -0.08], 0.017 | -0.353 [-0.61, -0.10], 0.013 | 0.023 | -0.080 (0.004) / -0.095 (0.004) | yes / yes |
| sab - local starts, q = 12 | 0 + 0 | -0.094 [-0.33, +0.13], 0.430 | -0.094 [-0.33, +0.13], 0.430 | 0.636 | +0.132 (0.002) / +0.132 (0.002) | no / no |
| sab - local starts, q = 24 | 0 + 0 | -0.086 [-0.23, +0.06], 0.254 | -0.086 [-0.23, +0.06], 0.254 | 0.234 | +0.058 (0.002) / +0.058 (0.002) | no / no |
| sab - exact fantasy, q = 12 | 0 + 0 | +0.198 [-0.04, +0.44], 0.118 | +0.198 [-0.04, +0.44], 0.118 | 0.121 | -0.044 (0.003) / -0.044 (0.003) | no / no |
| sab - exact fantasy, q = 24 | 0 + 0 | +0.304 [+0.14, +0.48], < 0.001 | +0.304 [+0.14, +0.48], < 0.001 | < 0.001 | +0.142 (0.002) / +0.142 (0.002) | yes / yes |
| sab - local starts for every point, q = 1 (not published) | 2 + 1 | -0.346 [-0.68, -0.05], 0.034 | -0.368 [-0.70, -0.07], 0.026 | 0.059 | -0.050 (0.003) / -0.069 (0.003) | yes / yes |

Holm over q = 2, 4, 8 against local starts: with the floor 0.073, 0.128, 0.919; without it 0.186, 0.186, 0.919.

q = 4 (published -0.27 [-0.54, +0.01]): the upper end is 0 within Monte Carlo error whatever the floor. This script's resamples give -0.0024 with the floor and -0.0048 without; 20 more bootstraps give +0.0019 (SD 0.0033, 15 of 20 above 0) and -0.0001 (SD 0.0030, 11 of 20 above 0); the published resamples give +0.0114 and +0.0104; 400,000 resamples give +0.0008 and -0.0008 (Monte Carlo SD about 0.0005). So the floor moves this end by about 0.002, from one side of 0 to the other, the opposite way from q = 2 (without the floor q = 4 would exclude 0), but even 400,000 resamples do not place both ends clear of 0. With 10,000 or 2,000 resamples, whether the q = 4 interval "reaches 0" is decided by the bootstrap seed.

### 11.5 "The only one of the 66 whose interval moves across 0"

Of the 66 comparisons, 22 have a final regret under 1e-6 in either arm. For those, the interval with and without the floor, by this script's bootstrap (10,000 resamples) and by the published resamples (2,000 from `default_rng(343)`):

| group | comparison | n | under 1e-6 | floored: mean, mine, published resamples | unfloored: mean, mine, published resamples | unfloored end nearest 0: mine; mean (SD) of 20 more bootstraps; how many of them on the far side of 0 | status changes: mine / published resamples |
|---|---|---|---|---|---|---|---|
| first session, q = 1 | eifn, MAP - (a), 20-input Manu | 24 | 0 + 1 | +0.903, [+0.266, +1.561], [+0.277, +1.544] | +0.906, [+0.268, +1.567], [+0.279, +1.553] | +0.2678; +0.2646 (0.0116); 0 | no / no |
| first session, q = 1 | eifn, (d) - (a), 20-input Manu | 24 | 0 + 1 | -0.014, [-0.476, +0.450], [-0.470, +0.461] | -0.011, [-0.475, +0.458], [-0.469, +0.467] | +0.4577; +0.4657 (0.0044); 0 | no / no |
| first session, q = 1 | eifn, (d) - (a), Manu, seeds 0-23 | 24 | 2 + 0 | -0.005, [-0.308, +0.292], [-0.308, +0.298] | -0.029, [-0.347, +0.282], [-0.334, +0.285] | +0.2825; +0.2841 (0.0036); 0 | no / no |
| first session, batches | MC pending (corrected qLogEI) - fantasy, default starts, q = 2 | 48 | 2 + 0 | +0.084, [-0.204, +0.368], [-0.197, +0.376] | +0.081, [-0.209, +0.365], [-0.202, +0.373] | -0.2091; -0.2052 (0.0033); 0 | no / no |
| first session, batches | MC pending - fantasy (fitted noise), local starts, q = 2 | 48 | 4 + 1 | -0.124, [-0.454, +0.185], [-0.444, +0.204] | -0.167, [-0.526, +0.167], [-0.512, +0.173] | +0.1667; +0.1629 (0.0031); 0 | no / no |
| first session, batches | first runs' MC pending - fantasy, q = 2 | 48 | 1 + 0 | +0.170, [-0.101, +0.439], [-0.100, +0.436] | +0.168, [-0.104, +0.438], [-0.102, +0.434] | -0.1037; -0.0996 (0.0026); 0 | no / no |
| first session, batches | MC pending (corrected qLogEI) - fantasy, default starts, q = 4 | 48 | 0 + 1 | +0.800, [+0.497, +1.096], [+0.497, +1.089] | +0.800, [+0.497, +1.096], [+0.497, +1.089] | +0.4968; +0.4948 (0.0044); 0 | no / no |
| first session, batches | MC pending - fantasy (fitted noise), local starts, q = 4 | 48 | 1 + 0 | -0.064, [-0.394, +0.257], [-0.409, +0.290] | -0.066, [-0.397, +0.256], [-0.413, +0.290] | +0.2565; +0.2602 (0.0054); 0 | no / no |
| first session, batches | first runs' MC pending - fantasy, q = 4 | 48 | 0 + 1 | +0.565, [+0.216, +0.907], [+0.211, +0.914] | +0.565, [+0.216, +0.907], [+0.211, +0.915] | +0.2159; +0.2189 (0.0049); 0 | no / no |
| second session | MC pending - exact fantasy, q = 2 | 48 | 4 + 1 | -0.230, [-0.590, +0.106], [-0.586, +0.117] | -0.252, [-0.647, +0.119], [-0.646, +0.117] | +0.1191; +0.1230 (0.0050); 0 | no / no |
| second session | exact fantasy - fitted-noise fantasy, q = 2 | 48 | 1 + 1 | +0.106, [-0.105, +0.343], [-0.097, +0.330] | +0.085, [-0.144, +0.334], [-0.144, +0.318] | -0.1439; -0.1422 (0.0033); 0 | no / no |
| second session | MC pending - exact fantasy, q = 4 | 48 | 1 + 3 | +0.212, [-0.059, +0.485], [-0.058, +0.507] | +0.219, [-0.058, +0.502], [-0.053, +0.520] | -0.0585; -0.0585 (0.0035); 0 | no / no |
| second session | exact fantasy - fitted-noise fantasy, q = 4 | 48 | 3 + 0 | -0.276, [-0.560, +0.027], [-0.545, +0.031] | -0.285, [-0.573, +0.022], [-0.555, +0.020] | +0.0221; +0.0149 (0.0051); 0 | no / no |
| D | (a) - (d), Manu, M = 8 | 48 | 0 + 3 | -0.003, [-0.336, +0.306], [-0.344, +0.312] | +0.012, [-0.322, +0.326], [-0.338, +0.333] | -0.3217; -0.3281 (0.0048); 0 | no / no |
| D | (a) - (d), 20-input Manu, M = 8 | 24 | 1 + 0 | +0.014, [-0.450, +0.476], [-0.461, +0.470] | +0.011, [-0.458, +0.475], [-0.467, +0.469] | -0.4577; -0.4657 (0.0044); 0 | no / no |
| E | sample_around_best - local starts, q = 2 | 48 | 1 + 4 | -0.315, [-0.605, -0.057], [-0.621, -0.061] | -0.273, [-0.588, +0.031], [-0.597, +0.033] | +0.0313; +0.0305 (0.0036); 0 | YES / YES |
| E | sample_around_best - default starts (first runs), q = 2 | 48 | 1 + 1 | -1.087, [-1.435, -0.754], [-1.443, -0.746] | -1.093, [-1.441, -0.759], [-1.447, -0.748] | -0.7588; -0.7600 (0.0040); 0 | no / no |
| E | sample_around_best - local starts, q = 4 | 48 | 2 + 1 | -0.266, [-0.540, -0.002], [-0.544, +0.011] | -0.275, [-0.559, -0.005], [-0.556, +0.010] | -0.0048; -0.0001 (0.0030); 11 | no / no |
| E | sample_around_best - default starts (first runs), q = 4 | 48 | 2 + 0 | -1.210, [-1.472, -0.940], [-1.474, -0.946] | -1.222, [-1.482, -0.953], [-1.482, -0.956] | -0.9529; -0.9570 (0.0030); 0 | no / no |
| E | sample_around_best - default starts, q = 1 | 48 | 2 + 0 | -0.329, [-0.583, -0.080], [-0.586, -0.071] | -0.353, [-0.615, -0.095], [-0.618, -0.086] | -0.0950; -0.0880 (0.0043); 0 | no / no |
| hosted, 12 seeds | hosted sigma 0.025 - sigma 1e-3, q = 2 | 12 | 0 + 1 | -0.504, [-0.971, -0.079], [-0.981, -0.064] | -0.494, [-0.967, -0.064], [-0.972, -0.051] | -0.0642; -0.0593 (0.0073); 0 | no / no |
| hosted, 12 seeds | hosted sigma 0.025 - sigma 1e-3, q = 4 | 12 | 0 + 1 | -0.567, [-1.001, -0.083], [-0.984, -0.059] | -0.556, [-1.000, -0.055], [-0.984, -0.030] | -0.0551; -0.0454 (0.0075); 0 | no / no |

Comparisons with a regret under the floor, by group: first session, q = 1: 3, first session, batches: 6, second session: 4, D: 2, E: 5, hosted, 12 seeds: 2.

With one set of resamples for both versions, 1 comparison changes status under this script's resamples and 1 under the published ones: sample_around_best - local starts, q = 2. Comparing a floored interval from the published resamples with an unfloored one from other resamples (what `recompute_343_output.md`'s summary does, and why it marks two comparisons) gives 2 here: sample_around_best - local starts, q = 2; sample_around_best - local starts, q = 4. The second one there is q = 4, whose upper end is within 0.005 of 0 with or without the floor by every bootstrap of 10,000 resamples or more (section 11.4): a knife edge that the floor moves by a hair, not a second result decided by the floor. So "the only one" is right under the published resamples and under this script's, and should say which resamples.

