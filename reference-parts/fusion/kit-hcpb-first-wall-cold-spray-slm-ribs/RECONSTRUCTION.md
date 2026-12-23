# KIT HCPB first-wall demonstrator: three helium channels under a cold-sprayed P92 cover, with SLM semi-detached ribs: reconstruction

Helium-cooled first wall of a breeding-blanket module, with ribs that raise heat transfer on the plasma side.

Catalog row `kit-hcpb-first-wall-cold-spray-slm-ribs` in [`../catalog.md`](../catalog.md). Process Cold spray + LPBF ribs, material P92 (cold spray) on 9Cr steel, Eurofer-type SLM ribs. **Fidelity D**: the three-channel layout, the process chain, the ribs on pins and their ~0.1 mm clearance are stated (S1); the channel size, wall thicknesses and rib shape are estimated.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `kit-hcpb-first-wall-cold-spray-slm-ribs.step` and `kit-hcpb-first-wall-cold-spray-slm-ribs.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Advances in additive manufacturing of fusion materials (KIT repository version)](https://publikationen.bibliothek.kit.edu/1000135038/150421104) (Karlsruhe Institute of Technology with Hermle, 2021) | copyrighted, cited only | cold-spray process chain (fig. 1-6), three-channel plate, channels > 500 mm, semi-detached SLM ribs on riveting pins with ~0.1 mm clearance (fig. 7) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A 100 mm length of a three-channel first-wall plate (heated side at the bottom), with a V-shaped rib on a pin every 25 mm in each channel, its wings held 0.1 mm off the heated wall as S1 describes. The cold-spray cover is the top 4 mm and is not separated from the substrate in the model.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `len` | 100 mm | est.: a 100 mm length of the > 500 mm channels (S1) | +-0 |
| `n_ch` | 3 count | S1: three parallel channels | +-0 |
| `ch_w` | 15 mm | est.: helium channel width | +-5 |
| `ch_h` | 12 mm | est.: helium channel height | +-4 |
| `pitch` | 20 mm | est.: channel pitch | +-5 |
| `fw_t` | 3 mm | est.: heated wall between the channel and the plasma side | +-1 |
| `cover_t` | 4 mm | est.: cold-sprayed P92 cover above the channels | +-2 |
| `rib_t` | 1 mm | est.: rib thickness | +-0.5 |
| `rib_h` | 3 mm | est.: rib height above the heated wall | +-1 |
| `rib_gap` | 0.1 mm | S1: about 1/10 mm between the rib wings and the channel surface | +-0.05 |
| `pin_d` | 2 mm | est.: riveting pin diameter | +-1 |
| `rib_pitch` | 25 mm | est.: rib spacing along the channel | +-10 |

## What the evidence pins down

- three parallel helium channels, > 500 mm long, closed by a cold-sprayed P92 cover then HIPed (S1)
- SLM semi-detached ribs on riveting pins on the heated side, ~0.1 mm clear of the wall (S1)

## Still guessed

- all cross-section dimensions
- the rib shape and spacing
- **Plausible, not from evidence:** 15 x 12 mm channels at 20 mm pitch
- **Plausible, not from evidence:** V-shaped ribs every 25 mm
- **Plausible, not from evidence:** 3 mm heated wall, 4 mm cover

## Model and FT-1

- Bounding box 100.0 × 60.0 × 19.0 mm, volume 60.7 cm³ (None g in P92 (cold spray) on 9Cr steel, Eurofer-type SLM ribs by handbook density; 162.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.579x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.579 (up axis z, height 19.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.307 (up axis z, height 19.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.204 (up axis y, height 60.0 mm)
- Fine features: smallest channel/hole 0.1 mm full size: BELOW FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.0579 mm at 0.579 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: one channel cell with a rib (25 x 20 x 8 mm), full size

## Printing it on FT-1

100 x 60 x 19 mm. A full-size 11 mm tall slice across the channels does not include the ribs; better, print one channel's rib-and-pin cell (about 25 x 20 x 8 mm) at full size to test the 0.1 mm clearance, which is far below FT-1's resolution and would fuse; it shows where the limit is.
