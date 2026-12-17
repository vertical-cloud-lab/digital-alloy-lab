# CST notes: cost, lead time and schedule (issue 560)

## Inconsistencies
- Zaber stages: `shop/break-plan.md:80` and `:136` still route the new Zaber stages (about $6,000 with C5's 48 V supply) through a requisition, first coupons Thu Feb 4. `budget-35k/README.md:17-27` and `adds.csv` A17/A07-A16 now buy a used X-LSM150A on eBay ($999 + $199 + about $120 import) and a BYU-built screw piston. The break plan has not been re-run for that. Current for cost: the budget. The schedule is stale.
- Chilled water: the break plan (`break-plan.md:357,380`) lists Facilities' chilled-water tie-in as a critical-path gate; the budget substitutes a CW-6000DN chiller on a dedicated 20 A circuit (decisions.csv L10w). The circuit stays a Facilities item, the tie-in does not.
- `budget-35k/README.md:47`: "about $59,500 in bom-full's shop route" vs `summary.json` full_machine 58,297 vs 62,054 before; different bases, each stated.
- Chiller freight A21 ($200) is counted in `now` (plan-rows.csv) but order-now.md marks the row `wait`.
- Chiller L10p1 and 20 A circuit, circuit B watts and the CW-5200 sizing are other areas' items.

## Open PRs
- PR 562: now 34,746 -> 33,812 (headroom 254 -> 1,188); later 24,531 -> 25,390; contingency 4,906 -> 5,675; T3 second cylinder and header (G2b) move to later; the CB 154 bench replaces the $769 workbench. Not merged: current on main is 34,746.
- PR 563: adds a returns column and `shop/returns.md`; no totals change. Laser own-store terms: buyer pays $300-600 freight, 10% change-of-mind fee; window closes Jan 27 - Feb 4.
- PR 545 -> 548 (Jacob): in person Dec 17-22, remote to Jan 5; from Jan 6 about 4 h a week (4 h a day at best). No date moves; 548 is current.
- PR 517: order rows (gas monitoring, HEPA, powder, ordering gaps): changes bom-full; not re-totaled here.
- PR 504 (shop programs) and 564 (ablation): no cost or date numbers read.

## Sources re-read
- Recomputed `now` from `budget-35k/out/plan-rows.csv`: 30,020.01 + 3,745.33 = 33,765.34; + 410.16 shipping + 570.77 tax = 34,746.27 (matches). Tax base 7,661 = card and eBay lines less untaxed adds. Plan sums: base 62,212 = now 35,871 + later 24,531 + dropped 1,810 (PC 1,010, outside EDM 800).
- Not in the total: BYU shop time 9,461 (labor, by rule), contingency (none), powder, gas beyond G2 rental and first fill, tax if it applies to ME Orders (the all-taxed case is 36,691).
- Zaber X-VSR20A page (WebFetch Dec 17): $3,025, lead 1-5 days. Matches parts.csv.
- BYU rules via `shop/byu_orders.py` (P-card $3,500; PO about 10 days; 350 EB receiving), read as cited there.

## Blocked
- eBay 358291508540 (scan head), 257294464067 (used Zaber), the OCO listing 366864369774: 403; check price, availability and returns line.
- Cloudray CW-6000DN page: 429 this run; check stock, ship-from and freight.
- McMaster 5572N116, Digi-Key, Mouser, Amazon (AI-agent notice).

## Most consequential
1. Nilfisk nameplate and Nilfisk's OK for AlSi10Mg: fail = +$3,190 against $254 headroom (+$2,936 over); PR 562 narrows to about +$1,750 over.
2. Xometry MK-24-S with the bore ($257, Dec 12, not re-quoted): a drop of the bore means $350-1,250 for an outside EDM; the high end breaks the cap.
3. Used Zaber on eBay ($1,318 all in) and the BYU-built piston: the schedule's stage lead depends on them, and the break plan still shows a requisition.
4. EHS's OK for a second cylinder: no = T3 bed to later (about $1,500 off now), first bars slip.
5. Chiller (Cloudray): not in stock, possible China ship, no 30-day return over $1,000: S2 full power slips by weeks if it ships from China.
6. 4 h per person per day from Jan 6 and 350 EB closure: at the closed scenario, in-stock arrivals wait to Jan 4; first tracks Jan 14-15 have 1-3 days of margin.

## Cheap measurements
- Day 0: read the Nilfisk's nameplate (minutes, $0). Phone Cloudray for ship-from and date. Ask Xometry to re-quote MK-24-S with the bore callouts. Ask OCO for 30 days from first power.
- Day 1: confirm with the ME office whether it places orders Dec 21-23 and Dec 28-30.

## Design facts
- Cap $35,000 hardware, labor excluded. Card $3,500 per transaction (goods bound $3,201). Tax 7.45% on card and eBay.
- Card lines: laser $2,399.99 (+$300 shipping), scan head $1,286.29, RTC4 $400, lens $539.99, trace O2 $650, beam dump $376.
- Break: BYU holidays Dec 24-25, Dec 31 - Jan 1, MLK Jan 18; classes start Jan 6; shops closed Dec 18 - Jan 5. Machine cap 7 h a day (5.5 Tue). First tracks about Jan 14, first coupons about Feb 4 (Zaber path).
