# Sandia fractal-like CSP receiver prototype, offset-tubes variant (IN718, LPBF, 5 cm tall): reconstruction

Test article for a solar-tower receiver: its offset tubes trap reflected sunlight so that the effective absorptance rises from about 86% to 92% (S1).

Catalog row `sandia-fractal-csp-receiver-prototypes` in [`../catalog.md`](../catalog.md). Process LPBF (GPI Prototype & Manufacturing Services), material IN718. **Fidelity D**: S1 states the shape family, the 5 cm height, the alloy and the process, but no tube dimensions; the offset-tubes variant is modeled with plausible tube size, wall, pitch and count.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`sandia-fractal-csp-receiver-prototypes.step`](sandia-fractal-csp-receiver-prototypes.step), [`sandia-fractal-csp-receiver-prototypes.stl`](sandia-fractal-csp-receiver-prototypes.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Testing and optical modeling of novel concentrating solar receiver geometries to increase light trapping and effective solar absorptance](https://doi.org/10.1117/12.2186647) (Sandia National Laboratories, Proc. SPIE 9559, 2015) | copyrighted, cited only | IN718 receiver shapes made by LPBF (GPI Prototype & Manufacturing Services): offset tubes, diamond tubes, offset rectangles; each 5 cm tall; on-sun at about 30 W/cm2 for up to 2 min; modeled absorptance 86% to 92%; read through the Edison literature answer |
| S2 | [Edison literature search: hydrogen, fuel cells, electrolyzers, CSP and compact heat exchangers](edison/hydrogen-fuelcells-csp-hx/answer.md) (this repository, edison/hydrogen-fuelcells-csp-hx/answer.md, 2026-12-17) | search summary (ours) | summary |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 names three shapes (offset tubes, diamond tubes, offset rectangles), all 5 cm tall in IN718. The offset-tubes shape
   is modeled.
2. Five front tubes and four back tubes (9 mm OD, 0.8 mm wall, 10.5 mm pitch), the back row offset by half a pitch
   so that light entering between the front tubes strikes a back tube; adjacent tubes fuse where they touch.
3. A 3 mm plate carries the tubes; bores are blind, 1.5 mm above the plate's lower face.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `height` | 50 mm | S1 (stated: each prototype 5 cm tall) | +-1 |
| `tube_od` | 9 mm | est.: meso-scale tubes, plausible | +-3 |
| `tube_wall` | 0.8 mm | est.: thin-walled LPBF tubes | +-0.3 |
| `pitch` | 10.5 mm | est.: spacing along a row | +-2 |
| `row_dy` | 6.8 mm | est.: back row offset by half a pitch behind the front row, tubes fused where they touch | +-2 |
| `front_count` | 5 count | est. | +-2 |
| `base_t` | 3 mm | est.: mounting plate | +-1 |

## What the evidence pins down

- offset-tubes, diamond-tubes and offset-rectangles light-trapping shapes (S1)
- each prototype 5 cm tall (S1)
- IN718 by LPBF, on-sun at about 30 W/cm2 for up to 2 min (S1)
- modeled absorptance 86% to 92% (S1)

## Still guessed

- tube size, wall thickness, count and offset
- plate size
- whether the real tubes are open or closed at the bottom
- **Plausible, not from evidence:** 9 mm tubes with 0.8 mm walls on a 10.5 mm pitch
- **Plausible, not from evidence:** nine tubes in two rows, the back row offset half a pitch and fused to the front row
- **Plausible, not from evidence:** blind bores 1.5 mm above the base
- **Plausible, not from evidence:** 3 mm mounting plate

## Model and FT-1

- Bounding box 56.5 × 21.8 × 50.0 mm, volume 11.6 cm³ (94.6 g in IN718 by handbook density; 30.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.505x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.505 (up axis y, height 21.8 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.487 (up axis y, height 21.8 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.3 (up axis z, height 50.0 mm)
- Fine features: none flagged
- Full-size section that fits: the three-tube front row with one back tube, 50 mm tall: too tall for FT-1, so print a 11 mm tall full-size slice of the tubes on T3 (about 55 x 20 mm)

## Printing it on FT-1

The prototype is 50 mm tall; FT-1 builds are 11 mm (T3) or 15 mm (D40), so print a full-size 11 mm slice of the tube bank
(all nine tubes fit the 108 x 47 mm T3 plate). The 0.8 mm tube walls are above FT-1's resolution limit and make a good
IN718 or 316L thin-wall benchmark; print the axes vertical.
