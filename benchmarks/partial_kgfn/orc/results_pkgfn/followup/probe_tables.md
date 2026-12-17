# Issue 464 follow-up: a higher-fidelity knowledge gradient for pKGFN (a)

Written by `orc/pkgfn_probe.py`. Base: the full-budget (a) runs (8 fantasies, 257 inner points, chunk 2). Probe: the same seeds from the same state with more fantasies or inner points, chunk 8, a 3 h cap. Budgets in full evaluations after the 16-point design (1051 each); d is the probe's log10 regret minus the base run's, per seed (negative: the probe did better).

## f32: 32 fantasies, 257 inner points (8 seeds)

- Step 1 (the same state): the same choice as the base run on 5 of 8 seeds, the same group on 6; chosen KG per unit cost, probe over base, median 1.00.
- First step where the probe chose differently: seed 0: 1, seed 3: 2, seed 6: 3, seed 7: 8, seed 8: 2, seed 9: 2, seed 13: 1, seed 18: 1 (median 2).
- Acquisition time, probe over base over the steps both made: median 3.4 times.

| seed | steps | full evaluations reached | median acquisition s | last step's acquisition s | median NUTS s | peak memory, GiB | hours |
|---|---|---|---|---|---|---|---|
| 0 | 18 | 1.34 | 102 | 124 | 16 | n/a | n/a |
| 3 | 18 | 0.96 | 99 | 120 | 17 | n/a | n/a |
| 6 | 14 | 0.86 | 138 | 144 | 19 | n/a | n/a |
| 7 | 19 | 0.96 | 97 | 169 | 15 | n/a | n/a |
| 8 | 19 | 0.87 | 94 | 153 | 16 | n/a | n/a |
| 9 | 19 | 1.62 | 91 | 116 | 16 | n/a | n/a |
| 13 | 20 | 1.34 | 92 | 111 | 16 | n/a | n/a |
| 18 | 18 | 0.77 | 99 | 110 | 16 | n/a | n/a |

| score | d at 0.5 | d at 1.0 | d at 1.5 | d at 2.0 | d at 3.0 | d at 4.0 |
|---|---|---|---|---|---|---|
| refined | -0.28 (5/3/0 of 8) | +0.54 (0/3/0 of 3) | +0.16 (0/1/0 of 1) | n/a | n/a | n/a |
| recommended | -0.18 (4/4/0 of 8) | +0.07 (0/3/0 of 3) | +0.21 (0/1/0 of 1) | n/a | n/a | n/a |

(probe better / base better / same)

## i1025: 8 fantasies, 1025 inner points (8 seeds)

- Step 1 (the same state): the same choice as the base run on 4 of 8 seeds, the same group on 7; chosen KG per unit cost, probe over base, median 1.03.
- First step where the probe chose differently: seed 0: 1, seed 3: 2, seed 6: 1, seed 7: 3, seed 8: 2, seed 9: 1, seed 13: 2, seed 18: 1 (median 2).
- Acquisition time, probe over base over the steps both made: median 3.6 times.

| seed | steps | full evaluations reached | median acquisition s | last step's acquisition s | median NUTS s | peak memory, GiB | hours |
|---|---|---|---|---|---|---|---|
| 0 | 18 | 1.05 | 98 | 119 | 16 | n/a | n/a |
| 3 | 21 | 1.24 | 85 | 103 | 15 | n/a | n/a |
| 6 | 15 | 0.86 | 112 | 136 | 20 | n/a | n/a |
| 7 | 15 | 1.05 | 119 | 141 | 17 | n/a | n/a |
| 8 | 15 | 0.96 | 119 | 134 | 18 | n/a | n/a |
| 9 | 16 | 1.24 | 118 | 141 | 17 | n/a | n/a |
| 13 | 15 | 0.96 | 119 | 132 | 17 | n/a | n/a |
| 18 | 21 | 1.06 | 85 | 97 | 14 | n/a | n/a |

| score | d at 0.5 | d at 1.0 | d at 1.5 | d at 2.0 | d at 3.0 | d at 4.0 |
|---|---|---|---|---|---|---|
| refined | -0.13 (3/5/0 of 8) | -0.27 (4/1/0 of 5) | n/a | n/a | n/a | n/a |
| recommended | -0.02 (3/5/0 of 8) | +0.18 (2/3/0 of 5) | n/a | n/a | n/a | n/a |

(probe better / base better / same)

## f32_i1025: 32 fantasies, 1025 inner points (4 seeds)

- Step 1 (the same state): the same choice as the base run on 3 of 4 seeds, the same group on 4; chosen KG per unit cost, probe over base, median 1.83.
- First step where the probe chose differently: seed 0: 1, seed 3: 2, seed 6: 3, seed 7: 2 (median 2).
- Acquisition time, probe over base over the steps both made: median 11.5 times.

| seed | steps | full evaluations reached | median acquisition s | last step's acquisition s | median NUTS s | peak memory, GiB | hours |
|---|---|---|---|---|---|---|---|
| 0 | 6 | 0.29 | 327 | 335 | 16 | n/a | n/a |
| 3 | 6 | 0.48 | 330 | 339 | 17 | n/a | n/a |
| 6 | 6 | 0.38 | 333 | 338 | 18 | n/a | n/a |
| 7 | 6 | 0.48 | 333 | 343 | 14 | n/a | n/a |

| score | d at 0.5 | d at 1.0 | d at 1.5 | d at 2.0 | d at 3.0 | d at 4.0 |
|---|---|---|---|---|---|---|
| refined | n/a | n/a | n/a | n/a | n/a | n/a |
| recommended | n/a | n/a | n/a | n/a | n/a | n/a |

(probe better / base better / same)

