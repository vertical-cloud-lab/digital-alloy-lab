# Recheck of `flat/out/step-machined/` and the cut order (Wed Dec 30, 2026)

Sterling asked for a second look at the list of machined parts before 117 EB cuts them. This page checks the 27 STEP
files in [`flat/out/step-machined/`](../../flat/out/step-machined/), the Dec 29 record of them
([`CHECK-dec29.csv`](../../flat/out/step-machined/CHECK-dec29.csv)) and [`shop/cut-order.md`](../../shop/cut-order.md)
against the source files. It does not rely on either page's own summary. MK-22b is checked separately and is left
out here, except for one note at the end. Paths are relative to `desktop-lpbf/fast-track/`.

## How it was checked

- **The drawn piece, rebuilt.** Every piece was rebuilt from `fab/parts.py` as it is on this branch (cadquery 2.8,
  into `/tmp`), not read from `pieces.json`. Each rebuilt record equals `fab/out/pieces.json` (Dec 15) in every field,
  so the code, the fab pack and the drawings describe the same parts today.
- **The drawings are current.** For each PDF, the commit that last drew it was found, and the piece's record in
  `pieces.json` at that commit was compared with today's: no geometry has changed since any of these sheets was
  drawn (only note text on MK-06d, MK-10c and MK-27d). Every hole callout, tolerance, stock and finish line that
  `fab/drawings.py` writes from `pieces.json` was also found in each PDF's text.
- **Each file against its drawing.** Each STEP was loaded and subtracted from the rebuilt piece both ways in the
  part's frame (`file - drawn` and `drawn - file`, mm³). Where they differ, the leftover solids were located and the
  faces of both read (cylinder diameters and axes, cone angles, plane normals), so each difference below is
  measured, not inferred.
- **The other files the README names** (`fab/out/xometry/step/current/`, `MK-10a-unslit.step`, the pareto study's
  `-S` files) and the shop's own copies in `vertical-cloud-lab/shop-exchange` (`to-shop/parts/`, `to-shop/MK-25/`)
  were checked the same way.
- **What holds each part:** audits 1 to 5 on their `origin/claude/audit-ft1-dec26-*` branches (mechanical README and
  `programs/findings.md`; powder-gas-heat H-1; safety F2; consistency C-38 and C-39; optics F10), the decisions
  page, the measuring sheet, the Jan 4 list (`shop/out/jan4-final.csv`), `budget-35k/bought.csv` and `t3.md`, and
  shop-exchange's tool list, `VIEW-PARTS.md` and issue 1.

## Result

**All 27 Dec 29 verdicts hold** (26 checked here, MK-22b separately). The 15 "matches" files are identical to the
drawn piece: 0.0 mm³ left either way. The 11 "differs" files other than MK-22b differ exactly where the Dec 29 record
says. The files the README names in their place match their drawings with 0.0 mm³ either way, except MK-10a's,
which differs by exactly its two 0.8 mm seams (544 mm³): it is the tube before slitting, as the README says. The
shop-exchange copies of MK-04, MK-05, MK-06a, MK-06c, MK-10a, MK-19b, MK-20c, MK-21a and MK-25 are byte-identical
to `fab/out/xometry/step/current/`.

Small corrections to the Dec 29 record: MK-26's blind holes are flat-bottomed in the file (the drawing has drill
points), and its other volume figures are differences from `pieces.json`'s rounded volumes, off by 1 to 5 mm³.

**What the Dec 29 pages missed is about readiness, not geometry:**

1. **The bought MK-24 is MK-24-S** (`budget-35k/bought.csv` row F1e). Measured against the drawing, it has no
   4 x Ø6.10 x 21 heater holes and no Ø2.0 x 8 thermocouple hole. BYU has to drill them (holes A, B, C), and the cut
   order listed MK-24 as "bought, no hold".
2. **Eight T3 and Ø25 pieces made at BYU had no row in the cut order:** MK-26, MK-27a to d, MK-29a, b, c
   (`budget-35k/t3.md`: "made at BYU"). Two of them, MK-26 and MK-29b, have no STEP that matches.
3. **MK-10c "matches", but the file is not what a level build cuts.** It carries switch taps A and two set screws B on
   one side. The cut order says to leave the taps out and use three screws at 120°, and no file or drawing has that.
4. **Stock:** `L043` is 10 in. now, enough to prove the slitting on a second length, so the cut order's "one blank,
   none to prove the slitting on" is out of date. `L044` is 11 in.: three rods at 84.6 mm, but only one at the
   160 mm decision 3 recommends, and MK-06c and d follow MK-06a's length.
5. **MK-01's bead-blast note** (safety F2, decision 9) was not in row 7.
6. **MK-20c is printed**, not cut (`shop/README.md`), and the printed study's README still gives its old angles.
7. **The shop has MK-25 queued** as its backup part to plan in Mastercam (shop-exchange issue 1, `VIEW-PARTS.md`),
   from a file without H-1's second thermocouple hole. Planning in simulation is fine; cutting is not.

These are now in the cut order and the folder's README. The full table is
[`CHECK-dec30.csv`](../../flat/out/step-machined/CHECK-dec30.csv); `CHECK-dec29.csv` is kept as it was.

## Per part

"Drawn" is the drawing's piece rebuilt from `fab/parts.py`. "0/0" means 0.0 mm³ left either way. `SM` is
`flat/out/step-machined/`, `CUR` is `fab/out/xometry/step/current/`.

### Parts the cut order makes now or soon

| Part | File | Drawing | Verdict | What differs (measured) | Ready to cut? |
|---|---|---|---|---|---|
| MK-03s | `SM/MK-03s.step` | `fab/drawings/MK-03s.pdf` (Nov 28; unchanged since) | matches, 0/0 | none: Ø7.94 x 12.70, Ø3.40 hole | **Yes**, from that file. No audit changes it. Waits only on the Macor rod (`L113`) and the shop's answer on Macor on the ST-25Y. It has no reference program (P-15), so the shop programs it |
| MK-24s | `SM/MK-24s.step` | `MK-24s.pdf` (Dec 9) | matches, 0/0 | none (same piece as MK-03s) | **Yes**, same rod and setup as MK-03s. Needed only with the T3 bed |
| MK-10c | `SM/MK-10c.step` | `MK-10c.pdf` (Dec 9) | matches, 0/0 | none | **No.** Decision 2 (head tilt, Jan 6). Even level, the file and drawing still have holes A (two M3 switch taps, "est.") and two M4 set screws B on one side: F-05, M-23 and C-38 say leave A out, O-10 asks for three screws at 120°. Give the shop a redline or a redraw with those, not the file alone. Also the lens's Ø119.8 ring to measure first, P-15 (inside-grip jaws) and P-20 (a 0.5 mm band neither setup cuts) |
| MK-10a | `CUR/MK-10a.step` (the SM file is the old 124.57 mm tube) | `MK-10a.pdf` (Dec 15) | SM differs; CUR matches but for the two 0.8 mm seams (544 mm³) | SM: 124.57 long (drawn 108.87); 8 x Ø2.5 at z 54.28/70.28 (drawn 46.43/62.43) | **No.** P-02 (must-fix): drawn for a 3-3/4 x 0.125 in. tube, and the generator fixes that outside; `L043` buys 4 x 0.250 in. P-03 (nothing holds the halves on the second seam), decision 4 (its eight M3), row B4 (length; leave the last facing cut, O-9) |
| MK-06a | `CUR/MK-06a.step` (SM is older) | `MK-06a.pdf` (Dec 11) | SM differs; CUR 0/0 | SM: notches 3.0 x 3.5 at z 75.6-79.1 (drawn 7 x 6.5 at 73.6-80.1); dimple at 0° (drawn 90°) | **No.** Decision 3 (84.6 or about 160 mm). M-10 (top end square within 0.01) and P-17 (chamfer on the bottom end) are not on the drawing. `L044` (11 in.) makes one rod at 160 mm. The tube's row doesn't say seamless |

### Parts the cut order puts later

| Part | File | Drawing | Verdict | What differs (measured) | Ready to cut? |
|---|---|---|---|---|---|
| MK-19 (replaced by MK-19b, MK-21a) | `CUR/MK-19b.step`, `CUR/MK-21a.step` | `MK-19b.pdf`, `MK-21a.pdf` (Dec 11) | SM `MK-19.step` matches its Dec 9 record (10.16 cm³) but the part is replaced; CUR files 0/0 | none in CUR | **No.** P-01 (must-fix), P-06 (bar sizes), P-13, P-14; windows and seals put off |
| MK-06c | `CUR/MK-06c.step` | `MK-06c.pdf` (Dec 11) | SM differs; CUR 0/0 | SM: five notches 3.0 x 3.5 (drawn 7 x 6.5) | **No.** M-11 / P-26: the drawn notches merge into one 258° window with one 102° web; redraw first. Follows MK-06a's length and end callouts |
| MK-06d | `SM/MK-06d.step` | `MK-06d.pdf` (Dec 11) | matches, 0/0 | none | **No.** Follows MK-06a's length (decision 3) and end callouts (M-10, P-17) |
| MK-25 | `CUR/MK-25.step` (also shop-exchange's two copies) | `MK-25.pdf` (Dec 11) | SM differs; CUR 0/0 | SM: five lead grooves 3.0 x 2.5 (drawn 7.0 x 3.5); no 1.5 x 5 relief under +x | **No.** H-1's second Ø2 thermocouple hole and M-10's socket-floor callout are not drawn. The shop may plan it in simulation |
| MK-24 (bought as MK-24-S) | `SM/MK-24.step` | `MK-24.pdf` (Dec 9) | matches, 0/0 | MK-24-S, measured against it: no 4 x Ø6.10 x 21 heater holes, no Ø2.0 x 8 thermocouple hole | **Yes, for the drilling**, once the block arrives (about Jan 8 to 11): holes A, B, C as drawn, on the drill press |
| MK-26 (4) | none | `MK-26.pdf` (Dec 15) | differs | 111.4 x 50.4, R4.6 faceted corners (drawn 112.00 x 51.00 0/-0.03, R4.9); holes flat-bottomed | **No file.** Export from `fab/parts.py` (`mk26()` rebuilds it exactly) or cut from the PDF. Top face glass-bead blasted; no cabinet unless `A8-tool-new` is bought |
| MK-27a, MK-27c | `SM/MK-27a.step`, `SM/MK-27c.step` | Dec 11, Dec 9 | match, 0/0 | none | **Yes**, with the T3 bed. No audit changes them |
| MK-27b, MK-27d (PEEK) | `SM/MK-27b.step`, `SM/MK-27d.step` | Dec 9 | match, 0/0 | none | **Yes**, with the T3 bed (Pro 404) |
| MK-29a | `SM/MK-29a.step` | Dec 9 | matches, 0/0 | none | **Yes**, with the Ø25 bed |
| MK-29b (10) | none | `MK-29b.pdf` (Dec 15) | differs | OD Ø24.60 of 256 facets (drawn Ø24.80 0/-0.021); holes plain (drawn countersunk 90° to Ø4.4) | **No file.** As MK-26. Ten discs need 99 mm of bar where the reference program turns 72 (P-25); top faces blasted |
| MK-29c | `SM/MK-29c.step` | Dec 9 | matches, 0/0 | none | **Yes, with a question:** it has one thermocouple hole. H-1 asks for a second only in MK-04 and MK-25; ask whether the Ø25 plate needs one before it is cut |

### Parts not cut at 117 EB

| Part | File | Verdict | What differs (measured) | Status |
|---|---|---|---|---|
| MK-02a | `SM/MK-02a.step` | matches, 0/0 | none | bought (on hold). PR 506's two thermal switches have no seat on the ring or flange (C-39): taps drilled at BYU once one is chosen |
| MK-03 | `SM/MK-03.step` | matches, 0/0 | none | bought, as drawn (the quote's file is this one) |
| MK-04 | `CUR/MK-04.step` | SM differs; CUR 0/0 | SM: M3 hole along +x (drawn +y); grooves 3.0 x 2.5 (drawn 7.0 x 3.5) | bought, quoted with the CUR file. A second Ø2 thermocouple hole by hand at BYU (H-1); its place is not drawn |
| MK-05 | `CUR/MK-05.step` | SM differs; CUR 0/0 | SM: Ø39.60 faceted, holes plain | bought, on hold over this difference. Tops blasted at BYU if the seller leaves them machined |
| MK-07 | `SM/MK-07.step` | matches, 0/0 | none | dropped: port plate S replaces it (not drawn) |
| MK-09c | none | differs | 1-1/2 x 1 in. unequal angle (drawn equal); holes at y 16, z 8/22 (drawn y 14.76/29.76, z 15) | held with the head plates (row 6) |
| MK-15c | `CUR/MK-15c.step` | SM differs; CUR 0/0 | SM: pocket through the floor; no M3 hole C | off: never as drawn |
| MK-20c | `CUR/MK-20c.step` (2.87° only) | SM differs; CUR 0/0 | SM: one wedge at 3.38°, high side 6.00 (drawn 2.87°, 5.95) | printed on the H2D (`shop/README.md`). Print the drawing's 1.42, 2.87 and 2.48°: `printed/README.md` still says 1.7, 3.4 and 2.3°, and `flat/README.md` 1.67, 3.39 and 2.34° |

## Other notes

- **The pareto study's `-S` files are simplified on purpose:** MK-03-S, MK-04-S, MK-10c-S, MK-15c-S, MK-24-S,
  MK-25-S and MK-29c-S each lack holes the drawing has (65 to 2,574 mm³), left for BYU's drill press. MK-10a-S is the
  unslit tube, MK-05-S the Ø39.60 disc. None is a file to cut from. The folder's README now says so.
- **shop-exchange's `VIEW-PARTS.md`** gives no status for MK-06c (redraw first, M-11) or MK-20c (printed). That repo
  is outside this PR; worth a line there before the shop picks a next part.
- **MK-22b (for the separate check):** both of shop-exchange's MK-22b STEPs (`to-shop/parts/` and `to-shop/MK-22b/`)
  are byte-identical to `fab/out/xometry/step/MK-22b-pr364.step`, the boss-and-M4 piece superseded on Dec 29, not
  `shop/mk-22b/MK-22b.step`. The Mastercam setup A in `from-shop/MK-22b/` was made on that file.
- **Not checked:** the PDFs' views were not compared line by line with the solid; the text and the record history were
  (above). The shop's tools against each part's smallest features were not checked part by part: the shop programs
  each part itself.
