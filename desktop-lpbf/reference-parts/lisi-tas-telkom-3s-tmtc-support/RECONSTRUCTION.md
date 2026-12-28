# Telkom 3S TMTC antenna support (Thales Alenia Space / LISI Aerospace AM, LPBF AlSi7Mg0.6, 2017): shape from one photo, size estimated: reconstruction

Support for the telemetry and telecommand (TMTC) antenna of Telkom 3S, an Indonesian geostationary telecom satellite built by Thales Alenia Space (Spacebus 4000B2, launched February 2017). It is one of the aluminum laser-beam-melted secondary structures that LISI Aerospace AM printed for TAS (S1).

Catalog row `lisi-tas-telkom-3s-tmtc-support` in [`../catalog.md`](../catalog.md). Process LPBF (LISI Aerospace Additive Manufacturing), material F357. **Fidelity D**: topology from the single small published photo (S1 Fig. 1, about 150 px wide); no dimension is published, so the 280 mm frame length that scales everything is an estimate (+-40 %).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`lisi-tas-telkom-3s-tmtc-support.step`](lisi-tas-telkom-3s-tmtc-support.step), [`lisi-tas-telkom-3s-tmtc-support.stl`](lisi-tas-telkom-3s-tmtc-support.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive manufacturing of Scalmalloy satellite parts (EUCASS 2019, DOI 10.13009/EUCASS2019-677)](https://www.eucass.eu/doi/EUCASS2019-0677.pdf) (CNES, Thales Alenia Space France, LISI Aerospace Additive Manufacturing, 2019) | copyrighted (authors), cited only (photo kept in the private cache) | Fig. 1: photo of the Telkom 3S TMTC support (in orbit since February 2017) among TAS aluminum LBM flight parts; AlSi7Mg0.6 is the alloy of these parts (Sec. 2-4) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's Fig. 1 has a small photo (153 x 113 px) of the support: a flat frame, slanted, with a rounded opening at one
   end and a triangulated frame at the other, on organic legs that gather to small round feet.
2. No dimension is published. The frame length is assumed to be 280 mm (similar TAS antenna supports are a few
   hundred mm), giving 2.4 mm/px; frame depth, opening, height and leg sizes are read off the photo at that scale.
3. Treat the absolute size as unknown (+-40 %); the topology is the useful part.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `frame_len` | 280 mm | est.: assumed; a TMTC antenna support of the Koreasat kind is a few hundred mm — sets the scale for everything read off the photo (117 px) | +-40 % |
| `frame_w` | 115 mm | S1 photo, frame depth about 0.4 x its length (foreshortened, est.) | +-40 % |
| `frame_t` | 5 mm | est.: flat machined frame | +-2 mm |
| `rim` | 12 mm | S1 photo, frame rim about 4-5 px | +-4 mm |
| `opening` | 72 mm | S1 photo, rounded opening about 30 px long at one end | +-40 % |
| `height` | 149 mm | S1 photo, frame to the lowest foot about 62 px | +-40 % |
| `slant` | 10 deg | S1 photo, the frame rises toward the triangulated end | +-6 deg |
| `leg_r` | 5 mm | S1 photo, legs about 4 px wide | +-2 mm |
| `foot_r` | 11 mm | est.: round foot pads | +-4 mm |
| `foot_t` | 6 mm | est. | +-2 mm |
| `hole` | 5.5 mm | est.: M5 clearance in feet and frame | +-1 mm |

## What the evidence pins down

- a slanted flat interface frame with a rounded opening at one end and a triangulated frame at the other, on organic legs to small round feet (S1 Fig. 1)
- AlSi7Mg0.6, LISI AM for TAS, in orbit since February 2017 (S1)

## Still guessed

- all dimensions
- what mounts on the frame (a TMTC antenna is implied by the name)
- **Plausible, not from evidence:** absolute size (280 mm frame length assumed)
- **Plausible, not from evidence:** the triangulated windows and hole positions in the frame
- **Plausible, not from evidence:** three feet and the leg layout (the photo hides the back)

## Model and FT-1

- Bounding box 276.6 × 115.0 × 173.3 mm, volume 232.2 cm³ (622.2 g in F357 by handbook density; 619.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.115x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0957 (up axis y, height 115.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.115 (up axis y, height 115.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0694 (up axis z, height 173.31 mm)
- Fine features: smallest channel/hole 0.632 mm at 0.115 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the frame's opening end with one hole and two leg roots (about 100 x 50 x 11 mm, or a 60 x 45 mm piece) on the T3 plate

## Printing it on FT-1

At an estimated 0.28 m the support does not fit FT-1. A full-size piece of the flat frame (rim, a hole and two leg
roots) fits the T3 plate in an 11 mm slice. AlSi7Mg0.6 is close to FT-1's AlSi10Mg.
