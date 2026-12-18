# restor3d Kinos Axiom total ankle, X-Stem tibial implant 1834-0130, tall, size 3, 38 x 28 mm (AM Ti-6Al-4V): reconstruction

The tibial half of a fixed-bearing ankle replacement: the tray sits on the cut distal tibia, the X-stem is impacted into the bone above it, and a bearing insert mates with the talar implant below.

Catalog row `restor3d-kinos-axiom-total-ankle-tibial-implant` in [`../catalog.md`](../catalog.md). Process additive manufacturing (process not named), material Ti-6Al-4V. **Fidelity B**: restor3d's technique guide (S4) tabulates the size 3 implant's AP and ML lengths (38 x 28 mm); the tray thickness and the X-stem's height, span and arm thickness are est.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `restor3d-kinos-axiom-total-ankle-tibial-implant.step`, `restor3d-kinos-axiom-total-ankle-tibial-implant.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K232595 Kinos Axiom Total Ankle System](https://www.accessdata.fda.gov/cdrh_docs/pdf23/K232595.pdf) (FDA, 2023-11-28) | US-gov public record | 510(k) summary: Ti-6Al-4V F2924, additive manufacturing, modified stem |
| S2 | [510(k) summary K241482 Kinos Total Ankle System](https://www.accessdata.fda.gov/cdrh_docs/pdf24/K241482.pdf) (FDA, 2024-07-22) | US-gov public record | later clearance |
| S3 | [GUDID record 1834-0130: X-Stem Implant, Tall, Size 3, with Tidal Technology (Kinos Axiom Total Ankle Replacement, K232595)](https://api.fda.gov/device/udi.json?search=version_or_model_number:%221834-0130%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | the tibial implant's stem is an 'X-Stem', in standard and tall heights; modeled: size 3, tall |
| S4 | [Kinos Total Ankle, X-Stem Tall, surgical technique guide (ordering information: tibial implants)](https://www.restor3d.com/wp-content/uploads/2024/07/Kinos-X-Stem-Tall-Total-Ankle-Replacement-System-Surgical-Technique-Guide.pdf) (restor3d, 2024) | copyrighted, cited only | AP 38 mm and ML 28 mm for 1834-0130 (size 3) from the ordering table; stem prepared through the four corners and the center of the X-Stem drill plate, then X-Stem starter and finish broaches |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Trapezoidal plate (38 mm AP, 28 mm ML at the front) extruded to the tray thickness, with an X-shaped stem on the bone side (up): two tapered arms crossed at 90 degrees, toward the four corners, around a short round core.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `AP` | 38 mm | S4 ordering table, 1834-0130 (stated: AP length 38) | exact |
| `ML` | 28 mm | S4 ordering table, 1834-0130 (stated: ML length 28); taken as the anterior (widest) width | exact |
| `ML_post` | 24 mm | est.: posterior width (ankle trays narrow toward the back) | +-3 |
| `t` | 4 mm | est.: tray thickness | +-1 |
| `corner_r` | 5 mm | est.: corner radius | +-2 |
| `stem_h` | 14 mm | est.: height of the tall X-stem above the tray (S3, S4 give no mm) | +-4 |
| `span_root` | 20 mm | est.: tip-to-tip span of each arm of the X at the tray (S4: broached through the four corners of the drill plate) | +-4 |
| `span_tip` | 11 mm | est.: span of each arm at the top of the stem (tapered) | +-3 |
| `fin_t` | 3 mm | est.: arm thickness | +-1 |
| `core_d` | 6 mm | est.: round core at the center (S4: a center hole is drilled and broached) | +-2 |

## What the evidence pins down

- Ti-6Al-4V (ASTM F2924), additively manufactured, a modified tibial stem, cemented (S1)
- the stem is the 'X-Stem', in standard and tall heights; sizes 1-5 with long and extra-long trays (S3)
- size 3 footprint 38 mm AP by 28 mm ML; the stem is prepared through four corners and a center hole (S4)

## Still guessed

- tray thickness and posterior width
- the X-stem's height, span, arm thickness and orientation
- **Plausible, not from evidence:** trapezoidal tray narrowing toward the back
- **Plausible, not from evidence:** X-shaped stem: two crossed tapered arms on a round core
- **Plausible, not from evidence:** stem height, span and arm thickness
- **Plausible, not from evidence:** porous bone-contacting surface left out

## Model and FT-1

- Bounding box 28.0 × 38.0 × 18.0 mm, volume 5.2 cm³ (22.9 g in Ti-6Al-4V by handbook density; 13.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.833x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.611 (up axis z, height 18.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.833 (up axis z, height 18.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.536 (up axis x, height 27.99 mm)
- Fine features: none flagged
- Full-size section that fits: The tray with the root of the X-stem, cut 11 mm tall, printed flat with the stem up.

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.83x, on D40 (39.8 mm, 15 mm tall). For a full-size piece, print `print/tray-and-stem-root-11mm.stl` (the tray with the root of the stem, cut 11 mm tall), flat on its underside with the stem up.

## Regulatory route

- Regulator: FDA 510(k) K232595 (2023-11-28); K241482 (2024-07-22)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/tray-and-stem-root-11mm.stl` ([preview](print/tray-and-stem-root-11mm.png)) | 28 x 38 x 10.8 | T3 | the tibial tray with the root of its stem at full size |
