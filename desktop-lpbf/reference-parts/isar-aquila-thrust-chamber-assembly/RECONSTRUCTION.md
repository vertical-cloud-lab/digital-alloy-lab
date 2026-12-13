# Isar Aerospace Aquila thrust chamber assembly (LPBF in house on AMCM M 450 and EOS M 290; Spectrum, orbit 2026): reconstruction

The thrust chamber assembly of Isar Aerospace's Aquila, the LOX/propane engine of the Spectrum launcher (nine on the first stage, one vacuum version on the second). Isar prints the TCA in house on AMCM M 450 and EOS M 290 machines, the part EOS calls the heaviest, longest-lead and most expensive to make by other means (S1). Spectrum reached orbit on its second flight on 5 September 2026 (S1).

Catalog row `isar-aquila-thrust-chamber-assembly` in [`../catalog.md`](../catalog.md). Process LPBF, material IN718. **Fidelity D**: the source says the TCA is printed on the two machines but gives no dimension or thrust; the chamber is sized for an assumed 75 kN, 7 MPa engine and drawn as one piece.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`isar-aquila-thrust-chamber-assembly.step`](isar-aquila-thrust-chamber-assembly.step), [`isar-aquila-thrust-chamber-assembly.stl`](isar-aquila-thrust-chamber-assembly.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [How EOS and AMCM technology helped Isar Aerospace reach orbit on second attempt](https://www.voxelmatters.com/how-eos-and-amcm-technology-helped-isar-aerospace-reach-orbit-on-second-attempt/) (VoxelMatters, 2026-09-07) | copyrighted, cited only | TCA printed on AMCM M 450 and EOS M 290; propane/LOX; nine engines on stage 1; flights |
| S2 | [Isar Aerospace Completes 260-Second Hot Fire Test](https://europeanspaceflight.com/isar-aerospace-completes-260-second-hot-fire-test/) (European Spaceflight, 2023-10) | copyrighted, cited only | 260 s firing and six restarts at Esrange |
| S3 | [Isar Aerospace launches Spectrum, fails early in first stage flight](https://www.nasaspaceflight.com/2025/03/isar-first-launch/) (NASASpaceflight.com, 2025-03) | copyrighted, cited only | first flight (context) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the machines and the part (TCA) but no size; S2 gives the test record.
2. An assumed 75 kN, 7 MPa engine with Cf 1.6 has a 92 mm throat; a 157 mm chamber (180 mm cylindrical, 70 mm
   convergent) and a 330 mm bell to area ratio 12 (320 mm exit).
3. Walls: 1.2 mm liner, 2 mm coolant annulus, 2.5 mm jacket; a 200 mm injector head with a LOX dome and axial inlet;
   a propane manifold ring and port at the nozzle exit (all est.).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `thrust` | 75 kN | est.: assumed sea-level thrust class (not in the sources read) | +-30 % |
| `pc` | 7 MPa | est.: gas-generator-class chamber pressure | +-30 % |
| `cf` | 1.6 - | est. | +-5 % |
| `throat_dia` | 92.3 mm | derived: At = F / (Cf x Pc) | +-20 % |
| `chamber_dia` | 157 mm | est.: contraction ratio about 2.9 | +-20 % |
| `chamber_len` | 180 mm | est. | +-50 mm |
| `conv_len` | 70 mm | est. | +-20 mm |
| `exit_dia` | 319.9 mm | est.: area ratio 12 for a sea-level booster engine | +-20 % |
| `nozzle_len` | 330 mm | est. | +-80 mm |
| `liner` | 1.2 mm | est.: hot wall | +-0.4 mm |
| `gap` | 2 mm | est.: coolant passage (continuous annulus) | +-0.8 mm |
| `jacket` | 2.5 mm | est.: outer wall | +-1 mm |
| `head_od` | 200 mm | est.: injector head | +-40 mm |
| `head_h` | 70 mm | est.: injector head with LOX dome and propane manifold | +-20 mm |

## What the evidence pins down

- the TCA is printed in house on AMCM M 450 and EOS M 290 machines (S1)
- LOX/propane; nine engines on stage 1 (S1)

## Still guessed

- all geometry
- thrust
- cooling layout
- how many printed pieces make up the TCA
- **Plausible, not from evidence:** every dimension (75 kN, 7 MPa, area ratio 12 assumed)
- **Plausible, not from evidence:** a one-piece TCA (injector head, chamber, nozzle)
- **Plausible, not from evidence:** coolant drawn as a continuous annulus with a propane inlet manifold at the nozzle exit
- **Plausible, not from evidence:** IN718: the alloy is not public (a copper alloy liner is also plausible)

## Model and FT-1

- Bounding box 407.9 × 375.1 × 739.2 mm, volume 3663.4 cm³ (30003.6 g in IN718 by handbook density; 9781.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.04x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0293 (up axis y, height 375.12 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.04 (up axis y, height 375.12 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0266 (up axis x, height 407.94 mm)
- Fine features: smallest wall 0.048 mm at 0.04 scale: BELOW FT-1's resolution (< 0.2 mm, est.)
- Full-size section that fits: a full-size 11 mm segment of the chamber wall at the throat on the T3 plate

## Printing it on FT-1

The TCA is about 0.33 m across and 0.65 m long (est.), beyond FT-1. A full-size wall segment at the throat keeps the
1.2 mm liner and 2 mm coolant passage at true size; the whole TCA at 0.06x fits the D40 plate as a shape model.
