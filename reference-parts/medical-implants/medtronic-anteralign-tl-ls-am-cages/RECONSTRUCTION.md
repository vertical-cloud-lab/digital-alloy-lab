# Medtronic Anteralign TL cage, 20 x 50 mm, 14 mm, 6 deg (additively manufactured titanium): reconstruction

Placed from the side or obliquely into a lumbar disc space (OLIF or DLIF) to restore disc height and lordosis and hold bone graft while the vertebrae fuse.

Catalog row `medtronic-anteralign-tl-ls-am-cages` in [`../catalog.md`](../catalog.md). Process additive manufacturing (method not stated), material titanium (alloy not stated; Ti-6Al-4V assumed for the FT-1 mass). **Fidelity B**: width, height, length and lordosis are stated in the GUDID record (S3); windows and teeth are plausible

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `medtronic-anteralign-tl-ls-am-cages.step`, `medtronic-anteralign-tl-ls-am-cages.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Anteralign Spinal System with Titan nanoLOCK Surface Technology 510(k) summary (K214010)](https://www.accessdata.fda.gov/cdrh_docs/pdf21/K214010.pdf) (US FDA, 2022-04-12) | US-gov public record | printed titanium |
| S2 | [Anteralign Spinal System with Titan nanoLOCK Surface Technology 510(k) summary (K212524)](https://www.accessdata.fda.gov/cdrh_docs/pdf21/K212524.pdf) (US FDA, 2021-12-08) | US-gov public record | TL cage is printed |
| S3 | [FDA GUDID device record 46361450, Anteralign NANO SPACER TI 6DG 20W 14X50MM (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=version_or_model_number:%2246361450%22) (US FDA / NLM, 2026-12) | US-gov public record | 20 mm wide, 14 mm tall, 50 mm long, 6 deg |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

`medlib.cage_from_dims`, lateral kind: a rounded rectangle cut by the lordosis wedge, with two graft windows, side windows, teeth and an inserter hole.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 50 mm | S3 GUDID (stated length) | exact |
| `W` | 20 mm | S3 GUDID (stated width) | exact |
| `H` | 14 mm | S3 GUDID (stated height; taken as the tallest, anterior height) | exact |
| `lordosis` | 6 deg | S3 GUDID (stated) | exact |
| `tooth_pitch` | 1.6 mm | est.: endplate teeth | +-0.4 |
| `tooth_depth` | 0.6 mm | est. | +-0.2 |

## What the evidence pins down

- 20 x 50 mm footprint, 14 mm tall, 6 deg (S3)
- additive manufactured titanium (S1, S2)

## Still guessed

- window sizes and positions
- tooth form
- inserter thread
- the LS (oval) cage is not modeled
- **Plausible, not from evidence:** rectangular lateral outline
- **Plausible, not from evidence:** two graft windows and side windows
- **Plausible, not from evidence:** endplate teeth
- **Plausible, not from evidence:** inserter hole
- **Plausible, not from evidence:** the nanoLOCK surface texture is not modeled

## Model and FT-1

- Bounding box 50.0 × 20.0 × 14.0 mm, volume 7.9 cm³ (None g in titanium (alloy not stated; Ti-6Al-4V assumed for the FT-1 mass) by handbook density; 21.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.786x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.786 (up axis z, height 14.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.691 (up axis y, height 20.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.401 (up axis y, height 20.0 mm)
- Fine features: none flagged
- Full-size section that fits: the lower 10.9 mm of the cage over its whole 50 x 20 mm footprint fits T3 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.78x, on T3 (112 x 51 mm, 11 mm tall). Print the full-size lower 10.9 mm slab in `print/` on T3: the whole footprint, the windows and one toothed endplate.

## Regulatory route

- Regulator: FDA 510(k) K212524 (2021-12); K214010 (2022-04)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/lower-slab-11mm.stl` ([preview](print/lower-slab-11mm.png)) | 50 x 20 x 10.8 | T3 | the lower 10.9 mm of the cage at full size over its whole footprint: both graft windows, the side windows and one toothed endplate |
