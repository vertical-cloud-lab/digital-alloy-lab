# Spinal Elements Ventana A ALIF cage, typical size (AM Ti-6Al-4V ELI): reconstruction

Placed from the front (ALIF) into the disc space, with three screws into the adjacent vertebrae.

Catalog row `spinal-elements-ventana-a` in [`../catalog.md`](../catalog.md). Process powder bed fusion (AM; process not named), material Ti-6Al-4V ELI. **Fidelity D**: no size stated; a typical ALIF envelope

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `spinal-elements-ventana-a.step`, `spinal-elements-ventana-a.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Ventana A ALIF 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf25/K253559.pdf) (US FDA, 2026-02-25) | US-gov public record | 510(k) summary |
| S2 | [openFDA 510(k) database record for K253559 (decision date, applicant, product code)](https://api.fda.gov/device/510k.json?search=k_number:%22K253559%22) (US FDA, 2026-12) | US-gov public record | decision date and applicant |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

D-shape outline extruded with a wedge across the depth; window and teeth cut from it.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 34 mm | est.: typical ALIF width; none stated (S1) | +-6 |
| `W` | 26 mm | est. | +-4 |
| `H` | 14 mm | est. | +-4 |
| `lordosis` | 12 deg | S1 states 20 deg or less for the screwed version; 12 deg chosen, est. | +-8 |
| `window_l` | 18.7 mm | est.: central graft window, about 55 % of the length | +-3 |
| `window_w` | 13 mm | est.: about 50 % of the width | +-1 |
| `tooth_pitch` | 1.5 mm | est.: endplate teeth | +-0.4 |
| `tooth_depth` | 0.6 mm | est. | +-0.2 |

## What the evidence pins down

- lordosis 20 deg or less, three screws (S1)

## Still guessed

- all dimensions
- screw holes omitted
- **Plausible, not from evidence:** d-shape outline
- **Plausible, not from evidence:** window
- **Plausible, not from evidence:** teeth

## Model and FT-1

- Bounding box 34.0 × 26.0 × 13.8 mm, volume 5.0 cm³ (22.0 g in Ti-6Al-4V ELI by handbook density; 13.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.965x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.797 (up axis z, height 13.8 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.965 (up axis z, height 13.8 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.577 (up axis y, height 26.0 mm)
- Fine features: none flagged

## Printing it on FT-1

Envelope only; fits FT-1 at reduced scale.

## Regulatory route

- Regulator: FDA 510(k) K253559 (2026-02)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/lower-half-11mm.stl` ([preview](print/lower-half-11mm.png)) | 34 x 26 x 10.8 | T3 | the lower 10.9 mm of the cage at full size: the endplate, teeth and graft window |
