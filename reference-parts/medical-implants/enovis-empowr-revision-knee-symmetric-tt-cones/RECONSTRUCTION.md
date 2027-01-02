# Enovis EMPOWR Revision Knee Symmetric TT Cone, tibial SM (about 44 x 34 x 25 mm, EBM Ti-6Al-4V; estimated envelope): reconstruction

A metaphyseal cone for revision knee surgery: it is impacted into the prepared proximal tibia to fill lost bone, bone grows into its Trabecular Titanium outside, and the EMPOWR revision tibial component is cemented inside it.

Catalog row `enovis-empowr-revision-knee-symmetric-tt-cones` in [`../catalog.md`](../catalog.md). Process EBM (Trabecular Titanium, LimaCorporate process), material Ti-6Al-4V. **Fidelity D**: only the process, the size names and the link to the predicate's sizes are published (S1-S3); the envelope is a typical small tibial cone

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `enovis-empowr-revision-knee-symmetric-tt-cones.step`, `enovis-empowr-revision-knee-symmetric-tt-cones.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K251241, EMPOWR Revision Knee (EMPOWR Revision Knee Symmetric TT Cones)](https://www.accessdata.fda.gov/cdrh_docs/pdf25/K251241.pdf) (US FDA (510(k) summary), 2025-07-02) | US-gov public record | EBM Ti-6Al-4V with an external Trabecular Titanium structure, same process as AMF TT Cones, same sizes as the K240324 cones |
| S2 | [510(k) summary K240324, EMPOWR Revision Symmetric Knee Cones](https://www.accessdata.fda.gov/cdrh_docs/pdf24/K240324.pdf) (US FDA (510(k) summary), 2024-04-26) | US-gov public record | the non-printed predicate cones with the same size offering (no dimensions) |
| S3 | [GUDID record 356-01-002: EMP Rev Knee, Symmetric TT Cone, Tibial, SM](https://api.fda.gov/device/udi.json?search=device_description:%22cone%22+AND+company_name:%22Encore%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | tibial TT cones in XS, SM, MD and LG (356-01-001 to -004), plus femoral and diaphyseal TT cones; SM is modeled; no dimensions |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Oval truncated cone shell (medlib.frustum_shell, semi-axes from the full widths), wide end up (proximal).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `top_ML` | 44 mm | est.: a tibial cone sits inside the proximal tibia under the tray, about 40-60 mm side to side at the top; SM is the second of four sizes (S3) | +-6 |
| `top_AP` | 34 mm | est.: about 30-40 mm front to back at the top | +-5 |
| `bot_ML` | 34 mm | est.: bottom width after the taper | +-6 |
| `bot_AP` | 26 mm | est.: bottom depth after the taper | +-5 |
| `height` | 25 mm | est.: cone height | +-5 |
| `wall` | 4 mm | est.: dense inner wall plus the TT layer, leaving a bore for the keel, stem and cement | +-1 |

## What the evidence pins down

- EBM Ti-6Al-4V with an external Trabecular Titanium structure (S1)
- tibial sizes XS-LG (S3)

## Still guessed

- every dimension
- the TT layer depth, cell and porosity for this cone
- the femoral and diaphyseal cones (not modeled)
- **Plausible, not from evidence:** oval cone 44 x 34 mm at the top, 34 x 26 mm at the bottom, 25 mm tall
- **Plausible, not from evidence:** 4 mm wall
- **Plausible, not from evidence:** plain bore
- **Plausible, not from evidence:** the Trabecular Titanium outside is drawn solid

## Model and FT-1

- Bounding box 44.0 × 34.0 × 25.0 mm, volume 9.6 cm³ (42.5 g in Ti-6Al-4V by handbook density; 25.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.6x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.44 (up axis z, height 25.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.6 (up axis z, height 25.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.473 (up axis z, height 25.0 mm)
- Fine features: none flagged
- Full-size section that fits: the bottom 10 mm of the cone (a ring about 38 x 29 mm) fits T3 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.60x, on D40 (39.8 mm, 15 mm tall). Worth printing at full size: a ring cut from the cone's narrow end, laid on its flat face, which shows the wall and the taper.

## Regulatory route

- Regulator: FDA 510(k) K251241 (2025-07-02)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/ring-slice-11mm.stl` ([preview](print/ring-slice-11mm.png)) | 38.3 x 29.5 x 10.8 | T3 | the cone's bottom 10.9 mm at full size: the porous wall on its dense inner skin, cut flat on both faces |
