# EPOS non-planar ReBCO test coil: SLM AlSi10Mg winding frame (strain-optimized, 10-cm scale): reconstruction

Printed support and winding frame of a non-planar high-temperature-superconductor stellarator coil.

Catalog row `epos-alsi10mg-nonplanar-coil-winding-frame` in [`../catalog.md`](../catalog.md). Process LPBF, material AlSi10Mg. **Fidelity C**: the loop's outline, the cold-head plate and its holes and the blocks are traced from S2's photo of a printed frame of the same design above a 10 cm scale bar; the trench (3.2 x 5 mm) and leads are stated (S1); the out-of-plane lift, the band's twist and its walls are estimated.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `epos-alsi10mg-nonplanar-coil-winding-frame.step` and `epos-alsi10mg-nonplanar-coil-winding-frame.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [A non-planar ReBCO test coil with 3D-printed aluminum support structure for the EPOS stellarator (arXiv:2505.08488)](https://arxiv.org/abs/2505.08488) (Max Planck Institute for Plasma Physics and partners, 2025) | arXiv non-exclusive license, cited only | trench 3.2 mm wide, 5 mm high; 21 turns of 3 mm tape; 12 mm current leads on radial blocks; flat plate to the cold head; AlSi10Mg SLM by 3D Activation; scan deviation up to ~0.3 mm; 10-cm-scale coil; fig. 1 photo of the printed frame (same teardrop loop, tab, blocks and plate as S2's steel frame) |
| S2 | [Manufacturing tolerances of non-planar coils for an optimized tabletop stellarator (arXiv:2507.22516)](https://arxiv.org/abs/2507.22516) (Max Planck Institute for Plasma Physics and partners, 2025-07-30) | CC BY 4.0, cited only | fig. 2 (left): the printed steel frame of the same design, wound, above a 10 cm scale bar (outline, plate, holes and blocks traced here); fig. 3: scans of the steel and titanium frames; EPOS coils 20-50 cm across |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

The band's centerline was traced on S2's fig. 2 photo of the printed steel frame of the same design at 5 degree steps (6.5 px/mm from the 10 cm bar) and fitted with an 8-harmonic r(theta), about 101 x 117 mm. A U-section (3.2 x 5 mm trench between 2 mm walls, 1.5 mm floor) is lofted through 144 sections, trench opening outward; on the upper flank the band twists up to 80 degrees and the loop lifts 10 mm (both est.). The 41 x 28 mm plate (four holes), the tab and three lead blocks are placed from the same photo.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `scale` | 6.5 px/mm | S2 fig. 2: the 10 cm bar spans 650 px between its end ticks | +-0.1 |
| `outline` | 101 mm | S2 fig. 2: band centerline traced at 5 degree steps and fitted with 8 harmonics (about 101 x 117 mm; 54 points, rms 0.9 mm) | +-5 |
| `trench_w` | 3.2 mm | S1: trench 3.2 mm wide | +-0 |
| `trench_d` | 5 mm | S1: trench 5 mm high | +-0 |
| `wall` | 2 mm | est.: trench side walls (the band shows about 6-7 mm across in S2's photo) | +-0.5 |
| `floor` | 1.5 mm | est.: band below the trench floor (band about 6 mm thick in S2's photo, end-on) | +-0.5 |
| `lift` | 10 mm | est.: out-of-plane lift of the loop where the band twists (S1's test-stand photo shows a clearly non-planar loop; no side view to scale) | +-6 |
| `twist` | 80 deg | est.: peak twist of the band, degrees, on the upper flank where S1's fig. 1 and S2's fig. 2 show the trench turned to face the camera | +-20 |
| `plate_w` | 41 mm | S2 fig. 2: cold-head plate 268 px wide | +-3 |
| `plate_h` | 28 mm | S2 fig. 2: plate about 180 px tall above the band (its lower edge sits on the band) | +-3 |
| `plate_t` | 5 mm | est.: plate thickness | +-2 |
| `hole_pitch_x` | 23.4 mm | S2 fig. 2: four holes 152 px apart across | +-1.5 |
| `hole_pitch_y` | 11.2 mm | S2 fig. 2: and 73 px apart down | +-1.5 |
| `hole_d` | 4.6 mm | S2 fig. 2: holes about 30 px across | +-0.8 |
| `lead_w` | 12 mm | S1: 12 mm wide current leads (blocks sized to carry them) | +-0 |

## What the evidence pins down

- a teardrop loop about 101 x 117 mm on its band centerline, about 107 x 124 mm over the band (128 mm with the lower lead block), traced from S2's photo against its 10 cm bar
- AlSi10Mg SLM frame with a 3.2 mm wide, 5 mm deep trench for 3 mm ReBCO tape (S1)
- a 41 x 28 mm cold-head plate with four holes on a 23.4 x 11.2 mm pitch, a tab with a hole and three lead blocks (S2 fig. 2)
- largest scan deviation about 0.3 mm in the most non-planar region (S1)
- cooled to ~60 K on a cryocooler (S1)

## Still guessed

- the 3D path out of the photo's plane (no side view to scale)
- the band's twist and wall sizes
- the blocks' depth
- **Plausible, not from evidence:** the out-of-plane lift (10 mm) and the band's twist (up to 80 degrees) on the upper flank
- **Plausible, not from evidence:** the band's walls and floor outside the stated trench
- **Plausible, not from evidence:** block depths and the plate's thickness

## Model and FT-1

- Bounding box 107.3 × 128.0 × 18.6 mm, volume 20.7 cm³ (55.2 g in AlSi10Mg by handbook density; 55.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.444x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.444 (up axis z, height 18.6 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.268 (up axis z, height 18.6 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.156 (up axis z, height 18.6 mm)
- Fine features: none flagged
- Full-size section that fits: the twisting arc of the upper flank at full size

## Printing it on FT-1

About 107 x 128 x 19 mm, so it fits FT-1 only at about 0.4x; print the twisting arc of the upper flank at full size (about 39 x 40 mm, 11 mm tall) to check the trench through the twist, the region S1's scan found the largest deviation in.
