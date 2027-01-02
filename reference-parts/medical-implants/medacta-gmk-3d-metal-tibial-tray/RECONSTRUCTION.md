# Medacta GMK 3D Metal tibial tray (estimated mid-size envelope): reconstruction

The tibial tray of a total knee, here with a 3D printed porous underside for cementless fixation, holding the polyethylene insert.

Catalog row `medacta-gmk-3d-metal-tibial-tray` in [`../catalog.md`](../catalog.md). Process DMLS (direct metal laser sintering), material Ti-6Al-4V. **Fidelity D**: no dimensions are published; only the size count and process are stated (S1)

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `medacta-gmk-3d-metal-tibial-tray.step`, `medacta-gmk-3d-metal-tibial-tray.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K221850, GMK 3D Metal Tibial Tray](https://www.accessdata.fda.gov/cdrh_docs/pdf22/K221850.pdf) (US FDA (510(k) summary), 2022-08-23) | US-gov public record | DMLS Ti-6Al-4V per F2924, eleven sizes plus bridge versions |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Kidney outline plate with keel and pegs (medlib.tibial_baseplate).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `ML` | 70 mm | est.: typical mid-size tibial tray; no size published | +-5 |
| `AP` | 45 mm | est.: typical mid-size tibial tray; no size published | +-5 |
| `t_plate` | 3 mm | est.: tray plate thickness; trays are 2-4 mm at the plate | +-1 |
| `rim_h` | 3 mm | est.: insert locking rim height | +-1 |
| `keel_d` | 14 mm | est.: keel root diameter; typical for a stemmed tray | +-3 |
| `keel_len` | 30 mm | est.: keel length below the plate | +-5 |
| `peg_d` | 7 mm | est.: peg root diameter | +-1.5 |
| `peg_len` | 12 mm | est.: peg length | +-4 |

## What the evidence pins down

- 11 sizes, DMLS Ti-6Al-4V (S1)

## Still guessed

- every dimension
- **Plausible, not from evidence:** keel
- **Plausible, not from evidence:** two pegs
- **Plausible, not from evidence:** rim

## Model and FT-1

- Bounding box 70.0 × 44.6 × 36.0 mm, volume 11.9 cm³ (52.7 g in Ti-6Al-4V by handbook density; 31.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.417x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.306 (up axis z, height 36.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.417 (up axis z, height 36.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.297 (up axis z, height 36.0 mm)
- Fine features: smallest wall 0.208 mm at 0.417 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.5 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.208 mm at 0.417 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 36 x 30 mm window of the plate fits D40 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.41x, on D40 (39.8 mm, 15 mm tall). Print the tray-and-keel-root-11mm piece (the whole tray at full size with the root of its keel and pegs, cut flat) on T3.

## Regulatory route

- Regulator: FDA 510(k) K221850 (2022-08-23)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/tray-and-keel-root-11mm.stl` ([preview](print/tray-and-keel-root-11mm.png)) | 70 x 44.6 x 10.9 | T3 | the whole tray at full size with the root 7.9 mm of its keel and pegs (cut flat there): the plate, its porous underside and the junction where the keel meets the plate |
