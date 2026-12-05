# The corrosion setup: a walkthrough (2026-12-03)

Ben asked on [#264](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264) for "a video walking
me through the entire setup". **[`walkthrough.mp4`](walkthrough.mp4)** (5 min 35 s, 1280 × 720) shows the
copper corrosion setup on the CubXL as this PR has it on 3 Dec 2026: the deck from above, what one spot does,
every printed part and how it goes together, setting up the deck, one spot run step by step, the bench cell,
and what's left to do.

It replaces two older videos as the overview.
[`build-from-scratch.mp4`](../build-animation/README.md) (9 Nov) and
[`cubxl-cu-spot.mp4`](../copper/README.md) (28 Oct) draw the setup as it was then:

- no deck keys;
- the shallower tray;
- the stir modules standing on the deck;
- the 16.6 mm reference with a pin on top.

**Nothing has been assembled yet.** The side cards say where each part stands, as of 3 Dec:

| Chip | Means |
| --- | --- |
| PRINTED ON THE H2D | On the 1 Dec H2D plate (white PETG, 42 pieces), printed |
| REPRINTING: 0.2 MM NOZZLE | Printed, but going back on the H2D with supports and the 0.2 mm nozzle (Ben, 3 Dec): the two electrode caps, three carriers, the coupon tray and all seven lids, 13 pieces. The tube rack stays as printed. The plate is in [`bom/h2d/reprint-0.2/`](../bom/h2d/reprint-0.2/) |
| ARRIVED | In by 3 Dec (Ben's photos): the four Digi-Key lines (the CPG-37 pins, the copper tape, and the dummy cell's resistor and capacitor), the Pt wire and the Belden cable |
| SHIPPED | The custom reference (ME order 13760) |
| ORDERED | Ordered, arrival not logged in [`build-log.md`](../build-log.md) |
| IN THE LAB | Already in the lab before this PR: vial caps, the 9-vial holder, tip rack 1, heat-set inserts |
| CUT FROM STOCK | Made from bar or rod on hand |
| NOT ORDERED YET | Still to order |
| 1 OF 4 BUILT | Stir module A is built; B and C are printed; D needs a third set |
| HOW TO, CHECK | A step to follow, and a check to make before relying on it |

![One frame from each chapter](walkthrough-sheet.png)

## Chapters

| Starts | Chapter |
| --- | --- |
| 0:07 | **1.** The deck from above: coupon tray, cup block, the four stir modules, the 9-vial holder, tube rack, both tip racks and the tip waste; the head's capper, P20 pipette and camera; the EZstat-Pro and its PC beside the CubXL |
| 0:34 | **2.** What one spot does: a spot of seawater about 4 mm across on a polished piece, a reference and a counter dipped in from above. About 67 min a spot, 9 tubes a night |
| 0:48 | **3.** The 1 Dec H2D plate, what the lab already had, and the parts going back on with the 0.2 mm nozzle |
| 1:07 | **4.** A well lid: the counterbore's ceiling, the brass pins, the copper-foil pads, the two magnets inside |
| 1:22 | **5.** The electrode cap: the counterbored pin holes, steel slugs, CPG-37 pins, the Pt coil on its carrier, the custom reference, the leads, the steel disc, an index mark |
| 1:54 | **6.** The coupon tray: inserts, 12 pogo pins, four keys, the bus to the JST plug. Then loading a station: piece, O-ring, lid, two screws |
| 2:26 | **7.** The clip-in deck keys: press one into its part, push the part down until the barbs clip under the deck. PETG is untested |
| 2:44 | **8.** The under-deck stir modules (byu-vcl#348): the drive under the deck, the collar and vial on top, four in a column at x 75 |
| 3:04 | **9.** Setting up the deck: each part onto its keys, in order, then the cable; then teach the positions |
| 3:42 | **10.** Wiring the EZstat-Pro: the bus, the JST plug and shielded cable, which lead goes where, the dummy cell and checks C1–C6 |
| 3:56 | **11.** One spot, step by step, as copper protocol §4 runs it: fill, leak check, cap on, measure (OCP, LPR, rest, +50 mV hold, OCP; no EIS), cap off and rinse, collect, acidify, image |
| 5:01 | **12.** The bench cell the wells are calibrated against: clamp plate, reference coupon, AS568-013, 250 mL of seawater, graphite counter, Ossila reference |
| 5:17 | **13.** What's next, in order: reprint and check the fits, assemble, bench tests 1–6, order the rest, set up the deck, software and wiring, first runs |

The middle of the spot chapter as a GIF: [`walkthrough-spot.gif`](walkthrough-spot.gif). The start times are also in
[`chapters.json`](chapters.json).

## What is drawn from CAD, and what isn't

**Drawn from this repo's CAD, at its size and in its place:**

- Every printed part, from the PR's STL files in `bom/cad/` and `copper/cad/`, in the deck frame they're
  drawn in.
- The H2D plate is `bom/h2d/make_h2d_plate.py`'s layout.
- The deck plate's pill slots are on [`bom/cad/deck_keys.py`](../bom/cad/deck_keys.py)'s grid (X = 12.5 + 25 n,
  Y = 45 m), 10 mm thick.
- Every clip-in key is `deck_keys.placed_key()` in its pocket.
- The stir modules are byu-vcl#348's under-deck ones, at [`stirrers/deck_stir.py`](../stirrers/deck_stir.py)'s
  places.
- The CubXL frame, the head and the capper come from [`copper/render_cubxl_cu.py`](../copper/render_cubxl_cu.py),
  with the capper's three STEP files from byu-vcl.
- The bought parts use `build-animation/parts_lib.py`'s vendor sizes: the pogo pins, inserts, screws, O-rings,
  vials, tips and JST plug.

**Schematic or estimated:**

- **Deck positions.** They're the PR's proposals in Ben's 2026-10-02 deck frame, and the slot grid is a best
  estimate. Every position has to be re-jogged (chapter 9 says so).
- **Head offsets.** The pipette (+55, +11 mm from the capper) and camera (−40, +10 mm) are estimates,
  to be measured on the head.
- **The spot chapter runs fast.** Each move takes about a second. The 52 minutes of measurement take 9 s, and
  eight P20 transfers are shown as one.
- **The liquid levels and colours** are only illustrations.
- **The EZstat-Pro, the PC and the cable routes** are boxes and lines.
- **The custom reference** is drawn from its order: a 15.5 mm barrel with a bare silver wire bent into the
  cap's groove. It hasn't arrived, so nothing about it is checked.
- **The PETG keys are untested** (chapter 7). Ben's keys on byu-vcl#354 were PLA.

## Files

| File | What |
| --- | --- |
| [`walkthrough.mp4`](walkthrough.mp4) | The video, H.264 at CRF 26, 30 fps |
| [`walkthrough-sheet.png`](walkthrough-sheet.png) | One frame from each chapter |
| [`walkthrough-spot.gif`](walkthrough-spot.gif) | The middle of the spot chapter, at 5 fps: the cap set on S1, the 52 min measurement, the cap lifted off and rinsed |
| [`chapters.json`](chapters.json) | Each chapter's start time and length |
| [`render_walkthrough.py`](render_walkthrough.py) | Makes all of the above. The engine (keyframed objects, cards, tags) is [`../build-animation/render_build.py`](../build-animation/render_build.py) |

## To run

This was run on the GitHub Actions runner (Ubuntu 24.04, Python 3.12, PyVista 0.49, VTK 9.6, CadQuery 2.8,
Pillow 13), from this folder. Fetch the capper's STEP files pinned, as
[`../build-animation/README.md`](../build-animation/README.md#to-run) does. The rendered deck plate and keys are
cached in `/tmp/walkthrough-cache`.

```bash
pip install pyvista gmsh cadquery matplotlib imageio imageio-ffmpeg numpy pillow trimesh shapely
# four parallel parts (about 15 min on 4 cores; the spot chapter is the longest), then join them, re-encode, and make the sheet, the GIF and chapters.json
for i in 0 1 2 3; do
  xvfb-run -a -s "-screen 0 1400x900x24" python render_walkthrough.py --capper-cad /tmp/byu-vcl-capper-cad --part $i/4 &
done; wait
python render_walkthrough.py --assemble
# chosen moments of one chapter, as stills in _stills/
xvfb-run -a python render_walkthrough.py --capper-cad /tmp/byu-vcl-capper-cad --only Spot --at 5,20,45
```

Pillow 13 draws text fully opaque whatever its alpha, on an RGB image with an RGBA draw. So the script draws
faded text through a mask (`_text`). Without it, every card's text pops in ahead of its box.
