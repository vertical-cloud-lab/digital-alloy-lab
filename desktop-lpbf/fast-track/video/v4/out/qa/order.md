# The order on screen against procedure.yaml

From [`qa_order.py`](../../qa_order.py), on the timeline every chapter is rendered from ([`out/timeline.json`](../timeline.json)). A step shown before one of its prerequisites fails it.

**Result: PASS.** Steps shown before a prerequisite: 0. Steps of procedure.yaml never shown: 0. On screen, by stage: S1 335 of 335, S2 102 of 102, FT-0 285 of 285, FT-1 136 of 136, FT-1T3 101 of 101, FT-1V 424 of 424.

| Chapter | Title | Stage | Steps on screen | Before a prerequisite | Places the order differs from the yaml |
|---|---|---|---|---|---|
| 1 | S1: the boxes arrive and are unpacked | S1 | 14 | 0 | 0 |
| 2 | S1: the frame, from bare extrusion | S1 | 168 | 0 | 0 |
| 3 | S1: the laser, the cabinet and the optics | S1 | 153 | 0 | 0 |
| 4 | S2: the box closed around the beam | S2 | 102 | 0 | 1 |
| 5 | FT-0: the cassette, the gas and the first tracks | FT-0 | 285 | 0 | 1 |
| 6 | FT-1: the piston, the recoater and the first coupons | FT-1 | 136 | 0 | 1 |
| 7 | FT-1T3: the three-bar plate | FT-1T3 | 101 | 0 | 0 |
| 8 | FT-1V: the same cassette in a vacuum cube | FT-1V | 424 | 0 | 1 |

## Chapter 4: S2: the box closed around the beam

- S2-001 (remove: Remove: Anodized target, 80 x 80 x 3 mm) is shown after S2-007 (unpack: Unpack: EKSMA Optics (L9)). Its prerequisites: none. The stage's boxes are opened first, at its start

## Chapter 5: FT-0: the cassette, the gas and the first tracks

- FT-0-001 (remove: Remove: Dump water lines) is shown after FT-0-020 (unpack: Unpack: Cleatech (P1)). Its prerequisites: none. The stage's boxes are opened first, at its start

## Chapter 6: FT-1: the piston, the recoater and the first coupons

- FT-1-001 (remove: Remove: Argon supply: hose ends, 5/8-18 male nuts (McMaster,) is shown after FT-1-027 (unpack: Unpack: Zaber (M1d M2)). Its prerequisites: none. The stage's boxes are opened first, at its start

## Chapter 8: FT-1V: the same cassette in a vacuum cube

- FT-1V-001 (remove: Remove: Argon supply: hose to the gas panel, 1/4 in. ID, 9/1) is shown after FT-1V-115 (unpack: Unpack: Ideal Vacuum (E2)). Its prerequisites: none. The stage's boxes are opened first, at its start

