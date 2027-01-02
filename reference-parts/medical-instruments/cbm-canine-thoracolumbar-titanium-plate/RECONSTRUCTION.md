# Patient-specific 3D-printed titanium thoracolumbar plate for dogs (Guirguis et al. 2024; representative mean-size plate): reconstruction

Stabilizes a dog's spine across congenital vertebral malformations at the thoracolumbar junction: the plate is designed on the patient's CT, printed in titanium to register on the bone, and screwed to the spinous processes and into the pedicles through a stackable printed drill guide (S1). Eleven dogs improved or held their neurological status.

Catalog row `cbm-canine-thoracolumbar-titanium-plate` in [`../catalog.md`](../catalog.md). Process LPBF (process not named), material Ti-6Al-4V. **Fidelity D**: S1 states the screws (2.0 or 2.7 mm monocortical, 1.5 or 2.0 mm bits), the dorsal spinous-process holes, lateral pedicle-screw holes, hemostat posts and a 2-4 vertebra span, but gives no plate dimensions and the plates are different for each of the 11 dogs. The rail layout, span, thickness and hole positions are estimated on a mean ~10 kg dog, so grade D.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`cbm-canine-thoracolumbar-titanium-plate.step`](cbm-canine-thoracolumbar-titanium-plate.step), [`cbm-canine-thoracolumbar-titanium-plate.stl`](cbm-canine-thoracolumbar-titanium-plate.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Retrospective analysis of custom 3D-printed drill guides and titanium plate use in spinal stabilization of eleven dogs (Front Vet Sci 11:1491620)](https://doi.org/10.3389/fvets.2024.1491620) (Guirguis P, Asanovic I, Beggs DS, Long SN, 2024) | CC BY (open access, PMC11695407); cited only, no figure reproduced | Methods: plates designed in CAD from the patient's CT, printed in titanium; the dorsal part has holes for 2.0 or 2.7 mm monocortical screws (with washers, 1.5 or 2.0 mm bit) in the spinous processes; the lateral part carries pedicle screws with stackable drill guides; posts on the plate let curved hemostats hold the guide; spans 2-4 vertebrae between T5 and L1 |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 states the screws and the function of each part of the plate but not its size, and each plate is made for one
   dog; the plate is drawn for a mean ~10 kg dog over three vertebrae (50 mm).
2. Dorsal rail (2 mm, 6 mm wide) on the midline with 3 mm holes for the 2.0/2.7 mm spinous-process screws.
3. Two lateral rails 13 mm either side and 9 mm lower with pedicle-screw holes, joined to the dorsal rail by three pairs
   of sloping bridges; one hemostat post on each lateral rail.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `span` | 50 mm | est.: three thoracic vertebrae of a ~10 kg dog (S1 states 2-4 vertebrae, T5-L1) | +-40 % |
| `rail_w` | 6 mm | est.: width for a 2.7 mm screw with a washer | +-30 % |
| `plate_t` | 2 mm | est.: thickness (not stated; thin enough to contour to the bone) | +-50 % |
| `side_off` | 13 mm | est.: lateral rail offset from the midline, at the pedicles of a ~10 kg dog | +-30 % |
| `side_drop` | 9 mm | est.: lateral rails sit below the dorsal rail (pedicle below spinous process) | +-40 % |
| `screw_small` | 2 mm | S1 Methods (stated): 2.0 mm monocortical screws, 1.5 mm bit | exact |
| `screw_large` | 2.7 mm | S1 Methods (stated): 2.7 mm monocortical screws, 2.0 mm bit | exact |
| `hole_dia` | 3 mm | est.: 2.7 mm screw clearance (the larger of the two stated screws) | +-0.3 mm |
| `post_d` | 4 mm | est.: hemostat post (S1 states posts, no size) | +-1.5 mm |
| `post_h` | 6 mm | est.: hemostat post height | +-2 mm |

## What the evidence pins down

- a dorsal rail with 2.0/2.7 mm screw holes, lateral pedicle-screw holes, hemostat posts (S1)

## Still guessed

- all dimensions
- the contour
- the alloy
- which holes take which screw
- **Plausible, not from evidence:** three-vertebra span of 50 mm, 6 mm rails, 2 mm thickness
- **Plausible, not from evidence:** flat rails joined by straight sloping bridges; the real plate follows the CT surface of each spine
- **Plausible, not from evidence:** hole and post positions (one hole per vertebra per rail, two posts)
- **Plausible, not from evidence:** Ti-6Al-4V (S1 says titanium only)

## Model and FT-1

- Bounding box 50.0 × 32.0 × 12.0 mm, volume 2.7 cm³ (12.0 g in Ti-6Al-4V by handbook density; 7.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.916x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.916 (up axis z, height 12.01 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.619 (up axis z, height 12.01 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.406 (up axis y, height 32.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole plate at 0.9x on the T3 plate (it is 12 mm tall, T3 allows 11), or at full size with the two posts and the bridges' ends trimmed to 11 mm

## Printing it on FT-1

At 50 x 32 x 12 mm it is 1 mm too tall for T3 (11 mm), so print it at 0.9x or trim the bridge ends. Print it with the dorsal rail down on supports under the
lateral rails, or on its side. 2 mm rails and 3 mm holes are above FT-1's limits, so this tests nothing fine; the real
plate's contoured underside is what is hard.
