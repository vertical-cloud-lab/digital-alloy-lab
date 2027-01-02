# 4WEB ASTS anterior truss cage, 21 x 32 mm, 8 mm anterior height, 6 deg (AM Ti-6Al-4V): reconstruction

Stand-alone anterior lumbar interbody cage placed from the front into the disc space; the open truss carries load and holds bone graft while the vertebrae fuse.

Catalog row `4web-anterior-spine-truss-system-asts` in [`../catalog.md`](../catalog.md). Process 4WEB additive manufacturing process (powder bed type not stated), material Ti-6Al-4V. **Fidelity B**: the 21 x 32 mm footprint and the 8 / 10.5 / 5.9 mm anterior / center / posterior heights are stated (S2); the strut layout and strut diameter are estimated.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `4web-anterior-spine-truss-system-asts.step`, `4web-anterior-spine-truss-system-asts.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [ASTS-SA 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf23/K233966.pdf) (US FDA, 2024-04-22) | US-gov public record | 510(k) summary: Ti-6Al-4V, additive manufacturing |
| S2 | [Anterior Spine Truss System brochure (technique and size tables)](https://thespinemarketgroup.com/wp-content/uploads/2021/02/Truss-Anterior.Brochure-4WEB.pdf) (4WEB Medical, 2021) | copyrighted, cited only | brochure size table: footprint, heights, lordosis, graft volume |
| S3 | [Anterior Spine Truss System (STS) 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf17/K170851.pdf) (US FDA, 2017-08-07) | US-gov public record | 510(k) summary |
| S4 | [Bone Mineralization and Spinal Fusion Evaluation of a Truss-based Interbody Fusion Device: Ovine FEA with In Vivo Outcomes](https://doi.org/10.1097/brs.0000000000004256) (Kiapour A et al., Spine, 2022) | copyrighted, cited only | ovine study: strut diameters 0.75-1.5 mm |
| S5 | [Prospective randomized study of an anterior truss interbody device with homologous bone or bone marrow aspirate](https://doi.org/10.14444/7141) (Chatterjee B et al., Int J Spine Surg, 2020) | copyrighted, cited only | 42 patients, 12 months |
| S6 | [openFDA 510(k) database record for K170851 (decision date, applicant, product code)](https://api.fda.gov/device/510k.json?search=k_number:%22K170851%22) (US FDA, 2026-12) | US-gov public record | decision date and applicant |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Rounded-rectangle outline cut by a domed height profile in y; a thin solid rim at each endplate; cylinders between perimeter nodes (posts, rim struts, zigzag diagonals) and cross braces over the graft volume.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 32 mm | S2 brochure (stated; ASTS SM) | exact |
| `W` | 21 mm | S2 brochure (stated) | exact |
| `h_ant` | 8 mm | S2 brochure (stated anterior height) | exact |
| `h_mid` | 10.5 mm | S2 brochure (stated center height) | exact |
| `h_post` | 5.9 mm | S2 brochure (stated posterior height) | exact |
| `lordosis` | 6 deg | S2 brochure (stated) | exact |
| `strut_d` | 1.1 mm | est.: midpoint of the 0.75-1.5 mm strut range of the S4 ovine study; production strut not published | +-0.3 |
| `rim_w` | 1.2 mm | est.: thin solid endplate rim | +-0.4 |
| `rim_t` | 0.8 mm | est. | +-0.3 |
| `corner_r` | 4 mm | est. | +-1.5 |
| `spacing` | 9 mm | est.: node spacing of the perimeter truss | +-2 |

## What the evidence pins down

- 32 x 21 mm footprint
- anterior 8, center 10.5, posterior 5.9 mm heights, 6 deg lordosis (S2)

## Still guessed

- strut diameter and layout
- rim width
- whether the bottom face is domed like the top
- **Plausible, not from evidence:** perimeter posts, zigzag diagonals and front-to-back cross braces (the real truss topology is not public)
- **Plausible, not from evidence:** thin solid endplate rims
- **Plausible, not from evidence:** biconvex dome of both faces (the stated center height is above both end heights)

## Model and FT-1

- Bounding box 32.0 × 21.0 × 10.6 mm, volume 0.6 cm³ (2.7 g in Ti-6Al-4V by handbook density; 1.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.04 (up axis z, height 10.58 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.01 (up axis z, height 10.58 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.617 (up axis y, height 21.0 mm)
- Fine features: none flagged
- Full-size section that fits: Full part fits FT-1; print whole.

## Printing it on FT-1

Fits FT-1 at full size (32 x 21 mm, about 10.5 mm tall). Strut diameter near 1.1 mm is near the printer's limit; print flat on the T3 plate and check strut bridging.

## Regulatory route

- Regulator: FDA 510(k) K170851 (2017-08); K200002 (2020-05); K233966 (2024-04)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/whole-part.stl` ([preview](print/whole-part.png)) | 32 x 21 x 10.6 | T3 | the whole truss cage at full size: open struts between two endplate rims |
