# The link between `ftctl` and the XY2-100 controller (protocol v2)

This is the one spec for both ends of the link:
- the firmware in [`firmware/`](firmware/), on issue 551's scan controller board
  ([`../scan-controller/`](../scan-controller/README.md));
- the host driver [`../ftctl/hw/xy2.py`](../ftctl/hw/xy2.py), whose `FakeXy2Device` and `check_list` are the
  reference in Python.

The model is the RTC4's. The host loads a whole layer as a list. The controller checks the list, then runs it from its
own memory on a 10 µs clock. Nothing is streamed while the laser is on, so a USB hiccup can't starve the galvos
mid-vector.

**What v2 changes from v1** (issue 550's review, [`../custom-control/firmware-requirements.md`](../custom-control/firmware-requirements.md)):
- **The gate's polarity is fixed in hardware.** CONFIG has no `gate_active_high` field (FW-15). GP8 high always
  means gate on.
- **Lists are checked at LIST_END against a limits block in flash** (§2.2, §3.2). Out-of-limit lists are refused
  with a NAK, never clamped: speeds, powers, delays, points outside the bed's box, zero-length marks, slow runs and long
  gate-on times (FW-5, FW-6, FW-7, FW-14). The host can read the limits but can't write them. Only the SERVICE
  jumper allows a write (FW-8).
- **CONFIG, CORR_\* and LIMITS_WRITE are refused while armed or busy** (FW-15). A new CONFIG or limits block
  invalidates both lists. A new limits block also unloads the correction table (firmware 2.0.8): the table passed
  the old block's `corr_max`, so the host loads it again and CORR_END checks it against the new block.
- **MARK_RAMP** marks a vector while ramping the power along it, in one record.
- **The DAC is the board's 16-bit DAC8551.** POWER codes are 0-65535. v1 used 12-bit codes.
- **The board's gate permit** (O₂ AND host heartbeat AND dwell timer, [`spec.md` §3a](../scan-controller/design/spec.md))
  is read on GP0 and GP20. A permit drop stops the list and latches fault PERMIT, recording which permit dropped. ARM
  and EXECUTE are refused while the permit latch is open.
- **A REPORT reply says what ran** (FW-12). PONG and STATUS carry the limits hash (FW-8, FW-13).

## 1. Transport

- **USB CDC-ACM** (the Pico 2's native USB, full speed), wired to the Pi 5. No Wi-Fi anywhere in this path. An
  optional W5500 Ethernet link carries the same packets over TCP port 5100.
- **The USB device has no reset interface.** It has no vendor reset interface and no 1200-baud "touch" reset, so the
  host can't reboot the RP2350 into its bootloader and reflash it. A new image (with new default limits) needs a
  person at the board's BOOTSEL button (FW-8).
- **Framing:** each packet is COBS-encoded and ends with one `0x00` byte.
- **Packet** (before COBS), little-endian:

  | field | type | notes |
  |---|---|---|
  | `type` | u8 | command or reply code (below) |
  | `seq` | u16 | the host's sequence number; a reply carries the request's `seq` |
  | `len` | u16 | payload length in bytes (≤ 1024) |
  | payload | `len` bytes | |
  | `crc` | u32 | CRC-32 (ISO-HDLC, the one `zlib.crc32` computes) over `type` to the end of the payload |

  A packet with a bad CRC, a bad length or an unknown type is dropped and counted (`rx_errors` in STATUS). The host
  retries on timeout. Every request gets exactly one reply.
- **Resends are safe, except EXECUTE's.** The host resends a request whose reply doesn't come, with a new `seq`, so
  every command but one is safe to receive twice:
  - LIST_DATA rewrites the same records;
  - a repeated LIST_END or CORR_END, for a list or table already valid with the same count and CRC, gets ACK;
  - a repeated LIMITS_WRITE carries a stale `writes` count and gets NAK `BAD_ARG`; the host then reads the block back;
  - a repeated EXECUTE gets NAK `BUSY` while its list still runs, but once a short list has ended it runs the list
    again. So the host sends EXECUTE one try at a time. When no reply comes it asks before it sends another: STATUS
    (is its list running?), then REPORT (does the report name its list, by number and CRC?). Either one means the
    first EXECUTE was taken. For that to hold, the host does not load a list under a number whose report already
    names that list (the same layer run before): with nothing running it loads it under the other number, and
    while a list runs the report is that list's, which has the other number.
- **Heartbeat:** any valid packet from the host resets the host watchdog (§5). The host sends STATUS at 20 Hz
  whenever the controller is armed, from a thread of its own. The board's own host permit (P2, IN4) is a separate
  wire, so it doesn't share this link's failure modes: a spare Pico on USB makes its edges at 50 Hz, on a lease
  that `ftctl/hw/beat.py` renews only while the supervisor's loop is checking in ([`host-beat/`](host-beat/README.md)).
  The STATUS thread runs for as long as the host process does; the IN4 beat stops under 3 s after the supervisor's
  loop does, which is the case P2 is for.

## 2. Commands (host → controller)

| code | name | payload | reply |
|---:|---|---|---|
| 0x01 | PING | none | PONG: `proto u16` (=2), `fw_version u32`, `build_id u32`, `uptime_ms u32`, `limits_hash u32`, `limits_writes u32`, `limits_state u8` (0 the flash block, 1 no valid block: built-in defaults, ARM refused) |
| 0x02 | CONFIG | §2.1 | ACK; NAK `BAD_ARG`, `ARMED`, or `LIMIT` (rule `BED`) |
| 0x10 | LIST_BEGIN | `list u8` (1 or 2), `n_records u32` | ACK; NAK `BAD_ARG`, `TOO_LONG`, `BUSY` (that list is running). The list is invalid until LIST_END |
| 0x11 | LIST_DATA | `list u8`, `first u32` (record index), records (12 bytes each, §3) | ACK, or NAK `BAD_ARG` (out of order or past `n_records`) |
| 0x12 | LIST_END | `list u8`, `n_records u32`, `crc32 u32` over all record bytes in order | ACK if count and CRC match **and** every check in §3.2 passes (the list becomes valid); NAK `LIST_CRC`; NAK `LIMIT` with the rule and record index |
| 0x13 | EXECUTE | `list u8` | ACK; NAK `NOT_ARMED`, `LIST_INVALID`, `BUSY`, `FAULT`, `PERMIT`, `INTERLOCK` |
| 0x14 | STOP | none | ACK. Gate off and power code 0 within one frame, marker low, both lists invalidated, galvos hold position; fault STOPPED |
| 0x15 | GOTO | `x i16`, `y i16` | ACK (idle only, gate off: one step to the point, and the head's own servo sets the slew); NAK `BUSY`; NAK `LIMIT` (rule `BOX`) outside the active bed's box |
| 0x16 | ARM | none | ACK; NAK `INTERLOCK` (SAFETY_OK low), `FAULT`, `PERMIT` (permit latch open), `HEAD` (the head fails the status mask), `LIMITS` (no valid limits block), `HW` (the hardware watchdog chain or the laser side's power is down) |
| 0x17 | DISARM | none | ACK (gate request held off in firmware; the stream keeps holding position); NAK `BUSY` while a list runs (STOP it: a list isn't run dark) |
| 0x18 | RESET_FAULT | none | ACK (clears a latched fault if its cause is gone); NAK `INTERLOCK` or `PERMIT` while that cause remains |
| 0x19 | STATUS | none | STATUS (§4) |
| 0x1A | CORR_BEGIN | `n u16` (grid points a side, 65), `step_bits u16` | ACK; NAK `BAD_ARG`, `ARMED` |
| 0x1B | CORR_DATA | `first u32` (point index), `dx i16, dy i16` pairs | ACK; NAK `BAD_ARG`, `ARMED` |
| 0x1C | CORR_END | `crc32 u32` over the `dx, dy` bytes; `enable u8` | ACK if CRC matches and every entry is within `corr_max`; NAK `CORR_CRC`, `LIMIT` (rule `CORR`, index = grid point), `ARMED` |
| 0x1D | LIMITS_READ | none | LIMITS: the 128-byte block in use (§2.2) |
| 0x1E | LIMITS_WRITE | the new 128-byte block | ACK: written to flash, read back, in effect, both lists invalidated, and the correction table unloaded and disabled (firmware 2.0.8; before it, a table loaded under the old block stayed in force, and a repeated CORR_END for it got ACK, whatever the new `corr_max`). The host loads the table again, and CORR_END checks it against the new block. NAK `SERVICE` (the SERVICE jumper isn't fitted), `ARMED`, `BAD_ARG` (size, magic, version, CRC, a stale `writes` count or an inconsistent value) |
| 0x1F | REPORT | none | REPORT (§4.1): what the last list did |

Replies: 0x80 ACK (no payload), 0x81 NAK (`code u16`, `rule u16`, `index u32`; `rule` and `index` are 0 except for
`LIMIT`), 0x82 PONG, 0x83 STATUS, 0x84 LIMITS, 0x85 REPORT.

NAK codes: 1 `BAD_ARG`, 2 `LIST_CRC`, 3 `LIST_INVALID`, 4 `NOT_ARMED`, 5 `BUSY`, 6 `INTERLOCK`, 7 `FAULT`,
8 `CORR_CRC`, 9 `TOO_LONG`, 10 `LIMIT`, 11 `ARMED` (a setting that moves or inverts the beam, refused while armed or
busy), 12 `SERVICE`, 13 `PERMIT`, 14 `HEAD`, 15 `LIMITS`, 16 `HW`.

### 2.1 CONFIG (13 bytes; refused while armed or busy; invalidates both lists)

| field | type | default | meaning |
|---|---|---:|---|
| `proto` | u8 | 2 | must be 2. A v1 CONFIG (11 or 12 bytes) gets NAK `BAD_ARG` |
| `host_timeout_ms` | u16 | 250 | host watchdog (§5); 50-2000 |
| `offset_binary` | u8 | 1 | 1: XY2-100 word = position + 32768 (0x8000 at the field center); 0: two's complement. Confirm on the bench (§6) |
| `swap_xy`, `flip_x`, `flip_y` | u8 × 3 | 0 | the head's mounting, applied after the correction table |
| `status_mask` | u32 | 0 | bits of the 20-bit status frame that must be 1 for "head OK", on top of the fixed bits below. The limits block's `status_mask_min` is ORed in, so once the bench has set it, a mask of 0 from the host doesn't turn the check off (FW-9). The driver sends PowerOK and TempOK, both copies, unless it is given another mask |
| `parity_data_only` | u8 | 0 | 0: even parity over bits 0-18 (the `001` header and the data; sigrok, Tuet, Laseroids, Mesa, OISK); 1: over the 16 data bits only (OPAL, klipper-laser, Luos). Set from the RTC4 capture (§6) |
| `bed` | u8 | 0 | which of the limits block's beds (its box and its longest gate-on time) the lists and GOTO are checked against. NAK `LIMIT` (rule `BED`) if the block doesn't define it |

**"Head OK" always needs a head's frame, whatever the masks are** (firmware 2.0.2; `xy2_head_frame_ok()`). The STATUS
frame is 20 bits: by the makers' documents, three control bits, a 16-bit status word sent MSB first and a parity
slot, so bit n of the word is bit n + 1 of the frame as the PIO delivers it. That offset is the limits block's
`status_shift`. In the word, bit 9 and its copy, bit 1, always read 0; bit 8 and its copy, bit 0, always read 1; and
bits 15-8 repeat bits 7-0 (SCANLAB's RTC4 manual p. 82 and RTC5 manual p. 266; a healthy head reads `0xFDFD`). The
firmware requires those four fixed bits and the two equal bytes before it looks at any mask. With the head
unplugged or unpowered this board's STATUS line reads all ones (the RS-422 receiver's fail-safe bias, and the HEAD
isolator's default), and a shorted line reads all zeros; neither has the fixed bits, so ARM gets NAK `HEAD` and a
running list stops with HEAD_STATUS within the 1 ms poll, with no mask set at all. The control code and the parity
slot are not checked: only Novanta's manual gives them. If the lab's head turns out to frame its word differently,
ARM stays refused until `status_shift` says where the word is (§6).

**The poll acts on one frame, and the frames are counted** (firmware 2.0.4). The 1 ms poll looks at the last frame
received, about one in a hundred, and a single frame that fails the check stops the list and disarms the
controller. How often a frame from this head fails is not known. So core 1 hands every frame it reads to
`xy2_head_rx()`, which counts it and counts it again if it fails the check the poll makes (the fixed bits and the
masks). STATUS reports both counts and the last frame that failed (§4). If the count rises on the bench with a
healthy head, the poll should wait for more than one bad frame before it stops a list (the system review's F23
proposes three polls running); that rule is not in the firmware yet, because it depends on this measurement.

There is no gate-polarity field. GATE_OUT is active high by the board's parts (`spec.md` §3a), so "gate off" on
the wire never depends on a setting.

### 2.2 The limits block (128 bytes, in flash)

The limits live in the last 4 KiB sector of the Pico 2's flash. They are read at boot, and reported by hash in PONG,
STATUS and REPORT. LIMITS_READ returns them. LIMITS_WRITE replaces them only when all of these hold:
- the SERVICE jumper JP1 is fitted (GP1 reads low);
- the controller is disarmed and idle;
- the block is well formed;
- its `writes` field is the stored count plus one.

The firmware writes the sector, reads it back and compares it, then uses the new block. The host logs the old and new
hashes. Without a valid block in flash (a new board, or a bad CRC), the firmware runs on the built-in defaults
(`firmware/limits_default.h`, generated from `xy2.default_limits()`). It reports `limits_state` 1 and refuses ARM
with NAK `LIMITS`.

| offset | field | type | meaning |
|---:|---|---|---|
| 0 | `magic` | u32 | `0x4D4C5958` ("XYLM") |
| 4 | `version` | u16 | 1 |
| 6 | `size` | u16 | 128 |
| 8 | `writes` | u32 | how many times the block has been written |
| 12 | `power_max` | u16 | the power ceiling, a DAC code (FW-6). An analog clamp after the DAC backs it |
| 14 | `mark_len_min` | u16 | the shortest mark, bits; at least 1, so a zero-length mark is always refused (FW-5) |
| 16 | `speed_floor` | u32 | bits per tick, Q16.16: MARK_SPEED's floor, and the floor on each run's travel over its gate-on time (FW-5) |
| 20 | `on_delay_min` | i16 | the most negative laser-on delay, 0.5 µs (FW-14) |
| 22 | `off_minus_on_max` | i16 | the longest laser-off delay minus laser-on delay, 0.5 µs (FW-14). With `on_delay_max` it gives the latest laser-off delay a list can set, `on_delay_max + off_minus_on_max`, which is at most 5000 (2.5 ms; firmware 2.0.7, below) |
| 24 | `poly_delay_max` | u16 | ticks (FW-14) |
| 26 | `mark_delay_max` | u16 | ticks (FW-14) |
| 28 | `corr_max` | u16 | the largest correction entry, bits, either axis (FW-7) |
| 30 | `on_delay_max` | i16 | the largest laser-on delay, 0.5 µs (FW-14). Without it, both laser delays shifted late by the same amount pass every other rule and light the laser in the mark delay after the run |
| 32 | `status_mask_min` | u32 | head-status bits that must be 1 whatever CONFIG says (FW-9); 0 until the bench sets it |
| 36 | `n_beds` | u8 | 1-4 |
| 37 | `status_shift` | u8 | where bit 0 of the head's status word sits in the 20-bit STATUS frame (§2.1): 1 by the makers' documents, 0-4. Confirmed on the bench (§6) |
| 38 | (reserved) | 2 × u8 | 0 |
| 40 | `bed[4]` | 4 × 20 bytes | each `x_min i16, x_max i16, y_min i16, y_max i16` (the bed's box in field bits, before correction; FW-7), `gate_on_max u32` (the longest time the gate may stay on without a break, ticks: rule 13, §3.2; FW-8's "longest gate-on time per bed"), `name` 8 bytes (ASCII, zero-padded) |
| 120 | `board_gate_max` | u32 | the installed board's own gate-on time limit (its dwell timer, permit P3), in ticks, from 1 to 100,000 (1 s; the ceiling is firmware 2.0.5's): measured with JP2 as fitted, or 7530 (75.3 ms, the shortest it could be with JP2 open; simulated) until it is. The Pico can't read JP2, so this number stands for it. Every bed's `gate_on_max` must be below it (rule 18, §3.2; firmware 2.0.3) |
| 124 | `crc` | u32 | CRC-32 over bytes 0-123: **the limits hash** |

Well formed means:
- `magic`, `version` and `size` are as above, and the CRC matches;
- `1 ≤ n_beds ≤ 4`, and each defined bed has `x_min < x_max`, `y_min < y_max` and `gate_on_max > 0`;
- `mark_len_min ≥ 1`, `speed_floor ≥ 1`, `power_max ≥ 1`;
- `−2500 ≤ on_delay_min ≤ 0 ≤ off_minus_on_max`, and `on_delay_min ≤ on_delay_max ≤ 2500` (±1.25 ms: the executor's
  lookahead and frame ring, §3.3).
- `on_delay_max + off_minus_on_max ≤ 5000` (2.5 ms, 250 frames; firmware 2.0.7). The sum is the latest laser-off
  delay a list can set under the block. The executor reads a record at most 255 frames ahead of the frame it sends,
  and its ring holds 512 frames, so a laser-off edge no more than 256 frames after its run is inside the ring before
  the next run's edge is placed (§3.3); 5000 is the round figure under that. Before 2.0.7 a block could allow up to
  35,267 (17.6 ms). With 6000 or more, a list of runs a frame long passed LIST_END and was then ended by the
  executor with fault LIST_ERROR, because more gate edges were waiting beyond the ring than it holds. A block over
  the ceiling is not well formed for 2.0.7: write it again. The default block has 2000.
- `status_shift ≤ 4` (a 16-bit word in a 20-bit frame);
- `1 ≤ board_gate_max ≤ 100000` (1 s). A block written before this field existed has 0 here and is not well formed:
  write it again. The ceiling is from firmware 2.0.5: the board's timer runs from 75 ms to 575 ms over both JP2
  settings and its parts' tolerances (simulated), and a number far above that (43,000,000, from 430 ms typed as
  430 seconds) would leave rule 18 nothing to refuse.

`xy2.default_limits(board_dwell_s=...)` makes the block for a board whose time limit was measured: each bed gets what its programs need (67.77 ms for the round beds and S2, 300 ms for the T3 bars), and never more than 0.9 of the board's time (0.9 is an estimate for the timer's drift, not a measured figure). With no time given it is made for 75.3 ms, so the T3 bed's 292.7 ms contours are refused (`GATE_LONG`) until the board has JP2 fitted, its time measured that way, and the block written from it. A board that measures under 325 ms with JP2 fitted is too short for those contours with a tenth in hand, and they stay refused. `board_dwell_s` is typed by hand and is in seconds: `default_limits` and `gate_limit_ticks` raise `ValueError` for a value that is not a real number from 0.05 to 1.0 (430, 75.3 and `True` are refused), so a slip of units can't put `board_gate_max` out of rule 18's reach.

## 3. List records (12 bytes: `op u8`, `flags u8`, `rsv u16`, `a i32`, `b i32`)

The list clock is 10 µs, one XY2-100 frame. Positions are signed 16-bit field bits (−32768..32767), the RTC4's
range. The controller applies the correction table (§3.1), then the mounting flags, then the XY2-100 encoding.

| op | name | a | b | what it does (as the RTC4's list command of the same name) |
|---:|---|---|---|---|
| 1 | JUMP_ABS | x | y | gate off; move at the jump speed; then hold for the jump delay |
| 2 | MARK_ABS | x | y | move at the mark speed with the gate on (laser delays below) |
| 3 | MOVE_ABS | x | y | move at the mark speed with the gate **off** (sky-writing run-in and run-out, built by the host) |
| 4 | JUMP_SPEED | bits per tick, Q16.16 | | |
| 5 | MARK_SPEED | bits per tick, Q16.16 | | |
| 6 | SCANNER_DELAYS | jump delay, ticks | mark delay \| polygon delay << 16, ticks | as `set_scanner_delays` |
| 7 | LASER_DELAYS | laser-on delay, 0.5 µs units (signed) | laser-off delay, 0.5 µs units (signed) | gate edges placed to 0.5 µs inside a frame |
| 8 | POWER | DAC code (0-65535) | | takes effect at the next frame |
| 9 | DIGITAL_OUT | bit 0: layer marker | | as `write_io_port_list` |
| 10 | WAIT | ticks | | hold position, gate off |
| 11 | NOP | | | |
| 12 | END | | | the list ends: gate off, power 0, marker low, hold position |
| 13 | MARK_RAMP | `x \| y << 16` (two i16) | `p0 \| p1 << 16` (two u16 DAC codes) | a MARK_ABS whose power goes from `p0` to `p1` along the vector, one step a frame; the power stays at `p1` after it. One record per ramped vector |

**Timing rules** (the RTC4's, so `scanprog.layer_time` predicts both):
- **Moves:** a move of length L bits at speed v bits/tick takes n = `ceil(L / v − 1e-9)` ticks. L is
  `sqrt(dx² + dy²)` in IEEE double, and v = `a / 65536`, so C and Python get the same n. Frame j of the move
  (j = 1..n) commands `p0 + round_half_up((p1 − p0) × j / n)` on each axis, in integers, and the last frame lands
  exactly on the end point.
- **Holds:**
  - after a JUMP_ABS, the jump delay;
  - after the last mark of a run, the mark delay;
  - at every vertex between two consecutive marks, the polygon delay, with the gate on (as the RTC4).

  A run is a maximal sequence of consecutive MARK_ABS and MARK_RAMP records; any other record ends it.
- **The gate** is on in the 0.5 µs cells h = 20k + c (frame k, cell c = 0..19) with `on_h ≤ h < off_h`, where
  `on_h = 20 × (the tick the run starts moving) + laser_on_delay`, and
  `off_h = 20 × (the tick its last mark ends) + laser_off_delay`. Runs whose windows overlap are ORed. Nothing is
  gated outside the list's own frames.
- **Power** is per frame, in the same frame as the position and the gate (FW-11). A POWER record takes effect at the
  next frame. Frame j of a MARK_RAMP gets `p0 + round_half_up((p1 − p0) × j / n)`.

A list runs from wherever the mirrors are when it starts, so its first move must be a JUMP_ABS or a MOVE_ABS: a
mark before either is refused (rule `FIRST_MARK`, §3.2). The gate must also stay off until that first move has
ended its motion: a gate window that opens before then (a negative laser-on delay, with less jump delay or WAIT
after the first move than the delay reaches back) is refused under the same rule. The host's lists make a jump
their first move, and the default block allows no negative laser-on delay.

The host builds a variable jump delay (the RTC's `set_delay_mode`) as a JUMP_ABS followed by a WAIT, with the
jump delay in SCANNER_DELAYS set to 0. With sky-writing on, it brackets each run with MOVE_ABS run-in and run-out
moves along the first and last segments, sets the mark delay to 0, and sets both laser delays to the scanner's lag.

### 3.1 Field correction

The correction table:
- is a 65 × 65 grid of `(dx, dy)` corrections in bits, `step_bits` apart (1024 for the 16-bit field; any power of two
  with `(n − 1) × step_bits = 65536` and n ≤ 65);
- is bilinear between grid points, in integers: `d = floor((Σ T × wx × wy + step²/2) / step²)`;
- applies to every 10 µs point, not only to vector ends, so long vectors come out straight.

Point index `j × n + i`, with `i` along X and `j` along Y; point `(i, j)` sits at `x = −32768 + i × step_bits`,
`y = −32768 + j × step_bits`. CORR_END refuses a table with any `|dx|` or `|dy|` over `corr_max` (NAK `LIMIT`, rule
`CORR`), so a bad table can't carry a checked point far out of the box. The corrected position is then clamped to
−32768..32767. Made on the host from a marked grid ([`calibration.md`](calibration.md)) and loaded with CORR_BEGIN,
CORR_DATA, CORR_END.

### 3.2 The checks at LIST_END (refuse, never clamp)

LIST_END first checks the count and the CRC. It then walks the records once, in order, with the same state and
timing as §3, and stops at the first failure. Each failure gets NAK `LIMIT`, with the rule below and the record's
index (for a run's rules, the index of the run's last mark). The list stays invalid, and the gate never rises for it.

The walk starts every list at (0, 0), and the executor starts it where the mirrors are. So the list's first
JUMP_ABS or MOVE_ABS has the walk's length and time, not the run's: its `ARG` check, whether it takes a frame for
`STALL`, and the list's total time. Its speed must be set whatever length the walk gives it (`NO_SPEED`): walked
from (0, 0) to (0, 0) it has no length, and run from where the mirrors are it would step them there in no frames.
Rule 19 keeps every mark behind such a record, and the frames it is out by shift every gate window alike, so the
marks' and the runs' rules are decided on the list's own lengths and times.

The way from where the mirrors are to that first record's target is the one part of a list the walk does not see.
It need not be inside the active bed's box: the mirrors can be at the power-on point (0, 0), at a GOTO point, where
a stopped list left them, or at a point of another bed that CONFIG has since replaced. Rule 19 therefore also
refuses a gate window that opens before the first JUMP_ABS or MOVE_ABS has ended its motion (firmware 2.0.7). The
end of that motion and every window shift together with where the list starts, so the answer is the same from any
start. From the end of that motion on, every point a list commands is inside the box (rule 3, and a move's frames
lie between its two ends), so every gate-on frame of a list that passes commands a point inside the box. That is
the point before the correction table (§3.1) and CONFIG's mounting: an enabled table moves it by up to `corr_max`
bits on each axis, and the mounting's swap and flips then make the words on the wire.

| rule | name | refused |
|---:|---|---|
| 1 | `OP` | an unknown op |
| 2 | `NO_END` | an END before the last record, or a last record that isn't END (index n − 1; an empty list, index 0) |
| 3 | `BOX` | a JUMP_ABS, MARK_ABS, MOVE_ABS or MARK_RAMP point outside the active bed's box (the same for GOTO) |
| 4 | `NO_SPEED` | a JUMP_SPEED ≤ 0, or a move of non-zero length with its speed unset, or the list's first JUMP_ABS or MOVE_ABS with its speed unset, whatever its length (firmware 2.0.6) |
| 5 | `SPEED_FLOOR` | a MARK_SPEED under `speed_floor` |
| 6 | `MARK_SHORT` | a MARK_ABS or MARK_RAMP shorter than `mark_len_min` (L² < `mark_len_min`²; zero length included) |
| 7 | `RUN_SLOW` | a run whose travel over its gate-on time is under the floor: `travel × 20 × 65536 < speed_floor × (off_h − on_h)`, in double, travel summed in record order |
| 8 | `POWER` | a POWER code, or either end of a MARK_RAMP, over `power_max` |
| 9 | `ON_DELAY` | a laser-on delay under `on_delay_min` or over `on_delay_max`, or a laser-off delay under `on_delay_min` |
| 10 | `OFF_DELAY` | a laser-off delay minus laser-on delay over `off_minus_on_max` |
| 11 | `POLY_DELAY` | a polygon delay over `poly_delay_max` |
| 12 | `MARK_DELAY` | a mark delay over `mark_delay_max` |
| 13 | `GATE_LONG` | a gate-on stretch longer than the bed's `gate_on_max` (more than `20 × gate_on_max` cells). The stretch is the gate as the executor sends it (§3: windows are ORed), not one run. A run's window `[on_h, off_h)` starts a new stretch if it opens after the cell where the last stretch ends (`on_h` > the largest `off_h` in it: the gate is off for a cell or more); otherwise it joins that stretch, which then runs from the smallest `on_h` to the largest `off_h` in it. So runs with no mark delay between them, or with a laser-off delay longer than the gap to the next run, count as one stretch, whatever records (POWER, NOP, WAIT, delays, speeds) lie between them. The walk keeps the last stretch only, so a window that opens at or before the end of the stretch before the last one is refused under this rule too (it takes a laser-on delay stepped down between two runs by more than the time between their starts, so runs that start within `(on_delay_max − on_delay_min) / 20` frames of each other: 50 frames, 0.5 ms, with the default block). Windows are not clipped to the list's own frames here as they are when sent, so at the list's end the walk can count up to a laser-off delay more than is sent (from firmware 2.0.7 rule 19 leaves no window open before the list's first frame). For a list that passes, REPORT's `gate_longest` is at most `20 × gate_on_max`, wherever the mirrors are when the list starts: a mark whose length the walk cannot know is refused under rule 19 (firmware 2.0.6; before it, a mark that was a list's first move was not covered). Firmware 2.0.5; before it the rule held each run's own window (`off_h − on_h > 20 × gate_on_max`), and runs whose windows joined could hold the gate on for longer than `gate_on_max` and than `board_gate_max` |
| 14 | `CORR` | (CORR_END) a correction entry over `corr_max`; index = grid point |
| 15 | `BED` | (CONFIG) a bed the limits block doesn't define |
| 16 | `ARG` | a field out of range: a POWER code outside 0-65535, a negative WAIT or jump delay, DIGITAL_OUT bits other than bit 0, a move longer than 2³¹ ticks |
| 17 | `STALL` | more than 256 records in a row that take no frames (index: the 257th). The executor reads at most 24 records a frame (§3.3), so a long run of them would starve the frames. The rule bounds such records in a row only, not their share of a list: a list with a long enough stretch of more than 24 records a frame, after its first 256 frames, passes LIST_END, and the executor ends it with fault UNDERRUN, gate off (§3.3). No rule refuses such a list yet |
| 18 | `GATE_BOARD` | any list, when the active bed's `gate_on_max` is not below the limits block's `board_gate_max`: the board's own timer would cut a gate this bed's limit allows, in the middle of a layer. Index = the bed |
| 19 | `FIRST_MARK` | a mark before the list's first jump or move, or a gate window that opens before that first jump or move has ended. **The mark:** a MARK_ABS or MARK_RAMP that comes before the list's first JUMP_ABS or MOVE_ABS (index = that mark). The walk starts every list at (0, 0), and the executor starts it where the mirrors are: after a GOTO, or where a stopped list left them. Until a JUMP_ABS or MOVE_ABS has fixed the position, the walk does not know how long a mark is, so `MARK_SHORT`, `RUN_SLOW` and `GATE_LONG` would be decided for a mark the list does not make. After one, the position is that record's target, and every later mark's length is the list's own. Order: checked after the mark's `BOX` and before its other rules (`NO_SPEED`, `MARK_SHORT`, `POWER` for a ramp, `ARG`) and its run's, so none of them is decided on a length taken from (0, 0). The driver's lists always make a jump their first move. Firmware 2.0.6; before it, on the d40 bed with the default block, a list whose first move was a mark to (`x_max` − 100, the bed's middle `y`) at 2.013 bits a tick passed as 67.73 ms from (0, 0), and held the gate on for 79.22 ms when run after a GOTO to (`x_min` + 100, the same `y`). **The window:** a run whose gate window `[on_h, off_h)` has `on_h < 20 × t1`, where `t1` is the tick at which the list's first JUMP_ABS or MOVE_ABS ends its motion (index = the run's last mark; a run with no gate-on time has no check). It takes a negative laser-on delay that reaches back past the jump delay and any WAIT after that first move: during the move the mirrors are on the way from wherever the list found them, which need not be inside the bed's box. A window that opens in the hold after the move (`on_h ≥ 20 × t1`), with the mirrors at its target, passes. Order: at the run's last mark, before `RUN_SLOW` and `GATE_LONG`. Firmware 2.0.7; before it, with a block whose `on_delay_min` is −2500, a list of a JUMP_ABS to (0, `y_min` + 5) on the d40 bed and a mark with a laser-on delay of −2500 passed, and run from the power-on point (0, 0), which is outside that bed's box, it sent 124 frames with the gate on outside the box. The default block's `on_delay_min` is 0, so no list it accepts was affected |

`GATE_BOARD` is checked first, before any record. The checks then run in this order within a record: `OP`,
`NO_END`, then the record's own rules in the table's order, except that a mark's `FIRST_MARK` comes straight after
its `BOX`. A run's window is checked at its last mark, after that mark's own rules: `FIRST_MARK` (a window that
opens before the list's first move has ended), then `RUN_SLOW`, then `GATE_LONG`. `STALL` for a record is checked
just before the next record's `OP`.

A run with no gate-on time (`off_h ≤ on_h`) is never lit and has no run check.

### 3.3 How the firmware runs a list (`firmware/core/xy2_core.c`)

- **Two stages on core 1.** A generator reads records and makes frames (position, power, marker) into a ring of
  512 frames, up to 256 ahead of the frame being sent. It reads at most 24 records and makes at most 3 frames each
  frame period. The output takes the oldest frame, adds its gate and sends it.
- **The gate as edges.** A run's window `[on_h, off_h)` adds +1 at cell `on_h` and −1 at `off_h` in the ring (a short
  list holds an edge beyond the ring: 8 places, and the limits block's ceiling on the laser-off delay, §2.2, keeps
  it to one edge at a time for a list that passed LIST_END); the output sums them cell by cell, so overlapping windows are ORed and a window
  with `off_h ≤ on_h` is nothing, as in §3. A frame goes out only once the generator is `1 + ceil(−on_delay_min / 20)`
  frames past it, so a negative laser-on delay can still open the gate before its run.
- **The start.** After EXECUTE the generator fills the ring while idle frames go out (about 0.3 ms). The list's
  frame 0 follows, and `ticks` counts from it.
- **Exact arithmetic.** Positions and ramp powers step by an integer DDA, `p0 + floor((2 d j + n) / 2n)` with no
  division a frame. `n` is the IEEE double expression of §3, built with `-ffp-contract=off`. At boot the firmware
  checks its double arithmetic against ten values computed in Python, and refuses ARM (NAK `HW`) if any differs.
- **If the generator falls behind,** the list stops with fault UNDERRUN, gate off. A list that passed LIST_END can
  do this. `STALL` (rule 17) bounds the records that take no time only in a row (256), not their share of a list.
  The generator fills its lead before the first frame goes out, whatever the records, so a list's first 256 frames
  do not count. After them, a stretch with more than 24 records a frame falls behind by the excess, and a stretch
  long enough uses the lead up. The list's average does not decide it. Measured on the core built for the host:
  60 NOPs and a WAIT 1, 250 times (15258 records), runs to its end when the list starts with it, and after a
  WAIT 300 it ends with fault UNDERRUN at frame 465 of 550. Also after a WAIT 300: 256 NOPs and a WAIT 1, 40 times,
  is cut at frame 326 of 340; 40 NOPs and a WAIT 1 runs to its end 250 times, and 390 times is cut at frame 660 of
  690. The Pico build was not measured. The Python model has no lead to use up and ran all of these to their end.
  No rule refuses such a list yet.
- **The platform** (`firmware/pico/main.c`): core 1 packs the frames into blocks of 16 (160 µs), up to four ahead,
  and a DMA interrupt hands each to two PIO state machines as the last one ends: the XY2-100 frames (5 words a frame)
  and the DAC8551 with the AUX1 marker (1 word a frame, written at the frame's SYNC edge, 3.33 µs into it in
  simulation). The timing figures here come from the PIO simulation (`tests/test_xy2_pio.py`), not from measurement.

## 4. STATUS reply

| field | type | meaning |
|---|---|---|
| `flags` | u32 | bit 0 busy, 1 armed, 2 list 1 valid, 3 list 2 valid, 4 fault latched, 5 SAFETY_OK (IN3), 6 gate enabled (armed, no fault, SAFETY_OK, PERMIT and HW_ARM), 7 correction enabled, 8 head OK (the frame is a head's, §2.1, and every bit the masks require reads 1), 9 PERMIT (GP0, the permit latch), 10 HOST_OK (GP20, permit P2), 11 O2_OK (IN1), 12 VALVE_OPEN (IN2), 13 SERVICE (JP1 fitted), 14 LASER_PG (GP12), 15 HW_ARM (GP14: SYNC_OK AND HB_OK), 16 limits valid (a good block from flash) |
| `fault` | u16 | 0 none, 1 HOST_TIMEOUT, 2 INTERLOCK, 3 UNDERRUN, 4 WATCHDOG_RESET, 5 HEAD_STATUS, 6 LIST_ERROR, 7 STOPPED, 8 PERMIT, 9 HW |
| `list` | u8 | the list running (0 none) |
| `pos` | u32 | records done in the running list |
| `ticks` | u32 | frames since EXECUTE, frozen when the list ends (END, STOP or a fault): list time = 10 µs × ticks |
| `head_status` | u32 | the last 20-bit STATUS frame from the head, raw |
| `x`, `y` | i16 × 2 | the position commanded in the last frame (before correction) |
| `frames` | u32 | frames sent since boot (wraps) |
| `rx_errors`, `underruns` | u16 × 2 | dropped packets; producer underruns |
| `limits_hash` | u32 | the limits block's CRC-32 in use |
| `permit_drop` | u8 | at the last PERMIT fault, what was missing: bit 0 O₂ (IN1), bit 1 sample valve (IN2), bit 2 host (GP20), bit 3 the latch open with P1 and P2 both true (the dwell timer, or RESET not pressed) |
| `head_frames` | u32 | STATUS frames read from the head since boot (wraps; firmware 2.0.4, as the two below). No more than `frames`: the PIO drops a frame when its receive FIFO is full |
| `head_bad_frames` | u32 | the ones among them that failed the head check (§2.1: the fixed bits and the masks), armed or not (wraps). Take differences of both counts |
| `head_bad_raw` | u32 | the last frame that failed it, raw; `0xFFFFFFFF` if none has since boot |

The reply is 48 bytes from firmware 2.0.4 and was 36 before. A host reads the first 36 as before, and the driver
reports the three new fields as `None` when they are absent.

### 4.1 REPORT reply (FW-12: what ran)

| field | type | meaning |
|---|---|---|
| `list` | u8 | the list (0: none has run since boot) |
| `list_crc` | u32 | its CRC-32, as loaded |
| `bed` | u8 | the bed whose limits it was checked against |
| `end` | u8 | 0 still running, 1 END, 2 STOP, 3 a fault |
| `fault` | u16 | the fault that ended it (0 otherwise) |
| `ticks` | u32 | frames sent |
| `gate_frames` | u32 | frames with the gate on in any cell |
| `gate_cells` | u32 | 0.5 µs cells with the gate on |
| `gate_longest` | u32 | the longest unbroken gate-on stretch, 0.5 µs cells |
| `power_max` | u16 | the highest DAC code sent in any frame of the list |
| `underruns` | u16 | producer underruns during the list |
| `permit_drop` | u8 | as STATUS, if a PERMIT fault ended it |
| `records` | u32 | records done |
| `limits_hash` | u32 | the limits block it ran under |

The host stores REPORT, PONG's versions and the limits hash with each layer in the build file (FW-12, FW-13).

## 5. Safe states (what drops the gate, fastest first)

1. **Hardware, no firmware involved** (board `spec.md` §3, §3a):
   - **The watchdogs:** GATE_DRV = GATE_REQ AND SYNC_OK AND HB_OK. SYNC_OK is a one-shot fed by SYNC, which falls if
     XY2-100 frames stop for 30 µs. HB_OK is a one-shot fed by the firmware's 1 ms heartbeat on GP9, which falls
     after about 5 ms without one.
   - **The permit:** GATE_FINAL = GATE_DRV AND the dwell window AND the permit latch (O₂ and valve, host heartbeat).
   - **The output:** the gate optocoupler's LED is lit only for "gate on", so a logic side that is unpowered, in
     reset or hung leaves the gate output low. Pull-downs hold GP8 and GP9 low through a reset.
2. **SAFETY_OK input low** (IN3: the G9SE's auxiliary output through an optocoupler; the controller is never part of
   the safety chain). At the next 1 ms poll it stops the list and forces the gate off, the DAC reaches 0 within about
   50 µs, and fault INTERLOCK latches. ARM is refused while it is low.
3. **The permit latch opens** (GP0 low while armed): the list stops and fault PERMIT latches, with `permit_drop`
   saying which permit. The hardware has already dropped the gate; the firmware stops so the layer isn't
   "scanned" dark. ARM and EXECUTE are refused until a person presses RESET on the board and every permit holds.
4. **Hardware watchdog chain or laser power down** (GP14 or GP12 low while armed): stop, fault HW.
5. **Underrun:** the DMA is handed one block of frames at a time (§3.3). If core 1 has no block ready when one ends,
   the DMA stops, the PIO program drops GATE_REQ within a 0.5 µs cell and stalls with SYNC low, and (1) acts in
   30 µs. A gap inside a list ends it with fault UNDERRUN, and the block made before the gap is thrown away, never
   sent late. EXECUTE lets the gate through only after the blocks queued before the last gate-off have gone out.
6. **Host watchdog:** no valid packet for `host_timeout_ms` while armed or busy: stop, fault HOST_TIMEOUT.
7. **RP2350 watchdog:** 100 ms, fed by core 0 only while core 1's frame count advances. A reset comes back up
   disarmed with fault WATCHDOG_RESET.

A latched fault needs RESET_FAULT, then ARM.

## 6. Things to settle on the bench (guide beam only)

- `offset_binary`: a GOTO to (+1000, 0) then (−1000, 0) must move the spot by about ±2.7 mm, not jump to the field's
  edge.
- The STATUS frame, before anything else, because ARM is refused until it fits (§2.1): with the head powered and
  still, read `head_status` and check that it is `0x7FBFA` or `0x7FBFB` (the word `0xFDFD` one bit up from the
  frame's last bit). If the word sits elsewhere, set `status_shift` in the limits block; if no place gives the fixed
  bits and two equal bytes, this head's frame isn't the documented one, and the rule in `xy2_head_frame_ok()` has to
  be rewritten for it before the controller can arm. Unplug J2, then switch the head's ±15 V off: both must read
  all ones and NAK `HEAD`. The PIO samples STATUS 100 ns after each rising CLK edge; if the cable and transceivers'
  round trip puts the head's bit later, move the `in` into the low phase (`firmware/pico/xy2_100.pio`).
- How often a status frame fails (§2.1): with the head powered, read `head_frames` and `head_bad_frames`, let the
  controller run for ten minutes with the steppers and the valves working as in a build, and read them again. The
  difference in `head_bad_frames` should be zero. If it is not, `head_bad_raw` shows the last frame that failed
  (the driver's `controller()["head_last_bad"]` says what was wrong with it), and a build will stop each time the
  1 ms poll meets such a frame: about one stop for every hundred failed frames if they come singly, more if they
  come in runs. That is the number that decides whether the poll needs to wait for several bad frames in a row.
- Which bits of the status word are PowerOK, TempOK and the two PosAcks (the driver's `status_bits`: 7, 6, 4 and 3,
  from the RTC manuals; Novanta's table swaps the two PosAcks): watch `head_status` while the head's ±15 V supply
  comes up from 0 and while the head moves. Then write PowerOK and TempOK into `status_mask_min` with the SERVICE
  jumper, so the check can't be turned off from the host.
- `parity_data_only` and `offset_binary` together, fastest: capture the RTC4's own frames for a jump to (+1000, 0)
  with the logic analyzer and compare them bit for bit with the controller's.
- The DAC's full scale: the board's 0-10 V output reads about 9.970 V at code 65535 (simulated). Calibrate code to
  volts with a meter, then volts to watts with the power meter. The DAC updates 3.33 µs into each frame (simulated):
  scope the analog output against the gate and fold the offset into the laser delays if it matters.
- The board's own gate-on time limit, with JP2 as it will be used (open for the round beds, fitted for the T3
  bars), and again whenever JP2 changes or the Pico moves to another board: time GATE_FINAL on a scope while the
  gate is held on past the limit (the board's bring-up step 8; guide beam only). Make the limits block from that
  time with `xy2.default_limits(board_dwell_s=...)`, so that every bed's `gate_on_max` is under it (§2.2).
- The limits: set `power_max`, the delay bounds and each bed's box from the delay test pattern and the beds'
  drawings, then write them with the SERVICE jumper fitted, and record the hash.
