# Photo E camera fit: how far right the chamber's round end reaches (2026-12-31)

The record of the fit behind the "62 or 182?" section of `../out/refined_compare.md`. A pinhole camera is fitted to
Audrey's photo E (8182.jpg from `atomizer_measurements.zip`, PR 647, 2026-12-30) from points on parts of byu-vcl's
refined model (e80a925) that are not the chamber's round end: three of the blue cabinet's top corners, the yellow
switch plate's corners, the lid's knob and the cabinet's vertical edges as lines. The chamber's outline is then
projected for both right ends (62 and 182), and the tip is fitted to the round end's seam and right edge in the photo.

| Script | Does |
|---|---|
| `fit.py` | the picks and the camera fit (focal length fixed at 3000 px, and free) |
| `fit2.py` | the fit with the cabinet's vertical edges added as lines (the camera used below) |
| `chamber_proj.py` | projects the chamber's outline for a given tip and fits the tip to the seam and edge |
| `furnace_check.py` | the furnace's outline against the photo, as a check on the camera |
| `overlay.py`, `final_overlay.py` | draw both outlines on the photo (`../out/img/photoE_chamber_end_fit.jpg`) |

They ran with the photo unzipped to `/tmp/photos_x/`, the refined model's GLB in `/tmp/repowder_e80a925/` (the same
file `repowder_ref.py` caches) and their outputs in `/tmp/photoE_fit/`; change those paths to re-run them. The photos
aren't committed (see `../photo_key.py`).

Result: tip at 184 mm right of Mark A (177 to 234 over pick subsets and model changes; about 95 to 235 depending on
which part of the photo is trusted as the anchor). 62 fails against every reference. The photo shows neither the cone
nor Mark A, so a tape from Mark A to the round end's right edge is still needed.
