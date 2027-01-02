# Laser-melted 316L 2D range modulator for scanned proton therapy, 19 x 19 pyramid pins (THM Giessen / GSI / Marburg Ion-Beam Therapy Center; TRUMPF TruPrint 1000): reconstruction

A static beam modulator placed in front of a target in a scanned proton beam: each pyramid pin spreads the single-energy Bragg peak into a 5 cm spread-out Bragg peak (SOBP), so one energy layer covers the target depth. S1 used it to test the workflow before patient-specific 3D modulators; measured dose agreed with Monte Carlo to within 4 %, with small distal-edge errors traced to the laser-melting accuracy.

Catalog row `marburg-thm-truprint1000-316l-2d-proton-range-modulator` in [`../catalog.md`](../catalog.md). Process LPBF, material 316L. **Fidelity B**: S1 states the pin count (19 x 19), the 3 mm pin base, the 1 mm base plate, the 3 mm walls, the overall 66 x 69 x 60 mm and the stopping-power factor that sets the pin height (50 mm / 5.60 = 8.93 mm). The pin profile is digitized from S1's published plot (S2 fig. 7). Only the bar heights, widths and notches are estimated from the photo.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`marburg-thm-truprint1000-316l-2d-proton-range-modulator.step`](marburg-thm-truprint1000-316l-2d-proton-range-modulator.step), [`marburg-thm-truprint1000-316l-2d-proton-range-modulator.stl`](marburg-thm-truprint1000-316l-2d-proton-range-modulator.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Monte Carlo simulations and dose measurements of 2D range-modulators for scanned particle therapy (Z Med Phys 31 (2021) 203-214)](https://doi.org/10.1016/j.zemedi.2020.06.008) (Simeonov, Weber, Schuy, Engenhart-Cabillic, Penchev, Durante, Zink (THM Giessen, GSI, Marburg Ion-Beam Therapy Center), 2021) | copyrighted (read in the thesis S2, which reprints it) | sec. 2.1-2.2: 19 x 19 pins on a 3 x 3 mm pin base, 1 mm base plate, 3 mm side walls, positioning bars; 316L at 7.95 g/cm3 on a TRUMPF TruPrint 1000; steel RM 66 x 69 x 60 mm, about 7 h build; pin heights scaled by a water-equivalent stopping power of 5.60; fig. 2 pin profile; fig. 4 photo |
| S2 | [Development, manufacturing and validation of 2D and 3D range-modulators for scanned particle therapy (doctoral thesis, Philipps-Universitaet Marburg)](https://doi.org/10.17192/z2024.0170) (Y. Simeonov, 2024) | open access thesis (cited; figures not reproduced) | fig. 7 (= S1 fig. 2): improved pin profile, height 0-50 mm water equivalent vs half pin base 0-1.5 mm; fig. 8 (= S1 fig. 4): photo of the steel RM with its wall and three positioning bars |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 states 19 x 19 pins on a 3 x 3 mm base, a 1 mm base plate, 3 mm side walls, positioning bars, 316L on a
   TruPrint 1000, and an overall 66 x 69 x 60 mm. The three numbers add up if the pins fill 57 x 57 mm inside the
   walls (63 mm frame), two 3 mm side bars sit on the outside of opposite walls (69 mm) and one 3 mm bar on the back
   wall (66 mm), reaching 60 mm high.
2. The improved pin profile (half-width vs water-equivalent height, 0-50 mm) is digitized from S1 fig. 2 / S2 fig. 7
   at 17 heights and scaled in height by S1's stopping-power factor 5.60: 8.93 mm tall, 2.46 mm square at the foot,
   0.49 mm square at the flat tip.
3. Each pin is a polyhedron through those squares; 361 copies are fused with the plate, the walls and the bars.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `n_pins` | 19 per side | S1 sec. 2.1 (stated): 19 x 19 pins | exact |
| `pitch` | 3 mm | S1 sec. 2.1 (stated): pin base increased to 3 mm x 3 mm | exact (design) |
| `base_plate` | 1 mm | S1 sec. 2.1 (stated): 1 mm thick base plate | design |
| `wall` | 3 mm | S1 sec. 2.1 (stated): 3 mm thick side walls | design |
| `sobp_wet` | 50 mm | S1 fig. 2 / S2 fig. 7 (stated): pin optimized for a 5 cm SOBP, 50 mm water-equivalent tall | design |
| `rsp` | 5.6 - | S1 sec. 2.1 (stated): water-equivalent relative stopping power of 316L, 5.60, used to scale the pin height | FLUKA value |
| `pin_h` | 8.93 mm | computed: 50 mm / 5.60 | +-0.1 mm |
| `base_half` | 1.228 mm | S2 fig. 7(a), digitized: half-width at the pin foot (groove 0.54 mm wide) | +-0.02 mm |
| `tip_half` | 0.245 mm | S2 fig. 7(a), digitized: flat tip, half-width 0.245 mm | +-0.02 mm |
| `overall_x` | 69 mm | S1 sec. 2.2 (stated): steel RM 66 x 69 x 60 mm; 57 mm of pins + 2 x 3 mm walls + 2 x 3 mm side bars = 69 mm (our reading of the three numbers) | stated |
| `overall_y` | 66 mm | S1 sec. 2.2 (stated); 57 + 2 x 3 mm walls + 3 mm back bar = 66 mm (our reading) | stated |
| `overall_z` | 60 mm | S1 sec. 2.2 (stated): taken as the top of the center positioning bar | stated |
| `wall_h` | 10 mm | est.: walls just above the pin tips (1 mm plate + 8.93 mm pins) as in S1 fig. 4 | +-1 mm |
| `bar_t` | 3 mm | est.: makes the stated 66 and 69 mm add up (see overall_x, overall_y) | +-1 mm |
| `bar_w` | 6 mm | est.: S1 fig. 4, bar width about a tenth of the frame width | +-2 mm |
| `side_bar_h` | 42 mm | est.: S1 fig. 4, side bars about 0.7 of the center bar's height | +-8 mm |
| `notch` | 2 mm | est.: S1 fig. 4, laser-alignment notch near the top of each side bar and a cross-slot on the center bar | +-1 mm |

## What the evidence pins down

- a 57 x 57 mm field of 361 pyramid pins on a 3 mm pitch, 8.9 mm tall, on a 1 mm plate (S1)
- the pin profile: 2.46 mm square at the foot (0.54 mm grooves), 0.49 mm flat tip (S1 fig. 2)
- the 66 x 69 x 60 mm envelope and the 7 h build on a TruPrint 1000 in 316L (S1)

## Still guessed

- bar heights and notch shapes
- wall height
- any support or build-plate features
- **Plausible, not from evidence:** positioning-bar heights, widths and notches (photo, S1 fig. 4)
- **Plausible, not from evidence:** wall height just above the pin tips
- **Plausible, not from evidence:** pins as polyhedra through 17 digitized squares

## Model and FT-1

- Bounding box 69.0 × 66.0 × 60.0 mm, volume 20.9 cm³ (166.0 g in 316L by handbook density; 55.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.25x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.183 (up axis z, height 60.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.25 (up axis z, height 60.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.234 (up axis z, height 60.0 mm)
- Fine features: smallest wall 0.122 mm at 0.25 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.54 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.135 mm at 0.25 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 34 mm disk of the pin field with its 1 mm plate on the D40 plate (10 mm tall)

## Printing it on FT-1

The whole modulator (69 x 66 x 60 mm) is too big for FT-1, but the part that matters is the pin field: 1 mm plate plus
8.9 mm pins, 10 mm tall. A 34 mm disk of it fits the D40 plate (11 x 11 pins), and a 45 mm wide strip with one wall
fits the T3 plate under its 11 mm height. The pins are a clean resolution test in FT-1's second powder: 0.49 mm tips,
0.54 mm grooves at the foot, and a 50-step dose response that shows any profile error in a proton beam.
