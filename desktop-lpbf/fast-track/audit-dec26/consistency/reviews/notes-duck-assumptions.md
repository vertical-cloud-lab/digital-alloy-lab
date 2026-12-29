# Audit findings against two earlier reviews

> Written by a helper agent for the consistency audit after the cold report was pushed (commit `4faf3e47`),
> then spot-checked by the lead, who followed up the items in lists (b) and (c) at source. Where the lead
> changed a statement it is marked. The audit's own conclusions are in [`../earlier-reviews.md`](../earlier-reviews.md).


Reviews compared: the rubber-duck review of the Dec 18 purchases (`shop/rubber-duck-dec18.md`, PR 294, written
Dec 19; "RD" below, with line numbers) and the assumptions audit (`assumptions-audit/`, PR 561 at `7df1093a`,
written Dec 18; "AA" below). Paths are relative to `desktop-lpbf/fast-track/`.

Labels are in `labels.csv`, one row for each of the 73 ids in `contradictions.csv` as it stood at 00:04 UTC on
Dec 29, plus M1 to M7: 80 rows. C-08e, C-08f, C-20, C-21a and C-21b were added to the audit after the brief and
are labeled too. The audit's README was still being edited, so it is cited here by section and finding id, not
by line.

| Label | Count |
|---|---:|
| new | 49 |
| known, still open | 26 |
| known, partly fixed | 5 |
| known, fixed | 0 |
| earlier conclusion looks wrong | 0 (the wrong conclusions are side remarks, in list (a)) |

Where a finding is only partly known, the label is "known, still open" and the note says which part is new.

By rating:

- **Must-fix (6):** C-08a, C-08b, C-08c and C-08f were raised by RD on Dec 19 and nothing on the heads has
  changed. E-01 was raised by AA on Dec 18 (EHS-10, its "top risk 2") and is unchanged. C-08e is new.
- **Should-fix (40 with M1, M2, M4, M7):** 14 known and still open (C-04, C-06, C-13, C-15, C-16, L01, L04,
  L11, E-02a, E-02b, E-12, E-14a, E-14b, M2), 4 known and partly fixed (C-02, E-03a to E-03c), 22 new.
- **Later (34 with M3, M5, M6):** 7 known and still open (C-10, C-11, C-12, C-17, L15, E-09b, E-13), 1 partly
  fixed (C-03), 26 new.

## (a) Earlier conclusions that look wrong

1. **RD: an in-stock box of the same size is a drop-in swap.** RD line 222 gives the box's delay as "0 if in hand
   by Wed Jan 20", and What to do 5 (lines 350-354) says "buy an in-stock 16 x 12 x 8 stainless NEMA 4X box on
   Jan 4", at a cost of "about $700 more". Against it: the audit's C-01c and C-01e, from Wiegmann's catalog
   drawing. The box stands on external feet where the frame rails expect four holes in its back, and it has
   clamps and a hasp where PR 504's 41 holes and two latch cutouts are located from the Saginaw's door.
   (Edited by the lead on Dec 28, 23:54 UTC: this paragraph first repeated the audit's claim that the studs are
   wider apart than the deck plate. That claim was a misreading and is withdrawn; the stud pattern is the same.) The swap costs the rework of
   the deck plate, rails, programs, tube and relief window, not only the price. This is why all of C-01 is new.
2. **RD: the parked-beam route for S2 needs no gate limit.** RD summary row 6 (line 70), table row 10 (line 1269)
   and What to do 6 (lines 1328-1330) offer two routes. The circling route gets "gates of 50 ms or less (06d §2
   rule 13)". The parked route gets only "a parked beam allowed only with the dump fitted, at a fixed galvo
   command on the lens" and "a routine for the 50/100/200/400 W steps that logs the dump's ΔT". Against it: rule
   13 is the board's limit, not a rule about motion: PR 505 `procedures/06d-alignment.md` line 104, "The board
   ends any single gate-on after about 100 ms (75–134 ms; 324–574 ms with JP2)", from PR 653
   `control/scan-controller/design/spec.md` line 105 (P3, T_max about 100 ms). A parked beam held long enough to
   read a temperature rise is one long gate. The audit adds that the firmware refuses a zero-length mark and
   power above 300 W (C-08e, C-08f; I did not open PR 556's firmware myself). So neither of RD's routes runs as
   written. RD asked for the choice between them "By Wed Dec 30"; nothing on the heads makes it yet.
3. **RD: a "5-10 W, under 1 s" centering shot.** RD table row 9 (line 1268) and its edit to `README.md` section
   3.2 item 4 (PR 294, `57e3c952`). Against it: the laser's analog floor is 10 %, which is 40 W: AA CTL-23 (csv
   line 255, "confirmed") and `day0/safety-equipment.md` line 55 (PR 294, `83b7c326`). A 1 s gate is also ten
   times the board's limit. The shot is possible only as short gates at 40 W or more. The audit has both points
   inside C-08.
4. **AA: return-window margin of 2 to 3 weeks.** AA CST-25 (csv line 232): "Laser may arrive Dec 28-Jan 5 and be
   fired only about Jan 13+; the window closes about Jan 27-Feb 4, so margin 2-3 weeks." Against it: RD section 9
   (line 1881), "That leaves 2-5 days in the middle case and 0-3 in the high case", and the audit's C-16
   (`shop/out/late-dates.json`: full power Jan 25 middle, Jan 27 high; windows close about Jan 27). AA took first
   firing as about Jan 13; the Jan 4 list's driver, written a day later, puts full power 12 to 14 days after
   that.
5. **AA: the 15 A request for the laser's circuit is settled.** AA THM-15 (csv line 101) is marked "confirmed":
   "The 15 A request and the guide's 20 A cap are compatible". Against it: RD line 1658, "The laser is on circuit
   A, 208 V on a 20 A two-pole breaker (Facilities, requested Dec 17-18, no date)", and the audit's E-02a (PRs 500
   and 506 say 20 A after the Dec 17 walkthrough). What was asked of Facilities is stated two ways.
6. **RD: PR 510 fixes the device check "once merged".** RD lines 1436-1437: "PR 510's `DEVICES_NOW` and
   `MODEL_SPEC` (26 mm/s, 260 mm/s²) fix that once merged." Against it: the audit's C-17 and PR 510
   `control/ftctl/config.py` line 501 (`piston: str = "X-VSR20A"`, `25cc70dd`): the as-bought set is used only
   with `--now`, so a plain start after the merge still refuses the bought stage.
7. **AA: the chiller "came in" without a relief (stale, not wrong when written).** AA THM-32 (csv line 267) and
   README line 44 treat the CW-6000DN as bought and feeding the laser directly. Since Dec 19 the chiller is not
   bought, the DN is ruled out, and the Jan 4 list carries the booster with a 35 psi relief
   (`shop/jan4-changes/cooling.csv`, PR 294, `af4cc85c`). AA's check that the nameplate amps be read on arrival
   (README line 120) still stands.

## (b) In the reviews, within the audit's topic, not in the audit

Each was checked on the PR heads named. "Open" means the two places still disagree there.

### Must-fix or should-fix class

1. **Where the WATER_OK flow switch goes: the head's return, or the laser's line.** Open.
   - `control/io-list.csv` row H-03 (line 26; PR 294 `3c346487`, the same on PRs 500, 506 and 510): "flow switch
     in the head's water return". PR 506 `wiring/README.md` section 3.9 (line 299) and
     `wiring/out/field-cables.csv` line 23 route the `water` cable to "the return hose" at the bench's front right.
   - `shop/jan4-changes/cooling.csv` line 9 (PR 294, `af4cc85c`): the Gems FS-380, 0.5 gpm, moved "to the laser's
     own line".
   - RD section 5, What to do 7 (line 1094): "move PR 506's `water` cable's switch from the head's return to the
     laser's line (same cable, same X3:17)". Not done.
   - Why it matters: under loop R the head is on a needle-valved 1 L/min branch (RD line 868), below the switch's
     1.9 L/min point. Fitted where the I/O list says, the switch never closes and the machine cannot arm, or a
     smaller switch is fitted there and the laser's own flow is never proven. The cable's route and length change
     too. The audit's E-14c covers only the relay's tap. Should-fix; could be folded into E-14.
2. **Back-reflection keep-out: 30 mm in the process README, 15 mm in the software.** Open.
   - `process/README.md` lines 611-616 (PR 294, `bab8a046`): "Until the head is tilted ... every line above 50 W
     goes 30 mm or more from the lens axis", with 4.1 W returned into the fiber's core at 16 to 20 mm and 0.9 W
     beyond 30 mm (model), and "Re-lay the rung programs to suit".
   - `control/ftctl/config.py` line 279 (PR 294, `6c6b16b5`): `r_min_mm: float = 15.0`, enforced in
     `control/ftctl/backref.py` line 99. The committed rung programs lie "within r = 14 mm of the plate centre"
     (`process/README.md` lines 609-610), and the plate's center is about 30 mm off the axis, so their front half
     is 16 to 30 mm from it.
   - No tilt mount is in `parts.csv`, `fab/parts.py` or `cad/ft_model.py` (no hits). RD section 2, What to do 6
     (lines 615-627), section 6 row 13 (line 1273) and What to do 7 (line 1331); RD's table at lines 462-472 gives
     4.3 W into the core on the Ø40 bed with the 15 mm keep-out.
   - Why it matters: the software passes programs the README forbids, on a used laser. Laser-damage class by the
     audit's own rule, but due before the first track, not before Jan 4. The audit's new C-21 already asks for
     the same rung programs to be regenerated for the controller's limits: do both in one pass, and set
     `r_min_mm` to match.
3. **The collimator's beam diameter, 5 or 7.5 mm, decides the dump lens and the audit's own fix for C-08.** Open
   until the label is read at unboxing.
   - RD section 6, table at lines 1174-1182: on the Ø6 lens at h 120, a 5 mm beam puts 0.01 W on the rim centered
     and 0.09 W at 0.5 mm off; a 7.5 mm beam 3.8 W and 6.9 W. "±0.5 mm at h 120, and only with IPG's 5 mm
     collimator." Rows 7 and 8 (lines 1266-1267).
   - `shop/out/jan4.csv` line 19: conditional line "A35 alt" (Edmund #21-029, Ø9 mm), "only if the collimator
     reads 7.5 mm".
   - The audit's proposed check (README section C-08, "A version every party allows";
     `checks/dump_small_circle.json`, beam 2.36 mm at the lens) assumes the 5 mm collimator and does not say so. With 7.5 mm, the Ø0.5 mm circle's 0.02 W and 0.4 W do not
     hold and the lens order changes. Add it as a condition on C-08's fix and to the unboxing reads.
4. **Safety-kit numbers computed for a 300 W laser.** Partly fixed.
   - `day0/safety_kit.py` line 3 ("The laser is now the 300 W IPG YLR-300-AC") and `day0/safety-kit-numbers.md`
     ("Safety-equipment numbers at 300 W"); PR 294, `5c5478f8` and `4de8afe2`, both Dec 13. The laser bought is
     400 W.
   - AA EHS-02 (csv line 174, "inconsistent") and EHS-07 (csv line 179); RD section 6 row 5 (line 1264):
     "`day0/safety_kit.py` works at 300 W, the laser planned before Dec 18".
   - Fixed in part: `day0/safety-equipment.md` (PR 294, `83b7c326`, Dec 19) carries the 400 W figures from
     `shop/duck/safety_400.py`. The two kit files are unchanged.
   - Why it matters: same class as E-01 if the kit sheet goes to the Laser Safety Officer with the numbers sheet.
     At 400 W the eyewear's D LB6 rating holds the collimated beam only to 98 W, and the full beam only from
     0.51 m past the focus (0.44 m at 300 W).
5. **Cover slide: the order buys uncoated, the optics note says V-coated.** Open, and on the Jan 4 list.
   - `parts.csv` L8b and `shop/out/jan4.csv` line 228 (B0096): two Esco P140040, "uncoated", with the note "the
     optics reviewer's change file leaves it as the plan has it".
   - `process/out/ft1t3-optics.md` (PR 294, `5aaa85fe`) line 70, "Use a V-coated slide"; line 227, stack
     transmission 0.975; line 300, "590 kW/cm² from an uncoated slide's 13.5 W, 44 kW/cm² from a V-coated slide's
     1 W".
   - AA LAS-10 (csv line 11; README lines 103, 228, 235, 265): "inconsistent", consequence high. RD simulated with
     the uncoated slide (lines 396, 467, 518) and left the order alone, so the two reviews disagree and nobody
     decided.
   - Why it matters: 6 % less power at the plate than the analyses assume, and a 13.5 W ghost a face focused
     inside the beam tube. Not a hazard to people. Should-fix only because the slide is ordered Jan 4.
6. **T3 aperture margin: +2.2 mm in the CAD check, −0.84 mm in the optics note.** Open.
   - `cad/ft_checks.py` (PR 294, `9a10defa`, Dec 17): one scale factor for both mirrors; no two-pivot term.
   - `process/out/ft1t3-optics.md` lines 174-177 (`5aaa85fe`): the MK-02b flange's Ø88 bore is short by 0.84 mm
     at k2 = 0.60. RD section 2 (lines 434-449) and What to do 5 (line 613): "Add the two-pivot model to the
     CAD's aperture check (a CAD run, by Jan 11)".
   - Why it matters: 0.7 W on the bore at the T3 blanks' corners at k2 0.60 (RD line 449), more if k2 is lower.
     It touches only the T3 module. The beam tube is being redrawn for the Wiegmann anyway, so this is the cheap
     moment. Should-fix if T3 is in the first plan, else later.

### Lesser, one line each

- The S2 power ladder is written three ways: 50/100/200/400 W (`README.md` section 3.2 item 4), 10 to 100 % in
  ten steps (PR 508 `commissioning/README.md`), and 10/25/50 % (PR 505's receiving procedure, PR 563). RD row 11
  (line 1270): "Pick one ladder and beam pattern". Open; belongs in C-08's rewrite.
- `README.md` section 3.2 item 4 (PR 294, `57e3c952`) carries both the old dump placement (lens about 140 mm
  above the focal plane) and the corrected one (120 mm, target 137 mm or more below). RD row 7 (line 1266): "h 140
  collides with the slide holder; stand and holder not drawn". Open.
- MK-05 has two more differences than the countersinks in C-15: the model is 39.60 mm across against Ø39.80
  0/−0.025 on the drawing, and the top face is blasted on the drawing but "as machined" in the typed note (RD
  lines 656-662). RD prices the first at nothing and the second at a blast cabinet. Not re-checked beyond the
  hold in `bought.csv`.
- `budget-35k/adds.csv` A12 (`c1cb8fcd`) still buys two normally open switches; the Jan 4 list splits it into one
  DW-AS-623 and one normally closed DW-AS-624 for over-travel (`shop/out/jan4.csv` lines 381-382; RD section 7).
  Right on the list, stale in the budget.
- PR 510 `control/ftctl/hw/zaber.py` line 55 passes a speed to the move command, which needs stage firmware 7.25
  or later (RD lines 1425-1440, and line 1531: "Not done"). Open; a used stage may be older.
- `control/custom-pcbs/README.md` line 320 says "bought barrel-jack pigtails" where the stage's supply has a
  2-pin terminal plug (RD section 7). Open.
- The dump's own flow switch (L11) moved to the tap-water line with no part chosen (`cooling.csv` line 19), to
  be read by an ftctl S2 mode that is not written (RD row 10). Open.
- `control/README.md` line 495 assumes PL d; PR 500 `install/safety-pl.md` line 19 says "As drawn, the lid,
  beam-tube and E-stop functions reach PL c, not PL d" (AA `out/open-prs-design.csv` line 52). For the safety
  audit; the relay that would close it is on no list.
- Not re-checked on the heads, from AA only: circuit B's peak written as 15.2, 14.4 and 14.0 A (THM-16, csv line
  102); bom-full's 16 AWG heater legs against PR 500's 20 A F1 (THM-18, csv line 104; near E-09a); frame target
  60 Hz against PR 562's 25 Hz (README line 440); no room sensor for the dew-point check in PR 510's `now_set()`
  (`out/open-prs-design.csv` line 59); the same two part numbers used by PR 484 and PR 562 (RD section 4).
- Gone: AA's conflict over the room oxygen monitor. Its rows are now the same on PRs 294, 517 and 562.

## (c) Where a review says an audit finding is wrong, settled, or should change

No review says a must-fix or should-fix finding is wrong. The corrections below are to numbers and wording.

1. **The cap (L01, M4; README sections "C-02, L01, E-14" and "M1, M2, M4").** The audit says the CW-6000 "fails
   the cap by $40 on PR 294 alone". RD says about $400: "This review's changes then cost about $1,190 more with the CW-6000 (about
   $400 over) or about $390 more with the CW-5200 (about $400 left)" (line 74; also lines 54-55 and 1067-1068).
   `shop/out/jan4-totals.json` (PR 294) agrees: the list's total is about $1,260 above its total before the
   review's change files, against $787 of headroom. The difference from the audit is about $390 to $460 of
   changed lines that are on the Jan 4 list but in no `adds.csv` row, so `budget.py` does not count them. The
   same amount comes off each merged-cap figure in M4, unless some of those lines repeat what PRs 500 and 506
   add (not checked). L01's fix should read "find about $400 or take the CW-5200".
2. **L20's lead time.** The audit says the screw kit "has the piston's longest lead (8 to 12 working days), so a
   wrong length costs two weeks" (README section C-13; `ledger/README.md`, L20). RD line 174: "Its slow line is
   A14, StepperOnline's motor cable from China at 8-12" days. `shop/jan4_v2.py` line 54 says the same (PR 294),
   and `shop/out/jan4.csv` gives the screw kit (A07) and rails (A08) "lead 2-5 working days". A comment on line
   13 of `jan4_v2.py` is the likely source of the mix-up. A wrong length costs about a week and about $100. The
   fix still belongs on Jan 4; the rating rests on the tall module, not the lead.
3. **L04's "no file says what inlet it has".** `parts.csv` L1 (PR 294, line 2) lists the rear panel from the
   listing photos, ending "2 fuses and the C14 inlet", and RD line 1675 uses it: "the laser has an IEC C14 inlet
   (`parts.csv` L1, listing photos)". The audit's own E-02b and E-12 cite the same row. So the molded cord is the
   current one, pending the unboxing check, and PR 500's "The laser's input is a terminal block" is the stale
   statement.
4. **C-03 is narrower than written.** PR 510 `control/ftctl/hw/zaber.py` lines 32 and 55 (`a98a1630`) clamp
   every move to the stage's 26 mm/s (`velocity=min(speed or self.vmax, self.vmax)`), so the return is already
   limited on the real stage. The unclamped `return_speed` only makes planned layer times too short. AA's note on
   PR 510 says the same of the spread speed. "Later" stands.
5. **C-14's fix may be the wrong way round.** AA GAS-18 (csv line 73) and `areas/GAS-notes.md` line 60 treat
   2 L/min (dwell between scans) and 5 L/min (cool-down, 0.8 h) as two design settings, and the argon budget
   uses both. PR 294's `config.py` comment says the 5 L/min "keeps the box at +5-10 mbar while cooling". So the
   finding is that PR 506 has no 5 L/min path, and setting `idle_flow_Lpm` to 2.0 changes the cool-down, which
   someone should decide.
6. **C-11's ratio.** AA GAS-09 computes 7 times (0.099 against 0.014 L/min); the audit 6.2 times. Say "6 to 7
   times".
7. **C-08's proposed fix against rule 13.** The audit's version runs four loops in one 63 ms gate. That is inside
   the firmware's 67.77 ms and the board's 75 ms, but over the "50 ms or less" of PR 505's rule 13, which RD
   applies to the circling route (line 1330). Three loops at 100 mm/s take 47 ms and meet all three. See also
   (b)3 for the collimator.
8. **C-08a's radius.** RD puts PR 508's circle at 3.1 to 3.6 mm radius at the lens (line 1261); the audit at 3.0
   to 5.0 mm. The conclusion is the same.
9. **E-01.** AA agrees and adds two things: the 500 ms is from IPG's guide for the 24-pin generation, "this 2015
   EOS OEM YLR-400-SM-EOS unit not read" (CTL-02, csv line 234), and a test for it, "Laser emission-off time when
   the lid interlock opens, at low power" with a photodiode and scope (README line 123). The sheet should say
   515 ms is the guide's figure until timed.
10. **E-03a to E-03c are fixed where the order is placed.** `shop/jan4-changes/power.csv` (PR 294, `eb680683`,
    Dec 19) has the 12 x 20 AWG cable, the two DB-25 male, the DE-9 female and the DA-15 and BNC lead. What is
    left is `bom-full/order-rows.csv` B0043 to B0049 (`8bca4e2b`) and, for E-03a, PR 506's cable table, which is
    the one a person would build from.
11. **C-02 and L01: `adds.csv` A06 is stale on purpose.** RD "Left for Sterling" (lines 2286-2287): it "waits on
    Boss's answer and on the cap". A39's 45 psi and `decisions.csv` L10w have no such reason.

## Not checked

- RD's Jan 4 table body (lines 2034-2174), `shop/duck/out/` and `shop/out/questions-dec19.md` were searched by
  keyword, not read through. AA's `recompute/*/result.md`, `recompute/COMPARISON.md`, `areas/*.csv` and
  `out/ranked.csv` likewise (the README's ranked tables were read).
- No script was rerun. The cap correction in (c)1 is arithmetic on `jan4-totals.json` and RD's text, and the
  overlap between the list's added lines and what PRs 500 and 506 add was not measured.
- PR 556's firmware limits (zero-length marks, the 300 W ceiling, 67.77 ms) are taken from the audit, not opened.
- Whether PR 508's coupon programs meet the 30 mm rule in (b)2 was not checked, only PR 294's rung programs
  and keep-out.
- The audit's files changed three times while this was written (C-08e and C-08f, then C-20, then C-21a and
  C-21b). Labels match the 73 rows read at 00:04 UTC on Dec 29. C-21's own check
  (`checks/programs_vs_controller.py`) was not rerun.
