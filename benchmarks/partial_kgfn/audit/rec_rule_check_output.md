# The recommendation rule at the full budget: plug-in against expected objective

Written by `audit/rec_rule_check.py`. Models refit here on each run's final data (the runs' own final
models are not stored). d = log10 regret differences, paired by seed; mean [95% bootstrap interval],
sign-flip p, seeds on which the first is lower.

| arm | seeds | rule | geometric-mean regret x 1e-3 | mean regret x 1e-3 = violation + yield shortfall | recommendations that violate the window |
|---|---|---|---|---|---|
| pKGFN (a) | 32 | recorded in the run (refined) | 3.19 | 4.55 | |
| pKGFN (a) | 32 | plug-in, refined (as published) | 2.91 | 4.23 = 2.17 + 2.06 | 16 of 32 |
| pKGFN (a) | 32 | expected objective, refined | 2.29 | 2.97 = 0.18 + 2.79 | 5 of 32 |
| pKGFN (a) | 32 | plug-in, C's rule | 3.34 | 4.98 = 2.64 + 2.34 | 18 of 32 |
| pKGFN (a) | 32 | expected objective, C's rule | 3.02 | 4.04 = 1.47 + 2.56 | 16 of 32 |
| EIFN, sample_around_best | 33 | recorded in the run (refined) | 4.70 | 7.02 | |
| EIFN, sample_around_best | 33 | plug-in, refined (as published) | 4.87 | 7.26 = 5.50 + 1.76 | 19 of 33 |
| EIFN, sample_around_best | 33 | expected objective, refined | 3.81 | 4.41 = 0.79 + 3.63 | 6 of 33 |
| EIFN, sample_around_best | 33 | plug-in, C's rule | 4.66 | 6.70 = 4.57 + 2.12 | 19 of 33 |
| EIFN, sample_around_best | 33 | expected objective, C's rule | 4.82 | 5.94 = 2.59 + 3.35 | 11 of 33 |

Within an arm, the same models, expected objective minus plug-in (refined):

- pKGFN (a): -0.11 [-0.25, +0.03], p 0.158, 15 of 32
- EIFN, sample_around_best: -0.11 [-0.25, +0.03], p 0.157, 19 of 33

pKGFN (a) minus EIFN on the 32 seeds both have:

- plug-in, refined (as published): -0.21 [-0.40, -0.01], p 0.054, 20 of 32
- expected objective, refined: -0.21 [-0.34, -0.08], p 0.003, 24 of 32
- plug-in, C's rule: -0.14 [-0.31, +0.03], p 0.126, 21 of 32
- expected objective, C's rule: -0.20 [-0.34, -0.06], p 0.009, 17 of 32
- recorded in the runs (refined), same seeds: -0.15 [-0.33, +0.01], p 0.090, 22 of 32
