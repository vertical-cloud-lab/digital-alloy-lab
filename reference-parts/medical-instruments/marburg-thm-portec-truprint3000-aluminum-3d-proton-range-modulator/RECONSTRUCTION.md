# Laser-melted aluminum patient-specific 3D range modulator for a lung target, about 523 pins on a 3 mm pitch (THM Giessen / Marburg Ion-Beam Therapy Center; TRUMPF TruPrint 3000): reconstruction

A patient-specific 3D range modulator: each pin spreads one scan spot's Bragg peak over the target's local thickness and the pedestal under it sets the distal depth, so a single proton energy layer can cover a whole lung tumor in a fraction of a second (for FLASH-rate treatment). The aluminum version tested laser melting against the resin original; measured dose passed gamma tests at about 99 % (2D).

Catalog row `marburg-thm-portec-truprint3000-aluminum-3d-proton-range-modulator` in [`../catalog.md`](../catalog.md). Process LPBF, material AlSi10Mg. **Fidelity D**: S1 states the 3 mm pin pitch, the 10-60 mm (water equivalent) pin database, one scan spot per pin, edge pins, walls and positioning bars, and shows the part in a photo, but gives no overall size or pin-height map (the target is a patient's lung tumor). The field size is counted from the photo on the 3 mm pitch, and the pin and pedestal heights are a smooth stand-in, so the shape is plausible, not measured.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`marburg-thm-portec-truprint3000-aluminum-3d-proton-range-modulator.step`](marburg-thm-portec-truprint3000-aluminum-3d-proton-range-modulator.step), [`marburg-thm-portec-truprint3000-aluminum-3d-proton-range-modulator.stl`](marburg-thm-portec-truprint3000-aluminum-3d-proton-range-modulator.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Development, Monte Carlo simulations and experimental evaluation of a 3D range-modulator for a complex target in scanned proton therapy (Biomed Phys Eng Express 8 (2022) 035006)](https://doi.org/10.1088/2057-1976/ac5937) (Simeonov, Weber, Schuy, Engenhart-Cabillic, Penchev, Flatten, Zink (THM Giessen, Marburg, GSI), 2022) | CC BY 4.0 | sec. 2.1: pins sampled from a database of single pins 10-60 mm tall (water equivalent) on a 3 mm base, one scan spot per pin on a 3 mm raster, extra edge pins, positioning bars, side walls; aluminum 3D RM on a TRUMPF TruPrint 3000 (fig. 5 photo); 150.68 MeV/u protons; right-lung target; gamma pass about 99 % (2D) |
| S2 | [Development, manufacturing and validation of 2D and 3D range-modulators for scanned particle therapy (doctoral thesis, Philipps-Universitaet Marburg)](https://doi.org/10.17192/z2024.0170) (Y. Simeonov, 2024) | open access thesis (cited; figures not reproduced) | fig. 13 (= S1 fig. 2): lung target, single 50 mm pin, optimized modulator; fig. 15 (= S1 fig. 5): photo of the aluminum 3D RM; fig. 7: the improved pin profile shared with the 2D modulators |
| S3 | [Monte Carlo simulations and dose measurements of 2D range-modulators for scanned particle therapy (Z Med Phys 31 (2021) 203-214)](https://doi.org/10.1016/j.zemedi.2020.06.008) (Simeonov et al., 2021) | copyrighted (read in S2) | 1 mm base plate and 3 mm side walls of the sister 2D modulators |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the pin pitch (3 mm, one scan spot per pin), the pin database (10-60 mm water equivalent) and the walls
   and bars; the improved pin profile is the 2D modulators' (S2 fig. 7), scaled to each pin's height.
2. The field size is counted in S1 fig. 5 / S2 fig. 15 on the 3 mm pitch: about 27 pins across, 25 rows, inside a
   walled box about 90 mm square.
3. The target outline is drawn as a lobed ellipse, pin heights fall from 40 mm water equivalent in the middle to 10
   mm at the edge (divided by 2.1 for aluminum: 19 to 4.8 mm), and stepped pedestals up to 4 mm stand in for the
   distal shaping; the walls are about 25 mm tall, as in the photo.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `pitch` | 3 mm | S1 sec. 2.1 (stated): 3 mm pin base, one scan spot per pin on a 3 mm raster | exact |
| `pin_wet_min` | 10 mm | S1 sec. 2.1 (stated): pin database 10-60 mm (water equivalent) | stated |
| `pin_wet_max` | 60 mm | S1 sec. 2.1 (stated) | stated |
| `rsp_al` | 2.1 - | est.: water-equivalent ratio of aluminum for 100-150 MeV protons (about 2.1); S1 says only that the aluminum pins are much shorter than the polymer ones | +-0.05 |
| `field_n` | 27 pins | S2 fig. 15, counted: about 27 pins across the widest row | +-2 |
| `field_rows` | 25 pins | S2 fig. 15, counted (foreshortened): about 25 rows | +-3 |
| `inner` | 90 mm | S2 fig. 15, scaled from the 3 mm pitch: about 30 pitches inside the walls | +-6 mm |
| `wall` | 3 mm | S3 (stated for the sister 2D modulators); est. the same here | +-1 mm |
| `floor` | 1 mm | S3 (stated for the 2D modulators: 1 mm base plate); est. the same here | +-0.5 mm |
| `pin_wet_used` | 40 mm | est.: tallest stand-in pin, 40 mm water equivalent (19 mm of aluminum), so the pins stay below the walls as in S2 fig. 15 | +-10 mm |
| `pedestal_max` | 4 mm | est.: base material under the pins shapes the distal edge (S1 sec. 2.1); up to about 8 mm water equivalent here | +-3 mm |
| `wall_h` | 25 mm | S2 fig. 15, est.: wall height about a quarter of the box width | +-5 mm |
| `bar_h` | 60 mm | est.: center positioning bar, as on the 2D modulator (60 mm) | +-15 mm |
| `side_bar_h` | 45 mm | est.: S2 fig. 15, side bars about 0.7 of the center bar | +-10 mm |

## What the evidence pins down

- 3 mm pin pitch and the improved pin profile (S1, S2)
- aluminum on a TRUMPF TruPrint 3000 (S1)
- positioning bars and side walls (S1 fig. 5)

## Still guessed

- the patient-specific pin and pedestal heights
- overall size (+-6 mm)
- wall and bar heights
- **Plausible, not from evidence:** a lobed-ellipse target outline about 27 x 25 pins
- **Plausible, not from evidence:** pin heights from 10 mm (edge) to 40 mm (center) water equivalent, scaled by 2.1 for aluminum
- **Plausible, not from evidence:** stepped pedestals up to 4 mm under the pins
- **Plausible, not from evidence:** walls 25 mm tall (photo)
- **Plausible, not from evidence:** walls, floor and bars as on the sister 2D modulator

## Model and FT-1

- Bounding box 102.0 × 99.0 × 60.0 mm, volume 61.3 cm³ (163.7 g in AlSi10Mg by handbook density; 163.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.25x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.183 (up axis z, height 60.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.25 (up axis z, height 60.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.153 (up axis z, height 60.0 mm)
- Fine features: smallest wall 0.122 mm at 0.25 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.54 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.135 mm at 0.25 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: none fixed (patient-specific); print the sister 2D modulator's pin field

## Printing it on FT-1

At 102 x 99 mm with 25 mm walls the modulator does not fit FT-1, and its tallest stand-in pins (about 24 mm with their
pedestals) are over the D40 plate's 15 mm. The pins and heights are a patient's, so there is no fixed piece to print:
print the sister 2D modulator's pin field instead (same pins, known heights, in 316L).
