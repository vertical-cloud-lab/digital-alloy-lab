# Nickel-alloy compact heat-exchanger block (one of five prototypes from KAERI's 1 m-class dual-laser PBF printer): reconstruction

Prototype of a compact two-fluid heat exchanger core for a nuclear power plant, printed to show the 1 m-class PBF printer and the reverse-engineering of discontinued plant parts (S2, S3)

Catalog row `kaeri-1m-class-pbf-nickel-alloy-npp-heat-exchanger-impeller-prototypes` in [`../catalog.md`](../catalog.md). Process LPBF (dual-laser, 1 m x 0.5 m build area), material nickel alloy (grade not stated; Alloy 625 density used). **Fidelity D**: Only the heat-exchanger block of this row is reconstructed (the impeller photo has no scale). The hole size and pitch and the slot width are scaled from the cm ruler lying on the block in KAERI's photo (S3 photo 2-1); the block size only roughly (it runs out of the frame). The photo shows the block already wire-cut in steps, and how the channel groups run through it is not readable, so the internal layout is a plausible two-fluid cross-flow core.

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

KAERI's photo 2-1 (S3) shows the printed block on its build plate, cut in stair steps, with a cm ruler alongside. The ruler lies on the block, so the round channels (about 1.5 mm on a 3.5 mm pitch) and the slots (about 1 mm) scale well; the block itself (about 100 mm, near-cubic) runs out of the frame and scales only roughly. The cut faces show hole grids on faces of one orientation and groups of four parallel slots on the faces at right angles, which reads as a cross-flow core. The model is that core drawn intact: six bands up the block, alternately five 4 x 4 groups of round channels running along x and five groups of four stacked 12 x 1 mm slots running along y.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `printer_long` | 1000 mm | S3 (stated) — printer build area, long side (record only) | +-0 |
| `printer_short` | 500 mm | S3 (stated) — printer build area, short side (record only) | +-0 |
| `block` | 100 mm | S3 photo 2-1 scaled from the cm ruler (research row, about 100 mm); checked here: the block edge under the ruler runs from the 0 mark past the 6 cm mark and on out of the frame, so it is at least 60 mm, and the four or five stepped slabs across the block are each about 15-20 mm wide — heat-exchanger block side (drawn as a cube) | +-30 |
| `hole_d` | 1.5 mm | S3 photo 2-1: holes about 40 px across where the ruler's mm ticks are 28.6 px apart, on the face the ruler lies on (research row: 1.8 mm) — round channel diameter | +-0.5 |
| `pitch` | 3.5 mm | S3 photo 2-1: hole rows 101 px apart along the ruler, whose mm ticks are 28.6 px apart, on the face the ruler lies on (research row: 3.8 mm) — round channel and slot pitch | +-0.4 |
| `slot_h` | 1 mm | S3 photo 2-1 scaled from the cm ruler (research row) — slot channel width (drawn as the slot height) | +-0.5 |
| `group_cols` | 4 count | S3 photo 2-1: hole grids about four holes wide; slots in groups of four — holes or slots per group | +-1 |
| `groups_across` | 5 count | est.: five groups across the block (the photo shows several groups on each cut face and four or five stepped slabs) — channel groups across the block in each layer | +-1 |
| `group_spacing` | 18 mm | est.: group centers 18 mm apart leave 6 mm ribs between 12 mm wide groups — group center spacing | +-4 |
| `slot_w` | 12 mm | est.: slot groups as wide as a hole group — slot width across the flow | +-4 |
| `layer_pitch` | 13.5 mm | est.: alternating bands (round channels, slots) up the block — band spacing | +-3 |
| `n_bands` | 6 count | est.: six alternating bands fill the 100 mm block with about 10 mm left at the top and bottom — bands up the block | +-2 |

## What the evidence pins down

- near-cubic printed block on a thick build plate, cut in steps to show the inside (S3 photo 2-1)
- two kinds of passage: grids of small round channels (about 1.5 mm at 3.5 mm pitch) and groups of four thin slots (about 1 mm), on alternating faces (S3 photo 2-1)
- nickel alloy, printed on KAERI's 1 m-class dual-laser PBF printer (S3)

## Still guessed

- block size +-30 %: the edge under the ruler is at least 60 mm and runs out of the frame
- channel routing, group counts, slot width across the flow, headers (none modeled)
- alloy grade; the impeller shown in S3 photo 2-2 (open, about 7 full and 7 splitter blades, no scale) is not modeled
- **Plausible, not from evidence:** two-fluid cross-flow layout: bands of round channels along x alternating with bands of stacked slots along y
- **Plausible, not from evidence:** five groups of 4 x 4 round channels and five groups of four 12 mm slots per band; six bands
- **Plausible, not from evidence:** the block drawn intact (the photo shows it sectioned in stair steps for display)

## Model and FT-1

- Bounding box 100.0 × 100.0 × 100.0 mm, volume 885.6 cm³ (7474.4 g in nickel alloy (grade not stated; Alloy 625 density used) by handbook density; 2364.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.15x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.11 (up axis x, height 100.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.15 (up axis x, height 100.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.147 (up axis y, height 100.0 mm)
- Fine features: smallest wall 0.3 mm at 0.15 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.15 mm at 0.15 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a full-size 25 x 25 x 15 mm corner of the core with both channel kinds on D40

## Printing it on FT-1

The 100 mm block fits FT-1 whole only at about 0.15x, where the 1.5 mm channels become about 0.2 mm and would not clear of powder. A full-size 25 x 25 x 15 mm corner of the core on D40 keeps the real channels: 1.5 mm round channels on a 3.5 mm pitch and 1 mm slots. Print with the round channels horizontal (they are self-supporting at 1.5 mm) and check that the flat 1 mm slot roofs bridge.
