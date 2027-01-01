# MK-10a beam tube: the knob holes and the seams (Jan 1): G-code simulation

Simulated by `shop/sim/gsim.py` on 2027-01-01 07:46 UTC: voxels 0.500 mm (grid 206x206x224, 9.5 M voxels), Haas VF-4 with an HRT210 rotary. This is a simulation of the programs, not a record of a cut.

## Verdict

- PASS: 0 collision events, 0 rapids into stock, 0 A moves with the tool in the way, 0 axes outside travel, 0 holder/nose bodies within 5 mm of the table, 0 cutting lines with the spindle off.
- Gouges: 86.75 mm3 in all, deepest 0.33 mm (voxel 0.50 mm); material left: thickest 0.01 mm.

## Setups

| Setup | Program | Moves | Feed / rapid (m) | Run time (min) | Removed (cm3) | Collisions | Rapids into stock | Sim (s) |
|---|---|---|---|---|---|---|---|---|
| R | `R.nc` | 148 | 0.32 / 5.59 | 2.3 | 0.79 | 0 | 0 | 4 |

### Setup R: decision 4's four holes, then the two seams, on the VF-4's rotary

Run time 2.3 min: feeds 1.8, rapids 0.2, 4 tool changes 0.2, dwells 0.0, A indexes 0.1 (min).
Tools: T5 T5 1/4 in. 90 deg spot drill; T16 T16 3.3 mm jobber drill (M4 tap drill), 36 flutes; T18 T18 M4 x 0.7 spiral flute bottoming tap (1.5 to 2 thread chamfer), in a tapping collet; T20 T20 slitting saw 2-1/2 x 1/32 in. HSS, 7/8 in. arbor hole, on a 1 in. arbor.

No collisions.

A moves: 7, all clear.
Smallest full-turn radial clearance during A moves: stock 28.8 mm (line 26), soft jaws, bored Ø101.6 x 15, the foot on a step; a jaw straight up 84.0 mm (line 26), 6 in. 3-jaw chuck 142.5 mm (line 26), HRT210 faceplate 539.6 mm (line 17).

Minimum clearances (mm, line):

| Body | 6 in. 3-jaw chuck | HRT210 faceplate | HRT210 rotary body | soft jaws, bored Ø101.6 x 15, the foot on a step; a jaw straight up | stock | table |
|---|---|---|---|---|---|---|
| cutter (G00) |  |  |  |  | 1.27 (45) |  |
| cutter | 15.13 (93) | 90.13 (92) | 98.13 (92) | 13.32 (102) |  | 152.0 (106) |
| shank | 27.83 (93) | 102.83 (92) | 110.83 (92) | 16.49 (102) | 5.75 (103) | 152.8 (100) |
| holder | 17.62 (93) | 90.13 (93) | 98.13 (92) | 5.75 (29) | 9.44 (103) | 162.0 (106) |
| spindle nose | 29.16 (93) | 57.06 (93) | 53.44 (92) | 29.61 (93) | 58.91 (93) | 262.0 (90) |

Machine travel (tip X and Y, gauge line Z): X -950.0 to -865.4 inside; Y -394.0 to -114.0 inside; Z_gauge -475.0 to 0.0 inside; A -120 to 0.

Lines that removed target voxels (deepest first): 68 (126 vox, 0.46 mm); 69 (126 vox, 0.46 mm); 75 (126 vox, 0.46 mm); 76 (126 vox, 0.46 mm); 22 (2 vox, 0.25 mm); 23 (2 vox, 0.25 mm); 52 (2 vox, 0.25 mm); 53 (2 vox, 0.25 mm) (11 lines in all).

## Stills and video

Stills: `stills/L1A.png`, `stills/L1B.png`, `stills/L2.png`, `stills/R_end.png`, `stills/R_min_holder_clearance.png`.

## The finished piece against the target

Blank 208.82 cm3, target 208.03 cm3, left after all setups 208.02 cm3; removed 0.79 of 0.81 cm3 expected (98.4%).

- Gouges (target voxels removed): 694 voxels, 86.75 mm3; deepest 0.33 mm at part [22.45, 41.95, 33.75]; deeper than one voxel: 0 voxels (0.00 mm3).
- Material left (stock voxels outside the target): 622 voxels, 77.75 mm3; thickest 0.01 mm at part [29.95, 40.95, 60.75]; thicker than one voxel: 0 voxels (0.00 mm3).

## How exact this is

- Voxels: a voxel is stock or target if its center is inside the mesh, so every surface is good to half a voxel. Gouge depth and leftover thickness: the exact distance from the target mesh to the center of the deepest removed target voxel (the thickest stock voxel left), among the 64 a distance transform ranks first. The true value lies between that and one voxel more; results under one voxel are at the noise level of the grid.
- Removal is exact for the tool shapes given (flat, bull, ball, cone, a tap as a cylinder) on straight and vertical moves; arcs are split into chords (sagitta under 0.05 mm) and ramps into steps at most 0.125 mm deep.
- The cutter on G00 moves ("cutter (G00)") is checked for material under its footprint only (the rapid's height above the stock; RAPID INTO STOCK if it goes in); pure G00 retracts are checked for overlap only.
- Clearances and collisions use WCS height maps of the stock and each fixture (column spacing = voxel size, material taken as solid below its top) against each tool body as a vertical cylinder swept along each piece: continuous along the path, exact in Z for cut surfaces, half a voxel for surfaces voxelized at the start of a setup or A index. Undercuts in a fixture or the stock are filled in (conservative: clearances can only read low).
- A moves: a full-turn bound on the radius of the stock and rotary fixtures over the tool's X range; when that bound is not met, the index is sampled every 0.5 mm of arc and tested against stock voxels and fixture vertices.
- Rapids are straight lines at 25400 mm/min (Haas dogleg rapids are not modeled); A indexes at 90.0 deg/s; tool changes 3.0 s; Setting 22 (G73/G83 delta) 1.27 mm.
- Downsampled only in the video: the stock there is re-meshed from a block average of the voxels. All checks run on the full grid.
