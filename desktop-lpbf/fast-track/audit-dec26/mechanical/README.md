# FT-1 audit, Dec 26 round, 2 of 8: mechanical (does it go together?)

Issue 661. Report only: nothing in the design, the orders or another PR was edited.

**Status of this file: complete (2026-12-29, about 03:00 UTC).** The cold findings (M-01 to M-21 and the program,
fastener and optics tables) were written and pushed before the earlier reviews were opened (00:36 UTC). The
comparison with those reviews, and what it added (M-22, and notes marked "added after the comparison"), came
after. Then a helper swept PRs 517, 562, 506, 500, 511, 505, 508 and 649 again for mechanical geometry the cold
pass had missed; what held up when the lead run checked it is M-23 and the notes marked "added after the sweep".
The first run of this audit ran out of allowance at 01:43 UTC; a retry on another model finished it from the same
branch.

## Summary

**Ready after named changes; not ready as it stands.** Before the Jan 4 orders: hold the scan head's six support
plates and MK-02e until they are redrawn from the measured head with the tilt decided, redraw the deck plate (or
settle PR 562's route: order it as drawn and rework it at BYU), drop the Saginaw, Zaber-stage and MK-15d rows,
change four screw rows, buy classed piston rails, and put the 80/20 cut list on the cart. Before machining: fix the
two lathe programs, and re-post the six box programs from the measured Wiegmann before the box goes on the mill. Of
the cuts planned from Jan 6, only MK-22b (once its collimator is measured) and the Macor standoffs can go ahead now.

**The five findings that matter most**

1. **The scan head can't be hung as drawn** (M-05, M-18, M-17; must-fix for one note). Its plate's four screw
   holes miss all three of SCANLAB's threaded holes by 16 to 76 mm, and the plate covers the head's power socket.
   The brackets miss their tapped holes by 4.8 mm. Four of the six pieces would be laser-cut on Jan 4 from files of
   Dec 11, and three of those files no longer match the drawings: in one, the beam's opening is 13.5 mm too high.
   And one drawing tells the shop to "tap the housing" of the used head. Strike that note today. When the head is
   in hand (due Dec 28), measure its face, decide the 0°, 1° or 1.5° tilt (it moves the hole pattern, not a shim),
   and redraw the six as one set before ordering any.
2. **The box programs, the deck and the hold-down are for the old box** (M-01, M-02, M-03, M-20, M-22). Run as
   posted, the lid program bores the window 15 to 23 mm off the beam and cuts latch holes the new lid doesn't need.
   The deck's 5.5 mm stud holes can't pass the box's 3/8 in. studs. The Wiegmann has no holes in its back, and
   its back feet run into the frame's corner brackets. The pressure relief, which is now the box's only vent (the
   old box's door lifted at +22 mbar; this lid doesn't), doesn't fit the new lid where PR 506 draws it. With the
   exhaust blocked and no relief, the floor would start to yield in 2 to 3 seconds. Redraw the deck before Jan 4,
   with the T3 overflow cup's way out (or order it as drawn, as PR 562 plans, and have BYU's January port job cut
   the stud slots and the cup's way out as well). Re-post the box programs from the delivered box, with the hold-down holes
   and the relief and vent holes, before the box goes on the mill.
3. **The f-theta lens may hit the used head's second mirror** (M-16, must-fix, ten minutes). The lens is designed
   for a 20 mm-beam head and asks for 18.5 mm from the mirror's axis to its rim. This 25 mm head, as modeled, gives
   14.1 mm, and a mirror big enough for a 25 mm beam reaches 2 to 5 mm below the rim's plane. Measure from the
   lens seat to the mirror's lowest edge before the lens is first screwed in. If it is under about 22 mm, make a
   threaded spacer ring.
4. **Three Ø28 holes in the box with nothing to close them** (M-21, must-fix before the laser fires into the box).
   The box programs bore the camera port in the lid and two light ports in the walls, while their windows and
   seals are deferred and on no list. One looks down at the bed. Make three metal blanks with gaskets (an hour)
   and leave the two port-block jobs off the Jan 6 queue.
5. **The piston drive has no mechanical design, and the order still buys pieces for the stage it replaced** (M-07,
   should-fix). FT-1 can't move its bed without the BYU-built drive, which has parts on the Jan 4 list but no
   drawing or program and no place in FT-1's model (PR 562 has it only in a fit study). Meanwhile MK-15a, MK-15b and two screw rows for the dropped Zaber stage would be
   bought on Jan 4, and MK-15c and the 84.6 mm rod cut from Jan 6, where PR 562's layout needs a rod about 160 mm
   long. Drop those rows, decide the drive's layout before the rod is cut, and buy a classed pair of rails: the
   unclassed pair on the list can tilt the T3 plate by several layers over a build.

Next after these: two lathe programs that must not run as posted (P-01, P-02); the 80/20 order's missing cut
list and the frame-stiffness decision (M-14, M-15); screws that bottom before they clamp (F-03a, F-03b), one of
them on the plate that carries the scan head; nothing to stop the lid against the head (M-13), and PR 506's
beam-tube switch bracket, which can't be hung where it is drawn and would stop the lid at 8 to 16° (M-23); and the
plate level (M-10).

**Ratings after the comparison.** Must-fix (could hurt someone, damage the laser or head, or stop the machine):
the "tap the housing" note (M-05, O-1), the lens and mirror measurement (M-16), the open ports (M-21), and lathe
programs P-01 and P-02. Should-fix (a week or about $500): M-01 to M-05, M-07, M-08, M-10, M-11, M-13 to M-15,
M-17, M-18, M-20, M-22, M-23, P-03, P-04, P-06, P-09 and P-10, F-01 to F-03b, F-05, O-3 to O-8. Later: everything else.
Each must-fix and should-fix item names two ways it is known in its "How known" line. The comparison moved P-08
from should-fix to later, and added M-22 and the classed rails (in M-07). The sweep of the other PRs added M-23
(should-fix).

**What has to happen, by when**

| By | What | Findings |
|---|---|---|
| Today | strike "tap the housing or use its cover screws" and holes A from MK-09f | M-05, O-1 |
| Dec 30, when the box and head are in hand | measure the box (wall gauge, the feet, whether the hinge pin pulls, lid flatness and offsets) and the head's entrance face, sockets and objective seat; measure the collimator | M-01, M-02, M-05, M-16, O-8 |
| Before the Jan 4 orders | hold MK-09a, c, d, e, f, g and MK-02e until redrawn as one set with the tilt decided; redraw MK-01 (stud slots, the T3 cup's cut-out, PR 562's port), flat or machined, or, as PR 562 plans, order it as drawn and put the stud slots and the cup's cut-out in BYU's January port job; drop rows E1 (B0093), E1 alt, E1 (B0088), E6 (B0087), B0151, B0152, B0154, B0186, B0187; four screw rows: B0037 to M6 x 12 for a machined flange (M6 x 20 flat heads for a laser-cut one), B0183 to M3 x 25, the box's hold-down to M6 x 14, the stage's base screws to low-head M3 x 8; a classed rail pair for A08; the 80/20 cut list and the diagonals decision; the chiller planned on the floor. When the port blocks are made, they need 2-1/4 and 2-3/4 in. bar, not rows B0555 and B0556's 2 and 2-1/2 in. | M-01, M-03, M-05, M-07, M-08, M-14, M-15, M-17, M-18, M-20, F-03, F-13, P-06 |
| Before the Jan 6 cuts | fix P-01 and P-02; put the collimator's measured diameter in MK-22b's program; hold MK-10a and MK-10c for the tilt, MK-06a for the drive's layout and its end callout; leave the beam-tube switch taps out of MK-10c; take MK-15c and PR 517's MK-31 (the EKSMA's stand) off the queue; leave MK-19b and MK-21a for later | P-01, P-02, O-7, O-8, M-07, M-10, M-17, M-21, M-23 |
| Before the lens is first fitted (S1 optics, from Jan 8) | the mirror-to-seat measurement | M-16 |
| Before the box is cut (S2, Jan 22) | re-post the six box programs from the measured box: hold-down holes, relief and vent holes (the relief moved 14 mm), PR 506's Ø6 rivet-nut holes for the lid switch at its new place, PR 506's pressure tap and the diffuser's union, no latch cutouts, the glands' holes; a redrawn key bracket; a lid stop; the beam-tube switches' mount redrawn outside the lid's sweep; three port blanks | M-01, M-02, M-04, M-12, M-13, M-21, M-22, M-23 |
| Before the first purge (FT-0, Jan 26) | the relief fitted and proven with PR 506's own test | M-22 |
| Before the laser fires into the box | the three port blanks in place | M-21 |

## What was audited, and at which commits

Every branch head matched the commit named in the task, when the audit started (Dec 28, 22:20 UTC) and again at
01:50 and 02:09 UTC on Dec 29.

| Topic | PR | Commit |
|---|---|---|
| Design, CAD, drawings, order list | 294 | 499a3a4 |
| Shop programs | 504 | cf54bf0 |
| Fasteners | 498 | fe653cc |
| Build modules (port plates, tall module) | 562 | 85ab455 |
| Hopper | 511 | cc3a034 |
| Gas monitoring and powder | 517 | 4395741 |
| Wiring and gas (its `wiring/drawings/` read after the cold pass: M-04, M-12, M-22) | 506 | 2837a3a |
| Power and safety | 500 | 7fdcf98 |
| Procedures (read for P-07c, P-07d and the open items) | 505 | 59cf1d8 |
| Commissioning marks (read for check 1) | 508 | c7437d4 |
| Compared after the cold pass: the assumptions audit, the ablation study, the scan controller's system review | 561, 564, 653 | 7df1093, 1edb650, 43c39a4 |
| Swept after the comparison for mechanical geometry the cold pass missed (M-23 and the notes "added after the sweep"); PR 649, the scan controller's bring-up, has none | 517, 562, 506, 500, 511, 505, 508, 649 | as above; 649 at 24ce205 |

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
| Depth, floor to lid's inner skin | 226.5 mm | 225.7 mm (**0.8 mm lower**). Outside, floor to lid: 229.5 mm, which is the 9.03 in. the distributor's catalog table gives this part number | STEP, catalog |
| Lid | 295 x 394 mm pan, concealed hinges, one quarter-turn latch through the door | 263.7 x 360.4 mm pan (10.38 x 14.19 in.) with a 22 mm skirt, whose bottom edge flares 5 mm further out at the front and both ends (STEP sectioned, `box/lid_section.py`), continuous 13 in. hinge on one long side, **four screw-down clamps** (one per short end, two on the other long side) and a hasp, all outside the seal | drawing, STEP |
| Gasket | strip on the door | foam-in-place bead, modeled 12.7 wide x 6.4 tall, on the lip's 6 mm land; the catalog says "poured-in-place polyurethane gasket" | drawing, STEP, catalog |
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
| Floor and lid stiffness under the purge pressure (plate stiffness goes with thickness cubed) | lid center 0.08 to 0.27 mm at +10 mbar, 0.4 to 1.3 mm at +50 mbar; floor 0.14 to 0.47 and 0.7 to 2.3 mm | about twice that (1.9³/1.5³ = 2.0): lid 0.75 to 2.5 mm at +50 mbar | none at the working +10 mbar. Give the beam tube 1 to 1.5 mm of end gap either way (O-9), and 2 mm if the box is 16 ga (`stacks/stacks.py`) |
| Overpressure with the exhaust blocked (M-22, added after the comparison) | the floor starts to yield at about +190 mbar, the lid at +250, 2 to 3 s after +10 mbar at the capped flow | about +125 and +160 mbar; the floor about 1.5 s after +10 mbar | none beyond M-22: the relief protects either gauge, if it is fitted and proven before the first purge |
| Window stack on the lid: the lid skin carries the Ø120 rings and the beam tube's lower half | reference | half the stiffness; a tilted window moves the beam little | none: the rings stiffen the skin where they sit |
| Stalled-beam burn-through margin of the walls and lid | reference | thinner wall, shorter time | **for the safety audit** (not rated here) |
| Tapping into the wall (if any thread is cut straight into sheet) | 1.9 mm gives under two M4 threads | less | none found drawn; use nuts or rivet nuts |
| Hole-saw and mill feeds in the box programs | as posted | lighter | set at the machine |
| Weight on the support rails | 10.7 kg | 8.9 kg | none |

Nothing on the Jan 4 order list depends on 1.9 against 1.5 mm. The lid's and floor's flatness as received matter more
than the gauge.

## Findings

Rating: must-fix = could hurt someone, damage the laser or head, or the machine can't work; should-fix = would cost a
week or about $500; later = everything else. "How known": M = measured on the files, C = calculated, D = maker's data
sheet or drawing, S = suspected. M-01 to M-21 were written cold. Their ratings stood after the comparison with the
earlier reviews, except P-08 (now later). M-22 and the notes marked "added after the comparison" came from the
comparison.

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
- **How known.** M (`box/wieg_swap2_out.txt`, section A; `box/foot_holes.py`), D (maker's drawing: no back holes, feet
  on 9.50 x 17.25 in.).
- **Smallest fix.** Keep the frame as drawn. Saw the two back feet's tabs off flush with the end walls (or all
  four); drill four Ø6.6 holes through pad and floor at the designed positions (184.15 mm and 133.35 mm from the
  box's center, which is on the pads, 4.2 mm clear of each foot's second hole); use M6 x 14 instead of M6 x 12 on
  the same sealing washers and T-nuts, or M6 x 16 over one more flat washer. (Washer 1.5, floor 1.88 and pad
  3.18 mm make 6.56 mm under the head; the rail's slot is 9.17 mm deep as modeled, `box/slot30.py`, so a bare
  M6 x 16 reaches 9.44 mm and bottoms before it clamps.) Then carry +3.18 mm through everything that is fixed to the frame but meets
  the box: the head's height (the cross-beams slide on the posts, so it is set at assembly), the beam tube's length
  between the lens and the lid, and PR 562's drive hanger on the support rails against the port plate in the floor.
  If the feet turn out to be bolted rather than welded, take them off and nothing changes. No 80/20 cut length
  changes (M-15).
- **Who, by when.** Whoever owns the box programs and the frame (Sterling to decide), before the box is cut
  (S2: Jan 22 on the Jan 4 list).

### M-02 The six box programs are written for the Saginaw and must not be run on the Wiegmann (should-fix)

- **Place.** PR 504 (cf54bf0) `shop/programs/out/box.md` and `haas/O51001` to `O51006`.
- **What goes wrong.** Their G54 datums are the Saginaw door's return edges and wall outsides. The Wiegmann's lid is
  264 x 360 mm against 295 x 394 mm and sits offset on the tub, so run as posted O51001 would bore the Ø94 window
  15 to 23 mm off the beam axis: 11.6 and 10.1 mm in the two directions if the datums are picked up on the flare at
  the skirt's bottom edge, 16.7 and 15.2 mm if on its straight faces (`box/lid_section.py`, the maker's STEP
  sectioned; checked again after the comparison). It would cut the two 20.1 mm square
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
- **One redraw, four changes.** MK-01's order row already holds it for PR 562's Ø57 port (with four tapped and
  two dowel holes) and PR 484's ten M5 holes; at 499a3a4 neither is in the drawing or the order's file (M-18).
  The stud slots here and the T3 cup's cut-out (M-20) belong in the same redraw.
- **Added after the sweep of the other PRs.** PR 562 (85ab455) `build-modules/README.md` line 397 decides the other
  way: "MK-01 is ordered as drawn. BYU's shop cuts the port in January, in the deck and in the box floor." That route
  works too, if the same BYU job also opens the four stud holes into slots and moves the cut-out's edge for the T3 cup
  (M-20), before the deck first goes into the box; the cups still have to be made. What doesn't work is the deck going
  out as drawn and coming back to be fitted as drawn: it can't go onto the studs. Either way, Sterling picks one route
  before Jan 4 and the other document follows.

### M-04 The lid interlock switch lands on a lid clamp, and its key bracket has to change (should-fix)

- **Place.** `cad/ft_model.py` (499a3a4) parts "S5 Lid interlock: Omron D4NS-2CF" and "Lid interlock key ... on its
  L-bracket on the door"; PR 504 (cf54bf0) O51003's two switch holes.
- **What goes wrong.** With the Wiegmann, the switch body on the front wall overlaps one of the two front clamp
  brackets (1.3 mm³, touching), the key's L-bracket passes 3.1 mm from that bracket and 2.7 mm from the gasket, and
  the lid's edge is 10 to 16 mm further in than the Saginaw door's (a flare at the bottom of the lid's skirt is
  17.2 mm inside the wall plane, the skirt's straight face 22.3 mm and the top's edge 22.9 mm; the door's edge was
  7.1 mm; `box/lid_section.py`, re-measured after the comparison).
  The key bracket is not drawn as a made piece. A key that doesn't meet its switch means the lid interlock can't be
  commissioned.
- **How known.** M (`box/wieg_swap2_out.txt`, section B), D. Second way: the maker's drawing puts the two
  front clamps 3.38 in. from each end of the 16 in. wall, which is x 89.5 mm in the model's frame; the STEP's
  bracket there is 57 mm wide (x 60.9 to 118.1) and the switch body starts at x 116.5.
- **Smallest fix.** Move the switch about 10 mm along the wall, clear of the clamp bracket, and draw the key
  bracket for the Wiegmann's lid (its skirt is outside the seal, so the bracket can screw to the skirt without a
  sealed hole). Give the bracket slots: Omron's sheet for the D4NS wants the key within ±1 mm of the key hole
  and a stop other than the switch, and this lid's closed height depends on how far its clamps squeeze the foam
  gasket. The key swings on about 285 mm about the hinge pin, more than the straight key's 200 mm minimum.
- **Who, by when.** The interlock's owner (PR 500 and the model), before the box is cut. Also passed to the safety
  audit.
- **Added after the cold pass (PR 506's drawings).** PR 506 (2837a3a) does draw both ends for the Saginaw:
  `wiring/drawings/lid-switch-key-bracket.dxf` (cut 30 wide from 1-1/2 in. angle, feet slotted 10 mm into
  closed-end rivet nuts in the door's top, "drop 23.3, reach 40.1") and `lid-switch-wall-holes.dxf` (Ø6 for M4
  closed-end rivet nuts, 20 apart). So the slots this finding asks for exist. On the Wiegmann the reach grows by
  about 16 mm (the lid's top edge is 22.9 mm inside the wall plane, the Saginaw door's edge 7.1 mm; the first push
  said 10 mm, measured to the flare at the skirt's bottom), more than the feet's 10 mm slots, and the bracket's leg
  has to clear that flare. The drop shrinks by 0.8 mm, and the switch and its rivet nuts move about 10 mm along the wall. The Jan 4 row S5 (B0428)
  buys another bracket, 3 mm sheet from SendCutSend with no slots (`ef_safety.key_bracket`): buy or make PR 506's,
  redrawn for the lid. PR 504's O51003 drills Ø4.5 where the rivet nuts need Ø6.

### M-05 The scan head's plates: a pattern that matches none of the maker's holes, and a callout to tap the head (must-fix for the callout, should-fix for the rest)

- **Place.** `fab/out/pieces.json` and `fab/drawings/` (499a3a4): MK-09a holes A, "M6 into the hurrySCAN's entrance
  face: PATTERN EST. (SCANLAB's drawing gives M6 screws and 6 h6 pins, no positions ...)"; MK-09f holes A, "into
  the head's far face: PATTERN EST. (no holes known there: tap the housing or use its cover screws; check with
  SCANLAB)"; MK-09a's own note "not here yet: the window for the head's DIGITAL_IN and POWER IN plugs ... and holes
  for the input stack's rail and base plate"; MK-09d's note that it "needs the model's notch ... and the slot
  before it is made". PR 504 (cf54bf0) O10911 to O10913 and O10961/O10962 cut them as drawn. All three plates are
  on the Jan 4 OSH Cut list.
- **What goes wrong.**
  - *Must-fix: the words on MK-09f.* A drawing that says "tap the housing" of a used galvo head invites chips on
    the mirrors. SCANLAB's sheet shows no holes in the far face; the head is meant to hang from its entrance
    face.
  - *The pattern.* SCANLAB's 06/2002 sheet does give positions: three M6 and two Ø6 pins on the entrance face, at
    34.93 mm and 119.93 mm above the beam axis and 57.15 mm and 38.1 mm to either side of it. The repo's own CAD
    table has them (`cad/vendor/laser-optics/lo_parts.py`, `HS25_ENTRANCE`); the fab plate does not. MK-09a's
    four M6 miss the maker's three by 15.8, 34.6 and 75.9 mm, and the maker's third M6 is 44.9 mm above the
    plate's top edge (`optics-fit/lead_recheck.json`). Made as drawn, no screw meets a thread.
  - *The sockets.* The fab plate covers the head's POWER IN socket (the helper measured a 977 mm³ overlap with
    the model's sockets, and 19.5 mm of the plate's top over the socket's shell), and MK-09d has no slot for the
    plug or notch for the collimator adapter.
  - On this unit the maker's M6 holes "sit under the input stack's base plate" (the fab pack's words), so the
    plate, the base plate and the screws' length have to be settled together, on the head.
  - *The set doesn't bolt together.* The angle brackets MK-09c have their two M5 holes 14.76 and 29.76 mm from
    the face that lies on the cross-beam; the taps they screw into on MK-09a and MK-09f are 10 and 25 mm from
    the plate's end, which is that same face: 4.76 mm apart, the angle's own thickness, against 0.25 mm of
    play in a Ø5.5 hole. The bracket's 38.1 mm leg also overlaps the gusset at y -100.6 by 6.8 mm. The flat
    route wrote both down on Dec 11 (`flat/out/flat_a.json`, MK-09a and MK-09c: its "holes at 14.8 / 29.8 from
    its corner never met the plate's 10 / 25") and solved them in its own version of the set; the fab pack
    was not changed. The Jan 4 list then buys a mix: MK-09a, MK-09d, MK-09e and MK-09f in the laser-cut
    version, MK-09c and MK-09g in the machined one. The laser-cut plates' bracket taps are 16 mm from the end
    and 7 mm above and below the beam's center line, for a different bracket; the laser-cut MK-09d's gusset
    holes are 25 and 40 mm out where the machined MK-09g's taps are 15 and 40 mm out (M-18).
- **How known.** D (SCANLAB's sheet, read by the lead run and by the helper independently), M (`pieces.json`), C.
  The brackets: M (hole tables of MK-09c, MK-09a and MK-09f in `pieces.json`), and the flat route's own note.
- **Smallest fix.** Strike "tap the housing or use its cover screws" and holes A from MK-09f today: make it a
  plain steady, or pick up the two M6 the maker provides in the bottom face 18 mm from the far side. When the head
  is in hand (due Dec 28), measure the entrance face (the three M6, their depth, the two pin holes, the sockets, what the
  input stack's base plate covers) and redraw MK-09a, MK-09c, MK-09d, MK-09e, MK-09f and MK-09g as one set, in
  one version, before any of them is ordered.
- **Who, by when.** Whoever unpacks the head (measure, Dec 28 to 30); the fab pack's author (redraw) before Jan 4.
  The Dec 18 review gives the head's return window as closing Jan 21 to 25, so a head that can't be mounted and
  driven by then is kept untested.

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
- **One more consequence, for whoever draws the drive.** After every T3 build the plate comes out with its
  bars and its rod (README section 3.3). As drawn (84.6 mm rod) that is a straight lift of 109 mm with 68 mm to
  spare under the cover-slide holder at the lid's 23.5° limit, then out through the front slot tilted 27°
  (`stacks/plate_liftout.py`). A 160 mm rod needs a 184 mm straight lift, which meets the cover-slide holder;
  it still comes out if it is tilted as it rises (laid almost flat, `stacks/plate_liftout_long.py`) or if the
  holder is taken off first. Keep the rod short, or put a joint in it under the floor, and say which in P-07e.
- **Smallest fix.** Take MK-15a, MK-15b, B0186 and B0187 off the Jan 4 order and MK-15c off the shop queue.
  Decide the drive's layout (issue 435's stage or PR 562's interface) before MK-06a is cut, and cut the rod to
  that length: FT-0's bought collar works on a longer rod, with 90 mm to the bench top. Then draw the plates and
  the bench opening.
- **Who, by when.** Sterling decides; the rows before Jan 4; the rod's length before MK-06a is cut (the shop queue starts Jan 6).
- **Added after the comparison (A, PR 561).** Two drive items this audit lacked, both A's, both open.
  - *The rails (should-fix, at the Jan 4 order).* Row A08 buys an unclassed pair, "2 x MGN12 rail, 150 mm, with
    2 x MGN12H carriage blocks", from a marketplace. A gives the plate's tilt change across 112 mm over a 15 mm
    build as 20 to 25 µm for class C rails and 100 to 190 µm for unclassed ones (A `README.md` item 9, row STR-19):
    up to six 30 µm layers of wedge on the T3 plate. Buy a classed pair from a rail maker on Jan 4, or give the
    rail base a tilt adjustment, and run A's dial-indicator test before the first T3 build. How known: A's
    recompute (R15b), and the order row, which states no class or maker. Second way, from the rail maker's own
    table (HIWIN's MG series catalog, table 2-4-5: running parallelism over a 125 to 200 mm rail of 15 µm for
    class C, 9 µm for H, 4 µm for P): taken as a smooth bow or as two half-waves along the rail, that is a tilt
    change across the T3 plate over a 15 mm build of 9 to 22 µm for C, 5 to 13 µm for H and 2 to 6 µm for P
    (`stacks/rail_tilt.py`). That brackets A's class C figure. An unclassed rail has no bound. Class H keeps the
    T3 plate under half a 30 µm layer.
  - *Back-drive (later).* The bed's ~22 N against an unpowered threshold of 25, 45 or 85 N (row STR-18). Measure it
    on the built drive and fit a brake only if it is under twice the weight, as A says.
- **Added after the sweep of the other PRs.** PR 562 (85ab455) models the drive's tower and hanger plates and port plate T in its fit study (`build-modules/cad/tall_module.py`), with clearances measured against the Saginaw, but they have no drawing, hole table or program, and port plate S isn't drawn. The helper found nothing in it that the Wiegmann's 3.18 mm feet make hit (the screw support's lock nut gets 10.6 mm under the box instead of 7.4; the helper's figures, not re-checked). PR 562's `budget-35k/decisions.csv` defers rows B0151, B0152 and B0154 on its own branch, which does what this finding and M-08 ask for those three; B0186, B0187 and MK-15c are untouched there, and PR 517's shop queue (4395741) still makes MK-15c and the 84.6 mm MK-06a.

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
| outside pieces (B0154) MK-15d | the acoustic-emission sensor's hold-down | not the box: drop it. The sensor is deferred (`budget-35k/README.md`, row 6) and the block it screws to belongs to the stage that was dropped (M-07) |
| outside pieces and cnc-compare rows: MK-09a, MK-09c, MK-09d, MK-09e, MK-09f, MK-09g, and MK-02e | the scan head's six support pieces, and the cover-slide holder's cover | not the box: hold until redrawn as one set (M-05, M-18) |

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
  shim set; tolerance alone will not level a 112 mm plate from a 12.7 mm seat. MK-04 is already bought
  (`budget-35k/bought.csv`, on hold since Dec 20): add the socket-floor callout if the order is still open, and
  otherwise measure the floor on arrival and shim.
- **Who, by when.** The fab pack's author for the two callouts, before Jan 6; the procedures' author for the shim
  step, before first tracks (Jan 28 on the Jan 4 list).

### M-11 The T3 rod's lead window leaves one thin web (should-fix before MK-06c is cut; the fab pack already flags it)

- **Place.** `fab/out/pieces.json` (499a3a4), MK-06c's own note: "NOT RESOLVED (#363): 5 notches 7 wide on a Ø12.7
  tube overlap ... together they open a 258 deg window 6.5 tall at the socket mouth and leave one 102 deg web".
- **What this audit adds.** The web's section is 9.3 mm² with a second moment of 4.0 to 4.5 mm⁴ about its weak
  axis, under 0.8 % of the whole tube's 578 mm⁴ (thin-arc formulas in `stacks/plate_level.py`; numeric
  integration of the wall in `stacks/web_numeric.py`). The web is on the set screw's side, so the plate's long
  edges rock, and the rod is 8.5 mm off the plate's center, so the far long edge has a 34 mm arm: 2.3 N there
  moves that edge 0.02 mm, and 16 N there (32 N at the near edge, 55 N at an end of the plate) yields the web
  (annealed 304, 205 MPa). A hand pressing on the plate to unscrew a substrate, or a wiper that drags more on
  one side, is enough. The three-notch Ø40 rod (MK-06a) keeps 44 % of the tube's stiffness and is fine.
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
| Vent with a ball valve "through the top of the door" (G9, B0299) | on the Jan 4 list; PR 506 (2837a3a) draws its Ø14.6 hole in the door's top (`wiring/drawings/door-top.dxf`, hole V). The cold pass missed PR 506's drawing | none | it fits the Wiegmann's lid where PR 506 has it (M-22): add it to the re-post |
| Purge diffuser "low on one box wall" (G9, B0267) | on the Jan 4 list; PR 506 puts it on a 3/8 in. bulkhead union "low on the box's left wall", with no coordinates | none; not in the model | place it clear of the left wall's light port and of the deck, and add it |
| Passive relief, "opens below +20 mbar" (E6, B0101) | the list buys a valve or bubbler; PR 506 replaces it with a dead-weight pallet relief on a Ø36.5 hole in the door's top (hole R) | none; not in the model | **M-22**: it is now the box's only vent, and on the Wiegmann's lid it has to move about 14 mm toward the front |
| Lid interlock switch, two M4 | PR 506 draws Ø6 holes for M4 closed-end (sealed) rivet nuts (`lid-switch-wall-holes.dxf`) | O51003 drills Ø4.5 at the same places, for plain screws | use PR 506's sealed rivet nuts in the re-post, at the switch's new place (M-04) |
| Box pressure tap for the gauge, "high on the box's back wall" (PR 506 W14; added after the sweep) | PR 506 (2837a3a) `wiring/GAS.md` section 6: "a 1/8 NPT brass bulkhead with a 3/16 in. barb ... (position estimate)", feeding the Magnehelic and later PR 517's G6b transmitter; its own open item asks to place it against "the CAD's back-wall glands and the exhaust branch" | none; not in the model | place it high on the back wall, clear of the glands, the exhaust and the hinge leaves (which sit on the rim), and add it: the Wiegmann's back has no holes |
| Box hold-down, 4 x M6 through pad and floor (M-01) | new | none | add |
| Lid interlock key bracket, fan bracket's feet | S5 (B0428); E7 | none (PR 504's README says so) | add after the redraws |
| Rod hole Ø20 and 4 x M5 (MK-07) | replaced by PR 562's Ø57 port and port plate S | O51002 still cuts MK-07's | M-09 |

### M-13 Nothing stops the lid short of the scan head, and nothing holds it open (should-fix, an hour's work)

- **Place.** `cad/ft_model.py` (499a3a4), `P["door_open_deg"] = 21`; README line 385: "The door swings free to
  25° ... at 26° the door's camera port meets the beam tube's lens collar". No stay, stop or prop is in the model,
  the order list or the procedures (searched for stay, stop, prop, strut and lanyard).
- **What goes wrong.** On the Wiegmann's hinge the first contact comes at 23.5°: the layer camera on the lid
  meets the head's input mirror block; at 25.3° the window flange meets the lens collar
  (`optics-fit/lid_swing.json`; the lead run's own check without the camera gave 24.7° at the collar; the
  camera is deferred in the $35,000 plan, so 24.7 to 25.3° is the limit until it is fitted, M-21). The
  dressed lid weighs about 2.7 kg and takes 16 N at its front edge to hold (`box/` volumes, this run). It is
  opened for every plate change, by hand, toward the used scan head, with nothing to stop it and nothing to hold
  it while both hands work through a slot under 100 mm tall.
- **How known.** M (two swing checks with different part sets), C (weight).
- **Smallest fix.** A stop that holds the lid at about 20°: a short chain or a folding stay from the lid's skirt
  to the tub's outside (both are outside the seal on the Wiegmann, so no sealed hole), which also carries the
  lid while it is open. Fit it before the box first goes under the head.
- **Who, by when.** Whoever fits the box (S2: Jan 22 on the Jan 4 list). Also passed to the safety audit.
- **Added after the sweep of the other PRs.** PR 505 (59cf1d8) `procedures/07a-hopper-fill.md` step 3 (also 07e
  step 1 and 06a step 7) tells the operator to "undo the two quarter-turn latches, and raise the lid. It swings free
  to 25°, its front edge about 12 cm up": the Saginaw's door. On the Wiegmann there are four screw clamps, the first
  contact is at 23.5° with the front edge about 108 mm up, and with PR 506's tube-switch bracket fitted it is 8.4 to
  16.2° (M-23). Passed to the procedures audit.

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
  PR 562 (85ab455, `build-modules/README.md` lines 96 and 706) proposes a lower line in its place: a first
  head-to-bed mode of at least 25 Hz on a floor under 60 µm/s (33 Hz under 80 µm/s), and no such mode within 15 %
  of a fan or pump tone (the pump's 28.75 Hz, the fans' 33.3 Hz). It takes 33.7 Hz as the frame's value. The
  frame as drawn and ordered would sit at about 21 Hz, under that line (the helper puts ±4 Hz on it, since the
  bench top is modeled as a grillage), and 26 Hz, within 10 % of the pump's tone. With the two diagonals the
  helper's model lifts the 26 Hz mode to 31.6 Hz on the bench; the fore-aft mode stays at 21 Hz, because it is
  the bench top that bends, with less of it showing between head and bed (share 0.45 against 0.64). PR 562
  would also use the bench already in the lab, which nobody has modeled. So the diagonals and the bench top
  both bear on PR 562's own test, not only on the older 60 Hz one, and only a tap test on the real bench
  settles it.
- **How known.** M (variant names and the default read by the lead run), simulated (helper's model, joint and
  mass sweeps in `frame/results_cases.txt`).
- **Smallest fix.** Either add the two diagonals to the Jan 4 cart (about 1.2 m of 30-3030 and four 30-4302; in
  the helper's model they lift the side-to-side mode from 28 to 40 Hz), or leave them out and write 20 to 30 Hz
  as the tap test's expectation, judged by spot motion and test tracks. Say which in `fixturing.md` and the
  README.
- **Who, by when.** Sterling, before the 80/20 cart is sent (Jan 4).
- **Added after the comparison (A, PR 561, `recompute/R06-stiffness-requirement/`).** PR 562's rule keeps the mode
  15 % or more from the pump's 28.75 Hz and the fans' 33.3 Hz. Those two bands cover every frequency from 24.4 to
  38.3 Hz (28.75 x 0.85 to 33.3 x 1.15), so no frame this design can reach meets the rule: not the frame as drawn
  (about 21 and 26 Hz), and not the diagonals (31.6 Hz). A's own conclusion is the way out: "build the T-slot frame
  as drawn only if fans and pump stay off the frame and bench". The chiller isn't bought yet: plan it on the floor
  beside the bench, on hoses, and soft-mount the fans. That doesn't settle the diagonals; it changes what the tap
  test is judged against.

### M-15 The 80/20 order has no cut list (should-fix before Jan 4)

- **Place.** `shop/out/jan4.csv` (499a3a4) rows C6 (B0376) "12520 mm ... cut to length (stand uprights 2 x
  1039.5 mm, tie bars 2 x 427 mm)", C6 (B0377) 30 cut charges, E4 (B0023) 2629 mm of 45-4545, E4 (B0026) four cut
  charges. `cad/ft_model.py` lines 959 to 970.
- **What goes wrong.** Whoever fills the cart has totals and no piece lengths; the frame's 16 pieces of 30-3030
  and four posts are only in the model (`frame/order_compare.csv` lists them as measured: 4 x 580.0, 2 x 236.7,
  4 x 148.0, 2 x 475.0, 389.5, 439.8, 2 x 61.1; posts 2 x 753.2 and 2 x 561.0). The rows' own notes give this
  order one working day of slack, so a wrong cut costs more than a week.
- **How known.** M (rows read by the lead run; lengths measured on the built model by the helper and equal to
  the rows' totals: 5,286.9 + 2,933 + 1,855.0 + 2,444.5 = 12,519.4 mm).
- **Smallest fix.** Put the piece list on the order, at the modeled lengths. The Wiegmann's feet change no cut
  length: they lift the box's floor 3.18 mm off the rails (M-01), so every level that is measured from the box
  (powder plane, lid, window, lens, head) sits 3.2 mm higher on the frame than in the model, and three things
  that are measured from the rails come up 3.2 mm short:
  - the head: the cross-beams go up 3.2 of the 10.1 mm they can still rise on the posts;
  - the S1 target: in S1 the deck lies on the rails with no box under it, so MK-18a (printed) has to be 3.2 mm
    taller, or the deck shimmed 3.2 mm off the rails, or S1's focus is set 3.2 mm low;
  - PR 562's drive hanger on the support rails against the port plate in the floor.

  Cutting the four support posts 3.2 mm short instead would only put the head back at its modeled height, and it
  needs the feet measured before the cart is sent: not worth it (an earlier push of this file offered it as an
  option and wrongly said it kept the S1 target's height). Cut the four gantry posts about 25 mm long: it is
  free now and keeps room for focus, the head's tilt and a lens spacer (M-16). The two end-tap rows (B0024,
  B0025) are marked to drop on the list, as the Dec 18 review asked, so the 15 center bores (13 x M8, 2 x M12)
  are tapped in 117 EB: no shop plan has hours for that (about an hour, the review's estimate). There are no
  spare brackets, pivots or 45 degree supports on the list.
- **Who, by when.** Whoever sends the 80/20 cart, by Jan 4.

### M-16 The lens may sit too close to the head's second mirror: measure before the lens is first screwed in (must-fix, a ten-minute measurement)

- **Place.** `cad/vendor/laser-optics/lo_parts.py` (499a3a4) lines 381 to 396: the input axis is 30.0 mm above the
  housing's bottom face and the objective plate stands 4.6 mm proud of it, "the lens seats on that plate".
  `cad/ft_model.py` `P["head_in_z"] = 30.0`. No check of the mirror against the lens exists in the README, the
  procedures or `ft_checks`.
- **What goes wrong.** The lens (LINOS 4401-288-000-20) is the maker's design for a 20 mm beam: its sheet asks for
  18.5 mm from the second mirror's axis to the lens's mechanical edge, and its nose stands 20.5 mm above its
  mounting flange. The head is a 25 mm unit (beam displacement 29.88 mm, larger mirrors). As modeled, the
  mirror's axis is 34.6 mm above the flange, so only 14.1 mm above the nose's rim: 4.4 mm less than LINOS asks
  (and 9.5 mm if the lens turns out to seat on the bottom face itself). A mirror long enough for a 25 mm beam at
  this head's scan angle is at least 22.6 mm from its axis to its lower edge, which puts that edge 16 to 19 mm
  below the axis: 2 to 5 mm below the rim's plane, inside the nose's opening, where the first glass is 0 to
  4.5 mm under the rim (`optics-fit/lead_recheck.json`). An unpowered galvo mirror turns freely to its stops.
  Screwing the lens home could put its rim or glass against the mirror of a used head that can't be replaced
  quickly.
- **How known.** D (both makers' sheets, read by the lead run), C (the lead run's mirror estimate from the
  aperture and scan angle; the helper's separate estimate, `optics-fit/head_checks.py`, gives +3.5 to -4.6 mm of
  clearance over its range of mirror sizes and angles). Suspected, not measured: neither sheet gives the
  mirror's size or the plate's real height.
- **Smallest fix.** Before the lens goes near the head: with the head unpowered and the bore facing up, measure
  from the objective's seat down to the mirror's nearest edge with a depth gauge beside the mirror, not on it,
  read the mirror's length off a photo with a scale in it, and add its swing (don't turn the mirror by hand).
  Or print a dummy of the lens's nose (Ø70, 20.5 mm above an M85 flange) and offer that up first. More than
  about 22 mm from seat to mirror edge at the worst angle: fit the lens. Less: put a ring between the lens and the
  head, and raise the cross-beams by its thickness. The lens's M85 x 1 thread is only 6.7 mm long (the sheet's
  detail Y), so a plain 4.4 mm ring would leave about 2 turns: make it a threaded extension ring (M85 x 1 inside
  and outside), which the ST-25Y can cut.
- **Who, by when.** Whoever unpacks the head and the lens, before the lens is first fitted (S1 optics, from
  Jan 8). Also passed to the optics audit.

### M-17 The head's tilt is a decision that six pieces wait on, and a shim can't make it (should-fix: decide before MK-09a is redrawn and MK-10c is cut)

- **Place.** README (499a3a4) lines 234 and 783 to 791: tilting the head 1° about the bed "(a shim, and the head
  moved back 6 mm), a proposal" cuts the melt pool's return into the fiber's core from 4.65 W to 1.3 W.
  `shop/out/jan4.csv` rows B0056 and B0057 (MK-02d, MK-02e): "WATCH: Sterling decides by Tue Dec 22 whether a CAD
  run redraws the cover-slide holder's bore for the 1.5 degree head tilt ...; if not, buy as drawn (the
  default)". No piece in `fab/out/pieces.json` and nothing in `ft_model.py` has the tilt.
- **What goes wrong.** The head hangs from a vertical plate (MK-09a) whose face is the plane the tilt turns in,
  so a shim between head and plate can't produce it: the tilt has to be in MK-09a's hole pattern (the pattern
  turned about a point over the bed, or slots along that arc). Raising the back cross-beam instead (5.75 mm for
  1°) gives the angle without the shift, which the README says returns more light, and leaves the top flange
  seated on a line. With the tilt, the lens's exit moves 5.2 mm (1°) or 7.8 mm (1.5°) against the box: the
  collar's spigot ends up 5.0 or 7.5 mm off the beam tube's center against 0.95 mm of play, the tube's top meets
  the collar on a 1.7 or 2.5 mm wedge, and the beam moves 2.9 or 4.3 mm at the lid, where the window stack has
  about 2 mm of room inside the gasket. Pieces that change: MK-09a, MK-09d, MK-09f, MK-10c (a Jan 6 cut), MK-10a
  (a Jan 6 cut), MK-02d, MK-02e, and the lid's hole.
- **How known.** C (rotation about the bed point, `optics-fit/lead_recheck.json`, equal to the helper's
  `envelope.py` and to the README's own 5.2 mm), M (no tilt hardware in the pieces or the model).
- **Smallest fix.** Decide 0°, 1° or 1.5° before MK-09a is redrawn (M-05) and before MK-10c and MK-10a are cut.
  If the answer is "not yet", build level and say so, and give MK-09a slots that allow 0 to 1.5° later; the
  collar and tube would then be remade if the tilt is adopted.
- **Who, by when.** Sterling, before Jan 4 (MK-09a's order) and Jan 6 (MK-10c).
- **Added after the comparison.** The Dec 18 review (`shop/rubber-duck-dec18.md` lines 532 to 546 and 615 to 626)
  has the same shifts and the same conclusion that a shim alone can't do it, and asked for "a CAD run on the
  head's mount, by FT-0 in the box, about Jan 26". That date is after MK-09a's order and MK-10c's cut, which is
  why this audit moves the decision to Jan 4. Its ray trace (`shop/duck/out/window_cone.json`, read by the lead
  run) adds two limits for the redraw. The collar's Ø80 floor ring stays on the tube's center while the beam
  moves with the head: over the T3 blanks the beam clears the ring by 5.9 mm level, 1.4 mm at 1.5° and misses by
  0.3 mm at 2° (0.8 mm at 1.5° if the lens's telecentricity k2 is 0.58 and not 0.60), so 1.5° is the most this
  collar allows unless the ring is opened or moved toward the front. And the cover-slide holder as drawn (Ø92 at
  (0, −3)) clips the same beam by 0.6 mm at 1.5°; the review's Ø94 at (0, −5) clears by 1.3 mm.

### M-18 Four plates on the Jan 4 list would be cut from Dec 11 files that the design has since left, and the screws on the list are for the other version of them (should-fix before the order)

- **Place.** `shop/out/jan4.csv` (499a3a4), the 28 "outside pieces" rows (OSH Cut and SendCutSend, needed Jan 14
  and Jan 28). `bom-full/bom-full.csv` rows B0027, B0057 and B0150 say what they buy: "OSH Cut's flat version
  (laser-cut, tapped and countersunk as quoted) ... MK-09a.dxf". The files are `flat/out/dxf/` with their records
  in `flat/out/flat_a.json` (commits c0aa1148 and 58ae8410 of Dec 11; the hopper's on Dec 12, 6981900f). The
  drawings (`fab/drawings/`), the shop programs (PR 504, cf54bf0) and the fastener schedule (PR 498, fe653cc)
  describe the machined versions of the same pieces.
- **What goes wrong.** Each of these plates exists twice: a machined version (the drawing) and a laser-cut one
  with its own thickness, countersinks in place of counterbores, and its own screws. The order buys the laser-cut
  one. Its files were written between 03:49 and 04:27 UTC on Dec 11; the fab pack took in SCANLAB's drawing of
  the head at 20:23 the same day (068300a3), and the flat files were not made again. Compared hole by hole
  (`flat-dxf/dxf_match.py`, positions from the piece's lower-left corner):

  | Piece | The order's file | The current fab pack | Result |
  |---|---|---|---|
  | MK-09a, head flange plate | Ø52 opening at (75.45, 38.5); head screws at (50, 10), (100, 10), (50, 70), (100, 70); 12.7 mm, countersunk, four square-nut windows in the top edge | opening at (75.97, 25.0), on the head's input axis; head screws at (40, 10), (112, 10), (50, 70), (100, 70); 12.0 mm, counterbored | **the opening is 13.5 mm too high**: its lower edge is 12.5 mm under the beam axis where the drawing gives 26, and the model passes the head's input turret through it. 2 of 12 holes agree. Neither pattern is SCANLAB's (M-05) |
  | MK-09d, top flange | 72 x 359.2, 12.7 mm, 14 countersinks | 95 x 359.2, and still without its slot and notch (M-05) | 23 mm too narrow; 4 of 14 holes agree |
  | MK-09f, far-side plate | head holes at x 35.95 and 145.95; 9.53 mm | x 40.97 and 150.97 | 0 of 8 agree (both are estimates, M-05) |
  | MK-02e, cover-slide holder cover | a 9.53 mm ring for the "10.8 tall" design | 26.6 mm tall, "NOT RESOLVED (#363)" | the old part; `bom-full.csv`'s own note says "re-quote" |
  | MK-08d and MK-28d, hopper arms | 69.0 and 55.0 mm long | 68.21 and 54.21 | 0.8 mm; later |
  | MK-08a and MK-08b, the Ø40 hopper's walls | 29 mm tall (Dec 12 files) | same at 499a3a4; PR 511 (cc3a034) makes them 54 mm tall with six rivets and changes `fab/parts.py` only | fine until PR 511 merges; then these two files are old too. Later (the Ø40 bed is not the default) |
  | MK-01, deck | all 27 holes agree, so it has the Saginaw's stud holes, with two hand counterbores for the Saginaw stud's base; rolled 9.53 ±0.43 mm plate, not faced | 10.00 ±0.05, faced | holes as the fab pack's, studs wrong for the Wiegmann (M-03). The order row's own note says "CHANGE before ordering: add PR 562's Ø57 port with its 4 tapped and 2 dowel holes, and PR 484's ten M5 holes, to MK-01's DXF": the file has none of them (a Ø20 rod hole, four M5 taps) |
  | MK-02c, MK-15a | 12 of 12 and 8 of 8 agree | | fine (MK-15a leaves the list with M-07) |

  The head's six support pieces are bought as a mix of the two versions and don't meet each other (M-05).
  The screws follow neither version. The flat deck's record asks for eight M3 x 35 flat heads from below, the
  flat MK-09a for four DIN 557 M5 square nuts, the flat MK-09d for M6 x 25 and M5 x 25 flat heads. None of those
  is on the Jan 4 list, which buys the machined versions' socket heads (B0183, B0037). Both versions' standoff
  screws bottom (F-03b), and on the 9.53 mm deck a countersunk M3 has no stock length that works: x 25 leaves
  2.8 mm in the thread and x 30 bottoms by 1.8 mm in the 6 mm thread of well blocks that are already bought. The
  flat MK-09d's M6 x 25 bottoms by 3.1 mm in the 9.17 mm slot (M6 x 20 flat heads fit). The order documents
  (`jan4-doc.md`, `jan4-summary.md`, `shop/README.md`) give no file name, thickness or check for these rows, and
  the carts date from Dec 11 and 12.
- **How known.** M (ezdxf on the order's files against `fab/out/pieces.json`, with all eight rotations and
  mirrors tried, `flat-dxf/dxf_match.json`). Second way: the flat route's own records, read without the
  geometry (`flat_a.json`: MK-09d "flat_size_mm [72.0, 359.2]", MK-02e "10.8 tall", the screws above), and the
  commit times.
- **Smallest fix.** Keep MK-09a, MK-09d, MK-09f and MK-02e off the Jan 4 order until they are redrawn (M-05
  once the head is measured, M-17, O-6); then make their files again from the model and compare them hole by
  hole with the drawing before upload. MK-09a locates the head on two Ø6 pins, which a laser doesn't cut to
  size: buy its outline and finish the head's holes at BYU from the measured head. For MK-01, choose flat or
  machined, correct the stud holes (M-03), and let the screw rows follow the choice (counterbore the flat deck
  from below as the drawing shows and use M3 x 25 socket heads). Put the file name and thickness in each row.
- **Who, by when.** Sterling for flat or machined, piece by piece, before Jan 4; a CAD run for the files before
  they are uploaded (the pieces are needed Jan 14).

### M-19 The recoater blade's height can't be set (later; a slot before the hopper walls are ordered)

- **Place.** `fab/out/pieces.json` (499a3a4), MK-28a to MK-28e and MK-08a to MK-08e; `cad/ft_model.py`, the cord
  blade drawn with its underside on the powder plane.
- **What goes wrong.** The 3 mm silicone cord's underside is drawn at the well block's top with nothing to
  adjust it: the cord clamp sits on two M2 in plain holes, the bracket on M3 clearance holes, the arm in a
  notch. From the deck up, the blade's height runs through the stage's carriage, a bent bracket, the arm, a bent
  hopper wall and the clamp: about ±0.4 mm as a root sum of squares (±0.9 mm worst case; the bends are taken at
  ±0.25 mm, an estimate), against a well top held to ±0.07 mm. A rolled deck that isn't faced (M-18) adds its
  own bow along the stroke. Too high leaves a film of powder on the block; too low drags the cord over it.
- **How known.** C and S (the lead run's own stack from the drawings' tolerances; no maker's tolerance for the
  bends or the carriage's height was found).
- **Smallest fix.** Slots 2 mm long for the clamp's two M2 screws in wall A (MK-28a, MK-08a), set against a
  feeler on the block at assembly.
- **Who, by when.** The hopper's author (PR 511), before the hopper walls are ordered (needed Jan 28).
- **Added after the comparison (A, row POW-06).** The hopper's lips are specified 1.0 ± 0.15 mm above the powder
  plane, and they hang from the same chain as the cord, so they can't hold that either. Let the adjustment move
  the whole hopper: slots for the bracket's carriage screws or in the arm's notch, set with feelers on the well
  top. Then set the cord on its own slots.

### M-20 The T3 bed's overflow cup can't come out, and the fix is in the deck plate that is ordered on Jan 4 (should-fix before MK-01 is ordered)

- **Place.** `cad/ft_model.py` and `fab/out/pieces.json` (499a3a4): MK-30, the T3 overflow cup, and MK-01's
  cut-out; the order's file `flat/out/dxf/MK-01.dxf`. Procedure P-07c, section 1 (PR 505, 59cf1d8).
- **What goes wrong.** The cup (10.4 x 61 mm outside, 21.7 tall) stands on the box floor in the deck's cut-out,
  at x 55.3 to 65.7, wholly under the T3 well block (which ends at x 68), with 1.0 mm between its top and the
  block's underside. The cut-out there is a finger 11 mm wide (x 55 to 66 for y 26 to 39.5), so the cup can
  neither lift nor slide: it comes out only when the block is lifted, which is the whole bed swap (cover-slide
  holder off the lid, hopper off, gas lines undone, leads unplugged). The cup and the slot above it hold about
  29 g; the procedure's own balance puts a T3 build's overflow between 7 and 76 g, and it says "a T3 build
  isn't started until a way to empty its cup exists". The T3 is FT-1's default bed.
- **How known.** M (the cup's and block's boxes in the rebuilt model; the cut-out's outline read from the order's
  DXF: one closed outline, x 20 to 66, with the finger at y 26 to 39.5). Second way: P-07c's author reached the
  same conclusion from `ft_model.py` on Dec 17 ("it can't slide, so it can't come out without lifting the T3
  block").
- **Smallest fix.** Move the cut-out's +x edge from x 66 to x 82 over the cup's whole length (y -26 to 39.5),
  so the cup slides 13 mm out past the block's end and lifts, as the Ø40's cup already does. The deck
  has no hole there (nearest: the standoff holes at x 48), and nothing stands on it there; the hopper has to be
  at its left park, and the two block heaters' leads at the +x end (y -27 and 44) have to be dressed clear of
  the cup's way. MK-01 is being redrawn for its stud holes anyway (M-03).
- **Who, by when.** The CAD's owner, in the same redraw as M-03, before MK-01 is ordered on Jan 4. Afterwards it
  is a mill job on a deck that has to come out of the box first.

### M-21 The box programs cut three Ø28 ports, and nothing on the lists closes them (must-fix before the laser is fired into the box; decide before the box is machined)

- **Place.** PR 504 (cf54bf0), `shop/programs/out/box.md`: O51001 bores the camera port in the lid, O51003 and
  O51005 a light port in the front and left walls, each Ø28.00 with four Ø3.4 holes. `budget-35k/README.md`
  (499a3a4) rows 4 and 11 defer the raking lights and "the layer camera and its port windows (MON1, MK-19,
  MK-20)" until after the first coupons: "the camera and light port windows and seals (the port places stay
  clear)". `shop/out/cnc-compare.md` still has the port blocks MK-19b and MK-21a made in the shop from Jan 6.
- **What goes wrong.** If the box is machined as programmed and the blocks are made, FT-1 has three open Ø28
  bores, one of them in the lid looking down at the bed at 33.9°: the Jan 4 list (414 rows) has no window, seal
  or blank for them. They are holes in the enclosure that keeps a 400 W beam's scatter in, and in the argon box.
  If the bores are left out instead, the ports are cut later in a box that has held aluminum powder. A fourth,
  smaller one: O51004 drills Ø5.16 in the back wall for the box-air thermocouple's union, and that union is not
  on the list either (the extra thermocouples are deferred, row 18).
- **How known.** M (the programs' hole table; the order list searched for window, seal, blank, MK-19, MK-20,
  MK-21, camera and light). Second way: the procedures' own list of open items says the same (PR 505, 59cf1d8,
  `procedures/README.md` section 4, item 14: "each needs a metal blank with a seal until then: an open bore is
  a hole in the Class 1 enclosure and in the argon").
- **Smallest fix.** Cut the three bores now, with the rest of the box, and close each with a blank: a 46 mm
  square or Ø50 disc of 3 mm aluminum on the port's own four M3 holes, with a gasket knife-cut from the 0.8 mm
  FKM sheet already on the list (B0100), screwed from outside into nuts or a backing ring inside. Three blanks
  are an hour at the bandsaw and drill press. Then take MK-19b and MK-21a off the Jan 6 queue until their
  windows are bought. Leave the Ø5.16 hole out of the re-post, or close it with an M5 screw, nut and bonded
  washer. The laser-safety audit should say whether 3 mm aluminum is enough at the ports.
- **Who, by when.** Sterling for the choice, before the box programs are re-posted (M-02); whoever fits the box
  for the blanks, before S2 (Jan 22).

### M-22 The relief is now the box's only way to vent, and where PR 506 draws it doesn't fit the Wiegmann's lid (should-fix; added after the comparison)

- **Place.** PR 506 (2837a3a) `wiring/GAS.md` section 3 and `wiring/drawings/door-top.dxf`: a dead-weight pallet
  relief set to 18.5 mbar, its M36 x 1.5 spigot through a Ø36.5 hole in the door's top at (60.0, 254.8) from the
  door's front-left corner, a Ø60 flange on an FKM gasket outside and an M36 thin nut inside; the purge vent's
  Ø14.6 hole at (346.4, 254.8). The section's upper limit, "+20 mbar ... the door's corners lift at +22", is the
  Saginaw door's. PR 504's lid program O51001 (cf54bf0) cuts neither hole, and the model has neither part. The
  Jan 4 list (499a3a4) still buys row E6 (B0101), "relief valve or oil bubbler (vendor to choose)", which PR 506
  replaces with the pallet.
- **What goes wrong.** The Saginaw's door was a relief of last resort: its corners lifted at +22 mbar. The
  Wiegmann's lid is held by a continuous hinge and four clamps, and it doesn't lift (0.02 mm of sag between clamps
  at +50 mbar against 2.3 mm of gasket squeeze, "Checked and found fine"). With the exhaust blocked (a valve left
  shut after a leak test, or a loaded filter) and no working relief, the box rises 76 to 83 mbar/s at the gas line's
  capped flow (114.6 L/min into 23 to 25 L of free volume; 57 to 62 mbar/s at the T3's 86 L/min). The 1.88 mm
  floor, which carries the deck and so the bed's datum, starts to yield at about +190 mbar (Roark's
  small-deflection figures, edges between simply supported and built in), and the lid's top at about +250 mbar:
  **about 2 to 3 s after the box leaves +10 mbar, too fast for software.** If the box is 16 ga, first yield comes
  at about +125 mbar. Membrane action puts the real permanent set somewhat higher, but still seconds away. And
  placed where PR 506 draws it, on the Wiegmann's smaller lid, the relief doesn't fit: its Ø36.5 hole crosses the
  gasket's inner edge by 1.8 mm, its inside nut overhangs the tub's lip by 8 to 12 mm (so the lid can't close on
  it), and its Ø60 flange runs 1.7 mm onto the lid's edge bend, where its gasket can't seal. The vent fits, with
  3.6 mm between its locknut and the gasket's edge.
- **How known.** C and M (`box/relief_wiegmann.py`, output in `box/relief_wiegmann.json`: the pressure rise from
  the box's inside volume, the yield from Roark table 11.4, and the holes placed on the maker's STEP in the model's
  frame). Second way: PR 506's own model gives 52 mbar/s at 86 L/min ("so the relief has to be passive and on the
  box itself"), against this audit's 57 to 62, and the assumptions audit (PR 561, row GAS-23) gives 0.23 s from +10
  to +22 mbar, "too fast for software". Neither was written for a lid that can't lift.
- **Smallest fix.** Keep PR 506's pallet relief and put its hole in the re-posted lid program (M-02), about 14 mm
  toward the front of PR 506's place (world (−171, 133)): that leaves 3 mm between the nut and the gasket's edge and
  3 mm between the flange and the end of the flat top, and nothing else is near (the camera port block ends at
  x −120, y −25). Put the vent's hole in the same program where PR 506 has it, or 5 mm further forward for room.
  Fit the relief, and prove it with PR 506's own test (exhaust capped, full flow, the box levels off under
  +20 mbar), before the box is first purged. Whether the set point can now go higher than the door's old limit
  is a question for the gas audit.
- **Who, by when.** PR 506's author for the new place; the programs' author in the re-post (M-02), before the
  box is cut (S2, Jan 22); whoever commissions the gas, before the first purge (FT-0, Jan 26).

### M-23 PR 506's beam-tube switch bracket can't be hung where it is drawn, and fitted there it stops the lid at 8 to 16° (should-fix; added after the sweep of the other PRs)

- **Place.** PR 506 (2837a3a) `wiring/make_drawings.py` lines 356 to 392 (`beam_tube_switch()`), drawn as
  `wiring/drawings/tube-switch-bracket.dxf` and `tube-switch-key-arm.dxf`: a 3 mm plate, x ±70, z 200 to 285,
  "at the +y seam, hung from the lens collar", carrying both D4NS-4CF switches on their sides; its foot's two holes
  go "M4 into a new M4 tap in the lens collar's underside at r 58 (MK-10)"; the key arms screw into "M3 taps in the
  3.5 mm wall" of the half-shells. PR 500 (7fdcf98) `install/safety-pl.md` line 94 rests the beam tube's safety
  function on them: "both on a fixed bracket under the lens collar". The cold pass missed these two drawings and
  rated the switch's mount as not drawn (F-05).
- **What goes wrong.** Three things.
  - *No material for the taps.* The lens axis is 20 mm in front of the tube's (`cad/ft_model.py`, 499a3a4:
    `axis_off` (0, -30), `win_t3` `tube_c` (0, -10)), so on the +y side the collar (radius 68 about the lens axis)
    reaches only 0.4 mm past the tube's outside, and what is left of its underside there is where the half-shells'
    upper ends butt. Read from the lens axis, "r 58" puts the taps at (±15, 26.0), 39.0 mm from the tube's axis,
    inside the collar's Ø80 floor bore; read from the tube's axis, at (±15, 46.0), 77.5 mm from the lens axis,
    outside the collar.
  - *It stops the lid.* The half-shells come off before the lid opens, but the bracket and the switches stay, and
    they hang in the space the window ring and its flange's spigot sweep through as the lid swings up and back.
    Over the plate positions the two readings give (its tube-side face at y 52 to 72, switches on either side), the
    lid meets them at **8.4 to 16.2°**. In the one arrangement whose dimensions fit together (taps 58 mm from the
    tube's axis, plate at y 72, switches between it and the tube and clear of it), the flange's spigot meets switch
    2 at 9.5°. Without the bracket the first contact is at 23.5° (M-13). Under 12° the deck can't come out
    (`stacks/deck_entry.py`), and at 9.5° the lid's front edge is up only about 45 mm, so no plate change or hopper fill
    without taking the bracket off. A lid stopped on the bracket levers the collar, which is clamped on the lens,
    which is screwed into the used head's objective seat.
  - *It sits on a toggle clamp.* MK-10a's +y toggle clamp is screwed across the +y seam at x ±20, z 222.6 and 238.6
    (holes A in `fab/out/pieces.json`, 499a3a4), inside switch 2's height (z 206.5 to 237.5) and x range (-30 to 66).
    In the arrangement whose dimensions fit (switches between the plate at y 72 and the tube), switch 2 starts at
    y 42, 4 to 9 mm off the tube's surface, where the latch stands; how far the bought latch stands off was not
    checked. The drawing itself says "check the toggle clamps' places before cutting". The key arms' taps are in
    no drawing of MK-10a, whose wall is 3.18 mm, not 3.5.
- **How known.** C and M: `stacks/tube_switch_swing.py` (exact segment tests in slices of constant x, output in
  `stacks/tube_switch_swing.json`), from the model's parameters and the hinge measured on the maker's STEP. Second
  way: the helper's separate point-sampled swing of the same bracket gave 8.25 to 16.25°, and its tap positions
  match. The two use the same model inputs.
- **Smallest fix.** Leave the switch taps out of MK-10c's program on Jan 6, as F-05 already says, and redraw the
  mount outside the lid's sweep: beside the collar, above its underside and outboard of the ring's ±60 mm, where
  the model draws S5 (x 68 to 92 from the lens axis, z 293 to 311; the lid's front edge reaches only z 277 at
  24°), or on the cross-beams. Then check the half-shells' slide-off path and the lid's swing with the switches
  in place.
- **Who, by when.** PR 506's author with the CAD's owner, before MK-10c is cut (Jan 6 to 7) for its taps, and
  before S2 (Jan 22) for the bracket. Also passed to the safety audit, since PR 500's beam-tube function rests on
  this mount.

### Shop programs (PR 504, cf54bf0)

`programs/findings.md` holds the helper's cold audit of all 195 programs (34 items). The lead run re-read the raw
lines behind its top items. Ratings here are the lead run's.

| Id | Piece (who makes it) | What goes wrong | Rating | Second way |
|---|---|---|---|---|
| P-01 | MK-19b, MK-21a port blocks (shop, from Jan 6) | `st25y/O21921` holds a 49 mm slug "40 mm out" (9 mm in the jaws), then turns and parts off at Z-39.087: between 0.4 mm clear of the jaw face and 1.1 mm into it, with a Ø20 drill and 3,000 rpm on the same grip | **must-fix before it runs** (a tool into the chuck; the slug can come out) | header and lines 58, 59, 174 and 175 read by the lead run |
| P-02 | MK-10a beam tube (shop, from Jan 6) | `st25y/O21011` is written for a 95.25 x 3.18 mm tube; the order list buys a 4 in. x 0.250 in. tube (row B0564), and no program turns it down. Run on the bought tube, the first rapid ("X97.25", then "Z1.") ends inside the tube's wall | **must-fix before it runs** | header and first moves read by the lead run; row B0564. Added after the sweep: PR 517 (4395741) changes MK-10a's stock line to "6061 round tube 4 x 1/4 in. wall ... the OD turned to 95.25", which states the cause, but neither its lathe steps nor `st25y/O21011` turn the OD: still open |
| P-03 | MK-10a/b slitting on FX-2 | after seam 2 nothing holds the two half-shells while the 0.79 mm saw is in the kerf | should-fix (a broken saw and a scrapped tube) | lines 185 to 212 of `rotary/O31011` read; that a half moves is suspected |
| P-04 | MK-22b collimator adapter | in setup C the 3.3 mm drill's holder meets the flange unless its nose is Ø28 or less | should-fix | helper's CAD intersection; line 27 read |
| P-06 | port blocks | drawings and order rows have 2 in. and 2-1/2 in. bar; the programs need 2-1/4 and 2-3/4 in. | should-fix (order the right bar on Jan 4) | rows B0555, B0556 read; the lead run read the two programs' headers (`st25y/O21921`: 2.25 in. bar, `O22111`: 2.75 in.) against the fab pack's stock lines |
| P-07 | MK-15c rod-end block | the clamp-screw hole is drilled Ø4.5 through both halves, so the far half can't be tapped M4 | later: the piece is probably obsolete (M-07) | line 38 of `haas/O11534` read |
| P-08 | every drilled hole | drills run at up to 188 m/min, about ten times the library's own comment, long drills included | later (re-rated after the comparison: R3 found 188 m/min safe for carbide drills in aluminum; it is too fast for high-speed steel and for long-series drills, and the shop sets speeds at the machine) | formula in `fab/tools.py` |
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
| F-03a | MK-09d's flange to the cross-beams, 4 x M6 x 20 into T-nuts (Bolt Depot 6419: row B0037 on the Jan 4 list) | 5.4 mm under the head leaves 14.6 mm for a slot 9.17 mm deep: the screw bottoms, the torque driver still clicks, and the plate that carries the scan head is not clamped | should-fix: buy M6 x 12 on Jan 4 for the machined, counterbored flange; for the laser-cut one (12.7 mm, countersunk) M6 x 20 flat heads (M-18) | the lead run measured the slot on the model's profile (`box/slot30.py`, 9.17 mm) and did the sum from the drawing |
| F-03b | well blocks on their Macor standoffs, 8 x M3 x 35 (Bolt Depot 22476: row B0183 on the Jan 4 list) | 6.6 mm of deck and 12.7 mm of Macor leave 15.7 mm for holes tapped 6 deep, drilled 8: the block is not clamped | should-fix: buy M3 x 25 on Jan 4 (5.7 mm in the thread with the machined deck's counterbore; the laser-cut deck needs the same counterbore, M-18) | MK-03's hole C read by the lead run: "M3 x 6 deep thread, tap drill 2.50 x 8.0" |
| F-03c | X-VSR20A base, M6 x 30 | bottoms in the riser | drop with the stage (M-07) | |
| F-05 | beam-tube switch on the lens collar | MK-10c and MK-10d have two M3 x 4 holes 12 mm apart, marked "(est.)"; Omron's sheet for the D4NS gives two M4 at 20 or 22 mm, a body 31 x 30 x 55 mm plus its head, and a key that must enter within ±1 mm. The model draws the switch as a 24 x 20 x 18 mm block and draws no key or key bracket on the tube's half-shell, and one switch on the +x side sees only the +x half. Added after the sweep: PR 506 (2837a3a) draws a mount for two switches, one per half, which the cold pass missed; it can't be hung where drawn and it stops the lid at 8 to 16° (M-23) | should-fix: leave holes A out of MK-10c's program (Jan 6) and redraw the switches' mount and the keys' brackets before S2 (Jan 22) (M-23); two switches and two keys are on the Jan 4 list | Omron's data sheet read by the lead run; the repo's own lid-switch holes for the same part are Ø4.5 at 20 mm (PR 504, O51003) |
| F-06, F-07 | thread condition and heated joints | the schedule assumes clean, dry threads while the list buys anti-seize and Loctite 243 (rated 180 °C, under the 200 °C bed); the Macor standoff joint loses preload hot | later; state the condition per joint | |
| F-08 to F-11 | other lengths, short threads in bought units, access, missing part numbers | in `fasteners/findings.md` | later | |
| F-12 | the schedule's BOM row numbers | PR 498's `schedule.csv` names each screw's order row by number (`bom_lines`), from its own base commit. The rows have since been renumbered: of its 182 references, 99 now point at a different part on the Jan 4 list (its B0038 is the M6 x 20 socket head, the list's B0038 is an M6 x 16 button head; its B0188 is the M3 x 35, the list's is an M2 x 8 flat head). Its vendor part numbers (`bom_parts`) are still right | later: kit by vendor part number, and regenerate the schedule on the order list's commit before the assembly video's steps quote row numbers | counted by the lead run (`fasteners/row_numbers.py`) |
| F-13 | recoater stage onto the deck, 8 x M3 x 8 (PR 498 `schedule.csv` LSM-DECK: McMaster 92290A113, a standard socket head) | Zaber's drawing asks for "M3 low profile screws" in the base slots. On Zaber's STEP the slot is counterbored Ø6.0 x 2.2 mm deep and the carriage block passes 3.5 mm above the counterbore's floor (`stacks/zaber_slot_out.txt`): a standard 3.0 mm head stands 0.8 mm proud and clears the carriage by 0.5 mm, with nothing to spare for a washer or a burr; a low head (2.0 mm, DIN 7984) sits 0.2 mm below the floor. The schedule's "5 mm of thread" assumes 3 mm under the head; it is 1.8 mm, so an x 8 screw goes 6.2 mm into the deck (fine, the taps are through) | later: buy eight low-head M3 x 8 with the Jan 4 fasteners, fit no washers, and run the carriage end to end by its knob before the first homing | Zaber's drawings (DWG 3428, DWG 3429) read by the lead run; both STEP files measured |

### Optics hardware (helper's audit in `optics-fit/findings.md`; makers' sheets for the lens, head, window and dump)

`optics-fit/findings.md` holds the helper's cold audit of every joint from the collimator to the dump (14 items,
a joint table, the height stack, beam clearance, the tilt, the dump, access). The lead run re-read the two makers'
sheets and redid the sums behind the top items (`optics-fit/lead_recheck.py`). Ratings here are the lead run's.

| Id | What | What goes wrong | Rating | Second way |
|---|---|---|---|---|
| O-1 | MK-09f's callout | "tap the housing or use its cover screws" on a used galvo head | **must-fix**: strike it (M-05) | callout read by the lead run in `pieces.json` |
| O-2 | Second mirror against the lens's nose | 14.1 mm where LINOS asks for 18.5 mm, with a larger mirror than the lens was designed for | **must-fix**: measure before the lens is fitted (M-16) | both sheets read and the mirror's reach estimated by the lead run |
| O-3 | Lid stop | the lid swings into the camera, collar and lens | should-fix (M-13) | two swing checks |
| O-4 | MK-09a's pattern | matches none of the maker's holes; no window for the sockets | should-fix (M-05) | the maker's positions worked out by the lead run from the sheet |
| O-5 | The tilt | not drawn, can't be shimmed, changes eight pieces | should-fix: decide (M-17) | rotation redone by the lead run |
| O-6 | Cover-slide holder MK-02d and MK-02e | its Ø92 opening is the tightest aperture over the T3 plate: 1.5 to 2.5 mm of margin if the lens's pivot is 394 mm above the bed (the repo's value) and 1 to 2 mm short if it is 460 mm; LINOS's sheet gives no pivot. MK-02e is on the Jan 4 list as a flat piece 26.6 mm tall, from "1/2 in. plate", with screws its own note says "no longer reach" | should-fix for MK-02e (settle stock and screws before it is ordered); later for the bore (a cheap remake; measure the pivot with the guide beam first, or open it to about Ø96) | margin redone by hand by the lead run; MK-02e's note read. Added after the comparison: the Dec 18 review traces the two mirrors separately, and its x mirror pivots about 527 mm above the bed, beyond this audit's 460 mm. Its rule at the model's heights (`optics-fit/levels_check.py`) leaves the holder's lower lip the tightest opening over the T3 blanks: +0.3 mm by its own trace at k2 0.60 (+0.8 mm paraxial), −0.4 mm at k2 0.58. Size the new bore with two pivots: its Ø94 at (0, −5) gives +0.5 mm level and +1.3 mm at 1.5° |
| O-7 | Kentek dump's stand and lens holder | not drawn, and the README's spacing can't be built: a 26 mm beam needs the target 136 mm under a lens at z 120, which is 36 mm above the deck, and the dump is 114 mm long. Standing on the deck on elbow fittings its face is at about z 90: with the cover-slide holder in, the beam is 11 mm at the absorber's tip (about 820 W/cm² on axis against the maker's 150 W/cm²; about 130 W/cm² on the cone's 9° surface). With the window and slide out and the lens in the window's seat it is 27 mm and 138 W/cm². The maker's drawing gives the body one 8-32 thread in its side and four 4-40 on a 57.1 mm circle in its front face, and nothing on its back but the two water fittings | should-fix: draw the stand (a clamp round the Ø69.8 body or on the 8-32, aperture up, 28 mm or more under the back for elbows) and a lens plate for the window seat before S2 full power (Jan 25). Added after the sweep: PR 517 (4395741) queues MK-31 for Jan 7, the stand for the EKSMA that wasn't bought: take it off ("What the box change does to the cuts") | thin-lens sums redone by the lead run, equal to the helper's within 3 %. Added after the comparison: 138 W/cm² is the on-axis peak where the beam meets the cone's tip. At the plane of the aperture's face the same beam is 23.1 mm across and peaks at about 190 W/cm² (95 W/cm² averaged over the 1/e² circle), so this layout passes the maker's 150 W/cm² only if that figure is meant at the absorber or as an average. The maker's sheet doesn't say which: the optics audit should settle it before the stand's height is fixed |
| O-8 | MK-22b's bore | 27.10 mm in the program; the collimator's diameter is from a photo (27.4 +2.1/-1.8). The drawing and the shop plan both say "measure before boring", the program has no stop for it | should-fix: measure the collimator (it comes with the laser, due Dec 28) and put the number in the program before Jan 6 | MK-22b's tolerance note and `cnc-compare.md` read by the lead run |
| O-9 | MK-10a's length | 108.9 mm butts on the flange and the collar with no gap; the head can come down only 4 mm (4.85 on the Wiegmann) before the lens lands on the collar's floor, and a lid that bulges pushes the collar up the lens | later, but free now: cut it about 105 mm, or leave its last facing cut until the real lid and a focus test | level table redone from the model's levels |
| O-10 | Collar's two set screws | both on one side, on a body 1.8 mm smaller than the bore: the collar can cock | later: three screws at 120° while MK-10c is on the mill | |
| O-11 | MK-22a's pattern | "PATTERN EST. (the block was drawn from listing photos)" | later: measure the mirror block first | callout read |
| O-12 | Changing the window | the same eight M3 hold the flange, the ring, the lid and the inner clamp ring, so taking the flange off drops MK-02c and the slide holder into the box and breaks the ring's seal to the lid | later: two extra screws that hold MK-02c to the lid on their own | |
| O-13, O-14 | The lens solid 4.6 mm high in the model; the Ø6 diverging lens clips about 2 W at the window seat | | later | |

Found fine by the helper and not repeated above: the window's seat and squeeze (0.1 to 0.7 mm over tolerances),
the lid hole Ø94 for every beam case, the tube's and collar's bores, the fiber's bend radius (145 mm against
100 mm), and the height stack with the Wiegmann (the 0.85 mm lower lid is taken up by the collar's slide on the
lens; the feet's 3.18 mm only moves the head's clamp height).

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
| Seat for the acoustic-emission sensor (MON5) | it sat on the old rod-end block | not drawn (PR 562) | after the first coupons (the sensor is deferred) |
| MK-40's overflow slot, cup and heater holes; the MK-41 hopper; the Ø25 liner (PR 562's tall module) | the tall module | not drawn (PR 562) | after FT-1 |
| Kentek dump's stand, a plate that holds its diverging lens in the window's seat, and two elbow fittings | MK-31 (PR 517, 4395741) is drawn for the EKSMA dump, which was not bought, and bolts into a back face where the Kentek has its water fittings (O-7) | not drawn | S2 full power |
| The head's tilt, 1° or 1.5° about the bed | cuts the melt pool's return into the fiber (README lines 234 and 790); it is not a shim: MK-09a's pattern turned, with MK-09d, MK-09f, MK-10c, MK-10a, MK-02d, MK-02e and the lid's hole following (M-17) | not drawn; a decision first | S1 |
| A threaded extension ring between the lens and the head, M85 x 1 | only if M-16's measurement asks for it | not drawn | S1 optics |
| Beam-tube interlock: the switches' mount and the keys' brackets on the half-shells | F-05: the collar's holes are estimated and wrong, and the model's switch is a placeholder a third of the real size. PR 506 (2837a3a) draws a bracket for two switches and two key arms, which the cold pass missed; it can't be hung where drawn and it stops the lid at 8 to 16° (M-23) | drawn by PR 506, needs redrawing outside the lid's sweep | S2 (MK-10c's taps: Jan 6) |
| MK-02e in stock that exists, with screws that reach | O-6 | drawn, "NOT RESOLVED" in its own note | S2 |
| Screws that keep MK-02c and the slide holder on the lid when the window flange is off | O-12 | not drawn | FT-0 |
| MK-09a's window for the head's two sockets and its holes for the input stack; MK-09d's notch and slot | the fab notes say "not here yet" | drawn without them (M-05) | S1 |
| Lid interlock key bracket for the Wiegmann's lid, and the switch's new place | S5 | drawn for the Saginaw twice: `ef_safety.key_bracket` (on the Jan 4 list, B0428) and PR 506's slotted version (M-04) | S2 |
| Deck clamp cups, 2, about 18.4 mm tall | hold MK-01 on the front studs | in the model only, 5.7 mm tall (M-03) | S2 |
| Box hold-down: four holes through pad and floor, M6 x 14, the back feet's tabs sawn off | M-01 | not drawn | S2 |
| Lid stop and prop | M-13 | not drawn | S2 |
| Vent valve's port in the lid, purge diffuser's port in a wall, the relief's port, the gauge's pressure tap | on the Jan 4 list or in PR 506's gas line with no hole in any program (M-12) | PR 506 draws the vent's and the relief's holes for the Saginaw door; the relief has to move for the Wiegmann (M-22); the diffuser is "low on the left wall" and the pressure tap "high on the back wall", with no coordinates | the relief before the first purge (FT-0) |
| M16 gland and two-hole insert at the recoater cable's hole | the model draws the gland elsewhere (M-12) | not drawn there | FT-1 |
| Fan bracket's feet | the fan stands on a bent bracket behind the box; PR 504's README says its feet aren't drawn | not drawn | FT-0 |
| Plate leveling shims, or jack screws for the T3 bed | M-10 | not drawn | FT-1 |
| S1 target stand MK-18a (printed) and FT-0's lead bracket MK-17b, moved to new holes | MK-18a screws into the deck's four M5 gland taps at (±12.5, ±12.5); PR 562's Ø57 port removes them. MK-17b screws into MK-07, which is no longer made. MK-18a also has to be 3.2 mm taller for the Wiegmann's feet (M-15) | drawn for holes that will not exist; redraw on the port's four M5 and two dowels, and on port plate S | S1 checks (Jan 21); FT-0 |
| Something that holds the deck on the support rails in S1 | in S1 the 2 kg deck lies across the two rails on 4.2 mm of ledge a side (deck 245 mm, rails 236.7 mm apart inside), with no screw or clamp in the model: a 4 mm nudge drops one side | not drawn; two T-slot clamps or a cross-bar | S1 checks (Jan 21) |
| Three blanks with gaskets for the camera port (lid) and the two light ports (walls) | the port windows, seals, camera and lights are deferred, and the box programs cut the bores (M-21) | not drawn, not on a list | S2 |
| A longer cut-out in the deck for the T3 overflow cup | the cup can't come out without lifting the well block (M-20) | drawn too short | before MK-01 is ordered |
| Holding fixtures FX-2 and FX-3's details (clamping the tube halves at the second seam) | programs P-03 | drawn, incomplete | shop |
| A mechanical assembly procedure | no file gives the order or the alignment steps (below) | not written | S1 |


## What the box change does to the cuts planned from Jan 6

The eight pieces `shop/out/cnc-compare.md` (499a3a4) gives to 117 EB from Jan 6, and the box itself:

| Piece | Depends on the box? | With the Wiegmann |
|---|---|---|
| The box's six faces (O51001 to O51006) | yes | **don't run them** (M-02): re-post from the Wiegmann, with M-12's holes, the hold-down holes and no latch cutouts. Wall and floor positions measured from wall faces still land right; the lid's don't (15 to 23 mm off) |
| MK-10a beam tube, center section | yes, by its length | the lid's top is 0.85 mm lower against the powder plane, which the collar's slide on the lens takes up; the feet's 3.18 mm doesn't change it (box, bed and head rise together). As drawn the tube butts at both ends and leaves the head only 4 mm of downward focus travel (O-9): cut it about 105 mm, or leave the last facing cut until the real lid is measured. The tilt decision changes its top end (M-17). Program P-02 must be fixed first in any case |
| MK-10c lens collar | no | the box doesn't change it, but three other things do: the tilt decision moves its spigot 5.0 or 7.5 mm (M-17), its switch holes are wrong (F-05: leave them out), and its two set screws are on one side (O-10). Hold it until the tilt is decided |
| MK-22b collimator adapter | no | unchanged by the box. Measure the collimator first and put its diameter in the program (O-8); program P-04 |
| MK-03s Macor standoffs | no | unchanged, and no finding here changes them. PR 504 has no program for them: its README still lists "Macor on the ST-25Y: ask the shop" as open, and the shop plan's fallback is to make them by hand |
| MK-19b camera port block (on the lid) | by its place, not its shape | unchanged shape. Its place on the smaller lid: the screws are 3.8 mm from the gasket's edge, and the camera on it is the first thing to meet the head when the lid opens (M-13). Program P-01 must be fixed first. Its window and seal are deferred and not on the Jan 4 list: the block can wait, and its bore needs a blank (M-21) |
| MK-21a light port blocks (front and left walls) | no | unchanged: their centers are 126 mm above the floor's outside, and the blocks end 53 mm under the clamps. Their windows and lights are deferred too: the blocks can wait, and the two bores need blanks (M-21) |
| MK-06a piston rod | no | not the box: the drive decides its length (M-07) and M-10 its end's squareness |
| MK-15c rod-end block | no | for the Zaber stage: take it off the queue (M-07) |
| MK-31 dump stand (added to the queue by PR 517, 4395741: "the shop finishes it Thu Jan 7"; added after the sweep) | no | **don't make it.** It is the stand for the EKSMA 990-0820 (`fab/parts.py`: "The EKSMA 990-0820 beam dump stands aperture up on three legs, its banjo bolts' heads over two holes, its M6"), and the EKSMA wasn't bought: the dump bought is the Kentek TRAP-IT ABD-2CNP (Dec 18), with the EKSMA-only parts dropped on Dec 19 (`budget-35k/decisions.csv` rows for B0318, 499a3a4). The Kentek's stand and lens holder are still not drawn (O-7). PR 505 (59cf1d8, `procedures/06d-alignment.md` row A7) fires S2's first emission into "the water-cooled dump (L9) on its stand (MK-31)", and PR 508 (c7437d4, `commissioning/README.md` line 172) still names the EKSMA for the power check: for the procedures and optics audits |

Not the box, but the same order: four of the plates bought outside would be cut from files of Dec 11 that no
longer match the drawings (M-18).

PR 517's newer queue (4395741, `shop/out/cnc-compare.md`: "MK-22b, MK-10a, MK-10c, MK-31, MK-06a, MK-03s, MK-15c: 36.3 h expected") still makes MK-15c for the Zaber stage and the 84.6 mm rod MK-06a, adds MK-31 (above), and puts MK-19b and MK-21a off with the camera and lights (`WAIT_PIECES`), as M-21 asks; that also takes P-01's program and P-06's bar out of January.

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
| Camera port Ø28 in the lid, light ports Ø28 in two walls | MK-19b and MK-21a blocks, sealed faces, 4 x M3 each | **the blocks' windows and seals are deferred and not on the Jan 4 list: three open bores unless blanks are made (M-21)**; the blocks have no hole table in the fab pack (F-11) |
| Rod through the floor | port plate S (not drawn); as MK-07 it was two AS568-112 rod seals, an AS568-031 face seal and bonded seals under 4 x M5 | open until port plate S is drawn. MK-07's counterbore (9.5 mm) is smaller than an M5 bonded seal (9.8 mm; fasteners F-08, not re-checked): carry that into the new plate |
| Hold-down, 4 x M6 through the floor (new) | bonded sealing washers under the heads, inside (E4, B0042) | fine; the pad under the floor must be flat to the floor (deburr after drilling) |
| Feed and exhaust bulkhead unions, three (Brennan N2700) | a shoulder and a locknut on bare sheet | no sealing washer or O-ring on the list: for the gas audit |
| Box-air thermocouple's union (Swagelok SS-100-61BT), Ø5.16 | the same | the union is not on the Jan 4 list (the extra thermocouples are deferred): leave the hole out or plug it (M-21) |
| Back-wall glands: M20 (well-block leads), M16 (recoater and motor cables) | IP68 glands; the M16 with a two-hole insert | M-12 for the holes. What the M20 closes on decides its leak: a round jacket seals; ten loose PTFE wires leave gaps (an estimated 2 to 10 L/min at +10 mbar). For the gas and wiring audits |
| Dump water lines, 2 x M25 glands in the right wall | glands on the hoses at S2, blanking plugs from FT-0 | fine |
| Lid switch's two M4 screws through the front wall | PR 506's M4 closed-end rivet nuts, which are sealed; PR 504's program drills Ø4.5 for plain screws. The cold pass missed PR 506's drawing | fine with PR 506's rivet nuts, if the re-post drills their Ø6 (M-04, M-12) |
| Vent, purge diffuser and relief ports | PR 506 draws the relief's and the vent's holes for the Saginaw door; no program cuts them; the diffuser has no place | open until the re-post; the relief has to move to fit the lid (M-22) |
| Box pressure tap, 1/8 NPT bulkhead high on the back wall (PR 506 W14; added after the sweep) | a bulkhead fitting on bare sheet, like the gas unions | open until the re-post places it (M-12); its seal (a bonded washer or an O-ring under the shoulder) is for the gas audit, with the unions |
| Lid ground stud, panel studs, feet | welded by the maker | fine; the feet's second holes are in the feet only, not through the tub (maker's STEP) |

## Checked and found fine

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
- The T3 plate with its bars and rod, as drawn, comes out under the Wiegmann's lid with the head in place
  (`stacks/plate_liftout.json`): 68 mm to spare above it at the lid's 23.5° limit.
- Where two made pieces are drawn in the machine's own frame, their screw holes meet within 0.3 mm
  (`fasteners/mates.py`): the deck and both well blocks (4 x M3 each), the deck and the target stand, the
  Ø40 block and its nozzle and collector, the T3 block and its nozzle, collector and base plates. Across all 79
  pieces, no tapped pattern is a near miss of the clearance pattern it is meant for
  (`fasteners/patterns.py`, which compares hole spacings and so can't see a pattern that is shifted whole on its
  piece, as MK-09c's is: M-05).
- The used recoater stage (X-LSM150A, no encoder) has the same body as the X-LSM150B-E03 the model draws.
  Zaber's two drawings (DWG 3428 without encoder, DWG 3429 with) give the same lengths (A = travel + 138.0,
  B = travel + 50.4), width, height and connectors, and Zaber's two STEP files measure the same: 290.0 x 84.8 x
  21.0 mm, ten pairs of base slots every 20 mm, and the same 18 M3 taps in the carriage
  (`stacks/zaber_variant.py`, run on both files). So the deck's eight stage taps and the hopper bracket's four
  screws suit the used stage. One slip, with no effect on fit: the fab pack adds 1.375 mm to the slots' position
  "to reach the slots' centers", but the number it starts from is already the center, so the eight taps sit at
  the +x ends of the slots and the stage's 2.75 mm of slide is all toward +x. Move them 1.4 mm toward -x if the
  deck is redrawn (M-03).
- The scan controller's round 6 (PR 653, 43c39a4, `study-rev-a1/round6/`), the round to be ordered, fits the
  enclosure designed for it. Its outline, four mounting holes, connectors J1 to J9, Pico and button sit where
  round 4's do, and where the routed board's do in `kicad/`, which the Hammond 1590D design (`enclosure/`) was
  checked against: 20 of 20 positions equal (`scan-controller/pcb_mech.py`, run on the three `.kicad_pcb` files).
  So the box's cutouts, standoffs and cables carry over. The board itself was not reviewed.
- The trace oxygen analyzer needs no hole in the box: it samples the vent line, its tee between the vent's ball
  valve and the stub (PR 506, 2837a3a, `wiring/GAS.md` line 171). PR 517's gas monitoring adds no box hole either
  (its HEPA taps are on the filter's housing; the helper's sweep).
- The process fiber has a drawn route with supports on the Jan 4 list, bent at 145 mm against the 100 mm
  (unstressed) and 200 mm (stressed) the README cites from IPG's user guide; the guide itself was not read here.

## Stacks, sealing and access (lead run's own arithmetic, `stacks/`)

| Check | Result | Verdict |
|---|---|---|
| Lid bulge at the center, 1.88 mm skin, edges between simply supported and built in | 0.08 to 0.27 mm at +10 mbar; 0.4 to 1.3 mm at +50 mbar (0.75 to 2.5 mm if the skin is 1.5 mm) | fine at the working pressure. The beam tube is drawn butting at both ends (O-9), so a bulging lid pushes the collar up the lens: at most about 100 N before the collar's two nylon-tip screws slip (the lid's center is about 120 N/mm stiff), which the lens's thread carries easily. Give the tube 1 to 1.5 mm of end gap |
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
| 4 | Box, on a bench with the lid wide open: deck over the studs, cups and nuts, recoater stage, the window stack and the three port blanks (M-21) | the last time the lid opens past 25°; everything later goes through a 96 to 100 mm slot |
| 5 | Slide the box in from the front, between the front posts and under the lens | with the feet's tabs on, the box is 469.9 mm long between posts 475 mm apart (2.55 mm a side), and the back tabs stop on the corner brackets (M-01); with the tabs off, 34 mm a side. The window flange's top passes 99 mm under the lens collar |
| 6 | Hold the box down: 4 x M6 x 14 from inside, at the corners | outside the deck's footprint, so reachable with the deck in; reach is 290 mm to the back pair, through the slot |
| 7 | From below: port plate S, the rod and plate from above (bottom end first: programs P-17), the drive on its hanger | the drive's travel has to be set parallel to the bore (stacks table); the floor must be bolted to the deck at the port, or the bed moves with the box's pressure (below) |
| 8 | Lid interlock switch and key, set with the lid closing on its gasket | M-04 |
| 9 | Lid stop, then the lens collar and the split beam tube with its interlock | fit the stop before the lid is first opened under the head (M-13); the tube's length and end gap (O-9), the collar's place (M-17) and the tube's switches and keys (F-05) are settled on the machine; PR 506's bracket for them, hung under the collar, would stop the lid at 8 to 16° (M-23) |

The two corner brackets at the base of the back posts end up behind the box's back corners. Torque and mark them
before step 5.

In step 4 the stage's eight base screws lie in the channel under the carriage's path; Zaber's drawing shows
access holes through the carriage (Ø5.6, with the top plate off) for the ones it covers. Otherwise the carriage
has to be moved aside, and it moves only under power: the knob is a control input (the manual's steps are "supply
power", then "turn the knob"). So the stage needs its 48 V supply on the bench while it is screwed down, and the
hopper bracket goes on afterwards.

**The bed against the piston when the box's pressure changes.** The piston hangs from the frame and the well
stands on the deck, on the floor. A bare 1.88 mm floor moves 14 to 47 µm per mbar at its center
(`stacks/stacks.json`: 0.14 to 0.47 mm at +10 mbar), more than a 30 µm layer for each mbar. The design ties the
floor to the 10 mm deck at the port (the gland's or port plate's screws go up through the floor into the deck),
and the deck spans to within 28 to 48 mm of the walls, which brings this down to about 1 to 2 µm per mbar
(deck bending 0.9 µm per mbar, the floor's edge strip about 0.4 to 1). Rated later, with one rule and one check:
never run with the port plate unbolted from the deck, and at commissioning put a dial indicator between the plate
and the well top and change the box's pressure by 5 mbar.

## Comparison with the earlier reviews

Written after the cold findings were pushed. Sources, read in full by two helpers and by the lead runs. Every quote
the labels below rest on was re-read in the files.

- **RD:** the Dec 18 shop review, `shop/rubber-duck-dec18.md` (written Dec 19; "L" = its line numbers), with its
  scripts and outputs in `shop/duck/`. **R3:** the round-3 fab review, `fab/review-r3.md` (Nov 28). R3 is about
  round 2's FreeCAD mill programs, not PR 504's.
- **A:** the assumptions audit, PR 561 (7df1093), `assumptions-audit/` (row ids are `assumptions.csv`'s).
- **B:** the ablation study, PR 564 (1edb650), `ablation/`.
- **S:** PR 653's system review (43c39a4), `control/scan-controller/study-rev-a1/review/system/`.

Labels: **new**; **new (box change)** or **new (drive change)** for items that exist only because of those changes;
**known, still open**; **known, fixed**; **partly** (the earlier review has part of it); **earlier conclusion
wrong** (the side this audit thinks is right is named, with the evidence below).

**No finding is "known, fixed".** The design files these reviews would change (`fab/out/pieces.json` of Dec 15,
`cad/ft_model.py` of Dec 17, PR 504 and PR 562 of Dec 18) all predate RD, and none of the listed branches has moved
since Dec 26. Every earlier ask in the mechanical scope that this audit touches is
still open at 499a3a4 and the listed PR heads. The fixes that did go in are earlier reviews' own items: R3's
program fixes (`fab/README.md` lines 467 to 475, except ramp entries and per-plate work-holding, which it marks
not done), and the two 80/20 end-tap rows, which the Jan 4 list drops as RD asked (L1954).
The sweep of the other PRs found two of this audit's own asks already done on newer branches, though not on PR
294's lists: PR 562 (85ab455) defers rows B0151, B0152 and B0154 (M-07, M-08), and PR 517 (4395741) puts MK-19b
and MK-21a off (M-21).

**The three parts open on Dec 19 are still open.** Port plate S (RD L745: "Port plate S isn't drawn"; RD asked
for a drawing by Dec 28), the Kentek dump's stand and lens holder (RD L1164: "the stand (MK-31) and the lens holder
aren't drawn"; asked for by Jan 6 and Jan 11, L1266 and L1299 to 1305), and the 1.5° head tilt (RD L615 to 626:
"Make the head tilt a planned part, not a fallback"). None of the three is in `fab/out/pieces.json`,
`cad/ft_model.py` or any PR head, with one twist: PR 517 (4395741) adds an MK-31 to the fab pack, but it is the stand for the EKSMA, which wasn't bought, not the Kentek's (row 7 below; the sweep then found it in PR 517's Jan 6 queue too). They are rows 1, 7 and 8 of "Needed but not drawn".

| Id | Label | Where the earlier review has it | Note |
|---|---|---|---|
| M-01 | new (box change) | none | A's and B's frame models hold the Saginaw on its four back screws (A `areas/STR-notes.md`: "box 15 kg on 4 x M6") |
| M-02 | new (box change) | RD L350 to 352 (a fallback box: "Check the door and flange against the box's cutout drawing before ordering") | no review opened the box programs |
| M-03 | new | none | RD's own list buys the four 3/8-16 nuts and MK-01 unremarked |
| M-04 | new (box change); partly drawn in PR 506 | PR 506's slotted key bracket and sealed rivet nuts, for the Saginaw (M-04's note) | B's F1 would halve the switch's two screws: earlier conclusion wrong, below |
| M-05 | new | none | RD's list buys MK-09a, MK-09d and MK-09f as drawn, and its arrival check of the head (L1811) measures no holes |
| M-06 | partly; known, still open | RD L1164, L1246, L1392 (the dump, the tilt and the used stage as separate gaps); A row PW-16 (the used X-LSM150A in the firmware) | the box and the drive are new; `ft_model.py` still draws the EKSMA dump, the Zaber piston and the Saginaw |
| M-07 | partly (drive change); known, still open | RD L745 to 746: "The tower, hanger and carriage-arm plates of the 120 mm drive aren't drawn either."; A row STR-17 (the drive's step precision) | RD's own list kept MK-15a, MK-15b, B0186 and B0187. A adds two drive items this audit lacked (below) |
| M-08 | new (box change) | RD L781 to 782, for MK-01's row only | |
| M-09 | partly | RD L743: "MK-07 as drawn can't seal that port." | that O51002 still cuts MK-07's holes is new |
| M-10 | partly | A `recompute/R15b-screw-piston-precision/result.md`: "the plate must be leveled to the recoater at layer 1 (3-point adjustable plate or shimmed platen)" | A's cause is the rails' tilt, not the rod's end; neither says the design lacks the means. Still open: no jack, shim or spherical seat in `pieces.json` |
| M-11 | known, still open | the fab pack's own note on MK-06c, "NOT RESOLVED (#363)" | not in RD, A or B; the web's strength is new |
| M-12 | partly | A row GAS-02: "PR 535 says the diffuser and vent are not in the CAD" | the hole sizes, the programs and the glands are new; PR 506 places the vent and the relief (M-22) |
| M-13 | new | none | B sets the lid aside as bought (B `README.md` lines 291 to 292) |
| M-14 | earlier conclusion wrong (A, B) | A rows STR-03 and STR-04: 33.7 and 33.2 Hz, "as drawn"; B `README.md` line 223: "FT-1 is at 33 Hz as drawn.", and `results/structure/README.md` line 4: "the design as drawn on the anchored Global bench (g4b, ...)" | both are the g4b variant with two portal diagonals, which the CAD and the order don't have (below). A adds the fan-and-pump rule (below) |
| M-15 | partly | RD L1954 (the end taps only) | no review has a cut list |
| M-16 | partly | RD L421 to 423: the same 4.4 mm (LINOS asks 23.0 mm from the Y mirror to the first lens surface, the head gives 18.6), used only for telecentricity | no review saw a risk to the mirror or asked for a measurement |
| M-17 | known, still open; B's fix wrong | RD L537 to 541 and L615 to 626 (the same 5.2 and 7.8 mm; a CAD run "by FT-0 in the box, about Jan 26"); B `README.md` line 270: "Add a 1° tilt shim under the scan head" | RD's date falls after MK-09a's order and MK-10c's cut, so this audit moves the decision to Jan 4. B's shim can't make the rotation (below); RD L539 also rejects the shim, for the return it gives |
| M-18 | partly | RD L619 to 621, L719 to 721 | RD took the flat rows as matching the drawings, and found such mismatches only in the Xometry files (MK-05, MK-26, MK-29b) |
| M-19 | partly | A rows POW-27 and STR-21 (the cord's lowest point "depends on installation"); A row POW-06: "lips 1.0 ± 0.15 above the powder plane" | the missing adjustment and the ±0.4 mm stack are new. A's ±0.15 mm on the hopper's lips can't come from the same chain either: M-19's adjustment should move the whole hopper, lips and cord together, not the cord alone |
| M-20 | partly; known, still open | PR 505's P-07c (its author found the trapped cup on Dec 17); A `recompute/R09-powder-per-build/result.md` (16.6 g a Ø40 build, 54 g a tensile build) | A has the amount, not the trapped cup |
| M-21 | known, still open | PR 505 `procedures/README.md` section 4, item 14; B's candidate M2 would also drop the port windows (rows B0462, B0472, "one per port (camera, two lights)") | |
| M-22 | new (box change) | A row GAS-23 and PR 506 `wiring/GAS.md` have the blocked-exhaust rise (0.23 s from +10 to +22 mbar; 52 mbar/s) | both assume the Saginaw door's corners lift at +22 mbar |
| M-23 | new (found by the sweep of the other PRs) | none: RD, A and B have only the model's one switch on the collar's +x side (MK-10c holes A, "(est.)"); none of them opens PR 506's bracket | the bracket is PR 506's; PR 500's safety function cites it |
| P-01 to P-07 | new | none (R3 reviewed round 2's programs; RD opens no program) | for P-07, R3 L145 lists the same hole only as a deep one |
| P-08 | earlier conclusion differs, unresolved | R3 L99 and L389: "safe; feeds at 50-70 % of the charts' low end" (against charts for carbide and aluminum drills) | same 188 m/min in both. R3 is right for carbide drills, this audit for high-speed steel and for long-series drills at 18 to 33 diameters out; the shop's drills decide it. Re-rated later (it is set at the machine). R3's comment fix went in wrong: `fab/tools.py` line 56 now says "~ 19 m/min" where 60000/d rpm is 188 m/min |
| P-09, P-10 | partly | R3 L173 and L316 to 318: "The G54 origin is the piece's model origin. It is outside the stock in 20 setups" | R3's fix (G54 from the stock's top front-left corner, `fab/README.md` line 472) is the convention that P-09 finds broken in the later setups, whose stock corners are gone |
| F-01 to F-13 | new | none: no review has a slot depth, a screw length, a torque or a thread condition | B's H2 (aluminum standoffs for the Macor) keeps their length, so F-03b's screw would still bottom |
| O-1, O-3, O-4, O-9 to O-13 | new | none | RD L1274 makes window-out power steps routine, so O-12 bites at S2 |
| O-2 | partly | as M-16 | |
| O-5 | known, still open | as M-17 | RD names three pieces to change; this audit counts eight |
| O-6 | earlier conclusion wrong in part, both ways | RD L434 to 457 and `shop/duck/out/window_cone.json` (two pivots, the bought MK-02b's Ø88 bore "is" the limit at −0.84 mm); B `README.md` lines 80 to 81 and 114 (the window's 90 mm aperture is short of 94.6 mm) | RD is right about two pivots (this audit's cold check used one). RD and B used window heights 15.7 mm lower than the model has had since Dec 10 (commit 489e21c0). At the model's heights with two pivots, the holder's lower lip is the tightest opening over the T3 blanks, as this audit said, but with less margin than it said: +0.3 to +0.8 mm at k2 0.60 and −0.4 mm at 0.58 (`optics-fit/levels_check.py`). MK-02b clears by 1.9 mm and the window by 2.8 mm, so RD's and B's alarms about the bought window parts fall away |
| O-7 | known, still open; RD's spacing wrong | RD L1158 to 1164: "the target must sit about 137 mm or more below the lens (draw it at 140), at z −17 or lower" | the same distances (137.2 against 136.4 mm), but z −17 is not reachable: a 114.3 mm Kentek standing on the deck on elbows has its face at about z 90 (O-7). RD had not read Kentek's drawing (its own words, L1164) |
| O-8 | partly | A row LAS-04 (the collimator is "about 27 mm across" from photos) | the bore and the program's missing stop are new |
| O-14 | partly | RD L1174 to 1188 (3.8 W on the rim at 400 W, centered; 20 W at 1 mm off; an Ø8 lens as the alternative) | already in "For the other audits" |
| S (PR 653) | no overlap | | the system review has no mechanical finding. Two pass-ons: the board's PERMIT RESET button "is on no station" (its S4 and W7: a place on the station drawing), and "The enclosure must hold it passively" (rule LAS-13), which rests on the wall gauge (see "What depends on the unconfirmed wall thickness") |

### What the earlier reviews have, in the mechanical scope, that this audit didn't

| Item | Source | Its state | What this audit does with it |
|---|---|---|---|
| The relief and a blocked exhaust | A row GAS-23; PR 506 `wiring/GAS.md` section 3 | open, and made worse by the box change | **new finding M-22** (should-fix) |
| The piston rails' tilt over a build | A `README.md` item 9 and row STR-19: "The screw piston's rails may tilt the plate by most of a layer over a build." (20 to 25 µm across 112 mm over 15 mm for class C, 100 to 190 µm unclassed) | open: Jan 4 row A08 buys an unclassed pair, "2 x MGN12 rail, 150 mm", from a marketplace | **added to M-07, should-fix at the Jan 4 order:** buy a classed pair from a rail maker (A's "fit H-class rails or a tilt adjustment"), or give the drive's rail base a tilt adjustment; A's dial-indicator test settles it |
| The piston's back-drive | A row STR-18: the bed's ~22 N weight against an unpowered threshold of 25, 45 or 85 N, "so measure it and fit a brake only below 2x the weight" | open | added to M-07 as a check for the drive's design (later) |
| Fans and pump against the frame's modes | A `recompute/R06-stiffness-requirement/result.md`: "build the T-slot frame as drawn only if fans and pump stay off the frame and bench"; PR 562's 15 % rule | open | **added to M-14.** No frame frequency from 24.4 to 38.3 Hz is 15 % clear of both the pump's 28.75 Hz and the fans' 33.3 Hz, so neither the frame as drawn (about 21 and 26 Hz) nor the diagonals (31.6 Hz) meet that rule. It is met by where the chiller and fans stand, not by the frame: the chiller isn't bought yet, so plan it on the floor beside the bench, on hoses, and soft-mount the fans |
| The T3 hopper's capacity | A `README.md` item 7 and row POW-11 (198 g needed, about 175 g to the brim) | open: PR 511 makes only the Ø40's hopper taller | for the powder audit. One mechanical number for it: MK-28's rim is at z 95 above the powder plane and the cover-slide holder's underside at z 125.5, so the T3 hopper's walls have about 25 mm of room (`ft1_parts.json`, rebuilt model); at 30 x 57 mm inside, 10 to 15 mm more wall covers A's shortfall. MK-28's walls are on the Jan 4 outside-pieces list |
| The hopper's lips | A row POW-06 | open | folded into M-19 (above) |
| MK-05 discs: the uploaded STEP is Ø39.60 with plain holes, the drawing Ø39.80 with countersinks and a blasted top | RD L633 to 700 (verdict "change") | RD exported a corrected STEP; whether it reached Xometry isn't recorded | later for the fit (RD: the heater plate guides it, "the substrate only has to stay inside it"; about an hour of countersinking); the blast is for the optics audit |
| B's swaps of the 80/20 cart (S1: eight base 30-2565 supports dropped) | B `results/structure/README.md` | not applied | tested by B on the g4b frame only: re-check on the frame that is ordered before taking it (M-14) |

### Earlier conclusions this audit thinks are wrong

1. **A and B: the frame "as drawn" is at 33 to 34 Hz.** All 25 stored runs, and both reviews, are variant g4b
   (`front_lower_back_g4b`, with two portal diagonals). `cad/ft_model.py` line 162 builds g3, and the Jan 4 list has
   no diagonal. This audit's beam model, which reproduces 33.7 Hz under the repo's assumptions, puts g3 at about 21
   and 26 Hz on the bench (±4 Hz) (M-14). The number for the frame that is ordered is the tap test's.
2. **B: "Add a 1° tilt shim under the scan head" (about $50).** The head hangs from the face of MK-09a, and the
   tilt turns in that face's plane. A wedge between head and plate turns the head about an axis lying in the face,
   so it can't make that rotation at all. The tilt has to be in MK-09a's hole pattern (M-17). RD L539 calls the
   shim the wrong case for another reason: it leaves the lens axis 6 mm nearer the plate and returns 3.0 W.
3. **B's F1: halve the screws on "low-load joints".** Its list includes the lid interlock switch's two M4 (row
   B0438, two to one), the sealed port blocks' twelve nuts (B0461, to six), MK-22a's four M4 into the input stack
   (B0488, to two) and the dump stand's one M6 (B0330, to half). A safety switch on one screw can turn and miss its
   key, and Omron mounts the D4NS with two M4. A sealed block on half its screws loses its seal, and MK-22a carries
   the head's input mirror block. Keep them all. Not applied: the Jan 4 list still has the full counts.
4. **RD: the dump's target "at z −17 or lower".** Below the reach of a 114.3 mm dump standing on the deck (O-7).
   The same spacing went into the design README's section 3.2, item 4.
5. **RD: the bought MK-02b's Ø88 bore is the T3 blanks' limit, −0.84 mm (L457); B: the window's 90 mm aperture
   is short.** Both used window heights 15.7 mm below the model's. At the model's heights they clear by 1.9 and
   2.8 mm, and the unmade cover-slide holder is the limit (O-6).

**This audit's own cold conclusions that the comparison corrected:** O-6's margin (1.5 to 2.5 mm with one pivot;
+0.3 to +0.8 mm with two); M-15's "B0024 has no part number" (the row is marked to drop); M-12's "say where it
connects" (PR 506 does, M-22); M-04's "not drawn as a made piece" (PR 506 draws a slotted bracket for the
Saginaw); the sealing table's unsealed lid-switch screws (PR 506 seals them with closed-end rivet nuts).
The sweep of the other PRs and a re-measure of the lid's skirt corrected three more: F-05's "not drawn" (PR 506
draws a mount, which doesn't work: M-23); M-02's window error (15 to 23 mm, depending on which edge of the skirt
the datum is taken from, not "about 15"); and M-04's growth in the key bracket's reach (about 16 mm, not 10).

### Numbers that differ

| What | This audit | Earlier review | Why |
|---|---|---|---|
| First head-to-bed mode on the bench | about 21 and 26 Hz (g3, as drawn and ordered) | A 33.7 and 33.2 Hz; B 33.3 Hz | g4b against g3 (above) |
| The same g4b frame at 10.37 kg | 21.3 (share 0.45) and 31.6 Hz | 24.5 (share 0.36) and 33.2 Hz (`analysis/out/fea/fixturing.md` line 253) | a beam model against the solid model; partly a bench-top mode crossing A's 0.5 share line. Agreement within the beam model's ±4 Hz |
| Window stack heights | the model's: lid bore z 163.8 to 165.7, window 167.7 to 172.7 | RD and `shop/duck/`: z 148.1 to 150.0 and 152.0 to 157.0 | RD's from `process/out/ft1t3-optics.md`, older than commit 489e21c0 (Dec 10) |
| Margin at the Ø92 holder, T3 blanks | +0.3 to +0.8 mm at k2 0.60 (after the comparison) | RD +0.33 mm at 0.60, −0.40 at 0.58 | now the same method; RD's own trace is the lower figure |
| Return into the fiber's core, level and at 1° | 4.65 and 1.3 W (the design README's, V-coated slide) | B 4.1 and 1.1 W, 0.89 W with the wedge (uncoated slide, as bought) | different slides; for the optics audit |
| Box mass in the frame models | the Wiegmann alone 10.7 kg (24 lb), about 22 kg dressed | A and B: "box 15" kg | the Saginaw's figure |
| Deck | 9.53 ±0.43 mm rolled, as the order's file buys it | A: 10 mm (the drawing's faced plate) | M-18 |
| Lid seal and lift | a poured polyurethane bead on a 6 mm land; 0.02 mm of sag between clamps at +50 mbar | A: a silicone sponge gasket on an 8 mm land; PR 506: corners lift at +22 mbar | the Saginaw's door |

No torque, screw length, fit or clearance in this audit is contradicted: no earlier review has any.

## For the other audits

Things seen on the way that belong to another of the eight audits. None is rated here.

**Laser safety**
- The walls' and lid's burn-through time under a stalled beam goes with the wall gauge (1.9 against 1.5 mm).
- The lid interlock: its switch lands on a clamp bracket and its key bracket is drawn for the other box (M-04).
  Omron's sheet wants the key within ±1 mm of the key hole and a separate stop so the key never bottoms in the
  switch; the lid closes on a foam gasket whose squeeze sets the key's depth, so the bracket needs slots.
- The beam tube's interlock: the model draws one switch on the +x side of the collar, which sees only the +x
  half-shell (F-05). PR 506 draws two, one per half, on a bracket under the collar, and PR 500's beam-tube safety
  function rests on that bracket (`install/safety-pl.md` line 94); it can't be hung where drawn, and fitted there
  it stops the lid at 8 to 16° (M-23).
- Nothing stops the lid short of the scan head (M-13).
- The window's reflection of a beam parked at galvo zero goes back onto the mirrors at any tilt up to 1.5°, and
  the uncoated cover slide returns up to 27 W into the lens and head over the near half of the plate (helper's
  ray sums, `optics-fit/ghosts.py`; the lens's own elements are not modeled).
- A tilted head leaves a 1.7 to 2.5 mm wedge-shaped gap at the beam tube's top unless MK-10c is redrawn.
- The piston drive's motor and screw can push about 0.7 kN: a pinch point between the rod clamp and the port
  plate, under the bench.

**Optics and process**
- The lens is a 20 mm-beam design on a 25 mm head, 4.4 mm closer to the second mirror than its sheet asks (M-16).
- SCANLAB's sheets say the hurrySCAN 25's two axes have different maximum scan angles (typically 0.52 and
  0.80 rad in all) and that "the maximum image field is ellipse-shaped". `process/README.md` checks the T3 blanks
  axis by axis (0.204 and 0.240 rad against 0.26 and 0.40) and finds 14 mm to spare on the tighter axis. Against
  the ellipse (half-axes 66.1 and 101.8 mm at f 254.4) the blanks' far corners are at 0.989 of its radius: the
  lens axis can be 0.9 mm off in x, or 1.9 mm further from the blanks in y, before a corner is outside
  (`stacks/field_margin.py`). Which limit holds for a 5 mm beam in a 25 mm head is a bench question. Commissioning
  check 1 (PR 508, c7437d4) drives the guide spot only to the Ø62.1 and Ø39.8 circles, passes a lens axis within
  ±2 mm of (0, -30) and says "carry on" up to 5 mm. In S1, drive the spot to the T3 blanks' four corners before
  the T3 bed is made. If the ellipse holds, set the head within ±0.5 mm in x: MK-09d slides along the cross-beams
  for that; nothing adjusts y but screw clearance.
- `ftctl`'s `Scan.field_angle_rad = 0.35` (PR 294, 556, 510 and 653 alike) is the hurrySCAN 20's typical angle in
  SCANLAB's 2003 brochure; the same table gives the 25 ±0.26 and ±0.40 rad. Confirm this head's bits per radian
  from its correction file or manual before K is trusted.
- The cover-slide holder's Ø92 opening clips the T3 plate's corners if the lens's pivot is higher than the
  repo's 394 mm (O-6). LINOS's sheet gives no pivot height.
- The Dec 18 review (line 613) asked for the model's aperture check to give each mirror its own pivot
  (k1 = k2 − 29.88/F in `ft_model.beam_rect`) "by Jan 11". At 499a3a4 the model still uses one pivot. That
  review's rule at the model's heights is in `optics-fit/levels_check.py`: the bought window flange MK-02b
  clears the T3 blanks by 1.9 mm at k2 0.60 (the review's −0.8 mm came from window heights 15.7 mm lower than
  the model has had since Dec 10), and the holder's lower lip is the tightest opening (O-6).
- The dump's diverging lens is Ø6 with a 5.4 mm clear aperture. The Dec 18 review (lines 1174 to 1180) puts
  3.8 W on its rim at 400 W if the collimated beam is 7.5 mm and centered, and 20 W at 1 mm off. The lens
  plate proposed for the window seat (O-7) needs a way to center the lens on the parked beam, or the larger
  lens that review lists as the alternative.
- The scan head's water push-ins are 6 or 8 mm, to be measured on the head (Dec 18 review, line 842). The
  Jan 4 list leaves the tubing and fittings to be chosen, so nothing is wrong yet.
- The Kentek's 150 W/cm²: peak or average, on the beam's cross-section or on the cone's surface? The answer
  decides whether the cover-slide holder can stay in for the power steps (O-7).
- The plate zero is set cold; hot it is off by -0.02 to +0.18 mm (stacks table). The plate's level is not
  adjustable (M-10).
- The used head's input turret holds a focusing lens of unknown function (the model's own label).
- The model moves the used head's own input stack (base plate, turret, mirror block) 12 mm out, onto MK-09a's
  outer face (`ft_model.py` lines 1160 to 1167), so the plate sits between the head and the optics that were
  aligned to it, and their alignment then rests on MK-09a's holes, which are not drawn (M-05).
- The used recoater stage (X-LSM150A) has no encoder and tops out at 26 mm/s.

**Gas**
- The three Brennan bulkhead unions and the thermocouple's union seat metal to metal on the wall, with no
  sealing washer or O-ring on the list.
- The M20 gland closes on ten loose PTFE wires: an estimated 2 to 10 L/min at +10 mbar unless the bundle is
  potted or sleeved.
- The vent valve, the purge diffuser and the passive relief are on the Jan 4 list with no hole in any program
  and no place in the model (M-12). PR 506 places the vent and a pallet relief on the door's top; on the
  Wiegmann's lid the relief has to move about 14 mm (M-22). PR 506's relief window (shut while lasing, open under
  +20 mbar because the Saginaw door's corners lifted at +22) no longer has that upper limit, and the relief is now
  the box's only vent. The Jan 4 list still buys row B0101 (a valve or bubbler), which PR 506 replaces.
- The lid switch's two M4 screws: PR 506 seals them with closed-end rivet nuts; PR 504's program drills Ø4.5,
  too small for them.
- PR 506's box pressure tap for the Magnehelic (W14: a 1/8 NPT bulkhead high on the back wall) is in no program,
  drawing or model (M-12). PR 506's leak-down test (`wiring/GAS.md` line 244) starts "Door shut and latched, both
  toggle clamps on": the Saginaw's door; the Wiegmann has four screw clamps and the toggle clamps aren't needed
  (M-08).
- The lid seals on the maker's poured-in-place polyurethane foam bead: a wash-down seal (NEMA 4X), with no
  leak rate given. What it leaks, and what the foam gives off into a low-oxygen box with a 200 °C bed, is not
  in the repo.

**Wiring and controls**
- `ftctl`'s S2 field is still sized for the EKSMA dump's mouth (README line 757).
- `ftctl` has only a Zaber backend for the piston; the drive being bought is a closed-loop stepper (M-07).
- The recoater's cable hole (back wall, x -125.4, z 40) has no gland drawn or listed for it (M-12).
- The Kentek's two ports are 1/4 in. BSPP with push-ins for 10 mm tube (the maker's drawing). The elbows the
  dump's layout needs (O-7) have to be BSPP; the README's NPT push-ins are for the hose side.
- PR 506's two 67L075 thermal switches on the window ring (`wiring/drawings/ts-window-ring.dxf`) "lie flat on the
  ring's annulus outside the retaining flange", but the ring MK-02a and the flange MK-02b are both Ø120
  (`ft_model.py`), so there is no annulus. On the flange's top, at PR 506's (±46.8, -27.0) from the ring's
  center, each sits in its half-shell's way out: the +x half's wall reaches the tap after 5.4 mm of its slide
  (lead run's arithmetic). MK-02a and MK-02b go on the Jan 4 order without the taps. Put the switches on the
  flange's or the ring's outside face instead, or on the lid beside the ring.
- PR 506's stack-light plate (`stack-light-plate.dxf`) takes an M12 x 20 into the back-right post's core,
  "tapped M12 x 1.75, 25 deep"; the Jan 4 list taps only the front posts (row B0024, now done at BYU), and
  its plate (row B0429) has a Ø6.6 hole "for the screw into the post". One of the two documents has to change.

**Build modules and motion (PR 562, PR 484)**
- If the BYU-built recoater of PR 484 is used, it adds two holes in the box's left wall (Ø40 and Ø12) and ten
  M5 holes in the deck (Dec 18 review, lines 749 to 757). Neither is in the box programs or in MK-01 (M-02,
  M-03). PR 484 numbers its pieces MK-40 to MK-49, and PR 562 uses MK-40 and MK-41 for other pieces.
- The round-3 fab review (`fab/review-r3.md`, Nov 28, on the earlier programs) left two items open that it
  rated fine in aluminum: ramp entries into pockets and profiles, and the work-holding recorded per plate. This
  audit did not re-test either on PR 504's programs.
- From the helper's sweep, not re-checked by the lead run (all later): PR 500's (7fdcf98) planned welded pedestal
  under the bench (`install/bench-stiffness.md`) has no opening for PR 562's 141 x 117 mm drive cut-out or for
  the motor 157 mm under the bench top, and its FE rows labeled "T-slot as drawn" use the g4b variant, as M-14
  describes; PR 511's (cc3a034) hopper walls rise to z 60 with no slot for the blade's height (M-19), and its
  `process/out/hopper_rim_checks.md` is not committed, so the taller walls' clearances are unchecked there.

**Fasteners and procedures**
- Loctite 243 is rated to 180 °C and the bed runs at 200 °C; the torque table assumes dry threads while the
  list buys anti-seize (F-06, F-07).
- P-07d's level check has no remedy step (M-10). No procedure covers mechanical assembly.
- A hand-polish step at 1,500 rpm sits inside a CNC program (programs P-18): shop safety.
- PR 505 (59cf1d8) opens the Saginaw's door in its hopper-fill, service and alignment steps ("undo the two
  quarter-turn latches ... It swings free to 25°", 07a step 3, 07e step 1, 06a step 7): the Wiegmann has four
  screw clamps and its first contact is at 23.5° (M-13). PR 505's row A7 (`06d-alignment.md`) fires S2's first
  emission into the dump "on its stand (MK-31)", which is the EKSMA's stand, and PR 508's power check
  (`commissioning/README.md` line 172) still names the EKSMA. The dump bought is the Kentek, whose stand and
  lens holder are not drawn (O-7).

**The repo itself**
- `shop/out/cnc-compare.md`, `shop/out/jan4.csv` and a comment in `cad/vendor/laser-optics/lo_parts.py` carry a
  vendor quote number, a marketplace listing number and prices paid. They are already public; whoever combines
  the audits may want them out.
- `budget-35k/README.md` and `shop/out/cnc-compare.md` still give the old need dates (S2 Jan 6, FT-1 Jan 11);
  the Jan 4 list has S2 on Jan 22 and FT-1's parts on Jan 28.

## What could not be checked

- The real box: wall gauge, the feet's thickness and whether they are welded, whether the hinge pin pulls,
  the lid's flatness and its offsets on the tub (the maker gives them as reference dimensions).
- The real head: its entrance-face threads and their depth, what the input stack's base plate covers, the
  objective seat, the second mirror's size and travel.
- The collimator's diameter and front face; the fiber's length.
- The used Zaber stage itself. Its body matches the model's on Zaber's current drawings and STEP files (found
  fine, above), but an older unit can differ from today's drawing: check the ten slot pairs and the carriage's
  taps against DWG 3428 when it is unpacked.
- Joint stiffness and damping of the 80/20 frame (the frame numbers are a beam model with a range of joint
  stiffness; a tap test settles it).
- The shop's real tool holders, jaws and stock sizes behind the programs.
- The Wiegmann's lid swing and the deck's path in were tested on the maker's STEP, not the delivered box.
- Reflection paths through the f-theta lens's own elements.
- The laser-cut files of the bent and stacked pieces (hopper walls, cord clamps, cups, nozzles, the stage
  shield): compared by size only, not hole by hole (`flat-dxf/dxf_vs_fab.json`).
- The carts themselves at OSH Cut and SendCutSend (which file and thickness each one holds).
- Whether each pattern sits in the right place on pieces drawn in their own frames (the beam tube, the hopper
  and its bracket, the dump's parts, the cube variant). The fab pack has no check that mating pieces meet;
  `fasteners/mates.py` covers only the 12 pieces drawn in the machine's frame, and MK-09c was found by hand.
