# Cost: the BYU-built recoater against the $35,000 cap

Written by [`../cost.py`](../cost.py) from [`../bom.csv`](../bom.csv) and the base branch's `budget-35k` (commit 83b7c326). `budget-35k` is unchanged; its cap check passes as it stands. Prices are before tax unless marked; tax is Provo's 7.45 % on card and eBay buys (ME Orders and POs are exempt but take until about Jan 4).

## The BOM

| phase | lines priced | lines still pending | parts | shipping | tax | total |
|---|---:|---:|---:|---:|---:|---:|
| now | 27 | 0 | $1,374 | $85 | $102 | **$1,561** |
| tool | 5 | 0 | $509 | $0 | $38 | **$547** |
| fallback | 1 | 0 | $62 | $0 | $5 | **$67** |
| later | 4 | 2 (L01, L03) | $413 | $0 | $31 | **$444** |

- **now:** what the January build and tests need, bought on Sterling's card by Mon Dec 21.
- **tool:** the bench tests' indicator and stand, a current sensor and a humidity sensor. The indicator also serves the piston's layer check. The lean set is the iGaging 35-A67-25 ($119.95) on the shop's stand, plus the two sensors (T2 and T3 only). The Zaber's own T0 and T1 need only the indicator.
- **fallback:** the SFU1204 kit, only if the SFU1610 hasn't shipped by Wed Dec 23.
- **later:** the box version's upgrades (full-metal sensors, PTFE cordsets, Krytox LVP, a stainless braid, a rail-plate thermocouple); the THK high-temperature guides need a quote.

## Against the cap

Today (base branch): **$34,213 now, $787 of headroom.** That already counts the used Zaber: $1,270 paid (the $999 stage, $199 shipping and tax) and about $120 of import fee due on delivery. The base branch's Dec 19 review expects the fee nearer $150 (Zaber's 15 %, estimate), which would take about $30 more off every row's headroom below.

If the Zaber goes back, eBay refunds the stage and its tax ($1,073). The seller may keep the $199 shipping (eBay's policy allows it when shipping wasn't free). The import fee ($120) doesn't come back, and FT-1 pays the return shipping to Israel ($100-200, estimate). So a return brings back **$873-1,172**, not the $1,390 it cost.

| scenario | now total | headroom | notes |
|---|---:|---:|---|
| Today: the Zaber bought, nothing else | $34,213 | $787 | base branch |
| The Zaber only, with the indicator for its own T0 and T1 (iGaging, on the shop's stand) | $34,342 | $658 | the used stage has no encoder, so T1 is its acceptance test before the window closes, whichever way FT-1 goes |
| January, both held (BYU parts + the lean tools) | $35,930 | -$930 | the overlap: the BYU parts bought Dec 21, the Zaber returnable to about Jan 29 |
| January, both held (BYU parts + the Mitutoyo indicator and stand) | $36,293 | -$1,293 | the same, with the more expensive indicator set |
| January, both held, with every remedy below (lean tools) | $35,432 | -$432 | the remedies are estimates, so this is the margin they would buy, not a promise |
| BYU passes, the Zaber goes back (lean tools) | $35,056 | -$56 | the low refund ($873) |
| BYU passes, the Zaber goes back (lean tools, full refund) | $34,757 | $243 | the high refund ($1,172) |
| BYU fails, the Zaber stays (lean tools) | $35,930 | -$930 | the BYU parts are spent; the CL42T kit, sensors and bearings become the piston's spares |

So the brief's "about $1,300 of headroom" after a return doesn't hold. The BYU parts cost $1,561 and a return brings back $873-1,172, so a pass and a return leave -$56 to $243 of headroom. Holding both through January is $930 over the cap with the lean tools, and stays over if the BYU stage fails. Every remedy below together takes off about $498, which leaves January $432 over: the rest would have to come out of the base plan's now list.

### Remedies for January's overlap (Sterling's choice; none is in `bom.csv`)

| remedy | saves | basis |
|---|---:|---|
| Brass compression fittings and copper tube for the purge branch: metal, so allowed inside; the sweep stays | $123 | B20 at about $90 with the same valve (estimate, not read) |
| (Or) vent the pocket instead of sweeping it: a 5 mm gap under the back cover, no purge branch or Ø12 wall hole. The buoyant model gives 3.7-4.4 min to 1000 ppm against T3's 3.94 min mark, set by the top cover's lips, so it may fail T3 | $220 (not in the total) | B20, all of it, so $97 more than the brass branch; `out/purge_model.md`, the vent, buoyant |
| Take the 6061 from the shop's own stock, if it has it (ask Ronnie) | $130 | S04, all of it |
| A one-piece beam coupling, all metal, in place of the bellows | $109 | B06 at about $50 (estimate, not read) |
| Screws, washers and nuts from the shop's stock | $43 | B21 (itself an estimate) |
| SMT's all-440C S6000ZZ bearings | $35 | B07 at $18.34 each (search snippet, reads 9-alt) |
| 3/8 in. 416 sheet (1323T202), with MK-41 redrawn at 9 mm | $24 | S01 at $192.06 (read) |
| Order the parts that can wait through ME Orders on Jan 4 (tax exempt; in hand about Jan 6-11, before the Jan 12 assembly). The stock, the eBay screw kit (its journals set the end plates' drawing), the GT2 drive (VXB ships in 5-10 business days) and the seat's magnets, balls, pins, grease and ground braid (the seat check is Fri Jan 8) still go on the card on Dec 21 | $33 | the tax on B02, B03, B04, B05, B06, B07, B08, B09, B11, B17, B18, B19, B20, B21 |
| **All of them (the brass branch, not venting)** | **$498** | against $930 over |

## The whole machine: now plus later

`now` is on the card with tax; `later` is the base plan's later hardware ($25,346, before tax), bought through ME Orders. The base plan buys the Zaber X-LSM150B-E03 linear stage later as the upgrade (**$3,004**, `plan-rows.csv` B0227) for an encoder and 104 mm/s, which the BYU stage has. The BYU stage's own later lines add $413 before tax (priced lines only: the THK guides and the PTFE cordsets need quotes).

| route | now | headroom | later | now + later | against A |
|---|---:|---:|---:|---:|---:|
| A. Base plan: the Zaber now and kept, the X-LSM150B later | $34,342 | $658 | $25,346 | $59,688 | $0 |
| B. The Zaber now and kept; the BYU stage built after first coupons, in place of the X-LSM150B | $34,342 | $658 | $24,239 | $58,581 | -$1,108 |
| C. The BYU stage in January passes; the Zaber goes back (low refund) | $35,056 | -$56 | $22,755 | $57,812 | -$1,877 |
| C'. The same, full refund | $34,757 | $243 | $22,755 | $57,513 | -$2,176 |
| D. The BYU stage in January fails; the Zaber stays, the X-LSM150B later | $35,930 | -$930 | $25,346 | $61,276 | +$1,588 |

- **B** leaves January's cap as it is and still replaces the X-LSM150B, but it keeps the Zaber, so its $873-1,172 refund is forgone.
- **C** saves the most, but January's overlap stays over the cap even with every remedy, so it needs about $432 from the base plan's now list as well as a pass.
- **D** is C's downside. The parts aren't wasted: a stage that fails a January test can still be fixed and become B's later upgrade.

