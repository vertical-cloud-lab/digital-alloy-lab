# Copper-nickel ship service ball valve body (wire arc AM, Maritime Industrial Base): typical NPS 2 flanged ball valve: reconstruction

Ball valve body for ship service (seawater and utility) piping aboard Navy ships (S1).

Catalog row `navy-cuni-ship-service-ball-valve-waam` in [`../catalog.md`](../catalog.md). Process Wire arc additive manufacturing (S1), material CuNi 90/10 (C70600). **Fidelity D**: S1 names the part type, the alloy family and the process only; the body is a typical 2 in flanged ball valve (B16.10 length, B16.5 flanges), with its internals simplified to the ball chamber and stem bore.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `navy-cuni-ship-service-ball-valve-waam.step` and `navy-cuni-ship-service-ball-valve-waam.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Navy's MIB Program celebrates year of focused effort to strengthen maritime industrial capability and capacity](https://www.dvidshub.net/news/549872/navys-mib-program-celebrates-year-focused-effort-strengthen-maritime-industrial-capability-and-capacity) (Maritime Industrial Base Program via DVIDS, 2025-10-02) | US-gov public domain | 'the Navy's first additively manufactured copper-nickel ship service ball valves using Wire Arc technology'; text only |
| S2 | [ASME B16.5 Class 150 flange table (standard table, as coded in _lib/marine_shapes.py)](https://www.asme.org/codes-standards/find-codes-standards/b16-5-pipe-flanges-flanged-fittings-nps-1-2-through-nps-24-metric-inch-standard) (ASME, n/a) | copyrighted, cited only | NPS 2 flange dimensions |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Nothing about the shape is published. A typical flanged two-end ball valve body stands in: a cylindrical barrel with a spherical ball chamber, a stem neck with a lever stop plate and Class 150 NPS 2 flanges.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `ftf` | 178 mm | est.: ASME B16.10 face-to-face of a 2 in flanged ball valve is about 178 mm (7 in) | +-10 mm |
| `flange_od` | 152.4 mm | S2 ASME B16.5 Cl 150, NPS 2 (est. class size) | typical |
| `flange_t` | 19.1 mm | S2 ASME B16.5 Cl 150, NPS 2 | typical |
| `bc` | 120.7 mm | S2 ASME B16.5 Cl 150, NPS 2 | typical |
| `n_bolts` | 4 - | S2 | exact for the standard (the flange class is assumed) |
| `hole` | 19.1 mm | S2 | typical |
| `bore` | 38 mm | est.: standard-port bore of a 2 in ball valve | +-4 mm |
| `body_d` | 88 mm | est.: barrel around the ball | +-8 mm |
| `wall` | 7 mm | est.: cast-equivalent copper-nickel wall | +-2 mm |
| `ball_d` | 58 mm | est.: ball chamber | +-5 mm |
| `neck_d` | 38 mm | est.: stem neck OD | +-5 mm |
| `neck_h` | 70 mm | est.: stem neck above the barrel axis | +-8 mm |
| `stem_hole` | 14 mm | est.: stem bore | +-2 mm |

## What the evidence pins down

- a copper-nickel ball valve for ship service piping, made by wire arc AM, the Navy's first (S1)

## Still guessed

- valve size and end connections
- body style (one, two or three piece)
- alloy grade
- every dimension
- **Plausible, not from evidence:** NPS 2 Class 150 flanges, 178 mm face to face
- **Plausible, not from evidence:** barrel body, round stem neck and lever stop
- **Plausible, not from evidence:** ball chamber and stem bore, no trim (ball, seats, stem and lever are separate parts)
- **Plausible, not from evidence:** 90/10 copper-nickel (S1: 'copper-nickel')

## Model and FT-1

- Bounding box 178.0 × 152.0 × 152.4 mm, volume 1284.4 cm³ (11482.3 g in CuNi 90/10 (C70600) by handbook density; 3429.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0987x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0724 (up axis y, height 151.97 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0987 (up axis y, height 151.97 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0889 (up axis z, height 152.4 mm)
- Fine features: none flagged
- Full-size section that fits: the whole body (152 x 152 x 130 mm) does not fit T3; a full-size 100 x 45 mm half-section through the ball chamber wall, neck and one flange, 11 mm thick, fits T3

## Printing it on FT-1

178 x 152 x 90 mm: too large for FT-1 at full size; it fits D40 only at about 0.1x. Print a full-size 11 mm slice through the barrel and neck (7 mm wall, 14 mm stem bore).

## Notes

Maker, ship and size not named. A placeholder until a photo or drawing appears.
