# Safran Arrano spinning-flame combustor fuel injector (one-piece SLM, H160): reconstruction

Main fuel injector of the Arrano turboshaft's spinning-flame (gyratory) reverse-flow annular combustor: mounted through the combustor casing by its two-bolt flange, it takes compressor air in through the windows and injects fuel and air tangentially, so each flame lights the next injector's; start injectors are merged into the main ones (S2). Printed in one piece at Safran's Bordes plant for test and production engines (S1).

Catalog row `safran-arrano-fuel-injector-nozzle` in [`../catalog.md`](../catalog.md). Process LPBF (SLM), material IN625. **Fidelity D**: shape from one press photo of the printed injector (S2 Fig. 10, copyrighted): flange, tube with windows, dome with a tilted atomizer face; proportions +-10 %; absolute scale assumes M5 flange bolts (+-25 %); the internal fuel and air passages are plausible, not published.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`safran-arrano-fuel-injector-nozzle.step`](safran-arrano-fuel-injector-nozzle.step), [`safran-arrano-fuel-injector-nozzle.stl`](safran-arrano-fuel-injector-nozzle.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Safran Turbomeca Invests in AM for Helicopter Engines](https://www.digitalengineering247.com/article/safran-turbomeca-invests-in-am-for-helicopter-engines/additive-manufacturing) (Digital Engineering 24/7, 2015-01-19) | copyrighted, cited only | Arrano test and production engines get SLM fuel injector nozzles; one piece instead of dozens; nickel superalloy powder, 20-100 um layers; one qualified SLM machine at Bordes (via search excerpt) |
| S2 | [The Safran Helicopter Engine Spinning Flame Combustor Concept to Meet Customer Needs](https://dspace-erf.nlr.nl/server/api/core/bitstreams/af0d0c39-2cde-40ad-9cdf-3193f03e8251/content) (Safran Helicopter Engines, 42nd European Rotorcraft Forum, Lille, 2016) | copyrighted, cited only | Fig. 10 photo of the AM spinning-flame injector (right) beside a conventional one (left); text: reverse-flow annular combustor around the HP turbine, radial/tangential fuel and tangential air injection, start injectors integrated into the main injectors (dual fuel circuits), series injectors made by laser powder fusion, 11 injector versions before first flight (2016-01-27) |
| S3 | [Safran Arrano (EASA TCDS E.095 data as summarized)](https://en.wikipedia.org/wiki/Safran_Arrano) (Wikipedia, 2026) | CC BY-SA 4.0 (text) | engine envelope 1,219 mm long, 817 x 623 mm, 175 kg dry; two-stage centrifugal compressor; reverse-flow combustor |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. The only geometry is S2 Fig. 10, a photo (view about 15 deg above horizontal). Measured on a 3x zoom: tube
   315 px, bolt holes about 60 px, dome top 590 px above the flange, flange 670 px, windows 130 px tall.
2. Scale from assuming M5 clearance holes (5.3 mm): tube 27.8 mm, 52 mm tall, flange 59 mm (+-25 %).
3. The dome is a hemisphere on the tube, cut by a plane tilted 40 deg leaving a 19.5 mm face; the atomizer boss
   (9.5 mm) and the air annulus round it (15 mm) are read off the face.
4. Internal passages (central fuel stem with a 2 mm bore, swirl chamber, 1 mm orifice) are plausible only.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `bolt_hole` | 5.3 mm | assumed: M5 clearance holes in the two-bolt flange (S2 Fig. 10, about 60 px) | M4 or M6 would scale everything by 0.85 or 1.2 |
| `tube_od` | 27.8 mm | S2 Fig. 10, 315 px against the 60 px holes | +-25 % |
| `tube_wall` | 1.5 mm | est. | +-0.5 |
| `height` | 52.1 mm | S2 Fig. 10, flange to the top of the dome 590 px | +-25 % |
| `flange_len` | 59.2 mm | S2 Fig. 10, flange 670 px across | +-25 % |
| `flange_w` | 26 mm | est.: about 0.95 x the tube, S2 Fig. 10 (foreshortened) | +-6 |
| `flange_t` | 3.5 mm | S2 Fig. 10, about 0.12 x the tube | +-1 |
| `bolt_spacing` | 44 mm | S2 Fig. 10, holes near the flange ends | +-8 |
| `window_count` | 4 count | S2 Fig. 10, two windows on the visible half | +-1 |
| `window_h` | 11.5 mm | S2 Fig. 10, 130 px | +-25 % |
| `window_w` | 12 mm | S2 Fig. 10, about 0.45 x the tube around the circumference | +-3 |
| `window_z` | 22.5 mm | S2 Fig. 10, window centers 255 px below the dome top | +-25 % |
| `face_tilt` | 40 deg | S2 Fig. 10, the dome's flat face tilts about 40 deg (tangential injection, S2 text) | +-10 deg |
| `face_dia` | 19.5 mm | S2 Fig. 10, flat face about 0.7 x the tube | +-4 |
| `atomizer_boss` | 9.5 mm | S2 Fig. 10, atomizer about 0.34 x the tube | +-2 |
| `air_annulus_od` | 15 mm | S2 Fig. 10, the darker ring round the atomizer | +-3 |
| `fuel_stem` | 6 mm | plausible: central stem carrying fuel from the flange to the atomizer | unknown |
| `fuel_bore` | 2 mm | plausible | unknown |
| `orifice` | 1 mm | plausible pressure-swirl orifice | unknown |

## What the evidence pins down

- the outside: two-bolt flange, plain machined tube, two-plus windows high on the tube, as-built dome with a flat face tilted about 40 deg carrying the atomizer (S2 Fig. 10)
- tangential injection and dual fuel circuits per injector (S2 text)
- one SLM piece replacing dozens of parts, nickel superalloy, 20-100 um layers (S1)

## Still guessed

- absolute size (bolt size assumed)
- number of injectors per engine (S2: fewer than a conventional combustor; not stated)
- the second (start) fuel circuit and cooling features
- **Plausible, not from evidence:** the internal layout: air enters the tube through the windows and leaves through an annulus round the atomizer boss; fuel rises in a central stem to a swirl chamber and orifice (one circuit drawn; S2 says the series injectors have two)
- **Plausible, not from evidence:** 4 windows (2 visible)
- **Plausible, not from evidence:** flange width and plan shape
- **Plausible, not from evidence:** material IN625 (S1: nickel superalloy, grade not given)

## Model and FT-1

- Bounding box 59.2 × 28.3 × 52.3 mm, volume 13.0 cm³ (110.0 g in IN625 by handbook density; 34.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.52x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.396 (up axis y, height 27.8 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.52 (up axis y, height 27.8 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.302 (up axis y, height 27.8 mm)
- Fine features: smallest channel/hole 0.52 mm at 0.52 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the dome and tilted face (28 mm across, top 15 mm) on the D40 plate, or the whole injector at 0.28x

## Printing it on FT-1

The injector (59 x 28 x 52 mm) is too tall for FT-1 whole, but the part that makes it hard to make is the top:
the as-built dome with its tilted face, the atomizer boss and the air annulus. A 15 mm cap cut off the top
(28 mm across) fits the D40 plate full size, dome up, which is how the dome would build without supports.
The window tops are 12 mm-wide flat overhangs: fillet them or arch them for a print.
