# WAAM HIP build can B (concentric single-bead walls, welded 1/4 in annular top plate): reconstruction

Printed thin-walled pressure vessel (HIP can) whose annulus is to be powder filled and HIPed; mild steel is the report's alloy for such nuclear manufacturing aids [S1 Abstract, Sec. 3.2.2]

Catalog row `ornl-waam-mild-steel-concentric-hip-can` in [`../catalog.md`](../catalog.md). Process WAAM (wire-arc DED, GMAW), material mild steel (ER70S-6 wire). **Fidelity C**: Table 3.1 of S1 states can B's height (13.5 in), maximum OD (10 in), minimum ID (4.0 in) and the 1/4 in annular top plate, and the text gives the 60 deg inclined walls (for can A); the neck diameter, neck heights, plate OD and substrate are scaled from the CAD section in Fig. 3.6, and the wall thickness (one bead, not given) and the weld tube are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ornl-waam-mild-steel-concentric-hip-can.step`](ornl-waam-mild-steel-concentric-hip-can.step), [`ornl-waam-mild-steel-concentric-hip-can.stl`](ornl-waam-mild-steel-concentric-hip-can.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [In Situ Monitoring Assisted Large-Scale Additive Manufacturing of Mild Steel and 316L Alloys for Nuclear Applications (ORNL/TM-2023/3090, milestone M3CR-22OR0402031)](https://doi.org/10.2172/2007714) (Oak Ridge National Laboratory, DOE-NE Advanced Materials and Manufacturing Technologies (AMMT) program, 2023-09) | US-gov public domain | Sec. 3.2.2: Fig. 3.4 CAD of can A (60 deg inclined walls), Fig. 3.5 views of can A, Fig. 3.6 CAD steps and section of can B (lip, sheet-metal top, enclosed volume), Fig. 3.7 photo of cans A and B; Table 3.1 heights, max OD, min ID and termination; Sec. 4.2 WAAM monitoring; Sec. 5 conclusions |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Table 3.1 of S1 gives can B's height, maximum OD, minimum ID and the 1/4 in plate. The outer wall's form (narrow necks at both ends, 60 deg cones to the full 10 in diameter) and the substrate come from the CAD section of can B in Fig. 3.6, scaled from the 10 in OD (0.93 mm per pixel at 200 dpi) and the 13.5 in height; the cones use the 60 deg inclination stated for can A. Both walls are revolved profiles of one assumed bead width; the annulus is closed by the substrate and the welded annular plate and is open only through a weld tube (size assumed).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `can_b_height` | 342.9 mm | S1 Table 3.1 (stated 13.5 in) — can B height | +-3 |
| `can_b_od_max` | 254 mm | S1 Table 3.1 (stated 10 in) — can B OD max | +-3 |
| `can_b_id_min` | 101.6 mm | S1 Table 3.1 (stated 4.0 in) — can B ID min | +-2 |
| `top_annular_plate_thickness` | 6.35 mm | S1 Table 3.1 (stated 1/4 in) — top annular plate thickness | +-0.3 |
| `wall_inclination_from_vertical` | 60 deg | S1 Sec. 3.2.2 (stated for can A, 60 deg inward and outward inclined walls); can B's Fig. 3.6 transitions agree — wall inclination from vertical | +-10 |
| `neck_od` | 212 mm | S1 Fig. 3.6 section scaled from the 10 in OD (229 vs 274 px) — neck OD | +-8 |
| `top_neck_height` | 47 mm | S1 Fig. 3.6 section scaled (49 px) — top neck height | +-6 |
| `bottom_neck_height` | 37 mm | S1 Fig. 3.6 section scaled (39 px) — bottom neck height | +-6 |
| `top_plate_od` | 223 mm | S1 Fig. 3.6 section scaled (241 px) — top plate OD | +-8 |
| `substrate_square_side` | 292 mm | S1 Fig. 3.6 section scaled (315 px) — substrate square side | +-15 |
| `wall_t` | 5 mm | est.: S1 says the walls are one bead wide (Sec. 5) but gives no width; single-bead GMAW walls from 0.045 in wire are typically 5-8 mm, and the Fig. 3.6 CAD walls scale to about 3-4 mm — wall thickness (inner and outer wall, normal to the surface) | +-2 |
| `substrate_t` | 6.35 mm | est.: Fig. 3.6 base plate scales to about 0.23 in; a 1/4 in plate assumed — substrate (build plate) thickness | +-3 |
| `tube_od` | 12.7 mm | est.: Fig. 3.7 photo shows a thin weld tube on top of can B; size not stated (1/2 in tube assumed) — weld (fill/evacuation) tube OD | +-4 |
| `tube_id` | 9.5 mm | est.: 1/2 in tube with a 1.6 mm wall — weld tube bore | +-3 |
| `tube_h` | 40 mm | est.: Fig. 3.7 photo, tube rises roughly 1.5 in above the top plate — weld tube height above the plate | +-20 |

## What the evidence pins down

- 13.5 in height, 10 in maximum OD, 4.0 in minimum ID and the 1/4 in annular top plate (Table 3.1)
- 60 deg inclined transitions between the necks and the full-diameter wall (stated for can A; same form in Fig. 3.6)
- two concentric walls standing on a substrate, the annulus between them closed by the top plate (Fig. 3.6 section)

## Still guessed

- wall thickness (one bead, width not stated)
- neck OD and neck heights (scaled from Fig. 3.6, +-6-8 mm)
- whether Table 3.1 height includes the plate (taken as walls plus plate)
- weld tube size and position
- substrate size and thickness
- **Plausible, not from evidence:** 5 mm single-bead walls
- **Plausible, not from evidence:** a 1/2 in weld tube 40 mm tall over the middle of the annulus
- **Plausible, not from evidence:** 1/4 in substrate plate

## Model and FT-1

- Bounding box 292.0 × 292.0 × 389.2 mm, volume 2471.3 cm³ (19399.4 g in mild steel (ER70S-6 wire) by handbook density; 6598.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0514x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0377 (up axis x, height 292.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0514 (up axis x, height 292.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0468 (up axis x, height 292.0 mm)
- Fine features: smallest wall 0.257 mm at 0.0514 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.488 mm at 0.0514 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a full-size 11 mm thick slab of the outer wall cut on the XZ plane, from the substrate up through the bottom neck and the 60 deg cone into the straight wall (about 100 x 30 mm), printed flat on T3

## Printing it on FT-1

Can B is 292 x 292 x 389 mm on its substrate, so FT-1 takes the whole can only at about 0.05x on D40, where the 5 mm walls shrink to 0.26 mm, near FT-1's resolution. Print a full-size slab of the half-section instead: the outer wall from a stub of the substrate up through the bottom neck and the 60 deg cone into the straight wall (about 100 x 30 mm), 11 mm thick, flat on T3. That keeps the single-bead wall at its real thickness and shows the overhang the WAAM build had to manage.
