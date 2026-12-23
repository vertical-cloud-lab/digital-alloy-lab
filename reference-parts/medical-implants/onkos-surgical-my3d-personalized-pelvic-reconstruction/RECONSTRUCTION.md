# Onkos Surgical My3D personalized pelvic reconstruction, generic 54 mm flanged cup (additive titanium, K212815): reconstruction

A patient-matched cup with flanges that bridge a large pelvic defect: the cup replaces the acetabulum and the iliac, ischial and pubic flanges are screwed to the remaining pelvic bone, carrying a liner for the femoral head.

Catalog row `onkos-surgical-my3d-personalized-pelvic-reconstruction` in [`../catalog.md`](../catalog.md). Process powder bed fusion (AM), material Ti-6Al-4V. **Fidelity D**: patient-specific; no dimensions are published, so the cup and flanges are a generic model

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `onkos-surgical-my3d-personalized-pelvic-reconstruction.step`, `onkos-surgical-my3d-personalized-pelvic-reconstruction.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K212815, My3D Personalized Pelvic Reconstruction](https://www.accessdata.fda.gov/cdrh_docs/pdf21/K212815.pdf) (US FDA (510(k) summary), 2022-07-06) | US-gov public record | personalized additive pelvic reconstruction: flanged cup fixed by screws |
| S2 | [Morphometric analysis of patient-specific 3D-printed acetabular cups: a comparative study of commercially available implants from 6 manufacturers](https://doi.org/10.1186/s41205-022-00160-w) (Hothi H, Henckel J, Bergiers S, Di Laura A, Schlueter-Brust K, Hart A; 3D Printing in Medicine 8:33, 2022) | CC BY 4.0 | typical porous-layer values of patient-specific cups (anonymized; est.) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Hemispherical cup with three flat flanges (iliac, ischial, pubic) that run outward from the rim and slope back from the opening plane by an estimated 25 degrees, as if lying on the bone around the acetabulum, each with screw holes; all flange numbers are estimates for a generic case.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 54 mm | est.: generic cup size; the implant is patient specific | +-8 |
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

- flanged cup fixed with screws (S1)

## Still guessed

- flange geometry
- cup wall
- hole positions
- **Plausible, not from evidence:** flange outlines, lengths and angles (patient specific)
- **Plausible, not from evidence:** screw-hole positions
- **Plausible, not from evidence:** rim and cup wall

## Model and FT-1

- Bounding box 71.8 × 103.0 × 27.0 mm, volume 19.9 cm³ (88.1 g in Ti-6Al-4V by handbook density; 53.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.407x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.407 (up axis z, height 27.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.33 (up axis z, height 27.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.202 (up axis x, height 71.85 mm)
- Fine features: smallest channel/hole 0.407 mm at 0.407 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the cup's polar cap inside a 35.8 mm circle fits D40 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.40x, on T3 (112 x 51 mm, 11 mm tall). The cup alone is 27 mm deep, taller than FT-1's 11-15 mm build height in every orientation. Print the cup's polar cap as a full-size section (`print/pole-cap-36mm.stl`).

## Regulatory route

- Regulator: FDA 510(k) K212815 (2022-07-06); K223348 (2023-01-30)

## Lattice (representative unit cell)

The outer envelope above is the reconstruction; the porous structure is represented by one parametric unit cell, solved so its computed porosity and pore size match the sourced values (method in `../_lib/medlib.py`). It is a stand-in with the right numbers, not a copy of the maker's lattice.

![lattice](lattice.png)

- Cell type: **voronoi** (est.: S2 says five of six makers use TPMS, one stochastic; the cell for this device is unknown)
- Sourced pore um: 1300 (S2 typical median (est., not this device))
- Sourced porosity pct: 60 (S2 typical median (est.))
- Sourced porous layer mm: 1.2 (S2 typical median (est.))
- Modeled: cell 5.81 x 5.81 x 5.81 mm, strut 1.08 mm (cell size from the sourced pore size, strut diameter from the sourced porosity)
- Computed on the model: porosity 60.0 %, pore size 1300 um (mean local thickness), largest sphere 2390 um, mean void intercept 2227 um
- FT-1 coupon `print/lattice-coupon.stl` (in the release zip): [10.0, 10.0, 5.2] mm, fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall); none flagged

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/pole-cap-36mm.stl` ([preview](print/pole-cap-36mm.png)) | 35.7 x 35.7 x 12.5 | D40 | the polar cap at full size, inside a 35.7 mm circle and 14.9 mm tall: the dome's porous outer layer on the dense wall, the apical hole and the edges of the nearest screw holes |
