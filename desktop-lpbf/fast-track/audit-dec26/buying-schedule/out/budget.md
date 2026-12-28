## The Jan 4 list, added up again

| priority | lines | extended |
|---|---|---|
| D: drop | 5 | $92.98 |
| C: conditional or alternative (in no total) | 15 | $4,374.17 |
| 1 | 70 | $3,128.24 |
| 2 | 13 | $1,377.88 |
| 3 | 141 | $11,230.59 |
| 4 | 160 | $9,834.70 |
| S: from stock, no cost | 10 | $0.00 |
| **to buy (1-4)** | **384** | **$25,571.41** |

67 vendors on the lines to buy; 39 lines ($1,108.40) have no vendor chosen; largest single vendor $2,919.60 (AutomationDirect); P-card limit $3,500 a transaction.
24 of the lines to buy carry an estimated price ($1,124.87 in all), not a vendor's.

## Against the $35,000 cap

| | amount | running total | source |
|---|---|---|---|
| paid or due on delivery through Dec 22 (rounded) | $8,500 | $8,500 (under by $26,500) | budget-35k/bought.csv, rows marked bought |
| the Wiegmann box, ordered Dec 23 | $850 | $9,350 (under by $25,650) | public listings, estimate |
| Jan 4 list, the 384 lines to buy | $25,571 | $34,921 (under by $79) | shop/out/jan4.csv, recomputed |
| two HDR-150-15 supplies (line 11, now needed) | $75 | $34,997 (under by $3) | Digi-Key and Mouser APIs, Dec 28 |
| round 6 scan controller boards | $580 | $35,577 (over by $577) | bought.csv's note on the cancelled order, estimate |
| **the plan as the list has it** | | **$35,577 (over by $577)** | |
| build powder and its hazmat freight (on no list) | $930 | $36,507 (over by $1,507) | PR 517 supply/README.md |
| shipping, tax and tariffs on what is left to buy | $797 to $1,595 | $37,304 to $38,101 (over by $2,304 to $3,101) | 3% to 6%, estimate from the Dec 18 orders |

Cuts that a file in the repo already decided or offered, none applied to the list:

| cut | saves |
|---|---|
| chiller: CW-5200 ($747, freight $100) in place of the CW-6000 ($1,395, freight $250): list lines 156-157 and 14 | $798 |
| second argon cylinder and the two-cylinder header, held for the industrial hygienist (t3.md, PRs 517 and 562): lines 243 (one of two), 322, 329-333 | $680 |
| workbench: the bench already in CB 154, if it passes PR 562's checks: line 102 | $769 |
| isopropyl alcohol: one pint (McMaster 3190K809, $8.74) in place of MSC's carton of 12: line 173 (PR 517) | $130 |
| spent-powder cans: six McMaster 4084T66 ($52.26) in place of Uline's carton of 34: line 398 (PR 517) | $104 |
| piston brackets MK-15a, MK-15b, MK-15d moved to later (PR 562): lines 389, 344 and MK-15d | $179 |
| second Saginaw quarter-turn latch: the Wiegmann box has clamps: line 255 | $28 |
| **all of them** | **$2,688** |

With every cut taken: $33,819 before shipping, tax and tariffs (under the cap by $1,181); $34,616 to $35,414 with them (under by $384 to over by $414).

## Each open PR's own headroom (its budget-35k/out/summary.json), against its merge base with PR 294

| branch | headroom under the cap |
|---|---|
| merge base 169c14b | $49.02 |
| PR 506 | $4.38 |
| PR 500 | $71.48 |
| PR 562 | $971.18 |
| PR 517 | $42.60 |
| PR 294 head 499a3a4 | $758.41 |
