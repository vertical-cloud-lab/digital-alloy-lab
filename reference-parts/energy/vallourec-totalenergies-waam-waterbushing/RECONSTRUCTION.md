# Vallourec/TotalEnergies WAAM waterbushing (1.2 m, 220 kg, HP/HT well, Elgin-Franklin): reconstruction

Pressure-containing waterbushing in the BOP-stack area of a high-pressure, high-temperature well: it lets the string be run and sealed while drilling and helps counter hydrocarbon kicks (S3, S4). Printed by robotic wire-arc AM instead of machined from forged bar, at about half the weight (S1, S4).

Catalog row `vallourec-totalenergies-waam-waterbushing` in [`../catalog.md`](../catalog.md). Process WAAM (robotic wire-arc DED), material Steel (grade not stated). **Fidelity C**: The outer profile (box end, body, taper and neck) is measured from the two photos of the part in Vallourec's success story (S4) and scaled to the stated 1.2 m height, taken below the lifting cap; the two photos agree within about 5% on the body (height over diameter 3.9 and 3.8). The bores are not visible: they are set so that the model's mass in steel matches the stated 220 kg.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`vallourec-totalenergies-waam-waterbushing.step`](vallourec-totalenergies-waam-waterbushing.step), [`vallourec-totalenergies-waam-waterbushing.stl`](vallourec-totalenergies-waam-waterbushing.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Research and applications of additive manufacturing in oil and gas extraction and gathering engineering (Jin et al.)](https://doi.org/10.3390/ma18143353) (Materials 18(14):3353 (review; reproduces the TotalEnergies/Vallourec case), 2025) | CC BY 4.0 | WAAM waterbushing, 1.2 m tall, 220 kg (about half the forged part), more than 150 tests, deployed February 2021 on an HP/HT well; tool paths developed with RAMLAB |
| S2 | [Edison literature search: qualification and code routes (API 20S, DNV-ST-B203, ASME, NACE, OEM)](../edison/qualification-routes/answer.md) (this repository, edison/qualification-routes/answer.md, 2026-12-17) | search summary (ours) | 45% lower manufacturing emissions than forging and machining; no confirmed API 20S or DNV certification |
| S3 | [Edison literature search: oil and gas](../edison/oil-gas/answer.md) (this repository, edison/oil-gas/answer.md, 2026-12-17) | search summary (ours) | summary; waterbushings sit in the BOP stack area and counter kicks while drilling |
| S4 | [World's first 3D-printed waterbushing deployed by TotalEnergies and Vallourec (success story)](https://www.vallourec.com/app/uploads/sites/2/2023/09/TotalEnergies_AdditiveManufacturing_success_story.pdf) (Vallourec, 2021-05) | copyrighted, cited only | 1.2 m high, 220 kg, deployed on TotalEnergies' EIG well (Elgin-Franklin, North Sea); two photos of the part, read for its proportions: p. 1, standing on the rig floor (about 310 px tall, little perspective), and p. 2, a close-up from near its base (about 785 px tall); waterbushings are normally machined from forged bar to suit the drill pipe and casing sizes |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S4's two photos show the whole part: a painted box end, a straight body, a taper and a long neck with a lifting cap
   on top. Widths and lengths were read in pixels from both and scaled so that the part without the cap is the stated
   1.2 m. The rig-floor photo (p. 1) has little perspective and sets the diameters; the close-up (p. 2), taken from
   near the base, checks them.
2. The revolved profile: a 330 mm box end 245 mm long, a 310 mm body 350 mm long, a 210 mm taper and a 160 mm neck
   395 mm long, with 6 mm chamfers.
3. The bores are not visible: 266 mm in the box end, 236 mm in the body and 90 mm in the neck put the model's mass in
   steel (7.85 g/cm3) at about the stated 220 kg. Internal thread reliefs at both ends stand in for the connections.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `height` | 1200 mm | S4 (stated: 1.2 m high); taken from the bottom of the box end to the top of the neck, below the red lifting cap | +-5 % |
| `mass_kg` | 220 kg | S1, S4 (stated) | +-2 |
| `box_od` | 330 mm | S4 photos, scaled to the height: 83 of 310 px on p. 1 (322 mm); the p. 2 close-up gives more (perspective, camera near the base) | +-8 % |
| `box_len` | 245 mm | S4 photos: 57 of 310 px on p. 1 (221 mm) and 180 of 785 px on p. 2 (275 mm) | +-12 % |
| `body_od` | 310 mm | S4 photos: 79 of 310 px on p. 1 (307 mm) and 205 of 785 px on p. 2 (313 mm) | +-6 % |
| `body_len` | 350 mm | S4 photos: 90 of 310 px on p. 1 (348 mm) and 235 of 785 px on p. 2 (359 mm) | +-8 % |
| `taper_len` | 210 mm | S4 photos: 60 of 310 px on p. 1 (232 mm) and 120 of 785 px on p. 2 (183 mm) | +-15 % |
| `neck_od` | 160 mm | S4 p. 1 photo: 42 of 310 px (161 mm); the p. 2 close-up gives 139 mm (the neck is farthest from the camera) | +-10 % |
| `neck_len` | 395 mm | S4 photos: the rest of the 1.2 m (103 of 310 px on p. 1 is 399 mm) | +-8 % |
| `box_bore` | 266 mm | est.: not visible; with the other bores, set so the model's mass in steel is 220 kg | +-25 |
| `body_bore` | 236 mm | est.: as box_bore | +-25 |
| `neck_bore` | 90 mm | est.: a drill-pipe-size bore at the top connection | +-20 |
| `thread_len` | 110 mm | est.: internal thread zone at each end (relief only; threads not modeled) | +-30 |

## What the evidence pins down

- height 1.2 m and mass 220 kg, about half the conventionally manufactured part (S1, S4)
- the outer profile: a wider box end, a 310 mm body, a taper and a 160 mm neck, from two photos (S4)
- WAAM with tool paths developed with RAMLAB; first field-deployed WAAM pressure-containing part, Feb 2021 (S1)
- more than 150 tests, ultrasonic and visual inspection, heat-treatment verification and pressure test (S1)
- 45% lower manufacturing emissions than forging and machining (S2)

## Still guessed

- every bore and wall thickness
- thread types and lengths
- the alloy
- chamfers and any ports not visible in the photos
- **Plausible, not from evidence:** the bores (266 mm in the box end, 236 mm in the body, 90 mm in the neck) and the wall profile inside, set to the stated mass
- **Plausible, not from evidence:** internal thread reliefs at both ends; no threads modeled
- **Plausible, not from evidence:** the box end (330 mm) and neck (160 mm) are close to an 11-3/4 in casing coupling and a 5 in drill-pipe tool joint, which fits a waterbushing's job of joining casing to drill pipe (our reading, not stated)
- **Plausible, not from evidence:** steel grade (not stated), no machining stock or WAAM bead texture

## Model and FT-1

- Bounding box 1200.0 × 329.1 × 330.0 mm, volume 27632.2 cm³ (216912.5 g in Steel (grade not stated) by handbook density; 73777.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0334x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0334 (up axis y, height 329.08 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0292 (up axis z, height 330.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.017 (up axis z, height 330.0 mm)
- Fine features: none flagged
- Full-size section that fits: print/wall-disc-d40, a 35.8 mm circle, 15 mm tall, cut from the wall (a ring segment with the bore surface), full size on D40; or an 11 mm axial slice of a 47 mm wall strip on T3

## Printing it on FT-1

The waterbushing is 1.2 m tall and 330 mm across: only a small wall coupon fits FT-1 (a segment of the 26-37 mm wall,
11 mm tall). It is a WAAM part, so there are no fine features; the use of printing a coupon is to compare LPBF steel
with wire-arc properties. Not a useful FT-1 print beyond a coupon.
