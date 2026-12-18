# endoCupcut 17-4PH acetabular cup extraction blade (Endocon / Weber-KP), 54 mm size: reconstruction

Interchangeable cutting blade of a revision-hip instrument: it follows the outer rim of a well-fixed cementless acetabular cup so the surgeon can cut the bone-implant interface and lift the cup out (S1).

Catalog row `endocon-weber-kp-endocupcut-17-4ph-acetabular-cup-extraction-blade` in [`../catalog.md`](../catalog.md). Process LPBF (DMLM), material 17-4PH. **Fidelity D**: S1 states the blades are 17-4PH, printed on a Concept Laser Mlab, and sized 44 to 72 mm to match the cup diameter; it gives no drawing or thickness. Everything else is estimated: the 54 mm size is one representative pick, the 1.5 mm thickness, the 50 deg arc, the band position and the shank and pivot eye are plausible guesses. Envelope and class only: D.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`endocon-weber-kp-endocupcut-17-4ph-acetabular-cup-extraction-blade.step`](endocon-weber-kp-endocupcut-17-4ph-acetabular-cup-extraction-blade.step), [`endocon-weber-kp-endocupcut-17-4ph-acetabular-cup-extraction-blade.stl`](endocon-weber-kp-endocupcut-17-4ph-acetabular-cup-extraction-blade.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [endoCupcut 3D printed blades (3DPrint.com article; title from URL)](https://3dprint.com/225348/endocupcut-3d-printed-blades/) (3DPrint.com, 2018-09-19) | copyrighted | material, machine, service bureau, blade size range, blades per build, hardness, load, cost, lead-time and rejection-rate figures; size range 44-72 mm used for the blade diameter |
| S2 | [additive cutting edge joint replacement surgery (GE Additive blog; title as shown in search results)](https://www.ge.com/additive/blog/additive-cutting-edge-joint-replacement-surgery) (GE Additive blog, ) | copyrighted | search snippet only (page returned 404 when fetched) |
| S3 | [Additively manufactured cutting blades enable improved medical implant extraction](https://www.metal-am.com/additively-manufactured-cutting-blades-enable-improved-medical-implant-extraction/) (Metal AM magazine, 2018) | copyrighted | search snippet only (page returned 403); same case |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the size range (blades for cups of 44 to 72 mm), the material and the printer; no geometry. One size,
   54 mm, is built.
2. The blade is a 1.5 mm thick spherical shell segment (outer radius 26.5 mm for a 27 mm cup radius less 0.5 mm
   clearance), a band from 62 to 88 deg off the cup pole, spanning 50 deg of azimuth, made by revolving a 2D
   profile. The cutting edge is relieved on the inner side.
3. A flat 7 x 3 mm shank runs from the blade's pole-side edge to a 12 mm pivot eye with a 6 mm bore (est.).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `cup_od` | 54 mm | S1 (stated): blades come in sizes 44 to 72 mm to match the cup diameter; 54 mm is one representative size picked here (no drawing) | exact (size label) |
| `blade_t` | 1.5 mm | est.: thin curved blade, thick enough to take the 1.8 kN load S1 reports (S1 gives no thickness) | +-0.7 mm |
| `band_lo` | 62 deg | est.: blade band starts 62 deg from the cup pole (the cup's rim is at 90 deg) | +-8 deg |
| `band_hi` | 88 deg | est.: cutting edge ends 2 deg short of the rim plane | +-4 deg |
| `blade_arc` | 50 deg | est.: one blade spans 50 deg of the rim (several blades or a rotation cover the rest) | +-20 deg |
| `arm_w` | 7 mm | est.: shank (arm) width | +-2 mm |
| `arm_t` | 3 mm | est.: shank thickness | +-1 mm |
| `hub_od` | 12 mm | est.: pivot eye of the shank on the instrument's central head (S1 gives the heads as fitting a 38 to 60 mm width, meaning unclear) | +-3 mm |
| `hub_id` | 6 mm | est.: pivot pin bore | +-1.5 mm |

## What the evidence pins down

- blade size range 44 to 72 mm following the cup diameter (S1)
- 17-4PH by LPBF (S1, S2)

## Still guessed

- the blade's thickness, arc, band height and cutting-edge form
- how the blade mounts on the head
- tooth or serration detail on the edge
- **Plausible, not from evidence:** a thin spherical-shell segment following the inside of a 54 mm cup, with a bevel on the cutting edge
- **Plausible, not from evidence:** a flat shank to a pivot eye on the instrument's central head (the true mount is not shown in S1)
- **Plausible, not from evidence:** a single 50 deg blade segment

## Model and FT-1

- Bounding box 25.5 × 22.4 × 14.2 mm, volume 0.9 cm³ (6.7 g in 17-4PH by handbook density; 2.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.777 (up axis z, height 14.17 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.06 (up axis z, height 14.17 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.73 (up axis z, height 14.17 mm)
- Fine features: none flagged
- Full-size section that fits: the whole blade, about 21 x 24 x 17 mm (actual size from the model), full size on the D40 plate

## Printing it on FT-1

The model is a 54 mm size blade segment; larger sizes scale the radius. It prints on the T3 or D40 plate with the
shell standing on its edge, which needs supports under the curve. The 1.5 mm shell is well above FT-1's wall limit;
the 6 mm eye bore is easy. 17-4PH is FT-1's likely stand-in material.
