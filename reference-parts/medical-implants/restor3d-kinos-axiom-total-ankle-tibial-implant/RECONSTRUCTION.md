# restor3d Kinos Axiom total ankle, tibial implant (tray with stem, AM Ti-6Al-4V): reconstruction

The tibial half of a fixed-bearing ankle replacement: the tray sits on the cut distal tibia, the stem goes up the canal, and a bearing insert mates with the talar implant below.

Catalog row `restor3d-kinos-axiom-total-ankle-tibial-implant` in [`../catalog.md`](../catalog.md). Process additive manufacturing (process not named), material Ti-6Al-4V. **Fidelity D**: the sources give no dimensions; the tray is a typical total-ankle tibial component size and the fixation features are plausible

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `restor3d-kinos-axiom-total-ankle-tibial-implant.step`, `restor3d-kinos-axiom-total-ankle-tibial-implant.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K232595 Kinos Axiom Total Ankle System](https://www.accessdata.fda.gov/cdrh_docs/pdf23/K232595.pdf) (FDA, 2023-11-28) | US-gov public record | 510(k) summary: Ti-6Al-4V F2924, additive manufacturing, modified stem |
| S2 | [510(k) summary K241482 Kinos Total Ankle System](https://www.accessdata.fda.gov/cdrh_docs/pdf24/K241482.pdf) (FDA, 2024-07-22) | US-gov public record | later clearance |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Rounded-trapezoid plate extruded to the tray thickness with the fixation features added on the bone side (up).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `ML` | 38 mm | est.: tibial component width of a mid-size total ankle (typically 30-45 mm) | +-6 |
| `AP_back` | 28 mm | est.: posterior edge length | +-5 |
| `AP` | 33 mm | est.: anterior-posterior depth of the tray | +-5 |
| `ML_post` | 31 mm | est.: posterior width (the tray is a rounded trapezoid, wider in front) | +-5 |
| `t` | 4 mm | est.: tray thickness | +-1 |
| `corner_r` | 5 mm | est.: corner radius | +-2 |
| `stem_d` | 11 mm | est.: tibial stem root diameter | +-3 |
| `stem_len` | 30 mm | est.: stem length (S1 only says it is a modified stem) | +-8 |

## What the evidence pins down

- Ti-6Al-4V (ASTM F2924), additively manufactured, a modified tibial stem, cemented (S1)

## Still guessed

- every dimension (tray size, thickness, stem or peg size and position), and the material grade where marked est.
- **Plausible, not from evidence:** rounded-trapezoid tray
- **Plausible, not from evidence:** central tapered stem
- **Plausible, not from evidence:** porous bone-contacting surface left out

## Model and FT-1

- Bounding box 36.9 × 33.0 × 34.0 mm, volume 6.4 cm³ (28.4 g in Ti-6Al-4V by handbook density; 17.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.455x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.333 (up axis y, height 33.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.455 (up axis y, height 33.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.455 (up axis y, height 33.0 mm)
- Fine features: smallest channel/hole 0.455 mm at 0.455 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: The tray plate with 5 mm of the stem or pegs, printed flat.

## Printing it on FT-1

About 38 x 33 mm in plan and under 40 mm tall with the stem: lay the tray flat (underside down) to fit FT-1's 11 mm build with pegs or bars up, or cut the stem to the top 7 mm.

## Regulatory route

- Regulator: FDA 510(k) K232595 (2023-11-28); K241482 (2024-07-22)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/tray-and-stem-root-11mm.stl` ([preview](print/tray-and-stem-root-11mm.png)) | 36.9 x 33 x 10.8 | T3 | the tibial tray with the root of its stem at full size |
