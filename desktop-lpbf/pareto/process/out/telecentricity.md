# Telecentricity k from LINOS's telecentric error (back reflection)

Made by [`telecentricity.py`](../telecentricity.py) from LINOS data sheets read 2026-12-12T08:11Z-08:13Z (Digi-Key). k is the ratio of the chief ray's angle on the plate to the scan angle; the back-reflection model (`options_data.py` `br_core_w`, the fast track's `optics.py` `cats_eye`) puts exp(-(2kr/(D/2))^2) of a specular return into the fiber core, so a lower k widens the circle around the lens axis where more than 1 uW gets in.

## The fast track's lens, through its 980 nm twin

The 4401-288's sheet gives no telecentric error. The 4401-526 is the same design for 980 nm: the same housing, and its focused back-reflex positions (14.3, 19.7, 52.8, 71.1, 71.8, 142.1, 451.0 mm) match the 288's (14.2, 19.6, 52.6, 71.3, 72.4, 142.8, 457.8) to within 0.7 mm. Its sheet gives DT 9.8 deg over a 120 x 120 mm field (+-13.6 deg), computed for one mirror at the entrance pupil. That fixes the front principal plane; each galvo then pivots on its own mirror. The head as drawn (`cad/ft_model.py` `pivot`, from SCANLAB's hurrySCAN 25 drawings) has the Y mirror (galvo 2) 18.6 mm before the lens's first surface and the X mirror (galvo 1) 29.88 mm beyond it; LINOS recommends 23.0 and 25.6.

| Reading of DT | k, 526 at its pupil | principal plane below the first surface | 288 along galvo 2, as drawn (LINOS spacing) | 288 along galvo 1, as drawn (LINOS spacing) |
|---|---:|---:|---:|---:|
| corner | 0.514 | 82.4 mm | **0.601** (0.583) | 0.483 (0.483) |
| edge | 0.727 | 28.6 mm | **0.814** (0.797) | 0.696 (0.696) |

The 288's first surface is 360.8 mm above the focus and its last 299.1 mm. On the corner reading the principal plane sits 277.8 mm above the focus, 21.3 mm past the last surface, which a retrofocus design allows (its rear principal plane is at f, 44.7 mm past it). On the edge reading it is inside the glass. The Ø40's near edge (10 mm) stays under 1 uW for k >= 0.550, which on the corner reading holds while the Y mirror is no more than 31.5 mm before the lens's first surface (drawn: 18.6).

## What it does at each plate's nearest point (300 W, 5 mm beam, R 0.90, 0.95 round trip)

| k | value | 1 uW circle | d25 at 17.5 mm | d40 at 10.0 mm | t3 at 16.0 mm | bar1 at 16.0 mm |
|---|---:|---:|---:|---:|---:|---:|
| fast track k_min | 0.580 | 9.5 mm | 5.9e-27 W | 1.1e-07 W | 3.0e-22 W | 3.0e-22 W |
| 288 as drawn, corner, galvo 2 | 0.601 | 9.2 mm | 4.9e-29 W | 2.4e-08 W | 5.3e-24 W | 5.3e-24 W |
| 288 as drawn, corner, galvo 1 | 0.483 | 11.4 mm | 3.3e-18 W | 8.2e-05 W | 6.1e-15 W | 6.1e-15 W |
| 288 as drawn, edge, galvo 2 | 0.814 | 6.8 mm | 1.1e-54 W | 1.0e-16 W | 1.9e-45 W | 1.9e-45 W |
| 288 as drawn, edge, galvo 1 | 0.696 | 7.9 mm | 1.3e-39 W | 8.5e-12 W | 8.0e-33 W | 8.0e-33 W |
| 288 at LINOS's spacing, corner, galvo 2 | 0.583 | 9.4 mm | 2.7e-27 W | 8.8e-08 W | 1.5e-22 W | 1.5e-22 W |
| 499 at its spacing, corner, galvo 2 | 0.560 | 9.8 mm | 4.9e-25 W | 4.8e-07 W | 1.2e-20 W | 1.2e-20 W |

## Other LINOS sheets with a telecentric error

| Lens | f | field | DT | k at its pupil, corner / edge | along galvo 2 at its spacing, corner |
|---|---:|---|---:|---|---:|
| 4401-526-000-21 (the 288's design at 980 nm) | 252.7 | 120 x 120 | 9.8 deg | 0.514 / 0.727 | 0.565 |
| 4401-499-000-26 (fused silica, LO-LENS-07) | 255.0 | 187 x 187 | 15.5 deg | 0.535 / 0.756 | 0.560 |
| 4401-508-000-26 (f = 420 fused silica, 20 mm configuration (14 mm: 15.6 at 17.7)) | 420.6 | 254 x 254 | 15.4 deg | 0.645 / 0.912 | 0.675 |

The f = 330 and f = 420 lenses in the survey (4401-360 and 4401-350) list no telecentric error. Their k stays the scaled estimate in `options_data.py` `k_for`.

## Reading it

- **Along galvo 2, where every plate's nearest point lies** (the lens axis at (0, -30)), the corner reading gives k 0.60 with the head as drawn, a little above the fast track's 0.58: the Ø40's near edge clears the 1 uW circle by 0.8 mm. The fast track's margin stands, now on published data instead of an assumed principal plane.
- **Along galvo 1 the same lens has k 0.48** on that reading, and the circle grows to 11.4 mm. Keep the plates' offset from the lens axis along galvo 2; turning the head or the plate layout by 90 degrees would put the Ø40's near edge inside it.
- **The edge reading gives k 0.81 along galvo 2** (0.70 along galvo 1), and every plate passes by 2 mm or more.
- First order: a point pupil, no pupil aberration, and the 526's principal plane moved to the 288 by scaling with f.
- **Measure k on the real head before the first full-power layer.** With the main laser locked out, put a flat mirror on the build plane, point the guide laser at 3, 5 and 8 mm from the lens axis along each galvo, and read the return spot's offset from the outgoing beam on a card with a hole, between the collimator and the head: the offset is 2 k r (3.6 to 9.6 mm at k 0.60; farther out the head's 25 mm entrance clips the return). Ask LINOS where DT is taken.
