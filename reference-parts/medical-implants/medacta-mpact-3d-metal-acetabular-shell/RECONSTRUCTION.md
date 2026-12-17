# Medacta Mpact 3D Metal multi-hole acetabular shell, 58 mm (EBM Ti-6Al-4V, K171966): reconstruction

The cementless acetabular component of a total hip: it is pressed into the reamed acetabulum, held by bone ingrowth into its porous surface and optional screws, and carries the liner that the femoral head articulates in.

Catalog row `medacta-mpact-3d-metal-acetabular-shell` in [`../catalog.md`](../catalog.md). Process EBM, material Ti-6Al-4V. **Fidelity B**: OD, wall, lattice thickness, porosity, pore and strut sizes and 17 holes are stated (S3); hole positions are plausible

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `medacta-mpact-3d-metal-acetabular-shell.step`, `medacta-mpact-3d-metal-acetabular-shell.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K171966, Mpact 3D Metal Implants and Augments 3D Metal](https://www.accessdata.fda.gov/cdrh_docs/pdf17/K171966.pdf) (US FDA (510(k) summary), 2018-03-27) | US-gov public record | EBM Ti-6Al-4V, shells and augments |
| S2 | [510(k) summary K202568, Mpact 3D Metal Implants - DMLS Technology](https://www.accessdata.fda.gov/cdrh_docs/pdf20/K202568.pdf) (US FDA (510(k) summary), 2021-12-20) | US-gov public record | 6.5 mm screws; DMLS line extension |
| S3 | [Comparative analysis of current 3D printed acetabular titanium implants](https://doi.org/10.1186/s41205-019-0052-0) (Dall'Ava L, Hothi H, Henckel J, Di Laura A, Shearing P, Hart A; 3D Printing in Medicine 5:15, 2019) | CC BY 4.0 | 58 mm cup: wall 6.424 mm, solid 4.88 mm, lattice 1.468 mm; porosity 76.4 %, pore 1.004 mm, strut 648 um, 17 holes |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Hemispherical shell from the stated 58 mm OD and 6.424 mm wall (S3) with 17 radial holes in three rings (positions est.).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 58 mm | S3 (stated: the 58 mm EBM cup measured) | +-0.1 |
| `wall` | 6.424 mm | S3 Table 2 (overall wall) | +-0.3 |
| `dense_wall` | 4.88 mm | S3 Table 2 (solid wall) | +-0.3 |
| `porous_layer` | 1.468 mm | S3 Table 2 (lattice thickness) | +-0.2 |
| `n_holes` | 17 count | S3 (stated: 17 screw holes) | exact |
| `hole_d` | 6.9 mm | est.: clearance for 6.5 mm bone screws | +-0.3 |
| `apex_hole_d` | 0 mm | est.: no apical hole modeled (S3 does not describe one) | n/a |
| `rim_band` | 5 mm | est.: liner taper seat at the rim | +-2 |
| `rim_taper` | 9 deg | est.: liner taper half-angle | +-3 |
| `n_scallops` | 0 count | est.: none modeled | +-4 |

## What the evidence pins down

- 58 mm OD, 6.42 mm wall = 4.88 solid + 1.47 lattice (S3)
- 17 screw holes (S3)
- 76 % porosity, 1.0 mm pores, 0.65 mm struts (S3)

## Still guessed

- hole positions
- liner locking geometry
- the exact lattice topology
- **Plausible, not from evidence:** 17 holes in rings at 18, 40 and 62 deg from the pole
- **Plausible, not from evidence:** liner taper band
- **Plausible, not from evidence:** the porous layer is drawn solid in the envelope

## Model and FT-1

- Bounding box 58.0 × 58.0 × 29.0 mm, volume 22.6 cm³ (100.2 g in Ti-6Al-4V by handbook density; 60.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.517x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.379 (up axis z, height 29.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.517 (up axis z, height 29.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.359 (up axis z, height 29.0 mm)
- Fine features: smallest wall 0.336 mm at 0.517 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.517 mm at 0.517 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the polar cap inside a 35.8 mm circle, 15 mm tall, fits D40 at full size

## Printing it on FT-1

The shell does not fit FT-1 at full size. Print the polar cap as a full-size section (`print/pole-cap-36mm.stl`) and the lattice coupon (`print/lattice-coupon.stl`) at full scale.

## Regulatory route

- Regulator: FDA 510(k) K171966 (2018-03-27); K202568 (2021-12-20)

## Lattice (representative unit cell)

The outer envelope above is the reconstruction; the porous structure is represented by one parametric unit cell, solved so its computed porosity and pore size match the sourced values (method in `../_lib/medlib.py`). It is a stand-in with the right numbers, not a copy of the maker's lattice.

![lattice](lattice.png)

- Cell type: **octet** (S3 describes a regular pyramidal/tetrahedral framework with roughly rectangular pores; octet is the closest truss cell (est.))
- Sourced pore um: 1004 (S3 Table 1)
- Sourced strut um: 648 (S3 Table 1)
- Sourced porosity pct: 76.4 (S3 Table 1)
- Sourced porous layer mm: 1.468 (S3 Table 2)
- Modeled: cell 2.64 x 2.64 x 2.64 mm, strut 0.382 mm (cell size from the sourced pore size, strut diameter from the sourced porosity)
- Computed on the model: porosity 79.3 %, pore size 1000 um (mean local thickness), largest sphere 1447 um, mean void intercept 1378 um
- FT-1 coupon `print/lattice-coupon.stl` (in the release zip): [10.0, 10.0, 6.35] mm, fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall); smallest wall 0.382 mm full size: near FT-1's resolution (< 0.4 mm, est.)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/pole-cap-36mm.stl` ([preview](print/pole-cap-36mm.png)) | 35.7 x 35.7 x 14.9 | D40 | the polar cap at full size, inside a 35.7 mm circle and 14.9 mm tall: the dome's porous outer layer on the dense wall, the apical hole and the edges of the nearest screw holes |
