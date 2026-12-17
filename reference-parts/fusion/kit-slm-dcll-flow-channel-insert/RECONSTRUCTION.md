# KIT SLM Eurofer97 double-walled flow channel insert mock-up (DCLL blanket, 110 mm): reconstruction

Electrically insulating liner for the lead-lithium channels of a DCLL breeding blanket.

Catalog row `kit-slm-dcll-flow-channel-insert` in [`../catalog.md`](../catalog.md). Process LPBF, material Eurofer97. **Fidelity C**: height, wall and gap thicknesses are stated (S1); the U-shaped flow path is read from the CAD cut view in S1 fig. 2 without dimensions, so its widths are estimated.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `kit-slm-dcll-flow-channel-insert.step` and `kit-slm-dcll-flow-channel-insert.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Fabrication of thin-walled fusion blanket components like flow channel inserts by selective laser manufacturing (EUROfusion preprint WPBB-CPR(18) 20380)](https://scipub.euro-fusion.org/wp-content/uploads/eurofusion/WPBBCPR18_20380_submitted-4.pdf) (Karlsruhe Institute of Technology, 2018) | copyrighted, cited only | Eurofer97 FCI mock-up 110 mm tall, double wall 0.8 mm each with 0.8 mm gap; fig. 2 CAD cut view (U-shaped flow path), fig. 3 built at 45 deg (BKL); 316L Y-shaped model ~140 mm, 1.5 mm walls, 1 mm gap |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

The U-shaped liquid-metal flow path is modeled as two legs and a top turn; the inner wall is that path grown by 0.8 mm, and the outer wall the band from 1.6 to 2.4 mm, leaving the stated 0.8 mm gap. A thin ring at the openings stands for the spacers that hold the walls together until the gap is filled.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `height` | 110 mm | S1: FCI model height 110 mm | +-0 |
| `wall` | 0.8 mm | S1: 0.8 mm wall thickness each | +-0 |
| `gap` | 0.8 mm | S1: gap of 0.8 mm | +-0 |
| `leg_w` | 18 mm | est.: width of each leg of the U-shaped flow path (S1 fig. 2) | +-6 |
| `leg_d` | 24 mm | est.: depth of the flow path | +-8 |
| `leg_sep` | 6.8 mm | est.: spacing between the two legs' flow paths (outer walls 2 mm apart) | +-3 |
| `turn_h` | 16 mm | est.: height of the U-turn at the top | +-5 |
| `spacer_h` | 1.5 mm | est.: spacers joining the walls at the openings (S1 says spacers, size not given) | +-1 |

## What the evidence pins down

- Eurofer97 by SLM, 110 mm tall, double wall 0.8 + 0.8 gap + 0.8 mm (S1)
- built inclined at 45 deg with supports, by BKL (S1 fig. 3)
- gap filled with ZrO2 powder and capped; electrical insulation not yet achieved (S1)

## Still guessed

- the exact flow-path shape and size
- the spacer shape
- **Plausible, not from evidence:** leg width, depth and spacing
- **Plausible, not from evidence:** the height of the U-turn
- **Plausible, not from evidence:** the end spacers as a 1.5 mm ring

## Model and FT-1

- Bounding box 47.6 × 28.8 × 110.0 mm, volume 33.6 cm³ (260.5 g in Eurofer97 by handbook density; 89.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.382x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.382 (up axis y, height 28.8 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.315 (up axis x, height 47.6 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.183 (up axis x, height 47.6 mm)
- Fine features: smallest wall 0.306 mm at 0.382 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.306 mm at 0.382 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the bottom 11 mm of both legs at full size (spacer ring, 0.8 mm double walls, 0.8 mm gap)

## Printing it on FT-1

47 x 29 x 110 mm. The bottom 11 mm of both legs fits FT-1's T3 bed at full size: built spacer-down, the two 0.8 mm walls rise from the 1.5 mm spacer ring with a 0.8 mm gap between them, the feature S1 says sits at the limit of SLM, and the gap stays open at the top so the powder can come out. Print it in 316L. A slice from mid-height would fall apart into four loose rings.
