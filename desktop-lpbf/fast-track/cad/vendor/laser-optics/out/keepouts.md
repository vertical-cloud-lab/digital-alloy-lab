# Plugs and hoses on the head and the laser: where they go and the room they need (#348, for #352)

Written by `lo_keepouts.py`. Frame: the model's (mm; z = 0 on the substrate's top face, +x to the right, +y to the back). Each row is a keep-out drawn on a socket or fitting: the mating half from the panel out to the room given, its cable or hose leaving straight. Bend radii and routes are #352's.

## FT-1: the hurrySCAN 25's entrance face and top

| Socket | Mates with | Room (mm) | Center x, y, z | Box x | Box y | Box z |
|---|---|---:|---|---|---|---|
| DIGITAL_IN (DB-25 female on the head) | DB-25 male plug and backshell: XY2-100 from the RTC4 | 50 | -89.2, -0.9, 499.4 | -114.2 to -64.2 | -9.4 to 7.6 | 471.9 to 526.9 |
| POWER IN (DE-9 male on the head) | DE-9 female plug and backshell: +-15 V supply | 45 | -86.7, -0.9, 452.2 | -109.2 to -64.2 | -9.4 to 7.6 | 436.7 to 467.7 |
| WATER (push-in elbow) | Ø6 tube, up | 40 | -48.8, 37.3, 572.3 | -51.8 to -45.8 | 34.3 to 40.3 | 552.3 to 592.3 |
| WATER (push-in elbow) | Ø6 tube, up | 40 | -48.8, 6.6, 572.3 | -51.8 to -45.8 | 3.6 to 9.6 | 552.3 to 592.3 |
| AIR (straight push-in) | Ø6 tube, up | 40 | -48.8, -35.4, 573.3 | -51.8 to -45.8 | -38.4 to -32.4 | 553.3 to 593.3 |

## FT-1: the laser's back (L1)

| Socket | Mates with | Room (mm) | Center x, y, z | Box x | Box y | Box z |
|---|---|---:|---|---|---|---|
| INTERLOCK (M12-type receptacle) | M12-type plug | 55 | -427.7, 396.5, -68.4 | -437.7 to -417.7 | 369.0 to 424.0 | -78.4 to -58.4 |
| RESET (M12-type receptacle) | M12-type plug | 55 | -456.8, 396.5, -68.4 | -466.8 to -446.8 | 369.0 to 424.0 | -78.4 to -58.4 |
| MODULATION INPUT (BNC-type) | BNC plug | 45 | -428.4, 392.5, -99.6 | -435.9 to -420.9 | 370.0 to 415.0 | -107.1 to -92.1 |
| RS-232 (DE-9) | DE-9 plug and backshell | 45 | -443.7, 390.5, -124.0 | -459.2 to -428.2 | 368.0 to 413.0 | -132.5 to -115.5 |
| ANALOG CONTROL (DA-15) | DA-15 plug and backshell | 45 | -443.7, 390.5, -149.3 | -463.7 to -423.7 | 368.0 to 413.0 | -157.8 to -140.8 |
| Mains (IEC C14 inlet) | C13 plug | 60 | -443.9, 400.0, -217.5 | -460.9 to -426.9 | 370.0 to 430.0 | -230.5 to -204.5 |
| WATER INPUT (on the rear block) | hose end | 60 | -665.7, 551.0, -182.6 | -673.7 to -657.7 | 521.0 to 581.0 | -190.6 to -174.6 |
| WATER OUTPUT (on the rear block) | hose end | 60 | -717.7, 551.0, -182.6 | -725.7 to -709.7 | 521.0 to 581.0 | -190.6 to -174.6 |

## FT-1: the room behind the bench

The bench's back edge is at y 430. The laser stands with its back near it, so these reach past it (the frame's +y):

| Item | Reaches y | Past the bench's back edge (mm) | x | z |
|---|---:|---:|---|---|
| the laser's chassis (rear block and water fittings) | 521 | **91** | -855 to -372.4 | -272.6 to -6.6 |
| its plugs and water-hose ends (keep-out) | 581 | **151** | -725.7 to -417.7 | -230.5 to -58.4 |
| the process fiber (its riser) | 597.9 | **167.9** | -449.2 to -176.6 | -39.7 to 869.6 |
| the fiber's spare coil (keep-out) | 605 | **175** | -771.2 to -451.1 | 255 to 575 |

So the bench needs **175 mm clear behind its back edge** at its left end (more with a hand's room to reach the plugs), or the laser stands on a cart behind it. The fiber's riser and its high run hang free: the run is 1139 mm above the bench top, with 1869 mm of fiber from the strip to the collimator. Something must hold the riser (a post or a wall hook behind the bench, which can carry the spare coil too) and the run's corner over the laser, so the fiber's own weight doesn't hang on the collimator. With a 5 m fiber (IPG's shortest; L1's isn't listed), 3.1 m is spare.

## FT-1V: the hurrySCAN 25's entrance face and top

| Socket | Mates with | Room (mm) | Center x, y, z | Box x | Box y | Box z |
|---|---|---:|---|---|---|---|
| DIGITAL_IN (DB-25 female on the head) | DB-25 male plug and backshell: XY2-100 from the RTC4 | 50 | -89.2, -0.9, 514.1 | -114.2 to -64.2 | -9.4 to 7.6 | 486.6 to 541.6 |
| POWER IN (DE-9 male on the head) | DE-9 female plug and backshell: +-15 V supply | 45 | -86.7, -0.9, 466.9 | -109.2 to -64.2 | -9.4 to 7.6 | 451.4 to 482.4 |
| WATER (push-in elbow) | Ø6 tube, up | 40 | -48.8, 37.3, 587.0 | -51.8 to -45.8 | 34.3 to 40.3 | 567.0 to 607.0 |
| WATER (push-in elbow) | Ø6 tube, up | 40 | -48.8, 6.6, 587.0 | -51.8 to -45.8 | 3.6 to 9.6 | 567.0 to 607.0 |
| AIR (straight push-in) | Ø6 tube, up | 40 | -48.8, -35.4, 588.0 | -51.8 to -45.8 | -38.4 to -32.4 | 568.0 to 608.0 |

## FT-1V: the laser's back (L1)

| Socket | Mates with | Room (mm) | Center x, y, z | Box x | Box y | Box z |
|---|---|---:|---|---|---|---|
| INTERLOCK (M12-type receptacle) | M12-type plug | 55 | -427.7, 396.5, -68.4 | -437.7 to -417.7 | 369.0 to 424.0 | -78.4 to -58.4 |
| RESET (M12-type receptacle) | M12-type plug | 55 | -456.8, 396.5, -68.4 | -466.8 to -446.8 | 369.0 to 424.0 | -78.4 to -58.4 |
| MODULATION INPUT (BNC-type) | BNC plug | 45 | -428.4, 392.5, -99.6 | -435.9 to -420.9 | 370.0 to 415.0 | -107.1 to -92.1 |
| RS-232 (DE-9) | DE-9 plug and backshell | 45 | -443.7, 390.5, -124.0 | -459.2 to -428.2 | 368.0 to 413.0 | -132.5 to -115.5 |
| ANALOG CONTROL (DA-15) | DA-15 plug and backshell | 45 | -443.7, 390.5, -149.3 | -463.7 to -423.7 | 368.0 to 413.0 | -157.8 to -140.8 |
| Mains (IEC C14 inlet) | C13 plug | 60 | -443.9, 400.0, -217.5 | -460.9 to -426.9 | 370.0 to 430.0 | -230.5 to -204.5 |
| WATER INPUT (on the rear block) | hose end | 60 | -665.7, 551.0, -182.6 | -673.7 to -657.7 | 521.0 to 581.0 | -190.6 to -174.6 |
| WATER OUTPUT (on the rear block) | hose end | 60 | -717.7, 551.0, -182.6 | -725.7 to -709.7 | 521.0 to 581.0 | -190.6 to -174.6 |

## FT-1V: the room behind the bench

The bench's back edge is at y 430. The laser stands with its back near it, so these reach past it (the frame's +y):

| Item | Reaches y | Past the bench's back edge (mm) | x | z |
|---|---:|---:|---|---|
| the laser's chassis (rear block and water fittings) | 521 | **91** | -855 to -372.4 | -272.6 to -6.6 |
| its plugs and water-hose ends (keep-out) | 581 | **151** | -725.7 to -417.7 | -230.5 to -58.4 |
| the process fiber (its riser) | 597.9 | **167.9** | -449.2 to -176.6 | -39.7 to 884.4 |
| the fiber's spare coil (keep-out) | 605 | **175** | -771.2 to -451.1 | 262.4 to 582.4 |

So the bench needs **175 mm clear behind its back edge** at its left end (more with a hand's room to reach the plugs), or the laser stands on a cart behind it. The fiber's riser and its high run hang free: the run is 1154 mm above the bench top, with 1884 mm of fiber from the strip to the collimator. Something must hold the riser (a post or a wall hook behind the bench, which can carry the spare coil too) and the run's corner over the laser, so the fiber's own weight doesn't hang on the collimator. With a 5 m fiber (IPG's shortest; L1's isn't listed), 3.1 m is spare.

