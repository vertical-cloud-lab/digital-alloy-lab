# NASA MSFC 1.2K lbf LOX/GH2 shear-coax workhorse injector, AM (PC020B/C), 32 elements: reconstruction

MSFC's workhorse 1,200 lbf LOX/hydrogen injector, used to make hot gas for chamber and nozzle tests; this AM copy (built 2012 in Inconel 625) fired in the PC020 acoustic-model cluster and spare-thruster programs from June 2013 and passed 7,000 s of hot fire (S1). 32 shear-coax elements feed a 2.25 in chamber at 720 psia.

Catalog row `nasa-1-2k-shear-coax-injector-pc020` in [`../catalog.md`](../catalog.md). Process LPBF, material IN625. **Fidelity C**: face diameter (2.25 in) and element count are stated in S1 Table 1; the outline, ring pattern, posts and rim holes are scaled from NASA photos of the part (S3, S1 Fig. 7) using the face; the internal passages follow the topology of NASA's CT section (S3) with guessed sizes.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`nasa-1-2k-shear-coax-injector-pc020.step`](nasa-1-2k-shear-coax-injector-pc020.step), [`nasa-1-2k-shear-coax-injector-pc020.stl`](nasa-1-2k-shear-coax-injector-pc020.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive Manufacturing of Liquid Rocket Engine Combustion Devices: A Summary of Process Developments and Hot-Fire Testing Results (AIAA-2018-4625)](https://ntrs.nasa.gov/citations/20180006344) (NASA Marshall Space Flight Center, 2018) | US government work, NTRS determination PUBLIC_USE_PERMITTED | Table 1 (PC020B/C: shear coax, 32 elements, Dc 2.25 in, 720 psia, Inco 625); p. 10 text (AM copy of the heritage 1,200 lbf workhorse injector, over 7,000 s of hot fire); Fig. 7 face photo; Fig. 10 four-thruster cluster |
| S3 | [Hot-Fire Tests Show 3-D Printed Rocket Parts Rival Traditionally Manufactured Parts](https://www.nasa.gov/technology/manufacturing-materials-3-d-printing/hot-fire-tests-show-3-d-printed-rocket-parts-rival-traditionally-manufactured-parts/) (NASA Marshall Space Flight Center, 2013-07-24) | US government work (public domain) | photos of the same 32-element injector as printed and polished, and a CT section: overall shape, ring pattern, protruding posts, rim film holes, internal passages (all scaled from Dc) |

Committed reference images (public domain or openly licensed only):

- [`ref-nasa-2013-printed-injector.jpg`](ref-nasa-2013-printed-injector.jpg): S3 photo: the injector as removed from the printer (left) and after polishing (right) (S3; US government work (public domain))
- [`ref-nasa-2013-injector-ct.jpg`](ref-nasa-2013-injector-ct.jpg): S3 CT section of the injector before testing (S3; US government work (public domain))

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Stated (S1 Table 1): shear coax, 32 elements, Dc 2.25 in, 720 psia, Inconel 625.
2. Outline and face scaled from S3's photo of the polished part (face 650 px tall = 2.25 in; axial lengths
   corrected for the 64 deg view of the face ellipse, 290 x 650 px). S1 Fig. 7 shows the same face.
3. Rings counted on the face: about 12 inner and 20 outer elements; 40 film holes at the rim.
4. Internal topology from S3's CT section (central tube, LOX cavity, outer annular fuel passage, plenum behind
   the faceplate); sizes are estimates.
5. This is also the injector in NASA's 2013 "one-piece" release (S3); that catalog row was merged into this one on 2026-12-13.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `face_dia` | 57.15 mm | S1 Table 1, Dc (stated 2.25 in), taken as the face OD | +-0.02 in |
| `elements` | 32 count | S1 Table 1 (stated) | exact |
| `ring_counts` | 12, 20 count | S3 photo of the polished injector, counted (sum 32) | +-2 per ring |
| `ring_r_inner` | 14.5 mm | S3 photo, 0.52 of the face radius (vertical axis) | +-1.5 |
| `ring_r_outer` | 21 mm | S3 photo, 0.72-0.74 of the face radius | +-1.5 |
| `post_od` | 2.2 mm | S3 photo, posts about 25 of 650 px across the face | +-0.4 |
| `post_protrusion` | 1.8 mm | S3 photo, posts stand proud of the face (est. from the side view) | +-0.6 |
| `lox_bore` | 1 mm | est.: plausible shear-coax LOX bore in a 2.2 mm post | +-0.3 |
| `fuel_gap` | 0.35 mm | est.: annular gap round each post (shear coax) | +-0.15 |
| `film_holes` | 40 count | S3 photo, ring of small holes at the face rim (about 20 visible) | +-8 |
| `film_hole_d` | 0.5 mm | est.: as-printed film-cooling orifices | +-0.2 |
| `center_recess_d` | 18.5 mm | S3 photo, central dimple 0.33 of the face | +-2 |
| `center_recess_depth` | 7 mm | est.: conical dimple depth (shading in the photo) | +-3 |
| `main_len` | 31 mm | S3 photo, cylinder 355 px (corrected for a 64 deg view) vs 650 px face | +-4 |
| `flange_od` | 66 mm | S3 photo, rear flange slightly larger than the face | +-4 |
| `flange_zone_len` | 18.5 mm | S3 photo, grooved flange zone | +-3 |
| `rear_len` | 20.5 mm | S3 photo, stepped cone and inlet boss | +-4 |
| `side_port` | 8 mm | S3 photo, side port bore on the cone (est. 5/16-7/16 in tube port) | +-2 |
| `back_boss_od` | 22 mm | S3 photo, rear boss | +-3 |
| `igniter_bore` | 6 mm | S3 CT image: a central tube runs the full length (est. size) | +-2 |
| `faceplate_t` | 4 mm | S3 CT image, est. | +-1.5 |
| `outer_wall` | 1.6 mm | S3 CT image: thin outer wall round an annular fuel passage (est.) | +-0.6 |

## What the evidence pins down

- 32 shear-coax elements on a 2.25 in face, in rings of about 12 and 20 (S1, S3)
- posts protruding from the face, a central conical dimple, a ring of film holes at the rim (S3)
- the outline: face cylinder, grooved flange zone, stepped cone with a side port, rear boss (S3)

## Still guessed

- axial lengths (+-15 %)
- internal wall thicknesses
- port sizes
- **Plausible, not from evidence:** sizes of the internal passages (the CT image shows the topology: central tube, LOX cavity, outer annular fuel passage, plenum behind the face)
- **Plausible, not from evidence:** which side port carries which propellant
- **Plausible, not from evidence:** LOX bore, fuel gap and the dimple's small holes (not drawn)

## Model and FT-1

- Bounding box 66.0 × 66.0 × 71.8 mm, volume 66.2 cm³ (558.3 g in IN625 by handbook density; 176.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.227x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.167 (up axis y, height 65.97 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.227 (up axis y, height 65.97 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.227 (up axis y, height 65.97 mm)
- Fine features: smallest wall 0.136 mm at 0.227 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.35 mm full size: BELOW FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.0796 mm at 0.227 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 35.8 mm-diameter, 15 mm-tall face core holding the 12-element inner ring (14.5 mm radius) with posts and plenum, on the D40 plate (print/face-core-36mm.stl)

## Printing it on FT-1

At 66 mm across and about 70 mm long the injector fits FT-1 only at about 0.23 scale (D40). Full-size options:
- **Face core:** the central 35 mm of the face, 15 mm tall, with the 12-element inner ring (2.2 mm posts,
  1.0 mm bores, 0.35 mm fuel gaps) on the D40 plate. The 0.35 mm gap and 1.0 mm bore are at or below FT-1's
  powder-clearing limit (est.), so this is a true resolution test.
- **Half face slice:** a 57 x 29 mm half disc, 11 mm tall, on the T3 plate.
