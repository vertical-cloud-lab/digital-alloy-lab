# Anatomics / CSIRO titanium sternum and rib cage, 2015 (perforated sternal core, four rib rods): reconstruction

Replaces the breastbone and part of the rib cage after chest-wall sarcoma resection: the rigid core takes the sternum's place and the flexible rods are fixed to the remaining ribs.

Catalog row `anatomics-csiro-titanium-sternum-and-rib-cage-2015` in [`../catalog.md`](../catalog.md). Process EBM (electron beam melting; Arcam reported), material Ti-6Al-4V. **Fidelity D**: the sources give no dimensions; the envelope is a typical size for this kind of implant and the shape a plausible one

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `anatomics-csiro-titanium-sternum-and-rib-cage-2015.step`, `anatomics-csiro-titanium-sternum-and-rib-cage-2015.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Sternum and ribs (CSIRO Lab 22 project page)](https://www.csiro.au/en/research/health-medical/biomedical/sternum-and-ribs) (CSIRO, 2015) | copyrighted, cited only | project page: rigid sternal core with semi-flexible titanium rods as ribs, EBM |
| S2 | [Engineers create a titanium rib cage worthy of Wolverine](https://www.npr.org/sections/health-shots/2015/09/15/440361621/engineers-create-a-titanium-rib-cage-worthy-of-wolverine) (NPR, 2015-09-15) | copyrighted, cited only | press: four ribs (est.), Arcam |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Perforated plate with four rods built from cylinders and spheres along curved paths, fused.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `plate_L` | 150 mm | est.: sternal core length (adult sternum 150-190 mm) | +-20 |
| `plate_w` | 45 mm | est.: sternal core width | +-8 |
| `plate_t` | 3 mm | est.: plate thickness | +-1 |
| `rod_d` | 4 mm | est.: semi-flexible rod diameter | +-1 |
| `reach` | 120 mm | est.: rib rod reach to each side | +-20 |
| `depth` | 90 mm | est.: rib rod curve back (depth) | +-20 |
| `n_ribs` | 4 count | S2 press (est.): four ribs, two per side | +-1 |

## What the evidence pins down

- rigid sternal core with semi-flexible rods as ribs, EBM (S1)
- four ribs (press, est.)

## Still guessed

- everything dimensional; material grade not stated (Ti-6Al-4V assumed)
- **Plausible, not from evidence:** plate and rod sizes
- **Plausible, not from evidence:** rod curvature and attachment
- **Plausible, not from evidence:** perforations
- **Plausible, not from evidence:** the whole shape

## Model and FT-1

- Bounding box 284.3 × 150.0 × 92.4 mm, volume 26.7 cm³ (118.1 g in Ti-6Al-4V by handbook density; 71.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.124x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.119 (up axis z, height 92.36 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.124 (up axis z, height 92.36 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0732 (up axis y, height 150.0 mm)
- Fine features: smallest wall 0.372 mm at 0.124 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.372 mm at 0.124 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: The lower 60 mm of the plate with the first 40 mm of two rods, flat.

## Printing it on FT-1

About 284 x 150 x 92 mm: far too big for FT-1; print at 0.12 scale or the plate end with 40 mm of two rods, flat.

## Regulatory route

- Regulator: custom-made device (Spain)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/plate-middle-108mm.stl` ([preview](print/plate-middle-108mm.png)) | 47 x 108 x 4.1 | T3 | the middle 108 mm of the sternal body at full size, with the roots of the rib rods cut flat |
