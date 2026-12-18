# UIUC LiMIT-style liquid-lithium divertor plate with three DMLS 316L ordered foams (tri-fold foam plate, 60 x 120 mm; SLiDE e-beam tested to 6.8 MW/m2): reconstruction

Topside plate of a liquid-lithium divertor module: the printed lattices hold the flowing lithium's surface against dryout under a heat stripe.

Catalog row `uiuc-limit-dmls-316l-ordered-foam-lithium-plate` in [`../catalog.md`](../catalog.md). Process LPBF, material 316L. **Fidelity C**: plate size and the three lattices' strut sizes and pitches are stated in S1; foam height, zone layout, base thickness and screw holes are scaled from S1 fig. 3 using the 120 mm plate length.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `uiuc-limit-dmls-316l-ordered-foam-lithium-plate.step` and `uiuc-limit-dmls-316l-ordered-foam-lithium-plate.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Structured large-pore foams improve thermal performance of LiMIT-style liquid lithium PFC (Nucl. Fusion 62, 016022; accepted manuscript OSTI 1846951)](https://www.osti.gov/servlets/purl/1846951) (University of Illinois Urbana-Champaign, 2022) | accepted manuscript, cited only | sec. 2.1 and fig. 2: cubic lattices of square struts in 316L, Af 0.5 x 0.5 mm struts at 3 mm, Bf 1 x 1 mm at 3 mm, Cf 1 x 1 mm at 2 mm; DMLS by Protolabs on the standard-resolution 30 um printer, built corner up at 45 degrees from each axis to avoid supports inside the foams; fig. 3 the tri-fold plate in the base module, side view and close-up; sec. 2.3: 60 mm by 120 mm removable topside plates on a common base module; sec. 3: 20 psi helium cooling, 0.02-0.07 T flow tests; e-beam to 300 mA, 6.8 MW/m2 peak held 5 s, bulk lithium under 300 C, no dryout |
| S2 | [Doi link to the published article](https://doi.org/10.1088/1741-4326/ac39f3) (IOP Publishing, 2022) | copyrighted, cited only | the published version of S1 |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A 120 x 60 x 3 mm 316L plate carrying three simple cubic lattices of square struts, each about 37 x 50 mm and three cells tall: Cf (1 mm struts, 2 mm pitch), Bf (1 mm, 3 mm) and Af (0.5 mm, 3 mm). Each lattice is a block minus three orthogonal arrays of square pores; vertical pores open through the top.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `plate_l` | 120 mm | S1 sec. 2.3: 60 mm by 120 mm removable topside plates | +-0 |
| `plate_w` | 60 mm | S1 sec. 2.3: 60 mm wide | +-0 |
| `base_t` | 3 mm | est.: base plate under the foams (S1 fig. 3 side view, scaled from the 120 mm length) | +-1.5 |
| `foam_h` | 9.5 mm | est.: foam height above the base, about three 3 mm cells (S1 fig. 3 side view) | +-3 |
| `zone_l` | 37 mm | est.: length of each of the three foam zones along the plate (S1 fig. 3) | +-3 |
| `zone_w` | 50 mm | est.: width of the foam zones, leaving margins for the screws (S1 fig. 3) | +-4 |
| `af_s` | 0.5 mm | S1 fig. 2: case Af, 0.5 x 0.5 mm struts | +-0 |
| `af_p` | 3 mm | S1 fig. 2: case Af, 3 mm lattice dimension | +-0 |
| `bf_s` | 1 mm | S1 fig. 2: case Bf, 1 x 1 mm struts | +-0 |
| `bf_p` | 3 mm | S1 fig. 2: case Bf, 3 mm lattice dimension | +-0 |
| `cf_s` | 1 mm | S1 fig. 2: case Cf, 1 x 1 mm struts | +-0 |
| `cf_p` | 2 mm | S1 fig. 2: case Cf, 2 mm lattice dimension | +-0 |
| `screw_d` | 3.4 mm | est.: four screw holes at the zone boundaries holding the plate to the base module (S1 fig. 3) | +-1 |

## What the evidence pins down

- 60 mm x 120 mm removable topside plate (S1)
- Af 0.5 mm struts at 3 mm; Bf 1 mm at 3 mm; Cf 1 mm at 2 mm; cubic lattices of square struts in 316L (S1)
- DMLS by Protolabs, 30 um layers, built corner up at 45 degrees without supports inside the foams (S1)
- 6.8 MW/m2 peak in SLiDE with no dryout (S1)

## Still guessed

- foam height and how the lattice meets the base
- zone boundaries and screw positions
- **Plausible, not from evidence:** three equal zones in the order Cf, Bf, Af along the plate (S1 fig. 3)
- **Plausible, not from evidence:** foam height about 9.5 mm
- **Plausible, not from evidence:** four screw holes at the zone boundaries
- **Plausible, not from evidence:** 3 mm base plate

## Model and FT-1

- Bounding box 120.0 × 60.0 × 13.0 mm, volume 39.2 cm³ (311.3 g in 316L by handbook density; 104.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.783x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.783 (up axis z, height 13.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.267 (up axis z, height 13.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.173 (up axis y, height 60.0 mm)
- Fine features: smallest wall 0.392 mm at 0.783 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.783 mm at 0.783 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a 36 x 36 mm piece of the Af lattice (0.5 mm struts at 3 mm) with its base

## Printing it on FT-1

Does not fit FT-1 whole (120 x 60 mm). A full-size 36 x 36 mm piece of the Af zone is cut (print/), with only the top 1.5 mm of the base so it is 11 mm tall for the T3 plate: 0.5 mm struts at 3 mm pitch, the finest of the three lattices. S1 built the plate corner-up at 45 degrees so the lattice needed no supports; FT-1 can try it flat, base down, where the horizontal 0.5 mm bars bridge 2.5 mm gaps. Same alloy as FT-1's 316L.
