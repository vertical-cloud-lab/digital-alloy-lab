# What issue 549's XY2-100 controller must refuse

For [issue #550](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/550). These are requirements and bench
tests, not a design. The driver, the firmware and the microcontroller choice are
[issue #549](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/549)'s; this file doesn't duplicate them.

**Why the list is needed.** With the RTC4, SCANLAB's card does three things on its own:
- it runs a whole list without the PC;
- it lights the laser only during marks;
- it turns off all laser signals on `stop_execution` or on /STOP held low for 10 µs
  ([RTC4 manual p. 13](https://www.manualslib.com/manual/1581336/Scanlab-Rtc-4.html?page=13)).

A controller fed point by point from the Pi has none of that unless its firmware does it. Its failure mode is a stalled
stream: the mirrors hold their last position while the gate stays on. That is the parked beam the back-reflection
study ranks highest for the used laser (issue 451).

None of this is a personnel safety function. People are protected by the G9SE chain, which opens the laser's own
interlock loops whatever the controller does. These requirements protect the laser, the optics and the build. They
are written so that a bug in the Pi's code, or in the controller's main loop, can't leave the beam lit in one place.

## Requirements

| Id | Requirement | Why | Bench test (beam into the dump, or the gate on a scope with the laser off) |
|---|---|---|---|
| FW-1 | **Gate off by default.** At power-up, reset, brown-out, reflash and every fault, the gate output is low and the power output is 0 V. A pull-down on the gate driver's input means a pin left floating in reset can't light the laser | An MCU pin floats during reset and boot | Power-cycle, reset and reflash with a scope on the gate and the DAC: no pulse longer than 1 µs |
| FW-2 | **Underrun.** If the point buffer empties while the gate is on, the gate goes low in the same 10 µs frame. The controller then latches a fault: no resume until the host re-arms the layer | The Pi is not real-time; a stalled stream parks the beam | Stop the host stream mid-mark: the gate drops within 10 µs and stays low |
| FW-3 | **Heartbeat.** While armed, the host sends a heartbeat at least every 20 ms. After 100 ms without one (set at boot, not at run time), the gate goes low and the fault latches | A host that hangs while the buffer still holds points | Kill the host process, then unplug the link: the gate is low within 100 ms each time |
| FW-4 | **Hardware watchdog.** The MCU's own watchdog resets it if the main loop stalls for more than a few ms, and FW-1 then holds the gate low | A firmware hang inside the frame loop | A debug build that hangs on command: the gate drops at the watchdog period |
| FW-5 | **Speed floor in firmware.** While the gate is on, the commanded position must move at least the floor's distance (100 mm/s × 1 ms = 0.1 mm, about 37 bits at 368 bits/mm) in every 1 ms window. Otherwise the gate goes low and the fault latches. The window lets the RTC-style corner pause (a 50 µs polygon delay) through. A registered point-exposure strategy may raise the allowed dwell through the limits block, never through the host | The mm/s rule in `backref.py` checks the recipe, not what the controller does; a units bug can sit between them (`program_limits.py` shows one) | Stream a mark at 1 mm/s with the gate on: the gate drops within about 1 ms |
| FW-6 | **Power ceiling.** The DAC code never exceeds the ceiling in the limits block. A request above it is a fault, not a clamp. An analog clamp after the DAC (a locked trimmer, as MON10's front end draws) backs it | A units bug in power; the ceiling below 400 W until IPG says whether this laser has back-reflection protection | Request 100 % with a 300 W ceiling: the fault fires and the analog output stays at or under the clamp |
| FW-7 | **Field box.** Every point is checked against the bed's field box (in bits) when it's queued, before it can be emitted | A wrong offset, a flipped axis or a bad file | Queue a point outside the box: refused before the gate rises |
| FW-8 | **Limits block.** The limits (ceiling, floor, dwell window, field boxes, longest continuous gate time per bed, heartbeat timeout) are loaded from flash at boot and reported with their sha256. The host can read them but can't write them while armed. Changing them needs a service mode that drops the gate permit and is logged | Keeps the optimizer, and any bug on the Pi, out of the limits | Try to write a limit while armed: refused; the hash in the build file matches the flashed block |
| FW-9 | **Head status into the gate.** If the head's status channel reports an error, the gate drops (if the 2003 hurrySCAN 25 sends status) | The RTC4 lacks the RTC5's `set_laser_control`; here it's free | Force the status line: the gate drops |
| FW-10 | **The chain and /STOP as inputs.** SAFETY_OK from the G9SE and a /STOP line (K3's contact, as for the RTC) each drop the gate and stop the stream. This is redundant with the chain, not a substitute for it | Matches the RTC's /STOP behavior, which `ftctl`'s safe stop expects | Open the lid with the beam into the dump: the stream stops and the gate drops before the chain removes the laser's supply |
| FW-11 | **One choke point and deterministic timing.** Frames come from a hardware timer, PIO or DMA, not a software loop. Position, gate and power update in the same frame. Exactly one function can raise the gate, and every check above runs in it. No dynamic memory in the frame path | Keeps the checks from being bypassed by a later feature | Logic analyzer on the clock, sync, X, Y, gate and DAC: frame jitter under 1 µs (target); code review against this row |
| FW-12 | **Report what ran.** Per layer: frames sent, frames with the gate on, underruns, the highest power code, the least travel per window, every fault. Optionally the commanded (x, y, power, gate) of every frame back to the Pi | Closes part of risk R6 (logged against run); gives the position-synced log the RTC4 can't (`trace()` is `None` there) | Compare a layer's report with the plan: frame counts within one list's rounding |
| FW-13 | **Versions on record.** The firmware version and the limits hash go into every build file (addition A5) | Provenance | Present in the HDF5 |

**What issue 549 already plans** (its issue text): a watchdog that drops the laser gate on loss of comms (FW-2 and
FW-3), the delays, and layer streaming from `ftctl`. FW-1 and FW-4 to FW-13 are what this run adds. Where 549's branch
settles a detail differently, follow 549's: the point is that every row has a test that passes before first light.

**Independent backstop.** The gate-permit board ([`gate-permit-board.md`](gate-permit-board.md)) sits between the
controller's gate output and the laser. It times the gate and takes the O₂ and heartbeat permits without running any
of the controller's code. So a firmware bug that defeats FW-2 to FW-5 still ends at the board's dwell timer.
