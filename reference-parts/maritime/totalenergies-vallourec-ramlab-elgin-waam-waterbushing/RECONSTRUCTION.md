# WAAM waterbushing for the HPHT EIG well, Elgin-Franklin field (Vallourec, RAMLAB, TotalEnergies): reconstruction

Pressure-containing drilling component used to counter hydrocarbon kicks in a live HPHT well; the first pressure-containing WAAM part on a live offshore well (S1).

Catalog row `totalenergies-vallourec-ramlab-elgin-waam-waterbushing` in [`../catalog.md`](../catalog.md). Process WAAM (wire-arc DED), heat treated, machined, material HSLA steel. **Fidelity D**: S1 gives only the height (about 1.2 m) and the mass (220 kg); the stepped, flanged tube is a typical well tubular shape with diameters and bore fitted to that mass.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `totalenergies-vallourec-ramlab-elgin-waam-waterbushing.step` and `totalenergies-vallourec-ramlab-elgin-waam-waterbushing.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Wire arc additive manufacturing review (Materials 18:3353)](https://doi.org/10.3390/ma18143353) (MDPI Materials, 2025-07) | CC BY 4.0 | WAAM waterbushing, about 1.2 m high, 220 kg, EIG well, February 2021, more than 150 tests: height and mass |
| S2 | [Edison Scientific search summary (this repo)](edison/more-parts-asia-offshore-repair/answer.md) (Edison Scientific, 2026-12-17) | search summary (this repo) | table row 4 and paragraph |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A stepped revolved tube in plain CadQuery: lower spigot, body, upper collar with chamfers, through bore with a wider upper counterbore, four radial ports. Only the 1.2 m height and the 220 kg mass are published (S1); the body is drawn at a 9-5/8 in casing size and the bore was fitted so the modeled mass matches 220 kg. The real part's internal profile is not shown anywhere.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `H` | 1200 mm | S1 text: 'about 1.2 m high' | +-5 % |
| `mass` | 220 kg | S1 text: 220 kg | stated |
| `body_od` | 244.5 mm | est.: 9-5/8 in casing OD, a usual size for HPHT well tubulars; no dimension of the part is published | +-25 % |
| `collar_od` | 330 mm | est.: upper load collar about 1.35 x the body OD | +-25 % |
| `collar_h` | 70 mm | est.: collar about 0.3 body OD thick | +-30 % |
| `foot_od` | 219.1 mm | est.: lower spigot, one pipe size down (8-5/8 in) | +-25 % |
| `foot_h` | 160 mm | est.: lower spigot length | +-40 % |
| `bore` | 176 mm | est.: fitted so the solid's mass matches S1's 220 kg (wall about 30 mm on the body) | +-20 % |
| `bore_up` | 200 mm | est.: upper counterbore (landing and seal profile area), 25 mm deeper than the bore | +-20 % |
| `bore_up_h` | 220 mm | est.: depth of the upper counterbore | +-40 % |
| `port_d` | 25 mm | est.: four radial test and relief ports in the collar | +-30 % |

## What the evidence pins down

- WAAM, about 1.2 m high, 220 kg, pressure-containing, deployed on the EIG HPHT well in February 2021 (S1)
- more than 150 tests, heat treatment verified (S1)

## Still guessed

- every diameter and the bore
- the internal profile
- steel grade
- **Plausible, not from evidence:** stepped tube with an upper load collar, a lower spigot and a bore with an upper counterbore
- **Plausible, not from evidence:** four radial ports in the collar
- **Plausible, not from evidence:** steel grade (S1: not published; low-alloy steel drawn)
- **Plausible, not from evidence:** all diameters (a 9-5/8 in casing size is assumed)

## Model and FT-1

- Bounding box 330.0 × 330.0 × 1200.0 mm, volume 26644.2 cm³ (209157.2 g in HSLA steel by handbook density; 71140.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0333x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0333 (up axis x, height 330.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0291 (up axis y, height 330.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0169 (up axis y, height 330.0 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 11 mm ring slice of the collar (330 mm OD) is wider than T3's 51 mm; print a 1:8 model of the whole part (about 150 mm tall: too tall), or a 1:12 model (100 mm) on D40

## Printing it on FT-1

At full size 1.2 m and 220 kg, far beyond FT-1. A 1:25 model (48 mm tall, 13 mm across) on D40 shows the stepped form; a coupon of the WAAM steel would test the deposition, not the part.

## Notes

Material is a guess (S1: steel, grade not published); the density used is that of a low-alloy steel. Possibly overlaps the energy thread (issue 578).
