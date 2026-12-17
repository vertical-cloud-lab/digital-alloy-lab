# Spineart Juliet Ti cage, typical size (SLM Ti-6Al-4V ELI): reconstruction

Placed in the disc space (posterior, oblique or transforaminal approaches) to restore height and hold graft while the vertebrae fuse.

Catalog row `spineart-juliet-ti` in [`../catalog.md`](../catalog.md). Process SLM (selective laser melting; S2), material Ti-6Al-4V ELI. **Fidelity D**: no size stated; typical envelope

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `spineart-juliet-ti.step`, `spineart-juliet-ti.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Juliet Ti 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf15/K153621.pdf) (US FDA, 2016-07-15) | US-gov public record | 510(k) summary |
| S2 | [Juliet Ti PO and OL 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf18/K181203.pdf) (US FDA, 2018-06-28) | US-gov public record | 510(k) summary |
| S3 | [Spineart receives FDA clearance for Ti-LIFE technology 3D titanium interbody devices](https://www.orthospinenews.com/2016/07/24/spineart-receives-clearance-from-the-fda-to-market-its-ti-life-technology-3d-titanium-interbody-devices/) (OrthoSpineNews, 2016-07-24) | copyrighted, cited only | pores 600-700 um, porosity 70-75 percent (from search snippet) |
| S4 | [openFDA 510(k) database record for K153621 (decision date, applicant, product code)](https://api.fda.gov/device/510k.json?search=k_number:%22K153621%22) (US FDA, 2026-12) | US-gov public record | decision date and applicant |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Bullet outline with a lordotic wedge, window and teeth; lattice as a separate coupon.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 28 mm | est.: typical; none stated | +-4 |
| `W` | 10 mm | est. | +-2 |
| `H` | 11 mm | est. | +-3 |
| `lordosis` | 6 deg | est. | +-6 |
| `window_l` | 14 mm | est.: central graft window, about 50 % of the length | +-3 |
| `window_w` | 5 mm | est.: about 50 % of the width | +-1 |
| `tooth_pitch` | 1.5 mm | est.: endplate teeth | +-0.4 |
| `tooth_depth` | 0.6 mm | est. | +-0.2 |

## What the evidence pins down

- porosity 72.5 % and pore 650 um (S3, maker)
- SLM (S2)

## Still guessed

- all dimensions
- cell type
- **Plausible, not from evidence:** bullet outline
- **Plausible, not from evidence:** window
- **Plausible, not from evidence:** teeth

## Model and FT-1

- Bounding box 28.0 × 10.0 × 10.9 mm, volume 1.6 cm³ (7.1 g in Ti-6Al-4V ELI by handbook density; 4.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.1 (up axis y, height 10.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.23 (up axis z, height 10.9 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.717 (up axis z, height 10.9 mm)
- Fine features: none flagged

## Printing it on FT-1

Fits FT-1 at full size; print the whole cage and the lattice coupon.

## Regulatory route

- Regulator: FDA 510(k) K153621 (2016-07); K181203 (2018-06); K173702 (2018-01)

## Lattice (representative unit cell)

The outer envelope above is the reconstruction; the porous structure is represented by one parametric unit cell, solved so its computed porosity and pore size match the sourced values (method in `../_lib/medlib.py`). It is a stand-in with the right numbers, not a copy of the maker's lattice.

![lattice](lattice.png)

- Cell type: **dodecahedron** (est.: S3 says interconnected porous scaffold; the cell is not named)
- Sourced pore um: 650 (S3 (maker press release))
- Sourced porosity pct: 72.5 (S3 (maker press release))
- Modeled: cell 1.37 x 1.37 x 1.37 mm, strut 0.249 mm (cell size from the sourced pore size, strut diameter from the sourced porosity)
- Computed on the model: porosity 73.4 %, pore size 650 um (mean local thickness), largest sphere 842 um, mean void intercept 541 um
- FT-1 coupon `print/lattice-coupon.stl` (in the release zip): [8.0, 8.0, 4.0] mm, fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall); smallest wall 0.249 mm full size: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.65 mm full size: near FT-1's resolution (< 0.8 mm, est.)
