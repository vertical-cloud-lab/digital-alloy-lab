# Top and bottom flow plates of the VVER-440 fuel assembly, LPBF 316L (Westinghouse, NOVA E fuel; serial production): reconstruction

End plates of a VVER-440 fuel assembly: the bottom flow plate passes the inlet coolant through its perforated lattice under the rod bundle and takes the higher accident loads (S2); the top flow plate lets the coolant out and holds the rods down if they try to lift in an accident (S4).

Catalog row `westinghouse-am-flow-plates-vver-440-nova-e` in [`../catalog.md`](../catalog.md). Process LPBF (est.; process not stated); Westinghouse prints 316L on an EOS M 290 (S4); solution heat treated (S2), material 316L. **Fidelity C**: Both plates are scaled from the stated 12.2 mm rod pitch (S5) in the maker's photo (S1) and the CAD views of S2 Figure 5. In plane: the bottom plate's 127 holes sit on the rod lattice and its hole, boss, rim and slot sizes are measured in pitches; the top plate's six rings sit at the 10.57 mm rod-ring spacing and its rib, spoke, boss and pin sizes are measured against it. Heights are scaled too, from the S2 side view (bottom plate 32.5 mm, plate 16 mm, slots 17.7 mm) and from the tilted S2 iso view (top plate ribs 5 mm, pins 28 mm). Still estimated: the depth of the bottom plate's face sheet, the flow-hole size and the web layout between the underside tubes (simplified), and the hub; uncertainties are 10-30 % on the small sizes.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`westinghouse-am-flow-plates-vver-440-nova-e.step`](westinghouse-am-flow-plates-vver-440-nova-e.step), [`westinghouse-am-flow-plates-vver-440-nova-e.stl`](westinghouse-am-flow-plates-vver-440-nova-e.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Westinghouse Produces 1,000th Additive Manufacturing Component for VVER-440 Fuel](https://info.westinghousenuclear.com/news/westinghouse-produces-1000-additive-manufacturing-component-for-vver-440-fuel) (Westinghouse Electric Company, 2024-03-20) | copyrighted, cited only | 1,000th AM fuel flow plate; serial production; photo of both printed plates (left: bottom plate seen from its skirt side; right: top plate), measured against the rod pitch |
| S2 | [A New VVER-440 Fuel Design for Energy Security in the European Union and Ukraine (WNE 2025 innovation award entry)](https://www.world-nuclear-exhibition.com/content/dam/sitebuilder/ref/wne/wne-2025/innovation-awards/pdf%20westinghouse.pdf.coredownload.604555296.pdf) (Westinghouse Electric Sweden AB, 2025) | copyrighted, cited only | NOVA E-5 data (3.2 m, 214 kg, 126 rods, 8 grids); section 'Additively Manufactured Top- and Bottom Flow Plates' (>1,500 made, safety related, AM removes welding steps); Figure 5 (page 3): CAD of both plates labeled 'Top Flow Plate: 7 components machined and welded -> 1 AM-printed component' and 'Bottom Flow Plate, NOVA E-5/E-6: 2 components -> 1 AM-printed component; support rim thickness increased, height reduced; bypass holes moved to bottom nozzle', with a side view and isometric views measured here |
| S3 | [TopFuel 2018 paper A0205 (Loviisa VVER-440 fuel)](https://old.euronuclear.org/events/topfuel/topfuel2018/fullpapers/TopFuel2018-A0205-fullpaper.pdf) (European Nuclear Society TopFuel 2018, 2018) | copyrighted, cited only | NOT OPENED (server refused); search summary: GEN-II VVER-440 assembly 126 rods, rod pitch 12.3 mm |
| S4 | [Additive Manufacturing at Westinghouse (2023 NRC Workshop on AMTs for Nuclear Applications), ADAMS ML23324A243](https://www.nrc.gov/docs/ML2332/ML23324A243.pdf) (Westinghouse Electric Company / US NRC, 2023-10) | copyrighted, cited only | EOS M 290 (250 x 250 x 325 mm build volume; 718, 316L, 304, 17-4PH, MS-1); TPD installed Byron 1 March 2020, outage 25 inspection, removal expected after Cycle 27; StrongHold AM thresholds; VVER-440 AM top flow plate; AM PWR bottom nozzle (Spire) tests |
| S5 | [EP 2428964 A1, Working cassette for a nuclear reactor (VVER-440 type, background section)](https://patents.google.com/patent/EP2428964A1/en) (Novosibirsk Chemical Concentrates Plant, Mashinostroitelny Zavod and TVEL (applicants), 2012-03-14) | copyrighted, cited only | background: standard VVER-440 cassette of 126 rods, 9.1 mm OD, triangular step 12.2 mm, eleven honeycomb spacers; an embodiment uses a 145.5 mm turn-key (across-flats) size |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Both plates were measured in the Westinghouse photo (S1, two printed plates, not committed) and in the CAD views of S2 Figure 5 (page 3), each scaled from the 12.2 mm rod pitch (S5). S2 Figure 5 settles which plate is which. Bottom plate: hole centers fit the rod lattice (13 rows in the photo; the iso view's corner-to-corner row has 6 cells, the hub and 6 cells at 21.0 px per pitch). Hole and boss diameters are ratios of the local pitch along and across the rows. The S2 side view gives its own scale from the rim slots, whose centers sit 15.7 and 79.4 px from each face center (0.5 and 2.5 pitches); that scale gives the face length (across flats 137 mm), the height (32.5 mm), the plate thickness (16 mm, where the see-through window at the foot of each slot starts), the slot size and the small holes. Top plate: the photo's 12 evenly spaced rib crossings set the 10.57 mm ring spacing; rib width, spoke width, boss and pin are ratios of it, and the rib depth and pin length come from the S2 iso view, whose 51 deg tilt follows from the ring spacing it shows. "7 components into 1" (S2) is one plate and six pins.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `fuel_rod_count` | 126 count | S2 (stated) — fuel rod count: 6 rings around the central tube (6+12+18+24+30+36 = 126) | +-0 |
| `fuel_assembly_length` | 3200 mm | S2 (3.2 m, stated) — fuel assembly length (context) | +-50 |
| `rod_pitch_triangular` | 12.2 mm | S5 (12.2 mm step, stated for the standard VVER-440 cassette; S3 summary says 12.3 mm) — rod pitch (triangular); the scale for every in-plane size below | +-0.1 |
| `fuel_rod_od` | 9.1 mm | S5 (stated) — fuel rod OD (context) | +-0.05 |
| `bp_lattice_positions` | 127 count | S2 Fig. 5 iso view: the corner-to-corner row has 6 cells, the hub and 6 cells; S1 photo: 13 hole rows between the flats — bottom plate: 126 rod holes plus the center (central tube) on the rod lattice | +-0 |
| `bp_across_flats` | 137 mm | S2 Fig. 5 side view: one face is 6.55 pitches long (207 px at 31.7 px per pitch); iso view gives 134-137 mm (corner-to-corner 12.7-12.9 pitches) — bottom plate across flats | +-3 |
| `bp_height` | 32.5 mm | S2 Fig. 5 side view: 84.5 px = 2.66 pitches — bottom plate overall height (top face to the free edge of the support rim) | +-2 |
| `bp_plate_t` | 16 mm | S2 Fig. 5 side view: the see-through window at the foot of each rim slot starts 41.5 px (1.31 pitches) below the top — perforated plate thickness (top face to the underside) | +-2 |
| `bp_face_t` | 6 mm | est.: S2 Fig. 5 shows round cells on the top face; the S1 photo shows separate tubes on the underside; depth of the change not visible — solid face sheet under the top face (the rest of the plate thickness is tubes) | +-3 |
| `bp_wall_t` | 2.6 mm | S1 photo: the outer hole row sits about 0.2 pitch (2.5 mm) inside the rim inner face; with bp_across_flats — support rim (skirt) wall thickness | +-1 |
| `bp_bore_d` | 5.5 mm | S1 photo, left plate: hole 0.42-0.48 of the 12.2 mm pitch (S5), measured along and across the rows — rod-position hole | +-0.6 |
| `bp_boss_od` | 9.4 mm | S1 photo, left plate: ring boss 0.70-0.85 of the 12.2 mm pitch (S5) — tube (ring boss) OD on the underside | +-0.9 |
| `bp_flow_d` | 5.6 mm | est.: S2 Fig. 5 top face shows round cells between the rod holes about as large as the rod holes; one cell per lattice triangle, ligaments about 1.5 mm — flow hole at each lattice triangle center (210; none in the six triangles around the center) | +-1 |
| `bp_center_d` | 8.4 mm | S2 Fig. 5 iso view: center hole 0.69 of the pitch (14.5 px at 21.0 px per pitch) — central hole through the face | +-1.5 |
| `bp_center_cbore_d` | 13.8 mm | S1 photo, left plate: center counterbore 1.13 of the pitch on the underside — central counterbore from the underside, through the tube layer | +-1.5 |
| `bp_hub_od` | 17 mm | est.: solid hub around the counterbore, merging with the six inner tubes (S1 photo shows a solid area there) — hub OD in the tube layer | +-3 |
| `bp_slot_w` | 3.4 mm | S2 Fig. 5 side view: 8.5-9 px = 0.27 of the pitch — rim slot width (24 slots, 4 per face at 0.5 and 2.5 pitches from the face center) | +-0.5 |
| `bp_slot_len` | 17.7 mm | S2 Fig. 5 side view: 46 px = 1.45 pitches from the top edge, round end — rim slot length from the top face | +-1.5 |
| `bp_vent_d` | 3.1 mm | S2 Fig. 5 side view: 8 px = 0.25 of the pitch; S1 photo shows three per face near the free edge — small rim hole (18, 3 per face at the face center and +-30 mm) | +-0.5 |
| `bp_vent_z` | 3.1 mm | S2 Fig. 5 side view: center 8 px above the free edge — small rim hole height above the free edge | +-0.6 |
| `bp_vent_off` | 30 mm | S2 Fig. 5 side view: 78 px = 2.46 pitches from the face center — offset of the outer small rim holes along a face | +-1.5 |
| `tp_n_rings` | 6 count | S1 photo and S2 Fig. 5: six concentric hexagonal rings, evenly spaced (12 rib spacings of 32.8 px across the photo); open hexagon inside ring 1 — concentric hexagonal rings | +-0 |
| `tp_ring_spacing` | 10.57 mm | pitch x sqrt(3)/2 (S5): one ring over each rod ring, as the even photo spacing implies — flat-to-flat spacing of the rings; ring 6 centerline is 126.8 mm across flats | +-0.1 |
| `tp_rib_w` | 1.5 mm | S1 photo: front face 0.12-0.17 of the 10.57 mm ring spacing; S2 Fig. 5 iso: about 0.14 — ring rib width | +-0.4 |
| `tp_rib_h` | 5 mm | S2 Fig. 5 iso view: rib side face 5.5 px at 1.09 px/mm in depth (view tilt 51 deg, from the ring spacing); S1 photo gives about 6 mm — rib, spoke and corner boss height | +-1.5 |
| `tp_spoke_w` | 2 mm | S1 photo: the horizontal spoke is about 0.5 mm (1.5 px) wider than the ribs — radial spoke width (six spokes from the ring 1 corners to the corner bosses) | +-0.5 |
| `tp_boss_d` | 9 mm | S1 photo: corner boss 0.82-0.93 of the ring spacing; S2 Fig. 5 iso: 7.5-9.8 mm — corner boss diameter (at the ring 6 corners, 73.2 mm from the center) | +-1 |
| `tp_pin_d` | 5 mm | S2 Fig. 5 iso view: 9 px at 21.6 px per pitch (0.41 pitch); S1 photo 4.3-5.1 mm — corner pin diameter | +-0.7 |
| `tp_pin_len` | 28 mm | S2 Fig. 5 iso view: about 28 px at 1.09 px/mm in depth; S1 photo about 30 mm from the plate turned about 25 deg — corner pin length below the plate (pins on one side, as in S2 Fig. 5) | +-5 |
| `layout_gap` | 12 mm | est.: modeling layout only, the two plates side by side — gap between the plates in this model | +-0 |

## What the evidence pins down

- VVER-440 hexagonal assembly with 126 rods in six rings around a central tube on a 12.2 mm triangular pitch (S2, S5)
- which plate is which: S2 Figure 5 labels the spider-web plate "Top Flow Plate" (7 machined and welded pieces -> 1 printed) and the perforated plate with a slotted support rim "Bottom Flow Plate" (2 pieces -> 1 printed; rim thicker, height reduced, bypass holes moved to the bottom nozzle)
- bottom plate: 126 rod holes plus a counterbored center on the rod lattice (13 rows; 6 + hub + 6 across the corners), tubes on the underside, a rim with 4 top slots and 3 small holes per face (S1, S2 Fig. 5)
- top plate: six evenly spaced hexagonal rings, an open center, six spokes to round corner bosses, and one pin per corner on one side, printed as one piece (S1, S2 Fig. 5, S4)
- safety related, serial production since 2023, over 1,500 flow plates made (S1, S2, S4)

## Still guessed

- bottom plate face-sheet depth (+-3 mm), flow-hole size (+-1 mm), hub, and the web layout between the tubes
- across flats of the bottom plate (+-3 mm) and all heights (+-1.5 to 5 mm)
- small sizes measured in a 1250 px photo and a 300 dpi figure: ribs 1.5 +-0.4 mm, holes and bosses +-0.6 to 1 mm
- **Plausible, not from evidence:** bottom plate drawn as two layers: a 6 mm face sheet with round flow holes at all 210 lattice triangle centers, over free-standing tubes; the real part joins the tubes with curved webs around three-lobed openings (S1) whose layout could not be resolved
- **Plausible, not from evidence:** flow holes run through the tube layer and nick each tube about 0.5 mm (modeling artifact)
- **Plausible, not from evidence:** no corner rounds, top-edge chamfer or fillets (S2 side view suggests a small top chamfer and rounded rim corners)
- **Plausible, not from evidence:** top plate ribs, spokes and bosses share one height; pins have a 0.5 mm tip chamfer
- **Plausible, not from evidence:** the two plates are laid side by side for the model; in the assembly they sit at the two ends of the 3.2 m bundle

## Model and FT-1

- Bounding box 325.6 × 137.0 × 33.0 mm, volume 143.7 cm³ (1142.7 g in 316L by handbook density; 383.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.332x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.332 (up axis z, height 33.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.11 (up axis z, height 33.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0639 (up axis z, height 33.0 mm)
- Fine features: none flagged
- Full-size section that fits: bottom plate: a 100 x 45 mm strip through the hub (8 rod holes, flow holes, tubes), cut 11 mm tall (face sheet plus 5 mm of tubes) for T3; top plate: one corner with its boss and 10 mm of pin (about 30 x 25 x 15 mm) on D40

## Printing it on FT-1

Neither plate fits FT-1 at full size (bottom about 137 mm across flats, top about 155 mm over the corner bosses). The useful full-size pieces are a strip of the bottom plate (about 1.5 mm ligaments between 5.5 mm holes, with the tubes below) and a top-plate corner with its integral pin, which is what removed the welds (S2, S4). Print the bottom plate strip face down; the 1.5 x 5 mm top-plate ribs print upright without support.
