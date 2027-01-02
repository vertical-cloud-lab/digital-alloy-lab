# ORNL-CFS wire-arc AM 316LMn toroidal shield demonstrator (180-degree half ring, delivered to CFS): reconstruction

Demonstrator for printing ARC-class toroidal vacuum vessel and shield sections near net shape.

Catalog row `ornl-cfs-waam-vacuum-vessel-toroidal-segment` in [`../catalog.md`](../catalog.md). Process WAAM, material 316LMn. **Fidelity C**: the inner and outer radii, the 19 x 7 in section box and the weight are stated (S1 sec. 4.3); the section outline is traced from the bead-model figure and the wall thickness is derived from the weight.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `ornl-cfs-waam-vacuum-vessel-toroidal-segment.step` and `ornl-cfs-waam-vacuum-vessel-toroidal-segment.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Advanced manufacturing workflows for tokamak internal components (ORNL/TM-2023/3200, CRADA final report)](https://info.ornl.gov/sites/publications/Files/Pub205707.pdf) (Oak Ridge National Laboratory with Commonwealth Fusion Systems, 2023) | US government report, cited only | sec. 4.3: inner radius 8.6 in, outer radius 15.6 in, cross-section bounding box 19 x 7 in, about 150 lb, 0.85 mm average scan deviation; fig. 24 (shield, defeatured part), fig. 25 (section bead model), fig. 26-27 (part) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

The closed outline in S1 fig. 25 (the part cross-section bead model) was read as pixel points, scaled so it spans the stated 19 in along the axis and runs from the 8.6 in inner radius to the 15.6 in outer radius, and revolved 180 degrees. The section is hollow: the outline is offset inward by the wall that makes the solid weigh the stated 150 lb (148 lb as modeled).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `r_in` | 218.44 mm | S1 sec. 4.3: inner radius 8.6 in | +-0 |
| `r_out` | 396.24 mm | S1 sec. 4.3: outer radius 15.6 in | +-0 |
| `height` | 482.6 mm | S1 sec. 4.3: cross-section bounding box 19 x 7 in (19 in along the axis) | +-0 |
| `sweep` | 180 deg | S1 fig. 24 right, fig. 27: a half ring (the simplified toroid of sec. 4.2 was also 180 deg) | +-0 |
| `wall` | 7.5 mm | derived: wall that gives the stated ~150 lb for this hollow section in 316LMn (single WAAM bead width) | +-2 |
| `mass_lb` | 150 lb | S1 sec. 4.3: approximately 150 lb | +-10 % |

## What the evidence pins down

- 180-degree toroidal segment, inner radius 218 mm, outer radius 396 mm, section 483 x 178 mm (S1)
- about 150 lb of 316LMn deposited by WAAM on a two-axis positioner with wedge-shaped layers (S1)
- average deviation from CAD 0.85 mm by 3D scan (S1)

## Still guessed

- the exact wall thicknesses (beads vary in width with radius)
- the ends of the half ring
- **Plausible, not from evidence:** one uniform 7.5 mm wall around the closed section (the arms come out solid)

## Model and FT-1

- Bounding box 792.5 × 396.2 × 482.6 mm, volume 8421.8 cm³ (66953.3 g in 316LMn by handbook density; 22486.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0379x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0278 (up axis y, height 396.24 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0379 (up axis y, height 396.24 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0262 (up axis z, height 482.6 mm)
- Fine features: smallest wall 0.284 mm at 0.0379 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 50 x 30 x 11 mm full-size slice of the arm and lip

## Printing it on FT-1

About 0.8 m across, so far too big for FT-1; a scaled model needs about 0.09x. In steel, a full-size section of the arm and lip (about 50 x 30 x 11 mm) tests the 7.5 mm wall and its overhang angle.
