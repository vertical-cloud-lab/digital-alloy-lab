# What the final regret is made of (refined recommendation, 48 seeds)

Written by `audit/decompose_regret.py`. Arithmetic means, in units of 1e-3 of the objective, so that
the parts add up to the mean regret. `powder` is the regret that would remain if the process
inputs were re-optimized for the recommended powder; `process` is the rest.

| arm | budget | mean regret | = violation | + yield shortfall | = powder | + process | share of seeds that violate the window | recommended powder is one the run made | median distance to the nearest powder made (largest of the 5 inputs) |
|---|---|---|---|---|---|---|---|---|---|
| pKGFN (a), 48 h cap | 8 | 11.14 | 9.36 | 1.79 | 0.57 | 10.57 | 38 of 48 | 0 of 48 | 0.292 |
| pKGFN (a), 48 h cap | 16 | 6.98 | 5.06 | 1.91 | 0.47 | 6.50 | 32 of 48 | 0 of 48 | 0.169 |
| pKGFN (a), 48 h cap | 24 | 5.58 | 3.44 | 2.14 | 0.43 | 5.15 | 36 of 48 | 0 of 48 | 0.134 |
| pKGFN (d) | 8 | 13.19 | 11.93 | 1.26 | 0.49 | 12.70 | 40 of 48 | 0 of 48 | 0.292 |
| pKGFN (d) | 16 | 8.48 | 6.72 | 1.76 | 0.43 | 8.05 | 35 of 48 | 0 of 48 | 0.234 |
| pKGFN (d) | 24 | 7.09 | 5.44 | 1.65 | 0.37 | 6.73 | 41 of 48 | 0 of 48 | 0.165 |
| EIFN, sample_around_best | 8 | 15.17 | 12.30 | 2.87 | 0.62 | 14.55 | 31 of 48 | 0 of 48 | 0.072 |
| EIFN, sample_around_best | 16 | 11.35 | 9.27 | 2.08 | 0.62 | 10.73 | 31 of 48 | 0 of 48 | 0.018 |
| EIFN, sample_around_best | 24 | 7.86 | 6.09 | 1.77 | 0.62 | 7.25 | 27 of 48 | 0 of 48 | 0.001 |

Paired differences at 24 (pKGFN (a) minus EIFN), mean over seeds, 1e-3 units, with a 95% bootstrap interval:

- regret: -2.28 [-4.53, -0.22]
- violation: -2.65 [-4.98, -0.49]
- yield_shortfall: +0.37 [-0.45, +1.22]
- regret_powder: -0.19 [-0.35, -0.02]
- regret_process: -2.10 [-4.31, +0.03]
