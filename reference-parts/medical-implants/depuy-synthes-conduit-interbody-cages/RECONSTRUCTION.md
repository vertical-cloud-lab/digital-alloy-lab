# DePuy Synthes CONDUIT lateral cage, 22 x 45 mm, 16 mm, 22 deg (AM Ti-6Al-4V ELI): reconstruction

Lateral lumbar cage placed from the patient's side across the disc space; the 22 deg lordosis restores the curve of the lower spine.

Catalog row `depuy-synthes-conduit-interbody-cages` in [`../catalog.md`](../catalog.md). Process selective laser melting, material Ti-6Al-4V ELI. **Fidelity C**: only GUDID gives 22 x 45 mm, 16 mm and 22 deg; the windows, teeth and porous regions are typical for the class.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `depuy-synthes-conduit-interbody-cages.step`, `depuy-synthes-conduit-interbody-cages.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [CONDUIT Cages with FIBERGRAFT BG Putty 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf22/K222276.pdf) (US FDA, 2022-10-15) | US-gov public record | 510(k) summary: SLM Ti-6Al-4V ELI |
| S2 | [CONDUIT Lateral Lumbar Intervertebral Fusion Cage 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf22/K223688.pdf) (US FDA, 2023-03-08) | US-gov public record | 510(k) summary |
| S3 | [GUDID device descriptions, CONDUIT (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=brand_name:%22CONDUIT%22&limit=100) (US FDA / NLM, 2026-12) | US-gov public record | GUDID: 22 x 45 mm, 16 mm, 22 deg |
| S4 | [openFDA 510(k) database record for K222276 (decision date, applicant, product code)](https://api.fda.gov/device/510k.json?search=k_number:%22K222276%22) (US FDA, 2026-12) | US-gov public record | decision date and applicant |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Rounded rectangle, 22 deg lordotic wedge across the width, large window, teeth.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 45 mm | S3 GUDID (stated) | exact |
| `W` | 22 mm | S3 GUDID (stated) | exact |
| `H` | 16 mm | S3 GUDID (stated); taken as the tall edge (est.) | exact |
| `lordosis` | 22 deg | S3 GUDID (stated) | exact |
| `corner_r` | 5 mm | est. | +-2 |
| `win_l` | 17 mm | est. | +-4 |
| `win_w` | 11 mm | est. | +-2 |
| `tooth_pitch` | 1.6 mm | est.: endplate teeth | +-0.4 |
| `tooth_depth` | 0.6 mm | est. | +-0.2 |

## What the evidence pins down

- 22 x 45 mm, 16 mm, 22 deg (S3)

## Still guessed

- which edge is 16 mm
- window
- porous layout
- **Plausible, not from evidence:** corner radius
- **Plausible, not from evidence:** single large window
- **Plausible, not from evidence:** teeth
- **Plausible, not from evidence:** porous body drawn solid; pore data not published

## Model and FT-1

- Bounding box 45.0 × 22.0 × 15.6 mm, volume 7.5 cm³ (33.2 g in Ti-6Al-4V ELI by handbook density; 20.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.762x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.704 (up axis z, height 15.63 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.762 (up axis z, height 15.63 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.443 (up axis z, height 15.63 mm)
- Fine features: smallest channel/hole 0.4 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.305 mm at 0.762 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: Half-length section (22 x 22 mm) at full size on T3.

## Printing it on FT-1

45 mm long and 16 mm tall: does not fit FT-1 whole; print a section.

## Regulatory route

- Regulator: FDA 510(k) K222276 (2022-10); K223688 (2023-03)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/lower-11mm.stl` ([preview](print/lower-11mm.png)) | 45 x 22 x 10.8 | T3 | the lower 10.9 mm of the cage at full size: the porous endplate, teeth and graft window |
