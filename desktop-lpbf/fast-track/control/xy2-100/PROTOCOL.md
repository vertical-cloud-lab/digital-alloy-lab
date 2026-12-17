# The link between `ftctl` and the XY2-100 controller (protocol v1)

One spec for both ends: the firmware in [`firmware/`](firmware/) and the host driver
[`../ftctl/hw/xy2.py`](../ftctl/hw/xy2.py). The model is the RTC4's: the host loads a whole layer as a list, the
controller checks it, then runs it from its own memory on a 10 µs clock. Nothing is streamed while the laser is on, so
a USB hiccup can't starve the galvos mid-vector.

## 1. Transport

- **USB CDC-ACM** (the Pico 2's native USB, full speed), wired to the Pi 5. No Wi-Fi anywhere in this path.
  An optional W5500 Ethernet link carries the same packets over TCP port 5100.
- **Framing:** each packet is COBS-encoded and ends with one `0x00` byte.
- **Packet** (before COBS), little-endian:

  | field | type | notes |
  |---|---|---|
  | `type` | u8 | command or reply code (below) |
  | `seq` | u16 | host's sequence number; a reply carries the request's `seq` |
  | `len` | u16 | payload length in bytes (≤ 1024) |
  | payload | `len` bytes | |
  | `crc` | u32 | CRC-32 (ISO-HDLC, the one `zlib.crc32` computes) over `type` to the end of the payload |

  A packet with a bad CRC, a bad length or an unknown type is dropped and counted (`rx_errors` in STATUS); the
  host retries on timeout. Every request gets exactly one reply.
- **Resends are safe.** The host resends a request whose reply doesn't come, with a new `seq`, so every command must
  be safe to receive twice:
  - LIST_DATA rewrites the same records;
  - a repeated LIST_END or CORR_END, for a list or table already valid with the same count and CRC, gets ACK;
  - a repeated EXECUTE gets NAK `BUSY`, and the host then checks STATUS for its list running.
- **Heartbeat:** any valid packet from the host resets the host watchdog (§5). The host sends STATUS at 20 Hz
  whenever the controller is armed.

## 2. Commands (host → controller)

| code | name | payload | reply |
|---:|---|---|---|
| 0x01 | PING | none | PONG: `proto u16` (=1), `fw_version u32`, `build_id u32`, `uptime_ms u32` |
| 0x02 | CONFIG | §2.1 | ACK, or NAK `BAD_ARG` |
| 0x10 | LIST_BEGIN | `list u8` (1 or 2), `n_records u32` | ACK; the list is invalid until LIST_END |
| 0x11 | LIST_DATA | `list u8`, `first u32` (record index), records (12 bytes each, §3) | ACK, or NAK `BAD_ARG` (out of order or past `n_records`) |
| 0x12 | LIST_END | `list u8`, `n_records u32`, `crc32 u32` over all record bytes in order | ACK if count and CRC match (the list becomes valid), else NAK `LIST_CRC` |
| 0x13 | EXECUTE | `list u8` | ACK, or NAK `NOT_ARMED`, `LIST_INVALID`, `BUSY`, `FAULT` |
| 0x14 | STOP | none | ACK. Gate off and power code 0 within one frame, marker low, both lists invalidated, galvos hold position |
| 0x15 | GOTO | `x i16`, `y i16` | ACK (idle only, gate off; moves at the jump speed) |
| 0x16 | ARM | none | ACK, or NAK `INTERLOCK` (SAFETY_OK input low) or `FAULT` |
| 0x17 | DISARM | none | ACK (gate disabled in firmware; the stream keeps holding position) |
| 0x18 | RESET_FAULT | none | ACK (clears a latched fault if its cause is gone) |
| 0x19 | STATUS | none | STATUS (§4) |
| 0x1A | CORR_BEGIN | `n u16` (grid points a side, 65), `step_bits u16` | ACK |
| 0x1B | CORR_DATA | `first u32` (point index), `dx i16, dy i16` pairs | ACK |
| 0x1C | CORR_END | `crc32 u32` over the `dx, dy` bytes; `enable u8` | ACK if CRC matches, else NAK `CORR_CRC` |

Replies: 0x80 ACK (no payload), 0x81 NAK (`code u16`), 0x82 PONG, 0x83 STATUS.

NAK codes: 1 `BAD_ARG`, 2 `LIST_CRC`, 3 `LIST_INVALID`, 4 `NOT_ARMED`, 5 `BUSY`, 6 `INTERLOCK`, 7 `FAULT`,
8 `CORR_CRC`, 9 `TOO_LONG` (a list longer than the controller's memory).

### 2.1 CONFIG

| field | type | default | meaning |
|---|---|---:|---|
| `host_timeout_ms` | u16 | 250 | host watchdog (§5); 50-2000 |
| `offset_binary` | u8 | 1 | 1: XY2-100 word = position + 32768 (0x8000 at the field center); 0: two's complement. Confirm on the bench (§6) |
| `swap_xy`, `flip_x`, `flip_y` | u8 × 3 | 0 | the head's mounting, applied after the correction table |
| `status_mask` | u32 | 0 | bits of the 20-bit status frame that must be 1 for "head OK"; 0 = not checked (set on the bench). A frame of all ones or all zeros is never "head OK": that is a stuck line, and both the RS-422 receiver's fail-safe and the board's isolator (default high) read high with the head unplugged or unpowered |
| `gate_active_high` | u8 | 1 | must be 1; anything else gets NAK `BAD_ARG`. The polarity, if it ever needs changing, is a jumper on the board's laser side, after the hardware AND (§5): inverting GATE_REQ before the AND would turn the gate on whenever the firmware means off |
| `parity_data_only` | u8 | 0 | 0: even parity over bits 0-18 (the `001` header and the data; sigrok, Tuet, Laseroids, Mesa, OISK); 1: over the 16 data bits only (OPAL, klipper-laser, Luos). Set from the RTC4 capture (§6). Added after the first draft: a controller takes an 11-byte CONFIG (this field 0) or a 12-byte one |

## 3. List records (12 bytes: `op u8`, `flags u8`, `rsv u16`, `a i32`, `b i32`)

The list clock is 10 µs, one XY2-100 frame. Positions are signed 16-bit field bits (−32768..32767), the RTC4's
range; the controller applies the correction table (§3.1), then the mounting flags, then the XY2-100 encoding.

| op | name | a | b | what it does (as the RTC4's list command of the same name) |
|---:|---|---|---|---|
| 1 | JUMP_ABS | x | y | gate off; move at the jump speed; then hold for the jump delay |
| 2 | MARK_ABS | x | y | move at the mark speed with the gate on (laser delays below) |
| 3 | MOVE_ABS | x | y | move at the mark speed with the gate **off** (sky-writing run-in and run-out, built by the host) |
| 4 | JUMP_SPEED | bits per tick, Q16.16 | | |
| 5 | MARK_SPEED | bits per tick, Q16.16 | | |
| 6 | SCANNER_DELAYS | jump delay, ticks | mark delay \| polygon delay << 16, ticks | as `set_scanner_delays` |
| 7 | LASER_DELAYS | laser-on delay, 0.5 µs units (signed) | laser-off delay, 0.5 µs units (signed) | gate edges placed to 0.5 µs inside a frame |
| 8 | POWER | DAC code (0-4095, 12-bit) | | takes effect at the next frame |
| 9 | DIGITAL_OUT | bit 0: layer marker | | as `write_io_port_list` |
| 10 | WAIT | ticks | | hold position, gate off |
| 11 | NOP | | | |
| 12 | END | | | the list ends: gate off, power 0, marker low, hold position |

Timing rules (the RTC4's, so `scanprog.layer_time` predicts both):
- a move of length L bits at speed v bits/tick takes `ceil(L / v)` ticks, the last one landing exactly on the end
  point;
- after a JUMP_ABS, the jump delay; after the last MARK_ABS of a run (the next record is not MARK_ABS), the mark
  delay; at every vertex between two consecutive MARK_ABS, the polygon delay, with the gate on (as the RTC4);
- the gate goes on `laser_on_delay` after the first MARK_ABS of a run starts moving, and off `laser_off_delay`
  after the last one ends.

The host builds a variable jump delay (the RTC's `set_delay_mode`) as a JUMP_ABS followed by a WAIT, with the
jump delay in SCANNER_DELAYS set to 0. With sky-writing on, it brackets each run with MOVE_ABS run-in and run-out
moves along the first and last segments, sets the mark delay to 0, and sets both laser delays to the scanner's lag.

### 3.1 Field correction

A 65 × 65 grid of `(dx, dy)` corrections in bits, `step_bits` apart (1024 for the 16-bit field), bilinear between
grid points, applied to every 10 µs point (not only to vector ends, so long vectors come out straight). Point index
`j × n + i`, with `i` along X and `j` along Y; point `(i, j)` sits at `x = −32768 + i × step_bits`,
`y = −32768 + j × step_bits`. The corrected position is clamped to −32768..32767. Made on the
host from a marked grid ([`calibration.md`](calibration.md)) and loaded with CORR_BEGIN, CORR_DATA, CORR_END.

## 4. STATUS reply

| field | type | meaning |
|---|---|---|
| `flags` | u32 | bit 0 busy, 1 armed, 2 list 1 valid, 3 list 2 valid, 4 fault latched, 5 SAFETY_OK input, 6 gate enabled (hardware), 7 correction enabled, 8 head OK (by `status_mask`) |
| `fault` | u16 | 0 none, 1 HOST_TIMEOUT, 2 INTERLOCK, 3 UNDERRUN, 4 WATCHDOG_RESET, 5 HEAD_STATUS, 6 LIST_ERROR, 7 STOPPED |
| `list` | u8 | the list running (0 none) |
| `pos` | u32 | records done in the running list |
| `ticks` | u32 | frames since EXECUTE, frozen when the list ends (END, STOP or a fault): list time = 10 µs × ticks |
| `head_status` | u32 | the last 20-bit STATUS frame from the head, raw |
| `x`, `y` | i16 × 2 | the position commanded in the last frame (before correction) |
| `frames` | u32 | frames sent since boot (wraps) |
| `rx_errors`, `underruns` | u16 × 2 | dropped packets; producer underruns |

## 5. Safe states (what drops the gate, fastest first)

1. **Hardware, no firmware involved:** the gate output is `GATE_REQ AND WD_OK`. It crosses the isolator inverted
   (a NAND on the Pico side, an inverter on the laser side), so a Pico side that is unpowered, unplugged or in reset,
   whose isolator outputs default high, reads as gate off. `WD_OK` is a retriggerable one-shot
   fed by SYNC (it falls if XY2-100 frames stop for 30 µs) and by a heartbeat that core 1 toggles every 1 ms (it falls
   after 5 ms without one). A pull-down holds the gate off through a reset, a brown-out or an unprogrammed board.
2. **SAFETY_OK input low** (the G9SE's X1, read through an opto-isolator; the controller is never part of the safety
   chain): an interrupt stops the list, gate off and power 0 within one frame; fault INTERLOCK; ARM refused while low.
3. **Underrun:** the DMA chain is re-armed buffer by buffer; if the producer misses one, the PIO stalls, SYNC stops and
   (1) acts. Fault UNDERRUN.
4. **Host watchdog:** no valid packet for `host_timeout_ms` while armed or busy: stop, fault HOST_TIMEOUT.
5. **RP2350 watchdog:** 100 ms, fed by core 0 only while core 1's frame count advances; a reset comes back up
   disarmed with fault WATCHDOG_RESET.

A latched fault needs RESET_FAULT, then ARM.

## 6. Things to settle on the bench (guide beam only)

- `offset_binary`: a GOTO to (+1000, 0) then (−1000, 0) must move the spot by about ±2.7 mm, not jump to the field's
  edge.
- Which bits of the 20-bit STATUS frame are PowerOK, TempOK and the two PosAcks: watch `head_status` while the head's
  ±15 V supply comes up from 0 and while the head moves; then set `status_mask`.
- `gate_active_high` and the gate's threshold on the laser's MODULATION INPUT (`../README.md` §5).
- `parity_data_only` and `offset_binary` together, fastest: capture the RTC4's own frames for a jump to (+1000, 0)
  with the logic analyzer and compare them bit for bit with the controller's.
