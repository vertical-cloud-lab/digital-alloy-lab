# Shop programs (PR 504, cf54bf0): helper's cold audit

Written by a helper agent in this audit run (issue 661), saved here by the lead run. It opened none of the earlier
reviews. **The ratings below are the helper's.** The lead run's ratings, after a second check, are in
[`../README.md`](../README.md); where they differ, the README holds. The helper did not have the Wiegmann's geometry;
the box programs against the new box are in the README (M-02).

---

No excluded review was opened. Their file names appeared in one `git diff --stat` listing, and `fab/tools.py` and `fab/parts.py` mention round-3 results in their own comments.

## Summary

**Counts: 5 MUST-FIX, 14 SHOULD-FIX, 15 LATER.**

Pieces made in the shop from Jan 6 (`shop/out/cnc-compare.md`): MK-22b (S1), MK-10a and MK-10c (S2), MK-06a, MK-03s, MK-19b, MK-21a (FT-0), MK-15c (FT-1), plus the box's holes and the fixtures. MK-09c/g, MK-02a/b, MK-03, MK-04, MK-05 and MK-07 are bought, so their programs are fallbacks.

Top items:
- **P-01:** the port block lathe programs cut at the chuck jaws: 9 mm grip, cut and part-off at Z-39.087, jaw face at Z-39.5 to -38.0.
- **P-02:** the MK-10a programs are for a 95.25 mm tube; the drawing on PR 517 and the base order list have a 4 x 1/4 in. tube (101.6 mm). No program turns the outside, and `O21011` rapids inside the wall.
- **P-03:** after the second seam is slit, nothing holds the two tube halves on FX-2 while the 0.79 mm saw is still in the kerf.
- **P-04:** MK-22b's last setup: the 3.3 mm drill's holder meets the flange unless its nose is Ø28 or less.
- **P-07:** MK-15c's clamp-screw hole is drilled Ø4.5 through both halves, so the far half can't be tapped M4.
- **P-08:** every drill runs at up to 188 m/min (the library comment says 19), including drills sticking out 18 to 33 diameters.

PR 504 against PR 517: only `MK-15c.pdf` is changed by both among the drawings, and the two G-code sets don't overlap. Eight files are changed in both; a read-only merge preview shows 3 text conflicts in generated files plus the PDF. The real conflict is the stock (P-02, P-06, P-22).

## Findings (text for findings.md)

Commits: PR 504 = cf54bf0, PR 517 = 4395741, PR 294 = 499a3a4. Program paths are under `desktop-lpbf/fast-track/shop/programs/` on PR 504 unless marked. "Re-checked" means I confirmed a sub-check's item myself from the raw lines.

### MUST-FIX

**P-01. Port block bodies: the turning tool and part-off blade reach the chuck jaws.** (MK-19b, MK-21a; shop-made, FT-0)
- **Place:** `st25y/O21921`, `O21922`, `O22111`, `O22112`. In `O21921`: header `SAWN 49 LONG`, `HARD JAWS ON THE BAR'S END, 40 MM OUT`; `N40 G01 X52. Z-39.087` / `N50 G01 X58.15 Z-39.087`; part-off `Z-39.087` / `G01 X26. F0.05`.
- **What goes wrong:** the slug is held on 9 mm. The profile and the 3 mm blade cut at Z-39.087, out past the 57.15 mm bar. The sawn end is at Z+0.5 to +2.0, so the jaw face is at Z-39.5 to -38.0: clearance +0.41 to -1.09 mm. The same hold carries a 20 mm drill and a `G50 S3000` clamp.
- **How I know:** measured on the files (`lathe-jaw-clearance.csv`).
- **Second way (re-checked):** `st25y.py` lines 993-1027: stock L+14, stick-out L+5, facing from Z+2.0, profile and part-off at -(L+4). That is 1.0 mm past the jaw face at every tilt.
- **Fix:** feed from bar through the spindle, or saw slugs 25 mm longer, with at least 10 mm from part-off to the jaws; clamp at 2,000 rpm. Programmer, then machinist.

**P-02. MK-10a beam tube: the programs assume a tube that is not the one ordered.** (shop-made, S2)
- **Place:** `st25y/O21011`, `O21012`, `rotary/O31011`. `O21011` header: `ROUND TUBE 3-3/4 X 0.125 IN. WALL [95.25 X 3.18; ID 88.9]`, `SOFT JAWS ... BORED 95.25`; lines 30-34 `G00 G54 X97.25` ... `Z1.`
- **What goes wrong:** no program turns the outside from 101.6 to 95.25, and that step needs its own holding for a wall that ends 3.18 mm thick. Run as posted on the 4 in. tube, `O21011` rapids to Z1.0 at 97.25 mm diameter, inside the wall, with the sawn end at Z+2. `O31011`'s retract plane (R49.625) is 1.2 mm inside an unturned tube.
- **How I know:** measured on the files.
- **Second way:** PR 517's `fab/drawings/MK-10a.pdf` says "4 x 1/4 in. wall (101.6 x 6.35; ID 88.9), the OD turned to 95.25". The base order list `shop/out/jan4.csv` (499a3a4), row B0564, is the 4 in. x 0.250 in. tube, 5 in. long.
- **Fix:** write the outside-turning step and rewrite both lathe programs and `O31011`'s stock lines; add the step to the drawing. Programmer and designer.

**P-03. Tube slitting on FX-2: nothing holds the two halves once seam 2 is through.** (MK-10a/b)
- **Place:** `rotary/O31011` lines 193-212 (`G00 Z-0.4` / `G01 Y75.2 F164.6` / `G01 X3. F329.2` / `G01 Y115.2 F658.4`, then `M11` / `G00 A-180.`); `O31021`; `fixtures.py` docstring; `fixtures/FX-2.png`.
- **What goes wrong:** FX-2 squeezes the tube's ends between two flanges whose pilots sit inside the bore. After seam 2 the tube is two loose half-shells of about 135 g each, with the saw still in the kerf and a 180 degree index to follow. A half that shifts can pinch and break the saw. The clamp is also described three ways: "THE NUT TIGHT" (program header), an M20 nut (`rotary.py`), a hand squeeze and a shaft collar (`fixtures.py`).
- **How I know:** measured on the files; that a half actually moves is suspected, not tested.
- **Second way (re-checked):** the program lines and the fixture description, read separately.
- **Fix:** stop seam 2 about 4 mm short at each end and part the tabs by hand, or give each flange a lip over the tube's outside; one clamp, with a torque. Programmer and fixture designer.

**P-04. MK-22b, clamp-screw setup: the drill holder meets the flange.** (shop-made, S1)
- **Place:** `haas/O12223_MK-22b_C.nc`: `G83 X24. Y-22. Z-7.49 R8. Q3.3 F672.3` with T11, the 3.3 mm jobber drill, stick-out 42.
- **What goes wrong:** at the bottom of the hole the holder's nose is at Z34.5. The flange's edge stands to Z42, 14 mm from the drill's axis. Any holder nose wider than Ø28 hits the flange while pecking. `mill4.py` itself assumes a Ø50 holder, and `fab/sim.py` has no holder model for the 139 posted programs.
- **How I know:** calculated from the raw lines and `fab/parts.py` lines 1853-1884.
- **Second way:** CAD intersection (`holder_check_mk22b.py`): overlap 0 mm³ at Ø22 and Ø28, 294 at Ø34, 1,137 at Ø42, 1,988 at Ø50.
- **Fix:** a long-series 3.3 mm drill at 55 mm or more stick-out, or state "holder nose Ø28 max" in the header. Programmer.

**P-05. MK-02a and MK-02b lathe OP 1: the stated grip overlaps the cut.** (bought pieces; matters only if the shop makes them)
- **Place:** `st25y/O20211`: `SAWN 16 LONG [PART Z -7 TO 9]`, `HARD JAWS ON THE SLUG'S BOTTOM 5 MM`, `N20 G01 X120. Z-11.5` / `N30 G01 X128. Z-11.5`, part-off at `Z-10.8`. `O20221` is the same at `Z-13.` and `Z-12.3`.
- **What goes wrong:** the jaws cover Z-14.5 to -9.5. The outside pass runs 2.0 mm inside them, out past the 127 mm bar.
- **How I know:** measured on the files.
- **Second way (re-checked):** header arithmetic against the G71 lines.
- **Fix:** a slug at least 30 mm long gripped on 12-15 mm; mark both programs "do not run" until rewritten. Programmer.

### SHOULD-FIX

**P-06. Port blocks: the bar on the drawing and the order list is smaller than the programs' bar.**
- **Place:** `st25y/O21921` (`ROUND BAR 2.25 IN. [57.15]`, collar Ø52.0); `O22111`/`O22112` (2.75 in., collar Ø67.0 / Ø65.5). Drawings `MK-19b.pdf`, `MK-21a.pdf` on both PRs: 2 in. and 2.5 in. bar. `jan4.csv` rows B0555 and B0556.
- **What goes wrong:** the headers say the drawn collar clips the tilted flange (it reaches r 25.71 and r 33.08). With the ordered bar the flange is clipped 0.3 mm (MK-19b) and 0.7-1.3 mm (MK-21a), or the shop waits for bar. Row B0555 is 3 in. long, short of two 49 mm slugs.
- **How I know / second way:** program headers, drawing text and the order rows; sqrt(25² + 6²) = 25.71.
- **Fix:** change the drawings and order rows to 2-1/4 and 2-3/4 in., or accept the clipped corners and rewrite. Designer and whoever orders.

**P-07. MK-15c: the clamp-screw hole is Ø4.5 through both halves.** (shop-made, FT-1)
- **Place:** `haas/O11534_MK-15c_D.nc`: `G83 X12. Y30. Z-33.85 R34. Q4.5 F915.3` with the 4.5 mm drill. The tool list has no 3.3 mm drill.
- **What goes wrong:** the block is 64 wide (Z+32 to -32), so the far half is drilled to clearance size too. The drawing says "the far half tapped M4 by hand after drilling 3.3". An M4 thread can't be cut in a 4.5 hole, so the rod clamp can't be closed as designed.
- **How I know / second way:** raw line; `fab/parts.py` lines 2347-2348 (`through=True` with that note); the drawing's hole B text.
- **Fix:** drill 3.3 through and open only the +x half to 4.5 (as MK-22b does), or specify a long screw and nut. Designer and programmer.

**P-08. Drill speeds are about ten times what the library's comment says.**
- **Place:** `fab/tools.py`: `rpm=min(8100, 60000/d)` with the comment "~19 m/min". Every drill in `haas/` (`haas-tools.csv`).
- **What goes wrong:** 60000/d rpm is 188 m/min. Every drill up to 6.6 mm runs at S8100: 107 m/min at 4.2 mm, 140 at 5.5, 168 at 6.6; the 9.6 and 10 mm drills run at 188. Usual practice for high-speed-steel drills in 6061 is roughly 60-90 m/min (general practice, not a data sheet for these drills).
- **Long drills:** the long-series drills turn 8,100 rpm at 33 (Ø2.0), 24 (Ø3.4), 20 (Ø4.5) and 18 (Ø5.5) diameters of stick-out. Only 6 of 142 programs spot first. The first prove-out program, `O10931`, is a Ø5.5 drill 101 mm out at S8100.
- **How I know / second way:** my per-tool table from the G-code; the formula by hand.
- **Fix:** set drill speed by material and drill type, cap long drills near 3,000 rpm until engaged, spot first. Programmer.

**P-09. Later setups give G54 from a stock corner that no longer exists.**
- **Place:** every setup sheet ("set G54 there, then shift it") and program header. 33 programs have drill R planes below the stock box's top (`haas-issues.csv`, kind `R-plane-low`).
- **What goes wrong:** MK-22b setup C's corner is given as X-44.45 Y-38 Z44.45, but the part there is at X-42, Y-36, Z42. Touching the real part and applying the shift puts Z0 2.45 mm low, so `R8.` is 0.45 mm inside the boss at rapid. MK-15c setup D is 2.9 mm low: `R34.` is 0.9 mm inside the face.
- **How I know / second way:** setup-sheet text against the CAD bounding box; my parser's list.
- **Fix:** name the real surface to touch in each later setup's header. Programmer.

**P-10. One tool number means different tools from program to program.**
- **Place:** `haas/`: T11 is 18 different drills. `box/`: T11 is the spot drill in five programs and the end mill in `O51006`; T12 is a 3.4, 5.5 or 13/64 in. drill; T13 is the end mill or a 4.5 mm drill. The N-line comments also print the library number (`N1 (T31 ...` then `T11 M06`).
- **What goes wrong:** a pocket left from the last program cuts with the wrong diameter, or with the wrong length if H isn't re-measured.
- **How I know / second way:** my header survey; grep of the `(T1x = ...)` lines (re-checked).
- **Fix:** one number per physical tool across each set. Programmer.

**P-11. Box programs allow 1.0 mm above the sheet and 0.4 mm below it.**
- **Place:** all six, for example `box/O51005` `G81 X180.4 Y109.0444 Z-3.0092 R1. F52.5`; helix ends at `Z-2.305`.
- **What goes wrong:** a welded 14 gauge wall is not flat to 1 mm. A proud panel is hit at rapid; a low one is not cut through.
- **How I know / second way:** raw lines (re-checked) and the header's "0.4 under the sheet". The real bow is suspected, not measured.
- **Fix:** R plane at Z5, 1.5 mm into the backing, Z0 set at each hole group. Programmer, machinist.

**P-12. Box body: the holding is not workable as written for three faces.**
- **Place:** headers of `box/O51002`, `O51005`, `O51006`.
- **What goes wrong:** the floor program clamps the body on its open rim, which is the door's gasket seat. The end walls are cut with the body standing 406 mm tall, "clamped to an angle plate by its floor", with no way given to clamp a sheet floor. The wall is only propped from behind.
- **How I know:** headers; the Z reach was calculated and fits the VF-4, not the DM-1. Chatter is suspected.
- **Fix:** hold by the mounting feet or bolts through the floor holes; sandwich each hole group, or pilot-drill and use knockout punches. Machinist, programmer.

**P-13. Port blocks, op 1 on FX-3: held only by the piece's own SM1 thread.**
- **Place:** `ports/O31921`, `O31923`, `O32111`, `O32113`. `O31921`: `FACE THE COLLAR DOWN TO THE SEALING FACE, 27.7 DEEP IN <= 4.0 LEVELS` at F1219.2, then a 1/2 in. end mill round the outline clockwise 34 times.
- **What goes wrong:** about 5 mm of 40-pitch thread, snugged with a strap wrench, takes a 2.5 in. face mill 4 mm deep (roughly 300 N). The climb outline pushes the piece the unscrewing way. A few degrees of turn puts the groove, holes and tilt off with nothing to show it.
- **How I know:** calculated from the raw lines; slip is suspected, not confirmed.
- **Fix:** cut the outline conventional, face in 1 mm levels, add a draw bolt through the bore or a stated torque, and an M00 to check a witness line. Programmer, fixture designer.

**P-14. Port blocks: the sealing face has no finishing pass.**
- **Place:** `ports/O31921` `G00 Z33.2851` / `G01 X61.02 F1219.2`, the last pass 3.73 mm deep; 2.23, 0.75 and 0.25 mm on the other three.
- **What goes wrong:** the drawings ask for flatness 0.02 and Ra 0.4 µm on that face.
- **How I know / second way:** raw lines (re-checked) and the drawing text.
- **Fix:** leave 0.15 mm and add one slow pass with a wiper insert or fly cutter. Programmer.

**P-15. Holding gear and pieces with no program or drawing.**
- FX-2 and FX-3 have schematic sheets only; `README.md` says FX-3's parts "have no program yet".
- MK-10c's inside-grip jaws: `haas/O11032` says `SOFT JAWS IN THE LENS BORE [ID CLAMP]`, which a plain vise can't do, and its Ø80 bore is cut right over them.
- MK-10a's full-wrap jaws, and the rods' bore plugs and collet chuck.
- MK-03s (shop-made, FT-0) has no program; Macor on the lathe is still a question for the shop.
- MK-31 has FreeCAD G-code on PR 517 only, with no Haas post.
- **Fix:** a dimensioned sheet each, queued ahead of the S2 pieces. Programmer, designer.

**P-16. Lens collars on the rotary: the holder clears the chuck only if the chuck is the assumed size.**
- **Place:** `rotary/O31031` `G83 X-30. Y0. Z58.6086 R70.0022 Q3.3`; `rotary.py` `chuck_r=82.5`.
- **What goes wrong:** a Ø165 chuck clears by 18 mm; a Ø210 one would be hit. Suspected, not confirmed: the rotary was never measured.
- **Fix:** measure the chuck; put the limit in the header. Machinist.

**P-17. Piston rods: the seal lead-in chamfer is on the end that never passes the seals.**
- **Place:** `st25y/O20611` `G01 X11.7 Z0.` / `G01 X12.8 Z-1.959` (top end); `O20612` `G01 X12.3 Z0.` / `G01 X12.9 Z-0.3` (bottom end). The drawing agrees with the program.
- **What goes wrong:** `shop/README.md` has the plate-and-rod go down through the gland, bottom end first. That end meets each O-ring (about 11.93 mm inside, seated) with a square face out to 12.30 mm. Seal damage is suspected, not confirmed.
- **Fix:** cut the 15 degree chamfer on the bottom end too. Designer, programmer.

**P-18. Piston rods: a hand polish at 1,500 rpm is written into the CNC program.**
- **Place:** `st25y/O20612` and the other three rods' OP 2: `(M00: POLISH THE GLAND ZONE ... 1500 RPM, 320 THEN 600 GRIT ON A FLAT STICK)` / `M00` / `M05` / `M30`.
- **What goes wrong:** nothing in the program runs the spindle for it, and a CNC lathe does not turn at that speed with the door open. The step either can't be done or means a hand near a turning part with the interlock defeated. Suspected, not confirmed: the machine's limit was not read.
- **Fix:** polish on a manual lathe, or hold the abrasive in the turret with the door shut. Machinist.

**P-19. The prove-out order does not match what the shop will cut first.**
- **Place:** `prove-out.md` against `shop/out/cnc-compare.md` and `jan4.csv`.
- **What goes wrong:** the mill order leads with MK-09c, MK-05 on FX-1 and the window stack; the lathe order names MK-02a and MK-04. All are bought. The first real pieces (MK-22b, MK-10c, MK-10a) fall under "the rest by state".
- **No spare stock:** the order list has 2 in. of bar for MK-22b's 40 mm blank and 5 in. of tube for MK-10a's 112.9 mm blank. "Slit a scrap tube first" has no tube.
- **Port blocks:** `prove-out.md` calls them "later"; `cnc-compare.md` has them made for FT-0.
- **Fix:** order a second length of tube and bar now; reorder the list. Whoever orders, programmer.

### LATER

- **P-20. Lens collars: a band is cut by neither setup.** MK-10c 0.50 mm, MK-10d 0.95 mm, at part z 17.5-18.0. `haas/O11031` goes to `Z18.`, `O11032` to `Z-17.5` (`parts.py` lines 2052, 2054). Seven other two-sided pieces overlap by 0.5-2.0 mm (`outline-overlap.csv`). Set B to -18.5.
- **P-21. No break-through allowance, and loose slugs.** `O11032` ends its Ø80 helix at `Z-6.` exactly, the floor's far face, and frees a Ø54.6 x 9 mm slug over the jaws. MK-22b's beam hole and bore meet at exactly Z3.00. The box's interpolated holes free slugs of Ø1.9 to Ø15.3.
- **P-22. MK-15c and MK-10c blanks.** The ordered MK-15c bar is 1-3/4 in. square sawn 70 (programs: 1-3/4 x 2-3/4 sawn 43), so 1.45 mm more to face. MK-10c's bar is 139.7 x 152.4 (programs: 140 x 140), so 6.2 mm more on two ends (`stock-vs-programs.csv`).
- **P-23. MK-22b bore.** Ø27.10 +0.05/0, 33 deep, interpolated with a 3/4 in. end mill, two spring passes, no cutter compensation. It must be re-posted after the collimator is measured. A finish pass with a wear offset would avoid that.
- **P-24. Live rigid taps** (`G95`/`G195` under `G98`, F = S x pitch) in `O20401`, `O20402`, `O20702`: syntax suspected wrong. Bought pieces.
- **P-25. Ten discs don't come out of the bar** (`O20501`/`O20502`, MK-29b the same): 72 mm turned, 99 mm needed.
- **P-26. MK-06c's five notches run together** into one window from 51 to 309 degrees. Designer to confirm.
- **P-27. Lathe, small items:**
  - M2 x 3 blind holes with a spiral-point tap.
  - No part catcher at any part-off.
  - Rapids with under 1 mm to spare (`O20402`, `O20701`).
  - 8-10 mm grips on MK-04 and MK-07.
  - Seat floors get no real finishing cut (`O20211`, `O21921`).
- **P-28. Characters the control may refuse:** 70 "Ø" in 14 lathe programs (MK-10a OP 2 and all four port block programs among them), and four O lines with a comment inside a comment (re-checked).
- **P-29. Radial or parallel M3 holes.** The rotary programs drill the tubes' holes radially; `parts.py` and `haas/O11011`/`O11012` have them parallel. The collar's switch holes are marked "(est.)".
- **P-30. FX-1 set-screw threads stop short** (`O41002` `G84 ... Z-15.575`); the saw's start gap is not on FX-2's sheet.
- **P-31. No handedness check on the box body;** the MDF template covers the door only.
- **P-32. Port block op 2:** counterbores with a 66 mm long 1/8 in. end mill; the O-ring groove is 3.0 mm wide against Parker's 2.13-2.26 for a 1.78 ring.
- **P-33. MK-15c's drawing says M6 x 35,** which leaves 1.6 mm of thread past the 33.4 mm seat; the order list has M6 x 40.
- **P-34. Not resolved:**
  - `O12853` and `O10853` run a holder "beside the upright".
  - Four brackets in one vise on extruded legs.
  - `O21921`/`O21922` and `O22111`/`O22112` share file names.
  - 60 rapid-into-stock flags in side setups that my height map cannot settle.

### Checked and found fine

- **All 142 programs in `haas/`:**
  - Safe-start line present; no G20, G91, G41 or G42.
  - Every `T.. M06` is followed by `G43 H` with the same number before any Z move.
  - Top speed S8100, so everything runs on the VF-4.
  - At most 6 tools and T13 per program; every tool is in its header.
  - Arcs are consistent.
  - Every program ends with M09, M05, `G53 G49 Z0.`, `G53 Y0.`, M30.
  - Largest travel 326 x 377 mm.
  - No G84 (taps are by hand).
- **End mills in 6061:** 1/2 in. at 303 m/min and 0.076 mm per tooth; 3/4 in. at 305 and 0.127; face mill at 599 and 0.10.
- **Dimensions from the toolpaths:**
  - MK-22b: bore 27.100, beam hole 18.000, holes on Ø70.
  - MK-15c: rod bore 12.95, counterbores 11.0 x 6.6.
  - MK-10c: lens bore 121.21, outside 135.97, spigot 86.97, tube bore 80.00.
- **Lathe (30 programs):**
  - G50 before every G96; top speed 3,000 rpm; live tools at most 4,000.
  - Y moves within ±40.9 mm.
  - MK-06a's notches and dimple match the drawing.
  - The SM1 thread's pitch and order of cuts are right.
  - MK-07's throat and grooves are right.
  - The fits between drawings agree.
- **Rotary, ports, fixtures, box (23 programs):**
  - Syntax and tap feeds are right.
  - Tube and collar holes match the drawings.
  - Saw data is right.
  - Port index angles are within ±0.25 degree.
  - 41 box holes in the G-code against the repo's 41.
  - 304 data: cobalt drills at 11 m/min, end mill at 80 m/min and 0.007-0.020 mm per tooth.

### Could not check

- The shop's holders, rotary, chuck, tailstock, collet chuck and part catcher.
- Material removal in side setups, and holder clearance beyond MK-22b setup C.
- Haas manual pages for G95, G195, G241 and the door limit.
- The Wiegmann enclosure's geometry.
- Whether the 304 tube on PR 517 is seamless.
- P-11 to P-13, P-16 and most LATER lathe and box items are the sub-checks' findings with quoted evidence; I did not re-derive them.
