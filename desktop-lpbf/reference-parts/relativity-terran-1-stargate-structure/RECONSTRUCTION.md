# Relativity Space Terran 1: Stargate-printed first-stage structure (tanks with common dome, transfer tube, interstage), coarse: reconstruction

Terran 1 was Relativity Space's 35 m, 2.3 m-diameter two-stage launcher whose tanks and primary structure were printed in aluminum alloy on the Stargate wire-fed DED printer (85-90 % of the vehicle by mass). The first stage carries nine Aeon 1 engines under a thrust structure, LNG and LOX tanks with a common dome, a LOX transfer tube through the LNG tank and a printed interstage (S6). It flew once, on 22 March 2023 from LC-16; the first stage worked and the second stage failed to reach orbit (S1, S3).

Catalog row `relativity-terran-1-stargate-structure` in [`../catalog.md`](../catalog.md). Process DED-wire (Stargate; heat source typically a laser per S4), material Al alloy (Relativity custom wire). **Fidelity C**: the 2.28 m diameter and 24.3 m stage length are stated (S3, S6), the interstage length and the engines' protrusion are scaled from the payload user's guide figure against that stated length (S6), and the engine pattern in the aft heat shield is scaled from Relativity's aft-end photo (S7). The common dome, the transfer tube and the stage make-up are stated (S6) but their sizes and positions are estimates, as are every wall and dome height; no stiffening is drawn.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`relativity-terran-1-stargate-structure.step`](relativity-terran-1-stargate-structure.step), [`relativity-terran-1-stargate-structure.stl`](relativity-terran-1-stargate-structure.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [First 3D-printed rocket, created by Trojan engineers, soars into the upper atmosphere](https://viterbischool.usc.edu/news/2023/03/first-3d-printed-rocket-created-by-trojan-engineers-soars-into-the-upper-atmosphere/) (USC Viterbi, 2023-03) | copyrighted, cited only | launch of 22 March 2023 from LC-16; printed structure |
| S3 | [Terran 1](https://en.wikipedia.org/wiki/Terran_1) (Wikipedia (citing Relativity Space), 2026) | CC BY-SA (text, cited) | 35.2 m tall, 2.3 m (7 ft 7 in) diameter, both stages 2.3 m; stage 1 24.3 m, stage 2 8.1 m; primary and secondary structures welded from aluminum alloy on Stargate; 90 % of the mass printed |
| S4 | [The world's largest 3D metal printer is churning out rockets](https://spectrum.ieee.org/aerospace/space-flight/the-worlds-largest-3d-metal-printer-is-churning-out-rockets) (IEEE Spectrum, 2019) | copyrighted, cited only | Stargate: three robot arms, one with the wire print head and two with finishing tools; wire melted typically by a laser; 2 m and 3 m propellant tanks |
| S5 | [NASA Spinoff: Relativity Space](https://spinoff.nasa.gov/node/11488) (NASA, 2024-01-29) | US-gov text | Terran 1 85 % printed by mass, including its body and engines |
| S6 | [Terran 1 Payload User's Guide, version 2.0](https://static1.squarespace.com/static/59a8fb50d2b8575fad311abb/t/5f68d35cda98575604906432/1600705386517/Relativity+Terran+1+Payload+User%27s+Guide_Rev2.0.pdf) (Relativity Space, 2020-08) | copyrighted, cited only | pp. 7-11: vehicle 35 m x 2.3 m (7.5 ft); stage 1 24.3 m (79.8 ft), stage 2 8.1 m (26.5 ft); stage 1 = thrust structure, tank and interstage; tanks share a common dome and airframe printed as monolithic sections joined by horizontal welds; a LOX transfer tube runs through the center of the LNG tank; Stargate prints up to 3.4 m diameter x 7.6 m tall; p. 11 vehicle figure (interstage seam) |
| S7 | [Nine Aeon 1 engines fill out the business end of the first stage of Terran 1 (photo, credit Relativity Space Inc.)](https://spinoff.nasa.gov/sites/default/files/2023-06/Relativity_Space_4_web.jpg) (NASA Spinoff (image credited to Relativity Space), 2023-06) | copyrighted, cited only | straight-on aft end: heat shield 588 px across; eight engines on a 424 px circle plus one in the center; engine boots about 140 px across |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Diameter 2.28 m (7.5 ft) and stage-1 length 24.3 m are stated (S3, S6). The stage make-up (thrust structure,
   tanks with a common dome, LOX transfer tube through the LNG tank, interstage) is stated in S6.
2. In S6's vehicle figure (p. 11) the stage-1 bracket spans 1552 px; the interstage seam lies 307-350 px below the
   stage top and the engines stick out 85 px below the body, so the interstage is about
   5.2 m and the body about 23.0 m. (The figure's width is drawn
   about 25 % too wide for its length, so only lengths along the stage are taken from it.)
3. S7 (aft end, straight on): the eight outer engines sit on a circle 0.72 of the 2.28 m shield, about
   1.64 m; the boots are about 0.54 m.
4. Estimates: aft skirt 1.2 m to the aft dome's apex, domes 0.71 R high, the common dome placed for a LOX:LNG
   volume ratio of 1.22 (mixture ratio 3.3), a 250 mm transfer tube and 5 mm walls throughout.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 2280 mm | S3, S6: 2.3 m (7.5 ft) for both stages; 7.5 ft = 2.286 m | +-10 |
| `stage1_len` | 24300 mm | S3, S6: stage 1 24.3 m (79.8 ft), taken as interstage top to engine exits | +-100 |
| `engine_below` | 1330 mm | S6 figure: engines protrude 85 px of the 1552 px bracket below the stage body | +-300 |
| `interstage_len` | 5200 mm | S6 figure: interstage seam 307-350 px below the stage top (rim center or back edge) of the 1509-1552 px bracket, so 4.9-5.5 m | +-400 |
| `wall` | 5 mm | est.: plausible final wall of a printed and machined aluminum tank at this diameter; not published | 3-8 |
| `dome_wall` | 5 mm | est. | 3-8 |
| `dome_k` | 0.707107 - | est.: dome height / radius of a common tank dome | 0.5-0.8 |
| `aft_skirt` | 1200 mm | est.: heat shield to the aft dome's apex (room for the turbopumps) | +-400 |
| `of_ratio` | 3.3 - | est.: LOX/methane gas-generator mixture ratio; not published | +-0.3 |
| `rho_lox` | 1141 kg/m3 | handbook |  |
| `rho_lng` | 423 kg/m3 | handbook (methane) |  |
| `tube_od` | 250 mm | est.: LOX transfer tube through the LNG tank (S6 states it; size not given) | +-80 |
| `tube_wall` | 4 mm | est. | +-2 |
| `shield_t` | 10 mm | est.: aft heat shield / closeout plate | +-5 |
| `ring_dia` | 1640 mm | S7: eight engines on a circle 424 px of the 588 px shield | +-5 % |
| `boot_dia` | 540 mm | S7: engine boots about 140 px across | +-10 % |
| `common_dome_z` | 9580 mm | derived: LOX:LNG volume 1.22:1 at the estimated mixture ratio | +-1000 |

## What the evidence pins down

- outside diameter 2.28 m (7.5 ft) for both stages (S3, S6)
- stage 1 is 24.3 m: thrust structure, integrally printed tanks with a common dome, a LOX transfer tube through the LNG tank, and a printed interstage (S6)
- from the S6 figure against the stated 24.3 m: interstage about 5.2 m, engines protruding about 1.3 m, so a stage body about 23.0 m long
- S7: eight engines on a 1.64 m circle plus one in the center
- printed from aluminum alloy wire on Stargate, up to 3.4 m x 7.6 m per print, segments joined by horizontal welds (S4, S6)
- tank volumes in this model: LOX 37 m3, LNG 31 m3 (about 56 t of propellant)

## Still guessed

- wall thickness and any stiffening
- the common dome's position and every dome's shape
- the split into printed segments and their weld lands
- the alloy (Relativity's own aluminum wire)
- the thrust structure, which is drawn only as a skirt and a flat heat shield
- **Plausible, not from evidence:** 5 mm walls everywhere (no thickness is published)
- **Plausible, not from evidence:** ellipsoidal domes with height 0.71 R
- **Plausible, not from evidence:** common dome at 9.6 m from the LOX:LNG volume ratio at an estimated mixture ratio 3.3
- **Plausible, not from evidence:** 250 mm LOX transfer tube from the common dome to the aft dome
- **Plausible, not from evidence:** a plain unstiffened skin: whether Terran 1's printed tanks had integral ribs or grids is not stated in the sources read
- **Plausible, not from evidence:** aft skirt length and a flat 10 mm heat shield with 0.55 m engine openings

## Model and FT-1

- Bounding box 22970.0 × 2265.6 × 2280.0 mm, volume 960739.8 cm³ (None g in Al alloy (Relativity custom wire) by handbook density; 2565175.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0048x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0048 (up axis z, height 2280.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0016 (up axis z, height 2280.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0009 (up axis z, height 2280.0 mm)
- Fine features: smallest wall 0.024 mm at 0.0048 scale: BELOW FT-1's resolution (< 0.2 mm, est.)
- Full-size section that fits: a 100 x 10 mm strip of the 5 mm tank wall, 11 mm tall, on the T3 plate (wall coupon)

## Printing it on FT-1

The structure is 2.28 m across and about 23 m long; FT-1 can only take wall coupons: a full-thickness strip of the
tank wall (100 mm long, 11 mm tall) on the T3 plate, in an aluminum alloy such as AlSi10Mg as a stand-in for
Relativity's wire alloy, or the whole stage at about 0.0005x as a shape model.
