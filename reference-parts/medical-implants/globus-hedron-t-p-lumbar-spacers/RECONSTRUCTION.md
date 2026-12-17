# Globus HEDRON P lumbar spacer, 10 x 26 mm, 11 mm, 8 deg (AM Ti-6Al-4V ELI): reconstruction

Straight posterior interbody spacer placed from behind, usually in pairs, to restore disc height and hold graft while the lumbar vertebrae fuse; the curved T version is placed obliquely.

Catalog row `globus-hedron-t-p-lumbar-spacers` in [`../catalog.md`](../catalog.md). Process powder bed fusion (AM; process not named), material Ti-6Al-4V ELI. **Fidelity B**: 10 x 26 mm, 11 mm and 8 deg are the stated size-table values (S1); nose, window and teeth are plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`globus-hedron-t-p-lumbar-spacers.step`](globus-hedron-t-p-lumbar-spacers.step), [`globus-hedron-t-p-lumbar-spacers.stl`](globus-hedron-t-p-lumbar-spacers.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [HEDRON product page (size table)](https://globusmedical.com/hedron) (Globus Medical, 2024) | copyrighted, cited only | size table (HEDRON P 10 x 26 mm, 7-17 mm, 8 deg), 70 % porosity, 300 um pores |
| S2 | [HEDRON Lumbar Spacers 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf19/K191391.pdf) (US FDA, 2019-09-18) | US-gov public record | 510(k) summary |
| S3 | [HEDRON Cervical Spacers 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf19/K191243.pdf) (US FDA, 2019-09-17) | US-gov public record | 510(k) summary |
| S4 | [HEDRON Cervical/Lumbar Spacers, SABLE 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf22/K222270.pdf) (US FDA, 2022-10-21) | US-gov public record | 510(k) summary |
| S5 | [HEDRON IA GUDID record (26x34, 17 mm, 20 degrees)](https://accessgudid.nlm.nih.gov/devices/00193982191665) (US FDA / NLM, 2025) | US-gov public record | depth 26, width 34, height 17, angle 20 |
| S6 | [openFDA 510(k) database record for K191391 (decision date, applicant, product code)](https://api.fda.gov/device/510k.json?search=k_number:%22K191391%22) (US FDA, 2026-12) | US-gov public record | decision date and applicant |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Bullet outline extruded, lordotic wedge, central window, side windows and teeth.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 26 mm | S1 size table (stated) | exact |
| `W` | 10 mm | S1 size table (stated) | exact |
| `H` | 11 mm | S1 size table (stated 7-17 mm); taken as the tall end (est.) | exact |
| `lordosis` | 8 deg | S1 size table (stated) | exact |
| `nose` | 6 mm | est. | +-2 |
| `tip_w` | 3.5 mm | est. | +-1 |
| `win_l` | 12 mm | est.: central graft window | +-3 |
| `win_w` | 4.5 mm | est. | +-1 |
| `tooth_pitch` | 1.5 mm | est.: endplate teeth | +-0.4 |
| `tooth_depth` | 0.6 mm | est. | +-0.2 |

## What the evidence pins down

- 10 x 26 mm, 11 mm, 8 deg (S1)
- 70 % porosity, 300 um pores (S1)

## Still guessed

- window layout
- cell type
- **Plausible, not from evidence:** bullet nose
- **Plausible, not from evidence:** window
- **Plausible, not from evidence:** teeth
- **Plausible, not from evidence:** inserter hole
- **Plausible, not from evidence:** porous scaffold drawn solid in the envelope

## Model and FT-1

- Bounding box 26.0 × 10.0 × 10.9 mm, volume 1.4 cm³ (6.1 g in Ti-6Al-4V ELI by handbook density; 3.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.1 (up axis y, height 10.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.32 (up axis z, height 10.87 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.768 (up axis z, height 10.87 mm)
- Fine features: smallest channel/hole 0.4 mm full size: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: Full part fits FT-1; print whole.

## Printing it on FT-1

Fits FT-1 at full size; print the whole cage and the lattice coupon.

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
- FT-1 coupon [`print/lattice-coupon.stl`](print/lattice-coupon.stl) (in the release zip): [8.0, 8.0, 4.0] mm, fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall); smallest wall 0.178 mm full size: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.301 mm full size: BELOW FT-1's resolution (< 0.4 mm, est.)
