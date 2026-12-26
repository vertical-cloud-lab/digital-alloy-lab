# Two off-board findings a second way: ngspice

Written by `checks/spice_offboard.py`. Part values and connections are read from `round6/design.py`;
the diode models are generic. The coil's current and inductance, the cable's capacitance and the
laser's input are estimates.

## S3. Valve G-04's coil on IN2 with no diode

The relay opens at 1 ms with the coil's full current flowing. No arc is modeled at the relay's
contact, so this is the most the board could see. R42 is a 1206 part rated 200 V.

| Coil current | Inductance | Cable | Peak across R42, simulated | Closed form (I x R42) | Time to half | Energy in R42, simulated | Closed form (L I^2 / 2, R42's share) |
|---|---|---|---|---|---|---|---|
| 0.25 A | 0.1 H | 0.3 nF | 1,019 V | 1,175 V | 17 us | 3.1 mJ | 3.1 mJ |
| 0.25 A | 0.1 H | 3.0 nF | 702 V | 1,175 V | 31 us | 3.0 mJ | 3.1 mJ |
| 0.25 A | 0.3 H | 0.3 nF | 1,098 V | 1,175 V | 45 us | 9.2 mJ | 9.2 mJ |
| 0.25 A | 0.3 H | 3.0 nF | 876 V | 1,175 V | 65 us | 9.1 mJ | 9.2 mJ |
| 0.25 A | 1.0 H | 0.3 nF | 1,143 V | 1,175 V | 146 us | 30.6 mJ | 30.6 mJ |
| 0.25 A | 1.0 H | 3.0 nF | 1,019 V | 1,175 V | 165 us | 30.5 mJ | 30.6 mJ |
| 0.44 A | 0.1 H | 0.3 nF | 1,795 V | 2,068 V | 17 us | 9.5 mJ | 9.6 mJ |
| 0.44 A | 0.1 H | 3.0 nF | 1,242 V | 2,068 V | 32 us | 9.5 mJ | 9.6 mJ |
| 0.44 A | 0.3 H | 0.3 nF | 1,933 V | 2,068 V | 46 us | 28.7 mJ | 28.7 mJ |
| 0.44 A | 0.3 H | 3.0 nF | 1,546 V | 2,068 V | 66 us | 28.6 mJ | 28.7 mJ |
| 0.44 A | 1.0 H | 0.3 nF | 2,012 V | 2,068 V | 148 us | 95.6 mJ | 95.7 mJ |
| 0.44 A | 1.0 H | 3.0 nF | 1,795 V | 2,068 V | 166 us | 95.5 mJ | 95.7 mJ |

Simulated peaks: 702 to 2,012 V across a 200 V part. The closed form in `offboard.py` gave 1,175 and 2,068 V.

## S1. The gate output into three guesses at the laser's input

U27's output high is modeled as `+12V_L` behind its pull-up resistance (0 to 7.5 ohm). PS2's own
limit (84 mA rated) is not modeled, so the 50 ohm rows are an upper bound. R34 is rated 0.1 W.

| Laser input (a guess) | `+12V_L` | U27 pull-up | At the input | Current in R34 | Power in R34 |
|---|---|---|---|---|---|
| 10 kohm to ground | 11.03 V | 0.0 ohm | 10.81 V | 2.2 mA | 0.000 W |
| 10 kohm to ground | 11.03 V | 7.5 ohm | 10.80 V | 2.2 mA | 0.000 W |
| 10 kohm to ground | 13.55 V | 0.0 ohm | 13.28 V | 2.7 mA | 0.001 W |
| 10 kohm to ground | 13.55 V | 7.5 ohm | 13.26 V | 2.7 mA | 0.001 W |
| 50 ohm to ground | 11.03 V | 0.0 ohm | 3.66 V | 73.7 mA | 0.543 W **over** |
| 50 ohm to ground | 11.03 V | 7.5 ohm | 3.49 V | 70.1 mA | 0.492 W **over** |
| 50 ohm to ground | 13.55 V | 0.0 ohm | 4.50 V | 90.5 mA | 0.819 W **over** |
| 50 ohm to ground | 13.55 V | 7.5 ohm | 4.29 V | 86.2 mA | 0.742 W **over** |
| 5 V logic with a clamp diode to its 5.0 V rail | 11.03 V | 0.0 ohm | 5.81 V | 52.2 mA | 0.273 W **over** |
| 5 V logic with a clamp diode to its 5.0 V rail | 11.03 V | 7.5 ohm | 5.80 V | 48.6 mA | 0.236 W **over** |
| 5 V logic with a clamp diode to its 5.0 V rail | 13.55 V | 0.0 ohm | 5.84 V | 77.1 mA | 0.594 W **over** |
| 5 V logic with a clamp diode to its 5.0 V rail | 13.55 V | 7.5 ohm | 5.84 V | 71.8 mA | 0.515 W **over** |

Into 10 kohm nothing is near a limit. Into 50 ohm or into a clamped 5 V input, R34 is over its rating and the laser's input carries tens of milliamps: the same result as `offboard.py`.

