# Item 4. The safety split: is the safety circuit enough without the board?

**Answer: yes for people, and no plan credits the board with protecting people. One fire-safety rule (GAS-06,
"lasing needs chamber O2 below the set point") is carried only by the supervisor and by this board's O2 permit, and
neither is rated. That is a decision for the LSO and EHS, not a defect of the board.**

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
4. **Nothing else.** I searched the fast-track documents for the gate permit, the dwell limit and a parked or
   stationary beam. The safety documents that mention a stopped beam (LAS-13, `safety.md` 4.2 and 4.3) all take
   the passive route.

## 5. What I did not check

The safety chain's own design (PR 500 covers it, and finds it short of its required level), the laser's interlock
response time on this used unit (the 500 ms is IPG's figure for the family, not measured), and BYU's own review.
I did not read the standards; they are paywalled.
