# TCR sprint prototype fuel can (wye cross section, double wall, lattice cap): reconstruction

One of 24 placeholder fuel housings of the TCR sprint core: double-walled can that holds the fuel, with coolant passages between the walls, external spring tabs that center it during loading and a printed cap welded on after fuel insertion [S1]

Catalog row `ornl-tcr-sprint-lpbf-316l-fuel-can` in [`../catalog.md`](../catalog.md). Process LPBF, material 316L. **Fidelity D**: No dimension of the cans is published. The cross section is scaled from S1 Fig. 12a against the stated 245 mm M2 plate (S3), but the photo is a perspective view and the length is only bounded by the M2 build height and the proportions of S2 Fig. 17, so the model is the stated envelope class with a plausible shape.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ornl-tcr-sprint-lpbf-316l-fuel-can.step`](ornl-tcr-sprint-lpbf-316l-fuel-can.step), [`ornl-tcr-sprint-lpbf-316l-fuel-can.stl`](ornl-tcr-sprint-lpbf-316l-fuel-can.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Application of Laser Powder Bed Fusion for Transformational Challenge Reactor Core (ORNL/TM-2019/1323)](https://info.ornl.gov/sites/publications/Files/Pub132300.pdf) (Oak Ridge National Laboratory, DOE-NE Crosscutting Technology Development, 2019-09-13) | US-gov public domain | Fig. 2-5 sprint core renderings and cross sections; Table 1 LPBF machines; Fig. 11 hex and wye fuel cans with caps; Fig. 12 24 cans as built and stacked on an LPBF base manifold; Fig. 13 base manifolds in two orientations; Fig. 14 four base manifolds for DED; Fig. 15-16 Inconel 718 top manifold in the X Line; Fig. 17 monolithic base manifold/cladding; Fig. 18-19 laser-marked QR codes on cans |
| S2 | [Application of Directed Energy Deposition for Transformational Challenge Reactor Core (ORNL/TM-2019/1316, M3CT-19OR06090125)](https://info.ornl.gov/sites/publications/Files/Pub132191.pdf) (Oak Ridge National Laboratory, 2019-09-13) | US-gov public domain | Fig. 16-19 scaled sprint core and main-structure cross section; Fig. 26-27 DED main structures; Fig. 28-31 DED cladding built on an LPBF base manifold segment; Fig. 32-33 cap before and after DED seal weld; reflector size 0.7 m ID x 1.5 m OD x ~0.8 m (planned WAAM) |
| S3 | [Quality Procedures for TCR Metal Core Structure Advanced Manufacturing Processes Report (ORNL/TM-2020/1736, M2TC-20OR04020110)](https://info.ornl.gov/sites/publications/Files/Pub147089.pdf) (Oak Ridge National Laboratory, 2020-09) | US-gov public domain | TCR quality procedures for Concept Laser M2 and X Line 2000 builds (setup, job design and slicing, powder sampling, metallography); M2 plate sizes 245 x 245 mm and 150 x 150 mm |
| S4 | [Scientists building 3D-printed nuclear reactor core use HFIR to test novel materials](https://www.ornl.gov/news/scientists-building-3d-printed-nuclear-reactor-core-use-hfir-test-novel-materials) (Oak Ridge National Laboratory (news release), 2020-08-25) | US-gov public domain | printed 316L for the lattice structure that holds the fuel in place, and for bristles and springs; HFIR irradiation at 300-600 C |
| S5 | [Mechanical Properties of Additively Manufactured 316L Stainless Steel Before and After Neutron Irradiation: FY21 (ORNL/TM-2021/2121)](https://www.osti.gov/biblio/1828253) (Oak Ridge National Laboratory, 2021-08) | US-gov public domain | LPBF 316L miniature tensile specimens irradiated in HFIR to 0.2, 2, 8 and 10 dpa at 300 and 600 C; 0.2 and 2 dpa results |
| S6 | [Conceptual design of the Transformational Challenge Reactor (Nuclear Science and Engineering, accepted manuscript)](https://www.osti.gov/biblio/1999105) (Oak Ridge National Laboratory and Argonne National Laboratory, 2022-01-11) | US-gov public domain | Table 1 reactor characteristics (3 MWt, He at 5 MPa, 350/550 C); fuel element 10.2 cm tall, 3.375 cm ID, 7.9 cm tip to tip; 8 elements per assembly, 130 cm assembly, 54 assemblies; ~75 cm OD x ~80 cm active core; Fig. 12 fuel assembly with top and bottom AM components; Fig. 16 top support plate |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Wye can of the sprint core (S1 Fig. 12, S2 Fig. 18), not the earlier simple hex cans of S1 Fig. 11a. The outline is a hexagon whose three alternate sides carry V notches. The 2D section (outer wall, coolant gap with zigzag webs, inner wall) is one CadQuery sketch extruded to the can length. A floor closes the fuel cavity, a square-grid lattice cap and a conical cup sit at the top, and U-shaped slits cut spring tabs into the three flat arm ends. Size is scaled from S1 Fig. 12a against the 245 mm M2 plate (S3); the length is set below the M2 build height.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `can_across_corners` | 44 mm | est.: 24 cans arranged on one manifold printed in a ~250 mm M2 plate (S1 Fig. 12) implies roughly 30-45 mm per can; refined: S1 Fig. 12a shows five can columns across the standard 245 x 245 mm M2 plate (S3 sec. 5, plate size stated), about 47 mm pitch with small gaps — wye can across the hexagon corners (the research row estimated 40 mm across flats) | +-6 |
| `can_length` | 250 mm | est.: from S1 Fig. 11-12 photos relative to the plate; not stated; refined: the cans were built upright on the M2 (S1 Fig. 12a), whose build height is about 280 mm (S1 Table 1, 250 x 250 x 280 mm row; the row labels appear swapped), and S2 Fig. 17 draws the can about 1.4x as long as the base manifold is wide — can length (the research row estimated 150 +-75 mm) | +-40 |
| `notch_radius_ratio` | 0.5 ratio | est.: S1 Fig. 12a can tops and S2 Fig. 18 plan view; three V notches cut into alternate hexagon sides leave three flat-ended arms — radius of the notch vertex / hexagon corner radius | +-0.1 |
| `outer_wall` | 1 mm | est.: thin printed wall; S1 Fig. 11b and 12a show a double wall much thinner than the coolant gap — outer wall thickness | +-0.4 |
| `coolant_gap` | 3 mm | est.: S1 Fig. 12a, gap between the two walls about 1/15 of the can width — gap between the double walls (coolant passage) | +-1 |
| `inner_wall` | 1 mm | est.: same as the outer wall — inner wall thickness | +-0.4 |
| `web_t` | 0.8 mm | est.: zigzag webs between the walls (S1 Fig. 11b, "double walled structure with structural support material separating the two walls") — zigzag web thickness | +-0.3 |
| `floor_t` | 3 mm | est.: closed bottom under the fuel cavity; the coolant gap is left open at both ends — bottom floor thickness | +-2 |
| `cap_t` | 5 mm | est.: lattice cap fitted into the top of the can (S1 sec. 4.1 and Fig. 12a) — cap thickness | +-2 |
| `cap_cell` | 4 mm | est.: S1 Fig. 12a, about ten lattice cells across a can arm pair — cap lattice pitch | +-1 |
| `cap_bar` | 1 mm | est.: lattice bar width — cap lattice bar width | +-0.4 |
| `cup_od` | 14 mm | est.: S1 Fig. 12a, conical cup on the cap about 1/3 of the can width — conical cup top diameter | +-4 |
| `cup_h` | 7 mm | est.: S1 Fig. 12a — conical cup height | +-3 |
| `tab_h` | 10 mm | est.: S1 Fig. 12a, spring tabs in columns on the outer faces — spring tab length | +-4 |
| `tab_w` | 6 mm | est.: S1 Fig. 12a — spring tab width | +-2 |
| `tab_slit` | 0.8 mm | est.: slit cut through the outer wall around each tab — spring tab slit width | +-0.3 |
| `tab_rows` | 6 count | est.: S1 Fig. 12a shows rows of tabs along the whole can — spring tab rows per face | +-2 |
| `web_end_margin` | 1.5 mm | est.: webs stop short of the corners by the gap plus this margin — zigzag web end margin | +-1 |
| `cap_rim` | 0.8 mm | est.: solid rim between the lattice holes and the inner wall — cap rim width | +-0.4 |
| `cup_taper` | 2.5 mm | est.: S1 Fig. 12a, the cup narrows toward the cap — cup radius reduction from top to bottom | +-1 |
| `cup_wall` | 1.2 mm | est. — cup lip wall | +-0.4 |
| `cup_bore` | 4 mm | est.: S1 Fig. 12a, a small hole in the bottom of each cup — cup bottom bore | +-2 |
| `cup_floor` | 1.5 mm | est. — cup floor thickness | +-0.5 |

## What the evidence pins down

- wye (three-armed) cross section of the 24 sprint-core cans (S1 Fig. 12, S2 Fig. 18)
- double wall with structural webs between the walls (S1 sec. 4.1, Fig. 11b)
- printed caps with an internal lattice, fitted into the can top (S1 sec. 4.1, Fig. 11-12)
- spring features on the outside faces (S1 sec. 4.1)
- cans printed upright on the 245 mm M2 plate, 24 on one plate (S1 Fig. 12a, S3)

## Still guessed

- can size (+-14 %) and length (+-40 mm)
- wall, gap and web thicknesses
- the wavy conduction fins inside the hex cans of S1 Fig. 11a are not modeled (the wye cans are capped)
- QR-code markings (S1 Fig. 18-19) are not modeled
- **Plausible, not from evidence:** zigzag webs between the double walls, 0.8 mm thick at a 3 mm pitch
- **Plausible, not from evidence:** closed 3 mm floor under the fuel cavity with the coolant gap open at both ends
- **Plausible, not from evidence:** square-grid lattice cap 5 mm thick and the conical cup on it
- **Plausible, not from evidence:** spring tabs drawn as U-shaped slits in columns on the three flat arm ends only

## Model and FT-1

- Bounding box 44.0 × 38.1 × 257.0 mm, volume 79.4 cm³ (631.1 g in 316L by handbook density; 211.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.289x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.289 (up axis y, height 38.11 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.138 (up axis x, height 44.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0804 (up axis x, height 44.0 mm)
- Fine features: smallest wall 0.231 mm at 0.289 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.231 mm at 0.289 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 10 mm tall slice of the full-size cross section (double wall, zigzag webs, one row of spring-tab slits) on the T3 plate (44 x 38 mm footprint)

## Printing it on FT-1

The 250 mm can is far taller than any FT-1 bed. Print a 10 mm slice of the full-size cross section upright on the T3 plate (the 44 x 38 mm wye is too wide for the D40 plate): it tests the 1 mm double wall, the 0.8 mm zigzag webs and the spring-tab slits, which are the features that matter for the real part. The coolant gap is open at both ends, so it clears of powder.
