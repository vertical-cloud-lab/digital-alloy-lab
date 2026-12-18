# KAERI DED aluminum-bronze divertor cooling mock-up (enhanced: integral printed tubes), KoHLT-EB tested: reconstruction

Thermo-hydraulic mock-up for a water-cooled divertor target, printed by DED in aluminum bronze.

Catalog row `kaeri-ded-al-bronze-divertor-cooling-mockups` in [`../catalog.md`](../catalog.md). Process DED, material aluminum bronze. **Fidelity D**: only the 98 x 35 mm heated area is stated (S2); the block, the two tubes and their positions are estimated from undimensioned photos (S1 fig. 3).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `kaeri-ded-al-bronze-divertor-cooling-mockups.step` and `kaeri-ded-al-bronze-divertor-cooling-mockups.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Manufacturing and High Heat Load Testing of 3D Printed Divertor Mockups for Nuclear Fusion Reactor (KNS Spring Meeting 2018)](https://kns.org/files/pre_paper/39/18S-367%EA%B9%80%EC%84%9D%EA%B6%8C.pdf) (Korea Atomic Energy Research Institute (KAERI), 2018-05) | copyrighted, cited only | DED-printed Al-bronze mock-ups; fig. 3 enhanced mock-up photos (two tubes each end); fig. 4 optimized mock-up with a swirl tape (CAD cut-away); KoHLT-EB: 485 C at 5 MW/m2 |
| S2 | [Fabrication and Qualification Testing of Plasma Facing Components for the Nuclear Fusion Research (KNS Autumn Meeting 2018)](https://kns.org/files/pre_paper/40/18A-383%EA%B9%80%EC%84%9D%EA%B6%8C.pdf) (Korea Atomic Energy Research Institute (KAERI), 2018-10) | copyrighted, cited only | table 1: 98 x 35 mm target area, water 0.22 kg/s at 8.5 bar; enhanced and optimized mock-ups to 6.5 MW/m2 |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A 100 x 40 x 25 mm block with two integral tubes (10 mm OD, 6 mm bore) along its length, 7 mm under the heated face and 20 mm apart, continuing 120 mm past each end. A 0.2 mm pad marks the 98 x 35 mm heated area.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `heated_len` | 98 mm | S2 table 1: target area 98 x 35 mm | +-0 |
| `heated_w` | 35 mm | S2 table 1: target area 98 x 35 mm | +-0 |
| `block_l` | 100 mm | est.: just longer than the 98 mm heated length (S1 fig. 3) | +-10 |
| `block_w` | 40 mm | est.: just wider than the 35 mm heated width | +-5 |
| `block_h` | 25 mm | est.: S1 fig. 3 end view | +-8 |
| `tube_od` | 10 mm | est.: S1 fig. 3, tubes about a quarter of the block width | +-3 |
| `tube_id` | 6 mm | est.: KAERI's earlier printed-tube design used 6 mm ID and a 2 mm wall (KNS 2016) | +-2 |
| `tube_pitch` | 20 mm | est.: two tubes side by side (S1 fig. 3) | +-5 |
| `tube_depth` | 7 mm | est.: tube axis under the heated face | +-3 |
| `tube_len` | 120 mm | est.: S1 fig. 3, tubes about as long as the block on each side | +-40 |

## What the evidence pins down

- DED-printed aluminum bronze, tubes printed integral with the block (S1)
- heated area 98 x 35 mm; water 0.22 kg/s at 8.5 bar; tested to 6.5 MW/m2 in KoHLT-EB (S1, S2)

## Still guessed

- every dimension except the heated area
- the swirl tape of the optimized mock-up (not modeled)
- **Plausible, not from evidence:** 100 x 40 x 25 mm block
- **Plausible, not from evidence:** two 10/6 mm tubes 20 mm apart, 7 mm under the heated face
- **Plausible, not from evidence:** 120 mm tube stubs at each end
- **Plausible, not from evidence:** the 0.2 mm pad that marks the heated footprint

## Model and FT-1

- Bounding box 340.0 × 40.0 × 25.2 mm, volume 119.2 cm³ (None g in aluminum bronze by handbook density; 318.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.326x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.326 (up axis z, height 25.2 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.105 (up axis y, height 40.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0612 (up axis y, height 40.0 mm)
- Fine features: none flagged
- Full-size section that fits: a 100 x 40 x 11 mm slab of the heated side with both bores

## Printing it on FT-1

Print a full-size 11 mm slab of the heated side (the face and both 6 mm bores), face down, on T3; FT-1's powders don't include aluminum bronze, so this checks the geometry only.
