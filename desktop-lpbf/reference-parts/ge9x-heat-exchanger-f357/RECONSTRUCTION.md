# GE9X F357 aluminum heat exchanger (plausible cross-flow core): reconstruction

Compact heat exchanger on the GE9X, printed in F357 aluminum; the monolithic additive build replaces a brazed core (S1, S2).

Catalog row `ge9x-heat-exchanger-f357` in [`../catalog.md`](../catalog.md). Process LPBF, material F357 aluminum. **Fidelity D**: only the part's existence and alloy are public; a cross-flow brick core with thin walls is the plausible type-shape. Every dimension is an estimate.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ge9x-heat-exchanger-f357.step`](ge9x-heat-exchanger-f357.step), [`ge9x-heat-exchanger-f357.stl`](ge9x-heat-exchanger-f357.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [GE Aerospace additive manufacturing journey](https://www.tctmagazine.com/ge-aerospace-additive-manufacturing-journey/) (TCT Magazine, 2023) | copyrighted, cited only | F357 aluminum heat exchanger among the GE9X additive parts; no dimensions |
| S2 | [GE Announces Additive Manufacturing Breakthrough in Commercial Aviation](https://additivemanufacturing.media/news/ge-announces-additive-manufacturing-breakthrough-in-commercial-aviation) (Additive Manufacturing Media, 2015) | copyrighted, cited only | context: GE9X additive part count |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

No geometry is public. A cross-flow core is drawn: layers alternate between slots running along X and along Y with 0.8 mm walls, typical of LPBF aluminum heat exchangers, with solid end blocks. All sizes are estimates.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `core_l` | 80 mm | est.: plausible for this part type, not published | +-30 mm |
| `core_w` | 60 mm | est.: plausible for this part type, not published | +-20 mm |
| `core_h` | 30 mm | est.: plausible for this part type, not published | +-10 mm |
| `ch_w` | 2 mm | est.: typical LPBF aluminum cross-flow core channel | unknown |
| `ch_h` | 3 mm | est.: plausible for this part type, not published | unknown |
| `wall` | 0.8 mm | est.: thin separating walls of LPBF heat exchangers | unknown |
| `header_t` | 5 mm | est.: plausible for this part type, not published | unknown |
| `port_dia` | 14 mm | est.: plausible for this part type, not published | unknown |

## What the evidence pins down

- F357 aluminum LPBF heat exchanger on the GE9X

## Still guessed

- size, channel size and topology (cross-flow vs. counter-flow, fins vs. channels)
- headers and manifolds
- **Plausible, not from evidence:** 80 x 60 x 30 mm core (a model-size choice to keep the files small; a real core is larger) with alternating X and Y channel layers of 2.0 x 3.0 mm and 0.8 mm walls
- **Plausible, not from evidence:** end headers and size
- **Plausible, not from evidence:** the real unit is probably curved or conformal to the engine

## Model and FT-1

- Bounding box 90.0 × 87.0 × 30.0 mm, volume 141.0 cm³ (None g in F357 aluminum by handbook density; 376.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.367x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.367 (up axis z, height 30.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.303 (up axis z, height 30.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.176 (up axis z, height 30.0 mm)
- Fine features: smallest wall 0.293 mm at 0.367 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.733 mm at 0.367 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a 40 x 40 x 10 mm core coupon (about 3 layers) with alternating cross-flow layers at full size on the T3 plate

## Printing it on FT-1

The model is 90 x 87 x 30 mm (core with end blocks); a whole-part print needs about 0.37x on T3 (0.8 mm walls would drop to 0.3 mm). At full size, print a 40 x 40 x 10 mm core coupon on T3 to test powder removal from 2.0 x 3.0 mm channels and 0.8 mm walls. F357 is not an FT-1 alloy: AlSi10Mg stands in.
