# endoCupcut 17-4PH acetabular cup extraction blade insert (Endocon / Weber-KP), 54 mm long blade: reconstruction

Interchangeable cutting blade of a revision-hip instrument. A ball head on the tool sits in the cup's liner to center it; the blade rides on the cup's outer surface, and turning the tool cuts the bone-implant interface all round so the surgeon can lift a well-fixed cementless cup out (S1, S4).

Catalog row `endocon-weber-kp-endocupcut-17-4ph-acetabular-cup-extraction-blade` in [`../catalog.md`](../catalog.md). Process LPBF (DMLM), material 17-4PH. **Fidelity D**: S1 states the blades are 17-4PH, printed on a Concept Laser Mlab, and sized 44 to 72 mm to match the cup diameter. The maker's catalog (S4) shows the form of every insert, a block with a pin hole carrying a hook-shaped blade curved in two directions, and fixes the blade's curvature by the size label, but it gives no other dimension and its images are too small to scale. Thickness, width, wrap and block are estimates: D.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`endocon-weber-kp-endocupcut-17-4ph-acetabular-cup-extraction-blade.step`](endocon-weber-kp-endocupcut-17-4ph-acetabular-cup-extraction-blade.step), [`endocon-weber-kp-endocupcut-17-4ph-acetabular-cup-extraction-blade.stl`](endocon-weber-kp-endocupcut-17-4ph-acetabular-cup-extraction-blade.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [endoCupcut 3D printed blades (3DPrint.com article; title from URL)](https://3dprint.com/225348/endocupcut-3d-printed-blades/) (3DPrint.com, 2018-09-19) | copyrighted | material, machine, service bureau, blade size range, blades per build, hardness, load, cost, lead-time and rejection-rate figures; size range 44-72 mm used for the blade diameter |
| S2 | [additive cutting edge joint replacement surgery (GE Additive blog; title as shown in search results)](https://www.ge.com/additive/blog/additive-cutting-edge-joint-replacement-surgery) (GE Additive blog, ) | copyrighted | search snippet only (page returned 404 when fetched) |
| S3 | [Additively manufactured cutting blades enable improved medical implant extraction](https://www.metal-am.com/additively-manufactured-cutting-blades-enable-improved-medical-implant-extraction/) (Metal AM magazine, 2018-09-18) | copyrighted | read on 2026-12-18 in the Wayback copy of 2025-07-18: 17-4 PH blades on a Concept Laser Mlab Cusing 100R, up to fifteen blades of 44-72 mm |
| S4 | [endoCupcut - Acetabular cup cutter (product page) and endocon Product Catalog EN, pp. 18-20](https://www.endocon.de/endocupcut.html) (endocon GmbH, read 2026-12-18) | copyrighted, cited only | blade inserts by cup diameter 42 to 72 mm, short and long (art. nos.), ball heads 22 to 36 mm steel and 38 to 60 mm; images of every insert (a block with a pin hole and a hook-shaped, doubly curved blade) and a photo of the tool with a blade over a 38 mm ball head; the text says the double curvature lets the blade cut along the cup profile |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S4 sells the inserts by cup diameter (42 to 72 mm, short and long) and shows each one: a block with a pin hole and
   a blade that rises from the block and curves over the cup. One size, the long 54 mm insert, is built.
2. The blade is a 1.5 x 8 mm strip of a spherical shell on the cup's 27 mm outer radius (double curvature, as S4
   describes), from 75 deg to 165 deg off the tool axis, made by intersecting a shell, a slab and a fan (est.).
3. A riser thickening from 1.5 mm to about 4.5 mm joins it to an 18 x 8 x 8 mm block with a 3 mm cross-pin hole (est.).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `cup_od` | 54 mm | S4 (maker's catalog): blade inserts are sold by cup diameter, 42 to 72 mm in 2 mm steps, each short (pre-cutting) and long; S1 states 44 to 72 mm. The long 54 mm insert (art. 780942) is built | exact (size label) |
| `blade_t` | 1.5 mm | est.: thin curved blade, thick enough to take the 1.8 kN load S1 reports (S1 gives no thickness) | +-0.7 mm |
| `blade_w` | 8 mm | est. from S4's photo of the tool with a 38 mm ball head: the blade is about a fifth of the ball's width | +-3 mm |
| `arc_start` | 75 deg | est.: the blade leaves the riser just on the tool side of the cup's rim plane | +-10 deg |
| `arc_end` | 165 deg | est. from S4's catalog images: the long blade wraps most of the way from the rim to the pole (the short pre-cutting blades stop sooner) | +-15 deg |
| `block` | 18 x 8 x 8 mm | est.: the insert's block that slides into the tool head, with a cross-pin hole (S4 images show the block and the hole on every insert) | +-4 mm |
| `pin_hole` | 3 mm | est.: cross-pin hole in the block | +-1 mm |

## What the evidence pins down

- blade sizes 42 to 72 mm following the cup diameter, short and long (S4; S1 states 44 to 72)
- the form: block, riser and a doubly curved blade riding on the cup's outer surface (S4 images)
- 17-4PH by LPBF (S1, S2)

## Still guessed

- the blade's thickness, width and wrap angle
- the block and the pin
- the cutting-edge form and any serration
- **Plausible, not from evidence:** a 1.5 mm thick, 8 mm wide blade on the 27 mm radius of a 54 mm cup, wrapping from the rim to near the pole
- **Plausible, not from evidence:** an 18 x 8 x 8 mm block with a 3 mm cross-pin hole and a riser that thickens toward it

## Model and FT-1

- Bounding box 57.5 × 8.0 × 23.5 mm, volume 1.9 cm³ (15.1 g in 17-4PH by handbook density; 5.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.38 (up axis y, height 8.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.62 (up axis y, height 8.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.36 (up axis y, height 8.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole insert, about 57.5 x 8 x 23.5 mm, lying on its side on the T3 plate

## Printing it on FT-1

The long 54 mm insert is about 57.5 x 8 x 23.5 mm, so it prints lying on its side on the T3 plate (8 mm tall); the
blade is then a flat-lying curved strip with no overhang. The 1.5 mm blade is well above FT-1's wall limit and the
3 mm pin hole is easy. 17-4PH is the original's alloy and one of FT-1's steels, so the test is how far the curved
strip springs after removal from the plate.
