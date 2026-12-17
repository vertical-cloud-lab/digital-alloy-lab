# Materialise TruMatch CMF-type mesh plate, 40 x 30 x 0.8 mm, curved (representative): reconstruction

Rebuilds the floor or wall of the orbit or a section of the midface from the patient's CT; screws hold it to the surrounding bone.

Catalog row `materialise-trumatch-cmf-titanium-3d-printed-implant` in [`../catalog.md`](../catalog.md). Process selective laser melting (S2), material CP Ti. **Fidelity C**: only thickness and length ranges are stated (S1); the outline, curvature and mesh pattern are typical-case estimates

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `materialise-trumatch-cmf-titanium-3d-printed-implant.step`, `materialise-trumatch-cmf-titanium-3d-printed-implant.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K173039 TruMatch CMF Titanium 3D Printed Implant](https://www.accessdata.fda.gov/cdrh_docs/pdf17/K173039.pdf) (FDA, 2018-07-10) | US-gov public record | thickness and length ranges, AM statement |
| S2 | [510(k) summary K232889 (comparison table, TruMatch row)](https://www.accessdata.fda.gov/cdrh_docs/pdf23/K232889.pdf) (FDA, 2024-04-30) | US-gov public record | TruMatch listed as SLM, thickness 0.4-10 mm |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Rounded-rectangle outline wrapped on a sphere shell (medlib.curved_plate) with a perforation grid.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `length` | 40 mm | est.: typical orbital/midface plate; S1 states only the maximum 294 mm | +-15 |
| `width` | 30 mm | est.: typical | +-10 |
| `thick` | 0.8 mm | S1 stated orbital range 0.4-1.5 mm; value chosen inside it | range |
| `corner` | 7 mm | est.: rounded corner radius | +-3 |
| `R` | 60 mm | est.: orbital / midface curvature radius; patient specific | +-25 |
| `mesh_pitch` | 4 mm | est.: repeating elementary pattern; dimensions unpublished (S1) | +-1.5 |
| `mesh_hole` | 2 mm | est.: perforation and screw-hole diameter | +-0.4 |

## What the evidence pins down

- orbital thickness 0.4-1.5 mm, midface up to 10 mm, length up to 294 mm (S1)

## Still guessed

- outline
- curvature
- mesh pattern
- **Plausible, not from evidence:** rounded rectangle outline
- **Plausible, not from evidence:** single sphere curvature
- **Plausible, not from evidence:** uniform perforation grid in place of the unpublished repeating pattern

## Model and FT-1

- Bounding box 40.0 × 30.0 × 5.1 mm, volume 0.9 cm³ (3.9 g in CP Ti by handbook density; 2.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.57 (up axis z, height 5.14 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.804 (up axis z, height 5.14 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.5 (up axis y, height 30.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole plate fits FT-1

## Printing it on FT-1

Fits FT-1 at full size; 0.8 mm sheet needs supports under the curved edges.

## Regulatory route

- Regulator: FDA 510(k) K173039 (2018-07-10); K170272 (2017-08-08)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/whole-part.stl` ([preview](print/whole-part.png)) | 40 x 30 x 5.1 | T3 | the whole plate at full size |
