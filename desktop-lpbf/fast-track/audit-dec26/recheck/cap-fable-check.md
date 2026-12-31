# The $35,000 math, checked by Fable (Dec 31, 2026, 01:10 to 01:50 UTC)

Asked for in [this comment on PR 669](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/669#issuecomment-8238281161).
I added the plan up from `shop/out/jan4-final.csv` and `budget-35k/bought.csv` with a script of my own
([`cap-fable/readd.py`](cap-fable/readd.py)), then recomputed the figure after the cuts from the lines that are left
([`cap-fable/after.py`](cap-fable/after.py)). Nothing is ordered by this.

## The answer

**The arithmetic is right, with one thing counted twice ($58 to $145), now fixed. With the recommended cuts and the
supplies outside the cap, the plan is $1,004 to $2,431 over**, where the page said $1,062 to $2,576. That is inside
the $1,060 to $2,580 Sterling accepted, or just under it.

**It goes outside that range if no free bench is found:** then it is about $1,900 to $3,560 over.

## What I added up

| | Mine | The page (Dec 30) |
|---|---:|---:|
| Bought (16 rows marked bought): $8,378 paid and $120 due on delivery | $8,498 | $8,498 |
| The Wiegmann box, ordered Dec 23 (an estimate from public listings) | $850 | $850 |
| BUY, 377 lines, quantity times price | $21,312.49 | $21,312 |
| HOLD, 91 of 93 lines (`L019` and `E6-CORD-L615` are alternatives to other lines) | $8,716.39 | $8,716 |
| PICK, 4 lines at estimates | $274.00 | $274 |
| ONLY IF counted in: the CW-5200 ($747), its freight ($100) and the coated window ($905) | $1,752.00 | $1,752 |
| **Before shipping, tax and tariffs** | **$41,402.87** | **$41,403** |
| Shipping: 52 orders that pay it (39 small, 12 heavy, 1 freight), 13 free | $801 to $1,605 | $801 to $1,605 |
| Sales tax, 7.45 % on five card or local carts | $0 to $95 | $0 to $95 |
| Tariff allowance, 10 to 25 % | $252 to $629 on $2,516 | $310 to $774 on $3,096 |
| **All in** | **$42,455 to $43,732** | $42,513 to $43,877 |
| The recommended cuts: bench $769 and $150 to $300 freight, header $474, tall module $531, PVC $150, EHS's items $1,203, Sager $81 | $3,358 to $3,508 | $3,358 to $3,508 |
| Supplies, 25 lines ($4,147), less the $1,203 already in the cuts | $2,944 | $2,944 |
| **With the cuts, supplies outside the cap** | **$36,004 to $37,431** | $36,062 to $37,576 |

Every line's `ext_usd` equals its quantity times its price. No line id is repeated. Every cut's and every supply's line
is in the plan, and no line is in two cuts.

## Wrong, and fixed

1. **The scan board's duties were counted twice.** `A8-A30-round-6` is $580, which is the ledger's figure for the
   canceled order: about $390 of boards and assembly and about $190 of delivered-duty-paid shipping, duties and fees
   (`bought.csv`, row A30). The tariff allowance then added 10 to 25 % of the whole $580. JLCPCB is out of the
   allowance in `shop/jan4-final/cap.json`, and `jan4-cap.md` is rebuilt: $58 less at the low end, $145 less at the
   high end.
2. **"About $3,200 to $4,850 over if the bench and EHS cuts fall through" was too high by $1,203.** EHS's four items
   are supplies. Once supplies are counted outside the cap, a no from EHS raises the spend by $1,203 but not the
   figure against the cap. Only the bench moves it: $769 and its freight. `cap-recheck.md` and decision 1 are
   corrected.
3. **`cap-recheck.md` gave `L011` as $150.** It is 2 at $37.60, so $75. Its "at most $40" was right.

## Left out of the number (not fixed: they are judgment calls, now written on the page)

- **A second order at sellers with held lines.** Shipping is counted once per seller. Fourteen sellers that charge
  shipping have both Jan 4 lines and held lines (McMaster-Carr's 48 lines have 14 order-by dates). A second order at
  each adds about $210 to $435, or $140 to $285 after the cuts.
- **The Saginaw box (`bought.csv` row E1, about $694).** Audit 8 says its cancellation was requested when the
  Wiegmann was ordered. `bought.csv` still shows it as backordered, to be charged when it ships. If the cancellation
  didn't go through, that is $694 more. **Check the Solutions Direct order.**
- **The December Mouser order (row L6, $110).** Not counted as paid. `L011` (the same pair, $75) is on HOLD in the
  plan, so at most $35 is missing.
- **The Wiegmann's $850** is an estimate from public listings, not the price paid.

## The same figure, recomputed from the lines that are left

The page subtracts the cuts and the supplies from the all-in total, so it keeps the shipping and tax of orders that
no longer exist, and it pairs the low total with the highest freight saving. Recomputed from the remaining lines:

| | All in | Over by |
|---|---:|---:|
| With the recommended cuts, supplies outside the cap | $36,113 to $37,159 | $1,113 to $2,159 |
| and a second order at each seller with held lines | $36,251 to $37,444 | $1,251 to $2,444 |
| No free bench (`L102` bought, with its freight) | $37,023 to $38,213 | $2,023 to $3,213 |
| and a second order at each seller with held lines | $37,186 to $38,558 | $2,186 to $3,558 |

So whichever way it is counted, the figure with the cuts is between $1,000 and $2,450 over.

## Checked, and right as it is

- **Nothing bought is bought again.** The plan re-buys no `bought.csv` row. The two near misses are already flagged:
  `A8-A30-round-6` (decision 7) and `L011`.
- **`L091`** (port plate S) has no price, but `L240` carries its $203.
- **The X-USBDC at $110** (row M1e): the row's note still says "about $50", but the $110 is from Sterling's mail of
  Dec 22.
- **The 37 dropped lines** ($3,118) each name what replaced them. The 12 stock lines are hook-up wire, a shelf and
  blanks made from stock.
- **Part numbers on two lines:** each pair is a separate use. Three might share a purchase, about $100 in all (I
  didn't check the cut lengths):
  Unistrut P1000 (`L089` uses 300 mm of a 10 ft length, and `L242` is another 10 ft length), one cable gland (`L276`,
  where `L194` is a pack of five) and `C3-PTEST`'s tee (also on `L225`).
- **The 39 ONLY IF lines outside the plan** come to $10,402, as the page says.

## How sure

High on the arithmetic: two scripts written apart agree to the dollar. The range itself rests on assumptions I didn't
test: the shipping classes ($9 to $15 a small order, $25 to $60 a heavy one), the 10 to 25 % tariff allowance on
Digi-Key's flagged lines, and the prices that are estimates (the Wiegmann, the scan board and the four PICK lines).
