# gsim self-test (rotary): G-code simulation

Simulated by `shop/sim/gsim.py` on 2026-12-31 17:16 UTC: voxels 0.400 mm (grid 190x102x102, 2.0 M voxels), Haas VF-4. This is a simulation of the programs, not a record of a cut.

## Verdict

- FAIL: 0 collision events, 0 rapids into stock, 2 A moves with the tool in the way, 0 axes outside travel, 0 holder/nose bodies within 5 mm of the table, 0 cutting lines with the spindle off.
- Gouges: 0.00 mm3 in all, deepest 0.00 mm (voxel 0.40 mm); material left: thickest 0.00 mm.

## Setups

| Setup | Program | Moves | Feed / rapid (m) | Run time (min) | Removed (cm3) | Collisions | Rapids into stock | Sim (s) |
|---|---|---|---|---|---|---|---|---|
| R | `R.nc` | 34 | 0.03 / 1.24 | 0.3 | 0.42 | 0 | 0 | 1 |

### Setup R: holes at A0 and A90, then an A index with the drill too low

Run time 0.3 min: feeds 0.2, rapids 0.0, 1 tool changes 0.1, dwells 0.0, A indexes 0.0 (min).
Tools: T4 5 mm jobber drill.

No collisions.

A moves: 3, 2 with the tool in the way: line 20 90.0->135.0 [{'body': 'cutter', 'hit': 'stock', 'at_deg': 111.06}]; line 21 135.0->90.0 [{'body': 'cutter', 'hit': 'stock', 'at_deg': 135.0}].
Smallest full-turn radial clearance during A moves: stock -6.3 mm (line 20), chuck 50.8 mm (line 20).

Minimum clearances (mm, line):

| Body | chuck | stock | table |
|---|---|---|---|
| cutter (G00) |  | 1.27 (8) |  |
| cutter | 29.22 (15) |  | 160.9 (15) |
| shank | 29.57 (15) | 24.50 (8) | 196.9 (15) |
| holder | 24.80 (15) | 38.50 (8) | 210.9 (15) |
| spindle nose | 43.50 (15) | 83.50 (8) | 255.9 (15) |

Machine travel (tip X and Y, gauge line Z): X -645.0 to -625.0 inside; Y -254.0 to -254.0 inside; Z_gauge -504.1 to 0.0 inside; A 0 to 135.

## Stills and video

Stills: `stills/R_end.png`, `stills/R_min_holder_clearance.png`.

## The finished piece against the target

Blank 119.68 cm3, target 119.26 cm3, left after all setups 119.26 cm3; removed 0.42 of 0.42 cm3 expected (100.0%).

- Gouges (target voxels removed): 0 voxels, 0.00 mm3; deepest 0.00 mm at part -; deeper than one voxel: 0 voxels (0.00 mm3).
- Material left (stock voxels outside the target): 0 voxels, 0.00 mm3; thickest 0.00 mm at part -; thicker than one voxel: 0 voxels (0.00 mm3).

## How exact this is

- Voxels: a voxel is stock or target if its center is inside the mesh, so every surface is good to half a voxel. Gouge depth and leftover thickness: the exact distance from the target mesh to the center of the deepest removed target voxel (the thickest stock voxel left), among the 64 a distance transform ranks first. The true value lies between that and one voxel more; results under one voxel are at the noise level of the grid.
- Removal is exact for the tool shapes given (flat, bull, ball, cone, a tap as a cylinder) on straight and vertical moves; arcs are split into chords (sagitta under 0.05 mm) and ramps into steps at most 0.1 mm deep.
- The cutter on G00 moves ("cutter (G00)") is checked for material under its footprint only (the rapid's height above the stock; RAPID INTO STOCK if it goes in); pure G00 retracts are checked for overlap only.
- Clearances and collisions use WCS height maps of the stock and each fixture (column spacing = voxel size, material taken as solid below its top) against each tool body as a vertical cylinder swept along each piece: continuous along the path, exact in Z for cut surfaces, half a voxel for surfaces voxelized at the start of a setup or A index. Undercuts in a fixture or the stock are filled in (conservative: clearances can only read low).
- A moves: a full-turn bound on the radius of the stock and rotary fixtures over the tool's X range; when that bound is not met, the index is sampled every 0.5 mm of arc and tested against stock voxels and fixture vertices.
- Rapids are straight lines at 25400 mm/min (Haas dogleg rapids are not modeled); A indexes at 90.0 deg/s; tool changes 3.0 s; Setting 22 (G73/G83 delta) 1.27 mm.
- Downsampled only in the video: the stock there is re-meshed from a block average of the voxels. All checks run on the full grid.
