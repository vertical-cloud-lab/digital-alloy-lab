# Koreasat 5A / 7 TT&C antenna support (Thales Alenia Space / Poly-Shape, LPBF AlSi7Mg, 2015): reconstruction

Support structure for the telemetry and command (TT&C) antennas on Thales Alenia Space's Koreasat 5A and Koreasat 7 geostationary telecom satellites (launched 2017). It stands on the spacecraft panel on four feet and carries two antenna interface frames at different heights and angles. Topology-optimized ('bio-design') and printed in AlSi7Mg by Poly-Shape on Europe's largest LPBF machine at the time, it was 22 % lighter, about 30 % cheaper and 1-2 months quicker than the conventional design and passed vibration acceptance (S1).

Catalog row `thales-koreasat-5a-7-tt-c-antenna-support` in [`../catalog.md`](../catalog.md). Process LPBF (Concept Laser X line 1000R at Poly-Shape), material F357. **Fidelity C**: overall envelope (447 x 204.5 x 391 mm) and mass (1.13 kg) are stated (S3, S4); the topology (four feet, lattice tower, two square interface frames at different heights and tilts) is read off the one public photo (S3) and scaled to that envelope; members and frame positions are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`thales-koreasat-5a-7-tt-c-antenna-support.step`](thales-koreasat-5a-7-tt-c-antenna-support.step), [`thales-koreasat-5a-7-tt-c-antenna-support.stl`](thales-koreasat-5a-7-tt-c-antenna-support.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Koreasat 5A and 7 telecom satellites to include the largest 3D printed parts ever made in Europe (press release)](https://www.thalesgroup.com/en/news-centre/press-releases/koreasat-5a-and-7-telecom-satellites-include-largest-3d-printed-parts) (Thales Alenia Space / Thales Group, 2015-10-12) | copyrighted, cited only (read through the lab network 2026-12-13) | 'some 45cm by 40cm by 21cm', aluminum, two identical parts from one batch on the X line 1000R at Poly-Shape, bio-design, vibration acceptance passed, 22 % lighter, 30 % cheaper, 1-2 months shorter; a similar support in orbit on TurkmenAlem since April 2015 |
| S3 | [Thales Alenia Space and Poly-Shape produce Europe's largest qualified 3D printed part (Concept Laser release)](https://www.tctmagazine.com/thales-alenia-space-poly-shape-largest-3d-print/) (TCT Magazine, 2016) | copyrighted, cited only (photo kept in the private cache) | 447 x 204.5 x 391 mm, 1.13 kg, AlSi7Mg; photo of the two supports standing on a granite table (topology: four feet, lattice tower, two square interface frames) |
| S4 | [Europe's largest qualified 3D metal printed part for satellites](https://optics.org/news/europes-largest-qualified-3d-metal-printed-part-for-satellites) (optics.org, 2016) | copyrighted, cited only | 450 x 205 x 390 mm, 1.13 kg, AlSi7Mg, low porosity in validation |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Envelope and mass are stated: 447 x 204.5 x 391 mm and 1.13 kg (S3; S4 rounds to 450 x 205 x 390 mm; S1 gives
   about 45 x 40 x 21 cm). The 391 mm is read as the height (Concept Laser lists x-y-z).
2. The photo in S3 shows two identical supports standing on their feet: a lattice tower with four feet and two square,
   machined frames with corner holes, one at the top and one lower and further out, both tilted outward.
3. Frame size (about 0.19 x the height across the flats, 76 mm) and heights (top, about 0.6 x up) are read off that
   photo at the 391 mm height; tilts are estimates.
4. Members follow the photo's load paths (two back legs with knees to a crown under the top frame, front legs to the
   lower frame, X bracing on the sides) and their radii were set so the volume x 2.67 g/cm3 lands near 1.13 kg.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `env_x` | 204.5 mm | S3 (stated 447 x 204.5 x 391 mm; S4 rounds to 205) — narrow horizontal width | +-1 mm |
| `env_y` | 447 mm | S3 (stated); S1 gives about 45 cm — long horizontal length (est. axis) | +-1 mm |
| `env_z` | 391 mm | S3 (stated; read as the build height, x-y-z order) — the photo shows the part standing on its feet; which stated length is the height is our reading | +-1 mm |
| `mass` | 1130 g | S3, S4 (stated 1.13 kg) — model volume x 2.67 g/cm3 is checked against this | +-1 % |
| `frame_side` | 76 mm | S3 photo: frames about 0.19 x the 391 mm height across their flats | +-15 mm |
| `frame_bar` | 10 mm | est.: S3 photo, machined frame rim | +-3 mm |
| `frame_depth` | 14 mm | est.: S3 photo, box-like frame walls | +-5 mm |
| `frame_hole` | 4.5 mm | est.: M4 clearance, four per frame (S3 photo shows four corner holes) | +-1 mm |
| `upper_frame_z` | 360 mm | S3 photo: top frame at the top of the tower | +-15 mm |
| `mid_frame_z` | 235 mm | S3 photo: second frame about 0.6 x the height up | +-25 mm |
| `upper_tilt` | 30 deg | S3 photo: top frame face tilted outward | +-15 deg |
| `mid_tilt` | 50 deg | S3 photo: second frame face tilted further outward | +-15 deg |
| `foot_pad` | 26 mm | est.: square foot pads | +-6 mm |
| `foot_t` | 8 mm | est.: foot pad thickness | +-3 mm |
| `foot_hole` | 5.5 mm | est.: one M5 clearance per foot | +-1 mm |
| `leg_r` | 5.8 mm | est.: main leg radius, sized with the others to the stated 1.13 kg | +-2 mm |
| `brace_r` | 3.8 mm | est.: lattice member radius (S3 photo: about 2/3 of the legs) | +-1.5 mm |

## What the evidence pins down

- envelope 447 x 204.5 x 391 mm and mass 1.13 kg (S3, S4); AlSi7Mg (S3)
- two square, machined antenna interface frames on one part, one at the top and one lower and further out, on a four-legged lattice (S3 photo)

## Still guessed

- frame size (76 mm), depth and tilts
- foot positions and fasteners
- member count and sizes
- **Plausible, not from evidence:** every member's path and section: the real part is a freeform 'bio-design' lattice; this model keeps its load paths and is sized to the stated mass
- **Plausible, not from evidence:** which stated length is the height (391 mm, read as the build height) and which way the frames face
- **Plausible, not from evidence:** frame bolt pattern (four M4 per frame) and one M5 per foot

## Model and FT-1

- Bounding box 204.5 × 447.2 × 391.1 mm, volume 434.2 cm³ (1163.8 g in F357 by handbook density; 1159.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0645x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0538 (up axis x, height 204.5 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0645 (up axis x, height 204.5 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0384 (up axis z, height 391.12 mm)
- Fine features: smallest channel/hole 0.29 mm at 0.0645 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: one square interface frame with its strut roots (about 80 x 80 x 11 mm slice; the 76 mm frame fits the T3 plate's 108 x 47 mm area only at 0.6x, or full size as a quarter-frame corner with its bolt boss)

## Printing it on FT-1

The part is 0.45 m long, so FT-1 can only take a slice. A full-size corner of an interface frame (bolt boss, rim and
two strut roots, about 45 x 40 x 11 mm) fits the T3 plate; the whole frame fits at about 0.6x. AlSi7Mg is close to
FT-1's AlSi10Mg. The lattice's 45-60 deg members build without supports when the part stands as photographed.
