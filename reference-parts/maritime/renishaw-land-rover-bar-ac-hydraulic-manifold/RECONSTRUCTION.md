# Hydraulic manifold for the Land Rover BAR America's Cup catamaran (Renishaw, LPBF, 316L redesign): reconstruction

Distributes hydraulic fluid to the foil and wing actuators of the racing catamaran with smoother passages and a lower pressure loss than the drilled block it replaced (S1).

Catalog row `renishaw-land-rover-bar-ac-hydraulic-manifold` in [`../catalog.md`](../catalog.md). Process LPBF (Renishaw), material 316L. **Fidelity D**: S1 gives volumes and masses (9,600 / 4,650 / 2,040 cm3; 25.6 / 12.3 / 16.3 kg) but no drawing or photo was read; the lattice of galleries, bosses and web is a plausible form sized to the 316L volume.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `renishaw-land-rover-bar-ac-hydraulic-manifold.step` and `renishaw-land-rover-bar-ac-hydraulic-manifold.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Review of additive manufacturing in marine and offshore applications (Metals 16:596)](https://doi.org/10.3390/met16060596) (MDPI Metals, 2026-05) | CC BY 4.0 | Renishaw manifold redesign: volumes 9,600 / 4,650 / 2,040 cm3, masses 25.6 / 12.3 / 16.3 kg |
| S2 | [Springer book chapter on the Land Rover BAR manifold](https://doi.org/10.1007/978-3-031-05863-9_6) (Springer, 2022) | copyrighted, cited only | the manifold raced in the 2017 America's Cup campaign |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Plain CadQuery: four X galleries (34 mm OD, 24 mm bore), four Y galleries, a filleted web plate, eight port bosses on the top face and four corner holes. The only evidence is volume and mass (S1); the real manifold is an organic, topology-optimized form that was not seen. The model's volume is listed in part.yaml for comparison with the stated 2,040 cm3.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `V_orig` | 9600 cm3 | S1 text: 9,600 cm3 (original drilled block) | stated |
| `V_316L` | 2040 cm3 | S1 text: 2,040 cm3 (316L redesign) | stated |
| `L` | 400 mm | est.: the original block as 400 x 200 x 120 mm = 9,600 cm3, the stated volume; the box shape is assumed | +-30 % |
| `W` | 200 mm | est.: as above | +-30 % |
| `H` | 120 mm | est.: as above | +-30 % |
| `tube_od` | 34 mm | est.: main gallery OD for a 24 mm bore (SAE-16 class ports, typical foil hydraulics) | +-30 % |
| `tube_id` | 24 mm | est.: gallery bore | +-30 % |
| `boss_od` | 44 mm | est.: port boss OD | +-30 % |
| `port_d` | 16 mm | est.: port bore, 8 ports on the top face | +-30 % |
| `web_t` | 8 mm | est.: connecting web between the galleries | +-40 % |
| `mount_d` | 11 mm | est.: M10 mounting holes through the web corners | +-30 % |

## What the evidence pins down

- LPBF manifold for foil and wing hydraulics of the 2017 America's Cup boat; aluminum (4,650 cm3, 12.3 kg) and then 316L (2,040 cm3, 16.3 kg) iterations replaced a 9,600 cm3, 25.6 kg drilled block (S1, S2)

## Still guessed

- the whole geometry: port count and positions, gallery routing, the outer envelope
- **Plausible, not from evidence:** four main galleries along X, four cross galleries along Y, eight top-face port bosses, a thin connecting web, four mounting holes
- **Plausible, not from evidence:** the 400 x 200 x 120 mm envelope (the stated 9,600 cm3 read as one box)
- **Plausible, not from evidence:** all gallery and port diameters

## Model and FT-1

- Bounding box 400.0 × 163.9 × 97.0 mm, volume 1583.8 cm³ (12591.6 g in 316L by handbook density; 4228.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.113x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.113 (up axis z, height 96.99 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.088 (up axis y, height 163.95 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0511 (up axis y, height 163.95 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 11 mm slice through one gallery crossing (about 44 x 50 mm) fits T3 and tests 5 mm walls and 24 mm bores

## Printing it on FT-1

Print a full-size 11 mm slab through a boss and gallery crossing on T3 (shows the 5 mm walls and powder removal from the 24 mm bore) or the whole manifold at 0.1x on D40.

## Notes

Aluminum iteration is not drawn (S1 does not say the alloy). Density is 316L; the 316L iteration's stated mass is 16.3 kg for 2,040 cm3, i.e. 8.0 g/cm3.
