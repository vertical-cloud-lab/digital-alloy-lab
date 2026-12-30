# Measurement photos, Dec 29 (Audrey Christiansen)

Five photos that Audrey took at the machine on 2026-12-29 and posted on PR 647 as
[`atomizer_measurements.zip`](https://github.com/user-attachments/files/36991565/atomizer_measurements.zip). They go
with her annotated Dec 24 sheet, which [`readings.md`](readings.md) records and checks. Most taped numbers are raw
readings she used to work out the numbers on the sheet. This file says:

- what each photo shows;
- how its numbers turn into the sheet's;
- what the photos settle among `readings.md`'s questions;
- what they add, and what's still unclear.

![labeled photos](out/img/photo_key_2026-12-29.jpg)

The figure is drawn by [`photo_key.py`](photo_key.py) from the unzipped photos, which aren't committed. Positions
follow `readings.md`: from Mark A (the floor under the cone's axis), x to the operator's right, y back into the
machine, and 0° to the right, 90° to the back. Item numbers are the current sheet's, with the Dec 24 sheet's in
brackets.

## What each photo shows

| Badge | In the photo | What it is | Item | Used for |
|---|---|---|---|---|
| A1 | 166 mm, on the top tape | From the axis to the far leg of the hose loop | 1 (3) | Not on the sheet. The hoses reach about 166 mm right of the axis, about 184 mm with the hose's 18 mm (question 4) |
| A2 | 65.97 mm, its left tick at the axis | From the axis to the coupling's closest edge | 1 (3) | The sheet's 65.97 ("mark A to closest edge of coupling"); the design assumed 62-66 |
| A3 | 70.145 mm, on the lowest tape | From the axis to an edge lower down? | 1 (3) | Not clear (question 1) |
| A4 | Mark A, with a flange-edge mark in front and one behind | Mark A is midway between the flange's front and back edges | all | Mark A is under the axis, as the sheet intends |
| A5 | The black hoses | They hang down from the couplings to near the floor, then loop out to the right and back up | 1 (3) | "Assume the pipes block that area all the way to the floor" |
| A6, D4 | Gray textured mat, bottom right | The anti-static mat's edge, in front of and to the right of Mark A | 2 (2) | The floor at Mark A is bare concrete (below) |
| B1 | 63 mm, with an arrow drawn downward | A height, probably from the KF face down to the bottom of the coupling's metal | 1 (3) | If so, the couplings end 63 mm under the face; the design assumed 70 (question 2) |
| B2 | 33.64 mm, on the coupling's body | Probably the body's diameter | 1 (3) | The coupling's size (question 3) |
| B3 | 20 mm, on the fitting below the coupling | Its length or its diameter | 1 (3) | Not clear (question 3) |
| B4 | Ø18 mm, on the hose's crimped end | The hose's diameter at its fitting | 1 (3) | The hose's size |
| C1 | 144 mm, along the top of a base rail | From the blue cabinet's front face to the rail's front end | 13 (12) | The cabinet's face is 148 mm behind the axis, so the rail ends 148 − 144 = **4 mm behind the axis**: the sheet's "ends about 4 mm behind the axis" |
| C2 | The blue panel behind the rail | The blue cabinet's front face, sitting on the rails | 12 (11) | Its underside, 134 mm up, is the rails' top, 134 mm up |
| C3 | Black pad and gray block | A leveling foot at the rail's end | 13 (12) | |
| D1 | 670 mm, "inside to inside" | Between the feet on either side, taped a little behind Mark A | 3 (1) | The sheet's "67 cm width between feet" |
| D2 | Mark A and the two flange-edge marks | As A4 | all | |
| D3 | Cracks in the floor | Bare concrete with cracks | F4 | The sheet's "bare concrete, some cracks" |
| E1 | Flat steel-sheet panels, LED lights, a round vent, a small round white disk (a sprinkler cover or a detector) | The ceiling over the atomizer | F3 | "Some lights but there is a large open space." No beam or strut channel shows, so an arm hung from the ceiling would need new structure |
| E2 | Two white pipes | From the blue cabinet's top up into the ceiling | F3 | |
| E3 | A thin copper line | From the ceiling into the top of the blue cabinet | F6? | A ground wire or a gas line (question 8). If it's a ground wire, it's the bonding point F6 asks for: see [`ground_guide.png`](out/img/ground_guide.png) |
| E4 | Steel electrical conduit | Down the wall to the cabinet's top | F6 | Bonded conduit counts as a ground point for F6 (the guide's kind 3: look for a ground clamp on it) |
| E5 | Two outlet boxes, about 0.4 m up | On the back wall, behind the furnace | F5 | Probably the sheet's "nearest outlet: 1.15 m back, 1.1 m left, and 0.4 m up" |
| E6 | A screen on the cabinet's front | Is this the touchscreen? | F7 | The sheet says "not yet installed" (question 9) |
| E7 | The red switch, on a yellow plate | The big red switch | F7 | The sheet's 0.97 m back, 1.2 m left, 0.51 m up |

## What they settle among `readings.md`'s questions

- **Does the mat reach under the cup? No, by the photos.** In A and D, Mark A and the flange-edge marks are taped to
  bare concrete. The mat's edge crosses the bottom right corner of both photos, in front of and to the right of
  Mark A. So the 246 mm was presumably taken to the concrete, which leaves 23.0 mm under the cap and 18.1 mm under the
  lower clamp (`readings.md`, change 2). The support plate can stand on the concrete under the cone without a window
  in the mat, if the plate stops short of the mat's edge. The plate runs 225 mm to the left of the axis and 76 mm to
  the front. Audrey should confirm both points (question 5).
- **F3's "6.603 m" is very likely 1.603 m, as `readings.md` guessed.**
  - In E, the wall is 8 in (203 mm) concrete block. Counting courses in the room's corner gives about 13 from the
    floor to the ceiling, about 2.6-2.7 m.
  - About 5½ of those courses are above the cabinet's top, about 1.1 m. That matches the sheet's 1.14 m.
  - 1.603 + 1.14 = 2.74 m.
  - The floor line is half hidden behind the vacuum, so this is a cross-check, not a measurement.
- **The hose photos are here** (`readings.md`, question 6). They answer part of change 4 (below).

## What they add

- **Where the hoses go (current item 1).** The couplings hang on the cone's right, on the 0° line, with an elbow on
  top.
  - From the coupling, an 18 mm hose drops nearly to the floor, then loops right and back up.
  - A second hose leaves a barbed fitting with a hose clamp just right of and behind the elbow.
  - Seen from the front, both run down and to the right (+x), and the loop's far leg is 166 mm from the axis. The
    hoses fill the band from about 66 to 184 mm right of the axis, from the couplings down to near the floor.
  - Nothing seen heads back toward the clamp bracket's spot at the back right (53 mm right, 53 mm back).
  - A front view can't show how far the hoses spread front to back, though. The model assumed ±28 mm. One photo from
    the right side, or from above, would settle it (question 6).
- **What that means for the catalog cup, layout L2** (`catalog/clamp_ur.py`: the toggle's hinge at the back, the pot
  out to the left):
  - **The support's post and the plate's right end are in the hoses' path** (`readings.md`, change 4). The hose's
    first leg drops at 66 mm or more, and the post spans x 64-80 mm on the 0° line. The fix in `readings.md` stands:
    the V stop goes on the bracket's upright and the plate is cut back to about x 55. That leaves at least 11 mm to
    the coupling's closest edge, and more to the hose, which hangs under the coupling's middle.
  - **The upper clamp's band** (112 mm across, so 56 mm from the axis) stays at least 10 mm clear of the couplings
    and hoses.
  - **Nothing of the cup or the support reaches past x 80.** So the loop's outer part, out to about 184 mm, matters
    only for a base or a reach from the right: the right rail is at 205 mm, so the loop nearly fills the floor on that
    side. The left side stays free, as `readings.md` concludes.
- **The rails sit off-center.** The left rail is 460 mm from the axis and the right one 205 mm. That adds up to 665 mm,
  within 5 mm of the 670 mm between the feet (D1), so the 460 and 205 may be to the rails' inside faces rather than
  their centers (question 7). Either way, the cone sits about 128 mm right of the midpoint between the rails, which
  leaves the room on the left, where the pot slides out.
- **A rail's front end (C).** The rail is a closed blue section with a leveling foot on a gray block at its side.
  `readings.md` (item 6) asks for a photo of the left rail's front end, to see how the support could be tied to it
  without drilling. Which rail C shows isn't clear from the photo, so that photo may still be needed.
- **Anything else on the floor (current item 3).** In D, two thin black cables lie on the floor at the back right,
  under the machine and behind the 670 mm tape. That's beyond the support plate's back edge, 76 mm behind the axis.
  The rest of the floor in A and D is bare concrete.
- **The side port** shows in A as a short stub at the top of the cone's neck, where the neck meets the cone,
  pointing right toward the couplings. That agrees with the sheet's "side port angle also at 0 degrees". How far it
  sticks out and how high it sits (current item 7) can't be read reliably from this angle.

## Questions for Audrey

These matter for the design:

1. **A3, 70.145 mm:** from the axis to what? The lowest point of the coupling's metal, the hose, or something else?
2. **B1, 63 mm, with the arrow down:** from where to where? Is it the KF face (the flange's bottom face) down to the
   bottom of the coupling's metal?
3. **B2 and B3, 33.64 and 20 mm:** across each part (a diameter) or along it (a length)?
4. **A1, 166 mm:** to the near or the far side of the hose, and at about what height?
5. **The mat and the 246 mm:** was the 246 to the concrete at Mark A? And how far in front of Mark A does the mat
   start, straight ahead and 225 mm to the left (where the support plate's front corners would be)?
6. **One photo of the hoses from the right side or from above,** showing how far they spread front to back, with a
   tape on the floor along the 0° line.
7. **The rails' 460 and 205 mm:** to each rail's inside face, or its center?

Smaller points:

8. Is E3's copper line a ground wire or a gas line?
9. Is E6 the touchscreen the sheet means by "not yet installed"?
