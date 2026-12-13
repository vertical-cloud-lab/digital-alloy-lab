# CoAspire RAACM cruise missile airframe (printed fuselages, wings and fins by Divergent DAPS; USAF; flight-tested 2025): reconstruction

The airframe of CoAspire's Rapidly Adaptable Affordable Cruise Missile, an air-launched, precision-guided cruise missile in the 500 lb bomb size class, built under a U.S. Air Force contract. Divergent designed and printed the fuselages, wings and fins with its Adaptive Production System; the first deliveries came within 10 weeks and a flight test that met all requirements followed within 14 weeks (S1).

Catalog row `divergent-coaspire-raacm-airframe` in [`../catalog.md`](../catalog.md). Process LPBF (est.; source says industrial 3D printing), material AlSi10Mg. **Fidelity D**: S1 gives only the size class (MK-82 / GBU-38) and that the fuselages, wings and fins are printed; every dimension and the layout are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`divergent-coaspire-raacm-airframe.step`](divergent-coaspire-raacm-airframe.step), [`divergent-coaspire-raacm-airframe.stl`](divergent-coaspire-raacm-airframe.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [CoAspire and Divergent Technologies achieve rapid development and successful flight test for RAACM](https://3dprintingindustry.com/news/coaspire-and-divergent-technologies-achieve-rapid-development-and-successful-flight-test-for-raacm-239410/) (3D Printing Industry, 2025-05-12) | copyrighted, cited only | fuselages, wings and fins in 10 weeks; flight test in 14 weeks; MK-82 / GBU-38 size class; DAPS |
| S2 | [America's arsenal of tomorrow: Divergent 3D-prints cruise missiles](https://www.axios.com/2026/03/23/divergent-3d-printing-missiles-pentagon) (Axios, 2026-03-23) | copyrighted, cited only | cost context |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 names the size class (MK-82 / GBU-38). The body is drawn at the MK-82 diameter (273 mm) and a 2.2 m length.
2. Ogive nose (380 mm), boat tail (250 mm), 3 mm skin with ring frames every 300 mm (est.).
3. One deployed pop-out wing (1.5 m span, 200 mm chord) and four X tail fins (est.).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `body_dia` | 273 mm | est.: MK-82 body diameter (10.75 in), the size class S1 names | +-40 mm |
| `length` | 2200 mm | est.: MK-82 / GBU-38 length class (S1 names the class) | +-300 mm |
| `skin` | 3 mm | est.: printed aluminum skin | +-1.5 mm |
| `nose_len` | 380 mm | est.: ogive nose | +-100 mm |
| `tail_len` | 250 mm | est.: boat tail | +-80 mm |
| `frame_pitch` | 300 mm | est.: internal ring frames | +-100 mm |
| `frame_depth` | 15 mm | est. | +-5 mm |
| `wing_span` | 1500 mm | est.: deployed span of pop-out wings | +-400 mm |
| `wing_chord` | 200 mm | est. | +-60 mm |
| `wing_t` | 20 mm | est.: about 10 % thick | +-6 mm |
| `fin_span` | 200 mm | est.: four tail fins in an X | +-60 mm |
| `fin_root` | 250 mm | est. | +-60 mm |
| `fin_tip` | 140 mm | est. | +-50 mm |
| `fin_t` | 8 mm | est. | +-3 mm |

## What the evidence pins down

- printed fuselage, wing and fin structures by Divergent (S1)
- MK-82 / GBU-38 size class (S1)

## Still guessed

- all geometry
- how the fuselage is split into printed segments and joined
- material
- **Plausible, not from evidence:** every dimension (MK-82 class)
- **Plausible, not from evidence:** a single pop-out wing on top and four X tail fins
- **Plausible, not from evidence:** a thin skin with ring frames (the real structure is likely a printed node-and-panel assembly)
- **Plausible, not from evidence:** AlSi10Mg: the material is not public

## Model and FT-1

- Bounding box 1500.0 × 481.5 × 2200.0 mm, volume 11651.5 cm³ (31109.4 g in AlSi10Mg by handbook density; 31109.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0228x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0228 (up axis y, height 481.54 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0162 (up axis y, height 481.54 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0094 (up axis x, height 1500.0 mm)
- Fine features: smallest wall 0.0684 mm at 0.0228 scale: BELOW FT-1's resolution (< 0.2 mm, est.)
- Full-size section that fits: a full-size 11 mm slice of the skin and one ring frame (a 100 mm arc) on the T3 plate

## Printing it on FT-1

At about 2.2 m long the airframe is far beyond FT-1; the whole missile fits only at 0.02x. A full-size 11 mm slice
of the skin and a ring frame shows the wall at true thickness.
