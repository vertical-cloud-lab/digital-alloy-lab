# CubXL poster: photos of the gantry and the stir module's CAD

**The poster itself is in [`better-poster/`](better-poster/README.md)** (11 Dec 2026): the #betterposter layout with the billboard on the left and four panels, as a PDF for HIYER's page and for a 48 × 36 in board. The folders below are the pieces made for it earlier: [`schematic/`](schematic/README.md) (the annotated CubXL with the stirrer), [`workflow/`](workflow/README.md) (how a run goes) and [`stir-module/`](stir-module/) (renders and a STEP of the v2 stir module).

Asked for on [#306](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/306) (2026-12-01):
the newest pictures of the CubXL gantry and the latest CAD of the stirrers, for Jarrett's ME EN 497R
poster, which Ben, Sterling and Jarrett may reuse at TMS 2027 (Orlando, March 14–18).

## Photos of the CubXL

| Taken | By | What it shows | Size | Where |
|---|---|---|---|---|
| 2026-12-01, 09:51 UTC | the CubXL's deck camera | the deck today, from above: the vials, the stir collar and the head's wiring | 1280 × 720 | [`deckcam-2026-12-01-095145Z.jpg`](deckcam-2026-12-01-095145Z.jpg) |
| 2026-11-24, 23:07 UTC | the deck camera | the deck before the first under-deck stir test | 1280 × 720 | [byu-vcl PR 348](https://github.com/vertical-cloud-lab/byu-vcl/blob/467ced4/cubos/results/stir_under_deck_20261124/frames/230700Z_deckcam_before.jpg) |
| 2026-10-08 | Ben | the head, with its two cameras (the newest photo a person has taken) | 3024 × 4032 | [byu-vcl #133](https://github.com/vertical-cloud-lab/byu-vcl/issues/133#issuecomment-6069780374) |
| 2026-09-25 | Jarrett | the whole machine, three-quarter view | 4284 × 5712 | [byu-vcl #133](https://github.com/vertical-cloud-lab/byu-vcl/issues/133#issuecomment-5836841107) |
| 2026-09-22 | Ben | the whole machine from the front, just after the move to CB 154 | 4032 × 3024 | [byu-vcl #133](https://github.com/vertical-cloud-lab/byu-vcl/issues/133#issuecomment-5769300117) |

The full-resolution files are the ones the links open. They aren't copied here.

- **The newest whole-machine photo is from 25 September.** Since then the head has gained its two
  cameras (8 October), and the stir modules have gone under the deck (24 November). For TMS, a new
  photo of the whole machine is worth taking. Ben's 22 September shot is a good model: straight on,
  deck lit, landscape, with the shelf above cropped out.
- **The deck camera only looks down at the deck.** Use its frames for "what the robot sees", not as
  the main picture.

### Other figures and videos that already exist

- **Annotated schematic of the CubXL**, with callouts for what has been built and tested: vector PDF
  and 300 dpi PNG on [byu-vcl PR 308](https://github.com/vertical-cloud-lab/byu-vcl/tree/964a711/docs/cubxl-schematic)
  (2026-10-28, open). It was drawn before the stir modules existed, so they aren't on it.
- **Videos** on the lab's YouTube channel: the [demo short](https://youtube.com/shorts/vPCfPpj7zpE)
  Sterling picked on [byu-vcl #200](https://github.com/vertical-cloud-lab/byu-vcl/issues/200#issuecomment-5643671824),
  and the [first under-deck stir run](https://youtube.com/shorts/x3PcckP6Dm4) (2026-11-24). A video
  can go on a poster as a QR code.
- **The TMS 2027 abstract draft** for the CubXL is on [byu-vcl PR 160](https://github.com/vertical-cloud-lab/byu-vcl/blob/836c68b/abstracts/tms-2027-cubxl/abstract.md):
  "A Benchtop Self-Driving Laboratory for Aqueous Chemistry Built on the CubXL Platform", as a poster.
  Sterling said on [byu-vcl #159](https://github.com/vertical-cloud-lab/byu-vcl/issues/159) that it
  was submitted, but not with what title or symposium, so check the final version before writing
  the poster to match it.

## The stir module CAD

**The latest design is the under-deck module with frame v2 (2026-11-24)**, on
[byu-vcl PR 348](https://github.com/vertical-cloud-lab/byu-vcl/pull/348)
(open, commit [`467ced4`](https://github.com/vertical-cloud-lab/byu-vcl/tree/467ced4/hardware/vial-stirrer-cubxl)).
The fan, magnets and Hall sensor hang under the deck, and the vial stands on the deck in a collar
clamped through the deck's slots. Its README is
[`under-deck/README.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/467ced4/hardware/vial-stirrer-cubxl/under-deck/README.md).

- **Where it stands:** the v1 module was built and run on 2026-11-24. Once turning, it held 600 rpm
  through CubOS, but hands-off it started from rest only once in nine tries. Two v2 modules were
  printed in black PLA on 2026-11-30 and haven't been assembled yet.
- **The printed parts**, each as STEP and STL, all from byu-vcl at `467ced4`:

| Part | STEP | STL |
|---|---|---|
| Frame v2 (under the deck) | [`frame_v2.step`](https://github.com/vertical-cloud-lab/byu-vcl/blob/467ced4/hardware/vial-stirrer-cubxl/step/under-deck/frame_v2.step) | [`frame_v2.stl`](https://github.com/vertical-cloud-lab/byu-vcl/blob/467ced4/hardware/vial-stirrer-cubxl/stl/under-deck/frame_v2.stl) |
| Collar (on the deck) | [`collar.step`](https://github.com/vertical-cloud-lab/byu-vcl/blob/467ced4/hardware/vial-stirrer-cubxl/step/under-deck/collar.step) | [`collar.stl`](https://github.com/vertical-cloud-lab/byu-vcl/blob/467ced4/hardware/vial-stirrer-cubxl/stl/under-deck/collar.stl) |
| Base (the 2026-11-04 compact base, cable notch on −X) | [`base_compact.step`](https://github.com/vertical-cloud-lab/byu-vcl/blob/467ced4/hardware/vial-stirrer-cubxl/step/compact/base_compact.step) | [`base_compact.stl`](https://github.com/vertical-cloud-lab/byu-vcl/blob/467ced4/hardware/vial-stirrer-cubxl/stl/compact/base_compact.stl) |
| Magnet carrier | [`magnet_carrier.step`](https://github.com/vertical-cloud-lab/byu-vcl/blob/467ced4/hardware/vial-stirrer-cubxl/step/magnet_carrier.step) | [`magnet_carrier.stl`](https://github.com/vertical-cloud-lab/byu-vcl/blob/467ced4/hardware/vial-stirrer-cubxl/stl/magnet_carrier.stl) |

  They are drawn in CadQuery by
  [`build_under_deck.py`](https://github.com/vertical-cloud-lab/byu-vcl/blob/467ced4/hardware/vial-stirrer-cubxl/under-deck/build_under_deck.py).
  The lab's Onshape document for the stirrer holds the older on-deck module (imported 2026-11-05),
  not this one.

### Poster renders and an assembly (new, in [`stir-module/`](stir-module/))

byu-vcl's 3D views ([`under_deck_views.png`](https://github.com/vertical-cloud-lab/byu-vcl/blob/467ced4/hardware/vial-stirrer-cubxl/img/under_deck_views.png))
show the v1 frame and have titles on the image. These show v2, with transparent backgrounds and no
text, at 300 dpi.

| File | What |
|---|---|
| [`stir-module-v2-on-deck.png`](stir-module/stir-module-v2-on-deck.png) | one module, assembled, seen through the clear deck (2169 × 1923) |
| [`stir-module-v2-exploded.png`](stir-module/stir-module-v2-exploded.png) | one module, exploded: vial, collar, deck, frame, magnets on their carrier, fan, base (1794 × 3624) |
| [`stir-modules-v2-four.png`](stir-module/stir-modules-v2-four.png) | four modules side by side, 50 mm apart in X and 45 mm in Y (2609 × 2233) |
| [`stir-module-v2-assembly.step`](stir-module/stir-module-v2-assembly.step) | one module, all 18 parts named and coloured, on a 90 × 80 mm patch of the 9 mm deck, to render in SolidWorks, Onshape, Fusion or KeyShot |
| [`render_stir_v2.py`](stir-module/render_stir_v2.py) | makes all four from byu-vcl's own build script |

- **The colours are byu-vcl's**, chosen to tell the parts apart: orange for the two printed parts
  that are new in the under-deck design (collar and frame), dark grey for the base. They aren't the
  print colours.
- **The bought parts are simplified stand-ins** from byu-vcl's script: the fan, vial, cap, stir bar,
  magnets, Hall sensor, screws and inserts. The printed parts are the real geometry: the frame, collar and
  base the script builds have the same volumes as byu-vcl's STEPs, to 0.01 mm³, and the carrier is read
  from its STEP.

To remake them (Python with `cadquery`, `pyvista` and `pillow`, and `xvfb-run` on Linux):

```bash
git clone https://github.com/vertical-cloud-lab/byu-vcl.git /tmp/byu-vcl && git -C /tmp/byu-vcl checkout 467ced4
xvfb-run -a python cubxl-poster/stir-module/render_stir_v2.py /tmp/byu-vcl/hardware/vial-stirrer-cubxl cubxl-poster/stir-module
```
