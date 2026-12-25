# What issue 549's XY2-100 controller must refuse

For [issue #550](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/550). These are requirements and bench
tests, not a design. The driver, the firmware, the board and the microcontroller are
[issue #549](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/549)'s
([PR #556](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/556): a Pico 2 driven from the Pi 5 over
USB, C on the Pico SDK, PIO for the frames). This file is checked against that branch's
[`xy2-100/PROTOCOL.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/xy2-100-linux-20261217/desktop-lpbf/fast-track/control/xy2-100/PROTOCOL.md)
(protocol v1, as of commit `380df6dc`, 08:28 UTC on 2026-12-17) and its host driver, `ftctl/hw/xy2.py`. The driver
refuses points outside the 16-bit field and a speed outside Q16.16's range; its fake controller refuses what v1's NAK
codes refuse. Neither checks the floor, the ceiling, zero-length marks or the delays yet. Where 549 settles a detail
differently, follow 549. What matters is that every row has a test that passes before that path's first light.

**Status against the firmware (Dec 18):** issue 549's
[README §5.2](../xy2-100/README.md#52-issue-550s-requirements-against-the-firmware) has a row-by-row table. 13 rows
are done in code (protocol v2), and FW-1 and FW-12 are partial. Every row's bench test is still to run.

**Why the list is needed.** With the RTC4, SCANLAB's card does three things on its own:
- it runs a whole list without the PC;
- it lights the laser only during marks;
- it turns off all laser signals on `stop_execution` or on /STOP held low for 10 µs
  ([RTC4 manual p. 13](https://www.manualslib.com/manual/1581336/Scanlab-Rtc-4.html?page=13)).

The nearest published precedent for issue 549's controller is DTU's open XY2-100 controller, a Teensy 3.6 using
DMA that enables the laser as each position word goes out ([Andersen 2022](https://utw10945.utweb.utexas.edu/sites/default/files/2022/A%20Unified%20System%20Controller%20for%20Open-Source%20Powder.pdf)). Its paper doesn't
mention a watchdog, an interlock or what the gate does when the stream stops. Those are ours to add.

Protocol v1 copies the RTC4's model: the host loads a whole layer as a list, the controller checks its CRC, then runs it
from its own memory on a 10 µs clock. Its §5 covers a stalled stream well. A hardware one-shot fed by SYNC drops the
gate 30 µs after frames stop, and a pull-down holds the gate off through a reset. What v1 doesn't yet check is **what
is in the list**: speeds, powers, positions, delays and zero-length marks. Nor does it say which settings can change
while the laser is armed. Those are the paths by which a live, healthy stream parks the beam, and the one-shot can't
see them: SYNC keeps running.

None of this is a personnel safety function. People are protected by the G9SE chain, which opens the laser's own
interlock loops whatever the controller does. These requirements protect the laser, the optics and the build. They
are written so that a bug in the Pi's code, or in the controller's firmware, can't leave the beam lit in one place.

## Requirements

In the "v1" column, **covered** means PROTOCOL.md v1 already does it; **partly** and **not yet** say what to add. Bench
tests use the guide beam, the beam into a dump, or the gate on a scope with the chain open.

| Id | Requirement | In protocol v1 | Why | Bench test |
|---|---|---|---|---|
| FW-1 | **Gate off by default.** At power-up, reset, brown-out, reflash and every fault, the gate output is low and the power output is 0 V. A pull-down on the gate driver's input means a pin left floating in reset can't light the laser | Covered (§5.1) | An MCU pin floats during reset and boot | Power-cycle, reset and reflash with a scope on the gate and the DAC: no pulse longer than 1 µs |
| FW-2 | **Underrun.** If frames stop while the gate is on, the gate goes low within a few frames, and the fault latches until the host re-arms | Covered (§5.1, §5.3: SYNC one-shot at 30 µs, fault UNDERRUN) | A stalled producer parks the beam | Stall the producer mid-mark in a debug build: the gate drops within 30 µs and stays low |
| FW-3 | **Host watchdog.** While armed or busy, no valid packet for `host_timeout_ms` stops the list and latches a fault | Covered (§5.4: 250 ms default, 50-2000). Add: `host_timeout_ms` can't change while armed (FW-15) | A host that hangs mid-build. 250 ms is fine here because the list runs from the controller's memory and was checked when loaded (FW-5 to FW-7, FW-14) | Kill the host process, then unplug the link: the list stops within the timeout each time |
| FW-4 | **MCU watchdog.** A firmware hang resets the MCU, and FW-1 then holds the gate low | Covered (§5.5: RP2350 watchdog at 100 ms, fed only while core 1's frame count advances; core 1's 1 ms heartbeat into the one-shot) | A firmware hang inside the frame loop | A debug build that hangs on command: the gate drops at the one-shot's 5 ms, the MCU resets at 100 ms |
| FW-5 | **Speed floor, checked when the list is loaded.** At LIST_END, refuse a MARK_SPEED below the floor in bits per tick (100 mm/s ≈ 0.37 bits a 10 µs tick at 368.6 bits/mm, Q16.16 ≈ 24,160) and a MARK_ABS of zero length. Also refuse any run of marks whose travel over its gate-on time, counting the list's laser delays and polygon delays, averages under the floor | **Not yet** | The mm/s rule in `backref.py` checks the recipe, not what reaches the controller, and a units bug can sit between them ([`program_limits.py`](program_limits.py) shows one). The committed programs carry marks under 1 µm long, each a 250-260 µs still exposure at 255 W, and about 1,000 short runs that average under 100 mm/s while lit. The nominal-speed rule passes all of them (README §5) | Load lists with each fault (MARK_SPEED at 1 mm/s, a zero-length MARK_ABS, a 20 µm mark at 800 mm/s): each NAKed at LIST_END, the gate never rises |
| FW-6 | **Power ceiling.** At LIST_END, refuse any POWER code above the ceiling in the limits block: a fault, not a clamp. An analog clamp after the DAC (a locked trimmer, as MON10's front end draws) backs it | **Not yet** (POWER takes 0-4,095) | A units bug in power. The ceiling stays below 400 W until IPG says whether this laser has back-reflection protection | Load a list with 100 % against a 300 W ceiling: NAKed; force the DAC to full scale in a debug build: the analog output stays at or under the clamp |
| FW-7 | **Field box.** At LIST_END, refuse a JUMP_ABS, MARK_ABS or MOVE_ABS point outside the bed's box, and refuse a GOTO outside it. At CORR_END, refuse correction entries larger than the limit, so a bad table can't carry a checked point out of the box | **Not yet** (the driver checks the 16-bit field, not the bed's box; the corrected position is clamped to the field, which still lets a bad table move a point anywhere in it) | A wrong offset, a flipped axis, a bad file or a bad correction table | Load a point 1 bit outside the box, and a table with one large entry: each NAKed |
| FW-8 | **Limits block.** The limits (power ceiling, speed floor, delay bounds, field boxes, longest gate-on time per bed, correction bound) live in flash, are loaded at boot, and are reported with their hash in PONG and STATUS. The host can read them but can't write them. Changing them needs a service mode: a jumper on the board, disarmed, logged | **Not yet** | Keeps the optimizer, and any bug on the Pi, out of the limits (rule 3 of the README's architecture) | Try to write a limit over USB: refused; the hash in the build file matches the flashed block |
| FW-9 | **Head status into the gate.** If the head's status word fails the mask, the list stops and the gate drops. A zero mask (not checked) refuses ARM once the bench has set the mask | Partly (§2.1 `status_mask`, default 0; fault HEAD_STATUS). On PR 556's Pico 2 controller the status word's fixed bits are required whatever the mask is, so a missing head never reads "OK" | The RTC4 lacks the RTC5's `set_laser_control`; here it's free | Force the status line: the gate drops; set the mask to 0: ARM is refused |
| FW-10 | **The chain as an input.** SAFETY_OK from the G9SE stops the list and drops the gate, and ARM is refused while it's low. On the RTC4 the same signal reaches /STOP through K3, whose coil is on the G9SE's X1 (io-list S-07, S-13), so the two paths match. It is redundant with the chain, not a substitute for it. If the host needs a stop that works without the USB link, it can come from A14's USB GPIO adapter | Covered (§5.2) | Matches what the RTC4 path does when the chain opens | Open the lid with the beam in the dump: the list stops and the gate drops before the chain removes the laser's supply |
| FW-11 | **One choke point and deterministic timing.** Frames come from PIO and DMA, not a software loop; position, gate and power change in the same frame; one function can raise the gate request, and the checks run before it | Mostly (PIO frames; gate = GATE_REQ AND WD_OK in hardware) | Keeps later features from going around the checks | Logic analyzer on clock, sync, X, Y, gate and DAC: frame jitter under 1 µs (target); a code review against this row |
| FW-12 | **Report what ran.** After each list: frames sent, frames with the gate on, the longest gate-on stretch, the highest POWER code, underruns, every fault. Optionally the commanded (x, y, power, gate) of every frame back to the Pi | Partly (STATUS: `ticks`, `pos`, `frames`, `underruns`, last `x`, `y`) | Closes part of risk R6 (what was logged against what ran), and gives the position-synced log the RTC4 can't (`trace()` is `None` there) | Compare a layer's report with the plan: frame counts within one tick per mark |
| FW-13 | **Versions on record.** The firmware version, build id and limits hash go into every build file (addition A5) | Partly (PONG: `fw_version`, `build_id`) | Provenance | Present in the HDF5 |
| FW-14 | **Delays bounded.** At LIST_END, refuse a laser-off delay minus laser-on delay above its bound, a negative laser-on delay below its bound, and a polygon or mark delay above its bound. Each of these holds the gate on with the mirrors still or nearly so | **Not yet** (LASER_DELAYS take any i32 in 0.5 µs; a polygon delay can be 65,535 ticks, 655 ms) | The committed programs use 250 µs on, 500 µs off and a 250 µs polygon delay. A bound of about twice those values (an estimate, to set from the delay test pattern) keeps the RTC-style timing and refuses a dwell | Load lists with a 10 ms laser-off delay and a 100 ms polygon delay: each NAKed |
| FW-15 | **Nothing that moves or inverts the beam changes while armed.** CONFIG, CORR_BEGIN/DATA/END and the limits are refused while armed or busy. The gate's polarity is set in hardware (the board build or a jumper), not by CONFIG | **Not yet** (§2.1 `gate_active_high` and the mounting flags are CONFIG fields, with no rule for when) | With the polarity in firmware, "gate off" on the wire depends on a setting: an inverted setting lights the laser whenever the controller means it off, and a watchdog trip can't fix that. A flip or swap mid-build moves every mark | Send CONFIG and CORR while armed: NAKed; scope the gate through reset with each jumper setting: off on the wire both times |

**How the rows divide.** v1 covers the stalled stream well (FW-1 to FW-4) and takes the chain as an input (FW-10). The rows marked "not yet" check the
list's contents when it's loaded and pin down the settings while armed. They are the controller's version of the
card-unit check ([addition A2](README.md#4-additions-ranked-by-risk-reduced-per-hour)), so the numbers come from the
same limits file (A9).

**Independent backstop.** The gate-permit board ([`gate-permit-board.md`](gate-permit-board.md)) sits between the
controller's gate output and the laser. It times the gate and takes the O₂ and heartbeat permits without running any
of the controller's code. v1's one-shot catches frames that stop. The board's dwell timer catches what keeps frames
running: a long delay, a units bug in MARK_SPEED, or a firmware bug that defeats FW-5 and FW-14. At stage 2, the
board's motion check catches the same at about 1 ms. If 549 builds its own PCB, the board's stage-1 logic can sit on
it as a separate section, provided the RP2350 can only read it (see the board's file).
