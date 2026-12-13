# A350 NLG proximity sensor bracket (topology-optimized bracket envelope): reconstruction

Holds the proximity sensor that detects gear position on the A350 nose landing gear; first titanium AM system part qualified on an Airbus aircraft.

Catalog row `liebherr-a350-nlg-proximity-sensor-bracket` in [`../catalog.md`](../catalog.md). Process LPBF, material Ti-6Al-4V. **Fidelity D**: no dimensions or drawings are published (press photos only, S1). Size and shape are typical for a landing-gear sensor bracket.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`liebherr-a350-nlg-proximity-sensor-bracket.step`](liebherr-a350-nlg-proximity-sensor-bracket.step), [`liebherr-a350-nlg-proximity-sensor-bracket.stl`](liebherr-a350-nlg-proximity-sensor-bracket.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Liebherr-Aerospace starts serial production of 3D printed components](https://www.aviationpros.com/aircraft-maintenance-technology/aircraft-technology/maintenance-providers/accessory-maintenance/press-release/12440689/liebherr-aerospace-transportation-sas-liebherr-aerospace-starts-serial-production-of-3d-printed-components) (Liebherr, 2019-01-17) | copyrighted, cited only | context and stated facts only; no image committed |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Envelope and form are estimates: an L bracket 70 x 34 mm with a 48 mm arm, an M12 sensor bore, two 6.5 mm bolt holes, a gusset and a relieved underside.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `base_l` | 70 mm | est.: plausible, no published value | +-40 % |
| `base_w` | 34 mm | est.: plausible, no published value | +-40 % |
| `base_t` | 6 mm | est.: plausible, no published value | +-50 % |
| `arm_h` | 48 mm | est.: plausible, no published value | +-40 % |
| `arm_t` | 6 mm | est.: plausible, no published value | +-50 % |
| `sensor_dia` | 12.5 mm | est.: plausible, no published value; an M12 proximity sensor needs a 12 to 12.5 mm hole | +-10 % |
| `bolt_dia` | 6.5 mm | est.: plausible, no published value | +-30 % |

## What the evidence pins down

- Liebherr says the bracket is the first Airbus system part qualified for titanium AM, on the A350 nose landing gear; reports give it as stiffer and lighter than the machined original

## Still guessed

- all dimensions; the real part is likely a freeform organic shape
- **Plausible, not from evidence:** the L shape, 12.5 mm sensor hole, two bolt holes and a gusset, in sensor-bracket proportions

## Model and FT-1

- Bounding box 70.0 × 34.1 × 54.0 mm, volume 24.7 cm³ (109.4 g in Ti-6Al-4V by handbook density; 65.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.439x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.324 (up axis y, height 34.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.439 (up axis y, height 34.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.278 (up axis z, height 54.0 mm)
- Fine features: none flagged
- Full-size section that fits: the 70 x 34 x 6 mm base plate with its bolt holes and 2.5 mm underside slot, full size on T3

## Printing it on FT-1

At 70 x 34 x 54 mm the bracket does not fit T3 (11 mm builds) at full size; the whole part goes on D40 at about 0.44 scale (the 12.5 mm sensor bore becomes 5.5 mm, the 6 mm walls 2.6 mm), both fine. Print the base plate (70 x 34 x 6 mm) full size on T3 as the section. Titanium is not an FT-1 alloy yet; use AlSi10Mg or 316L.
