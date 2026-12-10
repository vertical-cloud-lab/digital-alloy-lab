# Enclosure, frame and gantry: how true each part is (#350)

Each part of this subsystem is graded by its best source:

| Grade | Source |
|---|---|
| **A** | the vendor's CAD (STEP), measured, redrawn in our code, and checked against the file (`ef_verify.py`) |
| **B** | the vendor's dimensioned drawing or datasheet |
| **C** | scaled photos (the photo and the known dimension named) |
| **D** | an envelope (a box or cylinder of about the right size) |

Every source was read on **2026-12-10**. None of the vendor files may be redistributed (see [Licenses](#licenses)),
so none is committed. `fetch_vendor.py` downloads them into `/tmp/ef-vcad` and checks each one's sha256, and
`ef_verify.py` compares our models with them.

## The vacuum cube (FT-1V): `ef_cube.py`

| Part | Grade | Source | Check against the vendor file |
|---|---|---|---|
| Frame P107540, 12 × 12 × 12 in. | **A** | [P107540.step](https://www.idealvac.com/files/cad/P107540.step) | ours − theirs 0.12 %, theirs − ours 2.22 % |
| Blank plate P108171 (×5, and the door) | **A** | [P108171.step](https://www.idealvac.com/files/cad/P108171.step) | 0.87 % / 0.04 % |
| Hinge P106868 (×2 on the door) | **A** | [P106868.step](https://www.idealvac.com/files/cad/P106868.step), placed as in [P109184.step](https://www.idealvac.com/files/cad/P109184.step) | 3.9 % / 3.6 % (theirs turned shut, below) |
| Quick knob P107936 (×4 on the door) | **A** | [P107936.step](https://www.idealvac.com/files/cad/P107936.step), placed as in P109184 | volume +38 % (the knob's moulded underside is simplified) |
| O-ring P108428 (one per plate) | **A** | P109184 (its position and size: 3.53 mm cord, 265.76 mm outside) | drawn as the vendor draws it |
| 1/4-20 × 5/16 in. SHCS (16 per plate) | **A** | P106868 and P109184 (head 9.53 × 6.35, 3/16 hex) | |
| KF-25 bulkhead U-clamp P108102 | **A** | [P108102.step](https://www.idealvac.com/files/cad/P108102.step) | volume −9.5 % |
| KF-25 bulkhead port (bored in a plate) | **A** | [P108174.step](https://www.idealvac.com/files/cad/P108174.step) | |

What the vendor files told us that the old model had wrong:

- **The opening is 256.54 mm (10.10 in) square with R11.43 corners**, not 266 mm. Each face has a 45° lead-in from
  274.32 mm (R20.32) at the face to the opening 8.89 mm deep. The cassette clears it by 5.77 mm a side.
- **A plate is 7.62 mm of flange plus a 7.62 mm boss**, so the inside of the frame starts 15.24 mm below a
  plate's outer flange face, not 22.9 mm. Four grip ribs and four corner bosses stand 7.62 mm proud of the flange.
- **Every edge of the frame carries four T-pockets** (at ±44.5 and ±108.0 mm along it, each milled from one of the
  edge's two faces, alternating), 48 in all. They take 0.24 litre of aluminum out of the frame.
- **Ideal Vacuum's hinge file draws its second leaf 23.0° open.** Turned shut about the pin, the leaf's two screws
  land on the next plate's screw line (139.7 mm from its centre) to within 0.01 mm, so the closed pose is certain.
  Shut, that leaf is a 6.35 mm plate (its screw heads 1.27 mm more) on the next plate's flange, from the edge to
  17.5 mm in. On a bottom hinge it would sit exactly where the bottom plate rests on the front T-slot rail, so FT-1V
  hinges its door on the left edge instead.
- **The door has no screws.** Its 16 counterbored holes are the plate's, but only four take the quick knobs' studs,
  into the frame's inserts; the knobs' links pivot on screws in the flange's 1/4-20 taps, 25.4 mm away.
- **The O-ring** sits round the boss's root, its cord's centre 3.3 mm under the frame's face, as Ideal Vacuum's own
  assembly places it. Uncompressed it overlaps the plate's boss by up to 0.95 mm; we draw it as they do.

Not drawn: the 0.5 mm features that take the frame's bounding box to 305.82 mm, a small relief at each of the
frame's eight inside corners (0.3 cm³ each), and the threads.

## Licenses

| Vendor | Terms | So |
|---|---|---|
| Ideal Vacuum | The site's [Terms & Conditions](https://www.idealvac.com/tcs.pdf) (sha256 `3c8e09ba…`) license its software only; the CAD files carry no license. | Nothing grants redistribution: fetch script plus our own models |
