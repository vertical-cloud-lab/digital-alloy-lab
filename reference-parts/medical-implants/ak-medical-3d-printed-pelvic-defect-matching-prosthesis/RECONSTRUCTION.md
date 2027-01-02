# AK Medical metal 3D printed pelvic defect matching prosthesis, typical periacetabular case with a 52 mm cup (titanium alloy, NMPA Class III): reconstruction

Replaces the resected acetabulum and supra-acetabular bone after a pelvic tumor resection or in a severe revision: fixed to the remaining ilium and pubis with screws, it carries the hip's liner and femoral head.

Catalog row `ak-medical-3d-printed-pelvic-defect-matching-prosthesis` in [`../catalog.md`](../catalog.md). Process metal 3D printing (S1; process not named), material Ti-6Al-4V. **Fidelity D**: the implant is patient matched and no dimensions are published (S1); this is a typical periacetabular reconstruction of its class

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `ak-medical-3d-printed-pelvic-defect-matching-prosthesis.step`, `ak-medical-3d-printed-pelvic-defect-matching-prosthesis.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Voluntary announcement: certification by NMPA (metal 3D printing pelvic defect matching prosthesis)](https://www1.hkexnews.hk/listedco/listconews/sehk/2024/0206/2024020600525.pdf) (AK Medical Holdings Limited (HKEX filing), 2024-02-06) | copyrighted, cited only | NMPA Class III registration of a metal 3D printed, patient-matched titanium alloy prosthesis for pelvic defects (2020), extended to acetabular-side products (2024); no dimensions |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

medlib.acetabular_shell cup; a body lofted from an ellipse over the cup to a thinner, wider ellipse at the iliac cut; a flat iliac flange with a rounded end and five screw holes on the body's lateral face; a cylindrical pubic peg; long screw holes through the cut face and two dome holes. The cup's cavity, its taper band and the space above it are cut last, so nothing intrudes into the liner seat (plain CadQuery).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `cup_od` | 52 mm | est.: cup outer diameter for an adult (patient specific) | +-6 |
| `cup_wall` | 4 mm | est.: cup wall | +-1 |
| `rim_band` | 5 mm | est.: liner taper seat at the rim | +-2 |
| `rim_taper` | 9 deg | est.: liner taper half-angle | +-3 |
| `body_len` | 65 mm | est.: from the cup's center up to the iliac cut (the resected supra-acetabular bone) | +-20 |
| `body_base_a` | 20 mm | est.: body semi-width (anterior-posterior) over the cup | +-5 |
| `body_base_b` | 13 mm | est.: body semi-depth (medial-lateral) over the cup | +-4 |
| `body_top_a` | 24 mm | est.: semi-width of the iliac cut face | +-6 |
| `body_top_b` | 8 mm | est.: semi-depth of the iliac cut face (the ilium is thin) | +-3 |
| `ilium_screw_d` | 6.5 mm | est.: two long screws from the cut face into the remaining ilium | +-1 |
| `flange_len` | 35 mm | est.: iliac flange length above the cut | +-10 |
| `flange_w` | 30 mm | est.: iliac flange width | +-8 |
| `flange_t` | 3 mm | est.: iliac flange thickness | +-1 |
| `flange_hole_d` | 4.5 mm | est.: flange screws, 3.5-4.5 mm class | +-0.5 |
| `pubic_peg_d` | 14 mm | est.: pubic peg diameter | +-4 |
| `pubic_peg_len` | 25 mm | est.: pubic peg length beyond the cup | +-8 |
| `dome_hole_d` | 6.5 mm | est.: two dome screw holes | +-0.5 |

## What the evidence pins down

- metal 3D printed titanium alloy, patient matched, for pelvic and acetabular defects (S1)

## Still guessed

- every dimension and the resection's shape (patient specific)
- screw count and trajectories
- the porous surfaces (not described)
- **Plausible, not from evidence:** a 52 mm cup with a liner taper seat
- **Plausible, not from evidence:** a solid body 65 mm from the cup's center to a flat iliac cut face, with two 6.5 mm screws into the remaining ilium
- **Plausible, not from evidence:** an iliac flange 30 mm wide on the outer table with five screw holes
- **Plausible, not from evidence:** a 14 mm pubic peg
- **Plausible, not from evidence:** two dome screw holes
- **Plausible, not from evidence:** porous bone faces drawn solid
- **Plausible, not from evidence:** the alloy is taken as Ti-6Al-4V (S1 says titanium alloy)

## Model and FT-1

- Bounding box 56.1 × 145.6 × 26.0 mm, volume 50.6 cm³ (224.3 g in Ti-6Al-4V by handbook density; 135.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.423x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.423 (up axis z, height 26.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.245 (up axis x, height 56.1 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.142 (up axis x, height 56.1 mm)
- Fine features: none flagged
- Full-size section that fits: the iliac flange above the cut face (about 30 x 35 mm, 3 mm thick) fits T3 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.42x, on T3 (112 x 51 mm, 11 mm tall). A full-size piece worth printing is the iliac flange cut off just above the body (30 mm wide, 3 mm thick), laid flat on T3; the cup and body need a scaled print.

## Regulatory route

- Regulator: NMPA (China) Class III, 2020-03-30; change 2024-01-24

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/iliac-flange.stl` ([preview](print/iliac-flange.png)) | 30 x 34.2 x 3 | T3 | the iliac flange at full size, cut off where it leaves the body and laid flat: a 3 mm plate with its screw holes |
| `print/pole-cap-36mm.stl` ([preview](print/pole-cap-36mm.png)) | 35.7 x 35.7 x 13.1 | D40 | the polar cap at full size, inside a 35.7 mm circle and 14.9 mm tall: the dome's porous outer layer on the dense wall, the apical hole and the edges of the nearest screw holes |
