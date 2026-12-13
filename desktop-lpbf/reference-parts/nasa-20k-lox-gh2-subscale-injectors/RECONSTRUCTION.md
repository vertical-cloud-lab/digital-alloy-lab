# NASA MSFC 20K lbf-class subscale LOX/GH2 swirl-coax injector PD114 (28 elements; PE040 has 40): reconstruction

Pathfinder MSFC injector that put an SLM-printed swirl-coax element core against heritage injectors: 28 elements feed a 5.66 in LOX/hydrogen chamber at 1,250 psia (PD114, 2013); PE040 has 40 elements at 1,540 psia (2014). Elements kept the conventional critical dimensions, faceplates were welded on, and C* matched the conventional injectors within measurement error (S1).

Catalog row `nasa-20k-lox-gh2-subscale-injectors` in [`../catalog.md`](../catalog.md). Process LPBF, material IN625. **Fidelity C**: face diameter (5.66 in) and element count are stated in S1 Table 1; the ring pattern, element holes and spool body are scaled from the S1 Fig. 7 photo using the face; internals are plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`nasa-20k-lox-gh2-subscale-injectors.step`](nasa-20k-lox-gh2-subscale-injectors.step), [`nasa-20k-lox-gh2-subscale-injectors.stl`](nasa-20k-lox-gh2-subscale-injectors.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive Manufacturing of Liquid Rocket Engine Combustion Devices: A Summary of Process Developments and Hot-Fire Testing Results (AIAA-2018-4625)](https://ntrs.nasa.gov/citations/20180006344) (NASA Marshall Space Flight Center, 2018) | US government work, NTRS determination PUBLIC_USE_PERMITTED | Table 1 (PD114: 28 swirl-coax elements, Dc 5.66 in, 1,250 psia; PE040: 40 elements, 5.66 in, 1,540 psia); p. 10 text (elements kept the conventional critical dimensions; faceplates welded on instead of facenuts); Fig. 7 photo of the 28-element unit beside a triangular scale |
| S2 | [Summary of Liquid Oxygen/Hydrogen, Direct Metal Laser Sintering Injector Testing and Evaluation Effort at Marshall Space Flight Center (JANNAF)](https://ntrs.nasa.gov/citations/20150016262) (NASA Marshall Space Flight Center, 2015) | US government work (abstract only on NTRS) | 28- and 40-element designs; the two 40-element units printed by two vendors |

Committed reference images (public domain or openly licensed only):

- [`ref-ntrs-20180006344-fig7-20k.jpg`](ref-ntrs-20180006344-fig7-20k.jpg): S1 Fig. 7, the 28-element 20K subscale injector (PD114) beside a triangular scale (S1; US government work, public use permitted (NTRS))

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Stated (S1 Table 1): Dc 5.66 in and 28 swirl-coax elements for PD114; 40 for PE040.
2. Scaled from the S1 Fig. 7 photo, using the face's vertical (least foreshortened) diameter, 222 px = 5.66 in:
   element rings at 0.18, 0.51 and 0.82 R; body about 9.0 in across. The triangular architect's scale in the photo
   agrees once its slant into the picture is allowed for.
3. Internal stack and inlets are plausible (D); S1 shows no section.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `face_dia` | 143.764 mm | S1 Table 1, Dc (stated 5.66 in), taken as the raised element face | +-0.05 in |
| `elements` | 28 count | S1 Table 1 (stated, PD114) | exact |
| `ring_counts` | 3, 9, 16 count | S1 Fig. 7 photo, counted (sum 28 matches Table 1) | exact |
| `ring_r` | 0.52, 1.44, 2.31 in mm | S1 Fig. 7, 0.18, 0.51 and 0.82 of the face radius (vertical, unforeshortened axis) | +-0.08 in |
| `elem_hole` | 9.906 mm | S1 Fig. 7, element rings 45 of 650 px across the face | +-0.06 in |
| `body_od` | 228.6 mm | S1 Fig. 7, body 350 px tall vs 222 px for the face — the triangular scale in the photo agrees within its slant (+-25 %) | +-0.8 in |
| `face_ring_od` | 177.8 mm | S1 Fig. 7, stepped land round the face (est.) | +-0.5 in |
| `face_boss` | 3.81 mm | S1 Fig. 7, the welded faceplate stands proud of the land (est.) | +-0.1 in |
| `length` | 95.25 mm | S1 Fig. 7, spool length from the oblique view (est.) | +-0.8 in |
| `band_od` | 213.36 mm | S1 Fig. 7, recessed weld band between the two rims (est.) | +-0.5 in |
| `post_od` | 7.62 mm | est.: plausible LOX post OD | +-0.05 in |
| `lox_bore` | 5.08 mm | S1 Fig. 7, dark centers 25 of 650 px (about 0.22 in); est. | +-0.04 in |
| `recess` | 2.54 mm | est.: typical swirl-coax post recess | +-0.05 in |
| `faceplate_t` | 6.35 mm | est.: welded faceplate | +-0.1 in |
| `fuel_cavity_h` | 11.43 mm | est.: fuel plenum | +-0.2 in |
| `ipp_t` | 17.78 mm | est.: inter-propellant plate | +-0.25 in |
| `dome_h` | 38.1 mm | est.: LOX dome cavity height | +-0.5 in |
| `lox_inlet` | 25.4 mm | est.: axial LOX inlet bore | +-0.25 in |
| `fuel_inlet` | 19.05 mm | est.: radial GH2 inlet bore on the weld band | +-0.25 in |

## What the evidence pins down

- 28 swirl-coax elements on a 5.66 in face, in rings of 3, 9 and 16 (S1 Table 1, Fig. 7)
- a raised welded faceplate inside a stepped land, on a spool-shaped body about 1.6 x the face (S1 Fig. 7)

## Still guessed

- body length and the weld band
- everything behind the face
- PE040's 40-element pattern (not drawn)
- **Plausible, not from evidence:** internal stack (welded faceplate, fuel plenum, inter-propellant plate, LOX dome) and the fuel manifold ring with its GH2 inlet; the axial LOX inlet
- **Plausible, not from evidence:** LOX post OD and recess
- **Plausible, not from evidence:** the back of the injector (dome and inlet) is not in the photo

## Model and FT-1

- Bounding box 236.6 × 229.2 × 156.5 mm, volume 2257.9 cm³ (19056.6 g in IN625 by handbook density; 6028.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.096x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0704 (up axis z, height 156.21 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.096 (up axis z, height 156.21 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0877 (up axis z, height 156.21 mm)
- Fine features: smallest wall 0.122 mm at 0.096 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.11 mm at 0.096 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 15 mm-tall, 35 mm-wide segment of the face holding 3 elements with posts and plenum, on the D40 plate

## Printing it on FT-1

At about 229 mm across the injector needs about 0.15 scale to fit FT-1 whole, which would close every passage.
Print a full-size element segment instead (three 9.9 mm face holes, 7.6 mm posts, 5.1 mm bores, 1.1 mm fuel gaps)
on the D40 plate, face up.
