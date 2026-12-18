# 3D Medical equine cervical plate and cage (Clinique equine de Grosbois; 100 mm six-hole adult spine plate arched over a porous titanium cage): reconstruction

Fuses two cervical vertebrae in a horse (wobbler syndrome, fracture, discospondylitis): the cage keeps the disc space open and carries bone growth, and the plate screwed to both vertebrae holds them rigid while they fuse. In S1's cadaver tests it matched a 4.5 mm broad locking plate in yield, failure moment and stiffness, and no plate-and-cage construct failed by screw pullout or displaced fracture.

Catalog row `grosbois-3d-medical-racehorse-cervical-plate-and-cage` in [`../catalog.md`](../catalog.md). Process LPBF (GE Additive Mlab), HIP, material Ti-6Al-4V. **Fidelity C**: The side profile is scaled from S1's Fig. 1A, a lateral fluoroscopy of the plate and cage on C4-C5, set at 2.82 px/mm by the 100 mm plate length S1 states; the stated 6.5 mm screws read 15-20 px there (18.3 expected), which checks the scale. That gives the bar, the arch, the 11 mm end blocks, the screw positions along the plate and the cage's size and tilt. The widths (bar, ends, cage) and the pair's spacing across the plate are estimated: the only plan view is S4's unscaled product render. Each plate is bent to the neck in surgery (S1), so the arch is one specimen's.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`grosbois-3d-medical-racehorse-cervical-plate-and-cage.step`](grosbois-3d-medical-racehorse-cervical-plate-and-cage.step), [`grosbois-3d-medical-racehorse-cervical-plate-and-cage.stl`](grosbois-3d-medical-racehorse-cervical-plate-and-cage.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Ex vivo biomechanical testing of a three-dimensional printed titanium plate and spacer construct and 4.5 mm locking compression plate for ventral cervical fusion of C4-C5 in the horse (Vet Surg 54(7):1344-1352)](https://doi.org/10.1111/vsu.70014) (Zedler S, Jukic C, van Eps A, Stefanovski D, Genton M, Rossignol F, 2025) | CC BY-NC-ND 4.0 (PMC12528816); cited only, no figure reproduced | full text and figures read in PMC's open-data copy: 100 mm Adult Spine Plate and Adult Spine Cage (3D Medical); three 45 mm partially self-drilling 6.5 mm cancellous screws (4.0 mm core) at each end in a triangular pattern, held by a locking cap; cage secured by two 35 mm screws; disc space cleared by three parallel overlapping 11 mm drill holes; HIP-treated titanium; plate contoured with a bending press. Fig. 1A, a lateral fluoroscopy of the plate and cage on C4-C5, is scaled here: the plate spans 282 px, so 2.82 px/mm, and the 6.5 mm screw threads read 15-20 px (18.3 expected), which checks it |
| S2 | [Metal 3D-printed implants are helping injured racehorses (GE Additive / Colibrium release)](https://www.pressreleasefinder.com/Colibrium_Additive/GEADPR059/en/) (GE Additive, 2023) | copyrighted, cited only | implants made by 3D Medical on GE Additive Mlab printers, titanium, cage in the ventral disc space |
| S3 | [3D-printed titanium cervical integrated spacer for C6-C7 fusion in a horse with discospondylitis (Vet Surg)](https://doi.org/10.1111/vsu.14284) (Vercherin et al., 2025) | copyrighted, cited only | the family includes a plate-and-spacer set (C2-C6) and a zero-profile anchored spacer (C6-T1) |
| S4 | [DARKANN MAX for Cervical Arthrodesis from C2 to C6 in Horses (3D Horse product page)](https://www.3dhorse.fr/darkann-max-for-cervical-arthrodesis-from-c2-to-c6-in-horses/) (3D Horse (3D Medical's equine range), 2026) | copyrighted, cited only (render not reproduced) | public part of the page: 'a modified DARKANN interbody cage with a separate six-hole Butterfly locking plate', for C2-C3 to C5-C6, which matches S1's tested set (a cage plus a plate with three screws at each end); its unscaled product render shows the plate arched over the cage, thick ends that each hold three screws and a locking cap, a small hole at mid-span, and a spiked porous surface on the cage. The sizes and technique guide are behind a login and were not read |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's Fig. 1A (lateral fluoroscopy) was scaled from the stated 100 mm plate: 282 px, so 2.82 px/mm. The 6.5 mm
   screw threads read 15-20 px against 18.3 px expected.
2. The plate is drawn from that side view: a 3.4 mm bar whose top arches 4 mm over the 100 mm, and at each end a
   block 21 mm long along the top and 11 mm deep, tapering to a 8.8 mm foot under the outer screws. The outer screws
   sit 41.5 mm and the inner ones 28.1 mm from mid-span (means of the two ends).
3. The plan is estimated: a 16 mm bar and 26 mm ends with 6 mm corner radii, the outer screws as a pair 13 mm apart
   and the inner screw on the center line, all 7 mm holes square to the plate, and a 4 mm hole at mid-span (S4's render).
4. The cage is a 10 mm thick stadium in side view, 27.6 mm tip to tip and tilted 29 deg, 24 mm wide (three
   overlapping 11 mm drill holes, S1), with its tip against the bar's underside, as in Fig. 1A. It is a separate
   implant: the model joins the two where they touch.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `plate_len` | 100 mm | S1 Methods (stated): 100 mm adult spine plate; sets Fig. 1A's scale (282 px) | exact |
| `arch_rise` | 4 mm | S1 Fig. 1A (scaled): the bar's top at mid-span is 3.3 mm above the end blocks' tops at 45 mm; the plate is also bent to each neck (S1) | +-1.5 mm |
| `bar_t` | 3.4 mm | S1 Fig. 1A (scaled): 9-10 px at mid-span | +-0.4 mm |
| `end_h` | 11 mm | S1 Fig. 1A (scaled): end block 31 px from its top to its foot, at both ends | +-0.7 mm |
| `end_len` | 21 mm | S1 Fig. 1A (scaled): 55-56 px along the top, out to the inner screw | +-1 mm |
| `foot_len` | 8.8 mm | S1 Fig. 1A (scaled): the block narrows to 25 px at its foot | +-1 mm |
| `screw_out_x` | 41.5 mm | S1 Fig. 1A (scaled): outer screws at -41.8 and +41.1 mm from mid-span | +-1.5 mm |
| `screw_in_x` | 28.1 mm | S1 Fig. 1A (scaled): inner screws at -28.4 and +27.9 mm, where the bar meets the block | +-1.5 mm |
| `screw_dia` | 6.5 mm | S1 Methods (stated): 6.5 mm cancellous screws (4.0 mm core) | exact |
| `hole_dia` | 7 mm | est.: clearance for the 6.5 mm screw | +-0.5 mm |
| `screw_y` | 6.5 mm | est.: the outer pair's offset from the center line (S1's triangle; S4's render) | +-2 mm |
| `bar_w` | 16 mm | est.: from S4's render proportions (no scale) | +-30 % |
| `end_w` | 26 mm | est.: room for two 7 mm holes side by side with 3 mm walls (S4's render shows wider ends) | +-25 % |
| `mid_hole` | 4 mm | est.: the small hole at mid-span in S4's render | +-1.5 mm |
| `cage_t` | 10 mm | S1 Fig. 1A (scaled): 28 px across the cage, square to its axis; S1's 11 mm drill holes bound it | +-1 mm |
| `cage_len` | 27.6 mm | S1 Fig. 1A (scaled): 78 px tip to tip along its axis | +-1.5 mm |
| `cage_tilt` | 29 deg | S1 Fig. 1A (scaled): the cage's axis is 29 deg from the plate's normal | +-4 deg |
| `cage_w` | 24 mm | est.: the slot left by three overlapping 11 mm drill holes (S1) at about 6.5 mm spacing | +-4 mm |

## What the evidence pins down

- 100 mm plate, six 6.5 mm screws, three per end (S1)
- side profile scaled from S1 Fig. 1A: 3.4 mm bar arched about 4 mm, end blocks 11 mm deep tapering to a 9 mm foot, screws at 28 and 41.5 mm from mid-span
- cage about 10 mm thick and 27.6 mm long, tilted 29 deg, its tip against the bar near mid-span (S1 Fig. 1A); S1's three 11 mm drill holes bound its thickness

## Still guessed

- all widths (bar, ends, cage) and the pair's spacing
- the screw angles (all holes drawn square to the plate)
- the locking caps, the cage's two screw holes and its spiked porous surface (not drawn)
- the plate's bend, which is set in surgery
- **Plausible, not from evidence:** a 16 mm bar widening to 26 mm ends (S4's render shows wider ends; no plan size is published)
- **Plausible, not from evidence:** the outer pair 13 mm apart across the plate, the single inner screw on the center line (S1 says triangular; which corner holds the single screw is not stated)
- **Plausible, not from evidence:** a 24 mm wide cage
- **Plausible, not from evidence:** a 4 mm hole at mid-span (S4's render)
- **Plausible, not from evidence:** alloy Ti-6Al-4V (S1 says 'titanium')

## Model and FT-1

- Bounding box 100.0 × 26.0 × 28.4 mm, volume 17.0 cm³ (75.5 g in Ti-6Al-4V by handbook density; 45.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.423x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.423 (up axis y, height 26.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.358 (up axis y, height 26.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.208 (up axis y, height 26.0 mm)
- Fine features: none flagged
- Full-size section that fits: one end block with its three screw holes (21 x 26 x about 13 mm) on the D40 bed; the whole plate is 100 mm long and 14.5 mm tall with its feet, over T3's 11 mm height

## Printing it on FT-1

The plate is 100 mm long and about 14.5 mm tall from the feet to the arch, so it fits T3's length but not its 11 mm
height; an end block (21 x 26 x about 13 mm, three 7 mm holes) fits the D40 bed. The 3.4 mm bar and 3 mm walls are
well above FT-1's 0.4 mm wall line, and the 4 mm hole is the smallest. Print the cage (10 x 24 x 27.6 mm) separately.
