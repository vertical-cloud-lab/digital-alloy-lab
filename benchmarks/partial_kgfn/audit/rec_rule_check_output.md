# The recommendation rule at the full budget: plug-in against expected objective

Written by `audit/rec_rule_check.py`. Models refit here on each run's final data (the runs' own final
models are not stored). d = log10 regret differences, paired by seed; mean [95% bootstrap interval],
sign-flip p, seeds on which the first is lower.

| arm | seeds | rule | geometric-mean regret x 1e-3 | mean regret x 1e-3 = violation + yield shortfall | recommendations that violate the window |
|---|---|---|---|---|---|
| pKGFN (a) | 37 | recorded in the run (refined) | 3.38 | 5.04 | |
| pKGFN (a) | 37 | plug-in, refined (as published) | 3.07 | 4.56 = 2.69 + 1.87 | 21 of 37 |
| pKGFN (a) | 37 | expected objective, refined | 2.14 | 2.94 = 0.34 + 2.60 | 7 of 37 |
| pKGFN (a) | 37 | plug-in, C's rule | 3.23 | 4.82 = 2.64 + 2.18 | 22 of 37 |
| pKGFN (a) | 37 | expected objective, C's rule | 2.89 | 3.94 = 1.54 + 2.40 | 19 of 37 |
| EIFN, sample_around_best | 37 | recorded in the run (refined) | 4.94 | 7.35 | |
| EIFN, sample_around_best | 37 | plug-in, refined (as published) | 5.02 | 7.46 = 5.84 + 1.62 | 22 of 37 |
| EIFN, sample_around_best | 37 | expected objective, refined | 3.78 | 4.34 = 0.85 + 3.49 | 7 of 37 |
| EIFN, sample_around_best | 37 | plug-in, C's rule | 4.93 | 7.09 = 5.17 + 1.92 | 22 of 37 |
| EIFN, sample_around_best | 37 | expected objective, C's rule | 4.95 | 6.05 = 2.89 + 3.15 | 13 of 37 |

Within an arm, the same models, expected objective minus plug-in (refined):

- pKGFN (a): -0.16 [-0.31, -0.02], p 0.037, 19 of 37
- EIFN, sample_around_best: -0.12 [-0.26, +0.01], p 0.082, 22 of 37
- the two arms averaged per seed (37 seeds both have): -0.14 [-0.23, -0.05], p 0.003, 27 of 37

pKGFN (a) minus EIFN on the 37 seeds both have:

- plug-in, refined (as published): -0.21 [-0.40, -0.03], p 0.036, 23 of 37
- expected objective, refined: -0.25 [-0.39, -0.11], p 0.001, 27 of 37
- plug-in, C's rule: -0.18 [-0.35, -0.02], p 0.036, 25 of 37
- expected objective, C's rule: -0.23 [-0.36, -0.11], p 0.001, 22 of 37
- recorded in the runs (refined), same seeds: -0.17 [-0.33, -0.00], p 0.062, 24 of 37
