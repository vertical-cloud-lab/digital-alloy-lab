# MK-10a beam tube: the seams (redraw, Dec 31): G-code simulation

Simulated by `shop/sim/gsim.py` on 2026-12-31 17:55 UTC: voxels 0.500 mm (grid 206x206x224, 9.5 M voxels), Haas VF-4 with an HRT210 rotary. This is a simulation of the programs, not a record of a cut.

## Verdict

- PASS: 0 collision events, 0 rapids into stock, 0 A moves with the tool in the way, 0 axes outside travel, 0 holder/nose bodies within 5 mm of the table, 0 cutting lines with the spindle off.
- Gouges: 0.62 mm3 in all, deepest 0.01 mm (voxel 0.50 mm); material left: thickest 0.00 mm.

## Setups

| Setup | Program | Moves | Feed / rapid (m) | Run time (min) | Removed (cm3) | Collisions | Rapids into stock | Sim (s) |
|---|---|---|---|---|---|---|---|---|
| R | `R.nc` | 20 | 0.17 / 2.03 | 1.6 | 0.58 | 0 | 0 | 65 |

### Setup R: the two seams on the VF-4, the rotary at A0 as a horizontal chuck

Run time 1.6 min: feeds 1.5, rapids 0.1, 1 tool changes 0.1, dwells 0.0, A indexes 0.0 (min).
Tools: T20 T20 slitting saw 2-1/2 x 1/32 in. HSS, 7/8 in. arbor hole, on a 1 in. arbor.

No collisions.

Minimum clearances (mm, line):

| Body | 6 in. 3-jaw chuck | HRT210 faceplate | HRT210 rotary body | soft jaws, bored Ø101.6 x 15, the foot on a step; a jaw straight up | stock | table |
|---|---|---|---|---|---|---|
| cutter (G00) |  |  |  |  | 99.30 (25) |  |
| cutter | 15.13 (19) | 90.13 (18) | 98.13 (18) | 13.32 (28) |  | 152.0 (32) |
| shank | 27.83 (19) | 102.83 (18) | 110.83 (18) | 16.49 (28) | 5.75 (29) | 152.8 (26) |
| holder | 17.62 (19) | 90.13 (19) | 98.13 (18) | 26.12 (28) | 9.44 (29) | 162.0 (32) |
| spindle nose | 29.16 (19) | 57.06 (19) | 53.44 (18) | 29.61 (19) | 58.91 (19) | 262.0 (16) |

Machine travel (tip X and Y, gauge line Z): X -950.0 to -865.4 inside; Y -394.0 to -114.0 inside; Z_gauge -475.0 to 0.0 inside; A 0 to 0.

Lines that removed target voxels (deepest first): 20 (2 vox, 0.25 mm); 28 (1 vox, 0.25 mm); 29 (2 vox, 0.25 mm) (3 lines in all).

## Stills and video

Stills: `stills/R_end.png`, `stills/R_min_holder_clearance.png`.
Video: `MK-10a_beam_tube_the_seams_redraw_Dec_31.mp4`, 60.0 s at 30 fps (0.35 MB); per setup [58.0] s of video, sped up [1.6] times.

## The finished piece against the target

Blank 208.82 cm3, target 208.24 cm3, left after all setups 208.24 cm3; removed 0.58 of 0.58 cm3 expected (100.1%).

- Gouges (target voxels removed): 5 voxels, 0.62 mm3; deepest 0.01 mm at part [-0.05, 46.95, 98.75]; deeper than one voxel: 0 voxels (0.00 mm3).
- Material left (stock voxels outside the target): 0 voxels, 0.00 mm3; thickest 0.00 mm at part -; thicker than one voxel: 0 voxels (0.00 mm3).

## How exact this is

- Voxels: a voxel is stock or target if its center is inside the mesh, so every surface is good to half a voxel. Gouge depth and leftover thickness: the exact distance from the target mesh to the center of the deepest removed target voxel (the thickest stock voxel left), among the 64 a distance transform ranks first. The true value lies between that and one voxel more; results under one voxel are at the noise level of the grid.
- Removal is exact for the tool shapes given (flat, bull, ball, cone, a tap as a cylinder) on straight and vertical moves; arcs are split into chords (sagitta under 0.05 mm) and ramps into steps at most 0.125 mm deep.
- The cutter on G00 moves ("cutter (G00)") is checked for material under its footprint only (the rapid's height above the stock; RAPID INTO STOCK if it goes in); pure G00 retracts are checked for overlap only.
- Clearances and collisions use WCS height maps of the stock and each fixture (column spacing = voxel size, material taken as solid below its top) against each tool body as a vertical cylinder swept along each piece: continuous along the path, exact in Z for cut surfaces, half a voxel for surfaces voxelized at the start of a setup or A index. Undercuts in a fixture or the stock are filled in (conservative: clearances can only read low).
- A moves: a full-turn bound on the radius of the stock and rotary fixtures over the tool's X range; when that bound is not met, the index is sampled every 0.5 mm of arc and tested against stock voxels and fixture vertices.
- Rapids are straight lines at 25400 mm/min (Haas dogleg rapids are not modeled); A indexes at 90.0 deg/s; tool changes 3.0 s; Setting 22 (G73/G83 delta) 1.27 mm.
- Downsampled only in the video: the stock there is re-meshed from a block average of the voxels. All checks run on the full grid.
