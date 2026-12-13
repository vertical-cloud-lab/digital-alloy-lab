# Rocket Lab Archimedes main combustion chamber and injector head (printed hardware of a 733 kN LOX/methane ORSC engine): reconstruction

Archimedes is the reusable LOX/methane oxidizer-rich staged-combustion engine of Rocket Lab's Neutron (nine on the first stage, one vacuum version on the second). Rocket Lab prints its turbopump housings, preburner and main-chamber components, valve housings and structural parts (S1). The first engine was hot-fired at NASA Stennis in August 2024, reaching 102 % power (S2).

Catalog row `rocket-lab-archimedes-printed-hardware` in [`../catalog.md`](../catalog.md). Process LPBF (est.; source says 3D printed), material IN718. **Fidelity D**: the source lists the printed parts and the thrust but no dimension; the chamber is sized from 733 kN with an assumed 10 MPa chamber pressure, and the head and manifold are plausible shapes.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`rocket-lab-archimedes-printed-hardware.step`](rocket-lab-archimedes-printed-hardware.step), [`rocket-lab-archimedes-printed-hardware.stl`](rocket-lab-archimedes-printed-hardware.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Rocket Lab Completes Archimedes Engine Build, Initiates Engine Test Campaign](https://satnews.com/2024/05/07/rocket-lab-completes-archimedes-engine-build-initiates-engine-test-campaign/) (SatNews (Rocket Lab release), 2024-05-07) | copyrighted, cited only | printed parts list; ORSC LOX/methane; 733 kN sea level, 900 kN vacuum; nine per first stage |
| S2 | [Rocket Lab Completes Successful First Hot Fire of Archimedes Engine](https://investors.rocketlabcorp.com/news-releases/news-release-details/rocket-lab-completes-successful-first-hot-fire-archimedes-engine) (Rocket Lab (investor release), 2024-08) | copyrighted, cited only | first hot fire at Stennis, 102 % power (page refused the runner) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Thrust 733 kN (S1). With an assumed 10 MPa chamber pressure and a sea-level Cf of 1.62 the throat is about 240 mm.
2. A 370 mm chamber (300 mm cylindrical, 160 mm convergent) and a regenerative section to area ratio 5 (535 mm exit,
   where a nozzle extension would join), with a 2 mm liner, 4 mm coolant annulus and 8 mm jacket (est.).
3. A 620 mm injector-head flange with 24 bolts and a dome with a hot-gas duct stub from the oxidizer-rich preburner
   (plausible), and a coolant manifold ring at the end of the regenerative section.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `thrust` | 733 kN | S1 (stated, 165,000 lbf at full power) | +-1 % |
| `pc` | 10 MPa | est.: an ORSC booster engine of this class | +-25 % |
| `cf` | 1.62 - | est.: sea-level thrust coefficient for the full nozzle | +-5 % |
| `throat_dia` | 240 mm | derived: At = F / (Cf x Pc) | +-15 % |
| `chamber_dia` | 372 mm | est.: contraction ratio about 2.4 | +-15 % |
| `chamber_len` | 300 mm | est. | +-80 mm |
| `conv_len` | 160 mm | est. | +-50 mm |
| `exit_dia` | 537 mm | est.: printed/regenerative section ends at area ratio 5, where a nozzle extension would join | +-20 % |
| `nozzle_len` | 320 mm | est. | +-80 mm |
| `liner` | 2 mm | est.: hot wall | +-0.7 mm |
| `gap` | 4 mm | est.: coolant passage (drawn as a continuous annulus) | +-1.5 mm |
| `jacket` | 8 mm | est.: structural jacket | +-3 mm |
| `head_od` | 620 mm | est.: injector head and flange | +-80 mm |
| `head_h` | 160 mm | est.: injector head with the hot-gas (oxidizer-rich) inlet dome | +-50 mm |

## What the evidence pins down

- thrust 733 kN, LOX/methane oxidizer-rich staged combustion (S1)
- printed parts include turbopump housings, preburner and main-chamber components, valve housings (S1)

## Still guessed

- all geometry
- which chamber pieces are printed and in what alloy
- turbopump and valve housings (not drawn)
- **Plausible, not from evidence:** every dimension (10 MPa, contraction 2.4, regenerative section to area ratio 5 assumed)
- **Plausible, not from evidence:** a one-piece chamber with the injector head; the real split between printed parts is unknown
- **Plausible, not from evidence:** coolant passages drawn as a continuous annulus
- **Plausible, not from evidence:** IN718: alloys are not public (copper liners are likely)

## Model and FT-1

- Bounding box 655.0 × 653.2 × 1030.0 mm, volume 40126.9 cm³ (328638.9 g in IN718 by handbook density; 107138.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.023x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0168 (up axis y, height 653.17 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.023 (up axis y, height 653.17 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0181 (up axis x, height 655.0 mm)
- Fine features: smallest wall 0.046 mm at 0.023 scale: BELOW FT-1's resolution (< 0.2 mm, est.)
- Full-size section that fits: a full-size 11 mm segment of the chamber wall (liner, coolant passage, jacket) on the T3 plate

## Printing it on FT-1

The chamber is about 0.6 m across and 1 m long (est.), so only a scale model (about 0.04x) or a full-size wall
segment fits FT-1. The wall segment keeps the 2 mm liner and 4 mm coolant passage at true size.
