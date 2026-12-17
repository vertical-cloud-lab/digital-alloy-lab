# Nickel-alloy compact heat-exchanger block (one of five prototypes from KAERI's 1 m-class dual-laser PBF printer): reconstruction

Prototype of a compact two-fluid heat exchanger core for a nuclear power plant, printed to show the 1 m-class PBF printer and the reverse-engineering of discontinued plant parts (S2, S3)

Catalog row `kaeri-1m-class-pbf-nickel-alloy-npp-heat-exchanger-impeller-prototypes` in [`../catalog.md`](../catalog.md). Process LPBF (dual-laser, 1 m x 0.5 m build area), material nickel alloy (grade not stated; Alloy 625 density used). **Fidelity D**: Only the heat-exchanger block of this row is reconstructed (the impeller photo has no scale). Its size, hole size and pitch and slot width are scaled from KAERI's photo against the cm ruler in it (S3 photo 2-1), but the photo shows the block already wire-cut in steps, and how the channel groups run through the block is not readable, so the internal layout is a plausible two-fluid cross-flow core.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`kaeri-1m-class-pbf-nickel-alloy-npp-heat-exchanger-impeller-prototypes.step`](kaeri-1m-class-pbf-nickel-alloy-npp-heat-exchanger-impeller-prototypes.step), [`kaeri-1m-class-pbf-nickel-alloy-npp-heat-exchanger-impeller-prototypes.stl`](kaeri-1m-class-pbf-nickel-alloy-npp-heat-exchanger-impeller-prototypes.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [World's First Development of 3D Printer Capable of Producing Large 1m-Class Parts](https://www.asiae.co.kr/en/article/2022022409282378061) (Asia Business Daily (asiae.co.kr), reporting a Korea Atomic Energy Research Institute announcement, 2022-02-24) | copyrighted, cited only | dual-laser parallel-expansion PBF printer, 0.5 m to about 1 m build area, five nickel-alloy prototypes including NPP heat exchangers and impellers |
| S2 | [Korean edition of the same report (KAERI 1 m-class PBF 3D printer)](https://view.asiae.co.kr/article/2022022409282378061) (Asia Business Daily (asiae.co.kr); photo provided by Korea Atomic Energy Research Institute, 2022-02-24) | copyrighted, cited only | sentence on five nickel-alloy prototypes of actual NPP heat exchangers and impellers; aims (reverse engineering, i-SMR, space microreactor parts); printer photo |
| S3 | [원자력연, 3D 프린터 '0.5m' 벽 깨다 (KAERI breaks the 0.5 m barrier for PBF 3D printers; press release)](https://www.kaeri.re.kr/board/view?menuId=MENU00326&linkId=9990) (Korea Atomic Energy Research Institute (KAERI), 2022-02-24) | copyrighted, cited only | printer description (two lasers and scanners, 1 m x 0.5 m), partner CSCAM, five nickel-alloy prototypes incl. NPP heat exchanger and impeller; photo 2-1 heat-exchanger cut section with ruler; photo 2-2 printed impeller |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

KAERI's photo 2-1 (S3) shows the printed block on its build plate, cut in stair steps, with a cm ruler alongside. The ruler gives the block side (about 64 mm, near-cubic), the round channels (about 1.5 mm on a 3.5 mm pitch) and the slots (about 1 mm); the cut faces show hole grids on faces of one orientation and groups of four parallel slots on the faces at right angles, which reads as a cross-flow core. The model is that core drawn intact: four bands up the block, alternately three 4 x 4 groups of round channels running along x and three groups of four stacked 12 x 1 mm slots running along y.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `printer_long` | 1000 mm | S3 (stated) — printer build area, long side (record only) | +-0 |
| `printer_short` | 500 mm | S3 (stated) — printer build area, short side (record only) | +-0 |
| `block` | 64 mm | S3 photo 2-1, scaled from the cm ruler lying along the block's right side: the side spans about 0 to 6 cm of the ruler (7.1 px/mm along the ruler, 452 px edge in a 1000 px wide copy); the research row read about 100 mm from the same photo — heat-exchanger block side (drawn as a cube) | +-15 |
| `hole_d` | 1.5 mm | S3 photo 2-1, holes about 22 px against 168 px per cm on the ruler next to them (research row: 1.8 mm) — round channel diameter | +-0.5 |
| `pitch` | 3.5 mm | S3 photo 2-1, hole spacing about 0.35 cm on the ruler next to the hole grid (research row: 3.8 mm) — round channel and slot pitch | +-0.5 |
| `slot_h` | 1 mm | S3 photo 2-1 scaled from the cm ruler (research row) — slot channel width (drawn as the slot height) | +-0.5 |
| `group_cols` | 4 count | S3 photo 2-1: hole grids about four holes wide; slots in groups of four — holes or slots per group | +-1 |
| `groups_across` | 3 count | est.: three hole groups across the block (the photo shows several groups on each cut face) — channel groups across the block in each layer | +-1 |
| `group_spacing` | 18 mm | est.: group centers 18 mm apart leave 6 mm ribs between 12 mm wide groups — group center spacing | +-4 |
| `slot_w` | 12 mm | est.: slot groups as wide as a hole group — slot width across the flow | +-4 |
| `layer_pitch` | 13.5 mm | est.: four alternating bands (round channels, slots, round channels, slots) up the 64 mm block — band spacing | +-3 |

## What the evidence pins down

- near-cubic printed block on a thick build plate, cut in steps to show the inside (S3 photo 2-1)
- two kinds of passage: grids of small round channels (about 1.5 mm at 3.5 mm pitch) and groups of four thin slots (about 1 mm), on alternating faces (S3 photo 2-1)
- nickel alloy, printed on KAERI's 1 m-class dual-laser PBF printer (S3)

## Still guessed

- block size: the ruler gives about 64 mm (+-15) and the research row read about 100 mm; perspective makes either possible
- channel routing, group counts, slot width across the flow, headers (none modeled)
- alloy grade; the impeller shown in S3 photo 2-2 (open, about 7 full and 7 splitter blades, no scale) is not modeled
- **Plausible, not from evidence:** two-fluid cross-flow layout: bands of round channels along x alternating with bands of stacked slots along y
- **Plausible, not from evidence:** three groups of 4 x 4 round channels and three groups of four 12 mm slots per band; four bands
- **Plausible, not from evidence:** the block drawn intact (the photo shows it sectioned in stair steps for display)

## Model and FT-1

- Bounding box 64.0 × 64.0 × 64.0 mm, volume 232.9 cm³ (1965.3 g in nickel alloy (grade not stated; Alloy 625 density used) by handbook density; 621.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.234x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.172 (up axis x, height 64.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.234 (up axis x, height 64.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.23 (up axis x, height 64.0 mm)
- Fine features: smallest channel/hole 0.234 mm at 0.234 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a full-size 25 x 25 x 15 mm corner of the core with both channel kinds on D40

## Printing it on FT-1

The 64 mm block fits FT-1 whole only at about 0.23x (D40), where the 1.5 mm channels become 0.35 mm and would not clear of powder. A full-size 25 x 25 x 15 mm corner of the core on D40 keeps the real channels: 1.5 mm round channels on a 3.5 mm pitch and 1 mm slots. Print with the round channels horizontal (they are self-supporting at 1.5 mm) and check that the flat 1 mm slot roofs bridge.
