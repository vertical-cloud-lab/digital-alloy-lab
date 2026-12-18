# Zimmer Biomet Persona OsseoTi keeled tibial baseplate (estimated size 5 envelope): reconstruction

The cementless stemmed tibial tray of a total knee: bone grows into its porous underside and keel, and it holds the insert.

Catalog row `zimmer-biomet-persona-osseoti-keel-tibia` in [`../catalog.md`](../catalog.md). Process additive manufacturing (OsseoTi), material Ti-6Al-4V. **Fidelity D**: no dimensions are published; the footprint is a class estimate and the keel is plausible

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `zimmer-biomet-persona-osseoti-keel-tibia.step`, `zimmer-biomet-persona-osseoti-keel-tibia.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K221479, Persona OsseoTi tibial baseplates](https://www.accessdata.fda.gov/cdrh_docs/pdf22/K221479.pdf) (US FDA (510(k) summary), 2022-10-17) | US-gov public record | OsseoTi non-cemented stemmed baseplate |
| S2 | [510(k) summary K240299, Persona OsseoTi 3-Peg Patella](https://www.accessdata.fda.gov/cdrh_docs/pdf24/K240299.pdf) (US FDA (510(k) summary), 2024-04-26) | US-gov public record | OsseoTi three-peg patella |
| S3 | [OsseoTi Porous Metal Technology](https://www.zimmerbiomet.com/medical-professionals/common/our-science/osseoti-porous-metal.html) (Zimmer Biomet, 2024) | copyrighted, cited only | pore 475 um, porosity 70 % |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Kidney outline plate with rim, tapered keel and wings (medlib.tibial_baseplate).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `ML` | 72 mm | est.: typical mid-size tibial tray (about 72 x 47 mm); no size published for this product | +-5 |
| `AP` | 47 mm | est.: typical mid-size tibial tray (about 72 x 47 mm); no size published for this product | +-5 |
| `t_plate` | 3 mm | est.: tray plate thickness; trays are 2-4 mm at the plate | +-1 |
| `rim_h` | 3 mm | est.: insert locking rim height | +-1 |
| `keel_d` | 18 mm | est.: keel root diameter; typical for a stemmed tray | +-3 |
| `keel_len` | 40 mm | est.: keel length below the plate | +-5 |
| `wing_span` | 28 mm | est.: keel wing (fin) span | +-6 |

## What the evidence pins down

- pore 475 um, porosity 70 % (S3)

## Still guessed

- every envelope dimension
- which surfaces are porous
- **Plausible, not from evidence:** keel and wings
- **Plausible, not from evidence:** plate thickness
- **Plausible, not from evidence:** rim

## Model and FT-1

- Bounding box 72.0 × 46.5 × 46.0 mm, volume 16.0 cm³ (70.8 g in Ti-6Al-4V by handbook density; 42.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.326x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.239 (up axis z, height 46.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.326 (up axis z, height 46.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.289 (up axis z, height 46.0 mm)
- Fine features: smallest wall 0.13 mm at 0.326 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.4 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.13 mm at 0.326 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 36 x 30 mm window around the keel root fits D40 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.32x, on D40 (39.8 mm, 15 mm tall). Print the tray-and-keel-root-11mm piece (the whole tray at full size with the root of its keel and pegs, cut flat) on T3, and the lattice coupon at full size.

## Regulatory route

- Regulator: FDA 510(k) K221479 (2022-10-17); K240299 (2024-04-26)

## Lattice (representative unit cell)

The outer envelope above is the reconstruction; the porous structure is represented by one parametric unit cell, solved so its computed porosity and pore size match the sourced values (method in `../_lib/medlib.py`). It is a stand-in with the right numbers, not a copy of the maker's lattice.

![lattice](lattice.png)

- Cell type: **voronoi** (OsseoTi is a stochastic structure built from CT-derived trabecular geometry (S3); a Voronoi foam stands in)
- Sourced pore um: 475 (S3 stated (average pore))
- Sourced porosity pct: 70 (S3 stated (animal-study footnote))
- Modeled: cell 1.85 x 1.85 x 1.85 mm, strut 0.283 mm (cell size from the sourced pore size, strut diameter from the sourced porosity)
- Computed on the model: porosity 70.1 %, pore size 476 um (mean local thickness), largest sphere 840 um, mean void intercept 809 um
- FT-1 coupon `print/lattice-coupon.stl` (in the release zip): [8.0, 8.0, 4.0] mm, fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall); smallest wall 0.283 mm full size: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.476 mm full size: near FT-1's resolution (< 0.8 mm, est.)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/tray-and-keel-root-11mm.stl` ([preview](print/tray-and-keel-root-11mm.png)) | 72 x 46.5 x 10.9 | T3 | the whole tray at full size with the root 7.9 mm of its keel and pegs (cut flat there): the plate, its porous underside and the junction where the keel meets the plate |
