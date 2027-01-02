# Is pKGFN's lead its count of melt-pool measurements? (written by `audit/count_matched.py`)

pKGFN (a), 48 h runs, against EIFN with `sample_around_best`, 48 seeds, refined recommendation unless
said otherwise. d is a paired difference in log10 regret, pKGFN minus EIFN: mean [95% bootstrap
interval], sign-flip p, seeds on which pKGFN is lower.

## 1. At matched numbers of melt-pool measurements

pKGFN at the first state with n single tracks since the design, against EIFN after n full
evaluations (n melt-pool measurements since the design for both).

| n | pKGFN's spend by then, in full evaluations (median, range) | pKGFN regret x 1e-3 (geometric mean) | EIFN regret x 1e-3 | d, refined | d, C's rule |
|---|---|---|---|---|---|
| 4 | 0.38 (0.38 to 0.58) | 14.18 | 12.27 | +0.06 [-0.09, +0.22], p = 0.433, 22 of 48 lower | +0.31 [+0.21, +0.42], p = 0.000, 7 of 48 lower |
| 8 | 0.77 (0.76 to 0.96) | 12.05 | 9.87 | +0.09 [-0.08, +0.25], p = 0.312, 22 of 48 lower | +0.33 [+0.21, +0.44], p = 0.000, 11 of 48 lower |
| 12 | 1.16 (1.14 to 1.53) | 12.34 | 8.62 | +0.16 [-0.02, +0.34], p = 0.094, 27 of 48 lower | +0.35 [+0.21, +0.48], p = 0.000, 11 of 48 lower |
| 16 | 1.62 (1.53 to 2.09) | 7.30 | 8.88 | -0.09 [-0.24, +0.06], p = 0.276, 24 of 48 lower | +0.36 [+0.23, +0.48], p = 0.000, 8 of 48 lower |
| 20 | 2.05 (1.91 to 2.64) | 9.87 | 6.56 | +0.18 [+0.04, +0.32], p = 0.015, 16 of 48 lower | +0.49 [+0.36, +0.62], p = 0.000, 5 of 48 lower |
| 24 | 2.50 (2.29 to 3.22) | 9.49 | 5.42 | +0.24 [+0.11, +0.38], p = 0.001, 15 of 48 lower | +0.46 [+0.34, +0.58], p = 0.000, 7 of 48 lower |

And the other way round: how many single tracks pKGFN has made when its geometric-mean refined regret
first matches EIFN's at 24 evaluations is not a per-seed quantity, so the table above is the test.

## 2. Scatter around the limit against the count

g is the true keyholing constraint (depth / width - 0.8) at the refined recommendation; n counts the
melt-pool measurements, the 16 of the design included (the mean over seeds for pKGFN).

| budget | arm | n | sd of g | sd x sqrt(n) | mean g (s.e.) |
|---|---|---|---|---|---|
| 2 | pKGFN (a) | 34 | 0.0118 | 0.069 | +0.0070 (0.0017) |
| 2 | EIFN | 18 | 0.0374 | 0.159 | +0.0049 (0.0054) |
| 4 | pKGFN (a) | 51 | 0.0101 | 0.072 | +0.0090 (0.0015) |
| 4 | EIFN | 20 | 0.0251 | 0.112 | +0.0133 (0.0036) |
| 8 | pKGFN (a) | 78 | 0.0127 | 0.112 | +0.0082 (0.0018) |
| 8 | EIFN | 24 | 0.0223 | 0.109 | +0.0069 (0.0032) |
| 12 | pKGFN (a) | 102 | 0.0067 | 0.068 | +0.0046 (0.0010) |
| 12 | EIFN | 28 | 0.0225 | 0.119 | +0.0055 (0.0032) |
| 16 | pKGFN (a) | 126 | 0.0064 | 0.072 | +0.0042 (0.0009) |
| 16 | EIFN | 32 | 0.0166 | 0.094 | +0.0042 (0.0024) |
| 20 | pKGFN (a) | 149 | 0.0058 | 0.071 | +0.0035 (0.0008) |
| 20 | EIFN | 36 | 0.0130 | 0.078 | +0.0044 (0.0019) |
| 24 | pKGFN (a) | 172 | 0.0053 | 0.070 | +0.0026 (0.0008) |
| 24 | EIFN | 40 | 0.0114 | 0.072 | +0.0029 (0.0016) |

A ratio of two standard deviations from 48 seeds each has a standard error of about 15% of itself
(more with heavy tails), so agreement of a scatter ratio with the square root of a count ratio to within
a quarter is what chance allows. Bootstrap intervals of EIFN's sd over pKGFN's:

- budget 8: sd ratio 1.76 [1.15, 3.03]; square root of the count ratio 1.80
- budget 16: sd ratio 2.57 [1.95, 3.33]; square root of the count ratio 1.98
- budget 24: sd ratio 2.14 [1.58, 3.05]; square root of the count ratio 2.07

## 3. Dose and response within pKGFN at the full budget

Single tracks per run at the full budget, the design's 16 included: median 172, range 123 to 220.
Spearman correlation of that count with |g|: +0.04 (p = 0.77); with the refined regret: +0.21 (p = 0.16). A count effect predicts a negative correlation.

Runs at or under the median count: mean |g| 0.0037, geometric-mean regret 2.82e-3 (24 runs); over it: 0.0049, 4.39e-3 (24 runs).
