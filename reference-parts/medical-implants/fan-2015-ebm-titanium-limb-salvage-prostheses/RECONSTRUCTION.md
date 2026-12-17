# Fan 2015 EBM titanium pelvic prosthesis (generic cup with iliac, ischial and pubic flanges): reconstruction

Replaces the resected hemipelvis and hip socket after sarcoma resection; the flanges are screwed to the remaining ilium, ischium, pubis or sacrum and a liner and femoral head sit in the cup.

Catalog row `fan-2015-ebm-titanium-limb-salvage-prostheses` in [`../catalog.md`](../catalog.md). Process EBM (Arcam EBM S12), material Ti-6Al-4V. **Fidelity D**: the sources give no dimensions; the envelope is a typical size for this kind of implant and the shape a plausible one

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `fan-2015-ebm-titanium-limb-salvage-prostheses.step`, `fan-2015-ebm-titanium-limb-salvage-prostheses.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Implantation of customized 3-D printed titanium prosthesis in limb salvage surgery: a case series and review of the literature](https://pmc.ncbi.nlm.nih.gov/articles/PMC4632365/) (World J Surg Oncol (Fan et al.), 2015-11-04) | copyrighted, cited only | case series: Ti-6Al-4V powder, Arcam EBM S12, custom prostheses screwed to bone |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Hemispherical cup from medlib.acetabular_shell plus three flat screw-hole flanges tilted from the rim.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 52 mm | est.: acetabular cup outer diameter for an adult | +-4 |
| `wall` | 4 mm | est. | +-1 |
| `fl_t` | 4 mm | est.: flange thickness | +-1 |
| `hole_d` | 5 mm | est.: screw hole for 4.5-5.0 mm screws | +-1 |
| `il_len` | 55 mm | est.: iliac flange length | +-15 |
| `il_w` | 32 mm | est.: iliac flange width | +-8 |
| `is_len` | 38 mm | est.: ischial flange length | +-10 |
| `pu_len` | 28 mm | est.: pubic flange length | +-8 |

## What the evidence pins down

- Ti-6Al-4V powder, Arcam EBM S12, custom prostheses fixed with screws (S1)

## Still guessed

- all dimensions and flange layout; the clavicle and scapula cases are not drawn; porous contact areas not modeled
- **Plausible, not from evidence:** cup size
- **Plausible, not from evidence:** three flanges and their directions, sizes and holes
- **Plausible, not from evidence:** the whole pelvic shape (case figures only)

## Model and FT-1

- Bounding box 76.0 × 132.0 × 27.9 mm, volume 25.4 cm³ (112.6 g in Ti-6Al-4V by handbook density; 67.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.395x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.395 (up axis z, height 27.88 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.269 (up axis z, height 27.88 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.157 (up axis x, height 76.0 mm)
- Fine features: none flagged
- Full-size section that fits: the polar cap inside a 35.7 mm circle, 14.9 mm tall, fits D40 at full size

## Printing it on FT-1

About 52 mm cup plus flanges, larger than FT-1: print the polar cap at full size (`print/pole-cap-36mm.stl`), or the whole part at about 0.3 scale.

## Regulatory route

- Regulator: custom, ethics-approved case series

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/pole-cap-36mm.stl` ([preview](print/pole-cap-36mm.png)) | 35.7 x 35.7 x 13.1 | D40 | the polar cap at full size, inside a 35.7 mm circle and 14.9 mm tall: the dome's porous outer layer on the dense wall, the apical hole and the edges of the nearest screw holes |
