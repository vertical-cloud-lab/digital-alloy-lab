# Bill changes for B, K and C (issue 445)

Purchases only, as PR 436 counts them (BYU time is not counted). Each scenario is the same for B, K and C: every line named is in all three bills. Negative is saved. Written by [`rescreen.py`](../rescreen.py).

| Scenario | Change, low / expected / high | B after (from $34,847) | K after ($34,034) | C after ($36,947) |
|---|---|---:|---:|---:|
| high-temp inside the box: print PPS-CF pieces inside the box with a reflective skin, where R2 was the deciding reason; the filament dried on the H2D's own bed (Bambu's drying guide), not annealed | +$81 / +$130 / +$180 | $34,977 | $34,164 | $37,077 |
| high-temp, annealed in a bought oven: as above, and annealed (Bambu's TDS: PPS-CF 180-220 C for 6-12 h), in an oven bought for it | +$381 / +$630 / +$880 | $35,477 | $34,664 | $37,577 |
| ordinary prints outside the box: not high-temperature: PC or PETG on the H2D where nothing is hot, lit or in powder | −$76 / −$55 / −$34 | $34,792 | $33,979 | $36,892 |
| coupon test now: the coupons in the README, so a test decides the close calls before anything is committed | +$235 / +$306 / +$377 | $35,153 | $34,340 | $37,253 |

| Scenario | Line | What | Low | High | Source |
|---|---|---|---:|---:|---|
| high-temp inside the box | RC-B | part of the BYU-built recoater stage's $40 of bracket stock (motor plate, idler block) printed instead (the carriage adapter stays metal: it sets the blade) | −$25.00 | −$10.00 | estimate; ../../../pareto/byu-built/research/stage_parts.csv group A1 prices the brackets at $40 |
| high-temp inside the box | new | PPS-CF filament, one 0.75 kg spool (Bambu Lab) | +$77.99 | +$129.99 | Bambu Lab US store, 2026-12-15: $77.99 on sale, $129.99 typical, for 0.75 kg (https://us.store.bambulab.com/products/pps-cf) |
| high-temp inside the box | new | aluminum foil tape and a can of high-temperature white paint | +$20.00 | +$45.00 | estimate |
| high-temp inside the box | new | M3 heat-set inserts (100) | +$8.00 | +$15.00 | estimate |
| high-temp, annealed in a bought oven | RC-B | bracket stock printed instead (as above) | −$25.00 | −$10.00 | estimate |
| high-temp, annealed in a bought oven | new | PPS-CF filament, one 0.75 kg spool (Bambu Lab) | +$77.99 | +$129.99 | Bambu Lab US store, 2026-12-15: $77.99 on sale, $129.99 typical, for 0.75 kg (https://us.store.bambulab.com/products/pps-cf) |
| high-temp, annealed in a bought oven | new | aluminum foil tape and a can of high-temperature white paint | +$20.00 | +$45.00 | estimate |
| high-temp, annealed in a bought oven | new | M3 heat-set inserts (100) | +$8.00 | +$15.00 | estimate |
| high-temp, annealed in a bought oven | new | a small forced-air lab oven to 250 C for annealing: none in the inventory | +$300.00 | +$700.00 | estimate; ../../../pareto/byu-built/inventory.csv lists no oven |
| ordinary prints outside the box | B4 | laser chocks printed in PC instead of cut 6061 angle (they only stop the chassis sliding) | −$80.00 | −$40.00 | the bill's B4 line |
| ordinary prints outside the box | new | PC filament for them (~150 g of a 1 kg spool) | +$3.60 | +$6.00 | Bambu Lab US store, 2026-12-15: $23.99 on sale, $39.99 typical, for 1 kg (https://us.store.bambulab.com/products/pc-filament); 0.15 of a spool |
| coupon test now | new | PPS-CF filament, one 0.75 kg spool (PC and PETG assumed on hand; inventory.csv lists no filament) | +$77.99 | +$129.99 | Bambu Lab US store, 2026-12-15: $77.99 on sale, $129.99 typical, for 0.75 kg (https://us.store.bambulab.com/products/pps-cf) |
| coupon test now | new | PPS-GF20 filament (gray and glass-filled, to test whether a lighter PPS absorbs less), one 0.5 kg spool | +$67.50 | +$67.50 | Prusa, 2026-12-15: $67.50 for 0.5 kg (https://www.prusa3d.com/product/polymaker-fiberon-pps-gf20-grey-500g/) |
| coupon test now | new | aluminum foil tape, high-temperature white paint, M3 heat-set inserts | +$30.00 | +$60.00 | estimate |
| coupon test now | new | a solar power meter (to set a halogen lamp to 1-4 suns, 0.1-0.4 W/cm2) and four type K thermocouples | +$40.00 | +$80.00 | estimate |
| coupon test now | new | a 500 W halogen work light | +$20.00 | +$40.00 | estimate |
