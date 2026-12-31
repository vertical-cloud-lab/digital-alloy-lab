# FT-1 cut order for 117 EB

As of Tue Dec 29, 2026. What 117 EB can cut once it opens on Wed Jan 6, in order, and what each part waits on.
**Only rows 1 and 2 can start now.** Rows 3 to 7 are in the order their blockers can clear.

It follows audit 2 (mechanical, issue 661), checked here against PR 504's programs, the fab pack
(`fab/out/pieces.json`) and the Jan 4 list. Rows such as L8 and B4 are on the
[measuring sheet](../audit-dec26/fixes/measuring-sheet.md). Decisions 2, 3, 4, 8, 9 and 10 are on the
[decisions page](../audit-dec26/fixes/decisions.md). Ids such as `L042` are lines of
[`jan4-carts.md`](out/jan4-carts.md); "by Jan 13" is that list's date for shop stock ordered on Jan 4. PR 504's
programs are reference only: the shop programs each part itself from its drawing.

**Rechecked Wed Dec 30** against the source files ([notes](../audit-dec26/recheck/step-machined-recheck.md)): every
file named here was compared with its piece rebuilt from `fab/parts.py`. The rows' blockers held. Added: which file
each row cuts from, the T3 and Ø25 pieces made here (no row before), the holes BYU drills in the bought MK-24,
MK-01's bead blast, the printed MK-20a and MK-20c, and the tube lengths of `L043` and `L044`.

| Order | Part | Machine or process | Waits on | Could start |
|---|---|---|---|---|
| 1 | **MK-22b** collimator adapter ([folder](mk-22b/README.md)), **redrawn Dec 29**: plain Ø35 sleeve, one saw cut across both walls, bought collar | saw (stock), DM-1 mill (two setups), vertical bandsaw (the cut) | **Look-over:** Michael Keyes reads the redrawn drawing first. **Measurements:** row L8 (Blank A: the bore, barrel + 0.03, and the collar torque) and row H1 (Blank B, the four holes). **Delivery:** its bar (`L042`, 4 in., two blanks, by Jan 13), or a shop offcut that cleans up to 86 x 86 x 39.5 mm (the bar is sawn 41.3 mm; setup A zeros on the raw top). The collar (`MK22B-COLLAR`, Motion) is needed only to fit it | Jan 6 from an offcut (setup A needs neither row); else Jan 13 |
| 2 | **MK-03s** Macor standoffs, 4. MK-24s, 4 more for the T3 block, are the same piece from the same rod | ST-25Y (carbide, slow, wet) if the shop allows Macor on it; else diamond saw and drill press | **Delivery:** the rod (`L113`, next-day stock; the list's order-by is Jan 8). The shop's answer on Macor on the lathe. No finding changes the part, and there is no reference program. Drawing `fab/drawings/MK-03s.pdf`: Ø7.94 x 12.70 ±0.02 with a Ø3.4 hole, four alike within 0.01 | Jan 6, if the rod is ordered Jan 4 |
| 3 | **MK-10c** lens collar | DM-1 (A, B); set screws on the VF-4's rotary (C) | **Redrawn Dec 31 for a level head: [`mk-10c/`](mk-10c/README.md)** (drawing, STEP, programs O11041, O11042, O31041, simulated). No holes A, three set screws at 120°, a Ø76 floor bore, the lens bore as Blank A (row F1, measure before setup A). Waits for Michael's look-over. Everything after this in the row is the Dec 30 note on the old drawing: **Decision 2** (head tilt), wanted by Jan 6. Level: cut as drawn, less the two switch taps (holes A: F-05, M-23), with three set screws at 120° in place of two on one side (O-10). 1° or 1.5°: redraw first; the spigot moves 5.0 or 7.5 mm against the lens bore (M-17). **STEP:** `flat/out/step-machined/MK-10c.step` matches the drawing, so it has the two switch taps and the two set screws on one side: even level, give the shop a redline or a redraw with the level changes, not the file alone. **Measurement:** the lens's Ø119.8 ring, before the Ø121.2 bore is cut (no row on the sheet). **Delivery:** its bar (`L034`, one blank). Reference program: setup B grips inside the lens bore on jaws that are not drawn (P-15), and a 0.5 mm band is cut by neither setup (P-20) | Jan 13 (its bar), once decision 2 is in |
| 4 | **MK-10a** beam tube, center section | saw, ST-25Y, VF-4 rotary with a 0.8 mm slitting saw | **STEP:** `flat/out/step-machined/MK-10a.step` is the old 124.57 mm tube; use `fab/out/xometry/step/current/MK-10a.step` (before slitting; it differs from the drawing only by the two 0.8 mm seams, checked Dec 30). **Drawing fix (P-02, must-fix):** it is drawn and programmed for a 3-3/4 x 0.125 in. tube, and the list buys 4 x 0.250 in. (`L043`, 10 in. since Dec 29: the 112.9 mm blank and a second length to prove the slitting on, P-19). Add the step that turns the outside to 95.25 mm, and say how the 3.18 mm wall is held. **Fixture fix (P-03):** nothing holds the two halves once the second seam is through. **Decision 4** (how the half-shells lock), for its eight M3 holes. **Measurement:** row B4 (lid height), for its length: leave the last facing cut (O-9). With a tilt, MK-10c's redraw comes first | Jan 13 (its tube) at the earliest, with P-02 fixed. Its length, holes and seams wait for the rest |
| 5 | **MK-06a** piston rod | ST-25Y (collet; notches and dimple with a live tool); the leads potted by hand | **STEP:** `flat/out/step-machined/MK-06a.step` is older (3 x 3.5 notches, dimple at 0°); use `fab/out/xometry/step/current/MK-06a.step`. **Decision 3** (piston drive's layout), wanted by Jan 8: 84.6 mm as drawn, about 160 mm on PR 562's layout. **Drawing fixes:** top end square to the gland zone within 0.01, faced in the same chucking (M-10); the 15° lead-in chamfer on the bottom end too (P-17). Polish the gland zone on a manual lathe, not inside the CNC program (P-18). **Delivery:** the tube (`L044`). Its row does not say seamless, and the drawing allows no weld seam. It is 11 in. (279 mm): three 89 mm blanks for MK-06a, c and d at 84.6 mm, but only one rod at about 160 mm, so make it about 20 in. if decision 3 goes that way (MK-06c and d follow MK-06a's length) | Jan 13 (its tube), once decision 3 is in |
| 6 | **MK-09a** head flange plate: the head's holes finished at BYU on a bought outline, if audit 2's proposal is taken (M-18) | VF-4 | **Measurements:** rows H1 to H4 on the head (H2 is its entrance face). **Decision 2.** Then the six head plates MK-09a, c, d, e, f, g redrawn as one set (held: `L114`, `L067`, `L115`, `L068`, `L116`, `L066`), and the outline delivered | No date. About a week after the redrawn outline is ordered |
| 7 | **The box**, six faces, and the **MK-01** deck if it is reworked at BYU | VF-4 | **Measurements:** rows B1 to B5 on the box. **Decisions 8, 9 and 10** (the hold-down holes; MK-01 redrawn or reworked; the three Ø28 ports bored and blanked, or left). Then the six programs made again for the Wiegmann (M-02, M-12, M-22); the reference programs' holding does not work for three faces (P-12). MK-01 (held, `L119`): stud slots from row B2 (M-03), a longer cut-out for the T3 cup (M-20), PR 562's Ø57 port, and a note to glass-bead blast its exposed top face, seal lands and seats masked, before S2's first power step (audit 5 F2, decision 9) | Needed for S2, Jan 22 |
| later | **MK-19b**, **MK-21a** port blocks, 2 each | ST-25Y, VF-4 rotary, anodize | Their windows, seals, camera and lights, which are put off until after the first coupons. Before they are cut: **P-01 (must-fix)**, the lathe programs turn and part off at the chuck jaws; the right bar, 2-1/4 and 2-3/4 in. (P-06; the 2 in. bar is off the list, `L038`); on the mill the piece is held only by its own thread, and its sealing face gets no finishing pass (P-13, P-14). Files: `fab/out/xometry/step/current/MK-19b.step` and `MK-21a.step` match their drawings (Dec 30); `flat/out/step-machined/MK-19.step` is the replaced part | After the first coupons |
| later | **MK-06c** T3 rod, **MK-06d** Ø25 bed's rod, **MK-25** T3 heater plate | ST-25Y; DM-1 | MK-06c: its five lead notches leave one thin web (M-11); redraw before it is cut. Both rods follow MK-06a's length and end callout. MK-25: a second Ø2 thermocouple hole (audit 4 H-1, not yet drawn). MK-25: socket floor flat and parallel to the top within 0.01 (M-10). Files: MK-06c and MK-25 from `fab/out/xometry/step/current/`, MK-06d from `flat/out/step-machined/`; each matches its drawing (Dec 30) and none has these changes. The shop has MK-25 as its backup part to plan in Mastercam (shop-exchange issue 1, from the same file): planning in simulation is fine, cutting waits for H-1's hole | With the T3 bed, after MK-06a |
| later | The rest of the **T3 and Ø25 beds' pieces** made here: **MK-24**'s holes, **MK-26** (4), **MK-27a to d**, **MK-29a**, **MK-29b** (10), **MK-29c** (MK-24s is in row 2) | drill press (MK-24), DM-1 (MK-26, MK-27a, c), Pro 404 (MK-27b, d, PEEK), ST-25Y (MK-29a to c) | **MK-24:** the block bought from Xometry (`budget-35k/bought.csv` F1e, due about Jan 8 to 11) is MK-24-S, made without its four Ø6.10 x 21 heater holes and its Ø2.0 x 8 thermocouple hole: drill holes A, B and C at BYU from `flat/out/step-machined/MK-24.step`, which matches the drawing. **MK-27a to d, MK-29a, MK-29c:** their `flat/out/step-machined/` files match the drawings, and no audit changes them. **MK-26, MK-29b:** no STEP matches the drawing; export one from `fab/parts.py` or cut from the PDF. Their top faces are glass-bead blasted (a cabinet only if `A8-tool-new` is bought). Ten MK-29b discs need 99 mm of bar where the reference program turns 72 (P-25). **MK-29c:** one thermocouple hole; H-1 asks for a second only in MK-04 and MK-25, so ask whether the Ø25 plate needs one before it is cut. These had no row before Dec 30; `budget-35k/t3.md` has them made here in January after FT-1's own pieces | With the T3 bed, after the first coupons |
| off | **MK-15c** rod-end block | none | Not made. It clamps the rod to the Zaber vertical stage, which is dropped (M-07); its screws are off the list (`L060`). The new drive's rod clamp is not drawn | Never as drawn |
| off | **MK-31** dump stand (PR 517) | none | Not made. It is drawn for the EKSMA dump, and the dump bought is the Kentek (O-7; audit 1, C-32); its screws are off the list (`L065`). The Kentek's stand and lens holder are not drawn, and S2's full-power step needs them | Never as drawn |
| outside | Held: **MK-09c, d, e, f, g**; **MK-02d**; **MK-02e**; **MK-01**; hopper walls **MK-08a, b**; T3 hopper **MK-28a to e** and cup **MK-30** | laser cut or bent, bought | MK-09: with row 6; strike "tap the housing" from MK-09f (O-1). MK-02d (`L069`): decision 2; level means order as drawn. MK-02e (`L118`): row B4, decision 2, and a file, stock and screws for the 26.6 mm part (M-18, O-6). MK-01: row 7. MK-08a, b and the cord clamp (`L348` to `L350`): PR 511's taller walls, with the clamp's holes slotted (M-19). T3 hopper and cup (`L346`, `L351` to `L354`, `L393`): a redraw (audit 4, P-2); the cup can't come out until MK-01's cut-out is longer (M-20) | After each redraw. Needed Jan 14 (head, window, deck) and Jan 28 (hoppers) |
| outside | Dropped or replaced: **MK-15a**, **MK-15b**, **MK-15d**, **MK-07** | bought | MK-15a, b (`L389`, `L344`): the Zaber stage's bracket and riser. MK-15d (`L345`): the acoustic sensor's hold-down, put off with the sensor. MK-07 (`L240`): not ordered as drawn; port plate S replaces it and is not drawn (`L091`) | Never as drawn |
| outside | No hold: **MK-02a, b**, **MK-03**, **MK-04**, **MK-05**, **MK-24** (bought Dec 18); **MK-02c** (`L117`); arm **MK-08d** (`L347`); **MK-22a** | bought | MK-04: one Ø2 thermocouple hole drilled by hand at BYU when it comes (audit 4 H-1); where it goes is not drawn yet. MK-24 is bought as MK-24-S: BYU drills its heater and thermocouple holes (the T3 row above). MK-05: if the seller leaves the tops as machined, BYU blasts the ten top faces. MK-02a, b: PR 506's two thermal switches have no seat on the ring or the flange (audit 1 C-39); drill their taps once one is chosen. The window rings fit the smaller lid. The Dec 18 order of five has been on hold at the seller since Dec 20 over MK-05's countersinks. While it is open, ask for MK-04's socket floor flat and parallel to the top within 0.01 (M-10). The hopper arms' files are 0.8 mm off their drawings (M-18, later). MK-22a: its hole pattern is an estimate; measure the mirror block's back first (row H2, O-11). It is not on the Jan 4 list | Bought, or on the Jan 4 list |
| printed | **MK-17b** lead bracket, **MK-18a** target stand | H2D printer | Both screw into holes that will not exist. MK-18a: onto the Ø57 port's four M5, and 3.2 mm taller for the Wiegmann's feet (S1's checks). MK-17b: onto port plate S (FT-0) | After MK-01's and port plate S's drawings |
| printed | **MK-20a** camera foot, **MK-20c** Scheimpflug wedges (3) | H2D printer (`shop/README.md`: "MK-20a and MK-20c are printed") | MK-20c: print the drawing's angles, 1.42, 2.87 and 2.48°; `printed/README.md` still gives 1.7, 3.4 and 2.3°. Only the 2.87° wedge has a STEP (`fab/out/xometry/step/current/MK-20c.step`); `flat/out/step-machined/MK-20c.step` is an older 3.39° wedge. The Dec 18 break plan had both printed then: check whether they were, and at which angles | Any time (FT-0) |

MK-10d (the cube's collar, FT-1V) has MK-10c's switch taps and comes later. MK-40 and MK-41 (PR 562's tall module) are
not drawn. Pieces audit 2 lists as needed but not drawn have no row here: port plate S, the piston drive's plates
and rod clamp, the Kentek dump's stand, three port blanks, two deck clamp cups, a lid stop, and a threaded spacer
ring between the lens and the head if row H4 asks for one.

## Checked here

- **"Only MK-22b and the Macor standoffs can go ahead" holds.** None of the eight audits changes either part. (MK-22b was then redrawn on Sterling's Dec 29 follow-up; its setup A still needs neither measurement.)
  Audit 8 notes PR 564's offer of aluminum standoffs as a cost cut; the list keeps the Macor rod.
  `flat/out/step-machined/MK-03s.step` measures Ø7.94 x 12.70 with a Ø3.40 hole, as drawn.
- **P-01 holds.** `st25y/O21921` on PR 504 saws the slug 49 long and holds it 40 mm out of hard jaws, on 9 mm.
  Lines 58, 59 and the part-off cut at Z-39.087. With the sawn end at Z0.5 to Z2, the jaw face is at Z-39.5 to
  Z-38. A 20 mm drill and `G50 S3000` run on the same grip.
- **P-02 holds.** `st25y/O21011`'s header names the 3-3/4 x 0.125 in. tube, with the sawn end at Z2. It rapids to
  X97.25 Z1., which is 1 mm into the end of the 4 in. tube's wall (88.9 to 101.6 mm). The fab pack on this branch
  draws the 3-3/4 in. tube too. Audit 1 (C-33) found the same, and adds that the generator fixes the outside at
  3.75 in., so posting again is not enough.
- **P-04 is moot now.** It held for the boss-and-M4 piece (a Ø28 nose touched the flange). The Dec 29 redraw has no
  setup C, so there is no cross-drilled hole to reach.
- **Which STEP to cut from.** 12 of the 27 files in `flat/out/step-machined/` don't match their drawings (checked
  Dec 29). Most are older exports, and a few are the flat study's simplified blanks. Its
  [README](../flat/out/step-machined/README.md) names the file to use for each part. For the parts here: MK-22b
  (use `mk-22b/MK-22b.step`; the old one is renamed `MK-22b-OUTDATED.step`), MK-10a, MK-06a, MK-06c, MK-25, MK-04,
  MK-05, MK-15c, MK-20c and MK-19 (replaced by MK-19b and MK-21a). For MK-09c, MK-26 and MK-29b, no STEP in the repo
  matches the drawing. Rechecked Dec 30 by rebuilding each piece from `fab/parts.py`: every verdict holds, and the
  shop-exchange copies of the current files are byte-identical to `fab/out/xometry/step/current/`.
- **MK-15c and MK-31 off: holds.** `budget-35k/bought.csv` has the Kentek dump and no Zaber vertical stage.
- **MK-06a: holds.** Decision 3's recommended answer makes the rod about 160 mm.

## Where the audits disagree

- **Does a head tilt change MK-10a?** Audit 2 (M-17): yes, its top meets the collar on a 1.7 or 2.5 mm wedge.
  Audit 3 (issue 662, F10): "The tube's center section and the window stack do not change." The source: the
  collar's lens bore is 121.2 +0.3/0 on a 119.8 mm lens over 30 mm (`cad/ft_model.py` line 1561,
  `fab/out/pieces.json`). A lens leaning 1.5° needs 0.8 mm of that 1.4 mm. So a redrawn collar can take the lean
  in its bore and sit square on the tube. **Audit 3 is right about the tube**, if MK-10c's redraw says so. Audit
  2's wedge (95.25 mm x tan 1° or 1.5°) is a collar that leans with the lens. The tube's top end waits for that
  redraw either way.
- **Does a head tilt change MK-02d?** Audit 3's same sentence says no. Audit 2 (M-17, O-6) says its opening must
  move. The source is the repo's ray trace (`shop/duck/out/window_cone.json`, k2 0.60): the Ø92 opening at (0, −3)
  has +0.33 mm of margin level, −0.12 mm at 1° and −0.58 mm at 1.5°; Ø94 at (0, −5) has +0.53, +1.40 and
  +1.25 mm. **Audit 2 is right.** The list holds MK-02d for decision 2 (`L069`).
- **MK-10a's length.** Audit 1 (issue 660, C-01f): 109.7 mm for the Wiegmann. Audit 2 (O-9): about 105 mm, or
  leave the last facing cut. Audit 3 (F7): wait for the lid height. The collar is a sleeve held on the lens by set
  screws, so it slides: a tube 0.8 mm longer only takes 0.8 mm off the head's 4.85 mm of downward travel.
  **Audit 2 is right:** leave the last cut until row B4 and a focus test.
- **MK-02e.** Audit 1: order it and face it to the lid's height. Audits 2 and 3: hold. The order's file
  (`flat/out/dxf/MK-02e.dxf`, Dec 11; `flat/out/flat_a.json`: "10.8 tall", 3/8 in.) is the old part; the drawing
  is 26.6 mm tall. **Hold is right**, and the list holds it (`L118`).
- **The three Ø28 ports.** Audit 1: leave them uncut. Audit 2 (M-21): bore them with the box and blank them. No
  file settles it: it is decision 10.
