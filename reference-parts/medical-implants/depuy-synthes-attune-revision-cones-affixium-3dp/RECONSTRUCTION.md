# DePuy Synthes ATTUNE Revision concentric cone, small (about 34 mm OD x 25 mm, AFFIXIUM 3DP printed Ti-6Al-4V; estimated envelope): reconstruction

A metaphyseal cone for revision knee surgery: it is impacted into the prepared tibia or femur to fill lost metaphyseal bone, bone grows into its porous outside, and the stemmed component is cemented inside it.

Catalog row `depuy-synthes-attune-revision-cones-affixium-3dp` in [`../catalog.md`](../catalog.md). Process LPBF (AFFIXIUM 3DP; EOS M290), material Ti-6Al-4V ELI. **Fidelity D**: the shapes and size names are published (S1, S3) but no dimensions; the small concentric cone is a typical round cone of its class

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `depuy-synthes-attune-revision-cones-affixium-3dp.step`, `depuy-synthes-attune-revision-cones-affixium-3dp.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K212746, ATTUNE Revision Cones](https://www.accessdata.fda.gov/cdrh_docs/pdf21/K212746.pdf) (US FDA (510(k) summary), 2022-10-17) | US-gov public record | four cone shapes with 4-5 sizes each, AFFIXIUM 3DP printed porous Ti-6Al-4V (F3001) |
| S2 | [510(k) summary K230295, ATTUNE Revision Cones](https://www.accessdata.fda.gov/cdrh_docs/pdf23/K230295.pdf) (US FDA (510(k) summary), 2023-03-10) | US-gov public record | Grade 5 powder added; LPBF on EOS M290 |
| S3 | [GUDID records for ATTUNE (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=brand_name:"ATTUNE") (US FDA / NLM GUDID, 2026-12) | US-gov public record | the concentric cone sizes small, medium, large, x-large (1514-04-130 is the small one); no dimensions |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Round truncated cone shell (medlib.frustum_shell with equal semi-axes), wide end up; the bottom radius follows from the top diameter, height and taper.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od_top` | 34 mm | est.: top outer diameter of the smallest concentric cone (a round cone that fits inside the tibial or femoral metaphysis) | +-5 |
| `height` | 25 mm | est.: cone height | +-5 |
| `taper` | 8 deg | est.: outer taper half-angle | +-3 |
| `wall` | 3.5 mm | est.: wall including the porous outside, leaving a bore for the stem and cement | +-1 |

## What the evidence pins down

- four shapes, concentric sizes small to x-large (S1, S3)
- printed porous Ti-6Al-4V on EOS M290 (S1, S2)

## Still guessed

- every dimension
- the porous layer depth, pore size and porosity
- the bi-lobe, tri-lobe and femoral shapes (not modeled)
- **Plausible, not from evidence:** 34 mm top diameter, 25 mm tall, 8 deg taper
- **Plausible, not from evidence:** 3.5 mm wall
- **Plausible, not from evidence:** plain round bore
- **Plausible, not from evidence:** the porous outside is drawn solid

## Model and FT-1

- Bounding box 34.0 × 34.0 × 25.0 mm, volume 7.4 cm³ (32.9 g in Ti-6Al-4V ELI by handbook density; 19.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.6x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.44 (up axis z, height 25.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.6 (up axis z, height 25.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.6 (up axis z, height 25.0 mm)
- Fine features: none flagged
- Full-size section that fits: the bottom 15 mm of the cone (a ring about 31 mm across) fits D40 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.60x, on D40 (39.8 mm, 15 mm tall). Worth printing at full size: a ring cut from the cone's narrow end, laid on its flat face, which shows the wall and the taper.

## Regulatory route

- Regulator: FDA 510(k) K212746 (2022-10-17); K230295 (2023-03-10)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/ring-slice-11mm.stl` ([preview](print/ring-slice-11mm.png)) | 30 x 30 x 10.8 | D40 | the cone's bottom 10.9 mm at full size: the porous wall on its dense inner skin, cut flat on both faces |
