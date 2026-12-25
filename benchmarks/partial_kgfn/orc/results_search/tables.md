# PR 468: random search, and pKGFN with a full candidate search

Written by `orc/search_analyze.py`. Synthetic node functions shaped like the lab's LPBF network, not lab data.

## Random search (48 seeds)

Geometric-mean regret at each budget (full evaluations after the design), with the number of seeds. `full`: 24 uniformly random full evaluations, scored by EIFN's rule; `steps`: uniformly random single steps (a random group that can run, a random eligible parent, random new inputs), scored by pKGFN's rule (`random_lpbf.py`).

**refined**

| arm | 2 | 4 | 8 | 12 | 16 | 20 | 24 |
|---|---|---|---|---|---|---|---|
| Random, whole passes | 0.023 (48) | 0.019 (48) | 0.021 (48) | 0.02 (48) | 0.022 (48) | 0.019 (48) | 0.018 (48) |
| Random, single steps | 0.024 (16) | 0.028 (16) | 0.014 (16) | 0.019 (16) | 0.029 (16) | 0.027 (16) | 0.029 (16) |
| pKGFN (a) | 0.0077 (48) | 0.0082 (48) | 0.0075 (48) | 0.0055 (48) | 0.0047 (48) | 0.0036 (48) | 0.0035 (48) |
| pKGFN (d) | 0.014 (48) | 0.0091 (48) | 0.0069 (48) | 0.0058 (48) | 0.0054 (48) | 0.0055 (48) | 0.0046 (47) |
| EIFN, sample_around_best | 0.013 (48) | 0.012 (48) | 0.0099 (48) | 0.0086 (48) | 0.0089 (48) | 0.0066 (48) | 0.0054 (48) |
| EIFN, C's runs | n/a | n/a | n/a | n/a | n/a | n/a | n/a |

**C's rule**

| arm | 2 | 4 | 8 | 12 | 16 | 20 | 24 |
|---|---|---|---|---|---|---|---|
| Random, whole passes | 0.023 (48) | 0.023 (48) | 0.022 (48) | 0.022 (48) | 0.025 (48) | 0.023 (48) | 0.021 (48) |
| Random, single steps | 0.026 (16) | 0.027 (16) | 0.023 (16) | 0.021 (16) | 0.019 (16) | 0.019 (16) | 0.02 (16) |
| pKGFN (a) | 0.015 (48) | 0.015 (48) | 0.0077 (48) | 0.0047 (48) | 0.0039 (48) | 0.0037 (48) | 0.0035 (48) |
| pKGFN (d) | 0.018 (48) | 0.016 (48) | 0.011 (48) | 0.0062 (48) | 0.0043 (48) | 0.0045 (48) | 0.0037 (47) |
| EIFN, sample_around_best | 0.011 (48) | 0.011 (48) | 0.0088 (48) | 0.0084 (48) | 0.0075 (48) | 0.0054 (48) | 0.0055 (48) |
| EIFN, C's runs | 0.0095 (48) | 0.0087 (48) | 0.006 (48) | 0.0058 (48) | 0.0062 (48) | 0.0068 (48) | 0.0047 (48) |

**Paired against random search (whole passes):** mean log10 regret difference (arm minus random) [95% interval], sign-flip p, and seeds where the arm was lower / seeds compared. Negative favors the arm.

*refined*

| arm − random | 2 | 4 | 8 | 12 | 16 | 20 | 24 |
|---|---|---|---|---|---|---|---|
| pKGFN (a) | -0.47 [-0.64, -0.30], p < 0.001, 39/48 | -0.38 [-0.53, -0.23], p < 0.001, 34/48 | -0.46 [-0.64, -0.27], p < 0.001, 36/48 | -0.56 [-0.74, -0.40], p < 0.001, 39/48 | -0.68 [-0.87, -0.51], p < 0.001, 42/48 | -0.72 [-0.93, -0.53], p < 0.001, 43/48 | -0.70 [-0.88, -0.52], p < 0.001, 40/48 |
| pKGFN (d) | -0.22 [-0.38, -0.04], p 0.02, 30/48 | -0.33 [-0.51, -0.17], p < 0.001, 29/48 | -0.50 [-0.72, -0.29], p < 0.001, 37/48 | -0.55 [-0.74, -0.36], p < 0.001, 38/48 | -0.62 [-0.82, -0.41], p < 0.001, 37/48 | -0.54 [-0.74, -0.34], p < 0.001, 35/48 | -0.60 [-0.81, -0.39], p < 0.001, 38/47 |
| EIFN, sample_around_best | -0.24 [-0.37, -0.10], p 0.002, 34/48 | -0.20 [-0.37, -0.02], p 0.03, 36/48 | -0.34 [-0.51, -0.17], p < 0.001, 33/48 | -0.37 [-0.56, -0.18], p < 0.001, 35/48 | -0.40 [-0.55, -0.25], p < 0.001, 38/48 | -0.47 [-0.62, -0.32], p < 0.001, 39/48 | -0.52 [-0.70, -0.34], p < 0.001, 37/48 |
| EIFN, C's runs | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| Random, single steps | +0.13 [-0.12, +0.36], p 0.34, 4/16 | +0.18 [-0.05, +0.40], p 0.15, 6/16 | -0.06 [-0.42, +0.32], p 0.76, 9/16 | -0.05 [-0.30, +0.19], p 0.73, 9/16 | +0.11 [-0.15, +0.37], p 0.47, 8/16 | +0.05 [-0.19, +0.27], p 0.69, 7/16 | +0.19 [-0.11, +0.47], p 0.24, 7/16 |

*C's rule*

| arm − random | 2 | 4 | 8 | 12 | 16 | 20 | 24 |
|---|---|---|---|---|---|---|---|
| pKGFN (a) | -0.17 [-0.25, -0.10], p < 0.001, 30/48 | -0.18 [-0.26, -0.10], p < 0.001, 34/48 | -0.46 [-0.59, -0.34], p < 0.001, 38/48 | -0.68 [-0.82, -0.53], p < 0.001, 44/48 | -0.80 [-0.94, -0.66], p < 0.001, 46/48 | -0.79 [-0.96, -0.64], p < 0.001, 43/48 | -0.78 [-0.92, -0.65], p < 0.001, 47/48 |
| pKGFN (d) | -0.10 [-0.19, -0.02], p 0.02, 28/48 | -0.15 [-0.23, -0.08], p < 0.001, 32/48 | -0.31 [-0.44, -0.19], p < 0.001, 32/48 | -0.56 [-0.69, -0.43], p < 0.001, 41/48 | -0.76 [-0.93, -0.60], p < 0.001, 41/48 | -0.70 [-0.85, -0.56], p < 0.001, 42/48 | -0.77 [-0.90, -0.63], p < 0.001, 42/47 |
| EIFN, sample_around_best | -0.33 [-0.43, -0.22], p < 0.001, 38/48 | -0.32 [-0.43, -0.22], p < 0.001, 38/48 | -0.40 [-0.53, -0.28], p < 0.001, 39/48 | -0.43 [-0.56, -0.29], p < 0.001, 40/48 | -0.52 [-0.64, -0.40], p < 0.001, 44/48 | -0.62 [-0.77, -0.49], p < 0.001, 46/48 | -0.59 [-0.70, -0.46], p < 0.001, 43/48 |
| EIFN, C's runs | -0.38 [-0.50, -0.27], p < 0.001, 36/48 | -0.42 [-0.57, -0.28], p < 0.001, 36/48 | -0.57 [-0.71, -0.43], p < 0.001, 42/48 | -0.59 [-0.70, -0.46], p < 0.001, 45/48 | -0.60 [-0.71, -0.50], p < 0.001, 46/48 | -0.53 [-0.68, -0.39], p < 0.001, 42/48 | -0.66 [-0.83, -0.51], p < 0.001, 43/48 |
| Random, single steps | +0.04 [-0.07, +0.16], p 0.49, 6/16 | +0.03 [-0.06, +0.13], p 0.53, 5/16 | +0.06 [-0.04, +0.14], p 0.27, 4/16 | -0.03 [-0.14, +0.08], p 0.62, 7/16 | -0.05 [-0.18, +0.09], p 0.54, 8/16 | +0.03 [-0.13, +0.19], p 0.73, 7/16 | -0.03 [-0.15, +0.09], p 0.64, 7/16 |

**Paired against random search (single steps):** mean log10 regret difference (arm minus random) [95% interval], sign-flip p, and seeds where the arm was lower / seeds compared. Negative favors the arm.

*refined*

| arm − random | 2 | 4 | 8 | 12 | 16 | 20 | 24 |
|---|---|---|---|---|---|---|---|
| pKGFN (a) | -0.53 [-0.74, -0.32], p < 0.001, 15/16 | -0.52 [-0.72, -0.33], p < 0.001, 14/16 | -0.17 [-0.52, +0.18], p 0.35, 11/16 | -0.48 [-0.81, -0.17], p 0.01, 13/16 | -0.71 [-0.94, -0.46], p < 0.001, 15/16 | -0.92 [-1.31, -0.58], p < 0.001, 14/16 | -0.94 [-1.24, -0.62], p < 0.001, 15/16 |
| pKGFN (d) | -0.26 [-0.48, -0.05], p 0.04, 10/16 | -0.42 [-0.58, -0.26], p < 0.001, 14/16 | -0.31 [-0.72, +0.14], p 0.19, 12/16 | -0.49 [-0.82, -0.16], p 0.01, 13/16 | -0.77 [-0.92, -0.60], p < 0.001, 16/16 | -0.68 [-0.97, -0.41], p < 0.001, 15/16 | -0.90 [-1.19, -0.62], p < 0.001, 14/15 |
| EIFN, sample_around_best | -0.35 [-0.53, -0.16], p 0.004, 14/16 | -0.32 [-0.55, -0.08], p 0.03, 10/16 | -0.13 [-0.47, +0.24], p 0.51, 10/16 | -0.24 [-0.57, +0.10], p 0.21, 12/16 | -0.39 [-0.58, -0.20], p 0.004, 13/16 | -0.48 [-0.65, -0.31], p < 0.001, 15/16 | -0.73 [-0.94, -0.51], p < 0.001, 15/16 |
| EIFN, C's runs | n/a | n/a | n/a | n/a | n/a | n/a | n/a |

*C's rule*

| arm − random | 2 | 4 | 8 | 12 | 16 | 20 | 24 |
|---|---|---|---|---|---|---|---|
| pKGFN (a) | -0.25 [-0.34, -0.16], p < 0.001, 13/16 | -0.27 [-0.40, -0.15], p < 0.001, 12/16 | -0.45 [-0.64, -0.28], p < 0.001, 14/16 | -0.66 [-0.88, -0.44], p < 0.001, 16/16 | -0.70 [-0.91, -0.50], p < 0.001, 16/16 | -0.66 [-0.87, -0.46], p < 0.001, 15/16 | -0.78 [-0.97, -0.61], p < 0.001, 16/16 |
| pKGFN (d) | -0.16 [-0.27, -0.05], p 0.02, 12/16 | -0.16 [-0.28, -0.05], p 0.02, 12/16 | -0.25 [-0.42, -0.09], p 0.010, 9/16 | -0.48 [-0.69, -0.26], p 0.002, 12/16 | -0.64 [-0.91, -0.37], p < 0.001, 14/16 | -0.64 [-0.84, -0.44], p < 0.001, 15/16 | -0.70 [-0.91, -0.49], p < 0.001, 15/15 |
| EIFN, sample_around_best | -0.49 [-0.63, -0.35], p < 0.001, 15/16 | -0.33 [-0.50, -0.15], p 0.003, 12/16 | -0.46 [-0.63, -0.29], p < 0.001, 14/16 | -0.31 [-0.59, -0.04], p 0.05, 13/16 | -0.34 [-0.52, -0.16], p 0.002, 15/16 | -0.46 [-0.65, -0.28], p < 0.001, 15/16 | -0.54 [-0.73, -0.35], p < 0.001, 15/16 |
| EIFN, C's runs | -0.54 [-0.73, -0.36], p < 0.001, 14/16 | -0.56 [-0.73, -0.40], p < 0.001, 15/16 | -0.46 [-0.77, -0.13], p 0.02, 12/16 | -0.55 [-0.83, -0.29], p 0.002, 14/16 | -0.48 [-0.71, -0.25], p 0.002, 13/16 | -0.49 [-0.77, -0.26], p < 0.001, 13/16 | -0.72 [-1.04, -0.39], p < 0.001, 14/16 |

## The same states under four searches

Each row is a saved state of a stored pKGFN (a) run (the state after step t, rebuilt from its records with its own NUTS seeds; the 16-candidate search reproduces the logged next step). Searches: **16** (the runs' 16 candidates per group), **16+grad** (those refined with L-BFGS-B), **all parents** (every eligible parent at the starting inputs, no gradient step), **full** (both). The chosen group and its knowledge gradient per dollar (×1e-6) under each search; "same" marks the 16-candidate choice.

| seed | step | full evals | compositions | 16 | 16+grad | all parents | full | refined parents | s16 = log | search time |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 21 | 1.0 | 27 | energy 5.74 | energy 7.2 (same) | energy 6.33 (same) | energy 7.2 (same) | best 4 | yes | 4 min |
| 0 | 170 | 11.9 | 69 | scan 0.619 | scan 0.622 (same) | scan 0.671 (same) | scan 0.679 (same) | best 4 | yes | 51 min |
| 0 | 275 | 22.0 | 91 | scan 0.0493 | energy 0.0732 | scan 0.0535 (same) | energy 0.103 | best 2 | yes | 41 min |
| 3 | 17 | 1.0 | 23 | energy 7.21 | calphad 17.3 | energy 7.21 (same) | calphad 17.3 | best 4 | yes | 4 min |
| 3 | 174 | 11.9 | 71 | density 0.375 | density 0.375 (same) | density 0.375 (same) | density 0.375 (same) | best 2 | yes | 27 min |
| 3 | 308 | 21.9 | 125 | energy 0.239 | energy 0.351 (same) | energy 0.239 (same) | energy 0.351 (same) | best 2 | yes | 51 min |
| 6 | 24 | 1.0 | 30 | energy 1.6 | energy 1.97 (same) | energy 1.6 (same) | calphad 2.47 | best 4 | yes | 16 min |
| 6 | 193 | 11.9 | 94 | energy 0.57 | energy 1.38 (same) | energy 0.57 (same) | energy 1.38 (same) | best 2 | yes | 27 min |
| 6 | 315 | 21.9 | 125 | energy 0.457 | energy 0.594 (same) | energy 0.457 (same) | energy 0.594 (same) | best 2 | yes | 60 min |
| 7 (extra) | 292 | 21.9 | 111 | energy 0.159 | energy 0.163 (same) | energy 0.238 (same) | energy 0.292 (same) | best 2 | yes | 59 min |
| 8 (extra) | 279 | 21.8 | 102 | mech 0.135 | calphad 0.16 | mech 0.135 (same) | calphad 0.16 | best 2 | yes | 51 min |

**Per group, over the planned states** (seeds 0, 3 and 6; the extra states of other seeds are in the rows above but not in these medians): the best knowledge gradient per dollar under each search divided by the 16-candidate search's (median and range over the states where the group had candidates and a positive 16-candidate value), and for atomization (powder), how far it was from being chosen: the chosen group's value divided by powder's, under the 16-candidate and the full search (median, range).

| group | 16+grad ÷ 16 | all parents ÷ 16 | full ÷ 16 | states |
|---|---|---|---|---|
| calphad | 2.45 (1.02–12.27) | 1.19 (1.00–4.55) | 2.79 (1.02–12.28) | 9 |
| powder | 1.85 (1.11–3.37) | 1.74 (1.00–3.33) | 3.10 (1.31–6.61) | 7 |
| energy | 1.47 (1.23–8.79) | 1.00 (1.00–3.55) | 1.47 (1.23–12.38) | 9 |
| scan | 1.30 (1.01–3.05) | 1.08 (1.00–7.44) | 1.45 (1.03–7.49) | 9 |
| thermal | 1.25 (1.00–8.59) | 2.31 (1.00–27.22) | 2.67 (1.09–38.92) | 9 |
| density | 1.00 (1.00–1.00) | 1.00 (1.00–1.00) | 1.00 (1.00–1.00) | 1 |
| mech | 1.00 (1.00–1.00) | 1.00 (1.00–1.00) | 1.00 (1.00–1.00) | 3 |

Chosen ÷ powder: 16-candidate search median 97.9 (range 6.59–294, 7 states with a positive powder value); full search median 29.7 (range 7.36–205, 9 states).

Over the 9 planned states, the chosen **group** changed in 2 (16+grad), 0 (all parents) and 3 (full); the chosen **parent or inputs** changed in 8, 3 and 8. In the 2 extra states: group 1, 0 and 1; parent or inputs 2, 1 and 2.

**Out of sample.** Each search maximizes the knowledge gradient under one set of 8 fantasies, so its best value is biased up, more so the more candidates it searched. Re-scored under 8 fresh sets (fresh fantasy normals, window draws and inner points; 64 fantasies in all), each search's best candidate per group, per dollar ×1e-6, mean ± standard error:

| seed | step | group | 16: in sample / fresh | 16+grad | all parents | full |
|---|---|---|---|---|---|---|
| 0 | 21 | calphad | 1.25 / -0.796 ± 0.99 | -0.405 ± 0.92 | 0.0547 ± 0.77 | -0.405 ± 0.92 |
| 0 | 21 | powder | 0.0906 / -0.195 ± 0.1 | -0.0211 ± 0.068 | 0.0659 ± 0.061 | 0.0724 ± 0.053 |
| 0 | 21 | energy | 5.74 / 3.61 ± 0.58 | 4.24 ± 0.95 | 3.44 ± 0.69 | 4.24 ± 0.95 |
| 0 | 21 | scan | 0.873 / -0.144 ± 0.62 | 0.307 ± 0.5 | 0.214 ± 0.56 | 0.492 ± 0.49 |
| 0 | 21 | thermal | 1.11 / 0.893 ± 0.24 | 0.882 ± 0.23 | 1.52 ± 0.15 | 1.84 ± 0.18 |
| 0 | 170 | calphad | 0.0187 / 0.0175 ± 0.021 | 0.104 ± 0.042 | 0.0763 ± 0.034 | 0.104 ± 0.042 |
| 0 | 170 | powder | -0.000884 / -0.000878 ± 0.00092 | -0.000207 ± 0.00052 | -0.00102 ± 0.00061 | -8.98e-05 ± 0.00059 |
| 0 | 170 | energy | 0.057 / 0.0233 ± 0.064 | 0.0668 ± 0.045 | 0.0524 ± 0.057 | 0.0668 ± 0.045 |
| 0 | 170 | scan | 0.619 / -0.497 ± 0.14 | -0.476 ± 0.14 | -0.497 ± 0.15 | -0.473 ± 0.15 |
| 0 | 170 | thermal | 0.0177 / 0.0134 ± 0.004 | 0.0172 ± 0.0048 | 0.0134 ± 0.004 | 0.0261 ± 0.0058 |
| 0 | 170 | density | -0.431 / -0.0443 ± 0.073 | -0.0443 ± 0.073 | -0.0443 ± 0.073 | -0.0443 ± 0.073 |
| 0 | 170 | mech | 0.0181 / 0.0258 ± 0.065 | 0.0258 ± 0.065 | 0.0258 ± 0.065 | 0.0258 ± 0.065 |
| 0 | 275 | calphad | 0.0331 / -0.0407 ± 0.043 | 0.00615 ± 0.021 | -0.0407 ± 0.043 | -0.0101 ± 0.01 |
| 0 | 275 | powder | -0.000146 / -0.000328 ± 0.00036 | 0.00219 ± 0.00056 | -0.000328 ± 0.00036 | 0.00219 ± 0.00056 |
| 0 | 275 | energy | 0.00833 / 0.000215 ± 0.00089 | 0.0216 ± 0.014 | 0.0111 ± 0.011 | 0.0475 ± 0.017 |
| 0 | 275 | scan | 0.0493 / -0.0145 ± 0.014 | 0.0105 ± 0.016 | -0.0092 ± 0.013 | 0.0208 ± 0.021 |
| 0 | 275 | thermal | 0.00858 / 0.0125 ± 0.006 | 0.0113 ± 0.0048 | 0.00896 ± 0.0037 | 0.00442 ± 0.0037 |
| 3 | 17 | calphad | 7.07 / 3.2 ± 1.8 | 6.24 ± 1.2 | 0.932 ± 2.8 | 6.24 ± 1.2 |
| 3 | 17 | powder | 0.0736 / 0.0807 ± 0.028 | -0.224 ± 0.11 | 0.192 ± 0.03 | 0.38 ± 0.038 |
| 3 | 17 | energy | 7.21 / 4.26 ± 2.1 | 4.86 ± 2.5 | 4.26 ± 2.1 | 4.86 ± 2.5 |
| 3 | 17 | scan | 1.85 / -0.555 ± 0.44 | -0.442 ± 0.52 | -0.371 ± 0.51 | -0.523 ± 0.52 |
| 3 | 17 | thermal | 0.226 / -0.416 ± 0.079 | -0.399 ± 0.082 | -0.48 ± 0.11 | -0.48 ± 0.11 |
| 3 | 174 | calphad | 0.0605 / -0.0178 ± 0.021 | -0.0388 ± 0.028 | -0.0513 ± 0.036 | -0.0388 ± 0.028 |
| 3 | 174 | powder | 0.00368 / 0.00235 ± 0.0056 | 0.00806 ± 0.0071 | 0.00212 ± 0.0055 | 0.00816 ± 0.006 |
| 3 | 174 | energy | 0.0259 / 0.0292 ± 0.011 | 0.105 ± 0.036 | 0.0292 ± 0.011 | 0.121 ± 0.04 |
| 3 | 174 | scan | 0.0273 / 0.0234 ± 0.0036 | 0.0774 ± 0.0047 | 0.0106 ± 0.062 | 0.00956 ± 0.062 |
| 3 | 174 | thermal | 0.00104 / -0.00378 ± 0.0035 | 0.000596 ± 0.0025 | -0.0822 ± 0.037 | -0.0567 ± 0.031 |
| 3 | 174 | density | 0.375 / 0.152 ± 0.15 | 0.152 ± 0.15 | 0.152 ± 0.15 | 0.152 ± 0.15 |
| 3 | 174 | mech | -0.129 / -0.103 ± 0.11 | -0.103 ± 0.11 | -0.103 ± 0.11 | -0.103 ± 0.11 |
| 3 | 308 | calphad | 0.00756 / 0.0183 ± 0.017 | 0.0109 ± 0.011 | 0.0193 ± 0.012 | 0.011 ± 0.011 |
| 3 | 308 | powder | 0.0363 / -0.0316 ± 0.011 | -0.0279 ± 0.008 | -0.0275 ± 0.011 | -0.0229 ± 0.0061 |
| 3 | 308 | energy | 0.239 / 0.0203 ± 0.028 | 0.034 ± 0.027 | 0.0203 ± 0.028 | 0.034 ± 0.027 |
| 3 | 308 | scan | 0.174 / -0.0139 ± 0.032 | -0.00558 ± 0.031 | -0.0139 ± 0.032 | 0.00373 ± 0.031 |
| 3 | 308 | thermal | 0.00531 / 0.000962 ± 0.0031 | 0.0144 ± 0.0013 | 0.0376 ± 0.0057 | 0.038 ± 0.0059 |
| 3 | 308 | mech | 0.113 / -0.0388 ± 0.042 | -0.0388 ± 0.042 | -0.0388 ± 0.042 | -0.0388 ± 0.042 |
| 6 | 24 | calphad | 0.424 / -0.0202 ± 0.47 | 2.3 ± 0.79 | 0.085 ± 0.68 | -0.691 ± 2.3 |
| 6 | 24 | powder | 0.00546 / -0.00577 ± 0.02 | 0.0354 ± 0.029 | 0.00804 ± 0.0058 | 0.0354 ± 0.029 |
| 6 | 24 | energy | 1.6 / 2.3 ± 0.33 | 2.52 ± 0.32 | 2.3 ± 0.33 | 2.52 ± 0.32 |
| 6 | 24 | scan | 0.536 / 0.511 ± 0.0082 | 0.5 ± 0.074 | 0.511 ± 0.0082 | 0.834 ± 0.036 |
| 6 | 24 | thermal | 0.0161 / 0.021 ± 0.0032 | 0.0329 ± 0.012 | -0.0396 ± 0.035 | 0.0322 ± 0.024 |
| 6 | 193 | calphad | 0.295 / -0.0169 ± 0.042 | -0.161 ± 0.23 | -0.0169 ± 0.042 | -0.161 ± 0.23 |
| 6 | 193 | powder | 0.00301 / -0.005 ± 0.0034 | -0.00471 ± 0.0034 | -0.0043 ± 0.0024 | -0.00571 ± 0.0035 |
| 6 | 193 | energy | 0.57 / 0.0644 ± 0.045 | 0.453 ± 0.15 | 0.0644 ± 0.045 | 0.453 ± 0.15 |
| 6 | 193 | scan | 0.135 / -0.0795 ± 0.14 | 0.0396 ± 0.095 | -0.0333 ± 0.1 | 0.0396 ± 0.095 |
| 6 | 193 | thermal | 0.0438 / 0.0176 ± 0.0091 | 0.0208 ± 0.0067 | 0.0176 ± 0.0091 | 0.0208 ± 0.0067 |
| 6 | 193 | mech | 0.0255 / -0.063 ± 0.094 | -0.063 ± 0.094 | -0.063 ± 0.094 | -0.063 ± 0.094 |
| 6 | 315 | calphad | 0.0508 / 0.00652 ± 0.0083 | 0.00302 ± 0.0096 | 0.00652 ± 0.0083 | 0.00302 ± 0.0096 |
| 6 | 315 | powder | 0.0411 / 0.0196 ± 0.0072 | 0.0233 ± 0.011 | 0.0196 ± 0.0072 | 0.0233 ± 0.011 |
| 6 | 315 | energy | 0.457 / 0.176 ± 0.084 | 0.263 ± 0.09 | 0.176 ± 0.084 | 0.263 ± 0.09 |
| 6 | 315 | scan | 0.128 / 0.0609 ± 0.028 | 0.209 ± 0.071 | 0.0729 ± 0.03 | 0.209 ± 0.071 |
| 6 | 315 | thermal | 0.044 / -0.0134 ± 0.012 | -0.01 ± 0.013 | -0.0436 ± 0.017 | -0.01 ± 0.013 |
| 6 | 315 | mech | -0.0293 / -0.0284 ± 0.052 | -0.0284 ± 0.052 | -0.0284 ± 0.052 | -0.0284 ± 0.052 |
| 7 (extra) | 292 | calphad | 0.0106 / -0.0194 ± 0.011 | 0.0373 ± 0.022 | -0.0194 ± 0.011 | 0.0373 ± 0.022 |
| 7 (extra) | 292 | powder | 0.0396 / -0.0335 ± 0.017 | -0.0396 ± 0.018 | -0.0335 ± 0.017 | -0.0396 ± 0.018 |
| 7 (extra) | 292 | energy | 0.159 / 0.0257 ± 0.042 | 0.0414 ± 0.052 | 0.0406 ± 0.021 | 0.0273 ± 0.027 |
| 7 (extra) | 292 | scan | 0.0299 / -0.0076 ± 0.0081 | 0.00713 ± 0.0061 | 0.0533 ± 0.0064 | 0.0476 ± 0.0027 |
| 7 (extra) | 292 | thermal | 0.0152 / 0.00838 ± 0.0019 | 0.0117 ± 0.0018 | 0.00912 ± 0.0039 | 0.00912 ± 0.0039 |
| 7 (extra) | 292 | density | -0.0814 / -0.0789 ± 0.0064 | -0.0789 ± 0.0064 | -0.0789 ± 0.0064 | -0.0789 ± 0.0064 |
| 8 (extra) | 279 | calphad | 0.0678 / 0.036 ± 0.34 | -0.0216 ± 0.14 | 0.036 ± 0.34 | -0.0216 ± 0.14 |
| 8 (extra) | 279 | powder | 0.01 / 0.00621 ± 0.0068 | 0.00978 ± 0.0092 | 0.00621 ± 0.0068 | 0.0108 ± 0.0091 |
| 8 (extra) | 279 | energy | -0.000734 / 0.0064 ± 0.0053 | -0.00142 ± 0.0025 | 0.131 ± 0.059 | 0.126 ± 0.058 |
| 8 (extra) | 279 | scan | 0.0112 / 0.000734 ± 0.0032 | 0.00937 ± 0.0016 | 0.000734 ± 0.0032 | 0.00937 ± 0.0016 |
| 8 (extra) | 279 | thermal | 0.00388 / 0.0246 ± 0.011 | 0.0268 ± 0.011 | 0.00497 ± 0.0092 | 0.00266 ± 0.0016 |
| 8 (extra) | 279 | density | -0.00946 / -0.00982 ± 0.002 | -0.00982 ± 0.002 | -0.00982 ± 0.002 | -0.00982 ± 0.002 |
| 8 (extra) | 279 | mech | 0.135 / 0.0555 ± 0.018 | 0.0555 ± 0.018 | 0.0555 ± 0.018 | 0.0555 ± 0.018 |

Per group, over the planned states, each search's best re-scored out of sample, divided by the 16 candidates' best re-scored the same way (median, range, states):

| group | 16+grad ÷ 16 | all parents ÷ 16 | full ÷ 16 |
|---|---|---|---|
| calphad | 1.27 (0.46–5.93, 4) | 1.03 (0.29–4.36, 4) | 1.27 (0.46–5.93, 4) |
| powder | 1.18 (-2.78–3.43, 3) | 1.00 (0.90–2.38, 3) | 3.47 (1.18–4.71, 3) |
| energy | 1.68 (1.10–100.23, 9) | 1.00 (0.95–51.38, 9) | 1.68 (1.10–220.76, 9) |
| scan | 3.31 (0.98–3.44, 3) | 1.00 (0.45–1.20, 3) | 1.63 (0.41–3.44, 3) |
| thermal | 1.23 (0.90–15.01, 6) | 1.00 (-1.89–39.10, 6) | 1.74 (0.35–39.53, 6) |
| density | 1.00 (1.00–1.00, 1) | 1.00 (1.00–1.00, 1) | 1.00 (1.00–1.00, 1) |
| mech | 1.00 (1.00–1.00, 1) | 1.00 (1.00–1.00, 1) | 1.00 (1.00–1.00, 1) |

Out-of-sample value ÷ in-sample value of each search's best (median, range, group-states): s16 0.13 (-3.63–2.42, 47); s16_grad 0.33 (-2.47–2.09, 49); all 0.17 (-2.90–1.43, 48); full 0.33 (-2.47–2.09, 49).

Choosing each search's group by the out-of-sample values instead, the group differs from the 16-candidate search's in 3 (16+grad), 3 (all parents) and 4 (full) of 9 planned states. Chosen ÷ powder out of sample: s16 52.81 (8.96–64.48, 3); s16_grad 15.06 (9.85–71.20, 4); all 52.18 (8.96–285.89, 5); full 20.14 (11.32–71.20, 6).

**Per state, in sample and out of sample.** The group each search would choose by its in-sample values (as a step does), and by the out-of-sample values; and the chosen group's out-of-sample value divided by atomization's ("≤ 0": atomization's out-of-sample value was not positive).

| seed | step | compositions | chosen, 16 → full (in sample) | chosen, 16 → full (out of sample) | chosen ÷ atomization, 16 / full (out of sample) | chosen ÷ atomization, 16 / full (in sample) |
|---|---|---|---|---|---|---|
| 0 | 21 | 27 | energy → energy | energy → energy | ≤ 0 / 58.6 | 63.3 / 21 |
| 0 | 170 | 69 | scan → scan | mech → calphad (changed) | ≤ 0 / ≤ 0 | ≤ 0 / 152 |
| 0 | 275 | 91 | scan → energy (changed) | thermal → energy (changed) | ≤ 0 / 21.7 | ≤ 0 / 29.7 |
| 3 | 17 | 23 | energy → calphad (changed) | energy → calphad (changed) | 52.8 / 16.4 | 97.9 / 35.7 |
| 3 | 174 | 71 | density → density | density → density | 64.5 / 18.6 | 102 / 23.4 |
| 3 | 308 | 125 | energy → energy | energy → thermal (changed) | ≤ 0 / ≤ 0 | 6.59 / 7.36 |
| 6 | 24 | 30 | energy → calphad (changed) | energy → energy | ≤ 0 / 71.2 | 294 / 146 |
| 6 | 193 | 94 | energy → energy | energy → energy | ≤ 0 / ≤ 0 | 189 / 205 |
| 6 | 315 | 125 | energy → energy | energy → energy | 8.96 / 11.3 | 11.1 / 11 |
| 7 (extra) | 292 | 111 | energy → energy | energy → scan (changed) | ≤ 0 / ≤ 0 | 4 / 4.67 |
| 8 (extra) | 279 | 102 | mech → calphad (changed) | mech → energy (changed) | 8.93 / 11.7 | 13.4 / 11.5 |

**Decision rule** (fixed before the middle and late states came in, for the 9 planned states of seeds 0, 3 and 6): the full search changed the chosen group both in sample and out of sample in **2** of 9 states (material if at least 3), and brought atomization within 2 times of the chosen group out of sample in **0** (material if at least 2). The extra states of other seeds, outside the rule: 1 and 0 of 2.

## The cheaper settings against more thorough ones

Each row is a group at a state where both ran: the best knowledge gradient per dollar (×1e-6) of the full search with the settings used above, and with the more thorough settings named in the first column; in sample and re-scored under the same 8 fresh fantasy sets (mean). The chosen group under each.

| check | seed | step | group | used: in sample / fresh | thorough: in sample / fresh | thorough ÷ used, fresh | search time, used / thorough |
|---|---|---|---|---|---|---|---|
| powder_late | 3 | 308 | powder | 0.0477 / -0.0229 | 0.0484 / -0.0222 | n/a | 51 / 51 min |

## How far atomization was from being chosen in the stored runs

pKGFN (a), 48 seeds, the 16-candidate search: at the 7961 steps (of 16883; atomization was chosen at 65) where atomization's best knowledge gradient per dollar was positive and another group was chosen, the chosen group's value divided by atomization's. Steps a resumed run repeated from its log scored only the logged group and drop out.

| budget | steps | median | 10th percentile | 90th percentile | within 1.5× | within 2× | within 3× | within 5× | within 10× |
|---|---|---|---|---|---|---|---|---|---|
| whole run | 7961 | 57× | 6.9× | 609× | 0.5% | 1.3% | 2.8% | 6.6% | 14.7% |
| 0–8 full evaluations | 2888 | 105× | 12.4× | 1055× | 0.2% | 0.6% | 1.2% | 3.0% | 7.5% |
| 8–16 | 2158 | 49× | 7.1× | 483× | 0.4% | 1.0% | 2.6% | 6.7% | 15.3% |
| 16–24 | 2915 | 36× | 5.0× | 309× | 0.9% | 2.2% | 4.4% | 10.2% | 21.4% |

## Whole runs with the full search

pKGFN (a) from the same design, fits and seeds, choosing each step by the full search (every eligible parent scored; the gradient step from the best starts), against the stored run of the same seed (the 16-candidate search). At every step the run also records what the 16-candidate search would have chosen at the same state.

| seed | steps | full evals reached | groups chosen (cal/pow/ene/scan/the/den/mech) | stored run, same budget | steps where the 16-candidate choice differs in group | acquisition per step (full ÷ 16 here) |
|---|---|---|---|---|---|---|
| 0 | 30 | 1.49 | 14/0/14/1/1/0/0 | 13/0/15/0/1/0/0 | 5 of 30 | 303 s (9×) |
| 1 | 30 | 1.06 | 19/0/9/2/0/0/0 | 19/0/11/0/0/0/0 | 3 of 30 | 284 s (9×) |

Compositions screened (CALPHAD steps), atomized, and stopped at CALPHAD, in the full-search run and in the stored run up to the same budget; the 16-candidate search at step 1 (the same state in both) against the stored run's logged step 1; and per group, the median over steps of the best knowledge gradient per dollar from all parents (no gradient) and from the full search, each divided by the 16 candidates'.

- seed 0: screened / atomized / stopped: full search 14 / 0 / 14; stored run 13 / 0 / 13. Step 1, 16 candidates here vs logged: calphad 4.29609e-05 vs calphad 4.29609e-05. Gain over 16 (all parents, full): calphad 1.56, 2.83 (30); powder 1.00, 3.30 (24); energy 1.00, 1.19 (29); scan 1.35, 2.07 (30); thermal 1.00, 1.32 (30); density 1.00, 1.00 (3)
- seed 1: screened / atomized / stopped: full search 19 / 0 / 19; stored run 19 / 0 / 19. Step 1, 16 candidates here vs logged: calphad 0.000136197 vs calphad 0.000136197. Gain over 16 (all parents, full): calphad 1.15, 2.03 (30); powder 1.16, 1.83 (29); energy 1.00, 1.38 (30); scan 1.00, 2.76 (29); thermal 1.07, 3.50 (30)

log10 regret, full search vs the stored run of the same seed, at the budgets reached:

- seed 0, refined: 0: -2.49 vs -2.49; 0.25: -1.89 vs -2.50; 0.5: -2.24 vs -2.03; 0.75: -1.95 vs -2.53; 1.0: -2.17 vs -2.34; 1.25: -2.29 vs -2.24
- seed 0, C's rule: 0: -1.98 vs -1.98; 0.25: -1.69 vs -1.69; 0.5: -1.69 vs -1.98; 0.75: -1.69 vs -1.98; 1.0: -1.78 vs -1.98; 1.25: -1.78 vs -1.98
- seed 1, refined: 0: -1.21 vs -1.21; 0.25: -1.37 vs -1.44; 0.5: -1.49 vs -1.91; 0.75: -1.58 vs -2.38; 1.0: -1.50 vs -2.29
- seed 1, C's rule: 0: -1.09 vs -1.09; 0.25: -1.47 vs -1.57; 0.5: -1.57 vs -1.81; 0.75: -1.78 vs -1.81; 1.0: -1.78 vs -1.78

