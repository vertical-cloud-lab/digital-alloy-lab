# The audit's rig for the controls and software (issue 666, audit 7 of 8)

This folder joins the control software the way the machine would join it and runs it against a timed model of the
scan controller board. It was written for this audit and imports nothing from the repository's own test rig, with one
exception: `rig.join_pr510()` runs PR 556's `tests/pr510_join.py` to make the PR 510 + PR 556 copy of `ftctl`, since
that script is the only documented join.

## What runs

| Layer | Code | Changed? |
|---|---|---|
| Supervisor | `control/ftctl/supervisor.py` and `scanctl.py` on PR 556 (6b4855a), or PR 510 (bda5bdc) joined with it | no |
| Host driver | `control/ftctl/hw/xy2.py` through its own `SerialLink` | no |
| USB | `rig.py` `FakePort`: 1 ms per packet, can be pulled, a re-plugged or restarted board is a new device | the audit's |
| Firmware | `control/xy2-100/firmware/core/xy2_core.c` (v2.0.8), compiled for the host | no |
| Board | `rig.c`: the ARM one-shots, permits P1 to P3, the latch and the gate-on limit from `scan-controller/design/spec.md` §3 and §3a (PR 653), in 0.5 µs cells | the audit's |
| Host beat | `control/ftctl/hw/beat.py` and the spare Pico's `xy2-100/host-beat/main.py` (`Beat`), on a 10 ms timer | no |
| Plant | `control/ftctl/hw/sim.py`: gas, heat, stages, safety relay, laser. Its scan card is replaced by the driver above | no |
| Status wires | the analyzer's alarm relay to IN1, the TRACE_SAMPLE coil to IN2, the safety relay's X1 to IN3 | the audit's |

## What it leaves out

- Anything analog: the 0-10 V output, opto delays, the real one-shots (their timer values are passed in; the fast and
  slow corners are run as separate cases).
- The DMA block queue (0.64 ms) and timing inside a 10 µs frame.
- Real USB: enumeration, hubs, port names.
- The real analyzer, laser and scan head. The plant is `ftctl`'s own simulator, so anything it gets wrong is wrong
  here too.
- The Pi I/O node's own 5 s watchdog, unless a case asks for it: `ftctl`'s simulated node has none.
  `faults.node_watchdog(rig)` adds it (the drop is applied at the next request), from what `pinode_check.py`
  measured on the real class. Only `hang_heatup_node_watchdog` and `joined_hold_loop_hang_mid_node_watchdog` use it.
- A pause of the supervisor has to sit inside one of its own calls (`rig.hang_loop` from a wrapped call). A pause
  started from a clock hook is undone when the outer sleep returns, so it is not a pause.
- The driver's reply timeout (0.25 s) is wall-clock time, and the rest of the rig runs on a simulated clock. When
  the board model has to catch up a long simulated interval inside one read, the driver gives up on a reply that was
  on its way and sends the request again: 511 of 24,468 requests in the full-height build. A repeated request is
  allowed by the protocol (EXECUTE is asked about, not repeated), and the count is in each build's summary as
  `driver_retries`. It says nothing about the real link.
- `--now-set` (FT-1 as bought) uses PR 510's `Config().now_set()`: the real `StepDirAxis` driver on the repository's
  own model of the Teensy (`FakeController`), not on the sketch. `../piston/` runs the sketch itself.

## Rerun

```bash
bash setup.sh                                             # work trees, /tmp/venv, librig.so, /tmp/joined510
PY=/tmp/venv/bin/python
P=/tmp/wt/pr556/desktop-lpbf/fast-track/process/out
$PY run_build.py $P/build_first_coupons_15mm.npz full-coupons-pr556            # the committed build, all layers
$PY run_build.py $P/build_first_coupons_15mm.npz new-board-pr556 --flash new --layers 0 1 2
$PY scan_programs.py                                      # every layer of the four programs, Python and C rules
$PY scan_programs_by_hand.py                              # the same count from the files' arrays alone
$PY faults.py                                             # every fault case on PR 556 (about 5 min on 4 cores)
$PY faults.py --timers fast --tag pr556-fast lid_open_mid usb_scan_mid       # the board's timer corners
$PY faults.py --control /tmp/joined510 --tag joined       # the same cases on PR 510 joined with PR 556
$PY restart.py                                            # crash, hold and restart cases
# FT-1 as bought (PR 510's now_set(): the screw piston, the used recoater stage), on the joined copy
$PY faults.py --control /tmp/joined510 --tag joined-now --now-set
$PY restart.py --now-set
$PY run_build.py $P/build_first_coupons_15mm.npz full-accepted-pr556 --accepted          # every accepted layer
$PY run_build.py $P/build_first_coupons_15mm.npz full-accepted-joined-now --accepted --now-set --control /tmp/joined510
$PY operator_stop.py                                      # Ctrl-C once and twice, PR 556
$PY operator_stop.py --control /tmp/joined510 --tag joined-now --now-set
$PY pct_trouble.py                                        # the exhaust O2 transmitter at its trouble signal
$PY unarmed_stops.py                                      # the lid or the E-stop while the program is not armed
$PY unarmed_stops.py --control /tmp/joined510 --tag joined-now --now-set
$PY pinode_check.py                                       # the Pi I/O node's own classes on mock pins (25 s)
$PY no_pct_vent.py                                        # PR 562's --no-pct mode with the vent valve stuck shut
```

Each script writes to `out/`. A case name given on the command line runs only that case.

## Files

| File | What it is |
|---|---|
| `rig.c` | the board model and the platform under the firmware core |
| `rig.py` | the rig: board, port, beat Pico, status wires, operator, and the ways to break things |
| `run_build.py` | one build from power-up to shutdown |
| `scan_programs.py` | the committed scan programs against the firmware's list check |
| `faults.py` | fault injection: USB, sensors, valves, crashes, interlocks, board faults |
| `restart.py` | the same build killed or faulted, then started again (PR 556 alone, and PR 510 joined) |
| `scan_programs_by_hand.py` | the same four programs counted from the files' own arrays, with no driver or firmware code |
| `no_pct_vent.py` | PR 562's own supervisor and simulator, with and without the percent O₂ sensor, vent valve stuck shut (finding C-01's choice) |
| `pinode_check.py` | `hw/pinode.py`'s server and client run end to end on gpiozero's mock pins, with stand-ins for the HATs and the SOLO controllers |
| `out/scan-programs.md` | the table behind finding C-03 |
| `out/pinode.json` | its 15 checks (findings C-14, C-24, C-25) |
| `out/faults-pr556.md`, `-fast`, `-slow` | one row per fault case: when the gate last passed, what the supervisor did |
| `out/restart.json` | the restart and hold cases |
| `out/faults-joined.md`, `out/faults-joined-now.md` | the same 56 cases on PR 510 joined with PR 556: its default stage set, and FT-1 as bought |
| `out/restart-now.json` | the 13 joined restart and hold cases on FT-1 as bought |
| `out/full-accepted-*.json` | a build of every layer the controller accepts (202 layers, layer 0 to 499): PR 556, the join, the join as bought |
| `operator_stop.py`, `out/operator-stop-*.json` | Ctrl-C once at four moments, and a second Ctrl-C inside the safe stop |
| `unarmed_stops.py`, `out/unarmed-stops-*.json` | the lid opened or the E-stop pressed in a recoat (armed), in the start-up home and in the heat-up (not armed): finding C-38 |
| `pct_trouble.py`, `out/pct-trouble-pr556.json` | the exhaust's percent O₂ transmitter at its 24 mA trouble signal, in the purge and at the vent (findings C-37, C-25) |
| `out/full-coupons-pr556.json`, `out/new-board-pr556.json` | the two refusals at the start of a run |

## Reading a fault row

- **Gate output last on after**: time from the injected cause to the last moment the board's gate output was high.
- **Light commanded after**: gate-on time the board passed after the cause.
- **Marks blocked after**: gate-on time the firmware asked for and the board blocked.
- Each run idles 5 s after the supervisor returns, so the board's own timeouts have played out before the row is read.
