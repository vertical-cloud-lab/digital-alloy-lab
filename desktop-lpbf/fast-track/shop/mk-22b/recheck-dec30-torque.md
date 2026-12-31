# MK-22b's collar: clamp force, finger stress and set torque, worked again (Dec 30, evening)

Sterling asked for the collar's clamp force, the sleeve's stress and the set torque to be worked out by hand and with
a model of this check's own, not a re-run of `sleeve_fea.py`. Nothing here reads `sleeve_fea.py` or `fea.json`;
the comparison at the end does.

**Answer.** Set **1.00 N·m**, never over **1.25 N·m**, for a barrel of 25.8 mm or more; **1.25** and **1.50** under
25.8 mm. **Never tighten the collar on an empty sleeve.** This corrects the 0.75 N·m the README gave at the large end
of the barrel's band and the 1.00 at the small end; at a 27.0 barrel the figures are unchanged. The torque now waits on
nothing: the photo puts the barrel at 27.4 (+2.1/−1.8), so it is very likely over 25.8, and row L8 confirms it.

## Inputs

| | value | source |
|---|---|---|
| Sleeve | Ø34.96 (mid of 35.00 −0.02/−0.06), z 8 to 36 | drawing, `mk22b.py` |
| Bore | barrel + 0.04 (mid of +0.03, +0.02/0), from the lip at z 3 | drawing |
| Saw cut | plane y = 0, z 10 to 36, kerf 1.3 (1.0 to 1.6) | drawing note 5 |
| Collar | Climax GM2C-35-B: 35 bore, 57 OD, 15 wide, two M6 x 16 socket head screws, at z 21 to 36 | Climax catalog (GM2C series table), read Dec 30 |
| Collar's clearance on the sleeve | 0.016 to 0.055 mm radially (Ruland's equal: bore +0.012/+0.050) | `recheck-dec30.md` |
| 6061-T6 | E 68.9 GPa, ν 0.33, yield 276 MPa | ASM |
| Screw | M6, T = K F d; K 0.20 dry, 0.15 oiled, up to 0.25 for a dry black-oxide screw | common practice |
| Torque tool | ±6 % | ISO 6789's limit for a torque screwdriver |
| Hold | 333 N a finger on the barrel: a 50 N snag on the fiber, safety 2, friction 0.15, two fingers | the README's rule, kept |

The two screws pull one collar half onto one finger, so each finger is squeezed with **2 F = 2T / (K d)**: 1,667 N at
1.00 N·m and K 0.20; 1,333 N with a dry screw (K 0.25); 2,222 N oiled (K 0.15).

## By hand (`recheck/hand_calc.py`, `hand_calc.json`)

Each finger is a half-annulus cantilever from z 10, squeezed on the screws' line (z 28.5, 18.5 mm from the root).
On a 27.0 barrel: I = 3,970 to 4,180 mm⁴ about its own axis, 9.4 mm from the axis to the kerf faces. Taking the root
as fixed (beam and Timoshenko shear), the tip closes 1 mm per 50 to 52 kN; with a 1.35 allowance for the root,
41 to 43 kN. The body's stress at the root is 39 to 53 MPa at 1.00 to 1.50 N·m oiled, once the barrel props the
tip. With no barrel, it is 42 MPa per kN of squeeze: 92 MPa at 1.00 N·m oiled.

What the hand calculation can't do well is the share of each newton past first touch that reaches the barrel. Taking
the barrel as a prop at the tip gives 0.60, and with that the set torque would need to be 1.0 to 1.5 N·m. The model
below shows the share is 0.64 to 0.75 and rises with torque, because the collar's band pushes almost straight through
the wall onto the barrel once the top is in contact.

## Own model (`recheck/fe_model.py`, `fe_model.json`)

scikit-fem, 27-node hexes, a quarter of the piece (symmetric on x = 0, and on y = 0 below the cut's end), with the
flange as a round plate on the input plate. The collar half is a rigid body that can move toward the axis and rock;
the barrel is a rigid cylinder on the axis; both touch the sleeve by frictionless contact solved in the model
(penalty, active set). A mesh check (19,023 and 32,853 unknowns) moves the barrel force by 0.3 % and the body stress
by 4 %.

| barrel | first touch (bore +0.05) | barrel force a finger at 1.00 N·m, K 0.20, bore +0.05 | body, empty sleeve | finger at the top, empty |
|---|---|---|---|---|
| 25.6 | 0.45 N·m | 590 N | 38 MPa per kN | 30 kN/mm |
| 27.0 | 0.39 N·m | 679 N | 44 MPa per kN | 26 kN/mm |
| 29.5 | 0.31 N·m | 864 N | 62 MPa per kN | 20 kN/mm |

The collar's own clearance moves the barrel force by about ±8 % (0.01 to 0.06 mm: 620 to 717 N at 27.0).

**Rules.** Set: the smallest 0.25 N·m step at which the loosest bore still presses 333 N a finger with a dry screw
(K 0.25) and the tool 6 % low. Never over: the largest 0.25 N·m step at which the finger's body stays at or under
140 MPa (half of yield) with an oiled screw (K 0.15) and the tool 6 % high, with the collimator in.
(`recheck/torque_from_fe.py`, `torque.json`.)

| barrel | set | barrel force at set, dry, tool low | at K 0.20 | body at never over, collimator in | empty sleeve at never over |
|---|---|---|---|---|---|
| 25.6 | 1.25 | 525 N | 892 N | 60 MPa | 136 MPa (at 1.50) |
| 27.0 | 1.00 | 401 N | 679 N | 53 MPa | 130 MPa |
| 29.5 | 1.00 | 555 N | 864 N | 42 MPa | 182 MPa |

At 1.00 N·m a 25.6 barrel gets 323 N, just short, so the set torque is 1.25 under 25.8 mm (the crossing, between the
two runs). With the collimator in, nothing in this range comes near the limit. On an empty sleeve, the thin wall of a
29.5 barrel's bore takes the body to 182 MPa (66 % of yield) at 1.25 oiled, and the cut's sharp end yields locally:
hence the rule, on the drawing too, that the collar is never tightened without the collimator in.

**Marking.** At the set torque the barrel's contact on each finger is a patch about 35° wide on the crown, from about
z 25 to 35.6, at a mean pressure of 9 MPa; at the never-over torque, oiled, about z 21 to 35.6 and 16 to 17 MPa
(`recheck/contact_patch.json`). That is far under what dents bare or anodized aluminum or steel. A burr can mark it,
so deburr the bore and the cut's faces and blow out the chips. IPG publishes no drawing, material or clamping limit for
the collimator (`../../cad/vendor/laser-optics/FIDELITY.md`, row L1), so there is no maker's figure to check against.

**Squareness.** The two patches sit on ±y at the same height, so the clamp pushes the barrel toward the axis and doesn't
tip it, as long as its face is held on the lip while the screws come up. The lip (parallel to A within 0.02, cut with
the bore) sets the angle. Unseated, the clearance alone allows 1.5 mrad, 0.38 mm at the work plane with f 254, which
the calibration grid takes out.

## Against `sleeve_fea.py` and the README of Dec 30, morning

| | `fea.json` | this check |
|---|---|---|
| How the collar meets the finger | the band's face tied to a rigid body (it can pull as well as push) | contact, push only |
| Finger at the top, 27.0, empty | 38 kN/mm | 26 kN/mm |
| Body per kN of squeeze, empty, 27.0 | 58 MPa (z 11 to 20, next to the tie's edge) | 44 MPa |
| Torque to hold 333 N at K 0.20, bore +0.05, 27.0 | 0.84 N·m | 0.69 N·m |
| Set / never over at 25.6, 27.0, 29.5 | 1.00/1.50, 1.00/1.25, 0.75/1.00 | 1.25/1.50, 1.00/1.25, 1.00/1.25 |

The tie stiffens the band and puts a stress raiser at its edge, so `sleeve_fea.py` is on the safe side for stress and
for the torque needed at K 0.20. Its figures were right at K 0.20 exactly. What they lacked was the allowance for a dry
screw and for the torque tool; with those, the large-bore end needs 1.00 and the small-bore end 1.25.

**Tool.** A torque screwdriver whose range takes 1.00 to 1.50 N·m (an adjustable 0.8 to 5 N·m one; a 0.3 to 1.2 N·m
one doesn't reach 1.25), with a 5 mm hex bit no wider than 8 mm: on the machine one collar screw is 4 to 5 mm from
MK-09's flange (`recheck-dec30.md`). Set it with the head off the gantry, or use a slim bit on a torque handle.
