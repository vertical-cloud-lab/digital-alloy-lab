# NASA Glenn GRX-810 ODS combustor dome (L-PBF), multi-nozzle injector layout: reconstruction

Combustor dome for a lean-front-end, multi-nozzle jet-engine combustor (NASA's supersonic-aircraft goal of above 1093 C / 2000 F): air enters through swirlers and venturis round six outer fuel nozzles and a central perforated swirler cup, and the dome is cooled through effusion holes. Printed in NASA Glenn's GRX-810 oxide-dispersion-strengthened NiCoCr alloy (S1, S3), it was rig-tested against CoCr and IN718 domes (catalog row).

Catalog row `nasa-grc-grx-810-combustor-dome` in [`../catalog.md`](../catalog.md). Process LPBF, material GRX-810. **Fidelity C**: outline, base, swirler cup and bore layout are scaled from a NASA photo with a NASA Glenn ruler in frame (S3 slide 16), about +-5 % across and +-15 % in height (oblique view); the floor, plenum, venturis and swirl holes are plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`nasa-grc-grx-810-combustor-dome.step`](nasa-grc-grx-810-combustor-dome.step), [`nasa-grc-grx-810-combustor-dome.stl`](nasa-grc-grx-810-combustor-dome.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [A 3D printable alloy designed for extreme environments](https://doi.org/10.1038/s41586-023-05893-0) (NASA GRC et al., Nature 617, 513-518, 2023) | CC BY 4.0 (cited only) | GRX-810 composition, L-PBF processing, creep and oxidation data; a printed combustor dome |
| S3 | [NASA High Temperature Alloy Development - GRX-810 (ASME Turbo Expo presentation)](https://ntrs.nasa.gov/citations/20230009039) (NASA GRC, 2023) | US government work, NTRS GOV_PUBLIC_USE_PERMITTED (slide 16 photo committed) | slide 2: schematic of the AM fuel injector / combustor dome (dome cooling holes, prefilmer, multi-nozzle injector, air path with swirlers and converging-diverging venturis), >1093 C goal; slide 16: photo of the ODS combustor dome with a NASA Glenn ruler (cm and inch) for scale |

Committed reference images (public domain or openly licensed only):

- [`ref-ntrs-20230009039-slide16.jpg`](ref-ntrs-20230009039-slide16.jpg): S3 slide 16, the printed GRX-810 combustor dome with a NASA Glenn ruler for scale (S3; US government work, public use permitted (NTRS))

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S3 slide 16 shows the printed dome with a NASA Glenn ruler in front: 6 in = 980 px in the 1100 px preview,
   0.156 mm/px at the ruler's depth. The swirler cup's ellipse (164 x 210 px) gives a 52 deg camera elevation.
2. Read off the photo: round base 540 px (84 mm), rounded hexagon 494 px across its top rim (less ~4 % for being
   nearer the camera: 74 mm), front face 100 px tall (25 mm after the view correction), rim 18 px, cup rim
   210 px (33 mm), central tube 60 px, bore tubes 75 px with 45 px openings, side bores 142 px off center.
3. Six bores (four visible, two hidden behind the cup) follow the dome's six-fold shape.
4. Floor, plenum, venturis and the swirl-hole pattern are plausible.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `base_dia` | 83.9755 mm | S3 slide 16, round base 540 px wide at the ruler's depth | +-4 % |
| `base_thk` | 3.78886 mm | S3 slide 16, base rim about 15 px, corrected for the 52 deg view | +-1.5 mm |
| `hex_across_corners` | 74.0229 mm | S3 slide 16, rounded hexagon 494 px across its top rim, less about 4 % for the rim being nearer the camera than the ruler | +-5 % |
| `body_h` | 25.259 mm | S3 slide 16, front face 100 px tall, corrected for the 52 deg view | +-15 % |
| `rim_wall` | 2.79918 mm | S3 slide 16, rim about 18 px thick | +-0.8 mm |
| `corner_r` | 9 mm | S3 slide 16, rounded corners (est.) | +-3 mm |
| `floor_depth` | 14 mm | S3 slide 16, floor well below the rim (est. from the visible inner walls) | +-4 mm |
| `floor_thk` | 3 mm | plausible, not published | unknown |
| `cup_od` | 32.6571 mm | S3 slide 16, swirler cup rim 210 px across | +-5 % |
| `cup_base_od` | 12 mm | S3 slide 16, cup narrows to about the central tube (est.) | +-3 mm |
| `cup_wall` | 1.2 mm | plausible thin perforated cone, not published | unknown |
| `cup_holes` | 1 mm | S3 slide 16, rows of small angled holes in the cup (est. size) | +-0.4 mm |
| `center_tube_od` | 9.33061 mm | S3 slide 16, central tube about 60 px | +-15 % |
| `bore_count` | 6 count | S3 slide 16, four bores visible round the cup, two more hidden behind it (six-fold layout) | +-0 |
| `bore_od` | 11.6633 mm | S3 slide 16, bore tubes about 75 px across | +-10 % |
| `bore_id` | 6.99796 mm | S3 slide 16, bore openings about 45 px | +-15 % |
| `bore_radius` | 22.0824 mm | S3 slide 16, side bores 142 px from the center | +-8 % |

## What the evidence pins down

- a rounded-hexagon dome about 74 mm across the corners on a 84 mm round base (S3 slide 16)
- a central perforated swirler cup 33 mm across with a central tube, and six outer injector bores on a 44 mm circle (S3 slide 16)
- GRX-810 by L-PBF for a >1093 C (2000 F) multi-nozzle combustor dome (S3 slide 2)

## Still guessed

- height and internal floor/plenum geometry (oblique photo)
- the swirl-hole pattern
- the fuel-side passages (S3 slide 2 shows a prefilmer and a multi-nozzle injector attached)
- **Plausible, not from evidence:** the floor depth and thickness and the hollow air plenum under it (S3 slide 2 shows an air path with swirlers and venturis, not their size)
- **Plausible, not from evidence:** three rings of 1 mm angled holes in the swirler cup (the photo shows many rows; count and angle drawn representative)
- **Plausible, not from evidence:** bore tubes standing 3 mm proud; the two bores hidden behind the cup
- **Plausible, not from evidence:** straight bores in place of converging-diverging venturis

## Model and FT-1

- Bounding box 84.0 × 84.1 × 29.1 mm, volume 46.5 cm³ (390.7 g in GRX-810 by handbook density; 124.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.426x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.379 (up axis z, height 29.05 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.426 (up axis z, height 29.05 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.248 (up axis z, height 29.05 mm)
- Fine features: smallest channel/hole 0.426 mm at 0.426 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the swirler cup with the floor and one bore (about 45 x 35 mm, cut to 11 mm tall) on the T3 plate, or the cup alone at full size on the D40 plate (33 mm, 11-15 mm tall)

## Printing it on FT-1

At about 84 mm across and 29 mm tall the dome is too big for FT-1 whole (best whole-part scale about 0.4 on the
D40 plate's 15 mm height). The swirler cup alone (33 mm across, a 1.2 mm perforated cone with 1 mm holes) fits
the D40 plate at full size if cut to 15 mm tall, and is the feature that makes the dome hard: thin angled walls
full of small holes. GRX-810 is not an FT-1 alloy yet; 316L stands in for geometry.
