# Globus HEDRON A ALIF spacer, 24 x 35 mm, 13 mm, 8 deg (AM Ti-6Al-4V ELI): reconstruction

Placed from the front of the abdomen into the lower lumbar disc space (anterior lumbar interbody fusion); the IA version carries integrated anchors. It carries the spine's compression load while the vertebrae fuse.

Catalog row `globus-hedron-a-ia-alif-spacers` in [`../catalog.md`](../catalog.md). Process powder bed fusion (AM; process not named), material Ti-6Al-4V ELI. **Fidelity B**: 24 x 35 mm, 13 mm and 8 deg are the stated size-table values (S1); the window, teeth and inserter are plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `globus-hedron-a-ia-alif-spacers.step`, `globus-hedron-a-ia-alif-spacers.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [HEDRON product page (size table)](https://globusmedical.com/hedron) (Globus Medical, 2024) | copyrighted, cited only | size table (HEDRON A 24 x 35 mm, 13 mm, 8 deg), porosity, pores |
| S2 | [HEDRON Lumbar Spacers 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf19/K191391.pdf) (US FDA, 2019-09-18) | US-gov public record | 510(k) summary |
| S3 | [HEDRON Cervical Spacers 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf19/K191243.pdf) (US FDA, 2019-09-17) | US-gov public record | 510(k) summary |
| S4 | [HEDRON Cervical/Lumbar Spacers, SABLE 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf22/K222270.pdf) (US FDA, 2022-10-21) | US-gov public record | 510(k) summary |
| S5 | [HEDRON IA GUDID record (26x34, 17 mm, 20 degrees)](https://accessgudid.nlm.nih.gov/devices/00193982191665) (US FDA / NLM, 2025) | US-gov public record | depth 26, width 34, height 17, angle 20 |
| S6 | [openFDA 510(k) database record for K191391 (decision date, applicant, product code)](https://api.fda.gov/device/510k.json?search=k_number:%22K191391%22) (US FDA, 2026-12) | US-gov public record | decision date and applicant |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

D-shaped outline (flat posterior edge, convex anterior arc, posterior corners rounded 2 mm) cut by a lordotic wedge across the AP depth; central window and teeth.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 35 mm | S1 size table (stated lateral width) | exact |
| `W` | 24 mm | S1 size table (stated AP depth) | exact |
| `H` | 13 mm | S1 size table (stated); taken as the anterior height (est.) | exact |
| `lordosis` | 8 deg | S1 size table (stated) | exact |
| `win_l` | 20 mm | est.: central graft window | +-3 |
| `win_w` | 11 mm | est. | +-2 |
| `tooth_pitch` | 1.6 mm | est.: endplate teeth | +-0.4 |
| `tooth_depth` | 0.6 mm | est. | +-0.2 |
| `back_r` | 2 mm | est.: the posterior corners of the D outline are rounded in the maker's pictures, not sharp; radius not stated | +-1 |

## What the evidence pins down

- 24 x 35 mm, 13 mm, 8 deg (S1)
- 70 % porosity, 300 um pores (S1)

## Still guessed

- outline shape
- window
- whether 13 mm is the anterior or mean height
- **Plausible, not from evidence:** D-shaped outline with 2 mm rounded posterior corners (est.)
- **Plausible, not from evidence:** single large window
- **Plausible, not from evidence:** teeth
- **Plausible, not from evidence:** inserter hole
- **Plausible, not from evidence:** porous scaffold drawn solid in the envelope

## Model and FT-1

- Bounding box 35.0 × 24.0 × 13.0 mm, volume 4.9 cm³ (21.5 g in Ti-6Al-4V ELI by handbook density; 13.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.995x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.846 (up axis z, height 13.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.995 (up axis z, height 13.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.578 (up axis z, height 13.0 mm)
- Fine features: smallest channel/hole 0.4 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.398 mm at 0.995 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: The lower 10.8 mm of the cage (35 x 24 mm: porous endplate, teeth and window) fits T3 at full size.

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.99x, on D40 (39.8 mm, 15 mm tall). Laid flat it is too tall for T3 and its footprint is just too wide for D40. Print the lower-11mm piece (print/lower-11mm.stl) at full size on T3, and the lattice coupon (print/lattice-coupon.stl).

## Regulatory route

- Regulator: FDA 510(k) K191391 (2019-09); K191243 (2019-09); K222270 (2022-10)

## Lattice (representative unit cell)

The outer envelope above is the reconstruction; the porous structure is represented by one parametric unit cell, solved so its computed porosity and pore size match the sourced values (method in `../_lib/medlib.py`). It is a stand-in with the right numbers, not a copy of the maker's lattice.

![lattice](lattice.png)

- Cell type: **voronoi** (the cell type is not published; a periodic Voronoi foam is used as a stand-in (est.; a diamond cell was too heavy to build))
- Sourced pore um: 300 (S1 Globus HEDRON page: pores under and over 300 um (design threshold))
- Sourced porosity pct: 70 (S1 Globus HEDRON page: 70 % porosity)
- Modeled: cell 1.17 x 1.17 x 1.17 mm, strut 0.178 mm (cell size from the sourced pore size, strut diameter from the sourced porosity)
- Computed on the model: porosity 70.1 %, pore size 301 um (mean local thickness), largest sphere 530 um, mean void intercept 511 um
- FT-1 coupon `print/lattice-coupon.stl` (in the release zip): [8.0, 8.0, 4.0] mm, fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall); smallest wall 0.178 mm full size: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.301 mm full size: BELOW FT-1's resolution (< 0.4 mm, est.)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/lower-11mm.stl` ([preview](print/lower-11mm.png)) | 35 x 24 x 10.8 | T3 | the lower 10.9 mm of the cage at full size: the porous endplate, teeth and graft window |
