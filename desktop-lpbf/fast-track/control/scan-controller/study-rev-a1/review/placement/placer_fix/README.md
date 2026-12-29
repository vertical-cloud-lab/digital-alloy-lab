# The placer fix

`kicad/gen_pcb.py` put C4 and C5, the buck's output capacitors, beside U2, an unfitted regulator 137 mm from the
buck. The two patches here stop that from happening again when the board is next generated. They are not applied:
this review doesn't edit `kicad/`. Both apply cleanly to the ordered files
(`git apply --check placer_fix/gen_pcb.patch placer_fix/design.patch` from the repository root).

For a reorder of round 2, the smaller change is the hand placement in [`../out/fix_no1/`](../out/fix_no1/): four parts
moved, then a local reroute. Regenerating the board with the patched placer would also move parts that are fine
today, and it can't give back the ordered placement exactly (see "Repeatability" below).

## `gen_pcb.patch` (31 changed lines)

1. **Never anchor to a part that isn't fitted.** Neither pass of `anchor_for()` checked `dnp`. On its own this moves
   R16 and R17 (anchored to the unfitted J7) and C30 (unfitted U37) to the pins they serve. It also takes C4 and C5
   away from U2, but would send them to PS1, the next IC on +5V in the design file, which is no better. So:
2. **An inductor anchors the capacitors on its nets.** A converter's output capacitors belong at its inductor, and
   the converter IC (U1) has no pin on its output rail. "The nearest IC on the rail", the old rule, could never find
   the right place for them, because inductors were treated as passives that can't be anchors.
3. **Say when a part lands far from its anchor.** `place_near()` widened its search from 10 mm to 25 mm to 200 mm
   without a word. It now returns the window it used, and the placer prints every part placed more than 10 mm from
   its anchor. Today that's JP1, D3, C10, C12 and R54.
4. **Break ties in a fixed order.** Both passes looped over a Python `set` of net names, whose order changes from one
   run to the next (`PYTHONHASHSEED`). So when two anchors tie, a different one can win each time. Ten parts (D20-D25,
   R20-R22, TP31) land elsewhere between two runs, and other seeds also move R27, R28 and C44-C46. Sorted, the
   placement repeats.
5. **An optional gate after placing.** With `PLACEMENT_RULES=<rules.json>`, `gen_pcb.py place` runs
   `placement_check.py --unrouted` on the new placement and stops if it fails. With `PLACEMENT_BASELINE=<report.json>`
   as well (for this board, `../out/round2_unrouted.json`), it also stops when a part rated "later" today lands much
   farther away than on round 2 (see the main README, "Using the gate").

## `design.patch` (1 line)

TP2, the 5 V test point, gets `near: L1`. It was anchored to U2 too, so it sits at the quiet end of the +5V trunk,
where the buck's ripple can't be seen. With `gen_pcb.patch` alone it would go beside PS1, also far from L1.
Putting TP3 (ground) beside it as well pushed D25 just past its limit, so that's left out.

## The test

[`test_placer_fix.py`](test_placer_fix.py) copies `kicad/` to a temporary folder twice and applies the patches to one
copy. It runs `gen_pcb.py place` in each, then judges each placement with `placement_check.py --unrouted` and this
board's rules file. The runners have no KiCad footprint libraries, so the footprints come from the ordered unrouted
board instead. Each copy is placed with two hash seeds, to check that the placement repeats. Result
([`out/placer_fix.md`](out/placer_fix.md)):

| | Gate | Checks failing (any level) | Parts that move between two runs |
|---|---|---|---|
| before | failed: the 7 checks of finding No. 1 | 46 | 10 |
| after | passed | 33 | 0 |

C4 and C5 land 1.4 and 1.9 mm from L1's output pad, and TP2 beside them. Thirteen checks go from fail to pass: the
seven of finding No. 1, R16 and R17 (now at their pins), C30 (now beside U36, not the unfitted U37: two checks), and
the amplifier's feedback parts C44 and R27 (compared at the same seed). None goes from pass to fail.

## What this doesn't show

- **Routing.** The placements are judged with estimated copper (1.25 times the straight line). A regenerated board has
  to be routed and then checked again, by the gate on the routed board and by DRC.
- **Repeatability of the ordered board.** A fresh run of the unpatched placer here differs from the committed
  `kicad/out/placement.json` in 31 parts. Some of that is the random tie order, so the ordered placement can't be
  regenerated exactly. That's one more reason to fix round 2 by hand.
