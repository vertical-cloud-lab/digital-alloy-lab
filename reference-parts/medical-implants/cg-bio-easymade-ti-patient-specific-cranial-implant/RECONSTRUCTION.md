# EASYMADE TI-type cranial mesh, 80 x 60 x 0.8 mm, four screw flanges (representative): reconstruction

Covers a hole in the skull or a non-load-bearing part of the face: it is designed on the patient's CT and screwed to the surrounding bone through its flanges.

Catalog row `cg-bio-easymade-ti-patient-specific-cranial-implant` in [`../catalog.md`](../catalog.md). Process LPBF (laser powder bed fusion), material Ti-6Al-4V ELI (grade 23). **Fidelity D**: the implant is patient specific and the summary gives no dimension (S1); a typical mesh-type cranial implant is drawn

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `cg-bio-easymade-ti-patient-specific-cranial-implant.step`, `cg-bio-easymade-ti-patient-specific-cranial-implant.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [EASYMADE TI 510(k) summary (K252251)](https://www.accessdata.fda.gov/cdrh_docs/pdf25/K252251.pdf) (US FDA, 2026-04-09) | US-gov public record | LPBF Ti-6Al-4V ELI, mesh or solid type, predefined screw holes, flange bending test |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Elliptical outline wrapped on a sphere shell (medlib.curved_plate) with a perforation grid, plus four stadium flanges on the same shell, each with a screw hole.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `length` | 80 mm | est.: typical cranial mesh implant; S1 gives no size | +-30 |
| `width` | 60 mm | est.: typical | +-20 |
| `thick` | 0.8 mm | est.: typical printed Ti mesh; the primary predicate (Meticuly, K210099) is 0.4-0.9 mm | +-0.3 |
| `R` | 85 mm | est.: outer skull radius of curvature | +-15 |
| `mesh_pitch` | 4 mm | est.: perforation grid pitch; mesh pattern not published | +-1.5 |
| `mesh_hole` | 2 mm | est.: perforation diameter | +-0.5 |
| `flange_len` | 8 mm | est.: screw flange reach beyond the mesh edge | +-3 |
| `flange_w` | 6 mm | est.: screw flange width | +-2 |
| `screw_hole` | 1.8 mm | est.: hole for a cranial screw (tested with JEIL LeForte Neuro screws, S1) | +-0.3 |

## What the evidence pins down

- LPBF Ti-6Al-4V ELI (grade 23), ASTM F136 and F3001; mesh or solid; predefined screw holes (S1)

## Still guessed

- outline and size
- thickness
- curvature
- mesh pattern
- flange shape and count
- **Plausible, not from evidence:** mesh type is one of the two stated configurations (S1)
- **Plausible, not from evidence:** elliptical outline on a skull-radius sphere
- **Plausible, not from evidence:** screw flanges (flange bending is among the tests, S1)

## Model and FT-1

- Bounding box 80.0 × 61.2 × 14.5 mm, volume 2.9 cm³ (None g in Ti-6Al-4V ELI (grade 23) by handbook density; 7.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.757x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.757 (up axis z, height 14.53 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.388 (up axis z, height 14.53 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.245 (up axis y, height 61.23 mm)
- Fine features: none flagged
- Full-size section that fits: the edge-flanges-11mm piece (79 x 26 x 10.8 mm, two flanges) fits T3 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.75x, on T3 (112 x 51 mm, 11 mm tall). Print the full-size edge-flanges-11mm piece in `print/` on T3: one long edge of the curved mesh, 79 x 26 mm and 10.8 mm tall, with two screw flanges and the perforated 0.8 mm sheet; support the flanges.

## Regulatory route

- Regulator: FDA 510(k) K252251 (2026-04)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/edge-flanges-11mm.stl` ([preview](print/edge-flanges-11mm.png)) | 78.9 x 25.6 x 10.8 | T3 | one long edge of the curved mesh at full size: two screw flanges and the perforated 0.8 mm sheet |
