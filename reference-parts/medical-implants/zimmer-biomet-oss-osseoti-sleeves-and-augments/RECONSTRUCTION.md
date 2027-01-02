# Zimmer Biomet OSS OsseoTi sleeve (generic tapered sleeve, 1.5 mm porous layer, AM Ti-6Al-4V): reconstruction

Sits between the tumor-resection megaprosthesis stem and the remaining bone (proximal tibia, distal femur or total femur), filling the defect; the porous outer layer lets bone grow into it.

Catalog row `zimmer-biomet-oss-osseoti-sleeves-and-augments` in [`../catalog.md`](../catalog.md). Process DMLS (Renishaw RENAM 500Q, 60 um layers), material Ti-6Al-4V. **Fidelity D**: the sources give no dimensions; the envelope is a typical size for this kind of implant and the shape a plausible one

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `zimmer-biomet-oss-osseoti-sleeves-and-augments.step`, `zimmer-biomet-oss-osseoti-sleeves-and-augments.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K253515, Zimmer Biomet OSS Orthopedic Salvage System OsseoTi Sleeves and Augments](https://www.accessdata.fda.gov/cdrh_docs/pdf25/K253515.pdf) (US FDA (510(k) summary), 2026-08-24) | US-gov public record | 510(k) summary: OsseoTi layer 1.5 mm (was 2-4 mm), Ti-6Al-4V, Renishaw RENAM 500Q DMLS |
| S2 | [OsseoTi Porous Metal Technology](https://www.zimmerbiomet.com/medical-professionals/common/our-science/osseoti-porous-metal.html) (Zimmer Biomet, 2024) | copyrighted, cited only | OsseoTi: average pore 475 um, porosity 70 % |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Elliptical frustum shell (medlib.frustum_shell) as the sleeve envelope; the porous layer is shown in the lattice section.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `a_top` | 19 mm | est.: semi-axis ML at the large end of a proximal-tibia style sleeve | +-4 |
| `b_top` | 16 mm | est.: semi-axis AP at the large end | +-4 |
| `a_bot` | 12 mm | est.: semi-axis ML at the small end | +-3 |
| `b_bot` | 10 mm | est.: semi-axis AP at the small end | +-3 |
| `height` | 45 mm | est.: sleeve height | +-10 |
| `wall` | 6 mm | est.: total wall (solid core plus porous layer; bore for the stem) | +-2 |
| `porous` | 1.5 mm | S1 (stated): OsseoTi layer thickness in this change | exact |

## What the evidence pins down

- OsseoTi layer 1.5 mm (S1)
- average pore 475 um and porosity 70 % (S2)
- Ti-6Al-4V, DMLS on RENAM 500Q (S1)

## Still guessed

- sleeve dimensions, taper and the solid-to-porous split
- **Plausible, not from evidence:** tapered elliptical sleeve shape
- **Plausible, not from evidence:** sleeve size and wall
- **Plausible, not from evidence:** porous layer drawn solid on the envelope

## Model and FT-1

- Bounding box 38.0 × 32.0 × 45.0 mm, volume 19.1 cm³ (84.7 g in Ti-6Al-4V by handbook density; 51.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.469x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.344 (up axis y, height 31.99 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.469 (up axis y, height 31.99 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.395 (up axis x, height 37.99 mm)
- Fine features: smallest wall 0.188 mm at 0.469 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.4 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.188 mm at 0.469 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: A 10 mm ring slice of the sleeve, flat.

## Printing it on FT-1

45 mm tall: too tall for FT-1 at full size; print the lattice coupon at full size, and the sleeve at 0.3 scale or a 10 mm ring slice.

## Regulatory route

- Regulator: FDA 510(k) K253515 (2026-08-24)

## Lattice (representative unit cell)

The outer envelope above is the reconstruction; the porous structure is represented by one parametric unit cell, solved so its computed porosity and pore size match the sourced values (method in `../_lib/medlib.py`). It is a stand-in with the right numbers, not a copy of the maker's lattice.

![lattice](lattice.png)

- Cell type: **voronoi** (OsseoTi is a stochastic structure (S2); a periodic Voronoi foam stands in for it)
- Sourced pore um: 475 (S2: average pore size 475 um)
- Sourced porosity pct: 70 (S2: porosity 70 %)
- Sourced porous layer mm: 1.5 (S1: OsseoTi layer 1.5 mm)
- Modeled: cell 1.85 x 1.85 x 1.85 mm, strut 0.283 mm (cell size from the sourced pore size, strut diameter from the sourced porosity)
- Computed on the model: porosity 70.1 %, pore size 476 um (mean local thickness), largest sphere 840 um, mean void intercept 809 um
- FT-1 coupon `print/lattice-coupon.stl` (in the release zip): [8.0, 8.0, 2.7] mm, fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall); smallest wall 0.283 mm full size: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.476 mm full size: near FT-1's resolution (< 0.8 mm, est.)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/ring-slice-11mm.stl` ([preview](print/ring-slice-11mm.png)) | 27.4 x 22.9 x 10.8 | D40 | the sleeve's bottom 10.9 mm ring at full size: the porous outer wall and the stem bore |
