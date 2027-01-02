# LimaCorporate Delta Revision TT cup-cage, typical 54 mm with three cranial wings and a caudal hook (EBM, Trabecular Titanium): reconstruction

A revision acetabular component for severe bone loss (Paprosky IIIA/IIIB): the porous cup is pressed into the remaining acetabulum, its hook catches the ischium below and its three wings are screwed to the ilium above, and it carries a polyethylene or dual-mobility liner.

Catalog row `limacorporate-delta-revision-tt-cup-cage` in [`../catalog.md`](../catalog.md). Process EBM (S1, S2), material Ti-6Al-4V. **Fidelity D**: the reviews describe the layout (shell, caudal hook, three cranial wings) but give no dimensions; the 54 mm cup and all flange sizes are a typical part of the class

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `limacorporate-delta-revision-tt-cup-cage.step`, `limacorporate-delta-revision-tt-cup-cage.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Trabecular titanium cups in hip revision surgery: a systematic review](https://doi.org/10.21037/aoj-23-28) (Annals of Joint, 2023-10) | copyrighted, cited only | review: Delta Revision TT has a caudal hook and three cranial wings; Trabecular Titanium family porosity about 65 % and mean pore size about 640 um |
| S2 | [3D printed acetabular cups for total hip arthroplasty: a review article](https://doi.org/10.3390/met9070729) (Metals 9:729, 2019-06) | copyrighted, cited only | review: EBM Trabecular Titanium architecture of the Delta cups |
| S3 | [Clinical and radiological outcomes of acetabular revision surgery with trabecular titanium cups in Paprosky type II and III bone defects](https://doi.org/10.1186/s10195-021-00571-1) (J Orthop Traumatol, 2021-03) | copyrighted, cited only | clinical series: Delta Revision TT used for Paprosky II-III defects (design described in words) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Hemispherical shell (medlib.acetabular_shell), with the wings and hook made as sectors of a sleeve hanging from the rim, turned outward about the rim tangent and trimmed at the face plane; holes are radial cylinders. All sizes are estimates.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 54 mm | est.: typical revision cup size; no size table in S1-S3 | +-6 |
| `wall` | 4 mm | est.: overall wall (dense plus Trabecular Titanium) | +-1 |
| `n_holes` | 3 count | est.: dome screw holes | +-2 |
| `hole_d` | 6.9 mm | est.: clearance for 6.5 mm cancellous screws | +-0.5 |
| `hole_polar` | 30 deg | est.: dome holes about 30 deg from the pole | +-10 |
| `apex_hole_d` | 6 mm | est.: apical hole for the impactor | +-1.5 |
| `rim_band` | 4.5 mm | est.: liner seat at the rim | +-2 |
| `rim_taper` | 9 deg | est.: liner taper half-angle | +-3 |
| `flange_t` | 3 mm | est.: wing and hook thickness | +-1 |
| `wing_len` | 18 mm | est.: wing length from the rim | +-6 |
| `wing_span` | 22 deg | est.: angular width of each wing at the rim (about 10 mm) | +-6 |
| `wing_pitch` | 34 deg | est.: azimuth step between the three cranial wings (S1: three wings) | +-8 |
| `wing_flare` | 55 deg | est.: wings turned out from the cup axis so they lie about 35 deg below the face plane, on the ilium | +-15 |
| `wing_hole_d` | 6.9 mm | est.: one screw hole per wing | +-0.5 |
| `hook_len` | 16 mm | est.: caudal hook length below the rim (S1: caudal hook) | +-5 |
| `hook_span` | 20 deg | est.: angular width of the hook | +-6 |
| `hook_flare` | 10 deg | est.: slight outward turn of the hook | +-10 |

## What the evidence pins down

- hemispherical porous shell with a caudal hook and three cranial wings (S1, S3)
- EBM Trabecular Titanium (S1, S2)

## Still guessed

- all dimensions and the size range
- wing and hook shape and angles
- hole layout
- alloy (Ti-6Al-4V or CP titanium are both reported; confirm in the IFU)
- the lattice uses Trabecular Titanium family values from a review paper (S1), not product data
- **Plausible, not from evidence:** 54 mm shell and 4 mm wall
- **Plausible, not from evidence:** three wings, 18 mm long, each with one screw hole, flared onto the ilium
- **Plausible, not from evidence:** a 16 mm caudal hook with an inward lip
- **Plausible, not from evidence:** three dome holes and an apical hole
- **Plausible, not from evidence:** the Trabecular Titanium layer is drawn solid in the envelope; see the lattice section

## Model and FT-1

- Bounding box 57.7 × 76.2 × 26.8 mm, volume 17.5 cm³ (77.6 g in Ti-6Al-4V by handbook density; 46.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.459x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.41 (up axis z, height 26.83 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.459 (up axis z, height 26.83 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.266 (up axis z, height 26.83 mm)
- Fine features: smallest wall 0.38 mm full size: near FT-1's resolution (< 0.4 mm, est.); smallest wall 0.174 mm at 0.459 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.64 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.294 mm at 0.459 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the polar cap inside a 35.7 mm circle, 14.9 mm tall, fits D40 at full size

## Printing it on FT-1

The cup-cage does not fit FT-1 at full size. Print the polar cap as a full-size section (the dome inside a 35.7 mm circle and 14.9 mm tall, D40), one wing with its screw hole and the adjoining rim as an 11 mm piece on T3, and the lattice coupon (`print/lattice-coupon.stl`).

## Regulatory route

- Regulator: CE (Europe); no US 510(k) found

## Lattice (representative unit cell)

The outer envelope above is the reconstruction; the porous structure is represented by one parametric unit cell, solved so its computed porosity and pore size match the sourced values (method in `../_lib/medlib.py`). It is a stand-in with the right numbers, not a copy of the maker's lattice.

![lattice](lattice.png)

- Cell type: **hexagonal** (Lima's Trabecular Titanium is a regular cell structure built from hexagonal cells; a hexagonal cell stands in for it, as for the Delta TT cup in this field)
- Sourced pore um: 640 (S1 review: mean pore size of the Trabecular Titanium family (about 640 um); not measured on this product)
- Sourced porosity pct: 65 (S1 review: Trabecular Titanium family porosity (about 65 %); not measured on this product)
- Modeled: cell 1.04 x 1.79 x 1.04 mm, strut 0.381 mm (cell size from the sourced pore size, strut diameter from the sourced porosity)
- Computed on the model: porosity 65.6 %, pore size 640 um (mean local thickness), largest sphere 816 um, mean void intercept 656 um
- FT-1 coupon `print/lattice-coupon.stl` (in the release zip): [8.0, 8.0, 4.0] mm, fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall); smallest wall 0.381 mm full size: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.64 mm full size: near FT-1's resolution (< 0.8 mm, est.)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/pole-cap-36mm.stl` ([preview](print/pole-cap-36mm.png)) | 35.7 x 35.7 x 12.3 | D40 | the polar cap at full size, inside a 35.7 mm circle and 14.9 mm tall: the dome's porous outer layer on the dense wall, the apical hole and the edges of the nearest screw holes |
