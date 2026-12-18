# Permedica JUMP System TRASER acetabular cup, 54 mm (SLM Ti-6Al-4V with a 1 mm lattice; estimated size): reconstruction

The cementless acetabular component of a total hip: it is press-fit 1 mm oversize into the reamed acetabulum, held by bone ingrowth into its 1 mm lattice and up to three screws, and carries the polyethylene liner.

Catalog row `permedica-jump-system-traser-acetabular-cup` in [`../catalog.md`](../catalog.md). Process LPBF (selective laser melting; lattice and shell in one build), material Ti-6Al-4V. **Fidelity D**: S1 describes the shape (flattened pole, three holes) and the lattice but gives no cup sizes, so the 54 mm envelope is a typical size

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `permedica-jump-system-traser-acetabular-cup.step`, `permedica-jump-system-traser-acetabular-cup.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Short- to Mid-Term Clinical and Radiological Results of Selective Laser Melting Highly Porous Titanium Cup in Primary Total Hip Arthroplasty (Familiari F, Barone A, et al.)](https://doi.org/10.3390/jcm13040969) (Journal of Clinical Medicine 13(4):969, 2024-02-08) | CC BY 4.0 | SLM Ti-6Al-4V, lattice and shell in one step; hemispherical with a flattened pole; three screw holes; 1 mm lattice; pore about 500 um, porosity about 70 %; 1 mm oversize for press fit |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

medlib.acetabular_shell with the 1 mm lattice (S1) on an estimated 3 mm solid shell, the pole flattened by a plane cut 1.2 mm up, three radial cluster holes (the build checks at least 1.5 mm of metal between neighbors at the inner surface), the apical hole, a tapered seat band and scallops. The lattice is drawn solid in the envelope; see the lattice section.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 54 mm | est.: a typical mid-range cup; S1 gives no size range | +-6 |
| `porous_layer` | 1 mm | S1 (stated: 1 mm lattice on the bone side) | +-0.2 |
| `dense_wall` | 3 mm | est.: solid shell under the lattice | +-1 |
| `pole_flat` | 1.2 mm | est.: depth of the polar flattening S1 describes | +-0.6 |
| `n_holes` | 3 count | S1 (stated: three screw holes) | exact |
| `hole_d` | 6.9 mm | est.: clearance for 6.5 mm cancellous screws | +-0.3 |
| `apex_hole_d` | 6 mm | est.: threaded apical hole for the impactor | +-1.5 |
| `rim_band` | 4.5 mm | est.: liner seat band at the rim | +-2 |
| `rim_taper` | 9 deg | est.: seat taper half-angle | +-3 |
| `n_scallops` | 12 count | est.: anti-rotation scallops for the liner | +-4 |

## What the evidence pins down

- flattened pole and three screw holes (S1)
- 1 mm lattice, pore about 500 um, porosity about 70 % (S1)
- SLM Ti-6Al-4V, lattice and shell built in one step (S1)

## Still guessed

- the size range and this size
- solid-shell thickness
- hole positions
- the depth of the polar flat
- liner locking geometry
- **Plausible, not from evidence:** 54 mm size
- **Plausible, not from evidence:** 3 mm solid shell under the 1 mm lattice
- **Plausible, not from evidence:** a 1.2 mm polar flat
- **Plausible, not from evidence:** three cluster holes with 8.4 mm of metal between neighbors at the inner surface
- **Plausible, not from evidence:** apical hole, liner seat band and 12 scallops

## Model and FT-1

- Bounding box 54.0 × 54.0 × 25.8 mm, volume 14.8 cm³ (65.4 g in Ti-6Al-4V by handbook density; 39.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.581x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.426 (up axis z, height 25.8 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.581 (up axis z, height 25.8 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.385 (up axis z, height 25.8 mm)
- Fine features: smallest wall 0.3 mm full size: near FT-1's resolution (< 0.4 mm, est.); smallest wall 0.174 mm at 0.581 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.5 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.291 mm at 0.581 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the polar cap inside a 35.8 mm circle (about 11 mm tall, with the flat and the apical hole) fits D40 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.58x, on D40 (39.8 mm, 15 mm tall). Worth printing at full size: the polar cap with the flat and the apical hole, laid rim side down, and the lattice coupon (the 1 mm Voronoi layer on a 3 mm solid disc, the cup wall at full scale).

## Regulatory route

- Regulator: EU market (Italy); CE certificate not checked

## Lattice (representative unit cell)

The outer envelope above is the reconstruction; the porous structure is represented by one parametric unit cell, solved so its computed porosity and pore size match the sourced values (method in `../_lib/medlib.py`). It is a stand-in with the right numbers, not a copy of the maker's lattice.

![lattice](lattice.png)

- Cell type: **voronoi** (S1 describes an irregular, cancellous-bone-like lattice; a periodic Voronoi foam stands in for it)
- Sourced pore um: 500 (S1 (stated, about 500 um))
- Sourced porosity pct: 70 (S1 (stated, about 70 %))
- Sourced porous layer mm: 1.0 (S1)
- Modeled: cell 1.94 x 1.94 x 1.94 mm, strut 0.297 mm (cell size from the sourced pore size, strut diameter from the sourced porosity)
- Computed on the model: porosity 70.1 %, pore size 500 um (mean local thickness), largest sphere 884 um, mean void intercept 851 um
- FT-1 coupon `print/lattice-coupon.stl` (in the release zip): [8.0, 8.0, 4.0] mm, fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall); smallest wall 0.297 mm full size: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.5 mm full size: near FT-1's resolution (< 0.8 mm, est.)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/pole-cap-36mm.stl` ([preview](print/pole-cap-36mm.png)) | 35.7 x 35.7 x 11.3 | D40 | the polar cap at full size, inside a 35.7 mm circle and 14.9 mm tall: the dome's porous outer layer on the dense wall, the apical hole and the edges of the nearest screw holes |
