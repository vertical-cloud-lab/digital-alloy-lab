# Windowless (open-aperture) gravity flow cell for molten salt: AM 316L reservoir and 6 in flow-cell tube with opposing open apertures: reconstruction

Reservoir and open-aperture flow cell of a molten salt sampling loop: salt drains by gravity past holes in the tube wall, giving optical instruments a windowless view of the flowing salt for safeguards monitoring of pyroprocessing facilities and molten salt reactors [S1]

Catalog row `anl-am-316l-windowless-optical-salt-flow-cell` in [`../catalog.md`](../catalog.md). Process metal AM (process not stated) plus machining; drilled 3/8 in tube, material 316L. **Fidelity B**: The report states the reservoir's 4.5 in ID and 600 mL capacity, the flow cell's 6 in length, 0.319 in ID and 0.028 in wall, the 1/16 in and 3/16 in aperture sizes and the 2.5 in head of a 250 mL charge (S1 Sec. 2, Fig. 4 caption), which fix the reservoir bore and depth, the whole flow cell and the tube slope. The reservoir's wall, height and drain neck are scaled from the Fig. 4 photo against the 4.5 in ID (C-level), and the floor cone, ribs and aperture position are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`anl-am-316l-windowless-optical-salt-flow-cell.step`](anl-am-316l-windowless-optical-salt-flow-cell.step), [`anl-am-316l-windowless-optical-salt-flow-cell.stl`](anl-am-316l-windowless-optical-salt-flow-cell.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Windowless Optical Cell Flow System (ANL-22/11, milestone M3FT-21AN040105013; an inner page reads ANL-21/11)](https://doi.org/10.2172/2583371) (Argonne National Laboratory, Chemical and Fuel Cycle Technologies Division, for the DOE-NE MPACT campaign, 2022-01) | US-gov public domain | Sec. 2 text dimensions (reservoir ID, flow-cell length, ID and wall, aperture sizes, head, charge, run count); Fig. 2 tube-with-orifice sketch; Fig. 3 operating schematic; Fig. 4 left photo of the batch-operation cell (600 mL reservoir, 4.8 mm aperture), Fig. 4 right recirculating system; Fig. 5 aperture stills; Sec. 3 results |
| S2 | [Flow cell sample generator (US 2021/0172853 A1; granted as US 11,415,502 B2)](https://patents.google.com/patent/US20210172853A1/en) (UChicago Argonne, LLC (Argonne National Laboratory), 2021-06-10) | US patent (public domain drawings) | gravity flow cell conduit with a sample-ejection orifice and a gas-injection orifice (Fig. 7A-7D); the earlier sample-generator use of the flow cell |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

The report gives the reservoir's 4.5 in ID and 600 mL capacity, the flow cell's length, ID and wall, the two aperture sizes and the 2.5 in head of a 250 mL charge; its Fig. 4 photo shows the thick-walled printed reservoir with ribs inside and a neck below, and the tube running down to a compression nut and elbow. The reservoir is a revolved profile: a 10 mm wall (photo), a 10 deg coned floor (assumed) and a straight bore whose depth is solved so the cup holds 600 mL to the rim; the 71 mm outer height from the photo then sets the floor thickness. Six triangular ribs sit on the floor. The 3/8 in x 0.028 in tube leaves a 25.4 mm neck through a bored junction; its slope is solved so the tube end sits 2.5 in below the surface of a 250 mL charge (about 7 deg). The 1/16 in and 3/16 in apertures are drilled on one horizontal axis, each through one wall. Fittings are left out.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `reservoir_inner_diameter` | 114.3 mm | S1 Sec. 2 p. 4 (stated 4.5 in) — reservoir inner diameter | +-0.5 |
| `reservoir_capacity` | 600 mL | S1 Fig. 4 caption (stated) — reservoir capacity (taken as the volume up to the rim) | +-50 |
| `flow_cell_length` | 152.4 mm | S1 Sec. 2 p. 4 (stated 6 in) — flow cell length (modeled as the tube length outside the drain neck) | +-2 |
| `flow_cell_inner_diameter` | 8.103 mm | S1 Sec. 2 p. 4 (stated 0.319 in) — flow cell inner diameter; also used for the drain bore through the floor and neck (est.) | +-0.05 |
| `flow_cell_wall_thickness` | 0.711 mm | S1 Sec. 2 p. 4 (stated 0.028 in) — flow cell wall thickness | +-0.05 |
| `flow_cell_outer_diameter` | 9.525 mm | est.: stated ID plus two stated walls (0.319 + 2 x 0.028 = 0.375 in, a standard 3/8 in tube) — flow cell outer diameter | +-0.05 |
| `small_aperture_diameter` | 1.587 mm | S1 Sec. 2 p. 4 (stated 1/16 in, drilled) — small aperture diameter | +-0.05 |
| `large_aperture_diameter` | 4.762 mm | S1 Sec. 2 p. 4 (stated 3/16 in, drilled); S1 Fig. 4 caption 4.8 mm — large aperture diameter | +-0.05 |
| `salt_charge_per_batch_run` | 250 mL | S1 Sec. 2 p. 5 (stated) — salt charge per batch run |  |
| `fluid_head_salt_surface_to_flow_cell_out` | 63.5 mm | S1 Sec. 2 p. 5 (stated 2.5 in with the 250 mL charge) — fluid head, salt surface to flow-cell outlet (outlet taken as the tube end on its axis; the elbow is not modeled) | +-3 |
| `reservoir_wall_thickness` | 10 mm | est.: S1 Fig. 4 left photo, rim band about 0.075 of the rim's outer width, scaled from the 4.5 in ID — reservoir wall thickness | +-3 |
| `reservoir_outer_height` | 71 mm | est.: S1 Fig. 4 left photo, side about 0.52 of the outer diameter, scaled from the 4.5 in ID; also holds 600 mL with the coned floor — reservoir outer height (sets the floor thickness under the drain) | +-10 |
| `drain_neck_outer_diameter` | 25.4 mm | est.: S1 Fig. 4 left photo, neck below the reservoir about 0.18 of its outer diameter — drain neck outer diameter | +-5 |
| `floor_cone_angle` | 10 deg | est.: S1 Fig. 3 schematic shows a coned bottom draining to the center; a shallow cone keeps 600 mL within the photo height — floor slope from horizontal | +-10 |
| `neck_length_below_reservoir` | 12 mm | est.: S1 Fig. 4 left photo, neck seen below the reservoir, partly hidden by the insulation board — neck protrusion below the reservoir bottom | +-6 |
| `tube_axis_above_neck_bottom` | 6 mm | est.: joint detail that keeps the bored junction inside the neck (the real cell uses a compression fitting) — height of the tube axis start above the neck bottom face | +-3 |
| `aperture_position_along_tube` | 100 mm | est.: S1 Fig. 4 left photo, small hole about two-thirds of the way along the tube — aperture axis distance from the neck surface along the tube | +-25 |
| `rib_count` | 6 count | est.: S1 Fig. 4 left photo, three ribs visible across the back half of the reservoir — radial ribs on the floor | +-2 |
| `rib_thickness` | 3 mm | est.: S1 Fig. 4 left photo, thin ribs — rib thickness | +-1.5 |
| `rib_height_at_wall` | 35 mm | est.: S1 Fig. 4 left photo, rib tops start below the rim — rib height above the floor at the wall | +-15 |
| `rib_top_edge_slope` | 45 deg | est.: S1 Fig. 4 left photo, rib top edges about 44 deg from horizontal after allowing for the ~12 deg camera elevation — rib top edge slope toward the center | +-10 |
| `rib_azimuth_offset` | 30 deg | est.: rib orientation relative to the tube is not visible; set so no rib lies over the tube exit — angle of the first rib from the tube direction |  |

## What the evidence pins down

- 4.5 in (114.3 mm) reservoir ID and 600 mL capacity (stated)
- flow cell 6 in long, 0.319 in ID and 0.028 in wall (stated), i.e. 3/8 in tubing
- opposing 1/16 in and 3/16 in apertures drilled through the tube wall (stated)
- outlet 2.5 in below the surface of a 250 mL charge (stated), which sets the gentle tube slope (about 7 deg in the model)

## Still guessed

- reservoir wall (10 +-3 mm) and height (71 +-10 mm), scaled from the photo
- which pieces were printed: the report says AM plus traditional machining, not which part; the reservoir is taken to be the printed piece
- floor shape, rib count and size, the drain neck, the tube slope and the aperture position along the tube
- the compression nut and 90 deg elbow at the outlet (commercial fittings, left out)
- **Plausible, not from evidence:** shallow 10 deg coned floor draining to a central bore (S1 Fig. 3 schematic shows a coned bottom; the angle is assumed)
- **Plausible, not from evidence:** six radial ribs on the floor, 3 mm thick and 35 mm tall at the wall, top edges sloping 45 deg (lines seen inside the reservoir in S1 Fig. 4; count, size and purpose assumed)
- **Plausible, not from evidence:** drain neck 25.4 mm across and 12 mm long, with the tube leaving it through a bored junction (the real cell uses a compression fitting, not modeled)
- **Plausible, not from evidence:** apertures 100 mm along the tube, on a horizontal axis

## Model and FT-1

- Bounding box 231.6 × 134.3 × 102.3 mm, volume 427.0 cm³ (3394.3 g in 316L by handbook density; 1140.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.147x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.107 (up axis z, height 102.33 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.147 (up axis z, height 102.33 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0898 (up axis z, height 102.33 mm)
- Fine features: smallest wall 0.104 mm at 0.147 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.233 mm at 0.147 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the flow cell at full size: a 100 mm length of 9.53 mm OD x 0.71 mm wall tube with the 1.6 mm and 4.8 mm apertures, lying on the T3 plate (9.5 mm tall)

## Printing it on FT-1

The assembly (about 232 x 134 x 102 mm) does not fit FT-1 whole. The useful test is the flow cell itself at full size: a 100 mm length of the 3/8 in tube (0.71 mm wall, 8.1 mm bore) with the 1.6 mm and 4.8 mm apertures fits the T3 plate lying down (9.5 mm tall, under the 11 mm limit); the 8.1 mm bore's crown is a horizontal overhang that LPBF usually bridges at this size with some droop, so check the bore and the aperture edges (est.). The 0.71 mm wall is above the 0.4 mm flag. The reservoir alone fits the D40 plate at about 0.18x (its 3 mm ribs become 0.54 mm).
