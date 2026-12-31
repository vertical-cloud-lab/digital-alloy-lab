# FT-1's scan programs before and after Dec 31

Written by [`process/before_after.py`](../before_after.py). Refused layers are counted by the first rule each layer fails, on the layer as the supervisor hands it over (`backref.inward_program`), under the built-in limits block (300 W, 100 mm/s, 67.77 ms gate-on with the board taken as JP2 open) unless the row says JP2 fitted. The as-stored forms are in `before_after.json`. Build time: scan_program's model, no dwell, on the layers as handed over, with the time as stored beside it where the supervisor's turn changes it (the docstring).

| Program | Version | Parts | Refused layers, RTC delays | Refused layers, sky-writing | Keep-out | Build time | Controller list time (sky-writing) |
|---|---|---|---|---|---|---|---|
| Coupons | before (cea0178b) | 5 coupons | RUN_SLOW 294, MARK_SHORT 4 | MARK_SHORT 8 | 500 of 500 layers inside 30 mm | 0.66 h (10 mm); 0.60 h as stored | (refused) |
| Coupons | after, 30 mm | 3 coupons | none | none | clear | 0.45 h (10 mm) | 1.71 s a layer |
| Coupons | after, 15 mm | 5 coupons | none | none | clear | 0.66 h (10 mm) | 3.95 s a layer |
| Rung 1 (bare plate) | before (cea0178b) | 18 lines | POWER 1 | POWER 1 | 1 of 1 layers inside 30 mm | 0.47 s (one layer) | (refused) |
| Rung 1 (bare plate) | after, 30 mm | 14 lines | none | none | clear | 0.36 s (one layer) | 0.31 s |
| Rung 1 (bare plate) | after, 15 mm | 14 lines | none | none | clear | 0.36 s (one layer) | 0.31 s |
| Rung 2 (single tracks) | before (cea0178b) | 25 lines | POWER 1 | POWER 1 | 1 of 1 layers inside 30 mm | 0.35 s (one layer) | (refused) |
| Rung 2 (single tracks) | after, 30 mm | 15 lines | none | none | clear | 0.21 s (one layer) | 0.17 s |
| Rung 2 (single tracks) | after, 15 mm | 15 lines | none | none | clear | 0.21 s (one layer) | 0.17 s |
| Rung 1, lines above 300 W | after, 30 mm | 4 lines | POWER 1 (POWER alone, as it must be: nothing runs this file by default) | POWER 1 | clear | 0.14 s (one layer) | (refused) |
| Rung 1, lines above 300 W | after, 15 mm | 4 lines | POWER 1 (POWER alone, as it must be: nothing runs this file by default) | POWER 1 | clear | 0.14 s (one layer) | (refused) |
| Rung 2, lines above 300 W | after, 30 mm | 10 lines | POWER 1 (POWER alone, as it must be: nothing runs this file by default) | POWER 1 | clear | 0.16 s (one layer) | (refused) |
| Rung 2, lines above 300 W | after, 15 mm | 10 lines | POWER 1 (POWER alone, as it must be: nothing runs this file by default) | POWER 1 | clear | 0.16 s (one layer) | (refused) |
| T3 tensile bars | before (cea0178b) | 3 bars | GATE_LONG 215, RUN_SLOW 133, MARK_SHORT 18 | GATE_LONG 342, MARK_SHORT 24 | 366 of 366 layers inside 30 mm | 4.75 h (11 mm); 4.06 h as stored | (refused) |
| T3 tensile bars, JP2 fitted 0.43 s | before (cea0178b) | 3 bars | RUN_SLOW 212, MARK_SHORT 30 | MARK_SHORT 48 | 366 of 366 layers inside 30 mm | 4.75 h (11 mm); 4.06 h as stored | (refused) |
| T3 tensile bars | after, 30 mm | 2 bars | none | none | clear | 3.35 h (11 mm) | 27.19 s a layer |
| T3 tensile bars, JP2 fitted 0.43 s | after, 30 mm | 2 bars | none | none | clear | 3.35 h (11 mm) | 27.19 s a layer |
| T3 tensile bars | after, 15 mm | 3 bars | none | none | clear | 4.75 h (11 mm) | 40.83 s a layer |
| T3 tensile bars, JP2 fitted 0.43 s | after, 15 mm | 3 bars | none | none | clear | 4.75 h (11 mm) | 40.83 s a layer |
