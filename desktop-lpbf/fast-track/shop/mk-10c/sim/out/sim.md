# MK-10c lens collar (redraw, Dec 31): G-code simulation

Simulated by `shop/sim/gsim.py` on 2026-12-31 17:27 UTC: voxels 0.500 mm (grid 282x307x91, 7.9 M voxels), Haas DM-1, Haas VF-4 with an HRT210 rotary. This is a simulation of the programs, not a record of a cut.

## Verdict

- PASS: 0 collision events, 0 rapids into stock, 0 A moves with the tool in the way, 0 axes outside travel, 0 holder/nose bodies within 5 mm of the table, 0 cutting lines with the spindle off.
- Gouges: 461.88 mm3 in all, deepest 0.35 mm (voxel 0.50 mm); material left: thickest 0.77 mm.

## Setups

| Setup | Program | Moves | Feed / rapid (m) | Run time (min) | Removed (cm3) | Collisions | Rapids into stock | Sim (s) |
|---|---|---|---|---|---|---|---|---|
| A | `A.nc` | 375 | 45.63 / 2.28 | 32.3 | 614.36 | 0 | 0 | 144 |
| B | `B.nc` | 222 | 23.68 / 2.59 | 17.6 | 158.55 | 0 | 0 | 77 |
| C | `C.nc` | 107 | 0.17 / 2.93 | 1.0 | 0.30 | 0 | 0 | 14 |

### Setup A: open end up in the vise (DM-1): face, OD, lens bore

Run time 32.3 min: feeds 32.1, rapids 0.1, 3 tool changes 0.1, dwells 0.0, A indexes 0.0 (min).
Tools: T6 T6 1/2 in. bull nose, R1.52, 3 flutes, 31.8 flutes, 38.1 reach; T13 T13 1/4 in. 90 deg chamfer mill; T15 T15 2 in. face mill.

No collisions.

Minimum clearances (mm, line):

| Body | parallels 1-3/8 in. | stock | vise bed | vise fixed jaw | vise moving jaw | table |
|---|---|---|---|---|---|---|
| cutter (G00) |  | 1.00 (179) |  |  |  |  |
| cutter | 12.70 (167) |  | 44.62 (368) | 3.17 (167) | 3.17 (167) | 139.9 (368) |
| neck | 42.05 (381) | 0.35 (366) | 76.42 (368) | 33.49 (381) | 33.49 (381) | 171.7 (368) |
| shank | 46.70 (405) | 3.00 (404) | 81.62 (403) | 37.17 (405) | 37.17 (405) | 176.9 (403) |
| holder | 49.70 (25) | 5.55 (15) | 84.62 (25) | 40.17 (31) | 40.17 (25) | 179.9 (24) |
| spindle nose | 111.30 (368) | 67.60 (368) | 146.22 (368) | 101.78 (368) | 101.78 (368) | 241.5 (368) |

Machine travel (tip X and Y, gauge line Z): X -364.0 to -144.0 inside; Y -304.6 to -101.4 inside; Z_gauge -254.5 to 0.0 inside.

Lines that removed target voxels (deepest first): 389 (1570 vox, 0.25 mm) (1 lines in all).

### Setup B: floor up in bored soft jaws (DM-1): face, OD, spigot, Ø76 bore

Run time 17.6 min: feeds 17.4, rapids 0.1, 3 tool changes 0.1, dwells 0.0, A indexes 0.0 (min).
Tools: T6 T6 1/2 in. bull nose, R1.52, 3 flutes, 31.8 flutes, 38.1 reach; T13 T13 1/4 in. 90 deg chamfer mill; T15 T15 2 in. face mill.

No collisions.

Minimum clearances (mm, line):

| Body | soft jaws, bored Ø136 x 15 | stock | vise bed | table |
|---|---|---|---|---|
| cutter (G00) |  | 1.00 (137) |  |  |
| cutter | 15.00 (94) |  | 59.45 (94) | 154.7 (92) |
| neck | 46.80 (94) | 18.80 (100) | 91.25 (94) | 186.5 (92) |
| shank | 28.00 (252) | 2.15 (252) | 72.45 (250) | 167.7 (250) |
| holder | 34.00 (24) | 5.65 (16) | 78.45 (24) | 173.7 (23) |
| spindle nose | 114.00 (250) | 86.00 (250) | > 150 (250) | 253.7 (250) |

Machine travel (tip X and Y, gauge line Z): X -364.0 to -144.0 inside; Y -304.6 to -96.9 inside; Z_gauge -242.3 to 0.0 inside.

Lines that removed target voxels (deepest first): 208 (285 vox, 0.25 mm); 215 (59 vox, 0.25 mm); 222 (36 vox, 0.25 mm); 238 (311 vox, 0.25 mm); 244 (4 vox, 0.25 mm); 245 (274 vox, 0.25 mm); 252 (484 vox, 0.25 mm) (7 lines in all).

### Setup C: three M4 set screws on the rotary (VF-4)

Run time 1.0 min: feeds 0.4, rapids 0.1, 3 tool changes 0.1, dwells 0.0, A indexes 0.3 (min).
Tools: T5 T5 1/4 in. 90 deg spot drill; T16 T16 3.3 mm jobber drill (M4 tap drill), 36 flutes; T17 T17 M4 x 0.7 spiral point tap, in a tapping collet.

No collisions.

A moves: 10, all clear.
Smallest full-turn radial clearance during A moves: stock 11.6 mm (line 19), chuck soft jaws, bored Ø136 x 14, 3 mm step 59.1 mm (line 19), 6 in. 3-jaw chuck 82.5 mm (line 19).

Minimum clearances (mm, line):

| Body | 6 in. 3-jaw chuck | HRT210 rotary body | chuck soft jaws, bored Ø136 x 14, 3 mm step | stock | table |
|---|---|---|---|---|---|
| cutter (G00) |  |  |  | 1.27 (40) |  |
| cutter | 36.58 (26) | 119.58 (13) | 54.15 (69) |  | 209.9 (50) |
| shank | 36.58 (26) | 119.58 (13) | 58.77 (69) | 2.65 (64) | 223.4 (74) |
| holder | 28.99 (26) | 92.36 (16) | 65.37 (21) | 27.45 (16) | 248.2 (16) |
| spindle nose | 68.31 (26) | 61.08 (16) | 95.11 (21) | 82.08 (16) | 303.2 (16) |

Machine travel (tip X and Y, gauge line Z): X -950.0 to -918.0 inside; Y -254.0 to -254.0 inside; Z_gauge -433.8 to 0.0 inside; A 0 to 300.

Lines that removed target voxels (deepest first): 64 (211 vox, 0.46 mm); 74 (202 vox, 0.46 mm); 16 (11 vox, 0.25 mm); 21 (12 vox, 0.25 mm); 26 (12 vox, 0.25 mm); 69 (224 vox, 0.25 mm) (6 lines in all).

## Stills and video

Stills: `stills/A_end.png`, `stills/A_min_holder_clearance.png`, `stills/B_end.png`, `stills/B_min_holder_clearance.png`, `stills/C_end.png`, `stills/C_min_holder_clearance.png`.
Video: `MK-10c_lens_collar_redraw_Dec_31.mp4`, 150.0 s at 30 fps (2.79 MB); per setup [82.4, 49.4, 12.2] s of video, sped up [23.5, 21.4, 4.8] times.

## The finished piece against the target

Blank 946.68 cm3, target 164.42 cm3, left after all setups 173.47 cm3; removed 773.21 of 782.26 cm3 expected (98.8%).

- Gouges (target voxels removed): 3695 voxels, 461.88 mm3; deepest 0.35 mm at part [57.4, 31.55, 30.55]; deeper than one voxel: 0 voxels (0.00 mm3).
- Material left (stock voxels outside the target): 76069 voxels, 9508.62 mm3; thickest 0.77 mm at part [-22.6, -55.45, 7.05]; thicker than one voxel: 6534 voxels (816.75 mm3).

## How exact this is

- Voxels: a voxel is stock or target if its center is inside the mesh, so every surface is good to half a voxel. Gouge depth and leftover thickness: the exact distance from the target mesh to the center of the deepest removed target voxel (the thickest stock voxel left), among the 64 a distance transform ranks first. The true value lies between that and one voxel more; results under one voxel are at the noise level of the grid.
- Removal is exact for the tool shapes given (flat, bull, ball, cone, a tap as a cylinder) on straight and vertical moves; arcs are split into chords (sagitta under 0.05 mm) and ramps into steps at most 0.125 mm deep.
- The cutter on G00 moves ("cutter (G00)") is checked for material under its footprint only (the rapid's height above the stock; RAPID INTO STOCK if it goes in); pure G00 retracts are checked for overlap only.
- Clearances and collisions use WCS height maps of the stock and each fixture (column spacing = voxel size, material taken as solid below its top) against each tool body as a vertical cylinder swept along each piece: continuous along the path, exact in Z for cut surfaces, half a voxel for surfaces voxelized at the start of a setup or A index. Undercuts in a fixture or the stock are filled in (conservative: clearances can only read low).
- A moves: a full-turn bound on the radius of the stock and rotary fixtures over the tool's X range; when that bound is not met, the index is sampled every 0.5 mm of arc and tested against stock voxels and fixture vertices.
- Rapids are straight lines at 25400 mm/min (Haas dogleg rapids are not modeled); A indexes at 90.0 deg/s; tool changes 3.0 s; Setting 22 (G73/G83 delta) 1.27 mm.
- Downsampled only in the video: the stock there is re-meshed from a block average of the voxels. All checks run on the full grid.
