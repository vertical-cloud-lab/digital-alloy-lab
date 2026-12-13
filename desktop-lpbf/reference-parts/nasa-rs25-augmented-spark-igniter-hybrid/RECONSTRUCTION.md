# NASA MSFC / DMG MORI / UAH bimetallic RS-25 augmented spark igniter, hybrid DED/CNC (2017): reconstruction

Augmented spark igniter for the RS-25 (SLS core-stage engine): GOX and hydrogen meet a spark in a small copper-lined chamber and the torch tube carries the flame into the main chamber or a preburner; each RS-25 has three, so every SLS flight needs twelve. This prototype grew the Inconel 625 body onto a C18150 inner body by blown-powder DED on a DMG MORI LT4300 mill-turn and machined it in the same setup, replacing four brazed and welded parts; it lit within 60 ms in all 33 low-pressure tests (S1, S3). The same program fired five LPBF Inconel 625 regen-cooled ASIs 76 times (S1 Table 4, Fig. 34).

Catalog row `nasa-rs25-augmented-spark-igniter-hybrid` in [`../catalog.md`](../catalog.md). Process hybrid DED/CNC (blown-powder laser DED + machining), material IN625. **Fidelity C**: overall height (10 in) and flange diameter (7 in) are stated (S3) and agree with each other in the S1 Fig. 36 section photo (60 px/in both ways), so every visible feature is scaled from that photo (+-0.1 in); the fuel manifold, orifices and the head's depth are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`nasa-rs25-augmented-spark-igniter-hybrid.step`](nasa-rs25-augmented-spark-igniter-hybrid.step), [`nasa-rs25-augmented-spark-igniter-hybrid.stl`](nasa-rs25-augmented-spark-igniter-hybrid.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive Manufacturing of Liquid Rocket Engine Combustion Devices: A Summary of Process Developments and Hot-Fire Testing Results (AIAA-2018-4625)](https://ntrs.nasa.gov/citations/20180006344) (NASA Marshall Space Flight Center, 2018) | US government work, NTRS determination PUBLIC_USE_PERMITTED | Table 4 (ASI hot-fire record); pp. 27-30 text; Fig. 34 (LPBF regen-cooled ASI); Fig. 35 (build); Fig. 36 (sectioned first build and the hot-fire unit: all proportions); Fig. 38 |
| S3 | [NASA Tests First 3-D Printed Rocket Engine Part Made with Two Different Alloys](https://www.nasa.gov/humans-in-space/nasa-tests-first-3-d-printed-rocket-engine-part-made-with-two-different-alloys/) (NASA Marshall Space Flight Center, 2017-09-18) | US government work (public domain) | stated size: about 10 in tall and 7 in at its widest diameter; one part instead of four brazed and welded parts; more than 30 low-pressure hot fires in July 2017 |

Committed reference images (public domain or openly licensed only):

- [`ref-ntrs-20180006344-fig36-asi.jpg`](ref-ntrs-20180006344-fig36-asi.jpg): S1 Fig. 36: sectioned first build (left) and the hot-fire unit (right) (S1; US government work, public use permitted (NTRS))

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Stated (S3): about 10 in tall and 7 in across at the widest (the flange). In the S1 Fig. 36 section photo both
   give 60 px/in, so the photo is close to a true elevation.
2. Every visible feature is read off that photo at 60 px/in: torch tube, bore and exit, boss, hub, flange plate
   and lip, neck, head block and chamfer, the two top ports, the manifold slot, the chamber top.
3. The head's depth comes from the oblique photo of the hot-fire unit (S1 Fig. 36 right); the fuel port,
   manifold and orifices are estimates.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `height` | 254 mm | S3 (stated: about 10 in tall) | +-0.25 in |
| `flange_od` | 177.8 mm | S3 (stated: 7 in at its widest diameter) — both stated sizes give the same 60 px/in in S1 Fig. 36, a consistency check | +-0.25 in |
| `tube_od` | 29.6333 mm | S1 Fig. 36, torch tube 70 px | +-0.08 in |
| `tube_bore` | 21.1667 mm | S1 Fig. 36 section, bore 50 px | +-0.08 in |
| `exit_bore` | 23.2833 mm | S1 Fig. 36 section, bore widens toward the exit | +-0.1 in |
| `tube_len` | 121.92 mm | S1 Fig. 36, tube from the exit to the boss | +-0.1 in |
| `thread_len` | 29.6333 mm | S1 Fig. 36, threaded end | +-0.1 in |
| `boss_d` | 50.8 mm | S1 Fig. 36, boss under the hub | +-0.15 in |
| `hub_d` | 139.7 mm | S1 Fig. 36 and Fig. 36 right, lower hub of the flange | +-0.15 in |
| `hub_bottom` | 139.7 mm | S1 Fig. 36, hub underside | +-0.08 in |
| `plate_bottom` | 162.983 mm | S1 Fig. 36, flange plate underside | +-0.08 in |
| `plate_top` | 170.18 mm | S1 Fig. 36, flange plate top | +-0.08 in |
| `rim_lip` | 3.81 mm | S1 Fig. 36, raised lip at the flange rim | +-0.05 in |
| `neck_d` | 31.75 mm | S1 Fig. 36, neck between flange and head | +-0.1 in |
| `head_bottom` | 188.383 mm | S1 Fig. 36, underside of the head block | +-0.08 in |
| `head_w` | 93.1333 mm | S1 Fig. 36, head block 220 px wide | +-0.1 in |
| `head_d` | 76.2 mm | S1 Fig. 36 right (other side of the head, oblique), est. | +-0.4 in |
| `head_chamfer` | 15.24 mm | S1 Fig. 36, chamfer on one top edge | +-0.15 in |
| `plug_port` | 14.8167 mm | S1 Fig. 36, threaded spark-plug port on the axis | +-0.08 in |
| `plug_port_depth` | 25.4 mm | S1 Fig. 36 | +-0.1 in |
| `ox_port` | 19.05 mm | S1 Fig. 36, second threaded port on the head top, 82 px off the axis | +-0.08 in |
| `ox_port_offset` | 34.7133 mm | S1 Fig. 36 | +-0.08 in |
| `manifold_slot_d` | 55.0333 mm | S1 Fig. 36, dark horizontal slot below the copper insert | +-0.15 in |
| `chamber_top` | 203.2 mm | S1 Fig. 36, top of the igniter chamber bore | +-0.1 in |
| `dome_cavity_d` | 19.05 mm | S1 Fig. 36, copper-lined cavity above the bore (est.) | +-0.15 in |
| `fuel_port` | 14.224 mm | S1 Fig. 36 right, threaded hole on the head's side face (est. size) | +-0.1 in |
| `fuel_orifices` | 8 count | est.: S1 says the hot-fire unit adds fuel orifices in the internal geometry; count not given | unknown |
| `fuel_orifice_d` | 1.5 mm | est. | +-0.5 |
| `flange_holes` | 2 count | S1 Fig. 36 right, two holes in the flange top beside the neck | exact |

## What the evidence pins down

- 10 in tall, 7 in flange (S3)
- layout from the S1 Fig. 36 section: head block with two threaded top ports and a copper-lined igniter chamber, neck, dished flange with a rim lip over a 5.5 in hub, 1.17 in torch tube with a 0.83 in bore and a threaded end
- bimetal: C18150 copper alloy round the igniter chamber, Inconel 625 elsewhere (S1, S3)

## Still guessed

- the head's depth and side-face features
- the copper/Inconel boundary (one solid here)
- internal close-out volumes S1 mentions
- **Plausible, not from evidence:** head depth (3.0 in) and the fuel-side port, fuel manifold and eight fuel orifices (S1 shows the sectioned unit had none; the hot-fire unit's are not shown)
- **Plausible, not from evidence:** two flange holes taken as through holes
- **Plausible, not from evidence:** threads drawn as plain diameters

## Model and FT-1

- Bounding box 178.0 × 178.1 × 254.0 mm, volume 1028.2 cm³ (8677.7 g in IN625 by handbook density; 2745.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0844x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0619 (up axis x, height 177.63 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0844 (up axis x, height 177.63 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0799 (up axis x, height 177.63 mm)
- Fine features: smallest wall 0.169 mm at 0.0844 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.127 mm at 0.0844 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the head block and igniter chamber region (93 x 76 mm) is too big; print a 35 mm-diameter, 15 mm slice of the torch tube and bore at full size on the D40 plate

## Printing it on FT-1

At 178 mm across and 254 mm tall the igniter fits FT-1 only at about 0.06 scale. Useful full-size prints: a
15 mm-tall slice of the torch tube (29.7 mm OD, 21 mm bore) on the D40 plate, or a 0.2-scale head-and-neck model
for form. The real part is bimetallic (C18150 inside Inconel 625) by DED; FT-1 can only show the shape.
