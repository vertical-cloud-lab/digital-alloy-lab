# Random search on the Manu problem (the first sessions of issue 343)

Written by `audit/random_anchor_manu.py`. Geometric-mean regret of the best evaluated point (the
problem is noiseless, so this is also what random search would recommend), regrets floored at 1e-6
as published. Random search adds n scrambled Sobol points to the seed's 8-point design.

| arm | seeds | at the design | 8 more | 16 more | 24 more (cost 2240) |
|---|---|---|---|---|---|
| random search | 48 | 4.08e-01 | 3.21e-01 | 2.65e-01 | 2.52e-01 |
| Manu: EIFN, SAAS (a), default starts | 48 | 4.08e-01 | 1.45e-02 | 5.35e-04 | 2.85e-05 |
| Manu: EIFN, SAAS (a), local starts | 48 | 4.08e-01 | 6.88e-03 | 1.07e-04 | 2.97e-05 |
| Manu: EIFN, median model (d) | 48 | 4.08e-01 | 1.29e-02 | 3.30e-04 | 2.88e-05 |
| Manu: EIFN, MAP (pre-0.12 priors) | 48 | 4.08e-01 | 5.11e-03 | 1.48e-04 | 2.87e-05 |
| 20-input Manu: EIFN, SAAS (a) | 24 | 4.05e-01 | 4.39e-02 | 9.94e-03 | 6.89e-04 |
| 20-input Manu: EIFN, median model (d) | 24 | 4.05e-01 | 4.44e-02 | 7.01e-03 | 6.67e-04 |
| 20-input Manu: EIFN, MAP (pre-0.12 priors) | 24 | 4.05e-01 | 7.72e-02 | 1.91e-02 | 5.51e-03 |

pKGFN's refined recommendation at cost 2240 (`pkgfn_rec`), for comparison:

- Manu, pKGFN SAAS (a): 3.57e-04 (48 seeds)
- Manu, pKGFN median model (d): 3.84e-04 (48 seeds)
- Manu, pKGFN MAP (pre-0.12 priors): 6.26e-04 (48 seeds)
- 20-input Manu, pKGFN SAAS (a): 3.54e-04 (24 seeds)
- 20-input Manu, pKGFN median model (d): 4.10e-04 (24 seeds)
- 20-input Manu, pKGFN MAP (pre-0.12 priors): 5.58e-03 (24 seeds)
