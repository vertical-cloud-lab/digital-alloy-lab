# 316L core drill for tissue sampling with a perforated cup (printed by One Click Metal for MDE): reconstruction

A biopsy instrument: turned into tissue or bone, the cup cuts out a cylindrical core that is then examined under the microscope. Its perforated wall is the kind of feature MDE said it could not machine.

Catalog row `mde-one-click-metal-316l-perforated-core-drill` in [`../catalog.md`](../catalog.md). Process LPBF, material 316L. **Fidelity D**: S1 gives the alloy (316L), the use and the 6-hour build, and its photo shows the shape, but no size or scale is published. The shape follows the photo; every size comes from an assumed 2.35 mm shank and is an estimate, as are the hole count and the wall.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`mde-one-click-metal-316l-perforated-core-drill.step`](mde-one-click-metal-316l-perforated-core-drill.step), [`mde-one-click-metal-316l-perforated-core-drill.stl`](mde-one-click-metal-316l-perforated-core-drill.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [One Click Metal showcases surgical tools made with Additive Manufacturing](https://www.metal-am.com/one-click-metal-showcases-surgical-tools-made-with-additive-manufacturing/) (Metal AM magazine, 2026-01-06) | copyrighted, cited only | read on 2026-12-18 in the Wayback copy of 2026-01-09 (metal-am.com refuses the runner): a 316L stainless steel core drill for MDE, additively made in 6 hours; core drills take cylindrical specimens for histological examination; MDE chose AM for the complex cutting edges and internal geometry; one photo (no scale): a cup with a solid top and a side wall perforated by staggered rows of rounded holes, on a central shank |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's photo was measured in pixels and scaled by an assumed 2.35 mm shank (13.2 px/mm): cup 11.0 mm across and 8.2 mm
   tall, shank 14.4 mm long.
2. The cup is a closed-top tube (0.6 mm wall, 1.0 mm top) open at the bottom. Its side wall keeps a 2.0 mm solid band
   under the top and a 0.5 mm rim at the open end; between them, 6 rows of 26 elliptical holes (1.0 x 0.6 mm), each row
   shifted half a pitch from the last.
3. The shank rises from the center of the top.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `shank_d` | 2.35 mm | est.: the common straight-handpiece shank size, assumed; it sets the photo's scale at 13.2 px/mm | +-0.7 mm |
| `shank_len` | 14.4 mm | S1 photo, est. scale: about 190 px | +-5 mm |
| `cup_od` | 11 mm | S1 photo, est. scale: 145 px | +-3.5 mm |
| `cup_h` | 8.2 mm | S1 photo, est. scale: about 108 px | +-2.5 mm |
| `wall` | 0.6 mm | est.: cup wall thickness (not visible) | +-0.2 mm |
| `top_t` | 1 mm | est.: thickness of the cup's closed top | +-0.4 mm |
| `band_h` | 2 mm | S1 photo, est. scale: solid band at the top of the side wall, about a quarter of its height | +-0.7 mm |
| `rim_h` | 0.5 mm | S1 photo, est.: thin solid rim at the open (cutting) end | +-0.3 mm |
| `rows` | 6 count | S1 photo: about 6 staggered rows of holes | +-1 |
| `per_row` | 26 count | S1 photo: about 13 holes across the front half | +-3 |
| `hole_w` | 1 mm | S1 photo, est. scale: hole width around the cup (about 13 px) | +-0.3 mm |
| `hole_h` | 0.6 mm | est.: hole height, leaving webs of about 0.35 mm between the rows | +-0.2 mm |

## What the evidence pins down

- 316L stainless steel, additively made in 6 hours for MDE (S1)
- a core drill that removes cylindrical tissue specimens for histological examination (S1)
- the shape (S1 photo): a cup with a solid top band and a perforated side wall, on a central shank

## Still guessed

- all dimensions
- the cutting edge at the open end (not visible)
- whether the holes cut (a rasp-like wall) or are windows
- the cup's inside
- the shank's fitting
- **Plausible, not from evidence:** every dimension, from the assumed shank
- **Plausible, not from evidence:** the cup hollow and open at the bottom, where the core enters
- **Plausible, not from evidence:** 26 holes in each of 6 rows, alternate rows shifted half a pitch
- **Plausible, not from evidence:** a 0.6 mm wall
- **Plausible, not from evidence:** LPBF as the process (One Click Metal makes LPBF machines; S1 does not name the process for this part)

## Model and FT-1

- Bounding box 11.0 × 11.0 × 22.6 mm, volume 0.3 cm³ (2.0 g in 316L by handbook density; 0.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1 (up axis y, height 11.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.36 (up axis y, height 11.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.867 (up axis x, height 11.0 mm)
- Fine features: smallest channel/hole 0.6 mm full size: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the whole drill at full size, standing on its cup

## Printing it on FT-1

The drill is about 11 x 11 x 23 mm. Lying on its side it fits the T3 plate and the D40 bed (11 mm tall), but the
perforated wall then has to bridge; standing on its cup it is 22.6 mm tall, over the 15 mm limit. The 0.35 mm webs between rows are
under FT-1's 0.40 mm 'near the limit' line, so this is a test of how fine a perforated wall FT-1 can hold. 316L is
the real alloy.
