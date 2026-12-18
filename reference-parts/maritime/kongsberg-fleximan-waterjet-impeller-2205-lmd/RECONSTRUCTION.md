# Waterjet impeller demonstrator in 2205 duplex stainless steel, laser metal deposition (FlexiMan, with Kongsberg Maritime): reconstruction

Rotor of a waterjet: it pumps water through the jet unit to make thrust; cavitation erosion resistance is the main property tested (S2, not verified).

Catalog row `kongsberg-fleximan-waterjet-impeller-2205-lmd` in [`../catalog.md`](../catalog.md). Process Laser metal deposition (powder DED), 2205 duplex, material Duplex 2205. **Fidelity D**: S1 and S2 name the part, alloy and process; neither shows or sizes the impeller, so a 420 mm five-blade mixed-flow jet impeller is drawn from typical proportions.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `kongsberg-fleximan-waterjet-impeller-2205-lmd.step` and `kongsberg-fleximan-waterjet-impeller-2205-lmd.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [FlexiMan project: news and events](https://www.sintef.no/projectweb/fleximan/news-and-events/) (SINTEF (FlexiMan, MarTERA), 2023) | copyrighted, cited only | water jet impeller demonstrator by laser metal deposition in 2205 duplex; Kongsberg Maritime a partner |
| S2 | [FlexiMan project: publications](https://www.sintef.no/projectweb/fleximan/publications/) (SINTEF (FlexiMan), 2023) | copyrighted, cited only | 2205 duplex impeller by LMD; the reference part is cast and machined in the same grade (not verified here) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

propeller() from the shared library with jet-impeller proportions: 420 mm, 5 blades, P/D 1.4, solidity 1.0, 12 deg rake, a wide 190 mm conical hub and an 80 mm bore. The sources give no geometry.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `D` | 420 mm | est.: diameter of a waterjet impeller for a 30-40 knot patrol craft | +-40 % |
| `blades` | 5 count | est.: five blades, as most jet impellers | +-1 |
| `hub_d` | 190 mm | est.: large hub of a mixed-flow impeller, 0.45 D | +-15 % |
| `hub_len` | 250 mm | est.: hub length | +-20 % |
| `bore` | 80 mm | est.: shaft bore | +-20 mm |
| `pitch_ratio` | 1.4 mm | est.: high pitch of a waterjet impeller | +-0.3 |
| `bar` | 1 mm | est.: high solidity of an axial-mixed flow jet impeller | +-0.2 |
| `skew` | 0 deg | est.: unskewed | +-10 |
| `rake` | 12 deg | est.: some blade rake | +-8 |

## What the evidence pins down

- a waterjet impeller made by laser metal deposition in 2205 duplex stainless steel (S1, S2)
- a demonstrator of the FlexiMan project with Kongsberg Maritime (S1)

## Still guessed

- all dimensions
- the blade form and hub
- how it is split into deposited and machined volume
- **Plausible, not from evidence:** diameter, blade count, pitch, solidity, rake, hub shape and bore
- **Plausible, not from evidence:** shaft bore with no keyway
- **Plausible, not from evidence:** 2205 as stated; the same grade as the cast reference (S2, not verified)

## Model and FT-1

- Bounding box 250.0 × 406.3 × 392.1 mm, volume 4410.9 cm³ (34404.9 g in Duplex 2205 by handbook density; 11777.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.06x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.044 (up axis x, height 250.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.06 (up axis x, height 250.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0503 (up axis x, height 250.0 mm)
- Fine features: smallest wall 0.12 mm at 0.06 scale: BELOW FT-1's resolution (< 0.2 mm, est.)
- Full-size section that fits: a full-size 11 mm tangential slice through a blade root and the hub wall (about 100 x 45 mm) fits T3 and tests thick-to-thin transitions in 2205

## Printing it on FT-1

About 420 mm across: far above FT-1. A full-size 11 mm blade-root slice fits T3 and tests the fillet between hub and blade in duplex steel.

## Notes

No geometry is public; the model shows the class (open mixed-flow jet impeller) only.
