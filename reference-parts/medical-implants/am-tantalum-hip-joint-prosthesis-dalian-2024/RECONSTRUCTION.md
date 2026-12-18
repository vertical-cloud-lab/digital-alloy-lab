# Additively manufactured porous tantalum acetabular cup, 50 mm (SLM, Dalian 2024): reconstruction

A porous tantalum acetabular cup for a total hip: press-fit into the acetabulum, bone grows into its porous wall, and it carries the liner for the femoral head.

Catalog row `am-tantalum-hip-joint-prosthesis-dalian-2024` in [`../catalog.md`](../catalog.md). Process SLM (LPBF), 30 um layers, material Ta. **Fidelity D**: only the process parameters are stated (S1); the cup envelope is typical of the class

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `am-tantalum-hip-joint-prosthesis-dalian-2024.step`, `am-tantalum-hip-joint-prosthesis-dalian-2024.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Design, fabrication and clinical characterization of additively manufactured tantalum hip joint prosthesis](https://academic.oup.com/rb/article/doi/10.1093/rb/rbae057/7687072) (Regenerative Biomaterials (Zhao et al.), 2024-06-03) | copyrighted, cited only | pure tantalum powder 15-53 um, SLM 30 um layers, 65 um hatch, 260 W; porous cup |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Typical hemispherical cup (estimates); the process settings come from S1.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 50 mm | est.: typical adult cup; the paper does not give the cup dimensions | +-8 |
| `wall` | 5 mm | est.: porous tantalum cups are typically 4-6 mm | +-1.5 |
| `n_holes` | 2 count | est.: two screw holes | +-1 |
| `layer_um` | 30 um | S1 (stated SLM layer thickness) | exact |
| `hole_d` | 6.9 mm | est.: clearance for 6.5 mm bone screws | +-0.3 |
| `apex_hole_d` | 6 mm | est.: apical hole for the introducer, typical of the cup family | +-1.5 |
| `rim_band` | 5 mm | est.: liner taper seat at the rim | +-2 |
| `rim_taper` | 9 deg | est.: liner taper half-angle | +-3 |
| `n_scallops` | 0 count | est.: none modeled | +-4 |

## What the evidence pins down

- pure Ta powder, SLM 30 um layers, 65 um hatch, 260 W (S1)

## Still guessed

- every dimension
- pore size
- **Plausible, not from evidence:** 50 mm OD, 5 mm wall, two holes

## Model and FT-1

- Bounding box 50.0 × 50.0 × 24.8 mm, volume 15.2 cm³ (252.3 g in Ta by handbook density; 40.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.604x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.443 (up axis z, height 24.82 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.604 (up axis z, height 24.82 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.416 (up axis z, height 24.82 mm)
- Fine features: smallest channel/hole 0.604 mm at 0.604 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the polar cap inside a 35.8 mm circle, 15 mm tall, fits D40 at full size

## Printing it on FT-1

The cup does not fit FT-1 at full size. Print the polar cap as a full-size section (`print/pole-cap-36mm.stl`). Print in a stand-in metal or resin; tantalum is not available on FT-1.

## Regulatory route

- Regulator: none stated (ethics approval ChiCTR-ONC-17012274)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/pole-cap-36mm.stl` ([preview](print/pole-cap-36mm.png)) | 35.7 x 35.7 x 14.9 | D40 | the polar cap at full size, inside a 35.7 mm circle and 14.9 mm tall: the dome's porous outer layer on the dense wall, the apical hole and the edges of the nearest screw holes |
