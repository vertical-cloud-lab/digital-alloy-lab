# DePuy Synthes 3D Additive TriFlange acetabular cup, 66 mm (additive Ti-6Al-4V ELI, K201348): reconstruction

A patient-matched cup with flanges that bridge a large pelvic defect: the cup replaces the acetabulum and the iliac, ischial and pubic flanges are screwed to the remaining pelvic bone, carrying a liner for the femoral head.

Catalog row `depuy-synthes-3d-additive-triflange-acetabular-cup` in [`../catalog.md`](../catalog.md). Process powder bed fusion (AM), material Ti-6Al-4V. **Fidelity D**: only the 66 mm cup OD and the three-flange layout are stated (S1); flanges are patient specific

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`depuy-synthes-3d-additive-triflange-acetabular-cup.step`](depuy-synthes-3d-additive-triflange-acetabular-cup.step), [`depuy-synthes-3d-additive-triflange-acetabular-cup.stl`](depuy-synthes-3d-additive-triflange-acetabular-cup.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K201348, DePuy 3D Additive TriFlange Acetabular Cup](https://www.accessdata.fda.gov/cdrh_docs/pdf20/K201348.pdf) (US FDA (510(k) summary), 2022-06-16) | US-gov public record | 66 mm OD cup, three flanges (ilium, ischium, pubis), additive Ti6Al4V ELI, Porocoat |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Hemispherical cup with three flanges (iliac, ischial, pubic) as sectors of a flared sleeve, each with screw holes; all flange numbers are estimates for a generic case.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 66 mm | S1 (stated 66 mm OD) | exact |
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

- 66 mm OD cup with three flanges (S1)

## Still guessed

- flange geometry
- cup wall
- hole positions
- **Plausible, not from evidence:** flange outlines, heights and angles (patient specific)
- **Plausible, not from evidence:** screw-hole positions
- **Plausible, not from evidence:** rim and cup wall

## Model and FT-1

- Bounding box 70.8 × 76.1 × 68.7 mm, volume 35.0 cm³ (155.2 g in Ti-6Al-4V by handbook density; 93.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.218x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.16 (up axis z, height 68.71 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.218 (up axis z, height 68.71 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.218 (up axis z, height 68.71 mm)
- Fine features: smallest wall 0.218 mm at 0.218 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.218 mm at 0.218 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the cup's polar cap inside a 35.8 mm circle fits D40 at full size

## Printing it on FT-1

The implant does not fit FT-1 at full size. Print the cup's polar cap as a full-size section (`print/pole-cap-36mm.stl`) or the whole part at 50 % scale.

## Regulatory route

- Regulator: FDA 510(k) K201348 (2022-06-16); K232556 (2023-09-20)
