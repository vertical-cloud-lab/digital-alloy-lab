# CB 154's doors, and what CuDED-1's 850 mm frame needs (decision 10)

For [issue 512](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/512), item 4: record CB 154's door
widths if any public drawing or earlier thread has them, since the CAD's 850 mm frame depth depends on them (decision 10
in [`../decisions.md`](../decisions.md)). 2026-12-17.

## What is recorded

DOORS_RECORDED

## What the machine needs to pass

From [`../cad/README.md`](../cad/README.md) (section 2 and section 8) and
[`../design/architecture.md`](../design/architecture.md) §1:

| Part | Width x depth | Height | Passes a door with |
|---|---|---|---|
| The welded frame, skins on | 1,000 x 850 mm (871 mm with the door's hardware) | 1,600 mm without the bolt-on hood (1,450 mm in the rack variant, estimate: its lower bay is 150 mm shorter) | **a clear width of about 870 mm or more**, in any orientation: 850 mm is its smallest dimension |
| The whole machine (hood, feeder shelf, gas panel on) | 1,320 x 871 mm | 2,142 mm (rack variant 1,992 mm) | not through a 7 ft door upright: take the hood off |
| The hood | 660 x 610 mm | | any door |
| The feeder shelf | 320 x 830 mm | | any door |
| The 24U rack (rack variant) | 600 x 1,000 mm | about 1,200 mm | any door |

**Against the code minimum and a typical door:**
- The 2010 ADA Standards require a clear width of only **32 in. (815 mm)**, measured between the face of the door and
  the stop with the door open 90°, and let door closers and stops hang down to **78 in. (1,980 mm)**
  ([§404.2.3 and §307.4](https://www.access-board.gov/ada/), read 2026-12-17). A door built to the minimum would stop
  the frame by 35 mm.
- A 36 in. leaf typically clears about 32–34 in. (813–864 mm; estimate, as `../cad/README.md` has it). So a single
  36 in. door passes the 850 mm frame only if it measures at least 34.3 in. (870 mm), and then with almost no room for
  the movers' hands or a dolly's wheels.
- A 42 in. leaf, a pair of doors, or a door with an inactive leaf that opens passes easily.
- **Height is not the problem once the hood is off:** the frame body is 1,600 mm tall. With the hood on, the machine
  is taller than a door closer at 1,980 mm.

## What to do

1. **Measure before the frame is welded** (question G1 in [`facilities-questions.md`](facilities-questions.md)): the
   clear width with each door open to 90° and its stops in place, the clear height under the closer, and the same for
   the containment enclosure's strip-door opening, along the route from the loading dock to the DED's spot.
2. **If the clear width is under about 900 mm,** don't weld the frame as one piece. Either:
   - **bolt the lower bay to the chamber frame**, so the machine moves in two pieces, each under 850 mm deep only if
     the split is also across the depth (it isn't: both pieces are still 850 mm deep), so this alone does not help;
   - **make the frame 800 mm deep** (the brief's module rule), which takes 50 mm out of the 750 mm-deep chamber or its
     walls, and re-run the CAD checks;
   - or **build the frame in the room** from bolted or welded subassemblies no deeper than the door allows.
3. **Ping 8** (the enclosure's reconstruction child) owns the frame's geometry; this note only records the constraint.
