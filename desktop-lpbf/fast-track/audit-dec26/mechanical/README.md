# FT-1 audit, Dec 26 round, 2 of 8: mechanical (does it go together?)

Issue 661. Report only: nothing in the design, the orders or another PR was edited.

**Status of this file: cold findings, fourth batch (2026-12-29, 00:05 UTC).** Written before opening the earlier
reviews (`shop/rubber-duck-dec18.md`, `shop/duck/`, `assumptions-audit/`, `ablation/`, `study-rev-a1/review/system/`).
Ratings are provisional until each must-fix and should-fix has a second, independent confirmation; the optics
hardware's fits and the comparison with the earlier reviews follow in later pushes.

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
| Wall | 0.075 in. (14 ga), from the maker's STEP | **not stated** on the drawing or the spec sheet. STEP: 1.88 mm tub and lid. STEP volume 1.331 x 10⁶ mm³ = 23.5 lb at 8.0 g/cm³ against the catalog's 24 lb; a 16 ga box of the same shape would be about 19.5 lb. The distributor's catalog page for this family (which lists SSN4161208) says "Fabricated from 14-gauge type 304 or 316L stainless steel". So 14 ga (1.9 mm) is likely; confirm with calipers | STEP, spec sheet, distributor's catalog |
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
  If the feet turn out to be bolted rather than welded, take them off and nothing changes. The other way to
  take up the 3.18 mm is in the 80/20 cut list (M-15): support posts 3.18 mm shorter, which keeps every height
  in the model, including S1's target.
- **Who, by when.** Whoever owns the box programs and the frame (Sterling to decide), before the 80/20 cut list goes
  out on Jan 4 (see M-15 for the one cut length that may change) and before the box is cut.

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
- **To confirm on the box.** Whether the lid comes off. The Saginaw's door lifted off its L-pins, and O51001 is
  written for a loose door lying on the table. The Wiegmann has a continuous hinge with a Ø3 pin 330 mm long (the
  maker's STEP); the catalog says "pull hinge pin to remove doors" for other families and nothing for this one. If
  the pin is staked, the lid is cut on the box, opened flat and supported, and that is a different setup.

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
- **What goes wrong.** FT-1 can't lower its bed without this drive, and the Jan 4 list wants FT-1's parts in by Jan 28
  (`budget-35k/README.md` still says Jan 11). Its parts are on the order list, but it has no place in FT-1's model, no drawing and no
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
- **Who, by when.** Sterling decides; the rows before Jan 4; the rod's length before MK-06a is cut (the shop queue starts Jan 6).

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

### M-10 Nothing sets the build plate level with the powder plane (should-fix)

- **Place.** `fab/out/pieces.json` (499a3a4): MK-06a to MK-06d, "length 84.6 +-0.1; ends square within 0.05";
  MK-04 and MK-25, "rod socket 12.95 +0.05/0 x 8.0" on a 12.62 to 12.73 mm rod, held by one M3 dog-point set
  screw; MK-03 and MK-24 bores with 0.1 mm a side. Procedure P-07d (PR 505, 59cf1d8), section 3 step 7: "Pass if
  every gap is within ±0.02 mm of their mean", and if not, "take the disc off, clean both faces again, and refit".
- **What goes wrong.** The socket is 0.2 to 0.4 mm loose over 8 mm, so its wall doesn't set the plate's attitude;
  the plate sits on the rod's end face, a Ø12.7 ring. At the drawing's limit that ring tilts the plate 3.9 mrad:
  0.12 mm across the Ø30 build area and 0.44 mm along the T3 plate. The bore only caps the tilt at 5.7 to
  6.7 mrad. P-07d's pass mark needs 1.3 mrad on the Ø40 (rod end square within 0.017 mm) and 0.36 mrad along the
  T3 plate (0.0045 mm, which no drawing tolerance can hold). With every tolerance drawn at random inside its
  limit, the Ø40 plate passes the check 23 to 55 % of the time and the T3 plate 17 to 29 %
  (`stacks/plate_level.py`). The check's only remedy is to clean and refit, which doesn't move a rod end, and the
  rod can't be re-faced once the leads are potted in it. The first layer is then up to four 30 µm layers thick on
  one side of the Ø30 area, and the first tracks are read as a parameter problem.
- **How known.** C (worst case by hand; Monte Carlo over the drawings' tolerances), M (no leveling screw, shim or
  spherical seat in any plate's drawing). The procedure's own estimate agrees on the sensitivity: "a 63 µm grain
  under the disc tilts its face by about two layers".
- **Smallest fix.** Before MK-06a is cut (from Jan 6): change its end callout to "top end square to the gland
  zone within 0.01, faced in the same chucking", and give MK-04's and MK-25's socket floor "flat and parallel to
  the top face within 0.01". Add a leveling step to P-07d: steel shim leaves (0.02 to 0.10 mm) between the heater
  plate and the substrate at the low side, then repeat the check. For the T3 bed draw three jack screws or a
  shim set; tolerance alone will not level a 112 mm plate from a 12.7 mm seat.
- **Who, by when.** The fab pack's author for the two callouts, before Jan 6; the procedures' author for the shim
  step, before first tracks (Jan 28 on the Jan 4 list).

### M-11 The T3 rod's lead window leaves one thin web (should-fix before MK-06c is cut; the fab pack already flags it)

- **Place.** `fab/out/pieces.json` (499a3a4), MK-06c's own note: "NOT RESOLVED (#363): 5 notches 7 wide on a Ø12.7
  tube overlap ... together they open a 258 deg window 6.5 tall at the socket mouth and leave one 102 deg web".
- **What this audit adds.** The web's section is 9.3 mm² with a second moment of 4.0 mm⁴ about its weak axis,
  0.7 % of the whole tube's 578 mm⁴ (`stacks/plate_level.py`). The web is on the set screw's side, so the
  plate's long edges rock: 3.7 N at a long edge moves that edge 0.02 mm, and 23 N there (or 54 N at an end of
  the plate) yields the web (annealed 304, 205 MPa). A hand pressing on the plate to unscrew a substrate, or a
  wiper rope that drags more on one side, is enough. The three-notch Ø40 rod (MK-06a) keeps 44 % of the tube's
  stiffness and is fine.
- **Smallest fix.** Two or three wider shared windows with webs between them, or bring the T3 leads down outside
  the rod. Decide before MK-06c is cut; it is not among the Jan 6 cuts.
- **Who, by when.** The T3 bed's owner, before the T3 rod is made.

### M-12 Box holes: one too small, some in no program, one gland with no hole (later; fold into M-02's re-post)

Measured on the built model and PR 504's `out/box.md` (cf54bf0), against `shop/out/jan4.csv` and `parts.csv`
(499a3a4):

| Hole | Model and order | Box programs | Action |
|---|---|---|---|
| Well-block leads, back wall at (x -95, z -10) | an M20 gland (`cad/ft_electrical.py` lines 999 to 1000) | O51004 cuts Ø16.0, as `ft_model.py` line 1402 still does | cut Ø20.5 |
| Recoater and vibration-motor cables, back wall at (x -125.4, z 40) | the cables pass here through "a 2-hole insert"; the model draws no gland here, and draws a spare M16 gland at (x -120, z -32.7), where the wall has no hole | O51004 cuts Ø16.0 at (x -125.4, z 40) | put the M16 gland and its two-hole insert on the list for this hole; drop the spare or cut its hole |
| Vent with a ball valve "through the top of the door" (G9, B0299) | on the Jan 4 list | none | place it on the Wiegmann's lid and add it |
| Purge diffuser "low on one box wall" (G9, B0267) | on the Jan 4 list | none; not in the model | place it and add it |
| Passive relief, "opens below +20 mbar" (E6, B0101) | on the Jan 4 list | none; no port in the model | say where it connects (a wall port or a tee outside) |
| Box hold-down, 4 x M6 through pad and floor (M-01) | new | none | add |
| Lid interlock key bracket, fan bracket's feet | S5 (B0428); E7 | none (PR 504's README says so) | add after the redraws |
| Rod hole Ø20 and 4 x M5 (MK-07) | replaced by PR 562's Ø57 port and port plate S | O51002 still cuts MK-07's | M-09 |

### M-13 Nothing stops the lid short of the scan head, and nothing holds it open (should-fix, an hour's work)

- **Place.** `cad/ft_model.py` (499a3a4), `P["door_open_deg"] = 21`; README line 385: "The door swings free to
  25° ... at 26° the door's camera port meets the beam tube's lens collar". No stay, stop or prop is in the model,
  the order list or the procedures (searched for stay, stop, prop, strut and lanyard).
- **What goes wrong.** On the Wiegmann's hinge the first contact comes at 23.5°: the layer camera on the lid
  meets the head's input mirror block; at 25.3° the window flange meets the lens collar
  (`optics-fit/lid_swing.json`; the lead run's own check without the camera gave 24.7° at the collar). The
  dressed lid weighs about 2.7 kg and takes 16 N at its front edge to hold (`box/` volumes, this run). It is
  opened for every plate change, by hand, toward the used scan head, with nothing to stop it and nothing to hold
  it while both hands work through a slot under 100 mm tall.
- **How known.** M (two swing checks with different part sets), C (weight).
- **Smallest fix.** A stop that holds the lid at about 20°: a short chain or a folding stay from the lid's skirt
  to the tub's outside (both are outside the seal on the Wiegmann, so no sealed hole), which also carries the
  lid while it is open. Fit it before the box first goes under the head.
- **Who, by when.** Whoever fits the box (S2: Jan 22 on the Jan 4 list). Also passed to the safety audit.

### M-14 The frame stiffness the documents call "as drawn" is for a frame that is neither drawn nor ordered (should-fix: decide before the 80/20 order)

- **Place.** `cad/ft_model.py` (499a3a4) line 162: the default gantry is `four_post_braced_front_g3`.
  `analysis/out/fea/struct-fixture.json`: all 25 stored runs are variant `front_lower_back_g4b` (g3 plus two
  portal diagonals). `analysis/out/fea/fixturing.md` line 252 calls its 33.7 Hz row "the design as drawn", and
  line 311 says the pivoted braces "are still not modeled". The built model and the Jan 4 list have no portal
  diagonal.
- **What goes wrong.** The helper's own beam model (`frame/`, checked against Euler and against the repo's
  numbers under the repo's assumptions: 59.4 against 62 Hz, 33.7 against 33.7 Hz) gives the frame that is
  actually drawn 28 and 30 Hz on a rigid top and about 21 and 26 Hz on the bench, with 24 to 31 Hz across the
  joint-stiffness range. That is workable for an 80 to 100 µm spot: every source estimated moves the spot a few
  µm or less, except a bump on the head (about 110 µm, elastic) and a shove on the bench (about 20 µm, ringing
  for a second). The cost is in the test: the documents expect 35 to 55 Hz from the tap test, hold a 60 Hz pass
  line, and name a welded steel frame as the remedy.
- **How known.** M (variant names and the default read by the lead run), simulated (helper's model, joint and
  mass sweeps in `frame/results_cases.txt`).
- **Smallest fix.** Either add the two diagonals to the Jan 4 cart (about 1.2 m of 30-3030 and four 30-4302; in
  the helper's model they lift the side-to-side mode from 28 to 40 Hz), or leave them out and write 20 to 30 Hz
  as the tap test's expectation, judged by spot motion and test tracks. Say which in `fixturing.md` and the
  README.
- **Who, by when.** Sterling, before the 80/20 cart is sent (Jan 4).

### M-15 The 80/20 order has no cut list, and two of its lengths follow the box (should-fix before Jan 4)

- **Place.** `shop/out/jan4.csv` (499a3a4) rows C6 (B0376) "12520 mm ... cut to length (stand uprights 2 x
  1039.5 mm, tie bars 2 x 427 mm)", C6 (B0377) 30 cut charges, E4 (B0023) 2629 mm of 45-4545, E4 (B0026) four cut
  charges. `cad/ft_model.py` lines 959 to 970.
- **What goes wrong.** Whoever fills the cart has totals and no piece lengths; the frame's 16 pieces of 30-3030
  and four posts are only in the model (`frame/order_compare.csv` lists them as measured: 4 x 580.0, 2 x 236.7,
  4 x 148.0, 2 x 475.0, 389.5, 439.8, 2 x 61.1; posts 2 x 753.2 and 2 x 561.0). The rows' own notes give this
  order one working day of slack, so a wrong cut costs more than a week. The four 148.0 mm support posts and the
  two back posts follow the box's underside, which the Wiegmann's feet raise by 3.18 mm (M-01).
- **How known.** M (rows read by the lead run; lengths measured on the built model by the helper and equal to
  the rows' totals: 5,286.9 + 2,933 + 1,855.0 + 2,444.5 = 12,519.4 mm).
- **Smallest fix.** Put the piece list on the order, and decide the box's height first. Two ways:
  - *Cut the four support posts at 144.8 mm and the two back posts at 564.2 mm.* The box's floor, the powder
    plane and everything in the model keep their heights: the head, the beam tube, PR 562's drive, and the S1
    target stand (the deck lies on the support rails in S1, and MK-18a's 51.43 mm height puts the target at the
    powder plane). Needs the feet's thickness measured on the box (due about Dec 30) before the cart is sent.
  - *Keep 148.0 mm and carry the 3.18 mm upward* (M-01). Nothing depends on the box arriving, but every
    frame-mounted height shifts: the cross-beams go up 3.2 of the 10.1 mm they can still rise, the S1 target
    stand has to be 3.2 mm taller (it is printed, so that is easy, but S1's focus is wrong without it), and the
    drive's hanger moves against the port plate.

  Either way, cut the four gantry posts about 25 mm long: it is free now and keeps room for focus and the head's
  tilt. Row B2 (B0024), the M12 end tap, has no part number (80/20's option is 45-7053), and there are no spare
  brackets, pivots or 45 degree supports on the list.
- **Who, by when.** Whoever sends the 80/20 cart, with Sterling's decision on the box height, by Jan 4.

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

`fasteners/findings.md` holds the helper's cold audit: 27 torques recomputed within about 3 %, no screw over 0.73 of
proof, 180 screws ray-cast for tool access. Ratings here are the lead run's.

| Id | Joint | What goes wrong | Rating | Second way |
|---|---|---|---|---|
| F-01 | deck on the studs | the same as M-03 | should-fix (M-03) | drawing and `pieces.json` read by the lead run |
| F-02 | scan-head plates | the same as M-05 | should-fix (M-05) | fab notes read by the lead run |
| F-03a | MK-09d's flange to the cross-beams, 4 x M6 x 20 into T-nuts (B0038) | 5.4 mm under the head leaves 14.6 mm for a slot 9.17 mm deep: the screw bottoms, the torque driver still clicks, and the plate that carries the scan head is not clamped | should-fix: buy M6 x 12 on Jan 4 | the lead run measured the slot on the model's profile (`box/slot30.py`, 9.17 mm) and did the sum from the drawing |
| F-03b | well blocks on their Macor standoffs, 8 x M3 x 35 (B0183, B0188) | 6.6 mm of deck and 12.7 mm of Macor leave 15.7 mm for holes tapped 6 deep, drilled 8: the block is not clamped | should-fix: buy M3 x 25 on Jan 4 | MK-03's hole C read by the lead run: "M3 x 6 deep thread, tap drill 2.50 x 8.0" |
| F-03c | X-VSR20A base, M6 x 30 | bottoms in the riser | drop with the stage (M-07) | |
| F-05 | beam-tube switch on the lens collar | MK-10c and MK-10d have M3 x 4 holes 12 mm apart; the D4NS takes M4 at 20 or 22 mm | should-fix before MK-10c is cut (from Jan 6): it is the tube's interlock | not re-checked by the lead run |
| F-06, F-07 | thread condition and heated joints | the schedule assumes clean, dry threads while the list buys anti-seize and Loctite 243 (rated 180 °C, under the 200 °C bed); the Macor standoff joint loses preload hot | later; state the condition per joint | |
| F-08 to F-11 | other lengths, short threads in bought units, access, missing part numbers | in `fasteners/findings.md` | later | |

## Needed but not drawn

"Drawn" means a made-piece entry in `fab/out/pieces.json` with a drawing in `fab/drawings/` (499a3a4, plus PR 517
and PR 562 where named). "Needed for" uses the Jan 4 list's need dates (`shop/out/jan4.csv`): S1 optics Jan 8 to 20,
S1 frame Jan 19, S2 box and interlocks Jan 22, S2 full power Jan 25, FT-0 in the box Jan 26, first tracks and
FT-1's parts Jan 28.

| Piece | Why it is needed | State | Needed for |
|---|---|---|---|
| Port plate S, with its boss and rod seal (PR 562, 85ab455) | closes the Ø57 port in the floor round the rod; replaces MK-07 | not drawn; "Owner and drawing needed by Dec 28" on the Jan 4 list; no order row | FT-0 in the box |
| Piston drive: base plate, nut-to-platen carrier, motor bracket, rail base (PR 294's budget); tower, hanger and carriage-arm plates (PR 562's layout) | moves the bed | not drawn; PR 562 says "Not done yet"; its stock row (A15) "doesn't make the CAD's 31 mm rail bases" | FT-1 |
| Rod clamp for the new drive, and the rod "potted at its top" (PR 562) | MK-15c is for the Zaber stage's platform | not drawn | FT-1 |
| The opening in the bench top, 141 x 117 mm (PR 562) | the drive's motor hangs 157 mm under the bench top | in no drawing or procedure; cut before the frame is anchored | S1 frame |
| Seat for the acoustic-emission sensor (MON5) | it sat on the old rod-end block | not drawn (PR 562) | FT-1 |
| MK-40's overflow slot, cup and heater holes; the MK-41 hopper; the Ø25 liner (PR 562's tall module) | the tall module | not drawn (PR 562) | after FT-1 |
| Kentek dump's stand and the holder for its diverging lens | MK-31 (PR 517, 4395741) is drawn for the EKSMA dump, which was not bought | not drawn | S2 full power |
| Head-tilt shim, and the head moved 6 mm | keeps the window's reflection out of the head (README lines 234 and 790: 1°; 1.5° on Dec 19) | not drawn; MK-09a/d/f, MK-02d and MK-02e follow from it | S1 |
| MK-09a's window for the head's two sockets and its holes for the input stack; MK-09d's notch and slot | the fab notes say "not here yet" | drawn without them (M-05) | S1 |
| Lid interlock key bracket for the Wiegmann's lid, and the switch's new place | S5 | drawn for the Saginaw (`ef_safety.key_bracket`), on the Jan 4 list (B0428) | S2 |
| Beam-tube interlock switch's mount on the lens collar | the holes on MK-10c and MK-10d don't match the D4NS (F-05) | drawn wrong | S2 |
| Deck clamp cups, 2, about 18.4 mm tall | hold MK-01 on the front studs | in the model only, 5.7 mm tall (M-03) | S2 |
| Box hold-down: four holes through pad and floor, M6 x 14, the back feet's tabs sawn off | M-01 | not drawn | S2 |
| Lid stop and prop | M-13 | not drawn | S2 |
| Vent valve's port in the lid, purge diffuser's port in a wall, the relief's port | on the Jan 4 list with no hole anywhere (M-12) | not drawn | FT-0 |
| M16 gland and two-hole insert at the recoater cable's hole | the model draws the gland elsewhere (M-12) | not drawn there | FT-1 |
| Fan bracket's feet | the fan stands on a bent bracket behind the box; PR 504's README says its feet aren't drawn | not drawn | FT-0 |
| Plate leveling shims, or jack screws for the T3 bed | M-10 | not drawn | FT-1 |
| S1 target stand MK-18a (printed) and FT-0's lead bracket MK-17b, moved to new holes | MK-18a screws into the deck's four M5 gland taps at (±12.5, ±12.5); PR 562's Ø57 port removes them. MK-17b screws into MK-07, which is no longer made | drawn for holes that will not exist; redraw on the port's four M5 and two dowels, and on port plate S | S1 checks (Jan 21); FT-0 |
| Holding fixtures FX-2 and FX-3's details (clamping the tube halves at the second seam) | programs P-03 | drawn, incomplete | shop |
| A mechanical assembly procedure | no file gives the order or the alignment steps (below) | not written | S1 |

The optics helper's list (still running) may add to this.

## What the box change does to the cuts planned from Jan 6

The eight pieces `shop/out/cnc-compare.md` (499a3a4) gives to 117 EB from Jan 6, and the box itself:

| Piece | Depends on the box? | With the Wiegmann |
|---|---|---|
| The box's six faces (O51001 to O51006) | yes | **don't run them** (M-02): re-post from the Wiegmann, with M-12's holes, the hold-down holes and no latch cutouts. Wall and floor positions measured from wall faces still land right; the lid's don't (about 15 mm off) |
| MK-10a beam tube, center section | yes, by its length | the lid's top is 0.85 mm lower against the powder plane, so the gap from the window flange to the lens collar grows by 0.85 mm if the head keeps its working distance. The feet's 3.18 mm doesn't change it (box, bed and head rise together). Cut it after the optics helper's length check; program P-02 must be fixed first in any case |
| MK-10c lens collar | no | unchanged; but its switch holes are wrong (F-05) |
| MK-22b collimator adapter | no | unchanged (program P-04) |
| MK-03s Macor standoffs | no | unchanged |
| MK-19b camera port block (on the lid) | by its place, not its shape | unchanged shape. Its place on the smaller lid: the screws are 3.8 mm from the gasket's edge, and the camera on it is the first thing to meet the head when the lid opens (M-13). Program P-01 must be fixed first |
| MK-21a light port blocks (front and left walls) | no | unchanged: their centers are 126 mm above the floor's outside, and the blocks end 53 mm under the clamps |
| MK-06a piston rod | no | not the box: the drive decides its length (M-07) and M-10 its end's squareness |
| MK-15c rod-end block | no | for the Zaber stage: take it off the queue (M-07) |

Pieces bought outside on Jan 4 that the box does change: MK-01 (M-03), the key bracket (M-04), and, by their
places on the lid only, the window rings MK-02a to MK-02e (they fit: the Ø120 inner ring clears the gasket by
2.8 to 4 mm).

## Sealing: every opening in the box and what closes it

From the built model, the fab pack's seal notes and the order list (499a3a4), with the Wiegmann. At +5 to 10 mbar
with argon flowing, small leaks cost gas, not oxygen; the items marked for the gas audit are about how much.

| Opening | Closed by | Verdict |
|---|---|---|
| Lid on the tub | the maker's foam-in-place gasket, four screw clamps | fine: 2.3 mm of squeeze, 0.02 mm of sag between clamps at +50 mbar |
| Window Ø94 in the lid | MK-02a ring with FKM gaskets, 8 x M3 through flange, ring and lid into MK-02c | fine if the lid is flat under the Ø120 rings: check the delivered lid with a straightedge before boring (a pan lid has a crown) |
| Camera port Ø28 in the lid, light ports Ø28 in two walls | MK-19b and MK-21a blocks, sealed faces, 4 x M3 each | fine; the blocks have no hole table in the fab pack (F-11) |
| Rod through the floor | port plate S (not drawn); as MK-07 it was two AS568-112 rod seals, an AS568-031 face seal and bonded seals under 4 x M5 | open until port plate S is drawn. MK-07's counterbore (9.5 mm) is smaller than an M5 bonded seal (9.8 mm; fasteners F-08, not re-checked): carry that into the new plate |
| Hold-down, 4 x M6 through the floor (new) | bonded sealing washers under the heads, inside (E4, B0042) | fine; the pad under the floor must be flat to the floor (deburr after drilling) |
| Feed and exhaust bulkhead unions, three (Brennan N2700) | a shoulder and a locknut on bare sheet | no sealing washer or O-ring on the list: for the gas audit |
| Box-air thermocouple's union (Swagelok SS-100-61BT), Ø5.16 | the same | the same |
| Back-wall glands: M20 (well-block leads), M16 (recoater and motor cables) | IP68 glands; the M16 with a two-hole insert | M-12 for the holes. What the M20 closes on decides its leak: a round jacket seals; ten loose PTFE wires leave gaps (an estimated 2 to 10 L/min at +10 mbar). For the gas and wiring audits |
| Dump water lines, 2 x M25 glands in the right wall | glands on the hoses at S2, blanking plugs from FT-0 | fine |
| Lid switch's two M4 screws through the front wall | nothing drawn | add bonded washers or put the switch on a bracket outside the seal (M-04) |
| Vent, purge diffuser and relief ports | not drawn (M-12) | open |
| Lid ground stud, panel studs, feet | welded by the maker | fine; the feet's second holes are in the feet only, not through the tub (maker's STEP) |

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
| Plate level against the well top | the rod's end at its drawn limit tilts the plate 3.9 mrad; the level check allows 1.3 mrad (Ø40) and 0.36 mrad (T3) | M-10: tighten the rod-end callout and add a shim step |
| Heated block on its Macor standoffs (`stacks/thermal.py`) | at 200 °C the block's feet move 0.11 to 0.22 mm outward against the deck; an M3 held square at both ends yields at 0.12 mm, and friction at the standoffs (80 to 330 N) is more than the 77 N it takes to bend one | later: the screws bend near yield every heat-up and the preload relaxes. Let the feet slide (disc springs under the heads, Ø4 holes in the deck) and re-check the bore's centering on the plate hot |
| Plate zero, cold against hot (`stacks/thermal.py`) | the well top rises 0.18 mm on its block; the plate rises 0.16 to 0.36 mm on its rod and stack, so a zero set cold is off by -0.02 to +0.18 mm hot (one to six layers), more with PR 562's longer rod | later: P-07d sets the zero cold; set or correct it at temperature at commissioning. For the process audit too |
| Piston thrust against the rod-to-plate joint | the bought motor and screw (0.52 N·m, 4 mm lead) push about 0.7 kN; the plate hangs on one M3 dog point through a 0.89 mm wall, 1.75 mm from the tube's end (about 0.7 to 1 kN to tear out) | later, with M-07: set the driver's current so a jammed plate stalls the motor under about 300 N, and guard the gap between the rod clamp and the port plate |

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

The optics hardware's fits, the height stack and beam tube length, the head tilt and the dump (helper running),
and the comparison with the earlier reviews.
