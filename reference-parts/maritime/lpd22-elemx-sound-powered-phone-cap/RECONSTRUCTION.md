# Sound-powered phone cap, USS San Diego (LPD 22): aluminum on an ElemX (scalloped round cap, size from a photo): reconstruction

Protective cap for a sound-powered telephone jack or outlet (est. from the name).

Catalog row `lpd22-elemx-sound-powered-phone-cap` in [`../catalog.md`](../catalog.md). Process ADDiTEC ElemX liquid-metal printing (aluminum wire), aboard (S1), material AlSi10Mg. **Fidelity C**: the outline and features are read from the sailor's photo (S2); the size is scaled from finger widths (+-15 %); wall and rim height are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `lpd22-elemx-sound-powered-phone-cap.step` and `lpd22-elemx-sound-powered-phone-cap.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [3D printing creates new possibilities onboard USS San Diego (LPD 22)](https://www.dvidshub.net/news/469181/3d-printing-creates-new-possibilities-onboard-uss-san-diego) (US Navy via DVIDS, 2024-04-04) | US-gov public domain | the ElemX printer and the aluminum parts printed aboard (phone cap, test fitting, toggle pins, nozzle covers) |
| S2 | [Sailor shows an aluminum sound-powered phone cap (DVIDS image 8360265)](https://www.dvidshub.net/image/8360265/3d-printing-creates-new-possibilities-onboard-uss-san-diego-lpd-22) (US Navy via DVIDS, 2024-01-18) | US-gov public domain | the cap in a hand: scalloped rim of 11 lobes, a recessed face and a central round boss; also images 8360266 and 8360268 |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

S2's photo shows the cap held up: a circular dish with a scalloped rim (11 lobes), a flat recessed face and a central round boss. Fingers 52-60 px wide read as 17-18 mm give about 0.31 mm/px, so the cap is about 165 px, 51 mm across. The rim height and walls are estimated.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `dia` | 51 mm | S2 photo: about 165 px at about 0.31 mm/px (finger widths of 52-60 px taken as 17-18 mm) | +-8 mm |
| `lobes` | 11 - | S2 photo: lobes counted around the rim | +-1 |
| `lobe_r` | 2.6 mm | S2 photo: lobe radius about 8 px | +-1 mm |
| `height` | 10 mm | est.: rim height, from the perspective of the tilted cap in S2 | +-3 mm |
| `wall` | 2.5 mm | est.: rim wall | +-1 mm |
| `floor` | 2.5 mm | est.: closed face thickness | +-1 mm |
| `boss_d` | 15 mm | S2 photo: boss about 48 px at 0.31 mm/px | +-3 mm |
| `boss_h` | 5 mm | S2 photo: boss stands about as tall as half the rim; est. | +-2 mm |

## What the evidence pins down

- a round cap with a scalloped rim of about 11 lobes, a recessed face and a central boss (S2)
- printed in aluminum aboard USS San Diego (S1, S2)

## Still guessed

- rim height and wall
- absolute diameter (+-8 mm)
- alloy
- **Plausible, not from evidence:** rim wall 2.5 mm and floor 2.5 mm
- **Plausible, not from evidence:** rim height 10 mm
- **Plausible, not from evidence:** AlSi10Mg as the density key: S2 says only aluminum; the ElemX printers aboard other ships use 4008 (Al-Si-Mg) wire, closest to AlSi10Mg in the key list

## Model and FT-1

- Bounding box 50.1 × 50.5 × 10.0 mm, volume 8.7 cm³ (23.1 g in AlSi10Mg by handbook density; 23.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.939x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.939 (up axis z, height 10.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.702 (up axis z, height 10.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.408 (up axis z, height 10.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole cap (50 x 51 x 10 mm) is just wider than T3 allows (47 mm usable), so print it at 0.93x on T3, or a full-size 11 mm-tall half

## Printing it on FT-1

50 x 51 x 10 mm: the 10 mm height fits T3, but the 51 mm width is over T3's 47 mm usable depth, so print it at 0.93x on T3 (or the half cap at full size) with the rim up and the boss inside.

## Notes

Three DVIDS photos of the same cap exist (8360265, 8360266, 8360268). Captions date them 2023-01-18; VIRIN and Date Taken say 2024-01-18.
