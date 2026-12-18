# The port blocks' tilted flange planes on the VF-4 (issue 486)

Written by [`ports.py`](../ports.py) on 2026-12-18. Programs: [`ports/`](../ports/). Each program is **proven only in simulation**: voxel models at 0.5 mm for the whole piece and 0.15 mm round one hole, from the ST-25Y's turned body to the CAD's block (`mon_parts.mk19b_port_block`, `mk21a_light_block`). Nothing has been cut.

| Block | Programs | Op 1 (rotary): removed, gouge, left thick, rapids/holder, fixture | Op 2 (jaws): removed, gouge, left thick, rapids/holder, fixture | Run (min, model) | Wedge left under the boss |
|---|---|---|---|---|---|
| MK-19b 33.9° (box door (FT-1 T3)) | `O31921_MK-19b-box_OP1.nc` `O31922_MK-19b-box_OP2.nc` | 66.3 %, 0.009 cm3 (deep 0.000), 14.310 cm3, 0/0, 0.000 cm3 | 98.4 %, 0.007 cm3 (deep 0.000), 0.030 cm3, 0/0, 0.000 cm3 | 8.5 + 9.5 | 0.166 cm3, up to 1.00 mm |
| MK-19b 24.8° (cube (FT-1V)) | `O31923_MK-19b-cube_OP1.nc` `O31924_MK-19b-cube_OP2.nc` | 65.1 %, 0.009 cm3 (deep 0.000), 11.315 cm3, 0/0, 0.000 cm3 | 98.4 %, 0.006 cm3 (deep 0.000), 0.014 cm3, 0/0, 0.000 cm3 | 7.7 + 7.8 | 0.145 cm3, up to 0.71 mm |
| MK-21a 15.0° (light port, 15 deg) | `O32111_MK-21a-15_OP1.nc` `O32112_MK-21a-15_OP2.nc` | 83.0 %, 0.000 cm3 (deep 0.000), 6.654 cm3, 0/0, 0.000 cm3 | 96.7 %, 0.004 cm3 (deep 0.000), 0.080 cm3, 0/0, 0.000 cm3 | 7.3 + 9.1 | 0.281 cm3, up to 1.41 mm |
| MK-21a 30.0° (light port, 30 deg) | `O32113_MK-21a-30_OP1.nc` `O32114_MK-21a-30_OP2.nc` | 75.9 %, 0.000 cm3 (deep 0.000), 15.183 cm3, 0/0, 0.000 cm3 | 95.3 %, 0.007 cm3 (deep 0.000), 0.043 cm3, 0/0, 0.000 cm3 | 7.6 + 12.5 | 0.174 cm3, up to 1.41 mm |

Fine check round each block's first hole (0.15 mm voxels: the hole, its counterbore, the groove beside it and the outline there):

| Block | Op 1 gouge (deep) / left thick | Op 2 gouge (deep) / left thick | Left after op 2, largest pieces |
|---|---|---|---|
| MK-19b 33.9° | 0.0022 (0.0000) / 0.1820 cm3 | 0.0010 (0.0000) / 0.0321 cm3 | 0.0274 cm3 at z 6.2-11.4, 1.12 mm; 0.0048 cm3 at z 6.2-7.7, 0.56 mm |
| MK-19b 24.8° | 0.0010 (0.0000) / 0.3313 cm3 | 0.0011 (0.0000) / 0.0300 cm3 | 0.0232 cm3 at z 6.2-11.6, 0.75 mm; 0.0068 cm3 at z 6.2-8.6, 0.62 mm |
| MK-21a 15.0° | 0.0006 (0.0000) / 2.0752 cm3 | 0.0007 (0.0000) / 0.0000 cm3 | none |
| MK-21a 30.0° | 0.0006 (0.0000) / 2.5504 cm3 | 0.0007 (0.0000) / 0.0000 cm3 | 0.0000 cm3 at z 8.9-8.9, 0.21 mm; 0.0000 cm3 at z 8.9-8.9, 0.21 mm |

Notes

- **FX-3** (op 1) is new: a 1 in. 6061 plate between the rotary's faceplate and the tailstock, its top face on the A axis, and a Ø29 x 20 column on it with an SM1 internal thread in its end, plus a Thorlabs SM1T2 coupler. Its model and drawing aren't made yet. Like the port blocks, it is `later` in the $35,000 cut plan.
- **The rotary's direction.** The programs index A to minus the tilt, so that +A turns +Y toward +Z. Each op 1 header says what the dry run should show, and to stop if the collar leans the wrong way.
- **The wedge.** Under the boss's +y (leaning) side, the boss overhangs the flange's top. A vertical tool can't reach there from above (op 2) or through the flange (op 1). The check leaves it in place and the table gives its size. It is a fillet between the boss and the flange, on no fit and no seal.
- **The boss's outside** is cut in 0.3 mm Z-levels where it leans. That leaves steps about 0.3 x sin(tilt) deep (0.17 mm at 33.9°) on a surface that isn't a fit. MK-19b's must stay clear of the beam tube's half-shell (ft_checks.tube_removal), which these steps add to by less than 0.2 mm.
- The speeds and feeds are the library's for 6061 (fab/tools.py) and are estimates.

