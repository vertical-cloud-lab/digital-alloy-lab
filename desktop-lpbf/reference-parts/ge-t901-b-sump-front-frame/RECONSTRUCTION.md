# GE T901 B-sump front frame (two-piece envelope): reconstruction

Front frame and B-sump of the T901 (GE's engine for the Army's Black Hawk and Apache upgrade); the frame is built in two pieces because it exceeds the build height of the qualified printer (S1).

Catalog row `ge-t901-b-sump-front-frame` in [`../catalog.md`](../catalog.md). Process LPBF (DMLM), material not named. **Fidelity D**: the Army article gives the process, that the part is built in two pieces for build-height reasons and nothing else; frame size, hub and struts are plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ge-t901-b-sump-front-frame.step`](ge-t901-b-sump-front-frame.step), [`ge-t901-b-sump-front-frame.stl`](ge-t901-b-sump-front-frame.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive manufacturing and the U.S. Army's Improved Turbine Engine](https://www.army.mil/article/248519/additive_manufacturing_and_the_u_s_armys_improved_turbine_engine) (U.S. Army, 2021-07-16) | US-gov public domain | the T901's B-sump and front frame are printed by DMLM; the front frame is built in two pieces because it exceeds the build height of the qualified printer; no dimensions |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

No dimensions are public. A 520 mm ring with a hub and eight lens-section struts is split at mid length into two pieces drawn 40 mm apart, as S1 says the real frame is built in two (grade D).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `frame_od` | 520 mm | est.: T901 (3,000 shp class) inlet frame, about half a meter across | +-120 mm |
| `ring_wall` | 3 mm | est.: plausible for this part type, not published | +-1 mm |
| `ring_len` | 130 mm | est.: plausible for this part type, not published | +-50 mm |
| `hub_od` | 190 mm | est.: plausible for this part type, not published | +-60 mm |
| `hub_wall` | 3.5 mm | est.: plausible for this part type, not published | +-1 mm |
| `strut_n` | 8 count | est.: plausible for this part type, not published | +-3 |
| `strut_chord` | 70 mm | est.: plausible for this part type, not published | unknown |
| `strut_thk` | 14 mm | est.: plausible for this part type, not published | unknown |
| `split_gap` | 40 mm | layout only: the two pieces are shown 40 mm apart | - |

## What the evidence pins down

- built by DMLM in two pieces joined afterwards, because it is taller than the printer's z height

## Still guessed

- all dimensions, the alloy and the split location
- **Plausible, not from evidence:** 520 mm outer ring, 190 mm hub, eight struts
- **Plausible, not from evidence:** the axial split plane at mid length (the real joint is not public)

## Model and FT-1

- Bounding box 521.5 × 520.0 × 172.9 mm, volume 1976.7 cm³ (None g in not named by handbook density; 5277.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0688x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0647 (up axis z, height 170.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0688 (up axis z, height 170.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.04 (up axis z, height 170.0 mm)
- Fine features: smallest wall 0.206 mm at 0.0688 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 60 mm sector of one strut with its hub and ring wall at full size on T3

## Printing it on FT-1

At 520 mm across the frame is about 13x the D40 plate; a whole-part scale is about 0.07. Print a strut root with a hub and ring wall stub at full size on T3 (3 mm walls, 14 mm strut).
