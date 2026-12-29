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
| round 6 scan controller boards | $580 | $35,577 (over by $577) | bought.csv's note on the canceled order, estimate |
| **the plan as the list has it** | | **$35,577 (over by $577)** | |
| build powder and its hazmat freight (on no list) | $930 | $36,507 (over by $1,507) | PR 517 supply/README.md |
| the open PRs' buys with no line on the list, 'now' or 'soon' (35 lines; the board is its own row above) | $1,506 | $38,013 (over by $3,013) | out/merge-estimate.md |
| prices read Dec 28 against the list's, net, on lines that stay (281 lines read) | $532 | $38,545 (over by $3,545) | out/line-check.csv |
| the no-vendor lines at the price of the seller found for each on Dec 29, net (29 lines that stay; $181 of it is the seller's smallest pack) | $358 | $38,903 (over by $3,903) | out/no-vendor-sellers.md |
| **with what the machine needs and the list lacks** | | **$38,903 (over by $3,903)** | |
| shipping, tax and tariffs on what is left to buy | $869 to $1,738 | $39,772 to $40,641 (over by $4,772 to $5,641) | 3% to 6%, estimate from the Dec 18 orders |

Cuts that a file in the repo already decided, none applied to the list:

| cut | saves | running total, before shipping, tax and tariffs |
|---|---|---|
| list lines the open PRs replace, drop or move to later (28 lines: the CB 154 bench in place of line 102, the two-cylinder header, the IDEC parts PR 506 replaces, the piston stage's cut pieces, the carton buys; out/merge-estimate.md) | $2,937 | $35,966 (over by $966) |
| quantity changes in the same PRs (one argon cylinder, one plug lockout, 3 in. of bar) | $239 | $35,727 (over by $727) |
| chiller: CW-5200 ($747, freight $100) in place of the CW-6000 ($1,395, freight $250): list lines 156-157 and 14; the Dec 19 review: CW-6000 only on Boss's written word that it is the 110 V unit | $798 | $34,929 (under by $71) |
| second Saginaw quarter-turn latch: the Wiegmann box has clamps: line 255 | $28 | $34,901 (under by $99) |
| **all of them** | **$4,002** | **$34,901 (under by $99)** |

With every decided cut: $34,901 before shipping, tax and tariffs (under by $99); $35,650 to $36,399 with them (over by $650 to over by $1,399).

The ablation study (PR 564) offers these on top:

| cut | saves |
|---|---|
| eight of the ten 80/20 30-2565 supports (line 74: 10 at $27.23) | $218 |
| exhaust check valve CB75 and its two fittings (lines 328, 323, 286) | $183 |
| Macor rod for the standoffs, made in aluminum instead (line 113; the study's figure) | $57 |
| screws the study drops (its figure) | $20 |
| **all four** | **$478** |

With those too: $34,422 before shipping, tax and tariffs (under by $578); $35,157 to $35,892 with them (over by $157 to over by $892).

Prices read on Dec 28 on lines the PRs cut differ from the list's by $+320 (not in any total above; most of it is the two-cylinder header).

Buys other reviews call for that no list or plan row carries (in no total above):

| buy | about |
|---|---|
| a low-ripple +-15 V supply for the head in place of the HDR-150-15 pair (PR 653's system review, S9): Bel HCC15-3-AG, 235 in stock at Digi-Key on Dec 28 | $327 against $75: +$250 |
| the percent-range O2 transmitter back on the first order (PR 653's system review, S8; PR 562 moves it to later) | +$554 (PR 562's figure for G6) |
| heartbeat-adapter Pico and its USB lead; a second Pico for the bench list (PR 653's review, P1 and B-7) | +$15 to $20 |
| a two-channel oscilloscope and a current-limited bench supply, if the lab still has neither (PR 653's review, B-7) | not priced |
| Facilities' 208 V circuit (the Dec 19 review: about $1,000, work order in) | whether it counts toward the cap is Sterling's call |

## Each open PR's own headroom (its budget-35k/out/summary.json), against its merge base with PR 294

| branch | headroom under the cap |
|---|---|
| merge base 169c14b | $49.02 |
| PR 506 | $4.38 |
| PR 500 | $71.48 |
| PR 562 | $971.18 |
| PR 517 | $42.60 |
| PR 294 head 499a3a4 | $758.41 |
