# Additive Orthopaedics Evans bone wedge AOEW-20-10, 20 x 20 x 10 mm (AM Ti-6Al-4V ELI): reconstruction

Placed in an opening-wedge osteotomy in the foot (an Evans lengthening of the calcaneus, thick end lateral) to hold the opening and carry bone graft while the bone heals.

Catalog row `additive-orthopaedics-bone-wedge-system` in [`../catalog.md`](../catalog.md). Process additive manufacturing (process not named), material Ti-6Al-4V ELI. **Fidelity B**: the GUDID description of AOEW-20-10 (S2) states the 20 x 20 mm footprint and the 10 mm height; the thin end, window and teeth are est.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `additive-orthopaedics-bone-wedge-system.step`, `additive-orthopaedics-bone-wedge-system.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K153207 Additive Orthopaedics Bone Wedge System](https://www.accessdata.fda.gov/cdrh_docs/pdf15/K153207.pdf) (FDA, 2016-09-07) | US-gov public record | 510(k) summary: Ti-6Al-4V ELI, additively manufactured, 18 sizes and configurations |
| S2 | [GUDID record AOEW-20-10: Evans Bone Segment - 20x20x10 (Additive Orthopaedic Bone Wedge System, K153207)](https://api.fda.gov/device/udi.json?search=version_or_model_number.exact:%22AOEW-20-10%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | footprint (20 x 20 mm) and thick-end height (10 mm) of the modeled Evans wedge |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Trapezoidal wedge from medlib.wedge with one central through window and fine teeth on both faces.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 20 mm | S2 GUDID AOEW-20-10 (stated: 20x20x10); taken as the length along the taper | exact |
| `W` | 20 mm | S2 GUDID AOEW-20-10 (stated: 20x20x10); the width across | exact |
| `t_big` | 10 mm | S2 GUDID AOEW-20-10 (stated: 20x20x10); the thick (lateral) end of the Evans wedge | exact |
| `t_small` | 3 mm | est.: thin edge of an opening wedge (not in S1 or S2) | +-1 |
| `win_l` | 9 mm | est.: graft window length | +-2 |
| `win_w` | 8 mm | est.: graft window width | +-2 |
| `teeth_pitch` | 1.5 mm | est. | +-0.4 |
| `teeth_depth` | 0.5 mm | est. | +-0.2 |

## What the evidence pins down

- Ti-6Al-4V ELI, additively manufactured, 18 sizes and configurations (S1)
- Evans sizes 18, 20 and 22 mm square by 8, 10 or 12 mm; this one 20 x 20 x 10 mm (S2)

## Still guessed

- the thin-end height (wedge angle)
- window and teeth
- which footprint side runs along the taper
- **Plausible, not from evidence:** thin-end height
- **Plausible, not from evidence:** graft window
- **Plausible, not from evidence:** teeth
- **Plausible, not from evidence:** corner radius

## Model and FT-1

- Bounding box 20.0 × 20.0 × 10.0 mm, volume 2.0 cm³ (8.7 g in Ti-6Al-4V ELI by handbook density; 5.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.1 (up axis z, height 10.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.34 (up axis z, height 10.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.781 (up axis z, height 10.0 mm)
- Fine features: none flagged
- Full-size section that fits: The whole wedge, lying flat.

## Printing it on FT-1

The whole part fits FT-1 at full size on T3 (112 x 51 mm, 11 mm tall) and D40 (39.8 mm, 15 mm tall). Lay it flat on one toothed face.

## Regulatory route

- Regulator: FDA 510(k) K153207 (2016-09-07)
