# Edison analysis of part_volumes.csv

Task `ee8ec8eb-ff4a-4fbc-8f6b-017f58eef964`, status success.

**The spreadsheet formulas check out to the nearest dollar. Four segment sums differ from the totals. In the simulation, P3 fuel nozzle ranks first by faster qualification value in 94.04% of draws.**

[Audit tables and reproducible Python code](market_audit/audit_tables_and_code.zip) · [Uncertainty figure](market_audit/monte_carlo.png)

### 1. Total-row formula checks

| Derived field | Exact matches | Rounding only | Largest absolute difference |
|---|---:|---:|---:|
| Annual spend, low/mid/high | 18/18 | 0 | $0 |
| Annual savings versus conventional | 6/6 | 0 | $0 |
| Value per month earlier | 4/6 | 2 (P4, P5) | $0.50 |
| Faster qualification value | 0/6 | 6 | $0.42 |

### 2. Included-segment reconciliation

Differences are **sum of rows with `counts_in_total = 1` minus the typed total**, in units.

| Part | Low | Mid | High |
|---|---:|---:|---:|
| P1 Injector | 0 | 0 | 0 |
| P2 Tank | 0 | 0 | 0 |
| P3 Fuel nozzle | 0 | 0 | 0 |
| P4 Pylon bracket | +1 | 0 | −44 |
| P5 Kick bracket | 0 | 0 | 0 |
| P6 Horn | −30 | +40 | 0 |

### 3. Written calculations versus typed values

| Part | Field | From the written calculation → typed value | Assessment |
|---|---|---|---|
| P1 | Mid printed price | $52,506 → $50,000 | Coarse approximation; text says “about $50K.” |
| P2 | Low/high units | 95.5 / 596.875 → 75 / 600 | High is rounding. The worked low case uses 75 and matches the cell, but the stated 10% of 955 gives 95.5; the text does not explain the difference. |
| P2 | Annual benefit | $5,161,950 → $5,152,500 | The typed value is reproduced using the text’s rounded $6,900 per tank. |
| P3 | Low/mid/high units | 27,330.975 / 41,958 / 57,798 → 27,000 / 42,000 / 58,000 | Consistent with rounding to thousands. |
| P3 | Low/mid/high conventional price | $1,428.57 / $2,857.14 / $4,285.71 → $1,400 / $2,900 / $4,300 | Rounding to hundreds. |
| P4 | Low/high units | 291 / 1,356 → 290 / 1,400 | Coarser rounding; the segment sums match the written counts. |
| P4 | Mid printed price | $1,954.72 → $1,950 | Rounding. |
| P4 | Mid spend and savings | $1,007,000 and −$53,000 → $1,033,500 and −$79,500 | The text uses **$1,900** in both expressions; using **$1,950** reproduces both typed values. |
| P4 | Annual benefit | $3,077,700 → $3,077,000 | $700 difference; both display as the text’s $3.08M. |
| P5 | Low conventional price | $600 → $500 | The stated 2× rule does not hold at the low end. |
| P6 | Low/mid/high units | 1,170 / 2,440 / 4,880 → 1,200 / 2,400 / 4,900 | Consistent with rounding to hundreds. The spend, savings, and benefit text use 2,400, not 2,440. |

### 4. Monte Carlo and sensitivity

| Part | Spend P10 / P50 / P90 ($M) | Faster qualification value P10 / P50 / P90 ($M) | Ranks first | Low-to-high value swing ($M): benefit / time / cost |
|---|---:|---:|---:|---:|
| P1 Injector | 33.32 / 60.64 / 105.94 | 2.54 / 3.56 / 4.88 | 0.18% | **4.25** / 3.06 / 0.69 |
| P2 Tank | 7.46 / 13.84 / 23.88 | 1.50 / 2.12 / 2.98 | 0.00% | **2.66** / 2.10 / 0.19 |
| P3 Fuel nozzle | 56.93 / 83.52 / 113.65 | 5.97 / 8.00 / 10.67 | 94.04% | **8.47** / 6.30 / 4.30 |
| P4 Pylon bracket | 0.78 / 1.37 / 2.33 | 0.79 / 1.12 / 1.57 | 0.00% | **1.39** / 1.09 / 0.14 |
| P5 Kick bracket | 6.12 / 16.23 / 38.07 | 3.19 / 4.63 / 6.62 | 5.78% | 6.10 / **7.57** / 0.06 |
| P6 Horn | 6.47 / 13.05 / 23.32 | 0.13 / 0.18 / 0.25 | 0.00% | **0.212** / 0.204 / 0.036 |

**The most rank-changing single assumption I tested was P5’s qualification time.** At its 37.2-month geometric midpoint, P5 is second. With all else fixed, it falls to fourth at 16.2 months and rises to first at 85.4 months, overtaking P3 at about 66.2 months. Annual benefit has the largest value swing for the other five parts. Units and printed price have no direct effect on qualification value when benefit is held independent.

**Modeling and audit choices**
- I kept the typed totals unchanged and separated formula checks, segment sums, and discrepancies in the written calculations. This is an internal audit, not a validation of the market estimates or their sources.
- I used 10,000 independent triangular draws (seed 2026), including independence across parts. Benefit used 0.5× / 1× / 2× its typed midpoint. I fixed qualification time and cost at their geometric midpoints in the simulation and varied them only in the one-at-a-time checks. A 0.00% result means no first-place draws were observed.
