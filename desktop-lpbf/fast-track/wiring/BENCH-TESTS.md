# Bench tests before the switches go on the machine (issue 488)

Run these on the bench, before fitting. Each test writes one line in the build log: part, serial or lot, date,
readings, pass or fail. Labels: **source** is a maker's document, **estimate** is this design's judgment.

## Equipment

- A multimeter with continuity and a 200 mΩ range, or a 4-wire milliohm meter.
- A 24 V DC bench supply, current-limited to 100 mA.
- A push-pull force gauge, 0-100 N.
- A hot plate or a small oven with a reference type K thermocouple. The MCC 134 on a Pi, or any calibrated reader,
  will do.
- Thermal compound. An aluminum block, 40 × 40 × 10, drilled for the thermocouple and tapped M3.

## 1. Omron D4NS-4CF safety switches: lid (S-09) and beam tube (two, J1)

Each D4NS-4CF (the M20-entry D4NS-2CF) has two NC contacts (11-12, 21-22) and one NO (33-34). Only 11-12 and 21-22 have Omron's direct
opening mechanism (source: Omron D4NS datasheet, CSM_D4NS_DS_E_5_2).

| Step | Do | Pass |
|---|---|---|
| 1.1 | Key out: measure 11-12, 21-22 and 33-34 | 11-12 open, 21-22 open, 33-34 closed. This is the "door open" state, as in the datasheet's contact diagram. |
| 1.2 | Push the D4DS-K1 key fully in by hand | 11-12 and 21-22 closed, under 25 mΩ each (source: "Contact resistance 25 mΩ max.", measured at the leads); 33-34 open |
| 1.3 | Key insertion force, with the gauge on the key | ≤ 15 N (source: "key insertion force 15 N max.") |
| 1.4 | Key extraction force | ≤ 30 N (source) |
| 1.5 | Pull the key slowly; with the meter on 11-12, note the travel at which it opens (calipers on the key) | opens within the first 10 mm of withdrawal (source: "direct opening travel 10 mm min." counted from fully in: estimate reading of the datasheet). Repeat for 21-22. |
| 1.6 | Insert a screwdriver blade or a flat bar instead of the key | the contacts stay as in 1.1 (the head's coding rejects it) |
| 1.7 | Rotate the head to the orientation the bracket needs (lid: top slot; tube: top slot, the switch on its side), then repeat 1.1-1.2 | as 1.1-1.2 |
| 1.8 | 24 V and 10 mA through 11-12, key in and out 20 times | no missed state (a lamp or the meter's diode test) |

**Mounting checks** (source: Omron's torque table and its M4-and-spring-washer instruction):
- body screws 0.5-0.7 N·m;
- key screws 2.4-2.8 N·m;
- head screws 0.5-0.6 N·m;
- terminal screws 0.6-0.8 N·m;
- the Bimed BMSPX-23-W gland in the M20 entry: tight by hand plus a quarter turn (estimate).

**On the machine**, with both beam-tube switches fitted ([`drawings/tube-switch-bracket`](drawings/README.md)):
1. Take off each half-shell alone, the other in place. The G9SE's channel LEDs (or the chain's continuity at J1) go
   open each time.
2. The monitor (the two NO contacts in parallel at J1:9-10, reserved for the supervisor run's TUBE_CLOSED input) is
   on with either half off, and off with both halves on.

**The monitor's polarity:** each NO (33-34) is closed with the key **out**, the reverse of the NC pair. So io-list
S-09's LID_CLOSED (the lid's NO through U10.8) is on when the lid is open, and ftctl has to read it inverted.
Step 1.1 confirms this on the real switch: write the result in the log and tell the supervisor run.

## 2. Sensata-Airpax 67L075 temperature switches (TS-T1, TS-T2, TS-W1, TS-W2)

Source: Digi-Key's listing. 67L075:
- opens at 75 °C ± 5 °C and resets at 50 °C;
- SPST-NC, TO-220-2;
- 0.5 A at 48 V DC for 20,000 cycles.

The datasheet excerpt adds "thermal conductivity is mainly through the terminals and the mounting bracket", so the
test must heat the tab, as the machine will.

1. Screw each switch's tab to the aluminum block with thermal compound. Use M3 with a lock washer; the torque isn't
   published, so use 0.5 N·m (estimate). Put the reference thermocouple in the block's hole, 5 mm under the tab.
2. 24 V through the contact with a 2.2 kΩ resistor (about 11 mA). Watch it with the meter or a lamp.
3. Heat at **≤ 1 K/min** from 60 °C. Note the block temperature at which the contact opens. **Pass: 70-80 °C.**
4. Cool at ≤ 1 K/min. Note where it closes. **Pass: it closes by 55 °C** (source: reset 50 °C, typical; the ±5 K is an
   estimate for the reset).
5. Repeat 3-4 twice. The three opening temperatures agree within 2 K (estimate).
6. With the contact closed at room temperature, its resistance is under 50 mΩ (source: "contact resistance 50
   milliohms max").

**On the machine:**
- The tube's two switches go on their saddles ([`drawings/ts-saddle-tube`](drawings/README.md)) and the window
  ring's two in M3 taps in its top face (`drawings/ts-window-ring`), each with thermal compound under the tab.
- With a heat gun on each in turn, the chain opens and the G9SE drops.

## 3. The BYU-built opto board (U10.1-U10.10) and the GPIO breakout (X5)

The board is three Lite-On LTV-847s (4 channels each, PC817 class), each input through 4.7 kΩ 0.5 W with a 1N4148
across the LED (reverse polarity) and an indicator LED; each output's collector goes to a GPIO on X5, with a 10 kΩ
pull-up to 3.3 V on X5's pads, and the emitters to Pi GND (io-list P-04). The LTV-847 gives a CTR of 50 % minimum at
5 mA (source: Lite-On data sheet), so 4.9 mA in (24 V, estimate) sinks at least 2.4 mA, against 0.33 mA from the
pull-up, or 1.8 mA on GPIO 2 and 3, which carry the Pi's own 1.8 kΩ pull-ups.

1. Power the board's inputs from the bench supply, outputs pulled up as on the panel (10 kΩ to 3.3 V).
2. Each channel at 24 V: the output to 0 V. **Pass: ≤ 0.4 V** (estimate: under the Pi 5's input low threshold
   with margin) and the channel's LED on.
3. Each channel at 16 V (24 V less a third, estimate): still on, ≤ 0.4 V.
4. Each channel at 5 V: off (output ≥ 3.0 V). Leakage from a field contact's suppressor must not turn a channel on.
5. Channels 7 and 8 (GPIO 2 and 3) with a 1.8 kΩ pull-up in place of 10 kΩ: on, ≤ 0.4 V. If either fails, move
   those signals to spare channels 11 and 12 and free GPIO pins (README 2.2), or drop the input resistor to 3.3 kΩ
   (6.9 mA, 0.15 W).
6. Reverse 24 V on one input: no damage, the output stays off (the 1N4148).
7. Hi-pot is not needed (24 V on both sides), but check with a meter that no input pin connects to the Pi side.

Test every channel once after the build: it's a hand-built board.

## 4. Macurco OX-6 alarm relay: what it does with the power off (G-07, ROOM_O2_OK)

The OX-6's alarm relay is set N.O. (default) or N.C. in its menu (source: Macurco OX-6 manual). The manual doesn't
say whether the relay is energized in normal running. FT-1 needs the contact to open on an alarm **and** on a dead
monitor (fail-safe), so:

1. Set the alarm relay to **N.C.** in the menu. Leave the power-up test ("PUt") ON.
2. With the OX-6 powered and in clean air (20.9%), measure ALARM A-B. **Pass: closed.**
3. Pull its power. **Pass: ALARM A-B opens.** If it stays closed, the relay isn't fail-safe. Then wire the monitor's
   4-20 mA as well (the cable has the cores: [`cores.py`](cores.py), `o2_room`): a reading under 4 mA or over 20 mA
   is a fault. Tell the supervisor run.
4. Power up again. During the 1 min power-up test the relay trips for 10 s (source). ftctl must ignore ROOM_O2_OK
   for the first 70 s after the cabinet powers up (estimate), or hold in HOLD.
5. Breathe on the sensor, or use a test gas under 19.5%. **Pass: the alarm trips and ALARM A-B opens.**

## 5. The stack light (PATLITE LR4-302WJNW-RYG)

1. Each tier on 24 V: red, amber and green wires to +24 V, the common to 0 V (non-polar; source: AutomationDirect).
   Each draws about 40 mA (source).
2. Also swap the polarity. **Pass: it lights either way.** This confirms "non-polar" before it meets the laser's
   sourcing outputs.
