# MK-10g switch fin (decision 4, Jan 1): G-code simulation

Simulated by `shop/sim/gsim.py` on 2027-01-01 08:15 UTC: voxels 0.400 mm (grid 34x242x82, 0.7 M voxels), Haas DM-1. This is a simulation of the programs, not a record of a cut.

## Verdict

- PASS: 0 collision events, 0 rapids into stock, 0 A moves with the tool in the way, 0 axes outside travel, 0 holder/nose bodies within 5 mm of the table, 0 cutting lines with the spindle off.
- Gouges: 276.74 mm3 in all, deepest 0.29 mm (voxel 0.40 mm); material left: thickest 0.00 mm.

## Setups

| Setup | Program | Moves | Feed / rapid (m) | Run time (min) | Removed (cm3) | Collisions | Rapids into stock | Sim (s) |
|---|---|---|---|---|---|---|---|---|
| A | `MK-10g_A.nc` | 157 | 0.28 / 2.57 | 0.9 | 0.63 | 0 | 0 | 1 |
| B | `MK-10g_B.nc` | 77 | 0.12 / 2.04 | 0.5 | 0.30 | 0 | 0 | 1 |

### Setup A: on its side (DM-1 vise): the switches' 4 x M4 through

Run time 0.9 min: feeds 0.7, rapids 0.1, 3 tool changes 0.1, dwells 0.0, A indexes 0.0 (min).
Tools: T5 T5 1/4 in. 90 deg spot drill; T16 T16 3.3 mm jobber drill (M4 tap drill); T17 T17 M4 x 0.7 spiral point tap (through holes), tapping collet.

No collisions.

Minimum clearances (mm, line):

| Body | stock | two 1/2 in. bars across the bed | vise fixed jaw | vise moving jaw | table |
|---|---|---|---|---|---|
| cutter (G00) | 1.27 (25) |  |  |  |  |
| cutter |  | 15.07 (40) | 2.55 (41) | 2.90 (42) | 128.2 (39) |
| shank | 0.00 (39) | 18.37 (40) | 2.96 (41) | 3.27 (42) | 141.2 (39) |
| holder | 27.81 (25) | 40.73 (26) | 31.61 (26) | 31.61 (25) | 171.3 (28) |
| spindle nose | 80.81 (25) | 93.61 (25) | 84.61 (25) | 84.61 (25) | 224.3 (28) |

Machine travel (tip X and Y, gauge line Z): X -261.0 to -214.0 inside; Y -213.9 to -191.9 inside; Z_gauge -271.7 to 0.0 inside.

Lines that removed target voxels (deepest first): 39 (704 vox, 0.20 mm); 40 (704 vox, 0.20 mm); 41 (704 vox, 0.20 mm); 42 (704 vox, 0.20 mm) (4 lines in all).

### Setup B: the bottom up: the lid's 2 x M4 x 10

Run time 0.5 min: feeds 0.3, rapids 0.1, 3 tool changes 0.1, dwells 0.0, A indexes 0.0 (min).
Tools: T5 T5 1/4 in. 90 deg spot drill; T16 T16 3.3 mm jobber drill (M4 tap drill); T18 T18 M4 x 0.7 spiral flute bottoming tap (blind holes), tapping collet.

No collisions.

Minimum clearances (mm, line):

| Body | parallels | stock | vise fixed jaw | vise moving jaw | table |
|---|---|---|---|---|---|
| cutter (G00) |  | 1.27 (22) |  |  |  |
| cutter | 19.79 (22) |  | 4.17 (34) | 4.26 (34) | 138.5 (22) |
| shank | 33.36 (34) | 1.60 (34) | 13.98 (34) | 14.01 (34) | 153.1 (35) |
| holder | 60.55 (10) | 28.80 (10) | 40.55 (10) | 40.55 (10) | 180.2 (10) |
| spindle nose | 113.76 (22) | 82.01 (22) | 93.76 (22) | 93.76 (22) | 233.5 (22) |

Machine travel (tip X and Y, gauge line Z): X -288.0 to -236.0 inside; Y -203.0 to -203.0 inside; Z_gauge -262.5 to 0.0 inside.

Lines that removed target voxels (deepest first): 34 (754 vox, 0.37 mm); 35 (754 vox, 0.37 mm) (2 lines in all).

## Stills and video

Stills: `stills/A_end.png`, `stills/A_min_holder_clearance.png`, `stills/B_end.png`, `stills/B_min_holder_clearance.png`.

## The finished piece against the target

Blank 38.83 cm3, target 38.17 cm3, left after all setups 37.90 cm3; removed 0.93 of 0.66 cm3 expected (142.2%).

- Gouges (target voxels removed): 4324 voxels, 276.74 mm3; deepest 0.29 mm at part [-1.35, 12.6, 0.6]; deeper than one voxel: 0 voxels (0.00 mm3).
- Material left (stock voxels outside the target): 0 voxels, 0.00 mm3; thickest 0.00 mm at part -; thicker than one voxel: 0 voxels (0.00 mm3).

## How exact this is

- Voxels: a voxel is stock or target if its center is inside the mesh, so every surface is good to half a voxel. Gouge depth and leftover thickness: the exact distance from the target mesh to the center of the deepest removed target voxel (the thickest stock voxel left), among the 64 a distance transform ranks first. The true value lies between that and one voxel more; results under one voxel are at the noise level of the grid.
- Removal is exact for the tool shapes given (flat, bull, ball, cone, a tap as a cylinder) on straight and vertical moves; arcs are split into chords (sagitta under 0.05 mm) and ramps into steps at most 0.1 mm deep.
- The cutter on G00 moves ("cutter (G00)") is checked for material under its footprint only (the rapid's height above the stock; RAPID INTO STOCK if it goes in); pure G00 retracts are checked for overlap only.
- Clearances and collisions use WCS height maps of the stock and each fixture (column spacing = voxel size, material taken as solid below its top) against each tool body as a vertical cylinder swept along each piece: continuous along the path, exact in Z for cut surfaces, half a voxel for surfaces voxelized at the start of a setup or A index. Undercuts in a fixture or the stock are filled in (conservative: clearances can only read low).
- A moves: a full-turn bound on the radius of the stock and rotary fixtures over the tool's X range; when that bound is not met, the index is sampled every 0.5 mm of arc and tested against stock voxels and fixture vertices.
- Rapids are straight lines at 25400 mm/min (Haas dogleg rapids are not modeled); A indexes at 100.0 deg/s; tool changes 3.0 s; Setting 22 (G73/G83 delta) 1.27 mm.
- Downsampled only in the video: the stock there is re-meshed from a block average of the voxels. All checks run on the full grid.
