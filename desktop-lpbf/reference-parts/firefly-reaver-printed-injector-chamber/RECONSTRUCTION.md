# Firefly Aerospace Reaver printed injector head and combustion chamber (tap-off cycle, LOX/RP-1, Alpha stage 1): reconstruction

Reaver is the first-stage engine of Firefly's Alpha (four per stage), a LOX/RP-1 tap-off-cycle engine that drives its turbopump with hot gas bled from the main chamber instead of a preburner (S2, S3). Trade press reports that its injector head and combustion chamber are 3D printed (S1).

Catalog row `firefly-reaver-printed-injector-chamber` in [`../catalog.md`](../catalog.md). Process LPBF (est.; source says 3D printed), material IN718. **Fidelity D**: the nozzle exit (528 mm outside, +-5 %) and the engine spacing are scaled from a liftoff photo of Alpha's aft end (S5) using the stated 1.82 m stage diameter (S6), but the printed injector head and chamber (S1) are still sized from the published vacuum thrust (S3) at an assumed 6 MPa, and the split between the printed chamber and the nozzle is unknown; so the printed part stays D.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`firefly-reaver-printed-injector-chamber.step`](firefly-reaver-printed-injector-chamber.step), [`firefly-reaver-printed-injector-chamber.stl`](firefly-reaver-printed-injector-chamber.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Firefly Aerospace buys SciTec, expanding into defense and data](https://3dprint.com/321416/firefly-aerospace-buys-scitec-expanding-into-defense-and-data/) (3DPrint.com, 2025-10-16) | copyrighted, cited only | Reaver and Miranda include 3D printed injector heads and combustion chambers |
| S2 | [Firefly Aerospace success story: Low-Cost Expendable Launch Technology](https://www.darpa.mil/sites/default/files/Firefly-Aerospace-Success-Report-1.pdf) (DARPA (SBIR), 2021-04-16) | US-gov public domain (approved for public release) | tap-off cycle; thrust-to-weight 94:1 |
| S3 | [Alpha](https://fireflyspace.com/alpha) (Firefly Aerospace, 2026) | copyrighted, cited only | 4x Reaver, 801 kN vacuum total, Isp 295.6 s, LOX/RP-1 |
| S5 | [Firefly Demo 2 launch (Alpha FLTA005 'Noise of Summer' liftoff, 2024-07-03), photo ID KSC-20240703-PH-FRF01_0003](https://commons.wikimedia.org/wiki/File:Firefly_Demo_2_Launch_(KSC-20240703-PH-FRF01_0003).png) (NASA Kennedy Space Center / Firefly Aerospace, 2024-07-03) | credited NASA KSC / Firefly Aerospace; Commons tags it public domain, but the Firefly credit makes us treat it as copyrighted, cited only (not committed) | close-up of the first stage's aft end at liftoff, side view at about 45 deg to the engine square: three Reaver nozzles (the fourth hidden), the stage outline and the base boots; used to scale the nozzle exit and the engine spacing from the stage diameter |
| S6 | [Firefly Alpha](https://en.wikipedia.org/wiki/Firefly_Alpha) (Wikipedia, 2026) | CC BY-SA 4.0 (text, facts only used) | diameter 1.82 m (infobox); both stages 1.8 m in diameter (text, citing Firefly); first stage 4 x Reaver, 736.1 kN sea level |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Vacuum thrust per engine is 801/4 = 200 kN (S3). With an assumed 6 MPa chamber pressure and vacuum Cf 1.75 the
   throat is about 156 mm.
2. The nozzle exit is scaled from a liftoff photo of the aft end (S5): the stage spans 975 +- 12 px (axis from the
   two side nozzles, right edge at 1,118 px), 1.82 m (S6), so 1 px = 1.87 mm; the three visible nozzle lips are
   282-284 px across, 528 mm. The side nozzles' centers sit 699 px apart, so the engines are on a 1.32 m diagonal.
3. A 250 mm chamber (250 mm cylindrical, 110 mm convergent) and an 80 % bell (530 mm, est.) to the scaled exit (511 mm
   inside); 1.5 mm liner, 3 mm coolant annulus, 4 mm jacket (est.). Check: the published 736.1 kN sea level and
   801 kN vacuum for four engines imply an exit area of only 0.16 m2 (452 mm); those rounded figures, an exit
   stiffener ring or the photo reading may explain the gap.
4. A 400 mm injector-head flange with 18 bolts under a LOX dome with an axial inlet, and a radial tap-off boss with a
   50 mm bore 80 mm below the face (plausible).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `thrust_vac` | 200.25 kN | S3: 801 kN vacuum for four engines (stated), divided by four | +-1 % |
| `pc` | 6 MPa | est.: moderate chamber pressure for a tap-off engine | +-30 % |
| `cf` | 1.75 - | est.: vacuum thrust coefficient for the full nozzle | +-5 % |
| `throat_dia` | 156 mm | derived: At = F / (Cf x Pc) | +-15 % |
| `chamber_dia` | 249 mm | est.: contraction ratio about 2.6 | +-15 % |
| `chamber_len` | 250 mm | est. | +-70 mm |
| `conv_len` | 110 mm | est. | +-30 mm |
| `stage_dia` | 1820 mm | S6 (stated: 1.82 m) — scale for S5 | +-10 mm |
| `exit_od` | 528 mm | S5, scaled: the three visible nozzle lips are 282-284 px across where the stage spans 975 +- 12 px (axis from the two side nozzles, right edge read at 1,118 px) | +-5 % |
| `pattern_r` | 658 mm | S5, scaled: the two side nozzles' centers are 699 px apart, the diagonal of the engine square seen at about 7 deg off 45 deg — the nozzle lips reach the stage outline, as the photo shows | +-6 % |
| `exit_dia` | 511 mm | derived: exit_od minus twice the 8.5 mm wall (liner + coolant gap + jacket, est.) — area ratio about 10.7 with the estimated throat; the published sea-level and vacuum thrusts (736.1 and 801 kN for four) would imply only 0.16 m2 (452 mm): see the notes | +-6 % |
| `nozzle_len` | 530 mm | est.: an 80 % bell from the estimated throat to the scaled exit | +-100 mm |
| `liner` | 1.5 mm | est. | +-0.5 mm |
| `gap` | 3 mm | est.: coolant passage (continuous annulus) | +-1 mm |
| `jacket` | 4 mm | est. | +-1.5 mm |
| `head_od` | 400 mm | est.: injector head flange | +-60 mm |
| `tapoff_dia` | 50 mm | est.: tap-off hot-gas port bore | +-15 mm |

## What the evidence pins down

- printed injector head and combustion chamber (S1)
- tap-off cycle (S2)
- 200 kN vacuum per engine (S3)
- nozzle exit about 528 mm outside, engines on a 1.32 m diagonal filling the 1.82 m base (S5 scaled from S6)

## Still guessed

- the chamber, throat, injector head and bell contour
- the split between printed pieces
- the real tap-off location and cooling layout
- **Plausible, not from evidence:** the chamber and throat (6 MPa, contraction 2.6 assumed)
- **Plausible, not from evidence:** the bell length (80 % bell)
- **Plausible, not from evidence:** one piece from the injector head to the nozzle exit with a continuous coolant annulus
- **Plausible, not from evidence:** a radial tap-off port 80 mm below the injector face
- **Plausible, not from evidence:** IN718: the alloy is not public

## Model and FT-1

- Bounding box 527.5 × 527.8 × 1133.0 mm, volume 12104.0 cm³ (99132.0 g in IN718 by handbook density; 32317.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0284x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0209 (up axis x, height 527.5 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0284 (up axis x, height 527.5 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0174 (up axis y, height 527.75 mm)
- Fine features: smallest wall 0.0426 mm at 0.0284 scale: BELOW FT-1's resolution (< 0.2 mm, est.)
- Full-size section that fits: a full-size 11 mm segment of the chamber wall through the tap-off boss on the T3 plate

## Printing it on FT-1

The thrust chamber is about 0.53 m across the exit and 1 m long, beyond FT-1. A full-size wall segment through the tap-off
boss keeps the liner, coolant passage and port at true size.
