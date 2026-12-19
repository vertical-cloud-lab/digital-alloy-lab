# The port blocks' tilted flange planes on the VF-4 (issue 486)

Written by [`ports.py`](../ports.py) on 2026-12-18. Programs: [`ports/`](../ports/). Each program is **proven only in simulation**: voxel models at 0.5 mm for the whole piece and 0.15 mm in two boxes, from the ST-25Y's turned body to the CAD's block (`mon_parts.mk19b_port_block`, `mk21a_light_block`). Nothing has been cut.

| Block | Programs | Op 1 (rotary): removed, gouge, left thick, rapids/holder, fixture | Op 2 (jaws): removed, gouge, left thick, rapids/holder, fixture | Run (min, model) | Wedge left under the boss |
|---|---|---|---|---|---|
| MK-19b 33.9° (box door (FT-1 T3)) | `O31921_MK-19b-box_OP1.nc` `O31922_MK-19b-box_OP2.nc` | 66.3 %, 0.009 cm3 (deep 0.000), 14.309 cm3, 0/0, 0.000 cm3 | 98.6 %, 0.007 cm3 (deep 0.000), 0.030 cm3, 0/0, 0.000 cm3 | 11.7 + 13.2 | 0.166 cm3, up to 1.00 mm |
| MK-19b 24.8° (cube (FT-1V)) | `O31923_MK-19b-cube_OP1.nc` `O31924_MK-19b-cube_OP2.nc` | 65.1 %, 0.009 cm3 (deep 0.000), 11.314 cm3, 0/0, 0.000 cm3 | 98.7 %, 0.006 cm3 (deep 0.000), 0.014 cm3, 0/0, 0.000 cm3 | 10.6 + 10.7 | 0.136 cm3, up to 0.71 mm |
| MK-21a 15.0° (light port, 15 deg) | `O32111_MK-21a-15_OP1.nc` `O32112_MK-21a-15_OP2.nc` | 83.0 %, 0.000 cm3 (deep 0.000), 6.654 cm3, 0/0, 0.000 cm3 | 96.7 %, 0.004 cm3 (deep 0.000), 0.080 cm3, 0/0, 0.000 cm3 | 8.3 + 10.8 | 0.281 cm3, up to 1.41 mm |
| MK-21a 30.0° (light port, 30 deg) | `O32113_MK-21a-30_OP1.nc` `O32114_MK-21a-30_OP2.nc` | 76.8 %, 0.000 cm3 (deep 0.000), 15.183 cm3, 0/0, 0.000 cm3 | 98.9 %, 0.007 cm3 (deep 0.000), 0.043 cm3, 0/0, 0.000 cm3 | 8.7 + 15.6 | 0.174 cm3, up to 1.41 mm |

Fine checks (0.15 mm voxels) round each block's first hole (the hole, its counterbore, the groove beside it and the outline there) and on the boss's leaning side past the flange's edge (the outline there, the wedge, the boss's foot):

| Block | Box | Op 1 gouge (deep) / left thick | Op 2 gouge (deep) / left thick | Rapids, holder hits, fixture cut | Left after op 2, largest pieces |
|---|---|---|---|---|---|
| MK-19b 33.9° | first hole | 0.0023 (0.0000) / 0.1820 cm3 | 0.0010 (0.0000) / 0.0321 cm3 | 0, 0, 0.0000 cm3 | 0.0274 cm3 at z 6.2-11.4, 1.12 mm; 0.0048 cm3 at z 6.2-7.7, 0.56 mm |
| MK-19b 33.9° | leaning side | 0.0028 (0.0000) / 0.2847 cm3 | 0.0006 (0.0000) / 0.0486 cm3 | 0, 0, 0.0000 cm3 | 0.0307 cm3 at z 6.2-11.0, 0.96 mm; 0.0179 cm3 at z 6.2-11.0, 1.01 mm |
| MK-19b 24.8° | first hole | 0.0010 (0.0000) / 0.3313 cm3 | 0.0012 (0.0000) / 0.0296 cm3 | 0, 0, 0.0000 cm3 | 0.0229 cm3 at z 6.2-11.6, 0.75 mm; 0.0067 cm3 at z 6.2-8.6, 0.62 mm |
| MK-19b 24.8° | leaning side | 0.0027 (0.0000) / 0.3712 cm3 | 0.0003 (0.0000) / 0.0205 cm3 | 0, 0, 0.0000 cm3 | 0.0203 cm3 at z 6.2-9.5, 0.81 mm |
| MK-21a 15.0° | first hole | 0.0006 (0.0000) / 2.0752 cm3 | 0.0007 (0.0000) / 0.0000 cm3 | 0, 0, 0.0000 cm3 | none |
| MK-21a 15.0° | leaning side | 0.0257 (0.0000) / 0.1680 cm3 | 0.0004 (0.0000) / 0.1238 cm3 | 0, 0, 0.0000 cm3 | 0.1238 cm3 at z 6.2-8.7, 1.50 mm |
| MK-21a 30.0° | first hole | 0.0006 (0.0000) / 2.5504 cm3 | 0.0007 (0.0000) / 0.0000 cm3 | 0, 0, 0.0000 cm3 | none |
| MK-21a 30.0° | leaning side | 0.0223 (0.0000) / 0.0515 cm3 | 0.0005 (0.0000) / 0.0515 cm3 | 0, 0, 0.0000 cm3 | 0.0260 cm3 at z 6.2-9.3, 1.42 mm; 0.0255 cm3 at z 6.2-9.3, 1.41 mm |

Op 2's soft jaws, cut in place with op 2's G54 (0.25 mm voxels, from the blanks to the jaws as op 2's check models them):

| Program | For | Run (min, model) | Removed | Gouge deeper than a voxel | Left thicker than a voxel | Rapids, holder hits |
|---|---|---|---|---|---|---|
| [`O31900`](../ports/O31900_JAWS-MK-19b.nc) | MK-19b (both): D50 bore, 6 mm step, 2 dowel holes | 1.2 | 100.0 % | 0.0000 cm3 (max 0.00 mm) | 0.0000 cm3 | 0, 0 |
| [`O32100`](../ports/O32100_JAWS-MK-21a.nc) | MK-21a (both): 46 square notch, 4 mm step | 1.7 | 100.0 % | 0.0000 cm3 (max 0.00 mm) | 0.0000 cm3 | 0, 0 |

Faces, seating and the dowel. A skin thinner than a voxel doesn't show in the voxel check, so the faces' last passes are read off the programs: the face mill's lowest Z against the sealing face (op 1), and the end mills' against the flange's top (op 2), in mm (the check fails past 0.005):

- MK-19b 33.9°: the last passes are +0.0001, +0.0000, +0.0000 off the faces. Op 1's piece inside the jaws' solid: 0.0000 cm3. The lowest tool tip over the dowel is Z3.00, 1.00 above its top.
- MK-19b 24.8°: the last passes are -0.0002, +0.0000, +0.0000 off the faces. Op 1's piece inside the jaws' solid: 0.0000 cm3. The lowest tool tip over the dowel is Z3.00, 1.00 above its top.
- MK-21a 15.0°: the last passes are +0.0004, +0.0000, +0.0000 off the faces. Op 1's piece inside the jaws' solid: 0.0000 cm3. No dowel: the notch sets the turn.
- MK-21a 30.0°: the last passes are +0.0003, +0.0000, +0.0000 off the faces. Op 1's piece inside the jaws' solid: 0.0000 cm3. No dowel: the notch sets the turn.

Notes

- **FX-3** (op 1) is new: a 1 in. 6061 plate between the rotary's faceplate and the tailstock, its top face on the A axis, and a Ø29 x 20 column on it with an SM1 internal thread in its end, plus a Thorlabs SM1T2 coupler. Its model and sheet are [`../fixtures/FX-3.step`](../fixtures/FX-3.step) and [`FX-3.png`](../fixtures/FX-3.png) (`ports.py --fx3`). Its own parts have no program yet. Like the port blocks, it is `later` in the $35,000 cut plan.
- **The soft jaws** (op 2): one pair of 6 in. aluminum soft jaws per flange shape, cut in place on the vise by `O31900` (MK-19b) or `O32100` (MK-21a), clamped on a 10 mm spacer. Keep that G54 for op 2. MK-19b's turn is set by a 1/8 x 3/8 in. dowel, 2.0 proud, through one of its Ø3.4 holes: the box's at 103.4°, the cube's at 288.4°, so one pair holds either. MK-21a's notch sets its turn. The check's fixture for op 2 is the jaws as these programs cut them, with the dowel in.
- **Climb.** Every contour climbs: with M03 the metal being cut is on the right of the tool's travel (CW round an outside, CCW in a pocket or a hole).
- **The rotary's direction.** The programs index A to minus the tilt, so that +A turns +Y toward +Z. Each op 1 header says what the dry run should show, and to stop if the collar leans the wrong way.
- **The wedge.** Under the boss's +y (leaning) side, the boss overhangs the flange's top. A vertical tool can't reach there from above (op 2) or through the flange (op 1). The check leaves it in place and the table gives its size. It is a fillet between the boss and the flange, on no fit and no seal.
- **The boss's outside** is cut in 0.3 mm Z-levels where it leans. That leaves steps about 0.3 x sin(tilt) deep (0.17 mm at 33.9°) on a surface that isn't a fit. MK-19b's must stay clear of the beam tube's half-shell (ft_checks.tube_removal), which these steps add to by less than 0.2 mm.
- The speeds and feeds are the library's for 6061 (fab/tools.py) and are estimates.

