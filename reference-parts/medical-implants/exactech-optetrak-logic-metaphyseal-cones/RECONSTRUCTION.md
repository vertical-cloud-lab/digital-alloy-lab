# Exactech Optetrak Logic metaphyseal tibial cone 02-012-66-4000, 48 mm wide (EBM titanium): reconstruction

Fills a bone defect in revision knee surgery under the tibial or femoral component and gives bone a porous surface to grow into.

Catalog row `exactech-optetrak-logic-metaphyseal-cones` in [`../catalog.md`](../catalog.md). Process EBM (electron beam melting; S2), material Ti-6Al-4V. **Fidelity C**: the width of the drawn cone (48 mm) is stated in its GUDID record (S3, 02-012-66-4000); its depth, height and taper are estimates kept in proportion

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `exactech-optetrak-logic-metaphyseal-cones.step`, `exactech-optetrak-logic-metaphyseal-cones.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K153595, Exactech Optetrak Logic Metaphyseal Cones](https://www.accessdata.fda.gov/cdrh_docs/pdf15/K153595.pdf) (US FDA (510(k) summary), 2016-03-25) | US-gov public record | predicates and reference device |
| S2 | [510(k) summary K200113 (Link tibial cones)](https://www.accessdata.fda.gov/cdrh_docs/pdf20/K200113.pdf) (US FDA (510(k) summary), 2020-03-18) | US-gov public record | same EBM material as the Link cones |
| S3 | [GUDID record 02-012-66-4000: Optetrak Logic, Width=48 Millimeter (GMDN: sleeve femoral/tibial extension, coated)](https://api.fda.gov/device/udi.json?search=version_or_model_number:%2202-012-66-4000%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | width of the drawn cone (48 mm, taken as its ML width at the top), filed under K153595; the 02-012-66 series states widths of 29-65 mm, the same widths as the TIBIAL METAPHYSEAL broaches and TIBIAL CONE reamers filed under K153595 (the femoral cones, 02-010-66, are listed by size name and height instead) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Elliptical frustum shell (medlib.frustum_shell), wide end up, at the 48 mm width stated for 02-012-66-4000 (S3); the other dimensions are class estimates scaled to it.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `top_ML` | 48 mm | S3 GUDID 02-012-66-4000 (stated: Width=48 Millimeter; taken as the ML width at the top) | exact |
| `top_AP` | 36.5 mm | est.: AP depth not stated; the earlier class estimate (46 x 35 mm at the top) kept in proportion to the stated 48 mm width | +-5 |
| `bot_ML` | 33.5 mm | est.: not stated; the earlier class estimate (32 mm at the bottom for a 46 mm top) scaled to the stated 48 mm width | +-6 |
| `bot_AP` | 26 mm | est.: not stated; the earlier class estimate (25 mm at the bottom for a 46 mm top) scaled to the stated 48 mm width | +-5 |
| `height` | 30 mm | est.: not stated for the tibial cones (the femoral cone records give 32, 42 and 52 mm heights); a mid-size tibial cone is about 30 mm tall | +-6 |
| `wall` | 4 mm | est.: dense inner wall plus porous outer layer; leaves room inside for the tray keel and cement | +-1.5 |

## What the evidence pins down

- width 48 mm (S3 GUDID 02-012-66-4000: Width=48 Millimeter)
- EBM titanium with a porous outer surface (S1, S2)

## Still guessed

- AP depth, bottom outline and height
- that the stated width is the ML width at the top
- wall and porous layer
- **Plausible, not from evidence:** elliptical frustum 36.5 mm front to back at the top, tapering over 30 mm, inside a tibia under the tray

## Model and FT-1

- Bounding box 48.0 × 36.5 × 30.0 mm, volume 12.1 cm³ (53.6 g in Ti-6Al-4V by handbook density; 32.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.5x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.367 (up axis z, height 30.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.5 (up axis z, height 30.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.433 (up axis z, height 30.0 mm)
- Fine features: smallest wall 0.25 mm at 0.5 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.5 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.25 mm at 0.5 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 36 x 30 mm window of the wall fits D40 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.50x, on D40 (39.8 mm, 15 mm tall). The cone is taller than FT-1's 11-15 mm build height in every orientation; print the half-ring-11mm piece (half of the cone's bottom 11 mm: the porous wall on its dense inner skin) at full size on T3.

## Regulatory route

- Regulator: FDA 510(k) K153595 (2016-03-25)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/half-ring-11mm.stl` ([preview](print/half-ring-11mm.png)) | 38.7 x 14.9 x 10.8 | T3 | half of the cone's bottom 10.9 mm at full size: the porous wall on its dense inner skin, cut flat on both faces |
