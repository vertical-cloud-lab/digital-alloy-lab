# 3.5 mm DCP ulnar shortening osteotomy instrument set: main jig with K-wire towers and one cutting block (316 stainless steel, PBF): reconstruction

A reusable guide for ulnar shortening: the main jig is pinned to the ulna with K-wires, the cutting block guides two parallel oblique saw cuts 3 mm apart, and the same jig pre-drills the holes for a 6-hole 3.5 mm compression plate.

Catalog row `tvgh-itri-uso-system-3p5mm-dcp-main-jig-cutting-blocks` in [`../catalog.md`](../catalog.md). Process PBF (LPBF), material 316L. **Fidelity C**: The jig plate, pin holes, slot width, septum, block footprint, 60 deg slope, drill hole size, DCP hole pitch and K-wire size are stated in S1 (Fig. 2A concept drawing and text), but the part in the paper is the 5th version, whose own dimensions are not printed. The K-wire towers, the block seat, the block height and where the drill guides sit are scaled or estimated from the Fig. 4 render. Not patient specific. The material is stated as 316 stainless steel; 316L is used for the density.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`tvgh-itri-uso-system-3p5mm-dcp-main-jig-cutting-blocks.step`](tvgh-itri-uso-system-3p5mm-dcp-main-jig-cutting-blocks.step), [`tvgh-itri-uso-system-3p5mm-dcp-main-jig-cutting-blocks.stl`](tvgh-itri-uso-system-3p5mm-dcp-main-jig-cutting-blocks.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Development of a 3D-printed instrument for ulnar shortening osteotomy with a 3.5 mm dynamic compression plate (3D Printing in Medicine 10:18)](https://doi.org/10.1186/s41205-024-00224-7) (Chen et al. (Taipei Veterans General Hospital, ITRI), 2024) | copyrighted, cited only (check the journal page; no figure reproduced) | Fig. 1 planning parameters, Fig. 2A dimensioned concept (jig 76 x 15.2 x 3.5 mm; slot block 15.2 x 17.6 mm, two 1.2 mm slots, 0.6 mm septum), Fig. 4 CAD of the 5th version, Fig. 6 printed set |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. The jig plate is 76 x 15.2 x 3.5 mm with two 2 mm pin holes 15 mm from each end (S1 Fig. 2A).
2. The 2.5 mm drill guides sit at the 12 mm DCP hole pitch on both sides of the block seat; the seat is a 2.5 mm
   pocket sized for the 17.6 mm block.
3. The K-wire towers (1.6 mm bores) at the corners of the seat are drawn from the Fig. 4 render.
4. The cutting block (15.2 x 17.6 mm) takes two 1.2 mm slots with a 0.6 mm septum, tilted 60 deg from the plate, and is
   drawn beside the jig as in the printed set.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `jig_len` | 76 mm | S1 Fig. 2A (stated): 76 mm, equal to a 6-hole 3.5 mm DCP | +-0.5 mm |
| `jig_w` | 15.2 mm | S1 Fig. 2A (stated): 15.2 mm | +-0.2 mm |
| `jig_t` | 3.5 mm | S1 Fig. 2A (stated): 3.5 mm | +-0.1 mm |
| `pin_dia` | 2 mm | S1 Fig. 2A (stated): 2 mm pin holes, 15 mm from each end | +-0.1 mm |
| `pin_off` | 15 mm | S1 Fig. 2A (stated): pin holes 15 mm from each end | +-0.5 mm |
| `drill_dia` | 2.5 mm | S1 Fig. 1 (stated): 2.5 mm drill hole through the plate-hole guides | +-0.05 mm |
| `hole_pitch` | 12 mm | S1 text (stated): small DCP hole center distance 12 mm | +-0.1 mm |
| `block_w` | 15.2 mm | S1 Fig. 2A (stated) | +-0.2 mm |
| `block_l` | 17.6 mm | S1 Fig. 2A (stated) | +-0.2 mm |
| `slot_w` | 1.2 mm | S1 Fig. 2A (stated): slots for the 1.2 mm saw blade (drawn 1.2 mm) | +-0.05 mm |
| `septum` | 0.6 mm | S1 Fig. 2A (stated): 0.6 mm septum between the slots | +-0.05 mm |
| `slope_deg` | 60 deg | S1 Fig. 1 (stated): osteotomy slope 60 deg | +-1 deg |
| `block_h` | 10.5 mm | est.: height of the block seen against the jig in the Fig. 4 render | +-3 mm |
| `wire_dia` | 1.6 mm | S1 text (stated): 1.6 mm K-wires | +-0.05 mm |
| `tower_h` | 7 mm | est.: K-wire tower height from the Fig. 4 render (jig thickness 3.5 mm for scale) | +-3 mm |
| `tower_od` | 4.5 mm | est.: wall around the 1.6 mm wire bore, from the render | +-1 mm |

## What the evidence pins down

- main jig is 76 x 15.2 x 3.5 mm (a 6-hole DCP length); the block is 15.2 wide x 17.6 long (S1 Fig. 2A)
- two 1.2 mm saw slots 0.6 mm apart on a 60 deg slope (S1)
- 1.6 mm K-wires, 2.5 mm drill (S1)

## Still guessed

- tower and seat geometry of the 5th version
- the second block's slot offsets
- locking screw, K-wire guide and fixator (not modeled)
- build orientation and supports (Fig. 5 shows parts on the plate)
- **Plausible, not from evidence:** the central block seat pocket (2.5 mm deep) and the four K-wire towers
- **Plausible, not from evidence:** the positions of the four 2.5 mm drill-guide holes (set by the 12 mm plate pitch)
- **Plausible, not from evidence:** block height 10.5 mm
- **Plausible, not from evidence:** the block drawn beside the jig, not seated (as printed, Fig. 6)
- **Plausible, not from evidence:** the saw slots drawn as straight slots, no entry chamfer

## Model and FT-1

- Bounding box 76.0 × 36.4 × 10.5 mm, volume 6.2 cm³ (49.1 g in 316L by handbook density; 16.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.05 (up axis z, height 10.5 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.462 (up axis z, height 10.5 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.273 (up axis y, height 36.4 mm)
- Fine features: none flagged
- Full-size section that fits: the cutting block at full size (17.6 x 15.2 x 10.5 mm), or the whole jig plate lengthwise on the T3 plate

## Printing it on FT-1

The jig plate is 76 mm long, so it lies on the T3 plate (108 x 47 mm) at full size; with the block beside it the set is
76 x 37 x 10.5 mm and fits whole. The 0.6 mm septum is above FT-1's 0.40 mm 'near the limit' line, and the 1.2 mm
slots and 1.6 mm bores are well above its hole limits. Print the plate flat with the towers up; the block with its
slots standing along z needs no supports. 316L is the real alloy family and FT-1's stand-in.
