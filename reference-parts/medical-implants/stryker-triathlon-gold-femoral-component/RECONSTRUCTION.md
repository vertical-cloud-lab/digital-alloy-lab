# Stryker Triathlon Gold CR femoral component, size 4 (about 68 x 61 mm, est.; EBM Ti-6Al-4V, TiN coated): reconstruction

The femoral component of a total knee: it caps the resected distal femur, its TiN-coated condyles roll and slide on the polyethylene insert on the tibial tray, its anterior flange carries the patella in the trochlear groove, and its porous bone-facing side lets bone grow in when it is used without cement.

Catalog row `stryker-triathlon-gold-femoral-component` in [`../catalog.md`](../catalog.md). Process electron beam melting (EBM), then PVD titanium nitride coating (S1), material Ti-6Al-4V (fully TiN coated). **Fidelity D**: S1 and GUDID (S2) give the size number and side but no millimeters; the width is estimated from the same-size Triathlon tibia (S3) and the rest from typical CR femoral components

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `stryker-triathlon-gold-femoral-component.step`, `stryker-triathlon-gold-femoral-component.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Triathlon Total Knee System - Triathlon Gold Femoral Components 510(k) summary (K252044)](https://www.accessdata.fda.gov/cdrh_docs/pdf25/K252044.pdf) (US FDA, 2025-10-24) | US-gov public record | EBM Ti-6Al-4V, fully TiN coated, porous bone-facing surfaces, CR design, eight proportional sizes (no millimeters) |
| S2 | [FDA GUDID device record 5518-F-401, TRIATHLON GOLD cruciate retaining femoral, size 4, left (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=version_or_model_number:%225518-F-401%22) (US FDA / NLM, 2026-12) | US-gov public record | the modeled record: 5518-F-401, size 4, left |
| S3 | [Triathlon Knee System surgical protocol compendium (all-poly tibia size table)](https://stryker.com/content/dam/stryker/joint-replacement/training-and-education/orthopaedic-fellows-summit/resources/1--knees/3.pdf) (Stryker, ) | cited only | same-size tibia M/L (size 4: 70 mm) and size matching between Triathlon femurs and tibiae, used for the width estimate |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Sagittal J profile (outer spline, inner five-cut polyline) extruded across the width; intersected with a coronal outline (flange narrowing to its top, rounded outer distal edges) and a plan outline with rounded corners; intercondylar notch, trochlear groove and two pegs cut or added in plain CadQuery (the same method as the Naton femoral build).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `size` | 4 mm | S2 (stated): GUDID 5518-F-401 is size 4 of the eight sizes in S1 | exact |
| `ML` | 68 mm | est.: about the 70 mm M/L of the size 4 Triathlon tibia (S3), which it is size matched to, less 2 mm | +-4 |
| `AP` | 61 mm | est.: anteroposterior size from the posterior condyles to the anterior flange (about 0.9 of ML) | +-4 |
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

- CR femoral component, EBM Ti-6Al-4V, fully TiN coated, porous bone-facing surfaces, eight proportional sizes (S1)
- size 4 left is catalog number 5518-F-401 (S2)

## Still guessed

- every millimeter dimension and the Triathlon articular curvature
- peg layout
- Tritanium porous layer (thickness, pore size, porosity)
- **Plausible, not from evidence:** 68 x 61 mm envelope for size 4
- **Plausible, not from evidence:** J-shaped sagittal profile over five bone cuts
- **Plausible, not from evidence:** cruciate-retaining intercondylar notch
- **Plausible, not from evidence:** trochlear groove
- **Plausible, not from evidence:** two fixation pegs
- **Plausible, not from evidence:** porous bone-facing layer drawn solid
- **Plausible, not from evidence:** left and right not distinguished

## Model and FT-1

- Bounding box 68.0 × 61.6 × 53.2 mm, volume 46.3 cm³ (None g in Ti-6Al-4V (fully TiN coated) by handbook density; 123.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.282x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.207 (up axis z, height 53.25 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.282 (up axis z, height 53.25 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.247 (up axis z, height 53.25 mm)
- Fine features: none flagged
- Full-size section that fits: the lowest 10.9 mm (both distal condyles), cut flat, fits T3 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.28x, on D40 (39.8 mm, 15 mm tall). Print the full-size lower-slab-11mm piece in `print/` on T3: the lowest 10.9 mm of the femoral component as modeled, cut flat and trimmed to the T3 plate, showing both distal condyles' outer surface and the bone face behind them.

## Regulatory route

- Regulator: FDA 510(k) K252044 (2025-10)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/lower-slab-11mm.stl` ([preview](print/lower-slab-11mm.png)) | 68 x 46.8 x 10.8 | T3 | the lowest 10.9 mm of the femoral component as modeled, at full size, cut flat and trimmed to the T3 plate: both distal condyles' outer surface and the bone face behind them |
