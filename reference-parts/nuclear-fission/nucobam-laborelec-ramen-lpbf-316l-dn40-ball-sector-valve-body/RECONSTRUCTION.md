# DN40 PN40 ball sector valve body (demonstrator for an ex-core classified valve): reconstruction

Pressure-retaining body of a DN40 ball sector valve, a NUCOBAM demonstrator for an obsolete ex-core classified valve [S1][S4]

Catalog row `nucobam-laborelec-ramen-lpbf-316l-dn40-ball-sector-valve-body` in [`../catalog.md`](../catalog.md). Process LPBF, material 316L. **Fidelity C**: DN40, PN40, 27 bar and the 8 mm body wall are stated (S1, S2), and the NUCOBAM line drawing and photo of the demonstrator (S7 Fig. 3) fix the layout: a vertical chamber open at the top, a tubular nozzle on one side and a square 4-bolt flange plate on a short neck on the other. The envelope is scaled from that drawing using the DN40 nozzle and the PN40 plate as anchors (+-10 %); internal details are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`nucobam-laborelec-ramen-lpbf-316l-dn40-ball-sector-valve-body.step`](nucobam-laborelec-ramen-lpbf-316l-dn40-ball-sector-valve-body.step), [`nucobam-laborelec-ramen-lpbf-316l-dn40-ball-sector-valve-body.stl`](nucobam-laborelec-ramen-lpbf-316l-dn40-ball-sector-valve-body.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Performance assessment of an additive manufacturing valve component (Components for an ex-core nuclear user: valve component, NUCOBAM project), ASME PVP2024](https://nucobam.eu/wp-content/uploads/2024/11/NUCOBAM_PVP_2024_Valve_Component.pdf) (NUCOBAM consortium (ENGIE Tractebel/Laborelec, Ramén Valves, EDF, CIEMAT, CEA), 2024-07) | copyrighted, cited only | valve parameters (DN40, PN40, 27 bar), printing, heat treatment, NDT, static and burst tests, Figures 1-12 |
| S2 | [Non-Destructive Inspection of Additively Manufactured Classified Components in a Nuclear Installation](https://doi.org/10.3390/ndt2030014) (ENGIE Laborelec, NDT (MDPI) 2(3) 228-248, 2024-07-11) | CC BY 4.0 | Figure 5 valve body CAD with seeded flaws and photos; body depth 36 mm, wall 8 mm; UT results |
| S3 | [NUCOBAM review: dispersion of characterization in process qualification (SMiRT 28, Toronto)](https://nucobam.eu/wp-content/uploads/2025/12/2025_04_01_SMiRT28_Nucobam_review.pdf) (NUCOBAM consortium (CEA coordinator), 2025-08) | copyrighted, cited only | machines per partner (ENGIE Laborelec SLM500 quad laser); heat treatments and HIP 1150 C 3 h > 100 MPa |
| S4 | [NUCOBAM project overview, ASME PVP2024](https://nucobam.eu/wp-content/uploads/2024/11/NUCOBAM_PVP_2024-General.pdf) (NUCOBAM consortium (CEA), 2024-07) | copyrighted, cited only | Figure 10 AM NUCOBAM components; demonstrator roles (valve body: simple shape, obsolescence, pressurized) |
| S5 | [NUCOBAM - Nuclear Components Based on Additive Manufacturing: results in brief / periodic reporting](https://cordis.europa.eu/project/id/945313/reporting) (European Commission CORDIS (project 945313), 2024) | copyrighted, cited only | project dates, demonstrators meet in-service requirements, RCC-M and ASME III draft texts |
| S6 | [IOM Ramén Ball Sector Valve type KS/KSP DN 40-300](https://products.ramenvalves.com/eur_en/mpattachments/file/viewonline/id/254) (Ramén Valves AB, ) | copyrighted, cited only | ball sector bore ~80% of DN; PN40 pressure-temperature table; trunnion construction (generic product, not the AM body) |
| S7 | [NUCOBAM: Increasing nuclear industry profitability and improving safety](https://www.innovationnewsnetwork.com/nucobam-increasing-nuclear-industry-profitability-improving-safety-2/29824/) (Innovation News Network (NUCOBAM coordinator article), 2023-02-13) | copyrighted, cited only | Fig. 3: photo and line drawing of the valve body demonstrator (vertical cylindrical chamber, tubular side nozzle, square 4-bolt flange) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

NUCOBAM states DN40, PN40 and 27 bar (S1) and an 8 mm wall (S2). The demonstrator's line drawing and photo (S7 Fig. 3) show the layout; the drawing was enlarged and measured. Taking the nozzle as DN40 with the 8 mm wall (56 mm OD) and the square plate as a PN40 DN40 flange (115 mm, 4 x M16 on 110 mm) gives the same scale within ~8 %, so the chamber is drawn 145 mm across and 109 mm tall (the researcher's first estimate, 96 x 63 mm, is kept in the table but not used). The chamber is a cylinder open at the top with a thick 20 mm rim over an undercut cavity whose wall is the stated 8 mm; the DN40 flow bore runs from the nozzle through the chamber, the neck and the plate.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `nominal_size` | 40 mm (DN) | S1 (stated DN40) — nominal size | nominal |
| `design_pressure` | 2.7 MPa | S1 (stated 27 bar) — design pressure | exact |
| `body_depth` | 36 mm | S2 (stated 'valve body depth') — body depth (between machined top and bottom faces, est. meaning) | +-1 |
| `body_wall_thickness` | 8 mm | S2 (stated 'valve body thickness') — body wall thickness | +-1 |
| `ut_path_half_of_body` | 63 mm | S2 (stated; meaning ambiguous) — UT path, half of body (inspection target) | n/a |
| `ball_sector_port_diameter` | 32 mm | S6: ~80% of DN for Ramén ball sector valves (DN40/32 variant) — ball sector port diameter | +-3 |
| `flaw_diameters_seeded_in_ndt_body` | 4 mm | S2 (stated 2, 3 or 4 mm, at 2 mm depth or mid-plane) — flaw diameters seeded in NDT body | exact |
| `chamber_outer_diameter` | 96 mm | est.: houses a DN40 ball sector (sphere ~65-70 mm) with clearance, plus the stated 8 mm wall [S2]; proportions checked against S7 drawing — researcher estimate, superseded by chamber_od (see below) | +-15 |
| `chamber_height` | 63 mm | est.: reading the 63 mm UT path in S2 as the body height; S7 drawing shows height ~0.6-0.7 of chamber OD — researcher estimate, superseded by chamber_h (see below) | +-15 |
| `side_nozzle_outer_diameter` | 56 mm | est.: DN40 bore + 2 x 8 mm wall [S2]; S7 drawing nozzle OD ~0.5-0.6 of chamber OD — side nozzle outer diameter | +-8 |
| `side_nozzle_length_from_chamber_wall` | 45 mm | est.: S7 drawing proportions — side nozzle length from chamber wall | +-15 |
| `square_flange_plate_side` | 115 mm | est.: square 4-bolt plate carrying an EN 1092-1 DN40 PN40 bolt circle of 110 mm (4 x M16) — square flange plate side | +-15 |
| `square_flange_plate_thickness` | 16 mm | est.: S7 drawing — square flange plate thickness | +-6 |
| `chamber_od` | 145 mm | S7 line drawing: chamber ellipse ~2.6 x the nozzle-end ellipse, with the nozzle OD taken as 56 mm (DN40 bore + 2 x the 8 mm wall stated in S2) — chamber outer diameter | +-15 |
| `chamber_h` | 109 mm | S7 line drawing: chamber height ~0.75 x its OD after the isometric 0.816 vertical scale; the same scale makes the plate ~120 mm, close to the 115 mm PN40 estimate — chamber height | +-15 |
| `flow_bore` | 40 mm | S1: DN40 (stated nominal size), taken as the body bore — flow bore through nozzle, chamber and flange neck | +-2 |
| `top_opening` | 111 mm | S7 drawing: inner edge of the thick top rim ~0.76 x the chamber OD — top opening (bonnet seat) diameter | +-8 |
| `rim_depth` | 20 mm | est.: thick top rim (S7 drawing) above an undercut chamber with the stated 8 mm wall — top rim depth | +-8 |
| `floor_t` | 8 mm | est.: chamber floor taken as the stated 8 mm wall (S2) — chamber floor thickness | +-3 |
| `trunnion_bore` | 20 mm | est.: lower trunnion bore of the ball sector (Ramen ball sector valves are trunnion-mounted, S6) — lower trunnion bore | +-6 |
| `flow_axis_z` | 57.5 mm | est.: flow axis set at half the plate side so the plate stands on the build plate with the chamber (bodies printed upright, S1); S7 drawing shows the nozzle a little below mid-height — flow axis height above the chamber bottom | +-15 |
| `neck_len` | 30 mm | est.: S7 drawing, short neck between the chamber and the square plate — flange neck length from the chamber wall | +-12 |
| `plate_pcd` | 110 mm | est.: EN 1092-1 DN40 PN40 bolt circle (110 mm, recalled), the researcher's basis for the 115 mm plate — square plate bolt circle | +-6 |
| `plate_hole` | 18 mm | est.: clearance holes for 4 x M16 (EN 1092-1 DN40 PN40) — square plate bolt hole | +-2 |
| `cover_holes_pcd` | 128 mm | est.: tapped holes in the top rim for the cover (two visible in the S7 drawing), on the rim mid-diameter — cover screw circle | +-8 |
| `cover_hole_d` | 6.8 mm | est.: M8 tap drill — cover screw hole (tap drill) | +-1.5 |
| `plate_corner_r` | 6 mm | est.: S7 drawing shows rounded plate corners — square plate corner radius | +-3 |
| `cover_hole_depth` | 15 mm | est.: M8 thread depth — cover screw hole depth | +-5 |

## What the evidence pins down

- DN40, PN40 rating, 27 bar design pressure (S1)
- 8 mm body wall (S2)
- layout: vertical cylindrical chamber open at the top with a thick rim, tubular side nozzle, square 4-bolt flange plate on a short neck opposite (S7 drawing and photo)
- LPBF 316L on an SLM500, four bodies printed upright, burst-tested to 270 bar without damage to the body (S1)

## Still guessed

- absolute scale (+-10 %, from two anchors) and the chamber height
- internal cavity, seat and trunnion details
- nozzle and neck lengths, plate thickness
- **Plausible, not from evidence:** undercut chamber (8 mm wall) under a 20 mm top rim with four M8 cover holes
- **Plausible, not from evidence:** lower trunnion bore in an 8 mm floor
- **Plausible, not from evidence:** EN 1092-1 DN40 PN40 bolt pattern (4 x M16 on 110 mm) on the square plate
- **Plausible, not from evidence:** flow axis at half the plate side; plain nozzle end (the drawing shows a threaded end)

## Model and FT-1

- Bounding box 236.0 × 145.0 × 115.0 mm, volume 792.9 cm³ (6303.9 g in 316L by handbook density; 2117.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.13x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0957 (up axis z, height 115.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.13 (up axis z, height 115.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0822 (up axis y, height 144.95 mm)
- Fine features: none flagged
- Full-size section that fits: an 11 mm slab through the chamber wall and the nozzle root (8 mm wall, rim and bore), trimmed to 108 x 47 mm, on the T3 plate

## Printing it on FT-1

The body is about 236 x 145 x 115 mm, so FT-1 takes it whole only at about 0.13x (D40). The 8 mm pressure wall with the undercut under the rim and the nozzle junction are the features to test at full size: print the slab on T3, or the whole body at ~0.13x as a shape model.
