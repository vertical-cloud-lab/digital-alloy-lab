# MK-22b: the independent check of the redraw (Dec 29 to 30), and what was done with it

A second agent, given the folder and not the reasoning behind it, checked the drawing, the STEP, the README and the
FEA on Dec 29 (worktree head `a59347b9`). Its report is below as written, apart from scratch paths. What was done:

| Item | Done |
|---|---|
| **M1**, the FEA held the collar along the sleeve's axis | **Fixed.** Confirmed in `sleeve_fea.py` (the `REF, 3, 3` restraint) and on physical grounds: nothing holds the collar axially. Restraint removed; the re-run matches the table below exactly. Set torque now 0.75 to 1.00 N·m, never over 1.00 to 1.50 (was 1.25 to 1.75 and 1.5 to 2.5). fea.json, checks.json, the README, drawing note 8, `fixes.md` and the video change list follow |
| S1 leader | Fixed: it points at the split, on y = 0 |
| S2 corner at the lip | Fixed: note 2, "Corner at the lip R0.2 max, so the face sits" |
| S3 STEP at nominal | Noted on the drawing's title strip and in the README: the drawing's tolerances govern |
| S4 height over-dimensioned | The bore's depth is now "(33.0) ref." |
| S5 bore after the saw cut | Added to the README's saw-cut steps and to note 2: measure along x and y, stop if under the barrel or more than 0.05 over |
| S6, S7 wording | "Body", not "root"; the stress note now says the corner may yield locally at never-over, about 2 x the body |
| S8 oiled screws | `fea.json` now gives the body stress at never-over for K 0.15 too: 160 to 178 MPa, 58 to 65 % of yield. Never-over stays at K 0.20 |
| S9 "closes evenly" | Stated as a departure from the brief in the README and `checks.json`, and put to Michael Keyes in the look-over questions |
| S10 holes A in setup B | Setup B now says to keep the parallels within 4.75 mm of the flange's edge |
| N1, N2, N4 to N9, N12, N13 | Fixed (18 mm; 0.3 to 0.5 on the bore's top edge in both places; the extension line; "4 x R4" moved; rough to about 3.2; a bore gauge named; setup A's tools; fea.json's model text; the stress interpolated; an x edge on the saw) |
| N10 | The drawing now warns when an M4 gets under 4 mm of thread |
| N3, N11 | Not done: datum B stays defined in note 1; the README now says what the read-back covers instead of extending it |

---

# MK-22b independent check (worktree `claude/ft1-audit-fixes`, head a59347b90)

Folder: `desktop-lpbf/fast-track/shop/mk-22b/`. Read-only: nothing in the repo was edited or run in place
(`git status` shows only the `fixes.md` change that was already there).

**What I did:**
- Rendered MK-22b.pdf at 120 and 300 dpi and read each view.
- Read MK-22b.step with cadquery, face by face.
- Ran `mk22b.py --out` into a scratch folder four times: as is, A 27.38 / B 70.10 69.90 7.0, A 29.5 / B 66 74 4.5, and A 25.6. As is, the PDF and checks.json came out byte-identical to the repo's, and the STEP differed only in its FILE_NAME timestamp.
- Ran a scratch copy of `sleeve_fea.py`, with the work directory and the output moved elsewhere and one boundary-condition line made switchable. With the line as committed, it reproduces fea.json's numbers exactly at all three barrels.

---

## Must-fix

### M1. The FEA holds the collar half axially, and every torque, stiffness, stress and evenness figure rests on it
`sleeve_fea.py:140` fixes the rigid body's z translation: `"REF, 1, 1, 0.0", "REF, 3, 3, 0.0", "ROT, 2, 3, 0.0"`. The docstring (lines 17-19) says the collar half "may move in y and rock about x". Nothing holds the collar axially, though:
- it has no shoulder, and it is placed flush by hand;
- its two screws join the two halves, and by the y-symmetry both halves rise together, so the screws carry nothing in z.

So the z reaction should be zero. In case A at 27.0 the REF node carries **RF_z = -703 N for the 500 N quarter load**. That is a fictitious axial force of 1.4 kN per kN of squeeze on each finger, pushing the band down at the outer crown, 7.3 mm off the finger's centroid. Its moment cancels more than half the bending at the finger's root: 55% at z 10, 58% at z 11.

**Hand check (item 3).** The finger section is the half annulus, OD 35 / ID 27.03, less the 0.75 mm half-kerf:
- A = 188.2 mm² (the STEP's finger end face is 188.16), centroid 10.23 mm from y = 0, I = 4,036 mm⁴ (4,602 without the kerf);
- E 68.9 GPa, G 25.9 GPa, shear coefficient 0.39 (thin semicircle loaded along its symmetry axis), with 0.5 as the stiff bound.

| Model (rigid root) | mm per kN | kN/mm |
|---|---|---|
| Plain cantilever, 18.5 mm, bending + shear | 0.0076 + 0.0097 = 0.0173 | 58 (66 at κ 0.5; 62 to 71 without the kerf) |
| As the FEA is built: band z 21-36 rigid, 11 mm free, load at z 28.5 | 0.0116 to 0.0129 | 78 to 86 (85 to 94 without the kerf) |
| fea.json, crown at mid-band | 0.01037 | **96.4** |

- **Stiffness:** 96 sits at or above even the stiffest rigid-root bound. Any real root lowers it, and the FEA itself shows the ring and flange give (crown closes 0.0015 mm/kN at z 10).
- **Tilt (the sharper test):** with a rigid root, the band rotates at least 4.5 to 5.1e-4 rad/kN in bending alone, whatever κ is. fea.json's `band_tilt_rad` is 2.58e-4, half that lower bound. That can't happen without an extra constraint.
- **Axial rise:** a beam's crown fiber rises 0.0037 mm/kN over z 10-21, and the model pins that to zero.
- **Stress:** a hand beam gives 25 MPa/kN at the kerf-side edges at z 11 with the 1.4 kN/kN axial force, and 41 without it (ratio 1.65). The FEA gives 36.6 and 57.5 (ratio 1.57).

**The FEA with only that z constraint removed** (case A at 1 kN per finger; torques from the script's own rule):

| Barrel | kN/mm | tilt rad/kN | top/bottom | body MPa/kN | root flag MPa/kN | first touch N·m | hold N·m | body limit N·m | set / never over |
|---|---|---|---|---|---|---|---|---|---|
| 25.6, repo | 112.7 | 2.21e-4 | 1.47 | 31.6 | 79.8 | 0.85-1.41 | 1.66 | 2.66 | 1.75 / 2.50 |
| 25.6, freed | 57.1 | 8.29e-4 | 2.16 | 50.6 | 99.2 | 0.38-0.63 | 0.91 | 1.66 | **1.00 / 1.50** |
| 27.0, repo | 96.4 | 2.58e-4 | 1.46 | 36.6 | 92.5 | 0.73-1.21 | 1.46 | 2.30 | 1.50 / 2.25 |
| 27.0, freed | 50.8 | 9.11e-4 | 2.11 | 57.5 | 113.5 | 0.34-0.56 | 0.84 | 1.46 | **1.00 / 1.25** |
| 29.5, repo | 67.0 | 3.65e-4 | 1.45 | 54.5 | 129.0 | 0.51-0.84 | 1.09 | 1.54 | 1.25 / 1.50 |
| 29.5, freed | 38.2 | 1.16e-3 | 2.02 | 80.1 | 158.7 | 0.26-0.43 | 0.70 | 1.05 | **0.75 / 1.00** |

The 2x2 symmetry residual stays 0.0 in every freed run, and the freed body (rising 0.0067 mm/kN) solves without trouble.

**What the freed model says about the published torques:**
- At the published set torque, the finger body reaches **144 to 167 MPa**, against the README's "about 90 MPa, a third of yield".
- At the published never-over figure, it reaches **200 to 216 MPa, 73 to 78% of yield**, against the README's "under half of yield". The root flag there is 397 to 426 MPa.
- At 29.5, the set torque (1.25) is already past the freed body limit (1.05).

**Where it lands:**
- fea.json: everything.
- checks.json `grip` (lines 153-222): stiffness, torque table, the 1.46 and 3.4/5.7 evenness figures, and the stresses.
- README:
  - lines 99-102: 96 kN/mm, "4 to 6 kN", "150 to 225 MPa", "1 to 2 kN". Freed, these become about 51 kN/mm, 1.9 to 2.8 kN, 108 to 162 MPa, and 0.56 to 0.94 kN;
  - line 115: the torque table;
  - line 116: the tool. A 1-3 N·m screwdriver can't set 0.75 N·m;
  - lines 131-138.
- Drawing note 8, which `mk22b.py:567-570` fills from fea.json.
- `mk22b.py:81-82`.

The freed model keeps the other idealizations, a rigid bonded collar and a fully fixed plate face. Both err on the stiff side, so even 51 kN/mm is an upper bound.

---

## Should-fix

- **S1. Label on the wrong feature (View C).** "collar's split on the cut" points at the collar's body, at y = +27 mm near its OD, not at the split on y = 0 (`mk22b.py:528-529`, tip at `bx + cr - 1.5`).
- **S2. No corner condition at the bore floor.** The collimator's face seats where the bore wall meets the lip, and note 2 says that face "sets the collimator's angle". A boring bar or end mill leaves its nose radius in that corner. Give a max radius or a relief there, checked against the collimator's front-edge chamfer.
- **S3. The STEP is nominal, and the sleeve is outside its own tolerance.**
  - The sleeve is modeled at Ø35.000. Its band is 34.94-34.98 (`mk22b.py:63`, `:140`).
  - The bore is modeled at its low limit, 27.03 of 27.03-27.05.
  - The part is programmed in Mastercam from the STEP (README:3). Either model mid-tolerance (34.96 sleeve, bore + 0.04) or say on the drawing that the STEP is nominal.
- **S4. Height over-dimensioned, and the tolerances don't close.** The section carries three dimensions on two lengths: 36.0 ±0.1, "33.0 deep" (ISO 2768-m ±0.3) and "lip 3.0" (±0.1). 36 ±0.1 minus 33 ±0.3 leaves the lip ±0.4 (`mk22b.py:497`, `:502-503`). Mark one as reference.
- **S5. No bore check after the saw cut.**
  - The fit is only +0.03 to +0.05 on the diameter, and sawing a bored tube into two fingers can let them spring.
  - The README measures the bore only before unclamping in setup B (line 75).
  - Its fallback, "indicate the bore true again" (lines 105-106), is hard once the fingers are free.
  - Add a check along x and y after the cut, before the collimator is offered up.
- **S6. "Root" stress figure is really the body's.** README:100 (and `mk22b.py:81-82`) gives "150 to 225 MPa at the finger's root", but those are body figures: 36.6 MPa/kN x 4.03-6.04 kN = 147-221. The same README calls the root 2.5 times the body, which would be 373-559 MPa. Say "body". M1 changes these numbers anyway.
- **S7. "Near yield" understates the model.** The checks.json stress note (`mk22b.py:272-274`) says the root corner "stays near yield at worst". At the repo's own never-over figure the model's flag is 92.5 x 3.75 = 347 MPa, 1.26 x yield. Freed, it is 426 MPa, 1.54 x yield.
- **S8. K = 0.20 is the dry figure.** `sleeve_fea.py:52` calls the screws "black-oxide M6 as supplied, dry". Black-oxide screws are usually supplied lightly oiled, at K of about 0.15-0.18, which gives up to a third more tension per N·m. Never-over carries no margin for that, and the freed window is narrow (1.00 / 1.25 at 27.0). Either require dry, degreased screws or derate never-over.
- **S9. The brief's "close evenly" is met only between the fingers.**
  - The README concedes the sleeve doesn't close evenly along the band: top/bottom 1.46 in the repo model, 2.11 freed.
  - At the set torque, the grip is two line contacts at the bore's top edge.
  - That is the same edge README:73 and note 7 tell the machinist to break, by 0.3-0.5 and 0.2-0.5.
  - Put this to the lead as a deviation from the brief, not as "as far as a split sleeve can".
- **S10. Holes A will be drilled in setup B.** Setup A is cut before Blank B arrives (README:12-13), so the drill will exit datum A over whatever supports it. Each hole's outer edge is 4.75 mm in from the flange edge (r 37.25 against 42). Setup B (README:66-68, 73) should say the parallels, or a jaw-step ledge, stay within 4.75 mm of the edge.

---

## Nits

- **N1.** README:114 says "about 17 mm above the flange", but checks.json `collar_screws` says 18. The computed figure is 28.5 - 2.89 - 8 = 17.6.
- **N2.** The edge break doesn't match: README:73 gives "bore's top edge 0.3 to 0.5", note 7 gives "0.2 to 0.5" (`mk22b.py:584`).
- **N3.** Datum B is defined only in note 1. No view carries its symbol.
- **N4.** The upper extension line of 36.0 ±0.1 comes from the phantom collar's outer edge, not from the sleeve's end (`mk22b.py:497`, `from1 = ax_ - cr`).
- **N5.** "4 x R4" (`mk22b.py:459`) sits on the SECTION A-A title's baseline, 6 mm to its left, so it reads as part of the section.
- **N6.** README:71 says to rough the bore "down to the lip (3.0 above A)". That leaves no stock for the lip face that sets the angle; say about 3.2.
- **N7.** README:75 should name the gauge: a bore gauge or a 3-point internal micrometer. A +0.02 band is marginal for telescoping gauges.
- **N8.** Setup A's tools aren't listed; only setup B has a tool list (README:74).
- **N9.** fea.json's `model` field (line 5) holds the install note. `sleeve_fea.py:289` takes docstring paragraph [2]; "The model." is paragraph [4].
- **N10.** `screw_for()` (`mk22b.py:107-110`) has no minimum engagement. With B = 66 74 4.5, the drawing prints "M4 x 10 ... 2 mm in the thread" without a warning.
- **N11.** The read-back check (`mk22b.py:646-648`) doesn't check the Ø18, the lip at z 3, the flange at z 8, the cut's end at z 10 or the kerf. README:42 suggests it covers the drawing's numbers.
- **N12.** `grip_check` takes the per-kN stress from the nearest FEA run (`mk22b.py:230`), while the set torque is interpolated. For a barrel between runs, the "at set torque" stress doesn't match its torque.
- **N13.** README:81 says "stand the part on a flange edge". Say an x edge, a face at x = ±42, so that the plane y = 0 is vertical, and scribe the line.

---

## Looks right

- **STEP.** Valid single solid, 84 x 84 x 36, 62,758 mm³ = 169.4 g. Every face matches the constants:
  - Ø35, z 8-36;
  - bore Ø27.03, z 3-36;
  - Ø18, z 0-3;
  - 4 x Ø4.5 at (±35, 0) and (0, ±35);
  - R4 corners;
  - kerf faces at y ±0.75, z 10-36.
- **Drawing against script and STEP.** Every dimension and tolerance on the sheet matches `mk22b.py` and the STEP. The saw cut is fully located (plane y = 0, 10.0 +0.5/0, kerf 1.0 to 1.6), and so is the lip.
- **Views.** The plan is from +z (x right, y up). Section A-A is on y = 0, looking toward +y, with arrows in the direction of sight, under the plan. View C is from +x (y right), to the right of the section. That is consistent third-angle. The walls above z 10 are correctly left unhatched, because the cutting plane lies inside the kerf.
- **Filled-in drawings.** All three render cleanly, and the PDF text boxes don't collide.
- **README against the JSONs.** Every number matches its source, apart from N1 and S6: torque table, 2.5 kN, 92 MPa, 2.53x, 1.46, 3.4-5.7, 333 N, 100 N, 1.35 N·m, 1.52 mrad, 0.385 mm, 3.0 / 9 / 4.77 mm, 169 g and stock.
- **FEA logic, apart from M1:**
  - the x and y symmetry planes;
  - the rigid body's ux, θy and θz fixed by x-symmetry;
  - the factors of 2 on F_B and M_B, and per-kN stress from 500 N on the quarter (1 kN per finger);
  - a symmetric 2x2 stiffness, and correct first-touch, hold and full-length (F_B + |M_B|/7.5) equations;
  - T = K d F with d = 6 mm;
  - squeeze = 2 x screw tension, since each half is pulled by both screws.
- **Collar clearances.** 3.0 mm radially and 9.0 mm axially to the M4 heads, and 4.77 mm for a 3 mm key. At the smallest allowed spacing (66 mm) these are still 1.0 and 2.77 mm.
- **Shop methods.**
  - **Saw cut:** with the part on an x edge, a vertical blade in y = 0 meets only the sleeve above z 10 and stops 2 mm short of the flange. Workable.
  - **Setup B hold:** 6-7 mm of an 84 mm edge, with light cuts. Workable.
  - **Bore:** +0.02/0 on a fine-adjust boring head is a normal job.

The reviewer's scratch runs stayed on the runner; the corrected `sleeve_fea.py` reproduces its freed-model table exactly.

---

**Note, Dec 30 (the recheck, [`recheck-dec30.md`](recheck-dec30.md)).** Two items above were taken further:
- **S2:** "Corner at the lip R0.2 max" is right, but none of the DM-1's standing tools both reaches the 33 mm bore and
  leaves that corner (T6 leaves R1.52; T7 is 1.25 mm short). The README's new "Tools on the DM-1" section lists the
  options. "+0.02/0 on a fine-adjust boring head is a normal job" (under "Looks right") holds only if the shop has a
  boring head, which its tool list doesn't show.
- **S3:** the STEP is now drawn at the middle of each tolerance (sleeve 34.96, bore Blank A + 0.04, holes A 4.70).

The recheck also moved setup A's Z0 to the raw top (Michael's catch on the shop's sheet, Dec 29). It gave setup B a
two-step X/Y pick-up, since the raw bar overhangs the 84 mm edges, and allowed holes A to be Ø4.5 +0.4/0 for the
3/16 in. drill. The torque figures here were not rechecked by it.
