# Dalian Zhongshan porous tantalum integrated acetabular prosthesis: 50 mm cup with a superolateral augment (LPBF Ta; estimated augment): reconstruction

The acetabular component of a total hip for a dysplastic hip: the cup sits at the true hip center while its built-in augment covers the deficient superolateral rim and is screwed to the ilium; it carries the polyethylene liner, and bone grows into its porous tantalum.

Catalog row `dalian-zhongshan-3d-printed-porous-tantalum-integrated-acetabular-prosthesis` in [`../catalog.md`](../catalog.md). Process LPBF (laser powder bed fusion of tantalum), material Ta. **Fidelity D**: only the FE model's 50 mm cup and 6.0 x 35 mm screws are stated (S1); the augment, the wall and the hole positions are designed per Crowe type or patient and are estimates

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `dalian-zhongshan-3d-printed-porous-tantalum-integrated-acetabular-prosthesis.step`, `dalian-zhongshan-3d-printed-porous-tantalum-integrated-acetabular-prosthesis.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Biomechanical analysis and clinical observation of 3D-printed acetabular prosthesis for the acetabular reconstruction of total hip arthroplasty in Crowe III hip dysplasia (Liu Y, Wang F, Ying J, et al.)](https://doi.org/10.3389/fbioe.2023.1219745) (Frontiers in Bioengineering and Biotechnology 11:1219745, 2023-09-15) | CC BY 4.0 | LPBF tantalum, porous structure applied in Magics; FE model with a 50 mm cup, 6.0 x 35 mm screws through the augment, a polyethylene liner and a 32 mm head |
| S2 | [Application of Three-Dimensional Printing Integrated Acetabular Prosthesis In the Treatment of Hip Dysplasia In Total Hip Arthroplasty (Zhao D, Li J, Ying J, et al.)](https://doi.org/10.1016/j.arth.2025.05.024) (Journal of Arthroplasty 40(11):2938-2947, 2025-11) | copyrighted, cited only | a series of IAPs designed for each Crowe type; 85 patients (no dimensions) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

medlib.acetabular_shell (50 mm, 4.5 mm wall, plain rim) united with a box on its superolateral side whose vertical edges are rounded; the cup cavity is cut again through the union, and two 6.5 mm holes run from the cavity through the augment, tilted 15 deg toward the dome side.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `cup_od` | 50 mm | S1 (stated: the 50 mm cup of the FE model) | +-0.5 |
| `wall` | 4.5 mm | est.: cup wall | +-1 |
| `aug_w` | 34 mm | est.: augment width along the rim | +-8 |
| `aug_reach` | 15 mm | est.: how far the augment stands out from the cup's outer surface, superolaterally | +-8 |
| `aug_h` | 25 mm | est.: augment height from the rim plane toward the dome | +-10 |
| `aug_r` | 5 mm | est.: rounding of the augment's vertical edges | +-2 |
| `screw_d` | 6 mm | S1 (stated: 6.0 mm screws in the FE model) | +-0.2 |
| `hole_d` | 6.5 mm | est.: clearance for the 6.0 mm screws | +-0.3 |
| `screw_len` | 35 mm | S1 (stated: 35 mm screws in the FE model; recorded only) | +-2 |
| `n_holes` | 2 count | est.: two screws through the augment | +-1 |
| `hole_x` | 8 mm | est.: holes 8 mm either side of the augment's middle | +-3 |
| `hole_tilt` | 15 deg | est.: screws tilted 15 deg from the rim plane toward the dome side, into the ilium | +-10 |

## What the evidence pins down

- 50 mm cup (S1, FE model)
- 6.0 x 35 mm screws through the augment (S1)
- one-piece cup and augment in printed tantalum (S1, S2)

## Still guessed

- the augment's size and shape (per Crowe type or patient)
- the wall
- hole positions and angles
- the lattice
- **Plausible, not from evidence:** 4.5 mm cup wall
- **Plausible, not from evidence:** a rounded augment block 34 mm wide standing 15 mm out from the cup and 25 mm tall
- **Plausible, not from evidence:** two screw holes through it, tilted into the ilium
- **Plausible, not from evidence:** plain cup interior (the liner's fixation is not described)
- **Plausible, not from evidence:** the porous tantalum drawn solid

## Model and FT-1

- Bounding box 50.0 × 65.0 × 25.0 mm, volume 31.7 cm³ (526.3 g in Ta by handbook density; 84.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.529x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.44 (up axis z, height 25.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.529 (up axis z, height 25.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.308 (up axis z, height 25.0 mm)
- Fine features: none flagged
- Full-size section that fits: an 11 mm slice of the augment across its screw holes (about 34 x 32 x 11 mm) fits T3 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.52x, on D40 (39.8 mm, 15 mm tall). Worth printing at full size: an 11 mm slice of the augment across its screw holes, with the strip of cup wall it joins, laid flat.

## Regulatory route

- Regulator: custom device, hospital ethics approval (China); no registration stated

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/pole-cap-36mm.stl` ([preview](print/pole-cap-36mm.png)) | 35.7 x 35.7 x 14.9 | D40 | the polar cap at full size, inside a 35.7 mm circle and 14.9 mm tall: the dome's porous outer layer on the dense wall, the apical hole and the edges of the nearest screw holes |
