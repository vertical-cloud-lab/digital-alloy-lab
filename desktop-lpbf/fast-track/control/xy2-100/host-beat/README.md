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
| A call from the layer loop that takes more than about 2 s (a slow camera capture, a very long upload) | Above about 2.4 s the lease runs out, the board's latch clears, and the next layer asks for RESET again. **A call from the layer loop has to return within about 1 s, or do its work off the loop** (the note at `Camera` in `ftctl/hw/interfaces.py` says so). The whole-machine review tried it: a 2.6 s capture took 4 presses for 3 layers |
| Something else beats on IN4 when the program starts (the bring-up kit's bench beat left on J4, a shorted input) | `Xy2Scan.open()` reads the board's status before its first feed. If the board already reports a host beat, and it doesn't stop within 1.5 s, the run ends there, before the purge: P2 would otherwise hold with the program hung |
| The supervisor's loop hangs | The last feed goes out at most 2.0 s later, the lease runs 0.4 s more, and the board's window closes 0.16 to 0.33 s after the last edge. The latch clears **under 3 s** after the hang (2.0 + 0.1 + 0.4 + 0.33), and the controller cuts a running list |
| The program ends, or the host loses power | The same, or sooner: `close()` tells the Pico to stop at once |
| The beat Pico is unplugged or resets | No edges while it is away, so the board's latch clears and a running list is cut. Its own watchdog resets it if its loop hangs, and it starts silent. It comes back as a new USB device, and the port opened before is dead: the feeder closes that port and looks for the Pico again, at most once a second, by serial number (or by the port name) and with the same name check as at the start. Nothing is fed until it answers, and after that only under the same check-in rule. `open()` at the start of the next run opens the port anew too, so the program does not have to be restarted |
| The board powers up before the host program runs | The pin is low, so no edge reaches IN4 (the case §3a asks the host to avoid) |

The three times are `HostBeat`'s arguments: `stale_s`, `period_s` and `lease_ms`. `stale_s` must be longer than the
longest pause the supervisor's loop makes in a good build. `HostBeat` refuses a `stale_s` that is not a finite number of seconds, longer than
`period_s` and at most 10 s (`STALE_MAX_S`). With no upper limit the feeder never withholds, and the beat goes on
with the loop hung; at 10 s the latch clears under 11 s after a hang, with the other two times as they are. `HostBeat.stats()` keeps the longest gap between two
check-ins with the controller armed (`worst_checkin_gap_armed_s`), the longest of all (`worst_checkin_gap_s`) and
the longest between two feeds; the supervisor writes them into the build file with the controller's versions when
it disarms the controller, and logs them (`HOST_BEAT`). It also counts
the periods whose feed did not go out because of the port (`errors`) and the feeder's tries at opening it again and
the ones that found the Pico (`reopen_tries`, `reopened`). Read the armed
figure after a dry run before choosing a shorter `stale_s`. The other one reads 2.0 s on every complete run,
because the cooldown and the vent poll every 2 s after the controller is disarmed. On a real clock those two waits
will now and then let the lease run out, which shows as `expired` counts on the Pico and a blinking D61 with the
laser off.

## Setting it up

1. Any Pico or Pico 2 with MicroPython: `mpremote connect <port> cp main.py :main.py`, then unplug and replug it.
2. Wire GP15 (pin 20) to the board's J4-4 and GND (pin 18) to J4-5, as the board's bench kit does. Into J4-4's
   470 Ω and the opto's LED, 3.3 V drives about 4 mA. Never connect J4-4 to 24 V.
3. Find the Pico's USB serial number (`mpremote devs`, or `python -m serial.tools.list_ports -v`) and give it to
   the driver: `Xy2Scan(..., beat=HostBeat(serial_number="..."))`. The scan controller is a second USB serial
   device on the same host, and `/dev/ttyACM` numbers follow the order of plugging in, so open the beat by serial
   number. `open()` also asks the device for its name (`ft-beat 1 ...`) and stops the run if another device answers.
   A missing Pico, a port that doesn't open and a wrong device all end the run before the purge as the scan path's
   own fault (`RTC_ERROR`, with the reason in the message).

By hand, from any serial terminal: `?` reports, `F400` beats for 0.4 s (the Pico's LED is on while it beats), `S`
stops.

## What is tested, and what is not

Tested, on a simulated clock (`tests/test_host_beat.py`, 27 tests): the Pico program's logic (silent until fed,
50 Hz while leased, low when the lease runs out, the 1 s cap, noise on the line, an over-long line dropped whole, the
tick counter's wrap, the timer ending the lease while the loop is reading it); the feeder (feeds only while the loop
checks in, runs through a 1.5 s upload, stops within the times above, opens its port again after the Pico has
re-enumerated, feeds nothing to another device found on that port, installs no port after `stop()`, feeds nothing
after a new `start()` until the loop checks in again, refuses a `stale_s` out of its range; and its thread, for 0.3 s on the real clock); and the
whole chain in the supervisor on the simulated machine, on the Python fake and on the firmware's C core: a build
completes with P2 made by this chain, and a supervisor loop that hangs 0.3 s into a 4 s list has the list cut by
the board about 2.8 s later, with the fault naming the host beat. Also: a beat on IN4 that the program isn't
sending, a missing Pico and a wrong device each stop the run at the start. With PR 510's supervisor joined
(`tests/test_xy2_pr510.py`), the beat runs through a 200 s hold: the hold's loop polls once a second, against the
2 s limit.

Not tested, because it needs the parts:

- `main.py` on a real Pico: the timer, USB and the watchdog are not run by the tests. Check the wave on a scope
  (50 Hz, 0 and 3.3 V), then pull the USB cable and check that the pin goes low and stays low.
- That the wave outlives MicroPython's garbage collection. On the rp2 port a `Timer` that nothing refers to is
  cancelled when garbage is collected, and the LED and the `?` reply go on saying that it beats. `main()` keeps its
  timer in a name of its own and in the module's `_timer` for that reason, and no test here can run it. Keep the
  Pico fed for several minutes (a dry run, or a script that sends `F400` every 0.1 s) and send `?` every minute
  or so: `edges=` must have risen by about 50 for each second, every time. Then do the same across a `gc.collect()`. The program never returns to a prompt, so run a
  bench copy with `import gc` at the top and `gc.collect()` as the first line of the `while True:` loop: `edges=`
  must keep rising there too. (MicroPython also collects by itself when its heap fills. How often this loop makes
  it do that has not been measured, so the bench copy is the sure check.)
- The feeder opening its port again on real USB: the tests use a fake bus in place of pyserial. In a dry run, pull
  the beat Pico's cable, plug it back, and check that the wave returns without restarting the program
  (`reopened` in `HostBeat.stats()` goes up by one).
- The board's real window. The 162 to 333 ms is simulated. Measure it on the board (stop the beat, time D61).
- The host's real timing: the longest check-in gap over a long dry run on the Pi.

## What it needs from other documents

These are not changed here:

- **The wiring plan** (PR 506): wire 851's source is this Pico's GP15, and it needs a return: this Pico's ground
  to J4-5 (`0V_F`), run as a pair with wire 851. Without it the LED's 4 mA comes back through the scan board's own
  USB cable. The review's note says the plan already joins J4-5 and the board's 0 V at one terminal, so this is a
  second path between the same two grounds, not a new tie (PR 506's map was not read from this branch). Put both
  Picos on the same hub.
- **The bring-up kit** (PR 649): its second Pico beats at 20 Hz for as long as it has power. Label it for the
  bench only. If it is left on J4 in the machine, the program now refuses to start.
- **The purchase list**: one more Pico and a USB lead. With the scan board, the laser's adapter, the heater
  controllers' adapter, the stage and the piston controller, this is the sixth USB serial device on a Pi with four
  ports, so a hub as well (the review's S10).
- **The machine's start-up command**, when there is one, has to build `Xy2Scan` with `beat=`. No command builds a
  real machine on this controller yet.
