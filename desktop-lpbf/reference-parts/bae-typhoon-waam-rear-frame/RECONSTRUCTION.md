# Eurofighter Typhoon rear (engine) frame, WAAM Ti-6Al-4V (BAE Systems / Cranfield WAAMMat, 2019): reconstruction

A large titanium frame in the Typhoon's rear fuselage that carries the two Eurojet EJ200 engines. BAE Systems and Cranfield University's WAAMMat programme built it by wire-arc additive manufacturing (200 layers over a 2.5 x 1.5 m planar area) as an alternative to large forgings with multi-year lead times; it was shown at the 2019 Additive Manufacturing in Space and Aerospace Conference and is displayed at Samlesbury (S2, S3). No installation on an aircraft is reported.

Catalog row `bae-typhoon-waam-rear-frame` in [`../catalog.md`](../catalog.md). Process WAAM, material Ti-6Al-4V. **Fidelity D**: only the planar size (2.5 x 1.5 m), the alloy and the layer count are stated (S2); the spectacle-frame layout around the two engines, the depth, web and flange sizes are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`bae-typhoon-waam-rear-frame.step`](bae-typhoon-waam-rear-frame.step), [`bae-typhoon-waam-rear-frame.stl`](bae-typhoon-waam-rear-frame.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Laser-based additive manufacturing technologies for aerospace applications](https://doi.org/10.1002/adem.201900617) (Advanced Engineering Materials, 2019) | copyrighted, cited only | the catalog row (WAAM titanium Typhoon rear frame, 2019) |
| S2 | [Cranfield unveils highest profile WAAM parts to date for BAE Systems and Thales Alenia Space](https://3dprintingindustry.com/news/cranfield-unveils-highest-profile-waam-parts-to-date-for-bae-systems-and-thales-alenia-space-150215/) (3D Printing Industry, 2019) | copyrighted, cited only | Ti-6Al-4V; 2.5 m x 1.5 m planar area; 200 layers of 7,000 tool-path points each; the frame supports the two EJ200 engines; fatigue 'equal to or better than current forgings'; no distortion, local shielding only; photo of the frame (via BAE Systems) |
| S3 | [How do you produce aircraft parts more efficiently? (story)](https://www.baesystems.com/en-uk/story/ai-tactics0) (BAE Systems, c. 2023) | copyrighted, cited only | WAAM development programme with Cranfield 'culminating in a Typhoon Rear Frame on display in Samlesbury' (search summary) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S2 states the planar area (2.5 m x 1.5 m), the alloy (Ti-6Al-4V), the layer count (200) and that the frame
   supports the two engines. Nothing else is published.
2. The model is a spectacle frame of that outline: a web with two 0.90 m engine apertures (EJ200 about 0.74 m plus
   clearance), an outer flange, aperture flanges and a keel stiffener, 150 mm deep (200 layers at about 0.75 mm).
3. Drawn coarse on purpose (a > 1 m part): no lugs, pads or pocketing.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `plan_w` | 2500 mm | S2 (stated): 2.5 m x 1.5 m planar area | +-5 % |
| `plan_h` | 1500 mm | S2 (stated) | +-5 % |
| `layers` | 200 - | S2 (stated): 200 layers |  |
| `depth` | 150 mm | est.: 200 layers at about 0.75 mm each for Ti-6Al-4V WAAM walls; also a typical frame depth | +-50 % |
| `engine_dia` | 737 mm | EJ200 maximum diameter, about 0.74 m (public engine data, est. reference) — sets the aperture size with clearance | +-5 % |
| `aperture_dia` | 900 mm | est.: engine diameter plus about 80 mm radial clearance for the engine bay | +-10 % |
| `engine_pitch` | 1050 mm | est.: side-by-side engines with a keel between them | +-15 % |
| `web_t` | 8 mm | est.: machined frame web | +-50 % |
| `flange_t` | 8 mm | est.: WAAM wall, machined (Ti-6Al-4V WAAM walls are about 6 to 10 mm wide) | +-50 % |
| `corner_r` | 400 mm | est.: plausible, no published value | +-50 % |

## What the evidence pins down

- Ti-6Al-4V WAAM, 2.5 m x 1.5 m planar area, 200 layers (S2)
- the frame's job: it supports the two EJ200 engines (S2)

## Still guessed

- the frame's real outline, cut-outs, stiffeners and attachment lugs
- depth and wall thicknesses
- whether the displayed part is a full frame or a frame segment
- **Plausible, not from evidence:** the layout: a web with two engine apertures, an outer flange, aperture flanges and a keel stiffener
- **Plausible, not from evidence:** depth 150 mm from 200 layers at about 0.75 mm (est.)
- **Plausible, not from evidence:** corner lightening holes

## Model and FT-1

- Bounding box 2500.0 × 150.0 × 1500.0 mm, volume 34354.4 cm³ (152189.8 g in Ti-6Al-4V by handbook density; 91726.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0313x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0313 (up axis y, height 150.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0136 (up axis y, height 150.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0083 (up axis z, height 1500.0 mm)
- Fine features: smallest wall 0.25 mm at 0.0313 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a full-size 11 mm-tall slice of a WAAM flange-and-web corner (about 100 x 40 mm) on the T3 plate, as a wall-on-web coupon

## Printing it on FT-1

The frame is 2.5 m across, about 25 times larger than FT-1's plates; a scaled print would make every wall sub-
resolution. Print instead a full-size coupon of the flange-to-web junction (8 mm wall on an 8 mm web, 11 mm tall) on
the T3 plate. WAAM surfaces are machined after deposition, so an LPBF coupon only stands in for the final machined
geometry.
