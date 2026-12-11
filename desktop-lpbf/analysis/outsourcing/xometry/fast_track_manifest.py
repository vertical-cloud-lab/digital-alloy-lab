"""The fast track's made pieces, set up for Xometry instant quotes (issue 367, third run, 2026-12-11).

Reads desktop-lpbf/fast-track/fab/out/pieces.json and writes desktop-lpbf/fast-track/fab/out/xometry/manifest.json:
one record per piece in scope (every piece except the bought ones and the hand-cut screen pack), with

- the STEP to upload: flat/out/step-machined/<pid>.step if the flat study wrote one (the piece as it stays machined,
  sometimes simplified); flat/out/step/<pid>.step for the sheet pieces; otherwise the piece's finished solid exported from
  fab/parts.py (export_steps() below). For the other CNC pieces the flat study's step/ file is the laser-cut redesign,
  not the piece the drawing shows, so it is not used;
- the drawing (fab/drawings/<pid>.pdf), attached under the same base name so Xometry pairs them;
- the FT-1 quantity, the process (CNC machining or sheet metal) and the material as Xometry lists it;
- the callouts read from the drawing (the drawing prints pieces.json's `tol`, `finish` and hole table): the tightest
  tolerance band and how many features carry it, the finest roughness, the real thread count, the finish, and a note.

Tolerance bands map to Xometry's options by their half-width: a +a/-b size tolerance is +-(a+b)/2, a flatness,
perpendicularity, parallelism or concentricity zone t is +-t/2, and the nearest of +-.004/.003/.002/.001/.0005 in. is
picked (nothing tighter than +-.0005 in. is entered: the note and the drawing carry the exact callout).

    python fast_track_manifest.py --export   # writes fab/out/xometry/step/*.step (via parts.py) and manifest.json

The first eight quotes used the fast-track branch at c4007f02, the 9a-9c re-quotes the merged design at 7f43d8c9 (their
STEP files are in step/current/). --export writes both from the parts.py checked out, so run it at the commit whose files
are wanted.
"""
from __future__ import annotations

import json
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parents[4]
FT = REPO / "desktop-lpbf" / "fast-track"
OUT = FT / "fab" / "out" / "xometry"
EXPORT = OUT / "step"  # the STEP files exported from fab/parts.py for these quotes

# tightest band (Xometry's option text, number of features), roughness (uin Ra), threads, finish, note
# None for the band = Xometry's standard +-.005 in.
T5, T1, T2, T3, T4 = "±.0005″", "±.001″", "±.002″", "±.003″", "±.004″"
C = {
    "MK-01": (T2, 2, None, 15, None, "Thickness 10.00 +-0.05 and flatness 0.1 over the plate; holes located +-0.1 "
              "from the rod hole. 15 tapped holes (4 x M5, 11 x M3)."),
    "MK-01c": (T2, 2, None, 15, None, "Thickness 10.00 +-0.05 and flatness 0.1; holes located +-0.1 from the rod "
               "hole. 15 tapped holes."),
    "MK-02a": (T5, 1, 32, 0, None, "Window seat floor flatness 0.02 mm and Ra 0.8 um (32 uin); seat bore 100.50 "
               "+0.10/0; base face flatness 0.05. The 8 x M3 holes are clearance, not tapped."),
    "MK-02b": (T1, 2, None, 0, None, "Recess depth 0.70 +0.05/0; bore and spigot concentric within 0.05; spigot OD "
               "91.00 -0.10/0. Countersunk M3 clearance holes, not tapped."),
    "MK-02c": (None, 0, None, 12, None, "12 tapped holes (8 x M3, 4 x M4)."),
    "MK-02d": (T2, 1, None, 0, None, "Slide pocket depth 1.20 +0.10/0 (for the 1.0 mm slide). M4 clearance holes, "
               "not tapped."),
    "MK-02e": (None, 0, None, 0, None, "M4 clearance holes, not tapped."),
    "MK-02g": (T5, 2, 16, 0, None, "Window seat floor flatness 0.01 (tighter than entered) and base face flatness "
               "0.02, both Ra 0.4 um (16 uin); O-ring groove floor Ra 0.8; seat bore 51.30 +0.10/0. M5 clearance "
               "holes, not tapped."),
    "MK-02h": (T1, 1, None, 0, None, "Recess depth 2.20 +0.05/0; spigot OD 53.00 -0.10/0. Countersunk M5 clearance "
               "holes, not tapped."),
    "MK-02i": (T2, 1, None, 0, None, "Slide pocket depth 1.20 +0.10/0. M4 clearance holes, not tapped."),
    "MK-02j": (None, 0, None, 0, None, "M4 clearance holes, not tapped."),
    "MK-02f": (None, 0, None, 3, None, "Turned tube with two flanges; 3 x M4 tapped through the flange, 4 x M4 "
               "clearance."),
    "MK-03": (T5, 2, 32, 11, None, "Bore 40.000 +0.025/0 (H7), cylindricity 0.01, Ra 0.8 um, perpendicular to the "
              "top within 0.02; top face flatness 0.02, Ra 0.8, height 40.00 +-0.02; heater holes 6.10 +0.05/0. "
              "11 x M3 tapped."),
    "MK-03s": (T1, 1, None, 0, None, "Machinable glass-ceramic (Macor) standoffs, 4 alike: length 12.70 +-0.02, all "
               "four within 0.01; drilled 3.4 through."),
    "MK-04": (T5, 3, 63, 4, None, "OD 39.80 0/-0.025; top face flatness 0.02, Ra 1.6, parallel to the bottom within "
              "0.03; length 24.00 +-0.05; rod socket 12.95 +0.05/0; heater holes 6.10 +0.05/0. 4 tapped (3 x M2, "
              "1 x M3)."),
    "MK-05": (T5, 2, 63, 0, None, "OD 39.80 0/-0.025 per drawing (the STEP is the flat study's 39.60 version); "
              "thickness 6.00 +-0.03; top face flatness 0.02, Ra 1.6. 3 x M2 countersunk clearance holes."),
    "MK-06a": (T1, 2, 16, 0, None, "Seamless 304 tube 1/2 x 0.035 in. (no weld seam). OD 12.62-12.73, gland zone "
               "polished to Ra 0.4 um (16 uin); length 84.6 +-0.1, ends square within 0.05; notches per drawing."),
    "MK-06b": (T1, 2, 16, 0, None, "Seamless 304 tube 1/2 x 0.035 in. (no weld seam). OD 12.62-12.73, gland zone "
               "polished to Ra 0.4 um (16 uin); length 97.9 +-0.1, ends square within 0.05; notches per drawing."),
    "MK-06c": (T1, 2, 16, 0, None, "Seamless 304 tube 1/2 x 0.035 in. (no weld seam). OD 12.62-12.73, gland zone "
               "polished to Ra 0.4 um (16 uin); length 84.6 +-0.1, ends square within 0.05; 5 notches per drawing."),
    "MK-06d": (T1, 2, 16, 0, None, "Seamless 304 tube 1/2 x 0.035 in. (no weld seam). OD 12.62-12.73, gland zone "
               "polished to Ra 0.4 um (16 uin); length 84.6 +-0.1, ends square within 0.05."),
    "MK-07": (T5, 3, 16, 2, None, "Throat 12.95 +0.05/0; two AS568-112 rod-seal grooves 17.17 +0.05/0 x 3.62 "
              "+0.13/0, Ra 0.8, concentric with the throat within 0.03; top face flatness 0.02, Ra 0.4 um (16 uin, "
              "face seal). 2 x M3 tapped."),
    "MK-08c": (None, 0, None, 2, None, "2 x M2 tapped."),
    "MK-08d": (None, 0, None, 2, None, "2 x M3 tapped; 1 M3 counterbore."),
    "MK-08f": (None, 0, None, 2, None, "2 x M3 tapped; 1 M3 counterbore."),
    "MK-08e": (None, 0, None, 1, None, "1 x M3 tapped; 4 M3 counterbores."),
    "MK-09a": (T1, 2, None, 8, None, "Thickness 12.0 +-0.05; head face flatness 0.05; top edge square to the head "
               "face within 0.05. 8 x M5 tapped."),
    "MK-09c": (None, 0, None, 0, None, "4 alike. The STEP is the flat study's version on a bought 1-1/2 x 1 in. "
               "6061-T6 angle, sawn and drilled. Clearance holes only."),
    "MK-09d": (None, 0, None, 0, None, "Counterbored clearance holes only, no threads."),
    "MK-09e": (None, 0, None, 4, None, "4 x M5 tapped in the edges (one full triangle now; the two over the input "
               "stack are MK-09g)."),
    "MK-09g": (None, 0, None, 3, None, "Trapezoid gussets, 2 alike: 3 x M5 x 10 deep tapped (1 in the flange-plate "
               "edge, 2 in the top-flange edge)."),
    "MK-09f": (None, 0, None, 4, None, "4 x M5 tapped; 4 M5 counterbores."),
    "MK-10a": (T2, 4, None, 8, None, "Machined from 3-3/4 x 0.125 in. 6061-T6 tube, then slit in two halves (the "
               "STEP is the tube before slitting; the slit is on the drawing). Length 108.9 +-0.2, ends square "
               "within 0.1; counterbore 92.0 +0.1/0 x 3.5 +0.2/0 concentric within 0.1. 8 x M3 tapped. Black anodize "
               "inside optional; quoted as machined."),
    "MK-10b": (T2, 2, None, 8, None, "Machined from 2-3/8 x 0.125 in. 6061-T6 tube, then slit in two halves (the "
               "STEP is the tube before slitting; the slit is on the drawing). Length 29.4 +-0.2, ends square within "
               "0.1. 8 x M3 tapped. Black anodize inside optional; quoted as machined."),
    "MK-10c": (T2, 1, None, 4, None, "Spigot OD 87 -0.10/0; lens bore 121.2 +0.3/0. 4 tapped (2 x M3, 2 x M4)."),
    "MK-10d": (T2, 1, None, 4, None, "Spigot OD 53 -0.10/0; lens bore 121.2 +0.3/0. 4 tapped (2 x M3, 2 x M4)."),
    "MK-11a": (None, 0, None, 0, None, "Slot nozzle; M3 counterbores, no threads."),
    "MK-11b": (None, 0, None, 0, None, "Exhaust collector; M3 counterbores, no threads."),
    "MK-13": (T5, 1, 16, 16, None, "Made from a bought Ideal Vacuum P108171 plate in the lab's plan; quoted here as "
              "made from 6061 stock. Spot face 104 x 0.3 flatness 0.02, Ra 0.4 um (16 uin); bore 53 +0.2/0. 16 "
              "tapped (8 x M5, 4 x M4, 4 x M3)."),
    "MK-14": (T5, 1, 16, 4, None, "Made from a bought Ideal Vacuum P108171 plate in the lab's plan; quoted here as "
              "made from 6061 stock. Spot face 56 x 0.3 flatness 0.02, Ra 0.4 um (16 uin). 4 x M6 tapped."),
    "MK-15a": (None, 0, None, 0, None, "Clearance and counterbored holes only, no threads."),
    "MK-15b": (None, 0, None, 8, None, "8 tapped (4 x M5, 4 x M6)."),
    "MK-15c": (T5, 2, 63, 1, None, "Rod bore 12.95 +0.05/0, perpendicular to the base within 0.02; +x face flat "
               "within 0.02, Ra 1.6. 1 x M3 tapped in the AE face (for the hold-down, MK-15d)."),
    "MK-15d": (None, 0, None, 0, None, "Bent 5052-H32 sheet 0.080 in., 2 bends of 90 deg; bends +-1 deg; holes "
               "+-0.2. No threads."),
    "MK-16": (None, 0, None, 0, None, "Overflow cup: pocket 7.5 x 46.5 x 20.7 deep."),
    "MK-18a": (T5, 1, None, 4, None, "Height 51.43 +-0.05; top parallel to the base within 0.03. 4 x M3 tapped."),
    "MK-19": (T5, 2, 16, 0, None, "Face inside the O-ring groove flatness 0.02 mm, Ra 0.4 um (16 uin); window seat "
              "floor flatness 0.02. The 4 x 3.4 M3 holes are clearance, not tapped. 3 alike."),
    "MK-20a": (None, 0, None, 1, None, "Turned disc, 1 x M6 tapped."),
    "MK-19b": (T5, 2, 16, 1, "black", "Camera port blocks, 2: the boss at 33.9 deg to the flange face (box door) and "
               "at 24.8 deg (cube); the STEP is the 33.9 deg one, so the price is for two alike. Tilt +-0.25 deg; seat "
               "floor flatness 0.02, square to the boss axis 0.05; face flatness 0.02, Ra 0.4 um (16 uin) inside the "
               "AS568-028 groove. SM1 (1.035-40) thread inside, single-point; the 4 x M3 holes are counterbored "
               "clearance, not tapped. Black anodize, with the face groove and the seat masked."),
    "MK-21a": (T5, 2, 16, 1, "black", "Light-port blocks, 2: the boss at 15 deg to the flange face (MON2) and at 30 "
               "deg (MON3); the STEP is the 15 deg one, so the price is for two alike. Tilt +-0.25 deg; seat floor "
               "flatness 0.02, square to the boss axis 0.05; face flatness 0.02, Ra 0.4 um (16 uin) inside the "
               "AS568-026 groove. SM1 (1.035-40) thread inside, single-point; the 4 x M3 holes are counterbored "
               "clearance, not tapped. Black anodize, with the face groove and the seat masked."),
    "MK-20c": (None, 0, None, 2, "black", "Three wedges, one each with the wedge face at 1.42, 2.87 and 2.48 deg (the "
               "STEP is the ring before the wedge face is cut). C-mount 1-32 UN thread inside and male C-mount on the "
               "other side. Black anodize."),
    "MK-21c": (None, 0, None, 0, None, "In the lab's plan these are bores in two bought Ideal Vacuum E2 plates (left "
               "plate and door); quoted here as two plates made from 6061 stock. Bore direction +-0.5 deg."),
    "MK-22a": (None, 0, None, 1, None, "SM1 (1.035-40) thread in the 25.6 bore: 1 thread. 4 x 6.1 plain, 4 M4 "
               "counterbores."),
    "MK-24": (T5, 2, 32, 8, None, "Bore 112.20 x 51.20 +0.03/0, R5.0 corners, 40 deep, walls square to the top within "
              "0.02, Ra 1.6 (the plan cuts it by wire EDM with two skims); top face flatness 0.02, Ra 0.8 um, height "
              "40.00 +-0.02; heater holes 6.10 +0.05/0. 8 tapped (4 x M3, 4 x M2)."),
    "MK-24s": (T1, 1, None, 0, None, "Machinable glass-ceramic (Macor) standoffs, 4 alike: length 12.70 +-0.02, all "
               "four within 0.01; drilled 3.4 through."),
    "MK-25": (T5, 5, 63, 1, None, "Outline 112.00 x 51.00 0/-0.03, R4.9; top face flatness 0.02, parallel to the "
              "bottom within 0.03, Ra 1.6; thickness 24.00 +-0.05; rod socket 12.95 +0.05/0; dowel holes 4.0 H7 (2). "
              "1 x M3 tapped."),
    "MK-26": (T5, 2, 63, 4, None, "Outline 112.00 x 51.00 0/-0.03 per drawing (the STEP is the flat study's "
              "111.4 x 50.4 version); thickness 6.00 +-0.03; top face flatness 0.02, Ra 1.6. 4 x M3 tapped. 4 alike."),
    "MK-27a": (T5, 1, None, 2, None, "Underside flatness 0.03; slot channel height 4.00 +-0.05, straight within 0.05; "
               "30 x 1.5 distributor holes. 2 x M2 tapped."),
    "MK-27c": (T5, 1, None, 0, None, "Underside flatness 0.03; opening height 6.00 +-0.05; 25 x 3.0 baffle holes."),
    "MK-27b": (None, 0, None, 0, None, "Unfilled PEEK, 2.0 mm sheet (thickness 2.00 +-0.05 as bought, not machined); "
               "outline and 4 x M2 clearance holes."),
    "MK-27d": (None, 0, None, 0, None, "Unfilled PEEK, 2.0 mm sheet (thickness 2.00 +-0.05 as bought, not machined); "
               "outline and 2 x M2 clearance holes."),
    "MK-28c": (None, 0, None, 2, None, "2 x M2 tapped."),
    "MK-28d": (None, 0, None, 2, None, "2 x M3 tapped; 1 M3 counterbore."),
    "MK-28e": (None, 0, None, 1, None, "1 x M3 tapped; 4 M3 counterbores."),
    "MK-29a": (T5, 3, None, 0, None, "OD 39.80 0/-0.025; bore 25.000 +0.021/0 (H7), concentric within 0.02; length "
               "to the flange 40.00 +-0.02. M3 clearance holes."),
    "MK-29b": (T5, 2, None, 0, None, "OD 24.80 0/-0.021 per drawing (the STEP is the flat study's 24.6 version); "
               "thickness 6.00 +-0.03; top face flatness 0.02. 10 alike."),
    "MK-29c": (T5, 2, None, 3, None, "OD 24.80 0/-0.021; top face flatness 0.02; length 24.00 +-0.05; socket 12.95 "
               "+0.05/0. 3 tapped (2 x M2, 1 x M3)."),
    "MK-29d": (None, 0, None, 0, None, "2 alike."),
    "MK-30": (None, 0, None, 0, None, "Overflow cup: pocket 7.4 x 58 x 20.7 deep."),
    "MK-22b": (T5, 1, None, 1, None, "PR 364's revision (84 mm flange, commit 1a303249): plate face flat within 0.02; "
               "bore 27.10 +0.05/0, square to the plate face within 0.05; 4 x M4 clearance holes on 70.0 +-0.1; "
               "1 x M4 tapped (the clamp screw); slit 1.5 wide through the boss, per drawing."),
    # sheet metal
    "MK-08a": (None, 0, None, 0, None, "Bent 304 sheet 0.031 in. (22 ga), 3 bends; bend angles +-1 deg."),
    "MK-08b": (None, 0, None, 0, None, "Bent 304 sheet 0.031 in. (22 ga), 3 bends; bend angles +-1 deg."),
    "MK-28a": (None, 0, None, 0, None, "Bent 304 sheet 0.031 in. (22 ga), 3 bends; bend angles +-1 deg."),
    "MK-28b": (None, 0, None, 0, None, "Bent 304 sheet 0.031 in. (22 ga), 3 bends; bend angles +-1 deg."),
    "MK-12": (None, 0, None, 0, None, "Bent 304 2B sheet 0.036 in. (20 ga), 2 bends; slot 12 +-0.3; holes +-0.2."),
    "MK-12b": (None, 0, None, 0, None, "Bent 304 2B sheet 0.036 in. (20 ga), 2 bends; slot 12 +-0.3; holes +-0.2."),
    "MK-17b": (None, 0, None, 0, None, "Bent 5052-H32 sheet 0.080 in., 2 bends."),
    "MK-18b": (None, 0, None, 0, "black", "6061-T6 sheet 1/8 in., 80 x 80, 4 countersunk holes; black anodize. "
               "2 alike."),
}

# Roughness callouts hold at these many surfaces (Xometry's "Locations"); 1 unless listed.
ROUGH_N = {"MK-02g": 2, "MK-03": 2}
# Xometry's own names, where its guess from the drawing isn't the material (6061 is read right by itself).
# Macor is searched for so the quote records what Xometry offers instead (it is not among its CNC materials).
SET_MATERIAL = {"304": "Stainless Steel 304/304L", "PEEK": "PEEK", "Macor": "Macor"}
# Sheet Metal starts every part in 5052-H32 and takes the gauge from the model (no thickness control).
SHEET_MATERIAL = {"304": "Stainless Steel 304, 2B", "6061": "Aluminum 6061-T6"}
# Xometry files the tube pieces under Laser Tube Cutting (A513 DOM steel, or extruded 6061) on upload; they are
# lathe and mill work, so their process is set back to CNC.
TUBE = {"MK-06a", "MK-06b", "MK-06c", "MK-06d", "MK-10a", "MK-10b",
        "MK-27b", "MK-27d"}  # and the PEEK sheet pieces, which it may file under Sheet Cutting in 5052
SHEET = {"MK-08a", "MK-08b", "MK-12", "MK-12b", "MK-15d", "MK-17b", "MK-18b", "MK-28a", "MK-28b"}
# Quotes, grouped by process (batch name -> pieces). MK-22b waits for PR 364's 84 mm flange.
BATCHES = {
    "1-cnc-frame-window-optics": ["MK-01", "MK-02a", "MK-02b", "MK-02c", "MK-02d", "MK-02e", "MK-09a", "MK-09c",
                                  "MK-09d", "MK-09e", "MK-09f", "MK-10c", "MK-22a"],
    "2-cnc-beds-gas-stage": ["MK-03", "MK-07", "MK-08c", "MK-08d", "MK-08e", "MK-11a", "MK-11b", "MK-15a", "MK-15b",
                             "MK-15c", "MK-16", "MK-18a", "MK-19"],
    "3-cnc-cube-ft1v": ["MK-01c", "MK-02g", "MK-02h", "MK-02i", "MK-02j", "MK-08f", "MK-10d", "MK-13", "MK-14",
                        "MK-21c"],
    "4-cnc-t3-bed": ["MK-24", "MK-25", "MK-26", "MK-27a", "MK-27c", "MK-28c", "MK-28d", "MK-28e", "MK-29d", "MK-30"],
    "5-turned": ["MK-02f", "MK-04", "MK-05", "MK-06a", "MK-06b", "MK-06c", "MK-06d", "MK-10a", "MK-10b", "MK-20a",
                 "MK-20c", "MK-29a", "MK-29b", "MK-29c"],
    "6-non-aluminum": ["MK-03s", "MK-24s", "MK-27b", "MK-27d"],
    "7-sheet-metal": ["MK-08a", "MK-08b", "MK-12", "MK-12b", "MK-17b", "MK-18b", "MK-28a", "MK-28b"],
    "8-mk22b-pr364": ["MK-22b"],
    # PR 364's integration reached claude/desktop-lpbf-fast-track at 17:18 UTC, mid-run (merged here at 7f43d8c9):
    # MK-19 went, MK-09g, MK-15d, MK-19b and MK-21a came, and these pieces changed shape or quantity. They are quoted
    # again at the merged design (STEP from the merged parts.py, its drawing); the early ones on quotes of 8 parts or
    # fewer, which offer Xometry's expedite tier. MK-12 and MK-12b (a 2 mm wider slot) keep their first quote.
    "9a-current-s1-s2": ["MK-02d", "MK-02e", "MK-09a", "MK-09e", "MK-09g", "MK-10a"],
    "9b-current-ft0": ["MK-04", "MK-06a", "MK-19b", "MK-20c", "MK-21a"],
    "9c-current-later": ["MK-02j", "MK-06b", "MK-06c", "MK-08c", "MK-08d", "MK-08f", "MK-10b", "MK-13", "MK-14",
                         "MK-15c", "MK-15d", "MK-21c", "MK-25", "MK-28d"],
}
MERGED = "7f43d8c9"  # claude/desktop-lpbf-fast-track as merged into this branch
FIRST_RUN = "c4007f02"  # the drawings and parts.py the first eight quotes were made from
CURRENT = {p for b, ps in BATCHES.items() if b.startswith("9") for p in ps}
# MK-22b is quoted as PR 364's integration run redrew it (84 mm flange on the plate's 70 mm bolt circle; parts.py,
# pieces.json and its drawing at commit 1a303249). Its STEP is exported from that commit's parts.py.
PR364 = "1a303249"
PR364_MK22B = dict(name="Collimator adapter on the hurrySCAN's input plate: 84 mm flange and slit sleeve",
                   bbox=[-42.0, 42.0, -42.0, 42.0, 0.0, 36.0])  # from PR 364's pieces.json at that commit


def xometry_material(p: dict) -> str:
    m = p["material"]
    if m.startswith("304"):
        return "Stainless Steel 304"
    if m.startswith("Macor"):
        return "Macor (machinable glass ceramic)"
    if m.startswith("PEEK"):
        return "PEEK"
    if m.startswith("5052"):
        return "Aluminum 5052-H32"
    return "Aluminum 6061-T6"


def step_for(pid: str) -> tuple[str, str]:
    sm = FT / "flat" / "out" / "step-machined" / f"{pid}.step"
    st = FT / "flat" / "out" / "step" / f"{pid}.step"
    if pid in CURRENT:
        return (str(EXPORT / "current" / f"{pid}.step"),
                f"fab/parts.py at {MERGED} (exported for this quote" +
                ("; cam solid: the tube before slitting)" if pid in ("MK-10a", "MK-10b") else ")"))
    if pid in ("MK-10a", "MK-10b"):
        return str(EXPORT / f"{pid}-unslit.step"), "fab/parts.py (cam solid: the tube before slitting)"
    if pid == "MK-22b":
        return str(EXPORT / "MK-22b-pr364.step"), f"fab/parts.py at PR 364's {PR364} (exported for this quote)"
    if pid == "MK-12b":
        return str(EXPORT / "MK-12b-bent.step"), "flat_a.mk12_bent() with the cube's numbers (one bent solid)"
    if sm.exists():
        return str(sm), "flat/out/step-machined"
    if pid in SHEET and st.exists():
        return str(st), "flat/out/step (as made, bent)"
    return str(EXPORT / f"{pid}.step"), "fab/parts.py (exported for this quote)"


def export_steps() -> None:
    """Write the STEP files this manifest needs from fab/parts.py: each piece's finished solid (the one its drawing
    shows), MK-10a/b's tube before slitting (one solid; the slit halves read as two bodies), and MK-12b as one bent
    solid (parts.py's top stops 0.09 mm short of its skirt, so its own export is two bodies; the flat study redrew MK-12
    the same way for OSH Cut)."""
    import cadquery as cq
    sys.path.insert(0, str(FT / "fab"))
    sys.path.insert(0, str(FT / "flat"))
    import parts as PZ
    EXPORT.mkdir(parents=True, exist_ok=True)
    pcs = {pc.pid: pc for pc in PZ.build_all()}
    for p in json.loads((FT / "fab" / "out" / "pieces.json").read_text())["pieces"]:
        pid = p["pid"]
        if p["route"] == "buy" or p["route"].startswith("hand") or pid not in C:
            continue
        if step_for(pid)[1].startswith("fab/parts.py (exported"):  # (MK-22b's comes from PR 364's parts.py)
            cq.exporters.export(cq.Workplane().add(pcs[pid].solid), str(EXPORT / f"{pid}.step"))
    # the pieces quoted again at the merged design: their finished solid, or MK-10a/b's tube before slitting
    (EXPORT / "current").mkdir(exist_ok=True)
    for pid in sorted(CURRENT):
        s = pcs[pid].cam_solid if pid in ("MK-10a", "MK-10b") else pcs[pid].solid
        cq.exporters.export(cq.Workplane().add(s), str(EXPORT / "current" / f"{pid}.step"))
    for pid in ("MK-10a", "MK-10b"):
        if pid not in CURRENT:
            cq.exporters.export(cq.Workplane().add(pcs[pid].cam_solid), str(EXPORT / f"{pid}-unslit.step"))
    import flat_a as FA
    P, IN = FA.P, 25.4

    def geom_cube():
        yr, x0r, half, feet = P["rc_y"], P["rc_x0"], P["rc_travel"] / 2, FA.PT.SHIELD_FOOT_X
        t = 0.036 * IN
        g = dict(yr=yr, feet=feet, x0=x0r - 78.0, x1=x0r + 88.0, y0=yr - 25.0, y1=yr + 25.0,
                 sx0=x0r - half - 22.0, sx1=x0r + half + 22.0, sy0=yr - 24.0, sy1=yr - 7.0, t=t, ri=t, ro=2 * t,
                 z_top=P["rc_h"] + 8.0)
        g["ys"] = g["y0"] - 1.0
        return g
    FA._mk12_geom = geom_cube
    cq.exporters.export(cq.Workplane().add(FA.mk12_bent()), str(EXPORT / "MK-12b-bent.step"))
    print("exported", len(list(EXPORT.glob("*.step"))), "STEP files to", EXPORT.relative_to(REPO))


def build() -> list[dict]:
    pieces = json.loads((FT / "fab" / "out" / "pieces.json").read_text())["pieces"]
    recs = []
    for p in pieces:
        if p["route"] == "buy" or p["route"].startswith("hand"):
            continue
        pid = p["pid"]
        if pid == "MK-22b":
            p = {**p, **PR364_MK22B}
        tight, n, rough, threads, finish, note = C[pid]
        step, src = step_for(pid)
        bb = p["bbox"]
        dims = sorted([round(bb[1] - bb[0], 1), round(bb[3] - bb[2], 1), round(bb[5] - bb[4], 1)], reverse=True)
        quoted_in = [b for b, ps in BATCHES.items() if pid in ps]
        batch = quoted_in[-1] if quoted_in else "pending"  # the latest quote; any earlier one is superseded
        recs.append(dict(
            pid=pid, name=p["name"], state=p["state"], route=p["route"], qty=p["qty"], material=p["material"],
            size_mm=" x ".join(f"{d:g}" for d in dims), batch=batch,
            process="Sheet Metal" if pid in SHEET else "CNC Machining", xometry_material=xometry_material(p),
            step=str(pathlib.Path(step).relative_to(REPO)) if step.startswith(str(REPO)) else step, step_source=src,
            superseded=quoted_in[:-1],
            drawing=(f"desktop-lpbf/fast-track/fab/drawings/MK-22b.pdf at PR 364's {PR364}" if pid == "MK-22b" else
                     f"desktop-lpbf/fast-track/fab/drawings/{pid}.pdf at {MERGED if pid in CURRENT else FIRST_RUN}"),
            tight=tight, tight_n=n, rough_uin=rough, rough_n=(ROUGH_N.get(pid, 1) if rough else None),
            threads=threads, finish=finish,
            set_material=(next((v for k, v in SHEET_MATERIAL.items() if p["material"].startswith(k)), None) if pid in SHEET
                          else next((v for k, v in SET_MATERIAL.items() if p["material"].startswith(k)), None)),
            set_process="Sheet Metal" if pid in SHEET else "CNC" if pid in TUBE else None,
            notes=f"Per attached drawing {pid}: {note} Material {p['material']}. Elsewhere ISO 2768-m; as machined "
                  f"Ra 3.2 um unless stated." if pid not in SHEET else f"Per attached drawing {pid}: {note}",
        ))
    return recs


if __name__ == "__main__":
    if "--export" in sys.argv:
        export_steps()
    recs = build()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "manifest.json").write_text(json.dumps(recs, indent=1, ensure_ascii=False))
    from collections import Counter
    print(len(recs), "pieces;", dict(Counter(r["batch"] for r in recs)))
    print(dict(Counter(r["step_source"] for r in recs)))
    missing = [r["pid"] for r in recs if not (REPO / r["step"]).exists() and not pathlib.Path(r["step"]).exists()]
    print("missing STEP:", missing or "none")
    sys.exit(1 if missing else 0)
