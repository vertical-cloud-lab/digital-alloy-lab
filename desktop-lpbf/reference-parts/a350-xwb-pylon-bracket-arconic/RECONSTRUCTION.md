# A350 XWB engine pylon titanium bracket (clevis bracket envelope): reconstruction

Small structural bracket inside the engine pylon that joins wing and engine; the first titanium AM part installed into a serial Airbus aircraft (2017).

Catalog row `a350-xwb-pylon-bracket-arconic` in [`../catalog.md`](../catalog.md). Process LPBF, material Ti-6Al-4V. **Fidelity D**: no dimensions or drawings are published; only press photos (S1 to S3). The envelope and the clevis-bracket form are typical for a pylon fitting and are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`a350-xwb-pylon-bracket-arconic.step`](a350-xwb-pylon-bracket-arconic.step), [`a350-xwb-pylon-bracket-arconic.stl`](a350-xwb-pylon-bracket-arconic.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [First titanium 3D-printed part installed into serial production aircraft](https://airbus.com/en/newsroom/press-releases/2017-09-first-titanium-3d-printed-part-installed-into-serial-production) (Airbus, 2017-09-13) | copyrighted, cited only | context and stated facts only; no image committed |
| S2 | [Arconic and Airbus achieve 3D printing first (via search summary)](https://arconic.com/-/arconic-and-airbus-achieve-3d-printing-first) (Arconic, 2017-09) | copyrighted, cited only | context and stated facts only; no image committed |
| S3 | [Pioneering bionic 3D printing](https://www.airbus.com/en/newsroom/news/2016-03-pioneering-bionic-3d-printing) (Airbus, 2016-03-03) | copyrighted, cited only | context and stated facts only; no image committed |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

No geometry is published. A generic clevis bracket envelope (160 x 90 mm base, two 10 mm lugs with a 20 mm pin bore, two ribs, pocketed underside) stands in, sized to a typical pylon fitting.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `base_len` | 160 mm | est.: plausible, no published value; pylon fittings of this type are about 15 cm | +-40 % |
| `base_w` | 90 mm | est.: plausible, no published value | +-40 % |
| `base_t` | 10 mm | est.: plausible, no published value | +-50 % |
| `lug_h` | 60 mm | est.: plausible, no published value | +-40 % |
| `lug_t` | 10 mm | est.: plausible, no published value | +-50 % |
| `lug_gap` | 24 mm | est.: plausible, no published value | +-50 % |
| `pin_dia` | 20 mm | est.: plausible, no published value | +-40 % |
| `bolt_dia` | 8.5 mm | est.: plausible, no published value | +-30 % |
| `rib_t` | 4 mm | est.: plausible, no published value | +-50 % |
| `skin_pocket` | 3 mm | est.: plausible, no published value | +-50 % |

## What the evidence pins down

- Arconic and Airbus say it is a titanium bracket in the A350 XWB engine pylon, printed by LPBF

## Still guessed

- every dimension; the real part is likely organic with thin ribs
- **Plausible, not from evidence:** the whole shape: a base plate, two pin lugs, ribs and underside lightening pockets (press photos show an organic, topology-optimized bracket with no dimension)

## Model and FT-1

- Bounding box 160.1 × 90.1 × 74.0 mm, volume 155.9 cm³ (690.5 g in Ti-6Al-4V by handbook density; 416.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.203x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.149 (up axis z, height 73.96 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.203 (up axis z, height 73.96 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.13 (up axis y, height 90.0 mm)
- Fine features: none flagged
- Full-size section that fits: a 100 x 50 mm cut of the 10 mm pocketed base plate (3 mm skin, 4 mm ribs) at full size on T3

## Printing it on FT-1

At 160 x 90 x 74 mm the bracket does not fit full size; the whole part goes on the D40 plate at about 0.2 scale (the 20 mm pin bore becomes 4 mm, the 4 mm ribs 0.8 mm). Better: print the pocketed base-plate section (100 x 50 x 10 mm) full size on T3 to test the 3 mm skin over pockets. Ti-6Al-4V is not an FT-1 alloy yet; use AlSi10Mg or 316L for geometry.
