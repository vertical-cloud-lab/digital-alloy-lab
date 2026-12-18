# ORNL/Siemens wire-arc AM steam turbine blade (steel), as built and ready to machine: reconstruction

Rotating blade of a steam turbine, here a prototype that ORNL printed with Siemens by wire arc AM in steel (about two weeks including machining, over 25 lb) to show that large blade forms can be built near net shape (S1).

Catalog row `ornl-siemens-waam-steam-turbine-blade` in [`../catalog.md`](../catalog.md). Process WAAM (wire arc AM), then machining, material Steel (grade not stated). **Fidelity D**: ORNL states the mass (over 25 lb), the material class, the process and the times, with photos but no dimension; the blade is a plausible solid steam turbine blade of about that mass.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ornl-siemens-waam-steam-turbine-blade.step`](ornl-siemens-waam-steam-turbine-blade.step), [`ornl-siemens-waam-steam-turbine-blade.stl`](ornl-siemens-waam-steam-turbine-blade.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Metal steam turbine blade shows cutting-edge potential for critical, large 3D-printed parts](https://www.ornl.gov/news/metal-steam-turbine-blade-shows-cutting-edge-potential-critical-large-3d-printed-parts) (ORNL news release, n.d.) | copyrighted, cited only | large rotating steam turbine blade, steel alloy, wire arc AM with a robotic arm and Lincoln Electric wire-arc equipment, then machining; 12 h print, about two weeks to finish; mass exceeds 25 lb; photos, no dimensions (catalog row; page not re-read for this reconstruction) |
| S2 | [Edison literature search: industrial and power-generation gas turbines]() (this repository, edison/geothermal-hydro-plant-spares/answer.md, 2026-12-17) | search summary (ours) | summary |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives mass (over 25 lb = 11.3 kg), steel, WAAM and times, with photos but no dimension.
2. A lofted airfoil (root, mid and tip sections with twist and taper), a platform and a three-lobe fir-tree root are
   sized so that the solid blade is near 13 kg of steel (S1 says more than 11.3 kg); no feature is taken from the photos.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `length` | 380 mm | est.: sized so a solid steel blade weighs about 13 kg (S1: more than 25 lb = 11.3 kg) | +-25 % |
| `chord_root` | 140 mm | est. | +-25 % |
| `chord_tip` | 100 mm | est. | +-25 % |
| `t_root` | 0.27 - | est.: max thickness / chord | +-0.05 |
| `t_tip` | 0.15 - | est. | +-0.04 |
| `twist` | 32 deg | est.: root-to-tip stagger change | +-12 |
| `platform` | 14 mm | est. | +-5 |
| `root_h` | 60 mm | est.: fir-tree root height | +-20 % |
| `root_w` | 90 mm | est.: root width (circumferential) | +-20 % |
| `root_len` | 135 mm | est.: root axial length | +-20 % |

## What the evidence pins down

- large rotating steam turbine blade, steel, WAAM with a robotic arm and Lincoln Electric wire-arc equipment (S1)
- 12 h print, about two weeks to finish with machining (S1)
- mass over 25 lb (S1)

## Still guessed

- all dimensions
- root form
- the steel grade
- how much is machined away
- **Plausible, not from evidence:** 380 mm airfoil, 140 mm root chord tapering to 100 mm, 32 deg twist
- **Plausible, not from evidence:** fir-tree root of three lobes
- **Plausible, not from evidence:** solid section (WAAM builds near-net shapes machined afterwards)
- **Plausible, not from evidence:** steel grade (S1 says steel alloy)

## Model and FT-1

- Bounding box 137.5 × 135.0 × 454.0 mm, volume 1719.5 cm³ (13498.3 g in Steel (grade not stated) by handbook density; 4591.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0815x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0815 (up axis y, height 135.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0773 (up axis y, height 135.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0449 (up axis y, height 135.0 mm)
- Fine features: smallest wall 0.244 mm at 0.0815 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: an 11 mm slab of the airfoil near the tip (100 mm chord, about 95 x 20 mm), full size on the T3 plate

## Printing it on FT-1

At 380 mm tall the blade is far beyond FT-1. An 11 mm slab of the airfoil near the tip (100 mm chord) fits the T3 plate at full size.
