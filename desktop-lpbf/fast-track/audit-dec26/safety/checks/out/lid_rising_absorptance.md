## The lid in air, with an absorptance that rises as the face heats

Spot Ø5.29 mm (1/e²), 304 sheet, 300 s. The absorptance is flat up to 650 °C, rises to 0.508 at 1000 °C and to 0.653 in the liquid (Hipp and others 2019, polished 304 in air at 1.07 µm, as relayed in `literature.md`); the emissivity follows it. "Through" is the back face at the liquidus with the melt left in place; the last column removes each cell of melt as it forms (a lower bound).

Check that the changed model is still the helper's: with a flat curve it gives 7.75 s where the helper's table has 7.75 s (360 W, 0.6, 1.52 mm); 7.71 s where the helper's table has 7.71 s (360 W, 0.8, 1.9 mm); 36.10 s where the helper's table has 36.1 s (360 W, 0.6, 1.98 mm).

| Power on the lid, W (the laser's step) | Sheet, mm | Cold absorptance 0.30: through, s | 0.35: face starts to melt, s | 0.35: through, s | 0.40: through, s | 0.35, melt removed as it forms: through, s |
|---|---|---|---|---|---|---|
| 360 (400 W) | 1.52 | 8.4 | 2.8 | 8.0 | 7.6 | 5.4 |
| 360 (400 W) | 1.59 | 9.9 | 3.0 | 9.4 | 9.1 | 6.2 |
| 360 (400 W) | 1.90 | 21.2 | 4.4 | 20.6 | 20.2 | 11.2 |
| 360 (400 W) | 1.98 | 26.4 | 4.9 | 25.7 | 25.3 | 13.0 |
| 225 (the recipe's 250 W) | 1.52 | 216.0 | 20.9 | holds (back 1727 K) | holds (back 1721 K) | 51.1 |
| 225 (the recipe's 250 W) | 1.59 | holds (back 1694 K) | 25.0 | holds (back 1688 K) | holds (back 1683 K) | 75.5 |
| 225 (the recipe's 250 W) | 1.90 | holds (back 1548 K) | 57.3 | holds (back 1542 K) | holds (back 1535 K) | holds (crater 25 % of the thickness) |
| 225 (the recipe's 250 W) | 1.98 | holds (back 1512 K) | 72.0 | holds (back 1505 K) | holds (back 1498 K) | holds (crater 17 % of the thickness) |
| 180 (200 W) | 1.52 | holds (back 1512 K) | 144.2 | holds (back 1504 K) | holds (back 1496 K) | holds |
| 180 (200 W) | 1.59 | holds (back 1469 K) | - | holds (back 1461 K) | holds (back 1453 K) | holds |
| 180 (200 W) | 1.90 | holds (back 1284 K) | - | holds (back 1286 K) | holds (back 1284 K) | holds |
| 180 (200 W) | 1.98 | holds (back 1234 K) | - | holds (back 1244 K) | holds (back 1245 K) | holds |
| 90 (100 W) | 1.52 | holds (back 754 K) | - | holds (back 813 K) | holds (back 869 K) | not run |
| 90 (100 W) | 1.59 | holds (back 738 K) | - | holds (back 795 K) | holds (back 848 K) | not run |
| 90 (100 W) | 1.90 | holds (back 676 K) | - | holds (back 727 K) | holds (back 775 K) | not run |
| 90 (100 W) | 1.98 | holds (back 662 K) | - | holds (back 712 K) | holds (back 759 K) | not run |

Limits: one published curve, for polished disks heated for 5 s, relayed and not read at first hand; the straight line between its two points is mine; real sheet (the box's No. 3 polish) starts from an unknown value; no test exists at these conditions. The melt-removed runs use explicit time steps from the start and converge from below on finer meshes, as the helper's did.

Note added by hand after the run (the text above is the script's own output). An independent check (`rising-check.md` in the audit folder) then read the paper at first hand: the curve is as used here, and the paper's own cold value in air is about 0.30. It found no error in the script, and with its own 304 properties the 360 W times are 5 to 11 % longer. It corrected how three rows should be read: 225 W on 1.52 mm is a margin and not a time (the 216 s flips to "holds" with small changes), 1.59 mm at 225 W is at the margin too (its back face is above the solidus), and "holds" means holds for the 300 s of the run.
