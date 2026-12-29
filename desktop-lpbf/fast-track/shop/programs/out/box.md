# The box's holes: six VF-4 programs (issue 486)

Written by [`../box_holes.py`](../box_holes.py) from [`box-holes.json`](box-holes.json). Every program is checked on a voxel model (mill4.py) and **proven only in simulation**. Positions are in each setup's G54, seen from outside. Hole map: [`../box/box-holes.png`](../box/box-holes.png).

| Program | Face | Holes | Run (min, model) | Removed | Gouge deeper than a voxel | Left thicker than a voxel | Rapids, holder hits | Backing cut (cm3) |
|---|---|---|---|---|---|---|---|---|
| [`O51001`](../box/O51001_BOX-DOOR.nc) | door | 16 | 10.0 | 100.0 % | 0.0000 cm3 (max 0.00 mm) | 0.0000 cm3 | 0, 0 | 2.24 |
| [`O51002`](../box/O51002_BOX-FLOOR.nc) | floor | 5 | 1.9 | 99.9 % | 0.0000 cm3 (max 0.00 mm) | 0.0000 cm3 | 0, 0 | 0.16 |
| [`O51003`](../box/O51003_BOX-FRONT.nc) | front | 7 | 2.7 | 100.0 % | 0.0000 cm3 (max 0.00 mm) | 0.0000 cm3 | 0, 0 | 0.19 |
| [`O51004`](../box/O51004_BOX-BACK.nc) | back | 4 | 3.4 | 100.0 % | 0.0000 cm3 (max 0.00 mm) | 0.0000 cm3 | 0, 0 | 0.50 |
| [`O51005`](../box/O51005_BOX-LEFT.nc) | left | 6 | 3.2 | 100.0 % | 0.0000 cm3 (max 0.00 mm) | 0.0000 cm3 | 0, 0 | 0.19 |
| [`O51006`](../box/O51006_BOX-RIGHT.nc) | right | 3 | 4.2 | 100.0 % | 0.0000 cm3 (max 0.00 mm) | 0.0000 cm3 | 0, 0 | 0.77 |

## Every hole

| Program | Feature | Size | X | Y | From |
|---|---|---|---|---|---|
| O51001 | camera port (MK-19b) | Ø28.00 | 129.85 | 50.29 | ft_model (cut) |
| O51001 | window bore (MK-02a/b/c stack) | Ø94.00 | 224.85 | 93.79 | ft_model (cut) |
| O51001 | window stack M3 x 20 flat head, clearance (fab MK-02a holes A, at 0 deg) | Ø3.40 | 279.85 | 93.79 | fab/parts.py MK-02a holes A (STK_R 55.0 about the window's center) |
| O51001 | window stack M3 x 20 flat head, clearance (fab MK-02a holes A, at 45 deg) | Ø3.40 | 263.74 | 132.68 | fab/parts.py MK-02a holes A (STK_R 55.0 about the window's center) |
| O51001 | window stack M3 x 20 flat head, clearance (fab MK-02a holes A, at 90 deg) | Ø3.40 | 224.85 | 148.79 | fab/parts.py MK-02a holes A (STK_R 55.0 about the window's center) |
| O51001 | window stack M3 x 20 flat head, clearance (fab MK-02a holes A, at 135 deg) | Ø3.40 | 185.96 | 132.68 | fab/parts.py MK-02a holes A (STK_R 55.0 about the window's center) |
| O51001 | window stack M3 x 20 flat head, clearance (fab MK-02a holes A, at 180 deg) | Ø3.40 | 169.85 | 93.79 | fab/parts.py MK-02a holes A (STK_R 55.0 about the window's center) |
| O51001 | window stack M3 x 20 flat head, clearance (fab MK-02a holes A, at 225 deg) | Ø3.40 | 185.96 | 54.90 | fab/parts.py MK-02a holes A (STK_R 55.0 about the window's center) |
| O51001 | window stack M3 x 20 flat head, clearance (fab MK-02a holes A, at 270 deg) | Ø3.40 | 224.85 | 38.79 | fab/parts.py MK-02a holes A (STK_R 55.0 about the window's center) |
| O51001 | window stack M3 x 20 flat head, clearance (fab MK-02a holes A, at 315 deg) | Ø3.40 | 263.74 | 54.90 | fab/parts.py MK-02a holes A (STK_R 55.0 about the window's center) |
| O51001 | MK-19b M3, clearance (camera port block, 225 deg) | Ø3.40 | 114.65 | 35.09 | cad/vendor/monitoring/mon_parts.py MK19B screws_r, mk19b_frame |
| O51001 | MK-19b M3, clearance (camera port block, 315 deg) | Ø3.40 | 145.05 | 35.09 | cad/vendor/monitoring/mon_parts.py MK19B screws_r, mk19b_frame |
| O51001 | MK-19b M3, clearance (camera port block, 45 deg) | Ø3.40 | 145.05 | 65.49 | cad/vendor/monitoring/mon_parts.py MK19B screws_r, mk19b_frame |
| O51001 | MK-19b M3, clearance (camera port block, 135 deg) | Ø3.40 | 114.65 | 65.49 | cad/vendor/monitoring/mon_parts.py MK19B screws_r, mk19b_frame |
| O51001 | latch cutout, SCE-DLSBB moved to the door's corner (STEP y -160) | 20.12 sq, R5 | 36.85 | 57.15 | cad/vendor/enclosure-frame/ef_saginaw.py LATCHES, latch_cut (0.792 in. square, R0.197) |
| O51001 | latch cutout, SCE-DLSBB moved to the door's corner (STEP y +120) | 20.12 sq, R5 | 316.85 | 57.15 | cad/vendor/enclosure-frame/ef_saginaw.py LATCHES, latch_cut (0.792 in. square, R0.197) |
| O51002 | M5 gland screw (MK-07, inside its face seal) | Ø5.50 | 187.70 | 94.90 | ft_model (cut) |
| O51002 | M5 gland screw (MK-07, inside its face seal) | Ø5.50 | 187.70 | 119.90 | ft_model (cut) |
| O51002 | rod hole (MK-07 gland under it) | Ø20.00 | 175.20 | 107.40 | ft_model (cut) |
| O51002 | M5 gland screw (MK-07, inside its face seal) | Ø5.50 | 162.70 | 94.90 | ft_model (cut) |
| O51002 | M5 gland screw (MK-07, inside its face seal) | Ø5.50 | 162.70 | 119.90 | ft_model (cut) |
| O51003 | light port (MK-21a, MON3) | Ø28.00 | 231.20 | 125.52 | ft_model (cut) |
| O51003 | MK-21a M3, clearance (light port block, MON3) | Ø3.40 | 214.20 | 108.51 | cad/vendor/monitoring/mon_parts.py MK21 screws (+-17, +-17) |
| O51003 | MK-21a M3, clearance (light port block, MON3) | Ø3.40 | 214.20 | 142.51 | cad/vendor/monitoring/mon_parts.py MK21 screws (+-17, +-17) |
| O51003 | MK-21a M3, clearance (light port block, MON3) | Ø3.40 | 248.20 | 108.51 | cad/vendor/monitoring/mon_parts.py MK21 screws (+-17, +-17) |
| O51003 | MK-21a M3, clearance (light port block, MON3) | Ø3.40 | 248.20 | 142.51 | cad/vendor/monitoring/mon_parts.py MK21 screws (+-17, +-17) |
| O51003 | lid switch D4NS-2CF, M4 x 40 clearance (lower lobe) | Ø4.50 | 373.20 | 167.33 | cad/vendor/enclosure-frame/ef_safety.py SW holes; ef_parts.box_interlock at x 132.0, datum z 102.72 |
| O51003 | lid switch D4NS-2CF, M4 x 40 clearance (lower lobe) | Ø4.50 | 353.20 | 167.33 | cad/vendor/enclosure-frame/ef_safety.py SW holes; ef_parts.box_interlock at x 132.0, datum z 102.72 |
| O51004 | 1/2 in. exhaust bulkhead union (Brennan N2700-LN-08-08-SS) | Ø19.50 | 345.20 | 73.11 | ft_model (cut) |
| O51004 | M16 cable gland | Ø16.00 | 300.60 | 104.61 | ft_model (cut) |
| O51004 | M16 cable gland | Ø16.00 | 270.20 | 54.60 | ft_model (cut) |
| O51004 | thermocouple union, 13/64 in. (box-air TC, Swagelok SS-100-61BT) | Ø5.16 | 65.20 | 94.61 | ft_model (cut) |
| O51005 | 3/8 in. feed bulkhead union (Brennan N2700-LN-06-06-SS) | Ø14.60 | 285.20 | 72.61 | ft_model (cut) |
| O51005 | light port (MK-21a, MON2) | Ø28.00 | 197.40 | 126.05 | ft_model (cut) |
| O51005 | MK-21a M3, clearance (light port block, MON2) | Ø3.40 | 214.40 | 109.04 | cad/vendor/monitoring/mon_parts.py MK21 screws (+-17, +-17) |
| O51005 | MK-21a M3, clearance (light port block, MON2) | Ø3.40 | 214.40 | 143.04 | cad/vendor/monitoring/mon_parts.py MK21 screws (+-17, +-17) |
| O51005 | MK-21a M3, clearance (light port block, MON2) | Ø3.40 | 180.40 | 109.04 | cad/vendor/monitoring/mon_parts.py MK21 screws (+-17, +-17) |
| O51005 | MK-21a M3, clearance (light port block, MON2) | Ø3.40 | 180.40 | 143.04 | cad/vendor/monitoring/mon_parts.py MK21 screws (+-17, +-17) |
| O51006 | M25 gland, the dump's water lines (E8) | Ø25.50 | 107.40 | 30.91 | ft_model (cut) |
| O51006 | 1/2 in. exhaust bulkhead union (Brennan N2700-LN-08-08-SS) | Ø19.50 | 161.65 | 73.11 | ft_model (cut) |
| O51006 | M25 gland, the dump's water lines (E8) | Ø25.50 | 222.40 | 30.91 | ft_model (cut) |

## G54 for each setup

- **O51001 (door):** X0 the outside of the return at the door's end nearer the camera port (model -x), Y0 the outside of the latch edge's return, Z0 the face; latch edge toward the operator.
- **O51002 (floor):** X0 the right (+x) wall's outside, Y0 the front (latch-side) wall's outside, Z0 the floor's outside; upside down, front wall toward the operator.
- **O51003 (front):** X0 the left (-x) wall's outside, Y0 the floor's outside, Z0 the front wall's outside; on its back wall, floor toward the operator.
- **O51004 (back):** X0 the right (+x) wall's outside, Y0 the floor's outside, Z0 the back wall's outside; on its front wall, floor toward the operator.
- **O51005 (left):** X0 the back (hinge) wall's outside, Y0 the floor's outside, Z0 the left wall's outside; standing on its right end, floor toward the operator.
- **O51006 (right):** X0 the front (latch-side) wall's outside, Y0 the floor's outside, Z0 the right wall's outside; standing on its left end, floor toward the operator.

## Found

- Saginaw's own latch cutout (0.792 in. square at x -28.00, y -43.14) stays in the door: only part of it is inside the D94 window bore; it reaches r 58.2 from the window's center, under MK-02a's gasket face (r 47-60). Screw holes that break into it: window stack M3 x 20 flat head, clearance (fab MK-02a holes A, at 225 deg) (0.87 mm).
