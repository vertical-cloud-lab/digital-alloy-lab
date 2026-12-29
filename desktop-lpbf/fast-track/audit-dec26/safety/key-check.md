# Key check: the loose-key fault row, and F1's credit to PR 500

**Where this file comes from.** Written by a helper agent in the seventh pass (about 4:20 to 4:27 elapsed), from a
brief that gave it two things I had found late and asked it to check both against the files, and to say where my
proposed wording was too strong: (1) a single fault missing from the fault table, a guard switch's key that comes
loose and stays in the switch; (2) how much of F1 the design's own PR 500 already says. It is the helper's text,
unedited except for the paths in the next paragraph and this note. I checked its quotations against the files
before acting on it (PR 500's `install/safety-pl.md`, `control/ftctl/commission.py` at 499a3a4 and on PR 510, PR
505's operating procedure, PR 506's bench tests and drawings): all hold. PR 510's copy of the proof test, which the
helper did not open, is the same as the base's. What it led to: correction 19, fault row 38 and one hand-off item
in the [`README.md`](README.md).

Paths: `B/` = `desktop-lpbf/fast-track/` at 499a3a4 (PR 294's head); `500/`, `505/` and `506/` = the same folder on
PR 500 (7fdcf98), PR 505 (59cf1d8) and PR 506 (2837a3a); `AUD` = this folder's [`README.md`](README.md) as it stood
at commit ac62e06a, before this check's corrections went in (its line numbers have moved since).

## Verdict

The loose-key fault is real, it is a single mechanical fault that closes both channels of one switch at once, and
the audit's fault table does not have it (nor does any design file or any of the four earlier reviews). The proposed
row is right in substance but too strong in two places: "seen by nothing" should be "seen by no device", and "found at
the next daily proof test" is not supported, because the test as coded and as written in the SOP opens "the beam tube"
as one device, so the other half-shell's switch can hide the fault. On F1, the audit under-credits PR 500 §7: the
515 and 1,015 ms, the ISO 14119 rule, the opening-time measurement, the guard lock and the slow-release fastener are
all there already, for the lid. What is new in F1 is that the half-shells open first, so PR 500's check and both fixes
are aimed at the second guard; plus the LSO sheet's 20 ms (PR 561 and PR 653's, as the audit says), the hand-travel
arithmetic, the tool-screw option and the Jan 4-6 deadline.

## Question 1

**a. One key per half-shell, in series, each shell can come off alone: yes (in PR 506's design).**
- `506/wiring/make_drawings.py` 357-359: "Two D4NS-4CF, one per half-shell: each key rides on its own half and leaves
  its switch along +-x as the half slides out ... their NC contacts run in series, channel by channel."
- `506/wiring/cores.py` 134-135: "the two beam-tube switches (one per half-shell) and the four 75 C switches, per
  channel in series"; 140-141: "both switches sit on the fixed bracket under the lens collar ..., so only their keys
  leave with the half-shells".
- `506/wiring/drawings/README.md` 244: "switch 1 (upper) head toward +x takes the +x half's key; switch 2 (lower)
  head toward -x takes the -x half's key".
- `506/wiring/BENCH-TESTS.md` 39-40: "Take off each half-shell alone, the other in place. The G9SE's channel LEDs ...
  go open each time." So one shell off with the other on is an expected state.
- `500/install/safety-pl.md` 17: "**two** D4NS switches on the beam tube, one on each half-shell"; 81: "two
  D4NS-2CF, one on each half-shell, in series (PR 506's J1)"; 93-94: "PR 506 gives each half-shell its own D4NS,
  both on a fixed bracket under the lens collar, so only their keys leave with the halves."
- `B/cad/README.md` 380: "each half-shell of the beam tube's center section slides clear of its own width plus 5 mm";
  920: "each half-shell slides straight off sideways with no lift". `B/fab/README.md` 1220: "two half-shells with 2
  toggle clamps".
- Nothing makes them come off only together. Capturing them is only a proposal: `500/install/safety-pl.md` 37, "the
  tube's half-shells are captured so one can't come off before the other, and one D4NS sees the first"; line 312
  lists it as open ("two as wired"). Note: with that route one key would carry the whole tube, so a loose key would
  free both shells with the chain made.
- Two caveats. (1) The base at 499a3a4 has one tube switch, not two: `B/cad/README.md` 1298 "one direct-opening Omron
  D4NS-2CF tongue switch per guard ... on the lens collar for the beam tube", 389 "still an envelope";
  `B/bom-full/out/recount.md` 48 "the beam-tube switch's key is not drawn". The three-switch chain is PR 506's
  (`506/wiring/README.md` 362-363). (2) A stale comment in `506/wiring/make_drawings.py` 15 and 354 still describes
  "a sliding keeper carrying the key, two tabs on the shells" (one switch seeing both shells); the function under it
  and the drawings are the two-switch version.
- Not checked: where the two toggle clamps sit, and whether one shell can slide with a clamp still closed.

**b. Fastening: ordinary screws and a spring washer; no thread-lock, one-way or tamper-resistant screw, pin or rivet.
No file names a loose or broken key as a fault.**
- Tube: `506/wiring/drawings/README.md` 259, key arm "3 mm 5052-H32 sheet, 20 wide, bent 90 deg · qty 2 ... base on
  the half-shell's outside near the +y seam (two M3 countersunk into M3 taps in the 3.5 mm wall, high-temperature
  epoxy under the base for the curve); arm out to the switch's head, the D4DS-K1 key on its end"; 265-266: "M4 tap:
  the D4DS-K1 key (15 pitch), 2.4-2.8 N m with a spring washer".
- Lid: same file 235-237: "M4 x 0.7 tap: the key's two slots (15 pitch), M4 x 6 pan + lock washer"; bracket to the
  door by "M4 into a closed-end rivet nut in the door's top: slotted 10 mm".
- `506/wiring/BENCH-TESTS.md` 31-33: "Mounting checks (source: Omron's torque table and its M4-and-spring-washer
  instruction): ... key screws 2.4-2.8 N·m". Base: `B/bom-full/out/recount.csv` 25, M4 nylon-insert lock nuts,
  "lid key (6)".
- Searches for tamper, one-way, security screw, thread-lock, Loctite, and loose/broken/detached near the key, over
  the base, PRs 500, 505, 506, 556, 561, 564, 653 and the audit: no hit. Nearest things are about deliberate defeat:
  `505/procedures/06b-service.md` 32 "never block a tongue switch closed"; `506/wiring/BENCH-TESTS.md` step 1.6
  (a screwdriver in place of the key is rejected); `AUD` 1230 "Interlock defeat. The procedures forbid it in three
  places".
- So three ways to the fault exist as drawn: both M4 key screws back out of the arm; the arm's two M3 screws and
  epoxy let go of the shell (arm and key stay behind); the key's blade breaks.

**c. The daily proof test exists, but as coded it would not reliably find a key left in a tube switch.**
- `B/control/ftctl/commission.py` 174-188 (PR 556 does not change this file):
  `def chain_proof_test(sup, devices=("estop", "key", "lid", "beam_tube"), ...)`, docstring "Daily: with the laser
  off, each device alone opens the chain (SAFETY_OK drops), then the chain re-arms"; loop: prompt
  `f"open the {dev} alone"`, `dropped = sup.wait_until(lambda: not sup.snap["SAFETY_OK"], timeout, poll=0.2)`,
  `out.append(dict(device=dev, opened_chain=dropped))`. The tube is one device, the pass is "SAFETY_OK dropped", and
  the result is only returned.
- `B/control/README.md` 421-423 (same text in PR 556's `control/README.md`, line 429): "open the E-stop, the key,
  the lid and the beam tube one at a time". `505/procedures/06a-operating-sop.md` 89-90: the same four, "each must
  drop SAFETY_OK on its own".
- `500/install/safety-pl.md` 68-71: "the daily proof test (`commission.chain_proof_test` opens each device on its
  own) ... With two tube switches it must open each half-shell on its own."; 311: "in `commission.py`; logging and an
  `arm` precondition not yet written; with two tube switches it must open each half-shell alone | the supervisor run".
  So PR 500 states the need and lists it as not done.
- Result: if the operator slides the good shell first (or both), SAFETY_OK drops and the step passes; the key left in
  the other switch is masked. It is found only when the faulty shell is taken off alone with the other in place,
  which today only PR 506's one-time check does (`506/wiring/BENCH-TESTS.md` 39-40).
- No device sees it either: all three contacts follow the key. `506/wiring/BENCH-TESTS.md` 41-44: the tube monitor is
  "the two NO contacts in parallel ... on with either half off", and "each NO (33-34) is closed with the key
  **out**", so a key left in reads "closed" there too; the relay sees no channel mismatch
  (`500/install/safety-pl.md` 176).
- My inference, not checked further: the lid cannot be opened alone at all, since "The lid can't open until the
  tube's half-shells slide off" (`500/install/safety-pl.md` 21-22), so the test's "lid alone" step cannot show the lid
  switch dropping a made chain. A key left in the lid switch is therefore latent, but also harmless by itself: the
  tube switches have opened first.
- `day0/safety-equipment.md` (base) 75 and 92: "open each device in turn and time the drop (< 500 ms)"; "the daily
  chain proof test, 'with the laser off'". Nothing about each half-shell alone.

**d. PR 500's row, and the earlier reviews.**
- `500/install/safety-pl.md` 309, in full: "| ISO 13849-1:2015 Table C.1, Table 7, Table 11 and Annex F values;
  ISO/TR 24119's table; ISO 14119's PL d cap with one actuator | secondary sources (paywalled standards) | a licensed
  copy, at validation (ISO 13849-2) |".
- What the document does with it: nothing more. It is one row of §8 "Assumptions and what is open", a borrowed value
  to confirm from a licensed copy. The cap appears nowhere else in the note (the only other ISO 14119 line is 289, on
  guard locking), and `500/install/pl_calc.py` has no such term (its `CAP_Y = 100`, line 29, is the MTTFd cap; its
  only fault-exclusion remark, line 216, is the key switch's jammed operator). The note never says what the cap is
  for, namely that one key is a single mechanical part common to both channels, and never lists a loose or broken key.
  (From memory: ISO 14119:2013 limits a guard with one key-operated device to PL d because breakage or loosening of
  the actuator can at best be excluded, not detected; PL e needs a second device. Not read here.)
- The four earlier reviews: none mentions a loose or broken key. Keyword hits only: PR 653
  `.../review/system/evidence/other_ends.md` 326 lists the part ("Omron D4NS-2CF with a D4DS-K1 key"); PR 561
  `assumptions-audit/areas/CTL.csv` 32 (CTL-31) "tongue switches on a sprung lid" (a trip-rate assumption) and
  `recompute/R11-laser-safety/result.md` 74 "cannot be defeated without a tool" (a general requirement); no hit in
  PR 564 or in `B/shop/rubber-duck-dec18.md`. These were keyword searches, not a read of the reviews.

**e. Is the audit's table missing it: yes.** `AUD` 1065-1068 (rows 1-4) cover a guard opened, a welded or shorted
contact and a channel short. "Key" appears in the audit only at 236, 1003, 1015 and 1039 (a fastener idea and the lid
layout) and 1230 (deliberate defeat). It differs from row 3: a welded contact leaves the other channel working; a
loose key closes both.

The proposed row, checked phrase by phrase:
- "stays closed on both channels": right (and the NO monitor too).
- "stays in the switch head": likely, not shown. The files give only "Key extraction force ≤ 30 N"
  (`506/wiring/BENCH-TESTS.md` step 1.4), a maximum; no minimum holding force. Say "if it stays".
- "that shell can be slid off with the chain still made ... until the other half-shell (its own switch) is moved":
  right for PR 506's design. Add that it needs the act of row 2 as well (opening during emission), and that for the
  lid's key there is no exposure by itself.
- "Seen by nothing": too strong. No device sees it; a person can see a key or arm left in the head.
- "found at the next daily proof test, which opens each device on its own": stronger than the files. See c.

Suggested row: "A guard switch's key comes off its guard and stays in the head (its two M4 screws back out, the tube
key arm's two M3 screws and epoxy let go, or the key breaks; as drawn there is a spring washer and a torque, no
thread-lock or captive screw) | no device: both channels and the monitor contact stay 'closed', so the relay sees no
mismatch; a person may see the key left in the head. The daily proof test finds it only if that guard is opened alone:
as coded it opens 'the beam tube' as one device, so the other half-shell's switch can hide it (PR 500 asks for each
half-shell alone; not yet written) | emits normally; with that half-shell slid off it keeps emitting until the other
shell's switch opens, then off within 515 ms | | | | not by itself. If that half-shell is slid off during emission
(row 2's act), the tube is open to view and to a hand with no stop at all until the other shell moves. A lid key:
masked, both shells are off before the lid lifts". In the paragraph under the table, list it with rows 3 and 4 (not
with the seven "after one fault" rows), and say that today it does not reliably wait for the next proof test.

## Question 2

**a. Sentences that claim as new, or present as the audit's own, what PR 500 §7 has.** PR 500 quotes are from
`500/install/safety-pl.md`.
1. `AUD` 153, label: "The half-shells, the measurement and the lock: **new**". PR 500 286: "**Measure how fast the lid
   can be opened.** Time the lid from closed to a 10 mm gap, at the arrival checks."; 314: "The lid's opening time
   against 515 ms | not measured"; 293: "a guard-locking switch that holds the lid until X1 has been low for 1 s".
   The measurement and the lock are PR 500's, for the lid. (The stop-time measurement is "the design's own day-0
   test 6" by the same row.)
2. `AUD` 153: "The path the safety case counts takes up to 515 ms, or 1,015 ms after one fault", labeled "known,
   still open (PR 561, Dec 18; PR 653, Dec 25)"; also `AUD` 212, "Two earlier reviews ... have the same 515 ms", and
   1169, "Same numbers as mine". PR 500 280-281: "The safety path takes up to 515 ms: 15 ms for the relay and 500 ms
   for the laser to remove diode power. With one loop failed it can take up to 1,015 ms." PR 500 is not named.
3. `AUD` 200-205: "ISO 14119:2013 clause 4.2 ... 'The access time shall be longer than the overall system stopping
   performance.' The half-shells are such a guard ... the clause is not met". PR 500 289-290: "ISO 14119 asks for
   guard locking when the overall stopping time is longer than the time to reach the hazard, and the uncertified K3
   path can't count toward the stopping time." Same rule, already applied to this machine. The audit's first-hand
   read is new evidence (PR 500 marks its ISO 14119 material as secondary, line 309); the rule is not.
4. `AUD` 236-240: "**A slow-release fastener:** a threaded knob that pulls the switch's key out first and frees the
   shell only several turns later, so that the access time exceeds the stop" and "**A guard-locking switch** in place
   of each tube switch (about $200 each, my estimate, plus an unlock signal)". PR 500 293-295: "a guard-locking
   switch that holds the lid until X1 has been low for 1 s. Omron's D4NL and D4SL-N are of this kind; neither is
   chosen or priced; a lid latch that takes longer than that to release." Two of the audit's three choices are PR
   500's two fixes moved to the shells. (`AUD` 228, "decide it together with PR 500's fix, whose three routes change
   the same parts", refers to the PL routes, not §7.)
5. `AUD` 1170: "... the half-shells' fastening decided before machining; a lock if the toggle clamps stay | new".
   The lock is PR 500's (293). The row names PR 500 only in passing: "PR 653 has the lid's opening time as unmeasured
   (from PR 500)". And 1169, "Both stop at correcting the sheet", is true of PR 561 and PR 653 but leaves out that
   PR 500 goes further.
6. `AUD` 196: "PR 500 §7 asks for the lid's opening time only." Not a claim of novelty, but it is the only credit
   and it is too narrow: §7 also has items 2, 3 and 4.
The audit's own convention supports the change: F9 is "known, still open" because "PR 500 says so", and F10 because
"PR 505's README says so" (`AUD` 163-164).

**b. What is left that PR 500 does not have** (each checked by searching `safety-pl.md` for lock, latch, opening
time, 13855, 20 ms and lso):
- The half-shells as the guard that opens first. PR 500 has the fact (21-22: "The lid can't open until the tube's
  half-shells slide off, which opens both tube switches"; 92-93) but never applies the reaction time to it: §7 is
  headed "Reaction time and the lid", and its measurement (286), both fixes (293, 295) and its open item (314) name
  the lid only. No line of PR 500 puts a timing check, a lock or a slow fastener on the half-shells. So PR 500's
  check and fixes are aimed at the second guard: new, and the core of F1.
- The LSO sheet's 20 ms: not in PR 500 (no "20 ms" or lso-numbers in the note; PR 500's `day0/` changes only
  `cb154-facility.md`). Known from PR 561 and PR 653, as the audit says.
- Hand travel and exposure (ISO 13855 speeds, about 75 ms access time, the eye and skin multiples): not in PR 500,
  whose only threshold is "if the gap opens in under about 1 s" (290). New.
- The deadline: PR 500 says "at the arrival checks" (286, 314). Deciding the fastening before the Jan 4-6 machining
  is new.
- Also new: the tool-screw option; the D4NS's 6 ± 3 mm (PR 500: "within the first few millimeters", 283); the two
  pass marks; the first-hand read of clause 4.2.

**c. Corrected wording.**
- Findings-table label: "the sheet: **known, still open** (PR 561, Dec 18; PR 653, Dec 25). The 515 and 1,015 ms,
  the access-time rule, the unmeasured opening time and the two fixes (a guard-locking switch or a slow-release
  latch): **known, still open, for the lid only** (PR 500 §7). **New:** the half-shells open first, so PR 500's
  check and fixes belong on them; the hand-travel figures; the decision before the Jan 4-6 machining."
- F1 body, in place of "PR 500 §7 asks for the lid's opening time only": "PR 500 §7 already gives the 515 and
  1,015 ms, cites ISO 14119's rule that a guard needs locking when the stop takes longer than the access, asks for
  the lid's opening time, and offers a guard-locking switch or a slow-release latch for the lid; what this finding
  adds is that the half-shells open before the lid (PR 500's own short answer says so), so the same check and the
  same two fixes belong on the half-shells, before they are machined."
- Compare table, 1170: drop "a lock if the toggle clamps stay" from the "new" list, or write "PR 500's lock and
  slow-release latch, moved from the lid to the half-shells".

## Not reached

- The four earlier reviews were searched by keyword only, not read; `compare-system-review.md`, `claims-lso.md`
  and the audit's `checks/` were not opened.
- PR 510 (whether the per-half-shell test, logging or the `arm` precondition were later written) was not opened.
- The drawings (DXF, PNG) and CAD were not opened: toggle-clamp positions, and whether a freed key stays in a head
  mounted on its side, are unverified.
- The proof-test frequency: `505/procedures/README.md` 148 notes "`commission.py` says daily, the maintenance plan
  monthly"; only that line was read.
- Everything said about ISO 14119 and ISO 13849-2 beyond the quoted file text is from memory.
