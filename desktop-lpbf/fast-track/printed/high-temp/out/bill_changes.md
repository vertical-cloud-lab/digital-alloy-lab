# Bill changes for B, K and C (issue 445)

Purchases only, as PR 436 counts them (BYU time is not counted). Each scenario is the same for B, K and C: every line named is in all three bills. Negative is saved. Written by [`rescreen.py`](../rescreen.py).

| Scenario | Change, low / expected / high | B after (from $34,847) | K after ($34,034) | C after ($36,947) |
|---|---|---:|---:|---:|
| high-temp inside the box: print PPS-CF pieces inside the box with a reflective skin, where R2 was the deciding reason | $+363 / $+616 / $+870 | $35,464 | $34,650 | $37,564 |
| high-temp, oven borrowed: as above, with an oven borrowed from another BYU lab | $+63 / $+116 / $+170 | $34,964 | $34,150 | $37,064 |
| ordinary prints outside the box: not high-temperature: PC or PETG on the H2D where nothing is hot, lit or in powder | $-76 / $-54 / $-32 | $34,793 | $33,980 | $36,893 |
| coupon test now: the coupons in the README, so a test decides the close calls before anything is committed | $+200 / $+300 / $+400 | $35,147 | $34,334 | $37,247 |

| Scenario | Line | What | Low | High | Source |
|---|---|---|---:|---:|---|
| high-temp inside the box | RC-B | part of the BYU-built recoater stage's $40 of bracket stock (motor plate, idler block) printed instead (the carriage adapter stays metal: it sets the blade) | -25.00 | -10.00 | estimate; ../../../pareto/byu-built/research/stage_parts.csv group A1 prices the brackets at $40 |
| high-temp inside the box | new | PPS-CF filament, one spool (Bambu Lab) | +60.00 | +120.00 | estimate |
| high-temp inside the box | new | aluminum foil tape and a can of high-temperature white paint | +20.00 | +45.00 | estimate |
| high-temp inside the box | new | M3 heat-set inserts (100) | +8.00 | +15.00 | estimate |
| high-temp inside the box | new | a small lab oven for drying PPS-CF (100-140 C) and annealing it (130 C, 6 h): none in the inventory | +300.00 | +700.00 | estimate; ../../../pareto/byu-built/inventory.csv lists no oven |
| high-temp, oven borrowed | RC-B | bracket stock printed instead (as above) | -25.00 | -10.00 | estimate |
| high-temp, oven borrowed | new | PPS-CF filament, one spool (Bambu Lab) | +60.00 | +120.00 | estimate |
| high-temp, oven borrowed | new | aluminum foil tape and a can of high-temperature white paint | +20.00 | +45.00 | estimate |
| high-temp, oven borrowed | new | M3 heat-set inserts (100) | +8.00 | +15.00 | estimate |
| ordinary prints outside the box | B4 | laser chocks printed in PC instead of cut 6061 angle (they only stop the chassis sliding) | -80.00 | -40.00 | the bill's B4 line |
| ordinary prints outside the box | new | PC filament for them (~150 g) | +4.00 | +8.00 | estimate, at ~$30-50 a kg |
| coupon test now | new | PPS-CF and PPA-CF, one spool each (PC and PETG are in the lab) | +110.00 | +220.00 | estimate |
| coupon test now | new | aluminum foil tape, high-temperature white paint, M3 heat-set inserts | +30.00 | +60.00 | estimate |
| coupon test now | new | a solar power meter (to set a halogen lamp to 1-4 suns, 0.1-0.4 W/cm2) and four type K thermocouples | +40.00 | +80.00 | estimate |
| coupon test now | new | a 500 W halogen work light | +20.00 | +40.00 | estimate |
