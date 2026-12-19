# Cost: the BYU-built recoater against the $35,000 cap

Written by [`../cost.py`](../cost.py) from [`../bom.csv`](../bom.csv) and the base branch's `budget-35k` (commit 8bca4e2b, the Dec 18 purchases). `budget-35k` is unchanged; its cap check passes as it stands. Prices are before tax unless marked; tax is Provo's 7.45 % on card and eBay buys (ME Orders and POs are exempt but take until about Jan 4).

## The BOM

| phase | lines priced | lines still pending | parts | shipping | tax | total |
|---|---:|---:|---:|---:|---:|---:|
| now | 13 | 14 (B08, B10, B11, B12, B14, B17, B18, B19, B20, S01, S02, S03, S04, S06) | $611 | $30 | $46 | **$687** |
| tool | 4 | 1 (T05) | $482 | $0 | $36 | **$518** |
| fallback | 1 | 0 | $62 | $0 | $5 | **$67** |
| later | 2 | 4 (L01, L03, L05, L06) | $311 | $0 | $23 | **$335** |

- **now:** what the January build and tests need, bought on Sterling's card by Mon Dec 21.
- **tool:** the bench tests' indicator and stand, a current sensor and a humidity sensor. The indicator also serves the piston's layer check. The lean set is the iGaging 35-A67-25 ($119.95) on the shop's stand.
- **fallback:** the SFU1204 kit, only if the SFU1610 hasn't shipped by Wed Dec 23.
- **later:** the box version's upgrades (full-metal sensors, PTFE cordsets, Krytox LVP, a stainless braid, a rail-plate thermocouple); the THK high-temperature guides need a quote.

## Against the cap

Today (base branch): **$33,685 now, $1,315 of headroom.** That already counts the used Zaber: $1,270 paid (the $999 stage, $199 shipping and tax) and about $120 of import fee due on delivery.

If the Zaber goes back, eBay refunds the stage and its tax ($1,073). The seller may keep the $199 shipping (eBay's policy allows it when shipping wasn't free). The import fee ($120) doesn't come back, and FT-1 pays the return shipping to Israel ($100-200, estimate). So a return brings back **$873-1,172**, not the $1,390 it cost.

| scenario | now total | headroom | notes |
|---|---:|---:|---|
| Today: the Zaber bought, nothing else | $33,685 | $1,315 | base branch |
| January, both held (BYU parts + the lean tools) | $34,527 | $473 | the overlap: the BYU parts bought Dec 21, the Zaber returnable to about Jan 29 |
| January, both held (BYU parts + the Mitutoyo indicator and stand) | $34,890 | $110 | the same, with the dearer indicator set |
| BYU passes, the Zaber goes back (lean tools) | $33,653 | $1,347 | the low refund ($873) |
| BYU passes, the Zaber goes back (lean tools, full refund) | $33,354 | $1,646 | the high refund ($1,172) |
| BYU fails, the Zaber stays (lean tools) | $34,527 | $473 | the BYU parts are sunk; the CL42T kit, sensors and bearings become the piston's spares |

## Later (outside the cap's `now`)

- The base plan buys the Zaber X-LSM150B-E03 linear stage later as the upgrade (**$3,004**, `plan-rows.csv` B0227): an encoder and 104 mm/s. The BYU stage has both (the CL42T's encoder, 40/104 mm/s), so if it passes, that row goes. Its own later lines add $335 so far (priced lines only; the THK guides need a quote).
- So if the BYU stage passes, `later` ($25,346 today, before tax) drops by about $2,669 plus whatever the THK quote saves against its row.

