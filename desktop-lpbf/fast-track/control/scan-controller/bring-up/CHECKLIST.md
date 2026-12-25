# Scan controller rev A: inspection and bench list (5 JLC boards, before any laser)

Why: 291 vias sit open in or against SMD pads (JLCPCB counted 294 of 343), so solder can wick away from a joint or
bridge it. Every single short and open in the gate chain was simulated in
[`sim/spice/FAULTS.md`](../sim/spice/FAULTS.md). Do every step on every board. A board that fails a step never
drives a laser. Numbers: (S) simulated, (D) data sheet or spec, (E) estimate.

**Equipment:** 10× loupe or microscope; DMM with beeper; 2-channel scope; 24 V bench supply, 0.3 A limit;
3 switches wiring 24 V to J4 pins 1-3 (pin 5 to 0 V); 2.0 kΩ ¼ W at J3 pins 1-2 (the laser's 6 mA gate input, E);
a Pico bring-up script (not written yet) for SYNC, WD_HB and GATE_REQ, or generators on TP11, TP14 and TP16 with the
Pico held in BOOTSEL; the host beat, a 0/3.3 V square at 20 Hz, into J4-4 (J4-5 is its return).

**A. Look at these joints (top at 10×; bottom: solder in a via hole means its pad lost solder)**

| Joints | Look for | Why (single fault) |
|---|---|---|
| U57 4-5 (vias 0.35 mm apart), U57 5-6, U56 4-5-6, U55 4-5 | bridge | output to +3V3: gate on with no request, permit or T_max (U57 4-5), or latch and permits bypassed (S) |
| U50 1-2-3, U41 3-4, U42 3-4, A1 28-29, A1 31-32 | bridge | an O₂ or valve drop is masked (S) |
| U51 5-8, U52 5-8, U10 6-8, U12 6-8 (0.15 mm gaps); C60, C61, C61-C71 gap | bridge | host beat, T_max or a watchdog never times out (S) |
| U20 5-6, U13 1-2, A1 10-11-12 | bridge | gate follows ARM, STATUS or WD_HB, not GATE_REQ (S) |
| U50 1, 2, 4; U55 1, 3, 4; U56 4, 6; U57 6; U51 5, 7; U52 5, 7; U13 1; R51, R52, R60, R61 | open (lifted lead, dull fillet) | a permit, host-beat or T_max node floats (S) |
| U10 1, 5; U12 1, 4, 5; U51 1; U52 8; U53 1, 4, 5, 8 | open | JLCDFM's likeliest starved toe vias |

**B. Unpowered, DMM (bridge reads < 1 Ω; good readings are estimates, E)**

| Probe | Good | Bridge it finds |
|---|---|---|
| TP19 GOUT to TP18 3V3; TP20 PRMT to TP18; U56 pin 6 to TP18; R67 pin 1 to TP18 | beeper silent, > 1 kΩ | U57 4-5; U56 4-5, U57 5-6; U55 4-5, U56 5-6; U50 4-5 |
| R51 pin 2 to TP3 GND; R52 pin 2 to TP3; R51 pin 2 to R52 pin 2; R52 pin 2 to R53 pin 2 | > 5 kΩ; > 5 kΩ; ~20 kΩ; ~20 kΩ | A1 28-29, U41 3-4; U50 2-3, U42 3-4; U50 1-2; A1 31-32 |
| Across C60, C61; C61 pin 2 to TP3 | rises past 1 kΩ (cap charging) | U51 6-7, C60; U52 6-7, C61; C61-C71 |
| TP16 GREQ to TP15 ARM; U27 pin 4 to TP45 GNDL | > 50 kΩ; ~1 kΩ or more | U13 1-2; U20 5-6 |
| Across R51, across R52 | 10 kΩ or a little less (E) | much higher: an open R51 or R52 joint |

**C. Powered, J3 loaded with 2.0 kΩ; scope on TP44 GATE vs TP45 GNDL and TP19 GOUT vs TP3. JP2: no shunt.** TP19's
label "GOUT" is GATE_FINAL, on the logic side; TP44 "GATE" is GATE_OUT at J3.

1. J4 unwired, hold BOOTSEL, power up. Pass: D5, D6, D9, D60, D61, D62 off; TP44 < 0.1 V; TP19 < 0.3 V; note the 24 V
   current. U57 4-5 lights D5 and draws ~140 mA more on +3V3 (~25 mA at 24 V, E); U56 4-5 and U57 5-6 light D62 (S).
2. Close the 3 switches, start the host beat. Pass: D60 and D61 on (dim: under 1 mA), D62 off. A dark one can be an
   unpowered U50 or U51 (E).
3. Start the script: frames at 100 kHz, WD_HB 1 ms, GATE_REQ low. Pass: D6 steady; TP44 0 V. Catches U20 5-6 and U27
   4-5 (TP44 not 0 V; E for U27) and the watchdog timing faults (U10/U12 7-8, R10, R38, C14, C52, U10/U12 6 and 7
   opens: D6 dark or flickering, S).
4. Press RESET, GATE_REQ low 10 s. Pass: D62 on, TP44 stays 0 V (scope: normal trigger at 1 V). Catches U57 4-5, A1
   11-12 (gate pulses with WD_HB); D62 dark means U53, U55 or U56 unpowered, among others (E).
5. GATE_REQ pulses 1 kHz. Pass: TP44 0/12 V square following TP16, every pulse full width.
6. Open FIN1 (O₂), then FIN2 (valve, FIN3 closed), then both, while pulsing. Pass: TP44 low within 0.25 ms (S:
   41-201 µs), D60 and D62 off; closing the switch does not bring the gate back until RESET. Catches U50 1-2, 2-3, 4-5, A1
   28-29, 31-32, U41/U42 3-4, U55 4-5, U56 4-5, opens of U50 1/2/4, U55 1/4, U56 6, U57 6, R51, R52 (S).
7. Stop the host beat (held high, then held low). Pass: TP44 low 162-333 ms after the last edge (S), D61 off; gate
   stays off when the beat returns until RESET. Catches U51 6-7, C60, opens of U55 3, U51 7, R60 (S).
8. RESET, hold GATE_REQ high 0.5 s. Pass: TP44 drops at 75-134 ms (S; 324-574 ms means JP2 is shorted) and stays off
   until GATE_REQ low and RESET. Catches C61, C61-C71, U52 6-7, opens of U52 5/7 and R61, and C63, U54 2-3 (S).
9. RESET, GATE_REQ high, stop the frames. Pass: TP44 low within 40 µs (S: 27-38 µs). Then RESET, frames and gate on,
   stop WD_HB: TP44 low within 7 ms of its last edge (S: 3.3-6.1 ms). Catches U11 4-5, U10 6-7, U12 6-7 (watchdog
   bypass, S).
10. Frames stopped (D6 off): press RESET, then start frames with GATE_REQ low. Pass: TP44 stays 0 V for 1 s. Catches
    U13 1-2, U13 1 open, A1 10-11 (gate follows ARM for up to T_max; only this step shows it, S).
11. Hold the Pico in reset. Pass: TP44 0 V, D5 and D6 off within 6 ms (E).

**D. Not found by any step above** ([`FAULTS.md`](../sim/spice/FAULTS.md) lists them): latent faults that lose a
redundant path while the gate still works, chiefly the ARM path into U27's IN+ (Q2, U21 pins 5-6, R33); opens of
decoupling caps and of most GND pins; and an open input that reads safe on the day and drifts later. The inspection in
A is the only screen for them. Record each board's results (pass, 24 V current, step 8 time) in this folder.
