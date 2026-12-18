# 1953 Willys military Jeep front bumper, robotic wire-arc (TIG) DED in mild steel, machined (ORNL): reconstruction

Front bumper of a refurbished 1953 Willys military Jeep, bolted to the frame horns. It was the metal deliverable of an Army-funded ORNL program on large-scale AM for military vehicles (the same program printed the Jeep's body and an LVAD cab roof in carbon-fiber ABS): printed by a robotic TIG wire-arc cell, machined and installed by December 2016 (S1).

Catalog row `ornl-willys-jeep-waam-steel-front-bumper` in [`../catalog.md`](../catalog.md). Process Wire-arc DED (robotic TIG, ER70S-6 wire), machined, material Carbon steel. **Fidelity C**: length and face height read from the report's photo of the finished bumper beside a 48 in ruler (S1 Fig. 25, +-3 % and +-10 %); the depth from the side view (Fig. 26, +-15 %); the box section and single-bead walls from Figs. 24 and 26. Wall thickness and bolt size are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ornl-willys-jeep-waam-steel-front-bumper.step`](ornl-willys-jeep-waam-steel-front-bumper.step), [`ornl-willys-jeep-waam-steel-front-bumper.stl`](ornl-willys-jeep-waam-steel-front-bumper.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Development and Demonstration of Large-Scale Metal Additive Manufacturing for Military Vehicle Applications, Final Report (ORNL/TM-2017/5)](https://info.ornl.gov/sites/publications/Files/Pub72376.pdf) (Oak Ridge National Laboratory, 2017) | US-government report (DOE laboratory), public release; figures not copied into the repo | Fig. 25: finished bumper beside a 48 in ruler (length, face height, end holes); Figs. 26-27: installed on the Jeep's frame horns (box section); Fig. 24: a horizontally printed section with two walls |
| S2 | [Edison literature search: ground vehicles and depots (answer and trajectory)](../edison/ground-vehicles-depots/answer.md) (Edison Scientific, 2026-12-17) | search summary of S1 | robot, TIG source and wire, 0.045 in ER70S-6, coupon tensile and Charpy data |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 Fig. 25 shows the finished bumper lying just behind a 48 in Johnson ruler: it spans the ruler's 0.5 to 39 in
   marks (38.5 in) and its front face is about 3.5 in tall.
2. S1 Fig. 26 (side view, installed) shows a rectangular box end slightly deeper than tall (3.75 in, est.); Fig. 24
   shows a horizontally printed section built as two single-bead walls, so the bumper is drawn as a hollow box with
   about 0.3 in walls and closed ends.
3. Two bolt holes near each end (Fig. 25) line up with the frame horns in Fig. 27; 1/2 in bolts are assumed.
4. A rough strip along the back of the top face (left proud after machining) is drawn as a low rib.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `length` | 977.9 mm | S1 Fig. 25, the bumper runs from the ruler's 0.5 in to its 39 in mark | +-3 % |
| `height` | 88.9 mm | S1 Fig. 25, front face about 90 px tall at 25.7 px/in | +-10 % |
| `depth` | 95.25 mm | S1 Fig. 26, the end face reads slightly deeper than tall (about 1.07x) | +-15 % |
| `wall` | 7.62 mm | est.: one TIG bead width after machining (S1 Fig. 24 shows single-bead walls); S2 gives 0.045 in wire | +-0.1 in |
| `hole_d` | 13.462 mm | est.: 1/2 in bolts to the frame horns (holes visible near each end in Fig. 25) | +-2 mm |
| `hole_from_end` | 152.4 mm | S1 Fig. 25, holes about 6 in in from each end (they line up with the frame horns in Fig. 27) | +-1 in |
| `rib_w` | 15.24 mm | S1 Fig. 25, a raised rough strip runs along the back edge of the top face (as-deposited wall left proud) | +-0.3 in |
| `rib_h` | 3.81 mm | S1 Fig. 25, the strip stands a few mm proud | +-0.1 in |

## What the evidence pins down

- a straight rectangular box beam about 38.5 in long and 3.5 in tall, bolted to the frame horns near each end (S1 Figs. 25-27)
- printed with walls built up bead on bead (Fig. 24) and machined

## Still guessed

- the internal section (hollow box assumed from Fig. 24)
- hole size and exact positions
- **Plausible, not from evidence:** closed end caps
- **Plausible, not from evidence:** the wall thickness (one machined bead)
- **Plausible, not from evidence:** bolt holes through both walls

## Model and FT-1

- Bounding box 977.9 × 95.2 × 92.7 mm, volume 2658.7 cm³ (20870.6 g in Carbon steel by handbook density; 7098.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.113x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.113 (up axis y, height 95.25 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0365 (up axis y, height 95.25 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0212 (up axis y, height 95.25 mm)
- Fine features: none flagged
- Full-size section that fits: a 108 mm length of the box section, cut to 11 mm slices, or the box's cross-section ring (95 x 89 mm) on the T3 plate at 0.5x

## Printing it on FT-1

At about 978 x 95 x 93 mm the bumper is far beyond FT-1's beds whole (about 0.11x on the T3 plate). A full-size
cross-section slice (the 95 x 89 mm box ring with 7.6 mm walls) does not fit the T3 plate's 47 mm width either; print
a half ring (about 95 x 45 mm) at full size in 11 mm, or the whole ring at 0.5x. The real part is mild steel by
wire-arc DED; FT-1 would print it in 316L as the nearest steel.
