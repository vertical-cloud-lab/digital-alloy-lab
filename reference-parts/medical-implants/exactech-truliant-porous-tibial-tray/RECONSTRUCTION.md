# Exactech Truliant porous tibial tray (estimated mid-size envelope): reconstruction

The cementless tibial tray of a total knee, with a printed porous underside for bone ingrowth, holding the insert.

Catalog row `exactech-truliant-porous-tibial-tray` in [`../catalog.md`](../catalog.md). Process EBM (electron beam melting), material Ti-6Al-4V. **Fidelity D**: no dimensions are published

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `exactech-truliant-porous-tibial-tray.step`, `exactech-truliant-porous-tibial-tray.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K182346, Truliant Porous Tibial Tray and Alteon Bone Screws](https://www.accessdata.fda.gov/cdrh_docs/pdf18/K182346.pdf) (US FDA (510(k) summary), 2018-11-26) | US-gov public record | EBM Ti-6Al-4V tray and porous structure; tests |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Kidney outline plate with keel and pegs (medlib.tibial_baseplate).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `ML` | 71 mm | est.: typical mid-size tibial tray; no size published | +-5 |
| `AP` | 46 mm | est.: typical mid-size tibial tray; no size published | +-5 |
| `t_plate` | 3 mm | est.: tray plate thickness; trays are 2-4 mm at the plate | +-1 |
| `rim_h` | 3 mm | est.: insert locking rim height | +-1 |
| `keel_d` | 14 mm | est.: keel root diameter; typical for a stemmed tray | +-3 |
| `keel_len` | 28 mm | est.: keel length below the plate | +-5 |
| `peg_d` | 7 mm | est.: peg root diameter | +-1.5 |
| `peg_len` | 12 mm | est.: peg length | +-4 |

## What the evidence pins down

- EBM tray with porous undersurface (S1)

## Still guessed

- every dimension
- **Plausible, not from evidence:** keel
- **Plausible, not from evidence:** two pegs
- **Plausible, not from evidence:** rim

## Model and FT-1

- Bounding box 71.0 × 45.6 × 34.0 mm, volume 12.0 cm³ (53.0 g in Ti-6Al-4V by handbook density; 32.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.441x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.324 (up axis z, height 34.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.441 (up axis z, height 34.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.293 (up axis z, height 34.0 mm)
- Fine features: smallest wall 0.221 mm at 0.441 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.5 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.221 mm at 0.441 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 36 x 30 mm window of the plate fits D40 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.44x, on D40 (39.8 mm, 15 mm tall). Print the tray-and-keel-root-11mm piece (the whole tray at full size with the root of its keel and pegs, cut flat) on T3.

## Regulatory route

- Regulator: FDA 510(k) K182346 (2018-11-26)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/tray-and-keel-root-11mm.stl` ([preview](print/tray-and-keel-root-11mm.png)) | 71 x 45.6 x 10.9 | T3 | the whole tray at full size with the root 7.9 mm of its keel and pegs (cut flat there): the plate, its porous underside and the junction where the keel meets the plate |
