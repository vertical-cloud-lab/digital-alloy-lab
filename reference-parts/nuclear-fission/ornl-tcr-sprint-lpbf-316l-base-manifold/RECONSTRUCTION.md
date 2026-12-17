# TCR sprint prototype core base manifold (LPBF 316L, core axis vertical): reconstruction

Lower structure of the TCR sprint core: seats the 24 fuel cans and seven moderator blocks and turns the helium coolant around between the down-flow and up-flow channels [S1][S2]

Catalog row `ornl-tcr-sprint-lpbf-316l-base-manifold` in [`../catalog.md`](../catalog.md). Process LPBF, material 316L. **Fidelity D**: No dimension is published. The layout (round body on a square base, seven hexagonal moderator seats, radial webs, small floor holes) is read from the top views of S1 Fig. 14 and the photo of S1 Fig. 13b, and the size from the square they stand on, taken as the stated 245 mm M2 plate (S3); the internal plenum is only drawn schematically in S2 Fig. 17. Envelope and a plausible shape.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ornl-tcr-sprint-lpbf-316l-base-manifold.step`](ornl-tcr-sprint-lpbf-316l-base-manifold.step), [`ornl-tcr-sprint-lpbf-316l-base-manifold.stl`](ornl-tcr-sprint-lpbf-316l-base-manifold.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Application of Laser Powder Bed Fusion for Transformational Challenge Reactor Core (ORNL/TM-2019/1323)](https://info.ornl.gov/sites/publications/Files/Pub132300.pdf) (Oak Ridge National Laboratory, DOE-NE Crosscutting Technology Development, 2019-09-13) | US-gov public domain | Fig. 2-5 sprint core renderings and cross sections; Table 1 LPBF machines; Fig. 11 hex and wye fuel cans with caps; Fig. 12 24 cans as built and stacked on an LPBF base manifold; Fig. 13 base manifolds in two orientations; Fig. 14 four base manifolds for DED; Fig. 15-16 Inconel 718 top manifold in the X Line; Fig. 17 monolithic base manifold/cladding; Fig. 18-19 laser-marked QR codes on cans |
| S2 | [Application of Directed Energy Deposition for Transformational Challenge Reactor Core (ORNL/TM-2019/1316, M3CT-19OR06090125)](https://info.ornl.gov/sites/publications/Files/Pub132191.pdf) (Oak Ridge National Laboratory, 2019-09-13) | US-gov public domain | Fig. 16-19 scaled sprint core and main-structure cross section; Fig. 26-27 DED main structures; Fig. 28-31 DED cladding built on an LPBF base manifold segment; Fig. 32-33 cap before and after DED seal weld; reflector size 0.7 m ID x 1.5 m OD x ~0.8 m (planned WAAM) |
| S3 | [Quality Procedures for TCR Metal Core Structure Advanced Manufacturing Processes Report (ORNL/TM-2020/1736, M2TC-20OR04020110)](https://info.ornl.gov/sites/publications/Files/Pub147089.pdf) (Oak Ridge National Laboratory, 2020-09) | US-gov public domain | TCR quality procedures for Concept Laser M2 and X Line 2000 builds (setup, job design and slicing, powder sampling, metallography); M2 plate sizes 245 x 245 mm and 150 x 150 mm |
| S5 | [Mechanical Properties of Additively Manufactured 316L Stainless Steel Before and After Neutron Irradiation: FY21 (ORNL/TM-2021/2121)](https://www.osti.gov/biblio/1828253) (Oak Ridge National Laboratory, 2021-08) | US-gov public domain | LPBF 316L miniature tensile specimens irradiated in HFIR to 0.2, 2, 8 and 10 dpa at 300 and 600 C; 0.2 and 2 dpa results |
| S6 | [Conceptual design of the Transformational Challenge Reactor (Nuclear Science and Engineering, accepted manuscript)](https://www.osti.gov/biblio/1999105) (Oak Ridge National Laboratory and Argonne National Laboratory, 2022-01-11) | US-gov public domain | Table 1 reactor characteristics (3 MWt, He at 5 MPa, 350/550 C); fuel element 10.2 cm tall, 3.375 cm ID, 7.9 cm tip to tip; 8 elements per assembly, 130 cm assembly, 54 assemblies; ~75 cm OD x ~80 cm active core; Fig. 12 fuel assembly with top and bottom AM components; Fig. 16 top support plate |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Round cup on a square base (S1 Fig. 13b; S2 Fig. 16, 18). A can-seat pocket inside the rim holds seven hexagonal seats (one central, six on a ring, S1 Fig. 14) joined by radial ribs; cells between them carry small coolant holes into a closed plenum below, where the coolant turns (S2 Fig. 17). The lattice that S2 Fig. 17 draws in the plenum is represented by a grid of support pins. Size from S1 Fig. 14b-d against the 245 mm M2 plate (S3).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `manifold_outer_diameter` | 220 mm | est.: must fit the ~250 mm M2 plate with the core axis vertical (S1 Fig. 13b); refined: in the near-orthographic top views of S1 Fig. 14b-d the round body spans about 0.9 of the square it sits on, taken as the standard 245 x 245 mm M2 plate (S3 sec. 5, stated) — manifold outer diameter (the research row estimated 200 +-50 mm) | +-20 |
| `square_base` | 232 mm | est.: S1 Fig. 13b and 14, S2 Fig. 16 and 18: the round body stands on a square base with a mounting hole in each corner, about as wide as the body plus a margin (if the square is the 245 mm build plate itself, the base is that plate) — square base flange width | +-13 |
| `base_t` | 8 mm | est.: S1 Fig. 13b — square base flange thickness | +-4 |
| `corner_hole_d` | 12 mm | est.: S1 Fig. 13b, corner holes — corner mounting hole diameter | +-4 |
| `height` | 42 mm | est.: S2 Fig. 17 (core section) draws the base manifold about 0.19x as tall as it is wide — overall manifold height | +-10 |
| `rim_wall` | 10 mm | est.: S1 Fig. 14b-d, the rim is about 1/20 of the diameter — rim wall thickness | +-4 |
| `pocket_depth` | 14 mm | est.: S1 Fig. 13b, can seats recessed below the rim — depth of the can-seat pocket below the rim | +-6 |
| `floor_t` | 4 mm | est.: floor between the can-seat pocket and the plenum below — pocket floor thickness | +-2 |
| `plenum_h` | 16 mm | est.: S2 Fig. 17 shows coolant turning around inside the base manifold (flow reversal plenum, drawn with a lattice infill) — internal plenum height | +-6 |
| `pin_d` | 5 mm | est.: support pins standing in for the internal lattice of S2 Fig. 17 — plenum support pin diameter | +-2 |
| `pin_pitch` | 24 mm | est. — support pin grid pitch | +-6 |
| `hex_ac` | 48 mm | est.: S1 Fig. 14b-d and S2 Fig. 18: seven hexagonal moderator seats, each about 0.2x the body diameter — moderator seat hexagon, across corners | +-8 |
| `hex_ring_r` | 75 mm | est.: S1 Fig. 14b-d, outer six seats close to the rim — radius of the ring of six outer seats | +-8 |
| `hex_hole_d` | 10 mm | est.: S1 Fig. 14b-d, a central hole in each hexagonal seat — hole in each seat | +-3 |
| `rib_t` | 3 mm | est.: S1 Fig. 14b-d, thin radial webs between the seats — rib thickness | +-1 |
| `coolant_hole_d` | 3 mm | est.: S1 Fig. 14b-d, rows of small holes in the floor of each cell — coolant hole diameter | +-1 |
| `drain_d` | 6 mm | est.: S1 Fig. 14b shows a radial channel; drawn as a powder-removal port into the plenum (plugged in service, est.) — radial port diameter | +-3 |
| `base_corner_r` | 22 mm | est.: S1 Fig. 13b and S2 Fig. 18, rounded corners of the square base — square base corner radius | +-8 |
| `corner_hole_inset` | 14 mm | est.: S1 Fig. 13b — corner hole center inset from each edge | +-5 |
| `plenum_floor` | 6 mm | est.: bottom wall under the plenum — plenum floor height above the base | +-3 |
| `plenum_side_wall` | 4 mm | est.: extra wall between the plenum and the rim — plenum side wall beyond the rim thickness | +-2 |
| `seat_hole_floor` | 2 mm | est.: seat holes are blind, stopping above the pocket floor — seat hole stop above the pocket floor | +-1 |

## What the evidence pins down

- round body on a square base with corner holes (S1 Fig. 13b, S2 Fig. 16, 18)
- seven hexagonal moderator seats, one central and six on a ring, each with a central hole (S1 Fig. 14, S2 Fig. 18)
- can seats between the moderator seats, 24 cans per manifold (S1 Fig. 12b)
- coolant reverses direction inside the base manifold (S2 Fig. 17)
- built on the M2 with the core axis vertical, one of two demonstrated orientations (S1 sec. 4.2, Fig. 13b)

## Still guessed

- diameter (+-20 mm), height (+-10 mm) and every wall
- the internal channel layout (only the flow reversal is described)
- the later variants with DED interface features (S1 Fig. 14, S2 Fig. 28-31) and the monolithic base manifold/cladding (S1 Fig. 17) are not modeled
- **Plausible, not from evidence:** internal flow-reversal plenum 16 mm tall with a grid of 5 mm support pins standing in for the lattice drawn in S2 Fig. 17
- **Plausible, not from evidence:** four 3 mm coolant holes per cell through the pocket floor
- **Plausible, not from evidence:** twelve radial ribs 3 mm thick
- **Plausible, not from evidence:** radial 6 mm powder-removal port into the plenum

## Model and FT-1

- Bounding box 232.0 × 232.0 × 42.0 mm, volume 991.0 cm³ (7878.4 g in 316L by handbook density; 2645.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.203x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.203 (up axis z, height 42.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.116 (up axis z, height 42.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0671 (up axis z, height 42.0 mm)
- Fine features: smallest channel/hole 0.608 mm at 0.203 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a 35 mm core cut around the central seat (seat, rib roots, floor holes and a pin-supported patch of the plenum), 15 mm tall from the plenum floor up, on the D40 plate

## Printing it on FT-1

At 220 mm across it is twice FT-1's largest plate; the whole part prints only at about 0.2x, where the 3 mm holes and ribs fall to 0.6 mm. Print a full-size 35 mm core instead: the hexagonal seat, ribs, floor holes and a pin-supported patch of plenum roof, which is the overhang that decides whether the plenum prints without internal supports.
