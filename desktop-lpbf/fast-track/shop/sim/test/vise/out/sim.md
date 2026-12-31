# gsim self-test (vise): G-code simulation

Simulated by `shop/sim/gsim.py` on 2026-12-31 17:14 UTC: voxels 0.400 mm (grid 152x152x65, 1.5 M voxels), Haas VF-4. This is a simulation of the programs, not a record of a cut.

## Verdict

- FAIL: 2 collision events, 0 rapids into stock, 0 A moves with the tool in the way, 0 axes outside travel, 0 holder/nose bodies within 5 mm of the table, 0 cutting lines with the spindle off.
- B line 7: holder hits vise fixed jaw, 9.00 mm deep (G00 Z-60.).
- B line 8: holder hits vise fixed jaw, 9.00 mm deep (G00 Z25.).
- Gouges: 0.00 mm3 in all, deepest 0.00 mm (voxel 0.40 mm); material left: thickest 0.00 mm.

## Setups

| Setup | Program | Moves | Feed / rapid (m) | Run time (min) | Removed (cm3) | Collisions | Rapids into stock | Sim (s) |
|---|---|---|---|---|---|---|---|---|
| A | `A.nc` | 69 | 0.56 / 4.39 | 1.5 | 7.67 | 0 | 0 | 12 |
| B | `B.nc` | 6 | 0.00 / 1.17 | 0.1 | 0.00 | 2 | 0 | 9 |

### Setup A: face, pocket, spot and drill (block in the vise)

Run time 1.5 min: feeds 1.1, rapids 0.2, 4 tool changes 0.2, dwells 0.0, A indexes 0.0 (min).
Tools: T1 2 in. face mill; T2 1/2 in. flat end mill; T3 10 mm 90 deg spot drill; T4 5 mm jobber drill.

No collisions.

Minimum clearances (mm, line):

| Body | stock | vise fixed jaw | vise moving jaw | table |
|---|---|---|---|---|
| cutter (G00) | 1.27 (52) |  |  |  |
| cutter |  | 8.00 (10) | 8.00 (8) | 143.5 (52) |
| shank | 5.96 (9) | 14.00 (10) | 14.00 (8) | 166.0 (8) |
| holder | 32.00 (45) | 43.31 (36) | 43.33 (38) | 192.0 (45) |
| spindle nose | 78.50 (52) | 86.50 (52) | 86.50 (52) | 238.5 (52) |

Machine travel (tip X and Y, gauge line Z): X -700.0 to -570.0 inside; Y -269.0 to -239.0 inside; Z_gauge -521.5 to 0.0 inside.

### Setup B: deliberate crash, the holder rapids into the fixed jaw

Run time 0.1 min: feeds 0.0, rapids 0.0, 1 tool changes 0.1, dwells 0.0, A indexes 0.0 (min).
Tools: T2 1/2 in. flat end mill.

**COLLISIONS (2):**

| Line | N | Body | Hit | Depth (mm) | Tip (WCS) | Move | Operation |
|---|---|---|---|---|---|---|---|
| 7 |  | holder | vise fixed jaw | 9.00 | 0.00, 52.00, -60.00 | G00 | RAPID THE HOLDER INTO THE FIXED JAW |
| 8 |  | holder | vise fixed jaw | 9.00 | 0.00, 52.00, -60.00 | G00 | RAPID THE HOLDER INTO THE FIXED JAW |

Minimum clearances (mm, line):

| Body | stock | vise fixed jaw | vise moving jaw | table |
|---|---|---|---|---|
| cutter (G00) | > 150 (5) |  |  |  |
| cutter |  | 0.65 (7) | 75.65 (7) | 100.0 (7) |
| shank | 15.85 (7) | 0.65 (7) | 75.65 (7) | 125.4 (7) |
| holder | 6.20 (7) | 0.00 (7) | 60.12 (7) | 140.0 (7) |
| spindle nose | 40.00 (7) | 48.00 (7) | 49.48 (7) | 200.0 (7) |

Machine travel (tip X and Y, gauge line Z): X -635.0 to -635.0 inside; Y -254.0 to -202.0 inside; Z_gauge -560.0 to 0.0 inside.

## Stills and video

Stills: `stills/A_end.png`, `stills/A_min_holder_clearance.png`, `stills/B_end.png`, `stills/B_min_holder_clearance.png`.
Video: `gsim_self-test_vise.mp4`, 29.8 s at 30 fps (0.22 MB); per setup [13.8, 10.0] s of video, sped up [6.4, 1.0] times.

## The finished piece against the target

Blank 89.28 cm3, target 81.61 cm3, left after all setups 81.61 cm3; removed 7.67 of 7.67 cm3 expected (100.0%).

- Gouges (target voxels removed): 0 voxels, 0.00 mm3; deepest 0.00 mm at part -; deeper than one voxel: 0 voxels (0.00 mm3).
- Material left (stock voxels outside the target): 0 voxels, 0.00 mm3; thickest 0.00 mm at part -; thicker than one voxel: 0 voxels (0.00 mm3).

## How exact this is

- Voxels: a voxel is stock or target if its center is inside the mesh, so every surface is good to half a voxel. Gouge depth and leftover thickness: the exact distance from the target mesh to the center of the deepest removed target voxel (the thickest stock voxel left), among the 64 a distance transform ranks first. The true value lies between that and one voxel more; results under one voxel are at the noise level of the grid.
- Removal is exact for the tool shapes given (flat, bull, ball, cone, a tap as a cylinder) on straight and vertical moves; arcs are split into chords (sagitta under 0.05 mm) and ramps into steps at most 0.1 mm deep.
- The cutter on G00 moves ("cutter (G00)") is checked for material under its footprint only (the rapid's height above the stock; RAPID INTO STOCK if it goes in); pure G00 retracts are checked for overlap only.
- Clearances and collisions use WCS height maps of the stock and each fixture (column spacing = voxel size, material taken as solid below its top) against each tool body as a vertical cylinder swept along each piece: continuous along the path, exact in Z for cut surfaces, half a voxel for surfaces voxelized at the start of a setup or A index. Undercuts in a fixture or the stock are filled in (conservative: clearances can only read low).
- A moves: a full-turn bound on the radius of the stock and rotary fixtures over the tool's X range; when that bound is not met, the index is sampled every 0.5 mm of arc and tested against stock voxels and fixture vertices.
- Rapids are straight lines at 25400 mm/min (Haas dogleg rapids are not modeled); A indexes at 100.0 deg/s; tool changes 3.0 s; Setting 22 (G73/G83 delta) 1.27 mm.
- Downsampled only in the video: the stock there is re-meshed from a block average of the voxels. All checks run on the full grid.
