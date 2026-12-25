# Where the recommendations sit relative to the true keyholing limit (48 seeds)

Written by `audit/boundary_margin.py`. g is the file's keyholing constraint on the noiseless network at
each run's refined recommendation; g > 0 violates the window, and the regret grows by 0.87 per unit of g
above 0 and 0.13 per unit below. Energy observations: width and depth measurements the arm's models
have at that budget (median over seeds).

| arm | budget | mean g (standard error) | sd of g | mean of abs(g) | g > 0 | energy observations | balling or lack-of-fusion violated |
|---|---|---|---|---|---|---|---|
| pKGFN (a) | 8 | +0.0082 (0.0018) | 0.0127 | 0.0105 | 38 of 48 | 78 | 0 |
| pKGFN (a) | 16 | +0.0042 (0.0009) | 0.0064 | 0.0059 | 32 of 48 | 126 | 0 |
| pKGFN (a) | 24 | +0.0026 (0.0008) | 0.0053 | 0.0043 | 36 of 48 | 172 | 0 |
| pKGFN (d) | 8 | +0.0107 (0.0025) | 0.0176 | 0.0132 | 40 of 48 | 83 | 0 |
| pKGFN (d) | 16 | +0.0060 (0.0012) | 0.0085 | 0.0075 | 35 of 48 | 136 | 0 |
| pKGFN (d) | 24 | +0.0051 (0.0008) | 0.0057 | 0.0058 | 41 of 48 | 186 | 0 |
| EIFN, sample_around_best | 8 | +0.0069 (0.0032) | 0.0223 | 0.0177 | 31 of 48 | 24 | 0 |
| EIFN, sample_around_best | 16 | +0.0042 (0.0024) | 0.0166 | 0.0143 | 31 of 48 | 32 | 0 |
| EIFN, sample_around_best | 24 | +0.0029 (0.0016) | 0.0114 | 0.0093 | 27 of 48 | 40 | 0 |

- Budget 8: EIFN's scatter is 1.76 times pKGFN (a)'s; the square root of the ratio of their energy observations is 1.81.
- Budget 16: EIFN's scatter is 2.57 times pKGFN (a)'s; the square root of the ratio of their energy observations is 1.98.
- Budget 24: EIFN's scatter is 2.14 times pKGFN (a)'s; the square root of the ratio of their energy observations is 2.07.
