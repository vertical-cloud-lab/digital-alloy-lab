### kappa = 1 (optimum 0.6937)

| Planner | search | n | $25k | $50k | $100k | spend to tiered's $100k level | vs tiered (90% CI) | spend to random's $100k level | vs random (90% CI) |
|---|---|---|---|---|---|---|---|---|---|
| pKGFN (picks the stage) | old | 20 | 62% ± 5 | 70% ± 3 | 84% ± 2 | $26.5k (level 63%; base $99.5k) | 3.8× (2.1–5.7) | $36.5k (level 68%; base $92.8k) | 2.5× (1.1–5.1) |
| pKGFN (picks the stage) | new | 20 | 64% ± 4 | 72% ± 3 | 84% ± 2 | $18.5k (level 58%; base $99.8k) | 5.4× (3.5–11.7) | $37.8k (level 68%; base $92.8k) | 2.5× (1.5–4.4) |
| pKGFN, any alloy | old | 20 | 51% ± 6 | 61% ± 5 | 82% ± 5 | $53.0k (level 63%; base $99.5k) | 1.9× (1.4–3.7) | $57.0k (level 68%; base $92.8k) | 1.6× (1.0–2.0) |
| pKGFN, any alloy | new | 1 | 72% ± 0 | 72% ± 0 | 90% ± 0 | $8.0k (level 58%; base $99.8k) | 12.5× (11.7–12.5) | $16.0k (level 68%; base $92.8k) | 5.8× (1.8–5.8) |
| BOFN + powder reuse | old | 20 | 61% ± 6 | 74% ± 5 | 90% ± 2 | $26.2k (level 63%; base $99.5k) | 3.8× (2.2–5.9) | $38.5k (level 68%; base $92.8k) | 2.4× (1.6–4.5) |
| BOFN + powder reuse | new | 20 | 59% ± 7 | 76% ± 5 | 89% ± 4 | $25.0k (level 58%; base $99.8k) | 4.0× (2.3–7.8) | $40.0k (level 68%; base $92.8k) | 2.3× (1.7–3.7) |
| BOFN, full pipeline | old | 20 | 50% ± 6 | 77% ± 5 | 86% ± 4 | $38.0k (level 63%; base $99.5k) | 2.6× (2.1–3.9) | $42.2k (level 68%; base $92.8k) | 2.2× (1.8–2.7) |
| BOFN, full pipeline | new | 20 | 55% ± 7 | 77% ± 5 | 88% ± 5 | $25.5k (level 58%; base $99.8k) | 3.9× (2.6–8.0) | $38.0k (level 68%; base $92.8k) | 2.4× (1.8–3.6) |
| Standard BO | old | 20 | 48% ± 7 | 63% ± 5 | 84% ± 3 | $46.5k (level 63%; base $99.5k) | 2.1× (1.5–2.9) | $59.0k (level 68%; base $92.8k) | 1.6× (1.2–2.2) |
| Standard BO | new | 20 | 44% ± 7 | 59% ± 6 | 73% ± 6 | $42.2k (level 58%; base $99.8k) | 2.4× (1.2–3.9) | $71.8k (level 68%; base $92.8k) | 1.3× (0.0–2.2) |
| Tiered screening | old | 20 | 46% ± 5 | 56% ± 3 | 63% ± 2 | $99.5k (level 63%; base $99.5k) | — | >$100k (level 68%) | never reaches it |
| Tiered screening | new | 20 | 42% ± 6 | 49% ± 5 | 58% ± 4 | $99.8k (level 58%; base $99.8k) | — | >$100k (level 68%) | never reaches it |
| Tiered, no powder reuse | old | 20 | 45% ± 5 | 52% ± 4 | 57% ± 3 | >$100k (level 63%) | never reaches it | >$100k (level 68%) | never reaches it |
| Tiered, no powder reuse | new | 20 | 41% ± 6 | 48% ± 5 | 59% ± 3 | $86.2k (level 58%; base $99.8k) | 1.2× (0.0–2.1) | >$100k (level 68%) | never reaches it |
| Random | old | 20 | 52% ± 5 | 61% ± 4 | 68% ± 2 | $76.0k (level 63%; base $99.5k) | 1.3× (1.0–3.4) | $92.8k (level 68%; base $92.8k) | — |
| Random | new | 20 | 52% ± 5 | 61% ± 4 | 68% ± 2 | $38.0k (level 58%; base $99.8k) | 2.6× (1.1–11.7) | $92.8k (level 68%; base $92.8k) | — |
| Tiered screening, GP without the 0.25 scale floor | new | 20 | 48% ± 5 | 57% ± 4 | 63% ± 2 | $54.8k (level 58%; base $99.8k) | 1.8× (0.0–4.6) | >$100k (level 68%) | never reaches it |
| Standard BO, GP without the 0.25 scale floor | new | 20 | 53% ± 6 | 65% ± 6 | 80% ± 5 | $33.8k (level 58%; base $99.8k) | 3.0× (1.7–7.8) | $59.0k (level 68%; base $92.8k) | 1.6× (1.0–2.4) |
| Tiered, no reuse, GP without the 0.25 scale floor | new | 3 | 55% ± 8 | 61% ± 3 | 65% ± 1 | $31.8k (level 58%; base $99.8k) | 3.1× (1.3–399.0) | >$100k (level 68%) | never reaches it |

| Method vs baseline | seeds | level (baseline's $100k mean) | method reaches it at | baseline at | ratio | 90% CI, unpaired (README) | 90% CI, paired | P(ratio ≥ 3), paired | ratio at 55% / 60% / 65% of the optimum |
|---|---|---|---|---|---|---|---|---|---|
| pKGFN (picks the stage) (old) vs Tiered screening (old) | 20 | 62.7% | $26.50k | $99.50k | 3.75× | 2.14–5.66× | 2.25–5.61× | 0.76 | 2.4× / 4.0× / base never |
| pKGFN (picks the stage) (new) vs Tiered screening (new) | 20 | 57.6% | $18.50k | $99.75k | 5.39× | 3.54–11.74× | 4.24–7.53× | 0.99 | 5.4× / base never / base never |
| pKGFN (picks the stage) (new) vs Tiered screening (old) | 20 | 62.7% | $21.25k | $99.50k | 4.68× | 2.51–6.32× | 2.82–5.38× | 0.89 | 2.8× / 4.2× / base never |
| BOFN + powder reuse (old) vs Tiered screening (old) | 20 | 62.7% | $26.25k | $99.50k | 3.79× | 2.22–5.94× | 2.58–5.54× | 0.75 | 2.6× / 4.0× / base never |
| BOFN + powder reuse (new) vs Tiered screening (new) | 20 | 57.6% | $25.00k | $99.75k | 3.99× | 2.32–7.82× | 2.70–5.87× | 0.89 | 3.8× / base never / base never |
| pKGFN (picks the stage) (old) vs Random (old) | 20 | 68.4% | $36.50k | $92.75k | 2.54× | 1.12–5.08× | 1.13–4.42× | 0.23 | 1.6× / 2.2× / 2.9× |
| pKGFN (picks the stage) (new) vs Random (new) | 20 | 68.4% | $37.75k | $92.75k | 2.46× | 1.53–4.36× | 1.53–3.95× | 0.32 | 1.9× / 2.4× / 3.3× |
| BOFN + powder reuse (new) vs Random (new) | 20 | 68.4% | $40.00k | $92.75k | 2.32× | 1.68–3.71× | 1.73–3.71× | 0.24 | 1.3× / 1.7× / 2.5× |
| BOFN, full pipeline (new) vs Random (new) | 20 | 68.4% | $38.00k | $92.75k | 2.44× | 1.83–3.64× | 1.74–3.58× | 0.06 | 1.2× / 1.4× / 2.4× |
| Standard BO (new) vs Random (new) | 20 | 68.4% | $71.75k | $92.75k | 1.29× | 0.00–2.20× | 0.00–2.20× | 0.00 | 0.9× / 0.9× / 1.4× |
| pKGFN, any alloy (new) vs Random (new) | 1 | 74.0% | $51.25k | $88.50k | 1.73× | 1.73–1.73× | 1.73–1.73× | 0.00 | 11.1× / 11.1× / 5.5× |
| Random (old) vs Tiered screening (old) | 20 | 62.7% | $76.00k | $99.50k | 1.31× | 1.02–3.37× | 1.05–3.37× | 0.09 | 1.5× / 1.8× / base never |
| Random (new) vs Tiered screening (new) | 20 | 57.6% | $38.00k | $99.75k | 2.62× | 1.08–11.74× | 1.13–11.74× | 0.45 | 2.9× / base never / base never |
| pKGFN (picks the stage) (new) vs Standard BO (new) | 20 | 73.2% | $60.00k | $97.00k | 1.62× | 0.97–4.56× | 0.98–3.50× | 0.10 | 2.1× / 2.6× / 2.4× |
| pKGFN (picks the stage) (new) vs BOFN, full pipeline (new) | 20 | 87.7% | never | $97.00k | never reaches it | 0.00–1.15× | 0.00–1.03× | 0.00 | 1.6× / 1.7× / 1.4× |
| pKGFN (picks the stage) (new) vs Tiered screening, GP without the 0.25 scale floor (new) | 20 | 63.2% | $23.50k | $95.75k | 4.07× | 2.36–6.08× | 2.71–5.89× | 0.88 | 2.6× / 3.4× / base never |
| pKGFN (picks the stage) (new) vs Standard BO, GP without the 0.25 scale floor (new) | 20 | 79.7% | $98.00k | $97.00k | 0.99× | 0.00–2.46× | 0.00–2.14× | 0.00 | 1.9× / 1.9× / 1.7× |
| pKGFN, any alloy (new) vs Tiered screening (new) | 1 | 60.9% | $8.00k | $94.50k | 11.81× | 11.81–11.81× | 11.81–11.81× | 1.00 | 9.7× / 11.8× / base never |

| Comparison | n | $25k: mean diff (wins/ties/losses, Wilcoxon p) | $50k: mean diff (wins/ties/losses, Wilcoxon p) | $100k: mean diff (wins/ties/losses, Wilcoxon p) |
|---|---|---|---|---|
| pKGFN (picks the stage) (new) − Tiered screening (new) | 20 | +22.4 pts (18/2/0, p = 0.0002) | +22.9 pts (18/1/1, p = 0.00029) | +26.3 pts (20/0/0, p = 1.9e-06) |
| BOFN + powder reuse (new) − Tiered screening (new) | 20 | +17.2 pts (16/1/3, p = 0.00046) | +26.8 pts (20/0/0, p = 1.9e-06) | +31.6 pts (20/0/0, p = 1.9e-06) |
| Random (new) − Tiered screening (new) | 20 | +10.6 pts (6/11/3, p = 0.086) | +11.7 pts (11/7/2, p = 0.039) | +10.8 pts (10/6/4, p = 0.019) |
| pKGFN (picks the stage) (new) − Random (new) | 20 | +11.8 pts (14/1/5, p = 0.07) | +11.2 pts (16/1/3, p = 0.0062) | +15.5 pts (20/0/0, p = 1.9e-06) |
| pKGFN (picks the stage) (new) − BOFN, full pipeline (new) | 20 | +9.0 pts (11/0/9, p = 0.15) | -4.8 pts (5/0/15, p = 0.097) | -3.9 pts (5/0/15, p = 0.083) |
| pKGFN (picks the stage) (new) − pKGFN (picks the stage) (old) | 20 | +2.0 pts (10/1/9, p = 0.63) | +2.7 pts (12/1/7, p = 0.38) | +0.0 pts (10/0/10, p = 0.9) |
| Tiered screening (new) − Tiered screening (old) | 20 | -4.5 pts (2/10/8, p = 0.059) | -6.5 pts (3/9/8, p = 0.091) | -5.1 pts (5/9/6, p = 0.25) |
| BOFN + powder reuse (new) − BOFN + powder reuse (old) | 20 | -2.1 pts (13/0/7, p = 0.76) | +2.4 pts (11/0/9, p = 0.93) | -0.8 pts (13/0/7, p = 0.96) |
| BOFN, full pipeline (new) − BOFN, full pipeline (old) | 20 | +4.9 pts (12/1/7, p = 0.14) | +0.3 pts (12/0/8, p = 0.84) | +2.0 pts (15/0/5, p = 0.07) |
| Standard BO (new) − Standard BO (old) | 20 | -4.0 pts (7/3/10, p = 0.27) | -3.7 pts (6/0/14, p = 0.35) | -10.6 pts (6/0/14, p = 0.033) |
| pKGFN, any alloy (new) − pKGFN, any alloy (old) | 1 | +23.5 pts (1/0/0, p = 1) | -2.2 pts (0/0/1, p = 1) | -1.0 pts (0/0/1, p = 1) |
| Tiered, no powder reuse (new) − Tiered, no powder reuse (old) | 20 | -3.5 pts (2/11/7, p = 0.11) | -3.5 pts (4/10/6, p = 0.39) | +1.1 pts (6/8/6, p = 0.75) |
| Tiered screening, GP without the 0.25 scale floor (new) − Tiered screening (new) | 20 | +6.4 pts (8/12/0, p = 0.012) | +8.1 pts (9/8/3, p = 0.028) | +5.6 pts (7/8/5, p = 0.084) |
| Standard BO, GP without the 0.25 scale floor (new) − Standard BO (new) | 20 | +8.2 pts (9/7/4, p = 0.033) | +5.5 pts (8/6/6, p = 0.27) | +6.5 pts (9/5/6, p = 0.28) |
| Tiered, no reuse, GP without the 0.25 scale floor (new) − Tiered, no powder reuse (new) | 3 | +18.7 pts (2/1/0, p = 0.5) | +13.5 pts (2/1/0, p = 0.5) | +7.9 pts (2/1/0, p = 0.5) |
| pKGFN (picks the stage) (new) − Tiered screening, GP without the 0.25 scale floor (new) | 20 | +16.0 pts (17/2/1, p = 0.00063) | +14.8 pts (17/1/2, p = 0.0004) | +20.7 pts (20/0/0, p = 1.9e-06) |

| Planner | decisions | median new / old-list | 10th–90th percentile | share where new > old-list by >1% |
|---|---|---|---|---|
| BOFN, full pipeline | 441 | 1.62× | 1.19–3.74× | 100% |
| BOFN + powder reuse | 559 | 1.77× | 1.22–3.96× | 100% |
| Standard BO | 460 | 1.39× | 1.03–2.53× | 93% |
| Tiered screening | 529 | 1.37× | 1.03–85.56× | 95% |
| Tiered, no powder reuse | 460 | 1.45× | 1.02–38.75× | 95% |

| Planner | stage | steps | discrete inner set gives < 1% of the continuous KG | median continuous / discrete, other steps |
|---|---|---|---|---|
| pKGFN (picks the stage) | A | 1153 | 75% | 4.43× |
| pKGFN (picks the stage) | C | 1490 | 85% | 8.92× |
| pKGFN (picks the stage) | L | 1132 | 34% | 3.68× |
| pKGFN (picks the stage) | T | 1275 | 85% | 10.14× |
| pKGFN, any alloy | A | 71 | 92% | 3.75× |
| pKGFN, any alloy | A+L | 61 | 28% | 4.16× |
| pKGFN, any alloy | A+L_any | 61 | 33% | 4.00× |
| pKGFN, any alloy | A_any | 71 | 92% | 8.11× |
| pKGFN, any alloy | C | 83 | 84% | 3.90× |
| pKGFN, any alloy | L | 61 | 48% | 4.24× |
| pKGFN, any alloy | T | 81 | 86% | 23.62× |

| Planner | search | n | CALPHAD | atomize | print | tensile |
|---|---|---|---|---|---|---|
| pKGFN (picks the stage) | old | 20 | 1.9 | 4.8 | 36.3 | 6.9 |
| pKGFN (picks the stage) | new | 20 | 24.2 | 4.1 | 36.7 | 9.6 |
| pKGFN, any alloy | old | 20 | 19.1 | 22.1 | 25.9 | 6.6 |
| pKGFN, any alloy | new | 1 | 33.0 | 11.0 | 32.0 | 14.0 |
| BOFN + powder reuse | old | 20 | 11.8 | 11.8 | 30.0 | 30.0 |
| BOFN + powder reuse | new | 20 | 13.6 | 13.8 | 29.0 | 29.0 |
| BOFN, full pipeline | old | 20 | 23.0 | 23.0 | 23.0 | 23.0 |
| BOFN, full pipeline | new | 20 | 22.8 | 23.0 | 23.0 | 23.0 |
| Standard BO | old | 20 | 23.0 | 23.0 | 23.0 | 23.0 |
| Standard BO | new | 20 | 21.1 | 23.0 | 23.0 | 23.0 |
| Tiered screening | old | 20 | 224.0 | 13.1 | 28.5 | 28.5 |
| Tiered screening | new | 20 | 224.0 | 16.6 | 26.4 | 26.4 |
| Tiered, no powder reuse | old | 20 | 224.0 | 23.0 | 23.0 | 23.0 |
| Tiered, no powder reuse | new | 20 | 224.0 | 23.0 | 23.0 | 23.0 |
| Random | old | 20 | 23.0 | 23.0 | 23.0 | 23.0 |
| Random | new | 20 | 23.0 | 23.0 | 23.0 | 23.0 |
| Tiered screening, GP without the 0.25 scale floor | new | 20 | 224.0 | 18.6 | 25.4 | 25.4 |
| Standard BO, GP without the 0.25 scale floor | new | 20 | 22.2 | 23.0 | 23.0 | 23.0 |
| Tiered, no reuse, GP without the 0.25 scale floor | new | 3 | 224.0 | 23.0 | 23.0 | 23.0 |

| Seed, step | Spent | Stored search picks | New search picks | Chosen KG per $1k, stored → new | Per stage, new best / stored best (C, A, L, T) | Brute-force grid / new | Nested inner / one-shot |
|---|---|---|---|---|---|---|---|
| 0, 5 | $7.7k | L | L | 0.0079 → 0.0085 (1.08×) | 2.84, 277, 1.08, 1.00 | 0.994 (441 points) | 1.006 |
| 0, 15 | $23.3k | L | C | 0.0030 → 0.0251 (8.44×) | 259, 28.82, 1.18, 1.00 | 0.877 (256 points) | 1.001 |
| 0, 30 | $53.7k | L | L | 0.0028 → 0.0030 (1.07×) | 68.22, 1.54, 1.07, 2.25 | 0.975 (441 points) | 1.003 |
| 1, 5 | $9.0k | T | L | 0.0024 → 0.0025 (1.06×) | 0.73, 1.24, 1.05, 1.00 | 1.124 (441 points) | 1.509 |
| 1, 15 | $21.5k | L | C | 0.0035 → 0.0080 (2.28×) | 158, 4.6e+07, 1.34, 1.48 | 0.861 (256 points) | 1.000 |
| 1, 30 | $56.7k | L | C | 0.0044 → 0.0524 (11.86×) | 3.41, 13.15, 1.00, 802 | 0.878 (256 points) | 1.000 |
| 2, 5 | $9.0k | L | L | 0.0048 → 0.0052 (1.09×) | 8.88, 2.08, 1.09, 1.00 | — | — |
| 2, 15 | $28.4k | L | T | 0.0016 → 0.0228 (14.38×) | 68.25, 3.68, 4.90, 1.26 | — | — |
| 2, 30 | $61.3k | L | C | 0.0037 → 0.0042 (1.16×) | 17.21, 1.20, 0.77, 116 | — | — |
| 3, 5 | $7.7k | C | T | 0.0007 → 0.0331 (46.24×) | 9.77, 7.0e+07, 2.18, 0.99 | — | — |
| 3, 15 | $23.6k | L | C | 0.0011 → 0.0033 (2.87×) | 374, 226, 2.38, 1.58 | — | — |
| 3, 30 | $54.2k | T | T | 0.0021 → 0.0022 (1.00×) | 4.82, 1.89, 10.23, 1.00 | — | — |
| 4, 5 | $7.7k | L | L | 0.0075 → 0.0121 (1.62×) | 0.60, 3.04, 1.62, 1.00 | — | — |
| 4, 15 | $30.2k | L | T | 0.0011 → 0.0051 (4.76×) | 0.30, 1.18, 2.55, 1.17 | — | — |
| 4, 30 | $56.2k | L | C | 0.0029 → 0.0247 (8.45×) | 1.27, 1.85, 1.21, 0.98 | — | — |

15 states. The new pick's KG per dollar is at least the stored pick's on 15 of 15 (median 2.28×, range 1.00–46.2×). The two searches pick a different stage on 10 of 15. Per stage, the new search's best option beats the stored search's best on 49 of 60 comparisons and falls behind on 6 (lowest 0.30×). Brute force on 6 states: the grid beats the new pick on 1 (by up to 12%); the nested inner search agrees with the one-shot inner solution within 1% on 5 and finds more on 1 (up to 51% more).

| Planner | states | brute force beats the run's search (log-EI) | largest gap | run's pick has ≥ 2 settings at a bound | brute-force argmax has ≥ 2 at a bound | GP output scale at the 0.25 floor |
|---|---|---|---|---|---|---|
| Standard BO | 20 | 1 | +0.1485 | 20 | 20 | 16 |
| Tiered screening | 23 | 3 | +0.9114 | 13 | 13 | 22 |
| Tiered screening, GP without the 0.25 scale floor | 23 | 5 | +1.0802 | 6 | 5 | 0 |

| Seed, step | Spent | EI, stored list pick | EI, new pick | EI, best of 1,000,000 random designs | new / stored | new / random best | true objective, stored pick → new pick |
|---|---|---|---|---|---|---|---|
| 0, 5 | $16.8k | 0.0417 | 0.0575 | 0.0465 | 1.38× | 1.24× | 0.195 → 0.187 |
| 0, 15 | $58.9k | 0.00445 | 0.0123 | 0.00454 | 2.76× | 2.71× | 0.226 → 0.376 |
| 1, 5 | $16.8k | 0.0765 | 0.0861 | 0.0819 | 1.12× | 1.05× | -0.062 → -0.046 |
| 1, 15 | $58.9k | 0.0284 | 0.033 | 0.00986 | 1.16× | 3.35× | 0.632 → 0.592 |

| Planner | KG fallback, old (stored search) | KG fallback, new (optimized search) |
|---|---|---|
| pKGFN (picks the stage) | 4/492 purchases (10 seeds) | 0/1491 purchases (20 seeds) |
| pKGFN, any alloy | 0/0 purchases (0 seeds) | 0/83 purchases (1 seeds) |

