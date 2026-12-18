# KAERI DED aluminum-bronze divertor cooling mock-up (enhanced: integral printed tubes), KoHLT-EB tested: reconstruction

Thermo-hydraulic mock-up for a water-cooled divertor target, printed by DED in aluminum bronze.

Catalog row `kaeri-ded-al-bronze-divertor-cooling-mockups` in [`../catalog.md`](../catalog.md). Process DED, material aluminum bronze. **Fidelity B**: S2 fig. 3 dimensions the block, tubes, tube spacing, tapers and tube legs; only the shape where each taper meets the block is scaled from its end view.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `kaeri-ded-al-bronze-divertor-cooling-mockups.step` and `kaeri-ded-al-bronze-divertor-cooling-mockups.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Manufacturing and High Heat Load Testing of 3D Printed Divertor Mockups for Nuclear Fusion Reactor (KNS Spring Meeting 2018)](https://kns.org/files/pre_paper/39/18S-367%EA%B9%80%EC%84%9D%EA%B6%8C.pdf) (Korea Atomic Energy Research Institute (KAERI), 2018-05) | copyrighted, cited only | DED-printed Al-bronze mock-ups; fig. 3 enhanced mock-up photos (two tubes each end); fig. 4 optimized mock-up with a swirl tape (CAD cut-away); KoHLT-EB: 485 C at 5 MW/m2 |
| S2 | [Fabrication and Qualification Testing of Plasma Facing Components for the Nuclear Fusion Research (KNS Autumn Meeting 2018)](https://kns.org/files/pre_paper/40/18A-383%EA%B9%80%EC%84%9D%EA%B6%8C.pdf) (Korea Atomic Energy Research Institute (KAERI), 2018-10) | copyrighted, cited only | fig. 3 dimensioned drawings of the reference and enhanced/optimized mock-ups; table 1: 98 x 35 mm target area, water 0.22 kg/s at 8.5 bar; enhanced and optimized mock-ups to 6.5 MW/m2 |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

The drawing in S2 fig. 3: a 100 x 36 x 18 mm block heated on its 100 x 36 mm face, with two 8 mm tubes (6 mm bore) 18 mm apart at mid-height. Each tube flares over 30 mm into a 12 x 7 mm oval on the block face (scaled from the end view) and runs 200 mm out on one side and 150 mm on the other, staggered so the fittings clear each other. The 6 mm bore runs straight through.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `block_l` | 100 mm | S2 fig. 3: 100 mm block | +-0 |
| `block_w` | 36 mm | S2 fig. 3: 36 mm wide (the heated face, 98 x 35 mm target area in table 1) | +-0 |
| `block_h` | 18 mm | S2 fig. 3: 18 mm tall (reference drawing and the enhanced mock-up's end view) | +-0 |
| `tube_od` | 8 mm | S2 fig. 3: 8 mm tube | +-0 |
| `tube_id` | 6 mm | S2 fig. 3: 6 mm bore | +-0 |
| `tube_pitch` | 18 mm | S2 fig. 3: tubes 18 mm apart, at mid-height in the end view | +-0 |
| `taper_l` | 30 mm | S2 fig. 3: 30 mm tapered transition from each tube into the block | +-0 |
| `taper_w` | 12 mm | S2 fig. 3 end view, scaled against the 36 mm width: the taper meets the block 12 mm wide | +-1.5 |
| `taper_h` | 7 mm | S2 fig. 3 end view, scaled: and 7 mm tall | +-1.5 |
| `leg_long` | 200 mm | S2 fig. 3: one leg of each tube 200 mm from the block (taper included) | +-0 |
| `leg_short` | 150 mm | S2 fig. 3: the other leg 150 mm; the two tubes are staggered | +-0 |

## What the evidence pins down

- DED-printed aluminum bronze, tubes printed integral with the block (S1)
- 100 x 36 x 18 mm block; 8/6 mm tubes 18 mm apart at mid-height; 30 mm tapers; legs of 200 and 150 mm, staggered (S2 fig. 3)
- heated area 98 x 35 mm; water 0.22 kg/s at 8.5 bar; tested to 6.5 MW/m2 in KoHLT-EB (S1, S2)

## Still guessed

- the bore's shape inside the block
- the swirl tape of the optimized mock-up (not modeled)
- **Plausible, not from evidence:** the tapers' 12 x 7 mm oval ends (scaled)
- **Plausible, not from evidence:** a straight 6 mm bore through the block

## Model and FT-1

- Bounding box 500.0 × 36.0 × 18.0 mm, volume 75.5 cm³ (None g in aluminum bronze by handbook density; 201.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.232x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.232 (up axis z, height 18.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0716 (up axis y, height 36.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0416 (up axis y, height 36.0 mm)
- Fine features: smallest wall 0.232 mm at 0.232 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the top 11 mm of the 100 x 36 mm block, with both bores

## Printing it on FT-1

The block alone is 100 x 36 x 18 mm. Print its top 11 mm full size, face up, on T3: the heated face and both bores, which the cut opens along their lower edge. FT-1's powders don't include aluminum bronze, so this checks the geometry only.
