# MK-22b recheck, Dec 30 2026: the drawing against the STEP, and both setups against the DM-1's tools

Sterling asked for a double-check of MK-22b before Michael Keyes looks it over and 117 EB cuts it. This check worked
from the source files, the shop's own files in `vertical-cloud-lab/shop-exchange` and the makers' pages, not from this
PR's summaries. The torque and clamp-force numbers were left to a separate re-derivation: `fea.json`, `sleeve_fea.py`
and the README's torque section are unchanged here, and so is the torque line on the drawing (note 8).

**Verdict.** The drawing and the STEP agree, dimension by dimension. Setup A can go ahead from the shop's own sheet.
Before setup B there are three real problems. Two of them are fixed here. The third needs a tool:
1. **Setup A's Z zero was on a surface that didn't exist yet** (fixed: the raw top, as the shop's sheet has it).
2. **Setup B's X/Y zero was on edges the probe can't reach** until the raw bar's overhang above them is cut away
   (fixed: probe in two steps).
3. **No standing DM-1 tool can finish the bore**: none reaches 33.0 deep and leaves the square corner the lip needs.
   Not fixable on paper: Michael picks a boring head from the crib, or the lab buys a long square end mill.

Also: **the drawing in shop-exchange is the old piece.** `to-shop/MK-22b/MK-22b.pdf` and `.step` there (and
`to-shop/parts/MK-22b.*`, commit `8ac48f74`, Dec 29) are the PR 364 boss-and-slit sleeve, "bore 27.10 +0.05/0". The
redrawn drawing hasn't reached the shop yet.

## What was checked, and how

| Check | How |
|---|---|
| STEP, face by face | `mk22b.py --out /tmp/...` (it reproduced the committed `checks.json` exactly, and the STEP apart from its timestamp). The STEP was then read with an independent script (OCP): every cylinder's diameter, axis and z range, and every plane's level |
| Drawing, view by view | PDF rendered at 200 and 400 dpi; every dimension, tolerance, leader and note read against the STEP and `mk22b.py`; third-angle placement checked (plan from +z, section A-A on y = 0 looking +y, view C from +x with +y to the right) |
| Collar | Climax's GM2C-35-B product page and its metric catalog (`climaxmetal.com/wp-content/uploads/global-two-piece-clamping-collars.pdf`), read live 2026-12-30 19:15 UTC through the lab's browser rig (the site refuses the runner) |
| Collar screws and M4 screws, reachable when assembled | `ft_model.build("FT-1")`, 600 parts. Cylinders swept along each screw's axis: a 5 mm key (r 2.9), a torque screwdriver's bit holder (r 6) and its body (r 16). The adapter's frame is taken from `ft_model.py` L1189 and `lo_parts.place()` (sleeve up = world +z, part x = world −x, part y = world −y) |
| Collimator barrel | `lo_parts.py` `COLL` (L686) and FIDELITY.md (L29): grade C, Ø27.4 +2.1/−1.8 from one calibrated photo; IPG publishes no drawing. So the barrel can't be checked, only measured |
| Tools | `to-shop/shop-info/cnc-tool-numbers.md` (read live with `gh api`; same as the Dec 29 copy) and the shop's Mastercam library export `from-shop/MK-22b/HAAS-DM-1-TOOLING.csv` (flute, shoulder, corner radius) |
| The shop's setup | `from-shop/MK-22b/MK-22b-setup-A.md` at shop-exchange `e6aaf1a2` (Dec 29, Z0 on the raw top), `to-shop/MK-22b/michael-feedback-1.md` (transcript of Michael's look, 1:05 to 1:27 and 3:17 to 3:41), `REVIEW-setup-A.md`, `QUESTIONS.md`, replies on shop-exchange issue 1 |

## The STEP, measured (before this recheck's changes)

Valid single solid, bbox ±42 x ±42 x 0 to 36, 62,757.6 mm³, 169.4 g.

| Feature | STEP | Drawing | Agree |
|---|---|---|---|
| Flange | 84 x 84, z 0 to 8, 4 x R4 | 84.0 ±0.1 both ways, 8.0, 4 x R4 | yes |
| Sleeve | Ø35.000, z 8 to 36 | Ø35.00 −0.02/−0.06, 36.0 ±0.1 | yes, but the model sat outside its own band (see F5) |
| Bore | Ø27.030, z 3 to 36 | Blank A (+0.03, +0.02/0), (33.0) ref. | yes, at the low limit |
| Lip face | plane z 3, r 9 to 13.5 | "lip 3.0", R0.2 max corner (note 2) | yes; the STEP has a sharp corner |
| Beam hole | Ø18.000, z 0 to 3 (cut to 3.5, inside the bore above 3) | Ø18.0, 0.5 past the lip (note 6) | yes |
| Holes A | 4 x Ø4.500 at (±35, 0), (0, ±35), through 8 | 4 x Ø4.5 through, Blank B | yes |
| Saw cut | faces y ±0.75, z 10 to 36, through both walls; end flat at z 10 | y = 0, 10.0 +0.5/0, kerf 1.0 to 1.6 | yes |
| Counterbores, chamfers | none modeled | none drawn; edge breaks by note 7 | yes. The M4 heads sit on the flange's top; nothing needs a counterbore |

The collar in the drawing is a plain ring, Ø57 x 15, z 21 to 36. Climax's page confirms 35 bore, 57 OD, 15 wide, two
M6 x 16 socket heads, not recessed. Climax publishes no bore tolerance and no screw location. Ruland's MSP-35 (the
equal Motion names; Ruland's site showed a bot check to the rig, so its numbers are from the data-sheet PDFs saved by
an earlier helper, not re-read live) gives bore +0.012/+0.050, screw location R 23.24, clearance diameter 62.4. With
the sleeve at 34.94 to 34.98, the diametral clearance in the collar is 0.032 to 0.110: it slides on. The collar is 15
wide on 28 of sleeve (z 8 to 36), top flush, 13 mm above the flange: it fits, with 3.0 mm radially and 9 mm axially
to the M4 heads (`checks.json`, recomputed). The screw heads stand out to r 31.2 at x ±23.2, nowhere near the M4s.

## Findings

**F1. Setup A put Z0 on the faced top, datum A** (README L60 at HEAD: "Z on the faced top (datum A)"). That face
doesn't exist until the first cut. Michael said so about the shop's first Mastercam setup on Dec 29 (transcript
1:05 to 1:27: "I can't probe below the stock where the part is ... I can probe off the top of the stock"). The shop
rebuilt its sheet with Z0 on the raw top, 0.108 in. above datum A (`MK-22b-setup-A.md`, `e6aaf1a2`). Verified in
both files. **Fixed:** README setup A now uses the shop's sheet as the program and its zero.

**F2. Setup B's X/Y zero couldn't be probed** (README L75: "X and Y on the same center as setup A (probe the
outline)"). In setup B the 84 mm edges are below 2.45 mm of raw bar overhang (88.9 bar, 84 flange). Setup A's outline
goes only about 10.6 below A, so from there up the bar overhangs, right where a stylus would have to come down.
**Fixed:** probe the raw bar's sides first (the faces setup A centered on), rough the overhang off to about z 9, then
re-probe the 84 mm edges and reset X0 Y0 before any finishing pass. Z0 on a parallel's top beside the part (datum A)
exists before the first cut, and Michael named it as probe-able.

**F3. No standing DM-1 tool finishes the bore.** Verified against the shop's library:

| Tool | Ø | Flute / shoulder | Corner | For a 33.0 deep bore with an R0.2 max corner |
|---|---|---|---|---|
| T6 1/2 in. bull nose | 12.7 | 31.75 / 38.1 | R1.52 | reaches it, but the R1.52 fillet is where the collimator's front edge would land |
| T7 3/8 in. square | 9.53 | 25.4 / 31.75 | sharp | 1.25 short; at the library's 1.3 in. stick-out (33.0) its holder meets the sleeve's end |
| T8, T9 | 6.35, 3.18 | 19.1 / 25.4, 12.7 / 17.5 | sharp | short |
| T14 1 in. indexable | 25.4 | 14.7 | | short |
| boring head, reamer | none | | | |

The README asked for "a boring head" for the bore and the Ø18 (L61, L80, L103, L114). There is none in the list.
Holding +0.02/0 (a 0.02 band, IT7 at Ø27) by interpolating an end mill over 33 mm is possible, with spring passes and
measuring at three heights, but it's Michael's call. A boring head is the usual way. **Fixed on paper:** a "Tools on
the DM-1" section with the table and three options (a boring head from the crib; buy a 1/2 in. square end mill with
1-1/2 in. of flute for open slot T16 to T18; relax the corner to R1.6 only if row L8 shows the collimator's front edge
is chamfered at least 1.6 mm). Drawing note 2 says a bull nose's R1.5 won't do. **Still open:** the tool.

**F4. Holes A were Ø4.5, and the DM-1 has no 4.5 mm drill** (mk22b.py L66). T1 is 3/16 in. (4.76). ISO 273 puts M4
clearance at 4.3 (fine), 4.5 (medium) and 4.8 (coarse). **Fixed:** Ø4.5 +0.4/0, so T1 drills them; T9 can helix them
too.

**F5. The STEP was drawn at nominal, so the sleeve sat outside its own tolerance band** (Ø35.000 against 34.94 to
34.98; the bore at its low limit). Michael programs from the STEP. The drawing's title strip said so, but a toolpath
picked off the model would come out 0.02 to 0.06 oversize. **Fixed:** every toleranced size is now modeled at
mid-band: sleeve 34.96, bore Blank A + 0.04 (27.04 placeholder), holes A 4.70.

**F6. The beam hole's depth disagreed with the shop's sheet.** Note 6 said 0.5 past the lip. The shop's sheet cuts it
to Z−0.305 in. from the raw top, 5.0 below A, 2.0 past the lip. That is harmless: Ø18 is inside the Ø27 bore.
**Fixed:** note 6 allows 0.5 to 2.0.

**F7. Stock length.** README L50 and the title strip said 40 mm. The shop's sheet saws 1-5/8 in. (41.3), at least 39.5,
because Z0 moved to the raw top. **Fixed** in the README, the drawing and `checks.json` (two 41.3 blanks from the
4 in. on the Jan 4 list). `../cut-order.md` L15 still says "cleans up to 86 x 86 x 38 mm" (not this check's file).

**F8. The sleeve's base had no corner condition, and T6 leaves R1.52.** The collar sits 13 mm above it, so the corner
doesn't matter. **Fixed:** note 3 allows R1.6 max.

**F9. Smaller fixes on the drawing.** The collar's 15 was dimensioned like a feature of the part: now "(15) collar".
Datum B, defined only in note 1 before, now has a symbol on the bore's dimension. The read-back in `mk22b.py` now also
checks the Ø18, the faces at z 0, 3, 8, 10 and 36, and the kerf's faces at y ±0.75.

**F10. The collar's screws, assembled.** `ft_model.build("FT-1")`. The adapter stands sleeve-up on the input plate,
under MK-09's head plate. Both collar screws run along y at part x ±23.24 (world x = port ∓ 23.24), 28.5 above A:
- **A plain 5 mm hex key (r 2.9) goes straight onto every head** the collar can present (both screws, either way the
  collar is turned) clear for 120 mm. The exception is the ±15 V cable, 42 to 50 mm out on the part's −y side; move
  it aside.
- **A torque screwdriver can't sit straight on the screw at part x −23.24**, whichever way the collar is turned.
  MK-09's head-plate top flange comes 4 to 5 mm from that screw's axis from 30 mm out, on both sides. Only a shaft of
  Ø8 or less passes it.
- **On the screw at part x +23.24, toward +y**, the gantry's front cross-beam comes within 4 mm of the axis from 63
  to 93 mm out. **Toward −y** it is clear to 210 mm once the cable is moved: a torque screwdriver fits there.
- If the collar's halves are alike (Ruland's are; Climax doesn't say), its two heads point opposite ways. Turned one
  way, neither screw takes a torque screwdriver; turned the other, one does. (Cylinders along each axis, r 3 to 20 mm, 0 to 250 mm out.)
- The four M4 screws: a 3 mm key and a 20 mm driver straight down along −z are clear for 150 mm on all four.
The README's "Tool" row (a torque screwdriver with a 5 mm bit) is in the torque section, which this check leaves
alone. It's passed to the lead (below).

**F11. The collimator barrel can't be checked against a maker's drawing**, because there isn't one. The model's
front section is Ø27 x 45 long, then a groove, and both are estimates. The collar grips the barrel 18 to 33 mm behind
its front face, and the bore holds it for 33.

## What changed (files)

- `mk22b.py`: holes A Ø4.5 +0.4/0; the STEP at mid-band (`mid()`); notes 2, 3, 4 and 6; "(15) collar"; datum B; the
  stock and STEP lines in the title strip; a wider read-back; `checks.json` gains `stock` (41.3 mm, 2.74 and 2.53 faced),
  `work_zeros`, `tools_dm1` and `collar_fit.collar_bore_tolerance`. The torque line (note 8) and every FEA-derived
  number are unchanged.
- `MK-22b.pdf`, `MK-22b.step`, `checks.json`: regenerated (STEP 34.96 sleeve, 27.04 bore, 4.70 holes; 169.1 g).
  The script also ran with A 27.38 / B 70.10 69.90 7.0, A 29.5 / B 66 74 4.5, and A 25.6: all read back OK on one page.
- `README.md`: state line; STEP row; read-back text; Stock; Setups A and B rewritten (zeros, T-numbers); saw cut
  (check the collar still slides on after the cut); a new "Tools on the DM-1" section; the stop's step 3; one sentence
  in "Why the fit changed" (boring head → the finishing tool); look-over questions; the `fab/drawings/MK-22b.pdf` line.
- `independent-check.md`: a dated note at the end.

## Still open, and what must be measured first

1. **Row L8, the collimator** (Blank A), before the bore's finish pass. Measure the largest of three diameters
   where the barrel sits 18 to 33 mm behind its front face, with a 0.01 mm micrometer. Also measure **how far the full
   diameter runs from the front face** (it must be 36 or more, with no groove or step inside 33), **what the front is**
   (the barrel's own face or a cap, and whether it is flat), and **the chamfer or radius on its front edge** (option 3
   in Tools depends on it).
2. **Row H1, the input plate's holes** (Blank B), before holes A.
3. **The bore's finishing tool**: a boring head in 117 EB's crib, or the lab buys a 1/2 in. square end mill with
   1-1/2 in. of flute. Needed before setup B's finish pass, not before setup A.
4. **At the DM-1:** the real stick-outs of T6 and T7 (the library says 1.5 and 1.3 in.), and the vise's jaw depth.
   For setup B, how much of the flange edge stands above the jaws, which is the band to probe.
5. **After the saw cut:** the bore along x and y (README), and that the collar still slides on.

## For the lead (outside this check's files)

- **shop-exchange `to-shop/MK-22b/` holds the old drawing and STEP** (boss and slit, bore 27.10 +0.05/0). Michael
  should get this folder's `MK-22b.pdf` and `MK-22b.step` for his look-over. The shop's setup A sheet also still says
  "27.1 mm bore", "84.00 (general tolerance ±0.2)" and "Ø18 (±0.1)", and its review says bore "+0.05/0". The drawing
  now says Blank A + 0.03 +0.02/0, 84.0 ±0.1, and Ø18 to ISO 2768-m (±0.2).
- `../../fab/drawings/MK-22b.pdf` is a copy of this drawing as of `0bd091e0`; copy the regenerated one over it. The
  README listed it with the old piece; that line is corrected.
- `../cut-order.md` L15: the offcut must clean up to 86 x 86 x **39.5** (it says 38).
- `../../cad/vendor/laser-optics/FIDELITY.md` L29 still describes the old joint ("Ø27.1 bore ... 34 mm engaged, with
  the M4 slit clamp").
- **Torque tool access (F10).** With the adapter on the machine, a torque screwdriver can't reach the collar screw
  at part x −23.24: MK-09's top flange is 4 to 5 mm off its axis from 30 mm out. Options: set the torque with the scan
  head off the gantry, on the bench; or turn the collar so the other screw's head faces −y (that one takes a driver
  once the cable is moved) and use a 5 mm hex blade of Ø8 or less, about 200 mm long, on a torque handle for the
  blocked one. The README's "Tool" and "Clearance" rows are in the torque section.
- **Torque model.** The collar's bore clearance over the sleeve (0.032 to 0.110 on the diameter, by Ruland's equal;
  Climax publishes none) means a rigid collar half meets the sleeve on its crown first, not all round. That is
  worth a look in the re-derivation.
