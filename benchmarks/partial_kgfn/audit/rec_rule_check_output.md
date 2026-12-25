# The recommendation rule at the full budget: plug-in against expected objective

Written by `audit/rec_rule_check.py`. Models refit here on each run's final data (the runs' own final
models are not stored). d = log10 regret differences, paired by seed; mean [95% bootstrap interval],
sign-flip p, seeds on which the first is lower.

| arm | seeds | rule | geometric-mean regret x 1e-3 | mean regret x 1e-3 = violation + yield shortfall | recommendations that violate the window |
|---|---|---|---|---|---|
| pKGFN (a) | 26 | recorded in the run (refined) | 3.41 | 4.91 | |
| pKGFN (a) | 26 | plug-in, refined (as published) | 3.37 | 4.62 = 2.45 + 2.18 | 14 of 26 |
| pKGFN (a) | 26 | expected objective, refined | 2.39 | 3.11 = 0.18 + 2.93 | 4 of 26 |
| pKGFN (a) | 26 | plug-in, C's rule | 3.79 | 5.35 = 3.02 + 2.33 | 16 of 26 |
| pKGFN (a) | 26 | expected objective, C's rule | 3.28 | 4.14 = 1.55 + 2.59 | 14 of 26 |
| EIFN, sample_around_best | 26 | recorded in the run (refined) | 5.12 | 7.20 | |
| EIFN, sample_around_best | 26 | plug-in, refined (as published) | 5.44 | 7.59 = 6.01 + 1.58 | 17 of 26 |
| EIFN, sample_around_best | 26 | expected objective, refined | 3.63 | 4.28 = 0.84 + 3.43 | 5 of 26 |
| EIFN, sample_around_best | 26 | plug-in, C's rule | 4.91 | 6.91 = 5.04 + 1.87 | 17 of 26 |
| EIFN, sample_around_best | 26 | expected objective, C's rule | 4.90 | 5.86 = 2.67 + 3.18 | 10 of 26 |

Within an arm, the same models, expected objective minus plug-in (refined):

- pKGFN (a): -0.15 [-0.31, -0.00], p 0.073, 13 of 26
- EIFN, sample_around_best: -0.18 [-0.33, -0.02], p 0.043, 17 of 26

pKGFN (a) minus EIFN on the 26 seeds both have:

- plug-in, refined (as published): -0.21 [-0.43, +0.02], p 0.092, 16 of 26
- expected objective, refined: -0.18 [-0.32, -0.04], p 0.022, 19 of 26
- plug-in, C's rule: -0.11 [-0.30, +0.08], p 0.270, 17 of 26
- expected objective, C's rule: -0.18 [-0.32, -0.04], p 0.025, 13 of 26
- recorded in the runs (refined), same seeds: -0.18 [-0.37, +0.01], p 0.092, 19 of 26
