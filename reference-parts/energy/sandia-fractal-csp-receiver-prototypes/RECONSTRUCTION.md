# Sandia fractal-like CSP receiver prototype, 45 degree offset tubes (IN718, LPBF, 5 cm tall): reconstruction

Test article for a solar-tower receiver: offset tubes trap reflected sunlight, so the panel's effective absorptance rises from about 86 % to 92 % in Sandia's models; the printed IN718 parts were tested on sun (S1, S3).

Catalog row `sandia-fractal-csp-receiver-prototypes` in [`../catalog.md`](../catalog.md). Process LPBF (GPI Prototype & Manufacturing Services), material IN718. **Fidelity C**: S1 states the 5 cm height and the 1 mm walls; the tube count, the open ends, the missing base plate and the tangent layout are read from S1's photo of the six parts, and the tube diameter is scaled from that photo against the stated height, agreeing with the 11.764 mm tube S2 states for the same study's models. No drawing of the printed parts is public.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`sandia-fractal-csp-receiver-prototypes.step`](sandia-fractal-csp-receiver-prototypes.step), [`sandia-fractal-csp-receiver-prototypes.stl`](sandia-fractal-csp-receiver-prototypes.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Fractal-like materials design with optimized radiative properties for high-efficiency solar energy conversion (SAND2016-9526)](https://doi.org/10.2172/1431480) (Sandia National Laboratories, 2016-09) | Sandia report approved for public release (OSTI 1431480); cited only | first-generation meso-scale parts (flat plate; 0, 30 and 45 degree offset tubes; diamond tubes; offset rectangles) are all 5 cm tall, IN718 by powder bed fusion (pp. 28-29, Fig. 16 photo); the modeled pieces are hollow with 1 mm walls (p. 14); second-generation parts with manifolds, about 5 x 5 cm frontal area, 1 mm walls (pp. 31-33) |
| S2 | [Coupled optical-thermal-fluid and structural analyses of novel light-trapping tubular panels for concentrating solar power receivers](https://www.osti.gov/biblio/1263966) (Sandia National Laboratories, Proc. SPIE 9559 (OSTI 1263966), 2015) | cited only | light-trapping tube models: 1 mm wall, 11.764 mm OD, offsets of 0, 15, 30 and 45 degrees (Fig. 3) |
| S3 | [Testing and optical modeling of novel concentrating solar receiver geometries to increase light trapping and effective solar absorptance](https://doi.org/10.1117/12.2186647) (Sandia National Laboratories, Proc. SPIE 9559, 2015) | copyrighted, cited only | IN718 receiver shapes made by LPBF (GPI Prototype & Manufacturing Services), each 5 cm tall; on-sun at about 30 W/cm2 for up to 2 min; modeled absorptance 86 % to 92 %; its slides (OSTI 1296518) carry the same photo as S1 Fig. 16 |
| S4 | [Edison literature search: hydrogen, fuel cells, electrolyzers, CSP and compact heat exchangers](../edison/hydrogen-fuelcells-csp-hx/answer.md) (this repository, edison/hydrogen-fuelcells-csp-hx/answer.md, 2026-12-17) | search summary (ours) | summary |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 states that the first-generation parts are all 5 cm tall, printed in IN718, and that the meso-scale pieces have
   1 mm walls. Its photo of the six parts shows five open tubes per offset-tubes part, three in front and two behind,
   standing without a base plate.
2. In that photo five tubes span 173 px on the 0 degree part, so one tube is 34.6 px, and the tube silhouette is 132 px
   tall; correcting for the 42 degree view (from the rim ellipses) gives OD / height 0.22 to 0.24, so about 11.5 mm.
   S2's tube models use 11.764 mm, which is used here.
3. The widths of the 30 and 45 degree parts are 0.88 and 0.785 of the 0 degree part, as for five tangent tubes at those
   angles (0.89 and 0.77), so neighbors touch at the offset angle: centers 8.1 mm apart along the row and 8.1 mm deep.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `height` | 50 mm | S1 (stated: the parts are all 5 cm tall) | +-1 |
| `tube_od` | 11.76 mm | S2 (stated for the modeled light-trapping tubes: 11.764 mm); S1 Fig. 16 gives about 11.5 mm (+-10 %), scaled from five tubes 173 px across against the 50 mm height with a 42 degree view correction | +-1 |
| `tube_wall` | 1 mm | S1 (stated: hollow with a wall thickness of 1 mm) and S2 (1 mm) | +-0.2 |
| `offset` | 45 deg | S1 (the 45 degree offset-tubes part; S1 Fig. 16 widths match tangent tubes at 0, 30 and 45 degrees: 0.88 and 0.785 of the 0 degree part against 0.89 and 0.77 predicted) | 0 |
| `count` | 5 count | S1 Fig. 16 (five tubes per part, three in front and two behind) | 0 |
| `overlap` | 0.3 mm | est.: adjacent tubes are tangent in S1; the model overlaps them 0.3 mm so they fuse along a strip instead of a line | +-0.3 |

## What the evidence pins down

- the six first-generation shapes, all 5 cm tall, IN718 by powder bed fusion (S1)
- 1 mm walls (S1, S2) and 11.764 mm tubes in the companion models (S2)
- five tubes per offset-tubes part, three in front and two behind, tangent at the offset angle, no base plate (S1 Fig. 16)
- on-sun at about 30 W/cm2 for up to 2 min; modeled absorptance 86 % to 92 % (S3)

## Still guessed

- the bottom ends
- how much the tangent tubes fuse in the print
- **Plausible, not from evidence:** tubes open at both ends (the photo shows open tops; the bottoms are not visible)
- **Plausible, not from evidence:** neighbors overlapped 0.3 mm so the solid fuses along a strip

## Model and FT-1

- Bounding box 44.2 × 19.9 × 50.0 mm, volume 8.3 cm³ (68.3 g in IN718 by handbook density; 22.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.554x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.554 (up axis y, height 19.85 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.537 (up axis y, height 19.85 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.34 (up axis x, height 44.16 mm)
- Fine features: none flagged
- Full-size section that fits: an 11 mm tall slice of all five tubes at full size on T3 (about 44 x 20 mm)

## Printing it on FT-1

The part is 50 mm tall, too tall for FT-1 (11 mm on T3, 15 mm on D40), so print a full-size 11 mm slice of the five
tubes on T3 (44 x 20 mm), axes vertical. The 1 mm walls and the strip where neighbors fuse make it a thin-wall IN718 or
316L benchmark.
