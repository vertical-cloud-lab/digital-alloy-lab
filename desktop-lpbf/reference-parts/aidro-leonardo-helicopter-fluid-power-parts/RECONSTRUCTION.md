# Aidro helicopter hydraulic manifold block (stand-in): reconstruction

Aidro supplies additively manufactured aluminum fluid-power parts for Leonardo Helicopters (S1); the parts are not named. This block is a generic manifold, low value as a likeness.

Catalog row `aidro-leonardo-helicopter-fluid-power-parts` in [`../catalog.md`](../catalog.md). Process LPBF (Aidro runs EOS M290; process for these parts not stated), material Aluminum (alloy not stated); AlSi10Mg stand-in. **Fidelity D**: S1 says only that the supplied parts are aluminum fluid-power parts; the named parts are undisclosed, so the shape is a generic AM hydraulic manifold.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`aidro-leonardo-helicopter-fluid-power-parts.step`](aidro-leonardo-helicopter-fluid-power-parts.step), [`aidro-leonardo-helicopter-fluid-power-parts.stl`](aidro-leonardo-helicopter-fluid-power-parts.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Aidro selected to supply flight-ready metal 3D printed parts for Leonardo Helicopters](https://3dprintingindustry.com/news/aidro-selected-to-supply-flight-ready-metal-3d-printed-parts-for-leonardo-helicopters-210265/) (3D Printing Industry, 2022-06-07) | copyrighted, cited only | says aluminum fluid-power (hydraulic) parts; no geometry |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

No part is identified. A compact manifold block with a plausible internal passage network and port counterbores stands in, chosen to test channel clearing in aluminum.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `blk_l` | 60 mm | est.: compact manifold | +-25 mm |
| `blk_w` | 40 mm | est. | +-15 mm |
| `blk_h` | 30 mm | est. | +-12 mm |
| `chan_dia` | 6 mm | est.: main passage | +-2 mm |
| `port_dia` | 9 mm | est.: port counterbore | +-3 mm |
| `wall` | 3 mm | est.: minimum wall around a channel | unknown |
| `bolt` | 5.5 mm | est. | +-1 mm |

## What the evidence pins down

- aluminum hydraulic-type parts for Leonardo helicopters

## Still guessed

- every part, dimension and passage
- **Plausible, not from evidence:** a 60 x 40 x 30 mm block with three ports and 6 mm internal passages
- **Plausible, not from evidence:** everything

## Model and FT-1

- Bounding box 60.0 × 40.0 × 30.0 mm, volume 66.1 cm³ (None g in Aluminum (alloy not stated); AlSi10Mg stand-in by handbook density; 176.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.5x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.367 (up axis z, height 30.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.5 (up axis z, height 30.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.32 (up axis y, height 40.0 mm)
- Fine features: none flagged
- Full-size section that fits: a 60 x 40 x 11 mm slice through the passages at full size on the T3 plate

## Printing it on FT-1

Block is 60 x 40 x 30 mm; FT-1's best whole-part scale is about 0.5 on D40 or T3 (the 6 mm passages drop to 3 mm, still fine). Better: print a **60 x 40 x 11 mm slab** at full size with the passages cut open to the surface (a sectioned manifold), which checks powder removal from 6 mm bores.
