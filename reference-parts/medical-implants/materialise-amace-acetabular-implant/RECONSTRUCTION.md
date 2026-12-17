# Materialise aMace patient-specific acetabular implant, generic 52 mm flanged cup (3D printed Ti-6Al-4V): reconstruction

A patient-matched cup with flanges that bridge a large pelvic defect: the cup replaces the acetabulum and the iliac, ischial and pubic flanges are screwed to the remaining pelvic bone, carrying a liner for the femoral head.

Catalog row `materialise-amace-acetabular-implant` in [`../catalog.md`](../catalog.md). Process powder bed fusion (AM), material Ti-6Al-4V. **Fidelity D**: patient-specific; no dimensions are published, so the cup and flanges are a generic model

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`materialise-amace-acetabular-implant.step`](materialise-amace-acetabular-implant.step), [`materialise-amace-acetabular-implant.stl`](materialise-amace-acetabular-implant.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Materialise aMace](https://www.materialise.com/en/healthcare/amace-acetabular-hip-implant) (Materialise, 2024) | copyrighted, cited only | 3D printed titanium acetabular implant, Ti-6Al-4V |
| S2 | [The first aMace case at the SMK](https://reseller.materialise.com/es/node/5207) (Materialise, 2011) | copyrighted, cited only | first clinical case (qualitative) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Hemispherical cup with three flanges (iliac, ischial, pubic) as sectors of a flared sleeve, each with screw holes; all flange numbers are estimates for a generic case.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 52 mm | est.: generic cup size; the implant is patient specific | +-8 |
| `wall` | 4 mm | est.: solid cup wall of a custom flanged cup | +-1 |
| `flange_t` | 3 mm | est.: flange plate thickness | +-1 |
| `iliac_h` | 38 mm | est.: iliac flange height above the rim, patient specific | +-15 |
| `ischial_h` | 26 mm | est.: ischial flange height, patient specific | +-10 |
| `pubic_h` | 20 mm | est.: pubic flange height, patient specific | +-10 |
| `hole_d` | 4.5 mm | est.: flange screws, 3.5-4.5 mm class | +-0.5 |
| `apex_hole_d` | 0 mm | est.: no apical hole modeled | n/a |
| `rim_band` | 5 mm | est.: liner taper seat at the rim | +-2 |
| `rim_taper` | 9 deg | est.: liner taper half-angle | +-3 |
| `n_scallops` | 0 count | est.: none modeled | +-4 |

## What the evidence pins down

- 3D printed Ti-6Al-4V cup with a flange fitted to the defect (S1)

## Still guessed

- flange geometry
- cup wall
- hole positions
- **Plausible, not from evidence:** flange outlines, heights and angles (patient specific)
- **Plausible, not from evidence:** screw-hole positions
- **Plausible, not from evidence:** rim and cup wall

## Model and FT-1

- Bounding box 56.8 × 62.1 × 61.7 mm, volume 23.0 cm³ (101.8 g in Ti-6Al-4V by handbook density; 61.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.264x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.194 (up axis x, height 56.84 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.264 (up axis x, height 56.84 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.264 (up axis x, height 56.84 mm)
- Fine features: smallest wall 0.264 mm at 0.264 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.264 mm at 0.264 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the cup's polar cap inside a 35.8 mm circle fits D40 at full size

## Printing it on FT-1

The implant does not fit FT-1 at full size. Print the cup's polar cap as a full-size section (`print/pole-cap-36mm.stl`) or the whole part at 50 % scale.

## Regulatory route

- Regulator: CE (custom-made); no FDA record
