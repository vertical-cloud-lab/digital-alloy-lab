# Printed titanium 6-hole 3.5 mm LCP-type plate, equine accessory carpal bone (Grosbois / 3D Medical): reconstruction

Fixes a displaced fracture of a horse's accessory carpal bone, a bone that takes tension from the flexor tendons at the back of the knee, together with a headless compression screw (S1).

Catalog row `grosbois-3d-medical-equine-accessory-carpal-ti-lcp-plate` in [`../catalog.md`](../catalog.md). Process metal 3D printing (process not named), material titanium (grade not stated; drawn as Ti-6Al-4V). **Fidelity D**: stated: six holes, 3.5 mm screws, LCP type, 4.7 mm headless screw as companion (S1). Length, width, thickness and curvature are from the class of 3.5 mm LCP plates, not from the printed part.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`grosbois-3d-medical-equine-accessory-carpal-ti-lcp-plate.step`](grosbois-3d-medical-equine-accessory-carpal-ti-lcp-plate.step), [`grosbois-3d-medical-equine-accessory-carpal-ti-lcp-plate.stl`](grosbois-3d-medical-equine-accessory-carpal-ti-lcp-plate.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [3D-printed 3.5 mm LCP titanium plate for accessory carpal bone fracture repair in horses (congress abstract)](https://doi.org/10.1055/s-0043-1775624) (Vet Comp Orthop Traumatol 36(05):A1-A27 abstract supplement (Campos A, Rossignol F), 2023-09) | copyrighted | abstract only; quotes: a novel 3D-printed 6-hole 3.5 mm LCP titanium plate / 4.7 mm conical headless compression screw |
| S2 | [Neck generation innovation: how metal 3D-printed implants are helping injured racehorses](https://web.archive.org/web/20231207165232/https://www.ge.com/additive/ja/node/1171) (GE Additive, 2021-11) | copyrighted | archived copy (2023-12-07; the ge.com page now returns 404), read in full: a company story on 3D Medical's equine neck implants, not this plate; photo caption: 3D-printed neck implants manufactured by 3D Medical in titanium alloy on GE Additive Mlab machines |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 states six holes for 3.5 mm screws. The rest follows a standard 3.5 mm locking compression plate: 11 mm wide,
   3.5 mm thick, with a combination hole at each position (two overlapping 3.6 mm holes 2.5 mm apart).
2. The plate is bent about its width axis with a 120 mm radius, and each hole is drilled normal to the surface.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `n_holes` | 6 count | S1 (stated): six screw holes | exact |
| `screw_d` | 3.5 mm | S1 (stated): 3.5 mm screws | exact |
| `pitch` | 11 mm | est.: hole pitch; a standard 3.5 mm LCP is 13 mm, shortened here for a small bone | +-2 mm |
| `w` | 11 mm | est.: plate width; standard 3.5 mm LCP is about 10-11 mm | +-1 mm |
| `t` | 3.5 mm | est.: plate thickness; standard 3.5 mm LCP is about 3.3-4 mm | +-0.5 mm |
| `Rb` | 120 mm | est.: longitudinal radius of curvature, bent to the caudal accessory carpal surface | +-50 % |
| `hole_d` | 3.6 mm | est.: 3.5 mm threaded locking hole drawn as a plain 3.6 mm hole with a cone seat | +-0.2 mm |
| `slot_ext` | 2.5 mm | est.: elongation of each combination hole's compression half | +-1 mm |
| `hs_d` | 4.7 mm | S1 (stated): headless compression screw diameter (companion part, not in this model) | exact |

## What the evidence pins down

- six holes for 3.5 mm screws; plate used with a 4.7 mm headless compression screw (S1)

## Still guessed

- length
- width
- thickness
- curvature
- hole geometry and threads
- **Plausible, not from evidence:** 11 mm pitch, 11 mm width and 3.5 mm thickness from the standard 3.5 LCP class
- **Plausible, not from evidence:** a single gentle longitudinal curvature (R 120 mm)
- **Plausible, not from evidence:** combination holes as two overlapping 3.6 mm holes

## Model and FT-1

- Bounding box 74.0 × 11.0 × 9.5 mm, volume 2.4 cm³ (None g in titanium (grade not stated; drawn as Ti-6Al-4V) by handbook density; 6.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.15 (up axis z, height 9.52 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.483 (up axis y, height 11.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.281 (up axis y, height 11.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole plate at full size

## Printing it on FT-1

About 74 x 11 mm and slightly curved, so it fits FT-1 on the T3 plate when printed flat (or lying on its edge). The
3.6 mm holes are above the 0.8 mm line.
