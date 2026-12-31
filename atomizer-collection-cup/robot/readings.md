# Measurements at the machine

Written by `robot/readings.py` from the readings on the measuring sheet, checked against the catalog cup (`catalog/`) and the fixed UR10e. Positions are from Mark A (the floor under the cone's axis): x to the operator's right, y back into the machine; heights above the floor unless marked.

## Visit 1: Audrey Christiansen, Dec 29, on the Dec 24 printout

The printout was the twist collar's sheet (commit 4b624328), so its item numbers differ from the current sheet's; both are given. Her photos, posted separately, are read in [`photo_readings_2026-12-29.md`](photo_readings_2026-12-29.md); what they settle is folded in here, with her answers of Dec 30 to the questions they left open ([below](#her-answers-dec-30)).

![measured plan](out/img/measured_plan.png)

### What changes

1. **The walkway: nothing fixed may stand more than 400 mm in front of Mark A.** The arm's pedestal planned 1050 mm out (`front_left_out`) is ruled out. None of the 11 bases in the study fits inside the line: the nearest, `left` and `right`, reach 1040-1090 mm out with their pot stands. The base needs a new study. Beside the atomizer on the left looks likeliest: the pot already slides out to the left, and the right side is out of bounds (change 4). It needs the free floor there measured (F1 again), and a pedestal held by ballast or a frame, since the floor shouldn't be drilled (F4). By hand nothing changes: the pot slides about 170 mm forward, inside the 400.

2. **The cup still fits: 23.0 mm under the cap, 18.1 mm under the lower clamp.** The KF face is 246 mm above the concrete: every height Audrey took at Mark A is to the concrete (her answer of Dec 30), and the photos show Mark A on bare concrete. The cup needs 8 mm under the lower clamp (the 3 mm drop plus 5 for the floor), so it fits from a 236 mm face height up. The longest adapter that would still fit is 118 mm; the one we'd buy is 107.88. **Adjusting for the mat:** where the 8.86 mm mat lies, the floor is that much higher, which leaves 14.1 mm under the cap and 9.3 mm under the lower clamp. By hand, the pot comes down until its lower clamp sits on the concrete, 18 mm down; as it comes forward, lift it over the mat's edge rather than push it into the edge.

3. **The robot's support plate stands on the concrete, clear of the mat.** Its top must be 3 mm under the lower clamp: a plate 15.1 mm thick on the concrete. A plate partly on the mat would rock and sink (on the mat it would have to be 6.3 mm), so it must stop short of the mat's edge, or the mat be trimmed. It reaches 225 mm left of the axis and 76 mm forward; where the mat starts is still open (question 1). To hold it without drilling (F4), tie it to the left rail. The 3/8 in (9.5 mm) UHMW sheet in the BOM is too thin for 15.1 mm: it needs 5/8 in faced down, or a shim.

4. **Stay out of everything right of the couplings, from the couplings down to the floor (Audrey, Dec 30).** The zone starts at the coupling's closest edge, 66 mm right of the axis on the 0° line. Both hoses are in it: the closer one hangs in the plane through the axis, the other behind it. It is too tight and too messy to use, so the couplings' bottom (63 mm under the face) and the hose loop (166-184 mm out) don't matter any more. Each part's reach to the right (+x), against the zone's edge at 65.97 mm:
   - adapter, spool, cap, gaskets: x 45.5, 20.5 mm clear
   - both 3 in clamps, hinges on the right as drawn: x 60.0, 6.0 mm clear
   - support: clamp bracket (at 45°): x 64.3, 1.7 mm clear
   - support: post with the V stop: x 80.0, **14.0 mm in**
   - support: slide plate: x 80.0, **14.0 mm in**

   The cup is clear. Point the lower clamp's wing nut to the front, so its hinge goes to the back instead of 6 mm from the zone. The support isn't clear yet: put the V stop on the clamp bracket's upright, cut the plate back to about x 55 (11 mm clear), and turn the bracket from 45° to about 60° (x 50, 16 mm clear). The clamps' bands clear the coupling by 10 mm, and nothing of the cup turns toward 0°: the toggle's lever is at the front left and its free half swings left. No arm base, reach or stand can come in from the right, so the arm works from the left or the front.

5. **The side port is at 0°, with the couplings.** The KF clamp's wing nut already points the other way (left, 180°) in the design, and the whole left side stays free for the arm.

6. **More room than assumed in front and on the left.** The base rails end about 4 mm behind the axis (not 150 mm in front), and the left one's inside face is 463 mm out (not 388; Dec 30: the 460 and 205 were to the inside faces, and 463 is remeasured). The chamber's front is where the model put it (120 mm ahead), and its underside is 3 mm higher (179). The blue cabinet is 17 mm closer (148 behind), but nothing of the cup or support reaches past y 76, which leaves 72 mm. The handles under the chamber come down to 89 mm above the KF face, higher than the model's cone latches (70), so the arm checks were on the safe side. When a person uses them they sweep out to about ±300 mm, above the KF face; nothing fixed stands there, and the arm must keep out while they're used.

7. **The model is about 58 mm high near the top too.** The lid knob is 1405 mm above the floor by your reading (179 + 980 above the KF face, 246 up), 180 mm left; the model has it 1463 mm up and 160 left. That fits the model's known 56 mm offset at the cone.

8. **The touchscreen is installed, on a swing arm (Dec 30).** E6 is the atomizer's touchscreen; the "not installed yet" note meant some camera screens. It hangs on a two-link arm (a full-motion monitor mount) bolted to the blue cabinet beside the chamber's round right end, with the red rotary switch on its yellow plate just below. From her tapes ([photos G-L](photo_readings_2026-12-30.md)): the wall plate spans about 1.16-1.33 m up (above the tape's lower end: question back 8); the first link (two parallel bars) is about 200 mm between pivots and the second about 140, so the screen's head swings up to about 340 mm from the wall plate's pivots; the screen is about 300 mm tall and 59 deep, its tilt pivot 222 mm below its top edge. So there is no one distance from Mark A: the screen can be swung toward whatever presses it. The Dec 24 arm study drew it fixed on the far side and couldn't reach it; the new base study (waiting on F1) should take the screen's swing into account. Still needed: where the wall plate is from Mark A (added to F7).

9. **E3 is compressed air, not a ground (Dec 30).** The copper line into the cabinet's top is the atomizer's air supply, so it isn't a ground point. F6 starts with the steel conduit (E4), or a ground stud on the atomizer itself.

### Every reading

| Dec 24 item | Current item | What | Reading | The design assumed |
|---|---|---|---|---|
| 2 | 2 | Floor to the KF face (2a) | 246 mm (also on the sketch: "distance from bottom of flange to floor") | 240 (a photo: 244); the catalog cup fits down to 236 |
| 2 | 2 | Mat or edges near Mark A | an antistatic mat, 8.86 mm thick, from Mark A forward the whole 600 mm | nothing on the floor |
| 2 | 2 | Floor flatness (2b) | not measured: no feeler gauges | flat to 5 mm |
| 1 | 3 | Clear room in front, 30, 120 and 210 mm under the face | 400 mm at each depth: the walkway starts there, and it can't be narrowed | about 160 (a photo) |
| 1 | 3 | Width of the lane | 670 mm between the frame's feet | - |
| 3 | 1 | Water couplings | 65.97 mm from the axis to the coupling's closest edge, on the 0° line (right of Mark A); the pipes come close enough to the floor to treat that side as blocked down to it | r 62 at 0°, down to 70 under the face |
| 4 | 7 | Side port's angle | 0° (right), like the couplings | not known; drawn about 140° (back left) |
| 5 | 8 | The KF clamp | unclear: asked for a picture | 26.4 wide |
| 6 | - | Cone flange OD at 0°, 60°, 120° | 74.0, 73.71, 73.7 mm (and 73.71 on the sketch) | 75.89 (Gage, calipers, Dec 4); KF-50 is 75.0 |
| 7 | 4 | Centering ring | unclear: asked for a picture | bore 49.4-50; a photo suggests about 44 |
| 8 | 9 | Is the KF face level | mostly level; no dial indicator, so assume level and repeatable | level, ±2 mm |
| 9 | 10 | The cone's swing-out path | nothing to run into within a 111 mm circle centered on Mark A; the direction isn't given | not known |
| 10 | 11 | Chamber's front face; its underside | 120 mm ahead of the axis; 179 mm above the KF face | 120; 176 |
| 10 | 11 | Handles under the chamber | they hang 90 mm below the underside, which is 240 mm wide; in use they need another 180 mm beyond its edges, left and right | the cone's latches, to 104 under the underside |
| 11 | 12 | Blue cabinet: front; underside | 148 mm behind the axis; 134 mm above the floor | 165 behind; 175 up |
| 12 | 13 | Base rails | left 460 mm, right 205 mm from the axis; top 134, bottom 92 mm above the floor; they end about 4 mm behind the axis | -388 / +326; 110-175 up; 150 ahead |
| 13 | 14 | Ultrasonic tower and its cable | the cable's lowest point 620 mm; the rest unclear: asked for a picture | "left" only |
| 14 | - | Room for the lid station | clear, but a stand there would sit on the mat: give it a base off the mat, or tie it to a wall, rather than balance it on the mat | nothing there |
| 15 | 15 | A free chamber port | unclear: asked for a picture | not known |
| 16 | - | Mount behind the pot | unclear: asked for a picture | not known |
| 17 | - | Mount for the locked sensor | unclear: asked for a picture | not known |
| 18 | 5 | Spare KF parts in the cabinet | unclear: asked for a picture | not known |
| F1 | F1 | Free floor for the arm's pedestal | 1050 mm in front is too far: it keeps people from walking to the rest of the room. Limit: 400 mm from Mark A | 1st choice 450 left, 1050 in front |
| F2 | F2 | Walls | behind: too many cords to use it ("use distance to wall of enclosure from above"); left 3.685 m; right 1.73 m; no outlets in line with Mark A, but extension cords can be run round the machine | - |
| F3 | F3 | Ceiling | the atomizer is 6.603 m tall (as written) and its top is about 1.14 m under the ceiling; some lights, but a large open space (ceiling photos referred to) | the maker's envelope: 1.6 m tall |
| F4 | F4 | The floor itself | bare concrete, some cracks; avoid drilling holes in the floor as much as possible | anchors assumed |
| F5 | F5 | Power | the nearest outlet: 1.15 m back, 1.1 m left, 0.4 m up | - |
| F6 | F6 | Ground | unclear: "not sure where this is" | - |
| F7 | F7 | The furnace lid's knob | 98 cm above the chamber's underside, 7 cm back from it, 18 cm left of Mark A | x -160, y -15, 1463 up |
| F7 | F7 | Its latch | unclear: there are latches in several places (the door's? the cone's?) | - |
| F7 | F7 | The chamber door | the side door, hinged on its back edge, swings on a radius of about 30 cm | on the left face, hinged at the back, 256 wide |
| F7 | F7 | Touchscreen | not installed yet | - |
| F7 | F7 | The big red switch | about 0.97 m back, 1.2 m left, 0.51 m up | - |

Dec 24 items 6, 14, 16 and 17 were only for the twist collar and aren't on the current sheet. The cone flange's OD (74.0, 73.71, 73.7) is round to 0.3 mm and a KF-50 either way; it is 2 mm under Gage's 75.89 of Dec 4, perhaps a chord rather than a full diameter. Nothing in the catalog cup depends on it.

Corrected since, by her answers of Dec 30: the rails' 460 and 205 are to their inside faces (463 remeasured), and the touchscreen is installed ("not installed yet" meant some camera screens).

### Her answers, Dec 30

To the questions about her photos ([`photo_readings_2026-12-29.md`](photo_readings_2026-12-29.md#questions-for-audrey), where they're quoted). In short: the numbers to use for the hoses are the 65.97 mm and "blocked to the floor"; the rest were steps toward them, or are for a place we won't go. Her finished post (late on Dec 30, Provo time) answers 7-9 too, and adds a photo of the hoses from the right and 13 photos of the touchscreen's arm, read in [`photo_readings_2026-12-30.md`](photo_readings_2026-12-30.md).

| Photo question | Asked | Answer |
|---|---|---|
| 1 | A3, 70.145 mm: from the axis to what? | the hose's closest edge, at a point off the tube's largest diameter: a step toward the 65.97, which is the number to use. Not needed |
| 2 | B1, 63 mm, arrow down: from the KF face to the coupling's bottom? | yes; but stay out of that space entirely ("too tight a space to be useful") |
| 3 | B2 and B3, 33.64 and 20 mm: across or along? | diameters; not needed |
| 4 | A1, 166 mm: to the hose's near or far side? | the near side, so the loop's far leg spans 166-184 mm. Not needed: "too messy an area" to go to |
| 5 | Was the 246 mm to the concrete? Where does the mat start? | yes: every height at Mark A is to the concrete; "adjust for the mat accordingly". Where the mat starts: still open |
| 6 | A photo of the hoses from the side or above | the closer hose hangs in the plane through the axis (the 0° line); the other is in the stay-out zone. The photo came with her finished post, "in case we have to revisit it later" ([`photo_readings_2026-12-30.md`](photo_readings_2026-12-30.md), photo F) |
| 7 | The rails' 460 and 205: inside faces or centers? | inside faces; remeasured, about **463** and 205. The 670 between the feet is a little more because of the soft feet |
| 8 | E3's copper line: ground or gas? | **compressed air** into the atomizer: not a ground |
| 9 | E6: the touchscreen the sheet calls "not yet installed"? | yes, it's the touchscreen, and it is installed; the note meant some camera screens that aren't. It's on a swing arm, so its distance from Mark A varies (13 photos of the arm: photos G-L) |

### Questions back

1. Where does the mat start: how far in front of Mark A, straight ahead and 225 mm to the left? (Its first half, whether the 246 mm was to the concrete, is answered: yes.)
2. F3: the atomizer's height is written as 6.603 m. The maker's envelope is 1.6 m, so is it 1.603 m? Then the ceiling is about 2.74 m up, which the block courses in the ceiling photo agree with (about 2.6-2.7 m).
3. F2: "use distance to wall of enclosure from above": which distance is that?
4. F7: the knob is "7 cm back from underside of chamber": back from the chamber's front face? (Taken that way here.)
5. Does the cone swing out at all? If it never moves, skip item 10 and the repeatability half of item 9.
6. The photo questions in [`photo_readings_2026-12-29.md`](photo_readings_2026-12-29.md#questions-for-audrey): all nine are answered (above).
7. The big red switch on the Dec 29 sheet (about 1.2 m left, 0.97 m back, 0.51 m up): is it a different switch from the red rotary switch under the touchscreen? That one is on the right of the chamber, about 0.99-1.07 m up (photos G and H).
8. Photo H (8214): does the tape start on the floor, or on the base rail? The heights of the touchscreen's wall plate and the red switch are read from it.

### Still to measure, with picture guides

All of this, with the questions above, is on a two-page sheet for the next visit: [`measuring_sheet_visit2.pdf`](measuring_sheet_visit2.pdf) (`measuring_sheet_visit2.py`). Item 1, the hoses, is done: her answers of Dec 30 replace the photo it asked for.

| Current item | Dec 24 item | What's left | Guide |
|---|---|---|---|
| 2 | 2 | where the mat starts (question 1); flatness: drill bits under the level will do as gauges |  |
| 3 | 1 | the floor to the left and right of the cone, out to the rails: anything on it besides the mat? |  |
| 4 | 7 | the centering ring: the cup is off now (Dec 30), and the ring may be stored with it | [`centering_ring_guide.png`](out/img/centering_ring_guide.png) |
| 5 | 18 | spare KF parts in the cabinet | [`kf_spares_guide.png`](out/img/kf_spares_guide.png) |
| 6 | - | how to tie the support down without drilling: a photo of the left rail's front end |  |
| 7 | 4 | how far the side port sticks out | [`kf_clamp_guide.png`](out/img/kf_clamp_guide.png) (top) |
| 8 | 5 | the KF clamp: stamp, two widths (with the cup off, it may be stored with the cup) | [`kf_clamp_guide.png`](out/img/kf_clamp_guide.png) |
| 10 | 9 | whether the cone swings out (question 5) |  |
| 14 | 13 | the ultrasonic tower and its cable | [`ultrasonic_tower_guide.png`](out/img/ultrasonic_tower_guide.png) |
| 15 | 15 | a free chamber port for a pressure switch (robot only) | [`chamber_port_guide.png`](out/img/chamber_port_guide.png) |
| 16 | - | room for the toggle to open, left of the cone |  |
| 17 | - | the melt rate, from a run log (at a desk) |  |
| F1 | F1 | free floor beside the atomizer, inside the 400 mm line (left first) | the plan above |
| F6 | F6 | a ground point (E4's conduit first: E3 is compressed air), and ohms to the frame | [`ground_guide.png`](out/img/ground_guide.png) |
| F7 | F7 | the furnace lid's latch; where the touchscreen arm's wall plate is from Mark A (photos G-L give its height) | [`latch_guide.png`](out/img/latch_guide.png) |

