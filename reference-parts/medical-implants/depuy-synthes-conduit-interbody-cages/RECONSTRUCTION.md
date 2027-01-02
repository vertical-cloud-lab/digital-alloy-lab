# DePuy Synthes CONDUIT lateral cage LUI41645, 22 x 45 mm, 16 mm, 22 deg (AM Ti-6Al-4V ELI): reconstruction

Lateral lumbar cage placed from the patient's side across the disc space; the 22 deg lordosis restores the curve of the lower spine.

Catalog row `depuy-synthes-conduit-interbody-cages` in [`../catalog.md`](../catalog.md). Process selective laser melting, material Ti-6Al-4V ELI. **Fidelity B**: length, width, height and lordosis are one GUDID record's stated size (S5); the windows, teeth and porous regions are typical for the class.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `depuy-synthes-conduit-interbody-cages.step`, `depuy-synthes-conduit-interbody-cages.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [CONDUIT Cages with FIBERGRAFT BG Putty 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf22/K222276.pdf) (US FDA, 2022-10-15) | US-gov public record | 510(k) summary: SLM Ti-6Al-4V ELI |
| S2 | [CONDUIT Lateral Lumbar Intervertebral Fusion Cage 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf22/K223688.pdf) (US FDA, 2023-03-08) | US-gov public record | 510(k) summary |
| S3 | [GUDID device descriptions, CONDUIT (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=brand_name:%22CONDUIT%22&limit=100) (US FDA / NLM, 2026-12) | US-gov public record | the CONDUIT size list (brand search) |
| S4 | [openFDA 510(k) database record for K222276 (decision date, applicant, product code)](https://api.fda.gov/device/510k.json?search=k_number:%22K222276%22) (US FDA, 2026-12) | US-gov public record | decision date and applicant |
| S5 | [GUDID record LUI41645: CONDUIT Lateral System Lateral Lumbar Interbody Cage 16mm, 22°, 22 x 45mm](https://api.fda.gov/device/udi.json?search=version_or_model_number:%22LUI41645%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | length, width, height and lordosis of the modeled size |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Rounded rectangle, 22 deg lordotic wedge across the width, large window, teeth.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 45 mm | S5 GUDID LUI41645 (stated 45 mm length) | exact |
| `W` | 22 mm | S5 GUDID LUI41645 (stated 22 mm AP width) | exact |
| `H` | 16 mm | S5 GUDID LUI41645 (stated 16 mm); taken as the tall (anterior) edge, est. | exact |
| `lordosis` | 22 deg | S5 GUDID LUI41645 (stated 22 deg) | exact |
| `corner_r` | 5 mm | est. | +-2 |
| `win_l` | 17 mm | est. | +-4 |
| `win_w` | 11 mm | est. | +-2 |
| `tooth_pitch` | 1.6 mm | est.: endplate teeth | +-0.4 |
| `tooth_depth` | 0.6 mm | est. | +-0.2 |

## What the evidence pins down

- 22 x 45 mm, 16 mm, 22 deg (S5, GUDID LUI41645)

## Still guessed

- which edge is 16 mm
- window
- porous layout
- **Plausible, not from evidence:** corner radius
- **Plausible, not from evidence:** single large window
- **Plausible, not from evidence:** teeth
- **Plausible, not from evidence:** porous body drawn solid; pore data not published

## Model and FT-1

- Bounding box 45.0 × 22.0 × 16.0 mm, volume 7.4 cm³ (33.0 g in Ti-6Al-4V ELI by handbook density; 19.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.762x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.688 (up axis z, height 16.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.762 (up axis z, height 16.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.443 (up axis z, height 16.0 mm)
- Fine features: smallest channel/hole 0.4 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.305 mm at 0.762 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: The lower 10.8 mm of the cage (45 x 22 mm: toothed endplate and window) fits T3 at full size.

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.76x, on D40 (39.8 mm, 15 mm tall). Print the lower-11mm piece (print/lower-11mm.stl) at full size: the lower part of the cage with one toothed endplate and the window.

## Regulatory route

- Regulator: FDA 510(k) K222276 (2022-10); K223688 (2023-03)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/lower-11mm.stl` ([preview](print/lower-11mm.png)) | 45 x 22 x 10.8 | T3 | the lower 10.9 mm of the cage at full size: the porous endplate, teeth and graft window |
