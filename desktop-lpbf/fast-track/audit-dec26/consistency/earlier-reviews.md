# Against the earlier reviews

The cold report was pushed at 23:35 UTC on Dec 28 (commit `4faf3e47`) before any of these was opened; the leaks
in that rule are listed under "Cold rule" in the [README](README.md). After that push two helper agents read
the four reviews and labeled every finding, and I followed up at source everything they said the cold pass had
missed or got wrong. Their tables and notes are in [`reviews/`](reviews/); the joined label for each id is in
[`earlier-reviews.csv`](earlier-reviews.csv) and in the last column of [`contradictions.md`](contradictions.md).

| Short name | What | Where |
|---|---|---|
| Dec 19 review | the review of the Dec 18 purchases and the Jan 4 list, 2,292 lines | `shop/rubber-duck-dec18.md`, `shop/duck/`, PR 294 |
| assumptions audit | 271 design assumptions, each marked confirmed, inconsistent or open (Dec 18) | `assumptions-audit/`, PR 561 (`7df1093a`) |
| ablation study | which parts could be removed from the machine as drawn on Dec 17-19 | `ablation/`, PR 564 (`1edb6501`) |
| system review | what plugs into the scan controller board, sequences and people (Dec 25) | `control/scan-controller/study-rev-a1/review/system/`, PR 653 (`43c39a4`) |

## Counts

A finding is "new" only if none of the four has it. One exception, added Dec 29: four of the box rows (C-01a, c, d
and f) are labeled known because the Dec 12 chamber study (`../pareto/chamber/`), which is not one of the four,
had fitted the Wiegmann into the model; the cold pass had not found it. Where a review had part of a finding, the label is "known,
still open" and the note says which part is new.

| Rating | Rows | New | Known, still open | Known, partly fixed | Known and fixed |
|---|---|---|---|---|---|
| Must-fix | 8 | 1 | 6 | 1 | 0 |
| Should-fix | 38 | 16 | 21 | 1 | 0 |
| Later | 54 | 31 | 17 | 6 | 0 |
| Merge items M1 to M7 (in [`merge/`](merge/README.md)) | 7 | 5 | 2 | 0 | 0 |
| All | 107 | 53 | 46 | 8 | 0 |

One row also carries "an earlier fix for it looks wrong" (C-08a, below).

Nothing is labeled "known and fixed": no finding that an earlier review raised has been closed on every head.
Eight rows are partly fixed. Six are partly fixed the same way: the Dec 19 review's change files for the Jan 4
list (`shop/jan4-changes/*.csv`, PR 294) carry the right value, and the budget files, the full parts list, PR 506's
wiring tables or the control code still carry the old one. The other two moved on Dec 25-26 inside the scan
controller's own branches and nowhere else: the rule to measure the laser's gate input before plugging in (C-27,
PR 653) and the heartbeat's source (C-29, PR 556).

**What the counts say.** Of the eight must-fix rows, seven were known before this audit: the power check (the
Dec 19 review, section 6: "S2 is written two ways that contradict, and neither can run as written", to be
settled by Dec 30), the Laser Safety Officer sheet (the assumptions audit's EHS-10, Dec 18), the keep-out
round the lens axis (the Dec 19 review, section 2) and the gate's level into the laser (the system review,
Dec 25). On the first three nothing on any head has moved in nine or ten days. The reviews are finding the right
things; the findings are not reaching the files. Each has a date in the review that raised it, and no owner.

What is new in this audit is mostly what only a comparison of branches shows: the box (C-01, C-20: no earlier
review knew of the Wiegmann, and the hole lists were never set side by side), what the merge does to ids and row
numbers (M1, M2), the stale Jan 4 list after the open PRs (L02, L05 to L08), the chiller's model in the
electrical files, and the 300 W ceiling against the power check and the ladder programs (C-08e, C-21b).

## Earlier conclusions I think are wrong

1. **System review, row C1: "The dump circle as one loop a gate"** (`7-changes.md` section 7a; `5-software.md`
   point 16). It keeps PR 508's Ø10 mm circle and cuts it into gates. The review never mentions the Kentek dump
   or its lens. With the lens, that circle puts 73 to 100 % of the power outside the lens's clear aperture
   ([`checks/dump_circle.py`](checks/dump_circle.py)); the Dec 19 review had already said so (its section 6,
   table row 2: "it would sweep the lens's rim and mount"). The controller does accept the list, as the review
   says; the list is wrong for the dump. Do not apply C1.
2. **Withdrawn on Dec 29.** I had called the Dec 19 review's same-size box swap wrong (line 222: delay "0 if in
   hand by Wed Jan 20"; What to do 5: "buy an in-stock 16 x 12 x 8 stainless NEMA 4X box on Jan 4"). By the
   Wiegmann's own STEP, which I measured on Dec 29 ([`checks/wiegmann_step.json`](checks/wiegmann_step.json)),
   the body, the walls and the stud pattern are the Saginaw's, and the repo's Dec 12 chamber study
   (`../pareto/chamber/`) had already fitted this box into FT-1's model with three changes. I had not found that
   study: it is outside `fast-track/`, where I searched. The swap still leaves work the review does not list
   (the feet and the frame, the door program's zero, the stud collars: C-01b, c and e), a day or two of
   redrawing. That is an open item, not a wrong conclusion.
3. **Dec 19 review: the parked-beam route for S2, and its 5 to 10 W centering shot** (summary row 6; section 6
   rows 9 and 10). Written before the scan controller board replaced the RTC card. Through the board a beam
   cannot be parked with the laser on: its firmware refuses a mark shorter than one bit and any run whose travel
   over its gate-on time is under 100 mm/s, and the board ends any gate after about 0.1 s
   ([`checks/dump_circle_controller.py`](checks/dump_circle_controller.py)). The laser's floor is 40 W, so there
   is no 5 to 10 W shot either; the same energy is a few short gates at 40 W. What survives of that route is its
   aim (the beam on the lens's center), which a 0.5 mm circle meets.
4. **Assumptions audit, CST-25: "margin 2-3 weeks"** between first firing and the laser's return window. By the
   Jan 4 list's own later schedule (`shop/out/late-dates.json`) full power is Jan 25 to 27 and the window closes
   about Jan 27: 0 to 5 days, which is also the Dec 19 review's figure (C-16).
5. **Assumptions audit, THM-15: the 15 A request for the laser's circuit is "confirmed" as compatible.** PRs 500
   and 506 say 20 A after the Dec 17 walkthrough, and the Dec 19 review says a 20 A breaker was requested. What
   was asked of Facilities is written two ways (E-02).
6. **Dec 19 review: "PR 510's `DEVICES_NOW` ... fix that once merged"** (lines 1436-1437). PR 510 uses the
   as-bought set only with its `--now` flag (`control/ftctl/config.py` line 501 still defaults to the X-VSR20A),
   so a plain start after the merge still refuses the stage that was bought (C-17).
7. **Ablation study: verdicts that rest on parts since replaced.** Its thermal case for removing the Macor break
   is simulated on the Zaber piston stage; its screw counts are for the EKSMA dump's mounts; "the chiller bought
   now stays" when no chiller is bought. These are unsupported for the machine as bought, not shown wrong.

Two more are stale in the safe direction and need no action: the system review's return-window dates (written
for a later delivery), and the assumptions audit's rows that treat the CW-6000DN chiller as bought.

## The system review's items, tested at source before they went in

The second helper listed what the Dec 25 system review has that the cold pass lacked. Because an agent handed a
claim tends to confirm it, a third helper was told to refute each one on today's heads (it checked 151 quotes and
58 commit stamps by script); I then read the quoted lines myself for everything I carried into the report.

| Claim from the system review | Verdict at source | Where it went |
|---|---|---|
| The percent-oxygen transmitter is deferred, and the supervisors cannot start without it | confirmed. Only PR 562 has the path without it, and PR 562 has no driver for the board | C-26, should-fix |
| The board's 12 V gate goes into an input nobody has measured, and nothing says to keep J3 unplugged | holds in part. The level and the unmeasured input hold. PR 653 now says "before J3 is plugged" inside the board's review folders; no procedure or receiving sheet does, and one bench list drives the input at 12 V before measuring it | C-27, must-fix, worded for what is still missing |
| Every build needs a press of PERMIT RESET, and the button is on no list | confirmed | C-28, should-fix |
| The heartbeat's source and its cable are on no list | holds in part. PR 556 made the beat on Dec 25; its Pico, lead and hub are on no list and its wire has no source on PR 506 | C-29, later |
| The safety sheet says the list "stops in hardware", and its hazard distances are √2 short | confirmed, both. Recomputed: 162 m becomes 229 m | C-30a and C-30b, with E-01 |
| Two DE-9 leads (the head's ±15 V and the serial adapter) can be swapped | confirmed for the adapter and the extension; the gender of the laser's own port is in no file | passed to the wiring audit |
| The ±15 V supplies' ripple is twelve times what SCANLAB asks | holds in part. Mean Well's 120 mV is on its sheet; SCANLAB's 10 mV was found only for a sibling head | passed to the optics audit |

The ablation study's verdict M4 ("No exhaust percent-O2 transmitter ... remove", worth about $550 of later
spending) holds only with PR 562's software change (C-26).


## In the earlier reviews, inside this topic, and missed by the cold pass

Each was checked on today's heads before it went into the report.

| Id | From | What | Rating here | How I checked |
|---|---|---|---|---|
| C-22 | Dec 19 review, section 2 | keep-out round the lens axis: 30 mm in the process README, 15 mm in the software | must-fix, before the first track above 50 W | the two values on all 14 heads; my own count of each committed program's length inside 30 mm |
| C-21a | PR 556's README; system review S12 | the controller refuses the coupon and T3 programs | should-fix | my own run of the controller's rules on every layer: the same counts to the layer |
| C-23 | assumptions audit LAS-10 | cover slide bought uncoated, optics note says V-coated | should-fix, by Jan 13 | both files; the reflection recomputed from the glass's index |
| C-24 | Dec 19 review, section 5 | the cooling flow switch is still drawn in the head's return, where the flow is under its set point | later | both files; 0.5 gpm against the branch's 1.2 L/min |
| C-25 | Dec 19 review, section 2 | T3 bed: the flange's bore is 0.84 mm short at the low end of the head's scale factor; the CAD check uses one factor for both mirrors | later (T3 only) | both files; not recomputed |
| in C-08 | Dec 19 review, section 6 | the collimator's 5 or 7.5 mm beam decides the dump's lens | condition on C-08's fix | recomputed: 3.8 W on the Ø6 mm lens's rim with a centered 7.5 mm beam, the review's figure |
| in C-15 | Dec 19 review, section 3 | the MK-05 discs differ three ways (diameter, countersinks, blasted face) | in C-15 | re-parsed the Dec 19 STEP: Ø39.80 and three countersinks |
| C-26 | system review; PR 505, PR 517 and PR 562's own notes | the percent-oxygen transmitter is deferred and the supervisor needs it | should-fix | my own count over 14 heads of which branch has which of the three pieces |
| C-27 | system review S6 | the board's 12 V gate into the laser's unmeasured input | must-fix, before the laser is first connected | the five places read; the current into a 50 Ω or a 5 V input calculated |
| C-28 | system review; PR 556's README | PERMIT RESET: a station button that is on no list | should-fix, Jan 4 | the station's holes on PR 506 and on the Jan 4 list; PR 505's rule 14 |
| C-29 | system review S10 | the heartbeat's Pico, lead and hub on no list | later | the wire list and the purchase lists |
| C-30a to c | system review; `../pareto/safety/` | three more wrong statements in the safety package | later, with E-01 | recomputed the hazard distance two ways |
| C-32 | Dec 19 review, section 6 (lines 1164, 1266, 1299) | the Kentek dump's stand and its lens holder are not drawn; the review asked for them drawn by Jan 6 and made by Jan 11 | should-fix, by Jan 6 | built every piece on four heads: the only stand (PR 517's MK-31) is for the EKSMA dump; no file under `cad/` or `fab/` on 14 heads names the Kentek; Kentek's page |

Lesser items the reviews have that I did not carry into the tables (one line each, not re-checked unless it says
so): `budget-35k/adds.csv` A12 still buys two normally open switches where the Jan 4 list splits them into one
normally open and one normally closed (checked); PR 510's stage driver passes a speed with each move, which needs
stage firmware 7.25 or later on a used stage; `control/custom-pcbs/README.md` says barrel-jack pigtails where the
stage's supply has a 2-pin plug; the dump's own flow switch has no part chosen; PR 294's README carries both the
old (140 mm) and the corrected (120 mm) height for the dump's lens (checked); the safety level is PL d in
`control/README.md` and PL c in PR 500's `install/safety-pl.md` (for the safety audit); circuit B's peak is
written as 15.2, 14.4 and 14.0 A; the frame's target is 60 Hz in one place and 25 Hz on PR 562.

## Where the comparison corrected the cold report

Each is fixed in the report and marked where it stands.

| What the cold report said | What is right | Found by |
|---|---|---|
| C-08's fix: a 0.5 mm circle at 100 to 200 mm/s, gates of about 60 ms | 100 mm/s is refused by the controller (`RUN_SLOW`); 200 mm/s in 8 to 12 segments is accepted; five loops a gate is 49 ms | the system review's measured 40.7 ms loop, then my own run of the controller's rules |
| C-08's fix: shrink the S2 field to about Ø1 mm | that field is also the burned calibration grid's; the dump list needs its own limit | the system review's table; `xy2.py` lines 552-557 |
| C-08's fix: a limits block with a higher ceiling for the top steps | the block can be rewritten only with the board's SERVICE jumper fitted | `PROTOCOL.md` lines 18 and 137 |
| L20, C-13: the screw kit has the piston's longest lead, 8 to 12 working days | 2 to 5 working days; the 8 to 12 is the motor cable's | the Dec 19 review, line 174; `shop/out/jan4.csv` rows A07, A08, A14 |
| L04: no file says what inlet the laser has | `parts.csv` L1 reports a C14 inlet from the listing's photos | the Dec 19 review, line 1675 |
| L01, M4: the larger chiller fails the cap by $40 on PR 294 alone | by about $500: about $460 of Dec 19 change lines are on the Jan 4 list and in no `adds.csv` | the Dec 19 review, line 74; `shop/out/jan4-totals.json` |
| C-14: set the idle flow to 2 L/min | 2 L/min (between scans) and 5 L/min (cool-down) may be two settings; PR 506 has no 5 L/min path | assumptions audit GAS-18 |
| E-03a to E-03c rated should-fix | later: the Jan 4 list's change file already has them right | the Dec 19 review, section 8 |
| C-15: one difference on the MK-05 discs | three | the Dec 19 review, section 3 |
| "Checked and found consistent": the transmitter's deferral reads the same in the ledger and in PR 517 | true of the ledgers only; the supervisor cannot purge without the transmitter (C-26) | the system review, then the code on PRs 556, 510 and 562 |

One more correction was my own, before the comparison: C-01b (the Wiegmann's stud pattern), in the README.

## What this audit found after the comparison that no review has

Checks I wrote on Dec 29 while the helpers worked, all runs of the repo's own drawing code with my comparison on top:

- **Which made parts follow the box (C-01f).** `fab/parts.py` built 79 pieces with the door's height and the
  wall's gauge changed ([`checks/box_sensitivity.py`](checks/box_sensitivity.py)). Two pieces follow the door's
  height millimeter for millimeter (MK-02e, MK-10a); the Jan 4 list buys one of them cut outside. No earlier
  review asks which parts a different box changes.
- **MK-02e is drawn two ways (C-31).** The same run on PR 294's head and on PR 504's shows PR 294 still carrying
  the "NOT RESOLVED" note that PR 504 settled on Dec 17.
- **The frame's cuts and the gantry (C-01c).** The same script with the support rails moved under the Wiegmann's
  feet (9.50 in. apart in place of 10.50): `fab/parts.py` refuses to build, because the gantry's head flange
  plate takes its length from the rails' spacing. A 3 mm foot under the box changes three of the frame's cut
  lengths by 2 to 3 mm. No earlier review ran the drawings against another box.
- **Every made piece on the four heads whose drawing source differs**
  ([`checks/pieces_by_head.json`](checks/pieces_by_head.json)): PRs 504, 511 and 517 change ten pieces between
  them. That run is how the dump stand turned up (C-32: PR 517's MK-31 is for the EKSMA dump; the Dec 19 review
  had already asked for the Kentek's stand and lens holder, so that row is "known, still open"), and the beam
  tube's stock (C-33, new: PR 504's lathe programs are for a tube that is not stocked, and the list buys a
  thicker one).
- **The committed STEP files against their source (C-34, new)**
  ([`checks/committed_geometry.py`](checks/committed_geometry.py)): of the 28 cut-outside rows on the Jan 4
  list, one piece's only committed file is not the piece the source draws (MK-09d, 72 mm wide against 95 mm).
- **The vent before the lid opens (C-35, new).** Following C-26 into the gas design: the timed vent that replaces
  the transmitter's reading is 28 min in PR 562's supervisor and "at least" 19 min in PR 505's procedure, and
  both rest on 10 L/min of air that nothing in PR 506's gas design moves or meters. PR 505 asks EHS how long
  (question EHS-O4); nobody asks what pushes the air.
- **The trace oxygen analyzer's signal (C-36, new; found Dec 29 by reading the maker's manual).** The software
  and the cable read its 4-20 mA on one fixed 0 to 10,000 ppm scale; PR 517 expects a three-range unit and builds
  "on its 0-1,000 ppm range". The maker's manual says a three-range unit changes range by itself and scales its
  current to the range in use. The assumptions audit's GAS-24 has the nearest item: the listed unit's range is
  unknown, and the 10,000 ppm range is good to ±100 ppm. It recommends a three-range unit without the range
  signal that unit needs.
- **The relief's hole in the door (C-37, new; found Dec 29).** PR 506 places it "50 mm from the back edge" and
  asks for it to be checked against the CAD before cutting. No review or branch ran that check. Run on the
  repo's Saginaw model and on the Wiegmann's STEP, the hole lands on the door's gasket on both, and on the
  Saginaw it removes the door's ground stud ([`checks/relief_hole_on_door.py`](checks/relief_hole_on_door.py)).
- **The head's return window (C-16): an earlier review was right and this audit's first pass was not**
  (retry run). The system review (PR 653) gave the head's eBay window as Jan 21-25. The first pass set that
  aside because the head was delivered Dec 28 ([`reviews/notes-system-ablation.md`](reviews/notes-system-ablation.md)
  lines 52-53). But eBay counts a late package's 30 days from its estimated delivery date (its Money Back
  Guarantee policy; PR 563's `shop/returns.md` item 6 says the same), so by `bought.csv`'s Dec 24 estimate the
  head's window closes about Jan 23. PR 620's storyboard has Jan 21-25 too.
- **PR 506's own drawings against the model (C-38 to C-44, new; found Dec 29 by the retry run, from the first
  attempt's last helper, each re-checked).** The reviews count the beam-tube switches (L08) and list the window
  ring's 67L075 switches as a part (the assumptions audit's CTL-18); none places them. The switch bracket that
  PR 506 hangs under the lens collar stops the door at 8 to 10 deg of the 21 the bed swap needs, and its taps
  land in air or in the beam bore (C-38); the window ring's two taps are under the flange (C-39); the relief
  cap's screw holes are wider than its wall (C-40); the earth stud sits in the panel's own stud hole (C-41); the
  list's stack-light plate is the old hole set (C-42); and PR 500 and PR 506 each leave the UPS's gland to the
  other (C-43); the camera's new gland hole in the cabinet's bottom lands on the cabinet table's rail (C-44). All
  later ([`checks/pr506_drawings.py`](checks/pr506_drawings.py)).
- **The frame's cut lengths (C-45, new; retry run).** No review compares `parts.csv`'s E4 text (posts 2 x 760
  and 2 x 561 mm) with the model-generated BOM (2 x 753.2 and 2 x 561.0), which is what the Jan 4 list orders. Later.

## Not checked

- The Dec 19 review's Jan 4 table body (lines 2034-2174) and `shop/duck/out/` were searched by keyword, not read
  through. So were the assumptions audit's `recompute/` results and `areas/*.csv`, and the system review's
  `2-sequences.md`, `5-software.md` and `6-people.md` beyond the passages cited.
- No earlier review's simulation was rerun, except that my own runs reproduce three of their numbers (the 40.7 ms
  loop, the refused-layer counts, the 3.8 W on the lens's rim).
- The ablation study was read through its README, tables and candidate list, not line by line.
