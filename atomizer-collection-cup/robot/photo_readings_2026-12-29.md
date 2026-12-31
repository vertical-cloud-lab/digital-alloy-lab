# Measurement photos, Dec 29 (Audrey Christiansen)

Five photos that Audrey took at the machine on 2026-12-29 and posted on PR 647 as
[`atomizer_measurements.zip`](https://github.com/user-attachments/files/36991565/atomizer_measurements.zip). They go
with her annotated Dec 24 sheet, which [`readings.md`](readings.md) records and checks. Most taped numbers are raw
readings she used to work out the numbers on the sheet. This file says:

- what each photo shows;
- how its numbers turn into the sheet's;
- what the photos settle among `readings.md`'s questions;
- what they add, and what's still unclear;
- Audrey's answers of 2026-12-30 to the questions they left open ([below](#questions-for-audrey)), which are
  folded into the table and the sections above them. Her finished post answered the last three, with a photo of the
  hoses from the right and 13 photos of the touchscreen's arm: those are read in
  [`photo_readings_2026-12-30.md`](photo_readings_2026-12-30.md).

**Her answers in short:** stay out of the area right of the couplings, from the couplings down to the floor. The
numbers to use are the 65.97 mm to the coupling's closest edge, and "blocked to the floor". The other hose numbers
were steps toward the 65.97, or are for a place we won't go. Every height at Mark A, the 246 mm included, is to the
concrete. The rails' 460 and 205 are to their inside faces (463 remeasured), E3 is compressed air, and E6 is the
touchscreen, installed, on a swing arm.

![labeled photos](out/img/photo_key_2026-12-29.jpg)

The figure is drawn by [`photo_key.py`](photo_key.py) from the unzipped photos, which aren't committed. Positions
follow `readings.md`: from Mark A (the floor under the cone's axis), x to the operator's right, y back into the
machine, and 0° to the right, 90° to the back. Item numbers are the current sheet's, with the Dec 24 sheet's in
brackets.

## What each photo shows

| Badge | In the photo | What it is | Item | Used for |
|---|---|---|---|---|
| A1 | 166 mm, on the top tape | From the axis to the near side of the hose loop's far leg (Dec 30) | 1 (3) | Not on the sheet. The far leg spans 166-184 mm right of the axis (the hose is 18 mm). Not needed: nothing goes there (Dec 30) |
| A2 | 65.97 mm, its left tick at the axis | From the axis to the coupling's closest edge | 1 (3) | The sheet's 65.97 ("mark A to closest edge of coupling"); the design assumed 62-66 |
| A3 | 70.145 mm, on the lowest tape | From the axis to the hose's closest edge, at a point off its largest diameter (Dec 30) | 1 (3) | A step toward the sheet's 65.97, with the hose's axis and the diameters. Not needed (Dec 30) |
| A4 | Mark A, with a flange-edge mark in front and one behind | Mark A is midway between the flange's front and back edges | all | Mark A is under the axis, as the sheet intends |
| A5 | The black hoses | They hang down from the couplings to near the floor, then loop out to the right and back up | 1 (3) | "Assume the pipes block that area all the way to the floor" |
| A6, D4 | Gray textured mat, bottom right | The anti-static mat's edge, in front of and to the right of Mark A | 2 (2) | The floor at Mark A is bare concrete (below) |
| B1 | 63 mm, with an arrow drawn downward | From the KF face down to the bottom of the coupling's metal (Dec 30) | 1 (3) | The couplings end 63 mm under the face; the design assumed 70. Not needed: the space under them is out of bounds (Dec 30) |
| B2 | 33.64 mm, on the coupling's body | The body's diameter (Dec 30) | 1 (3) | The coupling's size. Not needed (Dec 30) |
| B3 | 20 mm, on the fitting below the coupling | Its diameter (Dec 30) | 1 (3) | Not needed (Dec 30) |
| B4 | Ø18 mm, on the hose's crimped end | The hose's diameter at its fitting | 1 (3) | The hose's size |
| C1 | 144 mm, along the top of a base rail | From the blue cabinet's front face to the rail's front end | 13 (12) | The cabinet's face is 148 mm behind the axis, so the rail ends 148 − 144 = **4 mm behind the axis**: the sheet's "ends about 4 mm behind the axis" |
| C2 | The blue panel behind the rail | The blue cabinet's front face, sitting on the rails | 12 (11) | Its underside, 134 mm up, is the rails' top, 134 mm up |
| C3 | Black pad and gray block | A leveling foot at the rail's end | 13 (12) | |
| D1 | 670 mm, "inside to inside" | Between the feet on either side, taped a little behind Mark A | 3 (1) | The sheet's "67 cm width between feet" |
| D2 | Mark A and the two flange-edge marks | As A4 | all | |
| D3 | Cracks in the floor | Bare concrete with cracks | F4 | The sheet's "bare concrete, some cracks" |
| E1 | Flat steel-sheet panels, LED lights, a round vent, a small round white disk (a sprinkler cover or a detector) | The ceiling over the atomizer | F3 | "Some lights but there is a large open space." No beam or strut channel shows, so an arm hung from the ceiling would need new structure |
| E2 | Two white pipes | From the blue cabinet's top up into the ceiling | F3 | |
| E3 | A thin copper line | From the ceiling into the top of the blue cabinet | - | Compressed air going into the atomizer (Dec 30), so not a ground point for F6 |
| E4 | Steel electrical conduit | Down the wall to the cabinet's top | F6 | Bonded conduit counts as a ground point for F6 (the guide's kind 3: look for a ground clamp on it) |
| E5 | Two outlet boxes, about 0.4 m up | On the back wall, behind the furnace | F5 | Probably the sheet's "nearest outlet: 1.15 m back, 1.1 m left, and 0.4 m up" |
| E6 | A screen on the cabinet's front | The touchscreen (Dec 30) | F7 | It is installed ("not yet installed" meant some camera screens), on a swing arm: [`photo_readings_2026-12-30.md`](photo_readings_2026-12-30.md) |
| E7 | The red switch, on a yellow plate | The big red switch | F7 | The sheet's 0.97 m back, 1.2 m left, 0.51 m up |

## What they settle among `readings.md`'s questions

- **Does the mat reach under the cup? No, by the photos.** In A and D, Mark A and the flange-edge marks are taped to
  bare concrete. The mat's edge crosses the bottom right corner of both photos, in front of and to the right of
  Mark A. So the 246 mm was presumably taken to the concrete, which leaves 23.0 mm under the cap and 18.1 mm under the
  lower clamp (`readings.md`, change 2). The support plate can stand on the concrete under the cone without a window
  in the mat, if the plate stops short of the mat's edge. The plate runs 225 mm to the left of the axis and 76 mm to
  the front. **Audrey confirmed the first point on Dec 30:** every height at Mark A, the 246 included, is to the
  concrete. Where the mat starts is still open (question 5).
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
  - Seen from the front, both run down and to the right (+x), and the loop's far leg is 166-184 mm from the axis (166
    to its near side, Dec 30). The hoses fill the band from about 66 to 184 mm right of the axis, from the couplings
    down to near the floor.
  - Nothing seen heads back toward the clamp bracket's spot at the back right (53 mm right, 53 mm back).
  - A front view can't show how far the hoses spread front to back. **Audrey answered on Dec 30:** the closer hose
    hangs in the plane through the axis (on the 0° line), and the other one is inside the stay-out zone below.
- **The stay-out zone (Audrey, Dec 30).** Everything right of the coupling's closest edge, x 66 mm, from the couplings
  down to the floor, is out of bounds. It's too tight and too messy to use. That replaces the hoses' path as the
  limit, so the other hose numbers aren't needed.
- **What that means for the catalog cup, layout L2** (`catalog/clamp_ur.py`: the toggle's hinge at the back, the pot
  out to the left). Each part's reach to the right, from the CAD (`catalog/cad_k.py`), against the zone's edge at
  65.97 mm:

  | Part | Reaches to x | Against the zone |
  |---|---:|---|
  | adapter, spool, cap, gaskets | 45.5 | 20.5 mm clear |
  | both 3 in clamps, with their hinges on the right as drawn | 60.0 | 6.0 mm clear |
  | support: clamp bracket (at 45°) | 64.3 | 1.7 mm clear |
  | support: post with the V stop | 80.0 | 14.0 mm in |
  | support: slide plate | 80.0 | 14.0 mm in |

  - **The cup is clear.** Point the lower clamp's wing nut to the front, so its hinge goes to the back instead of
    6 mm from the zone.
  - **The support isn't yet.** The fix in `readings.md` stands: put the V stop on the bracket's upright, and cut the
    plate back to about x 55. Also turn the bracket from 45° to about 60°, which brings it to x 50, 16 mm clear.
  - **The upper clamp's band** (112 mm across, so 56 mm from the axis) stays 10 mm clear of the coupling.
  - **Nothing can come in from the right.** No arm base, reach or stand goes in the zone, so the arm reaches the cup
    from the left or the front. The left side stays free, as `readings.md` concludes.
- **The rails sit off-center.** The left rail's inside face is 463 mm from the axis and the right one's 205 mm
  (question 7, answered Dec 30: inside faces, and 463 remeasured; the 670 mm between the feet, D1, is a little more
  because of the soft feet). So the cone sits about 129 mm right of the midpoint between the rails, which leaves the
  room on the left, where the pot slides out.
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

Her answers came on 2026-12-30, in a comment on PR 647, and in full in a second post (2026-12-31 UTC), with the
photo of the hoses and 13 photos of the touchscreen's arm. They are quoted or summarized below.

1. **A3, 70.145 mm:** from the axis to what? The lowest point of the coupling's metal, the hose, or something else?
   - *Answer:* the horizontal distance from the axis to the hose's closest edge, at a point that isn't on the tube's
     largest diameter. It was a step toward the 65.97: with the hose's axis and the diameters, it gives how far the
     closest edge is to the right of the axis. "This number is now irrelevant."
2. **B1, 63 mm, with the arrow down:** from where to where? Is it the KF face (the flange's bottom face) down to the
   bottom of the coupling's metal?
   - *Answer:* yes. But stay out of that space entirely: "Too tight a space to be useful."
3. **B2 and B3, 33.64 and 20 mm:** across each part (a diameter) or along it (a length)?
   - *Answer:* diameters, not needed.
4. **A1, 166 mm:** to the near or the far side of the hose, and at about what height?
   - *Answer:* the near side. Not needed: "we won't be trying to go over there because it's too messy an area."
5. **The mat and the 246 mm:** was the 246 to the concrete at Mark A? And how far in front of Mark A does the mat
   start, straight ahead and 225 mm to the left (where the support plate's front corners would be)?
   - *Answer:* yes. "All height measurements, including the 246mm, associated with mark A are to the concrete.
     Please adjust for the mat accordingly." **Still open:** where the mat starts.
6. **One photo of the hoses from the right side or from above,** showing how far they spread front to back, with a
   tape on the floor along the 0° line.
   - *Answer:* "The closer hose is in plane with the axis. The other is in the stay out zone." Her photo, "in case we
     have to revisit it later", is photo F in [`photo_readings_2026-12-30.md`](photo_readings_2026-12-30.md).
7. **The rails' 460 and 205 mm:** to each rail's inside face, or its center?
   - *Answer:* inside faces. The 665 against the 670 between the feet comes from "the soft little footers that get
     in the way a bit"; remeasured, "about 463mm and 205mm".

Smaller points:

8. Is E3's copper line a ground wire or a gas line?
   - *Answer:* "E3 is compressed air going into the atomizer."
9. Is E6 the touchscreen the sheet means by "not yet installed"?
   - *Answer:* yes, it's the touchscreen; "not yet installed" meant some camera touchscreens that aren't installed
     yet. "The distance to the center of that from Mark A is variable because it can swing and tilt." Her photos of
     its arm are read in [`photo_readings_2026-12-30.md`](photo_readings_2026-12-30.md).
