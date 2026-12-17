# Propeller blade demonstrator in aluminum bronze, laser powder DED, conventional and recycled powder (FlexiMan): reconstruction

Demonstrator of the circular-economy route: a propeller blade deposited from recycled aluminum bronze powder made from machining chips (S1).

Catalog row `fleximan-aluminum-bronze-propeller-blade-ded` in [`../catalog.md`](../catalog.md). Process Laser powder DED (LMD), aluminum bronze (conventional and chip-recycled powder), material NAB (C95800). **Fidelity D**: S1 states the part, the alloy family and the process but no dimensions; a bolted 900 mm-propeller blade is drawn from typical proportions.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `fleximan-aluminum-bronze-propeller-blade-ded.step` and `fleximan-aluminum-bronze-propeller-blade-ded.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [FlexiMan project: publications](https://www.sintef.no/projectweb/fleximan/publications/) (SINTEF (FlexiMan), 2023) | copyrighted, cited only | aluminum bronze propeller blade by laser powder DED from conventional and recycled (ground chips) powder; no dimensions |
| S2 | [FlexiMan project: news and events](https://www.sintef.no/projectweb/fleximan/news-and-events/) (SINTEF (FlexiMan, MarTERA), 2023) | copyrighted, cited only | project; Kongsberg Maritime as a partner |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

cpp_blade from the shared library: a six-bolt palm on the hub surface and a skewed four-blade-propeller blade (D 900 mm, P/D 1.0, EAR 0.6, skew 20 deg). No source dimension is used.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `D` | 900 mm | est.: a demonstrator blade of a small propeller (no size published) | +-50 % |
| `blades` | 4 count | est.: four blades | +-1 |
| `hub_d` | 220 mm | est.: hub | +-20 % |
| `palm_d` | 150 mm | est.: bolted palm | +-25 % |
| `palm_t` | 22 mm | est.: palm thickness | +-8 mm |
| `bolts` | 6 count | est.: bolts in the palm | +-2 |
| `bolt_d` | 18 mm | est.: M16 clearance | +-2 mm |
| `bolt_circle` | 115 mm | est.: bolt circle | +-15 mm |
| `pitch_ratio` | 1 mm | est.: P/D | +-0.2 |
| `bar` | 0.6 mm | est.: expanded area ratio | +-0.15 |
| `skew` | 20 deg | est.: skew | +-10 |

## What the evidence pins down

- a propeller blade in aluminum bronze by laser powder DED (S1)
- made from conventional powder and from recycled powder ground from chips (S1)

## Still guessed

- all dimensions
- whether it is a full-scale or a model blade
- palm
- **Plausible, not from evidence:** every dimension
- **Plausible, not from evidence:** bolted palm
- **Plausible, not from evidence:** C95800 as the aluminum bronze grade (S1 does not name it)

## Model and FT-1

- Bounding box 187.0 × 311.6 × 336.3 mm, volume 1272.8 cm³ (9724.5 g in NAB (C95800) by handbook density; 3398.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0802x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0588 (up axis x, height 187.03 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0802 (up axis x, height 187.03 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0489 (up axis x, height 187.03 mm)
- Fine features: smallest wall 0.321 mm at 0.0802 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a full-size 11 mm chordwise slice of the blade at 0.7R (about 100 x 25 mm) fits T3

## Printing it on FT-1

About 400 mm tall: it does not fit FT-1. A full-size 11 mm chordwise slice fits T3 and tests the thin blade section in a bronze or CuNi powder.

## Notes

Nothing but the part's existence and process is public.
