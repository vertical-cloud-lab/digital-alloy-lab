# Plugs and hoses on the head and the laser: where they go and the room they need (#348, for #352)

Written by `lo_keepouts.py`. Frame: the model's (mm; z = 0 on the substrate's top face, +x to the right, +y to the back). Each row is a keep-out drawn on a socket or fitting: the mating half from the panel out to the room given, its cable or hose leaving straight. Bend radii and routes are #352's.

## FT-1: the hurrySCAN 25's entrance face and top

| Socket | Mates with | Room (mm) | Center x, y, z | Box x | Box y | Box z |
|---|---|---:|---|---|---|---|
| DIGITAL_IN (DB-25 female on the head) | DB-25 male plug and backshell: XY2-100 from the RTC4 | 50 | -89.3, 5.1, 491.7 | -114.3 to -64.3 | -3.4 to 13.6 | 464.2 to 519.2 |
| POWER IN (DE-9 male on the head) | DE-9 female plug and backshell: +-15 V supply | 45 | -86.8, 5.1, 443.2 | -109.3 to -64.3 | -3.4 to 13.6 | 427.7 to 458.7 |
| WATER (push-in elbow) | Ø6 tube, up | 40 | -45.3, 33.1, 567.7 | -48.3 to -42.3 | 30.1 to 36.1 | 547.7 to 587.7 |
| WATER (push-in elbow) | Ø6 tube, up | 40 | -45.3, 13.1, 567.7 | -48.3 to -42.3 | 10.1 to 16.1 | 547.7 to 587.7 |
| AIR (straight push-in) | Ø6 tube, up | 40 | -45.3, -29.9, 568.7 | -48.3 to -42.3 | -32.9 to -26.9 | 548.7 to 588.7 |

## FT-1: the laser's back (L1)

| Socket | Mates with | Room (mm) | Center x, y, z | Box x | Box y | Box z |
|---|---|---:|---|---|---|---|
| INTERLOCK (M12-type receptacle) | M12-type plug | 55 | -424.7, 396.5, -81.6 | -434.7 to -414.7 | 369.0 to 424.0 | -91.6 to -71.6 |
| RESET (M12-type receptacle) | M12-type plug | 55 | -460.7, 396.5, -81.6 | -470.7 to -450.7 | 369.0 to 424.0 | -91.6 to -71.6 |
| MODULATION INPUT (BNC-type) | BNC plug | 45 | -442.7, 392.5, -117.6 | -450.2 to -435.2 | 370.0 to 415.0 | -125.1 to -110.1 |
| RS-232 (DE-9) | DE-9 plug and backshell | 45 | -442.7, 390.5, -140.6 | -458.2 to -427.2 | 368.0 to 413.0 | -149.1 to -132.1 |
| ANALOG CONTROL (DA-15) | DA-15 plug and backshell | 45 | -442.7, 390.5, -164.6 | -462.7 to -422.7 | 368.0 to 413.0 | -173.1 to -156.1 |
| Mains (IEC C14 inlet) | C13 plug | 60 | -442.7, 400.0, -220.6 | -459.7 to -425.7 | 370.0 to 430.0 | -233.6 to -207.6 |
| WATER INPUT (on the rear block) | hose end | 60 | -665.7, 551.0, -182.6 | -673.7 to -657.7 | 521.0 to 581.0 | -190.6 to -174.6 |
| WATER OUTPUT (on the rear block) | hose end | 60 | -717.7, 551.0, -182.6 | -725.7 to -709.7 | 521.0 to 581.0 | -190.6 to -174.6 |

## FT-1: the room behind the bench

The bench's back edge is at y 430. The laser stands with its back near it, so these reach past it (the frame's +y):

| Item | Reaches y | Past the bench's back edge (mm) | x | z |
|---|---:|---:|---|---|
| the laser's chassis (rear block and water fittings) | 521 | **91** | -855 to -372.4 | -272.6 to -6.6 |
| its plugs and water-hose ends (keep-out) | 581 | **151** | -725.7 to -414.7 | -233.6 to -71.6 |
| the process fiber (its riser) | 602 | **172** | -445.7 to -141.3 | -45.6 to 876.2 |
| the fiber's spare coil (keep-out) | 609 | **179** | -767.7 to -447.7 | 255.3 to 575.3 |

So the bench needs **179 mm clear behind its back edge** at its left end (more with a hand's room to reach the plugs), or the laser stands on a cart behind it. The fiber's riser and its high run hang free: the run is 1146 mm above the bench top, with 2069 mm of fiber from the strip to the collimator. Something must hold the riser (a post or a wall hook behind the bench, which can carry the spare coil too) and the run's corner over the laser, so the fiber's own weight doesn't hang on the collimator. With a 5 m fiber (IPG's shortest; L1's isn't listed), 2.9 m is spare.

## FT-1V: the hurrySCAN 25's entrance face and top

| Socket | Mates with | Room (mm) | Center x, y, z | Box x | Box y | Box z |
|---|---|---:|---|---|---|---|
| DIGITAL_IN (DB-25 female on the head) | DB-25 male plug and backshell: XY2-100 from the RTC4 | 50 | -89.3, 5.1, 514.1 | -114.3 to -64.3 | -3.4 to 13.6 | 486.6 to 541.6 |
| POWER IN (DE-9 male on the head) | DE-9 female plug and backshell: +-15 V supply | 45 | -86.8, 5.1, 465.6 | -109.3 to -64.3 | -3.4 to 13.6 | 450.1 to 481.1 |
| WATER (push-in elbow) | Ø6 tube, up | 40 | -45.3, 33.1, 590.1 | -48.3 to -42.3 | 30.1 to 36.1 | 570.1 to 610.1 |
| WATER (push-in elbow) | Ø6 tube, up | 40 | -45.3, 13.1, 590.1 | -48.3 to -42.3 | 10.1 to 16.1 | 570.1 to 610.1 |
| AIR (straight push-in) | Ø6 tube, up | 40 | -45.3, -29.9, 591.1 | -48.3 to -42.3 | -32.9 to -26.9 | 571.1 to 611.1 |

## FT-1V: the laser's back (L1)

| Socket | Mates with | Room (mm) | Center x, y, z | Box x | Box y | Box z |
|---|---|---:|---|---|---|---|
| INTERLOCK (M12-type receptacle) | M12-type plug | 55 | -424.7, 396.5, -81.6 | -434.7 to -414.7 | 369.0 to 424.0 | -91.6 to -71.6 |
| RESET (M12-type receptacle) | M12-type plug | 55 | -460.7, 396.5, -81.6 | -470.7 to -450.7 | 369.0 to 424.0 | -91.6 to -71.6 |
| MODULATION INPUT (BNC-type) | BNC plug | 45 | -442.7, 392.5, -117.6 | -450.2 to -435.2 | 370.0 to 415.0 | -125.1 to -110.1 |
| RS-232 (DE-9) | DE-9 plug and backshell | 45 | -442.7, 390.5, -140.6 | -458.2 to -427.2 | 368.0 to 413.0 | -149.1 to -132.1 |
| ANALOG CONTROL (DA-15) | DA-15 plug and backshell | 45 | -442.7, 390.5, -164.6 | -462.7 to -422.7 | 368.0 to 413.0 | -173.1 to -156.1 |
| Mains (IEC C14 inlet) | C13 plug | 60 | -442.7, 400.0, -220.6 | -459.7 to -425.7 | 370.0 to 430.0 | -233.6 to -207.6 |
| WATER INPUT (on the rear block) | hose end | 60 | -665.7, 551.0, -182.6 | -673.7 to -657.7 | 521.0 to 581.0 | -190.6 to -174.6 |
| WATER OUTPUT (on the rear block) | hose end | 60 | -717.7, 551.0, -182.6 | -725.7 to -709.7 | 521.0 to 581.0 | -190.6 to -174.6 |

## FT-1V: the room behind the bench

The bench's back edge is at y 430. The laser stands with its back near it, so these reach past it (the frame's +y):

| Item | Reaches y | Past the bench's back edge (mm) | x | z |
|---|---:|---:|---|---|
| the laser's chassis (rear block and water fittings) | 521 | **91** | -855 to -372.4 | -272.6 to -6.6 |
| its plugs and water-hose ends (keep-out) | 581 | **151** | -725.7 to -414.7 | -233.6 to -71.6 |
| the process fiber (its riser) | 602 | **172** | -445.7 to -141.3 | -45.6 to 898.6 |
| the fiber's spare coil (keep-out) | 609 | **179** | -767.7 to -447.7 | 266.5 to 586.5 |

So the bench needs **179 mm clear behind its back edge** at its left end (more with a hand's room to reach the plugs), or the laser stands on a cart behind it. The fiber's riser and its high run hang free: the run is 1168 mm above the bench top, with 2092 mm of fiber from the strip to the collimator. Something must hold the riser (a post or a wall hook behind the bench, which can carry the spare coil too) and the run's corner over the laser, so the fiber's own weight doesn't hang on the collimator. With a 5 m fiber (IPG's shortest; L1's isn't listed), 2.9 m is spare.

