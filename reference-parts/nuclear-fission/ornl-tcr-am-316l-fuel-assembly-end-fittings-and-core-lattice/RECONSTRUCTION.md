# TCR fuel assembly end fittings: printed bottom taper cap and top retainer with handling pintle (316L): reconstruction

Printed steel end pieces of a TCR fuel assembly: the bottom cap on which the cog-shaped SiC fuel elements stack and whose taper seats the assembly in the bottom reflector, and the top retainer with the fuel-handling pintle [S6][S7]

Catalog row `ornl-tcr-am-316l-fuel-assembly-end-fittings-and-core-lattice` in [`../catalog.md`](../catalog.md). Process LPBF, material 316L. **Fidelity D**: The fuel element the caps serve is dimensioned in the text (79 mm tip to tip, 33.75 mm bore, 102 mm tall; S6), so the seat outline and the socket follow stated numbers, but the caps themselves are shown only in small renderings and one photo (S6 Fig. 12, S7 Fig. 2) with no dimension of their own; taper height, windows, hub and pintle are plausible shapes.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ornl-tcr-am-316l-fuel-assembly-end-fittings-and-core-lattice.step`](ornl-tcr-am-316l-fuel-assembly-end-fittings-and-core-lattice.step), [`ornl-tcr-am-316l-fuel-assembly-end-fittings-and-core-lattice.stl`](ornl-tcr-am-316l-fuel-assembly-end-fittings-and-core-lattice.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S4 | [Scientists building 3D-printed nuclear reactor core use HFIR to test novel materials](https://www.ornl.gov/news/scientists-building-3d-printed-nuclear-reactor-core-use-hfir-test-novel-materials) (Oak Ridge National Laboratory (news release), 2020-08-25) | US-gov public domain | printed 316L for the lattice structure that holds the fuel in place, and for bristles and springs; HFIR irradiation at 300-600 C |
| S5 | [Mechanical Properties of Additively Manufactured 316L Stainless Steel Before and After Neutron Irradiation: FY21 (ORNL/TM-2021/2121)](https://www.osti.gov/biblio/1828253) (Oak Ridge National Laboratory, 2021-08) | US-gov public domain | LPBF 316L miniature tensile specimens irradiated in HFIR to 0.2, 2, 8 and 10 dpa at 300 and 600 C; 0.2 and 2 dpa results |
| S6 | [Conceptual design of the Transformational Challenge Reactor (Nuclear Science and Engineering, accepted manuscript)](https://www.osti.gov/biblio/1999105) (Oak Ridge National Laboratory and Argonne National Laboratory, 2022-01-11) | US-gov public domain | Table 1 reactor characteristics (3 MWt, He at 5 MPa, 350/550 C); fuel element 10.2 cm tall, 3.375 cm ID, 7.9 cm tip to tip; 8 elements per assembly, 130 cm assembly, 54 assemblies; ~75 cm OD x ~80 cm active core; Fig. 12 fuel assembly with top and bottom AM components; Fig. 16 top support plate |
| S7 | [Transformational Challenge Reactor Design Characteristics (conference paper)](https://www.osti.gov/biblio/1871118) (Oak Ridge National Laboratory, Argonne National Laboratory, Idaho National Laboratory, 2022-05) | US-gov public domain | Fig. 1 cog-shaped fuel element; Fig. 2 fuel assembly with AM bottom and top caps and a photo of a shortened fuel assembly; Type 316 SS chosen for YHx compatibility |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Seat outline is the stated fuel element envelope (S6): a 79 mm cog with six lobes and six concave scallops, sized from the S7 Fig. 1 photo. The bottom taper is a revolved cone shell with six windows plus lobe fingers clipped to the cone, under a cog seat plate with a moderator-tube socket (S6 Fig. 12, S7 Fig. 2). The top retainer and pintle are drawn from the S7 Fig. 2 photo. The two pieces stand side by side on a 2 mm stand-in plate so the model is one solid.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `fuel_element_tip_to_tip` | 79 mm | S6 (stated for the fuel element; cap assumed same envelope, est.) — fuel element tip-to-tip (cap envelope) | +-5 |
| `central_moderator_tube_bore_served` | 33.75 mm | S6 (stated) — central moderator tube bore served (fuel element ID) | +-0.5 |
| `fuel_element_height` | 102 mm | S6 (stated) — fuel element height | +-1 |
| `assembly_length` | 1300 mm | S6 (stated) — assembly length | +-10 |
| `scallop_r` | 14 mm | est.: S7 Fig. 1 (fuel element photo and model), six concave scallops between the lobes, about 1/3 of the tip-to-tip width across — scallop radius of the cog outline | +-4 |
| `scallop_center_r` | 41 mm | est.: S7 Fig. 1, scallops about 12 mm deep — radius of the scallop centers | +-4 |
| `taper_h` | 42 mm | est.: S7 Fig. 2 and S6 Fig. 12, the bottom taper is a little over half as tall as the assembly is wide — bottom taper height (tip to seat) | +-12 |
| `taper_tip_od` | 30 mm | est.: S7 Fig. 2, the taper closes to a ring about 0.4x the assembly width — taper tip ring OD | +-8 |
| `taper_wall` | 3 mm | est.: printed 316L shell — taper shell wall | +-1 |
| `window_w` | 16 mm | est.: S7 Fig. 2, six open windows between the fingers of the taper — taper window width | +-5 |
| `seat_t` | 6 mm | est.: seat plate under the first fuel element — seat plate thickness | +-2 |
| `hub_od` | 45 mm | est.: socket around the moderator tube (the tube fits the 33.75 mm element bore, S6) — hub OD | +-6 |
| `socket_depth` | 20 mm | est.: moderator tube socket depth — moderator tube socket depth | +-8 |
| `channel_hole_d` | 7 mm | est.: openings under the internal coolant channels in the lobes (S7 Fig. 1) — seat plate coolant opening | +-3 |
| `channel_hole_r` | 30 mm | est.: internal channels sit in the lobes, S7 Fig. 1 — radius of the seat plate coolant openings | +-4 |
| `kin_pin_d` | 4 mm | est.: S6 states a kinematic (exact-constraint) interface between stacked elements; three bumps drawn — kinematic bump diameter | +-2 |
| `retainer_od` | 33.5 mm | est.: S7 Fig. 2 photo, the retainer ring sits in the top of the 33.75 mm element bore (S6) — top retainer ring OD | +-1 |
| `retainer_id` | 24 mm | est.: S7 Fig. 2 photo — top retainer ring ID | +-4 |
| `retainer_h` | 12 mm | est.: S7 Fig. 2 photo — top retainer ring height | +-5 |
| `retainer_flange_od` | 40 mm | est.: S7 Fig. 2 photo, a lip resting on the top element — top retainer lip OD | +-4 |
| `pintle_w` | 18 mm | est.: S7 Fig. 2 photo, fuel-handling pintle (a bent strap) on the retainer — pintle strap width | +-5 |
| `pintle_h` | 28 mm | est.: S7 Fig. 2 photo — pintle height above the retainer | +-8 |
| `pintle_t` | 3 mm | est. — pintle strap thickness | +-1 |
| `plate_t` | 2 mm | est.: stand-in build plate that joins the two printed pieces into one solid (not part of the design) — stand-in plate thickness |  |
| `shell_overlap` | 2 mm | est.: the taper shell meets the seat plate just outside the scallop roots — taper top radius beyond the scallop roots | +-1 |
| `window_bottom` | 6 mm | est.: S7 Fig. 2, solid ring at the tip below the windows — window start above the tip | +-3 |
| `window_top_margin` | 8 mm | est.: solid band under the seat plate above the windows — solid band below the seat | +-3 |
| `tip_bore_wall` | 3 mm | est.: wall left inside the tip ring around the central drain — tip ring inner wall | +-1 |
| `kin_pin_r` | 35 mm | est.: kinematic bumps near the lobe tips — kinematic bump radius | +-3 |
| `kin_pin_h` | 2.5 mm | est. — kinematic bump height | +-1 |
| `retainer_lip_t` | 3 mm | est.: S7 Fig. 2 photo — retainer lip thickness | +-1 |
| `spoke_w` | 5 mm | est.: S7 Fig. 2 photo, cross of spokes inside the retainer ring — retainer spoke width | +-2 |
| `spoke_h` | 6 mm | est. — retainer spoke height | +-2 |
| `pintle_gap` | 12 mm | est.: S7 Fig. 2 photo, opening of the bent strap — pintle inner opening | +-4 |
| `piece_gap` | 12 mm | est.: spacing of the two pieces on the stand-in plate (layout only) — gap between the pieces |  |
| `plate_margin` | 4 mm | est.: stand-in plate margin (layout only) — stand-in plate margin |  |

## What the evidence pins down

- cog-shaped seat matching the fuel element: 79 mm tip to tip, 33.75 mm bore (S6, stated)
- fuel elements stack onto the bottom caps; the bottom taper seats in the tapered bottom reflector (S6, S7 Fig. 2)
- top retainer with a fuel-handling pintle at the top of the assembly (S7 sec. 2.1, Fig. 2 photo)
- printed 316L for the structures that hold the fuel (S4); Type 316 chosen for YHx compatibility (S7)

## Still guessed

- every cap dimension not tied to the fuel element
- how the caps fasten to the moderator tube
- the conical top pin and the top support plate (S6 Fig. 16) are not modeled; the "core lattice" of S4 has no public geometry and is not modeled
- **Plausible, not from evidence:** six-window conical taper with a 3 mm shell and fingers that continue the lobes
- **Plausible, not from evidence:** six 7 mm coolant openings under the lobes and three kinematic bumps on the seat
- **Plausible, not from evidence:** moderator-tube socket 20 mm deep in a 45 mm hub
- **Plausible, not from evidence:** top retainer ring with a cross of spokes and a bent-strap pintle
- **Plausible, not from evidence:** the 2 mm plate joining the two pieces is a stand-in build plate, not part of the design

## Model and FT-1

- Bounding box 139.0 × 87.0 × 52.5 mm, volume 85.1 cm³ (676.4 g in 316L by handbook density; 227.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.218x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.21 (up axis z, height 52.49 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.218 (up axis z, height 52.49 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.144 (up axis y, height 87.0 mm)
- Fine features: none flagged
- Full-size section that fits: the bottom taper cap alone at about 0.3x on D40 (79 mm across, 50 mm tall), or a full-size 35 mm core of its seat plate and hub, 15 mm tall, on D40

## Printing it on FT-1

Neither piece fits FT-1 whole at full size. Print the top retainer and pintle at about 0.35x on D40 (40 mm lip, 43 mm tall), or the bottom taper at about 0.3x; the windows and fingers of the taper are self-supporting when printed tip down, as drawn.
