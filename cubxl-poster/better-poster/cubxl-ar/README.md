# The CubXL as it stands, with what's next drawn in

`cubxl-ar.jpg` (2400 x 1500, no text) is Ben's photo of the CubXL with the corrosion screen's planned
parts drawn in as translucent ghosts at their planned deck positions, seen from the photo's own camera.
`anchors.json` gives a point and a bbox, in `cubxl-ar.jpg` pixels (origin top-left), for everything worth a
label, with `ghost: true/false`. `potentiostat.jpg` is the inset of the borrowed potentiostat.

## Sources

- **Photo:** Ben, 2026-09-22, straight on
  ([byu-vcl#133](https://github.com/vertical-cloud-lab/byu-vcl/issues/133#issuecomment-5769300117)), cropped to
  x 0-3920, y 480-2930 of the 4032 x 3024 original and scaled by 0.612.
- **Planned parts and positions:** [`alloy-corrosion/` at 77e5022](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/77e5022/alloy-corrosion):
  the CAD in `copper/cad/` and `bom/cad/`, positions from `copper/deck_cu.py`, `plot_deck_layout.py` and
  `bom/cad/cad_build_parts.py`, the slot grid from `bom/cad/deck_keys.py`, tip rack 1 from `bom/tip-rack-1.md`.
- **Potentiostat:** the deck camera's frame of 2026-10-22 21:17 UTC
  ([byu-vcl PR 291](https://github.com/vertical-cloud-lab/byu-vcl/pull/291#issuecomment-6351447805)): the top of
  the EZstat-Pro's case with its clip leads, cropped at native resolution (880 x 640). Two of the numbered
  markers drawn on that frame sat on the plain case top and were inpainted out. No photo of its front panel
  was found in byu-vcl#231 or PR 291.
- **E-stop:** the red button labeled "E-stop" on the Genmitsu controller box, the one tested in
  [byu-vcl#182](https://github.com/vertical-cloud-lab/byu-vcl/issues/182) (4 of 4 stops).
- **Vial caps:** the black and white caps on the 20 mL vials on the deck are the magnetic caps whose
  silicone seals were poured in [byu-vcl PR 174](https://github.com/vertical-cloud-lab/byu-vcl/pull/174).

## Real and ghost

| Real (in the photo) | Ghost (planned, not on the machine yet) |
| --- | --- |
| `controller` and its `e_stop`, `deck`, `head`, `electromagnet`, `pipette` (white body, pink tip), `vial_caps`, `tip_rack_1` (Ben's, empty) | `coupon_tray` (four specimens under well lids; `spots` S1-S4, of which S1 and S2 stand behind the real vials), `electrode_cap` (on the electromagnet), `tube_rack` (2 x 8 tubes), `tip_rack` (the second rack, with tips), `stock_holder` with six stock vials, among them `seawater_vial`, and `rinse_cups` |

Ghosts are hidden where a real object stands in front of them (tip rack 1, the vials). The stock holder is
drawn as its 33.4 x 297.4 x 35 mm block (its STEP stayed in byu-vcl). The plan's tip waste cup, at
(387.5, 135), falls past this deck's right edge and is not drawn.

## Camera match

The deck's slots lie on a 25 mm x 45 mm grid, and through each one the bench shows as a dark crescent whose
lowest point is the slot's near end at the deck top. `make_ar.py` finds 68 of them on the front five rows,
assigns them to slots from four seeds, and solves focal length and pose with `cv2.calibrateCamera`
(principal point at the image center, no distortion): **f = 2968 px (an iPhone main camera is about
3030 px), reprojection error 1.78 px RMS and 3.6 px max in the photo, 1.1 px RMS in `cubxl-ar.jpg`.**
Checks not used in the fit: the slot outlines on the back five rows, tip rack 1's 21 x 138 x 66 mm box and
the vertical edges all land on the photo. Photo column 16 is X 287.5 (tip rack 1's key column) and the
front row is Y 45, in the CubOS frame of Ben's 2026-10-02 calibration; the electromagnet then
back-projects to X 354, Y 278, the corner of the working volume where a homed machine sits. The head's
depth (Y 278) is that assumption, not a measurement.

## Rerun, or use a newer photo

```bash
git archive 77e5022 alloy-corrosion | tar -x -C /tmp/dal77     # the CAD, outside the checkout
pip install pyvista opencv-python-headless numpy
xvfb-run -a python make_ar.py --photo <photo.jpg> --cad /tmp/dal77/alloy-corrosion --debug /tmp/ar-debug.jpg
```

For a newer photo: pass four seed slots as `--seeds seeds.json` (`{"c,r": [x, y]}`: column from the left,
row from the front, pixel of the slot's near end) and a new `--crop`, then update `DECK_POLY`, `MAGNET_PX`,
`VIAL_CLUSTER` and `REAL_ANCHORS` in the script. If the deck's parts moved, check `COL0`/`ROW0` against tip
rack 1. Read the printed reprojection error (a few pixels is good) and check `--debug`, which draws the
slot grid and every anchor.
