# My FT-1 safety findings against the earlier "system review" (PR 653, commit 43c39a4)

> **Where this file comes from.** A helper agent wrote it for the FT-1 safety audit of Dec 26 (issue 664), after the
> audit's own findings had been pushed (commits 01a8de0a and 0b347052). "My" and "mine" in it mean the audit's. The
> auditor checked the quotes behind F1, F2, F6 and the conflicts in section 3 against the files, and checked that the
> PR 556 commits it calls fixes (c201c71d, 4c8bb18a, 25e8fee7, 2fd579e2, 1e5a3d36, 6a848ab6) are ancestors of the
> PR 556 head audited (6b4855a). Paths are in PR 653's branch at 43c39a4, under
> `desktop-lpbf/fast-track/control/scan-controller/study-rev-a1/review/system/` unless they start with `study-rev-a1/`.

Earlier review: `desktop-lpbf/fast-track/control/scan-controller/study-rev-a1/review/system/`, dated 2026-12-25
(its state table is "State at 14:09 UTC, Dec 25 (unchanged at 14:41)", `README.md:60`). All paths below are relative
to that folder unless they start with `study-rev-a1/`.

How this was done: `README.md`, `3-beam-stopped.md`, `4-safety-split.md`, `6-people.md`, `7-changes.md`,
`1-interfaces.md` and `2-sequences.md` read in full; `5-software.md`, `evidence/*.md`, `model/out/*.md` and
`checks/` searched and read in part. Every quote was copied from the file at the line given.

Three limits to keep in mind:

- The earlier review is about the scan board as part of the machine. It says so: "Nothing was built or measured.
  Nothing outside this folder was changed." (`README.md:8-9`). The gas system, the box, the optics and the eyewear
  were outside its scope, so "not found" below usually means "out of its scope", not "it looked and found nothing".
- `evidence/other_ends.md` and `evidence/laser_head_public.md` are "two surveys that helper agents wrote and I
  spot-checked" (`README.md:101`). Where a point is only in an evidence file, the earlier reviewer recorded the fact
  but made no finding and no change row of it. I mark those "evidence only".
- The helper's copy of PR 653 held only `control/scan-controller/`. So "fixed" below means the earlier review says so (with
  the PR 556 commit it names); I could not open PR 556, PR 500, PR 506 or `day0/` from that checkout to confirm.
  What I could check there is the board: round 6 (`study-rev-a1/round6/`), which is noted where it matters.

## 1. Finding by finding

Label key: **new** = not in the earlier review; **known, open** = it has it and says it is still open;
**known, fixed** = it has it and says it was fixed; **differs** = it has it and concluded something else.

| # | My finding (sub-item) | Covered? | Where | What it concluded (quote) | Status there | Where its numbers or conclusion differ from mine | Label |
|---|---|---|---|---|---|---|---|
| F1a | The LSO sheet says 20 ms / 8 J; the certified path is 515 ms / 206 J, or 1,015 ms / 406 J | yes | `4-safety-split.md:107-144` (S7); `README.md:67`, `762-778`; `7-changes.md:202` (D1); `2-sequences.md:171` | "the whole path at up to 515 ms (relay 15 ms, then the laser removes diode power within 500 ms) and 1,015 ms with one loop failed. At 400 W that is 206 J and 406 J" (`4-safety-split.md:124-125`) | open: "**open**; the larger half was PR 561's finding" (`README.md:67`); D1 is "must-fix, before the request is sent" (`7-changes.md:202`) | Numbers agree. Three differences. (1) It credits the 20 ms row to PR 561's audit, row EHS-10: "400 W x 0.5 s = 200 J (400 J at 1 s), not 8 J" (`4-safety-split.md:111-114`). (2) It adds a row I do not list: "laser gate (12 µs) and wiring, 1 ms: 0.4 J" is the board's gate, which "cannot be counted" (`4-safety-split.md:119-123`). (3) I call the path "certified"; it says "The 500 ms itself is IPG's figure for the laser family, not measured on this unit (S6)" (`4-safety-split.md:136-137`), and the evidence file gives the maker's 1,000 ms condition as "If one of the two discharging channels fails (single fault condition)" (`evidence/laser_head_public.md:333-334`), where I (and its main text) say "one loop failed" | known, open |
| F1b | The fastest-opening guard is the beam tube's two half-shells: toggle clamps, no guard locking, no measured opening time | partly (evidence only, and for the lid) | `evidence/other_ends.md:327`, `366`, `377-378`, `388-390`, `905` | Quoting PR 500: "With no guard lock, the beam has to stop before anyone can look through the gap." (`:388-389`); "the lid's opening time against 515 ms is "not measured"; validation is "not done"" (`:377-378`) | open; listed under "No source": "How fast the lid can be opened." (`:905`) | It names the lid, not the beam tube, as the guard whose opening time is unknown. Toggle clamps: not found. That the tube is slid off before every lid opening: only as "the lid and the tube's two halves "are open together on every build"" (`:366`). The half-shells appear only as switch count: "two, one on each half-shell, in series" (`:327`) | new (the tube as the fastest guard); the lid's unmeasured opening time is known, open |
| F1c | Fix: measure the real stop time on the bench; correct the sheet; lock or tool-fasten the shells | partly | `4-safety-split.md:138-144`, `148-149`; `7-changes.md:202-204`; `6-people.md:97` | "replace the three rows with `nhz.py`'s three at 400 W (gate path, marked "functional, not counted"; relay 15 ms; laser 500 ms, with 1,015 ms for one loop failed" (`4-safety-split.md:138-139`) | open | Its fix is documents only. It lists the measurement as not done: "the laser's interlock response time on this used unit (the 500 ms is IPG's figure for the family, not measured)" (`4-safety-split.md:148-149`), and its bench test (A6) scopes the gate, not the laser's light. Locking or tool-fastening a guard: not found | sheet correction: known, open; bench measurement and guard fastening: new |
| F2a | Beam-catch strip (SAF-BEAMCATCH) promised to the LSO, in no parts list, CAD or shop program | no | not found (searched "beam-catch", "BEAMCATCH", "thermostat") | - | - | - | new |
| F2b | The "full-field beam-hit check" was never written | no | not found | - | - | - | new |
| F2c | Direct beam stays on the 10 mm deck; the deck's reflection reaches the lid (up to 360 W, 5 mm); a sooted 14 gauge lid burns through in about 6-19 s | no (it takes the passive rule as given) | `4-safety-split.md:25`, `83-84`; `3-beam-stopped.md:118-119` | "Passive: rule LAS-13 says every surface the beam can reach must hold at full power with the beam still, or be watched by a stray-beam sensor in the chain (the bimetals, SF5)." (`4-safety-split.md:25`) | not checked: rating given as "Screening calculation; the bimetals reach PL b" (`4-safety-split.md:25`) | It never tests whether the box meets LAS-13; it says "The enclosure must hold it passively. Rule LAS-13 and `safety.md` section 4.2 already require that" (`3-beam-stopped.md:118-119`). On where a loose beam goes it says "Where limp or saturated mirrors point, and what 0.2 s at power does there, is unknown." (`README.md:543-544`), where I say the direct beam cannot leave the deck. See section 3, item 1 | new; its premise differs (section 3) |
| F2d | Nothing in the safety chain watches the lid, walls or floor | partly (evidence only) | `evidence/other_ends.md:299-302`, `329` | "four Sensata-Airpax 67L075 bimetals, NC, 75 °C: two on the beam tube, two on the window ring" (`:329`) | stated as a parts fact; no finding | Consistent with mine (no bimetal on lid, walls or floor), but it does not draw the conclusion | new as a finding |
| F2e | Fix: matte (bead-blasted) deck top | no | not found | - | - | - | new |
| F3a | LSO documents say two windows; three more optical ports are drawn (short-pass filters; open bores in the "$35,000 now" build) | no | not found ("window" appears only as a timing window, a return window and "the window ring") | - | - | - | new |
| F3b | PL d claimed where PR 500 computes PL c | partly | `4-safety-split.md:24`; `evidence/other_ends.md:364-365`, `379`, `797-798` | "PL c as drawn against a required d or e (PR 500's own finding, with its three fixes)" (`4-safety-split.md:24`) | open (PR 500's) | It has PL c. That an LSO document claims PL d: not found. The nearest: "The base branch's control plan still says "No Performance Level calculation"" (`evidence/other_ends.md:379`). Its only "PL d" is the laser's own loops, "from the generic guide" (`README.md:738-739`) | PL c: known, open; the PL d claim in the LSO documents: new |
| F3c | Hazard distances short by sqrt(2) | yes | `4-safety-split.md:130-131`, `140`; `7-changes.md:202` | "It also notes that `day0/lso_numbers.py`'s hazard distances are short by a factor of √2. FT-1's sheet was not brought up to it." (`4-safety-split.md:130-131`) | open (D1, must-fix before the request is sent) | none; it credits the Pareto safety study's `nhz.py` for the correction | known, open |
| F3d | One document still describes a 300 W laser | no (it mentions a 300 W table, with approval) | `4-safety-split.md:128-131`, `138` | "**A newer table already has it right.** The Pareto safety study's `pareto/safety/out/nhz-300w.md` (from `nhz.py`, 300 W)" (`4-safety-split.md:128-129`) | - | It treats the 300 W table as the correct model and asks for its rows "at 400 W" (`:138`); it does not flag any LSO document for describing a 300 W laser. If my 300 W document is that table, the two readings differ: see section 3, item 5 | new |
| F3e | Two guard switches where three are wired | partly (evidence only) | `evidence/other_ends.md:327`, `832-834` | "**Beam-tube switches.** One (`FT/control/io-list.csv:37`) against two in series (`W:wiring/out/core-maps.csv:58`). With the lid's that is three switches; the Jan 4 list has two" (`:832-834`) | listed under "C. Documents disagree"; no change row in `7-changes.md` | It finds the mismatch between the I/O list, the wiring plan and the purchase list, not in an LSO document | known (evidence only), open |
| F3f | "The list stops in hardware" through a /STOP relay; firmware-only on the Pico board | yes | `4-safety-split.md:47-64`, `80-82`; `README.md:769-770`; `7-changes.md:203` (D2) | "With the scan board, that auxiliary output goes to IN3, which only the Pico's firmware reads (section 3)." (`4-safety-split.md:81-82`) | open (D2: "must-fix for the request; later for the rest") | none. It adds more places with the same wording: PR 500's `safety-pl.md` lines 88-89, `control/README.md` lines 152 and 394-395, `control/io-list.csv` rows S-13 and S-16 (`7-changes.md:203`), and PR 620's video script (`4-safety-split.md:95-105`) | known, open |
| F3g | A parked-beam burn test that cannot run | partly (the mechanism, not the LSO test) | `3-beam-stopped.md:28`, `153-163`; `7-changes.md:243` (C1) | "refused before it runs, twice: the host's `check_list` and the firmware's own walk at LIST_END (speed floor 100 mm/s, shortest mark, delay ceilings, longest gate-on time per bed)" (`3-beam-stopped.md:28`) | the refusal is by design; C1 (commissioning lists refused, `GATE_LONG`) is open, should-fix | It shows the controller refuses a still, lit beam, and that PR 508's 1 s and 5 s lists "are refused when loaded" (`7-changes.md:243`). A parked-beam burn test promised to the LSO: not found | new (the LSO test); the cause is known |
| F3h | S2 scan field of 62.1 mm for a dump whose target is 50.8 mm | no | not found ("62.1", "50.8"). Nearest: C2, the burned grid is refused (`BOX`) on the Ø40 bed's limits (`7-changes.md:244`) | - | - | - | new |
| F4a | The flow-limiting orifice is drawn after the 12.5 ft hose | no | not found | - | - | - | new |
| F4b | No exhaust duct out of the powder enclosure | no | not found | - | - | - | new |
| F4c | Percentages in standard liters although the room is at 0.846 atm (the audit first wrote 0.857, since corrected) | no | not found | - | - | - | new |
| F4d | The room monitor's (Macurco OX-6) relay behavior on loss of its own power is not stated by the maker | no for the room monitor | not found. The same question is asked of a different instrument, the trace analyzer in the box: `1-interfaces.md:93`; `4-safety-split.md:73-75`; `evidence/other_ends.md:490-494` | For the trace analyzer: "Analyzer off: depends on its fail-safe setting, factory default off, and on a stored configuration nobody has read" (`1-interfaces.md:93`) | trace analyzer: open (W3, A5, should-fix) | Different instrument. One side note: the wiring plan's bench tests cover "the room monitor's relay only" (`evidence/other_ends.md:519-520`) | new |
| F4e | The room monitor runs on the machine cabinet's 24 V | partly (evidence only) | `evidence/other_ends.md:597-603` | "X3:33-38 are bridged: the fan, the room O₂ monitor, the exhaust O₂ monitor, the trace analyzer's supply and its alarm COM, the room monitor's alarm COM and the water flow switch." (`:601-603`) | stated as a wiring fact; no finding | none; it adds that this field group has no DC fuse (`1-interfaces.md:50`) | new as a finding |
| F5 | Shop-made pallet relief (18.5 mbar) sized for the old Saginaw box's door (22 mbar); the Wiegmann box has a clamped door; vents unfiltered; "may weep" | no | not found ("relief", "pallet", "mbar", "Saginaw", "Wiegmann", "weep") | - | - | - | new |
| F6a | The fast stop is firmware only: SAFETY_OK is opto input IN3 read by firmware; no hardware drops the gate when a guard opens; K3 to /STOP is the RTC4 fallback | yes | `4-safety-split.md:47-64`; `7-changes.md:127`; `1-interfaces.md:95`; `README.md:153`; `checks/pins_from_the_board_files.py` (check 7) | "So on every board that could be ordered, the safety relay's signal can stop the laser only through firmware." (`4-safety-split.md:61-62`) | accepted, not a finding: listed under "Considered and not proposed" (`7-changes.md:122-127`) | It concludes no change is needed: "I would not add SAFETY_OK to the hardware permit: it would save 2 ms on a path nobody may count on, and it adds parts." (`4-safety-split.md:53-54`). Its figure for the firmware stop is "about 17 ms by firmware (model: 15 ms relay plus the poll)" (`:52`), an estimate because "X1's delay behind the safety outputs is not given" (`1-interfaces.md:95`). Round 6 is unchanged: U50 takes `IN1` and `IN2` only (`study-rev-a1/round6/design.py:448-449`) | known; differs (it judged the firmware-only stop acceptable) |
| F6b | A mirror that stops following is not detected: PosAck bits are left out of the status mask | yes | `3-beam-stopped.md:50`, `173-196` (B2); `README.md:76`; `7-changes.md:166` (F9); `checks/posack_ignored.py` | "**nobody: no program reads PosAck.** The supervisor checks the power and temperature bits only; the firmware's mask is 0" (`3-beam-stopped.md:50`) | open: "**open**; shown a second way on the fixed firmware (`posack_ignored.py`): a whole list runs with the bit low" (`README.md:76`) | Same fact; it gives a count: "84,945 frames with the bit low, 82,215 of them with the gate on, no fault" (`3-beam-stopped.md:187-188`). It rates it "should-fix as a bench question" and says the mask alone will not do: "the mask alone would end every build at its first long jump" (`:192-193`); a filter (F23) has to come first | known, open |
| F6c | The layer camera and the extra thermocouples are deferred | partly (camera); no (thermocouples) | `README.md:253`; `5-software.md:276`; `3-beam-stopped.md:236-237`; `7-changes.md:177`, `246` | "The layer loop also calls the camera twice a layer, and only a simulated camera exists." (`README.md:253`) | open; no camera fitted | It never says the camera was deferred by the budget, only that no real one exists and that B3's detection would need "the planned photodiode or camera" (`3-beam-stopped.md:237`). "thermocouple": not found anywhere in the folder | camera: known, open; thermocouples: new |
| F6d | A gate line stuck high downstream of the board is seen by nothing but a person | yes | `3-beam-stopped.md:53-108` (section 2a, row at `:76`); `2-sequences.md:188`; `7-changes.md:175` (F19), `225` (A2) | "nothing reads the gate line. Every GPIO is in use, and the supervisor sees only what the laser reports about itself." (`3-beam-stopped.md:76`) | open: F19 is "later" (should-fix if 0 V gives power); A2 is must-fix | It lists two more things that "could notice" besides a person: "the read of the laser's power after `EMON` (F19), if the power at 0 V is large enough to read; marks along the jumps in the layer photo" (`:76`). Neither exists yet. It also rules people out: "Nothing for people. The housing is closed whenever the laser's interlock loops are, whatever the gate does" (`:98-99`). Round 6 changes the gate isolator U20 only; nothing reads `GATE_OUT` back | known, open |
| F7 | Eyewear: check the laser's wavelength against the eyewear's band before ordering | no | not found ("eyewear", "goggle", "optical density"). "1064 nm" appears only for the scan head's mirror coating (`evidence/laser_head_public.md:764-765`) | - | - | - | new |
| F8 | The E-stop opens the laser chain and the heater contactor only; motors and argon keep running | partly (stated as a fact, mostly evidence only; not a finding) | `1-interfaces.md:50`, `69`, `117-119`; `4-safety-split.md:27`; `evidence/other_ends.md:347-349`, `611`, `636` | "The E-stop "does not cut mains, so the PC, the Pi, the O₂ monitors and the argon keep running" (`FT/control/README.md:448`). It opens the chain and, by NC3, the heater contactor." (`evidence/other_ends.md:347-348`) | not rated, no change row | Motors: not found. For the scan head's supply it calls this intended: "by design: after an E-stop the mirrors stay held" (`1-interfaces.md:69`). It adds that the E-stop "does not cut the board's 24 V or the head's ±15 V" (`evidence/other_ends.md:348-349`) | new as a finding; the fact is recorded |
| F9a | The chain reaches PL c (key PL b) against a required d or e | yes | `4-safety-split.md:24`, `148`; `evidence/other_ends.md:364-378` | Quoting PR 500: "**As drawn, the lid, beam-tube and E-stop functions reach PL c, not PL d. The key reaches PL b.** All four are under their PLr." (`evidence/other_ends.md:364-365`) | open, and not its own: "The safety chain's own design (PR 500 covers it, and finds it short of its required level)" is under "What I did not check" (`4-safety-split.md:148`); "The fixes are not funded" (`evidence/other_ends.md:368`) | none in the numbers. Its headline for the same item reads "Answer: yes for people" (`4-safety-split.md:3`): see section 3, item 2 | known, open |
| F9b | The key switch bought has 1 NO + 1 NC where three contacts are used | partly (evidence only) | `evidence/other_ends.md:328`, `828-829` | "three NO contacts in the I/O list; the Jan 4 part has 1 NO + 1 NC; the wiring plan's part has 3 NO" (`:328`) | listed under "C. Documents disagree"; no change row | It adds a fourth version: "PR 500 wants two NC" (`:829`) | known (evidence only), open |
| F9c | The safety relay does not detect a short between its two channels | no | not found. Nearest: `evidence/other_ends.md:324`, `342-343`, `376` | Nearest text: ""A mismatch between the channels latches until both open"" (`:342-343`) and "The channels need separate cables to score: "required here"" (`:376`) | - | It records the relay as "PL e, Category 4 (ds)" (`:324`, `:369`) and says nothing about cross-channel shorts. Not a contradiction, but a reader could take "Category 4" as covering it: see section 3, item 6 | new |
| F9d | The bimetal thermostats are not direct-opening devices | partly | `4-safety-split.md:25` | "Screening calculation; the bimetals reach PL b" (`4-safety-split.md:25`) | - | It gives the bimetals' level (PL b) but says "direct-opening" only of the key ("has no direct-opening contacts in the chain", `evidence/other_ends.md:367`) and the lid switch (`:326`) | new (the direct-opening point); PL b for the bimetals is known |
| F10a | "$35,000 now" defers the exhaust percent-oxygen transmitter, which the supervisor needs | yes | `README.md:69`, `780-816` (S8); `7-changes.md:164` (F7), `214` (P2); `checks/no_pct_sensor.py` | "with the transmitter unfitted its 4-20 mA loop reads open, and the supervisor ends every run at its first check with `O2_HIGH: o2_pct signal lost`" (`README.md:803-804`) | open: "**open**; PR 505 and PR 562 found it first" (`README.md:69`). A workaround (`--no-pct`) exists only on PR 562's copy of the supervisor, which has no driver for this board (`README.md:790-795`) | none; it adds that the likely shortcut on the day, forcing the sample valve open, "puts the trace cell in air and takes the meaning out of half of P1" (`README.md:807-808`) | known, open |
| F10b | Extra thermocouples deferred | no | not found | - | - | - | new |
| F10c | Port windows deferred | no | not found | - | - | - | new |
| F10d | PERMIT RESET button deferred | yes | `README.md:65`, `604-673` (S4); `7-changes.md:147` (W2), `217` (P5); `study-rev-a1/ROUNDS.md:325` (No. 11) | "the prompt is done (`4c8bb18a`), tried here. **Open:** the station's button (W2)." (`README.md:65`) | software half fixed on PR 556 (`4c8bb18a`, wording `6a848ab6`); the button is open, must-fix. Round 4 built an on-board input for it and did not keep it; round 6 has `RESET_INPUT = False` (`study-rev-a1/round6/design.py:22`) | It adds a hazard of the planned wiring: with the button stuck closed, "a dip of the field 24 V of 2 ms or more clears the latch and sets it again with nobody pressing" (`7-changes.md:36-37`) | known, open |
| F10e | LASER START button deferred | partly (evidence only) | `evidence/other_ends.md:331`, `830-831` | "Five holes with a START button (`W:wiring/out/bom-rows.csv:9, 18`) against four holes and no START button (`FT/shop/out/jan4.csv:246`)." (`:830-831`) | listed under "C. Documents disagree"; no change row | none | known (evidence only), open |
| (a) | The dwell permit (gate high longer than about 100 ms, or 430 ms with JP2) does not see a parked beam while the gate pulses | yes | `3-beam-stopped.md:29`, `33-35`; `2-sequences.md:189` | "A list that held the beam on one spot and pulsed the gate in bursts shorter than T_max would pass the board for as long as it ran. Only the firmware's rules stand against that" (`3-beam-stopped.md:33-35`) | accepted, no change asked: "and they do: a mark under the speed floor is refused" (`:35`). Related: B1 fixed on PR 556 (`2fd579e2`, `1e5a3d36`); B4 (timer under a train of gates) open | Numbers. Mine are the nominal values. Its worst case: "134 ms; 574 ms with JP2 fitted (simulated)" (`:29`); "430 ms is the nominal value: the simulated range is 324 to 574 ms" (`:131`); JP2 open, 75 to 134 ms. It adds an untested case: whether the timer restarts after a 10 µs gap (`:223-232`) | known; accepted there |
| (b) | The room monitor's relay is in no hardware permit for the laser, only for argon | yes (one sentence) | `1-interfaces.md:120` | "The room O2 monitor's relay is in series with the argon valves' coils and does not reach the board." (`1-interfaces.md:120`) | stated as a fact; not judged | none | known as a fact; new as an observation |
| (c) | One trace oxygen analyzer, no second measurement | partly | `4-safety-split.md:28`, `68-75`; `1-interfaces.md:93`; `5-software.md:128-133`; `7-changes.md:148` (W3), `205` (D4), `228` (A5) | "A relay that reads "good" with the analyzer off would make P1 worthless without anyone noticing." (`4-safety-split.md:75`) | open: W3, A5 should-fix; D4 "should-fix, a decision" | It does not say "no second measurement". Its points are that both paths (the supervisor's reading and permit P1) hang on that one analyzer's relay; that "the analyzer's own instrument-fault relay is not wired, so a failed cell that reads low keeps P1 true" (`1-interfaces.md:93`); and that the O2 rule "is carried only by the supervisor and by this board's O2 permit, and neither is rated" (`4-safety-split.md:8-9`) | known in part, open |
| (d) | Loss of the scan head's ±15 V is caught by firmware reading the status word | yes | `3-beam-stopped.md:9-16`, `46`; `README.md:63`, `181`, `519-555` (S2); `2-sequences.md:13-15`, `182`; `checks/c_core.py` | "the status word: firmware only if a mask is set (S2); otherwise the supervisor's 0.2 s poll" (`3-beam-stopped.md:46`) | fixed in firmware on PR 556: "done (`c201c71d`), re-run. The status mask and the 2003 head's framing are bench work." (`README.md:63`). Open: F23's filter (one bad status frame ends a build) | True only since `c201c71d`. Before it: "**Firmware does not look (mask 0, S2).** Supervisor's 0.2 s poll finds it and stops" (`2-sequences.md:182`), with light for "250 ms as shipped (bound ...); 2 ms with the mask" (`3-beam-stopped.md:46`). After it, "the 2 ms itself is still an estimate from the code and not a measurement" (`:14-15`). Simulated only; this head's status framing is unconfirmed (`README.md:223-225`) | known, fixed (in simulation; bench work open) |

## 2. Items in the earlier review that concern people's safety and are not in my list

Ordered roughly by weight. "Fixed" and "open" are the earlier review's own words for the state on Dec 25.

1. `README.md:557-602` (S3); `7-changes.md:225` (A2). Nothing confirmed that the laser is in modulation mode before
   emission; a laser not in that mode "ignores the gate", so every protection on the board switches "a signal the
   laser is not listening to". **Program check fixed** on PR 556 (`25e8fee7`); **open:** the two-step test at first
   emission (A2, must-fix).
2. `1-interfaces.md:77`; `README.md:575-578`; `3-beam-stopped.md:100-106`. What the laser emits at 0 V analog is
   unknown: the I/O list says "below 1 V the laser holds its 10 % minimum", so "0 V on this pin is 40 W, not
   dark". **Open** (A2 measures it).
3. `2-sequences.md:6-7`, `176-177`, `221-222`; `1-interfaces.md:84`; `5-software.md:168-172`. After a host crash or
   hang the laser stays emission-enabled with only the gate holding it dark "until a person acts"; "The hardware
   emission-enable input is not wired". **Partly fixed:** `EMOFF` at the next program start (F15, `7-changes.md:171`,
   done on PR 556). **Open:** the time between the crash and that start.
4. `README.md:736-739`; `1-interfaces.md:85`; `evidence/laser_head_public.md:348-352`; `evidence/other_ends.md:370-371`,
   `873`. The laser end of the safety chain rests on a generic guide: PR 500 "takes the two loops, the 500 ms and the
   laser's PL d from the generic guide"; for this unit "Pin-out, levels and timing are unknown", and the interlock
   cable's laser end is open until it arrives. **Open** (S6 and PR 500's question CTL-OUT-IPG).
5. `4-safety-split.md:8-10`, `28`, `68-72`; `7-changes.md:205` (D4); `evidence/other_ends.md:426-429`. Fire: "lasing
   needs chamber O2 below the set point" (GAS-06) rests on the supervisor and the board's permit P1, "neither is
   rated"; the control study it quotes says "**A fire inside the box is possible** (AlSi10Mg powder in air)", said
   of the software-only O2 gate that permit P1 was added to back up. **Open** (a decision for the LSO and EHS).
6. `6-people.md:61-71`; `4-safety-split.md:87-94`; `7-changes.md:172` (F16). PR 505 plans a "P1 BYPASS: commissioning
   only" test plug; left in, "the board never drops the gate for O2 or the valve". **Open** (F16, should-fix).
7. `1-interfaces.md:93`; `4-safety-split.md:73-75`; `7-changes.md:148` (W3), `228` (A5). The trace analyzer's alarm
   relay: fail-safe is "factory default off", the stored configuration is unread, its instrument-fault relay is not
   wired, and nobody has set the set point. **Open** (should-fix).
8. `1-interfaces.md:99-104`; `7-changes.md:207` (D5). Permit P1 reads "O2 OK" from the moment the sample valve
   opens until the cell catches up, "with the box near 1.5 % O2, ten times the trip point". **Open** (later; covered
   only by when the program asks for RESET).
9. `3-beam-stopped.md:49`, `234-244` (B3); `README.md:80`. One lost data pair to the head is "seen by nothing": a
   vector along the dead axis "becomes a standing spot ... tens of milliseconds, again and again", and "the clock
   and the status word are still good", so PosAck is no help. **Open** ("later; no fix proposed on the board"; a
   guide-beam square after any work on the head).
10. `3-beam-stopped.md:246-251`; `1-interfaces.md:57`, `68`; `2-sequences.md:182`. Where the mirrors point when the
    head loses its clock, data or ±15 V is unknown ("not held: wherever the mirrors drift"); the maker warns of
    deflection "in an arbitrary direction". **Open** (a ten-minute guide-beam bench test is asked for).
11. `evidence/other_ends.md:757-758`. "A PE bond for the frame, the process box or the head's housing is "**not
    stated for FT-1**"". Evidence only; **open**, no change row.
12. `evidence/other_ends.md:372-375`; `1-interfaces.md:50`; `7-changes.md:151` (W6). PR 500's common-cause score says
    "the 24 V control supply is fused (Q3) and PELV", but "The wire list has no fuse on the 24 V control bus": a
    10 A supply feeds a 20 AWG lead. **Open** (W6, "later; not checked against the code").
13. `evidence/other_ends.md:632-635`. The head's ±15 V supplies have "No DC switch, no contactor, no rail fuses in
    the wire list", although the I/O list asks to "fuse each rail; switch both rails together". Evidence only;
    **open**.
14. `1-interfaces.md:51`; `4-safety-split.md:43`. The board's R37 makes a second 0 V to PE bond, which affects
    "Earth-fault detection and noise". The machine-fit review's finding; **state not given** here.
15. `evidence/other_ends.md:843-845`. Breakers disagree: main breaker "Q1 C20 ... against C15 booked"; the laser's
    circuit "at 15 A ... against 20 A". Evidence only; **open**.
16. `6-people.md:36-45`; `7-changes.md:150` (W5). "Anything with a BNC plug fits the laser's MODULATION INPUT"; with
    emission enabled the laser follows it and no board protection is in the path. PR 505 has the rule; **open:** the
    tag on the lead, and the control README still has the function-generator test.
17. `6-people.md:46-53`. The head's ±15 V lead (DE-9) fits the laser's RS-232 port and the USB serial adapter:
    "+15 V on the serial port's ground pin". **Open** (W5; "How sure: medium").
18. `7-changes.md:30-62`, `147` (W2), `180` (F24); `README.md:655-661`. The permit latch can set itself with a stuck
    PERMIT RESET button and a 24 V dip, "with nobody pressing". It rates this "later" as the documents stand, and
    adds: "It becomes must-fix if the Laser Safety Officer's answer to PR 505's question LSO-L5 relies on this
    reset." **Open.**
19. `6-people.md:54-58`; `7-changes.md:152` (W7), `174` (F18). "Four things are called RESET" (board, safety relay,
    the laser's connector, a firmware command). **Prompt wording fixed** (`6a848ab6`); **open:** the panel label.
20. `6-people.md:72-79`; `7-changes.md:173` (F17), `232` (A9). The bring-up kit's second Pico sends the host beat by
    itself; wired into the machine it makes permit P2 true "with no control program running". **Program check
    fixed** (`6a848ab6`); **open:** the "BENCH BEAT, never in the machine" label.
21. `2-sequences.md:205-211`; `README.md:187`, `349-350`. A hung supervisor loop lets a list run unwatched for
    "2.65 to 2.85 s" (by the fix's own 2 s grace); with another source on IN4, "4.72 s with nothing watching it".
    **Accepted** as the design; the stray-beat case is fixed by F17.
22. `5-software.md:103-106`; `7-changes.md:191` (B-5). The bring-up program run on an installed board "can hold the
    gate request high for 1 s"; add "unplug J3 first". **Open** (later; PR 649).
23. `6-people.md:23`, `175`, `192-194`; `7-changes.md:167` (F10). JP1 (SERVICE) left fitted: the limits (power
    ceiling, speed floor, gate-on limit) can be rewritten, and "Neither the firmware's ARM nor the host tests it".
    **Open** (later).
24. `5-software.md:90`, `94-97`. A debug or modified firmware build with the same protocol number is accepted; light
    is possible "as far as that build allows". **Open** (later; compare version and limits hash at `connect()`).
25. `6-people.md:106-108`, `121-131`. Work on the board is a cabinet lockout under PR 505's draft, stricter than the
    installed review's connector rules: "The two documents should say the same thing". Repair in place "means
    working on a live cabinet's field wiring". **Open** (for PR 505 and `CABLES.md`).
26. `6-people.md:161-162`; `7-changes.md:301-304`. Whether a build may be held and resumed after an interlock opens
    is an unanswered question to the LSO (LSO-O5); three more (LSO-L4, L5, L7) "block the first emission". **Open.**
27. `4-safety-split.md:95-105`; `7-changes.md:206` (D6). PR 620's video script words the board's gate as part of
    "the hard-wired chain" and shows "27-38 µs" as the answer to an open chain. **Open** (should-fix; wording).
28. `4-safety-split.md:76-77`; `7-changes.md:181` (F11). The supervisor's arming log line still says "the RTC5's
    LASERON gates the beam", read by the operator as emission is enabled. **Open** (later).
29. `evidence/other_ends.md:817-822`. Four documents disagree on where a cooling trip acts (the safety relay's
    inputs, a Pi input, the laser's interlock, a relay coil string). Evidence only; **open**.
30. `evidence/other_ends.md:770`, `906-908`. The LSO had asked on Dec 16 "about an emission light and signs, written
    low-power alignment procedures with training, and lockout"; the lit door sign (K5) is "an option"
    (`evidence/other_ends.md:311`), and PR 500's stop-time question to the LSO "is a to-do". **Open.**

## 3. Statements in the earlier review that contradict, or could be read against, my findings

Only the first is an outright conflict of substance. The rest are conclusions or headlines that differ.

1. **Against F2 (and F6d).** `3-beam-stopped.md:98-99`, on a gate stuck on: "Nothing for people. The housing is
   closed whenever the laser's interlock loops are, whatever the gate does". And `3-beam-stopped.md:118-119`: "The
   enclosure must hold it passively. Rule LAS-13 and `safety.md` section 4.2 already require that". The earlier
   review takes it as given that a closed housing holds a standing beam. My F2 says a sooted 14 gauge lid burns
   through in about 6-19 s under the deck's reflection and that nothing in the chain watches the lid. If F2 stands,
   "Nothing for people" does not.
2. **Against F1 and F9 (a headline, qualified by its own body).** `4-safety-split.md:3`: "**Answer: yes for people.
   The safety chain reaches the laser without touching the board". And `7-changes.md:198`: "The circuit itself needs
   nothing from this review: it does not use the board, and the board cannot defeat it." Both answer "does the chain
   depend on the board?", not "is the chain good enough?". The same file has "PL c as drawn against a required d or
   e" (`4-safety-split.md:24`) and, under what it did not check, "The safety chain's own design (PR 500 covers it,
   and finds it short of its required level)" (`4-safety-split.md:148`). Quoted alone, the headline contradicts F9.
3. **Against F6a (a different conclusion from the same fact).** `4-safety-split.md:53-54`: "I would not add
   SAFETY_OK to the hardware permit: it would save 2 ms on a path nobody may count on, and it adds parts."
   `7-changes.md:127` adds: "every E-stop would then need a second RESET". Round 6 followed that: no hardware path
   from IN3 to the gate.
4. **Against F8 (one part).** `1-interfaces.md:69`, on the scan head's supply: "Q2 only. Not the E-stop, not the
   safety relay | by design: after an E-stop the mirrors stay held". It treats the head staying powered as
   intended. It makes no such statement for the motors or the argon.
5. **Against F3d (possibly).** `4-safety-split.md:128-129`: "**A newer table already has it right.** The Pareto safety
   study's `pareto/safety/out/nhz-300w.md` (from `nhz.py`, 300 W)". It calls the 300 W table right for its rows and
   asks only for the numbers "at 400 W". If the 300 W document in my F3 is this table, the earlier review does not
   treat it as an error.
6. **Against F9c (a possible misreading, not a contradiction).** `evidence/other_ends.md:324`: "Omron G9SE-201, 24 VDC,
   3 W; PL e, Category 4 (ds); the sheet gives no PFHd", and `:342-343`: ""A mismatch between the channels latches
   until both open"". Neither says the relay detects a short between its channels, and `:376` says "The channels
   need separate cables to score: "required here"", which fits my finding. Evidence only.
7. **Against (d), by date.** `2-sequences.md:182`: "**Firmware does not look (mask 0, S2).** Supervisor's 0.2 s poll
   finds it and stops". That was PR 556 at `efac29e0`; the same file's opening note (`2-sequences.md:13-15`) says the
   firmware stops it since the fix. My observation matches the fixed code only.
8. **Against the word "certified" in F1.** `4-safety-split.md:136-137`: "The 500 ms itself is IPG's figure for the
   laser family, not measured on this unit (S6)." And `evidence/laser_head_public.md:354-355`: "The README's
   "< 500 ms" is the typical CW figure; the 2012 guide allows up to 1000 ms after a single fault." The maker's table
   quoted there reads "< 500 ms CW" (`:326`); "typical" is the helper's word.

Not found anywhere in the earlier review: the beam-catch strip, the beam-hit check, the deck's reflection or a
lid burn-through time, optical ports and their filters, the 62.1 mm and 50.8 mm figures, room oxygen (orifice,
hose, duct, 0.857 atm, the Macurco monitor's relay), the pressure relief, eyewear, thermocouples, toggle clamps,
and cross-channel short detection.
