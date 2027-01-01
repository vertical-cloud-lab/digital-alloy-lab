# MK-10e knob bracket, +x (decision 4, Jan 1): G-code simulation

Simulated by `shop/sim/gsim.py` on 2027-01-01 08:18 UTC: voxels 0.400 mm (grid 257x256x129, 8.5 M voxels), Haas DM-1. This is a simulation of the programs, not a record of a cut.

## Verdict

- PASS: 0 collision events, 0 rapids into stock, 0 A moves with the tool in the way, 0 axes outside travel, 0 holder/nose bodies within 5 mm of the table, 0 cutting lines with the spindle off.
- Gouges: 312.45 mm3 in all, deepest 0.30 mm (voxel 0.40 mm); material left: thickest 0.23 mm.

## Setups

| Setup | Program | Moves | Feed / rapid (m) | Run time (min) | Removed (cm3) | Collisions | Rapids into stock | Sim (s) |
|---|---|---|---|---|---|---|---|---|
| A | `MK-10e_A.nc` | 9560 | 30.20 / 17.77 | 23.4 | 399.10 | 0 | 0 | 29 |
| B | `MK-10e_B.nc` | 110 | 1.68 / 3.70 | 1.8 | 69.99 | 0 | 0 | 2 |
| C | `MK-10e_C.nc` | 76 | 0.07 / 1.53 | 0.3 | 0.38 | 0 | 0 | 2 |

### Setup A: the top side in the vise (DM-1): face, rough, finish, the bore, the rail's holes

Run time 23.4 min: feeds 22.3, rapids 0.7, 8 tool changes 0.4, dwells 0.0, A indexes 0.0 (min).
Tools: T5 T5 1/4 in. 90 deg spot drill; T15 T15 2 in. face mill; T16 T16 3.3 mm jobber drill (M4 tap drill); T18 T18 M4 x 0.7 spiral flute bottoming tap (blind holes), tapping collet; T21 T21 1/2 in. 3-flute end mill, 2 in. flutes (long); T24 T24 5.0 mm jobber drill.

No collisions.

Minimum clearances (mm, line):

| Body | parallels | stock | vise fixed jaw | vise moving jaw | table |
|---|---|---|---|---|---|
| cutter (G00) |  | 1.00 (44) |  |  |  |
| cutter | 6.50 (8270) |  | 1.50 (8271) | 1.50 (8270) | 139.2 (9485) |
| shank | 33.92 (9509) | 0.00 (9508) | 30.21 (9509) | 52.04 (9462) | 168.5 (9508) |
| holder | 56.50 (14) | 5.70 (14) | 51.50 (14) | 51.50 (12) | 191.2 (12) |
| spindle nose | 112.65 (9462) | 62.15 (9462) | 107.65 (9462) | 107.65 (9462) | 247.3 (9462) |

Machine travel (tip X and Y, gauge line Z): X -344.0 to -164.0 inside; Y -273.0 to -146.8 inside; Z_gauge -248.7 to 0.0 inside.

Lines that removed target voxels (deepest first): 8817 (107 vox, 0.20 mm); 8845 (3175 vox, 0.20 mm); 8954 (41 vox, 0.20 mm); 9104 (39 vox, 0.20 mm); 9508 (759 vox, 0.20 mm); 9509 (759 vox, 0.20 mm) (6 lines in all).

### Setup B: turned over in soft jaws on the plate's x faces: face the skin off, the pin hole

Run time 1.8 min: feeds 1.5, rapids 0.1, 3 tool changes 0.1, dwells 0.0, A indexes 0.0 (min).
Tools: T5 T5 1/4 in. 90 deg spot drill; T15 T15 2 in. face mill; T25 T25 2.5 mm jobber drill.

No collisions.

Minimum clearances (mm, line):

| Body | soft jaws on the plate's x faces | stock | table |
|---|---|---|---|
| cutter (G00) |  | 1.27 (75) |  |
| cutter | 0.50 (42) |  | 126.1 (75) |
| shank | 39.10 (64) | 9.20 (64) | 149.4 (64) |
| holder | 6.50 (42) | 3.00 (13) | 146.2 (42) |
| spindle nose | 76.37 (75) | 75.87 (75) | 216.1 (75) |

Machine travel (tip X and Y, gauge line Z): X -344.0 to -164.0 inside; Y -237.0 to -169.0 inside; Z_gauge -279.9 to 0.0 inside.

### Setup C: the bottom face on an angle plate, the seat up: the 2 pad holes

Run time 0.3 min: feeds 0.2, rapids 0.1, 2 tool changes 0.1, dwells 0.0, A indexes 0.0 (min).
Tools: T5 T5 1/4 in. 90 deg spot drill; T26 T26 4.2 mm jobber drill.

No collisions.

Minimum clearances (mm, line):

| Body | angle plate (the bottom face on it) | stock | strap clamp 1 on the plate's top | strap clamp 2 on the plate's top | table | table |
|---|---|---|---|---|---|---|
| cutter (G00) |  | 1.27 (23) |  |  |  |  |
| cutter | 11.79 (11) |  | 20.58 (23) | 51.30 (23) | 134.16 (23) | 123.7 (24) |
| shank | 14.58 (11) | 8.35 (11) | 43.09 (11) | 73.53 (11) | > 150 (11) | 148.5 (11) |
| holder | 28.81 (11) | 27.03 (11) | 62.57 (11) | 91.77 (11) | > 150 (11) | 168.5 (11) |
| spindle nose | 83.80 (11) | 82.03 (11) | 117.57 (11) | 146.57 (11) | > 150 (11) | 223.5 (11) |

Machine travel (tip X and Y, gauge line Z): X -254.0 to -219.0 inside; Y -203.0 to -203.0 inside; Z_gauge -272.5 to 0.0 inside.

Lines that removed target voxels (deepest first): 23 (1 vox, 0.20 mm); 24 (1 vox, 0.20 mm) (2 lines in all).

## Stills and video

Stills: `stills/A_end.png`, `stills/A_min_holder_clearance.png`, `stills/B_end.png`, `stills/B_min_holder_clearance.png`, `stills/C_end.png`, `stills/C_min_holder_clearance.png`.

## The finished piece against the target

Blank 524.39 cm3, target 55.23 cm3, left after all setups 54.92 cm3; removed 469.47 of 469.16 cm3 expected (100.1%).

- Gouges (target voxels removed): 4882 voxels, 312.45 mm3; deepest 0.30 mm at part [100.4, 116.419, 13.5]; deeper than one voxel: 0 voxels (0.00 mm3).
- Material left (stock voxels outside the target): 57 voxels, 3.65 mm3; thickest 0.23 mm at part [54.8, 91.219, 13.9]; thicker than one voxel: 0 voxels (0.00 mm3).

## How exact this is

- Voxels: a voxel is stock or target if its center is inside the mesh, so every surface is good to half a voxel. Gouge depth and leftover thickness: the exact distance from the target mesh to the center of the deepest removed target voxel (the thickest stock voxel left), among the 64 a distance transform ranks first. The true value lies between that and one voxel more; results under one voxel are at the noise level of the grid.
- Removal is exact for the tool shapes given (flat, bull, ball, cone, a tap as a cylinder) on straight and vertical moves; arcs are split into chords (sagitta under 0.05 mm) and ramps into steps at most 0.1 mm deep.
- The cutter on G00 moves ("cutter (G00)") is checked for material under its footprint only (the rapid's height above the stock; RAPID INTO STOCK if it goes in); pure G00 retracts are checked for overlap only.
- Clearances and collisions use WCS height maps of the stock and each fixture (column spacing = voxel size, material taken as solid below its top) against each tool body as a vertical cylinder swept along each piece: continuous along the path, exact in Z for cut surfaces, half a voxel for surfaces voxelized at the start of a setup or A index. Undercuts in a fixture or the stock are filled in (conservative: clearances can only read low).
- A moves: a full-turn bound on the radius of the stock and rotary fixtures over the tool's X range; when that bound is not met, the index is sampled every 0.5 mm of arc and tested against stock voxels and fixture vertices.
- Rapids are straight lines at 25400 mm/min (Haas dogleg rapids are not modeled); A indexes at 100.0 deg/s; tool changes 3.0 s; Setting 22 (G73/G83 delta) 1.27 mm.
- Downsampled only in the video: the stock there is re-meshed from a block average of the voxels. All checks run on the full grid.
