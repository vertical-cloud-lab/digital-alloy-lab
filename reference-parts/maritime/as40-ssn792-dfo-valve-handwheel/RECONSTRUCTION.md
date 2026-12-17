# Handwheel for a diesel fuel oil transfer valve, USS Vermont (SSN 792): stainless steel, hybrid print and machine aboard USS Frank Cable: reconstruction

Manual operating handwheel of a diesel fuel oil transfer valve in a Virginia-class submarine's non-nuclear fuel system (S1).

Catalog row `as40-ssn792-dfo-valve-handwheel` in [`../catalog.md`](../catalog.md). Process Hybrid additive/subtractive manufacturing (printed in under 5 days, machined in under 2), aboard USS Frank Cable (S1), material 316L. **Fidelity D**: S1 names the part and the alloy family (stainless steel) but gives no photo or dimension; the model is a typical 6 in five-spoke handwheel.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `as40-ssn792-dfo-valve-handwheel.step` and `as40-ssn792-dfo-valve-handwheel.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [US Navy, Australia and United Kingdom advance AUKUS industrial cooperation with successful shipboard 3D printed part installation](https://www.dvidshub.net/news/553116/us-navy-australia-and-united-kingdom-advance-aukus-industrial-cooperation-with-successful-shipboard-3d-printed-part-installation) (US Navy via DVIDS, 2025-11-19) | US-gov public domain | stainless-steel handwheel for a diesel fuel oil transfer valve; hybrid additive/subtractive machine aboard Frank Cable; under 5 days printing and under 2 days machining; fit first time; text only |
| S2 | [Navy expands 3D printing to frontline fleet operations in 2025](https://www.dvidshub.net/news/556479/navy-expands-3d-printing-frontline-fleet-operations-2025) (NSWC Carderock / NAVSEA via DVIDS, 2026-01-21) | US-gov public domain | the same installation, summarized |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Nothing about the shape is published. A typical valve handwheel stands in: round rim, five flat spokes, a dished rim and a hub bored for the stem.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `dia` | 150 mm | est.: a typical 6 in handwheel for a 1.5-2 in manual valve; S1 gives no size | +-30 mm |
| `rim` | 14 mm | est.: round rim section | +-3 mm |
| `spokes` | 5 - | est.: five flat spokes (common handwheel style) | 3-6 |
| `hub_d` | 34 mm | est.: hub for a 5/8 in stem | +-6 mm |
| `hub_h` | 30 mm | est.: hub length | +-6 mm |
| `bore` | 16 mm | est.: stem bore (machined; the nut recess is omitted) | +-3 mm |
| `dish` | 6 mm | est.: rim dished above the hub | +-4 mm |
| `spoke_w` | 11 mm | est.: spoke width | +-3 mm |

## What the evidence pins down

- a stainless-steel handwheel for a diesel fuel oil transfer valve, made on a hybrid system in six days and fitted first time (S1)

## Still guessed

- every dimension, spoke count and style
- stem fit (square, keyed or splined)
- alloy grade
- **Plausible, not from evidence:** 150 mm, five spokes, 14 mm rim, dished 6 mm
- **Plausible, not from evidence:** 16 mm round stem bore
- **Plausible, not from evidence:** 316L (S1: 'stainless steel')

## Model and FT-1

- Bounding box 149.9 × 150.0 × 30.0 mm, volume 112.9 cm³ (897.8 g in 316L by handbook density; 301.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.314x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.314 (up axis z, height 30.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.239 (up axis z, height 30.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.139 (up axis z, height 30.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole handwheel (150 x 150 x 30 mm) is too wide for T3; a full-size 100 x 40 mm half of the handwheel's spoked sector, 11 mm tall, fits T3

## Printing it on FT-1

150 x 150 x 30 mm: too wide for T3 (112 x 51). Print a full-size half sector with the hub, two spokes and rim, laid flat, or the whole wheel at about 0.31x on T3.

## Notes

A placeholder until a photo appears. S1 says the technical data went to Australian teams, who made a part installable on Virginia-class boats with their own machining.
