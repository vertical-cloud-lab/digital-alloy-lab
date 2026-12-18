# Printed hydraulic block for a thyssenkrupp Marine Systems submarine (2.1 kg instead of 14 kg): reconstruction

Hydraulic distribution block in a thyssenkrupp Marine Systems submarine: the ports of a machined manifold block kept and the solid between them removed, 83 % lighter (S1).

Catalog row `tkms-submarine-hydraulic-block` in [`../catalog.md`](../catalog.md). Process Metal AM, likely LPBF (process not stated), material 316L. **Fidelity C**: port layout, boss sizes, struts and the top boss are scaled from tkMS's photo of the block in a hand (S1), with a thumb as the scale (+-25 %); the stated 2.1 kg checks it; the channels behind the face are plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `tkms-submarine-hydraulic-block.step` and `tkms-submarine-hydraulic-block.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive Fertigung von U-Boot-Komponenten](https://esut.de/2020/02/meldungen/industrie/19094/additive-fertigung-von-u-boot-komponenten/) (ES&T (esut.de), 2020-02-27) | copyrighted, cited only | hydraulic block for a submarine, 14 kg to 2.1 kg (83 %); photo RS236839 (tkMS, 1068 x 713 px): the printed block held in a hand, used for the port layout and sizes |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Read from tkMS's photo in S1 (downscaled to 900 px): the thumb holding the block is about 60 px across (20 mm), so 0.33 mm/px. Eleven threaded bosses face the camera, 50-110 px across (16.5-36 mm), with bores about 0.75 of their diameter; each boss's position and front-face depth was read off the photo (the BOSSES table in build.py). Thin struts tie neighboring bosses; a larger boss sits on top, one faces right, two small ports face down. Behind the face, the model joins every port to a horizontal and a vertical gallery tube, the simplest routing that matches a manifold whose solid block was cut away. The model's mass in 316L is close to the stated 2.1 kg.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `envelope_w` | 150 mm | S1 photo: about 460 px across at 0.33 mm/px (thumb as the scale) | +-25 % |
| `envelope_h` | 120 mm | S1 photo: about 365 px tall | +-25 % |
| `n_front_ports` | 11 ports | S1 photo: eleven threaded bosses face the camera | +-1 |
| `boss_od_range` | 36 mm | S1 photo: bosses 50-110 px across, so 16.5-36 mm (largest given) | +-25 % |
| `bore_ratio` | 0.72  | S1 photo: threaded bores about 0.75 of the boss OD; drawn at the thread minor diameter | +-0.05 |
| `thread_depth` | 18 mm | est.: ISO 1179 / ISO 228 G-port thread depth for 1/4-3/4 in ports | +-4 mm |
| `spine_y` | 12 mm | est.: plane behind the face where the boss backs join | +-8 mm |
| `spine_od` | 20 mm | plausible: gallery tube joining the ports (the vertical one is drawn at 19.4 mm so the two crossing tubes are not tangent) | +-5 mm |
| `spine_bore` | 10 mm | plausible: main gallery (the vertical one is drawn at 9.4 mm, for the same reason) | +-3 mm |
| `link_od` | 12 mm | plausible: branch tubes from each boss to the gallery | +-3 mm |
| `link_bore` | 6 mm | plausible: channels behind the ports (the branches to the gallery are drawn at 5.4 mm, so two equal bores never meet at right angles) | +-2 mm |
| `strut_d` | 6 mm | S1 photo: thin struts between neighboring bosses, about 18 px | +-2 mm |
| `cart_od` | 29.4 mm | S1 photo: larger boss on top, about 90 px across (29.4 rather than 30 avoids a tangency OCC cannot resolve) | +-8 mm |
| `cart_h` | 40 mm | S1 photo | +-10 mm |
| `side_od` | 24 mm | S1 photo: a boss facing right behind the largest port | +-6 mm |
| `bottom_od` | 14 mm | S1 photo: two small ports facing down under the block | +-4 mm |
| `mass_printed` | 2.1 kg | S1 (stated: 2.1 kg printed, 14 kg conventional) | stated |

## What the evidence pins down

- a cluster of eleven threaded bosses facing one way, joined by thin struts, with a larger boss on top, one facing sideways and small ports underneath (S1 photo)
- 2.1 kg printed versus 14 kg machined, for a submarine's hydraulic system (S1)

## Still guessed

- absolute size (+-25 %)
- every internal channel and which ports connect
- thread sizes
- the alloy and process
- **Plausible, not from evidence:** a gallery spine behind the face with branch tubes to every port (the photo shows only the front)
- **Plausible, not from evidence:** G-thread ports drawn at their minor diameter, 18 mm deep
- **Plausible, not from evidence:** 316L (the TechCenter's approval covers austenitic stainless)

## Model and FT-1

- Bounding box 153.5 × 62.0 × 134.0 mm, volume 257.6 cm³ (2048.2 g in 316L by handbook density; 687.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.229x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.177 (up axis y, height 62.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.229 (up axis y, height 62.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.133 (up axis y, height 62.0 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 11 mm slab through the gallery plane (about 108 x 47 mm of the port cluster) fits T3; the whole block is about 0.23x on D40

## Printing it on FT-1

About 150 x 90 x 135 mm: too big for FT-1 at full size, but a natural LPBF part. Print the whole block at about 0.25x on D40, or a full-size 11 mm slab through the gallery and branch channels (6-10 mm bores, 3 mm walls), which tests powder removal from internal channels.

## Notes

tkMS named neither the boat class nor the process; its 2020 statement says printed plastic parts were already in service and metal ones planned for new builds and spares (S1).
