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
| LOGIC | `GND` (= the 24 V return = the Pi's ground through USB) | 24 V → `+5V` buck → Pico 2's own 3.3 V (`+3V3`) | Pico 2, the 24 V entry, the buck, the watchdog, the AND gate, the LED drivers of the optos, status LEDs, AUX header, W5500 header |
| HEAD | `GND_H` (floating; referenced to the head through its RS-422 receivers) | B0505S-1WR3 isolated 5 V (`+5V_H`) → AMS1117-3.3 (`+3V3_H`) | 6 × SP3485 (5 drivers, 1 receiver), ESD, the DB-25 |
| LASER | `GND_L` (the laser's analog/signal common) | B0512S-1WR3 isolated 12 V (`+12V_L`) → 78L05 (`+5V_L`) | DAC8551 + REF3025, OPA197 (0-10 V), analog clamp FET, 2 × 6N137 output side, UCC27517 gate driver, laser terminal block |
| FIELD | `0V_F` (the cabinet's 24 V return, at the terminal) | none: the 24 V status signals drive the opto LEDs | 4 × EL357N LED side, input resistors, LEDs, interlock terminal block |

## 1. 24 V entry (LOGIC)

| Ref | Part | Value / rating | Why |
|---|---|---|---|
| J1 | KF2EDGR-5.08-2P (C441204) | 2-pin pluggable, 5.08 mm | 24 V in, 0 V |
| F1 | Littelfuse 0466001.NRHF (C151135) | 1 A fast, 63 V, 1206 | wiring fault; opens if the TVS shorts |
| D1 | SS210 (C14996) | 100 V, 2 A Schottky, series | reverse polarity: blocks −24 V (drops ~0.45 V at 0.3 A) |
| D2 | SMBJ58A (C135085) | standoff 58 V, breakdown 64.4-71.2 V, clamp 93.6 V at 6.4 A | surges; does **not** conduct during a 58 V clamped load dump |
| C1 | 33 µF 100 V electrolytic (C45162, RVT2A330M1010) | ESR ~0.3-1 Ω | bulk; its ESR damps the hot-plug ring |
| C2, C3 | 2.2 µF 100 V X7R 1210 (C55151) | | buck input |
| U1 | TI LM5164DDAR (C477928) | 6-100 V in, 1 A, COT buck | survives 100 V; above the TVS clamp |
| L1 | Sunlord SWPA6045S330MT (C83451) | 33 µH, ~1.1 A | |
| R1/R2 | 31.6 k / 10.0 k | FB → 5.0 V (LM5164 VREF 1.2 V: 1.2 × (1 + 31.6/10) = 4.99 V) | |
| R3 | RON 100 kΩ (sets ~400-500 kHz COT; checked in `../sim/`) | | |
| R4/R5 | EN/UVLO divider 100 k / 13.7 k | starts at ~10 V, so a sagging 24 V turns it off cleanly | |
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
| GP0, GP1 | UART0 TX, RX (J8 debug) | | |
| GP2 | XY2_CLK | out | PIO; 2 MHz |
| GP3 | XY2_SYNC | out | PIO |
| GP4 | XY2_X (CHAN1) | out | PIO |
| GP5 | XY2_Y (CHAN2) | out | PIO |
| GP6 | XY2_Z (CHAN3) | out | not used by the hurrySCAN 25 |
| GP7 | XY2_STATUS | in | from the head |
| GP8 | GATE_REQ | out | PIO-timed laser on/off; 100 k pull-down |
| GP9 | WD_HB (firmware heartbeat) | out | toggled every 1 ms by the firmware's main loop; 100 k pull-down |
| GP10, GP11, GP13 | DAC SCLK, MOSI, /SYNC (SPI1) | out | through the LASER isolator |
| GP12 | LASER_PG | in | LASER domain powered (isolator reverse channel) |
| GP14 | ARM readback | in | |
| GP15 | AUX1 (layer marker) | out | J7 |
| GP16-19 | SPI0 to the W5500 header (MISO, CS, SCK, MOSI) | | J6, optional |
| GP20, GP21 | W5500 INT, RST | | J6 |
| GP22, GP26, GP27, GP28 | IN1-IN4 (status inputs, active low) | in | EL357N collectors, 10 k pull-ups |

## 3. Watchdogs and gate (LOGIC side)

Two hardware one-shots, as issue 549's controller design has them (its README §4.1): one watches the XY2-100 frames
themselves, the other the firmware.

- **U10, 74LVC1G123** (Nexperia C77273) at 3.3 V, the **frame watchdog**: A = GND, B = XY_SYNC (one rising edge per
  20-bit frame, every 10 µs), CLR = power-on RC. R = 30.1 kΩ 1 %, C = 1.0 nF C0G 5 % → **tw ≈ 30 µs** (3 frames).
  Q = **SYNC_OK**. If the PIO underruns and stalls, SYNC stops and the gate drops within ~30 µs.
- **U12, 74LVC1G123**, the **firmware watchdog**: B = WD_HB (the firmware toggles it every 1 ms: a rising edge every
  2 ms), R = 49.9 kΩ 1 %, C = 100 nF X7R 10 % → **tw ≈ 5 ms**. Q = **HB_OK**.
- **U11, 74LVC1G08**: ARM = SYNC_OK AND HB_OK. **U13, 74LVC1G08**: GATE_DRV = GATE_REQ AND ARM.
- GATE_DRV drives the gate opto's LED (U20) through 150 Ω (~10 mA), the red GATE LED, and AUX2 (LASERON copy) through
  47 Ω. ARM drives the arm opto's LED (U21) through 150 Ω, the yellow ARMED LED, and GP14 (readback).
- **Fail-safe rule:** an opto LED that is **on** is the permission. With the logic side unpowered, in reset, hung, or
  with the frames stopped, both LEDs go dark, the gate output goes low and the analog output is clamped to 0 V.
- The RP2350's own watchdog (firmware, ~100 ms) resets the chip on a hang; its GPIOs then float to the pull-downs.

**Worst-case lost-stream → gate-low time (to be simulated):** up to one frame (10 µs) since the last SYNC edge + tw
(30 µs, with the R, C and K tolerances) + U11/U13 + 6N137 (≤ 75 ns) + UCC27517 (~13 ns) ≈ **35-45 µs**, then the
laser's own 20 µs. A firmware hang with the frames still running drops the gate within the 5 ms heartbeat window.

## 4. LASER domain (isolated)

| Ref | Part | Value | Note |
|---|---|---|---|
| PS2 | B0512S-1WR3 (C7465188) | 5 V → 12 V isolated, 1 W (83 mA), 1.5 kVDC | unregulated: ~12-14 V at 40 % load (estimate) |
| U22 | 78L05 SOT-89 (C347258) | `+5V_L` | DAC, REF, 6N137 outputs, isolator side 2 |
| U23 | CA-IS3742LW (C4944981, pin-compatible with ADuM1401) | 3 forward + 1 reverse, default-low outputs | SCLK, MOSI, /SYNC forward; LASER_PG back |
| U24 | DAC8551IADGKR (C524800) | 16-bit, power-on reset to zero scale | |
| U25 | REF3025AIDBZR (C11334) | 2.500 V ±0.2 % | DAC reference |
| R10 | 1.00 kΩ | DAC out → op-amp + input | the clamp pulls this node |
| Q1 | 2N7002 (C8545) | analog clamp | gate = /ARM; **on** (input at 0 V) unless armed |
| U26 | OPA197IDR (C79274) | 36 V RRIO, 10 MHz, 20 V/µs | non-inverting gain 4: Rf 30.1 k, Rg 10.0 k (0.1 %) → 0-10 V |
| R11, D10 | 49.9 Ω, SMAJ12A (C113957) | | output protection |
| R12 | 100 kΩ | | output pull-down (0 V when unpowered) |
| U20 | 6N137S(TA) (C16496) | GATE opto, 10 Mbit/s, open collector, 1 k pull-up | output low = gate requested |
| U21 | 6N137S(TA) | ARM opto, same | output low = armed (/ARM) |
| Q2 | 2N7002 | ARM = NOT /ARM, 10 k pull-up to `+5V_L` | |
| U27 | UCC27517DBVR (C99395) | 12 V gate driver: OUT = IN+ AND NOT IN− | IN+ = ARM, IN− = U20 out (/GATE) |
| R13, D11 | 100 Ω, SMAJ15A (C113958) | | gate output protection; 10 k pull-down |
| J3 | KF2EDGR-3.81-4P | GATE+, GATE− (GND_L), AOUT, AGND (GND_L) | to the laser's BNC MODULATION INPUT and DA-15 ANALOG CONTROL (issue 549) through a short harness; the cable's shield is bonded at the box's EMC gland, not on the board |

The laser's inputs (issue 549 / `../../README.md` §5): gate "5-24 V CMOS, 6 mA sink, 20 µs, ≤ 50 kHz"; analog
"1-10 V = 10-100 %, 1 mA (≈ 10 kΩ), 100 µs". The gate output is 12 V through 100 Ω (≥ 11 V at 6 mA).

## 5. HEAD domain (isolated, RS-422 to the hurrySCAN 25)

| Ref | Part | Note |
|---|---|---|
| PS1 | B0505S-1WR3 (C512048) | 5 V → 5 V isolated, 1 W (200 mA), 1.5 kVDC; 1 kΩ bleeder for minimum load |
| U30 | AMS1117-3.3 (C6186) | `+3V3_H`; keeps the drivers' supply fixed whatever the module's unregulated output does |
| U31 | CA-IS3741HW (C428890, pin-compatible with ADuM1400) | CLK, SYNC, X, Y forward |
| U32 | CA-IS3721HS (C428884, pin-compatible with ISO7721) | Z forward, STATUS back |
| U33-U37 | SP3485EN (C8963, basic part) | drivers: CLK, SYNC, X, Y, Z (DE = 1, /RE = 1) |
| U38 | SP3485EN | STATUS receiver (DE = 0, /RE = 0), 120 Ω termination, 4.7 k fail-safe bias |
| D20-D25 | PSM712 (C32677, basic) | −7/+12 V TVS on each pair |
| J2 | DS1037-25FNAKT74-0CC (C77838) | DB-25 female, right angle, board locks; shell to chassis |

**XY2-100 pin-out** (SCANLAB, issue 549 Q1): CLOCK 1−/14+, SYNC 2−/15+, CHAN1 3−/16+, CHAN2 4−/17+, CHAN3 5−/18+,
STATUS 6−/19+, all other pins not connected. SP3485 A (non-inverting) → "+" pin, B → "−" pin.
**XY2-100 timing:** 2 MHz clock, 20-bit frames (3 control bits, 16 data bits, parity) → 100 kHz position rate per
axis. Drivers see ~100-120 Ω terminations in the head.

## 6. FIELD domain (read-only status inputs, never in the safety chain)

4 × EL357N(A) (C359074): 24 V → 4.7 kΩ 1206 → green 0603 LED → opto LED → `0V_F`; 1N4148W reverse across the opto
LED. ~4.4 mA at 24 V. Collector to the Pico with a 10 k pull-up to `+3V3`; emitter to `GND`. **J4** KF2EDGR-3.81-5P:
IN1-IN4, 0V_F. Suggested signals: SAFETY_OK (the G9SE's auxiliary output), LID_CLOSED, LASER_READY, EMISSION_ON.

## 7. Other

- **J6** 2 × 5 header, optional W5500 module (3V3, GND, SCK, MOSI, MISO, CS, INT, RST, 5V, GND); `+3V3_AUX` from U2
  (AMS1117-3.3, C6186). Not fitted by default.
- **J7** 1 × 4 header: AUX1 (layer marker), AUX2 (LASERON copy), GND, GND (for the PicoScope later).
- **J8** 1 × 3 header: UART TX, RX, GND.
- **LEDs:** PWR (+5V), HEAD (+3V3_H), LASER (+5V_L), ARMED (WD_OK), GATE (GATE_DRV), GATE_L (laser-side output), IN1-IN4.
- **Test points** (1.5 mm pads, labeled): 24V, 5V, 3V3, GND; CLK, SYNC, X, Y, HB, WD_OK, GATE_REQ, GATE_DRV; 3V3_H,
  GND_H; 12V_L, 5V_L, DAC, AOUT, GATE_OUT, GND_L.
- **Chassis:** the DB-25's shell and board locks and all four mounting holes are `CHASSIS` (the box, through metal
  standoffs). GND_H to chassis through 1 MΩ ∥ 4.7 nF (1 kV) next to the DB-25 (bleeds static, gives HF common-mode
  current a short path). GND to chassis through 0 Ω at the 24 V entry (fitted; a 1 MΩ ∥ 10 nF option). GND_L has no
  chassis tie on the board: the laser's cable shield bonds at the gland.

## 8. Board

- **4 layers**, JLC04161H-7628 (1.6 mm): L1 signal + pours, L2 ground planes (one per domain), L3 power pours,
  L4 signal + pours. 1 oz outer, 0.5 oz inner.
- **Outline 166 × 100 mm**, sized for a Hammond 1590D (inside 178.9 × 111.6 mm at the floor): a 5.5 mm half-round
  notch at the middle of the connector edge clears the box's middle screw boss; 4 × M3 holes (see `board_spec.json`).
- **One field connector edge** (the bottom, y = 100 mm in KiCad), left to right: DB-25 (HEAD), the boss notch (the
  HEAD-LASER barrier runs through it), J3 (LASER), J4 (FIELD), J1 (24 V). The field cables all enter on one side, so
  their currents don't cross the board. The Pico 2's USB (to the Pi, LOGIC ground only) leaves by the right-hand edge.
- **Isolation gaps** ≥ 3.5 mm on every layer between domains (functional isolation, SELV everywhere; the modules
  and isolators set the rating: 1.5 kVDC modules, 5 kVrms isolators).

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
