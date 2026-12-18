# 4WEB Medical ankle truss (cuboidal, 3 x 3 x 2 cell cubic truss with nail channel, AM Ti-6Al-4V): reconstruction

A spacer in salvage ankle fusion: it fills the void between the tibia and the calcaneus around the fusion nail, holds bone graft in its open cells and carries load while the bones fuse.

Catalog row `4web-medical-ankle-truss-system` in [`../catalog.md`](../catalog.md). Process additive manufacturing (process not named), material Ti-6Al-4V. **Fidelity D**: the sources give no dimensions; the envelope is a typical size for this kind of implant and the shape a plausible one

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `4web-medical-ankle-truss-system.step`, `4web-medical-ankle-truss-system.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K230088 Ankle Truss System](https://www.accessdata.fda.gov/cdrh_docs/pdf23/K230088.pdf) (FDA, 2024-03-21) | US-gov public record | 510(k) summary: spherical or cuboidal open truss around an ankle fusion nail, Ti-6Al-4V |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A 3 x 3 x 2 grid of cylindrical struts with side-face diagonals (outer cells 12 mm, central column 16 mm), fused, with a 12 mm central channel for the nail that clears every strut by at least 1 mm.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `cell` | 12 mm | est.: edge of the outer truss cells | +-3 |
| `cell_mid` | 16 mm | est.: width of the central column of cells, wide enough that the nail channel clears its struts | +-3 |
| `nx` | 3 count | est.: cells across | exact |
| `nz` | 2 count | est.: cells in height | exact |
| `strut` | 1.8 mm | est.: strut diameter (not published) | +-0.6 |
| `channel` | 12 mm | est.: central channel for a TTC nail of about 10-12 mm (S1 names the nails, not their size) | +-2 |

## What the evidence pins down

- a spherical or cuboidal open truss, patient matched, around an ankle fusion nail (S1)

## Still guessed

- all dimensions, the cell type, the block size and the channel size
- **Plausible, not from evidence:** cubic cell with side diagonals
- **Plausible, not from evidence:** cell and strut size
- **Plausible, not from evidence:** wider central cells around a round 12 mm nail channel

## Model and FT-1

- Bounding box 41.8 × 41.8 × 25.8 mm, volume 4.1 cm³ (18.2 g in Ti-6Al-4V by handbook density; 11.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.581x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.426 (up axis z, height 25.8 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.581 (up axis z, height 25.8 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.359 (up axis x, height 41.8 mm)
- Fine features: none flagged
- Full-size section that fits: The bottom 11 mm of the truss (about 42 x 42 mm), printed flat at full size on T3.

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.58x, on D40 (39.8 mm, 15 mm tall). For a full-size piece, print `print/lower-truss-layer-11mm.stl` (the bottom 11 mm of the truss, with the nail channel), flat on T3.

## Regulatory route

- Regulator: FDA 510(k) K230088 (2024-03-21)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/lower-truss-layer-11mm.stl` ([preview](print/lower-truss-layer-11mm.png)) | 41.8 x 41.8 x 10.8 | T3 | the bottom 10.9 mm of the truss cage at full size: struts and nodes cut open at the top face |
