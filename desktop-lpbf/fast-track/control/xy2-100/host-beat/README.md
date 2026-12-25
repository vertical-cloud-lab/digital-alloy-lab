# The host beat for the scan board's IN4

The scan controller board lets the laser's gate through only while its permit latch is set, and the latch needs
permit P2: a falling edge on IN4 at least every 162 ms ([`spec.md` §3a](../../scan-controller/design/spec.md);
the window is 162 to 333 ms, simulated). Until now nothing made those edges. The whole-machine review of the board
found that as S1: the driver's "heartbeat" thread sends USB packets to the firmware, and no program toggles a pin.

This folder and [`ftctl/hw/beat.py`](../../ftctl/hw/beat.py) are the source of the beat. **It is not a safety
function.** It tells the board that the control program is alive. People are protected by the interlock chain,
which doesn't pass through it.

## How it works

| Part | What it does |
|---|---|
| A spare Pico on USB, running [`main.py`](main.py) (MicroPython) | Makes a 50 Hz square wave on GP15 from its own timer, but only on a lease. Each `F<ms>` line from the host lets the wave run that many milliseconds more, 1,000 at most. With the lease out, the pin is low and stays low |
| `HostBeat` in `ftctl/hw/beat.py` | A thread that sends `F400` every 0.1 s, but only while the supervisor's loop has checked in within the last 2 s |
| The supervisor's `poll()` | Checks in on every poll (`scan.checkin()`) |

The edges come from the Pico's timer, so a stall of the Linux host shorter than the lease doesn't gap them. The
lease comes from the supervisor's loop, so the beat stops when the loop does.

| Case | What happens |
|---|---|
| A layer upload (the loop doesn't poll for a second or so) | The beat runs on: the gap is under 2 s |
| The supervisor's loop hangs | The last feed goes out at most 2.0 s later, the lease runs 0.4 s more, and the board's window closes 0.16 to 0.33 s after the last edge. The latch clears **under 3 s** after the hang (2.0 + 0.1 + 0.4 + 0.33), and the controller cuts a running list |
| The program ends, or the host loses power | The same, or sooner: `close()` tells the Pico to stop at once |
| The beat Pico is unplugged or resets | No edges. Its own watchdog resets it if its loop hangs, and it starts silent |
| The board powers up before the host program runs | The pin is low, so no edge reaches IN4 (the case §3a asks the host to avoid) |

The three times are `HostBeat`'s arguments: `stale_s`, `period_s` and `lease_ms`. `stale_s` must be longer than the
longest pause the supervisor's loop makes in a good build. `HostBeat.stats()` keeps the longest gap between two
check-ins (`worst_checkin_gap_s`) and between two feeds; the driver puts them in the build file with the
controller's versions. Read them after a dry run before choosing a shorter `stale_s`.

## Setting it up

1. Any Pico or Pico 2 with MicroPython: `mpremote connect <port> cp main.py :main.py`, then unplug and replug it.
2. Wire GP15 (pin 20) to the board's J4-4 and GND (pin 18) to J4-5, as the board's bench kit does. Into J4-4's
   470 Ω and the opto's LED, 3.3 V drives about 4 mA. Never connect J4-4 to 24 V.
3. Find the Pico's USB serial number (`mpremote devs`, or `python -m serial.tools.list_ports -v`) and give it to
   the driver: `Xy2Scan(..., beat=HostBeat(serial_number="..."))`. The scan controller is a second USB serial
   device on the same host, and `/dev/ttyACM` numbers follow the order of plugging in, so open the beat by serial
   number. `open()` also asks the device for its name (`ft-beat 1 ...`) and stops the run if another device answers.

By hand, from any serial terminal: `?` reports, `F400` beats for 0.4 s (the Pico's LED is on while it beats), `S`
stops.

## What is tested, and what is not

Tested, on a simulated clock (`tests/test_host_beat.py`, 12 tests): the Pico program's logic (silent until fed,
50 Hz while leased, low when the lease runs out, the 1 s cap, noise on the line, the tick counter's wrap); the
feeder (feeds only while the loop checks in, runs through a 1.5 s upload, stops within the times above); and the
whole chain in the supervisor on the simulated machine, on the Python fake and on the firmware's C core: a build
completes with P2 made by this chain, and a supervisor loop that hangs 0.3 s into a 4 s list has the list cut by
the board about 2.8 s later, with the fault naming the host beat.

Not tested, because it needs the parts:

- `main.py` on a real Pico: the timer, USB and the watchdog are not run by the tests. Check the wave on a scope
  (50 Hz, 0 and 3.3 V), then pull the USB cable and check that the pin goes low and stays low.
- The board's real window. The 162 to 333 ms is simulated. Measure it on the board (stop the beat, time D61).
- The host's real timing: the longest check-in gap over a long dry run on the Pi.

## What it needs from other documents

These are not changed here:

- **The wiring plan** (PR 506): wire 851's source is this Pico's GP15, with its ground on J4-5. That ties the
  Pi's USB ground to the cabinet's 24 V return through the Pico, which the plan has to accept or isolate.
- **The purchase list**: one more Pico and a USB lead. With the scan board, the laser's adapter, the heater
  controllers' adapter, the stage and the piston controller, this is the sixth USB serial device on a Pi with four
  ports, so a hub as well (the review's S10).
- **The machine's start-up command**, when there is one, has to build `Xy2Scan` with `beat=`. No command builds a
  real machine on this controller yet.
