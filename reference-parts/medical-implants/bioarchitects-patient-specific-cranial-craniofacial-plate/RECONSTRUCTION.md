# BioArchitects-type cranial plate, 80 x 60 x 2 mm, skull curvature (representative): reconstruction

Closes a hole in the skull after a craniectomy or injury: it is fitted to the patient's CT, and screws hold it to the surrounding skull.

Catalog row `bioarchitects-patient-specific-cranial-craniofacial-plate` in [`../catalog.md`](../catalog.md). Process EBM (electron beam melting), material Ti-6Al-4V ELI. **Fidelity D**: the plate is patient specific and no dimension is published; a typical envelope is drawn

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `bioarchitects-patient-specific-cranial-craniofacial-plate.step`, `bioarchitects-patient-specific-cranial-craniofacial-plate.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K151692](https://www.accessdata.fda.gov/cdrh_docs/pdf15/K151692.pdf) (FDA, 2015-11-20) | US-gov public record | EBM Ti-6Al-4V ELI per ASTM F3001 |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Elliptical outline wrapped on a skull-radius sphere shell (medlib.curved_plate) with perimeter holes.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `a` | 40 mm | est.: half length of a typical cranial defect plate; patient specific | +-20 |
| `b` | 30 mm | est.: half width | +-15 |
| `thick` | 2 mm | est.: typical cranioplasty plate thickness; not published | +-1 |
| `R` | 85 mm | est.: outer skull radius of curvature, adult head about 85 mm | +-15 |
| `hole_d` | 2 mm | est.: fixation screw hole | +-0.3 |

## What the evidence pins down

- EBM Ti-6Al-4V ELI (S1)

## Still guessed

- outline
- thickness
- curvature
- hole positions
- **Plausible, not from evidence:** elliptical outline
- **Plausible, not from evidence:** uniform thickness
- **Plausible, not from evidence:** ten perimeter screw holes

## Model and FT-1

- Bounding box 80.0 × 60.0 × 12.3 mm, volume 7.8 cm³ (34.7 g in Ti-6Al-4V ELI by handbook density; 20.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.784x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.784 (up axis z, height 12.27 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.448 (up axis z, height 12.27 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.26 (up axis z, height 12.27 mm)
- Fine features: none flagged
- Full-size section that fits: a 47 x 60 mm strip across the middle fits T3 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.78x, on T3 (112 x 51 mm, 11 mm tall). Or print the middle-strip-47mm piece (a 47 mm wide strip across the middle of the plate) at full size on T3.

## Regulatory route

- Regulator: FDA 510(k) K151692 (2015-11-20)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/middle-strip-47mm.stl` ([preview](print/middle-strip-47mm.png)) | 47 x 60 x 9.2 | T3 | a 47 mm strip across the middle of the curved cranial plate at full size (9 mm of dome rise) |
