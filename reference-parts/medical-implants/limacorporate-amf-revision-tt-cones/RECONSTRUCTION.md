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
| `a_top` | 35 mm | est.: typical medium tibial cone; no size published | +-6 |
| `b_top` | 30 mm | est.: typical medium tibial cone; no size published | +-6 |
| `a_bot` | 20 mm | est.: typical medium tibial cone; no size published | +-6 |
| `b_bot` | 17 mm | est.: typical medium tibial cone; no size published | +-6 |
| `height` | 30 mm | est.: typical medium tibial cone; no size published | +-6 |
| `wall` | 5 mm | est.: dense wall plus porous layer; typical cone wall | +-1.5 |

## What the evidence pins down

- one-piece cone, cannulated through (S1)

## Still guessed

- every dimension
- the porous layer
- **Plausible, not from evidence:** elliptical frustum with a through bore

## Model and FT-1

- Bounding box 70.0 × 60.0 × 30.0 mm, volume 21.9 cm³ (96.9 g in Ti-6Al-4V by handbook density; 58.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.5x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.367 (up axis z, height 30.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.5 (up axis z, height 30.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.297 (up axis z, height 30.0 mm)
- Fine features: smallest wall 0.25 mm at 0.5 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.5 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.25 mm at 0.5 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 36 x 30 mm window of the wall fits D40 at full size

## Printing it on FT-1

The cone (70 x 60 mm) exceeds FT-1; print at 50 %.

## Regulatory route

- Regulator: FDA 510(k) K200653 (2020-05-07); K234011 (2024-01-18)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/half-ring-11mm.stl` ([preview](print/half-ring-11mm.png)) | 50.8 x 21.7 x 10.8 | T3 | half of the cone's bottom 10.9 mm at full size: the porous wall on its dense inner skin, cut flat on both faces |
