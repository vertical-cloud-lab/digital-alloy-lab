# Twist-collar cup: hand calculations

Written by `robot/handcalcs_r.py`. Sources are in its header.

## Pressure on the joint

The O-ring seals on the 80.0 spigot: 5027 mm². Plus is down, out of the socket; the full pot (1.6 kg charge) is included.

| Case | Pressure force (N) | To the groove root (N) | Net, full pot (N) | Carried by |
|---|---:|---:|---:|---|
| full vacuum (0.010 bar abs) | -504.2 | -577.2 | -460.6 | the socket floor (the spigot's top bears on it; the pins carry nothing) |
| vented (0 bar g) | 0.0 | 0.0 | 43.6 | the three pins, through the collar's lip and the pot's shoulder |
| run (+0.15 bar g) | 75.4 | 86.3 | 119.0 | the three pins, through the collar's lip and the pot's shoulder |
| relief (+0.80 bar g) | 402.1 | 460.4 | 445.7 | the three pins, through the collar's lip and the pot's shoulder |
| design (+1.2 bar g) | 603.2 | 690.6 | 646.8 | the three pins, through the collar's lip and the pot's shoulder |

## Pins, collar and ring at the design pressure (+1.2 bar)

- 734.2 N in all, 244.7 N per pin.
- Pin shear 8.655 MPa; bending 31.7 MPa at 2.75 mm.
- Bearing on the collar 9.064 MPa. The collar above each pin is 7.8 mm, in shear at 3.137 MPa.
- The collar's lip on the shoulder: 0.564 MPa.
- The retaining ring's groove holds about 29561 N; the most it sees is the seal's friction, under 200 N.
- 416 or 17-4PH pins: yield over 700 MPa. C95400 aluminum bronze: yield 240 MPa. All are under 10 % of yield: the sizes are set by handling and wear, not by load.

## O-ring gland

AS568-235, FKM 75 Shore A (ID 78.97 +/- 0.61, section 3.53 +/- 0.10), in a groove in the socket, sealing on the spigot.

| Check | Value | Parker / Trelleborg |
|---|---|---|
| Gland depth (mm) | 2.822 (2.815–2.855) | 2.82–2.87 |
| Squeeze (%) | 20.0 (16.8–22.5) | 16–23 |
| Stretch on the spigot (%) | 1.304 | under 5 |
| Gland fill (%) | 73.0 (worst 77.4) | under 85 |
| Groove width (mm) | 4.75 | 4.75 |
| Lead-in | 1.0 mm radial × 2.747 mm at 20.0°; starts inside the ring (39.0 < 39.3) | 15–20°, at least 2.5 mm long |

Worst-case squeeze 16.8 % (the thinnest cord in the deepest gland) is above Parker's 16 % minimum, with +0.8 points to spare; the groove root's +0.05 tolerance uses most of it, so hold that tolerance.

Surfaces: spigot Ra 0.4 um, turned and polished; socket bore and groove Ra 0.8 um (Trelleborg: Ra <= 0.8 for a static seal).

## The collar's torques

Helix 40.0° of turn at 10.7° on a 53 mm radius; notch wall 20.0°. The O-ring's radial load is 443.6 N.

| | Greased | Dry |
|---|---:|---:|
| O-ring friction (N) | 66.5 | 155.3 |
| Lock: turn 0 → 45° (N m) | 2.517 | 6.591 |
|   axial force the helix makes (N) | 110.1 | 198.8 |
| Unlock out of the notch, pot hanging, vented (N m) | 3.654 | 8.853 |
|   same at +0.15 bar (N m) | 6.155 | 12.2 |
|   same at +0.8 bar (N m) | 17.0 | 26.8 |
| Unlock out of the notch, pot left up after vacuum (N m) | 0.17 | 0.211 |
| Unlock down the helix (N m) | 0.7 | 3.957 |
| Force on each rib while locking (N) | 25.2 | 65.9 |
| The O-ring's grip on the spigot against turning (N m) | 2.662 | 6.21 |
|   the collar lip's drag on the shoulder while locking (N m) | 0.48 | 1.735 |
|   so the pot turns with the collar, over the helix (deg) | 1.84 | 2.917 |

Nothing keys the pot against turning, and it doesn't need it: it is round. The O-ring grips the spigot 5.5 (greased) to 3.6 (dry) times as hard as the collar's lip drags on the shoulder. While the spigot slides through the ring, the ring's friction follows the sliding direction, so the pot still turns a little, the degrees above, while the collar turns 45°.

Back-driving (a collar left part-way up the helix under pressure):

- greased (mu 0.15), run +0.15 bar: drives 0.239 N m against 0.519 N m of friction: holds.
- greased (mu 0.15), relief +0.8 bar: drives 0.897 N m against 1.944 N m of friction: holds.
- dry (mu 0.35), run +0.15 bar: drives -0.367 N m against 1.038 N m of friction: holds.
- dry (mu 0.35), relief +0.8 bar: drives -1.375 N m against 3.889 N m of friction: holds.

Grease the O-ring (PFPE): every vented torque is then under 4 N m, well inside the F/T sensor's 10 N m. Dry, the notch takes nearly 9 N m. With a 9 N m limit on the twist, the robot can't open the pot above the pressure given here even if the pressure interlock failed. (+0.32 bar, greased.)

## Payload

| Charge | Payload (kg) | CoG from the flange (mm) | Moment at the flange (N m) | Pot + fingertips on the 2F-85 (kg) |
|---|---:|---:|---:|---:|
| 816 g of shot (the design charge) | 5.395 | 197.1 along, 25.0 below | 10.5 | 3.935 |
| 1.6 kg (a heavy charge) | 6.179 | 202.9 along, 30.0 below | 12.4 | 4.719 |

Limits: the UR10e built from 2021 carries 12.5 kg (10 kg before); its wrist joints take 54 N m; the 2F-85 holds 5 kg form-fit. UR's rating for the 12.5 kg arm holds at full CoG offset across the workspace (UR 2023 data sheet). For a pre-2021 10 kg arm, read the manual's payload-offset chart at the radius above. Joint torques along the path: robot/ur_reach_r.py.

## Leak budget

- Whole chamber 0.001 mbar·L/s; each cup joint 0.0001 (Edison: rate of rise 0.004 mbar/min to purge well, 10-20 L chamber (README.md)).
- Permeation through the O-ring: 2e-07 mbar·L/s at 20 °C, about 6.1e-06 at 150 °C.
- Permeation rises about 30 times from 20 to 150 C: it is about 489 times under a joint's budget cold and 16 times under it at 150 C. What uses the budget is a nick, a hair or powder on the seal line.
