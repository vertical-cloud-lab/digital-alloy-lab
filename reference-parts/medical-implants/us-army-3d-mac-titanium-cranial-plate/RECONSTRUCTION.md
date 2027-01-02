# 3D MAC TCP-type cranial plate, 100 x 80 x 2 mm, skull curvature (representative): reconstruction

Closes a hole in the skull after a craniectomy or injury: it is designed on the patient's CT, checked on a printed skull model, and screwed to the surrounding skull.

Catalog row `us-army-3d-mac-titanium-cranial-plate` in [`../catalog.md`](../catalog.md). Process EBM (electron beam melting), material Ti-6Al-4V (ASTM F2924). **Fidelity D**: the implant is individually sized and no dimension is published (S1); a typical cranioplasty envelope is drawn

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `us-army-3d-mac-titanium-cranial-plate.step`, `us-army-3d-mac-titanium-cranial-plate.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [3D MAC Titanium Cranial Plate (TCP) System 510(k) summary (K253116)](https://www.accessdata.fda.gov/cdrh_docs/pdf25/K253116.pdf) (US FDA, 2026-06-18) | US-gov public record | EBM Ti6Al4V (ASTM F2924), individually sized, non-alterable, screw fixation |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Elliptical outline wrapped on a skull-radius sphere shell (medlib.curved_plate) with perimeter screw holes.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `a` | 50 mm | est.: half length of a typical cranioplasty plate; S1 gives no size (individually sized) | +-25 |
| `b` | 40 mm | est.: half width | +-20 |
| `thick` | 2 mm | est.: typical solid cranioplasty plate thickness; not published | +-1 |
| `R` | 85 mm | est.: outer skull radius of curvature, adult head about 85 mm | +-15 |
| `hole_d` | 1.8 mm | est.: hole for a commercially available cranial screw (S1 names no system) | +-0.3 |
| `n_holes` | 12 count | est.: perimeter fixation holes | +-4 |
| `edge` | 5 mm | est.: hole inset from the plate edge | +-2 |

## What the evidence pins down

- EBM Ti6Al4V per ASTM F2924, non-load bearing, non-alterable, screw fixation (S1)

## Still guessed

- outline and size
- thickness
- curvature
- hole count and positions
- **Plausible, not from evidence:** elliptical outline
- **Plausible, not from evidence:** uniform thickness on a skull-radius sphere
- **Plausible, not from evidence:** perimeter screw holes

## Model and FT-1

- Bounding box 100.0 × 80.0 × 18.8 mm, volume 13.6 cm³ (None g in Ti-6Al-4V (ASTM F2924) by handbook density; 36.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.587x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.587 (up axis z, height 18.75 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.358 (up axis z, height 18.75 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.208 (up axis z, height 18.75 mm)
- Fine features: none flagged
- Full-size section that fits: the end-rim-11mm piece (one end of the plate, 30 x 47 x 10.8 mm) fits T3 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.58x, on T3 (112 x 51 mm, 11 mm tall). Print the full-size end-rim-11mm piece in `print/` on T3: one end of the curved plate, 30 x 47 mm and 10.8 mm tall, with three screw holes and the 2 mm wall.

## Regulatory route

- Regulator: FDA 510(k) K253116 (2026-06)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/end-rim-11mm.stl` ([preview](print/end-rim-11mm.png)) | 29.9 x 46.8 x 10.8 | T3 | one end of the curved cranial plate at full size: the rim with three screw holes and 2 mm wall |
