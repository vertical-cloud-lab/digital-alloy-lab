# Issue 464 follow-up: a higher-fidelity knowledge gradient for pKGFN (a)

Written by `orc/pkgfn_probe.py`. Base: the full-budget (a) runs (8 fantasies, 257 inner points, chunk 2). Probe: the same seeds from the same state with more fantasies or inner points, chunk 8, a 3 h cap; every probe task died after 2 h 6 min to 2 h 23 min at /nobackup's file quota, so they are read from their logs, with peak memory and hours from sacct (died_dec18.json). Budgets in full evaluations after the 16-point design (1051 each); d is the probe's log10 regret minus the base run's, per seed (negative: the probe did better).

## f32: 32 fantasies, 257 inner points (8 seeds)

- Step 1 (the same state): the same choice as the base run on 5 of 8 seeds, the same group on 6; chosen KG per unit cost, probe over base, median 1.00.
- First step where the probe chose differently: seed 0: 1, seed 3: 2, seed 6: 3, seed 7: 8, seed 8: 2, seed 9: 2, seed 13: 1, seed 18: 1 (median 2).
- Acquisition time, probe over base over the steps both made: median 3.6 times.
- Groups chosen (probe; base over the same cost): calphad 159 (110), energy 177 (167), scan 5 (12), thermal 6 (3), density 0 (1).

| seed | steps | full evaluations reached | median acquisition s | last step's acquisition s | median NUTS s | peak memory, GiB | hours |
|---|---|---|---|---|---|---|---|
| 0 | 46 | 1.74 | 131 | 155 | 16 | 15.9 | 2.10 |
| 3 | 46 | 2.40 | 130 | 169 | 17 | 15.1 | 2.12 |
| 6 | 36 | 1.54 | 153 | 210 | 19 | 11.7 | 2.13 |
| 7 | 38 | 1.73 | 180 | 219 | 16 | 11.7 | 2.12 |
| 8 | 38 | 1.83 | 167 | 222 | 17 | 12.1 | 2.14 |
| 9 | 47 | 3.53 | 122 | 174 | 17 | 19.4 | 2.11 |
| 13 | 49 | 2.78 | 118 | 157 | 17 | 16.5 | 2.10 |
| 18 | 47 | 2.21 | 120 | 166 | 17 | 15.9 | 2.15 |

| score | d at 0.5 | d at 1.0 | d at 1.5 | d at 2.0 | d at 3.0 | d at 4.0 |
|---|---|---|---|---|---|---|
| refined | -0.28 (5/3/0 of 8; sd 0.59) | +0.08 (4/4/0 of 8; sd 0.75) | +0.29 (3/5/0 of 8; sd 0.50) | -0.14 (3/1/0 of 4; sd 0.38) | +0.28 (0/1/0 of 1) | n/a |
| recommended | -0.18 (4/4/0 of 8; sd 0.24) | +0.03 (1/7/0 of 8; sd 0.16) | +0.01 (2/6/0 of 8; sd 0.32) | +0.14 (0/4/0 of 4; sd 0.19) | +0.35 (0/1/0 of 1) | n/a |

(probe better / base better / same of n seeds; sd: the per-seed differences' standard deviation)

## i1025: 8 fantasies, 1025 inner points (8 seeds)

- Step 1 (the same state): the same choice as the base run on 4 of 8 seeds, the same group on 7; chosen KG per unit cost, probe over base, median 1.03.
- First step where the probe chose differently: seed 0: 1, seed 3: 2, seed 6: 1, seed 7: 3, seed 8: 2, seed 9: 1, seed 13: 2, seed 18: 1 (median 2).
- Acquisition time, probe over base over the steps both made: median 3.5 times.
- Groups chosen (probe; base over the same cost): calphad 134 (143), energy 187 (202), scan 25 (11), thermal 6 (3), density 4 (2).

| seed | steps | full evaluations reached | median acquisition s | last step's acquisition s | median NUTS s | peak memory, GiB | hours |
|---|---|---|---|---|---|---|---|
| 0 | 46 | 2.54 | 133 | 168 | 16 | 13.1 | 2.11 |
| 3 | 51 | 2.78 | 111 | 177 | 15 | 16.3 | 2.15 |
| 6 | 46 | 2.59 | 124 | 146 | 18 | 14.2 | 2.10 |
| 7 | 40 | 2.39 | 154 | 194 | 17 | 12.5 | 2.14 |
| 8 | 40 | 2.39 | 156 | 198 | 18 | 13.5 | 2.16 |
| 9 | 40 | 3.15 | 151 | 202 | 17 | 11.8 | 2.15 |
| 13 | 39 | 2.63 | 158 | 198 | 17 | 10.8 | 2.12 |
| 18 | 54 | 2.88 | 109 | 144 | 15 | 14.7 | 2.10 |

| score | d at 0.5 | d at 1.0 | d at 1.5 | d at 2.0 | d at 3.0 | d at 4.0 |
|---|---|---|---|---|---|---|
| refined | -0.13 (3/5/0 of 8; sd 0.81) | -0.19 (6/2/0 of 8; sd 0.49) | +0.01 (4/4/0 of 8; sd 0.55) | -0.01 (3/5/0 of 8; sd 0.29) | -0.73 (1/0/0 of 1) | n/a |
| recommended | -0.02 (3/5/0 of 8; sd 0.24) | +0.09 (4/4/0 of 8; sd 0.23) | -0.00 (4/4/0 of 8; sd 0.21) | +0.09 (4/4/0 of 8; sd 0.25) | +0.00 (0/1/0 of 1) | n/a |

(probe better / base better / same of n seeds; sd: the per-seed differences' standard deviation)

## f32_i1025: 32 fantasies, 1025 inner points (4 seeds)

- Step 1 (the same state): the same choice as the base run on 3 of 4 seeds, the same group on 4; chosen KG per unit cost, probe over base, median 1.83.
- First step where the probe chose differently: seed 0: 1, seed 3: 2, seed 6: 3, seed 7: 2 (median 2).
- Acquisition time, probe over base over the steps both made: median 10.6 times.
- Groups chosen (probe; base over the same cost): calphad 27 (34), energy 38 (35).

| seed | steps | full evaluations reached | median acquisition s | last step's acquisition s | median NUTS s | peak memory, GiB | hours |
|---|---|---|---|---|---|---|---|
| 0 | 19 | 0.96 | 346 | 420 | 16 | 22.2 | 2.28 |
| 3 | 18 | 1.05 | 351 | 421 | 15 | 22.9 | 2.18 |
| 6 | 14 | 0.67 | 533 | 577 | 17 | 19.4 | 2.31 |
| 7 | 14 | 0.96 | 544 | 611 | 15 | 20.3 | 2.38 |

| score | d at 0.5 | d at 1.0 | d at 1.5 | d at 2.0 | d at 3.0 | d at 4.0 |
|---|---|---|---|---|---|---|
| refined | -0.04 (2/2/0 of 4; sd 0.40) | +0.55 (0/1/0 of 1) | n/a | n/a | n/a | n/a |
| recommended | +0.02 (3/1/0 of 4; sd 0.26) | +0.36 (0/1/0 of 1) | n/a | n/a | n/a | n/a |

(probe better / base better / same of n seeds; sd: the per-seed differences' standard deviation)

