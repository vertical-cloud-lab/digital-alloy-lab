# QinetiQ AW109 air-data boom hinge (recycled titanium): reconstruction

Hinge part on the air-data boom of a Leonardo AW109 helicopter, printed from titanium recovered from scrapped aircraft; announced by QinetiQ in 2026 (S1).

Catalog row `qinetiq-a109-air-data-boom-hinge` in [`../catalog.md`](../catalog.md). Process LPBF, material Titanium recovered from decommissioned aircraft (98 % recycled); Ti-6Al-4V assumed. **Fidelity D**: S1 has photos but no dimensions or drawing, and sources disagree on hinge versus bracket; the shape is a plausible three-knuckle hinge base.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`qinetiq-a109-air-data-boom-hinge.step`](qinetiq-a109-air-data-boom-hinge.step), [`qinetiq-a109-air-data-boom-hinge.stl`](qinetiq-a109-air-data-boom-hinge.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [UK pioneers 3D printing of aircraft parts using recycled titanium](https://www.qinetiq.com/en/news/uk-pioneers-3d-printing-of-aircraft-parts-using-recycled-titanium) (QinetiQ, 2026-02) | copyrighted, cited only | photos only, no dimensions; titanium recovered from decommissioned aircraft, 98 % recycled |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Nothing geometric is published (S1 photos are copyrighted and not reproduced). A hand-size (60 x 30 mm) base with two outer knuckles and a 5 mm pin bore stands in.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `base_l` | 60 mm | est.: small hinge bracket | +-20 mm |
| `base_w` | 30 mm | est. | +-10 mm |
| `base_t` | 4 mm | est. | +-1.5 mm |
| `knuckle_od` | 16 mm | est. | +-4 mm |
| `pin_dia` | 5 mm | est. | +-1.5 mm |
| `knuckle_w` | 9 mm | est.: each of 3 knuckles | +-3 mm |
| `bolt` | 4.5 mm | est. | +-1 mm |

## What the evidence pins down

- titanium, hinge part of an air-data boom on an AW109 helicopter

## Still guessed

- everything geometric; hinge versus bracket
- **Plausible, not from evidence:** base plate with four bolt holes and two outer knuckles with a pin bore (the middle leaf is not drawn)
- **Plausible, not from evidence:** all dimensions

## Model and FT-1

- Bounding box 60.0 × 30.0 × 18.0 mm, volume 10.1 cm³ (None g in Titanium recovered from decommissioned aircraft (98 % recycled); Ti-6Al-4V assumed by handbook density; 26.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.611x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.611 (up axis z, height 18.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.55 (up axis z, height 18.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.341 (up axis y, height 30.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole hinge base at full size (60 x 30 mm base) on the T3 plate, knuckles trimmed to 11 mm tall

## Printing it on FT-1

Roughly 60 x 30 x 18 mm: flat on the T3 plate the knuckles stand 14 mm above the base, above the 11 mm build height, so the best FT-1 whole-part scale is 0.61; or print the base plate with the first knuckle at full size on its side. Titanium is not an FT-1 alloy; use 316L for geometry.
