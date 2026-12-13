# A350 lower cargo door actuator valve manifold (actuator body with printed valve block, envelope): reconstruction

Hydraulic actuator and valve of the A350 lower cargo door; Liebherr-Aerospace Lindenberg printed it as the first complex AM part for the A350 fleet.

Catalog row `liebherr-a350-lower-cargo-door-actuator-valve` in [`../catalog.md`](../catalog.md). Process other, material Ti-6Al-4V. **Fidelity D**: no geometry is published (S1 is a press release); material is not stated (titanium assumed from the A350 programs). Everything here is a plausible envelope of a hydraulic actuator body with a valve manifold.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`liebherr-a350-lower-cargo-door-actuator-valve.step`](liebherr-a350-lower-cargo-door-actuator-valve.step), [`liebherr-a350-lower-cargo-door-actuator-valve.stl`](liebherr-a350-lower-cargo-door-actuator-valve.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Liebherr to supply first complex 3D printed component for Airbus A350 fleet](https://liebherr.com/en/are/latest-news/news-press-releases/detail/liebherr-to-supply-first-complex-3d-printed-component-for-airbus%E2%80%99-a350-fleet.html?page=68) (Liebherr, 2022-07-20) | copyrighted, cited only | context and stated facts only; no image committed |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A 220 mm hydraulic actuator body (44 mm OD, 32 mm bore) with a clevis lug and a clamped-on 80 x 50 x 40 mm valve block with four ports, 4.5 mm passages and a cross bore is drawn as a placeholder envelope.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `cyl_len` | 220 mm | est.: plausible, no published value | +-30 % |
| `cyl_od` | 44 mm | est.: plausible, no published value | +-30 % |
| `cyl_bore` | 32 mm | est.: plausible, no published value | +-30 % |
| `blk_l` | 80 mm | est.: plausible, no published value | +-30 % |
| `blk_w` | 50 mm | est.: plausible, no published value | +-30 % |
| `blk_h` | 40 mm | est.: plausible, no published value | +-30 % |
| `lug_od` | 30 mm | est.: plausible, no published value | +-30 % |
| `lug_bore` | 16 mm | est.: plausible, no published value | +-30 % |
| `lug_t` | 14 mm | est.: plausible, no published value | +-30 % |
| `port_dia` | 8 mm | est.: plausible, no published value | +-30 % |
| `pass_dia` | 4.5 mm | est.: plausible, no published value | +-40 % |

## What the evidence pins down

- Liebherr said (2022) it would supply a complex 3D-printed actuator and valve for the lower cargo door of the A350, produced by metal additive layer manufacturing

## Still guessed

- material, size, pressure, ports, internals
- **Plausible, not from evidence:** all sizes and every port, bore and passage
- **Plausible, not from evidence:** the cylinder-plus-valve-block layout (typical of hydraulic cargo-door actuators)

## Model and FT-1

- Bounding box 280.0 × 50.0 × 80.1 mm, volume 317.0 cm³ (1404.2 g in Ti-6Al-4V by handbook density; 846.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.22x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.22 (up axis y, height 50.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.128 (up axis y, height 50.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0742 (up axis y, height 50.0 mm)
- Fine features: none flagged
- Full-size section that fits: the valve block's top 11 mm slab (80 x 50 mm) at full size on T3 (ports and passage tops)

## Printing it on FT-1

At 280 x 50 x 80 mm the assembly fits only at 0.22 scale on T3 (the 4.5 mm passages become 1 mm, near the limit). Print the valve-block top slab (80 x 50 x 11 mm, with the 8 mm port counterbores and the tops of the 4.5 mm passages) at full size on T3 instead. Titanium is not an FT-1 alloy yet.
