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

## 1. Omron D4NS-2CF safety switches: lid (S-09) and beam tube (two, J1)

Each D4NS-2CF has two NC contacts (11-12, 21-22) and one NO (33-34). Only 11-12 and 21-22 have Omron's direct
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
- the G1/2 conduit adapter to an M16 gland: tight by hand plus a quarter turn (estimate).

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

## 3. The opto modules (U10.1-U10.10): their on-state drop into the Pi's inputs

The Finder 38.81 and the Phoenix PLC-OSC-24DC/48DC/100 both state their on-state drop as ≤ 1 V at their rated
current (source). The Pi 5's inputs see the output through a 10 kΩ pull-up to 3.3 V, about 0.3 mA. At that current
the drop should be much lower, but no datasheet gives a figure. So measure it:

1. Wire one module as on the panel: input A1+ / A2- from 24 V; output to a 10 kΩ pull-up to 3.3 V.
2. Input on: the output's voltage to 0 V. **Pass: ≤ 0.5 V** (estimate: well under the Pi's input low threshold).
3. Input at 16.8 V (the module's "must operate" voltage; source): it still switches on.
4. Input at 10 V: off (source: drops out at 10 V).

Test one module of each lot. If it fails 2, fit the alternate module or a 2.2 kΩ pull-up: 1.5 mA, still inside the
module's 0.05 mA minimum (source).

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
