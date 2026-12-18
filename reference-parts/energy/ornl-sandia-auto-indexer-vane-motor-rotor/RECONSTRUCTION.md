# ORNL/Sandia Auto Indexer vane-motor rotor (18Ni300 maraging steel, LPBF, topology optimized): reconstruction

Rotor of the Auto Indexer, a downhole vane motor in a geothermal percussion-drilling tool: air drives its six vanes, it turns the hammer's bit between blows, and its hollow core passes the hammer's air. Topology optimization roughly halved its polar moment of inertia (S1, S2, S4).

Catalog row `ornl-sandia-auto-indexer-vane-motor-rotor` in [`../catalog.md`](../catalog.md). Process LPBF (AddUp FormUp 350), material Maraging 300. **Fidelity C**: Sandia's Auto Indexer final report (S4) states the 3 in. rotor, its six vanes and its bore, and its cross-section and exploded-view figures, scaled from that 3 in., give the bore, slots, body length and both ends (S2's Fig. 58a shows the same rotor). The topology-optimized interior is not published: closed cells sized to the stated halving of the polar moment (S1, S2) stand in for it, and the spline count is plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ornl-sandia-auto-indexer-vane-motor-rotor.step`](ornl-sandia-auto-indexer-vane-motor-rotor.step), [`ornl-sandia-auto-indexer-vane-motor-rotor.stl`](ornl-sandia-auto-indexer-vane-motor-rotor.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Geothermal additive manufacturing case study (2021 Geothermal Rising Conference slides)](https://doi.org/10.2172/1888139) (ORNL and Sandia National Laboratories, OSTI, 2021-10) | DOE report on OSTI, cited only (figures measured, not copied) | slides read in full: the Auto Indexer (an elastomer-free downhole vane motor that turns a percussion hammer's bit) and its rotor, redesigned by topology optimization to cut rotating mass and inertia; LPBF on an AddUp FormUp 350 in gas-atomized 18Ni300 maraging steel, machined after printing and nitrided; masses of both parts within 1.6% of the solid models; testing on a Sandia dynamometer planned |
| S2 | [Study of additive manufacturing applications to geothermal technologies: final project report](https://doi.org/10.2172/1778076) (ORNL and Sandia National Laboratories, OSTI, 2021) | DOE report on OSTI, cited only (figures measured, not copied) | section 8.7 and Fig. 58: the original and the topology-optimized rotor of a vane motor in a drilling tool; polar moment of inertia roughly half the original, rotor speed up 27% and the motor's maximum speed up 5% |
| S3 | [Edison literature search: geothermal, hydropower, wind, grid and plant spares](../edison/geothermal-hydro-plant-spares/answer.md) (this repository, edison/geothermal-hydro-plant-spares/answer.md, 2026-12-17) | search summary (ours) | summary |
| S4 | [Auto indexer for percussive hammers: final report (SAND2022-0046)](https://www.osti.gov/biblio/1838582) (Sandia National Laboratories, OSTI, 2022-01) | DOE report on OSTI, cited only (figures measured, not copied) | section 8.3: a 3 in. (~7.6 cm) rotor with 6 vanes; section 8.2: the rotor is hollow to carry the hammer's air; Fig. 7.1 (motor cross-section) and Fig. 8.16 (exploded view) measured for the bore, vane slots, body length and the threaded and splined ends; Fig. 7.4: a 6.0 in. long vane motor in the modeling; Table 9.2: a 3 in. vane motor tested in Sandia's HOT facility |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S4 (Sandia's Auto Indexer final report) states a 3 in. (76.2 mm) rotor with 6 vanes, hollow to carry the hammer's air.
2. S4 Fig. 7.1 (the motor's cross-section, rotor 384 px across) gives the 26.4 mm bore and the 4.0 mm x 16.7 mm vane slots.
3. S4 Fig. 8.16 (the exploded view; the same rotor is S2's Fig. 58a) gives the 144 mm body, the 34 mm threaded end (41 mm long),
   the 38.7 mm splined drive end (57 mm) and the 33 mm tip (14 mm), scaled from the 134 px body diameter. The view is about
   16 deg off side-on (from its end ellipses), so lengths along the axis are divided by 0.96.
4. The interior is plausible: six columns of five closed cells between the slots, with a depowdering channel each, sized so
   the polar moment is 0.54 of the same rotor solid (S2 states roughly half). The real optimized topology is not published.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `body_dia` | 76.2 mm | S4 sec. 8.3: a 3 in. (~7.6 cm) rotor with 6 vanes (stated) | +-0.5 |
| `vanes` | 6 count | S4 sec. 8.3 (stated); six in S4 Fig. 7.1 | exact |
| `body_len` | 144 mm | S4 Fig. 8.16: the vane edge spans 242 px along the axis against a 134 px body diameter; the end faces (minor/major about 0.28) put the axis about 74 deg from the line of sight, so 242/0.96 = 252 px; S4's modeling (Fig. 7.4) used a 6.0 in. (152 mm) motor | +-8 |
| `bore_body` | 26.4 mm | S4 Fig. 7.1: a 133 px bore in the 384 px rotor (0.346 of 76.2) | +-2 |
| `slot_w` | 4 mm | S4 Fig. 7.1: vane slots 20 px wide (0.052 of 76.2) | +-0.5 |
| `slot_d` | 16.7 mm | S4 Fig. 7.1: slots 84 px deep (0.219 of 76.2) | +-1.5 |
| `thread_end_dia` | 34.1 mm | S4 Fig. 8.16: 60 px against the 134 px body | +-2 |
| `thread_end_len` | 40.7 mm | S4 Fig. 8.16: 69 px along the axis (0.593 mm per px after the tilt) | +-4 |
| `drive_end_dia` | 38.7 mm | S4 Fig. 8.16: 68 px | +-2 |
| `drive_end_len` | 56.9 mm | S4 Fig. 8.16: 96 px, a plain journal then splines | +-4 |
| `spline_len` | 35.6 mm | S4 Fig. 8.16: 60 px | +-4 |
| `splines` | 8 count | plausible: four slots show on the near half in S4 Fig. 8.16 | +-2 |
| `tip_dia` | 33 mm | S4 Fig. 8.16: 58 px | +-2 |
| `tip_len` | 13.6 mm | S4 Fig. 8.16: 23 px | +-3 |
| `bore_ends` | 22 mm | S4 Fig. 8.16: the open end shows a bore about two-thirds of the 33 mm tip | +-3 |
| `inertia_ratio` | 0.5 ratio | S2 sec. 8.7: polar moment roughly half the original (stated); the cells below are sized to it | +-0.1 |
| `cell_rows` | 5 count | plausible: S2 Fig. 58b shows a lattice of round cells along the body | +-2 |
| `skin` | 3 mm | plausible | +-1 |
| `web` | 2 mm | plausible: wall each side of a vane slot | +-1 |
| `end_wall` | 6 mm | plausible | +-2 |
| `rib` | 3 mm | plausible | +-1 |
| `drain_hole` | 4 mm | plausible: one depowdering channel per cell column, out through both end faces, plugged after printing | +-1 |

## What the evidence pins down

- rotor of the Auto Indexer, Sandia's elastomer-free downhole vane motor that turns a percussion hammer's bit (S1, S4)
- 3 in. (76.2 mm) rotor with six vanes, hollow to pass the hammer's air (S4)
- bore, vane slots, body length, threaded end and splined drive end scaled from S4's Figs. 7.1 and 8.16
- LPBF on an AddUp FormUp 350 in gas-atomized 18Ni300 maraging steel, machined after printing and nitrided (S1)
- polar moment of inertia roughly half the original, rotor speed up 27% (S2); printed masses within 1.6% of the models (S1)

## Still guessed

- the optimized interior's real topology
- the spline count and size
- thread form and grooves
- the body length to about 8 mm (S4's figure is drawn at an angle)
- **Plausible, not from evidence:** the interior: six columns of five closed cells (3 mm skin, 3.8 mm over the bore, 2 mm walls beside each slot, 3 mm ribs, 6 mm end walls) and a 4 mm depowdering channel per column, sized so the polar moment is about half the solid rotor's
- **Plausible, not from evidence:** eight 4.5 mm x 2 mm spline slots
- **Plausible, not from evidence:** two 2 mm grooves next to the threaded end's chamfer
- **Plausible, not from evidence:** the 22 mm bore through both ends

## Model and FT-1

- Bounding box 255.2 × 76.1 × 76.2 mm, volume 337.7 cm³ (2701.2 g in Maraging 300 by handbook density; 901.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.145x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.145 (up axis y, height 76.09 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.139 (up axis y, height 76.09 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0809 (up axis y, height 76.09 mm)
- Fine features: smallest wall 0.289 mm at 0.145 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.578 mm at 0.145 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: an 11 mm slab across the body through the middle row of cells, 66 x 34 mm on T3 (print/cell-slab-11mm): three cells, two vane slots and half the bore

## Printing it on FT-1

The rotor (76 mm across, 255 mm long) does not fit FT-1 whole at a useful scale. The print piece is an 11 mm slab cut
across the body through the middle row of cells, 66 x 34 mm on T3 (print/cell-slab-11mm): three closed cells cut open
at both faces, two 4.0 mm x 16.7 mm vane slots with 2 mm walls beside them, the 3 mm skin and half the 26.4 mm bore.
18Ni300 maraging steel is close to FT-1's steel targets (316L and 17-4PH first).
