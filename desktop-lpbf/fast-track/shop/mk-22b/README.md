# MK-22b collimator adapter: shop folder

The first FT-1 part 117 EB cuts. Michael Keyes (`keyesmic000`) programs it in Mastercam 2026 from the STEP and the
drawing here. **He looks the drawing over before anything is cut** (Sterling's ask, Dec 29). The G-code elsewhere in
the repo is not to be used: PR 504's Haas posts are the old piece, and `fab/gcode/`'s is only the fab model's time
estimate (see [Older files](#older-files-not-this-piece)). What comes after this part is in
[`../cut-order.md`](../cut-order.md).

**Redrawn Dec 29.** As Sterling asked on PR 294: a plain round sleeve, one straight saw cut across both walls, and a
bought two-piece clamp collar. The side boss, the cross-drilled M4 clamp screw and setup C are gone. That leaves two
mill setups and one saw cut. The 84 mm flange, the Ø18 beam hole, and the bore and M4 holes as blanks are unchanged.

**State, Dec 30: two dimensions are still blanks, and one tool is missing.** Setup A can be cut now, from the shop's
own sheet (below). The bore's finish pass and holes A wait for the two numbers, and the bore's finish needs a tool the
DM-1 doesn't have standing ([Tools](#tools-on-the-dm-1)). The Dec 30 recheck is
[`recheck-dec30.md`](recheck-dec30.md).

| File | What it is |
|---|---|
| [`MK-22b.pdf`](MK-22b.pdf) | The drawing: one letter page at 1:1, with Blank A and Blank B marked in yellow and the collar drawn in phantom |
| [`MK-22b.step`](MK-22b.step) | The finished piece, saw cut included: 84 x 84 x 36 mm, 169 g. Its bore (Ø27.04) and holes A (70.00 apart) are placeholders until the blanks are filled. Since Dec 30 each toleranced size is drawn at the middle of its band (sleeve 34.96, bore Blank A + 0.04, holes A 4.70), so a program cut to the model lands in tolerance; the drawing still governs |
| [`mk22b.py`](mk22b.py) | Makes both, plus `checks.json` |
| [`sleeve_fea.py`](sleeve_fea.py), [`fea.json`](fea.json) | CalculiX model of the sawn sleeve under the collar, which sets the screw torque |
| [`checks.json`](checks.json) | The numbers behind this page |
| [`independent-check.md`](independent-check.md) | A second reviewer's check of the redraw (Dec 29), and what was done with each item. It found the FEA's axial restraint, which had set the torque too high |

Part frame, as on the drawing: z 0 is the face on the input plate (datum A), the sleeve points up, and the bore is
the z axis. x runs along the input stack, away from the scan head. The saw cut lies in the plane y = 0.

## The two blanks

| | Measuring sheet row | What is measured | With | What it sets |
|---|---|---|---|---|
| **Blank A** | L8 | The collimator barrel's diameter where MK-22b clamps it, at three places. Use the largest | micrometer, **0.01 mm** | The bore: A + 0.03 mm, +0.02/0. Also the collar torque |
| **Blank B** | H1 | The input plate's four M4 holes, center to center across the port: along x, along y, and the thread's depth | calipers, 0.05 mm | Holes A's spacing each way; the screws' length |

The sheet is [`measuring-sheet.md`](../../audit-dec26/fixes/measuring-sheet.md). When the numbers come, edit
**lines 19 and 20 of `mk22b.py`**, for example:

```python
BLANK_A = 27.38
BLANK_B = (70.10, 69.90, 7.0)
```

Then run `python3 mk22b.py` in this folder (first, once: `python3 -m pip install cadquery matplotlib`). It rewrites
the drawing, the STEP and `checks.json`. It reads the STEP back for its outline, its height, the sleeve, the bore, the
Ø18, holes A, the flat faces at z 0, 3 (the lip), 8 (the flange's top), 10 (the cut's end) and 36, and the kerf's two
faces, and checks that the cut leaves two fingers above z 10 and one ring below. It stops if a number is outside what the part can take (A outside
25.6 to 29.5 mm, a spacing outside 66 to 74 mm). Either blank can be filled before the other.

## Stock

- 6061-T6511 square bar, 3-1/2 in. (88.9 mm), sawn **1-5/8 in. (41.3 mm)** long, at least 39.5 mm at its shortest
  point, as the shop's setup A sheet has it (Dec 29). That leaves 2.45 mm a side over the flange. Setup A takes
  0.108 in. (2.74 mm) off the plate end and setup B about 2.5 mm off the sleeve end. A 6061 block that cleans up to
  86 x 86 x 39.5 mm also works. (This page said 40 mm until Dec 30; the shop lengthened it when its Z0 moved to the
  raw top.)
- The Jan 4 list buys **4 in.** of this bar (line L042, raised from 2 in. by audit 2, P-19). That is two 41.3 mm
  blanks and about 19 mm for the saw and squaring, so there is a second try at a bore cut to a measured fit.
- The collar is on the Jan 4 list too (Motion). It isn't needed to cut the part, only to fit it.

## Setups

Every work zero below is on a surface that exists, and can be probed with T19 (the DM-1's work probe), before the
first cut of its setup. Until Dec 30 setup A here put Z0 on the faced top (datum A), which isn't there until the face
is cut; Michael caught that on the shop's Mastercam setup on Dec 29, and the shop rebuilt it on the raw top.

**A. Plate face up.** The shop's own sheet is the program for this setup:
[`from-shop/MK-22b/MK-22b-setup-A.md`](https://github.com/vertical-cloud-lab/shop-exchange/blob/main/from-shop/MK-22b/MK-22b-setup-A.md)
in shop-exchange (rebuilt Dec 29, Z0 on the raw top). It was checked against this drawing on Dec 30; it agrees, with
three notes (below the list).
- Hold: left vise, the bar on 7/8 in. parallels, jaws on the bar's sides, about 19 mm standing above them. Mark the
  side against the fixed jaw.
- Zero: X0 Y0 on the bar's center, probed on its four sides. **Z0 on the raw top**, probed in the middle and near the
  four corners; use the lowest reading. Datum A is cut 0.108 in. (2.74 mm) below it.
- Cut, with the DM-1's standing tools: T15 (2 in. face mill) faces 0.108 in. (two 0.050 roughs, 0.008 finish), flat
  within 0.02. T6 (1/2 in. bull nose) roughs the outline about 10.6 below A. T7 (3/8 in. square end mill) helixes the
  Ø18 beam hole to 5.0 below A (2.0 past the lip, inside the bore's diameter, which note 6 allows) and finishes the
  84.0 x 84.0 outline with its R4 corners. T13 (chamfer mill) breaks the edges 0.2 to 0.5.
- Holes A, once Blank B is in (the shop's sheet suggests adding them here, on the same zero): T5 spot drill, then
  T1 (3/16 in., 4.76 mm; the drawing allows Ø4.5 to 4.9) about 12 deep from A, or helix them with T9. They come
  through when setup B clears the stock.
- Before unclamping: 84.0 **±0.1** both ways (setup B grips and probes on these edges) and the face cleaned up all over.
- Notes on the shop's sheet: it checks the outline to ±0.2 and the Ø18 to ±0.1, and calls the bore 27.1 mm; this
  drawing has 84.0 ±0.1, Ø18 to ISO 2768-m (±0.2), and the bore at Blank A + 0.03. Its 1-5/8 in. bar is this page's
  stock now.

**B. Sleeve end up.**
- Hold: flip it. Datum A goes down on parallels, jaws on the flange's edges. There is only 8 mm of edge, and the raw
  bar above it overhangs the jaws by 2.45 mm a side until it is cut away. Keep the jaw tops below the flange's upper
  face: soft jaws with a 7 mm step, or parallels that leave 6 to 7 mm in the jaws (1-1/2 in. parallels leave 6 mm,
  by the shop's issue). Take light radial cuts. If holes A are drilled in this setup, keep the parallels (or the
  jaws' step) within 4.75 mm of the flange's edge, so the drill comes out over air: each hole's outer edge is 4.75 mm
  in from the edge.
- Zero, Z: **Z0 on datum A**: probe the top of a parallel where it stands out past the part (or the soft jaws' step).
  Every depth on the drawing is from A.
- Zero, X and Y, in two steps. **The 84 mm edges can't be probed at first**: the raw bar above them overhangs by
  2.45 mm a side, right where the stylus would have to come down. So:
  1. Probe the raw bar's four sides above the jaws (the same faces setup A centered on) for a first X0 Y0, and face.
  2. Rough the bar away around the sleeve down to about z 9 (1 mm above the flange's top).
  3. Probe the 84 mm edges in the band that opens between z 9 and the jaw tops, and reset X0 Y0 to their center
     before any finishing pass. Holes A and the outline were cut on setup A's center, so this keeps them on the bore
     within 0.1. (If that band is too narrow to probe, indicate the edge with a test indicator instead.)
- Cut: T15 faces to 36.0. T6 roughs around the sleeve, finishes the flange's top (z 8.0) and the Ø35.00
  −0.02/−0.06 sleeve, the collar's seat (T6's 1.25 in. of flute covers the 28 mm wall in one pass; its R1.5 corner
  leaves a fillet at the sleeve's base, which note 3 allows up to R1.6). T6 roughs the bore by helix to Ø25.0 or
  less, down to about 3.2 above A, leaving the lip's face for the finish pass. **Stop**
  ([below](#the-stop-before-the-bore-audit-2-o-8)). Finish the bore to the lip, with its corner R0.2 max, and keep
  the lip's face clean, since it sets the collimator's angle: **this needs a tool the DM-1 doesn't have standing**
  ([Tools](#tools-on-the-dm-1)). T13 breaks the bore's top edge 0.3 to 0.5 and the sleeve's 0.2 to 0.5. Drill holes A
  to Blank B if setup A didn't (T5, then T1).
- Before unclamping, measure the bore's diameter at the top, the middle and near the lip, with a bore gauge or a
  three-point internal micrometer (a telescoping gauge is marginal for a 0.02 band). Check the depth (33.0, for
  reference), 36.0, 8.0 and the sleeve's diameter. Once the part is out, the bore can't be picked up as truly again.

**Saw cut, last.**
- One straight cut in the plane y = 0, through both walls, from the open end down to **10.0 above datum A (+0.5/0)**,
  which is 2 mm above the flange.
- Scribe the line first. On the vertical bandsaw, stand the part on an x edge of the flange (a face at x = ±42), so
  the plane y = 0 is vertical, with the sleeve's axis horizontal along the feed and the cut line on the blade. Clamp it to an angle plate or in a vise on the saw table, and set a stop block so the blade
  stops at 10.0. Kerf: whatever the blade cuts, 1.0 to 1.6 mm. Check that the blade stays clear of the flange.
- Deburr the cut's faces and the bore by hand, and blow out the chips. Nothing may stand proud inside the bore.
- **Measure the bore again** across the cut (along y) and along it (along x), at the top and about 12 mm above A.
  Sawing a bored sleeve into two fingers can let them spring. Write the four numbers down. If any is under the
  barrel (Blank A), or more than 0.05 over it, stop and ask before the collimator goes in: the torque is worked out for
  at most 0.05 over. Also check that the collar still slides over the sleeve's end by hand: if the fingers sprang
  open, it won't.

There is no setup C, so audit 2's holder rule P-04 no longer applies.

## Tools on the DM-1

From the shop's tool list (`to-shop/shop-info/cnc-tool-numbers.md`, copied from its sheet Dec 29) and its Mastercam
library export (`from-shop/MK-22b/HAAS-DM-1-TOOLING.csv`), both in shop-exchange. "Reach" is the library's shoulder
length; the real stick-outs aren't measured yet.

| Operation | Tool | Ø | Flute / reach | Corner | Fits? |
|---|---|---|---|---|---|
| Probe X0 Y0 and Z0, both setups | T19 work probe | | | | Yes |
| Face, both ends | T15 2 in. face mill | 50.8 (body 60) | 13.3 | | Yes |
| Outline, rough; sleeve and flange top; bore rough to Ø25 | T6 1/2 in. bull nose, 3 flutes | 12.7 | 31.8 / 38.1 | R1.52 (0.06 in.) | Yes. Bore rough only: its corner is too big for the lip |
| Ø18 beam hole (helix), outline finish | T7 3/8 in. square, 3 flutes | 9.53 | 25.4 / 31.8 | sharp | Yes |
| Edge breaks | T13 1/4 in. 90° chamfer mill | 6.35 | 19.1 | | Yes |
| Holes A | T5 spot drill, T1 3/16 in. drill (or T9 1/8 in. end mill, helix) | 4.76 | | | Yes, with the drawing's Ø4.5 +0.4/0 (there is no 4.5 mm drill) |
| **Bore finish, 33.0 deep, corner R0.2 max at the lip, Ø +0.02/0** | none | | | | **No standing tool does it** |

Why none: T6 reaches 38.1 but leaves R1.52 in the corner, so the collimator's front edge would land on the fillet,
not the lip. T7 reaches 31.8 (by its shoulder), 1.25 short of 33.0, and at the library's 1.3 in. stick-out (33.0) its
holder would meet the sleeve's end. T8, T9 and T14 are shorter still (T14, the 1 in. indexable, reaches 14.7).
There is no boring head and no reamer (a reamer would be a special anyway, since the size is Blank A + 0.03).
Michael picks one before the finish pass:

1. A fine-adjust boring head from the shop's crib, if there is one, with a bar for a Ø27 bore 33 deep and an insert
   with a nose radius of 0.2 or less. The usual way to hold +0.02/0.
2. Buy a 1/2 in. square end mill with at least 1-1/2 in. of flute (a 3-flute carbide for aluminum), or a 3/8 in. one
   necked to reach 1-1/2 in. DM-1 slots T16 to T18 are open. Interpolate the bore with spring passes and measure it
   at three heights before the last pass: holding a 0.02 band over 33 mm this way is his call.
3. Only if row L8 shows the collimator's front edge is chamfered at least 1.6 mm, or that it seats on a smaller cap:
   the lab could relax the corner to R1.6 so T6 finishes it. That is a drawing change; don't assume it.

## The stop before the bore (audit 2, O-8)

1. Rough the bore no larger than **Ø25.0**. By the photo, the barrel is at least 25.6 mm.
2. **Program stop here.** Go on only with a drawing that shows a number at Blank A.
3. Finish to **row L8's largest reading + 0.03 mm, tolerance +0.02/0**, with the finishing tool Michael picks
   ([Tools](#tools-on-the-dm-1): a boring head, or a long square end mill): cut 0.2 mm under, measure, then take the
   last pass.
4. Measure it before unclamping.

**Why the fit changed.** The collimator must slide in by hand and rest on the lip. It can't come to the shop
because it is fixed to the laser's fiber, so the bore is made to the number and never pressed. The old drawing's
+0.10 (+0.05/0) was set for an M4 across a 1.5 mm slit. A collar closing a sleeve sawn into two fingers is much
stiffer. [`sleeve_fea.py`](sleeve_fea.py) gives about 51 kN of squeeze per millimeter a finger closes, mid-band, on a
27.0 barrel. With the old fit, the collar would need 1.9 to 2.8 kN per finger just to reach the barrel, with 108 to
161 MPa in the finger's body (the limit set here is 140), before it gripped at all. At +0.03 (+0.02/0), a sliding fit
like H7/f7 and the low end of what audit 2's optics helper suggested, that falls to 0.56 to 0.94 kN. It needs a 0.01 mm
micrometer on the barrel (row L8 now says so) and a finishing tool for the bore that the DM-1 doesn't have standing
([Tools](#tools-on-the-dm-1)).

If the collimator won't go in by hand, don't force it. Open the bore 0.01 mm at a time: indicate the bore true
again, or lap it by hand.

## The collar and its torque

| | |
|---|---|
| Collar | **Climax Metal Products GM2C-35-B**: steel, black oxide, two-piece, 35 mm bore, 57 mm OD, 15 mm wide, two M6 x 16 socket head screws supplied (the maker's equal of Ruland's MSP-35-F). Read live at Motion on Dec 29: in stock, about $25 |
| Where | Its split on the saw cut, its top face flush with the sleeve's end (z 21 to 36) |
| Clearance | 3.0 mm radially and 9 mm axially from the M4 heads on the Ø70 circle. A 3 mm hex key straight down onto an M4 head clears it by 4.8 mm. The collar's 5 mm key comes in from the side, about 18 mm above the flange |
| Torque | **Set 1.00 N·m, never over 1.25, for a barrel of 25.8 mm or more; set 1.25, never over 1.50, under 25.8.** Re-derived Dec 30 by a model of its own ([`recheck-dec30-torque.md`](recheck-dec30-torque.md)), which allows for a dry screw and the tool's ±6 %. It doesn't wait on Blank A, and `mk22b.py` prints it on the drawing (note 8) |
| Never | **Never tighten the collar on an empty sleeve.** The collimator goes in first. With it in, the finger's body stays under 60 MPa at the never-over torque. Without it, at 29.5 mm, the body would reach about 180 MPa |
| Tool | A torque screwdriver whose range takes 1.00 to 1.50 N·m (an adjustable 0.8 to 5 N·m one does; a 0.3 to 1.2 N·m one doesn't reach 1.25), with a 5 mm hex bit. **No wider than 8 mm at the bit:** on the machine one collar screw (x −23.24) is 4 to 5 mm from MK-09's flange, so a torque screwdriver's body can't reach it ([`recheck-dec30.md`](recheck-dec30.md)). Set the torque with the head off the gantry, or use a slim bit on a torque handle. It isn't on the Jan 4 list, so check 117 EB first |

Each figure is much less than the collar's own seating torque, which is a figure for gripping a solid shaft (Climax
publishes no figure for the GM2C). Fitting it:

1. Screw MK-22b to the input plate with its four M4s, collar off.
2. Slip the collar over the sleeve, loose, with its split on the cut and its top flush with the sleeve's end.
3. Slide the collimator in until its front face sits on the lip. Hold it down there.
4. Bring the two screws up together in 0.25 N·m steps to the set torque. Check that the collar's two split gaps
   match within 0.1 mm.
5. Check the grip: pull the barrel lightly along its axis and try to turn it with two fingers (about 1 kg; never
   on the fiber or its boot). It must not move. If it does, stop and measure the bore again: don't add torque.
6. Clamp the fiber cable to the frame within 300 mm of the collimator.

**What the Dec 30 check says** ([`recheck-dec30-torque.md`](recheck-dec30-torque.md); `recheck/fe_model.py`,
scikit-fem, 27-node hexes, a quarter of the piece; the collar half a rigid body that can move toward the axis and
rock; the barrel a rigid cylinder; both contacts solved in the model, frictionless):

- **The torques it replaces** (from `fea.json`, Dec 30 morning): set 1.00 / 1.00 / 0.75 N·m and never over
  1.50 / 1.25 / 1.00 at a barrel of 25.6 / 27.0 / 29.5 mm. They are right at 27.0, and right everywhere with a screw
  at K = 0.20 exactly. They left nothing for a dry screw (K up to 0.25) or the tool's ±6 %. With both, the set
  torque holds only 323 N a finger at 25.6 and 320 N at 29.5, under the 333 N the snag needs. Hence 1.25 under
  25.8 mm and 1.00 at the large end.
- **It closes and holds.** The loosest bore (0.05 over the barrel) first touches at 0.31 to 0.45 N·m. At the set
  torque, with a dry screw and the tool 6 % low, each finger presses 401 to 555 N on the barrel (525 N at 25.6 on
  1.25 N·m); at K = 0.20, 552 to 892 N. 333 N per finger at a friction of 0.15 resists 100 N along the barrel and
  1.35 N·m of twist: twice a 50 N snag on the fiber cable. The clamp is on the barrel's front 33 mm, and nothing
  touches the fiber or its boot.
- **It doesn't overload the sleeve.** With the collimator in, the finger's body is at 42 to 60 MPa at the never-over
  torque with an oiled screw (K 0.15) and the tool 6 % high: a quarter of 6061-T6511's guaranteed yield (241 MPa,
  ASTM B221; 276 MPa is the typical value). At the root a second model reads up to 90 MPa. The model's
  sharp corner at the cut's end reads higher (60 to 115 MPa across all runs), a flag rather than a number in a
  linear model. On an empty sleeve, the body reaches 38 to 62 MPa per kN of squeeze (thin wall worst): 113 to
  182 MPa at the never-over torque, oiled. That is the reason for the "never" row.
- **It doesn't mark the barrel.** The contact on each finger is a patch about 35° wide on the crown, at the
  sleeve's top end. Its length depends on the bore: with the tightest bore (0.03 over) it runs from about z 23 to
  35.6, at a mean pressure of 9 MPa at the set torque and 16 to 17 MPa at the never-over torque, oiled. With the
  loosest (0.05 over) it is only 4 to 5 mm long at the set torque, at 25 to 34 MPa ([`fable-check.md`](fable-check.md)).
  Both are far under what dents bare or anodized aluminum or steel. A burr can mark it, so deburr the bore
  and the cut's faces and blow out the chips. IPG publishes no drawing, material or clamping limit for this
  collimator ([`../../cad/vendor/laser-optics/FIDELITY.md`](../../cad/vendor/laser-optics/FIDELITY.md), row L1).
- **It keeps it square to the plate.** The lip sets the angle: its face is cut with the bore and is parallel to A
  within 0.02. The two contact patches sit on ±y at the same height, so the clamp pushes the barrel toward the axis
  and does not tip it, as long as its face is held down on the lip while the screws come up. If the face did not
  sit, the bore's clearance alone would let the collimator lean at most 1.5 mrad, which moves the field 0.38 mm at
  f 254. The calibration grid takes that out.
- **Evenly between the fingers; along the band, from the top down.** The two fingers close by the same amount if the
  two screws come up together. The contact starts at the bore's top edge break and spreads down with torque and
  with a tighter bore. With the loosest bore it is not full-length at these torques. That is a question for the
  look-over below.
- **Two models, one answer at 27.0.** `sleeve_fea.py` ties the band's face to the rigid collar; this model lets it
  touch, so the finger here is softer (26 against 38 kN per mm at the top, on a 27.0 barrel) and its body stress
  per kN lower (44 against 58 MPa, empty sleeve). Both give set 1.00 and never over 1.25 at 27.0 on their own rules.
  The hand check (`recheck/hand_calc.py`, beam theory) agrees on the stress (39 to 53 MPa at 1.00 to 1.50 N·m) but
  takes the root as fixed, so it puts the finger at twice the stiffness and asks for more torque; it was used as a
  check on the size of the numbers, not to set them.
- **Checked again Dec 31** by a third model, written without reading the other two
  ([`fable-check.md`](fable-check.md)): the same forces within 2 %, and the same torques.
- **Corrected Dec 30, morning.** The first `sleeve_fea.py` run held the collar half still along the sleeve's axis,
  which nothing in the assembly does, and set 1.25 to 1.75 N·m (never over 1.5 to 2.5). That was caught then and is
  confirmed here: those torques were too high.

## For the look-over (Michael Keyes)

- The saw cut: is the bandsaw with a stop block the right way to make a 26 mm deep cut through both walls in 117 EB,
  or would you rather do it another way? It has to be one straight cut, stopping 2 mm above the flange.
- The bore at +0.03 (+0.02/0), and the sleeve at Ø35.00 −0.02/−0.06: are those comfortable on your machine?
- **The bore's finishing tool.** None of the DM-1's standing tools reaches 33.0 and leaves the R0.2 corner the lip
  needs ([Tools](#tools-on-the-dm-1)). Is there a boring head in the crib, or should the lab buy a 1/2 in. square end
  mill with 1-1/2 in. of flute?
- Setup B's X and Y: first on the raw bar's sides, then again on the 84 mm edges once the overhang is roughed off
  ([Setups](#setups)). Would you rather pick it up another way?
- Holes A with T1, the 3/16 in. drill: the drawing now allows Ø4.5 to 4.9 so it can.
- Holding setup B by the 8 mm flange edge.
- The grip starts at the top of the bore and spreads down, not even along the 15 mm band (above). It holds the
  collimator with a safety of at least 2 against a 50 N snag on the fiber. Is that acceptable, or would you rather
  lower the collar, or make the band longer?
- Anything on the drawing that would make you stop.

## Older files (not this piece)

Most of these show the boss-and-M4 design or the clamp block before it (each item says). Those are marked or listed
as superseded; don't cut from them.

- `../../fab/out/xometry/step/MK-22b-pr364.step`: the boss-and-M4 piece (PR 364).
- `../../fab/drawings/MK-22b.pdf` is not the old piece: it is a copy of this folder's drawing, the same file as
  `MK-22b.pdf` here on Dec 31. Use the one here; copy it again whenever `mk22b.py` is re-run.
- The Haas posts O12221 to O12223 on PR 504: the same old piece. On PR 504's sub-branch (PR 679, Dec 31) each now
  ends (M30) before any motion, and `haas_post.py` writes them that way.
- PR 498's fastener schedule had the old piece's M4 across the slit at 0.45 N·m (step S1-288a). Its sub-branch
  (PR 678, Dec 31) gives the collar's two M6 and the torque above.
- `../../fab/parts.py`'s MK-22b is this piece since Dec 31: the same solid as `MK-22b.step` except holes A, drawn at
  the 4.5 drill, and a bore 0.01 deeper (49 mm³ apart). What it feeds was re-run: `fab/out/` (pieces, hours, CAM,
  simulation, setup sheets), `fab/gcode/MK-22b_A.ngc` and `_B.ngc` (`_C` is gone), `bom-full/out/fab-*.csv`, and
  `shop/out/`'s routes, load and cnc-compare. Don't cut from that G-code: it is FreeCAD's program for the hours, and
  its bore goes straight to a placeholder Ø27.04 with no stop for Blank A. Still on the old piece: `bom-full`'s hole
  groups for holes B and C and its fifth M4 x 12 (they follow the Dec 17 assembly model, so they wait for a full
  bom-full pass), and `checks.json`'s `older_files.fab_parts_py`, until `mk22b.py` is next run.
- `../../flat/out/step-machined/MK-22b-OUTDATED.step` (renamed Dec 29 from `MK-22b.step`): the 80 x 67.5 x 25.4 mm clamp block from before PR 364. That folder's [README](../../flat/out/step-machined/README.md) lists which of its other files are out of date.
- `../../cad/vendor/laser-optics/lo_parts.py` `collimator_adapter()` (and `out/lo-collimator_adapter.step`):
  the assembly model's copy, redrawn to the sleeve and collar here (see that file).
