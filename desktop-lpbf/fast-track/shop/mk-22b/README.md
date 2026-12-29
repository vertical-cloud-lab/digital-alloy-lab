# MK-22b collimator adapter: shop folder

> [!WARNING]
> **Being redrawn (Dec 29).** Sterling asked for a plain round sleeve, sawn across both walls and closed by a
> bought two-piece clamp collar, in place of the side boss, the cross-drilled M4 and setup C below. Don't cut from this
> version; the redraw replaces this folder.

The first FT-1 part 117 EB cuts. Michael Keyes (keyesmic000) programs it in Mastercam 2026 from the STEP and the
drawing here. The G-code elsewhere in the repo is reference only (see [Traps](#traps)). What comes after it is in
[`../cut-order.md`](../cut-order.md).

**State, Dec 29: two dimensions are still blanks.** Setup A can be cut now. The bore's finish pass and holes A
wait for the two numbers.

| File | What it is |
|---|---|
| [`MK-22b.pdf`](MK-22b.pdf) | The drawing: one letter page, 1:1, with Blank A and Blank B marked in yellow |
| [`MK-22b.step`](MK-22b.step) | The finished piece, slit included: 84 x 84 x 36 mm, 208 g. Its bore (Ø27.10) and holes A (70.00 apart) are placeholders until the blanks are filled |
| [`mk22b.py`](mk22b.py) | Makes both, and `checks.json` |
| [`checks.json`](checks.json) | The numbers behind this page |

Part frame, as on the drawing: z 0 is the face on the input plate (datum A), the sleeve points up, the bore is the
z axis, the clamp boss points to +x.

## The two blanks

| | Measuring sheet row | What is measured | With | What it sets |
|---|---|---|---|---|
| **Blank A** | L8 | The collimator barrel's diameter where MK-22b clamps it, at three places. Use the largest | micrometer, 0.02 mm | The bore: A + 0.10 mm, +0.05/0 |
| **Blank B** | H1 | The input plate's four M4 holes, center to center across the port: along x, along y, and the thread's depth | calipers, 0.05 mm | Holes A's spacing each way; the screws' length |

The sheet is [`measuring-sheet.md`](../../audit-dec26/fixes/measuring-sheet.md). x is the way the clamp boss
points: along the input stack, away from the scan head.

When the numbers come, edit **lines 14 and 15 of `mk22b.py`**, for example:

```python
BLANK_A = 27.38
BLANK_B = (70.10, 69.90, 7.0)
```

then run `python3 mk22b.py` in this folder (once before that: `python3 -m pip install cadquery matplotlib`). It
rewrites the drawing, the STEP and `checks.json`, reads the STEP back against the drawing's numbers, and stops if
a number is outside what this part can take (A outside 25.6 to 29.5 mm, a spacing outside 66 to 74 mm). Either
blank can be filled before the other.

## Stock

- 6061-T6511 square bar, 3-1/2 in. (88.9 mm), sawn 40 mm long: 2.45 mm a side over the flange and 2 mm to face
  off each end. Any 6061 block that cleans up to 86 x 86 x 38 mm does as well.
- **Spare length (audit 2, P-19).** The Jan 4 list buys 2 in. of this bar (line L042 of
  [`jan4-final.csv`](../out/jan4-final.csv)). That is one blank, with no second try at a bore cut to a measured
  fit. Order **4 in. (101.6 mm)**: two blanks and 21 mm for the saw cut and squaring, about $25 more.
- That bar goes on the Jan 4 order and is due by Jan 13 on the list's schedule. To cut on Jan 6, use an offcut
  from 117 EB's rack.

## Setups

**A. Plate face up.**
- Hold: vise, the blank on parallels, jaws on the bar's sides, 12 mm or more standing above the jaws.
- Zero: X and Y on the bar's center, Z on the faced top (datum A).
- Cut: face to clean up (2 mm nominal). The 84.0 x 84.0 outline with R4 corners, 8.5 deep. The Ø18 beam hole,
  3.5 deep (0.5 past the lip, so the bore breaks into it cleanly).
- Tools: face mill or 1/2 in. end mill.
- Before unclamping: 84.0 ±0.1 both ways (setups B and C hold on these edges); the face cleaned up all over.

**B. Sleeve end up.**
- Hold: flip it. Datum A down on parallels, jaws on the flange's edges. There is only 8 mm of edge, and the raw
  bar above it overhangs the jaws by 2.45 mm a side until it is cut away. So the jaw tops must stay below the
  flange's upper face: soft jaws with a 7 mm step, or parallels that leave 6 to 7 mm in the jaws. Light radial cuts.
- Zero: X and Y on the same center as A (the bar's raw sides are still there to probe). Z 0 on the parallels' top.
- Cut: face to 36.0. The Ø42 sleeve and the boss, down to the flange (z 8.0). Rough the bore to Ø25.0 or less.
  **Stop** ([below](#the-stop-before-the-bore-audit-2-o-8)). Finish the bore. Drill holes A to Blank B.
- Tools: 1/2 in. end mill; a boring head, or an end mill on a wear offset; Ø4.5 drill.
- Before unclamping: the bore's diameter at the top, the middle and near the lip, and its depth (33.0); 36.0 and
  8.0; holes A's spacing both ways. Once the part is out, the bore can't be picked up as truly again.

**C. Boss side (+y) up.**
- Hold: the flange on edge, jaws on its two x edges, the sleeve level, a jack under the sleeve.
- Zero: X midway between the jaws (the hole is 24.0 from there toward the boss's end, and 5.0 in from that end).
  Y from datum A, now a vertical face (the hole is 22.0 from it). Z on the boss's top face.
- Cut: spot. Ø3.3 through both halves (12 mm). Tap M4 x 0.7 through. Open the top half to Ø4.5, 5.4 deep.
  Then the slit, last: in this setup a 1.5 mm (or 1/16 in.) slitting saw lies in the slit's plane, 6.0 below the
  boss's top face. Cut from the sleeve's open end to 10.0 from datum A, and keep the saw off the bore's far wall.
  A bandsaw afterwards also does.
- Tools: every one must pass the rule below.
- Before unclamping: an M4 x 12 passes the top half freely and threads into the lower half; the slit is through
  into the bore along its whole length. Then deburr the slit and the bore by hand.

## Setup C tool rule (audit 2, P-04)

Confirmed here from the solid (`checks.json`, `setup_c_holder_P04`). In setup C the flange is a wall 14.0 mm from
the hole's axis (22.0 − 8.0) that stands 36.0 mm above the boss's top face (42.0 − 6.0). The Ø3.3 drill ends
13.5 mm below that face. The reference program's 42 mm stick-out puts the holder's nose 7.5 mm below the flange's
edge: a Ø28 nose touches the flange (0.00 mm), Ø34 cuts 294 mm³ into it, Ø24 clears by 2.0 mm.

**Rule: for every tool in setup C, either the nose is no wider than Ø24, or the stick-out is at least
36 + its depth below the boss's top face + 3 mm.**

| Tool | Depth below the boss's top face | Minimum stick-out with a nose over Ø24 |
|---|---|---|
| Ø3.3 drill, through | 13.5 mm | **53 mm** (36.0 + 13.5 + 3.0 = 52.5) |
| Ø4.5 drill, top half | 6.8 mm | 46 mm |
| spot drill | 2 mm | 41 mm |
| M4 tap, if tapped in the machine | about 17 mm | 56 mm |

A jobber Ø3.3 drill is 65 mm long, so at 53 mm only 12 mm is in the collet. Use a long-series drill (about
106 mm), or a slim holder: an ER11 nut is about Ø19 and an ER16 mini nut about Ø22 (nominal sizes: measure
yours). A standard ER16 nut is about Ø28 and touches.

## The stop before the bore (audit 2, O-8)

The reference program bores Ø27.10 in one go with no pause. In your program:

1. Rough the bore no larger than **Ø25.0**. By the photo the barrel is 25.6 mm at the least.
2. **Program stop here.** Go on only with a drawing that shows a number at Blank A.
3. Finish to **row L8's largest reading + 0.10 mm, tolerance +0.05/0**, on a boring head or a wear offset: cut
   0.2 mm under, measure, then take the last pass. Aim at the low end.
4. Measure it before unclamping (setup B).

The fit: the collimator must slide in by hand and rest on the lip. It can't come to the shop (it is fixed to the
laser's fiber), so the bore is made to the number, and it is never pressed in. The slit clamp takes up the
clearance: 0.15 mm on diameter closes the 1.5 mm slit by 0.47 mm for about 370 N, against about 2,500 N from the
M4 at 2 N·m (a free-ring estimate; the 2 mm left under the slit makes it stiffer, hence the low end). Audit 2's
optics helper suggests + 0.03 to 0.05 mm. That is closer than a micrometer reading and a bore that can't be tried
on the barrel allow, so the drawing's + 0.10 stays.

## Traps

- **Wrong file with the right name.** `flat/out/step-machined/MK-22b.step` is an older piece, an
  80 x 67.5 x 25.4 mm clamp block with a Ø40.1 bore. `fab/out/xometry/step/MK-22b-pr364.step` is this piece with
  the placeholder bore and holes; it differs from the STEP here by a 0.01 mm sliver on the lip.
- **The reference programs are unproven.** `fab/gcode/MK-22b_A.ngc`, `_B.ngc`, `_C.ngc`, and their Haas posts
  O12221 to O12223 on PR 504, have no stop before the bore (O-8) and the holder problem above (P-04). Setups B
  and C give G54 from stock corners that are cut away by then, which puts setup C's Z 0 2.45 mm low and its
  R plane 0.45 mm inside the boss (P-09). The beam hole and the bore meet at exactly z 3.00 (P-21). The bore is
  interpolated with no cutter compensation (P-23). Every drill runs at 8,100 rpm (P-08).
- **Row L8 also asks for the barrel's length and front face.** The bore assumes one straight diameter for 33 mm
  back from a flat front face. If the barrel has a cap, a thread or a step there, stop and say so.
- **Row H1.** The drawing assumes the four holes sit on the plate's two axes through the port. If they don't,
  stop and say so.
