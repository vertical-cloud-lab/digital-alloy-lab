# FT-1 scan controller board: design spec (issue 551)

This is the circuit the simulations, the KiCad files and the enclosure are built from. It follows the board spec in
issue 549's follow-ups (07:42 UTC, 2026-12-17). Every value here is a **design choice** or a **data-sheet value**; the
simulations in `../sim/` check them. Part numbers are JLCPCB/LCSC parts read live from JLC's parts API on 2026-12-17
(`../kicad/jlc_parts.json`).

## Blocks and isolation domains

The board has four ground domains. Only the isolators, the optocouplers and the isolated DC-DC modules cross between
them. No copper crosses a barrier.

| Domain | Ground | Supply | What is on it |
|---|---|---|---|
| LOGIC | `GND` (= the 24 V return = the Pi's ground through USB) | 24 V → `+5V` buck → Pico 2's own 3.3 V (`+3V3`) | Pico 2, the 24 V entry, the buck, the watchdogs, the gate-permit section (§3a), the LED drivers of the optos, status LEDs, AUX header, W5500 header |
| HEAD | `GND_H` (floating; referenced to the head through its RS-422 receivers) | B0505S-1WR3 isolated 5 V (`+5V_H`) → AMS1117-3.3 (`+3V3_H`) | 5 × SP3485 fitted (4 drivers, 1 receiver; the Z driver's footprint is left empty), ESD, the DB-25 |
| LASER | `GND_L` (the laser's analog/signal common) | B0512S-1WR3 isolated 12 V (`+12V_L`) → 78L05 (`+5V_L`) | DAC8551 + REF3025, OPA197 (0-10 V), analog clamp FET, 2 × 6N137 output side, UCC27517 gate driver, laser terminal block |
| FIELD | `0V_F` (the cabinet's 24 V return, at the terminal) | none: the input signals drive the opto LEDs | 4 × EL357N LED side, input resistors, LEDs, the status terminal block (O₂ relay, sample valve, SAFETY_OK, host heartbeat) |

## 1. 24 V entry (LOGIC)

| Ref | Part | Value / rating | Why |
|---|---|---|---|
| J1 | KF2EDGR-5.08-2P (C441204) | 2-pin pluggable, 5.08 mm | 24 V in, 0 V |
| F1 | Littelfuse 0466001.NRHF (C151135) | 1 A fast, 63 V, 1206 | wiring fault; opens if the TVS shorts |
| D1 | SS210 (C14996) | 100 V, 2 A Schottky, series | reverse polarity: blocks −24 V (drops ~0.45 V at 0.3 A) |
| D2 | SMBJ58A (C135085) | standoff 58 V, breakdown 64.4-71.2 V, clamp 93.6 V at 6.4 A | surges; does **not** conduct during a 58 V clamped load dump. Unidirectional: the cathode (pad 1, the band) is on +24V |
| C1 | 33 µF 100 V electrolytic (C45162, RVT2A330M1010) | ESR ~0.3-1 Ω | bulk; its ESR damps the hot-plug ring |
| C2, C3 | 2.2 µF 100 V X7R 1210 (C55151) | | buck input |
| U1 | TI LM5164DDAR (C477928) | 6-100 V in, 1 A, COT buck | survives 100 V; above the TVS clamp |
| L1 | Sunlord SWPA6045S330MT (C83451) | 33 µH, ~1.1 A | |
| R1/R2 | 31.6 k / 10.0 k | FB → 5.0 V (LM5164 VREF 1.2 V: 1.2 × (1 + 31.6/10) = 4.99 V) | |
| R3 | RON 31.6 kΩ 1 % (C25967), from pin 4 to GND | F_SW = 5 V × 2500 / 31.6 kΩ = 396 kHz (data sheet eq. 1); on-time 0.53 µs at 24 V; the type-3 network gives 23-32 mV of ripple at FB from 12.4 V to 30 V (data sheet asks ≥ 20 mV typical, ≥ 12 mV at minimum VIN) | the data sheet puts the RON resistor to GND (pin maximum 5.5 V). The first layout had 100 kΩ from +24 V, which would have put 24 V on the pin (found by the pinout review) |
| R4/R5 | EN/UVLO divider 100 k / 13.7 k | on at 12.4 V, off at 11.6 V (EN thresholds 1.5 V rising, 1.4 V falling, data sheet) | a sagging 24 V turns it off cleanly |
| C4, C5 | 22 µF 16 V X5R 1206 ×2 | | 5 V output |
| D3 | B5819W (C8598) | | `+5V` → Pico VSYS (OR-ed with USB VBUS inside the Pico) |

Load on `+5V` (estimate): Pico 2 ~40 mA, B0505S input ~180 mA (head side ~95 mA at 3.3 V plus losses), B0512S input
~120 mA, LEDs ~10 mA, W5500 module (optional) ~130 mA at 3.3 V via U2 → **~0.35 A typical, 0.5 A with Ethernet**.

## 2. MCU (LOGIC)

**Raspberry Pi Pico 2** (RP2350, JLC C41407547), soldered flat by its castellations (it can also sit on 2 × 20
sockets). Its micro-USB is the link to the Pi 5, at the connector edge. Pico 2 W fits the same footprint (Wi-Fi left
off, per issue 549). GPIO map:

| GPIO | Signal | Dir | Note |
|---|---|---|---|
| GP0 | PERMIT read-back | in | from the gate-permit latch through 1 kΩ (§3a); the RP2350 can read it, never drive it |
| GP1 | SERVICE jumper (JP1) | in | 10 kΩ pull-up; a shunt = service mode, the only state in which firmware may rewrite its limits block (FW-8) |
| GP2 | XY2_CLK | out | PIO; 2 MHz |
| GP3 | XY2_SYNC | out | PIO |
| GP4 | XY2_X (CHAN1) | out | PIO |
| GP5 | XY2_Y (CHAN2) | out | PIO |
| GP6 | XY2_Z (CHAN3) | out | not used by the hurrySCAN 25 |
| GP7 | XY2_STATUS | in | from the head |
| GP8 | GATE_REQ | out | PIO-timed laser on/off; **active high, fixed in hardware** (no polarity setting anywhere: FW-15); 100 k pull-down |
| GP9 | WD_HB (firmware heartbeat) | out | toggled every 1 ms by the firmware's main loop; 100 k pull-down |
| GP10, GP11, GP13 | DAC SCLK, MOSI, /SYNC (SPI1) | out | through the LASER isolator |
| GP12 | LASER_PG | in | LASER domain powered (isolator reverse channel) |
| GP14 | ARM readback | in | |
| GP15 | AUX1 (layer marker) | out | J7 |
| GP16-19 | SPI0 to the W5500 header (MISO, CS, SCK, MOSI) | | J6, optional |
| GP20 | HOST_OK read-back | in | P2 (host heartbeat) through 1 kΩ (§3a) |
| GP21 | W5500 RST | out | J6 (the W5500 runs without its INT line, polled) |
| GP22, GP26, GP27, GP28 | IN1-IN4 (O₂ OK, sample valve, SAFETY_OK, host heartbeat; active low) | in | EL357N collectors, 10 k pull-ups; IN1, IN2 and IN4 also feed the permit section |

## 3. Watchdogs and gate (LOGIC side)

Two hardware one-shots, as issue 549's controller design has them (its README §4.1): one watches the XY2-100 frames
themselves, the other the firmware.

- **U10, 74LVC1G123** (Nexperia C77273) at 3.3 V, the **frame watchdog**: A = GND, B = XY_SYNC (one rising edge per
  20-bit frame, every 10 µs), CLR = power-on RC. R = 30.1 kΩ 1 %, C = 1.0 nF C0G 5 % → **tw ≈ 30 µs** (3 frames).
  Q = **SYNC_OK**. If the PIO underruns and stalls, SYNC stops and the gate drops within ~30 µs.
- **U12, 74LVC1G123**, the **firmware watchdog**: B = WD_HB (the firmware toggles it every 1 ms: a rising edge every
  2 ms), R = 49.9 kΩ 1 %, C = 100 nF X7R 10 % → **tw ≈ 5 ms**. Q = **HB_OK**.
- **U11, 74LVC1G08**: ARM = SYNC_OK AND HB_OK. **U13, 74LVC1G08**: GATE_DRV = GATE_REQ AND ARM.
- GATE_DRV goes to the gate-permit section (§3a). Its output GATE_FINAL drives the gate opto's LED (U20) through
  150 Ω (~10 mA), the red GATE LED, and AUX2 (LASERON copy) through 47 Ω. ARM drives the arm opto's LED (U21) through
  150 Ω, the yellow ARMED LED, and GP14 (readback).
- **Fail-safe rule:** an opto LED that is **on** is the permission. With the logic side unpowered, in reset, hung, or
  with the frames stopped, both LEDs go dark, the gate output goes low and the analog output is clamped to 0 V.
- The RP2350's own watchdog (firmware, ~100 ms) resets the chip on a hang; its GPIOs then float to the pull-downs.

**Worst-case lost-stream → gate-low time (to be simulated):** up to one frame (10 µs) since the last SYNC edge + tw
(30 µs, with the R, C and K tolerances) + U11/U13 + 6N137 (≤ 75 ns) + UCC27517 (~13 ns) ≈ **35-45 µs**, then the
laser's own 20 µs. A firmware hang with the frames still running drops the gate within the 5 ms heartbeat window.


## 3a. Gate permit (LOGIC side; issue 550's gate-permit board, stage 1, as a separate section)

Added at Sterling's follow-up of 08:45 UTC (issue 551), from issue 550's
[`gate-permit-board.md`](../../custom-control/gate-permit-board.md) and
[`firmware-requirements.md`](../../custom-control/firmware-requirements.md). It is logic only: no code runs in it.
The watchdogs of §3 catch frames that **stop**; this section catches what keeps the frames **running** while the beam
should be off (a long delay, a units bug, a firmware bug past the list checks), and it adds the O₂ and host permits.
It protects the laser, the optics and the build. **It is not a safety function for people:** nothing from the G9SE
chain or the interlocks passes through it, and it doesn't count in PR 500's performance-level calculation.

| Permit | Input | Logic | True when |
|---|---|---|---|
| P1, O₂ | IN1: the Series 3000 trace analyzer's alarm relay, fail-safe (energized below the set point), switching 24 V into the EL357N; IN2: the TRACE_SAMPLE valve's coil (24 V when open) | U50 74LVC1G02: P1_OK = NOT IN1 AND NOT IN2 (the optos pull IN1/IN2 low when lit) | O₂ is under the trip **and** the sample valve is open (a cell sealed in argon reads low, so the valve is ANDed in). A cut wire or a dead analyzer reads "not OK" |
| P2, host | IN4: a heartbeat from the host's control program (a USB GPIO adapter on the Pi, 3.3-5 V logic, **20 Hz or more**, so one missed beat can't drop P2), through a 470 Ω input and an EL357N | U51 74LVC1G123 retriggered by IN4's falling edges on A, with B tied to +3V3: R60 249 kΩ, C60 1 µF → **tw ≈ 250 ms**. IN4 idles high with no host, so the CLR edge at power-up can't fire it (with A grounded and IN4 on B, as first drawn, P2 read true for 250 ms after power-up with no host: `../sim/spice/`) | the host program is alive; a line stuck high or low drops P2 after ~250 ms |
| P3, dwell | the gate itself (GATE_DRV = GATE_REQ AND ARM) | U52 74LVC1G123, B and CLR both on GATE_DRV: a window that opens on each rising edge and closes when the gate falls. R61 100 kΩ, C61 1 µF → **T_max ≈ 100 ms** (Ø40 bed; no good program holds the gate past 50.2 ms); JP2 adds C62 3.3 µF → **≈ 430 ms** (the T3 bars' contours run 293 ms) | the gate has been high for less than T_max without a break |

- **P2 at power-up.** With no host, P2 stays false at power-up, and a RESET then leaves the gate off (simulated,
  `../sim/spice/`). One case is left: a host whose line is already stuck on (IN4 low) when the board powers up
  fires U51 once from WD_CLR's rising edge, so P2 reads true for about 250 ms. The host should hold its line off
  until its program runs. A hung host can't stream a list either, so the firmware has nothing to gate.
- **The latch.** U55 (74LVC1G11): PERMITS_OK = P1_OK AND P2_OK AND no dwell fault. PERMITS_OK drives both D and CLR of
  U56 (74LVC1G175), so the latch **clears the moment any permit drops** and **sets only on RESET while every permit
  holds**. RESET is SW2 on the board or a panel button on J9, debounced by R63/C64 and a Schmitt inverter (U53). At
  power-up P2 starts false (the one-shot is cleared), so the latch starts off and a person must press RESET.
- **The dwell fault.** U54: FAULT_RAW = GATE_DRV AND NOT DWELL_WIN, through R62 1 kΩ / C63 1 nF (1 µs) and a Schmitt
  inverter (U53). The filter ignores the few-nanosecond race at every gate rising edge, when GATE_DRV rises before the
  window's Q does; a real fault is a gate held high, which the filter passes in about 1 µs.
- **The final AND.** U57 (74LVC1G11): **GATE_FINAL = GATE_DRV AND DWELL_WIN AND PERMIT**. It is the last decision
  before the gate opto U20; after it come only the opto, the UCC27517 buffer and the 10 kΩ pull-down at J3. No power,
  no gate: with +3V3 gone, U20's LED is dark and GATE_OUT is held low.
- **What the RP2350 can do:** drive GATE_REQ (into U13, then here) and read PERMIT (GP0) and P2_OK (GP20) through
  1 kΩ resistors. It has no output into the latch, the timers or T_max (JP2 is a physical shunt). The firmware logs
  which permit dropped from PERMIT, HOST_OK, IN1 and IN2.
- **LEDs:** D60 O₂+VALVE (P1), D61 HOST (P2), D62 PERMIT (the latch).
- **Not on this board:** stage 2's motion permit (P4, a separate small MCU tapping the RS-422 lines). It waits for
  the `later` list, as issue 550 has it.

**Gate polarity is hardware.** GATE_OUT at J3 is active high (12 V = laser on), set by the parts: GATE_REQ high →
GATE_DRV high → GATE_FINAL high → U20 lit → NGATE low → UCC27517 out high. There is no jumper and no CONFIG field
that inverts it, so "gate off" on the wire never depends on a setting (FW-15). The IPG's modulation input is active
high, so no inversion is needed; a laser with an active-low gate would need a different board build, not a setting.

**Firmware contract (for issue 549's `ftctl` firmware on this board; issue 550's FW rows):**
- **FW-15, polarity:** drop the `gate_active_high` CONFIG field; GP8 high always means "gate on". CONFIG, CORR_* and
  the limits are refused while armed or busy.
- **FW-5, FW-6, FW-7, FW-14, list contents:** at LIST_END, refuse out-of-limit MARK_SPEED (the floor, in bits per
  tick, and runs of marks whose travel over gate-on time averages under it), zero- and near-zero-length marks,
  POWER codes above the ceiling, points outside the bed's box, correction entries over the bound, and laser-off,
  laser-on and polygon delays outside their bounds. NAK, don't clamp.
- **FW-8, limits in flash:** the limits block lives in flash, is reported with its hash in PONG and STATUS, and can be
  rewritten only with the SERVICE jumper (JP1, GP1) fitted, disarmed, and logged. The host and the optimizer can read
  it, never write it.
- **Power ramp:** a ramp record along a mark (start power, end power, or a short table indexed by the mark's
  fraction), so a per-vector ramp costs one record instead of one POWER record per segment. Its endpoints are checked
  against the ceiling at LIST_END like any POWER code.
- **FW-12:** report PERMIT drops (which permit, from GP0, GP20, IN1, IN2) with the list's report.
- **Pad drive:** leave GP2-GP6 (the XY2-100 lines, about 140 mm each on the board, measured) at the SDK's default
  4 mA, slow slew. At 12 mA fast slew they overshoot by 1.1 V, past U31's input rating (simulated,
  `../sim/si/`); at the default they are clean.

## 4. LASER domain (isolated)

| Ref | Part | Value | Note |
|---|---|---|---|
| PS2 | B0512S-1WR3 (C7465188) | 5 V → 12 V isolated, 1 W (83 mA), 1.5 kVDC | unregulated: ~12-14 V at 40 % load (estimate) |
| U22 | 78L05 SOT-89 (C347258) | `+5V_L` | DAC, REF, 6N137 outputs, isolator side 2 |
| U23 | CA-IS3741LW (C428891, same pinout as ADuM1401) | 3 forward + 1 reverse, default-low outputs | SCLK, MOSI, /SYNC forward; LASER_PG back. The first pick, CA-IS3742, is 2 + 2 and would have fought the Pico on /SYNC |
| U24 | DAC8551IADGKR (C524800) | 16-bit, power-on reset to zero scale | |
| U25 | REF3025AIDBZR (C11334) | 2.500 V ±0.2 % | DAC reference |
| R26, C43 | 1.00 kΩ, 1 nF C0G | DAC out → op-amp + input, a 1 µs filter | the clamp pulls this node |
| Q1 | 2N7002 (C8545) | analog clamp | gate = /ARM; **on** (input at 0 V) unless armed |
| U26 | OPA197IDR (C79274) | 36 V RRIO, 10 MHz, 20 V/µs | non-inverting gain 4: Rf 30.1 k, Rg 10.0 k (0.1 %) → 0-10 V |
| R29, D10 | 49.9 Ω, SMAJ12A (C113957) | | output protection; D10's cathode (pad 1, the band) on AOUT |
| R30 | 100 kΩ | | output pull-down (0 V when unpowered) |
| U20 | 6N137S(TA) (C16496) | GATE opto, 10 Mbit/s, open collector, 1 k pull-up | output low = gate requested |
| U21 | 6N137S(TA) | ARM opto, same | output low = armed (/ARM) |
| Q2 | 2N7002 | ARM = NOT /ARM, 10 k pull-up to `+5V_L` | |
| U27 | UCC27517DBVR (C99395) | 12 V gate driver: OUT = IN+ AND NOT IN− | IN+ = ARM, IN− = U20 out (/GATE) |
| R34, D11 | 100 Ω, SMAJ15A (C113958) | | gate output protection, D11's cathode (pad 1) on GATE_OUT; 10 k pull-down (R35) |
| J3 | KF2EDGR-3.81-4P | GATE+, GATE− (GND_L), AOUT, AGND (GND_L) | to the laser's BNC MODULATION INPUT and DA-15 ANALOG CONTROL (issue 549) through a short harness; the cable's shield is bonded at the box's EMC gland, not on the board |

The laser's inputs (issue 549 / `../../README.md` §5): gate "5-24 V CMOS, 6 mA sink, 20 µs, ≤ 50 kHz"; analog
"1-10 V = 10-100 %, 1 mA (≈ 10 kΩ), 100 µs". The gate output is 12 V through 100 Ω (≥ 11 V at 6 mA).

## 5. HEAD domain (isolated, RS-422 to the hurrySCAN 25)

| Ref | Part | Note |
|---|---|---|
| PS1 | B0505S-1WR3 (C512048) | 5 V → 5 V isolated, 1 W (200 mA), 1 kVDC (its data sheet; PS2's is 1.5 kVDC); 1 kΩ bleeder for minimum load |
| U30 | AMS1117-3.3 (C6186) | `+3V3_H`; keeps the drivers' supply fixed whatever the module's unregulated output does |
| U31 | CA-IS3740HW (C528653, same pinout as ADuM1400) | CLK, SYNC, X, Y forward. The first pick, CA-IS3741, is 3 + 1 and would have left the Y line dead |
| U32 | CA-IS3722HS (C428879, same channel directions as ISO7721) | Z forward, STATUS back. The first pick, CA-IS3721, is ISO7721's mirror image |
| U33-U36 | SP3485EN (C8963, basic part) | drivers: CLK, SYNC, X, Y (DE = 1, /RE = 1) |
| U37 | SP3485EN, **not fitted** | the Z driver. SCANLAB's pin-out sheet marks CHAN3 (5−/18+) do-not-connect unless the head has the optional z-out connector (issue 549's pin table). Fit U37 and D24 only for such a head |
| U38 | SP3485EN | STATUS receiver (DE = 0, /RE = 0), 120 Ω termination, 680 Ω fail-safe bias (R21, R22): 3.3 V × 120 / 1480 = 268 mV with the cable unplugged, past the receiver's ±200 mV threshold (4.7 kΩ gave 42 mV) |
| D20-D23, D25 | PSM712 (C32677, basic) | −7/+12 V TVS on each pair; D24 (Z) is not fitted, like U37 |
| J2 | DS1037-25FNAKT74-0CC (C77838) | DB-25 female, right angle, board locks; shell to chassis |

**XY2-100 pin-out** (SCANLAB, issue 549 Q1): CLOCK 1−/14+, SYNC 2−/15+, CHAN1 3−/16+, CHAN2 4−/17+, CHAN3 5−/18+,
STATUS 6−/19+, all other pins not connected. CHAN3 stays unconnected too (U37 and D24 not fitted). SP3485 A (non-inverting) → "+" pin, B → "−" pin.
**XY2-100 timing:** 2 MHz clock, 20-bit frames (3 control bits, 16 data bits, parity) → 100 kHz position rate per
axis. Drivers see ~100-120 Ω terminations in the head.

## 6. FIELD domain (read-only inputs, never in the safety chain)

J4 (KF2EDGR-3.81-5P): IN1-IN4 and 0V_F. Each input lights an EL357N (CTR ≥ 50 %) whose collector pulls IN1-IN4 low
on the LOGIC side (10 kΩ pull-ups to +3V3); a 1N4148W across each opto LED takes a reversed input.

| Input | Signal | Input network | Also used by |
|---|---|---|---|
| IN1 | O₂ OK: the trace analyzer's alarm relay contact (energized below the set point) switching 24 V | 4.7 kΩ 1206 + green LED (~4 mA at 24 V) | permit P1 |
| IN2 | TRACE_SAMPLE valve coil sense (24 V across the coil when open; wire FIN2 to the coil's switched + side) | 4.7 kΩ + LED | permit P1 |
| IN3 | SAFETY_OK: the G9SE chain's auxiliary output (FW-10: stops the list, refuses ARM) | 4.7 kΩ + LED | firmware only |
| IN4 | host heartbeat, 3.3-5 V logic, ≥ 20 Hz (from a USB GPIO adapter on the Pi; its ground on 0V_F) | **470 Ω, no series LED** (3.3 V: ~4.5 mA; 5 V: ~8 mA) | permit P2 |

## 7. Other

- **J6** 2 × 5 header, optional W5500 module (3V3, GND, SCK, MOSI, MISO, CS, INT, RST, 5V, GND); `+3V3_AUX` from U2
  (AMS1117-3.3, C6186). Not fitted by default.
- **J7** 1 × 4 header: AUX1 (layer marker), AUX2 (LASERON copy), GND, GND (for the PicoScope later).
- **JP1** SERVICE and **JP2** T_MAX shunts, **J9** panel RESET button (2 × 1 headers, 2.54 mm).
- **LEDs:** PWR (+5V), HEAD (+3V3_H), LASER (+5V_L), ARMED (ARM), GATE (GATE_FINAL), GATE_L (laser-side output), IN1-IN3, O₂+VALVE, HOST, PERMIT.
- **Test points** (1.5 mm pads): 24V, 5V, 3V3, GND; CLK, SYNC, X, Y, HB, WD_OK, GATE_REQ, GATE_DRV; 3V3_H,
  GND_H; 12V_L, 5V_L, DAC, AOUT, GATE_OUT, GND_L. Rev A's silkscreen carries only their reference numbers (TP1-TP45),
  not these names; [`../bring-up/board_map.png`](../bring-up/board_map.png) maps one to the other.
- **Chassis:** the DB-25's shell and board locks and all four mounting holes are `CHASSIS` (the box, through metal
  standoffs). GND_H to chassis through 1 MΩ ∥ 4.7 nF (1 kV) next to the DB-25 (bleeds static, gives HF common-mode
  current a short path). GND to chassis through 0 Ω at the 24 V entry (fitted; a 1 MΩ ∥ 10 nF option). GND_L has no
  chassis tie on the board: the laser's cable shield bonds at the gland.
- **Rev A1 change (from `../sim/si/`): add a GND_L chassis tie.** With none, a fast common-mode step on the laser
  cable lands 91 % across the LOGIC-LASER barrier, against 0.5 % on the HEAD side, which has C32 (simulated). At
  5 kV/µs that is 4.5 kV/µs across the 6N137s, whose CMTI is 5 kV/µs minimum (data sheet). Laser emission is not at
  risk: a glitch lasts tens of ns, and the laser needs 20 µs (data sheet). For this board, solder a 4.7 nF 1 kV
  capacitor ∥ 1 MΩ from J3's `GND_L` pin to the hood's ground stud. Rev A1 puts the same pair on the board next
  to J3, like C32 by the DB-25, which cuts the step to 0.5 % (simulated). EL2611 optocouplers (10 kV/µs minimum,
  data sheet) fit the same footprint and help too.
- **Rev A1 change: move `WD_HB` off B.Cu.** It runs 66 mm on B.Cu under `XY_STATUS`, `XY_Z` and `ARM` (measured). Its
  worst pickup is 197 mV against the 2.0 V a false edge into U12 would need (simulated, data sheet), so it can't
  keep the watchdog alive, but it is the noisiest of the safety nets. Route it on In2.Cu or F.Cu.
- **Left for the bench or rev A1 (independent pinout review, 2026-12-17):**
  - U50 (74LVC1G02) takes the EL357N outputs directly, whose edges are slow; the input has no hysteresis. Not
    unsafe (a slow edge can only make P1 chatter, and the latch holds the gate off), but rev A1 should use a
    Schmitt-input gate or buffer the optos.
  - U30 and U2 (AMS1117-3.3) have only a 22 µF ceramic on the output; the AMS1117 data sheet asks for 22 µF
    tantalum. Check `+3V3_H` for ringing on a load step at bring-up; rev A1 can use a ceramic-stable LDO.
  - The green LEDs on 3.3 V through 1 kΩ (D7 and the permit LEDs D60-D62) run well under 1 mA: the KT-0603G's
    Vf is 3.1 V at 5 mA (LCSC). They will be dim; use a lower-Vf green or a yellow-green in rev A1.
- **Left for rev A1 (independent deck audit, 2026-12-17):**
  - GP14 reads ARM back with no series resistor (GP0 and GP20 have 1 kΩ). U11 (74LVC1G08, 24 mA) would beat the
    RP2350 (12 mA at most) if firmware drove GP14 as an output, so ARM would stay near 0.3 V, under U13's 0.8 V
    V_IL (estimate), but firmware must keep GP14 an input. Rev A1: 1 kΩ in series.
  - At DC with −24 V on J1, D1's leakage holds VIN at about −0.5 V (simulated), past the LM5164's −0.3 V absolute
    maximum, at microamps. Rev A1: a small Schottky from GND to VIN.
  - With C1's ESR at 1 Ω, a 0.5 kV / 2 Ω surge takes VIN to 99.3 V before F1 melts and 148.7 V if it didn't
    (simulated); a bidirectional TVS at J1 alone leaves 131-147 V. If the 24 V wiring can carry surges, rev A1
    needs a lower clamp at VIN as well.
- **Rev A1 change (issue 551, JLCPCB's hold of 2026-12-24): no vias in SMD pads.** Rev A has 291: 290 with
  their hole in an SMD pad and one GND via whose hole is 0.036 mm from D5's pad 1 (`../kicad/assembly_checks.py`).
  Freerouting put them there: the unrouted board has only U1's 4 locked thermal vias and the routed one has 343,
  and KiCad 9's DSN export writes no `via_at_smd` control (checked). For rev A1, add `(control (via_at_smd off))`
  to the DSN's `structure` before routing. The rule in `../kicad/scan-controller.kicad_dru` and `export.py`'s
  order gate then refuse any via left in an SMD pad or within 0.10 mm of one. U1's thermal vias stay, locked, as
  the rule's one exception.
- **Rev A1 change (issue 551, `../sim/spice/FAULTS.md`): no single solder fault may turn the gate on.** On rev A,
  GATE_REQ reaches the laser by one path (U13 → U57 → U20 → U27's IN−), and U27's other input (IN+) carries only
  ARM. A bridge from U57's output (pin 4) to its VCC (pin 5), whose vias are 0.35 mm apart, puts GATE_OUT at
  11.3 V with GATE_REQ low whenever the board is armed, with no permit, no T_max and no RESET (simulated twice:
  `faults.py` and `handcheck_u57_bridge.py`). A bridge at U20's output (pins 5-6) does the same on the laser
  side. Bridges from U55's, U56's or U57's permit pins to VCC bypass the permits and the latch (simulated).
  In order of what they fix:
  - **A second channel into U27's IN+.** Drive U21 from a second AND of GATE_REQ, ARM and PERMIT (a separate
    74LVC1G11, placed away from U57) instead of from ARM alone. GATE_OUT then needs both channels, so one short
    or open in either channel loses redundancy, not the gate. Q2 and U27 stay as they are.
  - **Read GATE_FINAL back** through 1 kΩ, as GP0 and GP20 read PERMIT and P2_OK. GP6 can take it: it drives
    XY2_Z, which the hurrySCAN 25 doesn't use. Firmware compares it with GATE_REQ and stops the frames on a
    mismatch, which drops ARM within about 40 µs (§3), and with it U21 and U27's IN+. This also catches a fault
    that appears after bring-up.
  - **Make "go" the low level where an output sits next to VCC.** U55, U56 and U57 (SOT-23-6) have their output
    on pin 4, 0.35 mm from VCC on pin 5 (measured), and each of those three bridges is dangerous (simulated). At
    U57 the change is small: a 74LVC1G10 (3-input NAND, the same pinout) sinking U20's LED and R12 from +3V3, so
    the output-to-VCC bridge turns the LED off. It doesn't help U57's pin 6 (an input, also beside VCC), or U20,
    whose output means "go" when low and sits beside its ground pin. The second channel covers both.
  - An open joint can't be pulled safe from the board side: it leaves the IC's own pin floating, out of reach of
    any resistor on the pad. The second channel and the readback cover opens.
  - **Keep the Pico's castellations off the permit nets.** IN1-IN4 go straight to A1 pins 29, 31, 32 and 34, so a
    bridge to the next castellation (A1 28-29, IN1 to GND; A1 31-32, IN2 to IN3) masks an O₂ or valve drop
    (simulated). Put 10 kΩ or more between each permit net and its Pico pin.
  - **Give the one-shots' timing pins room.** U51's and U52's pins 6 and 7 are 0.15 mm apart (VSSOP-8 at 0.5 mm
    pitch, measured), and a bridge there removes the host-beat permit or T_max (simulated). Use a wider package,
    or a timer that drops the gate when its capacitor is shorted.
  - `../sim/spice/FAULTS.md` adds two more: the O₂ and valve contacts in series on the 24 V side, so that a bridge
    between U50's inputs can't mask one of them, and a self-test at every boot that reads GATE_FINAL back.
- **Rev A1 change (issue 551, a student read of `../bring-up/CHECKLIST.md`, 2026-12-25): a silkscreen the bench
  can follow.** Rev A prints only reference designators. The bench list needs names and pin numbers, so `bring-up/`
  carries a board map instead. For rev A1:
  - print each test point's name beside its number;
  - label SW2 `RESET`, JP2 `T_MAX 430 ms` and JP1 `SERVICE`;
  - number and name J3's and J4's pins;
  - move D10's and D11's reference text off TP43 and TP44, where it makes TP44 unreadable (TP43, the analog output,
    sits at about 0 V and would pass a gate check by mistake);
  - fix the other overlaps the read found (Q2 under C50's text, C14 on R10's, R61 on C67's, D61 on C18's, U21
    under U23's body);
  - bring the Pico's RUN pin (A1 pin 30, no net on rev A) to a test point or a small reset button, so that bench
    step 11 needn't hold a wire on a castellation.

## 8. Board

- **4 layers**, JLC04161H-7628 (1.6 mm): L1 signal + pours, L2 ground planes (one per domain), L3 power pours,
  L4 signal + pours. 1 oz outer, 0.5 oz inner.
- **Outline 166 × 100 mm**, sized for a Hammond 1590D (inside 178.9 × 111.6 mm at the floor): a 5.5 mm half-round
  notch at the middle of the connector edge clears the box's middle screw boss; 4 × M3 holes (see `board_spec.json`).
- **One field connector edge** (the bottom, y = 100 mm in KiCad), left to right: DB-25 (HEAD), the boss notch (the
  HEAD-LASER barrier runs through it), J3 (LASER), J4 (FIELD), J1 (24 V). The field cables all enter on one side, so
  their currents don't cross the board. The Pico 2's USB (to the Pi, LOGIC ground only) leaves by the right-hand edge.
- **Isolation gaps** ≥ 3.5 mm on every layer between domains, except at the two DC-DC modules' own pins
  (functional isolation, SELV everywhere; the modules and isolators set the rating: 1 kVDC (PS1) and 1.5 kVDC (PS2)
  modules, 5 kVrms isolators). PS1 and PS2 are SIP-4 parts at 2.54 mm pitch, so pin 2 (`+5V`) and pin 3 (`GND_H` or `GND_L`) sit
  0.95 mm apart on every layer (measured, `../sim/si/`). That is enough for SELV: IPC-2221B Table 6-1 asks 0.8 mm
  between uncoated terminations up to 300 V (published). A hipot at the modules' rating (1 kVDC for PS1) would test those 0.95 mm of
  surface rather than the module; a milled slot between pins 2 and 3 would restore the creepage if it ever matters.

## 9. Power dissipation for the thermal model (estimates)

| Part | Typical | Max |
|---|---:|---:|
| U1 LM5164 + L1 (η ≈ 85 % at 0.35-0.5 A) | 0.30 W | 0.45 W |
| D1 SS210 | 0.15 W | 0.25 W |
| PS1 B0505S (η ≈ 75 %) | 0.20 W | 0.30 W |
| U30 AMS1117-3.3 (5.1 V → 3.3 V at ~95 mA) | 0.17 W | 0.20 W |
| U33-U36 SP3485 drivers into 100-120 Ω (each) | 0.03 W | 0.05 W |
| PS2 B0512S (η ≈ 75 %) | 0.12 W | 0.20 W |
| U22 78L05 (12 → 5 V at ~25 mA) | 0.18 W | 0.25 W |
| U26 OPA197 + U27 UCC27517 | 0.05 W | 0.10 W |
| Pico 2 (RP2350 at 150 MHz) | 0.15 W | 0.25 W |
| LEDs, optos, resistors | 0.10 W | 0.15 W |
| **Total** | **~1.5 W** | **~2.2 W** |

**Superseded by the thermal model's load model** (`../sim/thermal/power_model.py`, estimate): **2.23 W typical,
3.14 W max without the W5500 and 4.00 W with it**; J1 draws 2.11, 2.92 and 3.76 W from the 24 V supply. This table
leaves out three things:
- the three 4.7 kΩ status-input resistors, 0.28 W at 24 V and 0.42 W at 28.8 V;
- the 78L05's real drop: the unregulated B0512S sits at about 12.4-12.7 V, so it burns 0.31-0.41 W;
- the W5500 option, 0.86 W with the buck's share.

The thermal results in `../sim/thermal/` use the new numbers. Rev A1 could put a dropping resistor ahead of the
78L05 to take heat out of the LASER corner.
