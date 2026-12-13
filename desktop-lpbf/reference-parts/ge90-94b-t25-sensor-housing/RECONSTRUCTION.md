# GE90-94B T25 sensor housing (envelope reconstruction): reconstruction

Houses the compressor-inlet temperature and pressure sensor (T25) of the GE90-94B and shields it from icing and airflow; the first additively made part FAA-cleared to fly in a GE commercial jet engine (S1).

Catalog row `ge90-94b-t25-sensor-housing` in [`../catalog.md`](../catalog.md). Process LPBF, material cobalt-chrome. **Fidelity D**: only 'fist-sized', the material and the function are public; the shape is a plausible flanged hollow strut scaled to a fist (hand ~85 mm palm width).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ge90-94b-t25-sensor-housing.step`](ge90-94b-t25-sensor-housing.step), [`ge90-94b-t25-sensor-housing.stl`](ge90-94b-t25-sensor-housing.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [The FAA cleared the first 3D printed part to fly in GE jet engines](https://www.ge.com/news/reports/the-faa-cleared-the-first-3d-printed-part-to-fly-2) (GE Reports, 2015-04-14) | copyrighted, cited only | fist-sized; cobalt-chrome; in the high-pressure compressor inlet; photo of the housing held in a hand (not committed) |
| S2 | [GE Begins Retrofitting 400 GE90 Jet Engines With First Ever 3D Printed Component, A Sensor Housing](https://3dprint.com/58327/ge90-3d-print-sensor-housing/) (3DPrint.com, 2015) | copyrighted, cited only | function: shields the T25 sensor electronics from icing and airflow |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Overall size from the 'fist-sized' wording and the photo in S1 (copyrighted, not committed), scaled from an 85 mm palm width. Everything else is a plausible type-shape: a bolted flange with a hollow elliptical strut and two airflow windows. No drawings are public.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `flange_w` | 60 mm | S1 photo in a hand, fist-sized: scaled from a ~85 mm palm width | +-15 mm |
| `flange_d` | 40 mm | S1 photo, scaled from the hand | +-10 mm |
| `flange_t` | 4 mm | est.: plausible for this part type, not published | +-2 mm |
| `bolt_dia` | 5 mm | est.: plausible for this part type, not published | +-1 mm |
| `strut_chord` | 30 mm | S1 photo, scaled from the hand | +-8 mm |
| `strut_thk` | 16 mm | S1 photo, scaled from the hand | +-5 mm |
| `strut_h` | 55 mm | S1 photo, scaled from the hand (overall fist-sized, about 90 mm) | +-15 mm |
| `wall` | 1.5 mm | est.: plausible for this part type, not published | unknown |
| `inlet_w` | 8 mm | est.: plausible for this part type, not published | unknown |
| `inlet_h` | 14 mm | est.: plausible for this part type, not published | unknown |

## What the evidence pins down

- fist-sized overall (about 60 x 40 x 60 mm)
- cobalt-chrome LPBF, first AM part cleared to fly in a GE commercial engine

## Still guessed

- every dimension beyond overall size
- the real shape (streamlined body, anti-ice passages, connector features)
- **Plausible, not from evidence:** flanged hollow streamlined strut with a sensor cavity and two inlet windows
- **Plausible, not from evidence:** wall thickness, bolt pattern

## Model and FT-1

- Bounding box 60.0 × 40.0 × 59.7 mm, volume 13.7 cm³ (None g in cobalt-chrome by handbook density; 36.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.375x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.275 (up axis y, height 40.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.375 (up axis y, height 40.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.272 (up axis y, height 40.0 mm)
- Fine features: none flagged
- Full-size section that fits: the full part: 60 x 40 mm footprint, 59 mm tall, best whole-part scale 0.375x on D40, lying on its side, or print the flange plus the lower 10 mm of the strut at full size

## Printing it on FT-1

Footprint fits the T3 plate but 59 mm is taller than the 11 mm builds, so the whole part needs about 0.2x standing, 0.375x lying on its side on D40 (1.5 mm walls fall to 0.4 mm). At full size, print the flange with the lowest 8 mm of the hollow strut (wall, cavity and bolt holes) on the T3 plate.
