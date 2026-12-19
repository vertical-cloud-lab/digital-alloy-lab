# BYU-built recoater: fit check in FT-1

Written by [`../cad/fit_check.py`](../cad/fit_check.py) from the base branch's FT-1 model (pz +0.5, both beds), with the Zaber, its shield and its bracket taken out, and the module of [`../cad/byu_recoater.py`](../cad/byu_recoater.py) put in. Screw: SFU1610, 26.5 mm longer than drawn (BYU_SCREW_EXTRA: the bearing block MK-42d). A clash is a common volume over 0.05 mm3.

## T3 bed

Positions checked (hopper center hx, mm): -74, -69.95, -64, 0, 6.25, 76.5, 82.45, 86.5.

- **Clashes with FT-1:** 0 (none)
- **Clashes inside the module (moving against fixed):** 0 (none)

Tightest clearances at the parks (module part, nearest FT-1 part, mm):

| module part | nearest FT-1 part | mm |
|---|---|---:|
| Arm, T3: foot, riser and arm (MK-46) | Hopper, 30 x 57: bent 0.79 mm 304, walls A and B (MK-28a/b) | 0.00 |
| Vibration motor cable, re-routed (M3) | Vibration motor saddle, 4 mm, and 2 x 304 cable ties (M3) | 3.84 |

## Ø40 bed

Positions checked (hopper center hx, mm): -74, -69.95, -31.1, 0, 2.2, 35.5, 82.45, 86.5.

- **Clashes with FT-1:** 0 (none)
- **Clashes inside the module (moving against fixed):** 0 (none)

Tightest clearances at the parks (module part, nearest FT-1 part, mm):

| module part | nearest FT-1 part | mm |
|---|---|---:|
| Arm, Ø40: foot and arm (MK-47) | Hopper, 20 x 46: bent 0.79 mm 304, walls A and B (MK-08a/b) | 0.00 |
| Vibration motor cable, re-routed (M3) | Vibration motor, QFF-130DHVZ-12290 (12 V, 11000 rpm) | 0.27 |
| Rail plate, 10 mm 416 stainless (MK-41) | Exhaust hose to the HEPA: 3/8 in. x 0.035 304 tube from MK-11b's back  | 1.74 |
| Bellows coupling, all-metal, 10 to 10 mm | Exhaust bulkhead 2 capped inside (Swagelok SS-810-C) | 6.07 |
| Top cover, front half (MK-49a) | Exhaust hose to the HEPA: 3/8 in. x 0.035 304 tube from MK-11b's back  | 6.75 |

## Outside the left wall

| drive part | nearest FT-1 part | mm |
|---|---|---:|
| Bellows coupling, all-metal, 10 to 10 mm | Exhaust line, left: 1/2 in. x 0.035 304, back to x -170 and to bulkhea | 11.00 |
| Wall seal housing, turned 304: 2 x 6000-2Z 440C, 2 x FKM shaft seals 10x22x7 (MK-48) | Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body) | 0.00 |
| Housing backing nut, M36 x 1.5, 304 (MK-48n) | Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body) | 0.30 |
| Face O-ring on the wall, FKM 2-030 (in the flange's groove) | Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body) | 0.00 |
| Seal shaft, Ø10 h6, hardened and chrome-plated (MK-48s) | Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body) | 15.00 |
| GT2 pulleys, 30T, bores 10 and 5 mm (outside the box) | Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body) | 10.80 |
| GT2 belt, 6 mm, 176 mm closed loop (outside the box) | Brace pivots: 80/20 14014 (8), both ends of the side diagonals and the | 17.00 |
| Closed-loop NEMA 17 (a second 1-CL42T-S05-V41 kit), outside the box | Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body) | 8.80 |
| Motor plate and 4 standoffs, 6061 (outside the box) (MK-48m) | Gantry uprights | 2.92 |
| Purge branch into the module, 1/8 in. 304 tube (G9t) | Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body) | 4.41 |
| Purge branch bulkhead, 1/8 in., left wall (G9t) | Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body) | 0.00 |

