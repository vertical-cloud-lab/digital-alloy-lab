# GE9X cyclonic inducer (envelope reconstruction): reconstruction

Cyclonic inducer in the GE9X: swirls the air so centrifugal force pushes dust to the outside of the flow before it enters the main stream, doubling durability (S1).

Catalog row `ge9x-cyclonic-inducer` in [`../catalog.md`](../catalog.md). Process LPBF, material cobalt-chrome. **Fidelity D**: the press gives the count (8 per engine), the alloy, the machine, that 13 parts became one and the purpose; size and shape are a plausible swirl tube with vanes and scavenge slots.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ge9x-cyclonic-inducer.step`](ge9x-cyclonic-inducer.step), [`ge9x-cyclonic-inducer.stl`](ge9x-cyclonic-inducer.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [A flying start: GE Aerospace's additive manufacturing journey](https://www.tctmagazine.com/ge-aerospace-additive-manufacturing-journey/) (TCT Magazine, 2023) | copyrighted, cited only | eight per engine; cobalt-chrome on a Concept Laser M2; 13 parts into one; centrifugal particle separation |
| S2 | [GE Announces Additive Manufacturing Breakthrough in Commercial Aviation](https://additivemanufacturing.media/news/ge-announces-additive-manufacturing-breakthrough-in-commercial-aviation) (Additive Manufacturing Media, 2015) | copyrighted, cited only | cobalt-chrome inducer and mixer |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

No dimensions are public. A swirl tube with four twisted vanes, two pairs of scavenge slots and a flange are drawn at estimated size (grade D).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `tube_od` | 46 mm | est.: plausible for this part type, not published | +-15 mm |
| `tube_wall` | 1.6 mm | est.: plausible for this part type, not published | +-0.6 mm |
| `tube_len` | 95 mm | est.: plausible for this part type, not published | +-30 mm |
| `vane_n` | 4 count | est.: plausible for this part type, not published | +-2 |
| `vane_t` | 1.2 mm | est.: plausible for this part type, not published | unknown |
| `vane_len` | 40 mm | est.: plausible for this part type, not published | unknown |
| `vane_twist` | 120 deg | est.: plausible for this part type, not published | unknown |
| `flange_od` | 64 mm | est.: plausible for this part type, not published | unknown |
| `flange_t` | 3 mm | est.: plausible for this part type, not published | unknown |
| `scavenge_w` | 8 mm | est.: plausible for this part type, not published | unknown |
| `scavenge_l` | 30 mm | est.: plausible for this part type, not published | unknown |

## What the evidence pins down

- cobalt-chrome LPBF, one piece from 13, 8 per engine, centrifugal separation of dust

## Still guessed

- all dimensions and the vane form
- whether it is a single tube or a curved cyclonic scoop
- **Plausible, not from evidence:** 46 mm tube with four twisted vanes and scavenge slots, flange
- **Plausible, not from evidence:** every dimension

## Model and FT-1

- Bounding box 64.0 × 64.1 × 95.1 mm, volume 28.5 cm³ (None g in cobalt-chrome by handbook density; 76.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.234x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.172 (up axis x, height 63.96 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.234 (up axis x, height 63.96 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.189 (up axis y, height 63.98 mm)
- Fine features: smallest wall 0.375 mm at 0.234 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the vane section (40 mm of tube with four twisted vanes) at 0.6 scale on D40, or full size on its side on T3

## Printing it on FT-1

At 64 x 64 x 95 mm the part is taller than any FT-1 build; the best whole-part scale is about 0.17x. Print the 40 mm vane section lying on the T3 plate at full size (1.2 mm vanes, 1.6 mm wall) to test twisted thin vanes without supports.
