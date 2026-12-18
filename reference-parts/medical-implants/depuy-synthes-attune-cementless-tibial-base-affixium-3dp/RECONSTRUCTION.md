# DePuy Synthes ATTUNE cementless tibial base with AFFIXIUM 3DP (estimated envelope): reconstruction

The cementless tibial base of a total knee: printed porous pegs and keel let bone grow in without cement, and the insert snaps onto its top.

Catalog row `depuy-synthes-attune-cementless-tibial-base-affixium-3dp` in [`../catalog.md`](../catalog.md). Process 3D printing of the fixation features (machine not named), material Ti-6Al-4V. **Fidelity D**: the maker publishes no dimensions; only the presence of 3D printed porous fixation features is stated (S1)

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `depuy-synthes-attune-cementless-tibial-base-affixium-3dp.step`, `depuy-synthes-attune-cementless-tibial-base-affixium-3dp.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K213781, ATTUNE Porous Fixed Bearing Tibial Base with AFFIXIUM 3DP Technology](https://www.accessdata.fda.gov/cdrh_docs/pdf21/K213781.pdf) (US FDA (510(k) summary), 2022-01-18) | US-gov public record | 3D printed fixation features, porous and solid geometry |
| S2 | [510(k) summary K240678, ATTUNE Porous FB Tibial Base with AFFIXIUM 3DP](https://www.accessdata.fda.gov/cdrh_docs/pdf24/K240678.pdf) (US FDA (510(k) summary), 2024-06-18) | US-gov public record | grade 5 chemistry |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Kidney outline plate with rim, short keel and four pegs (medlib.tibial_baseplate).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `ML` | 70 mm | est.: typical mid-size tibial tray; no size published for this product | +-5 |
| `AP` | 46 mm | est.: typical mid-size tibial tray; no size published for this product | +-5 |
| `t_plate` | 3 mm | est.: tray plate thickness; trays are 2-4 mm at the plate | +-1 |
| `rim_h` | 3 mm | est.: insert locking rim height | +-1 |
| `keel_d` | 14 mm | est.: keel root diameter; typical for a stemmed tray | +-3 |
| `keel_len` | 25 mm | est.: keel length below the plate | +-5 |
| `peg_d` | 7 mm | est.: peg root diameter | +-1.5 |
| `peg_len` | 14 mm | est.: peg length | +-4 |

## What the evidence pins down

- porous and solid regions in one printed part (S1)

## Still guessed

- every dimension
- pore structure (a controlled distribution, not published)
- **Plausible, not from evidence:** short keel
- **Plausible, not from evidence:** four pegs
- **Plausible, not from evidence:** plate thickness
- **Plausible, not from evidence:** rim

## Model and FT-1

- Bounding box 70.0 × 45.6 × 31.0 mm, volume 12.4 cm³ (55.1 g in Ti-6Al-4V by handbook density; 33.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.484x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.355 (up axis z, height 31.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.484 (up axis z, height 31.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.297 (up axis z, height 31.0 mm)
- Fine features: smallest wall 0.242 mm at 0.484 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.4 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.194 mm at 0.484 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 36 x 30 mm window of the plate with a peg fits D40 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.48x, on D40 (39.8 mm, 15 mm tall). Print the tray-and-keel-root-11mm piece (the whole tray at full size with the root of its keel and pegs, cut flat) on T3.

## Regulatory route

- Regulator: FDA 510(k) K202194 (2020-11-25); K213781 (2022-01-18); K240678 (2024-06-18)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/tray-and-keel-root-11mm.stl` ([preview](print/tray-and-keel-root-11mm.png)) | 70 x 45.6 x 10.9 | T3 | the whole tray at full size with the root 7.9 mm of its keel and pegs (cut flat there): the plate, its porous underside and the junction where the keel meets the plate |
