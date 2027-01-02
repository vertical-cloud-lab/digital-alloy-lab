# Random search on item C's headline score (LPBF network, 48 seeds)

Written by `audit/random_anchor.py`. Geometric-mean regret (x 1e-3) of the best evaluated point by its
noiseless value, after the 16-point design and n more evaluations. Random search adds n scrambled
Sobol points; it needs no model on this score.

| arm | 0 | 4 | 8 | 12 | 16 | 20 | 24 |
|---|---|---|---|---|---|---|---|
| random search | 58.3 | 51.8 | 45.8 | 38.7 | 35.0 | 29.8 | 28.3 |
| EIFN, SAAS (a) | 58.3 | 5.9 | 3.9 | 3.2 | 2.8 | 2.3 | 2.0 |
| EIFN, median model (d) | 58.3 | 7.8 | 6.3 | 5.2 | 4.1 | 3.5 | 3.1 |
| EIFN, MAP (pre-0.12 priors) | 58.3 | 19.7 | 17.6 | 14.2 | 11.8 | 11.1 | 9.8 |
