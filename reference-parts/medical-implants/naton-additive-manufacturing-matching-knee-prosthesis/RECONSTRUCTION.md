# Naton AM matching knee: printed CoCrMo femoral component, mid size (about 65 x 60 mm; estimated, patient-matched): reconstruction

The femoral component of a cemented total knee: it caps the resected distal femur, its condyles roll and slide on the polyethylene insert on the tibial tray, and its anterior flange carries the patella in the trochlear groove.

Catalog row `naton-additive-manufacturing-matching-knee-prosthesis` in [`../catalog.md`](../catalog.md). Process laser powder bed fusion (laser additive manufacturing of CoCrMo powder), material CoCrMo. **Fidelity D**: the NMPA notice (S1) gives the components, alloy and process but no dimensions, and every part is patient-matched; the envelope is a typical mid-size femoral component

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `naton-additive-manufacturing-matching-knee-prosthesis.step`, `naton-additive-manufacturing-matching-knee-prosthesis.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive Manufacturing Matching Knee Prosthesis approved](https://english.nmpa.gov.cn/2023-11/17/c_964059.htm) (NMPA (English site), 2023-11-17) | government public notice, cited only | printed CoCrMo femoral condylar and tibial tray components, patient-matched to the osteotomy planes, cemented, bionic joint surface (no dimensions) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Sagittal J profile (outer spline, inner five-cut polyline) extruded across the width; intersected with a coronal outline (flange narrowing to its top, rounded outer distal edges) and a plan outline with rounded corners; intercondylar notch, trochlear groove and two pegs cut or added in plain CadQuery.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `ML` | 65 mm | est.: mediolateral width of a mid-size femoral component (adult sizes run about 55-78 mm); patient-matched, no sizes published | +-6 |
| `AP` | 60.5 mm | est.: anteroposterior size from the posterior condyles to the anterior flange (about 0.93 of ML) | +-6 |
| `t_distal` | 9 mm | est.: distal condyle thickness (typical 8-10 mm) | +-1 |
| `t_post` | 8 mm | est.: posterior condyle thickness | +-1 |
| `t_ant` | 5.5 mm | est.: anterior flange thickness | +-1 |
| `flange_h` | 44 mm | est.: height of the anterior flange above the distal cut | +-5 |
| `post_h` | 34 mm | est.: height of the posterior condyles above the distal cut | +-4 |
| `chamfer` | 9.5 mm | est.: size of the 45 deg anterior and posterior chamfer cuts | +-2 |
| `notch_w` | 18 mm | est.: intercondylar notch width (cruciate-retaining shape) | +-3 |
| `notch_front` | 6 mm | est.: notch runs forward to about the front of the distal cut (center of its rounded end) | +-4 |
| `groove_depth` | 2 mm | est.: trochlear groove depth on the anterior flange | +-1 |
| `groove_r` | 14 mm | est.: trochlear groove radius | +-4 |
| `edge_r` | 8 mm | est.: coronal rounding of the outer condyle edges | +-3 |
| `peg_d` | 6 mm | est.: fixation peg diameter | +-1 |
| `peg_len` | 10 mm | est.: fixation peg length above the distal cut | +-3 |
| `peg_x` | 20 mm | est.: pegs centered on each condyle | +-3 |

## What the evidence pins down

- printed CoCrMo femoral component, cemented, patient-matched to the osteotomy planes (S1)

## Still guessed

- every dimension and the articular curvature (the bionic surface of S1 is not published)
- CR versus PS shape
- peg layout
- the printed tibial tray (not modeled)
- **Plausible, not from evidence:** 65 x 60 mm envelope
- **Plausible, not from evidence:** J-shaped sagittal profile over five bone cuts
- **Plausible, not from evidence:** cruciate-retaining intercondylar notch
- **Plausible, not from evidence:** trochlear groove
- **Plausible, not from evidence:** two fixation pegs
- **Plausible, not from evidence:** smooth cemented inner surfaces (no cement pockets drawn)

## Model and FT-1

- Bounding box 65.0 × 61.0 × 53.2 mm, volume 42.5 cm³ (352.7 g in CoCrMo by handbook density; 113.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.282x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.207 (up axis z, height 53.25 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.282 (up axis z, height 53.25 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.254 (up axis z, height 53.25 mm)
- Fine features: none flagged
- Full-size section that fits: one distal condyle slab about 24 mm wide, cut 1 mm above the distal cut with its peg root, fits D40 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.28x, on D40 (39.8 mm, 15 mm tall). Worth printing at full size: one condyle's distal slab (the distal cut with its peg and the outer condyle surface below it), laid on the flat cut face.

## Regulatory route

- Regulator: NMPA (China) Class III, 2023

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/lower-slab-11mm.stl` ([preview](print/lower-slab-11mm.png)) | 65 x 46.8 x 10.8 | T3 | the lowest 10.9 mm of the femoral component as modeled, at full size, cut flat and trimmed to the T3 plate: the condyles' outer surface and the bone face behind it |
