# Renovis Tesera X lateral cage, 50 x 18 mm, 20 mm, 7 deg (AM Ti-6Al-4V): reconstruction

Placed from the side of the patient (lateral lumbar interbody fusion) into the disc space, it spans the vertebral ring, restores height and holds bone graft; supplemental fixation is usually added.

Catalog row `renovis-kyocera-tesera-cages` in [`../catalog.md`](../catalog.md). Process powder bed fusion (AM, then machined; S1, S2), material Ti-6Al-4V. **Fidelity C**: footprint, height and lordosis are the GUDID string (S4), number order inferred; windows and teeth are plausible

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `renovis-kyocera-tesera-cages.step`, `renovis-kyocera-tesera-cages.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Renovis Tesera SC Stand-alone ACF 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf15/K153250.pdf) (US FDA, 2016-03-16) | US-gov public record | 510(k) summary |
| S2 | [Tesera SA ALIF 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf19/K193320.pdf) (US FDA, 2020-02-04) | US-gov public record | 510(k) summary |
| S3 | [Tesera-k PL and XL 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf24/K242771.pdf) (US FDA, 2025-03-20) | US-gov public record | 510(k) summary |
| S4 | [GUDID device descriptions, Tesera (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=brand_name:%22Tesera%22&limit=100) (US FDA / NLM, 2026-12) | US-gov public record | Tesera X sizes (company search) |
| S5 | [openFDA 510(k) database record for K153250 (decision date, applicant, product code)](https://api.fda.gov/device/510k.json?search=k_number:%22K153250%22) (US FDA, 2026-12) | US-gov public record | decision date and applicant |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Rounded rectangle extruded and cut by a wedge across the width (lateral lordosis); a graft window and teeth cut from it.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 50 mm | S4 GUDID string (stated) | exact |
| `W` | 18 mm | S4 GUDID string (stated) | exact |
| `H` | 20 mm | S4 GUDID string (stated height); taken as the tall side, est. | +-1 |
| `lordosis` | 7 deg | S4 GUDID string (stated) | exact |
| `window_l` | 27.5 mm | est.: central graft window, about 55 % of the length | +-3 |
| `window_w` | 9.9 mm | est.: about 55 % of the width | +-1 |
| `tooth_pitch` | 1.5 mm | est.: endplate teeth | +-0.4 |
| `tooth_depth` | 0.6 mm | est. | +-0.2 |

## What the evidence pins down

- 50 x 18 mm footprint, 20 mm height, 7 deg (S4)

## Still guessed

- window layout
- corner radius
- teeth
- porous structure
- **Plausible, not from evidence:** rounded-rectangle outline
- **Plausible, not from evidence:** two graft windows merged into one
- **Plausible, not from evidence:** teeth

## Model and FT-1

- Bounding box 50.0 × 18.0 × 19.9 mm, volume 11.1 cm³ (49.4 g in Ti-6Al-4V by handbook density; 29.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.705x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.611 (up axis y, height 18.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.705 (up axis z, height 19.89 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.409 (up axis z, height 19.89 mm)
- Fine features: smallest wall 0.352 mm at 0.705 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.705 mm at 0.705 scale: near FT-1's resolution (< 0.8 mm, est.)

## Printing it on FT-1

Too long for FT-1 whole (50 mm). Print a 25 mm section or the cage on its side at reduced scale.

## Regulatory route

- Regulator: FDA 510(k) K153250 (2016-03); K182007 (2018-12); K193320 (2020-02)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/lower-half-11mm.stl` ([preview](print/lower-half-11mm.png)) | 50 x 18 x 10.8 | T3 | the lower half of the cage at full size: the porous endplate, teeth and graft window |
