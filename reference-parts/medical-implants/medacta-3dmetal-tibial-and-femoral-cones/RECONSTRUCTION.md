# Medacta 3DMetal tibial cone, size M, 25 mm high (estimated footprint): reconstruction

Fills a bone defect in revision knee surgery under the tibial tray, with a dense inner layer for cement and a porous outer layer for ingrowth.

Catalog row `medacta-3dmetal-tibial-and-femoral-cones` in [`../catalog.md`](../catalog.md). Process EBM (electron beam melting), material Ti-6Al-4V. **Fidelity C**: the height is stated (S1) but no footprint is; a stated height alone gives a partial envelope, so the grade is C

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `medacta-3dmetal-tibial-and-femoral-cones.step`, `medacta-3dmetal-tibial-and-femoral-cones.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K170149, 3DMetal Tibial Cones](https://www.accessdata.fda.gov/cdrh_docs/pdf17/K170149.pdf) (US FDA (510(k) summary), 2017-08-18) | US-gov public record | EBM, sizes XS-L, heights 20/25 mm |
| S2 | [510(k) summary K200075, 3DMetal Diaphyseal Femoral Cones](https://www.accessdata.fda.gov/cdrh_docs/pdf20/K200075.pdf) (US FDA (510(k) summary), 2020-03-13) | US-gov public record | femoral cones, four sizes |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Elliptical frustum shell (medlib.frustum_shell), wide end up.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `top_ML` | 48 mm | est.: a tibial cone sits inside the proximal tibia under a tray of about 64-80 x 42-52 mm, so a mid size is about 40-60 mm side to side by 30-40 mm front to back at the top; the size M cone is drawn 48 x 36 mm at the top, tapering to 34 x 26 mm at the bottom over 25 mm; no footprint is published | +-6 |
| `top_AP` | 36 mm | est.: a tibial cone sits inside the proximal tibia under a tray of about 64-80 x 42-52 mm, so a mid size is about 40-60 mm side to side by 30-40 mm front to back at the top; the size M cone is drawn 48 x 36 mm at the top, tapering to 34 x 26 mm at the bottom over 25 mm; no footprint is published | +-5 |
| `bot_ML` | 34 mm | est.: a tibial cone sits inside the proximal tibia under a tray of about 64-80 x 42-52 mm, so a mid size is about 40-60 mm side to side by 30-40 mm front to back at the top; the size M cone is drawn 48 x 36 mm at the top, tapering to 34 x 26 mm at the bottom over 25 mm; no footprint is published | +-6 |
| `bot_AP` | 26 mm | est.: a tibial cone sits inside the proximal tibia under a tray of about 64-80 x 42-52 mm, so a mid size is about 40-60 mm side to side by 30-40 mm front to back at the top; the size M cone is drawn 48 x 36 mm at the top, tapering to 34 x 26 mm at the bottom over 25 mm; no footprint is published | +-5 |
| `height` | 25 mm | S1 stated height 25 mm (20 or 25 mm) | exact |
| `wall` | 4 mm | est.: dense inner wall plus porous outer layer; leaves room inside for the tray keel and cement | +-1.5 |

## What the evidence pins down

- height 20 or 25 mm, sizes XS-L (S1)

## Still guessed

- footprint
- dense inner and porous outer split
- **Plausible, not from evidence:** elliptical frustum footprint about 48 x 36 mm, inside a tibia under the tray
- **Plausible, not from evidence:** wall thickness

## Model and FT-1

- Bounding box 48.0 × 36.0 × 25.0 mm, volume 10.1 cm³ (44.7 g in Ti-6Al-4V by handbook density; 26.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.6x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.44 (up axis z, height 25.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.6 (up axis z, height 25.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.433 (up axis z, height 25.0 mm)
- Fine features: smallest wall 0.3 mm at 0.6 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.5 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.3 mm at 0.6 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 36 x 30 mm window of the wall fits D40 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.60x, on D40 (39.8 mm, 15 mm tall). The cone is taller than FT-1's 11-15 mm build height in every orientation; print the half-ring-11mm piece (half of the cone's bottom 11 mm: the porous wall on its dense inner skin) at full size on T3.

## Regulatory route

- Regulator: FDA 510(k) K170149 (2017-08-18); K200075 (2020-03-13)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/half-ring-11mm.stl` ([preview](print/half-ring-11mm.png)) | 40 x 15.2 x 10.8 | T3 | half of the cone's bottom 10.9 mm at full size: the porous wall on its dense inner skin, cut flat on both faces |
