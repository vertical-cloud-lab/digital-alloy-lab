# The fiber side, measured from photos (#363, child 1)

This folder measures the L1 laser's fiber side from the eBay listing's photos (287712672728, 1200 × 900, no EXIF). It
covers the bend restrictor, the process cable, the collimator and the chassis' rear strip and front panel. It follows
the [reconstruction guide](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/main/cad/library/RECONSTRUCTION.md):
camera intrinsics from vanishing points, a pose from known objects, SAM 2 silhouettes, and parametric outlines
fitted by IoU.

No photo, mask or maker's file is committed. [`sources.py`](sources.py) re-fetches the extra sources and checks their
sha256. The photos come from [`../fetch_sources.py`](../fetch_sources.py). Every number below, with its uncertainty,
is in [`results.json`](results.json).

## Results

| Quantity | Value | Uncertainty | From |
|---|---|---|---|
| Front photo's focal length | 787.2 px | 785–788 (leave one out) | three vanishing points, principal point (606.4, 458.6) |
| Front photo's pose | lines fit to 0.11 px rms | the top face's W/Hb trade-off (below) | the panel's 265.9 mm edges |
| Collimator Ø | **27.4** | +2.1 / −1.8 | cylinder fitted to its mask, IoU 0.85–0.90 |
| Collimator body length | 106–113 | | the same fits |
| Front panel screws | 4 per row: y ±67.3, ±193.9; z 9.4, 251.5 | ±1.5 | the panel's plane |
| Front labels (center y, z; w × h) | laser triangle's box 158.4, 178.6; 52.7 × 44.5. Warnings 158.5, 142.9; 157.4, 116.0; 156.2, 89.0; 52–54 × 26–28 (IEC 60825-1's 52 × 26). Printed YLR-400-SM −158.6, 221.7; 59.6 × 9.5. IPG LASER logo 166.4, 221.8; 47.2 × 9.5 | ±1.5 (0.65 mm/px; W/Hb moves none of it) | `front_labels.py`: labels by color to their cream margin, y from the screws' center |
| Front LEDs | y **+35.2** (was −8, est.); z 185.2, 169.9, 155.3 | ±1.5 (met 4 mm out; 2 mm out moves them 1.2) | the same; L1b's, measured the same way, are within 2.1 |
| L1b's front: the screw pattern | L1's, fitted to L1b's 8 screws at 0.73 mm rms (0.97 max); each row's middle-to-outer spacing 1.053 and 1.075 (L1's 1.063) | ±1 px per screw | `l1b_front.py`: a homography from L1's pattern; the photo looks down 29° |
| L1b's front labels (center y, z; w × h) | triangle's box 167.6, 183.5; 50.1 × 43.1. Warnings 167.5, 148.4; 167.0, 121.5; 167.0, 94.6; 54.5–54.9 × 27.5–27.9 (black frames 51.7–52.2 × 24.8–25.2, cream margin 1.36). Printed YLR-200-SM −157.7, 223.3; 59.8 × 8.8. IPG LASER logo 163.8, 221.2; 43.5 × 10.0 | ±1.5 (frames: 0.0–1.2 over V < 60–90) | the same: frames fitted on the panel with the smallest enclosing rectangle; the marks within 1.6 and 2.6 of L1's |
| L1b's front LEDs | y **+33.1**; z 183.5, 168.8, 154.2 (they were 31.0; 179, 163, 147, est.) | ±0.3 / ±1.6 (2 mm out, cy ±100 px) | the same; met 4 mm out with f 1789 px from the panel's vertical and the top cover's depth vanishing points |
| Strip photo's pose | standoffs reprojected at 0.30 px rms (max 0.48) | distance 302 mm, 298–306 for f ± 10 px | D-sub standoffs and the vertical vanishing point |
| Strip height check | **266.3** between its top and bottom edges | | the cabinet table gives 266 |
| Bend restrictor | **Lapp SKINTOP BS-M 16** | IoU M16 0.916, M12 0.80, M20 0.71 | outlines fitted to its mask |
| Restrictor scale | 0.95 of the M16 drawing (IoU 0.931) | 0.90–1.00 within 0.03 IoU | scale scan |
| Process cable Ø | **5.7** | ±0.5 | its mask's width at a known depth |
| Strip heights (base) | gland 235.8; INTERLOCK and RESET 204.2; BNC 173.0; DE-9 148.6; DA-15 123.3; fuses 88; C14 55.1 | ±1.5 for flat parts, ±5 for parts standing 14 mm out | the strip's plane |
| Strip offsets (+ toward the chassis' +y) | gland +2.6; INTERLOCK −16.0; RESET +13.1; BNC −15.3; fuses −12.4, +7.3; C14 +0.2 | ±2 for flat parts, ±5 for parts standing out | the same |
| Connector column | 54 mm in from the chassis' side (y −170) | ±2 | the strip's outer corner |

Reprojection and IoU for each view:

| View | Pose residual | Silhouettes |
|---|---|---|
| `VysAAeSwqxRq7o61`, front, collimator on top | 0.11 px rms (lines) | collimator IoU 0.867 (27.4 mm), 0.854–0.897 across the cases |
| `qrAAAeSwI8hq7o64`, rear strip | 0.30 px rms (4 standoffs), the up direction to 0.01° | gland IoU 0.916 (BS-M 16), 0.931 at 0.95 scale |
| IPG P21-010106 Figure 2-8 | none: a drawing-like photo, uncalibrated | masks only: cable/body width ratio 0.24 |

## What stays open

- **The top face's width.** The front photo can't separate the top face's height from its width:
  - 414.8 wide at 266 high;
  - 448.2 (the cabinet table's width) at 258;
  - centered on the panel's screws at 260.6.

  The corner view (the top face flush with the panel) and the strip photo's 266.3 favor 266. A 415 mm top face would
  mean side rails, or a top cover narrower than the body. The collimator's Ø depends on this: 27.4 at 266, 29.5 at 258.
- **Collimator.** IPG publishes no drawing. Its Ø27 stays C. MK-22b's bore (27.1) is cut to the measured diameter
  on arrival, as before.
- **Cable.** IPG's Figure 2-8 gives cable/body 0.24. That is 6.6 on a 27.4 body, against 5.7 measured on this
  unit's cable. The figure is generic, so the 5.7 stands.
- **L1b** (eBay 257041174571). It has the same strip. Its gland is seen end-on in `YEcAAeSwb5xoiRyl`, about 24
  across, which fits the BS-M 16 (21.9 across its corners) better than the M20 (28.9). Its cable looks the same
  (5.5–7.2). Neither was fitted. Its front is measured (below); its strip and rear labels are still L1's places
  and the estimates.

## Running it

Python 3.12 with CadQuery 2.8, OpenCV, SciPy, PyMuPDF, PyTorch (CPU) and SAM 2.1. Use the hiera-small checkpoint
`sam2.1_hiera_small.pt` from facebookresearch/sam2, in `/tmp/sam2ckpt`. Scratch output goes to `/tmp/recon`.

```bash
cd desktop-lpbf/fast-track/cad/vendor/laser-optics
python fetch_sources.py                      # the drawings and the listing photos into /tmp/lo-sources
python recon/sources.py                      # Lapp's catalog and product information, IPG's 2015 guide
python recon/seg_masks.py                    # SAM 2 masks from the recorded prompts
python recon/front_vp.py && python recon/front_pose.py && python recon/front_pose3.py
python recon/front_coll.py && python recon/front_coll_cases.py && python recon/front_hb.py && python recon/front_screws.py
python recon/front_labels.py                 # the front's labels, printed marks and LEDs
python recon/l1b_front.py                    # L1b's front: labels, marks and LEDs on L1's screw pattern
python recon/strip_vz.py && python recon/strip_pose.py && python recon/strip_measure.py
python recon/strip_features.py && python recon/strip_edges.py
python recon/gland_fit.py && python recon/gland_scan.py
python recon/fig28.py                        # IPG Figure 2-8: masks and the cable/body ratio
python recon/mk22_holes.py                   # MK-22b's flange on the input plate's Ø70 taps (hs25/bp.py's)
```

`front_cable.py` tried to measure the cable on the coil lying on the top face. The strands overlap and a color
threshold can't separate them, so it gave no number. It is kept as a record.

## L1b's front on L1's screw pattern

L1b's front photo (`1HMAAeSw~wZoiRya`) looks down on the panel from about 0.5 m up and 0.5 m out: its top cover
shows, and the bottom row of screws is 17 % narrower than the top. So the old scale from the body's 448 width put
everything too low and too small. `l1b_front.py` takes L1's measured screw pattern (`front_screws.py`) as L1b's and
fits a homography from it onto L1b's 8 screws (picked ±1 px on 8x crops). It fits to 1.94 px, 0.73 mm rms (0.97 max).
The test is each row's spacing ratio, free to disagree with L1's: 1.053 and 1.075 against 1.063. A different panel
would show it there.

On the panel plane the homography maps the flat features directly. Each label's black frame is taken at V < 60, 75
and 90, mapped onto the panel and fitted there with the smallest enclosing rectangle (triangle). The fit runs
through the outermost dark pixels' centers, so each frame gains half a pixel (0.18 mm) to its edge: 51.7–52.2 ×
24.8–25.2, IEC 60825-1's 52 × 26. The frames are rotated 1.0–1.6° on the panel and move 0.0–1.2 across the thresholds.
Each is then grown by the cream margin, half the band measured between two frames: 3.3, 2.15 and 2.69 mm, so 1.36.
That makes the labels 55 × 28 outside (L1's, found by color out to the margin, 52–54 × 26–28). The printed marks land
within 1.6 (YLR-200-SM) and 2.6 (IPG LASER) of L1's. They are one screen print, so this is a check on the homography that doesn't use the screws.

The LEDs stand proud, so they need the camera. The panel's vertical vanishing point (from the homography, at
v 3770) and the top cover's side edges' (two RANSAC lines at 0.54 and 0.62 px rms, meeting at v −455) are orthogonal
directions. With the principal point at the image center they give f 1789 px, 1722–1848 for cy ±100 px. The pose from
the homography puts the camera 495 mm above the panel's bottom and 522 mm out, 29° off its normal. Each LED's dark lens
is met 4 mm out. The result is y +33.1 and z 183.5, 168.8 and 154.2: 1.6–2.0 mm higher than the flat back-projection, and
moved ±1.6 by 2 mm out or by the cy range. L1's LEDs are within 2.1, so it is the same punched panel.

## MK-22b's flange on the plate's measured holes

Child 2's `hs25/bp.py` (the hurrySCAN and its input stack are in `hs25/`) back-projects photo 08 onto the input plate
and puts the 4 tapped M4 for MK-22b's flange on a Ø70 circle on the stack's a and c axes (±0.5). The 44 mm square that
`collimator_adapter()` was drilled on came from the same photo, and was the plate's own 4 counterbored M4 into the
block, which sit on the same circle at 45°. Child 2 grew the flange to 84 × 84 with its 4 clearance holes on those
taps (41c2543c). `mk22_holes.py` places the adapter on `input_stack()`'s port as `ft_model.py` does and probes each
tap: 0 of 9 points on and round its axis (r 2.0) fall in the flange, and 8 of 8 points at r 3.0 (under the M4 head)
do. The adapter (209 g) meets none of the stack's 8 parts. With the 56 mm flange the same probes give 0 of 8 seat
points: it didn't reach the taps.

## Checks

`ft_checks.py` ran on every state after each change here: on `e34d80a8` and `5cccdda9` (both merged into
`out/checks.json`), and on `8a88bae8` with the measured front labels and LEDs (not merged: child 5's run over child 4's,
4a751f94, has K1/K2 as the makers' solids, which this runner can't build). On all three, every build has the
same 5–6 clashes, none with the laser, its labels, the gland, the fiber, the collimator or MK-22b. The laser's only
contacts are the designed ones: the gland's thread in the strip (1608.5 mm³) and the plugs' keep-out (7087.0 mm³). There
are 0 beam hits, and the fiber is 1869.0 mm at R 145 (1883.8 in FT-1V). Drawing the warning triangle as a triangle
afterwards only removed volume from that label.

## The clip

`../lo_clip.py` draws each rebuilt part as it was at `184e3951` (left) beside the model now (right), under one camera:
the whole L1 chassis, its rear strip, the gland and cable, the collimator seated in MK-22b (half section) and the
front panel's screws, labels and LEDs. Uploaded unlisted on 2026-12-11: https://youtu.be/LY1ar2l9T1o (39 s, 1280 x 720).
It supersedes the 09:09 UTC upload, https://youtu.be/U8uIlEvT0tE, which was made before the front labels and LEDs were
measured. Re-render with

```bash
xvfb-run -a -s "-screen 0 1920x1080x24" python desktop-lpbf/fast-track/cad/vendor/laser-optics/lo_clip.py --out /tmp/lo-clip
```

PyVista 0.49's `screenshot()` renders only on its first call, so the loop calls `render()` before each frame; without
that call every frame of a part is the same (tested: mean frame difference 0.0 without, 23.1 with).
