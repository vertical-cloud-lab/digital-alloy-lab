# The value of a powder, by differential evolution (written by `audit/powder_value_de.py`)

Regret left after fixing the five composition and atomization inputs and re-optimizing the eight
process inputs on the true function, against the stored optimum. Differential evolution on the
penalized objective, no gradients; the first session used SLSQP.

## Design powders of seeds 0 and 1

| seed | best design powder x 1e-3: here | first session | worst: here | first session | largest difference over the 16 powders |
|---|---|---|---|---|---|
| 0 | 0.237 | 0.237 | 1.518 | 1.518 | 2.3e-12 |
| 1 | 0.093 | 0.093 | 1.422 | 1.422 | 3.5e-12 |

## The powder of each arm's final recommendation, seeds 0-5

| arm | seed | regret of the recommendation x 1e-3 | of which the powder: here | first session |
|---|---|---|---|---|
| pkgfn_a | 0 | 3.19 | 0.173 | 0.173 |
| pkgfn_a | 1 | 1.24 | 0.007 | 0.007 |
| pkgfn_a | 2 | 10.19 | 1.150 | 1.150 |
| pkgfn_a | 3 | 2.51 | 0.242 | 0.242 |
| pkgfn_a | 4 | 4.10 | 0.143 | 0.143 |
| pkgfn_a | 5 | 7.27 | 1.584 | 1.584 |
| eifn_sab | 0 | 7.74 | 0.035 | 0.035 |
| eifn_sab | 1 | 0.93 | 0.028 | 0.028 |
| eifn_sab | 2 | 10.45 | 0.756 | 0.756 |
| eifn_sab | 3 | 18.36 | 0.030 | 0.030 |
| eifn_sab | 4 | 5.37 | 0.975 | 0.975 |
| eifn_sab | 5 | 16.83 | 1.126 | 1.126 |

## 40 random powders

Regret left: median 0.66e-3, largest 1.58e-3, smallest 0.157e-3 (first session, 300 random powders: median 0.74e-3, largest 1.59e-3).

Over the 44 powders compared one for one, this solver minus the first session's: mean +7.4e-13, largest absolute difference 4.9e-12. A negative difference means differential evolution found a better process for that powder than SLSQP did.

