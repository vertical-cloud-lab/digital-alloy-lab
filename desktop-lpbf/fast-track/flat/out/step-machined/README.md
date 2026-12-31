# `flat/out/step-machined/`: which files are current (checked Dec 29, 2026)

**12 of these 27 files don't match their part's drawing. Before cutting anything, take the file in the last column.**
`flat/flat_a.py` exported them all on Dec 11 at 04:27 UTC (`58ae8410`). Several parts were redrawn later that day,
and the flat study also simplifies some pieces on purpose (laser-cut blanks, a bought angle). So a file here can
carry the right part number and still show the wrong part. This folder is the flat study's output, and other
studies' records point at its files, so they keep their names. The exceptions are MK-22b, MK-10c and MK-10a: Sterling
asked (PR 294, Dec 29) for MK-22b to be replaced or clearly marked, so it is now `MK-22b-OUTDATED.step`, and MK-10c
and MK-10a were redrawn on Dec 31 (PR 680), so their files here are now `MK-10c-OUTDATED.step` and
`MK-10a-OUTDATED.step`. Running `flat_a.py` again would write the old files here once more under their plain names.

The check compared each file with the drawing's own numbers, with `fab/out/pieces.json` (the drawings come from
it), and with every other STEP of the same part, by boolean subtraction in the part's frame. The full record is
[`CHECK-dec29.csv`](CHECK-dec29.csv). Paths are relative to `desktop-lpbf/fast-track/`.

**Rechecked Dec 30** ([`CHECK-dec30.csv`](CHECK-dec30.csv), [notes](../../../audit-dec26/recheck/step-machined-recheck.md)):
every piece rebuilt from `fab/parts.py` and subtracted from each file both ways. All the verdicts below hold
(MK-22b was checked separately). The "matches" files and the files named in their place leave 0.0 mm³ either way,
except `fab/out/xometry/step/current/MK-10a.step`, which differs by exactly its two 0.8 mm seams. **A file that
matches its drawing is not always ready to cut:** see [where each part stands](#where-each-part-stands-dec-30) below.

| Part | Verdict | How it differs | File to give a machinist |
|---|---|---|---|
| MK-02a | matches | | `flat/out/step-machined/MK-02a.step` |
| MK-03 | matches | | `flat/out/step-machined/MK-03.step` |
| MK-03s | matches | Ø7.94 x 12.70 with a Ø3.40 hole, as drawn | `flat/out/step-machined/MK-03s.step` |
| MK-04 | **differs** | Older (before #363): the radial M3 set-screw hole points along +x (0°); drawn at 90° (+y). The three underside lead grooves are 3.0 wide x 2.5 deep; drawn 7.0 x 3.5 | `fab/out/xometry/step/current/MK-04.step` |
| MK-05 | **differs** | Flat-study blank: OD Ø39.60, made of 256 flat facets; drawn Ø39.80 0/-0.025. The 3 x Ø2.4 holes are plain; drawn countersunk 90° to Ø4.4 | `fab/out/xometry/step/current/MK-05.step` |
| MK-06a | **differs** | Older: three lead notches 3 wide x 3.5 tall; drawn 7 x 6.5, starting 3 mm below the socket mouth. The set-screw dimple is at 0°; drawn at 90° | `fab/out/xometry/step/current/MK-06a.step` |
| MK-06c | **differs** | Older: five lead notches 3 wide x 3.5 tall; drawn 7 x 6.5. Their angles and the dimple are as drawn | `fab/out/xometry/step/current/MK-06c.step` |
| MK-06d | matches | No notches, dimple at 0°, as drawn | `flat/out/step-machined/MK-06d.step` |
| MK-07 | matches | | `flat/out/step-machined/MK-07.step` |
| MK-09c | **differs** | Flat-study version on a bought 1-1/2 x 1 x 3/16 in. unequal angle: 38.1 x 25.4 x 30; drawn as a 1-1/2 x 1-1/2 x 3/16 in. equal angle, 38.10 x 38.10 x 30. Its two Ø5.5 holes sit at y 16, z 8 and z 22; the fab pack has them at y 14.76 and 29.76, z 15 | none: drawing only (`fab/drawings/MK-09c.pdf`) |
| MK-10a | **differs, renamed** | Older long tube: 124.57 long; drawn 108.9 ±0.2. Its 8 x M3 holes are 7.85 mm higher (z 54.28 and 70.28, against 46.43 and 62.43). Renamed `MK-10a-OUTDATED.step` on Dec 31: the Dec 15 drawing it was checked against is superseded too (3-3/4 in. tube), and so is the Xometry file once named here (`fab/out/xometry/step/current/MK-10a.step`) | [`shop/mk-10a/MK-10a.step`](../../../shop/mk-10a/MK-10a.step), the Dec 31 redraw (with [`shop/mk-10a/MK-10a.pdf`](../../../shop/mk-10a/MK-10a.pdf); its length waits for row B4) |
| MK-10c | **renamed, outdated** | Matched the Dec 9 drawing, which is now superseded: it has switch taps A and two set screws on one side. Renamed `MK-10c-OUTDATED.step` on Dec 31 | [`shop/mk-10c/MK-10c.step`](../../../shop/mk-10c/MK-10c.step), the Dec 31 redraw |
| MK-15c | **differs** | Flat-study version: the lead pocket is cut through the floor (16 x 28 x 4 more), so it opens at the bottom; drawn open to -y only. Also older than issue 353: no M3 hole C in the +x face | `fab/out/xometry/step/current/MK-15c.step` |
| MK-19 | matches, but replaced | Matches `MK-19.pdf` (Dec 9). MK-19 is not in `pieces.json`. Commit `9e5f4c86` says MK-19 became the lathe piece MK-19b, and that `MK-19.pdf` stays as the Xometry test's record. `MK-21a.pdf` says MK-21a replaces it at the light ports | MK-19b: `fab/out/xometry/step/current/MK-19b.step` (the 33.9° block only). MK-21a: `fab/out/xometry/step/current/MK-21a.step` (the 15° block only) |
| MK-20c | **differs** | Older wedge: 3.39°, with the high side 6.00 tall. The drawing gives 5.95, and wedges of 1.42°, 2.87° and 2.48° | `fab/out/xometry/step/current/MK-20c.step`, the 2.87° wedge only (the other two angles are on the drawing only) |
| MK-22b | **differs, renamed** | Older part: an 80 x 67.5 x 25.4 clamp block with a Ø40.1 bore and M6 and M5 cross holes. Renamed `MK-22b-OUTDATED.step` on Dec 29. MK-22b was redrawn the same day as a plain Ø35 sleeve, sawn across both walls and closed by a bought collar, so the PR 364 piece (`fab/out/xometry/step/MK-22b-pr364.step`) is out of date too | `shop/mk-22b/MK-22b.step` (with `shop/mk-22b/MK-22b.pdf`; two blanks still open) |
| MK-24 | matches | The two EDM start holes are inside the bore and slot, so the finished solid has no trace of them | `flat/out/step-machined/MK-24.step` |
| MK-24s | matches | Ø7.94 x 12.70 with a Ø3.40 hole, as drawn | `flat/out/step-machined/MK-24s.step` |
| MK-25 | **differs** | Older: the five underside lead grooves are 3.0 wide x 2.5 deep, where the fab pack has 7.0 x 3.5 and the drawing's views show the wider grooves (its text gives no size). No 1.5 x 5 relief under the +x end (#349) | `fab/out/xometry/step/current/MK-25.step` |
| MK-26 | **differs** | Flat-study blank: 111.4 x 50.4, with R4.6 corners made of flat facets; drawn 112.00 x 51.00 0/-0.03, R4.9. Holes in place, but flat-bottomed (the drawing has drill points) | none: drawing only (`fab/drawings/MK-26.pdf`) |
| MK-27a | matches | | `flat/out/step-machined/MK-27a.step` |
| MK-27b | matches | | `flat/out/step-machined/MK-27b.step` |
| MK-27c | matches | | `flat/out/step-machined/MK-27c.step` |
| MK-27d | matches | | `flat/out/step-machined/MK-27d.step` |
| MK-29a | matches | | `flat/out/step-machined/MK-29a.step` |
| MK-29b | **differs** | Flat-study blank: OD Ø24.60, made of 256 flat facets; drawn Ø24.80 0/-0.021. The 2 x Ø2.4 holes are plain; drawn countersunk 90° to Ø4.4 | none: drawing only (`fab/drawings/MK-29b.pdf`) |
| MK-29c | matches | | `flat/out/step-machined/MK-29c.step` |

Three other out-of-date files are outside this folder. `fab/out/xometry/step/MK-10a-unslit.step` is the old
124.57 mm tube, and `fab/out/xometry/step/current/MK-10a.step` the Dec 15 tube (3-3/4 in.); both are superseded by
`shop/mk-10a/` (Dec 31) and keep their names because the Xometry records point at them. `cad/vendor/laser-optics/out/lo-collimator_adapter.step` was MK-22b in the assembly's frame; it is
redrawn to the sleeve and collar now (`lo_parts.py`, Dec 29). For MK-09c, MK-26 and MK-29b, no STEP in the repo
matches the drawing: cut from the PDF, or have the fab pack export one first (`fab/parts.py` rebuilds each exactly
as drawn). Two more kinds of file outside this folder are not files to cut from. The pareto study's `-S` files
(`desktop-lpbf/pareto/outsourced-parts/out/step/`) are simplified on purpose: MK-03-S, MK-04-S, MK-10c-S, MK-15c-S,
MK-24-S, MK-25-S and MK-29c-S leave out holes for BYU's drill press, and MK-05-S is the Ø39.60 disc. The flat
study's `flat/out/step/` files are laser-cut blanks.

## Where each part stands (Dec 30)

From [`shop/cut-order.md`](../../../shop/cut-order.md) and the recheck. MK-22b is checked separately.

| Part | At 117 EB | What the file above doesn't tell the machinist |
|---|---|---|
| MK-03s, MK-24s | cut order row 2 | nothing: ready, from this folder's files |
| MK-10c | row 3, redrawn Dec 31 | use [`shop/mk-10c/`](../../../shop/mk-10c/README.md) (no holes A, three screws at 120°, Blank A). Earlier note: the old file is as drawn, with switch taps A and two set screws B on one side. A level build leaves A out and uses three screws at 120° (F-05, M-23, O-10): give the shop a redline or a redraw, not the file alone |
| MK-10a | row 4, redrawn Dec 31 | use [`shop/mk-10a/`](../../../shop/mk-10a/README.md): the 4 x 0.250 in. tube as bought (P-02), tabbed seams (P-03), the last facing cut after row B4 (Blank B), decision 4's holes waiting. Earlier note: the drawing's 3-3/4 in. tube wasn't the tube bought; slitting fixture; decision 4; length from row B4 |
| MK-06a | row 5, held | length (decision 3) and the end callouts M-10 and P-17, not drawn yet |
| MK-06c, MK-06d | later | MK-06c is redrawn first (M-11); both follow MK-06a's length and ends |
| MK-25 | later | H-1's second Ø2 thermocouple hole and M-10's socket-floor callout are not drawn. The shop may plan it in simulation |
| MK-24 | bought as MK-24-S | that block comes without its four Ø6.10 x 21 heater holes and its Ø2.0 x 8 thermocouple hole: BYU drills holes A, B and C from this folder's file |
| MK-26, MK-29b | later (T3 and Ø25 beds) | no file matches (above); top faces glass-bead blasted |
| MK-27a to d, MK-29a, MK-29c | later (T3 and Ø25 beds) | nothing for MK-27 and MK-29a. MK-29c has one thermocouple hole: H-1 asks for a second only in MK-04 and MK-25, so ask before it is cut |
| MK-19 | later, as MK-19b and MK-21a | programs P-01, P-06, P-13, P-14 first |
| MK-02a, MK-03, MK-04, MK-05 | bought | MK-04: a second Ø2 thermocouple hole by hand at BYU (H-1). MK-05: blast the tops if the seller leaves them machined. MK-02a: taps for PR 506's thermal switches once they have a seat (C-39) |
| MK-20c | printed on the H2D | print the drawing's 1.42, 2.87 and 2.48°; the printed study's README still gives 1.7, 3.4 and 2.3° |
| MK-07, MK-15c | not made | dropped (MK-07) and off (MK-15c) |
| MK-09c | held, bought outside | redrawn with the head plates (row 6) |
