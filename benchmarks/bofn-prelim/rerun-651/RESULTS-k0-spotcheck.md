### kappa = 0 spot check: seeds [0, 1, 2, 3] (the seeds where new pKGFN finished)

Tiered screening's ceiling on these seeds (best true objective on its own shortlist): 91.1% (per seed 89.8, 88.9, 90.9, 94.8); 87.3% over all 20 seeds.

| Planner | search | seeds | $25k | $50k | $100k |
|---|---|---|---|---|---|
| pKGFN (picks the stage) | old | 4 | 16.9% ± 8.8 | 20.6% ± 11.6 | 53.4% ± 12.0 |
| pKGFN (picks the stage) | new | 4 | 18.3% ± 5.3 | 37.0% ± 13.0 | 61.4% ± 15.3 |
| pKGFN, any alloy | old | 4 | 63.4% ± 5.8 | 78.1% ± 3.9 | 90.9% ± 1.2 |
| BOFN + powder reuse | old | 4 | 33.9% ± 4.8 | 66.4% ± 9.1 | 80.8% ± 12.5 |
| BOFN + powder reuse | new | 4 | 46.8% ± 12.8 | 60.9% ± 10.2 | 89.8% ± 5.6 |
| BOFN, full pipeline | old | 4 | 45.4% ± 12.5 | 63.5% ± 17.5 | 80.7% ± 15.4 |
| BOFN, full pipeline | new | 4 | 42.9% ± 17.2 | 70.0% ± 7.5 | 99.4% ± 0.2 |
| Standard BO | old | 4 | 28.4% ± 12.7 | 51.7% ± 9.3 | 90.2% ± 4.0 |
| Standard BO | new | 4 | 24.2% ± 10.4 | 48.7% ± 5.4 | 57.4% ± 10.0 |
| Tiered screening | old | 4 | 49.5% ± 8.8 | 60.8% ± 8.0 | 89.5% ± 1.2 |
| Tiered screening | new | 4 | 48.5% ± 5.8 | 51.9% ± 5.4 | 75.2% ± 7.3 |
| Tiered, no powder reuse | new | 4 | 46.8% ± 7.2 | 51.9% ± 5.4 | 70.6% ± 10.2 |
| Random | new | 4 | 18.0% ± 13.3 | 30.6% ± 12.0 | 32.8% ± 10.2 |
| Tiered screening, GP without the 0.25 scale floor | new | 4 | 34.2% ± 10.1 | 53.0% ± 10.2 | 85.1% ± 3.8 |
| Standard BO, GP without the 0.25 scale floor | new | 4 | 25.4% ± 7.0 | 50.5% ± 12.1 | 73.8% ± 8.7 |

All seeds each arm has (stored arms ran 12 seeds, 8 for BOFN + reuse and any-alloy pKGFN):

| Planner | search | seeds | $25k | $50k | $100k |
|---|---|---|---|---|---|
| pKGFN (picks the stage) | old | 12 | 26.5% ± 6.4 | 36.2% ± 8.0 | 57.0% ± 6.9 |
| pKGFN (picks the stage) | new | 4 | 18.3% ± 5.3 | 37.0% ± 13.0 | 61.4% ± 15.3 |
| pKGFN, any alloy | old | 8 | 59.4% ± 5.9 | 80.7% ± 2.7 | 90.9% ± 1.9 |
| BOFN + powder reuse | old | 8 | 46.8% ± 7.3 | 69.0% ± 7.5 | 86.5% ± 6.7 |
| BOFN + powder reuse | new | 4 | 46.8% ± 12.8 | 60.9% ± 10.2 | 89.8% ± 5.6 |
| BOFN, full pipeline | old | 12 | 35.1% ± 7.7 | 62.3% ± 8.4 | 79.2% ± 7.7 |
| BOFN, full pipeline | new | 12 | 43.3% ± 7.7 | 59.9% ± 6.8 | 89.4% ± 4.1 |
| Standard BO | old | 12 | 19.5% ± 5.3 | 33.9% ± 5.9 | 71.2% ± 5.1 |
| Standard BO | new | 4 | 24.2% ± 10.4 | 48.7% ± 5.4 | 57.4% ± 10.0 |
| Tiered screening | old | 12 | 43.3% ± 5.4 | 63.7% ± 4.2 | 85.1% ± 1.5 |
| Tiered screening | new | 12 | 34.7% ± 4.7 | 49.9% ± 5.7 | 63.9% ± 6.8 |
| Tiered, no powder reuse | new | 4 | 46.8% ± 7.2 | 51.9% ± 5.4 | 70.6% ± 10.2 |
| Random | new | 20 | 19.7% ± 5.9 | 25.3% ± 5.6 | 37.0% ± 4.8 |
| Tiered screening, GP without the 0.25 scale floor | new | 12 | 32.4% ± 3.7 | 54.7% ± 4.8 | 75.7% ± 5.4 |
| Standard BO, GP without the 0.25 scale floor | new | 4 | 25.4% ± 7.0 | 50.5% ± 12.1 | 73.8% ± 8.7 |

Matched seeds only:

| Comparison | n | $25k: mean diff (wins/ties/losses, Wilcoxon p) | $50k: mean diff (wins/ties/losses, Wilcoxon p) | $100k: mean diff (wins/ties/losses, Wilcoxon p) |
|---|---|---|---|---|
| pKGFN (picks the stage) (new) − Tiered screening (new) | 4 | -30.2 pts (0/0/4, p = 0.12) | -14.8 pts (1/0/3, p = 0.38) | -13.8 pts (1/0/3, p = 0.38) |
| pKGFN (picks the stage) (old) − Tiered screening (old) | 4 | -32.6 pts (0/0/4, p = 0.12) | -40.2 pts (0/0/4, p = 0.12) | -36.1 pts (0/0/4, p = 0.12) |
| pKGFN (picks the stage) (new) − pKGFN (picks the stage) (old) | 4 | +1.4 pts (2/1/1, p = 0.75) | +16.4 pts (2/1/1, p = 0.75) | +8.0 pts (3/0/1, p = 0.38) |
| Tiered screening (new) − Tiered screening (old) | 4 | -1.0 pts (1/0/3, p = 0.88) | -9.0 pts (1/0/3, p = 0.38) | -14.3 pts (2/0/2, p = 0.62) |
| BOFN + powder reuse (new) − Tiered screening (new) | 4 | -1.7 pts (2/0/2, p = 1) | +9.0 pts (3/0/1, p = 0.62) | +14.6 pts (3/0/1, p = 0.38) |
| BOFN, full pipeline (new) − Tiered screening (new) | 4 | -5.6 pts (2/0/2, p = 0.88) | +18.1 pts (3/0/1, p = 0.25) | +24.2 pts (4/0/0, p = 0.12) |
| Standard BO (new) − Tiered screening (new) | 4 | -24.4 pts (1/0/3, p = 0.38) | -3.1 pts (1/0/3, p = 0.62) | -17.8 pts (0/0/4, p = 0.12) |
| Random (new) − Tiered screening (new) | 4 | -30.5 pts (1/0/3, p = 0.25) | -21.3 pts (1/0/3, p = 0.38) | -42.4 pts (0/0/4, p = 0.12) |
| Random (new) − Tiered screening (old) | 4 | -31.5 pts (1/0/3, p = 0.38) | -30.2 pts (1/0/3, p = 0.38) | -56.7 pts (0/0/4, p = 0.12) |
| pKGFN (picks the stage) (new) − Random (new) | 4 | +0.3 pts (2/1/1, p = 1) | +6.4 pts (2/0/2, p = 1) | +28.6 pts (3/0/1, p = 0.38) |

| Method vs baseline | seeds | level (baseline's $100k mean) | method reaches it at | baseline at | ratio | 90% CI, unpaired (README) | 90% CI, paired | P(ratio ≥ 3), paired | ratio at 55% / 60% / 65% of the optimum |
|---|---|---|---|---|---|---|---|---|---|
| pKGFN (picks the stage) (new) vs Tiered screening (new) | 4 | 75.2% | never | $90.25k | never reaches it | 0.00–1.54× | 0.00–0.00× | 0.00 | 0.6× / 0.7× / — |
| pKGFN (picks the stage) (old) vs Tiered screening (old) | 4 | 89.5% | never | $98.75k | never reaches it | 0.00–0.00× | 0.00–0.00× | 0.00 | — / — / — |
| Tiered screening (new) vs Tiered screening (old) | 4 | 89.5% | never | $98.75k | never reaches it | 0.00–0.00× | 0.00–1.19× | 0.00 | 0.5× / 0.7× / 0.8× |
| BOFN + powder reuse (new) vs Tiered screening (new) | 4 | 75.2% | $79.75k | $90.25k | 1.13× | 0.84–2.17× | 0.00–1.43× | 0.00 | 1.4× / 1.6× / 1.1× |
| BOFN, full pipeline (new) vs Tiered screening (new) | 4 | 75.2% | $50.75k | $90.25k | 1.78× | 1.41–3.06× | 1.64–1.78× | 0.00 | 1.6× / 1.5× / 1.5× |
| Standard BO (new) vs Tiered screening (new) | 4 | 75.2% | never | $90.25k | never reaches it | 0.00–0.93× | 0.00–0.00× | 0.00 | 0.6× / — / — |
| Random (new) vs Tiered screening (new) | 4 | 75.2% | never | $90.25k | never reaches it | 0.00–0.00× | 0.00–0.00× | 0.00 | — / — / — |
| Random (new) vs Tiered screening (old) | 4 | 89.5% | never | $98.75k | never reaches it | 0.00–0.00× | 0.00–0.00× | 0.00 | — / — / — |
| pKGFN (picks the stage) (new) vs Random (new) | 4 | 32.8% | $48.50k | $76.00k | 1.57× | 0.00–5.75× | 0.00–6.08× | 0.12 | base never / base never / — |

Every seed both arms have (full-pipeline BOFN and both screens were also run on seeds beyond 0-3 here, toward the stored 12):

| Comparison | n | $25k: mean diff (wins/ties/losses, Wilcoxon p) | $50k: mean diff (wins/ties/losses, Wilcoxon p) | $100k: mean diff (wins/ties/losses, Wilcoxon p) |
|---|---|---|---|---|
| BOFN, full pipeline (new) − Tiered screening (old) | 12 | -0.0 pts (7/1/4, p = 0.76) | -3.8 pts (5/0/7, p = 0.68) | +4.3 pts (8/0/4, p = 0.38) |
| BOFN, full pipeline (new) − Tiered screening (new) | 12 | +8.6 pts (7/1/4, p = 0.41) | +10.1 pts (8/0/4, p = 0.2) | +25.5 pts (11/0/1, p = 0.0049) |
| BOFN, full pipeline (new) − Tiered screening, GP without the 0.25 scale floor (new) | 12 | +10.8 pts (8/1/3, p = 0.17) | +5.3 pts (8/0/4, p = 0.52) | +13.6 pts (9/0/3, p = 0.027) |
| BOFN, full pipeline (old) − Tiered screening (old) | 12 | -8.2 pts (5/0/7, p = 0.57) | -1.4 pts (6/0/6, p = 0.91) | -5.9 pts (8/0/4, p = 0.73) |
| BOFN, full pipeline (new) − BOFN, full pipeline (old) | 12 | +8.2 pts (6/1/5, p = 0.46) | -2.4 pts (6/0/6, p = 0.97) | +10.2 pts (8/0/4, p = 0.42) |
| Tiered screening, GP without the 0.25 scale floor (new) − Tiered screening (old) | 12 | -10.9 pts (5/1/6, p = 0.12) | -9.0 pts (5/0/7, p = 0.3) | -9.4 pts (7/0/5, p = 0.62) |
| Tiered screening (new) − Tiered screening (old) | 12 | -8.6 pts (3/1/8, p = 0.32) | -13.8 pts (2/0/10, p = 0.027) | -21.3 pts (5/0/7, p = 0.064) |
| BOFN + powder reuse (new) − Tiered screening (old) | 4 | -2.7 pts (2/0/2, p = 0.88) | +0.1 pts (1/0/3, p = 0.88) | +0.3 pts (3/0/1, p = 0.88) |
| Random (new) − Tiered screening (old) | 12 | -20.1 pts (3/1/8, p = 0.24) | -35.9 pts (3/0/9, p = 0.012) | -49.5 pts (0/0/12, p = 0.00049) |
| Random (new) − Tiered screening, GP without the 0.25 scale floor (new) | 12 | -9.2 pts (3/2/7, p = 0.43) | -26.9 pts (3/1/8, p = 0.032) | -40.1 pts (1/0/11, p = 0.0024) |

| Method vs baseline | seeds | level (baseline's $100k mean) | method reaches it at | baseline at | ratio | 90% CI, unpaired (README) | 90% CI, paired | P(ratio ≥ 3), paired | ratio at 55% / 60% / 65% of the optimum |
|---|---|---|---|---|---|---|---|---|---|
| BOFN, full pipeline (new) vs Tiered screening (old) | 12 | 85.1% | $88.50k | $99.25k | 1.12× | 0.00–1.47× | 0.00–1.38× | 0.00 | 0.7× / 0.9× / 1.0× |
| BOFN, full pipeline (new) vs Tiered screening (new) | 12 | 63.9% | $50.75k | $97.50k | 1.92× | 1.16–3.31× | 1.33–2.57× | 0.01 | 1.6× / 1.6× / base never |
| BOFN, full pipeline (new) vs Tiered screening, GP without the 0.25 scale floor (new) | 12 | 75.7% | $76.00k | $98.75k | 1.30× | 1.02–1.95× | 1.17–1.95× | 0.00 | 1.2× / 1.1× / 1.2× |
| BOFN, full pipeline (old) vs Tiered screening (old) | 12 | 85.1% | never | $99.25k | never reaches it | 0.00–1.39× | 0.00–1.38× | 0.00 | 0.7× / 0.9× / 0.9× |
| Tiered screening, GP without the 0.25 scale floor (new) vs Tiered screening (old) | 12 | 85.1% | never | $99.25k | never reaches it | 0.00–0.00× | 0.00–0.00× | 0.00 | 0.6× / 0.8× / 0.8× |
| Tiered screening (new) vs Tiered screening (old) | 12 | 85.1% | never | $99.25k | never reaches it | 0.00–0.00× | 0.00–0.00× | 0.00 | 0.5× / 0.5× / — |
| BOFN + powder reuse (new) vs Tiered screening (old) | 4 | 89.5% | $99.25k | $98.75k | 0.99× | 0.00–1.46× | 0.00–1.38× | 0.00 | 0.7× / 1.1× / 0.8× |
| Random (new) vs Tiered screening (old) | 12 | 85.1% | never | $99.25k | never reaches it | 0.00–0.00× | 0.00–0.00× | 0.00 | — / — / — |
| Random (new) vs Tiered screening, GP without the 0.25 scale floor (new) | 12 | 75.7% | never | $98.75k | never reaches it | 0.00–0.00× | 0.00–0.00× | 0.00 | — / — / — |
