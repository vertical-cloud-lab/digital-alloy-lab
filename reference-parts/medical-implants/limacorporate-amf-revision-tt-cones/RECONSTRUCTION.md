# Lima AMF TT central tibial cone 6C21.14.240, Dia. 24 mm (EBM Trabecular Titanium): reconstruction

Fills a bone defect in revision knee surgery: bone grows into its porous surface and the revision stem passes through the bore.

Catalog row `limacorporate-amf-revision-tt-cones` in [`../catalog.md`](../catalog.md). Process EBM (Trabecular Titanium), material Ti-6Al-4V. **Fidelity C**: the diameter of the drawn cone (24 mm) is stated in its GUDID record (S3, 6C21.14.240), but not its height, taper or bore, and the record does not say which diameter Dia. is (read here as the outer diameter at the wide end)

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `limacorporate-amf-revision-tt-cones.step`, `limacorporate-amf-revision-tt-cones.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K200653, AMF Revision TT Cones](https://www.accessdata.fda.gov/cdrh_docs/pdf20/K200653.pdf) (US FDA (510(k) summary), 2020-05-07) | US-gov public record | one-piece conically shaped cones, cannulated through |
| S2 | [510(k) summary K112898 (Trabecular Titanium = EBM)](https://www.accessdata.fda.gov/cdrh_docs/pdf11/K112898.pdf) (US FDA (510(k) summary), 2012-12-21) | US-gov public record | Trabecular Titanium is EBM |
| S3 | [GUDID record 6C21.14.240: AMF TT CONES - Central Tibia Dia. 24 mm](https://api.fda.gov/device/udi.json?search=version_or_model_number:%226C21.14.240%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | diameter of the drawn central tibial cone (Dia. 24 mm), taken as its outer diameter at the wide end; the AMF cone records (central and peripheral tibia, central and bicondylar femur) state one diameter each, 15-30 mm, and no height |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Circular frustum shell (medlib.frustum_shell with equal semi-axes), wide end up, at the 24 mm diameter stated for 6C21.14.240 (S3); the height, taper and wall are estimates.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `top_d` | 24 mm | S3 GUDID 6C21.14.240 (stated: Central Tibia Dia. 24 mm; read as the outer diameter at the wide end) | exact |
| `bot_d` | 20 mm | est.: S1 says conically shaped; a taper of about 4 deg per side over the height is assumed | +-3 |
| `height` | 28 mm | est.: no height is stated; a central metaphyseal cone a little longer than its diameter | +-8 |
| `wall` | 3.5 mm | est.: dense inner skin plus porous outer layer; leaves a 17 mm bore at the top and 13 mm at the bottom for the stem | +-1 |

## What the evidence pins down

- diameter 24 mm (S3 GUDID 6C21.14.240: Central Tibia Dia. 24 mm)
- one-piece cone, cannulated through (S1)

## Still guessed

- height, taper and bore
- which diameter the record means (outer at the wide end assumed)
- the porous layer
- **Plausible, not from evidence:** circular cone 24 mm across at the wide end, tapering to 20 mm over 28 mm, with a through bore for the stem

## Model and FT-1

- Bounding box 24.0 × 24.0 × 28.0 mm, volume 5.7 cm³ (25.2 g in Ti-6Al-4V by handbook density; 15.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.625x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.459 (up axis y, height 23.99 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.625 (up axis y, height 23.99 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.583 (up axis y, height 23.99 mm)
- Fine features: smallest wall 0.313 mm at 0.625 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.5 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.313 mm at 0.625 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the bottom 11 mm of the cone, cut flat, fits D40 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.62x, on D40 (39.8 mm, 15 mm tall). The cone is taller than FT-1's 11-15 mm build height in every orientation; print the half-ring-11mm piece (half of the cone's bottom 11 mm: the porous wall on its dense inner skin) at full size on T3.

## Regulatory route

- Regulator: FDA 510(k) K200653 (2020-05-07); K234011 (2024-01-18)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/half-ring-11mm.stl` ([preview](print/half-ring-11mm.png)) | 21.5 x 10.8 x 10.8 | D40 | half of the cone's bottom 10.9 mm at full size: the porous wall on its dense inner skin, cut flat on both faces |
