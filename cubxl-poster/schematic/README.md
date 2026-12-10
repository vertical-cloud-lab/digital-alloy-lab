# CubXL schematic, with the under-deck magnetic stirrer

Asked for on [#306](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/306) (2026-12-10):
the annotated CubXL schematic, updated to show the magnetic stirrers, for Jarrett's ME EN 497R
poster and TMS 2027. Later the same day it was made taller at the same width (6.5 × 4.0 in, was
6.5 × 3.2 in) to fill more of its poster column. So that the machine itself fills the extra
height, the view looks down more steeply (38°, byu-vcl's is 24°) and the labels wrap onto two or
three lines. The labels say the same things as before. The 6.5 × 3.2 in version is this folder at
[`5b5e287`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/5b5e287/cubxl-poster/schematic).

![CubXL schematic with the under-deck stir module](cubxl_schematic.png)

This is byu-vcl's schematic from [PR 308](https://github.com/vertical-cloud-lab/byu-vcl/tree/964a711/docs/cubxl-schematic)
(drawn 2026-10-28 for the ONR YIP Equipment attachment), with one addition: the under-deck stir
module of [byu-vcl PR 348](https://github.com/vertical-cloud-lab/byu-vcl/pull/348) and its callout.
**Everything else is as drawn on 2026-10-28**, including the deck layout and the other callouts,
and wasn't re-checked here. The evidence for those callouts is in
[byu-vcl's README](https://github.com/vertical-cloud-lab/byu-vcl/blob/964a711/docs/cubxl-schematic/README.md).

| File | What it is |
| --- | --- |
| [`cubxl_schematic.pdf`](cubxl_schematic.pdf) | Vector, 6.5 × 4.0 in, Times New Roman embedded (TrueType) |
| [`cubxl_schematic.png`](cubxl_schematic.png) | 1950 × 1200 px, 300 dpi |
| [`draw_cubxl_schematic.py`](draw_cubxl_schematic.py) | Draws both: `python cubxl-poster/schematic/draw_cubxl_schematic.py` (matplotlib, numpy; Times New Roman must be installed, e.g. `ttf-mscorefonts-installer`). The size is `FIG_W_IN, FIG_H_IN` and the view angle `EL`. At 6.5 × 3.2 in, 24° and one-line labels (as at `5b5e287`), it rebuilds byu-vcl's PNG pixel for pixel apart from the stirrer. |
| [`deckcam-2026-12-10-095301Z.jpg`](deckcam-2026-12-10-095301Z.jpg) | The deck on 2026-12-10, from the CubXL's deck camera (a read-only snapshot; nothing moved) |

## Caption

> **Figure X.** The CubXL, a Genmitsu PROVerXL 4030 V2 gantry driven by the open-source CubOS
> software from a Raspberry Pi 5 on its tool head. Solid callouts mark capabilities already run on
> the hardware: electromagnetic decapping and recapping with an IR capture check, pipetting with
> an Opentrons P20 including tip pickup and ejection, two head-mounted cameras, magnetic stirring
> with the fan and drive magnets under the deck and the vial standing on it, a hardware E-stop,
> and a potentiostat beside the deck that is operated remotely and so far validated on dummy
> cells. Dashed gray callouts mark planned additions, a copper corrosion cell and an OpenRAMAN
> Raman dock; every run is launched remotely.

The only change from byu-vcl's caption is the clause on stirring.

## Evidence for the new callout

| Callout | What has run on the CubXL | Evidence |
| --- | --- | --- |
| **Magnetic stirring, drive under the deck** | The fan, its magnet carrier and a Hall sensor hang under the 9 mm deck, so the deck is the spacer, and the vial stands on the deck in a collar clamped through the slots. First run 2026-11-24: through CubOS's `stir` command it held 600–630 rpm, and driven straight from the Uno it reached 870–1080 rpm. **Hands-off, it started from rest only once in nine tries.** Ben traced that to the magnet carrier catching on the frame's bore, and the v2 frame widens the bore. The on-deck version before it ran through CubOS on 2026-11-17 to 11-19, where Ben saw it stir ("it was pulsing") until shorted wires stopped it. | [run record, 2026-11-24](https://github.com/vertical-cloud-lab/byu-vcl/blob/70db555/cubos/results/stir_under_deck_20261124/README.md) · [run report on PR 348](https://github.com/vertical-cloud-lab/byu-vcl/pull/348#issuecomment-7147003381) · video [`x3PcckP6Dm4`](https://youtube.com/shorts/x3PcckP6Dm4) (2026-11-24) · [Ben: "generally works a lot better", and the cause](https://github.com/vertical-cloud-lab/byu-vcl/pull/348#issuecomment-7147364427) · [Ben, 2026-11-18](https://github.com/vertical-cloud-lab/byu-vcl/pull/348#issuecomment-6994903235) · design: [`under-deck/README.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/70db555/hardware/vial-stirrer-cubxl/under-deck/README.md) · CubOS side: [`stirrer-approach-1.patch`](https://github.com/vertical-cloud-lab/byu-vcl/blob/70db555/cubos/patches/stirrer-approach-1.patch) |

It is a solid callout, like the others, because it has run through CubOS on the CubXL. If the
poster needs to be exact about it, "magnetic stirring (prototype)" in the label, or "a first
stir module" in the caption, says the start from rest isn't reliable yet.

## The stir module on the drawing

- **What's drawn**, from the design: on the deck, a printed collar (the 9-vial holder's cup with no
  floor, 17 mm tall, on two 12 × 44 × 3 mm bars over the slot columns, with its two clamp screws),
  the vial standing on the deck inside it, and a magnetic cap like the other vials. Under the deck,
  the frame (3.8 mm) against the deck's underside, then the base with the fan, 23.8 mm down in all,
  over 49 × 44 mm. The magnet carrier and its two magnets are in the script too, but from this
  angle the cup hides them.
- **Under the deck means seen through it.** Those parts are veiled toward the deck's color, and
  the deck's slots are drawn over them.
- **Where:** midway between two slot columns and two slot rows, where the design puts every
  module, one slot column +X of the vial holder, level with vials 1 and 2. On 2026-11-24 it stood
  in front of the vial holder's first vial (deck file: x 151, y 45), with the holder further back
  than in October. The drawing keeps October's layout, so the module is in the nearest free cell.
- **Colors:** the collar and frame are white, as the 2026-11-20 parts that ran were. The two v2
  modules are black PLA.

## Still out of date for a March poster

- **Only one stir module is drawn: the one that has run.** Two v2 modules (wider bore, a hole for
  the Hall sensor, the cable out of the −X side) were printed on 2026-11-30 and aren't assembled
  yet ([print record](https://github.com/vertical-cloud-lab/byu-vcl/blob/70db555/hardware/vial-stirrer-cubxl/print/2026-11-30-a1mini-under-deck-v2/README.md)).
  Once they run, add their cells to `STIR_XYS` in the script: the design puts them in a column
  along Y, one row apart.
- **The deck has been rearranged since October.** Today's frame shows a large white cylinder, a
  white three-cup holder, a white block with brass inserts, a white two-row rack, the black 9-vial
  holder with three vials, and a white collar with a black-capped vial at the front left.
- **The other callouts date from 2026-10-28.** Before TMS, check the potentiostat, the
  OpenRAMAN dock and the Cu corrosion cell callouts against what has happened since.
