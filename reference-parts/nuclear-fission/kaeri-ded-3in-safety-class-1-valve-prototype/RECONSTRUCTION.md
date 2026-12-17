# 3-inch nuclear safety class 1 valve (body, bonnet and cage) made by laser DED, prototype: reconstruction

Prototype pressure-boundary valve (body, bonnet, cage) for a nuclear safety class 1 line, made by laser DED at KAERI [S1][S2][S4]

Catalog row `kaeri-ded-3in-safety-class-1-valve-prototype` in [`../catalog.md`](../catalog.md). Process laser DED (powder, five-axis) plus CNC machining, material austenitic Cr-Ni stainless steel (grade not stated; 316L density used). **Fidelity D**: Two numbers are stated (body length 300 mm, body mass 30 kg) plus the nominal 3 in size and the three printed parts (body, bonnet, cage) (S1, S2). The paper's photos were not readable here, so the layout is a typical cage-guided globe valve sized to those numbers.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`kaeri-ded-3in-safety-class-1-valve-prototype.step`](kaeri-ded-3in-safety-class-1-valve-prototype.step), [`kaeri-ded-3in-safety-class-1-valve-prototype.stl`](kaeri-ded-3in-safety-class-1-valve-prototype.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive manufacture of 3 inch nuclear safety class 1 valve by laser directed energy deposition (J. Nucl. Mater. 547, 152812)](https://doi.org/10.1016/j.jnucmat.2021.152812) (Korea Atomic Energy Research Institute and Seoul National University, Journal of Nuclear Materials, 2021-01-22) | copyrighted, cited only | abstract: 30 kg body, 300 mm length, internal flow path, L-DED five-axis plus CNC, tests; photos of the valve and printed parts (open access; full text blocked to the fetcher); Crossref lists the version of record as CC BY-NC-ND 4.0 |
| S2 | [Korean researchers 3D print highly resistant large format nuclear safety valve](https://3dprintingindustry.com/news/korean-researchers-3d-print-highly-resistant-large-format-nuclear-safety-valve-183362/) (3D Printing Industry, 2021-01-28) | copyrighted, cited only | three printed parts (body, bonnet, cage), 300 mm and 30 kg, HIP at 1100 C, photo captions |
| S3 | [A Review of the Latest Developments in the Field of Additive Manufacturing Techniques for Nuclear Reactors](https://doi.org/10.3390/cryst12070918) (Nuclear Power Institute of China, Crystals 12(7) 918, 2022-06-28) | CC BY 4.0 | fatigue limit ~202.6 MPa at 10^7 cycles for the KAERI L-DED valve material |
| S4 | [NRC Activities in Advanced Manufacturing Technologies (LWRS Spring Meeting)](https://lwrs.inl.gov/content/uploads/11/2025/04/17_AMT-NRC.pdf) (US NRC Office of Nuclear Reactor Regulation, 2025-04-29) | US-gov public domain | slide 6: 'L-DED fabrication of a 3" class 1 valve - Korea' listed among international developments, with a photo of the valve |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

The paper's abstract states a 3 in valve whose DED body is 300 mm long and weighs 30 kg, with an internal flow path (S1); the press summary names the three printed parts, body, bonnet and cage (S2), so the valve is drawn as a cage-guided globe valve. The body is a 200 mm sphere with NPS 3 butt-weld hubs to the 300 mm length, a 150 mm neck and a 210 mm flange, its joint face 200 mm above the bottom. Inside, the 66 mm inlet bore drops through a gallery into a chamber under a 20 mm seat deck, rises through a 60 mm seat port into the 100 mm cage bore, and leaves through a gallery into the outlet bore. The cage (four windows) stands on the deck and the bonnet (spigot, plate, stem boss) clamps it; both are fused to the body at their contact faces in this model. build.py prints the body mass (~30 kg target) and the bonnet and cage masses.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `valve_body_length` | 300 mm | S1 abstract (stated) — valve body length | +-5 |
| `valve_body_mass` | 30 kg | S1 abstract (stated) — valve body mass | +-1 |
| `nominal_pipe_size` | 76.2 mm | S1 (stated 3 inch) — nominal pipe size | nominal |
| `flow_bore_diameter` | 66 mm | est.: NPS 3 schedule 160 bore ~66.6 mm for a class 1 primary line — flow bore diameter | +-10 |
| `body_height` | 200 mm | est.: typical NPS 3 globe valve body proportions and 30 kg mass — body height (to bonnet flange) | +-50 |
| `end_od` | 88.9 mm | est.: NPS 3 pipe OD at butt-weld ends (end type not stated) — end hub outer diameter | +-10 |
| `globe_d` | 200 mm | est.: spherical center body that encloses the chambers with ~15 mm walls; with the neck and flange it gives a ~30 kg body — center (globe) body diameter | +-30 |
| `neck_od` | 150 mm | est.: neck between the globe and the body flange — body neck outer diameter | +-20 |
| `flange_od` | 210 mm | est.: body-bonnet flange — body and bonnet flange diameter | +-25 |
| `flange_t` | 30 mm | est.: body flange thickness — body flange thickness | +-8 |
| `upper_bore` | 100 mm | est.: trim bore that takes the cage, about 1.5 x the flow bore — upper chamber (cage) bore | +-15 |
| `seat_port` | 60 mm | est.: seat port about 0.9 x the flow bore — seat port diameter | +-8 |
| `deck_t` | 20 mm | est.: seat deck (bridge) thickness — seat deck thickness | +-6 |
| `lower_chamber_d` | 100 mm | est.: inlet chamber under the seat deck — lower (inlet) chamber diameter | +-20 |
| `lower_chamber_depth` | 45 mm | est.: inlet chamber depth below the deck — lower chamber depth | +-15 |
| `cage_id` | 76 mm | est.: cage bore that guides the plug, a little above the seat port — cage inner diameter | +-8 |
| `cage_window_w` | 28 mm | est.: four flow windows in the cage — cage window width | +-8 |
| `cage_window_h` | 30 mm | est.: window height, level with the outlet gallery — cage window height | +-10 |
| `bonnet_t` | 35 mm | est.: bonnet plate thickness — bonnet thickness | +-10 |
| `spigot_h` | 20 mm | est.: bonnet spigot that enters the body bore and clamps the cage — bonnet spigot height | +-8 |
| `stem_boss_d` | 70 mm | est.: stem/packing boss on the bonnet — stem boss diameter | +-15 |
| `stem_boss_h` | 60 mm | est.: stem boss height — stem boss height | +-20 |
| `stem_bore` | 30 mm | est.: stem and packing bore — stem bore | +-8 |
| `bolt_n` | 8 count | est.: body-bonnet studs — body-bonnet bolt count | +-4 |
| `bolt_hole` | 22 mm | est.: clearance for M20 studs — body-bonnet bolt hole | +-4 |
| `bolt_pcd` | 175 mm | est.: bolt circle between the upper bore and the flange rim — body-bonnet bolt circle | +-15 |

## What the evidence pins down

- 3 in nominal size, nuclear safety class 1 (S1)
- body 300 mm long and 30 kg (S1 abstract)
- three printed parts: body, bonnet and cage, so a cage-guided globe-type valve (S2)
- laser DED with five-axis motion, then CNC machining and HIP at 1100 C (S1, S2)

## Still guessed

- every internal dimension and the wall thicknesses
- end connections, bonnet joint and bolting
- stainless grade
- **Plausible, not from evidence:** cage-guided globe layout: S-shaped path from the inlet bore down under a seat deck, up through the seat port and cage, and out at the top of the outlet
- **Plausible, not from evidence:** spherical 200 mm center body, 210 mm body-bonnet flange with eight M20 studs, 100 mm cage bore, 60 mm seat port
- **Plausible, not from evidence:** bonnet and cage modeled in place and fused to the body at their contact faces (they are separate printed parts)
- **Plausible, not from evidence:** butt-weld NPS 3 ends (end type not stated)

## Model and FT-1

- Bounding box 300.0 × 209.9 × 295.0 mm, volume 5404.3 cm³ (42964.6 g in austenitic Cr-Ni stainless steel (grade not stated; 316L density used) by handbook density; 14429.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0715x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0524 (up axis y, height 209.93 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0715 (up axis y, height 209.93 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.062 (up axis y, height 209.93 mm)
- Fine features: none flagged
- Full-size section that fits: an 11 mm slab through the seat deck and seat port, trimmed to 108 x 47 mm, on the T3 plate; or the cage alone at 0.4x on D40

## Printing it on FT-1

The valve is about 300 x 210 x 300 mm, so FT-1 takes it only as a ~0.05x shape model. The DED-specific features are the thick pressure walls and the internal S-path; a full-size slab through the seat deck shows the deck, port and chamber walls, printed flat on T3.
