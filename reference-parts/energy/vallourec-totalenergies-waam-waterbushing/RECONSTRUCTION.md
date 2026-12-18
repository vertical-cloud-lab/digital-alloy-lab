# Vallourec/TotalEnergies WAAM waterbushing (1.2 m, 220 kg, HP/HT well, Elgin-Franklin): reconstruction

Pressure-containing waterbushing in the BOP-stack area of a high-pressure, high-temperature well: it lets the string be run and sealed while drilling and helps counter hydrocarbon kicks (S3). Printed by robotic wire-arc AM instead of forged and machined, at about half the weight (S1).

Catalog row `vallourec-totalenergies-waam-waterbushing` in [`../catalog.md`](../catalog.md). Process WAAM (robotic wire-arc DED), material Steel (grade not stated). **Fidelity D**: S1 states the height (1.2 m), the mass (220 kg), the process and the case, with company photos cited but not read for dimensions. The outer diameters, bore, flange and thread allowances are estimates for a thick-walled stepped tubular, tuned so that the mass in steel lands near 220 kg. Only the outer form and a few internal features are modeled.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`vallourec-totalenergies-waam-waterbushing.step`](vallourec-totalenergies-waam-waterbushing.step), [`vallourec-totalenergies-waam-waterbushing.stl`](vallourec-totalenergies-waam-waterbushing.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Research and applications of additive manufacturing in oil and gas extraction and gathering engineering (Jin et al.)](https://doi.org/10.3390/ma18143353) (Materials 18(14):3353 (review; reproduces the TotalEnergies/Vallourec case), 2025) | CC BY 4.0 | WAAM waterbushing, 1.2 m tall, 220 kg (about half the forged part), more than 150 tests, deployed February 2021 on an HP/HT well; tool paths developed with RAMLAB |
| S2 | [Edison literature search: qualification and code routes (API 20S, DNV-ST-B203, ASME, NACE, OEM)](edison/qualification-routes/answer.md) (this repository, edison/qualification-routes/answer.md, 2026-12-17) | search summary (ours) | 45% lower manufacturing emissions than forging and machining; no confirmed API 20S or DNV certification |
| S3 | [Edison literature search: oil and gas](edison/oil-gas/answer.md) (this repository, edison/oil-gas/answer.md, 2026-12-17) | search summary (ours) | summary; waterbushings sit in the BOP stack area and counter kicks while drilling |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives only the 1.2 m height and 220 kg; the form is a typical stepped thick-walled tubular with a top flange.
2. A revolved profile gives a reduced 254 mm pin end (120 mm of thread allowance), a 272 mm body, a 340 mm flange
   70 mm thick and a 210 mm bore, with thread reliefs, an O-ring groove, 12 bolt holes and two weep ports.
3. The body diameter was tuned so the model's mass in steel (7.85 g/cm3) lands near 220 kg (model 228 kg, +4%).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `height` | 1200 mm | S1 (stated: 1.2 m tall) | +-10 |
| `mass_kg` | 220 kg | S1 (stated) | +-2 |
| `body_od` | 272 mm | est.: tuned so the model mass lands near the stated 220 kg | +-40 |
| `bore` | 210 mm | est. | +-40 |
| `flange_od` | 340 mm | est. | +-50 |
| `flange_t` | 70 mm | est. | +-20 |
| `end_od` | 254 mm | est.: pin-end thread allowance zone, reduced OD | +-40 |
| `end_len` | 120 mm | est.: threaded-end allowance | +-40 |
| `bolt_holes` | 12 count | plausible | +-4 |
| `bolt_dia` | 28 mm | plausible | +-6 |
| `bolt_pcd` | 305 mm | plausible | +-40 |

## What the evidence pins down

- height 1.2 m and mass 220 kg, about half the conventionally manufactured part (S1)
- WAAM with tool paths developed with RAMLAB; first field-deployed WAAM pressure-containing part, Feb 2021 (S1)
- more than 150 tests, ultrasonic and visual inspection, heat-treatment verification and pressure test (S1)
- 45% lower manufacturing emissions than forging and machining (S2)

## Still guessed

- every diameter
- flange design and bolt pattern
- thread type and length
- alloy and wall thickness profile
- **Plausible, not from evidence:** 272 mm body, 210 mm bore, 340 mm flange with 12 bolt holes and an O-ring groove
- **Plausible, not from evidence:** reduced pin end for the thread allowance, with internal thread reliefs at both ends
- **Plausible, not from evidence:** two weep ports mid-height
- **Plausible, not from evidence:** steel grade (not stated), no machining stock or WAAM bead texture

## Model and FT-1

- Bounding box 340.0 × 339.0 × 1200.0 mm, volume 29038.1 cm³ (227949.1 g in Steel (grade not stated) by handbook density; 77531.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0324x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0324 (up axis y, height 339.05 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.029 (up axis x, height 340.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0169 (up axis x, height 340.0 mm)
- Fine features: smallest channel/hole 0.778 mm at 0.0324 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a 35.8 mm circle, 15 mm tall, cut from the wall (a ring segment with the bore surface), full size on D40; or an 11 mm axial slice of a 47 mm wall strip on T3

## Printing it on FT-1

The waterbushing is 1.2 m tall and 340 mm across: only a small wall coupon fits FT-1 (a segment of the 31 mm wall (22 mm at the pin end), 11 mm
tall). It is a WAAM part, so there are no fine features; the use of printing a coupon is to compare LPBF steel with wire-arc
properties. Not a useful FT-1 print beyond a coupon.
