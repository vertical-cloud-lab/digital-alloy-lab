# The recommendation rule at the full budget: plug-in against expected objective

Written by `audit/rec_rule_check.py`. Models refit here on each run's final data (the runs' own final
models are not stored). d = log10 regret differences, paired by seed; mean [95% bootstrap interval],
sign-flip p, seeds on which the first is lower.

| arm | seeds | rule | geometric-mean regret x 1e-3 | mean regret x 1e-3 = violation + yield shortfall | recommendations that violate the window |
|---|---|---|---|---|---|
| pKGFN (a) | 36 | recorded in the run (refined) | 3.23 | 4.71 | |
| pKGFN (a) | 36 | plug-in, refined (as published) | 3.00 | 4.48 = 2.58 + 1.90 | 20 of 36 |
| pKGFN (a) | 36 | expected objective, refined | 2.08 | 2.87 = 0.23 + 2.64 | 6 of 36 |
| pKGFN (a) | 36 | plug-in, C's rule | 3.24 | 4.88 = 2.68 + 2.19 | 21 of 36 |
| pKGFN (a) | 36 | expected objective, C's rule | 2.90 | 3.97 = 1.55 + 2.43 | 18 of 36 |
| EIFN, sample_around_best | 36 | recorded in the run (refined) | 4.79 | 7.13 | |
| EIFN, sample_around_best | 36 | plug-in, refined (as published) | 4.87 | 7.26 = 5.63 + 1.62 | 21 of 36 |
| EIFN, sample_around_best | 36 | expected objective, refined | 3.78 | 4.36 = 0.87 + 3.49 | 7 of 36 |
| EIFN, sample_around_best | 36 | plug-in, C's rule | 4.79 | 6.90 = 4.96 + 1.93 | 21 of 36 |
| EIFN, sample_around_best | 36 | expected objective, C's rule | 4.98 | 6.11 = 2.97 + 3.13 | 13 of 36 |

Within an arm, the same models, expected objective minus plug-in (refined):

- pKGFN (a): -0.16 [-0.31, -0.02], p 0.042, 18 of 36
- EIFN, sample_around_best: -0.11 [-0.25, +0.02], p 0.123, 21 of 36
- the two arms averaged per seed (36 seeds both have): -0.13 [-0.22, -0.04], p 0.006, 26 of 36

pKGFN (a) minus EIFN on the 36 seeds both have:

- plug-in, refined (as published): -0.21 [-0.41, -0.02], p 0.043, 22 of 36
- expected objective, refined: -0.26 [-0.41, -0.12], p 0.001, 27 of 36
- plug-in, C's rule: -0.17 [-0.33, -0.00], p 0.055, 24 of 36
- expected objective, C's rule: -0.24 [-0.37, -0.10], p 0.002, 21 of 36
- recorded in the runs (refined), same seeds: -0.17 [-0.35, -0.01], p 0.060, 24 of 36
