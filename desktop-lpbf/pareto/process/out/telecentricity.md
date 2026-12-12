# Telecentricity k from LINOS's telecentric error (back reflection)

Made by [`telecentricity.py`](../telecentricity.py) from LINOS data sheets read 2026-12-12T08:11Z-08:13Z (Digi-Key). k is the ratio of the chief ray's angle on the plate to the scan angle; the back-reflection model (`options_data.py` `br_core_w`, the fast track's `optics.py` `cats_eye`) puts exp(-(2kr/(D/2))^2) of a specular return into the fiber core, so a lower k widens the circle around the lens axis where more than 1 uW gets in.

## The fast track's lens, through its 980 nm twin

The 4401-288's sheet gives no telecentric error. The 4401-526 is the same design for 980 nm: the same housing, and its focused back-reflex positions (14.3, 19.7, 52.8, 71.1, 71.8, 142.1, 451.0 mm) against the 288's (14.2, 19.6, 52.6, 71.3, 72.4, 142.8, 457.8): the first six agree within 0.7 mm, and the seventh, far behind the lens, is 6.8 mm off. Its sheet gives DT 9.8 deg over a 120 x 120 mm field (+-13.6 deg), computed for one mirror at the entrance pupil. That fixes the front principal plane; each galvo then pivots on its own mirror. The head as drawn (`cad/ft_model.py` `pivot`, from SCANLAB's hurrySCAN 25 drawings) has the Y mirror (galvo 2) 18.6 mm before the lens's first surface and the X mirror (galvo 1) 29.88 mm beyond it; LINOS recommends 23.0 and 25.6.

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
| 288 on the intelliSCAN III 20, corner, galvo 1 | 0.502 | 11.0 mm | 1.0e-19 W | 2.6e-05 W | 3.3e-16 W | 3.3e-16 W |
| 499 at its spacing, corner, galvo 2 | 0.560 | 9.8 mm | 4.9e-25 W | 4.8e-07 W | 1.2e-20 W | 1.2e-20 W |
| JENar 255 at its pupil (corner) | 0.549 | 10.0 mm | 5.6e-24 W | 1.1e-06 W | 9.1e-20 W | 9.1e-20 W |
| JENar 255 along galvo 2 (est.) | 0.608 | 9.1 mm | 9.6e-30 W | 1.4e-08 W | 1.4e-24 W | 1.4e-24 W |
| JENar Silverline 255 along galvo 2 (est.) | 0.461 | 11.9 mm | 2.2e-16 W | 3.2e-04 W | 2.0e-13 W | 2.0e-13 W |

## Other LINOS sheets with a telecentric error

| Lens | f | field | DT | k at its pupil, corner / edge | along galvo 2 at its spacing, corner |
|---|---:|---|---:|---|---:|
| 4401-526-000-21 (the 288's design at 980 nm) | 252.7 | 120 x 120 | 9.8 deg | 0.514 / 0.727 | 0.565 |
| 4401-499-000-26 (fused silica, LO-LENS-07) | 255.0 | 187 x 187 | 15.5 deg | 0.535 / 0.756 | 0.560 |
| 4401-508-000-26 (f = 420 fused silica, 20 mm configuration (14 mm: 15.6 at 17.7)) | 420.6 | 254 x 254 | 15.4 deg | 0.645 / 0.912 | 0.675 |

Jenoptik's JENar lenses on Edmund's pages (read through the lab rig at 08:21Z), where the scan angle is the full angle to the field's corner, so the telecentricity is a corner figure:

| Lens | field | telecentricity, lens / with scanner | k at its pupil | along galvo 2, head's m1 (est.) | price, stock |
|---|---|---|---:|---:|---|
| [JENar 255, 1030-1080 nm (Edmund #16-772, LO-LENS-10)](https://www.edmundoptics.com/p/255mm-1030-1080nm-jenar-f-theta-scanning-lens/45249/) | 169 x 169, +-26.6 deg to the corner | 14.3 / 15.0 deg | 0.549 | 0.608 | $1,585, 6 in stock |
| [JENar Silverline 255, 1030-1080 nm (Edmund #16-770)](https://www.edmundoptics.com/p/255mm-1030-1080nm-jenar-silverline-f-theta-scanning-lens/45237/) | 114 x 114, +-18.0 deg to the corner | 7.2 / 7.4 deg | 0.402 | 0.461 | $5,970, 5 in stock |

The plain JENar 255's corner figure (k 0.55) matches LINOS's 4401-499 and 4401-526 on the corner reading (0.535, 0.514), not on the edge reading (0.756, 0.727), which supports the corner reading. The Silverline is far more telecentric: at k about 0.46 along galvo 2 its 1 uW circle reaches 11.9 mm, past the Ø40's near edge, though not the bars' or the Ø25's.

The f = 330 and f = 420 lenses in the survey (4401-360 and 4401-350) list no telecentric error. Their k stays the scaled estimate in `options_data.py` `k_for`.

## Reading it

- **Along galvo 2, where every plate's nearest point lies** (the lens axis at (0, -30)), the corner reading gives k 0.60 with the head as drawn, a little above the fast track's 0.58: the Ø40's near edge clears the 1 uW circle by 0.8 mm. The fast track's margin stands, now on published data instead of an assumed principal plane.
- **Along galvo 1 the same lens has k 0.48** on that reading, and the circle grows to 11.4 mm. Keep the plates' offset from the lens axis along galvo 2; turning the head or the plate layout by 90 degrees would put the Ø40's near edge inside it.
- **The edge reading gives k 0.81 along galvo 2** (0.70 along galvo 1), and every plate passes by 2 mm or more.
- **On the intelliSCAN III 20 (LO-HEAD-08)** the X mirror is 25.25 mm beyond the Y mirror (29.88 on the hurrySCAN 25; [SCANLAB's data sheet](https://www.scanlab.de/sites/default/files/2025-07/SCANLAB-intelliSCAN-EN.pdf), p. 5). Along galvo 2 k depends only on how far the Y mirror sits before the lens's first surface, which the new mount sets. On the corner reading the rows' k 0.58 (the Ø40's 0.5 mm margin) holds with the Y mirror within 23.9 mm of the first surface (39.9 mm above flange A), and the Ø40's near edge stays under 1 uW, with no margin left, up to 31.5 mm (47.5 mm above flange A). The hurrySCAN 25 as drawn: 18.6 and 34.6. SCANLAB's drawing doesn't dimension the beam-in height above the exit face, so measure it on the head. With the Y mirror where the hurrySCAN 25's is, galvo 2 keeps k 0.60 and galvo 1 rises from 0.483 to 0.502, and its 1 uW circle from 11.4 to 11.0 mm, still past the Ø40's near edge, so the plates' offset stays along galvo 2. All of this takes IPG's 5 mm beam: the listing's photos show an EOS 1:1.6 beam expander on the head's input, which makes it 8 mm and moves the 1 uW circle at k 0.58 from 9.5 to 15.2 mm, past the Ø40's near edge (5.7e-02 W into the core), so the expander comes off.
- First order: a point pupil, no pupil aberration, and the 526's principal plane moved to the 288 by scaling with f.
- **Measure k on the real head before the first full-power layer.** With the main laser locked out, put a flat mirror on the build plane, point the guide laser at 3, 5 and 8 mm from the lens axis along each galvo, and read the return spot's offset from the outgoing beam on a card with a hole, between the collimator and the head: the offset is 2 k r (3.6 to 9.6 mm at k 0.60; farther out the head's 25 mm entrance clips the return). Ask LINOS where DT is taken.
