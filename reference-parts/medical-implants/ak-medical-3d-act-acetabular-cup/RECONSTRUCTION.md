# AK Medical 3D ACT acetabular cup, 58 mm (EBM titanium alloy): reconstruction

The cementless acetabular component of a total hip: it is pressed into the reamed acetabulum, held by bone ingrowth into its porous surface and optional screws, and carries the liner that the femoral head articulates in.

Catalog row `ak-medical-3d-act-acetabular-cup` in [`../catalog.md`](../catalog.md). Process EBM, material Ti-6Al-4V. **Fidelity D**: only the size range and porous layer are stated (S1); the 58 mm size, wall and holes are estimates

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `ak-medical-3d-act-acetabular-cup.step`, `ak-medical-3d-act-acetabular-cup.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [A new 3D printing porous trabecular titanium metal acetabular cup for primary total hip arthroplasty: a minimum 2-year follow-up of 92 consecutive patients](https://doi.org/10.1186/s13018-020-01913-1) (Geng X, Li Y, Li F, Wang X, Zhang K, Liu Z, Tian H; J Orthop Surg Res 15:383, 2020) | CC BY 4.0 | sizes 40-70 mm in 2 mm steps, 1.5 mm porous layer, pores 600-800 um, EBM |
| S2 | [AK Medical Holdings Limited Obtains the Certification for Acetabular Component of Hip Prosthesis Class III](https://marketscreener.com/quote/stock/AK-MEDICAL-HOLDINGS-LIMIT-45567288/news/AK-Medical-Holdings-Limited-Obtains-the-Certification-for-Acetabular-Component-of-Hip-Prosthesis-Cla-45523042) (MarketScreener (company announcement), 2023-12) | copyrighted, cited only | certification |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Hemispherical cup at the middle of the stated size range; the 1.5 mm porous layer sits on a solid wall (estimate).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 58 mm | est.: middle of S1's 40-70 mm range (16 sizes, 2 mm steps) | +-12 |
| `wall` | 5.5 mm | est.: 1.5 mm porous layer (S1) over a solid wall like the other EBM cups (4.6-4.9 mm) | +-1 |
| `porous_layer` | 1.5 mm | S1 (stated porous layer thickness) | +-0.2 |
| `n_holes` | 3 count | est.: three-hole variant | +-2 |
| `hole_d` | 6.9 mm | est.: clearance for 6.5 mm bone screws | +-0.3 |
| `apex_hole_d` | 6 mm | est.: apical hole for the introducer, typical of the cup family | +-1.5 |
| `rim_band` | 5 mm | est.: liner taper seat at the rim | +-2 |
| `rim_taper` | 9 deg | est.: liner taper half-angle | +-3 |
| `n_scallops` | 0 count | est.: none modeled | +-4 |

## What the evidence pins down

- 40-70 mm size range, 1.5 mm porous layer, 600-800 um pores (S1)

## Still guessed

- wall, hole layout, alloy grade
- **Plausible, not from evidence:** 58 mm OD (mid of the range), 5.5 mm wall, three holes
- **Plausible, not from evidence:** liner taper band

## Model and FT-1

- Bounding box 58.0 × 58.0 × 28.8 mm, volume 22.8 cm³ (101.2 g in Ti-6Al-4V by handbook density; 61.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.52x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.381 (up axis z, height 28.84 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.52 (up axis z, height 28.84 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.359 (up axis z, height 28.84 mm)
- Fine features: smallest wall 0.3 mm full size: near FT-1's resolution (< 0.4 mm, est.); smallest wall 0.156 mm at 0.52 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.6 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.312 mm at 0.52 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the polar cap inside a 35.8 mm circle, 15 mm tall, fits D40 at full size

## Printing it on FT-1

The shell does not fit FT-1 at full size. Print the polar cap as a full-size section (`print/pole-cap-36mm.stl`) and the lattice coupon (`print/lattice-coupon.stl`) at full scale.

## Regulatory route

- Regulator: NMPA Class III

## Lattice (representative unit cell)

The outer envelope above is the reconstruction; the porous structure is represented by one parametric unit cell, solved so its computed porosity and pore size match the sourced values (method in `../_lib/medlib.py`). It is a stand-in with the right numbers, not a copy of the maker's lattice.

![lattice](lattice.png)

- Cell type: **voronoi** (S1: trabecular (irregular) structure; a periodic Voronoi foam stands in)
- Sourced pore um: 700 (S1 (600-800 um, midpoint, est.))
- Sourced porosity pct: 80 (S1 (about 80 %))
- Sourced porous layer mm: 1.5 (S1)
- Modeled: cell 2.44 x 2.44 x 2.44 mm, strut 0.291 mm (cell size from the sourced pore size, strut diameter from the sourced porosity)
- Computed on the model: porosity 79.9 %, pore size 697 um (mean local thickness), largest sphere 1199 um, mean void intercept 1216 um
- FT-1 coupon `print/lattice-coupon.stl` (in the release zip): [10.0, 10.0, 5.5] mm, fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall); smallest wall 0.291 mm full size: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.697 mm full size: near FT-1's resolution (< 0.8 mm, est.)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/pole-cap-36mm.stl` ([preview](print/pole-cap-36mm.png)) | 35.7 x 35.7 x 13.6 | D40 | the polar cap at full size, inside a 35.7 mm circle and 14.9 mm tall: the dome's porous outer layer on the dense wall, the apical hole and the edges of the nearest screw holes |
