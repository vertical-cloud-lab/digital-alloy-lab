# pKGFN against EIFN at equal cost on Manu (PR 381's committed runs, 48 seeds, cost 2240)

Written by `audit/manu_pkgfn_vs_eifn.py`. Geometric-mean final regret:

- pKGFN (a), q = 1: refined recommendation 3.57e-04 (its published score); best final-node value it observed 5.50e-02 (a median of 15 final-node evaluations a run)
- EIFN (a), q = 1, best evaluated point: default starts 2.85e-05, local starts 2.97e-05

d = log10 regret (pKGFN, the better of its two scores per seed) - log10 regret (EIFN), paired by seed:

| against | d [95% bootstrap interval] | pKGFN better on | EIFN's regret is lower by |
|---|---|---|---|
| EIFN, default starts | +1.10 [+0.84, +1.34] | 8 of 48 | 12.5x |
| EIFN, local starts | +1.08 [+0.72, +1.40] | 9 of 48 | 12.0x |
