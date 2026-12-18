# Multi-blade (forward-curved, sirocco-type) cooling fan impeller for the generator circuit breaker: reconstruction

Fan wheel that moves cooling air through the generator circuit breaker of Saeul Unit 1, in service since January 2025 [S1][S2]

Catalog row `khnp-daegun-am-gcb-cooling-fan-impeller-saeul-1` in [`../catalog.md`](../catalog.md). Process LPBF (powder bed fusion), material 316L. **Fidelity D**: No dimension is published. The type (forward-curved multi-blade wheel with a back plate and a front ring, one piece) and its proportions come from KHNP's photo of the printed wheel on its motor flange (S1); the absolute size rests on an assumed M8 socket-screw head on that flange (+-25 %).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`khnp-daegun-am-gcb-cooling-fan-impeller-saeul-1.step`](khnp-daegun-am-gcb-cooling-fan-impeller-saeul-1.step), [`khnp-daegun-am-gcb-cooling-fan-impeller-saeul-1.stl`](khnp-daegun-am-gcb-cooling-fan-impeller-saeul-1.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [KHNP Achieves 18-Month Successful Operation of Korea's First 3D-Printed Nuclear Power Plant Component](https://view.asiae.co.kr/en/article/2026082611003320444) (Asia Economy (asiae.co.kr), from a KHNP announcement, 2026-08-26) | copyrighted, cited only | function, one-piece design, tests, January 2025 installation, 18 months to July 2026; photo (KHNP) of the silver impeller on its motor flange |
| S2 | [KHNP develops first domestic nuclear plant part made by metal 3D printing (impeller) (Korean)](https://dk.breaknews.com/192505) (Breaknews (dk.breaknews.com), from a KHNP announcement, 2024-10-21) | copyrighted, cited only | 316L, powder bed fusion, heat treatment, airflow test, partners KEPCO KPS, Daegun Tech, Taeil Blower; previously imported; photo (KHNP) |
| S3 | [Daegun Tech's AM impeller completes 18 months in nuclear plant](https://www.metal-am.com/daegun-techs-am-impeller-completes-18-months-in-nuclear-plant/) (Metal AM magazine (Inovar Communications), 2026-09) | copyrighted, cited only | Metal AM, October 8, 2026: Daegun Tech (Changwon) printed a multi-blade 316L impeller by PBF-LB on one of its own machines for the cooling system of Saeul Unit 1's generator circuit breaker, blades and plate in one piece, with KHNP and other Korean companies; it completed 18 months of operation (read through the lab's network) |
| S4 | [Korea Hydro & Nuclear Power to Manufacture Nuclear Power Plant Parts Using 3D Printers](https://view.asiae.co.kr/en/article/2022052709560305108) (Asia Economy (asiae.co.kr), 2022-05-27) | copyrighted, cited only | KHNP-KINGS impeller R&D since 2020; mechanical tests similar to conventional |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

No drawing or dimension is published. KHNP's photo of the printed wheel on its motor flange (S1) fixes the type: a forward-curved multi-blade (sirocco) wheel with a solid back plate and a flat front ring. The researcher scaled it from the socket-screw heads on the motor flange (assumed M8, 13 mm heads), which gives about 250 mm across and 180 mm wide, with ~40 blades 25 mm deep. The wheel is built with the field's `radial_impeller()` (nf_shapes.py) as a closed wheel: 40 thin blades whose angle to the tangent runs from 70 deg at the inlet to 160 deg at the rim (forward-curved), between a 3 mm back plate and a 12 mm-wide front ring, with a keyed hub boss behind the back plate.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `wheel_outer_diameter` | 250 mm | est.: S1 photo; wheel spans ~20x the head of the socket screws on the motor flange (assumed M8, 13 mm head) — wheel outer diameter | +-60 |
| `wheel_axial_width` | 180 mm | est.: S1 photo, width ~0.7 of diameter after perspective — wheel axial width (front ring to back plate) | +-50 |
| `blade_count` | 40 count | est.: ~19-20 blades visible on the near half in S1 photo — blade count | +-6 |
| `blade_radial_depth` | 25 mm | est.: S1 photo, ~0.1 of diameter, typical of forward-curved fans — blade radial depth (chord in plan) | +-8 |
| `front_ring_radial_width` | 12 mm | est.: S1 photo — front (inlet) ring radial width | +-5 |
| `inlet_ring_inner_diameter` | 200 mm | est.: S1 photo, equals blade inner diameter — blade-row inner diameter (the researcher read the inlet as equal to it); the front ring itself is 12 mm wide, so its inner edge is at 226 mm | +-50 |
| `plate_t` | 3 mm | est.: thin printed back plate and front ring for a 250 mm low-pressure fan wheel — back plate and front ring thickness | +-1 |
| `blade_t` | 1.5 mm | est.: researcher shape notes (thin uniform blades, ~1-1.5 mm, from the S1 photo) — blade thickness | +-0.5 |
| `beta1` | 70 deg | est.: typical forward-curved (sirocco) fan blade inlet angle to the tangent — blade inlet angle | +-15 |
| `beta2` | 160 deg | est.: typical forward-curved fan blade outlet angle to the tangent (over 90 deg = forward-curved) — blade outlet angle | +-15 |
| `hub_od` | 50 mm | est.: boss around the motor-shaft bore with ~13 mm wall — hub boss diameter | +-10 |
| `hub_len` | 35 mm | est.: hub boss length behind the back plate, toward the motor flange (S1 photo shows the wheel mounted directly on the motor) — hub boss length | +-15 |
| `bore_d` | 24 mm | est.: shaft of a small flange-mounted motor (IEC 90 frame shaft 24 mm) — shaft bore | +-6 |
| `keyway_w` | 8 mm | est.: DIN 6885 key for a 22-30 mm shaft — keyway width | +-2 |
| `keyway_d` | 3.3 mm | est.: DIN 6885 hub keyway depth for an 8 x 7 key — keyway depth into the hub | +-0.5 |

## What the evidence pins down

- forward-curved multi-blade (sirocco) wheel, single inlet, back plate plus front ring, blades and plate printed as one piece (S1, S2)
- proportions: axial width ~0.7 of the diameter, blade row inner diameter ~0.8 of the outer (S1 photo)
- 316L, powder bed fusion, heat treated (S2, S3)

## Still guessed

- absolute size (250 mm diameter +-60, from an assumed screw size)
- blade count (+-6), angles and thickness
- hub, bore and keyway
- whether the back plate is flat or dished
- **Plausible, not from evidence:** 40 forward-curved blades, 1.5 mm thick, 70 to 160 deg to the tangent (count scaled from the photo, shape typical of sirocco fans)
- **Plausible, not from evidence:** hub boss 50 mm across and 35 mm long on the motor side, 24 mm keyed bore
- **Plausible, not from evidence:** flat 3 mm back plate and front ring

## Model and FT-1

- Bounding box 249.8 × 249.9 × 215.0 mm, volume 483.6 cm³ (3844.3 g in 316L by handbook density; 1291.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0698x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0512 (up axis z, height 215.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0698 (up axis z, height 215.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0698 (up axis z, height 215.0 mm)
- Fine features: smallest wall 0.105 mm at 0.0698 scale: BELOW FT-1's resolution (< 0.2 mm, est.)
- Full-size section that fits: an 11 mm-tall slice at the inlet: the 3 mm front ring plus 8 mm of blades, as a ~105 x 45 mm arc segment holding about eight blades, on the T3 plate

## Printing it on FT-1

The 250 mm wheel does not fit FT-1 whole: at the best scale (about 0.07x, on the D40 plate) the 1.5 mm blades fall far below the laser's resolution. Print a full-size arc segment of the blade row instead (front ring down, blades growing up, 11 mm tall on T3): it tests 1.5 mm free-standing curved blades at the real pitch, which is the hard feature of this part.
