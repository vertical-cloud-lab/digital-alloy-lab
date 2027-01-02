# Emulator tests for the bring-up program (rp2040js)

These scripts run `pico/main.py` unmodified on the MicroPython build for the Raspberry Pi Pico (RP2040) inside
[rp2040js](https://github.com/wokwi/rp2040js) (Wokwi's open-source RP2040 emulator, MIT). They drive it from the
host over the emulated USB serial link, record every GPIO edge with its emulated time, and check the safety rules.

Every number here is **emulated (rp2040js, RP2040 MicroPython build at 125 MHz)**. The real board is a Pico 2
(RP2350 at 150 MHz), so the PIO clock dividers differ. 30 MHz is 150 MHz / 5 on the board, but 125 MHz / 4.1640625
here, because MicroPython truncates the fraction to 42/256. That is why SYNC and CLK below show 8 ns jitter and a
9993.75 ns frame instead of 10.000 us. The 30 kHz (WD_HB) and 1 MHz (GATE_REQ) clocks are 125 MHz / 4166.66 and / 125.

## Run

```bash
bash setup.sh                        # downloads into $EMU_DEPS (default /tmp/emu) and checks every sha256
python3 -I run_bringup_emu.py --main ../../pico/main.py      # about 25 s; writes results/bringup_emu_results.json
python3 -I run_bringup_emu.py --main ../../pico/main.py --only main_sequence ctrl_c
```

Edge CSVs (`t_ns,pin,level`, up to 150 MB) and transcripts go to `--csv-dir` (default `/tmp/emu/out/bringup`), not
here. For the crash and hang cases the driver writes a patched copy of `main.py` into that folder: it adds a `CRASH`
command (raises an exception) and a `HANG` command (`while True: pass`, feeding nothing). The repo file is only read.

Each scenario starts a fresh emulator, paused. The driver sends a line, then runs an exact amount of emulated time
(`run_for`), so the 0.5 s keepalive doesn't depend on how fast the host is.

## Results (emulated: rp2040js, RP2040 MicroPython build at 125 MHz)

| Check | Result |
|---|---|
| Boot banner | `bringup 2026-12-25.1 ready: all outputs off; waiting for HELLO` at 303.9 ms |
| Levels before HELLO | GP2 = 1, GP3 = 0, GP8 = 0, GP9 = 0 (and GP4-6 = 0, GP13 = 1, GP10/11/15 = 0, LED = 0). Before `safe_pins()` runs (302.7 ms after reset) every pin is an input with the chip's default pull-down, so GP2 reads 0 until then |
| HELLO | `OK HELLO bringup 2026-12-25.1 RP2040 125 MHz; all outputs off` |
| GP3 SYNC rising-edge period | mean 9993.75 ns (9992 or 10000 ns), n = 30018 over 300 ms; high 9494 ns, low 499.75 ns (one cell) |
| GP2 CLK | cell 499.69 ns (496/504), high 233.19 ns (7 SM cycles), low 266.50 ns (8 cycles) |
| GP9 WD_HB | high 999,999.4 ns (999,992 / 1,000,000); low 1.000 ms, and 1.06667 ms (32 cycles) at each lease boundary, every 4th period (38 in 300 ms) |
| GP8 GATE PULSE 2 | high 500,000 ns, low 500,000 ns, period 1,000,000 ns, exactly, n = 300 |
| Command to first edge | SYNC 1.88 ms after `FRAMES ON` was sent, WD_HB 1.18 ms after `HB ON`, GATE_REQ 2.47 ms after `GATE PULSE 2` |
| Lost keepalive | last `K` at 980.000 ms. GATE_REQ's last edge is at 1480.970 ms (a normal falling edge; no more pulses), WD_HB off at 1485.065, CLK/X/Y at 1485.093, SYNC at 1485.107 ms (505.1 ms after the last K). `EV STOP keepalive: nothing from the laptop for 500 ms; all outputs off` at 1485.341 ms. All of GP2-GP9 end at their off levels |
| `FOO` | `ERR unknown command 'FOO' (HELP lists them): all outputs off` at +4.64 ms; all outputs off within 4.43 ms of sending |
| `GATE HIGH 50` | GP8 high from 622.533 to 672.533 ms: exactly 50,000,000 ns, then `EV GATE DONE` |
| Ctrl-C (0x03) | `bringup stopped by Ctrl-C: all outputs off, watchdog off; REPL follows`, banner, `>>>`; all outputs off within 3.62 ms; no chip reset in the next 3 s at the REPL (the watchdog really is off) |
| USB unplug and re-plug | After HELLO, FRAMES ON, HB ON, K: `detach` at 710 ms (GPIO24/VBUS goes low, the bus suspends). The keepalive stop takes everything off 452.4-453.2 ms after the unplug (WD_HB at +452.45, CLK/X/Y at +453.15, SYNC at +453.18), all at their off levels before re-plug. The `EV STOP keepalive` line, printed while unplugged, is lost (only its last 6 bytes, `ts off`, arrive after re-plug). `attach` at 1510 ms: the Pico re-enumerates (configured at 1520.18 ms) and `STATUS` answers `OK STATUS session=0 frames=0 hb=0 gate=LOW PERMIT=0 ...`; no chip reset |
| Injected crash (copy) | `ERR crash: RuntimeError('injected crash',); all outputs off; restarting the Pico`; outputs off within 4.57 ms; `machine.reset()` at +204.9 ms; the chip reboots and prints the banner again |
| Injected hang (copy) | WD_HB's last edge 64.05 ms after `HANG` (8 leases x 4 periods x 2 ms; it stops low). SYNC keeps running: frames are free-running PIO. The RP2040 watchdog resets the chip at +1997.9 ms (2.000 s after the last feed), and it reboots to the banner |

Speed: the main sequence (1.98 s emulated, frames + heartbeat + gate running) took 2.6 s of wall time; the hang
case runs at 0.36x real time (a busy Python loop plus the frame PIO).

## What the harness adds to rp2040js 1.4.4

`run.mjs` is the runner (`node run.mjs --help`, and its header). On top of stock rp2040js it:

- **clocks the PIO from the emulated clock.** Stock rp2040js steps PIO in a `setTimeout` loop that isn't tied to
  emulated time and ignores clock dividers and `[delay]` cycles, so its edges come in bursts at one timestamp. Here
  each state machine runs on alarms at clk_sys / (INT + FRAC/256), with delays, wait stalls, enable, restart and
  clock-divider restart.
- **models FIFO joining** (`fifo_join`): rp2040js always has 4 + 4 entries, so WD_HB's 8 leases would block.
- **resets the chip on the watchdog**, keeping flash and the watchdog's reason register (so `reset_cause()` is
  `WDT_RESET`). It also works around an rp2040js bug: on expiry the watchdog's alarm re-fires at the same instant
  forever, which hangs the emulator.
- runs the CPU at the modeled clk_sys (stock: always 125 MHz), loops output levels back to inputs, and drives
  GPIO24 (VBUS sense) high while USB is attached.
- has its own USB CDC host: an unbounded queue, "host stops reading" (NAK), DTR drop, detach (bus suspend) and
  re-attach (bus reset and re-enumeration).
- clears `SIE_STATUS.SUSPENDED` when the firmware writes 1 to it. rp2040js doesn't, so after a detach the USB
  interrupt fires forever and the main loop starves (a 2 ms toggle loop made 1 toggle in 500 ms instead of 250).

## Limitations

- The firmware is the RP2040 build, not RP2350: dividers, clock speeds and register addresses differ (main.py
  handles the addresses itself). CPU timing is approximate: rp2040js counts instruction cycles but doesn't model XIP
  cache misses or flash wait states, so how long Python code takes in emulated time is only a rough guide.
- The filesystem is read-only: rp2040js doesn't emulate flash writes, so files written at run time are lost.
- Pins are ideal: no slew, drive strength or loads, and an undriven input holds its last level.
- DTR drop and host-stops-reading are in the runner and keep a simple toggle loop at full rate, but no scenario
  here uses them. Output printed while USB is unplugged is lost.

## Files

`run.mjs` (runner), `emu_client.py` (Python driver: serial, control, edges), `run_bringup_emu.py` (the scenarios),
`edges_summary.py` (CSV summary), `mklfs.py` (littlefs image with main.py), `extract_bootrom.py` and `setup.sh`.

Downloads, which `setup.sh` fetches into `$EMU_DEPS` and checks (none are in this folder):

| What | URL | sha256 |
|---|---|---|
| rp2040js 1.4.4 | https://registry.npmjs.org/rp2040js/-/rp2040js-1.4.4.tgz | `da6786cb2e84a9e8006d611d048f77dc0212b40807e62b5b2f2a861aa2f64b3f` |
| RP2040 B1 bootrom, from rp2040js `demo/bootrom.ts` at tag v1.4.4 (commit f51207d8) | https://github.com/wokwi/rp2040js | `99f8a1f8...ec62` (bootrom.ts), `90b31e10...44ae` (16 KB binary) |
| MicroPython v1.29.0, RPI_PICO | https://micropython.org/resources/firmware/RPI_PICO-20260824-v1.29.0.uf2 | `e1160e602e277d85920adb5fe741435edccba9ba6ecadc85fdab75252eeff4e9` |
| littlefs-python 0.19.2 (cp314, manylinux x86_64) | PyPI | `c56871fba5f2adc9894560948b7da444ab5377cc3dd524e834aa9308bbe24407` |
