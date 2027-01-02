# Edison analysis of part_volumes.csv (outside aerospace)

Task `fe653533-783d-4913-bf4a-a8470f455403`, status success.

I found **no derived-cell mismatch beyond rounding** in the 150 checks I could compute. The three conventional weighted prices for the interbody cage could not be recomputed: its only counted customer row has no conventional prices. The total-row text instead assumes conventional and printed prices are equal. All **193 source-key references** across 34 rows matched the 92-key registry. That checks key existence, not the evidence behind the estimates. (`am_market_audit/audit_tables_and_code.zip`)

### Units reconciliation

| Part | Counted sum − total: low | Mid | High |
|---|---:|---:|---:|
| E1 — H₂-ready burner | 0 | 0 | 0 |
| I1 — Interbody cage | 0 | 0 | 0 |
| E2 — Cooled vane | 0 | 0 | 0 |
| N2 — Irradiation capsule | 0 | 0 | 0 |
| I3 — Patient-specific implant | 0 | 0 | 0 |
| N1 — Debris filter | 0 | 0 | 0 |

### Method-text differences beyond three significant figures

The stated final results agree with the columns at three significant figures, and none of the six `benefit_method` calculations disagrees. The exceptions below appear when I evaluate the arithmetic literally. The five qualification differences come from multiplying the already-rounded intermediate figures in the prose; using the stated mid time and cost and computing monthly benefit from the annual column matches all six values within input rounding. The underlying qualification-thread file was not attached. (`am_market_audit/audit_tables_and_code.zip`)

| Part | Text calculation | Literal result | Table |
|---|---|---:|---:|
| I1 | Mid units before the text’s explicit rounding to 330,000 | 331,974 | 330,000 |
| E1 | 15.0 × 1.26M + 20% × 2.02M | 19,304,000 USD | 19,366,649 USD |
| I1 | 7.8 × 612K + 20% × 628K | 4,899,200 USD | 4,871,117 USD |
| E2 | 17.0 × 2.4M + 20% × 1.45M | 41,090,000 USD | 41,035,656 USD |
| I3 | 7.0 × 281K + 20% × 470K | 2,061,000 USD | 2,071,176 USD |
| N1 | 30.4 × 1.2M + 20% × 3.33M | 37,146,000 USD | 37,090,970 USD |

### Monte Carlo and sensitivity

Values and sensitivity swings are in **millions of USD**. A swing is the change from the low to high input with all other inputs held at mid. (`am_market_audit/audit_tables_and_code.zip`)

| Part | Annual spend P10 / P50 / P90 | Faster qualification P10 / P50 / P90 | Ranks first | Benefit swing | Time swing | Cost swing |
|---|---:|---:|---:|---:|---:|---:|
| E2 | 1,330 / 2,121 / 3,314 | 32.0 / 46.3 / 66.1 | 60.18% | 61.06 | 40.80 | 0.39 |
| N1 | 105 / 162 / 233 | 28.8 / 42.0 / 59.6 | 39.45% | 54.65 | 34.37 | 0.90 |
| E1 | 279 / 436 / 663 | 15.0 / 21.9 / 31.0 | 0.37% | 28.41 | 15.91 | 0.54 |
| I1 | 833 / 1,119 / 1,492 | 3.79 / 5.49 / 7.79 | 0 of 10,000 | 7.12 | 4.58 | 0.17 |
| I3 | 13.9 / 25.5 / 43.9 | 1.62 / 2.34 / 3.29 | 0 of 10,000 | 2.97 | 1.89 | 0.13 |
| N2 | 2.66 / 5.60 / 10.6 | 1.16 / 1.65 / 2.31 | 0 of 10,000 | 2.04 | 1.56 | 0.14 |

**Annual benefit is the largest driver for every part**, followed by qualification time. Units and printed price do not enter the faster-qualification formula. The **N1 annual-benefit estimate** changes the ordering most: varying it from 7.2M to 28.8M USD/yr moves N1 from third to first, the largest rank change in the one-at-a-time tests. (`am_market_audit/audit_tables_and_code.zip`)

[Uncertainty figure](am_market_audit/market_uncertainty.png) · [Detailed tables and reproducible Python code](am_market_audit/audit_tables_and_code.zip)

**Analysis choices**
- I simulated independent triangular draws for total-row units, printed price and benefit, using 0.5× / 1× / 2× mid for benefit. I kept qualification time and cost fixed at the prose mids in the simulation and used their tabulated low and high values for sensitivity.
- I kept the typed prices for spend and savings rather than replacing them with unrounded weighted means. I checked the prose separately so that rounding in the written intermediates would not be mistaken for a table error.
