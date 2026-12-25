# Item 4. The safety split: is the safety circuit enough without the board?

**Answer: yes for people. The safety chain reaches the laser without touching the board, and the safety
calculation (PR 500) counts nothing the board does. Two documents written for the Laser Safety Officer do lean on
the gate path, though: the numbers sheet gives the beam's stop time as 1 ms by the laser gate and 20 ms by the
safety relay, where the safety calculation's own figure is up to 515 ms, and the request says the scan card's list
"stops in hardware", which was true of the RTC4 and is not true of this board (finding S7, must-fix in those two
documents). One fire-safety rule (GAS-06, "lasing needs chamber O2 below the set point") is carried only by the
supervisor and by this board's O2 permit, and neither is rated. That is a decision for the LSO and EHS, not a
defect of the board.**

*Correction, 10:10 UTC: this note's first version said no plan credits the board. My search then used the words
"gate permit", "dwell limit" and "parked or stationary beam" and missed the sheet, which says "laser gate". The
off-board trace (`evidence/other_ends.md`, list C) turned it up, and I read both documents myself.*

Edison's answer (`../../edison/`, quoted in `ROUNDS.md`) says the gate chain is functional only. This note checks the
machine against that: what stops the laser with the board taken out of the picture, and where a document leans on
the board anyway. Labels are the README's.

## 1. What stops the laser without the board

| Hazard | What acts, with no help from the board | Rating it has today | Does any plan lean on the board? |
|---|---|---|---|
| Lid or beam tube opened, E-stop pressed, key turned off | The devices open the Omron G9SE-201; its outputs 13-14 and 23-24 open the laser's two interlock loops directly (wires 341-344). Relay off within 15 ms, laser diode power off within 500 ms, or 1,000 ms with one loop failed (document: PR 500 `install/safety-pl.md` section 1) | PL c as drawn against a required d or e (PR 500's own finding, with its three fixes) | No. The same note lists the scan-stop path as "not certified, so it is not counted" |
| A stopped beam burning through the enclosure | Passive: rule LAS-13 says every surface the beam can reach must hold at full power with the beam still, or be watched by a stray-beam sensor in the chain (the bimetals, SF5). `safety.md` section 4.2: "Z136.1 gives no credit for scanning" | Screening calculation; the bimetals reach PL b | No, and it must stay that way: the dwell limit cannot be credited |
| Fiber unplugged, head removed | The laser's own interlocks and the module-present inhibit (`safety.md` section 4) | not assessed here | No |
| Heaters running away | E-stop's third contact and the heater contactor K1; the temperature limits | separate function | No |
| **O2 rising in the box while lasing** (reactive powder) | The supervisor's own O2 reading: start under 1,000 ppm, trip at 1,500 ppm (verified: `ftctl/config.py`) | none: host software | **Yes.** The board's permit P1 (analyzer relay AND sample valve open) is the only path from the O2 analyzer to the laser that does not pass through the host |
| Back-reflection into the laser from a beam that stops | The laser's own back-reflection protection; `ftctl`'s recipe rules refuse commanded marks under 100 mm/s | not a function for people. The laser's back-reflection rating is still owed in writing (`safety.md` section 4.2) | In part: see item 3. The dwell limit (75-134 ms, simulated) is far slower than a keyhole forms |

How I checked (verified unless marked): PR 506's `wiring/make_wiring.py` lines 357-370 and 457 (the relay's outputs
land on the laser's loops; its auxiliary output X1 feeds K3, the Pi's input and the board's IN3); PR 500's
`install/safety-pl.md` sections 1 and 2; `pareto/safety/README.md` rules LAS-13 and GAS-06; `safety.md` sections 4
and 12; `control/custom-control/gate-permit-board.md` ("not a safety function for people").

## 2. Can the board harm the safety circuit?

| Connection | What a fault on the board's side can do | Result |
|---|---|---|
| IN3 (SAFETY_OK) hangs on the relay's auxiliary output X1, with K3's coil and the Pi's input (wire 330) | A short on the IN3 wire pulls X1 down. X1 is not a safety output | SAFETY_OK reads false everywhere: the firmware and the supervisor stop. The laser's loops are unaffected |
| J3 gate and 0-10 V into the laser's control inputs | A stuck-high gate or a full-scale analog output | No light unless the loops are closed, START was pressed and the host sent emission-on (document: `ftctl/interlock.py`). With all three, see items 2 and 3 |
| J1, the cabinet's 24 V | A short blows the board's fuse or the branch protection | The G9SE is on the same 24 V: if the branch drops, the chain opens. Safe direction |
| J4's 0V_F and the cabinet's 0 V | R37 makes a second 0 V to PE bond (the machine-fit review's finding) | Earth-fault detection and noise, not the chain's logic |

Nothing on the board connects to the laser's interlock loops, and no failure of the board can close them.

## 3. What changed when the scan board replaced the RTC4

With the RTC4, X1 dropped relay K3, which pulled the card's /STOP input low: a hardware stop of the list. With the
scan board, X1 goes to IN3, which only the Pico reads (GP27). The firmware's 1 ms poll then drops the gate
(verified: `xy2_core.c` `xy2_poll`). IN3 is not in the board's hardware permit. So after a lid opening the light
ends in about 17 ms by firmware (model: 15 ms relay plus the poll), in about 65 ms by the supervisor's emission-off,
and within 515 ms by the safety function itself. Only the last is credited, and that is as it should be. I would
not add SAFETY_OK to the hardware permit: it would save 2 ms on a path nobody may count on, and it adds parts.

**"Only the Pico reads IN3", checked in the board files (added 14:26 UTC).** The sentence above came from the
board's description. In the three `.kicad_pcb` files (the ordered board's, round 2's and round 4's) the net `IN3`
has three pads on it and no more: the Pico's pad 32 (GP27), the pull-up R53 and the optocoupler U43's output. `IN1`
and `IN2` each have a fourth, an input of U50, the gate that makes the hardware permit; `IN4` has an input of U51,
the host-beat timer ([`checks/pins_from_the_board_files.py`](checks/pins_from_the_board_files.py), check 7;
reading only). So on every board that could be ordered, the safety relay's signal can stop the laser only through
firmware.

PR 506 keeps K3 and its cable for the RTC4 fallback. With the scan board in, K3 does nothing.

## 4. Where a plan leans on the board, or words it as if it did

1. **GAS-06 and `safety.md` section 12 ("laser enable requires O2 < set point").** Today that is the supervisor's
   reading plus this board's P1. If the LSO or EHS wants more than a functional interlock for the powder in use,
   the analyzer's relay belongs in the safety chain (an input pair on the safety relay, or a relay of its own in
   the laser's loops), not on this board. For the record, a lid opening is already in the chain; what P1 covers is a
   slow leak or a failed purge. Goes to PR 500's thread. Should-fix as a decision to record; no hardware today.
2. **P1 is only as good as the analyzer's relay.** Whether that relay is closed-when-good, what it does when the
   analyzer loses power or its cell fails, and who sets its 1,500 ppm set point are in item 1 (the interface
   table). A relay that reads "good" with the analyzer off would make P1 worthless without anyone noticing.
3. **The supervisor's arming log line still says "the RTC5's LASERON gates the beam"** (`supervisor.py`, `arm()`).
   Wording only, but it is the line an operator reads at the moment emission is enabled. Later; PR 556.
4. **The numbers sheet for the LSO gives stop times that the safety function does not meet (S7, must-fix; a
   document change).** See below.
5. **The LSO request describes the RTC4's hardware stop (S7).** `day0/README.md` section 1.2: "A relay on its
   auxiliary output pulls the scan card's /STOP input, so the list stops in hardware." With the scan board, that
   auxiliary output goes to IN3, which only the Pico's firmware reads (section 3).
6. **Nothing else that I found.** The safety documents that mention a stopped beam (LAS-13, `safety.md` 4.2 and
   4.3) all take the passive route. Two searches: the fast-track documents for the gate permit, the dwell limit
   and a parked or stationary beam; then `fast-track/day0/`, `fast-track/README.md`, `safety.md`, `pareto/safety/`
   and PR 500's `install/` for "laser gate", "stops in hardware" and "/STOP".
7. **Added 11:39 UTC, from the procedures thread (PR 505), which I had not read when I wrote point 6.** Its drafts
   take the same line as this item: the board "isn't part of the interlock chain", and "the chain, not the board,
   is what the procedures rely on for people" (question LSO-O8); the board's gate dropping on its watchdogs "is
   control, not isolation" (`06f-lockout-tagout.md` section 1). They also plan one deliberate defeat of a permit:
   a test plug that makes P1 for closed-box commissioning before the gas system exists, pending the LSO's answer
   (LSO-L4). P1 guards the part and the powder's atmosphere, not people, so that does not touch the split. It
   does touch point 1: with the plug in, the supervisor's own O2 reading is the only thing between a leak and
   marking in air. [Item 6](6-people.md) section 2, point 5 has a program check for a plug left in.
8. **The every-step video's script words the gate as part of the hard-wired chain (should-fix; wording; added
   11:49 UTC).** PR 620's storyboard, chapter 6, beat 6.0030: the chain feeds "a safety relay, whose outputs are the
   laser's two interlock loops and the controller's gate". Chapter 8, beat 8.0044: "the hard-wired chain acts
   first: the safety relay cuts the laser, the scan board drops its gate", with "Scan board's gate: 27-38 µs" on
   the panel. The relay's third output is its auxiliary contact, which the safety calculation calls "not a safety
   output"; it goes to IN3, which the Pico's firmware reads. And 27-38 µs is how fast the board drops the gate
   when the frames stop, not when the chain opens (the relay's 15 ms, then about 2 ms of firmware: the estimate
   in [item 2](2-sequences.md)). The same
   script has the right line elsewhere: "People's safety never runs through code" (beat 4.0034), and 515 ms for
   the laser (beat 4.0060). Found by my helper's survey, read by me. Goes to PR 620: say that the relay opens the
   laser's two loops and tells the scan controller, which stops the list in firmware.

### S7. The stop times given to the Laser Safety Officer credit the gate and leave out the laser's own 500 ms (must-fix; documents)

- **Where:** `fast-track/day0/lso-numbers.md` rows 23 to 25, written by `day0/lso_numbers.py` lines 70-72 (PR 294's
  branch); `day0/README.md` section 1.2, the request that sends the sheet.
- **What was already found (corrected 11:49 UTC):** the assumptions audit (PR 561, Dec 18) has the 20 ms row: its
  EHS-10 is marked `mismatch`, "400 W x 0.5 s = 200 J (400 J at 1 s), not 8 J", "The LSO table understates the
  energy on the interlock path by 25x", and it says the /STOP path "is not counted as a safety function"
  (`assumptions-audit/assumptions.csv` line 182). I had not read it and wrote this finding as mine. Its row
  CTL-02 leaves a decision open: "what must carry the stop (K3 to the card, the gate)", and "if the beam must be
  off in under 500 ms with one channel failed, the gate/K3 path must carry it alone". From the board's side the
  answer is that it cannot: with this board K3's hardware stop is gone, IN3 is read by firmware, and the laser's
  maker rules its gate input out for safety. What this review adds is that half, the 1 ms row, and the date.
- **What it says:** "Energy on a stationary spot before the beam stops: laser gate (12 µs) and wiring, 1 ms:
  0.4 J", "safety relay into the laser's interlock loop, 20 ms: 8.0 J", "a slow path, 100 ms: 40.0 J".
- **What goes wrong:** the 1 ms row is this board's gate output. Edison's answer, the board's own spec and the
  laser maker ("the modulation signal is not intended to be used for functional safety", IPG's YLR guide) all say
  it cannot be counted. The 20 ms row is the safety relay alone. PR 500's safety calculation, written later, puts
  the whole path at up to 515 ms (relay 15 ms, then the laser removes diode power within 500 ms) and 1,015 ms with
  one loop failed. At 400 W that is 206 J and 406 J (P x t, my arithmetic), 26 and 51 times the sheet's 8 J, and
  5 and 10 times its slowest row. The sheet is what the LSO is asked to judge the interlock by. PR 500's
  `install/` documents do not mention the sheet, so nothing corrects it.
- **A newer table already has it right.** The Pareto safety study's `pareto/safety/out/nhz-300w.md` (from `nhz.py`,
  300 W) lists three rows: the scan card's stop and the laser gate, the G9SE's outputs (15 ms), and "laser removes
  diode power (IPG guide, 500 ms): 150 J". It also notes that `day0/lso_numbers.py`'s hazard distances are short
  by a factor of √2. FT-1's sheet was not brought up to it.
- **How I checked:** verified by reading the sheet, its script, `day0/README.md` lines 28-31 and 74, PR 500's
  `install/safety-pl.md` lines 80, 88-89 and 280-281, and `pareto/safety/README.md` lines 597-607. `git log` dates
  the sheet's last change to Dec 13 and PR 500's note to Dec 18. The request has not been sent ("Nobody has been
  contacted", `day0/README.md`).
- **How sure:** high that the documents disagree. The 500 ms itself is IPG's figure for the laser family, not
  measured on this unit (S6).
- **Smallest fix:** in `lso_numbers.py`, replace the three rows with `nhz.py`'s three at 400 W (gate path, marked
  "functional, not counted"; relay 15 ms; laser 500 ms, with 1,015 ms for one loop failed, citing `safety-pl.md`
  section 7), and take `nhz.py`'s √2 correction with them. In `day0/README.md` section 1.2, replace the /STOP
  sentence with what the scan board does: the auxiliary output tells the controller's firmware, which stops the
  list; not counted. PR 500's `safety-pl.md` line 88 words the same path for the RTC ("pulls the RTC's /STOP low
  and stops the scan list in hardware"); it does not count it, so that is wording only. Goes to PR 294 (the
  `day0/` files) and PR 500's thread (it owns the stop time).

## 5. What I did not check

The safety chain's own design (PR 500 covers it, and finds it short of its required level), the laser's interlock
response time on this used unit (the 500 ms is IPG's figure for the family, not measured), and BYU's own review.
I did not read the standards; they are paywalled.
