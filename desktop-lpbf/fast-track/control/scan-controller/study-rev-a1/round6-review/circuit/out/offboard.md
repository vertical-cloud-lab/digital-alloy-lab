# Off-board loads at each connector (round 6)

Written by `checks/offboard.py` from `round6/design.py`. Calculated; nothing measured.

## 1. J1's two wires swapped in the machine

- J1 pin 1 is `+24V_IN` and pin 2 is `GND`. F1 (1A 63V fast) and D1 (SS210) are both in the pin 1 leg, so with the wires swapped D1 blocks and the board's own circuits see nothing.
- Pin 2 is the board's `GND`, and R37 (0R, 0805, fitted) joins `GND` to `CHASSIS_E` at mounting hole MH3, which touches the box through a metal standoff. The Pico's ground pins (3, 8, 13, 18, 23, 28, 33, 38) are the same net, and so is its USB shell.
- So a swapped pair puts the cabinet's +24 V on the box and on the USB cable's ground. If the cabinet's 0 V is bonded to earth, as PR 506 draws it, that is a short of the 24 V supply through R37 and the USB ground, and neither F1 nor D1 is in that loop. A 10 A supply against an 0805 jumper: R37 opens first, then the USB ground carries it. On a floating bench supply the same swap does nothing, so a bench test would not show it.
- Smallest fix, no board change: a fuse of 1 to 2 A in the cabinet's feed to X4:31, and a meter check of polarity at the loose plug before J1 is first plugged in the machine.

## 2. IN2 (J4 pin 2) on valve G-04's coil with no diode across the coil

When the relay opens, the coil's current has one path left: up through D52 and back through R42 (4.7 k, 1206). The pin goes negative by the coil current times R42, unless the relay's contact arcs first.

| Coil current (estimate) | Inductance (estimate) | Voltage across R42 with a clean break | Time constant L/R | Energy, shared by R42 and the arc |
|---|---|---|---|---|
| 0.25 A | 0.1 H | 1,175 V | 21 us | 3 mJ |
| 0.25 A | 0.3 H | 1,175 V | 64 us | 9 mJ |
| 0.25 A | 1.0 H | 1,175 V | 213 us | 31 mJ |
| 0.44 A | 0.1 H | 2,068 V | 21 us | 10 mJ |
| 0.44 A | 0.3 H | 2,068 V | 64 us | 29 mJ |
| 0.44 A | 1.0 H | 2,068 V | 213 us | 97 mJ |

R42 is a 0.25 W part with a 200 V working voltage (LCSC's record). Every row is far above that, at every switch-off of the valve. The likely end is R42 drifting high or opening, which reads as "valve shut": no permit. With a diode across the coil the pin stays within a volt of 0 V. The fix is the diode, at the coil; nothing on the board.

## 2b. IN3 (J4 pin 3) on the safety relay's auxiliary output, which also feeds relay K3's coil

PR 506's wire list puts IN3 on the safety relay's auxiliary transistor output (wire 330-4), the node that also feeds K3's coil, the Pi's optocoupler and, as an option, the door-sign relay K5 (wires 330-1 to 330-3). No diode is drawn across those coils either. When the output switches off, the coil current that returns through D53 and R43 (4.7 k, 1206) is at most all of it. PR 506's io-list calls K3 a "24 VDC signal relay"; its `wiring/make_wiring.py` names the part, Phoenix PLC-RSC-24DC/21 (2966171), and the installed review gives 9 mA a coil for it. If that module carries its own freewheeling diode (not checked: no file here says so), K3 adds nothing. The other rows are a range for such relays.

| Coil current on the node (assumed) | Coil power at 24 V | Most across R43 | Against 200 V |
|---|---|---|---|
| 9 mA | 0.22 W | 42 V | inside |
| 19 mA | 0.46 W | 89 V | inside |
| 30 mA | 0.72 W | 141 V | inside |

R43 stays inside its 200 V up to 42 mA of coil current on the node (about 1 W of coils at 24 V), and the other loads on the node take part of it. A signal relay or two are well under that, where the valve on IN2 is six to ten times over. No fix is needed.

## 3. GATE_OUT (J3 pin 1) into the laser's gate input, which nobody has measured

The board gives +12V_L (11.0 to 13.6 V) through R34 (100 ohm, 0603, 0.1 W), with R35 (10 k) to `GND_L`.

| If the laser's input is | Voltage at the input | Current | Power in R34 while the gate is high | Result |
|---|---|---|---|---|
| a 6 mA sink (IPG's guide for the 24-pin interface), +12V_L 11.00 V | 10.4 V | 6 mA | 3.6 mW | fine |
| a 6 mA sink (IPG's guide for the 24-pin interface), +12V_L 12.25 V | 11.7 V | 6 mA | 3.6 mW | fine |
| a 6 mA sink (IPG's guide for the 24-pin interface), +12V_L 13.60 V | 13.0 V | 6 mA | 3.6 mW | fine |
| 50 ohm to its ground, +12V_L 11.00 V | 3.7 V | 73 mA | 0.54 W | R34 at 5 to 8 times its rating; PS2 (84 mA) overloaded |
| 50 ohm to its ground, +12V_L 12.25 V | 4.1 V | 82 mA | 0.67 W | R34 at 5 to 8 times its rating; PS2 (84 mA) overloaded |
| 50 ohm to its ground, +12V_L 13.60 V | 4.5 V | 91 mA | 0.82 W | R34 at 5 to 8 times its rating; PS2 (84 mA) overloaded |
| a 5 V logic input with a clamp diode to its 5 V rail, +12V_L 11.00 V | about 5.7 V | 53 mA into the clamp | 0.28 W | the laser's input protection carries 53 mA for as long as the gate is high |
| a 5 V logic input with a clamp diode to its 5 V rail, +12V_L 12.25 V | about 5.7 V | 66 mA into the clamp | 0.43 W | the laser's input protection carries 66 mA for as long as the gate is high |
| a 5 V logic input with a clamp diode to its 5 V rail, +12V_L 13.60 V | about 5.7 V | 79 mA into the clamp | 0.62 W | the laser's input protection carries 79 mA for as long as the gate is high |

The second and third rows are why J3 must not be plugged into the laser until its input has been measured (resistance first, then current against voltage up to 5 V), which the whole-machine review already asks for.

## 4. The firmware heartbeat against late ticks

U12's window is R38 x C52 = 4.99 ms nominal; 3.6 to 6.7 ms with the one-shot's constant at 0.95 to 1.05, a 1 % resistor, the X7R capacitor's 10 % tolerance and its 15 % over temperature. It is fed by WD_HB's rising edges.

| What the firmware does (PR 556, its own notes) | Rising edges apart | Shortest board (3.6 ms) | Nominal board (5.0 ms) |
|---|---|---|---|
| normal: toggles every 1 ms | 2.0 ms | ok | ok |
| one tick held 1.3 ms in EXECUTE | 3.3 ms | ok | ok |
| one tick held 2 ms on a USB reply the host does not read | 4.0 ms | ARM drops | ok |
| both in the same period | 5.3 ms | ARM drops | ARM drops |

A dropped ARM here cuts the gate and raises a hardware fault: a build that stops for no visible reason, not a hazard. The firmware fix is to toggle WD_HB from a timer that does not wait on USB; the board fix would be a larger R38, which lengthens the time a hung firmware keeps the gate.
