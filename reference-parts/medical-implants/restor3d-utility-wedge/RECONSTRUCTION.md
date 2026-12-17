# restor3d Utility Wedge, subtalar wedge 1105-2719120505R, 27 x 19 mm, 12 mm, 5 degrees (AM Ti-6Al-4V): reconstruction

A distraction block for subtalar fusion: placed in the opened posterior facet between the talus and the calcaneus, it restores hindfoot height and angle while graft packed around it fuses the joint.

Catalog row `restor3d-utility-wedge` in [`../catalog.md`](../catalog.md). Process additive manufacturing (process not named), material Ti-6Al-4V. **Fidelity B**: the GUDID record 1105-2719120505R (S2) states the 12 mm thickness and the 5 degree angle, and its catalog number codes the footprint as 27 x 19 mm; the outline and window are est.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `restor3d-utility-wedge.step`, `restor3d-utility-wedge.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K201314 restor3d Utility Wedge](https://www.accessdata.fda.gov/cdrh_docs/pdf20/K201314.pdf) (FDA, 2022-05-25) | US-gov public record | 510(k) summary: Ti-6Al-4V, varied footprints and heights |
| S2 | [GUDID record 1105-2719120505R: Titanium (Ti-6AI-4V) Subtalar Wedge, Right foot, Small Footprint, 12mm Thickness, 5 Degree (restor3d Utility Wedge, K201314)](https://api.fda.gov/device/udi.json?search=version_or_model_number:%221105-2719120505R%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | 12 mm thickness and 5 degree angle (stated), and the 27 x 19 mm small footprint (the catalog number's size code) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Trapezoidal wedge from medlib.wedge (12 mm at the thick end, 9.6 mm at the thin end for 5 degrees over 27 mm) with one rectangular through window.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 27 mm | S2 GUDID 1105-2719120505R: small footprint, read from the size code 2719 in the catalog number (27 x 19 mm); taken along the taper | +-1 |
| `W` | 19 mm | S2 GUDID 1105-2719120505R: small footprint, read from the size code 2719; the width across | +-1 |
| `t_big` | 12 mm | S2 GUDID 1105-2719120505R (stated: 12mm Thickness), taken at the thick end | exact |
| `angle` | 5 deg | S2 GUDID 1105-2719120505R (stated: 5 Degree) | exact |
| `corner_r` | 4 mm | est.: rounded corners of the anatomic footprint | +-2 |
| `win_l` | 10 mm | est.: graft window length | +-3 |
| `win_w` | 7 mm | est.: graft window width | +-2 |

## What the evidence pins down

- Ti-6Al-4V, varied footprints and heights (S1)
- subtalar wedges in two footprints, 10, 12 or 14 mm thick, 0, 5 or 10 degrees; this one small, 12 mm, 5 degrees (S2)

## Still guessed

- the anatomic outline
- the footprint decoding (from the catalog number, not stated in words)
- whether the thickness is the thick end or the mean
- window
- **Plausible, not from evidence:** rounded-rectangle outline (the real footprint is anatomic, left or right)
- **Plausible, not from evidence:** one graft window
- **Plausible, not from evidence:** 12 mm taken at the thick end, with the 5 degrees along the 27 mm length
- **Plausible, not from evidence:** porous body drawn solid

## Model and FT-1

- Bounding box 27.0 × 19.0 × 12.0 mm, volume 4.7 cm³ (20.8 g in Ti-6Al-4V by handbook density; 12.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.917 (up axis z, height 12.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.2 (up axis z, height 12.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.714 (up axis y, height 19.0 mm)
- Fine features: none flagged
- Full-size section that fits: The whole wedge, lying flat.

## Printing it on FT-1

The whole part fits FT-1 at full size on D40 (39.8 mm, 15 mm tall). Print it lying flat on one face.

## Regulatory route

- Regulator: FDA 510(k) K201314
