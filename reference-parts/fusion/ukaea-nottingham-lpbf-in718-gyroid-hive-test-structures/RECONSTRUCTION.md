# UKAEA HIVE / University of Nottingham LPBF Inconel 718 heat-sink test structure with a gyroid lattice (E-029-03; 130 x 30 x 25 mm, pressure and HIVE tested): reconstruction

Single-piece printed heat-sink test articles for divertor-style high heat flux cooling: a gyroid lattice in place of a plain channel, tested in UKAEA's HIVE facility.

Catalog row `ukaea-nottingham-lpbf-in718-gyroid-hive-test-structures` in [`../catalog.md`](../catalog.md). Process LPBF, material IN718. **Fidelity B**: body, tile, transitions, pipes, lattice envelope, walls and thermocouple holes are from S1's engineering drawings and text; the gyroid is a stair-stepped stand-in with an unknown phase, drawn over the 50 mm body instead of S1's 60 mm.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `ukaea-nottingham-lpbf-in718-gyroid-hive-test-structures.step` and `ukaea-nottingham-lpbf-in718-gyroid-hive-test-structures.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Thermofluid optimisation of additive manufacturing high heat flux components for fusion (PhD thesis), ch. 7 Lattices in fusion conditions](https://repository.nottingham.ac.uk/handle/123456789/56410) (University of Nottingham, with UKAEA, 2024) | CC BY 4.0 (cited only) | sec. 7.3.1: four structures E-029-01 to -04, overall 30 x 130 x 25 mm; body 30 x 70 x 20 mm with a 5 mm tall, 30 mm diameter tile on top; pipes 30 mm long, 10 mm ID, 12.7 mm OD; lattices 10 x 60 x 10 mm (1 x 6 x 1 cells) and 25 x 60 x 15 mm (2.5 x 6 x 1.5 cells), gyroid matrix, volume fraction 0.215 (-04 graded 0.15 to 0.28); four 2 mm thermocouple holes; figs. 7.9-7.10 engineering drawings (body 50 mm long between 10 mm tapered transitions; lattice walls 2.5 mm at the sides, 3 mm on top, 2 mm below; holes 15 mm deep, 5 and 7.5 mm from the edges, in 3 mm sleeves); sec. 7.3.2: Renishaw AM 250, IN718, Renishaw parameters, solution anneal 1050 C for 6 h, EDM off the plate, pipes milled; sec. 7.4-7.6: 10 bar pressure test by UKAEA, HIVE hydraulic and induction-heating tests, water at 293 K, IR camera |
| S2 | [Thermal-hydraulic CFD of TPMS lattice heat sinks for fusion high heat flux components (UKAEA preprint UKAEA-CCFE-PR(23)156; Appl. Therm. Eng. 236, 121572)](https://doi.org/10.1016/j.applthermaleng.2023.121572) (University of Nottingham, UKAEA, 2024) | copyrighted, cited only | the CFD study behind the lattice choice (gyroid matrix among the TPMS lattices examined) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

IN718 body 30 x 50 x 20 mm with a 25 x 15 mm lattice cavity (2.5 mm side walls, 3 mm roof, 2 mm floor) and a 30 mm x 5 mm round tile on top; 10 mm tapered transitions lofted from the 30 x 20 mm face and the 25 x 15 mm cavity to the 12.7 / 10 mm pipes, which are 30 mm long. Sheet gyroid with 10 mm cubic cells at volume fraction 0.215 (wall about 0.7 mm) fills the cavity in 0.5 mm layers (`_lib/tpms.py`), leaving room for the four 3 mm thermocouple sleeves (2 mm holes, 15 mm deep from the bottom).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `body_w` | 30 mm | S1 fig. 7.9: body 30 mm wide | +-0 |
| `body_l` | 50 mm | S1 fig. 7.9 top view: body 50 mm long between the transitions (S1 text gives 70 mm for the body with its transitions) | +-0 |
| `body_h` | 20 mm | S1 fig. 7.9: body 20 mm tall | +-0 |
| `tile_d` | 30 mm | S1 sec. 7.3.1: 30 mm diameter circular tile on top | +-0 |
| `tile_h` | 5 mm | S1 sec. 7.3.1 and fig. 7.9: tile 5 mm tall | +-0 |
| `tr_len` | 10 mm | S1 fig. 7.10 top view: tapered transition from the body face to the pipe, about 10 mm long (scaled from the drawing; 50 + 2 x (10 + 30) = 130 mm overall, as S1 states) | +-1 |
| `pipe_l` | 30 mm | S1 sec. 7.3.1 and fig. 7.10: pipes 30 mm long | +-0 |
| `pipe_id` | 10 mm | S1: pipe inner diameter 10 mm | +-0 |
| `pipe_od` | 12.7 mm | S1: pipe outer diameter 12.7 mm | +-0 |
| `lat_w` | 25 mm | S1 sec. 7.3.1: E-029-03 lattice 25 mm wide | +-0 |
| `lat_h` | 15 mm | S1 sec. 7.3.1: E-029-03 lattice 15 mm tall | +-0 |
| `lat_l` | 50 mm | S1 sec. 7.3.1 gives a 60 mm lattice, which runs into the transitions; modeled over the 50 mm body only | +10 |
| `wall_top` | 3 mm | S1 fig. 7.9b: 3 mm between the lattice and the tile | +-0 |
| `wall_bot` | 2 mm | S1 fig. 7.9b: 2 mm below the lattice | +-0 |
| `cell` | 10 mm | S1: 2.5 x 6 x 1.5 cells in 25 x 60 x 15 mm, so 10 mm cubic cells | +-0 |
| `vf` | 0.215 fraction | S1: gyroid matrix (sheet) volume fraction 0.215 (wall about 0.7 mm) | +-0 |
| `tc_d` | 2 mm | S1 sec. 7.3.1 and fig. 7.9: four 2 mm thermocouple holes | +-0 |
| `tc_sleeve_d` | 3 mm | S1 fig. 7.9b: 3 mm sleeves around the holes where they pass into the lattice | +-0.5 |
| `tc_depth` | 15 mm | S1 fig. 7.9: holes 15 mm deep from the bottom | +-0 |
| `tc_x` | 7.5 mm | S1 fig. 7.9b: holes 7.5 mm from the long edges | +-0 |
| `tc_y` | 5 mm | S1 fig. 7.9b: holes 5 mm from the short edges | +-0 |
| `layer` | 0.5 mm | modeling step of the stair-stepped gyroid stand-in (not a property of the part) | +-0 |

## What the evidence pins down

- overall 30 x 130 x 25 mm; body 30 x 70 x 20 mm including the transitions; 5 mm x 30 mm tile on top (S1)
- pipes 30 mm long, 10 mm ID, 12.7 mm OD (S1)
- E-029-03 gyroid matrix 25 x 60 x 15 mm, 2.5 x 6 x 1.5 cells, volume fraction 0.215 (S1)
- single piece in IN718 on a Renishaw AM 250; 10 bar pressure test; HIVE hydraulic and thermal tests (S1)

## Still guessed

- transition length (scaled from the drawing)
- sleeve wall thickness
- **Plausible, not from evidence:** the gyroid's phase and its exact sheet surface (FLatt Pack's is smooth)
- **Plausible, not from evidence:** the lattice stops at the body ends (S1's 60 mm lattice runs 5 mm into each transition)
- **Plausible, not from evidence:** sleeve tops closed 0.5 mm above the holes

## Model and FT-1

- Bounding box 30.0 × 130.0 × 25.0 mm, volume 24.2 cm³ (198.2 g in IN718 by handbook density; 64.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.44x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.44 (up axis z, height 25.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.274 (up axis x, height 30.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.159 (up axis x, height 30.0 mm)
- Fine features: smallest wall 0.308 mm at 0.44 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 30 x 50 x 11 mm piece: the roof and the top 8 mm of the gyroid, with the side walls

## Printing it on FT-1

Does not fit FT-1 whole (130 mm long, 25 mm tall). A full-size 30 x 50 x 11 mm piece of the body is cut (print/): the 3 mm roof under the tile line and the top 8 mm of the gyroid with the side walls, open at both ends and at the bottom. Print it roof-down: 0.7 mm gyroid sheets in 10 mm cells, with the roof as the base. FT-1 prints AlSi10Mg and 316L, not IN718, so it tests the geometry only. The piece's mesh is not watertight where the sleeves meet the lattice; let the slicer repair it.
