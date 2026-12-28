# FT-1 audit, Dec 26 round, 2 of 8: mechanical (does it go together?)

Issue 661. Report only: nothing in the design, the orders or another PR was edited.

**Status of this file: cold findings, first push (2026-12-28, 23:30 UTC).** Written before opening the earlier
reviews (`shop/rubber-duck-dec18.md`, `shop/duck/`, `assumptions-audit/`, `ablation/`, `study-rev-a1/review/system/`).
Ratings are provisional until each must-fix and should-fix has a second, independent confirmation; the comparison
with the earlier reviews, the tolerance stacks, frame stiffness, sealing and assembly order follow in later pushes.

## What was audited, and at which commits

Every branch head matched the commit named in the task.

| Topic | PR | Commit |
|---|---|---|
| Design, CAD, drawings, order list | 294 | 499a3a4 |
| Shop programs | 504 | cf54bf0 |
| Fasteners | 498 | fe653cc |
| Build modules (port plates, tall module) | 562 | 85ab455 |
| Hopper | 511 | cc3a034 |
| Gas monitoring and powder | 517 | 4395741 |
| Wiring and gas | 506 | 2837a3a |
| Power and safety | 500 | 7fdcf98 |

How the model was checked: the committed assembly `cad/out/ft-1.step` is from Dec 9 (113 parts) and no longer matches
`cad/ft_model.py` (last changed Dec 17), so the current model was rebuilt from `ft_model.py` at 499a3a4 (599 parts,
`box/build_ft1.py`). The maker's STEP of the Wiegmann box was put where the Saginaw is (same floor height, same
center, hinge at the back), and every part was tested against it with solid booleans (`box/wieg_swap.py`,
`box/wieg_swap2.py`; common volume over 0.5 mm³ counts as a clash).

## The Wiegmann SSN4161208, from the maker's own files

Sources: the maker's dimension drawing (Hubbell Wiegmann "HWDSSN4161208", as served by the distributor), the maker's
spec sheet, and the maker's STEP model. The files themselves are not committed; `box/wieg_measure.py`,
`box/wieg_detail.py` and `box/wieg_section.py` measure the STEP, and `box/wieg_sections.png` shows four sections.

| | Saginaw SCE-16EL1208SSLP (the design's box) | Wiegmann SSN4161208 | Source |
|---|---|---|---|
| Body | 16 x 12 x 8 in., 304 stainless | 16.00 x 12.00 x 8.00 in., 304 stainless, seams continuously welded, no knockouts | drawing, spec sheet |
| Wall | 0.075 in. (14 ga), from the maker's STEP | **not stated** on the drawing or the spec sheet. STEP: 1.88 mm tub and lid. STEP volume 1.331 x 10⁶ mm³ = 23.5 lb at 8.0 g/cm³ against the catalog's 24 lb; a 16 ga box of the same shape would be about 19.5 lb. Distributor listings say 14 ga. So 14 ga (1.9 mm) is likely but unconfirmed | STEP, spec sheet |
| Clear opening | 241.3 x 342.9 mm | **235.0 x 336.6 mm** (9.25 x 13.25 in.), inside an upturned lip | STEP |
| Depth, floor to lid's inner skin | 226.5 mm | 225.7 mm (**0.8 mm lower**) | STEP |
| Lid | 295 x 394 mm pan, concealed hinges, one quarter-turn latch through the door | 263.7 x 360.4 mm pan (10.38 x 14.19 in.) with a 22 mm skirt, continuous 13 in. hinge on one long side, **four screw-down clamps** (one per short end, two on the other long side) and a hasp, all outside the seal | drawing, STEP |
| Gasket | strip on the door | foam-in-place bead, modeled 12.7 wide x 6.4 tall, on the lip's 6 mm land | drawing, STEP |
| Back panel studs | 4 x 3/8-16 on 7.25 x 11.25 in., collar seat 12.7 mm above the floor | 4 x 3/8-16 x 5/8 collar studs on the same 7.25 x 11.25 in., collar Ø15.9, **seat 25.4 mm above the floor** ("1.00 I/S"), stud top 41.3 mm | drawing, STEP |
| Mounting | four Ø11.1 holes through the back on 10.50 x 14.50 in. | **no holes in the back.** Four stainless feet, 3.2 mm thick, 50.8 wide, under the corners and sticking out 31.75 mm (the STEP; the drawing says 0.63 in. to the hole) past each short end, Ø11.1 holes on 9.50 x 17.25 in.; each foot has a second Ø11.1 hole 15.9 mm inside the end wall (probably its plug weld) | drawing, STEP |
| Outside the walls | nothing | clamp brackets and screws to 7.9 mm beyond three walls, 202 to 232 mm above the back; staple to 234 mm | STEP |
| Ground | stud on the body | 1/4-20 x 1/2 stud on the body and one hanging 12.7 mm from the lid's inner skin, near the hinge-side corner | drawing, STEP |
| Weight | | 24 lb | spec sheet |

## What depends on the unconfirmed wall thickness

If the box turns out to be 16 ga (1.5 mm) rather than 14 ga (1.9 mm), measured with calipers on arrival:

| What | 14 ga (1.9 mm) | 16 ga (1.5 mm) | Action |
|---|---|---|---|
| Every level measured from the inside floor (deck, bed, rod, port plate) | as modeled | 0.4 mm shift of the floor against the outside, inside heights unchanged because the deck sits on the inside floor | none; the head's height is set at assembly |
| Screw and gland grip through a wall (window ring's 8 x M3, bulkheads, glands, sealing washers) | as modeled (the Saginaw's wall was the same) | 0.4 mm less grip: inside the washers' and gaskets' range | none |
| Floor and lid stiffness under the +20 to 50 mbar purge (plate stiffness goes with thickness cubed) | reference | about twice the bulge (1.9³/1.5³ = 2.0) | check the lid's bulge at the window stack and the floor's at the rod gland after the wall is measured (stack section, to come) |
| Window stack on the lid: the lid skin carries the Ø120 rings and the beam tube's lower half | reference | half the stiffness; a tilted window moves the beam little, but the clamp load on the gasket changes | same check |
| Stalled-beam burn-through margin of the walls and lid | reference | thinner wall, shorter time | **for the safety audit** (not rated here) |
| Tapping into the wall (if any thread is cut straight into sheet) | 1.9 mm gives under two M4 threads | less | none found drawn; use nuts or rivet nuts |
| Hole-saw and mill feeds in the box programs | as posted | lighter | set at the machine |
| Weight on the support rails | 10.7 kg | 8.9 kg | none |

Nothing on the Jan 4 order list depends on 1.9 against 1.5 mm. The lid's and floor's flatness as received matter more
than the gauge.

## Findings (cold, provisional ratings)

Rating: must-fix = could hurt someone, damage the laser or head, or the machine can't work; should-fix = would cost a
week or about $500; later = everything else. "How known": M = measured on the files, C = calculated, D = maker's data
sheet or drawing, S = suspected.

### M-01 The Wiegmann can't be bolted down the way the design holds the box (should-fix)

- **Place.** `cad/ft_model.py` (499a3a4) lines 159 to 162 and 959 to 970 (`rail_dy = 5.25 in.`, "support rails at
  the box's mounting holes"), `cad/vendor/enclosure-frame/ef_parts.py` `box_mounting()` (4 x M6 x 12 button heads on
  sealing washers through the Saginaw's back holes into T-nuts in the support rails' top slots).
- **What goes wrong.** The Wiegmann has no holes in its back. It stands on four welded feet, so its back is 3.18 mm
  above the rails. With the box in the designed place: the feet rest on the rails; the feet's own holes are 12.7 mm
  inboard of the rail slots, over solid rail; **both back feet's tabs run into the 30-4302 corner brackets at the
  base of the back gantry posts** (overlap 1,958 and 1,722 mm³, and 90 mm³ with each bracket's M6 screw), and the
  tabs end 2.55 mm from the posts. The designed screw positions fall on the feet's pads, 13.1 mm from each foot's
  second hole.
- **How known.** M (`box/wieg_swap2.log`, section A; `box/foot_holes.py`), D (maker's drawing: no back holes, feet
  on 9.50 x 17.25 in.).
- **Smallest fix.** Keep the frame as drawn. Saw the two back feet's tabs off flush with the end walls (or all
  four); drill four Ø6.6 holes through pad and floor at the designed positions (184.15 mm and 133.35 mm from the
  box's center, which is on the pads, 4.2 mm clear of each foot's second hole); use M6 x 16 instead of M6 x 12 on
  the same sealing washers and T-nuts. Then carry +3.18 mm through everything that is fixed to the frame but meets
  the box: the head's height (the cross-beams slide on the posts, so it is set at assembly), the beam tube's length
  between the lens and the lid, and PR 562's drive hanger on the support rails against the port plate in the floor.
  If the feet turn out to be bolted rather than welded, take them off and nothing changes.
- **Who, by when.** Whoever owns the box programs and the frame (Sterling to decide), before the 80/20 cut list goes
  out on Jan 4 (no cut length changes with this fix) and before the box is cut.

### M-02 The six box programs are written for the Saginaw and must not be run on the Wiegmann (should-fix)

- **Place.** PR 504 (cf54bf0) `shop/programs/out/box.md` and `haas/O51001` to `O51006`.
- **What goes wrong.** Their G54 datums are the Saginaw door's return edges and wall outsides. The Wiegmann's lid is
  264 x 360 mm against 295 x 394 mm and sits offset on the tub, so run as posted O51001 would bore the Ø94 window
  about 15 mm off the beam axis (11.6 mm and 10.1 mm in the two directions), and it would cut the two 20.1 mm square
  latch cutouts through a lid that needs none (the Wiegmann's clamps are outside the seal). The front wall's lid
  switch holes (X 353.2 and 373.2) land on a clamp bracket (M-04). The floor program has no holes for holding the
  box down (M-01). Hole positions that are dimensioned from the box's center (rod hole, port plate, the deck's
  studs) still hold; the ones dimensioned from an edge don't.
- **How known.** M (datum offsets from the maker's STEP against `box.md`'s tables), D.
- **Smallest fix.** Re-post the six programs from a model that has the Wiegmann in it, with each face's datum
  probed on the real box (lid: the skirt's outside edges; walls: the outside faces), drop the latch cutouts, add
  the hold-down holes, and proof each face with a spot-drill pass before cutting. Measure the real box first
  (lid offsets 0.72, 0.91 and 0.59 in. on the drawing are reference dimensions).
- **Who, by when.** The programs' author (a Claude run on PR 504) once the box is measured, about Dec 30; before
  the box goes on the VF-4.

### M-03 The deck plate's stud holes fit neither box (should-fix)

- **Place.** `fab/out/pieces.json` and `fab/drawings/MK-01.pdf` (499a3a4): holes F, "4 x 5.50 plain through - the
  box's four #10 panel studs (4.8)", counterbored from both sides; PR 504 (cf54bf0) `haas/O10101_MK-01_A.nc` and
  `O10102_MK-01_B.nc` cut them; `cad/ft_model.py` instead has Ø18 clearance over the front two studs, two turned
  clamp cups and the back two studs cut off flush.
- **What goes wrong.** Both boxes have 3/8-16 collar studs (9.5 mm thread, Ø15.9 collar). A 5.5 mm hole doesn't pass
  them, so the deck as drawn can't go onto the floor. The cups that hold the deck down in the model are not among
  the made pieces, and they are sized for the Saginaw's 12.7 mm collar: on the Wiegmann the collar seat is 25.4 mm
  up, 15.4 mm above the 10 mm deck, so the modeled 5.7 mm cups and nuts clash with the stud (90 mm³ each) and the
  cups must be about 18.4 mm tall. The back two studs still have to be cut off (they clash with the deck, 542 mm³
  each, and the recoater stage's end).
- **How known.** M (drawing and `pieces.json` read directly; clash in `box/wieg_swap.json`), D (maker's drawing:
  3/8-16 x 5/8 collar studs, 1.00 in. inside).
- **Smallest fix.** Before MK-01's DXF goes to OSH Cut on Jan 4: change holes F to clearance for the collar (Ø17 to
  18, or slots open to the edge where the web would be under 2 mm), drop the counterbores, and add the two cups
  (about 18.4 mm tall for the Wiegmann, Ø10 bore) to the made-pieces list. Decide in the same step whether the
  deck is held by all four studs (then no stud is cut, and the stage's end must clear the back ones).
- **Who, by when.** The fab pack's author (Claude run on PR 294) with Sterling's decision, before the Jan 4 order.

### M-04 The lid interlock switch lands on a lid clamp, and its key bracket has to change (should-fix)

- **Place.** `cad/ft_model.py` (499a3a4) parts "S5 Lid interlock: Omron D4NS-2CF" and "Lid interlock key ... on its
  L-bracket on the door"; PR 504 (cf54bf0) O51003's two switch holes.
- **What goes wrong.** With the Wiegmann, the switch body on the front wall overlaps one of the two front clamp
  brackets (1.3 mm³, touching), the key's L-bracket passes 3.1 mm from that bracket and 2.7 mm from the gasket, and
  the lid's edge is about 10 mm further in than the Saginaw door's (the lid's skirt is 17 mm inside the wall plane).
  The key bracket is not drawn as a made piece. A key that doesn't meet its switch means the lid interlock can't be
  commissioned.
- **How known.** M (`box/wieg_swap2.log`, section B), D.
- **Smallest fix.** Move the switch about 10 mm along the wall, clear of the clamp bracket, and draw the key
  bracket for the Wiegmann's lid (its skirt is outside the seal, so the bracket can screw to the skirt without a
  sealed hole). Check the key's entry radius against the continuous hinge's axis (6.9 mm inside the wall face).
- **Who, by when.** The interlock's owner (PR 500 and the model), before the box is cut. Also passed to the safety
  audit.

### M-05 The scan head's mounting plates are drawn to an estimated pattern (should-fix, verify today)

- **Place.** `fab/out/pieces.json` (499a3a4): MK-09a holes A, "PATTERN EST. (SCANLAB's drawing gives M6 screws and
  6 h6 pins, no positions ...)", and its own change note "not here yet: the window for the head's DIGITAL_IN and
  POWER IN plugs ... and holes for the input stack's rail and base plate"; MK-09f holes A, "PATTERN EST. (no holes
  known there ...)"; MK-09d's note that it "needs the model's notch ... and the slot before it is made". PR 504
  (cf54bf0) O10911 to O10913 cut MK-09a as drawn.
- **What goes wrong.** MK-09a, MK-09d and MK-09f are on the Jan 4 OSH Cut list. Made as drawn, the flange plate
  covers the head's two sockets and its four M6 may not meet the head's threads; the far-side plate has nothing to
  screw into.
- **How known.** M (the fab pack's own notes; the fasteners helper measured a 977 mm³ overlap of the fab plate with
  the model's sockets, `fasteners/findings.md` F-02).
- **Smallest fix.** The head is due today. Measure its entrance-face pattern, pin holes and socket positions, and
  whether the far face has any thread, then redraw MK-09a, MK-09d and MK-09f before they are ordered. If the
  far face has no threads, drop MK-09f's four screws or use a clamp bar (do not tap a used head's housing).
- **Who, by when.** Whoever unpacks the head (measure, Dec 28 to 30); the fab pack's author (redraw) before Jan 4.

### M-06 The model and the drawings are not the machine being bought (later, but it hides the items above)

- **Place.** `cad/ft_model.py`, `cad/out/ft-1.step` (stale, Dec 9), `budget-35k/bought.csv` and `byu-built.csv`
  (499a3a4).
- **What is different.** The piston in the model is a Zaber X-VSR20A; the plan is a BYU-built ball-screw drive
  (issue 435, PR 562's module). The dump in the model is the EKSMA on stand MK-31; a Kentek dump was bought, with
  a diverging lens on its stand. The recoater stage bought is a used X-LSM150A where the model has an X-LSM150B.
  The box is the Saginaw. Each swap changes mounting holes that are in the made-pieces list or the box programs.
- **Smallest fix.** One pass of `ft_model.py` to the bought parts before any plate or box program is cut from it,
  then regenerate the assembly STEP, fab pack and fastener schedule.
- **Who, by when.** Claude runs on PR 294, in the first week of January.

### Fasteners (PR 498, fe653cc)

`fasteners/findings.md` holds the helper's cold audit: 27 torques recomputed within about 3 %, no screw over
0.73 of proof, the scan-head joint's slip margin, and three screw lengths that bottom (M6 x 20 into a 9.2 mm
T-slot, M3 x 35 into 8 mm holes, M6 x 30 through a 3 mm flange). Its ratings are being re-checked.

## Needed but not drawn (so far)

| Piece | Why it is needed | State |
|---|---|---|
| Port plate S (PR 562) | closes the Ø57 port in the floor round the rod; replaces MK-07 | not drawn; not in the order rows |
| BYU piston drive: base plate, nut-to-platen carrier, motor bracket, rail base, hanger plate on the support rails | the piston | to be checked against PR 562 (85ab455) in the next push |
| Kentek dump's stand and its diverging-lens holder | the dump replaces the EKSMA that MK-31 was drawn for | not drawn |
| Head-tilt shim (1° in the README, 1.5° per the Dec 19 item) and the 6 mm move of the head | window back-reflection | not drawn; MK-02d and MK-02e depend on it |
| Lid interlock key bracket | S5 | not drawn; changes with the Wiegmann (M-04) |
| Deck clamp cups, 2 | hold MK-01 on the studs | in the model only; too short for the Wiegmann (M-03) |
| Box hold-down: holes, M6 x 16, and the feet's trim | M-01 | not drawn |
| Fan bracket's feet, G9 vent | named as not drawn in PR 504's README | not drawn |
| Beam-tube interlock switch mount | holes on MK-10c/d don't match the switch (fasteners F-05) | not drawn |

## Checked and found fine so far

- The deck (306 x 245 mm) still goes in through the 235.0 x 336.6 mm opening, tilted at 8° or more, with about
  23 mm to spare; it has to go in before the head is on, because the lid then opens only about 24° under the lens.
- The Ø120 inner clamp ring clears the Wiegmann's gasket bead by 4.05 mm and the lip by about 6 mm.
- The Wiegmann's clamps, hasp and hinge clear the camera post, the window stack and the frame (nearest: a
  thermocouple cable at 3.8 mm).
- Screw torques, preloads and thread strip (27 joints) agree with PR 498's table within about 3 %.

## Not checked yet

Tolerance stacks, frame stiffness, sealing, assembly order, the lathe and mill programs for the Jan 6 pieces
(helper running), and the comparison with the earlier reviews.
