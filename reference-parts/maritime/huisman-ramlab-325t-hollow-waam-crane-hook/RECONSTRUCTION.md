# Huisman / RAMLAB hollow four-prong WAAM crane hook, SWL 325 t (2018 consortium with DNV GL, BV and ABS): reconstruction

Four-prong (quad) offshore crane hook for heavy lifts; designed hollow so WAAM saves material and time. Announced in 2018 by a Huisman / RAMLAB consortium; completion not confirmed in the sources found.

Catalog row `huisman-ramlab-325t-hollow-waam-crane-hook` in [`../catalog.md`](../catalog.md). Process WAAM (wire-arc DED) at RAMLAB, voestalpine Böhler Welding wire, Autodesk PowerMill toolpaths, material HSLA steel. **Fidelity C**: span, height and mass stated (over 1 x 1 m, almost 1,000 kg; S1, S2); hub and prong layout and the hollow section scaled from RAMLAB's render and section photo (S1).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `huisman-ramlab-325t-hollow-waam-crane-hook.step` and `huisman-ramlab-325t-hollow-waam-crane-hook.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Huisman and RAMLAB Initiate Consortium To Produce World's Heaviest 3D Printed Steel Crane Hook](https://jpt.spe.org/huisman-and-ramlab-initiate-consortium-produce-worlds-heaviest-3d-printed-steel-crane-hook) (JPT / SPE, 2018-06-10) | copyrighted, cited only | render 'ogf-2018-ramlab-hero' (four-prong hollow hook in Autodesk PowerMill, source RAMLAB): hub and prong layout; photo 'ogf-2018june-ramlab-xsect-prong': a printed hollow prong section (kidney-shaped shell); over 1 x 1 m |
| S2 | [Class societies join 3D printed hook development](https://www.offshore-mag.com/business-briefs/article/16803212/class-societies-join-3d-printed-hook-development) (Offshore magazine, 2018-06-12) | copyrighted, cited only | SWL 325 t; over 1 x 1 m; almost 1,000 kg; DNV GL, Bureau Veritas, ABS |
| S3 | [Maritime applications of additive manufacturing (review)](https://doi.org/10.3390/met16020192) (Lampros & Zervaki, Metals (MDPI), 2026) | CC BY 4.0 | via Edison's geometry query: four prongs, about 1 m span, about 1 t, hollow shell with internal voids |
| S4 | [Possible applications of additive manufacturing technologies in shipbuilding: a review](https://doi.org/10.3390/machines8040084) (Ziółkowski & Dyl, Machines (MDPI), 2020) | CC BY 4.0 | via Edison's geometry query: in-process photo of a hollow prong section on a build plate |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

RAMLAB's render in S1 (524 x 433 px) shows a hub (octagonal collar with a bore on a tapering column and a small stub below) and four prongs at 90 deg that leave the column low, bulge outward and rise to tips above the collar. With the stated span of over 1 m set to 1,050 mm across the prongs (450 px), the collar is about 380 mm across and the prongs about 300 mm thick at the base, tapering to about 140 mm. The section photo shows a kidney-shaped shell whose wall is about 17 % of the section width on each side. Each prong is lofted from 12 ellipses along a spline and hollowed by a smaller loft that stops short of both ends (a sealed void); the four prongs are fused to the hub (or kept as a compound if OCC's fuse fails; see notes).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `span` | 1050 mm | S1/S2 (stated: over 1 x 1 m outer dimensions), read as the prong-to-prong span | +-5 % |
| `height` | 1000 mm | S1/S2 (stated: over 1 x 1 m) | +-10 % |
| `mass` | 1000 kg | S2 (stated: almost 1,000 kg) — check value: compare part.yaml's mass | +-10 % |
| `collar_w` | 380 mm | S1 render: octagonal collar about 175 px of the 450 px span | +-40 mm |
| `collar_h` | 120 mm | S1 render | +-40 mm |
| `collar_bore` | 250 mm | S1 render: bore about two thirds of the collar | +-40 mm |
| `column_top` | 250 mm | S1 render: column under the collar about 0.65 of its width | +-40 mm |
| `column_bot` | 150 mm | S1 render: column tapers toward the bottom stub | +-40 mm |
| `stub_d` | 80 mm | S1 render: small round stub under the column | +-20 mm |
| `prong_base` | 300 mm | S1 render: prongs about 0.29 of the span thick at their base | +-50 mm |
| `prong_tip` | 140 mm | S1 render: tips about half the base | +-40 mm |
| `wall` | 0.17 x section | S1 section photo: shell wall about 95 px of a 520 px section on each side | +-0.04 |

## What the evidence pins down

- four prongs around a central hub with a collar on top, tips rising above the collar (S1 render)
- hollow prongs: a printed shell with a void, wall about 17 % of the section each side (S1 section photo)
- SWL 325 t, over 1 x 1 m, almost 1,000 kg, DNV GL, BV and ABS in the consortium (S2)

## Still guessed

- prong centerline, section size and taper
- hub dimensions and shank connection
- whether the hook was completed and certified (no report found)
- **Plausible, not from evidence:** prongs as hollow elliptical lofts along a spline (the real section is kidney-shaped)
- **Plausible, not from evidence:** sealed internal voids (no vent holes drawn)
- **Plausible, not from evidence:** octagonal hub column and collar sizes

## Model and FT-1

- Bounding box 858.2 × 858.2 × 973.4 mm, volume 125171.0 cm³ (982592.7 g in HSLA steel by handbook density; 334206.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0175x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0128 (up axis x, height 858.18 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0175 (up axis x, height 858.18 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0175 (up axis x, height 858.18 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 11 mm slab of one hollow prong section (about 300 x 280 mm) exceeds T3; print the whole hook at 0.04x, or a 0.15x prong section slab

## Printing it on FT-1

At full size a 1 t WAAM part. On FT-1 print the whole hook at about 0.04x on D40 or T3 (about 42 mm across), where the hollow prongs close up, or a 0.15x slab through one prong (about 45 x 42 mm, 11 mm tall) that keeps the shell and void visible.

## Notes

Fused into one solid. Edison's geometry query (reference-parts/maritime/edison/part-geometry-details) adds the two MDPI reviews (S3, S4).
