# Composition effect: tables

Written by `analyze.py` from `out/summary.json`. Regrets are x 1e-3, on the noiseless objective, with the 8
process inputs re-optimized for each powder. Seeds 0-47 use the stored runs' 16-point Sobol design.

## Regret floors

| level | packing | coupling | f* | best of a seed's 16 design powders: median [range], geometric mean | any design powder: median, 90th pct | random powder: median, 90th pct | random powders outside the window's reach (regret > 60e-3) |
|---|---|---|---|---|---|---|---|
| none | 0.0 | 0.0 | 0.72821 | 0.13 [0.02, 0.37], 0.12 | 0.71, 1.19 | 0.73, 1.19 | 0.0% |
| weak | 0.1 | 2.4 | 0.72578 | 3.87 [1.84, 5.79], 3.57 | 7.64, 10.67 | 7.77, 10.46 | 0.0% |
| medium | 0.3 | 2.4 | 0.72643 | 8.33 [4.23, 11.89], 7.65 | 14.98, 18.81 | 15.10, 18.58 | 0.0% |
| strong | 0.5 | 2.4 | 0.72705 | 13.76 [5.08, 19.89], 12.23 | 23.91, 52.53 | 24.08, 50.70 | 5.8% |

For scale, the stored runs on today's problem end at geometric-mean regrets of 3.5 (pKGFN (a)), 5.5 (EIFN, reuse only), 5.4 (EIFN, new powder) after 24 full evaluations.

## A random powder's regret, split

Composition part: the regret of the best powder its composition can make. Atomization part: the rest.

| level | total: median, 90th pct | composition part: median, 90th pct | atomization part: median, 90th pct | composition's share of the mean |
|---|---|---|---|---|
| none | 0.73, 1.19 | 0.01, 0.03 | 0.71, 1.17 | 2% |
| weak | 7.77, 10.46 | 6.02, 6.66 | 1.84, 4.67 | 71% |
| medium | 15.10, 18.58 | 12.79, 13.65 | 2.47, 6.16 | 80% |
| strong | 24.08, 50.70 | 21.38, 22.39 | 4.10, 28.90 | 65% |

## The value of a composition against its phase fraction

Regret x 1e-3 of the best powder a composition can make. The phase fraction is 1 at the CALPHAD center
(0.7, 0.2, 0.1) and falls as exp(-8 d^2) with the distance d from it. The atomization search is
accurate to about 0.05e-3, so the small values in the `none` column are search error.

| phase fraction | none | weak | medium | strong |
|---|---|---|---|---|
| 0.00 | 0.01 | 6.70 | 13.70 | 22.45 |
| 0.05 | 0.04 | 6.47 | 13.39 | 22.09 |
| 0.10 | 0.01 | 6.24 | 13.08 | 21.73 |
| 0.15 | 0.01 | 6.01 | 12.78 | 21.37 |
| 0.20 | 0.01 | 5.79 | 12.47 | 21.01 |
| 0.25 | 0.01 | 5.57 | 12.17 | 20.66 |
| 0.30 | 0.01 | 5.35 | 11.87 | 20.30 |
| 0.35 | 0.01 | 5.13 | 11.58 | 19.95 |
| 0.40 | 0.01 | 4.91 | 11.28 | 19.59 |
| 0.45 | 0.01 | 4.69 | 10.98 | 19.21 |
| 0.50 | 0.01 | 4.47 | 10.66 | 18.82 |
| 0.55 | 0.01 | 4.25 | 10.34 | 18.37 |
| 0.60 | 0.04 | 4.02 | 10.00 | 17.83 |
| 0.65 | 0.01 | 3.77 | 9.59 | 17.15 |
| 0.70 | 0.00 | 3.49 | 9.07 | 16.24 |
| 0.75 | 0.00 | 3.18 | 8.39 | 14.98 |
| 0.80 | 0.00 | 2.79 | 7.49 | 13.23 |
| 0.85 | 0.00 | 2.32 | 6.28 | 10.83 |
| 0.90 | 0.00 | 1.73 | 4.67 | 7.86 |
| 0.95 | 0.00 | 0.97 | 2.58 | 4.22 |
| 1.00 | 0.00 | 0.00 | 0.00 | 0.00 |

## Sobol indices of the objective over the 13-input box

First-order and total indices of each input group, with 95% bootstrap intervals (2^14 base rows, 2^16 for the powder value, which is read off a grid).

| level | composition first | composition total | atomization first | atomization total | process first | process total |
|---|---|---|---|---|---|---|
| none | 0.000 [-0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.001] | 0.000 [0.000, 0.000] | 0.998 [0.919, 1.088] | 1.002 [0.942, 1.065] |
| weak | 0.006 [0.003, 0.010] | 0.035 [0.028, 0.043] | 0.014 [0.009, 0.020] | 0.074 [0.062, 0.087] | 0.903 [0.825, 0.998] | 0.994 [0.923, 1.066] |
| medium | 0.009 [0.006, 0.013] | 0.052 [0.041, 0.064] | 0.015 [0.009, 0.021] | 0.078 [0.065, 0.092] | 0.889 [0.808, 0.987] | 0.993 [0.921, 1.067] |
| strong | 0.011 [0.007, 0.015] | 0.066 [0.052, 0.082] | 0.015 [0.009, 0.022] | 0.080 [0.068, 0.095] | 0.878 [0.794, 0.978] | 0.992 [0.919, 1.066] |

## Sobol indices of plain yield strength over the 13-input box

First-order and total indices of each input group, with 95% bootstrap intervals (2^14 base rows, 2^16 for the powder value, which is read off a grid).

| level | composition first | composition total | atomization first | atomization total | process first | process total |
|---|---|---|---|---|---|---|
| none | 0.000 [-0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [-0.000, 0.000] | 0.000 [0.000, 0.000] | 1.001 [0.975, 1.032] | 1.000 [0.979, 1.025] |
| weak | 0.010 [0.007, 0.012] | 0.013 [0.012, 0.013] | 0.014 [0.011, 0.017] | 0.017 [0.017, 0.018] | 0.972 [0.953, 0.994] | 0.975 [0.958, 0.995] |
| medium | 0.021 [0.018, 0.025] | 0.025 [0.024, 0.026] | 0.014 [0.011, 0.016] | 0.016 [0.016, 0.017] | 0.960 [0.943, 0.980] | 0.964 [0.948, 0.982] |
| strong | 0.040 [0.035, 0.046] | 0.046 [0.043, 0.048] | 0.013 [0.010, 0.015] | 0.016 [0.015, 0.016] | 0.939 [0.920, 0.960] | 0.945 [0.928, 0.961] |

## Sobol indices of the best-process value over the 5 powder inputs

First-order and total indices of each input group, with 95% bootstrap intervals (2^14 base rows, 2^16 for the powder value, which is read off a grid).

| level | composition first | composition total | atomization first | atomization total |
|---|---|---|---|---|
| none | 0.002 [0.000, 0.004] | 0.031 [0.031, 0.031] | 0.969 [0.959, 0.981] | 0.997 [0.988, 1.006] |
| weak | 0.293 [0.284, 0.301] | 0.331 [0.325, 0.337] | 0.669 [0.657, 0.680] | 0.707 [0.698, 0.716] |
| medium | 0.446 [0.431, 0.458] | 0.475 [0.464, 0.483] | 0.526 [0.513, 0.542] | 0.554 [0.543, 0.564] |
| strong | 0.178 [0.172, 0.184] | 0.253 [0.246, 0.259] | 0.747 [0.732, 0.761] | 0.821 [0.809, 0.832] |
