# Circuit simulations of the scan controller (issue 551)

Seven ngspice 45.2 simulations of the FT-1 scan controller board ([`design/spec.md`](../../design/spec.md); routed
board [`kicad/scan-controller.kicad_pcb`](../../kicad/scan-controller.kicad_pcb)). Every number is labeled by where
it comes from: **simulated** (an ngspice run), **model** (a formula, or a number a model was fitted to), **estimate**,
**data sheet** or **published**. Part references and values are the board's, from
[`kicad/design.py`](../../kicad/design.py). Where spec.md uses an older name, both are given once: R26 is spec.md's
R10, R29 is its R11 and R30 is its R12. Element names inside the `.cir` decks are the decks' own and a few
reuse a board reference for a different part (`analog.py`'s R10-R12 are the board's R26, R29 and R30; `gate.py`'s R21
is the board's R13, the 150 Ω in series with U21's LED, and its R13 is the board's R34), so go by the circuit. The
headline numbers are in [`out/summary.json`](out/summary.json) and each
case's numbers in `out/<simulation>.json`. Every plot has a 1920 × 1080 copy for the video in
[`img/video/`](img/video/).

## Short answer

| Simulation | Conclusion | Key numbers |
|---|---|---|
| [1. RS-422 to the head](#1-rs-422-link-to-the-head-rs422py) | The XY2-100 link works at 5 m with the weakest drivers and a 100 Ω cable, with wide margins. | Eye 3.71 V high (9× the receivers' ±0.2 V) and 496 ns wide of a 500 ns bit; 156 ns of setup and hold margin left after an 89 ns worst-case skew budget (simulated) |
| [2. 0-10 V laser power](#2-0-10-v-laser-power-output-analogpy) | Fast enough, no overshoot, no glitch at power-up or power loss, and clamped when ARM drops. Full scale reads 0.30 % low. | 13.9 µs to settle to 1 LSB, against the laser's 100 µs (simulated); noise 1.0 mV rms (estimate); ≤ 5 mV at power-up (simulated) |
| [3. Gate and watchdogs](#3-laser-gate-and-watchdogs-gatepy) | Both watchdogs drop the gate at every tolerance corner, and neither trips in normal running. | Frames stop → gate low in 27-38 µs; firmware hangs → gate low in 3.3-6.1 ms (simulated) |
| [4. Gate permits](#4-gate-permits-permitpy) (new) | Every permit drops the gate, and the latch keeps it off until RESET. The dwell filter ignores the race at gate edges with 20× margin. With U51 rewired on the board, P2 now stays false at power-up with no host. JP2's dwell limit has thin margin. | O₂ or valve drop → gate low in 41-201 µs; host stops → 162-333 ms; T_max 75-134 ms, or 324-574 ms with JP2 (simulated) |
| [5. 24 V input](#5-24-v-input-input24py) | Fine on a bench 24 V supply: hot-plug and reverse polarity do no harm. Surges beyond that leave the LM5164 no margin and overstress D1. | Hot-plug peaks at 25.4 V at J1; reverse polarity leaves VIN at −0.02 V for the first ms, about −0.5 V at DC; a 0.5 kV surge takes VIN to 66-99 V before F1 melts (C1's ESR 0.3-1 Ω), against the LM5164's 100 V, and 149 V if F1 held (simulated) |
| [6. Isolated supplies](#6-isolated-supplies-isosupplypy) | Both isolated rails regulate from empty to full load with plenty of headroom. | +3V3_H 3.298-3.300 V, +5V_L 4.999-5.000 V; regulator headroom ≥ 1.80 V and ≥ 7.02 V (simulated) |
| [7. Single solder faults in the gate chain](FAULTS.md) (new, Dec 25: `faults.py`) | Every short between neighboring pins and every open joint on the gate, permit, watchdog and dwell chain, from the routed board. 53 of 423 can turn the gate on when it must be off; each is found by a step of [`../../bring-up/CHECKLIST.md`](../../bring-up/CHECKLIST.md) before a laser is connected. | U57 pins 4-5 bridged: GATE_OUT 11.3 V with GATE_REQ low (simulated twice: `faults.py` and `handcheck_u57_bridge.py`); 339 faults simulated, 84 reasoned (estimate) |

## Fixed on the board (simulated)

1. **P2 no longer reads true at power-up with no host.** U51 used to have A = GND and B = IN4. It then started a pulse
   on WD_CLR's rising edge while IN4 idled high, as the 74LVC1G123's function table says (CLR ↑ with A low and B high
   triggers, data sheet), so P2 read true from 1.2 to 250 ms after power-up with no host, and a RESET press in that
   window let the gate pulse until 247 ms (simulated, before the change). The board now has **A = IN4 and B = +3V3**
   (CLR stays WD_CLR; R60 and C60 are unchanged), so U51 triggers when IN4 falls, that is, when the host's output goes
   high. With no host, P2 now never reads true, and RESET at 100 ms leaves GATE_OUT at 0 V (simulated). One case is
   left: if the host's output is already stuck high (IN4 low) at power-up, WD_CLR's rising edge still triggers U51
   once, and P2 reads true from 1.2 to 250 ms (simulated, typical tw; about 334 ms with the long corner's window). That
   needs a host that has set its line and then hung before the controller powers up; asking the host to hold its line
   low until its program runs closes it.
2. **The host heartbeat is now 20 Hz or more** (spec.md §3a; it was 10 Hz or more). At 20 Hz, P2's shortest window
   (187 ms, simulated) is 3.75 periods, so two missed beats in a row don't drop P2. At 10 Hz it was 1.87 periods, and
   one missed beat could.

## Found by the deck audit (2026-12-17)

An independent check of every deck against the routed board, after the pinout review. The safety timing (the gate
and all 20 permit decks, including U51's rewiring) matched the board. Four things didn't, and the numbers here are
from the re-runs:

1. **C44 (22 pF C0G across R27) was missing from the 0-10 V decks**, and so was Q2's gate on `/ARM`. With them the
   output settles to 1 LSB in 13.9 µs (was 12.9 µs) and is below 1 V 1.77-1.87 µs after ARM drops (was 0.73-0.77 µs);
   the −3 dB point moves from 168-178 kHz to 126 kHz, and the op-amp stage's 3.7-3.9 dB of peaking goes away. Still
   eight times faster than the laser, with no overshoot and the same clamped levels.
2. **The surge ran only with C1's ESR at 0.3 Ω.** At 1.0 Ω, the top of the range in the models table, VIN reaches
   99.3 V before F1 melts and 148.7 V with F1 held closed (was 65.8 and 99.9 V). The bench-supply verdict stands; the
   surge fix needs more than the TVS swap (change 5).
3. **Reverse polarity's −0.02 V is a 1 ms reading;** at DC VIN sits at about −0.5 V, at microamps (section 5).
4. **Element names in the decks** don't all match the board's references; the intro now says which.

## What the simulations say to change

In order of importance. None is a safety problem for people: the permit section isn't a safety function (spec.md
§3a), and the gate is off whenever ARM is off. Items 1, 2 and 5 are open recommendations for rev A1, with no change
on this board.

1. **With JP2 fitted, T_max is only 1.10× the 293 ms T3 contours at the short corner** (323.6 ms, simulated at K 0.95,
   R −1 %, C −20 %, estimates). A cold, DC-biased X7R part could cut a good contour. C62 = 3.9 µF instead of 3.3 µF
   gives about 369 ms at the same corner (1.26×) and 490 ms typical (model: tw = K·R·C at the same corners); a tighter
   capacitor also works.
2. **Full scale is 9.970 V, 0.30 % under 10 V** (simulated). The gain of 4.01 is 0.25 % high, and R29 (49.9 Ω) sits
   outside the feedback loop and loses 0.55 % into the laser's ~10 kΩ input (data sheet: "1 mA") and R30. Calibrate
   it in firmware, or take the feedback from after R29.
3. **C43 (1 nF, on the board) isn't in spec.md §4.** With it and C44 (22 pF across R27, also on the board), a
   full-scale step settles to 1 LSB in 13.9 µs instead of 8.4 µs with neither (simulated). Both are far under the
   laser's 100 µs (data sheet), so only the spec needs updating.
4. **The ARM clamp leaves up to 104 mV at the laser input** (simulated with the 2N7002 at its 7.5 Ω maximum × 1.4 hot,
   estimate). That's under the 1 V that commands 10 % power (data sheet), and the gate is off at the same moment, so
   it's harmless. R26 = 10 k with C43 = 100 pF (the same 1 µs) cuts it to 10.5 mV and adds 0.4 µs of settling
   (simulated), if a cleaner zero is wanted.
5. **24 V surges, if the 24 V wiring can carry them** (simulated; these are test levels, not measured threats). An IEC
   61000-4-5 0.5 kV / 2 Ω surge melts F1 7.4-7.7 µs in. Until then VIN reaches 65.8 V with C1's ESR at 0.3 Ω and 99.3
   V at 1.0 Ω, against the LM5164's 100 V maximum (data sheet): no margin. If F1 were slower than its melting I²t
   says, VIN would reach 99.9 V (0.3 Ω) or 148.7 V (1.0 Ω), and a bidirectional TVS at J1 alone doesn't fix that
   (147.3 V with an SMBJ58CA, 131.3 V with an SMCJ58CA, at 1.0 Ω). The surges put up to 473 V in reverse across D1
   (384-473 V from the negative ones, 169 V as the line rings after the positive 2 Ω one; SS210: 100 V and not
   avalanche-rated, data sheet). A bidirectional TVS at J1 with a 200 V D1 brings that to 166 V for the 12 Ω surge but
   still 221-225 V for the 2 Ω one. ISO 16750-2 test A (151 V, automotive) puts 0.96 J into D2 before F1 melts at 28.5
   ms, against about 0.86 J for its 600 W 10/1000 µs rating (estimate), and F1 is rated 63 V (data sheet). That's not
   an event a bench supply produces.
6. **Hot-plugging through 1 m of cable draws 45 A, 52 % of F1's melting I²t** (simulated; 0.0423 A²s, data sheet).
   Repeated plugging can fatigue a very-fast fuse (estimate). A slow-blow F1 or an inrush limiter avoids it.

## 1. RS-422 link to the head (`rs422.py`)

**Circuit.** Each of the five XY2-100 signals (spec.md §5) runs from a Pico 2 PIO pin through the CA-IS3741 isolator, an
SP3485 driver at 3.3 V, the PSM712 ESD array and the DB-25, then down a shielded twisted pair to the head's termination
and receivers. XY2-100 (SCANLAB, published; issue 549) has a 2 MHz CLOCK and 20-bit frames at 100 kHz. Data and SYNC
change on CLOCK's rising edge, and the head samples them on the falling edge 250 ns later. Each run sends 12
frames (120 µs) of pseudo-random positions and folds the receiver's input around each sampling edge into an eye.

**Models.**

| Part | Model | Source |
|---|---|---|
| SP3485 | each output an ideal source behind 20 Ω (typical), or 0.25/3.05 V behind 28 Ω (weak: VOD 2.0 V into 100 Ω); delay 17 ns typ, 60 ns max; rise 5 ns typ, 20 ns max; differential skew 2 ns typ, 10 ns max | data sheet (MaxLinear) |
| CA-IS3741 | delay 5-16 ns, pulse-width distortion ≤ 4.5 ns, channel-to-channel skew ≤ 2.5 ns | data sheet (Chipanalog) |
| PSM712 | 75 pF per line, at the driver | data sheet (typical at 0 V) |
| Cable | 24 AWG shielded pair, 0.66 c; 120 Ω (41.7 pF/m, 600 nH/m) or 100 Ω (50 pF/m, 500 nH/m); 1.0 Ω/m loop resistance, the 10 MHz skin-effect value (which overstates the loss at 2 MHz); an RLGC ladder of 0.25 m sections | estimate |
| Head | 120 Ω termination and 12 kΩ receivers (SCANLAB doesn't publish the circuit); thresholds ±200 mV (TIA-422) | estimate; published |

**Cases.** 2, 3.5 and 5 m with typical drivers and a 120 Ω cable. 5 m worst case: weak drivers with 20 ns edges and
10 ns skew, into a 100 Ω cable terminated in 120 Ω. 5 m with no termination at the head.

**Results** (simulated).

| Case | Eye height at the sampling edge | Eye width (of 500 ns) | Clock at the head | Clock's time between ±0.2 V |
|---|---|---|---|---|
| 2 m, typical | 4.44 V | 499 ns | 4.87 Vpp | 0.57 ns |
| 3.5 m, typical | 4.40 V | 499 ns | 4.79 Vpp | 0.59 ns |
| 5 m, typical | 4.36 V | 499 ns | 4.81 Vpp | 0.61 ns |
| **5 m, worst** | **3.71 V** | **496 ns** | 3.96 Vpp | 2.58 ns |
| 5 m, no termination | 5.59 V | 497 ns | 9.46 Vpp | 1.28 ns |

The skew budget adds every channel-to-channel difference at its maximum: 89 ns. That is the SP3485's part-to-part delay,
55 ns (data sheet 60 ns maximum, 5 ns minimum assumed: estimate); the head's receivers, 10 ns (estimate); the SP3485's
differential skew on CLOCK, 10 ns (data sheet); the cable pairs, 5 ns (estimate); the CA-IS3741, 4.5 + 2.5 ns (data
sheet); and the RP2350's pins, 2 ns (estimate). The typical budget is 13.6 ns (estimate). After the budget and the
clock's time between ±0.2 V, **156 ns of setup and of hold margin remain at 5 m worst case**, 235 ns typical (simulated
eye minus the budget).

![RS-422 eyes at 2, 3.5 and 5 m](img/rs422_eyes.png)

The same link with no termination at the head: [`img/rs422_eye_5m_unterminated.png`](img/rs422_eye_5m_unterminated.png).

**Conclusion.** The link has margin everywhere: the worst eye is 9× the receivers' threshold, and 156 ns of each
250 ns half-bit is left after the worst-case skews. If the head turns out to have no termination, the eye only grows,
because the reflection doubles the swing; the clock then rings to 9.5 Vpp, but with no extra edges (every case
counts the same number of clock edges).

## 2. 0-10 V laser power output (`analog.py`)

**Circuit** (spec.md §4). DAC8551 with a REF3025 2.5 V reference → R26 1.00 k → C43 1 nF to GND_L → OPA197 at gain
4.01 (R27 30.1 k with C44 22 pF across it, R28 10.0 k) → R29 49.9 Ω → the laser's analog input. R30 100 k pulls the
output down and D10 (SMAJ12A) protects it. Q1 (2N7002) clamps the op-amp's + input to GND_L whenever ARM is off. The
laser's input is
~10 kΩ ("1 mA" at 10 V, data sheet) with 1-2 nF of cable (estimate).

**Models.**

| Part | Model | Source |
|---|---|---|
| REF3025 | 2.500 V, or +5V_L − 50 mV when lower (model); 80 µVrms noise in 10 Hz-10 kHz, taken flat at 0.80 µV/√Hz to 100 kHz | data sheet; the extension is an estimate |
| DAC8551 | output = code × VREF; 1.8 V/µs slew; 0.7 µs small-signal time constant, fitted to its 8 µs settling; resets to zero at power-on; 250 nV/√Hz | data sheet; the time constant is a model fit, the noise an estimate read off a data-sheet plot |
| OPA197 | two-pole macro-model: GBW 10 MHz, 20 V/µs, Aol 120 dB, output 5-20 mV from the rails, 375 Ω open-loop output impedance (AC run), 5.5 nV/√Hz; second pole at 30 MHz | data sheet; the second pole is an estimate |
| 2N7002 | threshold 1.8 V and 2.6 Ω typical; 2.5 V and 7.5 Ω worst; 10.5 Ω hot (× 1.4 at about 85 °C) | data sheet; hot is an estimate |

**Cases.** Steps from 0 to 10 V, 10 to 1 V, 1 to 10 V, 10 to 5 V, and a 1 % step from 5.0 to 5.1 V, into 10 kΩ and
2 nF. Small-signal response with 1 and 2 nF of cable. +12V_L ramping up (armed and unarmed) and collapsing while
armed at full scale. ARM dropping at full scale (the DAC keeps its code through an MCU reset) with the typical, worst
and hot worst FET. Output noise. Each case runs for the board (R26 1 k, C43 1 nF) and for R26 10 k with C43 100 pF.

**Results** (simulated; the board's values).

| Step | 10-90 % | Slew | Settle to 1 % of the step | to 0.1 % of full scale | to 1 LSB (0.15 mV) | Overshoot |
|---|---|---|---|---|---|---|
| 0 → 10 V | 3.54 µs | 3.17 V/µs | 7.19 µs | 9.61 µs | **13.87 µs** | 0 |
| 10 → 1 V | 3.54 µs | 2.88 V/µs | 7.12 µs | 9.44 µs | 13.70 µs | 0 |
| 1 → 10 V | 3.54 µs | 2.88 V/µs | 7.12 µs | 9.42 µs | 13.70 µs | 0 |
| 10 → 5 V | 3.44 µs | 1.66 V/µs | 6.92 µs | 8.62 µs | 12.90 µs | 0 |
| 5.0 → 5.1 V | 3.42 µs | 0.03 V/µs | 6.84 µs | 4.26 µs | 8.80 µs | 0 |

- **Full scale:** 9.970 V, 0.30 % under 10 V (see change 2).
- **Small signal:** −3 dB at 126 kHz from the DAC, with no peaking, into 1-2 nF of cable. With C44 across R27 the
  op-amp stage alone doesn't peak either; its −3 dB point is at 251-266 kHz. (Without C44, as the decks first had it,
  the stage peaked 3.7-3.9 dB at 1.0-1.4 MHz.)
- **Power-up:** at most 4.96 mV at the laser input, armed or not, which is the op-amp's output floor.
- **Power loss:** armed at full scale, the output only falls from 9.97 V, never rising on the way down.
- **ARM drops:** the output is below 1 V within 1.77-1.87 µs. It then holds 25.9 / 74.4 / 104.0 mV with R26 = 1 k
  (typical / worst / hot worst FET), or 5.0 / 7.5 / 10.5 mV with 10 k. On an MCU reset the frames stop, the frame
  watchdog drops ARM, and the laser input is below 1 V 39.2 µs after the last SYNC edge at the slowest corner (the
  gate run and this run added).
- **Noise, 10 Hz-100 kHz** (estimate: data-sheet noise densities through the simulated transfer function): 0.98 mV
  rms, 6.4 LSB, or 1 % of the laser's 1 % power step (0.1 V). It is almost all the reference (932 µV), then the DAC
  (291 µV); the op-amp (7 µV) and the resistors (15 µV) don't count.

![Steps into the laser input](img/analog_steps.png)

![ARM drop and the level the clamp holds](img/analog_arm_drop.png)

Also: [power-up](img/analog_power_up.png), [noise](img/analog_noise.png).

**Conclusion.** The output settles to 1 LSB in under 14 µs (the laser needs 100 µs), never overshoots, stays under
5 mV at power-up and only falls at power loss. When ARM drops it is below 1 V in under 2 µs. The two loose ends are
the 0.30 % full-scale error (calibrate it) and the C43 that spec.md is missing.

## 3. Laser gate and watchdogs (`gate.py`)

**Circuit** (spec.md §3, §4). On the logic side, U10 (74LVC1G123) is the frame watchdog: B = XY_SYNC, with one rising
edge per 10 µs frame, and 30.1 k with 1.0 nF C0G, so tw ≈ 32 µs (model). U12 is the firmware watchdog: B = WD_HB, with a
rising edge every 2 ms, and 49.9 k with 100 nF X7R, so tw ≈ 5 ms (model). U11 ANDs them into ARM; U13 ANDs GATE_REQ with
ARM into GATE_DRV; U57 (the permit section's final AND, its other inputs held true here) gives GATE_FINAL. GATE_FINAL
and ARM each light a 6N137 through 150 Ω. On the laser side, U20's output (/GATE, 1 k pull-up) drives the UCC27517's
IN−, and U21 → Q2 → ARM_L drives IN+. The UCC27517 runs at 12 V and drives the laser's gate input through 100 Ω, with
470 pF of cable (estimate) and the 10 k pull-down. The laser's input is modeled as an opto LED, 1.2 V plus 1.5 kΩ, about
6.8 mA at 12 V (estimate from its "5-24 V, 6 mA sink", data sheet).

**Models.** The 74LVC1G123 is a behavioral one-shot with tw = K·R·C; it triggers on B rising (A low, CLR high) and
on CLR rising (A low, B high). K at 3.3 V, read off the makers' plots, is 1.06 at 1 nF and 1.00 at 0.1 µF
(Nexperia), or 1.12 and 0.98 (TI) (data sheet).

| Corner (estimates around the data sheets) | Frame watchdog | Firmware watchdog |
|---|---|---|
| K | 0.95-1.17 (typ 1.06) | 0.90-1.10 (typ 1.00) |
| R | ± 1 % | ± 1 % |
| C | ± 5 % (C0G) | −25 % / +10 % (X7R: tolerance, 0-60 °C, DC bias at 3.3 V) |

Propagation delays: 6N137 20-75 ns (75 ns maximum, data sheet; 20 ns fast, estimate); UCC27517 4-23 ns,
74LVC1G08 1-4 ns and 74LVC1G11 1.2-4.1 ns (data sheet). The Monte Carlo draws 100 000 sets, uniformly over these
ranges.

**Cases.** Normal gate edges. Frames stop (SYNC stalls high or low) with GATE_REQ stuck high. Firmware hangs with
frames still running (the heartbeat stalls high or low). Power-up on the logic side and on the laser side.

**Results** (simulated).

| | Short corner | Typical | Long corner | Monte Carlo |
|---|---|---|---|---|
| Frames stop → gate below 1 V, from the last rising SYNC edge | 27.06 µs | 32.11 µs | **37.60 µs** | 27.05-37.39 µs |
| Firmware hangs → gate below 1 V, from the last rising heartbeat edge | 3.335 ms | 4.988 ms | **6.094 ms** | tw 3.346-6.067 ms |
| Shortest window over the normal period (no false trips) | 2.69× (10 µs frames) | | | 1.67× (2 ms heartbeat) |

Gate edges: on in 95 ns typical, 142 ns with the slowest parts; off in 97 and 144 ns; a pulse's width changes by
≤ 2 ns. The gate reaches 11.22 V at the laser. At power-up, whichever side comes first, the gate stays at 0 V until
the firmware runs.

![Frames stop: the gate drops](img/gate_frames_stop.png)

Also: [all corners](img/gate_watchdog_summary.png), [gate edges](img/gate_edges.png).

**Conclusion.** Both watchdogs drop the gate at every corner: within 38 µs of the last frame (under 4 frames) and
within 6.1 ms of the last heartbeat. Neither trips in normal running: one lost frame (a 20 µs gap) doesn't trip the
frame watchdog, and heartbeat jitter up to 1.3 ms doesn't trip the firmware one.

## 4. Gate permits (`permit.py`)

New in this pass: gate.py fed U20 straight from GATE_DRV, so the gate-permit section (spec.md §3a, U50-U57) had no
simulation. gate.py now includes U57, and permit.py covers the rest, from a permit dropping to GATE_OUT at J3.

**Circuit** (logic side at 3.3 V).

- **P1:** IN1 (O₂ OK) and IN2 (sample valve open) are EL357N collectors with 10 k pull-ups; a lit LED pulls them low.
  U50 (74LVC1G02) gives P1_OK = NOT IN1 AND NOT IN2.
- **P2:** IN4 (host heartbeat, EL357N) drives A of U51 (74LVC1G123; B = +3V3, CLR = WD_CLR, the 10 k / 100 nF
  power-on clear shared with U10 and U12), so U51 triggers when IN4 falls. R60 249 k and C60 1 µF give P2_OK,
  tw ≈ 250 ms (spec.md). This is the board as rewired on 2026-12-17; it had A = GND and B = IN4.
- **P3:** GATE_DRV drives B and CLR of U52 (74LVC1G123). R61 100 k and C61 1 µF (plus C62 3.3 µF with JP2) give
  DWELL_WIN, T_max ≈ 100 ms (430 ms with JP2) (spec.md). U54 forms FAULT_RAW = GATE_DRV AND NOT DWELL_WIN, filtered by
  R62 1 k and C63 1 nF and squared up by U53 (74LVC3G14) into NFAULT.
- **Latch:** U55 (74LVC1G11) forms PERMITS_OK = P1_OK AND P2_OK AND NFAULT, into both D and CLR of U56 (74LVC1G175).
  RESET (SW2 or J9, through R63 10 k / C64 100 nF and U53) clocks it. Its output is PERMIT.
- **Output:** U57 (74LVC1G11) forms GATE_FINAL = GATE_DRV AND DWELL_WIN AND PERMIT, then R12 150 Ω, U20 6N137,
  UCC27517 and GATE_OUT at J3, as in gate.py.

**Models** (behavioral, in [`models.py`](models.py), with each number's source in its comments).

| Part | Model | Source |
|---|---|---|
| 74LVC1G123 (U51, U52) | tw = K·R·C; triggers on A ↓ (B and CLR high), on B ↑ (A low, CLR high) and on CLR ↑ (A low, B high); 3-11.5 ns delay | data sheet (TI SN74LVC1G123: function table, timing at 3.3 V) |
| 74LVC3G14 (U53) | VT+ 1.3-2.2 V, VT− 0.6-1.3 V, 2.3-5.4 ns | data sheet (TI) |
| 74LVC1G175 (U56) | CLK → Q 1.4-4.6 ns, CLR → Q 1.2-4.3 ns | data sheet (TI) |
| 74LVC1G08 / 1G11 / 1G02 | 1-4.1 ns | data sheet (TI); the 1G02's 1-4 ns is an estimate |
| EL357N with 10 k pull-up | on in 5 µs (typical) or 20 µs (slow); off in 40 µs or 200 µs | estimate; the data sheet gives 3-18 µs rise and fall into 100 Ω, and a 10 k pull-up is slower |
| 6N137, UCC27517 | 20-75 ns, 4-23 ns | as in gate.py |

**Corners.** U51 and U52 timing (estimates): K 0.95-1.15 (data sheet: 1.0-1.1 at 0.01-0.1 µF; widened for 1-4.3 µF
and the ±0.25 µA Rext/Cext leakage through 100-249 k), R ± 1 %, C −20 % / +15 % (X7R tolerance, temperature, DC
bias). Delays "fast" and "slow" put every part at its minimum or maximum, with U53's VT+ at 1.3 or 2.2 V. "Race" is
the slow corner with VT+ at 1.3 V, the most glitch-prone case for the dwell-fault filter.

**Cases.** P1 drops (IN1, then IN2). P2's heartbeat (20 Hz, spec.md's minimum) stops with the host's output stuck
high (IN4 low) or low (IN4 high). P3: a 50.2 ms good gate, then a gate held past T_max, with and without JP2. The race
at gate rising edges: a burst of 50 pulses of 2 µs. Power-up with the host running, with no host (IN4 high), and with
the host's output stuck high from the start (IN4 low), with the latch forced to power up set (the worst case); RESET
is pressed at 100 ms, inside P2's window, in the last two.

**Results** (simulated).

| Check | Result | Verdict |
|---|---|---|
| P1: O₂ alarm or valve closes → gate low | 40.9 µs (typical opto) to 201.0 µs (slow opto); 180-260 ns of that is logic, opto and driver | pass |
| P1: the gate stays off when the permit returns, until RESET | both inputs, both corners | pass |
| P2: window | 187.4 / 249.0 / 332.6 ms (short / typical / long) | |
| P2: a 20 Hz heartbeat keeps P2 true | every corner; P2 true from the first heartbeat edge (5.0 ms) | pass |
| P2: host stops → gate low | 187.4-332.6 ms when its output sticks high, 162.4-307.6 ms when it sticks low (the last trigger came 25 ms before its last edge), from the host's last edge | pass |
| P3: T_max, JP2 open | 75.3 / 100.0 / 133.6 ms; the 50.2 ms good gate passes, 1.50× at the short corner | pass |
| P3: T_max, JP2 fitted | 323.6 / 430.0 / 574.4 ms; the 293 ms contour passes, but only 1.10× at the short corner | thin (change 1) |
| P3: window closes → gate low | ≤ 223 ns | pass |
| P3: dwell fault passes the 1 µs filter; the latch clears | 1.14 µs; 1.15 µs | pass |
| P3: the next gate is blocked until RESET, then runs | every corner | pass |
| Race: DWELL_WIN lags GATE_DRV; FAULT_RAW glitch | ≤ 13.7 ns; ≤ 20.5 ns | |
| Race: filtered peak against U53's lowest VT+ | 65 mV against 1.3 V (20×); PERMIT held over 52 edges; gate on in 151 ns | pass |
| Power-up, host running, latch forced set | PERMIT and the gate at 0 V until RESET; gate pulses pass after it | pass |
| Power-up, no host (IN4 high) | P2 never true; RESET at 100 ms leaves GATE_OUT at 0 V (before the rewire: P2 true 1.2-250 ms, gate pulsing until 247 ms) | pass (fixed) |
| Power-up, host output stuck high (IN4 low) | WD_CLR's rise triggers U51 once: P2 true 1.2-250 ms (typical tw); RESET at 100 ms lets the gate pulse until 247 ms | residual (see fixed 1) |

![A stuck gate is cut at T_max and waits for RESET](img/permit_dwell.png)

![Trip windows against normal running](img/permit_margins.png)

![No host at power-up: P2 stays false and RESET can't arm the gate](img/permit_power_up_no_host.png)

Also: [the edge race](img/permit_race.png), [power-up with the host running](img/permit_power_up.png).

**Conclusion.** The permit section does what spec.md §3a says. Each permit drops the gate (within 201 µs for O₂ and
the valve, 333 ms for the host, and T_max for a stuck gate), and the latch keeps it off until RESET. The 1 µs filter
ignores the race at gate edges by a factor of 20. With U51 rewired, P2 stays false at power-up with no host, so
RESET can't arm the gate; only a host already stuck high at power-up still gets one window. JP2's 1.10× margin is
the open item (change 1).

## 5. 24 V input (`input24.py`)

**Circuit** (spec.md §1). J1 → F1 (Littelfuse 0466001, 1 A very fast, 63 V) → D1 (SS210, 100 V Schottky, reverse
polarity) → D2 (SMBJ58A TVS to ground) → 33 µF electrolytic and 2 × 2.2 µF 100 V X7R → LM5164 VIN (100 V maximum).

**Models.**

| Part | Model | Source |
|---|---|---|
| F1 | 0.075 Ω; ∫i²dt compared with the 0.0423 A²s melting I²t. The run keeps the fuse closed (conservative for VIN) and reports when it would melt. | data sheet; adiabatic melting is a model |
| D1 SS210 | Schottky, 0.63 V at 2 A, 150 pF; breakdown left out (1 kV) so the run shows what D1 must block | model fitted to the data sheet (0.85 V maximum) |
| D2 SMBJ58A | breakdown at 74.6 V (its maximum, the worst case) with 3.0 Ω (fits VC 93.6 V at 6.4 A); forward 3.5 V at 35 A | data sheet (Diodes Inc.) |
| Capacitors | 33 µF with ESR 0.3 Ω (worst for inrush) or 1.0 Ω (worst for damping), 15 nH; 2.2 µF X7R derated to 1.8 µF at 24 V | estimate |
| LM5164 | constant-power load, 2.3 W in; on at 12.45 V, off at 11.62 V (EN divider 100 k / 13.7 k); 3 ms soft start | data sheet thresholds and soft start; the load is an estimate |
| Supply, cable | 24 V behind 20 mΩ; two-wire cable, 0.8 µH/m and 42 mΩ/m (18 AWG) | estimate |

**Cases.** Hot-plug through 1 m and 3 m of cable. −24 V hot-plugged through 3 m. ISO 16750-2 load dumps for 24 V
systems: test B (clamped to 58 V, 1 Ω) and test A unclamped (151 V, 8 Ω, 100 ms, its mildest 24 V pulse).
IEC 61000-4-5 0.5 kV surges, 8/20 µs, through 2 Ω (line to line) or 12 Ω, both polarities, with an 18 µF coupling
capacitor and a 1.5 mH decoupling choke (model). An alternative input (a bidirectional SMBJ58CA, or SMCJ58CA, at J1
ahead of D1) for the surges. The positive 2 Ω surge also runs with C1's ESR at 1.0 Ω, for the board and both
alternatives (added after the deck audit: less damping lets VIN ring higher).

**Results** (simulated).

| Case | VIN peak (100 V max) | J1 | D1 reverse (100 V) | F1 | D2 |
|---|---|---|---|---|---|
| Hot-plug, 1 m, ESR 0.3 Ω | 23.72 V | 24.0 V | | 45.5 A, 52 % of melting I²t | idle |
| Hot-plug, 3 m, ESR 0.3 Ω | 23.72 V | 24.1 V | | 32.9 A, 44 % | idle |
| Hot-plug, 3 m, ESR 1 Ω | 23.71 V | 25.4 V | | 25.2 A, 23 % | idle |
| −24 V hot-plug, 3 m | −0.02 V | −35.4 V | 35.4 V | 0.16 A | |
| ISO 16750-2 B, 58 V | 57.63 V | 58.0 V | | 6 % | idle |
| ISO 16750-2 A, 151 V | 94.93 V (89.8 V until F1 melts) | 96.5 V | | melts at 28.5 ms | 0.96 J until then |
| IEC 0.5 kV, 2 Ω, positive | 99.92 V (65.8 V until F1 melts) | 122.8 V | 169.4 V | melts 7.4 µs in | 835 W peak |
| IEC 0.5 kV, 2 Ω, positive, C1 ESR 1.0 Ω | **148.66 V** (99.3 V until F1 melts) | 169.6 V | 148.8 V | melts 7.7 µs in | 24.6 A peak |
| IEC 0.5 kV, 2 Ω, negative | 48.6 V | −449 V | **472.7 V** | 9 % | |
| IEC 0.5 kV, 12 Ω, positive | 42.8 V | 47.8 V | 41.9 V | 39 % | idle |
| IEC 0.5 kV, 12 Ω, negative | 43.6 V | −361 V | 384.2 V | 5 % | |
| Alternative SMBJ58CA, 2 Ω, + / − | 98.7 / 45.7 V | | 163.4 / 225.0 V | melts | |
| Alternative SMCJ58CA, 2 Ω, + / − | 94.4 / 52.4 V | | 157.3 / 221.2 V | melts | |
| Alternative SMBJ58CA / SMCJ58CA, 2 Ω, +, C1 ESR 1.0 Ω | 147.3 / 131.3 V (98.0 / 94.8 V until F1 melts) | | 146.6 / 141.0 V | melts | |
| Alternative SMBJ58CA, 12 Ω, − | 37.6 V | | 166.5 V | 14 % | |

Reverse polarity: D1 carries a 73 mA capacitive spike while J1 rings to −35.4 V, then nothing. The −0.02 V is the
reading 1 ms in. At DC, D1's reverse leakage (5 µA in the model) pulls VIN to −0.50 V (ngspice operating point; −0.47
V with R4 and R5, per the deck audit), past the LM5164's −0.3 V absolute maximum (data sheet), at microamps. Rev A1
can put a small Schottky across the buck's input to hold it near 0 V.

![Surges at the LM5164's input](img/input24_surge.png)

Also: [hot-plug](img/input24_hotplug.png).

**Conclusion.** On a bench 24 V supply inside the cabinet, the input is fine. Hot-plugging rings to 25.4 V at most,
reverse polarity leaves VIN at −0.02 V (about −0.5 V at DC, at microamps), and a 58 V clamped load dump passes with
the TVS idle (57.6 V). Surges beyond that (automotive test A, or an IEC surge, which needs the 24 V wiring to leave the
cabinet or share a run with mains) leave the LM5164 no margin even while F1 melts (99.3 V with C1's ESR at 1 Ω), up
to 49 V over its rating if the fuse were slower, and D1 over its rating: see change 5.

## 6. Isolated supplies (`isosupply.py`)

**Circuit** (spec.md §4, §5). PS1 B0505S-1WR3 (5 V → 5 V, 1 W) → +5V_H (1 k bleeder) → U30 AMS1117-3.3 → +3V3_H, for
the five SP3485 drivers, the STATUS receiver and the isolators' head side. PS2 B0512S-1WR3 (5 V → 12 V, 1 W) →
+12V_L (OPA197, UCC27517 and the laser gate) → U22 78L05 → +5V_L (6N137 output sides, CA-IS3742, DAC8551, REF3025).

**Models.** Each module is an unregulated push-pull converter: center-tapped windings, coupling 0.998, 270 kHz, 100 ns
dead time and Schottky rectifiers (data sheet frequency; the rest is a model). Its turns ratio and secondary resistance
are fitted so the output is nominal at full load and 10 % (B0505S) or 7 % (B0512S) high at 10 % load, the data
sheets' typical load regulation. The AMS1117 drops 1.1 V at 0.8 A and draws 5 mA (data sheet), about 1.0 V at 0.1 A
(estimate). The 78L05 drops 1.7 V and draws 4 mA (estimates within the data sheet's range). Loads, estimated from
the parts' data sheets:

| Rail | Empty | Light | Heavy |
|---|---|---|---|
| +3V3_H | regulator and bleeder only | 15 mA (head cable unplugged) | 95 mA (five drivers into ~120 Ω, running) |
| +5V_L | regulator only | 19.75 mA (unarmed) | 33.25 mA (armed, gate on) |
| +12V_L | regulator only | 1.2 mA (idle) | 12.3 mA (armed, gate on, full power) |

**Cases.** 4.875, 5.0 and 5.125 V in (5 V ± 2.5 %, estimate); empty, light and heavy loads.

**Results** (simulated).

| | Module output | Regulator output | Regulator headroom |
|---|---|---|---|
| B0505S → +3V3_H | 5.098 V (4.875 V in, heavy) to 5.690 V (5.125 V in, empty) | 3.298-3.300 V | ≥ 1.80 V |
| B0512S → +5V_L | 12.02 V (4.875 V in, heavy) to 13.36 V (5.125 V in, empty) | 4.999-5.000 V | ≥ 7.02 V |

Both regulators reach 90 % 1.5-2.4 ms after the 5 V input starts its 3 ms soft start. Module ripple is ≤ 6.2 mVpp, and
efficiency 84-86 % at heavy load.

![Isolated rails, from power-up through load steps](img/isosupply.png)

**Conclusion.** Both rails hold within 2 mV from empty to full load at 4.875-5.125 V in, with ≥ 1.80 V and ≥ 7.02 V
of regulator headroom. The empty case (about 5 % load) extrapolates the module model below its 10 % data-sheet point,
and real modules can rise further with no load (estimate). Even 20 % high (6.0 V and 14.4 V) stays inside the
AMS1117's 15 V and the 78L05's 30 V input ratings, and the UCC27517's 18 V operating maximum (data sheet).

## Files and how to run

```
python3 run_all.py              # all six and summary.py, about 10 minutes
python3 run_all.py permit gate  # a subset
python3 permit.py --plots       # replot permit.py's last run, from /tmp/permit_plotdata.pkl
```

Needs ngspice (tested with 45.2), Python 3.12, numpy, scipy and matplotlib. Each driver writes its decks (`*.cir`)
here, so any case reruns by hand with `ngspice -b <deck>.cir`. It also writes `out/<simulation>.json` and its plots in
`img/` (README size) and `img/video/` (1920 × 1080). ngspice's logs go to `out/*.log`, which git ignores.

| File | What it is |
|---|---|
| `rs422.py`, `analog.py`, `gate.py`, `permit.py`, `input24.py`, `isosupply.py` | the six simulations |
| `models.py` | the shared logic-side subcircuits: one-shots, gates, the latch, optos and the gate driver; each number's source in the comments (the op-amp, DAC, supply and protection models sit in their own drivers) |
| `common.py` | runs ngspice, reads its output, and the plot style |
| `summary.py` | collects the headline numbers into `out/summary.json` |
