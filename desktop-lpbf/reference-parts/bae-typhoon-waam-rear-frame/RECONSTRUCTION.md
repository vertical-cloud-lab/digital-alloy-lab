# Eurofighter Typhoon rear (engine) frame, WAAM Ti-6Al-4V (BAE Systems / Cranfield WAAMMat, 2019): reconstruction

A large titanium frame in the Typhoon's rear fuselage that carries the two Eurojet EJ200 engines. BAE Systems and Cranfield University's WAAMMat programme built it by wire-arc additive manufacturing (200 layers over a 2.5 x 1.5 m planar area) as an alternative to large forgings with multi-year lead times; it was shown at the 2019 Additive Manufacturing in Space and Aerospace Conference and is displayed at Samlesbury (S2, S3). No installation on an aircraft is reported.

Catalog row `bae-typhoon-waam-rear-frame` in [`../catalog.md`](../catalog.md). Process WAAM, material Ti-6Al-4V. **Fidelity C**: the layout (two ladder-section arches meeting a central keel, a straight top chord, two posts, attachment tabs) is read from the BAE Systems slide photo of the deposited frame (S2) and fitted to the stated 2.5 x 1.5 m planar area; the photo's height is stretched 1.26x to fit 1.5 m, so the vertical positions are +-20 %. Wall height (200 layers at about 1 mm), wall and web thicknesses are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`bae-typhoon-waam-rear-frame.step`](bae-typhoon-waam-rear-frame.step), [`bae-typhoon-waam-rear-frame.stl`](bae-typhoon-waam-rear-frame.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Laser-based additive manufacturing technologies for aerospace applications](https://doi.org/10.1002/adem.201900617) (Advanced Engineering Materials, 2019) | copyrighted, cited only | the catalog row (WAAM titanium Typhoon rear frame, 2019) |
| S2 | [Cranfield unveils highest profile WAAM parts to date for BAE Systems and Thales Alenia Space](https://3dprintingindustry.com/news/cranfield-unveils-highest-profile-waam-parts-to-date-for-bae-systems-and-thales-alenia-space-150215/) (3D Printing Industry, 2019-03-04) | copyrighted, cited only | Ti-6Al-4V; 2.5 m x 1.5 m planar area; 200 layers of 7,000 tool-path points each; supports the two EJ200 engines; photo of a BAE Systems slide showing the deposited frame on its substrate plate (1600 x 1200 px), from which the layout is read |
| S3 | [How do you produce aircraft parts more efficiently? (story)](https://www.baesystems.com/en-uk/story/ai-tactics0) (BAE Systems, c. 2023) | copyrighted, cited only | WAAM development programme with Cranfield 'culminating in a Typhoon Rear Frame on display in Samlesbury' (search summary) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S2 states the planar area (2.5 m x 1.5 m), the alloy (Ti-6Al-4V), the layer count (200) and that the frame
   supports the two engines.
2. S2's photo of a BAE Systems slide shows the frame as deposited on a T-shaped substrate plate: two arches, each
   a ladder of two walls with cross ribs, rise from the outer ends, peak over the engines and meet a two-walled
   keel that runs down between them; a straight ladder chord crosses the arch tops and two posts rise above it;
   tabs stand on the arches and the keel.
3. The photo spans 1085 x 515 px. Its width is fitted to the stated 2.5 m (2.30 mm/px) and its height to 1.5 m
   (2.91 mm/px); at one scale it would read 1.19 m tall, so the slide photo is taken to be foreshortened.
4. Arches are circles through the outer end, the peak and the keel junction read off the photo; walls are 20 mm
   as deposited, 70 mm apart, 200 mm tall (200 layers at about 1 mm, est.), on a 12 mm web.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `plan_w` | 2500 mm | S2 (stated): 2.5 m x 1.5 m planar area; the frame spans 1085 px in S2's photo | +-5 % |
| `plan_h` | 1500 mm | S2 (stated); 515 px in S2's photo, so the photo's vertical is stretched 1.26x to fit — at the width's scale the photo reads 1.19 m tall (it is a slide photographed from below, est.) | +-20 % |
| `layers` | 200 - | S2 (stated): 200 layers |  |
| `wall_h` | 200 mm | est.: 200 layers at about 1 mm (Ti-6Al-4V plasma/TIG WAAM layers are about 1-2 mm) — height of the deposited walls off the web | +-50 % |
| `arch_end_x` | -1151 mm | S2 photo, outer end of each arch (px 120), moved 75 mm in so the outer wall and tabs stay inside the stated 2.5 m | +-60 mm |
| `arch_end_z` | 845 mm | S2 photo, outer end of each arch (px 400) | +-80 mm |
| `arch_peak_x` | -650 mm | S2 photo, top of each arch (px 370) | +-60 mm |
| `arch_peak_z` | 1392 mm | S2 photo, top of each arch (px 212) | +-80 mm |
| `junction_z` | 917 mm | S2 photo, where the arches meet the keel (px 375) | +-80 mm |
| `chord_z` | 1346 mm | S2 photo, straight top chord (px 228 at the center) | +-80 mm |
| `chord_half` | 926 mm | S2 photo, top chord ends (px 250 and 1100) | +-80 mm |
| `ladder_w` | 70 mm | S2 photo, the two walls of each arch about 28 px apart (est. across the curve) | +-25 mm |
| `wall_t` | 20 mm | S2 photo, walls about 9 px wide (as deposited) | +-50 % |
| `keel_w` | 70 mm | S2 photo, keel walls about 30 px apart | +-25 mm |
| `web_t` | 12 mm | est.: plausible, no published value (web left from the substrate plate after machining) | +-50 % |
| `n_ribs` | 8 count | S2 photo, cross ribs in each arch (about 8) | +-2 |
| `n_tabs` | 6 count | S2 photo, attachment tabs on the outside of each arch (about 6) | +-1 |
| `tab` | 60 mm | S2 photo, tabs about 25 x 25 px | +-20 mm |

## What the evidence pins down

- Ti-6Al-4V WAAM, 2.5 m x 1.5 m planar area, 200 layers (S2)
- the layout: two arches over the two EJ200 engines meeting a keel that runs down between them, a straight top chord across the arch tops, two posts above it, ladder sections with cross ribs and tabs (S2 photo)

## Still guessed

- the true vertical scale (the photo reads 1.19 m at the width's scale)
- wall height and thicknesses
- the machined final shape (the photo shows the frame as deposited on its substrate)
- whether the displayed part is a full frame or the upper half of one
- **Plausible, not from evidence:** wall height 200 mm (200 layers at about 1 mm, est.)
- **Plausible, not from evidence:** a 12 mm web under every wall, standing for what is left of the substrate plate after machining
- **Plausible, not from evidence:** circular arches through three points read from the photo; constant-width ladders and tabs

## Model and FT-1

- Bounding box 2462.3 × 212.0 × 1500.0 mm, volume 64378.2 cm³ (285195.3 g in Ti-6Al-4V by handbook density; 171889.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0313x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0313 (up axis y, height 212.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0145 (up axis y, height 212.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0084 (up axis y, height 212.0 mm)
- Fine features: smallest wall 0.376 mm at 0.0313 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a full-size 11 mm-tall slice across one arch ladder (two 20 mm walls, 70 mm apart, with a rib and the web, about 110 x 40 mm) on the T3 plate

## Printing it on FT-1

The frame is 2.5 m across, about 25 times larger than FT-1's plates; a scaled print would make every wall sub-
resolution. Print instead a full-size slice across one arch ladder (two walls, a cross rib and the web) on the T3
plate. WAAM walls are machined after deposition, so an LPBF coupon only stands in for the final machined geometry.
