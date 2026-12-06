# Interference check of the robot-tending features (M50)

`analysis/robot/automation_check.py`, 138.6 s: interference.py's mesh + exact booleans for every pair that involves one of the 13 automation parts, in five states and through the sweeps of bin, door, drawer, gdoor, recoater.

| State or sweep | Interferences |
|---|---|
| closed, parked, piston up | 0  |
| plate exchange: doors open, plate up 8 mm | 0  |
| doors open, reservoir and drawer out | 0  |
| recoater at the end, piston at the bottom stop | 0  |
| module swap: arm released, module dropped | 0  |
| sweep bin | 0  |
| sweep door | 0  |
| sweep drawer | 0  |
| sweep gdoor | 0  |
| sweep recoater | 0  |

Tightest gaps of the moving automation parts:

| Group | At | Moving | Other | Gap (mm) |
|---|---|---|---|---|
| bin | 0.0 | Overflow bin grip fin (6061: a 12 x 12 stub from the bin's f | Overflow bin cam lobes, front (2 x 17-4 PH, Ø10 x 8, 1.5 mm  | 12.811 |
| bin | 0.0 | Overflow bin grip fin (6061: a 12 x 12 stub from the bin's f | Overflow bin cam shafts (2 x 17-4 PH H1025, Ø5: the left one | 14.003 |
| bin | 0.0 | Overflow bin grip fin (6061: a 12 x 12 stub from the bin's f | Overflow bin cam crank, left (17-4 PH, Ø5: a 15 mm arm and a | 15.235 |
| bin | 0.0 | Overflow bin grip fin (6061: a 12 x 12 stub from the bin's f | Overflow bin crank grip, left (acetal, Ø8 x 14, turns on the | 17.142 |
| bin | 0.0 | Overflow bin grip fin (6061: a 12 x 12 stub from the bin's f | Overflow bin shaft front support (6061, 6 mm plate on the fr | 18.446 |
| bin | 0.0 | Overflow bin grip fin (6061: a 12 x 12 stub from the bin's f | Overflow bin cam brackets (4 x 6061: a 9 mm leg under the fl | 20.125 |
| bin | 153.42 | Overflow bin grip fin (6061: a 12 x 12 stub from the bin's f | Guard frame (20 mm T-slot) | 29.0 |
| bin | 0.0 | Overflow bin grip fin (6061: a 12 x 12 stub from the bin's f | Cross-flow outlet plenum under the floor (316L, flat over th | 32.0 |
| door | 0.0 | Door drive shaft (Ø6 D-shaft keyed into the left balance cra | Door drive: pneumatic rotary actuator on the hinge axis, SMC | 0.0 |
| door | 0.0 | Door balance shaft, right (303 SS: Ø23 arbor in the spring,  | Door balance spring seat, left (6061, 2.8 mm plate screwed t | 0.8 |
| door | 71.25 | Door drive shaft (Ø6 D-shaft keyed into the left balance cra | Door balance spring seat, left (6061, 2.8 mm plate screwed t | 0.995 |
| door | 0.0 | Door balance shaft, right (303 SS: Ø23 arbor in the spring,  | Door drive: pneumatic rotary actuator on the hinge axis, SMC | 3.6 |
| door | 7.92 | Chamber door (6061-T6, 15 mm, drops down; half-dovetail seal | Drawer latch wing head, left (26 mm wing on the quarter-turn | 10.308 |
| door | 7.92 | Chamber door (6061-T6, 15 mm, drops down; half-dovetail seal | Drawer latch wing head, right (26 mm wing on the quarter-tur | 10.308 |
| door | 43.54 | Draw latches on the door's latch brackets, pointing forward  | Door drive: pneumatic rotary actuator on the hinge axis, SMC | 10.552 |
| door | 71.25 | Door drive shaft (Ø6 D-shaft keyed into the left balance cra | Door balance springs (2 x torsion spring, 302 SS wire Ø2.5,  | 10.733 |
| drawer | 0.0 | Drawer latch wing head, right (26 mm wing on the quarter-tur | Drawer-closed sensor (inductive M12, on the lid's front face | 2.0 |
| drawer | 0.0 | Drawer latch wing head, left (26 mm wing on the quarter-turn | Chamber lid (6061-T6, 16 mm, cover-slide drawer slot) | 11.5 |
| drawer | 0.0 | Drawer latch wing head, left (26 mm wing on the quarter-turn | Drawer latch receptacles in the lid (2 x quarter-turn latch) | 11.5 |
| drawer | 0.0 | Drawer latch wing head, right (26 mm wing on the quarter-tur | Chamber lid (6061-T6, 16 mm, cover-slide drawer slot) | 11.5 |
| drawer | 0.0 | Drawer latch wing head, right (26 mm wing on the quarter-tur | Drawer latch receptacles in the lid (2 x quarter-turn latch) | 11.5 |
| drawer | 0.0 | Drawer latch wing head, left (26 mm wing on the quarter-turn | Chamber door (6061-T6, 15 mm, drops down; half-dovetail seal | 12.0 |
| drawer | 0.0 | Drawer latch wing head, right (26 mm wing on the quarter-tur | Chamber door (6061-T6, 15 mm, drops down; half-dovetail seal | 12.0 |
| drawer | 0.0 | Drawer latch wing head, left (26 mm wing on the quarter-turn | Process chamber body (6061-T6 through-frame from 5.5 in. pla | 12.971 |
| gdoor | 493.54 | Guard-door handle for the robot (Ø12 x 130 bar on two Ø10 st | Laser guard panels (1.5 mm aluminium) | 6.0 |
| gdoor | 493.54 | Guard-door handle for the robot (Ø12 x 130 bar on two Ø10 st | Guard-position switch IDEC HS6B-12B05 (2NC + 1NO, tongue act | 11.006 |
| gdoor | 515.0 | Guard-door handle for the robot (Ø12 x 130 bar on two Ø10 st | Guard frame (20 mm T-slot) | 82.344 |
| gdoor | 0.0 | Guard-door handle for the robot (Ø12 x 130 bar on two Ø10 st | Guard door rail (top + bottom) | 191.158 |
| recoater | 8.58 | Blade-cartridge grip fin (6061, 4 mm, on the holder's front  | Dose chute (316L) | 4.243 |
| recoater | 0.0 | Blade-cartridge grip fin (6061, 4 mm, on the holder's front  | Process chamber body (6061-T6 through-frame from 5.5 in. pla | 22.091 |
| recoater | 85.83 | Blade-cartridge grip fin (6061, 4 mm, on the holder's front  | Floor-plate screws, M4 x 16 316, up through U-notches in the | 35.114 |
| recoater | 0.0 | Blade-cartridge grip fin (6061, 4 mm, on the holder's front  | Draw-latch strikes on the chamber's side faces (1807A61 stri | 48.374 |
| recoater | 0.0 | Blade-cartridge grip fin (6061, 4 mm, on the holder's front  | Floor-plate dowels, Ø6 x 20 316 (pressed into the plate, sli | 49.09 |
| recoater | 206.0 | Blade-cartridge grip fin (6061, 4 mm, on the holder's front  | Optics bridge posts (60 x 60 x 5 square 6061 tube, 10 mm end | 93.744 |
| recoater | 17.17 | Blade-cartridge grip fin (6061, 4 mm, on the holder's front  | Gas-loop + vacuum hoses (KF-25 SS bellows) | 99.046 |
| recoater | 206.0 | Blade-cartridge grip fin (6061, 4 mm, on the holder's front  | Laser guard panels (1.5 mm aluminium) | 207.239 |
