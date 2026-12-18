# Zimmer Biomet Vanguard 360 OsseoTi tibial sleeve (estimated envelope): reconstruction

A sleeve fills the metaphysis in revision knee surgery: the tibial tray's stem sits in its taper and bone grows into its porous outside.

Catalog row `zimmer-biomet-vanguard-360-osseoti-tibial-sleeve-augment` in [`../catalog.md`](../catalog.md). Process additive manufacturing (OsseoTi), material Ti-6Al-4V. **Fidelity D**: no dimensions are published; the shape is a class estimate

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `zimmer-biomet-vanguard-360-osseoti-tibial-sleeve-augment.step`, `zimmer-biomet-vanguard-360-osseoti-tibial-sleeve-augment.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K140883, Vanguard 360 OsseoTi Tibial Sleeve Augments](https://www.accessdata.fda.gov/cdrh_docs/pdf14/K140883.pdf) (US FDA (510(k) summary), 2014-07-30) | US-gov public record | additive OsseoTi sleeves, Morse taper mount, half and full sleeves |
| S2 | [OsseoTi Porous Metal Technology](https://www.zimmerbiomet.com/medical-professionals/common/our-science/osseoti-porous-metal.html) (Zimmer Biomet, 2024) | copyrighted, cited only | pore 475 um, porosity 70 % |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Elliptical frustum shell (medlib.frustum_shell), wide end up.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `a_top` | 19 mm | est.: typical tibial sleeve (about 38 x 32 mm top, 32 mm tall); no size published | +-6 |
| `b_top` | 16 mm | est.: typical tibial sleeve (about 38 x 32 mm top, 32 mm tall); no size published | +-6 |
| `a_bot` | 14 mm | est.: typical tibial sleeve (about 38 x 32 mm top, 32 mm tall); no size published | +-6 |
| `b_bot` | 12 mm | est.: typical tibial sleeve (about 38 x 32 mm top, 32 mm tall); no size published | +-6 |
| `height` | 32 mm | est.: typical tibial sleeve (about 38 x 32 mm top, 32 mm tall); no size published | +-6 |
| `wall` | 4 mm | est.: dense wall plus porous layer; typical cone wall | +-1.5 |

## What the evidence pins down

- porous structure pore 475 um, porosity 70 % (S2)

## Still guessed

- every envelope dimension
- the Morse taper bore profile
- **Plausible, not from evidence:** a gently tapered elliptical tube
- **Plausible, not from evidence:** no flutes or half-sleeve cut

## Model and FT-1

- Bounding box 38.0 × 32.0 × 32.0 mm, volume 10.7 cm³ (47.3 g in Ti-6Al-4V by handbook density; 28.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.469x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.344 (up axis y, height 31.99 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.469 (up axis y, height 31.99 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.469 (up axis z, height 32.0 mm)
- Fine features: smallest wall 0.188 mm at 0.469 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.4 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.188 mm at 0.469 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: an 11 mm ring sliced from the bottom of the sleeve fits T3 and D40 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.46x, on D40 (39.8 mm, 15 mm tall). Print the ring-slice-11mm piece (the sleeve's bottom 11 mm ring at full size, with the porous outer wall and the stem bore) on T3 or D40, and the lattice coupon at full size.

## Regulatory route

- Regulator: FDA 510(k) K140883 (2014-07-30)

## Lattice (representative unit cell)

The outer envelope above is the reconstruction; the porous structure is represented by one parametric unit cell, solved so its computed porosity and pore size match the sourced values (method in `../_lib/medlib.py`). It is a stand-in with the right numbers, not a copy of the maker's lattice.

![lattice](lattice.png)

- Cell type: **voronoi** (OsseoTi is stochastic (S2); a Voronoi foam stands in)
- Sourced pore um: 475 (S2 stated (average pore))
- Sourced porosity pct: 70 (S2 stated)
- Modeled: cell 1.85 x 1.85 x 1.85 mm, strut 0.283 mm (cell size from the sourced pore size, strut diameter from the sourced porosity)
- Computed on the model: porosity 70.1 %, pore size 476 um (mean local thickness), largest sphere 840 um, mean void intercept 809 um
- FT-1 coupon `print/lattice-coupon.stl` (in the release zip): [8.0, 8.0, 4.0] mm, fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall); smallest wall 0.283 mm full size: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.476 mm full size: near FT-1's resolution (< 0.8 mm, est.)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/ring-slice-11mm.stl` ([preview](print/ring-slice-11mm.png)) | 31.4 x 26.7 x 10.8 | D40 | the sleeve's bottom 10.9 mm ring at full size: the porous outer wall and the stem bore |
