# Materialise aMace patient-specific acetabular implant, generic 52 mm flanged cup (3D printed Ti-6Al-4V): reconstruction

A patient-matched cup with flanges that bridge a large pelvic defect: the cup replaces the acetabulum and the iliac, ischial and pubic flanges are screwed to the remaining pelvic bone, carrying a liner for the femoral head.

Catalog row `materialise-amace-acetabular-implant` in [`../catalog.md`](../catalog.md). Process powder bed fusion (AM), material Ti-6Al-4V. **Fidelity D**: patient-specific; no dimensions are published, so the cup and flanges are a generic model

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `materialise-amace-acetabular-implant.step`, `materialise-amace-acetabular-implant.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Materialise aMace](https://www.materialise.com/en/healthcare/amace-acetabular-hip-implant) (Materialise, 2024) | copyrighted, cited only | 3D printed titanium acetabular implant, Ti-6Al-4V |
| S2 | [The first aMace case at the SMK](https://reseller.materialise.com/es/node/5207) (Materialise, 2011) | copyrighted, cited only | first clinical case (qualitative) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Hemispherical cup with three flat flanges (iliac, ischial, pubic) that run outward from the rim and slope back from the opening plane by an estimated 25 degrees, as if lying on the bone around the acetabulum, each with screw holes; all flange numbers are estimates for a generic case.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 52 mm | est.: generic cup size; the implant is patient specific | +-8 |
| `wall` | 4 mm | est.: solid cup wall of a custom flanged cup | +-1 |
| `flange_t` | 3 mm | est.: flange plate thickness | +-1 |
| `iliac_len` | 40 mm | est.: iliac flange length beyond the rim, patient specific | +-15 |
| `iliac_w` | 26 mm | est.: iliac flange width | +-8 |
| `ischial_len` | 26 mm | est.: ischial flange length beyond the rim, patient specific | +-10 |
| `ischial_w` | 18 mm | est.: ischial flange width | +-6 |
| `pubic_len` | 20 mm | est.: pubic flange length beyond the rim, patient specific | +-10 |
| `pubic_w` | 14 mm | est.: pubic flange width | +-5 |
| `flange_tilt` | 25 deg | est.: the flanges slope back from the opening plane to lie on the bone around the acetabulum | +-15 |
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
- **Plausible, not from evidence:** flange outlines, lengths and angles (patient specific)
- **Plausible, not from evidence:** screw-hole positions
- **Plausible, not from evidence:** rim and cup wall

## Model and FT-1

- Bounding box 70.4 × 101.3 × 26.0 mm, volume 18.7 cm³ (82.7 g in Ti-6Al-4V by handbook density; 49.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.423x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.423 (up axis z, height 26.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.337 (up axis z, height 26.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.205 (up axis x, height 70.44 mm)
- Fine features: smallest channel/hole 0.423 mm at 0.423 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the cup's polar cap inside a 35.8 mm circle fits D40 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.42x, on T3 (112 x 51 mm, 11 mm tall). The cup alone is 26 mm deep, taller than FT-1's 11-15 mm build height in every orientation. Print the cup's polar cap as a full-size section (`print/pole-cap-36mm.stl`).

## Regulatory route

- Regulator: CE (custom-made); no FDA record

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/pole-cap-36mm.stl` ([preview](print/pole-cap-36mm.png)) | 35.7 x 35.7 x 13.1 | D40 | the polar cap at full size, inside a 35.7 mm circle and 14.9 mm tall: the dome's porous outer layer on the dense wall, the apical hole and the edges of the nearest screw holes |
