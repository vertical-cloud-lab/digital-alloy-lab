# MK-22b collimator adapter: shop folder

The first FT-1 part 117 EB cuts. Michael Keyes (`keyesmic000`) programs it in Mastercam 2026 from the STEP and the
drawing here. **He looks the drawing over before anything is cut** (Sterling's ask, Dec 29). The G-code elsewhere in
the repo is for the old piece and is not to be used (see [Older files](#older-files-not-this-piece)). What comes after
this part is in [`../cut-order.md`](../cut-order.md).

**Redrawn Dec 29.** As Sterling asked on PR 294: a plain round sleeve, one straight saw cut across both walls, and a
bought two-piece clamp collar. The side boss, the cross-drilled M4 clamp screw and setup C are gone. That leaves two
mill setups and one saw cut. The 84 mm flange, the Ø18 beam hole, and the bore and M4 holes as blanks are unchanged.

**State, Dec 29: two dimensions are still blanks.** Setup A can be cut now. The bore's finish pass and holes A
wait for the two numbers.

| File | What it is |
|---|---|
| [`MK-22b.pdf`](MK-22b.pdf) | The drawing: one letter page at 1:1, with Blank A and Blank B marked in yellow and the collar drawn in phantom |
| [`MK-22b.step`](MK-22b.step) | The finished piece, saw cut included: 84 x 84 x 36 mm, 169 g. Its bore (Ø27.03) and holes A (70.00 apart) are placeholders until the blanks are filled |
| [`mk22b.py`](mk22b.py) | Makes both, plus `checks.json` |
| [`sleeve_fea.py`](sleeve_fea.py), [`fea.json`](fea.json) | CalculiX model of the sawn sleeve under the collar, which sets the screw torque |
| [`checks.json`](checks.json) | The numbers behind this page |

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
the drawing, the STEP and `checks.json`, reads the STEP back against the drawing's numbers, and checks that the cut
leaves two fingers above z 10 and one ring below. It stops if a number is outside what the part can take (A outside
25.6 to 29.5 mm, a spacing outside 66 to 74 mm). Either blank can be filled before the other.

## Stock

- 6061-T6511 square bar, 3-1/2 in. (88.9 mm), sawn 40 mm long. That leaves 2.45 mm a side over the flange and 2 mm
  to face off each end. Any 6061 block that cleans up to 86 x 86 x 38 mm also works.
- The Jan 4 list buys **4 in.** of this bar (line L042, raised from 2 in. by audit 2, P-19). That is two blanks, so
  there is a second try at a bore cut to a measured fit.
- The collar is on the Jan 4 list too (Motion). It isn't needed to cut the part, only to fit it.

## Setups

**A. Plate face up.**
- Hold: vise, the blank on parallels, jaws on the bar's sides, 12 mm or more standing above the jaws.
- Zero: X and Y on the bar's center. Z on the faced top (datum A).
- Cut: face it clean (2 mm nominal, flat within 0.02). Mill the 84.0 x 84.0 outline with R4 corners, 10 deep. Bore
  the Ø18 beam hole 3.5 deep (0.5 past the lip, so the bore breaks into it cleanly). Holes A can be drilled here,
  Ø4.5 and 12 deep, once Blank B is in; they come through when setup B clears the stock.
- Before unclamping, check 84.0 ±0.1 both ways (setup B holds on these edges) and that the face has cleaned up all
  over.

**B. Sleeve end up.**
- Hold: flip it. Datum A goes down on parallels, jaws on the flange's edges. There is only 8 mm of edge, and the raw
  bar above it overhangs the jaws by 2.45 mm a side until it is cut away. Keep the jaw tops below the flange's upper
  face: soft jaws with a 7 mm step, or parallels that leave 6 to 7 mm in the jaws. Take light radial cuts.
- Zero: X and Y on the same center as setup A (probe the outline). Z 0 on top of the parallels.
- Cut: face to 36.0. Mill the Ø35.00 −0.02/−0.06 sleeve down to the flange (z 8.0); it is the collar's seat.
  Rough the bore to Ø25.0 or less, down to the lip (3.0 above A). **Stop**
  ([below](#the-stop-before-the-bore-audit-2-o-8)). Finish the bore to the lip and keep the lip's face clean, since
  it sets the collimator's angle. Break the bore's top edge 0.3 to 0.5. Drill holes A to Blank B if setup A didn't.
- Tools: 1/2 in. end mill, a boring head, and a Ø4.5 drill.
- Before unclamping, measure the bore's diameter at the top, the middle and near the lip, and its depth (33.0).
  Also check 36.0, 8.0 and the sleeve's diameter. Once the part is out, the bore can't be picked up as truly again.

**Saw cut, last.**
- One straight cut in the plane y = 0, through both walls, from the open end down to **10.0 above datum A (+0.5/0)**,
  which is 2 mm above the flange.
- On the vertical bandsaw, stand the part on a flange edge with the sleeve's axis horizontal along the feed and the
  cut line on the blade. Clamp it to an angle plate or in a vise on the saw table, and set a stop block so the blade
  stops at 10.0. Kerf: whatever the blade cuts, 1.0 to 1.6 mm. Check that the blade stays clear of the flange.
- Deburr the cut's faces and the bore by hand, and blow out the chips. Nothing may stand proud inside the bore.

There is no setup C, so audit 2's holder rule P-04 no longer applies.

## The stop before the bore (audit 2, O-8)

1. Rough the bore no larger than **Ø25.0**. By the photo, the barrel is at least 25.6 mm.
2. **Program stop here.** Go on only with a drawing that shows a number at Blank A.
3. Finish to **row L8's largest reading + 0.03 mm, tolerance +0.02/0**, on a boring head: cut 0.2 mm under, measure,
   then take the last pass.
4. Measure it before unclamping.

**Why the fit changed.** The collimator must slide in by hand and rest on the lip. It can't come to the shop
because it is fixed to the laser's fiber, so the bore is made to the number and never pressed. The old drawing's
+0.10 (+0.05/0) was set for an M4 across a 1.5 mm slit. A collar closing a sleeve sawn into two fingers is far
stiffer. [`sleeve_fea.py`](sleeve_fea.py) gives about 96 kN of squeeze per millimeter a finger closes. With the old
fit, the collar would need 4 to 6 kN per finger just to reach the barrel, with 150 to 225 MPa at the finger's root,
before it gripped at all. At +0.03 (+0.02/0), a sliding fit like H7/f7 and the low end of what audit 2's optics
helper suggested, that falls to 1 to 2 kN. It needs a 0.01 mm micrometer on the barrel (row L8 now says so) and a
boring head on the bore.

If the collimator won't go in by hand, don't force it. Open the bore 0.01 mm at a time: indicate the bore true
again, or lap it by hand.

## The collar and its torque

| | |
|---|---|
| Collar | **Climax Metal Products GM2C-35-B**: steel, black oxide, two-piece, 35 mm bore, 57 mm OD, 15 mm wide, two M6 x 16 socket head screws supplied (the maker's equal of Ruland's MSP-35-F). Read live at Motion on Dec 29: in stock, about $25 |
| Where | Its split on the saw cut, its top face flush with the sleeve's end (z 21 to 36) |
| Clearance | 3.0 mm radially and 9 mm axially from the M4 heads on the Ø70 circle. A 3 mm hex key straight down onto an M4 head clears it by 4.8 mm. The collar's 5 mm key comes in from the side, about 17 mm above the flange |
| Torque | **By the barrel diameter (Blank A), from `fea.json`**: 25.6 mm, set 1.75 N·m, never over 2.5; 27.0 mm, set 1.5, never over 2.25; 29.5 mm, set 1.25, never over 1.5. `mk22b.py` interpolates and prints the figure on the drawing once A is in |
| Tool | A torque screwdriver covering 1 to 3 N·m with a 5 mm hex bit. It isn't on the Jan 4 list, so check 117 EB first |

Each figure is much less than the collar's own seating torque, which is a figure for gripping a solid shaft. Fitting
it:

1. Screw MK-22b to the input plate with its four M4s, collar off.
2. Slip the collar over the sleeve, loose, with its split on the cut and its top flush with the sleeve's end.
3. Slide the collimator in until its front face sits on the lip. Hold it down there.
4. Bring the two screws up together in 0.25 N·m steps to the set torque. Check that the collar's two split gaps
   match within 0.1 mm.
5. Clamp the fiber cable to the frame within 300 mm of the collimator.

**What the check says** (`checks.json` → `grip`, `fea.json`; CalculiX, linear, a quarter of the piece, the collar
half taken as a rigid ring free to rock):

- **It closes.** At 1.5 N·m on a 27.0 barrel, each finger is squeezed with about 2.5 kN: enough to close the
  loosest bore and still press 333 N on the barrel. The finger's body is then at about 90 MPa, a third of 6061-T6's
  yield. The never-over figure keeps it under half of yield. The cut's square end is a stress raiser, about 2.5
  times the body in the model, so don't go past the never-over figure.
- **Evenly, as far as a split sleeve can.** The two fingers close by the same amount if the two screws come up
  together. Along the collar's 15 mm, the top closes about 1.46 times as much as the bottom, so the grip starts on
  two lines at the sleeve's open end (the middle of each finger, on ±y) and spreads down. Full-length contact would
  take 3.4 to 5.7 N·m, past the limit, and isn't needed.
- **It holds the collimator and its fiber.** 333 N per finger at a friction of 0.15 resists about 100 N along the
  barrel and 1.35 N·m of twist. That is twice a 50 N snag on the fiber cable. The clamp is on the barrel's front 33
  mm, and nothing touches the fiber or its boot.
- **It keeps it square to the plate.** The lip sets the angle: its face is cut with the bore and is parallel to A
  within 0.02. If the face did not sit, the bore's clearance alone would let the collimator lean at most 1.5 mrad,
  which moves the field 0.38 mm at f 254. The calibration grid takes that out.

## For the look-over (Michael Keyes)

- The saw cut: is the bandsaw with a stop block the right way to make a 26 mm deep cut through both walls in 117 EB,
  or would you rather do it another way? It has to be one straight cut, stopping 2 mm above the flange.
- The bore at +0.03 (+0.02/0) on a boring head, and the sleeve at Ø35.00 −0.02/−0.06: are those comfortable on your
  machine?
- Holding setup B by the 8 mm flange edge.
- Anything on the drawing that would make you stop.

## Older files (not this piece)

All of these show the boss-and-M4 design or the clamp block before it. They are marked or listed as superseded;
don't cut from them.

- `../../fab/out/xometry/step/MK-22b-pr364.step`, `../../fab/drawings/MK-22b.pdf`, `../../fab/gcode/MK-22b_A.ngc`,
  `_B.ngc`, `_C.ngc`, and MK-22b's section of `../../fab/out/setup-sheets.md`: the boss-and-M4 piece (PR 364).
- The Haas posts O12221 to O12223 on PR 504: the same piece. That PR's branch isn't this one, so they are only
  listed here.
- `../../flat/out/step-machined/MK-22b-OUTDATED.step` (renamed Dec 29 from `MK-22b.step`): the 80 x 67.5 x 25.4 mm clamp block from before PR 364. That folder's [README](../../flat/out/step-machined/README.md) lists which of its other files are out of date.
- `../../cad/vendor/laser-optics/lo_parts.py` `collimator_adapter()` (and `out/lo-collimator_adapter.step`):
  the assembly model's copy, redrawn to the sleeve and collar here (see that file).
