# Relativity Space Terran 1: Stargate-printed aluminum tank barrel (representative 600 mm section of the 2.3 m vehicle): reconstruction

Terran 1 was Relativity Space's 35 m, 2.3 m-diameter two-stage launcher whose tanks and primary structure were printed in aluminum alloy on the Stargate wire-fed DED printer (85-90 % of the vehicle by mass). It flew once, on 22 March 2023 from LC-16; the first stage worked and the second stage failed to reach orbit (S1, S3).

Catalog row `relativity-terran-1-stargate-structure` in [`../catalog.md`](../catalog.md). Process DED-wire (Stargate; heat source typically a laser per S4), material Al alloy (Relativity custom wire). **Fidelity D**: the 2.3 m diameter is stated (S3); the wall, the end lands and the section height are estimates, and any integral stiffening (isogrid, rings) is unknown, so this is an envelope of a barrel section.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`relativity-terran-1-stargate-structure.step`](relativity-terran-1-stargate-structure.step), [`relativity-terran-1-stargate-structure.stl`](relativity-terran-1-stargate-structure.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [First 3D-printed rocket, created by Trojan engineers, soars into the upper atmosphere](https://viterbischool.usc.edu/news/2023/03/first-3d-printed-rocket-created-by-trojan-engineers-soars-into-the-upper-atmosphere/) (USC Viterbi, 2023-03) | copyrighted, cited only | launch of 22 March 2023 from LC-16; printed structure |
| S3 | [Terran 1](https://en.wikipedia.org/wiki/Terran_1) (Wikipedia (citing Relativity Space), 2026) | CC BY-SA (text, cited) | 35.2 m tall, 2.3 m (7 ft 7 in) diameter, both stages 2.3 m; primary and secondary structures welded from aluminum alloy on Stargate; 90 % of the mass printed |
| S4 | [The world's largest 3D metal printer is churning out rockets](https://spectrum.ieee.org/aerospace/space-flight/the-worlds-largest-3d-metal-printer-is-churning-out-rockets) (IEEE Spectrum, 2019) | copyrighted, cited only | Stargate: three robot arms, one with the wire print head and two with finishing tools; wire melted typically by a laser; 2 m and 3 m propellant tanks |
| S5 | [NASA Spinoff: Relativity Space](https://spinoff.nasa.gov/node/11488) (NASA, 2024-01-29) | US-gov text | Terran 1 85 % printed by mass, including its body and engines |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. The vehicle's 2.3 m diameter is stated (S3). A 600 mm-tall section of the tank barrel is drawn as a
   representative piece.
2. The 5 mm wall and the 12 mm joint lands are estimates; nothing about the printed wall's thickness or stiffening
   is published in the sources read.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 2300 mm | S3: vehicle and both stages 2.3 m (7 ft 7 in) in diameter | +-10 (rounded in S3) |
| `section_h` | 600 mm | est.: a representative barrel section, not a print segment from the sources | n/a |
| `wall` | 5 mm | est.: plausible final wall of a printed and machined aluminum tank at this diameter; not published | 3-8 |
| `land_t` | 12 mm | est.: thickened weld/joint land at each end of the section | +-5 |
| `land_h` | 30 mm | est. | +-10 |
| `taper_h` | 20 mm | est.: taper from land to wall | +-10 |

## What the evidence pins down

- outside diameter 2.3 m for both stages (S3)
- printed from aluminum alloy wire on Stargate, three robot arms with one print head and two finishing tools (S3, S4)
- 85-90 % of the vehicle printed by mass (S3, S5)

## Still guessed

- wall thickness and any stiffening
- the split into printed segments and their joints
- the alloy (Relativity's own aluminum wire)
- **Plausible, not from evidence:** 5 mm wall (no thickness is published)
- **Plausible, not from evidence:** 12 mm joint lands with tapers at each end
- **Plausible, not from evidence:** a plain unstiffened barrel: whether Terran 1's printed tanks had integral ribs or grids is not stated in the sources read

## Model and FT-1

- Bounding box 2306.4 × 2300.0 × 606.4 mm, volume 25647.4 cm³ (None g in Al alloy (Relativity custom wire) by handbook density; 68478.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0183x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0183 (up axis z, height 600.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0156 (up axis z, height 600.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.009 (up axis z, height 600.0 mm)
- Fine features: smallest wall 0.0915 mm at 0.0183 scale: BELOW FT-1's resolution (< 0.2 mm, est.)
- Full-size section that fits: a 100 x 10 mm strip of the wall, 47 mm tall (cut across the joint land), on the T3 plate

## Printing it on FT-1

The section is 2.3 m across; FT-1 can only take wall coupons: a full-thickness strip across a joint land (5 to 12 mm
thick, 100 mm long, 11 mm tall) on the T3 plate, in an aluminum alloy such as AlSi10Mg as a stand-in for
Relativity's wire alloy.
