# Meticuly FaciMesh-type titanium mesh, 50 x 40 x 0.6 mm, curved (representative): reconstruction

Covers a defect in the face or skull: it is fitted to the patient's CT, screwed to the surrounding bone, and the perforations let tissue grow through and fluid drain.

Catalog row `meticuly-patient-specific-titanium-mesh-implants` in [`../catalog.md`](../catalog.md). Process LPBF, material Ti-6Al-4V ELI. **Fidelity B**: thickness, length and screw sizes are stated in the dimension table (S2); the outline, curvature and hole grid are patient specific and chosen here

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `meticuly-patient-specific-titanium-mesh-implants.step`, `meticuly-patient-specific-titanium-mesh-implants.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K210099](https://www.accessdata.fda.gov/cdrh_docs/pdf21/K210099.pdf) (FDA, 2021-12-21) | US-gov public record | LPBF titanium mesh, screw sizes |
| S2 | [510(k) summary K232889](https://www.accessdata.fda.gov/cdrh_docs/pdf23/K232889.pdf) (FDA, 2024-04-30) | US-gov public record | dimension table: thickness 0.4-0.9 mm, length up to 120 mm, screws 1.5-2.3 mm |
| S3 | [510(k) summary K252958](https://www.accessdata.fda.gov/cdrh_docs/pdf25/K252958.pdf) (FDA, 2026-01-14) | US-gov public record | cranial mesh, LPBF |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Rounded-rectangle outline wrapped on a sphere shell (medlib.curved_plate) with a perforation grid.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `length` | 50 mm | S2 stated max 120 mm; representative value est. | range |
| `width` | 40 mm | est.: representative, inside the 112 x 51 mm build-plate-limited range | +-10 |
| `thick` | 0.6 mm | S2 stated range 0.4-0.9 mm | range |
| `corner` | 8 mm | est.: rounded corner radius | +-3 |
| `R` | 90 mm | est.: sphere radius for the curved face; facial/cranial curvature is patient specific | +-40 |
| `mesh_pitch` | 5 mm | est.: perforation grid pitch | +-1.5 |
| `mesh_hole` | 2 mm | S2 stated screw hole range 1.5-2.3 mm (used for the perforation diameter, est.) | +-0.3 |

## What the evidence pins down

- thickness 0.4-0.9 mm, length up to 120 mm, screws 1.5-2.3 mm (S2)

## Still guessed

- real outline and curvature (patient specific)
- mesh pattern and screw-hole positions
- **Plausible, not from evidence:** rounded rectangle outline
- **Plausible, not from evidence:** single-curvature sphere
- **Plausible, not from evidence:** uniform perforation grid in place of the real strut pattern

## Model and FT-1

- Bounding box 50.0 × 40.0 × 5.4 mm, volume 1.1 cm³ (4.7 g in Ti-6Al-4V ELI by handbook density; 2.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.18 (up axis z, height 5.36 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.621 (up axis z, height 5.36 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.375 (up axis y, height 40.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole mesh fits FT-1

## Printing it on FT-1

Fits FT-1 at full size, convex side up; supports under the curved edge help (0.6 mm sheet).

## Regulatory route

- Regulator: FDA 510(k) K232889 (2024-04-30); K210099; K252958

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/whole-part.stl` ([preview](print/whole-part.png)) | 50 x 40 x 5.4 | T3 | the whole curved mesh at full size: its thin bars and open cells |
