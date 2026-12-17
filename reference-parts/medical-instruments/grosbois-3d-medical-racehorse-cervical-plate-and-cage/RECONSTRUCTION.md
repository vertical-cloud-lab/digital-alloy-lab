# 3D Medical equine cervical plate and cage (Clinique equine de Grosbois; 100 mm adult spine plate, porous-window titanium cage): reconstruction

Fuses two cervical vertebrae in a horse (wobbler syndrome, fracture, discospondylitis): the cage keeps the disc space open and carries bone growth, and the plate screwed to both vertebrae holds them rigid while it fuses. S1 found it stiffer than the standard 4.5 mm broad locking plate.

Catalog row `grosbois-3d-medical-racehorse-cervical-plate-and-cage` in [`../catalog.md`](../catalog.md). Process LPBF (GE Additive Mlab), material Ti-6Al-4V. **Fidelity D**: S1 states the plate's length (100 mm), the six 6.5 mm screws in a three-per-end triangular pattern and an 11 mm drill diameter; no drawing is published. The plate's width and thickness, the hole positions, the cage size and its window pattern are estimated, so grade D. The implants fit the horse's vertebrae by 3D modeling (S1); this is a flat mean-size plate, not a contoured one.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`grosbois-3d-medical-racehorse-cervical-plate-and-cage.step`](grosbois-3d-medical-racehorse-cervical-plate-and-cage.step), [`grosbois-3d-medical-racehorse-cervical-plate-and-cage.stl`](grosbois-3d-medical-racehorse-cervical-plate-and-cage.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Ex vivo biomechanical testing of a three-dimensional printed titanium plate and spacer construct and 4.5 mm locking compression plate for ventral cervical fusion of C4-C5 in the horse (Vet Surg 54(7):1344-1352)](https://doi.org/10.1111/vsu.70014) (Zedler S, Jukic C, van Eps A, Stefanovski D, Genton M, Rossignol F, 2025) | open access (PMC12528816); cited only, no figure reproduced | Methods: 100 mm adult spine plate; three 45 mm partially self-drilling cancellous screws (6.5 mm, 4.0 mm core) at each end in a triangular pattern, held by a locking cap; cage secured by two 35 mm screws; disc space cleared with three parallel overlapping 11 mm drill holes through the drill guide; HIP-treated titanium |
| S2 | [Metal 3D-printed implants are helping injured racehorses (GE Additive / Colibrium release)](https://www.pressreleasefinder.com/Colibrium_Additive/GEADPR059/en/) (GE Additive, 2023) | copyrighted, cited only | implants made by 3D Medical on GE Additive Mlab printers, titanium, cage in the ventral disc space |
| S3 | [3D-printed titanium cervical integrated spacer for C6-C7 fusion in a horse with discospondylitis (Vet Surg)](https://doi.org/10.1111/vsu.14284) (Vercherin et al., 2025) | copyrighted, cited only | the family includes a plate-and-spacer set (C2-C6) and a zero-profile anchored spacer (C6-T1) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 states the 100 mm plate, the six 45 mm 6.5 mm cancellous screws (three per end, triangular) and that the disc
   space was cleared by three overlapping 11 mm drill holes. The plate is drawn as a 100 x 22 x 3 mm flat plate with
   six 7 mm screw holes in two triangles (a mean-size, flat version; the real plate is bent to each neck).
2. The cage is a 28 x 11 x 14 mm block with three 4 mm windows, hanging below the plate on its center line.
3. The cage screws, locking cap and cage porosity are not drawn.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `plate_len` | 100 mm | S1 Methods (stated): 100 mm adult spine plate | exact |
| `plate_w` | 22 mm | est.: wide enough for a triangular three-screw pattern with 6.5 mm screws | +-30 % |
| `plate_t` | 3 mm | est.: contoured with a bending press (S1), so a few mm thick | +-40 % |
| `screw_dia` | 6.5 mm | S1 Methods (stated): 6.5 mm cancellous screws (4.0 mm core) | exact |
| `hole_dia` | 7 mm | est.: screw head clearance, 6.5 mm screw | +-0.5 mm |
| `screw_end_x` | 42 mm | est.: end screw pair about 8 mm from the plate end | +-4 mm |
| `screw_in_x` | 30 mm | est.: third screw of each triangle, 12 mm inboard | +-5 mm |
| `screw_y` | 5.5 mm | est.: pair offset from the center line | +-1.5 mm |
| `cage_len` | 28 mm | est.: three overlapping 11 mm drill holes (S1) cleared an 11 mm x ~28 mm slot | +-5 mm |
| `cage_w` | 11 mm | S1 Methods (stated, by inference): 11 mm drill bit diameter sets the cage width | +-1 mm |
| `cage_h` | 14 mm | est.: equine C4-C5 disc space depth taken as about the cage's depth, not stated | +-30 % |
| `pore_dia` | 4 mm | est.: three vertical fusion windows in the cage | +-1.5 mm |

## What the evidence pins down

- 100 mm plate, six 6.5 mm screws in two triangular patterns, a cage on 11 mm drilled disc space (S1)

## Still guessed

- plate width and thickness
- cage size and porosity
- the cage screws and the locking cap
- the plate's contour
- **Plausible, not from evidence:** a 22 x 3 mm flat plate; the real plate is contoured and pressed to each neck (S1)
- **Plausible, not from evidence:** triangular hole pattern positions
- **Plausible, not from evidence:** a 28 x 11 x 14 mm cage with three round fusion windows; the real cage is porous and has two 35 mm screw holes (not drawn)
- **Plausible, not from evidence:** alloy Ti-6Al-4V (S1 says 'titanium', HIP-treated)

## Model and FT-1

- Bounding box 100.0 × 22.0 × 17.0 mm, volume 9.6 cm³ (42.5 g in Ti-6Al-4V by handbook density; 25.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.647x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.647 (up axis z, height 17.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.358 (up axis y, height 22.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.208 (up axis y, height 22.0 mm)
- Fine features: none flagged
- Full-size section that fits: the plate alone at full size (100 x 22 x 3 mm) on the T3 plate, and the 28 x 11 x 14 mm cage printed separately; the joined part is 17 mm tall, over T3's 11 mm

## Printing it on FT-1

Print the plate and the cage separately (joined they are 17 mm tall, over T3's 11 mm): the plate flat, the cage standing with its windows vertical. The
7 mm screw holes and 4 mm windows are well above FT-1's limits. The 3 mm plate is above the 0.4 mm wall line.
