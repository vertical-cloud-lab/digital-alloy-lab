# LimaCorporate Delta TT acetabular cup, 58 mm (EBM Ti-6Al-4V, K112898): reconstruction

The cementless acetabular component of a total hip: it is pressed into the reamed acetabulum, held by bone ingrowth into its porous surface and optional screws, and carries the liner that the femoral head articulates in.

Catalog row `limacorporate-delta-tt-acetabular-cup` in [`../catalog.md`](../catalog.md). Process EBM, material Ti-6Al-4V. **Fidelity B**: OD, overall, solid and lattice wall thicknesses and the hole count are stated (S1, S2); hole positions, liner seat are plausible

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `limacorporate-delta-tt-acetabular-cup.step`, `limacorporate-delta-tt-acetabular-cup.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K112898, Delta TT Cups, Delta TT Liners, Bone Screws](https://www.accessdata.fda.gov/cdrh_docs/pdf11/K112898.pdf) (US FDA (510(k) summary), 2012-12-21) | US-gov public record | Ti-6Al-4V, one polar threaded hole and three lateral holes, 6.5 mm screws, EBM |
| S2 | [Comparative analysis of current 3D printed acetabular titanium implants](https://doi.org/10.1186/s41205-019-0052-0) (Dall'Ava L, Hothi H, Henckel J, Di Laura A, Shearing P, Hart A; 3D Printing in Medicine 5:15, 2019) | CC BY 4.0 | 58 mm cup: wall 5.973 mm, solid 4.626 mm, lattice 1.347 mm; porosity 72.3 %, pore 0.841 mm, strut 472 um |
| S3 | [510(k) summary K141395, Delta TT Acetabular System (new sizes)](https://www.accessdata.fda.gov/cdrh_docs/pdf14/K141395.pdf) (US FDA (510(k) summary), 2014-06-30) | US-gov public record | size range 44-64 mm |
| S4 | [The 10-year Follow-up of the Delta-TT Trial (NCT06864897)](https://clinicaltrials.gov/study/NCT06864897) (ClinicalTrials.gov, 2025) | public record | Registered 10-year RSA follow-up |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Hemispherical shell from the stated 58 mm OD and 5.973 mm wall (S2); polar hole plus three lateral radial holes (S1) at estimated positions.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 58 mm | S2 (stated: the 58 mm cup measured) | +-0.1 |
| `wall` | 5.973 mm | S2 Table 2 (overall wall, solid + lattice) | +-0.3 |
| `dense_wall` | 4.626 mm | S2 Table 2 (solid wall) | +-0.3 |
| `porous_layer` | 1.347 mm | S2 Table 2 (lattice thickness) | +-0.1 |
| `hole_d` | 6.9 mm | est.: clearance for 6.5 mm bone screws | +-0.3 |
| `apex_hole_d` | 6.5 mm | S1 (one polar threaded hole; diameter est. from the 6.5 mm screw size) | +-1 |
| `rim_band` | 5 mm | est.: liner taper seat at the rim | +-2 |
| `rim_taper` | 9 deg | est.: liner taper half-angle | +-3 |
| `n_scallops` | 0 count | est.: none modeled | +-4 |

## What the evidence pins down

- 58 mm OD, 5.97 mm wall = 4.63 solid + 1.35 lattice (S2)
- one polar and three lateral threaded holes (S1)
- 72 % porosity, 0.84 mm pores (S2)

## Still guessed

- hole positions
- liner locking geometry
- **Plausible, not from evidence:** lateral hole positions (38 deg from the pole, 120 deg apart)
- **Plausible, not from evidence:** liner taper band
- **Plausible, not from evidence:** the porous layer is drawn solid in the envelope

## Model and FT-1

- Bounding box 58.0 × 58.0 × 28.8 mm, volume 24.4 cm³ (107.9 g in Ti-6Al-4V by handbook density; 65.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.52x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.382 (up axis z, height 28.82 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.52 (up axis z, height 28.82 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.359 (up axis z, height 28.82 mm)
- Fine features: smallest wall 0.245 mm at 0.52 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.437 mm at 0.52 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the polar cap inside a 35.8 mm circle, 15 mm tall, fits D40 at full size

## Printing it on FT-1

The shell does not fit FT-1 at full size. Print the polar cap as a full-size section (`print/pole-cap-36mm.stl`) and the lattice coupon (`print/lattice-coupon.stl`) at full scale.

## Regulatory route

- Regulator: FDA 510(k) K112898 (2012-12-21); K141395 (2014-06-30)

## Lattice (representative unit cell)

The outer envelope above is the reconstruction; the porous structure is represented by one parametric unit cell, solved so its computed porosity and pore size match the sourced values (method in `../_lib/medlib.py`). It is a stand-in with the right numbers, not a copy of the maker's lattice.

![lattice](lattice.png)

- Cell type: **hexagonal** (S2 describes regular hexagon-like unit cells)
- Sourced pore um: 841 (S2 Table 1)
- Sourced strut um: 472 (S2 Table 1)
- Sourced porosity pct: 72.3 (S2 Table 1)
- Sourced porous layer mm: 1.347 (S2 Table 2)
- Modeled: cell 1.3 x 2.25 x 1.3 mm, strut 0.438 mm (cell size from the sourced pore size, strut diameter from the sourced porosity)
- Computed on the model: porosity 70.9 %, pore size 841 um (mean local thickness), largest sphere 1066 um, mean void intercept 867 um
- FT-1 coupon `print/lattice-coupon.stl` (in the release zip): [10.0, 10.0, 5.97] mm, fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall); none flagged

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/pole-cap-36mm.stl` ([preview](print/pole-cap-36mm.png)) | 35.7 x 35.7 x 14.3 | D40 | the polar cap at full size, inside a 35.7 mm circle and 14.9 mm tall: the dome's porous outer layer on the dense wall, the apical hole and the edges of the nearest screw holes |
