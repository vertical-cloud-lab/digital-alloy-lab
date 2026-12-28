# ISRO PS4 engine printed as one piece by LPBF (7.33 kN, NTO/MMH; Wipro 3D, qualified May 2024): reconstruction

The PS4 engine is the pressure-fed NTO/MMH engine of the PSLV fourth stage (also used in the first stage's roll control). LPSC redesigned it for additive manufacturing and Wipro 3D printed it in one piece by LPBF: 14 parts and 19 welds became one, from 13.7 kg of powder instead of 565 kg of forgings and sheets. After four development tests (74 s) it passed a 665 s qualification test on 9 May 2024 (S1, S2).

Catalog row `isro-ps4-lpbf-engine` in [`../catalog.md`](../catalog.md). Process LPBF, material IN718. **Fidelity C**: outline read from ISRO's photo of the printed engine (S2) and scaled from the throat, which ISRO's stated thrust, chamber pressure and Isp fix to about +-3 % (with an estimated c*); the L* that results (about 0.8 m) is right for NTO/MMH, a check on the scale. Channels and the injector are plausible only.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`isro-ps4-lpbf-engine.step`](isro-ps4-lpbf-engine.step), [`isro-ps4-lpbf-engine.stl`](isro-ps4-lpbf-engine.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [India makes breakthrough by test-firing new 3D-printed rocket engine](https://space.com/india-test-fires-3d-printed-rocket-engine) (Space.com / PTI, 2024-05-11) | copyrighted, cited only | 14 parts to 1, 19 welds; 13.7 kg powder against 565 kg of forgings and sheets; 60 % less production time |
| S2 | [ISRO successfully conducts long-duration hot tests of Additive Manufactured Liquid Engine](https://www.isro.gov.in/ISRO_EN/ISRO_successfully_conducts_long-duration_hot_tests.html) (ISRO, 2024-05) | copyrighted, cited only (photo copied to the private vendor cache) | 7.33 kN vacuum thrust of the PS4; NTO/MMH pressure-fed; LPBF at Wipro 3D; 665 s on 9 May 2024; table: Pc 8.33 +-0.125 bar expected, 8.29 achieved; MR 1.40 / 1.37; Isp 307 +-2 s / 307.7 s; photo 'PS4 engine realized through AM route' (outline read here) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Throat from ISRO's table (S2): mdot = F / (Isp g) = 2.43 kg/s; with c* 1620 m/s (est.) and Pc 8.33 bar,
   At = mdot c* / Pc = 4735 mm^2, Dt = 77.6 mm.
2. Photo scale: the neck's outside (95 px) = Dt + 2 x 4.5 mm wall, so 0.912 mm/px. Read off: chamber 180 px,
   skirt 185 px, plate 240 px, height 420 px, parallel part 53 px, nozzle 110 px.
3. The convergent is a long shallow cone (10.3 deg half-angle, solved so the height matches the photo); the
   resulting L* = 0.71 m is typical of NTO/MMH engines, which supports the scale.
4. Plausible inside: 60 channels from the skirt manifold to the head, a plenum and 36 orifices.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `thrust` | 7.33 kN | S2 (stated, vacuum) | +-1 % |
| `pc` | 8.33 bar | S2 table (stated, expected; 8.29 achieved) | +-0.125 bar |
| `isp` | 307 s | S2 table (stated, expected; 307.7 achieved) | +-2 s |
| `cstar` | 1620 m/s | est.: NTO/MMH at MR 1.4 and 8.3 bar, about 95 % of theoretical; gives Cf = 1.86, consistent with a high-area-ratio vacuum nozzle | +-4 % |
| `px_neck` | 95 px | S2 photo: outside of the neck (throat) about 95 px | +-4 px |
| `px_body` | 180 px | S2 photo: widest part of the chamber about 180 px | +-6 px |
| `px_skirt` | 185 px | S2 photo: skirt at the bottom about 185 px | +-6 px |
| `px_plate` | 240 px | S2 photo: mounting plate about 240 px wide | +-10 px |
| `px_height` | 420 px | S2 photo: plate top to skirt bottom about 420 px | +-10 px |
| `px_cyl` | 53 px | S2 photo: near-parallel part below the plate about 53 px | +-15 px |
| `px_nozzle` | 110 px | S2 photo: neck to skirt bottom about 110 px | +-10 px |
| `hot_wall` | 1 mm | est. | unknown |
| `chan_h` | 2 mm | est. | unknown |
| `closeout` | 1.5 mm | est. | unknown |
| `chan_n` | 60 count | est.: plausible fuel channels (S2 / Wipro: integral cooling channels) | unknown |
| `chan_frac` | 0.5 - | est. | unknown |
| `plate_t` | 12 mm | est.: mounting plate / injector back | +-4 mm |
| `orifice_d` | 1.2 mm | est.: impinging-element orifice | unknown |
| `tubes` | 4 count | S2 photo: four diagonal members from the plate down to the skirt (read as transfer tubes or ribs) | +-1 |

## What the evidence pins down

- throat 77.6 mm: mdot = 7.33 kN / (307 s g) = 2.43 kg/s, At = mdot c* / Pc with Pc 8.33 bar (S2) and c* 1620 m/s (est.); Cf = F / (Pc At) = 1.86, a sensible vacuum value
- outline from the photo at 0.912 mm/px: chamber 155 mm inside, plate 219 mm, height 383 mm, skirt exit 154 mm inside (area ratio 3.9 at the printed exit)
- chamber volume / throat area: L* = 0.71 m, typical of NTO/MMH engines
- one piece replacing 14 parts and 19 welds; 13.7 kg of powder (S1, S2)

## Still guessed

- channel layout, wall thicknesses, injector pattern and plate details
- what the photo's diagonal members are (transfer tubes or stiffeners)
- the nozzle extension of the flight engine (beyond the printed skirt) is not drawn
- **Plausible, not from evidence:** 60 fuel channels of 2.0 mm under a 1.0 mm wall, the skirt manifold, the plenum and 36 orifices of the injector
- **Plausible, not from evidence:** IN718: the alloy is not stated
- **Plausible, not from evidence:** the four diagonal members drawn as solid tubes

## Model and FT-1

- Bounding box 218.9 × 201.4 × 386.1 mm, volume 1239.2 cm³ (10149.2 g in IN718 by handbook density; 3308.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0745x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0546 (up axis y, height 201.38 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0745 (up axis y, height 201.38 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0491 (up axis x, height 218.89 mm)
- Fine features: smallest wall 0.0745 mm at 0.0745 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.0894 mm at 0.0745 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 10 mm-tall ring of the throat (about 90 mm across) does not fit; print a 100 mm arc of it on the T3 plate

## Printing it on FT-1

At about 0.23 m across the plate and 0.4 m tall the engine is beyond FT-1 whole (best about 0.06x). A full-size
100 mm arc of the throat wall, 10 mm tall, with its 2 mm channels fits the T3 plate; the injector's 1.2 mm
orifices are a good full-size test on a 36 mm core (D40 plate).
