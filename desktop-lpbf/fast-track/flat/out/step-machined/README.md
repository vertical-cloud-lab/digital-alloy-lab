# `flat/out/step-machined/`: which files are current (checked Dec 29, 2026)

**12 of these 27 files don't match their part's drawing. Before cutting anything, take the file in the last column.**
`flat/flat_a.py` exported them all on Dec 11 at 04:27 UTC (`58ae8410`). Several parts were redrawn later that day,
and the flat study also simplifies some pieces on purpose (laser-cut blanks, a bought angle). So a file here can
carry the right part number and still show the wrong part. This folder is the flat study's output, and other
studies' records point at its files, so they keep their names. The one exception is MK-22b: Sterling asked
(PR 294, Dec 29) for it to be replaced or clearly marked, so it is now `MK-22b-OUTDATED.step`. Running
`flat_a.py` again would write a `MK-22b.step` here once more, and that file would be the old block too.

The check compared each file with the drawing's own numbers, with `fab/out/pieces.json` (the drawings come from
it), and with every other STEP of the same part, by boolean subtraction in the part's frame. The full record is
[`CHECK-dec29.csv`](CHECK-dec29.csv). Paths are relative to `desktop-lpbf/fast-track/`.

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
| MK-10a | **differs** | Older long tube: 124.57 long; drawn 108.9 ±0.2. Its 8 x M3 holes are 7.85 mm higher (z 54.28 and 70.28, against 46.43 and 62.43) | `fab/out/xometry/step/current/MK-10a.step`, the tube before slitting (the slits are on the drawing) |
| MK-10c | matches | | `flat/out/step-machined/MK-10c.step` |
| MK-15c | **differs** | Flat-study version: the lead pocket is cut through the floor (16 x 28 x 4 more), so it opens at the bottom; drawn open to -y only. Also older than issue 353: no M3 hole C in the +x face | `fab/out/xometry/step/current/MK-15c.step` |
| MK-19 | matches, but replaced | Matches `MK-19.pdf` (Dec 9). MK-19 is not in `pieces.json`. Commit `9e5f4c86` says MK-19 became the lathe piece MK-19b, and that `MK-19.pdf` stays as the Xometry test's record. `MK-21a.pdf` says MK-21a replaces it at the light ports | MK-19b: `fab/out/xometry/step/current/MK-19b.step` (the 33.9° block only). MK-21a: `fab/out/xometry/step/current/MK-21a.step` (the 15° block only) |
| MK-20c | **differs** | Older wedge: 3.39°, with the high side 6.00 tall. The drawing gives 5.95, and wedges of 1.42°, 2.87° and 2.48° | `fab/out/xometry/step/current/MK-20c.step`, the 2.87° wedge only (the other two angles are on the drawing only) |
| MK-22b | **differs, renamed** | Older part: an 80 x 67.5 x 25.4 clamp block with a Ø40.1 bore and M6 and M5 cross holes. Renamed `MK-22b-OUTDATED.step` on Dec 29. MK-22b was redrawn the same day as a plain Ø35 sleeve, sawn across both walls and closed by a bought collar, so the PR 364 piece (`fab/out/xometry/step/MK-22b-pr364.step`) is out of date too | `shop/mk-22b/MK-22b.step` (with `shop/mk-22b/MK-22b.pdf`; two blanks still open) |
| MK-24 | matches | The two EDM start holes are inside the bore and slot, so the finished solid has no trace of them | `flat/out/step-machined/MK-24.step` |
| MK-24s | matches | Ø7.94 x 12.70 with a Ø3.40 hole, as drawn | `flat/out/step-machined/MK-24s.step` |
| MK-25 | **differs** | Older: the five underside lead grooves are 3.0 wide x 2.5 deep, where the fab pack has 7.0 x 3.5 and the drawing's views show the wider grooves (its text gives no size). No 1.5 x 5 relief under the +x end (#349) | `fab/out/xometry/step/current/MK-25.step` |
| MK-26 | **differs** | Flat-study blank: 111.4 x 50.4, with R4.6 corners made of flat facets; drawn 112.00 x 51.00 0/-0.03, R4.9. Holes as drawn | none: drawing only (`fab/drawings/MK-26.pdf`) |
| MK-27a | matches | | `flat/out/step-machined/MK-27a.step` |
| MK-27b | matches | | `flat/out/step-machined/MK-27b.step` |
| MK-27c | matches | | `flat/out/step-machined/MK-27c.step` |
| MK-27d | matches | | `flat/out/step-machined/MK-27d.step` |
| MK-29a | matches | | `flat/out/step-machined/MK-29a.step` |
| MK-29b | **differs** | Flat-study blank: OD Ø24.60, made of 256 flat facets; drawn Ø24.80 0/-0.021. The 2 x Ø2.4 holes are plain; drawn countersunk 90° to Ø4.4 | none: drawing only (`fab/drawings/MK-29b.pdf`) |
| MK-29c | matches | | `flat/out/step-machined/MK-29c.step` |

Two other out-of-date files are outside this folder. `fab/out/xometry/step/MK-10a-unslit.step` is the old
124.57 mm tube. `cad/vendor/laser-optics/out/lo-collimator_adapter.step` was MK-22b in the assembly's frame; it is
redrawn to the sleeve and collar now (`lo_parts.py`, Dec 29). For MK-09c, MK-26 and MK-29b, no STEP in the repo
matches the drawing: cut from the PDF, or have the fab pack export one first.
