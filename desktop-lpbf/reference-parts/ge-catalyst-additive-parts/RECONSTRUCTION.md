# GE Catalyst additive parts family (12 stand-in solids, no part-specific geometry): reconstruction

Family row for the GE Catalyst turboprop's 12 additive parts, which consolidate 855 conventional parts (S1).

Catalog row `ge-catalyst-additive-parts` in [`../catalog.md`](../catalog.md). Process LPBF, material titanium and steel. **Fidelity D**: the row is a family of 12 parts and nothing about their geometry is public here; four housings, four brackets and four tubes stand in. See the fuel heater / exhaust case / C-sump row for named parts.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ge-catalyst-additive-parts.step`](ge-catalyst-additive-parts.step), [`ge-catalyst-additive-parts.stl`](ge-catalyst-additive-parts.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Catalyst engine certification testing about to begin](https://www.geaerospace.com/press-release/business-general-aviation/catalysttm-engine-certification-testing-about-begin) (GE Aerospace, 2018-05-28) | copyrighted, cited only | 12 additive parts replace 855 conventionally manufactured parts |
| S2 | [GE Catalyst turboprop with 3D printed parts gets FAA certification](https://all3dp.com/4/ge-catalyst-turboprop-engine-with-3d-printed-parts-gets-faa-certification/) (All3DP, 2023) | copyrighted, cited only | titanium and steel printed parts |
| S3 | [GE Aerospace's 3D printed Catalyst engine receives new FAA certification](https://3dprintingindustry.com/news/ge-aerospaces-3d-printed-catalyst-engine-receives-new-faa-certification-237011/) (3D Printing Industry, 2025-03-05) | copyrighted, cited only | titanium, 12 printed parts |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

No geometry is public, so 12 generic stand-ins (ring housing, bracket, tube) are laid on a grid purely to give the catalog a model; do not read any dimension as Catalyst data.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `n_parts` | 12 count | S1 (stated 12 additive parts) | exact |
| `pitch` | 130 mm | layout only: spacing of the display grid | - |
| `ring_od` | 110 mm | est.: plausible for this part type, not published | unknown |
| `ring_len` | 30 mm | est.: plausible for this part type, not published | unknown |
| `ring_wall` | 2 mm | est.: plausible for this part type, not published | unknown |
| `bracket` | 60 mm | est.: plausible for this part type, not published | unknown |
| `tube_od` | 24 mm | est.: plausible for this part type, not published | unknown |
| `tube_len` | 80 mm | est.: plausible for this part type, not published | unknown |
| `tube_wall` | 1.5 mm | est.: plausible for this part type, not published | unknown |

## What the evidence pins down

- 12 additive parts replace 855 conventional parts (S1)

## Still guessed

- which 12 parts they are beyond the three named in the sibling row
- all geometry
- **Plausible, not from evidence:** every solid: 4 ring housings, 4 brackets, 4 tubes laid out on a 4 x 3 grid

## Model and FT-1

- Bounding box 500.2 × 370.2 × 80.2 mm, volume 252.0 cm³ (None g in titanium and steel by handbook density; 672.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.127x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.127 (up axis z, height 80.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0663 (up axis z, height 80.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0405 (up axis y, height 370.0 mm)
- Fine features: smallest wall 0.191 mm at 0.127 scale: BELOW FT-1's resolution (< 0.2 mm, est.)
- Full-size section that fits: a bracket stand-in's 60 x 30 x 3 mm base plate at full size on T3 (placeholder only)

## Printing it on FT-1

This is a placeholder family. A bracket stand-in (60 x 30 mm base, 24 mm upright) fits T3 at full size as a base plate only (11 mm builds); the whole stand-ins need scaling. For real Catalyst geometry see the exhaust case, C-sump and fuel heater row.
