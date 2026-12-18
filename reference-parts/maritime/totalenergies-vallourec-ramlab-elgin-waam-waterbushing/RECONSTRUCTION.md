# WAAM waterbushing for the HPHT EIG well, Elgin-Franklin field (Vallourec, RAMLAB, TotalEnergies): reconstruction

Pressure-containing drilling component used to counter hydrocarbon kicks in a live HPHT well; the first pressure-containing WAAM part on a live offshore well (S1).

Catalog row `totalenergies-vallourec-ramlab-elgin-waam-waterbushing` in [`../catalog.md`](../catalog.md). Process WAAM (wire-arc DED), heat treated, machined, material HSLA steel. **Fidelity C**: the outline (red lifting head with a through hole, neck, cone, body) is scaled from Vallourec's photo of the whole part (S4) at 1.212 mm/px, from the stated 1.2 m height (S1, S3) against the part's 990 px in the enlarged crop (+-8 %); the inside (a blind bore fitted to the stated 220 kg), the steel grade and the through-hole size are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `totalenergies-vallourec-ramlab-elgin-waam-waterbushing.step` and `totalenergies-vallourec-ramlab-elgin-waam-waterbushing.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Wire arc additive manufacturing review (Materials 18:3353)](https://doi.org/10.3390/ma18143353) (MDPI Materials, 2025-07) | CC BY 4.0 | WAAM waterbushing, about 1.2 m high, 220 kg, EIG well, February 2021, more than 150 tests: height and mass |
| S2 | [Edison Scientific search summary (this repo)](../edison/more-parts-asia-offshore-repair/answer.md) (Edison Scientific, 2026-12-17) | search summary (this repo) | table row 4 and paragraph |
| S3 | [World's first 3D-printed waterbushing deployed by TotalEnergies and Vallourec (success story)](https://www.vallourec.com/app/uploads/sites/2/2023/09/TotalEnergies_AdditiveManufacturing_success_story.pdf) (Vallourec, 2021-05) | copyrighted, cited only | '1.2 meters high and weighs 220kg'; first pressure-containing WAAM component; EIG HP/HT well, Elgin-Franklin; the usual waterbushing is machined from forged bar; delivered in just over a year |
| S4 | [Vallourec 3D prints the energy sector's first oil rig safety component (photo 'The 3D-printed water bushing on board the EIG Elgin-Franklin rig')](https://3dprintingindustry.com/news/vallourec-3d-prints-the-energy-sectors-first-oil-rig-safety-component-189516/) (3D Printing Industry (photo via Vallourec/Total), 2021-05) | copyrighted, cited only | photo (788 x 592 px; the same file is the lead image of Vallourec's own news page) of the finished part standing upright, whole, side-on on a deck plate: a red lifting head with a through hole, a straight neck, a cone and a wider body, black with a pink band at the foot |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

S4's photo shows the part whole and upright. In a 4x crop (x 230-350, y 280-550) it spans 990 px from the top of the red head to the foot, which with 1.2 m (S1, S3) is 1.212 mm/px; the head (135 px, 115 px wide, with a lifting hole), neck (320 px long, 115 px wide), cone (155 px) and body (380 px long, 223 px wide) are scaled from it and revolved. The inside is not shown: a blind bore from the foot, 180 mm across, has its depth solved in `build.py` so the steel solid weighs 220 kg (see `bore_depth`).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `H` | 1201 mm | S1, S3 (stated: 1.2 m high); the whole part spans 990 px in the enlarged crop, 1.212 mm/px | +-5 % |
| `mass` | 220 kg | S1, S3 (stated: 220 kg) | stated |
| `body_od` | 270 mm | S4 photo: body 223 px across (x 112 to 335) at 1.212 mm/px | +-25 mm |
| `body_h` | 461 mm | S4 photo: straight body from the foot (y 1045) to the shoulder (y 665), 380 px | +-40 mm |
| `cone_h` | 188 mm | S4 photo: cone from the shoulder (y 665) up to the neck (y 510), 155 px | +-30 mm |
| `neck_od` | 139 mm | S4 photo: neck 115 px across (x 160 to 275) | +-12 mm |
| `neck_h` | 388 mm | S4 photo: neck from y 510 to y 190, 320 px | +-40 mm |
| `head_od` | 139 mm | S4 photo: red head as wide as the neck, 115 px | +-12 mm |
| `head_h` | 164 mm | S4 photo: red head from y 190 to the top (y 55), 135 px | +-20 mm |
| `eye_d` | 36 mm | S4 photo: lifting hole through the head, about 30 px across (a chain shackle passes through it) | +-12 mm |
| `bore_d` | 180 mm | est.: blind bore from the foot (the inside is not visible); wall about 45 mm in the body | +-40 mm |
| `bore_depth` | 511 mm | S1 mass: depth solved so the steel solid weighs 220 kg — filled in at build time | +-30 % |

## What the evidence pins down

- WAAM, about 1.2 m high, 220 kg, pressure-containing, deployed on the EIG HPHT well in February 2021 (S1, S3)
- more than 150 tests, heat treatment verified (S1)
- a bottle shape: a lifting head, a straight neck about 140 mm across, a cone, and a body about 270 mm across (S4 photo)

## Still guessed

- the inside (bore, threads, seal profile)
- steel grade
- the head's exact shape
- **Plausible, not from evidence:** a blind bore from the foot, 180 mm across, its depth solved from the 220 kg
- **Plausible, not from evidence:** steel grade (not published; low-alloy steel drawn)
- **Plausible, not from evidence:** the pink band at the foot is a coating or a protector, not a feature (not modeled)

## Model and FT-1

- Bounding box 269.8 × 269.9 × 1201.0 mm, volume 28013.7 cm³ (219907.4 g in HSLA steel by handbook density; 74796.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0408x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0408 (up axis x, height 269.83 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0293 (up axis y, height 269.92 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.017 (up axis y, height 269.92 mm)
- Fine features: none flagged
- Full-size section that fits: a 1:12 model of the whole part (100 mm tall, 22 mm across) on D40; a full-size ring slice of the body (270 mm OD) is wider than T3

## Printing it on FT-1

At full size 1.2 m and 220 kg, far beyond FT-1. A 1:25 model (48 mm tall, 11 mm across) on D40 shows the bottle form; a coupon of the WAAM steel would test the deposition, not the part.

## Notes

The pink band at the foot of S4's photo is not modeled. Material is a guess (S1: steel, grade not published); the density used is that of a low-alloy steel. Possibly overlaps the energy thread (issue 578).
