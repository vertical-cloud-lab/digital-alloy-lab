# CB 154's doors, and what CuDED-1's 850 mm frame needs (decision 10)

For [issue 512](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/512), item 4: record CB 154's door
widths if any public drawing or earlier thread has them, since the CAD's 850 mm frame depth depends on them (decision 10
in [`../decisions.md`](../decisions.md)). 2026-12-17.

## What is recorded

**No door in CB 154 has a tape-measured clear width** (door open to 90°, stops in place). What exists, all public, read
2026-12-17:

| Door (compass as the plan's north arrow) | Annotated plan, jamb to jamb | Scaled off the plan (wall gap; leaf as drawn) | A student's tape sketch | byu-vcl PR 441's room model |
|---|---|---|---|---|
| Main entrance, west wall, from corridor 101 | **3.86 ft (1,177 mm)** | about 45 in; leaf 46.5–48 in | "Entrance Door 48"" | a 36 in leaf in a 3.8 ft opening (assumed, not measured) |
| 154-1, north wall (sealed; the transformer stands by it) | none | about 48 in; leaf about 51 in | "Locked Door 52"" | 3.9 ft opening |
| 154-2, east wall, to room 123 (both disconnects hang by it) | none | 33–34.5 in; leaf 34.5–36 in | "Door 40"" | a 36 in leaf in a 3.0 ft opening |
| Into 154A, south wall | none | about 36 in; leaf about 37.5 in | "Door 36"" | 3.0 ft opening |
| The containment enclosure's strip doorway (vinyl slats, no door leaf) | none | (not on the plan) | none | 4.3 ft from photos (up to about 5 ft), or 1.7 m with its head at 2.3 m from camera poses (estimates) |
| Outside the room | corridor 101 7.94 ft wide; the east corridor 7.89 ft; the pair of doors from it into room 123, 5.87 ft jamb to jamb | | | |

Sources:
- **The annotated plan:** [`cb154-annotated.pdf`](https://github.com/vertical-cloud-lab/byu-vcl/blob/main/cb154-annotated.pdf)
  in byu-vcl, a BYU Facilities Planning Revit plot (CB 1st floor, 2024-12-06, 1 in. = 25 ft) with red dimensions added
  in January 2026 "to help with planning for bringing equipment in (i.e., to get clearance measurements)"
  ([byu-vcl issue 31](https://github.com/vertical-cloud-lab/byu-vcl/issues/31)). A check of the extension lines puts
  the 3.86 ft on the two jambs of the main entrance (30.5 px at 8.0 px/ft, so 3.81 ft, within half a pixel).
- **Scaling the plan:** [`cb154.pdf`](https://github.com/vertical-cloud-lab/byu-vcl/blob/main/cb154.pdf) at its native
  1.5 in. per pixel, so about ±3 in. on a width (this study's estimate). This repo's Class D extinguisher model
  (branch `claude/issue-126-20261119-2136`, `lab-safety/class-d-extinguisher/model.py`) read the same openings as 3.86,
  3.91, 3.00 and 3.10 ft.
- **The sketch:** a student's notebook page, ["Here are the measurements for the
  lab"](https://github.com/vertical-cloud-lab/byu-vcl/issues/7#issuecomment-3787027938) (2026-01-22). It doesn't say
  whether a figure is the leaf, the opening or the frame's outside; 154-2's 40 in. is wider than its leaf on the plan,
  so those figures are probably the frames' outside.
- **byu-vcl PR 441** (the room's render, head 32cb492): its scene file `docs/lab-tour/scene/lab.js` and its
  [comment on the strip doorway](https://github.com/vertical-cloud-lab/byu-vcl/pull/441#issuecomment-7301998314)
  ("The doorway width is an estimate") and the [camera-pose fit](https://github.com/vertical-cloud-lab/byu-vcl/pull/441#issuecomment-7358754838).

**What follows for the 850 mm frame.** The 3.86 ft annotation is the main entrance's width jamb to jamb: 46.3 in.
(1,177 mm). Read as the inside of the door frame, it fits a leaf of about 46 in.; read as the wall opening the frame
sits in, a 42–44 in. leaf, and the sketch's "48"" would then be the frame's outside. Either way the leaves scaled off
the plan read high (at all four doors the scaled leaf is wider than its wall gap, which can't be). The clear width
with the door open is then roughly **38–44 in. (965–1,120 mm)**, which covers both readings (estimate: a leaf clears
2–4 in. less than its width, as a 36 in. leaf clears 32–34 in., so the 46.3 in. less about 2.5 in. if it is the
frame's inside, or up to 8.5 in. with the frame too if it is the wall opening). That passes the 850 mm frame (871 mm
with its door hardware) with about 95–250 mm to spare. If PR 441's 36 in. leaf were right instead, the clear width
would be about 32–34 in. (813–864 mm), and the frame might not pass. The strip doorway (1.3–1.7 m wide, estimates)
passes it either way, and the route in from the building's dock is not recorded anywhere public. So the frame stays at
850 mm, pending one tape measurement of the main entrance.

## What the machine needs to pass

From [`../cad/README.md`](../cad/README.md) (section 2 and section 8) and
[`../design/architecture.md`](../design/architecture.md) §1:

| Part | Width x depth | Height | Passes a door with |
|---|---|---|---|
| The welded frame, skins on | 1,000 x 850 mm (871 mm with the door's hardware) | 1,600 mm without the bolt-on hood (1,450 mm in the rack variant, estimate: its lower bay is 150 mm shorter) | **a clear width of about 870 mm or more**, in any orientation: 850 mm is its smallest dimension |
| The whole machine (hood, feeder shelf, gas panel on) | 1,320 x 871 mm | 2,142 mm (rack variant 1,992 mm) | not under a door closer at 1,980 mm upright (the 2,142 mm one not through a 7 ft, 2,134 mm door either): take the hood off |
| The hood | 660 x 610 mm | | any door |
| The feeder shelf | 320 x 830 mm | | any door |
| The 24U rack (rack variant) | 600 x 1,000 mm | about 1,200 mm | any door |

**Against the code minimum and a typical door:**
- The 2010 ADA Standards require a clear width of only **32 in. (815 mm)**, measured between the face of the door and
  the stop with the door open 90°, and let door closers and stops hang down to **78 in. (1,980 mm)**
  ([§404.2.3 and §307.4](https://www.access-board.gov/ada/), read 2026-12-17). A door built to the minimum would stop
  the frame by 56 mm (815 mm against the 871 mm it needs with its door hardware; 35 mm against the bare 850 mm).
- A 36 in. leaf typically clears about 32–34 in. (813–864 mm; estimate, as `../cad/README.md` has it). So a single
  36 in. door passes the 850 mm frame only if it measures at least 34.3 in. (870 mm), and then with almost no room for
  the movers' hands or a dolly's wheels.
- A 42 in. leaf, a pair of doors, or a door with an inactive leaf that opens passes easily.
- **Height is not the problem once the hood is off:** the frame body is 1,600 mm tall. With the hood on, the machine
  is taller than a door closer at 1,980 mm.

## What to do

1. **Measure before the frame is welded** (question F1 in [`facilities-questions.md`](facilities-questions.md), item 6 of the request): the
   clear width with each door open to 90° and its stops in place, the clear height under the closer, and the same for
   the containment enclosure's strip-door opening, along the route from the loading dock to the DED's spot.
2. **If the clear width is under about 900 mm,** don't weld the frame as one piece. Splitting it into the chamber and
   the lower bay doesn't help by itself, since both pieces stay 850 mm deep. Either:
   - **make the frame 800 mm deep** (the brief's module rule), which takes 50 mm out of the 750 mm-deep chamber or its
     walls, and re-run the CAD checks;
   - or **build the frame in the room** from bolted or welded subassemblies no deeper than the door allows.
3. **Ping 8** (the enclosure's reconstruction child) owns the frame's geometry; this note only records the constraint.
