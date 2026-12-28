# Isar Aerospace Aquila thrust chamber assembly (LPBF in house on AMCM M 450 and EOS M 290; Spectrum, orbit 2026): reconstruction

The thrust chamber assembly of Isar Aerospace's Aquila, the LOX/propane engine of the Spectrum launcher (nine on the first stage, one vacuum version on the second). Isar prints the TCA in house on AMCM M 450 and EOS M 290 machines, the part EOS calls the heaviest, longest-lead and most expensive to make by other means (S1). Spectrum reached orbit on its second flight on 5 September 2026 (S1).

Catalog row `isar-aquila-thrust-chamber-assembly` in [`../catalog.md`](../catalog.md). Process LPBF, material IN718. **Fidelity D**: the nozzle exit is measured from ESA's liftoff photo scaled from the stated 2 m stage (S4, S6) and the thrust is Wikipedia's 75 kN (S5), but no photo shows the chamber, throat or injector, so the rest is a typical regeneratively cooled TCA sized from the thrust at an assumed 7 MPa (envelope and plausible shape: grade D).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`isar-aquila-thrust-chamber-assembly.step`](isar-aquila-thrust-chamber-assembly.step), [`isar-aquila-thrust-chamber-assembly.stl`](isar-aquila-thrust-chamber-assembly.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [How EOS and AMCM technology helped Isar Aerospace reach orbit on second attempt](https://www.voxelmatters.com/how-eos-and-amcm-technology-helped-isar-aerospace-reach-orbit-on-second-attempt/) (VoxelMatters, 2026-09-07) | copyrighted, cited only | TCA printed on AMCM M 450 and EOS M 290; propane/LOX; nine engines on stage 1; flights |
| S2 | [Isar Aerospace Completes 260-Second Hot Fire Test](https://europeanspaceflight.com/isar-aerospace-completes-260-second-hot-fire-test/) (European Spaceflight, 2023-10) | copyrighted, cited only | 260 s firing and six restarts at Esrange |
| S3 | [Isar Aerospace launches Spectrum, fails early in first stage flight](https://www.nasaspaceflight.com/2025/03/isar-first-launch/) (NASASpaceflight.com, 2025-03) | copyrighted, cited only | first flight (context) |
| S4 | [Spectrum liftoff close up (photo, Isar Aerospace's second Spectrum launch, Andoya, 5 September 2026)](https://www.esa.int/ESA_Multimedia/Images/2026/09/Spectrum_liftoff_close_up) (ESA, 2026-09-09) | ESA Standard Licence (not open; cited only, private copy in the lab's vendor cache) | the first stage's aft end from below during liftoff: the heat-shield disk as wide as the 2 m stage (651 px at 1400 px width) and the nine Aquila nozzle exits (five front exits 122.5-125 px across); caption: 28 m tall, 2 m in diameter, nine in-house Aquila engines |
| S5 | [Spectrum (small-lift rocket)](https://en.wikipedia.org/wiki/Spectrum_(small-lift_rocket)) (Wikipedia, accessed 2026-12-13) | CC BY-SA 4.0 (text, facts only used) | infobox: Aquila 75 kN sea-level thrust (no citation given there); 9 x Aquila on stage 1, 1 on stage 2; 2 m diameter |
| S6 | [Spectrum (launch vehicle page)](https://www.isaraerospace.com/spectrum) (Isar Aerospace, accessed 2026-12-13) | copyrighted, cited only | text: 28 m vehicle length, 2 m vehicle diameter, nine first-stage engines and one second-stage engine, in-house high-pressure turbopump-fed engines; a render of the aft end shows the nine bells (a ring of eight around one) hanging about one exit diameter below the heat shield |
| S7 | [AMCM M 450 data sheet](https://amcm.com/assets/documents/amcm_datasheet_m450.pdf) (AMCM, 2025) | copyrighted, cited only | building volume 450 x 450 x 360 mm (400 mm without heating) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the machines and the part (TCA) but no size; S2 gives the test record.
2. Nozzle exit: in ESA's liftoff close-up (S4) the heat-shield disk is as wide as the stage silhouette, 651 px across
   at 1400 px image width, and the five front nozzle exits are 122.5-125 px across (mean 124.5 px). Spectrum is 2 m
   in diameter (S4 caption, S6), so the exit is 124.5 / 651 x 2000 = 382 mm (+-8 %: edge picking and the exits sitting
   nearer the camera than the disk).
3. Throat: 75 kN at sea level (S5) at an assumed 7 MPa with Cf 1.6 gives a 92 mm throat, so the area ratio is about
   17; the bell is an 80 % bell (about 430 mm long), consistent with S6's render showing about one exit diameter of bell
   below the heat shield. Chamber 160 mm across (contraction ratio 3), 220 mm cylinder and 80 mm convergent (est.).
4. Walls: 1.2 mm liner, 2 mm coolant annulus, 2.5 mm jacket; a 200 mm injector head with a LOX dome and axial inlet;
   a propane manifold ring at the nozzle exit with an axial inlet (all est.).
5. Check: the exit plus manifold is about 0.44 m across, inside the AMCM M 450's 450 x 450 mm plate (S7); the TCA is
   about 0.73 m from injector face to exit (0.89 m with the LOX inlet), over its 400 mm height, so it is probably
   printed in pieces.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `thrust` | 75 kN | S5: Wikipedia infobox, sea level (no citation given there) | +-10 % |
| `pc` | 7 MPa | est.: chamber pressure of a gas-generator engine of this class | +-30 % |
| `cf` | 1.6 - | est.: sea-level thrust coefficient | +-5 % |
| `throat_dia` | 92.3 mm | derived: At = F / (Cf x Pc) | +-20 % |
| `chamber_dia` | 159.7 mm | est.: contraction ratio 3 | +-20 % |
| `chamber_len` | 220 mm | est.: L* about 0.9 m for LOX/propane | +-60 mm |
| `conv_len` | 80 mm | est. | +-20 mm |
| `exit_dia` | 382 mm | S4 + S6: ESA's liftoff photo, the five front exits (122.5-125 px) against the 651 px heat shield as wide as the stated 2 m stage; area ratio then about 17 | +-8 % |
| `nozzle_len` | 432 mm | derived: 80 % bell for area ratio 17 (est.); S6's render shows about one exit diameter of bell below the heat shield | +-80 mm |
| `liner` | 1.2 mm | est.: hot wall | +-0.4 mm |
| `gap` | 2 mm | est.: coolant passage (continuous annulus) | +-0.8 mm |
| `jacket` | 2.5 mm | est.: outer wall | +-1 mm |
| `head_od` | 200 mm | est.: injector head | +-40 mm |
| `head_h` | 70 mm | est.: injector head with LOX dome and propane manifold | +-20 mm |

## What the evidence pins down

- the TCA is printed in house on AMCM M 450 and EOS M 290 machines (S1)
- LOX/propane; nine engines on stage 1 (S1)
- nozzle exit 382 mm +-8 % (S4 scaled from S6's 2 m)
- 75 kN sea-level thrust (S5)

## Still guessed

- chamber pressure, throat and chamber
- cooling layout
- how many printed pieces make up the TCA
- **Plausible, not from evidence:** chamber, throat and injector sizes (7 MPa and contraction ratio 3 assumed)
- **Plausible, not from evidence:** the TCA drawn as one body; the AMCM M 450 builds at most 450 x 450 x 400 mm (S7), so the about 0.73 m TCA is probably printed in two or more pieces (joints not shown)
- **Plausible, not from evidence:** coolant drawn as a continuous annulus with a propane inlet manifold at the nozzle exit
- **Plausible, not from evidence:** IN718: the alloy is not public (a copper alloy liner is also plausible)

## Model and FT-1

- Bounding box 440.4 × 437.2 × 892.5 mm, volume 4445.9 cm³ (36411.6 g in IN718 by handbook density; 11870.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0343x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0252 (up axis y, height 437.19 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0343 (up axis y, height 437.19 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0221 (up axis y, height 437.19 mm)
- Fine features: smallest wall 0.0412 mm at 0.0343 scale: BELOW FT-1's resolution (< 0.2 mm, est.)
- Full-size section that fits: a full-size 11 mm segment of the chamber wall at the throat on the T3 plate

## Printing it on FT-1

The TCA is about 0.44 m across and 0.89 m long (est.), beyond FT-1. A full-size wall segment at the throat keeps the
1.2 mm liner and 2 mm coolant passage at true size; the whole TCA at 0.06x fits the D40 plate as a shape model.
