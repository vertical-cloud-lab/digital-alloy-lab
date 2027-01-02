# Scan controller rev A: bring-up program (issue 551)

**The answer.** Two small programs run [`CHECKLIST.md`](CHECKLIST.md)'s powered steps on the five rev A boards, with
no laser connected:

- [`pico/main.py`](pico/main.py) runs on the board's own Pico 2 (A1). It makes the three signals section C needs:
  XY2-100 frames (SYNC at 100 kHz), the firmware heartbeat WD_HB, and the laser request GATE_REQ (low, 1 kHz pulses
  or held high). It starts and stops each one on command.
- [`bringup.py`](bringup.py) runs on a laptop plugged into the Pico's USB. It walks the person through steps 1-11:
  what to connect, what to press, what a pass looks like. The person judges each step; the program never marks one
  passed by itself. It records pass or fail, the 24 V current and the step 8 time in `results/board-<N>.csv`.

The host beat (20 Hz into J4-4) and the three permit switches stay separate from the board's Pico, since they test
paths that must not depend on it. **The host beat needs a second Pico** running [`pico/host_beat.py`](pico/host_beat.py),
or a signal generator.

Both programs are Python: MicroPython on the Pico, ordinary Python on the laptop. The timing comes from the RP2350's
PIO state machines, which are hardware, so the signals keep their timing however slow the Python is
([Timing](#timing-why-micropython-is-enough)). None of this has run on a board yet: the boards haven't arrived. What
was tested without one, and what still needs one, is [below](#tests-without-the-board).

## Load the programs (once per Pico)

On the laptop: Python 3.9 or later, then `pip install mpremote pyserial`.

**The board's Pico (A1), with the 24 V off:**
1. Hold the Pico's BOOTSEL button (the white button on the Pico) and plug its USB cable into the laptop. Let go. A
   drive called `RP2350` appears. (A Pico 2 that has never been programmed shows the drive without the button.)
2. Download MicroPython for the Pico 2, the `RPI_PICO2` build, v1.24 or later, from
   <https://micropython.org/download/RPI_PICO2/>, and copy the `.uf2` file onto that drive. The Pico restarts.
3. From this folder: `mpremote cp pico/main.py :main.py` and then `mpremote reset`.
4. Check: `mpremote` (or Thonny's shell) shows `bringup 2026-12-25.1 ready: all outputs off; waiting for HELLO`.
   Leave it with Ctrl-] (mpremote) or close Thonny before running `bringup.py`: only one program can hold the port.

With only the USB connected, the Pico runs and powers the board's 3.3 V logic. The isolated HEAD and LASER sides
stay off. That is expected and harmless.

**The second Pico (host beat), any Pico or Pico 2:** the same steps with its own MicroPython build, then
`mpremote cp pico/host_beat.py :main.py`. Wire its GP15 (pin 20) to J4-4 and its GND (pin 18) to J4-5, and power it
from any USB port. Its BOOTSEL button steps through BEAT, HELD HIGH and HELD LOW (the LED blinks, is on, is off).

## Run it

```
python bringup.py              # finds the Pico on USB (or: --port COM5, /dev/ttyACM0, /dev/cu.usbmodem...)
python bringup.py --dry-run    # rehearse every step with no board
```

It asks for the board number (write 1-5 on each board first) and your initials, shows the setup, and asks you to
confirm that no laser is connected. Step 1 runs with the Pico held in BOOTSEL and its USB unplugged; the program then
tells you when to plug it in. At each step you answer `p` (pass), `f` (fail), `r` (run the step again), `s` (skip) or
`q` (quit). Ctrl-C stops it at any time and turns everything off. Commit `results/board-<N>.csv` when you're done.

The board prints only part numbers, so [`board_map.png`](board_map.png) and [`board_map_zoom.png`](board_map_zoom.png)
show where each test point, LED, button, connector pin and inspected joint is, read from the routed board by
[`board_map.py`](board_map.py).

## When a step fails

The program records the fail and goes on to the other steps; the board never drives a laser until it is repaired and
has passed A, B and C again. The single faults each step finds, from [`FAULTS.md`](../sim/spice/FAULTS.md) (simulated
unless marked E):

| Step | What you see | Joints to suspect |
|---|---|---|
| 1 | D5 lit, about 25 mA more at 24 V (E) | U57 4-5 (GATE_FINAL to +3V3). Replace U57: about 143 mA flowed into its output (S) |
| 1 | D62 lit | U56 4-5, U57 5-6 |
| 2 | D60 or D61 dark | U50 or U51 unpowered (an open VCC or GND pin, E) |
| 3 | CH1 not at 0 V | U20 5-6, U27 4-5 (E) |
| 3 | D6 dark or flickering | U10 or U12 7-8, R10, R38, C14, C52; opens of U10 or U12 pins 6 and 7 |
| 4 | CH1 triggers | U57 4-5; Pico pins 11-12 (the gate pulses with WD_HB) |
| 4 | D62 dark | U53, U55 or U56 unpowered, among others (E) |
| 6 | CH1 keeps pulsing | U50 1-2, 2-3, 4-5; Pico pins 28-29, 31-32; U41 or U42 3-4; U55 4-5; U56 4-5; opens of U50 pins 1, 2, 4, U55 pins 1, 4, U56 pin 6, U57 pin 6, R51, R52 |
| 7 | CH1 keeps pulsing | U51 6-7, C60; opens of U55 pin 3, U51 pin 7, R60 |
| 8 | CH1 stays high past 134 ms | C61, the C61-C71 gap, U52 6-7; opens of U52 pins 5 and 7, R61 |
| 8, 8b | D62 stays on after CH1 drops, or CH1 pulses again without RESET | C63, U54 2-3 (the dwell fault never clears the permit) |
| 9 | CH1 doesn't fall | U11 4-5, U10 6-7, U12 6-7 (a watchdog bypassed) |
| 10 | CH1 triggers | U13 1-2, an open U13 pin 1, Pico pins 10-11 (only this step shows them) |
| 11 | D6 stays on | ARM held high: U11 4-5 (E) |

A bridge that sat powered through a test may have overstressed the parts on both sides of it: replace them rather than
only reflowing the joint.

## Pins

From the schematic netlist ([`../kicad/out/scan-controller.net`](../kicad/out/scan-controller.net), re-exported from
the schematic with kicad-cli 9.0.8 on 2026-12-25: identical, 164 nets) and [`../design/spec.md`](../design/spec.md)
§2-3. "Off" is the level the program holds when the output is stopped, and at power-up.

| GPIO (A1 pad) | Net | Test point | Goes to | What the program does | Off |
|---|---|---|---|---|---|
| GP2 (4) | XY_CLK | TP10 CLK | U31 → RS-422 | PIO0 SM0: 2 MHz clock, high 7 cycles and low 8 at 30 MHz | high (PR 556's idle) |
| GP3 (5) | XY_SYNC | TP11 SYNC | U31; **U10 B** (frame watchdog, rising edge) | PIO0 SM0: high for cells 0-18, low for cell 19: one rising edge every 10 µs | low, no edges |
| GP4 (6), GP5 (7) | XY_X, XY_Y | TP12, TP13 | U31 | PIO0 SM0: PR 556's frame for the field center (0x8000) on both axes | low |
| GP6 (9) | XY_Z | none | U32 (Z driver U37 not fitted) | held low | low |
| GP8 (11) | GATE_REQ | TP16 GREQ | **U13** (GATE_DRV = GATE_REQ AND ARM); R8 100 k to GND | PIO1 SM5: bounded jobs only; **active high**, fixed in hardware | low |
| GP9 (12) | WD_HB | TP14 HB | **U12 B** (heartbeat watchdog, rising edge); R9 100 k to GND | PIO1 SM4: 1 ms high, 1 ms low, on leases the Python loop tops up | low, no edges |
| GP10, GP11, GP13 (14, 15, 17) | DAC_SCLK, DAC_MOSI, DAC_CS | none | U23 → DAC8551 | held idle; the DAC is never written, so it stays at its power-on 0 V | low, low, high |
| GP15 (20) | AUX1_RAW | J7-1 | J7 | held low | low |
| GP0, GP1, GP7, GP12, GP14, GP20, GP22, GP26-28 | PERMIT_RB, SERVICE, XY_STATUS, LASER_PG, ARM, HOST_RB, IN1-IN4 | TP15 ARM | read-backs | read only, no pull, shown in `STATUS` for information; never driven (GP14 has no series resistor: spec.md §7) | input |
| GP16-19, GP21 | ETH_* | none | J6 (W5500 header, not fitted) | not touched | input |

The pads of GP2-GP6 are checked for the chip's reset drive, 4 mA and slow slew (spec.md §3a: at 12 mA fast they
overshoot U31's input), and set to it if anything had changed them.

## The commands (laptop → Pico, one line each)

| Command | What happens |
|---|---|
| `HELLO` | opens a session: everything off, the keepalive watch starts, the RP2350's watchdog is armed (2 s) |
| `K` | keepalive; no reply. `bringup.py` sends one every 0.1 s |
| `FRAMES ON` / `FRAMES OFF` | XY2-100 frames |
| `HB ON` / `HB OFF` | WD_HB |
| `GATE LOW` | ends any gate job at once |
| `GATE PULSE <s>` | GATE_REQ at 1 kHz, 500 µs high, for 1-120 s |
| `GATE HIGH <ms>` | GATE_REQ high once, for 1-1000 ms |
| `TEST STOPFRAMES` / `TEST STOPHB` | step 9: GATE_REQ high for 60 ms, and the frames (or WD_HB) stop 20 ms in, before the 75 ms T_max can end the gate |
| `STATUS` | the outputs' states and the read-backs (allowed before HELLO) |
| `STOP` | everything off |
| `BYE` | everything off, session closed |

## What stops the outputs

| Event | What the Pico does | How fast | Tested |
|---|---|---|---|
| Power-up, reset | every output at its off level before anything else; GATE_REQ is the first pin set | first lines of the program | fake pins; emulator (off levels before `HELLO`) |
| Any command before `HELLO` | refuses it, everything stays off | immediately | fake pins |
| An unknown or malformed command, a value out of range, a non-printing byte, a line over 48 characters | `ERR ...: all outputs off` | immediately (emulated: 4.4 ms after `FOO` was sent) | fake pins (17 bad commands); emulator |
| Lost USB: no line for 0.5 s (cable out, laptop asleep, `bringup.py` killed) | everything off, session closed; nothing restarts without a new `HELLO` | 0.5 s, plus up to one pass of the loop (emulated: 505 ms after the last keepalive) | fake pins; emulator (keepalive stopped; USB unplugged and re-plugged) |
| A gate job runs out | the PIO leaves GATE_REQ low by itself; the loop then takes the pin back | at the job's end (emulated: `GATE HIGH 50` was high for 50.000 ms) | pioemu, fake pins, emulator |
| An exception in the program | everything off, `ERR crash`, then the Pico restarts | emulated: off within 4.6 ms, restart 205 ms later | emulator (injected into a copy) |
| The program hangs | WD_HB stops when its leases run out, so the board's heartbeat watchdog drops ARM; the PIO ends any gate job; the RP2350's watchdog resets the chip | ≤ 72 ms (WD_HB; emulated: 64 ms), then 3.3-6.1 ms (board, simulated); 2 s (reset; emulated: 2.000 s). The frames keep running until the reset (a free-running state machine), so it is the heartbeat watchdog that drops ARM | pioemu, emulator (injected into a copy) |
| Ctrl-C (Thonny's Stop, mpremote) | everything off, watchdog off, REPL | emulated: off within 3.6 ms; no watchdog reset in the next 3 s | emulator |

Every stop takes each pin back from its state machine to a plain GPIO at its off level, so a stopped output can't be
moved by whatever its state machine was doing. GATE_REQ goes high only on a `GATE` or `TEST` command, and only as a
counted PIO job: at most 1000 ms high, or 1 kHz pulses for at most 120 s. Nothing else in the program sets it.

## Timing: why MicroPython is enough

The Pico's signals come from three PIO programs. Each state machine runs from an integer divider of the Pico 2's
150 MHz clock, so its timing doesn't depend on Python at all (calculated from MicroPython's own divider formula and
simulated cycle by cycle in pioemu, [`tests/test_pio_timing.py`](tests/test_pio_timing.py)):

| Signal | Simulated | Needs (CHECKLIST.md, spec.md) |
|---|---|---|
| SYNC | one rising edge every 300 cycles at 30 MHz = **10.000 µs (100.000 kHz)**; high 285 cycles, low 15 | 100 kHz; U10's window is ~30 µs |
| CLK | high 7, low 8 cycles: **2.000 MHz** | 2 MHz |
| X, Y | decode to PR 556's center frame on CLK's falling edge, steady from 6 cycles (200 ns) before each edge to 8 after | a valid frame |
| WD_HB | **1.000 ms high, 1.000 ms low**; 2.067 ms between rising edges once every 8 ms, where one lease ends and the next starts | a rising edge every 2 ms; U12's window is 3.3-6.1 ms |
| GATE_REQ, pulses | **500 µs high, 500 µs low (1.000 kHz)**, exactly N pulses, then low | 1 kHz |
| GATE_REQ, held | **exactly the commanded time** (60 000 and 500 000 cycles checked), then low | step 8: 500 ms; step 9: 60 ms |

Python only starts and stops the state machines and keeps WD_HB's FIFO full. The steps need that to happen within
milliseconds, not microseconds: step 9's stop lands 20-22 ms after the command, and the scope measures from the last
SYNC or HB edge, not from the command. The WD_HB FIFO holds 64 ms of heartbeat, so a pause in Python (a garbage
collection, a slow USB write) shorter than that changes nothing on the board.

## PR 556's frame code: what is reused

PR 556's `xy2_100.pio` doesn't fit as it is, for two reasons:
- **It needs a DMA feed of five words a frame** (500 000 words a second) from core 1, which MicroPython can't supply
  from Python.
- **It carries GATE_REQ in the frame and drops it when the stream stops.** Step 9 needs the opposite: GATE_REQ held
  high while the frames stop, so that only the frame watchdog (U10) can end the gate. With PR 556's program, a
  watchdog bypass (a U11 pins 4-5 or U10 pins 6-7 bridge, `../sim/spice/FAULTS.md`) would pass step 9.

**What is reused:** its frame format (`xy2_frame`: 0, 0, 1, D15-D0, even parity over the first 19 bits; SYNC high for
19 cells and low for the last), its cell timing (15 cycles a 0.5 µs cell at 30 MHz, CLK high for 7 from the data
change, the head sampling on the falling edge), its offset-binary center (0x8000), its idle levels (CLK high, SYNC and
data low) and its pins. The bring-up program holds one frame in the state machine's X and Y registers and repeats it,
so it needs no feed, and GATE_REQ has its own state machine.

## Tests without the board

From this folder: `pip install pytest rp2040-pio-emulator pyserial`, then `python -m pytest -q tests/` (43 pass). The emulator run needs Node.js and its own downloads: [`tests/emu/README.md`](tests/emu/README.md).

| Test | What it shows | Result |
|---|---|---|
| [`tests/test_pio_timing.py`](tests/test_pio_timing.py) | the three PIO programs, assembled by MicroPython's own assembler (v1.24.1, [`sim/mp_rp2_asm.py`](sim/mp_rp2_asm.py)), run cycle by cycle in pioemu 0.88.0 | 6 pass: the numbers in the Timing table (simulated) |
| [`tests/test_pico_logic.py`](tests/test_pico_logic.py) | `main.py`'s own command handler and outputs on fake pins ([`sim/fakepico.py`](sim/fakepico.py)): every stop condition above, the bounds, the words each state machine gets | 32 pass |
| [`tests/test_dry_run.py`](tests/test_dry_run.py) | `bringup.py --dry-run` driven through all of steps 1-11 by scripted answers; a fail, a quit and a walk-away; section C's step numbers match the program's | 5 pass |
| [`tests/emu/`](tests/emu/) | `main.py`, unmodified, on MicroPython's RP2040 build in [rp2040js](https://github.com/wokwi/rp2040js), with a harness that clocks the PIO from emulated time; every edge recorded with its emulated time | 7 scenarios, all as expected ([results](tests/emu/README.md#results-emulated-rp2040js-rp2040-micropython-build-at-125-mhz)): see below |

**The emulator run** (emulated: rp2040js 1.4.4, MicroPython v1.29.0's RP2040 build at 125 MHz; the board's RP2350 at
150 MHz has exact dividers where the RP2040 has fractional ones):

| Check | Emulated |
|---|---|
| Before `HELLO` | GATE_REQ, WD_HB, SYNC and data low, CLK high |
| SYNC | a rising edge every 9.994 µs (9.992 or 10.000 µs: 125 MHz / 4.164; 10.000 µs at 150 MHz / 5) |
| CLK | 2.00 MHz, high 7 and low 8 state-machine cycles |
| WD_HB | 1.000 ms high, 1.000 ms low; 1.067 ms low at each lease boundary |
| GATE_REQ, `GATE PULSE 2` | 500.000 µs high, 500.000 µs low, 1.000 kHz exactly; `GATE HIGH 50`: 50.000 ms |
| Lost keepalive; USB unplugged | everything off 505 ms after the last keepalive; 453 ms after the unplug, and still off after re-plugging (`session=0`) |
| `FOO`; Ctrl-C | everything off within 4.4 ms; within 3.6 ms, with the watchdog off (no reset in the next 3 s) |
| Injected crash; injected hang | off within 4.6 ms, then a restart; WD_HB stops after 64 ms and the watchdog resets the chip after 2.000 s |

## What still needs the real board

- **The step results themselves.** Everything above checks the programs, not a board.
- **USB enumeration and the port search** on the lab's laptops (Windows, macOS, Linux).
- **The RP2350's own behavior**: MicroPython's `RPI_PICO2` build, the 150 MHz clock (the program reports it in
  `HELLO`), the watchdog reset, and what the pads do across a reset.
- **Real edges on the scope:** CLK, SYNC, WD_HB and GATE_REQ at TP10, TP11, TP14 and TP16, through the board's
  RC loads.
- **The second Pico's host beat into J4-4**: about 4 mA at 3.3 V into the 470 Ω input (estimate).
