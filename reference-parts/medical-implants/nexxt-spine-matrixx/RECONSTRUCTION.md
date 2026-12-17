# Nexxt Spine MATRIXX lateral cage, 22 x 60 mm, 12 mm (AM Ti-6Al-4V ELI): reconstruction

Placed from the side (lateral lumbar interbody fusion) into the disc space, it restores height and holds bone graft inside its lattice and cavity.

Catalog row `nexxt-spine-matrixx` in [`../catalog.md`](../catalog.md). Process powder bed fusion (additive manufacturing; process not named), material Ti-6Al-4V ELI. **Fidelity C**: width, length and height are the GUDID string (S3); frame, window and teeth are plausible

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `nexxt-spine-matrixx.step`, `nexxt-spine-matrixx.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [NEXXT MATRIXX System 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf20/K200969.pdf) (US FDA, 2020-05-21) | US-gov public record | 510(k) summary |
| S2 | [NEXXT MATRIXX SI System 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf24/K243838.pdf) (US FDA, 2025-03-14) | US-gov public record | 510(k) summary |
| S3 | [GUDID device descriptions, MATRIXX (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=brand_name:%22MATRIXX%22&limit=100) (US FDA / NLM, 2026-12) | US-gov public record | sizes |
| S4 | [openFDA 510(k) database record for K171140 (decision date, applicant, product code)](https://api.fda.gov/device/510k.json?search=k_number:%22K171140%22) (US FDA, 2026-12) | US-gov public record | decision date and applicant |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Rounded rectangle with a large vertical cavity and teeth; the lattice section is a coupon.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 60 mm | S3 GUDID string (stated) | exact |
| `W` | 22 mm | S3 GUDID string (stated) | exact |
| `H` | 12 mm | S3 GUDID string (stated) | exact |
| `lordosis` | 0 deg | S3 GUDID string (the 12 mm size lists no angle; 14 deg exists on the 16 mm size) | exact |
| `window_l` | 33 mm | est.: central graft window, about 55 % of the length | +-3 |
| `window_w` | 12.1 mm | est.: about 55 % of the width | +-1 |
| `tooth_pitch` | 1.5 mm | est.: endplate teeth | +-0.4 |
| `tooth_depth` | 0.6 mm | est. | +-0.2 |

## What the evidence pins down

- 22 x 60 x 12 mm (S3)
- pores 300-700 um and roughness about 7 um (S1)

## Still guessed

- porosity (est. 65 %)
- cell type
- frame thickness
- **Plausible, not from evidence:** rounded rectangle
- **Plausible, not from evidence:** large vertical cavity
- **Plausible, not from evidence:** teeth

## Model and FT-1

- Bounding box 60.0 × 22.0 × 12.0 mm, volume 10.2 cm³ (45.2 g in Ti-6Al-4V ELI by handbook density; 27.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.917x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.917 (up axis z, height 12.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.587 (up axis z, height 12.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.341 (up axis z, height 12.0 mm)
- Fine features: none flagged

## Printing it on FT-1

Too long for FT-1 whole (60 mm); print a 25 mm section and the lattice coupon.

## Regulatory route

- Regulator: FDA 510(k) K171140 (2017-08); K200969 (2020-05); K243838 (2025-03)

## Lattice (representative unit cell)

The outer envelope above is the reconstruction; the porous structure is represented by one parametric unit cell, solved so its computed porosity and pore size match the sourced values (method in `../_lib/medlib.py`). It is a stand-in with the right numbers, not a copy of the maker's lattice.

![lattice](lattice.png)

- Cell type: **octet** (est.: S1 says a geometric lattice inside a structural frame; the cell is not named)
- Sourced pore um: 500 (S1 (300-700 um, midpoint))
- Sourced porosity pct: 65 (est.: not published)
- Modeled: cell 1.61 x 1.61 x 1.61 mm, strut 0.319 mm (cell size from the sourced pore size, strut diameter from the sourced porosity)
- Computed on the model: porosity 62.9 %, pore size 500 um (mean local thickness), largest sphere 778 um, mean void intercept 673 um
- FT-1 coupon `print/lattice-coupon.stl` (in the release zip): [8.0, 8.0, 4.0] mm, fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall); smallest wall 0.319 mm full size: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.5 mm full size: near FT-1's resolution (< 0.8 mm, est.)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/lower-11mm.stl` ([preview](print/lower-11mm.png)) | 60 x 22 x 10.8 | T3 | the lower 10.9 mm of the cage at full size: the lattice endplate and graft window |
