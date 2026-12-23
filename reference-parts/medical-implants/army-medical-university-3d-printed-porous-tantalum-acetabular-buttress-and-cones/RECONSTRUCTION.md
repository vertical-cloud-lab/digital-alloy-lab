# Army Medical University patient-matched porous tantalum acetabular buttress for a 56 mm cup (EBM Ta; estimated envelope): reconstruction

Rebuilds a massive superior acetabular defect in complex hip arthroplasty: screwed to the ilium, it supports the acetabular cup (cemented to its concave face) at the hip center, and bone grows into its porous tantalum.

Catalog row `army-medical-university-3d-printed-porous-tantalum-acetabular-buttress-and-cones` in [`../catalog.md`](../catalog.md). Process EBM (electron beam powder bed fusion, Sailong Y150), material Ta. **Fidelity D**: the buttress is patient-matched and S1 gives no dimensions; only the paired cup size, the screw count and the lattice ranges are stated, so the envelope is a plausible one

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `army-medical-university-3d-printed-porous-tantalum-acetabular-buttress-and-cones.step`, `army-medical-university-3d-printed-porous-tantalum-acetabular-buttress-and-cones.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [3D-printed porous tantalum for acetabular reconstruction in complex primary arthroplasty and revision of hip (Wang Z, Wang Z, Gu L, et al.)](https://doi.org/10.3389/fbioe.2025.1557882) (Frontiers in Bioengineering and Biotechnology 13:1557882, 2025-05-27) | CC BY 4.0 | EBM of Ta1 powder on a Sailong Y150; buttresses paired with 48, 56 and 60 mm cups; four or five screws into the ilium; cement between buttress and cup; pores 250-550 um and struts 250-450 um |
| S2 | [Application of three-dimensional-printed porous tantalum cones in total knee arthroplasty revision to reconstruct bone defects (Ao Y, Guo L, Chen H, et al.)](https://doi.org/10.3389/fbioe.2022.925339) (Frontiers in Bioengineering and Biotechnology 10:925339, 2022-09-05) | CC BY 4.0 | the same center's printed tantalum knee cones (75-80 % design porosity); not modeled |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

The part of a thick spherical shell (inner radius the cup radius plus a cement gap) on the superior side of the cup, inside a box that limits its span and height; five radial screw holes, spaced so neighbors keep at least 1.5 mm of metal at the inner surface (the build checks it).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `cup_od` | 56 mm | S1 (stated: one of the three cases used a 56 mm cup) | exact |
| `cement_gap` | 1 mm | est.: cement mantle between the buttress and the cup (S1 states cement, not its thickness) | +-0.5 |
| `thickness` | 15 mm | est.: radial thickness of the buttress (patient-matched) | +-8 |
| `span` | 70 mm | est.: span along the cup rim | +-20 |
| `depth_below_rim` | 26 mm | est.: how far the buttress reaches from the rim plane toward the dome | +-8 |
| `above_rim` | 4 mm | est.: how far it stands above the rim plane | +-4 |
| `y_cut` | 8 mm | est.: the buttress keeps the part of the shell more than 8 mm above the cup center (the superior side) | +-5 |
| `n_screws` | 5 count | S1 (stated: four or five screws) | +-1 |
| `hole_d` | 6.5 mm | est.: clearance for 6.5 mm cancellous screws | +-1 |

## What the evidence pins down

- 56 mm cup (S1)
- four or five screws into the ilium (S1)
- EBM tantalum on a Sailong Y150 (S1)
- pores 250-550 um and struts 250-450 um (S1)

## Still guessed

- the whole shape (patient-matched to each defect)
- screw positions and size
- the lattice cell type
- the knee cones (S2, not modeled)
- **Plausible, not from evidence:** a curved block 15 mm thick spanning 70 mm of the superior rim
- **Plausible, not from evidence:** inner face a sphere 1 mm larger than the 56 mm cup
- **Plausible, not from evidence:** five radial screw holes, at least 1.5 mm of metal between them (checked)
- **Plausible, not from evidence:** fully porous body drawn as a solid envelope

## Model and FT-1

- Bounding box 70.0 × 35.9 × 30.0 mm, volume 37.6 cm³ (623.9 g in Ta by handbook density; 100.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.494x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.367 (up axis z, height 30.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.494 (up axis z, height 30.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.287 (up axis z, height 30.0 mm)
- Fine features: smallest wall 0.35 mm full size: near FT-1's resolution (< 0.4 mm, est.); smallest wall 0.173 mm at 0.494 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.4 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.198 mm at 0.494 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the 11 mm slice of the buttress next to the rim plane (about 70 x 36 x 11 mm, three screw holes) fits T3 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.49x, on D40 (39.8 mm, 15 mm tall). Worth printing at full size: the 11 mm slice next to the cup rim, laid on its flat rim-side face, with three screw holes, plus the lattice coupon.

## Regulatory route

- Regulator: custom device under hospital ethics approval (China); no registration stated

## Lattice (representative unit cell)

The outer envelope above is the reconstruction; the porous structure is represented by one parametric unit cell, solved so its computed porosity and pore size match the sourced values (method in `../_lib/medlib.py`). It is a stand-in with the right numbers, not a copy of the maker's lattice.

![lattice](lattice.png)

- Cell type: **octet** (est.: S1 gives pore and strut ranges but no cell type; an octet truss (a strut lattice) stands in. At S1's mid-range pore and strut sizes it is about 50 % porous, below the 75-80 % design porosity S2 gives for the same center's cones)
- Sourced pore um: 400 (S1, middle of the 250-550 um design pore range)
- Sourced strut um: 350 (S1, middle of the 250-450 um design strut range)
- Modeled: cell 1.47 x 1.47 x 1.47 mm, strut 0.35 mm (cell size solved so the computed pore size matches the sourced one at the sourced strut size)
- Computed on the model: porosity 50.5 %, pore size 406 um (mean local thickness), largest sphere 664 um, mean void intercept 487 um
- FT-1 coupon `print/lattice-coupon.stl` (in the release zip): [8.0, 8.0, 4.0] mm, fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall); smallest wall 0.35 mm full size: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.406 mm full size: near FT-1's resolution (< 0.8 mm, est.)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/lower-slab-11mm.stl` ([preview](print/lower-slab-11mm.png)) | 70 x 33.3 x 10.8 | T3 | the buttress's lower 10.9 mm at full size, cut flat: its porous body and the screw holes through it |
