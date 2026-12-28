# FT-1 audit, Dec 26 round, 2 of 8: mechanical (does it go together?)

Issue 661. Report only: nothing in the design, the orders or another PR was edited.

**Status of this file: cold findings, second push (2026-12-28, 23:40 UTC).** Written before opening the earlier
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
  box's center, which is on the pads, 4.2 mm clear of each foot's second hole); use M6 x 14 instead of M6 x 12 on
  the same sealing washers and T-nuts, or M6 x 16 over one more flat washer. (Washer 1.5, floor 1.88 and pad
  3.18 mm make 6.56 mm under the head; the rail's slot is 9.17 mm deep as modeled, `box/slot30.py`, so a bare
  M6 x 16 reaches 9.44 mm and bottoms before it clamps.) Then carry +3.18 mm through everything that is fixed to the frame but meets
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
  each, and the recoater stage's end). The Wiegmann's stud, as its maker's STEP draws it, is a Ø8.4 neck from the
  floor up to a thin Ø15.9 collar at 23.2 to 25.4 mm, with the thread above (`box/stud_shape.py`): a clearance
  hole that passes the collar then sits round the neck with about 4.8 mm of play, so the stud holes don't locate
  the deck. The stud centers are 10.1 mm from the deck's ends, so an Ø18 hole leaves a 1.1 mm web.
- **How known.** M (drawing and `pieces.json` read directly; clash in `box/wieg_swap.json`), D (maker's drawing:
  3/8-16 x 5/8 collar studs, 1.00 in. inside).
- **Smallest fix.** Before MK-01's DXF goes to OSH Cut on Jan 4: change holes F to slots about 18 mm wide, open to
  the deck's ends, and drop the counterbores. Add two loose cups to the made pieces (about 18.4 mm tall, bored
  about Ø20 over the collar, a Ø10.5 hole in the top for the thread). Let the port plate's screws and dowels
  through the floor locate the deck, as PR 562 has them, and the studs only clamp it. Cut the back two studs
  about 8 mm above the floor, under the deck's top, with slots there too, and nothing has to be ground flush.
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

### M-07 The piston drive has no mechanical design, and four pieces on the lists are for the stage it replaced (should-fix)

- **Place.** `budget-35k/README.md` (499a3a4), "Motion": the piston is a BYU-built ball-screw stage whose pieces
  "(base plate, nut-to-platen carrier, motor bracket, rail base) are made at BYU in January". `shop/out/jan4.csv`:
  rows A07 to A16 buy its screw kit, rails, motor and stock; rows B0151 (MK-15a, OSH Cut), B0152 (MK-15b,
  SendCutSend), B0186 and B0187 (screws "X-VSR20A base down into the riser" and "MK-15c to the X-VSR20A platform")
  are still on it. `shop/out/cnc-compare.md`: MK-15c and the 84.6 mm rod MK-06a are made in 117 EB from Jan 6.
  `fab/out/pieces.json`: 79 made pieces, none for the drive. `cad/ft_model.py`: the piston is still the Zaber
  X-VSR20A on MK-15a/b. PR 562 (85ab455) `build-modules/cad/README.md`: "The drive does not fit as planned"
  (the motor hangs 157 mm under the bench top; a 141 x 117 mm opening in the bench top is needed), and its README
  lists "the tower, hanger and carriage-arm plates" under "Not done yet".
- **What goes wrong.** FT-1 can't lower its bed without this drive, and first tracks with a moving bed are planned
  for about Jan 11 to 14. Its parts are on the order list, but it has no place in FT-1's model, no drawing and no
  program, and where it hangs (support rails, bench opening) is settled only in PR 562's fit study. Meanwhile the
  pieces drawn for the bought stage go ahead: MK-15a and MK-15b would be bought on Jan 4, and MK-15c and MK-06a
  cut from Jan 6. PR 562's layout clamps the rod with its end 182 mm under the powder plane; the model's rod ends
  at 106.6 mm. A rod is not lengthened once its heater leads are potted in it.
- **How known.** M (the pieces list, the model's part heights, the order rows). Second way: the repo's own
  BYU-built study says "The piston brackets (MK-15a/b) are drawn for the KMTS50E" and need a redraw "before
  ordering" (`pareto/byu-built/details.md`, line 285), and PR 562 says "MK-15a/b ... wait".
- **Smallest fix.** Take MK-15a, MK-15b, B0186 and B0187 off the Jan 4 order and MK-15c off the shop queue.
  Decide the drive's layout (issue 435's stage or PR 562's interface) before MK-06a is cut, and cut the rod to
  that length: FT-0's bought collar works on a longer rod, with 90 mm to the bench top. Then draw the plates and
  the bench opening.
- **Who, by when.** Sterling decides; the rows before Jan 4; the rod's length before Jan 6 to 8.

### M-08 Jan 4 rows the box change makes wrong (should-fix, a few minutes each)

| Row (`shop/out/jan4.csv`, 499a3a4) | What it is | With the Wiegmann |
|---|---|---|
| E1 (B0093), E1 alt | the Saginaw box, and a fallback box | drop both: the Wiegmann is the box |
| E1 (B0088) | second quarter-turn latch for the Saginaw's door | drop: the Wiegmann has four clamps |
| E6 (B0087) | two toggle clamps at the door's front corners | drop: see "found fine" below; confirm at the first leak test |
| S5 (B0428) | lid interlock key L-bracket (SendCutSend) | redraw before ordering (M-04) |
| E4 (B0042) and the four M6 x 12 box screws | sealing washers and screws through the Saginaw's back holes | keep the washers; M6 x 14 (or x 16 on an extra washer) through new holes (M-01) |
| F1 (B0177) | four 3/8-16 nuts for the deck's clamp cups | keep; the cups themselves are on no list (M-03) |
| outside pieces (B0150) MK-01 | deck plate | change holes F first (M-03); its row already asks for PR 562's Ø57 port |
| G9 (B0299) | vent valve through the top of the door | its hole is in no program; place it on the smaller lid |

### M-09 The floor program cuts the old gland's holes (later)

PR 504 (cf54bf0) `O51002` cuts a Ø20 rod hole and four M5 clearance holes on a 25 mm square: MK-07's pattern.
The Jan 4 list (499a3a4) no longer orders MK-07 ("it can't seal PR 562's Ø57 port") and replaces it with port
plate S, which is not drawn. The Ø57 port swallows all five holes, so nothing is lost if they are cut first, but
the floor should be cut once, from port plate S's drawing. Fold into M-02's re-post.

### Shop programs (PR 504, cf54bf0)

`programs/findings.md` holds the helper's cold audit of all 195 programs (34 items). The lead run re-read the raw
lines behind its top items. Ratings here are the lead run's.

| Id | Piece (who makes it) | What goes wrong | Rating | Second way |
|---|---|---|---|---|
| P-01 | MK-19b, MK-21a port blocks (shop, from Jan 6) | `st25y/O21921` holds a 49 mm slug "40 mm out" (9 mm in the jaws), then turns and parts off at Z-39.087: between 0.4 mm clear of the jaw face and 1.1 mm into it, with a Ø20 drill and 3,000 rpm on the same grip | **must-fix before it runs** (a tool into the chuck; the slug can come out) | header and lines 58, 59, 174 and 175 read by the lead run |
| P-02 | MK-10a beam tube (shop, from Jan 6) | `st25y/O21011` is written for a 95.25 x 3.18 mm tube; the order list buys a 4 in. x 0.250 in. tube (row B0564), and no program turns it down. Run on the bought tube, the first rapid ("X97.25", then "Z1.") ends inside the tube's wall | **must-fix before it runs** | header and first moves read by the lead run; row B0564 |
| P-03 | MK-10a/b slitting on FX-2 | after seam 2 nothing holds the two half-shells while the 0.79 mm saw is in the kerf | should-fix (a broken saw and a scrapped tube) | lines 185 to 212 of `rotary/O31011` read; that a half moves is suspected |
| P-04 | MK-22b collimator adapter | in setup C the 3.3 mm drill's holder meets the flange unless its nose is Ø28 or less | should-fix | helper's CAD intersection; line 27 read |
| P-06 | port blocks | drawings and order rows have 2 in. and 2-1/2 in. bar; the programs need 2-1/4 and 2-3/4 in. | should-fix (order the right bar on Jan 4) | rows B0555, B0556 read |
| P-07 | MK-15c rod-end block | the clamp-screw hole is drilled Ø4.5 through both halves, so the far half can't be tapped M4 | later: the piece is probably obsolete (M-07) | line 38 of `haas/O11534` read |
| P-08 | every drilled hole | drills run at up to 188 m/min, about ten times the library's own comment, long drills included | should-fix (set at the machine if not re-posted) | formula in `fab/tools.py` |
| P-09, P-10 | all later setups | work offsets named from stock corners that are gone; one tool number meaning different tools | should-fix | helper's survey |

The rest (P-05 and P-11 to P-34) are in `programs/findings.md`; none of them is on a piece that is bought on
Jan 4.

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
| Box hold-down: holes, M6 x 14, and the feet's trim | M-01 | not drawn |
| Fan bracket's feet, G9 vent | named as not drawn in PR 504's README | not drawn |
| Beam-tube interlock switch mount | holes on MK-10c/d don't match the switch (fasteners F-05) | not drawn |

## Checked and found fine so far

- The deck (306 x 245 mm) still goes in through the 235.0 x 336.6 mm opening: tilted 20° or more about its long
  side, with 30.6 mm to spare lengthwise. It can go in and come out with the head in place. Under the lens the lid
  opens 24.7° (23.9° if the box stands 3.18 mm higher and the head is not raised), which leaves a slot 96 to
  100 mm tall at the front, and a search of the plate's path in the box's cross-section finds a way in at any
  lid angle from 12° up and over the two front studs (`stacks/deck_entry.py`, `stacks/deck_entry.png`). The
  path passes under the cover-slide holder with about 1 mm to spare, so take the holder off the lid first. The
  first push said 8° and "before the head is on"; both were wrong.
- The Wiegmann's lid holds its gasket where the Saginaw's door did not. At +50 mbar the lid carries 414 N; the
  lid's edge sags 0.02 mm between clamps against 2.3 mm of gasket squeeze (`stacks/stacks.py`). The two toggle
  clamps and the second quarter-turn latch on the Jan 4 list were for the Saginaw's door and are not needed (M-08).
- The Ø120 inner clamp ring clears the Wiegmann's gasket bead by 4.05 mm and the lip by about 6 mm.
- The Wiegmann's clamps, hasp and hinge clear the camera post, the window stack and the frame (nearest: a
  thermocouple cable at 3.8 mm).
- Screw torques, preloads and thread strip (27 joints) agree with PR 498's table within about 3 %.

## Stacks, sealing and access (lead run's own arithmetic, `stacks/`)

| Check | Result | Verdict |
|---|---|---|
| Lid bulge at the center, 1.88 mm skin, edges between simply supported and built in | 0.08 to 0.27 mm at +10 mbar; 0.4 to 1.3 mm at +50 mbar (0.75 to 2.5 mm if the skin is 1.5 mm) | fine at the working pressure; the beam tube needs 1.5 mm of free slide at the window flange so a fault doesn't push on the lens (optics helper to confirm) |
| Floor bulge, same bounds | 0.14 to 0.47 mm at +10 mbar; 0.7 to 2.3 mm at +50 mbar | fine: the deck is the datum for the bed and the recoater, and the relief opens below +20 mbar |
| Lid force and clamp load | 83 N at +10 mbar, 414 N at +50 mbar; about 100 N a clamp at worst | fine |
| Lid edge between hold-downs (longest span 238 mm) | sag 0.02 mm at +50 mbar against 2.3 mm of squeeze | fine: no extra clamps |
| Lid opening under the lens | touches the lens collar at 24.7°; slot 99.5 mm (23.9° and 96 mm on the feet with the head not raised) | everything inside is reached through that slot; cramped but workable |
| Deck in and out | path found at any lid angle from 12°, about 1 mm under the cover-slide holder | fine with the head in place; take the cover-slide holder off first |
| Rod side stiffness (1/2 in. x 0.035 in. 304 tube) | 0.1 mm of offset between the drive's clamp and the bore costs 55 N at 85 mm free length, 13 N at 137 mm | the drive's travel must be parallel to the bore within 5 mrad for the shallow bed (20 mm stroke) and 0.8 mrad for PR 562's 120 mm stroke: give the drive's hanger slots and an alignment step |

## Assembly order

No file gives a mechanical assembly sequence: `procedures/` (PR 505, 59cf1d8) covers receiving, operating, service
and alignment, and the README's states (S1 frame and optics, S2 box and interlocks, FT-0 fixed bed, FT-1 moving
bed) give only the order of the big pieces. That order puts the head on the gantry (S1) before the box exists
(S2), so the box is fitted under a head that is already aligned. Worked through on the model with the Wiegmann:

| Step | What | Catch |
|---|---|---|
| 1 | Bench: cut the piston drive's opening before the frame is anchored | PR 562's layout needs 141 x 117 mm; nothing in PR 294 cuts it (M-07) |
| 2 | Frame: base, support rails, posts, cross-beams, braces | 26 of 52 corner-bracket screws have under 60 mm of tool room once the knee braces are on (fasteners F-10): torque them first |
| 3 | Box, in the shop: every hole on all six faces, the two back studs cut, the feet's tabs sawn off, deburred and cleaned | locate the floor's holes from the two front studs and the lid's holes from the lid as it sits closed, not from wall or lid edges: the studs, the hinge and the lid's offsets are the maker's reference dimensions (M-02) |
| 4 | Box, on a bench with the lid wide open: deck over the studs, cups and nuts, recoater stage, the window stack and camera port on the lid | the last time the lid opens past 25°; everything later goes through a 96 to 100 mm slot |
| 5 | Slide the box in from the front, between the front posts and under the lens | with the feet's tabs on, the box is 469.9 mm long between posts 475 mm apart (2.55 mm a side), and the back tabs stop on the corner brackets (M-01); with the tabs off, 34 mm a side. The window flange's top passes 99 mm under the lens collar |
| 6 | Hold the box down: 4 x M6 x 14 from inside, at the corners | outside the deck's footprint, so reachable with the deck in; reach is 290 mm to the back pair, through the slot |
| 7 | From below: port plate S, the rod and plate from above (bottom end first: programs P-17), the drive on its hanger | the drive's travel has to be set parallel to the bore (stacks table); the floor must be bolted to the deck at the port, or the bed moves with the box's pressure (below) |
| 8 | Lid interlock switch and key, set with the lid closing on its gasket | M-04 |
| 9 | Split beam tube, lens collar, thermocouples | optics helper's findings to come |

The two corner brackets at the base of the back posts end up behind the box's back corners. Torque and mark them
before step 5.

**The bed against the piston when the box's pressure changes.** The piston hangs from the frame and the well
stands on the deck, on the floor. A bare 1.88 mm floor moves 14 to 47 µm per mbar at its center
(`stacks/stacks.json`: 0.14 to 0.47 mm at +10 mbar), more than a 30 µm layer for each mbar. The design ties the
floor to the 10 mm deck at the port (the gland's or port plate's screws go up through the floor into the deck),
and the deck spans to within 28 to 48 mm of the walls, which brings this down to about 1 to 2 µm per mbar
(deck bending 0.9 µm per mbar, the floor's edge strip about 0.4 to 1). Rated later, with one rule and one check:
never run with the port plate unbolted from the deck, and at commissioning put a dial indicator between the plate
and the well top and change the box's pressure by 5 mbar.

## Not checked yet

Frame stiffness and the 80/20 list (helper running), the optics hardware's fits, the head tilt and the dump
(helper running), assembly order, and the comparison with the earlier reviews.
