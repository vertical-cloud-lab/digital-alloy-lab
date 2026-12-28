# Honeywell ATF3-6 bearing housing (envelope reconstruction): reconstruction

Bearing housing of the Honeywell ATF3-6 turbofan (Falcon 20 business jet); the first 3D-printed flight-critical engine component FAA-certified for Honeywell, with lead time cut from about two years to two weeks (S1).

Catalog row `honeywell-atf3-6-bearing-housing` in [`../catalog.md`](../catalog.md). Process LPBF, material not named (a nickel or steel alloy is likely). **Fidelity D**: the only public facts are the engine, the part type and the lead-time claim; size and shape are a plausible ring, hub and strut housing.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`honeywell-atf3-6-bearing-housing.step`](honeywell-atf3-6-bearing-housing.step), [`honeywell-atf3-6-bearing-housing.stl`](honeywell-atf3-6-bearing-housing.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Honeywell receives FAA certification for its first 3D printed flight-critical engine component](https://3dprintingindustry.com/news/honeywell-receives-faa-certification-for-its-first-3d-printed-flight-critical-engine-component-174980/) (3D Printing Industry, 2020-08-27) | copyrighted, cited only | the part and engine; lead time cut from about two years to two weeks; no dimensions |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

No dimensions are public. A 300 mm outer ring, a 140 mm hub and eight struts are a typical bearing-housing architecture drawn at a plausible size (grade D).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `ring_od` | 300 mm | est.: ATF3 is a small turbofan for the Falcon 20, about 0.8 m casing; bearing housing taken as 0.3 m | +-80 mm |
| `ring_wall` | 3 mm | est.: plausible for this part type, not published | +-1 mm |
| `ring_len` | 70 mm | est.: plausible for this part type, not published | +-25 mm |
| `hub_od` | 140 mm | est.: plausible for this part type, not published | +-40 mm |
| `hub_wall` | 4 mm | est.: plausible for this part type, not published | +-2 mm |
| `hub_len` | 110 mm | est.: plausible for this part type, not published | +-30 mm |
| `strut_n` | 8 count | est.: plausible for this part type, not published | +-4 |
| `strut_chord` | 40 mm | est.: plausible for this part type, not published | unknown |
| `strut_thk` | 7 mm | est.: plausible for this part type, not published | unknown |
| `oil_hole` | 3 mm | est.: plausible for this part type, not published | unknown |

## What the evidence pins down

- a bearing housing for the ATF3-6 engine, FAA-certified AM in 2020

## Still guessed

- all dimensions
- alloy
- strut count and shape
- oil passages
- **Plausible, not from evidence:** 300 mm ring, 140 mm hub, 8 lens-section struts and every size
- **Plausible, not from evidence:** oil feed holes

## Model and FT-1

- Bounding box 300.8 × 300.0 × 110.8 mm, volume 522.5 cm³ (None g in not named (a nickel or steel alloy is likely) by handbook density; 1395.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.119x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.1 (up axis z, height 110.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.119 (up axis z, height 110.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0693 (up axis z, height 110.0 mm)
- Fine features: smallest wall 0.358 mm at 0.119 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.358 mm at 0.119 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 60 x 40 mm arc of the ring with one strut root at full size on the T3 plate

## Printing it on FT-1

At 300 mm across the housing is far beyond FT-1 (best whole-part scale about 0.1x). Print a full-size sector: one strut with its hub and ring wall (3 mm walls, 7 mm strut) on the T3 plate.
