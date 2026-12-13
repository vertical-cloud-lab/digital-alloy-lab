# NASA MSFC 2013 one-piece printed subscale LOX/GH2 injector (the 32-element 1.2K lbf shear-coax unit): reconstruction

Subscale LOX/hydrogen injector that MSFC printed in one piece (about 40 h per build) in place of a four-part, five-weld assembly used for the SLS acoustic-model thrusters; two units ran 11 mainstage tests (46 s) in mid-2013 with no performance difference from the conventional ones, and one went on to Stennis for durability firing (S1). It is the 32-element, 2.25 in, 720 psia shear-coax 1.2K lbf workhorse injector of S2 Table 1.

Catalog row `nasa-2013-subscale-injector-one-piece` in [`../catalog.md`](../catalog.md). Process LPBF, material IN625. **Fidelity C**: outline, ring pattern, posts and internal topology from NASA's photos and CT section of this part (S1), scaled from the 2.25 in face stated for the same injector in S2 Table 1; internal sizes are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`nasa-2013-subscale-injector-one-piece.step`](nasa-2013-subscale-injector-one-piece.step), [`nasa-2013-subscale-injector-one-piece.stl`](nasa-2013-subscale-injector-one-piece.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Hot-Fire Tests Show 3-D Printed Rocket Parts Rival Traditionally Manufactured Parts](https://www.nasa.gov/technology/manufacturing-materials-3-d-printing/hot-fire-tests-show-3-d-printed-rocket-parts-rival-traditionally-manufactured-parts/) (NASA Marshall Space Flight Center, 2013-07-24) | US government work (public domain) | text (one piece vs four parts and five welds, 40 h build, 11 mainstage tests and 46 s, LOX/GH2); photos of the injector as printed and polished and a CT section (outline, ring pattern, posts, internal topology) |
| S2 | [Additive Manufacturing of Liquid Rocket Engine Combustion Devices: A Summary of Process Developments and Hot-Fire Testing Results (AIAA-2018-4625)](https://ntrs.nasa.gov/citations/20180006344) (NASA Marshall Space Flight Center, 2018) | US government work, NTRS determination PUBLIC_USE_PERMITTED | Table 1 (PC020B/C, 1.2K: shear coax, 32 elements, Dc 2.25 in, 720 psia, Inco 625, built 2012); Fig. 7 shows the same face ('1.2K LOX/Hydrogen Injector, first tested June 2013'); refs. 27-28 (acoustic-model cluster and spare-thruster test reports, April and June 2013) |

Committed reference images (public domain or openly licensed only):

- [`ref-nasa-2013-printed-injector.jpg`](ref-nasa-2013-printed-injector.jpg): S1 photo: as removed from the printer with its support sleeve and witness bars (left), polished (right) (S1; US government work (public domain))
- [`ref-nasa-2013-injector-ct.jpg`](ref-nasa-2013-injector-ct.jpg): S1 CT section of the injector before testing (S1; US government work (public domain))

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Identity: S1's photos (polished part, CT section) show the same 32-element shear-coax face with protruding
   posts and a central dimple as the '1.2K LOX/Hydrogen Injector' in S2 Fig. 7, and S1's acoustic-test context
   matches S2's PC020B/C test reports (refs. 27-28). So the face is 2.25 in (S2 Table 1).
2. Outline and face scaled from S1's photo (face 650 px = 2.25 in; axial lengths corrected for the 64 deg view).
3. Internal topology from S1's CT section; sizes estimated.
4. Same geometry as nasa-1-2k-shear-coax-injector-pc020 (one design, two catalog rows).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `face_dia` | 57.15 mm | S2 Table 1, Dc (stated 2.25 in), taken as the face OD | +-0.02 in |
| `elements` | 32 count | S2 Table 1 (stated) | exact |
| `ring_counts` | 12, 20 count | S1 photo of the polished injector, counted (sum 32) | +-2 per ring |
| `ring_r_inner` | 14.5 mm | S1 photo, 0.52 of the face radius (vertical axis) | +-1.5 |
| `ring_r_outer` | 21 mm | S1 photo, 0.72-0.74 of the face radius | +-1.5 |
| `post_od` | 2.2 mm | S1 photo, posts about 25 of 650 px across the face | +-0.4 |
| `post_protrusion` | 1.8 mm | S1 photo, posts stand proud of the face (est. from the side view) | +-0.6 |
| `lox_bore` | 1 mm | est.: plausible shear-coax LOX bore in a 2.2 mm post | +-0.3 |
| `fuel_gap` | 0.35 mm | est.: annular gap round each post (shear coax) | +-0.15 |
| `film_holes` | 40 count | S1 photo, ring of small holes at the face rim (about 20 visible) | +-8 |
| `film_hole_d` | 0.5 mm | est.: as-printed film-cooling orifices | +-0.2 |
| `center_recess_d` | 18.5 mm | S1 photo, central dimple 0.33 of the face | +-2 |
| `center_recess_depth` | 7 mm | est.: conical dimple depth (shading in the photo) | +-3 |
| `main_len` | 31 mm | S1 photo, cylinder 355 px (corrected for a 64 deg view) vs 650 px face | +-4 |
| `flange_od` | 66 mm | S1 photo, rear flange slightly larger than the face | +-4 |
| `flange_zone_len` | 18.5 mm | S1 photo, grooved flange zone | +-3 |
| `rear_len` | 20.5 mm | S1 photo, stepped cone and inlet boss | +-4 |
| `side_port` | 8 mm | S1 photo, side port bore on the cone (est. 5/16-7/16 in tube port) | +-2 |
| `back_boss_od` | 22 mm | S1 photo, rear boss | +-3 |
| `igniter_bore` | 6 mm | S1 CT image: a central tube runs the full length (est. size) | +-2 |
| `faceplate_t` | 4 mm | S1 CT image, est. | +-1.5 |
| `outer_wall` | 1.6 mm | S1 CT image: thin outer wall round an annular fuel passage (est.) | +-0.6 |

## What the evidence pins down

- identity: S1's photos show a 32-element shear-coax face with protruding posts and a central dimple, the same face S2 Fig. 7 labels '1.2K LOX/Hydrogen Injector, first tested June 2013'; S1's 'subscale injectors for early SLS acoustic tests' are S2's PC020B acoustic-model thrusters (S2 refs. 27-28)
- one-piece build: printed inlet end down on the plate with a perforated support sleeve under the flange and three witness bars (S1 photo); machined outside, as-printed face
- 32 elements on a 2.25 in face (S2 Table 1)

## Still guessed

- axial lengths (+-15 %)
- internal wall thicknesses
- port sizes
- **Plausible, not from evidence:** sizes of the internal passages (S1's CT image gives the topology only)
- **Plausible, not from evidence:** port assignments
- **Plausible, not from evidence:** LOX bore and fuel gap

## Model and FT-1

- Bounding box 66.1 × 66.1 × 71.8 mm, volume 66.2 cm³ (558.3 g in IN625 by handbook density; 176.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.227x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.167 (up axis y, height 65.97 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.227 (up axis y, height 65.97 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.227 (up axis y, height 65.97 mm)
- Fine features: smallest wall 0.136 mm at 0.227 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.35 mm full size: BELOW FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.0796 mm at 0.227 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 35 mm-diameter, 15 mm-tall face core with the 12-element inner ring, posts and plenum, on the D40 plate

## Printing it on FT-1

Same as the PC020 row: the whole injector (66 x 72 mm) fits FT-1 only at about 0.23 scale. Print the full-size
face core (inner ring of 12 posts, 0.35 mm fuel gaps, 1.0 mm bores) on the D40 plate, inlet side down as NASA
printed it (S1 photo), as a resolution and powder-removal test.
