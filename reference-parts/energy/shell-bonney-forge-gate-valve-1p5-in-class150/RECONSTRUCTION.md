# Shell / Bonney Forge 1.5 in Class 150 gate valve, printed body and bonnet (316L, ASTM F3184 S31603): reconstruction

Isolation valve for Shell's Rotterdam Energy and Chemicals Park: a CE-marked printed 316L gate valve, certified by DNV through a Particular Material Appraisal, a first route to printed pressure-retaining valve bodies (S1, S2). It had about a year of service by late 2025 (S5).

Catalog row `shell-bonney-forge-gate-valve-1p5-in-class150` in [`../catalog.md`](../catalog.md). Process Metal AM (type not stated), material 316L. **Fidelity C**: The end flanges and face-to-face are pinned by ASME B16.5 and B16.10 (S3, S4); the body, hubs, square body and bonnet flanges and the bonnet are measured from a published photo of two of the valves (S5), scaled from the 127 mm flange (about +-10 %, since the view is oblique). The gate chamber, seats and packing bore are plausible; the yoke, gland, stem and handwheel are not drawn.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`shell-bonney-forge-gate-valve-1p5-in-class150.step`](shell-bonney-forge-gate-valve-1p5-in-class150.step), [`shell-bonney-forge-gate-valve-1p5-in-class150.stl`](shell-bonney-forge-gate-valve-1p5-in-class150.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [DNV supports B.F.E. Bonney Forge on the CE marking for a pressure vessel printed with AM technology by Shell](https://www.dnv.com/news/2023/dnv-supports-b-f-e-bonney-forge-on-the-ce-marking-for-a-pressure-vessel-printed-with-am-technology-by-shell-247845/) (DNV, 2023-10-05) | copyrighted, cited only | 1.5 in, Class 150 gate valve, ASTM F3184 S31603 (316L), CE marking under PED 2014/68/EU via a DNV Particular Material Appraisal |
| S2 | [Certification for Shell's gate valve expected to boost use of AM for pressure components in the energy sector](https://www.metal-am.com/certification-for-shells-gate-valve-expected-to-boost-use-of-additive-manufacturing-for-pressure-components-in-energy-sector/) (Metal AM magazine, 2023) | copyrighted, cited only | printed at Shell's Energy Transition Campus Amsterdam for the Rotterdam park |
| S3 | [ASME B16.10, Face-to-Face and End-to-End Dimensions of Valves (as tabulated by Wermac, NSW Valve and Xintai)](https://www.wermac.org/valves/dim_valves_ff.html) (ASME, 2022) | copyrighted, cited only | flanged Class 150 gate valve NPS 1-1/2 face-to-face 165 mm (NPS 2: 178 mm) |
| S4 | [ASME B16.5, Pipe Flanges and Flanged Fittings (NPS 1/2 through NPS 24)](https://www.asme.org/codes-standards/find-codes-standards/b16-5-pipe-flanges-flanged-fittings-nps-1-2-through-nps-24-metric-inch-standard) (ASME, 2020) | copyrighted, cited only | Class 150 NPS 1-1/2 flange: OD 127 mm, bolt circle 98.6 mm, 4 holes of 15.9 mm (for 5/8 in studs), raised face 1.6 mm (0.06 in) high, 73.2 mm diameter |
| S5 | [AM Demand Signals: What A Ball Valve from Shell & Bonney Forge Says About 3DP in the Oil & Gas Industry](https://3dprint.com/322157/am-demand-signals-what-a-ball-valve-from-shell-bonney-forge-says-about-3dp-in-the-oil-gas-industry/) (3DPrint.com, 2025-12-02) | copyrighted, cited only (the photo is credited to DNV via LinkedIn; measured, not copied) | photo of two printed gate valves (body marked F3184 S31603 OT22-22-0355 and BONNEY FORGE 1 1/2-150, bonnet flange marked OT22-22-0355): measured by us with the 127 mm flange as the scale; the gate valve had been in service for about a year |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 and S2 give size (1.5 in), Class 150 and 316L; ASME B16.10 gives 165 mm face-to-face and ASME B16.5 the 127 mm
   flange, 98.6 mm bolt circle, four 15.9 mm holes and the 73.2 x 1.6 mm raised face.
2. S5 shows two of the valves; with the flange's 127 mm as the scale (0.50 mm/px), the run hubs are about 51 mm across,
   the vertical body 60 mm with a rounded bottom 38 mm below the bore axis, the square body and bonnet flanges about
   64 mm with four corner studs, the joint 72 mm and the bonnet top 112 mm above the axis. The view is oblique, so these
   carry about +-10 %.
3. Body and bonnet are modeled as two solids; inside, a 26 x 44 mm gate chamber, the 38.1 mm bore, a 16 mm stem bore
   and a 26 mm packing chamber are plausible. The yoke, gland, stem and handwheel (146 mm, measured) are not printed
   parts in the sources and are not drawn.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `ff` | 165 mm | S3 (ASME B16.10, NPS 1-1/2 Class 150 flanged gate valve) | +-1.5 |
| `fl_od` | 127 mm | S4 (ASME B16.5 Class 150 NPS 1-1/2); also the scale for S5's photo | +-0.5 |
| `fl_t` | 17 mm | S5 photo, measured from the flange rim (B16.5 minimum 15.9 mm) | +-2 |
| `bolt_pcd` | 98.6 mm | S4 (stated: 3.88 in) | +-0.3 |
| `bolt_n` | 4 count | S4; four holes show in S5 | 0 |
| `bolt_dia` | 15.9 mm | S4 (5/8 in studs) | +-0.3 |
| `rf_dia` | 73.2 mm | S4 (raised face, 2.88 in) | +-0.3 |
| `rf_h` | 1.6 mm | S4 (Class 150 raised face 0.06 in) | +-0.1 |
| `bore` | 38.1 mm | S1 size 1.5 in; full-port bore (est.) | +-2 |
| `hub_d` | 51 mm | S5 photo, measured: run hubs about 101 px at 0.50 mm/px | +-4 |
| `body_d` | 60 mm | S5 photo, measured: vertical body 119 px | +-4 |
| `body_bottom` | 38 mm | S5 photo, measured: rounded body bottom below the bore axis | +-4 |
| `bflange_w` | 64 mm | S5 photo, measured: the square body and bonnet flanges show 87 mm across seen at about 40 deg | +-6 |
| `bflange_z` | 55 mm | S5 photo, measured: underside of the body flange above the bore axis | +-5 |
| `joint_z` | 72 mm | S5 photo, measured: body-bonnet joint, the middle of the 35 mm flange pair | +-5 |
| `bonnet_top` | 112 mm | S5 photo, measured: top of the bonnet below the gland | +-6 |
| `bonnet_neck_d` | 46 mm | S5 photo, rough: bonnet barrel between the flange and the gland | +-6 |
| `stud_n` | 4 count | S5 photo: four corner studs with nuts | 0 |
| `stud_sq` | 46 mm | est.: stud square for 4 x M12 corner studs | +-6 |
| `handwheel` | 146 mm | S5 photo, measured (not modeled) | +-8 |
| `stem_top` | 217 mm | S5 photo, measured: top of the stem nut above the bore axis (not modeled) | +-10 |
| `cavity_w` | 26 mm | plausible: gate chamber width along the run | +-6 |
| `cavity_l` | 44 mm | plausible: gate chamber length across the run | +-6 |
| `stem_bore` | 16 mm | plausible | +-3 |
| `packing_d` | 26 mm | plausible: packing chamber at the bonnet top | +-4 |

## What the evidence pins down

- 1.5 in, Class 150, 316L (ASTM F3184 S31603) gate valve printed at Shell's Energy Transition Campus Amsterdam, CE-marked with DNV in October 2023 (S1, S2); in service for about a year by late 2025 (S5)
- face-to-face 165 mm; flange OD 127 mm, 98.6 mm bolt circle, four 15.9 mm holes, 73.2 x 1.6 mm raised face (S3, S4)
- body and bonnet flange both carry the serial OT22-22-0355; 51 mm hubs, 60 mm vertical body, 64 mm square flanges, bonnet top about 112 mm above the bore axis (S5, measured)

## Still guessed

- internal shape: gate chamber, seats, wedge guides
- wall thicknesses
- the exact square-flange size and stud pattern
- **Plausible, not from evidence:** gate chamber 26 x 44 mm, without seat pockets or wedge guides
- **Plausible, not from evidence:** 16 mm stem bore and a 26 mm packing chamber at the bonnet top
- **Plausible, not from evidence:** corner studs on a 46 mm square
- **Plausible, not from evidence:** full 38.1 mm bore
- **Plausible, not from evidence:** body and bonnet as two solids meeting at the gasket face (no gasket groove)

## Model and FT-1

- Bounding box 165.0 × 126.9 × 175.5 mm, volume 698.0 cm³ (5549.1 g in 316L by handbook density; 1863.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.118x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0867 (up axis y, height 126.92 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.118 (up axis y, height 126.92 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0969 (up axis y, height 126.92 mm)
- Fine features: none flagged
- Full-size section that fits: a 108 x 47 x 11 mm slab through the bore along the run, full size on the T3 plate: one flange with its raised face, the hub, the bore and the chamber wall

## Printing it on FT-1

The valve (165 x 127 x 150 mm) is larger than FT-1's beds. An 11 mm slab through the bore along the run fits T3 at full
size for one flange, its hub and the chamber wall: 16 mm bolt holes and 6-11 mm walls, well above FT-1's limits, so it
is a shape and 316L benchmark rather than a resolution test.
