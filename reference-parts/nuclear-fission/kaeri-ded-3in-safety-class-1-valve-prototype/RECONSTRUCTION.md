# 3-inch nuclear safety class 1 valve (body, bonnet and cage) made by laser DED, prototype: reconstruction

Prototype pressure-boundary valve (body, bonnet, cage) for a nuclear safety class 1 line, made by laser DED at KAERI [S1][S2][S4]

Catalog row `kaeri-ded-3in-safety-class-1-valve-prototype` in [`../catalog.md`](../catalog.md). Process laser DED (powder, five-axis) plus CNC machining, material 316L. **Fidelity C**: The body's outside is scaled from the paper's side photo of the printed body (S1 Fig. 9, seen as reproduced in S2) using the stated 300 mm body length (S1); the NPS 3 ends then measure 91.7 mm against the 88.9 mm pipe OD, a 3% check. The photo is a single side view, so the plan shape (round neck and bowl) and everything inside (bores, chambers, cage and bonnet) are estimated. The model body comes to 25.4 kg against the stated 30 kg (15% low) and the three model parts to 28.5 kg (S2 gives 30 kg as the total), so the real body is likely fuller in plan or thicker inside than drawn.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`kaeri-ded-3in-safety-class-1-valve-prototype.step`](kaeri-ded-3in-safety-class-1-valve-prototype.step), [`kaeri-ded-3in-safety-class-1-valve-prototype.stl`](kaeri-ded-3in-safety-class-1-valve-prototype.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive manufacture of 3 inch nuclear safety class 1 valve by laser directed energy deposition (J. Nucl. Mater. 547, 152812)](https://doi.org/10.1016/j.jnucmat.2021.152812) (Korea Atomic Energy Research Institute and Seoul National University, Journal of Nuclear Materials, 2021-01-22) | CC BY-NC-ND 4.0 (cited only) | abstract: 30 kg body, 300 mm length, internal flow path, L-DED five-axis plus CNC, tests; Fig. 9, the photo of the printed body (seen as reproduced in S2; the full text was blocked to the fetcher); Crossref lists the version of record as CC BY-NC-ND 4.0 |
| S2 | [Korean researchers 3D print highly resistant large format nuclear safety valve](https://3dprintingindustry.com/news/korean-researchers-3d-print-highly-resistant-large-format-nuclear-safety-valve-183362/) (3D Printing Industry, 2021-01-28) | copyrighted, cited only | three printed parts (body, bonnet, cage), 300 mm and 30 kg, HIP at 1100 C; reproduces S1 Fig. 9 (file 1-s2.0-S0022311521000350-gr9_lrg.jpg, 1387 x 1243 px): the body marked 2500 / 3 / UNS S31603, welded to test caps, used here for scaling |
| S3 | [A Review of the Latest Developments in the Field of Additive Manufacturing Techniques for Nuclear Reactors](https://doi.org/10.3390/cryst12070918) (Nuclear Power Institute of China, Crystals 12(7) 918, 2022-06-28) | CC BY 4.0 | fatigue limit ~202.6 MPa at 10^7 cycles for the KAERI L-DED valve material |
| S4 | [NRC Activities in Advanced Manufacturing Technologies (LWRS Spring Meeting)](https://lwrs.inl.gov/content/uploads/11/2025/04/17_AMT-NRC.pdf) (US NRC Office of Nuclear Reactor Regulation, 2025-04-29) | US-gov public domain | slide 6: 'L-DED fabrication of a 3" class 1 valve - Korea' listed among international developments, linked to S1 (the slide's photo is of a facility visit, not the valve) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

The paper's Fig. 9 (reproduced in S2) is a side photo of the printed body, butt-welded to two test end caps, with "2500 / 3 / UNS S31603" on the neck. The stated 300 mm body length (S1) spans the 1145 px between the weld-bead centers, 0.262 mm/px; at that scale the ends measure 91.7 mm, 3% over the 88.9 mm NPS 3 OD used here. The outside is built from the scaled outline: a 155 mm neck with a 12 mm rounded rim, 139 mm above the end centerline and 5.5 mm toward the outlet; a 118 mm bowl 10 mm toward the inlet whose crowned bottom (120 mm crown, fit to three points of the outline) reaches 79 mm below the centerline; an inlet lofted through circles that drop to 14 mm below the centerline and grow to 98 mm where it meets the bowl; and an outlet that rises 12-14 mm and grows to 110-113 mm where it meets the neck. Inside (est.), a 58.4 mm bore runs down into a chamber under a 20 mm seat deck, up through a 52 mm port into an 85 mm bonnet bore, and out through the outlet bore; a four-window cage stands on the deck under a pressure-seal bonnet plug flush with the rim. build.py prints the masses: body 25.4 kg against the stated 30 kg, cage 1.4 kg, bonnet 1.7 kg.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `valve_body_length` | 300 mm | S1 abstract (stated); spans the 1145 px between the weld-bead centers in S1 Fig. 9 (via S2) — valve body length, end to end | +-5 |
| `valve_body_mass` | 30 kg | S1 abstract (stated) — valve body mass (checked against the model below) | +-1 |
| `pressure_class` | 2500 class | marked "2500" on the body in S1 Fig. 9 (via S2) — ASME pressure class | stated |
| `end_od` | 88.9 mm | NPS 3 pipe OD (ASME B36.10M) for the "3" marked on the body (S1 Fig. 9 via S2); the ends scale to 91.7 mm (350 px), 3% high — butt-weld end OD | +-3 |
| `neck_od` | 155 mm | scaled: 592 px across the neck in S1 Fig. 9 (via S2) — neck (bonnet boss) OD | +-8 |
| `neck_top` | 139 mm | scaled: top rim 532 px above the end centerline — neck top above the end centerline | +-7 |
| `neck_x` | 5.5 mm | scaled: neck axis 22 px from the body center, toward the outlet — neck axis offset along the run | +-4 |
| `neck_round` | 12 mm | scaled: top-rim corner about 45 px — top rim round | +-4 |
| `bowl_x` | -10 mm | scaled: lowest point of the bowl about 40 px from the body center, toward the inlet — bowl axis offset along the run | +-6 |
| `bowl_r` | 59 mm | scaled: vertical right wall of the bowl at x_px 870-875, 59 mm from the bowl axis; drawn round in plan (est.) — bowl radius | +-6 |
| `bowl_bottom` | 79 mm | scaled: bowl bottom 302 px below the end centerline — bowl bottom below the end centerline | +-5 |
| `bowl_crown_r` | 120 mm | fit to the bottom outline in S1 Fig. 9: -76 mm at x=+18, -72 at x=+31, -71 at x=-61 — bowl bottom crown radius | +-25 |
| `bowl_knuckle_r` | 12 mm | scaled: corner between the bowl wall and bottom — bowl knuckle radius | +-5 |
| `inlet_h_100` | 97 mm | scaled: inlet silhouette 370 px tall at x=-100 mm, center 4.5 mm below the end centerline — inlet height at x=-100 | +-5 |
| `inlet_h_74` | 98 mm | scaled: inlet silhouette 375 px tall at x=-74 mm, center 14 mm below the end centerline — inlet height at x=-74 | +-5 |
| `outlet_h_96` | 99.6 mm | scaled: outlet silhouette 380 px tall at x=+96 mm, center 4 mm above the end centerline — outlet height at x=+96 | +-5 |
| `outlet_h_70` | 110 mm | scaled: outlet silhouette 420 px tall at x=+70 mm, center 12 mm above the end centerline — outlet height at x=+70 | +-6 |
| `flow_bore_diameter` | 58.4 mm | est.: NPS 3 Schedule XXS bore (15.2 mm wall) at the weld ends, for Class 2500; not visible in the photo — flow bore diameter | +-8 |
| `bonnet_bore` | 85 mm | est.: bore for a pressure-seal bonnet and the cage (no bonnet flange or studs show on the neck); 35 mm walls on the 155 mm neck for Class 2500 — bonnet and cage bore | +-10 |
| `seat_port` | 52 mm | est.: seat port about 0.9 x the flow bore — seat port diameter | +-8 |
| `deck_z` | 10 mm | est.: seat deck 20 mm thick, centered on the end centerline — seat deck half thickness | +-6 |
| `lower_chamber_r` | 34 mm | est.: inlet chamber under the deck, leaving ~25 mm side and ~24 mm bottom walls in the bowl — lower chamber radius | +-8 |
| `cage_id` | 62 mm | est.: cage bore that guides the plug, a little above the seat port — cage inner diameter | +-8 |
| `cage_window_h` | 35 mm | est.: window height, level with the outlet bore — cage window height | +-10 |
| `bonnet_h` | 44 mm | est.: pressure-seal bonnet plug, flush with the neck top (nothing stands above the rim in the photo) — bonnet plug height | +-10 |
| `stem_bore` | 30 mm | est.: stem and packing bore — stem bore | +-8 |

## What the evidence pins down

- 3 in nominal size, nuclear safety class 1 (S1); "2500 / 3 / UNS S31603" and a flow arrow on the body, so Class 2500, NPS 3, 316L (S1 Fig. 9 via S2)
- body 300 mm long and 30 kg (S1 abstract)
- three printed parts: body, bonnet and cage (S2)
- outside shape from the side photo: 155 mm neck rising 139 mm above the end centerline, a bowl 118 mm across with a crowned bottom 79 mm below it, an inlet that drops into the bowl and an outlet that rises into the neck (S1 Fig. 9 via S2)
- laser DED with five-axis motion, then CNC machining; HIP at 1100 C studied (S1, S2)

## Still guessed

- plan shape (depth) of the neck, bowl and pipe transitions
- every internal dimension
- bonnet joint and trim
- **Plausible, not from evidence:** round neck and bowl in plan (only the side view is published)
- **Plausible, not from evidence:** internal path: inlet bore down into a chamber under a 20 mm seat deck, 52 mm seat port, 85 mm bonnet and cage bore, outlet bore from the upper chamber
- **Plausible, not from evidence:** pressure-seal bonnet plug flush with the rim, and a four-window cage on the deck (the photo shows no bonnet flange or studs); cage and bonnet fused to the body in this model
- **Plausible, not from evidence:** NPS 3 Schedule XXS bore at the weld ends

## Model and FT-1

- Bounding box 300.0 × 155.0 × 218.0 mm, volume 3581.6 cm³ (28473.8 g in 316L by handbook density; 9562.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0968x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.071 (up axis y, height 154.95 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0968 (up axis y, height 154.95 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0665 (up axis z, height 218.0 mm)
- Fine features: none flagged
- Full-size section that fits: an 11 mm slab through the seat deck and seat port, 107 x 46 mm, on the T3 plate (estimated interior only; the cut print piece is the body at 0.21x)

## Printing it on FT-1

The body is about 300 x 155 x 218 mm, so FT-1 takes it whole only as a ~0.1x shape model. The useful print is the body at 0.21x as the slab behind its axis plane (63 x 46 x 11 mm on T3): its cut face shows the S-shaped flow path and the thick Class 2500 walls inside the scaled outline. A full-size piece would test only the estimated interior.
