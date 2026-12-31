# Box feet on the rails: finite-element check

Wiegmann SSN4161208 (16 x 12 x 8 in., 304 stainless, 1.88 mm sheet) bolted through its four welded feet to the two 30-3030 rails with M6 A2-70 button heads. Made by `feet_fea.py`; every number is in `fea.json`. Pads are numbered 0 (+X,+Y), 1 (+X,-Y), 2 (-X,-Y), 3 (-X,+Y); X = +152 is the front (clamp side), the hinge is on the X = -148 side. Pad 0 is the raised one unless stated.

## What was modeled

- Tub: back, walls, the 32 mm inward flange at the top of the walls, the 20 mm raised collar and its 4 mm return, as one layer of C3D8I bricks through the 1.88 mm sheet; corners welded; bend radii and the 6.6 mm holes left out. Feet: 3.18 mm pads 50.8 x 31.75 mm under the back, tied to it over their whole area (a full weld; stitch or spot welds would be softer). Tabs past the end walls left out.
- Rails: rigid, compression-only contact (no penalty) over the two strips each side of the 8.13 mm slot. Sensitivity: rails as aluminum beams (E = 69 GPa, I = 2.79 cm4) pinned on posts at Y = +-275 mm, torsionally rigid.
- Screws: torque-controlled, so all four end at the same force F, put on a 6.6/14 mm washer annulus on the inside face of the back and reacted by the T-nut. 3, 4, 5 kN taken as 3.6, 4.8, 6.0 N m at a nut factor of 0.20 (dry stainless; lubricated threads give more force per N m). For the leaning cases the screws are springs of 1.5e5 N/mm (screw plus T-nut) from that preload.
- Lid closed: a 1.88 mm pan, 268.6 x 370.5 mm with a 22.2 mm skirt, tied rigidly to the flange along the hinge (330 mm) and over 20 mm at each of the four clamps; gasket ignored. Lid open: lid not modeled, its weight on the hinge line.
- Gravity on 10.9 kg of box (steel density scaled by 1.19 to match the spec-sheet mass) and 10 kg of contents, 24.5 N on each collar-stud footprint.
- Material 304: E = 193 GPa, nu = 0.29, yield 205 MPa annealed, working limit 140 MPa. Linear elastic, small displacements.

**Solver check.** The stiffness is assembled in the script and condensed onto the contact and screw degrees of freedom; contact is solved exactly on that system. The same mesh run through CalculiX 2.21 (C3D8I, three pads held, 1 kN on the fourth screw) gives the same displacements to 2e-07 (washer -285.4 um in both).

**Mesh check** (case 2, lid open, 0.5 mm, 4 kN; a 1.5x coarser mesh against the one used):

| mesh | elements | F to touch (N) | F to close (N) | seat residual (um) | pad 0 gap (um) | max VM tub away from feet (MPa) | max VM tub (MPa) | max VM feet (MPa) |
|---|---|---|---|---|---|---|---|---|
| lid open, coarse (h x 1.5) | 14,812 | 1,312 | 8,695 | 102 | 49 | 72 | 312 | 310 |
| lid open, working mesh | 33,592 | 1,297 | 11,996 | 100 | 49 | 83 | 319 | 482 |

The force to touch, the gaps, the seat heights and the stress away from the feet agree within 1 to 15%. The force to close under the washer does not (it hinges on 1 um at the washer's edge): read it as a rough figure. The peak stresses do not converge either: they sit at the corner of a pad's bearing edge on the rigid rail, a contact-edge singularity that grows as the mesh is refined. Read them as local yield and bedding of the pad edge and the aluminum rail top, not as a stress the box carries.

## Case 1: gravity

| lid | screws | pad reactions 0/1/2/3 (N) | seat drop 0/1/2/3 (um) | floor out-of-flat (um) | max VM tub (MPa) |
|---|---|---|---|---|---|
| open | none | 45/45/57/57 | 24.5/24.5/24.3/24.3 | 76.8 | 19.9 |
| open | 4 kN each | 46/46/57/57 | 23.8/23.8/23.8/23.8 | 76.3 | 50.9 |
| open | none, beam rails | 48/48/54/54 | 67.0/67.0/69.4/69.4 | 91.2 | 15.6 |
| closed | none | 51/51/51/51 | 24.3/24.3/24.3/24.3 | 76.3 | 19.9 |
| closed | 4 kN each | 51/51/51/51 | 23.8/23.8/23.7/23.7 | 75.9 | 50.9 |

With screws, the pad reaction shown is the contact force minus the screw force (the share of the weight). Seat drop is the vertical movement of each collar-stud footprint relative to the rails.

## Case 2: one pad high before tightening

The pad is delta above the plane of the other three; all four screws are then tightened to the same force. "Touch" is the force at which the pad first reaches the rail; "close" the force at which every bearing point under the washer (within 7 mm of the screw axis) is within 1 um of the rail, so the stack under the screw (head, back, pad, slot lips, T-nut) is clamped. The pad can still be tilted beyond that: "gap left" is the largest gap anywhere on its bearing area. Stiffness = force / delta. The seat residual is the largest distance of a collar seat from the best-fit plane through the four (the fourth seat is then 4x that from the plane of the other three); the seat drop is the largest seat movement.

### Lid open, rigid rails

| delta (mm) | F touch (N) | F close (N) | k touch (N/mm) | k close (N/mm) |
|---|---|---|---|---|
| 0.1 | 215 | 875 | 2,148 | 8,750 |
| 0.25 | 617 | 4,375 | 2,469 | 17,500 |
| 0.5 | 1,297 | 11,996 | 2,594 | 23,992 |
| 1.0 | 2,656 | 32,539 | 2,656 | 32,539 |

| delta (mm) | F (kN) | pad 0 closed | pad 0 gap left (um) | bearing in contact | seat residual (um) | seat drop (um) | floor out-of-flat (um) | max VM tub away from feet (MPa) | max VM tub / feet, edge peaks (MPa) |
|---|---|---|---|---|---|---|---|---|---|
| 0.1 | 3 | yes | 9 | 23% | 20 | 113 | 106 | 17 | 63 / 96 |
| 0.1 | 4 | yes | 9 | 23% | 20 | 113 | 106 | 17 | 63 / 95 |
| 0.1 | 5 | yes | 9 | 22% | 20 | 112 | 106 | 17 | 67 / 100 |
| 0.25 | 3 | no | 24 | 15% | 50 | 245 | 166 | 42 | 160 / 242 |
| 0.25 | 4 | no | 24 | 17% | 50 | 245 | 165 | 42 | 159 / 241 |
| 0.25 | 5 | yes | 24 | 18% | 50 | 245 | 165 | 42 | 159 / 240 |
| 0.5 | 3 | no | 50 | 10% | 100 | 464 | 304 | 83 | 319 / 482 |
| 0.5 | 4 | no | 49 | 12% | 100 | 464 | 304 | 83 | 319 / 482 |
| 0.5 | 5 | no | 49 | 13% | 100 | 464 | 304 | 83 | 319 / 481 |
| 1.0 | 3 | no | 102 | 1% | 195 | 897 | 594 | 163 | 636 / 963 |
| 1.0 | 4 | no | 100 | 7% | 197 | 898 | 593 | 165 | 637 / 963 |
| 1.0 | 5 | no | 100 | 9% | 198 | 900 | 592 | 165 | 637 / 962 |

### Lid closed, rigid rails

| delta (mm) | F touch (N) | F close (N) | k touch (N/mm) | k close (N/mm) |
|---|---|---|---|---|
| 0.1 | 656 | 5,438 | 6,562 | 54,375 |
| 0.25 | 1,812 | 16,992 | 7,250 | 67,969 |
| 0.5 | 3,688 | 38,719 | 7,375 | 77,438 |
| 1.0 | 7,500 | 86,250 | 7,500 | 86,250 |

| delta (mm) | F (kN) | pad 0 closed | pad 0 gap left (um) | bearing in contact | seat residual (um) | seat drop (um) | floor out-of-flat (um) | max VM tub away from feet (MPa) | max VM tub / feet, edge peaks (MPa) |
|---|---|---|---|---|---|---|---|---|---|
| 0.1 | 3 | no | 25 | 12% | 22 | 117 | 109 | 68 | 93 / 127 |
| 0.1 | 4 | no | 24 | 14% | 22 | 116 | 109 | 70 | 91 / 129 |
| 0.1 | 5 | no | 24 | 17% | 22 | 116 | 108 | 71 | 98 / 145 |
| 0.25 | 3 | no | 96 | 3% | 62 | 273 | 195 | 118 | 240 / 368 |
| 0.25 | 4 | no | 80 | 5% | 59 | 264 | 185 | 140 | 245 / 353 |
| 0.25 | 5 | no | 71 | 8% | 57 | 259 | 180 | 153 | 245 / 334 |
| 0.5 | 3 | no | 274 | 0% | 111 | 453 | 323 | 139 | 342 / 555 |
| 0.5 | 4 | no | 220 | 1% | 133 | 542 | 383 | 179 | 430 / 692 |
| 0.5 | 5 | no | 206 | 2% | 128 | 531 | 371 | 208 | 462 / 726 |
| 1.0 | 3 | no | 774 | 0% | 111 | 453 | 323 | 139 | 342 / 555 |
| 1.0 | 4 | no | 701 | 0% | 146 | 591 | 418 | 184 | 453 / 737 |
| 1.0 | 5 | no | 628 | 0% | 182 | 729 | 514 | 230 | 565 / 918 |

Away from the feet, the largest stress with the lid open is in the flange beside the collar near the corners of the opening, where the twist concentrates (the model's opening corners are sharp). With the lid closed it is at the clamps, where the lid is tied to the flange at three nodes per clamp; that overstates the local stress but shows that the clamps carry the twist.

Lid closed with the hinge-side pad 3 raised 0.5 mm instead: touch at 3,688 N, close at 38,719 N; at 4 kN the seat residual is 133 um.

### Rails as beams on their end posts (sensitivity)

| lid | delta (mm) | F touch (N) | F close (N) | at 4 kN: closed | gap left (um) | seat residual (um) | seat drop (um) |
|---|---|---|---|---|---|---|---|
| open | 0.25 | 238 | 2,062 | yes | 15 | 15 | 201 |
| open | 0.5 | 516 | 7,000 | no | 34 | 30 | 356 |
| open | 1.0 | 1,062 | 17,266 | no | 76 | 58 | 676 |
| closed | 0.25 | 336 | 2,844 | yes | 17 | 3 | 179 |
| closed | 0.5 | 719 | 8,500 | no | 39 | 4 | 308 |
| closed | 1.0 | 1,469 | 20,195 | no | 93 | 5 | 572 |

## Case 3: someone leaning on it (preload first, then the load; screws as springs)

| case | preload (kN) | screw tension 0/1/2/3 (N) | largest change (N) | largest shear (N) | bearing nodes lost 0/1/2/3 (negative: gained) | a pad separated | max VM tub away from feet (MPa) | max VM lid (MPa) |
|---|---|---|---|---|---|---|---|---|
| 3a_500N_down_lid_front_edge | 3 | 3,002/3,002/3,000/3,000 | 2.3 | 4 | -54/-54/1/1 | no | 103 | 87 |
| 3a_500N_down_lid_front_edge | 5 | 5,003/5,003/5,000/5,000 | 3.2 | 4 | -41/-41/1/1 | no | 103 | 87 |
| 3b_300N_horizontal_rim | 3 | 2,997/2,997/3,002/3,002 | -3.1 | 78 | 10/10/-29/-29 | no | 12 | 18 |
| 3b_300N_horizontal_rim | 5 | 4,997/4,997/5,003/5,003 | -3.1 | 78 | 6/6/-9/-9 | no | 12 | 18 |
| 3c_200N_push_open_lid | 3 | 2,996/2,996/3,003/3,003 | -4.1 | 57 | 13/13/-38/-38 | no | 205 | - |
| 3c_200N_push_open_lid | 5 | 4,996/4,996/5,004/5,004 | -4.4 | 57 | 5/5/-16/-16 | no | 205 | - |

Loads: (a) 500 N down over 15 lid nodes on the top front edge (X = 135.18, |Y| <= 50); (b) 300 N in -X over 15 lid nodes on the front skirt at Z = 223.5, |Y| <= 50; (c) 200 N in -X plus 53.8 N m about Y on the hinge line (lid open), the hinge taken to be at its open stop.

With the gasket ignored, (a) and (b) go through the lid's ties, so the stresses shown for them are at the clamp ties (three nodes each) and overstate the real ones. In (c) the hinge leaf passes the 53.8 N m to the 1.88 mm flange as a couple across 24 mm; the flange beside the collar reaches about 200 MPa (a hand check, 6 x 163 N mm/mm / 1.88^2, gives 280 MPa), and more at the ends of the hinge. That is above the 140 MPa working limit, so the open lid should not be used as a lever without a stop or stay that takes the push into the walls.

## Case 4: seating of the sealing washer

Slope of the inside face of the back under the worst of the four washers (best-fit plane over the 6.6/14 mm annulus) and the wedge it makes across a 14 mm washer, with the gap left between the raised pad and the rail under its washer. Compare with about 200 um of squeeze on a bonded seal's rubber lip. Rigid rails.

| lid | delta (mm) | 3 kN: slope mrad / wedge um / gap um | 4 kN | 5 kN |
|---|---|---|---|---|
| open | 0.1 | 0.02 / 0 / 0 | 0.02 / 0 / 0 | 0.01 / 0 / 0 |
| open | 0.25 | 0.16 / 2 / 2 | 0.12 / 2 / 1 | 0.10 / 1 / 1 |
| open | 0.5 | 0.78 / 11 / 7 | 0.55 / 8 / 6 | 0.37 / 5 / 4 |
| open | 1.0 | 2.29 / 32 / 23 | 2.04 / 29 / 19 | 1.81 / 25 / 16 |
| closed | 0.1 | 0.33 / 5 / 3 | 0.24 / 3 / 2 | 0.18 / 3 / 1 |
| closed | 0.25 | 2.42 / 34 / 43 | 1.84 / 26 / 25 | 1.35 / 19 / 15 |
| closed | 0.5 | 4.67 / 65 / 198 | 5.61 / 78 / 125 | 5.28 / 74 / 105 |
| closed | 1.0 | 4.67 / 65 / 698 | 6.17 / 86 / 600 | 7.68 / 107 / 501 |

Out-of-flat under a washer after taking out the slope stays under 12 um in every run.

## Limits of the model

- Linear elastic with exact unilateral contact; no friction at the pads (the in-plane hold is lumped at the screws), no yielding, no weld detail. The welded pad is treated as fully bonded to the back.
- The rails are rigid in the main cases. As beams on their end posts they are about as compliant at the feet as the box is in twist, so a real rail takes up part of a high pad by bending (see the sensitivity table), and its own twist, ignored here, would take up more.
- The T-nut and the rail's slot lips are not modeled. While a pad is still off the rail, the whole screw force bends the slot lips through the T-nut; check the T-nut's rated load before using 3 to 5 kN.
- Screw holes are not modeled; local stresses at the holes and under the heads are not reported.
