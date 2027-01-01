# MK-10f key slide (decision 4, Jan 1): G-code simulation

Simulated by `shop/sim/gsim.py` on 2027-01-01 08:15 UTC: voxels 0.400 mm (grid 170x161x161, 4.4 M voxels), Haas DM-1. This is a simulation of the programs, not a record of a cut.

## Verdict

- PASS: 0 collision events, 0 rapids into stock, 0 A moves with the tool in the way, 0 axes outside travel, 0 holder/nose bodies within 5 mm of the table, 0 cutting lines with the spindle off.
- Gouges: 100.35 mm3 in all, deepest 0.31 mm (voxel 0.40 mm); material left: thickest 0.00 mm.

## Setups

| Setup | Program | Moves | Feed / rapid (m) | Run time (min) | Removed (cm3) | Collisions | Rapids into stock | Sim (s) |
|---|---|---|---|---|---|---|---|---|
| A | `MK-10f_A.nc` | 250 | 0.99 / 0.58 | 2.1 | 2.11 | 0 | 0 | 1 |
| B | `MK-10f_B.nc` | 109 | 0.18 / 2.14 | 0.7 | 0.32 | 0 | 0 | 1 |

### Setup A: the top leg up (DM-1 vise): the slot

Run time 2.1 min: feeds 2.0, rapids 0.0, 1 tool changes 0.1, dwells 0.0, A indexes 0.0 (min).
Tools: T23 T23 3/16 in. 2-flute end mill.

No collisions.

Minimum clearances (mm, line):

| Body | parallel under the upright's foot | stock | vise fixed jaw (on the upright's outer face) | vise moving jaw (on the top leg's edge) | table |
|---|---|---|---|---|---|
| cutter (G00) |  | 0.90 (11) |  |  |  |
| cutter | 66.73 (263) |  | 41.45 (13) | 15.65 (26) | 133.6 (264) |
| shank | 77.84 (263) | 5.95 (253) | 41.96 (263) | 16.96 (250) | 146.2 (237) |
| holder | 82.82 (263) | 15.25 (237) | 35.56 (263) | 16.96 (250) | 155.6 (264) |
| spindle nose | 141.85 (237) | 78.25 (237) | 78.85 (237) | 78.85 (237) | 218.6 (264) |

Machine travel (tip X and Y, gauge line Z): X -279.7 to -228.3 inside; Y -203.0 to -189.5 inside; Z_gauge -277.4 to 0.0 inside.

### Setup B: the upright flat: the key's 4 x M4 through

Run time 0.7 min: feeds 0.4, rapids 0.1, 3 tool changes 0.1, dwells 0.0, A indexes 0.0 (min).
Tools: T5 T5 1/4 in. 90 deg spot drill; T16 T16 3.3 mm jobber drill (M4 tap drill); T17 T17 M4 x 0.7 spiral point tap (through holes), tapping collet.

No collisions.

Minimum clearances (mm, line):

| Body | parallels | stock | vise fixed jaw (an end) | vise moving jaw (the other end) | table |
|---|---|---|---|---|---|
| cutter (G00) |  | 1.27 (24) |  |  |  |
| cutter | 19.40 (40) |  | 21.43 (11) | 21.52 (13) | 110.8 (38) |
| shank | 22.06 (40) | 4.10 (41) | 21.43 (11) | 21.52 (13) | 123.8 (38) |
| holder | 35.92 (12) | 12.63 (13) | 13.78 (11) | 13.85 (13) | 148.5 (10) |
| spindle nose | 90.15 (10) | 26.55 (10) | 63.80 (10) | 63.80 (10) | 203.5 (10) |

Machine travel (tip X and Y, gauge line Z): X -262.7 to -245.3 inside; Y -229.2 to -203.0 inside; Z_gauge -292.5 to 0.0 inside.

Lines that removed target voxels (deepest first): 38 (416 vox, 0.37 mm); 41 (384 vox, 0.37 mm); 39 (416 vox, 0.20 mm); 40 (352 vox, 0.20 mm) (4 lines in all).

## Stills and video

Stills: `stills/A_end.png`, `stills/A_min_holder_clearance.png`, `stills/B_end.png`, `stills/B_min_holder_clearance.png`.

## The finished piece against the target

Blank 52.21 cm3, target 49.89 cm3, left after all setups 49.79 cm3; removed 2.42 of 2.32 cm3 expected (104.3%).

- Gouges (target voxels removed): 1568 voxels, 100.35 mm3; deepest 0.31 mm at part [40.6, 5.0, -44.1]; deeper than one voxel: 0 voxels (0.00 mm3).
- Material left (stock voxels outside the target): 0 voxels, 0.00 mm3; thickest 0.00 mm at part -; thicker than one voxel: 0 voxels (0.00 mm3).

## How exact this is

- Voxels: a voxel is stock or target if its center is inside the mesh, so every surface is good to half a voxel. Gouge depth and leftover thickness: the exact distance from the target mesh to the center of the deepest removed target voxel (the thickest stock voxel left), among the 64 a distance transform ranks first. The true value lies between that and one voxel more; results under one voxel are at the noise level of the grid.
- Removal is exact for the tool shapes given (flat, bull, ball, cone, a tap as a cylinder) on straight and vertical moves; arcs are split into chords (sagitta under 0.05 mm) and ramps into steps at most 0.1 mm deep.
- The cutter on G00 moves ("cutter (G00)") is checked for material under its footprint only (the rapid's height above the stock; RAPID INTO STOCK if it goes in); pure G00 retracts are checked for overlap only.
- Clearances and collisions use WCS height maps of the stock and each fixture (column spacing = voxel size, material taken as solid below its top) against each tool body as a vertical cylinder swept along each piece: continuous along the path, exact in Z for cut surfaces, half a voxel for surfaces voxelized at the start of a setup or A index. Undercuts in a fixture or the stock are filled in (conservative: clearances can only read low).
- A moves: a full-turn bound on the radius of the stock and rotary fixtures over the tool's X range; when that bound is not met, the index is sampled every 0.5 mm of arc and tested against stock voxels and fixture vertices.
- Rapids are straight lines at 25400 mm/min (Haas dogleg rapids are not modeled); A indexes at 100.0 deg/s; tool changes 3.0 s; Setting 22 (G73/G83 delta) 1.27 mm.
- Downsampled only in the video: the stock there is re-meshed from a block average of the voxels. All checks run on the full grid.
