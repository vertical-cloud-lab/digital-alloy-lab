# MK-22b's collar torque, checked by Fable (Dec 31, 01:00 UTC)

**The current figure is right: set 1.00 N·m, never over 1.25, for a barrel of 25.8 mm or more; set 1.25, never over
1.50, under 25.8; never tighten the collar on an empty sleeve.** I worked it by hand from the drawing, Climax's GM2C
table (35 bore, 57 OD, 15 wide, M6 clamp screws) and the screw size before reading any earlier note, then wrote a
contact model without reading `recheck/fe_model.py` or `sleeve_fea.py`. Scripts: [`fable-check/`](fable-check/).

## What each step gave

1. **The collar's pull, by hand.** T = K F d with d = 6 mm. Thread and head friction of 0.12 to 0.20 give K 0.17 to
   0.27, so 0.20 with 0.15 to 0.25 either side is fair. Both screws pull one collar half, so each half of the sleeve
   is pushed toward the axis with 2T / (K d): **1,667 N at 1.00 N·m** (1,333 N dry, 2,222 N oiled).
2. **How much the sleeve takes, by hand.** This is where a hand calculation runs out. If each sawn half keeps its
   shape and bends as a beam from the cut's end, closing a 0.05 mm bore clearance takes 1,130 to 1,770 N, all of the
   pull. If its crown just flattens under the collar, it takes 90 to 450 N. Nothing by hand says which
   ([`fable-check/hand.py`](fable-check/hand.py)).
3. **My contact model** ([`fable-check/fe.py`](fable-check/fe.py), 26,000 unknowns): a quarter of the part with its
   flange, a rigid collar half with its own clearance that can tilt, a rigid barrel, both touching by contact only.
   The answer is between the two hand cases. The half first touches the barrel at the sleeve's top end, and from
   there 65 to 75 % of each further newton reaches the barrel.

## Against the Dec 30 evening figures

| | barrel 25.6 | 27.0 | 29.5 |
|---|---|---|---|
| Half-sleeve's stiffness at the top, empty: mine (theirs) | 28 (30) kN/mm | 24 (26) | 18 (20) |
| First touch, bore 0.05 over, K 0.20: mine (theirs) | 0.42 (0.45) N·m | 0.36 (0.39) | 0.27 (0.31) |
| Force on the barrel per half at 1.00 N·m, K 0.20, bore 0.05 over: mine (theirs) | 599 (590) N | 689 (679) | 860 (864) |
| Same at the set torque, dry screw, tool 6 % low: mine (theirs) | 534 (525) N at 1.25 | 410 (401) at 1.00 | 556 (555) at 1.00 |
| At 1.00 N·m, dry, tool low: mine (theirs) | 329 (323) N | | |
| Stress in the half's body, empty, per kN of pull: mine (theirs) | 41 (38) MPa | 48 (44) | 69 (62) |

Two models written separately agree within 2 % on the force and about 10 % on stiffness and stress. A finer mesh
(40,000 unknowns) moves my force by nothing and the stress by 4 %.

## The three torques this part has had

- **1.25 to 1.75 N·m: too high.** It came from a model that held the collar still along the sleeve. It would squeeze
  the barrel with about 3 kN a side at the top of that range, several times what holding it needs, on a collimator
  whose maker gives no limit. On an empty 29.5 bore it would yield the sleeve at the root.
- **0.75 to 1.00 N·m: no margin at the two ends.** With a dry screw and the tool reading low, 0.75 on a 29.5 barrel
  gives about 340 N a half and 1.00 on a 25.6 barrel 329 N, against the 333 N the rule asks for. Neither would have
  let go, but nothing was left over.
- **1.00, never over 1.25 (1.25 and 1.50 under 25.8 mm): right.**

## Slip, marking and the sleeve's stress

| | 25.6 at 1.25 | 27.0 at 1.00 | 29.5 at 1.00 |
|---|---|---|---|
| Force on the barrel per half: worst case (dry, tool low, bore 0.05 over) to K 0.20 with bore 0.03 over | 534 to 1,186 N | 410 to 936 | 556 to 1,161 |
| Pull along the axis it resists (friction 0.15, both halves), worst case | 160 N | 123 N | 167 N |
| Twist it resists, worst case | 2.0 N·m | 1.7 N·m | 2.5 N·m |
| Contact patch on each half, K 0.20 | 3.8 to 9 mm long at the top end, 7 mm wide | 3.8 to 8 mm | 5 to 13.5 mm |
| Mean contact pressure, K 0.20 | 16 to 34 MPa | 15 to 25 MPa | 13 to 25 MPa |
| Sleeve with the collimator in, at never over, oiled: body / at the root | 42 / 88 MPa | 39 / 86 | 44 / 85 |
| Empty sleeve at the set torque, K 0.20: body / at the root | 85 / 150 MPa | 80 / 138 | 115 / 183 |

- **It can't slip** in any use I can see: the worst case resists 120 N along the axis, many times the collimator's
  weight and more than twice a 50 N tug on the fiber.
- **It won't mark the barrel by pressure.** My patches are shorter than the earlier note's (it gives 9 MPa on a patch
  from z 25 to 35.6, for a tighter bore). With the loosest bore the grip is a 4 to 5 mm patch at the sleeve's top end
  at 25 to 34 MPa. Even three times that at the edge is under half of 6061's yield. A burr or a chip is what would
  mark it, as the README says.
- **The sawn sleeve is safe with the collimator in.** The barrel stops the halves after 0.015 to 0.025 mm, so more
  torque adds little stress: under 45 MPa in the body and 90 MPa at the root at the never-over torque. The bar's
  guaranteed yield is 241 MPa (ASTM B221, 6061-T6511); the 276 MPa in the earlier notes is the typical value.
- **Empty, it is not safe,** so the rule stands. On a 29.5 bore the root reaches 183 MPa at the set torque itself,
  and reaches yield with an oiled screw.

## What the answer rests on

- **The bore, measured after the saw cut.** Each 0.01 mm of extra diameter uses up 0.05 to 0.08 N·m (0.07 to 0.10
  with a dry screw). At 0.10 over, a 25.6 barrel at 1.25 N·m would get about 120 N a half in the worst case. The
  README's stop at 0.05 over is what protects this, and it has to be kept.
- **The collar halves tilting with the sleeve,** by 0.4 to 0.7 mrad each. Free, as modeled: 689 N at 27.0. With the
  screws resisting as bent beams: 611 N. Locked: 126 N. They do tilt, since the screws are turning as they settle,
  so bring both up together in steps as the README says.
- **A stiff barrel.** Both models take it as rigid. IPG gives no wall thickness.

Because of the first of these I added one step to the README's fitting list: a light pull and two-finger twist on
the barrel after torquing, before the cable is clamped.

## Changed

- [`README.md`](README.md): the new step 5; the yield figure; and the contact patch, which the README gave two ways
  (z 23 to 35.6, and "to about z 31 at 3 N·m"). No torque, drawing or STEP changed.
