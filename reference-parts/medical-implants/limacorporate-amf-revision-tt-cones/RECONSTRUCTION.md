# Lima AMF Revision TT cone (estimated envelope): reconstruction

Fills a bone defect in revision knee surgery: bone grows into its porous surface and the revision stem passes through the bore.

Catalog row `limacorporate-amf-revision-tt-cones` in [`../catalog.md`](../catalog.md). Process EBM (Trabecular Titanium), material Ti-6Al-4V. **Fidelity D**: no dimensions are published; only the one-piece cannulated cone form is stated (S1)

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `limacorporate-amf-revision-tt-cones.step`, `limacorporate-amf-revision-tt-cones.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K200653, AMF Revision TT Cones](https://www.accessdata.fda.gov/cdrh_docs/pdf20/K200653.pdf) (US FDA (510(k) summary), 2020-05-07) | US-gov public record | one-piece conically shaped cones, cannulated through |
| S2 | [510(k) summary K112898 (Trabecular Titanium = EBM)](https://www.accessdata.fda.gov/cdrh_docs/pdf11/K112898.pdf) (US FDA (510(k) summary), 2012-12-21) | US-gov public record | Trabecular Titanium is EBM |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Elliptical frustum shell (medlib.frustum_shell), wide end up.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `top_ML` | 52 mm | est.: a tibial cone sits inside the proximal tibia under a tray of about 64-80 x 42-52 mm, so a mid size is about 40-60 mm side to side by 30-40 mm front to back at the top; the medium cone is drawn 52 x 38 mm at the top, tapering to 36 x 27 mm at the bottom over 30 mm; no footprint is published | +-6 |
| `top_AP` | 38 mm | est.: a tibial cone sits inside the proximal tibia under a tray of about 64-80 x 42-52 mm, so a mid size is about 40-60 mm side to side by 30-40 mm front to back at the top; the medium cone is drawn 52 x 38 mm at the top, tapering to 36 x 27 mm at the bottom over 30 mm; no footprint is published | +-5 |
| `bot_ML` | 36 mm | est.: a tibial cone sits inside the proximal tibia under a tray of about 64-80 x 42-52 mm, so a mid size is about 40-60 mm side to side by 30-40 mm front to back at the top; the medium cone is drawn 52 x 38 mm at the top, tapering to 36 x 27 mm at the bottom over 30 mm; no footprint is published | +-6 |
| `bot_AP` | 27 mm | est.: a tibial cone sits inside the proximal tibia under a tray of about 64-80 x 42-52 mm, so a mid size is about 40-60 mm side to side by 30-40 mm front to back at the top; the medium cone is drawn 52 x 38 mm at the top, tapering to 36 x 27 mm at the bottom over 30 mm; no footprint is published | +-5 |
| `height` | 30 mm | est.: a tibial cone sits inside the proximal tibia under a tray of about 64-80 x 42-52 mm, so a mid size is about 40-60 mm side to side by 30-40 mm front to back at the top; the medium cone is drawn 52 x 38 mm at the top, tapering to 36 x 27 mm at the bottom over 30 mm; no footprint is published | +-6 |
| `wall` | 4 mm | est.: dense inner wall plus porous outer layer; leaves room inside for the stem and cement | +-1.5 |

## What the evidence pins down

- one-piece cone, cannulated through (S1)

## Still guessed

- every dimension
- the porous layer
- **Plausible, not from evidence:** elliptical frustum about 52 x 38 mm at the top with a through bore, inside a tibia under the tray

## Model and FT-1

- Bounding box 52.0 × 38.0 × 30.0 mm, volume 13.0 cm³ (57.4 g in Ti-6Al-4V by handbook density; 34.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.5x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.367 (up axis z, height 30.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.5 (up axis z, height 30.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.4 (up axis z, height 30.0 mm)
- Fine features: smallest wall 0.25 mm at 0.5 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.5 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.25 mm at 0.5 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 36 x 30 mm window of the wall fits D40 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.50x, on D40 (39.8 mm, 15 mm tall). The cone is taller than FT-1's 11-15 mm build height in every orientation; print the half-ring-11mm piece (half of the cone's bottom 11 mm: the porous wall on its dense inner skin) at full size on T3.

## Regulatory route

- Regulator: FDA 510(k) K200653 (2020-05-07); K234011 (2024-01-18)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/half-ring-11mm.stl` ([preview](print/half-ring-11mm.png)) | 41.8 x 15.5 x 10.8 | T3 | half of the cone's bottom 10.9 mm at full size: the porous wall on its dense inner skin, cut flat on both faces |
