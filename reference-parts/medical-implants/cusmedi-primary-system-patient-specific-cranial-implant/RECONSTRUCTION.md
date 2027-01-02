# Cusmedi PRIMARY CP-type cranial mesh, 90 x 70 x 1.6 mm, four fixing flanges (representative): reconstruction

Replaces a missing piece of skull, or of the cheekbone or orbit in the -Z and -O models: it is designed on the patient's CT and screwed to the surrounding bone through its flanges.

Catalog row `cusmedi-primary-system-patient-specific-cranial-implant` in [`../catalog.md`](../catalog.md). Process LPBF (laser powder bed fusion, SLM), material Ti-6Al-4V ELI (grade 23). **Fidelity C**: the summary states size ranges A-D per model (S1), but their labels are only in pictures and the outline, curvature, mesh and flanges are patient specific; a case inside the ranges is drawn

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `cusmedi-primary-system-patient-specific-cranial-implant.step`, `cusmedi-primary-system-patient-specific-cranial-implant.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [PRIMARY SYSTEM (PRIMARY, PRIMARY-Z, PRIMARY-O) 510(k) summary (K254222)](https://www.accessdata.fda.gov/cdrh_docs/pdf25/K254222.pdf) (US FDA, 2026-11-06) | US-gov public record | LPBF Ti6Al4V ELI; PRIMARY CP mesh sizes A 20-135, B 20-135, C 1.6-55, D 1.6-3.0 mm; customized flanges and fixing holes |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Elliptical outline wrapped on a sphere shell (medlib.curved_plate) with a staggered perforation grid, plus four stadium flanges on the same shell, each with a fixing hole.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `A_length` | 90 mm | S1 (stated): PRIMARY CP mesh A 20-135 mm, read as length; value inside the range | range |
| `B_width` | 70 mm | S1 (stated): B 20-135 mm, read as width; value inside the range | range |
| `D_thick` | 1.6 mm | S1 (stated): D 1.6-3.0 mm for mesh, read as thickness; the minimum is drawn | range |
| `R` | 85 mm | est.: skull radius of curvature; gives a height (C) of about 15 mm, inside the stated 1.6-55 mm (S1) | +-15 |
| `mesh_pitch` | 5 mm | est.: perforation grid pitch; mesh pattern not published | +-1.5 |
| `mesh_hole` | 2.5 mm | est.: perforation diameter | +-0.7 |
| `flange_len` | 8 mm | est.: flange reach beyond the mesh edge (customized flanges are stated, S1) | +-3 |
| `flange_w` | 6 mm | est.: flange width | +-2 |
| `screw_hole` | 1.8 mm | est.: fixing hole for a commercially available titanium screw | +-0.3 |

## What the evidence pins down

- PRIMARY CP mesh A 20-135 mm, B 20-135 mm, C 1.6-55 mm, D 1.6-3.0 mm (S1)

## Still guessed

- meaning of A-D (read as length, width, height, thickness)
- outline
- curvature
- mesh pattern
- flange count and shape
- **Plausible, not from evidence:** mesh structure (PRIMARY CP model, S1)
- **Plausible, not from evidence:** elliptical outline on a skull-radius sphere
- **Plausible, not from evidence:** customized flanges with fixing holes (S1)

## Model and FT-1

- Bounding box 90.0 × 81.2 × 17.2 mm, volume 7.4 cm³ (None g in Ti-6Al-4V ELI (grade 23) by handbook density; 19.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.579x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.579 (up axis z, height 17.21 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.368 (up axis z, height 17.21 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.214 (up axis z, height 17.21 mm)
- Fine features: none flagged
- Full-size section that fits: the edge-flanges-11mm piece (89 x 36 x 10.8 mm, two flanges) fits T3 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.57x, on T3 (112 x 51 mm, 11 mm tall). Print the full-size edge-flanges-11mm piece in `print/` on T3: one long edge of the curved mesh, 89 x 36 mm and 10.8 mm tall, with two fixing flanges and the perforated 1.6 mm sheet; support the flanges.

## Regulatory route

- Regulator: FDA 510(k) K254222 (2026-11)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/edge-flanges-11mm.stl` ([preview](print/edge-flanges-11mm.png)) | 89 x 35.6 x 10.8 | T3 | one long edge of the curved cranial mesh at full size: two fixing flanges and the perforated 1.6 mm sheet |
