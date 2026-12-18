# Conformis iTotal CR patient-specific femoral component, typical medium (about 66 x 60 mm, est.; AM CoCr, K133560): reconstruction

The femoral component of a total knee, made for one patient: it caps the resected distal femur (cemented), its condyles roll and slide on the polyethylene insert on the tibial component, and its anterior flange carries the patella in the trochlear groove.

Catalog row `conformis-itotal-cr-additive-cocr-femoral-component` in [`../catalog.md`](../catalog.md). Process additive manufacturing from CoCr alloy powder (S1; machine and energy source not named), material CoCr alloy. **Fidelity D**: patient-specific: S1 gives the material, process and design type but no size, so every millimeter is a typical medium CR femoral component

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `conformis-itotal-cr-additive-cocr-femoral-component.step`, `conformis-itotal-cr-additive-cocr-femoral-component.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K133560, iTotal Cruciate Retaining Knee Replacement System (modified: additive manufacturing)](https://www.accessdata.fda.gov/cdrh_docs/pdf13/K133560.pdf) (US FDA (510(k) summary), 2014-03-28) | US-gov public record | femoral components additively manufactured from CoCr powder; patient-specific, cemented, cruciate-retaining, faceted cuts |
| S2 | [openFDA 510(k) record K133560](https://api.fda.gov/device/510k.json?search=k_number:K133560) (US FDA (openFDA), 2014-03-28) | US-gov public record | decision date and product code |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Sagittal J profile (outer spline, inner five-cut polyline) extruded across the width; intersected with a coronal outline (flange narrowing to its top, rounded outer distal edges) and a plan outline with rounded corners; intercondylar notch, trochlear groove and two pegs cut or added in plain CadQuery (the same method as the Triathlon Gold and Naton femoral builds).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `ML` | 66 mm | est.: a typical medium femoral component width (patient-specific; S1 states no size) | +-6 |
| `AP` | 60 mm | est.: anteroposterior size from the posterior condyles to the anterior flange (about 0.9 of ML) | +-5 |
| `t_distal` | 9 mm | est.: distal condyle thickness, the usual 9 mm distal resection | +-1 |
| `t_post` | 8.5 mm | est.: posterior condyle thickness | +-1 |
| `t_ant` | 5.5 mm | est.: anterior flange thickness | +-1 |
| `flange_h` | 44 mm | est.: height of the anterior flange above the distal cut | +-5 |
| `post_h` | 35 mm | est.: height of the posterior condyles above the distal cut | +-4 |
| `chamfer` | 9.5 mm | est.: size of the 45 deg anterior and posterior chamfer cuts | +-2 |
| `notch_w` | 18 mm | est.: intercondylar notch width (cruciate-retaining shape) | +-3 |
| `notch_front` | 6 mm | est.: the notch runs forward to about the front of the distal cut (center of its rounded end) | +-4 |
| `groove_depth` | 2 mm | est.: trochlear groove depth on the anterior flange | +-1 |
| `groove_r` | 14 mm | est.: trochlear groove radius | +-4 |
| `edge_r` | 8 mm | est.: coronal rounding of the outer condyle edges | +-3 |
| `peg_d` | 6 mm | est.: fixation peg diameter | +-1 |
| `peg_len` | 10 mm | est.: fixation peg length above the distal cut | +-3 |
| `peg_x` | 20 mm | est.: pegs centered on each condyle | +-3 |

## What the evidence pins down

- patient-specific, cemented, cruciate-retaining femoral component made by additive manufacturing from CoCr powder (S1)
- cleared 2014-03-28 as a modification of the iTotal CR (S2)

## Still guessed

- every millimeter dimension (each implant is made to one patient's CT)
- the patient-specific faceted bone cuts (drawn as five cuts)
- the articular curvature
- peg layout
- **Plausible, not from evidence:** 66 x 60 mm envelope of a medium femoral component
- **Plausible, not from evidence:** J-shaped sagittal profile over the bone cuts
- **Plausible, not from evidence:** cruciate-retaining intercondylar notch
- **Plausible, not from evidence:** trochlear groove
- **Plausible, not from evidence:** two fixation pegs
- **Plausible, not from evidence:** cemented bone face drawn plain

## Model and FT-1

- Bounding box 66.0 × 60.6 × 53.2 mm, volume 44.3 cm³ (None g in CoCr alloy by handbook density; 118.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.282x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.207 (up axis z, height 53.25 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.282 (up axis z, height 53.25 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.253 (up axis z, height 53.25 mm)
- Fine features: none flagged
- Full-size section that fits: the lowest 10.9 mm (both distal condyles), cut flat, fits T3 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.28x, on D40 (39.8 mm, 15 mm tall). Print the full-size lower-slab-11mm piece in `print/` on T3: the lowest 10.9 mm of the femoral component as modeled, cut flat and trimmed to the T3 plate, showing both distal condyles' outer surface and the bone face behind them.

## Regulatory route

- Regulator: FDA 510(k) K133560 (2014-03-28)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/lower-slab-11mm.stl` ([preview](print/lower-slab-11mm.png)) | 66 x 46.8 x 10.8 | T3 | both distal condyles of the femoral component |
