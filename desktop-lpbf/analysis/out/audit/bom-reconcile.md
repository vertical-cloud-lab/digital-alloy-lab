# One BOM: `bom.csv` against the lists that roll up into it (`analysis/audit/bom_reconcile.py`)

`bom.csv` has 71 lines and totals **$123,499.31 – $196,221.21** ($123,499 – $196,221). 4 lines are an option at qty 0 and not in the total: P3, P4, T5, T6.

**Everything agrees.**

## Each roll-up list against its line

| List | Line | Rule | List says (USD) | bom.csv says (USD) | Result | What |
|---|---|---|---|---|---|---|
| fasteners.csv | FX | equal | 368.95 – 368.95 | 368.95 – 368.95 | agree | 28 part numbers, 354 pieces |
| monitoring-bom.csv | T4 | equal | 9,618.42 – 13,651.74 | 9,618.42 – 13,651.74 | agree | steps 0-6 new ($10,045.71-14,079.03) less M0-17 and M5-01 ($427.29), which T2 counts |
| monitoring-bom.csv | T5 | equal | 11,735.82 – 19,694.47 | 11,735.82 – 19,694.47 | agree | low: step 7 with the used camera + route A; high: step 7 new + route B ($8,058.97); qty 0, so not in the total |
| electrical-bom.csv | C1 | equal | 125.00 – 6,065.00 | 125.00 – 6,065.00 | agree |  |
| electrical-bom.csv | C3 | equal | 337.00 – 400.00 | 337.00 – 400.00 | agree |  |
| electrical-bom.csv | C4 | equal | 404.71 – 553.33 | 404.71 – 553.33 | agree |  |
| electrical-bom.csv | C5 | equal | 1,092.50 – 1,092.50 | 1,092.50 – 1,092.50 | agree |  |
| electrical-bom.csv | C6 | equal | 794.90 – 794.90 | 794.90 – 794.90 | agree |  |
| electrical-bom.csv | S1 | equal | 2,376.01 – 2,376.01 | 2,376.01 – 2,376.01 | agree |  |
| electrical-bom.csv | S2 | equal | 389.24 – 389.24 | 389.24 – 389.24 | agree |  |
| electrical-bom.csv | S3 | equal | 276.58 – 276.58 | 276.58 – 276.58 | agree |  |
| electrical-bom.csv | S4 | equal | 373.40 – 473.40 | 373.40 – 473.40 | agree |  |
| electrical-bom.csv | H1 | equal | 4,753.58 – 5,773.58 | 4,753.58 – 5,773.58 | agree |  |
| electrical-bom.csv | H2 | equal | 750.09 – 750.09 | 750.09 – 750.09 | agree |  |
| electrical-bom.csv | A1 | equal | 1,567.82 – 2,056.00 | 1,567.82 – 2,056.00 | agree |  |
| electrical-bom.csv | A3 | equal | 1,139.43 – 1,289.43 | 1,139.43 – 1,289.43 | agree |  |
| electrical-bom.csv | E1 | equal | 914.00 – 914.00 | 914.00 – 914.00 | agree |  |
| electrical-bom.csv | E2 | equal | 124.00 – 124.00 | 124.00 – 124.00 | agree |  |
| electrical-bom.csv | E3 | equal | 517.00 – 517.00 | 517.00 – 517.00 | agree |  |
| electrical-bom.csv | E4 | equal | 190.16 – 190.16 | 190.16 – 190.16 | agree |  |
| electrical-bom.csv | E5 | equal | 0.00 – 1,462.99 | 0.00 – 1,462.99 | agree |  |
| optics-bom.csv | L4 | equal | 2,007.50 – 2,507.50 | 2,007.50 – 2,507.50 | agree | shutter O3 + commissioning dump O4 |
| optics-bom.csv | L5 | high | 12,000.00 – 12,000.00 | 6,493.83 – 12,000.00 | agree | SCANLAB basiCube 20; the low end is the Thorlabs QS20XY-Y1 with its supply (since D8; it was a Sino-Galvo head) |
| optics-bom.csv | L6 | low | 1,255.84 – 1,255.84 | 1,255.84 – 2,500.00 | agree | Thorlabs FTH160-1064 and two windows; the high end is an industrial fused-silica lens |
| optics-bom.csv | L7 | equal | 635.00 – 635.00 | 635.00 – 635.00 | agree | chamber window O11 |
| optics-bom.csv | M6 | equal | 234.26 – 254.26 | 234.26 – 254.26 | agree | camera, filter and wedge (the in-chamber LED bar and its $20-60 left this line 2026-12-09, decisions.md item 7) |
| optics-bom.csv | S5 | high | 411.95 – 411.95 | 195.00 – 411.95 | agree | Thorlabs LW1P1/M; the low end is the Laser Safety Industries acrylic |
| optics-bom.csv | S6 | equal | 434.94 – 434.94 | 434.94 – 434.94 | agree | two pairs of LG1 eyewear |
| optics-bom.csv | T1 | equal | 2,785.00 – 2,785.00 | 2,785.00 – 2,785.00 | agree | power head O14 with its stand and readout |
| optics-bom.csv | T2 | equal | 1,681.93 – 2,031.93 | 1,681.93 – 2,031.93 | agree | coaxial photodiode and its optics |
| optics-bom.csv | T3 | equal | 810.63 – 890.63 | 810.63 – 890.63 | agree | calibration kit O24-O26 |
| optics-bom.csv | A2 | part | 4,866.00 – 5,082.00 | 8,092.66 – 8,308.66 | agree | cover slides; liners and the vacuum are priced in options-mcmaster.csv and safety-parts.csv |
| optics-bom.csv | F5 | part | 177.43 – 360.00 | 973.47 – 1,256.04 | agree | shims and field-stop inserts; the bridge stock is in audit-prices.csv |

Rules: *equal*, the line is the list's sum; *equal+extra*, the list's sum plus an amount the list does not carry (named under What); *low* or *high*, the list is that end of the line and the other end is an alternative named in `bom.csv`; *part*, the list is part of the line and must not exceed it.

## The total, wherever a note quotes it

| File | Where | It says | Result |
|---|---|---|---|
| README.md | §6's total line | $123,499 – $196,221 | agree |
| completeness-audit.md | the generated part's first line | $123,499 – $196,221 | agree |
| completeness-audit.md | the generated part's total | $123,499 – $196,221 | agree |
| completeness-audit.md | the head's dated total | $123,499 – $196,221 | agree |
| cost-scenarios.md | the cost scenarios' base | $123,499 – $196,221 | agree |
| decisions.md | the decisions list's base | $123,499 – $196,221 | agree |
