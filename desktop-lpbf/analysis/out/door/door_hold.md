# The chamber door: what holds it (decisions.md item 11, decided 2026-12-05)

From `analysis/door/door_hold.py` on the model as drawn (`lpbf_low.DOOR_BALANCE`). Torques are about the hinge axis; positive angles open the door (0 shut, 95 open).

## 1. The door

| | Default model | With the monitoring hardware |
|---|---|---|
| Parts that move with the door | 11 | 11 |
| Mass | 2.514 kg | 2.514 kg |
| Centre of mass in front of the hinge line, shut | 4.7 mm | 4.7 mm |
| Centre of mass above the hinge | 63.6 mm | 63.6 mm |
| Inertia about the hinge | 0.01488 kg m² | 0.01488 kg m² |
| Gravity's opening torque at shut | 0.116 N m | 0.116 N m |
| Gravity's largest torque (near 85.8°) | 1.573 N m | 1.573 N m |

The door balances at -4.2°, behind shut: from shut, gravity opens it at every angle.

## 2. Six ways to hold it

| Way | Holds unpowered, unlatched | Never free, powered or not | A person can move it with the power off | Air lost mid-move | Adds |
|---|---|---|---|---|---|
| Power-off brake on the drive (spring-applied, about 3 N m) | yes, at any angle | only while the brake is applied: whenever the door moves (drive, person or robot) it is released, and the door is then as free as the fold found it | only with a release lever, which frees the door | needs a pressure switch so that air lost mid-move re-applies it | a brake, its supply and an interlock; a new controller state |
| Catch or magnet at shut, with the one-way damper | at 0 deg only | past the catch the door falls open; the damper slows it (section 7) but it still moves by itself | yes | the door falls open on the damper | catch, damper |
| Springs alone (counterbalance) | no: it swings about the angles where springs and gravity balance (section 7) | no | yes | drifts | two springs |
| Springs and a friction pack (picked) | yes, at every angle, latched or not | yes: nothing is switched, so there is no state in which it is free | yes, about 10 N at the handle | stops where it is | two springs, two cranks, a housing, a friction pack |
| Taking mass off (centre of mass back behind the hinge) | short of its balance angle it falls shut (a pinch at the seal), past it it falls open | no | yes | falls | moves the latches and their actuators (0.74 kg) off the door, back behind the optics post |
| Self-locking worm drive in place of the pneumatic one | yes, at any angle | yes | no: a person can't move it, nor can the robot by the handle | stops | a gearmotor and its driver; hand operation lost |

**Picked: springs and a friction pack.** It is the only one that holds at every angle in every state without anything being switched: the brake and the worm drive hold, but the brake has to be released whenever the door moves, and the worm drive takes hand operation away. A catch holds only at shut; springs alone and taking mass off leave the door moving by itself. The friction pack needs one setting at assembly and a check at service.

## 3. The springs (Shigley, 9th ed., §10-12)

Two springs, one at each end of the hinge axis. The preload that best cancels gravity for their rate is 12.31° (12.31° with the monitoring hardware); drawn and set at 12.3°.

| | Each spring |
|---|---|
| Wire | ASTM A313 302 stainless, Ø2.5 mm |
| Coil | mean Ø30.0 (OD 32.5, ID 27.5), index 12.0, 7.75 body turns, axial ends |
| Rate | 0.4778 N m/rad (8.34 N mm/°) |
| Wound at shut / at 95° | 12.3° / 107.3° |
| Moment at shut / at 95° | 0.103 / 0.895 N m |
| Bending stress at 95° (Ki 1.0663) | 622 MPa |
| Sut, static allowable (0.61 Sut), fatigue allowable at 10⁶ cycles (0.50 Sut) | 1633, 996, 817 MPa |
| Safety factor, static / fatigue at 10⁶ cycles | 1.6 / 1.31 |
| ID wound to 95° / arbor | 26.39 / Ø23.0 mm (ratio 0.872) |
| Body length free / wound to 95° / space | 21.88 / 22.62 / 24.0 mm |
| Wire length, mass | 742 mm, 28.9 g |

10⁶ cycles is about 270 door cycles a day for ten years.

## 4. What is left for the friction to hold

Residual = springs − gravity (positive closes the door).

| Springs | Largest closing (at) | Largest opening (at) | Default model | With monitoring |
|---|---|---|---|---|
| both | 0.237 N m (95.0°) | 0.237 N m (48.4°) | max 0.237 N m | max 0.237 N m |
| one broken | -0.013 N m (0.0°) | 0.828 N m (68.1°) | max 0.828 N m | max 0.828 N m |
| both broken | -0.116 N m (0.0°) | 1.573 N m (85.8°) | max 1.573 N m | max 1.573 N m |

The friction pack is set to 1.1 N m (band 0.95–1.25 N m, by the force to start the door at its handle). At the bottom of the band it is 4.01× the largest residual with both springs and 1.15× with one broken, so the door stays where it is put in both cases. With both broken, friction alone holds it up to 32.9°. Two facings on a 8.55 mm mean radius need 161–257 N of disc-spring preload for friction coefficients 0.40–0.25; since the coefficient varies, the torque, not the preload, is what is set. Each full stroke dissipates 1.82 J.

## 5. Moving it

- **The door drive** needs at most 1.487 N m (top of the friction band plus the largest residual). The CRQ2 size 20 gives 1.8 N m at 0.5 MPa (1.21×) and 2.16 N m at 0.6 MPa (1.45×), so its regulator is set to 0.6 MPa.
- **By hand or by the robot** at the handle (108.9 mm from the hinge): 6.6–13.7 N, 10.1 N nominal. The robot's door job pulls with 15 N.

## 6. Pinch points

- **The drive closing on a finger** stalls at 1.447 N m (0.6 MPa, friction at the bottom of its band, the largest closing residual): 11.3 N at the free edge (127.7 mm), 20.9 N at the latch line, 47.6 N between the lower door and the chamber's front face 22 mm above the hinge (the hinge-side gap). It moves at 0.106 m/s at the edge with 5.11 mJ. So the drive closes only with nobody at the door: the guard door's interlock, or the robot's cell with no person in it.
- **Unpowered** the door does not move by itself, so it pinches nothing. With the friction lost, the springs' largest closing residual gives 1.86 N at the free edge.
- **The coils:** each spring is inside a 1 mm cover tube on the fixed side; the crank's face turns 1 mm from the cover's end.
- **The latches:** the latch cylinders throw the over-centre latches only with the door shut (drive end switch); they draw it the last few millimetres onto its cord.

## 7. MuJoCo: the door let go at every 5° from 0 to 95°

Friction at the bottom of its band. One hinged body with the door's mass properties; springs as joint stiffness, the friction pack as the joint's dry friction, the seal and the open stop as joint limits; 4 s each. The stop or seal torque depends on MuJoCo's soft joint limit, so compare it between rows only.

| Case | Largest movement | Fastest free edge | Largest stop or seal torque |
|---|---|---|---|
| as the fold found it (no springs, no friction) | 95.55° | 1.997 m/s | 240.58 N m |
| a catch at shut and the one-way damper (option 2; past the catch) | 95.06° | 0.21 m/s | 24.31 N m |
| springs alone (option 3) | 85.21° | 0.661 m/s | 75.04 N m |
| as drawn: two springs and the friction pack | 0.1° | 0.0 m/s | 0.09 N m |
| as drawn, one spring broken | 0.34° | 0.0 m/s | 0.66 N m |
| as drawn, both springs broken (friction only) | 60.29° | 1.021 m/s | 124.32 N m |

The door drive as a velocity servo at the flow controls' speed (95° in 2 s), limited to the actuator's torque at its supply pressure, friction at the top of its band (at the bottom where the air is lost). The torque at the start of a stroke is the limit for a few milliseconds while the door accelerates.

| Drive run | Torque limit | Air lost at | Done in | Ends at | Drive torque from 10° to 85° |
|---|---|---|---|---|---|
| close 95 -> 0 | 2.16 N m | — | 2.06 s | -0.0° | 1.2–1.487 N m |
| open 0 -> 95 | 2.16 N m | — | 2.05 s | 94.94° | 1.013–1.3 N m |
| close 95 -> 0 | 2.16 N m | 50.0° | stops | 49.89° | 0.9–1.187 N m |
| open 0 -> 95 | 2.16 N m | 50.0° | stops | 50.51° | 0.713–0.936 N m |
| close 95 -> 0 | 1.8 N m | — | 2.06 s | -0.0° | 1.2–1.487 N m |

## 8. Hinge or latches

Settled with this: **keep the fixed, shimmed hinge.** The cranks, springs and friction pack sit on the hinge axis, so the axis has to stay put; the floating hinge (the ±0.6 mm slot of before 2026-11-25) would move it against the friction pack. The latches stay as drawn (McMaster 1807A61, set to about 0.75 kN): they squeeze the seal, and nothing about holding the door depends on them any more.
