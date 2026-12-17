# The gate-permit board: a parked beam or an un-inerted box ends in hardware, whatever the software does

For [issue #550](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/550). This is a concept, not a
schematic. Part choices and prices are **estimates**: Digi-Key's API refused this run's credentials (HTTP 401), so
nothing was priced live.

## What it is

A small board in its own box, between the scan controller's gate output (the RTC4's LASERON, or issue 549's
controller) and the laser's gate (modulation) input. The control README (§4, §12) keeps that line free for closed-loop
work, through a terminal block. (It cites io-list rows CL-01 to CL-08, which `io-list.csv` doesn't have yet.) The laser sees the gate only when every permit is true:

| Permit | Source | True when |
|---|---|---|
| P1, O₂ | One of the Series 3000 trace analyzer's alarm relays (dry Form C contact, fail-safe mode: energized below the set point), wired with 24 V into an optocoupler. A second optocoupler senses the TRACE_SAMPLE valve's coil | The analyzer reads under the 1,500 ppm trip **and** its sample valve is open. A cell sealed in argon reads low, which is why the valve's state is ANDed in |
| P2, host | A heartbeat from the host into a charge-pump input, so a bit stuck high or low drops the permit (addition A14). On the RTC4 path it's a spare bit of the card's digital output port, which the PC toggles at 10 Hz or more. That works only if writing it while a list runs can't disturb the list's own layer-marker bit; check on the bench, or use a USB GPIO adapter there too. On the XY2-100 path it's a Pi output: the Pi's GPIO pins are all assigned once the loop is fitted, and GPIO 2 and 3 (I²C) are inputs, so it needs a USB GPIO adapter (about $5-15, estimate) | The host's control program is alive and looping |
| P3, dwell | A retriggerable timer on the gate input itself | The gate has been high for less than T_max without a break. T_max is set by a DIP switch per bed, from `program_limits.py`: no good Ø40 program holds the gate past about 50 ms (50.2 ms; set 100 ms), and the T3 bars' contours run 293 ms (set 400 ms) |
| P4, motion (stage 2) | A Raspberry Pi Pico 2 class board with RS-422 receivers on the XY2-100 lines (a high-impedance tap) | The X or Y position words have changed in the last ~1 ms while the gate is high |

Any permit that drops while armed latches the board off. A front-panel button resets it, and only once every permit is
true again. LEDs show which permit dropped, and an output tells the Pi (`PERMIT_OK`) so `ftctl` can log it. Its GPIO pins are taken, so it goes to a spare
MCC 128 channel (6 or 7) through a 33k/10k divider, as LOOP_FLOW_OK does.

**Fail-safe by construction:** no power, no gate. The output is an AND gate driving a buffer, with a pull-down at the
laser end. A board that loses its supply, or a cable that's pulled, leaves the gate low.

**What it is not:** a safety function for people. The G9SE chain, which opens the laser's own interlock loops, stays
the only thing between a person and the beam. The board protects the laser, the optics and the powder bed from
software. Don't route anything from the chain through it, and don't count it in PR 500's performance-level
calculation.

**What it can't catch.** P3 times the gate, not the mirrors. So it can't be set tighter than the longest good
polyline, and it can't see a brief still exposure: the committed programs' near-zero-length marks each light one spot for
about 250 µs (README §5). Those are for the checks made when a list is loaded: the planner's short-mark rule (A4), the
card-unit check (A2) and, on issue 549's controller, FW-5 and FW-14 ([`firmware-requirements.md`](firmware-requirements.md)).
P4 sees stillness directly, but only after about 1 ms.

## How it fits issue 549's controller (PR #556)

[PR #556](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/556)'s protocol v1 puts its own hardware
one-shot on the controller (`WD_OK`). It is fed by the XY2-100 SYNC line and by a 1 ms heartbeat from core 1, and it
drops the gate 30 µs after frames stop or 5 ms after core 1 hangs. That covers what stops the frames. This board
covers what keeps them running:
- a long laser-off or polygon delay;
- a units bug in MARK_SPEED;
- a firmware bug that defeats the list checks;
- the O₂ and host permits, which v1 doesn't take.

The two don't overlap.

Issue 549's second follow-up asks whether to build a custom PCB for the controller, with a hardware watchdog on the
gate. If it does, this board's stage 1 can go on that PCB as a separate section: the P1 optocouplers, the P3 timer and
its switches, the latch, the reset button, the AND gate and the output buffer. That saves the box and a cable, about
$15-30 (estimate). The conditions that keep it independent:
- the RP2350 drives only GATE_REQ into the section, and reads PERMIT_OK and the permit lines as inputs. Nothing from
  the MCU can set or reset the latch, or change T_max;
- the latch resets only from the physical button;
- the AND gate, the buffer and the pull-down are the last parts before the gate's connector, after the controller's
  own `WD_OK` AND;
- P4, if fitted there, runs on its own small MCU, not on the RP2350 that makes the frames.

If the RTC4 fallback is used instead, build the standalone box.

## Stage 1 parts (estimates)

| Part | Example | Each (estimate) |
|---|---|---:|
| Quad AND, 5 V, ±24 mA outputs (drives the laser's 5-24 V CMOS gate, 6 mA sink) | 74ACT08 | $1 |
| Dual D flip-flop (the latch) | 74HC74 | $1 |
| Dual retriggerable monostable (the dwell timer), or a counter from a crystal | 74HC123, or 74HC4060 + crystal | $1-3 |
| Quad optocoupler for the 24 V permits | TLP291-4 class | $2 |
| 24 V → 5 V DC-DC | R-78E5.0-0.5 class | $4 |
| DIP switch for T_max, reset button, LEDs, BNC in and out, terminal blocks | | $15-25 |
| Die-cast box and a perfboard or small PCB | Hammond 1590B class | $15-30 |
| **Total** | | **about $40-70** |

**Stage 2** adds a Pico 2 class board, two quad RS-422 receivers (AM26LV32 class) and a DB25 Y-tap for the head's
cable: about $15-30 more. Its firmware is code, so it gets the same review as `ftctl` and its own bench test (park the
beam into the dump; the board drops the gate within ~1 ms).

**Budget:** stage 1 fits the $2,839 headroom under the $35,000 cap, and P1 is fire protection, so it belongs on the
`now` list. Stage 2 waits for the `later` list, unless issue 549's controller becomes the main scan path. In that case
stage 1 must be on the bench before that path's first light, and stage 2 soon after.

## Bench tests (with the beam in the dump, or the gate on a scope with the laser off)

1. Each permit alone: drop it, and the gate drops within 10 µs of the permit's edge (P3 at T_max, P4 at ~1 ms). The
   latch holds, and the reset refuses while the permit is still down.
2. Power off the board mid-mark: the gate drops.
3. A good program (the first-coupon build's layers, from the dry run): no trip in 500 layers.
4. A parked beam (a list or stream that stops with the gate on): P3, and P4 once fitted, trip.
5. The O₂ permit: a calibration gas over the set point, and the valve closed, each drop P1.

Log the results in the commissioning record next to the chain's proof test.
