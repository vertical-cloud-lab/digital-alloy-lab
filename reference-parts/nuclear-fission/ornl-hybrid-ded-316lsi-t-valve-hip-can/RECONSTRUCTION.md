# T-valve HIP can (fully enclosed double-walled tee, hybrid laser hot-wire DED): reconstruction

Printed, fully enclosed shell of a tee valve body; its inner cavity is to be powder filled and HIPed to make a PM-HIP valve body in place of a casting or forging [S1 Sec. 3.3.2]

Catalog row `ornl-hybrid-ded-316lsi-t-valve-hip-can` in [`../catalog.md`](../catalog.md). Process DED (laser hot-wire, hybrid additive/subtractive), material 316LSi. **Fidelity C**: The report states the overall size (10.5 in tall, 5.5 in OD), the ~7 mm single-bead wall and the 45 deg outer flanges (S1 Sec. 3.3.2); everything else (run bore, the bulged middle section, branch tube, bore and flange, the cavity and the design walls) is scaled from the CAD section in Fig. 3.9 against its 5.5 in scale bar, to about +-3-5 mm.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ornl-hybrid-ded-316lsi-t-valve-hip-can.step`](ornl-hybrid-ded-316lsi-t-valve-hip-can.step), [`ornl-hybrid-ded-316lsi-t-valve-hip-can.stl`](ornl-hybrid-ded-316lsi-t-valve-hip-can.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [In Situ Monitoring Assisted Large-Scale Additive Manufacturing of Mild Steel and 316L Alloys for Nuclear Applications (ORNL/TM-2023/3090, milestone M3CR-22OR0402031)](https://doi.org/10.2172/2007714) (Oak Ridge National Laboratory, DOE-NE Advanced Materials and Manufacturing Technologies (AMMT) program, 2023-09) | US-gov public domain | Sec. 3.3: Fig. 3.8 isometric and Fig. 3.9 CAD section of the HIP valve with a 5.5 in scale bar; Figs. 3.10-3.24 build sequence (major cylinder, 90 deg overhang lid, fixturing tube, branch inner and outer walls, flange); Fig. 3.25 final HIP can after machining away the substrate; text: ~7 mm single-bead wall, 10.5 in tall x 5.5 in OD, 45 deg outer wall flanges, ~7 h for the major cylinder; Sec. 4.3 in situ monitoring; Sec. 5 conclusions |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

The CAD section in S1 Fig. 3.9 has a 5.5 in scale bar that spans the run cylinder's end OD; radial and branch-direction features were scaled from it (0.431 mm per pixel at 200 dpi) and heights from the stated 10.5 in (0.420 mm per pixel; the figure's height comes out about 4 % taller than stated). The run cylinder is a revolved profile with 45 deg steps to the bulged middle section; the branch tube and flange are cylinders on +X at mid-height. One cavity (the run annulus offset inward by the wall, plus the branch and flange annuli) is cut from the inside, leaving the inner wall of the branch crossing the run cavity as in the figure. The result is one solid with an internal void (two shells).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `overall_height` | 266.7 mm | S1 Sec. 3.3.2 and Sec. 5 (stated 10.5 in) — overall height (run cylinder) | +-3 |
| `run_end_od` | 139.7 mm | S1 Sec. 3.3.2 (stated 5.5 in OD; Fig. 3.9 scale bar spans the run end OD) — run end OD | +-2 |
| `run_middle_od` | 160.8 mm | S1 Fig. 3.9 scaled from the 5.5 in bar (373 vs 324 px) — run middle OD | +-3 |
| `run_bore` | 106.9 mm | S1 Fig. 3.9 scaled (248 px) — run bore | +-3 |
| `wall_thickness` | 3.5 mm | S1 Fig. 3.9 scaled (cut walls 6-9 px = 2.6-3.9 mm); the text gives ~7 mm as the as-deposited single bead — wall thickness (design) | +-1 |
| `outer_wall_flange_angle` | 45 deg | S1 Sec. 3.3.2 (stated 'outer wall flanges are 45 deg') — outer wall flange angle | +-2 |
| `run_end_straight_length` | 41.6 mm | S1 Fig. 3.9 scaled (bottom 96 px, top 102 px, averaged) — run end straight length | +-3 |
| `branch_axis_height_above_the_bottom` | 131 mm | S1 Fig. 3.9 scaled (branch centered near mid-height) — branch axis height above the bottom | +-3 |
| `branch_tube_od` | 128.5 mm | S1 Fig. 3.9 scaled (298 px) — branch tube OD | +-4 |
| `branch_bore` | 98.3 mm | S1 Fig. 3.9 scaled (228 px) — branch bore | +-4 |
| `branch_flange_od` | 171.2 mm | S1 Fig. 3.9 scaled (397 px) — branch flange OD | +-4 |
| `branch_flange_thickness` | 23.3 mm | S1 Fig. 3.9 scaled (54 px) — branch flange thickness | +-3 |
| `branch_end_face_from_run_axis` | 181.7 mm | S1 Fig. 3.9 scaled (421.5 px) — branch end face from run axis | +-5 |

## What the evidence pins down

- 10.5 in (267 mm) overall height and 5.5 in (140 mm) run OD (stated)
- 45 deg outer wall flanges and flat 90 deg overhang lids (stated)
- double-walled tee with one continuous enclosed cavity through the run, branch and flange (Fig. 3.9 section)
- proportions of bores, middle section, branch and flange (Fig. 3.9, scaled from the 5.5 in bar)

## Still guessed

- wall thickness: Fig. 3.9 scales to about 3.5 mm, the text says the single bead is about 7 mm (the run outside was machined to net shape); the model follows the figure
- branch axis height (scaled, about mid-height)
- no powder-fill or evacuation tube is shown in the report, so none is modeled
- the sacrificial fixturing tube opposite the branch (Figs. 3.16-3.17, 3.25) is left off

## Model and FT-1

- Bounding box 262.0 × 171.1 × 266.7 mm, volume 1129.5 cm³ (8979.6 g in 316LSi by handbook density; 3015.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0877x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0643 (up axis y, height 171.09 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0877 (up axis y, height 171.09 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0611 (up axis y, height 171.09 mm)
- Fine features: smallest wall 0.307 mm at 0.0877 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.71 mm at 0.0877 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a full-size 11 mm thick slab of the run wall cut on the XZ plane (bottom lid, end section and 45 deg flange, about 60 x 27 mm, both walls and the cavity) printed flat on T3

## Printing it on FT-1

The whole tee (262 x 171 x 267 mm) fits FT-1 only at about 0.09x on D40, where the 3.5 mm walls shrink to 0.31 mm and the 8 mm cavity gap to 0.7 mm, both near FT-1's resolution. The better coupon is full size: an 11 mm thick slab of the half-section through the run wall from the bottom lid up past the 45 deg flange (about 60 x 27 mm), printed flat on T3. It shows the double wall, the cavity and the flat 90 deg lid, which are what the report is about. Printed whole, the enclosed cavity would trap powder, so a scaled print needs a drain hole (for example in the flange face).
