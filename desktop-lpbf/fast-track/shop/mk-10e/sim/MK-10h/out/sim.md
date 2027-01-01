# MK-10h nut block (decision 4, Jan 1): G-code simulation

Simulated by `shop/sim/gsim.py` on 2027-01-01 08:15 UTC: voxels 0.400 mm (grid 66x66x62, 0.3 M voxels), Haas DM-1. This is a simulation of the programs, not a record of a cut.

## Verdict

- PASS: 0 collision events, 0 rapids into stock, 0 A moves with the tool in the way, 0 axes outside travel, 0 holder/nose bodies within 5 mm of the table, 0 cutting lines with the spindle off.
- Gouges: 88.64 mm3 in all, deepest 0.35 mm (voxel 0.40 mm); material left: thickest 0.00 mm.

## Setups

| Setup | Program | Moves | Feed / rapid (m) | Run time (min) | Removed (cm3) | Collisions | Rapids into stock | Sim (s) |
|---|---|---|---|---|---|---|---|---|
| A | `MK-10h_A.nc` | 277 | 0.61 / 3.76 | 1.6 | 2.40 | 0 | 0 | 1 |
| B | `MK-10h_B.nc` | 14 | 0.10 / 1.12 | 0.2 | 0.50 | 0 | 0 | 1 |

### Setup A: the bottom up (DM-1 vise): face, 2 x M4, the bore, the nut pocket

Run time 1.6 min: feeds 1.2, rapids 0.1, 6 tool changes 0.3, dwells 0.0, A indexes 0.0 (min).
Tools: T5 T5 1/4 in. 90 deg spot drill; T15 T15 2 in. face mill; T16 T16 3.3 mm jobber drill (M4 tap drill); T18 T18 M4 x 0.7 spiral flute bottoming tap (blind holes), tapping collet; T22 T22 1/4 in. 3-flute end mill, 1 in. flutes (long); T24 T24 5.0 mm jobber drill.

No collisions.

Minimum clearances (mm, line):

| Body | parallels 1/8 in. | stock | vise fixed jaw | vise moving jaw | table |
|---|---|---|---|---|---|
| cutter (G00) |  | 1.00 (69) |  |  |  |
| cutter | 6.06 (214) |  | 2.00 (46) | 2.10 (47) | 125.7 (58) |
| shank | 24.62 (46) | 1.60 (47) | 12.78 (46) | 12.80 (47) | 152.3 (46) |
| holder | 29.02 (11) | 5.03 (11) | 17.02 (11) | 17.02 (10) | 156.7 (10) |
| spindle nose | 97.97 (210) | 74.95 (210) | 85.97 (210) | 85.97 (210) | 225.7 (210) |

Machine travel (tip X and Y, gauge line Z): X -299.0 to -209.0 inside; Y -211.5 to -194.5 inside; Z_gauge -270.3 to 0.0 inside.

Lines that removed target voxels (deepest first): 46 (812 vox, 0.37 mm); 47 (522 vox, 0.37 mm); 71 (3 vox, 0.20 mm); 78 (2 vox, 0.20 mm); 85 (3 vox, 0.20 mm); 92 (2 vox, 0.20 mm); 99 (2 vox, 0.20 mm); 106 (3 vox, 0.20 mm) (23 lines in all).

### Setup B: the top up: face to length, the bore's chamfer

Run time 0.2 min: feeds 0.1, rapids 0.0, 2 tool changes 0.1, dwells 0.0, A indexes 0.0 (min).
Tools: T5 T5 1/4 in. 90 deg spot drill; T15 T15 2 in. face mill.

No collisions.

Minimum clearances (mm, line):

| Body | stock | vise fixed jaw | vise moving jaw | table |
|---|---|---|---|---|
| cutter (G00) | 5.50 (20) |  |  |  |
| cutter |  | 10.05 (10) | 10.05 (9) | 146.8 (20) |
| shank | 7.00 (20) | 19.43 (20) | 19.48 (20) | 156.8 (20) |
| holder | 5.03 (10) | 16.05 (10) | 16.05 (9) | 155.8 (9) |
| spindle nose | 82.00 (20) | 92.05 (20) | 92.05 (20) | 231.8 (20) |

Machine travel (tip X and Y, gauge line Z): X -299.0 to -209.0 inside; Y -203.0 to -203.0 inside; Z_gauge -264.2 to 0.0 inside.

## Stills and video

Stills: `stills/A_end.png`, `stills/A_min_holder_clearance.png`, `stills/B_end.png`, `stills/B_min_holder_clearance.png`.

## The finished piece against the target

Blank 15.24 cm3, target 12.43 cm3, left after all setups 12.34 cm3; removed 2.90 of 2.81 cm3 expected (103.2%).

- Gouges (target voxels removed): 1385 voxels, 88.64 mm3; deepest 0.35 mm at part [-7.3, -10.1, 11.225]; deeper than one voxel: 0 voxels (0.00 mm3).
- Material left (stock voxels outside the target): 0 voxels, 0.00 mm3; thickest 0.00 mm at part -; thicker than one voxel: 0 voxels (0.00 mm3).

## How exact this is

- Voxels: a voxel is stock or target if its center is inside the mesh, so every surface is good to half a voxel. Gouge depth and leftover thickness: the exact distance from the target mesh to the center of the deepest removed target voxel (the thickest stock voxel left), among the 64 a distance transform ranks first. The true value lies between that and one voxel more; results under one voxel are at the noise level of the grid.
- Removal is exact for the tool shapes given (flat, bull, ball, cone, a tap as a cylinder) on straight and vertical moves; arcs are split into chords (sagitta under 0.05 mm) and ramps into steps at most 0.1 mm deep.
- The cutter on G00 moves ("cutter (G00)") is checked for material under its footprint only (the rapid's height above the stock; RAPID INTO STOCK if it goes in); pure G00 retracts are checked for overlap only.
- Clearances and collisions use WCS height maps of the stock and each fixture (column spacing = voxel size, material taken as solid below its top) against each tool body as a vertical cylinder swept along each piece: continuous along the path, exact in Z for cut surfaces, half a voxel for surfaces voxelized at the start of a setup or A index. Undercuts in a fixture or the stock are filled in (conservative: clearances can only read low).
- A moves: a full-turn bound on the radius of the stock and rotary fixtures over the tool's X range; when that bound is not met, the index is sampled every 0.5 mm of arc and tested against stock voxels and fixture vertices.
- Rapids are straight lines at 25400 mm/min (Haas dogleg rapids are not modeled); A indexes at 100.0 deg/s; tool changes 3.0 s; Setting 22 (G73/G83 delta) 1.27 mm.
- Downsampled only in the video: the stock there is re-meshed from a block average of the voxels. All checks run on the full grid.
