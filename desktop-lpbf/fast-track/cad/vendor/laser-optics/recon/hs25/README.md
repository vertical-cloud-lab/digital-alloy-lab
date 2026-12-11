# The hurrySCAN 25 and its input stack, measured (#363, child 2)

This folder measures the L3 scan head, a SCANLAB hurrySCAN 25 (SN 28805), and the input stack that came with it: the
base plate, focusing turret, 45° mirror block, the mirror's kinematic mount, the input plate and its rail. It follows
the [reconstruction guide](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/main/cad/library/RECONSTRUCTION.md):
the maker's drawing where there is one, cameras calibrated on objects of known size, two-view triangulation, SAM 2
silhouettes, and a parametric model fitted to the views. [`../../lo_parts.py`](../../lo_parts.py) (`hurryscan25()`,
`input_stack()`) draws the result.

No photo, mask, overlay or maker's file is committed. [`sources.py`](sources.py) re-fetches the SCANLAB sheets and the
SAM checkpoint and checks their sha256. The photos come from [`../../fetch_sources.py`](../../fetch_sources.py). Every
number below, with its uncertainty, is in [`results.json`](results.json). Uncertainties are 1 sigma.

## Sources

- **SCANLAB's own drawings of the hurrySCAN 25.** The hurrySCAN 25 data sheet (06/2002) and the hurrySCAN 20 / 25 data
  sheet (08/2003), both from the Wayback Machine. Page 2 of each draws the beam-entrance side and the bottom with
  dimensions, at 0.66 pt per mm. SN 28805's SCANcheck sticker is dated 27.10.03, so these are the sheets of its time.
- **The seller's photos of SN 28805**, eBay 358291508540: 04 (`gycAAeSwjEBqotiu`, a 4-up of the stack taken apart),
  06 (`i6EAAeSwpRJqotiu`, from below the -y side) and 08 (`vZwAAeSwPTBqotiu`, from above the +y side). They are
  1000 × 1000 px with no EXIF.
- **SAM 2.1**, the hiera-small checkpoint, run on the CPU.

## Method

1. **The housing from the drawing** ([`drawing.py`](drawing.py), [`vec.py`](vec.py)). The holes are read off the
   sheets' vector paths as closed Bézier loops. Every hole in `lo_parts.py`'s tables lands within 0.005 mm of a drawn
   circle of its diameter, and the two sheets agree. The outline numbers are printed dimensions.
2. **The cameras** ([`calibrate.py`](calibrate.py), [`camfit.py`](camfit.py)). Each photo's camera is fitted to the
   housing: its corners as intersections of LSD line segments, and the drawing's holes and screw heads picked by hand.
   The principal point is held at the image center. A long lens trades focal length against distance, so f is the
   loosest number (8 % in 06, 5 % in 08).
3. **The block and the input plate** ([`stackfit2.py`](stackfit2.py)). Eleven parameters are fitted to 14 corners
   picked in both photos. A first fit came out at 12.7 px RMS because some of photo 06's corners were misread. All were
   picked again on zoomed crops, after finding each camera's center, and the corners seen in both views were
   triangulated as a check ([`tri.py`](tri.py)). [`sv.py`](sv.py) checks single faces from one view.
   [`camsens.py`](camsens.py) refits each camera with f held at ±1 sigma and refits the stack. That gives each
   camera's share of the uncertainty, which the fit's own sigma (cameras held) leaves out.
4. **Everything else on the stack** is back-projected onto the plane it lies in, or triangulated:
   - the port and the plate's holes ([`bp.py`](bp.py));
   - the block's side holes and the rail ([`faces.py`](faces.py));
   - the mount on the chamfer, and its thumbscrews in both views ([`mount.py`](mount.py));
   - the turret's rings from their silhouettes ([`turret.py`](turret.py));
   - the labels, the push-ins and the socket names on the housing ([`housing.py`](housing.py)).
5. **Silhouettes** ([`iou.py`](iou.py)). A SAM 2.1 mask of the stack in each photo is compared with the model's
   silhouette projected through the calibrated camera. The housing and the stack below a = 30 are left out: there the
   base plate, the turret's foot and the rail are in front of the housing, and SAM can't separate them from it.
6. **A held-out view** ([`view09.py`](view09.py)). Photo 09 shows the stack past the head, from its far end: the block's +y face
   (its chamfered pentagon and 4 side holes) and the plate's outer face with the port. None of it went into the fit.
   Its camera is calibrated on the housing alone (7 corners from LSD edge lines; the frame's rounded edges make this the
   loosest of the three cameras), and the fitted stack is projected through it and compared with 10 features picked
   in the photo, and with a SAM 2.1 mask of the visible stack (the housing, in front of it here, is left out).

Frames: the head's frame has the objective axis on z, the housing's bottom face on z = 0 and the entrance face on
x = −57.15. The input beam runs along y = −29.88, z = 30.0, traveling +x. The stack's frame has a out from the entrance
face (−x), b along +z from the input axis, and c along +y from it ([`common.py`](common.py)).

## Results

The housing (SCANLAB's drawing):

| Quantity | Value | Was | From |
|---|---|---|---|
| Housing | 206.9 × 140 × 180 | same | printed |
| Objective axis from the entrance face | **57.15** | 57.3 | printed |
| Objective axis from the −y / +y faces | **79.88 / 60.12** | 84.9 / 55.1 | printed 50 + 29.88 |
| Input axis above the bottom face | **30.0** | 43.5 (est.) | the beam entrance's center |
| Beam displacement | 29.88 | same | printed |
| Entrance face | M39 × 1 over Ø35 H7; 4 × M4 at (b, c) (±13, ±25); 2 × 4H7 at (0, ±25); 3 × M6 at (34.93, 57.15), (34.93, −38.1), (119.93, −38.1); 2 × 6H7 at (0, 57.15), (0, −38.1); five Ø9 heads | | vector paths, ≤ 0.005 |
| DB-25 and DE-9 | a column at y +29.12; centers z 148.0 and 100.9 | | their jack screws' holes |
| Bottom face | 6 × M6, 4 × 6H7, seven Ø9 heads, the M85 × 1 objective bore | | vector paths, ≤ 0.004 |
| Objective plate | R65, 4.6 below the bottom face, 4 screws on R60 | none | the side outlines |
| Push-ins (W, W, A) | top face, y +44.27, +13.62, −5.38; 8.3 ± 2 from the entrance face | | drawing; x from photo 08 |

The DB-25's center is 148.0 from its Ø3.5 jack-screw holes, and 148.13 from the Ø3.0 circles drawn inside them. The
model uses 148.1.

The cameras:

| View | f | Distance | Points | RMS (max) |
|---|---|---|---|---|
| 06 | 2772 ± 225 px | 1128 ± 91 mm | 5 corners, 7 bottom-face holes and heads | 2.29 px (3.72) |
| 08 | 2661 ± 144 px | 1174 ± 60 mm | 4 corners, 3 entrance-face heads, 1 M6 | 1.27 px (1.72) |

The block and the input plate, in the stack's frame (`stackfit2.py`, `camsens.py`):

| Parameter | Value | σ fit | σ cameras | σ total | Model |
|---|---|---|---|---|---|
| Block, face toward the head a0 | 68.94 | 0.55 | 0.35 | 0.65 | 68.9 |
| Block, far face a1 | 152.09 | 0.79 | 0.61 | 1.00 | 152.1 |
| Block, −z face b0 | −40.05 | 0.80 | 0.81 | 1.14 | −40.0 |
| Block, +z face b1 | 43.42 | 1.15 | 0.72 | 1.35 | 43.4 |
| Block, −y face c0 | −42.02 | 1.19 | 1.18 | 1.67 | −42.0 |
| Block, +y face c1 | 44.34 | 1.01 | 0.85 | 1.32 | 44.3 |
| Chamfer's leg (45°, across the a1, b0 edge) | 58.77 | 0.93 | 0.40 | 1.01 | 58.8 |
| Plate thickness | 6.11 | 1.87 | 0.68 | 1.99 | 6.1 |
| Plate, −y edge | −38.98 | 1.65 | 1.08 | 1.97 | −39.0 |
| Plate, +y edge (c1 + dcp1) | 41.66 | 2.12 | 1.76 | 2.76 | 41.7 |
| Plate, far end (a1 + dap1) | 152.12 | 0.65 | 0.65 | 0.92 | 152.1 |
| Block, 83.14 long × 83.46 tall × 86.36 wide | | 0.94 / 1.08 / 1.19 | 0.47 / 0.17 / 0.34 | 1.05 / 1.10 / 1.24 | |

The rest of the stack:

| Quantity | Value | Uncertainty | From |
|---|---|---|---|
| Port | Ø48.8, on the input axis at a 110.3 | Ø ±1.2, a ±1.0 (rim 0.57 mm RMS) | `bp.py`: 8 rim points; a from the 4 tapped holes' center (110.33, 0.0) |
| Tapped holes round the port (MK-22b's flange) | 4 on a Ø70 circle, on the a and c axes | ±0.5 | `bp.py` |
| Plate screws into the block | 4 counterbored M4, a 85.7 and 133.7, c ±24.9 | picks agree to ±1; the face's b (±2.0) moves them ±1.3 | `bp.py` |
| Plate screws into the rail | 3 counterbored M4 at a 14.6, c −20.5, 9.5, 39.5 | as above | `bp.py` |
| Turret | sleeve Ø54.1 ± 1.1 (a 6 to 27.5), brass focus ring Ø55.5 (to 34), lock ring Ø54.6 ± 1.1 (to 41.4), lens cell Ø32 (to 71.5, into the block's Ø44 boss) | heights ±2 | `turret.py`: ring fits in 06, edge heights in 06 and 08 |
| Thumbscrews (up the chamfer, c) | (68.7, 29.0), (70.0, −22.1); heads 20.0 and 18.6 off the chamfer | ±1.2; 0.8–2.5 px | `mount.py`: triangulated in 06 and 08 |
| Spring screws, pivot | (70.5, 15.2), (57.0, 29.1), (30.9, 26.1), pivot (17.8, 29.6); a 4th spring (65.0, −4.7) from photo 04 | ±3 | `mount.py`: cut at their heads' height in 06 |
| Mount plate | 6 thick, 74 × 82 with 45° corners, an oval window 44 × 20 over the mirror | ±3 | `mount.py` |
| Block's side holes (a, b) | +y face (142.7, 33.1), (94.8, −5.7), (79.8, −30.4), (79.7, 33.8); −y face (78.9, −32.0), (113.7, 37.7) | about ±1.5 (the faces' c ±1.3 to ±1.7) | `faces.py` |
| Rail | on the face's two M6 (b 34.93; c −38.1 and 57.15), c −46.5 to 65.5, b 26.4 to 43.4, 30 deep with 45° ends | depth ±4 | `faces.py`, photos 04, 06, 08 |
| Type plate (−y face, x, z) | 55 × 49 at (−7.1, 110.7) | ±1.5 | `housing.py`, photo 06 |
| SCANcheck sticker (−y face) | 37 × 38 at (−15.5, 66.3) | ±1.5 | `housing.py`, photo 06 |
| Socket names (entrance face, y, z) | DIGITAL_IN 25 × 6.5 at (40.0, 147.2); POWER IN 22.6 × 6 at (38.7, 100.6) | ±1.5 | `housing.py`, photo 08 |

Each view:

| View | Camera fit | Stack corners | Silhouette IoU | SAM's own score |
|---|---|---|---|---|
| 06 (`i6EAAeSwpRJqotiu`) | 2.29 px RMS, 12 points | 3.19 px RMS, 6 corners (max 4.44) | **0.943** | 0.833 |
| 08 (`vZwAAeSwPTBqotiu`) | 1.27 px RMS, 8 points | 2.25 px RMS, 8 corners (max 3.41) | **0.926** | 0.878 |
| 09 (`wvQAAeSwmlJqotiu`), held out | 6.94 px RMS, 7 corners (weighted; 8.68 over all 7) | predicted, not fitted: 4.43 px RMS at 10 features (max 7.12), about 1.5 mm | **0.930** | 0.926 |
| 04 (`gycAAeSwjEBqotiu`) | not calibrated: a 4-up of loose parts | none | none | none |

Over both views the stack's corners fit to 1.98 px RMS per coordinate (sigma 2.6 px over 15 degrees of freedom). "SAM's
own score" is SAM's predicted IoU for the mask it chose, not a comparison with the model.

In the held-out photo 09, the 10 features miss by 1.7 to 7.1 px: the block's corners by 1.7 to 4.9, its side holes by
2.9 to 5.2, and the plate's far corner by 7.1 (2.4 mm, inside the plate's +y edge's 2.8 mm sigma). That is less than the
housing's own corners miss by in that camera (6.9 px), so photo 09 finds no error in the fit larger than its camera can
see, about 2 mm. A camera fitted to the housing and the stack together, the stack held at the model, gives 3.85 px RMS
on the stack: the two agree. The overlay's only misses are thin: about 2 px along the chamfer's edge (the model
outside), and a strip at the plate's far end (the photo outside), which fits a plate up to 2 mm longer than 152.1.

## What stays open

- **The base plate's outline.** Its thickness (6 ± 2) and its footprint on the face's 4 × M4 and 2 × 4H7 are
  estimates. A raised block on its −b side is not modeled. The IoU leaves out a < 30, so nothing
  checks this part, the turret's foot or the rail against a silhouette.
- **Two marks in photo 06 that the model doesn't explain:** a vertical line near x 600 on the block's −y face (b
  about 27) and a dark strip at x 642–655 beyond the plate's outer face. Neither is modeled.
- **The mount's c direction.** Photo 04's 4-up doesn't show which way the mount faces. Triangulating the two
  thumbscrews' heads in 06 and 08 settles it: the pairing used fits to 0.8–2.5 px, and the swapped pairing is 42–46 px
  off. The fourth spring screw is hidden in photo 06, so it is placed from photo 04 only.
- **The rail's depth.** It is modeled 30 ± 4 deep. Photo 08's picks where its top meets the plate's +y edge give
  33–36, with 4–6 px residuals.
- **The mirror inside the block.** It sits under the port (a 110.3), seen only through the mount's window. Its holder
  and pocket inside the block are drawn, not measured.
- **The focal lengths.** Each camera's f trades against its distance (±8 % and ±5 %). `camsens.py` carries that
  into the stack, adding 0.2–1.8 mm to the fit's own sigma. Photo 09 is a third view, but its camera, calibrated on
  the housing's rounded frame, is looser than the other two (6.9 px), so it is used as a check and not in the fit. No
  other photo set of this unit was reachable: other listings were blocked.

## Running it

Python 3.13 with NumPy, SciPy, OpenCV and PyMuPDF. `iou.py` also needs CadQuery 2.8, PyTorch (CPU) and SAM 2
(facebookresearch/sam2). Scratch goes to `/tmp/cal` (`HS25_CAL`), the photos are read from `/tmp/lo-sources`
(`LO_SOURCES`), the sheets from `/tmp/hs25-src/wayback` (`HS25_WB`) and the checkpoint from `/tmp/sam` (`HS25_SAM`).

```bash
python desktop-lpbf/fast-track/cad/vendor/laser-optics/fetch_sources.py   # the photos, with the other laser-optics sources
cd desktop-lpbf/fast-track/cad/vendor/laser-optics/recon/hs25
python sources.py                 # SCANLAB's sheets and the SAM checkpoint
python drawing.py                 # the housing's holes off the sheets
python calibrate.py               # cameras 06 and 08 -> /tmp/cal/cam06.npy, cam08.npy
python stackfit2.py               # the block and the plate -> /tmp/cal/stackfit2.json
python camsens.py                 # the cameras' share of the uncertainty -> /tmp/cal/camsens.json
python tri.py; python sv.py       # two-view and single-view checks
python bp.py; python faces.py; python mount.py; python turret.py; python housing.py
python iou.py                     # SAM 2 silhouettes against lo_parts.input_stack() -> /tmp/cal/iou.json
python view09.py --iou            # photo 09, held out: its camera, the stack predicted, IoU -> /tmp/cal/view09.json
```
