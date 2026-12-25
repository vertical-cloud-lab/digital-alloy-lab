# The recommendation rule at the full budget: plug-in against expected objective

Written by `audit/rec_rule_check.py`. Models refit here on each run's final data (the runs' own final
models are not stored). d = log10 regret differences, paired by seed; mean [95% bootstrap interval],
sign-flip p, seeds on which the first is lower.

| arm | seeds | rule | geometric-mean regret x 1e-3 | mean regret x 1e-3 = violation + yield shortfall | recommendations that violate the window |
|---|---|---|---|---|---|
| pKGFN (a) | 24 | recorded in the run (refined) | 3.42 | 4.98 | |
| pKGFN (a) | 24 | plug-in, refined (as published) | 3.37 | 4.68 = 2.51 + 2.17 | 13 of 24 |
| pKGFN (a) | 24 | expected objective, refined | 2.35 | 3.11 = 0.19 + 2.92 | 4 of 24 |
| pKGFN (a) | 24 | plug-in, C's rule | 3.84 | 5.50 = 3.19 + 2.31 | 15 of 24 |
| pKGFN (a) | 24 | expected objective, C's rule | 3.27 | 4.19 = 1.59 + 2.59 | 13 of 24 |
| EIFN, sample_around_best | 25 | recorded in the run (refined) | 5.20 | 7.34 | |
| EIFN, sample_around_best | 25 | plug-in, refined (as published) | 5.56 | 7.77 = 6.25 + 1.52 | 17 of 25 |
| EIFN, sample_around_best | 25 | expected objective, refined | 3.58 | 4.24 = 0.88 + 3.37 | 5 of 25 |
| EIFN, sample_around_best | 25 | plug-in, C's rule | 5.01 | 7.07 = 5.24 + 1.83 | 17 of 25 |
| EIFN, sample_around_best | 25 | expected objective, C's rule | 4.92 | 5.91 = 2.78 + 3.13 | 10 of 25 |

Within an arm, the same models, expected objective minus plug-in (refined):

- pKGFN (a): -0.16 [-0.33, -0.00], p 0.078, 12 of 24
- EIFN, sample_around_best: -0.19 [-0.35, -0.03], p 0.032, 17 of 25

pKGFN (a) minus EIFN on the 24 seeds both have:

- plug-in, refined (as published): -0.24 [-0.48, -0.01], p 0.063, 15 of 24
- expected objective, refined: -0.19 [-0.34, -0.04], p 0.027, 18 of 24
- plug-in, C's rule: -0.14 [-0.34, +0.05], p 0.176, 16 of 24
- expected objective, C's rule: -0.18 [-0.34, -0.04], p 0.028, 12 of 24
- recorded in the runs (refined), same seeds: -0.21 [-0.41, -0.02], p 0.056, 18 of 24
